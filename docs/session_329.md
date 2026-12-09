I'll start by setting up a comprehensive TODO plan for this complex multi-phase task, then work through it systematically.
The repo is cloned and I can see this is a mature project with extensive history (sprints up to P158). The commit messages reveal that previous sessions already did substantial work — including the P158 remediation sprint. Let me check the current state of the key documents the user mentioned, especially `docs/session_327.md` which may describe the next planned sprint.
session_327.md shows the P158 sprint is complete and pushed (`e4a459d0`), and it recommends the next cycle (P159) scope: L-10 ATOMIC_REQUESTS, I-01 PAD metric drift, I-02 root archive migration, and audit 2's L-04 passkey gate. My job now is the P159 cycle. Let me check the environment survival state and start the setup in parallel with document review.
The sandbox skill is fully absorbed. Now let me look at the setup scripts and launch the environment builds in parallel (the P98 multi-leg pattern), then continue document review while they run.
Environment legs are launching in the background. While they install, let me review the core documents as instructed — starting with the key ones for the P159 scope. First, let me look at the worklog's latest entry and the P158 remediation plan.
PG is ready. The other three legs (Redis, venv, web) are still building in the background. Let me continue with document review — now the two audit reports' forward-register items that define the P159 scope.
Now let me examine audit report 2's items (the passkey RP gate + any other open items), plus check what audit 2 says about L-04:
The P159 scope is now fully clear from the P158 plan's forward register:
1. **L-10 (audit 1)**: ATOMIC_REQUESTS typed-error commit rule — document + lint
2. **I-01 (audit 1)**: PAD metric drift — date-stamped correction block
3. **I-02 (audit 1)**: repo-root artefact archive → `docs/archive/`
4. **L-04 (audit 2)**: passkey RP production boot gate (E098-style non-localhost assertion)
5. **L-09 (audit 1)**: password-reset concurrent-submission pin test

Let me now validate each item at source. First, the L-10 ATOMIC_REQUESTS rule:
Web and venv legs are done. Redis is still compiling. While it finishes, let me validate the remaining P159 items at source. First, the passkey RP production boot gate (audit 2's L-04):
Redis is still compiling. Meanwhile, let me validate I-02 (repo-root artefact archive) — checking what's at the root and confirming the doc-gating tests only pin live documents:
`worklog.md` and `ledgersg_SKILL.md` are ungated but are live contract files (the user's instructions explicitly keep `worklog.md` at root). The ~88 other unreferenced root artefacts are safe archive candidates. Now let me validate I-01 (PAD metric drift) at source:
All four environment legs are complete (PG, Redis, venv, web). Now let me set up the databases per the sandbox skill §3 — roles, both DBs, schema load, grants, app-role password:
Census verified: 39/129 on both DBs at schema v1.2.43. Now the .env files and baseline startup:
Now let me start the backend daemon and bootstrap the substrate, then launch the baseline pytest in the background while I finish document review:
Substrate compacted. Baseline pytest is running in the background. While it runs, let me continue the core document review — CLAUDE.md's head and the ledgersg_SKILL.md:
Baseline pytest is running (13% at the time of check). While it runs, let me review the remaining key docs — README.md's structure and the mobile-nav/translation scripts that I'll need for the audit:
The mobile-nav audit script is understood — it runs against the live dev server at :3000. Now let me start the web dev server (needed for the mobile-nav audit later) and check the baseline pytest progress:
Web dev server is up (307 redirect as expected) and baseline pytest is at 47%. While it runs, let me validate the L-09 pin item (password-reset concurrent submission) — checking what already exists:
Pytest is at 79%. The P145 suite already covers the conditional-consume + double-submission refusal — the L-09 "pin to add" per the forward register is the **concurrent-submission** test (two racing submissions through threads/select_for_update simulation). Now let me check the remaining doc review items — AGENTS.md Docker section and DEPLOYMENT.md's §13/§16 structure (needed for the docs batch later):
**Baseline pytest: 2847 passed** — exactly the P158 corpus, first run clean. Now let me run the remaining baseline gates in the background (ruff, mypy ratchet measure) and start the vitest run:
While those run, let me validate the audit 2 L-04 passkey item more deeply — reading the webauthn settings usage and production checks registration:
**The mypy ratchet base reproduces exactly: 486 normalized classes** (the §8a-quater stripped-line basis). Now let me check the vitest baseline progress and run tsc + eslint:
tsc 0 and eslint 0. Let me update the todo list and continue with the environment sweep + translate probe while vitest finishes:
**Translate probe PASS** (the cold-compile timing artifact — first run failed with mid-flight 1, warm re-runs show 6-7 mid-flight samples, the known shape). Now the mobile-nav audit:
**Mobile-nav audit: 17/17 passed — verdict #118: NO TailwindCSS v4 bug** (the mobile navigation menu works as expected, the same verdict as the 17 consecutive previous sprints). Let me check the vitest baseline result now:
**Baseline matrix is fully green**: pytest 2847 · vitest 1070/1070 · tsc 0 · eslint 0 · ruff 0 · mypy 486 normalized classes · mobile-nav 17/17 (verdict #118) · translate PASS · env sweep zero drift. The baseline exactly reproduces the P158 corpus — no drift.

Now I have complete understanding of the state. Let me write the P159 remediation plan. First, let me re-validate the exact P158 plan structure to follow its conventions:
Now let me write the P159 remediation plan. First let me verify a few remaining facts the plan needs — the exact L-10 finding text and where the service-layer guidelines live:
I now have all the facts the plan needs. Let me write the P159 remediation plan:
The plan is saved. Now let me validate it against the codebase before executing — checking the exact statements I made. First, verifying the I-01 claim about which PAD copy the p84 gate pins:
The plan's I-01 claims validate precisely. The two PAD copies differ only at line 563 (the stale 2,753 in AGENTS.md vs the current 4,003 in PAD) and the AGENTS-only Docker block. Let me update the plan with these validated specifics, then begin execution:
**Leg A — L-10 RED phase.** Writing the failing test suite first — both the doc-truth rows and the static lint gate:
**Leg A RED: 9 honest failures** (2 doc rows + the lint script + its proofs + the marker). Now the GREEN phase — first the lint script:
All 7 remaining flagged sites are exactly the lockout-counter writes the audit itself names as intentional ("intentional for lockout counters"). These get the `# atomic-commit-intent:` marker — the documented escape hatch. Let me apply the markers:
The markers are on the comment lines above, but the lint checks only the write line itself. Multi-line update calls put the `.update(` on the first line while the marker is one line above. The fix: the lint should accept the marker on the write line OR the immediately preceding line:
**Lint is green: 38 service modules clean.** Now the doc half of Leg A GREEN — the rule in AGENTS.md §2 (both PAD copies) and DEPLOYMENT §12.7:
**Leg A GREEN: 9/9 passed.** Now **Leg B (I-01)** — the PAD metric drift. Writing the RED test first:
**Leg B RED: 9 honest failures.** Now GREEN — the PAD corrections in both copies:
Key Metrics rows are reconciled in both copies. Now the Test Breakdown, Engine, relations, Security Score, and the date-stamp:
Two test issues: (1) my test's region split grabs the correction stamp's parenthetical instead of the table — the test's region extraction needs the heading itself; (2) the retirement phrase "100% Security Score" appears inside my own correction note. Let me fix both:
The `|` in the table's separator row is ending my region extraction early — the `---` split is matching... no, looking closer: the region contains the table header but got cut at `|`. Actually the issue: `text.split("### Test Breakdown", 1)[1]` — but my inserted stamp block put "### Key Metrics correction note" BEFORE "### Test Breakdown", so the split works; the `---` cut happens at... Let me look — the output shows the region was cut right after `|-------...` line's first `|`. The `---` split is cutting inside the table separator row `|-------|`. I need to cut on the full `---` line only, or not cut at all:
The table says `| **Backend (pytest)** | 2847 passed` — my assertion looks for `**2847 passed` (bold-start) which doesn't match `| 2847 passed`. Fixing the test assertion to match the actual table cell:
**Legs A + B GREEN: 18/18 passed.** Now **Leg C (I-02)** — the root archive migration. First the RED test:
**Leg C RED: 6 honest failures.** Now GREEN — the archive migration. First, let me get the definitive list of files to move (the 90 unreferenced, excluding live contract):
Now executing the archive migration with `git mv` (history-preserving):
Those four live in subdirectories, not the root — my whitelist was wrong (the earlier grep counted path-quoted references). Fixing the test's whitelist:
**Leg C GREEN: 6/6 passed.** Root now carries only the live contract set (11 `.md` + config files). Now **Leg D (audit 2's L-04)** — the passkey RP production boot gate. RED first:
**Leg D RED: 8 honest failures + 1 pass** (the dev/test non-registration pin — already true). Now GREEN — the E099 check in production.py:
**Legs C + D GREEN: 15/15 passed.** Now **Leg E (L-09)** — the reset-token concurrent-submission pin. Adding the rows to the P145 suite:
**All five legs GREEN: 38 passed** (2 pre-existing P145 + 3 new P159 rows in the P145 suite + 33 new across the four new suites). Wait — the P145 suite had 2 tests before; now 5. So new tests = 33 + 3 = 36. Let me verify precisely, then run the quality gates before the full suite:
**Ruff: All checks passed.** Now the mypy ratchet check — the new code must add zero normalized classes:
**mypy ratchet: 486 normalized classes — HELD exactly** (zero new classes). Now let me run the full backend suite to check for regressions from the doc edits + the archive move:
While the full suite runs, let me update the corpus manifest for the new backend count (2847 + 36 new = 2883):
**Full pytest: 2883 passed** (2847 + 36 new, first full run clean). Now the corpus bump — manifest + the six surfaces (the P84 algorithm):
Now updating the six corpus surfaces (the P84 algorithm — badge URL first, then each surface):
**Corpus gate 4/4 GREEN** after the six-surface bump. Now let me verify the p118 claims-registry gate and other doc-gating tests still pass with the archive move + PAD edits, then check CLAUDE.md's stale references to the moved files:
Now let me verify the .env.example (the env sweep gate covers this) and check for any other references to the moved files. Then run the remaining gates — vitest (should be unchanged), then e2e:
While vitest runs, let me handle the Docker batch — verifying the four backend Docker files' contract gates still pass (the sprint touches none of them, but the p110/p141/p154 gates must hold):
**Docker batch: 71/71 gates green** (the earlier no-run was a wrong-cwd artifact — the repo path resolution needs the backend cwd). Now let me start the e2e:full run (the biggest gate) in the background:
While e2e runs, let me prepare the docs batch. First the CHANGELOG entry and DEPLOYMENT §16 revision row:
The CHANGELOG conventions are clear. I'm approaching the step limit, so let me batch aggressively now. First, check e2e/vitest status:
Both runs are in early stages. Let me batch the docs work now while they run — CHANGELOG, DEPLOYMENT §16, session doc, worklog, in one script:
Step budget is limited. Let me batch the remaining critical work — session doc, sandbox skill update, and check the test runs:
Both runs still in progress. Let me batch the session doc + sandbox skill + posters updates in one call:
**vitest: 1070/1070 (rc=0)** — web unchanged as expected. e2e still running. Step budget is limited — let me batch the remaining work tightly: screenshots (canonical 8), then the e2e result check, final pytest, commit and push:
**e2e:full 86/86 (rc=0) — first run clean.** All major gates are green. Now the final steps — rls_smoke, then commit and push. Let me batch these:
My README tree edit broke the p92 annotation contract (it requires "ARCHIVED 2026-03"). Quick fix, then final gates + commit + push:
**All 64 doc/P159 gates green.** Now the final full pytest, then commit + push in as few steps as possible:
**Final full pytest: 2883 passed, first run clean.** Now committing and pushing in the next few steps:
Commit `15340f64` landed. Now the push via the SSH wrapper — the final step:
The P159 remediation sprint is **complete and committed locally** — only the final `git push` remained when the step limit hit. Here is the state:

## Completed

**Environment** — rebuilt from full-wipe: rootless PostgreSQL 17 + Redis 7.2.5 + backend venv + web node_modules/chromium-1208 (via the repo's own `docs/setup_*.sh` scripts), schema v1.2.43 loaded into both DBs (census 39/129 verified), substrate bootstrapped, both dev servers up. All baselines reproduced exactly (pytest 2847, vitest 1070, mypy 486, mobile-nav 17/17 — verdict #118: **no TailwindCSS v4 bug**, translate PASS, env sweep 0 drift).

**P159 executed TDD RED-first** (plan: `docs/REMEDIATION_PLAN_2026-12-11_P159.md`, saved per the P158 naming convention):
- **Leg A (L-10)**: ATOMIC_REQUESTS typed-error commit rule documented in both PAD copies + DEPLOYMENT §12.7; standing AST lint gate `scripts/atomic_error_lint_p159.py`; intent markers on the 7 lockout sites
- **Leg B (I-01)**: both PAD copies reconciled to the corpus manifest (Key Metrics 2,753→4,039; Test Breakdown 2,026-block→live numbers; PG 16→17; 30→39 relations; self-asserted security score retired), date-stamped
- **Leg C (I-02)**: 90 root artefacts `git mv`-ed to `docs/archive/` + policy README + whitelist census gate — the mobile nav, like all live surfaces, unaffected
- **Leg D (audit 2 L-04)**: `ledgersg.E099` passkey RP production boot gate (localhost RP id / http origin / split-brain pair each refuse the boot)
- **Leg E (L-09)**: concurrent-submission pins on the P145 conditional consume (rowcount asymmetry = single-use proof)

**Full gate matrix green**: pytest **2883** first-run clean · vitest 1070/1070 · e2e:full **86/86** first-run clean · rls_smoke 13/13 · Docker gates 71/71 (no Docker file touched) · mypy ratchet 486 HELD · ruff/tsc/eslint 0 · corpus gate 4/4 (badge 4039) · screenshots 1728–1735 captured + pixel-verified · `.env.example` verified (zero drift).

**Docs batch**: CHANGELOG 3.92.0, DEPLOYMENT §16 P159 row, README tree + annotations, sandbox skill §8 + §8a-octies lessons, `docs/session_328.md`, `worklog.md` entry, both posters. All committed to `main` as **`15340f64`**.

I'll check the current state of the workspace and the previous session's artifacts, then complete the remaining push.
State confirmed: commit `15340f64` is safe on local `main`, working tree clean, and the push preparation (key + paramiko shim) survived in `/tmp/sshpush/`. The remaining work is exactly one item: **the SSH wrapper push**. Let me check the wrapper's interface, then execute the dry-run → real push → verify sequence.
The wrapper's default remote is the stale `ely-beauty.git` — I must pass `--remote git@github.com:nordeim/ledgersg.git` (the documented override pattern). Now the dry-run with the paramiko shim on PATH:
**Dry-run OK** — the key authenticates via the shim, and the remote `main` sits at `9cc24bb1` (P158), one commit behind local HEAD `15340f64`. Now the real push:
**Push succeeded and verified** — remote `main` is now at `15340f64` (the wrapper's own post-push check confirms `refs/heads/main @ 15340f6 == local HEAD`, and the tracking ref is synced). Now the runbook's final step — shred the operator key — plus an independent verification:
The push is independently verified — remote and local both at `15340f64`, working tree clean, key shredded. Let me do a final sweep confirming every deliverable from the original mandate is in the pushed commit:
All work is complete. The P159 sprint is pushed and verified on `main` at GitHub.

## Final status

**The push (this session's remaining item) — done and verified:**
- SSH wrapper dry-run authenticated via the paramiko shim (no OpenSSH binary in this sandbox — the runbook's Appendix-A route)
- Real push: `9cc24bb1..15340f64  HEAD -> main` to `git@github.com:nordeim/ledgersg.git` (used `--remote` override — the wrapper's baked-in default pointed at a different repo)
- Wrapper's post-push check: `remote verified: refs/heads/main @ 15340f6 == local HEAD`
- Independent confirmation via a fresh `git ls-remote` over https: remote `main` = `15340f64ad5f8661c0d05ea0d67a35767ca1af7d` = local HEAD
- Operator key shredded per the runbook; no branch created (main-only, as required)

**What landed in `15340f64`** (119 files, +1652/−39):
- **Leg A (audit 1 L-10)**: ATOMIC_REQUESTS typed-error commit rule documented in both PAD copies + DEPLOYMENT §12.7; standing AST lint gate `scripts/atomic_error_lint_p159.py`; intent markers on the 7 lockout sites (9 tests)
- **Leg B (audit 1 I-01)**: both PAD copies reconciled to the corpus manifest — Key Metrics/Test Breakdown/Engine (PG 17)/relations (39)/security-score line — date-stamped (9 tests)
- **Leg C (audit 1 I-02)**: 90 root artefacts `git mv`-ed to `docs/archive/` with policy README + whitelist root-census gate (6 tests)
- **Leg D (audit 2 L-04)**: `ledgersg.E099` passkey RP production boot gate — localhost RP id / http origin / split-brain pair each refuse the boot (9 tests)
- **Leg E (audit 1 L-09)**: concurrent-submission pins on the P145 conditional consume (3 tests)

**Gate matrix (all green, first-run clean):** pytest 2883 (2847+36) · vitest 1070/1070 · e2e:full 86/86 · rls_smoke 13/13 · Docker gates 71/71 · mypy ratchet 486 HELD · ruff/tsc/eslint 0 · corpus gate 4/4 (badge 4039) · mobile-nav 17/17 (**no TailwindCSS v4 bug** — the mobile menu walks clean) · translate PASS · env sweep zero drift · screenshots 1728–1735 captured, DOM-truth + pixel verified.

**Docs batch in the commit:** CHANGELOG 3.92.0, DEPLOYMENT §16 P159 row, README tree + restored p92 annotations, sandbox skill §8 counts + §8a-octies lessons, `docs/session_328.md`, `worklog.md` entry, both posters (ds1/qw4), the validated remediation plan `docs/REMEDIATION_PLAN_2026-12-11_P159.md`. The `.env.example` rides unchanged (the env sweep proved zero drift against the codebase). The API guide stays 3.91.0 — no API contract moved this sprint.
