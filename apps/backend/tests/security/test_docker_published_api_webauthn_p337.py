"""P337 — the contained stack's WebAuthn posture: a PUBLISHED api never
rides the loopback-contained passkey posture.

The compose anchor (``apps/backend/docker-compose.yml``) defaults
``WEBAUTHN_CONTAINED_LOOPBACK`` to ``1`` — the loopback-contained
posture P336/D4 declared: the api answers E099's two dev-default
refusals with a visible warning because this stack is loopback-bound
with no browser caller by design. But the api port is publishable —
``LEDGERSG_DOCKER_API_BIND=0.0.0.0`` binds :8000 on every interface —
and a browser reaching a loopback-posture api would register and verify
passkeys against the dev RP ID / origin: the exact refusal the flag
waves through, now on a served surface.

The fix, in ``backend_api_service_docker.sh``: the ``up`` path — the
three ``compose_cmd up`` call sites (``up``, which ``onboard`` rides,
``reinit`` and ``update``) — REFUSES the combination before any
container starts (before the daemon is even consulted, and before
``update`` pulls anything). A published api needs BOTH the real
``WEBAUTHN_RP_ID`` / ``WEBAUTHN_ORIGIN`` pair (docs/DEPLOYMENT.md
§12.11) AND the flag explicitly off.

Static by construction: the source rows read the two files; the
behaviour rows run the REAL orchestrator under bash with a PATH-shimmed
recording ``docker`` fake that answers "no daemon" — so the control arms
prove the guard PASSED and nothing was started (the script's own SKIP
exit, exactly one ``docker info``), and the refusal arms prove Docker was
never asked for anything at all. No Docker daemon is required.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

import yaml

BACKEND = Path(__file__).resolve().parents[2]
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
COMPOSE = BACKEND / "docker-compose.yml"

BIND = "LEDGERSG_DOCKER_API_BIND"
FLAG = "LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK"
GUARD = "refuse_published_api_on_loopback_passkeys"
# the three boot entries that run `compose_cmd up` (onboard rides stack_up)
BOOT_ENTRIES = ("stack_up", "stack_reinit", "stack_update")
# the PUBLISHED bind — a test VALUE for the refused combination, never a
# bind this file makes (the audited anti-pattern, the P119 gate's form)
PUBLISHED_BIND = "0.0.0.0"  # noqa: S104 — a test value, not a bind

# a recording fake: every invocation is logged, then "no daemon"
DOCKER_FAKE = """#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_DOCKER_LOG"
exit 1
"""


def _orchestrator() -> str:
    assert ORCHESTRATOR.exists(), f"{ORCHESTRATOR} is missing"
    return ORCHESTRATOR.read_text(encoding="utf-8")


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.stderr.strip()


def _function_span(script: str, fn: str) -> str:
    """The source of ``fn() { … }`` — the P106 gate's extraction shape
    (brace depth counted from the signature line; "" when absent)."""
    lines = script.splitlines()
    start = next(
        (i for i, ln in enumerate(lines) if re.match(rf"^{re.escape(fn)}\(\) \{{\s*$", ln)),
        None,
    )
    if start is None:
        return ""
    depth = 1
    for i in range(start + 1, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth <= 0:
            return "\n".join(lines[start : i + 1])
    return "\n".join(lines[start:])


_RUN_COUNTER = 0


def _shim_env(tmp_path: Path, log_name: str) -> dict[str, str]:
    """A PATH whose ``docker`` is the recording shim (installed on
    demand), plus the log the shim writes to."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    fake = bin_dir / "docker"
    fake.write_text(DOCKER_FAKE, encoding="utf-8")
    fake.chmod(0o755)
    return {
        "PATH": f"{bin_dir}:/usr/bin:/bin",
        "HOME": str(tmp_path),
        "FAKE_DOCKER_LOG": str(tmp_path / log_name),
    }


def _run_orchestrator(
    tmp_path: Path, command: str, bind: str | None, flag: str | None
) -> tuple[int, str, list[str]]:
    """Run the REAL ``backend_api_service_docker.sh <command>`` under bash
    with ``docker`` resolved to the recording shim. Returns (exit code,
    combined output, the recorded docker argv list). ``bind``/``flag`` of
    None leave the variable UNSET (the compose defaults apply)."""
    # every run gets its OWN log — one recording per orchestrator invocation
    global _RUN_COUNTER
    _RUN_COUNTER += 1
    log = tmp_path / f"docker_calls_{_RUN_COUNTER}.log"
    env = _shim_env(tmp_path, log.name)
    if bind is not None:
        env[BIND] = bind
    if flag is not None:
        env[FLAG] = flag
    proc = subprocess.run(  # noqa: S603 — the repo's own orchestrator, trusted
        ["/bin/bash", str(ORCHESTRATOR), command],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        cwd=str(tmp_path),
        timeout=60,
    )
    calls = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    return proc.returncode, proc.stdout + proc.stderr, calls


class TestTheSourcePinsP337:
    def test_a1_the_guard_exists_and_names_the_remedy(self) -> None:
        """The refusal function is in the script, fails with exit 1, and
        its message carries both halves of the remedy: the real RP pair
        (§12.11) AND the flag off."""
        span = _function_span(_orchestrator(), GUARD)
        assert span, f"the orchestrator must define {GUARD}()"
        for needle in ("WEBAUTHN_RP_ID", "WEBAUTHN_ORIGIN", "§12.11", FLAG, BIND, "exit 1"):
            assert needle in span, f"{GUARD}() must name {needle}"
        assert "log_error" in span, "the refusal rides the script's log_error helper"

    def test_a2_every_boot_entry_calls_the_guard_before_any_container_can_start(self) -> None:
        """up / reinit / update (onboard rides stack_up) refuse BEFORE their
        first compose invocation — and before the daemon probe, so the
        refusal is the same on a daemonless host."""
        script = _orchestrator()
        for entry in BOOT_ENTRIES:
            span = _function_span(script, entry)
            assert span, f"the orchestrator must define {entry}()"
            guard_at = span.find(f"{GUARD}")
            assert guard_at >= 0, f"{entry}() must call {GUARD}()"
            first_compose = span.find("compose_cmd")
            assert first_compose > guard_at, (
                f"{entry}() must refuse before its first compose_cmd (the guard "
                "keeps a published api from starting on the loopback posture)"
            )
            first_daemon = span.find("require_daemon")
            assert first_daemon > guard_at, (
                f"{entry}() must refuse before require_daemon (a daemonless host "
                "gets the refusal, not the SKIP)"
            )
        # onboard is the one-command agent path — it rides stack_up
        assert "stack_up" in _function_span(script, "stack_onboard")

    def test_a3_the_compose_anchor_keeps_the_loopback_default_and_names_the_refusal(
        self,
    ) -> None:
        """The flag's default is UNCHANGED (1 — the loopback posture is the
        truthful default for the loopback-only stack) and the anchor's
        comment tells the operator the orchestrator refuses the published
        combination."""
        loaded: dict[str, Any] = yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))
        value = loaded["x-backend-env"]["WEBAUTHN_CONTAINED_LOOPBACK"]
        assert value == "${LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK:-1}", value
        # the flag's OWN comment block — the contiguous comment lines
        # directly above it (never a neighbouring comment that happens
        # to carry the word)
        lines = COMPOSE.read_text(encoding="utf-8").splitlines()
        flag_line = next(
            i for i, ln in enumerate(lines) if ln.startswith("  WEBAUTHN_CONTAINED_LOOPBACK:")
        )
        block: list[str] = []
        i = flag_line - 1
        while i >= 0 and lines[i].lstrip().startswith("#"):
            block.insert(0, lines[i])
            i -= 1
        comment = "\n".join(block)
        assert comment, "the flag must carry its comment block"
        assert FLAG in comment
        assert "refuse" in comment.lower(), (
            "the flag's comment must say the orchestrator refuses a published "
            "api on the loopback posture:\n" + comment
        )
        assert "§12.11" in comment, "the comment must point at the §12.11 runbook"

    def test_a4_the_help_and_the_boot_banner_tell_the_cloud_operator_about_the_flag(
        self,
    ) -> None:
        """The point-of-use text (the help's cloud block and `up`'s own
        banner) no longer suggests a bare published bind."""
        script = _orchestrator()
        help_span = _function_span(script, "show_help")
        assert help_span, "the orchestrator must define show_help()"
        cloud_at = help_span.find("LEDGERSG_DOCKER_API_BIND=0.0.0.0")
        assert cloud_at >= 0, "the help keeps its cloud-deployment block"
        flag_at = help_span.find(FLAG)
        assert flag_at >= 0, "the help's cloud block must name the passkey flag"
        assert abs(flag_at - cloud_at) < 1200, (
            "the flag must be named NEXT to the published-bind instruction"
        )
        assert FLAG in _function_span(script, "stack_up"), (
            "the up banner must name the flag beside the published-bind line"
        )

    def test_a5_the_script_still_parses(self) -> None:
        err = _bash_n(ORCHESTRATOR)
        assert err == "", f"backend_api_service_docker.sh has a syntax error: {err}"


class TestTheBehaviourP337:
    def test_b1_a_published_bind_with_the_flag_on_or_unset_refuses(self, tmp_path: Path) -> None:
        """THE refusal: a non-loopback bind while the flag is unset, blank
        or truthy → exit 1, the remedy message, and Docker is NEVER
        invoked (nothing started)."""
        for bind in (PUBLISHED_BIND, "192.168.1.10", "[::]", "10.0.0.5", "203.0.113.7"):
            for flag in (None, "", "1", "true", "yes", "on", "TRUE"):
                code, output, calls = _run_orchestrator(tmp_path, "up", bind, flag)
                context = f"bind={bind!r} flag={flag!r}"
                assert code == 1, f"{context}: expected exit 1, got {code}\n{output}"
                for needle in ("WEBAUTHN_RP_ID", "WEBAUTHN_ORIGIN", "§12.11", FLAG):
                    assert needle in output, f"{context}: the message must name {needle}"
                assert "refus" in output.lower(), f"{context}: the message must refuse"
                assert calls == [], f"{context}: docker must never be invoked: {calls}"

    def test_b2_a_loopback_bind_boots_normally(self, tmp_path: Path) -> None:
        """The control: unset/blank (the compose default), 127.0.0.1,
        localhost (any case, padded) and the ::1 forms all pass the guard
        — the run reaches the daemon probe and stops at the script's own
        SKIP exit (2) with exactly one ``docker info``."""
        binds: tuple[str | None, ...] = (
            None,
            "",
            "127.0.0.1",
            "localhost",
            "LOCALHOST",
            " 127.0.0.1 ",
            "::1",
            "[::1]",
        )
        for bind in binds:
            code, output, calls = _run_orchestrator(tmp_path, "up", bind, None)
            context = f"bind={bind!r}"
            assert code == 2, f"{context}: expected the no-daemon SKIP exit 2, got {code}\n{output}"
            assert "refus" not in output.lower(), f"{context}: a loopback bind must not refuse"
            assert calls == ["info"], f"{context}: only the daemon probe may run: {calls}"

    def test_b3_the_flag_explicitly_off_lets_a_published_bind_boot(self, tmp_path: Path) -> None:
        """The other control: 0 / false / no / off (any case, padded) on a
        published bind passes the guard — the operator has taken the
        real RP pair as their own responsibility (§12.11)."""
        for flag in ("0", "false", "no", "off", "FALSE", "Off", " 0 "):
            code, output, calls = _run_orchestrator(tmp_path, "up", PUBLISHED_BIND, flag)
            context = f"flag={flag!r}"
            assert code == 2, f"{context}: expected the no-daemon SKIP exit 2, got {code}\n{output}"
            assert "refus" not in output.lower(), f"{context}: the flag off must not refuse"
            assert calls == ["info"], f"{context}: only the daemon probe may run: {calls}"

    def test_b4_reinit_update_and_onboard_refuse_the_same_combination(self, tmp_path: Path) -> None:
        """Every boot entry refuses — a published bind cannot be reached
        through `reinit`, `update` (before its git pull) or `onboard`."""
        for command in ("reinit", "update", "onboard"):
            code, output, calls = _run_orchestrator(tmp_path, command, PUBLISHED_BIND, None)
            assert code == 1, f"{command}: expected exit 1, got {code}\n{output}"
            assert "§12.11" in output and FLAG in output, f"{command}: {output}"
            assert calls == [], f"{command}: docker must never be invoked: {calls}"
        # the refusal is the FIRST thing update does — its banner and its
        # git pull are never reached
        _, output, _ = _run_orchestrator(tmp_path, "update", PUBLISHED_BIND, None)
        assert "git pull" not in output, output

    def test_b5_the_shim_is_the_docker_the_script_sees(self, tmp_path: Path) -> None:
        """The harness's own guard: ``docker`` on that PATH resolves to the
        recording shim — otherwise the control rows could be passing
        against a real daemon. A probe argv the script never issues must
        land in the shim's log."""
        code, _, calls = _run_orchestrator(tmp_path, "up", "127.0.0.1", None)
        assert code == 2 and calls == ["info"]
        assert (tmp_path / "bin" / "docker").read_text(encoding="utf-8") == DOCKER_FAKE
        proc = subprocess.run(  # noqa: S603 — the test's own shim, trusted
            ["/bin/bash", "-c", "docker __p337_probe__"],
            capture_output=True,
            text=True,
            check=False,
            env=_shim_env(tmp_path, "probe.log"),
            cwd=str(tmp_path),
            timeout=60,
        )
        assert proc.returncode == 1, "the shim answers 1 (no daemon)"
        assert (tmp_path / "probe.log").read_text(encoding="utf-8").splitlines() == [
            "__p337_probe__"
        ]
