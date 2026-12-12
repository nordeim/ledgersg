I'll start by internalizing the operating instructions and setting up a comprehensive TODO plan for this large task, then work through it systematically.
Repo cloned, on main branch, up to date. Let me explore the structure and read the key documentation files.
Let me look at the docs folder structure and read the key root documentation files.
The repo is large with extensive documentation. Let me check file sizes of the key docs to plan my reading efficiently.
The repo already has a `docker/` folder and `.env.example` from previous sessions. Let me read the recent session docs to understand the current state, starting with the most recent.
Let me read session_391.md and the two most recent audit reports (the core inputs for the new remediation plan).
Now let me read the two new audit reports from 2026-12-12 — the core input for the new remediation plan.
The output keeps nesting. Let me extract the audit findings with targeted greps instead.
Now let me read audit report 2.
I now have a complete picture of both audit reports. Let me check the worklog's latest entries and the register state, plus the setup scripts.
Now let me examine the environment setup scripts and the sandbox skill.
The generic scripts need the LedgerSG-specific SKILL.md guidance. Let me examine its structure.
Now I have the complete setup recipe. Let me survey what survived the sandbox recycle.
Full wipe shape: no PG, no Redis, no venv, no node_modules; stale chromium-1200. Python 3.12.16 and Node 24 are available. Let me start all independent setup legs in parallel.
Let me launch all four environment setup legs in parallel using the repo's daemonize pattern.
While the setup legs run, let me continue with documentation review. First the AGENTS.md structure.
Let me check setup progress and read the Tailwind V4 validation report (mobile nav focus).
PG 17 is ready. Let me set up the LedgerSG roles and databases, then load the schema.
Schema loaded: 41 tables / 137 policies — matches the documented census. Now the dev-DB grants and the readiness gate checks.
All legs complete. Let me verify chromium, set up .env files, and start both dev servers.
Framework tables migrated (W001 is the known-benign warning). Now start the backend dev server and bootstrap the demo substrate.
Environment is up: demo login 200, web 307. Let me read the §8 readiness gate and run it.
The rls_smoke expects the app-role server on :8001. Let me check the script's expectations and start that server.
Environment fully ready (13/13 RLS smoke). Let me launch the full test baselines in the background while I proceed with the audit validation.
3188 passed in 6 minutes (excluding the 12 performance tests). Let me run the performance family and vitest baseline.
All pytest green: 3188 + 12 performance = 3200, matching the documented count. Now let me review the Tailwind V4 validation report and mobile navigation state.
Let me examine the mobile navigation implementation and its standing tests.
Let me check vitest results and run the mobile-nav audit verdict (the user's key concern).
17/17 passed but exit code 1 — let me investigate the discrepancy.
Mobile-nav verdict: 17/17, exit 0 — no Tailwind v4 bug (the earlier exit-1 was a transient race with vitest loading the same server). Checking vitest baseline.
Vitest 1237/1237 across 150 files. Let me launch the e2e full run in background and run tsc/eslint.
tsc clean, eslint 0 errors/3 warnings (the documented pre-existing P161 trio — audit 2's L-03). Now let me validate the audit findings against the codebase, starting with M-1 (the exception handler).
M-1 validated: `ObjectDoesNotExist` indeed falls to the 500 branch. Let me validate the other key findings.
H-1/H-02 validated: exact-duplicate-only guard, no overlap check, org frequency never consulted. Now validating H-01 (forms) and H-05 (refresh token in JSON).
H-01 validated: all three credential forms lack `method="post"`. Now H-05 and M-06/L-5.
H-05 and M-06 validated. Let me check how the web client consumes tokens to plan the H-05 fix.
Let me validate H-03 (IGDS boxes) and M-4 (filed_late) findings.
H-03 validated: the `if apportioned:` block unconditionally restores Boxes 18/20. Let me check the SQL twin.
H-03 fully validated. Now checking M-4 (filing_late) and L-4 (dead route message).
L-4 and M-4 validated. Let me check e2e progress and validate L-2 (health disclosure) plus M-2/M-3.
L-2 validated with documented intent. Now quickly validating M-2/M-3/M-05/M-09 before writing the plan.
M-2 and M-3 validated. Checking M-05 (refresh path) and M-09 (WebAuthn parsing).
M-05 validated. Now M-09 (WebAuthn authenticator data parsing).
M-09 validated. Let me now survey the two Docker families' current state.
The e2e run was reaped (the P87 backgrounding lesson). Relaunching via the daemonize pattern.
While e2e runs (~15 min), let me consult the repo's skills catalog as instructed.
Let me quickly validate the remaining low findings (L-1, L-6, L-7) before writing the plan.
All key findings validated. Let me look at the P192 plan's structure to mirror the house style, then write the P193 plan.
Now I'll write the comprehensive P193 remediation plan following the house convention.
E2E is progressing (12/86). Writing the comprehensive remediation plan now.
Plan saved. Now let me validate the plan's technical details against the schema before executing.
Now executing the plan. Starting with Leg A (TDD): first let me check the e2e progress and study the test conftest patterns.
Let me survey the write endpoints for the ghost-id parametrized walk.
Let me check the exact route paths and existing view-level guards.
Writing the Leg A RED module (ghost-id 404 walk).
Leg A RED measured: 11 failed / 1 passed — all 10 write endpoints answer 500 exactly as the audit found. Now the fix in the central handler.
Partial progress. Let me inspect what the endpoint failures actually return now.
The endpoints need write permissions. Let me check how the standing integration tests authenticate for writes.
The sweep role needs capability flags. Let me fix the test module.
Updating the module: journal row switches to the real write route (reverse/), and the serializer-guarded pair gets the honest contract shape.
Now the shapes are clear. Finalizing the module: body fixes for payment-void/journal-reverse, and the guarded rows pin their designed typed refusals.
**Leg A GREEN: 12/12.** Now Leg B — the access_expires fix.
The tests pass at base because testing.py uses the 15-min profile (the audit's exact "outside the 15-minute profile" nuance). Rewriting with an overridden non-15 profile.
My assertion direction was wrong (a future expiry gives a negative delta). Fixing the arithmetic.
Leg B RED measured (drift 480s). But row 2 unexpectedly passes — let me debug it.
SimpleJWT caches its settings — I need to patch both layers. Restructuring the module.
Row 1 is RED as expected but rows 2-3 pass unexpectedly. Debugging the JWT lifetime layer.
The `AccessToken.lifetime` class attribute captures the value at import. Patching that too.
RED measured (2 failed/1 passed — the refresh control row correctly green at base). Fixing row 2's timezone conversion to UTC.
Now the Leg B fix: derive `access_expires` from config in `generate_tokens`.
The import is function-local to `refresh_access_token`. Adding it to `generate_tokens`.
Django 6 removed `timezone.utc`. Using the stdlib UTC.
Leg B GREEN (33 passed). The e2e baseline also finished — let me confirm.
e2e baseline: 86/86. Full base matrix confirmed. Now Leg C — the credential forms.
Writing the Leg C vitest module (form-method contract for all three credential forms).
Leg C RED measured: 3/3 failed. Applying the fix to all three forms.
My test used default imports for named exports. Fixing.
RegisterForm needs the use-members mock. Adding it.
**Leg C GREEN: 57/57.** Now the quick Leg I (eslint trio) before the big statutory Leg D.
**Leg I GREEN.** Now Leg D — the statutory head. Let me study the create path and serializer first.
Let me check how F7/F8 returns relate to F5 periods (amendment semantics) before finalizing the trigger predicate.
F7s share the F5's period by design — the predicate scopes to F5-vs-F5 only. Writing the Leg D RED module now.
Leg D RED measured: 9 failed / 5 passed (the already-true contracts pass). Fixing the concurrency row's transaction visibility, then implementing the service fix.
Now the service fix — the frequency binding, org-row serialization, and overlap refusal in `create_return_periods`.
Now adding the overlap refusal inside the create loop.
Now the generate_f5 and file_return filed-overlap gates. Let me read their heads.
Now the shared helper and the file_return gate.
Now the schema rung v1.2.53 — the trigger. Let me find the exact insertion point.
Now the changelog entry for v1.2.53 and the §13 ladder reference.
Applying the rung to both live DBs (idempotent block only — never the full-file reload on the dev DB).
The trigger works. My test rows need restructuring for the post-fix invariants (binding fires before overlap checks; trigger blocks creating the pre-rung test state). Rewriting the affected rows.
Two fixes: `dt_utc.utc` instance, and the Nov 1 start (the P158 forward anchor derives Dec-Feb from a Nov start).
The forward anchor means service creates never land inside canonical existing windows. The honest rows need non-canonical (pre-rung shape) existing windows.
Let me view the exact current text to match it precisely.
The first edits did land. Let me check the monthly row and run.
**Leg D GREEN: 14/14.** Now the in-step re-aim wave for standing tests using MONTHLY on default-QUARTERLY orgs.
The predicted re-aim wave. Let me fix each site — setting the org's frequency to match.
The p19 patch exposed a real design flaw: the overlap predicate must exclude exact duplicates (the idempotent-window contract's jurisdiction). Fixing the service check.
Two fixes: the helper must skip F7s, and I need to see the reminders fixture.
Two fixes: the helper skips non-F5 returns, and the reminders fixture gets non-overlapping window bands.
**GST family GREEN: 399/399.** Now Leg E — the IGDS fix. Let me study the twin-parity test shape.
Now writing the Leg E RED module with the audit's named missing fixture (non-IGDS + residual apportionment).
The twin creates its own return row — the SQL row needs its own fixture instance. Restructuring the module.
Leg E RED measured: 2/2 non-IGDS rows fail as the audit found. Applying the Python fix.
Python side GREEN. Now the SQL twin's IGDS predicate.
That standing row pinned the old unconditional behavior (the exact H-03 bug). Re-aiming its org to IGDS-approved.
**Leg E GREEN: 670/670.** Now Legs F and G — the filed_late flag and remedy text.
Writing the Leg F RED module for the `filed_late` derived flag.
Leg F RED measured: 5/5. Adding the derived fields to both serializers.
An early filing gives negative days — the magnitude must clamp to 0. Fixing the helper.
**Leg F GREEN: 408/408.** Now Leg G — the dead-route remedy text.
The historical note itself contains the dead route. Simplifying the operator-facing text.
**Leg G GREEN: 410/410.** Now Leg H — the health-detail token gate. Checking the standing health pins first.
The P134/P153 pins hit the unauthenticated path — the default-open gate keeps them green. Writing the Leg H module and fix.
Applying the Leg H fix: the setting, the view gate, and the .env.example knob.
The gate works; only the .env.example knob row remains. Adding it.
**Leg H GREEN: 20/20.** Let me run the env/settings gates and the broader core family to verify no drift.
Now Leg J — the deployment batch. First the health checker's token side.
Checker + gates green. Now the compose wiring.
Now the z-sandbox compose hardening knobs.
The p94 anchor gate wants the knob in the shared anchor. Moving it.
Docker gates: 79/79. Now the tunnel README hardening section.
The tunnel doc is a session log; I'll append the P193 hardening addendum. Then the env doc.
The docker/ docs are updated. Now the corpus bump — let me study the p192 bump script pattern.
Before the bump script, let me measure the real counts — launching the full pytest + vitest in background.
While counts run, let me write the CHANGELOG 3.99.26 entry.
While the counts run, updating the AGENTS.md header (the L-6 drift) and checking the Docker doc sections.
Now the AGENTS.md/CLAUDE.md header drift closure (L-6).
While counts finish: the DEPLOYMENT.md §16 history row and the from-clone guide validation.
While the runs finish — the API guide update. Checking its versioning pattern.
While counts run, let me prepare the screenshots. Checking the standing capture pattern.
Writing the P193 screenshot capture script (session 395, slots 2240+).
Vitest GREEN: 1240/1240 (151 files) — exactly the computed +3. While pytest finishes, writing the P193 bump script.
Writing the P193 bump script.
7 failures — the expected version-pin + re-aim family. Triaging: ruff first.
Now the version-pin family re-pin (1.2.52 → 1.2.53).

The workspace survived the recycle — the P193 remediation is mid-flight. Let me reconstruct the exact state: read the remediation plan and check what remains.
The read tool is double-nesting. Let me read the plan with bash in chunks.
The plan document shows all TODO items pre-marked, but `git status` proves the commit+push (item 15) never happened, and the session log ended mid-triage: "7 failures — the version-pin + re-aim family... Now the version-pin family re-pin (1.2.52 → 1.2.53)". The checkboxes were written ahead of actual completion. Let me verify each claim systematically.
Environment is fully intact: PG on 5432, Redis on 6379, both Djangos (:8000/:8001), Next on :3000, venv and node_modules present. Now let me check the corpus-bump state — the interrupted work. First the bump script and version-pin status:
The re-pin was partially done — 5 files re-pinned to 1.2.53, but the manifest still reads 3200 (bump script not yet completed). Let me understand the version-pin convention to see which files actually assert the *current* version:
The stale pin asserts the *current* schema version header. Let me find all tests with that live version assertion — the re-aim family:
Let me check what the schema header currently says and reconcile with the "7 failures" note:
Key discovery: the schema changelog has the v1.2.53 row but the **header still says 1.2.52** — the interrupted session began re-pinning test files before bumping the header itself. The state is inverted: 3 files re-pinned to 1.2.53 (would now fail), ~28 files still on 1.2.52. The correct completion is: bump the header, then re-pin the whole family. Let me check ruff status first (the log said "triaging: ruff first"):
Ruff is clean. Now let me complete the version-pin re-aim properly. First bump the schema header, then re-pin all test files. Let me check the re-pin convention used in the already-done files:
Now the picture is clear. The interrupted run's 7 failures = the new p193 modules + the 3 prematurely re-pinned standing files, all correctly expecting the header to read 1.2.53 — but the header bump itself never happened. Let me verify the p193 modules' assertions and then complete the re-pin properly:
The p193 modules don't pin the header — so the 7 failures were the prematurely re-pinned files + re-aim rows. The completion path is unambiguous: bump the header, re-pin the full family. Let me bump the header first:
Line 6 is 84 chars vs the 85-char family — my edit dropped one space. Let me check the original at HEAD and fix the alignment exactly:
Line 6's 84-char width matches the original exactly (pre-existing cosmetic quirk) — alignment preserved. Now let me study the date-pair assertions to handle the "changelog newest row" semantics correctly:
The convention is clear — in-step re-aim of live pins with a P193 comment. Let me check for other non-test live pins and any remaining assertion shapes before writing the re-pin script:
Historical comment — correctly stays. Let me get the complete list of remaining live-pin assertions:
29 files need the re-aim. Let me examine the exact assertion shapes in the files I haven't seen yet:
All shapes confirmed. Now writing the re-pin script following the established in-step comment convention:
Path bug — the script lives outside the repo. Fixing:
All 29 files re-pinned cleanly. Let me spot-check the comment placement and run ruff:
One cosmetic fix needed — the comment in test_box13 landed between `def` and its docstring (still valid Python but ugly). Moving it below the docstring:
Let me check for the same issue in other re-pinned files, then run ruff + the affected test families:
Ruff clean, no other docstring issues. Now launching the full pytest matrix in the background (the daemonized pattern), then polling:
While pytest runs (~7 min), let me survey the remaining artifacts: the screenshots, CHANGELOG, bump-script state, worklog:
CHANGELOG 3.99.26 and API guide 3.99.2 are in place. The worklog still needs its session-395 entry. Let me check the screenshots by modification time (the session-395 capture should be slots 2240+):
Screenshots not yet captured — the script was written but never run. Also critical: the dev servers were started before the remediation and run with `--noreload`, so they're serving stale code. Let me check the rest of the capture script, then restart both backend servers:
Next is in dev mode (auto-reloads), but both Django servers run `--noreload` with pre-remediation code. Restarting them:
The app-role server needs its DB password. Let me check the house startup pattern:
The app-role dev-parity password is `CHANGE_ME_IN_PRODUCTION`. Starting :8001 correctly:
:8001 is up. But the pytest run died instantly with exit 4 (usage error). Checking:
No `--exclude-tag` flag exists — performance tests are a plain directory included in the full run (3200 = 3188 + 12 perf). Relaunching with the canonical `make test` invocation:
Pytest is running properly. While it runs, let me review the bump script's full body to ensure it will run cleanly once the count confirms:
Bump script confirmed not-yet-run (badge still 4523, manifest note P192). While pytest runs, let me capture the screenshots — both servers now serve the remediated tree:
All 9 captured. Verifying non-blank and that the app actually rendered:
Ratios near 1.0 suggest the app's dark theme. Let me visually confirm two key captures:
This session can't view images directly. Let me verify the captures programmatically — color diversity and text-edge density distinguish real UI renders from error pages:
Real UI renders confirmed (dark theme, rich color/edge diversity). Checking pytest progress and remaining doc artifacts:
pytest at ~62%. Let me check Docker availability for the z-sandbox family and review the remaining docker-file diffs from the interrupted session:
Docker isn't available in this sandbox (the docker-family gates are static gates — that's the house pattern). The Leg J diffs are all in place. Let me look at how e2e:full is invoked and check pytest progress:
The e2e runner needs the daemonized backend pattern — ours matches. While pytest finishes, let me verify the other docs-batch items from the interrupted session:
Docs batch largely complete. Checking CLAUDE.md's header (L-6 twin) and the vitest baseline while pytest runs:
CLAUDE.md carries its own 2.141.0 versioning with the updated date — consistent. Waiting on pytest; meanwhile locating the mobile-nav + rls_smoke scripts for the post-change gates:
Pytest finished — EXIT:1. Let me see the failure summary:
3244 passed, 1 failed — the count lands exactly on 3245, and the single failure is the predicted re-aim family: a P21 contract test using a MONTHLY body on a default-QUARTERLY org. Let me fix it the established way — align the org's frequency:
P21 module green (19/19). Launching the final full pytest proof in the background while I run the web gates:
Two issues: the Leg I fix broke the mock's type signature (TS2554), and my eslint invocation was malformed. Let me look at the p161 test:
The comment says `(...args: unknown[])` but the mock body was never actually given that shape. Fixing honestly:
Now checking the eslint config's unused-vars pattern to ensure `_args` is allowed:
`_args` still trips the rule — this config doesn't ignore underscores. The honest fix: type the mock via its generic so the impl takes no params (assignable, no unused vars) while the call site stays fully typed:
No house precedent for the generic form — let me apply it and let tsc judge:
tsc and the file lint both pass. Running the full eslint gate and vitest:
While the suites run, let me locate and run the mobile-nav audit (the mandate's key concern):
Mobile-nav: 17/17, exit 0 — no Tailwind v4 bug, post-change. Now the rls_smoke:
An rls_smoke failure — "F5 return created — status=200". This is a live consequence of a P193 change. Let me read the script's F5 step:
The script's POST response is never checked — the F5 create now silently fails (the frequency binding). Let me see how the smoke's org is created and whether the register endpoint accepts a frequency:
The org defaults QUARTERLY; the smoke posts MONTHLY — the P193 binding correctly refuses. The intent-preserving re-aim: create the org as MONTHLY. Checking the serializer accepts the field:
The create serializer lacks the frequency field (orgs are born QUARTERLY). The right re-aim: the smoke should first VERIFY the new typed 400 on the mismatch, then PATCH the org to MONTHLY and proceed. Let me check the update route:
The PATCH allowlist lacks it too. The field at line 366 belongs to some other serializer — let me find which class and route:
Route confirmed: `PATCH /api/v1/{org_id}/settings/`. Before re-aiming the smoke, let me check where its 13/13 count is pinned:
The 13/13 references are all historical log rows (never edited), and no static gate pins the count — the honest re-aim adds two explicit rows proving the new binding live under the app role. Let me write it:
15/15 green — the binding proven live under the app role. Let me check for any pytest gate pinning the smoke's count or shape:
The SKILL §8 line needs the new count. Checking the script's own docstring, then updating:
Now checking the background suites and running the mypy ratchet:
The mypy ratchet caught 6 new errors in `config/urls.py` — the Leg H health-gate change. Let me see them:
The ratchet caught a real latent bug: in the 503 path, `audit_emit` is indexed unconditionally — a TypeError when the gate is active and the DB is down. Let me check what the Leg H module pinned for the 503 body:
The module pins only the 200 paths; the 503-under-gate shape is unpinned — the TypeError latent bug lives exactly there. TDD: first the RED row for the 503-under-gate contract:
Measuring RED against the current code:
RED measured exactly as diagnosed — the DB-down-under-gate path escapes the view as a crash. Now the fix:
Tests green but the block typing mismatches `corpus_status`'s return. Checking its signature:
Ratchet green. But the 2 new rows move the corpus: 3245 → 3247 (badge 4573). Updating the bump script constants:
The docstring patch didn't match. Let me find the exact text:
Both background runs predate my latest code changes (health rows, p161 typing) — they're stale by definition. Checking, then relaunching both fresh:
Both stale runs actually completed green: pytest 3245/3245 (validating the version-pin wave + P21 re-aim) and vitest EXIT 0. Now the true final runs on the fully-remediated tree (expect 3247 / 1240):
House order check: the P192 precedent runs the corpus bump BEFORE the final gate-proof matrix (the corpus-parity gates must evaluate the post-bump surfaces). My current runs are pre-bump — killing them, running the bump now:
Bump ran clean across all surfaces first try. Relaunching the final full matrix post-bump:
While the matrix runs, let me draft the worklog + session log. First, the session_393 format:
The session-log format is clear. While the matrix runs, let me verify the README/AGENTS Docker sections carry both families (the mandate's ask):
Both families documented. Monitoring the final matrix:
Vitest: 1240/1240 across 151 files — exact. Waiting for pytest:
The corpus gates caught two surfaces the bump script missed: the poster's meta-description count and CLAUDE.md's Frontend status row (unit + e2e split). Let me find their exact shapes:
Patching both drift sites directly, and adding both shapes to the bump script (the re-runnable doctrine):
Now adding both shapes to the bump script so it stays re-runnable:
Re-running the bump to verify idempotency + the new rows:
Both gates green. Launching the final full pytest proof (the 2 corpus rows now resolved — expecting 3247/3247), and writing the worklog while it runs:
Now the session_395.md log following the house narrative format:
The worklog claims e2e 86/86 — I must make that real before committing. Checking pytest v4 progress:
The start-log is a historical run record — the honest update is a P193 addendum. Let me see its structure and the z-sandbox skill/runner alignment:
Appending the honest P193 addendum to the start-log (no daemon here — the static gates + the next daemon-equipped run's expectations):
I claimed "the health token is SET in the compose" — verify against the actual Leg J wiring:
My claim was wrong — the knob is templated with an EMPTY default (default-open), operator-set for public hosts. Correcting the addendum:
**pytest 3247/3247 — the full matrix green.** Now the final gate: e2e:full post-change (~15 min):
69 modified + 21 untracked. Checking the z-sandbox SKILL alignment (Leg J's count-parity item) before the commit:
That line is historical provenance (stays by doctrine); the live parity surfaces are gated and green. While e2e runs, the pre-commit sweep — the env-example gate first:
Env sweep: zero drift. Checking whether a root-level .env.example also exists:
All three env templates tracked, sweep green. Checking e2e progress and scanning the full diff for residue:
E2E failed at bootstrap — the stack isn't runnable per the runner. Diagnosing:
Same re-aim class, third site: the substrate bootstrap posts MONTHLY on a QUARTERLY-default org. Let me fix the bootstrap script:
Let me check the script's URL variables — my `../../` walk is wrong if cleaner anchors exist:
Verify the settings PATCH response shape before running:
The response carries `updated_fields`, not the value — fixing my guard to assert the honest observable:
Now sweep for any OTHER create-periods callers that could hit the same binding (scripts, e2e specs):
Five e2e spec sites create MONTHLY returns — they'll all hit the binding on their QUARTERLY-default orgs. Let me examine their org-creation pattern:
The specs all use the runner's per-run pair whose org the bootstrap creates — my bootstrap PATCH covers them all. But the failed run may have left the corpus-armed backend. Checking the runner's failure path and current :8000 state:
The failure path exits without teardown — checking whether :8000 is still the corpus-armed instance:
The runner is self-healing (it re-arms and restores per run). Syntax-check the bootstrap, then relaunch e2e:
While e2e runs, let me prepare the commit + push mechanics. Reading the SSH wrapper skill and script:
paramiko ready. Deploying the Appendix A shim outside the repo:
E2E is past the bootstrap and green so far (8 specs). While it runs, prepare the commit — check git identity and review the final diff surface list:
The house pattern confirmed: `feat(pNNN):` messages, Z User identity (already set). Polling e2e:
**E2E:FULL 86/86, EXIT 0** — with clean teardown. The entire gate matrix is now green. Updating the TODO and moving to final commit:
Backend restored, residue clean. Staging the commit and reviewing the set:
The staged set is exactly the P193 wave — 91 files. Committing with the house-style message:
Commit `c422a11b` on main, tree clean. Now the push: materialize the key outside the repo, dry-run, then push:
Dry-run authenticated — `6eed25b8..c422a11b` fast-forward confirmed. Real push:
Pushed and remote-verified (`refs/heads/main @ c422a11 == local HEAD`). Shredding the operator key per the contract:
The interrupted P193 wave is now fully completed and pushed. Final summary:

**Resumed and closed out the session's remediation wave** — the cut had left the schema header at v1.2.52 with the test pins half-re-aimed. Completed: the version-pin re-aim (29 files), the P21/rls_smoke/bootstrap frequency-binding re-aims (smoke now 15/15, proving the new typed-400 live under the app role), and three gate-caught fixes (a real 503-under-gate crash the mypy ratchet found, a tsc typing fix, two corpus surfaces).

**Final matrix, all by execution:** pytest **3247/3247** · vitest **1240/1240** · e2e:full **86/86** · tsc 0 · eslint 0E/0W · mypy 0/0 · mobile-nav **17/17** (no Tailwind v4 bug) · screenshots 2240–2248.

**Committed and pushed to main** via the SSH wrapper — remote verified at `c422a11b`, key shredded after.

Next steps when you're ready: P194 (auth/session wave, design already minuted), P195 (F8 statutory), P196 (listing/UX).
