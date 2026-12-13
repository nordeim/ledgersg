"""P95 contained-backend-stack gates — the least-privilege stack.

P93 built the contained backend (db + both dev databases + redis + api +
celery worker); P94 completed the serving pair (beat), the env anchor,
the restart policies and the orchestrator's agent ergonomics. P95
answers the 2026-12-05 independent audits (finding A05, L-01 and this
session's own beat discovery):

* the stack SERVES as the least-privilege application role
  (``ledgersg_app``, §15) — never the ``POSTGRES_USER`` superuser, for
  whom FORCE RLS is inert (A05's headline: the contained environment
  must actually prove the RLS boundary it exists to carry);
* the infrastructure ports (5432/6379) publish on loopback only — the
  API's 8000 stays the served surface (A05);
* Redis requires authentication (A05);
* ``DEBUG`` defaults to off and ``SECRET_KEY`` is env-required — no
  insecure literal anywhere in the file (A05);
* the images are digest-pinned (the L-01 supply-chain class);
* the P94 beat container finds its tables: schema §15c provisions the
  ``django_celery_beat`` tables (v1.2.5 deliberately omitted them —
  "no beat in the documented runtime" — a decision P94's compose
  outran; the DatabaseScheduler reads its models at boot) and
  ``docker-initdb/03-app-role.sh`` sets the app-role password from the
  environment (cluster-wide, both databases).

Like the P93/P94 gates, everything here is static/logic — no daemon
required (the sandbox, like many CI lanes, has none; the live
build-and-boot proof is registered for a Docker-equipped host per the
P11/P93/P94 precedent).
"""

import re
import subprocess
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]

COMPOSE = BACKEND / "docker-compose.yml"
SCHEMA = BACKEND / "database_schema.sql"
INITDB_APP_ROLE = BACKEND / "docker-initdb" / "03-app-role.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"

# P95: the app-role serving switch (the superuser never serves).
APP_ROLE = "ledgersg_app"


def _load_compose():
    import yaml

    return yaml.safe_load(COMPOSE.read_text())


def _service_span(raw: str, service: str) -> str:
    """The raw YAML lines of one top-level service block (2-space key)."""
    lines = raw.splitlines()
    start = next(
        (i for i, ln in enumerate(lines) if re.match(rf"^  {re.escape(service)}:\s*$", ln)),
        None,
    )
    if start is None:
        return ""
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if re.match(r"^  \S", lines[i]):
            end = i
            break
    return "\n".join(lines[start:end])


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
    )
    return proc.stderr.strip()


class TestDockerBackendStackP95:
    def test_compose_serves_as_the_least_privilege_app_role(self) -> None:
        """The api/celery/beat services connect as ``ledgersg_app`` —
        the §15 least-privilege role — never the ``POSTGRES_USER``
        superuser (FORCE RLS is inert for superusers; the contained
        stack is the RLS-proving environment)."""
        compose = _load_compose()
        raw = COMPOSE.read_text()
        for service in ("api", "celery", "beat"):
            env = compose["services"][service]["environment"]
            assert env["DB_USER"] == APP_ROLE, (
                f"the {service} service must serve as {APP_ROLE} — got "
                f"{env.get('DB_USER')} (the A05 finding: a superuser "
                f"DB_USER makes every FORCE RLS policy inert inside the "
                f"contained stack)"
            )
            # the password is env-sourced, never a file literal
            assert "${" in str(env["DB_PASSWORD"]), (
                f"the {service} DB_PASSWORD must come from the environment, not a compose literal"
            )
        # the db service provisions the app-role password from the
        # environment (the §15 parity default, overridable)
        db_env = compose["services"]["db"]["environment"]
        assert "POSTGRES_APP_PASSWORD" in db_env, (
            "the db service must carry POSTGRES_APP_PASSWORD so "
            "03-app-role.sh can set the serving role's password on "
            "first boot"
        )
        # no superuser credential literal in any service block
        for service in ("api", "celery", "beat"):
            span = _service_span(raw, service)
            assert "DB_USER: ledgersg" not in span.replace(f"DB_USER: {APP_ROLE}", ""), (
                "no service may hardcode the superuser role"
            )
            assert "ledgersg_secret_to_change" not in span, (
                f"the {service} block must not carry the superuser literal"
            )

    def test_compose_publishes_infrastructure_ports_on_loopback_only(self) -> None:
        """5432 and 6379 bind to 127.0.0.1 — the database and Redis are
        host-local infrastructure; only the API's 8000 is the served
        surface (A05: the old shape exposed both on all interfaces)."""
        compose = _load_compose()
        db_ports = compose["services"]["db"]["ports"]
        redis_ports = compose["services"]["redis"]["ports"]
        for ports, name in ((db_ports, "db"), (redis_ports, "redis")):
            for mapping in ports:
                # "127.0.0.1:5432:5432" (ip:host:container) or
                # "5432:5432" (host:container — NOT loopback-bound) or
                # P119: "${LEDGERSG_DOCKER_*_BIND:-127.0.0.1}:5432:5432"
                # (the knob shape — the DEFAULT bind is the loopback;
                # the knob resolves here to what a bare `up` publishes)
                knob = re.match(r"\$\{[A-Z_]+:-([^}]+)\}", mapping)
                if knob:
                    mapping = knob.group(1) + mapping[mapping.index("}") + 1:]
                parts = mapping.split(":")
                if len(parts) == 3:
                    bind_ip, container = parts[0], parts[2]
                else:
                    bind_ip, container = "ALL-INTERFACES", parts[1]
                assert bind_ip == "127.0.0.1", (
                    f"the {name} port {mapping} must bind loopback-only "
                    f"(infrastructure is not a served surface)"
                )
                assert container in ("5432", "6379")
        # the API keeps its served port
        api_ports = compose["services"]["api"]["ports"]
        assert any(p.endswith("8000") or p == "8000:8000" for p in api_ports), (
            "the api port 8000 stays the served surface"
        )

    def test_redis_requires_authentication(self) -> None:
        """Redis runs with --requirepass, REDIS_URL carries the
        password, and the compose healthcheck authenticates (A05: the
        old shape was an unauthenticated open port)."""
        compose = _load_compose()
        redis = compose["services"]["redis"]
        command = str(redis.get("command", ""))
        assert "--requirepass" in command, (
            "the redis service must require a password (--requirepass ${REDIS_PASSWORD})"
        )
        health = str(redis["healthcheck"]["test"])
        assert "-a" in health, "the redis healthcheck must authenticate (redis-cli -a … ping)"
        env = compose["services"]["api"]["environment"]
        redis_url = str(env["REDIS_URL"])
        assert "redis://:" in redis_url or "${REDIS_PASSWORD}" in redis_url, (
            "REDIS_URL must carry the redis password for the api service"
        )

    def test_secrets_and_debug_are_env_driven(self) -> None:
        """DEBUG defaults to off and SECRET_KEY is env-required — the
        compose carries no insecure literal (A05: the P94 anchor shipped
        DEBUG='true' + a hardcoded development SECRET_KEY)."""
        raw = COMPOSE.read_text()
        debug_default = re.search(r'DEBUG:\s*"\$\{[^:]*:-(false|true)\}"', raw)
        assert debug_default is not None and debug_default.group(1) == "false", (
            "DEBUG must be env-driven defaulting to 'false'"
        )
        assert re.search(r'SECRET_KEY:\s*"\$\{[^:]+:\?', raw), (
            "SECRET_KEY must be env-required (the ${VAR:?…} shape) — no compose literal"
        )
        assert "django-insecure" not in raw, (
            "the insecure SECRET_KEY literal must not exist in the compose"
        )

    def test_images_are_digest_pinned(self) -> None:
        """Every base image reference carries a sha256 digest — the
        L-01 supply-chain class (a floating tag can be republished under
        the same name with different content)."""
        compose = _load_compose()
        refs = [
            compose["services"]["db"]["image"],
            compose["services"]["redis"]["image"],
        ]
        dockerfile = (BACKEND / "Dockerfile").read_text()
        from_refs = re.findall(r"^FROM\s+(\S+)", dockerfile, re.MULTILINE)
        for ref in refs + from_refs:
            assert "@sha256:" in ref, f"image reference {ref!r} must be digest-pinned"

    def test_beat_tables_provisioned_and_app_role_script(self) -> None:
        """The P94 beat container finds its tables: §15c creates the
        django_celery_beat tables (granted to the app role) — the
        DatabaseScheduler reads its models at boot, and v1.2.5 omitted
        them; 03-app-role.sh sets the serving role's password from the
        environment (cluster-wide)."""
        schema = SCHEMA.read_text()
        for table in (
            "django_celery_beat_periodictask",
            "django_celery_beat_crontabschedule",
            "django_celery_beat_intervalschedule",
            "django_celery_beat_solarschedule",
            "django_celery_beat_clockedschedule",
        ):
            assert table in schema, (
                f"§15c must create {table} — the beat container's "
                f"DatabaseScheduler reads it at boot (this session's "
                f"beat-crash-loop finding)"
            )
        # the beat tables are granted to the serving role
        assert re.search(r"GRANT[^;]*django_celery_beat[^;]*ledgersg_app", schema, re.DOTALL), (
            "the beat tables must be granted to ledgersg_app"
        )
        assert INITDB_APP_ROLE.exists(), (
            "docker-initdb/03-app-role.sh must exist (the app-role "
            "password provisioning on first boot)"
        )
        script = INITDB_APP_ROLE.read_text()
        assert "POSTGRES_APP_PASSWORD" in script, "03-app-role.sh must read POSTGRES_APP_PASSWORD"
        assert "ledgersg_app" in script and "ALTER ROLE" in script, (
            "03-app-role.sh must set the ledgersg_app password"
        )
        assert _bash_n(INITDB_APP_ROLE) == "", "03-app-role.sh must parse"
        assert _bash_n(ORCHESTRATOR) == "", "the orchestrator must parse"
