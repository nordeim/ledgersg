#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL mirrors the schema file's own v1.2.100 block byte-for-byte
"""P294 — the v1.2.100 rung's apply script (the registered rung family,
docs/REMEDIATION_PLAN_2026-12-23_P294.md §1 Wave D).

The P294 wave added the rung's forms to
``apps/backend/database_schema.sql`` itself (the inline §3
CREATE TABLE now reads ON DELETE RESTRICT + the §13 ladder block);
this script applies the same rung to HELD volumes (the apply
family's own portability contract — an upgraded database must never
reach the 1.2.100 label without the objects):

  §P294/D1 — banking.payment's org FK CASCADE → RESTRICT (report
  5's L-01 OPEN half, re-validated at HEAD 4da9efce): the statutory
  payment record never reads as org-delete-cascadable. The
  v1.2.98 (c) arm's identical DO-block shape: drop whatever org FK
  the volume carries, re-add as RESTRICT; a dirty volume (orphaned
  payments) lands the constraint NOT VALID — never deletes a
  statutory row to land a constraint.

CENSUS: HOLDS 48 objects / 158 policies (an FK action move adds no
table, no policy).

Usage:
    python3 scripts/apply_p294_rung.py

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

REPO = Path(__file__).resolve().parents[1]
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"
RUNG_VERSION = "1.2.100"


def _version_tuple(v: str) -> tuple[int, ...]:
    """The numeric comparison form (the stamper's own convention,
    scripts/_stamp_schema_rung.py — '1.2.100' > '1.2.99' as
    (1,2,100) > (1,2,99), the OPPOSITE of what a text max() would
    answer)."""
    return tuple(int(part) for part in v.split("."))


_RUNG_DDL = """
-- P294/D1 (v1.2.100): the banking.payment org FK swap — drop
-- whatever org FK the volume carries (the fresh load's inline
-- RESTRICT included — idempotent), re-add as RESTRICT. A dirty
-- volume (orphaned payments) falls back to NOT VALID: the forward
-- protection holds, and NO statutory record is ever deleted to
-- make a constraint land (the v1.2.98 doctrine).
DO $$
DECLARE
    fk_name TEXT;
    orphan_count BIGINT;
BEGIN
    FOR fk_name IN
        SELECT conname FROM pg_constraint
        WHERE conrelid = 'banking.payment'::regclass
          AND contype = 'f'
          AND confrelid = 'core.organisation'::regclass
          AND conkey = ARRAY[
              (SELECT attnum FROM pg_attribute
               WHERE attrelid = 'banking.payment'::regclass
                 AND attname = 'org_id')
          ]::smallint[]
    LOOP
        EXECUTE format('ALTER TABLE banking.payment DROP CONSTRAINT %I', fk_name);
    END LOOP;
    BEGIN
        ALTER TABLE banking.payment ADD CONSTRAINT banking_payment_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT;
    EXCEPTION WHEN foreign_key_violation THEN
        SELECT count(*) INTO orphan_count FROM banking.payment p
        WHERE NOT EXISTS (
            SELECT 1 FROM core.organisation o WHERE o.id = p.org_id
        );
        RAISE NOTICE
            'P294/D1: % orphaned banking.payment rows — the FK lands NOT VALID (forward-enforced; validate after the cleanup)',
            orphan_count;
        ALTER TABLE banking.payment ADD CONSTRAINT banking_payment_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT NOT VALID;
    END;
END $$;
"""

# the postcondition: the payment org FK reads ON DELETE RESTRICT and
# exactly one such constraint exists (the drop-then-add shape)
_VERIFY_RESTRICT = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'banking.payment'::regclass "
    "AND contype = 'f' "
    "AND confrelid = 'core.organisation'::regclass "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%'"
)
_VERIFY_ONE = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'banking.payment'::regclass "
    "AND contype = 'f' "
    "AND confrelid = 'core.organisation'::regclass "
    "AND conkey = ARRAY[(SELECT attnum FROM pg_attribute "
    "WHERE attrelid = 'banking.payment'::regclass "
    "AND attname = 'org_id')]::smallint[]"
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
    print("[apply_p294_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def _pre_flight_gate(db: str, psql: str, env: dict[str, str]) -> str:
    """The ordered-history gate (the P288/P289 family shape): the
    ledger's versions must parse and none may be newer than this
    rung; the read failure discriminations are the settled typed
    verdicts (fresh-boot vs damaged volume vs failed probe)."""
    args = [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
            "-tAc",
            "SELECT version FROM core.schema_rung_history "
            "ORDER BY applied_at DESC"]
    proc = subprocess.run(args, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        stderr = proc.stderr or ""
        is_undefined_relation = (
            "42P01" in stderr
            or ("does not exist" in stderr and "relation" in stderr)
        )
        if is_undefined_relation:
            probe = subprocess.run(
                [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
                 "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
                 "-v", "VERBOSITY=verbose", "-tA", "-c",
                 "SELECT count(*) FROM pg_namespace "
                 "WHERE nspname = 'core'"],
                env=env, capture_output=True, text=True,
            )
            core_schema_absent = (
                probe.returncode == 0
                and probe.stdout.strip() == "0"
            )
            if core_schema_absent:
                return "fresh-boot"
            if probe.returncode != 0:
                print(
                    f"[apply_p294_rung] {db}: the namespace probe "
                    f"FAILED ({(probe.stderr or '')[:300]}) — the "
                    "DDL apply is refused (fail-closed; a failed "
                    "probe is never permission to classify)"
                )
                return "refused"
            print(
                f"[apply_p294_rung] {db}: the core schema is present "
                "but the rung ledger is missing — a DAMAGED held "
                "volume; the stamper's own refusal shape, never a "
                "fresh boot"
            )
            return "refused"
        print(
            f"[apply_p294_rung] {db}: the pre-flight ledger read "
            f"FAILED (fatal): {stderr[:300]}"
        )
        return "refused"
    versions = [
        line.strip() for line in proc.stdout.splitlines() if line.strip()
    ]
    if not versions:
        return "proceed"  # an empty ledger: nothing is ahead
    try:
        latest = max(versions, key=_version_tuple)
    except ValueError:
        bad: list[str] = []
        for row_v in versions:
            try:
                _version_tuple(row_v)
            except ValueError:
                bad.append(row_v)
        raise SystemExit(
            f"[apply_p294_rung] {db}: the rung ledger carries "
            f"MALFORMED version rows — {bad!r} — the typed "
            "refusal (never an unhandled traceback on a statutory "
            "record)"
        ) from None
    if _version_tuple(latest) > _version_tuple(RUNG_VERSION):
        return "already-ahead"
    return "proceed"


def apply(db: str, psql: str, env: dict[str, str]) -> str:
    """Returns the gate's verdict so main() can decide the exit
    (an all-skipped run exits 3 — the typed already-ahead no-op)."""
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    verdict = _pre_flight_gate(db, psql, env)
    if verdict == "already-ahead":
        print(
            f"[apply_p294_rung] {db}: SKIPPED — the ledger carries a "
            "newer rung (the DDL would move an FK this volume "
            "already governs; the typed already-ahead no-op)"
        )
        return "already-ahead"
    if verdict == "refused":
        print(
            f"[apply_p294_rung] {db}: REFUSED (fatal, exit 1) — the "
            "pre-flight gate's verdict above; the DDL never ran"
        )
        raise SystemExit(1)
    run = subprocess.run(
        args + ["-c", _RUNG_DDL],
        env=env, capture_output=True, text=True,
    )
    if run.returncode != 0:
        print(
            f"[apply_p294_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    if run.stderr.strip():
        print(
            f"[apply_p294_rung] {db}: the rung DDL's own notices: "
            f"{run.stderr.strip()}"
        )
    checks = {}
    for name, sql in (
        ("restrict", _VERIFY_RESTRICT),
        ("one_constraint", _VERIFY_ONE),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p294_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        checks[name] = proc.stdout.strip()
    if checks["restrict"] != "1" or checks["one_constraint"] != "1":
        print(
            f"[apply_p294_rung] {db}: verification FAILED {checks!r} "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p294_rung] {db}: the payment-retention rung in "
        "place (banking.payment's org FK reads ON DELETE RESTRICT; "
        "the census holds 48 objects / 158 policies)"
    )
    return verdict


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p294_rung] PGPASSWORD required")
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
            "[apply_p294_rung] every volume already carries a newer "
            "rung — the typed already-ahead no-op (exit 3); the DDL "
            "was SKIPPED on all of them"
        )
        raise SystemExit(3)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p294_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # the typed already-ahead outcome (the stamper's exit code 3 —
        # never a combined-stdout phrase match)
        print(
            "[apply_p294_rung] the ledger already carries a newer "
            "rung — the documented already-ahead posture (warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p294_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
