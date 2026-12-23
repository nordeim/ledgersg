#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL mirrors the schema file's own P274 blocks byte-for-byte
"""P274 — the v1.2.90 rung's apply script (the attribution freeze,
the eight independent audit reports' DB-01/M01 family;
``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1 Wave F1 — the missing
rung: a held-volume v1.2.89 → v1.2.97 upgrade path needs every rung).

TRIGGER-BODY-ONLY (the census HOLDS 48/157 at this rung):

  §P274a — the attribution freeze: the allocation guard's fast path
  no longer strips linked_at/linked_by from the jsonb comparison —
  the WHO/WHEN of the cash evidence is immutable once attached. The
  body is taken verbatim from the schema file's LAST definition
  (single source of truth — the file's final live form carries the
  P274 freeze AND every later in-file evolution: the P282 purge arm,
  the P285/E3 role gate).

  §P274b — the ordered audit default-org resolution:
  audit.append_event's default-membership read resolves
  DETERMINISTICALLY (ORDER BY accepted_at DESC, created_at DESC —
  the R16-M02 determinism arm; the base definition in the schema
  file carries the ordered read — closing R6-H01's divergence: the
  apply path and the fresh load now ship the SAME body).

Usage:
    python3 scripts/apply_p274_rung.py

Environment (the apply family's own portability contract):
    PG_BIN (the sandbox rootless path, then shutil.which('psql'))
    PGHOST (127.0.0.1)   PGUSER (ledgersg)
    PGDATABASE (ledgersg_dev)   PGTESTDATABASE (test_ledgersg_dev)
    PGPASSWORD — REQUIRED
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

# P295/Wave F2 (the register's standing row — the P289/L-2 class
# closed family-wide): the shared ordered-history pre-flight gate.
# The loop idiom rides gated_databases; an already-ahead volume is
# SKIPPED typed (the DDL never moves an object a newer rung governs),
# a refused volume is fatal, an all-ahead run answers exit 3 before
# any stamp.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import gated_databases  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"

_MARKERS = {
    "allocation": "CREATE OR REPLACE FUNCTION "
                  "gst.enforce_allocation_append_only()",
    "append_event": "CREATE OR REPLACE FUNCTION audit.append_event(",
}


def _extract(src: str, marker: str) -> str:
    """The LAST occurrence — the file's final live form (a fresh
    load's last definition wins; the held-volume apply must match
    it, never an earlier evolution body)."""
    start = src.rindex(marker)
    idx = src.index("END;\n$$", start)
    eol = src.index("\n", idx + 6)
    return src[start : eol + 1]


_RUNG_DDL_TEMPLATE = """
-- §P274a: the attribution freeze (verbatim from the schema file's
-- final live form — carries the freeze + every later evolution)
%(allocation)s

-- §P274b: the ordered audit default-org resolution (verbatim —
-- closing R6-H01: the apply path and the fresh load ship the SAME
-- append_event body)
%(append_event)s
"""

_VERIFY_FREEZE = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n "
    "ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'gst' "
    "AND p.proname = 'enforce_allocation_append_only' "
    "AND p.prosrc LIKE '%%linked_at%%' "
    "AND p.prosrc LIKE '%%linked_by%%'"
)
_VERIFY_ORDERED = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n "
    "ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'audit' "
    "AND p.proname = 'append_event' "
    "AND p.prosrc LIKE '%%ORDER BY%%'"
)


def _psql() -> str:
    for candidate in (
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if not candidate:
            continue
        cand = Path(candidate)
        if cand.is_file():
            return str(cand)
        # P296/C (the L-1b doctrine completed — one convention
        # across every seam): a DIRECTORY-shaped PG_BIN resolves
        # the join (the stamper's own dual tolerance), and every
        # finally-selected path is validated a FILE — a directory
        # never becomes argv[0], a phantom join never skips the
        # which fallback and the typed refusal
        if cand.is_dir() and (cand / "psql").is_file():
            return str(cand / "psql")
    print("[apply_p274_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str], ddl: str) -> None:
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    run = subprocess.run(
        args + ["-c", ddl],
        env=env, capture_output=True, text=True,
    )
    if run.returncode != 0:
        print(
            f"[apply_p274_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    checks = {}
    for name, sql in (
        ("freeze", _VERIFY_FREEZE),
        ("ordered", _VERIFY_ORDERED),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p274_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        checks[name] = proc.stdout.strip()
    if checks["freeze"] != "1" or checks["ordered"] != "1":
        print(
            f"[apply_p274_rung] {db}: verification FAILED {checks!r} "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p274_rung] {db}: the attribution freeze + the ordered "
        "audit default-org resolution in place"
    )


RUNG_VERSION = "1.2.90"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p274_rung] PGPASSWORD required")
        raise SystemExit(2)
    schema = (
        REPO / "apps" / "backend" / "database_schema.sql"
    ).read_text(encoding="utf-8")
    ddl = _RUNG_DDL_TEMPLATE % {
        name: _extract(schema, marker)
        for name, marker in _MARKERS.items()
    }
    psql = _psql()
    for db in gated_databases(
        [        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ],
        psql, env, RUNG_VERSION, "apply_p274",
    ):
        apply(db, psql, env, ddl)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p274_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
            "[apply_p274_rung] the ledger already carries a newer "
            "rung — the 1.2.90 stamp is the documented already-ahead "
            "posture (the objects were verified above; warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p274_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p274_rung] done — both databases carry the v1.2.90 "
        "attribution-freeze rung"
    )


if __name__ == "__main__":
    main()
