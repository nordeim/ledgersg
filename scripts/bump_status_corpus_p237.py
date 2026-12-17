# ruff: noqa: E501
"""P237 corpus bump — the honest arithmetic: 4142 + 29 = 4171;
web 1316 holds; badge 4171 + 1316 + 86 = 5573. NO schema rung
(the register-execution wave — all five legs are service-layer
gates + one settings flag); the census HOLDS at 42/141. The mypy
tests-tree pin HOLDS at 3432 (the wave's 29 new gate rows were
annotated honestly in-step — the P199 doctrine; the ratchet read
3432/3432 AFTER the annotations).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4171, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P237_NOTE = (
    "P237 moved backend 4142 → 4171 (+29 the register-execution wave — the "
    "owner's instruction to proceed with M04-M07 + W11 from the standing "
    "register, each at the audit-recommended minimum: W11 the stale-DRAFT-F7 "
    "gate order (the f7_request_expired gate now precedes the generic "
    "compute-first raise — the expiry truth precedes the compute remedy on "
    "every unfiled status); M04 the F8 retained-asset exact-box gate "
    "(retained_asset_boxes_incomplete — the qualifying claimed-or-acquired "
    "OMV above S$10,000 must route through Boxes 1/6 at file time, the "
    "going-concern exception and explicit-none paths preserved); M05 the "
    "settlement reconciliation floor (settlement_amount_mismatch / "
    "nothing_payable — the payment reconciles to the filed Box-8 liability, "
    "the allocation-ledger redesign stays REGISTERED); M06 the neutral "
    "duplicate-UEN copy (the existence-oracle disclosure retired on all "
    "three sites; the claim-then-verify lifecycle stays REGISTERED); M07 "
    "the REQUIRE_FILING_MFA production default (a factor-less privileged "
    "filer refuses under the strict profile — typed filing_mfa_required — "
    "while the dev/testing profiles keep the P150 grandfather doctrine; "
    "the sole-filer break-glass record stays REGISTERED). NO schema rung — "
    "v1.2.77 holds, the census HOLDS 42/141."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P236: pytest 4142 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5544 · schema v1.2.77 · census 42/141.",
                "> the live truth). At P237: pytest 4171 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5573 · schema v1.2.77 · census 42/141.",
            ),
            ("> **Version**: 3.99.69", "> **Version**: 3.99.70"),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P236: pytest 4142 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5544 · schema v1.2.77 · census 42/141.",
                "> At P237: pytest 4171 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5573 · schema v1.2.77 · census 42/141.",
            ),
            ("> **Version**: 3.99.69", "> **Version**: 3.99.70"),
        ],
    ),
    # CLAUDE: the version header + the backend table row's count
    (
        REPO / "CLAUDE.md",
        [
            ("> **Version**: 2.156.0", "> **Version**: 2.157.0"),
            ("**4142 tests passing, 0 failed, 0 skipped**", "**4171 tests passing, 0 failed, 0 skipped**"),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   3. Runs the backend suite (4142) from the MOUNTED tree", "#   3. Runs the backend suite (4171) from the MOUNTED tree"),
            ("#   backend pytest 4142 passed · vitest 1316 passed · e2e 86 passed", "#   backend pytest 4171 passed · vitest 1316 passed · e2e 86 passed"),
            ('log "backend suite — pytest from /repo/apps/backend (expect 4142 passed)"', 'log "backend suite — pytest from /repo/apps/backend (expect 4171 passed)"'),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_477.md: latest numbered session log (the P236 wave; the native matrix 4142/1316/86); docs/session_475.md is the P235 log; docs/session_473.md is the P234 log.",
                "- docs/session_488.md: latest numbered session log (the P237 wave; the native matrix 4171/1316/86); docs/session_477.md is the P236 log; docs/session_475.md is the P235 log.",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5544%20passing%20(backend%204142%20%C2%B7%20web%201316",
        "tests-5573%20passing%20(backend%204171%20%C2%B7%20web%201316",
    ),
    ("**4142 tests passing**", "**4171 tests passing**"),
    ("**5,544 tests passing** (4142 backend", "**5,573 tests passing** (4171 backend"),
    ("Expected output (post-2026-12-17 P236): 4142 passed", "Expected output (post-2026-12-17 P237): 4171 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the P236 upstream brief (see the refresh summary) moves the target\n   to **4142 / 1316 / 86** at **v1.2.77** (the journal-invariant\n   backstop and truth-surface wave: schema rung v1.2.77 — the\n   validate_balance base-vs-transaction + per-currency arms, the\n   period-window backstop trigger, the posting-txid INSERT force;\n   the reporting base-currency basis; the tax-code PATCH strictness;\n   the census HOLDS 42/141; the P234's 4100 at v1.2.75 and the\n   P235's 4117 at v1.2.76 are superseded; the sentence is pinned to\n   the manifest by the p234/p235 corpus-pins gates).",
        "the P237 upstream brief (see the refresh summary) moves the target\n   to **4171 / 1316 / 86** at **v1.2.77** (the register-execution\n   wave: NO schema rung — v1.2.77 holds, the census HOLDS 42/141; the\n   standing register's M04-M07 + W11 each at the audit-recommended\n   minimum — the stale-DRAFT-F7 gate order, the F8 retained-asset\n   exact-box gate, the settlement reconciliation floor, the neutral\n   duplicate-UEN copy, the REQUIRE_FILING_MFA production default;\n   the P235's 4117 at v1.2.76 and the P236's 4142 at v1.2.77 are\n   superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Figures as of sprint P236 · schema v1.2.77", "Figures as of sprint P237 · schema v1.2.77"),
    ('data-n="5544" data-final="5,544"', 'data-n="5573" data-final="5,573"'),
    (">5,544<", ">5,573<"),
    ("backend 4142 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5544",
     "backend 4171 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5573"),
    ("latest P236", "latest P237"),
    ("remediation plan (P236)", "remediation plan (P237)"),
    ("REMEDIATION_PLAN_2026-12-17_P236.md", "REMEDIATION_PLAN_2026-12-17_P237.md"),
    ("· P236 · generated 2026-12-17", "· P237 · generated 2026-12-17"),
    ("sprint P236 · schema v1.2.77", "sprint P237 · schema v1.2.77"),
    ("P236 · generated 2026-12-17 · schema v1.2.77", "P237 · generated 2026-12-17 · schema v1.2.77"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P237 (upstream, 2026-12-17): the register-execution wave — the standing register's M04-M07 + W11, each at the audit-recommended minimum, NO schema rung (v1.2.77 holds, the census HOLDS 42/141): the stale-DRAFT-F7 gate order (f7_request_expired precedes the compute-first raise); the F8 retained-asset exact-box gate (`retained_asset_boxes_incomplete`); the settlement reconciliation floor (`settlement_amount_mismatch` / `nothing_payable`); the neutral duplicate-UEN copy (the existence oracle retired); the `REQUIRE_FILING_MFA` production default (dev/testing keep the P150 grandfather doctrine). Backend +29 to 4171, web holds 1316 (badge 5573); the runner expect-lines read 4171/1316/86; a mirror refresh is a plain rebuild (no rung to apply).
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
    print(f"[bump p237] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P237",
            "session_log": "session_488",
            "note": P237_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("[bump p237] manifest re-aimed")

    for path, pairs in SWEEPS:
        hits = _sweep(path, pairs)
        print(f"[bump p237] {path.name}: {hits} sweep(s)")

    _sweep(REPO / "README.md", README_SWEEPS)
    _sweep(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", Z_SKILL_SWEEPS)
    _sweep(POSTER, POSTER_SWEEPS)

    # the z-summary addendum (prepended to the living list)
    text = Z_SUMMARY.read_text(encoding="utf-8")
    anchor = "- P236 (upstream, 2026-12-17):"
    if anchor in text and "P237 (upstream, 2026-12-17):" not in text:
        text = text.replace(anchor, Z_SUMMARY_ADDENDUM + anchor, 1)
        Z_SUMMARY.write_text(text, encoding="utf-8")
        print("[bump p237] z-summary addendum prepended")
    else:
        print("[bump p237] z-summary addendum: anchor missing or already present")

    print("[bump p237] done — the corpus surfaces re-aimed at 4171/1316/86/5573 · v1.2.77 · P237")


if __name__ == "__main__":
    main()
