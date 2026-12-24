#!/usr/bin/env python3
"""P298/Wave H — the mechanical fresh-vs-live schema parity gate.

The audits' M-05 residual (reports 2026-12-23_2/_3/_4/_6/_7): the
populated v1.2.89→v1.2.101 upgrade-parity harness was executed green
by the validation sessions (11-dimension byte-identical catalogs,
identical negative probes, interruption convergence) — but it was an
ad-hoc harness, not a mechanical gate, so "the next rung re-opens the
risk" (report _3's M-5 disposition). This script lands the mechanical
half every future wave can ride: a scratch database loaded FRESH from
``database_schema.sql`` is diffed against the LIVE dev database across
the normalized catalog dimensions — any drift (the inline-vs-standalone
run duplication class the 2026-12-21_2 report's DB-01 proved real)
answers a typed exit 1.

Usage (the repo-root convention):
    python3 scripts/schema_parity_check.py            # both directions
    python3 scripts/schema_parity_check.py --live-db ledgersg_dev
Environment: PG_BIN or PATH psql; PGHOST/PGUSER/PGPASSWORD; the
scratch database is created, loaded, diffed, and DROPPED (never
touching the live databases — read-only on them).

Exit contract: 0 = parity; 1 = drift (the dimensions named); 2 = a
probe/infrastructure failure (the comparison itself could not run).
The full v1.2.89→ladder replay harness stays REGISTERED as the
CI-lane follow-up (it was executed green by the audits' validation
sessions; the scratch-pair + catalog-diff shape here is the same
mechanics against the current file).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"

SCRATCH_DB = "parity_probe_scratch"

# The 11 normalized catalog dimensions (the audits' own list, minus
# the ones needing populated data): everything the schema FILE owns.
CATALOG_QUERIES: dict[str, str] = {
    "columns": (
        "SELECT table_schema, table_name, column_name, data_type, "
        "is_nullable, column_default, numeric_precision, "
        "numeric_scale, character_maximum_length "
        "FROM information_schema.columns "
        "WHERE table_schema IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') ORDER BY 1,2,3"
    ),
    "constraints": (
        "SELECT n.nspname, c.relname, con.conname, "
        "pg_get_constraintdef(con.oid), con.convalidated "
        "FROM pg_constraint con "
        "JOIN pg_class c ON c.oid = con.conrelid "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') ORDER BY 1,2,3"
    ),
    "indexes": (
        "SELECT schemaname, tablename, indexname, indexdef "
        "FROM pg_indexes WHERE schemaname IN ('core','coa','gst',"
        "'journal','invoicing','banking','audit') ORDER BY 1,2,3"
    ),
    "triggers": (
        "SELECT n.nspname, c.relname, t.tgname, "
        "pg_get_triggerdef(t.oid) "
        "FROM pg_trigger t "
        "JOIN pg_class c ON c.oid = t.tgrelid "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') AND NOT t.tgisinternal "
        "ORDER BY 1,2,3"
    ),
    "function_bodies": (
        "SELECT n.nspname, p.proname, "
        "pg_get_function_identity_arguments(p.oid), "
        "pg_get_functiondef(p.oid) "
        "FROM pg_proc p "
        "JOIN pg_namespace n ON n.oid = p.pronamespace "
        "WHERE n.nspname IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') "
        "AND p.prokind = 'f' ORDER BY 1,2,3"
    ),
    "rls_policies": (
        "SELECT schemaname, tablename, policyname, permissive, "
        "roles, cmd, qual, with_check "
        "FROM pg_policies WHERE schemaname IN ('core','coa','gst',"
        "'journal','invoicing','banking','audit') ORDER BY 1,2,3"
    ),
    "rls_flags": (
        "SELECT n.nspname, c.relname, c.relrowsecurity, "
        "c.relforcerowsecurity "
        "FROM pg_class c "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') "
        "AND c.relkind IN ('r','v') ORDER BY 1,2"
    ),
    "table_grants": (
        "SELECT table_schema, table_name, grantee, "
        "string_agg(privilege_type, ',' ORDER BY privilege_type) "
        "FROM information_schema.table_privileges "
        "WHERE table_schema IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') AND grantee IN "
        "('ledgersg_app','ledgersg_retention') "
        "GROUP BY 1,2,3 ORDER BY 1,2,3"
    ),
    "views": (
        "SELECT schemaname, viewname, definition "
        "FROM pg_views WHERE schemaname IN ('core','coa','gst',"
        "'journal','invoicing','banking','audit') ORDER BY 1,2"
    ),
    "sequences": (
        "SELECT sequence_schema, sequence_name, data_type, "
        "start_value, minimum_value, maximum_value, cycle_option "
        "FROM information_schema.sequences "
        "WHERE sequence_schema IN ('core','coa','gst','journal',"
        "'invoicing','banking','audit') ORDER BY 1,2"
    ),
    "schema_rungs": (
        "SELECT version, applied_by FROM core.schema_rung_history "
        "ORDER BY id"
    ),
}


def _psql() -> str:
    env_bin = os.environ.get("PG_BIN")
    if env_bin:
        return env_bin
    sandbox = (
        "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
    )
    if Path(sandbox).exists():
        return sandbox
    which = subprocess.run(
        ["which", "psql"], capture_output=True, text=True
    ).stdout.strip()
    if which:
        return which
    print("[schema_parity] FAIL: no psql found (set PG_BIN)")
    raise SystemExit(2)


def run(psql: str, db: str, sql: str) -> str:
    proc = subprocess.run(
        [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
         "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
         "-tA", "-c", sql],
        capture_output=True, text=True,
        env=dict(os.environ),
    )
    if proc.returncode != 0:
        print(
            f"[schema_parity] probe FAILED on {db}: "
            f"{proc.stderr[:300]}"
        )
        raise SystemExit(2)
    return proc.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live-db",
        default=os.environ.get(
            "PGTESTDATABASE", "test_ledgersg_dev"
        ),
        help=(
            "the live database to compare against (read-only; default "
            "test_ledgersg_dev — the pristine §15 posture database; the "
            "DEV database carries the documented framework-migrate "
            "convenience rider on audit.org_event_log and answers a "
            "known one-table grants delta)"
        ),
    )
    args = parser.parse_args()
    psql = _psql()
    env = dict(os.environ)

    # 1) create the scratch database (dropped first — a residue kill)
    drop = subprocess.run(
        [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
         "-U", os.environ.get("PGUSER", "ledgersg"), "-d", "postgres",
         "-c", f"DROP DATABASE IF EXISTS {SCRATCH_DB};"],
        capture_output=True, text=True, env=env,
    )
    if drop.returncode != 0:
        print(f"[schema_parity] scratch drop failed: {drop.stderr[:200]}")
        return 2
    create = subprocess.run(
        [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
         "-U", os.environ.get("PGUSER", "ledgersg"), "-d", "postgres",
         "-c", f"CREATE DATABASE {SCRATCH_DB} OWNER "
         f"{os.environ.get('PGUSER', 'ledgersg')};"],
        capture_output=True, text=True, env=env,
    )
    if create.returncode != 0:
        print(f"[schema_parity] scratch create failed: {create.stderr[:200]}")
        return 2

    try:
        # 2) the fresh load (ON_ERROR_STOP — a partial load is fatal)
        load = subprocess.run(
            [psql, "-v", "ON_ERROR_STOP=1",
             "-h", os.environ.get("PGHOST", "127.0.0.1"),
             "-U", os.environ.get("PGUSER", "ledgersg"),
             "-d", SCRATCH_DB, "-f", str(SCHEMA_FILE)],
            capture_output=True, text=True, env=env,
        )
        if load.returncode != 0:
            print(
                "[schema_parity] the fresh schema load FAILED (fatal — "
                f"never compare a partial load): {load.stderr[:400]}"
            )
            return 1

        # 3) the census sanity on both sides first (the cheap gate)
        for db in (SCRATCH_DB, args.live_db):
            census = run(
                psql, db,
                "SELECT (SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema IN ('core','coa','gst','journal',"
                "'invoicing','banking','audit')) || '/' || "
                "(SELECT count(*) FROM pg_policies)",
            ).strip()
            if census != "48/158":
                print(
                    f"[schema_parity] {db} census {census} != 48/158 — "
                    "the pair gate fails before the catalog diff"
                )
                return 1

        # 4) the normalized catalog diff — every dimension must match
        drift: list[str] = []
        for name, sql in CATALOG_QUERIES.items():
            # schema_rungs is apply-path-dependent by design: the fresh
            # load stamps fresh-boot rows; the live DB carries the
            # apply-path stamps. Compare the VERSION SET only.
            query = sql
            if name == "schema_rungs":
                query = (
                    "SELECT version FROM core.schema_rung_history "
                    "ORDER BY id"
                )
            fresh = run(psql, SCRATCH_DB, query)
            live = run(psql, args.live_db, query)
            if fresh != live:
                drift.append(name)
        if drift:
            print(
                "[schema_parity] DRIFT — the fresh load and the live "
                f"database differ on: {', '.join(drift)} (the "
                "inline-vs-standalone rung duplication class the "
                "2026-12-21_2 report's DB-01 proved real)"
            )
            return 1
        print(
            f"[schema_parity] PARITY — the fresh load and {args.live_db} "
            f"agree on all {len(CATALOG_QUERIES)} normalized catalog "
            "dimensions (columns, constraints+validation, indexes, "
            "triggers, function bodies, RLS policies+flags, app-role "
            "grants, views, sequences, rung versions)"
        )
        return 0
    finally:
        # 5) the scratch database is ALWAYS dropped (read-only on live)
        subprocess.run(
            [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
             "-U", os.environ.get("PGUSER", "ledgersg"), "-d", "postgres",
             "-c", f"DROP DATABASE IF EXISTS {SCRATCH_DB};"],
            capture_output=True, text=True, env=env,
        )


if __name__ == "__main__":
    sys.exit(main())
