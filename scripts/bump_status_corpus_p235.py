# ruff: noqa: E501
"""P235 corpus bump — the honest arithmetic: 4100 + 17 = 4117;
badge 4117 + 1314 + 86 = 5517. Schema rung v1.2.76 (the tombstone
backstop); the census HOLDS at 42/141. The tests-tree mypy pin
re-pins DOWNWARD 3441 -> 3432 (the annotation slice closed the
+123 drift). The manifest gains `mypy_tests`, `wave` and
`session_log` (the c-rows pin the headers' mypy cell, the ruff x3
convention, the z-summary pointer and the wave label).

The README protection: the P234 milestone entry's gate line
("backend **4100 ×2** · … badge **5500**") is DATED history — the
README gets SPECIFIC sweeps only (the badge line, the breakdown
row, the exec block, the suite table, the expected-output line),
never the plain 4100->4117 sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4117, 1314, 86
BADGE = BACKEND + WEB + E2E
MYPY_TESTS = 3432
MANIFEST = REPO / "scripts" / "status_manifest.json"

P235_TAIL = (
    "the tombstone-backstop and ratchet-truth wave — the session-475 "
    "fresh-eyes audit over the P234 changes: the EXPIRED tombstone's "
    "DB-level terminality [schema rung v1.2.76 — the immutability "
    "trigger's DELETE arm widens with the tombstone's own message + "
    "the NEW UPDATE arm refuses OLD.status = 'EXPIRED' outright: the "
    "retired row never recomputes, never extends, never files, never "
    "declares, never pays; the retirement write itself is untouched "
    "(the guard reads OLD); the successor mint is an INSERT; the "
    "three bodies in step — §11e, the P235 rung section, "
    "scripts/apply_p235_rung.py] + the remedy-truth sweep's two "
    "MISSED seams [pay_return's non-FILED refusal advertised 'file "
    "the return first' on a tombstone — a dead path post-P234; the "
    "seam branches to its own typed return_expired_unpayable naming "
    "the FILED statutory record as the pay seam + the generic "
    "branch's URL gains the /api/v1/{org_id} prefix. "
    "declare_incidental_exempt's window refused only FILED/AMENDED — "
    "a computed-then-expired F7 with a live pool ADMITTED the reg "
    "29(3) write (the terminality violation); the seam branches to "
    "its own typed return_expired_undeclarable BEFORE the pool "
    "check] + the P234 EXPIRED copies widen to name the "
    "FILED/AMENDED record (request_f7 accepts both sources) + THE "
    "TESTS-TREE MYPY RATCHET'S +123 DRIFT CLOSED (the register's "
    "head row — the P203 tree measured exactly 3441; the delta was "
    "purely the post-P204 modules, +124/-1 across 35 files fully "
    "mapped by a (file, message) multiset diff; the annotation "
    "slice fixed every added finding honestly — real types per the "
    "P199 doctrine; the pin re-pins DOWNWARD 3441 -> 3432 and the "
    "ratchet joins the suite as a standing pytest row: the 'carried, "
    "not measured' failure mode dies structurally) + the docs-truth "
    "family (the false-green 3441/3441 mypy cells re-aim at the "
    "manifest-pinned 3432; the ruff x3 convention; the z-summary "
    "session pointer; the wave-label pin; the Tailwind-V4 report's "
    "provenance note); tests/gst/test_tombstone_seams_p235.py, 6 "
    "rows + tests/security/test_tombstone_backstop_p235.py, 5 rows "
    "+ tests/security/test_mypy_slice_p235.py, 2 rows + tests/"
    "security/test_corpus_pins_p235.py, 4 rows; schema rung v1.2.76 "
    "applied to both live DBs; the census HOLDS 42/141"
)
P235_NOTE = (
    "P235 moved backend 4100 \u2192 4117 (+17 "
    + P235_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.75 \u2192 v1.2.76 (the tombstone-backstop rung); the census HOLDS at 42/141; the tests-tree mypy pin re-pins 3441 \u2192 3432. Badge 5500 \u2192 5517. "
)

# the living count surfaces (the DATED addenda are excluded — they
# keep their own era's figures and gain the P235 rows separately)
COUNT_SURFACES = [
    "AGENTS.md",
    "CLAUDE.md",
    "Project_Architecture_Document.md",
    "docs/DEPLOYMENT.md",
    "apps/backend/TESTING.md",
    "docs/ledgersg-hostinger-vps-deployment_SKILL.md",
    "docker/README.md",
    "docker/run_z_sandbox_tests.sh",
]

# the SPECIFIC pairs run BEFORE the generic count sweeps
SPECIFIC_SWEEPS = [
    # the Hostinger validation-log arithmetic line (the P234 walk)
    (
        "4099 passed + this 1 = 4100/4100 (the P225/P226/P227/P228/P230/P232/P233/P234 rows ride in the suite's own count now)",
        "4116 passed + this 1 = 4117/4117 (the P225/P226/P227/P228/P230/P232/P233/P234/P235 rows ride in the suite's own count now)",
    ),
    # the Hostinger end-state figures (the p213-pinned living rows)
    (
        "pytest **4100/4100**, vitest **1314/1314**, rls_smoke **17/17**",
        "pytest **4117/4117**, vitest **1314/1314**, rls_smoke **17/17**",
    ),
    (
        "Manifest for the validated tree: pytest **4100** · vitest **1314**",
        "Manifest for the validated tree: pytest **4117** · vitest **1314**",
    ),
    # the DEPLOYMENT §9 expected-output line (the living row; the
    # label re-aims with the count)
    (
        "expected (post-2026-12-16 P234): 4100 passed, 0 failed, 0 skipped",
        "expected (post-2026-12-17 P235): 4117 passed, 0 failed, 0 skipped",
    ),
    # the AGENTS/PAD status line (the mypy cell + ruff x3 + the
    # schema version re-aim together)
    (
        "At P234: pytest 4100 · vitest 1314 (160 files) · tsc 0 · eslint 0 · ruff ×2 0 · mypy 0/0 + 3441/3441 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5500 · schema v1.2.75 · census 42/141.",
        "At P235: pytest 4117 · vitest 1314 (160 files) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 (tests) · rls_smoke 17/17 · e2e 86 · mobile-nav 17/17 · badge 5517 · schema v1.2.76 · census 42/141.",
    ),
    # the AGENTS/PAD version cells
    ("> **Version**: 3.99.67", "> **Version**: 3.99.68"),
    ("> **Last Updated**: 2026-12-16", "> **Last Updated**: 2026-12-17"),
    # the CLAUDE current rows (the Database row + the Backend row)
    ("| **Database** | v1.2.75 |", "| **Database** | v1.2.76 |"),
    (
        "**4100 tests passing, 0 failed, 0 skipped**",
        "**4117 tests passing, 0 failed, 0 skipped**",
    ),
    # the backend README's schema line (the p214 doc-truth pin)
    (
        "database_schema.sql    # PostgreSQL schema v1.2.75 (the sole schema authority",
        "database_schema.sql    # PostgreSQL schema v1.2.76 (the sole schema authority",
    ),
    # the docker README's two expect rows
    (
        "### Backend (expect 4100 passed — the manifest's own count, see below)",
        "### Backend (expect 4117 passed — the manifest's own count, see below)",
    ),
    (
        "Expected suite totals: backend **4100 passed** · web **1314",
        "Expected suite totals: backend **4117 passed** · web **1314",
    ),
    # the runner script's three rows
    (
        "#   3. Runs the backend suite (4100) from the MOUNTED tree",
        "#   3. Runs the backend suite (4117) from the MOUNTED tree",
    ),
    (
        "#   backend pytest 4100 passed · vitest 1314 passed · e2e 86 passed",
        "#   backend pytest 4117 passed · vitest 1314 passed · e2e 86 passed",
    ),
    (
        'log "backend suite — pytest from /repo/apps/backend (expect 4100 passed)"',
        'log "backend suite — pytest from /repo/apps/backend (expect 4117 passed)"',
    ),
    # the z-summary living rows
    (
        "expect-lines 4100/1314/86, census gate 42/141",
        "expect-lines 4117/1314/86, census gate 42/141",
    ),
    (
        "live expected counts (4100/1314/86, badge 5500 at last read — the P234 count wave)",
        "live expected counts (4117/1314/86, badge 5517 at last read — the P235 count wave)",
    ),
    # the z-summary session pointer (the W7 fix)
    (
        "- docs/session_469.md: latest numbered session log (the P232 wave; the native matrix 4061/1314/86); docs/session_467.md is the P231 log; docs/session_459.md is the P227 log.",
        "- docs/session_475.md: latest numbered session log (the P235 wave; the native matrix 4117/1314/86); docs/session_473.md is the P234 log; docs/session_471.md is the P233 log.",
    ),
    # the setup-SKILL header (the living count under the promise)
    (
        "backend pytest (4100/0F/0S — the P234 count; the corpus re-aims with",
        "backend pytest (4117/0F/0S — the P235 count; the corpus re-aims with",
    ),
    # the TESTING.md count row
    (
        "**Test Count**: 4100 (manifest-pinned — `scripts/status_manifest.json`)",
        "**Test Count**: 4117 (manifest-pinned — `scripts/status_manifest.json`)",
    ),
]

PLAIN_SWEEPS = [
    ("4100", "4117"),
    ("5500", "5517"),
    ("5,500", "5,517"),
    ("At P234:", "At P235:"),
]

# README: SPECIFIC sweeps ONLY (the P234 milestone entry's gate line
# is dated history — the plain 4100/5500 sweeps must not touch it)
README_SWEEPS = [
    (
        "tests-5500%20passing%20(backend%204100",
        "tests-5517%20passing%20(backend%204117",
    ),
    (
        "**4100 tests passing**",
        "**4117 tests passing**",
    ),
    (
        "**5,500 tests passing** (4100 backend",
        "**5,517 tests passing** (4117 backend",
    ),
    (
        "Expected output (post-2026-12-16 P234): 4100 passed",
        "Expected output (post-2026-12-17 P235): 4117 passed",
    ),
]

# the z-sandbox SKILL's §0.1 target sentence (the c4-pinned label +
# the counts + the schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the P234 upstream brief (see the refresh summary) moves the target\n   to **4100 / 1314 / 86** at **v1.2.75** (the remedy-truth and\n   env-parity wave: NO schema rung — v1.2.75 holds; the EXPIRED\n   tombstone's refusals name the honest remedy at both seams + the\n   create-f8 race catch narrows to the P219 doctrine + the webauthn\n   ratelimit pair becomes live env knobs; the P232 brief's 4061 at\n   v1.2.74 and the P233's 4081 at v1.2.75 are superseded; the\n   sentence is pinned to the manifest by the p234 corpus-pins\n   gate).",
        "the P235 upstream brief (see the refresh summary) moves the target\n   to **4117 / 1314 / 86** at **v1.2.76** (the tombstone-backstop\n   and ratchet-truth wave: schema rung v1.2.76 — the EXPIRED\n   tombstone's DB-level terminality [the immutability trigger's\n   DELETE arm widens + the new UPDATE arm]; the pay/declare seams\n   branch EXPIRED to their own typed refusals; the tests-tree mypy\n   ratchet's +123 drift closed with the pin re-pinned 3432; the\n   P233's 4081 at v1.2.75 and the P234's 4100 at v1.2.75 are\n   superseded; the sentence is pinned to the manifest by the\n   p234/p235 corpus-pins gates).",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("Schema v1.2.75 · census 42 domain objects", "Schema v1.2.76 · census 42 domain objects"),
    ("Figures as of sprint P234 · schema v1.2.75", "Figures as of sprint P235 · schema v1.2.76"),
    ('data-n="5500" data-final="5,500"', 'data-n="5517" data-final="5,517"'),
    (">5,500<", ">5,517<"),
    ("backend 4100 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5500",
     "backend 4117 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5517"),
    ("latest P234", "latest P235"),
    ("remediation plan (P234)", "remediation plan (P235)"),
    ("REMEDIATION_PLAN_2026-12-16_P234.md", "REMEDIATION_PLAN_2026-12-17_P235.md"),
    ("· P234 · generated 2026-12-16", "· P235 · generated 2026-12-17"),
    ("sprint P234 · schema v1.2.75", "sprint P235 · schema v1.2.76"),
    ("P234 · generated 2026-12-16 · schema v1.2.75", "P235 · generated 2026-12-17 · schema v1.2.76"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"

Z_SUMMARY_ADDENDUM = """- P235 (upstream, 2026-12-17): the tombstone-backstop and ratchet-truth wave — schema rung **v1.2.76** (the immutability trigger's EXPIRED terminality: the DELETE arm widens with the tombstone's own message + the NEW UPDATE arm refuses `OLD.status = 'EXPIRED'` — the retired row never mutates; the census HOLDS 42/141): the pay seam branches EXPIRED to the typed `return_expired_unpayable`; the declare seam branches to the typed `return_expired_undeclarable`; the tests-tree mypy ratchet's +123 drift closed (the pin re-pins 3441 → 3432 and the ratchet joins the suite as a standing pytest row). Backend +17 to 4117 (badge 5517); the runner expect-lines read 4117/1314/86; a mirror refresh applies the rung via `python3 scripts/apply_p235_rung.py` (or a plain rebuild — the schema file carries the rung section).
"""

ENV_ADDENDUM = """\n# Execution addendum — 2026-12-17 P235 upstream brief\n\nThe mirror target moves to **4117 / 1314 / 86** at schema **v1.2.76** (the tombstone-backstop rung — the immutability trigger's EXPIRED terminality; the census gate 42/141 unchanged): a mirror refresh runs `python3 scripts/apply_p235_rung.py` (both live DBs) or a plain rebuild (the schema file carries the P235 rung section). The pay seam's EXPIRED refusal is the new typed `return_expired_unpayable`; the declare seam's is `return_expired_undeclarable`. The tests-tree mypy pin re-pins 3441 → 3432 (the annotation slice); the runner expect-lines read 4117/1314/86.\n"""

SKILL_ADDENDUM = """\n### P235 session notes (2026-12-17 — the tombstone-backstop and ratchet-truth wave)\n\n- **The schema rung v1.2.76** (the immutability trigger's EXPIRED terminality) applied to BOTH live DBs via `python3 scripts/apply_p235_rung.py` — the three-body identity (§11e + the rung section + the script) is pinned by the b4 row; the p234 n5 pin re-aimed at the new script (the P233 moved-forward convention: the re-application site moves to the LATEST rung each rung wave).\n- **The tests-tree mypy ratchet closure (the register's head row):** measure the P203 pin tree itself first (a clean git worktree + the same venv + the same `.env` — the P203 tree reads exactly 3441; the drift is purely the post-P204 modules). The delta maps by a (file, message) MULTISET diff (sets undercount duplicate messages) — the +124/−1 across 35 files. Fix every ADDED finding honestly (real types per the P199 doctrine); re-pin DOWNWARD at the measured count (the shrink-only policy's own honest-shrink path); and make the ratchet a standing pytest row (the m1 subprocess gate — the "carried, not measured" failure mode dies structurally).\n- **The fetchone()-narrowing house pattern:** never a blind `[0]` on `tuple | None` — assert the row before indexing (a small `_returning_id` helper for INSERT...RETURNING sites, `cast(UUID, row[0])` as the return). The Django-wrapped IntegrityError's `str()` includes the DETAIL's failing-row dump — a regex match on "expired|tombstone" can FALSE-MATCH the row's own status value (the b1 tautology, caught mid-RED: keep the mutation box-consistent so the trigger is the only possible refusal, and pin the exact message phrase).\n- **The corpus-bump protection class (the P234 lesson holds):** the README's P234 milestone entry carries "backend **4100 ×2** · badge **5500**" as DATED history — SPECIFIC sweeps only on that file; the version-pin sweep (v1.2.75 → v1.2.76) targets ASSERTION-shaped needles in the tests tree only (the attribution comments keep their era).\n"""

# the README's Latest Milestone heading — the P235 entry prepended
MILESTONE_ENTRY = """#### 🎉 P235 Sprint: The Tombstone-Backstop and Ratchet-Truth Batch (the EXPIRED Tombstone's DB-Level Terminality; the Pay/Declare Seams' Honest Refusals; the Tests-Tree Mypy +123 Drift Closed — the Register's Head Row) — 2026-12-17 (session 475)

- ✅ **P235/W3 (the headline): the tombstone's terminality is enforced at the DB level.** The §11e immutability trigger guarded FILED/AMENDED only — any UPDATE on a retired tombstone passed every arm and a direct DELETE erased the revision history. Schema rung **v1.2.76**: the DELETE arm widens with the tombstone's own message + the new UPDATE arm refuses `OLD.status = 'EXPIRED'` outright. The retirement write itself is untouched (the guard reads OLD); the successor mint is an INSERT.
- ✅ **P235/W1+W2: the remedy-truth sweep's two missed seams.** `pay_return`'s non-FILED refusal advertised "file the return first" on a tombstone (a dead path post-P234) — its own typed `return_expired_unpayable` now names the FILED statutory record as the pay seam (and the generic URL gains the `/api/v1/{org_id}` prefix). `declare_incidental_exempt`'s window admitted EXPIRED — a computed-then-expired F7 with a live pool took the reg 29(3) write; its own typed `return_expired_undeclarable` fires BEFORE the pool check.
- ✅ **P235/W4+W5: the tests-tree mypy ratchet's +123 drift CLOSED (the register's head row).** The P203 tree measured exactly 3441 (the pin was honest); the delta was purely the post-P204 modules (+124/−1 across 35 files, fully mapped). The annotation slice fixed every added finding (real types per the P199 doctrine); the pin re-pins DOWNWARD **3441 → 3432**; and the ratchet joins the suite as a standing pytest row — the "carried, not measured" failure mode (31 waves of claims never run) dies structurally. The false-green "3441/3441 (tests)" cells re-aim at the manifest-pinned truth.
- ✅ **The gate (post-change)**: backend **4117 ×2** · vitest **1314/1314** · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + **3432/3432 (tests — the re-pinned ratchet, a standing suite row)** · e2e **86/86** (mobile-nav 17/17 — the 26th consecutive proof) · rls_smoke 17/17 · badge **5517** · schema **v1.2.76** · census 42/141.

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
    # 1. the manifest (full rewrite of the count fields + the new
    #    mypy_tests / wave / session_log fields)
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    m["backend"] = BACKEND
    m["web_unit"] = WEB
    m["e2e"] = E2E
    m["e2e_always"] = 15
    m["e2e_gated"] = 71
    m["badge_total"] = BADGE
    m["generated_at"] = "2026-12-17"
    m["mypy_tests"] = MYPY_TESTS
    m["wave"] = "P235"
    m["session_log"] = "session_475"
    m["note"] = P235_NOTE + m["note"]
    MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("manifest rewritten")

    # 2. the specific sweeps on every count surface
    for name in COUNT_SURFACES:
        hits = _sweep(REPO / name, list(SPECIFIC_SWEEPS))
        print(f"specific: {name} ({hits} hits)")

    # 3. the plain count sweeps (AFTER the specific pairs)
    for name in COUNT_SURFACES:
        _sweep(REPO / name, list(PLAIN_SWEEPS))

    # 4. README (specific only — the dated milestone protected)
    _sweep(REPO / "README.md", list(README_SWEEPS))

    # 5. the z-sandbox SKILL sentence
    _sweep(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", list(Z_SKILL_SWEEPS))

    # 6. the poster
    _sweep(POSTER, list(POSTER_SWEEPS))

    # 7. the z-summary addendum (prepended to the brief list)
    text = Z_SUMMARY.read_text(encoding="utf-8")
    anchor = "- P234 (upstream, 2026-12-16): the remedy-truth and env-parity wave"
    assert anchor in text, "the z-summary brief anchor must exist"
    text = text.replace(anchor, Z_SUMMARY_ADDENDUM + anchor, 1)
    Z_SUMMARY.write_text(text, encoding="utf-8")
    print("z-summary addendum prepended")

    # 8. the env-settings addendum (prepended to the previous one)
    env = REPO / "docker" / "env_settings_explained.md"
    text = env.read_text(encoding="utf-8")
    anchor = "# Execution addendum — 2026-12-16 P234 upstream brief"
    assert anchor in text, "the env-settings anchor must exist"
    text = text.replace(anchor, ENV_ADDENDUM.lstrip("\n") + "\n" + anchor, 1)
    env.write_text(text, encoding="utf-8")
    print("env-settings addendum prepended")

    # 9. the setup-SKILL addendum (appended at the end)
    skill = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    text = skill.read_text(encoding="utf-8")
    text = text.rstrip("\n") + "\n" + SKILL_ADDENDUM
    skill.write_text(text, encoding="utf-8")
    print("setup-SKILL addendum appended")

    # 10. the README milestone entry (prepended before the P234 one)
    readme = REPO / "README.md"
    text = readme.read_text(encoding="utf-8")
    anchor = "#### 🎉 P234 Sprint: The Remedy-Truth and Env-Parity Batch"
    assert anchor in text, "the README milestone anchor must exist"
    text = text.replace(anchor, MILESTONE_ENTRY + anchor, 1)
    readme.write_text(text, encoding="utf-8")
    print("README milestone prepended")


if __name__ == "__main__":
    main()
