"""P98 contained-backend-stack gate — the AI-agent ergonomics additions.

P93/P94/P95 built and pinned the contained stack (db + both dev
databases + redis + api + the celery serving pair, the least-privilege
app role, loopback-only infrastructure ports, authenticated Redis, the
env-driven secrets). P98 completes the deployment story the user's
own instruction names — "a fully contained environment for the API
backend dev services that AI agents can interact with, with or without
the frontend web service":

- the orchestrator's ``seed`` subcommand — the canonical demo substrate
  bootstrapped through the published API port (idempotent HTTP; no
  host-side venv needed), the companion to ``up``/``smoke``;
- the orchestrator's ``manage`` subcommand — arbitrary manage.py
  commands inside the api container (the agents' Django interaction
  path);
- the api service's OWN compose healthcheck — ``up --wait`` now gates
  on the serving process answering ``/api/v1/health/`` (the DB ping
  included), not merely on the container running;
- beat's redis dependency — the scheduler dispatches through the
  broker, so a slow redis start raced its first dispatch cycle;
- the initdb test-database name is env-driven (``POSTGRES_TEST_DB``,
  default ``test_ledgersg_dev`` — the parity name the suite and the
  13 RLS tests expect);
- the health check's BOTH-DATABASES probe — the P62 doctrine asserted
  inside the db container (a broken initdb chain surfaces as an
  unhealthy stack instead of at the first pytest run).

Like the P93/P94/P95 gates, everything here is static/logic — no
daemon required (the live build-and-boot proof stays registered for a
Docker-equipped host).
"""

import re
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]

COMPOSE = BACKEND / "docker-compose.yml"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
    )
    return proc.stderr.strip()


def _bash_function_span(script: str, fn: str) -> str:
    """The lines of one bash function body (fn() { ... } — the brace
    sits alone on its own line in this script's style)."""
    lines = script.splitlines()
    start = next(
        (i for i, ln in enumerate(lines) if re.match(rf"^{re.escape(fn)}\(\) \{{\s*$", ln)),
        None,
    )
    if start is None:
        return ""
    end = len(lines)
    depth = 1
    for i in range(start + 1, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth <= 0:
            end = i + 1
            break
    return "\n".join(lines[start:end])


class TestDockerBackendStackP98:
    def test_orchestrator_gains_the_agent_ergonomics_pair(self) -> None:
        """`seed` bootstraps the canonical substrate through the published
        API port (the repo's own idempotent HTTP bootstrap); `manage`
        passes arbitrary manage.py commands into the api container."""
        script = ORCHESTRATOR.read_text()
        err = _bash_n(ORCHESTRATOR)
        assert not err, f"backend_api_service_docker.sh has a syntax error: {err}"
        assert "seed)" in script, "the seed subcommand must exist"
        assert "manage)" in script, "the manage subcommand must exist"

        seed_span = _bash_function_span(script, "stack_seed")
        assert "bootstrap_demo_substrate_session40.sh" in seed_span, (
            "seed must run the repo's own canonical substrate bootstrap"
        )
        # P106: the seed target routes through the env-driven API base
        # (LEDGERSG_API_URL, default the compose-published loopback port) —
        # the literal moved to the knob's default; the span names the base.
        assert "$API_BASE" in seed_span, (
            "seed bootstraps through the env-driven API base URL "
            "(default: the compose-published loopback port)"
        )
        assert "$SCRIPT_NAME up" in seed_span, (
            "seed must name the up precondition when the stack is down"
        )

        manage_span = _bash_function_span(script, "stack_manage")
        assert "docker exec" in manage_span and "manage.py" in manage_span, (
            "manage must exec manage.py inside the ledgersg_api container"
        )

        help_span = _bash_function_span(script, "show_help")
        assert "seed" in help_span and "manage" in help_span, (
            "the help text must teach both new commands"
        )
        assert "up && $SCRIPT_NAME seed && $SCRIPT_NAME smoke" in help_span, (
            "the turnkey AI-agent path must be documented in the help"
        )

    def test_compose_api_carries_a_real_healthcheck(self) -> None:
        """The api service's own healthcheck — `up --wait` gates on the
        serving process answering /api/v1/health/ (the pure-python
        probe; the slim image carries no curl)."""
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        api = compose["services"]["api"]
        hc = api.get("healthcheck")
        assert hc, "the api service must carry a healthcheck"
        test = hc["test"]
        flat = " ".join(str(part) for part in test)
        assert "urllib.request" in flat and "/api/v1/health/" in flat, (
            "the probe must hit the real health endpoint over HTTP"
        )
        assert "python" in flat, "the probe must be pure python (no curl in the slim image)"
        assert hc.get("start_period"), "a start period must let runserver boot first"

    def test_beat_waits_on_the_broker(self) -> None:
        """beat dispatches through the Redis broker — its depends_on must
        include redis (the P95 shape waited only on db)."""
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        beat_deps = compose["services"]["beat"]["depends_on"]
        assert "redis" in beat_deps, "beat must wait for the redis broker"

    def test_initdb_test_db_name_is_env_driven(self) -> None:
        """POSTGRES_TEST_DB overrides the test database name; the default
        keeps the parity name (test_ledgersg_dev) the suite and the 13
        RLS tests expect."""
        err = _bash_n(INITDB)
        assert not err, f"02-test-db.sh has a syntax error: {err}"
        text = INITDB.read_text()
        assert "POSTGRES_TEST_DB:-test_ledgersg_dev" in text, (
            "the test database name must default to test_ledgersg_dev via POSTGRES_TEST_DB"
        )
        assert "${TEST_DB}" in text, "the created + loaded database must use the variable"

    def test_health_check_asserts_both_databases(self) -> None:
        """The P62 both-databases doctrine, asserted inside the db
        container: both ledgersg_dev AND test_ledgersg_dev carry the
        SQL-First schema (39 domain objects — P101 added the two
        account-security token tables; P102 the consent_record table;
        P104 the breach_log table; P136 the MFA pair; P139 the
        webauthn pair; P141 repaired the container cluster's stale
        37/123 pair — the two-clusters drift the coherence gate now
        closes), and the self-test covers
        the failure shape (a wrong count fails the check naming it)."""
        text = HEALTH_CHECK.read_text()
        # P240 in-step: 43 -> 44 (the claim-then-verify UEN lifecycle
        # rung's core.uen_claim, v1.2.79)
        assert "DOMAIN_OBJECTS_SQL" in text and "EXPECTED_DOMAIN_OBJECTS = 48" in text, (
            "the both-databases probe must exist with the "
            "P91/P101/P102/P104/P136/P139/P141/P189/P197/P239/P240/P244/P249/P251 count (48)"
        )
        assert "ledgersg_dev" in text and "test_ledgersg_dev" in text
        proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
            [
                # P115/L-06: spawn through the interpreter already
                # running the suite (the .venv-layout assumption was
                # the non-hermetic seam).
                sys.executable,
                str(HEALTH_CHECK),
                "--self-test",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, (
            f"--self-test must pass with exit 0 — stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
        assert "both-databases probe" in proc.stdout, (
            "the self-test's PASS line must name the both-databases probe"
        )

    def test_daemonless_skip_contract_unchanged(self) -> None:
        """The P93/P94 exit contract survives the P98 additions: no daemon
        → the designed SKIP (exit 2), never a traceback."""
        proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
            [
                # P115/L-06: spawn through the interpreter already
                # running the suite (the .venv-layout assumption was
                # the non-hermetic seam).
                sys.executable,
                str(HEALTH_CHECK),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 2, (
            f"a daemonless environment must exit 2 — stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
        assert "SKIP" in proc.stdout
