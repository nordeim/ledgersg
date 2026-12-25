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

P306/Wave B — the FROM-AWARE ERA GATE for the 13 pre-P244 scripts
(``apply_p227_bodies.py`` + ``apply_p228``–``apply_p243``, rungs
v1.2.70–v1.2.82), the CON-M2 FROM-version residual's closure
(docs/REMEDIATION_PLAN_2026-12-26_P306.md §1 Wave B):

    from _rung_pre_flight import era_gated_databases
    dbs = era_gated_databases(dbs, psql, env, host, user,
                              RUNG_VERSION, label, FROM_PAIRS)

The ADOPTION TRAP this honors (the P305 plan's §0, re-validated at
P306): this module's shared gate VERBATIM would REFUSE genuine
pre-v1.2.83 baselines — it classifies "the core schema present + the
rung ledger absent" as a DAMAGED held volume. That state is instead a
PRE-LEDGER volume (a legitimate era baseline, never damage) whose era
membership the CENSUS FROM-pair decides — pre-checked BEFORE the DDL
(a wrong-baseline volume now aborts before mutation, the register's
own demand). The two verdict vocabularies coexist BY DESIGN: the same
physical state is "refused (damaged)" under the shared gate (the
post-P244 family — a volume at/above .83 with a DROPPED ledger is
damage) and "the pre-ledger branch" under the era gate (the era
family — the ledger did not exist yet below .83). Two vocabulary
divergences, documented: an EMPTY ledger reads "proceed" under the
shared gate (nothing is ahead) but "already-ahead" under the era
gate (the ledger's presence itself proves >= .83 — the fail-safe
direction); and ``apply_p244`` itself (the ledger's own rung) rides
the SHARED gate, so a genuine held v1.2.82 volume still cannot
reach .83 through the apply family (the fresh-file re-load is the
only path — the trap's one-rung-later instance, registered).

The era verdicts (``era_pre_flight_gate``):
  "already-ahead" — the LEDGER-AHEAD branch (the ledger is present:
                    the volume is at/above v1.2.83 > any era rung)
                    or the CENSUS-AHEAD branch (the census reads
                    strictly above the rung's own era on BOTH dims);
  "fresh-boot"    — no core schema (identical semantics to the
                    shared gate);
  "proceed"       — a pre-ledger volume whose census reads one of
                    the script's FROM_PAIRS (the genuine awaiting
                    baseline or the idempotent re-run shape);
  "refused"       — the typed CENSUS DRIFT exit BEFORE the DDL (a
                    volume neither of this era nor era-ahead —
                    including MIXED pairings, which a tuple
                    comparison would misclassify as ahead), a
                    malformed census read, or any failed probe
                    (fail-closed).

The era gate takes the host/user EXPLICITLY (never the shared gate's
os.environ seams): the era scripts' auth is heterogeneous (the
postgres-user era vs the ledgersg-user era; five scripts override
PGPASSWORD with their own literal) — the gate probes the SAME
PostgreSQL the script's DDL leg applies to.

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
import re as _re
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


# P306/Wave B — the ledger's own FROM: the P244 rung (v1.2.83) created
# core.schema_rung_history (the schema file's own P244 block — the
# census moves 45/150 → 46/151 there). Any volume bearing the ledger is
# at/above v1.2.83 and any era rung (≤ v1.2.82) is already-ahead
# against it — the ledger-present branch never needs the version
# arithmetic.
LEDGER_FROM_VERSION = "1.2.83"

# The canonical census probe (the era family's own form — apply_p243's
# _CENSUS_SQL verbatim: the 7-schema filtered tables count over the
# P213 exclusions || '/' || the unfiltered pg_policies count).
_ERA_CENSUS_SQL = (
    "SELECT (SELECT count(*) FROM information_schema.tables "
    "WHERE table_schema IN ('core','coa','gst','journal','invoicing',"
    "'banking','audit') AND table_name NOT LIKE 'auth_%' "
    "AND table_name NOT LIKE 'django_%' "
    "AND table_name NOT LIKE 'token_blacklist_%') "
    "|| '/' || (SELECT count(*) FROM pg_policies)"
)


def era_pre_flight_gate(
    db: str,
    psql: str,
    env: dict[str, str],
    host: str,
    user: str,
    rung_version: str,
    script_label: str,
    from_pairs: tuple[tuple[int, int], ...],
) -> str:
    """The FROM-aware era gate (P306/Wave B — the CON-M2 residual's
    closure; the adoption trap honored: a genuine pre-ledger baseline
    is NEVER refused as damaged).

    The host/user ride the parameters EXPLICITLY (never os.environ —
    the era scripts' auth is heterogeneous); the env carries the
    script's own PGPASSWORD. The verdict vocabulary: the module
    docstring's P306/Wave B section.
    """
    if not from_pairs:
        # the fresh-eyes changeset audit's F5: an empty FROM_PAIRS is
        # a caller defect — the typed refusal, never the unhandled
        # ValueError max() would raise inside a fail-closed statutory
        # gate (the module's own never-an-unhandled-traceback doctrine)
        print(
            f"[{script_label}] {db}: FROM_PAIRS is EMPTY — the era gate "
            "requires at least the rung's own census pair — the typed "
            "refusal"
        )
        return "refused"
    ledger = subprocess.run(
        [psql, "-h", host, "-U", user, "-d", db, "-tAc",
         "SELECT version FROM core.schema_rung_history "
         "ORDER BY applied_at DESC"],
        env=env, capture_output=True, text=True,
    )
    if ledger.returncode == 0:
        # the LEDGER-AHEAD branch: the ledger exists → the volume is
        # at/above LEDGER_FROM_VERSION (v1.2.83) > any era rung — the
        # DDL must not run. The empty-ledger shape lands here too (the
        # ledger's PRESENCE proves ≥ .83 — the fail-safe direction; the
        # documented divergence from the shared gate's "proceed").
        print(
            f"[{script_label}] {db}: the rung ledger is present — the "
            f"volume is at/above v{LEDGER_FROM_VERSION} and this era "
            f"rung (v{rung_version}) is already-ahead — the "
            "LEDGER-AHEAD skip (the DDL must not run)"
        )
        return "already-ahead"
    stderr = ledger.stderr or ""
    is_undefined_relation = (
        "42P01" in stderr
        or ("does not exist" in stderr and "relation" in stderr)
    )
    if not is_undefined_relation:
        print(
            f"[{script_label}] {db}: the pre-flight ledger read FAILED "
            f"(fatal): {stderr[:300]} — the era gate is refused "
            "(fail-closed; a failed read is never permission to "
            "classify)"
        )
        return "refused"
    # no ledger → the namespace discriminator. THE TRAP HONORED: a
    # core-present + ledger-absent volume is a PRE-LEDGER volume (the
    # genuine era-baseline state this gate exists to serve) — NEVER
    # the shared gate's damaged-volume refusal.
    probe = subprocess.run(
        [psql, "-h", host, "-U", user, "-d", db,
         "-v", "VERBOSITY=verbose", "-tA", "-c",
         "SELECT count(*) FROM pg_namespace WHERE nspname = 'core'"],
        env=env, capture_output=True, text=True,
    )
    if probe.returncode != 0:
        print(
            f"[{script_label}] {db}: the namespace probe FAILED "
            f"({(probe.stderr or '')[:300]}) — the era gate is refused "
            "(fail-closed; a failed probe is never permission to "
            "classify)"
        )
        return "refused"
    if probe.stdout.strip() == "0":
        return "fresh-boot"
    # the PRE-LEDGER branch: the census FROM-pair decides BEFORE the
    # DDL (the register's own demand — a wrong-baseline volume aborts
    # before mutation).
    census_proc = subprocess.run(
        [psql, "-h", host, "-U", user, "-d", db, "-tA", "-c",
         _ERA_CENSUS_SQL],
        env=env, capture_output=True, text=True,
    )
    if census_proc.returncode != 0:
        print(
            f"[{script_label}] {db}: the census read FAILED "
            f"({(census_proc.stderr or '')[:300]}) — the era gate is "
            "refused (fail-closed)"
        )
        return "refused"
    census_raw = census_proc.stdout.strip()
    m = _re.fullmatch(r"(\d+)/(\d+)", census_raw)
    if m is None:
        print(
            f"[{script_label}] {db}: the census answered a MALFORMED "
            f"shape {census_raw!r} — the typed refusal (never an "
            "unhandled parse on a statutory record)"
        )
        return "refused"
    census = (int(m.group(1)), int(m.group(2)))
    if census in from_pairs:
        print(
            f"[{script_label}] {db}: the pre-ledger volume reads "
            f"{census[0]}/{census[1]} — one of this rung's FROM-pairs "
            f"{from_pairs} (the genuine awaiting baseline or the "
            "idempotent re-run) — PROCEED (the DDL may run)"
        )
        return "proceed"
    own_post = max(from_pairs)
    if census[0] > own_post[0] and census[1] > own_post[1]:
        print(
            f"[{script_label}] {db}: the pre-ledger volume reads "
            f"{census[0]}/{census[1]} — strictly above this rung's era "
            f"({own_post[0]}/{own_post[1]} on both dims) — the "
            "CENSUS-AHEAD skip (the volume is newer than this rung)"
        )
        return "already-ahead"
    print(
        f"[{script_label}] {db}: the pre-ledger volume reads "
        f"{census[0]}/{census[1]} — CENSUS DRIFT (neither this rung's "
        f"FROM-pairs {from_pairs} nor an era-ahead shape) — the typed "
        "refusal BEFORE the DDL"
    )
    return "refused"


def era_gated_databases(
    databases: list[str],
    psql: str,
    env: dict[str, str],
    host: str,
    user: str,
    rung_version: str,
    script_label: str,
    from_pairs: tuple[tuple[int, int], ...],
) -> list[str]:
    """The era loop idiom's wrapper (P306/Wave B): returns the
    databases the era DDL may run against.

    Per database: the already-ahead volume is SKIPPED (the typed
    no-op — the LEDGER-AHEAD or CENSUS-AHEAD branch's own line above
    carries the detail); the refused volume is FATAL (SystemExit(1) —
    the gate's verdict copy has already printed; the DDL never ran).
    An ALL-ahead run answers the typed exit 3 BEFORE any DDL (the
    family's settled convention — the stamper's own already-ahead
    posture). The fresh-boot and proceed verdicts both hand the
    database to the caller's own doctrine (the family convention)."""
    proceed: list[str] = []
    for db in databases:
        verdict = era_pre_flight_gate(
            db, psql, env, host, user, rung_version, script_label,
            from_pairs,
        )
        if verdict == "already-ahead":
            continue
        if verdict == "refused":
            print(
                f"[{script_label}] {db}: REFUSED (fatal, exit 1) — "
                "the era gate's verdict above; the DDL never ran"
            )
            raise SystemExit(1)
        proceed.append(db)
    if databases and not proceed:
        print(
            f"[{script_label}] every volume is already ahead of this "
            f"era rung (v{rung_version}) — the typed no-op (exit 3); "
            "the DDL was SKIPPED on all of them"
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
