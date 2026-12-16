"""P235 / Leg A — the corpus-pins extension, round three (the
surfaces the p233/p234 gate families still missed; the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P235.md``).

The findings (confirmed at source this session, surface-by-surface):

- the three CURRENT-status headers (AGENTS.md, PAD, README's P234
  milestone gate row) carry the mypy cell "0/0 + 3441/3441
  (tests)" — a FALSE-green claim: the same wave's session log
  records the tests-tree ratchet RED at 3564 vs the pinned 3441
  (the cell originates in the P234 bump script's own row template
  and was carried verbatim through the re-aim — the claim-vs-proof
  drift class). The P235 slice closes the drift; the cell becomes
  MANIFEST-PINNED (the manifest's new ``mypy_tests`` field);
- the AGENTS/PAD status cells say "ruff ×2 0" while the Makefile
  carries THREE ruff gates (lint, lint-mechanical, lint-scripts —
  all green) and the same-wave logs say "×3";
- ``docker/z_sandbox_last_refresh_summary.md``'s pointer names
  session_469/P232 — two waves stale (an unpinned surface, the
  exact drift class the pins exist to kill);
- the p234 p2 row pins the z-sandbox SKILL sentence's FIGURES but
  not its wave LABEL — a stale label with current figures would
  pass (the W10 gap). The manifest gains a ``wave`` field; the
  label becomes manifest-pinned.

The fix: the surfaces re-aimed + THIS gate pins them — the next
count change, re-pin, or wave landing without a matching surface
edit FAILS the suite.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
AGENTS = REPO / "AGENTS.md"
PAD = REPO / "Project_Architecture_Document.md"
README = REPO / "README.md"
Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"
Z_SANDBOX_SKILL = REPO / "docker" / "z-sandbox-tests-execution_SKILL.md"
MANIFEST = REPO / "scripts" / "status_manifest.json"


def _manifest() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return data


class TestCorpusPinsP235:
    def test_c1_the_status_headers_mypy_cell_is_manifest_pinned(self) -> None:
        """W5 — the false-green mypy cell dies: all three CURRENT-
        status headers carry the mypy cell at the manifest's
        ``mypy_tests`` value ("N/N (tests)" — measured/pin equal
        after the honest re-pin). Pre-fix: the cells say 3441/3441
        while the ratchet reads 3564."""
        m = _manifest()
        assert "mypy_tests" in m, (
            "the manifest carries the tests-ratchet count (the "
            "myth-of-the-green-cell fix — the count is now a pinned "
            "corpus surface)"
        )
        n = m["mypy_tests"]
        cell = f"mypy 0/0 + {n}/{n} (tests)"
        # README's Current Status table rows are multi-thousand-byte
        # lines — the living gate line sits past a 6k head window, so
        # the row searches the whole file for the CURRENT cell (the
        # dated milestone rows carry their own era's cells and can
        # never false-match the current count)
        for surface, name in ((AGENTS, "AGENTS.md"), (PAD, "PAD"), (README, "README.md")):
            text = surface.read_text(encoding="utf-8")
            head = text[:6000] if name != "README.md" else text
            assert cell in head, (
                f"{name}'s status header must carry the honest mypy "
                f"cell {cell!r} (the manifest-pinned count — the "
                "3441/3441 false-green cell died with the P235 slice)"
            )

    def test_c2_the_ruff_convention_is_three_gates(self) -> None:
        """W6 — the ×3 convention: the AGENTS/PAD status cells name
        all THREE ruff Makefile gates (lint, lint-mechanical,
        lint-scripts) — the "×2" stale counting convention dies."""
        for surface, name in ((AGENTS, "AGENTS.md"), (PAD, "PAD")):
            text = surface.read_text(encoding="utf-8")
            head = text[:6000]
            assert "ruff ×3 0" in head, (
                f"{name}'s status cell must read 'ruff ×3 0' — the "
                "Makefile's three ruff gates (lint, lint-mechanical, "
                "lint-scripts), the convention the same-wave logs carry"
            )

    def test_c3_the_z_summary_session_pointer_is_current(self) -> None:
        """W7 — the stale pointer dies: the z-sandbox refresh summary
        names the CURRENT session log + wave (manifest-coupled via
        the ``wave`` field). Pre-fix: session_469/P232 — two waves
        stale."""
        m = _manifest()
        assert "wave" in m, "the manifest carries the wave label"
        assert "session_log" in m, "the manifest carries the session log name"
        text = Z_SUMMARY.read_text(encoding="utf-8")
        assert m["session_log"] in text, (
            f"the z-sandbox summary must point at {m['session_log']} "
            "(the latest numbered session log)"
        )
        assert m["wave"] in text, (
            f"the z-sandbox summary must name the {m['wave']} wave"
        )
        assert "session_469" not in text, (
            "the two-waves-stale session_469 pointer is gone"
        )

    def test_c4_the_z_sandbox_skill_wave_label_is_manifest_pinned(self) -> None:
        """W10 — the label pin: the z-sandbox SKILL §0.1 target
        sentence's wave LABEL matches the manifest's ``wave`` field
        (a stale label with current figures now fails — the Y9
        recurrence class killed)."""
        m = _manifest()
        assert "wave" in m, "the manifest carries the wave label"
        text = Z_SANDBOX_SKILL.read_text(encoding="utf-8")
        match = re.search(
            r"the \*\*(P\d+)\*\* upstream brief", text
        )
        assert match, "the §0.1 target sentence must carry a wave label"
        assert match.group(1) == m["wave"], (
            f"the z-sandbox SKILL's target-sentence label must match "
            f"the manifest's wave field ({m['wave']}) — got "
            f"{match.group(1)}"
        )
