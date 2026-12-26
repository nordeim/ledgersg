#!/usr/bin/env python3
"""P310 (v1.2.102): apply the apportionment-provenance rung to the LIVE
databases (the apply_p295 precedent — an EXISTING database picks the
rung up without a rebuild; a fresh load carries it from the schema
file itself).

The rung: ONE CHECK CONSTRAINT move — ``journal.entry.
entry_source_type_check`` gains ``'GST_APPORTIONMENT'`` (the honest
provenance for the filing seam's statutory apportionment adjustment
entry, the 2026-12-26 audit reports 4/5's H-02/H-03 row). The census
HOLDS 48 objects / 158 policies (a CHECK move changes neither the
object nor the policy count — the p294/p295 census-blind precedent).

Idempotent: the constraint already carrying the value answers the
no-op NOTICE; every existing source_type value stays valid (the list
is a superset).

The pre-flight gate rides the shared module; the stamp rides the
shared ``_stamp_schema_rung.py`` (the ordered-history gate + the
typed outcomes + the honest ``apply_p310_rung`` provenance); the
stamper's exit 3 (the already-ahead no-op) is honored as a warning,
never fatal.

Usage:
    python3 scripts/apply_p310_rung.py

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
RUNG_VERSION = "1.2.102"

# the rung DDL — identical to the schema file's own §13 v1.2.102 block
# (the family's twin-source doctrine: the extraction guard below pins
# the copy to the schema's block, never a drifting second source).
_RUNG_DDL = """
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'journal.entry'::regclass
          AND conname = 'entry_source_type_check'
          AND pg_get_constraintdef(oid) LIKE '%GST_APPORTIONMENT%'
    ) THEN
        RAISE NOTICE
            'P310/C1: entry_source_type_check already carries '
            'GST_APPORTIONMENT - the idempotent no-op';
            'P310/C1: entry_source_type_check already carries GST_APPORTIONMENT - the idempotent no-op';
    ELSE
        ALTER TABLE journal.entry DROP CONSTRAINT entry_source_type_check;
        ALTER TABLE journal.entry ADD CONSTRAINT entry_source_type_check
            CHECK (source_type IN (
                'MANUAL', 'SALES_INVOICE', 'PURCHASE_INVOICE',
                'SALES_CREDIT_NOTE', 'PURCHASE_CREDIT_NOTE',
                'SALES_DEBIT_NOTE', 'PURCHASE_DEBIT_NOTE',
                'PAYMENT_RECEIVED', 'PAYMENT_MADE',
                'BANK_FEE', 'FX_REVALUATION',
                'YEAR_END', 'OPENING_BALANCE', 'REVERSAL',
                'GST_APPORTIONMENT'
            ));
    END IF;
END $$;
"""

# the postcondition probes (the p274+ family): the constraint exists
# AND carries the apportionment value.
_VERIFY_CONSTRAINT = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'journal.entry'::regclass "
    "AND conname = 'entry_source_type_check'"
)
_VERIFY_VALUE = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'journal.entry'::regclass "
    "AND conname = 'entry_source_type_check' "
    "AND pg_get_constraintdef(oid) LIKE '%GST_APPORTIONMENT%'"
)


def _guard_rung_copy() -> None:
    """The extraction guard (the p244 family's own doctrine): the
    rung DDL this script carries must be the schema file's own §13
    block — a drifting second source is the M02 drift class."""
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    marker = "RUNG v1.2.102"
    try:
        start = schema.index(marker)
        block_start = schema.index("DO $$", start)
        block_end = schema.index("END $$;", block_start) + len("END $$;")
    except ValueError:
        raise SystemExit(
            "[apply_p310_rung] the schema file's §13 v1.2.102 block "
            "could not be located — the RUNG banner or the DO block "
            "drifted (was reworded or moved); re-extract the block "
            "(the M02 drift class; a statutory script never carries "
            "a second source)"
        ) from None
    schema_block = schema[block_start:block_end]
    # normalize the notice literal (the schema block uses the em-dash,
    # the applier carries the ASCII hyphen — the family's own
    # portability posture for NOTICE copy)
    normalized = _RUNG_DDL.strip().replace(" - ", " — ")
    schema_normalized = schema_block.strip()
    if normalized != schema_normalized:
        raise SystemExit(
            "[apply_p310_rung] the rung DDL drifted from the schema "
            "file's own §13 v1.2.102 block — re-extract the block "
            "(the M02 drift class; a statutory script never carries "
            "a second source)"
        )


def _psql() -> str:
    """The dual-tolerant, is_file-validated resolution (the P296
    doctrine: ONE convention across every seam)."""
    for candidate in (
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
    print("[apply_p310_rung] psql not found (PG_BIN / PATH)")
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
        db, psql, env, RUNG_VERSION, "apply_p310_rung"
    )
    if verdict == "already-ahead":
        print(
            f"[apply_p310_rung] {db}: SKIPPED — the ledger carries a "
            "newer rung (the typed already-ahead no-op; the DDL would "
            "move an object a newer rung already governs)"
        )
        return "skipped"

    print(f"[apply_p310_rung] {db}: applying the v1.2.102 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", _RUNG_DDL],
        env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p310_rung] {db}: the rung DDL FAILED (exit "
            f"{proc.returncode}) — the database is UNCHANGED (the "
            "ON_ERROR_STOP doctrine; inspect the output above)"
        )
    if proc.stdout.strip():
        print(proc.stdout.strip())

    # the postcondition probes
    for label, probe in (
        ("the constraint exists", _VERIFY_CONSTRAINT),
        ("the constraint carries GST_APPORTIONMENT", _VERIFY_VALUE),
    ):
        check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
            args + ["-tAc", probe],
            env=env, capture_output=True, text=True,
        )
        if check.returncode != 0 or (check.stdout or "0").strip() != "1":
            raise SystemExit(
                f"[apply_p310_rung] {db}: postcondition FAILED — {label}"
            )
    print(f"[apply_p310_rung] {db}: postconditions verified (CHECK carries GST_APPORTIONMENT)")
    return "applied"


def main() -> int:
    _guard_rung_copy()
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print(
            "[apply_p310_rung] PGPASSWORD is REQUIRED (the apply "
            "family's own contract — a statutory script never guesses "
            "credentials)"
        )
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print(
            "[apply_p310_rung] all databases already ahead — the typed "
            "no-op exit (3)"
        )
        return 3

    stamp_env = base_env.copy()
    stamp_env.setdefault("PG_BIN", psql)
    # P311/Wave E (the drill's own live find — the populated-upgrade
    # parity drill caught the P310 applier's stamp bug): the stamper
    # reads --rung-version ARGV, never a RUNG_VERSION env var — the
    # env-only form made the stamp ride the schema FILE's header
    # (masking at P310 by coincidence: the header equalled the rung;
    # any later replay stamps the WRONG rung). The p274/p286/p294/
    # p295 family's argv form is restored here.
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        [sys.executable, str(STAMP),
         "--applied-by", "apply_p310_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p310_rung] the rung stamp FAILED (exit "
            f"{proc.returncode}) — the DDL landed but the history row "
            "did not; re-run the stamper with the block above before "
            "any further rung"
        )
    print(
        "[apply_p310_rung] v1.2.102 applied + stamped on both databases"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
