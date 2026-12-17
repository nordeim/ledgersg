# ruff: noqa: E501
"""P236 corpus bump — the honest arithmetic: 4117 + 25 = 4142;
web 1314 + 2 = 1316; badge 4142 + 1316 + 86 = 5544. Schema rung
v1.2.77 (the journal-invariant backstops); the census HOLDS at
42/141. The mypy tests-tree pin HOLDS at 3432 (the wave's 24 new
gate rows were annotated honestly in-step — the P199 doctrine).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4142, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P236_NOTE = (
    "P236 moved backend 4117 → 4142 (+25 the DB-invariant backstop and "
    "truth-surface wave — the four 2026-12-17 independent audit reports "
    "reconciled finding-by-finding: schema rung v1.2.77 [journal."
    "validate_balance gains the per-line base-vs-transaction consistency "
    "arm + the per-currency transaction-balance arm; the NEW "
    "journal.enforce_period_date_window period backstop; the NEW "
    "journal.force_posting_txid INSERT force — the census HOLDS 42/141] + "
    "the reporting base-currency basis (the P&L/BS/get_account_balance "
    "aggregates switch to the base columns — the P98/M-04 convention) + "
    "the tax-code PATCH strictness (the statutory family declares on the "
    "serializer; code joins STATUTORY_FIELDS; the no-op save skip) + the "
    "cold-login mfa_locked UI truth + the health build_sha short form on "
    "the gated public body + the END-banner/ON_ERROR_STOP file-truth "
    "riders + the npm-audit semver fix). The refuted-with-evidence rows: "
    "sessions is_current (the cookie-contract live proof), limit=abc (the "
    "typed 400 verified live), the PUBLIC-EXECUTE definer census (0 on "
    "both DBs), the chk_box18/20 escape (documented by design). The "
    "dev/demo posture family stays IGNORED per the owner's standing "
    "instruction."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P235: pytest 4117 · vitest 1314 (160 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5517 · schema v1.2.76 · census 42/141.",
                "> the live truth). At P236: pytest 4142 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5544 · schema v1.2.77 · census 42/141.",
            ),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P235: pytest 4117 · vitest 1314 (160 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5517 · schema v1.2.76 · census 42/141.",
                "> At P236: pytest 4142 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5544 · schema v1.2.77 · census 42/141.",
            ),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            (
                "expect-lines 4117/1314/86, census gate 42/141",
                "expect-lines 4142/1316/86, census gate 42/141",
            ),
            (
                "live expected counts (4117/1314/86, badge 5517 at last read — the P235 count wave)",
                "live expected counts (4142/1316/86, badge 5544 at last read — the P236 count wave)",
            ),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_475.md: latest numbered session log (the P235 wave; the native matrix 4117/1314/86); docs/session_473.md is the P234 log; docs/session_471.md is the P233 log.",
                "- docs/session_477.md: latest numbered session log (the P236 wave; the native matrix 4142/1316/86); docs/session_475.md is the P235 log; docs/session_473.md is the P234 log.",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5517%20passing%20(backend%204117%20%C2%B7%20web%201314",
        "tests-5544%20passing%20(backend%204142%20%C2%B7%20web%201316",
    ),
    ("**4117 tests passing**", "**4142 tests passing**"),
    ("**5,517 tests passing** (4117 backend", "**5,544 tests passing** (4142 backend"),
    ("Expected output (post-2026-12-17 P235): 4117 passed", "Expected output (post-2026-12-17 P236): 4142 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the P235 upstream brief (see the refresh summary) moves the target\n   to **4117 / 1314 / 86** at **v1.2.76** (the tombstone-backstop\n   and ratchet-truth wave: schema rung v1.2.76 — the EXPIRED\n   tombstone's DB-level terminality [the immutability trigger's\n   DELETE arm widens + the new UPDATE arm]; the pay/declare seams\n   branch EXPIRED to their own typed refusals; the tests-tree mypy\n   ratchet's +123 drift closed with the pin re-pinned 3432; the\n   P233's 4081 at v1.2.75 and the P234's 4100 at v1.2.75 are\n   superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
        "the P236 upstream brief (see the refresh summary) moves the target\n   to **4142 / 1316 / 86** at **v1.2.77** (the journal-invariant\n   backstop and truth-surface wave: schema rung v1.2.77 — the\n   validate_balance base-vs-transaction + per-currency arms, the\n   period-window backstop trigger, the posting-txid INSERT force;\n   the reporting base-currency basis; the tax-code PATCH strictness;\n   the census HOLDS 42/141; the P234's 4100 at v1.2.75 and the\n   P235's 4117 at v1.2.76 are superseded; the sentence is pinned to\n   the manifest by the p234/p235 corpus-pins gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Schema v1.2.76 · census 42 domain objects", "Schema v1.2.77 · census 42 domain objects"),
    ("Figures as of sprint P235 · schema v1.2.76", "Figures as of sprint P236 · schema v1.2.77"),
    ('data-n="5517" data-final="5,517"', 'data-n="5544" data-final="5,544"'),
    (">5,517<", ">5,544<"),
    ("backend 4117 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5517",
     "backend 4142 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5544"),
    ("latest P235", "latest P236"),
    ("remediation plan (P235)", "remediation plan (P236)"),
    ("REMEDIATION_PLAN_2026-12-17_P235.md", "REMEDIATION_PLAN_2026-12-17_P236.md"),
    ("· P235 · generated 2026-12-17", "· P236 · generated 2026-12-17"),
    ("sprint P235 · schema v1.2.76", "sprint P236 · schema v1.2.77"),
    ("P235 · generated 2026-12-17 · schema v1.2.76", "P236 · generated 2026-12-17 · schema v1.2.77"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P236 (upstream, 2026-12-17): the journal-invariant backstop and truth-surface wave — schema rung **v1.2.77** (journal.validate_balance's per-line base-vs-transaction arm + the per-currency transaction arm; the NEW enforce_period_date_window period backstop; the NEW force_posting_txid INSERT force; the census HOLDS 42/141): the reporting aggregates switch to the base-currency columns; the tax-code PATCH statutory family declares on the serializer (+ `code` joins STATUTORY_FIELDS + the no-op save skip); the cold-login mfa_locked UI truth; the health build_sha short form; the END-banner re-pin + the ON_ERROR_STOP header. Backend +25 to 4142, web +2 to 1316 (badge 5544); the runner expect-lines read 4142/1316/86; a mirror refresh applies the rung via `python3 scripts/apply_p236_rung.py` (or a plain rebuild — the schema file carries the rung section).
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
    print(f"[bump p236] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P236",
            "session_log": "session_477",
            "note": P236_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("[bump p236] manifest re-aimed")

    for path, pairs in SWEEPS:
        hits = _sweep(path, pairs)
        print(f"[bump p236] {path.name}: {hits} sweep(s)")

    _sweep(REPO / "README.md", README_SWEEPS)
    _sweep(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", Z_SKILL_SWEEPS)
    _sweep(POSTER, POSTER_SWEEPS)

    # the z-summary addendum (prepended to the living list)
    text = Z_SUMMARY.read_text(encoding="utf-8")
    anchor = "- P235 (upstream, 2026-12-17):"
    if anchor in text and "P236 (upstream, 2026-12-17):" not in text:
        text = text.replace(anchor, Z_SUMMARY_ADDENDUM + anchor, 1)
        Z_SUMMARY.write_text(text, encoding="utf-8")
        print("[bump p236] z-summary addendum prepended")
    else:
        print("[bump p236] z-summary addendum: anchor missing or already present")

    print("[bump p236] done — the corpus surfaces re-aimed at 4142/1316/86/5544 · v1.2.77 · P236")


if __name__ == "__main__":
    main()
