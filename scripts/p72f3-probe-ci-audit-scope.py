#!/usr/bin/env python3
"""P72 follow-up 3 — the CI audit-SCOPE gate probe (the root cause of
the security-scan job's persistent pip-audit failure, closed).

The finding (proven live this session, run #291 read from the public
GitHub API): the security-scan job's "Backend Security Check" step
exits 1 on EVERY push since the safety->pip-audit swap — three
consecutive runs — while the other three jobs run green. The exact
CI install command, re-built fresh in this sandbox from real PyPI
(the same index the runner resolves against), audits CLEAN
("No known vulnerabilities found", exit 0) on both python 3.12 AND
3.13 — the repo's own 121-package tree carries zero advisories.

The mechanism (the root cause — the one difference between the
sandbox shape and the runner shape that remains): the job has NO
setup-python and NO venv, so `pip-audit` runs in ENVIRONMENT mode
over the runner's SYSTEM python — and pip-audit's environment mode
audits EVERY installed distribution, including the pip/setuptools/
wheel trio the ubuntu image BAKES into that python at image-build
time (versions frozen months back; verified against the PyPI
advisory DB this session: setuptools <=80.0.0, wheel <=0.45.1 and
pip <=26.1 all carry LIVE advisories — only the current releases
are clean). The findings are therefore in packages the repo cannot
pin and the project tree never asked for: the gate was auditing
the RUNNER, not the repo. The `--upgrade pip` line fixes only pip
itself; setuptools/wheel stay image-baked and stay flagged.

The closure (the fix this probe guards): the job's audit scope
becomes exactly the repo's tree —
  * the runner pinned to ubuntu-24.04 (the moving-image class
    closed for the job the sprint already had to fix twice — the
    e2e job's own precedent),
  * actions/setup-python@v5 with python 3.12 (the version the
    entire backend suite is tested against — the backend-tests
    job's own convention),
  * the install AND the audit routed through a FRESH venv
    (.audit-venv) — a 3.12 venv seeds only pip (no image-baked
    trio can enter the audit scope; the venv's pip is upgraded to
    the current clean release before the tree installs), and
  * the audit tooling discipline intact: pip-audit/bandit
    exact-pinned, the bounded retry, the bandit report artifact.

Five scenarios (the p63 wiring-probe idiom — a REAL YAML walk, not
a grep):

(S1) ci.yml parses as YAML (the control — green before AND after).
(S2) the security-scan job declares actions/setup-python with a
     pinned python-version (the runner's image python cannot be the
     audit host — its baked trio is outside the repo's control).
     RED pre-fix (no setup-python step in the job).
(S3) the audit scope is the VENV: the install step creates the
     venv and installs into it; the Backend Security Check step
     invokes the venv's pip-audit and bandit binaries (the audited
     environment is exactly the project tree + the pinned tooling —
     the image-baked distributions never enter the audit).
     RED pre-fix (bare `pip-audit`/`bandit` on the system python).
(S4) the security-scan job's runner is pinned (not ubuntu-latest —
     the same class-closure the e2e job received in P72/M1-A).
     RED pre-fix (runs-on: ubuntu-latest).
(S5) the audit-tooling discipline holds — the exact pins
     (pip-audit==…, bandit==…) in the install command, the bounded
     retry (`|| (sleep 20 && …)`), and the bandit-report artifact
     step still present (the guard for what P72 already fixed; the
     regression insurance for the fix itself).

Usage: any python with PyYAML (the backend venv — the explicit
pyyaml==6.0.4 dev pin). Run from anywhere; paths resolve from
__file__.
"""

from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
CI_YML = REPO / ".github" / "workflows" / "ci.yml"

AUDIT_VENV = ".audit-venv"  # the workflow's audit venv (relative to apps/backend)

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


def _job(doc: dict, name: str) -> dict:
    job = (doc.get("jobs", {}) or {}).get(name, {}) or {}
    return job if isinstance(job, dict) else {}


def _steps(job: dict) -> list[dict]:
    steps = job.get("steps", []) or []
    return [s for s in steps if isinstance(s, dict)]


def _runs(job: dict) -> list[str]:
    return [s.get("run", "") for s in _steps(job) if s.get("run")]


def s2_setup_python_pinned(doc: dict) -> None:
    uses = [s.get("uses", "") for s in _steps(_job(doc, "security-scan"))]
    versioned = [u for u in uses if u.startswith("actions/setup-python")]
    job_python = _job(doc, "security-scan").get("steps")
    has_version = False
    for step in job_python or []:
        if not isinstance(step, dict):
            continue
        if str(step.get("uses", "")).startswith("actions/setup-python"):
            with_block = step.get("with") or {}
            has_version = bool(with_block.get("python-version"))
    check(
        "(S2) the security-scan job declares actions/setup-python with a "
        "pinned python-version (the image python cannot be the audit host "
        "— its baked pip/setuptools/wheel carry live advisories)",
        bool(versioned) and has_version,
        (
            "setup-python present, python-version pinned"
            if versioned and has_version
            else "no pinned-python setup-python step (pre-fix RED: the "
            "job audits the runner's SYSTEM python)"
        ),
    )


def s3_audit_scope_is_the_venv(doc: dict) -> None:
    runs = _runs(_job(doc, "security-scan"))
    install_run = next((r for r in runs if "pip-audit==" in r), "")
    audit_run = next((r for r in runs if "pip-audit" in r and "pip-audit==" not in r), "")
    venv_created = any("python -m venv" in r and AUDIT_VENV in r for r in runs)
    install_through_venv = bool(install_run) and AUDIT_VENV in install_run
    audit_through_venv = bool(audit_run) and f"{AUDIT_VENV}/bin/pip-audit" in audit_run
    bandit_through_venv = any(f"{AUDIT_VENV}/bin/bandit" in r for r in runs)
    ok = venv_created and install_through_venv and audit_through_venv and bandit_through_venv
    check(
        "(S3) the audit scope is the VENV — install and audit routed "
        "through .audit-venv (the audited environment = exactly the "
        "project tree + the pinned tooling; the image-baked trio never "
        "enters the audit)",
        ok,
        (
            "venv created, install + pip-audit + bandit venv-mediated"
            if ok
            else "the audit runs on the runner's system python "
            "(pre-fix RED: pip-audit's environment mode then audits the "
            "image-baked distributions)"
        ),
    )


def s4_runner_pinned(doc: dict) -> None:
    runner = _job(doc, "security-scan").get("runs-on", "")
    ok = isinstance(runner, str) and runner != "" and runner != "ubuntu-latest"
    check(
        "(S4) the security-scan job's runner is pinned (the moving-image "
        "class closed — the e2e job's own P72/M1-A precedent)",
        ok,
        f"runs-on: {runner}" if ok else f"runs-on: {runner} (pre-fix RED)",
    )


def s5_tooling_discipline_holds(doc: dict) -> None:
    runs = _runs(_job(doc, "security-scan"))
    install_run = next((r for r in runs if "pip-audit==" in r), "")
    audit_run = next((r for r in runs if "pip-audit" in r and "pip-audit==" not in r), "")
    pins = "pip-audit==" in install_run and "bandit==" in install_run
    retry = "sleep 20" in audit_run
    steps = _steps(_job(doc, "security-scan"))
    artifact = any(
        s.get("uses", "").startswith("actions/upload-artifact")
        and "bandit-report" in str(s.get("with", {}).get("name", ""))
        for s in steps
    )
    ok = pins and retry and artifact
    check(
        "(S5) the audit-tooling discipline holds — the exact pins + the "
        "bounded retry + the bandit-report artifact (P72's own fixes "
        "regression-guarded)",
        ok,
        (
            "pins + retry + artifact present"
            if ok
            else f"pins={pins} retry={retry} artifact={artifact}"
        ),
    )


def main() -> int:
    doc = s1_ci_parses()
    s2_setup_python_pinned(doc)
    s3_audit_scope_is_the_venv(doc)
    s4_runner_pinned(doc)
    s5_tooling_discipline_holds(doc)

    failed = [r for r in RESULTS if not r[1]]
    print()
    print(
        f"{len(RESULTS) - len(failed)}/{len(RESULTS)} checks green — "
        + (
            "PROBE PASS — the audit scope is the repo's tree: pinned "
            "runner, pinned python, venv-mediated install and audit, "
            "tooling discipline intact"
            if not failed
            else "PROBE FAIL — see the RED checks above"
        )
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
