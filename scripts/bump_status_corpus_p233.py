# ruff: noqa: E501
"""P233 corpus bump — the honest arithmetic: 4061 + 20 = 4081;
badge 4081 + 1314 + 86 = 5481. Schema rung v1.2.75 (the
terminality-and-truth wave); the census HOLDS at 42/141. The
manifest note carries the P233 tail. The living corpus surfaces
re-aim in-step; the DATED addenda (the P231/P232 briefs) stay as
history. The label-truth set rides along (the AUDIT-2 finds): the
README breakdown rows (1242/151, 85/70 — the P183-era figures), the
README exec block (795/97, 38, 53 — the P73/P83-era figures), the
README milestone heading (P110, 122 waves stale), the setup-SKILL
header (4036 — the P231 count) + its P232 note (the 4060/5460
off-by-one), the Hostinger arithmetic line (the mangled 4016), and
the AGENTS/PAD version cells (3.99.49 → the CHANGELOG's 3.99.66).
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4081, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P233_TAIL = (
    "the terminality-and-truth wave — the session-471 fresh-eyes "
    "audit over the P232 changes: the EXPIRED tombstone joins "
    "generate_f5's immutable family (the force-recompute "
    "resurrection closed — force → COMPUTED → extend → file walked "
    "the whole un-death chain, and with a successor minted the "
    "resurrection UPDATE violated uq_gst_return_f7_active as an "
    "unhandled 500) + the F8 degenerate-segment typed refusal "
    "(f8_degenerate_segment — the same-day registration and the "
    "one-day-remainder shapes died as raw 500s; the rederive seam's "
    "off-by-one closed in-step) + the create-f8 race closure (the "
    "lost concurrent POST answers 201 with the winner's row) + the "
    "declaration-gate row lock (the staleness-closure TOCTOU) + the "
    "v1.2.75 rung (the trigger's evidence-append clause hardens "
    "from the LIKE prefix test to the LITERAL prefix test — a "
    "wildcard inside the historical notes can no longer admit a "
    "rewrite) + the unpinned-corpus re-aim with the p233 "
    "corpus-pins gate (the drift class dies: the README breakdown "
    "rows, the README exec block, DEPLOYMENT §9, the setup-SKILL "
    "header, the AGENTS/PAD version cells — all manifest-pinned "
    "now); tests/gst/test_expired_terminality_p233.py, 4 rows + "
    "tests/gst/test_f8_segment_repairs_p233.py, 10 rows + "
    "tests/security/test_corpus_pins_p233.py, 5 rows + the P232 "
    "route module's a5b attributability control (the viewer "
    "fixture re-pointed to a Bearer-minted client)"
)
P233_NOTE = (
    "P233 moved backend 4061 \u2192 4081 (+20 "
    + P233_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.74 \u2192 v1.2.75 (the terminality-and-truth rung); the census HOLDS at 42/141. Badge 5461 \u2192 5481. "
)

# the living count surfaces (the DATED addenda are excluded — they
# keep their own era's figures and gain the P233 rows separately)
COUNT_SURFACES = [
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "Project_Architecture_Document.md",
    "docs/DEPLOYMENT.md",
    "apps/backend/TESTING.md",
    "apps/backend/README.md",
    "docs/ledgersg-hostinger-vps-deployment_SKILL.md",
    "docker/README.md",
    "docker/run_z_sandbox_tests.sh",
]

# the SPECIFIC pairs run BEFORE the generic count sweeps (a specific
# line that would be mangled by the generic pass — the Hostinger
# arithmetic line's 4016, the setup-SKILL header's era label, the
# README's P183-era breakdown figures)
SPECIFIC_SWEEPS = [
    # the Hostinger validation-log arithmetic line (the P232-era
    # mangle: 4016 was never any wave's count; the honest P233 walk)
    (
        "4016 passed + this 1 = 4061/4061 (the P225/P226/P227/P228/P230 rows ride in the suite's own count now)",
        "4080 passed + this 1 = 4081/4081 (the P225/P226/P227/P228/P230/P232/P233 rows ride in the suite's own count now)",
    ),
    # the setup-SKILL header (the P231-era figure under the promise
    # "the corpus re-aims with every wave")
    (
        "backend pytest (4036/0F/0S — the P231 count; the corpus re-aims with",
        "backend pytest (4081/0F/0S — the P233 count; the corpus re-aims with",
    ),
    # the setup-SKILL's P232 session note (the off-by-one the p228
    # invariant row produced — the note's own era corrected)
    (
        "the p84/p213/p214/p216 family fails until the corpus bump lands (the counts 4060/5460 + the poster P232 re-aim)",
        "the p84/p213/p214/p216 family fails until the corpus bump lands (the counts 4061/5461 + the poster P232 re-aim)",
    ),
    # the README breakdown table's P183-era frontend figure
    (
        "| **Frontend Unit Tests** | 1242 passing (151 files;",
        "| **Frontend Unit Tests** | 1314 passing (160 files;",
    ),
    # the README breakdown table's e2e split (the row's own headline
    # must add up — the p228 W7 row's family)
    (
        "| **E2E Specs** | 85 specs (15 always + 70 backend-gated)",
        "| **E2E Specs** | 86 specs (15 always + 71 backend-gated)",
    ),
    # the README exec block's P73/P83-era figures
    (
        "npm test                    # Vitest unit suite (795 tests, 97 files",
        "npm test                    # Vitest unit suite (1314 tests, 160 files",
    ),
    (
        "(38 backend-gated specs skip with reasons)",
        "(71 backend-gated specs skip with reasons)",
    ),
    (
        "npm run test:e2e:full       # all 53 tests",
        "npm run test:e2e:full       # all 86 tests",
    ),
    # the README backend row's attribution (the +19 was P231's under
    # the 4036 count — two waves stale; the +20 that produces 4081
    # is P233's)
    (
        "4061 passing, 0 skipped (+19 the P230 seam-completion rows",
        "4081 passing, 0 skipped (+20 the P233 terminality-and-truth rows",
    ),
    # the AGENTS/PAD version cells (the P216-era 3.99.49; the
    # CHANGELOG's current head is 3.99.66)
    ("> **Version**: 3.99.49", "> **Version**: 3.99.66"),
]

PLAIN_SWEEPS = [
    ("4061", "4081"),
    ("5461", "5481"),
    ("5,461", "5,481"),
    ("At P232:", "At P233:"),
    ("post-2026-12-16 P232", "post-2026-12-16 P233"),
    ("schema v1.2.74", "schema v1.2.75"),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("(P232, generated 2026-12-16)", "(P233, generated 2026-12-16)"),
    ("backend 4061 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5461",
     "backend 4081 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5481"),
    ("Schema v1.2.74 · census 42", "Schema v1.2.75 · census 42"),
    ("Figures as of sprint P232 · schema v1.2.74",
     "Figures as of sprint P233 · schema v1.2.75"),
    ('data-n="5461" data-final="5,461"', 'data-n="5481" data-final="5,481"'),
    (">5,461<", ">5,481<"),
    ("latest P232", "latest P233"),
    ("remediation plan (P232)", "remediation plan (P233)"),
    ("REMEDIATION_PLAN_2026-12-16_P232.md", "REMEDIATION_PLAN_2026-12-16_P233.md"),
    ("· P232 · generated 2026-12-16 · schema v1.2.74",
     "· P233 · generated 2026-12-16 · schema v1.2.75"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"
Z_SUMMARY_SWEEPS = [
    ("expect-lines 4061/1314/86, census gate 42/141",
     "expect-lines 4081/1314/86, census gate 42/141"),
    ("live expected counts (4061/1314/86, badge 5461 at last read — the P232 count wave)",
     "live expected counts (4081/1314/86, badge 5481 at last read — the P233 count wave)"),
]

Z_SUMMARY_ADDENDUM = """- P233 (upstream, 2026-12-16): the terminality-and-truth wave — schema rung **v1.2.75** (the session-471 fresh-eyes audit over the P232 changes: the EXPIRED tombstone joins generate_f5's immutable family [the force-recompute resurrection closed]; the F8 degenerate-segment typed refusal `f8_degenerate_segment`; the create-f8 race closure [the lost concurrent POST answers 201 with the winner]; the declaration-gate row lock; the trigger's evidence-append clause hardens from the LIKE prefix test to the LITERAL prefix test). Backend +20 to 4081 (badge 5481); the runner expect-lines read 4081/1314/86; the schema header reads v1.2.75; the census HOLDS 42/141. The next rebuild picks the rung up from the schema file itself; an EXISTING mirror applies it via `python3 scripts/apply_p233_rung.py` (idempotent — the apply_p232 precedent) or a plain rebuild from scratch.
"""

ENV_ADDENDUM = """\n# Execution addendum — 2026-12-16 P233 upstream brief\n\nThe mirror target moves to **4081 / 1314 / 86** at schema **v1.2.75** (the terminality-and-truth rung: the immutability trigger's evidence-append clause hardens from the LIKE prefix test to the LITERAL prefix test — `left() IS NOT DISTINCT FROM`; the service level: the EXPIRED tombstone refuses force-recompute, the F8 degenerate segment refuses typed, the create race answers with the winner). A fresh build picks the rung up from the schema file; an existing mirror applies it idempotently via `python3 scripts/apply_p233_rung.py` (the apply_p232 precedent). The runner expect-lines and the census gate (42/141) are unchanged in form.\n"""

SKILL_ADDENDUM = """\n### P233 session notes (2026-12-16 — the terminality-and-truth wave)\n\n- The schema rung **v1.2.75** (the trigger's literal-prefix hardening) applied to BOTH live DBs via `python3 scripts/apply_p233_rung.py` (idempotent; the verify pass prints `the literal-prefix clause present, the LIKE form retired` on each DB — NOTE the p232 script's own verify probe had to avoid quote-bearing LIKE patterns: a `''` inside a psql `-c` string literal is ONE quote, so a pattern meant to match two literal quotes needs `''''` — prefer quote-free probe substrings). The fresh-install path re-proven on a scratch DB (FRESH LOAD OK — the literal clause present, the LIKE residue zero, the census 141).\n- **The p228 identical-bodies invariant constrains the rung shape:** the schema allows EXACTLY TWO definitions of `gst.prevent_filed_return_mutation` (§11e + the LATEST rung) and exactly TWO trigger-creation sites — a new rung that adds a THIRD body fails the p228 count. The P233 shape: the new rung owns the re-application (the CREATE OR REPLACE + the DROP/CREATE trigger pair), and the PRIOR rung's duplicate body is RETIRED in-step (its (a) block becomes a pointer comment: "the re-application site moved FORWARD to the latest rung").\n- **The p158 raw-scan lesson applies to comment QUOTES too:** comment lines carrying `''` or `'%'` are fine (paired), but a possessive apostrophe (a SINGLE unpaired one) before the RS-AT description run (schema lines ~4320/7742) breaks the adjacent-literal quote-pairing and the gate fails with "the RS-AT description run must be findable". Schema comments stay possessive-free ("the zero-notes shape of the service stamp", never "the service stamp's").\n- The version-gate sweep: `python3 scripts/reaim_version_gates_p233.py` re-aimed 42 assertion literals across 37 test files (the header/changelog pins 1.2.74 → 1.2.75) — run it BEFORE the gate modules, never after.\n- The tests-tree mypy ratchet (`scripts/.mypy_tests_baseline`, 3441) counts NEW test files' findings: the P233 gate modules were written mypy-clean (typed dict returns, `cast` for the managed=False nullable-notes divergence, Optional-guarded `first()` results, a dict-state closure instead of function attributes) — a new test file that adds findings fails `make -C apps/backend lint-mypy-tests`.\n- The fallout run's expected corpus failures: the p84/p213/p214/p216/p225 family fails until the corpus bump lands (the counts 4081/5481 + the poster P233 re-aim) — bump FIRST, then the final matrix.\n"""

# the README's Latest Milestone heading — the P233 entry prepended
# (the section's own reverse-chronological convention; the P110-era
# history below stays as history)
MILESTONE_ENTRY = """#### 🎉 P233 Sprint: The Terminality-and-Truth Batch (the EXPIRED-Tombstone Resurrection Closed; the F8 Degenerate-Segment Typed Refusal; the Create Race + Declaration Lock; the Literal-Prefix Trigger Rung v1.2.75; the Unpinned-Corpus Gate) — 2026-12-16 (session 471)

- ✅ **P233/Z1 (the headline): the EXPIRED tombstone is terminal at EVERY seam.** `generate_f5`'s immutable family widens to FILED/AMENDED/EXPIRED — the force-recompute resurrection (force → COMPUTED → extend → file, the P232 remedy chain's own advertised path) is closed; with a successor minted the resurrection UPDATE violated `uq_gst_return_f7_active` as an unhandled 500.
- ✅ **P233/Z2/Z3/Z4: the F8 create hygiene.** The degenerate same-day segment (a same-day registration; a last F5 ending dereg − 1 day) refuses typed `f8_degenerate_segment` (was a raw 500); the rederive seam's off-by-one closes in-step (an F5 filing under a live F8 no longer 500s); the concurrent double-POST answers 201 with the winner's row; the declaration/schedule gate locks (`select_for_update` — the staleness void reads a LOCKED row).
- ✅ **P233/Z6 (schema rung v1.2.75): the trigger's append-only evidence clause is LITERALLY append-only.** The LIKE prefix test (a wildcard inside the historical notes admitted a rewrite of the wildcard region) retires; `left() IS NOT DISTINCT FROM` takes its place; the NULL→text introduction stays sanctioned (the stamp's own zero-notes shape).
- ✅ **P233/Z7/Z8: the unpinned-corpus drift class dies.** Six stale surfaces re-aimed (the README breakdown rows 1242/151 + 85/70, the README exec block 795/97/38/53, the setup-SKILL header 4036, the Hostinger arithmetic, the AGENTS/PAD version cells) + the standing gate `tests/security/test_corpus_pins_p233.py` (5 rows) pins them to the manifest — the next count change without a matching surface edit FAILS the suite.
- ✅ **The gate (post-change)**: backend **4081 ×2** · vitest **1314/1314** · tsc 0 · eslint 0 · ruff 0 · mypy 0/0 + 3441/3441 (tests) · e2e **86/86** (mobile-nav 17/17 — the 24th consecutive proof) · rls_smoke 17/17 · badge **5481** · schema **v1.2.75** · census 42/141.

"""


def _sweep(path: Path, pairs: list[tuple[str, str]]) -> int:
    text = path.read_text()
    hits = 0
    for old, new in pairs:
        if old in text:
            hits += text.count(old)
            text = text.replace(old, new)
    path.write_text(text)
    return hits


def main() -> None:
    # 1. the manifest
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P233 moved"):
        m["note"] = P233_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "e2e_always": 15,
            "e2e_gated": 71,
            "badge_total": BADGE,
            "generated_at": "2026-12-16",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"MANIFEST: backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    # 2. the living count surfaces (the SPECIFIC pairs first, then
    # the generic sweeps)
    for rel in COUNT_SURFACES:
        p = REPO / rel
        hits = _sweep(p, SPECIFIC_SWEEPS)
        hits += _sweep(p, PLAIN_SWEEPS)
        print(f"[p233-bump] {rel}: {hits} literal(s) re-aimed")

    # 3. the poster
    hits = _sweep(POSTER, POSTER_SWEEPS)
    print(f"[p233-bump] docs/ledgersg_poster.html: {hits} literal(s) re-aimed")

    # 4. the z-sandbox summary (the living rows + the P233 addendum)
    hits = _sweep(Z_SUMMARY, Z_SUMMARY_SWEEPS)
    text = Z_SUMMARY.read_text()
    if "P233 (upstream, 2026-12-16)" not in text:
        anchor = "- P232 (upstream, 2026-12-16"
        at = text.index(anchor)
        # insert the P233 row ABOVE the P232 row (newest first)
        text = text[:at] + Z_SUMMARY_ADDENDUM + text[at:]
        Z_SUMMARY.write_text(text)
    print(f"[p233-bump] docker/z_sandbox_last_refresh_summary.md: {hits} literal(s) + the P233 addendum")

    # 5. the env-settings P233 addendum (above the P232 brief)
    env = REPO / "docker" / "env_settings_explained.md"
    text = env.read_text()
    if "P233 upstream brief" not in text:
        anchor = "# Execution addendum — 2026-12-16 P232 upstream brief"
        at = text.index(anchor)
        text = text[:at] + ENV_ADDENDUM.lstrip("\n") + "\n" + text[at:]
        env.write_text(text)
    print("[p233-bump] docker/env_settings_explained.md: the P233 addendum")

    # 6. the sandbox SKILL's P233 notes (appended at the end)
    skill = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    text = skill.read_text()
    if "P233 session notes" not in text:
        text = text.rstrip("\n") + "\n" + SKILL_ADDENDUM
        skill.write_text(text)
    print("[p233-bump] the sandbox SKILL: the P233 notes")

    # 7. the README's Latest Milestone heading (the P233 entry
    # prepended — the section's reverse-chronological convention)
    readme = REPO / "README.md"
    text = readme.read_text()
    if "P233 Sprint: The Terminality-and-Truth Batch" not in text:
        anchor = "### Latest Milestone\n\n"
        at = text.index(anchor) + len(anchor)
        text = text[:at] + MILESTONE_ENTRY + text[at:]
        readme.write_text(text)
    print("[p233-bump] README.md: the P233 milestone entry")

    # 8. the z-sandbox SKILL's target figures (the expect rows)
    zskill = REPO / "docker" / "z-sandbox-tests-execution_SKILL.md"
    hits = _sweep(zskill, PLAIN_SWEEPS)
    print(f"[p233-bump] docker/z-sandbox-tests-execution_SKILL.md: {hits} literal(s) re-aimed")

    # 9. DEPLOYMENT §13's ladder — the v1.2.75 step (the p91 gate)
    deployment = REPO / "docs" / "DEPLOYMENT.md"
    text = deployment.read_text()
    if "apply v1.2.75 (P233" not in text:
        anchor = "#   v1.2.73  → apply v1.2.74 (P232"
        at = text.index(anchor)
        ladder_row = (
            "#   v1.2.74  → apply v1.2.75 (P233 — the terminality-and-truth\n"
            "#              rung [the session-471 fresh-eyes audit over the\n"
            "#              P232 changes, validated at source; the trigger's\n"
            "#              evidence-append clause hardens from the LIKE\n"
            "#              prefix test to the LITERAL prefix test, the\n"
            "#              census HOLDS at 42/141]): on BOTH databases\n"
            "#              run the idempotent rung (the §11e immutability\n"
            "#              trigger's AMENDED-row evidence clause — a\n"
            "#              wildcard character inside the historical notes\n"
            "#              can no longer admit a rewrite of the append-\n"
            "#              only evidence trail; the NULL-to-text\n"
            "#              introduction stays sanctioned as the zero-\n"
            "#              length prefix — the service stamp's own\n"
            "#              zero-notes shape). The standing tool:\n"
            "#              scripts/apply_p233_rung.py (the apply_p232\n"
            "#              precedent; the verify pass prints \"the literal-\n"
            "#              prefix clause present, the LIKE form retired\"\n"
            "#              on each database). The gates: tests/gst/\n"
            "#              test_expired_terminality_p233.py (4 rows) +\n"
            "#              tests/gst/test_f8_segment_repairs_p233.py\n"
            "#              (10 rows).\n"
        )
        text = text[:at] + ladder_row + text[at:]
        deployment.write_text(text)
    print("[p233-bump] docs/DEPLOYMENT.md: the §13 v1.2.75 ladder row")


if __name__ == "__main__":
    main()
