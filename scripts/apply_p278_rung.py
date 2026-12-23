#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL block mirrors the schema file's own inline FK definitions byte-for-byte (the FK actions are the rung's data, never prose to wrap)
"""P278 — the v1.2.92 rung's apply script (the statutory evidence
chain's retention hardening, report 2's LSG26-M05).

The P278 wave flipped the schema file's ten statutory FK lines
CASCADE → RESTRICT directly (fresh initdb loads carry them); this
script applies the same rung to HELD volumes (the apply family's
own portability contract — an upgraded database must never reach
the 1.2.92 label without the object):

  §P278a — the statutory evidence chain's retention guards: the ten
  FKs flip ON DELETE CASCADE → ON DELETE RESTRICT —
  gst."return"(org_id), invoicing.document(org_id),
  gst.peppol_transmission_log(org_id, document_id),
  gst.retained_asset(org_id, return_id),
  gst.settlement_allocation(org_id, return_id),
  gst.invoicenow_coverage_document(org_id, gst_return_id).

  The IRAS five-year retention doctrine: the statutory records
  (returns, the coverage evidence, the transmission trail, the
  settlement allocations, the retained assets) survive their
  parent rows — an org with live statutory records REFUSES deletion
  (the archived-org path, is_active=False, is the honest cessation
  handling). The ledger families stay CASCADE this rung (their own
  retention is the register's separate design row).

CENSUS-NEUTRAL: a constraint DROP/ADD moves no table, no policy, no
audit-covered object — the census HOLDS 48/157.

Usage:
    python3 scripts/apply_p278_rung.py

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

# (table, constraint, column, references) — the ten statutory flips
_THE_FLIPS = [
    ('gst."return"', "return_org_id_fkey", "org_id",
     "core.organisation(id)"),
    ("invoicing.document", "document_org_id_fkey", "org_id",
     "core.organisation(id)"),
    ("gst.peppol_transmission_log",
     "peppol_transmission_log_org_id_fkey", "org_id",
     "core.organisation(id)"),
    ("gst.peppol_transmission_log",
     "peppol_transmission_log_document_id_fkey", "document_id",
     "invoicing.document(id)"),
    ("gst.retained_asset", "retained_asset_org_id_fkey", "org_id",
     "core.organisation(id)"),
    ("gst.retained_asset", "retained_asset_return_id_fkey", "return_id",
     'gst."return"(id)'),
    ("gst.settlement_allocation",
     "settlement_allocation_org_id_fkey", "org_id",
     "core.organisation(id)"),
    ("gst.settlement_allocation",
     "settlement_allocation_return_id_fkey", "return_id",
     'gst."return"(id)'),
    ("gst.invoicenow_coverage_document",
     "invoicenow_coverage_document_org_id_fkey", "org_id",
     "core.organisation(id)"),
    ("gst.invoicenow_coverage_document",
     "invoicenow_coverage_document_gst_return_id_fkey", "gst_return_id",
     'gst."return"(id)'),
]

_RUNG_DDL = ";\n".join(
    f'ALTER TABLE {table} DROP CONSTRAINT {constraint};\n'
    f'ALTER TABLE {table} ADD CONSTRAINT {constraint} '
    f'FOREIGN KEY ({column}) REFERENCES {references} '
    "ON DELETE RESTRICT"
    for table, constraint, column, references in _THE_FLIPS
) + ";"

_VERIFY_SQL = "SELECT count(*) FROM (" + " UNION ALL ".join(
    f"SELECT pg_get_constraintdef(oid) FROM pg_constraint "
    f"WHERE conname = '{constraint}' "
    f"AND conrelid = '{table}'::regclass "
    f"AND pg_get_constraintdef(oid) NOT LIKE '%ON DELETE RESTRICT%'"
    for table, constraint, _column, _references in _THE_FLIPS
) + ") t WHERE true;"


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
    print("[apply_p278_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> None:
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    # (a) the pre-flight: every named constraint exists (a renamed or
    # missing constraint refuses the rung — never a silent skip)
    pre = subprocess.run(
        args + ["-tAc", "SELECT count(*) FROM pg_constraint WHERE conname IN ("
                 + ",".join(f"'{c}'" for _t, c, _col, _r in _THE_FLIPS)
                 + ")"],
        env=env, capture_output=True, text=True,
    )
    if pre.returncode != 0 or pre.stdout.strip() != "10":
        print(
            f"[apply_p278_rung] {db}: pre-flight FAILED — the ten "
            f"statutory constraints are not all present ({pre.stdout.strip()}) "
            "— investigate before any flip"
        )
        raise SystemExit(1)
    print(f"[apply_p278_rung] {db}: the ten statutory FKs present")
    # (b) the flips
    ddl = subprocess.run(
        args + ["-c", _RUNG_DDL], env=env, capture_output=True, text=True,
    )
    if ddl.returncode != 0:
        print(
            f"[apply_p278_rung] {db}: the flip DDL FAILED (fatal): "
            f"{ddl.stderr[:500]}"
        )
        raise SystemExit(1)
    # (c) the verification: every flipped constraint now carries
    # ON DELETE RESTRICT (the count of non-RESTRICT rows must be 0)
    verify = subprocess.run(
        args + ["-tAc", _VERIFY_SQL], env=env, capture_output=True, text=True,
    )
    if verify.returncode != 0:
        # P295/F3 (the P291/D convention — the probe-failure
        # honesty split): a FAILED probe (rc != 0) answers its own
        # copy over an UNOBSERVED state — never the
        # verification-failure claim (which asserts a measurement)
        print(
            f"[apply_p278_rung] {db}: the postcondition probe itself "
            f"failed (fatal): {verify.stderr[:300]}"
        )
        raise SystemExit(1)
    if verify.stdout.strip() != "0":
        print(
            f"[apply_p278_rung] {db}: verification FAILED — a statutory "
            "constraint did not land its RESTRICT — investigate before any "
            "stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p278_rung] {db}: the ten statutory RESTRICT guards in place"
    )


RUNG_VERSION = "1.2.92"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p278_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    for db in gated_databases(
        dbs, psql, env, RUNG_VERSION, "apply_p278",
    ):
        apply(db, psql, env)
    # the rung stamp — THIS rung's label (the P263 stamper contract; a
    # failed stamp is fatal, never a warning). The P264 posture: the
    # ordered-history gate's refusal (an earlier-version stamp on a
    # ledger already carrying a NEWER rung) reads as the
    # already-ahead no-op — the objects were verified in step (c)
    # BEFORE the stamp ran.
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p278_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p278_rung] the ledger already carries a newer "
                "rung — the 1.2.92 stamp is the documented already-ahead "
                "posture (the objects were verified in step (c); warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p278_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p278_rung] done — both databases carry the v1.2.92 "
        "statutory retention guards rung"
    )


if __name__ == "__main__":
    main()
