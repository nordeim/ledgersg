#!/usr/bin/env python3
"""P63 gate-wiring verification — the gates that must RUN, not just exist.

The P63 findings (session 146, both validated against the tree):

(M1) the P62 gate that never ran in CI — scripts/p62-probe-test-db-
     contract.py (the test-DB contract pin: the .env DB_NAME leak closed +
     the pytest.ini addopts guard) is referenced by ci.yml's version
     comment and DEPLOYMENT §7 but executed by NO CI step. The exact P59
     defect class: a gate that exists, is documented as standing, and
     gates nothing on any push. A future regression of the env-only
     DB_NAME read or of the addopts guard would pass every CI run.

(M2) docs/setup_pg_z.sh's extraction-skip guard checks only the initdb
     BINARY — a partially-survived pg/root (initdb present, share side
     gone) skips the idempotent re-extraction and fails confusingly at
     server start ("FATAL: could not open directory .../timezonesets" —
     proven live, session 146 16:06:52, before the manual re-extraction
     recovered it). The fix: the guard requires the share sentinel too.

Four scenarios:

(S1) ci.yml parses as YAML (a control — a workflow a probe cannot even
     load is a different incident; green before AND after).

(S2) the backend-tests job RUNS the p62 probe — a REAL YAML walk, not a
     grep: some step's `run` executes p62-probe-test-db-contract.py.
     RED pre-fix (no step does — the probe appears only in a comment).

(S3) setup_pg_z.sh's extraction guard requires the SHARE side (the
     timezonesets sentinel), not only the initdb binary.
     RED pre-fix (initdb-only).

(S4) DEPLOYMENT §3 documents the partial-root recovery (the timezonesets
     shape + the re-run instruction). RED pre-fix.

Usage: any python with PyYAML (the backend venv — pre_commit's
transitive dep; CI's runner python gains it from `pip install -e
".[dev]"`). Run from anywhere; paths resolve from __file__.
"""

import re
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
CI_YML = REPO / ".github" / "workflows" / "ci.yml"
SETUP_SH = REPO / "docs" / "setup_pg_z.sh"
DEPLOYMENT = REPO / "docs" / "DEPLOYMENT.md"

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    RESULTS.append((name, ok, detail))
    return ok


def s1_ci_parses() -> dict:
    try:
        with open(CI_YML) as f:
            doc = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        check("(S1) ci.yml parses as YAML (the control)", False, str(exc)[:120])
        return {}
    check("(S1) ci.yml parses as YAML (the control)", bool(doc), "loaded")
    return doc if isinstance(doc, dict) else {}


def s2_backend_job_runs_p62_probe(doc: dict) -> None:
    steps = (doc.get("jobs", {}).get("backend-tests", {}) or {}).get("steps", [])
    runs = [s.get("run", "") for s in steps if isinstance(s, dict)]
    wired = any("p62-probe-test-db-contract.py" in r for r in runs)
    check(
        "(S2) the backend-tests job RUNS the p62 probe "
        "(the P62 gate wired into CI — the P59 class closed)",
        wired,
        (
            f"{len(steps)} steps — the probe runs"
            if wired
            else f"{len(steps)} steps, none run the probe (pre-fix RED: "
            "the probe appears only in a comment)"
        ),
    )


def s3_setup_guard_requires_share() -> None:
    text = SETUP_SH.read_text()
    guard = re.search(
        r"if \[ ! -x \"\$\{PG_ROOT\}/usr/lib/postgresql/"
        r"\$\{PG_MAJOR\}/bin/initdb\" \]",
        text,
    )
    share_side = "usr/share/postgresql/${PG_MAJOR}/timezonesets" in text
    check(
        "(S3) setup_pg_z.sh's extraction guard requires the SHARE side "
        "(the timezonesets sentinel — the partial-root hole closed)",
        bool(guard) and share_side,
        (
            "guard present"
            + ("" if share_side else " but share-side blind (pre-fix RED)")
        ),
    )


def s4_deployment_documents_partial_root() -> None:
    text = DEPLOYMENT.read_text()
    mentioned = "timezonesets" in text
    check(
        "(S4) DEPLOYMENT §3 documents the partial-root recovery "
        "(the timezonesets shape + the re-run)",
        mentioned,
        "" if mentioned else "no timezonesets recovery note (pre-fix RED)",
    )


def main() -> int:
    doc = s1_ci_parses()
    s2_backend_job_runs_p62_probe(doc)
    s3_setup_guard_requires_share()
    s4_deployment_documents_partial_root()

    failed = [r for r in RESULTS if not r[1]]
    print()
    print(
        f"{len(RESULTS) - len(failed)}/{len(RESULTS)} checks green — "
        + (
            "PROBE PASS — the wiring holds: the P62 gate runs on every "
            "push, the installer's guard sees the share side"
            if not failed
            else "PROBE FAIL — see the RED checks above"
        )
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
