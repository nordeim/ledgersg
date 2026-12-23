#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""P249 — the GST InvoiceNow coverage ledger rung apply script (the
env-parameterized apply_p245 precedent).

Applies the v1.2.85 rung (the gst.invoicenow_coverage_document
table + its trigger + the indexes + the grant + the fresh-boot
seed, idempotently — a plain re-run is a no-op) to both live
databases, then stamps the ledger row with the live schema-file
SHA-256 and the ``apply_p249_rung`` provenance label.

The environment (the P243 convention — never a password literal):
    PG_BIN        the psql binary's directory (default: shutil.which)
    PGHOST        default 127.0.0.1
    PGUSER        default ledgersg (a superuser-capable role)
    PGPASSWORD    (required)
    PGDATABASE    default ledgersg_dev
    PGTESTDATABASE default test_ledgersg_dev

Usage:
    python3 scripts/apply_p249_rung.py            # apply to both
    python3 scripts/apply_p249_rung.py --resolve-only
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
        print("[apply_p249_rung] psql not found (PG_BIN / PATH)")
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
    """The §P249 block, extracted from the schema file (the rung's
    own text — the seed's ON CONFLICT line closes it)."""
    text = SCHEMA.read_text(encoding="utf-8")
    start = text.index("-- §P249. The GST InvoiceNow coverage ledger rung")
    end = text.index("ON CONFLICT (version) DO NOTHING;", start)
    end += len("ON CONFLICT (version) DO NOTHING;")
    return text[start:end]


def _append_event_block() -> str:
    """P258 (report 7's H1): the fresh ``audit.append_event``
    definition — the rung's SECOND block. The pre-P258 rung applied
    only the table machinery: an upgraded database kept the pre-P249
    function, whose emission whitelist LACKED the coverage row
    (``('gst','invoicenow_coverage_document')``) — every explicit
    coverage emission through the routine raised 42501 on an upgraded
    database while the fresh load accepted it (the audit's
    upgraded-vs-fresh routine drift). The fresh definition rides the
    rung; ``CREATE OR REPLACE`` keeps it idempotent."""
    text = SCHEMA.read_text(encoding="utf-8")
    start = text.index("CREATE OR REPLACE FUNCTION audit.append_event(")
    # P260 (the insertion-class follow-on): the function's end is its OWN
    # closing `$$;` — never "the next top-level CREATE". The old fence
    # carried 16,172 chars of foreign DDL (the §20 breach-log/organisation
    # riders — 29 statements) inside the block a re-run shipped.
    nxt = text.index("$$;", start) + len("$$;")
    return text[start:nxt]


def _normalize_sql(sql: str) -> str:
    """The whitespace-normalized comparison form (the audit's
    acceptance row: "compare its normalized definition") — collapse
    the runs so the upgraded routine's ``pg_get_functiondef`` and the
    fresh schema's text compare byte-identically modulo formatting."""
    return " ".join(sql.split())


def _rung_blocks() -> list[str]:
    """The rung's ordered block pair: the table machinery, then the
    append_event replacement (the P258 order — the function's
    whitelist consults the table the block above it created)."""
    return [_rung_sql(), _append_event_block()]


RUNG_VERSION = "1.2.85"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    resolve_only = "--resolve-only" in sys.argv
    conf = _resolve()
    if resolve_only:
        for key, value in conf.items():
            print(f"  {key} = {value if key != 'password' else '***'}")
        raise SystemExit(0)
    if not conf["password"]:
        print("[apply_p249] PGPASSWORD is required (the env-parameterized "
              "convention — never a literal)")
        raise SystemExit(2)

    env = dict(os.environ)
    env["PGPASSWORD"] = conf["password"]

    # P260: the extraction guard — refuse BEFORE any database is touched
    # (both blocks: the rung span + the append_event companion)
    from _extraction_guard import guard_foreign_rungs

    for block in _rung_blocks():
        refusal = guard_foreign_rungs(block, "P249")
        if refusal:
            print(f"[apply_p249_rung] {refusal}")
            raise SystemExit(1)

    for db in gated_databases(
        conf["databases"], conf["psql"], env,
        RUNG_VERSION, "apply_p249",
    ):
        print(f"[apply_p249] applying the v1.2.85 rung to {db} ...")
        for block in _rung_blocks():
            proc = subprocess.run(
                [conf["psql"], "-v", "ON_ERROR_STOP=1", "-h", conf["host"],
                 "-U", conf["user"], "-d", db],
                input=block, text=True, capture_output=True, env=env,
            )
            if proc.returncode != 0:
                print(f"[apply_p249] FAILED on {db}:\n{proc.stderr[:2000]}")
                raise SystemExit(1)
            tail = [ln for ln in proc.stdout.splitlines() if ln.strip()][-1:]
            print(f"[apply_p249] {db}: {tail[0] if tail else 'OK'}")

        # P258 (report 7's C1/H1 acceptance): the routine-parity
        # postcondition — the upgraded append_event's normalized
        # definition must match the fresh schema's BEFORE the stamp
        # runs (a drift refuses; a failed step never stamps).
        # P263 (the audits' DB-02(r11/r15)/C02 family): the
        # exact-identity parity probe — the pre-P263 shape cast a
        # TRUNCATED bigint-first signature to regproc (SQLSTATE 42883:
        # function is not unique on every fresh database) and then
        # SKIPPED the comparison on the probe failure (a
        # warning-shaped gate that never gated). The catalog-join
        # form resolves the routine by name exactly once (pg_proc +
        # pg_namespace), demands EXACTLY ONE match, and REFUSES on a
        # failed/empty/ambiguous read — the stamp is unreachable
        # until the parity is proven.
        parity = subprocess.run(
            [conf["psql"], "-tA", "-h", conf["host"],
             "-U", conf["user"], "-d", db, "-c",
             "SELECT pg_get_functiondef(p.oid) FROM pg_proc p "
             "JOIN pg_namespace n ON n.oid = p.pronamespace "
             "WHERE n.nspname = 'audit' AND p.proname = 'append_event'"],
            capture_output=True, text=True, env=env, check=False,
        )
        if parity.returncode != 0:
            print(
                f"[apply_p249] PARITY PROBE FAILED on {db} "
                f"(exit {parity.returncode}): {parity.stderr[:400]} — "
                "the catalog read itself must succeed before any stamp"
            )
            raise SystemExit(1)
        live_def = parity.stdout.strip()
        if not live_def:
            print(
                f"[apply_p249] PARITY PROBE EMPTY on {db}: no "
                "audit.append_event routine found — refusing to stamp"
            )
            raise SystemExit(1)
        expected = _append_event_block()
        if _normalize_sql(live_def) != _normalize_sql(expected):
            print(
                f"[apply_p249] PARITY DRIFT on {db}: the upgraded "
                "audit.append_event differs from the fresh schema's "
                "definition — the rung refused to stamp; re-run the "
                "full block pair."
            )
            raise SystemExit(1)
        print(f"[apply_p249] {db}: append_event parity OK")

    # the ledger stamp (the live file hash + the apply-path label).
    # P263 (the audits' DB-02 family): stamps THIS rung's version
    # (1.2.85 — never the schema file's tip) and a FAILED STAMP IS
    # FATAL (the pre-P263 shape printed a warning then reported done —
    # an operator could not infer completeness from the success line)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p249_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    # P294/D3 (the P293 register's Info-5 family note): the stamper's
    # rc==3 is the TYPED already-ahead outcome — the p278+ settled
    # convention, never fatal
    if stamp.returncode == 3:
        print(
            "[apply_p249] the ledger already carries a newer rung — "
            "the documented already-ahead posture (warning, not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p249] STAMP FAILED (fatal): {stamp.stderr[:500]} — "
            "the ledger history does not carry this rung; investigate "
            "before trusting the version label"
        )
        raise SystemExit(1)
    print("[apply_p249] done — both databases carry v1.2.85")


if __name__ == "__main__":
    main()
