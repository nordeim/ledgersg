# LedgerSG — Comprehensive Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-19 (UTC) |
| **Operating Mode** | **Mode C — Independent Audit / Review + Executed Validation** (no application source, schema, test, or canonical demo data was modified) |
| **Audited Repository / HEAD** | `https://github.com/nordeim/ledgersg.git` @ `25f32ca5` (post-P262; `ee164b29` z-sandbox deploy) |
| **Live Public Targets** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) |
| **Live Build Observed** | `build_sha`: `"82f5c378"` (P262 container build), `version`: `"1.0.0"`, `status`: `"healthy"`, `database`: `"connected"` |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.87** (`12,678` lines, `692,896` bytes; documented census `48` domain objects / `157` policies) |
| **Prior Reports Audited** | `docs/Independent_Code_Review_Audit_Report_2026-12-19_1.md` through `_7.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit` (native CLI fallback protocol), `frontend-ui-testing-journey` (`skills/skills-catalog.md`) |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory filing, or mandatory InvoiceNow reliance.** **CONDITIONAL GO for contained synthetic demonstration** once the newly identified P256/P257 integration regressions (`AUDIT-H01`, `AUDIT-H02`) and open InvoiceNow gaps (`AUDIT-H03`) are remediated. |
| **Schema Verdict** | **No schema regression identified (`v1.2.81` → `v1.2.87`, Verified at source); fresh PG16/17 execution Unverifiable locally** (sandbox lacks PostgreSQL 16/17 binaries and Docker daemon). |

> **Evidence & Confidence Key (per Section 13):**
> - **Verified** — directly executed and observed in this audit (`git` history/diffs, static SQL/code scans, `apps/web` `npm ci` + `tsc` + `eslint` + `npm audit` + `vitest`, and live HTTP/API E2E scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`).
> - **Reasoned** — traced directly through current source code (`25f32ca5`) without dynamic local execution of that exact branch.
> - **Assumed** — explicit stated premise.
> - **Unverifiable** — sandbox lacked Python 3.12+, PostgreSQL 16/17, Docker daemon, and headless Chromium (so backend `pytest`, `ruff`, `mypy`, `pip-audit`, `rls_smoke`, PG17 fresh-load/held-volume upgrade, and interactive browser DOM automation could not be executed locally).
>
> *Security hygiene: no password, JWT, refresh token, cookie secret, or private key material is reproduced in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs | Summary |
|---|---:|---|---|
| **Critical** | 2 | **AUDIT-C01**, **AUDIT-C02** | *(Dev-posture — ignored by owner for sprint work, retained as hard production blocker)* Live JWTs validate via offline HMAC against the repo-published `Z_SANDBOX_SECRET_KEY` fallback (`Verified` live); public API exposes Django `DEBUG` HTML URLconf on unmatched paths, `/admin/login/` (`200`), plain HTTP `200` without HTTPS redirect, and non-`Secure` cookies (`Verified` live). |
| **High** | 4 | **AUDIT-H01**, **AUDIT-H02**, **AUDIT-H03**, **AUDIT-H04** | **(H01 NEW)** `GSTReturnSettlementView.get` omits all 6 P245/P256 cash-reconciliation fields (`cash_state`, `reconciled_cash`, `cash_shortfall`, etc.) and all `linked_*` allocation fields that `SettlementDialog` expects (`Verified` live); **(H02 NEW REGRESSION)** P257's `_supply_type` misclassifies every pure Zero-Rated (`ZR`) document as `EXEMPT` (`Verified` live); **(H03 PARTIAL)** InvoiceNow `file_return` never updates coverage deadlines, pre-filing falls back to `doc.due_date` (`Verified` live), and `PeppolSettingsSerializer` cannot configure AP URL/key/`legalEntityId` (`Verified` live); **(H04 DEV-POSTURE)** Shared published Owner credential without MFA and Next.js dev bundle (`unsafe-eval` CSP, dev markers) on public hosts (`Verified` live). |
| **Medium** | 6 | **AUDIT-M01** … **AUDIT-M06** | **(M01 NEW)** `record_allocation` `IntegrityError` race fallback runs outside a savepoint inside `transaction.atomic()`, risking `25P02` `InternalError` 500 in PostgreSQL (`Reasoned`); **(M02 NEW)** `auth_service.refresh_access_token` `else` branch closes `transaction.atomic()` before `SessionRevoke` query (`Reasoned`); **(M03 PARTIAL)** `GET /peppol/invoice-now-coverage/?return_id=not-a-uuid` returns HTTP `500` and evidence-less `submitted_at` reports `SUBMITTED` (`Verified` live); **(M04 PARTIAL)** Settlement service lacks `bank_transaction` currency check, `.select_related`, and journal cash-leg validation, while SQL trigger permits re-pointing `linked_*` (`Reasoned`); **(M05 PARTIAL)** `mfa_service.step_up` still omits `_replay_refused` skipped-window exception (`Reasoned`); **(M06 PARTIAL)** `apply_p253_rung.py` retains sandbox `PG_BIN` fallback + `DO NOTHING` seed, and P258 composite FKs lack a standalone `apply_p258_rung.py` (`Reasoned`). |
| **Low / Info** | 4 | **AUDIT-L01**, **AUDIT-L02**, **AUDIT-I01**, **AUDIT-I02** | **(L01)** `GET /api/v1/organisations/` returns soft-deleted (`is_active=False`) orgs (`Verified` live); **(L02)** `apps/web` Vitest stderr logs `act(...)` / `DialogTitle` warnings despite 1,343 passes (`Verified`); **(I01)** `FILED` is local preparation only (no myTax/C5/accredited AP sandbox proof); **(I02)** Local sandbox verification boundaries (Python 3.11.2, no PG16/17, no Docker, no Chromium). |

### 1.2 Key Takeaways

1. **P256–P262 Closed Several High-Severity Bugs from Reports `_1.._7` — Verified Live on `82f5c378`:**
   - **`LSG19-H02` (`session_revoke` FORCE RLS bypass on `/auth/refresh/`):** **CLOSED.** P256 added transaction-local `set_config('app.current_user_id', ...)` before the `SessionRevoke` lookup. Live two-session logout testing confirmed that a sibling refresh token (`R2`) from a logged-out `sid` now fails closed with `401 refresh_revoked`, while Session 2 (`S2`) survives `200 OK`.
   - **`LSG19-H01` (`link-cash/` 100% HTTP 500):** **CLOSED.** P256 removed the redundant `uuid.UUID(...)` re-wrap and added `return_id` scoping. Live testing confirmed `POST .../link-cash/` returns `200 OK` and a wrong `return_id` returns `404`.
   - **`LSG19-M01` (Dashboard MTD & threshold turnover credit-note / `OVERDUE` parity):** **CLOSED.** Live testing confirmed `revenue_mtd`, `revenue_ytd`, and `current_turnover` now agree (`SGD 800.00`).
   - **`LSG19-M03` (`unlock_member_account` silent audit):** **CLOSED at source.** `_emit_account_audit` now forwards `critical=critical` and re-raises on failure.
   - **P258–P260 Migration Runner & Composite FKs:** P258 added org-scoped composite FKs `(org_id, linked_*)` on `gst.settlement_allocation`, `pg_get_functiondef` parity checking in `apply_p249_rung.py`, and numeric ordered-history gating in `_stamp_schema_rung.py`. P259/P260 added `_extraction_guard.py` and re-fenced `p241`/`p243`/`p245`/`p249`.
2. **However, Service-Only Testing and Mocked Frontend Tests Masked Two High-Severity Integration Bugs:**
   - **`AUDIT-H01`:** Although `GSTReturnService.get_settlement_position()` computes `reconciled_cash`, `cash_shortfall`, and `cash_state` (P256), **`GSTReturnSettlementView.get` (`apps/gst/views.py:704-722`) never serializes them** (nor `linked_payment_id` on allocation rows). Both `test_settlement_cash_truth_p256.py` (service-only) and `settlement-dialog.test.tsx` (mocked API) missed the gap.
   - **`AUDIT-H02`:** P257's `_supply_type` (`coverage_service.py:147-157`) checks `if rate and rate > 0:` inside `is_gst_charged`, leaving `ZR` (`is_gst_charged=True, rate=0`) with `exempt_all=True`, so **every Zero-Rated (`ZR`) invoice is misclassified as `EXEMPT`** in the InvoiceNow coverage ledger (`Verified` live on `INV-00002`).

---

## 2. Architecture, Container Topology & Documentation Audit

Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `scripts/status_manifest.json`, `CHANGELOG.md`, and the containerization/tunnel documents (`docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`):

- **Container & Tunnel Setup:** `docker/docker-compose-z-dev-sandbox.yml` runs 4 services (`db` `postgres:17-trixie`, `redis`, `api` running `config.settings.development` as `ledgersg_app` with `FORCE RLS`, and `web` running `next dev`). Cloudflare Tunnel exposes `https://ledgersg.jesspete.shop/` (`:3000`) and `https://ledgersg-api.jesspete.shop/` (`:8000`) with runtime knobs (`Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN`, `Z_SANDBOX_TRUSTED_PROXIES`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA=82f5c378`, `Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`).
- **Live Sync Verification:** Live `/health/` and `/api/v1/health/` both report `build_sha: "82f5c378"` (P262), matching `docker/README.md` and `docker/z_sandbox_last_refresh_summary.md` (`ee164b29`).
- **Test Role Disparity (Process Note):** `docker/run_z_sandbox_tests.sh` runs backend `pytest` as superuser `DB_USER=ledgersg`, whereas the running API container serves as `ledgersg_app` under `FORCE ROW LEVEL SECURITY`. While `rls_smoke` covers core tenant isolation, auth/refresh/view routes should also run over HTTP as `ledgersg_app`.
- **Frontend Gates Executed Locally (`apps/web` at `25f32ca5`):**
  - `npm ci --no-audit --no-fund`: **611 packages installed (Exit 0, Verified)**.
  - `npm run typecheck` (`tsc --noEmit`): **0 errors (Exit 0, Verified)**.
  - `npm run lint` (`eslint`): **0 errors, 0 warnings (Exit 0, Verified)**.
  - `npm audit --omit=dev` & `npm audit`: **0 vulnerabilities (Exit 0, Verified)**.
  - `npx vitest run --silent`: **165 test files / 1,343 tests passed** in 336.03s (**Verified**).

---

## 3. Database Schema Audit (`apps/backend/database_schema.sql`, `v1.2.81` → `v1.2.87`)

### 3.1 Recent Commits & Diff Inspection (`52341b49..25f32ca5`)

| Commit | Wave / Rung | Changes to `apps/backend/database_schema.sql` | Regression Verdict |
|---|---|---|---|
| `26f592d0` | P243 (`v1.2.82`) | Added `core.app_user.token_version`, `gst.settlement_allocation.request_hash`, `gst.uq_settlement_allocation_reverses`, `core.release_expired_uen_claims()` (`FOR UPDATE SKIP LOCKED` + `status='PENDING'`), and deferred trigger `journal.enforce_min_two_lines()`. | **Clean — No regression.** |
| `b47f3a60` / `a7b6060f` | P244 (`v1.2.83`) | Added `core.schema_rung_history` migration ledger (`UNIQUE (version)`, RLS enabled, write revoked from `ledgersg_app`, `SELECT USING (true)`). | **Clean — No regression.** |
| `716076a1` / `2e5a634a` | P245 (`v1.2.84`) | Added `linked_payment_id`, `linked_bank_transaction_id`, `linked_journal_entry_id`, `linked_at`, `linked_by`, `chk_settlement_cash_one_evidence`, 3 reuse partial unique indexes, and `enforce_allocation_append_only()` cash carve-out. | **Clean — No regression.** |
| `fcc551e7` | P249 (`v1.2.85`) | Added `gst.invoicenow_coverage_document`, updated-at trigger, `ENABLE`/`FORCE RLS` + 3 org policies (no DELETE), audit trigger, and `audit.append_event` whitelist entry. | **Clean at DDL level.** |
| `30151273` | P251 (`v1.2.86`) | Added `core.session_revoke` (`UNIQUE (user_id, sid)`), `ENABLE`/`FORCE RLS` + 3 user-scoped policies, audit trigger, and `REVOKE DELETE`. | **Clean at DDL level.** |
| `63732e56` | P252 | Updated comments on `request_hash` (`409` → `400`). | **Clean — Docs only.** |
| `cff58f38` | P253 (`v1.2.87`) | Added `core.totp_device.skipped_window_start TIMESTAMPTZ` + `'1.2.87'` fresh-boot seed. | **Clean — No regression.** |
| `3d94c228` | P258 | Added org-scoped composite FKs on `gst.settlement_allocation` (`(org_id, linked_payment_id)` → `banking.payment(org_id, id)`, `(org_id, linked_bank_transaction_id)` → `banking.bank_transaction(org_id, id)`, `(org_id, linked_journal_entry_id)` → `journal.entry(org_id, id)`). | **Clean — Closes cross-tenant DB evidence gap.** |
| `ece7fdeb` / `f9053dc8` | P259 / P260 | Relocated `chk_settlement_cash_one_evidence` and §P258 composite-FK block outside §P243/§P245 marker spans + trimmed blank lines; updated §P243 adjacency comment. | **Clean — Block relocation only.** |

### 3.2 Static Schema Invariants Executed at HEAD (`25f32ca5`)

- **Size & Banners:** `12,678` lines, `692,896` bytes; top banner (`Version: 1.2.87`) and footer banner (`LedgerSG v1.2.87 — PostgreSQL 16+`) match (**Verified**).
- **Removed Lines Since `52341b49` (`v1.2.81`):** Aside from P259/P260's blank-line cleanup and `chk_settlement_cash_one_evidence` block relocation (moved from line 9990 to line 10070 inside the same file), only `1` semantic line was removed: `- ('core', 'filing_break_glass')` during the `audit.append_event` whitelist extension (**Verified**).
- **Adjacent-Literal Missing-Comma Check:** `0` constraint/values concatenation defects; the 3 cross-line string joins are explicit `||` concatenations (`lines 1924, 4500, 7985`) (**Verified**).
- **RLS & Security Posture:** `25` `ENABLE ROW LEVEL SECURITY`, `24` `FORCE ROW LEVEL SECURITY` (sole non-forced table is `core.schema_rung_history`, which is global read-only metadata with `REVOKE INSERT/UPDATE/DELETE/TRUNCATE` and `USING (true)`), `88` `CREATE POLICY`, `82` `CREATE TABLE`, `48` `SECURITY DEFINER` occurrences (**Verified**).
- **Schema Conclusion:** **No regression found in `apps/backend/database_schema.sql`.** Note that fresh PG16/17 loading and held-volume upgrades could not be executed in this sandbox (no PG16/17 or Docker); `docker/z_sandbox_last_refresh_summary.md` documents a clean PG17 fresh-boot census (`48/157` on both DBs) at `82f5c378`. Non-regression DB-boundary items remain (`AUDIT-M04`: `enforce_allocation_append_only` does not block re-pointing a non-null `linked_*` column or check correction type/amount).

---

## 4. MFA & Authentication Audit

- **Token Epoch (`token_version` / `tv`) & Refresh Linearisation:** `generate_tokens` and `refresh_access_token` stamp `tv`; `refresh_access_token` locks `AppUser` via `select_for_update()` before minting (`auth_service.py:702`). Live login confirmed `tv=0`, `sid` claim, `3600s` dev TTL (`Verified` live).
- **Per-Session Logout (`core.session_revoke`) — P256 Verified Live:** `auth_service.refresh_access_token` (`538-551`) now sets `app.current_user_id` transaction-locally before querying `SessionRevoke`. Live test `E08` confirmed that logging out Session 1 revokes both `A2` (`401`) and sibling `R2` (`401 refresh_revoked`) while Session 2 (`S2`) remains `200 OK` (**Verified**). However, the `else` fallback branch (`544-551`) closes `transaction.atomic()` *before* executing `SessionRevoke.objects.filter(...)` (`AUDIT-M02`).
- **TOTP Future-Window, Recovery Pepper & Step-Up:** `skipped_window_start` (`v1.2.87`) and `MFA_RECOVERY_PEPPER` dual-read + `ledgersg.E100` production gate are implemented (`Reasoned`). However, `mfa_service.step_up` (`mfa_service.py:1025`) still uses `matched <= device.last_used_counter` instead of `_replay_refused(device, matched)`, leaving a ~30s step-up availability discrepancy after a `+1` skew login (`AUDIT-M05`).
- **Unlock Critical Audit (`_emit_account_audit`):** P256 wired `critical=critical` into `AuditEventLog.emit(...)` and re-raises when `critical=True` (`auth_service.py:1097-1108`, **Verified at source**).

---

## 5. GST Return & InvoiceNow Regulatory Compliance Audit

| Compliance Domain | Status | Evidence & Notes |
|---|---|---|
| **Tax Rate Bands & Strict Input (`SR` 9/8/7%)** | **Aligned** | Effective-dated rate bands enforced (`is_current`); `POST /gst/calculate/` rejects unknown fields (`400`, `E20` **Verified**). |
| **F5 Mixed-Supply, BCRS & Credit-Note Netting** | **Aligned** | `E14b` **Verified live**: `INV-00001` (`1000 SR + 500 ZR + 1 BCRS` on `2510`) + `CN-00001` (`-200 SR`) + `INV-00002` (`300 ZR`) + `INV-00003` (`400 ES`) produced `Box 1 = 800.0000`, `Box 2 = 800.0000`, `Box 3 = 400.0000`, `Box 4 = 2000.0000`, `Box 6 = 72.0000`, `Box 8 = 72.0000`, `Box 13 = 2000.0000`, `box13_gl_variance = 0.00`, `recovery_rate = 80`. |
| **F7 Correction Lineage & 5-Year Anniversary** | **Aligned** | P257 replaced `1825` elapsed days with `_f7_correction_window_close()` (calendar anniversary + 29-Feb normalization) shared by `amend_return` and `request_f7` (**Reasoned**). |
| **F8 Retained Assets (>S$10k) & Governance Gates** | **Aligned** | **Verified live**: `10,000.01` asset auto-routed `box1 = 10000.0100`, `box6 = 900.0000`; `declare-final/` required; strict four-eyes refused `400 reviewer_filer_same`; break-glass `201` (duplicate `400 break_glass_already_active`); `require_verified_uen_filing` blocked `PENDING` UEN (`400 uen_claim_unverified`); disabling UEN gate allowed filing `200` with `uen_claim_status = "PENDING"`. |
| **Dashboard Revenue MTD / YTD / Threshold Parity** | **Aligned** | P256 updated `query_revenue_mtd` and `query_gst_threshold_status` to include `OVERDUE` and net `SALES_CREDIT_NOTE`. `E12` **Verified live**: `mtd == ytd == current_turnover == SGD 800.00`. |
| **Settlement Ledger & Cash Linkage (`P245`/`P256`/`P258`)** | **Defective at View (`AUDIT-H01`)** | `link-cash/` returns `200` (`E19`), wrong-return returns `404`, idempotency mismatch returns `400`, double-reversal returns `400`, and composite FKs exist in DDL (`v1.2.87`). **However, `GET /settlement/` omits `cash_state`, `reconciled_cash`, `cash_shortfall`, `linked_sum`, `unlinked_amount`, `unmatched_cash`, and `linked_*` on allocations (`AUDIT-H01`),** and `record_allocation`'s `IntegrityError` fallback lacks a savepoint (`AUDIT-M01`). |
| **InvoiceNow Coverage Ledger & Peppol (`P249`–`P257`)** | **Defective (`AUDIT-H02`, `H03`, `M03`)** | F5 compute now materialises ledger rows (`E14b`: `missing_source_rows: 0`, and pre-compute `GET` flags `ledger_stale: true`), and POST rejects bad dates/out-of-period/bad channels with `{error:{code,message}}`. **However:** (1) Pure `ZR` invoices misclassify as `EXEMPT` (`AUDIT-H02`, **Verified live**); (2) `file_return` does not re-materialise deadlines and pre-filing still uses `doc.due_date` (`AUDIT-H03`, **Verified live**); (3) `PeppolSettingsSerializer` cannot set AP URL/key/`legalEntityId` (`AUDIT-H03`, **Verified live**); (4) `GET ?return_id=not-a-uuid` returns HTTP `500` and evidence-less `submitted_at` renders `SUBMITTED` (`AUDIT-M03`, **Verified live**). |

---

## 6. Findings — Ordered by Severity

### Critical Findings

#### `AUDIT-C01` — Live JWTs Validate Against Repository-Published `Z_SANDBOX_SECRET_KEY` Fallback *(Dev-posture — Ignored per Owner Standing Instruction)*
- **Location:** `docker/run_z_sandbox_tests.sh:62`, `docker/docker-compose-z-dev-sandbox.yml`, `apps/backend/config/settings/base.py`.
- **Evidence:** Offline HMAC-SHA256 verification of a freshly issued live access token on `82f5c378` matched `PUBLISHED_CANDIDATE` (`published_hmac_match=True`, **Verified live** in `E07`).
- **Impact:** Anyone reading the public repository can forge HS256 JWTs for any user UUID on the mirror.
- **Recommended Fix:** Gate public hostnames behind Cloudflare Access, remove fallback key defaults, inject high-entropy secret material, add published-key candidates to the startup denylist in all profiles, and revoke all sessions.
- **Confidence:** **Verified**.

#### `AUDIT-C02` — Public API Serves Django `DEBUG` HTML URLconf, Public `/admin/login/`, Plain HTTP `200`, and Non-`Secure` Cookies *(Dev-posture — Ignored per Owner Standing Instruction)*
- **Location:** `apps/backend/config/settings/development.py`, `apps/backend/config/urls.py`, `apps/backend/apps/core/views/_refresh_cookie.py`, public ingress.
- **Evidence:** Live probes on `82f5c378` observed: `http://ledgersg-api.jesspete.shop/health/` returned `200` with no HTTPS redirect (`E02`); `GET /api/v1/nonexistent-audit-probe/` returned Django `DEBUG` HTML listing `Django tried these URL patterns` (`E04`); `GET /admin/login/` returned `200` (`E04`); `refresh_token` and `session_hint` cookies lacked `Secure` (`E07`). (**Verified live**.)
- **Impact:** Exposes internal route map and admin login publicly and permits cleartext cookie/token interception on HTTP requests.
- **Recommended Fix:** Serve `config.settings.production` (`DEBUG=False`), remove `__debug__/` and `admin/` from public routes, enforce HTTPS redirect + HSTS on the API host, and set `Secure` cookies.
- **Confidence:** **Verified**.

---

### High Findings

#### `AUDIT-H01` — `GSTReturnSettlementView.get` Drops All Cash-Reconciliation & Evidence-Link Fields Expected by `SettlementDialog`
- **Location:** `apps/backend/apps/gst/views.py:680-722` (`GSTReturnSettlementView.get`); consumer: `apps/web/src/hooks/use-reports.ts:442-454`, `apps/web/src/app/(dashboard)/reports/settlement-dialog.tsx:202,255`.
- **Description:** P245 and P256 added `cash_state`, `linked_sum`, `unlinked_amount`, `unmatched_cash`, `cash_shortfall`, `reconciled_cash`, and evidence linking to `GSTReturnService.get_settlement_position()`. However, `GSTReturnSettlementView.get` constructs an explicit response dictionary that **omits all six cash-reconciliation fields** and **omits `linked_payment_id`, `linked_bank_transaction_id`, `linked_journal_entry_id`, and `linked_at`** from each allocation item.
- **Evidence:**
  - Live `82f5c378` check after linking a `S$30.00` payment to a `S$90.00` allocation (`link-cash/` `200 OK`): `GET /api/v1/{org}/gst/returns/{rid}/settlement/` returned `{'state': 'SETTLED', 'cash_state': None, 'linked_sum': None, 'reconciled_cash': None, 'cash_shortfall': None, 'unlinked_amount': None, 'unmatched_cash': None}` (**Verified live**).
  - `apps/web` `SettlementDialog` renders `{position.cash_state}` (`line 202`) and `{row.linked_payment_id ? ... : ...}` (`line 255`), which are therefore permanently missing/null in production.
- **Impact:** Breaks the P245/P246/P256 cash-reconciliation UI and API contract completely over HTTP; operators cannot see `PARTIAL_CASH_LINKED`, `cash_shortfall`, or whether an allocation already has linked payment evidence.
- **Recommended Fix:** Serialize `cash_state`, `linked_sum`, `unlinked_amount`, `unmatched_cash`, `cash_shortfall`, and `reconciled_cash` in `GSTReturnSettlementView.get`, include `linked_*` fields on each serialized allocation row (and add `.select_related("linked_payment", "linked_bank_transaction")` in `get_settlement_position`), and add an HTTP `APIClient.get` test asserting all cash fields on `GET /settlement/`.
- **Confidence:** **Verified**.

#### `AUDIT-H02` — P257 Regression: `_supply_type` Misclassifies Every Zero-Rated (`ZR`) Invoice as `EXEMPT`
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:138-158` (`_supply_type`); `apps/backend/database_schema.sql:4351-4390`.
- **Description:** P257 introduced line-level inspection in `_supply_type` to fix `ES` documents reading `ZERO_RATED`. Inside the line loop:
  ```python
  if getattr(tax_code, "is_gst_charged", True):
      rate = getattr(tax_code, "rate", None) or Decimal("0")
      if rate and rate > 0:
          gst_charged_any = True
          exempt_all = False
          break
  ```
  In `gst.tax_code`, Zero-Rated (`ZR` / `ZP`) has `is_gst_charged = TRUE` and `rate = 0.0000`. Because `rate > 0` is `False`, `exempt_all` stays `True` — so any pure Zero-Rated document falls through to `if exempt_all: return "EXEMPT"`. Additionally, Out-of-Scope codes (`OS` / `OP`, where `is_gst_charged = FALSE, rate = 0`) also fall into `EXEMPT` instead of `OUT_OF_SCOPE`.
- **Evidence:** Live `82f5c378` F5 + Coverage run: `INV-00002` (created with pure `ZR` tax code `300.00`, which correctly populated F5 Box 2 `800.0000`) was materialised in `GET /peppol/invoice-now-coverage/` with **`supply_type: "EXEMPT"`** (`All coverage supply_types: {'CN-00001': 'STANDARD_RATED', 'INV-00001': 'STANDARD_RATED', 'INV-00002': 'EXEMPT', 'INV-00003': 'EXEMPT'}`) (**Verified live**).
- **Impact:** Misstates statutory InvoiceNow supply categories for all zero-rated exporters and out-of-scope transactions.
- **Recommended Fix:** Explicitly classify by `tax_code.code` / F5 box mapping (`f5_supply_box == 2` or `code in {"ZR", "ZP", "ME"}` → `"ZERO_RATED"`; `f5_supply_box == 3` or `code in {"ES", "ES33", "ESN33", "EP"}` → `"EXEMPT"`; `code in {"OS", "OP"}` → `"OUT_OF_SCOPE"`), prefetch `lines__tax_code` in `build_coverage_ledger`, and add regression tests for `ZR`, `ZP`, `ES`, and `OS` documents.
- **Confidence:** **Verified**.

#### `AUDIT-H03` — InvoiceNow Coverage Filing-Deadline Lifecycle & Peppol AP Configuration Remain Incomplete
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:70-98`, `apps/backend/apps/gst/services/return_service.py:2578-2672`, `apps/backend/apps/peppol/serializers.py:8-17`.
- **Description:**
  1. `_coverage_deadline` still falls back to `min(doc.due_date, filing_due_date)` pre-filing (payment terms instead of IRAS's filing due date), and `GSTReturnService.file_return` never calls `build_coverage_ledger()`. Because `generate_f5` refuses `FILED` returns, filing a return never updates stored deadlines to `min(filed_at.date(), filing_due_date)`.
  2. `PeppolSettingsSerializer` still exposes only `enabled`, `participant_id`, `auto_transmit`, `access_point_provider`, and `retry_attempts`, omitting `access_point_url`, `access_point_api_key`, and `access_point_legal_entity_id`.
- **Evidence:**
  - Live `82f5c378`: After filing Q3 return (`period_end 2026-09-30`, `filing_due_date 2026-10-31`, `filed_at 2026-12-19`), coverage rows retained `deadline: "2026-09-15"` (`doc.due_date`) (**Verified live**).
  - Live `82f5c378`: `PATCH /peppol/settings/` with `access_point_api_key`, `access_point_url`, and `access_point_legal_entity_id` returned `updated_fields: ['enabled', 'participant_id', 'access_point_provider']` and `is_configured: False` (**Verified live**).
- **Impact:** Deadlines on filed/unfiled periods misalign with IRAS guidance, and no tenant can configure Storecove AP credentials via the API or UI.
- **Recommended Fix:** Pre-filing deadline should default to `filing_due_date` (or update on `file_return` via `build_coverage_ledger(org, gst_return)`); expose encrypted/write-only AP configuration fields (`access_point_api_key`, `access_point_url`, `access_point_legal_entity_id` / `access_point_client_id`) on `PeppolSettingsSerializer` with `AP_URL_ALLOWLIST` enforcement.
- **Confidence:** **Verified**.

#### `AUDIT-H04` — Shared Published Owner Account Without MFA & Next.js Dev Server Exposed Publicly *(Dev-posture — Ignored per Owner Standing Instruction)*
- **Location:** `scripts/bootstrap_demo_substrate_session40.sh`, `docker/docker-compose-z-dev-sandbox.yml`.
- **Evidence:** `demo@ledgersg.sg` / `demo1234pass` logs in with password only (`mfa` disabled); `/login/` SSR HTML includes `next-devtools` / `turbopack` markers and CSP `script-src` includes `'unsafe-eval'` (`E03`, **Verified live**).
- **Recommended Fix:** Require Cloudflare Access, standalone production Next.js build (`build:server`), and unique MFA-enrolled per-reviewer accounts before any non-synthetic deployment.
- **Confidence:** **Verified**.

---

### Medium Findings

#### `AUDIT-M01` — `record_allocation` `IntegrityError` Race Fallback Executes Outside a Savepoint (`transaction.atomic()`)
- **Location:** `apps/backend/apps/gst/services/return_service.py:4257,4468-4525`.
- **Description:** Inside `record_allocation`'s outer `with transaction.atomic():`, `GSTSettlementAllocation.objects.create(...)` is wrapped in `try ... except IntegrityError:` without an inner `with transaction.atomic():` savepoint. In PostgreSQL, an `IntegrityError` aborts the current transaction (`25P02`), causing line 4506 (`GSTSettlementAllocation.objects.filter(...).first()`) to crash with `InternalError: current transaction is aborted` instead of calling `_race_fallback_answer`. (`test_f7_calendar_and_race_p257.py` tested `_race_fallback_answer` directly in isolation rather than via concurrent DB `IntegrityError`.)
- **Recommended Fix:** Wrap `GSTSettlementAllocation.objects.create(...)` in `with transaction.atomic():` (savepoint) and test with a real two-connection PostgreSQL concurrency harness.
- **Confidence:** **Reasoned**.

#### `AUDIT-M02` — `refresh_access_token` Non-Atomic `else` Branch Clears `app.current_user_id` Before `SessionRevoke` Lookup
- **Location:** `apps/backend/apps/core/services/auth_service.py:538-551`.
- **Description:** Under HTTP requests wrapped by `TenantContextMiddleware`, `in_atomic_block` is `True` and the `if` branch works (proven live in `E08`). However, the `else` branch runs `with transaction.atomic(): set_config(..., true)` and exits the `atomic()` block *before* executing `SessionRevoke.objects.filter(...).exists()`, which immediately resets the transaction-local GUC so `FORCE RLS` returns `0` rows under `ledgersg_app` if called outside an active transaction.
- **Recommended Fix:** Place the `SessionRevoke.objects.filter(...).exists()` query *inside* the `with transaction.atomic():` block in the `else` branch (or use a `SECURITY DEFINER` lookup).
- **Confidence:** **Reasoned**.

#### `AUDIT-M03` — Coverage `GET ?return_id=not-a-uuid` Crashes HTTP `500`, Wrong Return Returns `403`, and Evidence-less `submitted_at` Marks `SUBMITTED`
- **Location:** `apps/backend/apps/peppol/views.py:366-446`; `apps/backend/apps/peppol/services/coverage_service.py:454`.
- **Evidence:** Live `82f5c378` probes (`E16`):
  - `GET /peppol/invoice-now-coverage/?return_id=not-a-uuid` returned **HTTP `500`** (`qs.filter(id=return_id)` raises unhandled `django.core.exceptions.ValidationError`).
  - `POST` with `submitted_at` and `evidence_ref: null` returned `201` and `submission_status: "SUBMITTED"` (`_row_status` accepts `row.evidence_ref or row.submitted_at`).
  - `_get_return` raises `UnauthorizedOrgAccess` (`403`) on missing `return_id` or no open return, and `POST` accepts unknown request fields without strict serializer validation.
- **Recommended Fix:** Validate `return_id` as UUID (`400`), return `404 ResourceNotFound` when missing, require `evidence_ref` for `SUBMITTED` status, and validate `POST` through a strict DRF serializer.
- **Confidence:** **Verified**.

#### `AUDIT-M04` — Settlement Cash-Linkage Currency/Journal-Leg & Trigger Re-Pointing Residuals
- **Location:** `apps/backend/apps/gst/services/return_service.py:4644-4830`; `apps/backend/database_schema.sql:10005-10030`.
- **Description:** P258 closed the cross-tenant evidence FK gap (`(org_id, linked_*)`), and P256 fixed `Payment` shortfall math (`reconciled_cash`, `cash_shortfall`, `UNPAID` default). Residuals remaining at source:
  1. `link_cash_evidence` checks currency for `payment_id` only, omitting `bank_transaction_id` (`BankAccount.currency`).
  2. `get_settlement_position` queries `GSTSettlementAllocation` without `.select_related("linked_payment", "linked_bank_transaction")` (N+1 queries).
  3. `linked_journal_entry_id` contributes `a.amount` unconditionally without verifying cash-account lines or amount, and `Payment`/`BankTransaction` direction/void status are not cross-checked against `allocation_type`.
  4. `gst.enforce_allocation_append_only()` allows updating `linked_*` even when a non-null link already exists (re-pointing at SQL level) and does not check correction `allocation_type`/amount invariants.
- **Confidence:** **Reasoned**.

#### `AUDIT-M05` — `mfa_service.step_up` Retains Pre-P253 Replay Comparison
- **Location:** `apps/backend/apps/core/services/mfa_service.py:1025` vs `921`.
- **Description:** Despite P257's docstring stating *"ONE clock-tolerance policy governs every TOTP verify arm"*, `step_up` still checks `if device.last_used_counter is not None and matched <= device.last_used_counter:` instead of calling `_replay_refused(device, matched)`, denying a current-window code for up to 30s after a `+1` future-skew login. Also, two consecutive `+1` skew logins without an intervening normal verify do not overwrite `skipped_window_start` (`is_future_jump` requires `skipped_window_start is None`).
- **Confidence:** **Reasoned**.

#### `AUDIT-M06` — Migration Runner Rung-Script Gaps (`apply_p253_rung.py` & P258 Composite FKs)
- **Location:** `scripts/apply_p253_rung.py:46-52`; `scripts/apply_p258_rung.py` (absent).
- **Description:** `apply_p253_rung.py` still defaults `PG_BIN` to `Path.home() / "pg/root/usr/lib/postgresql/17/bin"` instead of `shutil.which("psql")` and uses inline `ON CONFLICT DO NOTHING` instead of `_stamp_schema_rung.py`. Additionally, P258 added the composite FKs to `database_schema.sql` (`v1.2.87` held) without a dedicated `scripts/apply_p258_rung.py` for existing held volumes (though fresh initdb volumes pick them up directly).
- **Confidence:** **Reasoned**.

---

### Low & Informational Findings

- **`AUDIT-L01` (Low — Verified Live):** `GET /api/v1/organisations/` (`apps/core/views/organisations.py:98`) omits `is_active=True`, returning soft-deleted organisations (`inactive_orgs_returned=5` out of `6` observed live in `E09b`).
- **`AUDIT-L02` (Low — Verified Locally):** `apps/web` Vitest stderr logs React `not wrapped in act(...)` warnings (`payment-dialog.test.tsx`, `totp-validity-copy.p161.test.tsx`) and `Not implemented: navigation to another Document` jsdom warnings, though all 1,343 tests pass.
- **`AUDIT-I01` (Informational — Scope Boundary):** `FILED` status and `iras_confirmation` represent local statutory preparation/transcription only, not myTax Portal submission or C5/IRAS InvoiceNow receipt.
- **`AUDIT-I02` (Informational — Verification Limits):** Local sandbox has Python 3.11.2, no PostgreSQL 16/17, no Docker daemon, and no Chromium; backend `pytest` (4,489), `ruff`, `mypy`, `pip-audit`, `rls_smoke` (17/17), fresh/held PG17 upgrades, and interactive Playwright (86 specs) are `Unverifiable` here (`docker/z_sandbox_last_refresh_summary.md` records `4489/1343/86` green on `82f5c378`).

---

## 7. Prior Audit Reconciliation (`docs/Independent_Code_Review_Audit_Report_2026-12-19_{1..7}.md`)

Findings across the seven `2026-12-19_{1..7}` reports (generated at P255 / `18d84a70`) are deduplicated by root cause and evaluated against **HEAD `25f32ca5` and Live `82f5c378` (P262)**:

| # | Root-Cause Family & Prior Report References | Status at P262 (`25f32ca5` / `82f5c378`) | Evidence & Reconciliation Notes |
|---|---|---|---|
| **R01** | **Published JWT signing key fallback** (`_1` C01, `_2` C01, `_3` C02, `_5` C02, `_6` C01) | **OPEN *(Dev-posture — Ignored by Owner)*** | `E07`: Live token on `82f5c378` still matches `Z_SANDBOX_SECRET_KEY` fallback via offline HMAC (`AUDIT-C01`). |
| **R02** | **Internet-facing dev serving, DEBUG HTML, public `/admin/`, plain HTTP, non-`Secure` cookies** (`_1` H04, `_2` H01, `_3` C01, `_5` C01, `_6` §6.1) | **OPEN *(Dev-posture — Ignored by Owner)*** | `E02`–`E04`, `E07`: Observed live on `82f5c378` (`AUDIT-C02`, `H04`). |
| **R03** | **Shared published Owner credential with MFA disabled** (`_1` H05, `_2` H02, `_3` H05, `_5` H05, `_6` §6.1) | **OPEN *(Dev-posture — Ignored by Owner)*** | `E07`: Verified live (`AUDIT-H04`). |
| **R04** | **P251 `core.session_revoke` FORCE RLS bypass on `/auth/refresh/`** (`_1` H02, `_3` H03, `_5` H03, `_6` M03) | **CLOSED** *(with minor non-atomic `else` caveat `AUDIT-M02`)* | **P256** added `set_config('app.current_user_id', ...)` in `auth_service.py:538-551`. `E08` **Verified live**: `R2` now fails closed with `401 refresh_revoked`. |
| **R05** | **`POST .../allocations/{id}/link-cash/` 100% HTTP 500 + missing `return_id` scope** (`_1` H01, `_4` M2, `_5` H01, `_6` H01, `_7` M2) | **CLOSED** | **P256** fixed `UUID` re-wrapping and added `return_id` scoping (`views.py:569-611`). `E19` **Verified live**: `link-cash/` returns `200`; wrong `return_id` returns `404`. |
| **R06** | **Settlement cash shortfall truth (`CASH_RECONCILED` vs `UNPAID` / `cash_shortfall`)** (`_1` M04, `_2` H06/M03, `_3` H04/M04, `_4` FIN-01, `_5` H04, `_6` M04, `_7` H5) | **REGRESSED / BROKEN AT HTTP VIEW** *(Service fixed; HTTP view omits fields)* | **P256** fixed `get_settlement_position()` in `return_service.py`, **but `GSTReturnSettlementView.get` (`views.py:704-722`) drops all 6 cash fields & `linked_*` (`AUDIT-H01`, Verified live).** |
| **R07** | **Settlement cross-tenant evidence links at SQL boundary** (`_2` M03, `_3` H04, `_5` H04, `_6` M04, `_7` M2) | **SUBSTANTIVELY CLOSED** *(non-blocking hygiene `AUDIT-M04`)* | **P258** replaced single-column FKs with org-scoped composite FKs `(org_id, linked_*)` in `database_schema.sql:10094-10140`. Correction type/amount invariants & re-pointing remain service-only (`AUDIT-M04`). |
| **R08** | **Settlement idempotency race fallback skips fingerprint** (`_2` M07, `_4` M3, `_5` M06, `_6` M06, `_7` M3) | **PARTIAL** | **P257** added `_race_fallback_answer()` (`return_service.py:671-696`), **but `create()` lacks a savepoint inside `transaction.atomic()` (`AUDIT-M01`)**. |
| **R09** | **InvoiceNow `build_coverage_ledger()` never called in production** (`_1` H03, `_2` H03, `_3` H02, `_4` GST-02, `_5` H02, `_6` H02, `_7` H4) | **SUBSTANTIVELY CLOSED (at Compute) / PARTIAL (at Filing)** | **P256** wired `build_coverage_ledger()` into `generate_f5` and added `missing_source_rows`/`ledger_stale` to `GET`. **Verified live** (`E13`–`E14b`), **but `file_return` does not re-materialise (`AUDIT-H03`).** |
| **R10** | **InvoiceNow deadline uses `doc.due_date` instead of IRAS actual-filing / filing-due date** (`_2` H03, `_4` GST-01, `_5` H02, `_6` M05, `_7` H3) | **PARTIAL** | **P257** added `_coverage_deadline()` using `min(filed_at.date(), filing_due_date)` when filed, **but pre-filing still uses `doc.due_date` and `file_return` never re-materialises (`AUDIT-H03`, Verified live).** |
| **R11** | **InvoiceNow `_supply_type` collapses zero-tax supplies (`ES`/`OS`) to `ZERO_RATED`** (`_2` H03, `_4` GST-04, `_5` H02, `_6` M05, `_7` H4) | **REGRESSED (`ZR` → `EXEMPT`)** | **P257** rewrote `_supply_type`, fixing `ES` → `EXEMPT`, **but inverted the defect so `ZR` now misclassifies as `EXEMPT` (`AUDIT-H02`, Verified live on `INV-00002`)!** |
| **R12** | **Peppol AP credentials (`url`/`key`/`legalEntityId`) unconfigurable via API** (`_1` H03, `_6` H03) | **OPEN** | `PeppolSettingsSerializer` still omits AP URL/key/`legalEntityId` (`E17` **Verified live**: `is_configured` stays `False`, `AUDIT-H03`). |
| **R13** | **Coverage POST malformed input `500`s, wrong period, `{detail,code}` envelope & bad-UUID GET `500`** (`_1` M02, `_2` M01, `_3` M02, `_4` GST-05, `_5` M03, `_6` M02, `_7` M1) | **PARTIAL** | **P256** fixed POST date/decimal/channel/period validation and `{error:{code,message}}` envelope (`E16` **Verified live**). **Bad-UUID `GET` still returns `500`, missing return returns `403`, and evidence-less `submitted_at` renders `SUBMITTED` (`AUDIT-M03`, Verified live).** |
| **R14** | **Dashboard `revenue_mtd` & `current_turnover` omit `OVERDUE` and fail to net credit notes** (`_1` M01, `_3` M01, `_4` FIN-02, `_5` M02, `_6` M01, `_7` M4) | **CLOSED** | **P256** aligned `query_revenue_mtd` and `query_gst_threshold_status` with YTD. `E12` **Verified live** (`SGD 800.00` parity). |
| **R15** | **`unlock_member_account` `_emit_account_audit(..., critical=True)` fails open** (`_1` M03, `_3` M03, `_5` M04, `_6` M08) | **CLOSED at source** | **P256** forwarded `critical=critical` and re-raises when `critical=True` (`auth_service.py:1097-1108`). |
| **R16** | **F7 5-year window uses 1,825 elapsed days & `request_f7` lacks gate** (`_7` H2) | **CLOSED at source** | **P257** implemented `_f7_correction_window_close()` (calendar anniversary + 29-Feb rule) on both `amend_return` and `request_f7` (`return_service.py:699-714,2732,2817`). |
| **R17** | **Migration runner insertion-span contamination, missing `append_event` upgrade parity & non-numeric history gate** (`_1` M07, `_2` M08, `_3` M06, `_7` C1, `_7` H1) | **SUBSTANTIVELY CLOSED** *(minor `apply_p253` & `apply_p258` notes `AUDIT-M06`)* | **P258–P261** added `_extraction_guard.py`, re-fenced `p241`/`p243`/`p245`/`p249`, added `append_event` normalized parity check in `apply_p249_rung.py`, and numeric `_ordered_history_gate` in `_stamp_schema_rung.py`. |
| **R18** | **TOTP `step_up` omits `_replay_refused` skipped-window exception** (`_2` L03, `_4` MFA-01, `_7` M5) | **OPEN (Documented, not unified in code)** | **P257** added a unified-policy docstring to `mfa_service.py`, but `step_up` (`line 1025`) still uses `matched <= device.last_used_counter` (`AUDIT-M05`). |
| **R19** | **Coverage `is_configured()` TypeError on `18d84a70`** (`_2` I02, `_4` 19_1 I02, `_6` L01) | **CLOSED** | P255 removed parens (`@property`) and live mirror now runs `82f5c378`. |
| **R20** | **Live `build_sha` (`18d84a70`) lags HEAD** (`_1` L03, `_3` L03, `_6` L01) | **CLOSED** | Live `/health/` now reports `82f5c378` (`E01`, **Verified live**). |
| **R21** | **`GET /organisations/` returns soft-deleted orgs** (`_1` L02, `_4` 19_1 L02) | **OPEN** | `E09b` **Verified live**: `5` of `6` returned orgs had `is_active=False` (`AUDIT-L01`). |
| **R22** | **Filing reminder sweep per-org isolation order-luck flake** *(P262)* | **CLOSED at source** | **P262** dropped mid-loop `raise` in `filing_reminder_service.py` so failing orgs no longer abort subsequent orgs. |

---

## 8. Executed Verification Ledger

### 8.1 Local Repository, Schema & Frontend Gates (`25f32ca5`)

| Check | Command / Method | Result | Confidence |
|---|---|---|---|
| **Clone & History** | `git clone https://github.com/nordeim/ledgersg.git`, `git log` / `git diff` | HEAD `25f32ca5`; only 1 semantic line removed in `database_schema.sql` since `52341b49` | **Verified** |
| **Schema Static Scans** | Python AST/regex audit of `apps/backend/database_schema.sql` | 12,678 lines; 0 constraint missing-commas; 25 ENABLE / 24 FORCE RLS; 88 policies; 48 `SECURITY DEFINER` lines | **Verified** |
| **Frontend Install & Gates** | `cd apps/web && npm ci && npm run typecheck && npm run lint && npm audit` | 611 pkgs; 0 TS errors; 0 ESLint errors/warnings; 0 npm vulnerabilities (prod & dev) | **Verified** |
| **Vitest Suite** | `cd apps/web && npx vitest run --silent` | **165 files / 1,343 tests passed** (336.03s) | **Verified** |

### 8.2 Live Public Real-World E2E Matrix (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`, build `82f5c378`)

*Note: Mutating business/GST/settlement/F8 tests ran inside freshly created disposable scratch organisations (`ZZ-AUDIT-P262-*`), all of which were cleanly soft-deleted (`204 No Content`) and verified absent from active orgs (`[]`), with zero mutations to `Ledger Demo Pte Ltd` or `demo@ledgersg.sg` MFA.*

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01–E06** | Edge health, plain HTTP, web `/login/` SSR + CSP/HSTS, API 404/admin, CORS, anon 401 | HTTPS health `200` (`82f5c378`); plain HTTP `200` (**C02**); `/login/` `200` autocomplete `True` w/ dev markers & `unsafe-eval` (**H04**); unknown API route returns Django DEBUG HTML & `/admin/login/` `200` (**C02**); CORS allows `ledgersg.jesspete.shop`, refuses `attacker.invalid`; anon `401` | **Verified** |
| **E07–E08** | Login JWT/HMAC + P256 Two-session logout (`R1`→`R2` refresh, `logout(R1)`, test `A2`, `R2`, `S2`) | `published_hmac_match=True` (**C01**); cookies non-`Secure` (**C02**); `logout(R1)=200` → `A2=401`, **`R2=401 refresh_revoked`** (P256 fix proven!), `S2=200` | **Verified** |
| **E09–E10** | Cross-org isolation (`403`), `/organisations/` filter, Demo Org read-only TB/P&L/dashboard/deadlines | Random org `403`; `inactive_orgs_returned=5/6` (**L01**); Demo TB `is_balanced=True`, `missing_periods=11` | **Verified** |
| **E12–E15** | Scratch Org A (`QUARTERLY` Q3): Mixed SR/ZR/ES/BCRS + CN → Dashboard parity → Coverage pre-compute → F5 compute → Coverage post-compute | Dashboard `mtd == ytd == current_turnover == SGD 800.00` (**PASS**); pre-compute coverage `missing_source_rows > 0`, `ledger_stale=True` (**PASS**); F5 Box 1=`800.0000`, Box 2=`800.0000`, Box 3=`400.0000`, Box 4=`2000.0000`, Box 6=`72.0000`, Box 13=`2000.0000` (**PASS**); **post-compute coverage `INV-00002` (`ZR`) labeled `EXEMPT` (`AUDIT-H02` FAIL)** | **Verified** |
| **E16–E18** | Coverage POST validation, bad-UUID GET, evidence-less `SUBMITTED`, Peppol AP PATCH, F5 file & deadline | Bad date/out-of-period/bad channel all `400` (`{error:{code,message}}`) (**PASS**); **`GET ?return_id=not-a-uuid` = `500` (`AUDIT-M03` FAIL)**; `submitted_at` without `evidence_ref` = `SUBMITTED` (**M03**); Peppol AP credentials ignored & `is_configured=False` (**H03**); F5 filed `200`, coverage deadlines remained `2026-09-15` (**H03**) | **Verified** |
| **E19–E20** | Settlement unpaid check, `90.00` allocation, `30.00` payment, `link-cash/`, wrong-return link, idempotency mismatch, double reversal, strict calculate/report | `link-cash/` `200 OK` (**PASS**), wrong-return `404` (**PASS**), idempotency mismatch `400`, double reversal `400`, strict calculate/report `400` (**PASS**); **`GET /settlement/` omitted `cash_state`, `reconciled_cash`, `cash_shortfall` (`AUDIT-H01` FAIL)** | **Verified** |
| **E21** | Scratch Org B: F8 (`10,000.01` retained asset) → `declare-final/` → strict four-eyes → break-glass → duplicate break-glass → UEN gate → file `200` | `box1=10000.0100`, `box6=900.0000`; `4eyes=400 reviewer_filer_same`; `bg=201`, `dup=400 break_glass_already_active`; `uen_blk=400 uen_claim_unverified`; `file=200 FILED (uen_claim_status=PENDING)` | **Verified** |

---

## 9. Prioritized Remediation Plan

1. **P0 (Immediate Integration Fixes — Before Next Mirror Refresh):**
   - **`AUDIT-H01`:** Update `GSTReturnSettlementView.get` (`apps/gst/views.py:680-722`) to return `cash_state`, `linked_sum`, `unlinked_amount`, `unmatched_cash`, `cash_shortfall`, `reconciled_cash`, and `linked_*` on each allocation row; add HTTP `APIClient.get` integration assertions.
   - **`AUDIT-H02`:** Fix `_supply_type` (`apps/peppol/services/coverage_service.py`) so `ZR`/`ZP`/`ME` map to `ZERO_RATED`, `ES`/`ES33`/`ESN33`/`EP` map to `EXEMPT`, and `OS`/`OP` map to `OUT_OF_SCOPE`; prefetch `lines__tax_code`; add `ZR` and `OS` tests.
2. **P0 (Containment Before Any Real Data):**
   - **`AUDIT-C01` / `C02` / `H04`:** Gate public hostnames with Cloudflare Access, deploy `config.settings.production` (`DEBUG=False`, no `/admin/` or `__debug__/`, HTTPS redirect, `Secure` cookies, non-public `SECRET_KEY` + published-key denylist, `MFA_RECOVERY_PEPPER`), deploy Next.js `build:server`, and retire shared `demo@ledgersg.sg`.
3. **P1 (Regulatory & Correctness Closure):**
   - **`AUDIT-H03`:** Fix pre-filing deadline to `filing_due_date`, re-materialise coverage on `file_return` (so early filings capture `filed_at.date()`), expose AP config fields on `PeppolSettingsSerializer`, and verify C5/Storecove in an accredited sandbox.
   - **`AUDIT-M01` / `M02` / `M03` / `M04`:** Add savepoint around `GSTSettlementAllocation.objects.create`, move `SessionRevoke` inside `atomic()` in `auth_service.py`'s `else` branch, fix `GET ?return_id=not-a-uuid` `500` & require `evidence_ref` for `SUBMITTED`, and close `bank_transaction` currency + journal cash-leg + SQL trigger re-pointing gaps.
4. **P2 (Assurance & Hygiene):**
   - **`AUDIT-M05` / `M06` / `L01` / `L02`:** Unify `mfa_service.step_up` on `_replay_refused`, standardize `apply_p253_rung.py` (`shutil.which` + `_stamp_schema_rung`) + add `apply_p258_rung.py`, filter `is_active=True` on `GET /organisations/`, clean up Vitest `act()` warnings, and run full `bash docker/run_z_sandbox_tests.sh` + held-volume PG17 upgrade/restore drills.
