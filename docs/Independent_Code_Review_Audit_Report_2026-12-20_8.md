# LedgerSG — Comprehensive Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Report Reconciliation & Executed Live E2E Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-20 UTC / 2026-12-21 +08 Singapore |
| **Operating Mode** | **Mode C — Independent Audit / Review with Executed Local Web Gates & Live Public E2E Validation.** Zero application, schema, test, or config files inside `ledgersg/` were modified; zero canonical demo accounting records or MFA devices were altered. |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` @ `main` **`b6a1f3e89629b817f0fa0309dcd6b5e6456e706d`** (post-P273) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` |
| **Live API Build Observed** | `status: "healthy"`, `database: "connected"`, `version: "1.0.0"`, `build_sha: "2e803f7e"` (P273 application/schema tip; `2e803f7e..b6a1f3e8` touches only 1 web test, `docker/`, and `docs/`) |
| **Schema Audited** | `apps/backend/database_schema.sql` **v1.2.89** (`12,914` lines, `706,071` bytes; documented census `48` domain objects / `157` RLS policies) |
| **Prior Audits Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14,15}.md` & `docs/Independent_Code_Review_Audit_Report_2026-12-20_{1,2}.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit` (Native CLI Fallback Protocol), `verification-and-review-protocol` (Iron Law), `cso` (attacker/boundary/impact), `code-review-checklist`, `webapp-testing-journey` |
| **Release Decision** | **NO-GO for production statutory books, real customer PII, real credentials, held-volume upgrades (`v1.2.81 → v1.2.89`), or mandatory 2026 InvoiceNow compliance reliance.** **CONDITIONAL GO for restricted synthetic demonstration** behind external access containment (Cloudflare Access + non-public signing key). |
| **Schema Decision** | **No DDL regression in `database_schema.sql` (`v1.2.81 → v1.2.89`, Verified at source); HOLD existing-volume upgrades** due to a live critical defect in `scripts/apply_p243_rung.py` (**`AUD-C01`**) and multi-DB stamp masking (**`AUD-M02`**). |

> **Confidence Key:**
> - **Verified** — directly executed and observed in this review (live HTTP/API scenarios, Python extraction checks, static SQL scans, `apps/web` `tsc` / `eslint` / `npm audit` / `vitest`).
> - **Reasoned** — directly traced through checked-out source/DDL at `b6a1f3e8` without dynamic local execution of that exact branch.
> - **Assumed** — explicit stated premise.
> - **Unverifiable** — sandbox lacked Python 3.12+ (has `3.11.2`), PostgreSQL 16/17, Docker daemon, and Chromium (backend `pytest`, `ruff`, `mypy`, `pip-audit`, `rls_smoke`, PG17 fresh-load/upgrade, and interactive browser DOM automation could not run locally).
>
> *Security hygiene: No password, JWT, refresh token, cookie value, TOTP seed, recovery code, or signing key is printed in this report.*

---

## 1. Executive Summary

### 1.1 Findings by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs | Summary |
|---|---:|---|---|
| **Critical** | **2** | `AUD-C01`, `AUD-C02` | **C01:** `scripts/apply_p243_rung.py._extract()` still extracts **0 executable DDL lines** (60 comment lines only), breaking genuine `v1.2.81` upgrades (`Verified`). **C02:** Live public API (`2e803f7e`) JWTs still validate against the repo-published `Z_SANDBOX_SECRET_KEY` fallback alongside `DEBUG=True`, public `/admin/login/`, plain-HTTP `200`, and Turbopack dev serving (`Verified` live). |
| **High** | **6** | `AUD-H01` … `AUD-H06` | **H01:** Out-of-scope (`OS`) invoice causes F5 compute to crash **HTTP 500** on `ck_coverage_exclusion_has_reason` (`Verified` live). **H02:** InvoiceNow coverage uses F5 tax-point period basis (`COALESCE(tax_point_date, issue_date)`), lacks cohort applicability (`2025`–`2031`), and maps RC/OVR to `ZERO_RATED` instead of statutory exclusions (`Verified` at source). **H03:** `_coverage_deadline` truncates `filed_at` in UTC (`filed_at.date()`), making an early `00:04 SGT` filing stamp the prior UTC day and immediately flag documents `OVERDUE_NEVER_SUBMITTED` (`Verified` live). **H04:** Manual declarations retain pre-filing deadlines after early filing and are immutable with no correction path (`Verified` live). **H05:** `CoverageDialog` renders a green all-clear even when `ledger_stale=true` and `missing_source_rows > 0` (`Verified` at source). **H06:** Non-cash sales journal linked to a settlement allocation credits full allocation amount to `CASH_RECONCILED` (`Verified` live). |
| **Medium** | **6** | `AUD-M01` … `AUD-M06` | **M01:** `enforce_allocation_append_only` (`v1.2.89`) leaves `linked_at`/`linked_by` mutable after attachment/reversal (`Verified` at source). **M02:** `_stamp_schema_rung.py` multi-DB error masking in `apply_p258`/`p264`/`p265`, fail-open `_ordered_history_gate`, and `apply_p253_rung.py` inline seed (`Verified` at source). **M03:** `mfa_service.verify_login_code` returns success when a confirmed device disappears mid-flight (`Verified` at source). **M04:** Coverage rebuild & `GET` reconciliation scale linearly per document without batching (`Reasoned`). **M05:** Dashboard `query_gst_threshold_status` uses 366-day rolling gross sales rather than IRAS calendar-year taxable turnover (`Verified` at source). **M06:** `InvoiceNowCoverageView.post` reads raw `dict` without a strict DRF serializer (`Verified` at source). |
| **Low / Info** | **5** | `AUD-L01` … `AUD-L05` | **L01:** `dashboardMetricsSchema` (`Zod`) omits `"UNAVAILABLE"` / `"dashboard_state"` (`Verified` at source). **L02:** `apps/web` `eslint` has 4 warnings; `vitest` has 15 lines of Radix `DialogTitle`/`aria-describedby` warnings (`Verified` locally). **L03:** Held-volume `v1.2.81→v1.2.89` catalog parity & restore unproven (`Unverifiable`). **L04:** Local `FILED` ≠ myTax receipt; `is_configured` ≠ C5/IRAS activation (`Verified`). **L05:** Pre-existing `ZZ-AUDIT-R16-780224` active org on public mirror (`Verified` live). |
| **Total** | **19** | | |

### 1.2 Key Takeaways

1. **Substantial Progress in P263–P273 — Proven Live on `2e803f7e`:**
   - **Settlement HTTP & Signed Bank Debits Closed (`E29a`):** `GSTReturnSettlementView.get` now serializes all 6 cash fields (`cash_state`, `reconciled_cash`, `cash_shortfall`, `linked_sum`, `unlinked_amount`, `unmatched_cash`) and `linked_*` row IDs, and a **`-50.00` signed bank debit** reconciles `+50.00` against a `72.00` liability (`PARTIAL_CASH_LINKED`, shortfall `22.00`).
   - **Zero-Rated (`ZR`) Classification & AP Onboarding Closed (`E15`, `E17`, `E24`):** `INV-00001` (`ZR`) now classifies as `ZERO_RATED` and `INV-00002` (`ES`) as `EXEMPT`; `PATCH /peppol/settings/` persists `access_point_url`, write-only `access_point_api_key`, and `access_point_legal_entity_id` with `is_configured: true`.
   - **Coverage Write Honesty & Typed Validation Closed (`E16`):** Timestamp-only declarations now read `DECLARED` (counted in `totals.declared`), `null` values no longer coerce to `"None"`, `OUT_OF_SCOPE` requires `exclusion_reason`, malformed `?return_id=not-a-uuid` returns typed `400 coverage_invalid_return_id`, and `OTHER` channel returns `400 coverage_invalid_channel`.
   - **Session Lineage Fence & Active-Org Filtering Closed (`E07`, `E08`):** Two-session logout revokes `A1b`, `R1`, and `R1b` (`401`) while preserving Session 2 (`200`); `GET /api/v1/organisations/` hides soft-deleted orgs by default unless `?include_inactive=true` is passed.
   - **Frontend Static & Unit Gates Green (`Verified` locally):** `tsc --noEmit` (0 errors), `eslint` (0 errors, 4 warnings), `npm audit` (0 vulnerabilities), and `npx vitest run` (**165 files / 1,361 passed**, **0 `act()` warnings**).

2. **Release-Blocking Gaps Remaining:**
   - **Upgrade Runner Regression (`AUD-C01`):** Despite `2026-12-20_2` marking `11 DB-01` `Closed-source`, executing `apply_p243_rung._extract()` directly proves it STILL stops at line 9815 (the P243 header's own closing `-- ─────────────` separator) and returns **0 DDL lines**.
   - **Live F5 Compute Crash on Out-of-Scope Documents (`AUD-H01`):** Approving an `OS` invoice and computing F5 returns **HTTP 500 `internal_error`** live (`E20`).
   - **Live UTC-Date Early-Filing Bug (`AUD-H03`):** Filing at `2026-12-21 00:04:23 +08:00` (`2026-12-20 16:04:23 UTC`) stamped `deadline = 2026-12-20` on automatic rows, immediately marking them **`OVERDUE_NEVER_SUBMITTED`** (`E24`).

---

## 2. Architecture, Container Topology & Documentation Audit

Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json`, and all five `docker/` setup files (`docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`).

- **Container & Tunnel Topology (`Verified` at source and `Reasoned` against live `2e803f7e`):**
  - `docker/docker-compose-z-dev-sandbox.yml` runs 4 services: `db` (`postgres:17-trixie`), `redis`, `api` (Django `config.settings.development` served under least-privilege `ledgersg_app` with `FORCE RLS`, code copied to `/app`, repo mounted read-only at `/repo` and `/repo-scripts`), and `web` (`next dev` on Node 24).
  - Cloudflare Tunnel exposes `https://ledgersg.jesspete.shop/` (`:3000`) and `https://ledgersg-api.jesspete.shop/` (`:8000`) with runtime knobs (`Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN`, `Z_SANDBOX_TRUSTED_PROXIES`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA=2e803f7e`, `Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`).
  - Live behavior confirms those knobs are active: public `/health/` shrinks to 4 keys (`status`, `database`, `version`, `build_sha="2e803f7e"`), CORS reflects `https://ledgersg.jesspete.shop` and refuses `https://attacker.invalid` (`E04`), `session_hint` carries `Domain=jesspete.shop` (`E06`), and web CSP includes `connect-src 'self' https://ledgersg-api.jesspete.shop` (`E05`).
- **Role Disparity in CI/Mirror Tests (`Verified` at source):** `docker/run_z_sandbox_tests.sh:346` runs `pytest` as superuser `DB_USER=ledgersg`, whereas the API container serves as `ledgersg_app` under `FORCE RLS`. Only 13 RLS/security tests connect as `ledgersg_app`, which is why pre-auth RLS defects historically escaped `pytest`.
- **Minor Doc Drift Observed (`Verified`):**
  - `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:174` still tells operators `"with the earlier-of deadline (the GST filing date vs the document's own due date)"` rather than `"the return's actual filing date vs its filing due date"`.
  - `docker/z-sandbox-tests-execution_SKILL.md:141,146` still cites `42 141` in its manual §3 census example while `run_z_sandbox_tests.sh` and `status_manifest` are at `48/157`.

---

## 3. Database Schema & Migration Audit (`apps/backend/database_schema.sql` v1.2.81 → v1.2.89)

### 3.1 Static Invariants at HEAD `b6a1f3e8` (`Verified`)

- **Size & Banners:** `12,914` lines, `706,071` bytes; header (`Version: 1.2.89`) and footer (`LedgerSG v1.2.89 — PostgreSQL 16+`) match.
- **DDL & Security Counts:** `60` `CREATE TABLE` statements across the file (including framework/historical blocks), `82` `CREATE POLICY`, `25` `ENABLE ROW LEVEL SECURITY`, `24` `FORCE ROW LEVEL SECURITY` (`core.schema_rung_history` is intentionally non-forced global read-only metadata with `REVOKE INSERT, UPDATE, DELETE, TRUNCATE` and `SELECT USING (true)`), `48` `SECURITY DEFINER` occurrences.
- **Constraint Vocabulary Hygiene:** `0` adjacent single-quoted string literals missing a comma (`adj = []`).
- **Fail-Closed Guards:** `\set ON_ERROR_STOP on` (`line 69`) and `server_version_num < 160000` `RAISE EXCEPTION` (`lines 77-83`) intact.

### 3.2 Recent Schema Commits Audit (`P258`–`P265`, `Verified` at source)

| Commit | Wave / Rung | Changes to `apps/backend/database_schema.sql` | Regression Verdict |
|---|---|---|---|
| `3d94c228` | P258 (`v1.2.87` held) | Replaced single-column settlement evidence FKs with org-scoped composite FKs `(org_id, linked_*)` + parent `UNIQUE (org_id, id)` constraints (`lines 10097-10142`). | **Clean** — closes cross-tenant SQL linkage. |
| `ece7fdeb` / `f9053dc8` | P259 / P260 | Re-fenced P243/P245/P249 comment/block placement and relocated `chk_settlement_cash_one_evidence`. | **DDL-clean**, but `apply_p243_rung.py` end-fence bug remained (**`AUD-C01`**). |
| `25c7dc7f` | P263 | Updated `gst.invoicenow_coverage_document` table and `deadline` column comments (`lines 12486-12545`) to state the `min(filed_at, filing_due_date)` IRAS rule. | **Clean** — fixes stale `:1294` comment. |
| `72bc0742` | P264 (`v1.2.88`) | Added `is_manual BOOLEAN NOT NULL DEFAULT FALSE` + backfill (`lines 12721-12737`), `ck_coverage_exclusion_has_reason` + `ck_coverage_gst_only_standard` (`12742-12749`), `gst.coverage_guard_manual_evidence()` trigger (`12759-12779`), partial bank identity unique indexes `uq_bank_txn_external_identity` / `uq_bank_txn_reference_identity` (`12803-12812`), and `'1.2.88'` seed. | **Trigger/indexes clean**, but `ck_coverage_exclusion_has_reason` exposes live HTTP 500 on `OS` invoices because `build_coverage_ledger` omits `exclusion_reason` (**`AUD-H01`**), and `trg_coverage_guard_manual` blocks manual corrections (**`AUD-H04`**). |
| `d3f75a3d` | P265 (`v1.2.89`) | Replaced `gst.enforce_allocation_append_only()` (`lines 12837-12904`) to narrow linkage carve-out to `ATTACH-ONCE`, and seeded `'1.2.89'`. | **Closes re-pointing/unlinking**, but leaves `linked_at`/`linked_by` mutable (**`AUD-M01`**). |

### 3.3 Held-Volume Migration Script Audit (`Verified` at source & Python execution)

Direct Python execution of `scripts/apply_p243_rung.py`, `apply_p245_rung.py`, and `apply_p249_rung.py` against `database_schema.sql` (`b6a1f3e8`) proved:
- `apply_p243_rung._extract(sql)`: **3,699 chars, 60 lines, 0 non-comment lines (`[]`)** — **`AUD-C01`**.
- `apply_p245_rung._rung_sql()`: **6,850 chars**, clean of foreign rung headers (`guard_foreign_rungs = None`).
- `apply_p249_rung._rung_blocks()`: **7,194 chars** (table block) + **10,722 chars** (`audit.append_event` ending at `$$;`), clean of foreign headers, with fixed `pg_proc`/`pg_namespace` parity check (`lines 150-181`). Note: `pg_get_functiondef()` emits PostgreSQL-canonicalized syntax (`AS $function$`, `SET search_path TO 'pg_catalog', 'audit', 'public'`), which may differ after whitespace normalization from `database_schema.sql`'s raw `AS $$` / `SET search_path = pg_catalog, audit, public` comment-bearing header (`lines 5981-5983`) — if so, `apply_p249_rung.py` could fail parity on a real PG17 run (`Reasoned` — unverifiable without PG17).
- `apply_p258` / `apply_p264` / `apply_p265` + `_stamp_schema_rung.py`: multi-DB stamp masking and fail-open `_ordered_history_gate` (**`AUD-M02`**).

---

## 4. MFA & Authentication Audit

Reviewed `apps/backend/apps/core/services/mfa_service.py`, `auth_service.py`, `apps/core/views/auth.py`, `apps/core/views/organisations.py`, and live auth/session behavior (`E06`–`E08`).

- **What Holds & Improved (`Verified`):**
  - **Per-Session Logout Lineage Fence (`E07`):** `auth_service.refresh_access_token` (`538-566`) sets `app.current_user_id` transaction-locally inside `transaction.atomic()` in both `if` and `else` branches (`P263` closed `AUDIT-M02`). Live two-session E2E confirmed Session 1 logout (`200`) immediately revokes `A1b` (`401`), `R1` (`401`), and `R1b` (`401`) while Session 2 (`A2`) remains `200 OK`.
  - **Unified Clock-Skew & Replay Policy (`mfa_service.py:301-345,468-510,1036`):** Both `verify_login_code` (`line 926`) and `step_up` (`line 1036`) now invoke `_replay_refused(device, matched)` (closing `MFA-01` / `AUDIT-M05`), and `is_future_jump` (`lines 468-471`) allows consecutive `+1` future-skew jumps (`skipped_window_start != window_start`) while preserving single-use replay protection.
  - **Recovery Pepper, Lockout Ladder, Token Epoch & Unlock Audit:** `MFA_RECOVERY_PEPPER` dual-read + `ledgersg.E100` production gate, atomic `Case()` lockout escalation (`DEVICE_LOCK_CAP_WINDOW`), `token_version` (`tv`) under `select_for_update()`, and `critical=True` audit re-raise in `_emit_account_audit` are all intact at source (`Reasoned`).
- **Open Residuals:**
  - **`AUD-M03`:** `verify_login_code` (`mfa_service.py:904-910`) still returns `None` (passes) if `_confirmed_device(user)` is `None` due to a concurrent mid-flight deactivation.
  - **`AUD-C02`:** Live mirror signs HS256 JWTs with the repo-published fallback key and runs `demo@ledgersg.sg` with `mfa: {enabled: false, pending: false}`.

---

## 5. GST Returns, Settlement & InvoiceNow Compliance Audit

### 5.1 GST F5 / F7 / F8 & Dashboard (`Verified` Live & at Source)
- **F5 Mixed-Supply, BCRS, Credit-Note Netting & IRAS Reg 11 (`E27`–`E28`):**
  - An >S$1,000 SR invoice (`1,000 + 90 GST = 1,090`) properly enforced IRAS Reg 11 customer address requirement at approval (`400` without address, `200` with address).
  - Mixed `SR(1000) + ZR(300) + ES(400) - CN-SR(200)` computed exact F5 boxes: `Box 1 = 800.00`, `Box 2 = 300.00`, `Box 3 = 400.00`, `Box 4 = 1500.00`, `Box 6 = 72.00`, `Box 8 = 72.00`, `Box 13 = 1500.00`, `igds_section = not_applicable`.
  - Dashboard `revenue_ytd` and `current_turnover` both reported exact `SGD 1,500.00` (`E27b`).
- **F7 5-Year Anniversary Boundary (`Reasoned`):** `file_return` (`return_service.py:2107-2119`) now enforces `_f7_correction_window_close(period_end)` at filing in addition to `amend_return` and `request_f7` (`P267` closed `GST-04`). Note that `filing_due_date` (14-day request lifetime) can still display past the 5-year horizon if requested shortly before expiry, even though filing is now blocked.
- **Dashboard Threshold Monitoring (`AUD-M05`, `AUD-L01`):** `query_gst_threshold_status` uses 366-day rolling gross sales (`total_excl` across exempt supplies too) rather than IRAS calendar-year taxable turnover + prospective commitments, though it now labels `gst_threshold_basis: "rolling_sales_non_statutory"`. Web `dashboardMetricsSchema` (`Zod`) omits `"UNAVAILABLE"` / `"dashboard_state"`.

### 5.2 Settlement & Cash Linkage (`Verified` Live)
- **`E29a` (Closed `AUDIT-H01` & Bank-Debit `FIN-01`):** Linking a `-50.00` signed bank debit to a `50.00 PAYMENT` allocation against a `72.00` liability returned `HTTP 200`, and `GET /settlement/` serialized all 6 cash fields and `linked_bank_transaction_id`, returning `cash_state = "PARTIAL_CASH_LINKED"`, `reconciled_cash = "50.00"`, `cash_shortfall = "22.00"`, `linked_sum = "50.00"`.
- **`E29b` (Confirmed `AUD-H06`):** Linking the **non-cash sales invoice journal entry** (`INV-00001`) to a `22.00 PAYMENT` allocation flipped `cash_state` to **`"CASH_RECONCILED"`**, `reconciled_cash = "72.00"`, `cash_shortfall = "0.00"` — proving the journal branch still counts `a.amount` without checking cash-account legs or amounts.

### 5.3 InvoiceNow Coverage Ledger (`Verified` Live & at Source)
- **Fixed:** `ZR` vs `ES` classification (`E15`: `INV-00001` = `ZERO_RATED`, `INV-00002` = `EXEMPT`), pre-filing provisional deadline (`filing_due_date`, `E15`), filing-seam rebuild (`E24`), AP settings PATCH (`E17`), `DECLARED` status + `totals.declared` + `null` coercion (`E16`), malformed `return_id` UUID `400` (`E16`), `OTHER` channel `400` (`E16`).
- **Broken / Blocking:**
  - **`AUD-H01` (`E20`):** Approved `OS`-tax-coded invoice crashes F5 compute with **HTTP `500` `internal_error`** (`ck_coverage_exclusion_has_reason`).
  - **`AUD-H02`:** F5 tax-point membership basis (`P265`) diverges from IRAS InvoiceNow document issuance/posting date rules; no per-org phased applicability cohort (`2025`–`2031`); RC/OVR mapped to `ZERO_RATED` instead of statutory exclusions.
  - **`AUD-H03` (`E24`):** Filing at `2026-12-21 00:04:23 +08:00` (`2026-12-20 16:04:23 UTC`) rebuilt deadlines to **`2026-12-20`**, instantly marking both invoices **`OVERDUE_NEVER_SUBMITTED`**.
  - **`AUD-H04` (`E24`):** Manual declaration `SUP-NOV-001` stayed at `2026-12-31` (`PENDING`) after early filing and cannot be corrected via API/UI.
  - **`AUD-H05`:** `CoverageDialog` renders green all-clear even when `missing_source_rows > 0` / `ledger_stale = true`.

---

## 6. Prior Seven-Report Reconciliation (`2026-12-19_11..15` & `2026-12-20_1..2`)

> **Rule:** *"Closed (Live)"* = directly executed and passed on `2e803f7e` in this audit. *"Closed (Source)"* = remediation verified in current code at `b6a1f3e8`, runtime branch not executed here. *"Open"* / *"Partial"* = defect or material residual verified open.

### 6.1 Round `2026-12-19_11`
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `DB-01` | P243 `_extract` stops at header separator (0 DDL lines) | **OPEN (`AUD-C01`)** | **Verified** by executing `_extract()` directly: 60 comment lines, `[]` executable lines. (`2026-12-20_2` §9 misclassified as closed.) |
| `DB-02` | Migration checks/stamps fail-open; missing P258 script | **Partial (`AUD-M02`)** | `apply_p258_rung.py`, P263 `pg_proc` parity & `--rung-version` landed; multi-DB stamp masking, fail-open `_ordered_history_gate`, and `apply_p253` inline seed remain. |
| `FIN-01` | Signed bank debits double shortfall | **Closed (Live) for bank debits; Partial (`AUD-H06`) for journals** | **Verified live (`E29a`, `E29b`)**: `-50.00` debit gave `reconciled=50.00`; non-cash JE still gave `CASH_RECONCILED`. |
| `GST-01` | Coverage deadlines stale after filing / use `doc.due_date` | **Partial (`AUD-H03`, `AUD-H04`)** | **Verified live (`E15`, `E24`)**: pre-filing uses `filing_due_date` and filing rebuilds, but UTC `.date()` truncation (`AUD-H03`) and manual-row static deadline (`AUD-H04`) persist. |
| `GST-02` | Zero-rated (`ZR`) classified as `EXEMPT` | **Closed (Live) for `ZR`/`ES`; Regressed (`AUD-H01`) on `OS`** | **Verified live (`E15`, `E20`)**: `ZR`→`ZERO_RATED`, `ES`→`EXEMPT`, but `OS` now 500s F5 compute. |
| `GST-03` | Submission status overstates evidence / missing-row bare ref | **Closed (Source/Live)** | **Verified live (`E16`)**: timestamp-only → `DECLARED` + `totals.declared`; identity triple & two-way staleness (`P268–P271`) at source. |
| `GST-04` | F7 5-year cutoff not checked at submission | **Closed (Source)** | `file_return` (`return_service.py:2107-2119`) now enforces `_f7_correction_window_close`. |
| `MFA-01` | Login and step-up replay divergence | **Closed (Source)** | `step_up` (`mfa_service.py:1036`) now uses `_replay_refused`. |
| `FIN-02` | Allocation `IntegrityError` race outside savepoint | **Closed (Source)** | `return_service.py:4537` wraps `create()` in inner `transaction.atomic()`. |
| `OPS-01` | AP onboarding fields missing in serializer | **Closed (Live `E17`) / External Boundary (`AUD-L04`)** | `PATCH` persists AP URL/key/`legalEntityId` (`is_configured=True`); accredited C5/AP receipt remains external. |
| `DOC-01` | Stale `docker/README` counts & IGDS README text | **Closed (Source)** | `docker/README.md` & `README.md` updated to `v1.2.89` / `48/157` and IGDS-gated wording. |

### 6.2 Round `2026-12-19_12` (`LSG23`)
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `LSG23-C01` | Live JWTs match repo-published fallback key | **OPEN (`AUD-C02`)** | **Verified live (`E06`)** on `2e803f7e`. |
| `LSG23-C02` | Apply/stamp path stops halfway / stamps wrong version | **Partial (`AUD-C01`, `AUD-M02`)** | `--rung-version` fixed, but `apply_p243_rung._extract` still returns 0 DDL lines. |
| `LSG23-H01` | Dev serving / DEBUG / admin / plain HTTP / non-Secure cookies | **OPEN (`AUD-C02`)** | **Verified live (`E02`, `E03a`, `E03b`, `E05`)**. |
| `LSG23-H02`..`H04` | InvoiceNow deadlines, `ZR`→`EXEMPT`, AP onboarding | **Partial / Closed** | See `2026-12-19_11` (`ZR` & AP **Closed Live**; UTC & manual deadlines **Open**). |
| `LSG23-H05` | Timestamp-only `SUBMITTED` | **Closed (Live `E16`)** | Returns `DECLARED`. |
| `LSG23-M01` | Malformed `?return_id` UUID HTTP 500 | **Closed (Live `E16`)** | Returns typed `400 coverage_invalid_return_id`. |
| `LSG23-M02`..`M06` | Cohort (`H02`), completeness (`H05`), cash (`H06`), turnover (`M05`), degraded dashboard (`L01`) | **Open / Partial** | Reflected in `AUD-H02`, `AUD-H05`, `AUD-H06`, `AUD-M05`, `AUD-L01`. |
| `LSG23-L01`..`L03` | `MFA-01`, `API-01`, inactive orgs in list | **Closed** | `MFA-01` **Closed (Source)**; `OTHER` channel `400` **Closed (Live `E16`)**; inactive orgs filtered **Closed (Live `E08`)**. |

### 6.3 Round `2026-12-19_13` (`LSG-2026-12-19-08`)
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `C01` / `H01` | Published JWT key / DEBUG & plain HTTP | **OPEN (`AUD-C02`)** | **Verified live (`E02`, `E03a`, `E06`)**. |
| `H02` | `GET /organisations/` returns deactivated orgs | **Closed (Live `E08`)** | `default_orgs=2` (`any_inactive=False`), `?include_inactive=true` returns `16`. |
| `H03` / `H04` | InvoiceNow deadline & display | **Partial (`AUD-H03`, `AUD-H05`)** | Compute/file wired, `:1294` comment fixed; UTC `.date()` and `CoverageDialog` stale all-clear remain. |
| `H05` | `link-cash/` live proof | **Closed (Live `E29a`)** | `link-cash/` returned `200` on `-50.00` bank debit. |
| `M01`–`M06` | Cash truth, dashboard parity, manual decls, logout fence, CORS, API CSP | **Mixed** | Logout fence (`E07`), CORS (`E04`), dashboard parity (`E27b`), typed decls (`E16`) **Closed Live**; non-cash JE (`AUD-H06`) & report-only API CSP (`E01`) remain. |

### 6.4 Round `2026-12-19_14` (`AUDIT-*`)
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `AUDIT-C01` / `C02` / `H04` | Public mirror fallback key & dev posture | **OPEN (`AUD-C02`)** | **Verified live (`E02`–`E06`)**. |
| `AUDIT-H01` | `GSTReturnSettlementView.get` drops 6 cash fields & `linked_*` | **Closed (Live `E29a`)** | **Verified live**: all 6 fields + `linked_bank_transaction_id` present. |
| `AUDIT-H02` | `ZR` misclassified as `EXEMPT` | **Closed (Live `E15`)** | `INV-00001` (`ZR`) → `ZERO_RATED`. |
| `AUDIT-H03` | Deadline rebuild & AP onboarding | **Partial (`AUD-H03`, `AUD-H04`)** | AP onboarding **Closed Live (`E17`)**; UTC `.date()` & manual deadline remain. |
| `AUDIT-M01` / `M02` | Savepoint & `SessionRevoke` `else` atomic block | **Closed (Source)** | `return_service.py:4537`, `auth_service.py:560-566`. |
| `AUDIT-M03` | Bad UUID 500 & timestamp-only `SUBMITTED` | **Closed (Live `E16`)** | Both return typed `400` / `DECLARED`. |
| `AUDIT-M04` | Bank currency, `.select_related`, journal cash leg, SQL re-point | **Partial (`AUD-H06`, `AUD-M01`)** | `.select_related`, bank currency/sign, and SQL `ATTACH-ONCE` landed; journal cash leg & `linked_at`/`linked_by` remain. |
| `AUDIT-M05` / `M06` | `step_up` replay & `apply_p253`/`p258` | **Closed (`M05` Source) / Partial (`M06`)** | `step_up` fixed; `apply_p258_rung.py` added; `apply_p253` still inline-seeds. |
| `AUDIT-L01` / `L02` | Inactive orgs & Vitest `act()` warnings | **Closed (`L01` Live `E08`, `L02` Local)** | `0` `act()` warnings in `vitest` (`165 files / 1,361 tests`); 15 `DialogTitle` lines remain (`AUD-L02`). |

### 6.5 Round `2026-12-19_15`
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `DB-01` | Upgraded DB lacks 3 composite settlement FKs | **Closed (Source)** | `scripts/apply_p258_rung.py` added. |
| `GST-01` | Signed bank debits inflate shortfall | **Closed (Live `E29a`) / Partial (`AUD-H06`)** | Bank debit fixed; non-cash journal leg remains. |
| `GST-02` / `GST-03` | Filing deadline refresh & `ZR`→`EXEMPT` | **Partial / Closed** | `ZR` fixed (`E15`); UTC `.date()` & manual deadline remain. |
| `DB-02` / `GST-04` / `API-01` / `MFA-01` / `PERF-01` / `DOC-01` | `pg_proc` parity, evidence state, `OTHER` channel, `step_up` skew, coverage prefetch, `:12507` comment | **Mostly Closed** | `API-01` (`E16`), `GST-04` (`E16`), `MFA-01` (source), `DOC-01` (source), `DB-02` (except `AUD-M02`), `PERF-01` (prefetch landed; batching `AUD-M04`). |

### 6.6 Round `2026-12-20_1`
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `GST-01` | `OS`/`OP` documents crash F5 compute (`ck_coverage_exclusion_has_reason`) | **OPEN (`AUD-H01`)** | **Verified LIVE (`E20`)**: HTTP `500 internal_error`. |
| `GST-02` | Manual declarations retain pre-filing deadline | **OPEN (`AUD-H04`)** | **Verified LIVE (`E24`)**: `SUP-NOV-001` stayed `2026-12-31`. |
| `UI-01` | Incomplete coverage shows green all-clear | **OPEN (`AUD-H05`)** | **Verified at source** (`coverage-dialog.tsx:221-245`, `use-organisation.ts:83-129`). |
| `FIN-01` | Journal link overstates `CASH_RECONCILED` | **OPEN (`AUD-H06`)** | **Verified LIVE (`E29b`)**: non-cash sales JE flipped state to `CASH_RECONCILED`. |
| `DB-01` | Reversed allocations allow `linked_at`/`linked_by` edits | **OPEN (`AUD-M01`)** | **Verified at source** (`database_schema.sql:12848-12866`). |
| `GST-03` | Filing dates use UTC instead of SGT | **OPEN (`AUD-H03`)** | **Verified LIVE (`E24`)**: `00:04 SGT` Dec 21 stamped `2026-12-20` -> `OVERDUE_NEVER_SUBMITTED`. |
| `GST-04` / `FIN-02` / `OPS-01` / `UI-02` | Cohort, 366-day turnover, scale, `dashboard.ts` `UNAVAILABLE` | **OPEN** | Mapped to `AUD-H02`, `AUD-M05`, `AUD-M04`, `AUD-L01`. |

### 6.7 Round `2026-12-20_2`
| Prior ID | Finding | Current Status | Evidence |
|---|---|---|---|
| `LSG26-H01`..`H06` | Tax-point period basis, cohort, RC exclusions, UTC `.date()`, public dev posture, manual immutability | **OPEN** | Mapped to `AUD-H02`, `AUD-H03`, `AUD-C02`, `AUD-H04` (UTC `.date()` **Verified live `E24`**). |
| `LSG26-M01`..`M08` | Trigger `linked_at`/`by`, `verify_login_code` race, mixed-evidence/scale/non-statutory turnover, P243 note | **OPEN / Re-classified** | Mapped to `AUD-M01`, `AUD-M03`, `AUD-M04`, `AUD-M05`; **note correction:** `2026-12-20_2` §9 mislabeled `11 DB-01` closed, which we proved **OPEN (`AUD-C01`)**. |
| `LSG26-L01`..`L02` | `CoverageDialog` subtitle & stale `SKILL.md` census | **OPEN** | Confirmed in §2 above. |

---

## 7. Detailed Findings Register (Ordered by Severity)

### Critical

#### `AUD-C01` — `apply_p243_rung.py._extract()` Returns Zero Executable DDL Statements
- **Location:** `scripts/apply_p243_rung.py:83-105`; `apps/backend/database_schema.sql:9755-9815`; `apps/backend/tests/security/test_p243_extraction_fence_p259.py:84-114`.
- **Description:** `_extract()` searches from `-- P243. The five-report validation rung` (line 9755) to the first `-- ─────────────` (line 9815), which is the **closing line of P243's own header comment block**, stopping before `ALTER TABLE core.app_user` at line 9817.
- **Evidence:** Direct Python execution (`PG_BIN=/bin/true`): `_extract(sql)` returned `3,699` chars / `60` lines / **`0` non-comment lines (`[]`)**.
- **Impact:** A genuine `v1.2.81` held-volume upgrade executes no DDL, passes the `45/150` census check, and aborts at line 186 (`RIDER MISSING: 0 of 4`). The script also never calls `_stamp_schema_rung.py`.
- **Recommended Fix:** Replace separator-based substring slicing with explicit `-- BEGIN P243` / `-- END P243` markers (or immutable per-rung `.sql` files), assert non-empty DDL execution in `test_p243_extraction_fence_p259.py`, and wire `_stamp_schema_rung.py --rung-version 1.2.82`.
- **Confidence:** **Verified.**

#### `AUD-C02` — Public Mirror Accepts Repo-Published HS256 Fallback Signing Key & Serves Development Profile *(Owner-Acknowledged Dev Posture)*
- **Location:** `docker/run_z_sandbox_tests.sh:62`; `apps/backend/config/settings/development.py`; live `https://ledgersg-api.jesspete.shop/` (`2e803f7e`).
- **Evidence:** **Verified live (`E02`–`E06`, `E08`):** Offline HMAC-SHA256 of freshly issued access token matched `Z_SANDBOX_SECRET_KEY` fallback; `/api/nonexistent/` returned Django `DEBUG` HTML (`404`); `/admin/login/` returned `200`; `http://.../health/` returned `200` without HTTPS redirect; web SSR exposed Turbopack dev chunks; `demo@ledgersg.sg` has MFA disabled.
- **Impact:** Any repository reader can forge HS256 JWTs for the public mirror.
- **Recommended Fix:** Gate both hostnames with Cloudflare Access, deploy `config.settings.production` + Next `build:server`, inject high-entropy runtime secrets, force HTTPS, and retire the shared Owner credential before any non-synthetic use.
- **Confidence:** **Verified.**

---

### High

#### `AUD-H01` — Out-of-Scope (`OS`/`OP`) Invoices Crash F5 Return Compute & Filing with HTTP 500
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:185-204,341-364`; `apps/backend/database_schema.sql:12742-12746`; `apps/backend/apps/gst/services/return_service.py:1573-1576,2624-2639`.
- **Evidence:** **Verified live (`E20`):** Approving an `OS`-tax-coded `SALES_INVOICE` in disposable org `ZZ-AUDIT-P273-OS-*` and invoking `POST /api/v1/{org}/gst/returns/{ret_id}/` returned **`500 {"error":{"code":"internal_error","message":"An internal server error occurred"}}`**.
- **Impact:** Any GST-registered business with an approved `OS` or `OP` invoice/bill in a period cannot compute or file its GST F5 return.
- **Recommended Fix:** Determine whether `OS`/`OP` belongs in the coverage ledger at all (IRAS excludes out-of-scope supplies from InvoiceNow submission); either exclude `OS`/`OP` from `build_coverage_ledger` or populate a statutory `exclusion_reason` from the tax code before upsert. Add an integrated HTTP F5 compute+file regression test with `OS` and `OP` lines.
- **Confidence:** **Verified.**

#### `AUD-H02` — Coverage Membership Uses F5 Tax-Point Basis Instead of IRAS InvoiceNow Transaction-Date Basis, Lacks Cohort Applicability & Statutory Exclusions
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:208-259`, `apps/backend/tests/peppol/test_coverage_period_basis_p265.py`.
- **Evidence:** **Verified at source** against IRAS *GST InvoiceNow Requirement*: `build_coverage_ledger` filters `COALESCE(tax_point_date, issue_date)` (F5 time-of-supply basis) rather than InvoiceNow document issuance date (or posting date where no invoice exists); no per-org phased mandate cohort (`2025`–`2031`, overseas/RC-only exclusions) exists; and `supply_class` `IMPORTED_SERVICE` / `IMPORTED_LVG` / `REMOTE_SERVICE` / `LVG` map to `ZERO_RATED` rather than statutory `NOT_REQUIRED` exclusion.
- **Impact:** Early payments misassign invoices across InvoiceNow periods; not-yet-mandated or excluded entities/transactions are flagged `OVERDUE_NEVER_SUBMITTED`.
- **Recommended Fix:** Separate InvoiceNow `coverage_transaction_date` from F5 `tax_point_date`, add first-class per-org applicability cohort state (`NOT_YET_MANDATED`, `EXCLUDED`), and classify IRAS-excluded supplies (`REVERSE_CHARGE`, `DEEMED_SUPPLY`, `EXEMPT_FINANCIAL_OR_DPT`, `IMPORT_PERMIT`) as `NOT_REQUIRED` outside overdue denominators.
- **Confidence:** **Verified at source / Reasoned compliance impact.**

#### `AUD-H03` — Early-Filing Coverage Deadline Truncates `filed_at` in UTC Instead of Singapore Civil Date (`Asia/Singapore`)
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:94-99`.
- **Evidence:** **Verified live (`E24`):** Filing a Nov 2026 monthly return (due `2026-12-31`) at `2026-12-21 00:04:23 +08:00` (`2026-12-20 16:04:23 UTC`) set `filed_at = 2026-12-21T00:04:23.320468+08:00`, yet `gst_return.filed_at.date()` evaluated to `2026-12-20` (UTC), rebuilding `INV-00001` & `INV-00002` with `deadline = "2026-12-20"` and immediately marking both **`OVERDUE_NEVER_SUBMITTED`**!
- **Impact:** Any return filed between `00:00` and `07:59 SGT` before its due date stamps the prior day as deadline and falsely marks every unsubmitted row overdue immediately upon filing.
- **Recommended Fix:** Replace `gst_return.filed_at.date()` with `_tz.localdate(gst_return.filed_at)` (consistent with `coverage_position`'s `today = _tz.localdate()` at line 900) and test `15:59:59 UTC` vs `16:00:00 UTC`.
- **Confidence:** **Verified.**

#### `AUD-H04` — Manual Coverage Declarations Retain Pre-Filing Deadlines After Early Filing and Have No Correction Lifecycle
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:315-324,711`; `apps/backend/database_schema.sql:12759-12779`.
- **Evidence:** **Verified live (`E24`)** and at source: Manual declaration `SUP-NOV-001` retained `deadline = "2026-12-31"` (`PENDING`) after early filing while automatic rows collapsed to `"2026-12-20"`. `trg_coverage_guard_manual` blocks every `UPDATE`/`DELETE` on `is_manual = TRUE` rows, and no reversal/supersession endpoint exists.
- **Impact:** Early filing leaves manual declarations with wrong deadlines; operator entry typos cannot be corrected without privileged SQL intervention.
- **Recommended Fix:** Project effective deadlines from the associated `GSTReturn` (`min(localdate(filed_at), filing_due_date)`) at read time in `coverage_position`, and add append-only reversal/supersession semantics for manual declarations.
- **Confidence:** **Verified.**

#### `AUD-H05` — `CoverageDialog` Can Render a Green "All-Clear" Over a Stale/Incomplete Ledger
- **Location:** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:221-245`, `apps/web/src/hooks/use-organisation.ts:83-129`.
- **Evidence:** **Verified at source:** `CoveragePosition` omits `missing_source_rows`, `extra_source_rows`, `stale_source_rows`, and `activation.ledger_stale`. `CoverageDialog` renders `"Every covered document carries its submission evidence or an honest exclusion."` whenever `(totals?.never_submitted ?? 0) + (totals?.declared ?? 0) === 0`, even when `ledger_stale === true` and `missing_source_rows > 0`.
- **Impact:** Reviewers see a green compliance confirmation over unmaterialised or drifted period documents.
- **Recommended Fix:** Add the four reconciliation fields to `CoveragePosition` and gate the green all-clear on `!data.activation.ledger_stale && missing === 0 && extra === 0 && stale === 0`, surfacing a discrepancy banner first.
- **Confidence:** **Verified at source / Reasoned UI outcome.**

#### `AUD-H06` — Non-Cash Journal Linked to Settlement Allocation Unconditionally Reconciles Cash (`CASH_RECONCILED`)
- **Location:** `apps/backend/apps/gst/services/return_service.py:4950-4972`.
- **Evidence:** **Verified live (`E29b`):** On a filed return with S$72.00 net GST (`-50.00` bank debit already linked), linking the **non-cash sales invoice journal** (`INV-00001`) to a `22.00` `PAYMENT` allocation returned `200` and flipped `cash_state` to **`"CASH_RECONCILED"`** (`reconciled_cash: "72.00"`, `cash_shortfall: "0.00"`).
- **Impact:** An unreversed non-cash journal (accrual, adjustment, or unrelated sales entry) can fabricate `CASH_RECONCILED` status with no cash/bank GL movement.
- **Recommended Fix:** Inspect the linked journal entry's lines for posted base-currency movement on a bank/cash GL account matching the expected direction (`PAYMENT` = credit cash/bank, `REFUND` = debit cash/bank) and cap recognized magnitude accordingly.
- **Confidence:** **Verified.**

---

### Medium

- **`AUD-M01` — `enforce_allocation_append_only` (`v1.2.89`) Leaves `linked_at` & `linked_by` Mutable (`database_schema.sql:12848-12866`):** `to_jsonb` strips `linked_at` and `linked_by` without pinning them once a `linked_*` FK is attached or after `REVERSED`. Pin `linked_at`/`linked_by` immutability alongside the `linked_*` FKs. **Confidence:** **Verified at source.**
- **`AUD-M02` — Multi-DB Stamp Masking & Fail-Open History Gate (`scripts/apply_p258_rung.py:235`, `p264:292`, `p265:220`, `_stamp_schema_rung.py:72-75,132-145`, `apply_p253_rung.py:39-43`):** (a) `"ordered-history gate" in stamp.stdout` masks a fatal SQL failure on `db[1]` if `db[0]` printed the gate warning; (b) `_ordered_history_gate` returns `True` on `proc.returncode != 0`; (c) `apply_p253_rung.py` inline-seeds instead of using `_stamp_schema_rung.py` and has no postcondition probe. **Confidence:** **Verified at source.**
- **`AUD-M03` — `mfa_service.verify_login_code` Returns `None` on Mid-Flight Device Disappearance (`mfa_service.py:904-910`):** If `deactivate_totp` races after the login gate saw a confirmed device, `verify_login_code` succeeds without verifying a factor, bypassing mandatory-MFA checks if `gate_login_enrolment` already ran. Raise a typed `mfa_state_changed` refusal instead. **Confidence:** **Verified at source.**
- **`AUD-M04` — Unbatched Coverage Rebuild & 4-Pass `GET` Reconciliation (`coverage_service.py:296-365`, `peppol/views.py:380-401`):** Per-document `update_or_create` inside F5 compute/file and 4 unpaginated passes on `GET` scale linearly with period size. Batch writes and paginate `rows` separately from totals. **Confidence:** **Reasoned.**
- **`AUD-M05` — Dashboard `query_gst_threshold_status` Uses 366-Day Rolling Gross Sales (`dashboard_service.py:463-507`):** `today - timedelta(days=365)` inclusive is 366 days and includes exempt supplies (`ES`), lacking calendar-year taxable turnover & forward commitment logic. **Confidence:** **Verified at source.**
- **`AUD-M06` — `InvoiceNowCoverageView.post` Reads Unvalidated `dict` Payload (`peppol/views.py:424`, `coverage_service.py:615-803`):** Replace manual dict parsing with a strict DRF serializer enforcing decimal scale (`4dp`), unknown-key refusal, and field lengths before service execution. **Confidence:** **Verified at source.**

---

### Low & Informational

- **`AUD-L01` — `apps/web/src/shared/schemas/dashboard.ts:10,35-65`:** `GST_THRESHOLD_STATUS` omits `"UNAVAILABLE"` and `dashboardMetricsSchema` omits `dashboard_state` / `gst_threshold_basis` / `degraded_reason`; `dashboard-client.tsx` renders placeholder zeros on failure instead of a retry banner. **Confidence:** **Verified at source.**
- **`AUD-L02` — Frontend Lint & Vitest Stderr Warnings:** `npm run lint` emits 4 warnings (`react-hooks/incompatible-library` ×2, `@next/next/no-location-assign-relative-destination` ×2); `npx vitest run` emits 15 lines of Radix `DialogTitle`/`aria-describedby` warnings in `banking/__tests__/page.test.tsx` (`0` `act()` warnings). **Confidence:** **Verified locally.**
- **`AUD-L03` — Held-Volume Upgrade & `chk_igds_evidence` Assurance Boundary:** Fresh PG17 load, `v1.2.81→v1.2.89` catalog diff, interrupted-run recovery, and backup/restore could not run locally; `core.organisation.chk_igds_evidence` remains `NOT VALID` for historical rows. **Confidence:** **Unverifiable locally.**
- **`AUD-L04` — External Regulatory & Network Boundaries:** Local `FILED` status is transcription, not myTax submission; `is_configured` is AP settings presence, not accredited C5/IRAS activation or Storecove sandbox receipt. **Confidence:** **Verified.**
- **`AUD-L05` — Pre-Existing `ZZ-AUDIT-R16-780224` Active Org on Public Mirror:** Observed in `GET /api/v1/organisations/` (`E08`); left untouched. All scratch orgs created by this audit were soft-deleted (`204`) and confirmed absent. **Confidence:** **Verified live.**

---

## 8. Executed Verification Ledger

### 8.1 Local Repository, Schema & Frontend Verification (`b6a1f3e8`)

| Check | Command / Scope | Observed Result | Confidence |
|---|---|---|---|
| **Clone & Git Diff** | `git clone` + `git diff --stat 2e803f7e..HEAD` + `git diff 82f5c378..HEAD -- apps/backend/database_schema.sql` | HEAD `b6a1f3e8`; `2e803f7e..HEAD` has 0 backend/schema changes; P263–P265 schema diffs traced (+245/-9 lines, `v1.2.87 → v1.2.89`). | **Verified** |
| **Schema Static Scan** | Regex/line scan of `apps/backend/database_schema.sql` | `12,914` lines, `706,071` bytes; `60` `CREATE TABLE`; `82` `CREATE POLICY`; `25` `ENABLE RLS` / `24` `FORCE RLS`; `48` `SECURITY DEFINER`; `0` adjacent-literal comma defects. | **Verified** |
| **Rung Extraction Check** | Python execution of `apply_p243_rung._extract()`, `apply_p245_rung._rung_sql()`, `apply_p249_rung._rung_blocks()` | `apply_p243_rung._extract` returned `3,699` chars / `60` lines / **`0` executable DDL lines** (`AUD-C01`); `p245` (`6,850` chars) & `p249` (`7,194` + `10,722` chars) passed `guard_foreign_rungs`. | **Verified** |
| **Web Install & Static Gates** | `cd apps/web && npm ci && npm run typecheck && npm run lint && npm audit` | `611` pkgs; `tsc`: **0 errors**; `eslint`: **0 errors, 4 warnings**; `npm audit`: **0 vulnerabilities**. | **Verified** |
| **Web Unit Suite** | `cd apps/web && npx vitest run` | **165 test files / 1,361 passed** (`283.58s`); `0` `act()` warnings; `15` lines of `DialogTitle`/`aria-describedby` warnings in `banking/__tests__/page.test.tsx`. | **Verified** |
| **Backend `pytest` / `ruff` / `mypy` / PG17 / Playwright** | Not run locally | Sandbox has Python `3.11.2` (`>=3.12` required), no PostgreSQL 16/17, no Docker, no Chromium. Project-reported `4637/1361/86` (`status_manifest.json`) is treated as project-attested, not this round's execution. | **Unverifiable locally** |

### 8.2 Executed Live Public E2E Matrix (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`, `build_sha: 2e803f7e`)

*Hygiene: All write tests ran inside freshly created disposable `ZZ-AUDIT-P273-*` organisations, all soft-deleted via `DELETE /api/v1/{org_id}/` (`204 No Content`) and confirmed absent from default `GET /api/v1/organisations/`. `Ledger Demo Pte Ltd` and `demo@ledgersg.sg` MFA/password were never modified. All API sessions were logged out cleanly.*

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01–E05** | Edge health, plain HTTP, API 404/admin, CORS preflight, web SSR/CSP/HSTS | HTTPS `/health/` `200` (`2e803f7e`); plain HTTP `/health/` `200` no redirect (**C02**); `/api/nonexistent/` `404` Django DEBUG HTML & `/admin/login/` `200` (**C02**); CORS allows `ledgersg.jesspete.shop` & refuses `attacker.invalid`; `/login/` `200` with enforcing CSP + HSTS + Turbopack dev markers (**C02**). | **Verified** |
| **E06–E07** | Login JWT/HMAC/cookies (`X-LedgerSG-API-Client: v1`) + Two-session refresh & logout lineage fence | `ttl=3600s`, `sid` present, `tv=0`, **offline HMAC matched published fallback key (`AUD-C02`)**; cookies HttpOnly/Lax (non-Secure), `session_hint` `Domain=jesspete.shop`; after `logout(S1)`: `A1b=401`, `R1=401`, `R1b=401`, `S2=200`. | **Verified** |
| **E08–E09b** | MFA read, active-org filter, cross-org `403`, Demo Org metrics/TB/coverage | `mfa={enabled:false,pending:false}`; `default_orgs=2` (`any_inactive=False`) vs `include_inactive=16` (**L03 closed**); cross-org `403`; Demo `dashboard_state=ok`, `demo_cov_missing=0`. | **Verified** |
| **E10–E17** | Scratch Org A (`QUARTERLY`): `ZR` vs `ES` classification, pre-filing deadline, manual `DECLARED` / `null` coercion / `OUT_OF_SCOPE` / bad UUID / `OTHER` channel, Peppol AP `PATCH` | `INV-00001` (`ZR`) → **`ZERO_RATED`**, `INV-00002` (`ES`) → **`EXEMPT`**, pre-filing deadlines `2027-01-31` (**Pass**); timestamp-only `SUP-DECL-001` → **`DECLARED`** with `"Unknown counterparty"` & `totals.declared=1`; `OUT_OF_SCOPE` w/o reason → `400 coverage_exclusion_reason_required`; `?return_id=not-a-uuid` → `400 coverage_invalid_return_id`; `OTHER` → `400 coverage_invalid_channel` (**Pass**); AP `PATCH` → `200`, `is_configured=True`, secret write-only (**Pass**). | **Verified** |
| **E20** | Scratch Org B (`OS` invoice): F5 return compute | Approved `OS`-tax-coded `SALES_INVOICE` → `POST /gst/returns/{id}/` crashed **HTTP `500 internal_error`** (`ck_coverage_exclusion_has_reason`). | **FAIL — `AUD-H01`** |
| **E22a–E24** | Scratch Org M (`MONTHLY` Nov 2026, due `2026-12-31`): Early file at **`2026-12-21 00:04:23 +08:00` (`2026-12-20 16:04:23 UTC`)** | `filed_at=2026-12-21T00:04:23+08:00`; automatic rows rebuilt to **`deadline='2026-12-20'`** (UTC!) and immediately became **`OVERDUE_NEVER_SUBMITTED`** (**FAIL — `AUD-H03`**); manual `SUP-NOV-001` retained **`2026-12-31`** (`PENDING`) (**FAIL — `AUD-H04`**). | **FAIL — `AUD-H03` / `AUD-H04`** |
| **E27–E28** | Scratch Org L (`MONTHLY` Nov 2026): IRAS Reg 11 >S$1k address gate, `SR(1000)+ZR(300)+ES(400)-CN(200)` F5 & dashboard parity | `>S$1k` SR refused without address (`400`), approved with address (`200`); Dashboard `ytd = turnover = SGD 1,500.00`; F5 `Box 1=800.00`, `Box 2=300.00`, `Box 3=400.00`, `Box 4=1500.00`, `Box 6=72.00`, `Box 8=72.00`, `Box 13=1500.00`. | **Verified (Pass)** |
| **E29a–E29b** | Settlement HTTP serialization, **`-50.00` signed bank debit** cash link, & **non-cash sales journal** link | `-50.00` debit on `50.00` allocation (`72.00` liability) → `200`, all 6 cash fields present, `PARTIAL_CASH_LINKED`, `reconciled=50.00`, `shortfall=22.00` (**`AUDIT-H01` & bank-debit `FIN-01` Pass**); non-cash sales JE (`INV-00001`) linked to `22.00` allocation → **`CASH_RECONCILED`**, `reconciled=72.00`, `shortfall=0.00` (**FAIL — `AUD-H06`**). | **Mixed — `AUD-H06`** |
| **E21 / E26** | Scratch org cleanup & session logout | All audit-created `ZZ-AUDIT-P273-*` orgs returned `DELETE 204` and `remaining_ours=[]`; all sessions logged out `200`. | **Verified (Pass)** |

---

## 9. Prioritized Remediation Plan & Exact Verification Commands

### P0 — Release Blockers (Fix Immediately Before Any Upgrade or Statutory Reliance)
1. **Fix `scripts/apply_p243_rung.py` (`AUD-C01`) & Rung Runner Integrity (`AUD-M02`):** Replace `-- ─────────────` slicing with explicit `-- BEGIN P243` / `-- END P243` markers, assert DDL presence in `test_p243_extraction_fence_p259.py`, wire `_stamp_schema_rung.py --rung-version 1.2.82`, fail closed in `_ordered_history_gate`, check per-DB stamp results individually, and convert `apply_p253_rung.py` to `_stamp_schema_rung.py`.
2. **Fix Out-of-Scope (`OS`/`OP`) F5 Compute Crash (`AUD-H01`):** Decide whether `OS`/`OP` rows are excluded from `build_coverage_ledger` or carry a statutory `exclusion_reason`, and add HTTP F5 compute+file regression tests.
3. **Contain Public Mirror (`AUD-C02`):** Gate both public hostnames behind Cloudflare Access, deploy `config.settings.production` + Next `build:server`, inject non-public secrets, force HTTPS, and retire `demo@ledgersg.sg`.

### P1 — Regulatory & Financial Truth
4. **Fix Singapore Civil Date in `_coverage_deadline` (`AUD-H03`):** Use `_tz.localdate(gst_return.filed_at)` instead of `.date()`; test `15:59:59 UTC` vs `16:00:00 UTC`.
5. **Project Manual Deadlines & Add Append-Only Manual Correction (`AUD-H04`):** Project effective deadlines from `GSTReturn` in `coverage_position` and add reversal/supersession support for manual rows.
6. **Separate InvoiceNow Period Basis, Cohort Applicability & Statutory Exclusions (`AUD-H02`):** Use IRAS document issuance/posting date rules for InvoiceNow, add per-org phased applicability (`NOT_YET_MANDATED`), and map RC/deemed/exempt-financial/import-permit rows to `NOT_REQUIRED`.
7. **Prevent False All-Clear in `CoverageDialog` (`AUD-H05`):** Expose `missing_source_rows`, `extra_source_rows`, `stale_source_rows`, and `activation.ledger_stale` on `CoveragePosition` and require `0` discrepancies before rendering the green all-clear; update dialog description copy.
8. **Require Cash-Leg Verification for Linked Journals (`AUD-H06`):** Validate posted base-currency bank/cash GL lines + direction + magnitude on `linked_journal_entry_id`.

### P2 — Defense-in-Depth & Hygiene
9. Pin `linked_at`/`linked_by` immutability in `enforce_allocation_append_only` (`AUD-M01`); fail closed on mid-flight factor disappearance in `verify_login_code` (`AUD-M03`); add strict DRF serializer on coverage `POST` (`AUD-M06`); batch coverage rebuilds (`AUD-M04`); separate statutory calendar-year turnover from rolling sales (`AUD-M05`); add `"UNAVAILABLE"` / `dashboard_state` to `dashboard.ts` (`AUD-L01`); clear the 4 ESLint warnings and 15 Radix `DialogTitle` warnings (`AUD-L02`).

### Commands to Verify Unexecuted Gates on a Host with PG17 / Docker / Python 3.12+
```bash
# 1. Fresh PG17 ON_ERROR_STOP load + full mirror suite (backend 4637, web 1361, e2e 86)
bash docker/run_z_sandbox_tests.sh

# 2. Genuine v1.2.81 -> v1.2.89 held-volume upgrade & catalog equivalence check
# Load v1.2.81 (52341b49) into disposable PG17 DB, run apply_p243..p265 in order,
# then diff pg_class / pg_constraint / pg_index / pg_trigger / pg_proc / pg_policies against fresh v1.2.89.
```
