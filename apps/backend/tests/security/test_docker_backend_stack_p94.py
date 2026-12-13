"""P94 contained-backend-stack gates — the serving pair completed.

P93 built the contained backend (db + both dev databases + redis + api +
celery worker) and pinned it. P94 completes what the repo's own
configuration already declares: ``CELERY_BEAT_SCHEDULER`` names the
DatabaseScheduler (config/settings/base.py) and DEPLOYMENT §10
documents worker + beat as the serving pair — so beat joins the compose;
the copy-pasted env blocks collapse into a YAML anchor; every service
gains a restart policy (the cloud-deployment contract); the
orchestrator gains the agent commands its own docs teach (``reinit`` —
the down -v footgun made deliberate — and ``db`` — the psql exec its
README teaches) and reads the smoke credentials from the environment;
the initdb bootstrap guards the schema file it depends on.

Like the P93 gate, everything here is static/logic — no daemon required
(the sandbox, like many CI lanes, has none; the live build-and-boot
proof is registered for a Docker-equipped host per the P11/P93
precedent).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]

COMPOSE = BACKEND / "docker-compose.yml"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"

CONTAINED_SERVICES = {"db", "redis", "api", "celery", "beat"}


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


class TestDockerBackendStackP94:
    def test_compose_ships_the_full_celery_serving_pair(self) -> None:
        """beat joins the contained stack: the DatabaseScheduler is pinned
        in the settings, the serving pair is the documented deployment
        shape — the compose ships worker AND beat."""
        compose = _load_compose()
        services = set(compose["services"].keys())
        assert services == CONTAINED_SERVICES, (
            f"the contained backend is {sorted(CONTAINED_SERVICES)} — got "
            f"{sorted(services)} (beat is the documented serving pair's "
            f"other half, DEPLOYMENT §10)"
        )
        beat = compose["services"]["beat"]
        raw_command = beat["command"]
        command = (
            " ".join(raw_command.split()) if isinstance(raw_command, str) else str(raw_command)
        )
        assert "beat" in command and "celery" in command, (
            "the beat service must run the celery beat binary"
        )
        assert "--scheduler" not in command and "-S " not in command, (
            "the beat command must NOT override the scheduler — the "
            "DatabaseScheduler is pinned by CELERY_BEAT_SCHEDULER in the "
            "settings and must be inherited, not hardcoded"
        )
        assert beat["depends_on"]["db"]["condition"] == "service_healthy", (
            "beat's DatabaseScheduler reads the DB — it must wait for it"
        )
        mounts = [m for m in beat["volumes"] if isinstance(m, str) and m.startswith(".:/app")]
        assert mounts, "beat must share the bind-mounted backend tree"
        worker = compose["services"]["celery"]
        assert "worker" in str(worker["command"]), "the worker service stays unchanged"

    def test_compose_env_blocks_are_anchored_not_duplicated(self) -> None:
        """The api/celery/beat env comes from ONE YAML anchor (x-backend-env):
        the raw service blocks carry no literal credential lines, and the
        PARSED environment still carries the full contract (the anchor
        resolves — a broken anchor fails the parse-time assertions)."""
        raw = COMPOSE.read_text()
        assert re.search(r"^x-backend-env:\s*&", raw, re.M), (
            "docker-compose.yml must define the x-backend-env anchor — the "
            "P93 blocks were line-identical duplicates and a third copy "
            "would have arrived with beat"
        )
        for svc in ("api", "celery", "beat"):
            span = _service_span(raw, svc)
            assert span, f"the {svc} service block must exist in the raw compose"
            for needle in ("SECRET_KEY:", "DB_NAME:", "DB_PASSWORD:", "REDIS_URL:"):
                assert needle not in span, (
                    f"the {svc} block must not duplicate {needle} — it comes "
                    f"from the x-backend-env anchor"
                )
        compose = _load_compose()
        env = compose["services"]["api"]["environment"]
        # P95 living contract: the anchor's serving role is the
        # least-privilege application role (A05 — the superuser never
        # serves; FORCE RLS is inert for it).
        assert env["DB_USER"] == "ledgersg_app" and env["DB_NAME"] == "ledgersg_dev", (
            "the resolved anchor must carry the least-privilege serving "
            "role (§15 ledgersg_app — the P95 A05 switch)"
        )
        settings_name = env["DJANGO_SETTINGS_MODULE"].split(".")[-1]
        assert (BACKEND / "config" / "settings" / f"{settings_name}.py").exists(), (
            "the resolved anchor's DJANGO_SETTINGS_MODULE names a settings "
            "module that does not exist on disk"
        )
        for svc in ("celery", "beat"):
            assert compose["services"][svc]["environment"] == env, (
                f"the {svc} env must resolve to the SAME contract as api"
            )

    def test_compose_services_carry_restart_policies(self) -> None:
        """A contained cloud stack survives crashes and host reboots but
        RESPECTS a deliberate down: every service restarts
        unless-stopped."""
        compose = _load_compose()
        for name, svc in compose["services"].items():
            assert svc.get("restart") == "unless-stopped", (
                f"the {name} service must declare restart: unless-stopped "
                f"(a crash or host reboot must not leave the stack down; a "
                f"deliberate down must stick)"
            )

    def test_health_check_covers_beat_and_the_orchestrator_gains_agent_commands(
        self,
    ) -> None:
        """The health check sweeps ledgersg_beat too (5 containers + the
        API HTTP check; the self-test passes with five-service fixtures);
        the orchestrator gains reinit + db and reads the smoke
        credentials from the environment."""
        text = HEALTH_CHECK.read_text()
        assert "ledgersg_beat" in text, (
            "the health check must verify the ledgersg_beat container — "
            "the contained stack now ships it"
        )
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
        script = ORCHESTRATOR.read_text()
        err = _bash_n(ORCHESTRATOR)
        assert not err, f"backend_api_service_docker.sh has a syntax error: {err}"
        assert "reinit)" in script, "the reinit subcommand must exist"
        assert "db)" in script, "the db subcommand must exist"
        reinit_span = _bash_function_span(script, "stack_reinit")
        assert "down" in reinit_span and "-v" in reinit_span, (
            "reinit must run down -v (the documented re-provision footgun, made deliberate)"
        )
        assert "up" in reinit_span and "--wait" in reinit_span, (
            "reinit must boot the stack back up and wait for health"
        )
        db_span = _bash_function_span(script, "stack_db")
        assert "psql" in db_span and "ledgersg_db" in db_span, (
            "db must exec psql into the ledgersg_db container (the agent "
            "interaction path the docs teach)"
        )
        assert "SMOKE_EMAIL:-" in script and "SMOKE_PASSWORD:-" in script, (
            "the smoke credentials must be env-overridable "
            "(SMOKE_EMAIL/SMOKE_PASSWORD with defaults) — not a hardcoded "
            "body literal"
        )
        assert "'{\"email':'" not in script and '\'{\\"email\\":' not in script, (
            "the smoke body must be built from the env-overridable "
            "credentials, not a hardcoded JSON literal"
        )

    def test_initdb_bootstrap_guards_the_schema_file(self) -> None:
        """02-test-db.sh fails fast with a clear message when the schema
        file is not mounted, and echoes its progress (the both-database
        landing visible in `docker compose logs db`)."""
        text = INITDB.read_text()
        assert not _bash_n(INITDB), f"02-test-db.sh has a syntax error: {_bash_n(INITDB)}"
        assert "[ ! -f" in text, (
            "the bootstrap must guard the schema file's existence before "
            "loading (a missing mount must fail fast with a clear message)"
        )
        assert "exit 1" in text, "the missing-schema path must exit 1"
        assert "test_ledgersg_dev" in text and "01-schema.sql" in text, (
            "the bootstrap's both-database contract must stand (P93)"
        )


def _bash_function_span(script: str, func: str) -> str:
    """The raw lines of one bash function definition."""
    lines = script.splitlines()
    start = next(
        (i for i, ln in enumerate(lines) if ln.startswith(f"{func}() {{")),
        None,
    )
    if start is None:
        return ""
    depth = 0
    for i in range(start, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth == 0 and i > start:
            return "\n".join(lines[start : i + 1])
        if depth == 0 and "{" in lines[i]:
            return "\n".join(lines[start : i + 1])
    return "\n".join(lines[start:])
