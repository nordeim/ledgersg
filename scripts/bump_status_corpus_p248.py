#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""P245 — the corpus bump: the settlement cash/GL linkage wave's counts land
across every corpus-truth surface (the bump_status_corpus_p243
convention): backend 4360 → 4370 (+10 the ledger rung's TDD rows +
the F7 boundary batch), vitest 1318 (holds), e2e 86 (holds), badge
5764 → 5774, schema v1.2.83 (the census MOVES 45/150 → 46/151),
mypy_tests 3432 (holds).

Usage:
    python3 scripts/bump_status_corpus_p248.py          # apply
    python3 scripts/bump_status_corpus_p248.py --check  # verify
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "scripts" / "status_manifest.json"

BACKEND, WEB, E2E = 4377, 1336, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432

P248_NOTE = (
    "P248 moved web 1330 → 1336 (+6 the sole-filer break-glass web "
    "surface — the web UI trio's LAST row, per "
    "docs/REMEDIATION_PLAN_2026-12-18_P248.md; audit 3's LSG17-M04 "
    "productization: 'P241 break-glass dialog when filing under "
    "strict four-eyes'): the BreakGlassCard (the settings page's "
    "org-identity section — the posture badge NONE / ACTIVE / "
    "EXPIRED / REVIEWED / REVOKED, the record's own words + the "
    "window countdown, the record action gated on can_file_gst with "
    "the typed 400 refusals inline) + the "
    "useBreakGlassPosition/useRecordBreakGlass hooks + the "
    "filingBreakGlass endpoint + the File flow's sole-filer "
    "four-eyes flavour link (the settings card's own path). "
    "Backend holds 4377; e2e holds 86. THE WEB UI TRIO IS COMPLETE "
    "(P246 settlement · P247 UEN claim · P248 break-glass). The "
    "register: the InvoiceNow purchases/C5 wave (H03) and the "
    "logout scoping stay REGISTERED; the dev/demo-posture family "
    "stays IGNORED per the owner's standing instruction."
)

COUNT_MOVES = [
    ("pytest 4360", f"pytest {BACKEND}"),
    ("backend 4360", f"backend {BACKEND}"),
    ("4360/4360", f"{BACKEND}/{BACKEND}"),
    ("4360 passed", f"{BACKEND} passed"),
    ("**4360 tests passing", f"**{BACKEND} tests passing"),
    ("**4,360 backend (pytest)**", f"**{BACKEND:,} backend (pytest)**".replace(",", ",")),
    ("| **Backend Suite** | 4360 passing", f"| **Backend Suite** | {BACKEND} passing"),
    ("badge 5764", f"badge {BADGE}"),
    ("**5,764**", f"**{BADGE:,}**"),
    ("5,764", f"{BADGE:,}"),
    ("'5,764'", f"'{BADGE:,}'"),
    ("census 45/150", "census 46/151"),
    ("45/150", "46/151"),
    ("45 objects / 150 policies", "46 objects / 151 policies"),
]

SWEEP_FILES = [
    REPO / "AGENTS.md",
    REPO / "Project_Architecture_Document.md",
    REPO / "CLAUDE.md",
    REPO / "README.md",
    REPO / "docker" / "run_z_sandbox_tests.sh",
    REPO / "docker" / "z_sandbox_last_refresh_summary.md",
    REPO / "docker" / "README.md",
    REPO / "docker" / "z-sandbox-tests-execution_SKILL.md",
    REPO / "docker" / "env_settings_explained.md",
    REPO / "apps" / "backend" / "TESTING.md",
    REPO / "apps" / "backend" / "README.md",
    REPO / "docs" / "DEPLOYMENT.md",
    REPO / "docs" / "ledgersg_poster.html",
    REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
    REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
]


def sweep(text: str) -> tuple[str, int]:
    hits = 0
    for old, new in COUNT_MOVES:
        if old == new or old not in text:
            continue
        lines = text.split("\n")
        out = []
        for line in lines:
            if old in line and "→ 4370" not in line and "-> 4370" not in line:
                line = line.replace(old, new)
                hits += 1
            out.append(line)
        text = "\n".join(out)
    return text, hits


def main() -> None:
    check = "--check" in sys.argv
    manifest = {
        "backend": BACKEND,
        "web_unit": WEB,
        "e2e": E2E,
        "e2e_always": 15,
        "e2e_gated": 71,
        "badge_total": BADGE,
        "generated_at": "2026-12-18",
        "note": P248_NOTE,
        "mypy_tests": MYPY_TESTS,
        "wave": "P248",
        "session_log": "session_505",
    }
    if not check:
        MANIFEST.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[p248_bump] manifest: backend {BACKEND} · web {WEB} · "
              f"e2e {E2E} · badge {BADGE}")
    total = 0
    for path in SWEEP_FILES:
        if not path.exists():
            print(f"[p248_bump] SKIP (missing): {path.relative_to(REPO)}")
            continue
        text = path.read_text(encoding="utf-8")
        new, hits = sweep(text)
        if hits and new != text:
            if not check:
                path.write_text(new, encoding="utf-8")
            print(f"[p248_bump] {path.relative_to(REPO)}: {hits} row(s)")
            total += hits
    mode = "would move" if check else "moved"
    print(f"[p248_bump] {mode} {total} count row(s) across the corpus "
          f"surfaces (backend {BACKEND} · web {WEB} · e2e {E2E} · "
          f"badge {BADGE})")


if __name__ == "__main__":
    main()
