#!/usr/bin/env python3
"""P84 corpus-truth block generator — the one source of every status number.

The P84 context (audit report 2's F-06, verified across the corpus this
session): the repo's governing docs drifted — headers current, status
bodies stale (README 2,096 vs the live 2,172; the 1270/1279 backend
rows vs the live 1,324; the 779/48 frontend row vs the live 795/53; the
PAD 2,026 table vs the live 2,172). The audit's prescribed fix: "a
standing corpus-truth gate pinning every test-count line/badge to the
measured suite (single generated status block injected into all 8
docs)".

This module is that single source: the manifest
(scripts/status_manifest.json) holds the canonical numbers; the
standing gate tests/security/test_no_status_corpus_drift_p84.py walks
the six CURRENT-status surfaces + the README badge and asserts each
carries the manifest's numbers (RED while the surfaces are stale,
GREEN after the corrections — then a future count drift without a
manifest bump fails the suite: the "headers current, bodies stale"
class becomes structurally impossible).

The historical changelog lines (the per-sprint "The gate" blocks in
README/AGENTS/PAD/DEPLOYMENT §16) are history, not status — they carry
their era's numbers verbatim by doctrine and are deliberately outside
the walk.

Usage (print the canonical block for a docs edit):
    python scripts/status_block.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "scripts" / "status_manifest.json"


def load() -> dict:
    """The canonical numbers (the manifest is the only edit site)."""
    return json.loads(MANIFEST.read_text())


def render() -> str:
    """The canonical one-line status string, rendered from the manifest."""
    m = load()
    return (
        f"{m['backend']} backend tests · {m['web_unit']} web unit tests · "
        f"{m['e2e']} e2e specs ({m['e2e_always']} always-green no-backend + "
        f"{m['e2e_gated']} backend-gated) · badge total {m['badge_total']}"
    )


def main() -> int:
    print(render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
