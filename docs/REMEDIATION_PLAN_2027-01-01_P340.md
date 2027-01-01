# REMEDIATION PLAN — 2027-01-01 — P340 (session 685)

## §0 Validation ledger (what was claimed vs what the tree shows)

Baseline: HEAD `806aedee` (2027-01-01). Since the prior review HEAD `b5116870` only skills/docs landed (`git diff --stat b5116870..HEAD -- apps/ scripts/ docker/` is empty), so the two prior reconciliations hold verbatim: set A (`2026-12-31_2`, `2026-12-31_1`, `2026-12-30_1`) and set B (`2026-12-30_2/_3/_4`, `2026-12-29_5` — the file the repo now carries as `Independent_Code_Review_Audit_Report_2027-01-01_1.md`). Every row below was re-read at source before planning.

### Dispositioned by instruction (not remediated)
- The z-mirror dev/demo posture rows — `DEBUG=True`, the published dev signing key, `Secure`-less refresh cookie, `/admin/` on the mirror, the 60/min login throttle, the demo credentials in docs (C-01/C-03/H-01/H-02 across the four latest reports; DEP-01…06 of 12-31_1): the mirror is an intentional dev/demo environment. The production profile's gates (key denylist, proxy-trust, cookie flags) exist at `production.py:96-135`. The z-mirror rebuild is owner-side.
- Django 6.1 upgrade — skipped by instruction.

### Validated code defects → this wave (fix test-first)
| # | Row | Source evidence | Wave |
|---|---|---|---|
| V1 | C-02 (12-31_2, 12-30_1): the health 503 handler is unreachable under `ATOMIC_REQUESTS=True` — Django's per-request `atomic()` wrapper fails on `BEGIN` before the view's `try` runs | `config/urls.py:89` (no `non_atomic_requests`); `config/settings/base.py:271`; the tenant middleware already exempts the path (`common/middleware/tenant_context.py:282`) | A1 |
| V2 | MFA-02 (auth review): member invite and revoke carry no step-up gate although the contract lists "role grants" | `membership_service.py:196`, `:328` vs the gated `:405` | A3 |
| V3 | MFA-04 (auth review): payment create (no allocations) and void carry no step-up gate although the contract lists "payments" | `payment_service.py:150`, `:232`, `:427` vs the gated `:634` | A4 |
| V4 | M-01 (12-31_2): `select_for_update()` precedes its `atomic()` block in two MFA seams — held only by the ambient request transaction; a non-request caller raises `TransactionManagementError` | `mfa_service.py:772→:828`, `:987→:996` | A2 |
| V5 | HAR-01 (own live run): `audit_live_api.py` picks the first listed fiscal period, which on the mirror is still open, so its file/F7 legs never execute — turned out to be half a product defect (V7) | `apps/web/audit_live_api.py:171-179` | A5 |
| V7 | NEW (found by the fixed harness, verified locally): `_create_first_fiscal_year` starts every non-calendar year in the CURRENT calendar year, so a December/June/April `fy_start_month` created on an earlier month seeds a future-only year and nothing covers today ("No open fiscal period found") | `apps/core/services/organisation_service.py:288-305` | A6 |
| V6 | R-2 (set A): `test_health_error_hygiene.py` patches `cursor` with the connection already open, so V1's failure path had no test | `tests/integration/test_health_error_hygiene.py` | A1 |

### Registered (not this wave — carried forward with the reason)
- The v1.2.110 rung family: the SQL twin due date (`database_schema.sql:2520`) and RC filter (`:2918-2925`); the three L-02 residuals (`:5271` grant before the `:14338` revoke, `:3751-3755`, `:7736-7738`); the `FOR ROLE`-less `ALTER DEFAULT PRIVILEGES` (`:14338`).
- Tax/accounting-owner rulings: GST-01 (sole-filer review), GST-02, GST-03, GST-09/10, H-03/H-04/H-05 (form version / SCTP / InvoiceNow cohort), H-06 (apportionment exception at filing: fail-closed vs the statutory deadline), GST-05/06/07/08, the F7-owed indicator.
- Design-registered: MFA-05 (password validators), MFA-07 (passkey user-verification), MFA-09 (API-client header channel), MFA-11 (boot gates outside `manage.py`), MFA-13, MFA-03, L-01 (CSP beacon), L-03 (safe-area), `SCHEMA_BUILD_VERSION` rebuild, parity baseline v1.2.102.
- Environment-bound: a live boot of the Docker stacks (no daemon here); the z-mirror rebuild.

## §1 Waves (execution order)
- **Wave A — code, TDD.** A1 V1+V6 (`@non_atomic_requests` + a real DB-down RED test); A2 V4 (the lock read inside its own `atomic()`; a structural pin); A3 V2 (`actor_sid` plumbing + `require_step_up(scope="role_grants")` on invite/revoke; RED 403 for a factor-holding window-less actor); A4 V3 (`actor_sid` plumbing + `require_step_up(scope="payments")` on create/void); A5 V5 (closed-period pick + `LEDGERSG_API_BASE`); A6 V7 (the year that contains today).
- **Wave B — gates.** Full pytest on the final tree; vitest; tsc; eslint; ruff (both gates); mypy ratchets; the atomic-error lint; `npm audit`; the env-example sweep; Playwright full incl. the mobile-nav project (the Tailwind v4 standing proof); the corpus pins.
- **Wave C — docs + corpus re-pin.** Manifest, CHANGELOG, AGENTS/PAD, ledgersg_SKILL, CLAUDE, API guide addendum, poster, DEPLOYMENT (P340 re-walk + SMTP/AgentMail note), the dev-sandbox skill, README Docker note, this plan, `session_685.md`, `worklog.md`, `docs/screenshots/p340_*`.
- **Wave D — Docker (static).** `bash -n`, YAML parse, `py_compile`, the health checker's `--self-test`; the backend contained-stack files and the z-sandbox family re-validated; the documented boot command recorded for the owner.
- **Wave E — delivery.** One logical commit group per wave, `main` only, pushed through the SSH wrapper.

## §2 Execution status and gates (close-out)

| Item | Status | Evidence |
|---|---|---|
| A1 V1 + V6 | DONE (test-first; RED observed for BOTH openers — the handler wrapper's savepoint, then the audit middleware's atomic) | `tests/security/test_health_atomic_requests_p340.py` 2 rows; the middleware family 12/12 |
| A2 V4 | DONE (RED = `TransactionManagementError` on both seams under real autocommit) | `tests/security/test_mfa_lock_outside_atomic_p340.py` 3 rows |
| A3 V2 | DONE (RED = 201 on invite, 204 on revoke) | `tests/security/test_step_up_contract_completion_p340.py` 3 rows |
| A4 V3 | DONE (RED = ungated create/void) | the same file, 2 rows |
| A5 V5 | DONE | the harness runs to completion locally: 42 PASS / 2 FAIL of 44 (the two coverage rows registered) |
| A6 V7 | DONE (RED = `FY2027-2028` starting 2027-12-01 for a December year created in January) | `tests/core/test_first_fiscal_year_covers_today_p340.py` 6 rows; the fiscal/organisation families 22/22 |
| Mobile navigation | DONE — works, no Tailwind v4 bug | compiled transition `transform, translate, visibility`; `translate: 0px; visibility: visible`; scroll lock; Escape closes; 11 screenshots `docs/screenshots/p340_*`; the Playwright `mobile-nav` project rides in the full e2e run |
| Docker (static) | DONE | `bash -n` ×5, YAML ×2 (the z-sandbox 4 services; the backend stack 5), `py_compile`, the health checker `--self-test` PASS — no live boot (no daemon) |
| The corpus re-pin | DONE | manifest P340/session_685 — backend 6055 (+16), web 1554, e2e 94, badge 7703; CHANGELOG 3.161.0; AGENTS/PAD 3.161.0; ledgersg_SKILL 2.111.0; CLAUDE 2.222.0; API guide 3.126.0; the count cells in 14 surfaces |
| The full gates on the final tree | PARTIAL — the static gates, ratchets, corpus family and web gates green; the complete backend and e2e runs carry the pre-existing 2027-01-01 date-rollover failures (5 backend rows, ~30 e2e specs pinned to `2026-` literals) and 2 environment-bound drill rows | ruff ×2 · mypy 0/0 + 3425/3425 · corpus 204 · vitest 1554/1554 · tsc 0 · eslint 0 · npm audit 0 · backend full run 15 failed / 6027 passed (pre close-out fixes; 9 of the 15 fixed in-wave) · e2e 61 / 30 / 1 |

### Registered (not this wave — carried forward)
**First item of the next wave — the 2027-01-01 date-rollover class (pre-existing):** five backend rows and roughly thirty e2e specs pin hard-coded 2026 dates and fail on any 2027 clock (`test_p223_audit_followups`, `test_apportionment_lanes_p312`, `test_rc_ovr_regime_p203`, `test_turnover_monitor_p155`/`_p182`, `test_dashboard_sibling_parity_p256`; the specs' `2026-${month}-01` period creation). Derive the dates from the clock.
The v1.2.110 rung family; the tax/accounting-owner rulings (GST-01/02/03/05/06/07/08/09/10, H-03/H-04/H-05/H-06, the F7-owed indicator, the InvoiceNow cohort evaluator); the design-registered MFA rows (05/07/09/11/13, MFA-03) and L-01/L-03; the two live-harness coverage rows; a live boot of both Docker stacks; the z-mirror rebuild and Django 6.1 (by instruction).
