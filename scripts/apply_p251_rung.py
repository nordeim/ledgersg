#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""P251 — the logout access-token scoping rung apply script (the
env-parameterized apply_p249 precedent).

Applies the v1.2.86 rung (the core.session_revoke table + its index +
the RLS posture + the policies + the audit trigger + the grant + the
fresh-boot seed, idempotently — a plain re-run is a no-op) to both
live databases, then stamps the ledger row with the live schema-file
SHA-256 and the ``apply_p251_rung`` provenance label.

The environment (the P243 convention — never a password literal):
    PG_BIN        the psql binary's directory (default: shutil.which)
    PGHOST        default 127.0.0.1
    PGUSER        default ledgersg (a superuser-capable role)
    PGPASSWORD    (required)
    PGDATABASE    default ledgersg_dev
    PGTESTDATABASE default test_ledgersg_dev

Usage:
    python3 scripts/apply_p251_rung.py            # apply to both
    python3 scripts/apply_p251_rung.py --resolve-only
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"


def _resolve() -> dict[str, object]:
    pgbin = os.environ.get("PG_BIN") or str(Path(shutil.which("psql") or "psql").parent)
    return {
        "psql": str(Path(pgbin) / "psql"),
        "host": os.environ.get("PGHOST", "127.0.0.1"),
        "user": os.environ.get("PGUSER", "ledgersg"),
        "password": os.environ.get("PGPASSWORD", ""),
        "databases": [
            os.environ.get("PGDATABASE", "ledgersg_dev"),
            os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
        ],
    }


def _rung_sql() -> str:
    """The §P251 block, extracted from the schema file (the rung's
    own text — the seed's ON CONFLICT line closes it)."""
    text = SCHEMA.read_text(encoding="utf-8")
    start = text.index("-- §P251. The logout access-token scoping rung")
    end = text.index("ON CONFLICT (version) DO NOTHING;", start)
    end += len("ON CONFLICT (version) DO NOTHING;")
    return text[start:end]


def main() -> None:
    resolve_only = "--resolve-only" in sys.argv
    conf = _resolve()
    if resolve_only:
        for key, value in conf.items():
            print(f"  {key} = {value if key != 'password' else '***'}")
        raise SystemExit(0)
    if not conf["password"]:
        print("[apply_p251] PGPASSWORD is required (the env-parameterized "
              "convention — never a literal)")
        raise SystemExit(2)

    env = dict(os.environ)
    env["PGPASSWORD"] = str(conf["password"])

    sql = _rung_sql()
    # P260: the extraction guard — refuse BEFORE any database is touched
    from _extraction_guard import guard_foreign_rungs

    refusal = guard_foreign_rungs(sql, "P251")
    if refusal:
        print(f"[apply_p251_rung] {refusal}")
        sys.exit(1)
    for db in conf["databases"]:
        print(f"[apply_p251] applying the v1.2.86 rung to {db} ...")
        proc = subprocess.run(
            [str(conf["psql"]), "-v", "ON_ERROR_STOP=1", "-h", str(conf["host"]),
             "-U", str(conf["user"]), "-d", str(db)],
            input=sql, text=True, capture_output=True, env=env,
        )
        if proc.returncode != 0:
            print(f"[apply_p251] FAILED on {db}:\n{proc.stderr[:2000]}")
            raise SystemExit(1)
        tail = [ln for ln in proc.stdout.splitlines() if ln.strip()][-1:]
        print(f"[apply_p251] {db}: {tail[0] if tail else 'OK'}")

    # the ledger stamp (the live file hash + the apply-path label) —
    # P274 (R1-HIGH-03): THIS rung's own version (the pre-P274 shape
    # omitted --rung-version, so the stamper pinned the TIP version
    # 1.2.89 — a FALSE stamp on a 1.2.86 rung) and a failed stamp is
    # FATAL (never a printed warning that answers 0)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p251_rung",
         "--rung-version", "1.2.86"],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    # P294/D3 (the P293 register's Info-5 family note): the stamper's
    # rc==3 is the TYPED already-ahead outcome — the p278+ settled
    # convention, never fatal
    if stamp.returncode == 3:
        print(
            "[apply_p251] the ledger already carries a newer rung — "
            "the documented already-ahead posture (warning, not fatal)"
        )
    elif stamp.returncode != 0:
        print(f"[apply_p251] STAMP FAILED: {stamp.stderr[:500]}")
        sys.exit(1)
    print("[apply_p251] done — both databases carry v1.2.86")


if __name__ == "__main__":
    main()
