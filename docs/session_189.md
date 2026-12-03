I'll continue the workflow from where we left off. Let me first check the current state of the local workspace.
The workspace survived intact — repo at `a3eaf056`, PG 17 up, backend `:8000` healthy (200), web `:3000` up (307). Now let me set up the plan for this new session and pull the remote (expecting the user's `session_187.md` commit on top of my P83 push).
Pulled — the user's `6d788d9e` added `docs/session_187.md` (the P83 transcript). Now reviewing the new corpus:
`session_187.md` is the user's log-commit pattern (my P83 transcript, verbatim). Current state: **P83 pushed at `a3eaf056`** + the user's `6d788d9e`. Per the P83 deferred register, this sprint is **P84 — the corpus-truth standing gate** (F-06/14/16). Let me verify services and reproduce the P83 baseline matrix first:
The test DB shows 38 tables (expected 30 domain) — the P81 beat-seeding test creates 3 `django_celery_beat_*` tables, and there may be framework tables too. Let me check exactly:
The counts shifted (38 domain-schema objects in test DB now vs 30 at fresh load; 44 in dev). The standing doctrine says verify what these are — `information_schema.tables` includes views. Let me check precisely:
The DB state is understood: fresh load was exactly 30 tables · 99 policies (matching docs); the extra tables are the P81 test's own unqualified DDL (`django_celery_beat_*` landing via search_path into `core`) plus framework tables from `migrate` — documented test-runtime accumulation, and the policies count (99) still matches the schema. Environment intact.

Now reproducing the P83 baseline matrix (background) while I audit the corpus-truth surface for the P84 plan:
**A real finding, not baseline drift** — vitest/tsc/eslint reproduced (795/795, 0, 0), but pytest shows `1 failed, 1323 passed`: `test_sweep_iterates_every_org` (my own P83 test) failed in the FULL suite run while passing standalone. This is an isolation defect in my own P83 test — the classic full-suite interaction the repo's history documents. Let me diagnose:
It fails standalone NOW (it passed at P83 time) — a DB-state-dependent failure. Let me see the actual assertion error:
**Root cause found.** It's 00:08 Singapore time / 16:08 UTC — the date-line window. My P83 test used `date.today()` (the *server-local* calendar date, which follows the sandbox's Singapore-tuned clock and reads 2026-12-**04**) while the task filters `due_date__lt=timezone.now().date()` (UTC date, 2026-12-**03**). `inv2`'s due date was set to `today - 1 day` = 2026-12-**03** — which is NOT `<` 2026-12-03, so it wasn't marked. The test only ever passed at P83 time because that run happened before midnight Singapore (before the split window opened).

This is a **date-line flakiness defect in my own P83 test** — and the audit's own doctrine says a test whose truth depends on wall-clock alignment with the date-line is not a valid gate. The fix: pin the due dates to `timezone.now().date()` (the same clock the task filters with), making the test date-line-independent.
Now replace every `date.today()` usage in the four tests with `_today()`:
**4/4 GREEN — the date-line defect is fixed** and lint clean. This is the P84 sprint's first deliverable (a real bug found by the fresh-session baseline re-run, exactly the class of defect the "reproduce every baseline number BEFORE any change" doctrine exists to catch).

Now the P84 primary target — the corpus-truth gate (F-06/14/16). The audit's fix: *"a standing corpus-truth gate pinning every test-count line/badge to the measured suite (single generated status block injected into all 8 docs)"*. Let me survey the remaining stale surfaces precisely to size the plan:
**Progress update — a real finding this sprint:** the fresh-session baseline re-run caught my own P83 test failing (`test_sweep_iterates_every_org`). Root cause: a **date-line window defect** — the test used `date.today()` (server-local, UTC+8) while the sweep task filters by `timezone.now().date()` (UTC). Between 16:00 UTC and midnight UTC the two disagree, so `inv2`'s "past-due" date wasn't past-due under the task's clock. It passed at P83 authoring time only because that run happened inside the agreement window. **Fixed** by deriving every fixture date from the task's own clock (`_today()` = UTC date); 4/4 GREEN, lint clean.

Now writing the P84 plan — primary target: the corpus-truth standing gate (F-06/14/16 from the deferred register), plus the date-line fix as the sprint's executed bug:
Plan saved and validated against the live tree. Now T1 — the generator + manifest, then the RED gate:
Generator works. Now the RED standing gate:
**T1 RED confirmed** — the gate fails exactly on the stale surfaces (2 failed: the corpus walk + the stale-marker guard; the manifest-consistency and generator tests pass). Now T2 — the GREEN side: correcting the six status surfaces to the live numbers:
The expected-output comments now say **1328** (the post-P84 count) but the manifest still says 1324 — I wrote the comments for the suite AFTER the gate's own 4 tests join. The manifest is the edit site; after this sprint the suite = 1324 + 4 gate tests = 1328. Bump the manifest to 1328 (badge 2176):
**T2 GREEN — the corpus-truth gate passes 4/4.** The full suite should now be 1328 (1324 + 4 gate tests). Running the full backend suite to confirm:
While the suite runs, the docs batch. First the four version headers (CLAUDE 2.82.0, SKILL 2.66.0, PAD 3.71.0, AGENTS P84 status block):
Now AGENTS.md P84 status block (newest-first on top):
**Full suite: 1328 passed, 0 failed** — the date-line fix re-proven inside the exact full-suite context where the defect first surfaced, and the gate's 4 tests landed as planned. Now the remaining docs: API guide P84 addendum, DEPLOYMENT §16 revision, posters, and the sandbox-setup skill (the user's explicit ask). First the API guide:
Now the posters (ds1 + qw4) — updating the test counts and sprint references to P84/1328/2176:
Now the user's explicit new ask this session: update `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` to match my experience and environment. Let me review its current constants vs what actually happened this session (the survived-host path, the P83 date-line lesson, the P84 corpus gate):
Now updating the sandbox skill to match this session's experience — the survived-host shape (a fourth observed recycle class), the date-line lesson, and the new corpus gate:
`.env.example` sweep holds (P84 entry appended, zero drift). Now the remaining gate matrix: e2e:full, vitest/tsc/eslint, mypy — launching e2e in the background while running the quick gates:
Gate still 4/4 after the lint fix. Now mobile-nav + translate + vitest/tsc/eslint while e2e runs:
**mobile-nav 17/17 + translate PROBE PASS on the first run** — TWENTY-FIRST consecutive sprint, NO TailwindCSS v4 bug. While vitest and e2e run, let me capture the screenshots (session-188 set, 624-631). First run the compactor to restore the canonical state (the e2e run minted fodder):
**e2e:full 53/53 GREEN post-change (5.2m).** Now compact the substrate and capture the session-188 screenshots:
All 8 captures with DOM truths verified. Pixel-verification script:
All 8 screenshots pixel-verified. Now checking the vitest/tsc/eslint background result and the remaining probes:
**1328 passed ×2 confirmed.** Now the three remaining docs: worklog entry, session_188.md, and the P84 report:
Clean 29-file change set. Committing to main:
Committed as `faea6913`. Now the push via the SSH wrapper — deploying the shim, writing the key, dry-run, then the real push:
Dry-run authenticated and negotiated successfully. Now the real push:
**PUSHED and remote-verified**: `refs/heads/main @ faea691 == local HEAD`. Final step — shred the operator key and confirm the clean state:
All done. The P84 sprint is complete, pushed, and verified.

## Summary

**Workspace refresh:** pulled the user's `session_187.md` commit (`6d788d9e` — my P83 transcript, their log-commit pattern). Environment survived intact: PG 17 with data, Redis, venv, node_modules, chromium-1208, both dev servers up — no rebuild needed; the sandbox-setup runbook's full-survival path applied.

**The sprint's real find (before any change — the doctrine's own detector):** the fresh-session baseline re-run caught my own P83 test failing (`pytest 1 failed, 1323 passed`). Root cause: a **date-line window defect** — the test fixtures used `date.today()` (server-local, UTC+8) while the sweep task filters by `timezone.now().date()` (UTC). Between 16:00 UTC and midnight UTC the two disagree; the test had passed at P83 time only because that run happened inside the agreement window. **Fixed** by deriving every fixture date from the task's own UTC clock — the suite is now date-line-independent at any hour.

**Mobile navigation / TailwindCSS v4 (your standing ask):** `mobile-nav-audit.js` **17/17 PASS** (incl. the v4 space-y trap check) and the translate probe **PASS on the first run** — the shell's P23 fix (`transition-[transform,translate,visibility]`) holds. Verdict: **TWENTY-FIRST consecutive sprint, NO TailwindCSS v4 bug.**

**P84 remediation (audit report 2's F-06, TDD RED-first):**
- **The standing corpus-truth gate** — `tests/security/test_no_status_corpus_drift_p84.py` (4 tests, RED on the stale surfaces → GREEN) + `scripts/status_manifest.json` (single source: 1328 · 795 · 53 = 15+38 · badge 2176) + `scripts/status_block.py` (generator). A future suite-count change without a manifest bump now fails the suite — the "headers current, bodies stale" drift class is structurally impossible.
- **Six status surfaces corrected** (README intro/backend/frontend rows/expected-comment/badge, CLAUDE frontend row, PAD Test Coverage row, DEPLOYMENT §7) — historical changelog lines stay verbatim by doctrine.
- Vitest + Playwright configs verified again through the full suites (795 unit + 53 e2e green).

**Post-change gate (all executed):** pytest **1328 ×2** · vitest 795/795 · tsc/eslint/ruff 0 · mypy 631/823 · e2e:full 53/53 · **10/10 probes PASS** · mobile-nav 17/17 + translate · npm audit 0 · pip-audit 0 · `.env.example` sweep zero-drift.

**Delivered (committed `faea6913`, pushed to main, remote-verified, operator key shredded):** [P84 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-03_P84.md) + [report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-03_P84_REPORT.md) + [session_188.md](/home/z/my-project/ledgersg/docs/session_188.md) + [worklog.md](/home/z/my-project/ledgersg/worklog.md); 8 screenshots `624-631` (DOM-truth asserted, pixel-verified); `.env.example` in the commit; updated CLAUDE 2.82.0, SKILL 2.66.0, PAD 3.71.0, AGENTS P84 status, API guide 3.18.0 (+P84 addendum), DEPLOYMENT §16, both posters, and the **sandbox-setup runbook skill updated with this session's experience** (the four observed recycle shapes incl. the survived-host class, the §9b corpus-gate + date-line doctrine, new troubleshooting rows).

**Deferred (per the audit's sequencing):** P85 membership-cache invalidation + claim-precision remainder · P86 BCRS UI + repo hygiene.
