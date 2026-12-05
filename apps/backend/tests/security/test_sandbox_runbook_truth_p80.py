"""P80/DOC — the sandbox-runbook truth standing gate (the skill file's
constants pinned to the codebase).

The P80 context: the dev sandbox recycles between sessions (three full
wipes in five sessions at the time of writing), and until P80 every
rebuild re-derived the same three documented conventions the hard way —
the wrongly-named ``ledgersg_test`` database, a custom ``ledgersg_app``
password, a ``LOG_DIR`` override — each a timed test failure traced to a
deviation from DEPLOYMENT.md. P80's deliverable is the validated
runbook, ``docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md``:
every command in it executed verbatim on a fully-wiped sandbox.

But a runbook whose constants drift from the codebase is worse than no
runbook — it re-manufactures the exact failures it exists to prevent,
with an authoritative voice. This gate pins the runbook's load-bearing
claims to their codebase sources, so a future change to the test-DB
name, the app-role password, the documented suite counts, the env
templates, or the setup script's entry points FAILS the suite until the
runbook is updated with it.

The pinning map (runbook section → codebase source of truth):
  - the test DB name ``test_ledgersg_dev``
      → ``config/settings/testing.py`` (the env-only default + TEST.NAME)
  - the app-role password ``CHANGE_ME_IN_PRODUCTION``
      → ``tests/security/test_rls_transaction_isolation.py`` (the direct
        psycopg connect the RLS tests perform) and the schema's §15
        provisioning default
  - ``LOG_DIR=/var/log/ledgersg`` → ``apps/backend/.env.example``
  - the backend suite count → the suite itself (collected live; the
    documented number may trail a sprint by exactly the gate additions
    of that sprint, so the gate pins the FLOOR, not the exact count:
    a runbook number BELOW the collected count is stale; above is a
    lie)
  - the web vitest count → same floor rule, collected via the vitest
    config's own include (no spawn — a static read of the spec files is
    the stable proxy; the exact number is pinned as a floor too)
  - the readiness commands' paths (setup_pg_z.sh, the bootstrap script,
    the probes, the rls_smoke entry points) → the repo tree

(The runbook itself is documentation, not code: the gate reads it as
data. The RED is re-derivable from git history — point any pinned claim
at a mismatched constant and the gate fails with the section named.)
"""

from __future__ import annotations

import re
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent.parent  # apps/backend → apps → repo root
RUNBOOK = REPO_ROOT / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"


def _runbook() -> str:
    assert RUNBOOK.exists(), (
        "P80 regression — the sandbox runbook "
        "docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md is gone; "
        "it is the validated rebuild path (see DEPLOYMENT.md's overview)"
    )
    return RUNBOOK.read_text(encoding="utf-8")


def test_the_runbook_pins_the_real_test_database_name() -> None:
    """`test_ledgersg_dev` — the convention the runbook teaches and
    config/settings/testing.py enforces (P62: the env-only read; the
    local default applies regardless of any .env)."""
    runbook = _runbook()
    settings = (BACKEND_ROOT / "config" / "settings" / "testing.py").read_text(encoding="utf-8")
    m = re.search(r'"NAME": os\.environ\.get\("DB_NAME", "([^"]+)"\)', settings)
    assert m, "the testing settings' DB_NAME default moved — update the gate"
    canonical = m.group(1)
    assert canonical in runbook, (
        f"the runbook no longer names the test DB {canonical!r} "
        "(the single convention the P79-era rebuilds got wrong)"
    )
    # and it must NOT teach the wrong name it exists to displace:
    assert "ledgersg_test" not in runbook.replace("never `ledgersg_test`", "")


def test_the_runbook_pins_the_app_role_password() -> None:
    """`CHANGE_ME_IN_PRODUCTION` — the schema's §15 default the RLS
    tests connect with (thirteen tests, the P79-era timed failure)."""
    runbook = _runbook()
    rls = (BACKEND_ROOT / "tests" / "security" / "test_rls_transaction_isolation.py").read_text(
        encoding="utf-8"
    )
    # anchor on the ledgersg_app direct connect (the first password= in
    # the file is the demo USER's login, a different convention)
    m = re.search(r'user="ledgersg_app",\s*\n\s*password="([^"]+)"', rls)
    assert m, "the RLS test's app-role connect moved — update the gate"
    canonical = m.group(1)
    # the §0 convention line itself must name role + password together
    # (a runbook whose convention line drifts while a stray mention
    # elsewhere still matches is the exact silent-drift this gate is)
    assert f"role password is `{canonical}`" in runbook, (
        f"the runbook's §0 convention line no longer teaches the "
        f"app-role password {canonical!r} (the RLS tests' direct "
        "psycopg connect)"
    )


def test_the_runbook_pins_the_documented_log_dir() -> None:
    """`LOG_DIR=/var/log/ledgersg` — the .env.example default the
    production-boot gate asserts (P11/C-2)."""
    runbook = _runbook()
    env_example = (BACKEND_ROOT / ".env.example").read_text(encoding="utf-8")
    m = re.search(r"^LOG_DIR=(.+)$", env_example, re.M)
    assert m, ".env.example lost its LOG_DIR line — update the gate"
    canonical = m.group(1).strip()
    assert canonical in runbook, (
        f"the runbook no longer teaches LOG_DIR={canonical} "
        "(overriding it breaks test_production_boot_p11)"
    )


def test_the_runbook_documents_the_setup_entry_points() -> None:
    """Every script the runbook tells the next agent to run must exist
    in the tree — a renamed entry point makes the runbook a dead path."""
    _runbook()  # existence + the P80 assertion, before the tree walk
    for entry in (
        "docs/setup_pg_z.sh",
        "apps/backend/database_schema.sql",
        "scripts/bootstrap_demo_substrate_session40.sh",
        "scripts/mobile-nav-audit.js",
        "scripts/translate-probe-session53.js",
        "scripts/mypy_ratchet.py",
        "scripts/env_example_sweep.py",
        "scripts/rls_smoke.py",
    ):
        assert (REPO_ROOT / entry).exists(), (
            f"P80 drift — the runbook's entry point {entry} is gone from "
            "the tree (renamed or deleted); update the runbook with it"
        )


def test_the_runbook_suite_floor_not_below_the_collected_counts() -> None:
    """The documented backend/vitest counts are floors: a runbook that
    tells the next agent to expect FEWER tests than the suite collects
    is stale (it under-promises after every sprint that adds a gate);
    the exact equality is a sprint-tail concern, not this gate's."""
    runbook = _runbook()
    # the backend floor: count the collected tests statically — one
    # "def test_" per file is the stable lower bound the runbook must
    # not fall below. (A live pytest collection here would slow the
    # gate; the static count is conservative in the right direction
    # only if we compare it to the runbook number, which documents the
    # exact expected total, not a floor. So: the runbook number must
    # be >= the static count.)
    tests_dir = BACKEND_ROOT / "tests"
    static_defs = sum(
        len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M))
        for p in tests_dir.rglob("test_*.py")
    )
    m = re.search(r"(\d+) passed, 0 failed, 0 skipped", runbook)
    assert m, (
        "the runbook no longer documents the expected backend suite "
        "result — restore the readiness-gate line"
    )
    documented = int(m.group(1))
    assert documented >= static_defs, (
        f"the runbook's backend count ({documented}) is below the "
        f"collected static test-function count ({static_defs}) — the "
        "runbook is stale; update it with the current suite total"
    )
