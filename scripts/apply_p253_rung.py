#!/usr/bin/env python3
"""P253 (v1.2.87): apply the TOTP future-window availability rung to
the LIVE databases (the apply_p249/apply_p251 precedent — an
EXISTING database picks the rung up without a rebuild; a fresh load
carries it from the schema file itself).

The rung: ADD COLUMN ONLY — ``core.totp_device.skipped_window_start``
(the ONE-SHOT availability exception's state; the census HOLDS
48/157 per the P214 app-tier doctrine). Idempotent: a second apply
is a no-op (IF NOT EXISTS).

P286/C3 (reports 3's M01 / 4's F-M06 — the provenance tail): the
inline manual history seed is GONE — the stamp rides the shared
``_stamp_schema_rung.py`` (the ordered-history gate + the typed
outcomes + the honest ``apply_p253_rung`` provenance). The stamp
targets BOTH databases per the apply family's portability contract
(PGDATABASE/PGTESTDATABASE — the DB_NAME override still scopes the
RUNG DDL itself); the stamper's exit 3 (the already-ahead no-op on
a ledger carrying something newer) is honored as a warning, never
fatal.

The environment (the P243 convention): PGHOST/PGUSER/PGPASSWORD and
optionally PG_BIN, plus DB_NAME (defaults to both ledgersg_dev and
test_ledgersg_dev when unset).
"""

from __future__ import annotations

import os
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

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
RUNG_SQL = """
ALTER TABLE core.totp_device
    ADD COLUMN IF NOT EXISTS skipped_window_start TIMESTAMPTZ;
COMMENT ON COLUMN core.totp_device.skipped_window_start IS
    'P253 (v1.2.87): the ONE-SHOT availability exception''s state — '
    'the start of the timestep window a +1 (future-skew) acceptance '
    'jumped over (NULL = no pending exception). Set at the future-jump '
    'acceptance; cleared the moment the skipped window''s code '
    'verifies; self-expiring across the window roll. The pre-P253 pin '
    'refused the never-consumed current window''s code for up to ~30 s '
    '(audit report _4 LSG18-L06a).';
"""

# P286/C3: the inline history seed is GONE — the shared stamper
# (_stamp_schema_rung.py) owns the history write (the P287/B7 sweep
# removed the vestigial SEED_SQL = None placeholder).


def _psql_args() -> list[str]:
    # P263 (the audits' M06(r14) row): the resolution chain is
    # PG_BIN -> the sandbox rootless path -> shutil.which("psql")
    # (the pre-P263 shape joined "psql" onto a non-existent sandbox
    # path on any other host and crashed confusingly)
    import shutil

    candidate = os.environ.get("PG_BIN") or str(
        Path.home() / "pg/root/usr/lib/postgresql/17/bin"
    )
    # P295/L-1b (the family's PG_BIN convention split): PG_BIN may be
    # the BINARY path (the p286+ runbook convention, the shared
    # stamper's own dual-tolerant resolution) or the DIRECTORY (this
    # family's own shape) — both are honoured
    if Path(candidate).is_file():
        psql = str(candidate)
    else:
        psql = str(Path(candidate) / "psql")
    if not Path(psql).is_file():
        found = shutil.which("psql")
        if not found:
            raise SystemExit(
                "[apply_p253_rung] no psql found: set PG_BIN or put "
                "psql on PATH"
            )
        psql = found
    return [psql, "-h", os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-v", "ON_ERROR_STOP=1"]


def _databases() -> list[str]:
    named = os.environ.get("DB_NAME")
    if named:
        return [named]
    return ["ledgersg_dev", "test_ledgersg_dev"]


RUNG_VERSION = "1.2.87"  # P295/F2: the one source of truth


def main() -> int:
    dbs = _databases()
    failures = 0
    for db in gated_databases(
        dbs, _psql_args()[0], dict(os.environ),
        RUNG_VERSION, "apply_p253",
    ):
        cmd = [*_psql_args(), "-d", db, "-c", RUNG_SQL]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"[apply_p253_rung] {db}: rung FAILED: {proc.stderr.strip()[:200]}")
            # P263 (the audits' DB-02(r15) row): STOP on the first
            # failure — a failed step never attempts the stamp
            failures += 1
            break
        # P295/F4 (the register's census: p253 had NO postcondition
        # probe — the DDL's exit code plus the stamper was its whole
        # verification): the column probe, with the P291/D
        # probe-failure honesty split — a FAILED probe answers its
        # own copy over an UNOBSERVED state, never a verification
        # claim; a probe that MEASURED the wrong count answers the
        # verification failure. The DB decides (the catalog, never
        # the DDL's exit code alone).
        probe = subprocess.run(
            [*_psql_args(), "-d", db, "-tAc",
             "SELECT count(*) FROM information_schema.columns "
             "WHERE table_schema = 'core' "
             "AND table_name = 'totp_device' "
             "AND column_name = 'skipped_window_start'"],
            capture_output=True, text=True,
        )
        if probe.returncode != 0:
            print(
                f"[apply_p253_rung] {db}: the postcondition probe "
                f"itself failed (fatal): {probe.stderr[:300]}"
            )
            failures += 1
            break
        if probe.stdout.strip() != "1":
            print(
                f"[apply_p253_rung] {db}: verification FAILED — the "
                f"skipped_window_start column count read "
                f"{probe.stdout.strip()!r} (expected 1) — investigate "
                "before any stamp"
            )
            failures += 1
            break
        print(f"[apply_p253_rung] {db}: rung OK + the column probe green")
    if failures:
        return 1

    # P286/C3: the stamp rides the shared stamper — the ordered-history
    # gate, the typed per-database outcomes, and the honest
    # apply_p253_rung provenance (never the inline manual seed). The
    # stamper targets PGDATABASE/PGTESTDATABASE per the apply family's
    # portability contract.
    env = dict(os.environ)
    stamp = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "_stamp_schema_rung.py"),
         "--applied-by", "apply_p253_rung", "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # the typed already-ahead outcome (the stamper's exit code 3 —
        # a ledger carrying something newer; the objects were verified
        # before the stamp)
        print(
            "[apply_p253_rung] the ledger already carries a newer rung "
            "— the documented already-ahead posture (warning, not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p253_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        return 1
    print("[apply_p253_rung] all databases at v1.2.87")
    return 0


if __name__ == "__main__":
    sys.exit(main())
