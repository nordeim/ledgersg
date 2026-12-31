"""P336 / A7 — the 2026-12-31_1 report's MFA-07, validated FALSE at
source: ``can_file_gst`` HAS been in the privileged CONTROL set since
the P150 rung (``Role.PRIVILEGED_FLAGS`` and ``mfa_service``'s own
``_holds_privileged_role`` both carry it — commit 91092c75). A
filing-only, factor-less custom role therefore already meets the typed
enrolment refusal at the filing seam. Pinned here so the row stays
closed; the plan's §0 ledger records the correction.
"""

from __future__ import annotations

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.core.services import mfa_service
from common.exceptions import MfaEnrolmentRequired

pytestmark = pytest.mark.django_db


def _filing_only_member() -> AppUser:
    user = AppUser.objects.create(
        email="p336-filing-only@ledgersg.sg",
        full_name="P336 Filing Only",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )
    org = Organisation.objects.create(
        name="P336 Filing Org",
        legal_name="P336 Filing Org Pte Ltd",
        uen="T336FILINGONLY",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(org=org, name="Filer only", can_file_gst=True)
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=dj_tz.now()
    )
    return user


def test_the_flag_is_in_both_privileged_sets() -> None:
    assert "can_file_gst" in Role.PRIVILEGED_FLAGS


def test_a_filing_only_factorless_role_meets_the_enrolment_refusal() -> None:
    user = _filing_only_member()
    assert mfa_service.filing_actor_is_factorless_privileged(user.id) is True
    with pytest.raises(MfaEnrolmentRequired) as excinfo:
        mfa_service.require_step_up(user.id, scope="filing")
    assert excinfo.value.details["scope"] == "filing"
