"""P179 / Leg I (audit report 1's AUD-04 — the MFA-enrolment remedy
points at a NON-EXISTENT endpoint, `/api/v1/auth/mfa/enroll/` — a 404):

The real enrolment route is ``POST /api/v1/auth/mfa/`` (the URL
table's own row; DEPLOYMENT §12.9 documents the same). Two service
sites carried the dead URL — ``org_policy_service.ENROLMENT_ENDPOINT``
(the 403 details + the login refusal message) and ``mfa_service``'s
inline enrolment detail — and three tests pinned the WRONG string,
so the defect was protected by the suite.
"""

from __future__ import annotations


class TestTheEnrolmentUrlP179:
    def test_the_enrolment_endpoint_constant_is_a_live_route(self) -> None:
        """RED at base: ``ENROLMENT_ENDPOINT`` must resolve against the
        live URL table (the instructed action must EXIST — a remedy
        that 404s is a dead end for exactly the population the gate
        targets)."""
        from django.urls import resolve

        from apps.core.services.org_policy_service import ENROLMENT_ENDPOINT

        match = resolve(ENROLMENT_ENDPOINT)
        assert match.func is not None or match.view_name is not None, (
            f"the enrolment remedy URL {ENROLMENT_ENDPOINT!r} is not a "
            "mounted route (AUD-04: the instructed action 404s)"
        )
        assert "mfa" in ENROLMENT_ENDPOINT

    def test_the_mfa_service_detail_carries_the_live_route(self) -> None:
        """The mfa_service enrolment detail's inline URL (the 403
        body's own remedy) — the same rule (the quoted literal is the
        code value; the comments carry the historical narrative)."""
        from pathlib import Path

        source = Path("apps/core/services/mfa_service.py").read_text(
            encoding="utf-8"
        )
        assert '"enrolment": "/api/v1/auth/mfa/"' in source, (
            "the inline enrolment detail points at the live route"
        )
        assert '"/api/v1/auth/mfa/enroll/"' not in source, (
            "the dead /mfa/enroll/ literal survives in mfa_service (AUD-04)"
        )

    def test_org_policy_source_carries_no_dead_url(self) -> None:
        """The org_policy_service's own message sites (the login
        refusal + the 403 details) reference the live route only."""
        from pathlib import Path

        source = Path(
            "apps/core/services/org_policy_service.py"
        ).read_text(encoding="utf-8")
        assert '"/api/v1/auth/mfa/enroll/"' not in source, (
            "the dead /mfa/enroll/ literal survives in org_policy_service (AUD-04)"
        )
        assert 'ENROLMENT_ENDPOINT = "/api/v1/auth/mfa/"' in source, (
            "the constant points at the live route"
        )
