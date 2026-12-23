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
    print("[apply_p288_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def _pre_flight_gate(
    db: str, psql: str, env: dict[str, str]
) -> str:
    """P289/C1 (L-2) + P290/D3 (F-5) — the version gate BEFORE the
    DDL: the apply family's pre-P289 shape ran the DDL first and
    only learned at the STAMP that the volume was already ahead —
    an old rung re-run against a NEWER volume silently dropped and
    re-added the OLDER word list (narrowing the action vocabulary)
    and exited 0. The gate reads the ledger first and answers:

      "proceed"       — no newer rung (same-version re-runs stay
                        idempotent: the DDL re-derives the identical
                        word set)
      "fresh-boot"    — no core schema at all (the undefined-relation
                        case, discriminated by the NAMESPACE PROBE —
                        the stamper's own P286/C1 convention; the DDL
                        must run)
      "already-ahead" — a NEWER rung is present: the DDL must NOT
                        run (exit 3 upstream, the typed no-op)
      "refused"       — the ledger read itself failed, OR the core
                        schema is present with the ledger dropped
                        (a DAMAGED held volume — the P285 f3b
                        exhibit; the stamper refuses the same shape)
                        — every returned refusal is fail-closed:
                        apply() owns the typed exit. A MALFORMED
                        version row raises the typed exit itself
                        (naming the row — the offending value IS
                        the payload; never a raw ValueError
                        traceback)
    """
    # P290/D3: VERBOSITY=verbose makes psql print the SQLSTATE — at
    # the default verbosity the literal "42P01" match could never
    # fire (the exact trap the stamper's own P286/C1 comment
    # documents; the belt-and-braces text match stays)
    proc = subprocess.run(
        [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
         "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
         "-v", "VERBOSITY=verbose", "-tA", "-c",
         "SELECT version FROM core.schema_rung_history"],
        env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        stderr = proc.stderr or ""
        is_undefined_relation = (
            "42P01" in stderr
            or ("does not exist" in stderr and "relation" in stderr)
        )
        if is_undefined_relation:
            # P290/D3 (F-5b): the stamper's own discriminator — no
            # core namespace at all is the GENUINE fresh boot (a
            # just-created database); the core schema present with
            # the ledger missing is a DAMAGED held volume (the P285
            # f3b exhibit) and REFUSES (never fresh-boot — running
            # the DDL on a damaged volume misclassifies it and the
            # stamp's own refusal follows anyway; the typed verdict
            # is the honest answer)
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
                # P291/D1 (G-2): a FAILED probe is a failed probe —
                # never a verified damaged-volume diagnosis. The
                # refusal stands (fail-closed) but the copy names
                # the probe's own failure (a transient connection
                # drop between the two subprocess calls is not
                # evidence the core schema exists).
                # P292/E1 (Info-1): the copy names what THIS gate
                # refuses — the DDL apply (the stamper's own twin
                # keeps "the stamp"; the verbatim copy was only true
                # for one of the two gates)
                print(
                    f"[apply_p288_rung] {db}: the namespace probe "
                    f"FAILED ({(probe.stderr or '')[:300]}) — the "
                    "DDL apply is refused (fail-closed; a failed "
                    "probe is never permission to classify)"
                )
                return "refused"
            print(
                f"[apply_p288_rung] {db}: the core schema is present "
                "but the rung ledger is missing — a DAMAGED held "
                "volume (the P285 f3b exhibit); the stamper's own "
                "refusal shape, never a fresh boot"
            )
            return "refused"
        print(
            f"[apply_p288_rung] {db}: the pre-flight ledger read "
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
        # P290/D3 (F-5d) + P291/A2 (G-7): a malformed version row
        # answers the TYPED exit naming ONLY the offending rows —
        # never a raw ValueError traceback, never the whole-ledger
        # dump (a NULL row prints as an empty line and is dropped
        # above — a NULL can never be ahead)
        bad: list[str] = []
        for row_v in versions:
            try:
                _version_tuple(row_v)
            except ValueError:
                bad.append(row_v)
        raise SystemExit(
            f"[apply_p288_rung] {db}: the rung ledger carries "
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
            f"[apply_p288_rung] {db}: SKIPPED — the ledger carries a "
            "newer rung (the DDL would narrow this volume's action "
            "vocabulary; the typed already-ahead no-op)"
        )
        return "already-ahead"
    if verdict == "refused":
        # P290/D3 (F-5c): apply() owns the typed exit for every
        # gate refusal (a damaged held volume, a failed ledger
        # read, a malformed version row) — the gate RETURNS the
        # verdict, never an in-gate SystemExit split across paths
        print(
            f"[apply_p288_rung] {db}: REFUSED (fatal, exit 1) — the "
            "pre-flight gate's verdict above; the DDL never ran"
        )
        raise SystemExit(1)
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
