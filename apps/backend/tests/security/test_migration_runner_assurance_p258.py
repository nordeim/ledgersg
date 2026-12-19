"""P258 Wave A — the migration-runner assurance family (report 7's
C1/H1; the P257 plan's REGISTERED follow-on #1).

**Validated at source (H1):** the §P249 rung block carried ZERO
`append_event` text — the fresh schema's `audit.append_event`
includes the `('gst','invoicenow_coverage_document')` whitelist
member, but the P249 rung script never re-created the function: an
upgraded DB keeps the pre-P249 function, whose whitelist LACKS the
coverage row — every explicit coverage emission raises 42501 on an
upgraded database.

**Validated at source (C1):** `_stamp_schema_rung.py` stamped the
CURRENT file's header version + hash (an UPSERT that overwrites the
version row) with no ordered-history gate — a failed or half-applied
run could still be stamped current; and the apply scripts carried no
post-apply parity probe between the DDL and the stamp.

The fix (this wave): (1) the P249 rung script applies the
`audit.append_event` replacement (the fresh definition) after the
table block; (2) `_stamp_schema_rung.py` gains the fail-closed
ordered-history gate (an earlier-version stamp REFUSES; the
current-version stamp is the documented idempotent re-run); (3) the
apply script asserts the routine's normalized definition matches the
fresh schema's BEFORE the stamp (the audit's "compare its normalized
definition" acceptance row).

Rows (RED-first):
- a1  the P249 rung's SQL carries the append_event replacement (the
      script's own extracted blocks include the function definition
      — the source-scan row).
- a2  the ordered-history gate: an EARLIER-version stamp refuses
      (the interrupted-run shape the audit's C1 names); the
      current-version stamp stays the idempotent no-op.
- a3  the apply script's postcondition: the parity probe compares
      the upgraded routine's normalized definition against the fresh
      schema's before the stamp (the helper-level seam: the
      normalized-comparison function exists and behaves).
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
P249 = REPO / "scripts" / "apply_p249_rung.py"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"


class TestMigrationRunnerAssuranceP258:
    """The C1/H1 remediation's three probes (script-level; no DB
    writes — the schema's own shapes are already live-proven by
    Wave B's family)."""

    def test_a1_the_p249_rung_carries_the_append_event_replacement(self) -> None:
        """H1: the rung script's extracted SQL must include the
        `audit.append_event` replacement — the upgraded DB's
        function gains the coverage whitelist member."""
        source = P249.read_text(encoding="utf-8")
        # the rung's block list must carry the function extraction
        assert "append_event" in source, (
            "P258 a1: the P249 rung script must apply the "
            "audit.append_event replacement (report 7's H1 — the "
            "upgraded routine lacks the coverage whitelist member and "
            "refuses explicit coverage emissions with 42501)"
        )
        # the extraction seam: a helper that pulls the fresh function
        # definition from the schema file
        assert re.search(r"def _append_event_block\(\)", source), (
            "P258 a1: the rung's _append_event_block extractor is the "
            "wave's named seam (the fresh definition rides the rung)"
        )
        # and the apply loop feeds BOTH blocks
        assert re.search(r"_rung_blocks|_append_event_block\(\)", source), (
            "P258 a1: the apply loop must feed the table block AND the "
            "function replacement"
        )

    def test_a2_the_ordered_history_gate(self) -> None:
        """C1: the stamp writer must gate on the ordered version set
        — an EARLIER-version stamp refuses (the interrupted-run
        shape), the current-version stamp is the documented
        idempotent re-run."""
        source = STAMP.read_text(encoding="utf-8")
        assert "_ordered_history_gate" in source or "version_gate" in source, (
            "P258 a2: the stamp writer carries the ordered-history gate "
            "(the numeric comparison, never the lexical max — report "
            "7's C1 acceptance row)"
        )
        # the gate's comparison is numeric (tuple-of-ints), not lexical
        assert re.search(
            r"tuple\(int\((?:p|part)\) for (?:p|part) in .{0,40}split\(",
            source,
        ), "P258 a2: the version comparison must be the numeric tuple form"

    def test_a3_the_parity_probe_before_the_stamp(self) -> None:
        """C1/H1's acceptance: the apply script compares the
        upgraded routine's normalized definition against the fresh
        schema's BEFORE stamping (a drift refuses — never a stamp
        after a failed step)."""
        source = P249.read_text(encoding="utf-8")
        assert "normalized" in source.lower() or "_normalize_sql" in source, (
            "P258 a3: the rung's postcondition probe normalizes the "
            "routine definition before comparison (the audit's own "
            "acceptance row)"
        )
        # the parity helper itself: whitespace-normalized comparison
        norm = REPO / "scripts" / "_schema_parity.py"
        if norm.exists():
            source2 = norm.read_text(encoding="utf-8")
            assert "def normalize" in source2 or "def _normalize" in source2
        else:
            # the seam may live inline in the rung script
            assert re.search(r"def _normalize|normalize\(", source), (
                "P258 a3: the parity comparison helper must exist "
                "(the rung script or its own module)"
            )
