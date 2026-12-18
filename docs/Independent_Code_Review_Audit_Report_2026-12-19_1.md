# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Report Reconciliation & Live E2E Validation

| Field | Value |
|---|---|
| **Report Date** | 2026-12-19 (UTC) |
| **Operating Mode** | **Mode C — Independent Audit / Review + Executed Live E2E & Frontend Verification**. Zero tracked source, schema, test, or canonical demo records were modified. |
| **Audited Repository / HEAD** | `https://github.com/nordeim/ledgersg.git` @ `858999d5` (P255 + session logs / VPS deploy status) |
| **Live Public Targets** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) |
| **Live Build Observed** | `build_sha`: `18d84a70` (P254 container build), `version`: `1.0.0`, `status`: `healthy`, `database`: `connected` |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.87** (12,640 lines, 690,109 bytes; contract census: 48 domain objects / 157 RLS policies) |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-18_1.md` through `_5.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit` (native CLI fallback protocol), `cso` (attacker/boundary/impact rubric), `verification-and-review-protocol` (Iron Law), `webapp-testing` |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory books, or mandatory 2026 InvoiceNow reliance.** **CONDITIONAL GO as a restricted synthetic demo** after fixing the newly discovered production runtime defects (`LSG19-H01` HTTP 500 on `link-cash/`, `LSG19-H02` `core.session_revoke` RLS bypass on `/auth/refresh/`, `LSG19-H03` unwired `build_coverage_ledger()` & unconfigurable Peppol AP credentials). |
| **Schema Verdict** | **No regression identified at source (`v1.2.81` → `v1.2.87`, Verified at source); fresh PG16/17 execution Unverifiable locally** (local sandbox PostgreSQL is 15.19, which `database_schema.sql` correctly rejects fail-closed at line 83). |

> **Evidence & Confidence Key:**
> - **Verified** — directly executed and observed in this review (`git` history/diffs, static schema/code scans, `apps/web` `npm ci` + `tsc` + `eslint` + `vitest` + `npm audit`, PG 15.19 fail-closed check, and live HTTP/API E2E scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`).
> - **Reasoned** — traced directly through current source code, DDL, or project-authored P254/P255 verification records (`4434` pytest / `86` e2e), without dynamic local execution of that branch.
> - **Assumed** — explicit stated premise.
> - **Unverifiable** — environment lacked PostgreSQL 16/17, Docker daemon, Python 3.12+ (`pyproject.toml` requires `>=3.12`; sandbox has 3.11.2), and headless Chromium.
>
> *No password, JWT, refresh token, cookie value, TOTP seed, or signing key is reproduced in this document.*

---

## 1. Executive Summary

### 1.1 Findings by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs | Summary |
|---|---:|---|---|
| **Critical** | 1 | **LSG19-C01** | *(Dev-posture, carried — ignored per owner instruction)* Live JWTs on `ledgersg-api.jesspete.shop` validate against the repo-published `Z_SANDBOX_SECRET_KEY` fallback (`Verified` live via offline HMAC). |
| **High** | 6 | **LSG19-H01**, **H02**, **H03**, **H04**, **H05**, **H06** | **(H01 NEW)** `POST .../allocations/{id}/link-cash/` crashes with **HTTP 500** on 100% of calls (`UUID(uuid_obj)` bug, breaks P246 UI); **(H02 NEW)** P251 `core.session_revoke` check in `/auth/refresh/` is **bypassed by `FORCE RLS`** under `ledgersg_app` because `app.current_user_id` is unset (proven live: sibling refresh token `R2` resurrected a logged-out session!); **(H03 NEW)** P249 `build_coverage_ledger()` is **never called anywhere in production**, leaving InvoiceNow coverage rows empty, plus `PeppolSettingsSerializer` lacks fields for AP URL/key/`legalEntityId`; **(H04–H06)** carried dev-serving, shared Owner, and InvoiceNow 2026 AP/C5 completeness gaps. |
| **Medium** | 7 | **LSG19-M01** … **M07** | **(M01 NEW)** `query_revenue_mtd` & `query_gst_threshold_status` (`current_turnover`) still ignore `OVERDUE` and fail to net `SALES_CREDIT_NOTE` (`Verified` live); **(M02 NEW)** `POST /peppol/invoice-now-coverage/` returns **HTTP 500** on malformed dates/decimals/choices (`Verified` live) + non-standard error envelope; **(M03 NEW)** `_emit_account_audit(..., critical=True)` in `unlock_member_account` drops `critical` and swallows exceptions; **(M04)** P245 cash-linkage does not validate linked payment amounts (`S$1` on `S$50` marks `CASH_RECONCILED`) or label unpaid returns honestly; **(M05–M07)** operator-shell attestation, dev envelope keys, and minor migration portability/RLS force hygiene. |
| **Low / Info** | 5 | **LSG19-L01** … **L04**, **I01** | Vitest `act(...)` / `DialogTitle` stderr warnings; `GET /organisations/` returns deactivated orgs; live `build_sha` (`18d84a70`) trails HEAD (`858999d5`) by 4 commits; TOTP double-consecutive `+1` skew edge; local PG15/Py3.11/no-Docker verification boundaries. |
| **Total** | **19** | | **5 new application bugs** caught via deep source audit + live E2E against `ledgersg_app` (`H01`, `H02`, `H03`, `M01`, `M02`, `M03`, `M04` detail). |

### 1.2 Key Takeaways

1. **P243–P255 Closed Most Code-Level Items from the 2026-12-18_1..5 Audits — But Introduced Three High-Severity Integration Bugs:**
   - The `token_version` epoch (`v1.2.82`), settlement `request_hash` + `uq_settlement_allocation_reverses`, `SKIP LOCKED` UEN sweeper, `journal.enforce_min_two_lines`, `core.schema_rung_history` (`v1.2.83`), F7 5-year window, break-glass self-review/re-review refusals, UEN statutory gates, F8 >S$10k retained-asset compute, strict `/reports/financial/` & `/gst/calculate/` input allowlists, TOTP `skipped_window_start` (`v1.2.87`), and `MFA_RECOVERY_PEPPER` (`ledgersg.E100`) are **substantially implemented and verified**.
   - However, testing **exclusively under the superuser `ledgersg`** in `pytest` and **mocking service/hook layers** masked three serious defects under real production (`ledgersg_app` + HTTP) execution:
     1. **`core.session_revoke` RLS bypass (`LSG19-H02`):** `refresh_access_token` checks `SessionRevoke` without setting `app.current_user_id`, so `FORCE RLS` returns 0 rows under `ledgersg_app` and allows sibling refresh tokens in a logged-out `sid` lineage to mint fresh sessions (`200 OK`).
     2. **`link-cash/` 100% HTTP 500 (`LSG19-H01`):** `GSTAllocationLinkCashView` wraps already-converted `UUID` URL kwargs in `uuid_mod.UUID(...)`, crashing every HTTP call with `500 internal_error`.
     3. **`build_coverage_ledger()` dead seam & unconfigurable Peppol AP (`LSG19-H03`):** `build_coverage_ledger` is called only in tests, never on invoice approval, F5 computation, or coverage reads; and `PeppolSettingsSerializer` omits AP URL/key/`legalEntityId`, preventing any org from becoming `is_configured=True` via API/UI.
2. **Database Schema (`v1.2.81` → `v1.2.87`): Zero Regressions at Source:**
   - Across `52341b49..HEAD`, only `1` line was removed in `database_schema.sql` (a whitelist array reformat when extending `audit.append_event`). All 23 domain tenant/user tables have `ENABLE` + `FORCE ROW LEVEL SECURITY` (`core.schema_rung_history` has `ENABLE` + `REVOKE WRITE` + `SELECT TO ledgersg_app USING (true)`), zero adjacent-literal comma defects exist in SQL constraints, and the `v1.2.82`–`v1.2.87` rungs are cleanly additive and dependency-ordered.
3. **Frontend Gates Verified Green Locally (`apps/web`):**
   - Clean `npm ci`, `tsc --noEmit` (0 errors), `eslint` (0 errors/warnings), `npm audit` (0 prod & 0 dev vulnerabilities), and `npx vitest run` (**165 files / 1,343 tests passed** in 116.32s).

---

## 2. Architecture, Container Setup & Live Topology Audit (`docker/`)

Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, and `docker/z_sandbox_last_refresh_summary.md`:

- **Two-Stack Model:**
  - `apps/backend/docker-compose.yml` (P110): production-oriented backend-only stack (`db` PG 17-trixie, `redis`, `api`, `celery`, `beat`).
  - `docker/docker-compose-z-dev-sandbox.yml` (z-mirror): 4-service test mirror (`db` PG 17-trixie, `redis`, `api` running `config.settings.development` under **`ledgersg_app`** with `FORCE RLS`, `web` running `next dev`). Code is copied into `/app` at build; host repo is mounted read-only at `/repo` for `pytest`.
- **Cloudflare Tunnel Exposure:**
  - `https://ledgersg.jesspete.shop/` → `:3000` (`web`), `https://ledgersg-api.jesspete.shop/` → `:8000` (`api`), with `Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1`, `Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop`, `Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop`, `Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, and `Z_SANDBOX_BUILD_SHA`.
- **Live Sync Observation (`LSG19-L03`):**
  - Live `/health/` reports `build_sha: "18d84a70"` (P254). HEAD is `858999d5` (4 commits ahead: `7a1223e2`, `65eaa15a` [P255], `d7f7a25d`, `858999d5`). Notably, live probe `E05f` (`GET /peppol/invoice-now-coverage/` with `OrganisationPeppolSettings` present) returned `200` instead of the pre-P255 `TypeError: 'bool' object is not callable`, indicating the live container `/app` received the `7a1223e2` hotfix even though `Z_SANDBOX_BUILD_SHA` remains `18d84a70`.

---

## 3. Schema Audit (`apps/backend/database_schema.sql` `v1.2.81` → `v1.2.87`)

### 3.1 Commit-by-Commit Audit Since `52341b49` (`v1.2.81`)

| Commit | Wave / Schema | Changes Inspected | Regression Verdict |
|---|---|---|---|
| `26f592d0` | P243 (`v1.2.82`) | Added `core.app_user.token_version`, `gst.settlement_allocation.request_hash`, partial unique index `gst.uq_settlement_allocation_reverses`, `core.release_expired_uen_claims()` with `FOR UPDATE SKIP LOCKED` + `AND status='PENDING'`, and deferred constraint trigger `journal.enforce_min_two_lines()`. Census holds `45/150`. | **Clean — No regression.** Closes `_18_4#M05`, `_18_4#L01`, `_18_3#M05`, `_18_1#M01/M02/M04`. |
| `b47f3a60` / `a7b6060f` | P244 (`v1.2.83`) | Added `core.schema_rung_history` migration ledger (`UNIQUE (version)`, RLS `ENABLE`, `REVOKE WRITE` from `ledgersg_app`, `SELECT USING (true)` policy, fresh-boot seed). Census moves `45/150 → 46/151`. | **Clean — No regression.** Closes `_18_1#M08` arm 2 / `_18_5#M09` arm 2. |
| `716076a1` / `2e5a634a` | P245 (`v1.2.84`) | Added `linked_payment_id`, `linked_bank_transaction_id`, `linked_journal_entry_id`, `linked_at`, `linked_by` + `chk_settlement_cash_one_evidence` + 3 duplicate-reuse partial unique indexes + `gst.enforce_allocation_append_only()` cash-linkage carve-out. Census holds `46/151`. | **Clean — No regression** (carve-out preserves amount/date/ref immutability via `to_jsonb` diff). |
| `fcc551e7` | P249 (`v1.2.85`) | Added `gst.invoicenow_coverage_document` + `trg_invoicenow_coverage_updated_at` + `ENABLE`/`FORCE RLS` + 3 org-scoped policies (no DELETE) + `trg_audit_invoicenow_coverage` + `audit.append_event` whitelist entry. Census moves `46/151 → 47/154`. | **Clean at DDL level** (application wiring defect tracked as `LSG19-H03`). |
| `30151273` | P251 (`v1.2.86`) | Added `core.session_revoke` (`UNIQUE (user_id, sid)`) + `ENABLE`/`FORCE RLS` + 3 user-scoped policies (`user_id = core.current_user_id()`) + `trg_audit_session_revoke` + `REVOKE DELETE`. Census moves `47/154 → 48/157`. | **DDL sound, but RLS assumption broken at `/auth/refresh/` (`LSG19-H02`).** |
| `63732e56` | P252 | Updated comments on `request_hash` (`409` → `400`). | **Clean — Docs only.** |
| `cff58f38` | P253 (`v1.2.87`) | Added `core.totp_device.skipped_window_start TIMESTAMPTZ` + fresh-boot seed `'1.2.87'`. Census holds `48/157`. | **Clean — No regression.** |

### 3.2 Static Schema Invariants Executed at HEAD (`858999d5`)

- **Line/Byte Count:** 12,640 lines / 690,109 bytes; top banner (`v1.2.87`) and end banner (`v1.2.87`) match (**Verified**).
- **Removed Lines `52341b49..HEAD`:** Exactly `1` line removed (`- ('core', 'filing_break_glass')` during whitelist extension — **Verified**).
- **Adjacent-Literal Missing-Comma Scan:** `0` constraint/values defects (`3` multi-line string literals are inside `COMMENT ON VIEW` and seed descriptions — **Verified**).
- **RLS & FORCE RLS:** `24` tables have `ENABLE ROW LEVEL SECURITY`; `23` have `FORCE ROW LEVEL SECURITY` (`core.schema_rung_history` is the sole non-forced table, which is global read-only metadata with `USING (true)` and `REVOKE INSERT/UPDATE/DELETE/TRUNCATE`); `82` `CREATE POLICY` statements across those `24` tables (**Verified**).
- **`SECURITY DEFINER` Functions:** All `14` `SECURITY DEFINER` blocks have pinned `search_path` (`pg_catalog, ...` or `core, pg_temp`), and `REVOKE EXECUTE ... FROM PUBLIC` + `GRANT EXECUTE ... TO ledgersg_app` are explicitly enforced (**Verified**).
- **PG 15.19 Fail-Closed Execution Check:** Attempting to load `database_schema.sql` into local PostgreSQL 15.19 raised `ERROR: LedgerSG requires PostgreSQL 16 or higher. Current version: 15.19` at line 83 with `ON_ERROR_STOP=1` (**Verified**). Fresh PG 16/17 load remains **Unverifiable** in this sandbox.

---

## 4. MFA & Authentication Audit

### 4.1 Verified Controls (`P243`, `P251`, `P253`, `P254`)
- **Monotonic Security Epoch (`core.app_user.token_version`, P243):** Both `generate_tokens` and `refresh_access_token` stamp `tv`; `refresh_access_token` linearizes under `select_for_update()` on `AppUser` in the same lock order as `_blacklist_all_user_tokens` (`app_user` → `OutstandingToken`), closing the same-second cutoff survival (`_18_*#M01`) and refresh mint-span race (`_18_*#M02`) (**Reasoned** from source; `tv=0` observed live in `E02a`).
- **One-Shot TOTP Future-Skew Exception (`skipped_window_start`, P253):** `_replay_refused` (`mfa_service.py:289-333`) and `_record_success` (`423-494`) allow the jumped-over current window (`now_counter`) to verify **once** after a `+1` skew login without lowering `last_used_counter`, clearing `skipped_window_start` atomically (**Reasoned**).
- **Recovery Code Peppering & Legacy Force-Re-Mint (`P253` + `P254`):**
  - `_consume_recovery_code` (`mfa_service.py:496-591`) supports dual-read (`HMAC-SHA-256` with `MFA_RECOVERY_PEPPER` + plain `SHA-256`) and revokes outstanding pre-P145 10-char legacy siblings (`created_at < _P145_CUTOVER`) upon legacy use.
  - `ledgersg.E100` (`production.py:740-801`) refuses production boot if `MFA_RECOVERY_PEPPER` is `< 32` chars or if active recovery rows exist with no pepper (**Reasoned**).
- **Email Verification Atomic Consume (`P243`):** `confirm_email_verification` (`auth_service.py:1401-1408`) uses conditional `UPDATE ... WHERE used_at IS NULL` (**Reasoned**).

### 4.2 Auth / MFA Defects Identified
1. **`LSG19-H02` (High — Verified Live):** `core.session_revoke` `FORCE RLS` silently defeats `SessionRevoke` check in `auth_service.refresh_access_token` under `ledgersg_app`.
2. **`LSG19-M03` (Medium — Verified at Source):** `_emit_account_audit(..., critical=True)` in `unlock_member_account` ignores `critical` and swallows exceptions.
3. **`LSG19-L04` (Low — Verified at Source):** Consecutive `+1` future-skew TOTP logins without an intervening normal login will not set `skipped_window_start` on the second jump.

---

## 5. GST & InvoiceNow Regulatory Compliance Audit

| Area | Status | Evidence |
|---|---|---|
| **Tax Rates & Statutory Immutability** | **Aligned** | Effective-dated `9%` (`SR`, `TX`, `RS`, `BL`, `TX-E`, `TX-RE`), `8%`, `7%` bands; `POST /gst/calculate/` strict fields enforced (`400`, `E04a`). |
| **F5 Mixed-Supply, CN Netting & BCRS** | **Aligned** | Verified in `E03c2` (Demo P&L `1300.00` = F5 Box 1 = TB balanced `1853.00`) and `E05b` (Org A YTD `2459.99` nets Jan & Dec CNs and excludes BCRS `1.00`). |
| **F8 Final Return (>S$10k Retained Assets)** | **Aligned** | Verified live in `E06b`: `POST /gst/returns/create-f8/` + `10000.01` asset (`input_tax_claimed=True`) auto-routed `box1=10000.0100`, `box6=900.00`, `box8=900.00`. |
| **Sole-Filer Strict Four-Eyes & Break-Glass** | **Aligned (w/ M05)** | Verified live in `E06`: sole-filer `file/` refused `400`, break-glass created `201`, duplicate refused `400`, filing succeeded `200`. Self-review refused (`M05` wording/shell caveat remains). |
| **UEN Lifecycle & Statutory Gate** | **Aligned (w/ M05)** | `PENDING` UEN refused `file/` (`400 uen_claim_unverified`) when `require_verified_uen_filing=True` (`E05g`), allowed when `False` with `uen_claim_status: "PENDING"` receipt (`E05h`). |
| **Settlement Ledger (`P239` / `P243` / `P245`)** | **Broken at Link-Cash Endpoint (`H01`)** | Idempotency payload mismatch (`400`, `E05i`) and double-reversal refusal (`400`, `E05k`) work; **but `POST .../link-cash/` crashes 500 on every request (`LSG19-H01`)** and cash-shortfall logic (`LSG19-M04`) is flawed. |
| **Dashboard Metrics (`revenue_mtd` / `current_turnover`)** | **Defective (`M01`)** | `revenue_mtd` (`500.00` vs `300.00`) and `current_turnover` (`2759.99` vs `2459.99` on Org A; `1500.00` vs `1300.00` on Demo) omit `OVERDUE` and fail to net `SALES_CREDIT_NOTE` (`E03c`, `E05b`). |
| **GST Deadlines** | **Aligned** | `GET /gst/returns/deadlines/` returns `missing_periods` (`11` on Demo, `E03e`) and drops lower bound for overdue unfiled returns. |
| **InvoiceNow Coverage & Peppol (`P249` / `P250` / `P251`)** | **Defective (`H03`, `H06`, `M02`)** | `build_coverage_ledger()` is never invoked (`E05d` returned 0 rows despite approved invoice+CN); `POST` crashes 500 on bad date (`E05e`); `PeppolSettingsSerializer` cannot set AP URL/key/`legalEntityId`; C5/IRAS activation unverified. |

---

## 6. Findings — Ordered by Severity

### Critical Findings

#### `LSG19-C01` — Live JWTs Validate Against Repository-Published `Z_SANDBOX_SECRET_KEY` Fallback *(Dev-posture — Ignored per Owner Standing Instruction)*
- **Location:** `docker/run_z_sandbox_tests.sh:62`, `docker/docker-compose-z-dev-sandbox.yml`, `apps/backend/config/settings/base.py`.
- **Evidence:** Offline HMAC-SHA256 verification of our freshly issued live access token (`E02a`) matched the published runner fallback (`fallback_hmac_match=True`).
- **Impact:** Anyone reading the public repo can forge HS256 JWTs (`sid`, `tv`, `user_id`) for any tenant/user on the mirror.
- **Recommended Fix:** Gate tunnel hostnames with Cloudflare Access, remove the fallback default, inject high-entropy key material, reject all published literals on startup, and rotate all sessions.
- **Confidence:** **Verified** (executed `E02a`).

---

### High Findings

#### `LSG19-H01` — `POST .../allocations/{allocation_id}/link-cash/` Crashes with HTTP 500 on Every Request
- **Location:** `apps/backend/apps/gst/views.py:579-616` (`GSTAllocationLinkCashView.post`), `apps/backend/apps/gst/urls.py:88-90`.
- **Description:** The URL pattern uses `<uuid:org_id>`, `<uuid:return_id>`, and `<uuid:allocation_id>`, so Django passes `uuid.UUID` objects to `post()`. Lines 610–611 call `uuid_mod.UUID(org_id)` and `uuid_mod.UUID(allocation_id)`, which raises `TypeError` / `AttributeError` (`'UUID' object has no attribute 'replace'`) on every call. Additionally, `return_id` is ignored when calling `link_cash_evidence`.
- **Evidence:**
  - Source: `apps/gst/views.py:610-611`: `org_id=uuid_mod.UUID(org_id), allocation_id=uuid_mod.UUID(allocation_id)`.
  - Live E2E (`E05j` & `/tmp/e2e_probe_500.py`): `POST /api/v1/{org_a}/gst/returns/{ret_id}/allocations/{al1_id}/link-cash/` returned **`500 {"error":{"code":"internal_error","message":"An internal server error occurred"}}`** on valid `payment_id` payloads.
  - Test gap: `tests/gst/test_settlement_cash_linkage_p245.py` calls `GSTReturnService.link_cash_evidence` directly, never the view.
- **Impact:** Completely breaks the P245 cash-linkage API and P246 `SettlementDialog` "Link Cash" UI feature in production.
- **Recommended Fix:** Remove `uuid_mod.UUID(...)` wrappers (pass `org_id` and `allocation_id` directly, or coerce via `UUID(str(...))`), pass `return_id` into `link_cash_evidence` to enforce return ownership, and add HTTP-level `APIClient.post` tests to `test_settlement_cash_linkage_p245.py`.
- **Confidence:** **Verified** (executed live + inspected source).

#### `LSG19-H02` — P251 `core.session_revoke` Refresh Fence Silently Bypassed by `FORCE RLS` Under `ledgersg_app`
- **Location:** `apps/backend/apps/core/services/auth_service.py:530-543`, `apps/backend/common/middleware/tenant_context.py:106-110`, `apps/backend/database_schema.sql:12562-12586`.
- **Description:** `POST /api/v1/auth/refresh/` is `AllowAny` without a `Bearer` token, so `TenantContextMiddleware` leaves `app.current_user_id` unset (`NULL`). `core.session_revoke` has `FORCE ROW LEVEL SECURITY` requiring `user_id = core.current_user_id()`. Under the serving role `ledgersg_app`, `SessionRevoke.objects.filter(user_id=..., sid=...).exists()` evaluates `user_id = NULL` → `False`, hiding all revocation rows.
- **Evidence:**
  - Live E2E (`E02b`–`E02e`): Logged in S1 `(A1, R1)`, refreshed to `(A2, R2)`, logged out S1 with `R1`. `A2` on `/auth/me/` returned `401 access_revoked` (`E02c`), **but `POST /api/v1/auth/refresh/` with `R2` (same logged-out `sid`) returned `200 OK` (`resurrected=True`) and minted a fresh token pair (`E02d`)**. Even `R1` returned generic `validation_error` (`BlacklistedToken`) instead of `refresh_revoked` (`E02e`).
- **Impact:** A retained/unblacklisted refresh token in a logged-out session lineage resurrects the logged-out session despite P251 (`v1.2.86`). The test suite missed it because `pytest` runs as superuser `ledgersg` (bypassing `FORCE RLS`).
- **Recommended Fix:** Set transaction-local `SELECT set_config('app.current_user_id', %s, true)` inside `transaction.atomic()` in `refresh_access_token` before querying `SessionRevoke` (mirroring `mfa_service.set_login_user_context`, P179) — or query via a `SECURITY DEFINER` helper — and add an `rls_smoke` / `ledgersg_app` HTTP regression test that logs out with `R1` and asserts `R2` returns `401 refresh_revoked`.
- **Confidence:** **Verified** (executed live + inspected source).

#### `LSG19-H03` — P249 `build_coverage_ledger()` Is Unwired in Production & Peppol AP Settings Cannot Be Configured via API
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:70-163`, `apps/backend/apps/peppol/views.py:306-416`, `apps/backend/apps/peppol/serializers.py:8-16`.
- **Description:**
  1. `build_coverage_ledger(org, gst_return)` is only called in `tests/peppol/test_coverage_service_p249.py` — never in `InvoiceNowCoverageView.get`, `return_service`, `InvoiceService`, or Celery tasks. Approved invoices, credit notes, and Peppol transmissions never populate `gst.invoicenow_coverage_document`.
  2. `PeppolSettingsSerializer` only accepts `enabled`, `participant_id`, `auto_transmit`, `access_point_provider`, and `retry_attempts` — there is no API field for `access_point_api_url`, `access_point_api_key`, or `access_point_legal_entity_id`.
  3. In `coverage_service.py`: `_earlier_of(doc.due_date, ...)` will crash with `TypeError` when `InvoiceDocument.due_date` is `NULL`; `_supply_type` maps `ES`/`OS`/`RS` documents to `ZERO_RATED`; and `build_coverage_ledger` filters by `issue_date` instead of `COALESCE(tax_point_date, issue_date)`.
- **Evidence:**
  - `grep_files` confirms 0 non-test callers of `build_coverage_ledger`.
  - Live E2E (`E05d`): After approving a mixed `SALES_INVOICE` + `SALES_CREDIT_NOTE` in Jan-2026 and computing F5, `GET /peppol/invoice-now-coverage/?return_id={ret_id}` returned **`rows=0`**.
  - Live E2E (`E05f`/`E05g`): `PATCH /peppol/settings/` returned `200`, yet `ap_configured` stayed `False` and `send-invoicenow/` refused `"InvoiceNow is not configured"`.
- **Impact:** The InvoiceNow coverage ledger shows 0 system documents in real usage, and organisations cannot configure Storecove/Peppol AP credentials through the API/UI.
- **Recommended Fix:** Invoke `build_coverage_ledger` on F5 generation/recompute and/or idempotently on `coverage_position` (guarded for P144 `SET TRANSACTION READ ONLY` on GET, or triggered on invoice approval/transmission); guard `doc.due_date or doc.issue_date`; fix `_supply_type` via tax-code classification; expose write-only `access_point_api_key`, `access_point_api_url`, and `access_point_legal_entity_id` on `PeppolSettingsSerializer`.
- **Confidence:** **Verified** (executed live + inspected source).

#### `LSG19-H04` — Internet-Facing Development Serving & Plaintext Transport *(Dev-posture — Ignored per Owner Standing Instruction)*
- **Location:** `docker/docker-compose-z-dev-sandbox.yml`, `apps/backend/config/settings/development.py`, live tunnel.
- **Evidence:** Verified live in `E01b` (plain HTTP `/health/` returns 200 without redirect), `E01c` (web `/` includes dev/HMR markers and `unsafe-eval` CSP), `E01e` (Django DEBUG 404 URLconf), `E01f` (`/admin/login/` 200), `E02a` (cookies lack `Secure`, 3600s access TTL).
- **Recommended Fix:** Serve `config.settings.production` (`DEBUG=False`), standalone `next start`, HTTPS-only redirect + HSTS, `Secure` cookies, enforcing CSP, and Cloudflare Access gating.
- **Confidence:** **Verified**.

#### `LSG19-H05` — Deterministic Shared Owner Credential Without MFA *(Dev-posture — Ignored per Owner Standing Instruction)*
- **Location:** `scripts/bootstrap_demo_substrate_session40.sh`, live `demo@ledgersg.sg`.
- **Evidence:** Verified live (`E02a`, `E03b`): `demo@ledgersg.sg` is Owner of `Ledger Demo Pte Ltd` with `mfa: {"enabled": false, "pending": false}`.
- **Recommended Fix:** Gate behind Cloudflare Access and use disposable per-reviewer accounts with MFA enabled.
- **Confidence:** **Verified**.

#### `LSG19-H06` — InvoiceNow 2026 Regulatory Scope & Accredited Sandbox Gap
- **Location:** `apps/backend/apps/peppol/`, `README.md:90, 1824`.
- **Description:** While P249/P250 honestly re-scoped `README.md` and added `gst.invoicenow_coverage_document` + `CoverageDialog`, the compliance promise for 1 Apr 2026 voluntary registrants (covering sales, purchases, and non-Peppol data by the earlier of filing/due date) remains incomplete until `LSG19-H03` is fixed and an accredited Storecove/IRAS C5 sandbox round-trip is executed.
- **Confidence:** **Verified** at source & live API (`E05d`, `E05f`).

---

### Medium Findings

#### `LSG19-M01` — Dashboard `query_revenue_mtd` & `query_gst_threshold_status` (`current_turnover`) Omit `OVERDUE` and Fail to Net Credit Notes
- **Location:** `apps/backend/apps/reporting/services/dashboard_service.py:229-242` (`query_revenue_mtd`), `420-448` (`query_gst_threshold_status`).
- **Evidence:** P243 updated `query_revenue_ytd` (lines 253–272) to include `OVERDUE` and subtract `SALES_CREDIT_NOTE`, but missed both sibling methods. Live proof: Demo Org `revenue_ytd = SGD 1,300.00` vs `current_turnover = SGD 1,500.00` (`E03c`); Org A `revenue_ytd = SGD 2,459.99` vs `revenue_mtd = SGD 500.00` (should be `300.00`) and `current_turnover = SGD 2,759.99` (should be `2,459.99`) (`E05b`).
- **Impact:** S$1M GST registration threshold monitoring (`query_gst_threshold_status`) and MTD revenue overstate turnover when credit notes exist and undercount when invoices become `OVERDUE`.
- **Recommended Fix:** Apply the exact `query_revenue_ytd` netting + `OVERDUE` status filter (or GL revenue query) to both `query_revenue_mtd` and `query_gst_threshold_status`, with regression tests.
- **Confidence:** **Verified** (executed live + inspected source).

#### `LSG19-M02` — `InvoiceNowCoverageView` Crashes 500 on Malformed Input & Uses Non-Standard Error Envelope
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:165-250`, `apps/backend/apps/peppol/views.py:345-416`.
- **Evidence:**
  1. Live E2E (`E05e`): `POST /peppol/invoice-now-coverage/` with `"document_date": "not-a-date"` returned **HTTP 500** (`ValueError`). Unvalidated `submitted_at`, `net_amount`/`gst_amount` (`InvalidOperation`), `channel`/`supply_type` (`IntegrityError`), and non-UUID `return_id` (`django.core.exceptions.ValidationError`) also crash 500.
  2. `CoverageError` returns `{"detail": ..., "code": ...}` (`views.py:366`) instead of LedgerSG's `{"error": {"code": ..., "message": ...}}` envelope.
  3. `_get_return` raises `UnauthorizedOrgAccess` (403) instead of 404/400 when `return_id` is not found or no open return exists, and `declare_document` only blocks `FILED` (not `AMENDED` or `EXPIRED`).
- **Recommended Fix:** Introduce a DRF serializer for `InvoiceNowCoverageView.post`, raise `common.exceptions.ValidationError` / `ResourceNotFound`, and block `FILED`/`AMENDED`/`EXPIRED` declarations.
- **Confidence:** **Verified** (executed live + inspected source).

#### `LSG19-M03` — `_emit_account_audit(..., critical=True)` Fails Open in `unlock_member_account`
- **Location:** `apps/backend/apps/core/services/auth_service.py:1090-1119` (`_emit_account_audit`), `1456` (`unlock_member_account`); `apps/backend/tests/security/test_account_audit_edges_p243.py:129-133`.
- **Evidence:** `_emit_account_audit(user, action, *, critical=False)` accepts `critical` (added in P243), **never passes `critical=critical` to `AuditEventLog.emit(...)`**, and still swallows all exceptions in `except Exception: logger.warning(...)`. `test_account_audit_edges_p243.py` mocked `_emit_account_audit` itself instead of `AuditEventLog.emit`, masking the bug.
- **Impact:** An admin account unlock succeeds without an `ACCOUNT_UNLOCKED` audit row if audit emission fails.
- **Recommended Fix:** Pass `critical=critical` to `AuditEventLog.emit` and re-raise when `critical=True` (matching `mfa_service._emit_mfa_audit`), and update `test_account_audit_edges_p243.py` to patch `AuditEventLog.emit`.
- **Confidence:** **Verified** at source.

#### `LSG19-M04` — P245 Settlement Cash Linkage Ignores Payment Amount Shortfalls & Mislabels Unpaid Returns
- **Location:** `apps/backend/apps/gst/services/return_service.py:4655-4674`, `4808-4853`.
- **Evidence:**
  1. `get_settlement_position` computes `linked_sum` from `a.amount` (allocation amount) instead of `evidence_amount`, so linking a S$1.00 payment to a S$1,000.00 allocation marks `CASH_RECONCILED` with `unlinked_amount = 0.00` and `unmatched_cash = 0.00`.
  2. When `not linked_rows`, `cash_state` unconditionally returns `"DECLARED_SETTLED"` even when `state == "OUTSTANDING"` or `"PARTIAL"`.
  3. Currency check in `link_cash_evidence` covers `payment_id` only, omitting `bank_transaction_id` (`BankAccount.currency`).
  4. `rows` query omits `.select_related("linked_payment", "linked_bank_transaction")` (N+1 queries).
- **Recommended Fix:** Compute reconciled cash from `min(a.amount, evidence_amount)` (surfacing shortfalls explicitly), return `"UNPAID"`/`"UNLINKED"` when `not linked_rows` on unpaid returns, check `bank_transaction.bank_account.currency`, and `.select_related` linked FKs. *(Note: Blocked live verification by `LSG19-H01`.)*
- **Confidence:** **Verified** at source.

#### `LSG19-M05` — Break-Glass Review & UEN Verification Remain Operator-Shell Workflows
- **Location:** `apps/backend/apps/core/services/filing_break_glass_service.py:348-401`, `apps/backend/apps/core/management/commands/{filing_break_glass_admin,uen_claim_admin}.py`.
- **Evidence:** P243 closed self-review (`reviewer_same_as_creator`) and re-review overwrite (`break_glass_already_reviewed`), and P247/P248 added `UenClaimCard` and `BreakGlassCard` UI surfaces. However, review/verification still rely on CLI `--as-user` commands, ACTIVE break-glass grants work prior to review with no overdue-review escalation, and `require_verified_uen_filing` defaults to `False`.
- **Confidence:** **Verified** at source.

#### `LSG19-M06` — Development Envelope Keys (`MFA_ENCRYPTION_KEY`, `AP_ENCRYPTION_KEY`) *(Dev-posture — Ignored per Owner Instruction)*
- **Location:** `apps/backend/config/settings/development.py:34-37`.
- **Evidence:** Fixed dev Fernet keys active on dev mirror (`MFA_RECOVERY_PEPPER` defaults empty in dev; `ledgersg.E100` enforces `>=32` chars in production when recovery rows exist).
- **Confidence:** **Verified** at source.

#### `LSG19-M07` — Rung Apply-Script Fallback Path & `schema_rung_history` RLS Force Hygiene
- **Location:** `scripts/apply_p253_rung.py:47-49`, `apps/backend/database_schema.sql:9939`.
- **Evidence:** `apply_p253_rung.py` falls back to `Path.home() / "pg/root/usr/lib/postgresql/17/bin"` instead of `shutil.which("psql")` when `PG_BIN` is unset (unlike `_stamp_schema_rung.py` which uses `which psql`), and `apply_p*_rung.py` uses `ON CONFLICT DO NOTHING` on `fresh-boot` rows requiring a separate `_stamp_schema_rung.py` pass. `core.schema_rung_history` has `ENABLE ROW LEVEL SECURITY` without `FORCE` (benign given `USING (true)` + `REVOKE WRITE`).
- **Confidence:** **Verified** at source.

---

### Low & Informational Findings

- **`LSG19-L01` (Low — Verified):** `apps/web` Vitest stderr logs React `not wrapped in act(...)` warnings (`contact-picker.test.tsx`, `auth-provider-completion.test.tsx`) and Radix `DialogContent` missing `DialogTitle`/`aria-describedby` warnings (`banking/__tests__/page.test.tsx`), though all 1,343 tests pass.
- **`LSG19-L02` (Low — Verified Live & Source):** `GET /api/v1/organisations/` (`OrganisationListCreateView.get`) returns soft-deleted (`is_active: False`) organisations alongside active ones (`E07b`).
- **`LSG19-L03` (Low — Verified Live):** Public `/health/` reports `build_sha: "18d84a70"` (P254), trailing repo HEAD (`858999d5`) by 4 commits (`7a1223e2`, `65eaa15a`, `d7f7a25d`, `858999d5`), even though `E05f` suggests `7a1223e2`'s `is_configured` fix is live.
- **`LSG19-L04` (Low — Verified at Source):** In `mfa_service._record_success`, `is_future_jump` requires `device.skipped_window_start is None`; if a user triggers a `+1` skew jump and never uses the current-window exception, a later `+1` jump will not record `skipped_window_start` until a normal verify clears it.
- **`LSG19-I01` (Informational — Scope Limits):** Local sandbox has Python 3.11.2, PostgreSQL 15.19, no Docker daemon, and no headless Chromium. Therefore `pytest` (4,434), `ruff`, `mypy`, `rls_smoke`, fresh PG 16/17 DDL load, and interactive browser DOM automation are **Unverifiable** in this environment.

---

## 7. Prior Audit Reconciliation (`docs/Independent_Code_Review_Audit_Report_2026-12-18_{1..5}.md`)

| Prior Finding Family | Prior IDs (`_18_1`..`_18_5`) | Status at HEAD (`858999d5`) & Live (`18d84a70`) | Evidence & Reconciliation Notes |
|---|---|---|---|
| **Published JWT signing key fallback** | All 5 reports `C01` | **OPEN** *(Dev-posture — Ignored per Owner)* | `E02a`: offline HMAC match verified live on `18d84a70` (`LSG19-C01`). |
| **Internet-facing dev serving / HTTP / cookies** | All 5 reports `H01` | **OPEN** *(Dev-posture — Ignored per Owner)* | `E01b/c/e/f`, `E02a` verified live (`LSG19-H04`). |
| **Shared published Owner credential, MFA off** | All 5 reports `H02` | **OPEN** *(Dev-posture — Ignored per Owner)* | `E02a`, `E03b` verified live (`LSG19-H05`). |
| **InvoiceNow purchases/non-Peppol/C5 scope** | `_18_1/2/3/5-H03`, `_18_4` carried | **PARTIAL / DEFECTIVE** | P249/P250 added `gst.invoicenow_coverage_document`, `CoverageDialog`, and honest `README.md` scoping, **but `build_coverage_ledger()` is never called (`E05d`) and Peppol AP fields cannot be configured via API** (`LSG19-H03`, `H06`). |
| **Same-second revocation survival (`_pre_cutoff`)** | `_18_1/2/3/5-M01`, `_18_4` carried | **CLOSED** | P243 `v1.2.82` `core.app_user.token_version` exact-match epoch (`E02a` confirms `tv` claim live). |
| **Refresh mint-span cutoff race** | `_18_1/2/3/5-M02`, `_18_4` carried | **CLOSED AT SOURCE** | P243 `refresh_access_token` `select_for_update()` lock + matching lock order in `_blacklist_all_user_tokens`. |
| **Access token survives logout** | `_18_4#M01` | **PARTIAL (RLS Regression on Refresh)** | P251 `v1.2.86` `core.session_revoke` blocks `A2` (`401 access_revoked`, `E02c`) and isolates S2 (`E02f`), **but `FORCE RLS` hides `SessionRevoke` on `/auth/refresh/`, allowing sibling `R2` to resurrect the session (`E02d`, `LSG19-H02`)**. |
| **Settlement cash/GL linkage** | `_18_1/2/5-M03`, `_18_3#M02` | **PARTIAL / BROKEN ENDPOINT** | P245 `v1.2.84` + P246 UI landed, **but `POST .../link-cash/` crashes HTTP 500 (`LSG19-H01`)** and shortfall/unpaid state logic is flawed (`LSG19-M04`). |
| **Settlement idempotency payload blindness** | `_18_1/2/5-M04`, `_18_3#M02`, `_18_4#M05` | **CLOSED & VERIFIED LIVE** | P243 `v1.2.82` `request_hash` + P252 alignment: `E05i` confirmed `400 idempotency_payload_mismatch` on changed amount. |
| **Settlement double-reversal DB backstop** | `_18_3#M06`, `_18_4#M05`, `_18_5#M05` | **CLOSED & VERIFIED LIVE** | P243 `v1.2.82` `uq_settlement_allocation_reverses` + `E05k` confirmed `400 allocation_not_correctable` on double-reversal. |
| **Break-glass self-review & bare catch** | `_18_1/2/5-M05`, `_18_3#M03`, `_18_5#M06` | **PARTIAL (Code Closed, Shell Attestation Open)** | P243 blocked self-review/re-review and narrowed `IntegrityError`; P248 added `BreakGlassCard`; CLI `--as-user` attestation remains (`LSG19-M05`). |
| **UEN statutory gate & `SKIP LOCKED` sweeper** | `_18_1/2-M06`, `_18_3#M05`, `_18_5#M07/M08` | **CLOSED & VERIFIED LIVE** | P243 `require_verified_uen_filing` (`E05g`), `uen_claim_status` receipt (`E05h`), `SKIP LOCKED` sweeper (`v1.2.82`), P247 `UenClaimCard`, P251 Peppol gate. |
| **Storecove `legalEntityId` validation** | `_18_1#M07`, `_18_3#M09`, `_18_5#M11` | **PARTIAL** | P243 made `is_configured` provider-aware (`legal_entity.isdigit()`), but `PeppolSettingsSerializer` still cannot set `legalEntityId`/API key via HTTP (`LSG19-H03`). |
| **Migration ledger & rung portability** | `_18_1/2/3-M08`, `_18_5#M09` | **SUBSTANTIVELY CLOSED** | P243 env-parameterized apply scripts + P244 `v1.2.83` `core.schema_rung_history` + `E111` boot check (minor `apply_p253` `PG_BIN` fallback note `LSG19-M07`). |
| **Missing P239/P240/P241 web UI** | `_18_3#M04`, `_18_5#M12` | **CLOSED (with `H01` runtime blocker)** | P246 `SettlementDialog`, P247 `UenClaimCard`, P248 `BreakGlassCard`, P250 `CoverageDialog` landed in `apps/web` (Vitest 1,343 passed; `SettlementDialog` Link Cash blocked by `LSG19-H01`). |
| **Dashboard revenue YTD / OVERDUE / CN** | `_18_4#M03` | **PARTIAL** | P243 fixed `query_revenue_ytd` (`1300.00` on Demo), **but missed `query_revenue_mtd` and `query_gst_threshold_status`** (`LSG19-M01`). |
| **GST deadlines overdue / missing periods** | `_18_4#M04` | **CLOSED & VERIFIED LIVE** | P243 dropped `>= today` bound & added `missing_periods` (`E03e`). |
| **Zeroed Box 18/20 on live FILED F5** | `_18_2#M10` | **BY DESIGN (False Positive)** | Non-IGDS orgs intentionally keep Boxes 18–21 at 0 per IRAS 15-box rules (confirmed in `REMEDIATION_PLAN_2026-12-18_P243.md`). |
| **Email verify race & unlock critical audit** | `_18_3#M10`, `_18_5#M13` | **PARTIAL** | `confirm_email_verification` atomic `used_at__isnull=True` closed; `unlock_member_account` `critical=True` is **inert (`LSG19-M03`)**. |
| **Journal min-lines & non-zero total DB backstop** | `_18_4#L01` | **CLOSED AT SOURCE** | P243 `v1.2.82` deferred trigger `journal.enforce_min_two_lines()`. |
| **Unknown query/body params on reports & calc** | `_18_4#L02` | **CLOSED & VERIFIED LIVE** | P243 `/reports/financial/` (`E03d`: `400 unknown_query_param`) & P251 `/gst/calculate/` (`E04a`: `400`). |
| **Login `autocomplete` tokens** | `_18_4#L05` | **CLOSED & VERIFIED LIVE** | `E01d`: `/login/` SSR HTML includes `autocomplete="username"` and `"current-password"`. |
| **TOTP `+1` skew lockout & legacy 10-char codes** | `_18_4#L06` | **CLOSED (w/ `L04` edge)** | P253 `v1.2.87` `skipped_window_start` + legacy force-re-mint; P254 `MFA_RECOVERY_PEPPER` + `E100` boot gate. |
| **Login IP throttle not engaging** | `_18_4#M02` | **CLOSED PER PRIOR LIVE PROOF** | `_18_3` E39 proved 60×401 + 5×429 at dev 60/min budget; `production.py` uses 10/min. |
| **Dev MFA/AP keys, `act()` warnings, doc/banner drift** | `_18_1..5` Low/Med | **PARTIAL** | Schema banners/comments/window bounds (`E110`) closed; `act()` warnings (`L01`) and dev keys (`M06`) remain. |

---

## 8. Executed Verification Ledger

### 8.1 Local Repository & Frontend Gates (Executed on `858999d5`)

| Check | Command / Method | Result | Confidence |
|---|---|---|---|
| **Clone & History** | `git clone` `nordeim/ledgersg.git`, `git log` / `git diff 52341b49..HEAD` | HEAD `858999d5`; `1` line removed in `database_schema.sql` since `v1.2.81` | **Verified** |
| **Schema Static Scans** | Python AST/regex audit of `database_schema.sql` (12,640 lines) | 0 constraint missing-commas; 23/24 `FORCE RLS`; 14/14 `SECURITY DEFINER` `search_path` + `REVOKE PUBLIC` | **Verified** |
| **PG 15.19 Load Attempt** | `initdb` + `psql -v ON_ERROR_STOP=1 -f database_schema.sql` | Exit 3 at line 83: `ERROR: LedgerSG requires PostgreSQL 16 or higher. Current version: 15.19` | **Verified** |
| **Web Dependencies** | `cd apps/web && npm ci --no-audit --no-fund` | Exit 0 (611 packages) | **Verified** |
| **TypeScript Strict** | `npm run typecheck` (`tsc --noEmit`) | Exit 0 (0 errors) | **Verified** |
| **ESLint** | `npm run lint` | Exit 0 (0 errors, 0 warnings) | **Verified** |
| **npm Audit** | `npm audit --omit=dev && npm audit` | 0 vulnerabilities (prod & dev) | **Verified** |
| **Vitest Suite** | `npx vitest run --silent` | **165 files / 1,343 passed** (116.32s) | **Verified** |

### 8.2 Live Public E2E Matrix (`https://ledgersg.jesspete.shop/` & `https://ledgersg-api.jesspete.shop/`)

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01a–g** | HTTPS/HTTP health, web `/` dev markers, `/login/` autocomplete, DEBUG 404, `/admin/login/`, CORS preflight | HTTPS health `200` (`18d84a70`); HTTP `200` no redirect (**H04**); dev markers/HMR (**H04**); `autocomplete` `True`; DEBUG 404 (**H04**); `/admin/` `200` (**H04**); CORS exact allowlist (`Pass`) | **Verified** |
| **E02a–f** | Login JWT claims & HMAC; P251 logout with predecessor `R1` → test `A2`, `R2` (same `sid`), `R1`, and other device `S2` | `fallback_hmac_match=True` (**C01**); `A2` → `401 access_revoked`; **`R2` → `200 OK` resurrected session (`LSG19-H02`)**; `R1` → `401 validation_error`; `S2` → `200 OK` | **Verified** |
| **E03a–e** | Demo Org read-only metrics, P&L, Trial Balance, strict `/reports/financial/`, `/gst/returns/deadlines/` | Demo P&L `1300.00` = `revenue_ytd` `1300.00` = TB balanced `1853.00`, **but `current_turnover` = `1500.00` (`M01`)**; `?report=` → `400`; `deadlines/` has `missing_periods` (11) | **Verified** |
| **E04a–b** | P251 strict `/gst/calculate/` (`is_inclusive: true` vs valid SR `100.00`) | Unknown field → `400`; valid SR `100.00` → `200` (`9.00` / `109.00`) | **Verified** |
| **E05a–k** | Scratch Org A: UEN `PENDING`, mixed F5 + CN + BCRS, dashboard MTD/turnover, `invoice-now-coverage/` GET/POST/bad-date/Peppol settings, UEN gate on File/Peppol, F5 file, settlement fingerprint + double-reversal + **`link-cash/`** | `revenue_mtd=500.00` vs `300.00` & `current_turnover=2759.99` vs `2459.99` (**M01**); `coverage` GET `rows=0` (**H03**); bad date → **`500`** (**M02**); `ap_configured=False` (**H03**); UEN gate blocks File (`400`); idempotency mismatch (`400`) & double reversal (`400`) pass; **`link-cash/` → `500 internal_error` (`LSG19-H01`)** | **Verified** |
| **E06a–b** | Scratch Org B: F8 (`create-f8/`), `10000.01` retained asset, strict 4-eyes block, break-glass create + duplicate block + file | `box1=10000.0100`, `box6=900.00`; 4-eyes block `400`; break-glass `201`; dup `400`; file `200` | **Verified** |
| **E07a–b** | Cleanup of all scratch orgs & session logout | Every `ZZ-AUDIT-P255-*` org soft-deleted (`204`); `Demo Org` untouched; `active_orgs` verified clean | **Verified** |

### 8.3 Unverifiable Locally (Required on PG 17 + Python 3.12+ Docker Host)
- `pytest` (4,434), `ruff`, `mypy`, `pip-audit`, `rls_smoke` (`17/17`), fresh PG 17 `ON_ERROR_STOP` load + held-volume `v1.2.81 → v1.2.87` upgrade, and interactive Chromium Playwright (`86` specs) — run `bash docker/run_z_sandbox_tests.sh` on the Docker host.

---

## 9. Prioritized Remediation Roadmap

| Priority | Target IDs | Action & Acceptance Gate |
|---|---|---|
| **P0 (Immediate Fix)** | `LSG19-H01`, `LSG19-H02` | (1) Remove `uuid_mod.UUID(...)` wrappers in `GSTAllocationLinkCashView.post` (`apps/gst/views.py:610-611`), scope lookup by `return_id`, and add `APIClient.post` HTTP tests; (2) Set `app.current_user_id` via `set_config` in `auth_service.refresh_access_token` (or query `SessionRevoke` via `SECURITY DEFINER`) and add a `ledgersg_app` `FORCE RLS` regression test proving `R2` returns `401 refresh_revoked` after `logout(R1)`. |
| **P0 (Containment)** | `LSG19-C01`, `H04`, `H05` | Before any non-synthetic data: gate both Cloudflare Tunnel hostnames with Access, replace published `Z_SANDBOX_SECRET_KEY` / dev Fernet keys, boot `config.settings.production` + `next start`, enforce HTTPS + `Secure` cookies + `MFA_RECOVERY_PEPPER` (`E100`), and retire shared `demo@ledgersg.sg`. |
| **P1 (Regulatory & Data Truth)** | `LSG19-H03`, `H06`, `M01`, `M02`, `M03`, `M04` | Wire `build_coverage_ledger()` into F5 compute/invoice approval, fix nullable `due_date`/supply-type/tax-point bugs, add serializer validation + standard error envelope on `InvoiceNowCoverageView.post`, expose AP config fields on `PeppolSettingsSerializer`, fix `query_revenue_mtd` & `query_gst_threshold_status`, fix `_emit_account_audit` `critical=True` propagation, and fix P245 cash shortfall & `cash_state` calculation. |
| **P2 (Assurance & Hygiene)** | `LSG19-M05`, `M07`, `L01`–`L04` | Fix `apply_p253_rung.py` `which("psql")` fallback, filter `is_active=True` (or expose `?include_inactive=`) on `/organisations/`, resolve Vitest `act()` / `DialogTitle` warnings, rebuild live mirror to HEAD (`858999d5+`), and run full `docker/run_z_sandbox_tests.sh` + Storecove/IRAS C5 sandbox certification. |

---

## 10. Pre-Mortem & Definition-of-Done Self-Check

- **Pre-Mortem (Top Failure Modes Considered):**
  1. *RLS context omission on unauthenticated auth routes* → Confirmed live via `LSG19-H02` (`SessionRevoke` on `/auth/refresh/`).
  2. *Django `<uuid:...>` path converter double-cast* → Confirmed live via `LSG19-H01` (`GSTAllocationLinkCashView` 500).
  3. *Service-level unit tests masking HTTP/serializer gaps* → Confirmed via `LSG19-H01`, `LSG19-H03`, `LSG19-M02`, `LSG19-M03`.
  4. *Sibling dashboard queries missing credit-note/overdue parity* → Confirmed live via `LSG19-M01`.
- **Self-Check (Mode C):**
  - Cloned repo, reviewed all requested docs & skills, audited `database_schema.sql` commits (`v1.2.81`→`v1.2.87`), MFA, GST, InvoiceNow, and reconciled all 5 prior `2026-12-18_{1..5}` reports: **Yes**.
  - Executed real-world live E2E scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop` without mutating canonical `Ledger Demo Pte Ltd` or `demo@ledgersg.sg` MFA: **Yes**.
  - Zero tracked repo files modified; all claims evidence-tagged (`Verified` / `Reasoned` / `Unverifiable`): **Yes**.
