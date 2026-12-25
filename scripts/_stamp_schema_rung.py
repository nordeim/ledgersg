#!/usr/bin/env python3
"""The schema-rung ledger's shared stamp writer (the apply-family's
single writer — every future apply_pNNN script imports/executes this).

Stamps ``core.schema_rung_history`` with the CURRENT schema file's
header version + its live SHA-256 + the ``--applied-by`` provenance
label. The stamp is UPSERT-shaped (``ON CONFLICT (version) DO
UPDATE``): the apply path overwrites the fresh-boot sentinel with
the live hash.

The environment (the P243 convention): PGHOST/PGUSER/PGPASSWORD/
PGDATABASE/PGTESTDATABASE (both DBs are stamped).

Usage:
    python3 scripts/_stamp_schema_rung.py --applied-by apply_p244_rung
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"


def _header_version() -> str:
    # P306/A (the P305 changeset self-audit's fresh-eyes F1 — the
    # writer-side completion): the capture sees the FULL dotted-digit
    # run — the SAME widened form the check side carries at P305 —
    # and the read boundary enforces the canonical triplet BEFORE any
    # value flows downstream. The pre-P306 shape captured a PREFIX:
    # a hand-edited 4-part header '1.2.101.1' truncated to the
    # canonical '1.2.101', PASSED _is_canonical_triplet (the
    # truncated prefix IS canonical), and the ledger row was stamped
    # with the phantom value — the writer-side twin of the exact
    # truncation class P305 closed on the check side (the trailing-
    # dot '1.2.101.' shape truncated the same way). The canonical
    # capture is byte-identical — '1.2.101' stamps exactly as before.
    m = re.search(
        r"Version:\s+(\d+(?:\.\d+)*\.?)", SCHEMA.read_text(encoding="utf-8")
    )
    if m is None:
        # P292/C2 (L-A): the bare assert was a developer-shaped
        # traceback on an operator-facing statutory script — the
        # typed refusal family the ledger-row guard answers
        raise SystemExit(
            "[_stamp_schema_rung] the schema file's VERSION header "
            "is unparseable — the typed refusal (never an unhandled "
            "traceback on a statutory record)"
        )
    version = m.group(1)
    if not _is_canonical_triplet(version):
        # P306/A: the NON-canonical capture answers the typed refusal
        # naming the raw value — never a truncated canonical prefix
        # stamped as the phantom current version (the P292/C2 +
        # P293/A2 refusal family this boundary already answers for
        # the unparseable shape; the 4-part / trailing-dot / 2-part /
        # Nd / leading-zero shapes all land HERE now)
        raise SystemExit(
            f"[_stamp_schema_rung] the schema file's VERSION header "
            f"reads {version!r} — not the canonical N.N.N triplet "
            "(three plain dot-separated integers). The writer never "
            "stamps a truncated prefix of a hand-edited header — the "
            "typed refusal"
        )
    return version


def _psql_args() -> list[str]:
    """P295/L-1b — the dual-tolerant resolution (the family's PG_BIN
    convention split, closed at the seam every applier rides): the
    p286/p288+ appliers treat PG_BIN as the BINARY path; the pre-P295
    stamper treated it as a DIRECTORY — one invocation chain, two
    conventions, and the operator following the runbook (the binary
    path) crashed the STAMP step with an untyped FileNotFoundError/
    NotADirectoryError. Both shapes are honoured: a file → use it; a
    directory → PG_BIN/psql; neither set → which psql. No caller's
    existing invocation changes meaning."""
    psql = ""
    candidate = os.environ.get("PG_BIN", "")
    if candidate:
        cand_path = Path(candidate)
        if cand_path.is_file():
            psql = str(cand_path)
        # P296/C: the join is validated a FILE (a directory
        # lacking psql falls through to which psql — never a
        # phantom path that skips both the fallback and the typed
        # refusal)
        elif cand_path.is_dir() and (cand_path / "psql").is_file():
            psql = str(cand_path / "psql")
    if not psql:
        which = subprocess.run(
            ["which", "psql"], capture_output=True, text=True
        ).stdout.strip()
        if which:
            psql = which
    if not psql:
        raise SystemExit(
            "[_stamp_schema_rung] psql not found (PG_BIN / PATH) — "
            "the typed refusal (never an unhandled traceback on a "
            "statutory record)"
        )
    return [
        psql, "-v", "ON_ERROR_STOP=1",
        "-h", os.environ.get("PGHOST", "127.0.0.1"),
        "-U", os.environ.get("PGUSER", "ledgersg"),
    ]


def _version_tuple(v: str) -> tuple[int, ...]:
    """The numeric comparison form (report 7's C1 acceptance: "check
    the ordered version set numerically ... not lexical
    max(version)") — '1.2.10' > '1.2.9' as (1,2,10) > (1,2,9)."""
    return tuple(int(part) for part in v.split("."))


def _is_canonical_triplet(v: str) -> bool:
    """P293/A2 (L-A): the canonical N.N.N triplet — exactly three
    dot-separated parts, each a plain ASCII digit run with no
    leading zero unless the part is exactly '0'. The int-parse
    guard alone passed every loose shape ('1.2', '1.2.99.1' — which
    compares GREATER than the current rung and was stampable —
    '-1.2.99', ' 1. 2. 99', '1_0.2.99', '+1.2.99', unicode digits,
    '1.02.99'): int() accepts signs, underscores, whitespace and
    unicode digits; the ledger's own convention does not."""
    parts = v.split(".")
    if len(parts) != 3:
        return False
    for part in parts:
        if not (part.isascii() and part.isdigit()):
            return False
        if len(part) > 1 and part.startswith("0"):
            return False
    return True


def _argv_value(flag: str) -> str | None:
    """P293/A1 (M-A): the argv read's own guard — a flag with no
    value (the truncated command line) answers the typed refusal
    naming the flag, never the raw IndexError the pre-P293
    ``sys.argv.index(flag) + 1`` read crashed with on a statutory
    record (the P292/C comment "the argv/header read needs no guard
    of its own" was true for malformed VALUES, false for a
    truncated command line)."""
    if flag not in sys.argv:
        return None
    idx = sys.argv.index(flag) + 1
    if idx >= len(sys.argv):
        raise SystemExit(
            f"[_stamp_schema_rung] {flag} requires a value — the "
            "typed refusal (a truncated command line is never a "
            "raw traceback on a statutory record)"
        )
    return sys.argv[idx]


def _ordered_history_gate(db: str, version: str, args: list[str], env: dict) -> str:
    """P258 (report 7's C1): the fail-closed ordered-history gate —
    the stamp's version must be GREATER than every version already in
    the ledger for that DB (an earlier-version stamp is the
    interrupted-run shape the audit's controlled experiment produced:
    a failed or half-applied run must never be stamped current); the
    CURRENT version re-stamp is the documented idempotent re-run.

    P285/F3 (reports 6's H02 / 4's M06): the TYPED per-database
    outcome — a history-read failure is a REFUSAL, never
    permission-to-continue (the pre-P285 shape returned True on ANY
    non-zero returncode, so a real per-DB failure — a permission
    error, a dropped ledger — was masked into "proceed" and the
    callers' combined-stdout phrase-matching read "done"). The
    SQLSTATE 42P01 (undefined table) case stays the ONLY
    pass-through: a DB with no ledger yet is the fresh-boot path.

    P286/C1 (the self-audit of F3): psql at DEFAULT VERBOSITY prints
    NO SQLSTATE — the P285 ``42P01`` match could never fire, so the
    documented fresh-boot path was dead (a genuinely ledger-less DB
    was refused). The gate now runs under ``-v VERBOSITY=verbose``
    (the SQLSTATE rides the message) AND matches the
    relation-missing text as the belt-and-braces. The undefined-
    relation error alone cannot distinguish the GENUINE fresh boot
    (a database with no core schema at all) from a DAMAGED held
    volume (the core schema present, the ledger dropped — the P285
    f3b exhibit): a second probe decides — only a database with NO
    core namespace takes the fresh-boot path.

    Returns one of: "proceed", "refused", "refused-earlier",
    "fresh-boot" (P285/F3: "refused-earlier" is the documented
    already-ahead no-op the callers treat as a warning via the
    stamper's exit code 3 — never a combined-stdout phrase).
    """
    # P292/C1 (L-A): the operator-supplied version answers the typed
    # refusal at the function boundary — the pre-P292 shape crashed a
    # raw ValueError at the EARLIER/equality comparisons (int('v1') on
    # '--rung-version v1.2.100'), the exact untyped-traceback class
    # the P291/A1 ledger-row guard closes; validating once HERE makes
    # every downstream _version_tuple call provably safe for every
    # caller (main's argv read, the apply family's subprocess
    # invocations, direct calls)
    try:
        _version_tuple(version)
    except (ValueError, TypeError):
        raise SystemExit(
            f"[_stamp_schema_rung] {db}: the rung version {version!r} "
            "is MALFORMED (not a dot-separated integer string) — "
            "the typed refusal (never an unhandled traceback on a "
            "statutory record)"
        ) from None
    # P293/A2 (L-A): the canonical-form enforcement — the refusal
    # message states the expected shape and the shape is now
    # ENFORCED (the pre-P293 int-parse guard let the 4-part typo
    # through — and (1,2,99,1) > (1,2,99) made it stampable)
    if not _is_canonical_triplet(version):
        raise SystemExit(
            f"[_stamp_schema_rung] {db}: the rung version {version!r} "
            "is not the canonical N.N.N triplet (three plain "
            "dot-separated integers — no signs, underscores, unicode "
            "digits, or leading zeros) — the typed refusal"
        ) from None
    gate_sql = (
        "SELECT version FROM core.schema_rung_history "
        "ORDER BY applied_at"
    )
    # P286/C1: VERBOSITY=verbose makes psql print the SQLSTATE —
    # at the default verbosity the "42P01" match below could never
    # fire (the documented fresh-boot path was dead)
    proc = subprocess.run(
        args + ["-v", "VERBOSITY=verbose", "-d", db, "-tA", "-c", gate_sql],
        capture_output=True, text=True, env=env, check=False,
    )
    if proc.returncode != 0:
        # P285/F3 + P286/C1: the typed refusal — the ONLY pass-through
        # is the undefined-relation fresh-boot case (a DB with no core
        # schema at all), decided by the NAMESPACE PROBE below; every
        # other read failure (permissions, a DAMAGED ledger — the core
        # schema present but the ledger dropped, connectivity) REFUSES
        # the stamp (fail-closed, never permission-to-continue)
        stderr = proc.stderr or ""
        is_undefined_relation = (
            "42P01" in stderr
            or ("does not exist" in stderr and "relation" in stderr)
        )
        if is_undefined_relation:
            # the discriminator (P286/C1): no core namespace at all =
            # the genuine fresh boot (a just-created database); the
            # core schema present with the ledger missing = a damaged
            # held volume (the P285 f3b exhibit) and REFUSES
            probe = subprocess.run(
                args + ["-v", "VERBOSITY=verbose", "-d", db, "-tA",
                        "-c",
                        "SELECT count(*) FROM pg_namespace "
                        "WHERE nspname = 'core'"],
                capture_output=True, text=True, env=env, check=False,
            )
            core_schema_absent = (
                probe.returncode == 0 and probe.stdout.strip() == "0"
            )
            if core_schema_absent:
                # P286/C1: the fresh-boot path BOOTSTRAPS the ledger —
                # the pre-P286 shape "proceeded" to a stamp INSERT that
                # then failed on the very same missing table (the path
                # was never coherent end-to-end). The bootstrap mirrors
                # the schema file's own ledger DDL (§13, byte-for-byte
                # shape).
                # P287/B6 (the self-audit's I-1): the bootstrap also
                # carries the schema file's own POSTURE — ENABLE RLS +
                # the runtime role's SELECT (the writes stay revoked)
                # — so no privilege-gap window exists between the
                # bootstrap and the full schema load. The grant is
                # role-guarded: a genuinely fresh cluster (the roles
                # not yet created) skips it fail-closed and converges
                # at the full load (the schema's §0 creates the roles).
                bootstrap = subprocess.run(
                    args + ["-d", db],
                    input=(
                        "CREATE SCHEMA IF NOT EXISTS core;\n"
                        "CREATE TABLE IF NOT EXISTS core.schema_rung_history (\n"
                        "    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,\n"
                        "    version     VARCHAR(20)  NOT NULL,\n"
                        "    applied_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),\n"
                        "    checksum    VARCHAR(64)  NOT NULL,\n"
                        "    applied_by  VARCHAR(100) NOT NULL DEFAULT 'fresh-boot',\n"
                        "    CONSTRAINT uq_schema_rung_version UNIQUE (version)\n"
                        ");\n"
                        "ALTER TABLE core.schema_rung_history ENABLE ROW LEVEL SECURITY;\n"
                        "DO $$ BEGIN\n"
                        "  IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'ledgersg_app') THEN\n"
                        "    GRANT SELECT ON core.schema_rung_history TO ledgersg_app;\n"
                        "    REVOKE INSERT, UPDATE, DELETE, TRUNCATE\n"
                        "      ON core.schema_rung_history FROM ledgersg_app;\n"
                        "  END IF;\n"
                        "END $$;\n"
                    ),
                    capture_output=True, text=True, env=env, check=False,
                )
                if bootstrap.returncode != 0:
                    print(
                        f"[_stamp_schema_rung] REFUSED on {db}: the "
                        f"fresh-boot ledger bootstrap failed "
                        f"({(bootstrap.stderr or '')[:300]})"
                    )
                    return "refused"
                print(
                    f"[_stamp_schema_rung] {db}: no core schema yet "
                    "(the undefined-relation + namespace-probe pair) "
                    "— the fresh-boot path: the ledger bootstrapped, "
                    "the stamp proceeds"
                )
                return "fresh-boot"
            if probe.returncode != 0:
                # P291/D2 (G-2): a FAILED probe is a failed probe —
                # never a verified damaged-volume diagnosis (the
                # refusal stands fail-closed; the copy names the
                # probe's own failure — the apply gate's identical
                # split)
                print(
                    f"[_stamp_schema_rung] REFUSED on {db}: the "
                    f"namespace probe FAILED "
                    f"({(probe.stderr or '')[:300]}) — the stamp is "
                    "refused (fail-closed; a failed probe is never "
                    "permission to classify)"
                )
                return "refused"
            print(
                f"[_stamp_schema_rung] REFUSED on {db}: the ledger is "
                "missing but the core schema EXISTS (a damaged held "
                "volume, never a fresh boot) — the stamp is refused "
                "(fail-closed)"
            )
            return "refused"
        print(
            f"[_stamp_schema_rung] REFUSED on {db}: the history read "
            f"failed ({(proc.stderr or proc.stdout)[:300]}) — the "
            "stamp is refused (fail-closed; a failed read is never "
            "permission-to-continue)"
        )
        return "refused"
    existing = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if not existing:
        return "fresh-boot"
    try:
        latest = max(existing, key=_version_tuple)
    except ValueError:
        # P291/A1 (G-1): the mirrored typed guard the rung gate
        # (apply_p288_rung.py) already answers — the SHARED stamper
        # is the single writer every apply script imports and the
        # standalone re-stamp hits this same line, so the pre-P291
        # raw ValueError crashed every one of them on a statutory
        # record. The exit names ONLY the offending rows (a NULL
        # row prints as an empty line and is dropped above — a NULL
        # can never be ahead)
        bad: list[str] = []
        for row_v in existing:
            try:
                _version_tuple(row_v)
            except ValueError:
                bad.append(row_v)
        raise SystemExit(
            f"[_stamp_schema_rung] {db}: the rung ledger carries "
            f"MALFORMED version rows — {bad!r} — the typed refusal "
            "(never an unhandled traceback on a statutory record)"
        ) from None
    if _version_tuple(version) < _version_tuple(latest):
        print(
            f"[_stamp_schema_rung] REFUSED on {db}: version {version} is "
            f"EARLIER than the ledger's latest {latest} — the ordered-"
            "history gate (an interrupted run must never be stamped "
            "current; the audit's C1 acceptance)"
        )
        return "refused-earlier"
    if _version_tuple(version) == _version_tuple(latest):
        print(
            f"[_stamp_schema_rung] {db}: re-stamp of the current version "
            f"{version} (the documented idempotent re-run)"
        )
    return "proceed"


def main() -> None:
    # P285/F4 (report 6's M09): the standalone re-stamp (no --applied-by)
    # PRESERVES the existing row's provenance — the pre-P285 default
    # rewrote the fresh-boot row to "manual" (the runner's rewrite).
    # The apply scripts always pass --applied-by explicitly.
    applied_by = _argv_value("--applied-by")
    applied_by_explicit = applied_by is not None
    if applied_by is None:
        applied_by = "manual"
    # P294/C5 (the P293 audit's F-5): the provenance column joins the
    # argv seam's own refusal family — the value is the one remaining
    # operator-supplied literal f-string-interpolated into the stamp
    # SQL (the P293 canonical-triplet gate closed the version
    # completely). The shape admits every value the family actually
    # writes (the apply scripts' labels, FRESH-BOOT,
    # STANDALONE-UPGRADE, mirror-initdb) and refuses the injection
    # shapes BEFORE any database is touched (the same read order the
    # P293 a-series pinned for the dangling flags).
    if not re.fullmatch(r"[A-Za-z0-9._:-]{1,100}", applied_by):
        raise SystemExit(
            f"[_stamp_schema_rung] --applied-by must match "
            f"[A-Za-z0-9._:-]{{1,100}} (got {applied_by!r}) — the "
            "typed refusal (the provenance literal is never free-form "
            "text on a statutory record)"
        )
    # P263 (the audits' DB-02/C02 family — stamp the RUNG, never the
    # tip): an apply script stamps the version it JUST APPLIED. The
    # pre-P263 shape stamped the schema FILE's current header, so
    # applying P249/v1.2.85 could write v1.2.87 into the history
    # without the P251/P253 objects (an incomplete database labelled
    # current). --rung-version is the apply family's own label;
    # unset (the standalone re-stamp posture) keeps the header read.
    version = _argv_value("--rung-version")
    if version is None:
        version = _header_version()
    # P292/C1 + P293/A1: the argv reads route through _argv_value
    # (a dangling flag answers the typed refusal AT the seam); the
    # VALUE validation lives at _ordered_history_gate's boundary
    # (the malformed AND non-canonical shapes — the typed refusal
    # naming the value); the header read's own unparseable shape
    # answers _header_version's typed SystemExit
    checksum = hashlib.sha256(SCHEMA.read_bytes()).hexdigest()

    args = _psql_args()
    env = dict(os.environ)
    env["PGPASSWORD"] = os.environ.get("PGPASSWORD", "")
    if not env["PGPASSWORD"]:
        print("[_stamp_schema_rung] PGPASSWORD required")
        raise SystemExit(2)

    dbs = [
        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ]
    if applied_by_explicit:
        sql = (
            "INSERT INTO core.schema_rung_history "
            "(version, checksum, applied_by) "
            f"VALUES ('{version}', '{checksum}', '{applied_by}') "
            "ON CONFLICT (version) DO UPDATE "
            "SET checksum = EXCLUDED.checksum, applied_by = EXCLUDED.applied_by, "
            "applied_at = now();"
        )
    else:
        # P285/F4: the standalone re-stamp refreshes the checksum and
        # applied_at only — the row's own applied_by provenance
        # (fresh-boot OR the apply path's own label) stays what it
        # honestly was; a brand-new row lands STANDALONE-UPGRADE
        # (never FRESH-BOOT: a row planted by a standalone re-stamp
        # is not a fresh boot)
        sql = (
            "INSERT INTO core.schema_rung_history "
            "(version, checksum, applied_by) "
            f"VALUES ('{version}', '{checksum}', 'STANDALONE-UPGRADE') "
            "ON CONFLICT (version) DO UPDATE "
            "SET checksum = EXCLUDED.checksum, applied_at = now();"
        )
    # P285/F3: the typed per-database outcomes — the callers check the
    # EXIT CODE (never the combined-stdout phrase matching the
    # pre-P285 callers used): 0 = stamped; 3 = every refusal was the
    # documented already-ahead no-op (an earlier rung re-apply on a
    # ledger already carrying something newer — the objects were
    # verified before the stamp); 1 = a hard failure.
    failures = 0
    already_ahead = 0
    for db in dbs:
        outcome = _ordered_history_gate(db, version, args, env)
        if outcome == "refused":
            failures += 1
            continue
        if outcome == "refused-earlier":
            failures += 1
            already_ahead += 1
            continue
        proc = subprocess.run(
            args + ["-d", db], input=sql, text=True,
            capture_output=True, env=env,
        )
        if proc.returncode != 0:
            print(f"[_stamp_schema_rung] FAILED on {db}: {proc.stderr[:500]}")
            raise SystemExit(1)
        print(f"[_stamp_schema_rung] {db}: stamped v{version} by {applied_by}")
    if failures:
        if already_ahead == failures:
            raise SystemExit(3)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
