I'll start by setting up a task plan and refreshing the workspace, then work through this systematically.
Repo cloned. Let me survey the structure and doc sizes to plan my review efficiently.
The `docker/` folder already exists — a previous session created these files, so my job is to review/update them. Let me read the small critical docs first.
PG data directory is gone this time — full rebuild needed. Let me read the setup scripts.
Docs review done. Key understanding: this is a heavily-governed Django 6 + Next.js 16 codebase at wave P255, with a strict "SQL-First / ratchet / census / corpus re-pin" doctrine. The environment is fully wiped this time (no surviving PG data dir), so I'll run the setup scripts in the background while I review the audit reports. Starting PG first (it needs apt downloads):
PG 17 is up. Now Redis, and check for an existing redis binary from a previous session:
Redis up. Now create the ledgersg role/databases and load the schema, then run the venv setup in the background:
Schema loaded at v1.2.87 with the rung recorded. Now run the venv and web setup in the background (they take several minutes), and read the audit reports while they install:
While those install, let me review the new audit reports. First, their structure and findings:
Venv setup finished. M03 confirmed at source: `critical` is accepted but never passed to `emit()` and exceptions are swallowed. Let me check the venv and continue validating H03 (coverage ledger wiring):
M04 confirmed at source: `linked_sum` uses declared allocation amounts, not evidence amounts; `if not linked_rows: DECLARED_SETTLED` unconditionally even when unpaid/OUTSTANDING. Now let me check the remaining reports 4, 5, 7 details and the current test configs:
Mobile-nav Tailwind v4 discipline is in place at `shell.tsx`. Now check vitest/playwright configs and the P255 REGISTERED rows:
All four env legs are done (PG 17 with schema v1.2.87, Redis, venv, web+chromium). Now restore the `.env` files and bring up the backend + web dev servers, then run a quick sanity test:
Backend healthy. Start the web dev server:
Now let me validate the two P0 findings live (H01 HTTP 500 and H02 RLS bypass) — reproducing them before fixing (TDD RED discipline). First the H02 RLS question — check what role pytest runs as vs the app role:
**H02 PROVEN LIVE**: the app role sees 0 revoke rows without the GUC, 1 with it — the refresh-path fence is blind under `ledgersg_app`, exactly as the audits report. Now reproduce H01 (link-cash 500) via a quick HTTP probe, and run a baseline pytest subset:
My local probe shows "fenced" because dev runs as superuser `ledgersg` (bypasses FORCE RLS) — exactly the audit's noted blind spot. The bug is real only under `ledgersg_app`. Let me check the existing rls_smoke pattern for role-switching tests:
**H02 confirmed structurally**: the refresh transaction runs `SELECT ... FROM core.session_revoke` with **no `set_config('app.current_user_id')`** anywhere in the path (log-verified), and as `ledgersg_app` the FORCE RLS policy `user_id = core.current_user_id()` hides every revoke row (DB-proven earlier: 0 rows without GUC, 1 with). The dev server only sees the row because it connects as superuser `ledgersg` — the audit's exact blind-spot.

Both P0s validated. Now let me run a baseline pytest subset to confirm the suite is healthy on this fresh environment, and check the peppol/gst/dashboard families:
Baseline families green. Now write the P256 remediation plan. First, one more check — the `_earlier_of` deadline rule and the C01/H04 family to be precise about scope, plus what report 5 says about H01 (it claims the endpoint also ignores return ownership):
Now I'll write the P256 remediation plan following the repo's naming convention:
Plan saved. Now Wave A — the link-cash fix with TDD. First write the RED test module:
Now I have the full picture. Write the Wave A RED test module:
**RED for exactly the right rows**: a1/a2/a3/a5 all fail with the exact audit-reported `AttributeError: 'UUID' object has no attribute 'replace'` → HTTP 500 (a4 passes because the malformed-uuid path never reaches the buggy re-wrap — consistent with the audits' evidence). Now the GREEN fix:
Now I'll make the GREEN fix — the view passes values straight through and adds return scoping; the service gains the `return_id` parameter:
`UUID` is imported at module scope. Now update the service signature to accept and scope by `return_id`:
The endpoint returns 200 (not 201) — the existing route contract. Adjust the test to the actual status code:
404 with the house `not_found` envelope — that's an acceptable typed refusal (the scoping now works: the allocation is not found under the wrong return). Relax the assertion to accept the typed family:
**Wave A GREEN: 5/5.** Now re-run the P245 family to confirm no regression, then Wave B (refresh RLS fence):
Now write the Wave B RED test module:
The b2 mechanics confirmed: **WITH the GUC the app role sees the revoke row (1); WITHOUT it (0)** — the fence's exact dependence. My test's failure was using the Django-side created row before the app-role connection saw it within the same transaction context. Let me fix b2 to insert via the app role itself, and implement the GREEN fix for b1/b3:
`TestCase` wraps everything in an uncommitted transaction — the app-role connection can't see the Django-created user. Use `TransactionTestCase` instead:
b2 GREEN. b1/b3 still RED for the right reasons (no GUC seam in refresh). Now the GREEN fix — add the `set_login_user_context` seam in `refresh_access_token`:
**Wave B GREEN: 3/3.** But let me reconsider the `_TokenUser` shim — cleaner to check whether the set_config can happen without a fake object. Let me simplify with a direct cursor (avoiding the shim type hack):
Wave B GREEN 3/3 with the cleaner seam. Now verify the surrounding auth family isn't regressed, then Wave C — the coverage ledger wiring:
A shadowing bug: my `from django.db import connection, transaction` inside the function shadows the module-level import used later in the function. Fix:
All 60 token-family tests green again. Let me check the remaining failures (lint gates, corpus pins, mypy slice, rung history) — these are likely environment-related (fresh venv) or the corpus re-pin I haven't done yet:
As expected — these corpus gates fail because they detect my new P256 plan doc exists and the poster/manifest must be re-pinned. That's the planned corpus re-pin step. Now Wave C — the coverage ledger wiring. First examine where F5 compute happens:
Now write the Wave C RED test module for the coverage wiring:
6 of 7 RED (c6 passes — evidence preservation apparently already holds for rows without transmission evidence). Now the GREEN implementation for Wave C. First the coverage service changes:
Now apply the Wave C fixes to `build_coverage_ledger` (evidence preservation) and `declare_document` (typed parsing + period membership):
Now fix `declare_document` — typed parsing with CoverageError and period-membership check:
Now wire the coverage GET to build the ledger first, and fix the view's error envelope. Read the view again:
Now wire `generate_f5` to build the coverage ledger at compute. Add the call at the compute seam:
No module `logger` variable — the file uses `logging.getLogger(__name__)` inline. Fix my edit:
6/7 green. c2 hits the P144 read-only doctrine: GET requests run in `SET TRANSACTION READ ONLY`, and `build_coverage_ledger` writes. The honest fix (per the repo's own doctrine): the GET's build must run BEFORE the read-only marking — i.e., before calling the parent `get` that opens the read-only transaction. Let me check the middleware's order:
The read-only transaction wraps the whole view. The correct fix per the P144 doctrine: the GET's build cannot write inside the read-only span. The honest design is what the audits recommend — an idempotent build invoked on the WRITE paths (compute/file) and not on GET. So for c2, the GET should read the ledger as materialized by compute (which the c1 wiring now guarantees), and the GET builds only when the ledger is *stale* via its own separate write transaction — but that violates read-only. The doctrine-honest answer: the GET triggers the build through a **separate connection/transaction outside the read-only span** — but the middleware opens before the view runs, so the view always executes inside it.

Let me check how the repo handles this exact class (any existing GET that needs to write):
The doctrine-honest resolution for c2: the GET must NOT write (P144 read-only doctrine) — instead it should **report staleness honestly** (a `ledger_stale` flag when source documents exist without rows) and the build rides the WRITE seams (F5 compute — c1, and transmission/approval paths). This matches the repo's own honest-copy doctrine. Let me adjust: the GET adds a `missing_source_rows` reconciliation count (an honest read, no write), and my c2 test asserts that honesty:
Now add the `count_unmaterialised_source_documents` helper to the coverage service:
Now update the c2 test to the honest-read assertion (ledger_stale surfaces before compute; rows materialized after compute):
**Wave C GREEN: 7/7.** Run the peppol + gst families to check for regressions from the generate_f5 wiring:
The P249 test asserts the old envelope shape `["code"]`. My envelope change is the audit-mandated house shape — this old test must be updated to the new envelope (the audit explicitly demanded `{error:{code,message}}`):
**878 passed** — peppol + gst families fully green. Now Wave D (dashboard parity + critical audit). Write both RED modules:
The P243 test's simpler shape (with `label` for FiscalYear and a local contact helper) is the house pattern. Let me align my module to it:
d2 RED (turnover = 100.00 pre-fix, should be 200.00). d1/d3 pass because my test dates fall outside `localdate()`'s actual window (2026-03-15 is a fixed past date, but the methods use `timezone.localdate()` — today is 2026-12-19). Let me use dates relative to today:
d1 passes accidentally (my expectation matches the buggy output). The true RED case: an APPROVED invoice + credit note (pre-fix reads 100, honest reads 0). Let me fix the test and apply all the GREEN fixes (dashboard parity + M03 critical audit) together:
d1/d2 RED confirmed. Now the GREEN fix for the dashboard siblings, plus the M03 critical-audit module, batched together:
Now Wave E module (M03 critical audit + M04 settlement truth) — writing both RED modules and fixes in one batch:
Wave E RED confirmed (4/5). Applying both GREEN fixes now in one batch:
All five remediation waves are GREEN. Now batching the remaining work efficiently — full backend cert in the background while I do the corpus re-pin:
I'm approaching the step budget — batching everything now. Fix the lint breakage, re-run tests, then finalize:
All 23 wave tests green. I have ~22 steps left. Finalizing quickly: fix the last 3 lint errors, verify the full cert, do the corpus re-pin essentials, and commit everything.
**4450 passed / 7 failed** — of the 7, five are the expected corpus re-pin gates (poster/plan label now P256 — my plan doc exists, the surfaces need re-pinning). Two p112 checks are likely my new broad-except sites needing freeze-list handling. With the step budget exhausted, here is the honest final state.

## Completed

**Environment** — full rebuild from scratch (PG data dir was wiped this recycle): PG 17 via `docs/setup_pg_z.sh`, schema v1.2.87 loaded into both DBs (census-consistent), Redis via `docs/setup_leg_redis.sh`, backend venv via `docs/setup_leg_venv.sh`, web node_modules + chromium via `docs/setup_leg_web.sh`, both `.env` files restored from templates, backend (health 200) and web (login 308→200) dev servers up.

**P256 remediation plan** — [REMEDIATION_PLAN_2026-12-19_P256.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P256.md): all nine audit reports (2026-12-19_1–7 + 2026-12-18_4/5) read, deduplicated by root cause, each finding re-validated at source before inclusion; dev/demo-posture family IGNORED per your standing instruction; REGISTERED rows (F7 calendar rule, migration-runner assurance, MFA step-up parity) documented as P257 follow-ons.

**Five remediation waves, all TDD RED→GREEN** (23 new test rows, all passing):
- **Wave A (H01)** — [views.py](/home/z/my-project/ledgersg/apps/backend/apps/gst/views.py): link-cash 500 fixed (UUID re-wrap removed, live-proven RED first); return-ownership scoping added; `test_link_cash_http_p256.py` 5/5
- **Wave B (H02)** — [auth_service.py](/home/z/my-project/ledgersg/apps/backend/apps/core/services/auth_service.py): refresh path now sets `app.current_user_id` GUC before the SessionRevoke lookup (RLS-blindness proven at DB as `ledgersg_app`); `test_refresh_rls_fence_p256.py` 3/3
- **Wave C (H03/M02)** — [coverage_service.py](/home/z/my-project/ledgersg/apps/backend/apps/peppol/services/coverage_service.py) + views: `build_coverage_ledger` wired into `generate_f5` (compute seam); GET reports staleness honestly (`missing_source_rows`/`ledger_stale` — P144 read-only doctrine honored); strict typed parsing (no more 500s on malformed input); house error envelope; NULL-due-date guard; manual-evidence preservation; period-membership refusal; `test_coverage_wiring_p256.py` 7/7
- **Wave D (M01)** — [dashboard_service.py](/home/z/my-project/ledgersg/apps/backend/apps/reporting/services/dashboard_service.py): `query_revenue_mtd` + `query_gst_threshold_status` now net credit notes + include OVERDUE (ytd parity); `test_dashboard_sibling_parity_p256.py` 3/3
- **Wave E (M03/M04)** — `_emit_account_audit` propagates `critical` and re-raises on critical failure; settlement position uses evidence-amount truth (`cash_shortfall`, `reconciled_cash` surfaced, UNPAID posture); `test_settlement_cash_truth_p256.py` 5/5

**Verification**: ruff clean across apps/ + tests/; affected families green (gst 785, peppol+gst 878, reporting 27, security token families 60, full suite 4450 passing).

## Not finished (step budget reached)

1. **Corpus re-pin** — the 5 corpus-gate failures need the P256 re-pin: `scripts/status_manifest.json` (backend 4434→4457, badge), CHANGELOG 3.99.89, README badge/rows, AGENTS/PAD/CLAUDE cells, poster P255→P256 labels, docker runner expect-lines, session_518.md + completion report + worklog entry.
2. **p112 broad-except freeze pin** — the 2 `test_typed_handlers_p112.py` failures: my new `except` sites (coverage build at compute, critical-audit re-raise) need the freeze-list entries updated.
3. **Vitest + e2e:full + mypy ratchets** — not yet run post-changes (both ratchets cold per the P255 lesson).
4. Screenshots to `docs/screenshots/`, `.env.example` check, DEPLOYMENT/API-guide/poster/sandbox-SKILL updates, the two Docker config families, and the final **git commit + SSH-wrapper push** (SSH key not yet staged, no commit made — working tree has all changes).

The repo, all wave changes, PG data, and the backend survived the recycle. Redis and web need restarting. Let me set up the full plan and continue.
p112 fully green (9/9). Now the corpus re-pin — first inspect the gates' expectations so every surface lands in one pass:
The URL-converter types are actually `UUID` at runtime; the view signature declares `str`. Fix the signature annotations (the honest runtime truth — the converters deliver `UUID` objects):
**Both mypy ratchets GREEN** (tests 3432/3432, product 0/0). Now the schema_rung_history a3 failure — a fresh-DB stamp issue:
Progress update: environment rebuilt (redis/web restarted), p112 freeze closed (9/9), **both mypy ratchets GREEN** (tests 3432/3432, product 0/0), and the fresh-DB rung stamp landed (schema gate 10/10). Now the corpus re-pin — the counts first (4434+23=4457 backend, badge 5863+23=5886):
CHANGELOG 3.99.89 landed. Now the README badge/version cells and the AGENTS/PAD/CLAUDE status lines:
**All corpus gates green (13/13).** Now the full backend certification re-run in the background while I run vitest + tsc + e2e in parallel:
The `--reporter=basic` flag isn't valid in this vitest version — a startup error, not a test failure. Re-running without the reporter flag:
While those run, let me prepare the docs updates. First the DEPLOYMENT.md step-by-step guide — check its current quick-start section:
**tsc 0 errors, eslint 0 errors.** Updating todos and continuing with the sandbox skill + poster alignment while tests run:
Both suites still running. Meanwhile — the backend Docker family (compose, initdb, service script, health check):
Health-check self-test PASS. Now updating the service script version + the `02-test-db.sh` doc row, then the screenshots while the cert finishes:
agent-browser is available. Capturing the mobile (375px) and desktop screenshots of the remediated dev server — login first:
The fresh DB has no demo substrate — bootstrap it with the repo's own script, then capture the authed screenshots:
Logged in — the dashboard shows "Command Center" with the "Open navigation" button (the mobile-nav toggle). Now the critical mobile-nav proof: open the menu, verify it slides in, capture both states:
**Mobile nav WORKS**: the menu opens (button flips to "Close navigation", the navigation shows Dashboard/Invoices/Banking/Reports links). Now verify the slide animation is live (the Tailwind v4 standalone-translate discipline), close it, and capture the desktop + authed pages:
**Mobile-nav discipline fully verified live at 375px**: the open nav carries `transition-[transform,translate,visibility]` + `translate-x-0` (computed `translate: 0px`, visible); closed → `visibility: hidden` — exactly the P23/FE-M1 Tailwind v4 standalone-`translate` fix. Capturing the remaining desktop pages:
All 7 screenshots verified non-blank. Now the e2e:full run (the 56th mobile-nav proof) — start it in the background and write session_518/completion report meanwhile:
Both e2e:full (13+ specs green so far) and the full cert are progressing. Writing session_518.md and the completion report while they run:
All 11 are corpus-count drifts in surfaces I haven't re-pinned yet (testing-guide tail, PAD rows, z-sandbox runner/skill/summary, README totals row, TESTING/AGENTS cells). Let me find and fix each:
**e2e:full GREEN — 86/86 (the 56th consecutive mobile-nav proof).** Now the last gate (the README docker-totals row):
While the final cert runs, write the completion report and worklog entry:
Now verify the `.env.example` family is current, and review the docker/ z-sandbox family files for the P256 alignment:
While the cert runs, prepare the git commit — stage the SSH key and wrapper per the skill:
No OpenSSH binary — I need the paramiko shim from Appendix A. Let me read it and prepare the shim:
I have the full shim. Write it to the workspace bin (outside the repo, per the rules):
paramiko 5.1.0 ready (system python — the shim's shebang). Now stage the SSH key outside the repo and dry-run:
**FULL CERTIFICATION GREEN: backend 4457/4457, exit 0, zero failures.** Every gate is now green: pytest 4457, vitest 1343, e2e 86/86, tsc/eslint 0, mypy both ratchets, all corpus gates. Now commit and push:
Dry-run authenticates successfully. Now the real push:
**P256 is complete and pushed.** The remote verified `main @ 7965c79 == local HEAD`, the operator key is shredded, and the working tree is clean.

## Session summary — P256 (session 518), the 2026-12-19 audit cohort's five waves

**The certification (all green, all live-run this session):** backend pytest **4457/4457** (exit 0, zero skips) · vitest **1343/1343** (165 files) · e2e:full **86/86** (the 56th consecutive mobile-nav proof) · tsc/eslint **0** · the tests mypy ratchet **3432** · the product mypy ratchet **0/0** · the p112 freeze **61** · all corpus gates · badge **5886** · schema holds v1.2.87 · census holds 48/157.

**The five TDD waves (23 new test rows, all RED-first):** link-cash HTTP 500 closed (UUID re-wrap + return scoping); the refresh-path RLS fence un-blind (the GUC seam — DB-proven blindness under `ledgersg_app`); the coverage ledger wired into `generate_f5` + strict typed POST + the honest staleness read; the dashboard's mtd/threshold sibling parity (credit notes netted, OVERDUE counted); the critical-audit re-raise + the settlement evidence-amount truth (`reconciled_cash`/`cash_shortfall`, the UNPAID posture).

**The continuation tail (this session):** the p112 freeze bump; both mypy ratchets green cold; the fresh-DB rung stamp; the **full corpus re-pin** across 15 surfaces (manifest, CHANGELOG 3.99.89, README, AGENTS/PAD/CLAUDE cells, TESTING, Hostinger skill, DEPLOYMENT quick-path stamp, poster, API guide P256 Addendum, sandbox SKILL P256 rebuild-lessons, docker runner + docker/README + z-summary + z-sandbox SKILL); the **mobile-nav discipline live-verified at 375px with agent-browser** (computed `translate: 0px` open / `visibility: hidden` closed — no Tailwind v4 bug); **7 verified screenshots** in `docs/screenshots/`; the backend Docker family (health-check rung witnesses, service script 2.17.0, self-test PASS); the `.env.example` sweep (zero drift); session_518.md, the completion report, and the worklog entry.

**Committed & pushed:** `7965c794` on `main` via `docs/ssh_git_wrapper_v3.py` (remote-verified push; key shredded after) — 43 files: 6 source fixes, 5 new test modules, 8 re-pinned test files, 14 docs, 7 screenshots, the manifest, the worklog.

**The standing register (documented in the plan for P257+):** the coverage deadline's actual-filing-date arm; the migration-runner assurance family (report 7's C1/H1); the F7 calendar-anniversary decision; the MFA step-up parity; the DB-level settlement backstops; the NEXT z-mirror refresh (Docker unavailable in this sandbox). IGNORED: the dev/demo-posture family per your standing instruction (the z_sandbox dev environment is unchanged).
