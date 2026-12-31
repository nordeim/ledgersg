Starting the P338 wave. First, refreshing the workspace and establishing the exact state — whether `docs/session_680.md` or new audit reports have landed on the remote, and where local `main` stands after the P337 push.
The remote moved by one commit — the owner's session-log update, presumably `docs/session_680.md`. Pulling and reading it in full before planning the wave.
`session_680.md` is the saved transcript of my own P337 close-out, so the state is exactly as I left it: P337 is pushed (`a2e1d1bc`), no new audit reports have landed, and the open register is the one recorded in `docs/session_679.md` — the derived manifest figure, five no-rung robustness items, the rung-dependent items (C3/C4/I6), and the product/daemon-bound items.

P338 plan: a fresh audit of the P337 changes themselves (they were fixed but never audited as a whole), the mobile-nav re-verification with new screenshots, the no-rung register items fixed test-first, then one complete suite run on the final tree to give the manifest an observed figure for once. Launching the two audit agents now.
No Docker daemon, so the live-boot item stays registered. Launching the two audits.
Both audits are running. Writing the P338 plan (in scratch until close-out, so the repo's "latest plan" corpus pins don't flip mid-wave).
While the audits run, the one read-only check that touches no agent's scope: D1, the `.env.example` drift check (the same probe as P337's).
D1 is clean — zero drift on both env examples. Pre-reading the five Wave C fix sites so the fix briefs are precise while the audits run.
Both sites read. Now the lint walk, the restore script's quarantine handling, and the compactor's URL derivation.
All five Wave C sites are understood (the banking refusal's `hint` key, the journal validation report's `valid` contract, the lint's walk, the restore re-run's orphaned quarantine pair, and the compactor's missing TLS flag). Waiting for the two audit reports before launching the fix wave.
The web audit has captured its eight `p338_` screenshots; both audits are still analysing. Status: the P338 plan is drafted, the env-example drift check is clean, the five register fix sites are pre-read, and the fix wave launches as soon as the audits report.
The backend audit is in: **Critical 0 / High 0 / Medium 0 / Low 1 / Informational 2** — all four P337 changes verify correct, with no security regression, and it incidentally verified the manifest's 5972 figure by collection. Three validated items: the pay-seam swallow depends on an ORM-internal rollback mechanism (the canonical handler-outside-atomic shape is behavior-identical and strictly more robust), and two prose defects in the rung header/applier docstring. Waiting for the web audit, then launching the fix wave.
The web audit is still running (its scope doesn't overlap the backend), so launching the backend fix agent now with the audit's three validated findings plus the four no-rung register items.
The backend fix agent is running (seven fixes: the pay-seam canonical shape, the two rung prose defects, the two envelopes, the TLS URL shape, the lint walk, the restore re-run). Waiting for it and the web audit.
The web audit is in: the mobile navigation works at every viewport (19/19 Playwright, all live checks pass, the P337 fixes verified with measurements) — no Tailwind v4 bug. It diagnosed the flaky vitest row precisely (a wall-clock coin flip inside `user.click`'s await chain, with an instrumented proof and a frame-relative fix) and found one over-pinned test index. I'll apply the three web fixes myself now — they're in `apps/web`, outside the backend fix agent's scope.
Reading the rest of the flaky test row before editing it.
The audit's literal suggestion (`attempts[0] < 2`) would be vacuous — the refusal window anchors at the first attempt, so the first delta is always 0. The non-vacuous form of the same fact: at least one attempt was refused (the component really did request focus into the hidden drawer), which also catches a hypothetical "wait until visible" regression. Applying that, the index over-pin fix, and the segment-boundary fix.
Applying the three web fixes.
All 24 rows pass. Now proving the flake fix holds under load — the audit reproduced the failure beside a running `tsc`, so running the file under the same contention, repeatedly, plus the type and lint gates.
The flake fix is proven: three consecutive runs under `tsc` contention all pass (the audit's box saw 20/20 solo failures before), and the type and lint gates are clean. Waiting on the backend fix agent.
All seven backend fixes are complete (RED→GREEN→mutation each; the ten touched families 161 passed; both ruff gates and the 3425 ratchet clean), and my three web fixes are proven. Now the close-out: first the count-independent documentation (the CHANGELOG entry with the version cells, the plan into `docs/`, the poster/summary wave labels, the session log), then the complete suite run on the final tree.
The count-independent documentation is in place. Starting the complete backend suite (run 1) and preparing the re-pin scripts for P338 while it runs.
The hand-finish script shows no P338 mentions — checking whether it needs wave constants at all or works purely on figures.
Something's off — the hand-finish script still shows P337 defaults after the re-aim pass. Checking directly.
The write no-op'd for a reason I can't see — rather than theorize, applying the re-aim again with precise edits and verifying by reading back. First the script's constants.
The re-aim took this time (the remaining P337 mentions are historical narrative in the docstring). Checking the suite's progress.
Run 1 finished badly: 17 failed, 5785 passed, **246 errors** — a structural break, not ordinary failures. Examining the error class before anything else.
The error class is a single structural break: `django_content_type` has a NOT NULL `name` column receiving NULL — a damaged content-types table, not 246 independent defects. Tracing where it started and who inserts that shape.
The live `test_ledgersg_dev.django_content_type` is **empty** with a legacy `name NOT NULL` column — a damaged shared test database (the audit agent's disclosed incident: its probe recreated the DB and its repair was incomplete), not 246 code defects. Confirming against the installed Django model and one full traceback, then repairing per the repo's recipe.
The traceback is decisive: pytest-django's `create_test_db` → migrate → post_migrate inserts content types, and the shared test DB's `django_content_type` carries a legacy `name NOT NULL` column Django 6 doesn't fill — the audit agent's incident repair loaded the schema file into the empty test DB, producing the legacy shape. Comparing against the healthy dev database and the schema file's definition.
The picture is complete: the audit agent's crashed probe left an interrupted Django migrate behind — a 0001-shaped `django_content_type` (with the legacy `name` column) — and its schema-file repair silently skipped it (`CREATE TABLE IF NOT EXISTS`). The dev DB and the schema file carry the healthy shape. Comparing the full framework table set between the two databases to decide the repair's scope.
Only `django_content_type` differs structurally, but `django_migrations` also has just 1 row (dev has 51) — the interrupted migrate left the test DB genuinely inconsistent, so the honest repair is a full documented rebuild, not a surgical patch. Reading the repo's own test-DB recipe (`02-test-db.sh` and the dev-sandbox skill's step) to rebuild it exactly.
The skill documents this exact failure mode (line 355: never let anything migrate the test DB — it leaves `django_content_type` in Django's native shape). Reading the doctrine around it and checking whether the schema file pre-records the migration rows.
The skill documents the exact repair: drop the stray table and force-reload the schema (§4). Reading §4's procedure and the hand-written migration seeds.
The doctrine is unambiguous and the healthy shape is the schema file's §15c (Django never creates these tables — `MIGRATE = False`). The repair per the skill: drop the stray table and reload. The cleanest form is dropping and rebuilding the whole test database from the schema file (the exact path `02-test-db.sh` uses on first boot). Executing it now.
The database is rebuilt in the proven healthy shape (the 3-column §15c table, the rung ledger seeded, the fresh load clean). Running the smoke set — the census gate, the poison family, and three files from the error list — before committing to the full re-run.
The rebuild is verified — 49 passed across the census gate and the previously-erroring families. Running the complete suite again (run 2) and measuring the web gates in parallel.
Web side: vitest 1554 tests / 195 files, all passed (the P338 segment-boundary row added), TypeScript clean. Waiting for the lint/Playwright figures and the backend suite.
Run 2 on the repaired database: **5986 passed, 2 failed** — the 246 errors are gone. Identifying the two failures.
Two small residue failures: the z-summary session pointer (the pin's "latest session log" logic) and the API-guide route pin flagging the two paths my new entry documents. Checking the pin's logic and the real routes.
The session-pointer failure closes with the manifest re-pin (the manifest still says `session_679`; the summary now says `session_681`). The route pin needs a closer look — both routes exist in the urlconf. Reading the pin's extraction logic.
The extractor and matcher are clear — both my documented paths should match registered wildcards. Checking empirically what the registry holds for these two route families.
The pin caught a real error in my own entry — I documented the two paths without their url prefixes. The real routes are `/api/v1/{org_id}/banking/payments/` and `/api/v1/{org_id}/journal-entries/entries/validate/`. Correcting the entry.
Both run-2 failures are closed (the route pin fixed at source — it caught a real path error in my entry; the session pointer closes with the re-pin). Final measured counts: backend 5988, web 1554/195, e2e 94, mypy 3425. Running the corpus re-pin with both scripts.
The same residue class as last wave — the scripts don't cover every surface. Pulling all 12 expected literals in one pass.
The PAD pin fails because my description constant introduced nested parentheses into the header (the pin's regex stops at the first `)`). Fixing the description and all remaining surfaces in one pass.
The pin's regex requires a colon after the closing parenthesis — my rewritten header lost it. Adding it.
The corpus family is fully green (105 passed). Now the final verification: the complete suite (run 3) on the exact final tree — the run that should be 100% green, closing the honesty note permanently. Writing the wave documents while it runs.
The documents are written — but the session log's run-3 figure is written ahead of the observation, so it must be verified before anything is committed. Waiting for run 3 and checking the manifest's re-pinned state.
Run 3 exploded mid-run (1418 errors) after run 2 was nearly clean on the same database — something damaged the database *during* the run. Examining the error class.
PostgreSQL itself went down mid-run ("connection refused" from the 56% mark) — an infrastructure failure, not a test failure. Checking the server's state and logs.
The log's smoking gun: "received smart shutdown request" at 13:23:48 — exactly 6 hours after the server's 07:23:46 start. The sandbox's 6-hour process reaper killed the postmaster mid-run; this is infrastructure, not the tree. Restarting PostgreSQL via the repo's own method and verifying the databases.
The data directory path is wrong — reading the setup script for the real location, and checking whether the dev daemons also died.
PostgreSQL is back with both databases intact (the healthy table shape, the rung ledger). Checking Redis and the API daemon before the re-run — the same reaper may have taken them.
Redis is up; the API daemon is down but no backend test needs it. Re-running the complete suite (run 3, take two) on the restarted server.
While the suite runs, restarting the API daemon so the environment is whole again.
The web daemon also died with the reaper. Restarting it and waiting for the suite.
**5988 passed, 0 failed, 0 skipped — exit 0.** The complete suite is 100% green on the exact final tree, matching the manifest exactly: the figure is now observed, not derived. Recording the reaper incident honestly, then committing and pushing.
The commit landed but the session-log update's anchor missed. Fixing the note properly and amending the local commit.
The wave is committed (`2b280a0a`, clean tree). Pushing through the SSH wrapper with the same key-handling discipline as before.
`main` is pushed and verified: `origin/main` = `2b280a0a` = local `HEAD`, confirmed by a direct read of the remote ref; the key existed only as a 0600 `/tmp` file and was overwritten and removed. Delivering the wave documents.
The P338 wave is complete and pushed: `origin/main` sits at `2b280a0a`, verified by reading the remote ref after the push. The push went through the repo's SSH wrapper with the paramiko shim; the key lived only in a 0600 `/tmp` file, overwritten with random bytes and removed afterwards.

## What this wave did

**The fresh audit of the P337 code** (its fix wave had never been reviewed as a whole):
- Backend: **Critical 0 / High 0 / Medium 0 / Low 1 / Informational 2**. All four P337 changes verified correct, no security regression — the auditor explicitly ruled out a cross-user logout vector and confirmed the passkey-revival reset is not a lockout bypass (it needs the password re-auth, the `factor_add` step-up and a fresh attestation). It also verified the manifest's 5972 figure by collection as a side effect.
- Web/Docker: the mobile navigation re-verified live — **Playwright mobile-nav 19/19**, the eight-viewport probe passes every check, the P337 fixes re-measured (the alert cards' text/action intersection is 0px at 375 and 768; the Dashboard marker and close control verified), **no Tailwind v4 bug**. Eight new screenshots under `docs/screenshots/p338_*`.

**Fixed from the audit, test-first with mutation checks:** the pay seam's suppression restructured to the canonical handler-outside-atomic shape (a raw-SQL RED row reproduced the audit's exact 500 — the old shape's clean exit silently depended on a Django-internal rollback mechanism); the rung header's `(f)` prose scoped to the whole-file load; the applier docstring's census sentence.

**The no-rung register closed:** the banking and journal error bodies typed (journal additively — `valid` stays; nothing read the plain string); the compactor's `rediss://` TLS shape; the atomic lint now reads return-creates and comprehension writes (the live tree stays 47 modules clean); the restore script's preflight discovers orphaned quarantine databases and aborts fail-closed.

**The flaky vitest row fixed:** the P336/E1 drawer-focus row was a wall-clock coin flip (the audit proved it with instrumentation — 20/20 solo failures on a loaded box); it now counts the refusal at attempt time and passed 3× consecutively under deliberate CPU contention. Also: the close-control test's exact-index over-pin dropped, and the route prefix match given a segment boundary.

## Two incidents this wave, both resolved and recorded

1. **The shared test database was damaged** (246 errors in run 1): the backend audit's disclosed probe incident left a stray Django-native `django_content_type` that the schema-file repair's `IF NOT EXISTS` silently skipped — a failure mode the dev-sandbox skill documents verbatim. The database was dropped and rebuilt from the schema file (02-test-db.sh's own first-boot path), verified before re-running. The dev database was never touched.
2. **The sandbox's 6-hour process reaper killed PostgreSQL** mid-run (a smart shutdown at exactly the 6-hour mark, taking the API and web daemons with it). The server restarted from its intact data directory, both databases verified, the daemons restored, the suite re-run.

## The headline result

The final complete backend run on the exact pushed tree is **5988 passed, 0 failed, 0 skipped (exit 0)** — the first 100%-green complete run, and the manifest figure is now **observed, not derived**, closing P337's honesty note. Corpus family 105 passed; ruff ×2 clean; both typing ratchets clean (tests 3425/3425); vitest 1554 / 195 files; tsc and eslint clean; Playwright 94.

One of this wave's own errors was caught by the repo's gates before it shipped: the API-guide route pin flagged my new entry's two documented paths (they missed their url prefixes) — corrected to the real routes.

## Registered for later waves

The v1.2.110 rung (the `compute_f5_return` SQL twin, the `RECOVERY_CODES_REGENERATED` audit word + outbox notice, the outbox CHECK's `NOT VALID` shape); a live Docker boot (still no daemon here); the F7-owed indicator (product); the TLS Redis live verification (no redis-server in this sandbox); the z-sandbox mirror's published-bind knob (the owner's dev/demo mirror, untouched by instruction).

## Files

- [REMEDIATION_PLAN_2026-12-31_P338.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/REMEDIATION_PLAN_2026-12-31_P338.md)
- [session_681.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/session_681.md)
- [CHANGELOG.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/CHANGELOG.md)
- [worklog.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/worklog.md)
- [DEPLOYMENT.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/DEPLOYMENT.md)
- [ledgersg_poster.html](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/ledgersg_poster.html)
- [API_CLI_Usage_Guide.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/API_CLI_Usage_Guide.md)
- [p338_mobile_nav_375_open.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p338_mobile_nav_375_open.png)
- [p338_mobile_nav_375_closed.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p338_mobile_nav_375_closed.png)
- [p338_dashboard_1280.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p338_dashboard_1280.png)
- [p338_mfa_settings_1280.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p338_mfa_settings_1280.png)
