---
name: ledgersg-dev-sandbox-setup-and-configation
description: Stand up and configure the LedgerSG dev/test sandbox from a bare or recycled Linux sandbox — rootless PostgreSQL 17 via the repo's own setup_pg_z.sh, roles + both databases + the SQL-First schema, Redis 7.2.5 built from source, the backend venv, the web node_modules + the matching Playwright chromium, the .env files, both dev servers, and the canonical demo substrate — ending ready for the full pytest/vitest/e2e gate matrix. Use when the ledgersg workspace must be prepared or rebuilt for local testing, when the sandbox was recycled mid-session, or when preparing a fresh host to run the repo's test scripts end-to-end.
read_when:
  - Rebuilding the ledgersg dev environment after a sandbox recycle
  - Preparing a fresh sandbox/host to run the LedgerSG test matrix
  - Setting up rootless PostgreSQL 17 + Redis for this repo
  - Bootstrapping the demo substrate for e2e runs
  - Diagnosing why the baseline matrix is red on a rebuilt host
  - Bumping the corpus-truth manifest after a suite-count change (the P84 gate)
  - Diagnosing a date-dependent test failure (the 16:00–24:00 UTC window)
  - Diagnosing membership-cache/Redis key-prefix behavior (the P85 seam)
  - Capturing/verifying sprint screenshots (the P86 canonical pair)
allowed-tools: Bash(git clone:*), Bash(bash docs/setup_pg_z.sh:*), Bash(psql:*), Bash(pg_ctl:*), Bash(make:*), Bash(npm install:*), Bash(npm run dev:*), Bash(npx playwright:*), Bash(python3 -m venv:*), Bash(.venv/bin/pip:*), Bash(.venv/bin/python:*), Bash(node scripts/*:*), Bash(curl:*), Bash(tar:*), Bash(make -j*:*), Bash(redis-server:*)
---

# LedgerSG Dev Sandbox Setup and Configuration

This skill is the validated, fastest path from a bare (or recycled) Linux
sandbox to a LedgerSG tree that can run the repo's full gate matrix —
backend pytest (6131/0F/0S — the P353 count; the corpus re-aims with
every wave), web vitest (1565/1565), the Playwright e2e
(94 specs: 22 always + 74 backend-gated), the probes, and the screenshot
captures. Every step below was
executed and validated in this exact form; each "why" is a documented
deviation that cost a previous session real time. Read the §0 conventions
first — they are the mistakes that repeat.

## 0. The conventions that matter (the deviations that cost hours)

1. **The test DB is `test_ledgersg_dev`** — never `ledgersg_test`. The
   pytest suite's `config/settings/testing.py` reads `DB_NAME` from the
   environment only and defaults to `test_ledgersg_dev`; any other name
   silently leaves the suite with no schema.
2. **The `ledgersg_app` role password is `CHANGE_ME_IN_PRODUCTION`** —
   the schema's own §15 default. Thirteen RLS/security tests connect
   directly as that role with that password (documented at
   DEPLOYMENT.md's "the role `ledgersg_app` must still carry the
   schema's dev default password" note). If you set a custom password,
   exactly those 13 tests fail with `password authentication failed`.
   **P206 (the session-413 live find — the FIRST-BASELINE signature):**
   a plain `psql -f database_schema.sql` load (the §3 shape below)
   leaves the role's password UNSET — the schema's §15 block
   provisions `ledgersg_app` through the psql VARIABLE `:'app_password'`,
   which only resolves under a `-v app_password=…` invocation; the
   plain `-f` run provisions the role with NO usable password. The
   signature: the first full pytest baseline fails EXACTLY the
   28-row RLS/live-DB family (`password authentication failed for
   user "ledgersg_app"` — test_rls_fail_closed_p95, the p64/p65 audit
   writers, the p160/p147 MFA families, the p174/p177 beat/lister
   rows, test_app_role_timeouts_p134, the immutability row). The
   remedy (one statement, then re-run the whole matrix — the second
   full run goes green):
   ```bash
   PGPASSWORD=postgres psql -h 127.0.0.1 -U postgres -d postgres \
     -c "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';"
   ```
   (The grants + the statutory REVOKEs in §3 below must be re-applied
   AFTER it on both databases if they ran before the fix.)
   **P318 in-step (this session's own rebuild lesson)**: TWO more
   environment seams bite a fresh host whose psql lives outside PATH
   (this sandbox: `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin`):
   (a) the populated-parity drill's `_psql` resolves ONLY
   `PG_BIN`/`PATH` — `tests/security/test_populated_upgrade_drill_p313.py::...::test_a3`
   fails with a bare `SystemExit(2)` until `PG_BIN=<the psql BINARY
   path>` is exported (post-P318 the drill ALSO honours the tests'
   own `PGBIN_PSQL` knob — the family's precedence: knob first,
   `PG_BIN`, then PATH); (b) the `p244`/`p286` scratch probes shell
   out psql the same way — export `PG_BIN` for the WHOLE suite run:
   `export PG_BIN=/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql`
   before `.venv/bin/python -m pytest` (or put the bin dir on PATH).
   **P319 in-step (this session's own full-gate lessons)**: (a) the
   e2e-full runner (`npm run test:e2e:full`) requires the backend
   started THE canonical way — `manage.py runserver 127.0.0.1:8000`
   daemonized with its log at `/tmp/backend.log` (its default
   `E2E_BACKEND_LOG`): a backend bound `0.0.0.0:8000` (or logging
   elsewhere) fails the substrate bootstrap at "no verification token
   in /tmp/backend.log" — restart it the canonical shape before the
   e2e leg; (b) the accessible-name era: any aria-label change that
   renames a button's accessible name must re-pin the RTL family's
   `getByLabelText` sites the same commit (the P319/E3 breach-log
   re-pin class); (c) the live axe sweep serves from the dev server's
   public folder (copy `node_modules/axe-core/axe.min.js` into
   `apps/web/public/` temporarily, `eval` a script-tag injection, run
   `axe.run` with the wcag tags — remove it before the commit).
   **P320 in-step (this session's own full-gate lessons)**: (a) the
   LIVE-WALK class — a green vitest family proves the component against
   its MOCK, never against the real URL or the real serializer: before
   claiming a flow "closed", walk it through the real HTTP stack (log
   in, drive the API with the session cookie, read the detail back —
   the P320 walks: the F7 deadline extension 200 + the disclosure
   echo, the F8 retained-assets add 201/delete 200, declare-final +
   the typed refusal probe all green live while their vitest families
   were already green); (b) the demo substrate drills leave residue —
   a walk that sets a deregistration date or creates a drill F8 must
   REVERT its own substrate before the wave closes (the demo tenant's
   own rows stay untouched); (c) the coverage tier's environment
   drift: this sandbox measures the hooks tier ~2.5 points below the
   pinned floor while the tree itself is unchanged (the CI gate does
   not run the coverage tier) — record the measured pair, keep the
   pin, carry the drift in the plan (never lower the pin to match
   the environment); (d) the background-suite discipline: launch
   long suites with `setsid` + nohup and POLL THE PYTEST PID (not the
   wrapper shell's), or a mid-run SIGHUP kills the run silently at
   ~14% and the log looks truncated; (e) `PG_BIN` is the FULL psql
   BINARY path (`.../17/bin/psql`), never the bin directory — a
   directory export answers PermissionError at the p295/p306
   subprocess gates (this session's own first definitive run measured
   5323 + 4: three of them exactly this operator seam, the fourth a
   corpus verb form); (f) the counts-hold wave's verb form: a wave
   that adds no rows writes the z-sandbox brief's target sentence as
   "the target HOLDS at" (the p234 pin's own P303 grammar — "holds
   the target at" breaks the pin's regex and reads as the
   overstatement class the wave polices).
   **P321 in-step (this session's own full-gate lessons)**: (a) the
   drill-row FILED-permanence posture — a live walk that FILES its
   drill return leaves an IMMUTABLE FILED row: the DB trigger refuses
   the delete (the statutory record), and the retention purge is
   structurally closed for a same-day drill (the floor is
   period_end + 5 years, DERIVED by trg_return_retention_floor,
   never writable — an UPDATE of retention_until reports UPDATE 1 but
   the BEFORE trigger silently restores the derived value, so the
   purge inventory stays empty); plan the drill on a period OLDER
   than the org's newest row (the e2e's own throwaway-period
   doctrine) and leave the row as honest demo evidence; (b) the
   agent-browser click-through-viewport seam — a 17-field dialog's
   footer submit sits below the fold and BOTH the ref click AND
   `scrollintoview` can fail with "outside the viewport"; `set
   viewport 1920 1200` + the semantic locator (`find role button
   click --name …`) is the working pair; (c) the corpus-pin first-run
   shape: saving the new plan file into docs/ BEFORE the re-pin
   answers 3 FAILED pin rows (the poster cells naming the latest
   plan) on the otherwise-green baseline run — the correct read is
   "the machinery works", not a regression; re-pin the surfaces,
   re-run — and EXPECT the definitive run to find further UNPINNED
   count surfaces the manual re-pin pass missed (the P321 wave's
   second attempt measured 5323+4: the z-sandbox runner's web
   expectation + the docker/README totals row + the poster's
   meta-description badge + the p207 guide-head window [the new
   version entry pushed the historical P215 note past the byte
   window — widened 70000→72000 per the test's own documented
   in-step convention]); sweep for the count literals across docker/
   and the poster's meta BEFORE the definitive run, then re-run to
   green; (d) the ESLint react-hooks/set-state-in-effect gate: a
   dialog that seeds form state from a fetched detail must use the
   KEYED inner-component + useState-initialiser pattern (the mount
   seed), never an effect that setStates — the rule fires on the
   effect shape and the split component is the family-consistent
   fix.
   **P322 in-step (this session's own full-gate lessons)**: (a) the
   background-suite death class — a backgrounded `npm run test` WITHOUT
   nohup dies silently (the log holds only the RUN header, never a
   summary or an exit marker) while a nohup'd pytest survives; use
   `nohup ... &` for every background suite, or run the foreground form
   — and on a 4.1GB host NEVER run vitest + pytest + a live Chrome
   concurrently (the OOM killer took Chrome AND the vitest workers; the
   big suites are SEQUENTIAL: pytest → vitest → coverage → e2e:full,
   with the agent-browser Chrome CLOSED before the web suites); (b)
   the coverage-run timing band — the auth-provider session family's 3s
   waitFor can flake once under coverage instrumentation + low free
   memory (1 failed in the coverage run; the plain suite green, the
   isolated re-run green) — the environmental drift class, never a
   regression; the re-run is the remedy and the plain vitest run is
   the count surface; (c) the idempotent-window probe — POST
   /gst/returns/ against a start_date whose window already exists
   answers `Created 0 return periods` (the P179 window contract, the
   idempotent skip — NOT an error): LIST all rows at `?page_size=100`
   first (the default listing paginates and an older throwaway row can
   sit on page 2 — the 2025-Q3 drill row was already there) and reuse
   the existing sibling before minting a "new" one; (d) the React
   date-input seam — agent-browser's `fill` on a native date input's
   spinbutton parts answers `malformed_value`; set the value through
   the native `HTMLInputElement.prototype` value setter + the
   input/change events (the controlled-input contract), which the
   reports page's As-at year gate honors.
   **P323 in-step (this session's own full-gate lessons)**: (a) the
   resumption discipline — a wave interrupted mid-GREEN leaves the
   working tree AHEAD of its session log (the uncommitted P323
   implementation beside the prior session's committed log); on
   resumption, re-verify the GREEN state in THIS sandbox before
   trusting it (the P323 family re-run 5/5 + 27/27 green, the live
   probes re-fired) — never trust a prior session's unexecuted
   claims; (b) the corpus-pin first-run signature — a new plan
   file in docs/ flips EXACTLY the poster's wave-label pin rows (the
   prov line, the sprint tile, the foot-prov — 3 rows) on the
   first full pytest run; the remedy is the re-pin, never a test
   skip; (c) the dev-server autoreload seam — a modified
   `return_service.py` is picked up by the RUNNING `runserver`
   (autoreload); the live typed-400 probes double as the proof the
   running process serves the new code; (d) the As-at date-input
   discipline — the GST F5 tab carries THREE date inputs
   (From/To/As at); the returns-table year filter is the THIRD one
   — probe by aria-label or the third `input[type=date]`, never
   the first match (the From filter is a decoy).
   **P324 in-step (this session's own full-gate lessons)**: (a) the
   recycle-recovery loop walked live — a recycled sandbox can leave
   the PG data dir alive but missing its subdirectories
   (`pg_notify`, `pg_logical/snapshots`, `pg_logical/mappings` and
   friends: create them at mode 700 and `pg_ctl start` recovers the
   cluster with both databases + the rung columns intact — no
   re-initdb unless PG_VERSION itself is gone); (b) the
   populated-upgrade drill's row needs psql ON PATH — export
   `PATH=<pgbin>:$PATH` (or PGBIN_PSQL) for the full pytest
   invocation or the drill exits 2 before the probes; (c) the
   day-28 fiscal-period fixture class fires LIVE on the 29th-31st
   of a month (the M-4 register) — the monthrange month-end form
   is the portable shape; (d) a mid-wave context compaction loses
   NOTHING if the PG data dir survives — the schema rungs are in
   the repo, the databases carry them, and the code re-derives
   from the session log.
   **P325 in-step (this session's own full-gate lessons)**: (a) the
   schema-header pin census is WIDE — a rung bump (v1.2.105 →
   v1.2.106) re-aims ~26 pinned sites across the test tree (the
   direct `Version:    X` pins, the header-group comparisons, the
   E111 stubbed ledgers, the END-banner pair — the header EDIT
   itself initially missed the END banner; the p242 tail row caught
   it) — run the first baseline EARLY after the rung lands, then
   re-aim each named site in-step, then the definitive re-run; (b)
   the drill after a rung: THE_CHAIN must gain the new applier THE
   SAME SESSION (the a5 never-trail row pins it — run the drill
   live right after the schema edit; a DRIFT answer means the chain
   trails); (c) the M-5 sweep's c3-style dynamic proof needs a
   CLEAN org (a raw `Organisation.objects.create` — the shared
   `test_organisation` fixture's membership→role PROTECT pair
   answers the delete refusal for unrelated reasons); (d) the
   ledger's `core.schema_rung_history` versions compare
   TEXT-lexicographically in psql (`'1.2.99' > '1.2.106'` — order
   by `string_to_array(version,'.')::int[]` or check the specific
   row, never `ORDER BY version DESC LIMIT 1`).
   **P327 in-step (this session's own full-wipe-rebuild lessons)**:
   (a) the background-suite death class has a second shape — a
   bare `nohup bash -c '…' > /dev/null &` inside a Bash tool call
   dies INSTANTLY on this sandbox class (the reaper kills the whole
   process group before the leg ever starts; the log file stays
   empty, no marker file appears). The working shapes remain: the
   tool's own background mode (its task runner holds the process),
   the repo's `scripts/daemonize.py` for the dev servers, and the
   foreground form for short legs. (b) the workspace's two repo
   paths can be ONE directory (bind-mounted): `git clone` into the
   session's project dir may materialize `/home/z/my-project/ledgersg`
   as the SAME inodes — verify with `stat -c '%i'` on a file before
   assuming two trees; every canonical script then works with its
   documented `/home/z/my-project` paths unchanged. (c) the fresh
   full-wipe rebuild reproduces the P326 counts EXACTLY when the
   §0 conventions are honored in order (PG_BIN export for the drill
   family, the §3 grants + the full §15 re-POSTURE, the app-role
   password BEFORE the first pytest, the substrate bootstrap before
   any login-dependent probe) — pytest 5383/0/0 and vitest
   1459/1459 (178 files) measured on the untouched tree before any
   wave edit, the cleanest possible baseline evidence.
   **P328 in-step (this session's own full-survival lessons)**: (a)
   the full-survival shape can carry the dev servers WITH the
   databases — a `git pull` + the readiness probes (pg_isready →
   redis PING → the demo login 200 → web 307) suffice before the
   baseline matrix; re-running the setup legs on a survived stack
   is wasted minutes (the setup scripts' guards are idempotent but
   the schema reload would WIPE the substrate). (b) saving the new
   plan file into docs/ DURING a background baseline run flips
   EXACTLY the poster's plan-link pin rows (the p213 sprint-surfaces
   + the p228 foot-prov — 3 rows) on that run — the same
   corpus-pin first-run signature as P321; the correct read is "the
   machinery works", not a regression; re-pin the poster family,
   re-run. (c) a vitest family that mocks a component to capture
   its onVerified-style callback (the StepUpPrompt mock-capture
   idiom) can drive a full multi-step retry cycle without
   re-implementing the ceremony — mock the module with a button
   whose onClick calls the prop, then click it through the real
   component's own wiring.
   **P329 in-step (this session's own full-survival lessons)**: (a)
   the second consecutive full-survival shape — when BOTH dev
   servers answer their readiness probes, no setup leg is needed
   at all and the baseline matrix can start immediately; the
   corpus-pin first-run signature (the poster's plan-link rows
   detecting the new plan file saved mid-run) is EXPECTED on the
   baseline — re-pin the poster family, re-run. (b) the P328
   blast-radius doctrine's own follow-through: after any skip-list
   edit, enumerate the RETRY handlers too — the first-submit
   dialog branches and the retry callsites are DIFFERENT consumers
   of the same skipped code (the banking forms' own comment names
   the rule: "every retry path handles the typed refusals it can
   meet"); the reports page needed the enrolment branch the
   banking lanes already carried.
   **P330 in-step (the recycled-sandbox + the recovery-rehearsal
   lessons)**: (a) a RECYCLED sandbox keeps `/home/z/my-project/pg/data`
   but loses the postmaster, the Redis build, the Playwright browsers
   and both dev servers — `pg_ctl -D … start` on the surviving data
   (the rung ledger and the substrate are intact), re-run
   `docs/setup_leg_redis.sh`, `npx playwright install chromium`, then
   the two `daemonize.py` legs; the venv and node_modules survive.
   (b) **NEVER replay a `pg_dumpall` against `postgres` unrewritten and
   NEVER drop `ledgersg_dev` in a cleanup line** — this session did
   exactly that by hand while debugging a rehearsal (the dump's
   `\connect` lines run the data statements INSIDE the live databases;
   the cleanup then removed the dev database). The dev database was
   rebuilt from §3 (create → schema load → blanket grant → the full
   §15 re-REVOKE set → `manage.py migrate` → the substrate bootstrap →
   the compactor); the canonical post-compaction substrate is ONE org
   with 12 documents. The rehearsal row
   (`tests/security/test_recovery_artefacts_p330.py`) is rewrite-first
   and drops only the `_restore` pair. (c) the recovery census must
   exclude the `django_%`/`token_%` families too — a migrated dev
   database reads 59 against the 48 domain objects with the
   `auth_%`-only filter. (d) `ON_ERROR_STOP=1` ABORTS on the first
   harmless `role … already exists` error (before any database is
   created) — a `pg_dumpall` replay's gate is its ERROR census, never
   `ON_ERROR_STOP`.
   **P331 in-step (the rung-wave lessons)**: (a) **a service-layer
   audit emission is only half the fix — validate the SECURITY DEFINER
   writer's OWN whitelist, not just the CHECK vocabulary.** The RED row
   for `RECOVERY_CODE_USED` stayed RED after the emit was added: the
   fail-open leg had swallowed a 42501 from `audit.append_event`'s
   `core.app_user` action list (it lagged `chk_event_log_action`). The
   tell was the ABSENCE of the "audit emission failed" warning in the
   test's captured output — read the function body
   (`grep -n "p_action NOT IN" database_schema.sql`) before theorising
   about GUCs or RLS. (b) **a vocabulary extension is a function-body
   rung** — the p240/p241/p249/p274 precedent: bump the schema header
   (line 6) AND the §1 banner AND the §13 RUNG banner AND the
   changelog row AND the fresh-boot ledger seed in the same edit; the
   applier extracts the file's LAST definition verbatim (never a second
   copy), rides `_rung_pre_flight.pre_flight_gate`, and stamps through
   `_stamp_schema_rung.py --rung-version`; extend `THE_CHAIN` in
   `scripts/populated_upgrade_parity.py` (the never-trail invariant)
   and apply it to BOTH live databases
   (`PGPASSWORD=… python3 scripts/apply_p331_rung.py` — the test DB is
   `--reuse-db`, so it does NOT pick the function up by itself). The
   header-pin family is ~45 `Version:    1.2.10x` / `header.group(1)`
   / changelog-head sites plus the E111 ledger fixtures
   (`test_e111_rung_drift_p300/p301.py` — the "fully-runged" tuple
   list) and `apps/backend/README.md`'s `PostgreSQL schema vX` row; the
   docker lane takes a steady-state probe + a `verify_pXXX_rung_or_die`
   first-boot mirror + an orchestrator version entry (the P324/P326
   class). (c) **a selection-wide logging config can silence a logger
   a test asserts on** — the undecryptable-refusal row lost its
   `caplog` ERROR records when it ran beside other files; the test now
   records the module logger's `error` call through `monkeypatch` (the
   assertion is about OUR call, never about the suite's logging
   config).
   **P332 in-step (the rung-block placement lesson)**: the §13 rung
   blocks are found by POSITION — the p325 applier's twin-source guard
   reads "the first `DO $$` after the `RUNG v1.2.106` banner", so a NEW
   rung's `DO` block must sit BELOW the P325 block (its arm COMMENT may
   sit at the top of the arm list). A new applier's own guard must then
   anchor on something unique INSIDE its block (the P332 one anchors on
   its `RAISE NOTICE` line and walks back to `DO $$`), never on "the
   first DO after my arm comment". Symptom of getting it wrong:
   `apply_p325_rung.py` exits "the rung DDL drifted" and the drill
   fails before PARITY. Also: a postcondition that matches a bare word
   can be satisfied by a COMMENT — match the structural shape (the
   P331 needle is now the quoted whitelist member).
3. **Leave `LOG_DIR=/var/log/ledgersg` in `.env` alone** — copy
   `.env.example` verbatim (only `DB_HOST` needs `127.0.0.1`). Overriding
   it to a writable path breaks `test_production_boot_p11`, which
   asserts the documented default.
4. **Never run `manage.py test`** and never let it migrate the test DB:
   its migrate path leaves `django_content_type` in Django's native
   4-column shape; the §15c `CREATE TABLE IF NOT EXISTS` then no-ops on
   reload, and the `TransactionTestCase` reseed cycle dies with
   `null value in column "name"`. If that ever happens, DROP the stray
   table and reload the schema (§4 below).
5. **`psql -f database_schema.sql` on the DEV DB wipes ALL data** —
   since the P332 guard (v1.2.108) the file REFUSES a populated database
   (`LEDGERSG: REFUSED`, exit 3, nothing touched) unless you pass
   `-v ledgersg_force_reload=1`; a deliberate reload of the test DB (the
   §4 procedure below) needs that flag —
   the schema opens with `DROP SCHEMA IF EXISTS … CASCADE` ×7: every
   re-run is a full reset (the §14e catalogue re-seeds itself, but the
   demo user/org/documents are GONE — the P123 session's mobile-nav
   probe timed out on the demo login until the substrate bootstrap +
   compactor re-ran). After ANY dev-DB schema load, re-run
   `bash scripts/bootstrap_demo_substrate_session40.sh` +
   `scripts/compact_demo_substrate.py` BEFORE any login-dependent
   probe (mobile-nav, screenshots). And NEVER pipe a schema load
   through `head`/`tail` — SIGPIPE kills psql mid-file and leaves a
   partial state that LOOKS loaded (the P123 lesson: `… | head -4`
   silently died around the DROP block, and the count read stale).
6. **`pytest --create-db` wipes the test DB** — after any `--create-db`,
   reload `database_schema.sql` into `test_ledgersg_dev` — **ONLY into the disposable test DB: the file's §1 fresh-load path DROPs all seven schemas CASCADE (lines 78-84), so running it against `ledgersg_dev` wipes the demo substrate + all dev data; a live DB is upgraded via the §13 rungs alone, and a wiped dev substrate is restored with `scripts/bootstrap_demo_substrate_session40.sh`** (documented in
   pytest.ini's own comment).
7. **The schema count is 44 product tables + 1 domain view (the §3
   information_schema query prints 48) / 158 policies** in the seven domain
   schemas (`core,coa,gst,journal,invoicing,banking,audit`). Verify after
   every load; a lower count means the load hit the wrong database or a
   later DROP landed between your load and the suite run.
   (The P197 email-outbox rung v1.2.56 moved the count 41 → 42 / 137 → 141;
   the P239 settlement-allocation ledger rung v1.2.78 moved it 42 → 43 /
   141 → 144 — gst.settlement_allocation + its THREE §17b policies;
   the P240 claim-then-verify lifecycle rung v1.2.79 moved it
   43 → 44 / 144 → 147 — core.uen_claim + its THREE §17b policies.)
8. **Playwright chromium must match `@playwright/test` exactly** (repo
   pins `^1.58.2` → chromium-1208). The sandbox cache may hold an older
   build (1200) that survived a recycle; a version mismatch kills every
   browser-driven gate with "Executable doesn't exist".
9. **Run probes sequentially, never while suites are running** — the
   substrate probes (p53/p54/p55) reset the dev database and race any
   concurrent run (observed: a transient p53 S2 "marker journeys" FAIL
   that vanished on a clean sequential re-run).

10. **Caplog captures die mid-suite — probe the module's own logger
   reference** (the P188 live find): a sibling test's
   `logging.dictConfig(disable_existing_loggers=True)` ORPHANS every
   existing logger (`ledgersg.security` included) for the rest of the
   process, so a `caplog.at_level(...)` row that passes isolated finds
   NOTHING in the full-family run. The p103 house idiom is the fix:
   monkeypatch a probe handler onto the MODULE'S OWN `logger` attribute
   (`monkeypatch.setattr(module, "logger", probe)`), never a re-fetched
   `logging.getLogger(name)`. The binary-search recipe (module halves
   before the victim row) finds the culprit family in a handful of
   runs.

11. **A FRESH test DB can fail a gate row that lived on residue — the
   P226/session-456 find**: the P224 gate's T11 row (the two-connection
   seal proof) `SELECT`ed an `core.app_user` row from a SECOND
   connection and assumed one existed — every prior environment's
   `--reuse-db` test DB carried committed residue, so the row passed;
   the never-run suite on the fresh rebuild failed it with
   `TypeError: 'NoneType' object is not subscriptable` BEFORE reaching
   its own probe. Fixed at source in P226 (the row builds its own
   committed `app_user` in the substrate + tears it down); the LESSON
   for any fresh rebuild: a first-baseline failure on a
   two-connection/raw-SQL row is a residue-dependency smell — check the
   row's committed-substrate assumptions before touching the code.

12. **The §13 re-run exception class + the definer-grant pair (the
   P226/session-456 rebuild's own rung work)**: re-applying a rung
   whose DO blocks say `EXCEPTION WHEN duplicate_object THEN NULL`
   DIES on the second application — a re-applied UNIQUE constraint
   raises `42P07 duplicate_table` ("relation already exists"), which
   `duplicate_object` does NOT catch; the v1.2.69 blocks catch BOTH
   (`WHEN duplicate_object OR duplicate_table`). And the definer
   EXECUTE hygiene carries a PAIR per function (REVOKE FROM PUBLIC +
   GRANT TO ledgersg_app): the revoke alone BREAKS the app-role audit
   writer — `audit.append_event` had never carried an explicit app
   grant (it rode PUBLIC execute; the discovery shipped with the
   `tests/security/test_definer_privileges_p226.py` census). Never
   apply one half of the pair.

13. **The changelog-ladder ordering trap (the P227/session-459
   CRITICAL find — countable-green validations are not body
   validations)**: the schema's VERSION CHANGELOG ladder is
   NEWEST-FIRST, so on a fresh top-to-bottom `psql -f` load any
   `CREATE OR REPLACE` an OLDER rung carries executes LAST and WINS.
   The v1.2.68 rung still defined the clock-based
   `journal.seal_line_insert` below the v1.2.69 txid rewrite — every
   fresh deployment, fresh Docker volume, and volume-wiping sandbox
   refresh loaded the DEFEATED clock seal while every countable gate
   stayed green (exit 0, census 42/141, 0 PUBLIC-EXECUTE definers —
   the P226 fresh-load validation checked COUNTS, never the seal
   BODY; the clobber was only caught by reading
   `pg_get_functiondef` on a scratch load). The doctrine: an older
   rung must NEVER define an object a newer rung rewrites (the
   canonical definition lives in ONE place), a fresh-load validation
   must probe the BODIES of every rewritten object (the
   `test_schema_ladder_order_p227.py` file-order rows + the
   `02-test-db.sh`/`check_docker_health.py` seal-body probes), and
   the same class applies to any future multi-definition object —
   check `grep -c "CREATE OR REPLACE FUNCTION <name>"` per function
   before shipping a rung that rewrites one. The scratch-load
   recipe: `bash scripts/p227_scratch_load_check.sh` (create scratch
   DB, load the file, assert the census + definer + seal body +
   guard, drop; the P228 extension `bash
   scripts/p228_scratch_load_check.sh` adds the stored-OOS column +
   the twin-body probes — every NEW body a rung writes joins the
   probe list).
14. **Two schema-editing traps (the P228/session-461 finds)**:
   (a) **comment apostrophes flip the literal-run parity** — the
   schema file is scanned by gates that concatenate ADJACENT SQL
   string literals (`test_rc_attribution_p158.py`'s VARCHAR(150)
   check: `'...' '...'` runs joined and measured). An apostrophe in
   a NEW comment ("the compute's own…") starts a bogus quote context
   that re-pairs every `'` after it — one new apostrophe before a
   seed section silently breaks the RS-AT description run a
   thousand lines later. The rule: NO apostrophes in schema COMMENT
   text (write "the compute-side figure", never "the compute's"); a
   literal-run gate failing right after a comment-only edit means
   the parity flipped, not the literals moved.
   (b) **a read-time derivation is not a stored truth** — the P227
   `box13_out_of_scope` was DERIVED at serialization time from an
   identity the compute wrote; legacy rows (columns that landed as
   DEFAULT 0 with no backfill) silently satisfied the same identity
   shape and got a FALSE disclosure. When a disclosure depends on
   PROVENANCE (who wrote these values, under which rung), persist
   what the producer already computes — the
   `legacy_fallback_rows`/P120 precedent: a stored DEFAULT 0 is the
   honest "never computed"; a derivation cannot know.

## 1. Survey what survived the recycle (the P39/P63 doctrine)

The sandbox can be recycled between messages; different layers survive
different times. Before rebuilding anything, check — a survived layer is
minutes saved:

```bash
ls /home/z/my-project/ledgersg                       # the repo (usually gone)
ls /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/pg_ctl   # PG binaries
ls /home/z/my-project/pg/deb/*.deb | wc -l           # the deb cache (survives)
ls /home/z/my-project/pg/data/PG_VERSION             # PG data (may be stale)
ls /home/z/redis/root/usr/bin/redis-server           # Redis build
ls /home/z/my-project/ledgersg/apps/backend/.venv    # the venv
ls /home/z/my-project/ledgersg/apps/web/node_modules # node_modules
ls /home/z/.cache/ms-playwright/                     # chromium builds
```

The four observed recycle shapes (all walked live, sessions 76–188):

- **Full survival** (the best case — the P84/P186 sessions' shape): PG
  running with data, Redis PONG, venv + node_modules + chromium intact,
  the stack still up — go straight to §7, then run the §8 readiness
  gate BEFORE touching anything (the P84 session's own lesson: the
  survived host is where a time-dependent test defect surfaces — the
  P83 overdue-sweep test passed at its authoring hour and failed on
  the survived host hours later; the baseline re-run is the detector.
  The P186 session's own shape: even both dev servers + the substrate
  survived — the probe alone sufficed: pg_isready → Redis PONG → the
  demo login 200 → web :3000 307; zero rebuild, the whole cycle rode
  the survived stack).
- **PG partial survival** (the P39 shape): the deb cache and extracted
  root survive but `pg/data` lost its empty housekeeping subdirs
  (`pg_notify` etc.) or holds a stale cluster — re-run the setup script
  (§2); it re-extracts idempotently and re-initdbs as needed.
- **PG partial survival, the 2026-12-23 P297 shape** (the deeper cut,
  walked live this session): the data directory itself survives WITH
  the databases intact but the recycle dropped NINE runtime
  subdirectories (`pg_notify`, `pg_stat`, `pg_stat_tmp`, `pg_serial`,
  `pg_snapshots`, `pg_subtrans`, `pg_twophase`, `pg_commit_ts`,
  `pg_replslot`, and — the one `pg_ctl` reports last, after the
  recovery loop looks healthy — `pg_tblspc`); `pg_ctl start` answers
  "could not open directory" FATALs, one per missing dir. The fix is
  NOT a re-initdb (that would lose the databases): recreate each
  missing directory with mode 700 in `pg/data`, then `pg_ctl start`
  again — the cluster recovers with both databases, the rung ledger,
  and the canonical substrate intact (the demo login answered 200 on
  the first boot after recovery). The recovery took minutes; a
  re-initdb + re-rung walk would have taken an hour. The tell: each
  FATAL names one directory — keep restarting until the FATAL list is
  empty (the last one to surface was `pg_tblspc`, three attempts).
- **Full wipe**: everything gone — run every section below.
- **PG process-alive/socket-dead** (the 2026-12-29 P326 shape, walked
  live): the postmaster PROCESS survives between sessions (double-fork
  daemonized) but its listen sockets do NOT — `pg_isready` answers
  "no response" on both the TCP port and the socket directory while
  `ps` shows the postmaster + its background workers alive and
  `/home/z/redis`'s daemon answers PONG on the socket (the classic
  mixed-survival posture). The recovery: send the stale postmaster a
  FAST shutdown (`kill -INT <pid>` — its `postmaster.pid` may already
  be gone or must be removed), wait for the process to exit, then a
  normal `pg_ctl start -D /home/z/my-project/pg/data` — the databases,
  the rung ledger, and the substrate all survive (verified at
  v1.2.106 this session). Do NOT re-initdb on this shape; do NOT
  delete `postmaster.pid` of a RUNNING postmaster and then try to
  start a second one (the shared-memory FATAL is the guard — stop the
  old one first).
- (The historical third shape — repo-only loss with services alive —
  folds into full survival: `git pull` when the local repo exists, or
  re-clone per below.)

If the repo itself is gone, re-clone it first (the remote is the source
of truth; local uncommitted work does not survive):

```bash
git clone https://github.com/nordeim/ledgersg.git /home/z/my-project/ledgersg
cd /home/z/my-project/ledgersg && git log --oneline -1   # confirm the base
```

## 2. PostgreSQL 17 (rootless, via the repo's own script — the authoritative path)

(P147 consolidation note: the repo's setup-script pairs were
consolidated — the older `docs/env-leg-{redis,venv,web}.sh` wrappers
and the other-home `docs/setup_pg.sh` variant were REMOVED; the
surviving set is `docs/setup_pg_z.sh` +
`docs/setup_leg_{pg,redis,venv,web}.sh`, all idempotent and
error-typed. A historical session record may still name the removed
scripts — they are the pre-P126 generation.)

**Do not hand-roll initdb.** `docs/setup_pg_z.sh` is the documented,
idempotent installer (per `skills/rootless-postgresql/SKILL.md`, adapted
to this repo's contract: prefix `/home/z/my-project/pg`, port 5432,
role `postgres`/`postgres`, db `app_db`). It handles deb re-extraction,
data-dir init, `pg_hba` password auth, and startup:

```bash
cd /home/z/my-project/ledgersg
export PATH=/home/z/my-project/pg/root/usr/lib/postgresql/17/bin:$PATH
# if a stale/half-alive data dir exists, stop it first:
pg_ctl stop -D /home/z/my-project/pg/data -m immediate 2>/dev/null
rm -rf /home/z/my-project/pg/data          # the script re-initdbs
bash docs/setup_pg_z.sh
# → "[pg] ready: postgresql://postgres:postgres@127.0.0.1:5432/app_db"
```

If the script prints `[pg] already running` but connections fail, the
stale data dir is confusing its guard — stop, wipe `pg/data`, re-run.

## 3. Roles, databases, and the SQL-First schema (§4 of DEPLOYMENT.md)

The schema is the source of truth (never `makemigrations`, never
`manage.py migrate` for the domain schema; the models are unmanaged
mirrors). Create the repo's roles and BOTH databases — the dev DB for
the dev servers, `test_ledgersg_dev` for pytest:

```bash
export PGPASSWORD=postgres
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE ROLE ledgersg LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;"
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE DATABASE ledgersg_dev OWNER ledgersg;"
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE DATABASE test_ledgersg_dev OWNER ledgersg;"

cd apps/backend
export PGPASSWORD=ledgersg_secret_to_change
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev      -f database_schema.sql
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f database_schema.sql

# the verification (DEPLOYMENT §4's own numbers; the auth_-excluding
# form — a pytest-touched volume carries the --reuse-db residue
# `core.auth_group`/`core.auth_group_permissions` and the unfiltered
# form reads 50, false-alarming the fresh-load check — the P299
# parity-gate scoping precedent, the wave-3 register's row 22):
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
# 48 (47 product tables + the 1 domain view — P91's derivation + the P244 ledger rung + the P249 coverage rung + the P251 logout-scoping rung)
# account-security token tables; P102 adds core.consent_record;
# P104 adds core.pdpa_breach_log; P136 adds core.totp_device +
# core.totp_recovery_code — the MFA/TOTP rung v1.2.31; the P137 step-up rung v1.2.32 adds two columns only; the P186 rung v1.2.51 adds gst.reminder_delivery; the P189 rung v1.2.52 adds gst.retained_asset; the P197 rung v1.2.56 adds core.email_outbox; the P239 rung v1.2.78 adds gst.settlement_allocation — the FIRST new table since P197; the P240 rung v1.2.79 adds core.uen_claim)
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;"
# 158 (the P285 RLS purge rung — the invoicenow_coverage DELETE policy; the P89 §17b policy set + the P101 auth-namespace policies + the P244 ledger's ONE §17b SELECT policy + the P249 coverage ledger's three org-scoped policies + the P251 revoke rung's three §17b policies — the in-step census 48/157
# P102 consent-record org-scoped set + the P104 breach-log set + the
# P131/P132 trigger-era re-derives + the P136 totp pair's three-per-table
# policy set + the P139 webauthn pair's three-per-table policy set —
# 3 × 4 MFA-family tables — + the P186 outbox rung's four §17b
# reminder_delivery policies + the P189 retained-asset rung's four
# §17b policies + the P197 email-outbox rung's four §17b policies)
# — P91/P101/P102/P104/P136/P186/P189/P197)
```

The schema file's §15 provisions `ledgersg_app` itself with the
documented placeholder password — exactly what the RLS tests expect.
The dev DB also needs the Django framework tables (the §15c block is in
the schema file; the dev server's `manage.py migrate` below completes
`public`) and the app-role grants:

```bash
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tA -c "
GRANT USAGE ON SCHEMA core, coa, gst, journal, invoicing, banking, audit TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA core, coa, gst, journal, invoicing, banking, audit TO ledgersg_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA core, coa, gst, journal, invoicing, banking, audit TO ledgersg_app;"
```

**P199 (the session-403 live find — run the blanket grant, then re-REVOKE
the statutory set):** the block above re-grants `DELETE` on EVERY domain
table — silently defeating the schema §15's statutory REVOKEs
(`REVOKE DELETE ON gst.return, journal.entry FROM ledgersg_app` and
`REVOKE UPDATE, DELETE ON audit.event_log` — the p119 immutability
belt-and-braces). On a fresh rebuild the first pytest run fails EXACTLY
ONE row (`test_app_role_cannot_delete_statutory_rows`) until the REVOKEs
are re-applied. After the grant block, on BOTH databases:

```bash
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tA -c "
REVOKE UPDATE, DELETE ON audit.event_log FROM ledgersg_app;
REVOKE DELETE ON gst.return FROM ledgersg_app;
REVOKE DELETE ON journal.entry FROM ledgersg_app;"
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -tA -c "
REVOKE UPDATE, DELETE ON audit.event_log FROM ledgersg_app;
REVOKE DELETE ON gst.return FROM ledgersg_app;
REVOKE DELETE ON journal.entry FROM ledgersg_app;"
```

**P294 (the session-594 live find — the trio is NOT enough: restore the
FULL §15 posture after the blanket grant):** the P199 rider closes only
the THREE statutory rows. The blanket grant also silently defeats
ELEVEN further §15/rung grant postures — the v1.2.72 reference-table
quartet (no DELETE on `core.app_user`; read-only `core.currency`,
`coa.account_type`, `coa.account_sub_type`), the p239/p240/p241
no-DELETE trio (`gst.settlement_allocation`, `core.uen_claim`,
`core.filing_break_glass`), the p244 rung-ledger SELECT-only
(`core.schema_rung_history`), the P286/D1 six-auth-table DELETE family,
and the `core.session_revoke` + `gst.invoicenow_coverage_document`
no-DELETE pair. The signature (walked live, session 594): the first
baseline fails EXACTLY those 11 grant-posture rows
(`test_reference_table_grants_p229` ×4, `test_app_role_lane_p276` c7/c9,
`test_rung_v1_2_98_p286` d1, `test_schema_rung_history_p244` a4, the
p239/p240/p241 a3/a7 rows) until the schema's own full REVOKE/narrowing
set is re-applied. The honest fix — re-apply EVERY schema-inline
REVOKE + narrowing GRANT on BOTH databases (this is the schema's own
§15 final posture, verbatim):

```bash
for DB in ledgersg_dev test_ledgersg_dev; do
psql -h 127.0.0.1 -U ledgersg -d "$DB" -tA -c "
REVOKE UPDATE, DELETE ON audit.event_log FROM ledgersg_app;
REVOKE DELETE ON gst.return FROM ledgersg_app;
REVOKE DELETE ON journal.entry FROM ledgersg_app;
REVOKE DELETE ON core.app_user FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON core.currency FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON coa.account_type FROM ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON coa.account_sub_type FROM ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON core.filing_break_glass TO ledgersg_app;
REVOKE DELETE ON core.filing_break_glass FROM ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON core.uen_claim TO ledgersg_app;
REVOKE DELETE ON core.uen_claim FROM ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON gst.settlement_allocation TO ledgersg_app;
REVOKE DELETE ON gst.settlement_allocation FROM ledgersg_app;
GRANT SELECT ON core.schema_rung_history TO ledgersg_app;
REVOKE INSERT, UPDATE, DELETE ON core.schema_rung_history FROM ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON gst.invoicenow_coverage_document TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON core.session_revoke TO ledgersg_app;
REVOKE DELETE ON core.session_revoke FROM ledgersg_app;
REVOKE DELETE ON core.totp_device FROM ledgersg_app;
REVOKE DELETE ON core.totp_recovery_code FROM ledgersg_app;
REVOKE DELETE ON core.webauthn_credential FROM ledgersg_app;
REVOKE DELETE ON core.webauthn_challenge FROM ledgersg_app;
REVOKE DELETE ON core.password_reset_token FROM ledgersg_app;
REVOKE DELETE ON core.email_verification_token FROM ledgersg_app;"
done
```

(An alternative that needs no rider at all: SKIP the blanket grant
block entirely on the TEST database — the schema load itself already
provisions `ledgersg_app` with the correct full posture, and the RLS
tests connect as `ledgersg_app` against `test_ledgersg_dev`. The
blanket grant is only needed on the DEV database for the dev servers'
framework-migrate convenience. The rider above is the belt-and-braces
shape that keeps both databases byte-identical in posture.)

### 3a. The P333 / session-671 rebuild notes (the steps that cost a gate run)

On a fully recycled sandbox (2026-12-30) §1–§7 ran verbatim and the stack
came up, with five deviations worth knowing:

1. **The app role's dev-parity password.** A bare `psql -f database_schema.sql`
   load leaves `ledgersg_app` with whatever password the §15 block minted on
   that host; the 13 direct-connection RLS tests connect as `ledgersg_app`
   with the documented parity literal. Symptom: `pytest` stops with
   `password authentication failed for user "ledgersg_app"`. Fix (the
   DEPLOYMENT §2 quick path already carries it — do not skip it):

   ```bash
   PGPASSWORD=postgres psql -h 127.0.0.1 -U postgres -d postgres -c \
     "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';"
   ```

   It is cluster-wide (one statement covers both databases).
2. **`LOG_DIR` — through the daemon's environment, never through `.env`.**
   `/var/log/ledgersg` is not writable on this sandbox class; the API still
   boots but logs nowhere useful. Keep `.env` at the documented default (the
   production-boot test `tests/security/test_production_boot_p11.py` reads
   `LOG_DIR` through the same decouple `.env` and asserts the default) and
   pass the override when you start the daemon:

   ```bash
   cd apps/backend && mkdir -p logs
   LOG_DIR="$PWD/logs" python3 ../../scripts/daemonize.py backend /tmp/backend.log \
     "$PWD" .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload
   ```

   (Exporting `LOG_DIR` for the pytest shell does not help: decouple reads the
   repository `.env` for the settings module regardless of the shell.)
3. **`PG_BIN` for the whole suite.** `tests/security/test_populated_upgrade_drill_p313.py::TestTheDrillFailClosedP313::test_a3_a_failed_probe_never_answers_parity`
   calls the real drill's `main()`, which exits 2 with a bare `SystemExit` when
   `psql` is not reachable, and the two real-PG drill rows skip without it.
   Export the binary's full path (and, to run those two rows instead of
   skipping them, `PGPASSWORD` for the `ledgersg` role):

   ```bash
   export PG_BIN=/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql
   export PGPASSWORD=ledgersg_secret_to_change   # optional: un-skips the drill rows
   ```
4. **Run the gates one at a time; the test database persists.** The suite's
   `django_db_setup` is overridden to "use the existing `test_ledgersg_dev`"
   (no fresh clone per run), so residue from an interrupted or overlapping run
   stays there. The outbox dispatch tests claim EVERY pending
   `core.email_outbox` row — four rows left behind while pytest and the e2e
   runner executed at the same time made five of those tests read `5 == 1`.
   Clean with `DELETE FROM core.email_outbox o WHERE o.user_id IS NOT NULL AND
   NOT EXISTS (SELECT 1 FROM core.app_user u WHERE u.id = o.user_id)` as the
   `postgres` role, then run pytest alone, e2e alone.
5. **Open the web app as `http://localhost:3000`, not `127.0.0.1:3000`.** Since
   P333 the cookie-bearing auth endpoints refuse a browser request whose
   `Sec-Fetch-Site` is `cross-site`; `127.0.0.1:3000` → `localhost:8000` is
   cross-site, so a scripted login against the IP-originated page times out
   on the dashboard wait. The e2e runner already uses `localhost`.

Path note: this sandbox exposes the workspace both as `/home/z/my-project`
and as a `/home/z/projects/<draft-id>/` mount — the scripts' hard-coded
`/home/z/my-project/...` paths resolve; use them verbatim.

Gate chain used for the baseline and the final run (pytest → ruff ×3 → mypy
×2 → atomic lint → vitest → tsc → eslint; `make` targets need the venv on
`PATH`): run each leg from `apps/backend` with `DB_NAME=test_ledgersg_dev
DB_USER=ledgersg DB_PASSWORD=ledgersg_secret_to_change DB_HOST=127.0.0.1
DJANGO_SETTINGS_MODULE=config.settings.testing` exported, and put
`apps/backend/.venv/bin` on `PATH` first. The mobile-navigation contract:
`node scripts/mobile-nav-audit.js` (17/17 expected) and the Playwright
`mobile-nav` project (`npx playwright test --project=mobile-nav`, 4 passed
+ 7 backend-gated skips without `E2E_API_URL`).

### 3b. The P334 / session-673 rebuild notes (a FULL rebuild on a bare sandbox)

§1–§7 ran verbatim on a workspace with nothing but `upload/` (the
four legs daemonised in parallel — PG 17.12 in ~1 min, Redis from source
in ~6, the venv, `npm install` + chromium-1208), then the §3 role/DB/
schema/posture sequence, `ALTER ROLE ledgersg_app … PASSWORD
'CHANGE_ME_IN_PRODUCTION'`, the framework migrate, both daemons and the
substrate. The baseline on the UNMODIFIED tree measured **pytest
5627/0/0** (524 s) and the mobile-nav live audit **17/17** — the §8
readiness numbers for the P333 tree. Nine lessons worth keeping:

1. **The schema load's own guard is value-blind no more — but probe it
   the same way.** The P332 `\if :{?ledgersg_force_reload}` took the
   force branch for `=0`/`=false`; the P334 fix nests the value check.
   The idiom that proved it needs no schema load at all — a psql
   `\if` probe against the test database:
   `printf '\if :{?v}\n  \echo BRANCH\n\endif\n' | psql -v v=0 -d test_ledgersg_dev`.
2. **The bind mount makes `/home/z/my-project` and the
   `/home/z/projects/<draft-id>/` mount the SAME inode** — the scripts'
   hard-coded paths resolve to the clone. Do NOT `ln -s` one onto the
   other: the symlink lands INSIDE the repo as an untracked
   `ledgersg/ledgersg` self-reference (caught by `git status`).
3. **Measure the mobile drawer in a real browser, below 768px.** The
   P59 contract spec passes at every fixed tall viewport while the
   drawer's content overflows in phone LANDSCAPE — the probe that found
   it: `setViewportSize({ width: 667, height: 375 })`, open the drawer,
   read `aside.scrollHeight` vs `clientHeight` and `getComputedStyle(aside).overflowY`,
   then `elementFromPoint` at each nav link's centre after
   `scrollIntoViewIfNeeded`. At 780px the `md:` breakpoint hides the
   toggle (the persistent sidebar) — stay under 768. The standing
   contract is now `e2e/mobile-nav-geometry-p334.spec.ts`.
4. **`eslint .` OOM-kills (exit 137) with both dev servers resident.**
   The sandbox's 8 GB is shared with a 5 GB harness process that is not
   yours (leave it). Run the gate in two halves under a bounded heap:
   `NODE_OPTIONS=--max-old-space-size=1400 npx eslint src` then
   `… e2e scripts playwright.config.ts eslint.config.mjs next.config.ts vitest.config.ts`.
   `npx tsc --noEmit` fits as-is.
5. **A test file is "clean" only after BOTH mypy ratchets.** The tests
   ratchet is shrink-only (3428): a new file with unannotated helpers
   grows it one finding at a time — annotate `-> None`, every param
   (`monkeypatch: pytest.MonkeyPatch`, `tmp_path: Path`), import
   `collections.abc` names under `TYPE_CHECKING` (ruff TC003), and use
   pytest's `tmp_path` over `mkdtemp` (the p294 row leaked a dir per
   run). `ruff check --fix` is safe for I001/F401 ONLY — never let it
   rewrite an exception class name (it once substituted a class that
   does not exist for a blind-except `noqa`).
6. **A RED that stays green on revert is not a repro.** The widened
   P159 lint reported `PaymentService.allocate`; the first "fix" (a
   310-line re-indent) was reverted after the test passed WITH and
   WITHOUT it — `allocate` is `@transaction.atomic()`-decorated and the
   lint's depth walk saw `with`-blocks only. Always prove RED by
   reverting the fix before claiming the defect.
7. **Run the FULL suite before pinning a count — and pin what it reports.**
   Every per-wave targeted run was green; the first full run measured
   5688/10 — nine sibling pins in files no targeted run had touched
   (P147/P140's "the re-auth failure increments the account counter",
   P237's settings TEXT pin, P207's guide-head byte window). After each
   wave, `grep -rn` the changed symbol across `tests/` and run every file
   that names it; before the commit, the full suite. The count comes from
   `pytest --collect-only` (no DB needed), never a hand tally — the
   manifest had been pinned one high. A count re-pin is NOT a blanket
   replace: the poster's comma-formatted note and the Hostinger drill-row
   summand (`total - 1`) are pinned arithmetic, and
   `tests/security/test_corpus_pins_p228.py` catches both.
8. **A row that passes alone and fails in the suite is a logging orphan
   until proven otherwise.** `django.setup()` is idempotent for the app
   registry, NEVER for logging: the testing profile's
   `disable_existing_loggers: True` (now `False` — P334/F9) let any
   in-process setup (`tests/peppol/…p81` loading `scripts/seed_beat_tasks.py`)
   disable every pre-existing logger for the rest of the session, so
   later `caplog` rows saw nothing. The trace that named the culprit in
   one run: a throwaway plugin (`PYTHONPATH=/tmp/x pytest -p logprobe`)
   whose `pytest_runtest_teardown` hook appends each logger's `disabled`
   plus the root handlers after every test to a file — diff consecutive
   states, the first transition is the polluter. Capture on the logger
   ITSELF (a handler attached to `logging.getLogger("common.views")` — the
   P161 idiom) and add a positive control so an "assert not logged" row
   can never pass vacuously.
9. **A RED must fail on the assertion under test, not on an accident.**
   F9's seed-script row first went red on a `FileNotFoundError` — its
   `SEED_SCRIPT` path was wrong (`Path(__file__).parents[2]` is
   `apps/backend`; the repo root is that path's `.parents[1]`). It only
   surfaced because the row STILL failed after the fix. Read the RED's
   traceback line before recording it, and re-measure RED by reverting the
   fix; a row that stays red after a correct fix means the RED was never
   the defect.

### 3c. The P335 / session-675 notes (a persisted environment — the lessons of a review wave)

The environment survived from session 673 (PG 17.12, Redis, the venv,
both daemons): nothing was rebuilt, and the first act was to confirm
that — `ss -ltnp` for :5432/:6379/:8000/:3000, `curl /api/v1/health/`,
then RESTART the backend daemon (`--noreload` means a running daemon
serves the pre-wave code; the Next dev server recompiles on request and
needs nothing). The baseline on the pulled tree measured **pytest
5700/0/0** and the mobile-nav live audit **17/17**. Nine lessons worth
keeping:

1. **A reviewer's claim is a hypothesis — confirm or refute it by
   execution, then pin the verdict.** Two headline claims did not
   survive: "the schema file's populated-database guard is not
   self-enforcing" (refuted — `\set ON_ERROR_STOP on` sits in the
   file's own header at line 69; a scratch-database rehearsal with NO
   command-line flag exited 3 and the sentinel survived) and "the
   drawer's reverse focus wrap is a dead key" (refuted — the org menu
   precedes Log out in DOM order; Chromium Shift+Tab landed on Log out).
   Both verdicts are pinned (the rehearsal re-aimed at the README load
   shape; the e2e reverse-wrap row), so a later change that WOULD
   create the defect fails the suite instead of a reader's memory.
2. **jsdom is a poor oracle for focus movement.** user-event runs its
   own Tab navigation over the accessibility tree and does not model a
   trap's `preventDefault()` + `.focus()` the way a browser does — the
   first trap row "passed" before any fix existed. Pin the DOM facts in
   vitest (the `inert` attribute, the class contract) and put the
   behavioural proof in Playwright
   (`e2e/mobile-nav-geometry-p334.spec.ts`).
3. **Mutation-check every new pin — and run the pass as a SCRIPT with
   an atomic apply + a `finally` restore.** Drop the fix line, expect
   RED, restore. Run as a per-mutation script over every row (11 backend
   + 11 web killed; one expected-green, below). The pass paid for
   itself twice: (a) the P334 `g1d` vacuity (green with the view hunk
   reverted); (b) a REAL defect the review had missed — a retry's
   success cleared a LATER arm's captured payload (its Verify became a
   silent no-op; both lanes). A mutation that stays GREEN is either a
   vacuous pin or an unobservable claim: write down which. (The P334
   "clear on success" is unobservable by construction.) My first script
   asserted the SECOND anchor's count after applying the FIRST
   replacement and died before its `try/finally` — leaving a half-
   mutated JSX file in the tree; count every anchor before writing
   anything, and restore in `finally`.
4. **A route-mocked backend cannot drive the reports page** — the
   client crashes on `outstanding_total` before any dialog renders.
   Measuring the F7 dialog's REAL geometry needed the real stack plus
   a temporarily seeded draft F7 row (`psql` insert; the id saved to a
   scratch file and the row deleted after the measurement).
5. **The cross-site guard's CORS verdict must be the library's own.**
   `from corsheaders.conf import conf` is the accessor in
   django-cors-headers 4.9.0 (there is no `get_settings()`); the
   middleware reads that singleton, so the guard and the middleware
   cannot disagree. The library compares scheme + netloc EXACTLY — an
   uppercase `Origin` is refused (parity over leniency; browsers send
   lowercase). Under the development profile the explicit
   `CORS_ALLOWED_ORIGINS` knob BINDS (unset = allow-all), so the dev
   `.env`'s `http://localhost:3000,http://127.0.0.1:3000` list is what
   lets the dev pair through the arm — not the allow-all posture.
6. **A `trap '…' EXIT INT TERM` without `exit` swallows the signal.**
   bash runs the EXIT trap on fatal signals anyway; listing INT/TERM
   REPLACES the default terminate action, so a SIGTERM to a running
   seed ran on (measured: exit 0 after the child finished). `trap '…'
   EXIT` alone terminates (143). Prove a trap by extracting the
   script's OWN line into a three-line harness and sending SIGTERM.
7. **`react-hooks/set-state-in-effect` is a gate, not advice.** A
   one-shot focus return wants a REF raised in the event handler and
   spent by an effect keyed on the state that gates the DOM
   (`isSubmitting`) — no `setState` inside the effect body.
8. **Re-run the static gates after the LAST edit.** The SIM117
   merged-`with` and the effect rule above both surfaced only in the
   final pass, after every feature row was already green.
9. **Measure the counts before re-pinning anything** —
   `pytest --collect-only -q`, `npx vitest run`, `npx playwright test
   --list` (5943 / 1518 in 191 files / 94 = 75 chromium + 19
   mobile-nav). The matrix change is proven the same cheap way:
   `PLAYWRIGHT_PROJECTS=all npx playwright test --list
   e2e/mobile-nav-ci.spec.ts e2e/mobile-nav-geometry-p334.spec.ts`
   must print the rows under firefox, webkit, Mobile Safari AND
   mobile-nav, and NOT under Mobile Chrome.

## 3d. The P336 session's working sandbox configuration (session 677 — the exact layout this sandbox ran)

The validated end-state of the 2026-12-31 P336 rebuild (the plan's own
baseline was measured on it). Every path below is REAL for this host —
replace them only when the prefix differs.

- **PostgreSQL 17 rootless** under `/home/z/my-project/pg/root` (the
  data dir `/home/z/my-project/pg/data`, port 5432, superuser
  `postgres` / `postgres` over TCP scram). The binaries live at
  `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin` — this is the
  `PG_BIN` the pytest recipe below exports. `bash docs/setup_pg_z.sh`
  (with the default `PG_BASE`) reproduces it; it ends
  `[pg] ready: …`.
- **Databases**: `ledgersg_dev` + `test_ledgersg_dev`, both loaded from
  `apps/backend/database_schema.sql` as the superuser
  (`-v ON_ERROR_STOP=1`; the P332 guard refuses a populated database).
  The census at v1.2.108 is **48 domain objects / 158 RLS policies** on
  EACH database. The runtime role is `ledgersg_app` with the
  `.env.example` password convention (`CHANGE_ME_IN_PRODUCTION` in dev;
  the schema provisions the role NOLOGIN — the `ALTER ROLE … WITH LOGIN
  PASSWORD` step is mandatory or the RLS families fail 28 rows).
- **Redis 7.2.5** built from source (`docs/setup_leg_redis.sh`) under
  `/home/z/redis/root/usr/bin/redis-server`, daemonized on **6379**,
  data dir `/home/z/redis/data`; the socket probe answers `+PONG`.
- **The Python venv** at `apps/backend/.venv` (Python 3.12, Django
  6.0.11 per the pyproject pin; `pip install -e ".[dev]"`).
- **node_modules + Playwright Chromium 1208** in `apps/web`
  (`npm install && npx playwright install chromium`).
- **The dev servers**: the API on **8001** via
  `apps/backend/.venv/bin/python manage.py runserver 127.0.0.1:8001`
  and the web dev server on **3000** (`npm run dev`), with
  `NEXT_PUBLIC_API_URL=http://localhost:8001` in `apps/web/.env.local`
  (keep the same hostname form on both sides).
- **The pytest recipe** (the canonical bare form — it collects `tests/`
  AND `apps/*/tests/` + `common/tests/`):
  ```bash
  cd apps/backend && PG_BIN=/home/z/my-project/pg/root/usr/lib/postgresql/17/bin \
    .venv/bin/python -m pytest -p no:cacheprovider
  ```
  (`make test` from `apps/backend` is the same invocation.) **P339/A1 —
  the recipe no longer exports `PGPASSWORD`.** The P336–P338 form of
  this line exported `PGPASSWORD=CHANGE_ME_IN_PRODUCTION` — the
  `ledgersg_app` role's password — while nine drill families and the
  rung stamper/applier scripts read that variable as the OWNER role's
  password for `psql -U ledgersg`, and three more rows read a bare
  `PG_BIN` assuming it named the psql BINARY. On a sandbox built
  exactly per §3 (`ledgersg` / `ledgersg_secret_to_change`, `PG_BIN`
  the directory) that recipe measured **20 failed, 5968 passed** on the
  untouched P338 tree — the P336–P338 sandboxes' green runs mean their
  `ledgersg` role carried the app-role password, a drift the suite
  could not see. The tests now take the owner credential from the
  suite's own `settings.DATABASES` (`tests/_pg_seams.owner_env()` /
  `owner_password()` / `owner_user()`) and resolve psql through the
  dual-tolerant `psql_binary()` / `require_psql()` seams; the standing
  gate `tests/security/test_pg_credential_seam_p339.py` pins the class
  (two AST walks + two live child-pytest proofs). Exporting either
  variable is now harmless — the suite is green under every shape.
- **The gates list** (all green on this sandbox): `ruff check .` from
  `apps/backend`; `ruff check --select E501,I001,W,N apps common config
  tests`; `make lint-mypy` + `make lint-mypy-tests` (the shrink-only
  ratchets); `npx vitest run`; `npx tsc --noEmit`; `npm run lint` with
  `NODE_OPTIONS=--max-old-space-size=1400` when the dev servers are
  resident; `npx playwright test`.

### 3e. The P339 / session-683 rebuild notes (a bare z.ai draft-project sandbox — the layout finding + the ordering lesson)

This session's host was a freshly recycled z.ai sandbox whose draft
project directory is ALSO bind-mounted at `/home/z/my-project` — so
the documented layout needs NO symlink: the clone at
`/home/z/projects/<draft-id>/ledgersg` IS `/home/z/my-project/ledgersg`
(`readlink -f /home/z/my-project` answers itself; the two paths share
inodes). Three lessons that cost time this session:

1. **Do not `ln -s` the documented path into place before checking.**
   A `ln -sfn <repo> /home/z/my-project/ledgersg` on such a host lands
   INSIDE the repo as a self-referencing `ledgersg/ledgersg` symlink —
   `git status` shows an untracked `ledgersg` entry and a `git add -A`
   would commit it. Check `ls -la /home/z/my-project/` first; if the
   directory already holds the clone, nothing is needed.
2. **Start the API daemon only after Redis answers `+PONG`.** The three
   install legs run well in parallel (`docs/setup_leg_redis.sh`,
   `setup_leg_venv.sh`, `setup_leg_web.sh` as three background jobs),
   but the API's first requests 500 (`internal_error` on `/health/` and
   login) in the window before Redis is up — the membership cache and
   the health probe both need it. It self-heals without a restart; probe
   with the socket PING (§4) before `daemonize.py backend`.
3. **The schema load is clean as the superuser with
   `-v ON_ERROR_STOP=1` on both databases** (48/158 each); the dev
   server runs as `ledgersg` per `.env.example`, so the §3 blanket
   grant is NOT needed on this layout — only the
   `ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION'`
   step is mandatory (the RLS families). The framework migrate
   (`manage.py migrate --noinput`) runs once against `ledgersg_dev`
   only; `test_ledgersg_dev` is never migrated (the P62 doctrine).
4. **`next dev` writes `apps/web/AGENTS.md`** ("This is NOT the
   Next.js you know …") — it is gitignored by the repo and re-created
   on every dev-server boot; leave it alone.
5. **The recipe correction above (P339/A1)** is the one substantive
   finding of this rebuild: the documented pytest line could not go
   green on a correctly built sandbox. The suite now carries its own
   credential seam.

## 4. Redis (rootless, built from source — required)

The backend 500s every org-scoped request with `tenant_context_error`
without Redis (the membership cache). No redis in the sandbox means
building 7.2.5 from source (a few minutes; run it in the background
while the venv/npm installs run):

```bash
mkdir -p /tmp/redis-dl && cd /tmp/redis-dl
curl -sL -o redis-7.2.5.tar.gz https://download.redis.io/releases/redis-7.2.5.tar.gz
tar xzf redis-7.2.5.tar.gz && cd redis-7.2.5
make -j$(nproc) redis-server
mkdir -p /home/z/redis/root/usr/bin
cp src/redis-server /home/z/redis/root/usr/bin/

# start it (daemonized; redis-cli is not built — verify over the socket):
mkdir -p /home/z/redis/data
/home/z/redis/root/usr/bin/redis-server --daemonize yes --dir /home/z/redis/data --port 6379
python3 - <<'PY'
import socket
s = socket.socket(); s.settimeout(2); s.connect(('127.0.0.1', 6379))
s.sendall(b'*1\r\n$4\r\nPING\r\n')
print('redis PING ->', s.recv(64).decode().strip())   # +PONG
PY
```

## 5. The backend venv + the web node_modules + the matching chromium

These three are independent — run them in parallel (each takes minutes).
The backend installs the pinned stack (`django==6.0.11`,
`pytest==9.0.3`, ~120 packages); the web pulls `@playwright/test`
`^1.58.2`; the chromium download must happen AFTER `npm install`
resolves the version (a cached older build is the classic trap).
The P98 pattern that beats three sequential waits: ONE marker-driven
script daemonized per leg (each writes `/tmp/env-<leg>.done` with its
exit code — poll `cat /tmp/env-*.done` between other work):

```bash
# backend:
cd /home/z/my-project/ledgersg/apps/backend
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e ".[dev]"
.venv/bin/pip install pip-audit            # for the audit gate

# web:
cd /home/z/my-project/ledgersg/apps/web
npm install
npx playwright install chromium            # AFTER npm install — must match 1.58.2
npx playwright --version                   # 1.58.2
ls /home/z/.cache/ms-playwright/           # chromium-1208 present
```

## 6. The .env files (verbatim from .env.example — see §0 conventions)

```bash
cd /home/z/my-project/ledgersg/apps/backend
sed -e 's/^DB_HOST=localhost/DB_HOST=127.0.0.1/' .env.example > .env
mkdir -p logs
grep "^LOG_DIR" .env      # /var/log/ledgersg  (leave the documented default)

cd ../web
grep -vE "^#|^$" .env.example > .env.local
# → NEXT_PUBLIC_API_URL=http://localhost:8000
# → NEXT_OUTPUT_MODE=standalone
```

## 7. Start both dev servers + bootstrap the canonical substrate

The dev server runs Django's framework migrate once (the §15c `public`
tables — the domain schema stays SQL-First), then the API comes up
(401 on login = no demo user yet, expected on a fresh DB), then the
repo's own bootstrap script builds the canonical demo book through the
API (the same book the e2e suite and the probes expect):

```bash
cd /home/z/my-project/ledgersg/apps/backend
.venv/bin/python manage.py migrate --noinput
# P87 lesson: a bare `nohup ... & disown` does NOT survive between
# agent tool calls on this sandbox class (the process group is reaped);
# the repo's own double-fork daemonizer is the working pattern:
python3 /home/z/my-project/ledgersg/scripts/daemonize.py backend /tmp/backend.log \
  "$PWD" .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload
sleep 7
curl -s -o /dev/null -w "%{http_code}\n" -m 5 \
  -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'   # 401 first

cd /home/z/my-project/ledgersg
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
# → "[substrate] complete — the first e2e:full run has its data."

curl -s -o /dev/null -w "%{http_code}\n" -m 5 \
  -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'   # 200

cd apps/web
python3 /home/z/my-project/ledgersg/scripts/daemonize.py web /tmp/web.log \
  "$PWD" npm run dev
sleep 14
curl -s -o /dev/null -w "%{http_code}\n" -m 8 http://127.0.0.1:3000/  # 307
```

(The `manage.py check` may print `django_ratelimit.W001` — the
RedisCache detection warning; it is the known-benign standing state.)

## 7a. The e2e OOM lesson (P117, the seventh-session shape)

The sandbox survives between sessions WITH its processes — and the
dev backend keeps appending to /tmp/backend.log across all of them.
The password-reset e2e spec reads that log (`readBackendLog`:
`readFileSync` + two `.replace()` passes ≈ 3× the file size per
call, ×3 calls per test). At 150 MB accumulated over seven sessions
the worker's ~1.9 GB ceiling trips the host OOM killer — the
signature: one DIFFERENT late-suite test SIGKILLed at 0ms per run
(80/81 ×5). The fix is operational, not code: truncate the log
before an e2e run — `truncate -s 0 /tmp/backend.log` (the live
writer keeps its fd) — then `npm run test:e2e:full` is 83/83. If a
run shows `worker process exited unexpectedly (signal=SIGKILL)`,
check `ls -la /tmp/backend.log` FIRST.

## 8. The readiness gate (run this before trusting the sandbox)

The fastest proof the whole stack is correct — the numbers are the
P79-era expectations; a mismatch localizes the broken layer:

```bash
cd /home/z/my-project/ledgersg/apps/backend
.venv/bin/python -m pytest -q        # 3868 passed, 0 failed, 0 skipped (post-P216 — +13 the host-adaptation env-seam rows [the host-adaptation env-seam merge wave — the Hostinger VPS change request CR-1…CR-4 (docs/changes_merge_request_with_justifications.md, the pending upstream decision Addendum 8 records) merged upstream as four default-parity env seams: CR-4 the playwright webServer.url readiness probe honours PLAYWRIGHT_BASE_URL (the baseURL line's own expression — a hardcoded loopback probe never reuses the running server on a host where the dev server is reachable at the env URL but not at loopback, the duplicate-dev-server .next corruption class); CR-2 the testing cache LOCATION honours TEST_REDIS_URL in the same file's own P62/BE-C1 DB_NAME doctrine (os.environ.get, invocation-env-only — the CR document's config() form measurably resolves an EMPTY .env row to '' instead of the default, the decouple empty-row trap the .env.example→.env copy flow would trip); CR-1 the development ALLOWED_HOSTS honours the env seam in the base profile's own Csv() idiom (base.py:97's exact cast, the P96 loopback-pair default posture preserved); CR-3 the five live-DB DSN test files (9 sites) honour TEST_PG_HOST via the concatenation form (the {db} placeholder + the literal 5432 port untouched; the literal VPS socket path merged NOWHERE — the never-merge guard row pins that): the standing gate tests/security/test_host_adaptation_env_seams_p215.py (13 rows — the seam rows + the default-parity controls + the env-honour subprocess proofs + the never-merge guard) pins every seam to the default-parity contract (env unset → byte-identical values, the canonical/CI/docker behaviour unchanged by construction); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141; NO production behaviour change]; post-P214 — +13 the app-tier doc-truth rows [the app-tier doc-truth wave — the standing stale-live-figure sweep (the drift class P213's gate shut on the poster + Hostinger families) found the app-level operator docs: apps/backend/README.md (six stale rows — Python 3.13+ vs the pyproject's >=3.12 floor, the schema row v1.2.4 vs the header's v1.2.66, 130 NUMERIC(19,4) columns vs the live census 61, the dead pytest example path, make migrate presented as a runnable command while the target is the exit-1 SQL-First guard, the nonexistent /invoices/ endpoint row vs the real invoicing/documents/ route) + apps/backend/TESTING.md (the wrong test-DB name vs the settings' canonical test_ledgersg_dev, 'Migrations are applied' vs the --no-migrations doctrine, the tail 'Test Count: 51' vs the manifest's 3751) + apps/web/STARTUP_GUIDE.md (the foreign /home/project + /opt/venv absolute paths, the dead npm build/serve scripts, the reserved ENABLE_* flags presented as required) + apps/web/README.md (the create-next-app boilerplate — the P73 dead-surface class's last scaffold artifact): the standing gate tests/security/test_apptier_doc_truth_p214.py (13 rows — the python floor, the schema version, the numeric census, the pytest paths, the make commands + the guard, the endpoint resolution, the DB name, the migration doctrine, the tail count, the foreign paths, the npm scripts, the env block, the web README's project truth) pins the app-tier family to the live truth sources (the pyproject, the schema header, the test-DB census, the URL resolver, the Makefile, the settings' canonical DB name, the package.json scripts, the manifest); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141]; post-P213 — +9 the unpinned-surface truth rows [the unpinned-surface truth wave — the standing stale-live-figure sweep (the drift class P212's F-A closed on the docker family) found TWO more unpinned surface families: the poster's stat-tile family (the RLS-policies tile read 129 vs the live census 141, the domain-objects tile 39 vs 42, the no-JS/sr-only tests fallback 4,268 vs the manifest badge 5,142, the prov line 'sprint P178 · schema v1.2.47 · manifest 2026-12-11' + the top comment's v1.2.61 — two mutually-inconsistent stale schema versions vs the live v1.2.66, and the sprint tile + both plan links twelve waves stale at P178) + the Hostinger skill's live rows (the end-state 'backend venv (Django 6.0.10)' + the pip-install comment vs the pyproject's 6.0.11, the end-state figures pytest 3594/vitest 1312 + the §11 validated-tree manifest row + the p110 arithmetic vs the manifest's 3742/1314/86): the standing gate tests/security/test_unpinned_surface_truth_p213.py (9 rows — the census tiles + the tests fallback + the schema versions + the sprint surfaces + the Django rows + the figure rows + the p110 arithmetic) pins BOTH families to the live truth sources (the manifest, the schema header, the test-DB census, the pyproject pin, the docs/ plan register — the P84 corpus-truth doctrine extended to the surfaces the finite pinned set never covered); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141]; post-P212 — +3 the dependency-security floor rows [the dependency-security wave — the standing pip-audit posture check re-run at the P211 tree surfaced SEVEN CVEs in exactly one package, django 6.0.10 (CVE-2026-132092 the range/in-lookup SQL-injection row, -132809 and -124827 the gis pair inert here, -127929 and -119642 the admin changelist pair inert in production, -115868 truncatechars_html, -125673 UpdateCacheMiddleware — every one fixed in the same-line 6.0.11 patch release): the pyproject bump django==6.0.10 to django==6.0.11 + the venv reinstall (pip-audit re-proven 0 known vulnerabilities; npm audit 0, prod + full) + the standing gate tests/security/test_dependency_security_floor_p212.py (the CVE floor row + the manifest-venv coherence row + the floor-constant self-check); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141]; post-P211 — +13 the out-of-band security-notification wave's rows [the out-of-band security-notification wave — audit report 1's F-09 closed at last (the LOW row that waited on the owner's SMTP side through P207/P209/P210 — the AgentMail credentials arrived this session): the three notification kinds MFA_DEVICE_LOCKED (the TOTP lock + the passkey twin's lock), MFA_DISABLED (the disarm), RECOVERY_CODE_USED (the single-use consume, the body carrying the audit's own 'N codes left' count) — schema rung v1.2.66 CONSTRAINT-WIDENING ONLY (the census HOLDS at 42/141), the EmailOutbox KINDS registry widened in-step, the dispatch rides the P197 outbox seam (send_via_outbox — the availability doctrine: a delivery failure NEVER breaks the business request, the durable row stays PENDING for the drain); the notification service + the three plain-text templates + the four call sites (mfa_service's lock/disarm/consume + webauthn_service's twin lock); the production SMTP knobs (production.py reads the six config() rows — every default is Django's own, a host that sets nothing keeps the pre-P211 posture; the dev/service profiles stay console — the z_sandbox dev doctrine UNTOUCHED) + the .env.example rows + DEPLOYMENT §12.4's rewrite; the live AgentMail SMTP proof (scripts/p211_agentmail_smtp_probe.py — the SSL handshake + login + the three notification-shaped sends to the owner's own inbox + the IMAP arrival check all PASSED live, credentials env-only and shredded after)]; post-P210 — +22 the read-posture-unification wave's rows [the read-posture unification wave — the external API authorization audit's six validated findings closed: the banking 403 plain-string family joins the P209 typed envelope (X-1 — the ten sites raise the typed permission_denied, the message text unchanged so the toast UX is byte-identical); the fiscal-year list read spill retired (X-2 — the class-level CanCreateJournals gated nothing but the GET; the read joins the sibling periods posture, member-open); the GST returns read gate (X-3 — the list/detail GETs member-open, the writes keep CanFileGST at the method level, the typed refusal); the global-role seed idempotence (X-4 — schema rung v1.2.64, the five guarded INSERTs, the census HOLDS at 42/141); the guide P196 register-to-login example gains the P197 verified-gate annotation (X-5); the contact DELETE joins the P106 bodyless-204 verb contract (X-6)]; post-P209 — +28 the envelope-unification wave's rows [the envelope unification wave [F-08/R9-L1 — the JSON 404/500 fallback handlers for /api/ (every unknown sub-route and malformed-UUID path answers the typed envelope, never Django HTML) + the DRF-native envelope unification (every serializer 400 and detail-only 401-405-429 shape rides the ONE envelope; the field errors under details.field_errors) + the lock-cap operator unlock R9-L2 (the mfa_unlock_totp_device command, the reseal precedent's own shape, the audited MFA_DEVICE_OPERATOR_UNLOCK row — schema rung v1.2.63 FUNCTION + CONSTRAINT rider, the census HOLDS at 42/141) + the dashboard threshold rename R9-L8 (gst_threshold_amount becomes current_turnover; the alerts twin becomes gst_threshold_limit)]]; post-P208 — +29 the filing-seam-four-eyes wave's rows [the filing-seam four-eyes wave [audit 2's R9-M2 — the org-level maker-checker toggle require_four_eyes_filing rides the P157 policy registry: knob ON, the filing seam REFUSES reviewer==filer REGARDLESS of the member census (the strict mode; the single-user org must add a second filing-capable member, or the org manager turns the policy off — the toggle IS the documented single-user fallback); knob off/absent keeps the P154 count-based gate]]; post-P207 — +32 the MFA-policy-resolver wave's rows [the MFA-policy resolver wave [the 2026-12-13 audits' highest remaining finding closed: the org-policy MFA consult's core.organisation_setting read was RLS-invisible under the ledgersg_app role on the auth routes (the middleware sets only app.current_user_id there — the generic SELECT policy org_id = core.current_org_id() reads NULL — so the knob query returned 0 rows and the login/refresh gates passed a factor-less knob-listed member past the 14-day window: the fail-open R8-H3); the fix is the audit's own named shape — the SECURITY DEFINER resolver core.resolve_enforced_mfa_bindings (schema rung v1.2.62 FUNCTION ONLY, the census HOLDS at 42/141, the pinned search_path + STABLE, the RLS policy untouched); the resolver returns ONLY the caller's own binding rows (no cross-tenant disclosure)]]; post-P206 — +21 the file-seam-integrity wave's rows [the file-seam integrity wave [the 2026-12-13 audits' four statutory-seam escapes closed TDD-first: the IGDS escape hatch — file_return now REFUSES a non-IGDS org's nonzero box19/box21 override with the typed igds_section_requires_approval the docs always claimed (three audits live-proved the leak; the blessing tests replaced by refusal rows; the IGDS-approved identity rows unchanged); pay_return PERSISTS the declared payment_date in paid_at (the org-timezone convention) and the DETAIL read carries the payment block + paid_at; the period-create IntegrityError swallow narrows to the exact-duplicate race (the trigger's GST-P201 refusal surfaces typed — never the silent 201/0-periods skip); the journal create surface is MANUAL-only (the source_type forge closed at the API boundary); the blank UEN stores NULL (the second UEN-less org registers — the distinct-NULL UNIQUE semantics); the return_already_filed message names the real request-f7 route and the invalid-box message renders the plain value (never the Python repr); NO schema rung — the census HOLDS at 42/141, the pins stay v1.2.61]]; post-P205 — +15 the counterparty-classification wave's rows [the counterparty-classification wave [the P203 monitors' own input columns become OPERABLE, TDD-first: the contact write surfaces finally EXPOSE the model's classification flag — ContactCreateSerializer accepts is_gst_registered + gst_reg_number (the create/PATCH asymmetry closed) and ContactUpdateSerializer accepts is_gst_registered (the P201/R5-M2 silent-drop class: the monitors read c.is_gst_registered while no write surface declared it); the honest derivation (a non-empty gst_reg_number derives is_gst_registered=True when the flag is ABSENT from the payload — the number IS the registration evidence, the P201 contact_type mapping's own shape; an explicit flag always wins, the cancelled-registration edge stays operator-owned); the update path's country .upper() normalisation (the create path always uppercased — a lowercase PATCH silently de-classified the OVR belonging test c.country = 'SG'); the list row's additive is_gst_registered key; the web surfaces (the edit dialog's Country field + the GST-registered switch, the row's GST badge, the document detail's supply-class badge — the P204 form's read-side twin); NO schema rung — the columns exist since seed, the census HOLDS at 42/141]]; post-P204 — +12 the regime-evidence wave's rows [the regime-evidence wave [the P203 forward register's snapshot rows, TDD-first: schema rung v1.2.61 ADD COLUMN ONLY x5 on gst.threshold_snapshot (registration_regime + rc_imported_services_value + ovr_b2c_remote_value + ovr_global_turnover_declared + regime_alert_level — the class evidence alongside the domestic reads; the census HOLDS at 42/141) + the record_snapshot regime dispatch (the RC CY imported read / the OVR B2C slice + the declared global; the domestic columns keep their meaning for every org — zero drift) + the two API snapshot bodies' five additive keys + the quote-to-invoice conversion's supply-class carry (a REMOTE_SERVICE quote converts REMOTE_SERVICE — the class-loss rider) + the rls_smoke self-contained verify channel (the daemon-family candidates + the tail-grep resend doctrine — the token_used false-FAIL closed)]]; post-P203 — +30 the RC/OVR regime wave's rows [the ADR-P202 execution contract, TDD-first: schema rung v1.2.60 ADD COLUMN ONLY x2 — core.organisation.gst_registration_regime (the NONE/DOMESTIC/RC/OVR vocabulary, at most one class per org) + invoicing.document.supply_class (the STANDARD/IMPORTED_SERVICE/IMPORTED_LVG/REMOTE_SERVICE/LVG vocabulary — the two assessables' flags at the document grain; the census HOLDS at 42/141) + the regime monitors (compute_rc_liability — the purchase-side imported-classes read vs the S$1M 12-month threshold [IRAS e-Tax Guide GST: Reverse Charge 10th ed. section 10.1.1, cited-then-coded]; compute_ovr_liability — the sales-side B2C slice vs S$100K [the section 3.2 non-GST-registered SG-customer test] with the global figure ALWAYS operator-declared; compute_registration_liability — the regime-aware turnover-status dispatch) + the two declaration policy keys (rc_imported_services_forecast + ovr_global_turnover_declared — the P182 forecast shape verbatim) + the settings PATCH's step-up rider (the GST-critical subset) + the web registration-class card + the reports banner's regime-aware copy]]; post-P202 — +33 the standing-register wave's rows [the scope-stamped step-up windows [schema rung v1.2.59 ADD COLUMN ONLY — core.app_user.mfa_step_up_scope, report 7's R5-I2: both factor arms accept the optional registry-validated scope; the gate's coverage rule — a window covers its OWN scope plus every NON-stamped scope, and the two crown jewels (filing/role_grants) demand a window stamped for themselves; a NULL stamp keeps the shared model for the ordinary seams and re-steps-up for the stamped pair — fail-closed, additive, non-breaking; the census HOLDS at 42/141] + the lock-ladder's atomic rung + the REAL TOTP cap [report 4's N-4 + report 7's race residue: the rung pick moves INTO the conditional UPDATE as the shared Case() on the row's own pre-update lock_count — one statement, atomic per-row, in BOTH factor arms; the 10th lock lands DEVICE_LOCK_CAP_WINDOW — the device lock no longer self-clears, the recovery-code path the only self-service exit, the cap copy's promise since P194 made TRUE; the passkey arm KEEPS the 24-hour wait at its cap — no recovery codes exist there, hard-locking would brick the account] + the hint-cookie Domain knob [SESSION_HINT_COOKIE_DOMAIN — docker/README row 20's registered closure option 2; unset keeps the host-only DX posture byte-identical, set = the JS-readable session_hint morsel carries Domain= so the split-host web origin can read the marker and the pre-flight refresh survives a reload; the delete clears under the same domain; the HttpOnly refresh token stays host-only] + the mypy tests TAIL's third slice [scripts/annotate_single_line_returns_p202.py — the single-line-signature class the P199/P200 annotators never owned: 1449 ' -> None' annotations across 232 files, the pin 4314 -> 3451, the count may never grow]]; post-P201 — +53 the audit-residual wave's rows [the audits' one High closed (the IGDS file-seam gate — _derive_igds_boxes threaded through compute-initial, compute-final AND the ungated file_return seam; a non-IGDS org's FILED receipt no longer leaks the IGDS 18/20 pair; the REVIEWED box19 override meets the typed igds_section_requires_approval refusal, never a 500) + the F5↔FILED-F8 cross-type overlap guard (service + create-side + the v1.2.58 trigger rung — TRIGGER-BODY-ONLY, the census HOLDS at 42/141; F7s stay exempt per the P153 amendment contract, LIVE F8s stay re-derivable per the P196 doctrine) + the web safeRedirect guard (the backslash-blind open-redirect residual closed at all three login sites: new-URL origin-checked, backslash-refused) + the Low-cluster closes (the negative-rate typed refusal, the F8-shaped duplicate-window skip, the unknown-frequency echo-check refusal, the FORWARD monthly anchor per the P158 contract, the unified invalid_totp, the FILED-status amendment copy, the relative pagination links, the package-derived health version + the LEDGERSG_BUILD_SHA build-provenance knob, the as-filed receipt hash, the contact-role gate) + the backend Docker build-provenance batch (the compose build anchor + the Dockerfile ARG/ENV bake + the orchestrator's seamless checkout-SHA default + the health checker's fail-soft provenance parse)]; post-P200 — +2 the mirror-residual wave's rows [the CORS knob binds under development settings — the mirror's live-verified residual closed (dev's CORS_ALLOW_ALL_ORIGINS now honors the explicit CORS_ALLOWED_ORIGINS knob: allow-all OFF when set, the DX default when unset; the allowed origin reflected exactly on the live probe, the attacker origin refused with NO CORS header) + the register-flip guard (the mirror's third app bug's native vitest row, proven red-on-revert) + the mypy tests second shrink slice (the --rewrap E501 class: 159 annotations across 45 files, the pin 4473 → 4314)]; post-P199 — +3 the standing-register wave's rows [the mypy tests ratchet is BORN — the two-tree convention upgraded from “excluded” to “pinned, shrink-only”: scripts/mypy_ratchet.py gains the --tests scope + the pin scripts/.mypy_tests_baseline at the measured 4473 (the birth measure 4647 minus the fixture-typed annotator's first slice — 600 annotations across 65 files, the conftest's own fixture return types, never Any; the E501 re-wrap class stays in the register's tail) + the Makefile lint-mypy-tests gate; the count may NEVER grow]; post-P198 — +15 the probe-ladder wave's rows [the M-2 twin on the passkey arm COMPLETED — the probe ladder (schema rung v1.2.57 ADD COLUMN ONLY: core.webauthn_credential gains the three v1.2.54 totp_device ladder columns — failed_attempts/locked_until/lock_count, the census HOLDS at 42/141; the no-ceremony webauthn_required probe charges the WHOLE live credential set with the F() + conditional-UPDATE lock — the P146/F-01a doctrine, the escalating 15 min → 1 h → 24 h ladder keyed on the cumulative lock_count, the all-locked typed webauthn_locked gate with the honest wait copy — the passkey arm never names a recovery-code hatch it does not have, the finish gates the PRESENTED locked credential with the unlocked-sibling recovery path, the successful assertion resets the whole live set's ladder; the account lockout counter stays untouched — the password was right)]; post-P197 — +42 the outbox wave's rows [the standing register's email-outbox dispatcher row COMPLETED — the generic email outbox (schema rung v1.2.56: core.email_outbox + the §17b RLS pair + the issuance evidence trigger — the census 41/137/35 → 42/141/36; the queue_email service + the dispatch_email_outbox management command, claim-at-send with idempotent retries; the six send sites routed — the verification, password-reset, invitation, breach-notification and reminder sends ride the queue, the invoice multi-part keeps its own send + the queue routing row); report 1's L-1-r1's FULL CLOSURE — the verified-email gates (the login ceremony answers the same state-blind 401 for an unverified email that a wrong password answers, the calm re-mint rides the P101 machinery; the webauthn finish + the refresh typed email_verification_required join the gate; the org-creation refuses the typed email_not_verified BEFORE any seed — an unverified creator never mints tenancy); the register → verify → login chain across the scripts (rls_smoke 15 → 17 steps, the substrate bootstrap's quoted-printable token read, the e2e runner + the password-reset/email-invitations specs re-aimed)]; post-P196 — +33 the 2026-12-12 audit pair's listing/UX rows [report 2's L-02-r2 COMPLETED — the paginated GST returns list (the P24/BE-M1 additive contract: ?limit=N&offset=M answers {results, count(TOTAL), next, previous} with the deterministic -period_start, id order; without limit the response stays byte-identical {results, count}; the P28 pushdown family's fifth surface — the SQL-bounded fetch + the COUNT(*) total); report 1's L-1-r1 COMPLETED — the calm, enumeration-blind register (the SAME 201 {message} body for a fresh address [the account is created] and a taken one [nothing happens — no account, no mutation, no delivery]; NO tokens mint at register — the login ceremony is the only minting step; the web chain register → login keeps the user-visible journey unchanged; the register→login chain oracle is the documented residual, bounded by the 5/hour/IP rate limit + the account-creation trail); report 1's L-3-r1 COMPLETED — the tax-code LIST row truth (the additive is_current — the row's own truth against today, never the effective_on filter's echo — + effective_to; the default list keeps the full rate history, the P14/M-10 band-dedup stands); report 1's L-7-r1 COMPLETED — the format-only UEN disclosure (ACRA publishes no checksum — the refusal copy + the web org-creation helper disclose the scope; the audit's arbitrary-check-letter examples stay ACCEPTED, pinned by test); the P195-registered edge COMPLETED — the F8-segment re-derivation at a post-creation F5 filing (the live F8's period_start follows the FILED record under the F8's row lock; a REVIEWED F8 re-enters COMPUTED with the stamps cleared; the degenerate tail reuses the F5's own bounds — the creation clamp mirrored; FILED/AMENDED F8s never touched)]; post-P195 — +43 the 2026-12-12 audit pair's F8 statutory rows [report 2's H-06 COMPLETED — the F8 retained-asset threshold's claimed-OR-acquired conjunct (schema rung v1.2.55 ADD COLUMN ONLY: gst.retained_asset.acquired_as_going_concern — assets obtained as part of a business transferred as a going concern from a GST-registered person JOIN input_tax_claimed in the $10,000 open-market-value test; the declaration JSONB gains threshold_class_sum beside claimed_class_sum; the MES/A3PL deemed-claimed class rides input_tax_claimed itself); report 2's M-07 COMPLETED — the bounded segment + the calendar-month due date (the segment derives from FILED/AMENDED only, bounded by the deregistration date — a future DRAFT can no longer move it past the end; the typed outstanding_returns_unfiled refusal at creation AND finalization — the IRAS 'file all outstanding GST returns' order; the due date ONE CALENDAR MONTH preserving the day, month-length clamped — 14 Nov → 14 Dec, the IRAS liquidation example, not the following month's end); report 2's M-10 COMPLETED — the review invalidation on evidence mutation (a REVIEWED F8 that gains/loses a schedule row or re-states its declarations returns to COMPUTED with the reviewer stamps cleared — the P158 precedent: the stamps die with the status they certify; the trg_audit_gst_return row lands the evidence); report 2's L-01-r2 COMPLETED — the box1_box6_routed checklist truth (BOTH boxes must carry figures — the pre-fix item read routed on Box 1 alone; the 9% reconciliation observation + the override-reason rider for divergent histories)]; post-P194 — +66 the 2026-12-12 audit pair's auth/session rows [report 2's H-05 COMPLETED — the header-gated refresh-body split (the four token-minting surfaces render tokens.refresh ONLY for the explicit X-LedgerSG-API-Client: v1 header; the browser envelope carries access + access_expires only — the cookie serves rotation; the refresh + logout views honour the body refresh field only with the same header); report 2's M-05 COMPLETED — the forced-reset re-check at refresh (a flagged user's refresh BLACKLISTS the presented token and answers the typed 401 password_reset_required, never the successor); report 2's M-04 COMPLETED — the state-blind passwordless begin (locked/flagged/inactive/passkey-less/unknown emails answer the same shape; the gates fire at the assertion finish, after the proof identifies the caller); report 2's M-09 COMPLETED — the guarded WebAuthn pre-check (malformed authenticatorData — invalid base64, undersized, oversized — answers the typed 400 webauthn_verification_failed, never a 500); report 2's M-08 COMPLETED — the central step-up scope registry + the five new gates (passkey removal, org deactivation, GST registration, the conditional GST-settings subset, bank details — the P150 tier doctrine binds each); report 1's M-3 COMPLETED — the TOTP escalating-lock ladder (15 min → 60 min → the 24-hour cap on the cumulative core.totp_device.lock_count, schema rung v1.2.54 ADD COLUMN ONLY — the census HOLDS at 41/137/35; at lock_count ≥ 10 the mfa_locked answer carries the recovery-code remedy; each lock emits the MFA_DEVICE_LOCKED audit row); report 1's M-2 COMPLETED — the honest mfa_required posture + the device-scoped no-code charge (the doc surfaces tell the truth: the challenge FOLLOWS a correct password; a correct-password-no-code probe increments the counter; a valid code resets it)]; post-P193 — +47 the 2026-12-12 audit pair's statutory rows [report 1's H-1 + report 2's H-02 COMPLETED — the F5 period-overlap trio: the frequency binding (the org's own gst_filing_frequency is THE pattern; a conflicting body answers the typed 400 filing_frequency_conflict), the overlap refusal (the typed 409 overlapping_period; exact duplicates stay the idempotent skip's jurisdiction), the filed gates (the typed 409 overlapping_filed_period; F5-vs-F5 only, the F7 exemption holds) and the DB backstop gst.enforce_gst_period_overlap() (schema rung v1.2.53 TRIGGER-ONLY); report 2's H-03 COMPLETED — the IGDS pair-gating in BOTH implementations; report 1's M-1 COMPLETED — the ghost-id 404 mapping in the central handler; report 1's M-4 COMPLETED — the filed_late derived flag; report 1's L-5 / report 2's M-06 COMPLETED — the config-derived access_expires; report 1's L-4 COMPLETED — the true generation route; report 1's L-2 COMPLETED — the HEALTH_DETAIL_TOKEN gate; report 2's H-01 COMPLETED — the credential forms' method=post; report 2's L-03 COMPLETED — the eslint trio]; post-P192 — +1 the docker-family schema-load census row [audit 1's AUD-14 COMPLETED, the register's last action row — the advisory PG-guard note: docker/run_tests.sh's psql schema load gains -v ON_ERROR_STOP=1 (the P179 wave's one missed edge — the docker/ family's own test-runner), the p110 Docker-gate family gains the class-pinning census row (a NEW edge script loading the schema unflagged fails a gate, not a review); the e2e:full 89/89 is the P190/P191 carried caveat's closure proof (the v3 boundary-wait ceremony code proves in the full suite); NO schema rung — the census HOLDS at 41/137/35; the API guide stays 3.99.1]; post-P191 — +12 the ambient-rounding invariant rows [audit 2's M-06 COMPLETED — the residual 60 production .quantize( sites across 10 files now carry rounding=ROUND_HALF_UP explicitly; the exact-half tie-break at every read boundary is context-independent, pinned by the AST gate test_quantize_rounding_p187; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0, presentation-only]; post-P186 — +12 the filing-reminder outbox rows [audit 2's M-05, the standing register's head — the durable gst.reminder_delivery row whose UNIQUE(return_id, milestone_day, recipient_email) makes every sweep retry idempotent: claim-first → send → stamp sent_at, the 15-minute crashed-worker lease, the partial-failure retry dedupes the succeeded orgs — schema rung v1.2.51 ADDITIVE-ONLY, the FIRST new table since P139: the census moves 39/129/34 → 40/133/35; NO API contract change — the guide stays 3.98.0]; post-P185 — +12 the ceremony-serialization + reseal-completion rows [audit 2's M-03 + M-02, the standing register's head — every begin path takes the AppUser row FOR UPDATE inside ONE atomic block, the supersede consumes ALL unconsumed same-kind rows, the live-challenge partial-unique index uq_webauthn_challenge_live_kind is the DDL backstop — schema rung v1.2.50 INDEX-ONLY; the NEW mfa_reseal_devices command completes the key rotation]; post-P184 — +12 the M-01 audit-criticality rows [audit 2's M-01, the standing register's head — the four MFA lifecycle emissions ride critical=True inside each lifecycle method's ONE transaction.atomic() block (the P126 membership model); the LOGIN/MFA_STEP_UP observability words stay fail-open — the residual-availability minute; NO schema rung, NO API change]; post-P183 — +12 the F5 Box-13 P&L-sourcing rows [audit 2's H-03 + audit 1's AUD-06, ADR-P183 — the GL journal read on REVENUE-typed accounts as the Box-13 basis, the document-sum disclosed + the variance WARNed, schema rung v1.2.49 ADDITIVE-ONLY, the census UNCHANGED at 39/129/34]; post-P182 — +19 the P182 statutory rows: the registration monitor's ADR-P182 redesign [audit 2's H-02, the standing register's head — the completed calendar year strictly > S$1M + the 30-January window, the capital-asset exclusion riding the FIXED_ASSET COA sub-type, the operator-declared evidenced forecast (the P157 policy key gst_registration_forecast), the rolling run-rate informational only; schema rung v1.2.48 ADDITIVE-ONLY — gst.threshold_snapshot's statutory_cy_revenue + forecast_amount, the census UNCHANGED at 39/129/34]; post-P181 — UNCHANGED by that sprint; post-P179 — +41 the P179 rows: the two 2026-12-11 audit reports' remediation [the passkey login bypass AUD-01 (HIGH, the audit's executed R1) + the GUC scope repair AUD-02/H-04 + the non-ASCII totp AUD-07 + the staleness basis AUD-05 + the negative-box statutory repair H-01 (the IRAS primary-source re-verification — the refusal narrows to Box 13 alone) + the breach-alert ordering H-05 + the recovery-under-lock AUD-03's reachable half + the enrolment URL AUD-04 + the amend step-up seam AUD-09 + the filing_reference boundary AUD-10 + the reminder eligibility M-04 + the clock L-01 + the summary rounding M-06] + the P146 module re-pinned in-step; the live find: the P161 docs-index gate was RED at base — the owner's new 2026-12-11 audit pair tripped the family pattern hardcoded at 2026-12-09, generalised in-step); post-P178 — +22 the P178 rows: the lint-scripts gate-honesty repair — +22 the P178 rows: the lint-scripts gate-honesty repair [4 — the cycle's live find: the Makefile's OWN third ruff target (the closed-class selector incl. E501 over ../../scripts) was standing-RED with 49 violations across 11 scripts while the P176/P177 verification lines claimed 'ruff 0 all three gates' — the sessions' third gate was the repo-root DEFAULT profile (E4/E7/E9/F — E501 EXCLUDED); the pin rides the P160 gate-honesty suite's own subprocess shape; the repair: the P59 wrap-pair-data noqa headers on the bump_status_corpus family + the two wrapped regex stragglers + the I001/SIM105/B904 residue] + the z-sandbox count-parity drift detector [6 — the mirror's expected totals (the runner's expect-lines + the README's Expected-suite-totals row) must track scripts/status_manifest.json; three sprints stale at 2931/1075 — the P178 gate pins them] + the M-08 DB-CHECK rung [8 — schema v1.2.47 CONSTRAINT-ONLY: gst.return gains chk_box13_nonnegative (the FILED/AMENDED statutory record's Box 13 non-negativity — the belt-and-braces pin of the P146 filing gate; DRAFT/COMPUTED/REVIEWED keep the honest negative computed position); the live-DB insert refusals + the DRAFT compute-path guard + the version family (84 tokens re-pinned)] + the F-7 WebAuthn step-up sid gate [4 — the TOTP arm's own contract carried to the passkey arm: the sid-less step_up finish answers the typed step_up_sid_missing BEFORE the challenge consumption, never a 200 whose window the gate cannot honor; the P175 lineage row re-pinned in-step — the refusal is the strongest not-extended proof]; post-P177 — +9 the P177 rows: the reminder-recipient RLS repair [4 — the cycle's live find, confirmed by execution: the P176 reminder flow's recipient query ran OUTSIDE the tenant_context window — RLS-blind under the app-role deployment, the I-04 flow dead-on-arrival in the contained stack; the two-connection blindness+seam pair, the source-order gate rows (the honest discriminating pin under the superuser connection), the honest-greeting row] + the lister-default footgun rung [5 — F-4, schema rung v1.2.46 FUNCTION-ONLY: p_active_only defaults FALSE — the all-orgs statutory semantics, the safe failure direction; the schema-source pins, the live-DB bare-call default row, the version family, the comment doctrine, the call-site inertness pin; the version-pin family re-pinned in-step (79 tokens) + the P174 bare-call live-DB pair re-pinned to the new default]; post-P176 — +22 the P176 rows: the filing-due reminder suite [12 — audit 2's I-04: the D-14/D-3/first-overdue milestone rows, the non-milestone quiet pin, the FILED/AMENDED exclusion, the deactivated-org all-orgs pin, the discovery source pin, the no-filer observability row, the milestone-set doctrine pin, the task-delegation + seeder-row + template rows — the house task pattern: the service rides core.list_organisation_ids(FALSE), the stateless dedup, the filing-capable recipients, the live dev DB seeded to the NINE rows] + the beat auto-seed static gates [6 — NEW-7: the compose api/beat entrypoint hooks run the idempotent seeder before serving; the /repo-scripts mounts; the health probe's >= 9 rows] + the filing-reference API rows [4 — audit 1's H-03 residual: the missing/blank 400s, the compliant 200, the service-seam pin]; post-P175 — +6 the P175 rows: the inactive-org scope restoration [the P174 lister's active-only DEFAULT was an accidental narrowing — the three peppol sweeps pass FALSE explicitly, the pre-P174 all-orgs semantics: three dispatch-spy rows (the honest discriminating pin under the superuser connection — the body's queries are not org-scoped at the ORM level, only the ITERATION discriminates) + the source pin + the lister FALSE live-DB pair] + the sid-less step-up finish's lineage pin [a sid-less finish clears the previous mfa_step_up_sid instead of refreshing its TTL]; post-P174 — +17 the P174 suites: the banking create-with-allocations sid-seam repair [7 — the audit re-validation's own live find, the P173 defect class on the banking twin: the fresh-bound window opens the create path at BOTH twins + the foreign lineage's refusal (no orphaned payment) + the view threading + the view's fail-closed arm + the two source pins] + the beat-sweep RLS-discovery suite [10 — schema rung v1.2.45 FUNCTION-ONLY: the three SECURITY DEFINER discovery listers + the app-role live-DB blindness-and-seam pairs (the P160 two-connection shape) + the transmitting-sweep dispatch + the cleanup all-orgs sweep + the task source pins + the corrected seed description]; the p18 cleanup row re-pinned to the all-orgs contract; post-P173 — +6 the P173 suite: the gst_payment sid-seam repair [the fresh-bound window opens the payment seam + the foreign-lineage refusals at both levels + the view threading + the source pins — the audit re-validation's own live find, never named by any audit: pay_return never threaded the actor_sid so every MFA-enabled caller was refused]; post-P172 — +9 the P172 suites: audit 1's M-01 the passwordless UV demand [5 — userVerification=required at the begin + the UV-flag pre-check + the library's require_user_verification backstop + the login/step-up conditional arms + the happy path] + audit 1's L-02 the ceremony hardening [4 — the exception-text containment at both finishes (the library detail logged server-side) + the conditional challenge consume with the race's typed webauthn_challenge_consumed refusal + the P159 atomic-block pairing]; NO schema rung — v1.2.44 holds, the census UNCHANGED at 39/129/34; post-P161 — +8 the P161 suites: the seal re-seal debug log [3 — audit 2's L-05: the idempotent branch's observable, the return UNCHANGED], the docs historical sweep [3 — audit 1's I-02 second half: the 234 pre-P100 reports git mv-ed to docs/archive/ + the docs/README.md live-contract index + the census gate], the scripts/ lint gate [2 — the P61 register closed: the repo-root pyproject.toml's default-profile gate, the F401/E401/E702 fixes, the E402 probe allowance]); NO schema rung — v1.2.44 holds, the census UNCHANGED at 39/129/34; post-P160 — 2923(post-P160 — +40 the P160 suites: the honest lint gate [4 — the P159 lint debt cleared: BOTH ruff invocations pinned at 0, the bare gate the P159 line overclaimed + the mechanical selector + the test-tree S603/S607 allowance], the pre-auth MFA select-policy suite [9 — audit 1's L-03 SELECT residual: the v1.2.44 POLICY-ONLY rung — the four token-artifact SELECT policies owner-conjunct-only + the login-path GUC-set seams + the claim_webauthn_credential SECURITY DEFINER function + the no-context zero-row proof + the P147 write-policy regression pin], the F5 whole-dollar completion [13 — audit 1's L-05 residual: Boxes 9-12 + Box-4-as-sum-of-truncated + the cross-box containment warnings], the filing late flag [7 — audit 2's I-04: the derived filing_late, quiet on FILED/AMENDED], the box-routing characterization [7 — audit 2's I-05: the fixture walk + the OVR absence pin]; schema rung v1.2.44 POLICY-ONLY — the census UNCHANGED at 39/129/34; post-P159 — 2883 — +36 the P159 suites: the ATOMIC_REQUESTS typed-error rule [9 — audit 1's L-10: the rule documented in the PAD + the atomic_error_lint gate + the intent markers], the PAD metric truth [9 — audit 1's I-01: both PAD copies reconciled to the manifest, date-stamped], the root-artefact census [6 — audit 1's I-02: the 90 artefacts archived, the whitelist gate], the WebAuthn RP boot gate [9 — audit 2's L-04: ledgersg.E099], the reset-token concurrency pins [3 — L-09's register row]; NO schema change — v1.2.43 holds; post-P158 — +35 the P158 suites: the prescribed-period anchor consistency + the review-stamp cleanup [10 — audit 1's L-04: the calendar branch joins the offset branch's forward ceil + the stamps clear on the COMPUTED regression + the at-anchor/monthly pins] + the attributable-RC catalogue [13 — audit 1's L-07: the RS-AT system row + the 8%/7% bands + the schema pins + the twin parity + the P123 spec row] + the buyer-side debit-note netting [11 — audit 1's L-08: the Python/SQL twin sign + the GL legs + both subledger surfaces + the orphan doctrine + the RS-AT composition]; schema rung v1.2.44 DATA-ONLY + the FUNCTION-BODY refresh — the census UNCHANGED at 39/129/34; +1 the P123 parametrize row; post-P157 — +47 the P157 suites: the per-org MFA policy [27 — audit 1's M-12: the login/refresh/seam/grant enforcement fan-out + the stamping semantics + the bindings query + the source pins], the org policy surface [15 — the GET/PUT registry + the typed refusals unknown_policy_key/unknown_role/duplicate_role/invalid_policy_value + the CanManageOrg 403 + the DB-trigger audit row + the never-weaken stamping], the reg-34 classification disclosure [5 — the standard/reg-34 caveats + the additive org_classification field + the DISCLOSURE-ONLY compute pin + the fail-safe reader]; NO schema rung — the core.organisation_setting key-value table's FIRST API consumers, the census HOLDS at 39/129/34; post-P156 — +31 the P156 suites: the partial-exemption completion [20 — the ES33 feed + the credit-note sign + the ESN33 split pin + the Reg-35 matrix + the 7.1(d) branch pair + the N2/N3 incidental deduction + the declaration endpoint's happy/refusal/clear/403 rows + the honest-basis disclosure pin + the late-declaration recompute + the DDL/model pins + the twin parity] + the LPA proposal [11 — the guide's own Appendix-3 worked example as the fixture (the 86% annual rate, the $842.79 over-claim) + the annual reg-33 branch + the under-claim direction + the no-prior-period/non-quarterly/not-first-period refusals + the outsider-403 + the nil-year shape + the De-Minimis second-determination verdicts]; schema rung v1.2.42 COLUMN-ONLY + a FUNCTION-ONLY rider — the census UNCHANGED at 39/129/34; post-P155 — +31 the P155 suites: the turnover monitor [15 — compute_turnover + the level matrix + the upsert + the sweep + the audit-row + the view pair + the beat-seed pins], the gst_rate_missing hard-fail [10], the accept-verified gate [6]; post-P154 — +18 the P154 suites: the email-verified claim gate [8] + the reviewer≠filer segregation gate [4] + the Docker agent-reset gate [6]; post-P145 — +30 the P145 suites: the RC-excluded ratio [4], the filing-gate triplet [6], the WebAuthn counter-0 rule [3], the lockout verifier [9], the recovery-code hardening [6], the conditional reset-token consume [2]; post-P144 — +7 the read-only-transaction doctrine for safe-method requests [audit 1's F-05 deeper half — the PDF route's closure]: every GET/HEAD/OPTIONS request runs inside a SET TRANSACTION READ ONLY transaction at the middleware's C-03 seam, write methods keep read-write — the suite tests/security/test_read_only_transaction_doctrine_p144.py [the GET/POST read-only pair, the GET-shaped write's typed 25006 DB refusal, the POST write-completes pin, the two auxiliary branches, the static four-call-site source gate]; post-P143 — UNCHANGED by that sprint, the posture-only proof [the two registered e2e journeys ride the e2e layer]; the single-process `pytest -q` is THE invocation — an ad-hoc `-n 2` xdist run mints a schema-less per-worker `test_ledgersg_dev_gw1` DB and errors wholesale, the P155 live catch); post-P142 — +29 the passkey passwordless login [the register's head: the email-identified, password-free ceremony, schema rung v1.2.35 CONSTRAINT-ONLY — core.webauthn_challenge.kind's CHECK admits 'passwordless', the census UNCHANGED at 39/129/34: the no-enumeration synthesized options + the login_user gate family at the begin + the finish's login mint with the breach-screen rider, 19 tests] + the WebAuthn login-path gate repair [the session's live find: begin_login re-verified the password through authenticate() DIRECTLY — never login_user's gate family — so the P101 lockout and the P141 escalation were bypassable through the direct two-factor path; the gates now ride begin_login + the rider fires at the finish's mint, 9 tests] + the orchestrator colour-constant byte pin [the display-mangling trap's closure: the p110 gate's new test pins the six styled CSI constants — the constants were ALWAYS styled, verified transport-safe; 1 test]; post-P141 — +23 the breach-alert forced-reset escalation + the Docker census-coherence repair [the register row 1 — the P138 screening's escalation half, schema rung v1.2.34 column-only (core.app_user.password_reset_required_at — the census UNCHANGED at 39/129/34): the alert trio writes BOTH stamps + the login gate — the typed password_reset_required AFTER the password verdict, BEFORE the second-factor gates + both password-change clears + the operator-unlock orthogonality + the web login branch, 17 tests; + the Docker census repair — the container cluster (02-test-db.sh's fail-closed EXPECTED pair + check_docker_health.py + the p98/p104/p106 pins) sat TWO RUNGS STALE at 37/123 vs the p110 gate's live 39/129 — a fresh container first-boot of the current schema would ABORT in verify_or_die on a correctly-loaded database; repaired + the new cross-cluster coherence gate test_docker_backend_stack_p141.py, 6 tests]; post-P140 — +9 the MFA-trio ratelimit retrofit batch [the P139 plan's register row 2, posture-only — NO schema change, v1.2.33 holds: the four knobs MFA_ENROLL_RATELIMIT_IP/USER + MFA_CONFIRM_RATELIMIT_USER + MFA_DEACTIVATE_RATELIMIT_USER + the four dotted-path callables + the three view decorators, the enroll pair method-scoped to POST so the shared status GET stays unlimited; the retrofit's REAL gap: the deactivate's authenticate() bypasses the P101 account lockout — the knob is that surface's own gate]; post-P139 — +56 the WebAuthn/passkey batch [audit 2's H-02's THIRD leg, schema v1.2.33: core.webauthn_credential + core.webauthn_challenge — the two tables in the P133 token-artifact class, the census 37/123/32 → 39/129/34 — + the app_user.mfa_step_up_at user-level stamp + the seven /auth/webauthn/ endpoints + the login webauthn_required factor + the step-up window via the passkey + the mandatory-privileged-role enforcement (the grant-time gate) + the RLS/redaction/census pins + the env sweep knobs + the §P139 explicit app-role grants]; post-P137/P138 — +48 the step-up + breach-corpus batch [audit 2's H-02's second leg, schema rung v1.2.32 — columns + vocabulary only, the census UNCHANGED at 37/123/32: the 5-minute step-up window (the typed 403 mfa_step_up_required at the four seams — filing/payments/exports/role grants) + the POST /auth/mfa/step-up/ endpoint (ratelimited) + the breach-corpus screening (the HIBP-shape readers + the calm login screen + the daily sweep + the NIST-800-63B validator at both consumption sites) + the security-alert email + the §P136 explicit app-role grants belt-and-braces; the two corpus knobs are templated in .env.example — screening OFF by default, the availability doctrine]; post-P136 — +48 the MFA/TOTP core batch [audit 2's H-02's first leg, schema v1.2.31: core.totp_device + core.totp_recovery_code — the first new TABLES since v1.2.10, the P133 token-artifact class; the Fernet-sealed secret under MFA_ENCRYPTION_KEY + the E098 boot gate (the E097 mirror) + the login gate (the typed mfa_required 401 — never a password oracle; the device-scoped 5×/15-min lockout; the RFC-6238 anti-replay counter; the recovery-code fallback) + the confirm's 8 single-use recovery codes (sha256 stored) + the deactivate password re-auth + the three /auth/mfa/ endpoints + the RLS owner-scope pins]; carries the P135 — +10 the warning-envelope propagation batch [audit 2's H-03's envelope legs: the GST detail serializer's statutory warnings list gains the legacy-fallback hard warning — every API consumer (detail GET / generate POST — the audit's named recompute-time hard warning / file POST / review / pay envelopes) carries the count + the consequence + the two remedies; quiet at 0; audit 1's I-03: the tax-invoice issuance-duty disclosure on the invoice detail serializer's new warnings surface — the >30-day approved_at-vs-tax-point lag (the P108 fallback semantics; the approval IS the issuing act, P100/A18) discloses the IRAS 30-day duty breach; NO schema change — v1.2.30 holds]; carries the P134 — +26 the request-transaction guardrails + filed-period blocking + emit-metrics batch [audit 1's F-05 executable half: the app-role DB timeouts rung — ALTER ROLE ledgersg_app SET statement_timeout = '30s' + idle_in_transaction_session_timeout = '60s', schema v1.2.30 — + the PDF-route time-budget tripwire; audit 1's F-01 option (2): the typed 409 refusal whose body IS the disclosure + the acknowledge_filed_period retry + the acknowledged audit marker + the create-path statutory-lock discovery; audit 2's M-02 rider: the emit-metrics seam — the process-local counters + the health endpoint's audit_emit block on both bodies]; carries the P133 — +31 the audit-coverage close [audit 2's M-01's third rung — THE CLOSE: the six transient security-artifact triggers (email_invitation org-anchored; the org-less password_reset_token + email_verification_token — the name-guarded NULL anchor; consent_record, pdpa_breach_log, peppol_transmission_log) — 24 → 30 tables, the ladder CLOSED at 30/34 with the four documented exclusions (audit.event_log — the trail itself — + core.currency, coa.account_type, coa.account_sub_type, the non-UUID PK static catalogues); the log_change token_hash REDACTION extension — the sha256 hex never rides a payload; the §17g search_path re-pin rides the rung; the p110 fresh-boot gate's ordering catch — the rung rides AFTER the P104 end-of-file table blocks] + the CI hardening [audit 1's F-08: the workflow's top-level permissions: contents: read + all 16 uses: lines SHA-pinned with the Dependabot-readable # vN comments] + the demo-image hardening [audit 1's F-09: the fail-closed DB_PASSWORD gate + the psql -v placeholder quoting + the trust scoped to the postgres OS user + the HF doc's demo-only doctrine] + the override surface rider [audit 2's M-03's UI half: the web PeriodLockOverrideCard + the audit-log PERIOD_LOCK_OVERRIDE filter option + the backend filter regression]; schema v1.2.29; carries the P132 — +43 the AP-secret rotation [audit 2's M-06: the dual-read AP_ENCRYPTION_KEY_PREVIOUS window — the old-key tokens keep transmitting while rows re-seal — + the ledgersg.E097 boot gate (invalid key / sealed-rows-no-key / rotation-drift each fail the boot) + the DEPLOYMENT §12.6 runbook; the ONE new env key, templated] + the CSV companion disclosure [audit 2's M-07: the audit-log export's X-LedgerSG-Changed-Fields-From response header — the CSV body stays byte-identical, the digest gate pins it] + the emit classification [audit 2's M-02: the four critical flips — the PDPA / breach-log / email-invitation emissions ride critical=True with their atomic blocks — + the §12.7 classification table + the log-keyed alerting convention] + the audit-coverage core/gst rung [audit 2's M-01's second rung, schema v1.2.28: the six triggers (app_user — org-anchored NULL with the password REDACTED from the payload, the change fact rides changed_fields — exchange_rate, document_sequence, organisation_setting, threshold_snapshot, organisation_peppol_settings) — 18 → 24 tables; the log_change org-less fallback is name-guarded + the §17g search_path pin rides the rung — the LIVE CATCH this sprint: a CREATE OR REPLACE of log_change from the schema's own §11a text DROPPED the function's proconfig search_path pin (the ALTER lives at §17g, outside the rung extraction) — the rls_conformance gate caught it; the rung now carries the ALTER]; carries the P131 — +58 the historical rate bands [audit 1's F-06: the six missing positive-rate codes' 8%/7% bands + the guarded idempotent rung + the parity gate — a back-dated document on ANY positive-rate code resolves its historical rate] + the period-lock override audit seam [audit 2's M-03: the ticket GUC gate — an override without a ticket is refused fail-closed — + the PERIOD_LOCK_OVERRIDE evidence row per override write; the NULL-safe IS DISTINCT FROM guard, the sprint's own live catch: the bare <> 'on' comparison is NULL when the GUC is unset and fell through, emitting a bogus row on every ordinary journal write — the full-suite run's committed concurrency-test rows exposed it] + the audit-coverage banking/invoicing rung [audit 2's M-01: the four triggers extending the DB coverage 14 → 18 tables]; schema v1.2.27; carries the P130 — +22 the PDPA hard-erase payments pre-check [audit 1's F-04: the unallocated-deposit class the audit named — the typed 409 with blocked_reason=payments + the count + the dates + the same 5-year derivation; the opaque-500 era closed] + the tax-point filed-period typed warning [audit 1's F-01: the allocate response's additive warnings array + the audit row on the whitelisted payment entity + the web warning toast; the logging-only era closed, the move never blocked] + the rate-limit proxy fail-closed [audit 2's M-04: the TRUSTED_PROXIES per-request trust gate + the production boot check refusing the meta key with an empty list; the ONE deliberate new env key, templated in .env.example]; carries the P129 — +13 the Peppol identity single-sourcing [audit 2's H-01 code half: the ONE shared constant both services import + the XML-element equality gate + the 9 fixture profile_id slots] + the full tax-invoice completeness gate [audit 1's F-03: the customer name+address requirement above S$1,000 incl. GST at approval, the typed 400, the 1000.00/1000.01 boundary rows]; carries the P128 — +7 the HALF_UP line-rounding boundary table [audit 1's F-02/F-07: the three explicit ROUND_HALF_UP quantize sites + the shared backend/vitest boundary table; carries the P127 — +7 the changed_fields window disclosure [audit 2's H-05: the setting + the envelope key + the gating pins]; carries the P123 — +28 the tax-code catalogue — +16 the audit-coverage extension [audit 1's M-03: the six audit triggers + emit's critical fail-closed]; carries the P123 — +28 the tax-code catalogue [schema v1.2.24: the SQL seed is the single source, the IRAS_TAX_CODES constant retired, is_gst_charged + name set explicitly, IM/DS/ES33/ESN33/ME join the system catalogue]; carries the P122 — +12 the known-role-password hardening [schema v1.2.23: §15 NOLOGIN roles + the psql --set bootstrap seam + the E096 boot guard — the published placeholder is gone from the schema file, the compose default and the orchestrator's mint; the sandbox's own dev-parity password is documented and gated, unchanged]; carries the P121 — +10 the period-lock DB trigger [schema v1.2.22: the §11f block — CREATE OR REPLACE FUNCTION core.enforce_gst_period_lock() + the two DROP TRIGGER IF EXISTS / CREATE TRIGGER attachments; a v1.2.21 host re-runs the block per the §13 ladder]; carries the P120 — +12 the F5 statutory-correctness batch [schema v1.2.21: the RS attribution — the P120 UPDATE block re-seeds the system + org RS rows; the FX-fallback disclosure column; a v1.2.20 host re-runs the block + the ALTER per the §13 ladder]; carries the P119 — +36 the statutory-record DB-immutability layer [schema v1.2.20 — a v1.2.19 host re-runs the §11e block + the §15 REVOKE pair: the idempotent ladder rung lives in database_schema.sql and docs/DEPLOYMENT.md §13]; +5 the PINT-SG identity pins; +3 the Singapore date-line pins; +3 the members-view defensive-branch pins; +2 the lazy-weasyprint pins; +9 the Docker cloud-ergonomics gate [the orchestrator's undefined-container-name census — bash -n cannot see the class]; carries the P118 — +9 the claims-registry census pins [docs/CLAIMS_REGISTRY.md's gate]; carries the P117 — +8 the CI-evidence pins; carries the P115 — +8 the hermetic-posture pins; carries the P114 — +13 the PDPA erasure gate; carries the P113 — +10 the query-budget ratchet; carries the P112 — +9 the typed-handler narrowing batch; carries the P111 — +35 the prescribed-periods + F7/F8 + IGDS batch; carries the P110 contained-stack reliability batch [the LIVE ON_ERROR_STOP fresh-boot gate — the schema load test that would have caught the P110 forward-reference abort; the initdb/compose/orchestrator contracts]; carries the P109 partial-exemption contracts x39 [the residual flag + TX-RE schema pins, the standard-method rate math, the reg-28 de-minimis matrix, the residual-pool aggregation, the generate_f5 application + the twin parity + the residual-aware GL invariant, the serializer surfaces, the no-bare-today gate] + the two in-step version-pin updates; carries the P108 batches verbatim)

   **The pytest-rootdir lesson (the P187 session's own live find — the
   strong form):** run pytest from `apps/backend/` ONLY. A root-level
   invocation collects the excluded `skills/` tree (27 import errors),
   loses pytest.ini's rootdir (the canonical filters), and mints
   `.pytest_cache` AT THE ROOTDIR pytest picks — which the root-artefact
   census gate (`test_root_artefact_census_p159`) fails as drift,
   tracked or not (and a `git add -A` sweeps it into the commit). The
   P187 repair, both halves: the tracked copy untracked + removed +
   `.gitignore` gains `.pytest_cache/`, AND pytest.ini now pins
   `-p no:cacheprovider` outright — no workflow here uses --lf/--ff or
   the lastfailed cache, so NO invocation mints a cache anywhere (the
   cache_dir-relative form cannot save a root invocation: it anchors to
   the same rootdir; the provider itself had to go).

cd ../web
npx vitest run                       # 1314 passed (160 files) (post-P205 — +6 the P205 rows: the contact-classification module's three rows + the supply-class badge module's three rows; post-P204 — +9 the P204 rows: the supply-class payload module's six builder/schema rows + the NEW invoice-form select module's three rows; post-P203 — +10 the P203 rows: the turnover-banner module's five regime rows + the NEW registration-class card module's five rows; post-P194 — +2 the shared-StepUpPrompt rows on the passkey card [report 2's M-08]; post-P193 — +3 the credential-form method=post rows [report 2's H-01]; post-P191 — the web count UNCHANGED at 1237 [the P191 copy wave touched no web rows — the gst-engine test-header neutralisation was in-place]; post-P190 — +3 the mfa-card step-up rows [audit 1's AUD-08's UI half: the disable flow's 403 branch renders the shared StepUpPrompt, the verified ceremony re-fires the same password mutation, the cancel path closes without a re-fire]; post-P183 — +2 the F5 panel's Box-13 reconciliation note rows [the variance note + the quiet-at-zero tie pin]; post-P182 — +1 the statutory premise flip [the turnover-banner suite's 6 rows replacing 5: the calendar-year CRITICAL copy + the deadline + the overdue state, the declared-forecast WARNING copy with the evidence basis, the run-rate WATCH band]; post-P181 — +42 the P181 rows: the hooks-tier fragility repaired [the tier passed at 1.29–2.33-point margins over the floors 58/51/49/57 with six 0%-covered hooks — use-accounts, use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions — the P180 register's own head; the floors UNCHANGED]: use-accounts x7 [the filters→querystring building + the trailing-? edge repaired] + use-audit-log x5 [the P24 envelope + the filter order] + use-fiscal x9 [the three mutations + both invalidations + the onError arms] + use-pdpa x14 [the consent lifecycle + the DNC probe + the erasure + the subject access + the breach console] + use-peppol x5 [the settings card + both invalidations + the onError fallbacks] + use-sessions x2 [the console read + the jti revoke]; the coverage gate GREEN, the hooks tier 59.29 → 72.64 statements; post-P180 — +70 the P180 rows: the F-2 coverage-ratchet standing-red repaired with TIER TESTS [the floors UNCHANGED — the src/lib tier 68.04 -> 90.37 statements, the src/providers tier 60 -> 95.45; the four dilution sources carried zero or near-zero tests]: the webauthn.ts ceremony seam x18 [the base64url codec round-trip + the pad branches, both parse directions, the availability probe's three arms, both serialized ceremonies + the null-credential throws], the utils.ts primitives x17 [cn, formatCurrency, formatDate, generateId, debounce], the api-client endpoints completion x11 [the six never-called factory families + the banking tail, every URL pinned], the queryClient callbacks x11 [the 401/403 retry carve-out, the retryDelay cap, the onError split], the providers index x3 [the composition root renders children + the auth context + the Toaster], the auth-provider completion x10 [login's totp_code branching, the logout teardown both ways, hasPermission, the useAuth throw, the switchOrg no-op, the refreshOrganisations recovery, register's org-less truth]; the coverage gate vitest run --coverage GREEN with the floors unchanged; post-P179 — the count UNCHANGED: the P179 web edit re-pinned the enrolment-remedy message string inside the existing login-mfa-enrolment-p157 row [AUD-04's third pin — the 404 /mfa/enroll/ URL is gone from the backend message the row asserts]; post-P178 — +1 the P178 row: the StepUpPrompt's inline refusal surface renders the sid-less step-up refusal's re-login remedy [the refusalMessage seam — the F-7 closure's web pin]; post-P177 — +11 the P177 rows: the enrolment-prompt five-surface batch [the registered forward item: the EnrolmentRequiredPanel renders on the receive/make payment forms, the reports pay flow, the audit-log export and the members role-change — the login-page P157 copy class (the enrolment-window story + the manager-rescue remedy), no code input for a member with no factor; the acknowledge-retry mirror row] + the five hook toast-skip rows [the panel IS the feedback — the duplicate-feedback doctrine extended to the enrolment code]; post-P176 — +15 the P176 rows: the banking 409-acknowledge retry matrix [8 — the P175 blast-radius fix: the typed-403 acknowledge re-arm (the toast skip removed this path's only feedback without the prompt handling — the confirm dialog disappeared with ZERO feedback), the verified-retry typed-409 surface, the duplicate-Alert typed-code gate + the honest-guard rows, BOTH forms] + the required-reference dialog rows [3 — the empty/whitespace refusals, the label] + the unconfirmed-chip rows [2 — the FILED receipt names the missing statutory evidence] + the audit-log export generic-error rows [2 — never a silent swallow]; post-P175 — +11 the P175 rows: the filing step-up wiring's four rows [the prompt renders AND the confirmation dialog YIELDS — the P173 dialog-yield doctrine carried back to the filing surface that inspired it; the verified retry carries the FULL payload with filing_reference — the statutory-evidence pin; a second typed 403 re-opens the prompt; cancel dismisses] + the pay/role-grant re-arm rows [the P174 banking-forms doctrine carried to the last two prompt-bearing surfaces] + the five typed-403 hook-skip rows [the P174 allocate doctrine, carried to receive/make payment, file/pay GST return, change role — the duplicate-noise class closed]; post-P174 — +3 the P174 rows: the two payment forms' verified-retry rows [a second typed 403 on the retry re-opens the StepUpPrompt, never the silent dead end the bare catch left] + the allocate-hook's typed-403 skip row [the 409's own skip pattern carried to the 403 class]; post-P161 — +3 the TOTP validity-copy rows [audit 2's L-02: the ~90 s sentence + the single-use recovery rider, driven the login-mfa-step suite's own way] + the dead-exports 30 s timeout allowance [the load-flake repair: the whole-corpus AST walk flaked vitest's 10 s default under 16-worker contention — an annotation, not a test]; post-P160 — +2 the filing-late banner rows; post-P158 — +3 the gst-parity rows; post-P157 — +13 the P157 suites: the two policy cards [9 — the MfaPolicyCard's stored-policy seeding + the toggle/save flow + the typed-refusal inline + the manager gate + the roles-catalogue duplicate-name collapse pin; the GstClassificationCard's stored pick + the reg-34 badge] + the login mfa_enrolment_required branch [2 — the actionable rescue copy + the no-TOTP-step pin] + the apportionment reg-34 note [2 — the classified org's live note + the standard org's quiet pin]; post-P156 — +5 the apportionment-card suite [the reg-33 row + the reg-35 chip + the declared-incidental line + the provisional note at the completed fixture; the plain-ES quiet pin — the P109 shape unchanged]; post-P155 — +5 the turnover-banner suite [the CRITICAL/WARNING/WATCH renders + the NONE/registered quiet pins]; post-P154 — +8 the segregation-refusal dialog suite [4] + the register verify-gate suite [4]; post-P145 — +4 the filing-confirmation dialog suite; post-P143 — UNCHANGED, the posture-only proof: zero src changes that sprint; post-P142 — +5 the login page's passwordless alternate submit [the 'Use a passkey instead' path: the email-only begin POST, the ceremony, the typed refusals' actionable copy, the API-less honest copy]; post-P141 — +3 the login forced-reset branch [the typed password_reset_required 401 renders the escalation copy routing to the forgot-password link, never masked as the generic wrong-password]; post-P140 — +10 the MFA-posture web batch [the e2e-totp helper suite x9 — the RFC-6238 vectors pinned to pyotp's own arithmetic, the backend verifier's own library — + the login recovery-code fallback enablement x1: the totp_code input's maxLength=6 physically blocked the 10-char single-use recovery code, the input now takes both]; post-P139 — +14 the passkey web half [the settings Security-keys-&-passkeys card suite x6 — the list, the add ceremony, the typed refusals, the removal re-auth, the API-less copy — + the login page's passkey step suite x4 — the webauthn_required branch, the API-less copy, the full ceremony, the refusal — + the StepUpPrompt webauthn-mode batch x4 — the passkey copy, the ceremony, the refusal, the totp-default pin]; post-P137/P138 — +12 the step-up web half [the shared StepUpPrompt component x7 — the scope copy, the verify POST, the invalid_totp inline, the cancel, the Enter path, the generic fallback — + the two payment forms' typed-403 branch tests x3 + x2: the prompt renders from the refusal, the verified retry re-fires the same mutation]; post-P136 — +11 the login page's second-factor step [the typed mfa_required branch — the code field + the resubmit with totp_code + the invalid_totp/mfa_locked actionable copy + the plain-401 no-leak pin] + the settings MFA card [the status + the enroll QR/manual-entry secret + the confirm step + the recovery-code reveal (shown once) + the password re-auth disable]; carries the P135 — +5 the OriginMismatchWarning guard on the Shell [audit 2's M-05's UI half: the http-guard (production https shapes never fire) + the canonical-host guidance + the hydration-safe useSyncExternalStore browser read; quiet on match/unparseable/no-override]; carries the P134 — +6 the two payment forms' typed-409 confirm-retry flows [the refusal body's own disclosure renders the FiledPeriodConfirm surface; the acknowledged retry carries acknowledge_filed_period: true; cancel dismisses]; carries the P133 — +7 the override surface rider's web half [audit 2's M-03's UI half: the settings page's PeriodLockOverrideCard x6 — the P131 override seam's operator surface — + the audit-log-card's PERIOD_LOCK_OVERRIDE dropdown row +1]; carries the P130 — +2 the allocate-warning toast pair in the banking hooks suite [audit 1's F-01's operator surface: the response's typed warnings fire the warning toast; no warnings → only the success toast]; carries the P128 — +6 the server-aligned HALF_UP boundary table in the engine's suite [audit 1's F-07: the client mirrors the server's 2-dp arithmetic]; carries the P127 — +2 the settings card's disclosure banner tests — web UNTOUCHED by the backend sprint; carries the P124 — +2 the F5-panel FX-fallback note; carries the P109 F5 apportionment card batch)
npx tsc --noEmit && npx eslint .     # 0 / 0

cd /home/z/my-project/ledgersg
node scripts/mobile-nav-audit.js     # 17/17 passed
node scripts/translate-probe-session53.js   # PROBE PASS
apps/backend/.venv/bin/python scripts/mypy_ratchet.py   # raw 0/0 errors OK (post-P170 — THE PRODUCT-CODE MYPY-0 MILESTONE: the 98-raw/39-file non-test remainder fully typed; the full-tree ratchet re-pinned at ZERO; the P10 void contract + the paynow nullability lessons recorded in the commit)
apps/backend/.venv/bin/python scripts/env_example_sweep.py  # zero drift
```

The remaining matrix (e2e:full, probes, CI shape, build+CSP, audits,
rls_smoke) is documented in the repo's remediation reports; the four
lines above are the 10-minute readiness subset. For the rls_smoke
gate, the app-role server is:

```bash
cd apps/backend
DB_NAME=ledgersg_dev DB_USER=ledgersg_app DB_PASSWORD=CHANGE_ME_IN_PRODUCTION \
DB_HOST=127.0.0.1 DB_PORT=5432 DJANGO_SETTINGS_MODULE=config.settings.development \
nohup .venv/bin/python manage.py runserver 127.0.0.1:8001 --noreload \
  > /tmp/rls_backend.log 2>&1 & disown
cd /home/z/my-project/ledgersg
apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://127.0.0.1:8001
# → 17/17 steps green as ledgersg_app (post-P197: the register step
#   splits register → verify-email → login — the chain's token read
#   greps the serving backend's log and normalizes the console email
#   backend's quoted-printable `=3D`/`=\n` wraps before the extraction
#   [pass --backend-log when the :8001 daemon logs elsewhere]; the
#   always-calm resend is the fallback when the log carries no live
#   token. Post-P193: the two live rows prove the F5 frequency binding
#   under the app role — the typed 400 filing_frequency_conflict on the
#   QUARTERLY-default org + the settings PATCH re-aim to MONTHLY
#   before the monthly create)
pkill -f "runserver 127.0.0.1:8001"
```

## 8a-bis. The P138 full-wipe rebuild notes (session 286's own walk)

This session rebuilt on the FULL-WIPE shape (only node_modules + an
older chromium survived; the repo, PG, Redis, the venv were gone —
the four setup legs ran as daemons in parallel, ~20 min wall clock).
Three observations worth keeping beyond §1-§8:

1. **The schema load leaves the roles NOLOGIN (P122's §15 shape) —
   set the app-role password EXPLICITLY before the first pytest run**
   (`ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION'`
   as the postgres superuser; the §0 convention-2 password). Symptom
   otherwise: 13-18 RLS/audit tests fail with `password
   authentication failed for user "ledgersg_app"` — a setup gap, not
   a code defect (re-run after the ALTER turns them green).
2. **NEVER blanket-GRANT the app role on the test DB** — §3's
   `GRANT ... ON ALL TABLES` block is for the DEV database only. On
   test_ledgersg_dev it overrides the schema's deliberate §15 REVOKE
   pair (the statutory tables' DELETE refusal) and
   `test_app_role_cannot_delete_statutory_rows` fails. If it happens:
   reload the schema into the test DB (P332: pass
   `-v ledgersg_force_reload=1` — the file refuses a populated database
   otherwise; the fresh load restores the
   exact privilege set).
3. **The live-DB census counts must exclude the migrate-created
   framework tables** — the connection's search_path is
   `core,coa,...,public`, so `manage.py migrate` lands the framework
   tables (django_*, auth_group, token_blacklist_*) in `core` and
   the naive `information_schema.tables` count reads 39-51, not 37.
   The honest live-DB census filter excludes `django_%` / `auth_%` /
   `token_blacklist_%`; the p110 gate pins the schema FILE's own 37
   on a fresh scratch load.

## 8a-ter. The P154 full-wipe rebuild notes (session 318's own walk)

This session rebuilt on the FULL-WIPE shape (the repo clone, PG, Redis,
the venv — node_modules + an older chromium-1200 cache survived) and
§1-§8 held with FOUR new observations worth keeping:

1. **The SIGPIPE trap BIT this session** (§0 convention 5, the first
   live re-offence since the P123 note): a first schema load run through
   `psql -f database_schema.sql 2>&1 | grep ... | head` reported exit 0
   (the PIPE's exit) while the load died mid-file at the grep's buffer
   close — 0 tables behind a "clean" output. Redirect to a log file and
   check `echo $?` — never pipe a schema load.
2. **The §11e header-delete guard met the compactor's stray-entry path
   (fixed in the tool)**: the p53 probe's MARKER JOURNEYS left standalone
   journal entries (not document-attached fodder), and the compactor's
   stray-entry delete fired the P119 `trg_journal_entry_no_delete`
   guard at trigger depth 1 (past sessions never met the class — their
   fodder was document-attached and cascaded at depth ≥ 2). The
   compactor now disables BOTH journal immutability triggers inside its
   surgical block and re-arms both before commit.
3. **Run the p53/p55 probes BEFORE capture day, never between the
   compaction and the captures** — the marker journeys seed six probe
   documents that break the canonical 12-document capture contract;
   re-compact after any probe run.
4. **The react-query stale-cache capture trap**: a capture script whose
   fixture mints rows through the RAW API (http/curl, not the page's
   mutations) must `page.goto(url, { waitUntil: "networkidle" })` a
   FRESH reload after the mint — the page's cached query serves the
   pre-mint list and the row locator times out against data the API
   provably holds.
5. **The P89 claim journey (e2e) now walks the verify-email step** —
   the P154 claim gate requires `email_verified_at`; the spec reads the
   verification token from the backend log (the same channel as the
   invitation token) and POSTs `/auth/verify-email/confirm/` before the
   register page's retry accepts.
6. **The `[m` transport-eating display, witnessed again**: file bytes
   like `matches[matches.length - 1]` display as `matchesatches.length
   - 1]` (the display layer swallows the CSI-shaped `[m` sequence) — the
   files were never corrupted; verify with od/hexdump or a parser
   before "fixing" displayed source (the P142 byte-pin gate exists for
   exactly this class).

## 8a-quater. The P155 lived-environment notes (session 320's own walk)

This sprint found the sandbox SURVIVED INTACT (a first — PG 17 + both
DBs + the substrate, Redis, the venv at `apps/backend/.venv`, both dev
servers), with four lessons worth keeping:

1. **The xdist per-worker-DB trap:** the test DB can lose its domain
   schema across a recycle (the stale `test_ledgersg_dev` hits the
   create-test-db migrate path -> `InvalidSchemaName: schema "core"
   does not exist`) — cure per §0.6 (DROP + CREATE + the raw schema
   load, verified 39/129; never piped). But the cure MUST target the
   right DB: an ad-hoc `pytest -n 2` xdist run mints per-worker
   databases (`test_ledgersg_dev_gw0`, `_gw1`) that carry NO schema —
   gw0 happily used the base name (with the loaded schema) while gw1
   errored wholesale on its own empty DB. The documented invocation is
   single-process `pytest -q`; drop any stray `*_gw*` databases before
   re-running.
2. **The mypy line-shift trap:** a +4-line edit early in a file
   re-bases every PRE-EXISTING error's line number below it — the raw
   before/after diff shows dozens of "new" errors that are the same
   old errors moved. The regression truth is the normalized-class
   diff (strip `:line:` from both lists, sort -u, then comm). The
   ratchet count at P155 held at exactly 702 — verified by fixing the
   8 genuinely-new lines (typed signatures on the new service +
   `request: Request` on the new views, the same convention
   members.py already uses) and extending the celery 1b override to
   `apps.gst.tasks` (the P81 precedent, documented in pyproject).
3. **The rls_smoke app-role password — do NOT rotate it in the dev
   sandbox:** the 8001 server needs `ledgersg_app`'s password, and the
   RLS suites (rls_transaction_isolation, app_role_timeouts,
   audit_log_insert_policy, rls_fail_closed) connect AS the role with
   the DOCUMENTED dev default `CHANGE_ME_IN_PRODUCTION` (the §15
   dev-parity convention — the tests' own comment names it). A §12.3
   rotation mid-session (this session's live catch) breaks 20+ RLS
   tests with password-auth failures; the honest dev flow uses the
   documented default for BOTH the 8001 server and the suite, and
   `pkill`s the server after the gate. Rotation is the PRODUCTION
   host's step, never the sandbox's.
4. **The fresh-org fixture shape (for captures):** a throwaway org
   via `POST /api/v1/organisations/` needs an ACRA-format UEN
   (T/S + YY + 2 letters + 4 digits + letter for "other entities" —
   `P155MON...` is refused with the 400 validator); an UNREGISTERED
   org cannot charge GST (the typed refusal names the zero-rated
   remedy), and the ZR catalogue row is `is_gst_charged=True` at
   rate 0 (a zero-rated supply IS a taxable supply at 0%) — pick tax
   codes by the `f5_supply_box` mapping, never by the flag. The
   capture's throwaway orgs are deactivated in cleanup (the beat
   sweep targets `is_active=True` unregistered orgs only — a
   deactivated fixture can never enter it).

## 8a-septies. The P158 anchor/RS-AT/debit-note notes (session 326's own walk)

Six lessons from the attributable-RC + debit-note netting sprint
(schema rung v1.2.43 DATA-ONLY + the FUNCTION-BODY refresh — the
census HELD at 39/129/34):

1. **The workspace-recycle wipe:** the sandbox can lose the REPO
   directory between messages (everything under `/home/z/my-project/`
   is "kept" EXCEPT the clone itself, which vanished with the first
   execution's UNCOMMITTED sprint work). The durable artifacts were
   the files OUTSIDE the repo: the persisted `scripts/` helpers
   encoded the SQL-twin flip + the version-pin re-pin verbatim, so
   the re-anchored sprint re-applied them after `git clone` +
   re-validating every finding at source. Doctrine: treat any
   uncommitted sprint as GONE the moment the repo directory
   disappears; re-anchor from the remote HEAD, never from memory of
   the diff.
2. **The aged-totals string shape:** `get_aged_report`'s
   `totals.outstanding_total` (and every bucket + per-contact row) is
   the service's own 4dp-STRING `_fmt` quantize — never a Decimal.
   A capture/dogfood assertion must compare `"1000.0000"` (or parse
   with `parseFloat`), never `Decimal("1000.0000")`.
3. **The P123 parametrize growth:** adding a code to the P123
   `CATALOGUE_SPEC` grows the parity suite by ONE (the
   `@pytest.mark.parametrize("code", sorted(CATALOGUE_SPEC))` row) —
   the corpus math is the suite files' tests PLUS the parametrize
   row (2812 + 34 + 1 = 2847).
4. **The twin-band Box-5 co-netting:** a PCN carrying an RS line
   nets Box 5 TOO (RS maps `f5_purchase_box 5`), not just Box 14 —
   the parity substrate's honest headline for PI 1000 + PDN 200 +
   PCN-RS 300 is Box 5 = **500**, not 800. Model every box a code
   maps before writing the parity expectation.
5. **The p91 §13-ladder gate:** the newest schema rung must be
   documented in DEPLOYMENT §13's upgrade ladder IN-STEP or
   `test_no_schema_doc_drift_p91` fails the full run — the rung's
   ladder text and the schema file land in the same commit, always.
6. **The capture surface's API/UX truths (the P158 walk's own):**
   the accounts list rides `/api/v1/{org}/accounts/` (NO `coa/`
   prefix); the F5 generate is the DETAIL view's POST
   (`POST /gst/returns/{id}/` — there is no `/generate/` route);
   the generate response nests the boxes under `body.boxes.*` (the
   detail serializer's method field); and the reports page's
   F5BoxesPanel renders the P146 WHOLE-DOLLAR filing presentation
   (Box 5 reads "800", the tax boxes keep cents — Box 7 "72.00") —
   a DOM-truth regex must match the panel's actual strings, and the
   org cleanup is `DELETE /api/v1/{org}/` (the soft delete), never
   a PATCH to an unmounted organisations-detail route.

## 8a-octies. The P159 commit-rule/archive notes (session 328's own walk)

Four lessons from the ATOMIC_REQUESTS-rule + archive sprint (NO schema
rung — v1.2.43 holds, the census UNCHANGED at 39/129/34):

1. **The lint's depth-map trap:** the first draft compared writes and
   raises at the SAME atomic-depth — but a raise at depth >= 1 sits
   INSIDE a `with transaction.atomic():` block (the pair is atomic by
   construction, never a finding); only a depth-0 raise can leave
   committed partial state behind it. The rule: flag writes preceding
   depth-0 typed raises, pass everything inside any atomic block.
2. **The marker-window convention:** the repo comments ABOVE the call
   (a multi-line `.update(` puts no trailing comment on the write's own
   line) — the lint must accept the `# atomic-commit-intent:` marker on
   the write line OR the two lines above it, or every marked site
   re-flags.
3. **The two-copies doctrine (I-01's root cause):** AGENTS.md and
   Project_Architecture_Document.md are ONE document in TWO files
   (byte-identical but for the Key Metrics row + the AGENTS-only Docker
   block) — past sprints patched one copy and not the other, and the
   drift survived 14 sprints behind a gate that pinned only the PAD
   copy. Any PAD edit lands in BOTH or the P159 suite fails it.
4. **The archive census is a whitelist:** the root census gate
   (test_root_artefact_census_p159.py) pins the LIVE set, not the
   banned set — a new tracked root artefact fails the gate with the
   archive-or-justify remedy (the audit's "repository hygiene" made
   structural). The four edge files: Makefile (the P55 entry point)
   and requirements.txt (the single-manifest pointer) stay LIVE;
   the doc-gating tests reference only the 8 contract documents.

## 8a-undecies. The P176 reminder-flow/beat-auto-seed notes (session 361's own walk)

1. **The P175 blast-radius lesson: a toast-skip fix must ask what the
   SKIPPED feedback was buying on every OTHER path** — the P175 Leg C
   skip correctly silenced the generic toast on the FIRST-attempt
   typed 403 (the prompt renders), but the 409-acknowledge retry
   path's bare catch had been relying on that SAME toast as its only
   feedback. The skip made the path a fully silent dead end: the
   confirm dialog disappeared with zero feedback. The fix pattern:
   when removing a feedback surface, enumerate every consumer of that
   surface and give each either the new surface or an explicit
   branch. The audit-revalidation live-find cycle has now found
   blast-radius defects in FOUR consecutive sprints — always re-read
   the PREVIOUS sprint's diff as the NEXT sprint's audit input.
2. **A stateless reminder dedup beats a stored stamp when the
   schedule itself is the calendar** — the filing-due reminder needs
   no reminder_sent_at column: the milestone days (D-14/D-3/first-
   overdue) ARE the dedup, arithmetic on the stored due date. A
   stored stamp would need a schema rung, a backfill, and a
   re-arm-on-amendment rule; the milestone arithmetic needs none.
   The honest trade-off is disclosed: a beat outage spanning a
   milestone day misses that day's email (the late flag and the
   dashboard banner remain the read surface). Prefer the derived
   shape when the domain already carries the clock (the P160
   filing_late precedent, the refusal-to-invent doctrine).
3. **The entrypoint-hook seeder: PYTHONPATH is the container's
   bridge, the seeder's own sys.path resolution is inert** — the
   P154 compactor exec pattern already proved `python
   /repo-scripts/<script>.py` works inside the api container: the
   script's computed BACKEND_DIR (/repo-scripts/../apps/backend)
   does NOT exist in the container, but the editable install
   (pip install -e .) puts `config` on site-packages, so the Django
   import resolves from the install, not the script's path. The
   compose command needs NO PYTHONPATH addition for this shape —
   the P154 mount was already there; extending it to the beat
   container was the whole change. The health probe then makes the
   seeded rows a first-class health contract (>= 9 enabled rows —
   a scheduler with nothing to schedule is UNHEALTHY).
4. **The in-step repin of a count-pinned test family is legitimate
   when the CONTRACT changes** — the beat-row family (the P81
   idempotence row, the P103 seed-set row) pinned EIGHT rows; the
   reminder sweep makes NINE. The repin is not a weakened test: the
   same assertion shape, the new row enumerated by name. But the
   e2e segregation rows were a different class — they exercised the
   typed refusal AFTER a submit that the new client-side gate
   refused to fire; the honest update types the reference FIRST
   (the compliant payload shape), keeping the rows discriminating.
   Distinguish "the contract changed, the pin moves in step" from
   "the gate broke the path, the test must adapt" — the fix is the
   same edit, the DOCUMENTATION of why differs.
5. **The API-contract change's blast radius is found by grepping the
   TEST CORPUS for the old payload shape** — making
   filing_reference required broke zero e2e specs (they already
   sent references) and exactly two web suites (the P154
   segregation rows); the service-layer corpus (30+ direct
   file_return callers) is untouched by design (the seam keeps
   str | None). Scope the requirement at the BOUNDARY the evidence
   enters, never at the service seam the test corpus drives — that
   is what kept the change a 4-row API test instead of a 30-file
   repin.

## 8a-tredecies. The P178 gate-honesty/z-sandbox-count/Box-13-CHECK/sid-gate notes (session 365's own walk)

1. **A verification matrix line is only as honest as the COMMAND it
   names — pin every invocation the claim covers** (the
   gate-vs-command divergence, the cycle's live find): the
   P176/P177 sessions claimed "ruff 0 all three gates" while the
   Makefile's own `lint-scripts` target was standing-RED — the
   sessions' third gate was `ruff check scripts/` from the repo
   root (ruff's DEFAULT rule set E4/E7/E9/F EXCLUDES E501, so it
   passes cleanly) while the Makefile's selector INCLUDES E501 under
   the root pyproject's line-length=100. The same words, different
   commands, opposite verdicts. The P160 lesson generalises: every
   gate the matrix names gets a TEST that runs the exact invocation
   (`tests/security/test_scripts_gate_honesty_p178.py` is the P160
   suite's own subprocess shape, extended to the third target) — a
   claim that cannot fail is not a claim.
2. **Run the Makefile's own targets, not reconstructions of them**
   — the environment matters too: `make lint*` needs the backend
   venv's ruff on the PATH (`export PATH=$PWD/.venv/bin:$PATH` from
   `apps/backend`) because the Makefile shells `ruff` bare; and
   `make lint-mypy` shells `python3` (the SANDBOX python, not the
   venv) — on a rebuilt sandbox the dev extras live in the venv, so
   run the ratchet directly
   (`.venv/bin/python ../../scripts/mypy_ratchet.py`) when the bare
   `make` target reports the no-mypy shape. Verify the gate through
   the SAME door the CI uses, or note the divergence honestly.
3. **The z-mirror's expected totals are a TRUTH surface, not
   prose** — the mirror runs the SAME suites from the SAME mounted
   tree, so its "expect N passed" pins must track
   `scripts/status_manifest.json` (now gated by
   `test_z_sandbox_count_parity_p178.py`); the PROVENANCE row (the
   dated live-run record) is history and never re-bases. A mirror
   whose expectations drift three sprints behind is a mirror that
   validates the past. Same class as the corpus gate: the count is
   pinned, never hand-typed.
4. **A DB CHECK is the belt-and-braces pin of what the service
   already guarantees — match the service gate's OWN boundary**
   (the M-08 shape): the P146 filing gate refuses negative boxes AT
   THE STATUTORY BOUNDARY (filing), so the schema CHECK pins
   exactly that boundary (`status NOT IN ('FILED','AMENDED') OR
   box13_total_revenue >= 0`) — NOT a blanket non-negativity that
   would break the compute path (a credit-note-heavy period's
   DRAFT/COMPUTED row legitimately carries a negative computed
   position; the filing refusal is the disclosure, at the boundary
   only). And PostgreSQL has no `ADD CONSTRAINT IF NOT EXISTS` —
   the idempotent rung is the DO-block + `EXCEPTION WHEN
   duplicate_object` (the P104 precedent).
5. **Applying the §13 ladder rung means the RUNG, not the whole
   schema file** — the live lesson this session (the §0.5 trap,
   finally walked): running `psql -f database_schema.sql` against
   `ledgersg_dev` to "apply the rung" is a FULL RESET (the §1 DROP
   SCHEMA ×7 CASCADE) — the demo substrate dies and must be
   re-bootstrapped (`bootstrap_demo_substrate_session40.sh` + the
   compactor, then re-verify: login 200, rls_smoke 13/13; the beat
   rows survive in `public`). The rung's own SQL (the DO-block)
   applied alone is the surgical path; the full file is the
   FRESH-LOAD path (§4). The recovery is 3 minutes when you know
   it; the prevention is one sentence: extract the rung block, psql
   THAT.
6. **A contract-changing fix re-pins the EXISTING test's assertion,
   never deletes the test** (the F-7 shape): the P175
   `test_a_sidless_finish_does_not_extend_a_sid_bound_lineage` row
   pinned `finish == 200` + the not-extended invariant; the P178
   refusal changes the contract to 400 typed — the row re-pins its
   STATUS assertion, keeps its discriminating invariant (now proven
   BY the refusal — no write at all), and ADDS the TTL-owns-expiry
   tail (the aged sid-A window is still live at 240 s: the refusal
   changed nothing). When the fix changes what a test observes, the
   test moves WITH the contract and its invariant gets STRONGER,
   not deleted — the anti-slop doctrine at the test level.

## 8a-quattuordecies. The P184 full-wipe rebuild notes (session 379's own walk)

This session rebuilt on the FULL-WIPE shape (the seed sandbox kept only
`pg/` — the cluster DATA, deb cache, and extracted root — plus `/home/z/.venv`'s
parent and the seed's empty `ledgersg/` checkout; the repo checkout, the venv,
node_modules, and the Redis build were gone). §1-§8 held with four new
observations worth keeping:

1. **The seed sandbox may leave a stray `git init` at `/home/z/my-project`
   (HEAD at an "Initial commit" tracking only the sandbox's own runtime
   files) and an EMPTY `ledgersg/` directory** — a `git -C
   /home/z/my-project/ledgersg status` walks UP and reports that seed repo,
   not the ledgersg tree (the `rev-parse --show-toplevel` is `/home/z/my-project`,
   NOT `.../ledgersg` — check it before trusting any status). The recovery:
   add the origin remote + fetch, `reset --hard` the SEED repo back to its
   own initial commit (restores the seed-tracked runtime files; deletes the
   accidentally checked-out repo files), then `git clone
   https://github.com/nordeim/ledgersg.git /home/z/my-project/ledgersg`
   into the existing EMPTY directory (git accepts an empty target dir).
2. **The P39 "partial survival" shape has a cheaper fix than re-initdb**
   (this session's live find): a recycle that drops only the EMPTY
   housekeeping subdirs (`pg_notify`, `pg_serial`, `pg_snapshots`,
   `pg_stat`, `pg_replslot`, `pg_twophase`, `pg_commit_ts`, `pg_dynshmem`,
   `pg_tblspc`, `pg_logical/{snapshots,mappings}`) fails startup with
   `FATAL: could not open directory "pg_notify"` — §2's documented remedy
   (stop, wipe `pg/data`, re-run the script) also WIPES the databases.
   Recreating the missing dirs (`mkdir -p` + `chmod 700`) and starting
   `pg_ctl` directly keeps BOTH databases, the schema rung, AND the demo
   substrate intact (PG crash-recovers the cluster itself; verified: both
   DBs at v1.2.49 with 129 policies, the demo login 200 immediately
   after — the P186 session re-verified the shape at v1.2.50 with the
   p185 index live). Save the wipe for a cluster that is actually
   corrupt.
3. **The chromium cache surviving with the WRONG build (1200 vs the
   pinned 1208) is itself a recycle shape** — the fresh `npm install` +
   `npx playwright install chromium` re-pins it in minutes; the check is
   `ls /home/z/.cache/ms-playwright/` AFTER the install, not before
   (the §5 note's "a cached older build is the classic trap" cut BOTH
   ways this session: the cache held 1200 and the install overwrote it).
4. **The env legs are happy as three parallel daemons with per-leg
   logs** (`scripts/daemonize.py <leg> /tmp/env-<leg>.log` + a small
   per-leg script that redirects its own output into the same log):
   venv (~2 min), web npm+chromium (~3 min), Redis build (~4 min) —
   the P98 pattern; the final "OK" line lands in the log when each
   leg finishes (grep the leg's marker, never poll processes).

## 8a-vicies. The P215 host-adaptation env-seam notes (session 430's own walk)

The host-adaptation env-seam merge wave's own live lessons (the
sandbox was FULLY-RECYCLED — the third complete rebuild class; the
§1–§7 path ran from nothing and came up green; the baseline
re-proven 3764/3764 + vitest 1314/1314 BEFORE any change; pip-audit
+ npm audit re-proven 0/0 — the per-session cadence pair):

1. **The fresh schema load needs the §15 password meta-variable** —
   `psql -f database_schema.sql` run BARE provisions `ledgersg_app`
   NOLOGIN and skips the password ALTER; the RLS suites then fail
   34-wide on `password authentication failed` until
   `ALTER ROLE ledgersg_app WITH LOGIN PASSWORD
   'CHANGE_ME_IN_PRODUCTION'` runs (or the §4 load-time seam:
   `--set=app_password=CHANGE_ME_IN_PRODUCTION`). A half-loaded
   §15 is invisible until the first psycopg DSN connects.
2. **The decouple empty-row trap is real and measured** —
   `TEST_REDIS_URL=` (an empty `.env` row) resolves to `''`, NOT
   the default; any env seam whose variable might ever appear in
   `.env.example` must either read `os.environ` only (the P62
   doctrine this wave chose for CR-2) or never carry an uncommented
   example row. Verify empty-row behaviour EMPIRICALLY before
   choosing a seam form (`config()` vs `os.environ.get`) — the
   `.env.example`→`.env` copy flow makes every uncommented row live.
3. **A default-parity merge is still a TDD merge** — the RED is the
   seam row against the literal (10 failed / 3 passed this wave: the
   controls proving parity pre-change AND post-change), and the
   honour rows (subprocess / importlib-load) prove the env-set path
   the parity rows cannot. Fresh-module loading via
   `importlib.util.spec_from_file_location` (a unique name) is the
   clean way to re-evaluate a test module's constants under an env
   without disturbing pytest's own collection.
4. **The mid-flight gate catches fire on the wave's own artifacts** —
   the p160 bare-lint gate caught the new module's TC003 import, and
   the p213 gate caught the P215 plan landing before the poster's
   sprint re-aim; both closed in-step (the TYPE_CHECKING block + the
   corpus bump's re-aim). Write the module lint-clean at authoring
   (ruff the file before the first run) and expect the plan-register
   row to fire as soon as the plan file exists.
5. **The live-socket proof belongs in the wave that builds the
   seam** — `TEST_PG_HOST=<socket-dir>` re-run of one DSN suite
   (p147, 4/4) is a one-minute proof that the VPS's actual mode
   works on the canonical host too; measure it BEFORE declaring the
   seam done, and name it in the plan's verification matrix.
6. **A recycled sandbox's `pg/data` may be half-alive** —
   `pg_notify`-missing FATALs at `pg_ctl start` mean the recycle
   dropped runtime subdirectories; stop, wipe `pg/data`, re-run
   `docs/setup_pg_z.sh` (the skill's own §2 recovery row) rather
   than repairing the directory by hand.

## 8a-unvicies. The P214 app-tier doc-truth notes (session 428's own walk)

The app-tier doc-truth wave's own live lessons (the environment
survived intact WITH its processes — the P186 full-survival shape;
the baseline re-proven 3751/3751 + vitest 1314/1314 BEFORE any
change; pip-audit + npm audit re-proven 0/0 — the per-session
cadence pair):

1. **The app-level docs are the richest unpinned-surface family
   left** — the corpus gate pins the repo-ROOT surfaces (README,
   CLAUDE, PAD, DEPLOYMENT §7) and the p213 gate pins the poster +
   Hostinger, but `apps/backend/README.md` + `apps/backend/
   TESTING.md` + `apps/web/STARTUP_GUIDE.md` + `apps/web/README.md`
   carried a six-figure stale inventory (a 3.13+ floor vs the
   pyproject's >=3.12, a v1.2.4 schema row vs the live v1.2.66, a
   130-column claim vs the live census 61, a dead pytest path, a
   nonexistent endpoint row, a wrong test-DB name, a
   "migrations-are-applied" instruction against the --no-migrations
   doctrine, foreign absolute runbook paths, dead npm scripts). The
   sweep must DESCEND into apps/ — the gates now fail it for you
   (test_apptier_doc_truth_p214.py), but the same manual-sweep rule
   holds for every NEW app-level doc.
2. **The URL resolver is a first-class doc-truth source** — an
   endpoint row in a doc can be verified LIVE with
   `django.urls.resolve()` (substituting `{org_id}` with a zero
   UUID) inside a django_db test; the README's
   `/api/v1/{org_id}/invoices/` row had been naming a route that
   never existed while both the route table and the API guide
   carried the truth. Prefer resolution over string-matching when
   the doc claims a route.
3. **A guard target is not a command** — `make migrate` exists in
   the Makefile but as the exit-1 SQL-First guard; a README that
   lists it under "Development Commands" teaches a fresh host to
   run a command that errors by design. A gate row that only checks
   "every make mention exists in the Makefile" would PASS on the
   stale tree — the guard pair (migrate/migrations) needs its own
   not-a-command assertion, and the command parse must be
   line-anchored (`^make …`) so the guard's own comment can still
   name it.
4. **The gate's own regexes need the same wrap-tolerance the P213
   wave learned — applied at authoring time** — four rows needed
   re-anchoring mid-wave this session (a bold-marked tail row
   `Test Count**:`, a parenthesised suffix that moved past the
   regex's literal `\)`, a commands parse that caught the guard's
   comment). Write doc-anchor regexes loose on the SUFFIX (the
   claim's tail moves when the correction adds a note) and strict
   on the ANCHOR (the label); measure RED twice — once on the stale
   tree, once mid-correction.
5. **The manifest-direct idiom keeps the mypy tests pin at rest**
   — the P214 module reads `scripts/status_manifest.json` as typed
   JSON (the P213 lesson, applied at authoring): the pin held at
   3441/3441 with ZERO new typing rows on a 13-row module. A new
   gate that imports cross-tree (status_block) would have grown
   the pin; the JSON read does not.
6. **The corpus bump script now owns the app-tier in-step re-aims**
   — the TESTING.md tail count and the Hostinger figure rows are
   manifest-pinned surfaces that ride the bump script (the p213
   gate's own mid-flight catch, pre-empted): any surface a gate
   pins to the manifest must have its replace-pair in the CURRENT
   wave's bump script, or the gate fails its own wave's bump —
   which is the ratchet working, but it costs a mid-wave cycle
   when forgotten.

## 8a-novemdecies. The P213 unpinned-surface-truth notes (session 426's own walk)

The unpinned-surface truth wave's own live lessons (the environment
survived intact WITH its processes — the P186 full-survival shape;
the baseline re-proven 3742/3742 BEFORE any change; pip-audit +
npm audit re-proven 0/0 — the per-session cadence pair):

1. **The stale-live-figure sweep is a per-session matrix row, the
   posture pair's docs-side twin** — the poster's stat tiles sat
   TWELVE waves behind a green corpus gate (129 policies vs the
   live 141, 39 objects vs 42, the 4,268 fallback vs the 5,142
   badge) because the bump script pins only its own finite trio
   (badge + stat-note + meta). Every wave: sweep the unpinned
   surfaces for era figures, not just the pinned set — the gate
   written this wave (`test_unpinned_surface_truth_p213.py`) now
   fails the sweep for you, but NEW unpinned surfaces appear with
   every new doc; the sweep for them stays manual.
2. **A docs gate must anchor on the LIVE row's structure, never a
   blanket grep** — the poster's own maintenance comment (written
   while closing the wave) legitimately names the PAST "latest
   P178" figures it closed; a `latest P\d+` blanket match failed on
   the wave's own comment. The fix: anchor the check on the tile's
   full `<small>` label ("RED→GREEN sprints · latest P…"), which no
   historical register carries.
3. **Doc-anchor regexes must tolerate the file's own line wraps** —
   the Hostinger skill's §11 manifest row wraps MID-PHRASE
   ("vitest **1314**\n(160 files)"); a pattern ending in a
   literal space then `\s*` can never match the newline-first text.
   Build doc anchors as segment pairs joined with `\s*` — never a
   trailing literal space.
4. **The a11y parity row: an animated counter's no-JS fallback and
   sr-only companion are FOUR fields, not two** — the corpus bump
   updated `data-n` + `data-final` while the visible fallback text
   and the screen-reader companion stayed 4,268 (a sighted user
   reads 5,142; a screen-reader user hears 4,268 — a divergence on
   the accessibility surface). Any counter-adjacent surface check
   must pin all four fields; the P213 bump script now bumps all
   four.
5. **Measure RED before the corpus bump; re-aim the pinned surfaces
   AFTER it** — a new gate that pins surfaces to the manifest
   catches its OWN wave's mid-flight state: the gate went GREEN
   after Leg B, then the corpus bump moved the manifest (3742 →
   3751) and the gate re-flagged the two Hostinger figure rows it
   had just verified (they read the pre-bump "current"). The
   in-step re-aim (3751) closed it — the gate's own first catch,
   on its own wave, exactly the structural ratchet it exists to
   be.
6. **A skip-clearing arithmetic comment is a live claim that moves
   with the suite count** — the Hostinger skill's "3593 passed +
   this 1 = 3594/3594" (the P205-era cage-skip arithmetic) is an
   expect-line an operator diffs a live run against; it now reads
   3750 + 1 = 3751 and is gate-pinned to the manifest.

## 8a-duodevicies. The P212 dependency-security/posture-cadence notes (session 424's own walk)

The dependency-security wave's own live lessons (the environment
survived intact; the full baseline re-proven 3739/3739 BEFORE any
change — the P211 matrix reproduced exactly, zero flakes):

1. **The pip-audit/npm-audit posture pair is a per-session matrix
   row, never an occasional sweep** — SEVEN advisories accumulated
   unobserved on django 6.0.10 between the P70-era last run and this
   session's re-run (the posture check had lapsed out of the session
   convention; the P212 lesson: run `pip-audit --skip-editable` +
   `npm audit` at the baseline of EVERY wave — the forward register
   now carries the cadence row).
2. **A patch-bump wave is still a TDD wave** — the RED is the floor
   gate's row against the OLD venv (measured 1F/2P: the CVE-floor
   row fails at [6, 0, 10]; the manifest↔venv coherence row + the
   floor-constant row are the passing controls), the GREEN is the
   pyproject bump + `pip install -e ".[dev]"` (the editable install
   re-resolves the manifest — `Successfully installed
   django-6.0.11`; never `pip install -U` alone, which would desync
   the manifest from the venv).
3. **The mypy tests pin catches the new gate module's typing rows
   (+1 this wave)** — `tuple(int(p) for p in match.groups())`
   infers `tuple[int, ...]`, not the declared 3-tuple; unpack to the
   named three (`first, second, third = (int(p) for p in ...)`)
   before the return.
4. **A corpus bump script must REPLACE the README's expected-output
   header line, not just assert it** — the
   `# Expected output (post-…): N passed, 0 failed, 0 skipped` line
   carries the count in its header; assert-before-replace fails on
   the first run (the p212 script's own live catch).
5. **The docker-family addendum surfaces sit OUTSIDE the corpus
   gate's pinned set** — `docker/README.md` +
   `docker/z-sandbox-tests-execution_SKILL.md` drifted through a
   GREEN corpus gate for a whole wave (P211 bumped the runner's
   expect-lines + the pinned surfaces but never wrote its own
   addendum rows): every count-moving wave owes BOTH files their
   addendum, pinned or not.
6. **The rls daemon's env needs the §2c convention password** —
   `DB_USER=ledgersg_app` with `DB_PASSWORD=CHANGE_ME_IN_PRODUCTION`
   through `scripts/daemonize.py rls_backend … env DB_NAME=ledgersg_dev
   DB_USER=ledgersg_app DB_PASSWORD=… .venv/bin/python manage.py
   runserver 127.0.0.1:8001 --noreload` (the .env's own DB_USER row is
   the `ledgersg` superuser shape — a different password; the
   daemonize `env` form is the working pattern for env-carrying
   daemons).

## 8a-quindecies. The P211 out-of-band security-notification notes (session 422's own walk)

The notification wave's own live lessons (the environment survived
intact; the full baseline re-proven 3726/3726 BEFORE any change — the
P210 matrix reproduced exactly, zero flakes):

1. **The owner's SMTP side arriving unblocks a standing forward row**
   — F-09 rode three remediation waves' forward registers ("the
   owner's SMTP side" each time); the AgentMail credentials in this
   session's message were the missing half (smtp.agentmail.to:465 SSL,
   the inbox as the user, the API key as the password). Read the
   session message's "Useful for configuring email notifications?"
   as a directive: it names which register row lands this wave.
2. **The notification ride is the OUTBOX, never a bare
   EmailMessage.send** — the P197 `send_via_outbox` seam already
   carries the whole ceremony (queue-in-transaction + best-effort
   dispatch + the bounded-retry drain): the F-09 fix is three new
   KINDS + four call sites, NOT new transport code. Grep for the
   existing delivery seam before writing any email plumbing.
3. **A CHECK-constraint widening is a full schema rung** — v1.2.66
   bumped for three new enum values (the DROP + re-ADD block, the
   fresh-load CREATE TABLE widened in-step, the pin sweep across the
   34 gate files, the §13 ladder row); the census HOLDS at 42/141
   (a replaced constraint adds no object — but the corpus pins the
   FILE, never the statement class; the P123 precedent holds).
4. **The webauthn twin's lock function is `_charge_required_probe`**,
   not `_record_wrong_code` (the TOTP arm's name) — the twin's test
   must ALSO prime `failed_attempts` at the threshold before the
   probe call (the p202 `_cross` convention) or the lock transition
   never fires and the notification row never lands.
5. **AgentMail's IMAP answers NO to the `HEADER Subject` search
   form** — use `SUBJECT "<marker>"` (the plain form); and the
   delivery latency runs past a 5-second window (retry the search:
   the messages landed ~10s after the send in the live run). The
   probe's transcript must never echo the API key (env-only
   credentials, the file shredded after).
6. **The e2e runner reaps its own backend at teardown** — after
   `npm run test:e2e:full` the :8000 daemon you restarted may be
   replaced by the runner's own (a plain-backend restore); re-check
   health + the pid before the live proofs and the screenshots. A
   direct `npx playwright test e2e/mobile-nav.spec.ts` run ALSO needs
   `E2E_DEMO_EMAIL` — the runner mints the per-run credentials; the
   canonical invocation is the runner itself, never the bare spec.

## 8a-quindecies. The P210 read-posture-unification/seed-guard notes (session 420's own walk)

The read-posture unification wave's own live lessons (the environment
survived intact; the full baseline re-proven 3704/3704 BEFORE any
change — the P209 matrix reproduced exactly, zero flakes):

1. **A class-level DRF permission gate on a GET-only view gates
   nothing but the read** — FiscalYearListView carried
   `CanCreateJournals` at class level with a stale docstring naming a
   POST that never existed; the "write gate spill" the external audit
   flagged was the WHOLE of it. Audit any class-level gate whose view
   has no write method: the gate is a read gate wearing a write name.
2. **Postgres UNIQUE(org, name) treats NULL orgs as DISTINCT** — the
   global-role seed re-run silently doubled the five system roles on
   the audit's substrate; the fix is the WHERE NOT EXISTS guard per
   INSERT (an ON CONFLICT clause cannot fire for NULL-org rows). The
   other seed families carry explicit PKs whose re-run fails LOUD
   (duplicate-key) — the roles family was the silent outlier.
3. **A schema SEED edit still earns a version rung** — v1.2.64 bumped
   for five INSERT statements (the P123 seed-edit precedent): the pin
   sweep moved 35 gate files, the §13 ladder row landed, the
   fresh-boot ON_ERROR_STOP census re-proven 42/141. A rung is not
   only for DDL; the corpus pins the FILE, not the statement class.
4. **A live proof of a Viewer posture needs the accepted-membership
   stamp** — the tenant middleware's `verify_membership` requires
   `accepted_at` NOT NULL; a test helper minting `UserOrganisation`
   without the stamp 403s at the MIDDLEWARE (the plain refusal), not
   at the view gate under test. Every role-probe helper must set
   `invited_at`/`accepted_at` or the gate under test never fires.
5. **The org-create serializer refuses a `"uen": null` payload** —
   the live-probe harness must OMIT the key (the blank-UEN NULL
   normalisation is the P206 internal seam; the public payload omits
   the field entirely). A 400 on the org-create probe is this payload
   class, not a gate regression.

## 8a-decies. The P209 envelope-unification/audit-word-rung notes (session 418's own walk)

The envelope-unification wave's own live lessons (the environment
survived intact; the full baseline re-proven 3676/3676 BEFORE any
change — the P208 matrix reproduced exactly, zero flakes):

1. **An apostrophe inside a SQL comment shifts the p158 literal-run
   regex across the whole file** — "report 2's R9-L2" in the new
   rung's comments broke `test_rc_attribution_p158.py`'s
   adjacent-literal scanner (the description-run pairing consumes
   everything from the phantom apostrophe to the next quote). Write
   possessives WITHOUT the apostrophe ("report-2 R9-L2") in every
   comment that lives inside `database_schema.sql`. The failure
   signature is remote from the edit site — the rung lands at line
   8414 and the broken gate reads at line 4090.
2. **A user-scoped entity can never be an org-source for
   `audit.append_event`** — the whitelist only takes org-bearing
   rows; a totp_device emission rides the AUTH shape (entity
   `app_user`, entity_id = the acting user — the function asserts
   `entity_id = user_id`). A NEW action word needs all three sites:
   the function's app_user IN-list, the table-DDL inline CHECK, AND
   every re-add rider block (the `test_schema_rls_generator_drift_p103`
   single-source gate asserts every list is identical — six sites at
   this tree).
3. **`AuditEventLog.emit`'s fail-open swallow poisons the caller's
   transaction** — a failed `SELECT audit.append_event(...)` leaves
   the pytest transaction aborted while the Python code continues
   happily (the next statement dies with "current transaction is
   aborted"). Probe emission outcomes by the RETURN value (None =
   the row did not land), never trust a clean-looking command run.
4. **Measure an envelope sweep by RUNNING the matrix, never by
   grepping asserts** — the 400-path fallout measured at exactly 15
   rows (10 envelope + the vocabulary gate + the lint gates + the
   docs ladder) where the grep feared 60 files: the membership rows
   were the only real consumers; the success-path bracket asserts
   never break. The matrix IS the blast radius.
5. **The DRF fallback wrap is one seam** — `custom_exception_handler`'s
   post-DRF `_envelope_drf_native(response.data, exc)` covers every
   class at once (serializer dicts + detail-only bodies + the bare
   list); the already-envelope bodies return untouched (never
   double-wrap). The web-parity message rule: the FIRST field's
   "field: msg" — the exact string the web's `extractDrfFieldErrors`
   built — keeps every toast byte-identical.

## 8a-novies. The P208 fixture-flip/corpus-sweep/variance-gate notes (session 416's own walk)

The filing-seam four-eyes wave's own live lessons (the environment
survived intact; the full baseline re-proven 3647/3647 — with one
flake honestly noted: `test_reminder_outbox_p186.py`'s partial-failure
row failed ONCE in the first matrix run and passed in isolation AND in
the second full run — a state/order flake, non-reproducing):

1. **A corpus-wide fixture flip needs the blast radius measured
   BEFORE the edit** — the `test_accounts` fixture stamped
   `is_system=True` on EVERY account (a divergence from the real
   seed); flipping it to the seed's true flags (system only for
   1200/1600/2100/2600, control on 1200/2100) broke ~20 test files
   whose MANUAL entries posted to AR/GST. The honest sweep: grep
   `test_accounts\["1200"\]` per file, flip to the non-system twin
   (`1410` — the asset family's operating account), re-run the
   family, fix the assertion literals (`"1200"` count-rows,
   `account_code` filters, the `pagination_fx` variants) one by one.
   The intent of every touched test (balance, locking, concurrency,
   pagination) is preserved — only the ACCOUNT changed, never the
   doctrine under test.
2. **A new gate in `file_return` must be placed BEFORE the
   period-lock gate** — the variance gate (F-06) fires at the status
   checks' family (after the step-up gate + the segregation gate,
   before the OPEN-period gate): the p145 stale-computation triplet's
   designed exit (recompute -> file) now rides the REVIEWED
   attestation (the test inserts `review_return` between the
   recompute and the file — the honest in-step update, the gate's own
   doctrine: the review IS the attestation).
3. **The policy-registry addition is three rows + one read helper**
   — the key constant, the `_validate_four_eyes` validator (the
   registry's own dict shape `{"enabled": bool}`), the
   `POLICY_VALIDATORS` + `_POLICY_DESCRIPTIONS` rows, and the
   `four_eyes_filing_enabled(org_id)` fail-safe read (a corrupt row
   reads OFF). No stamping rider on the save (the MFA key's own
   special case).
4. **The transition census must fire BEFORE the force injection** —
   the frequency-transition check reads the CALLER's payload word
   (`"gst_filing_frequency" in data`) at the top of validate(); the
   P207 IGDS monthly FORCE rewrites the payload dict AFTER it, so the
   statutory force bypasses the census by construction (never a
   special-case flag).
5. **The P207 corpus narrative carried an off-by-one** (3646/+31
   where the truth was 3647/+32 — the numeric fields were right; the
   SKILL §8 line + the manifest note took the narrative shape): the
   P208 bump corrects both in-step. The lesson: the bump script's
   narrative strings must be re-checked against the definitive matrix
   count before the corpus gate runs.

## 8a-vicies. The P207 resolver-rung/None-actor/naive-today/bare-gate notes (session 414's own walk)

The MFA-policy resolver wave's own live lessons (the environment
survived intact — the P206 session's services still running; the
census re-measured 42/141 on both DBs before any change):

1. **A FUNCTION-only schema rung applies to the live DBs by
   extracting the function block and psql -f-ing it on BOTH
   databases** — `sed -n '<start>,<end>p database_schema.sql >
   /tmp/rung.sql` then one `psql -f` per DB (the `CREATE OR REPLACE`
   is idempotent by construction; NO data is touched; the census
   query re-proves 42/141 — a function lives in `pg_proc`, never in
   `information_schema.tables`). The SECURITY DEFINER function's
   owner is the schema-loading superuser (the `ledgersg` role this
   sandbox provisions) — the §19 doctrine's own documented behaviour
   for definer functions; verify with `SELECT proconfig, provolatile
   FROM pg_proc ...` (the pinned search_path + STABLE).
2. **The None-actor contract is implicit in the ORM and MUST become
   explicit in raw-SQL consults**: the pre-P207
   `enforced_mfa_bindings` rode the ORM (a `user_id=None` filter
   answered empty); the resolver's `cursor.execute(..., [str(user_id)])`
   turns None into the STRING "None" → `psycopg InvalidTextRepresentation`
   → the p149 payment family's exact 3-failure signature (the pay path
   threads a None actor when `users_first_of_type` is absent). The
   guard: `if user_id is None: return []` — the honest empty-bindings
   answer, pinned by its own regression row.
3. **`date.today()` in a production serializer trips TWO gates**
   (`tests/invariants/test_no_naive_today.py` +
   `tests/test_gst_read_surface_p109.py`): the doctrine is
   `timezone.localdate()` (TIME_ZONE=Asia/Singapore vs the UTC
   containers — P13/B-6). The 2-failure signature is exact.
4. **The BARE ruff gate (`ruff check .`) is a TEST of its own**
   (`test_lint_gate_honesty_p160`): a targeted `ruff check apps/`
   alone does NOT catch the new test files' TC002 (runtime imports
   that belong in the TYPE_CHECKING block), UP037 (quoted
   annotations under `from __future__ import annotations`), or the
   E501 wraps. New test files pass the FULL bare gate BEFORE the
   full matrix runs — the failures are cheap to fix at the module
   level, expensive to discover at the matrix level.
5. **The mypy tests pin can be PRE-EXISTINGLY drifted**: this tree
   measured 3442 — one over the P203-era 3441 pin — BEFORE any P207
   file existed (proven by `git stash -u` + the same run: both trees
   identical at 3442). The honest repair is the shrink-only
   doctrine's own shape: annotate ONE row (any refused-class row
   whose annotation is NOT a type guess), the tree returns to the
   pin, and the pin itself is NEVER raised. Measure the base tree
   BEFORE assuming your own files caused the drift.

## 8a-septendecies. The P205 monitor-input-operability/derivation-shape/no-rung-wave notes (session 412's own walk)

1. **A monitor's input column is only as real as its WRITE surface —
   audit the writer, not just the reader** (the wave's head, measured
   at the P204 tree): the P203 regime monitors read
   `c.is_gst_registered` (the RC counterparty test) and
   `c.country = 'SG' AND c.is_gst_registered = FALSE` (the OVR §3.2
   B2C test) — columns that exist on the model, are read by the
   detail serializer, and were STILL unsettable: the create serializer
   declared neither, the update serializer accepted the NUMBER
   (`gst_reg_number`, since P11/M-4) but never the FLAG, and DRF
   silently drops every undeclared key. The consequence class: a
   GST-registered B2B customer created through the API carries the
   model default FALSE forever, its REMOTE_SERVICE sales inflate the
   OVR B2C slice, and no surface can correct it. The audit shape that
   found it: read the monitor's SQL, then grep EACH column against
   every write serializer — a column read by production logic but
   absent from every writer is a seam, whatever the reads prove.
   (The P201/R5-M2 precedent is the same lesson: the web app sent
   `contact_type` for years before the serializer declared it.)
2. **A derivation must key on PRESENCE, not truthiness — the absent
   key and the explicit false are different facts** (the P201
   mapping's own discipline, applied to a boolean): a
   `BooleanField(required=False)` with NO default keeps absent keys
   out of `validated_data`, so the derivation
   `if "is_gst_registered" not in attrs and attrs.get("gst_reg_number")`
   can honour BOTH the evidence-first flip (a number-on-file POST
   derives True) AND the operator's explicit word (the
   cancelled-registration edge: `is_gst_registered: false` alongside a
   number is respected, never overridden). A `default=False` on the
   serializer field would have COLLAPSED those two facts into one and
   silently forced every number-carrying POST to True — the
   distinction is the contract. The model keeps its own default at
   creation (absent → FALSE); the serializer never guesses what the
   caller did not send.
3. **A no-rung wave is a valid wave — the version-family machinery is
   conditional on a DDL change** (the P204 sweep's inverse): this
   wave touched serializers, one service line, and web surfaces with
   NO rung (the columns exist since seed), so the version pins stay
   v1.2.61, the §13 ladder gains no row, the census-trio stays
   42/141, and `bump_version_pins_p205.py` does not exist. The
   corpus bump (`bump_status_corpus_p205.py`) still runs — the test
   COUNTS moved (+15/+6) — and the §0a ledger still proves every
   seam. The doctrine: the sweep script exists to move CURRENT-rung
   pins; a wave with no rung moves no pins, and writing a no-op sweep
   would be ceremony, not evidence.

## 8a-sedecies. The P204 smoke-channel/coincidence-predicate/foreground-e2e notes (session 411's own walk)

1. **A live gate's own channel must be SELF-CONTAINED — a gate that
   depends on log freshness is not reproducible** (the rls_smoke
   escape, reproduced live twice before the fix): the smoke's
   discovery list missed THIS environment's daemonized-runserver
   family (`/tmp/daemon-8001.log`, `/tmp/daemon-8000.log`), so the
   :8001 run grepped the :8000 canonical log (the P198
   foreign-channel class recurred); and because the calm register
   mints NOTHING (P196), the grep-the-last-token heuristic could only
   ever find ANOTHER run's already-consumed token — the `token_used`
   false-FAIL whenever the log carries history. Sessions 410 AND 411
   both papered it over with a log rotation; twice is the pattern,
   not the accident. The fix: the daemon names join the
   family-scoped candidates (the "8001" filter keeps its semantics),
   and the verify step marks the channel's byte size, POSTs the
   always-calm resend (the delivery THIS run owns), then greps only
   the appended TAIL in a bounded retry (≤4 × 0.5s). GREEN proof =
   the live smoke 17/17 in DISCOVERY mode with NO rotation, twice
   consecutively — the second run against the first run's own
   consumed tokens, the exact RED condition.
2. **A classification predicate must measure WHAT THE DOCTRINE
   TAKES — a coincidence match is the visitor bug's sibling** (the
   probe's second honesty repair): the P203 wave fixed the scoped
   visitor (the always-True `_none_returning`); the P204 wave found
   the CLASSIFIER — `_classify`'s `len(blockers) == literal_fixable`
   counted a def as a literal-default candidate whenever the
   remaining unknown params happened to EQUAL the fixable count, so
   `walk(patterns, prefix="")` and `_seed_coa(org_id,
   gst_registered=True)` measured as candidates while the
   annotator's own doctrine refuses the WHOLE def on any unknown
   param. The honest predicate: the literal-default class = a def
   whose ONLY unannotated params all carry literal defaults (a def
   with no unannotated params is pure-none). The repaired probe
   re-measures the tail **EMPTY** — and the honest action was NO
   annotation (typing the refused rows would have been a GUESS, the
   doctrine's own refusal; the pin HOLDS). A shrink that annotates
   refused rows is not a shrink — it is drift with extra steps.
3. **The background e2e reaping is deterministic in this sandbox —
   the foreground run is the only reliable shape** (the second
   consecutive session to hit it): session 410's background
   `test:e2e:full` died mid-flight with the reaping; session 411's
   nohup run died SILENTLY at spec 4 (the log's mtime frozen, no
   playwright process left, exit unwitnessed). The 6.1-minute
   foreground run was green on the first attempt. The rule:
   `npm run test:e2e:full` runs in the FOREGROUND with a ≥10-minute
   tool timeout; only the pytest matrix tolerates the background
   (and even then, the doc-surface gates re-run after the wave's
   last edit — see lesson 5).
4. **Launch each daemon with its OWN absolute-venv command** — two
   `nohup … &` launches in one shell line raced the cwd: the second
   daemon's relative `.venv/bin/python` resolved from the wrong
   directory and died with "failed to run command" (the first
   daemon held the correct cwd). The reliable shape: one command per
   tool call, each with the ABSOLUTE venv path
   (`/home/z/my-project/ledgersg/apps/backend/.venv/bin/python`),
   then the health probe on BOTH ports before anything rides them.
5. **A mid-wave matrix is a stale matrix** (the P203 lesson
   repeated, caught BEFORE it lied this time): the background
   pytest launched before the in-step version-family sweep had
   landed, so its early modules ran a mid-wave tree — killed at 61%
   and re-run canonically from the FINAL tree (3579/3579 in 7:30).
   The doc-surface gates (the corpus/doc-truth/parity family) re-run
   as the wave's LAST act, post-bump, because the corpus bump itself
   re-aims the surfaces they pin.

## 8a-quindecies. The P203 registration-class/probe-honesty/canonical-invocation notes (session 410's own walk)

1. **A count claim names its INVOCATION — the canonical matrix is
   `pytest --reuse-db --no-migrations`, never bare `pytest tests/`**
   (the session's first live find): bare `pytest tests/` on the P203
   tree collects 3149 — 388 rows short of the manifest's 3567 —
   because the conftest's collection-time behaviour differs without
   the reuse-db/no-migrations pair. The same tree, the canonical
   flags, collects exactly 3567 (the manifest arithmetic 3537+30
   proven twice). When a matrix count looks "short", compare the
   INVOCATIONS before suspecting the tree: the house full-matrix
   command in DEPLOYMENT §16 is the canonical one, and the manifest
   pins its output.
2. **A measurement tool must MEASURE the truth — an AST visitor that
   early-returns inflates its own doctrine** (the probe bug, fixed at
   the root mid-wave): `scripts/probe_mypy_tail_p202.py`'s scoped
   visitor dispatched `probe.visit(node)` into a
   `visit_FunctionDef` that early-returned, so the OUTER def's own
   body was never visited and `_none_returning` stayed always-True —
   the probe reported 151 multi-line + 11 literal-default candidates
   where the honest class is 18. The P203 annotator inherited the
   visitor, typed value-returning defs `-> None`, and the tests pin
   moved UP (3451 → 3783 — the cascade). The doctrine: fix the TOOL
   (the visitor must walk the outer def's own statements —
   `generic_visit` semantics), revert the damage, re-measure, and
   only then apply the honest insertions — the pin then moves DOWN
   (3451 → 3441) and the shrink is re-pinned in the same commit as
   the annotations (the P202 shrink-commit doctrine). A tail
   "measurement" that cannot see `return` statements in outer defs
   is not measuring the tail.
3. **A wave's support scripts are part of the wave — the
   scripts-gate family header is Definition of Done, not follow-up**
   (the escaped residual the next session's audit caught):
   `scripts/bump_status_corpus_p202.py` landed AFTER the matrix had
   passed its scripts-gate rows, carrying 15 E501s and missing the
   family's `# ruff: noqa: E501` header — a gate-green tree that
   went red the moment the next session ran
   `tests/security/test_scripts_gate_honesty_p178.py` (the gate
   selects E501 explicitly; plain `ruff check scripts/` from the
   repo root passes because the profile excludes it). The Leg-0
   lesson generalises: every script a wave adds lands WITH the
   family header in the same commit the matrix proves, and the
   wave's LAST act re-runs the gate family it touched.
4. **The substrate bootstrap's FAIL on a STANDING verified user is
   the verified posture, not a broken stack** (the
   `token_used` false-FAIL): for an already-verified demo user the
   calm resend (`POST /api/v1/auth/verify-email/`) reuses the
   standing token, the confirm 400s `token_used`, and
   `bootstrap_demo_substrate_session40.sh` reports "FAIL: the
   verification confirm was rejected twice — no live token" while
   the stack is perfectly healthy. Verify with the login probe
   (`POST /api/v1/auth/login/` with the
   `X-LedgerSG-API-Client: v1` header → 200 + a tokens pair) and
   proceed — the FAIL only means "already verified" for a user whose
   token predates the current log rotation.
5. **A targeted family confirmation mirrors the e2e:full runner's
   own steps** — plain `playwright test` outside the runner covers
   only the always-set (the specs skip visibly without
   `E2E_API_URL`); the surgical shape is the runner's steps 1/2/3/4
   at family scope: mint the per-run pair →
   `bootstrap_demo_substrate_session40.sh` under it → export
   `E2E_API_URL`/`E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD`/`E2E_DEMO_UEN`
   → `npx playwright test <the family's spec list>` → the logout
   teardown (blacklist the run's refresh token). Session 410's
   mobile-nav confirmation: 17/17 (the 11 mobile-nav rows + the 6
   navigation rows, both Tailwind v4 `translate`-property
   compiled-contract rows green) — the THIRD consecutive session
   proving the mobile drawer clean; the standing verdict holds: no
   TailwindCSS v4 bug in the tree.

## 8a-duodecies. The P177 reminder-RLS/enrolment-panel/lister-rung notes (session 363's own walk)

1. **A tenant_context with-block is a WINDOW, not a scope — the GUC
   dies at the commit** — `set_config(..., true)` is
   transaction-scoped: the moment the `with tenant_context(...)`
   block exits, the GUC reverts and every query after it runs with
   NULL context. The P176 reminder service queried its milestone
   returns inside the window but its RECIPIENTS outside — under the
   app-role deployment the recipient query returned zero rows and
   the whole flow silently no-op'd, green in dev/pytest (the
   superuser bypasses RLS). The lesson generalises the P174 cycle:
   when a task body has MULTIPLE RLS-bound reads, they all ride the
   SAME window (the breach-clock sweep's own shape) — or each gets
   its own. Never split one loop iteration's reads across the
   window boundary; the two-connection probe (OWNER seeds, APP
   queries) is the one-command proof.
2. **A comment that claims a surface exists is a contract — audit
   it** — the P176 Alert-gate comment said "the prompt and the
   confirm surface ARE the feedback for those codes" for the
   enrolment code, but NO enrolment prompt rendered on any
   dashboard surface (only the login page has the branch). Comments
   that describe behaviour are executable claims: when re-validating
   a sprint, grep for the surface the comment names before trusting
   the gate rows. The enrolment-prompt batch (five surfaces) closed
   a registered forward item AND made the P176 comment true.
3. **The default-flip rung is the honest closure for a footgun
   argument** — four consecutive cycles routed AROUND the
   `p_active_only DEFAULT TRUE` trap (P174 introduced it, P175
   restored the explicit FALSE, P176 remembered FALSE, and each new
   sweep caller had to remember again). Flipping the default (a
   FUNCTION-ONLY rung, the census UNCHANGED, every call site
   already explicit — the inertness pin) costs five test rows and
   makes the SAFE failure direction the path of least resistance:
   a forgotten argument now over-includes a deactivated org's
   sweep rather than silently killing a statutory alert. When the
   repo's own history shows three sprints routing around a default,
   the default is the defect.
4. **The version-family repin rides the schema bump, never precedes
   it** — the repin script's `--check` mode is the gate: apply the
   rung to the schema file + BOTH live DBs first, run the repin
   (79 tokens), then re-run the affected suites (the P174 live-DB
   pair needed its own in-step re-pin: its "the bare default stays
   active-only" assertion moved to "the bare default returns the
   inactive org — the EXPLICIT opt-in filters it"; a contract pin,
   not a weakened test — the new bare-call row asserts MORE).
5. **The mechanical lint gate earns its keep on NEW test files** —
   the P160 `ruff` gates (bare + the mechanical selector) caught
   this sprint's own SIM117 (a nested `with psycopg.connect(...) as
   app: with app.transaction():`) and F401 (an unused `import
   pytest`) LIVE, in-commit, before the push — the same class the
   P176 session caught on the mypy ratchet. The discipline that
   keeps them honest: run the FULL gate matrix after adding test
   files, not just the new suite. And the transient vitest
   "Errors 1" line (an unhandled rejection that did not recur on
   the re-run) is recorded as such — never silently ignored, never
   treated as a flake to suppress.

## 8a-decies. The P175 filing-web-mechanics notes (session 359's own walk)

1. **The audit re-validation found a THIRD defect class — the WEB
   retry mechanics** — P173 found the sid-seam family, P174 the
   RLS-blind beat family; this cycle found that the retry pattern
   the last two sprints established (capture the payload, yield the
   dialog, re-arm the typed-403 branch) had been applied to the
   NEWEST surfaces but never carried BACK to the oldest one: the
   filing flow (P137, the surface that inspired the pattern) still
   dropped `filing_reference` on the verified retry, never yielded
   its dialog, and had no re-arm. The lesson: when a repair
   establishes a PATTERN, sweep EVERY surface of that class in the
   same or the next sprint — the oldest wiring is the most likely
   to predate the doctrine. The vitest row that fails with
   `pointer-events: none` on the prompt's buttons IS the
   overlay-blocking defect, caught live by the test — a row that
   cannot click the prompt is proof the dialog did not yield.
2. **Under the pytest superuser connection, the beat sweeps' bodies
   do not discriminate their dispatch scope** — RLS is bypassed, so
   the per-org body queries see every org's rows regardless of
   which org the loop iterates. The honest functional pin for a
   discovery-scope change is the DISPATCH SPY: patch
   `common.tenant_context.tenant_context` with a recording wrapper
   (the tasks' function-local imports resolve it at call time) and
   assert the org under test IS in the iterated list. The
   app-role two-connection pair pins the RLS side.
3. **A substring gate is evaded by a line-wrap** — the P174
   assertion `"DELIVERED-log cleanup" not in seeder` passed while
   the docstring still carried "DELIVERED-log\n cleanup" (newline
   + indentation). Whitespace-normalise the text before substring
   assertions on prose the humans wrap: `re.sub(r"\s+", " ", text)`.
4. **The background-vitest death struck again** — the §8a-quarterlies
   lesson held: the nohup'd vitest died silently between tool calls
   (log stuck at the RUN header, process gone). Foreground runs
   only; and the same §8a lesson applies to the web dev server —
   `npm run dev` via nohup dies between tool calls, use
   `scripts/daemonize.py` (the repo's own double-fork tool).
5. **The e2e host-OOM honesty** — the shared host's global OOM
   killer SIGKILLs chromium workers under load (the kernel log's
   `global_oom` entry; the killed worker held 12 GB virtual /
   1.7 GB RSS). The container's own `free` showed 2.5 GB available
   — the HOST is the constraint, not the sandbox. The honest close:
   report the SIGKILLs as infrastructure (zero assertion failures
   across every run), never silently re-run until green-by-luck,
   and never claim the suite count the hardware would not deliver.

## 8a-quinquies. The P174 beat-RLS notes (session 357's own walk)

1. **The audit re-validation found a SECOND defect class** — the
   P173 cycle found the sid-seam family; this cycle found the
   RLS-blind beat family: six of the eight seeded Celery sweeps'
   DISCOVERY queries return zero rows under the documented
   `ledgersg_app` serving role (NULL GUC + the strict SELECT
   policies — the P17 doctrine's own text). The pytest suite never
   sees it because the dev/pytest connection is the `ledgersg`
   superuser (RLS-exempt). The lesson: any beat task whose discovery
   is not a SECURITY DEFINER function (or an explicitly privileged
   runtime) is dead in the deployment shape that proves RLS — and
   its logs read as healthy zeros. The honest test shape is the
   P160 two-connection pattern: a fresh psycopg connection as
   `ledgersg_app` (autocommit, raw-SQL seeding through the OWNER
   connection because the ORM fixtures never commit) asserting the
   direct query returns 0 while the lister returns the seeded rows.
2. **SETOF functions have no output column name** — `SELECT id FROM
   core.list_organisation_ids()` is UndefinedColumn; the output
   column is the function's own name. Call `SELECT * FROM
   <fn>()` (or alias the function) for every SETOF lister; only
   `RETURNS TABLE(...)` functions carry named columns. This cost
   two live debugging rounds before the pattern was pinned.
3. **The rung-locator convention, enforced by the re-pin check** —
   the version-pin family re-pin (the P160 convention,
   `scripts/p174_repin_version_family.py`) must SKIP any line
   carrying `s.split(`/`s.find(`: a suite's OWN rung locator keeps
   its own rung's version forever (the P160 lesson, now a script
   rule). The first pass wrongly moved the p160 suite's census
   locator; the --check caught it, the skip rule was added, and the
   locator was restored with a comment that itself avoids the
   version token (the check greps for it).
4. **The docstring is a contract surface** — the
   `MfaEnrolmentRequired` docstring promised a client enrolment
   prompt "straight from the refusal" that no seam surface ever
   rendered (only the login gate's 401 flavour does). When a
   docstring promises more than the code delivers, either deliver
   or amend the docstring IN THE SAME SPRINT the gap is found —
   the honest-contract amendment, never a silent overpromise.

## 8a-quarterlies. The P173 sid-seam notes (session 355's own walk)

1. **The audit re-validation can find NEW defects** — this cycle's
   re-validation of the two 2026-12-09 reports found a live defect no
   audit ever named: `pay_return` called
   `require_step_up(actor_id, scope="gst_payment")` with NO sid (its
   own template `file_return` threads `sid=actor_sid`), so the P149
   lineage gate refused EVERY MFA-enabled caller — fail-closed, but
   the happy path was unreachable. Validate every seam's claims
   live; the doctrine: a window the caller can never bind is a
   broken seam, not a closed one.
2. **Background vitest dies silently in this sandbox** — a
   `nohup npx vitest run &` run is killed ~3 minutes in (no OOM trace
   in dmesg, no summary line — just the RUN header). Foreground runs
   are stable (~197 s). Background pytest survives fine; only the
   node-worker suites need the foreground.
3. **The tests-tree mypy measurement at P173**: 4333 raw / 281 files
   at the sprint's start (the P171-loss remainder + the two P172
   files); the invariants family's top-8 files took it to 4031 (the
   family 536 → 237). The rebuilt annotator
   (`scripts/p173_annotate.py`) + the post-pass
   (`scripts/p173_postfix.py`) ride the same conventions as the lost
   P171 tool: single-line exact rewrites from a learned name->type
   map, multi-line defs and map-misses left for hand-annotation,
   never a default (the P168 doctrine).
4. **The corpus bump catches the AGENTS twin** — the p84 gate pins
   six surfaces, but the PAD-metric-truth gate (p159) additionally
   pins AGENTS.md's Key Metrics row + Test Breakdown table (the
   two-copies doctrine). A bump script that misses them fails the
   suite loudly — extend the script, don't hand-edit.

## 8a-nonies. The P172 audit-residual notes (session 353's own walk)

Four lessons from the audit-residual closure + P171-recovery sprint (NO
schema rung — v1.2.44 holds, the census UNCHANGED at 39/129/34):

1. **The role-password bootstrap seam (THE 22-failure trap):** a bare
   `psql -f database_schema.sql` into both databases leaves
   `ledgersg_app`/`ledgersg_owner` **NOLOGIN** (the P122 fail-closed
   posture — the file ships no password). The first full pytest run
   then fails with 22 password-authentication failures (the RLS
   fail-closed, MFA-RLS, audit-SECDEF, and app-role-timeout families
   — every suite that connects as the serving role). The fix is the
   §3 ALTER ROLE pair on BOTH databases (or the load-time
   `--set=app_password` seam); DEPLOYMENT §4b now documents it as an
   explicit step. The §0 convention row (the `ledgersg_app` /
   `CHANGE_ME_IN_PRODUCTION` password) is the same lesson — the
   22-failure shape is its full-suite manifestation.
2. **The ratchet's interpreter:** `python3 scripts/mypy_ratchet.py`
   from the repo root uses the SANDBOX interpreter (no mypy — the
   gate correctly FAILS with the "no-mypy shape, not a clean run"
   refusal). The gate must run with the backend venv python:
   `apps/backend/.venv/bin/python scripts/mypy_ratchet.py` (or
   `make -C apps/backend lint-mypy` from a venv-active shell). The
   script's own P58 lesson (sys.executable, not a hardcoded path)
   works only when sys.executable IS the venv's.
3. **The mobile-nav audit's dependencies:** the standalone
   `node scripts/mobile-nav-audit.js` needs BOTH the web dev server
   on :3000 AND the canonical demo substrate (the e2e credential
   runner mints its own pair; the audit script still logs in as
   `demo@ledgersg.sg` — run
   `bash scripts/bootstrap_demo_substrate_session40.sh` first).
   The playwright standalone spec `e2e/mobile-nav.spec.ts` fails
   7/7 without E2E_DEMO_EMAIL — run it through
   `npm run test:e2e:full -- e2e/mobile-nav.spec.ts` (the runner's
   per-run credentials), never bare `npx playwright test`.
4. **The P171-loss validation (the honest recovery doctrine):** a
   pushed-commit check is the FIRST act of a recovery session —
   `git log --oneline -5` + a mypy measurement of the lost sprint's
   surface. This session re-measured the top-level tests/ tree at
   the exact pre-P171 4399 raw / 286 files: the work was genuinely
   gone, not silently landed. The recovery slice (Leg A: conftest +
   middleware + performance + check_docker_health, 65 raw → 0) then
   re-ran the lost sprint's first leg with the P171 session log's
   own lesson applied (the conftest rebind block is LIVE — block
   ignores, never deletion).

## 8a-sexies. The P157 per-org MFA-policy notes (session 324's own walk)

Five lessons from the per-org MFA policy sprint (NO schema rung — the
`core.organisation_setting` key-value table's FIRST API consumers; the
census HELD at 39/129/34):

1. **The bootstrap-window interaction (the capture walk's own live
   find):** the P150/H-01 org-creation grandfather stamps the
   factor-less CREATOR's 14-day `mfa_enrolment_deadline` at
   org-create — so a policy-save dogfood precheck on a FRESH org's
   owner must expect `stamped_enrolment_windows: 0` (the ACTIVE
   bootstrap window is never moved — the never-weaken rule), never
   `1`. The fresh-window stamping itself is provable only on a
   NULL/past-deadline member (the backend suite's rows), not on the
   creator.
2. **The roles-catalogue duplicate-name shape:** the P88 merged set
   (`org_id IS NULL OR org_id = org`) lists BOTH the global system
   seed AND the org-scoped row under ONE name for every org whose
   creation minted its own Owner/Admin/... rows. The invite dropdown
   keys by role ID and tolerates the pair; a NAME-KEYED consumer (the
   MFA policy card) must dedupe by name or render colliding toggles
   (the capture walk's strict-mode violation caught it live). Pinned
   by the card suite's collapse test.
3. **The e2e ad-hoc-run credential trap:** running the mobile-nav
   trio standalone with `E2E_API_URL` set fails on the P99 per-run
   credential contract (`E2E_DEMO_EMAIL is not set — the runner
   mints them`) — 7 failed tests that are NOT navigation defects. The
   17's honest evidence is the `e2e:full` 89/89 (the trio rides the
   suite; a skip would read 69). NEVER re-run e2e specs ad hoc without
   the runner's env and expect a verdict.
4. **The mypy stash-comparison trap:** `git stash` WITHOUT `-u` leaves
   the sprint's UNTRACKED new module on disk — the "base" run includes
   it and the diff is meaningless. Include untracked files (`git stash
   -u`) or diff the touched files' error classes directly; the honest
   regression signal is the normalized-class diff against the true
   base, plus fixing every genuinely-new line at the source (the
   unparameterized `dict` annotation in the new service was caught
   and fixed in-sprint — the ratchet HELD at 701/823).
5. **The dead-exports gate catches sprint residue at FULL-RUN time,
   not at write time:** the P69 zero-referenced-export gate flagged
   two redundant alias constants only during the full vitest run —
   the P69 disposition is Delete, and the fix is trivial when caught;
   run the FULL suite before the corpus bump, never bump from the new
   suites' green alone.

## 8a-quinquies. The P156 partial-exemption notes (session 322's own walk)

Five lessons from the partial-exemption completion sprint (schema rung
v1.2.42 — COLUMN-ONLY + a FUNCTION-ONLY rider; the census UNCHANGED at
39/129/34, verified on both DBs):

1. **The twin-OVERLOAD trap (a signature change is NOT a replace):**
   `CREATE OR REPLACE FUNCTION` with a DIFFERENT parameter list
   (the twin's new `p_incidental_exempt`) creates an OVERLOAD, not a
   replacement — the pre-P156 3-arg body keeps winning every old-arity
   call and the parity tests pass against the WRONG body. The rung
   must `DROP FUNCTION IF EXISTS gst.compute_f5_return(UUID, DATE,
   DATE)` (the fresh load never creates it; the DROP is the existing
   host's ladder step, carried in DEPLOYMENT §13 alongside the
   column ALTERs — the p110 fresh-boot gate and the §13 ladder both
   re-prove it).
2. **The N2 bound (the incidental deduction's pool):** the reg 29(3)
   self-assessed declaration deducts from the DENOMINATOR, but its
   bound is the period's NON-reg-33 exempt value (Box 3 − the reg-33
   figure) — note N2 of the IRAS formula: regulation 33 exempt
   supplies are NEVER deductible. The typed `incidental_exceeds_exempt`
   refusal enforces the bound and a zero pool refuses outright (there
   is nothing to deduct — declare after computing).
3. **The statutory-example-as-fixture doctrine:** the LPA proposal's
   headline test IS the IRAS guide's own Appendix-3 worked example
   (the 86.48→86% whole-percent annual rate, $39,316.39 claimed,
   $38,473.60 recoverable, the $842.79 over-claim) — the guide's own
   numbers make the fixture self-evidencing, and the para-7.2
   whole-percent rounding is what makes the worked example
   bit-reproducible. The refusal-to-invent doctrine applies to tests
   too: never invent a statutory figure when the guide prints one.
4. **The mypy shrink verification:** the ratchet reported 701 vs
   P155's 702 — a SHRINK (allowed: the count may shrink, never grow)
   still deserves attribution before recording: the normalized-class
   diff against the BASE worktree (§8a-quater lesson 2's method; the
   worktree needs the gitignored `.env` copied in) proved ONE retired
   class (the base's last untyped `request` view in apps/gst/views.py,
   annotated with the sprint's new views) and ZERO new classes. The
   skill's §8 line records the honest current count.
5. **The nohup-vitest trap + the staged-bump trust rule (this
   session's own live finds):** `nohup npx vitest run &` from the
   agent shell dies SILENTLY (a 0-byte log, no process, exit unknown)
   while the same pattern works for pytest — vitest must run in the
   FOREGROUND (the 1057-suite takes ~3 min); and a corpus bump left
   STAGED by an interrupted session is a HYPOTHESIS until the full
   gates re-run: the manifest claimed 2765/1057/86 → badge 3908 and
   BOTH full runs (pytest 2765, vitest 1057) had to prove it before
   the bump was trusted. Never hand-revert a staged bump either —
   re-run the bump script if the measured numbers disagree.

## 8b. The P119 full-wipe rebuild note (session 261's own walk)

This session rebuilt on the FULL-WIPE shape and §1-§8 held verbatim, with
three observations worth keeping: (1) the four independent legs (PG via
setup_pg_z.sh, the Redis 7.2.5 source build, the backend venv, npm
install + the chromium download AFTER the version resolve) ran as
background legs in parallel — the whole rebuild is ~25 minutes wall
clock; (2) the pg_trigger_depth() seam (direct DELETE fires a row
trigger at depth 1, an FK-cascade delete at depth ≥ 2 — verified live on
PG 17 with a two-table probe before the §11e guards were designed
around it) is the pattern for any future guard that must refuse direct
statement deletes while org-cascade cleanup passes; (3) the
journal.line org FK is RESTRICT — an org carrying journal entries
cannot be deleted at all, so the entry-header delete guard's depth
check is belt-and-braces, not load-bearing. The §7a OOM lesson held:
the /tmp/backend.log was truncated BEFORE the two e2e:full runs — both
first-run clean (81/81 ×2).

## 8b-bis. The P139 survived-data recovery notes (session 288's own walk)

The full-wipe recycle with the PG DATA DIR SURVIVING (the session-288
shape — the first observed: the repo, the venv, node_modules, and the
Redis build all gone; `/home/z/my-project/pg/data` intact with BOTH
databases and the demo substrate at v1.2.32):

1. **The housekeeping-dir recovery beats the wipe-and-reload**: a
   recycled `pg/data` loses its EMPTY housekeeping subdirs (`pg_notify`,
   `pg_serial`, `pg_snapshots`, `pg_stat`, `pg_stat_tmp`, `pg_tblspc`,
   `pg_twophase`, `pg_replslot`, `pg_commit_ts`, `pg_dynshmem`, and
   `pg_logical/snapshots` + `pg_logical/mappings`). The first startup
   FATALs on each in turn — recreate them ALL with `mkdir -p`, `rm -f
   postmaster.pid`, and `pg_ctl start` recovers the cluster WITH its
   data (the §0c wipe path — `setup_pg_z.sh` re-initdbs and costs the
   schema reload + the substrate bootstrap — the recovery saves both).
   The WAL recovery runs automatically on the first start ("database
   system was not properly shut down; automatic recovery in progress").
2. **The venv is NOT in the repo tree on the survived shape**: the
   backend venv lives at `apps/backend/.venv` (repo-internal — lost
   with the repo) — rebuild it with §5's pip path (~6 min); the
   `/home/z/.venv` at the sandbox root is the sandbox's own python,
   NOT the project's (a trap: it lacks the project deps).
3. **The one-shot rung applier's function pins**: re-applying a rung
   that re-creates `audit.log_change` from the schema text DROPS the
   function's `SET search_path` proconfig (the §17g ALTER lives outside
   the rung) — the applier must re-run the `ALTER FUNCTION
   audit.log_change() SET search_path = pg_catalog, audit, public;`
   after the CREATE OR REPLACE (the rls_conformance gate catches the
   loss; `append_event` pins its search_path INLINE so it needs no
   ALTER).
4. **Never run ad-hoc django probes outside pytest transactions**: a
   `django.setup()` probe against the testing settings writes
   NON-transactional rows into `test_ledgersg_dev` (the audit trail
   especially — the P136 audit tests' `count() == 1` window filters
   then see the residue). Purge the orphans (`DELETE FROM
   audit.event_log WHERE entity_table='…' AND entity_id::text NOT IN
   (SELECT id::text FROM core.…)`), or drive the probe inside pytest.

This session's matrix on the full-scratch rebuild (the repo re-cloned,
Redis/venv/node_modules rebuilt from source; the PG data restored
through the §9 housekeeping-dir repair): backend **2463 ×2** ·
vitest **997/997** · e2e:full **83/83 first-run clean** · ruff 0 ·
mypy 683≤823 · mobile-nav 17/17 (the verdict #102).

The session-292 matrix on the FULL-SURVIVAL recycle (nothing rebuilt —
PG/Redis/venv/node_modules/chromium all alive with both dev servers
and the substrate; one `git pull`): backend **2486 ×2** · vitest
**1000/1000** · e2e:full **83/83** · tsc/eslint 0 · ruff 0 · mypy
683≤823 · mobile-nav 17/17 (the verdict #103). The survival shape
cuts the restore to zero — but the §8 readiness gate is STILL
mandatory before any change (the baselines must reproduce the
manifest exactly, and the schema census is verified on both DBs —
this session's entry point). The
prior session's recovered-stack matrix: backend 2454 ×2 · vitest
987/987 · e2e:full 82/82.

The session-294 matrix on the RECOVERED-DATA rebuild (the session-288
shape: the PG data directory survived the recycle with both databases
at v1.2.34 — recovered through the §9 housekeeping-dir repair, zero
data loss; Redis + the venv + node_modules rebuilt from source, both
dev servers re-daemonized, the substrate survived intact): backend
**2515 ×2** · vitest **1005/1005** · e2e:full **83/83** · tsc/eslint 0 ·
ruff 0 · mypy 683≤823 · mobile-nav 17/17 (the verdict #104) · the
translate probe PASS (sequential).

The session-296 matrix on the RECOVERED-DATA rebuild (the same
session-288/294 shape: the PG data survived at v1.2.35 on both
databases — the census 39/129 verified on both through the §9
housekeeping-dir repair; Redis + the venv + node_modules rebuilt as
three parallel daemon legs; the chromium-1208 re-pulled after the
version resolve; the substrate survived — the login 200 immediately):
backend **2515 ×2** · vitest **1005/1005** · e2e:full **85/85 ×2** (the
P143 pair: +2 the registered e2e journeys — the passkey passwordless
journey + the forced-reset journey riding the runner's corpus legs)
· tsc/eslint 0 · ruff 0 · mypy 683≤823 · mobile-nav 17/17 (the verdict
#105) · the translate probe PASS · the env sweep zero drift. NOTE —
the P143 e2e:full runner now RESTARTS the backend mid-run (the
forced-reset legs: the corpus-equipped restart before the suite, the
plain-backend restore at teardown): the runner truncates
/tmp/backend.log at each restart (the §7a doctrine now rides the
runner itself), and a backend NOT started the daemonized-runserver
way makes the forced-reset spec SKIP visibly (never a crash — the
legs fail soft without the E2E_FORCED_RESET_* env).

The session-298 matrix on the RECOVERED-DATA rebuild (the same
session-288/294/296 shape: the PG data survived at v1.2.35 on both
databases — the census 39/129 verified on both through the §9
housekeeping-dir repair; Redis + the venv + node_modules rebuilt as
three parallel daemon legs; the chromium-1208 re-pulled; the
substrate survived — the login 200 immediately): backend **2522 ×2**
(+7 the P144 read-only-transaction doctrine suite) · vitest
**1005/1005** · e2e:full **85/85** · tsc/eslint 0 · ruff 0 · mypy
683/823 (ZERO growth) · mobile-nav 17/17 (the verdict #106) · the
translate probe PASS · the env sweep zero drift. NOTE — the P144
doctrine: safe-method requests (GET / HEAD / OPTIONS) run inside SET
TRANSACTION READ ONLY transactions at the middleware seam — if a
future GET-shaped view writes, the suite fails loudly with the
PostgreSQL 25006 read_only_sql_transaction refusal (triage the
view, never blanket-exempt the middleware); and the e2e/background
lesson re-confirmed: a bare `nohup npm run test:e2e:full &` DIES at
the tool-call boundary — daemonize long runs through
`scripts/daemonize.py` (the §9 row's own doctrine, re-walked).

## 8a-vicies-tertia. The P243 five-report-wave notes (session 500's own walk)

The sandbox was RECYCLED (all processes gone, the workspace tree
itself intact) and the full stack rebuilt from scratch on 2026-12-18
— the P242 tree's full matrix validated green FIRST (pytest 4377 ·
vitest 1316 · tsc/eslint/ruff ×3/mypy both ratchets 0 · rls_smoke
17/17 as ledgersg_app on :8001 · the env sweep · the Docker
self-test · mobile-nav 17/17 · e2e:full 89/89 — the 43rd consecutive
mobile-nav live proof), then the P243 wave executed. The lessons this
walk re-proved, in the order they bit:

1. **The §7 startup block is exact** — `docs/setup_pg_z.sh` (PG_BASE
   default is the sandbox layout; export it on any other host), the
   role-ledgersg + BOTH-databases + SUPERUSER schema load, the
   `ledgersg_app` LOGIN ALTER (the schema's §15 provisions the role
   NOLOGIN without the `-v app_password=` load variable — the §0
   convention `ALTER ROLE ... PASSWORD 'CHANGE_ME_IN_PRODUCTION'`),
   `setup_leg_redis.sh`, `setup_leg_venv.sh`, `setup_leg_web.sh`,
   the `sed` DB_HOST form for `.env`, `manage.py migrate --noinput`,
   the daemonize.py backend + `bootstrap_demo_substrate_session40.sh`
   (401-before / 200-after the login probe brackets it), daemonize.py
   web → the 307 on `/`.
2. **The P242 module's census probe shape is the canonical one** —
   `information_schema.tables` + `NOT LIKE 'auth_%'/'django_%'/
   'token_blacklist_%'` + `pg_policies`; the v1.2.82 riders HOLD
   47/151 on both live DBs (the fresh-boot proof: drop/create a
   scratch DB + `psql -v ON_ERROR_STOP=1 -f database_schema.sql` —
   the p110 gate caught the FIRST placement of the §P243 block riding
   above the §P239 table it alters; dependency order is not
   optional).
3. **The apply-script family is env-parameterized since P243** —
   `scripts/apply_p243_rung.py` reads PG_BIN/PGHOST/PGUSER/
   PGDATABASE/PGTESTDATABASE/PGPASSWORD from the environment (never
   a password literal); `--resolve-only` prints the resolved shape.
4. **The re-apply lesson**: when a rung block contains a `CREATE OR
   REPLACE FUNCTION` that ALSO exists earlier in the file (the §P240
   original vs the §P243 re-definition), extraction by
   first-occurrence re-applies the OLD body — split on the LAST
   occurrence (or anchor on the §-header).
5. **The ruff/mypy gate pair on touched code**: the two-tree mypy
   ratchets stay 0/0 + 3431/3431 — the P263 wave's slice moved the
   seam-hardening rows to the locked-read reality (the g1/g1b
   re-aim) and the OrganisationPeppolSettings null=True conformance
   fix (the DDL's nullable column) retired the last drift.

## 8a-vicies-quarta. The P244 ledger-rung notes (session 501's own walk)

The sandbox survived intact (no recycle — the P242/P243 walks'
processes still up). The P243 tree was validated FIRST (the recert
run), then the P244 wave executed. The lessons this walk adds:

1. **The v1.2.83 ledger rung applies via
   `PGPASSWORD=... python3 scripts/apply_p244_rung.py`** — the
   env-parameterized apply family's second member; the stamp helper
   (`scripts/_stamp_schema_rung.py`) upserts the live file SHA-256 +
   the apply-path provenance on BOTH databases.
2. **The fresh-boot census row counts the SCRATCH load, never the
   live dev DB** — the live dev DB carries Django-managed rows in
   the same schemas (60 tables vs the fresh 46); the p110
   canonical census query + a scratch database is the honest proof
   (the a2/a7 scratch-load pattern).
3. **The §17b GLOBAL-table shape**: GRANT SELECT + the explicit
   REVOKE of the write kinds + ENABLE ROW LEVEL SECURITY + the ONE
   policy — the default-privileges inheritance would otherwise hand
   the app role the writes.
4. **The E111 boot check registers on the same
   `_p243_checks` registry** — insertion between another check's
   decorator and body breaks it (the checks registry parses
   module-level functions whole); place new checks AFTER the
   previous function's complete body.

## 9. Troubleshooting (the failure shapes and their one-line fixes)

| Symptom | Cause | Fix |
| --- | --- | --- |
| `schema "core" does not exist` (1000+ errors) | test DB empty/wiped | reload: `psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f database_schema.sql` |
| 13× (or the 22-family: RLS fail-closed + MFA-RLS + audit-SECDEF + app-role-timeout all failing at connect) `password authentication failed for user "ledgersg_app"` | custom app-role password — or the schema loaded WITHOUT the bootstrap seam (the roles stay NOLOGIN, the P122 posture) | `ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';` on BOTH databases — see DEPLOYMENT §4b; the load-time `--set=app_password` seam avoids it entirely |
| `test_log_dir_default_is_var_log_ledgersg` fails | `.env` overrode LOG_DIR | restore `LOG_DIR=/var/log/ledgersg` in `.env` |
| `null value in column "name" of relation "django_content_type"` | a `manage.py test`/migrate ran on the test DB | `DROP TABLE public.django_content_type CASCADE;` then reload the schema (§3) |
| `Executable doesn't exist ... chromium_headless_shell-1208` | cached chromium older than `@playwright/test` | `npx playwright install chromium` (after `npm install`) |
| backend 500s with `tenant_context_error` | Redis not running | §4 start + PING check |
| `database "test_ledgersg_dev" already exists` prompt on `manage.py test` | that runner is not this repo's (P79 deleted it) | use `pytest` only, per DEPLOYMENT §7 |
| p53/p54/p55 probe FAIL that passes on re-run | probe raced a concurrent suite | re-run sequentially; never overlap with suites — and the SAME shape applies to `scripts/translate-probe-session53.js` (observed live at P91: the mid-flight interpolation check failed under a concurrent pytest+vitest load, PASSed sequential with mid-flight 7) |
| setup script says running but connect fails | stale `pg/data` half-alive | stop, `rm -rf pg/data`, re-run `docs/setup_pg_z.sh` |
| dev servers died between tool calls (curl 000 / connection refused) | a bare `nohup ... & disown` is reaped with the tool call's process group on the full-wipe host class (P87's live lesson) | start both via `python3 scripts/daemonize.py <name> <log> <cwd> <cmd...>` — the double-fork + setsid survives; pg_ctl/redis-server daemons were never affected |
| `test_sweep_iterates_every_org` (the P83 overdue test) fails between 16:00 UTC and midnight UTC | the date-line window: fixtures on `date.today()` (UTC+8) vs the task's UTC filter (P84, fixed) | already fixed in-tree — if it fails again, the `_today()` derivation was reverted; never reintroduce `date.today()` |
| `test_no_status_corpus_drift_p84` fails after a suite-count change | the manifest was not bumped with the surfaces | edit `scripts/status_manifest.json` AND the six surfaces together (backend row, README intro/badge/comment, CLAUDE/PAD rows, this file's §7 note) |
| `test_account_security_p101.py::TestRateLimitKeying::test_default_keying_ignores_the_forwarded_header` fails on a FRESH sandbox (assert `'' is None`) | the §6 `.env` (sed-copied from `.env.example`) carries the documented "unset = blank" line `RATELIMIT_IP_META_KEY=` — python-decouple resolves the blank to `""`, not the settings default `None` (the F-0 find, P106; the pre-P106 sessions never hit it because their `.env` predated the P104 example additions) | fixed in-tree at P106 (base.py normalizes blank→None with `or None`); if it recurs, the normalization was reverted — never edit the `.env` to dodge it |
| membership tests fail on a non-Redis cache backend | the SCAN walk needs the Redis backend's raw client | run with the standard `CACHES` (redis://localhost:6379/1); the sweep degrades to the TTL bound otherwise (logged, not raised) |
| `make lint-mechanical` fails with `ruff: No such file or directory` | the Makefile invokes bare `ruff`, and the venv's bin is not on PATH | run the underlying gate with the venv binary: `cd apps/backend && .venv/bin/ruff check --select W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108 apps common config tests` — or `export PATH="$PWD/.venv/bin:$PATH"` first; also the honest P98 lesson: a RED gate at HEAD (an I001 the P97 semantic commit introduced) can hide behind this PATH failure — always run the gate to completion after the fix |
| a fresh clone reproduces every gate but `make lint-mechanical` reports 1+ I001 that the last sprint's report claimed was 0 | the prior session's format sweep (`ruff format`) never sorts imports — a semantic commit touching an import block can land I001 AFTER the sweep | fix it mechanically (`ruff check --fix <file>`), its own commit, the gate re-run green is the proof (the P98 opener) |
| a raw bash `/dev/tcp` port probe (redis/pg connectivity check) breaks the agent session — the host policy blocks the pattern (observed P88; the whole tool session 403'd after one probe) | reverse-shell-shaped commands are denied | probe ports with a plain client (`redis-cli ping`, `psql -c 'SELECT 1'`) or a tiny Python `socket.create_connection` — never bash `/dev/tcp` |
| PG refuses to start after a recycle that kept `pg/data` — `could not open directory "pg_notify"` (or `pg_serial`, `pg_snapshots`, `pg_stat_tmp`, `pg_replslot`, `pg_tblspc`, `pg_twophase`), then after those are recreated the end-of-recovery checkpoint dies on `could not open directory "pg_logical/snapshots"` | the P39-class half-alive data dir: the recycle drops the EMPTY housekeeping subdirs while BOTH live databases remain fully intact in `base/` | the NON-DESTRUCTIVE repair (P90, walked live; re-walked session 240 on the full-tree-wipe recycle, which also dropped `pg_dynshmem`, `pg_stat` and `pg_wal/archive_status`): `cd pg/data && rm -f postmaster.pid && mkdir -p pg_commit_ts pg_dynshmem pg_notify pg_replslot pg_serial pg_snapshots pg_stat pg_stat_tmp pg_tblspc pg_twophase pg_logical/snapshots pg_logical/mappings pg_wal/archive_status pg_multixact/offsets pg_multixact/members` (chmod 700 the set) then `pg_ctl start` — WAL recovery finishes on its own; verify with the §3 counts (both DBs, tables + policies) BEFORE considering §2's destructive path. Only a genuinely STALE cluster (corruption, wrong PG_VERSION) takes §2's `rm -rf pg/data` — the surviving-data shape never needs it |
| screenshots needed for a new sprint | the per-session capture scripts were consolidated (P86) | `node scripts/capture-screenshots-session.js <session>` then `python3 scripts/verify-screenshots-session.py <session>` — the 8 standing surfaces, numbering derived from the session argument (192 -> 640-647; 198 -> 688-695) |
| the P89 e2e claim journey needs the email-token | the console EmailBackend writes the delivered email to the dev server's stdout log (the real channel — the token exists NOWHERE else) | the spec reads `E2E_BACKEND_LOG` (default `/tmp/backend.log`, the canonical daemonize location) and normalises the quoted-printable MIME (`=3D` for `=`, `=\n` soft breaks) before extracting the link — the convention for any future email-token e2e |
| `test_rls_conformance.py::test_audit_log_change_pins_search_path` fails after applying a schema rung that re-creates `audit.log_change` | the CREATE OR REPLACE text lives in §11a but the search_path PIN is a separate ALTER at §17g — a rung extracted from §11a alone drops the function's proconfig | include the `ALTER FUNCTION audit.log_change() SET search_path = pg_catalog, audit, public;` in the rung (the P132 live catch — the schema's P132 block now carries it inline; both DBs re-pinned) |
| the p110 fresh-boot gate (`test_docker_backend_stack_p110.py`) fails after adding a trigger rung whose tables CREATE at the file's tail | the P104 end-of-file entity convention: several security-artifact tables are created LATE in database_schema.sql — a rung block inserted BEFORE their CREATE block forward-references a not-yet-created table, and the official entrypoint's `ON_ERROR_STOP=1` initdb load aborts | place the rung block AFTER the last referenced table's own CREATE/RLS block (the P133 live catch: the v1.2.29 rung initially sat before the P104 end-of-file table blocks; the gate caught it; the rung now rides after them) |
| the email-invitations e2e specs fail (`the full claim journey`) on a restarted backend | the backend daemon MUST log to the canonical `/tmp/backend.log` — the spec's `E2E_BACKEND_LOG` default — or the delivered email (and its claim token) lands in the wrong file (observed P99: a restart with an ad-hoc log path made the token unreadable) | daemonize the backend with the canonical path: `nohup .venv/bin/python ../../scripts/daemonize.py backend /tmp/backend.log <cwd> bash -lc 'exec .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload'` |
| a long-running command (e2e:full, ~6 min) dies when its tool call ends | the sandbox reaps the process group at the tool-call boundary — plain `nohup ... &` does NOT survive | run it through the repo's own `scripts/daemonize.py` (the double-fork) or in a foreground tool call with a timeout that covers the run |
| the per-run e2e bootstrap fails at step 2 (`no org`) with `uen: ["An organisation with this UEN already exists."]` | the org UEN is unique repo-wide — a second run's org collides with the static demo UEN | the runner mints a unique UEN per run (`E2E_DEMO_UEN` — the substrate script honours it; the documented default stays 202612345D) |
| the substrate echoes "F5 return OK" but the return is DRAFT (the F5 e2e/capture surfaces see no boxes) | an interrupted prior run left a DRAFT return; the step-5 count guard used to skip the compute at count ≥ 1 (the P50 comment's own false-OK class) | P99 fixed the script — a pre-existing DRAFT return is COMPUTED on re-run; on any host predating P99, POST `/gst/returns/{id}/?force=true` manually |
| a schema sprint reloads both databases while the dev server is up | the RUNNING server holds the OLD model code against the NEW schema (the `--noreload` convention) — the first write through a new column 500s (observed P99: the F5 compute against the new CHECKs; recurred P100: the substrate's invoice creation 500ing on chk_document_number_allocation under the pre-P100 creation-time allocation; recurred P101 in reverse — the schema loads v1.2.10 while the OLD server code still INSERTs app_user rows through the pre-P101 column list, the first register 500ing on failed_login_attempts) | restart the backend daemon after any schema/code change; the health endpoint alone does not prove the model code is current — the substrate bootstrap is the de-facto model-code probe (its first document write exercises the new contract; its first USER write exercises the auth-model contract) |
| a Docker-facing sprint needs verification but the sandbox has no daemon (`docker`/`podman` absent, no socket) | the P11/P93 constraint: containers cannot be built or booted here | verify STATICALLY — the standing stack gates (`tests/security/test_docker_backend_stack_p93.py` + `_p94.py` + `_p95.py` + `_p98.py`: the compose service set, the both-database bootstrap, the Dockerfile/.dockerignore contracts, the health check's `--self-test`, the orchestrator's compose wrapping + `bash -n`, the least-privilege contracts, the seed/manage agent ergonomics), plus the health check's designed exit-2 SKIP in a daemonless environment (a designed skip, never a traceback — callers distinguish "all green" from "could not check"); the live build-and-boot proof stays registered for a daemon-equipped host |
| a heredoc or tool-transport string silently loses `[m` (e.g. `matches[matches` became `matchesatches`, P89) | the host's command transport mangles the literal `[m` sequence in both input and output display | verify suspicious text with `python3 -c "open(...).read()"` probes (constructed needles, no literal `[m`), or use the file-edit tools; the file on disk is usually CORRECT — only the display lies |
| an orchestrator/script colour constant reads as `RED='\033'` (bare ESC, "the P128 bug") in EVERY grep/python display — two sessions each "found" and "repaired" it | the display transport eats the literal CSI styling sequences (`[0;31m`) — the constant on disk is the STYLED form; the p110 gate's byte pin (`test_the_colour_constants_carry_styling_sequences`, P142) is the transport-safe truth | read the p110 gate, or verify with a probe that prints ONLY booleans/lengths (never the constant text itself — any printed copy is mangled); the P142 planning walk burned an investigation on exactly this phantom |
| a future GET-shaped view attempts a DB write and the suite fails with `psycopg.errors.ReadOnlySqlTransaction: cannot execute ... in a read-only transaction` (25006) | the P144 doctrine is working as designed — every safe-method request (GET/HEAD/OPTIONS) runs inside a SET TRANSACTION READ ONLY transaction at the middleware's C-03 seam | triage the VIEW: either the write is a bug (move it to a write-method handler) or the endpoint legitimately writes on GET (convert it to POST/PUT — the DRF write methods keep read-write); NEVER blanket-exempt the middleware branch — the doctrine's four call sites are pinned by the static gate in `tests/security/test_read_only_transaction_doctrine_p144.py` |
| a long e2e/pytest run launched as a bare `nohup ... &` inside a Bash tool call dies silently at the call boundary (empty log, no process) | the sandbox reaps the process group at the tool-call boundary — `nohup ... & disown` does NOT survive it for long runs | daemonize the run through the repo's `scripts/daemonize.py <name> <log> <cwd> <cmd...>` and poll the log (re-confirmed live at session 298: the background e2e round died with an empty log until re-daemonized) |
| `e2e/forced-reset.spec.ts` SKIPS in the live e2e run (1 skipped, never a failure) | the runner's forced-reset legs did not arm: the backend was not running the daemonized-runserver shape the restart leg addresses (or the health probe failed at the runner's start) | the fail-soft doctrine — the skip is the designed behavior; to arm the legs the backend must be started via `scripts/daemonize.py backend /tmp/backend.log <cwd> .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload` (the §7 convention) so the runner's restart can find + re-daemonize it corpus-equipped |

| an e2e spec passes standalone but fails in the full run — `strict mode violation: … resolved to 2 elements` on a table/list assertion, or a test withdrawing/asserting the WRONG row | the spec's locators/grabs are UNSCOPED: a bare `getByText(/…/)` over a table that renders one row per entity collides with any leftover row (a failed earlier run's un-cleaned fixture), and a `find((i) => i.id)` first-row grab is order-dependent (the P89 session's live find; reproduced deterministically with a seeded decoy at P90) | scope EVERY row assertion to the row carrying the test's OWN identity (`table.getByRole("row", { name: new RegExp(escapedEmail, "i") })`) and key API-side finds by the row's own field (`find((i) => i.email === email)`) — never `.first()` suppression, never the first-element grab (the P74/P47 run-stability doctrine, made structural at P90) |
| a schema file edit passes the plain `psql -f` load but the Docker stack's first boot dies mid-initdb (or the container crash-loops, then a later `up` serves a 30-object database) | a FORWARD REFERENCE in database_schema.sql — a statement referencing a table created LATER in the file (the P104 end-of-file entity convention: late tables CREATE after §12/§15). The plain load is tolerant (2 errors in the log, everything else lands); the official postgres Docker entrypoint runs every initdb .sql through `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail` — the load ABORTS, 02/03-test-db never run, the restart loop then SKIPS initdb on the PG_VERSION-carrying volume (observed live at P110: the P107 block ALTERed core.pdpa_breach_log before its CREATE — exit 3 at line 4516, 30 of 35 objects) | the P110 standing gate `tests/security/test_docker_backend_stack_p110.py` runs the LIVE ON_ERROR_STOP load on every suite run — a RED there names the forward reference. The fix pattern: guard the statement in a `DO` block on `to_regclass('schema.table') IS NOT NULL` (fresh loads skip with a NOTICE; existing hosts still get the ALTER) |
| a fresh container first-boot of a NEWER schema file ABORTS in 02-test-db.sh's verify_or_die (the log: "landed 39/129 — expected 37/123" — a correctly-loaded database refused), or the orchestrator's health subcommand reads the stack false-unhealthy after boot | the container census cluster (the initdb EXPECTED pair + check_docker_health.py's constants + their static pins) drifted from the live census the p110 gate proves — the two clusters shared no gate, so a schema rung that moved the census (P139's 37→39/123→129) left the container pair stale for four green sprints (the session-292 live find) | the P141 repair moved the cluster to 39/129 and added the cross-cluster coherence gate `tests/security/test_docker_backend_stack_p141.py` — a schema rung that moves the census now FAILS that gate unless the container cluster moves in step; if it fires, bump EXPECTED_DOMAIN_OBJECTS/EXPECTED_POLICIES in BOTH 02-test-db.sh and check_docker_health.py (plus the self-test fakes' defaults) together with the rung |
| `db`/`manage`/`shell` on backend_api_service_docker.sh refuse a piped/agent session — "the input device is not a TTY" | the pre-P110 entries passed `docker exec -it` unconditionally (P110/E1) | the orchestrator v2.6.0 routes exec through `$DOCKER_TTY` (a TTY test at script top); for one-off probes use `query 'SQL'` (never needs a TTY) |
| the mobile-nav probe (or any demo login) fails IMMEDIATELY after a clean e2e:full run — `page.waitForURL(/dashboard/)` 30s timeout, the login POST returns 401 `account_locked` | the suite's own negative-login specs push `demo@ledgersg.sg` up the P101 five-attempt counter — the runner resets the lockout state only at the START of a run, so the account can end a CLEAN 79/79 run already locked (observed session 240: the probe right after the green run read "Try again in 9 minutes") | the operator unlock on the dev DB (socket, superuser — the P104 console's own recourse, dev-sandbox form): `pg/root/usr/lib/postgresql/17/bin/psql -h pg/data -U ledgersg -d ledgersg_dev -c "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg';"` — or simply wait out the 15-minute lock window before any demo-login-dependent probe |
| a new DB trigger's no-op guard `IF current_setting('x.y', true) <> 'val'` falls through — the trigger fires on EVERY ordinary write (observed P131: the override-evidence emitter wrote a bogus PERIOD_LOCK_OVERRIDE row on every journal posting; the full-suite run's committed concurrency-test rows exposed it — the isolated suites never hit it because a prior test had set the GUC to the literal 'off', which compares TRUE) | `current_setting(..., true)` returns NULL when the GUC was never set in the session, and `NULL <> 'val'` is NULL (not TRUE) — the guard branch never executes | the NULL-safe form: `IF current_setting('x.y', true) IS DISTINCT FROM 'val' THEN RETURN NULL; END IF;` — and write the inertness test to RESET the GUC (the UNSET state), never to rely on the previous test's leftover 'off' |
| a debugging script that calls `DiscoverRunner().setup_databases()` on the shared test DB dies mid-migrate (`relation "auth_group" already exists`) and every later TestCase teardown fails with `auth_permission_content_type_id_fkey … Key (content_type_id)=(N) is not present` (observed P131) | the half-migrated runner left the framework tables inconsistent (content-type ids re-sequenced, permissions empty) — the search_path resolves Django's ORM writes to `core.django_content_type` while `public.auth_permission`'s FK pins `public.django_content_type` | the test DB is DISPOSABLE — drop and recreate it, then full-load the schema: `psql -d postgres -c 'DROP DATABASE test_ledgersg_dev' -c 'CREATE DATABASE test_ledgersg_dev OWNER ledgersg'` then `psql -d test_ledgersg_dev -f database_schema.sql` (the documented §4 path; never debug via manage.py-migrate-shaped runners — pytest is the only supported runner, P79) |

## 9b. The P84 additions (the corpus gate + the date-line doctrine)

Two invariants this runbook now assumes:

1. **The corpus-truth gate** (`tests/security/test_no_status_corpus_drift_p84.py`)
   pins six status surfaces + the README badge to
   `scripts/status_manifest.json`. After ANY sprint that moves a suite
   count: bump the manifest (backend / web_unit / e2e — recompute
   badge_total) AND update the six surfaces in the SAME commit, or the
   suite goes RED with the named stale surfaces. The generator:
   `python3 scripts/status_block.py` prints the canonical line to
   paste. The §8 readiness numbers below therefore move WITH the
   manifest — this file intentionally does not hard-code them beyond
   the §7 note.
2. **The date-line doctrine** (the P84 lesson, general): any test
   that compares a calendar date against a task's UTC filter must
   derive its dates from `timezone.now().date()` — the task's own
   clock — never `date.today()` (server-local). Between 16:00 UTC and
   midnight UTC (00:00–08:00 Singapore) the two disagree, and a test
   written inside the agreement window will fail on a later run
   without any code change. The sandbox clock is Singapore-aligned —
   the window is EIGHT hours wide every single day; a suite green at
   09:00 may be red at 01:00.
3. **The membership-cache seam** (the P85 addition): the middleware's
   membership cache now lives in `common/membership_cache.py` with the
   invalidation trio. Two environment truths probed live this session:
   Django's RedisCache stores keys with its own `:1:` version+db prefix
   (a raw SCAN must match the prefixed shape — the seam's `_scan_keys`
   handles it by normalizing), and the raw client sits at
   `cache._cache.get_client(key, write=True)` (a plain `redis.Redis`).
   If the tests sweep keys, they need the standard Redis backend (the
   runbook's §4 Redis build provides it).
4. **The canonical capture convention** (the P86 addition): the
   per-session screenshot scripts (one pair per sprint since ~P17) were
   consolidated into ONE arg-driven pair —
   `node scripts/capture-screenshots-session.js <session>` +
   `python3 scripts/verify-screenshots-session.py <session>`. The 8
   surface names are stable; the numbering derives from the session
   argument. A fresh session runs the pair with its own number; the
   substrate compactor (`scripts/compact_demo_substrate.py`) runs FIRST
   (the captures assert the canonical state). The last two sprint pairs
   (188/190) were kept as historical templates.

## 10. Why this file exists

The sandbox recycles between sessions (three full rebuilds in the last
four sessions); a rebuild that follows this file is ~20 minutes and
ZERO test detours, versus the 90-minute multi-detour path the first
rebuild took. The §0 conventions are each a real, timed failure from a
previous session — the file exists so the next agent run does not pay
for them again. This file was written in the same session that
validated it end-to-end (every command above executed verbatim, in
order, on a fully-wiped sandbox; the readiness gate printed exactly the
documented numbers).

The session-300 matrix on the FULL-WIPE rebuild (the repo re-cloned; PG
17 + roles + BOTH databases fresh at v1.2.35 — the census 39/129 on
both; Redis 7.2.5 + the venv + node_modules + chromium-1208 rebuilt as
four parallel daemon legs; the substrate bootstrapped): backend
**2685 ×2** (+30 the P145 suites — the RC-excluded ratio [4, the
P120 expectations rewritten to the IRAS-correct figures], the
filing-gate triplet [6], the WebAuthn counter-0 rule [3], the lockout
verifier [9], the recovery-code hardening [6], the conditional
reset-token consume [2]) · vitest **1009/1009** (+4 the
filing-confirmation dialog suite) · e2e:full **85/85** · tsc/eslint 0 ·
ruff 0 · mypy 683≤823 · mobile-nav 17/17 (the verdict #107) · the
translate probe PASS · the env sweep zero drift.

## 8a-sexies. The P217 rebuild notes (session 439's own walk)

The full §1–§7 rebuild on the fresh clone of `cd0b02e0` — the four
2026-12-15 audit reports' actionable code-level residuals closed
TDD-first (`tests/invoicing/test_summary_journal_org_truth_p217.py`,
16 rows) + the five code-seam edits (the summary's AR/AP split, the
journal guard's opening-capital path, the constraint-name mapping, the
CN original's post-approval family, the gst_dereg_date settings
surface). The fallout the new contract created in the EXISTING suites
(the class to expect whenever a guard tightens): the CN-posting
fixtures (p11/p14/p38) now APPROVE their originals before the CN
creation — a March-2024 open period joins the p14 `doc_fixture` (the
conftest period is January-only; the approval path needs the
document's own month); the p38 transmission test wraps the WHOLE
posting under the delay patch (the original's approval now also queues
under auto_transmit); the p89 summary query budget moved 5 → 7 (the
AR/AP split's own four walks); the p187 quantize pin 77 → 79 (the two
`_netted_outstanding` money() sites). The corpus math this wave:
backend 3791 → 3829 (+16), badge 5191 → 5207, twelve surfaces re-aimed
by `scripts/bump_status_corpus_p217.py`. Readiness-gate numbers at
this tree: pytest **3868/3868**.

## 8a-septies. The P218 rebuild notes (session 441's own walk)

The second-order wave on the verified P217 tree (no rebuild needed —
the environment survived the recycle; the smoke matrix re-proved it):
the step-up scope-stamping completion + the operator-unlock audit
atomicity (`tests/security/test_step_up_stamping_unlock_audit_p218.py`,
9 rows). **The lesson for any future guard-tightening wave:** when a
step-up scope family widens, the EXISTING tests' ceremony helpers must
thread the seam's own scope (`step_up(..., scope="mfa_deactivate")`,
`finish_assertion(..., scope="passkey_removal")`, the web POST
payload's `scope` field) — the unstamped window now covers NOTHING, so
every ceremony must name its consumer. The p202 shared-model rows are
the class to re-aim at the refusal direction (the shared model is
retired; pin it with `pytest.raises(MfaStepUpRequired)`). Corpus math
this wave: backend 3807 → 3829 (+9), badge 5207 → 5216. Readiness-gate
numbers at this tree: pytest **3868/3868**.

## 8a-octies. The P219 rebuild notes (session 443's own walk)

The third-order wave on the verified P218 tree (no rebuild needed —
the environment survived the recycle; the smoke matrix re-proved it):
the retained-asset integrity-truth fix
(`tests/gst/test_retained_asset_integrity_truth_p219.py`, 5 rows).
**The lesson for any constraint-narrowing wave:** the ORM-migration's
live constraint name can DIFFER from the canonical DDL's name (the
live probe's own discovery: `retained_asset_return_id_description_key`
vs `uq_retained_asset_description` — both the SAME declared
UNIQUE(return_id, description)); the filter must accept the NAME PAIR
(the org seam's own precedent shape), and the live probe (a real
duplicate insert inside pytest) is the only honest way to discover the
migration-side name. Corpus math this wave: backend 3816 → 3829 (+5),
badge 5216 → 5222. Readiness-gate numbers at this tree: pytest
**3829/3829**.

## 8a-novemes. The P220 rebuild notes (session 445's own walk)

The fourth-order wave on the verified P219 tree (no rebuild needed —
the environment survived the recycle; the smoke matrix re-proved
it): the MFA resolver binding + EXECUTE-hygiene rung (v1.2.66,
`tests/security/test_mfa_resolver_execute_binding_p220.py`, 8 rows).
**The live-DB apply step for a FUNCTION-only rung:** the dev/test DBs
already carry the object, so `CREATE OR REPLACE FUNCTION` (the rung's
own block, `sed`'d from the schema file) applies in place; the
REVOKE/GRANT pair lands idempotently after it — no full schema reload
(the §4 full-load path stays the fresh-DB remedy). **The lesson for
any version-pin fallout:** a schema rung moves the version stamp in
the header + the version-history block, and the in-step pins to
re-aim are the p207 header pin, the p214 backend-README row, the p213
poster top-comment pin, and TESTING.md's tail count (the corpus bump
script carries the list). Corpus math this wave: backend 3822 → 3829
(+8), badge 5222 → 5229. Readiness-gate numbers at this tree: pytest
**3829/3829**.

## 8a-novesimus. The P221 rebuild notes (session 447's own walk)

The fifth-order wave on the verified P220 tree (no rebuild needed —
the environment survived the recycle; the smoke matrix re-proved
it): the IGDS evidence-model rung (v1.2.67,
`tests/core/test_igds_evidence_p221.py`, 13 rows). **The live-DB
apply for an ADD-COLUMN rung:** the three `ALTER TABLE ADD COLUMN`
statements + the CHECK land idempotently on both DBs — but the
emission riders need the live `audit.append_event` function itself
replaced (pull `pg_get_functiondef`, patch the whitelist member +
the org-anchor special-case, re-apply) and the
`chk_event_log_action` constraint dropped/re-added with the widened
vocabulary — the schema-file rung block documents the full sequence
(the DEPLOYMENT §13 ladder row carries the operator copy). **The
lessons:** (1) an `igds=True` fixture must now carry its evidence at
CREATE (the CHECK fires on INSERT — the NOT VALID posture exempts
only pre-existing rows); (2) the single-source doctrine means a new
action word lands at ALL vocabulary sites in the same commit (the
p103 gate catches every partial widening); (3) the honest corpus
arithmetic held this time — `3829 + 13 = 3842`, the
collected-count ground truth confirmed by the final battery.
Readiness-gate numbers at this tree: pytest **3868/3868**.

## 8a-vicesimus-tertius. The P222 rebuild notes (session 449's own walk)

The recycle took EVERYTHING (the data dir lost `pg_notify/` — the
known artifact; `rm -rf` + re-initdb is the recovery). The rebuild
sequence: `docs/setup_pg_z.sh` (initdb + the postgres role) → the
ledgersg role + both databases + the full schema load → **the
ledgersg_app LOGIN password re-bootstrap** (`ALTER ROLE ledgersg_app
WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION'` — the schema's
`--set=app_password` seam is psql-meta, skipped at plain `-f` load;
the app-role DSN gates fail with password-auth errors until this
runs) → `docs/setup_leg_redis.sh` (PING) → `docs/setup_leg_venv.sh` →
the `.env` restored from `.env.example` (the recycle takes `.env`
too — the backend refuses to boot without SECRET_KEY) → the backend
+ web. **The P222 gate's own lesson:** after ANY wave touching the
audit vocabulary, run
`tests/security/test_audit_vocab_live_census_p222.py` — the
adjacent-literal scanner catches the missing-comma class at source
(the six latent sites the final-block fix alone left) and the live
census catches it at execution. Readiness-gate numbers at this
tree: pytest **3868/3868**.

## P268 session lessons (2026-12-20, session 542 — the coverage staleness read)

(1) **A read that audits a write must carry the write's OWN filter,
not a sibling's.** The coverage build moved to the tax-point basis
at P265 while its staleness-read twin kept `issue_date` — a
freshly-built, perfectly-reconciled ledger read FALSE-STALE (and the
moved-in arm read FALSE-CLEAN) for three cycles because both sides
were "correct in isolation". The audit question that catches the
class: for every read/write pair on the same set, do the two
filters match VERBATIM? The P268 gate pins the pair.

(2) **The one-sided completeness read is half a contract.** The
coverage GET reported `missing_source_rows` (documents without
rows) for nine cycles while the OVER-COMPLETE side (rows whose
sources left the set — deleted, voided, basis-moved) was invisible
BY CONSTRUCTION: the build update_or_creates and never deletes.
The honest read reports BOTH directions of the gap (`extra_source_rows`),
with the discriminator the model already carried (`is_manual`).
When a "detect the missing" surface exists, ask where "detect the
extra" lives — the audits' own ask ("reconcile both ways").

(3) **A `__dirname`-resolved output path must be DEPTH-CHECKED.**
The P268 capture script fixed the CWD lesson at the source
(`path.resolve(__dirname, "../../docs/screenshots")`) but
miscounted the depth — `apps/web/scripts` sits THREE levels below
the repo root, so the captures landed in `apps/docs/screenshots/`
(a NEW stray tree). The verified form:
`path.resolve(__dirname, "../../../docs/screenshots")` — always
print the resolved OUT before the first capture.

## P273 session lessons (2026-12-20, session 552 — the coverage declaration's UI-arm vocabulary honesty)

1. **Audit what a form CANNOT send, not only what it sends wrong.** The P272 audit caught the fabricated payload fields (what the form sent dishonestly); the P273 audit found the harder gap — the vocabulary the form could NEVER send: `supply_type`/`direction`/`document_type` were hardcoded literals, so the honest exclusion (OUT_OF_SCOPE + reason), the EXEMPT/ZERO_RATED purchases, the credit/debit notes, and the OUTWARD non-Peppol evidence were undeclarable from the only UI write path — while the backend had supported the full vocabulary since P249/P256/P264 and the dialog's own gap callout instructed "Declare their evidence or the honest exclusion below". A form's hardcoded payload literals are silent capability deletions: grep the payload construction for string literals and compare each against the API contract's own documented vocabulary.
2. **A UI instruction must be actionable by the UI that carries it.** The red gap callout promised "the honest exclusion below" — the form below had no exclusion affordance. When copy promises a capability, the test suite must pin the full round trip (the instruction's claim → the affordance's existence → the payload the affordance produces). The vitest module's own POSITION fixture carried an EXCLUDED row — the READ side rendering a status the WRITE path could never create; the fixture itself was the tell.
3. **The pre-disclosure beats the typed refusal.** A typed refusal at submit is honest, but the operator's typed work is already wasted. The position read now carries the return's own `status` (the additive `return.status` member), so the declaration form gates on the immutable family (FILED/AMENDED/EXPIRED) BEFORE the operator types. When a write surface can be refused by a state a read already knows, surface that state in the read: the refusal stays the server's guard (defense in depth), the disclosure saves the operator's work. The same doctrine applies to the date input's `min`/`max` bounds — the period the dialog already holds, enforced at the client, with the P256 typed refusal as the backstop.

## P272 session lessons (2026-12-20, session 550 — the coverage declaration write seam's evidence honesty)

1. **`str(payload.get(...))` turns a JSON null into the literal string "None" — and "None" is truthy.** The declaration write seam's `_bounded` family coerced an explicit `null` VALUE into a stored string that satisfied every non-empty check: `evidence_ref: null` fabricated SUBMITTED, `exclusion_reason: null` fabricated EXCLUDED (and bypassed the OUT_OF_SCOPE reason requirement), `document_ref: null` keyed a row on "None". The typed-validation family (P256/P264) closed the malformed values but never the null VALUE — an absent key and an explicit null took different paths. When a parser runs `str()` over `payload.get()`, audit the null arm: in this codebase the OTHER sites all landed in typed refusals (the direction/type/date/channel/supply_type vocabulary checks), so the damage was exactly the one function — but only a live scratch (declare with a null, read the stored value) proved it.
2. **Audit the WRITE seam after the READ family completes — the reads' honesty can be masked by a dishonest writer.** The P268–P271 read family made every coverage read honest, but the web declaration form still manufactured the synthetic `DECLARED-{ref}` evidence string — the row read SUBMITTED, the green all-clear fired over no statutory evidence, and the DECLARED status the read family built its vocabulary for was UNREACHABLE from the only UI write path. The fix's own test rows (the payload carries no fabricated evidence; the optional reference only when typed) pin the write seam the way the read modules pin the reads. When a read family closes, walk every writer that feeds it.
3. **A hardcoded "today" is a hidden contract with the server's period check.** The declaration form sent `document_date: new Date()` with no date input — the P256 period-membership typed refusal (`coverage_document_outside_period`) then made the form unusable for every past-period return, the dialog's own primary use case (declare purchases for the period being viewed). The client's own UI gate (the required date input, the disabled button) is the honest fix; the server's refusal stays as the backstop.

## P271 session lessons (2026-12-20, session 548 — the coverage totals' status-vocabulary honesty)

1. **When a vocabulary gains a member, audit every aggregation over that vocabulary.** The P263 split gave the coverage status vocabulary its fifth member (DECLARED — a `submitted_at` without `evidence_ref`), but the P249-born `totals` dict was never widened: a DECLARED row fell into NO bucket, read an ALL-ZERO totals dict over a covered document, and the web dialog's green all-clear ("Every covered document carries its submission evidence or an honest exclusion") was FALSE over it. The gap lived three waves through P268/P269/P270 because each audited the READS while the totals — an older surface born before the split — sat beside them. Grep for every consumer of a vocabulary the moment it gains a member; the aggregation is a consumer too.
2. **A standalone scratch reproduction must not import the suite's DB machinery.** This session's first scratch used `DiscoverRunner().setup_databases()` — which RAN Django's migrations against the SQL-first test DB, died partway (the legacy 4-column `django_content_type` with the pre-2.2 `name` column is exactly the contenttypes-0001-before-0002 shape), and left a half-migrated test DB that the later schema reload could not repair (`CREATE TABLE IF NOT EXISTS` no-ops over the wrong table; the race gate then failed on the null-name insert). The drop-and-reload repair confirmed it: the documented schema-only path is the ONLY sound test-DB build. Scratch reproductions in this repo go through pytest (the suite's own `--no-migrations` machinery) — never a bare runner.
3. **The never-ATTEMPTED doctrine and the unevidenced population are two different questions.** The fix's design call: a DECLARED row gets its own bucket but never joins `never_submitted` (the P249 r5 doctrine — "required documents never attempted" is about attempts, and a declaration IS an attempt assertion), while the UI's all-clear claim is about EVIDENCE (a DECLARED row carries none) — so the green callout must fire only when BOTH populations are zero, and the red callout names both splits. When two surfaces measure different questions over the same rows, keep their bases distinct and make each surface answer its own question honestly.

## P270 session lessons (2026-12-20, session 546 — the coverage reads' content honesty)

1. **Write the drift arm against the DOMAIN's real transition rules, not the ORM's theoretical mutability.** The stale-read module's first draft carried a "number edit" arm that the RED phase itself refuted: the DB's own `trg_document_number_immutable` trigger freezes the legal number after approval (IRAS sequentiality — "the status machine, payment columns and void fields stay free — only the number is frozen"), and the VOID transition requires `void_reason` (`chk_document_void`). The reachable content drift is narrower than the model's columns suggest: the amounts, the issue date, the return's filing basis, and the type. When a test arm fights a trigger, the test is wrong — read the schema's triggers and checks BEFORE designing the edit arms, and pin the unreachable arms as doctrine in the module's docstring (the read's comparison still holds them as defense in depth).
2. **A computed field's drift arm must edit the COMPUTATION's inputs, and only those.** The coverage deadline's P263 doctrine is `min(filed_at, filing_due_date)` — the RETURN's statutory pair, never the document's payment term. A first instinct to edit `doc.due_date` (the build call's own parameter!) produces a test that can never go stale: the parameter is provenance-only, not an arm of the rule. Read the function you are recomputing BEFORE choosing the edit arm — the honest arm for a deadline drift is the return's `filing_due_date`.
3. **A read family closes its arms one grain at a time; the module's docstring should name the next open grain.** The coverage reads went period basis (P268) → identity (P269) → content (P270) — each wave's plan and module docstring named the remaining silence explicitly ("only at the IDENTITY grain, never the content grain"), which is exactly what the next wave's audit reads to find the gap. A registered-models baseline table that states the open grain in the register's own words is the next wave's finding, pre-validated.

## P269 session lessons (2026-12-20, session 544 — the coverage missing read's identity)

1. **A read that audits a write must carry the write's OWN identity, not just its filter.** The P268 wave aligned the coverage missing-read's period basis with the build's — but the membership still tested the BARE document ref against a flat set of every row's ref. The ledger row's identity is the (direction, ledger_type, ref) triple (its own unique constraint), and the DB enforces source-document uniqueness only per (org, document_type, document_number) — so two documents of different types legitimately share a number, and one identity's row silently satisfied another's membership (the cross-type and cross-direction false-clean arms). When a read's membership check is weaker than the write's identity, collisions read clean.
2. **Pin the whole table, not just its rows.** The AGENTS.md "Total Passing" row drifted eleven waves (P255-era 5,863 under a P269-era manifest) while the per-suite rows directly above it were gate-pinned and re-aimed every wave — the p159 gate pinned the siblings but not the total. A truth gate that pins a family's rows should pin the family's derived totals too (the new p159 row closes the class).
3. **A corpus gate failure the moment a plan file lands is the gate working, not the tree broken.** The p213/p228 "latest plan" gates fail the instant `docs/REMEDIATION_PLAN_*_P269.md` exists while the poster still names P268 — run the corpus gates right after saving the plan to see exactly which surfaces the wave must re-aim (this session: the three failures named the poster prov, the sprint tile, and the foot-prov before any edit was made).

## P267 session lessons (2026-12-20, session 540 — the filing-seam window)

(1) **NEVER run the warnings-ratchet gate concurrently with another
backend suite.** `make warnings-ratchet` shells out to a plain
`pytest tests/core tests/gst` WITHOUT `--reuse-db` — pytest-django
DROPS AND RECREATES `test_ledgersg_dev` at that inner session's
start. A background full-suite run holding the same database gets
its objects ripped out mid-run (observed live this session: one E
in `test_dashboard_revenue_p243` at 56% — a contaminated baseline
that would have poisoned the wave's own count). The ratchet gate
and any other suite run SEQUENTIALLY, always.
(2) **A background suite needs `setsid`, not bare `nohup`.** A plain
`nohup cmd &` launched from a tool-call shell is reaped when that
call's session ends (observed live: the vitest baseline died
silently mid-stream, its log ending at an ordinary passing row with
no summary). The durable form: `setsid nohup cmd > log 2>&1 <
/dev/null &` — the double-fork survives the parent shell's exit and
the suite finishes with its summary intact.
(3) **A prose claim about a version must be verified against the
file it names, in the same commit.** The P266 corpus re-pin claimed
"CLAUDE 2.174.0" while the same commit bumped the file to 2.173.0
(`git show ba6ae298 -- CLAUDE.md` proves the bump) — three surfaces
carried the false claim and no gate caught the class. The P267
closure: the p233 family's g6 row (the CHANGELOG head's CLAUDE
claim, when present, must equal the file's Version cell) — the
claimed-vs-file drift dies with the corpus family it belongs to.

## P266 session lessons (2026-12-20, session 538 — the test-hygiene closure)

(1) **A mechanical sweep MUST be line-scoped against assertion
literals.** The fixture-clock sweep (253 bare `date.today()`/
`datetime.now()` sites) rewrote the BANNED-PATTERN STRING inside a
negative assertion (`assert "date.today()" not in source` → `assert
"timezone.localdate()" not in source` — instantly self-contradictory
against the twin positive assert below it). The doctrine: an
assertion's string literal is PROSE about a pattern, never a call —
a sweep replaces CALL SITES ONLY (the line's syntactic role, not the
substring), and every swept file's negative assertions re-run green
before the tree is trusted.
(2) **Import insertion is AST-aware or nothing.** Inserting an
import "after the last line starting with from/import" lands INSIDE
a parenthesized multi-line import block (the opener matches the
line heuristic) — three files corrupted. The AST gives the honest
end_lineno of the last module-level import; use
`tree.body[-k].end_lineno`, never line-prefix heuristics.
(3) **Alias detection must scope to module level.** A file whose
only `from django.utils import timezone as dj_tz` sat INSIDE a
function made a regex-based alias detector emit module-level
`dj_tz.now()` calls that NameError at runtime (24 files) — the alias
must be either importable at module level or the plain `timezone`
form inserted.
(4) **The p198 act()-warning root cause was userEvent, not
findBy/waitFor.** RTL 16's DEFAULT asyncWrapper clears
`IS_REACT_ACT_ENVIRONMENT` while it runs a callback; userEvent's
pointer-event chain runs inside it — the Radix tab click's state
updates landed with the flag cleared and printed the "not configured"
family per event phase. THIS file used no findBy/waitFor (the P266
deterministic wait replaced them) so the pass-through
`configure({ asyncWrapper: (cb) => cb() })` is the honest fix: every
update stays inside the caller's act() scope. The deterministic
wait itself is a triple conjunction — the target fetch landed (its
URL is a witness) AND `queryClient.isFetching() === 0` AND the DOM
shows the settled summary (the notifyManager race: a resolved fetch
whose React notification has not rendered yet).
(5) **The Makefile is a TAB file.** A careless editor round-trip
converted the recipe prefixes to spaces and broke every target;
`git checkout` + a byte-safe python re-apply is the recovery (verify
with `cat -A` — recipes show `^I`).
(6) **The census convention is the P213 filter**: the domain-schema
table count EXCLUDES `django_%`/`auth_%`/`token_blacklist_%` (the
testing DB carries Django's own tables in the `core` schema) — any
new census probe (E112 included) must carry the same filter or the
counts disagree with the corpus family by 2-3.

## P262 rebuild lessons (2026-12-19, session 530)

(1) **The stale-web-server attach class is now a named, recurring
harness failure mode** (hit twice in two sessions): after a sandbox
recycle, a leftover `next dev` PID can still hold port 3000 — the
session-start `npm run dev` prints "Another next dev server is
already running" and exits, but the OLD PID is the one serving
(and it may die mid-session). Before launching e2e (or trusting
any web smoke check), verify the server is YOUR pid: `pgrep -f
"next dev"` against the PID your start printed; if the "Another
next dev server" message appeared, `pkill -f "next dev"` + remove
`apps/web/.next/dev/lock` + restart, then confirm `✓ Ready` in the
fresh log. An e2e run with ZERO checks executed and exit 1 is this
class, not a product regression — read the log head for the
"Port 3000 is in use" line before diagnosing product code.
(2) A full-suite flake that "passes in isolation and in the re-run"
still deserves the root-cause read before it is written off: the
P262 wave exists because the session-528 reminder-outbox flake was
diagnosed at source (the unordered org lister + the mid-loop
re-raise) instead of re-run until green — the mechanism was a real
order-dependence bug, not timing luck.
(3) When a test harness wraps the call in `pytest.raises(...)` for
a failure path, the harness itself can end up pinning the BUG's
shape rather than the contract: the honest RED is rewriting the
assertion to the contract (no raise, the failure counted, the
sweep completed) and watching it fail at the old code.

## P261 rebuild lessons (2026-12-19, session 528)

(1) A "documented claim" in a remediation plan (the immune-family
class map) is only closed when it becomes a machine-checked oracle —
one session after the claim, the same survey methodology that
mis-called three real insertions as prose (P260's lesson) had to be
re-aimed at the *immunity* claims before the register could close.
(2) The honest immune-class oracle is three rows, not one: the live
admission of every signature-slice (the actual extractions, against
the current schema), the inline no-extraction invariant (a
source-scan that names the sanctioned exception — the p253
checksum-bytes), and the sabotage row (a synthetic slice carrying a
column-0 foreign header must REFUSE — proving the guard's teeth hold
on the immune class too, so a future fence-breaking edit is caught
rather than trusted).
(3) mypy cannot resolve a bare `from _extraction_guard import ...`
for a module outside the backend package — load it by path with
importlib (the P260 module's precedent) and the finding disappears;
the bare import also breaks under pytest's rootdir.

## P260 rebuild lessons (2026-12-19, session 526)

(1) The extraction guard's header regex must be LINE-ANCHORED (column 0):
prose mentions of other rungs ride on INDENTED continuation lines inside
function-body comments (the P221/P223 whitelisting prose) and are legal
schema-comment style; the un-anchored shape false-refused every span whose
bodies carry such mentions.
(2) A short-lookahead "next non-comment line" classifier mis-calls real
rung blocks as prose when their comment banners run long (the P242 block's
8-line banner before its first DDL) — verify insertions with a WIDE
lookahead (4KB), and trust the column-0 anchor over the DDL classifier.
(3) When a later rung's block is inserted INTO the middle of an earlier
rung's span, the remediation is RELOCATION to a standalone position (after
the host's closing notice), with any objects that belong to the HOST's
register (the at-most-one CHECK inside the moved unit) returned to the
host's own span before its seed — the extraction's end fence is the host's
closing notice/END, so everything the host's apply must ship must sit
before it.
(4) A function-body companion block's fence is the function's own $$; —
never "the next top-level CREATE" (16KB of foreign DDL rode along on
p249's append_event companion).
(5) The era-pinned census assertions die one script at a time: after
re-running a historic rung, re-aim its census pin to the live pair (the
p241 45/150 → 48/157 re-aim joins p243's from P259).

## P259 rebuild lessons (2026-12-19, session 524)

(1) The insertion class is REAL and the guard catches live drift:
when writing rung-comment prose in database_schema.sql, NEVER open a
comment line with `-- PNNN` or `-- §PNNN` (the rung-header shape) —
the P259 extraction guard treats any line-initial foreign header as
a block opening and refuses the apply. My own Wave B doc edit
tripped it mid-flight (the guard worked exactly as designed; the
comment was reworded to 'Doc-truth (the wave-259 pass): ...').
(2) The apply scripts' psql conventions differ: apply_p243 resolves
PG_BIN as the BINARY path; _stamp_schema_rung joins PG_BIN/psql as
the DIRECTORY — run each script with its own convention (the stamp
takes the bin DIR, the p243 family takes the full binary path).
(3) The era-pinned census assertions in the older apply scripts
refuse legitimate re-runs on the live tree — when re-running a
historic rung, re-aim its census pin to the live pair first (the
P259 wave's 45/150 → 48/157 re-aim is the pattern), and re-stamp
after ANY database_schema.sql edit (the p244 a3 ledger-hash gate
enforces it).
(4) Python heredoc appends that escape \n literally corrupt test
files — after any scripted append, parse-check the module
(ast.parse) before running pytest.

## P258 rebuild lessons (2026-12-19, session 522)

This recycle kept the backend + PG again (redis + web restarted per
the §1 survey). Three lessons: (1) the upstream pull can bring the
owner's push of YOUR OWN last session log PLUS new doc artifacts
from a separate exploration (the runbook + summaries 6/7) — read
them before planning; the runbook's §11 "canonical-source caveats"
was itself a validated finding register (all 8 rows live-verified
this session; 5 fixed, 3 recorded as the runbook's own posture).
(2) The composite-FK landing discipline: `ADD CONSTRAINT IF NOT
EXISTS` is NOT valid PostgreSQL (the psql run caught it before the
fresh-load gate did) — the house `DO $$ ... IF NOT EXISTS ... END
$$` pattern is the only idempotent shape; and after ANY
database_schema.sql edit, the rung ledger's stamped hash goes stale —
re-stamp (the same discipline the apply scripts own) or the p244
a3 ledger-hash test fails with the OLD-vs-live hash drift. (3) The
stamp gate's live verification is cheap and decisive: call
`_ordered_history_gate` directly with a table-version, a newer
version and the current one — the three arms (refuse / allow /
idempotent) prove the gate before the cert run.

## P257 rebuild lessons (2026-12-19, session 520)

This recycle kept the PG data dir and the backend, took redis + the
web dev server with it (the §1 survey catches exactly this state:
restart redis via `setup_leg_redis.sh`, `npm run dev` for the web; the
backend never needed a restart). Three lessons: (1) the upstream pull
may bring ONLY a session log (`docs/session_519.md` — the owner's own
push log of session 518): no new audits, no code — the wave is then
the PREVIOUS plan's REGISTERED rows (re-validate each at source
before writing the plan; the P257 register came from the P256 plan's
own REGISTERED lines). (2) The `_matched_counter` parity lesson: an
audit's "differ on X" finding may ALREADY be structurally false at
the tree — validate before coding (the MFA-01 tolerance row was
already shared across all three verify arms; the honest remedy was
the documented policy note, not code). (3) The mypy ratchets run
COLD at wave-complete (the P255 lesson, again): the P257 wave's own
new code introduced +3/+1 findings the family runs never see — the
honest narrowings (the `.lines.all()` union-attr, the stub `cast`,
the unused-ignore drop) close them without re-pinning.

## P256 rebuild lessons (2026-12-19, session 518)

This recycle was the FULL wipe: the PG **data directory did NOT
survive** (the first recycle observed to lose it) — the whole stack
rebuilt from the scripts, and the full-initdb path walked clean:
(1) `docs/setup_pg_z.sh` re-extracts the debs, initdb's a fresh
data dir, and stamps the app_db; the ledgersg role + BOTH databases
+ the schema load are §3's own commands (a fresh load carries
v1.2.87 directly — the rung family rides the schema file). (2) The
`ledgersg_app` login + `CHANGE_ME_IN_PRODUCTION` password must be
re-armed after the fresh load (the schema provisions the role
NOLOGIN with the placeholder; the RLS-family tests and the p256
app-role rows need it). (3) The full-wipe path's own rung stamp: a
fresh initdb lands only the `fresh-boot` sentinel rows — stamp via
`scripts/_stamp_schema_rung.py --applied-by <label>` so the a3
live-hash gate holds. (4) The vitest reporter lesson: this vitest
version has NO `basic` reporter — `npx vitest run` with no
`--reporter` flag is the working invocation. (5) Redis did NOT
survive the recycle either this time — `setup_leg_redis.sh`
rebuilds it from source in ~2 min.

## P255 rebuild lessons (2026-12-19, session 512)

The sandbox was recycled between sessions and rebuilt via the
scripts above; three lessons beyond the standing sequence: (1) the
PG **data directory survives** the recycle (it lives under
/home/z/my-project) — the server needs only its EMPTY runtime
subdirs recreated (`pg_notify`, `pg_stat_tmp`, `pg_stat`,
`pg_serial`, `pg_snapshots`, `pg_commit_ts`, `pg_twophase`,
`pg_replslot`, `pg_tblspc`, `pg_logical/snapshots`,
`pg_logical/mappings`) plus the stale `postmaster.pid` cleared;
initdb is NOT re-run — both databases held at v1.2.87 with the
full schema intact. (2) The recycle takes `.env` — restore it from
`.env.example` with the dev values BEFORE the backend boot (the
`SECRET_KEY not found` refusal). (3) After any rebuild, run BOTH
mypy ratchets COLD (`make lint-mypy` + `make lint-mypy-tests`) —
the z-mirror's P254 lesson executed at home: a warm cache can hide
product-tree findings (the P249 typing tail shipped precisely
because the authoring cert never re-ran the product ratchet
cold).


## P223 notes (2026-12-15, session 451)

The report-5/report-6 actionable-follow-ups wave. The rebuild walked
§1–§11 exactly (the fresh-host quick path in DEPLOYMENT §2 is this
session's own distilled sequence). Two rebuild lessons: (1) the
`ledgersg` role must be SUPERUSER before the backend boots (the
runserver's migration-recorder read dies otherwise on
django_migrations privileges); (2) the P134 role budgets
(statement_timeout 30s / idle_in_transaction 60s on ledgersg_app) and
the test-parity password must be set before the security family runs.
The P223 gate (tests/core/test_p223_audit_followups.py, 15 rows)
rides the standard pytest invocation. The append_event org-branch
existence fix landed at the schema file + BOTH live DBs — the §13
ladder discipline (pg_get_functiondef dump → patch → reapply).

## P230 notes (2026-12-16, session 465's own walk)

The seam-completion wave (NO rung — v1.2.72 holds; the P229 cutoff
extended to every business view + the refresh-rotation gate + the
compose mount-truth landing; backend +19 to 4017). The session was
another FULL-SURVIVAL recycle (every binary survived; only the
processes died — the trio restarted in place). The walk's own
lessons:

1. **The concurrent-load jitter** — the first full pytest run (with
   playwright + vitest running in parallel) dropped exactly 2 rows
   (the p186 org_b partial-failure row + the p139 step-up-begin
   row); both passed isolated AND in the clean re-run (3998/3998).
   The p186 family is the documented timing flake (the P221-era
   note); the p139 row joined it under load. The doctrine: never
   run the baseline matrix concurrently; a 2-row failure with
   isolated passes is load jitter, not a regression.
2. **The gate-module discipline for a class-unification wave** — the
   RED rows mint a token, prove the endpoint authenticates it
   (any status EXCEPT 401 — a 403 is a permission verdict, which
   runs AFTER authentication), stamp the cutoff directly on the row,
   then demand the typed 401. The pre-stamp assertion must be the
   weak one (status != 401) so permission-gated endpoints (the
   audit-log's can_manage_org row) still prove their point.
3. **The PyJWT decode boundary (the d1 lesson)** — PyJWT 2.15.1's
   `_validate_iat` rejects the NON-INTEGER and the FUTURE iat at
   decode (the stock token_not_valid 401); only a huge NEGATIVE
   integer reaches our `datetime.fromtimestamp` (the 500 hazard).
   Write the coercion-guard gate against the negative shape; the
   string shape is a decode-rejection pin.
4. **The never-landed-fix audit class** — the P229 plan, session
   log, and docker/ surfaces all claimed the compose
   `../../scripts` mount fix had landed; the tree still carried
   `../scripts` and the static gates pinned the BROKEN literal green
   (the green-gate-over-broken-state class). The P230 sweep: land
   the fix, re-aim EVERY gate literal to the FIXED shape, and make
   the gate docstrings name the history so the next audit can see
   the repair. When a wave claims a file fix, `git log -S'<the new
   literal>' -- <file>` is the one-command truth probe.
5. **The b2-control discipline** — a refresh-rotation control row
   must set `email_verified_at` on the fixture user (the P197 gate
   refuses unverified lineages BEFORE the rotation; a "control" row
   that dies at an earlier gate is a false RED).

## P229 notes (2026-12-16, session 463's own walk)

The register-retirement wave (schema rung v1.2.72: the
`core.app_user.access_revoked_before` resource-layer cutoff + the
four §15 reference-grant REVOKEs; backend +18 to 3998). The session
was a FULL-SURVIVAL recycle (§1's doctrine held: every binary
survived — the PG data tree, the redis-server binary, the venv,
node_modules, the chromium pair; only the processes died). The walk's
own lessons:

1. **The e2e-full runner's corpus leg needs the backend started as
   `manage.py runserver 127.0.0.1:8000` EXACTLY** — the runner greps
   `pgrep -f "manage.py runserver 127.0.0.1:8000"` before it can arm
   the breach-corpus backend; a `0.0.0.0:8000` bind makes the
   forced-reset leg skip SOFT (a visible skip, 86 collected →
   "85 passed, 1 skipped"). The remedy: restart the dev backend on
   the literal `127.0.0.1:8000` bind for the e2e:full run.
2. **The V10 post-arm 401 contract on the dev servers** — the four
   security-lifecycle events (the MFA arm/disarm, the password
   change, the email-token reset) now kill the acting session's
   ACCESS tokens too. On the e2e side this moves the passkey and
   passwordless specs' post-ceremony assertions AFTER a re-login
   (the bounce to /login IS the proof the revocation landed); a spec
   that fails mid-flight leaves the passkey registered and cascades
   a `webauthn_locked` account through every later spec's login —
   complete the teardown before the assertions.
3. **The mid-run role-password experiment** — the 36-row RLS family
   fails with `password authentication failed for user
   "ledgersg_app"` if the role password is anything but
   `CHANGE_ME_IN_PRODUCTION` (convention 2). This session's variant:
   the DEPLOYMENT §12.3 runbook shipped the three hardening
   statements as ONE invalid ALTER — the SET clauses are a separate
   `ALTER ROLE ... SET` form; fixed in-step (three statements).
4. **No apostrophes in SQL comments (the SKILL convention 14 class
   again)** — a single apostrophe in an added schema comment flips
   the adjacent-literal string parity and breaks the p158
   catalogue-parity regex three thousand lines away. The fix is the
   comment, never the regex.
5. **The scratch-load truth pair** — `python3 scripts/apply_p229_rung.py`
   applies the rung to BOTH live DBs (the apply_p228 precedent) and
   asserts the column + the grant shape on each; the census HOLDS at
   42/141 (a column and REVOKEs move neither count).

> (Era note, P305/F6: the P231–P236 segment below predates the newest-first ladder convention — era-locked ascending, left in its landed order.)

### P231 session notes (2026-12-16 — the F7-supersession wave)

- The schema rung **v1.2.73** (the F7 amendment-request lifecycle) applied to BOTH live DBs via `python3 scripts/apply_p231_rung.py` (the apply_p229 precedent — idempotent ADD COLUMN/DROP CONSTRAINT/CREATE UNIQUE INDEX/ guarded FK; the verify pass prints `3 columns, 2 partial uniques, 0 old constraint` on each DB).
- The version-gate sweep: `python3 scripts/reaim_version_gates_p231.py` re-aimed 41 assertion literals across 36 test files (the header/changelog pins 1.2.72 → 1.2.73) — run it BEFORE the gate modules, never after (the gates then assert the new header).
- The flake-closure doctrine extended: the TOTP-arm family (`_enabled_device`) rides the same second-boundary coin flip the P230 `_enroll_passkey` fix closed — the fix is the ARM-FIRST REORDER (the client token minted after the arm), not a helper signature change. The at-risk classification: only the sites where a client token minted BEFORE the arm is ridden AFTER it through an authenticated surface (p173 ×2, p174 ×1, p179 ×1, p139 ×1 — the register journey needed the helper re-mint because the register ceremony itself rides the client).
- The fallout run's expected corpus failures: the p84/p213/p216 family fails until the corpus bump lands (the counts 4036/5436 + the poster P231 re-aim) — bump FIRST, then the final matrix.

### P232 session notes (2026-12-16 — the F8-creation-route wave)

- The schema rung **v1.2.74** (the trigger's append-only evidence clause + the 'EXPIRED' status + the FK dedup) applied to BOTH live DBs via `python3 scripts/apply_p232_rung.py` (idempotent; the verify pass prints `evidence-append clause, widened CHECK, sole named FK` on each DB). The fresh-install path re-proven on a scratch DB (FRESH LOAD OK — one named FK, the widened CHECK, the trigger carries the clause).
- The version-gate sweep: `python3 scripts/reaim_version_gates_p232.py` re-aimed 41 assertion literals across 36 test files (the header/changelog pins 1.2.73 → 1.2.74) — run it BEFORE the gate modules, never after.
- **The p158 raw-scan lesson (the schema-comment apostrophe class):** the RS-AT description gate (`test_rc_attribution_p158.py`) scans the schema's RAW TEXT for adjacent SQL literal runs — an apostrophe in a NEW comment line (e.g. "the rung's named FK") breaks the quote-pairing for EVERYTHING after it and the gate fails with "the RS-AT description run must be findable". The rule: schema COMMENT lines stay APOSTROPHE-FREE (write "the named rung FK", never "the rung's").
- **The p119 doctrine collision (the append-only fix):** a broad AMENDED→AMENDED evidence clause (row-minus comparison only) lets a raw `SET notes = 'TAMPERED'` through — the P119 immutability gate catches it. The sanctioned clause must be APPEND-ONLY at the DB level: `NEW.notes LIKE (COALESCE(OLD.notes,'') || '%')` (the notes can only GROW) + `OLD.filing_declaration <@ NEW.filing_declaration` (JSONB containment — the old declaration stays whole inside the new) + the NULL-pair-stays-NULL rule. A rewrite is refused; the service's stamp (prefix append + the amendments push) passes.
- The fallout run's expected corpus failures: the p84/p213/p214/p216 family fails until the corpus bump lands (the counts 4061/5461 + the poster P232 re-aim) — bump FIRST, then the final matrix.

### P233 session notes (2026-12-16 — the terminality-and-truth wave)

- The schema rung **v1.2.75** (the trigger's literal-prefix hardening) applied to BOTH live DBs via `python3 scripts/apply_p233_rung.py` (idempotent; the verify pass prints `the literal-prefix clause present, the LIKE form retired` on each DB — NOTE the p232 script's own verify probe had to avoid quote-bearing LIKE patterns: a `''` inside a psql `-c` string literal is ONE quote, so a pattern meant to match two literal quotes needs `''''` — prefer quote-free probe substrings). The fresh-install path re-proven on a scratch DB (FRESH LOAD OK — the literal clause present, the LIKE residue zero, the census 141).
- **The p228 identical-bodies invariant constrains the rung shape:** the schema allows EXACTLY TWO definitions of `gst.prevent_filed_return_mutation` (§11e + the LATEST rung) and exactly TWO trigger-creation sites — a new rung that adds a THIRD body fails the p228 count. The P233 shape: the new rung owns the re-application (the CREATE OR REPLACE + the DROP/CREATE trigger pair), and the PRIOR rung's duplicate body is RETIRED in-step (its (a) block becomes a pointer comment: "the re-application site moved FORWARD to the latest rung").
- **The p158 raw-scan lesson applies to comment QUOTES too:** comment lines carrying `''` or `'%'` are fine (paired), but a possessive apostrophe (a SINGLE unpaired one) before the RS-AT description run (schema lines ~4320/7742) breaks the adjacent-literal quote-pairing and the gate fails with "the RS-AT description run must be findable". Schema comments stay possessive-free ("the zero-notes shape of the service stamp", never "the service stamp's").
- The version-gate sweep: `python3 scripts/reaim_version_gates_p233.py` re-aimed 42 assertion literals across 37 test files (the header/changelog pins 1.2.74 → 1.2.75) — run it BEFORE the gate modules, never after.
- The tests-tree mypy ratchet (`scripts/.mypy_tests_baseline`, 3441) counts NEW test files' findings: the P233 gate modules were written mypy-clean (typed dict returns, `cast` for the managed=False nullable-notes divergence, Optional-guarded `first()` results, a dict-state closure instead of function attributes) — a new test file that adds findings fails `make -C apps/backend lint-mypy-tests`.
- The fallout run's expected corpus failures: the p84/p213/p214/p216/p225 family fails until the corpus bump lands (the counts 4081/5481 + the poster P233 re-aim) — bump FIRST, then the final matrix.

### P234 session notes (2026-12-16 — the remedy-truth and env-parity wave)

- **NO schema rung this wave** (v1.2.75 holds on both live DBs; the census HOLDS 42/141) — the first rungless wave since P216: the changes are service-copy, a catch-narrowing, an env-seam wiring, and the pin/docs family. The version-gate sweep is NOT needed (no schema version change); the p234 gates pin the rung SCRIPT's body identity to §11e instead (the drift-guard the operator audit ran by hand).
- **The p215/CR default-parity pattern for the WEBAUTHN_RATELIMIT pair:** wire BOTH profiles through `config()`/`_cors_config()` with today's literals as the defaults (base "10/minute"/"5/minute"; dev "60/minute" both — env unset: byte-identical). The template rows carry the DEV-relaxed values (the template's own DEBUG=true convention — the canonical `cp .env.example .env` copy flow must never silently tighten the dev e2e budgets). The parity rows are CHAIN-AWARE (the p215 re-scope lesson): the subprocess probe expects the `.env` row when a host deliberately carries one, else the code default. The sandbox's own `.env` rows (the inert pre-P234 copies) were REMOVED (they were never read; leaving them would have tightened dev to 10/5 post-wiring).
- **The monkeypatch lesson (the P233 f3 class again):** a race-catch test whose fixture pre-creates the "winner" row dies at the IDEMPOTENCE FILTER (the filter finds the winner and returns before the create ever runs — the test passes/fails for the wrong reason). The honest shape: make the idempotence filter STALE for exactly one read (the f4 `_stale_once` pattern), THEN the fabricated IntegrityError actually exercises the catch. Verified by temporarily reverting the catch to the bare form and re-running (RED for the right reason).
- **The corpus-bump protection class:** the README's P233 milestone entry carries "backend **4081 ×2** · badge **5481**" as DATED history — a plain 4081→4100 sweep over README falsifies it. The P234 bump uses SPECIFIC sweeps for README's five living rows (the badge line, the breakdown row, the exec summary, the suite table, the expected-output line) and never the plain count sweep on that file.
- The fallout run's expected corpus failures: the p84/p213/p214/p216/p225/p233 family fails until the corpus bump lands (the counts 4100/5500 + the poster P234 re-aim) — bump FIRST, then the final matrix.

### P235 session notes (2026-12-17 — the tombstone-backstop and ratchet-truth wave)

- **The schema rung v1.2.76** (the immutability trigger's EXPIRED terminality) applied to BOTH live DBs via `python3 scripts/apply_p235_rung.py` — the three-body identity (§11e + the rung section + the script) is pinned by the b4 row; the p234 n5 pin re-aimed at the new script (the P233 moved-forward convention: the re-application site moves to the LATEST rung each rung wave).
- **The tests-tree mypy ratchet closure (the register's head row):** measure the P203 pin tree itself first (a clean git worktree + the same venv + the same `.env` — the P203 tree reads exactly 3441; the drift is purely the post-P204 modules). The delta maps by a (file, message) MULTISET diff (sets undercount duplicate messages) — the +124/−1 across 35 files. Fix every ADDED finding honestly (real types per the P199 doctrine); re-pin DOWNWARD at the measured count (the shrink-only policy's own honest-shrink path); and make the ratchet a standing pytest row (the m1 subprocess gate — the "carried, not measured" failure mode dies structurally).
- **The fetchone()-narrowing house pattern:** never a blind `[0]` on `tuple | None` — assert the row before indexing (a small `_returning_id` helper for INSERT...RETURNING sites, `cast(UUID, row[0])` as the return). The Django-wrapped IntegrityError's `str()` includes the DETAIL's failing-row dump — a regex match on "expired|tombstone" can FALSE-MATCH the row's own status value (the b1 tautology, caught mid-RED: keep the mutation box-consistent so the trigger is the only possible refusal, and pin the exact message phrase).
- **The corpus-bump protection class (the P234 lesson holds):** the README's P234 milestone entry carries "backend **4100 ×2** · badge **5500**" as DATED history — SPECIFIC sweeps only on that file; the version-pin sweep (v1.2.75 → v1.2.76) targets ASSERTION-shaped needles in the tests tree only (the attribution comments keep their era).

### P236 session notes (2026-12-17 — the DB-invariant backstop and truth-surface wave)

- **The schema rung v1.2.77** (the journal trio's DB backstops: `validate_balance`'s per-line base-vs-transaction consistency arm + the per-currency transaction-balance arm; the NEW `enforce_period_date_window`; the NEW `force_posting_txid`) applied to BOTH live DBs via `python3 scripts/apply_p236_rung.py` — the three-body identity (§10d/§11c canonical bodies + the rung section + the script) is pinned by the b*f file-pin rows; the END banner re-pinned (it had drifted to v1.2.75) and the `\set ON_ERROR_STOP on` header rides the rung.
- **The deferred-trigger teardown class (the session's own fallout lesson):** a fixture that INSERTs a zeroed-base `journal.line` through the ORM PASSES its test and only explodes at `_fixture_teardown`'s `SET CONSTRAINTS ALL IMMEDIATE` (Django's `check_constraints()` forces the DEFERRED validate_balance arms to run) — the error surfaces as "ERROR at teardown", not as a test failure. Repair the FIXTURE (explicit base columns, rate 1 ⇒ base = transaction), never the trigger.
- **The out-of-window fixture class:** a raw-SQL probe entry dated `current_date` against a Jan-2024 fixture period was never a legal shape — the new window trigger refuses it BEFORE the arm the probe meant to exercise (the composite FK, the seal). Pin probe dates INSIDE the referenced period's window so the intended arm stays the refusing arm.
- **The corpus-bump stragglers (the P235 lesson repeated):** the count sweep must cover the AGENTS/PAD **Test Breakdown tables** (not just the header status sentences), the CLAUDE Database row's schema cell, the docker runner's expect-lines AND the docker README's Expected-suite-totals row, and the poster's `<meta name="description">` badge figure; the version-pin sweep must cover the p183/p160/p216 needle families (the grep for `assert.*1\.2\.7` over the tests tree finds them all).
- **The p207 window-widening convention:** every guide version-chain prepend pushes the P214/P215 notes deeper — measure with `text.find("P215")`, widen the head window to the next step (28000 → 32000 this wave), and append the in-step note + the new header assertions (3.99.41, P236, v1.2.77).
- **The lost-entry lesson (this wave's CHANGELOG repair):** the P235 commit's CHANGELOG edit REPLACED the 3.99.67 header line instead of inserting above it — the P234 body sat mislabeled under the 3.99.68 header for one wave. When prepending a CHANGELOG entry, diff against the previous commit's file to confirm the older headers all survive.

### P287 session notes (2026-12-22 — the archive's own durability wave, session 580)

- **NO schema rung this wave** (v1.2.98 holds on both live DBs; the census HOLDS 48/158) — the purge hardening, the dashboard basis filters and the seam tails are service/view-level; a rung with no DDL is noise. The version-gate sweep is NOT needed (no schema version change).
- **The scratch-DB machinery harness convention (the p286/p287 family):** the rung/stamper test harnesses connect `-h 127.0.0.1 -U $PGUSER` (ledgersg — a SUPERUSER that can CREATE/DROP DATABASE) with `PGPASSWORD=ledgersg_secret_to_change`, NEVER `-U postgres` (whose TCP password is `postgres` — a mixed harness dies at CREATE DATABASE with a misleading auth failure). Copy the `_env()/_drop()/_create()/_load_schema()/_sql()` block verbatim from `tests/security/test_migration_machinery_tail_p286.py`.
- **The rung scripts iterate BOTH `PGDATABASE` and `PGTESTDATABASE`** (defaults `ledgersg_dev` + `test_ledgersg_dev`) — pointing a rung at a scratch volume requires setting BOTH env vars, or the second iteration silently re-applies to the canonical test DB (idempotent, but the captured NOTICE/stdout the test asserts on belongs to the wrong volume).
- **The `transaction=True` committed-debris class:** a `django_db(transaction=True)` test COMMITS its fixtures (the second-connection visibility requirement), and a failed run leaves them behind (the teardown flush is not guaranteed mid-failure) — a fixed-UEN org collides on the retry, and a purge-eligible 2019 return breaks c9's GLOBAL eligible-count on the next run. The doctrine: unique-per-run identifiers (the p147 uuid convention) AND explicit self-cleanup in the test body (the a2b shape: the finally block deletes via the same authorised GUC path the purge itself uses — the statutory trigger refuses a bare DELETE on a FILED return).
- **Minting an FK-orphan fixture (the damage simulation):** a journal.entry row whose org_id references no organisation cannot be INSERTed through the front door (FK + six triggers). The honest shape: `BEGIN; SET LOCAL session_replication_role = replica; INSERT ...; COMMIT;` — the superuser lane's replica role suspends FKs and triggers for exactly that transaction (the same technique the b1 dirty-volume test uses; the rung's NOT VALID fallback then fires on it).
- **The FOR UPDATE / FK KEY SHARE interaction (the purge serialization's load-bearing fact):** `SELECT ... FOR UPDATE` on the parent row CONFLICTS with the `FOR KEY SHARE` lock every concurrent child INSERT takes on its FK parent — so the purge's return-row lock does not just serialize concurrent purges, it also blocks a child row landing between the snapshot re-check and the deletes (Django's `select_for_update()` emits plain `FOR UPDATE`, exactly the conflicting strength; `no_key=True` would NOT conflict).
- **The canonical pytest invocation env this wave:** `export DB_NAME=test_ledgersg_dev PGPASSWORD=ledgersg_secret_to_change` then `.venv/bin/python -m pytest -q` (bare scope — the `tests/`-only invocation misses the app-level trees, ~393 rows); the machinery tests read PGPASSWORD from the env (never assume the postgres-role default).


### P288 session notes (2026-12-22 — the recovery's own honesty wave, session 582)

- **The v1.2.99 rung DID land** (the vocabulary CHECK word RETENTION_PURGE_RECOVERED, applied to BOTH live DBs via `python3 scripts/apply_p288_rung.py`) — the plan's first draft said "no rung", but the pre-execution alignment pass caught the dependency: a fix that mints a NEW audit action word needs the `chk_event_log_action` vocabulary extended FIRST (the schema CHECK is a 9→10-site family — the word must land at EVERY `action IN (...)` site in `database_schema.sql`, not just a new rung block; the p103 all-sites-identical gate is literal). Lesson: an "audited mutation" fix requires the vocabulary dependency check BEFORE the no-rung call.
- **The stamper's PG_BIN convention differs from the rung scripts'**: `apply_pNNN_rung.py` treats PG_BIN as the FULL psql path; `_stamp_schema_rung.py` treats it as the DIRECTORY (`Path(which) / "psql"`). Passing the rung's PG_BIN to the stamper produces a doubled path — run the stamper with `PG_BIN=.../bin` (the directory).
- **The argparse `type=` applies to DEFAULTS under `call_command`**: a `type=_uuid_arg` on `--return` fires on the empty-string default too (argparse's `_parse_known_args` calls `_get_value(action, action.default)`) — the type function must return the empty sentinel untouched or EVERY invocation without `--return` dies at parse.
- **The two-seam monkeypatch pattern** (a write-path refactor's regression pin): when a fix changes a write from `save()` to a rowcount-aware `QuerySet.update()`, the existing monkeypatch seam (save) goes stale — patch BOTH seams with one hook each (the p287 flip test's rider: the unique-index IntegrityError now rides the update seam), and the NEW test patches whichever seam the post-fix code takes.
- **The UEN-suffix collision class**: a `_make_org(suffix)` helper that builds the UEN from `suffix[:3]` collides the moment one test creates TWO orgs (P2C1/P2C2 → the same UEN) — build the UEN from the FULL suffix.
- **The `transaction=True` audit-debris teardown**: deleting an `app_user` row through the ORM fires `trg_audit_app_user` (a DELETE audit row lands in `audit.event_log` and SURVIVES — the debris no test wants). The honest teardown: `BEGIN; SET LOCAL session_replication_role = 'replica'; DELETE ...; COMMIT;` inside the test's own cleanup (the b1 precedent's tool used for cleanup, not damage).
- **The psycopg second-connection INSERT convention**: `expires_at` needs a tz-aware datetime (the JWT payload's `exp` is an epoch INT — `datetime.fromtimestamp(exp, tz=...)`), and the DSN concatenation form is the a2b precedent (host/port/dbname/user/password from `settings.DATABASES["default"]`).
- **The mid-run re-pin contamination class**: re-pinning version pins in test files WHILE the full suite is running leaves the running session carrying the OLD imports against the NEW schema — the affected files fail in that run for the wrong reason, and CONCURRENT pytest runs (a second suite while the first runs) contend at the flush (transaction=True teardown timeouts). Never touch test files or run a second DB-hitting process while the full suite runs.
- **The 53rd consecutive mobile-nav proof**: 17/17 + the live drawer contract (`transition-property: transform, translate, visibility`, 9 links) — executed pre-wave, no Tailwind v4 bug.

> (Era note, P305/F6: the P293–P290 segment below predates the newest-first ladder convention — era-locked, left in its landed order; the P298+ rung below it is where the newest-first convention starts.)

### P293 session notes (2026-12-22 — the seam's own completeness wave, session 592)

- **NO schema rung this wave** (v1.2.99 holds on both live DBs; the census HOLDS 48/158 — the canonical information_schema.tables + GLOBAL pg_policies probe shape, NOT a pg_tables/schema-filtered variant: pg_tables excludes views and a schema-filtered pg_policies undercounts — the ad-hoc variant answers 47/158 and a phantom "no core.schema_rung" until the right probe shape runs; the canonical helper lives in tests/core/test_break_glass_backstop_p242.py's `_census()`).
- **THE ARGV-SEAM TEST CLASS (driving main() end-to-end):** the dangling-flag pins run the stamper through REAL `subprocess.run` (`[sys.executable, STAMPER_SCRIPT, "--applied-by", "x", "--rung-version"]`) with `env={**os.environ, "PGPASSWORD": "x"}` — the SystemExit family propagates as exit 1 with the message on STDERR and NO traceback (main() never catches it). The direct-gate pins (the non-canonical matrix) use the importlib convention with a `_psql_fake` that is NEVER REACHED (the guard fires before any subprocess) — the fake is dead weight by design, but keep it: a future guard-order regression makes it live.
- **The canoncial-UUID round-trip check (the fence hardening's core):** `uuid.UUID("1")` PARSES (the padded nil UUID) — a bare try/except UUID check passes the short/int shapes the FK then chokes on. The check that kills them: `str(UUID(key)) == key` (the round-trip) — every real PK string round-trips, every padded/short/int shape does not. Return the UUID OBJECT (not the string) or mypy's FK-lookup check trips (`Incompatible type for lookup 'user_id': got "str"`).
- **The sweep-test evidence doctrine:** a test named for a WRITE asserts the ROW (the model query), never only the count — the count survives a dropped `get_or_create` (the P292 d2 shape). The propagation chain pin: mint sid=0 → rotate → decode the successor's refresh (verify=False) → assert `sid == 0` → write the fence row → rotate the SUCCESSOR → expect `refresh_revoked` (the lineage the propagation carried is the lineage the fence kills).
- **The e2e canonical runner is `npm run test:e2e:full`** (scripts/e2e-full-runner.mjs) — it MINTS the per-run credentials (E2E_DEMO_EMAIL) the specs require; `E2E_API_URL=… npx playwright test` alone fails every gated spec with "E2E_DEMO_EMAIL is not set" (the P99/L-04 retirement of the hardcoded fallback). The full runner also serialises the live suite (workers=1) and tears down the minted credential material.
- **The twin-sibling fixture (the C-matrix technique):** two byte-identical staging siblings = `_stage_sibling_old` twice with the SAME doc (the digest basis is content-only) + the anchor-less strip (the P292 a6 convention) — pre-fix the walk answers `survivors=[s1]`, `debris=[s2]`; post-fix both are survivors and debris is EMPTY. The different-digest control: mutate a copied dict before the second stage — the leftover KEEPS its debris verdict (the never-chase doctrine).
- **The ruff SIM102 trap (the logout writer's nested gate):** folding a lawfulness gate INSIDE an existing `if` (the P293/B4 shape) trips SIM102 (use a single if) — merge into ONE compound condition (`if sid is not None and user_id is not None and _fence_sid_is_rowable(sid) and _canonical_uuid(user_id) is not None:`) with the doctrine comment ABOVE the compound, never inside.
- **The 58th consecutive mobile-nav proof** (17/17 + the live drawer contract — aside `visibility: visible`, `transition-property: transform, translate, visibility`, 9 links at 375×812, through the demo login at the localhost origin).
- **The corpus re-pin surface map (this wave's own):** the status manifest, README (badge, standing gate, the P293 Latest Milestone prepend, the Overall row, the Backend Suite row's +23 narrative prepend, the expected-output head, the Backend component row, the footer's version cell), AGENTS/PAD (the header status line, the Test Coverage row, the Total Passing row, the Backend row, the expected-output head, the Version cells 3.115.0), CLAUDE (the Backend row, the P293 milestone prepend), ledgersg_SKILL.md 2.77.0, the poster's 7 surfaces + the register-line label, both docker lines (runner ×2, README, z-summary's expect-lines + manifest rows + session pointer + the P293 upstream row, z-sandbox SKILL's target sentence + the brief-chain relabel), DEPLOYMENT §7 + §12, the API guide's P293 Addendum + Last Updated, CHANGELOG 3.115.0, TESTING.md's tail count, the hostinger skill's figure rows (incl. the p110 arithmetic 4706+1), the dev-sandbox header count. The prior wave's milestone blocks keep their OWN counts (the P292 block stays 4996/6471; the live cells alone re-aim).

### P292 session notes (2026-12-22 — the verdict's own evidence wave, session 590)

- **NO schema rung this wave** (v1.2.99 holds on both live DBs; the census HOLDS 48/158) — every fix is service/command/script level. The version-gate sweep is NOT needed.
- **THE TOKEN-EXTRACTION DOCTRINE (the drawer-probe class, fixed at the root):** the register→confirm→login mint chain's verify URL is `verify-email?token=…` (NO trailing slash before `?`) and the confirm endpoint is `POST /api/v1/auth/verify-email/confirm/` (NOT `/verify-email/` — that is the RESEND endpoint and answers 400 "email required"). The console email output is quoted-printable: normalise the WHOLE log FIRST (`log.replace(/=3D/g, "=").replace(/=\r?\n/g, "")` — the `=3D` escapes AND the `=`-soft-wraps in one pass), THEN grep `verify-email\/?\?token=([A-Za-z0-9._-]{20,})` — a naive grep without the normalisation captures `3D9Oxj…` (the `3D` prefix is a valid token char) or misses the wrapped tail.
- **THE DRAWER-PROBE MEASUREMENT TARGET (the aside, not the link-walk):** the drawer contract measures the ASIDE's own computed `transition-property` (the element the translate-x/invisible classes land on). Walking UP from a link stops at the link's own computed `"all"` — the CSS INITIAL value every element carries when no transition is set (NOT "none") — so the walk-up shape can never distinguish a broken drawer from a bare link. `getComputedStyle(aside).transitionProperty` answers `transform, translate, visibility` directly (the 57th proof's own correction; the truncated /tmp p289 probe copy had lost the original's walk logic and the re-derivation exposed the initial-value trap).
- **The TypedDict total=False addition (the mypy product ratchet):** adding a NEW key to `_VerifyReport` requires BOTH the class-body field AND the return-site key — the return alone answers `typeddict-unknown-key` (Extra key "survivors") and every `report.get("new_key", [])` consumer answers `object has no attribute __iter__` until the field lands. The mypy product ratchet (0/0) catches it at the boundary; the raw `mypy apps common config` run includes tests/ (857 pre-existing findings) — the RATCHET SCRIPT is the gate, never the raw run.
- **The falsy-sid auth fixtures (the D-matrix technique):** a hand-minted refresh token via `token_backend.encode` MUST carry `iat` explicitly — SimpleJWT's TokenBackend.encode does NOT add it (only the Token class does) and `_pre_cutoff` refuses a missing iat outright (fail-closed); the fixture user's `access_revoked_before` defaults to EPOCH (1970), not None — an iat of now passes the check. The fence refusal raises the project's OWN `common.exceptions.ValidationError` (code `refresh_revoked`) — NOT the DRF one; import the right class or pytest.raises misses.
- **The health-probe behavioral test (the per-SQL stub):** `_p243_rung_probes` iterates 13 `(label, sql, expected)` probes per DB — a stub answering one shape for EVERY probe fails at the FIRST probe (the token_version epoch one), never reaching the banner-derived probe under test. The stub must answer per-SQL (match `cmd[-1]` by needle — e.g. `applied_by <> 'fresh-boot'` for the P263 banner probe; every other probe answers its expected count).
- **The 57th consecutive mobile-nav proof** (17/17 + the live drawer contract — aside `transition-property: transform, translate, visibility`, 9 links at 375×812): the P291 localhost-origin doctrine re-used verbatim; the probe now measures the aside directly (the note above).
- **The corpus re-pin surface map (this wave's own):** the status manifest, README (badge, standing gate, the Latest Milestone prepend, the Overall row, the Backend Suite row's +18 narrative prepend, the expected-output head), AGENTS/PAD (the header status line, the Test Coverage row, the Total Passing row, the Backend row, the expected-output head), CLAUDE (the Backend row, the milestone prepend), ledgersg_SKILL.md 2.76.0, the poster's 7 surfaces, both docker lines (runner ×2, README, z-summary's expect-lines + manifest rows + session pointer + the P292 upstream row, z-sandbox SKILL's target sentence), DEPLOYMENT §7 + §12, the API guide's P292 Addendum + Last Updated, CHANGELOG 3.114.0, the dev-sandbox header count. The blind-count substitution MUST be followed by the historical-block restoration pass (the prior wave's milestone block keeps its OWN counts — the P291 block stays 4978/6453, the live cells alone re-aim).

### P291 session notes (2026-12-22 — the report's own coherence wave, session 588)

- **NO schema rung this wave** (v1.2.99 holds on both live DBs; the census HOLDS 48/158) — every fix is service/command/script level. The version-gate sweep is NOT needed.
- **THE CAPTURE-ORIGIN DOCTRINE (the reports-reshot class, root-caused once and for all):** screenshot/DOM-probe scripts MUST navigate the web dev server via `http://localhost:3000` — NEVER `http://127.0.0.1:3000`. The API base is `NEXT_PUBLIC_API_URL=http://localhost:8000` and the refresh cookies are `SameSite=Lax` (the cookie doctrine's own doc: "localhost:3000 -> localhost:8000 is same-site") — but `127.0.0.1` and `localhost` are DIFFERENT SITES, so at the 127.0.0.1:3000 origin the login XHR's Set-Cookie is never stored; a COLD RELOAD of any protected route (the /reports capture — the only full-page goto in the 5-shot set) finds no `session_hint` evidence, never fires the refresh, and bounces to `/login?redirect=…` — the shot lands byte-identical to the login page (the p289 reshoot class; md5 the pair, don't eyeball). The client-side post-login renders (dashboard, the drawer probe) never notice — the access token rides the Authorization header. The whole 5-shot set now captures at the localhost origin.
- **The boundary-race fixture (the b1 technique):** to prove a sibling's age crossing the grace BETWEEN the manifest arm's stat and the debris walk's re-stat, monkeypatch the GLOBAL `time.time` with a stateful fake (call 1 → T1, every later call → T2 = T1 + 120) and stamp the sibling's mtime to `T2 - grace` (age at T1 = grace − 120 = young; age at T2 = grace = aged). The fixture must SELF-CHECK loudly (assert the arm took the young branch: the row in `ok`, the name in `in_flight`) — a silent assumption break must fail the test, never pass vacuously.
- **The importlib + @dataclass trap:** loading `tests/check_docker_health.py` (a module with module-level `@dataclass` classes) via `spec_from_file_location` + bare `exec_module` dies with `AttributeError: 'NoneType' object has no attribute '__dict__'` — the dataclass machinery resolves `cls.__module__` through `sys.modules`. Register the module BEFORE exec: `sys.modules[name] = mod; spec.loader.exec_module(mod)` (the rung-script tests never hit this — no dataclasses).
- **The ruff import-order + the mypy tuple-annotation tails:** function-local imports in a test must be a single sorted block (`from apps.core.services.retention_service import (A, B)` — not two sibling imports of the same module, and `common.exceptions` sorts after `apps.*`); a helper taking `list[tuple[str, int, str, str]]` must be annotated with the needle first — the mypy tests ratchet counts every annotation drift (3428 is the pin, not a suggestion).
- **The 56th consecutive mobile-nav proof** (17/17 + the live drawer contract `transition-property: transform, translate, visibility`, 9 links at 375×812): the P289/P290 mint conventions re-used verbatim. The e2e session-persistence specs (83–85) exercise the cold reload through the right origin — the canonical runner stays the proof of record.
- **The corpus re-pin surface map (this wave's own):** the status manifest, README (badge, standing gate, the Latest Milestone prepend, the Overall row, the Backend Suite row, the expected-output head, the footer version cell), AGENTS/PAD (the header status line, the Test Coverage row, the Total Passing row, the Backend row, the expected-output head), CLAUDE (the Backend row, the milestone prepend), ledgersg_SKILL.md 2.75.0, the poster's 8 surfaces, both docker lines (runner ×2, README, z-summary's expect-lines + manifest rows + the P291 upstream row, z-sandbox SKILL's target sentence), the hostinger skill's figure rows, DEPLOYMENT §7 + §12, the API guide's P291 Addendum + Last Updated, CHANGELOG 3.113.0, the dev-sandbox header count. The blind-count substitution MUST be followed by the historical-block restoration pass (the prior wave's milestone block keeps its OWN counts — the P290 block stays 4960/6435, the live cells alone re-aim).

### P290 session notes (2026-12-22 — the read's own honesty wave, session 586)

- **NO schema rung this wave** (v1.2.99 holds on both live DBs; the census HOLDS 48/158) — every fix is service/command/script level. The version-gate sweep is NOT needed.
- **The 55th consecutive mobile-nav proof** (17/17 + the live drawer contract `transition-property: transform, translate, visibility`, 9 links at 375×812): mint through the register→confirm→login chain with the canonical `=3D` normalisation (the P289 note's token trap, re-used verbatim — it works). The drawer link count selector: `aside a:visible` (9 = the brand logo link + the 8 nav items; `aside nav a` finds only 8 — the P289 probe's own selector was the aside-wide one).
- **The nested-race hook guard (the b5a/b5f lesson):** a monkeypatched seam that runs a NESTED call_command mid-hook MUST set its once-only flag BEFORE the nested call, never after — the nested run re-enters the same seam (the purge's reclaim unlink fires inside the racing verify's own reclaim) and an append-after-the-call guard recurses to the limit (RecursionError, empirically confirmed). The guard-first shape: `raced.append("RACING")` → the nested call → `raced[0] = out`.
- **The fresh- vs old-sibling fixture doctrine (the arms' liveness gates):** the `_stage_sibling` test helpers now stamp the sibling PAST the 15-minute grace (the honest crash-observed-after-the-window shape). A test wanting the LIVE-purge shape stages the file bare (mtime now); the after-grace re-run is simulated with `os.utime(sibling, (t-grace-60,)*2)` — never a real sleep.
- **The argparse UUID boundary vs the service parity test:** `--return` parses as a UUID at the command boundary (a non-UUID never reaches the service) — a preview-vs-commit parity test must use a WELL-FORMED UNKNOWN uuid (the service's `RETENTION-PURGE-UNKNOWN`), never a malformed string (the argparse refusal fires first in BOTH paths and the test proves nothing).
- **The nohup-silent-death class (re-confirmed):** the full-suite background launch "died" only in appearance — the LAUNCHER pid exits while the CHILD pytest pid keeps running; check the child (`ps aux | rg pytest`), never the launcher pid, and never double-launch (two suites share the test DB).
- **The corpus re-pin surface map (this wave's own):** the status manifest, README (badge, standing gate, the Latest Milestone prepend, the Overall row, the Backend Suite row, the docker-gate comment, the expected-output head, the footer version cell), AGENTS/PAD (the header status line, the Test Coverage row, the Total Passing row, the Backend row, the expected-output head, the Version cell 3.113.0), CLAUDE (the Backend row, the milestone prepend), ledgersg_SKILL.md 2.74.0, the poster's 8 surfaces (comment block ×2, prov line, badge number, sprint tile, register line, foot-prov, stat-note), both docker lines (runner ×2, README, z-summary's expect-lines + manifest rows + the P290 upstream row, z-sandbox SKILL's target sentence), the hostinger skill's three figure rows, DEPLOYMENT §7 + §12, the API guide's P290 Addendum + Last Updated, CHANGELOG 3.113.0, the dev-sandbox header count.

### P289 session notes (2026-12-22 — the reconciliation's own honesty wave, session 584)

- **NO schema rung this wave** (v1.2.99 holds on both live DBs; the census HOLDS 48/158) — every fix is service/command/script level; the compensating arm reuses the existing RETENTION_PURGE_RECOVERED word. The version-gate sweep is NOT needed (no schema version change).
- **The drawer-contract probe's mint convention (the 54th mobile-nav proof):** the probe needs a LOGGED-IN session — mint the scratch user via the API (`POST /api/v1/auth/register/` → the verify token from `/tmp/backend.log` → the UI login at 375×812). THE TOKEN EXTRACTION TRAP: the console email backend QUOTED-PRINTABLE-ENCODES the verify link (`=3D` for the `=`, `=\n` soft breaks) — a raw `verify-email?token=...` grep finds a TRUNCATED token and the verify answers 400. The canonical normalisation is `bootstrap_demo_substrate_session40.sh`'s `verify_token()`: replace `=3D` → `=`, strip `=\r\n`/`=\n`, then extract `verify-email\?token=([A-Za-z0-9_-]{20,})` — and the confirm endpoint is `/api/v1/auth/verify-email/confirm/` (the bare `/verify-email/` is the RESEND). The toggle selector: `button[aria-label="Open navigation"]`.
- **The `Path.stat` monkeypatch shape (the unstat-able sibling test):** making `leftover.stat()` fail while the glob/iterdir still works cannot be done with chmod (a dir without `x` breaks the WHOLE walk; a file's stat needs only the parent's `x`) — wrap `pathlib.Path.stat` with a name-matched `PermissionError` raiser (the a4b monkeypatch convention).
- **The MultiEdit partial-application trap:** the Edit/MultiEdit tools apply edits SEQUENTIALLY and STOP at the first non-matching old_str — the edits BEFORE the failure are already applied. A re-run with the same edit list DUPLICATES the applied prefix (the sid_s double-definition). After a failed multi-edit, re-read the file before re-applying.
- **The `make lint-mypy-tests` interpreter trap:** the Makefile target shells `python3` (the sandbox global venv — no mypy) — run the ratchet directly with the backend venv: `.venv/bin/python ../../scripts/mypy_ratchet.py --tests` (and `... ` bare for the product pin).
- **The nohup-silent-death class (re-learned):** a bare `nohup ... &` full-suite launch died silently mid-collection (the log file vanished) — `nohup setsid ... < /dev/null & disown` with the log under the stable project scripts/ dir survived. Never launch long jobs with logs under /tmp.
- **The dry-run's operator contract (the p282 pin):** the dry-run arm must NOT require `--as-user` (the pre-P289 pin calls it bare) — the operator identity is the COMMIT's own gate (the audit row records WHO); the preview's validators never need the user.
- **The 54th consecutive mobile-nav proof**: 17/17 + the live drawer contract (`transition-property: transform, translate, visibility`, 9 links at 375×812) — executed pre-wave, no Tailwind v4 bug.

### P309 session notes (2026-12-26 — the gate's own scope completion, session 627)

- **The environment survived the ninth session whole** (PG green on arrival — the mildest recycle class did NOT repeat, `pg_serial`/`pg_snapshots` intact; Redis `+PONG`; both dev servers green; the demo pair login 200; the canonical census 48/158 on BOTH databases; the baseline full suite 5233/5233 zero-skip at HEAD before any change — run it in the background while the fresh-eyes subagent audit runs, the two overlap cleanly).
- **The register-driven wave shape**: NO new audit reports landed — the wave's input was the P308 register's own named blind-spot rows (the scripts/ tree scope, the env-read DSN swallow, the bin FILE form, the f-string blind spot) + the fresh-eyes audit over the P308 changeset (7 findings). When the register names the rows, SWEEP each row's live inventory before planning (the bin FILE probe: a static replica of the gate's own single-pass maps + the proposed rule answered exactly ONE live offender — the RED proof before the gate's edit; the f-string probe: an AST walk collecting `host=`-bearing JoinedStr parts answered exactly the two sanctioned sites; the scripts probe: 29 PGHOST fallbacks, all canonical loopback).
- **The containment-pin self-reference trap**: the f-string inventory pin's OWN assert message must not contain the `host=` substring — the pin's message is a JoinedStr Constant part and the pin would flag ITSELF (observed live: the pin answered RED naming its own file). Either reword the message or add the pin file to the sanctioned set.
- **The `[aria-expanded]` querySelector ambiguity**: `document.querySelector('button[aria-controls], [aria-expanded]')` matches the FIRST element carrying either attribute — on the dashboard that is "Switch organisation", NOT the hamburger (the screenshot pair came out identical; the md5-unique check caught it). Always click through the snapshot ref (`@eN`) and verify the expanded state BEFORE the shot.
- **The mypy `str | None` narrowing rider**: a seam call whose helper returns `str | None` (psql_binary) needs `assert x is not None` before `Path(x)` / `dict[str,str]` assignments — the tests-tree ratchet counts it (+2 observed live); the ruff TC002/I001 pair rides the same file (TYPE_CHECKING for MonkeyPatch; the blank-line form after a trailing-comment import).
- **NO schema rung — a NO-RUNG counts wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5233 → **5238** [+1 the f-string containment; +1 the scripts PGHOST doctrine; +1 the empty-PGHOST normalization; +1 the gate's rule-5 register pin; +1 the Hostinger arithmetic pin], web 1394 / e2e 89 HOLD, badge 6713 → **6718**). The wave's code sides: the AST gate's rule 5 (the bin FILE form) + the seam-call fallback exemption (args[0]) + the env-read DSN narrowing + the p294 or-arm's seam adoption; the f-string/scripts containment pins; the multiplicity doctrine (the call-site pins carry expected counts); the empty-PGHOST ambient normalization on the three `_env()` dicts; the Hostinger arithmetic fossil corrected + pinned. The corpus re-pin: the manifest (5238/1394/86/6718/session_627 + the P309 note), the runner expect-lines ×3 (5233 → 5238), the version cells 3.130.0 → 3.131.0, ledgersg_SKILL 2.85.0, CLAUDE 2.195.0, the API guide's P309 Addendum, the poster's cells + sprint label + plan links, the docker family's count rows + the P309 upstream brief, the Hostinger targets + arithmetic label, DEPLOYMENT's expect line, TESTING.md.

### P308 session notes (2026-12-26 — the seam family's own completeness, session 624)

- **The environment SURVIVED this time** (the eighth session — no recycle; only the mildest damage class: `pg_serial`/`pg_snapshots` empty subdirs re-created before `pg_ctl` would start, the `timezonesets/Default` file intact). Redis re-launched from its rootless tree; both dev servers green on arrival; the demo pair login 200. The canonical census re-verified 48/158 on BOTH databases BEFORE any change — an ad-hoc schema list answers 36 on the test DB (the false-reading class the P307 notes document — use the era family's own `_ERA_CENSUS_SQL`).
- **The fresh-eyes convergence wave's input discipline**: the standing mandate's channel-1 subagent audit over the P307 changeset answered 13 findings; every load-bearing one was then PERSONALLY re-verified at source before the plan (F-2's three `env.setdefault("PGHOST", "127.0.0.1")` literals; F-1's claimed-but-missing p306-t7 pin; F-3's `before.pop()` posture bug; F-7's `load_env` leak). The audit is the input; the source verification is the gate — never the reverse.
- **The export-posture lesson (F-3)**: a pin that asserts `"TEST_PG_HOST" not in after` with a popped snapshot false-REDs under exactly the posture the seam exists to serve (docker `stack_test` exports `TEST_PG_HOST=db`; the z-mirror runner exports 127.0.0.1). The honest assertion is `after == before` with the AMBIENT value included. Merge-gate proof: run the pin with `TEST_PG_HOST=<sentinel>` exported — the fixed form passes, the popped form fails.
- **The machinery export check times out BY DESIGN**: running the p285/p286/p287 machinery files with `TEST_PG_HOST=<unreachable-sentinel>` hangs the live psql connects — that IS the seam working (the host flows through); the export-posture proof runs the pins that don't need a DB, never the live machinery.
- **NO schema rung — a NO-RUNG counts wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5223 → **5233** [+3 the env-dict lane pins; +1 the call-site pins; +3 the empty-knob doctrine; +1 the substrate lane; +2 the diagnostic hygiene; +10 total], web 1394 / e2e 89 HOLD, badge 6703 → **6713**). The wave's code sides: the env-dict lane (the three `_env()` PGHOST setdefaults ride `pg_test_host()` + the gate's rule 4 + the parse guard), the missing pins (t7 + p224×2/p245 call-sites), the posture robustness (the hygiene pin's ambient fix + the empty-knob doctrine + `require_psql`'s file guard + the `.env` contingency pin), the straggler (`test_db_conn.py` leak-free + `pytest.fail`). The corpus re-pin: the manifest (5233/1394/86/6713/session_624 + the P308 note), the runner expect-lines ×3 (5223 → 5233), the version cells 3.129.0 → 3.130.0, ledgersg_SKILL 2.84.0, CLAUDE 2.194.0, the API guide's P308 Addendum, the poster's cells + sprint label + plan links, the docker family's count rows, the Hostinger targets + arithmetic label, DEPLOYMENT's expect line, TESTING.md, the count-label corrections (the +7/+13 buckets were actually +6/+14 — the +39 total was exact), the docker family's stale attributions re-aimed.
- **The blanket-count-replace hazard**: a naive `5223 → 5233` sweep over the corpus surfaces ALSO hits per-era historical narratives (the P307 session notes' "5184 → 5223" arrows, the API guide's P307 Addendum record, the manifest note's own history paragraph). The re-pin sweep must be followed by an era-record audit: grep the new count over every touched surface and restore the era records before the corpus pins run (the p213/p228 pins catch the poster; nothing catches the narrative arrows).

### P307 session notes (2026-12-26 — the seam's own completion + the host's own doctrine, session 621)

- **The seventh recycle did NOT happen to the workspace mid-wave** (the context compaction alone — the repo with its uncommitted wave changes, the venv, node_modules, PG, and BOTH dev servers survived intact; the environment verification is a 5-command ritual: `.venv/bin/python -V`, `pg_ctl status`, `redis-cli ping`, the API health probe, the canonical census `SELECT ... information_schema.tables ... || '/' || count(*) FROM pg_policies` — 48/158 both DBs). The p80 ad-hoc census lesson re-learned: a wrong-schema-family probe answers a phantom "12 missing tables" (the canonical form EXCLUDES the django-family tables by name).
- **The PR-4 merge wave's own live find — the p215 loader's env-leak**: the module-loading helper restored the MUTATED env snapshot in its finally arm, leaking the probe host into every later test — inert for import-time consumers, LIVE the day a RUNTIME seam consumer landed (the p244 machinery's psql argv got the leaked host; a2/a7 failed mid-suite, passed standalone — the order-dependence was the tell). The repair restores the ORIGINAL snapshot; the hygiene pin lives in the parity file.
- **The bare-pytest vs `pytest tests/` collection gap**: a bare `pytest` from apps/backend collects `apps/*/tests/test_*.py` TOO (the second `python_files` pattern — ~424 tests); `pytest tests/` alone answers ~424 short. The canonical battery is the BARE invocation; the manifest count is the bare count.
- **The single-pass AST gate discipline**: the O(n²) per-constant re-walk answered in ~60s over the tests tree; the single-pass maps (one walk collecting the constants + the argv-adjacency ids + the exempt ids) answered in 1.6s — identity-keyed, not value-keyed (an env-read default at one line never exempts a runtime literal of the same value at another).
- **The daemon-viewport carry-over**: the agent-browser daemon persists between commands — a previous session's `set viewport 375 812` survived into the next day's screenshot capture (all five shots came out mobile-sized and two were identical). Reset the viewport explicitly before each set, and PIL-verify the dimensions against the convention (1280×720 desktop / 375×812 mobile).
- **NO schema rung — a NO-RUNG counts wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5184 → **5223** [+5 the seam-resolution pins; +6 the DSN parity pins; +2 the AST standing gate; +12 the substrate-tools' doctrine pins; +14 the era-scripts' value-pins; +39 total], web 1394 / e2e 89 HOLD, badge 6664 → **6703**). The wave's code sides: the PR-4 seam family (the shared `tests/_pg_seams.py` + the eleven files' runtime adoption + the AST gate), the p295 d1c/d1d fixture (the fresh-DB first-run proof observed live), the substrate tools' decouple resolution, the two riders (the setup script's Default-file probe + the era constants' value-pins). The corpus re-pin: the manifest (5223/1394/86/6703/session_621 + the P307 note), the runner expect-lines ×3 (5184 → 5223), the version cells 3.128.0 → 3.129.0, CHANGELOG 3.129.0, the API guide's P307 Addendum, the poster's cells + sprint label + plan links, the docker family's count rows, the Hostinger targets, DEPLOYMENT's expect line, TESTING.md, ledgersg_SKILL 2.83.0 + project_state, CLAUDE 2.193.0, the backend Docker `test` entry's seam exports.

### P306 session notes (2026-12-26 — the writer's own doctrine + the era's own gate, session 618)

- **The sixth recycle's rebuild (a NEW recycle-damage class)**: this recycle again wiped the repo/venv/node_modules/Redis (the PG data dir partially survived — the same empty-subdirectory loss, re-created the same way). The NEW class: the `usr/share/postgresql/17/timezonesets/` tree was PARTIALLY dropped — the alphabetically-first files survived but `Default` (the file the server's own default `timezone_abbreviations` parameter reads) was gone, and `pg_ctl` answered `FATAL: invalid value for parameter "timezone_abbreviations": "Default"` — the setup script's P63/M2 guard checks the timezonesets DIRECTORY'S EXISTENCE, so a partial file loss within it never triggered the re-extraction. The recovery: re-extract the four debs over the root tree (`dpkg-deb -x` each). The lesson: after a recycle, verify `ls root/usr/share/postgresql/17/timezonesets/Default` EXISTS before `pg_ctl start` — the directory check alone is not enough (REGISTERED: the guard's one-line hardening probes the `Default` file itself).
- **NO schema rung — a NO-RUNG counts wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5143 → **5184** [+5 the E111 writer-side pins RED-first + the F2 anchoring rider; +36 the era-gate tests: the verdict matrix + the 13-script source pins + the live exit-3 drill + the p241 allow-list pin], web 1394 / e2e 89 HOLD, badge 6623 → **6664**). The wave's code sides: Wave A the E111 WRITER-side completion (the stamper's `_header_version` capture widens + the canonical refusal at the read boundary — a 4-part hand-edit '1.2.101.1' truncated to the canonical '1.2.101', passed `_is_canonical_triplet`, and stamped the phantom row; never a truncated prefix now); Wave B the CON-M2 FROM-aware era gate (`era_pre_flight_gate`/`era_gated_databases` in `scripts/_rung_pre_flight.py` — the 13 pre-P244 era scripts gated before their DDL; the adoption trap honored: a genuine pre-ledger baseline is NEVER refused; the wrong-baseline volume aborts BEFORE mutation; the ledger-bearing volume answers the typed exit-3 skip — the live drill observed the typed exit 3 on all 13 scripts).
- **The era-gate design pass (the doctrine-class row's own fresh-eyes audit)**: the design was audited BEFORE implementation (the verdict matrix, the trap-honoring, the FROM-pair chain verified against the schema file's OWN rung comments — never DEPLOYMENT's drifted ladder [the audit found 7 "47/151" cells across DEPLOYMENT/AGENTS/CLAUDE that contradict the schema's own chain; corrected this wave], the era-ahead comparison's fail-closed posture) — and the audit's HIGH findings shaped the implementation: p241's own census gate demanded `48/157` strictly (the CON-M2 class live at p241 — widened to the p243 treatment) and the era gate takes host/user EXPLICITLY (never the shared gate's os.environ seams — each script's own auth contract wired: the postgres-user era vs the ledgersg-user era vs p227's PSQL/DB_HOST conventions).
- **The changeset audit's F1 (the run-path portability regression)**: the module-level `from _rung_pre_flight import ...` without the p244/p245 `sys.path.insert(0, str(Path(__file__).resolve().parent))` bootstrap broke `runpy.run_path` from a foreign cwd — the pinned portability test went RED. The fix: the bootstrap idiom carried into all 13 era scripts (`# noqa: E402`). The lesson: any sibling-module import in scripts/ needs the bootstrap, not a bare top-level import.
- **The e2e runner's backend-log seam (this session's own find)**: the canonical `npm run test:e2e:full` bootstraps the substrate by extracting the verification token from the BACKEND CONSOLE LOG — `E2E_BACKEND_LOG` defaults to `/tmp/backend.log`, and the dev server launched with its own log path answers nothing there (the substrate bootstrap FAILS: "no verification token"). The fix: export `E2E_BACKEND_LOG=/home/z/my-project/scripts/logs/backend.log` (the dev server's actual log) before the e2e run — the console-email backend prints the verification link to the backend log, and the runner reads THAT.
- **The corpus re-pin surface map (this wave's own — a counts wave)**: the status manifest (5184/1394/86/6664/session_618 + the P306 note), the runner expect-lines (three 5143→5184 sites), AGENTS/PAD (version cell 3.127.0 → 3.128.0 + the At-P306 status line + the mobile-nav 11/11 label re-aim [F3] + the Test Coverage rows), CHANGELOG 3.128.0, README (badge URL + the standing gate + the arithmetic breakdown + the expected-output line), TESTING.md, the refresh summary, the z-sandbox SKILL brief, the orchestration script 2.46.0, ledgersg_SKILL 2.82.0 + project_state, the API guide's P306 Addendum, the poster (the badge tile + the sprint label + the plan links + the meta description + the prov lines), the Hostinger rows (the arithmetic label P245→P306), the docker family headers, DEPLOYMENT's expect line (the P306 breakdown prepended). The historical milestone blocks keep their OWN counts.
- **The 73rd consecutive mobile-nav proof** (the 11-point probe at 375×812 through a freshly minted pair): the hamburger aria-expanded flip, the drawer opens with the 8-link nav set, the computed `transition-property: transform, translate, visibility`, the link navigation with auto-close (to /reports/), Escape, the backdrop coordinate click (edge coords 5,5), the X button, the backdrop unmounted-after-close, zero console/page errors — 11/11, no Tailwind v4 bug. The five-shot set (`login/dashboard/reports-p306.png` at 1280×720 + `p306-mobile-dashboard/nav-open.png` at 375×812) PIL-verified 5/5, md5-unique.

### P305 session notes (2026-12-25 — the capture-side's own doctrine + the mirror's own arithmetic, session 616)

- **The FULL workspace reset (the fifth recycle's first full rebuild)**: this recycle wiped the repo, the venv, node_modules, AND Redis — only the PG data dir survived (partially: its EMPTY subdirectories `pg_notify/pg_tblspc/pg_logical/{snapshots,mappings}` were gone, and `pg_ctl` refused to start with "could not open directory pg_notify"). The recovery: re-create the missing subdirectories (`mkdir -p pg_notify pg_stat pg_stat_tmp pg_serial pg_snapshots pg_twophase pg_commit_ts pg_dynshmem pg_replslot pg_tblspc pg_logical/snapshots pg_logical/mappings`, all chmod 700) → `pg_ctl start` → the databases, roles, AND the demo substrate were all intact (login 200 with no re-bootstrap). The lesson: a recycled rootless PG data dir needs its empty subdirectories re-created before it will start; check `pg_ctl`'s stderr for which one is missing next.
- **NO schema rung — a NO-RUNG counts wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5142 → **5143** [+1 the capture-side pin t8, RED-first, + the t6/t7 hardening], web 1394 / e2e 89 HOLD, badge 6622 → **6623**). The wave's code side: the E111 capture-side completion — the header regex now captures the FULL dotted-digit run (`\d+(?:\.\d+)*\.?`), so a 4-part hand-edit '1.2.101.1' reaches the guard whole (the old 3-group capture truncated it to the equated '1.2.101' prefix — the false silent reproduced live on the check function before the fix).
- **The z-mirror rebuild feedback (the owner's `--no-cache` round)**: the mirror validated P304 end-to-end (5142/1394/48-158, the P304/A marker present in the container, the tunnel login green) — the z-mirror re-aim row CLOSES on the received feedback. The committed rebuild log's 27 published dev-default values were redacted per the P301 marker pattern (the CON-C3 archive-tier doctrine's newest member — the register's §15.2 pre-commit catch, committed by the owner, dispositioned at HEAD by this wave).
- **The CON-M2 re-validation trap**: adopting the shared `_rung_pre_flight` verbatim into the pre-P244 apply scripts would REFUSE genuine pre-v1.2.82 baselines (the gate reads "core schema present + no rung-ledger table" as a DAMAGED volume → refused → exit 1) — breaking the exact .81 upgrade path those scripts serve. The correct shape is a FROM-aware variant (a pre-.82 volume PROCEEDS with its census FROM-pair pre-checked BEFORE the DDL). Registered for the next doctrine-class pass — never adopt the shared gate mechanically into the era scripts.
- **The corpus re-pin surface map (this wave's own — a counts wave)**: the status manifest (5143/1394/86/6623/session_616 + the P305 note + the F4 byte-format restoration: the 2-space indent + the trailing newline), the runner expect-lines (three 5142→5143 sites), AGENTS/PAD (version cell 3.126.0 → 3.127.0 + the At-P305 status line), CHANGELOG 3.127.0, README (badge URL + the suite rows + the arithmetic breakdown), TESTING.md, the refresh summary (counts row + session-log row), the z-sandbox SKILL (the P305 brief — "moves the target to 5143"), the orchestration script 2.45.0, ledgersg_SKILL's project_state (2.81.0), the API guide's P305 Addendum, the poster (the badge tile + the sprint label + the plan links + the meta description + the prov lines), the Hostinger rows (the F7 range label P245→P305), the docker family headers. The historical milestone blocks keep their OWN counts.
- **The e2e-contention class (this session's own transient)**: the first `npm run test:e2e:full` run failed 29 specs (all from `mfa.spec.ts` onward — every login bounced to `/login/?redirect=`) because it ran CONCURRENTLY with the full pytest baseline AND the vitest baseline — the three-way resource contention broke the login flows' client-side timing. The isolated re-run answered 89/89 clean in 6.7m. The lesson: the e2e full runner needs the machine to itself — never launch it while pytest or vitest suites are running (the P227 lesson's e2e sibling).
- **The 72nd consecutive mobile-nav proof** (the 11-point probe at 375×812 through a freshly minted pair): the hamburger aria-label flip, the drawer opens with the 8-link nav set, the computed `transition-property: transform, translate, visibility`, the link navigation with auto-close (to /reports/), Escape, the backdrop coordinate click, the X button, unmounted-after-close, zero console/page errors — 11/11, no Tailwind v4 bug. The five-shot set (`login/dashboard/reports-p305.png` at 1280×720 + `p305-mobile-dashboard/nav-open.png` at 375×812) PIL-verified 5/5, md5-unique.

### P304 session notes (2026-12-25 — the file-side's own doctrine + the audit's own honesty, session 614)

- **NO schema rung — a NO-RUNG counts wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5140 → **5142** [+2 the file-side doctrine pins, RED-first], web 1394 / e2e 89 HOLD, badge 6620 → **6622**). The wave's code side: the E111 file-side header read joins the family's canonical triplet doctrine (the P303-registered F6 row, dispositioned by the doctrine pass) — the parsed header passes the same isascii + isdigit + no-leading-zero guard the ledger rows pass; a malformed FILE header (leading-zero '1.2.0101', Arabic-Indic '1.2.١٠١') answers the NEW malformed-header warning arm instead of the numeric-equal false silent (both shapes reproduced live by this session's own probe before the fix — the regex matched both, both parsed to (1,2,101) and equated a canonical ledger → `[]`).
- **The F5-class lesson (the notes-ladder order — this file's own convention breach)**: the P303 block was inserted one position too low at P303 (P302 → P303 → P301 instead of P303 → P302 → P301) — the newest-first ladder convention was violated by the insertion point, caught by the NEXT wave's fresh-eyes pass (F5). The durable lesson: when inserting a new session-notes block, insert it at the TOP of the ladder — verify the block ABOVE the previous wave's block, not below it. This wave's P304 block inserted at the top and the P303 block moved up in the same edit.
- **The re-run count lesson (F3 — the mislabeled 12/12)**: the prior log's "the two comment-touched files re-run green 12/12" was a MISLABEL — the two P303-touched test files carry **8** test functions (e111_p301's 3 + p234's 5; re-run this session: 8 passed), while 12/12 is the p233+p234 corpus-pin pair (7+5; re-run this session: 12 passed) — a set the wave never touched. The durable lesson: a re-run count must name the SET it ran; "12/12" without the set name is an unverifiable claim.
- **The screenshot md5 trap (this session's own catch)**: the first reports-shot attempt produced a byte-identical copy of the login shot (26,639 bytes, identical md5) — the `agent-browser open` after the UI login bounced to `/login` (the auth state does not survive a fresh open), and the printed title/URL were stale before the client-side redirect. The PIL-verify + md5-uniqueness check itself caught it (the P303 ceremony's own gate — the checks police the deliverables). The re-capture: re-login via the UI, then navigate by clicking the in-app nav anchor (never a fresh `open` post-login), then screenshot.
- **The P303 self-audit register (the doc-precision residue — all closed or documented)**: F1 the prior manifest note's Wave C sentence described an intermediate state as the committed end state (the brief was replaced wholesale by the re-pin — a note must narrate the committed END state); F2 four "no test bytes"/"byte-identical" overstatements (the living sites qualified — the API guide's sentence + the docker script's 2.44.0 header; the era-locked sites stay, corrections documented here); F4 the prior plan's "44 settings reads" was the stale P302-era figure (the live count is 48 — re-observed this session's zero-drift sweep); F6 the DEPLOYMENT expect line's THREE duplicated clauses (the P293 + p215 + p199 wave-ledger labels — the fresh-eyes found one, this session's own verification found two more siblings on the same line, all collapsed).
- **The 71st consecutive mobile-nav proof** (the 11-point probe at 375×812 through a freshly minted pair — the register + verify-email ceremony with the token extracted from the `core.email_outbox` row scoped to the probe's own email): the toggle aria-label flip, the drawer DOM class `transition-[transform,translate,visibility]`, rect.x 0/-256, the computed `transition-property: transform, translate, visibility`, 9 visible anchors, body overflow locked/unlocked, Escape, backdrop, X, link navigation with auto-close — 11/11, no Tailwind v4 bug. The five-shot set (`login/dashboard/reports-p304.png` at 1280×720 + `p304-mobile-dashboard/nav-open.png` at 375×812) PIL-verified 5/5, md5-unique; the login shot after `cookies clear` + reload.
- **The corpus re-pin surface map (this wave's own — a counts wave)**: the status manifest (5142/1394/86/6622/session_614 + the P304 note), the runner expect-lines (three 5140→5142 sites — the p178 manifest↔runner parity law), AGENTS/PAD (version cell 3.125.0 → 3.126.0 + the At-P304 status line), CHANGELOG 3.126.0, README (badge URL + the suite rows + the arithmetic breakdown), DEPLOYMENT (the expected line + the three collapsed clauses), TESTING.md (the count), the refresh summary (counts row + session-log row), the z-sandbox SKILL (the P304 brief — "moves the target to 5142"), the orchestration script 2.44.0, ledgersg_SKILL's project_state (2.80.0), the API guide's P304 Addendum, the poster (the badge tile + the stat-note + the sprint label + the plan links + the meta description + the prov lines), the docker family headers. The historical milestone blocks keep their OWN counts.

### P303 session notes (2026-12-25 — the doctrine's true name + the census class's completion, session 612)

- **NO schema rung — a DOC-SIDE counts-HOLD wave** (v1.2.101 holds; the census HOLDS 48/158; backend 5140 / web 1394 / e2e 89 / badge 6620 all HOLD) with ONE corpus pin re-aimed in-step (the p234 target-sentence verb — see the pin-re-aim lesson below). The fresh-eyes pass over the P302 changeset found the CODE clean — the actionable residue all doc-side: the doctrine function's NAME (F4), DEPLOYMENT's stale census expects (F2 + this session's own money-column find), the unfiltered census queries (F3), the SKILL brief's off-by-one-wave parenthetical (F1), and the refresh summary's duplicated clause (F5).
- **The name-propagation lesson (the wave's headline — the third E111 surface)**: P300 fixed the comparison, P301 the character class, P302 the leading-zero clause — P303 caught the REFERENCE ITSELF: three waves of prose pointed at `_is_canonical_tuple`, a function that does not exist (the real name: `_is_canonical_triplet` at `scripts/_stamp_schema_rung.py:93`; `rg _is_canonical_tuple scripts/` answers ZERO). The clause CONTENT was accurate all along — only the name drifted. The durable lesson: when a prose surface references a doctrine by name, the reference is itself a claim — verify names against the source the same way clauses get verified, and grep the whole tracked tree for the wrong name before the wave closes. The living surfaces get corrected; the era-locked history (session logs, CHANGELOG entries, plans, commit messages) stays immutable with the correction documented in the NEXT wave's surfaces (the certification-copy doctrine).
- **The counts-HOLD pin-re-aim lesson (the p234 catch)**: the definitive full run's ONLY failure was the p234 target-sentence pin — its regex demanded the z-sandbox SKILL brief's "moves the target to" verb, a shape a counts-HOLD wave must not write ("moves to" the same value is the overstatement class the waves police). The fix: the pin's verb alternation accepts BOTH forms ("moves the target to" | "the target HOLDS at", whitespace-flexible — the brief's line wrapping broke the literal-space form first), the P300/P299 pin-re-aim precedent. The lesson: a pin that asserts a WORDING SHAPE will meet the first wave whose honest wording outgrows it — widen the shape at the verb, keep the COUNT assertions (the pin's real purpose) untouched, and note the whitespace trap (the DOTALL regex skips to a LATER brief's matching verb when the current one wraps mid-phrase — the lazy `.*?` crossed three briefs to the P296 historical one before the alternation matched).
- **The expect-cell drift lesson (the census class)**: DEPLOYMENT §4b's table-census expect said `46` while a fresh v1.2.101 load answers **48** (born at P244-era when 46 was true; the P244/P249/P251 rungs each added a table and nobody re-derived the cell) — and the SECOND query's money-column expect `48` was ALSO stale (live answer **73**, found by this session's own live verification of the doc's own queries — a miss even the fresh-eyes subagent didn't catch). The durable lesson: a doc's verification queries are executable claims — run them against the live DB before certifying the doc "aligned"; a never-run expect line drifts silently for 50+ waves.
- **The framework-table residence truth (the §4 prose correction)**: django_*/token_blacklist_* tables land in `public` (not counted by the 7-schema census) while the auth_* family lands in **`core`** once `manage.py migrate` runs (the P62/P299 posture) — the old prose's blanket "framework tables live in public" was half-stale. The honest census form excludes auth_ regardless (a pytest-touched volume reads 50 unfiltered).
- **The verify-token extraction trap (this session's own)**: when the e2e full runner is running concurrently, the `/tmp/backend.log` tail is FLOODED with the runner's own verify-email tokens — the `verify-email?token=` grep picks the WRONG token (the runner's, already used → `token_used`). The honest extraction: grep the log for the register-time window's `core.email_outbox` INSERT (the VERIFICATION_EMAIL row naming the probe's own email) and read the token from the link inside the email BODY — deterministic, own-email-scoped, immune to concurrent traffic.
- **The 70th consecutive mobile-nav proof** (the 11-point probe at 375×812 through a freshly minted pair): the toggle (aria-label flip), the drawer DOM class `transition-[transform,translate,visibility]`, rect.x 0/-256, the computed `transition-property`, 9 visible anchors, body overflow locked/unlocked, Escape, backdrop, X, link navigation with auto-close — 11/11, no Tailwind v4 bug. The five-shot set (`login/dashboard/reports-p303.png` at 1280×720 + `p303-mobile-dashboard/nav-open.png` at 375×812) PIL-verified 5/5, md5-unique; the login shot needs `cookies clear` + reload.
- **The corpus re-pin surface map (this wave's own — a counts-HOLD wave)**: the status manifest (5140/1394/86/6620/session_612 + the P303 note), the runner expect-lines HOLD at 5140 (no count change — zero edits), AGENTS/PAD (version cell 3.124.0 → 3.125.0 + the At-P303 status line), CHANGELOG 3.125.0, the refresh summary (counts row + session-log row + the duplicated-clause collapse), the z-sandbox SKILL (the P303 brief — the target HOLDS), the orchestration script 2.43.0, ledgersg_SKILL's project_state (2.79.0), the API guide's P303 Addendum, the docker family (totals HOLD — zero count edits), the poster (counts HOLD — zero edits, the P302 surfaces verified standing). The historical milestone blocks keep their OWN counts.

### P302 session notes (2026-12-25 — the guard's own completion wave, session 610)

- **NO schema rung this wave** (v1.2.101 holds on both live DBs; the census HOLDS 48/158) — the one code change is check-level (the E111 parse guard's clause).
- **The environment survived the recycle AGAIN** (PG17 + Redis + both dev servers + the venv/node_modules all alive at session start — the second consecutive cheap posture; `pg_isready`/`redis-cli` are just off-PATH: the PG bin dir is `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin` and the Redis server lives at `/home/z/redis/root/usr/bin/` with NO redis-cli binary — probe Redis via a TCP `PING` in Python, or just trust the Django health endpoint's cache-backed `healthy`).
- **The partial-alignment lesson (the wave's headline — the third E111 iteration)**: P300 fixed the comparison (numeric tuple), P301 aligned the character class (isascii+isdigit), P302 completed the doctrine (the leading-zero clause) — each wave found the guard CLOSER to `_is_canonical_triplet` (the doctrine function's real name — the P301/P302 prose had called it `_is_canonical_tuple`; corrected at P303) but still short of it. The durable lesson: when aligning a guard to a canonical doctrine, diff the guard AGAINST the doctrine clause-for-clause and fix the WHOLE delta in one wave — do not trust that "aligned on the reported finding" means "aligned" (the P301 module docstring itself claimed "the one-line family alignment" while the leading-zero clause was still missing; the fresh-eyes pass caught the overstatement; the P303 fresh-eyes pass then caught the NAME drift — the same doctrine's third surface, the reference itself). The probe pattern: stub the ledger with a row that PASSES the current guard but FAILS the doctrine, and check whether the verdict is the false silent `[]`.
- **The `make schema-parity` invocation trap**: the Makefile lane does not carry the PG env contract — a bare `make schema-parity` can hang/timeout. Run the gate directly with the env exported: `PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change PGHOST=127.0.0.1 PGPORT=5432 .venv/bin/python ../../scripts/schema_parity_check.py` (completes in <20s, PARITY ×11).
- **The wave-3 register's feedback is actionable repo-side (the first bidirectional round)**: the consolidation register's §13/§8-row-22 refinement (the recipe's census form is auth_-sensitive) is a doc-level fix THIS wave could land without touching the mirror itself — the z-mirror rebuild stays the owner's, but the procedure doc's verification queries are repo-side. The live verification shape: run the OLD form and the NEW form against the pytest-touched test DB (50 vs 48 — the false-alarm demo is its own evidence).
- **The register-API seam for the mobile-nav mint ceremony**: the register endpoint requires `full_name` besides email/password/organisation_name — a 400 with the field list answers the omission; the verify token extraction is the P289 quoted-printable `=3D` normalization (re-read `/tmp/backend.log` AFTER the register POST; `verify-email\?token=([A-Za-z0-9_-]{20,})` on the NORMALIZED text; confirm via `/api/v1/auth/verify-email/confirm/`).
- **The drawer-probe selector traps**: `aside a:visible` is NOT a valid querySelector (use `[...querySelectorAll('aside a')].filter(a => a.offsetParent !== null)`); the aside's FIRST `button` is the LOG-OUT button, not the X — the drawer's X IS the toggle itself (aria-label flips to "Close navigation" when open; clicking it closes: rect.x → -256). An accidental Log-out click bounces to `/login` — just re-login and re-derive the element refs.
- **The 69th consecutive mobile-nav proof** (the 11-point probe at 375×812 through a freshly minted pair — the register + verify-email ceremony): the toggle, the drawer DOM class `transition-[transform,translate,visibility]`, rect.x 0/-256, the computed `transition-property: transform, translate, visibility`, 9 visible anchors, body overflow hidden/visible, Escape, backdrop, X, link navigation with auto-close — 11/11, no Tailwind v4 bug. The five-shot screenshot set is PIL-verified 5/5 (md5-unique; the login shot needs `cookies clear` + reload).
- **The corpus re-pin surface map (this wave's own)**: the status manifest (5140/1394/86/6620/session_610 + the P302 note), the runner expect-lines (three `5139`→`5140` sites), the poster (8 surfaces: P302 + the figures block + the prov + the foot-prov + the sprint tile + the stat-note + the badge tile + the meta description), AGENTS/PAD (header + Key Metrics + Total Passing + the expected-output banner), README (badge URL + suite rows), CLAUDE (Backend row), TESTING.md (count), DEPLOYMENT (expected line), the Hostinger skill (the p110 arithmetic row + the §11 manifest row + the end-state row — THREE rows this wave, the p213 pin set), the dev-sandbox header count + this notes block, the refresh summary (counts row + session-log row), the z-sandbox SKILL (the latest brief), the docker README totals, the API guide's P302 Addendum, CHANGELOG 3.124.0, the orchestration script 2.42.0, ledgersg_SKILL's project_state. The historical milestone blocks keep their OWN counts.

### P301 session notes (2026-12-25 — the mirror's arithmetic made honest wave, session 608)

- **NO schema rung this wave** (v1.2.101 holds on both live DBs; the census HOLDS 48/158) — every fix is check/test/script/doc level.
- **The environment SURVIVED the recycle this time** (PG17 + Redis both up at session start — the cheap posture, no recovery needed; the services kept their data and the venv/node_modules intact).
- **The owner's mirror-rebuild feedback landed as a repo-side DRIFT row (the wave's headline lesson)**: the owner's 2026-12-25 round (its 43F/3S observation at the P299 tree, all six classes J–O invocation-side, all fixed by the owner inside `docker/`) left the runner's backend expect-lines reverted to 5135 OFF the HEAD manifest — the p178 count-parity gate RED as the baseline's ONLY failure. The response shape: re-aim the COUNTS ONLY (the owner's `-u 65534` unprivileged pytest leg, `HOME=/tmp`, the nobody-owned ruff cache, and the image-side bakes stay untouched — never revert the owner's invocation repairs); the p178 doctrine (expect lines track the manifest) is the arbiter. When acting on mirror-rebuild feedback, separate the owner's invocation findings (theirs, already fixed) from the repo-side drift a round's commit can leave behind (ours, close it).
- **The isascii parse-guard lesson (the fresh-eyes F1)**: `str.isdigit()` accepts UNICODE digits — a superscript `'²'` passes the guard then crashes `int()`, and an Arabic-Indic `'١٠١'` parses numeric-equal. Any version/code parse that feeds `int()` rides the stamper's own canonical shape (`part.isascii() and part.isdigit()`); the crash lands OUTSIDE the SQL try/except that wraps only the query — a never-crash clause must cover the whole parse, not just the SQL.
- **The archive sweep's completeness lesson (the fresh-eyes F2)**: a tree-wide "ZERO residue" QA-gate claim is only as true as the sweep's FILE scope — the P300 wave redacted the 3 files the auditor named but left 5 placeholder shapes in 2 more `docs/archive/` files the report never named. The durable gate claim names the sweep's own scope honestly, or the sweep covers the whole tier (this wave's re-run answers ZERO for real).
- **The b3 prose-honesty lesson (the fresh-eyes F3)**: a comment that misdescribes WHICH invariant the pin discriminates (12-of-12 vs 4-of-12, the walk's anchor shape, the drill's actual RED row) is a latent-confusion generator for the next wave — the simulation that verified the pin's SUBSTANCE also corrected its PROSE. Comment-only fixes keep the behavior byte-identical (the file re-runs 9/9 unchanged).
- **The 68th consecutive mobile-nav proof** (the 11-point probe at 375×812 through a freshly minted pair — the register + verify-email ceremony with the quoted-printable `=3D` normalization; the login shot still needs `cookies clear` + reload). The five-shot screenshot set is PIL-verified 5/5 (md5-unique).
- **The corpus re-pin surface map (this wave's own)**: the status manifest (5139/1394/86/6619/session_608 + the P301 note), the runner expect-lines (p178's doctrine — the wave's own A1), the poster (P301 + 5137→5139 + the badge 6,619 ×4 + the stat-note 5,139 + both plan links + the meta description + the data-n tile), AGENTS/PAD (header status lines + Key Metrics + Total Passing rows), README (badge URL + the 6,619 prose), CLAUDE (Backend row), TESTING.md (count), DEPLOYMENT (expected line), the Hostinger skill (three end-state rows), the dev-sandbox header count, the refresh summary (counts row + session-log row), the z-sandbox SKILL (the two `**5139 / 1394 / 86**` rows + the two `the **P301** upstream brief` sentences), the API guide's P301 Addendum, CHANGELOG 3.123.0, the orchestration script 2.41.0. The historical milestone blocks keep their OWN counts.

### P300 session notes (2026-12-25 — the boot gate's own arithmetic wave, session 606)

- **NO schema rung this wave** (v1.2.101 holds on both live DBs; the census HOLDS 48/158) — every fix is check/test/script/doc level.
- **The recycle DROPPED the services this time** (unlike P299's persisted environment): PG17 and Redis were both down at session start — the recovery is cheap when the substrate survives: `pg_ctl start` (the data directory intact; a stale `postmaster.pid` removed first) + the Redis binary at `/home/z/redis/root/usr/bin/redis-server` re-daemonized; the venv and node_modules needed nothing. The one trap: an aborted `pg_ctl start` can leave a stale shared-memory complaint — a plain re-run starts clean.
- **The E111 lexical-max trap (the wave's headline lesson)**: `SELECT max(version)` on a VARCHAR column is the LEXICAL max — `'1.2.99' > '1.2.101'` as text. The P244 boot check false-fired "the ledger trails the file" on EVERY fully-runged volume since v1.2.100 landed, and NOTHING caught it for three waves — because its own a6 pin filtered `endswith("schema_rung_drift")`, a suffix the check's real id (`ledgersg.E111`) can never match: a TAUTOLOGY pin masking a real defect. Two lessons: (a) every version comparison rides the `_version_tuple` doctrine (the stamper's own shape), and (b) a pin that asserts an ABSENCE must match the real registered id — verify the filter can actually see the signal (delete-the-signal drill or a positive control).
- **The clock-vacuity lesson (b3)**: a clock-relative test that lands its fixture outside the current grid can produce an empty result set — an assertion loop over an empty list passes ANY implementation. The durable shape: an `assert missing` non-vacuity guard + a fixture landing on the CURRENT month's residue class mod 3 (the pre-fix walk's cursor grid then contains the current month — the 4-of-12 discrimination widened to 12-of-12, the removal drill proving it on an off-grid month).
- **The archive-tier secret sweep**: the P298 Wave E redaction covered the operational docs but never the `docs/archive/` historical tier — the auditor's `eyJ` pattern scan caught 9 literals across 3 files (including JWT-header VARIANTS like `eyJ0eXAiOi...` that an `eyJhbGciOi`-only grep misses). The sweep regex `eyJ[A-Za-z0-9_.-]{20,}` redacts the whole detection class; the tree-wide QA gate then answers zero for the archive tier.
- **The full-reload auth posture (this session's NEWER finding — amends the P299 note)**: the access token is in-memory, but the HttpOnly refresh cookie can SILENTLY RESTORE the session across a full page reload — the login screenshot needs `agent-browser cookies clear` + reload, not just the reload. The mobile-nav probe and authenticated captures otherwise work exactly as the P299 notes describe (client-side navigation carries the session).
- **The concurrent-run ratchet interference**: the warnings-ratchet's pytest census refuses to measure a partial collection when the full definitive pytest is already running against the same test DB ("the family set summary carries an errors count") — run the ratchet gates BEFORE or AFTER the big run, never during.
- **The 67th consecutive mobile-nav proof** (the 11-point probe at 375×812 through the real UI login — the probe's own minted pair via the register + verify-email ceremony; the console backend's quoted-printable `=3D` normalization applies to the verify link extraction). The five-shot screenshot set md5-verified unique (5/5).
- **The corpus re-pin surface map (this wave's own)**: the status manifest (5137/1394/86/6617/session_606 + the P300 note), the poster (P300 + 5135→5137 + the badge 6,617 + both plan links + the meta description), AGENTS/PAD (header status lines + Key Metrics + Total Passing rows + the expected-output comment), README (badge URL + standing gate + suites intro + Backend Suite row + expected-output + the 6,615 prose), CLAUDE (Backend row), TESTING.md (count), DEPLOYMENT (expected line), the Hostinger skill (the p110 arithmetic row + the two end-state rows), both docker lines (runner expect-lines + README totals + the refresh summary's counts row + session-log row + the P300 wave row), the dev-sandbox header count, the API guide's P300 Addendum, CHANGELOG 3.122.0, the orchestration script 2.40.0. The historical milestone blocks keep their OWN counts.

### P299 session notes (2026-12-25 — the prescribed grid's own disclosure wave, session 604)

- **NO schema rung this wave** (v1.2.101 holds on both live DBs; the census HOLDS 48/158) — every fix is service/test/script/doc level.
- **The environment PERSISTED across the recycle** (the first session that did NOT need the §8a rebuild: PG17 + Redis stayed up, both DBs loaded at 158 policies, the venv + node_modules intact) — only the dev servers needed restarting for the probe. The recovery cost dropped from the full §3→§15 walk to two daemonized starts.
- **The changeset self-audit is the highest-value input (the wave's lesson #1)**: the P298 wave's own docstring asserted "the org model does not carry" the IRAS assignment — a 30-second model grep disproves it (`gst_prescribed_offset_months`, P111). The discipline: every fresh-eyes subagent finding is PERSONALLY re-verified at source BEFORE planning (the three-channel mandate); the docstring that justifies a fix is a finding surface of its own.
- **The parity gate's test-runner fragility (the empirical finding)**: `make schema-parity` false-DRIFTed at census 50/158 after any pytest session — the `--reuse-db` runner creates Django's auth family (`core.auth_group` + `core.auth_group_permissions`, carrying `ledgersg_app` grants via ALTER DEFAULT PRIVILEGES) which the SQL-First file never owns in the app schemas. The durable scope: exclude the `auth_` family from the census AND every table-scoped dimension (the file's own object set, like-for-like). A gate that false-DRIFTs after every test session is a gate nobody trusts.
- **The demo env's full-reload auth posture (the screenshot lesson)**: the access token lives in memory — a FULL page reload (`agent-browser open`) drops to the login redirect; CLIENT-SIDE navigation (clicking the app's own links) carries the session. Capture the authenticated screenshots through the app's own sidebar/drawer links, never fresh opens. The e2e runner restarts its own backend the canonical way regardless.
- **The mypy tests ratchet catches new test files immediately** (+6 from an untyped `importlib` helper — the shape: `def _load_module() -> ModuleType` + the `spec is not None`/`spec.loader is not None` guards; the ratchet is 3428 and the count may never grow, so every new test file must be typed at birth).
- **The behavior-bound pin convention (the Wave B lesson)**: a source-count pin over a file that contains the same literal in its OWN comments is inflated (8 matches, 4 real + 4 comment — deleting every real attribute still passed). The durable pin binds the BEHAVIOR (the console-warning spy over the real dialog opens) or strips comments before counting. The removal drill (delete one attribute → both pins fail → restore) is the pin's own proof.
- **The 66th consecutive mobile-nav proof** (the 11-point probe at 375×812 through the demo login — same shape as P298). The five-shot screenshot set is md5-verified unique (5/5) — duplicate captures are the failure mode to check for (byte-identical files = the redirect/closed-drawer capture).
- **The corpus re-pin surface map (this wave's own)**: the status manifest, README (badge, standing gate, the suites intro, the Backend Suite row, the expected-output comment, the npm-test comment, the Frontend row, the Frontend Unit Tests row), AGENTS/PAD (the header status lines + the Key Metrics rows + the Total Passing row), CLAUDE (the Frontend + Backend rows), ledgersg_SKILL.md's project_state re-head, the poster's surfaces (P299 + 5135/1394/6615 + the plan links), both docker lines (the runner's expect lines + README totals + the z-summary refresh row), DEPLOYMENT's two expected lines, the API guide's P299 Addendum, CHANGELOG 3.121.0, the dev-sandbox header count, the Hostinger skill's p110 arithmetic + the two end-state rows, TESTING.md's count, the orchestration script 2.39.0. The historical milestone blocks keep their OWN counts.

### P298 session notes (2026-12-25 — the audit corpus's own convergence wave, session 602)

- **NO schema rung this wave** (v1.2.101 holds on both live DBs; the census HOLDS 48/158) — every fix is service/test/script/doc level.
- **The full-recycle rebuild walk (this session's own)**: the workspace was completely reset (repo gone, PG/Redis/venv/node_modules all gone — the P297-era notes' §8a-quater class). The recovery: re-clone at HEAD → `bash docs/setup_pg_z.sh` (the full initdb path — the data dir did NOT survive) → the §3 roles/both-databases/schema-load/census-verify walk → the §15 posture rider set on BOTH databases (the P199+P294 belt-and-braces shape) → Redis 7.2.5 rebuilt from source → the venv + npm + chromium-1208 reinstall → both dev servers → the substrate bootstrap + compactor (the demo login answered 200 on the first probe after it). The census read 48/158 on both databases at v1.2.101 fresh-boot, and `make schema-parity` (this wave's NEW mechanical gate) answers PARITY across all 11 catalog dimensions.
- **The daemonize-or-die lesson re-confirmed (the third recycle in a row)**: plain `&` background jobs die with the Bash tool's shell exit — npm install, the venv install, and the Redis build ALL needed the `nohup … & disown` shape (or a foreground run) to survive between tool calls. The marker-file pattern (`/tmp/env-<leg>.done`) is the only reliable progress probe.
- **The e2e runner's backend contract**: `npm run test:e2e:full` does NOT start the backend — it RESTARTS one it finds by the `manage.py runserver 127.0.0.1:8000` pgrep pattern (the corpus legs) and reads the email-token channel from `/tmp/backend.log`. Start the backend the canonical way FIRST (`python3 scripts/daemonize.py backend /tmp/backend.log apps/backend env .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload`), else the runner's substrate bootstrap dies "no verification token" and the whole lane aborts before any spec runs.
- **The quarterly missing-periods fix's test shape (the Wave B convention)**: pin the SPAN first (`period_start → period_end` covers exactly step months — a quarter is 89–92 days), the non-Jan registration anchor (a 2026-02-01 registrant's first period is Feb→Apr, never the 1/4/7/10 calendar anchor), the in-progress exclusion (`period_end < today` — honestly applied to BOTH frequencies), and the bulk query shape. The existing MONTHLY pins (g4/g6) stay green UNCHANGED — the disclosure's monthly rows only lose the in-progress month (the same defect-(a) class).
- **The importlib + `from __future__` anchor trap (the Wave C patcher lesson)**: mechanically inserting `import os`/`import shutil` into a script whose first import is `from __future__ import annotations` MUST land AFTER the future import (a `SyntaxError` otherwise) — and a source-level test (`test_extraction_guard_family_p260`) loads these scripts through `exec_module`, so the syntax break surfaces as a test failure first. The `_resolve_psql` chain also needs `from pathlib import Path` at MODULE level (four scripts imported it only inside a function).
- **The monkeypatch-target re-aim (the shared-gate delegation lesson)**: when an inline gate becomes a delegation to a shared module, the behavioral tests' `monkeypatch.setattr(mod, "subprocess", …)` stops intercepting (the shared module's own subprocess import routes the calls). The re-aim: pre-import the shared module under its CANONICAL sys.modules name, monkeypatch ITS subprocess, and call through the wrapper — the behavior is proven through the same entry point. The STAMPER tests in the same files keep their own `mod` target (the stamper never delegated).
- **The 65th consecutive mobile-nav proof** (the 11-point probe at 375×812 through the demo login: `transition-[transform,translate,visibility]` in the DOM, rect.x=0 open / -256 closed, the computed `transition-property: transform, translate, visibility`, 9 anchors, body locked, Escape, backdrop, X, link navigation with auto-close — all live through agent-browser). The capture origin doctrine (P291) holds: `http://localhost:3000`, never 127.0.0.1.
- **The corpus re-pin surface map (this wave's own)**: the status manifest, README (badge, standing gate, the suites intro, the Backend Suite row, the expected-output comment, the npm-test comment), AGENTS/PAD (the header status line — the npm-audit arm joins the line), CLAUDE (the Frontend + Backend rows), ledgersg_SKILL.md's project_state re-head, the poster's 8 surfaces (P298 + 5124/1393/6603 + the plan links), both docker lines (the runner's expect lines + README + the z-summary refresh), DEPLOYMENT §7's expected line + the quick-path re-validation annotation + the make schema-parity step, the API guide's P298 Addendum, CHANGELOG 3.120.0, the dev-sandbox header count. The historical milestone blocks keep their OWN counts.

## P340 addendum (2027-01-01, session 685) — the audit-register closure wave's own notes

- The four install legs again: `docs/setup_pg_z.sh` first (foreground, ~1 min), then `setup_leg_redis.sh`, `setup_leg_venv.sh`, `setup_leg_web.sh` as three PARALLEL background tasks. On this sandbox a leg started with `nohup … &` inside a shell call that returns is reaped with that shell — the logs freeze at their first line and `ps` shows nothing; relaunch through the tool's background mode and poll (`import django`, the `redis-server` binary, `node_modules/.bin/vitest`).
- The demo substrate reads the email-verification token from `E2E_BACKEND_LOG` (default `/tmp/backend.log`); point it at the runserver's log before running `scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000`.
- The fixed live-audit harness runs against ANY stack: `LEDGERSG_API_BASE=http://127.0.0.1:8000 python3 -I apps/web/audit_live_api.py`. On a local stack the published-runner-key row is recorded, not asserted; expect the two InvoiceNow coverage rows to FAIL until the cohort evaluator lands (registered).
- The P150 privileged-enrolment gate means the demo Owner (factor-less, inside its 14-day window) passes every step-up seam — the full e2e suite needs no MFA ceremony. A test that enrols a SECOND factor on the same user fences the first session (the P184 rule) — mint a fresh lineage with `generate_tokens` instead.
- Django 6.0 detail: `transaction.non_atomic_requests` sets `_non_atomic_requests` (db aliases) on the callable returned by `as_view()`; a structural pin must read that attribute.

## P341 addendum (2027-01-01, session 687) — the date-rollover wave's own notes

- **The run date is now a test concern.** Six backend test files were pinned to a 2026 `AS_OF` while the code read the real clock; they freeze the clock at the pin (`patch.object(timezone, "localdate"/"now", …)`) so they hold on any future run date. Any new date-sensitive test should pin the clock the same way rather than relying on the fixture dating.
- **Seed a second canonical book with a fresh identity.** The bootstrap's token step needs a registration email; the standing identity is handled by the login-first path, but a fresh identity is the way to get a clean world for a full e2e run without resetting the database: `E2E_DEMO_EMAIL=demo.<wave>@ledgersg.sg E2E_DEMO_PASSWORD=… E2E_DEMO_UEN=<free UEN> E2E_BACKEND_LOG=<runserver log> bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000`, then pass the same `E2E_DEMO_*` values to `npx playwright test` and to the two audit harnesses.
- **A freshly seeded book in its first year has no ended November and (in January) no ended month**, so `f5-statutory-notes.spec.ts` and the P150 payment-evidence row of `reports.spec.ts` skip with an explicit reason; from February (the reports row) and once a prior fiscal year exists (the F5 row) they run.
- `pickDemoOrg(orgs, token)` (`apps/web/e2e/creds.ts`) selects the token's `default_org_id` — never `results[0]`, which can be a deactivated synthetic org from an earlier run (`403 organisation_inactive`).
- The mypy tests ratchet is shrink-only at 3425: a new helper with a `-> None`-less signature costs two errors. Annotate context-manager helpers as `-> AbstractContextManager[None]` (the name imported under `TYPE_CHECKING`), and inner generators as `-> Iterator[None]`.

## P342 addendum (2027-01-01, session 689) — the reset-path closure wave's own notes

- **The reset is a venv-python command**: `apps/backend/.venv/bin/python scripts/reset_substrate.py --full` — the GC leg imports Django through `sys.executable`, so the system python dies at `ModuleNotFoundError: No module named 'django'`.
- **The demo-org resolution skips soft-deleted orgs** (the compactor's `resolve_org` and the reset's VERIFY): a demo account whose DEFAULT membership points at a deactivated probe org (pre-P341 harness-cleanup damage) used to make the whole reset compact a dead book. Heal the damage once with `set-default-org` on a live org (or the ORM flip), then the reset holds.
- **The compactor collects GST returns** — everything but the canonical bootstrap F5 (the fixed `2026-01-01` MONTHLY row). Without it, every run's quiet-month returns accumulate and the next run's `POST /gst/returns/` answers the calm no-op `Created 0 return periods`.
- **e2e fodder must carry the `e2e`/`E2E` prefix** (line descriptions `e2e …`, contacts `E2E …`) or the compactor's signature net cannot collect it — the P108/P109/PDPA specs joined the convention in P342. The anonymisation journey's `Anonymised …` output is caught by the net directly (a service-minted name no spec can prefix).
- **The e2e suite needs `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` on EVERY direct `npx playwright test` invocation** — the hardcoded fallback was retired in P99/L-04; a run without them fails every authenticated row with a fast creds.ts throw.

## P343 addendum (2027-01-01, session 691) — the actor-seam and dependents wave's own notes

- **The membership services' `actor` is keyword-only and required** — any script or shell that calls `invite_member` / `revoke_membership` / `change_member_role` must pass `actor=` explicitly (`actor=None` for the system-action shape). Omission is a `TypeError` by design.
- **The compactor's stray-return deletion handles FILED residue**: the F8 retained-asset rows (a third PROTECT dependent), the append-only settlement ledger and the FILED-return statutory guard are each cleared inside surgical in-transaction trigger disables — the census row in `tests/scripts/test_compactor_protect_dependents_p343.py` fails if a fourth PROTECT FK into `core.GSTReturn` ever appears without a clearing line, so a new rung that adds one fails loudly at test time, not as a mid-reset `ProtectedError`.
- **Adding a PROTECT FK to a demo-book model?** Add its clearing line to the compactor's phase (4) in the same commit — the census row will remind you.

## P344 addendum (2027-01-01, session 693) — the probe-completion and hardening wave's own notes

- **The browser probe runs against the local stack** (the third of the owner's three test scripts): `LEDGERSG_WEB_BASE=http://localhost:3000 LEDGERSG_API_HOST=127.0.0.1 E2E_DEMO_EMAIL=… E2E_DEMO_PASSWORD=… node apps/web/audit-browser-probe.mjs` — 8/8 checks, zero page errors; its `responses` array carries the journey's API calls (the loopback names are the same stack; only `/api/` paths are captured). The four `auth/me/` 401s are the expected pre-login/post-logout session probes — NOT failures.
- **The scripts-tree lint gate (`make lint-scripts`) runs against your mid-wave edits too** — an import placed mid-comment-block inside `scripts/compact_demo_substrate.py` was caught by it in-suite this wave. Run `ruff check scripts/` before the suite if you touch that tree.

## P345 addendum (2027-01-01, session 695) — the full-matrix verification wave's own notes

- **Run the vitest suite directly with `npx vitest run` from `apps/web`** — the current major has RETIRED the
  `--reporter=basic` flag (it answers "Failed to load custom Reporter from basic"); the default reporter is the
  correct invocation. 195 files / 1565 rows, ~5 minutes.
- **The full matrix on one session:** pytest (the backend venv, the PG binaries on PATH) · vitest · the e2e loop
  (run, then `reset_substrate.py --full`) · both Python harnesses (no concurrent e2e) · the browser probe. The
  corpus pins every figure — running them all live is the baseline the registered rulings stand on.

## P346 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 697)

- **PostgreSQL:** `PG_BASE=/tmp/pg17 bash docs/setup_pg_z.sh` provisions 17.12 rootless; the pip wheel `pgserver` bundles PostgreSQL 16 WITHOUT `pg_trgm`, which the schema needs (`CREATE EXTENSION pg_trgm`, line 120) — use the script, not the wheel.
- **The app role needs LOGIN:** the schema provisions `ledgersg_app` as NOLOGIN. Besides the dev-parity password, run `ALTER ROLE ledgersg_app LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';` as `postgres` — otherwise the 19 real-PostgreSQL drill families (p64/p65/p134/p160/p174/p177) fail with `role "ledgersg_app" is not permitted to log in`.
- **The gate knobs that make the suite zero-skip here:** export `SECRET_KEY` (any non-published value), `DB_NAME=test_ledgersg_dev DB_USER=ledgersg DB_PASSWORD=ledgersg_secret_to_change DB_HOST=127.0.0.1 DJANGO_SETTINGS_MODULE=config.settings.testing`, `PG_BIN=<prefix>/root/usr/lib/postgresql/17/bin/psql`, `PGPASSWORD=ledgersg_secret_to_change`, `REDIS_URL` and `TEST_REDIS_URL=redis://localhost:6379/1`. `redis-cli` is not built by `setup_leg_redis.sh` (only `redis-server`); the suite does not need it.
- **A lone-surrogate test body:** DRF's in-process JSON renderer cannot encode a lone UTF-16 surrogate (`ensure_ascii=False`); a test that must send one pre-encodes the body with `json.dumps` (the `\ud800` escape a real client sends) and posts it with `content_type="application/json"` — `tests/security/test_lone_surrogate_totp_p346.py` is the pattern.
- **The corpus re-pin walk:** bump `scripts/status_manifest.json`, then let the gates name every surface (`test_no_status_corpus_drift_p84`, `test_corpus_pins_p233/p234/p235`, `test_z_sandbox_count_parity_p178`, `test_unpinned_surface_truth_p213`, `test_pad_metric_truth_p159`, `test_audit_index_truth_p327`) — this wave they reached the Hostinger skill's `+ this 1 =` arithmetic row, the dev-sandbox skill header, the API guide's matrix line, AGENTS.md's badge cell and the poster's six figures.

## P347 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 699)

- **A backgrounded `nohup … &` from the tool shell dies with the shell** — the full-suite run must use the runner's own backgrounding (the first P347 attempt wrote a 0-byte log and vanished; the proper background task ran 734 s to completion).
- **The vitest coverage ratchet must be RUN to be honest**: the hooks tier had slipped below its pinned 79 floor at HEAD (78.36 statements) — unobserved because no wave had executed `vitest run --coverage` since the tier slipped. Run it every wave that touches `src/`.
- **Vitest hides console output of passing tests**: to see `act()` warnings or stderr, run `node_modules/.bin/vitest run <path> --disable-console-intercept` — the flag must come AFTER the path filter or it swallows the path and runs the whole suite.
- **`tests/security/test_csp_enforced_p97.py` purges every `config.settings*` module from `sys.modules`** (its boot-gate mechanism) — any test that imports a settings-sibling module at module level binds the evicted object; resolve such classes at CALL time (the P347 reporter gate's `_masking_filter()` helper is the pattern).
- **The register→verify flow for a local scratch user**: register via `POST /api/v1/auth/register/` (needs `full_name`), then grep the daemonized backend log (`/tmp/backend.log`) for `verify-email?token=([A-Za-z0-9_-]{20,})` — the log body is quoted-printable (decode `=3D`), the endpoint is `POST /api/v1/auth/verify-email/confirm/` with `{email, token}` (the bare `/verify-email/` is the RESEND endpoint). A fresh org is created via `POST /api/v1/organisations/` after login; the invoice form's tax select stays disabled until the org is GST-registered (`PATCH /api/v1/{org}/settings/` with `gst_registered: true` + `gst_reg_number` + `gst_reg_date`).
- **The local build's mobile-nav dialog carries `aria-label="Navigation"`** while the deployed mirror's build says "Main navigation" — a label drift between the mirror's deployed build and HEAD; match either in probes (`/navigation/i`).
- **The corpus re-pin at P347 moved 18 surfaces** — the count sweep (6084→6110, 1554→1565, 94→96, 7732→7771 in both plain and comma forms), the README badge's PERCENT-ENCODED form (`e2e%2094`), the Hostinger skill's `+ this 1 =` summand (6083→6101), the z-sandbox skill's §0.1 target sentence, the web `.env.example` e2e header, and the README's E2E table row + exec-block line. Let the corpus gates enumerate: they named every one.

## P348 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 701)

- **A list pins instances; a walk pins the class.** The 12-31_2 report named eight FK-action sites and the P347 gate pinned those eight — the whole-tree sweep (every first-party model FK vs the live `pg_constraint` catalog) found two more (`AccountSubType.account_type`, `BankTransaction.bank_account`). When remediating a named-list finding, walk the class: `tests/security/test_fk_action_tree_parity_p348.py` is the pattern.
- **PostgreSQL `confdeltype` 'r' is SQL `RESTRICT`** — Django's `RESTRICT`, not `PROTECT` (PROTECT is ORM-only; it has no SQL equivalent). A quiet map bug in a gate can survive indefinitely when no row exercises the branch — the P347 file's map did exactly that.
- **The org-scoped composite FK family**: later rungs DROP base single-column FKs and replace them with `(org_id, <col>)` composites (e.g. `settlement_allocation`'s linked_* at `database_schema.sql:10353-10365`). A column can therefore be composite-ONLY — any constraint walker must split base (conkey=1) from composite (conkey>1), or it will report false "no constraint" findings.
- **The mirror's web tier throttles browser logins after heavy probe days** — the API answers 200 via curl while UI journeys time out at /login. Space the browser probes across the day, or verify API-side when only the data matters.
- **`docker/z-dev-sandbox-verify.env`'s `EXPECT_RUNG` is now pinned to the schema header** (`tests/security/test_z_sandbox_verify_rung_parity_p348.py`) — the next rung landing must move that env file with it (the corpus-truth doctrine, extended to the owner's verify family).

## P349 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 703)

- **PG can die between waves on a surviving sandbox** — the first test run answers `connection refused`; the data dir survives, so `pg_ctl -D /tmp/pg17/data start` recovers it in place (verify the census — `SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')` = 50 — before running anything).
- **The IRAS e-Tax Guide PDFs render as images for the vision-less reader** — download and extract the text layer (`pypdf`) instead of fetching the page; the revision history at the PDF's tail is the authoritative effective-date source (the F5 box renumbering: the 30 Sep 2022 edition's item (xvii), effective the 1 Jan 2023 filing periods).
- **The forced-reset arm is the template for any "revoke rather than rotate" guard** (`auth_service.py`'s rotation): check the already-fetched user row, `refresh.blacklist()` with the AttributeError/TokenError guards, `logger.warning`, the typed refusal — the P349 `account_inactive` arm is a copy of it.
- **`SoftwareAuthenticator` + `begin_login`/`finish_assertion` + `_challenge_of`** (the `test_passkey_totp_precedence_p336.py` harness) is the house driver for any passkey-finish-lane test — a registered passkey, a begun login, `assertion_response(challenge, sign_count=1)`.

## P350 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 705)

- **A BRE `?` is a LITERAL question mark** — a survey grep written `grep "6,?110"` matches NOTHING (the intended "6110 or 6,110" needs `grep -E "6,?110"`). P350's first count sweep silently missed every count-only surface this way (AGENTS' own Key-Metrics tables, the Total-Passing rows, DEPLOYMENT's two rows, the TESTING.md tail, the docker README/runner figures, the poster's meta/tile/stat-note, the Hostinger skill's two figure rows); the corpus battery named every straggler. Use `-E` for any pattern with a metacharacter, and let the battery arbitrate.
- **An aborted mid-file patch script leaves a partial state** — grep for the wave's markers (`grep -n "P350\|_gate_mint_pepper"`) to see exactly which edits landed before re-applying the remainder; anchor re-applications on strings unique to the surviving text (e.g. the `verify_password_with_lockout(` call with its message), never on the anchors the aborted pass already consumed. One abort left the `_gate_mint_pepper()` CALL without its helper — NameError, 6 failed — recovered by reading what landed and re-applying only the missing edits.
- **`mfa_service.regenerate_recovery_codes(user, *, sid=None)` is keyword-only** — no password argument (the step-up window replaces it). A test must stamp BOTH session keys (`mfa_step_up_sid` + `mfa_step_up_scope="recovery_codes"`) and pass the SAME `sid=` — a NULL sid always refuses fail-closed (the `require_step_up` window check needs the non-None pair with scope coverage).
- **Recovery-code digest assertions compare as a SET, never an ordered zip** — the rows' UUID primary keys do not preserve insertion order across the mint's bulk create; `{_recovery_digest(c) for c in codes} == set(rows.values_list("code_hash", flat=True))` is the correct shape.
- **The verify-email token appears TWICE in the daemon log** — the plain-text body line (one line, unwrapped, grep `verify-email?token=`) and the quoted-printable HTML line (soft-broken MID-TOKEN; decoding it alone yields a truncated token and `token_not_found`). Take the plain line.
- **On the reports route the mobile-nav trigger is UNMOUNTED, not `display:none`** — the desktop-band check must treat "absent" as the passing answer (the P349 evidence's own `triggerDisplay: "absent"` detail); `scripts/mobile-nav-audit.js` is the session-29-era probe and now dies on a strict-mode violation (the dialog grew its own Close button beside the flipped trigger label) — rebuild the standing 12-check probe from the prior wave's evidence JSON instead.
- **The suite-vs-re-pin timing artifact scales with the surface count** — P350 edited many corpus surfaces while the suite ran, so TEN rows failed (the 3 standing environment rows + 7 timing artifacts) where P349 saw one; the post-re-pin corpus battery (100/100) is the authoritative resolution, as always.

## P351 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 707)

- **Audit your OWN deliverables, not just the register** — the standing instruction's "audit the recent waves' changes" found the contained backend stack's MFA enrolment fail-closed (a P336/D4 gap, invisible to every gate because the boot gates are rows-present windows and the suite runs under the testing profile where the keys are optional). Walk the DEPLOYMENT PROFILE of anything you ship: the testing profile's green says nothing about the service profile's runtime.
- **A Fernet key minted in bash must KEEP its padding** — `head -c 32 /dev/urandom | base64 | tr -d '\n' | tr '+/' '-_'` (44 chars incl. the trailing `=`); stripping `=+/` like the other secrets produces a string `Fernet()` REJECTS. The pepper mint (48 chars, `=+/` stripped) is the SECRET_KEY recipe and fine.
- **Pin the recipe AS WRITTEN, quotes included** — a source-pin regex for `echo "VAR=$(…)"` must include the double quote (`echo "{var}=`); the unquoted form never matches the shell file. And extract + EXECUTE the recipe from the file (never a re-typed copy) for behavioural rows.
- **A correction note must not re-quote the dead claim** — a docstring fixed to say "the earlier single-factor justification was wrong" trips a source gate pinning the claim's ABSENCE if the note quotes it verbatim. State the correction, don't repeat the falsehood.
- **Test-file path constants**: `parents[2]` from `apps/backend/tests/security/` lands on `apps/backend` (`parents[3]` is `apps`). Verify with the failure message before assuming — a wrong path fails as FileNotFoundError, which reads like a RED defect but is a harness bug.

## P352 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 709)

- **Characterization (freeze) pins are GREEN-on-arrival by design** — the Mode-D contract: a pending-ruling freeze gate pins the CURRENT state (with the failure message naming the deliberate flip the ruling would make), so the ruling wave's first act is re-aiming the pin, never accidental drift. Distinguish it from a defect gate in the plan (write "characterization pins — GREEN on arrival is the intended shape").
- **The repo root from a tests/security file's BACKEND constant** (`parents[2]` = `apps/backend`) is `BACKEND.parents[1]` — `BACKEND.parent` is `apps/`, and a `docs/` path built off it fails as a missing file (reads like a RED defect, is a harness bug). The p84 gate's own derivation is `parents[4]` from the test file.
- **A fix note in a delegated audit names the SITE IT READ — walk the class before writing the blast radius**: GSTA-02's fix note named the compute branch; a grep for the same split found the LPA annual branch (`return_service.py:4300`) — the second site an option-(b) change must move in-step. The baseline names both.

## P353 addendum — the fresh-sandbox facts this wave established (2027-01-02, session 711)

- **A source pin must match the SOURCE's line-wrapping, not the logical phrase** — `compute_de_minimis`'s docstring wraps "never an\nauto-claim" mid-phrase; pinning the joined phrase fails. Pin the two stable fragments separately, or normalize whitespace before matching.
- **A clumsy mid-edit leaves orphaned argument blocks** — replacing an `assertIn(...)` call but leaving its message block produces a SyntaxError at collection, not a test failure. When an edit swaps a call's shape, replace the WHOLE call including trailing arguments; the collection error names the first orphaned line.
