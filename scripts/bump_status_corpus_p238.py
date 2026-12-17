# ruff: noqa: E501
"""P238 corpus bump — the honest arithmetic: 4171 + 11 = 4182;
web 1316 holds; badge 4182 + 1316 + 86 = 5584. NO schema rung
(the M04-deeper compute wave — the auto-include is a service-layer
seam); the census HOLDS at 42/141. The mypy tests-tree pin HOLDS at
3432 (the wave's 11 new rows were annotated honestly in-step — the
module carries full type annotations, the ratchet read 3432/3432).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4182, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P238_NOTE = (
    "P238 moved backend 4171 → 4182 (+11 the M04-deeper compute wave — the "
    "register's next row per the P237 remainder, executed completely with "
    "its own ADR: the F8 auto-include compute (ADR-P238 — at the "
    "generate_f5 seam, a qualifying claimed-or-acquired conjunct OMV above "
    "S$10,000 with neither the going-concern exception nor the explicit-none "
    "declaration standing derives the deemed supply into the statutory "
    "boxes itself — Box 1 += the OMV, Box 6 += the cents-quantized "
    "ROUND_HALF_UP 9% output tax, Boxes 4/8 re-derived, the 18/20 pair "
    "re-run; the double-count closed by construction — every recompute "
    "re-reads the base fresh and re-adds once; the P237 file-time gate "
    "stays as the override path's backstop) + the cross-cancellation "
    "straddle family (the exact-boxes rows: the segment's own trading "
    "supplies and the deemed supply coexist without double-count or loss) "
    "+ the checklist read-surface honesty (a COMPUTED row whose schedule "
    "routes reads the compute's routing, never the stale manual-override "
    "copy). NO schema rung — v1.2.77 holds, the census HOLDS 42/141."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P237: pytest 4171 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5573 · schema v1.2.77 · census 42/141.",
                "> the live truth). At P238: pytest 4182 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5584 · schema v1.2.77 · census 42/141.",
            ),
            ("> **Version**: 3.99.70", "> **Version**: 3.99.71"),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P237: pytest 4171 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5573 · schema v1.2.77 · census 42/141.",
                "> At P238: pytest 4182 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5584 · schema v1.2.77 · census 42/141.",
            ),
            ("> **Version**: 3.99.70", "> **Version**: 3.99.71"),
        ],
    ),
    # CLAUDE: the version header + the backend table row's count
    (
        REPO / "CLAUDE.md",
        [
            ("> **Version**: 2.157.0", "> **Version**: 2.158.0"),
            ("**4171 tests passing, 0 failed, 0 skipped**", "**4182 tests passing, 0 failed, 0 skipped**"),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   3. Runs the backend suite (4171) from the MOUNTED tree", "#   3. Runs the backend suite (4182) from the MOUNTED tree"),
            ("#   backend pytest 4171 passed · vitest 1316 passed · e2e 86 passed", "#   backend pytest 4182 passed · vitest 1316 passed · e2e 86 passed"),
            ('log "backend suite — pytest from /repo/apps/backend (expect 4171 passed)"', 'log "backend suite — pytest from /repo/apps/backend (expect 4182 passed)"'),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_488.md: latest numbered session log (the P237 wave; the native matrix 4171/1316/86); docs/session_477.md is the P236 log; docs/session_475.md is the P235 log.",
                "- docs/session_490.md: latest numbered session log (the P238 wave; the native matrix 4182/1316/86); docs/session_488.md is the P237 log; docs/session_477.md is the P236 log.",
            ),
        ],
    ),
    # the docker README's expect line
    (
        REPO / "docker" / "README.md",
        [
            ("Expected suite totals: backend **4171 passed** · web **1316", "Expected suite totals: backend **4182 passed** · web **1316"),
        ],
    ),
    # the backend TESTING.md tail
    (
        REPO / "apps" / "backend" / "TESTING.md",
        [
            ("**Test Count**: 4171 (manifest-pinned", "**Test Count**: 4182 (manifest-pinned"),
        ],
    ),
    # the Hostinger skill's live figures + the p110 arithmetic
    (
        REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
        [
            ("pytest **4171/4171**, vitest **1316/1316**, rls_smoke **17/17**, ruff/", "pytest **4182/4182**, vitest **1316/1316**, rls_smoke **17/17**, ruff/"),
            ("Manifest for the validated tree: pytest **4171** · vitest **1316**", "Manifest for the validated tree: pytest **4182** · vitest **1316**"),
            (
                "# → 4170 passed + this 1 = 4171/4171 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237 rows ride in the suite's own count now)",
                "# → 4181 passed + this 1 = 4182/4182 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238 rows ride in the suite's own count now)",
            ),
        ],
    ),
    # DEPLOYMENT §7's expected-output comment
    (
        REPO / "docs" / "DEPLOYMENT.md",
        [
            (
                "# expected (post-2026-12-17 P237): 4171 passed, 0 failed, 0 skipped (+29 the P237 register-execution rows",
                "# expected (post-2026-12-17 P238): 4182 passed, 0 failed, 0 skipped (+11 the P238 M04-deeper auto-include rows [+29 the P237 register-execution rows",
            ),
        ],
    ),
    # the dev-sandbox SKILL header count
    (
        REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
        [
            (
                "backend pytest (4171/0F/0S — the P237 count; the corpus re-aims with",
                "backend pytest (4182/0F/0S — the P238 count; the corpus re-aims with",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5573%20passing%20(backend%204171%20%C2%B7%20web%201316",
        "tests-5584%20passing%20(backend%204182%20%C2%B7%20web%201316",
    ),
    ("**4171 tests passing**", "**4182 tests passing**"),
    ("**5,573 tests passing** (4171 backend", "**5,584 tests passing** (4182 backend"),
    ("Expected output (post-2026-12-17 P237): 4171 passed", "Expected output (post-2026-12-17 P238): 4182 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the **P237** upstream brief (see the refresh summary) moves the target\n   to **4171 / 1316 / 86** at **v1.2.77** (the register-execution\n   wave: NO schema rung — v1.2.77 holds, the census HOLDS 42/141; the\n   standing register's M04-M07 + W11 each at the audit-recommended\n   minimum — the stale-DRAFT-F7 gate order, the F8 retained-asset\n   exact-box gate, the settlement reconciliation floor, the neutral\n   duplicate-UEN copy, the REQUIRE_FILING_MFA production default;\n   the P235's 4117 at v1.2.76 and the P236's 4142 at v1.2.77 are\n   superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
        "the **P238** upstream brief (see the refresh summary) moves the target\n   to **4182 / 1316 / 86** at **v1.2.77** (the M04-deeper compute\n   wave: NO schema rung — v1.2.77 holds, the census HOLDS 42/141; the\n   F8 auto-include compute (ADR-P238) — the qualifying retained-asset\n   deemed supply derives into Boxes 1/6 at the generate_f5 seam, the\n   straddle family + the checklist read-surface honesty beside it;\n   the P236's 4142 at v1.2.77 and the P237's 4171 at v1.2.77 are\n   superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Figures: scripts/status_manifest.json (P237, generated 2026-12-17):", "Figures: scripts/status_manifest.json (P238, generated 2026-12-17):"),
    ("backend 4171 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5573.", "backend 4182 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5584."),
    ("Figures as of sprint P237 · schema v1.2.77", "Figures as of sprint P238 · schema v1.2.77"),
    ('data-n="5573" data-final="5,573"', 'data-n="5584" data-final="5,584"'),
    (">5,573<", ">5,584<"),
    ("latest P237", "latest P238"),
    ("remediation plan (P237)", "remediation plan (P238)"),
    ("REMEDIATION_PLAN_2026-12-17_P237.md", "REMEDIATION_PLAN_2026-12-17_P238.md"),
    ("· P237 · generated 2026-12-17", "· P238 · generated 2026-12-17"),
    ("4,171 backend (pytest) · 1,316 web (Vitest)", "4,182 backend (pytest) · 1,316 web (Vitest)"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P238 (upstream, 2026-12-17): the M04-deeper compute wave — the register's next row (the P237 remainder), executed completely with its own ADR, NO schema rung (v1.2.77 holds, the census HOLDS 42/141): the F8 auto-include compute (ADR-P238 — the qualifying claimed-or-acquired conjunct OMV above S$10,000, neither exception nor explicit-none standing, derives the deemed supply into Boxes 1/6 at the generate_f5 seam; cents-quantized ROUND_HALF_UP output tax; Boxes 4/8 re-derived; the double-count closed by construction) + the straddle family (the segment's own trading supplies beside the deemed supply — exact boxes, no double-count) + the checklist read-surface honesty. Backend +11 to 4182, web holds 1316 (badge 5584); the runner expect-lines read 4182/1316/86; a mirror refresh is a plain rebuild (no rung to apply).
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
    print(f"[bump p238] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P238",
            "session_log": "session_490",
            "note": P238_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("[bump p238] manifest re-aimed")

    for path, pairs in SWEEPS:
        hits = _sweep(path, pairs)
        print(f"[bump p238] {path.name}: {hits} sweep(s)")

    _sweep(REPO / "README.md", README_SWEEPS)
    _sweep(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", Z_SKILL_SWEEPS)
    _sweep(POSTER, POSTER_SWEEPS)

    # the z-summary addendum (prepended to the living list)
    text = Z_SUMMARY.read_text(encoding="utf-8")
    anchor = "- P237 (upstream, 2026-12-17):"
    if anchor in text and "P238 (upstream, 2026-12-17):" not in text:
        text = text.replace(anchor, Z_SUMMARY_ADDENDUM + anchor, 1)
        Z_SUMMARY.write_text(text, encoding="utf-8")
        print("[bump p238] z-summary addendum prepended")
    else:
        print("[bump p238] z-summary addendum: anchor missing or already present")

    print("[bump p238] done — the corpus surfaces re-aimed at 4182/1316/86/5584 · v1.2.77 · P238")


if __name__ == "__main__":
    main()
