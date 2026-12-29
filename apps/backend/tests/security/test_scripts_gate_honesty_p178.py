"""P178 / Leg A — the third gate's honesty pin: the lint-scripts target.

The P160 gate-honesty suite pinned the TWO invocations the P159
verification matrix had conflated (the bare ``ruff check .`` + the
mechanical closed-class selector). The THIRD Makefile target —
``lint-scripts``, the repo-root ``scripts/`` profile whose own
selector INCLUDES E501 — was never pinned, and it is standing-RED:
49 violations at the P178 base (44 already present at the P176 and
P177 bases), while the P176/P177 verification matrices claimed "ruff
0 all three gates" (the sessions' third gate was the repo-root
DEFAULT profile — ``ruff check scripts/`` — whose default E4/E7/E9/F
rule set excludes E501, so it passes). The Makefile's own comment
("a gate nobody runs is a rubber stamp") is the indictment; this
suite pins the actual target so the next sprint's verification line
cannot overclaim again.

The contract this file pins (RED first, then GREEN):

- **The lint-scripts gate is clean**: the Makefile target's exact
  invocation — ``ruff check --select <closed set incl. E501>
  ../../scripts`` from ``apps/backend`` — exits 0.
- **The wrap-pair-data convention carries its noqa headers**: every
  ``bump_status_corpus_p*.py`` script (the corpus replace-pair
  strings ARE the long-line data — the P59 wrap-scripts class)
  carries the file-level ``# ruff: noqa: E501`` header, so the
  convention is greppable and the family cannot silently regress.
- **The two wrapped stragglers stay folded**: the UUID-regex line in
  ``e2e_endpoint_freq_p113.py`` and the import-block regex in
  ``p173_postfix.py`` sit under the 100-col limit via adjacent
  string-literal concatenation (the mechanically-safe fold).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from django.test import TestCase

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent
SCRIPTS = REPO / "scripts"

# The Makefile lint-scripts target's own selector (the P61 register +
# the P61/P154 E501 class) — E501 is the discriminating member here
# (the default profile excludes it; that exclusion is exactly how the
# gate drifted).
SCRIPTS_SELECT = (
    "W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,E501,"
    "S110,SIM105,F541"
)

# The wrap-pair-data family (the P59 convention's own class): every
# corpus-bump script whose business is long lines of replace-pair
# data. The glob is the honest shape — a future sprint's bump script
# joins the family and MUST carry the header (the row below fails
# until it does, which is the point).
BUMP_FAMILY = sorted(SCRIPTS.glob("bump_status_corpus_p*.py"))


def _ruff() -> str:
    """P324/L-2 (r5): resolved beside the RUNNING interpreter first
    (the venv-portable shape), the repo-venv path stays the fallback."""
    beside = Path(sys.executable).parent / "ruff"
    if beside.is_file():
        return str(beside)
    return str(BACKEND / ".venv" / "bin" / "ruff")


class TestTheScriptsLintGateIsCleanP178(TestCase):
    """The Makefile's own third target — the invocation the P176/P177
    verification lines named but never ran."""

    def test_the_lint_scripts_gate_exits_zero(self) -> None:
        result = subprocess.run(  # noqa: S603 — the gate-running probe's own invocation
            [_ruff(), "check", "--select", SCRIPTS_SELECT, str(SCRIPTS)],
            cwd=BACKEND,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            result.returncode,
            0,
            "the Makefile's `make lint-scripts` target must be clean — the "
            "P178 live find (the standing-RED third gate, 49 E501 violations "
            "the 'ruff 0 all three gates' claim never saw):\n"
            + result.stdout[-4000:],
        )


class TestTheWrapPairConventionCarriesItsHeadersP178(TestCase):
    """The P59 wrap-scripts convention, extended to the corpus-bump
    family: the file-level noqa header IS the documented allowance
    (a script whose business is long lines declares it at the top,
    greppably — never line-by-line)."""

    def test_the_bump_family_is_nonempty(self) -> None:
        # the family exists (P154 → the present); a glob that matches
        # nothing means the naming convention moved and this suite
        # must move with it
        self.assertGreaterEqual(
            len(BUMP_FAMILY), 9, "the corpus-bump family (P154→P177+)"
        )

    def test_every_bump_script_carries_the_file_level_noqa(self) -> None:
        missing = [
            path.name
            for path in BUMP_FAMILY
            if "# ruff: noqa: E501" not in path.read_text(encoding="utf-8")
        ]
        self.assertEqual(
            missing,
            [],
            f"every bump_status_corpus script must carry the file-level "
            f"'# ruff: noqa: E501' header (the P59 wrap-pair-data "
            f"convention): missing in {missing}",
        )

    def test_the_two_stragglers_stay_folded(self) -> None:
        """The two non-family scripts' long lines were WRAPPED (adjacent
        string-literal concatenation), never noqa'd — the fold is the
        contract (their lines are regex data a fold cannot corrupt)."""
        for name in ("e2e_endpoint_freq_p113.py", "p173_postfix.py"):
            path = SCRIPTS / name
            self.assertTrue(path.exists(), f"{name} must exist")
            long_lines = [
                (i, ln)
                for i, ln in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), start=1
                )
                if len(ln) > 100
            ]
            self.assertEqual(
                long_lines,
                [],
                f"{name} must stay under the 100-col limit: {long_lines}",
            )
