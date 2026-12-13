"""P93 contained-backend-stack gates — the Docker path is a first-class
deployment surface, pinned to the repo's own contracts.

The compose file, the Dockerfile, the orchestration script and the
health check are how an AI agent (or CI) boots a contained backend —
PostgreSQL + BOTH dev databases + Redis + the API + celery, with no
frontend. Before P93 that path was one-quarter built: the compose
provisioned ONE database (the pytest suite's ``test_ledgersg_dev`` had
nowhere to live — the P62 testing.py contract reads DB_NAME from the
environment), the health check verified one container and died with a
traceback without a daemon, and the file named ``docker`` managed a
bare-metal ``/opt/venv`` service without invoking docker once.

This gate pins the four surfaces statically (no daemon required — the
sandbox, like many CI lanes, has none; the live build-and-boot proof is
registered for a Docker-equipped host per the P11 precedent). The
health check additionally carries a ``--self-test`` mode: pure logic
against a fake docker client, runnable — and asserted here — everywhere.
"""

import re
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND.parents[1]

COMPOSE = BACKEND / "docker-compose.yml"
DOCKERFILE = BACKEND / "Dockerfile"
DOCKERIGNORE = BACKEND / ".dockerignore"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
SCHEMA = BACKEND / "database_schema.sql"

# P94 (the living-contract convention): beat joined the contained stack —
# the serving pair is complete; the P94 gate pins the new contracts.
CONTAINED_SERVICES = {"db", "redis", "api", "celery", "beat"}


def _load_compose():
    import yaml

    return yaml.safe_load(COMPOSE.read_text())


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
    )
    return proc.stderr.strip()


class TestDockerBackendStackP93:
    def test_compose_serves_the_full_contained_backend_stack(self) -> None:
        """The service set is exactly the contained backend (NO frontend),
        every service is health-pinned or health-carrying, the schema
        mounts through the initdb hook, the api publishes :8000 with the
        documented dev credentials, and every DJANGO_SETTINGS_MODULE the
        compose names EXISTS on disk."""
        compose = _load_compose()
        services = set(compose["services"].keys())
        assert services == CONTAINED_SERVICES, (
            f"the contained backend is {sorted(CONTAINED_SERVICES)} — got "
            f"{sorted(services)} (no frontend/web service belongs here)"
        )
        for svc in ("db", "redis"):
            assert compose["services"][svc].get("healthcheck"), (
                f"{svc} must carry a healthcheck (api/celery gate on it)"
            )
        for svc in ("api", "celery"):
            depends = compose["services"][svc]["depends_on"]
            for dep in ("db", "redis"):
                assert depends[dep].get("condition") == "service_healthy", (
                    f"{svc} must wait for {dep} via service_healthy"
                )
        mounts = [m for m in compose["services"]["db"]["volumes"] if "01-schema.sql" in m]
        assert mounts, "the SQL-First schema must load through the initdb hook"
        api = compose["services"]["api"]
        # P106/L-04: the api port binds LOOPBACK by default with the
        # overridable bind host — the cloud knob. The pre-P106 shape
        # published :8000 on every interface while db/redis were
        # loopback-only.
        assert any(str(p).endswith(":8000:8000") for p in api["ports"]), (
            "the api must publish :8000 (bind host overridable, loopback default)"
        )
        env = api["environment"]
        # P95 living contract: the serving role moved to the
        # least-privilege application role (A05 — the superuser never
        # serves; FORCE RLS is inert for it).
        assert env["DB_USER"] == "ledgersg_app" and env["DB_NAME"] == "ledgersg_dev", (
            "the api must use the least-privilege serving role "
            "(§15 ledgersg_app — the P95 A05 switch)"
        )
        settings_name = env["DJANGO_SETTINGS_MODULE"].split(".")[-1]
        assert (BACKEND / "config" / "settings" / f"{settings_name}.py").exists(), (
            f"DJANGO_SETTINGS_MODULE={env['DJANGO_SETTINGS_MODULE']} names a "
            f"settings module that does not exist on disk"
        )

    def test_compose_provisions_both_dev_databases(self) -> None:
        """The pytest suite's test_ledgersg_dev must exist inside the
        contained stack: an initdb bootstrap script creates it when
        absent and loads the SAME schema file into it; the compose
        mounts the script after the schema file."""
        compose = _load_compose()
        db_mounts = compose["services"]["db"]["volumes"]
        bootstrap = [m for m in db_mounts if "02-test-db.sh" in m]
        assert bootstrap, (
            "docker-compose.yml must mount docker-initdb/02-test-db.sh "
            "(the contained stack must serve the test suite too — the "
            "P62 both-databases doctrine)"
        )
        assert INITDB.exists(), f"{INITDB} is missing"
        assert not _bash_n(INITDB), f"02-test-db.sh has a syntax error: {_bash_n(INITDB)}"
        text = INITDB.read_text()
        assert "test_ledgersg_dev" in text, "the bootstrap must create test_ledgersg_dev"
        assert "01-schema.sql" in text, (
            "the bootstrap must load the SAME database_schema.sql into the "
            "test database (the SQL-First single-source-of-truth doctrine)"
        )
        schema_mount = [m for m in db_mounts if "01-schema.sql" in m]
        assert schema_mount and db_mounts.index(schema_mount[0]) < db_mounts.index(bootstrap[0]), (
            "the schema file must mount BEFORE the bootstrap script"
        )

    def test_dockerfile_and_dockerignore_pin_the_image_contracts(self) -> None:
        """python:3.12-slim, the editable pinned install, the build-time
        collectstatic, the non-root USER before EXPOSE/CMD, the real
        health endpoint (cross-checked against config/urls.py), the
        gunicorn CMD — and a .dockerignore that keeps the build context
        free of the venv/caches/secrets."""
        text = DOCKERFILE.read_text()
        urls = (BACKEND / "config" / "urls.py").read_text()
        assert "FROM python:3.12-slim" in text
        assert "pip install -e ." in text, "the P11/H-6 pinned-install doctrine"
        assert "collectstatic" in text, "the P18 build-time static collection"
        assert re_user_before(text), "the non-root USER must precede EXPOSE/CMD"
        hc_block = re_healthcheck_block(text)
        assert "/api/v1/health/" in hc_block, (
            "the image HEALTHCHECK must hit the real health endpoint"
        )
        assert "/api/v1/health/" in urls, "config/urls.py must define the endpoint"
        assert "gunicorn" in text and "CMD [" in text, (
            "the image must EXEC gunicorn (the P11/H-7 no-sleep doctrine)"
        )
        assert DOCKERIGNORE.exists(), (
            ".dockerignore is missing — `COPY . /app` would ship the venv, "
            "the caches and the .env secrets into the build context"
        )
        ignore = DOCKERIGNORE.read_text()
        for needle in (".venv", "__pycache__", "*.pyc", ".pytest_cache", ".env"):
            assert needle in ignore, f".dockerignore must exclude {needle}"

    def test_health_check_covers_every_service_and_skips_without_a_daemon(self, tmp_path):
        """The health check must cover all FOUR backend services, degrade
        to exit 2 (SKIP — never a traceback) without a daemon, and pass
        its pure-logic --self-test everywhere."""
        assert HEALTH_CHECK.exists()
        proc = subprocess.run(  # noqa: S603 — the repo's own files, trusted
            [
                # P115/L-06: spawn through the interpreter already
                # running the suite — any venv name, a system or a
                # container Python all work (the .venv-layout
                # assumption was the non-hermetic seam).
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
        text = HEALTH_CHECK.read_text()
        for needle in ("ledgersg_db", "ledgersg_redis", "ledgersg_api", "ledgersg_celery"):
            assert needle in text, f"the health check must verify the {needle} container"
        assert "/api/v1/health/" in text, (
            "the health check must verify the API health endpoint over HTTP"
        )
        assert "EXIT_SKIPPED" in text or re_exit2(text), (
            "the health check must SKIP (exit 2, a clear message — never a "
            "traceback) when no docker SDK/daemon exists"
        )

    def test_orchestration_script_is_a_compose_wrapper(self) -> None:
        """backend_api_service_docker.sh must do what its name says: wrap
        `docker compose` (up/down/restart/status/logs/health/smoke/help),
        degrade with exit 2 when no daemon exists, and carry no
        bare-metal remnants."""
        assert ORCHESTRATOR.exists()
        err = _bash_n(ORCHESTRATOR)
        assert not err, f"backend_api_service_docker.sh has a syntax error: {err}"
        text = ORCHESTRATOR.read_text()
        assert "docker compose" in text, (
            "the script named `docker` must invoke `docker compose` — the "
            "v1.0.0 file managed a bare-metal /opt/venv service without "
            "touching docker once"
        )
        for sub in ("up", "down", "restart", "status", "logs", "health", "smoke", "help"):
            assert (
                f"{sub})" in text or f"{sub}|" in text or f'"{sub}"' in text or f"'{sub}'" in text
            ), f"the subcommand table must cover {sub}"
        assert "check_docker_health.py" in text, (
            "the health subcommand must delegate to tests/check_docker_health.py"
        )
        # the remnants are checked as MECHANISMS (code lines only — the
        # header's historical provenance mention stays, it is the honest
        # rewrite note)
        code = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("#"))
        assert "/opt/venv" not in code, "the bare-metal /opt/venv mechanism must be gone"
        assert "nohup" not in code, "the bare-metal nohup/PID model must be gone"
        assert re.search(r"2\.\d+\.\d+", text) is not None, (
            "the header must carry the v2.x rewrite provenance (the P93 "
            "rewrite; P94 bumped the version — the living-contract convention)"
        )


def re_user_before(text: str) -> bool:
    lines = text.splitlines()
    user_idx = next((i for i, ln in enumerate(lines) if ln.startswith("USER ")), None)
    if user_idx is None:
        return False
    expose_idx = next((i for i, ln in enumerate(lines) if ln.startswith("EXPOSE")), len(lines))
    cmd_idx = next((i for i, ln in enumerate(lines) if ln.startswith("CMD")), len(lines))
    return user_idx < expose_idx and user_idx < cmd_idx


def re_healthcheck_block(text: str) -> str:
    """The HEALTHCHECK directive spans lines (a backslash continuation) —
    return everything from its first line to the terminating `exit 1`."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.startswith("HEALTHCHECK")), None)
    if start is None:
        return ""
    block: list[str] = []
    for ln in lines[start : start + 6]:
        block.append(ln)
        if "exit 1" in ln:
            break
    return "\n".join(block)


def re_exit2(text: str) -> bool:
    return "sys.exit(2)" in text or "exit 2" in text
