#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL mirrors the schema file's own P288 block byte-for-byte
"""P288 — the v1.2.99 rung's apply script (the registered rung family,
docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave A9).

The P288 wave added the rung's forms to
``apps/backend/database_schema.sql`` itself (every action-CHECK site
re-derived with the new word); this script applies the same rung to
HELD volumes (the apply family's own portability contract — an
upgraded database must never reach the 1.2.99 label without the
objects):

  §P288/A9 — the recovery-audit vocabulary: audit.event_log's
  chk_event_log_action CHECK re-derives with
  RETENTION_PURGE_RECOVERED — the --verify recovery arm's own action
  word. The P287 two-phase purge's resumable-publish recovery
  completed archives with NO audit row (the P126 doctrine violated);
  every completed recovery now lands its own CRITICAL audit row (the
  emit and the filesystem publish ride ONE transaction in the
  service).

CENSUS: HOLDS 48 objects / 158 policies (a CHECK-constraint word
moves no table, no policy).

Usage:
    python3 scripts/apply_p288_rung.py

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
RUNG_VERSION = "1.2.99"


def _version_tuple(v: str) -> tuple[int, ...]:
    """The numeric comparison form (the stamper's own convention,
    scripts/_stamp_schema_rung.py — report 7's C1 acceptance: "check
    the ordered version set numerically ... not lexical max(version)"
    — '1.2.100' > '1.2.99' as (1,2,100) > (1,2,99), the OPPOSITE of
    what a text max() would answer)."""
    return tuple(int(part) for part in v.split("."))

_RUNG_DDL = """
-- P288/A9 (v1.2.99): the recovery-audit vocabulary — the CHECK
-- re-derives with RETENTION_PURGE_RECOVERED (the --verify recovery
-- arm's own action word; the drop covers both historical names).
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (
        'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'VOID',
        'REVERSE', 'FILE', 'SEND', 'RECONCILE', 'LOGIN',
        'LOGOUT', 'EXPORT', 'IMPORT', 'SETTINGS_CHANGE',
        'PASSWORD_RESET', 'EMAIL_VERIFIED', 'ACCOUNT_LOCKED',
        'CONSENT_GRANT', 'CONSENT_WITHDRAW', 'DATA_EXPORT', 'DATA_ERASE',
        'PEPPOL_ACK',
        'ACCOUNT_UNLOCKED', 'PDPA_BREACH_LOGGED', 'PDPA_BREACH_UPDATED',
        'PERIOD_LOCK_OVERRIDE',
        'MFA_ENABLED', 'MFA_DISABLED',
        'MFA_STEP_UP', 'BREACH_ALERT',
        'MFA_PASSKEY_ADDED', 'MFA_PASSKEY_REMOVED',
        'DNC_CHECK_RECORDED',
        'REMINDER_SENT',
        'RECOVERY_CODE_USED',
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',
        'MFA_DEVICE_OPERATOR_UNLOCK',
        'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED',
        'FILING_BREAK_GLASS_CREATED', 'FILING_BREAK_GLASS_USED',
        'FILING_BREAK_GLASS_REVIEWED', 'FILING_BREAK_GLASS_REVOKED',
        'RETENTION_PURGE_APPLIED', 'RETENTION_LEGAL_HOLD_SET',
        'RETENTION_LEGAL_HOLD_RELEASED',
        'RETENTION_PURGE_RECOVERED'
    ));
"""

# the fail-closed postcondition: the live constraint carries the new
# word (the constraint must exist and admit the recovery action)
_VERIFY_WORD = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conname = 'chk_event_log_action' "
    "AND pg_get_constraintdef(oid) LIKE '%RETENTION_PURGE_RECOVERED%'"
)
# the single-constraint postcondition: exactly one chk_event_log_action
_VERIFY_ONE = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conname = 'chk_event_log_action'"
)


def _psql() -> str:
    for candidate in (
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if candidate and Path(candidate).exists():
            return candidate
    print("[apply_p288_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def _pre_flight_gate(
    db: str, psql: str, env: dict[str, str]
) -> str:
    """P289/C1 (L-2) — the version gate BEFORE the DDL: the apply
    family's pre-P289 shape ran the DDL first and only learned at
    the STAMP that the volume was already ahead — an old rung
    re-run against a NEWER volume silently dropped and re-added the
    OLDER word list (narrowing the action vocabulary) and exited 0.
    The gate reads the ledger first and answers:

      "proceed"       — no newer rung (same-version re-runs stay
                        idempotent: the DDL re-derives the identical
                        word set)
      "fresh-boot"    — no ledger at all (42P01 — the stamper's own
                        bootstrap path owns it; the DDL must run)
      "already-ahead" — a NEWER rung is present: the DDL must NOT
                        run (exit 3 upstream, the typed no-op)
      "refused"       — the ledger read itself failed (fail-closed:
                        never permission-to-continue)
    """
    proc = subprocess.run(
        [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
         "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
         "-tA", "-c",
         "SELECT version FROM core.schema_rung_history"],
        env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        stderr = proc.stderr or ""
        if "42P01" in stderr or (
            "does not exist" in stderr and "relation" in stderr
        ):
            return "fresh-boot"
        print(
            f"[apply_p288_rung] {db}: the pre-flight ledger read "
            f"FAILED (fatal): {stderr[:300]}"
        )
        raise SystemExit(1)
    versions = [
        line.strip() for line in proc.stdout.splitlines() if line.strip()
    ]
    if not versions:
        return "proceed"  # an empty ledger: nothing is ahead
    latest = max(versions, key=_version_tuple)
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
            f"[apply_p288_rung] {db}: SKIPPED — the ledger carries a "
            "newer rung (the DDL would narrow this volume's action "
            "vocabulary; the typed already-ahead no-op)"
        )
        return "already-ahead"
    run = subprocess.run(
        args + ["-c", _RUNG_DDL],
        env=env, capture_output=True, text=True,
    )
    if run.returncode != 0:
        print(
            f"[apply_p288_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    if run.stderr.strip():
        print(
            f"[apply_p288_rung] {db}: the rung DDL's own notices: "
            f"{run.stderr.strip()}"
        )
    checks = {}
    for name, sql in (
        ("word", _VERIFY_WORD),
        ("one_constraint", _VERIFY_ONE),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p288_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        checks[name] = proc.stdout.strip()
    if checks["word"] != "1" or checks["one_constraint"] != "1":
        print(
            f"[apply_p288_rung] {db}: verification FAILED {checks!r} "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p288_rung] {db}: the recovery-audit rung in place "
        "(chk_event_log_action admits RETENTION_PURGE_RECOVERED; the "
        "census holds 48 objects / 158 policies)"
    )
    return verdict


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p288_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    verdicts = []
    for db in [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]:
        verdicts.append(apply(db, psql, env))
    if all(v == "already-ahead" for v in verdicts):
        # P289/C1: every volume is already ahead — the typed no-op
        # (exit 3, the stamper's own already-ahead convention); the
        # DDL never fired on any of them
        print(
            "[apply_p288_rung] every volume already carries a newer "
            "rung — the typed already-ahead no-op (exit 3); the DDL "
            "was SKIPPED on all of them"
        )
        raise SystemExit(3)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p288_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # the typed already-ahead outcome (the stamper's exit code 3 —
        # never a combined-stdout phrase match)
        print(
            "[apply_p288_rung] the ledger already carries a newer "
            "rung — the documented already-ahead posture (warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p288_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
