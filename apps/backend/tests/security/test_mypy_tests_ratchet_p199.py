"""P199 — the mypy tests ratchet: the two-tree convention upgraded.

The P57 ratchet's own docstring held the tests tree OUTSIDE every gate
("the tests' verification is the pytest suite itself") — the P183 era
measured the debt at 4045 errors / 275 files and it grew untracked to
4647 / 325 at this tree (the cycle's own measure). Nothing stopped it
growing. P199 pins it: the tests tree gets its own shrink-only ratchet
(the P57 doctrine extended — the count may never grow, only shrink),
the first mechanical shrink slice lands in-step (the AST annotator's
``-> None`` pass, behavior-invariant by construction), and the tail
beyond the mechanical class stays in the forward register.
"""

from __future__ import annotations

from pathlib import Path

from django.test import TestCase

REPO = Path(__file__).resolve().parents[4]
PIN = REPO / "scripts" / ".mypy_tests_baseline"
RATCHET = REPO / "scripts" / "mypy_ratchet.py"
MAKEFILE = REPO / "apps" / "backend" / "Makefile"


class TestMypyTestsRatchetP199(TestCase):
    """The ratchet's three artifacts: the pin, the scope, the gate."""

    def test_pin_file_exists_and_parses(self) -> None:
        """The tests-tree baseline pin exists and is a non-negative int.

        The count is computed by execution and re-pinned ONLY on the
        honest shrink commits (the P57 ``--update-baseline`` doctrine,
        never upward).
        """
        self.assertTrue(PIN.exists(), f"missing pin: {PIN}")
        raw = PIN.read_text().strip()
        self.assertTrue(raw.isdigit(), f"pin is not an int: {raw!r}")
        # the P199 birth measure: 4647 errors / 325 files pre-slice;
        # the pin after the mechanical slice is BELOW that head
        self.assertLessEqual(int(raw), 4647, "the pin may never exceed the birth measure")

    def test_ratchet_script_carries_the_tests_scope(self) -> None:
        """The ratchet exposes the tests-tree scope (the --tests flag)
        reading the second pin file."""
        source = RATCHET.read_text()
        self.assertIn("--tests", source, "the ratchet lacks the --tests scope")
        self.assertIn(".mypy_tests_baseline", source, "the ratchet lacks the tests pin file")

    def test_makefile_carries_the_gate(self) -> None:
        """The Makefile exposes ``lint-mypy-tests`` beside the product
        gate (the P178 Makefile-source-pin pattern)."""
        source = MAKEFILE.read_text()
        self.assertIn("lint-mypy-tests", source, "the Makefile lacks the tests gate")
        self.assertIn(
            "mypy_ratchet.py --tests", source, "the gate calls the ratchet's tests scope"
        )
