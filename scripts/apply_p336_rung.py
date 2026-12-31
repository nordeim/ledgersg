# ruff: noqa: E501
"""P336 — apply the v1.2.109 rung to BOTH live databases (the
apply_p331/apply_p332 family shape):

1. the rung DDL is EXTRACTED from the schema file's own ``-- v1.2.109``
   block at run time (the p244 family's doctrine: a statutory script
   never carries a second source — a drifting copy is the M02 drift
   class; a missing marker refuses typed before any database is
   touched). The block's fresh-boot ledger seed is EXCLUDED from the
   applied text: a held volume records the rung through the stamper
   (``applied_by = apply_p336_rung``), never as a fresh boot. The
   1.2.90/1.2.91 ledger RELABEL (``applied_by = 'fresh-boot'``) is
   excluded the same way (P337, the P336 review's L5): it sits below
   the seed anchor in the schema file, because on a held volume those
   rows genuinely were standalone upgrades — their provenance is never
   rewritten (``test_p336_schema_rung_p336.py`` pins the exclusion).
2. the shared ordered-history pre-flight gate runs per database
   (``_rung_pre_flight.pre_flight_gate`` — the P295/F2 convention): an
   already-ahead volume is SKIPPED typed, a refused (damaged) volume is
   fatal and the DDL is never applied.
3. on success the ledger is stamped through ``scripts/_stamp_schema_rung.py``.

The rung is census-neutral (48/158): a CHECK widening, an ACL move, two
function bodies re-applied code-identical to their base definitions (the
P228 identical-bodies invariant), one new trigger. The two ledger-label
moves — the fresh-boot seed and the 1.2.90/1.2.91 relabel — stay the
whole-file load's own tail, never the applier's.

Environment: PG_BIN (the psql binary or its directory) or PATH;
PGPASSWORD — REQUIRED; PGHOST (127.0.0.1), PGUSER (ledgersg),
PGDATABASE (ledgersg_dev), PGTESTDATABASE (test_ledgersg_dev).

Exit codes: 0 applied; 3 every database already ahead (the typed no-op);
1 a volume was refused; 2 configuration.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import pre_flight_gate  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"
RUNG_VERSION = "1.2.109"  # the one source of truth (the stamp and the gate read the same literal)  # noqa: E501
_LABEL = "apply_p336_rung"

_MARKER = "-- v1.2.109 (2026-12-31)"
_SEED_COMMENT = "-- the v1.2.109 fresh-boot seed"
_BANNER = "-- ║  END OF SCHEMA SCRIPT"


def extract_rung(schema: str) -> str:
    """The ``-- v1.2.109`` block, from its marker up to (excluding) the
    block's own fresh-boot ledger seed. A missing marker or seed refuses
    typed — the extraction never guesses."""
    try:
        # the LAST occurrence: the schema's own VERSION CHANGELOG carries the
        # same header phrase for every rung (the house convention)
        start = schema.rindex(_MARKER)
        end = schema.index(_SEED_COMMENT, start)
    except ValueError:
        raise SystemExit(
            f"[{_LABEL}] the schema file's v{RUNG_VERSION} block could not be "
            "located — the marker or the fresh-boot seed line drifted; "
            "re-extract the block (the M02 drift class); nothing was touched"
        ) from None
    block = schema[start:end]
    # the extraction guards: the block must carry every rung member
    for needle in (
        "email_outbox_kind_check",
        "REVOKE INSERT ON TABLES FROM ledgersg_app",
        "CREATE OR REPLACE FUNCTION gst.prevent_filed_return_mutation()",
        "CREATE OR REPLACE FUNCTION core.claim_webauthn_credential(",
        "CREATE TRIGGER trg_return_snapshot_immutable",
    ):
        if needle not in block:
            raise SystemExit(
                f"[{_LABEL}] the extracted v{RUNG_VERSION} block does not "
                f"carry '{needle}' — the rung drifted; nothing was touched"
            )
    if _BANNER in block:
        raise SystemExit(
            f"[{_LABEL}] the extracted block ran past the END banner — "
            "the seed anchor drifted; nothing was touched"
        )
    return block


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
    print(f"[{_LABEL}] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str], ddl: str) -> str:
    args = [
        psql, "-v", "ON_ERROR_STOP=1", "-h",
        os.environ.get("PGHOST", "127.0.0.1"),
        "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db,
    ]
    verdict = pre_flight_gate(db, psql, env, RUNG_VERSION, _LABEL)
    if verdict == "already-ahead":
        print(f"[{_LABEL}] {db}: SKIPPED — the ledger carries a newer rung")
        return "skipped"
    if verdict == "refused":
        print(
            f"[{_LABEL}] {db}: REFUSED — the pre-flight gate answered "
            "'refused' (a damaged volume: the core schema present but the "
            "rung ledger missing, a failed probe, a failed ledger read); "
            "the DDL is NOT applied (fail-closed)",
            file=sys.stderr,
        )
        return "refused"

    print(f"[{_LABEL}] {db}: applying the v{RUNG_VERSION} rung …")
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        args + ["-f", "-"], input=ddl, env=env, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(
            f"[{_LABEL}] {db}: the rung DDL FAILED (exit {proc.returncode}) "
            f"— {proc.stderr.strip()[-400:]}",
            file=sys.stderr,
        )
        raise SystemExit(1)
    print(f"[{_LABEL}] {db}: applied")
    return "applied"


def main() -> int:
    ddl = extract_rung(SCHEMA_FILE.read_text(encoding="utf-8"))
    psql = _psql()

    password = os.environ.get("PGPASSWORD", "")
    if not password:
        print(f"[{_LABEL}] PGPASSWORD is REQUIRED")
        return 2

    base_env = os.environ.copy()
    base_env["PGPASSWORD"] = password
    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]

    outcomes = [apply(db, psql, base_env, ddl) for db in dbs]
    if all(o == "skipped" for o in outcomes):
        print(f"[{_LABEL}] all databases already ahead — the typed no-op exit (3)")
        return 3
    if any(o == "refused" for o in outcomes):
        print(
            f"[{_LABEL}] REFUSED — a damaged volume was refused by the "
            "pre-flight gate and the DDL was NOT applied; the rung is NOT "
            "stamped (the refused lane never stamps) — exiting non-zero "
            "(the p294 gated_databases family precedent)",
            file=sys.stderr,
        )
        raise SystemExit(1)

    stamp_env = base_env.copy()
    stamp_env["RUNG_VERSION"] = RUNG_VERSION
    stamp_env.setdefault("PG_BIN", psql)
    proc = subprocess.run(  # noqa: S603 — the fixed-argv family contract
        [sys.executable, str(STAMP), "--applied-by", _LABEL,
         "--rung-version", RUNG_VERSION],
        env=stamp_env, capture_output=True, text=True,
    )
    if proc.stdout.strip():
        print(proc.stdout.strip())
    if proc.returncode not in (0, 3):
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(
            f"[{_LABEL}] the rung stamp FAILED (exit {proc.returncode})"
        )
    print(f"[{_LABEL}] v{RUNG_VERSION} applied + stamped on both databases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
