"""P215 — the host-adaptation env-seam gate (the Hostinger VPS
change request CR-1…CR-4, merged upstream).

The wave's head (docs/changes_merge_request_with_justifications.md
— the pending upstream decision Addendum 8 records, base tree P214
``f6cf0da4``): the owner's Hostinger VPS runs four small,
VPS-local host-adaptation patches because that CageFS host breaks
three stock assumptions (loopback TCP dead; port 6379
cage-blocked; servers bound ``0.0.0.0`` reached via the public
IP). Three of the four merge essentially as-is; the fourth (the
DSN files) must merge as an env seam, never as the literal VPS
socket path:

- **CR-4 — ``apps/web/playwright.config.ts``:** the ``webServer.url``
  readiness probe hard-codes loopback while ``baseURL`` (the line
  above it) already honours ``PLAYWRIGHT_BASE_URL`` with the same
  fallback — on any host where the dev server is reachable at the
  env URL but not at loopback, Playwright probes the wrong origin
  and launches a doomed second server (the duplicate-dev-server
  ``.next`` corruption class, SKILL §14).
- **CR-2 — ``config/settings/testing.py``:** the test cache
  ``LOCATION`` hard-codes ``redis://localhost:6379/1`` — a host
  whose test Redis lives elsewhere (the VPS: authenticated TCP on
  :16379) points the suite's cache at a dead endpoint. Merged in
  the same file's own P62/BE-C1 doctrine for test-scoped knobs
  (``os.environ.get`` — the DB_NAME line's own two-arg shape): the
  CR document's ``config()`` form measurably resolves an EMPTY
  ``.env`` row to ``''`` instead of the default (the decouple
  empty-row trap, measured at authoring time), so the canonical
  ``.env.example``→``.env`` copy flow would retarget the suite's
  cache — the P62 trap class the file's own doctrine encodes shut.
- **CR-1 — ``config/settings/development.py``:** the dev profile
  overrides the base profile's env-driven ``ALLOWED_HOSTS`` away
  with a literal list, so ``ALLOWED_HOSTS`` in ``.env`` is
  silently ignored in dev (every request 400s ``DisallowedHost``
  on a bind-0.0.0.0 host).
- **CR-3 — the five live-DB DSN test files (9 sites):**
  module-level libpq DSN templates hard-coding ``host=127.0.0.1``
  — on a socket-only host the suites cannot run at all.

This suite pins the four seams to their default-parity contracts
(the CR document's own evaluation method): the seam present, the
env-unset value BYTE-IDENTICAL to today's literal (the
canonical/CI/docker behaviour unchanged by construction), and the
env-set value honouring the operator's env. The CR-3 rows also
carry the never-merge guard: no DSN file may carry the literal VPS
socket path — the one form the change request forbids.

Follow-up (2026-12-14, post-merge VPS verification): two parity
controls were re-scoped after the merged gate ran on the Hostinger
VPS itself — the host class CR-1/CR-2 exist to support. The CR-2
control asserted the RUNNING session's cache LOCATION, which
inherits the operator's exported TEST_REDIS_URL (the documented
VPS invocation) and failed there while the honour proof passed;
it now measures in a scrubbed-env subprocess (CR-2 reads
os.environ only, so popping the var isolates fully). The CR-1
control popped the process env and assumed isolation, but the
development profile resolves ALLOWED_HOSTS through decouple,
whose search walks up from the settings module — the operator's
apps/backend/.env still resolves, and a correctly configured
host's .env legitimately sets the value. The control now expects
what the host chain resolves (the .env row when present, else
the code default the sibling row pins statically): on a host
with neither, that IS today's byte-identical pair; on the VPS it
additionally proves the .env value flows through the seam (the
original CR-1 bug was a hardcoded list ignoring both).
"""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from django.test import SimpleTestCase

_PG_TEST_PORT = os.environ.get("TEST_PG_PORT", "5432")

if TYPE_CHECKING:
    from types import ModuleType

REPO = Path(__file__).resolve().parents[4]
BACKEND = REPO / "apps" / "backend"
PLAYWRIGHT_CONFIG = REPO / "apps" / "web" / "playwright.config.ts"
SETTINGS_TESTING = BACKEND / "config" / "settings" / "testing.py"
SETTINGS_DEV = BACKEND / "config" / "settings" / "development.py"

# the CR-3 files and their DSN constants (the twin names preserved
# per file — the CR document's own per-file note)
DSN_FILES: dict[str, tuple[str, ...]] = {
    "tests/security/test_mfa_rls_write_policies_p147.py": ("APP_DSN",),
    "tests/security/test_mfa_rls_select_policies_p160.py": ("APP_DSN", "APP_DSN_OWNER"),
    "tests/security/test_beat_rls_discovery_p174.py": ("APP_DSN", "OWNER_DSN"),
    "tests/security/test_lister_default_rung_p177.py": ("APP_DSN", "OWNER_DSN"),
    "tests/gst/test_reminder_rls_p177.py": ("APP_DSN", "OWNER_DSN"),
}

# today's byte-identical DSN literals (the parity contract the seam
# must reproduce exactly when TEST_PG_HOST is unset)
APP_DSN_LITERAL = (
    "host=127.0.0.1 port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
OWNER_DSN_LITERAL = (
    "host=127.0.0.1 port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)

# the never-merge guard: the literal VPS socket path (the one form
# the change request forbids — it breaks every non-CageFS host)
VPS_SOCKET_PATH = "/home/u413004886/pgrun"

# the CR-2/CR-1 subprocess probes' expected values (the CR-1
# parity expectation is computed from the host chain in-row —
# see test_dev_allowed_hosts_resolves_the_host_chain)
TEST_REDIS_DEFAULT = "redis://localhost:6379/1"
TEST_REDIS_ENV = "redis://127.0.0.1:6399/9"
DEV_HOSTS_ENV = "['localhost', 'example.test']"


def _load_dsn_module(relpath: str, pg_host: str | None) -> ModuleType:
    """Load a DSN test file FRESH (a unique module name, never the
    collected module) under the given TEST_PG_HOST, so the module's
    own constants are evaluated exactly as pytest would evaluate
    them at import time in that environment.

    P307/F2a (the live-defect repair — the definitive run's own
    find): the finally arm once restored the MUTATED env snapshot
    (the one carrying ``TEST_PG_HOST=10.0.0.9``), leaking the probe
    host into the process env for every LATER test — inert while the
    knob's only consumers were import-time constants, LIVE the day
    PR-4's runtime seams (``_pg_seams.pg_test_host()`` at call time)
    landed: the leaked 10.0.0.9 flowed into the p244 machinery's psql
    argv and the connection timed out. The restore now returns the
    ORIGINAL snapshot; the hygiene pin rides
    ``test_pg_seam_parity_pr4.py``.
    """
    path = BACKEND / relpath
    original = dict(os.environ)
    env = dict(original)
    if pg_host is None:
        env.pop("TEST_PG_HOST", None)
    else:
        env["TEST_PG_HOST"] = pg_host
    os.environ.clear()
    os.environ.update(env)
    try:
        spec = importlib.util.spec_from_file_location(
            f"dsn_probe_{re.sub(r'[^a-z0-9]', '_', relpath)}_{pg_host or 'unset'}",
            path,
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        os.environ.clear()
        os.environ.update(original)


class TestCR4PlaywrightProbeSeam(SimpleTestCase):
    """CR-4 — the webServer readiness probe honours the same env
    seam the baseURL line already honours."""

    def test_webserver_url_honours_playwright_base_url(self) -> None:
        text = PLAYWRIGHT_CONFIG.read_text(encoding="utf-8")
        webserver = re.search(r"webServer:\s*\{.*?\}", text, re.DOTALL)
        assert webserver is not None, "the webServer block is unparseable"
        url = re.search(r'url:\s*([^,\n]+)', webserver.group(0))
        assert url is not None, "the webServer url row is unparseable"
        assert "process.env.PLAYWRIGHT_BASE_URL" in url.group(1), (
            "the webServer.url readiness probe must honour "
            "PLAYWRIGHT_BASE_URL (CR-4) — a hardcoded loopback "
            "probe never reuses the running server on any host "
            "where the dev server is reachable at the env URL "
            "but not at loopback"
        )

    def test_the_two_fallbacks_are_the_same_string(self) -> None:
        """The control: baseURL's fallback and the probe's fallback
        are the SAME literal — the one-expression contract."""
        text = PLAYWRIGHT_CONFIG.read_text(encoding="utf-8")
        fallbacks = re.findall(
            r'process\.env\.PLAYWRIGHT_BASE_URL\s*\|\|\s*"([^"]+)"', text
        )
        assert fallbacks, "no PLAYWRIGHT_BASE_URL fallback found"
        assert set(fallbacks) == {"http://localhost:3000"}, (
            "every PLAYWRIGHT_BASE_URL fallback must be the canonical "
            f"loopback string — found {sorted(set(fallbacks))}"
        )


class TestCR2TestingCacheSeam(SimpleTestCase):
    """CR-2 — the test cache LOCATION honours TEST_REDIS_URL."""

    def test_testing_cache_location_reads_the_env_seam(self) -> None:
        text = SETTINGS_TESTING.read_text(encoding="utf-8")
        # the call may wrap (E501) — parse the whole parenthesised
        # expression, not the single line (the P213 wrap lesson)
        location = re.search(
            r'"LOCATION":\s*(os\.environ\.get\([^)]*\))', text, re.DOTALL
        )
        assert location is not None, "the cache LOCATION row is unparseable"
        assert "TEST_REDIS_URL" in location.group(1), (
            "the testing cache LOCATION must read the TEST_REDIS_URL env "
            "seam (CR-2) — a hardcoded redis://localhost:6379/1 points "
            "the suite's cache at a dead endpoint on any host whose "
            "test Redis lives elsewhere"
        )
        assert (
            '"TEST_REDIS_URL", "redis://localhost:6379/1"' in location.group(1)
        ), (
            "the seam must read the INVOCATION ENVIRONMENT only, in the "
            "same file's own P62/BE-C1 DB_NAME doctrine (os.environ.get "
            "with the in-call default) — the CR document's config() form "
            "measurably resolves an EMPTY .env row to '' instead of the "
            "default (the decouple empty-row trap, the P62 trap class), "
            "and the canonical .env.example→.env copy flow would "
            "retarget the suite's cache"
        )

    def test_testing_cache_default_is_the_loopback_value(self) -> None:
        """The control: a scrubbed-env settings load yields today's
        literal — the parity proof at the settings level. Measured
        in a subprocess with TEST_REDIS_URL popped, never from the
        running session: the session inherits the operator's
        invocation env, and exporting TEST_REDIS_URL is exactly
        the documented VPS invocation for this seam (the
        post-merge VPS verification: the in-process assert failed
        there while the honour proof passed). CR-2 reads
        os.environ only, so the pop isolates fully — no .env row
        can leak into LOCATION."""
        code = (
            "import django; django.setup(); "
            "from django.conf import settings; "
            "print(settings.CACHES['default']['LOCATION'])"
        )
        env = dict(os.environ)
        env["DJANGO_SETTINGS_MODULE"] = "config.settings.testing"
        env.pop("TEST_REDIS_URL", None)
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            cwd=BACKEND,
            env=env,
        )
        assert result.returncode == 0, (
            f"the subprocess probe failed: {result.stderr[-500:]}"
        )
        assert result.stdout.strip() == TEST_REDIS_DEFAULT, (
            "the env-unset testing cache LOCATION must be "
            f"byte-identical to today's literal ({TEST_REDIS_DEFAULT}) — "
            f"found {result.stdout.strip()}"
        )

    def test_testing_cache_honours_the_env(self) -> None:
        """The honour proof: a fresh settings load with
        TEST_REDIS_URL set produces the env location."""
        code = (
            "import django; django.setup(); "
            "from django.conf import settings; "
            "print(settings.CACHES['default']['LOCATION'])"
        )
        env = dict(os.environ)
        env["DJANGO_SETTINGS_MODULE"] = "config.settings.testing"
        env["TEST_REDIS_URL"] = TEST_REDIS_ENV
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            cwd=BACKEND,
            env=env,
        )
        assert result.returncode == 0, (
            f"the subprocess probe failed: {result.stderr[-500:]}"
        )
        assert result.stdout.strip() == TEST_REDIS_ENV, (
            "the testing cache must honour TEST_REDIS_URL when set "
            f"(CR-2) — expected {TEST_REDIS_ENV}, found "
            f"{result.stdout.strip()}"
        )


class TestCR1DevAllowedHostsSeam(SimpleTestCase):
    """CR-1 — the development ALLOWED_HOSTS env seam (the base
    profile's own Csv() idiom)."""

    def test_dev_allowed_hosts_reads_the_env_seam(self) -> None:
        text = SETTINGS_DEV.read_text(encoding="utf-8")
        # the call may wrap (E501) — parse the whole parenthesised
        # expression, not the single line (the P213 wrap lesson)
        row = re.search(
            r"ALLOWED_HOSTS\s*=\s*(_cors_config\([^)]*\))", text, re.DOTALL
        )
        assert row is not None, "the ALLOWED_HOSTS row is unparseable"
        assert "_cors_config(" in row.group(1) and "ALLOWED_HOSTS" in row.group(1), (
            "the development ALLOWED_HOSTS must read the ALLOWED_HOSTS "
            "env seam (CR-1) — the literal list silently ignores the "
            "env value the base profile itself honours"
        )
        assert "cast=Csv()" in row.group(1), (
            "the seam must use the base profile's own Csv() idiom "
            "(base.py:97's exact cast — one behaviour for the variable "
            "across all profiles)"
        )
        assert 'default="localhost,127.0.0.1"' in row.group(1), (
            "the seam's default must be the explicit loopback pair "
            "(the P96 posture preserved — never '*')"
        )

    def test_dev_allowed_hosts_resolves_the_host_chain(self) -> None:
        """The parity proof, host-aware: with ALLOWED_HOSTS unset
        in the process env, the development value is what the host
        chain resolves — the apps/backend/.env row when the host
        carries one, else the code default (the loopback pair the
        sibling row pins statically). Popping the env alone does
        NOT isolate the probe: decouple's search walks up from
        the settings module, so the operator's .env still
        resolves (the post-merge VPS verification: the old probe
        asserted the bare default and failed on a correctly
        configured host whose .env legitimately sets the value).
        On a host with neither env nor .env row this reduces to
        the byte-identical pair; on the VPS it additionally pins
        that the .env value flows through the seam — the original
        CR-1 bug was a hardcoded list ignoring both."""
        expected_hosts = ["localhost", "127.0.0.1"]
        env_file = BACKEND / ".env"
        if env_file.exists():
            for line in env_file.read_text(encoding="utf-8").splitlines():
                candidate = line.strip().removeprefix("export ").strip()
                if candidate.startswith("ALLOWED_HOSTS="):
                    raw = candidate.split("=", 1)[1].strip().strip("'\"")
                    expected_hosts = [p.strip() for p in raw.split(",")]
        code = (
            "import django; django.setup(); "
            "from django.conf import settings; "
            "print(settings.ALLOWED_HOSTS)"
        )
        env = dict(os.environ)
        env["DJANGO_SETTINGS_MODULE"] = "config.settings.development"
        env.pop("ALLOWED_HOSTS", None)
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            cwd=BACKEND,
            env=env,
        )
        assert result.returncode == 0, (
            f"the subprocess probe failed: {result.stderr[-500:]}"
        )
        assert result.stdout.strip() == str(expected_hosts), (
            "the env-unset development ALLOWED_HOSTS must resolve "
            "the host chain (.env row when present, else the code "
            f"default {expected_hosts}) — found "
            f"{result.stdout.strip()}"
        )

    def test_dev_allowed_hosts_honours_the_env(self) -> None:
        """The honour proof: env set → the operator's hosts."""
        code = (
            "import django; django.setup(); "
            "from django.conf import settings; "
            "print(settings.ALLOWED_HOSTS)"
        )
        env = dict(os.environ)
        env["DJANGO_SETTINGS_MODULE"] = "config.settings.development"
        env["ALLOWED_HOSTS"] = "localhost,example.test"
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            cwd=BACKEND,
            env=env,
        )
        assert result.returncode == 0, (
            f"the subprocess probe failed: {result.stderr[-500:]}"
        )
        assert result.stdout.strip() == DEV_HOSTS_ENV, (
            "the development ALLOWED_HOSTS must honour the env when "
            f"set (CR-1) — expected {DEV_HOSTS_ENV}, found "
            f"{result.stdout.strip()}"
        )


class TestCR3DsnSeams(SimpleTestCase):
    """CR-3 — the five live-DB DSN files' TEST_PG_HOST seam (the
    env seam, never the literal VPS socket path)."""

    def _file_probes(self, relpath: str, constants: tuple[str, ...]) -> None:
        # the never-merge guard: the literal VPS socket path stays out
        source = (BACKEND / relpath).read_text(encoding="utf-8")
        assert VPS_SOCKET_PATH not in source, (
            f"{relpath} carries the literal VPS socket path — the one "
            "form the change request forbids (it breaks every "
            "non-CageFS host)"
        )
        # parity: env unset → byte-identical literals
        unset = _load_dsn_module(relpath, None)
        for name in constants:
            value = getattr(unset, name)
            expected = (
                APP_DSN_LITERAL if name == "APP_DSN" else OWNER_DSN_LITERAL
            )
            assert value == expected, (
                f"{relpath}'s {name} must be byte-identical to today's "
                f"literal when TEST_PG_HOST is unset — found {value!r}"
            )
        # honour: env set → the host segment is the env value
        set_module = _load_dsn_module(relpath, "10.0.0.9")
        for name in constants:
            value = getattr(set_module, name)
            assert value.startswith("host=10.0.0.9 "), (
                f"{relpath}'s {name} must honour TEST_PG_HOST (CR-3) "
                f"— found {value!r}"
            )
            # P312/D2 (the port seam): the literal port moved to the
            # _PG_TEST_PORT knob (TEST_PG_PORT, the empty-knob doctrine)
            # — the pin now asserts the seam-bearing form
            assert " port=" in value and " dbname={db} " in value, (
                f"{relpath}'s {name} must carry the port segment (the "
                f"TEST_PG_PORT seam) + the {{db}} placeholder — found {value!r}"
            )

    def test_p147_dsn_seam(self) -> None:
        self._file_probes(
            "tests/security/test_mfa_rls_write_policies_p147.py",
            DSN_FILES["tests/security/test_mfa_rls_write_policies_p147.py"],
        )

    def test_p160_dsn_seam(self) -> None:
        self._file_probes(
            "tests/security/test_mfa_rls_select_policies_p160.py",
            DSN_FILES["tests/security/test_mfa_rls_select_policies_p160.py"],
        )

    def test_p174_dsn_seam(self) -> None:
        self._file_probes(
            "tests/security/test_beat_rls_discovery_p174.py",
            DSN_FILES["tests/security/test_beat_rls_discovery_p174.py"],
        )

    def test_p177_lister_dsn_seam(self) -> None:
        self._file_probes(
            "tests/security/test_lister_default_rung_p177.py",
            DSN_FILES["tests/security/test_lister_default_rung_p177.py"],
        )

    def test_p177_gst_dsn_seam(self) -> None:
        self._file_probes(
            "tests/gst/test_reminder_rls_p177.py",
            DSN_FILES["tests/gst/test_reminder_rls_p177.py"],
        )
