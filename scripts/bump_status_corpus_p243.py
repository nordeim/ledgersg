#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""P243 — the corpus bump: the five-report wave's counts land across
every corpus-truth surface (the bump_status_corpus_p242 convention,
pattern-driven): backend 4292 → 4360 (+68: the twelve TDD modules' 67
rows + the p114/p241/p139/p136/p226/p227/p229 re-aims' honest controls
+ the partial-config control row), vitest 1316 → 1318 (+2 the login
autocomplete pins), e2e 86 (unchanged), badge 5694 → 5764, schema
v1.2.81 → v1.2.82 (the census HOLDS 45/150), mypy_tests 3432 (holds).

Usage (the repo-root convention):
    python3 scripts/bump_status_corpus_p243.py          # apply
    python3 scripts/bump_status_corpus_p243.py --check  # verify
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "scripts" / "status_manifest.json"

BACKEND, WEB, E2E = 4360, 1318, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432

P243_NOTE = (
    "P243 moved backend 4292 → 4360 (+68 the five-report validation "
    "wave — the five Independent_Code_Review_Audit_Report_2026-12-18 "
    "reports validated row-by-row and remediated per "
    "docs/REMEDIATION_PLAN_2026-12-18_P243.md): the v1.2.82 "
    "five-rider rung (the census HOLDS 45/150 — the token_version "
    "epoch column, the settlement request_hash fingerprint + the "
    "uq_settlement_allocation_reverses partial unique index, the UEN "
    "sweeper's SKIP LOCKED body, the journal min-lines deferred "
    "trigger) + the fifteen validated fix families at the service "
    "seams (the epoch family with the linearised refresh rotation, "
    "the settlement fingerprint + the typed race-catches, the "
    "break-glass self-review/re-review refusals + the narrowed "
    "catches, the UEN statutory gate knob require_verified_uen_filing "
    "+ the receipt disclosure, the Storecove provider-aware "
    "is_configured + the named pre-dispatch refusal, the dashboard "
    "revenue OVERDUE + credit-note netting, the deadline surface's "
    "overdue rows + the missing-periods disclosure, the auth-edge "
    "conditional consume + the critical unlock audit, the reports "
    "strict-param guard, the E110 window-bounds boot check, the "
    "env-parameterized apply-runner, the doc-truth ring, the web "
    "polish) + the six REGISTERED rows (the InvoiceNow purchases/C5 "
    "coverage, the settlement cash/GL linkage, the web UI surfaces, "
    "the schema_rung_history ledger, the logout scoping, the "
    "strict-serializer posture) + the six IGNORED (the dev/demo-"
    "posture family per the owner's standing instruction) + the one "
    "FALSE POSITIVE (_18_2#M10 — P201's one-gate zeroed IGDS pair for "
    "non-IGDS filers is the documented doctrine)."
)

# (old-fragment, new-fragment) — applied as LITERAL whole-token
# replacements; scoped per file below.
COUNT_MOVES = [
    ("pytest 4292", f"pytest {BACKEND}"),
    ("backend 4292", f"backend {BACKEND}"),
    ("vitest 1316 (161 files)", f"vitest {WEB} (161 files)"),
    ("web 1316", f"web {WEB}"),
    ("1316/1316", f"{WEB}/{WEB}"),
    ("badge 5694", f"badge {BADGE}"),
    ("5694", f"{BADGE}"),
    ("4292/4292", f"{BACKEND}/{BACKEND}"),
    ("4292 passed", f"{BACKEND} passed"),
    ("schema v1.2.81", "schema v1.2.82"),
    ("v1.2.81", "v1.2.82"),
    ("PostgreSQL 16 Database Initialization",
     "PostgreSQL 16+ Database Initialization"),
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
    REPO / "docs" / "DEPLOYMENT.md",
    REPO / "docs" / "ledgersg_poster.html",
    REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
    REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
    REPO / "docs" / "API_CLI_Usage_Guide.md",
]


def sweep(text: str) -> tuple[str, int]:
    hits = 0
    # the count families first (most specific), then the version
    for old, new in COUNT_MOVES:
        if old == new or old not in text:
            continue
        # the historical-arrow guard: a line already carrying the
        # arrow form never moves twice
        lines = text.split("\n")
        out = []
        for line in lines:
            if old in line and "-> v1.2.82" not in line and "→ 4360" not in line:
                line = line.replace(old, new)
                hits += 1
            out.append(line)
        text = "\n".join(out)
    return text, hits


def main() -> None:
    check = "--check" in sys.argv
    # the manifest first
    manifest = {
        "backend": BACKEND,
        "web_unit": WEB,
        "e2e": E2E,
        "e2e_always": 15,
        "e2e_gated": 71,
        "badge_total": BADGE,
        "generated_at": "2026-12-18",
        "note": P243_NOTE,
        "mypy_tests": MYPY_TESTS,
        "wave": "P243",
        "session_log": "session_500",
    }
    if not check:
        MANIFEST.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[p243_bump] manifest: backend {BACKEND} · web {WEB} · "
              f"e2e {E2E} · badge {BADGE}")
    total = 0
    for path in SWEEP_FILES:
        if not path.exists():
            print(f"[p243_bump] SKIP (missing): {path.relative_to(REPO)}")
            continue
        text = path.read_text(encoding="utf-8")
        new, hits = sweep(text)
        if hits and new != text:
            if not check:
                path.write_text(new, encoding="utf-8")
            print(f"[p243_bump] {path.relative_to(REPO)}: {hits} row(s)")
            total += hits
    mode = "would move" if check else "moved"
    print(f"[p243_bump] {mode} {total} count row(s) across the corpus "
          f"surfaces (backend {BACKEND} · web {WEB} · e2e {E2E} · "
          f"badge {BADGE})")


if __name__ == "__main__":
    main()
