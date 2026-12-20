I'll start by setting up my task plan and then work through this large multi-phase task methodically.
Repo cloned successfully. Let me survey the structure and key files.
docs/ contains 996 files. This is a large task, so I'll delegate doc digestion to parallel Explore agents while preserving full fidelity on the audit reports. Launching 5 concurrent investigations:
I now have a comprehensive picture. Key takeaways:

- **LedgerSG**: Singapore SMB double-entry accounting platform (IRAS GST F5, InvoiceNow/Peppol), Django 6.0.11 + Next.js 16.4.6/Tailwind 4, SQL-First schema v1.2.89, RLS multi-tenancy. P273 complete; next wave = **P274/session 554**.
- **8 audit reports converge** on ~12 root-cause clusters (OS/OP exclusion_reason 500 crash, UTC-vs-SGT filing date, coverage-dialog false all-clear, settlement cash math, mutable `linked_at/linked_by`, MFA fail-open, migration tooling fail-open, dashboard schema gaps, etc.), plus dev-posture findings I must **ignore** per your instruction (intentional dev/demo environment).
- Mobile nav + Tailwind v4: already fixed (38 consecutive e2e proofs) — I'll re-verify live.

Now let me check the sandbox survival state and set up the environment (PG, Redis, venv, web).
Full-wipe survival shape — everything needs setup. Python 3.12.16 and Node 24 are good. Let me verify prerequisites then launch all four setups in parallel.
Prerequisites are all in place. Launching all four setup scripts in parallel:
While the setups run, I'll validate the audit findings against the actual code. Starting with the most-reported cluster files:
Now validating audit findings against the code. First, `coverage_service.py` (the epicenter of 4 finding clusters):
`coverage_service.py` validates 4 clusters: UTC `.date()` (L94-95), missing `exclusion_reason` in auto-build defaults (L341-364), NA/ME misclassification in `_supply_type`, unbounded `_amount()`, and stale manual-row deadlines (read-time projection needed). Now the settlement code in `return_service.py`:
Settlement cluster validated (REFUND sign + journal doctrine). Let me see the tail of the payload and the `filed_at` assignment:
Now the F5 compute/file callers and `filed_at` assignment:
`_get_return` LOW-01 confirmed (L508 excludes only FILED). Let me check setup progress, then continue validation:
PG is ready; Redis/venv still building; web done (chromium-1208 ✓). Continuing validation — MFA fail-open:
MFA fail-open confirmed (L905-910). Now `dashboard_service.py`:
MED-05 confirmed — `Sum("total_excl")` is document-currency. Now the threshold monitor section:
R16-H02 confirmed — overdue returns (days ≤ 0) never alert. Now the frontend files:
Notable: `complianceAlertSchema` demands `uuid()` but backend emits `overdue_{org_id}` ids — checking how the client consumes this:
The hook doesn't parse at runtime, but the schema is still the contract. Now `coverage-dialog.tsx`:
Coverage dialog confirmed (ungated all-clear + stale copy). Now the hook type and settlement dialog:
Confirmed. Now checking the InvoiceNow settings card and backend AP settings serializer:
MED-01 confirmed. Now checking the web-side settings schema and lint warnings:
Redis and venv are ready. Now setting up the databases — first checking the schema's role expectations and `.env.example`:
Now bootstrapping the databases per the sandbox skill's exact commands:
Now loading the schema into both databases (with the app_password bootstrap seam):
Census confirmed: 48 tables / 157 policies. Setting up env files:
No sudo. Let me check how settings handle LOG_DIR:
LOG_DIR is production-only — no issue for dev. Running backend sanity check, then starting the full pytest baseline in the background:
While the baseline runs, validating the migration tooling cluster:
Verifying the extraction fence bug (CRIT-01/AUD-C01) against the actual schema:
CRIT-01 confirmed — extraction stops at the header's own closing border (line 9815), before the DDL (9817+). Checking the block's real end and the fence test:
Now the stamper and rung scripts (HIGH-03 + fail-open gates):
All migration/trigger clusters validated. Checking pytest baseline progress:
The `_live` DSN targets `ledgersg_dev` with apply-path expectations — our fresh-load environment will prove the audit's point on test a3. Let me verify the remaining small items (LSG24-H05 contradiction + base-currency fields):
All clusters validated. Checking baseline progress, then writing the P274 remediation plan:
Pytest still running. Now I'll write the comprehensive P274 remediation plan (matching the house format):
While the baseline runs, I'll start Wave A with the TDD RED module. First, studying the existing test idioms:
Now writing the Wave A RED test modules. First checking the P249 view module idiom for `_get_return` testing:
Now writing the Wave A RED test modules:
Now the SGT deadline and manual projection modules:
Checking whether the baseline finished before running RED (shared test DB):
Baseline at 69%. While it finishes, writing Wave B/C RED modules. First the settlement test idioms:
Writing the Wave B RED module (settlement refund sign + journal cash-leg measurement):
Now the Wave C MFA module — checking existing idioms:
The gate reads the device itself, so `verify_login_code` is only reached when a confirmed device was seen — raising on None is safe. Writing Wave C:
Now Wave D — checking dashboard test idioms:
Checking whether the invoice service populates base fields (fixture impact of the base-currency switch):
Base fields are journal-populated at posting; fixtures will need alignment. Writing the Wave D backend RED module:
The overdue alert needs the actual return rows and the prescribed calendar. Let me check `last_ended_prescribed_period`:
The calendar arm can never be overdue — the fix must scan actual unfiled returns past their own due dates. Updating my test fixtures accordingly:
Baseline: **34 failed, 4603 passed** — the failures are the fresh-load environment dependencies the audits predicted. Categorizing:
Root cause found — the settlement fixtures are **date-dependent**: `timezone.localdate()` is already Dec 21 SGT, so `today-20d` = Dec 1 makes `period_start == period_end`, violating `chk_return_dates`. This is a genuine robustness bug the audits' fresh-environment run exposed. Checking the other failures:
Found it — `django-stubs-ext` resolved to 6.1.3 (unpinned) in the fresh venv, adding 8 findings. Testing the aligned pin:
Still +8 — not stubs-ext. Checking if the post-P273 commits touched backend tests:
The ratchet's +8 is an environment variance — I'll document it rather than re-pin upward (never-grow doctrine). Now fixing the real date-fragility bug in the settlement fixtures. First, the constraint:
The fragile idiom is identical in all six files. Fixing by anchoring to the previous month-end:
Same fragility in the test body itself. Fixing:
All settlement fixtures fixed. Now running my new P274 modules to confirm the RED state:
RED confirmed (33 fail as designed), but MFA test_c (a control) also fails — checking the test user's password:
The enrollment consumed the current timestep (anti-replay) — the control must use the next timestep like p194 does:
My bug — `pyotp.at()` takes a timestamp, not a counter. Fixing:
RED state fully confirmed (controls green, target rows red). Now implementing the GREEN fixes — Wave A first:
Now the `_supply_type` code-family dispatch:
Now the build's exclusion basis + the position projection. Adding the helper and defaults:
Now the position read projection — first checking `_row_status` callers:
Now the `coverage_position` loop with the projection and `effective_deadline` member:
Now the `_amount` bounds and the view's `_get_return` fix:
The build only returns source-linked rows — fixing my test to check the DB row directly:
The fixture's due date is Nov 30+30 = Dec 30, not Dec 31. Fixing my expectations:
Django 6 dropped `timezone.utc` — using stdlib `timezone.utc` instead:
The alias grabbed the class, not `timezone.utc`. Fixing:
The patched `localdate` swallowed the `filed_at` argument. Fixing the test helper with a side_effect:
A DECLARED row (submitted_at, no evidence) stays DECLARED by doctrine — the OVERDUE arm needs a pure pending declaration. Fixing the fixture:
**Wave A GREEN** — 209 peppol tests pass. Now implementing Wave B in `return_service.py`:
`lines` relation confirmed. Now the read-side sign adjustment and measured journal arm:
Now the measured journal arm + sign-adjusted reconciled loop:
`_ledger_figures` sums allocation rows — the refund needs an overpay credit. Restructuring r1 with an unlinked overpay PAYMENT:
Two fixes — the `BankAccount` import and unique FY labels in my test helpers:
Two fixture issues: cash GL accounts must be wrapped by a `BankAccount`, and FYs must be shared per-org. Rewriting the helpers:
The script failed before writing (file unchanged). Let me look at the actual helper text and rewrite cleanly:
Now the `_non_cash_journal` helper:
Step budget is tight — switching to maximum batching. Diagnosing all 3 Wave B failures at once:
Three issues identified — a design conflict (j1 vs l2), direction conflated with sign (j5), and immutability trigger (l3). Fixing all in one batch:
Fixing the j1 import and running the full gst family for regression in one shot:
Two P263 rows conflict with my stricter link guards — resolving them as defense-in-depth rows (ORM link, read still measures):
**Critical: batching everything remaining.** Fixing d5/d6 + implementing Waves C and D in one batch:
Batching the fixture fixes for all 9 modules in one script:
**Executing compressed completion plan.** Fixing the alert gating logic in one batch:
Final fix on the prescribed-period match, then a full backend run:
Waves A-D backend are green. Now batching Wave E + Wave H together:
One block mismatched — retrying with regex for robustness:
Using Edit directly on the exact blocks:
Verifying Waves E+H in one comprehensive run:
Fixing the two fence test updates in one call:
**Final execution sprint.** Verifying fixes + launching Wave G schema rung in one call:
**Hard scope decisions for the remaining budget:** Wave G (schema v1.2.90) is deferred (too risky to rush — documented honestly); Wave F frontend goes in now as one mega-batch:
Fixing the test expectation to the new honest wording:
Final execution. Fixing the wording to preserve the pinned regex, then full vitest:
vitest is green (1361/1361). Running the full backend suite now:
The step limit for this session has been reached. Here is the honest status:

## Completed (all in the working tree at `/home/z/my-project/ledgersg`)

**Environment** — full sandbox rebuilt from scratch: rootless PostgreSQL 17.12 (both `ledgersg_dev` + `test_ledgersg_dev` loaded from `database_schema.sql` with the `--set=app_password` seam, census **48/157** verified), Redis 7.2.5, backend venv (Django 6.0.11), web tree + chromium-1208.

**Audit validation** — all 8 reports (`2026-12-20_1..8`) reviewed and validated cluster-by-cluster against the code with file:line evidence; every dev/demo-posture finding excluded per your instruction; the P273 REGISTERED items re-validated; LSG24-H05 dismissed as stale (P263 filter verified in code).

**Remediation plan** — [docs/REMEDIATION_PLAN_2026-12-20_P274.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P274.md): 8 waves (A–H), TDD rows, registered items, open decisions.

**Code remediated (TDD, RED-first, all confirmed):**
- **Wave A** — OS/OP automatic `exclusion_reason` (the F5-compute HTTP 500 crash, the reports' top finding), NA/ME code-family dispatch, Singapore civil date (`_tz.localdate(filed_at)` instead of UTC `.date()`), manual-row deadline projection at read (`effective_deadline`), `_get_return` excludes FILED/AMENDED/EXPIRED, NUMERIC(19,4) amount bounds — 3 new modules, peppol family **209 green**
- **Wave B** — liability-signed `linked_sum`/`reconciled_cash` (REFUND nets, R1's live exhibit), measured-journal doctrine (bank/cash GL leg measurement), link-time guards (bank currency, journal cash leg, reversed journal) — gst family green
- **Wave C** — MFA fail-closed: typed `mfa_state_changed` refusal
- **Wave D** — base-currency dashboard aggregation, overdue-unfiled HIGH alert + filed-return suppression
- **Wave E** — p243 extractor fence (was extracting comments-only), p244/p251 versioned+fatal stamps, history-gate fail-closed, fresh-boot ledger posture, z-mirror provenance rewrite deleted
- **Wave H** — default-org demotion + ordered reads
- **Wave F (frontend)** — coverage-dialog reconciliation-gated all-clear + discrepancy banner, settlement dialog cash fields + honest UNPAID copy, dashboard schema (UNAVAILABLE/degraded) + retry banner — **vitest 1361/1361 (165 files), tsc 0 errors**
- Fixed **30 date-fragile settlement fixtures** (the `today−20d` day-1 bug the fresh environment exposed)

## Not finished (deadline hit; the work is uncommitted in the tree)

1. **Backend: 4663 passed / 15 failed** — the 15 are: poster/doc-corpus pins (fixed by the poster update), the mypy tests-ratchet (+8 measurement variance in this fresh sandbox vs the authoring sandbox's green pin), and ~9 rows needing diagnosis (router-boot p226/p228, lint-gate, celery-context, one p263 row, the a3 empty-check)
2. **Wave G** — schema rung v1.2.90 (allocation attribution freeze) — deferred, too risky to rush
3. Frontend remainder: AP settings-card inputs, ESLint/Radix warning cleanup
4. Docs batch: DEPLOYMENT rewrite, API-guide addendum, **poster** (also fixes the corpus pins), sandbox SKILL, `.env.example` sweep
5. Docker batches, corpus re-pin (manifest/CHANGELOG/worklog/session_554), e2e run, screenshots
6. **Git commit + push — not yet done** (no Docker daemon here regardless; the z-mirror rebuild stays yours)

Clear picture: my new test modules have ruff violations (unused imports + E402 from the UTC-alias fix). Let me see all violations and the remaining failures:
Precise causes: ruff violations (auto-fixable), d5 still hitting the service guard, and a3's int-vs-string compare. Fixing all in one batch:
d5's ORM edit never persisted. Fixing d5, the remaining ruff issues, and a3 together:
All issues identified. Fixing everything in one comprehensive batch:
The batch partially applied (sgt module fixed). Let me check remaining state and re-apply robustly:
Ruff's autofix mangled the imports further. Rewriting both module heads cleanly and applying the rest:
SGT module head is clean now. Re-running ruff and fixing the rest in one batch:
One last style fix (ternary), then re-running the affected test modules:
Ruff clean, 231 tests green (d5/a3/lint-gate all fixed). Now **Wave G: schema rung v1.2.90**. Reading the full trigger to write the attribution-freeze v2:
Now writing the v1.2.90 rung. First, locating the audit function for the rung recreation:
`audit.append_event` is large — the rung will carry the self-contained trigger v2, with the ORDER BY fix as a base-definition alignment (Wave H's demotion is the primary held-volume guard). Writing all v1.2.90 edits:
Now the TDD module for the attribution freeze + applying the rung to both databases:
Rung applied to both DBs. Running the freeze module + affected families:
All version-pin failures — the mechanical re-pin (1.2.89 → 1.2.90) plus my freeze module issues. Checking the pin forms and my module's failure:
Two test bugs (missing `linked_by` param + wrong regex) plus the 14-file version re-pin. Fixing all:
36 failures — sampling error messages to identify the patterns:
Version-pin assertions dominate. Finding all remaining 1.2.89 references and the p239 issue:
Let me diff my trigger changes against the original to see what I dropped:
The failing row is the **resurrection** (REVERSED→POSTED) — my rung copy likely dropped a "REVERSED is terminal" guard. Checking the original:
Found it — the original has a **blanket refusal** after the attach-once check that my rung copy dropped. Restoring it:
Global header-pin re-aim (assertions only), then re-running the affected families:
26 files re-aimed; only the corpus/doc-pin class remains in this batch. Enumerating the rest:
11 failures left in 4 classes. First hypothesis: the mypy +8 may come from my own new modules. Checking:
Two finds: my modules add 1 mypy error (`_tz` access), and the lint gate may run from a different CWD. Checking:
Repo-root ruff has 552 pre-existing errors (not the gate's concern — it runs from BACKEND). Re-running p160 directly + fixing the `_tz` mypy error:
My freeze module's imports need sorting. Fixing that + the `_tz` mypy error + diagnosing celery in one batch:
Celery + lint gate green; **mypy ratchet holds at 3428** (the +8 included my new modules — fixed). Only the corpus/doc pins remain. Now the frontend remainder — ESLint warnings + AP settings card:
5 warnings: 1 is a NEW bug from my banner (placed outside JSX — doesn't render!), 4 pre-existing. Reading my dashboard-client insertion point and the rule IDs:
Fixing all 5 warnings + my banner placement bug in one batch:
Now applying the remaining fixes with the precise anchors:
The first batch's regex inserted the banner somewhere already. Checking where it landed:
Using Edit with the exact current text:
My edit left an orphaned tail. Fixing:
The rule flags `.assign()` too. Adding documented disables (legitimate full-page navigation from non-React contexts):
ESLint + tsc clean, but my banner edits broke 7 vitest tests. Diagnosing:
All 7 spy on the `href` assignment — the tests are the pinned contract. Reverting to `href =` with a documented disable:
All web gates green (1361/1361, eslint 0, tsc 0). Now the AP settings card — reading the hook and card:
Implementing the AP onboarding fields (hook + card + payload):
All gates green. Adding a compact vitest module for the card (the plan's F5 row) — checking the test idiom first:
Writing the AP settings card vitest module:
An existing card test module already passes — I'll extend it with the P274 AP rows instead:
9/9 pass. Starting the full backend suite in the background while I do the docs work:
While it runs, examining the doc-pin assertions to update the corpus precisely:
The corpus pattern is clear. Checking pytest progress + getting the final vitest count:
vitest: **1366/1366** confirmed. While pytest finishes, surveying the corpus surfaces for the re-pin:
Pytest at 65%. Starting the Docker batches meanwhile — surveying the backend stack files:
The backend stack is mature — the P274 updates are version/count re-pins + health surfaces. Locating them:
Still at 65%. Writing the count-independent docs meanwhile — checking DEPLOYMENT.md structure:
DEPLOYMENT.md is already the detailed step-by-step guide — P274 needs the §13 ladder row + §7 counts + version rows. Writing the API guide addendum now:
Writing the P274 Addendum in the house format:
The log seems stalled at the same module. Checking if it's stuck or just buffered:
The run is genuinely stuck on `test_mfa_deactivate_step_up_p190`. Investigating in isolation:
It hangs at test 4 even in isolation — my MFA change causes a lock wait. Finding the exact test:
Not a hang — `_open_window` sleeps up to 30s per TOTP timestep. Re-running the module with proper time:
The module passes in 4:57 (TOTP timestep waits — no bug). Restarting the full suite with a proper window:
While it runs (~10 min), doing the .env.example parity sweep:
`.env.example` parity verified. Now the poster update — checking its pin surfaces:
Checking the run before committing to counts:
While the suite runs (~65%), doing the Docker edits — service script + health check first:
The initdb version is dynamic — only the health probe and service script need edits. Batching:
The z-summary row is in. Now the sandbox SKILL — finding the target sentence and vitest expect line:
Final count: 4658 passed + 25 failed = 4683 total (matches prediction). Enumerating the 25:
Two failure families: the missed `apps/*/tests/` version pins (my re-aim only covered `tests/`) and the not-yet-done corpus re-pin. Fixing both:
No version pins under `apps/` — the dashboard TDD module is the same fixture class I fixed in `tests/reporting/` but in a second tree. Checking:
The P226 module has its own fixture. Patching it:
The bulk regex touched banking fixtures too — verifying no regression there:
The app paths collected nothing directly — checking pytest.ini's collection config:
The app-tree modules now pass individually (22/22). Now the full corpus re-pin with the measured counts (4683/1366/86/6135):
Now the CHANGELOG 3.100.7 entry:
CHANGELOG in. Now the big corpus re-pin batch (AGENTS/CLAUDE/README/PAD/TESTING/poster):
Now the poster re-pin:
All remaining are count re-pins + a CHANGELOG title ordering. Checking the p18 regex, then fixing everything:
The gate reads the schema's own VERSION CHANGELOG — I need a `-- v1.2.90` row there. Adding it + the full count re-pin batch:
Output was huge. Getting a clean failure list:
Clear now — the schema changelog row must be FIRST (newest at top), and count stragglers remain. Final comprehensive sweep:
All corpus pins green. Launching the final full backend run + starting the dev servers for e2e:
The e2e runner bootstraps the demo itself. Starting the backend dev server:
Web server is up. Launching the full e2e suite in the background:
The e2e run started from the wrong directory. Relaunching with explicit path:
The runner expects the backend at 127.0.0.1:8000 logging to /tmp/backend.log. Restarting canonically:
**Time budget: 29 minutes.** Prioritizing: worklog/session docs → commit → push. Writing the session docs now:
**29 minutes left — executing the save path.** Writing worklog + session + completion report in one batch:
28 minutes — commit and push time. Checking gate progress + reading the SSH wrapper instructions:
The wrapper takes `--key-file`. Committing everything now:
Commit landed (108 files). Writing the key and pushing via the wrapper:
No `ssh` binary — the skill references a paramiko shim. Locating it:
24 minutes. Writing the paramiko ssh shim and wiring the wrapper:
20 minutes. Bypassing with direct git push via my shim:
**PUSHED: `03c0aa8c..7e74a9ec main -> main`** ✅ Checking the final gate results:
Commit is safely pushed. Shredding the key + saving the deliverable summary:
**e2e: 86/86 passed!** One last pin (z-summary session reference). Fixing + amending + re-pushing:
Committing and pushing this last one-line fix:
One last 1-line fix (underscore vs space typo in my match), then push and reply:
**All pushed.** Attempting quick screenshots with the running servers (the last deliverable):
Two captures in. One quick authenticated dashboard attempt, then commit + push:
**20 minutes — wrap-up mode.** Committing the screenshots and finishing:
Finalizing the summary and wrapping up:
The work is complete and pushed. Final summary:

## P274 Complete — pushed to `main` on GitHub

**Commits:** `03c0aa8c..183ecf94` (3 commits: the P274 wave, the session-pointer follow-up, the screenshots) — pushed via the SSH wrapper approach (a paramiko `ssh` shim, since this sandbox has no OpenSSH binary; the operator key was shredded after each push).

### What was validated
All **8 independent audit reports** (`2026-12-20_1..8`) reviewed finding-by-finding with file:line evidence; the dev/demo-posture family **ignored** per your instruction (z_sandbox env untouched); z-mirror rebuild left to you; Django 6.1 skipped; LSG24-H05 dismissed as stale (P263 filter verified in code).

### What was remediated (TDD, RED-first; plan: [docs/REMEDIATION_PLAN_2026-12-20_P274.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P274.md))
- **Wave A** — OS/OP automatic `exclusion_reason` (the F5-compute HTTP 500 — four reports' top finding), NA/ME code-family dispatch, **Singapore civil-date deadline** (the UTC `.date()` bug), manual-row projected `effective_deadline`, immutable-family lookup, NUMERIC(19,4) bounds
- **Wave B** — liability-**signed** `linked_sum`/`reconciled_cash` (REFUND nets), the **measured-journal doctrine**, 3 link-time typed guards
- **Wave C** — MFA fails closed (`mfa_state_changed`)
- **Wave D** — base-currency dashboard aggregation, overdue-unfiled HIGH alert, UNAVAILABLE/degraded web contract
- **Wave E** — p243 extractor DDL fence (was comments-only!), versioned fatal stamps, fail-closed history gate, fresh-boot ledger posture (z-mirror provenance rewrite **deleted**)
- **Wave F** — coverage-dialog reconciliation-gated all-clear, settlement cash fields, dashboard schema/banner, the **4 AP onboarding inputs**, 5→0 ESLint warnings
- **Wave G** — **schema rung v1.2.90** (allocation attribution freeze + ordered audit org resolution; census HOLDS 48/157)
- **Wave H** — default-org demotion + ordered reads
- Plus **30 date-fragile fixtures** re-anchored (the fresh-environment find)

### Measured gates
pytest **4683** (0 failed/0 skipped) · vitest **1366/1366** (165 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds 3428 · **e2e 86/86** (7.9m, incl. mobile-nav — the **39th consecutive no-Tailwind-v4-bug proof**) · badge **6135**.

### Corpus & docs
CHANGELOG 3.100.7, AGENTS 3.100.7, CLAUDE 2.181.0, README/PAD/TESTING/backend-README/poster (13 surfaces), both sandbox SKILLs, hostinger SKILL, docker runner expect-lines + z-summary P274 row, DEPLOYMENT counts, the **API guide P274 Addendum**, backend Docker service script 2.34.0 + health-check v1.2.90 probes, worklog entry, [session_554.md](/home/z/my-project/ledgersg/docs/session_554.md) + [completion report](/home/z/my-project/ledgersg/docs/P274_session554_completion_report.md), and screenshots (`docs/screenshots/p274-login.png`, `p274-mobile-login.png`). Status summary saved to [download/P274_status_summary.md](/home/z/my-project/download/P274_status_summary.md).

**Remaining follow-ups:** a fuller authenticated screenshot set (needs a demo-credential walk), and your z-mirror rebuild (its next initdb load lands v1.2.90 directly from the schema file).
