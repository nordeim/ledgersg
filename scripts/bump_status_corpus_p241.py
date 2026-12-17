# ruff: noqa: E501
"""P241 corpus bump — the honest arithmetic: 4242 + 38 = 4280;
web 1316 holds; badge 4280 + 1316 + 86 = 5682. THE SCHEMA RUNG
WAVE (M07-deeper — the sole-filer break-glass record): v1.2.79 →
v1.2.80, the census MOVES 44/147 → 45/150 (one table, three
policies — the register's third object move) and the covered
tables 39 → 40. The mypy tests-tree pin HOLDS at 3432 (the
wave's 38 new rows annotated honestly in-step).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4280, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P241_NOTE = (
    "P241 moved backend 4242 → 4280 (+38 the M07-deeper sole-filer "
    "break-glass record wave — the register's next row, executed "
    "completely with its own ADR: schema rung v1.2.80 — the NEW "
    "core.filing_break_glass (the explicit, time-limited, expiring, "
    "audited, operator-reviewed emergency grant: reason required, "
    "status ACTIVE/EXPIRED/REVOKED, the 7-day FILING_BREAK_GLASS_"
    "WINDOW_DAYS window, the reviewed_by/reviewed_at/review_note "
    "independent-review stamps) + the NEW core.expire_stale_filing_"
    "break_glass() ORG-SCOPED SECURITY DEFINER sweeper (the P144 "
    "read-only doctrine's own demand, live-probed: a GET's "
    "read-only transaction refuses a direct UPDATE — the compute-"
    "only read doctrine computes the effective EXPIRED state at "
    "the position read, the materialising sweep runs at the write "
    "seams; the P240 rider applies the same doctrine to the P240 "
    "position read — the latent 500 closed, the z3 acceptance row) "
    "+ THREE org-scoped §17b policies (SELECT/INSERT/UPDATE — NO "
    "DELETE, immutable evidence) — the census MOVES 44/147 → "
    "45/150 (the register's third object move), the covered tables "
    "39 → 40. The seam: the filing-gate carve-out (the SOLE-FILER "
    "strict-knob shape ALONE — the census re-read at filing time, "
    "the FILING_BREAK_GLASS_USED critical row naming the statutory "
    "return) + the payment-seam MFA answer (the register's own "
    "question answered YES — both gst_payment seams refuse a "
    "factor-less privileged actor with payment_mfa_required under "
    "REQUIRE_FILING_MFA) + the API pair (GET/POST /api/v1/"
    "{org_id}/filing-break-glass/) + the manage.py "
    "filing_break_glass_admin operator shell (dry-run default, "
    "--commit, the critical REVIEWED/REVOKED audit rows)."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P240: pytest 4242 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5644 · schema v1.2.79 · census 44/147.",
                "> the live truth). At P241: pytest 4280 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5682 · schema v1.2.80 · census 45/150.",
            ),
            ("> **Version**: 3.99.73", "> **Version**: 3.99.74"),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P240: pytest 4242 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5644 · schema v1.2.79 · census 44/147.",
                "> At P241: pytest 4280 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5682 · schema v1.2.80 · census 45/150.",
            ),
            ("> **Version**: 3.99.73", "> **Version**: 3.99.74"),
        ],
    ),
    # CLAUDE: the version header + the backend table row's count
    (
        REPO / "CLAUDE.md",
        [
            ("> **Version**: 2.160.0", "> **Version**: 2.161.0"),
            ("**4242 tests passing, 0 failed, 0 skipped**", "**4280 tests passing, 0 failed, 0 skipped**"),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   3. Runs the backend suite (4242) from the MOUNTED tree", "#   3. Runs the backend suite (4280) from the MOUNTED tree"),
            ("#   backend pytest 4242 passed · vitest 1316 passed · e2e 86 passed", "#   backend pytest 4280 passed · vitest 1316 passed · e2e 86 passed"),
            ('log "backend suite — pytest from /repo/apps/backend (expect 4242 passed)"', 'log "backend suite — pytest from /repo/apps/backend (expect 4280 passed)"'),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_494.md: latest numbered session log (the P240 wave; the native matrix 4242/1316/86); docs/session_492.md is the P239 log; docs/session_490.md is the P238 log.",
                "- docs/session_496.md: latest numbered session log (the P241 wave; the native matrix 4280/1316/86); docs/session_494.md is the P240 log; docs/session_492.md is the P239 log.",
            ),
        ],
    ),
    # the docker README's expect line
    (
        REPO / "docker" / "README.md",
        [
            ("Expected suite totals: backend **4242 passed** · web **1316", "Expected suite totals: backend **4280 passed** · web **1316"),
        ],
    ),
    # the backend TESTING.md tail
    (
        REPO / "apps" / "backend" / "TESTING.md",
        [
            ("**Test Count**: 4242 (manifest-pinned", "**Test Count**: 4280 (manifest-pinned"),
        ],
    ),
    # the Hostinger skill's live figures + the p110 arithmetic
    (
        REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
        [
            ("pytest **4242/4242**, vitest **1316/1316**, rls_smoke **17/17**, ruff/", "pytest **4280/4280**, vitest **1316/1316**, rls_smoke **17/17**, ruff/"),
            ("Manifest for the validated tree: pytest **4242** · vitest **1316**", "Manifest for the validated tree: pytest **4280** · vitest **1316**"),
            (
                "# → 4241 passed + this 1 = 4242/4242 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239/P240 rows ride in the suite's own count now)",
                "# → 4279 passed + this 1 = 4280/4280 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239/P240/P241 rows ride in the suite's own count now)",
            ),
        ],
    ),
    # the dev-sandbox SKILL header count
    (
        REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
        [
            (
                "backend pytest (4242/0F/0S — the P240 count; the corpus re-aims with",
                "backend pytest (4280/0F/0S — the P241 count; the corpus re-aims with",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5644%20passing%20(backend%204242%20%C2%B7%20web%201316",
        "tests-5682%20passing%20(backend%204280%20%C2%B7%20web%201316",
    ),
    ("**4242 tests passing**", "**4280 tests passing**"),
    ("**5,644 tests passing** (4242 backend", "**5,682 tests passing** (4280 backend"),
    ("Expected output (post-2026-12-17 P240): 4242 passed", "Expected output (post-2026-12-17 P241): 4280 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the **P240** upstream brief (see the refresh summary) moves the target\n   to **4242 / 1316 / 86** at **v1.2.79** (the M06-deeper\n   claim-then-verify UEN lifecycle wave: THE SCHEMA RUNG — the NEW\n   core.uen_claim + the release_expired_uen_claims sweeper +\n   THREE §17b policies, the census MOVES 43/144 → 44/147, the\n   register's second object move; the claim-then-verify state\n   machine + the lazy expiry release + the operator\n   verify/transfer/release shell + the release-on-deactivation; the\n   P238's 4182 and the P239's 4217 at v1.2.78 are superseded; the\n   sentence is pinned to the manifest by the p234/p235 corpus-pins\n   gates).",
        "the **P241** upstream brief (see the refresh summary) moves the target\n   to **4280 / 1316 / 86** at **v1.2.80** (the M07-deeper\n   sole-filer break-glass record wave: THE SCHEMA RUNG — the NEW\n   core.filing_break_glass + the org-scoped expire_stale_filing_\n   break_glass sweeper + THREE §17b policies, the census MOVES\n   44/147 → 45/150, the register's third object move; the sole-filer\n   filing-gate carve-out + the payment-seam MFA answer + the\n   operator review/revoke shell + the compute-only read doctrine\n   (the P144 rider); the P239's 4217 and the P240's 4242 at v1.2.79\n   are superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Figures: scripts/status_manifest.json (P240, generated 2026-12-17):", "Figures: scripts/status_manifest.json (P241, generated 2026-12-17):"),
    ("backend 4242 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5644.", "backend 4280 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5682."),
    (
        "Schema v1.2.79 · census 44 domain objects / 147 RLS policies / 39 audit-covered tables.",
        "Schema v1.2.80 · census 45 domain objects / 150 RLS policies / 40 audit-covered tables.",
    ),
    ("Figures as of sprint P240 · schema v1.2.79", "Figures as of sprint P241 · schema v1.2.80"),
    ('data-n="5644" data-final="5,644"', 'data-n="5682" data-final="5,682"'),
    (">5,644<", ">5,682<"),
    ('data-n="147" data-final="147"', 'data-n="150" data-final="150"'),
    (">147<", ">150<"),
    ('data-n="44" data-final="44"', 'data-n="45" data-final="45"'),
    (">44<", ">45<"),
    ("latest P240", "latest P241"),
    ("remediation plan (P240)", "remediation plan (P241)"),
    ("REMEDIATION_PLAN_2026-12-17_P240.md", "REMEDIATION_PLAN_2026-12-17_P241.md"),
    ("· P240 · generated 2026-12-17", "· P241 · generated 2026-12-17"),
    ("4,242 backend (pytest) · 1,316 web (Vitest)", "4,280 backend (pytest) · 1,316 web (Vitest)"),
    (
        "census 44 objects / 147 policies / 39 audit-covered tables.",
        "census 45 objects / 150 policies / 40 audit-covered tables.",
    ),
    ("schema v1.2.79 · census 44 objects", "schema v1.2.80 · census 45 objects"),
    ("5,644 gate-pinned tests", "5,682 gate-pinned tests"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P241 (upstream, 2026-12-17): the M07-deeper sole-filer break-glass record wave — the register's next row, executed completely with its own ADR; THE SCHEMA RUNG: **v1.2.80** (the NEW core.filing_break_glass — the explicit, time-limited, expiring, audited, operator-reviewed emergency grant for the sole-filer strict-four-eyes shape: reason required, status ACTIVE/EXPIRED/REVOKED, the 7-day window, the independent-review stamps; the NEW core.expire_stale_filing_break_glass() ORG-SCOPED SECURITY DEFINER sweeper — the P144 read-only doctrine, the compute-only position read with the materialising sweep at the write seams; THREE §17b policies, NO DELETE) — the census MOVES **44/147 → 45/150** (the register's third object move) and the covered tables 39 → 40. The seams: the filing-gate carve-out (sole-filer shape alone, the USED critical audit row) + the payment-seam MFA answer (both gst_payment seams share REQUIRE_FILING_MFA, the typed payment_mfa_required) + the API pair GET/POST /api/v1/{org_id}/filing-break-glass/ + the manage.py filing_break_glass_admin shell; the P240 position-read rider (the latent read-only 500 closed). Backend +38 to 4280, web holds 1316 (badge 5682); the runner expect-lines read 4280/1316/86; an EXISTING mirror applies the rung via `python3 scripts/apply_p241_rung.py` (idempotent — the apply_p240 precedent) or a plain rebuild from scratch picks it up from the schema file.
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
    print(f"[bump p241] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P241",
            "session_log": "session_496",
            "note": P241_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"  manifest: backend {BACKEND} · badge {BADGE} · wave P241")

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

    print("[bump p241] done — every corpus-truth surface re-aimed")


if __name__ == "__main__":
    main()
