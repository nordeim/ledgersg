#!/usr/bin/env python3
"""P83 live-e2e-in-CI verification — the lane that must RUN, not just exist.

The P83 context (audit report 2's F-05, verified this session): the
e2e-tests job runs the no-backend subset only (15 specs; the 38
backend-gated specs skip — "CI shape 15P/38S") while test:e2e:full
(53 specs) is a local/dev-stack gate only. A regression in the
API<->UI contract would ship GREEN from CI. The fix: a dedicated
e2e-live CI job owning the full live stack (PG + Redis services,
the SQL schema, the Django backend on :8000, the bootstrap substrate,
E2E_API_URL, the serial --workers=1 contract).

Five scenarios (the p63/p72f3 idiom — a REAL YAML walk, not a grep):

(S1) ci.yml parses as YAML (the control — green before AND after).

(S2) an e2e-live job EXISTS and owns BOTH service containers
     (postgres + redis — the backend-tests job's own shape).

(S3) the e2e-live job loads the SQL-First schema (database_schema.sql)
     into ledgersg_dev AND migrates the framework tables AND boots the
     backend (runserver in the background) AND bootstraps the demo
     substrate (the first-run-green contract).

(S4) the e2e-live job's test step carries E2E_API_URL in its env and
     invokes playwright with the serial --workers=1 contract.

(S5) the ci-summary job NEEDS e2e-live (the lane is visible in the
     pipeline's overall status, not a silent extra job).

RED pre-fix (no e2e-live job at all). Usage: any python with PyYAML
(the backend venv). Run from anywhere; paths resolve from __file__.
"""

from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
CI_YML = REPO / ".github" / "workflows" / "ci.yml"

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    RESULTS.append((name, ok, detail))
    return ok


def step_text(step: dict) -> str:
    """A step's full text (the run script + the env block rendered)."""
    parts = [str(step.get("run", ""))]
    env = step.get("env") or {}
    for k, v in env.items():
        parts.append(f"{k}={v}")
    return "\n".join(parts)


def main() -> int:
    # (S1) the control: the workflow must parse
    try:
        doc = yaml.safe_load(CI_YML.read_text())
    except Exception as exc:  # noqa: BLE001 — the control reports the shape
        check("(S1) ci.yml parses as YAML", False, str(exc))
        return 1
    check("(S1) ci.yml parses as YAML", True)
    jobs = doc.get("jobs", {}) or {}

    # (S2) the e2e-live job + both service containers
    live = jobs.get("e2e-live")
    if not isinstance(live, dict):
        check("(S2) the e2e-live job exists", False, "no e2e-live job in ci.yml")
        return 1
    services = live.get("services", {}) or {}
    svc_names = ", ".join(sorted(services)) or "none"
    check(
        "(S2) e2e-live owns BOTH service containers (postgres + redis)",
        {"postgres", "redis"} <= set(services),
        f"services: {svc_names}",
    )

    steps = live.get("steps", []) or []
    texts = [step_text(s) for s in steps]
    joined = "\n".join(texts)

    # (S3) the live stack: schema into ledgersg_dev + migrate + runserver
    #      in the background + the substrate bootstrap
    has_schema = "database_schema.sql" in joined and "ledgersg_dev" in joined
    has_migrate = "migrate" in joined
    has_backend = "runserver" in joined and "8000" in joined
    has_substrate = "bootstrap" in joined.lower() and "substrate" in joined.lower()
    check(
        "(S3a) the schema loads into ledgersg_dev (SQL-First)",
        has_schema,
        "database_schema.sql + ledgersg_dev in the job's steps",
    )
    check("(S3b) the framework tables migrate (manage.py migrate)", has_migrate)
    check("(S3c) the backend boots (runserver in the background, :8000)", has_backend)
    check("(S3d) the demo substrate bootstraps (the first-run-green contract)", has_substrate)

    # (S4) the live contract itself: E2E_API_URL in the test step env +
    #      the serial workers contract
    test_steps = [
        s
        for s in steps
        if "playwright" in step_text(s) or "test" in str(s.get("name", "")).lower()
    ]
    test_joined = "\n".join(step_text(s) for s in test_steps)
    has_url = "E2E_API_URL" in test_joined and "8000" in test_joined
    has_workers = "--workers=1" in test_joined
    check(
        "(S4a) the test step sets E2E_API_URL (the live-lane marker)",
        has_url,
        "E2E_API_URL + the backend port in the test step",
    )
    check("(S4b) the test step runs the serial contract (--workers=1)", has_workers)

    # (S5) the lane is visible in the pipeline's overall status
    summary = jobs.get("ci-summary", {}) or {}
    summary_needs = summary.get("needs", []) or []
    if isinstance(summary_needs, str):
        summary_needs = [summary_needs]
    check(
        "(S5) ci-summary needs e2e-live (the lane gates the pipeline status)",
        "e2e-live" in summary_needs,
        f"needs: {summary_needs}",
    )

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    wired = passed == total
    print(
        f"\n{'PROBE PASS' if wired else 'PROBE FAIL'} — "
        f"{passed}/{total} checks green — the live-e2e lane "
        f"{'is wired' if wired else 'is NOT wired'}: "
        "PG+Redis services, the SQL-First schema, the backend, the "
        "substrate, E2E_API_URL, --workers=1, the summary lane"
    )
    return 0 if wired else 1


if __name__ == "__main__":
    raise SystemExit(main())
