"""
P340 / A2 (audit 2026-12-31_2 M-01) — the MFA seams' FOR UPDATE reads must
not depend on an ambient transaction.

``confirm_enrollment`` took the pending device row ``select_for_update()``
56 lines BEFORE its own ``transaction.atomic()`` block, and
``_confirmed_device`` (used by ``regenerate_recovery_codes`` and the
verify paths) locks the same way. Under ``ATOMIC_REQUESTS=True`` the HTTP
request supplies the surrounding transaction, so the web path never
noticed; any caller outside a request (a management command, a shell, a
plain unit call) hit Django's ``TransactionManagementError: select_for_update
cannot be used outside of a transaction``.

These rows run under REAL autocommit (``transaction=True``) so the
defect reproduces exactly; the typed domain refusals must be what the
caller sees.
"""

from __future__ import annotations

import uuid

import pytest
from django.db.transaction import TransactionManagementError

from apps.core.models import AppUser
from apps.core.services import mfa_service
from common.exceptions import ValidationError

_PW = "testpassword123"


def _user() -> AppUser:
    """A run-unique user: ``transaction=True`` rows commit and survive
    the test, so a fixed email would collide on the second run."""
    suffix = uuid.uuid4().hex[:10]
    return AppUser.objects.create_user(
        email=f"p340-a2-{suffix}@example.sg", password=_PW, full_name="P340 A2"
    )


@pytest.mark.django_db(transaction=True)
def test_confirm_enrollment_outside_a_request_transaction_answers_the_typed_refusal() -> None:
    user = _user()

    with pytest.raises(ValidationError) as excinfo:
        mfa_service.confirm_enrollment(user, "000000", _PW)

    assert excinfo.value.code == "no_pending_enrollment"


@pytest.mark.django_db(transaction=True)
def test_regenerate_recovery_codes_outside_a_request_transaction_answers_the_typed_refusal() -> (
    None
):
    user = _user()

    with pytest.raises(ValidationError) as excinfo:
        mfa_service.regenerate_recovery_codes(user)

    assert excinfo.value.code == "mfa_not_enabled"


@pytest.mark.django_db(transaction=True)
def test_the_locking_reads_never_raise_transaction_management_error() -> None:
    """The guard for the class itself: neither seam may surface the
    framework's lock-outside-transaction error to a caller."""
    user = _user()

    for call in (
        lambda: mfa_service.confirm_enrollment(user, "000000", _PW),
        lambda: mfa_service.regenerate_recovery_codes(user),
    ):
        try:
            call()
        except TransactionManagementError as exc:  # pragma: no cover — the RED shape
            raise AssertionError(f"lock taken outside a transaction: {exc}") from exc
        except ValidationError:
            pass
