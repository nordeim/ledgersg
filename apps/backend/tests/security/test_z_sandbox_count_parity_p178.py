"""P178 / Leg B — the z-sandbox count parity: the mirror's expected
totals must track the corpus-truth manifest.

The ``docker/`` z-sandbox's own purpose (the P166/P167 design brief:
"mirror the sandbox environment for testing as close as possible so
the same test results can be validated independently") requires the
runner's + the README's expected suite totals to track
``scripts/status_manifest.json`` — the mirror runs the SAME suites
from the SAME mounted tree, so the honest expectation IS the
manifest count. At the P178 base the pins were three sprints stale:
``run_z_sandbox_tests.sh`` said backend 2931 / web 1075 (the
P175-era counts) and ``docker/README.md``'s "Expected suite totals"
row repeated them (its provenance row even carried the older
session_349 "2940 passed" number) — while the manifest said
3000/1118/86 (badge 4204). Nothing gated the drift: the P141
cross-cluster coherence gate polices the compose stack, the corpus
gate polices the main tree, and the mirror's own pins sat outside
both. This suite closes that gap.

The contract this file pins (RED first, then GREEN):

- **The runner's backend expectation == the manifest's backend
  count** (the "expect N passed" log lines in
  ``docker/run_z_sandbox_tests.sh``).
- **The runner's web expectation == the manifest's web_unit count.**
- **The README's "Expected suite totals" row == the manifest pair**
  (the live mirror-run provenance row is a dated historical record
  and is exempt — it records WHEN a live run last happened, never
  what to expect).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from django.test import TestCase

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent
RUNNER = REPO / "docker" / "run_z_sandbox_tests.sh"
README = REPO / "docker" / "README.md"
MANIFEST = REPO / "scripts" / "status_manifest.json"


def _manifest() -> dict[str, int]:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {
        "backend": int(data["backend"]),
        "web_unit": int(data["web_unit"]),
        "e2e": int(data["e2e"]),
    }


class TestTheRunnerTracksTheManifestP178(TestCase):
    """``docker/run_z_sandbox_tests.sh`` — the five count spots."""

    def _counts(self) -> dict[str, list[int]]:
        src = RUNNER.read_text(encoding="utf-8")
        backend = [
            int(m.group(1))
            for m in re.finditer(
                r"(?:backend|pytest)[^\n]*expect (\d+) passed", src
            )
        ]
        web = [
            int(m.group(1))
            for m in re.finditer(
                r"(?:web|vitest)[^\n]*expect (\d+) passed", src
            )
        ]
        e2e = [
            int(m.group(1))
            for m in re.finditer(
                r"(?:e2e)[^\n]*expect (\d+) passed", src
            )
        ]
        return {"backend": backend, "web": web, "e2e": e2e}

    def test_the_runner_exists_and_pins_all_three(self) -> None:
        counts = self._counts()
        for kind in ("backend", "web", "e2e"):
            self.assertTrue(
                counts[kind], f"the runner must pin the {kind} expectation"
            )

    def test_backend_expectation_matches_the_manifest(self) -> None:
        manifest = _manifest()
        counts = self._counts()
        self.assertTrue(counts["backend"])
        for value in counts["backend"]:
            self.assertEqual(
                value,
                manifest["backend"],
                f"the runner's backend expectation ({value}) must track "
                f"the manifest ({manifest['backend']}) — the mirror runs "
                f"the same suites from the same mounted tree",
            )

    def test_web_expectation_matches_the_manifest(self) -> None:
        manifest = _manifest()
        counts = self._counts()
        self.assertTrue(counts["web"])
        for value in counts["web"]:
            self.assertEqual(
                value,
                manifest["web_unit"],
                f"the runner's web expectation ({value}) must track the "
                f"manifest ({manifest['web_unit']})",
            )

    def test_e2e_expectation_matches_the_manifest(self) -> None:
        manifest = _manifest()
        counts = self._counts()
        self.assertTrue(counts["e2e"])
        for value in counts["e2e"]:
            self.assertEqual(
                value,
                manifest["e2e"],
                f"the runner's e2e expectation ({value}) must track the "
                f"manifest ({manifest['e2e']})",
            )


class TestTheReadmeTracksTheManifestP178(TestCase):
    """``docker/README.md`` — the "Expected suite totals" row (the
    provenance row is a dated historical record and is exempt)."""

    def test_the_expected_totals_row_matches_the_manifest(self) -> None:
        manifest = _manifest()
        src = README.read_text(encoding="utf-8")
        m = re.search(
            r"Expected suite totals[^:]*: backend \*\*(\d+)"
            r"\s*passed\*\* · web \*\*(\d+)\s*passed",
            src,
        )
        self.assertIsNotNone(
            m, "the README must carry the 'Expected suite totals' row"
        )
        assert m is not None  # for the type checker
        self.assertEqual(
            int(m.group(1)),
            manifest["backend"],
            f"the README's expected backend total ({m.group(1)}) must "
            f"track the manifest ({manifest['backend']})",
        )
        self.assertEqual(
            int(m.group(2)),
            manifest["web_unit"],
            f"the README's expected web total ({m.group(2)}) must track "
            f"the manifest ({manifest['web_unit']})",
        )

    def test_the_readme_notes_the_manifest_tracking_doctrine(self) -> None:
        """The re-pin gains the clarifying note: the expected totals
        track the manifest (the static truth); the provenance row
        records the live-run history (dated, never re-based)."""
        src = README.read_text(encoding="utf-8")
        self.assertIn(
            "status_manifest.json",
            src,
            "the README's expected-totals row must name the manifest as "
            "its source of truth (the count-parity doctrine)",
        )
