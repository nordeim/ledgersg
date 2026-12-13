"""P119 — the Docker cloud-ergonomics batch.

This session's audit of the four backend-Docker files found a real bug:
``backend_api_service_docker.sh``'s ``shell`` and ``version`` entries
reference ``$API_CONTAINER`` / ``$DB_CONTAINER`` **which are never
defined** — under ``set -euo pipefail`` both entries die with "unbound
variable" on any daemon-equipped host. The standing ``bash -n`` gate
cannot see the class (it is a syntax check, not a name-resolution
check).

The batch: the two constants defined (the bug), the cloud bind knob trio
(API from P106 joined by DB + Redis — a cloud host deliberately
publishes the backend services to the interfaces AI agents operate
from, loopback-only by default), the machine-readable ``--json`` health
output for agent consumption, and this standing gate so the class cannot
return.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
COMPOSE = BACKEND / "docker-compose.yml"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"


def _orchestrator() -> str:
    return ORCHESTRATOR.read_text()


class TestOrchestratorCloudErgonomicsP119:
    def test_the_container_name_constants_are_defined(self) -> None:
        """The unbound-variable bug: ``$API_CONTAINER`` / ``$DB_CONTAINER``
        were referenced (shell, version) but never defined — both entries
        died with "unbound variable" under ``set -u`` on any daemon host."""
        text = _orchestrator()
        for name in ("API_CONTAINER", "DB_CONTAINER"):
            defined = re.search(rf"^\s*{name}=", text, re.MULTILINE)
            referenced = re.search(rf"\${name}\b|\${{{name}}}", text)
            assert referenced, f"{name} is expected to be referenced in the orchestrator"
            assert defined, (
                f"{name} is referenced but never defined — the shell/version "
                "entries die with 'unbound variable' under set -u (the P119 bug)"
            )

    def test_every_referenced_variable_is_defined_or_defaulted(self) -> None:
        """The class-level census: every bare ``$VAR`` reference in the
        orchestrator must be defined in the file (``VAR=``), and every
        brace reference must carry a default or guard (``${VAR:-…}`` /
        ``${VAR:?…}``) or be defined. Positionals ($1/$@/$*) are exempt."""
        text = _orchestrator()
        # definitions include function-local scope (``local VAR=``)
        defined = set(
            re.findall(
                r"^\s*(?:local\s+)?([A-Za-z_][A-Za-z0-9_]*)=", text, re.MULTILINE
            )
        )
        exempt = {"1", "2", "3", "@", "*", "#", "0", "DOCKER_TTY"}
        # bare $VAR references
        for name in re.findall(r"(?<![A-Za-z0-9_}])\$([A-Za-z_][A-Za-z0-9_]*)", text):
            assert name in defined | exempt, (
                f"${name} is referenced but neither defined in the orchestrator "
                "nor exempt — an unbound-variable crash under set -u"
            )
        # brace references without a default/guard must be defined too
        for name in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", text):
            if re.search(rf"\$\{{{name}(:-|:|\?)", text):
                continue  # carries a default or a required-guard
            assert name in defined, (
                f"${{{name}}} is referenced without a default and is not defined "
                "in the orchestrator — an unbound-variable crash under set -u"
            )

    def test_bash_n_stays_clean(self) -> None:
        """The standing syntax gate (kept from the P93/P94 class)."""
        result = subprocess.run(  # noqa: S603 — constant args: the repo's own orchestrator
            ["bash", "-n", str(ORCHESTRATOR)],  # noqa: S607 — bash from PATH, the repo's own file
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"bash -n failed: {result.stderr}"

    def test_the_help_names_the_cloud_bind_knobs(self) -> None:
        """The cloud-deployment path stays documented at the point of
        use: the help text names all three bind knobs."""
        text = _orchestrator()
        for knob in (
            "LEDGERSG_DOCKER_API_BIND",
            "LEDGERSG_DOCKER_DB_BIND",
            "LEDGERSG_DOCKER_REDIS_BIND",
        ):
            assert knob in text, f"the orchestrator help must name {knob}"


class TestComposeBindKnobsP119:
    def test_the_three_backend_services_carry_bind_knobs(self) -> None:
        """API (P106) is joined by the DB and Redis bind knobs — a cloud
        host deliberately publishes the backend services for AI agents,
        while the default stays loopback-only (the P95/A05 posture)."""
        text = COMPOSE.read_text()
        for service, knob in (
            ("db", "LEDGERSG_DOCKER_DB_BIND"),
            ("redis", "LEDGERSG_DOCKER_REDIS_BIND"),
            ("api", "LEDGERSG_DOCKER_API_BIND"),
        ):
            pattern = rf'"\$\{{{knob}:-127\.0\.0\.1\}}:[0-9]+:[0-9]+"'
            assert re.search(pattern, text), (
                f"the {service} service's port publish must carry the "
                f"{knob} knob defaulting to 127.0.0.1 (loopback-only by "
                "default, cloud-publishable deliberately)"
            )

    def test_the_default_is_loopback_only(self) -> None:
        """Every published port defaults to 127.0.0.1 (no bare
        ``"5432:5432"`` publish that binds every interface)."""
        text = COMPOSE.read_text()
        for publish in re.findall(r"-\s*\"([^\"]+:\d+:\d+)\"", text):
            # the literal below is a PATTERN the compose must never bind,
            # not a bind itself (S104)
            assert not publish.startswith("0.0.0.0"), (  # noqa: S104 — the audited anti-pattern
                f"the compose publishes {publish} on every interface by default"
            )
            assert re.match(
                r"\$\{LEDGERSG_DOCKER_[A-Z_]+:-127\.0\.0\.1\}", publish
            ) or publish.startswith("127.0.0.1"), (
                f"the publish {publish} must be knob-driven or loopback-only"
            )


class TestHealthCheckJsonP119:
    def test_the_json_flag_exists(self) -> None:
        """``--json`` ships (the AI-agent contract: machine-readable
        health without scraping the human output)."""
        text = HEALTH_CHECK.read_text()
        assert '"--json"' in text, "check_docker_health.py must carry the --json flag"
        assert "import json" in text, "the JSON output needs the json module"

    def test_the_json_output_is_valid_and_complete(self) -> None:
        """The --json shape: an object with per-check rows and the exit
        code — parseable by an agent with json.loads."""
        result = subprocess.run(  # noqa: S603 — constant args: sys.executable + the repo's own health check
            [
                sys.executable,
                str(HEALTH_CHECK),
                "--json",
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert result.returncode in (0, 1, 2), (
            f"the exit contract is 0/1/2 (got {result.returncode}): {result.stderr[-300:]}"
        )
        payload = json.loads(result.stdout)
        assert "exit_code" in payload, "the JSON payload carries the exit code"
        assert isinstance(payload.get("results"), list) and payload["results"], (
            "the JSON payload carries the per-check rows"
        )
        for row in payload["results"]:
            assert set(row) >= {"name", "ok", "detail"}, (
                f"each row carries name/ok/detail (got {sorted(row)})"
            )

    def test_the_self_test_covers_the_json_shape(self) -> None:
        """The deterministic self-test (no daemon) covers the JSON
        serialization path — the P93/P94 gate keeps asserting it."""
        text = HEALTH_CHECK.read_text()
        assert "report_to_json" in text, (
            "the JSON shape must live in a helper the self-test can "
            "exercise without a daemon"
        )
