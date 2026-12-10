The workspace already contains a `ledgersg` clone with some setup. Let me check the git state and verify what's there.
The repo is already cloned at P172 state (clean, up to date with origin/main). A rootless PostgreSQL setup and SSH wrapper exist from prior sessions. Let me set up a task plan and review the docs the user specified.
A git pull brought in a new `docs/session_354.md`. Let me check the latest state and read the key session docs.
The docker/ folder and session_354.md already exist. Let me read the key session documents.
session_354.md is the raw progress log of the P172 session (pushed by the owner), and session_353.md is its polished record. This new cycle will be P173. Let me read the worklog and P172 plan, and check the environment state.
Environment is already running (PG 17, Redis, backend on :8000, web dev on :3000). Two runserver processes exist — I'll check for a port conflict later. Now the worklog and P172 plan:
I have the P172 context. Now let me review the P171 record (the lost sprint's shape), check the SSH wrapper setup, and resolve the duplicate runserver.
The ssh shim is ready. Backend is up but /api/health/ is 404 — let me find the right health URL and launch the core-docs review in parallel.
Comprehensive cheat-sheet obtained. Let me check the health endpoint and read the sandbox SKILL's §8 command reference.
Health endpoint confirmed at `/api/v1/health/` (healthy, DB connected). I have the full gate cheat-sheet. Now launching the baseline verification: full pytest in background, plus parallel audit-report validation agents.
Test DB is accessible with 39 domain objects. Let me check the backend's actual env config and then launch the full baseline suite.
Both DBs match. Now launching the full baseline: pytest in background, plus two parallel audit-report validation agents.
Both audits validated with a valuable NEW finding: the `gst_payment` step-up seam never threads `actor_sid`, so MFA-enabled users are always refused (fail-closed but happy path unreachable). Let me verify this live myself before planning the sprint.
Confirmed: the filing seam passes `sid=actor_sid` but `pay_return` at line 1634 never receives one. Let me see how the filing view sources the sid and what pay_return's signature accepts.
The defect is fully confirmed — `pay_return` lacks the `actor_sid` parameter its own template (`file_return`) has. Let me check the web-side surface and the existing test coverage for this seam.
**Full pytest baseline: 2940/2940 passed.** Now the remaining quick gates — vitest in background, Python gates in foreground.
The 24 E501s are pre-existing in historical bump scripts and pass under the repo-root pyproject profile (the authoritative scripts gate) — "both gates" = bare + mechanical, both green. Let me confirm the only recent change is doc-only, then run tsc/eslint and the mobile-nav audit.
tsc 0, eslint 0E (3 documented warnings). Now the mobile-nav audit (verdict #139) and translate probe:
**Mobile-nav verdict #139: 17/17 — NO TailwindCSS v4 bug.** Translate probe PASS. Checking vitest, then launching e2e:full:
While vitest runs, let me review the ledgersg_SKILL.md (part of the mandated doc review):
Let me check vitest, launch the tests-tree mypy measurement, and prepare for e2e:full.
vitest appears to have exited with only a RUN header — let me investigate:
vitest died silently right after startup (likely memory contention with the concurrently running pytest). Pytest is done now — relaunching vitest:
vitest is running properly now. In parallel, let me measure the tests/ tree mypy count (needed for the plan's typing leg):
Tests-tree mypy: **4333 raw / 281 files** (the live pre-sprint register). Waiting for vitest to complete:
vitest died again mid-run. Let me check for OOM kills and diagnose:
No OOM evidence in dmesg. Let me run vitest in the foreground to capture the true result:
**vitest: 1075/1075 (138 files).** Now e2e:full with the OOM doctrine (truncate backend log first):
**e2e:full: 86 (85 passed + 1 documented skip).** Notably, spec 81 confirms a web pay surface exists. Let me check how the web handles the pay flow's step-up before finalizing the sprint plan:
The defect pair is clear: backend never threads `actor_sid` (MFA users always refused), and the web pay flow has no StepUpPrompt wiring. Let me examine the pay dialog and the filing flow's StepUpPrompt pattern to size the fix:
The full defect pair and wiring pattern are clear. Now let me live-measure the invariants typing family and check Leg B's specific targets (the ADR registration points):
All Leg B targets verified (the ADR cites a nonexistent test file; both registration sets lack it). Let me examine the PaymentDialog to size the web half of Leg A:
I now have complete context. Writing the P173 remediation plan:
Plan saved. Now validating the plan's remaining technical claims against the code before executing:
All claims validated. Now executing **Leg A — RED first**. Reading the existing p149 test file for consistent fixtures:
Now let me study the sid-lineage test patterns for writing the RED tests:
The ADR's citation is wrong only in directory (`tests/core/` not `tests/security/`). Now let me find how view tests mint sid-bearing JWTs:
Let me find the view-level test pattern for org-scoped GST endpoints:
The pattern is clear. Let me check the conftest test_user's password (needed for the enrollment helper):
Now let me check how the MfaStepUpRequired 403 renders at the endpoint level (for the test assertion), then write the RED file:
Writing the RED test file for Leg A:
Fixing a fixture-scope issue (filed_return is local to the p149 file):
RED confirmed (5 failed / 1 pass — the fail-closed arm). One regex needs fixing — the view class is `GSTReturnPayView`:
Clean RED: 5 failed / 1 passed. Now GREEN — implementing the backend fix:
Now the view threading:
**Leg A backend GREEN: 6/6.** Now the web half — reading the full filing-flow StepUpPrompt wiring to replicate:
Let me check the StepUpPrompt component's scope prop and the pay flow's state location:
Now implementing the web wiring — state, handler, dialog onError, and the prompt render:
Now the dialog submit onError and the prompt render:
Verifying types compile, then checking the test structure for the wiring rows:
Now let me find the pay button labels in the reports client and dialog:
Writing the wiring tests. First, rewire the pay mock and check the file tail:
Adding the wiring tests — first rewire the pay mock:
Now appending the P173 describe block at the end of the test file:
Test 1 passes — the wiring works. Tests 2/3 fail because the still-open dialog overlay blocks the prompt. The fix: close the pay dialog when the typed 403 arrives (the prompt replaces it):
**All 24 pass — Leg A complete.** Running the family gates (gst family, tsc, eslint, ruff on changed files):
gst family 285/285, ruff+mypy clean. Now eslint, then Leg B:
**Leg B** — the TTL ADR completion. First the in-code pointers:
Now the ADR's citation fix and the registration rows:
Verifying the docs-index gate:
Docs gate green. Leg C — checking which "PostgreSQL 16" labels are actually stale vs. describing the docker image:
PAD:839 says 17 (corrected at P159) — the diagram labels at PAD:678, AGENTS:678 (the twin copy), and README:1317 are the stale residuals. The CLAUDE.md rows correctly describe the actual `postgres:16-alpine` compose image. Fixing the three stale labels:
One more stale floor line in the README prerequisites (the same I-01 drift class):
Security family 991/991. Legs A/B/C complete. Now **Leg D — the invariants typing slice**, starting with the largest file. First, the error shape:
The shape is mechanical (helpers + test defs). Let me survey the target files' def shapes to build the annotator's type map:
The shapes are mechanical. Writing the P173 batch annotator (the P171 convention, rebuilt):
The generic AST approach is too fragile for multi-line headers. Let me simplify to exact single-line def rewrites — safer and fully reviewable:
Found the bug — `args.defaults` aligns right, not left. Fixing the annotator and resetting the file:
Syntax fixed — 51 remain (imports + multi-line defs). Let me check and fix:
Now the hand-pass on p109 — imports, multi-line defs, and the two RETURN helpers:
mypy 0, pytest 32/32. Now the ruff cleanup — import sorting, TC003, and the long lines:
**p109: mypy 0, ruff 0, pytest 32/32 (67 raw → 0).** Next: p106 (42 raw):
A generic post-pass is needed — writing it once and reusing across all remaining files:
The wrap produced `) ->  -> None:` and lost the method indent. Fixing the script and repairing the damage:
**p106 clean (42 → 0).** Running total: 109 raw eliminated. Next: p148 (38 raw):
**p148 clean (38 → 0).** Total: 147. Next: p119 (35 raw):
The annotator crashed (file untouched). p119 is simple enough for a direct hand-pass:
**p119 clean (35 → 0).** Total: 182. Next: p129 (31 raw):
**p129 clean (31 → 0).** Total: 213. Next: the tieout file (30 raw):
**tieout clean (30 → 0).** Total: 243. Next: p111 (28 raw):
**p111 clean (28 → 0).** Total: 271. Last of the top-8: p108 (28 raw):
**p108 clean (28 → 0).** The top-8 slice is done. Measuring the family's honest remainder:
**Leg D complete: invariants 536 → 237 (299 raw, the top-8 files, family 222/222 green).** Tree: 4333 → 4031. Now the full verification matrix:
The scripts-tree lint gate caught my two new scripts. Checking the findings:
**Backend matrix green: 2946/2946, ruff 0/0, ratchet 0/0.** Now the frontend gates:
vitest 1078/1078, but tsc flags the optional callback invocations. Fixing:
All green. Now rls_smoke, the post-change mobile-nav re-verify, then e2e:full:
Full matrix green. Now the corpus bump (backend 2946 + web 1078 + e2e 86 = badge 4110):
Writing the P173 corpus bump script:
The gate caught the AGENTS.md twin surfaces (the two-copies doctrine). Extending the bump:
All gates green. Now the docs batch — CHANGELOG first:
Now the DEPLOYMENT §16 row and API guide addendum:
Now the poster alignment:
Claims gate green. Now the SKILL update — checking the current §8 and the newest capture script convention:
Writing the P173 screenshot script (session_355, 1880-series) and running it:
9/9 captured. Now the pixel-verification (md5-unique + non-blank):
9/9 verified. Now the SKILL update — §8 counts + the P173 notes block:
Now the worklog entry and session log:
Session log saved. Final full verification before the commit — both suites post-all-changes:
**Final matrix: 2946/2946, 1078/1078, all gates green.** Now the commit and push. First, the wrapper's exact interface:
`.eslintcache` was tracked and vanished during the session — restoring it to keep the diff surgical:
All placeholder matches are historical prose false-positives. Staging and committing:
Committed as `c171b3da` on main. Now the push via the SSH wrapper — key to a temp file outside the repo, dry-run first:
Dry-run green (remote at `0a9d6f09`, fast-forward to `c171b3da`). Real push:
**Push landed — remote main verified at `c171b3da`.** Final state verification:
The wrapper shredded its own temp copy; my source key file must be shredded too:
**P173 / session 355 — delivered and pushed.** Remote main verified at `c171b3da`, tree clean, key shredded.

## What this cycle found and fixed

**The headline — a live defect no audit ever named:** re-validating the two 2026-12-09 audit reports against the code found that `pay_return`'s step-up gate never threaded the `actor_sid` its own template (`file_return`) threads — so the P149 lineage gate refused **every MFA-enabled caller** at the `gst_payment` seam (fail-closed, never a security hole, but the happy path was unreachable; the web pay flow had no step-up branch at all). Fixed TDD RED-first on both sides: backend threads the sid (6 new tests), web renders the StepUpPrompt + verified retry (3 new vitest rows).

**Also delivered:**
- **Audit 2's L-01 completed** — the P172 TTL ADR's own residuals (in-code pointers, docs-index + census registration, corrected citation)
- **The invariants typing slice** — the P171 Leg B re-run: the family's top-8 files, 536 → 237 raw, family suite 222/222 green (tree 4333 → 4031)
- **Full matrix green:** pytest 2946/2946 · vitest 1078/1078 · e2e 86 · tsc/eslint/ruff 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav **17/17 — verdict #139: NO TailwindCSS v4 bug** (re-verified post-change) · badge 4101 → **4110**
- **The deliverables batch:** [the P173 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-10_P173.md) · [session log](/home/z/my-project/ledgersg/docs/session_355.md) · CHANGELOG 3.99.6 · DEPLOYMENT §16 row · API guide P149 note · poster/SKILL/corpus surfaces aligned · 9 pixel-verified screenshots (1880–1888) · `.env.example` trio sweep-verified · worklog updated — all in the one commit, pushed to main only.

**Forward register (honest, not executed):** the tests-tree typing remainder (~4031: security 1358 · integration 1085 · gst 454 · core 340 · invariants tail 237), M-06's seam extension, M-08's Box-13 schema rung, H-03's sub-items, audit 2's I-04 reminder flow.
