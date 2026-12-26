"""P228 / Leg A — the corpus-pins gate (W7): the four public/doc
surfaces the P226/P227 corpus sweeps missed, pinned to the manifest.

The finding (confirmed at source this session): the poster's
stat-note still reads "3,777 backend (pytest)" (the P215-era figure
— the manifest says 3,947 and the tile above it says 5,347, a
self-contradicting public surface); the poster's foot-prov still
cites "P182" (seven waves stale); the poster's top comment still
reads "backend 3868 · badge 5253"; and the README's frontend row
still splits the e2e family "15 always-green no-backend + 66
backend-gated" (its own headline says 86; the manifest says 15/71).

The fix: the four surfaces re-aim to the manifest + the latest plan,
and THIS gate pins them (the p213/p225 family widened — the drift
class dies).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
README = REPO / "README.md"
POSTER = REPO / "docs" / "ledgersg_poster.html"
MANIFEST = REPO / "scripts" / "status_manifest.json"
HOSTINGER_SKILL = (
    REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md"
)


# P235: the typed shape (the tests-tree mypy slice)
def _manifest() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    # P310/F3 (the fresh-eyes A-5 row): the pin's own manifest reads
    # answer a CLEAN refusal — a missing key never crashes the corpus
    # gate with a bare KeyError (the diagnostics the fossil class
    # deserves).
    required = ("backend", "badge_total", "web_unit", "e2e")
    missing = [k for k in required if k not in data]
    if missing:
        raise AssertionError(
            f"the status manifest is missing its key(s) "
            f"{', '.join(missing)} — the corpus pins read them"
        )
    return data


def _latest_plan() -> int:
    """The docs/ register's latest plan number (the p213 pattern)."""
    plans = [
        int(m.group(1))
        for m in (
            re.match(r"REMEDIATION_PLAN_\d{4}-\d{2}-\d{2}_P(\d+)\.md", p.name)
            for p in (REPO / "docs").glob("REMEDIATION_PLAN_*.md")
        )
        if m
    ]
    assert plans, "the docs/ register carries the plan files"
    return max(plans)


class TestCorpusPinsP228:
    """W7: the four surfaces, pinned to the manifest + the register."""

    def test_the_poster_stat_note_carries_the_manifest_backend_count(
        self,
    ) -> None:
        """THE W7 ROW (a): the stat-note's backend figure must read
        the manifest's backend count (3,947 — not the stale 3,777
        that contradicts the 5,347 tile above it)."""
        m = _manifest()
        text = POSTER.read_text(encoding="utf-8")
        note = re.search(r"(\d[\d,]*) backend \(pytest\)", text)
        assert note, "the poster's stat-note must carry the backend figure"
        assert int(note.group(1).replace(",", "")) == m["backend"], (
            f"the poster's stat-note reads {note.group(1)} — the "
            f"manifest says {m['backend']} (re-aim with the corpus, "
            "the same commit)"
        )

    def test_the_poster_foot_prov_names_the_latest_plan(self) -> None:
        """THE W7 ROW (b): the foot-prov's wave label must name the
        register's latest plan (the stale P182 dies)."""
        latest = _latest_plan()
        text = POSTER.read_text(encoding="utf-8")
        prov = re.search(r"Figures: scripts/status_manifest\.json · P(\d+)", text)
        assert prov, "the poster's foot-prov must carry the wave label"
        assert int(prov.group(1)) == latest, (
            f"the poster's foot-prov reads P{prov.group(1)} — the "
            f"docs/ register's latest plan is P{latest} (re-aim with "
            "the wave, the same commit)"
        )

    def test_the_readme_frontend_row_splits_the_e2e_family_correctly(
        self,
    ) -> None:
        """THE W7 ROW (c): the README frontend row's gated split must
        read the manifest's e2e_gated (71 — not the stale 66 that
        breaks its own 15+66 ≠ 86 headline)."""
        m = _manifest()
        text = README.read_text(encoding="utf-8")
        row = re.search(
            r"\| \*\*Frontend\*\* \|[^|]*\|[^|]*\| 16 pages, \*\*"
            r"\d+ unit tests \+ \d+ e2e\*\* \(\d+ always-green no-backend "
            r"\+ (\d+) backend-gated",
            text,
        )
        assert row, "the frontend row must carry the e2e gated split"
        assert int(row.group(1)) == m["e2e_gated"], (
            f"the README frontend row's gated split reads "
            f"{row.group(1)} — the manifest says {m['e2e_gated']} "
            "(the row's own headline must add up)"
        )

    def test_the_poster_top_comment_carries_the_manifest_figures(
        self,
    ) -> None:
        """THE W7 ROW (d): the top comment's backend figure must read
        the manifest (the stale 3868/5253 pair dies)."""
        m = _manifest()
        text = POSTER.read_text(encoding="utf-8")
        comment = re.search(
            r"backend (\d+) · web (\d+) · e2e (\d+) "
            r"\(\d+ always \+ (\d+) gated\) · badge (\d+)",
            text,
        )
        assert comment, "the poster's top comment must carry the figures"
        assert int(comment.group(1)) == m["backend"], (
            f"the poster top-comment's backend figure reads "
            f"{comment.group(1)} — the manifest says {m['backend']}"
        )
        assert int(comment.group(5)) == m["badge_total"], (
            f"the poster top-comment's badge figure reads "
            f"{comment.group(5)} — the manifest says {m['badge_total']}"
        )

    def test_the_hostinger_arithmetic_row_re_derives_with_the_manifest(
        self,
    ) -> None:
        """P309/Wave D (the fresh-eyes F-2 — the P302-F6 fossil
        class recurring because the row was un-pinned): the single-
        test drill row's summand must satisfy summand + 1 == the
        manifest's backend count — the blanket-replace sweeps move
        the total but forget the summand; this pin answers RED at
        the fossil and forces the re-derivation every wave."""
        m = _manifest()
        text = HOSTINGER_SKILL.read_text(encoding="utf-8")
        row = re.search(
            r"# \u2192 (\d+) passed \+ this 1 = (\d+)/(\d+)",
            text,
        )
        assert row, (
            "the Hostinger drill row must carry its arithmetic "
            "(the summand re-derives with every wave per the P226 "
            "arithmetic-rows doctrine)"
        )
        summand, total, denominator = (
            int(row.group(1)), int(row.group(2)), int(row.group(3))
        )
        assert total == m["backend"], (
            f"the Hostinger row's total reads {total} — the manifest "
            f"says {m['backend']} (re-aim with the corpus, the same "
            "commit)"
        )
        assert summand + 1 == total, (
            f"the Hostinger row's summand reads {summand} while the "
            f"total reads {total} — the summand re-derives with "
            "every wave (the P302-F6 fossil class, now pinned: the "
            "P308 blanket-replace moved the total but not the "
            "summand)"
        )
        # P310/F3 (the fresh-eyes A-5 row): the row's denominator (the
        # post-run `/NNNN` figure) re-derives too — a drifted
        # denominator is the same fossil class half-pinned shut.
        assert denominator == total, (
            f"the Hostinger row's denominator reads {denominator} "
            f"while the total reads {total} — the post-run figure "
            "re-derives with every wave"
        )
