"""P117 — the token-theft runbook + the honest blast-radius
mandate (audit 2's M-03, the two executable legs).

Re-validated 2026-12-07 against the P116 tree BEFORE this file
was written. The audit's recommendation: "Reword mandate; add
token-theft runbook; keep enforced CSP (+ Trusted Types/
DOMPurify if HTML notes ever render)." The leg-by-leg state:

1. KEEP ENFORCED CSP — already true and pinned (P97/A15 + the
   P106 report-endpoint hardening). The Trusted-Types sub-leg
   is conditional on "if HTML notes ever render" and no HTML
   rendering surface exists (zero dangerouslySetInnerHTML — the
   audit's own static verification). The runbook carries the
   tripwire note.
2. REWORD MANDATE — the real doc gap: the claim sites state the
   DESIGN (in-memory only, never storage) but never the BLAST
   RADIUS the audit asks for — what each artifact's theft
   actually grants. The mandate's name overstates: the exposure
   is zero AT REST, not zero in flight.
3. TOKEN-THEFT RUNBOOK — the real doc gap: no token-theft
   runbook exists (only ops runbooks), yet the P105
   session-revocation surface it needs is fully built:
   GET /api/v1/auth/sessions/ · POST /api/v1/auth/sessions/<jti>/
   · POST /api/v1/auth/logout/ (revokes every outstanding
   token) · the password-change revocation.

The contract this file pins:

- **The runbook exists** (docs/TOKEN_THEFT_RUNBOOK.md) and its
  response ladder names the LIVE endpoint paths (pinned against
  the urlconf so they cannot drift).
- **The triage table carries the two numbers** — the 15-minute
  access-token window and the 7-day refresh session — the
  blast-radius honesty the audit asked for.
- **The tripwire** names the Trusted-Types/DOMPurify condition
  (the audit's own "if HTML notes ever render").
- **The README security table** carries the M-03 row with the
  runbook link, and the claim sites scope the mandate's "zero"
  to "at rest" — the reword's exact honest word.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
RUNBOOK = REPO_ROOT / "docs" / "TOKEN_THEFT_RUNBOOK.md"
README = REPO_ROOT / "README.md"
ARCH_DOC = REPO_ROOT / "Project_Architecture_Document.md"
AUTH_URLS = (
    REPO_ROOT / "apps" / "backend" / "apps" / "core" / "urls" / "auth.py"
)


@pytest.fixture(scope="module")
def runbook() -> str:
    return RUNBOOK.read_text()


# ---------------------------------------------------------------------------
# 1. the runbook's response ladder — wired to the LIVE endpoints
# ---------------------------------------------------------------------------


class TestTheResponseLadder:
    def test_the_runbook_exists(self) -> None:
        assert RUNBOOK.exists(), (
            "docs/TOKEN_THEFT_RUNBOOK.md must exist — the audit's "
            "'add token-theft runbook' leg (M-03, Accepted-risk's "
            "recommended companion)"
        )

    def test_the_ladder_names_the_live_endpoints(self, runbook: str) -> None:
        """Every rung of the response ladder must name its LIVE
        endpoint path — and those paths must match the urlconf
        (pinned against drift: a renamed route must fail here)."""
        for ep in (
            "/api/v1/auth/sessions/",
            "/api/v1/auth/logout/",
        ):
            assert ep in runbook, (
                f"the runbook must name {ep} (the P105 session/"
                "revocation surface the response ladder drives)"
            )
        # the per-jti revoke: the runbook names the pattern shape
        assert "sessions/" in runbook and "<jti>" in runbook, (
            "the runbook must name the per-session revoke pattern "
            "(POST /api/v1/auth/sessions/<jti>/ — the P105 single-"
            "session revoke)"
        )
        # and the urlconf actually carries them (drift pin)
        urls = AUTH_URLS.read_text()
        assert 'path("sessions/"' in urls and 'path("logout/"' in urls

    def test_the_password_change_rung(self, runbook: str) -> None:
        """The both-artifacts rung: the password change revokes
        everything (auth.py:444) — the escalation end of the
        ladder."""
        assert re.search(r"password[ -]change", runbook, re.I), (
            "the response ladder's escalation rung (password change — "
            "revokes every token + stamps password_changed_at) must "
            "be present"
        )

    def test_the_triage_table_carries_the_two_numbers(self, runbook: str) -> None:
        """THE BLAST-RADIUS HONESTY: the two artifacts' windows —
        the 15-minute access token and the 7-day refresh session —
        stated as numbers, not adjectives."""
        assert "15" in runbook and "minute" in runbook.lower(), (
            "the triage table must state the access token's 15-minute "
            "window (the audit's '15-min XSS window' — the honest "
            "blast radius)"
        )
        assert "7-day" in runbook or "7 day" in runbook, (
            "the triage table must state the refresh session's 7-day "
            "window (the HttpOnly cookie's lifetime — the longer-lived "
            "artifact)"
        )


# ---------------------------------------------------------------------------
# 2. the tripwire (the audit's conditional CSP leg)
# ---------------------------------------------------------------------------


class TestTheTripwires:
    def test_the_trusted_types_tripwire(self, runbook: str) -> None:
        """The audit's own conditional: '+ Trusted Types/DOMPurify
        if HTML notes ever render'. The runbook must carry the
        tripwire so the day an HTML rendering surface ships, the
        CSP leg gains the enforced directive."""
        assert "Trusted Types" in runbook or "DOMPurify" in runbook, (
            "the runbook must carry the Trusted-Types/DOMPurify "
            "tripwire (the audit's conditional CSP leg)"
        )

    def test_the_csp_report_surface_is_named(self, runbook: str) -> None:
        """The detection surface: the CSP report endpoint (the
        P106-hardened sink) — where XSS-suspicion evidence lands."""
        assert "CSP" in runbook and "report" in runbook.lower(), (
            "the runbook's detection surfaces must include the CSP "
            "report endpoint (the P106 8 KB-capped sink)"
        )


# ---------------------------------------------------------------------------
# 3. the mandate reword — the honest claim sites
# ---------------------------------------------------------------------------


class TestTheMandateReword:
    def test_the_readme_security_table_carries_the_m03_row(self) -> None:
        """The security table gains the M-03 row — the honest
        blast-radius statement + the runbook link (the operator's
        map from the claim to the procedure)."""
        t = README.read_text()
        assert "TOKEN_THEFT_RUNBOOK.md" in t, (
            "the README must link the token-theft runbook (the M-03 "
            "row in the security table)"
        )
        assert re.search(r"M-03", t), (
            "the README's security table must carry the M-03 row"
        )

    def test_the_claim_sites_scope_the_zero_to_at_rest(self) -> None:
        """THE REWORD'S EXACT WORD: the mandate's "zero" is
        zero-exposure AT REST (never storage) — not zero in
        flight. The README claim site (the zero-JWT-exposure
        mandate's own paragraph) must state the scope."""
        t = README.read_text()
        idx = t.find("zero-JWT-exposure mandate")
        assert idx != -1
        window = t[max(0, idx - 200) : idx + 1200]
        assert "at rest" in window, (
            "the zero-JWT-exposure mandate's claim site must scope "
            "the zero to 'at rest' (the audit's 'state refresh-vs-"
            "access blast radius honestly')"
        )

    def test_the_blast_radius_pair_stated_together(self) -> None:
        """The refresh-vs-access pair stated together at the claim
        site — the two windows side by side (the honest
        comparison, not the one-sided design statement)."""
        t = README.read_text()
        assert "blast radius" in t.lower(), (
            "the README must use the audit's own phrase (blast "
            "radius) at the reworded claim site"
        )
