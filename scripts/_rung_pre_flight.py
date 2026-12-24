#!/usr/bin/env python3
"""P295/Wave F1 — the apply family's shared ordered-history pre-flight
gate (docs/REMEDIATION_PLAN_2026-12-23_P295.md §1 Wave F).

The family census at P295: 19 stamping members, only p288 and p294
carried the settled ordered-history gate (the P288/P289 family shape)
inline; the other 17 learned "already-ahead" only from the stamper's
POST-HOC rc==3 — the P289/L-2 class (re-running an old rung against a
newer volume silently narrows the action vocabulary and exits 0). This
module is the verbatim extraction of the battle-tested apply_p294 gate
(driven live against both databases during P294 and again during
P295), parameterized by rung version and script label:

    from _rung_pre_flight import pre_flight_gate
    verdict = pre_flight_gate(db, psql, env, rung_version, script_label)

P299/Wave D (the changeset self-audit's D3): p288/p294 now DELEGATE to
this module — the inline gates they kept through P295/P298 were retired
by P298/Wave C, making this module the reference implementation for the
whole family. No behavior differs from the p294 inline shape.

The verdicts (the P288/P289 typed family):
  "proceed"       — the volume is at/below this rung: the DDL may run;
  "already-ahead" — the ledger carries a NEWER rung: the typed skip
                    (the DDL must NOT run — it would move an object a
                    newer rung already governs);
  "fresh-boot"    — no core schema at all: the volume is a blank
                    canvas (the caller's own fresh-boot doctrine
                    decides; every in-family applier PROCEEDS — the
                    schema file carries the rung inline for fresh
                    loads);
  "refused"       — the typed fatal (a failed probe, a damaged held
                    volume, a fatal ledger read): the DDL never runs.

The malformed-version rows answer their own typed SystemExit (never
an unhandled traceback on a statutory record).
"""

from __future__ import annotations

import os
import subprocess
import sys


def _version_tuple(v: str) -> tuple[int, ...]:
    """The numeric comparison form (the stamper's own doctrine —
    report 7's C1 acceptance: "check the ordered version set
    numerically ... not lexical max(version)"): '1.2.10' > '1.2.9'
    as (1, 2, 10) > (1, 2, 9)."""
    return tuple(int(part) for part in v.split("."))


def pre_flight_gate(
    db: str,
    psql: str,
    env: dict[str, str],
    rung_version: str,
    script_label: str,
) -> str:
    """The ordered-history gate (the P288/P289 family shape, the p294
    inline gate verbatim): the ledger's versions must parse and none
    may be newer than this rung; the read failure discriminations are
    the settled typed verdicts (fresh-boot vs damaged volume vs failed
    probe)."""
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
                    f"[{script_label}] {db}: the namespace probe "
                    f"FAILED ({(probe.stderr or '')[:300]}) — the "
                    "DDL apply is refused (fail-closed; a failed "
                    "probe is never permission to classify)"
                )
                return "refused"
            print(
                f"[{script_label}] {db}: the core schema is present "
                "but the rung ledger is missing — a DAMAGED held "
                "volume; the stamper's own refusal shape, never a "
                "fresh boot"
            )
            return "refused"
        print(
            f"[{script_label}] {db}: the pre-flight ledger read "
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
            f"[{script_label}] {db}: the rung ledger carries "
            f"MALFORMED version rows — {bad!r} — the typed "
            "refusal (never an unhandled traceback on a statutory "
            "record)"
        ) from None
    if _version_tuple(latest) > _version_tuple(rung_version):
        return "already-ahead"
    return "proceed"


def gated_databases(
    databases: list[str],
    psql: str,
    env: dict[str, str],
    rung_version: str,
    script_label: str,
) -> list[str]:
    """The loop idiom's wrapper (P295/Wave F2 — the 17 siblings'
    adoption shape): returns the databases the DDL may run against.

    Per database: the already-ahead volume is SKIPPED (the typed
    no-op — the DDL would move an object a newer rung already
    governs); the refused volume is FATAL (SystemExit(1) — the
    gate's own verdict copy has already printed). An ALL-ahead run
    answers the typed exit 3 BEFORE any stamp (the family's settled
    convention — the stamper's own already-ahead posture, never a
    stamp that cannot land)."""
    proceed: list[str] = []
    for db in databases:
        verdict = pre_flight_gate(
            db, psql, env, rung_version, script_label
        )
        if verdict == "already-ahead":
            print(
                f"[{script_label}] {db}: SKIPPED — the ledger carries "
                "a newer rung (the typed already-ahead no-op; the DDL "
                "would move an object a newer rung already governs)"
            )
            continue
        if verdict == "refused":
            print(
                f"[{script_label}] {db}: REFUSED (fatal, exit 1) — "
                "the pre-flight gate's verdict above; the DDL never ran"
            )
            raise SystemExit(1)
        proceed.append(db)
    if databases and not proceed:
        print(
            f"[{script_label}] every volume already carries a newer "
            "rung — the typed already-ahead no-op (exit 3); the DDL "
            "was SKIPPED on all of them"
        )
        raise SystemExit(3)
    return proceed


if __name__ == "__main__":
    # the standalone smoke arm (never used by the appliers): print the
    # gate's own verdict for the caller's inspection
    print(
        "this module is a library — import pre_flight_gate from the "
        "apply scripts (see the module docstring)",
        file=sys.stderr,
    )
    raise SystemExit(2)
