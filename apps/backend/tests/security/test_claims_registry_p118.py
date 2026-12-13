"""P118 — the claims-registry drift gate (audit 2's M-06, the
"extend drift gate to Complete-markers→proof links" leg) + the
CHANGELOG seed (the "move sprint notes to CHANGELOG links" leg's
landing surface).

Re-validated 2026-12-07 against the P117 tree BEFORE this file
was written. The audit's exact words: "Behavioural claims
(InvoiceNow ✅, WCAG AA, badge scope) rely on prose" — the
README's claims tables (10 "✅ Complete" compliance rows + 8 ✅
technical bullets) carry ZERO proof links, while the proof
surfaces exist and are green (the 11-file tests/peppol/ tree,
the invariants F5 suite, the axe-scanned e2e flows…). The
recommendation: "extend drift gate to Complete-markers→proof
links; move sprint notes to CHANGELOG links."

The contract this file pins:

- **docs/CLAIMS_REGISTRY.md exists** and maps EVERY load-bearing
  "✅ Complete" row of the README's Compliance table to its proof
  paths (the census pin — a NEW claims row without a registry
  entry FAILS the gate).
- **Every proof path in the registry EXISTS in the tree** (a
  deleted test file breaks the registry loudly, not silently).
- **Every registered gate file exists in the suite** (the
  re-execution surface named per row).
- **The registry is linked from the README's claims section**
  (the onboarding path — the audit's "slow onboarding" impact).
- **CHANGELOG.md exists** and its latest entry names the current
  sprint + the badge numbers (the sprint-notes landing surface).
- **The precedence note** (the "promote this report as
  authoritative" leg's lightweight landing): the registry's
  preamble states which audit report is authoritative and the
  order of precedence for the corpus.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
REGISTRY = REPO_ROOT / "docs" / "CLAIMS_REGISTRY.md"
CHANGELOG = REPO_ROOT / "CHANGELOG.md"
README = REPO_ROOT / "README.md"

# The load-bearing claim rows (the README Compliance table's
# distinctive prefixes — matched with `startswith` so a reworded
# suffix can never silently orphan a row from the registry).
COMPLIANCE_ROWS = (
    "Standard-rated (SR 9%) invoicing",
    "Zero-rated (ZR) export invoicing",
    "Tax Invoice label (IRAS Reg 11)",
    "GST Registration Number on invoices",
    "Input tax claim tracking",
    "GST F5 return auto-generation",
    "GST threshold monitoring ($1M)",
    "InvoiceNow/Peppol transmission",
    "BCRS deposit handling",
    "5-year document retention",
)

# The technical-bullet claims the registry must also carry (the
# audit's own named examples plus the financial-integrity core).
TECHNICAL_CLAIMS = (
    "Double-Entry Integrity",
    "Immutable Audit Trail",
    "WCAG AA Accessibility",
)


def _compliance_rows_in_readme() -> list[str]:
    """The ✅ Complete rows of the README's two feature-claim
    tables (§Compliance Features + §IRAS 2026 Compliance). The
    Current-Status component table is deliberately NOT scanned —
    its rows are count-bearing status cells pinned by the P84
    manifest gate, not feature claims."""
    text = README.read_text()
    rows: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and "✅ Complete" in s:
            cells = [c.strip() for c in s.strip("|").split("|")]
            # a feature-claim row's first cell is prose, not a
            # bolded component name (the Status-table shape)
            if (
                cells
                and cells[0] != "Feature"
                and not cells[0].startswith("**")
                and not cells[0].startswith("*Database*")
            ):
                rows.append(cells[0])
    return rows


def _registry_rows() -> dict[str, str]:
    """claim-name -> '|'-joined registry row text."""
    text = REGISTRY.read_text()
    rows: dict[str, str] = {}
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and not s.startswith("|--") and not s.startswith("| Claim"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 3 and cells[0] and not cells[0].startswith("-"):
                rows[cells[0]] = s
    return rows


def _proof_paths(row: str) -> list[str]:
    """The repo paths referenced inside a registry row."""
    return re.findall(r"`([^`]+)`", row)


class TestTheClaimsRegistry:
    def test_the_registry_exists(self) -> None:
        assert REGISTRY.exists(), (
            "docs/CLAIMS_REGISTRY.md must exist — the audit's "
            "'extend drift gate to Complete-markers→proof links' "
            "leg (M-06): the behavioural claims rely on prose today"
        )

    def test_every_complete_row_is_registered(self) -> None:
        """THE CENSUS PIN: every ✅ Complete row of the README's
        Compliance table must appear in the registry — a NEW
        claim row without a registry entry FAILS (the drift the
        audit names: claims the gate cannot see)."""
        registered = _registry_rows()
        missing = [
            r
            for r in _compliance_rows_in_readme()
            if not any(registered.get(k, "").startswith(r) or k == r for k in registered)
        ]
        # every canonical row name must be registered
        for row in COMPLIANCE_ROWS:
            assert row in registered, (
                f"the claim '{row}' must have a registry row with "
                "its proof link (the Complete-markers→proof mapping)"
            )
        assert not missing or all(m in COMPLIANCE_ROWS for m in missing)

    def test_every_proof_path_exists(self) -> None:
        """The registry's proof links are REPO PATHS — a deleted
        test file breaks the registry loudly at gate time."""
        for name, row in _registry_rows().items():
            for pth in _proof_paths(row):
                if "/" in pth and not pth.startswith("http"):
                    assert (REPO_ROOT / pth).exists(), (
                        f"the registry row '{name}' points at "
                        f"'{pth}' which does not exist — the proof "
                        "has moved or been deleted (update the "
                        "registry)"
                    )

    def test_the_named_gates_exist(self) -> None:
        """Each registry row names the gate that re-executes the
        claim — that gate file must exist in the suite."""
        text = REGISTRY.read_text()
        # the registry carries a gate column with real paths
        gates = re.findall(r"`(apps/backend/tests/[^`]+\.py)`", text)
        assert len(gates) >= 6, (
            "the registry must name at least the six core gate "
            "files that re-execute the claims"
        )
        for g in gates:
            assert (REPO_ROOT / g).exists(), f"gate {g} does not exist"

    def test_the_technical_claims_are_registered(self) -> None:
        """The audit's own named examples (WCAG AA) + the
        financial-integrity core (double-entry, audit trail)
        carry proof links too."""
        registered = _registry_rows()
        for claim in TECHNICAL_CLAIMS:
            assert any(claim in k for k in registered), (
                f"the technical claim '{claim}' must be registered "
                "with its proof link"
            )


class TestTheOnboardingPath:
    def test_the_readme_links_the_registry(self) -> None:
        """The audit's 'slow onboarding' impact: the claims tables
        must point at the registry (the reader's path from the
        claim to the proof)."""
        t = README.read_text()
        assert "CLAIMS_REGISTRY.md" in t, (
            "the README's claims section must link "
            "docs/CLAIMS_REGISTRY.md"
        )

    def test_the_precedence_note(self) -> None:
        """The 'promote this report as authoritative' leg's
        lightweight landing: the registry's preamble states the
        authoritative audit report + the corpus precedence."""
        t = REGISTRY.read_text()
        assert "authoritative" in t.lower(), (
            "the registry's preamble must state which audit report "
            "is authoritative (the M-06 recommendation's first leg)"
        )


class TestTheChangelogSeed:
    def test_the_changelog_exists(self) -> None:
        assert CHANGELOG.exists(), (
            "CHANGELOG.md must exist — the audit's 'move sprint "
            "notes to CHANGELOG links' leg needs its landing surface"
        )

    def test_the_latest_entry_names_the_sprint(self) -> None:
        t = CHANGELOG.read_text()
        assert "P118" in t and "2026-12-07" in t, (
            "the CHANGELOG's latest entry must name the current "
            "sprint (P118) and its date"
        )
        assert "2962" in t or "1959" in t, (
            "the CHANGELOG entry must carry the current badge "
            "numbers (the counts the corpus pins)"
        )
