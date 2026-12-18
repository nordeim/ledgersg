"""P106 — the contained backend stack's CLOUD-completion gate.

The P104 gate pinned the agent-consumable verification path (`test` +
`shell`). The P106 operator register completes the CLOUD half of the
same instruction — "a seamless containerized cloud deployment for all
the backend related services that AI agents can interact with or
without going through the frontend web service":

- **E1 (audit 1's L-04)**: the api port binds LOOPBACK by default with
  an overridable bind host — ``${LEDGERSG_DOCKER_API_BIND:-127.0.0.1}:
  8000:8000`` — the pre-P106 shape published :8000 on every interface
  while db/redis were loopback-only. A cloud host sets the knob to
  ``0.0.0.0`` deliberately.
- **E2**: the orchestrator's API URL is env-driven
  (``LEDGERSG_API_URL``, default the local stack) so `seed`/`smoke`/
  `health` drive the PUBLISHED endpoint — an off-host agent operates a
  cloud stack without editing the script.
- **E3**: the health check proves the SERVING posture inside the
  stack: the db container's ``ledgersg_app`` role connects and is NOT a
  superuser (FORCE RLS applies — the RLS-proving environment), and the
  both-databases probe pins the policy count alongside the object
  count.
- **E4**: the initdb chain echoes the POLICY count next to the schema
  version (the stale-volume drift visibility).

Everything here is static/logic — no daemon required (the live build
proof stays registered for a Docker-equipped host; this sandbox has
no daemon).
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


class TestDockerCloudStackP106:
    def test_the_api_port_binds_loopback_by_default(self) -> None:
        """L-04: the published api port defaults to 127.0.0.1 with an
        overridable bind host for the cloud deployment."""
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        ports = compose["services"]["api"]["ports"]
        entry = str(ports[0]).strip()
        assert entry == "${LEDGERSG_DOCKER_API_BIND:-127.0.0.1}:8000:8000", (
            f"the api port must bind loopback by default with the cloud knob (got {entry!r})"
        )

    def test_the_compose_service_set_is_unchanged(self) -> None:
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        services = set(compose["services"].keys())
        assert services == {"db", "redis", "api", "celery", "beat"}, (
            "the contained backend service set is unchanged (apps/web stays native)"
        )

    def test_db_and_redis_remain_loopback_only(self) -> None:
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        for svc in ("db", "redis"):
            ports = compose["services"][svc]["ports"]
            # P119: the knob shape "${VAR:-IP}:host:container" resolves
            # to its DEFAULT bind — the loopback (a bare `up` publishes
            # exactly the P95 loopback shape; the knob is the deliberate
            # cloud opt-in, never the default)
            for p in ports:
                resolved = re.sub(r"^\$\{[A-Z_]+:-([^}]+)\}", r"\1", str(p))
                assert resolved.startswith("127.0.0.1:"), (
                    f"{svc} stays loopback-only (infrastructure plumbing, not a served surface)"
                )

    def test_the_orchestrator_api_url_is_env_driven(self) -> None:
        """E2: seed/smoke/health drive LEDGERSG_API_URL, not a hardwired
        loopback literal — the off-host/cloud operator seam."""
        script = ORCHESTRATOR.read_text()
        err = _bash_n(ORCHESTRATOR)
        assert not err, f"backend_api_service_docker.sh has a syntax error: {err}"

        assert "LEDGERSG_API_URL" in script and "127.0.0.1:8000" in script, (
            "the API URL knob exists with the local default"
        )
        for fn in ("run_smoke", "stack_seed"):
            span = _bash_function_span(script, fn)
            assert span, f"the {fn} function must exist"
            assert ("$API_BASE" in span) or ("$API_URL" in span) or ("$SMOKE_LOGIN_URL" in span), (
                f"{fn} must route through the env-driven API base URL"
            )

    def test_the_health_check_proves_the_app_role_serving_posture(self) -> None:
        """E3: the stack proves its own least-privilege posture — the
        ledgersg_app role connects inside the db container and is not a
        superuser (FORCE RLS applies)."""
        text = HEALTH_CHECK.read_text()
        assert "ledgersg_app" in text, "the serving-role probe must exist"
        assert "rolsuper" in text, "the superuser refusal is asserted in-container"

    def test_the_health_check_pins_the_policy_count(self) -> None:
        """E3b: the both-databases probe pins the policies next to the
        domain objects (the drift pair)."""
        text = HEALTH_CHECK.read_text()
        m = re.search(r"^EXPECTED_POLICIES = (\d+)$", text, re.M)
        # P136 in-step: 117 -> 123 (the MFA rung's six policies, v1.2.31)
        # P141 in-step: 123 -> 129 (the webauthn rung's six policies,
        # v1.2.33 — the container cluster's stale pair repaired)
        # P197 in-step: 137 -> 141 (the email-outbox rung's four policies)
        # P240 in-step: 144 -> 147 (the claim-then-verify rung's THREE policies)
        # P241 in-step: 147 -> 150 (the sole-filer break-glass rung's THREE policies)
        # P244 in-step: 150 -> 151 (the schema-rung ledger's ONE policy)
        # P251 in-step: 151 -> 157 (the P249 coverage rung's THREE + the
        # P251 logout-scoping rung's THREE §17b policies)
        assert m and m.group(1) == "157", "the policy-count pin rides the both-databases probe"

    def test_the_initdb_echoes_the_policy_count(self) -> None:
        """E4: the stale-volume drift echo names the policy count."""
        text = INITDB.read_text()
        assert "pg_policies" in text, (
            "the initdb echo must carry the live policy count (drift visibility)"
        )
