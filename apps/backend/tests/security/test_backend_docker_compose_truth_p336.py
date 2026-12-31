"""P336/F5 — the backend Docker compose TRUTH gate.

``apps/backend/docker-compose.yml`` is the contained backend-services
environment (PostgreSQL with BOTH dev databases, Redis, the API and the
celery serving pair — no frontend, by design). Fifteen earlier gates read
this file, but each pins the slice its own sprint landed; none pins the
shape as a whole, so a later edit can satisfy every one of them and still
leave the stack subtly wrong. This gate reads the compose with PyYAML and
pins the contract the other gates assume:

* the service set — exactly the contained backend, nothing from
  ``apps/web``;
* the db service — the PG 17 family, both databases, the role and
  password conventions, the ordered initdb chain, the marker-gated
  healthcheck;
* the redis service — 7.x, password-protected, pinged by its healthcheck;
* the api (and the serving pair that shares its env anchor) — the
  ``config.settings.service`` profile, the least-privilege db contract,
  ``service_healthy`` dependencies, the repo's health endpoint;
* the boot ORDER — the schema lands in both databases before the marker
  that lets the api start;
* the pytest contract — the provisioned test database is the one
  ``config/settings/testing.py`` targets, under ``--reuse-db
  --no-migrations``.

Static by construction: no Docker daemon is required (the authoring
sandbox has none), so the live build-and-boot proof stays registered for
a Docker-equipped host, as for every gate in this family.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

BACKEND = Path(__file__).resolve().parents[2]
COMPOSE = BACKEND / "docker-compose.yml"
INITDB_TEST_DB = BACKEND / "docker-initdb" / "02-test-db.sh"
INITDB_APP_ROLE = BACKEND / "docker-initdb" / "03-app-role.sh"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
TESTING_SETTINGS = BACKEND / "config" / "settings" / "testing.py"
PYTEST_INI = BACKEND / "pytest.ini"
SERVICE_SETTINGS = BACKEND / "config" / "settings" / "service.py"

# The contained backend: the three infrastructure/serving services plus
# the celery pair that shares the api's env anchor (P94).
CONTAINED_SERVICES = frozenset({"db", "redis", "api", "celery", "beat"})
APP_SERVICES = ("api", "celery", "beat")
INFRA_SERVICES = ("db", "redis")
# P336/F5: the Docker/script API entrypoint profile (the P336 plan's own
# term). The anchor named config.settings.development before this wave —
# that profile pins DEBUG on and signs every JWT with a repo-public
# throwaway key, whatever the compose's DEBUG/SECRET_KEY knobs said.
SERVING_PROFILE = "config.settings.service"
DEV_DATABASE = "ledgersg_dev"
TEST_DATABASE = "test_ledgersg_dev"
INITDB_DIR = "/docker-entrypoint-initdb.d/"
# The first-boot chain, in execution order: the dev database's schema,
# the pytest database, then the serving password + the completion marker.
INITDB_CHAIN = ("01-schema.sql", "02-test-db.sh", "03-app-role.sh")
INIT_MARKER = ".ledgersg-init-complete"
HEALTH_ENDPOINT = "/api/v1/health/"


def _compose() -> dict[str, Any]:
    loaded: dict[str, Any] = yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))
    return loaded


def _service(name: str) -> dict[str, Any]:
    services: dict[str, Any] = _compose()["services"]
    service: dict[str, Any] = services[name]
    return service


def _env(name: str) -> dict[str, Any]:
    environment: dict[str, Any] = _service(name)["environment"]
    return environment


def _healthcheck_test(name: str) -> str:
    """The healthcheck command as one string (``CMD-SHELL`` carries one
    string, ``CMD`` an argv list)."""
    test: Any = _service(name)["healthcheck"]["test"]
    if isinstance(test, list):
        return " ".join(str(part) for part in test[1:])
    return str(test)


def _requires(value: str, variable: str) -> bool:
    """True when ``value`` is compose's REQUIRED interpolation
    ``${VAR:?…}`` — ``up`` fails fast when VAR is unset or empty."""
    pattern = r"\$\{" + re.escape(variable) + r":\?[^}]*\}"
    return re.fullmatch(pattern, value) is not None


def _default(value: str, variable: str) -> str | None:
    """The compose DEFAULT interpolation ``${VAR:-default}`` → the
    default; None for any other shape."""
    match = re.fullmatch(r"\$\{" + re.escape(variable) + r":-([^}]*)\}", value)
    return match.group(1) if match else None


def _initdb_mounts() -> list[tuple[str, str, str]]:
    """The db service's initdb mounts as (source, target, mode), in
    compose order."""
    mounts: list[tuple[str, str, str]] = []
    volumes: Any = _service("db")["volumes"]
    for volume in volumes:
        source, target, *rest = str(volume).split(":")
        if target.startswith(INITDB_DIR):
            mounts.append((source, target, rest[0] if rest else ""))
    return mounts


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.stderr.strip()


def _testing_default_test_db() -> str:
    """The test database config/settings/testing.py targets when the
    environment is silent — read from the file, never re-declared."""
    match = re.search(
        r'os\.environ\.get\("DB_NAME",\s*"([^"]+)"\)',
        TESTING_SETTINGS.read_text(encoding="utf-8"),
    )
    assert match, "testing.py must keep its env-only DB_NAME read with a default"
    return match.group(1)


class TestTheServiceSetP336:
    def test_the_stack_is_exactly_the_contained_backend(self) -> None:
        """db + redis + api + the celery pair — and no web/frontend
        service: apps/web is excluded by design."""
        services = set(_compose()["services"])
        assert services == set(CONTAINED_SERVICES), (
            f"the contained backend is {sorted(CONTAINED_SERVICES)} — got "
            f"{sorted(services)}"
        )
        assert not services & {"web", "frontend", "next", "node"}, (
            "no web/frontend service belongs in the backend stack"
        )

    def test_nothing_builds_or_mounts_apps_web(self) -> None:
        """The exclusion is structural: no build context and no volume
        reaches apps/web, whatever a service is named."""
        for name in sorted(CONTAINED_SERVICES):
            service = _service(name)
            build: Any = service.get("build")
            if isinstance(build, dict):
                assert "apps/web" not in str(build.get("context", "")), (
                    f"{name} must not build from apps/web"
                )
            volumes: Any = service.get("volumes", [])
            for volume in volumes:
                assert "apps/web" not in str(volume) and "../web" not in str(volume), (
                    f"{name} must not mount the frontend tree ({volume})"
                )

    def test_every_app_service_builds_the_backend_image(self) -> None:
        """api/celery/beat share ONE build anchor rooted at apps/backend
        (the repo's Dockerfile) — the image is the backend API."""
        builds = []
        for name in APP_SERVICES:
            build: Any = _service(name)["build"]
            assert isinstance(build, dict), f"{name} must be built, not pulled"
            builds.append((str(build.get("context")), str(build.get("dockerfile"))))
        assert builds == [(".", "Dockerfile")] * len(APP_SERVICES), (
            "the serving trio must share the backend build anchor"
        )


class TestThePostgresServiceP336:
    def test_pg17_family_and_digest_pinned(self) -> None:
        """postgres 17 — the repo's PG 17 family (the dev sandbox and the
        z-sandbox mirror; CI's PG 16 lane loads the same schema file) —
        and digest-pinned, never a floating tag."""
        image = str(_service("db")["image"])
        assert image.startswith("postgres:17"), image
        assert "@sha256:" in image, "the db image must be digest-pinned"

    def test_both_databases_and_the_role_conventions(self) -> None:
        """POSTGRES_DB is the dev database the schema file loads into;
        the superuser is the documented ``ledgersg`` role; every password
        is REQUIRED from the environment (no compose literal); the pytest
        database's name defaults to the parity name."""
        env = _env("db")
        assert env["POSTGRES_DB"] == DEV_DATABASE
        assert env["POSTGRES_USER"] == "ledgersg"
        assert _requires(str(env["POSTGRES_PASSWORD"]), "LEDGERSG_DOCKER_DB_PASSWORD")
        assert _requires(
            str(env["POSTGRES_APP_PASSWORD"]), "LEDGERSG_DOCKER_APP_PASSWORD"
        ), "the ledgersg_app serving password must be env-required"
        assert _default(str(env["POSTGRES_TEST_DB"]), "POSTGRES_TEST_DB") == TEST_DATABASE

    def test_the_initdb_chain_loads_the_schema_into_both_databases_in_order(
        self,
    ) -> None:
        """Three read-only mounts into /docker-entrypoint-initdb.d/, in
        execution order: the schema file (→ ledgersg_dev), the test-db
        bootstrap (→ test_ledgersg_dev), the app-role step (the serving
        password + the completion marker)."""
        mounts = _initdb_mounts()
        targets = tuple(target.removeprefix(INITDB_DIR) for _, target, _ in mounts)
        assert targets == INITDB_CHAIN, f"initdb chain is {targets}"
        sources = {target.removeprefix(INITDB_DIR): source for source, target, _ in mounts}
        assert sources["01-schema.sql"] == "./database_schema.sql", (
            "database_schema.sql is the SQL-First source of truth"
        )
        assert sources["02-test-db.sh"] == "./docker-initdb/02-test-db.sh"
        assert all(mode == "ro" for _, _, mode in mounts), "initdb mounts are read-only"

    def test_the_healthcheck_gates_on_the_init_completion_marker(self) -> None:
        """pg_isready answers on the socket-only server DURING first-boot
        init; the marker that the LAST initdb step touches is what makes
        the service healthy."""
        test = _healthcheck_test("db")
        assert "pg_isready" in test and INIT_MARKER in test, test

    def test_the_test_db_bootstrap_is_idempotent_and_strict(self) -> None:
        """The pytest database is created only when absent (the
        ``WHERE NOT EXISTS … \\gexec`` form) under ``set -euo pipefail``,
        and the script parses."""
        text = INITDB_TEST_DB.read_text(encoding="utf-8")
        assert "set -euo pipefail" in text
        assert "WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname" in text, (
            "02-test-db.sh must create the test database only when absent"
        )
        assert "\\gexec" in text
        assert '${POSTGRES_TEST_DB:-test_ledgersg_dev}' in text
        assert _bash_n(INITDB_TEST_DB) == "", _bash_n(INITDB_TEST_DB)


class TestTheRedisServiceP336:
    def test_redis7_digest_pinned_and_password_protected(self) -> None:
        """redis 7.x, digest-pinned. The Docker family's standing
        convention (P95) is an AUTHENTICATED redis: the server requires a
        password that is REQUIRED from the environment, and the api's
        REDIS_URL carries it."""
        service = _service("redis")
        image = str(service["image"])
        assert image.startswith("redis:7"), image
        assert "@sha256:" in image, "the redis image must be digest-pinned"
        assert "--requirepass" in str(service["command"])
        assert _requires(str(_env("redis")["REDIS_PASSWORD"]), "REDIS_PASSWORD")
        url = str(_env("api")["REDIS_URL"])
        assert "redis://:" in url or "${REDIS_PASSWORD}" in url, (
            "REDIS_URL must carry the redis password"
        )
        assert "@redis:6379/" in url, "the broker is the compose redis service"

    def test_the_healthcheck_pings_with_the_password(self) -> None:
        test = _healthcheck_test("redis")
        assert "redis-cli" in test and "ping" in test.lower(), test
        assert "REDIS_PASSWORD" in test, "an authenticated redis needs an authenticated ping"


class TestTheApiServiceP336:
    def test_the_api_runs_the_service_profile(self) -> None:
        """config.settings.service — the Docker/script API entrypoint
        profile (DEBUG off, the env SECRET_KEY consumed and gated)."""
        module = str(_env("api")["DJANGO_SETTINGS_MODULE"])
        assert module == SERVING_PROFILE, (
            f"the api must run {SERVING_PROFILE} — got {module} (the development "
            "profile pins DEBUG on and signs JWTs with a repo-public key)"
        )
        assert SERVICE_SETTINGS.exists(), "the serving profile must exist on disk"

    def test_the_serving_pair_shares_the_env_anchor(self) -> None:
        """api, celery and beat resolve to the SAME environment (one YAML
        anchor) — the settings profile and db contract cannot diverge
        between them."""
        api_env = _env("api")
        for name in APP_SERVICES[1:]:
            assert _env(name) == api_env, f"{name} must resolve to the api's env contract"

    def test_the_least_privilege_db_contract(self) -> None:
        """The api connects to the compose db as ledgersg_app (FORCE RLS
        applies; the superuser never serves) with an env-required
        password."""
        env = _env("api")
        assert env["DB_NAME"] == DEV_DATABASE
        assert env["DB_USER"] == "ledgersg_app"
        assert env["DB_HOST"] == "db" and str(env["DB_PORT"]) == "5432"
        assert _requires(str(env["DB_PASSWORD"]), "LEDGERSG_DOCKER_APP_PASSWORD")

    def test_no_credential_literal_and_debug_defaults_off(self) -> None:
        """The compose carries no key literal; SECRET_KEY is required and
        DEBUG defaults to false (the P95 shape the service profile now
        honours)."""
        raw = COMPOSE.read_text(encoding="utf-8")
        env = _env("api")
        assert _requires(str(env["SECRET_KEY"]), "LEDGERSG_DOCKER_SECRET_KEY")
        assert _default(str(env["DEBUG"]), "LEDGERSG_DOCKER_DEBUG") == "false"
        assert "django-insecure" not in raw and "django-secret-key-for-" not in raw, (
            "no weak SECRET_KEY literal may exist in the compose"
        )

    def test_waits_for_db_and_redis_then_probes_the_health_endpoint(self) -> None:
        """depends_on is service_healthy for both infrastructure services,
        and the api healthcheck reads the repo's own /api/v1/health/."""
        for name in APP_SERVICES:
            depends: dict[str, Any] = _service(name)["depends_on"]
            for dep in INFRA_SERVICES:
                assert depends[dep]["condition"] == "service_healthy", (
                    f"{name} must wait for a healthy {dep}"
                )
        assert HEALTH_ENDPOINT in _healthcheck_test("api")

    def test_publishes_8000_on_loopback_by_default(self) -> None:
        """The api port binds loopback unless the operator overrides it
        (the P106 cloud knob)."""
        ports = [str(port) for port in _service("api")["ports"]]
        assert any(
            re.search(r"\$\{LEDGERSG_DOCKER_API_BIND:-127\.0\.0\.1\}:8000:8000$", port)
            for port in ports
        ), ports

    def test_the_command_checks_first_and_never_migrates(self) -> None:
        """SQL-First: the api never loads the schema — no migrate — and
        ``manage.py check`` precedes the server."""
        command = str(_service("api")["command"])
        assert "migrate" not in command, command
        assert command.index("manage.py check") < command.index("runserver"), command


class TestTheBootstrapOrderP336:
    def test_both_databases_land_before_the_api_can_start(self) -> None:
        """The order, read across the three files that implement it:
        02-test-db.sh loads the schema file into the pytest database;
        03-app-role.sh (the LAST initdb step) touches the marker; the db
        healthcheck requires the marker; the api requires a healthy db.
        So the api only ever starts against both provisioned databases."""
        test_db = INITDB_TEST_DB.read_text(encoding="utf-8")
        assert '-f "$SCHEMA_FILE"' in test_db and '--dbname "$TEST_DB"' in test_db, (
            "02-test-db.sh must load the same schema file into the test database"
        )
        app_role = INITDB_APP_ROLE.read_text(encoding="utf-8")
        assert 'touch "$INIT_MARKER"' in app_role, "the last initdb step touches the marker"
        assert INIT_MARKER in _healthcheck_test("db")
        depends: dict[str, Any] = _service("api")["depends_on"]
        assert depends["db"]["condition"] == "service_healthy"

    def test_the_provisioned_test_db_is_the_one_pytest_targets(self) -> None:
        """Parity by construction: the compose's POSTGRES_TEST_DB default
        equals testing.py's DB_NAME default, and the suite runs under
        --reuse-db --no-migrations (the schema must already be there)."""
        compose_default = _default(str(_env("db")["POSTGRES_TEST_DB"]), "POSTGRES_TEST_DB")
        assert compose_default == _testing_default_test_db() == TEST_DATABASE
        addopts = PYTEST_INI.read_text(encoding="utf-8")
        assert "--reuse-db" in addopts and "--no-migrations" in addopts


class TestTheHealthCheckAndOrchestratorP336:
    def test_the_health_check_pings_redis_and_probes_database_existence(
        self,
    ) -> None:
        """check_docker_health.py carries its own authenticated Redis
        PING and the explicit pg_database existence probe (a psql
        variable — the name is operator input, never interpolated)."""
        text = HEALTH_CHECK.read_text(encoding="utf-8")
        for needle in ("REDIS_PING_CMD", "redis-cli", "DATABASE_EXISTS_SQL", "pg_database"):
            assert needle in text, f"check_docker_health.py must carry {needle}"
        assert ":'dbname'" in text, "the database name must ride a psql variable"
        assert "report.results.append(_redis_ping(client))" in text, (
            "the sweep must run the redis PING itself"
        )

    def test_the_health_self_test_stays_green_and_names_the_new_probes(
        self,
    ) -> None:
        """The daemonless lane still passes and exercises both probes."""
        proc = subprocess.run(  # noqa: S603 — the repo's own checker, trusted
            [sys.executable, str(HEALTH_CHECK), "--self-test"],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        assert proc.returncode == 0, f"--self-test must pass:\n{proc.stdout}\n{proc.stderr}"
        assert "redis PING probe" in proc.stdout and "existence check" in proc.stdout, (
            "the self-test PASS line must name the probes it exercised"
        )

    def test_the_orchestrator_is_strict_and_names_the_profile(self) -> None:
        """The operator entrypoint fails on the first error, undefined
        variable or failed pipe, parses cleanly, and tells the operator
        which settings profile the stack runs."""
        text = ORCHESTRATOR.read_text(encoding="utf-8")
        assert "set -euo pipefail" in text
        assert SERVING_PROFILE in text, "the orchestrator must name the serving profile"
        assert _bash_n(ORCHESTRATOR) == "", _bash_n(ORCHESTRATOR)
