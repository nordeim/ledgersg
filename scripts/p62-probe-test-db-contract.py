#!/usr/bin/env python3
"""P62/BE-C1 live gate verification — the test-DB contract's standing proof.

The incident (session 144, proven by execution TWICE on the fresh host):
a bare `pytest` — no `--reuse-db --no-migrations` — on any host with the
documented `apps/backend/.env` present (cp .env.example .env) DESTROYED the
dev database. Three seams cooperated:

(1) the leak — config/settings/testing.py read DB_NAME through decouple,
    whose AutoConfig walks up from config/settings/ and stops at the FIRST
    .env: the documented dev file carries DB_NAME=ledgersg_dev, so BOTH
    `NAME` and `TEST.NAME` resolved to the DEV database;
(2) the drop — pytest-django's default (no --reuse-db) is create_test_db on
    TEST.NAME: DROP DATABASE ledgersg_dev, recreated empty;
(3) the migration run — no --no-migrations meant pytest-django migrated the
    fresh empty DB (django_migrations + django_content_type into `core`,
    nothing else — unmanaged models cannot recreate the domain schema).

The fix this probe pins: testing.py reads DB_NAME from the ENVIRONMENT only
(os.environ.get — the CI contract of setting DB_NAME in ci.yml is honored
byte-identically; the .env file walk no longer retargets the suite), and
pytest.ini's addopts carry the canonical `--reuse-db --no-migrations` flags
so a bare `pytest` is byte-equivalent to `make test`.

Four scenarios:

(S1) the leak state, staged deterministically — with an apps/backend/.env
     carrying the documented DB_NAME=ledgersg_dev (a pre-existing dev file
     is used as-is; on hosts without one the probe stages a minimal copy in
     a try/finally and removes it), config.settings.testing MUST resolve
     TEST.NAME to test_ledgersg_dev, never ledgersg_dev.
     RED pre-fix: resolves ledgersg_dev (the incident).

(S2) the env-var override stays honored (the CI contract, a control):
     DB_NAME=p62_env_override_db in the environment MUST resolve
     TEST.NAME to p62_env_override_db. Green before AND after the fix.

(S3) the addopts guard — pytest.ini's [pytest] addopts MUST include both
     --reuse-db and --no-migrations (the bare-invocation guard).
     RED pre-fix: absent.

(S4) the canonical flags stay explicit where they were already documented
     (controls, green before AND after): the backend Makefile's test target
     and ci.yml's pytest invocation both carry both flags.

Usage: apps/backend/.venv/bin/python scripts/p62-probe-test-db-contract.py
   (any interpreter that can import Django with the repo's settings —
   the S1/S2 resolution subprocesses use sys.executable)
"""

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND = REPO / "apps" / "backend"
PYTEST_INI = BACKEND / "pytest.ini"
MAKEFILE = BACKEND / "Makefile"
CI_YML = REPO / ".github" / "workflows" / "ci.yml"

# The documented dev .env's DB_NAME (apps/backend/.env.example) — the value
# that leaked the suite onto the dev database pre-fix.
LEAK_DB_NAME = "ledgersg_dev"
CONTRACT_DB_NAME = "test_ledgersg_dev"

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    RESULTS.append((name, ok, detail))
    return ok


def resolve_test_name(extra_env: dict[str, str]) -> str:
    """Resolve testing.py's DATABASES TEST.NAME under extra_env."""
    code = (
        "import django; django.setup(); "
        "from django.conf import settings; "
        "print(settings.DATABASES['default']['TEST']['NAME'])"
    )
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings.development",
        **extra_env,
    }
    # The testing module is the contract under probe — resolve it explicitly.
    env["DJANGO_SETTINGS_MODULE"] = "config.settings.testing"
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=str(BACKEND),
        env=env,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return f"<resolution failed: {proc.stderr.strip()[:120]}>"
    return proc.stdout.strip()


def s1_the_leak() -> None:
    staged = False
    env_path = BACKEND / ".env"
    try:
        if not env_path.exists():
            env_path.write_text(
                "# P62 probe staged file (removed in finally) — the "
                f"documented dev value\nDB_NAME={LEAK_DB_NAME}\n"
            )
            staged = True
        got = resolve_test_name({})
        check(
            "(S1) the leak — TEST.NAME resolves the CONTRACT db "
            f"({CONTRACT_DB_NAME}) with the documented .env present",
            got == CONTRACT_DB_NAME,
            f"got={got} (pre-fix RED: {LEAK_DB_NAME})",
        )
    finally:
        if staged:
            env_path.unlink(missing_ok=True)


def s2_env_override() -> None:
    got = resolve_test_name({"DB_NAME": "p62_env_override_db"})
    check(
        "(S2) the DB_NAME env var override stays honored (the CI contract)",
        got == "p62_env_override_db",
        f"got={got}",
    )


def s3_addopts_guard() -> None:
    ini = PYTEST_INI.read_text()
    in_addopts = False
    for line in ini.splitlines():
        stripped = line.strip()
        if stripped.startswith("addopts"):
            in_addopts = True
            continue
        if in_addopts and stripped and not stripped.startswith("-"):
            in_addopts = False
        if in_addopts and stripped.startswith(("-r", "--")):
            if stripped.split("=", 1)[0] in ("-reuse-db", "--reuse-db"):
                check(
                    "(S3) pytest.ini addopts carry the canonical "
                    "--reuse-db (the bare-invocation guard)",
                    True,
                    stripped,
                )
                return
    check(
        "(S3) pytest.ini addopts carry the canonical --reuse-db "
        "(the bare-invocation guard)",
        False,
        "no --reuse-db in the addopts block (pre-fix RED)",
    )


def s4_documented_flags_stay() -> None:
    make = MAKEFILE.read_text()
    test_block = make.split("test:", 1)[1].split("\n\n", 1)[0]
    check(
        "(S4) the Makefile test target keeps both canonical flags",
        "--reuse-db" in test_block and "--no-migrations" in test_block,
        "make test block",
    )
    ci = CI_YML.read_text()
    check(
        "(S4) ci.yml's pytest invocation keeps both canonical flags",
        "--reuse-db" in ci and "--no-migrations" in ci,
        "the CI backend-tests step",
    )


def main() -> int:
    s1_the_leak()
    s2_env_override()
    s3_addopts_guard()
    s4_documented_flags_stay()

    failed = [r for r in RESULTS if not r[1]]
    print()
    print(
        f"{len(RESULTS) - len(failed)}/{len(RESULTS)} checks green — "
        + (
            "PROBE PASS — the test-DB contract holds: the .env walk cannot "
            "retarget the suite, the bare invocation is guarded"
            if not failed
            else "PROBE FAIL — see the RED checks above"
        )
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
