"""P259 Wave A — the p243 insertion fix (report 7's C1 deeper ask;
the P258 plan's REGISTERED follow-on, re-validated at source).

**Validated at source (position-proven this session):**
`apply_p243_rung.py:92-95` extracts `-- P243. The five-report
validation rung` (offset 489621) → `-- P236. The journal-invariant
backstop rung` (offset 510093) — a 20,472-char span that now
contains FOUR foreign blocks inserted after the script was written:
the P244 ledger rung (offset 497828 — full DDL), the P245 linkage
rung (500872 — full DDL), the §P258 composite-FK block (501794 —
full DDL), and P243's own trailing evidence region (prose). A p243
re-run drags all four into database A, then fails the era-pinned
45/150 census AFTER the DDL commits — the audit's exact interrupted-
run shape ("a release can report the expected version while ordinary
account, settlement or journal operations encounter an incompatible
schema").

**The fix (the audit's acceptance adapted to the house doctrine):**
(1) the extraction's END fence becomes the P243 block's OWN
trailing separator (the first `-- ─────────────` after the start
marker — the block's own boundary, not the distant P236 header that
later rungs drifted in front of); (2) the shared
`scripts/_extraction_guard.py` module's `guard_foreign_rungs`
refuses any span carrying a `-- P\\d{3}` header other than the
script's own; (3) `apply_p243_rung.py` calls the guard BEFORE any
database is touched.

Rows (RED-first):
- r1  the p243 extraction carries NO foreign rung headers (RED now:
      the span contains P244/P245/P258 headers).
- r2  the extraction's END fence is the block's own trailing
      separator — the span is the P243 block alone (~8KB, not the
      20.5KB four-block span).
- r3  the guard refuses a synthetic span with a foreign header (the
      unit row for `_extraction_guard.guard_foreign_rungs`) and
      admits a clean span.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
P243_SCRIPT = REPO / "scripts" / "apply_p243_rung.py"
GUARD = REPO / "scripts" / "_extraction_guard.py"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"

FOREIGN_HEADER = re.compile(r"-- (?:§)?P\d{3}[. ]")


def _p243_extracted_sql() -> str:
    """Run the script's own `_extract` against the live schema text —
    the exact SQL a re-run would ship to psql."""
    sys.path.insert(0, str(REPO / "scripts"))
    import importlib.util

    spec = importlib.util.spec_from_file_location("apply_p243_rung", P243_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # __main__ guard holds; main() not called
    extracted: str = mod._extract(SCHEMA.read_text(encoding="utf-8"))
    return extracted


class TestTheP243ExtractionFenceP259:
    """The insertion fix's three probes."""

    def test_r1_the_extraction_carries_no_foreign_rung_headers(self) -> None:
        """The extracted SQL must contain no `-- PNNN` header other
        than P243's own — the four-block contamination is the audit's
        interrupted-run source."""
        sql = _p243_extracted_sql()
        foreign = sorted(
            {h.group(0) for h in FOREIGN_HEADER.finditer(sql) if "P243" not in h.group(0)}
        )
        assert not foreign, (
            f"P259 r1: the p243 extraction still carries foreign rung "
            f"headers {foreign} — a re-run would ship their DDL and "
            f"then fail the census AFTER the commit (report 7's C1)"
        )

    def test_r2_the_end_fence_is_the_blocks_own_separator(self) -> None:
        """The extraction's END is the P243 block's own trailing
        separator — the span is the P243 block alone, never the
        20.5KB four-block span the distant P236 header produced."""
        sql = _p243_extracted_sql()
        text = SCHEMA.read_text(encoding="utf-8")
        start = text.index("-- P243. The five-report validation rung")
        # P274 (R1-CRIT-01/R8-AUD-C01, validated at source): the
        # FIRST separator after the start marker is the comment
        # HEADER's own closing border — the pre-P274 fence extracted
        # a comments-only span (60 lines, ZERO executable DDL), so a
        # genuine v1.2.81 upgrade executed NOTHING and aborted at
        # the rider gate. The P274 fence spans to the block's
        # TRAILING separator (after the DDL epilogue) and the span
        # is VERIFIED to carry the executable statements it names.
        assert "ALTER TABLE core.app_user" in sql, (
            "the extracted span carries the token_version DDL"
        )
        assert "uq_settlement_allocation_reverses" in sql, (
            "the extracted span carries the reversal-backstop index DDL"
        )
        assert "enforce_min_two_lines" in sql, (
            "the extracted span carries the journal min-lines trigger DDL"
        )
        ddl_start = text.index("ALTER TABLE core.app_user", start)
        sep = text.index("-- ─────────────", ddl_start)
        own_block = text[start:sep]
        assert len(sql) <= len(own_block) + 200, (
            f"P259 r2: the extraction span is {len(sql)}c — the P243 "
            f"block's own separator-fenced span is {len(own_block)}c; "
            f"the distant P236-header fence is the stale shape "
            f"(the four foreign blocks ride inside it)"
        )
        # the P236 header must NOT be the end marker anymore
        src = P243_SCRIPT.read_text(encoding="utf-8")
        end_fences = re.findall(
            r'end = sql\.index\("([^"\n]+)"', src
        )
        assert end_fences and all("P236" not in fence for fence in end_fences), (
            f"P259 r2: the extractor's end fence(s) {end_fences} must "
            "not be the distant P236 header (four rungs have drifted "
            "in front of it); the block's own trailing separator is "
            "the fence"
        )
        assert any("─────" in fence for fence in end_fences), (
            "P259 r2: the end fence must be the block's own trailing "
            f"separator line; got {end_fences}"
        )

    def test_r3_the_extraction_guard_refuses_foreign_headers(self) -> None:
        """The shared guard: a span carrying a foreign `-- PNNN`
        header REFUSES (the explicit message, before any database is
        touched); a clean span is admitted."""
        sys.path.insert(0, str(REPO / "scripts"))
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "_extraction_guard", GUARD
        )
        assert spec is not None and spec.loader is not None
        guard_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(guard_mod)
        guard = guard_mod.guard_foreign_rungs

        # the clean span: only the own header
        clean = "-- P243. own rung\nCREATE TABLE t();\n"
        assert guard(clean, "P243") is None, (
            "P259 r3: a clean span must be admitted (None — no foreign headers)"
        )
        # the foreign span: a P244 header rides inside
        contaminated = (
            "-- P243. own rung\nCREATE TABLE t();\n"
            "-- P244. foreign\nALTER TABLE t2 ADD c int;\n"
        )
        refused = guard(contaminated, "P243")
        assert refused is not None and "P244" in refused, (
            "P259 r3: the guard must refuse the foreign-header span with "
            "the offending header named"
        )
        # and the apply script itself consults the guard before psql
        src = P243_SCRIPT.read_text(encoding="utf-8")
        assert "guard_foreign_rungs" in src, (
            "P259 r3: apply_p243_rung must call guard_foreign_rungs "
            "before any database is touched"
        )

    def test_r4_the_census_pin_reads_the_live_pair(self) -> None:
        """The live re-run exposed the second half of the audit's
        interrupted-run shape: the script's era-pinned 45/150 census
        refused every LEGITIMATE re-run on the live 48/157 tree. The
        honest probe asserts the CURRENT family pair (the p213/p244
        gates' own shape) with the P243 era recorded as history."""
        src = P243_SCRIPT.read_text(encoding="utf-8")
        # P263 (the audits' DB-01(r11)/C02(r12) era-aware row): the
        # single-pin shape refused every GENUINE v1.2.81 upgrade (the
        # five riders add no table/policy — the era pair 45/150 is
        # the honest post-apply census on a .81 baseline). The gate
        # now admits BOTH pairs; anything else stays drift.
        m = re.search(
            r'census not in \{"(\d+/\d+)", "(\d+/\d+)", "(\d+/\d+)"\}',
            src,
        )
        # P298/Wave C re-aim: the allow-list gained the P285+ current
        # pair (48/158) — the P298 fix closes the false-DRIFT class a
        # current-tree re-run hit (report 2026-12-23_2's M-02).
        assert m is not None, (
            "P263 r4: the era-aware census assertion must exist in "
            "the script (census not in {era, historical, current})"
        )
        assert {
            m.group(1), m.group(2), m.group(3)
        } == {"45/150", "48/157", "48/158"}, (
            f"P298 re-aim: the census pins read "
            f"{m.group(1)}/{m.group(2)}/{m.group(3)} — the era pair "
            "(45/150), the historical re-run pair (48/157), and the "
            "P285+ current pair (48/158) "
            "are BOTH honest; anything else is drift"
        )
        # and the era pair is recorded as history in the message
        # (wrap-tolerant: the pieces may span string-concatenation lines)
        assert "45/150" in src and "historical FROM-pair" in src, (
            "P259 r4: the era pair rides the refusal message as history"
        )
