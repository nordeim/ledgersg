"""P233 / Leg A — the corpus-pins extension (the unpinned-surface
drift class dies; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P233.md``).

The finding (confirmed at source this session, surface-by-surface):
the PINNED surfaces (the manifest, the README badge, the AGENTS/PAD
status notes, the CHANGELOG head, the docker expect-rows, the
poster, the session log) all hold the P232 figures — but the
UNPINNED sub-rows drift by whole eras:

- README's breakdown table Frontend row: "1242 passing (151 files"
  (the manifest says 1314/160);
- README's breakdown table E2E row: "85 specs (15 always + 70
  backend-gated)" (the manifest says 86, 15+71);
- README's exec block: "npm test # Vitest unit suite (795 tests,
  97 files", "38 backend-gated specs skip", "all 53 tests";
- DEPLOYMENT §9's vitest row: "845 vitest tests (101 files";
- the sandbox-setup SKILL's header: "backend pytest (4036/0F/0S —
  the P231 count";
- AGENTS.md + PAD version cells: "Version: 3.99.49" (the P216
  re-aim; the CHANGELOG is 16 waves ahead).

The fix: the surfaces re-aim (the corpus bump) + THIS gate pins
them to the manifest (and the CHANGELOG's version for the cells) —
the p84/p228 family widened; the next count change without a
matching surface edit FAILS the suite.

The deliberate NON-pins: CLAUDE.md's header (the self-declared N-3
head-drift doctrine — it POINTS at the manifest by design) and the
API guide's own version counter (its documented offset convention).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
README = REPO / "README.md"
DEPLOYMENT = REPO / "docs" / "DEPLOYMENT.md"
SETUP_SKILL = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
AGENTS = REPO / "AGENTS.md"
PAD = REPO / "Project_Architecture_Document.md"
CLAUDE = REPO / "CLAUDE.md"
CHANGELOG = REPO / "CHANGELOG.md"
MANIFEST = REPO / "scripts" / "status_manifest.json"


def _manifest() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return data


def _changelog_head_version() -> str:
    """The CHANGELOG's top entry version (the cells' source of
    truth — the plan/session-log convention)."""
    match = re.search(r"^## \[(\d+\.\d+\.\d+)\]", CHANGELOG.read_text(encoding="utf-8"), re.M)
    assert match, "the CHANGELOG must carry a versioned head entry"
    return match.group(1)


class TestCorpusPinsP233:
    """The unpinned surfaces, pinned to the manifest."""

    def test_g1_the_readme_breakdown_rows_carry_the_manifest(self) -> None:
        """The README's test-suite breakdown table: the Frontend row
        carries the manifest's web count + file count; the E2E row
        carries the manifest's totals with the always/gated split
        adding up."""
        m = _manifest()
        text = README.read_text(encoding="utf-8")
        frontend = re.search(
            r"\| \*\*Frontend Unit Tests\*\* \| (\d+) passing \((\d+) files",
            text,
        )
        assert frontend, "the Frontend row must carry count (files"
        assert int(frontend.group(1)) == m["web_unit"], (
            f"the README Frontend row reads {frontend.group(1)} — the manifest says {m['web_unit']}"
        )
        e2e = re.search(
            r"\| \*\*E2E Specs\*\* \| (\d+) specs \((\d+) always \+ "
            r"(\d+) backend-gated\)",
            text,
        )
        assert e2e, "the E2E row must carry the always/gated split"
        assert int(e2e.group(1)) == m["e2e"], (
            f"the README E2E row reads {e2e.group(1)} — the manifest says {m['e2e']}"
        )
        assert int(e2e.group(2)) == m["e2e_always"]
        assert int(e2e.group(3)) == m["e2e_gated"], (
            "the E2E row's gated split must read the manifest (the row's own headline must add up)"
        )

    def test_g2_the_readme_exec_block_carries_the_manifest(self) -> None:
        """The README's execution block: the ``npm test`` line's
        count + file count, the e2e skip count, and the e2e:full
        total — all from the manifest (the P73/P83-era figures died
        here for the last time)."""
        m = _manifest()
        text = README.read_text(encoding="utf-8")
        npm_test = re.search(
            r"npm test\s+# Vitest unit suite \((\d+) tests?, (\d+) files",
            text,
        )
        assert npm_test, "the npm test line must carry count + files"
        assert int(npm_test.group(1)) == m["web_unit"], (
            f"the npm test line reads {npm_test.group(1)} — the manifest says {m['web_unit']}"
        )
        skip = re.search(r"\((\d+) backend-gated specs skip", text)
        assert skip, "the e2e skip line must carry the gated count"
        assert int(skip.group(1)) == m["e2e_gated"], (
            f"the skip line reads {skip.group(1)} — the manifest says {m['e2e_gated']}"
        )
        full = re.search(r"npm run test:e2e:full\s+# all (\d+) tests", text)
        assert full, "the e2e:full line must carry the total"
        assert int(full.group(1)) == m["e2e"], (
            f"the e2e:full line reads {full.group(1)} — the manifest says {m['e2e']}"
        )

        # P297 in-flight find: PAD's own frontend expected-output block
        # had sat at the P48-era figures (92 files / 779 tests) for 100+
        # waves — unpinned by every gate in the family. The block now
        # carries the manifest's count (fixed in-step this wave; this
        # extension kills the class).
        pad = PAD.read_text(encoding="utf-8")
        pad_block = re.search(
            r"# Expected Output \(post-P\d+[^)]*\):\n"
            r"# Test Files: \d+ passed \(\d+\)\n"
            r"# Tests: (\d+) passed",
            pad,
        )
        assert pad_block, (
            "PAD's frontend expected-output block must carry the "
            "Test Files/Tests pair"
        )
        assert int(pad_block.group(1)) == m["web_unit"], (
            f"PAD's frontend block reads {pad_block.group(1)} — the "
            f"manifest says {m['web_unit']} (the P48-era stale-block "
            "class this extension kills)"
        )

    def test_g3_the_deployment_vitest_row_carries_the_manifest(self) -> None:
        """DEPLOYMENT §9's vitest row (the P90-M4 blind spot's own
        recurrence — the §9 row escaped the §7 pin): the count + file
        count from the manifest."""
        m = _manifest()
        text = DEPLOYMENT.read_text(encoding="utf-8")
        row = re.search(r"npm test\s+# (\d+) vitest tests \((\d+) files", text)
        assert row, "the DEPLOYMENT §9 vitest row must carry count + files"
        assert int(row.group(1)) == m["web_unit"], (
            f"the DEPLOYMENT §9 row reads {row.group(1)} — the manifest says {m['web_unit']}"
        )

    def test_g4_the_setup_skill_header_carries_the_manifest(self) -> None:
        """The sandbox-setup SKILL's own header promise ("the corpus
        re-aims with every wave") — the backend count from the
        manifest (the P231-era figure died here)."""
        m = _manifest()
        text = SETUP_SKILL.read_text(encoding="utf-8")
        head = re.search(r"backend pytest \((\d+)/0F/0S", text)
        assert head, "the setup SKILL header must carry the backend count"
        assert int(head.group(1)) == m["backend"], (
            f"the setup SKILL header reads {head.group(1)} — the manifest says {m['backend']}"
        )

    def test_g5_the_version_cells_match_the_changelog(self) -> None:
        """AGENTS.md + PAD's version cells carry the CHANGELOG's
        current version (the 3.99.49 P216-era lag died here). The
        API guide's own counter and CLAUDE's N-3 header stay
        deliberately unpinned (their documented conventions)."""
        version = _changelog_head_version()
        for doc in (AGENTS, PAD):
            text = doc.read_text(encoding="utf-8")
            cell = re.search(r">\s*\*\*Version\*\*:\s*(\d+\.\d+\.\d+)", text)
            assert cell, f"{doc.name} must carry a Version cell"
            assert cell.group(1) == version, (
                f"{doc.name}'s version cell reads {cell.group(1)} — the "
                f"CHANGELOG head says {version}"
            )

    def test_g6_the_changelog_head_claim_about_claude_matches_the_file(
        self,
    ) -> None:
        """P267: the CHANGELOG head entry's PROSE claim about
        CLAUDE's version (when it carries one) must equal CLAUDE.md's
        actual Version cell. The P266 wave claimed "CLAUDE 2.174.0"
        in its head entry while the commit bumped the file to
        2.173.0 — the claimed-vs-file drift class the corpus family
        was born to kill (the P233 doctrine: the unpinned-surface
        drift dies). CLAUDE's own header still stays deliberately
        unpinned (the N-3 head-drift doctrine — g5's own carve-out);
        THIS row pins only the CLAIM: a head entry that names a
        version must name the true one."""
        text = CHANGELOG.read_text(encoding="utf-8")
        entries = re.split(r"^## ", text, flags=re.M)
        assert len(entries) >= 2, "the CHANGELOG must carry a head entry"
        head = entries[1]  # the top entry's own body only
        claim = re.search(r"CLAUDE (\d+\.\d+\.\d+)", head)
        if claim is None:
            return  # the claim is optional prose — nothing to pin
        claude_text = CLAUDE.read_text(encoding="utf-8")
        cell = re.search(
            r">\s*\*\*Version\*\*:\s*(\d+\.\d+\.\d+)", claude_text
        )
        assert cell, "CLAUDE.md must carry a Version cell"
        assert claim.group(1) == cell.group(1), (
            f"the CHANGELOG head claims CLAUDE {claim.group(1)} but "
            f"CLAUDE.md's Version cell reads {cell.group(1)} — the "
            "claimed-vs-file drift (the P266 shape: prose that outruns "
            "the commit it describes)"
        )

    def test_g7_the_status_header_badge_matches_the_manifest(self) -> None:
        """P297/A: the At-P status-header line's badge token in BOTH
        AGENTS.md and PAD must equal the manifest's badge_total — the
        LAST unpinned count surface. The P296 re-pin updated PAD's
        status line (the counts) but left `badge 6565` — the P295
        value — while the manifest and AGENTS read 6588; no gate
        pinned the cell (p159 owns the Key Metrics ROW, g5 the
        version cells), exactly the unpinned-surface drift class
        this family exists to kill. The header line is re-pinned
        every wave, so the pin rides the manifest the re-pin already
        updates — it survives every future wave without editing."""
        m = _manifest()
        for doc in (AGENTS, PAD):
            text = doc.read_text(encoding="utf-8")
            badge = re.search(r"badge (\d{4})", text[:2000])
            assert badge, (
                f"{doc.name}'s status header must carry the badge token "
                "(the At-P line's `badge NNNN`)"
            )
            assert int(badge.group(1)) == m["badge_total"], (
                f"{doc.name}'s status-header badge reads {badge.group(1)} "
                f"— the manifest says {m['badge_total']} (the P296 shape: "
                "the counts flipped, the badge cell missed)"
            )
