#!/usr/bin/env python3
"""P312/Wave E — the populated-upgrade parity drill (the 2026-12-23
audit family's M-03 row, the P311 plan's Wave E, executed this session).

The gap the audits named: ``schema_parity_check.py`` compares FRESH vs
LIVE only — a populated database that must UPGRADE through the rung
chain has no replay drill. This script is that drill:

1. a scratch database is created and loaded with a POPULATED baseline
   at the PREVIOUS rung (the last schema commit whose header read
   v1.2.102 — extracted from git history + the representative
   statutory rows: an org + a user);
2. the rung applier chain replays IN ORDER over the populated volume
   (the era scripts, then the ledger-era scripts, then the modern
   family — the exact order a live volume would meet them);
3. the normalized catalog comparison runs: the upgraded scratch vs a
   FRESH load of the CURRENT schema file (the header rung — at P335,
   v1.2.109; the parity family's own 11 dimensions —
   tables, columns, RLS policies, constraints, indexes, triggers,
   function bodies, RLS flags, views, sequences, app-role grants;
   P319/B widened the drill's original 4 to the full set);
4. the app-role negative probes (P319/B — the advertised step,
   implemented): an ``ledgersg_app`` DSN reads ZERO tenant rows
   without the tenant GUC on BOTH volumes (the RLS fail-closed
   posture survives the upgrade), and the RESTRICT refusal probe
   observes the populated org's deletion refusal live.

Typed exits (the family contract): 0 = PARITY, 1 = DRIFT (the
dimensions named), 2 = a probe/infrastructure failure, 3 = the
already-ahead no-op.

Usage:
    python3 scripts/populated_upgrade_parity.py
Environment:
    PG_BIN (the psql BINARY path, then shutil.which('psql'))
    PGHOST (127.0.0.1)   PGUSER (ledgersg)
    PGPASSWORD — REQUIRED
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
SCRATCH = "ledgersg_populated_upgrade_drill"

# the applier chain, IN ORDER (the live-volume order): the era scripts
# are baseline-conditional (the FROM-pair guard); the ledger-era and
# modern family replay their DDL idempotently.
# the chain this drill replays: the COMPLETE applier family since the
# v1.2.102 baseline (apply_p311_rung.py / apply_p318_rung.py /
# apply_p324_rung.py / apply_p325_rung.py / apply_p331_rung.py /
# apply_p332_rung.py / apply_p336_rung.py — the M-7 closure at P325, the chain
# closed again at P336 (the v1.2.109 rung):
# the chain never again trails the rungs the schema file itself
# carries). The full v1.2.89 replay (the audits' 18-scenario class)
# stays REGISTERED as the CI-lane follow-up.
THE_CHAIN = [
    "apply_p311_rung.py",
    "apply_p318_rung.py",
    "apply_p324_rung.py",
    "apply_p325_rung.py",
    "apply_p331_rung.py",
    "apply_p332_rung.py",
    "apply_p336_rung.py",
]
# P325/Wave A (r5's M-7 row, grown live: the chain ended at the v1.2.103
# applier while the schema header read v1.2.105 — the drill answered
# DRIFT with the two v1.2.105 evidence columns fresh-only, a populated
# volume upgrading through the applier family missing the columns the
# P324 code itself writes). The chain now carries EVERY rung applier
# since the v1.2.102 baseline — and the a5 row of the P325 family pins
# the never-trail invariant: the chain's LAST applier's rung version
# must equal the schema header's rung version.

# the representative statutory rows (the audit's own demand: "populated"
# — a drill over an EMPTY volume is the fresh-load lane the parity
# check already owns).
POPULATION_SQL = """
-- the representative statutory population (P312/Wave E, hardened
-- P313/Wave A2): the tables the rung chain itself touches — journal
-- .entry's CHECK vocabulary (the GST_APPORTIONMENT value — the
-- constraints dimension owns the CHECK body comparison), gst
-- .threshold_snapshot, banking.bank_transaction — carry rows BEFORE
-- the upgrade. A RESTRICT FK move is unobservable on empty tables;
-- the drill proves the upgrade moves real statutory rows and that the
-- populated org then REFUSES deletion (the RESTRICT posture itself).
INSERT INTO core.organisation (id, name, uen, legal_name, entity_type,
    gst_registered, created_at, updated_at)
VALUES ('11111111-1111-1111-1111-111111111111', 'P312 Drill Org', 'T312DRILL01',
    'P312 Drill Org Pte Ltd', 'PRIVATE_LIMITED', false,
    now(), now());
INSERT INTO core.app_user (id, email, password, full_name,
    is_active, is_staff, is_superuser, created_at, updated_at)
VALUES ('22222222-2222-2222-2222-222222222222', 'drill@ledgersg.sg', 'x', 'Drill User',
    true, false, false, now(), now());
INSERT INTO gst.threshold_snapshot (org_id, snapshot_date,
    rolling_12m_revenue, threshold_amount, threshold_pct, alert_level,
    created_at)
VALUES ('11111111-1111-1111-1111-111111111111', date '2026-12-02',
    100000, 1000000, 10, 'WARNING', now());
-- P314/A3: the bank_account source row FIRST (the fresh baseline seeds
-- none; an INSERT..SELECT over an empty source silently inserts zero
-- rows — the bank_transaction RESTRICT evidence was never exercised).
-- the drill org's own cash control account (the baseline seeds the
-- chart PER-ORG through its function; one minimal row for the FK).
INSERT INTO coa.account (org_id, code, name, account_type_id,
    account_sub_type_id, is_header, is_system)
VALUES ('11111111-1111-1111-1111-111111111111', '1000',
    'Cash and Bank', 1, 102, false, true);
INSERT INTO banking.bank_account (org_id, account_name, bank_name,
    account_number, currency, is_active, opening_balance, gl_account_id,
    created_at)
SELECT '11111111-1111-1111-1111-111111111111', 'P313 Drill Bank', 'DBS',
    '001-123456', 'SGD', true, 0, a.id, now()
FROM coa.account a
WHERE a.org_id = '11111111-1111-1111-1111-111111111111' AND a.code = '1000';
INSERT INTO banking.bank_transaction (org_id, bank_account_id,
    transaction_date, description, amount, is_reconciled, created_at)
SELECT '11111111-1111-1111-1111-111111111111', ba.id, date '2026-12-02',
    'P313 drill: the bank-feed evidence row', 50, false, now()
FROM banking.bank_account ba LIMIT 1;
"""


def _psql() -> str:
    # P318/F(i) (the 2026-12-27 audit reports 1/4's M-03 class, this
    # session's own a3 reproduction): the drill resolves ONLY
    # PG_BIN/PATH — the tests' own PGBIN_PSQL knob (the _pg_seams
    # precedence) never reached it, so a host without psql on PATH
    # answered SystemExit(2) mid-test. The knob joins the precedence
    # first (the family's own psql_binary order).
    for candidate in (
        os.environ.get("PGBIN_PSQL", ""),
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if not candidate:
            continue
        cand = Path(candidate)
        if cand.is_file():
            return str(cand)
        if cand.is_dir() and (cand / "psql").is_file():
            return str(cand / "psql")
    print("[populated-upgrade] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def _run(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args, env=env, capture_output=True, text=True
    )


def _git_show(ref: str, path: str) -> str:
    proc = _run(["git", "-C", str(REPO), "show", f"{ref}:{path}"], os.environ.copy())
    if proc.returncode != 0:
        print(f"[populated-upgrade] git show {ref}:{path} FAILED")
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(2)
    return proc.stdout


def _baseline_ref() -> str:
    """The PREVIOUS rung's schema commit: the ELDEST commit whose schema
    header still READS v1.2.102 — the pickaxe returns both the ADD hit
    (the header moved ONTO v1.2.102) and the REMOVE hit (the header moved
    OFF it, which is this session's own v1.2.103 commit whose schema
    reads v1.2.103); only the hits whose OWN header carries the literal
    qualify, and the eldest of those is the populated baseline (P313/Wave
    A: the previous resolution took the newest hit — the removal hit —
    and the drill compared fresh-vs-fresh, a tautological PARITY)."""
    proc = _run(
        ["git", "-C", str(REPO), "log", "--format=%H", "-S", "Version:    1.2.102",
         "--", "apps/backend/database_schema.sql"],
        os.environ.copy(),
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        print("[populated-upgrade] the v1.2.102 baseline commit not found")
        raise SystemExit(2)
    qualifying: list[str] = []
    for ref in proc.stdout.strip().splitlines():
        header = _run(
            ["git", "-C", str(REPO), "show", f"{ref}:apps/backend/database_schema.sql"],
            os.environ.copy(),
        )
        if header.returncode != 0:
            continue
        if "Version:    1.2.102" in header.stdout[:2000]:
            qualifying.append(ref)
    if not qualifying:
        print("[populated-upgrade] no pickaxe hit carries the v1.2.102 header "
              "(the removal-only hit — the drill cannot resolve a baseline)")
        raise SystemExit(2)
    return qualifying[-1]


def resolve_chain(repo: Path) -> list[Path]:
    """P330 (the 2026-12-29 audit reports' M-01/M-03/M-05 row): the
    chain resolves UP FRONT — every applier must exist, and the chain's
    tail must carry the schema header's rung version (the never-trail
    invariant, enforced by the drill itself rather than only by the
    test family). The pre-P330 loop ``continue``d past a missing
    applier, so a partial checkout still answered PARITY over the rungs
    it happened to carry. Exit 2 names the absent file; nothing is
    created before this returns."""
    import re

    resolved: list[Path] = []
    for script in THE_CHAIN:
        applier = repo / "scripts" / script
        if not applier.is_file():
            print(
                f"[populated-upgrade] REQUIRED applier scripts/{script} is "
                "MISSING from this checkout — the chain cannot replay every "
                "rung (fail-closed; nothing was touched)"
            )
            raise SystemExit(2)
        resolved.append(applier)
    header = (repo / "apps" / "backend" / "database_schema.sql").read_text(
        encoding="utf-8"
    )[:4000]
    header_version = re.search(r"Version:\s+(\d+\.\d+\.\d+)", header)
    tail_source = resolved[-1].read_text(encoding="utf-8")
    tail_version = re.search(r'RUNG_VERSION\s*=\s*"(\d+\.\d+\.\d+)"', tail_source)
    # P333: either miss is exit 2 — the pre-P333 `if header_version and
    # tail_version:` guard fired only when BOTH regexes matched, so a
    # malformed schema header or an applier without the
    # `RUNG_VERSION = "x.y.z"` constant passed silently.
    if not header_version:
        print(
            "[populated-upgrade] the schema header apps/backend/database_schema.sql "
            "carries no readable `Version: x.y.z` line — the never-trail check "
            "has nothing to compare (fail-closed; nothing was touched)"
        )
        raise SystemExit(2)
    if not tail_version:
        print(
            f"[populated-upgrade] the chain tail {THE_CHAIN[-1]} carries no "
            '`RUNG_VERSION = "x.y.z"` constant — the never-trail check has '
            "nothing to compare (fail-closed; nothing was touched)"
        )
        raise SystemExit(2)
    if header_version.group(1) != tail_version.group(1):
        print(
            f"[populated-upgrade] the chain tail {THE_CHAIN[-1]} carries "
            f"rung {tail_version.group(1)} but the schema header reads "
            f"{header_version.group(1)} — the chain trails the rungs the "
            "file carries (fail-closed; nothing was touched)"
        )
        raise SystemExit(2)
    return resolved


def main() -> int:
    psql = _psql()
    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[populated-upgrade] PGPASSWORD is REQUIRED")
        return 2
    env = os.environ.copy()
    env["PGPASSWORD"] = password
    host = os.environ.get("PGHOST", "127.0.0.1")
    user = os.environ.get("PGUSER", "ledgersg")

    base_args = [psql, "-v", "ON_ERROR_STOP=1", "-h", host, "-U", user]

    # P330: the chain resolves BEFORE anything is created — a partial
    # checkout never leaves a half-replayed drill volume behind
    resolved_chain = resolve_chain(REPO)

    # 1. the scratch volume: drop-if-exists, load the v1.2.89 baseline
    drop = _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
    if drop.returncode != 0:
        print(drop.stderr, file=sys.stderr)
        return 2
    create = _run(
        base_args + ["-d", "postgres", "-c", f"CREATE DATABASE {SCRATCH} OWNER {user}"],
        env,
    )
    if create.returncode != 0:
        print(create.stderr, file=sys.stderr)
        return 2
    baseline_sql = _git_show(_baseline_ref(), "apps/backend/database_schema.sql")
    import tempfile
    baseline_path = ""
    try:
        with tempfile.NamedTemporaryFile(
            "w", suffix=".sql", delete=False
        ) as fh:
            fh.write(baseline_sql)
            baseline_path = fh.name
        load = _run(base_args + ["-d", SCRATCH, "-f", baseline_path], env)
    finally:
        if baseline_path:
            Path(baseline_path).unlink(missing_ok=True)  # P313/A4: no leak
    if load.returncode != 0:
        print("[populated-upgrade] the baseline load FAILED (infra, not drift)")
        print(load.stderr[-2000:], file=sys.stderr)
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
        return 2

    populate = _run(base_args + ["-d", SCRATCH, "-c", POPULATION_SQL], env)
    if populate.returncode != 0:
        print("[populated-upgrade] the representative population FAILED")
        print(populate.stderr[-2000:], file=sys.stderr)
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
        return 2
    # P314/A3: the population is ASSERTED, never assumed — both RESTRICT
    # families must carry rows (a silent zero-row INSERT..SELECT is the
    # no-op class the drill exists to catch).
    for fam in ("gst.threshold_snapshot", "banking.bank_transaction"):
        got = _run(
            base_args + ["-d", SCRATCH, "-tAc", f"SELECT count(*) FROM {fam}"],
            env,
        )
        if got.returncode != 0 or (got.stdout.strip() or "0") == "0":
            print(f"[populated-upgrade] the {fam} population is EMPTY — "
                  "the drill's RESTRICT evidence is unexercised (fail-closed)")
            _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
            return 2

    # 2. the applier chain replays over the populated volume
    for script, applier in zip(THE_CHAIN, resolved_chain, strict=True):
        chain_env = env.copy()
        chain_env["PGDATABASE"] = SCRATCH
        chain_env["PGTESTDATABASE"] = SCRATCH
        chain_env["PG_BIN"] = psql
        proc = _run([sys.executable, str(applier)], chain_env)
        print(f"[populated-upgrade] {script}: exit {proc.returncode}")
        if proc.stdout.strip():
            print(proc.stdout.strip()[:400])
        if proc.returncode not in (0, 3):
            print(f"[populated-upgrade] {script} FAILED over the populated volume")
            print(proc.stderr[-2000:], file=sys.stderr)
            _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
            return 2

    # 3. the catalog comparison: the upgraded scratch vs a fresh load
    fresh = SCRATCH + "_fresh"
    _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {fresh}"], env)
    fresh_create = _run(
        base_args + ["-d", "postgres", "-c", f"CREATE DATABASE {fresh} OWNER {user}"],
        env,
    )
    fresh_load = _run(base_args + ["-d", fresh, "-f", str(SCHEMA_FILE)], env)
    if fresh_create.returncode != 0 or fresh_load.returncode != 0:
        print("[populated-upgrade] the fresh comparison load FAILED (infra)")
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {fresh}"], env)
        return 2

    drift = False
    schemas = "'core','coa','gst','journal','invoicing','banking','audit'"
    namespaces = (
        "'core'::regnamespace,'coa'::regnamespace,'gst'::regnamespace,"
        "'journal'::regnamespace,'invoicing'::regnamespace,"
        "'banking'::regnamespace,'audit'::regnamespace"
    )
    # P319/B (the 2026-12-27 audit reports' M-01 breadth row): the
    # comparison family widens from 4 dimensions to the parity
    # family's own 11 (schema_parity_check.py's list — indexes,
    # triggers, function bodies, RLS flags, views, sequences, and the
    # app-role table grants join tables/columns/policies/constraints;
    # schema_rungs stays excluded by the P313 design decision — the
    # fresh-boot vs applier applied_by divergence is a false-drift
    # class, not drift). Each query normalizes to the drill's own
    # single-string-per-row shape (||-concatenated columns, ORDER BY 1).
    for dimension, query in (
        ("tables", "SELECT table_schema || '.' || table_name FROM information_schema.tables "
                   f"WHERE table_schema IN ({schemas}) "
                   "AND table_name NOT LIKE 'auth\\_%' ORDER BY 1"),
        ("columns", "SELECT table_schema || '.' || table_name || ':' || column_name "
                    "|| ':' || data_type FROM information_schema.columns "
                    f"WHERE table_schema IN ({schemas}) "
                    "AND table_name NOT LIKE 'auth\\_%' ORDER BY 1"),
        ("policies", "SELECT schemaname || '.' || tablename || ':' || policyname FROM pg_policies "
                     f"WHERE schemaname IN ({schemas}) ORDER BY 1"),
        ("constraints", "SELECT conrelid::regclass::text || ':' || conname || ':' "
                        "|| pg_get_constraintdef(oid) FROM pg_constraint "
                        f"WHERE connamespace IN ({namespaces}) ORDER BY 1"),
        ("indexes", "SELECT schemaname || '.' || tablename || ':' || indexname || ':' "
                    "|| indexdef FROM pg_indexes "
                    f"WHERE schemaname IN ({schemas}) "
                    "AND tablename NOT LIKE 'auth\\_%' ORDER BY 1"),
        ("triggers", "SELECT n.nspname || '.' || c.relname || ':' || t.tgname || ':' "
                     "|| pg_get_triggerdef(t.oid) FROM pg_trigger t "
                     "JOIN pg_class c ON c.oid = t.tgrelid "
                     "JOIN pg_namespace n ON n.oid = c.relnamespace "
                     f"WHERE n.nspname IN ({schemas}) AND NOT t.tgisinternal "
                     "AND c.relname NOT LIKE 'auth\\_%' ORDER BY 1"),
        ("function_bodies", "SELECT n.nspname || '.' || p.proname || ':' || "
                            "pg_get_function_identity_arguments(p.oid) || ':' "
                            "|| pg_get_functiondef(p.oid) FROM pg_proc p "
                            "JOIN pg_namespace n ON n.oid = p.pronamespace "
                            f"WHERE n.nspname IN ({schemas}) AND p.prokind = 'f' "
                            "ORDER BY 1"),
        ("rls_flags", "SELECT n.nspname || '.' || c.relname || ':' || c.relrowsecurity "
                      "|| ':' || c.relforcerowsecurity FROM pg_class c "
                      "JOIN pg_namespace n ON n.oid = c.relnamespace "
                      f"WHERE n.nspname IN ({schemas}) "
                      "AND c.relname NOT LIKE 'auth\\_%' AND c.relkind IN ('r','v') "
                      "ORDER BY 1"),
        ("views", "SELECT schemaname || '.' || viewname || ':' || definition "
                  f"FROM pg_views WHERE schemaname IN ({schemas}) ORDER BY 1"),
        ("sequences", "SELECT sequence_schema || '.' || sequence_name || ':' || data_type "
                      "|| ':' || start_value || ':' || minimum_value || ':' "
                      "|| maximum_value || ':' || cycle_option "
                      f"FROM information_schema.sequences "
                      f"WHERE sequence_schema IN ({schemas}) "
                      "AND sequence_name NOT LIKE 'auth\\_%' ORDER BY 1"),
        ("table_grants", "SELECT table_schema || '.' || table_name || ':' || grantee || ':' "
                         "|| string_agg(privilege_type, ',' ORDER BY privilege_type) "
                         "FROM information_schema.table_privileges "
                         f"WHERE table_schema IN ({schemas}) AND grantee IN "
                         "('ledgersg_app','ledgersg_retention') "
                         "AND table_name NOT LIKE 'auth\\_%' "
                         "GROUP BY table_schema, table_name, grantee ORDER BY 1"),
    ):
        upgraded = _run(base_args + ["-d", SCRATCH, "-tAc", query], env)
        freshrun = _run(base_args + ["-d", fresh, "-tAc", query], env)
        if upgraded.returncode != 0 or freshrun.returncode != 0:
            print(f"[populated-upgrade] the {dimension} probe FAILED (infra)")
            print("[populated-upgrade] a failed probe is NOT parity "
                  "(the comparison lane is fail-closed, like the load lane)")
            drift = True
            continue
        if upgraded.stdout != freshrun.stdout:
            drift = True
            up = set(upgraded.stdout.splitlines())
            fr = set(freshrun.stdout.splitlines())
            print(f"[populated-upgrade] DRIFT on {dimension}:")
            for row in sorted(fr - up)[:10]:
                print(f"  fresh-only: {row}")
            for row in sorted(up - fr)[:10]:
                print(f"  upgraded-only: {row}")

    # 3b. the RESTRICT refusal probe (P313/A2): the populated org — with
    # its threshold_snapshot + bank_transaction statutory rows — must
    # REFUSE deletion on the upgraded volume (the rung's own CASCADE ->
    # RESTRICT move, observed against live rows, not an empty catalog).
    # P315/B4: the probe runs with psql's client-side verbose error
    # verbosity (PSQL_ERROR_VERBOSITY=verbose) so the SQLSTATE 23503 is
    # LITERALLY observable in stderr (the default verbosity hides the
    # code — the P314 match rode the message-text arm and the "23503
    # observed" claim was overstated).
    refusal_env = env.copy()
    refusal_env["PSQL_ERROR_VERBOSITY"] = "verbose"
    refusal = _run(
        base_args + ["-d", SCRATCH, "-tAc",
                     "DELETE FROM core.organisation "
                     "WHERE uen = 'T312DRILL01'"],
        refusal_env,
    )
    if refusal.returncode == 0:
        print("[populated-upgrade] DRIFT: the populated org DELETED — the "
              "org FK is not RESTRICT on the upgraded volume")
        drift = True
    elif "23503" in refusal.stderr or "violates foreign key" in refusal.stderr:
        # P314/A4: the refusal must BE the FK violation — an unrelated
        # failure (connection refused, permission) is infra, never the
        # expected posture (the fail-open lane closed).
        print("[populated-upgrade] the populated org refuses deletion "
              "(the RESTRICT posture holds over live rows — FK violation "
              "23503 observed)")
    else:
        print("[populated-upgrade] the refusal probe FAILED (infra — not "
              "the FK violation: " + refusal.stderr.strip()[:200] + ")")
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {fresh}"], env)
        return 2

    # 3c. P319/B — the app-role negative probe battery (the docstring's
    # own advertised step 4, never implemented — the audits' M-01 row):
    # an ledgersg_app session (the deployed application role, its own
    # DSN) must read ZERO tenant rows WITHOUT the tenant GUC on BOTH
    # volumes — the RLS fail-closed posture is what the upgrade must
    # preserve (the upgraded volume answers exactly what the fresh one
    # does). The scratch carries the drill's populated org row (1 row
    # superuser-side); the app-role session must still read 0 — the
    # fence, observed through the application's own role. The password
    # rides the APP_ROLE_PASSWORD knob (the dev-parity convention the
    # RLS suite documents: CHANGE_ME_IN_PRODUCTION in dev/CI; a real
    # deployment sets its own).
    app_password = os.environ.get("APP_ROLE_PASSWORD", "CHANGE_ME_IN_PRODUCTION")
    app_env = env.copy()
    app_env["PGPASSWORD"] = app_password
    for volume, label in ((SCRATCH, "the upgraded"), (fresh, "the fresh")):
        app_probe = _run(
            [psql, "-v", "ON_ERROR_STOP=1", "-h", host, "-U", "ledgersg_app",
             "-d", volume, "-tAc", "SELECT count(*) FROM core.organisation"],
            app_env,
        )
        if app_probe.returncode != 0:
            print(f"[populated-upgrade] the app-role probe on {label} FAILED "
                  "(infra — never parity): " + app_probe.stderr.strip()[:200])
            _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"], env)
            _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {fresh}"], env)
            return 2
        rows_read = (app_probe.stdout.strip() or "-1").splitlines()[-1]
        if rows_read != "0":
            print(f"[populated-upgrade] DRIFT: the app role reads {rows_read} "
                  f"organisation row(s) on {label} volume without the tenant "
                  "GUC — the RLS fail-closed posture did not survive")
            drift = True
        else:
            print(f"[populated-upgrade] the app-role session reads 0 tenant rows "
                  f"on {label} volume (the RLS posture holds)")

    # 4. cleanup (both scratches)
    for db in (SCRATCH, fresh):
        _run(base_args + ["-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {db}"], env)

    if drift:
        print("[populated-upgrade] DRIFT — the populated upgrade diverges from the fresh load")
        return 1
    print("[populated-upgrade] PARITY — the populated v1.2.102 volume upgrades "
          "to the fresh (current-header) shape through the applier chain (the 11 "
          "catalog dimensions + the RESTRICT refusal + the app-role "
          "negative probes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
