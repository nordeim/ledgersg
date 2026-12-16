"""P176 / Leg C — the beat-row auto-seeding gate (the registered
NEW-7, closed).

The find this gate closes: the compose initdb chain (01-schema →
02-test-db → 03-app-role) never seeds the ``PeriodicTask`` rows — a
fresh volume's beat container runs the DatabaseScheduler on an EMPTY
schedule. Every beat-dependent repair (the P174 RLS-discovery
re-wiring, the P175 scope restoration, the P176 reminder sweep) lands
"green" in the pytest suite while a fresh container deployment
silently runs NOTHING: the sweeps, the turnover monitor and the
reminders all depend on rows that exist only after a MANUAL
``scripts/seed_beat_tasks.py`` invocation no deployment step performs.

The repair this gate pins (the forward register's own words — "an
api-entrypoint hook, not a PG initdb script"):

- the api container's command seeds the beat rows BEFORE runserver
  (idempotent — safe on every boot, repairs missing rows anytime);
- the beat container's command seeds BEFORE ``celery beat`` (both
  halves self-heal);
- the repo ``scripts/`` tree is mounted into BOTH containers at
  ``/repo-scripts`` (read-only — the container never writes repo
  files; the api service's P154 mount extended to beat);
- the seeder itself stays the standalone script (its own tests and
  DEPLOYMENT docs pin it) — the compose runs it as-is, exactly like
  the P154 compactor exec.

Statically validated (the P11/P141 static-gate class: no Docker
daemon in this environment — the compose assertions are textual, the
seeder's idempotence is pinned by
``tests/peppol/test_transmission_lifecycle_p81.py``).
"""

from __future__ import annotations

import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
COMPOSE = BACKEND / "docker-compose.yml"
SEEDER = Path(__file__).resolve().parents[4] / "scripts" / "seed_beat_tasks.py"


def _service_block(text: str, service: str) -> str:
    """The indented block of one named service (YAML-aware-enough split)."""
    match = re.search(
        rf"^  {service}:\n((?:    .*\n|\n)+?)(?=^  [#\w]|^volumes:|\Z)",
        text,
        re.M,
    )
    assert match, f"the {service} service must exist in the compose file"
    return match.group(0)


class TestTheBeatRowAutoSeeding:
    def test_the_api_command_seeds_before_runserver(self) -> None:
        """The api entrypoint hook: the seeder runs BEFORE runserver —
        today: no seed line at all (the fresh-volume beat gap)."""
        block = _service_block(COMPOSE.read_text(encoding="utf-8"), "api")
        assert "seed_beat_tasks.py" in block, (
            "the api command must run the beat-row seeder (NEW-7 — a "
            "fresh volume's DatabaseScheduler otherwise schedules NOTHING)"
        )
        command = re.search(r"command: >\n((?:\s+.+\n)+)", block)
        assert command, "the api service carries a command"
        lines = [line.strip() for line in command.group(1).splitlines()]
        seed_idx = next(
            (i for i, line in enumerate(lines) if "seed_beat_tasks.py" in line), None
        )
        run_idx = next(
            (i for i, line in enumerate(lines) if "runserver" in line), None
        )
        assert seed_idx is not None and run_idx is not None, (
            "both the seeder and runserver must be in the api command"
        )
        assert seed_idx < run_idx, (
            "the seeder runs BEFORE runserver (the rows exist before the "
            "api serves; idempotent — every boot re-verifies)"
        )

    def test_the_beat_command_seeds_before_the_scheduler(self) -> None:
        """The beat container self-heals too: the seeder runs BEFORE
        ``celery beat`` (the DatabaseScheduler reads the rows at boot)."""
        block = _service_block(COMPOSE.read_text(encoding="utf-8"), "beat")
        assert "seed_beat_tasks.py" in block, (
            "the beat command must run the seeder (the scheduler reads "
            "the rows at boot — a fresh volume otherwise starts EMPTY)"
        )
        command = re.search(r"command: >\n((?:\s+.+\n)+)", block)
        lines = [line.strip() for line in command.group(1).splitlines()]
        seed_idx = next(
            (i for i, line in enumerate(lines) if "seed_beat_tasks.py" in line), None
        )
        beat_idx = next(
            (i for i, line in enumerate(lines) if "celery -A config beat" in line),
            None,
        )
        assert seed_idx is not None and beat_idx is not None
        assert seed_idx < beat_idx, "the seeder runs BEFORE the scheduler"

    def test_the_scripts_mount_reaches_both_containers(self) -> None:
        """The repo scripts/ tree is mounted read-only at /repo-scripts
        in BOTH the api (the P154 mount) and the beat container (the
        P176 extension) — the container never writes repo files."""
        text = COMPOSE.read_text(encoding="utf-8")
        for service in ("api", "beat"):
            block = _service_block(text, service)
            assert "../../scripts:/repo-scripts:ro" in block, (
                f"the {service} container mounts the repo scripts read-only "
                "(the seeder lives in the repo root, TWO levels above the "
                "compose context apps/backend — the P230 mount-truth repair)"
            )

    def test_the_seeder_is_invoked_as_the_repo_script(self) -> None:
        """The invocation shape: ``python /repo-scripts/seed_beat_tasks.py``
        (the P154 compactor exec's own pattern — the script resolves its
        Django settings via the editable install + the container env)."""
        text = COMPOSE.read_text(encoding="utf-8")
        assert "python /repo-scripts/seed_beat_tasks.py" in text, (
            "the seeder is invoked by its mounted path (never copied into "
            "the backend tree — one source of truth)"
        )

    def test_the_seeder_script_remains_the_standalone_cli(self) -> None:
        """The honest boundary: the compose change never touched the
        seeder itself (its P81 idempotence, its module docstring and
        its own test rows pin it; the compose merely RUNS it)."""
        text = SEEDER.read_text(encoding="utf-8")
        assert 'if __name__ == "__main__":' in text, (
            "the seeder stays the standalone CLI (docker compose runs it; "
            "operators run it; DEPLOYMENT documents it — unchanged)"
        )
        assert "def seed(dry_run" in text, "the seed() seam stays importable"

    def test_the_health_check_probes_the_seeded_rows(self) -> None:
        """The health contract extension: ``check_docker_health.py``
        probes the beat-row count inside the db container — a stack
        whose scheduler has NOTHING to schedule is UNHEALTHY (the
        fresh-volume gap this leg closes must never silently regress)."""
        text = (BACKEND / "tests" / "check_docker_health.py").read_text(
            encoding="utf-8"
        )
        assert "periodictask" in text.lower(), (
            "the health check probes the PeriodicTask rows (the scheduler "
            "must have something to schedule)"
        )
