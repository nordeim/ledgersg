#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL mirrors the schema file's own P285 blocks byte-for-byte
"""P285 — the v1.2.97 rung's apply script (the RLS purge rung,
reports 5's M-01/M-02 + 6's H03; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md``
§1 Wave E).

The P285 wave added the rung's forms to
``apps/backend/database_schema.sql`` itself; this script applies the
same rung to HELD volumes (the apply family's own portability
contract — an upgraded database must never reach the 1.2.97 label
without the objects):

  §P285/E2 — the coverage DELETE policy: the rebuild's stale-row
  sweep becomes REAL under FORCE RLS (the pre-P285 shape carried the
  §3 blanket DELETE grant but NO policy — every rebuild delete
  silently deleted 0 rows). A manual declaration stays append-only
  to the serving role; the retention operator alone may name one.

  §P285/E3 — the purge GUC's own gate: the three AUTHORISED-PURGE
  guards now require ``pg_has_role(session_user,
  'ledgersg_retention', 'member')`` ALONGSIDE the
  ``app.retention_purge`` setting (the GUC is settable by any
  session; only the provisioned operator role holds the grant), the
  floor/hold checks ride EVERY child guard (the parent return must
  be past its floor and off hold), and the floor comparison rides
  the Singapore civil date ((now() AT TIME ZONE 'Asia/Singapore')
  ::date — the app.sgt_date() shape), never the DB timezone's
  now()::date. The guards' bodies are taken verbatim from the schema
  file at apply time — single source of truth, no drift between the
  fresh-load and held-volume paths.

  §P285/E3b — the ledgersg_retention operator role: NOLOGIN, narrow
  DELETE grants on the retention families only; the dev/test role
  keeps its posture (the membership grant is guarded by the role's
  existence — the sandbox demo posture per the owner's instruction);
  the serving role NEVER holds it.

CENSUS: one DELETE policy — the census MOVES 48/157 → 48/158.

Usage:
    python3 scripts/apply_p285_rung.py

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

# the three guards the P285 arms touch (verbatim from the schema
# file's LAST occurrence — the fresh load's final live form):
#   - the statutory guard (the role gate + the SGT civil date)
#   - the allocation append-only guard (the gated purge carve-out)
#   - the coverage manual-evidence guard (the gated purge carve-out)
_GUARDS = {
    "filed": "CREATE OR REPLACE FUNCTION "
             "gst.prevent_filed_return_mutation()",
    "allocation": "CREATE OR REPLACE FUNCTION "
                  "gst.enforce_allocation_append_only()",
    "coverage": "CREATE OR REPLACE FUNCTION "
                "gst.coverage_guard_manual_evidence()",
}


def _extract_guard(src: str, marker: str) -> str:
    # the LAST occurrence — the schema file carries each guard's
    # evolution; a fresh load's final live form is the file's LAST
    # body, so the held-volume apply must match it
    start = src.rindex(marker)
    idx = src.index("END;\n$$", start)
    eol = src.index("\n", idx + 6)
    return src[start : eol + 1]


_RUNG_DDL_TEMPLATE = """
-- §P285/E2: the coverage DELETE policy (the rebuild's stale-row
-- sweep becomes real; a manual declaration stays append-only to the
-- serving role — the retention operator alone may name one)
DROP POLICY IF EXISTS rls_delete_invoicenow_coverage
    ON gst.invoicenow_coverage_document;
CREATE POLICY rls_delete_invoicenow_coverage
    ON gst.invoicenow_coverage_document
    FOR DELETE USING (
        org_id = core.current_org_id()
        AND (
            NOT is_manual
            OR pg_has_role(session_user, 'ledgersg_retention', 'member')
        )
    );

-- §P285/E3b: the retention operator role (NOLOGIN; narrow DELETE
-- grants on the retention families; the dev/test role keeps its
-- posture — the membership grant is guarded by the role's
-- existence; ledgersg_app NEVER holds it)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg_retention') THEN
        CREATE ROLE ledgersg_retention NOLOGIN;
    END IF;
END $$;
GRANT DELETE ON gst."return" TO ledgersg_retention;
GRANT DELETE ON gst.invoicenow_coverage_document TO ledgersg_retention;
GRANT DELETE ON gst.settlement_allocation TO ledgersg_retention;
GRANT DELETE ON gst.retained_asset TO ledgersg_retention;
GRANT DELETE ON gst.reminder_delivery TO ledgersg_retention;
DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg') THEN
        GRANT ledgersg_retention TO ledgersg;
    END IF;
END $$;

-- §P285/E3: the three guards' gated purge arms (verbatim from the
-- schema file's final live forms)
%(filed)s

%(allocation)s

%(coverage)s
"""

# the fail-closed postconditions: the policy, the role, and the role
# gate inside every guard (the rung is NEVER stamped over a database
# that lacks its objects)
_VERIFY_POLICY = (
    "SELECT count(*) FROM pg_policies "
    "WHERE schemaname = 'gst' "
    "AND tablename = 'invoicenow_coverage_document' "
    "AND policyname = 'rls_delete_invoicenow_coverage'"
)
_VERIFY_ROLE = (
    "SELECT CASE WHEN EXISTS (SELECT FROM pg_roles "
    "WHERE rolname = 'ledgersg_retention') THEN 1 ELSE 0 END"
)
_VERIFY_GATE = (
    "SELECT count(*) FROM pg_proc p "
    "JOIN pg_namespace n ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'gst' "
    "AND p.proname IN ('prevent_filed_return_mutation', "
    "'enforce_allocation_append_only', "
    "'coverage_guard_manual_evidence') "
    "AND p.prosrc LIKE '%%pg_has_role%%' "
    "AND p.prosrc LIKE '%%ledgersg_retention%%' "
    "AND p.prosrc LIKE '%%Asia/Singapore%%'"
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
    print("[apply_p285_rung] psql not found (PG_BIN / PATH)")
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
            f"[apply_p285_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    checks = {}
    for name, sql in (
        ("policy", _VERIFY_POLICY),
        ("role", _VERIFY_ROLE),
        ("gate", _VERIFY_GATE),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p285_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        checks[name] = proc.stdout.strip()
    if (
        checks["policy"] != "1"
        or checks["role"] != "1"
        or checks["gate"] != "3"
    ):
        print(
            f"[apply_p285_rung] {db}: verification FAILED {checks!r} "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p285_rung] {db}: the RLS purge rung in place "
        "(the DELETE policy + the role + all three guards' role gate)"
    )


RUNG_VERSION = "1.2.97"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p285_rung] PGPASSWORD required")
        raise SystemExit(2)
    schema = (
        REPO / "apps" / "backend" / "database_schema.sql"
    ).read_text(encoding="utf-8")
    ddl = _RUNG_DDL_TEMPLATE % {
        name: _extract_guard(schema, marker)
        for name, marker in _GUARDS.items()
    }
    psql = _psql()
    for db in gated_databases(
        [        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ],
        psql, env, RUNG_VERSION, "apply_p285",
    ):
        apply(db, psql, env, ddl)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p285_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P286/C2: the typed already-ahead outcome (the stamper's exit
        # code 3 — never a combined-stdout phrase match) — the same
        # honored branch as the p279/p281/p282 callers
        print(
            "[apply_p285_rung] the ledger already carries a newer "
            "rung — the documented already-ahead posture (warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p285_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p285_rung] done — both databases carry the v1.2.97 "
        "RLS purge rung"
    )


if __name__ == "__main__":
    main()
