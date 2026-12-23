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

# P295/Wave F2 (the register's standing row — the P289/L-2 class
# closed family-wide): the shared ordered-history pre-flight gate.
# The loop idiom rides gated_databases; an already-ahead volume is
# SKIPPED typed (the DDL never moves an object a newer rung governs),
# a refused volume is fatal, an all-ahead run answers exit 3 before
# any stamp.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import gated_databases  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"


def _resolve() -> dict[str, str]:
    # P295/L-1b (the family's PG_BIN convention split, closed at the
    # resolution seam): PG_BIN may be the BINARY path (the p286+
    # runbook convention, the shared stamper's own dual-tolerant
    # resolution) or the DIRECTORY (the pre-p278 shape this family
    # carried) — both are honoured; neither set resolves through
    # which psql. A missing psql answers the typed exit-2 refusal.
    candidate = os.environ.get("PG_BIN", "")
    psql_bin = ""
    if candidate:
        cand = Path(candidate)
        if cand.is_file():
            psql_bin = str(cand)
        # P296/C: the join is validated a FILE (a directory
        # lacking psql falls through to which — never a phantom
        # path that skips both the fallback and the typed refusal)
        elif cand.is_dir() and (cand / "psql").is_file():
            psql_bin = str(cand / "psql")
    if not psql_bin:
        which = shutil.which("psql")
        if which:
            psql_bin = which
    if not psql_bin:
        print("[apply_p245_rung] psql not found (PG_BIN / PATH)")
        raise SystemExit(2)
    return {
        "psql": psql_bin,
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


RUNG_VERSION = "1.2.84"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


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
    for db in gated_databases(
        conf["databases"], conf["psql"], env,
        RUNG_VERSION, "apply_p245",
    ):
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

    # the ledger stamp (the live file hash + the apply-path label).
    # P265 (R15 DB-02's residual): the pre-P265 shape printed a
    # failed stamp as a WARNING then reported done — the fail-open
    # class the P263 wave closed for p249/p253/_stamp_schema_rung
    # but never here (p245 was named in the P263 §0 CONFIRMED
    # column; the independent re-validation pass caught the miss).
    # The stamp is FATAL on failure and names THIS rung's own
    # version (the F2 doctrine — the rung, never the file header):
    # applying p245 on a volume whose schema file already carries a
    # newer header must never stamp that header as the applied rung.
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p245_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
            "[apply_p245] the ledger already carries a newer rung "
            "— the 1.2.84 stamp is the documented already-ahead "
            "posture (the objects were verified above; warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p245] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print("[apply_p245] done — both databases carry v1.2.84")


if __name__ == "__main__":
    main()
