# REMEDIATION PLAN 2027-01-01 — P341: the date-rollover wave

> **Session 687 · wave P341 · 2027-01-01 · the third plan in this family** (after `REMEDIATION_PLAN_2026-12-31_P339.md` and `REMEDIATION_PLAN_2027-01-01_P340.md`).
> **Method:** every fix RED first; every claim carries a label — **Verified** (observed on this stack, this session), **Reasoned** (inferred from code or doctrine), **Assumed**, **Unverifiable** (not reachable from this sandbox).
> **Standing instructions honoured:** the z-mirror rebuild and the Django 6.1 upgrade are out of scope; the dev/demo posture rows of the z-sandbox are not changed; all commits on `main`; `skills/` excluded from checks.

## 1. What this wave set out to do

The P340 plan (`REMEDIATION_PLAN_2027-01-01_P340.md`) closed five validated product rows and registered the rest. Its close-out ToDo asked the next wave to (a) re-validate the register on the tree, (b) prove the remediated estate **from a clean state** — the full Playwright suite and the two audit harnesses on a freshly seeded book, and (c) keep the corpus honest. The suite ran on 2027-01-01 — the first day of a new year — which turned (b) into a finding of its own: rows that had silently depended on the run date.

## 2. The validation ledger (the register re-validated at source)

| # | Row (source) | P340 status | P341 re-validation | P341 action |
|---|---|---|---|---|
| 1 | Health `503` under `ATOMIC_REQUESTS` (2026-12-31_2 C-02) | Fixed (2 rows) | **Verified** — `tests/security/test_health_atomic_requests_p340.py` GREEN in the full run | none |
| 2 | Step-up contract on member invite/revoke, payment create/void (MFA-02/04) | Fixed (5 rows) | **Verified** GREEN | none |
| 3 | MFA row locks outside a request transaction (M-01) | Fixed (3 rows) | **Verified** GREEN | none |
| 4 | First fiscal year covers today (NEW, P340) | Fixed (6 rows) | **Verified** GREEN — and observed live: the fresh book created today seeded FY2027 containing 2027-01-01 | none |
| 5 | Live-audit harness filing legs (HAR-01) | Fixed | **Verified** locally 42 PASS / 2 FAIL of 44 | the two coverage FAILs stay registered (cohort ruling) |
| 6 | v1.2.110 rung family (SQL twin due date, RC filter, three L-02 residuals, `FOR ROLE`-less default-privileges revoke) | Registered | **Reasoned** — unchanged; a schema rung needs the owner's release decision | registered |
| 7 | Tax/accounting-owner rulings (GST-01…10, H-03…06, the F7-owed indicator, the InvoiceNow cohort evaluator) | Registered | **Reasoned** — unchanged; product rulings, not code defects | registered |
| 8 | Design-registered MFA rows (05/07/09/11/13, MFA-03) | Registered | **Reasoned** — unchanged | registered |
| 9 | z-sandbox dev/demo posture (DEBUG, published runner key, demo credentials) | Out of scope by instruction | **Verified** unchanged (no edit to the z_sandbox settings) | none |
| 10 | Django 6.1 upgrade | Out of scope by instruction | — | none |
| 11 | z-mirror demo account fenced by the Task-1 probe's enrolment | Open (operator-side) | **Unverifiable** from this sandbox (the mirror was not reached this session) | stays open — operator removes the device row |

No new product defect was confirmed this wave. The finds below are in the test, e2e and harness estate, and in the substrate tooling.

## 3. Waves

### Wave A — the backend suite's date-rollover rows (DONE, Verified)
Six files failed on 2027-01-01 and are now clock-relative:

- `tests/gst/test_turnover_monitor_p155.py`, `tests/gst/test_turnover_monitor_statutory_p182.py`, `tests/gst/test_rc_ovr_regime_p203.py` — the status **views** evaluate at the real clock while the fixtures are pinned to a 2026 `AS_OF`; the completed-calendar-year basis (`as_of.year - 1`) moved to 2026 on New Year and every expectation flipped. The view reads now run under a clock frozen at the pin (`_clock_at(AS_OF)` patches `timezone.localdate` and `timezone.now`). p203's RC endpoint read — the second half of the endpoint test — had escaped the first shim and is wrapped too.
- `tests/core/test_p223_audit_followups.py` — an IGDS approval dated a literal `2027-01-01` "tomorrow"; now `timezone.localdate() + 1 day`.
- `tests/reporting/test_dashboard_sibling_parity_p256.py` — a `day=15` shim on `localdate` broke a day-2 row; the four `DashboardService` calls are frozen instead.
- `tests/gst/test_apportionment_lanes_p312.py` — the early-filing lane opened only TODAY's period; on the 1st of a month yesterday lies in a period the helper never opens ("No open fiscal period found for date 2026-12-31"). `_open_period_for(org, day)` (the P324 idiom, date-parameterised) opens both.

The diffs are minimal on purpose: the first pass had `ruff format`-ed four whole files (≈700 lines of noise); they were rebuilt from `HEAD` with only the intended edits (≈30–44 lines each).

### Wave B — the e2e suite from a freshly seeded book (DONE, Verified)
- **The run.** On the accumulated-state database 22 of 94 rows failed. Nineteen were estate defects: twelve specs (24 sites) selected `organisations.results[0]` — after earlier runs that is a deactivated synthetic org, refused with `403 organisation_inactive`. `apps/web/e2e/creds.ts` now carries `pickDemoOrg(orgs, token)` (the token's `default_org_id`, then the "Demo Organisation" name, then the first row). `reports.spec.ts` carried a literal `2026` and `banking.spec.ts` a literal statement date; both derive the date now.
- **The clean run.** A fresh identity (`demo.p341@ledgersg.sg`, UEN `202612346M`) bootstrapped the canonical world; the full suite answered **91 passed / 2 failed / 1 skipped (6.4 min)**. The two failures shared one root: `f5-statutory-notes.spec.ts` files into October/November of the book's FIRST fiscal year (on a book seeded this year, still open) and the P150 payment-evidence row of `reports.spec.ts` files into months 02–06 of the run year (ended only from July). Both now select a period that has actually ENDED and skip with an explicit reason when none exists; the re-run of the two files: 2 passed / 2 skipped. **The honest clean-world figure is therefore 91 passed / 3 skipped / 0 failed** (the full run's 91/2/1 plus the two rows re-run to skips; a second full run was not repeated).
- **The mobile navigation (the owner's concern).** Works; no Tailwind CSS v4 bug. Evidence (`docs/screenshots/p341_screens_evidence.json`): the trigger is found, body scroll locks (`overflow: hidden`), the compiled open-panel transition is `transform, translate, visibility 0.3s` with `translate: 0px` and `visibility: visible`, Escape closes it. Eleven screenshots `docs/screenshots/p341_*`, zero page errors.

### Wave C — the substrate tooling (DONE, Verified)
- **`scripts/bootstrap_demo_substrate_session40.sh` is idempotent for the standing identity.** RED first: `tests/security/test_substrate_bootstrap_idempotent_p341.py` drives the REAL script through `bash` against a stub API — the pre-fix script answered the two live failure messages verbatim ("no verification token … register + resend both silent"; "the verification confirm was rejected twice"). The fix: a successful login (the P197 verified-gated ceremony) is the proof; the token ceremony is skipped.
- **`scripts/gc_probe_orgs.py`** removed probe organisations without their statutory-evidence rows (`ProtectedError` on `UENClaim`); it now deletes the reminder-delivery, break-glass, breach, consent and UEN-claim rows first. **Verified** live — the reset's GC completes.
- **Registered:** `reset_substrate.py --full` still reports an emptied canonical world at VERIFY (the compactor removes the demo organisation's documents) — the recovery is a fresh-identity bootstrap (DEPLOYMENT.md P341 note), not a longer fix this wave.

### Wave D — the live-audit harnesses (DONE, Verified locally)
- `apps/web/audit_zero_filing.py` — the P341 `_original_default` helper read the login envelope one level too shallow (`KeyError: 'access'`); it now receives the `tokens` object. Local run: every row PASS, cleanup `default_restored: true`.
- `apps/web/audit_live_api.py` — the same helper fix; local run 42 PASS / 2 FAIL of 44 (the two InvoiceNow coverage rows — registered).
- All three scripts (`audit_live_api.py`, `audit_zero_filing.py`, `audit-browser-probe.mjs`) are target-configurable (`LEDGERSG_API_BASE`, `LEDGERSG_WEB_BASE`, `LEDGERSG_API_HOST`, `E2E_DEMO_EMAIL`, `E2E_DEMO_PASSWORD`) and are **retained**.
- **Unverifiable from this sandbox:** the z-mirror and the alternate Hostinger demo (`velvety-olivedrab-narwhal-24.hostingersite.com`) — the Hostinger host resolves IPv6-only here and the mirror was not reached this session.

### Wave E — the corpus (DONE)
The manifest P341 / `session_687`: backend 6055 → **6057** (+2), web unit 1554 (+0), e2e 94 (+0), badge 7703 → **7705**; schema v1.2.109 HOLDS (no rung, no schema-file edit); CHANGELOG 3.162.0; AGENTS/PAD 3.162.0; ledgersg_SKILL 2.112.0; CLAUDE 2.223.0; the API guide 3.127.0 (P341 addendum); AUDIT_INDEX 99 reports (none landed), re-pinned to P341. Docker files: no live boot possible (no daemon); static checks (YAML, `bash -n`, `py_compile`) and `tests/check_docker_health.py --self-test` PASS.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Freeze the clock on the six date-dependent backend test files | DONE (Wave A) |
| 2 | `pickDemoOrg` on the 24 e2e org-selection sites; date literals in `reports`/`banking` specs | DONE (Wave B) |
| 3 | The two filing specs select an ENDED period / skip honestly on a first-year book | DONE (Wave B) |
| 4 | Full Playwright run on a freshly seeded book; figures recorded honestly | DONE — 91 / 3 / 0 (derived, see Wave B) |
| 5 | The substrate bootstrap idempotent for the standing identity (RED first) | DONE (Wave C, 2 rows) |
| 6 | The GC's `ProtectedError` on statutory-evidence rows | DONE (Wave C) |
| 7 | Both Python harnesses run locally with no concurrent e2e | DONE (Wave D) |
| 8 | Screenshots `docs/screenshots/p341_*` + mobile-nav evidence | DONE (11 PNGs + JSON) |
| 9 | Static gates: ruff ×2, mypy ratchets (3425 / 0), atomic lint, env sweep, tsc, eslint | DONE — all green |
| 10 | Corpus re-pin + docs (CHANGELOG, AGENTS/PAD, skill versions, API guide, DEPLOYMENT, dev-sandbox skill, AUDIT_INDEX, worklog, `session_687`) | DONE |
| 11 | Commit on `main` + push via the SSH wrapper | DONE (see the session log) |
| 12 | The reset path's VERIFY on an emptied canonical world | REGISTERED — recovery is the fresh-identity bootstrap |
| 13 | The InvoiceNow cohort evaluator (the two harness coverage FAILs) | REGISTERED (owner ruling) |
| 14 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | REGISTERED (unchanged) |
| 15 | The z-mirror demo account lock (the Task-1 probe's enrolment) | OPEN — operator-side |
| 16 | The z-mirror rebuild; Django 6.1 | OUT OF SCOPE (by instruction) |
| 17 | Two red rows at HEAD in `test_recovery_artefacts_p330.py` (abort-vs-skip parity doctrine after `f7942b8f`) | REGISTERED — owner ruling |

## 5. Gates recorded this wave

- pytest: **6057 collected — 6055 pass, 2 fail** (`PGPASSWORD=… .venv/bin/pytest -q -p no:cacheprovider`, 8m45s). The two reds are **pre-existing at HEAD**: `tests/security/test_recovery_artefacts_p330.py` (`test_f2c_a_failed_verification_never_reaches_the_live_drop`, `test_g1a_a_missing_live_database_skips_parity_and_still_verifies`) — **Verified** untouched this wave and deterministic with and without the PG binaries on `PATH`; **Reasoned** cause: the owner's post-P340 commit `f7942b8f` changed `docs/z_sandbox_pg_complete_database_recovery.py` (the parity step now SKIPS on an unreadable dump section — the P333 robustness rule — where the P330 row expects an Abort). Which doctrine wins (abort vs skip) is the owner's call — registered, row 17.
- ruff `check .` and the `E501,I001,W,N` pass: clean. mypy: product 0/0, tests 3425/3425 (shrink-only, unchanged). `atomic_error_lint_p159.py --check`: 47 modules clean. `env_example_sweep.py`: zero drift.
- Web: `tsc --noEmit` clean; eslint clean on the touched specs.
- e2e (fresh book): 91 passed / 3 skipped / 0 failed of 94.
- Harnesses: zero-filing all PASS; live-API 42/44.
