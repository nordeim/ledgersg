#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""P245 — the settlement cash/GL linkage rung apply script (the env-
parameterized apply_p243 precedent).

Applies the v1.2.84 rung (the linkage column family + the at-most-one
CHECK + the three duplicate-reuse partial uniques), idempotently — a plain re-run is a no-op) to both live databases, then
stamps the ledger row with the live schema-file SHA-256 and the
``apply_p245_rung`` provenance label.

The environment (the P243 convention — never a password literal):
    PG_BIN        the psql binary's directory (default: shutil.which)
    PGHOST        default 127.0.0.1
    PGUSER        default ledgersg (a superuser-capable role)
    PGPASSWORD    (required)
    PGDATABASE    default ledgersg_dev
    PGTESTDATABASE default test_ledgersg_dev

Usage:
    python3 scripts/apply_p245_rung.py            # apply to both
    python3 scripts/apply_p245_rung.py --resolve-only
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


def _resolve() -> dict[str, str]:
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
    """The §P244 block + the §P243 riders, extracted from the schema
    file (the LAST occurrence discipline — a function re-created by a
    later rung is the one that applies)."""
    text = SCHEMA.read_text(encoding="utf-8")
    start = text.index("-- P245. The settlement cash/GL linkage rung")
    end = text.index("RAISE NOTICE '§P245", start)
    end = text.index("END $$;", end) + len("END $$;")
    return text[start:end]


def main() -> None:
    resolve_only = "--resolve-only" in sys.argv
    conf = _resolve()
    if resolve_only:
        for key, value in conf.items():
            print(f"  {key} = {value if key != 'password' else '***'}")
        raise SystemExit(0)
    if not conf["password"]:
        print("[apply_p245] PGPASSWORD is required (the env-parameterized "
              "convention — never a literal)")
        raise SystemExit(2)

    env = dict(os.environ)
    env["PGPASSWORD"] = conf["password"]

    sql = _rung_sql()
    # P260: the extraction guard — refuse BEFORE any database is touched
    from _extraction_guard import guard_foreign_rungs

    refusal = guard_foreign_rungs(sql, "P245")
    if refusal:
        print(f"[apply_p245_rung] {refusal}")
        sys.exit(1)
    for db in conf["databases"]:
        print(f"[apply_p245] applying the v1.2.84 rung to {db} ...")
        proc = subprocess.run(
            [conf["psql"], "-v", "ON_ERROR_STOP=1", "-h", conf["host"],
             "-U", conf["user"], "-d", db],
            input=sql, text=True, capture_output=True, env=env,
        )
        if proc.returncode != 0:
            print(f"[apply_p245] FAILED on {db}:\n{proc.stderr[:2000]}")
            raise SystemExit(1)
        tail = [ln for ln in proc.stdout.splitlines() if ln.strip()][-1:]
        print(f"[apply_p245] {db}: {tail[0] if tail else 'OK'}")

    # the ledger stamp (the live file hash + the apply-path label)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p245_rung"],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode != 0:
        print(f"[apply_p245] stamp warning: {stamp.stderr[:500]}")
    print("[apply_p245] done — both databases carry v1.2.84")


if __name__ == "__main__":
    main()
