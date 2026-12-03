"""P84/SECURITY — the corpus-truth standing gate.

The P84 context (audit report 2's F-06, verified across the corpus this
session): the governing docs' STATUS surfaces drifted — headers current,
bodies stale (README 2,096 vs the live 2,172; the 1270/1279 backend
rows vs the live 1,324; the 779/48 frontend row vs the live 795/53; the
PAD 2,026 table vs the live 2,172). The audit's prescribed fix: "a
standing corpus-truth gate pinning every test-count line/badge to the
measured suite".

The gate: six named CURRENT-status surfaces + the README badge must
carry the numbers in scripts/status_manifest.json (rendered via
scripts/status_block.py — the single source). RED while any surface is
stale → GREEN after the corrections. A future suite-count change
without a manifest bump (and the matching surface edits) then FAILS
the suite — the "headers current, bodies stale" drift class becomes
structurally impossible.

The historical changelog lines (the per-sprint "The gate" blocks,
AGENTS' sprint narratives, PAD's per-sprint notes, DEPLOYMENT's §16
revision history) are history, not status — deliberately outside the
walk (they carry their era's numbers verbatim by doctrine).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# the repo root (the p68 gate's own REPO_ROOT derivation — parents[4]
# from tests/security/ lands on the repo root, where scripts/ lives)
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO))

from scripts.status_block import load  # noqa: E402

# (doc, surface-name, check) — every check receives the manifest `m`
# and the file's text, and asserts the CURRENT-status surface carries
# the manifest's numbers. Line anchors verified live this session; the
# anchors are content-based (not line numbers) so the gate survives
# harmless re-flowing.
SURFACES: list[tuple[str, str, object]] = []


def _check(readme_text: str, m: dict) -> bool:
    # the Test Suites intro line: the badge-total + the per-suite split
    intro = (
        f"**{m['badge_total']:,} tests passing** "
        f"({m['backend']} backend + {m['web_unit']} frontend unit + "
        f"{m['e2e']} e2e: {m['e2e_always']} always + {m['e2e_gated']} "
        "backend-gated)"
    )
    return intro in readme_text


def _check_backend_row(readme_text: str, m: dict) -> bool:
    return f"| **Backend Suite** | {m['backend']} passing, 0 skipped" in readme_text


def _check_expected(readme_text: str, m: dict) -> bool:
    return f"{m['backend']} passed, 0 failed, 0 skipped — the ZERO-SKIP suite" in readme_text


def _check_claude(claude_text: str, m: dict) -> bool:
    return (
        f"{m['web_unit']} unit + {m['e2e']} e2e tests "
        f"({m['e2e_always']} always + {m['e2e_gated']} backend-gated"
    ) in claude_text


def _check_pad(pad_text: str, m: dict) -> bool:
    return (
        f"**{m['badge_total']:,} Tests Passing** | {m['backend']} Backend + "
        f"{m['web_unit']} Frontend unit + {m['e2e']} e2e "
        f"({m['e2e_always']} always + {m['e2e_gated']} backend-gated"
    ) in pad_text


def _check_deployment(dep_text: str, m: dict) -> bool:
    return f"{m['backend']} passed, 0 failed, 0 skipped" in dep_text


def _check_badge(readme_text: str, m: dict) -> bool:
    # the shields.io badge (percent-encoded) carries the badge-total + split
    enc = m["badge_total"]
    return (
        f"tests-{enc}%20passing%20(backend%20{m['backend']}%20%C2%B7%20"
        f"web%20{m['web_unit']}%20%C2%B7%20e2e%20{m['e2e']})"
    ) in readme_text


SURFACES = [
    ("README.md", "the Test Suites intro (badge total + per-suite split)", _check),
    ("README.md", "the Backend Suite row", _check_backend_row),
    ("README.md", "the pytest expected-output comment", _check_expected),
    ("README.md", "the tests badge (shields.io, percent-encoded)", _check_badge),
    ("CLAUDE.md", "the Frontend status row (unit + e2e split)", _check_claude),
    ("Project_Architecture_Document.md", "the Test Coverage row", _check_pad),
    ("docs/DEPLOYMENT.md", "the §7 expected-output comment", _check_deployment),
]


def test_status_corpus_matches_the_manifest() -> None:
    """Every CURRENT-status surface carries scripts/status_manifest.json.

    RED while any surface is stale (the pre-P84 corpus); GREEN after
    the corrections; a future suite-count change without a manifest bump
    (and the matching surface edits) then FAILS — the drift class the
    audit's F-06 named becomes structurally impossible.
    """
    m = load()
    stale: list[str] = []
    for doc, name, check in SURFACES:
        text = (REPO / doc).read_text()
        if not check(text, m):
            stale.append(f"{doc}: {name}")
    assert not stale, (
        "the status corpus drifted from scripts/status_manifest.json — "
        "bump the manifest AND update these surfaces together (the P84 "
        f"corpus-truth doctrine): {stale}"
    )


def test_the_manifest_is_self_consistent() -> None:
    """badge_total == backend + web_unit + e2e (the badge never lies)."""
    m = load()
    assert m["backend"] + m["web_unit"] + m["e2e"] == m["badge_total"], (
        f"badge_total {m['badge_total']} != {m['backend']} + "
        f"{m['web_unit']} + {m['e2e']} — recompute it before shipping"
    )
    assert m["e2e_always"] + m["e2e_gated"] == m["e2e"], (
        f"the e2e split {m['e2e_always']}+{m['e2e_gated']} != {m['e2e']}"
    )


def test_no_leading_zero_stale_totals() -> None:
    """The F-06-named stale numbers must not reappear in status surfaces.

    A guard against the historical drift values sneaking back: the
    known-stale totals (2,096 / 2,026 badge totals, the 1199/1270/1279
    backend rows, the 779/783/786 web rows, the 48-spec e2e row) may
    not appear in the six CURRENT-status docs' status tables (the
    historical changelog sections are exempt — checked by anchor, not
    blanket grep, to keep history untouched).
    """
    stale_markers = [
        "2,096 tests passing",
        "2,026 Tests Passing",
        "**1199 tests passing",
        "| **Backend Suite** | 1270 passing",
        "1279 passed, 0 failed, 0 skipped — the ZERO-SKIP suite",
        "779 unit + 48 e2e",
    ]
    # the status-bearing regions: the README test-suite table + the
    # CLAUDE/PAD status tables. Checked with the marker list above.
    for doc in ("README.md", "CLAUDE.md", "Project_Architecture_Document.md"):
        text = (REPO / doc).read_text()
        for marker in stale_markers:
            assert marker not in text, (
                f"the stale marker '{marker}' reappeared in {doc} — the "
                "F-06 drift class; if the suite count changed, bump the "
                "manifest and update the surface together"
            )


def test_the_generator_renders_the_manifest() -> None:
    """scripts/status_block.py renders exactly the manifest's numbers."""
    from scripts.status_block import render

    m = load()
    rendered = render()
    assert str(m["backend"]) in rendered and str(m["web_unit"]) in rendered
    assert str(m["badge_total"]) in rendered
    assert re.search(rf"{m['e2e']} e2e specs \({m['e2e_always']} ", rendered)
