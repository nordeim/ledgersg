"""P159 / audit 1's I-02 — the repo-root artefact archive census.

The audit's finding (verified at source): ~100 session artefacts (status
reports, plans, prior audit reports incl. ``.docx``/``.pdf``) sit at the
repo root; the root carries 109 entries, burying the live contract. The
doc-gating tests pin only the live documents (validated by cross-reference:
8 root ``.md`` files are test/script-referenced; every other root artefact
has zero references).

The audit's own fix: "Move to ``docs/archive/``."

This suite pins the post-move state:

1. THE ROOT CENSUS — the root carries EXACTLY the live contract set (a
   whitelist, not a blacklist: any new root artefact fails the gate with
   the archive-or-gate remedy in the message).
2. THE ARCHIVE EXISTS — ``docs/archive/README.md`` states the policy;
   the archived files still exist under ``docs/archive/`` (the move is
   lossless — the census reads git's tracked list).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]

# the live root contract — the files that must stay at the root:
#  · the 8 test/script-referenced documents
#  · worklog.md + ledgersg_SKILL.md (the user's own standing convention)
# (PDPA_RETENTION_MATRIX.md lives at docs/, TOKEN_THEFT_RUNBOOK.md at
#  docs/, TESTING.md at apps/backend/, HF_docker_config.md at docker/ —
#  none are root files; validated at source this session)
LIVE_ROOT_MD = {
    "AGENTS.md",
    "Project_Architecture_Document.md",
    "README.md",
    "CLAUDE.md",
    "CHANGELOG.md",
    "API_CLI_Usage_Guide.md",
    "AGENT_BRIEF.md",
    "ACCOMPLISHMENTS.md",
    "AGENT_BRIEF_UPDATE_PLAN.md",
    "worklog.md",
    "ledgersg_SKILL.md",
}

# the non-markdown live root files (config/infra the repo's tools read at
# the root — never archivable)
LIVE_ROOT_OTHER = {
    ".env.example",
    ".gitignore",
    ".gitattributes",
    "LICENSE",
    "Makefile",
    "pyproject.toml",
    "package.json",
    "requirements.txt",
}

# P161: .ruff_cache — the repo-root pyproject.toml's tool cache (the
# scripts/ tree's new gate; gitignored, the __pycache__ precedent)
LIVE_ROOT_DIRS = {
    "apps", "docs", "scripts", "skills", "docker", ".git", ".github",
    ".ruff_cache",
}


def _root_entries() -> set[str]:
    return {p.name for p in REPO.iterdir()}


def _root_md_files() -> set[str]:
    return {p.name for p in REPO.glob("*.md")}


def _git_tracks(name: str) -> bool:
    proc = subprocess.run(
        ["git", "ls-files", "--", name],
        capture_output=True,
        text=True,
        cwd=REPO,
    )
    return bool(proc.stdout.strip())


class TestTheRootCensus:
    def test_every_root_md_file_is_live_contract(self) -> None:
        """The whitelist census: every root ``.md`` must be a named live
        contract file — session reports/plans belong in docs/archive/."""
        stray = _root_md_files() - LIVE_ROOT_MD
        assert not stray, (
            "the repo root carries non-contract artefacts (audit 1's I-02): "
            f"{sorted(stray)} — move them to docs/archive/ (git mv, "
            "history-preserving) or add the live-contract justification to "
            "LIVE_ROOT_MD in this gate"
        )

    def test_the_live_contract_files_exist(self) -> None:
        """Every whitelisted live file really exists at the root (the
        census is two-sided: nothing extra, nothing missing)."""
        missing = {n for n in LIVE_ROOT_MD if not (REPO / n).exists()}
        assert not missing, f"live contract files missing at the root: {missing}"

    def test_every_root_entry_is_known(self) -> None:
        """The full-entry census (files AND dirs): the root carries the
        apps/docs/scripts/skills/docker dirs + the git/config + the live
        documents — anything else is drift."""
        unknown: set[str] = set()
        for name in _root_entries():
            if (REPO / name).is_dir():
                # the file-branch doctrine applies to dirs too: git-ignored
                # BUILD STATE (node_modules etc.) never rides a fresh clone
                # — a dir is drift only when it carries TRACKED content
                if name not in LIVE_ROOT_DIRS and _git_tracks(name + "/"):
                    unknown.add(f"dir:{name}")
            else:
                if name in LIVE_ROOT_MD or name in LIVE_ROOT_OTHER:
                    continue
                if name.startswith(".") and name in {
                    ".git", ".github", ".gitignore", ".gitattributes",
                    ".env.example", ".zcode-env",
                }:
                    continue
                # git-ignored build state (node_modules etc.) never rides a
                # fresh clone; only TRACKED non-live files are drift
                if _git_tracks(name):
                    unknown.add(f"file:{name}")
        assert not unknown, (
            "the repo root carries tracked non-contract entries (audit 1's "
            f"I-02): {sorted(unknown)} — archive them under docs/archive/ "
            "(git mv) or extend the live set with a justification"
        )


class TestTheArchiveExists:
    def test_the_archive_readme_exists_and_states_the_policy(self) -> None:
        readme = REPO / "docs" / "archive" / "README.md"
        assert readme.exists(), (
            "docs/archive/README.md must exist — the archive's policy index "
            "(audit 1's I-02: the moved artefacts need the "
            "archived-snapshot-not-live-doctrine statement)"
        )
        text = readme.read_text()
        assert "ARCHIVED" in text and "archive" in text
        # the policy names the live-contract boundary
        assert "root" in text or "live" in text

    def test_the_archive_holds_the_moved_artefacts(self) -> None:
        """The move is lossless: the archive directory holds the class of
        artefacts the audit counted (the pre-P159 root reports) — the count
        is structural, not a filename list."""
        archive = REPO / "docs" / "archive"
        md_files = list(archive.glob("*.md"))
        assert len(md_files) >= 50, (
            f"docs/archive/ holds only {len(md_files)} .md files — the "
            "pre-P159 root carried ~90 unreferenced artefacts; the archive "
            "must hold them (the lossless move)"
        )
        # a spot-check of known classes the audit named
        names = {p.name for p in archive.iterdir()}
        for known in ("PAD_1.md", "GEMINI.md", "README_old.md"):
            assert known in names, (
                f"{known} must exist under docs/archive/ (the audit's own "
                "named class of root artefacts)"
            )

    def test_the_archived_files_left_the_root(self) -> None:
        """The two-sided proof: an archived file is NOT at the root."""
        assert not (REPO / "PAD_1.md").exists()
        assert not (REPO / "GEMINI.md").exists()
        assert (REPO / "docs" / "archive" / "PAD_1.md").exists()
        assert (REPO / "docs" / "archive" / "GEMINI.md").exists()
