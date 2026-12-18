#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""P245 — the corpus bump: the settlement cash/GL linkage wave's counts land
across every corpus-truth surface (the bump_status_corpus_p243
convention): backend 4360 → 4370 (+10 the ledger rung's TDD rows +
the F7 boundary batch), vitest 1318 (holds), e2e 86 (holds), badge
5764 → 5774, schema v1.2.83 (the census MOVES 45/150 → 46/151),
mypy_tests 3432 (holds).

Usage:
    python3 scripts/bump_status_corpus_p250.py          # apply
    python3 scripts/bump_status_corpus_p250.py --check  # verify
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "scripts" / "status_manifest.json"

BACKEND, WEB, E2E = 4388, 1343, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432

P250_NOTE = (
    "P250 moved web 1336 → 1343 (+7: the 5-row CoverageDialog module "
    "+ the endpoint row + the r5 wiring row) — the GST InvoiceNow "
    "coverage ledger's web surface (the P249 backend's member panel, "
    "per docs/REMEDIATION_PLAN_2026-12-18_P250.md): the CoverageDialog "
    "on the reports page (the per-return posture beside the returns "
    "it covers — the P246 Settlement precedent's row action + the "
    "P150 conditional-mount pattern): the position badges, the "
    "never-submitted gap callout, the activation honesty verbatim "
    "(the H03 naming ask), the ledger rows with the computed "
    "statuses + the earlier-of deadlines, and the INWARD declaration "
    "form with the typed 400 refusals surfaced inline. Backend holds "
    "4388; e2e holds 86; the badge moves 5810 → 5817. The register: "
    "the logout scoping stays REGISTERED; the dev/demo-posture family "
    "stays IGNORED per the owner's standing instruction."
)

COUNT_MOVES = [
    ("pytest 4388", f"pytest {BACKEND}"),
    ("backend 4388", f"backend {BACKEND}"),
    ("Backend 4388", f"Backend {BACKEND}"),
    ("4388 backend", f"{BACKEND} backend"),
    ("backend **4388**", f"backend **{BACKEND}**"),
    ("pytest **4388** · vitest **1336**", f"pytest **{BACKEND}** · vitest **{WEB}**"),
    ("vitest 1336", f"vitest {WEB}"),
    ("Vitest 1336", f"Vitest {WEB}"),
    ("vitest **1336**", f"vitest **{WEB}**"),
    ("1336 unit tests", f"{WEB} unit tests"),
    ("**1336 unit tests", f"**{WEB} unit tests"),
    ("1336/1336", f"{WEB}/{WEB}"),
    ("**1336 tests", f"**{WEB} tests"),
    ("4388/4388", f"{BACKEND}/{BACKEND}"),
    ("4388 passed", f"{BACKEND} passed"),
    ("**4388 tests passing", f"**{BACKEND} tests passing"),
    ("**4,388 backend (pytest)**", f"**{BACKEND:,} backend (pytest)**"),
    ("| **Backend Suite** | 4388 passing", f"| **Backend Suite** | {BACKEND} passing"),
    ("**Backend Suite** | 4388 passing", f"**Backend Suite** | {BACKEND} passing"),
    ("4388 / 1336 / 86", f"{BACKEND} / {WEB} / {E2E}"),
    ("4388/1336/86", f"{BACKEND}/{WEB}/{E2E}"),
    ("expect 4388", f"expect {BACKEND}"),
    ("backend pytest (4388/0F/0S", f"backend pytest ({BACKEND}/0F/0S"),
    ("badge 5810", f"badge {BADGE}"),
    ("**5,817**", f"**{BADGE:,}**"),
    ("5,810", f"{BADGE:,}"),
    ("'5,810'", f"'{BADGE:,}'"),
    ("(backend 4388", f"(backend {BACKEND}"),
    ("backend 4388 · web 1336 · e2e 86", f"backend {BACKEND} · web {WEB} · e2e {E2E}"),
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
        "note": P250_NOTE,
        "mypy_tests": MYPY_TESTS,
        "wave": "P250",
        "session_log": "session_507",
    }
    if not check:
        MANIFEST.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[p250_bump] manifest: backend {BACKEND} · web {WEB} · "
              f"e2e {E2E} · badge {BADGE}")
    total = 0
    for path in SWEEP_FILES:
        if not path.exists():
            print(f"[p250_bump] SKIP (missing): {path.relative_to(REPO)}")
            continue
        text = path.read_text(encoding="utf-8")
        new, hits = sweep(text)
        if hits and new != text:
            if not check:
                path.write_text(new, encoding="utf-8")
            print(f"[p250_bump] {path.relative_to(REPO)}: {hits} row(s)")
            total += hits
    mode = "would move" if check else "moved"
    print(f"[p250_bump] {mode} {total} count row(s) across the corpus "
          f"surfaces (backend {BACKEND} · web {WEB} · e2e {E2E} · "
          f"badge {BADGE})")


if __name__ == "__main__":
    main()
