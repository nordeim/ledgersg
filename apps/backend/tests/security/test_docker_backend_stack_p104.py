"""P104 contained-backend-stack gate — the agent-consumable completion.

The P98 gate built the turnkey *API* path (up/seed/smoke/manage). P104
completes the agent-consumable *verification* path this session's
operator instruction names — "a seamless containerized cloud
deployment for all the backend related services that AI agents can
interact with or without going through the frontend web service":

- the orchestrator's ``test`` subcommand — the contained pytest suite:
  a throw-away api container (``docker compose run --rm`` auto-starts
  db + redis), the dev dependency group installed in the throw-away
  layer (the lean production image stays dev-dep-free), and the two
  DB overrides that make it SAFE and CORRECT:
  ``DB_NAME="${POSTGRES_TEST_DB:-test_ledgersg_dev}"`` (the P62
  doctrine — the anchor's ledgersg_dev must NEVER be the pytest
  target; the P230 re-aim parameterised the literal — a renamed test
  DB now provisions db-side AND rides the suite) and
  ``DB_USER=ledgersg`` (the suite's own superuser posture — the app
  role force-RLSes every write);
- the orchestrator's ``shell`` subcommand — the interactive bash path
  into the running api container (the agent/operator troubleshooting
  seam), with the running-stack precondition named;
- the health check's expected domain-object count moves 34 → 35 (the
  v1.2.13 breach-log table; the version probe's drift detector rides
  the same constant).

Everything here is static/logic — no daemon required (the live
build-and-boot proof stays registered for a Docker-equipped host).
"""

import re
import subprocess
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]

ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
COMPOSE = BACKEND / "docker-compose.yml"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
    )
    return proc.stderr.strip()


def _bash_function_span(script: str, fn: str) -> str:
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


class TestDockerBackendStackP104:
    def test_orchestrator_gains_the_test_entry(self) -> None:
        """`test` runs the contained suite with the two DB overrides that
        make it safe (the test database, never the dev database) and
        correct (the superuser posture the suite itself runs under)."""
        script = ORCHESTRATOR.read_text()
        err = _bash_n(ORCHESTRATOR)
        assert not err, f"backend_api_service_docker.sh has a syntax error: {err}"
        assert "test)" in script, "the test subcommand must exist in the dispatcher"

        test_span = _bash_function_span(script, "stack_test")
        assert test_span, "the stack_test function must exist"
        # P230: the literal became the POSTGRES_TEST_DB-parameterised
        # form (one source of truth — the compose db env and the suite
        # both honour the override; the DEFAULT stays the P62 doctrine).
        assert 'DB_NAME="${POSTGRES_TEST_DB:-test_ledgersg_dev}"' in test_span, (
            "the P62 doctrine: the contained suite must target the "
            "POSTGRES_TEST_DB default test_ledgersg_dev, never the "
            "anchor's ledgersg_dev"
        )
        assert "DB_USER=ledgersg" in test_span, (
            "the suite's own posture: the superuser role (the app role force-RLSes every write)"
        )
        assert "compose_cmd run --rm" in test_span, (
            "the throw-away container (docker compose run --rm auto-starts db + redis)"
        )
        assert ".[dev]" in test_span, (
            "the dev group installs in the throw-away layer — the lean "
            "production image stays dev-dep-free"
        )
        assert "--reuse-db --no-migrations" in test_span, (
            "the Makefile's canonical invocation, verbatim"
        )

    def test_orchestrator_gains_the_shell_entry(self) -> None:
        """`shell` is the interactive bash path into the RUNNING api
        container, with the running-stack precondition named."""
        script = ORCHESTRATOR.read_text()
        assert "shell)" in script, "the shell subcommand must exist"

        shell_span = _bash_function_span(script, "stack_shell")
        assert shell_span, "the stack_shell function must exist"
        # P110 in-step: the exec routes through the TTY-aware
        # $DOCKER_TTY seam (an unconditioned -it refuses non-interactive
        # agents); the span must still carry the exec + the container.
        assert "docker exec $DOCKER_TTY" in shell_span, (
            "the exec into the running container (the P110 TTY-agnostic seam)"
        )
        assert "$SCRIPT_NAME up" in shell_span, (
            "the up precondition must be named when the stack is down"
        )

    def test_the_help_text_teaches_both_entries(self) -> None:
        script = ORCHESTRATOR.read_text()
        help_span = _bash_function_span(script, "show_help")
        assert "test" in help_span and "shell" in help_span, (
            "the help text must teach both new commands"
        )
        assert "$SCRIPT_NAME test" in help_span, "the turnkey path must name the contained gate"

    def test_the_health_check_counts_the_breach_log_table(self) -> None:
        """The v1.2.13 batch's own drift pin: EXPECTED_DOMAIN_OBJECTS
        moves 34 → 35 (the breach-log table), and the self-test's fake
        db answers in step (the version probe rides the same
        constant)."""
        text = HEALTH_CHECK.read_text()
        m = re.search(r"^EXPECTED_DOMAIN_OBJECTS = (\d+)$", text, re.M)
        # P136 in-step: 35 -> 37 (the MFA rung's two tables, v1.2.31)
        # P141 in-step: 37 -> 39 (the webauthn rung's two tables,
        # v1.2.33 — the container cluster's stale pair repaired)
        # P186 in-step: 39 -> 40 (the outbox rung's gst.reminder_delivery,
        # v1.2.52 — the FIRST new table since P139)
        # P197 in-step: 41 -> 42 (the generic email-outbox rung's
        # core.email_outbox, v1.2.56)
        # P207 in-step: the count HOLDS at 42 (the MFA-policy resolver
        # rung v1.2.62 — FUNCTION ONLY, the P134 role-rung precedent)
        # P239 in-step: 42 -> 43 (the settlement-allocation ledger rung's
        # gst.settlement_allocation, v1.2.78 — the FIRST new table since P197)
        # P240 in-step: 43 -> 44 (the claim-then-verify UEN lifecycle
        # rung's core.uen_claim, v1.2.79)
        # P251 in-step: 46 -> 48 (the P249 coverage rung + the P251
        # logout-scoping rung's core.session_revoke)
        assert m and m.group(1) == "48", (
            "the P251 logout-rung era holds the expected count at 48"
        )
        assert 'b"48\\n"' in text, "the self-test's fake db must answer 48 in step"
        assert "pdpa_breach_log" in text, "the count's own comment names the P104 table"

    def test_the_initdb_chain_still_provisions_both_databases(self) -> None:
        """02-test-db.sh is the contained suite's substrate — the test
        entry's database exists because of this chain (unchanged this
        sprint; pinned as the consumer contract)."""
        text = INITDB.read_text()
        assert "test_ledgersg_dev" in text
        assert "POSTGRES_TEST_DB" in text, "the env-driven test database name (P98)"

    def test_the_compose_stack_serves_the_agent_purpose_unchanged(self) -> None:
        """The five-service contained backend (db + redis + api + the
        celery serving pair; frontend apps/web deliberately excluded)
        is the P98 shape — P104 adds no services, only the verification
        entries above."""
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        services = set(compose["services"].keys())
        assert services == {"db", "redis", "api", "celery", "beat"}, (
            "the contained backend service set is unchanged (no web)"
        )
