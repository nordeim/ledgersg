#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL block mirrors the schema file's own P282 base block byte-for-byte
"""P282 — the v1.2.96 rung's apply script (the statutory retention
floor, report 2's LSG26-M05 — the ledger families' own retention
policy).

The P282 wave added the rung's forms to
`apps/backend/database_schema.sql` itself (the base table's two
columns + the `gst.return_retention_stamp` derivation trigger + the
`gst.prevent_filed_return_mutation` guard's two P282 arms + the
fresh-boot seed); this script applies the same rung to HELD volumes
(the apply family's own portability contract — an upgraded database
must never reach the 1.2.96 label without the object):

  §P282a — the retention floor: `gst."return"` gains
  `retention_until DATE` (DERIVED by the trigger —
  `period_end + 5 years`, the IRAS five-year record-keeping
  doctrine, never a writable value) + `legal_hold BOOLEAN NOT NULL
  DEFAULT FALSE` (the owner's hold). The deletion policy lives in
  the statutory guard (its own doctrine home): the AUTHORISED-PURGE
  arm (past the floor, not held, the purge command's session setting
  `app.retention_purge = 'authorised'` — the audit row rides the
  command) + the retention-METADATA arm (the hold's own toggle +
  this rung's back-fill). The stamp back-fills for pre-rung rows
  (the no-op UPDATE re-drive, riding the metadata arm).

CENSUS-NEUTRAL: two columns + a trigger body move no table, no
policy — the census HOLDS 48/157.

Usage:
    python3 scripts/apply_p282_rung.py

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

# P295/Wave F2 (the register's standing row — the P289/L-2 class
# closed family-wide): the shared ordered-history pre-flight gate.
# The loop idiom rides gated_databases; an already-ahead volume is
# SKIPPED typed (the DDL never moves an object a newer rung governs),
# a refused volume is fatal, an all-ahead run answers exit 3 before
# any stamp.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import gated_databases  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"

# the guard's full body (the P282 arms included) is taken verbatim
# from the schema file at apply time — single source of truth, no
# drift between the fresh-load and held-volume paths
_GUARD_BLOCK = None  # extracted from the schema file in main()


def _extract_guard(src: str, marker: str) -> str:
    # the LAST occurrence — the schema file carries each guard's
    # evolution (the base body + the rung re-apply bodies); a fresh
    # load's final live form is the file's LAST body, so the held-
    # volume apply must match it (the first/base body alone would
    # regress the later evolutions)
    start = src.rindex(marker)
    # every PL/pgSQL trigger body ends `END;\n$$ ...` — the LANGUAGE
    # clause rides the same line (or the next); take the whole line
    idx = src.index("END;\n$$", start)
    eol = src.index("\n", idx + 6)
    return src[start : eol + 1]


def _extract_actions(src: str) -> str:
    """The audit action vocabulary's base CHECK list — the IN(...)
    contents, verbatim (the P282 words included by the base edit)."""
    marker = "CONSTRAINT chk_event_log_action CHECK (action IN ("
    start = src.index(marker) + len(marker)
    end = src.index("))", start)
    body = src[start:end]
    # strip the comments — the ALTER's list carries the words only
    words = [
        line.strip()
        for line in body.splitlines()
        if line.strip().startswith("'")
    ]
    return "\n        ".join(words)


# the three guards the P282 arms touch (verbatim from the schema
# file — single source of truth, no drift between the fresh-load
# and held-volume paths):
#   - the statutory guard (the purge arm + the metadata arm)
#   - the allocation append-only guard (the purge carve-out)
#   - the coverage manual-evidence guard (the purge carve-out)
_GUARDS = {
    "filed": "CREATE OR REPLACE FUNCTION "
             "gst.prevent_filed_return_mutation()",
    "allocation": "CREATE OR REPLACE FUNCTION "
                  "gst.enforce_allocation_append_only()",
    "coverage": "CREATE OR REPLACE FUNCTION "
                "gst.coverage_guard_manual_evidence()",
}


_RUNG_DDL_TEMPLATE = """
-- the retention floor's own columns
ALTER TABLE gst."return"
    ADD COLUMN IF NOT EXISTS retention_until DATE,
    ADD COLUMN IF NOT EXISTS legal_hold BOOLEAN NOT NULL DEFAULT FALSE;

-- the retention STAMP trigger (the derivation home)
CREATE OR REPLACE FUNCTION gst.return_retention_stamp()
RETURNS trigger AS $$
BEGIN
    NEW.retention_until := NEW.period_end + INTERVAL '5 years';
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_return_retention_floor ON gst."return";
DROP TRIGGER IF EXISTS trg_return_retention_stamp ON gst."return";
CREATE TRIGGER trg_return_retention_stamp
    BEFORE INSERT OR UPDATE ON gst."return"
    FOR EACH ROW EXECUTE FUNCTION gst.return_retention_stamp();

-- the audit action vocabulary's P282 words (the base CHECK's own
-- list, verbatim from the schema file)
ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS chk_event_log_action;
ALTER TABLE audit.event_log
    ADD CONSTRAINT chk_event_log_action CHECK (action IN (%(actions)s));

-- the statutory guard's P282 arms (verbatim from the schema file)
%(filed)s

-- the allocation append-only guard's P282 purge carve-out
%(allocation)s

-- the coverage manual-evidence guard's P282 purge carve-out
%(coverage)s

DROP TRIGGER IF EXISTS trg_gst_return_statutory_immutable ON gst.return;
CREATE TRIGGER trg_gst_return_statutory_immutable
    BEFORE UPDATE OR DELETE ON gst.return
    FOR EACH ROW EXECUTE FUNCTION gst.prevent_filed_return_mutation();

-- the back-fill: every pre-rung row's stamp derives at once (the
-- no-op UPDATE re-drives the stamp trigger; it rides the guard's
-- P282 metadata arm on the FILED/AMENDED rows — the EXPIRED
-- tombstone keeps its NULL: it is never deletable, the floor does
-- not apply to it)
UPDATE gst."return"
SET period_end = period_end
WHERE retention_until IS NULL AND status <> 'EXPIRED';
"""

_VERIFY = (
    "SELECT count(*) FROM information_schema.columns "
    "WHERE table_schema = 'gst' AND table_name = 'return' "
    "AND column_name IN ('retention_until', 'legal_hold')"
)
_VERIFY_TRG = (
    "SELECT count(*) FROM pg_trigger WHERE tgname = "
    "'trg_return_retention_stamp' AND NOT tgisinternal"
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
    print("[apply_p282_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str], ddl: str) -> None:
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    run = subprocess.run(
        args + ["-c", ddl],
        env=env, capture_output=True, text=True,
    )
    if run.returncode != 0:
        print(
            f"[apply_p282_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    verify = subprocess.run(
        args + ["-tAc", _VERIFY],
        env=env, capture_output=True, text=True,
    )
    verify_trg = subprocess.run(
        args + ["-tAc", _VERIFY_TRG],
        env=env, capture_output=True, text=True,
    )
    if verify.returncode != 0 or verify_trg.returncode != 0:
        # P295/F3 (the P291/D convention — the probe-failure
        # honesty split): a FAILED probe (rc != 0) answers its own
        # copy over an UNOBSERVED state — never the
        # verification-failure claim (which asserts a measurement)
        print(
            f"[apply_p282_rung] {db}: a postcondition probe itself "
            f"failed (fatal): "
            f"columns-probe: {verify.stderr[:200] or verify.stdout.strip()[:100]}, "
            f"trigger-probe: {verify_trg.stderr[:200] or verify_trg.stdout.strip()[:100]}"
        )
        raise SystemExit(1)
    if verify.stdout.strip() != "2" or verify_trg.stdout.strip() != "1":
        print(
            f"[apply_p282_rung] {db}: verification FAILED "
            f"(columns={verify.stdout.strip()}, "
            f"trigger={verify_trg.stdout.strip()}) — investigate "
            "before any stamp"
        )
        raise SystemExit(1)
    print(
        f"[apply_p282_rung] {db}: the retention floor in place "
        "(two columns + the stamp trigger + the guard's P282 arms)"
    )


RUNG_VERSION = "1.2.96"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p282_rung] PGPASSWORD required")
        raise SystemExit(2)
    schema = (
        REPO / "apps" / "backend" / "database_schema.sql"
    ).read_text()
    ddl = _RUNG_DDL_TEMPLATE % {
        **{
            name: _extract_guard(schema, marker)
            for name, marker in _GUARDS.items()
        },
        "actions": _extract_actions(schema),
    }
    psql = _psql()
    for db in gated_databases(
        [        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ],
        psql, env, RUNG_VERSION, "apply_p282",
    ):
        apply(db, psql, env, ddl)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p282_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # P285/F3: the typed already-ahead outcome (the stamper's
        # exit code 3 — never a combined-stdout phrase match)
        print(
                "[apply_p282_rung] the ledger already carries a newer "
                "rung — the documented already-ahead posture (warning, "
                "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p282_rung] STAMP FAILED (fatal): {stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p282_rung] done — both databases carry the v1.2.96 "
        "retention-floor rung"
    )


if __name__ == "__main__":
    main()
