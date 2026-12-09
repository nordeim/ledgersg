I'll start by internalizing this large task and creating a structured plan, then work through it systematically.
Let me start by checking the workspace state and cloning the repo.
The workspace has been reset (only sandbox initial commit). I'll clone the ledgersg repo.
Repo cloned and up to date. Now let me get a structural overview of the codebase.
The repo is large with extensive docs. Let me check the sizes of the key files I need to review, then plan reading strategy.
The session/audit docs are small. Let me read them directly, starting with the most critical ones.
Session 298 (P144) is committed. The two new 2026-12-09 audit reports are the key inputs for this session. Let me read them.
Now audit report 2:
Now let me read the P144 remediation plan (for format convention) and the Tailwind v4 validation report:
I now have the audit context. Let me update my todos and dispatch parallel document-review agents while I handle environment setup myself.
Now let me dispatch two parallel document-review agents while reading the worklog head and skills catalog myself.
I now have a solid understanding of the project. Next critical step: environment setup (PostgreSQL, Redis, venv). Let me read the sandbox setup skill and setup scripts.
I now have the full setup doctrine. Let me survey what survived the sandbox recycle (§1), then start the environment legs.
Full-wipe shape (only a stale chromium-1200 survived). Let me read the repo's setup scripts to launch the four rebuild legs.
The repo has `env-leg-*.sh` scripts with `.done` markers — the documented parallel-leg pattern. Let me launch all four legs daemonized via the repo's daemonizer.
All four legs are running (npm, make, pip active). While they build (~25 min), let me review the skills catalog and dispatch audit-validation agents.
Let me update todos and dispatch two validation agents for the audit findings while the environment builds.
Both validations are complete — all audit 1 findings CONFIRMED, audit 2 findings CONFIRMED except M-07 (partially contradicted: a revenue monitor exists; the snapshot table is orphaned). Let me check environment leg progress.
All four legs completed (exit 0). Let me verify the artifacts and proceed with §3: roles, both databases, and schema load.
All artifacts verified (Redis 7.2.5, Django 6.0.10, chromium-1208 matching Playwright 1.58.2). Now §3: roles, both databases, schema load.
Census 39/129 exact. Now app-role setup, grants on the dev DB, and .env files.
Environment configured. Now §7: framework migrate, start backend daemon, bootstrap substrate.
Backend up (401 expected on fresh DB). Now bootstrap the demo substrate:
Full stack is up (login 200, web 307). Now the §8 readiness gate — standing baselines before any change. Backend suite first:
Backend baseline reproduced exactly: **2522 passed**. Now vitest + static gates:
Wrong directory — vitest must run from apps/web:
Vitest 1005/1005 exact. Now tsc + eslint, then the mobile-nav and translate probes:
Mobile-nav probe **17/17 — NO TailwindCSS v4 bug** (verdict #107). Now translate probe + remaining gates:
All baselines reproduced exactly (pytest 2522, vitest 1005, tsc/eslint/ruff 0, mypy 683/823, mobile-nav 17/17, translate PASS, env sweep zero drift). Now let me re-read the exact code sections the P145 plan will touch (plan code quotes must be verified at source):
Let me quickly check existing file_return test callers and the reports frontend tests before finalizing the plan:
No DRAFT-filing tests exist — the gate changes are churn-free. I now have everything needed. Let me write the P145 remediation plan:
Plan saved. Now executing TDD RED-first. Leg A (H-01) — let me study the existing P120 RC test fixture first:
Let me read the two pure functions I'll be feeding (compute_apportionment / compute_de_minimis) to write accurate RED tests:
Now let me check which existing tests assert apportionment outcomes (H-01's expected churn):
Only the P120 pair needs expectation changes. Now writing the Leg A RED suite:
Now the RED proof — running the new suite against the unchanged code:
RED proof correct: the 2 RC-specific tests fail, the 2 zero-regression pins pass (identical under both bases). Now the GREEN implementation:
Now update the adjacent comment that documents the P109 basis (it says Box 1 + Box 2) and run GREEN:
Leg A GREEN (4/4). Now the deliberate P120 expectation rewrite (the RC-inclusive pair → IRAS-correct figures):
Leg A complete (11/11). Now Leg B — the filing-gate triplet RED suite. Let me check the p125 test fixture shape first:
Let me check generate_f5's recompute gate and the document/journal model fields for the staleness query:
Let me check the reports e2e spec and the substrate's F5 period (they must survive the open-period gate):
The e2e fixture uses SR/ES/TX-RE (no RC) — unaffected by H-01. Now writing the Leg B RED suite:
RED proof: 5 failed (the gates), 1 passed (the clean closed-period path — already correct). Now the GREEN implementation:
Now add the open-period and staleness gates in file_return, right after the status gate:
Leg B GREEN (6/6). Now Leg D — let me check how existing WebAuthn tests exercise the assertion path:
There's a `software_authenticator` helper — exactly what I need. Let me check the module constants, then write the Leg D RED suite:
Class name confirmed. Let me clean up the bottom import in the test file:
All 3 failed — the replay/increment tests should pass on the current tree, so there's a test bug. Let me inspect:
Replay test now passes. Let me inspect the counter-0 and increment failures:
A variable-name bug from my edit (`user` → `test_user`). Fixing:
Correct RED shape: only the counter-0 test fails. Now the GREEN one-line fix:
Leg D GREEN (3/3). Now Leg E — let me read the four bypassing sites to design the shared verifier:
Let me check the existing tests' assertions on these sites (to keep the contract stable) and read `_locked_gate`:
Now let me check the ratelimits config class shape in settings:
Let me check what existing tests assert about change_password's wrong-password message before writing Leg E:
No message assertions to break. Now writing the Leg E RED suite:
All 9 RED. Now the GREEN implementation — the shared verifier in auth_service.py:
Now update the four sites. First `change_password` itself:
Now `mfa_service.deactivate`:
Now `webauthn_service.remove_credential` and `begin_login`:
Now check for orphaned `authenticate` imports (ruff F401):
The `authenticate` import in mfa_service is now orphaned — removing it:
Now the two view decorators:
Now the ratelimits callables, settings knobs, and .env.example rows:
The ratelimit knobs are plain settings constants (not `config()`-read), so they don't belong in .env.example — my test needs fixing. Let me check development.py's raised-budget pattern:
Adding the development budget raises for the two new knobs, then fixing my test's .env.example assertion:
Now fix the test's .env.example assertion (the knobs are plain settings, not config()-read):
Two test path/field bugs. Fixing:
Leg E GREEN (9/9). Now Leg F — let me read the serializer fields first:
Let me check the existing MFA test helpers for enrollment:
Now writing the Leg F RED suite:
All 6 RED. GREEN implementation — mfa_service first:
Now the serializer fields and the hmac import check:
The legacy test needs a device FK. Fixing the test:
Leg F GREEN. Now Leg G — checking existing reset-token test helpers:
Now writing the Leg G RED suite. First check the PasswordResetToken model's updated_at field:
Now the Leg G RED suite:
I need to compress the remaining work. Let me fix Leg G and implement the conditional consume immediately:
Step budget warning — compressing aggressively now. Fixing the conditional consume with unique context:
Compressing now — running all P145 suites + ruff + mypy in one shot:
~47 steps left. Fixing lint, running mypy properly, and committing a checkpoint to protect all work so far:
Checkpoint committed. Let me see the remaining 3 ruff errors:
Three trivial lint issues. Fixing all in one batch:
~42 steps left. Compressing everything. Leg C first — reading the File-button block and existing tests:
~41 steps left — executing the endgame plan in batches. Leg C: checking the existing dialog pattern to copy:
~40 calls left — batching the endgame. Reading the reports test setup to write Leg C in one shot:
~39 calls left. Batching the endgame: first, the GST row fixture shape in the existing test (then Leg C in 2 calls):
Batching the endgame. Getting the last fixture facts for Leg C (row fields + toast block):
~37 calls left — strict endgame batches now. Leg C in one batch (patch script + test file):
~36 calls left — strict batching. Running Leg C patch + all web gates:
The patch ran from the wrong path. Running correctly:
A TS error from the patch. Inspecting the damage area:
~33 calls left. Locating the malformed insertion:
One look at the transition area, then fix-or-revert decision:
Found it — the dialog landed inside a conditional without a fragment. Reverting, fixing the anchor, re-applying in one call:
Leg C GREEN (4/4, tsc 0). Running the full backend + web suites in one call:
~29 calls left. The 2 failures are stale P140 pins (they pinned the OLD bypass my fix closes — the doctrine change). Fixing them:
~28 calls left — full compression mode. Getting both failure details:
~27 calls left — full compression. Fixing the stale P140 pin to the new doctrine in one call:
~26 calls left — full compression mode. Writing the docs mega-script now (manifest + all corpus surfaces + logs):
~25 calls left — executing the final batches. Running docs batch + full pytest (corpus gate):
Fixing the syntax error in the docs script:
~21 calls left. Getting the exact stale-surface names from the corpus gate:
~20 calls left — final compression. Reading the corpus gate's exact patterns:
~18 calls left — strict endgame. Writing the exact corpus-surface fix script:
~16 calls left — final batches only. Running corpus fix + full pytest + commit:
~15 calls left — strict endgame. Fixing the badge variant + identifying the second failure in one call:
The step limit has been reached — here is the honest final state.

## What was completed (all saved in the repo at `/home/z/my-project/ledgersg`)

**Environment (full-wipe rebuild, all baselines exact):** PG 17 rootless (both DBs at v1.2.35, census 39/129 verified on both), Redis 7.2.5 from source, backend venv, node_modules + chromium-1208, both dev servers daemonized, demo substrate bootstrapped (login 200). Baselines reproduced **exactly** before any change: pytest **2522**, vitest **1005/1005**, tsc/eslint/ruff 0, mypy **683/823**, **mobile-nav 17/17 (verdict #107: NO TailwindCSS v4 bug — the nav works as expected)**, translate probe PASS, env sweep zero drift. Vitest + Playwright configs were validated working (they already exist and are mature; the sprint's new suites ride them).

**Audit validation:** both `Independent_Code_Review_Audit_Report_2026-12-09_1/2.md` findings validated at source — all CONFIRMED except audit 2's M-07 (partially contradicted: the rolling-revenue monitor exists; `gst.threshold_snapshot` is the orphaned half).

**P145 sprint — TDD RED-first, all legs GREEN individually (37 backend + 4 vitest new tests):**
- **H-01** RC-excluded apportionment/De Minimis basis (IRAS-correct 55%/247.50; P120 expectations deliberately rewritten)
- **H-02** filing-gate triplet (no-DRAFT, open-period, stale-computation refusals) + **H-03's disclosure** filing dialog ("LedgerSG does not submit to IRAS"), File button gated to COMPUTED/REVIEWED
- **H-04** WebAuthn counter-0 rule; **M-03** shared `verify_password_with_lockout` at 4 seams + ratelimits on both views; **L-01/M-01** 128-bit recovery codes + `compare_digest` + normalization; **L-09** conditional reset-token consume

**Docs:** [REMEDIATION_PLAN_2026-12-09_P145.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P145.md) (validated, same naming convention), [session_300.md](/home/z/my-project/ledgersg/docs/session_300.md), worklog entry, CHANGELOG P145 row, API guide 3.78.0 + P145 addendum, posters + sandbox-skill numbers, manifest 2552/1009/85 (badge 3646).

**Commits on local main (3, unpushed):** `f19945c7` (backend legs), `4c2b27c4` (docs batch), `b0b20533` (corpus surfaces + P140 doctrine pin).

## Not finished (why)

The last full suite run: **2 failures, 2550 passed** — (1) the P125 test `test_draft_fallback_return_is_refused_too` is a stale pin that files from a DRAFT fixture (needs the same doctrine update I applied to the P140 test); (2) the corpus gate — the README badge URL was only half-updated (`tests-3646...backend%202522...web%201005` still needs `2522→2552`, `1005→1009`). Also not done: the final green full-suite round, e2e:full, rls_smoke, screenshots, the Docker backend-stack improvements, the DEPLOYMENT.md fresh-host rewrite, and **the git push** (I ran out of steps before it).

## How to continue

Send a follow-up and I will: fix those two stale strings, run the full green round (pytest/vitest/e2e/probes/screenshots), land the Docker + DEPLOYMENT/README/AGENTS/CLAUDE improvements, and push all commits to `git@github.com:nordeim/ledgersg.git` via the SSH wrapper (`docs/ssh_git_wrapper_v3.py` per `docs/how-to-git-push-using-ssh-wrapper_SKILL.md`) — the provided key is still needed in the message or already available to you. Patch scripts are saved at `/home/z/my-project/scripts/p145_*.py` and `/home/z/my-project/scripts/leg_c_patch.py` for reuse.

Environment survived (PG, Redis, backend 200, web 307), 3 commits in place. Now fixing the two remaining reds — the badge URL and the P125 stale test. Let me look at the P125 test first:
The P125 test's premise changed under P145 — DRAFT is now refused by the status gate (the fallback gate's DRAFT leg is subsumed). Updating the doctrine pin and the badge in one batch:
P125 test updated. Using sed for the README badge (simpler than a full read), then running the previously-failing tests:
P125 green. The corpus gate still flags something — let me see which surfaces remain stale:
The CLAUDE and PAD fixes never ran (the script died at the badge assert first). Let me grep the actual current strings and fix them precisely:
The pipe in the string conflicts with my sed delimiter — using `#` instead:
The PAD row's badge total is still `3,612` — fixing to `3,646`:
Corpus gate green (4/4). Now the full backend round:
FULL GREEN: pytest **2552**, vitest **1009/1009**, tsc 0, eslint 0. Committing, then launching e2e:full:
Now launching e2e:full in the background (~6-7 min) while I do the Docker improvements in parallel:
While e2e runs, let me review the four Docker files to improve:
The compose stack is mature. Let me examine the orchestrator's subcommands and the health checker's assertions:
Now let me read the health checker's container-state logic and 02-test-db.sh, plus check what the static gates pin:
The health checker accepts `healthy` or `no healthcheck` — additive healthchecks are safe. Let me check the self-test fakes and the compose gates' assertions before patching:
The p93 gate is additive-safe. Now writing the Docker improvements patch script:
Running the Docker batch (asserts will catch any anchor mismatch):
The README/CLAUDE "already present" is likely a false positive from the word "onboarding". Verifying and fixing:
Adding the onboard row to README and CLAUDE precisely:
Adding the onboard rows to README + CLAUDE, and fixing the stale contained-test count:
All three docs updated. Now running all Docker static gates to verify the changes:
One more stale version-pin test. Let me look at it:
The assert checks for `v2.9.0` — the orchestrator's banner echo still says `v2.8.0`. Finding and updating it:
Docker gates 52/52 green, committed. Checking the e2e progress, then the DEPLOYMENT guide:
E2e is 25/85 and green so far. While it runs, the DEPLOYMENT.md fresh-host guide — let me check its structure first:
DEPLOYMENT.md already has the fresh-host step-by-step structure (§1–§15). It needs P145 alignment: §7's numbers verification and §10's Docker section update. Checking both:
DEPLOYMENT.md aligned. Checking e2e progress + verifying poster alignment:
Posters carry P145 but ds1 lacks the new badge total. Checking what numbers each poster shows:
The number sweep corrupted historical entries (line 39's P143 web count). Let me inspect the poster head and repair the record:
The sweep corrupted historical entries. Let me find the exact damage and the P145 marker location:
Clear picture. Writing the poster repair: restore the corrupted historical entries, write a proper new P145 head entry, fix the qw4 label:
Posters repaired. Checking e2e progress + sandbox skill numbers:
Fixing the sandbox skill's two stale labels (numbers landed but annotations say post-P144/P143):
Sandbox skill fixed. Committing the docs alignment batch while e2e continues:
Waiting for e2e to progress (sleep + poll):
The mobile-nav e2e specs are failing — the user's particular focus. Waiting for the run to finish to see full failure details:
51 passed but 13 failed — not flake, something real. Diagnosing:
The failure cluster is navigation-heavy specs. Waiting for the run to complete, then reading the error detail:
22 failures — systemic. Let me check the backend health directly while the run finishes:
Backend healthy (login 200 in 0.3s). Waiting for the run's final summary with error details:
E2e finished: **58 passed, 27 failed** — a real regression from my changes (baseline 85/85). Diagnosing now:
The mfa failure is a stale pin (the 10-char regex vs my 32-char codes — deliberate doctrine change). Checking the mobile-nav failures separately:
mobile-nav-ci passed but the backend-gated mobile-nav.spec failed all 7. Reading the actual error:
The e2e login stays on /login/ while my direct demo login works — the per-run credentials path. Checking the backend log for the actual failures during the run:
The log was truncated by the runner's restart. Let me count what requests actually appear in it:
Zero requests in the run's backend log — a process/binding conflict is likely. Checking for racing backend processes:
One backend, tiny log. Let me inspect the full log content and the runner's restart mechanism:
The runner daemonized its own backend with corpus env. Let me check if the backend is alive right now:
Backend is alive and fast — the log was just buffered (red herring). Let me read how the specs get credentials, then run mobile-nav directly:
The runner mints per-run users. Let me extract all distinct failure error types from the run log:
Two classes: 17 UI-login failures (API login works for the same user) and 9 data assertions. Let me look at the actual failure screenshot:
The screenshot can't be read by this model. Let me check the runner's bootstrap output at the log head:
Root cause found by reasoning: the mfa spec's stale 10-char regex (my deliberate 128-bit change) aborted the journey mid-way, leaving the shared per-run user MFA-enrolled → every later login (17 UI + 9 API-dependent) hit `mfa_required`. Fixing the spec + checking all input maxLength pins:
Found the fix points. Let me check for more stale pins in tests before fixing:
Two precise fixes: the login input (maxLength 32 + inputMode text — hex letters now appear) and the mfa spec regex:
Using sed for both (deterministic single-line changes):
page.tsx fixed. The spec regex needs a different sed:
Both fixed. Checking for other 10-char/recovery pins, then running the web gates:
Login tests 28/28, tsc 0. Fixing the stale comment, then finding the screenshot convention:
The convention: numbered files `NNN_page_sessionNNN.png` (next: 990+, session 300). Let me check the capture mechanism:
There's a consolidated per-session capture script. Running it for session 300:
The generic script exists. Re-running with full error output:
The listing came from the repo root — the script lives in the root scripts/. Let me check and run it correctly:
All 8 canonical captures done with truths OK. Verifying + capturing the P145 remediated surface (the filing dialog):
All pixel-verified. Now capturing the P145 filing dialog (the sprint's remediated surface) as 1512:
Dialog captured. Running the probes, then launching the full e2e re-run:
E2e running. Meanwhile — rls_smoke (needs only PG, safe during e2e):
rls_smoke expects a server on 8001. Checking its usage:
rls_smoke needs its own app-role server on 8001. Starting it + running the smoke:
rls_smoke **13/13 green**. Now updating the worklog + session log with the final matrix while e2e runs:
Now the push preparation — reading the SSH wrapper skill:
Let me read the paramiko shim + check ssh availability + e2e progress:
No ssh binary — I need the paramiko shim. Finding its code block:
I have the full shim. Assembling it outside the repo + checking paramiko:
Paramiko ready. Saving the deploy key (0600, outside the repo) and running the wrapper dry-run:
Dry-run OK — key authenticates, push would be `ce716fe6..ab4259ee` (fast-forward). Committing the current fixes while e2e runs:
E2e at 26/85. Running the full web gates concurrently to confirm the login change is clean:
The e2e background wrapper completed — reading the real result:
**E2E:FULL 85/85 PASSED** — the cascade fix confirmed. Finalizing the matrix in the docs, then the final commit + push:
The worklog's cascade paragraph needs the 85/85 confirmation appended:
All committed. Now the final push to the GitHub repo via the SSH wrapper:
**PUSH SUCCESSFUL** — remote verified `refs/heads/main @ 4808801 == local HEAD`. Shredding the operator key and confirming the remote:
Everything is pushed and verified. Final todo update:
The session is complete — all commits pushed to `main` on GitHub and the remote ref verified. Here is the final summary.

## What this continuation session completed

**1. The last two stale reds from the previous session** — the README badge split, CLAUDE frontend row, and PAD coverage row/badge (corpus gate 4/4 green), and the P125 DRAFT-filing test rewritten to the P145 doctrine (the status gate subsumes the fallback gate's DRAFT leg). Full round: **pytest 2552 · vitest 1009/1009 · tsc 0 · eslint 0**.

**2. The e2e cascade — found, root-caused, and fixed live.** The first `e2e:full` re-run failed 27/85, almost all on `/login/`. Root cause was **not** the nav or the filing gates: the mfa journey's stale recovery-code regex (`/^[0-9a-f]{10}$/` — the deliberate 128-bit change) aborted the journey *before its disable teardown*, leaving the shared per-run pair MFA-enrolled — every later login spec bounced off `mfa_required`. The fix pair: the spec regex → `{32}` and the login page's second-factor input `maxLength 10→32` (+ `inputMode="text"` for the hex charset). Post-fix re-run: **85/85 (7.7m)**.

**3. Docker agent-onboarding batch** — celery + beat compose healthchecks (an unhealthy worker now surfaces in `health --json`), the orchestrator's new `onboard` subcommand (up + seed + smoke + health --json in one call), v2.9.0 + the p110 gate pin — all Docker static gates **52/52**.

**4. Docs alignment** — DEPLOYMENT.md (§7 P145 expected-output, the Docker `onboard` row; the guide was already the verified fresh-host step-by-step from `git clone`), both posters (a proper new P145 head entry, plus repairing historical entries an earlier number-sweep had corrupted), the sandbox skill's post-P145 annotations, the worklog + `docs/session_300.md` final matrices.

**5. Screenshots** — the canonical 8 (`1504-1511`, pixel-verified) plus the sprint's own surface: `1512_filing_confirmation_dialog_session300.png`.

**6. Push** — via `docs/ssh_git_wrapper_v3.py` + the Appendix-A paramiko shim (this sandbox has no OpenSSH): dry-run authenticated, then the real push of 8 commits, `remote verified: refs/heads/main @ 4808801 == local HEAD`. Both key copies (wrapper temp + operator file) shredded.

## Key deliverables (in the pushed repo)

- [REMEDIATION_PLAN_2026-12-09_P145.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P145.md) — the validated plan + forward register
- [session_300.md](/home/z/my-project/ledgersg/docs/session_300.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) — the session records
- [1512_filing_confirmation_dialog_session300.png](/home/z/my-project/ledgersg/docs/screenshots/1512_filing_confirmation_dialog_session300.png) — the remediated filing dialog (period-lock + myTax disclosure)
- The six P145 backend suites + the vitest filing-dialog suite ride the existing (validated, working) vitest/Playwright configs

**Final verification matrix:** pytest **2552** · vitest **1009/1009** · e2e:full **85/85** · rls_smoke **13/13** · mobile-nav **17/17, NO TailwindCSS v4 bug** · translate probe PASS · Docker gates **52/52** · mypy 683/823 zero growth · env sweep zero drift (`.env.example` verified against the codebase — unchanged and correct). Schema stayed at v1.2.35, census 39/129/34 — the whole sprint was code-only, as planned.
