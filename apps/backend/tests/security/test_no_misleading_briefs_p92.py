"""P92 stale-brief gates — the brief family can no longer pose as current.

The README's Documentation Map directed coding agents and stakeholders
to AGENT_BRIEF.md / ACCOMPLISHMENTS.md — March-2026 snapshots claiming
"v2.4.0 / 321 tests / 714+ tests" — with no historical marker; the PAD
directory tree and the README's own tree did the same, and the backend
tree's BACKEND_STATUS.md still said "Phase 1 - Core Module (In
Progress)" in December. Any agent landing there reads a project ninety
sprints behind the truth. The corpus gate (test_no_status_corpus_drift_p84.py)
pins the CURRENT surfaces but never forbade the STALE ones from
presenting themselves as current — this gate closes exactly that half.

The doctrine (the P64 precedent): history is preserved VERBATIM — the
briefs' March state is real history and stays byte-for-byte; what the
sprint adds is (a) a dated ARCHIVED banner at the top of every member
of the brief family pointing at the live surfaces, and (b) the live
maps (README map rows + both directory trees) annotated as historical.
Both halves are pinned here: a future brief that sheds its banner — or
a map row that re-claims currency — fails the suite naming the drift.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]

# (path, the dated banner marker that must sit in the file's first lines)
BRIEF_FAMILY = (
    ("AGENT_BRIEF.md", "[ARCHIVED SNAPSHOT — 2026-03-15]"),
    ("ACCOMPLISHMENTS.md", "[ARCHIVED SNAPSHOT — 2026-03-15]"),
    ("apps/backend/BACKEND_STATUS.md", "[ARCHIVED SNAPSHOT — 2026-02-25]"),
)
ARCHIVED_PLAN = ("AGENT_BRIEF_UPDATE_PLAN.md", "[ARCHIVED PLAN — 2026-03-09]")

BANNER_HEAD_LINES = 15


def _head(rel_path: str) -> str:
    text = (REPO_ROOT / rel_path).read_text()
    return "\n".join(text.splitlines()[:BANNER_HEAD_LINES])


class TestNoMisleadingBriefsP92:
    def test_the_brief_family_carries_the_archive_banner(self):
        """Every archived brief must carry its dated banner + the two
        live-surface pointers (CLAUDE.md and the corpus manifest) in
        the file's head — an agent landing on the archive must be one
        click from the truth."""
        for rel_path, marker in BRIEF_FAMILY:
            head = _head(rel_path)
            assert marker in head, (
                f"{rel_path} presents March-era state as current — it "
                f"must carry its {marker} banner at the top (the P92 "
                f"misleading-landing closure)"
            )
            assert "CLAUDE.md" in head, (
                f"{rel_path}'s banner must point at the live briefing "
                f"(CLAUDE.md)"
            )
            assert "status_manifest.json" in head, (
                f"{rel_path}'s banner must point at the live corpus "
                f"(scripts/status_manifest.json)"
            )

    def test_the_archived_update_plan_carries_the_archive_banner(self):
        """AGENT_BRIEF_UPDATE_PLAN.md's goal was never executed — the
        stale plan must carry its own banner pointing at the live
        surfaces."""
        rel_path, marker = ARCHIVED_PLAN
        head = _head(rel_path)
        assert marker in head, (
            f"{rel_path} directs future work at a stale brief — it must "
            f"carry its {marker} banner at the top"
        )
        assert "CLAUDE.md" in head and "status_manifest.json" in head, (
            f"{rel_path}'s banner must point at the live surfaces"
        )

    def test_readme_annotates_the_brief_family(self):
        """The README presents the brief family as CURRENT guidance in
        two places — the Documentation Map rows and the repo tree. Both
        must carry the historical annotation."""
        readme = (REPO_ROOT / "README.md").read_text()
        lines = readme.splitlines()
        for needle, label in (
            ("[AGENT_BRIEF.md](AGENT_BRIEF.md)", "the Documentation Map row"),
            (
                "[ACCOMPLISHMENTS.md](ACCOMPLISHMENTS.md)",
                "the Documentation Map row",
            ),
        ):
            rows = [ln for ln in lines if needle in ln]
            assert rows, f"README must still link {needle} ({label})"
            assert any("historical snapshot (2026-03)" in ln for ln in rows), (
                f"README {label} for {needle} must carry the historical "
                f"snapshot annotation (the P92 closure)"
            )
        tree_rows = [
            ln
            for ln in lines
            if "AGENT_BRIEF.md" in ln and "Developer Guidelines" in ln
        ] + [
            ln
            for ln in lines
            if "ACCOMPLISHMENTS.md" in ln and "Project Milestones" in ln
        ]
        assert tree_rows, "README's repo tree must still list the brief family"
        assert all("ARCHIVED 2026-03" in ln for ln in tree_rows), (
            "README's repo tree must annotate the brief family as archived"
        )

    def test_pad_directory_tree_annotates_the_brief_family(self):
        """The PAD's directory tree labels the brief family
        "Progress Tracker" / "Developer Guidelines" — the annotations
        must be there."""
        pad = (REPO_ROOT / "Project_Architecture_Document.md").read_text()
        lines = pad.splitlines()
        acc_rows = [
            ln for ln in lines if "ACCOMPLISHMENTS.md" in ln and "Progress Tracker" in ln
        ]
        brief_rows = [
            ln for ln in lines if "AGENT_BRIEF.md" in ln and "Developer Guidelines" in ln
        ]
        assert acc_rows and brief_rows, "the PAD tree must still list the brief family"
        assert all("ARCHIVED 2026-03" in ln for ln in acc_rows + brief_rows), (
            "the PAD directory tree must annotate the brief family as "
            "archived (the P92 closure)"
        )
