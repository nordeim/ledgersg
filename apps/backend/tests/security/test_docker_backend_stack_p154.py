"""P154 — the Docker stack's agent-reset: the contained backend gains
the canonical-book reset (the compactor, executed INSIDE the api
container).

The gap this gate closes: an AI agent operating the contained backend
(the orchestrator's onboard/seed path — db + redis + api + the celery
pair, no frontend) drives experiments through the published API and
accumulates non-canonical rows in the dev book. The orchestrator
offered seed (idempotent bootstrap) but NO restore path, and the
compactor (``scripts/compact_demo_substrate.py`` at the repo ROOT)
was unreachable from the container world: the compose mounts only
``.:/app`` (the backend tree), never the repo-root ``scripts/`` — so
``docker exec ledgersg_api python scripts/compact_demo_substrate.py``
resolved to nothing.

The repair this gate pins (the P154 Docker batch, the user's
"seamless containerized backend for AI agents" completion):
- the compose mounts the repo-root ``scripts/`` read-only into the
  api container at ``/repo-scripts``;
- the orchestrator gains the ``reset`` subcommand — the compactor
  executed via ``docker exec`` (DJANGO_SETTINGS_MODULE pinned), the
  idempotent canonical restore, then the smoke login;
- the orchestrator's version banner moves 2.9.0 → 2.10.0 (the p110
  gate's own version pin moves in-step, the standing convention);
- the help text documents the reset as the agent's post-experiment
  restore.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
COMPOSE = BACKEND / "docker-compose.yml"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
P110_GATE = BACKEND / "tests" / "security" / "test_docker_backend_stack_p110.py"


class TestTheAgentResetP154:
    def test_the_compose_mounts_the_repo_root_scripts_read_only(self) -> None:
        """The compactor lives at the repo ROOT; the api container sees
        it only through the ``../../scripts`` mount — read-only (the
        container never writes repo files). P230: the pre-P230 tree
        carried ``../scripts`` — resolving to the NONEXISTENT
        ``apps/scripts`` (Docker would bind an empty dir; the api/beat
        containers crash-looped on the missing ``seed_beat_tasks.py``)
        while THIS gate asserted the broken literal green (the
        green-gate-over-broken-state class; the P229 plan claimed the
        fix but it never landed — the P230 audit's find)."""
        compose = COMPOSE.read_text(encoding="utf-8")
        assert "../../scripts:/repo-scripts:ro" in compose, (
            "the api service must mount the repo-root scripts/ (two "
            "levels up from apps/backend) at /repo-scripts:ro — without "
            "it the reset subcommand's exec cannot reach the compactor"
        )

    def test_the_orchestrator_carries_the_reset_subcommand(self) -> None:
        """The agent's post-experiment restore: the case entry, the
        function, and the help line."""
        script = ORCHESTRATOR.read_text(encoding="utf-8")
        assert "reset)" in script, "the case dispatcher must route reset"
        assert "stack_reset()" in script, "the stack_reset function must exist"
        assert "compact_demo_substrate.py" in script, (
            "reset must invoke the canonical compactor"
        )
        # the exec runs INSIDE the container against the mounted scripts
        assert "docker exec" in script and "/repo-scripts/compact_demo_substrate.py" in script

    def test_the_version_banner_moved_to_2_16_0(self) -> None:
        script = ORCHESTRATOR.read_text(encoding="utf-8")
        # P179 in-step: 2.10.0 -> 2.11.0 -> 2.13.0 (the P223 audit-writer truth pair)
        # -> 2.14.0 (P227) -> 2.15.0 (P229/P230: the shell dispatch repair, the
        # POSTGRES_TEST_DB wiring, the P229 rung probes, the mount truth)
        # -> 2.16.0 (P236: the journal-invariant backstop rung joins the
        # health contract — the v1.2.77 trigger-body probes + the initdb
        # mirror; the banner was the P236 sweep's one straggler).
        assert "v2.16.0" in script, (
            "the orchestrator version banner must read 2.16.0 (the P154 "
            "agent-reset batch + the P179 PG 17 family alignment + the "
            "P223 audit-writer truth pair + the P229/P230 repair set + "
            "the P236 v1.2.77 health-contract rung)"
        )

    def test_the_p110_gate_version_pin_moved_in_step(self) -> None:
        """The standing convention: the version pin moves with the
        banner (2.9.0 → … → 2.14.0 → 2.15.0 → 2.16.0)."""
        gate = P110_GATE.read_text(encoding="utf-8")
        assert "v2.16.0" in gate, (
            "the p110 gate's version pin must read 2.16.0 in-step with the "
            "orchestrator banner"
        )

    def test_the_orchestrator_still_parses(self) -> None:
        """bash -n — the reset additions must not break the parse."""
        result = subprocess.run(  # noqa: S603 — the repo's own file, trusted
            ["/bin/bash", "-n", str(ORCHESTRATOR)], capture_output=True, text=True
        )
        assert result.returncode == 0, f"bash -n failed: {result.stderr}"

    def test_the_reset_help_line_exists(self) -> None:
        script = ORCHESTRATOR.read_text(encoding="utf-8")
        assert "onboard" in script and "reset" in script
        # the help must document reset as the canonical restore
        assert re_reset_help(script), (
            "the help banner must document the reset subcommand"
        )


def re_reset_help(script: str) -> bool:
    lines = script.splitlines()
    in_usage = False
    for line in lines:
        if "Usage" in line and "$SCRIPT_NAME" in line.replace("$", ""):
            in_usage = True
        if in_usage and "reset" in line:
            return True
    # the usage block format: look for the reset line directly
    return any(
        "$SCRIPT_NAME reset" in line for line in lines
    )
