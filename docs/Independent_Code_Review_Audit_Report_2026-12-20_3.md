# LedgerSG — Comprehensive Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Round Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-20 (UTC) |
| **Operating Mode** | **Mode C — Independent Code Audit / Review with Executed Verification & Live E2E Testing.** Zero tracked application source, schema, test, configuration, or canonical demo records were modified. |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`7b064512466f7bed12ed54a3900ff9a0a68ce2bd`** (P273, `v3.100.6`) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` |
| **Live Build Observed** | `build_sha`: **`2e803f7e`** (P273 container image; `7b064512` is the subsequent mirror deploy/docs commit with no app/schema delta), `version`: `1.0.0`, `status`: `healthy`, `database`: `connected` |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.89** (`12,914` lines, `706,071` bytes; manifest census `48` domain objects / `157` RLS policies) |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14}.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit` (Native CLI Fallback Protocol), `cso` (attacker / boundary / impact / challenge rubric), `verification-and-review-protocol` (Iron Law), `webapp-testing-journey` (expected-vs-observed live contract probes) |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory filing, or held-volume upgrades.** **CONDITIONAL GO for contained synthetic demo use only** (once the `OS`/`OP` F5 compute crash and settlement `REFUND` cash-sign bug are patched and public host access is contained). |
| **Schema Verdict** | **FRESH-LOAD CLEAN AT SOURCE (`v1.2.87` → `v1.2.89` additive only, zero DDL regressions); IN-PLACE UPGRADES BLOCKED** due to unresolved `apply_p243_rung.py` zero-DDL extraction defect (`CRIT-01`) and `apply_p244_rung.py` / `apply_p251_rung.py` non-fatal tip-stamping defects (`HIGH-03`). |

> **Evidence & Confidence Key (per Section 13 & `verification-and-review-protocol`):**
> - **Verified** — directly executed and observed in this audit (`git` diffs, AST/regex static analysis, `apps/web` `npm ci` + `tsc` + `eslint` + `npm audit` + `vitest`, and live HTTP/API E2E scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`).
> - **Reasoned** — traced directly through `7b064512` source code/DDL without local runtime execution of that exact branch.
> - **Assumed** — explicit stated premise.
> - **Unverifiable** — sandbox lacked Python 3.12+ (only Python 3.11.2 available), PostgreSQL 16/17 server/binaries, Docker daemon, `ruff`, `mypy`, and Chromium shared libraries (`libnss3`), so backend `pytest`, `ruff`, `mypy`, `rls_smoke`, PG17 fresh/held-volume upgrade runs, and interactive browser DOM automation could not be executed locally.
>
> *Security hygiene: no JWTs, refresh cookies, session tokens, TOTP seeds, recovery codes, or raw key material are reproduced in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs | Summary |
|---|---:|---|---|
| **Critical** | **2** | **CRIT-01**, **CRIT-02** | **(CRIT-01)** `scripts/apply_p243_rung.py` `_extract()` still stops at the comment banner's closing separator, sending **0 DDL statements** (60 lines of comments only) to `psql` and blocking genuine `v1.2.81` in-place upgrades (**Verified** via script execution against `database_schema.sql`); **(CRIT-02)** *(Dev-posture — owner-acknowledged on sandbox, hard production blocker)* Live JWT access tokens validate via offline HMAC-SHA256 against the repo-published `Z_SANDBOX_SECRET_KEY` fallback (`docker/run_z_sandbox_tests.sh:62`) (**Verified live**). |
| **High** | **4** | **HIGH-01**, **HIGH-02**, **HIGH-03**, **HIGH-04** | **(HIGH-01 NEW REGRESSION)** `build_coverage_ledger()` (`coverage_service.py:341-364`) classifies `OS`/`OP` documents as `OUT_OF_SCOPE` without `exclusion_reason`, triggering PostgreSQL `ck_coverage_exclusion_has_reason` (`v1.2.88` P264) and crashing `POST /gst/returns/{id}/` (F5 compute) with **HTTP 500 `internal_error`** (**Verified live**); **(HIGH-02 NEW)** `GSTReturnService.get_settlement_position` (`return_service.py:4883, 4966-4979`) **adds** `REFUND` allocations positively to `reconciled_cash` and `linked_sum` instead of netting against `PAYMENT`s, inflating `reconciled_cash` from `30.00` to `70.00` and understating `cash_shortfall` as `2.00` instead of `42.00` (**Verified live**); **(HIGH-03)** `apply_p244_rung.py` and `apply_p251_rung.py` omit `--rung-version` (stamping tip `v1.2.89`) and treat stamp failures as non-fatal warnings (**Verified at source**); **(HIGH-04)** *(Dev-posture)* Public API runs `DEBUG=True` (HTML URLconf leak on `/api/*` 404s), serves `/admin/login/` (`200`), accepts plain HTTP (`200`), issues non-`Secure` cookies, and uses a shared password-only Owner account (**Verified live**). |
| **Medium** | **6** | **MED-01** … **MED-06** | **(MED-01 NEW)** Frontend parity gaps across P256–P273: `CoverageDialog` ignores `missing_source_rows`, `extra_source_rows`, `stale_source_rows`, and `ledger_stale` (showing green "all clear" over stale ledgers) and still states the superseded due-date rule; `SettlementDialog` hides `reconciled_cash`/`cash_shortfall` and ignores non-payment links; `InvoiceNowSettingsCard` lacks AP URL/API-key/client-ID/`legalEntityId` inputs (**Verified at source**); **(MED-02 NEW)** `_supply_type()` (`coverage_service.py:185-194`) misclassifies `NA` (Not Applicable) and `ME` (Major Exporter Scheme Import) as `EXEMPT` (**`NA -> EXEMPT` Verified live**); **(MED-03 NEW)** `declare_document()` does not catch `DataError` or bound `net_amount`/`gst_amount` to `NUMERIC(19,4)`, returning **HTTP 500** on numeric overflow (**Verified live**); **(MED-04)** `link_cash_evidence()` omits `BankAccount.currency` check, and `get_settlement_position()` credits `linked_journal_entry_id` without validating cash-account lines (**Reasoned**); **(MED-05)** `dashboard_service.py` sums `total_excl` (document currency) rather than base SGD functional currency for MTD/YTD/threshold turnover (**Reasoned**); **(MED-06)** API `Content-Security-Policy-Report-Only` header vs Web enforcing CSP, plus `django-celery-beat 2.9.0` blocking Django 6.1 upgrade (**Verified**). |
| **Low** | **2** | **LOW-01**, **LOW-02** | **(LOW-01)** `InvoiceNowCoverageView._get_return` default lookup (`exclude(status="FILED")`) can select `AMENDED` or `EXPIRED` returns when `?return_id=` is omitted (**Reasoned**); **(LOW-02)** `apps/web` ESLint emits 4 non-blocking warnings (`react-hooks/incompatible-library` ×2, `@next/next/no-location-assign-relative-destination` ×2) (**Verified**). |
| **Informational** | **2** | **INFO-01**, **INFO-02** | **(INFO-01)** Local `FILED` / `iras_confirmation` and `ap_configured` represent local tracking only — no live myTax submission, C5 activation, or Storecove AP sandbox transmission receipt is verified here; **(INFO-02)** Sandbox runtime boundaries (Python 3.11.2, no PG16/17, no Docker, no Chromium). |
| **Total** | **16** | | **Substantial P263–P273 closures verified live, offset by 2 Critical + 4 High findings (including 1 live F5-compute 500 regression and 1 live settlement-math defect).** |

### 1.2 Key Takeaways: What Changed Between P262 (`25f32ca5`) and P273 (`7b064512`)

1. **Major P263–P273 Remediations Confirmed Live (`2e803f7e`):**
   - **Settlement HTTP View Parity (`P263`, closing `AUDIT-H01`):** `GSTReturnSettlementView.get` now returns all 6 cash-reconciliation fields (`cash_state`, `linked_sum`, `unlinked_amount`, `unmatched_cash`, `cash_shortfall`, `reconciled_cash`) and row-level `linked_*` IDs (`Verified live` in `E19`).
   - **InvoiceNow Supply Classification & Early-Filing Deadlines (`P263`, closing `LSG23-H03` / `AUDIT-H02` / `GST-01` / `GST-02` for `ZR`/`ES`):** `ZR` now classifies as `ZERO_RATED` (`INV-00002`), `ES` as `EXEMPT` (`INV-00003`), pre-filing deadlines use `filing_due_date` (`2026-12-31`), and `file_return` rebuilds coverage so early filing collapses deadlines to `min(filed_at, filing_due_date)` (`2026-12-31 -> 2026-12-20`, `Verified live` in `E15`/`E18`).
   - **Peppol AP Onboarding API (`P263`, closing `LSG23-H04`):** `PeppolSettingsSerializer` and `PeppolSettingsView.patch` now accept HTTPS `access_point_url`, write-only `access_point_api_key` (Fernet-sealed on save), `access_point_client_id`, and numeric `access_point_legal_entity_id`, flipping `is_configured: true` (`Verified live` in `E17`).
   - **Coverage Validation, Provenance, Two-Way Staleness & UI Affordances (`P263`–`P273`):** Bad `?return_id=not-a-uuid` now returns `400 coverage_invalid_return_id` (`Verified live` in `E16`); `submitted_at` without `evidence_ref` now honestly reports `DECLARED` and populates `totals.declared` (`P271`/`P272`, `Verified live` in `E16`); `OUT_OF_SCOPE` with `exclusion_reason: null` refuses `400 coverage_exclusion_reason_required` (`P272`, `Verified live` in `E16`); voiding a source document surfaces `extra_source_rows >= 1` and `ledger_stale: true` (`P268`, `Verified live` in `E15b`); `GET /peppol/invoice-now-coverage/` discloses `return.status` (`P273`).
   - **Inactive Organisations Filter (`P263`, closing `LSG23-H02` / `AUDIT-L01`):** `GET /api/v1/organisations/` excludes `is_active=False` by default and admits `?include_inactive=true` (`Verified live` in `E09`).
   - **MFA Step-Up Unified Clock, `SessionRevoke` RLS Atomicity, `record_allocation` Savepoint & F7 Submission Horizon (`P263`–`P267`):** All four verified closed at source; two-session logout & `SessionRevoke` RLS fence (`E08`) and F7/F8 workflows (`E20`/`E21`) verified live.
2. **Critical & High Gaps Still Open or Newly Introduced:**
   - **P263 + P264 `OS`/`OP` F5 Compute Crash (`HIGH-01`):** Adding `ck_coverage_exclusion_has_reason` in P264 (`v1.2.88`) without setting `exclusion_reason` in P263's `build_coverage_ledger()` breaks `generate_f5()` with **HTTP 500** whenever any `OS` or `OP` document is approved in the period.
   - **`apply_p243_rung.py` Still Extracts Zero DDL (`CRIT-01`):** Despite P259/P260/P263 fixes to `_extraction_guard` and census checks, `_extract()` still halts at the comment header's bottom separator (`database_schema.sql:9815`).
   - **Settlement `PAYMENT + REFUND` Cash Math (`HIGH-02`):** `get_settlement_position` adds `REFUND` cash positively into `reconciled_cash` and `linked_sum`.

---

## 2. Scope, Architecture, Container Topology & Documentation Audit

Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json`, and all five containerization/mirror documents (`docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`).

- **Container & Cloudflare Tunnel Topology (`docker/`):**
  - `docker/docker-compose-z-dev-sandbox.yml` runs 4 services: `db` (`postgres:17-trixie`, initdb loads `apps/backend/database_schema.sql` into both `ledgersg_dev` and `test_ledgersg_dev`), `redis`, `api` (Django `config.settings.development` serving under least-privilege `ledgersg_app` with `FORCE RLS`), and `web` (`next dev`).
  - Cloudflare Tunnel exposes `https://ledgersg.jesspete.shop/` (`:3000`) and `https://ledgersg-api.jesspete.shop/` (`:8000`) with runtime environment knobs (`Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN`, `Z_SANDBOX_TRUSTED_PROXIES`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_SESSION_HINT_DOMAIN`).
  - **Live Sync Status (`Verified`):** `GET https://ledgersg-api.jesspete.shop/health/` returns `build_sha: "2e803f7e"`, matching `docker/README.md` (`P273` refresh at `2e803f7e`, volumes wiped and re-initialized at `v1.2.89`, census `48/157`, backend `4637` / web `1361` / e2e `86`).
- **Documentation Parity Check (`Verified at source`):**
  - `scripts/status_manifest.json` (`backend: 4637`, `web_unit: 1361`, `e2e: 86`, `badge_total: 6084`, `wave: "P273"`), `CHANGELOG.md` (`3.100.6`), `docker/README.md`, `docker/run_z_sandbox_tests.sh` (`4637/1361/86`), and `README.md` are aligned on P273 counts and IGDS Boxes 18–21 gating (closing prior `DOC-01`).
  - **Residual Doc Drift (`MED-01`):** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:173-175` still displays `"the earlier-of deadline (the GST filing date vs the document's own due date)"` in the user-facing dialog description, contradicting the P263 statutory rule (`min(actual filing date, filing due date)`). Also `docker/run_z_sandbox_tests.sh:18` comment says `backend suite (4292)` while line 40 says `4637` (cosmetic comment drift).

---

## 3. Database Schema & Migration Regression Audit (`apps/backend/database_schema.sql`)

### 3.1 Commit-by-Commit Schema Evolution (`v1.2.81` → `v1.2.89`)

Inspected `git diff 25f32ca5..HEAD -- apps/backend/database_schema.sql` (`v1.2.87` → `v1.2.89`) and reviewed prior rungs `v1.2.82` → `v1.2.87`:

| Rung | Wave | Changes in `apps/backend/database_schema.sql` | Regression Verdict |
|---|---|---|---|
| **v1.2.88** | **P264** (`72bc0742`) | Added `gst.invoicenow_coverage_document.is_manual BOOLEAN NOT NULL DEFAULT FALSE` + backfill (`source_document_id IS NULL AND created_by_id IS NOT NULL`), `ck_coverage_exclusion_has_reason`, `ck_coverage_gst_only_standard`, `gst.coverage_guard_manual_evidence()` + `trg_coverage_guard_manual` (`BEFORE UPDATE OR DELETE`), and two bank-identity partial unique indexes (`uq_bank_txn_external_identity`, `uq_bank_txn_reference_identity`). Updated §P249 table/column comments to the P263 statutory deadline rule. | **DDL Clean — Additive Only.** *Note: `ck_coverage_exclusion_has_reason` exposed `HIGH-01` because `build_coverage_ledger()` omits `exclusion_reason` on `OS`/`OP`.* |
| **v1.2.89** | **P265** (`d3f75a3d`) | Replaced `gst.enforce_allocation_append_only()` (last-occurrence discipline) to narrow cash-linkage updates to **ATTACH-ONCE** (NULL → non-NULL once; re-pointing or unlinking refuses at DB). Census holds `48/157`. | **DDL Clean — Additive Guard.** Closes `AUDIT-M04` item 4. |

### 3.2 Static Schema Invariants Executed at HEAD (`7b064512`, Verified)

- **File Metrics & Banners:** `12,914` lines, `706,071` bytes; top banner (`Version: 1.2.89`) and bottom banner (`LedgerSG v1.2.89 — PostgreSQL 16+ Database Initialization`) match.
- **Load Guardrails:** `\set ON_ERROR_STOP on` (line 69) and PostgreSQL 16+ version guard (`server_version_num < 160000`, line 79) intact.
- **RLS & Policy Counts:** `60` `CREATE TABLE` statements (45 domain + framework), `82` `CREATE POLICY`, `25` `ENABLE ROW LEVEL SECURITY`, `24` `FORCE ROW LEVEL SECURITY` (sole non-forced table is global read-only `core.schema_rung_history` with `REVOKE INSERT, UPDATE, DELETE, TRUNCATE` and `SELECT USING (true)`), `48` `SECURITY DEFINER` occurrences.
- **Audit Vocabulary Integrity:** `0` adjacent single-quoted string-literal concatenation defects (`chk_event_log_action` final block has `46` distinct action words).

### 3.3 Apply-Script / Upgrade-Path Defects (`CRIT-01`, `HIGH-03`)

Direct execution of `apply_p243_rung._extract()` against `apps/backend/database_schema.sql` (`PG_BIN=/usr/bin python3 ...`) proves **in-place upgrades from `v1.2.81` remain broken at HEAD**:
- **`apply_p243_rung.py:102-104` (`CRIT-01`):** Extracts from `-- P243. The five-report validation rung` (line 9755) to the first `-- ─────────────` (line 9815) — which is the **closing border of the comment header**, returning `3,699` bytes / `60` lines of **comments only and 0 DDL statements**. The actual P243 DDL (`ALTER TABLE core.app_user ...` through `END $$;`) resides on lines `9817–9902`. Furthermore, `tests/security/test_p243_extraction_fence_p259.py:92-99` pins this buggy fence!
- **`apply_p244_rung.py:99-105` & `apply_p251_rung.py:99-105` (`HIGH-03`):** Both scripts invoke `_stamp_schema_rung.py` **without `--rung-version`** (stamping schema tip `1.2.89` rather than `1.2.83` / `1.2.86`) and print `stamp warning:` without failing if `_stamp_schema_rung.py` exits non-zero. Meanwhile, `apply_p245_rung.py`, `apply_p249_rung.py`, `apply_p258_rung.py`, `apply_p264_rung.py`, and `apply_p265_rung.py` do pass `--rung-version` and fail fatally on stamp errors (`apply_p264_rung.py` and `apply_p265_rung.py` verified clean).

---

## 4. MFA & Authentication Deep Audit

Reviewed `apps/core/services/mfa_service.py` (1,328 lines), `apps/core/services/auth_service.py` (1,583 lines), and `apps/core/views/organisations.py` (858 lines):

1. **TOTP Clock Tolerance & Step-Up Parity (`CLOSED` in P263):** `mfa_service.step_up` (`line 1036`) now invokes `_replay_refused(device, matched)` instead of `matched <= device.last_used_counter`, unifying step-up with login (`skipped_window_start` one-shot exception works on both). `_record_success` (`lines 468-471`) allows a second consecutive `+1` future jump to update `skipped_window_start` when `window_start` advances.
2. **Pre-Auth & Refresh `SessionRevoke` RLS Fence (`CLOSED` in P263 & Verified Live):** `auth_service.refresh_access_token` (`lines 560-566`) now executes `SessionRevoke.objects.filter(...).exists()` **inside** the `with transaction.atomic():` block in the `else` branch, ensuring transaction-local `app.current_user_id` remains active under `FORCE RLS`. Live two-session logout (`E08`) confirmed `logout=200`, `s1_access=401`, retained `R1` & `R2` replay `401`, and `s2_alive=200`.
3. **Token Epoch (`tv`), Recovery Pepper & Account Unlock (`Verified at source`):** `token_version` monotonic bump (`_blacklist_all_user_tokens`) + locked `AppUser` mint (`refresh_access_token`) + `MFA_RECOVERY_PEPPER` dual-read + `ledgersg.E100` + `unlock_member_account` `critical=True` audit forwarding (`auth_service.py:1117, 1468`) are all intact.
4. **Deactivated Organisations Filter (`CLOSED` in P263 & Verified Live):** `OrganisationListCreateView.get` (`organisations.py:105-110`) filters `is_active=True` unless `?include_inactive=true`. Live `E09` confirmed `default_count=1` (`Ledger Demo Pte Ltd` only), `include_inactive_count=3`.
5. **Public Mirror Auth Posture (`CRIT-02` / `HIGH-04`):** Live `E06` confirmed `demo@ledgersg.sg` has MFA disabled (`enabled: false`, 0 passkeys), `refresh_token` and `session_hint` cookies lack `Secure`, and freshly issued access tokens verify against the repo-published fallback `Z_SANDBOX_SECRET_KEY`.

---

## 5. GST Returns, Settlement Ledger, InvoiceNow Coverage & Frontend Parity Audit

1. **GST F5 / F7 / F8 Statutory Mechanics:**
   - **F5 Mixed Supplies, BCRS, Credit Notes & Box 13 (`Verified live` in `E15`):** `SR + ZR + BCRS` + `ZR` + `ES` + `SALES_CREDIT_NOTE` computed exact boxes (`Box 1 = 800.00`, `Box 2 = 800.00`, `Box 3 = 400.00`, `Box 4 = 2000.00`, `Box 6 = 72.00`, `Box 8 = 72.00`, `Box 13 = 2000.00`), excluding BCRS deposit (`2510`) from GST and Box 13.
   - **F7 5-Year Horizon & Lineage (`Verified at source & live` in `E20`):** P267 added `_f7_correction_window_close()` to `file_return` (`return_service.py:2107-2119`), closing the request-vs-submission horizon gap (`GST-04`).
   - **F8 Retained Assets (>S$10k), Strict 4-Eyes, Break-Glass & UEN Gate (`Verified live` in `E21`):** `10,000.01` asset auto-included `Box 1 = 10000.0100` and `Box 6 = 900.00`; `require_verified_uen_filing` blocked `PENDING` UEN (`400 uen_claim_unverified`); strict 4-eyes blocked same-user filing (`400 reviewer_filer_same`); break-glass (`201`) unblocked F8 filing (`200`).
2. **InvoiceNow Coverage & Peppol (`HIGH-01`, `MED-02`, `MED-03`):**
   - **Fixed since P262:** `ZR` -> `ZERO_RATED`, `ES` -> `EXEMPT`, pre-filing deadline = `filing_due_date`, early filing rebuild collapses deadline (`2026-12-31 -> 2026-12-20`), `GET ?return_id=not-a-uuid` -> `400`, timestamp-only declaration -> `DECLARED` + `totals.declared`, voided source -> `extra_source_rows >= 1`, AP onboarding PATCH configures Storecove (`is_configured: true`).
   - **Still Broken / New Defects:**
     - **`HIGH-01` (`OS`/`OP` F5 Compute Crash):** `build_coverage_ledger()` passes `supply_type="OUT_OF_SCOPE"` with `exclusion_reason=None`, violating `ck_coverage_exclusion_has_reason` (`v1.2.88`) and causing HTTP `500` on F5 compute/file.
     - **`MED-02` (`NA`/`ME` Misclassification):** `_supply_type()` classifies `NA` and `ME` (`is_gst_charged=False, rate=0`) as `EXEMPT` (`NA -> EXEMPT` verified live in `E15b`).
     - **`MED-03` (`NUMERIC(19,4)` Overflow 500):** `declare_document()` crashes HTTP `500` on `net_amount = "99999999999999999999.00"` (`Verified live` in `E16`).
3. **Settlement Cash Reconciliation (`HIGH-02`, `MED-04`):**
   - `GSTReturnSettlementView.get` now exposes all cash fields (`Verified live` in `E19`).
   - **`HIGH-02` (`PAYMENT + REFUND` Sign Error):** `get_settlement_position()` adds `REFUND` cash positively to `reconciled_cash` and `linked_sum` (`Verified live` in `E19b`).
   - **`MED-04` Residuals:** `link_cash_evidence()` does not validate `BankAccount.currency`, and `linked_journal_entry_id` assumes `a.amount` without verifying cash-account lines.
4. **Frontend UI Parity Gaps (`MED-01`):**
   - `apps/web` TypeScript (`tsc --noEmit`), ESLint (`0 errors`), `npm audit` (`0 vulnerabilities`), and Vitest (`165 files / 1,361 tests passed`) are all green locally.
   - However, grep & code inspection across `apps/web/src` show **0 references** to `missing_source_rows`, `extra_source_rows`, `stale_source_rows`, `ledger_stale`, `cash_shortfall`, `reconciled_cash`, and `access_point_legal_entity_id`. Mocked Vitest tests passed while UI components lagged behind P256–P270 backend contracts.

---

## 6. Findings Register (Ordered by Severity)

### Critical Findings

#### `CRIT-01` — `apply_p243_rung.py` Still Extracts Zero DDL Statements, Blocking `v1.2.81` In-Place Upgrades
- **Location:** `scripts/apply_p243_rung.py:83-105`; `apps/backend/database_schema.sql:9754-9902`; `apps/backend/tests/security/test_p243_extraction_fence_p259.py:84-114`.
- **Description:** `_extract(sql)` slices from `-- P243. The five-report validation rung` (line 9755) to the first `-- ─────────────` (line 9815). Line 9815 is the bottom border of the comment banner; all executable DDL statements (`ALTER TABLE core.app_user ...`, `ALTER TABLE gst.settlement_allocation ...`, `uq_settlement_allocation_reverses`, `core.release_expired_uen_claims()`, `journal.enforce_min_two_lines()`) sit on lines `9817–9902`. `test_p243_extraction_fence_p259.py:92-99` asserts this comment-only span.
- **Evidence:** Direct execution `PG_BIN=/usr/bin python3 -c "import apply_p243_rung; ..."` returned `len=3699, lines=60` containing strictly `-- ` comment lines and 0 SQL DDL statements (**Verified**).
- **Impact:** Running `apply_p243_rung.py` against a `v1.2.81` database sends comment-only SQL to `psql` (exit 0) and then fails the 4-object postcondition probe (`0 of 4`), blocking the upgrade path.
- **Recommended Fix:** Update `_extract(sql)` to slice from `-- P243. The five-report validation rung` to the trailing `END $$;` (or next `-- ─────────────` **after** `END $$;` / `ALTER TABLE`), update `test_p243_extraction_fence_p259.py` to assert positive DDL presence (`ALTER TABLE`, `CREATE UNIQUE INDEX`, `CREATE CONSTRAINT TRIGGER`) and zero foreign `-- P\d{3}` headers, and test an actual `v1.2.81` → `v1.2.89` upgrade on PG17.
- **Confidence:** **Verified** (extractor output executed against `database_schema.sql`; PG17 runtime upgrade impact **Reasoned**).

#### `CRIT-02` — Live Mirror JWTs Verify Against Repository-Published `Z_SANDBOX_SECRET_KEY` Fallback *(Owner-Acknowledged Dev Posture)*
- **Location:** `docker/run_z_sandbox_tests.sh:62`; `apps/backend/config/settings/base.py` SimpleJWT signing key; live `POST /api/v1/auth/login/`.
- **Description:** The internet-reachable API (`2e803f7e`) signs HS256 JWTs with the fallback literal published in `docker/run_z_sandbox_tests.sh:62`.
- **Evidence:** Live `E06`: offline HMAC-SHA256 verification of a freshly issued `demo@ledgersg.sg` access token against the extracted runner fallback secret returned `hmac_matched_fallback=True` (**Verified live**).
- **Impact:** Anyone reading the public repository can forge valid HS256 JWTs for any `user_id` and `tv` on the live mirror.
- **Recommended Fix:** Gate both public hostnames behind Cloudflare Access, inject a non-public high-entropy `Z_SANDBOX_SECRET_KEY`, revoke all sessions, and reject repo-published fallback literals at startup in non-local profiles.
- **Confidence:** **Verified**.

---

### High Findings

#### `HIGH-01` — Out-of-Scope (`OS`/`OP`) Documents Crash GST F5 Computation & Filing with HTTP 500
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:185-186, 341-364`; `apps/backend/database_schema.sql:12742-12745` (`ck_coverage_exclusion_has_reason`); `apps/backend/apps/gst/services/return_service.py:1576, 2629`.
- **Description:** P263 changed `_supply_type(doc)` to return `"OUT_OF_SCOPE"` for `OS`/`OP` tax codes. P264 (`v1.2.88`) added `CHECK (supply_type <> 'OUT_OF_SCOPE' OR (exclusion_reason IS NOT NULL AND btrim(exclusion_reason) <> ''))` on `gst.invoicenow_coverage_document`. However, `build_coverage_ledger()` never populates `exclusion_reason` in its `update_or_create` `defaults` dictionary, leaving it `NULL`.
- **Evidence:** Live `E15` and `E15c` on `2e803f7e`: creating and approving one `SALES_INVOICE` with tax code `OS`, then calling `POST /api/v1/{org}/gst/returns/{rid}/` returned **HTTP `500 {"error":{"code":"internal_error","message":"An internal server error occurred"}}`** (`ES` and `ZR` in the same test returned `200`). Because `build_coverage_ledger()` runs inside `generate_f5()`'s atomic block, the entire F5 compute rolls back (**Verified live**).
- **Impact:** Any organisation with even one approved `OS` (Out-of-Scope Supply) or `OP` (Out-of-Scope Purchase) document in a GST period is completely blocked from computing or filing its GST F5 return.
- **Recommended Fix:** In `build_coverage_ledger()`, when `supply_type == "OUT_OF_SCOPE"`, derive a non-empty statutory `exclusion_reason` (e.g., `"Out-of-scope supply (tax code OS/OP — outside IRAS GST InvoiceNow scope)"`) — or allow source-derived rows (`is_manual=False`) to record the code-derived reason while preserving user-supplied reasons on manual declarations. Add an integration test running `generate_f5()` + `file_return()` with approved `OS` and `OP` documents.
- **Confidence:** **Verified**.

#### `HIGH-02` — Settlement `get_settlement_position` Adds `REFUND` Cash Positively to `reconciled_cash` & `linked_sum`
- **Location:** `apps/backend/apps/gst/services/return_service.py:4883, 4965-4998`.
- **Description:** In `get_settlement_position()`, `linked_rows` includes all non-reversed allocations (`PAYMENT` and `REFUND`). Line 4883 computes `linked_sum = sum((a.amount for a in linked_rows), Decimal("0.00"))` and lines 4966–4979 execute `reconciled += admitted` regardless of `a.allocation_type`. On a positive-liability return (`liability > 0`), money refunded **from** IRAS (`REFUND`) reduces net cash paid to IRAS, yet the code adds it as additional cash paid toward the liability.
- **Evidence:** Live `E19b` on `2e803f7e` (`liability = 72.00`): recorded `PAYMENT 72.00` (linked to `Payment MADE 30.00`), `PAYMENT 20.00` (linked to `Payment MADE 20.00`), and `REFUND 20.00` (linked to `Payment RECEIVE 20.00`). Net cash paid to IRAS was `30 + 20 - 20 = 30.00` (true shortfall `42.00`). `GET /settlement/` returned **`linked_sum: "112.00"`, `reconciled_cash: "70.00"`, `cash_shortfall: "2.00"`** (**Verified live**).
- **Impact:** Overpayments followed by partial/full IRAS refunds falsely inflate `reconciled_cash`, understate `cash_shortfall`, and can trigger a false `CASH_RECONCILED` state while tax remains unpaid.
- **Recommended Fix:** Separate signed cash direction by `liability` sign: when `liability > 0`, compute `reconciled = sum(admitted PAYMENTs) - sum(admitted REFUNDs)` (and net `linked_sum` identically to `allocated = payments - refunds`); when `liability < 0`, compute `reconciled = sum(admitted REFUNDs) - sum(admitted PAYMENTs)`. Add E2E/unit coverage for `PAYMENT + REFUND` reconciliation.
- **Confidence:** **Verified**.

#### `HIGH-03` — `apply_p244_rung.py` & `apply_p251_rung.py` Omit `--rung-version` and Treat Stamp Failures as Warnings
- **Location:** `scripts/apply_p244_rung.py:99-105`; `scripts/apply_p251_rung.py:99-105`; `scripts/_stamp_schema_rung.py:107-109`.
- **Description:** Unlike `apply_p245_rung.py`, `apply_p249_rung.py`, `apply_p258_rung.py`, `apply_p264_rung.py`, and `apply_p265_rung.py`, both `apply_p244_rung.py` and `apply_p251_rung.py` invoke `_stamp_schema_rung.py` without `--rung-version` (causing `_stamp_schema_rung.py` to default to the schema file header `1.2.89`) and print `stamp warning:` without raising `SystemExit(1)` on non-zero return codes.
- **Evidence:** Direct code inspection at HEAD `7b064512` (**Verified at source**).
- **Impact:** Applying `apply_p244_rung.py` (`v1.2.83`) or `apply_p251_rung.py` (`v1.2.86`) against a held volume checked out at HEAD stamps `1.2.89` into `core.schema_rung_history`, falsely passing `ledgersg.E111` even though `v1.2.84–v1.2.89` objects are absent, or silently ignoring a failed stamp.
- **Recommended Fix:** Pass `--rung-version 1.2.83` in `apply_p244_rung.py` and `--rung-version 1.2.86` in `apply_p251_rung.py`, and make non-`ordered-history gate` stamp failures fatal (`raise SystemExit(1)`).
- **Confidence:** **Verified at source**.

#### `HIGH-04` — Public Mirror Exposes Django `DEBUG=True` HTML, `/admin/login/`, Plain HTTP 200, Non-`Secure` Cookies & Shared Password-Only Owner *(Owner-Acknowledged Dev Posture)*
- **Location:** `docker/docker-compose-z-dev-sandbox.yml`; `apps/backend/config/settings/development.py`; live public endpoints.
- **Description:** The internet-facing mirror runs `config.settings.development` (`DEBUG=True`, `ENABLE_ADMIN=True`, 1-hour access TTL) behind an HTTP-accepting tunnel without Cloudflare Access.
- **Evidence:** Live `E02`, `E03`, `E04`, `E06`, `E07`: `http://ledgersg-api.jesspete.shop/health/` returned `200`; `/api/nonexistent-route-probe/` returned Django `DEBUG` HTML (`404`); `/admin/login/` returned `200`; `refresh_token` and `session_hint` cookies lacked `Secure`; Next.js CSP includes `'unsafe-eval'`; `demo@ledgersg.sg` has MFA disabled (**Verified live**).
- **Impact:** Route/config disclosure, cookie downgrade exposure if visited over HTTP, and shared un-attributed Owner access.
- **Recommended Fix:** Gate both hostnames with Cloudflare Access before any non-synthetic use; deploy `config.settings.production` (`DEBUG=False`, `ENABLE_ADMIN=False`, `Secure` cookies, HTTPS redirect/HSTS) and `next start` (`build:server`); enforce named MFA-backed Owner accounts.
- **Confidence:** **Verified**.

---

### Medium Findings

#### `MED-01` — Frontend UI (`CoverageDialog`, `SettlementDialog`, `InvoiceNowSettingsCard`) Lags Behind P256–P270 Backend Contracts
- **Location:** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:171-177, 221-245`; `apps/web/src/app/(dashboard)/reports/settlement-dialog.tsx:40-72, 122-127, 255`; `apps/web/src/app/(dashboard)/settings/components/invoicenow-settings-card.tsx:76-171`; `apps/web/src/hooks/use-organisation.ts`.
- **Description:** Whole-tree search across `apps/web/src` returned **0 matches** for `missing_source_rows`, `extra_source_rows`, `stale_source_rows`, `ledger_stale`, `cash_shortfall`, `reconciled_cash`, and `access_point_legal_entity_id`:
  1. `CoverageDialog` never checks `missing_source_rows`, `extra_source_rows`, `stale_source_rows`, or `activation.ledger_stale` — displaying the green banner `"Every covered document carries its submission evidence or an honest exclusion."` even when the ledger is unbuilt or stale, and its `<DialogDescription>` still states the superseded rule `"(the GST filing date vs the document's own due date)"`.
  2. `SettlementDialog` omits `reconciled_cash` and `cash_shortfall`, prints `"(DECLARED_SETTLED)"` when `cash_state === "UNPAID"`, and only checks `row.linked_payment_id` (leaving `Link cash` enabled on rows linked via `linked_bank_transaction_id` or `linked_journal_entry_id`).
  3. `InvoiceNowSettingsCard` lacks inputs for `access_point_url`, `access_point_api_key`, `access_point_client_id`, and `access_point_legal_entity_id`, so Storecove AP onboarding remains unreachable from the web UI despite P263's backend fix.
- **Evidence:** Direct code inspection and repo-wide `grep` across `apps/web/src` (**Verified at source**).
- **Impact:** Operators can see false-green compliance banners over stale coverage ledgers, miss cash shortfalls in settlement UI, and fail to configure Storecove AP credentials in Settings.
- **Recommended Fix:** Surface `ledger_stale` + `missing/extra/stale_source_rows` warnings in `CoverageDialog` (gating the green banner on `!ledger_stale`) and update its deadline description; render `reconciled_cash`/`cash_shortfall` and all three `linked_*` evidence types in `SettlementDialog`; add the four AP credential/endpoint fields to `InvoiceNowSettingsCard`.
- **Confidence:** **Verified at source**.

#### `MED-02` — `_supply_type()` Misclassifies `NA` (Not Applicable) and `ME` (MES Import) Documents as `EXEMPT`
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:182-194`; `apps/backend/database_schema.sql:4590, 4595`.
- **Description:** `_supply_type()` checks `code in {"OS", "OP"}` → `OUT_OF_SCOPE`, `elif charged:` → `ZERO_RATED`, `else:` → `EXEMPT`. In `database_schema.sql:4590, 4595`, both `ME` (Major Exporter Scheme Import) and `NA` (Not Applicable / Non-GST) have `is_gst_charged = FALSE` and `rate = 0`, so both fall into `else: has_es = True` (`EXEMPT`) — contradicting `_supply_type()`'s own docstring (line 141: `ZR/ZP/ME -> ZERO_RATED`).
- **Evidence:** Live `E15b` (`2e803f7e`): an approved `SALES_INVOICE` using tax code `NA` materialized in `gst.invoicenow_coverage_document` with `supply_type = "EXEMPT"` (**Verified live**; `ME` **Verified at source**).
- **Impact:** Non-GST (`NA`) documents and MES imports (`ME`) appear as GST-exempt supplies in the InvoiceNow coverage ledger.
- **Recommended Fix:** Dispatch explicitly by code family (`{"OS", "OP", "NA"}` → `OUT_OF_SCOPE`, `{"ZR", "ZP", "ME"}` → `ZERO_RATED`, `{"ES", "ES33", "ESN33", "EP"}` → `EXEMPT`) before falling back to `is_gst_charged`.
- **Confidence:** **Verified** (`NA` live; `ME` at source).

#### `MED-03` — `declare_document()` Returns HTTP 500 on `NUMERIC(19,4)` Overflow
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:735-752, 812-854`.
- **Description:** `_amount()` parses arbitrary finite `Decimal` values without checking integer-digit or decimal-scale bounds (`NUMERIC(19,4)` holds `<= 15` integer digits), and the `try/except` around `InvoiceNowCoverageDocument.objects.create()` catches `IntegrityError` but not `django.db.utils.DataError`.
- **Evidence:** Live `E16` (`2e803f7e`): `POST /peppol/invoice-now-coverage/` with `net_amount: "99999999999999999999.00"` returned **HTTP `500 {"error":{"code":"internal_error"}}`** (**Verified live**).
- **Impact:** Unhandled 500 error on malformed oversized numeric payloads.
- **Recommended Fix:** Validate `abs(value) < Decimal("1000000000000000")` (15 integer digits) and 4-dp precision in `_amount()`, raising typed `CoverageError(..., code="coverage_invalid_amount")`.
- **Confidence:** **Verified**.

#### `MED-04` — Settlement Cash-Linkage Residuals: `bank_transaction` Currency Check & Unverified Journal Cash Legs
- **Location:** `apps/backend/apps/gst/services/return_service.py:4714-4731, 4966-4972`.
- **Description:** While P263 fixed `get_settlement_position` `.select_related()`, direction/void checks, and `Payment` currency checks, two residuals from prior `AUDIT-M04` remain: (1) `link_cash_evidence()` enforces base-currency matching only for `payment_id`, omitting `bank_transaction_id` (`BankAccount.currency`), so a foreign-currency bank transaction can link with HTTP `200` and then silently evaluate to `0.00` in `_admitted_magnitude()`; (2) `linked_journal_entry_id` contributes `a.amount` unconditionally (unless `is_reversed=True`) without verifying that the journal entry actually moves a cash/bank account for that amount.
- **Evidence:** Direct source inspection at `return_service.py:4715-4731, 4966-4972` (**Reasoned**).
- **Impact:** Foreign-currency bank transactions link cleanly then produce 0 reconciled cash; non-cash journal entries can mark a statutory liability `CASH_RECONCILED`.
- **Recommended Fix:** Enforce `BankAccount.currency == org.base_currency` and direction/non-void preconditions inside `link_cash_evidence()`, and require verified cash/bank GL-line movement on `linked_journal_entry_id`.
- **Confidence:** **Reasoned**.

#### `MED-05` — Dashboard MTD/YTD Revenue & Threshold Turnover Sum Document Currency (`total_excl`) Instead of Functional Base Currency
- **Location:** `apps/backend/apps/reporting/services/dashboard_service.py:268-315, 475-491`.
- **Description:** `query_revenue_mtd`, `query_revenue_ytd`, and `query_gst_threshold_status` aggregate `Sum("total_excl")` directly. On multi-currency organisations (e.g., USD invoices in an SGD entity), `total_excl` is denominated in the transaction currency whereas `base_total_amount - base_total_gst` stores the SGD functional-currency value.
- **Evidence:** `InvoiceDocument` model (`apps/core/models/invoice_document.py:86, 107-111`) vs `dashboard_service.py:274, 302, 481` (**Reasoned**).
- **Impact:** Multi-currency organisations can see mixed-currency sums in Dashboard revenue KPIs and the S$1M rolling turnover monitor.
- **Recommended Fix:** Aggregate `F("base_total_amount") - F("base_total_gst")` (matching `gst/services/calculation_service.py` SGD base-currency doctrine) in dashboard revenue and threshold queries.
- **Confidence:** **Reasoned**.

#### `MED-06` — API Enforces CSP in Report-Only Mode Only & Django 6.1 Remains Upstream-Blocked
- **Location:** Live API response headers; `apps/backend/pyproject.toml` (`django-celery-beat==2.9.0`).
- **Description:** API responses emit `content-security-policy-report-only` (whereas web emits enforcing `content-security-policy`); additionally, `django-celery-beat 2.9.0` pins `Django<6.1`, blocking upgrade from `Django 6.0.11` (`CHANGELOG.md:8`).
- **Evidence:** Live `E01`/`E03` HTTP headers; `CHANGELOG.md:8` (**Verified**).
- **Impact:** Low immediate API JSON risk (`X-Content-Type-Options: nosniff` and `X-Frame-Options: DENY` are set), but `DEBUG=True` HTML responses on the mirror lack enforcing CSP; framework security upgrades require tracking `django-celery-beat`.
- **Recommended Fix:** Enforce CSP (`CONTENT_SECURITY_POLICY` instead of report-only) in production profile alongside `DEBUG=False`, and monitor `django-celery-beat` for Django 6.1 compatibility.
- **Confidence:** **Verified**.

---

### Low & Informational Findings

- **`LOW-01` (`Reasoned`):** `InvoiceNowCoverageView._get_return` (`apps/peppol/views.py:508`) falls back to `qs.exclude(status="FILED").order_by("-period_end").first()` when `?return_id=` is omitted, which can select an `AMENDED` or `EXPIRED` return instead of excluding the full immutable family (`{"FILED", "AMENDED", "EXPIRED"}`).
- **`LOW-02` (`Verified`):** `apps/web` `npm run lint` passes with `0` errors and `4` ESLint warnings (`credit-note-form.tsx:126`, `invoice-form.tsx:91`, `error-fallback.tsx:85`, `api-client.ts:192`).
- **`INFO-01` (`Verified`):** Local `FILED` status, `iras_confirmation`, `peppol_settings.is_configured`, and `c5_activation_verified: false` remain local preparation/tracking records; no myTax portal submission, IRAS C5 activation, or Storecove sandbox transmission receipt was executed.
- **`INFO-02` (`Verified`):** Local sandbox environment boundaries: Python 3.11.2 (`compileall` hits 3 PEP 701 Python 3.12+ f-string syntax errors in `apps/gst/serializers.py:805`, `return_service.py:3318`, `test_reminder_outbox_p186.py:397`), no PostgreSQL 16/17, no Docker daemon, no `ruff`/`mypy`, and no Chromium shared libraries.

---

## 7. Prior Audit Reports Reconciliation (`2026-12-19_11.md` through `_14.md`)

All findings across the four prior reports (audited at `ee164b29` / `25f32ca5`, live `82f5c378`, schema `v1.2.87`) are reconciled below against **HEAD `7b064512` and live `2e803f7e` (P273, schema `v1.2.89`)**:

| Prior Finding & Source Report(s) | Current Status at P273 (`7b064512` / `2e803f7e`) | Verification Evidence |
|---|---|---|
| **`_11` DB-01 / `_12` C02 / `_13` R20 / `_14` R17:** `apply_p243_rung.py` `_extract()` selects comment header only (0 DDL) + census conflict | **PARTIALLY FIXED / STILL BROKEN (`CRIT-01`)** | Census check now accepts `{"45/150", "48/157"}` (P263), **but `_extract()` still stops at line 9815 and emits 0 DDL statements (`Verified`)**. |
| **`_11` DB-02 / `_12` C02 / `_14` M06:** Stamp scripts stamp tip instead of rung, ignore stamp/probe errors, `apply_p253` PG_BIN, missing `apply_p258` | **PARTIALLY FIXED (`HIGH-03`)** | `apply_p258_rung.py` added (P263), `apply_p249` parity fixed (P263), `apply_p253` `PG_BIN` + fatal break fixed (P263), `apply_p245` fatal stamp fixed (P265); **`apply_p244` & `apply_p251` still omit `--rung-version` and warn-only on stamp failure (`Verified at source`)**. |
| **`_11` FIN-01 / `_13` M01 / `_14` M04:** Signed bank debits double shortfall; direction/void/currency/select_related/trigger re-pointing | **FIXED EXCEPT `PAYMENT+REFUND` BUG & 2 RESIDUALS (`HIGH-02`, `MED-04`)** | P263 added `.select_related`, direction/void/`Payment`-currency checks; P265 added `ATTACH-ONCE` trigger (`v1.2.89`). **New `PAYMENT+REFUND` sign addition bug found live (`E19b`)**, plus `bank_transaction` currency & journal cash-leg gaps remain. |
| **`_14` H01:** `GSTReturnSettlementView.get` omits 6 P245/P256 cash fields & `linked_*` | **CLOSED (Backend) / PARTIAL (UI `MED-01`)** | `E19` **Verified live**: API returns all 6 cash fields + `linked_*`; `SettlementDialog` still omits `reconciled_cash`/`cash_shortfall`. |
| **`_11` GST-01 / `_12` H02 / `_13` H03 / `_14` H03:** InvoiceNow deadline uses `doc.due_date`, not rebuilt at filing | **CLOSED (Backend & Live) / Stale UI Copy (`MED-01`)** | `E15`/`E18` **Verified live**: pre-filing uses `filing_due_date` (`2026-12-31`), `file_return` rebuilds (`2026-12-31 -> 2026-12-20`), SQL comment updated. `CoverageDialog` description still names old rule. |
| **`_11` GST-02 / `_12` H03 / `_14` H02:** `ZR` misclassified as `EXEMPT`; `OS` collapsed | **CLOSED for `ZR`/`ES`; REGRESSED ON `OS`/`OP` (`HIGH-01`) & `NA`/`ME` (`MED-02`)** | `E15` **Verified live**: `ZR -> ZERO_RATED`, `ES -> EXEMPT`. **`OS` now crashes `generate_f5` HTTP 500 (`E15c`)** and `NA` classifies as `EXEMPT` (`E15b`). |
| **`_11` GST-03 / `_12` H05 / `_13` M03 / `_14` M03:** Timestamp-only `SUBMITTED`; missing-row bare-ref collision; one-sided check; bad-UUID GET 500 | **CLOSED (`P263`–`P272`)** | `E15b`/`E16` **Verified live**: `bad_uuid -> 400`, `submitted_at` w/o evidence -> `DECLARED` + `totals.declared`, void -> `extra_source_rows >= 1`, `is_manual` immutability trigger (`v1.2.88`), stale-content read (`P270`). Overflow `DataError -> 500` remains (`MED-03`). |
| **`_11` OPS-01 / `_12` H04 / `_13` H04 / `_14` H03:** Peppol AP credentials silent no-op | **CLOSED (API) / OPEN (UI `MED-01`)** | `E17` **Verified live**: HTTPS URL, write-only sealed API key, client ID, numeric `legalEntityId` work via API (`is_configured: true`). `InvoiceNowSettingsCard` UI still lacks those inputs. |
| **`_11` GST-04:** F7 submission lacks 5-year calendar cutoff | **CLOSED (`P267`)** | `return_service.py:2107-2119` enforces `_f7_correction_window_close()` inside `file_return` (**Verified at source**). |
| **`_11` MFA-01 / `_12` L01 / `_13` L02 / `_14` M05:** `step_up` omits `_replay_refused` | **CLOSED (`P263`)** | `mfa_service.py:1036` calls `_replay_refused(device, matched)` and `_record_success` handles consecutive future jumps (**Verified at source**). |
| **`_11` FIN-02 / `_12` M02 / `_14` M01:** `record_allocation` `IntegrityError` fallback outside savepoint | **CLOSED (`P263`)** | `return_service.py:4537` wraps `create()` in `with transaction.atomic():` savepoint (**Verified at source**). |
| **`_14` M02 / `_13` M04:** `refresh_access_token` `else` branch closes atomic before `SessionRevoke` | **CLOSED (`P263`) & Verified Live** | `auth_service.py:560-566` executes `_fence_refused()` inside atomic; `E08` **Verified live**. |
| **`_12` L03 / `_13` H02 / `_14` L01:** `GET /organisations/` returns deactivated orgs | **CLOSED (`P263`) & Verified Live** | `E09` **Verified live**: default returns active orgs only (`?include_inactive=true` exposes inactive). |
| **`_12` M05–M06 / `_13` M02 / `_14` R14:** Dashboard MTD/threshold parity & fail-open zero `SAFE` | **CLOSED (`P256`/`P263`)** | `E11`/`E14` **Verified live**: `dashboard_state: "ok"`, `gst_threshold_basis: "rolling_sales_non_statutory"`, `revenue_ytd == current_turnover`; `_get_degraded_dashboard` sets `UNAVAILABLE`. FX base-currency residual noted (`MED-05`). |
| **`_11` DOC-01:** Stale `docker/README.md` census & README IGDS text | **CLOSED (`P265`)** | Both docs aligned to `v1.2.89` / `48/157` and IGDS gating (**Verified at source**). |
| **`_12` C01, H01 / `_13` C01, H01, M05, M06 / `_14` C01, C02, H04:** Published JWT key, DEBUG HTML, HTTP 200, non-Secure cookies, shared Owner | **OPEN *(Owner-Acknowledged Dev Posture)*** | `E02`, `E03`, `E06`, `E07` **Verified live** (`CRIT-02`, `HIGH-04`). Hard blocker for any real data or production cutover. |

---

## 8. Executed Verification Ledger

### 8.1 Local Repository, Schema & Frontend Verification (`7b064512`)

| Check | Command / Method | Result | Confidence |
|---|---|---|---|
| **Repository Clone & Git History** | `git clone ...`, `git diff 25f32ca5..HEAD -- apps/backend/database_schema.sql` | HEAD `7b064512`; `v1.2.87 -> v1.2.89` additive only (`P264` + `P265`) | **Verified** |
| **Schema Static Analysis** | Python AST/regex audit of `apps/backend/database_schema.sql` | `12,914` lines; `v1.2.89` banners match; `25 ENABLE / 24 FORCE RLS`; `82 CREATE POLICY`; `0` missing-comma defects; `46` audit actions | **Verified** |
| **Apply-Script Extraction Test** | `PG_BIN=/usr/bin python3 -c "import apply_p243_rung; ..."` | `apply_p243_rung._extract` returned **0 DDL statements** (60 comment lines); `p245` (10 DDL), `p249` (16+1 DDL) clean | **Verified** |
| **Frontend Install & Static Gates** | `cd apps/web && npm ci && npm run typecheck && npm run lint && npm audit` | `611` packages; `tsc`: **0 errors**; `eslint`: **0 errors / 4 warnings**; `npm audit`: **0 vulnerabilities** | **Verified** |
| **Frontend Vitest Suite** | `cd apps/web && npx vitest run` | **165 test files / 1,361 tests passed** in `280.85s`, zero `act()` warnings | **Verified** |
| **Backend Syntax / Test Suites** | `python3 -m compileall -q apps/backend` (Python 3.11.2) | 3 PEP 701 f-string syntax errors on Py3.11; `pytest` (4,637), `ruff`, `mypy`, `rls_smoke`, PG17 fresh/upgrade, Playwright DOM runs unavailable in sandbox | **Unverifiable here** |

### 8.2 Live Public Real-World E2E Matrix (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`, build `2e803f7e`)

*All mutating scenarios ran inside disposable scratch organisations (`ZZ-AUDIT-P273-*`, `ZZ-DIAG*`, `ZZ-EARLY-*`), every one of which was cleanly deactivated (`DELETE /api/v1/{org_id}/` → `204`), verified absent from `GET /api/v1/organisations/` (`['Ledger Demo Pte Ltd']` only), and followed by `POST /api/v1/auth/logout/` (`200`). Zero modifications were made to `Ledger Demo Pte Ltd` or `demo@ledgersg.sg` MFA state.*

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01–E05** | HTTPS `/health/`, plain HTTP, API 404/admin, web `/login` SSR + CSP/HSTS, CORS | HTTPS `/health/` `200` (`build_sha: "2e803f7e"`); HTTP `200` (`HIGH-04`); API `/api/unknown` DEBUG HTML `404` & `/admin/login/` `200` (`HIGH-04`); Web `/login` `200` w/ HSTS & `connect-src https://ledgersg-api.jesspete.shop`; CORS reflects allowed origin, refuses `attacker.invalid` | **Mixed (Posture `HIGH-04`)** |
| **E06–E08** | Login JWT/HMAC, `/me`, `/mfa`, `/webauthn`, Two-Session Logout + `SessionRevoke` RLS fence | Access TTL `3600s`, `tv=0`, `sid` present, cookies non-`Secure`, HMAC matched runner fallback (`CRIT-02`); MFA `enabled: false`; `logout(S1)=200` → `A2=401`, replayed `R1=401` & `R2=401`, `S2=200` | **Mixed (`CRIT-02`; `E08` PASS)** |
| **E09–E11** | `/organisations/` inactive filter, cross-org `403`, Demo Org Dashboard/TB/GST/Coverage | Default orgs `1` (`inactive=0`), `?include_inactive=true` `3`; cross-org `403`; Demo `dashboard_state=ok`, `tb_balanced=True` | **PASS** |
| **E12–E15** | Scratch Org A: UEN `PENDING`, mixed `SR/ZR/BCRS(2510)`, `ZR`, `ES`, `CN` → Q3 F5 Compute + Coverage | `Box 1=800.00`, `Box 2=800.00`, `Box 3=400.00`, `Box 4=2000.00`, `Box 6=72.00`, `Box 8=72.00`, `Box 13=2000.00`; `missing_source_rows: 4 -> 0`; `ZR=ZERO_RATED`, `ES=EXEMPT`, pre-file deadline `2026-10-31` | **PASS** |
| **E15b** | `NA` tax-code classification + voiding doc (`P268` two-way read) | `NA` classified as `EXEMPT` (**`MED-02` FAIL**); voiding yielded `extra_source_rows=1`, `ledger_stale=True` (**PASS**) | **Mixed (`MED-02`)** |
| **E15c** | Approved `OS` (Out-of-Scope) invoice → F5 Compute (`POST /gst/returns/{id}/`) | **HTTP `500 internal_error`** (`ck_coverage_exclusion_has_reason` vs missing `exclusion_reason` in `build_coverage_ledger`) | **FAIL (`HIGH-01`)** |
| **E16** | Coverage validation (`P271`/`P272`/`P273` + bounds) | `?return_id=not-a-uuid` → `400 coverage_invalid_return_id`; timestamp-only POST → `201 DECLARED` (`totals.declared=1`, `"Unknown counterparty"`); `OUT_OF_SCOPE` w/ `null` reason → `400`; `return.status` present; **`net_amount` overflow → `500`** | **Mixed (`MED-03`)** |
| **E17** | Peppol AP Onboarding `PATCH /peppol/settings/` | HTTP URL `400`, non-numeric LEI `400`, valid Storecove payload `200` (`is_configured=True`, API key not echoed) | **PASS** |
| **E18** | F5 filing + early-filing deadline collapse + filed-period coverage gate | Q3 file `200`; post-file coverage POST `400 coverage_period_filed`; Nov return (due `2026-12-31`) filed on `2026-12-20` collapsed coverage deadline `2026-12-31 -> 2026-12-20` | **PASS** |
| **E19 & E19b** | Settlement view cash truth, `link-cash/`, idempotency mismatch, and `PAYMENT+REFUND` math | All 6 cash fields present (`UNPAID` → `PARTIAL_CASH_LINKED`, `reconciled=30.00`, `shortfall=42.00`); mismatch `400`, wrong-return `404`. **With `PAYMENT 72+20` (`30+20` linked) + `REFUND 20` (`20` linked), reported `reconciled_cash=70.00`, `cash_shortfall=2.00` instead of `30.00` / `42.00`** | **Mixed (`HIGH-02`)** |
| **E20–E21** | F7 request/proposal + F8 `10,000.01` auto-include, UEN gate, strict 4-eyes, break-glass | F7 `201`/proposal `200`; F8 `Box 1=10000.0100`, `Box 6=900.00`, `uen_claim_unverified=400`, `reviewer_filer_same=400`, break-glass `201`, F8 file `200` | **PASS** |

---

## 9. Prioritized Remediation Roadmap & Acceptance Gates

1. **P0 — Fix `OS`/`OP` F5 Compute Crash & Settlement `PAYMENT+REFUND` Cash Math (`HIGH-01`, `HIGH-02`):**
   - Populate explicit `exclusion_reason` in `build_coverage_ledger()` for `OUT_OF_SCOPE` source rows (`OS`/`OP`/`NA`) and add `generate_f5()` + `file_return()` regression tests with `OS` and `OP` documents.
   - Sign-adjust `REFUND` vs `PAYMENT` magnitudes in `get_settlement_position()` for both `linked_sum` and `reconciled_cash`, and add regression tests for partial payment + overpay + refund cash linkage.
2. **P0 — Repair In-Place Upgrade Path Before Any Held-Volume Promotion (`CRIT-01`, `HIGH-03`):**
   - Fix `apply_p243_rung.py:_extract()` to capture lines `9817–9902` (executable DDL), update `test_p243_extraction_fence_p259.py` to assert DDL statements, pass `--rung-version` + fatal stamp handling in `apply_p244_rung.py` and `apply_p251_rung.py`, and execute an end-to-end PG17 `v1.2.81 → v1.2.89` held-volume upgrade & catalog equivalence diff.
3. **P0 — Contain & Harden Public Deployment Before Any Real Use (`CRIT-02`, `HIGH-04`):**
   - Gate public hostnames behind Cloudflare Access; deploy `config.settings.production` (`DEBUG=False`, `ENABLE_ADMIN=False`, `Secure` cookies, enforcing CSP, HTTPS redirect) and `next build && next start`; inject non-public `SECRET_KEY`; replace shared `demo@ledgersg.sg` with named MFA-backed accounts.
4. **P1 — Close Frontend Parity & Classification/Bounds Residuals (`MED-01`–`MED-05`):**
   - Wire `missing/extra/stale_source_rows` & `ledger_stale` into `CoverageDialog` (and update deadline description), `reconciled_cash`/`cash_shortfall` + all `linked_*` IDs into `SettlementDialog`, and the four AP onboarding fields into `InvoiceNowSettingsCard`.
   - Fix `_supply_type()` for `NA` and `ME`, catch `NUMERIC(19,4)` overflow in `declare_document()`, enforce `BankAccount.currency` + cash-leg checks on `link_cash_evidence()` / `linked_journal_entry_id`, and align `dashboard_service` to base currency.
5. **P2 — Full Assurance Execution on Frozen Release SHA:**
   - On a PG17 + Python 3.12+ + Chromium host, execute the full `backend` (`4,637`), `ruff`, `mypy`, `rls_smoke` (`17/17`), `web` (`1,361`), `e2e` (`86`), and interactive DOM checks over `CoverageDialog`, `SettlementDialog`, and `InvoiceNowSettingsCard`.

---

*End of Report. Prepared in Mode C (independent audit & live validation); no tracked repository source, schema, or canonical demo records were modified.*
