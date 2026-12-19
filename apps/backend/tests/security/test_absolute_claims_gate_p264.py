"""P264 Wave F3 (PR-2's FIX-14 / PR-3's FIX-14) — the absolute
security-claims gate.

The validated finding (this sandbox at ``200d8aca``): the live
GitHub repository description claims "100% secure" — an absolute
claim contradicted by the repository's OWN registered limits (the
tenant GUC caller can read any organisation's rows; the dev/demo
postures are intentional). The phrase does NOT appear in any tracked
CLAIM surface today (audited: README, SECURITY, AGENTS, CLAUDE,
CLAIMS_REGISTRY, the poster) — it lives only in the audit/PR
artifacts that QUOTE the finding (historical evidence, never edited)
and in the GitHub repo description itself (NOT a tracked file — the
owner's action, noted in the P264 plan's register).

This gate makes reintroduction FAIL the suite: the banned pattern
may not appear in any product claims surface. The historical audit
artifacts are deliberately OUT of scope — they quote the finding as
evidence, exactly as this module's docstring does.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]

# the claim surfaces — the product's own marketing and onboarding
# prose. NOT the historical audit/PR artifacts (they quote the
# finding as evidence; editing evidence is never the remedy).
CLAIM_SURFACES = (
    "README.md",
    "SECURITY.md",
    "AGENTS.md",
    "CLAUDE.md",
    "docs/CLAIMS_REGISTRY.md",
    "docs/ledgersg_poster.html",
)

_BANNED = re.compile(r"100%\s*secure", re.IGNORECASE)


class TestAbsoluteClaimsGateP264:
    def test_no_absolute_security_claims_in_the_claim_surfaces(self) -> None:
        offenders: list[str] = []
        for rel in CLAIM_SURFACES:
            path = REPO / rel
            if not path.exists():
                # SECURITY.md may not exist yet — its absence is not
                # this gate's finding (the registry covers it).
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if _BANNED.search(text):
                offenders.append(rel)
        assert offenders == [], (
            "the absolute security claim is banned from the product "
            f"claims surfaces (found in: {offenders}) — the repository's "
            "own registered limits (the tenant GUC posture, the dev/demo "
            "environments) contradict any '100% secure' wording; scope "
            "the claim to the threat model instead (SECURITY.md's "
            "registered limits)"
        )

    def test_the_registry_carries_the_gate_row(self) -> None:
        """The claims registry names this gate — the reintroduction
        failure is a REGISTERED behavior, not a surprise."""
        registry = (REPO / "docs" / "CLAIMS_REGISTRY.md").read_text(
            encoding="utf-8"
        )
        assert "test_absolute_claims_gate_p264" in registry, (
            "docs/CLAIMS_REGISTRY.md must register the absolute-claims "
            "gate (the P264/F3 row)"
        )
