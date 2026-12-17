# ruff: noqa: E501
"""P242 corpus bump — the honest arithmetic: 4280 + 12 = 4292;
web 1316 holds; badge 4292 + 1316 + 86 = 5694. THE RE-BASELINE
AUDIT WAVE (the register-closure epoch's fresh-eyes pass; the two
execution-proven Medium rows landed TDD-first): v1.2.80 → v1.2.81,
the census HOLDS 45/150 (the index rider adds NEITHER a table NOR a
policy — the first census-HOLD rung with an object change since
P204). The mypy tests-tree pin HOLDS at 3432 (the wave's 12 new
rows annotated honestly in-step, zero ratchet rows added).

The README protection: milestone entries' gate lines are DATED
history — SPECIFIC sweeps only, never the plain count sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4292, 1316, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P242_NOTE = (
    "P242 moved backend 4280 → 4292 (+12 the re-baseline audit wave — "
    "the register-closure epoch's fresh-eyes pass over the "
    "never-externally-audited P236–P241 era, executed per the "
    "session-497 record's own recommendation; the audit record: "
    "docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md): "
    "RB1 — the v1.2.81 index rider (the one-live-record invariant's "
    "own DB backstop: the partial unique index "
    "uq_filing_break_glass_one_active ON core.filing_break_glass "
    "(org_id) WHERE status = 'ACTIVE' — the audit's live probe "
    "landed TWO ACTIVE rows for one org on the unfixed tree; the "
    "genuine create-race converts to the typed "
    "break_glass_already_active, never a 500; the census HOLDS "
    "45/150, an index adds neither a table nor a policy) + RB2 — "
    "the Y18 breach-flag residual closed (the seventh "
    "security-lifecycle event: _alert_user stamps the P229 "
    "access_revoked_before cutoff in the flag's atomic write — a "
    "corpus-hit user's other devices answer the typed 401 "
    "access_revoked at their next request; the discovery login "
    "survives by construction: login_user screens BEFORE the mint; "
    "the P141 refusal + the retire-password flow unchanged). The "
    "regression assessment: CLEAN (the four rungs' removed lines "
    "are reformat-class only). The register after this wave: "
    "RB1/RB2 CLOSED — Y17 + the UX/scope notes + the "
    "branch-protection owner action stay REGISTERED; the "
    "dev/demo-posture family stays IGNORED per the owner's "
    "standing instruction."
)

SWEEPS: list[tuple[Path, list[tuple[str, str]]]] = [
    # the two status headers (AGENTS + PAD carry the same line)
    (
        REPO / "AGENTS.md",
        [
            (
                "> the live truth). At P241: pytest 4280 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5682 · schema v1.2.80 · census 45/150.",
                "> the live truth). At P242: pytest 4292 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5694 · schema v1.2.81 · census 45/150.",
            ),
            ("> **Version**: 3.99.74", "> **Version**: 3.99.75"),
        ],
    ),
    (
        REPO / "Project_Architecture_Document.md",
        [
            (
                "> At P241: pytest 4280 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5682 · schema v1.2.80 · census 45/150.",
                "> At P242: pytest 4292 · vitest 1316 (161 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5694 · schema v1.2.81 · census 45/150.",
            ),
            ("> **Version**: 3.99.74", "> **Version**: 3.99.75"),
        ],
    ),
    # CLAUDE: the version header + the backend table row's count
    (
        REPO / "CLAUDE.md",
        [
            ("> **Version**: 2.161.0", "> **Version**: 2.162.0"),
            ("**4280 tests passing, 0 failed, 0 skipped**", "**4292 tests passing, 0 failed, 0 skipped**"),
        ],
    ),
    # the docker runner's expect lines
    (
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   3. Runs the backend suite (4280) from the MOUNTED tree", "#   3. Runs the backend suite (4292) from the MOUNTED tree"),
            ("#   backend pytest 4280 passed · vitest 1316 passed · e2e 86 passed", "#   backend pytest 4292 passed · vitest 1316 passed · e2e 86 passed"),
            ('log "backend suite — pytest from /repo/apps/backend (expect 4280 passed)"', 'log "backend suite — pytest from /repo/apps/backend (expect 4292 passed)"'),
        ],
    ),
    # the z-summary living rows + the session pointer
    (
        REPO / "docker" / "z_sandbox_last_refresh_summary.md",
        [
            (
                "- docs/session_496.md: latest numbered session log (the P241 wave; the native matrix 4280/1316/86); docs/session_494.md is the P240 log; docs/session_492.md is the P239 log.",
                "- docs/session_498.md: latest numbered session log (the P242 wave; the native matrix 4292/1316/86); docs/session_496.md is the P241 log; docs/session_494.md is the P240 log.",
            ),
        ],
    ),
    # the docker README's expect line
    (
        REPO / "docker" / "README.md",
        [
            ("Expected suite totals: backend **4280 passed** · web **1316", "Expected suite totals: backend **4292 passed** · web **1316"),
        ],
    ),
    # the backend TESTING.md tail
    (
        REPO / "apps" / "backend" / "TESTING.md",
        [
            ("**Test Count**: 4280 (manifest-pinned", "**Test Count**: 4292 (manifest-pinned"),
        ],
    ),
    # the Hostinger skill's live figures + the p110 arithmetic
    (
        REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
        [
            ("pytest **4280/4280**, vitest **1316/1316**, rls_smoke **17/17**, ruff/", "pytest **4292/4292**, vitest **1316/1316**, rls_smoke **17/17**, ruff/"),
            ("Manifest for the validated tree: pytest **4280** · vitest **1316**", "Manifest for the validated tree: pytest **4292** · vitest **1316**"),
            (
                "# → 4279 passed + this 1 = 4280/4280 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239/P240/P241 rows ride in the suite's own count now)",
                "# → 4291 passed + this 1 = 4292/4292 (the P225/P226/P227/P228/P230/P232/P233/P234/P235/P236/P237/P238/P239/P240/P241/P242 rows ride in the suite's own count now)",
            ),
        ],
    ),
    # the dev-sandbox SKILL header count
    (
        REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
        [
            (
                "backend pytest (4280/0F/0S — the P241 count; the corpus re-aims with",
                "backend pytest (4292/0F/0S — the P242 count; the corpus re-aims with",
            ),
        ],
    ),
]

# README: SPECIFIC sweeps ONLY (milestone gate lines are dated history)
README_SWEEPS = [
    (
        "tests-5682%20passing%20(backend%204280%20%C2%B7%20web%201316",
        "tests-5694%20passing%20(backend%204292%20%C2%B7%20web%201316",
    ),
    ("**4280 tests passing**", "**4292 tests passing**"),
    ("**5,682 tests passing** (4280 backend", "**5,694 tests passing** (4292 backend"),
    ("Expected output (post-2026-12-17 P241): 4280 passed", "Expected output (post-2026-12-17 P242): 4292 passed"),
]

# the z-sandbox SKILL's target sentence (the c4-pinned label + counts +
# schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the **P241** upstream brief (see the refresh summary) moves the target\n   to **4280 / 1316 / 86** at **v1.2.80** (the M07-deeper\n   sole-filer break-glass record wave: THE SCHEMA RUNG — the NEW\n   core.filing_break_glass + the org-scoped expire_stale_filing_\n   break_glass sweeper + THREE §17b policies, the census MOVES\n   44/147 → 45/150, the register's third object move; the sole-filer\n   filing-gate carve-out + the payment-seam MFA answer + the\n   operator review/revoke shell + the compute-only read doctrine\n   (the P144 rider); the P239's 4217 and the P240's 4242 at v1.2.79\n   are superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
        "the **P242** upstream brief (see the refresh summary) moves the target\n   to **4292 / 1316 / 86** at **v1.2.81** (the re-baseline audit wave —\n   the register-closure epoch's fresh-eyes pass: the v1.2.81 INDEX\n   RIDER, the one-live-record backstop on core.filing_break_glass\n   (the partial unique index uq_filing_break_glass_one_active — the\n   census HOLDS 45/150, an index adds neither a table nor a policy)\n   + the Y18 breach-flag cutoff closed (the seventh lifecycle\n   event); the audit record:\n   docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md; the\n   P240's 4242 and the P241's 4280 at v1.2.80 are superseded; the\n   sentence is pinned to the manifest by the p234/p235 corpus-pins\n   gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Figures: scripts/status_manifest.json (P241, generated 2026-12-17):", "Figures: scripts/status_manifest.json (P242, generated 2026-12-17):"),
    ("backend 4280 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5682.", "backend 4292 · web 1316 · e2e 86 (15 always + 71 gated) · badge 5694."),
    ("Schema v1.2.80 · census 45 domain objects / 150 RLS policies / 40 audit-covered tables.", "Schema v1.2.81 · census 45 domain objects / 150 RLS policies / 40 audit-covered tables (the P242 index rider holds the census — an index adds neither a table nor a policy)."),
    ("Figures as of sprint P241 · schema v1.2.80", "Figures as of sprint P242 · schema v1.2.81"),
    ('data-n="5682" data-final="5,682"', 'data-n="5694" data-final="5,694"'),
    (">5,682<", ">5,694<"),
    ("latest P241", "latest P242"),
    ("remediation plan (P241)", "remediation plan (P242)"),
    ("REMEDIATION_PLAN_2026-12-17_P241.md", "REMEDIATION_PLAN_2026-12-17_P242.md"),
    ("· P241 · generated 2026-12-17", "· P242 · generated 2026-12-17"),
    ("4,280 backend (pytest) · 1,316 web (Vitest)", "4,292 backend (pytest) · 1,316 web (Vitest)"),
    ("5,682 gate-pinned tests", "5,694 gate-pinned tests"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P242 (upstream, 2026-12-17): the re-baseline audit wave — the register-closure epoch's fresh-eyes pass over the never-externally-audited P236–P241 era (the session-497 record's own recommendation), executed with its own ADR; the audit record: **docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md**. THE INDEX RIDER: **v1.2.81** (RB1 — the one-live-record invariant's own DB backstop: the partial unique index `uq_filing_break_glass_one_active` ON core.filing_break_glass (org_id) WHERE status = 'ACTIVE'; the audit's live probe landed TWO ACTIVE rows for one org on the unfixed tree; the genuine create-race converts to the typed `break_glass_already_active`, never a 500) — the census **HOLDS 45/150** (an index adds neither a table nor a policy — the first census-HOLD rung with an object change since P204). RB2 — the Y18 breach-flag residual closed: the seventh security-lifecycle event (`_alert_user` stamps the P229 `access_revoked_before` cutoff in the flag's atomic write — a corpus-hit user's other devices answer the typed 401 `access_revoked` at their next request; the discovery login survives by construction: `login_user` screens BEFORE the mint). The regression assessment: CLEAN (the four rungs' removed lines are reformat-class only). Backend +12 to 4292, web holds 1316 (badge 5694); the runner expect-lines read 4292/1316/86; an EXISTING mirror applies the rider via `python3 scripts/apply_p242_rung.py` (idempotent — the apply_p241 precedent) or a plain rebuild from scratch picks it up from the schema file.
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
    print(f"[bump p242] backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-17",
            "mypy_tests": MYPY_TESTS,
            "wave": "P242",
            "session_log": "session_498",
            "note": P242_NOTE,
        }
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"  manifest: backend {BACKEND} · badge {BADGE} · wave P242")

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

    print("[bump p242] done — every corpus-truth surface re-aimed")


if __name__ == "__main__":
    main()
