# ruff: noqa: E501
"""P239 corpus bump — the honest arithmetic: 4182 + 35 = 4217;
web 1316 holds; badge 4217 + 1316 + 86 = 5619. THE SCHEMA RUNG
WAVE (M05-deeper — the settlement-allocation ledger): v1.2.77 →
v1.2.78, the census MOVES 42/141 → 43/144 (one table, three
policies — the first object move since P197) and the covered
tables 37 → 38. The mypy tests-tree pin HOLDS at 3432 (the
wave's 35 new rows annotated honestly in-step).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4217, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P239_NOTE = (
    "P239 moved backend 4182 → 4217 (+35 the M05-deeper settlement-allocation "
    "ledger wave — the register's recommended next row, executed completely "
    "with its own ADR: schema rung v1.2.78 — the NEW append-only "
    "gst.settlement_allocation (the idempotency UNIQUE (return_id, "
    "idempotency_key) — the duplicate-retry contract; PAYMENT/REFUND "
    "directions, POSTED/REVERSED statuses, the reverses_allocation_id "
    "controlled-correction link) + the NEW "
    "gst.enforce_allocation_append_only trigger (DELETE never applies; "
    "UPDATE is the POSTED→REVERSED flip ONLY) + THREE org-scoped §17b "
    "policies (SELECT/INSERT/UPDATE — NO DELETE, append-only) — the census "
    "MOVES 42/141 → 43/144, the first object move since P197; the covered "
    "tables 37 → 38. The service: record_allocation (the idempotency-first "
    "allocation seam, the PAYMENT/REFUND/correction dispatch, the "
    "gst_payment step-up) + get_settlement_position (the reconciliation "
    "read with the IRAS sub-S$5 disregard — iras.gov.sg) + the pay_return "
    "ledger append (the one-shot contract unchanged, the two surfaces "
    "never diverge) + the POST/GET allocations/settlement API pair."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P238: pytest 4182 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5584 · schema v1.2.77 · census 42/141.",
                "> the live truth). At P239: pytest 4217 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5619 · schema v1.2.78 · census 43/144.",
            ),
            ("> **Version**: 3.99.71", "> **Version**: 3.99.72"),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P238: pytest 4182 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5584 · schema v1.2.77 · census 42/141.",
                "> At P239: pytest 4217 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5619 · schema v1.2.78 · census 43/144.",
            ),
            ("> **Version**: 3.99.71", "> **Version**: 3.99.72"),
        ],
    ),
    # CLAUDE: the version header + the backend table row's count
    (
        REPO / "CLAUDE.md",
        [
            ("> **Version**: 2.158.0", "> **Version**: 2.159.0"),
            ("**4182 tests passing, 0 failed, 0 skipped**", "**4217 tests passing, 0 failed, 0 skipped**"),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   3. Runs the backend suite (4182) from the MOUNTED tree", "#   3. Runs the backend suite (4217) from the MOUNTED tree"),
            ("#   backend pytest 4182 passed · vitest 1316 passed · e2e 86 passed", "#   backend pytest 4217 passed · vitest 1316 passed · e2e 86 passed"),
            ('log "backend suite — pytest from /repo/apps/backend (expect 4182 passed)"', 'log "backend suite — pytest from /repo/apps/backend (expect 4217 passed)"'),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_490.md: latest numbered session log (the P238 wave; the native matrix 4182/1316/86); docs/session_488.md is the P237 log; docs/session_477.md is the P236 log.",
                "- docs/session_492.md: latest numbered session log (the P239 wave; the native matrix 4217/1316/86); docs/session_490.md is the P238 log; docs/session_488.md is the P237 log.",
            ),
        ],
    ),
    # the docker README's expect line
    (
        REPO / "docker" / "README.md",
        [
            ("Expected suite totals: backend **4182 passed** · web **1316", "Expected suite totals: backend **4217 passed** · web **1316"),
        ],
    ),
    # the backend TESTING.md tail
    (
        REPO / "apps" / "backend" / "TESTING.md",
        [
            ("**Test Count**: 4182 (manifest-pinned", "**Test Count**: 4217 (manifest-pinned"),
        ],
    ),
    # the Hostinger skill's live figures + the p110 arithmetic
    (
        REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
        [
            ("pytest **4182/4182**, vitest **1316/1316**, rls_smoke **17/17**, ruff/", "pytest **4217/4217**, vitest **1316/1316**, rls_smoke **17/17**, ruff/"),
            ("Manifest for the validated tree: pytest **4182** · vitest **1316**", "Manifest for the validated tree: pytest **4217** · vitest **1316**"),
            (
                "# → 4181 passed + this 1 = 4182/4182 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238 rows ride in the suite's own count now)",
                "# → 4216 passed + this 1 = 4217/4217 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239 rows ride in the suite's own count now)",
            ),
        ],
    ),
    # DEPLOYMENT §7's expected-output comment
    (
        REPO / "docs" / "DEPLOYMENT.md",
        [
            (
                "# expected (post-2026-12-17 P238): 4182 passed, 0 failed, 0 skipped (+11 the P238 M04-deeper auto-include rows",
                "# expected (post-2026-12-17 P239): 4217 passed, 0 failed, 0 skipped (+35 the P239 settlement-allocation-ledger rows [+11 the P238 M04-deeper auto-include rows",
            ),
        ],
    ),
    # the dev-sandbox SKILL header count
    (
        REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
        [
            (
                "backend pytest (4182/0F/0S — the P238 count; the corpus re-aims with",
                "backend pytest (4217/0F/0S — the P239 count; the corpus re-aims with",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5584%20passing%20(backend%204182%20%C2%B7%20web%201316",
        "tests-5619%20passing%20(backend%204217%20%C2%B7%20web%201316",
    ),
    ("**4182 tests passing**", "**4217 tests passing**"),
    ("**5,584 tests passing** (4182 backend", "**5,619 tests passing** (4217 backend"),
    ("Expected output (post-2026-12-17 P238): 4182 passed", "Expected output (post-2026-12-17 P239): 4217 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the **P238** upstream brief (see the refresh summary) moves the target\n   to **4182 / 1316 / 86** at **v1.2.77** (the M04-deeper compute\n   wave: NO schema rung — v1.2.77 holds, the census HOLDS 42/141; the\n   F8 auto-include compute (ADR-P238) — the qualifying retained-asset\n   deemed supply derives into Boxes 1/6 at the generate_f5 seam, the\n   straddle family + the checklist read-surface honesty beside it;\n   the P236's 4142 at v1.2.77 and the P237's 4171 at v1.2.77 are\n   superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
        "the **P239** upstream brief (see the refresh summary) moves the target\n   to **4217 / 1316 / 86** at **v1.2.78** (the M05-deeper\n   settlement-allocation ledger wave: THE SCHEMA RUNG — the NEW\n   append-only gst.settlement_allocation + the append-only trigger +\n   THREE §17b policies, the census MOVES 42/141 → 43/144, the first\n   object move since P197; the idempotency-first allocation seam +\n   the reconciliation read with the IRAS sub-S$5 disregard + the\n   pay-seam ledger append; the P237's 4171 and the P238's 4182 at\n   v1.2.77 are superseded; the sentence is pinned to the manifest by\n   the p234/p235 corpus-pins gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Figures: scripts/status_manifest.json (P238, generated 2026-12-17):", "Figures: scripts/status_manifest.json (P239, generated 2026-12-17):"),
    ("backend 4182 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5584.", "backend 4217 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5619."),
    (
        "Schema v1.2.77 · census 42 domain objects / 141 RLS policies / 37 audit-covered tables.",
        "Schema v1.2.78 · census 43 domain objects / 144 RLS policies / 38 audit-covered tables.",
    ),
    ("Figures as of sprint P238 · schema v1.2.77", "Figures as of sprint P239 · schema v1.2.78"),
    ('data-n="5584" data-final="5,584"', 'data-n="5619" data-final="5,619"'),
    (">5,584<", ">5,619<"),
    ('data-n="141" data-final="141"', 'data-n="144" data-final="144"'),
    (">141<", ">144<"),
    ('data-n="42" data-final="42"', 'data-n="43" data-final="43"'),
    (">42<", ">43<"),
    ("latest P238", "latest P239"),
    ("remediation plan (P238)", "remediation plan (P239)"),
    ("REMEDIATION_PLAN_2026-12-17_P238.md", "REMEDIATION_PLAN_2026-12-17_P239.md"),
    ("· P238 · generated 2026-12-17", "· P239 · generated 2026-12-17"),
    ("4,182 backend (pytest) · 1,316 web (Vitest)", "4,217 backend (pytest) · 1,316 web (Vitest)"),
    (
        "census 42 objects / 141 policies / 37 audit-covered tables.",
        "census 43 objects / 144 policies / 38 audit-covered tables.",
    ),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P239 (upstream, 2026-12-17): the M05-deeper settlement-allocation ledger wave — the register's recommended next row, executed completely with its own ADR; THE SCHEMA RUNG: **v1.2.78** (the NEW append-only gst.settlement_allocation — the idempotency UNIQUE (return_id, idempotency_key), the PAYMENT/REFUND directions, the POSTED/REVERSED statuses, the reverses_allocation_id controlled-correction link; the NEW gst.enforce_allocation_append_only trigger — DELETE never applies, UPDATE is the POSTED→REVERSED flip ONLY; THREE §17b policies, NO DELETE — append-only) — the census MOVES **42/141 → 43/144** (the first object move since P197) and the covered tables 37 → 38. The service seam: record_allocation (idempotency-first, the gst_payment step-up, the PAYMENT/REFUND/correction dispatch) + get_settlement_position (the liability/cash reconciliation read with the IRAS sub-S$5 disregard) + the pay_return ledger append (the one-shot /pay/ contract unchanged); the API pair POST allocations/ + GET settlement/. Backend +35 to 4217, web holds 1316 (badge 5619); the runner expect-lines read 4217/1316/86; an EXISTING mirror applies the rung via `python3 scripts/apply_p239_rung.py` (idempotent — the apply_p236 precedent) or a plain rebuild from scratch picks it up from the schema file.
"""


def _sweep(path: Path, pairs: list[tuple[str, str]]) -> int:
    text = path.read_text(encoding="utf-8")
    hits = 0
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
            hits += 1
        else:
            print(f"  MISS on {path.name}: {old[:70]!r}")
    path.write_text(text, encoding="utf-8")
    return hits


def main() -> None:
    print(f"[bump p239] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P239",
            "session_log": "session_492",
            "note": P239_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("[bump p239] manifest re-aimed")

    for path, pairs in SWEEPS:
        hits = _sweep(path, pairs)
        print(f"[bump p239] {path.name}: {hits} sweep(s)")

    _sweep(REPO / "README.md", README_SWEEPS)
    _sweep(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", Z_SKILL_SWEEPS)
    _sweep(POSTER, POSTER_SWEEPS)

    # the z-summary addendum (prepended to the living list)
    text = Z_SUMMARY.read_text(encoding="utf-8")
    anchor = "- P238 (upstream, 2026-12-17):"
    if anchor in text and "P239 (upstream, 2026-12-17):" not in text:
        text = text.replace(anchor, Z_SUMMARY_ADDENDUM + anchor, 1)
        Z_SUMMARY.write_text(text, encoding="utf-8")
        print("[bump p239] z-summary addendum prepended")
    else:
        print("[bump p239] z-summary addendum: anchor missing or already present")

    print("[bump p239] done — the corpus surfaces re-aimed at 4217/1316/86/5619 · v1.2.78 · 43/144 · P239")


if __name__ == "__main__":
    main()
