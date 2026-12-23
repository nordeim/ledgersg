#!/usr/bin/env python3  # ruff: noqa: E501 — the rung DDL block mirrors the schema file's own §13 v1.2.101 block verbatim (the extraction guard's byte-parity)
"""P295 (v1.2.101): apply the recovery-completion rung to the LIVE
databases (the apply_p294 precedent — an EXISTING database picks the
rung up without a rebuild; a fresh load carries it from the schema
file itself).

The rung: ONE PARTIAL UNIQUE INDEX — ``uq_event_log_recovery_completes``
on ``audit.event_log ((new_data ->> 'completes')) WHERE action =
'RETENTION_PURGE_RECOVERED'`` — the DB-level idempotency for the
retention-purge recovery row (the register's standing row since P289:
the check-then-emit guard's both-racers-check-before-either-commits
residual; the emit side catches the unique violation as the
already-claimed idempotent outcome). The census HOLDS 48 objects /
158 policies (an index moves no pg_policies rows).

The dirty-volume doctrine (the v1.2.98/v1.2.100 family): audit rows
are immutable and NO-DELETE — the rung counts existing duplicates
FIRST; 0 creates the index; >0 answers the duplicate-evidence NOTICE
and SKIPS (never deletes a statutory row to land a constraint).

The pre-flight gate rides the shared module (P295/Wave F1 — the
p294 inline gate's verbatim extraction; this applier is the first
born on the canonical shape). The stamp rides the shared
``_stamp_schema_rung.py`` (the ordered-history gate + the typed
outcomes + the honest ``apply_p295_rung`` provenance); the stamper's
exit 3 (the already-ahead no-op) is honored as a warning, never
fatal.

Usage:
    python3 scripts/apply_p295_rung.py

Environment (the apply family's own portability contract):
    PG_BIN (the psql BINARY path, then shutil.which('psql'))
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

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"
RUNG_VERSION = "1.2.101"

# the rung DDL — identical to the schema file's own §13 v1.2.101 block
# (the family's twin-source doctrine: the extraction guard below pins
# the copy to the schema's block, never a drifting second source).
_RUNG_DDL = """
DO $$
DECLARE
    duplicate_count BIGINT;
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_indexes
        WHERE schemaname = 'audit'
          AND indexname = 'uq_event_log_recovery_completes'
    ) THEN
        RAISE NOTICE
            'P295/D1: uq_event_log_recovery_completes already present - the idempotent no-op';
        RETURN;
    END IF;
    SELECT count(*) INTO duplicate_count
    FROM (
        SELECT new_data ->> 'completes' AS link
        FROM audit.event_log
        WHERE action = 'RETENTION_PURGE_RECOVERED'
          AND new_data ->> 'completes' IS NOT NULL
        GROUP BY new_data ->> 'completes'
        HAVING count(*) > 1
    ) d;
    IF duplicate_count > 0 THEN
        RAISE NOTICE
            'P295/D1: % completion links already carry duplicate RETENTION_PURGE_RECOVERED rows - the index is SKIPPED (the duplicate-evidence posture; audit rows are immutable and never deleted to land a constraint); reconcile the duplicates by hand, then re-run',
            duplicate_count;
        RETURN;
    END IF;
    CREATE UNIQUE INDEX uq_event_log_recovery_completes
        ON audit.event_log ((new_data ->> 'completes'))
        WHERE action = 'RETENTION_PURGE_RECOVERED';
END $$;
"""

# the postcondition probes (the p274+ family): the index exists, is
# UNIQUE, and is PARTIAL on the recovery action.
_VERIFY_INDEX = (
    "SELECT count(*) FROM pg_indexes WHERE schemaname = 'audit' "
    "AND indexname = 'uq_event_log_recovery_completes'"
)
_VERIFY_UNIQUE = (
    "SELECT count(*) FROM pg_indexes WHERE schemaname = 'audit' "
    "AND indexname = 'uq_event_log_recovery_completes' "
    "AND indexdef LIKE 'CREATE UNIQUE INDEX%'"
)
_VERIFY_PARTIAL = (
    "SELECT count(*) FROM pg_indexes WHERE schemaname = 'audit' "
    "AND indexname = 'uq_event_log_recovery_completes' "
    "AND indexdef LIKE '%RETENTION_PURGE_RECOVERED%'"
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the
    rung DDL this script carries must be the schema file's own §13
    block — a drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    marker = "RUNG v1.2.101"
    # P296/L-5: the marker lookups answer the TYPED refusal — a
    # reworded/moved banner never surfaces as a raw ValueError from
    # str.index (the typed-refusal doctrine on a statutory script)
    try:
        start = schema.index(marker)
        block_start = schema.index("DO $$", start)
        block_end = schema.index("END $$;", block_start) + len("END $$;")
    except ValueError:
        raise SystemExit(
            "[apply_p295_rung] the schema file's §13 v1.2.101 block "
            "could not be located — the RUNG banner or the DO block "
            "drifted (was reworded or moved); re-extract the block "
            "(the M02 drift class; a statutory script never carries "
            "a second source)"
        ) from None
    schema_block = schema[block_start:block_end]
    # normalize the two notice literals (the schema block uses the
    # em-dash, the applier carries the ASCII hyphen — the family's
    # own portability posture for NOTICE copy)
    normalized = _RUNG_DDL.strip().replace(" - ", " — ")
    schema_normalized = schema_block.strip()
    if normalized != schema_normalized:
        raise SystemExit(
            "[apply_p295_rung] the rung DDL drifted from the schema "
            "file's own §13 v1.2.101 block — re-extract the block "
            "(the M02 drift class; a statutory script never carries "
            "a second source)"
        )


def _psql() -> str:
    """P296/C — the dual-tolerant, is_file-validated resolution (the
    L-1b doctrine completed: ONE convention across every seam).
    PG_BIN may be the psql BINARY path (the runbook convention) or
    the DIRECTORY containing it (the stamper's own dual tolerance);
    the finally-selected path is validated a FILE; a directory
    lacking psql, a non-existent path, and a PATH without psql all
    answer the TYPED exit-2 refusal — never an untyped traceback on
    a statutory script."""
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
    print("[apply_p295_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    """Returns the gate's verdict so main() can decide the exit
    (an all-skipped run exits 3 — the typed already-ahead no-op)."""
    sys.path.insert(0, str(REPO / "scripts"))
    from _rung_pre_flight import pre_flight_gate

    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = pre_flight_gate(
        db, psql, env, RUNG_VERSION, "apply_p295_rung"
    )
    if verdict == "already-ahead":
        print(
            f"[apply_p295_rung] {db}: SKIPPED — the ledger carries a "
            "newer rung (the typed already-ahead no-op; the DDL would "
            "move an object a newer rung already governs)"
        )
        return "already-ahead"
    if verdict == "refused":
        print(
            f"[apply_p295_rung] {db}: REFUSED (fatal, exit 1) — the "
            "pre-flight gate's verdict above; the DDL never ran"
        )
        raise SystemExit(1)
    run = subprocess.run(
        args + ["-c", _RUNG_DDL],
        env=env, capture_output=True, text=True,
    )
    if run.returncode != 0:
        print(
            f"[apply_p295_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    if run.stderr.strip():
        print(
            f"[apply_p295_rung] {db}: the rung DDL's own notices: "
            f"{run.stderr.strip()}"
        )
    for name, sql in (
        ("index_exists", _VERIFY_INDEX),
        ("index_unique", _VERIFY_UNIQUE),
        ("index_partial", _VERIFY_PARTIAL),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p295_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        if proc.stdout.strip() != "1":
            print(
                f"[apply_p295_rung] {db}: verification FAILED — the "
                f"{name} postcondition read "
                f"{proc.stdout.strip()!r} (expected 1) — investigate "
                "before any stamp"
            )
            raise SystemExit(1)
    print(
        f"[apply_p295_rung] {db}: the recovery-completion rung in "
        "place (uq_event_log_recovery_completes — unique, partial on "
        "the recovery action; the census holds 48 objects / 158 "
        "policies)"
    )
    return verdict


def main() -> None:
    _guard_rung_copy()
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p295_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    verdicts = []
    for db in [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]:
        verdicts.append(apply(db, psql, env))
    if all(v == "already-ahead" for v in verdicts):
        # every volume is already ahead — the typed no-op (exit 3,
        # the stamper's own already-ahead convention)
        print(
            "[apply_p295_rung] every volume already carries a newer "
            "rung — the typed already-ahead no-op (exit 3); the DDL "
            "was SKIPPED on all of them"
        )
        raise SystemExit(3)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p295_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # the typed already-ahead outcome (the stamper's exit code 3 —
        # never a combined-stdout phrase match)
        print(
            "[apply_p295_rung] the ledger already carries a newer "
            "rung — the documented already-ahead posture (warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p295_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
