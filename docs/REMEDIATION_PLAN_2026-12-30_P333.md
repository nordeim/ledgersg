# REMEDIATION_PLAN_2026-12-30 P333 — the P330–P332 diffs under fresh eyes + the un-dispositioned report-4 rows (session 671 — plan validated, waves A–G executed, gates re-established)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (act only on
outcome/results feedback); Django 6.1 the standing skip; z_sandbox
dev/demo warnings ignored BY DESIGN (do not change the z_sandbox dev env
settings); `skills/` excluded from code checking, testing, compilation.

**Register sources, re-validated 2026-12-30 against the P332 tree
(`432659a3`):**
- two INDEPENDENT fresh-eyes reviews of the P330–P332 diff (`0c2fe255..HEAD`):
  the backend half (gst apportionment, InvoiceNow coverage, MFA/auth,
  production denylists, schema rungs v1.2.107/108, the drill) and the
  web/ops half (amend step-up lane, login error mapping, decimal gate,
  mobile navigation, the recovery artefacts, the shell/Docker scripts);
- report 4 (`2026-12-29_4.md`) §5.2 rows that P330–P332 never dispositioned
  (the GST low rows) and the MFA lifecycle rows (r4 L-06, L-03);
- the environment rebuilt from the repo's own scripts (see §4).

## §0 Validation ledger

| Row | Claim | Validated at source | Disposition |
|---|---|---|---|
| BE M-1 | `create_return_periods` has no enclosing atomic block; a refusal at period N commits periods 1..N−1 (409/400 answered, rows stay); the `common/views.py` typed wrapper also drops `details` the API guide documents | `return_service.py:964-1286` raises at 1192/1269/1277; `common/views.py:46-75`; `API_CLI_Usage_Guide.md:6829-6831` | **Wave A1** |
| BE M-2 | `_allocate` keeps zero allocations → a 0.00 leg → `journal_service` refuses the line → the whole GL adjustment is skipped (`posting_refused`) → GL 1600 diverges from filed Box 7 (the H-02 class) | `apportionment_service.py:106-142, 407-433`; `journal_service.py:413-414`; replicated: `allocate(10.00, {supplies: 500.00, bank: 0.07})` → `bank: 0.00` | **Wave A2** |
| BE L-1 | `_direct_pool_composition` matches `document_type LIKE 'PURCHASE%'` (includes PURCHASE_ORDER) while the compute and `_pool_composition` use the three posting purchase types | `apportionment_service.py:170` vs `:87`, `calculation_service.py:292-299` | **Wave A3** |
| WEB M-1/L-1 | `useAmendGSTReturn` skips ANY coded error (`error.code` truthy) while the first-submit handler covers only the two MFA codes → every other typed refusal (e.g. `f7_correction_window_expired`, 403/404/429/500) is silent; the retry's catch-all double-toasts code-less errors | `use-reports.ts:682`; `reports-client.tsx:1961-1983`, `:325-336` | **Wave B** |
| WEB L-2 | login page maps `mfa_state_changed` to "Invalid email or password" | `login/page.tsx:151-175`; `mfa_service.py:922-927` | **Wave C1** |
| r4 L-03 | SameSite-only refresh/login CSRF posture | the forced-logout member does NOT reproduce (the 400 `missing_token` path sets no cookie deletion; Lax withholds the cookie on cross-site POST); the login-CSRF shape remains (a cross-site form POST can set the attacker's session cookie) | **Wave C2** (cross-site guard) |
| BE M-3 | E097/E098 denylists compare raw strings; a whitespace-padded published Fernet key passes (`Fernet` accepts trailing `\n`, `\r`, space); the two literals published in `testing.py:34,37` are absent | `production.py:82-86, 459-471, 599-611`; measured | **Wave D** |
| BE L-2 (r4 L-07) | `POST /gst/returns/{id}/` on FILED/AMENDED answers an untyped 400 while the guide documents a typed 409 (`API_CLI_Usage_Guide.md:1757`); `ImmutabilityError` is raised nowhere | `return_service.py:1358-1363`; `common/exceptions.py:96-102` | **Wave E1** |
| BE L-3 (r4 L-10) | an F7 past `filing_due_date` (not yet tombstoned) can still be computed/reviewed while filing refuses `f7_request_expired` | `return_service.py:1308-1370` vs `:2368-2410` | **Wave E2** |
| BE L-4 | coverage pagination order `("deadline", "document_ref")` is not unique across directions | `coverage_service.py:1801-1821` | **Wave F1** (Reasoned) |
| BE L-6 | the drill's never-trail check passes silently when the header or tail applier regex misses | `populated_upgrade_parity.py:199-237` | **Wave G3** |
| OPS M-2/L-3/L-4 | recovery script: a missing/unreadable live dev database fails the parity gate (the disaster case); a timeout or non-`Abort` exception leaves the api container stopped; the runbook prescribes `set -euo pipefail` for an interactive session | `z_sandbox_pg_complete_database_recovery.py:344-346, 111-152, 631-635`; runbook step 0 | **Wave G1/G2** |
| INFO | the P331 probe anchor `RECOVERY_CODE_USED')` holds only while the word is the last whitelist member | `02-test-db.sh:440`, `check_docker_health.py:424`, `database_schema.sql:6146` | **Wave G4** |
| INFO | legacy rows with a NULL `computed_boxes_snapshot` never fire the below-direct reduction (`no_apportioned_figure`); audit default privileges still grant `SELECT, INSERT` on FUTURE `audit` tables (`database_schema.sql:5265-5266`) | `apportionment_service.py:249-268, 315-317` | REGISTERED (rung candidate v1.2.109: `ALTER DEFAULT PRIVILEGES`; legacy-row backfill design) |
| INFO | pre-P330 coverage rows on FILED periods keep the old classification/amounts until an amendment rebuilds them | `coverage_service.py:983-1010` | REGISTERED (a one-off rebuild command — tax-owner call) |
| INFO | decimal gate ceiling is 64 expansion digits (a RangeError guard, not the NUMERIC(19,4) domain); mobile shell: sticky header paints the drawer's top 64px, `h-screen` vs `h-dvh` | `decimal-gate.ts`; `components/layout/shell.tsx` | cosmetic — registered |

Checked and clean by the reviewers: the P330 below-direct reduction
(signs, the F7 cycle, idempotency, rounding, savepoints), the reverse-charge
exclusion and `_eligible_net_amount`, the windowed default read (no N+1),
the passkey ladder reset, the `RECOVERY_CODE_USED` emission (fail-open on its
own savepoint, whitelist complete), the reload guard, rung v1.2.108, the
twin-source extraction guards, the recovery order + name rewrite, the shell
scripts' changed lines, the step-up retry tests (callbacks inside `act()`).

## §1 The validated register → waves (execution order)

- **A (MEDIUM, GST ledger integrity):** A1 wrap the period loop in
  `transaction.atomic()` and carry `e.details` through the typed wrapper;
  RED: `periods=3` with an overlap at slot 3 → 409 and ZERO rows. A2
  `_allocate` returns only legs with a cent share > 0 (the remainder still
  sums to the total); RED: the tiny-share account posts. A3 the direct pool
  uses the three posting purchase types.
- **B (MEDIUM, web amend lane):** the hook skips only `mfa_step_up_required`
  + `mfa_enrolment_required` (the pay-hook pattern); the retry drops the
  catch-all; RED: a typed non-MFA refusal toasts once on first submit.
- **C (LOW/MEDIUM, auth):** C1 the login page handles `mfa_state_changed`
  with the backend message (+ vitest). C2 a same-site guard on the
  cookie-bearing auth endpoints (login, refresh, register, logout): a
  browser `Sec-Fetch-Site: cross-site` request answers a typed 403
  `cross_site_request_refused`; header-less API clients are unaffected;
  same-site split-host topologies (the mirror) are unaffected.
- **D (MEDIUM, production key custody):** E097/E098/E100 compare DECODED key
  bytes after `strip()`; add the testing-profile literals; RED: a padded
  published key refuses to boot.
- **E (LOW, API contract):** E1 generate on FILED/AMENDED raises
  `ImmutabilityError(code="return_filed_immutable")` → 409 as documented
  (re-pin any test asserting 400). E2 `generate_f5` and `review_return`
  refuse a date-expired F7 with `f7_request_expired`.
- **F (LOW):** F1 a unique coverage ordering key.
- **G (LOW, ops robustness):** G1 the recovery script tolerates a missing
  live database (skip parity with a logged line; census + policies remain)
  and converts timeouts/any exception into FAIL + `Abort`; the cutover aborts
  name `docker start z_sandbox_api`. G2 the runbook carries the
  on-abort restart note. G3 `resolve_chain` exits 2 when either regex
  misses. G4 the P331 probes anchor on the quoted whitelist member.
- **H (docs/Docker, owner-requested):** DEPLOYMENT.md fresh-host walk-through
  from `git clone`; API guide addendum for the P333 contracts; poster version
  cells; the dev-sandbox skill (this environment: PG 17.12 rootless, the
  app-role dev-parity password step, repo-local `LOG_DIR`); the backend
  contained-stack Docker files and the z-sandbox mirror files (PG 17) —
  edited by a background engineer in session 671, UNVERIFIED without a
  Docker daemon until the owner runs them on the mirror.

## §2 Done in session 671

- Environment rebuilt with the repo scripts: PostgreSQL 17.12 rootless
  (`docs/setup_pg_z.sh`), Redis 7.2.5 from source, the backend venv
  (Django 6.0.11), web deps + chromium-1208; roles `ledgersg` /
  `ledgersg_app`, both databases loaded from the schema (48 objects / 158
  policies, rung v1.2.108), framework migrate, demo substrate, both dev
  servers. The steps the scripts do not perform are recorded in the
  dev-sandbox skill §3a (the app-role dev-parity password; `LOG_DIR`
  through the daemon's environment; `PG_BIN` for the drill rows; the
  gates run one at a time; the web app opened as `localhost:3000`).
- Waves A–G executed with TDD (RED measured, then GREEN): A1
  `test_return_period_create_atomic_p333.py`, A2
  `test_apportionment_zero_leg_p333.py`, A3 (same file), B
  `amend-refusal-feedback-p333.test.tsx` (7), C1
  `login-mfa-state-changed-p333.test.tsx` (3), C2
  `test_same_site_auth_guard_p333.py` (52), D
  `test_production_key_custody_whitespace_p333.py` (79), E1
  `test_filed_immutable_typed_409_p333.py` (six existing pins re-aimed
  to `ImmutabilityError`), E2 `test_f7_date_expired_seams_p333.py`, F1
  `test_coverage_pagination_order_p333.py`, G1/G2
  `test_recovery_artefacts_p330.py` + `test_restore_runbook_trap_p333.py`,
  G3 `test_populated_drill_chain_p325.py`, G4
  `test_docker_audit_word_anchor_p333.py`.
- Wave H (docs/Docker): DEPLOYMENT.md's fresh-host walk-through from
  `git clone`; the API guide's P333 addendum (3.119.0); the poster cells;
  the dev-sandbox skill §3a; the backend contained-stack files
  (`docker-compose.yml`, `backend_api_service_docker.sh` 2.52.0 with
  `onboard` / `seed` / `test` / `health`, `02-test-db.sh`,
  `check_docker_health.py`, README, TESTING); the z-sandbox family under
  `docker/` (compose comments only — the dev/demo settings are
  untouched; README, SKILL, `run_z_sandbox_tests.sh`,
  `env_settings_explained.md`, the refresh summary). **Verified
  statically only** — this sandbox has no Docker daemon; the owner runs
  them on the mirror.
- Mobile navigation: the live audit passes 17/17 at 375/800/1280 including
  the Tailwind v4 trap sweep; `e2e/mobile-nav-ci.spec.ts` 4/4; the compiled
  CSS carries `transition-property: transform, translate, visibility` and
  the `@property --tw-translate-y` initial value — **no Tailwind v4 defect**.
- `apps/web/playwright.config.ts`: a default `mobile-nav` project (Pixel 5)
  owns the mobile-nav specs and the desktop project ignores them — the
  default run stays at 86 tests (75 + 11) while the drawer is exercised
  from a phone context on every run.
- `.env.example`: the sweep reports zero drift (47 code-read variables, 48
  template keys) — no change required; the template already matches the
  codebase and is tracked.
- Screenshots: `apps/web/scripts/p333_screenshots.ts` captured
  `docs/screenshots/p333_{login,dashboard,invoices,reports_f5,settings}_desktop.png`,
  `p333_mobile_dashboard.png`, `p333_mobile_nav_open.png`.

## §3 Standing rows (unchanged unless re-classified above)

C-01 / C-02 / H-01 (owner-side, the intentional dev-demo posture); H-03
proper and report 5's H-05 (tax-owner ruling); H-06's broader GL
reconciliation (accounting-owner design); r4 L-02 (re-auth lockout
counting), L-04 (`service` profile boot gates — a posture decision for the
backend-Docker family), L-05 (per-user step-up window), L-06's
enrolment-expiry / recovery-regeneration members (regeneration needs an
audit vocabulary word → a schema rung); r4 S-2 / S-3; M-03 branch
protection; the Cloudflare beacon; pillow; the v1.2.89 history replay; the
hooks-tier coverage pin never lowered; L-5 rejected.

## §4 Execution status and gates

Waves A–G are executed and green; the Docker edits are statically
verified only. Gates on the final tree — pytest **5627/0/0 (the zero-skip suite — with `PGPASSWORD` exported the two real-PG drill rows run; without it the same suite measures 5625 passed + those 2 skipped)**,
vitest **1485/1485 (183 files)**, tsc **0**, eslint **0**, ruff ×3
**0**, the mypy ratchets **0/0 (product) + 3428/3428 (tests)**, the
atomic-error lint clean, e2e **86** through the canonical runner
(`npm run test:e2e:full`, 75 chromium + 11 mobile-nav), the mobile-nav
live audit **17/17**, the env sweep zero drift.

The attempt-measure, honestly recorded: the first full pytest run
measured 5617 + 8 — five the outbox dispatch tests reading stray
`core.email_outbox` rows left in the persistent test database while
pytest and the e2e runner overlapped (environment residue, cleaned; the
gates now run one at a time), one the P313 drill row exiting 2 because
`psql` was not on `PATH` (`PG_BIN` exported per the dev-sandbox skill),
two documentation pins (the audit index re-pin line, the z-sandbox
summary's session pointer), plus the audit-index test's own per-wave
pin. The re-runs that followed: 5626 + 1 (that per-wave pin, re-aimed),
5625 + the 2 drill rows skipped (no `PGPASSWORD`), 5626 + 1 after the
zero-skip re-pin (the dev-sandbox skill header still reading the
earlier figure), then **5627 / 0 / 0** on the finished tree.

