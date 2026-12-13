"""P115 — the hermetic test posture (audit 1's L-06 leg).

Re-validated 2026-12-07 against the P114 tree BEFORE this file was
written: the audit's "not hermetic" finding has THREE legs, two of
them already remediated by earlier sprints —

1. the "21 tests require a live Redis" — ALREADY the P66 guard
   (``tests/security/test_rate_limiting.py``:
   ``_redis_cache_available()`` + the documented skip-reason);
2. the "PDF tests require system Pango" — ALREADY mocked at the
   seam (every ``generate_pdf`` caller patches
   ``render_to_string``; no test in the tree reaches
   ``HTML().write_pdf()`` — the definitive cross-check);

leaving the two REAL legs this sprint closes:

3. the THREE subprocess spawn sites hard-code
   ``apps/backend/.venv/bin/python``
   (``test_docker_backend_stack_p93/p94/p110``) — a fresh clone
   under ANY other interpreter layout raises FileNotFoundError.
   The fix: spawn through ``sys.executable`` (the interpreter
   already running the suite — the hermetic choice).
4. ``TESTING.md``'s Prerequisites section documents only the
   docker-compose db + the venv activation — it does NOT name
   Redis (11 rate-limit tests run vs skip-with-reason on its
   presence), the native-PG path (``docs/setup_pg_z.sh`` — the
   sandbox the suite actually runs in), or the ``--self-test``
   exit-2 degradation contract.

This file pins BOTH legs (the P102 doc-truth precedent: a test
that fails when the doc and the tree drift apart again).
"""

from __future__ import annotations

import subprocess  # noqa: S404 — the repo's own files, trusted
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
TESTS = BACKEND_ROOT / "tests"

# the three spawn sites (validated by grep this sprint)
SPAWN_SITES = (
    "tests/security/test_docker_backend_stack_p93.py",
    "tests/security/test_docker_backend_stack_p94.py",
    "tests/security/test_docker_backend_stack_p110.py",
)

RATE_LIMIT_SUITE = TESTS / "security" / "test_rate_limiting.py"
TESTING_MD = BACKEND_ROOT / "TESTING.md"
HEALTH_CHECK = BACKEND_ROOT / "tests" / "check_docker_health.py"


# ---------------------------------------------------------------------------
# 1. the spawn sites: sys.executable, never the .venv layout
# ---------------------------------------------------------------------------


class TestSpawnSitesAreInterpreterHermetic:
    def test_every_spawn_site_uses_sys_executable(self) -> None:
        """The three health-check spawn sites must spawn through
        ``sys.executable`` — the interpreter already running the
        suite — so a fresh clone under any venv name (or a system
        or container Python) works identically."""
        for rel in SPAWN_SITES:
            text = (BACKEND_ROOT / rel).read_text()
            assert "sys.executable" in text, (
                f"{rel} must spawn helpers via sys.executable "
                "(the P115 hermeticity fix)"
            )

    def test_no_test_spawns_the_venv_python(self) -> None:
        """The ``.venv/bin/python`` spawn assumption is GONE from
        the tree — the drift-breaker (a re-added hardcoded path
        fails here, not on some future fresh clone). The pin
        targets the SPAWN EXPRESSION (the path built for a
        subprocess argument), not mere mentions: a ``.venv``
        string in a .dockerignore needle list is CORRECT content,
        not a spawn."""
        offenders = []
        for py in TESTS.rglob("test_*.py"):
            if py.is_dir() or py.name == Path(__file__).name:
                # this file's OWN assertion text contains the literals —
                # the pin, not an offender
                continue
            text = py.read_text()
            # the spawn shape: the venv path EXPRESSION handed to a
            # subprocess — the one-true non-hermetic seam
            if '".venv" / "bin" / "python"' in text or (
                ".venv/bin/python" in text and "subprocess" in text
            ):
                offenders.append(py.relative_to(BACKEND_ROOT))
        assert not offenders, (
            f"hardcoded .venv python spawns remain: {offenders}"
        )

    def test_the_health_check_self_test_runs_under_sys_executable(self) -> None:
        """The live proof: the health check's pure-logic --self-test
        passes when spawned through THIS interpreter — the exact
        path the three spawn sites now take."""
        proc = subprocess.run(  # noqa: S603 — the repo's own file
            [sys.executable, str(HEALTH_CHECK), "--self-test"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, (
            f"--self-test under sys.executable must exit 0 — "
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )


# ---------------------------------------------------------------------------
# 2. the P66 Redis leg + the Pango leg (already done — pinned so
#    they never regress)
# ---------------------------------------------------------------------------


class TestTheAlreadyRemediatedLegs:
    def test_the_rate_limit_guard_and_its_reason_exist(self) -> None:
        """The P66 contract: the live-Redis suite skips WITH A
        REASON when the cache is unreachable — never a traceback."""
        text = RATE_LIMIT_SUITE.read_text()
        assert "_redis_cache_available" in text, (
            "the P66 availability guard is gone from the rate-limit suite"
        )
        assert "Redis unreachable" in text, (
            "the P66 skip-reason string is gone (the doctrine: skip WITH a reason)"
        )

    def test_no_test_reaches_the_pango_layer(self) -> None:
        """The mock-at-the-seam doctrine: no test in the tree calls
        WeasyPrint's ``HTML(...).write_pdf(...)`` directly — every
        PDF assertion patches at ``render_to_string`` or renders the
        template string. System Pango is therefore NEVER a test
        prerequisite."""
        offenders = []
        for py in TESTS.rglob("test_*.py"):
            if py.is_dir() or py.name == Path(__file__).name:
                # this file's OWN assertion text contains the literal —
                # the pin, not an offender
                continue
            if "write_pdf(" in py.read_text():
                offenders.append(py.relative_to(BACKEND_ROOT))
        assert not offenders, (
            f"tests reaching the Pango layer directly: {offenders} — "
            "patch at render_to_string instead (the seam doctrine)"
        )


# ---------------------------------------------------------------------------
# 3. the TESTING.md prerequisites truth (the doc-truth leg)
# ---------------------------------------------------------------------------


class TestTestingMdPrerequisitesAreTrue:
    def test_prerequisites_name_redis_and_its_skip_doctrine(self) -> None:
        """TESTING.md must tell the operator that 11 rate-limit
        tests need a live Redis and skip-with-reason without it —
        the audit's own remedy leg ("document prerequisites")."""
        text = TESTING_MD.read_text()
        assert "Redis" in text, (
            "TESTING.md's Prerequisites does not mention Redis — "
            "the 11 rate-limit tests run vs skip on its presence"
        )
        assert "skip" in text.lower(), (
            "TESTING.md must state the skip-with-reason doctrine "
            "for the Redis-gated tests"
        )

    def test_prerequisites_name_the_native_pg_path(self) -> None:
        """The suite runs against BOTH deployment shapes — the doc
        must name the native rootless-PG path (docs/setup_pg_z.sh),
        not only docker-compose."""
        text = TESTING_MD.read_text()
        assert "setup_pg_z.sh" in text, (
            "TESTING.md's Prerequisites must name the native-PG path "
            "(docs/setup_pg_z.sh) alongside docker-compose"
        )

    def test_prerequisites_state_the_self_test_degradation_contract(self) -> None:
        """The --self-test contract (exit 2 = SKIP without a Docker
        daemon, never a traceback) is the hermeticity backstop —
        the doc must state it so operators read skips as designed
        behavior, not breakage."""
        text = TESTING_MD.read_text()
        assert "--self-test" in text, (
            "TESTING.md must state the health check's --self-test "
            "degradation contract"
        )
