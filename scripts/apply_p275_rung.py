#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL mirrors the schema file's own P275 blocks byte-for-byte
"""P275 — the v1.2.91 rung's apply script (the two-way model's BUILD
side; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1 Wave F1 — the
missing rung: a held-volume v1.2.89 → v1.2.97 upgrade path needs
every rung).

The census HOLDS 48/157 at this rung (two columns + a trigger body):

  §P275a — the persisted content identity:
  gst.invoicenow_coverage_document gains content_checksum CHAR(16) +
  build_version VARCHAR(12) (ADD COLUMN IF NOT EXISTS — idempotent on
  held volumes).

  §P275b — the manual-evidence ONE-SHOT upgrade carve-out: the
  coverage guard permits a manual row's evidence_ref/submitted_at
  fill from NULL exactly once. The body is taken verbatim from the
  schema file's LAST definition (the file's final live form carries
  every later in-file evolution: the P279 supersession flip, the
  P282 purge arm, the P285/E3 role gate).

Usage:
    python3 scripts/apply_p275_rung.py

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

_COVERAGE_MARKER = (
    "CREATE OR REPLACE FUNCTION gst.coverage_guard_manual_evidence()"
)


def _extract(src: str, marker: str) -> str:
    """The LAST occurrence — the file's final live form (a fresh
    load's last definition wins; the held-volume apply must match
    it, never an earlier evolution body)."""
    start = src.rindex(marker)
    idx = src.index("END;\n$$", start)
    eol = src.index("\n", idx + 6)
    return src[start : eol + 1]


_RUNG_DDL_TEMPLATE = """
-- §P275a: the persisted content identity (idempotent)
ALTER TABLE gst.invoicenow_coverage_document
    ADD COLUMN IF NOT EXISTS content_checksum CHAR(16),
    ADD COLUMN IF NOT EXISTS build_version VARCHAR(12);

-- §P275b: the manual-evidence ONE-SHOT upgrade carve-out (verbatim
-- from the schema file's final live form — carries the one-shot arm
-- + every later evolution)
%(coverage)s
"""

_VERIFY_COLUMNS = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema = 'gst' "
    "AND table_name = 'invoicenow_coverage_document' "
    "AND column_name IN ('content_checksum', 'build_version')"
)
_VERIFY_ONESHOT = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n "
    "ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'gst' "
    "AND p.proname = 'coverage_guard_manual_evidence' "
    "AND p.prosrc LIKE '%%one-shot upgrade%%'"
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
    print("[apply_p275_rung] psql not found (PG_BIN / PATH)")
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
            f"[apply_p275_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    checks = {}
    for name, sql in (
        ("columns", _VERIFY_COLUMNS),
        ("oneshot", _VERIFY_ONESHOT),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p275_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        checks[name] = proc.stdout.strip()
    if checks["columns"] != "2" or checks["oneshot"] != "1":
        print(
            f"[apply_p275_rung] {db}: verification FAILED {checks!r} "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p275_rung] {db}: the content identity + the one-shot "
        "upgrade carve-out in place"
    )


RUNG_VERSION = "1.2.91"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p275_rung] PGPASSWORD required")
        raise SystemExit(2)
    schema = (
        REPO / "apps" / "backend" / "database_schema.sql"
    ).read_text(encoding="utf-8")
    ddl = _RUNG_DDL_TEMPLATE % {
        "coverage": _extract(schema, _COVERAGE_MARKER),
    }
    psql = _psql()
    for db in gated_databases(
        [        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ],
        psql, env, RUNG_VERSION, "apply_p275",
    ):
        apply(db, psql, env, ddl)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p275_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
            "[apply_p275_rung] the ledger already carries a newer "
            "rung — the 1.2.91 stamp is the documented already-ahead "
            "posture (the objects were verified above; warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p275_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p275_rung] done — both databases carry the v1.2.91 "
        "two-way-model BUILD-side rung"
    )


if __name__ == "__main__":
    main()
