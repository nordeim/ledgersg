"""P160 / Leg A — the honest-gate repair: the P159 lint debt.

The P159 verification matrix claimed "ruff 0" while the tree at base
carried 15 errors from that sprint's own additions (7×E501 on the
lockout-marker comments in ``auth_service.py`` + E501/S603/S607 in the
four P159 test files). The mechanical selector (the closed-class gate)
was honestly 0 — the P159 session ran IT and reported it as the bare
``ruff check .`` gate. A gate that passes while the tree is dirty is
not a gate; this suite pins BOTH invocations so the next sprint's
verification line cannot overclaim again.

The contract this file pins (RED first, then GREEN):

- **The bare gate is clean**: ``ruff check .`` (the ``make lint``
  target's own invocation, from ``apps/backend``) exits 0.
- **The mechanical selector stays clean**: the closed-class gate the
  P59/P61 registers built holds at 0 — the debt fix may not regress
  the standing gate either.
- **The per-file-ignores block carries the test-tree subprocess
  allowance**: the four P159 gate-running tests execute
  ``scripts/atomic_error_lint_p159.py`` and ``git`` subprocesses BY
  DESIGN; S603/S607 join the existing test-tree allowance scoped to
  ``**/tests/**`` only (a production subprocess shape still fails).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from django.test import TestCase

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent

# The closed-class selector (the Makefile lint-mechanical target's own
# list — the P59+P61 registers; E501/S603/S607 are NOT in it).
MECHANICAL_SELECT = (
    "W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,"
    "N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,"
    "SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108"
)


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 — the gate-running probe's own invocation
        args,
        cwd=BACKEND,
        capture_output=True,
        text=True,
        check=False,
    )


def _ruff_bin() -> str:
    """P324/L-2 (r5): the ruff binary — resolved beside the RUNNING
    interpreter first (the venv-portable shape; a venv at any path
    runs the gate), the repo-venv path stays the fallback."""
    beside = Path(sys.executable).parent / "ruff"
    if beside.is_file():
        return str(beside)
    return str(BACKEND / ".venv" / "bin" / "ruff")


class TestTheBareLintGateIsCleanP160(TestCase):
    """``ruff check .`` — the invocation the P159 verification named."""

    def test_the_bare_gate_exits_zero(self) -> None:
        ruff = _ruff_bin()
        result = _run([ruff, "check", "."])
        self.assertEqual(
            result.returncode,
            0,
            "the bare `ruff check .` gate must be clean — the P159 debt:\n"
            + result.stdout[-4000:],
        )

    def test_the_mechanical_selector_stays_zero(self) -> None:
        ruff = _ruff_bin()
        result = _run(
            [ruff, "check", "--select", MECHANICAL_SELECT, "apps", "common", "config", "tests"]
        )
        self.assertEqual(result.returncode, 0, result.stdout[-4000:])


class TestTheTestTreeAllowanceIsScopedP160(TestCase):
    """The S603/S607 allowance joins the per-file-ignores block — scoped
    to the test trees ONLY (the production subprocess shape still
    fails the gate)."""

    def test_the_per_file_ignores_block_names_the_classes(self) -> None:
        pyproject = (BACKEND / "pyproject.toml").read_text(encoding="utf-8")
        # the existing test-tree allowance line gains the two classes
        self.assertIn('"**/tests/**" = [', pyproject)
        block = pyproject.split('"**/tests/**" = [')[1].split("]")[0]
        self.assertIn("S603", block, "S603 joins the test-tree allowance")
        self.assertIn("S607", block, "S607 joins the test-tree allowance")

    def test_the_marker_comments_survive_the_rewrap(self) -> None:
        """The E501 fix folds the marker lines — the documented escape
        hatch's TEXT must survive verbatim (the lint gate greps for the
        marker token; the explanation rides the folded continuation)."""
        src = (BACKEND / "apps" / "core" / "services" / "auth_service.py").read_text(
            encoding="utf-8"
        )
        count = src.count("# atomic-commit-intent:")
        self.assertGreaterEqual(
            count, 7, "all seven lockout-site markers survive the fold"
        )
        lines = src.splitlines()
        long_lines = [ln for ln in lines if len(ln) > 100 and "atomic-commit-intent" in ln]
        self.assertEqual(
            long_lines,
            [],
            f"the marker lines must fold under the 100-col limit: {long_lines}",
        )
