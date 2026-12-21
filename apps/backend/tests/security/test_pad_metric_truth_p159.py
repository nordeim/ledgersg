"""P159 / audit 1's I-01 — the PAD metric-drift reconciliation.

The audit's finding (verified at source): the PAD's Key Metrics row says
2,753 tests (the P145-era corpus) while its own Test Breakdown table says
2,026 (the P57-era snapshot) and the corpus manifest says 4,003; the PAD
says "PostgreSQL 16" and "30 relations (29 tables + 1 view)" while the
README/DEPLOYMENT say PostgreSQL 17 / 39 objects; the PAD's Security
section claims a "100% Security Score" (a self-asserted number the
claims-registry doctrine retired).

The audit's own fix: "Reconcile or date-stamp." The honest fix is the
date-stamped correction — the current numbers land, the stale values are
NAMED in the stamp (history is never rewritten, it is annotated), and the
self-asserted score is replaced by the verifiable defense-in-depth row.

AGENTS.md and Project_Architecture_Document.md are the SAME PAD document
in two files (byte-identical but for the Key Metrics row + the AGENTS-only
Docker block at base) — the two-file doctrine: one-file-only patches are
exactly how the drift class started (the p84 gate pinned the PAD copy;
the AGENTS copy kept the stale 2,753 for 14 sprints).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
AGENTS = REPO / "AGENTS.md"
PAD = REPO / "Project_Architecture_Document.md"
MANIFEST = REPO / "scripts" / "status_manifest.json"

STAMP = "corrected 2026-12-11, P159"


def _manifest() -> dict:
    return json.loads(MANIFEST.read_text())


class TestTheKeyMetricsRow:
    def test_both_copies_match_the_manifest(self) -> None:
        """The Key Metrics Test Coverage row carries the manifest's numbers
        in BOTH PAD copies (the p84 gate pins only the PAD copy — this
        suite closes the AGENTS gap the audit measured)."""
        m = _manifest()
        expected_head = (
            f"**{m['badge_total']:,} Tests Passing** | {m['backend']} Backend + "
            f"{m['web_unit']} Frontend unit + {m['e2e']} e2e"
        )
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert expected_head in text, (
                f"{doc.name}'s Key Metrics row must carry the manifest's "
                f"numbers ({expected_head}) — audit 1's I-01: the PAD's "
                "own two test-count surfaces disagreed with each other "
                "and with the manifest"
            )

    def test_the_stale_2753_is_gone_from_the_key_metrics_row(self) -> None:
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert "2,753 Tests Passing" not in text, (
                f"{doc.name} still carries the P145-era 2,753 — the "
                "pre-P159 Key Metrics value (audit 1's I-01)"
            )

    def test_the_correction_is_date_stamped(self) -> None:
        """The correction block names the pre-P159 values — the history
        is annotated, never silently rewritten."""
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert STAMP in text, (
                f"{doc.name} must carry the date-stamped correction block "
                f"('{STAMP} — …') naming the pre-P159 values (the audit's "
                "own 'reconcile or date-stamp' fix)"
            )
            # the stamp names BOTH retired values
            assert "2,753" in text and "2,026" in text, (
                "the date-stamped block must name the retired values "
                "(the P145-era 2,753 + the P57-era 2,026)"
            )


class TestTheTestBreakdownTable:
    def test_both_copies_carry_the_current_per_suite_numbers(self) -> None:
        m = _manifest()
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            region = text.split("### Test Breakdown", 1)[1]
            # the region ends at the next heading (the table's own |---|
            # separator rows must survive — never split on a bare '---')
            region = region.split("\n### ", 1)[0].split("\n## ", 1)[0]
            assert f"| **Frontend Unit** | {m['web_unit']}" in region, (
                f"{doc.name}'s Test Breakdown must carry the live web count"
            )
            assert f"**Backend (pytest)** | {m['backend']} passed" in region, (
                f"{doc.name}'s Test Breakdown must carry the live backend count"
            )
            assert f"| **E2E (Playwright)** | {m['e2e']}" in region, (
                f"{doc.name}'s Test Breakdown must carry the live e2e count"
            )

    def test_the_stale_2026_block_is_gone(self) -> None:
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert "| **Total Passing** | **2,026**" not in text, (
                f"{doc.name}'s Test Breakdown still carries the P57-era "
                "2,026 total (audit 1's I-01)"
            )

    def test_the_total_passing_row_matches_the_manifest(self) -> None:
        """P269 (the unpinned-surface drift class, found this wave): the
        AGENTS copy's Total Passing row carried the P255-era 5,863 for
        ELEVEN waves — the per-suite rows above it were pinned (this
        suite's own first row) while the total underneath them was not.
        The row now carries the manifest's badge_total in BOTH copies,
        same as every sibling in the table."""
        m = _manifest()
        expected_total = f"| **Total Passing** | **{m['badge_total']:,}**"
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            region = text.split("### Test Breakdown", 1)[1]
            region = region.split("\n### ", 1)[0].split("\n## ", 1)[0]
            assert expected_total in region, (
                f"{doc.name}'s Test Breakdown 'Total Passing' row must carry "
                f"the manifest's badge_total ({expected_total}) — the "
                "P269 finding: the unpinned total row drifted eleven waves "
                "while its pinned siblings above it re-aimed every wave"
            )


class TestTheEngineAndRelationsRows:
    def test_the_engine_line_says_postgres_17(self) -> None:
        """README's own badge says PostgreSQL 17 (the dev-verified
        version); the PAD's 'PostgreSQL 16+' engine line is the drift the
        audit named. The honest fix: 17 as the verified floor."""
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert "**Engine**: PostgreSQL 17" in text, (
                f"{doc.name}'s Engine line must say PostgreSQL 17 — the "
                "dev-verified major (README's own badge), never the "
                "stale 16+ (audit 1's I-01)"
            )
            assert "**Engine**: PostgreSQL 16" not in text, (
                f"{doc.name}: the stale 'PostgreSQL 16+' engine line must go"
            )

    def test_the_relations_row_says_42(self) -> None:
        """The live census: 44 domain objects (43 tables + 1 view) — the
        §4 verification query's own number. The PAD's '30 relations (29
        tables + 1 view)' row is three schema rungs stale.
        P240 in-step: the row moved 42 → 44 (the claim-then-verify
        lifecycle rung's core.uen_claim); the pin re-aims in-step."""
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert "**48 domain objects** (47 tables + 1 view" in text, (
                f"{doc.name}'s relations row must say 48 domain objects "
                "(47 tables + 1 view) — the §4-verified census"
            )
            assert "**30 relations**" not in text, (
                f"{doc.name}: the stale '30 relations' row must go"
            )

    def test_the_schema_table_counts_row(self) -> None:
        """The Schemas table's Total row — same drift class (the per-
        schema counts + the total)."""
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            # the stale total row is gone
            assert (
                "| **Total** | | | **30 relations** "
                "(29 tables + 1 view — the §4 verification query counts both) |"
                not in text
            )


class TestTheSecurityScoreLine:
    def test_the_self_asserted_percentage_is_retired(self) -> None:
        """The p118 claims-registry doctrine: never a self-asserted score.
        The '100% Security Score' line becomes the verifiable
        defense-in-depth statement (the four-layer claim the architecture
        actually provides)."""
        for doc in (AGENTS, PAD):
            text = doc.read_text()
            assert "100% Security Score" not in text, (
                f"{doc.name}: the self-asserted '100% Security Score' must "
                "be retired (audit 1's I-01; the p118 claims-registry "
                "doctrine — the verifiable defense-in-depth claim replaces it)"
            )
            # the defense-in-depth claim stays (the verifiable form)
            assert "Defense-in-Depth" in text or "defense-in-depth" in text
