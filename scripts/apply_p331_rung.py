#!/usr/bin/env python3
"""P331/Wave A — apply the v1.2.107 audit auth-shape vocabulary rung to
the LIVE databases (the 2026-12-29 audit report 4's L-06 lifecycle gap,
validated live: ``chk_event_log_action`` has carried RECOVERY_CODE_USED
since the MFA rungs while ``audit.append_event``'s OWN core.app_user
whitelist lagged it — the consume path's emission was refused 42501 and
dropped on the fail-open leg).

The rung: ``audit.append_event`` re-created with RECOVERY_CODE_USED
joined to the auth-shape whitelist. FUNCTION-BODY-ONLY (the census
HOLDS 48/158 — the p240/p241/p249/p274 precedent: a vocabulary
extension is a function-body rung). The body is taken verbatim from the
schema file's LAST definition (the p274 single-source doctrine — never
a drifting second copy; a fresh load already ships it).

Idempotent: CREATE OR REPLACE over the same body is a no-op. The
pre-flight gate rides the shared module; the stamp rides the shared
``_stamp_schema_rung.py`` with the ``--rung-version`` ARGV (the Wave-A
discipline: never the env-only form).

Usage:
    python3 scripts/apply_p331_rung.py
Environment:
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

# The shared ordered-history pre-flight gate (the P295/F2 convention):
# an already-ahead volume is SKIPPED typed, a refused volume is fatal.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import pre_flight_gate  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"
RUNG_VERSION = "1.2.107"  # the one source of truth (the stamp and the gate read the same literal)  # noqa: E501

_MARKER = "CREATE OR REPLACE FUNCTION audit.append_event("

# the postcondition: the LIVE function body carries the word AS A
# WHITELIST MEMBER — the needle includes the closing quote + paren of the
# list tail, so the P331 explanatory comment inside the body (which also
# names the word) can never satisfy it (the P332 review note).
_VERIFY_WORD = (
    "SELECT count(*) FROM pg_proc p JOIN pg_namespace n "
    "ON n.oid = p.pronamespace "
    "WHERE n.nspname = 'audit' AND p.proname = 'append_event' "
    "AND p.prosrc LIKE '%''RECOVERY_CODE_USED'')%'"
)


def extract_append_event(schema: str) -> str:
    """The LAST occurrence — the file's final live form (a fresh load's
    last definition wins; the held-volume apply must match it, never an
    earlier evolution body). The extracted text MUST carry the rung's
    word — an extraction that missed the body refuses before any
    database is touched."""
    # P334/F5: a missing marker must refuse with a typed message, never a
    # raw ValueError traceback (the P332 twin's shape)
    try:
        start = schema.rindex(_MARKER)
        idx = schema.index("END;\n$$", start)
        eol = schema.index("\n", idx + 6)
    except ValueError:
        raise SystemExit(
            "[apply_p331_rung] the schema file's audit.append_event body "
            "could not be located — the function marker or its END; drifted; "
            "re-extract the block (the M02 drift class)"
        ) from None
    body = schema[start : eol + 1]
    if "RECOVERY_CODE_USED" not in body:
        raise SystemExit(
            "[apply_p331_rung] the schema file's last audit.append_event "
            "definition does not carry RECOVERY_CODE_USED — the rung body "
            "drifted; nothing was touched"
        )
    return body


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
        if cand.is_dir() and (cand / "psql").is_file():
            return str(cand / "psql")
    print("[apply_p331_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str], ddl: str) -> str:
    args = [
        psql, "-v", "ON_ERROR_STOP=1", "-h",
        os.environ.get("PGHOST", "127.0.0.1"),
        "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
    ]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, "apply_p331_rung")
    if verdict == "already-ahead":
        print(f"[apply_p331_rung] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        print(
            f"[apply_p331_rung] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[apply_p331_rung] {db}: applying the v1.2.107 rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-c", ddl], env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p331_rung] {db}: the rung DDL FAILED (exit {proc.returncode})"
        )
    check = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-tAc", _VERIFY_WORD], env=env, capture_output=True, text=True,
    )
    if check.returncode != 0 or (check.stdout or "0").strip() != "1":
        raise SystemExit(
            f"[apply_p331_rung] {db}: postcondition FAILED — the live "
            "audit.append_event body does not carry RECOVERY_CODE_USED"
        )
    print(f"[apply_p331_rung] {db}: postcondition verified (the word is live)")
    return "applied"


def main() -> int:
    ddl = extract_append_event(SCHEMA_FILE.read_text(encoding="utf-8"))
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print("[apply_p331_rung] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    outcomes = [apply(db, psql, base_env, ddl) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print("[apply_p331_rung] all databases already ahead — the typed no-op exit (3)")
        return 3
    if any(o == "refused" for o in outcomes):
        print(
            "[apply_p331_rung] REFUSED — a damaged volume was refused by the "
            "pre-flight gate and the DDL was NOT applied; the rung is NOT "
            "stamped (the refused lane never stamps) — exiting non-zero",
            file=sys.stderr,
        )
        raise SystemExit(1)

    stamp_env = base_env.copy()
    stamp_env["RUNG_VERSION"] = RUNG_VERSION
    stamp_env.setdefault("PG_BIN", psql)
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        [sys.executable, str(STAMP), "--applied-by", "apply_p331_rung",
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[apply_p331_rung] the rung stamp FAILED (exit {proc.returncode})"
        )
    print("[apply_p331_rung] v1.2.107 applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
