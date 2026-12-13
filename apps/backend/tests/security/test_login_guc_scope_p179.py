"""P179 / Leg C (audit report 1's AUD-02 = audit report 2's H-04 — the
pre-auth user GUC leaks at SESSION scope, the audit's executed R2
repro, re-confirmed by code read):

``set_login_user_context()`` passed ``set_config('app.current_user_id',
%s, FALSE)`` on BOTH branches — the value survives the transaction and
stays on the pooled connection (CONN_MAX_AGE 600/60), while every other
``set_config`` in the codebase uses ``TRUE`` (the house pattern the
helper's own docstring cites). A later request (or a Celery task) on
the same connection can read the PREVIOUS user's id through the
v1.2.52 owner-conjunct RLS policies — the fail-closed doctrine's own
exception class.

The fix: both branches move to ``TRUE`` (the transaction-scoped set —
the value lives exactly as long as the request transaction that needs
it; the pooled connection is clean afterwards).
"""

from __future__ import annotations

import pytest
from django.db import connection, transaction

from tests.security.test_webauthn_p139 import _OLD_PW, LOGIN, _enroll_totp

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture(autouse=True)
def _cleanup_the_committed_world():
    """transaction=True (real commits) + the SQL-first unmanaged models:
    pytest-django's flush never touches the domain schemas, so this
    module owns its cleanup (the P147 precedent) — the MFA rows, the
    blacklist tokens, the user, and the totp-family audit rows the
    login ceremony commits would otherwise pollute later count-based
    suites (the P136 audit-trail row counts committed rows too).
    """
    yield
    from django.db import connection

    with connection.cursor() as cursor:
        # the replication-role housekeeping mode (the journal
        # immutability trigger blocks the plain ORM delete)
        cursor.execute("SET session_replication_role = replica")
        for statement in (
            "DELETE FROM audit.event_log WHERE entity_table IN "
            "('totp_device', 'totp_recovery_code')",
            "DELETE FROM core.totp_recovery_code",
            "DELETE FROM core.totp_device",
            "DELETE FROM public.token_blacklist_outstandingtoken",
            "DELETE FROM public.token_blacklist_blacklistedtoken",
            "DELETE FROM core.app_user",
        ):
            cursor.execute(statement)
        cursor.execute("SET session_replication_role = DEFAULT")


def _guc() -> str | None:
    """The pooled connection's live GUC value (None when unset)."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_setting('app.current_user_id', true)")
        return cursor.fetchone()[0]


class TestTheLoginGucScopeP179:
    def test_the_guc_does_not_survive_the_login_request(self, api_client, test_user) -> None:
        """R2 (the audit's executed repro, RED at base): the login
        request (which refuses mfa_required mid-flight) leaves NO
        ``app.current_user_id`` on the pooled connection — the
        session-scoped leak is gone."""
        with transaction.atomic():
            _enroll_totp(test_user)
        response = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == 401, "the mfa_required mid-flight refusal"
        value = _guc()
        assert value in (None, ""), (
            "LEAK: app.current_user_id="
            f"{value!r} persists on the pooled connection (AUD-02/H-04)"
        )

    def test_the_guc_does_not_survive_a_completed_login(self, api_client, test_user) -> None:
        """The completed-login half: a login that MINTS tokens (the
        happy TOTP path) also leaves the connection clean — the leak
        never depended on the refusal path."""
        from tests.security.test_webauthn_p139 import _next_totp_code

        with transaction.atomic():
            secret = _enroll_totp(test_user)
        code = _next_totp_code(secret)  # the anti-replay budget's own row
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": _OLD_PW,
                "totp_code": code,
            },
            format="json",
        )
        assert response.status_code == 200, f"the happy login: {response.data}"
        value = _guc()
        assert value in (None, ""), (
            f"LEAK after a completed login: {value!r}"
        )

    def test_the_service_seam_itself_sets_transaction_scope(self) -> None:
        """The source pin: both ``set_config`` sites carry ``true`` (the
        transaction-scoped house pattern — the docstring's own cited
        convention); the session-scoped SQL form is gone."""
        from pathlib import Path

        source = Path(
            "apps/core/services/mfa_service.py"
        ).read_text(encoding="utf-8")
        body = source.split("def set_login_user_context")[1].split("\ndef ")[0]
        assert body.count(
            "set_config('app.current_user_id', %s, true)"
        ) == 2, "both branches carry the transaction-scoped form"
        assert (
            "set_config('app.current_user_id', %s, false)" not in body
        ), "a session-scoped set_config survives in the helper (AUD-02)"
