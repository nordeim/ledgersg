"""P260 Wave A — the family-wide _extraction_guard adoption (the
P259 plan's REGISTERED follow-on, executed this session).

**The register (this session's own 18-script survey):** the
marker-pair extractors are the insertion-class surface — p240, p241,
p242, p243 (guarded at P259), p244, p245, p249, p251. The seven
un-guarded ones are verified CLEAN at this tree, but a future rung
inserted inside any span would ship silently on a re-run. The
signature-slice family (p227 `_bodies`, p228 `extract_twin` —
slices ending at the function's own `$$;`) and the inline-SQL
family (p229-p239, p253) are immune by construction.

**The adoption shape:** every marker-pair extractor consults
`_extraction_guard.guard_foreign_rungs` at its apply/psql boundary
BEFORE any database is touched — the P259 doctrine, now the family
doctrine.

Rows (RED-first):
- r1  every marker-pair extractor (the 8, including p243) carries
      the guard consultation in its source (the family-scan row).
- r2  the guard admits each of the 7 scripts' LIVE extractions
      (executed against the current schema — None for every one).
- r3  the refusal path is live: a synthetic foreign-header span
      refuses (the unit row, the P259 r3 shape pinned for the
      family).
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
GUARD = SCRIPTS / "_extraction_guard.py"

# the marker-pair extractor family (the insertion-class surface)
FAMILY = {
    "P240": SCRIPTS / "apply_p240_rung.py",
    "P241": SCRIPTS / "apply_p241_rung.py",
    "P242": SCRIPTS / "apply_p242_rung.py",
    "P243": SCRIPTS / "apply_p243_rung.py",
    "P244": SCRIPTS / "apply_p244_rung.py",
    "P245": SCRIPTS / "apply_p245_rung.py",
    "P249": SCRIPTS / "apply_p249_rung.py",
    "P251": SCRIPTS / "apply_p251_rung.py",
}


def _load(path: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # __main__ guards hold; main() not called
    return mod


def _guard() -> Callable[[str, str], str | None]:
    sys.path.insert(0, str(SCRIPTS))
    mod = _load(GUARD, "_extraction_guard_p260")
    fn: Callable[[str, str], str | None] = mod.guard_foreign_rungs
    return fn


def _live_extraction(own: str) -> str:
    """Run the script's own extractor against the live schema text."""
    mod = _load(FAMILY[own], f"apply_{own.lower()}_rung_p260")
    if hasattr(mod, "_extract"):
        extracted: str = mod._extract(SCHEMA.read_text(encoding="utf-8"))
        return extracted
    if hasattr(mod, "_rung_blocks"):
        blocks = mod._rung_blocks()
        joined: str = "\n".join(blocks)
        return joined
    rung: str = mod._rung_sql()
    return rung


class TestTheFamilyGuardAdoptionP260:
    """The three probes of the family-wide adoption."""

    def test_r1_every_marker_pair_extractor_carries_the_guard(self) -> None:
        """The source-scan row: each of the 8 scripts' text carries
        the guard consultation at its apply boundary."""
        missing = []
        for own, path in FAMILY.items():
            src = path.read_text(encoding="utf-8")
            if "guard_foreign_rungs" not in src:
                missing.append(own)
        assert not missing, (
            f"P260 r1: the marker-pair extractor family members "
            f"{missing} do not consult guard_foreign_rungs — a future "
            f"rung inserted inside their spans would ship silently on "
            f"a re-run (report 7's C1 insertion class)"
        )

    def test_r2_the_guard_admits_every_live_extraction(self) -> None:
        """The family is clean today: each of the 7 previously
        un-guarded scripts' LIVE extraction is admitted (None) —
        the adoption changes no behavior for clean spans."""
        guard = _guard()
        refusals = []
        for own in FAMILY:
            sql = _live_extraction(own)
            refusal = guard(sql, own)
            if refusal is not None:
                refusals.append((own, refusal[:60]))
        assert not refusals, (
            f"P260 r2: the guard refuses the live extractions "
            f"{refusals} — either the extraction spans are contaminated "
            f"at this tree (a real insertion bug) or the guard is "
            f"mis-parameterized; both are failures to fix"
        )

    def test_r3_the_refusal_path_is_live_for_the_family(self) -> None:
        """The unit row (the P259 r3 shape, pinned for the family):
        a synthetic foreign-header span refuses with the offending
        header named; a clean span is admitted."""
        guard = _guard()
        clean = "-- P244. own rung\nCREATE TABLE t();\n"
        assert guard(clean, "P244") is None, (
            "P260 r3: a clean span must be admitted (None)"
        )
        contaminated = (
            "-- P244. own rung\nCREATE TABLE t();\n"
            "-- P251. foreign\nALTER TABLE t2 ADD c int;\n"
        )
        refusal = guard(contaminated, "P244")
        assert refusal is not None and "P251" in refusal, (
            "P260 r3: the guard must refuse the foreign-header span "
            "with the offending header named"
        )
        # and every family script exits BEFORE psql on refusal: the
        # guard consultation precedes the first psql invocation in
        # each script's apply/main flow (the source-order row)
        for own, path in FAMILY.items():
            src = path.read_text(encoding="utf-8")
            guard_site = src.find("guard_foreign_rungs(")
            assert guard_site != -1, f"P260 r3: {own} lost the guard call"
            # the guard call must precede the first subprocess/psql launch
            psql_site = src.find("subprocess.run")
            assert psql_site == -1 or guard_site < psql_site, (
                f"P260 r3: {own}'s guard call must precede the first "
                f"psql invocation (the refusal happens before any "
                f"database is touched)"
            )
