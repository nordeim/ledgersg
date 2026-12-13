"""P133/C — the CI workflow hardening (audit 1's F-08, RED-first).

The audit's finding: "CI hardening gaps … ``grep permissions`` returns
no match (no top-level or job-level ``permissions:`` block). All
actions are pinned to mutable tags (actions/checkout@v4, …) … Impact:
the ``GITHUB_TOKEN`` scope depends on repo-level defaults; tag-pinned
actions are a supply-chain exposure. Fix: Add ``permissions: { contents:
read }`` at the top; pin actions by commit SHA with Dependabot for
updates."

The pins this sprint ships (the tag→commit SHAs resolved live from the
GitHub API this session — lightweight tags, the ref SHAs ARE the
commit SHAs; checkout v4 verified by commit lookup):

- actions/checkout@11d5960a326750d5838078e36cf38b85af677262  # v4
- actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065  # v5
- actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4
- actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02  # v4

Each ``uses:`` line carries the ``# vN`` trailing comment — the
Dependabot-readable convention (Dependabot rewrites the comment when
it bumps the pin).
"""

from __future__ import annotations

import re
from pathlib import Path

WORKFLOW = (
    Path(__file__).resolve().parents[4] / ".github/workflows/ci.yml"
)

# the four actions the tree uses, with the pinned SHAs
THE_PINS = {
    "actions/checkout": "11d5960a326750d5838078e36cf38b85af677262",
    "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
    "actions/setup-node": "49933ea5288caeca8642d1e84afbd3f7d6820020",
    "actions/upload-artifact": "ea165f8d65b6e75b540449e92b4886f43607fa02",
}


def _uses_lines(text: str) -> list[str]:
    return re.findall(r"^\s*uses:\s*(\S+)", text, re.MULTILINE)


class TestThePermissionsGate:
    def test_the_top_level_permissions_block_carries_read_only(self) -> None:
        """THE least-privilege default: the top-level
        ``permissions: { contents: read }`` — no job in this workflow
        writes (the audit's own fix)."""
        text = WORKFLOW.read_text(encoding="utf-8")
        m = re.search(
            r"^permissions:\n  contents: read\n", text, re.MULTILINE
        )
        assert m, (
            "the top-level permissions block (contents: read) is missing"
        )

    def test_no_job_level_permissions_broadens_the_default(self) -> None:
        """No job carries its own permissions block (the read-only
        default covers every job — no silent scope broadening)."""
        text = WORKFLOW.read_text(encoding="utf-8")
        # every "permissions:" occurrence must be the single top-level
        # one (the test above's match)
        assert text.count("permissions:") == 1, (
            "only the top-level permissions block may exist"
        )


class TestTheShaPins:
    def test_every_uses_line_is_sha_pinned(self) -> None:
        """THE supply-chain gate: every ``uses:`` value carries a
        full-length 40-hex commit SHA — no mutable tag anywhere in the
        workflow (the audit's own fix)."""
        text = WORKFLOW.read_text(encoding="utf-8")
        uses = _uses_lines(text)
        assert uses, "the workflow must use actions"
        for value in uses:
            ref = value.split("@", 1)[1]
            assert re.fullmatch(r"[0-9a-f]{40}", ref), (
                f"a mutable or malformed pin rides {value} — every "
                "action must be commit-SHA pinned"
            )

    def test_the_four_actions_carry_the_resolved_shas(self) -> None:
        """The census row: the workflow uses exactly the four actions,
        each pinned to the session-resolved SHA."""
        text = WORKFLOW.read_text(encoding="utf-8")
        uses = _uses_lines(text)
        actions = {value.split("@")[0] for value in uses}
        assert actions == set(THE_PINS), (
            f"the action census moved — expected the four known "
            f"actions, got {sorted(actions)}"
        )
        for action, sha in THE_PINS.items():
            pinned = [v for v in uses if v.startswith(action)]
            assert pinned and all(
                v == f"{action}@{sha}" for v in pinned
            ), (
                f"{action} must be pinned at {sha} everywhere"
            )

    def test_every_pin_carries_the_dependabot_comment(self) -> None:
        """The update path: every ``uses:`` line carries the ``# vN``
        trailing comment — the Dependabot-readable convention (it
        rewrites the comment when it bumps the pin)."""
        text = WORKFLOW.read_text(encoding="utf-8")
        lines = [
            ln for ln in text.splitlines() if re.match(r"^\s*uses:", ln)
        ]
        assert lines
        for ln in lines:
            assert re.search(r"#\s*v\d+\s*$", ln), (
                f"the Dependabot version comment is missing: {ln!r}"
            )


class TestTheDocSurface:
    def test_the_workflow_documents_the_pinning_convention(self) -> None:
        """The doc-truth row: the workflow's own header carries the
        P133 note (the pinning convention + the Dependabot update
        path)."""
        text = WORKFLOW.read_text(encoding="utf-8")
        assert "P133/F-08" in text, (
            "the workflow header must name the P133/F-08 pinning note"
        )
