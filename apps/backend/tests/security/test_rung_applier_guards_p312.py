"""P312 Wave A — the rung appliers' own truth (the P311 register's H-1,
executed this session at HEAD).

The register: ``scripts/apply_p310_rung.py``'s twin-source guard aborts on
every invocation — the ``_RUNG_DDL`` NOTICE rides two adjacent SQL string
literals while the schema file's own §13 v1.2.102 block carries ONE literal;
the guard's normalization only reconciles the ASCII-hyphen/em-dash
difference, never the literal split (executed first-hand: GUARD-RAISES at
HEAD). The rung landed on both live DBs during P310 by the pre-guard DDL
path — the live DBs are NOT stale; the SCRIPT is dead-on-arrival for
existing databases, the exact migration path it exists for.

Rows (RED-first):
- r1  the p310 applier's guard PASSES at HEAD (RED before the literal
      join: the guard raises SystemExit on the drift).
- r2  the family sweep: every ``scripts/apply_p*_rung.py`` that carries a
      twin-source guard imports cleanly and its guard PASSES against the
      schema file (the p312 doctrine: the chain is the populated-upgrade
      drill's own spine — a dead applier anywhere in the chain kills the
      drill).
- r3  the stamp-call shape: the applier's stamper invocation carries the
      ``--rung-version`` ARGV the stamper actually reads (never an
      env-only form — the temp reference's own finding).
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"

# the twin-source guard family (the scripts whose _RUNG_DDL/_guard_rung_copy
# pair byte-compares against the schema's own §13 block; p294 rides the
# shared _rung_pre_flight gate instead — the P307 adoption)
FAMILY = {
    "P295": SCRIPTS / "apply_p295_rung.py",
    "P310": SCRIPTS / "apply_p310_rung.py",
}


def _load(path: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # __main__ guards hold; main() not called
    return mod


def test_r1_p310_guard_passes_at_head() -> None:
    """The Wave A target: after the literal join the guard passes — the
    applier is live for existing databases again."""
    mod = _load(FAMILY["P310"], "apply_p310_rung_p312")
    # the guard is the pure file comparison — no DB dependency
    mod._guard_rung_copy()


def test_r2_the_guard_family_sweep() -> None:
    """Every twin-source applier in the chain imports cleanly and its
    guard passes against the schema file at HEAD."""
    for tag, path in FAMILY.items():
        assert path.is_file(), f"{tag}: the applier is missing"
        mod = _load(path, f"apply_{tag.lower()}_rung_p312")
        guard = getattr(mod, "_guard_rung_copy", None)
        assert guard is not None, f"{tag}: no twin-source guard"
        guard()  # no SystemExit escapes


def test_r3_the_stamp_call_carries_argv() -> None:
    """The stamper reads ``--rung-version`` ARGV (never an env-only form —
    the P311/Wave-E temp reference's own finding: the env-only form made
    the stamp ride the schema file's header, masked only by coincidence)."""
    # the p310 applier itself (the wave's own target):
    src310 = FAMILY["P310"].read_text(encoding="utf-8")
    assert "--rung-version" in src310, (
        "apply_p310_rung: the stamper call must carry the --rung-version "
        "ARGV (the temp reference's finding)"
    )
    # the family doctrine: every applier that invokes the stamper with a
    # literal argv list carries the version argv (never env-only)
    for applier in sorted(SCRIPTS.glob("apply_p*_rung.py")):
        src = applier.read_text(encoding="utf-8")
        if "sys.executable" not in src:
            continue  # delegates elsewhere (the era scripts' shapes)
        m = re.search(
            r"\[\s*sys\.executable,\s*str\(STAMP\)(.*?)\]", src, re.DOTALL
        )
        if m and "--" not in m.group(1):
            continue  # the bare-argv era scripts predate the argv form
        if m and "--applied-by" in m.group(1):
            continue  # carries the family argv already
        if "_stamp_schema_rung" in src and "RUNG_VERSION" in src:
            # the modern family: the argv form must be present
            assert "--rung-version" in src or "--applied-by" in src, (
                f"{applier.name}: the stamper call carries no argv form"
            )
