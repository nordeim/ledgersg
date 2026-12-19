"""P261 Wave A — the class-map closure (the immunity oracle).

**The register:** the P260 plan documented the signature-slice and
inline families as "immune by construction" — a claim, not an
oracle. The P260 lesson (the P259 survey's short-lookahead classifier
mis-called three real insertions as prose) demanded the same honest
re-verification before the register closes. This module pins the
re-verification's three findings as machine-checked rows so the
class map can never silently rot.

Rows (RED-first):
- r1  the signature-slice family's live extractions admit under the
      guard (zero column-0 foreign headers inside their self-`$$;`
      fences);
- r2  the inline family extracts no schema span (the source-scan
      invariant: the only schema reads are the p253 checksum-bytes;
      everything else is inline SQL);
- r3  the sabotage row: a synthetic signature-slice carrying a
      column-0 foreign rung header REFUSES (the guard's teeth hold
      on the immune class too — a future edit that breaks a fence
      is caught, not trusted).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"

# the signature-slice family's live slice targets (p227-bodies + the
# p249 companion — the two scripts whose extractions slice by signature)
SIGNATURES = [
    "journal.prevent_mutation",
    "gst.compute_f5_return",
    "CREATE OR REPLACE FUNCTION audit.append_event(",
]

# the inline family — eight scripts, no schema-span extraction
INLINE_FAMILY = [
    "apply_p229_rung.py",
    "apply_p231_rung.py",
    "apply_p232_rung.py",
    "apply_p233_rung.py",
    "apply_p235_rung.py",
    "apply_p236_rung.py",
    "apply_p239_rung.py",
    "apply_p253_rung.py",
]


def _guard() -> Callable[[str, str], str | None]:
    """Load scripts/_extraction_guard.py by path (the P260 module's
    importlib precedent — the module lives outside the backend package,
    so a bare import is unresolvable to mypy and to pytest's rootdir)."""
    import importlib.util

    guard_path = SCRIPTS / "_extraction_guard.py"
    spec = importlib.util.spec_from_file_location("_extraction_guard_p261", guard_path)
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn: Callable[[str, str], str | None] = mod.guard_foreign_rungs
    return fn


def _slice(text: str, signature: str) -> str:
    """The signature-slice convention: the signature to its OWN $$;."""
    idx = text.index(signature)
    end = text.index("$$;", idx) + len("$$;")
    return text[idx:end]


class TestTheClassMapClosureP261:
    """The three probes of the immunity oracle."""

    def test_r1_the_signature_slice_family_admits_live(self) -> None:
        """The immune family's live extractions admit under the guard —
        zero column-0 foreign headers inside their self-`$$;` fences."""
        guard = _guard()
        text = SCHEMA.read_text(encoding="utf-8")
        refusals = []
        for signature in SIGNATURES:
            sql = _slice(text, signature)
            refusal = guard(sql, "P227")
            if refusal is not None:
                refusals.append((signature[:40], refusal[:60]))
            # the no-foreign-header invariant, checked independently of
            # the guard's own regex so the row cannot pass vacuously
            foreign = [
                m.group(1)
                for m in re.finditer(r"^-- (?:\u00a7)?(P\d{3})[. ]", sql, re.M)
            ]
            if foreign:
                refusals.append((signature[:40], f"foreign headers {foreign}"))
        assert not refusals, (
            f"P261 r1: the signature-slice family's live extractions "
            f"{refusals} — a slice fence has broken (a real insertion "
            f"class contamination) or the signature drifted; both are "
            f"failures to fix"
        )

    def test_r2_the_inline_family_extracts_no_schema_span(self) -> None:
        """The source-scan invariant: the inline family's scripts carry
        no schema-span extraction — the only schema reads are the p253
        checksum-bytes (read_bytes for the seed stamp)."""
        offenders = []
        for fname in INLINE_FAMILY:
            src = (SCRIPTS / fname).read_text(encoding="utf-8")
            # any schema-file TEXT slicing is an extraction surface
            if re.search(r"database_schema\.sql[\"']?\s*\)?\.read_text", src):
                offenders.append(f"{fname}: schema text read")
            # p253's read_bytes checksum is the sanctioned exception
            if "read_bytes" in src and fname != "apply_p253_rung.py":
                offenders.append(f"{fname}: read_bytes")
        assert not offenders, (
            f"P261 r2: the inline family members {offenders} now read "
            f"the schema file — the class map's inline-family claim has "
            f"rotted; either re-verify the new extraction under the "
            f"guard (the P260 doctrine) or fix the drift"
        )

    def test_r3_the_sabotage_row_the_guards_teeth_on_the_immune_class(self) -> None:
        """A synthetic signature-slice carrying a column-0 foreign rung
        header REFUSES — the immune class is guarded by detection, not
        trusted by construction (a future edit that breaks a fence is
        caught)."""
        guard = _guard()
        clean = (
            "CREATE OR REPLACE FUNCTION demo.fn() AS $$\n"
            "BEGIN\n  RETURN NULL;\nEND $$;\n"
        )
        assert guard(clean, "P227") is None, (
            "P261 r3: a clean signature-slice must be admitted"
        )
        sabotaged = (
            "CREATE OR REPLACE FUNCTION demo.fn() AS $$\n"
            "BEGIN\n  RETURN NULL;\nEND $$;\n"
            "-- P221. a foreign rung block that must never ride a slice\n"
            "ALTER TABLE core.demonstration ADD COLUMN rogue INT;\n"
        )
        refusal = guard(sabotaged, "P227")
        assert refusal is not None and "P221" in refusal, (
            "P261 r3: the guard must refuse a signature-slice carrying a "
            "column-0 foreign rung header (the immune class is guarded "
            "by detection, not trusted by construction)"
        )
