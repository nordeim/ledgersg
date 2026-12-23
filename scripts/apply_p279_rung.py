#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL block mirrors the schema file's own §P279a block byte-for-byte (the trigger messages are the rung's data, never prose to wrap)
"""P279 — the v1.2.93 rung's apply script (the manual declaration's
controlled supersession, report 2's LSG26-H06).

The P279 wave added the rung's block to
`apps/backend/database_schema.sql` itself (fresh initdb loads carry
it directly); this script applies the same rung to HELD volumes
(the apply family's own portability contract — an upgraded database
must never reach the 1.2.93 label without the object):

  §P279a — the supersession state machine: the coverage document
  gains declaration_status (ACTIVE|SUPERSEDED, the terminal state),
  supersedes_declaration_id (the self-FK chain — the successor points
  at the row it replaces), supersession_reason/superseded_at/
  superseded_by_id (the reason/actor/timestamp the report demands);
  the P264 unique key narrows to ACTIVE rows (one effective
  declaration per key; the superseded chain keeps its immutable
  identity without blocking the successor); the manual-evidence
  guard's THIRD carve-out — the ONE-SHOT supersession flip (every
  other column frozen; the immutable original doctrine intact).

CENSUS-NEUTRAL: columns + a constraint replacement + a trigger-body
swap move no table, no policy, no audit-covered object — the census
HOLDS 48/157.

Usage:
    python3 scripts/apply_p279_rung.py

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

_THE_COLUMNS = [
    ("declaration_status", "TEXT NOT NULL DEFAULT 'ACTIVE'"),
    ("supersedes_declaration_id",
     "UUID REFERENCES gst.invoicenow_coverage_document(id)"),
    ("supersession_reason", "TEXT"),
    ("superseded_at", "TIMESTAMPTZ"),
    ("superseded_by_id",
     "UUID REFERENCES core.app_user(id) ON DELETE SET NULL"),
]

_RUNG_DDL = """
-- the supersession columns (the reason/actor/timestamp + the chain)
""" + "\n".join(
    f"ALTER TABLE gst.invoicenow_coverage_document "
    f"ADD COLUMN IF NOT EXISTS {col} {typ};"
    for col, typ in _THE_COLUMNS
) + """

-- the terminal-state CHECK
ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS chk_declaration_status;
ALTER TABLE gst.invoicenow_coverage_document
    ADD CONSTRAINT chk_declaration_status
    CHECK (declaration_status IN ('ACTIVE', 'SUPERSEDED'));

-- the partial unique: one EFFECTIVE declaration per key (the
-- superseded chain keeps its immutable identity without blocking
-- the successor). A partial unique cannot ride ALTER TABLE ADD
-- CONSTRAINT — the partial form is a UNIQUE INDEX (Django's own
-- UniqueConstraint(condition=) generates exactly this).
ALTER TABLE gst.invoicenow_coverage_document
    DROP CONSTRAINT IF EXISTS uq_invoicenow_coverage_document;
DROP INDEX IF EXISTS gst.uq_invoicenow_coverage_document;
CREATE UNIQUE INDEX uq_invoicenow_coverage_document
    ON gst.invoicenow_coverage_document
    (org_id, gst_return_id, direction, document_type, document_ref)
    WHERE declaration_status = 'ACTIVE';
"""

# the trigger's new body (the third carve-out: the one-shot
# supersession flip) — a CREATE OR REPLACE, unconditionally safe
_TRIGGER_DDL = """
CREATE OR REPLACE FUNCTION gst.coverage_guard_manual_evidence()
RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        IF OLD.is_manual THEN
            RAISE EXCEPTION
                'gst.invoicenow_coverage_document % is manual evidence — append-only (P264): DELETE never applies (org=%, ref=%).',
                OLD.id, OLD.org_id, OLD.document_ref;
        END IF;
        RETURN OLD;
    END IF;
    IF OLD.is_manual THEN
        IF NEW.evidence_ref IS NOT DISTINCT FROM OLD.evidence_ref
           AND NEW.submitted_at IS NOT DISTINCT FROM OLD.submitted_at
           AND to_jsonb(OLD) - 'evidence_ref' - 'submitted_at'
                          - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'evidence_ref' - 'submitted_at'
                            - 'updated_at'
        THEN
            RETURN NEW;
        END IF;
        IF (NEW.evidence_ref IS DISTINCT FROM OLD.evidence_ref
            AND OLD.evidence_ref IS NULL AND NEW.evidence_ref IS NOT NULL)
           AND to_jsonb(OLD) - 'evidence_ref' - 'submitted_at'
                          - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'evidence_ref' - 'submitted_at'
                            - 'updated_at'
        THEN
            RETURN NEW;
        END IF;
        IF NEW.declaration_status = 'SUPERSEDED'
           AND OLD.declaration_status = 'ACTIVE'
           AND NEW.supersession_reason IS NOT NULL
           AND NEW.superseded_at IS NOT NULL
           AND NEW.superseded_by_id IS NOT NULL
           AND to_jsonb(OLD) - 'declaration_status' - 'supersession_reason'
                          - 'superseded_at' - 'superseded_by_id'
                          - 'evidence_ref' - 'submitted_at' - 'updated_at'
               IS NOT DISTINCT FROM
              to_jsonb(NEW) - 'declaration_status' - 'supersession_reason'
                            - 'superseded_at' - 'superseded_by_id'
                            - 'evidence_ref' - 'submitted_at' - 'updated_at'
        THEN
            RETURN NEW;
        END IF;
        RAISE EXCEPTION
            'gst.invoicenow_coverage_document % UPDATE refused — a manual declaration is immutable (P264; the carve-outs are the one-shot evidence fill and the one-shot v1.2.93 supersession flip only; org=%, ref=%).',
            OLD.id, OLD.org_id, OLD.document_ref;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
"""

_VERIFY_COLUMNS = " AND ".join(
    f"'{col}' IN (SELECT column_name FROM information_schema.columns "
    f"WHERE table_schema='gst' "
    f"AND table_name='invoicenow_coverage_document')"
    for col, _typ in _THE_COLUMNS
)
_VERIFY_UNIQUE = (
    "SELECT count(*) FROM pg_index i "
    "JOIN pg_class c ON c.oid = i.indexrelid "
    "JOIN pg_namespace n ON n.oid = c.relnamespace "
    "WHERE n.nspname = 'gst' "
    "AND c.relname = 'uq_invoicenow_coverage_document' "
    "AND i.indisunique AND i.indpred IS NOT NULL"
)
_VERIFY_TRIGGER = (
    "SELECT count(*) FROM pg_get_functiondef("
    "'gst.coverage_guard_manual_evidence()'::regprocedure) "
    "WHERE pg_get_functiondef('gst.coverage_guard_manual_evidence()'::regprocedure) "
    "LIKE '%SUPERSEDED%'"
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
    print("[apply_p279_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> None:
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    # (a) the pre-flight: the columns are ABSENT (the rung's own
    # idempotence gate — a re-run never double-applies) and the
    # unique constraint is present
    pre = subprocess.run(
        args + ["-tAc", "SELECT count(*) FROM "
                 "information_schema.columns WHERE table_schema='gst' "
                 "AND table_name='invoicenow_coverage_document' "
                 "AND column_name IN (" + ",".join(
                     f"'{c}'" for c, _t in _THE_COLUMNS
                 ) + ")"],
        env=env, capture_output=True, text=True,
    )
    if pre.returncode != 0 or pre.stdout.strip() != "0":
        print(
            f"[apply_p279_rung] {db}: pre-flight FAILED — the supersession "
            f"columns are not all absent ({pre.stdout.strip()}) — the "
            "already-applied posture reads as the documented no-op only "
            "if the verification below passes"
        )
    # (b) the DDL (idempotent forms — IF NOT EXISTS / IF EXISTS).
    # P285/F2 (report 6's H04): the clobber preflight — the historical
    # _TRIGGER_DDL is a PRE-v1.2.96 body; installing it unconditionally
    # on a volume that already carries the v1.2.96 purge vocabulary (or
    # the v1.2.97 role gate) REGRESSES the guard (strips the
    # AUTHORISED-PURGE carve-out). When the installed body already
    # carries the newer vocabulary the historical body is SKIPPED
    # (never reinstall an older body over a newer one).
    trigger_probe = subprocess.run(
        args + ["-tAc",
                 "SELECT CASE WHEN pg_get_functiondef("
                 "oid) LIKE '%retention_purge%' "
                 "THEN 'modern' ELSE 'legacy' END "
                 "FROM pg_proc WHERE proname = "
                 "'coverage_guard_manual_evidence'"],
        env=env, capture_output=True, text=True,
    )
    installed = (trigger_probe.stdout or "").strip()
    if installed == "modern":
        print(
            f"[apply_p279_rung] {db}: the installed guard already "
            "carries the v1.2.96+ purge vocabulary — the historical "
            "_TRIGGER_DDL is SKIPPED (never reinstall an older body)"
        )
        ddl = subprocess.run(
            args + ["-c", _RUNG_DDL],
            env=env, capture_output=True, text=True,
        )
    else:
        ddl = subprocess.run(
            args + ["-c", _RUNG_DDL + _TRIGGER_DDL],
            env=env, capture_output=True, text=True,
        )
    if ddl.returncode != 0:
        print(
            f"[apply_p279_rung] {db}: the rung DDL FAILED (fatal): "
            f"{ddl.stderr[:500]}"
        )
        raise SystemExit(1)
    # (c) the verification: the columns + the partial unique + the
    # trigger's supersession branch
    verify = subprocess.run(
        args + ["-tAc",
                 f"SELECT ({_VERIFY_COLUMNS})::int, ({_VERIFY_UNIQUE})::int, "
                 f"({_VERIFY_TRIGGER})::int"],
        env=env, capture_output=True, text=True,
    )
    if verify.returncode != 0 or verify.stdout.strip() != "1|1|1":
        print(
            f"[apply_p279_rung] {db}: verification FAILED ({verify.stdout.strip()}) "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p279_rung] {db}: the supersession state machine in place "
        "(the columns, the partial unique, the one-shot flip carve-out)"
    )


RUNG_VERSION = "1.2.93"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p279_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    for db in gated_databases(
        dbs, psql, env, RUNG_VERSION, "apply_p279",
    ):
        apply(db, psql, env)
    # the rung stamp — THIS rung's label (the P263 stamper contract;
    # a failed stamp is fatal, never a warning)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p279_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p279_rung] the ledger already carries a newer "
                "rung — the documented already-ahead posture (warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p279_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p279_rung] done — both databases carry the v1.2.93 "
        "declaration supersession rung"
    )


if __name__ == "__main__":
    main()
