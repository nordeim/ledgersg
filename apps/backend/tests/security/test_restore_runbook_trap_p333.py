"""P333 / G2 — the restore runbook's step 0 is a SCRIPT FILE with an api
restart trap, never an interactive ``set -euo pipefail`` paste.

The defect (docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md, step 0): the
runbook told the operator to paste ``set -euo pipefail`` into the
interactive session. Every later step is a bare ``test`` assertion, and
under ``set -e`` a failed ``test`` EXITS THE OPERATOR'S SHELL — silently
(bash prints nothing for a failed ``test``) — with the api container
still STOPPED (step 1 stopped it) and no restart note anywhere.

The fix: the recipe is saved to a script file whose own ``set -euo
pipefail`` lives INSIDE the file; an ERR trap brings the api back on ANY
failing command (the ``test`` assertions included) before the script
exits, and an EXIT trap says so. These rows pin the shape and rehearse
the recipe's abort behaviour against a recording ``docker`` fake — no
Docker in the test environment.
"""

from __future__ import annotations

import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[4]
RUNBOOK = REPO / "docs" / "z_sandbox_db_backup_RESTORE_RUNBOOK.md"

_RECIPE_FIRST_LINE = "    #!/usr/bin/env bash"


def _runbook() -> str:
    assert RUNBOOK.exists(), "docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md is missing"
    return RUNBOOK.read_text(encoding="utf-8")


def _recipe_lines(runbook: str) -> tuple[list[str], list[str]]:
    """(recipe lines de-indented to column 0, every OTHER line of the
    runbook). The recipe is its own indented code block opening with the
    shebang — the script file the operator saves and runs."""
    lines = runbook.splitlines()
    try:
        start = lines.index(_RECIPE_FIRST_LINE)
    except ValueError as exc:
        raise AssertionError(
            "the runbook's restore recipe must be a SCRIPT FILE of its own "
            "(a code block opening with the shebang, saved to disk and run "
            "with bash) — never a paste into the interactive session"
        ) from exc
    recipe: list[str] = []
    end = len(lines)
    for idx, line in enumerate(lines[start:], start=start):
        if line.startswith("    "):
            recipe.append(line[4:])
        elif line.strip() == "":
            recipe.append("")
        else:
            end = idx
            break
    while recipe and recipe[-1] == "":
        recipe.pop()
    return recipe, lines[:start] + lines[end:]


def _recipe_block(runbook: str) -> str:
    recipe, _ = _recipe_lines(runbook)
    return "\n".join(recipe) + "\n"


class TestTheRunbookScriptFileRecipeP333:
    def test_b1_the_recipe_is_a_script_file_with_the_err_trap(self) -> None:
        runbook = _runbook()
        recipe = _recipe_block(runbook)
        assert "trap 'docker start z_sandbox_api' ERR" in recipe, (
            "the recipe must carry the ERR trap that brings the api back "
            "on ANY failing command (a failed `test` under `set -e` "
            "otherwise exits silently with the api stopped)"
        )
        # the strictness lives INSIDE the file — the operator's own
        # shell is never put under set -e
        assert "set -euo pipefail" in recipe
        assert recipe.index("set -euo pipefail") < recipe.index("docker stop z_sandbox_api")
        assert recipe.index("trap 'docker start z_sandbox_api' ERR") < recipe.index(
            "docker stop z_sandbox_api"
        ), "the trap must be armed BEFORE the api is stopped"
        # the file is saved and RUN — the P330 order is unchanged
        assert "bash /tmp/z_sandbox_restore.sh" in runbook
        for step in (
            "docker stop z_sandbox_api",
            "dump_restore_names.sql",
            "dropdb -U ledgersg --if-exists test_ledgersg_dev_restore",
            "RENAME TO ledgersg_dev",
            "RENAME TO test_ledgersg_dev",
            "z-sandbox-loopback-forwarder.py",
        ):
            assert step in recipe, f"the recipe lost a P330 step: {step}"

    def test_b2_the_interactive_set_e_instruction_is_gone(self) -> None:
        """The pre-P333 step 0 text — ``set -euo pipefail for the whole
        session`` pasted into the interactive shell — must be gone, and
        the directive must appear ONLY inside the script file."""
        runbook = _runbook()
        assert "for the whole session" not in runbook, (
            "the runbook still instructs pasting set -euo pipefail into "
            "the interactive session"
        )
        _, outside = _recipe_lines(runbook)
        outside_text = "\n".join(outside)
        # the DIRECTIVE (a command line) exists only inside the recipe;
        # the prose may NAME it while describing the defect
        directives = [
            line for line in outside
            if line.strip().startswith(("set -euo pipefail", "set -eu", "set -o pipefail"))
        ]
        assert not directives, (
            "set -euo pipefail must be issued only inside the script-file "
            f"recipe, never as an instruction to the interactive shell: {directives}"
        )
        assert "on any abort" in outside_text.lower(), (
            "the prose must state the abort protocol: on any abort the api "
            "is restarted by the trap (docker start z_sandbox_api)"
        )
        assert "docker start z_sandbox_api" in outside_text

    def test_b3_the_recipe_parses_under_bash(self, tmp_path: pathlib.Path) -> None:
        recipe = tmp_path / "z_sandbox_restore.sh"
        recipe.write_text(_recipe_block(_runbook()), encoding="utf-8")
        proc = subprocess.run(
            ["bash", "-n", str(recipe)], capture_output=True, text=True, timeout=60
        )
        assert proc.returncode == 0, proc.stderr

    def test_b4_a_failed_test_restarts_the_api_and_exits_non_zero(
        self, tmp_path: pathlib.Path
    ) -> None:
        """THE behaviour: the recipe runs with a recording ``docker``
        fake that answers nothing, so step 2's first census ``test``
        fails. The ERR trap must bring the api back BEFORE the script
        exits (nothing runs after the failed assertion), the exit is
        non-zero, and the abort is announced — never a silent exit."""
        log = tmp_path / "docker_calls.log"
        # the recipe's /tmp paths are redirected into the test's own dir
        recipe = tmp_path / "recipe.sh"
        recipe.write_text(
            _recipe_block(_runbook()).replace("/tmp/", str(tmp_path) + "/"),
            encoding="utf-8",
        )
        wrapper = tmp_path / "run.sh"
        wrapper.write_text(
            'docker() { printf "%s\\n" "$*" >> "$FAKE_LOG"; return 0; }\n'
            'source "$RECIPE"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(
            ["bash", str(wrapper)],
            env={"PATH": "/usr/bin:/bin", "FAKE_LOG": str(log), "RECIPE": str(recipe)},
            capture_output=True, text=True, timeout=60,
        )
        assert proc.returncode != 0, "a failed assertion must abort the recipe"
        calls = log.read_text(encoding="utf-8").splitlines()
        assert calls[0] == "stop z_sandbox_api"
        assert calls[-1] == "start z_sandbox_api", calls
        assert calls.count("start z_sandbox_api") == 1
        # the failed assertion is step 2's first census test — the
        # replay (step 3) and the drop (step 5) were never reached
        assert not any("dropdb" in c for c in calls), calls
        assert not any("RENAME TO" in c for c in calls), calls
        assert "ABORTED" in proc.stderr, proc.stderr

    def test_b5_the_success_path_runs_the_recipe_own_api_start(
        self, tmp_path: pathlib.Path
    ) -> None:
        """The control: with a ``docker`` fake that satisfies every
        assertion, the recipe runs to its end — the api start is
        step 6's own (the trap never fired), the forwarder is re-applied,
        and the exit is 0 with no abort message."""
        log = tmp_path / "docker_calls.log"
        recipe = tmp_path / "recipe.sh"
        recipe.write_text(
            _recipe_block(_runbook())
            .replace("/tmp/", str(tmp_path) + "/")
            # the operator substitutes the redis password (the
            # placeholder is a redirection if pasted literally)
            .replace("<the redis password>", "test_redis_password"),
            encoding="utf-8",
        )
        # the fake answers the census/policy shapes the recipe asserts on
        wrapper = tmp_path / "run.sh"
        wrapper.write_text(
            "docker() {\n"
            '  printf "%s\\n" "$*" >> "$FAKE_LOG"\n'
            '  case "$*" in\n'
            "    *'grep -c ^CREATE DATABASE'*) echo 2 ;;\n"
            "    *restore_restore*) echo 0 ;;\n"
            "    *information_schema.tables*) echo 48 ;;\n"
            "    *pg_policies*) echo 158 ;;\n"
            # P336/D5: the quarantine census answers no surviving live name
            "    *'pg_database WHERE datname IN'*) echo 0 ;;\n"
            "    *core.organisation*) echo 10 ;;\n"
            "  esac\n"
            "  return 0\n"
            "}\n"
            'source "$RECIPE"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(
            ["bash", str(wrapper)],
            env={"PATH": "/usr/bin:/bin", "FAKE_LOG": str(log), "RECIPE": str(recipe)},
            capture_output=True, text=True, timeout=60,
        )
        assert proc.returncode == 0, proc.stderr
        assert "ABORTED" not in proc.stderr, proc.stderr
        calls = log.read_text(encoding="utf-8").splitlines()
        assert calls.count("start z_sandbox_api") == 1, calls
        assert any("z-sandbox-loopback-forwarder.py" in c for c in calls), calls
        renames = [c for c in calls if "RENAME TO" in c]
        # P336/D5: four renames — the live pair's quarantine, then the
        # restores into the live names; no live database is dropped
        assert len(renames) == 4, calls
        assert not any(
            "dropdb" in c and "ledgersg_dev_restore" not in c and "_quarantine_" not in c
            for c in calls
        ), calls
        # the order: replay -> census/parity reads -> quarantine -> rename -> api start
        replay_at = next(i for i, c in enumerate(calls) if "-f " in c and "psql" in c)
        quarantine_at = next(
            i for i, c in enumerate(calls) if "_quarantine_" in c and "RENAME TO" in c
        )
        assert replay_at < quarantine_at < calls.index("start z_sandbox_api")

    def test_b6_a_missing_live_database_skips_the_parity_test(
        self, tmp_path: pathlib.Path
    ) -> None:
        """The recipe's step 4 carries the recovery script's own G1(a)
        rule: when the LIVE dev database cannot be read (missing — the
        disaster this runbook exists for), the data-parity test is
        SKIPPED with a message and the census + policy assertions carry
        the verification — a correct restore is not stopped by psql's
        error string."""
        log = tmp_path / "docker_calls.log"
        recipe = tmp_path / "recipe.sh"
        recipe.write_text(
            _recipe_block(_runbook())
            .replace("/tmp/", str(tmp_path) + "/")
            .replace("<the redis password>", "test_redis_password"),
            encoding="utf-8",
        )
        wrapper = tmp_path / "run.sh"
        wrapper.write_text(
            "docker() {\n"
            '  printf "%s\\n" "$*" >> "$FAKE_LOG"\n'
            '  case "$*" in\n'
            "    *'grep -c ^CREATE DATABASE'*) echo 2 ;;\n"
            "    *restore_restore*) echo 0 ;;\n"
            "    *information_schema.tables*) echo 48 ;;\n"
            "    *pg_policies*) echo 158 ;;\n"
            # P336/D5: the quarantine census answers no surviving live name
            "    *'pg_database WHERE datname IN'*) echo 0 ;;\n"
            # the LIVE read answers psql's silence (its error goes to
            # stderr); the restore read answers a count
            "    *'-d ledgersg_dev -tAc'*organisation*) return 1 ;;\n"
            "    *core.organisation*) echo 10 ;;\n"
            "  esac\n"
            "  return 0\n"
            "}\n"
            'source "$RECIPE"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(
            ["bash", str(wrapper)],
            env={"PATH": "/usr/bin:/bin", "FAKE_LOG": str(log), "RECIPE": str(recipe)},
            capture_output=True, text=True, timeout=60,
        )
        assert proc.returncode == 0, proc.stderr
        assert "SKIPPED" in proc.stderr and "parity" in proc.stderr, proc.stderr
        assert "ABORTED" not in proc.stderr, proc.stderr
        calls = log.read_text(encoding="utf-8").splitlines()
        # P336/D5: the quarantine pair + the restores into place
        assert len([c for c in calls if "RENAME TO" in c]) == 4, calls
        assert calls.count("start z_sandbox_api") == 1, calls
