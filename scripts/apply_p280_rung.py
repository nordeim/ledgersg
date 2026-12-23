#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL block mirrors the schema file's own §P280a block byte-for-byte
"""P280 — the v1.2.94 rung's apply script (the classification
honesty, report 2's LSG26-M03).

The P280 wave added the rung's block to
`apps/backend/database_schema.sql` itself; this script applies the
same rung to HELD volumes (the apply family's own portability
contract — an upgraded database must never reach the 1.2.94 label
without the object):

  §P280a — the review markers: the coverage document's supply_type
  column widens VARCHAR(16) → VARCHAR(24) (the markers are 21/23
  chars); the supply_type CHECK widens to the six-value vocabulary (the four real classes +
  MIXED_REVIEW_REQUIRED + UNKNOWN_REVIEW_REQUIRED — the build's
  honest verdict for 2+ component families / absent evidence); the
  ck_coverage_gst_only_standard CHECK admits MIXED_REVIEW_REQUIRED
  as a GST-carrying class (the mixed document's SR component is
  real GST — the marker never erases the charged tax).

CENSUS-NEUTRAL: two CHECK replacements move no table, no policy, no
audit-covered object — the census HOLDS 48/157.

Usage:
    python3 scripts/apply_p280_rung.py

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

_RUNG_DDL = """
-- the column widens first: the review markers are 21/23 chars (the
-- P263-era column was VARCHAR(16))
ALTER TABLE gst.invoicenow_coverage_document
    ALTER COLUMN supply_type TYPE VARCHAR(24);

-- the six-value supply vocabulary (the review markers admitted)
ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS invoicenow_coverage_document_supply_type_check;
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT invoicenow_coverage_document_supply_type_check
    CHECK (supply_type IN (
        'STANDARD_RATED', 'ZERO_RATED', 'EXEMPT', 'OUT_OF_SCOPE',
        'MIXED_REVIEW_REQUIRED', 'UNKNOWN_REVIEW_REQUIRED'
    ));

-- the GST-bearing classes widen: a MIXED document's SR component is
-- real GST — the marker never erases the charged tax
ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS ck_coverage_gst_only_standard;
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT ck_coverage_gst_only_standard
    CHECK (supply_type IN ('STANDARD_RATED', 'MIXED_REVIEW_REQUIRED')
           OR gst_amount = 0);
"""

_VERIFY = (
    "SELECT (SELECT count(*) FROM pg_constraint WHERE conrelid = "
    "'gst.invoicenow_coverage_document'::regclass "
    "AND conname = 'invoicenow_coverage_document_supply_type_check' "
    "AND pg_get_constraintdef(oid) LIKE '%MIXED_REVIEW_REQUIRED%'), "
    "(SELECT count(*) FROM pg_constraint WHERE conrelid = "
    "'gst.invoicenow_coverage_document'::regclass "
    "AND conname = 'ck_coverage_gst_only_standard' "
    "AND pg_get_constraintdef(oid) LIKE '%MIXED_REVIEW_REQUIRED%')"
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
    print("[apply_p280_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> None:
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    ddl = subprocess.run(
        args + ["-c", _RUNG_DDL],
        env=env, capture_output=True, text=True,
    )
    if ddl.returncode != 0:
        print(
            f"[apply_p280_rung] {db}: the rung DDL FAILED (fatal): "
            f"{ddl.stderr[:500]}"
        )
        raise SystemExit(1)
    verify = subprocess.run(
        args + ["-tAc", _VERIFY],
        env=env, capture_output=True, text=True,
    )
    if verify.returncode != 0:
        # P295/F3 (the P291/D convention — the probe-failure
        # honesty split): a FAILED probe (rc != 0) answers its own
        # copy over an UNOBSERVED state — never the
        # verification-failure claim (which asserts a measurement)
        print(
            f"[apply_p280_rung] {db}: the postcondition probe itself "
            f"failed (fatal): {verify.stderr[:300]}"
        )
        raise SystemExit(1)
    if verify.stdout.strip() != "1|1":
        print(
            f"[apply_p280_rung] {db}: verification FAILED "
            f"({verify.stdout.strip()}) — investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p280_rung] {db}: the six-value vocabulary + the "
        "GST-bearing MIXED class in place"
    )


RUNG_VERSION = "1.2.94"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p280_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    for db in gated_databases(
        [        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ],
        psql, env, RUNG_VERSION, "apply_p280",
    ):
        apply(db, psql, env)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p280_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p280_rung] the ledger already carries a newer "
                "rung — the documented already-ahead posture (warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p280_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p280_rung] done — both databases carry the v1.2.94 "
        "review-marker rung"
    )


if __name__ == "__main__":
    main()
