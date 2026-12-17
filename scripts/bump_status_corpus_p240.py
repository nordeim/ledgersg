# ruff: noqa: E501
"""P240 corpus bump — the honest arithmetic: 4217 + 25 = 4242;
web 1316 holds; badge 4242 + 1316 + 86 = 5644. THE SCHEMA RUNG
WAVE (M06-deeper — the claim-then-verify UEN lifecycle): v1.2.78 →
v1.2.79, the census MOVES 43/144 → 44/147 (one table, three
policies — the register's second object move) and the covered
tables 38 → 39. The mypy tests-tree pin HOLDS at 3432 (the
wave's 25 new rows annotated honestly in-step).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4242, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P240_NOTE = (
    "P240 moved backend 4217 → 4242 (+25 the M06-deeper claim-then-verify "
    "UEN lifecycle wave — the register's next row, executed completely "
    "with its own ADR: schema rung v1.2.79 — the NEW core.uen_claim (the "
    "reservation lifecycle's own evidence trail: status PENDING/VERIFIED/"
    "EXPIRED/RELEASED/TRANSFERRED, the expires_at time-limited window, "
    "the supersedes_claim_id transfer chain) + the NEW "
    "core.release_expired_uen_claims() SECURITY DEFINER sweeper (the "
    "lazy expiry release — the reservation IS the org row's uen, so the "
    "UNIQUE and the neutral duplicate gate keep protecting by "
    "construction) + the one-time deactivated-org sweep + THREE "
    "org-scoped §17b policies (SELECT/INSERT/UPDATE — NO DELETE, "
    "immutable lifecycle evidence) — the census MOVES 43/144 → 44/147 "
    "(the register's second object move), the covered tables 38 → 39. "
    "The service: claim_uen_for_new_org (the create seam, the 14-day "
    "window) + get_uen_claim_position (the honest state read with the "
    "LEGACY bridge) + verify/transfer/release (the operator shell, the "
    "audited dispute/transfer) + the release-on-deactivation + the "
    "PATCH re-claim. The API: GET /api/v1/{org_id}/uen-claim/ "
    "(member-open, the P210 read doctrine) + the manage.py "
    "uen_claim_admin operator command (dry-run default, --commit, the "
    "critical UEN_CLAIM_VERIFIED/TRANSFERRED/RELEASED audit rows)."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P239: pytest 4217 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5619 · schema v1.2.78 · census 43/144.",
                "> the live truth). At P240: pytest 4242 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5644 · schema v1.2.79 · census 44/147.",
            ),
            ("> **Version**: 3.99.72", "> **Version**: 3.99.73"),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P239: pytest 4217 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5619 · schema v1.2.78 · census 43/144.",
                "> At P240: pytest 4242 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5644 · schema v1.2.79 · census 44/147.",
            ),
            ("> **Version**: 3.99.72", "> **Version**: 3.99.73"),
        ],
    ),
    # CLAUDE: the version header + the backend table row's count
    (
        REPO / "CLAUDE.md",
        [
            ("> **Version**: 2.159.0", "> **Version**: 2.160.0"),
            ("**4217 tests passing, 0 failed, 0 skipped**", "**4242 tests passing, 0 failed, 0 skipped**"),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   3. Runs the backend suite (4217) from the MOUNTED tree", "#   3. Runs the backend suite (4242) from the MOUNTED tree"),
            ("#   backend pytest 4217 passed · vitest 1316 passed · e2e 86 passed", "#   backend pytest 4242 passed · vitest 1316 passed · e2e 86 passed"),
            ('log "backend suite — pytest from /repo/apps/backend (expect 4217 passed)"', 'log "backend suite — pytest from /repo/apps/backend (expect 4242 passed)"'),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_492.md: latest numbered session log (the P239 wave; the native matrix 4217/1316/86); docs/session_490.md is the P238 log; docs/session_488.md is the P237 log.",
                "- docs/session_494.md: latest numbered session log (the P240 wave; the native matrix 4242/1316/86); docs/session_492.md is the P239 log; docs/session_490.md is the P238 log.",
            ),
        ],
    ),
    # the docker README's expect line
    (
        REPO / "docker" / "README.md",
        [
            ("Expected suite totals: backend **4217 passed** · web **1316", "Expected suite totals: backend **4242 passed** · web **1316"),
        ],
    ),
    # the backend TESTING.md tail
    (
        REPO / "apps" / "backend" / "TESTING.md",
        [
            ("**Test Count**: 4217 (manifest-pinned", "**Test Count**: 4242 (manifest-pinned"),
        ],
    ),
    # the Hostinger skill's live figures + the p110 arithmetic
    (
        REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
        [
            ("pytest **4217/4217**, vitest **1316/1316**, rls_smoke **17/17**, ruff/", "pytest **4242/4242**, vitest **1316/1316**, rls_smoke **17/17**, ruff/"),
            ("Manifest for the validated tree: pytest **4217** · vitest **1316**", "Manifest for the validated tree: pytest **4242** · vitest **1316**"),
            (
                "# → 4216 passed + this 1 = 4217/4217 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239 rows ride in the suite's own count now)",
                "# → 4241 passed + this 1 = 4242/4242 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239/P240 rows ride in the suite's own count now)",
            ),
        ],
    ),
    # the dev-sandbox SKILL header count
    (
        REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
        [
            (
                "backend pytest (4217/0F/0S — the P239 count; the corpus re-aims with",
                "backend pytest (4242/0F/0S — the P240 count; the corpus re-aims with",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5619%20passing%20(backend%204217%20%C2%B7%20web%201316",
        "tests-5644%20passing%20(backend%204242%20%C2%B7%20web%201316",
    ),
    ("**4217 tests passing**", "**4242 tests passing**"),
    ("**5,619 tests passing** (4217 backend", "**5,644 tests passing** (4242 backend"),
    ("Expected output (post-2026-12-17 P239): 4217 passed", "Expected output (post-2026-12-17 P240): 4242 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the **P239** upstream brief (see the refresh summary) moves the target\n   to **4217 / 1316 / 86** at **v1.2.78** (the M05-deeper\n   settlement-allocation ledger wave: THE SCHEMA RUNG — the NEW\n   append-only gst.settlement_allocation + the append-only trigger +\n   THREE §17b policies, the census MOVES 42/141 → 43/144, the first\n   object move since P197; the idempotency-first allocation seam +\n   the reconciliation read with the IRAS sub-S$5 disregard + the\n   pay-seam ledger append; the P237's 4171 and the P238's 4182 at\n   v1.2.77 are superseded; the sentence is pinned to the manifest by\n   the p234/p235 corpus-pins gates).",
        "the **P240** upstream brief (see the refresh summary) moves the target\n   to **4242 / 1316 / 86** at **v1.2.79** (the M06-deeper\n   claim-then-verify UEN lifecycle wave: THE SCHEMA RUNG — the NEW\n   core.uen_claim + the release_expired_uen_claims sweeper +\n   THREE §17b policies, the census MOVES 43/144 → 44/147, the\n   register's second object move; the claim-then-verify state\n   machine + the lazy expiry release + the operator\n   verify/transfer/release shell + the release-on-deactivation; the\n   P238's 4182 and the P239's 4217 at v1.2.78 are superseded; the\n   sentence is pinned to the manifest by the p234/p235 corpus-pins\n   gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Figures: scripts/status_manifest.json (P239, generated 2026-12-17):", "Figures: scripts/status_manifest.json (P240, generated 2026-12-17):"),
    ("backend 4217 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5619.", "backend 4242 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5644."),
    (
        "Schema v1.2.78 · census 43 domain objects / 144 RLS policies / 38 audit-covered tables.",
        "Schema v1.2.79 · census 44 domain objects / 147 RLS policies / 39 audit-covered tables.",
    ),
    ("Figures as of sprint P239 · schema v1.2.78", "Figures as of sprint P240 · schema v1.2.79"),
    ('data-n="5619" data-final="5,619"', 'data-n="5644" data-final="5,644"'),
    (">5,619<", ">5,644<"),
    ('data-n="144" data-final="144"', 'data-n="147" data-final="147"'),
    (">144<", ">147<"),
    ('data-n="43" data-final="43"', 'data-n="44" data-final="44"'),
    (">43<", ">44<"),
    ("latest P239", "latest P240"),
    ("remediation plan (P239)", "remediation plan (P240)"),
    ("REMEDIATION_PLAN_2026-12-17_P239.md", "REMEDIATION_PLAN_2026-12-17_P240.md"),
    ("· P239 · generated 2026-12-17", "· P240 · generated 2026-12-17"),
    ("4,217 backend (pytest) · 1,316 web (Vitest)", "4,242 backend (pytest) · 1,316 web (Vitest)"),
    (
        "census 43 objects / 144 policies / 38 audit-covered tables.",
        "census 44 objects / 147 policies / 39 audit-covered tables.",
    ),
    ("schema v1.2.77 · census 43 objects", "schema v1.2.79 · census 44 objects"),
    ("5,619 gate-pinned tests", "5,644 gate-pinned tests"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P240 (upstream, 2026-12-17): the M06-deeper claim-then-verify UEN lifecycle wave — the register's next row, executed completely with its own ADR; THE SCHEMA RUNG: **v1.2.79** (the NEW core.uen_claim — the reservation lifecycle's own evidence trail: status PENDING/VERIFIED/EXPIRED/RELEASED/TRANSFERRED, the expires_at time-limited window, the supersedes_claim_id transfer chain; the NEW core.release_expired_uen_claims() SECURITY DEFINER sweeper — the lazy expiry release, the reservation IS the org row's uen so the UNIQUE and the neutral duplicate gate keep protecting by construction; the one-time deactivated-org sweep; THREE §17b policies, NO DELETE — immutable lifecycle evidence) — the census MOVES **43/144 → 44/147** (the register's second object move) and the covered tables 38 → 39. The service seam: claim_uen_for_new_org (the create seam, the 14-day window) + get_uen_claim_position (the honest state read with the LEGACY bridge) + verify/transfer/release (the operator shell, the audited dispute/transfer) + the release-on-deactivation + the PATCH re-claim; the API GET /api/v1/{org_id}/uen-claim/ (member-open) + the manage.py uen_claim_admin command. Backend +25 to 4242, web holds 1316 (badge 5644); the runner expect-lines read 4242/1316/86; an EXISTING mirror applies the rung via `python3 scripts/apply_p240_rung.py` (idempotent — the apply_p239 precedent) or a plain rebuild from scratch picks it up from the schema file.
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
    print(f"[bump p240] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P240",
            "session_log": "session_494",
            "note": P240_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"  manifest: backend {BACKEND} · badge {BADGE} · wave P240")

    for path, pairs in SWEEPS:
        hits = _sweep(path, pairs)
        print(f"  {path.name}: {hits}/{len(pairs)} sweeps")

    hits = _sweep(REPO / "README.md", README_SWEEPS)
    print(f"  README.md: {hits}/{len(README_SWEEPS)} sweeps")

    z_skill = REPO / "docker" / "z-sandbox-tests-execution_SKILL.md"
    hits = _sweep(z_skill, Z_SKILL_SWEEPS)
    print(f"  {z_skill.name}: {hits}/{len(Z_SKILL_SWEEPS)} sweeps")

    hits = _sweep(POSTER, POSTER_SWEEPS)
    print(f"  poster: {hits}/{len(POSTER_SWEEPS)} sweeps")

    summary = Z_SUMMARY.read_text(encoding="utf-8")
    Z_SUMMARY.write_text(summary + Z_SUMMARY_ADDENDUM, encoding="utf-8")
    print("  z-summary: addendum appended")

    print("[bump p240] done — every corpus-truth surface re-aimed")


if __name__ == "__main__":
    main()
