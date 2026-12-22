#!/usr/bin/env python3
"""P244 — the schema-rung ledger rung apply script (the env-
parameterized apply_p243 precedent).

Applies the v1.2.83 rung (the core.schema_rung_history table + its
SELECT policy + the fresh-boot seed + the §P243 five-rider riders,
idempotently — a plain re-run is a no-op) to both live databases, then
stamps the ledger row with the live schema-file SHA-256 and the
``apply_p244_rung`` provenance label.

The environment (the P243 convention — never a password literal):
    PG_BIN        the psql binary's directory (default: shutil.which)
    PGHOST        default 127.0.0.1
    PGUSER        default ledgersg (a superuser-capable role)
    PGPASSWORD    (required)
    PGDATABASE    default ledgersg_dev
    PGTESTDATABASE default test_ledgersg_dev

Usage:
    python3 scripts/apply_p244_rung.py            # apply to both
    python3 scripts/apply_p244_rung.py --resolve-only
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
    start = text.index("-- P244. The schema-rung ledger rung")
    end = text.index("RAISE NOTICE '§P244", start)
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
        print("[apply_p244] PGPASSWORD is required (the env-parameterized "
              "convention — never a literal)")
        raise SystemExit(2)

    env = dict(os.environ)
    env["PGPASSWORD"] = conf["password"]

    sql = _rung_sql()
    # P260: the extraction guard — refuse BEFORE any database is touched
    from _extraction_guard import guard_foreign_rungs

    refusal = guard_foreign_rungs(sql, "P244")
    if refusal:
        print(f"[apply_p244_rung] {refusal}")
        sys.exit(1)
    for db in conf["databases"]:
        print(f"[apply_p244] applying the v1.2.83 rung to {db} ...")
        proc = subprocess.run(
            [conf["psql"], "-v", "ON_ERROR_STOP=1", "-h", conf["host"],
             "-U", conf["user"], "-d", db],
            input=sql, text=True, capture_output=True, env=env,
        )
        if proc.returncode != 0:
            print(f"[apply_p244] FAILED on {db}:\n{proc.stderr[:2000]}")
            raise SystemExit(1)
        tail = [ln for ln in proc.stdout.splitlines() if ln.strip()][-1:]
        print(f"[apply_p244] {db}: {tail[0] if tail else 'OK'}")

    # the ledger stamp (the live file hash + the apply-path label) —
    # P274 (R1-HIGH-03): THIS rung's own version (the pre-P274 shape
    # omitted --rung-version, so the stamper pinned the TIP version
    # 1.2.89 — a FALSE stamp on a 1.2.83 rung) and a failed stamp is
    # FATAL (never a printed warning that answers 0)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p244_rung",
         "--rung-version", "1.2.83"],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    # P294/D3 (the P293 register's Info-5 family note): the stamper's
    # rc==3 is the TYPED already-ahead outcome (a held volume whose
    # ledger carries a newer rung) — the p278+ settled convention,
    # never fatal (the pre-P294 shape answered "STAMP FAILED" for the
    # documented no-op)
    if stamp.returncode == 3:
        print(
            "[apply_p244] the ledger already carries a newer rung — "
            "the documented already-ahead posture (warning, not fatal)"
        )
    elif stamp.returncode != 0:
        print(f"[apply_p244] STAMP FAILED: {stamp.stderr[:500]}")
        sys.exit(1)
    print("[apply_p244] done — both databases carry v1.2.83 + the stamped ledger row")


if __name__ == "__main__":
    main()
