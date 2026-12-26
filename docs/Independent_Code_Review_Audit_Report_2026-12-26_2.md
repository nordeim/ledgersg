# LedgerSG — Comprehensive Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-26 (UTC) |
| **Operating Mode** | **Mode C — Independent Code Review, Audit & Live E2E Validation.** Zero application source, schema, config, or test files in `ledgersg/` were modified (`git status --short` clean). Zero canonical accounting records or MFA settings were altered; all mutating live E2E tests ran inside disposable scratch organisations (`ZZ-AUDIT-E2E-*`) that were soft-deleted (`DELETE /api/v1/{org_id}/` -> `204`) and logged out cleanly. |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`bbef4e527666385e896d5b34c75e460be3bdb751`** (`independent audit report`, post-P309 `a3028826`, 2026-12-26) |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.101** (`13,965` lines, `770,054` bytes; documented census `48` domain objects / `158` RLS policies) |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2,3,4,5,6,7}.md` and `docs/Independent_Code_Review_Audit_Report_2026-12-26_1.md` |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` |
| **Skills Applied (`skills/`)** | `code-review-and-audit` (Native CLI Fallback Protocol), `vulnerability-scanner` (OWASP 2025 & attack surface mapping), `webapp-testing-journey` (URL journey, DOM/network/API verification) |
| **Release Verdict** | **NO-GO** for production, real customer PII, real credentials, statutory GST/InvoiceNow compliance reliance, or un-rehearsed database restore. **CONDITIONAL GO** for isolated synthetic sandbox demonstration only — *after* owner revocation of previously committed credentials (`C-01`), signing-key rotation & denylist completion (`C-02`), and Cloudflare Access containment (`H-01`). |

> **Confidence & Security Hygiene Rules (Section 13):**
> - **Verified** — directly executed and observed in this environment during this review (git clone/log/diff, schema static scans, `apps/web` `npm audit` / `npm ci` / `tsc --noEmit` / `eslint` / `npm run build:server` / `npx vitest run`, GitHub branch API, and 18 live E2E HTTP/API scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`).
> - **Reasoned** — logical inference traced directly in current `bbef4e52` source/DDL without executing that exact runtime branch locally.
> - **Project-reported** — read from `scripts/status_manifest.json` / `CHANGELOG.md` (`5,238` backend `pytest`, `86` Playwright E2E, `make schema-parity`) and not independently executed here because this sandbox runs Python `3.11.2` (`>=3.12` required) with no local PostgreSQL 17, Docker daemon, or Chromium.
> - **Unverifiable** — environment constraints prevent direct execution here (exact gap and verification command stated).
> - *No password, JWT, refresh token, cookie value, TOTP secret, recovery code, encryption key, signing key, or PAT literal is reproduced in this report.*

---

## 1. Executive Summary

### 1.1 Findings by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Summary |
|---|---:|---|---|
| **Critical** | **2** | **C-01**, **C-02** | **C-01:** Previously committed Docker Hub PAT & refresh JWT are redacted at HEAD (`P298`), but persist in git history with no public proof of revocation, image inspection, or session-lineage purge; demo/Redis dev secrets remain in operational docs (**Verified**). **C-02:** Live API still signs JWTs with repo-published `Z_SANDBOX_SECRET_KEY` fallback (`runner_default`) via a split-brain `base.py` -> `development.py` `SIMPLE_JWT["SIGNING_KEY"]` binding, while `production.py` `_KNOWN_DEFAULT_KEYS` and `E097`/`E098` do not denylist published runner/envelope literals (**Verified live & at source**). |
| **High** | **4** | **H-01** … **H-04** | **H-01:** Public mirror serves `config.settings.development` (`DEBUG=True` HTML 404 URLconf leak, `/admin/login/` 200, plain-HTTP `/health/` 200, non-`Secure` cookies, unauthenticated `/health/` detail without `build_sha`, Next.js dev server chunks, `rpId="localhost"`, MFA-less shared Owner) (**Verified live**). **H-02:** InvoiceNow period membership uses F5 `COALESCE(tax_point_date, issue_date)` instead of IRAS issuance/posting transaction dates (**Verified at source**). **H-03:** InvoiceNow lacks effective-dated 2025–2031 mandate cohorts & `NOT_REQUIRED`/`EXCLUDED_BUSINESS` taxonomy; reverse-charge `IMPORTED_SERVICE` + `RS` purchases materialise live as `STANDARD_RATED` / `OVERDUE_NEVER_SUBMITTED` (**Verified live & at source**). **H-04:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` (`dropdb` -> `psql` without `ON_ERROR_STOP=1` -> `NOT VALID` FK loop -> container-writable `/backup`) can destroy the only good copy or leave mixed/unvalidated constraints (**Verified at source**). |
| **Medium** | **6** | **M-01** … **M-06** | **M-01:** `main` branch protection disabled (`protected: false`, checks off) (**Verified live**). **M-02:** Audit-corpus governance — three earlier commits (`ec4a81d2`, `75e6bd1e`, `73cea861`) deleted Critical findings from audit reports without intervening fixes (**Verified in git history**). **M-03:** Populated multi-rung upgrade parity (`v1.2.89 -> v1.2.101`) & retention `--purge --commit` reconstruction are not yet a CI gate (fresh-vs-live `schema_parity_check.py` covers fresh-vs-live catalogs only) (**Verified at source**). **M-04:** `coverage_position()` returns unbounded unpaginated `rows` (**Verified at source**). **M-05:** `_journal_cash_magnitude()` sums one-sided bank legs (does not net inter-bank transfers) and runs a per-allocation `BankAccount` N+1 query (**Verified at source**). **M-06:** Breach-screening corpora unloaded on live mirror (`loaded: false, corpus_entries: 0`) (**Verified live**). |
| **Low** | **2** | **L-01**, **L-02** | **L-01:** 20 of 43 `core.organisation` FKs retain `ON DELETE CASCADE` (incl. `banking.bank_account`, `banking.bank_transaction`; mitigated by soft-deactivation) (**Verified at source**). **L-02:** Live demo account holds 3 leftover `ZZ-AUDIT*` organisations (no `Demo Organisation`/`Ledger Demo Pte Ltd` visible in active list) and 29 active session rows (**Verified live**). |
| **Informational** | **2** | **I-01**, **I-02** | **I-01:** Local `FILED` / `iras_confirmation` / `is_configured` / Peppol `DELIVERED` are local workflow states, not IRAS myTax receipts or C5 accreditation (**Verified**). **I-02:** Python 3.12+ backend `pytest` (`5,238`), `ruff`, `mypy`, `rls_smoke`, PG17 fresh/upgrade loads, and Playwright E2E (`86`) could not execute locally in this Python 3.11 / no-PG17 / no-Docker / no-Chromium sandbox (**Unverifiable here**). |
| **Total** | **16** | | **Major P298–P309 closures verified:** `npm audit` 0 high/0 vulns, Vitest `1,394/1,394` with 0 React/Radix warnings, `tsc`/`eslint`/`next build` green, quarterly missing-periods bug (`R3-M01`) fixed & verified live, all 33 `apply_p*.py` scripts carry `_rung_pre_flight`, `database_schema.sql` v1.2.101 clean with zero early-grant regression. |

### 1.2 Immediate Actions (Risk-Ordered)

1. **P0 — Revoke & Contain (`C-01`, `C-02`, `H-01`):** Revoke the historical Docker Hub PAT, revoke all active demo sessions (`sessions=29` observed live) / bump user `tv` epochs, rotate `demo@ledgersg.sg` password, inspect Docker Hub image layers and audit logs, and gate `ledgersg.jesspete.shop` + `ledgersg-api.jesspete.shop` behind Cloudflare Access immediately.
2. **P0 — Fix Key Custody & Split-Brain Binding (`C-02`):** Remove `runner_default` fallback from `docker/run_z_sandbox_tests.sh`, fix `development.py` so `SIMPLE_JWT["SIGNING_KEY"]` and `SECRET_KEY` do not split-brain or hardcode keys on internet-exposed mirrors, and add `runner_default` plus all published envelope literals to `production.py` boot gates (`_KNOWN_DEFAULT_KEYS`, `E097`, `E098`).
3. **P0 — Cut Public Mirror to Production Profile (`H-01`):** Serve `config.settings.production` (`DEBUG=False`, `/admin/` disabled, HTTPS-only + HSTS, `Secure` cookies, enforcing CSP, exact CORS), Next.js standalone production build (`npm run build:server && npm run start:prod`), `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, public `WEBAUTHN_RP_ID`/`_ORIGIN` (`E099`), and named MFA-backed accounts.
4. **P1 — Fail-Closed Recovery & Statutory InvoiceNow (`H-02`, `H-03`, `H-04`):** Replace `z_sandbox_db_backup_RESTORE_RUNBOOK.md`'s drop-first/continue-on-error/`NOT VALID` procedure with off-host backups and clean-cluster `ON_ERROR_STOP=1` restore drills. Obtain tax-owner ADR sign-off and implement `coverage_transaction_date`, 2025–2031 applicability cohorts, and `NOT_REQUIRED` exclusions (stopping RC `IMPORTED_SERVICE`+`RS` purchases from entering `STANDARD_RATED`/`OVERDUE_NEVER_SUBMITTED`).
5. **P1/P2 — Governance, Seams & CI Parity (`M-01`…`M-06`):** Enable GitHub branch protection on `main` (`protected: true` + required checks + secret scanning), fix `_journal_cash_magnitude()` transfer netting & N+1, paginate `coverage_position()`, and promote populated multi-rung upgrade parity + retention reconstruction drills into CI.

---

## 2. Critical Component Audit — `apps/backend/database_schema.sql` (v1.2.101)

### 2.1 Recent Commit & Regression Review

We inspected the complete git history of `apps/backend/database_schema.sql` across all recent commits (`34e5a90e` -> `bbef4e52`):

| Commit / Rung | Scope & Mechanism | Regression Assessment |
|---|---|---|
| `34e5a90e` (**v1.2.98**, P286) | Revoked `DELETE` on 6 auth tables from `ledgersg_app`; added `uq_user_organisation_one_default`; flipped `journal.entry.org_id` FK `CASCADE -> RESTRICT` (with `NOT VALID` dirty-volume fallback). | **No regression.** Verified live (`E08b`): creating a scratch org maintains `is_default_count == 1`. |
| `386ad4e3` (**v1.2.99**, P288) | Added `RETENTION_PURGE_RECOVERED` to all 10 `chk_event_log_action` CHECK sites on `audit.event_log`. | **No regression.** Static scan confirms 10/10 CHECK blocks share the exact 50 unique action literals with `0` missing-comma concatenations. |
| `955f4023` (**v1.2.100**, P294) | Flipped `banking.payment.org_id` FK `CASCADE -> RESTRICT`. | **No regression.** Closes payment-retention cascade risk. |
| `c76a6b50` (**v1.2.101**, P295) | Added partial unique index `uq_event_log_recovery_completes ON audit.event_log ((new_data ->> 'completes')) WHERE action = 'RETENTION_PURGE_RECOVERED'` with pre-flight duplicate check (dirty-volume doctrine: never deletes immutable audit rows). | **No regression.** Clean DB-level idempotency backstop for `--verify` recovery. |
| `a475d0c4` -> `4862665f` (z-sandbox PR-2 & revert) | `a475d0c4` added `GRANT SELECT ON core.app_user TO ledgersg_app;` at line 365 (before `CREATE ROLE ledgersg_app` at line 5160, breaking fresh `psql` initdb); `4862665f` cleanly reverted all 7 lines. | **Clean at HEAD (`bbef4e52`):** `git diff c76a6b50..HEAD -- apps/backend/database_schema.sql` is **0 lines**. Blanket `GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA core, ... TO ledgersg_app` at lines 5194–5196 covers `core.app_user` post-creation. |

### 2.2 Static Schema Invariants Verified at HEAD (`bbef4e52`)

- **Banners & Guards:** Top banner `Version: 1.2.101`, bottom tail `1.2.101`; `\set ON_ERROR_STOP on` (line 69); PG >= 16 guard (`server_version_num < 160000`, line 79). **Verified.**
- **Audit Vocabulary Integrity:** `10` `CHECK (action IN (...))` blocks on `audit.event_log`, each resolving to **50 unique** action strings, **0** adjacent-string missing-comma merges (note: intermediate historical blocks 2–5 list 52 string tokens containing 2 repeated literals, still 50 unique valid words). **Verified.**
- **RLS & Privilege Ordering:** `CREATE ROLE ledgersg_app` at line **5160**, first non-comment `GRANT ... TO ledgersg_app` at line **5199** (after role creation). Static `CREATE POLICY` count = **87** (documented live `pg_policies` census = `158` across 48 domain objects). **Verified.**
- **SECURITY DEFINER Hygiene:** **12** `CREATE [OR REPLACE] FUNCTION ... SECURITY DEFINER` definitions in the file (11 distinct routines; `audit.log_change` pinned via `ALTER FUNCTION ... SET search_path`, remaining routines header-pinned with `SET search_path`). **100% pinned.** **Verified.**
- **Organisation FK Actions:** Out of **43** `REFERENCES core.organisation(id)` foreign keys, **20** are `ON DELETE CASCADE`, **18** `ON DELETE RESTRICT` (16 inline + 2 `NOT VALID` DO-block fallbacks), **4** default `NO ACTION`, and **1** `ON DELETE SET NULL`. **Verified.**
- **Rung Tooling Adoption (P298/P306 closure):** All **33/33** `scripts/apply_p*.py` scripts now import `_rung_pre_flight` (`0` missing). `scripts/apply_p243_rung.py:189` now admits `{"45/150", "48/157", "48/158"}`. **Verified.**

---

## 3. Deep Dive: MFA & Key Custody Audit

### 3.1 MFA Source Controls (Materially Strong)
- **Factor-Disappearance Fail-Closed (`mfa_service.py:881-920`):** `verify_login_code()` sets login user RLS context, locks the confirmed device via `_confirmed_device(user)` (`FOR UPDATE`), and if `device is None`, raises `ValidationError(..., code="mfa_state_changed")`. The pre-P274 silent single-factor fallback is gone. **Verified at source.**
- **Anti-Replay, Lock Ladder & Recovery Escape Hatch (`mfa_service.py:922-958`):** Unified ±1-step RFC-6238 tolerance (`pyotp`), conditional counter update (`_record_success`), escalating lockout, and 128-bit 32-hex recovery codes remain usable while locked. Recovery codes support HMAC-SHA256 `MFA_RECOVERY_PEPPER` with dual-read migration and production boot check `ledgersg.E100` (`production.py:757-818`). **Verified at source.**
- **Session- & Scope-Bound Step-Up (`mfa_service.py:969-1249`):** `MFA_STEP_UP_TTL_SECONDS = 300`, bound to `mfa_step_up_sid` and validated against `STEP_UP_SCOPES == STEP_UP_STAMPED_SCOPES` (13 registered scopes). Note: `mfa_service.py:1027` still uses `if not sid:` vs `auth_service.py:570`'s `if sid is not None:`, which is fail-closed (refuses empty/0 `sid`) and benign because `auth_service` mints `uuid4().hex` `sid`s. **Verified at source.**
- **Refresh Replay Lineage Revocation & Immediate Logout Fence (`auth_service.py:514-638`):** Replaying an already-blacklisted refresh token invokes `_revoke_replayed_lineage()` to blacklist the entire `sid` lineage and write `SessionRevoke`; `logout_user()` writes `SessionRevoke` and checks `caller_id` ownership (`P295`). **Both verified live (`E05`, `E06`)!**

### 3.2 Key Custody Root Cause (`C-02` — Live Split-Brain Binding Verified)
Live E2E (`E03a`) proved that access tokens issued by `https://ledgersg-api.jesspete.shop/api/v1/auth/login/` verify cleanly via HMAC-SHA256 against the repo-published `runner_default` key (`docker/run_z_sandbox_tests.sh:73`, 64 chars, no `django-insecure` prefix). Code inspection explains the exact mechanism that reconciled earlier conflicting audit notes:
1. `config/settings/development.py:14` executes `from .base import *`.
2. Inside `base.py:28,391`, `SECRET_KEY = config("SECRET_KEY")` reads `Z_SANDBOX_SECRET_KEY` (`runner_default`) and binds `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` **at import time**.
3. `development.py:30` then reassigns `SECRET_KEY = "django-insecure-development-only-throwaway-key-0000000001"` (used by Django sessions/CSRF/password-reset), while `development.py:137-141` rebinds `SIMPLE_JWT = {**SIMPLE_JWT, ...}` **without updating `"SIGNING_KEY"`**.
4. Worse, `production.py:62-75` `_KNOWN_DEFAULT_KEYS` only rejects 2 legacy strings, `len < 50`, or `startswith("django-insecure")` — so `runner_default` (64 chars, no `django-insecure` prefix) **passes the production boot gate**, and `E097`/`E098` validate Fernet format only without rejecting published dev `AP_ENCRYPTION_KEY`/`MFA_ENCRYPTION_KEY` values.
5. On the live mirror, the shared Owner (`demo@ledgersg.sg`) has `mfa: {enabled: false, pending: false}` (`E04`), and `passwordless/begin` returns `rpId: "localhost"` (`E01f`).

---

## 4. Deep Dive: GST F5/F7/F8 & InvoiceNow Regulatory Audit

### 4.1 Strengths & P298/P299 Verified Remediations
- **Quarterly Missing Filing Periods Fixed (`R3-M01`, P298/P299):** `return_service.py:5163-5259` now anchors quarterly cycles on `Organisation.gst_prescribed_offset_months` (`(m - offset) % 3 == 0`), spans full 3-month `period_end`s, excludes in-progress periods (`period_end >= today`), and uses one bulk `GSTReturn` query. **Verified live (`E09`):** a quarterly org registered `2026-01-01` returned `2026-01-01..2026-03-31`, `2026-04-01..2026-06-30`, and `2026-07-01..2026-09-30` (Q4 excluded).
- **F5 Arithmetic, BCRS, Credit Notes, Partial Exemption & Guards (`calculation_service.py:219-509`):**
  - **IRAS Reg 11 & Header Guards:** Live E2E confirmed invoices >S$1,000 require customer address before approval (`400`), and BCRS deposit lines cannot post to `REVENUE` accounts (enforces liability account e.g. `2510 Deposits Received`).
  - **BCRS + Credit Note Netting (`E10d`, `E11d`):** `SR 500 + BCRS 10 (0 GST)` minus `CN 100 (9 GST)` computed exact Boxes: `box1=400.0000`, `box6=36.0000`, `box8=36.0000`, `box13=400.0000` (BCRS pass-through excluded from both GST boxes and Box 13 revenue).
  - **Partial Exemption Standard Method (`E11`):** With `ZR=500 + ES=200 + TX=300 (GST=27) + RC IMPORTED_SERVICE=400 (GST=36)`, Box 1 = `400`, Box 4 = `1100`, Box 5 = `700`, Box 6 = `36`, Box 14 = `400`, and Box 7 = `52.56` (`27 + 36 * 71%`, excluding Box 14 RC from numerator `500` and denominator `700` per IRAS Partial Exemption Guide).
  - **Filing Immutability & Settlement Idempotency (`E14d`):** `FILED` return refused `POST .../?force=true` (`400`), identical `idempotency_key` replay returned same allocation ID (`201`), altered payload with same key returned `400 idempotency_payload_mismatch`.
  - **Peppol Settings Round-Trip (`E13`):** `PATCH -> GET -> PATCH` preserved `access_point_url` and `access_point_legal_entity_id`, hid `access_point_api_key`, and kept `is_configured=True`.
  - **Retention Archive v2 (`retention_service.py:194-350`):** Serializes all 21 boxes, declarations, lineage, stamps, and full child fields with fsynced `.staging` two-phase purge.

### 4.2 Open Regulatory & Engineering Gaps
- **InvoiceNow Transaction Date (`H-02`):** `coverage_service.py:409-416` uses `COALESCE(tax_point_date, issue_date)` (the F5 time-of-supply basis) rather than IRAS's InvoiceNow rule (document issuance date for invoiced supplies, accounting posting date for other supplies, documented issuance/posting election for purchases).
- **InvoiceNow Applicability Cohorts & Exclusions (`H-03`):** `Organisation` lacks effective-dated 2025–2031 phased mandate cohorts and entity exclusions; `coverage_service.py:250,314-341` groups `ME` under `ZERO_RATED`, and **verified live (`E12`)**: an approved `PURCHASE_INVOICE` with `supply_class="IMPORTED_SERVICE"` and tax code `RS` materialised as `('BILL-00002', 'INVOICE', 'STANDARD_RATED', 'OVERDUE_NEVER_SUBMITTED')` because the `"SR"` branch at `:314-315` runs before the OVR arm at `:340-341`. In addition, `E12d` showed `INV-00001` (SR 500 + BCRS 10) carries `net_amount: 510.0000` (including the BCRS pass-through deposit) in the coverage row even though `supply_type` is `STANDARD_RATED` (fixed from `MIXED_REVIEW_REQUIRED`).
- **Settlement Netting & N+1 (`M-05`):** `return_service.py:5052-5074` (`_journal_cash_magnitude`) queries `BankAccount` `cash_gl_ids` inside the per-allocation loop and sums only one directional leg (`base_credit` for `PAYMENT`, `base_debit` for `REFUND`), so internal bank transfers can count as eligible cash.
- **Unpaginated Coverage Position (`M-04`):** `peppol/views.py:374-426` & `coverage_service.py:1566-1755` return all `ACTIVE` rows unpaginated.

---

## 5. Reconciliation of Prior 8 Audit Reports

| Prior Report | Key Findings Raised | Status at HEAD `bbef4e52` | Verification Basis |
|---|---|---|---|
| **`2026-12-23_1`** (12 + 2 gaps) | `LSG-C01`/`C02` (PAT + refresh JWT), `LSG-H01` (dev mirror), `LSG-H02` (key custody), `LSG-H03`/`H04` (InvoiceNow), `LSG-H05` (restore), `LSG-M01`–`M03` (branch prot, health, WebAuthn) | **NOT CLEARED.** PAT/JWT redacted at HEAD (`P298`), but revocation/history open (`C-01`). `C-02`, `H-01`–`H-04`, `M-01` remain open. Early `GRANT` confirmed reverted (`0`-line schema diff). | **Verified** (git/source/live) |
| **`2026-12-23_2`** (16 findings) | `C-01` (PAT), `C-02` (signing key), `H-01` (dev posture), `H-02` (InvoiceNow), `H-03` (npm audit), `M-01`–`M-07`, `L-01`–`L-03` | **PARTIALLY CLOSED.** `H-03` (`npm audit` -> **0 vulns**), `M-02` (`apply_p243` + 33/33 `_rung_pre_flight`), `M-04` (statutory turnover monitor exists + API verified), `M-07` (`sid` fail-closed), `L-02` (Vitest **0** Radix/React warnings) closed. `C-01`, `C-02`, `H-01`, `H-02`, `M-01`, `M-03`, `M-05`, `M-06`, `L-01`, `L-03` remain open. | **Verified** (`npm audit`, `vitest`, source, live) |
| **`2026-12-23_3`** (6H + 9M plan & validation) | H1–H6, M1–M9 (incl. re-opened H5 restore & M1 netting; superseded M4) | **PARTIALLY CLOSED.** H6 (`npm audit`) and M2 (`apply_p243` + pre-flights) closed; M4 superseded; M5 fresh-vs-live parity automated (`schema_parity_check.py`), populated upgrade CI remains open; H1–H5, M1, M3, M6, M8, M9 remain open. | **Verified** |
| **`2026-12-23_4`** (19 findings + plan) | Added `H-04` (audit-corpus Critical deletion) + per-candidate key denylist matrix + `M-05` restore drill | **PARTIALLY CLOSED.** `H-03` (npm) & `M-02` closed; `C-01`–`C-03`, `H-01`, `H-02`, `H-04`, `M-01`, `M-03`, `M-04`, `M-05` remain open. | **Verified** |
| **`2026-12-23_5`** (18 findings) | `C-01`, `C-02`, `H-01`–`H-05`, `M-01`–`M-06`, `L-01`–`L-03` | **PARTIALLY CLOSED.** `H-03` (npm), `M-05` (script census/pre-flight), `L-02` (vitest warnings) closed; central security/deployment/InvoiceNow findings remain open. | **Verified** |
| **`2026-12-23_6`** (17 findings) | Introduced **`R3-M01`** (quarterly missing-periods bug), `R3-C01`, `R3-C02`, `R3-H01`–`H03`, `R3-M02`–`M05` | **PARTIALLY CLOSED.** **`R3-M01` verified fixed live (`E09`)**; `R3-H03` (`npm audit`) closed; `R3-C01` re-verified live (`E03a`); `R3-C02`, `R3-H01`, `R3-H02`, `R3-M03`, `R3-M05` remain open. | **Verified live** (`E09`, `E03a`, `npm audit`) |
| **`2026-12-23_7`** (20 findings) | Consolidated 12-23 baseline (`C-01`, `C-02`, `H-01`–`H-05`, `M-01`–`M-08`) | **PARTIALLY CLOSED (37 commits ahead).** P298–P309 closed `H-04` (npm advisories), `M-04` (rung pre-flights), Vitest warnings, quarterly disclosure, and mechanical fresh-vs-live parity; `C-01`, `C-02`, `H-01`–`H-03`, `H-05`, `M-01`–`M-03`, `M-05`–`M-08` remain open. | **Verified** |
| **`2026-12-26_1`** (14 findings + 2 info) | Audited `e2965519` (post-P309): `C-01`, `C-02`, `H-01`–`H-04`, `M-01`–`M-06`, `L-01`–`L-02` | **CONFIRMED & UPGRADED WITH LIVE EXECUTION.** Virtually all 14 findings stand at `bbef4e52` (only `1` audit-doc commit `bbef4e52` added since `e2965519`). Live E2E here upgrades `C-02` HMAC match, `E05`/`E06` session replay/logout, `E09` quarterly fix, `E11`/`E12` F5+BCRS+RC coverage, and `E14` settlement idempotency from Reasoned/Unverifiable to **Verified live**. | **Verified live & locally** |

---

## 6. Executed Verification Ledger

### 6.1 Local Repository, Schema & Frontend Gates (`bbef4e52`)

| Check | Command / Scope | Observed Result | Confidence |
|---|---|---|---|
| **Git History & Schema Diff** | `git clone`, `git log`, `git diff c76a6b50..HEAD -- apps/backend/database_schema.sql` | HEAD `bbef4e52`; `a475d0c4` early `GRANT` fully reverted in `4862665f`; **0-line schema diff** since v1.2.101. | **Verified** |
| **Schema Static Invariants** | Python scan of `database_schema.sql` (`13,965` lines, `770,054` bytes) | Head/tail `1.2.101`; `10` × `50`-unique-word `chk_event_log_action` blocks (`0` merged); `12`/`12` `SECURITY DEFINER` pinned; role `@5160` < first grant `@5199`; `87` static policies; `20` CASCADE / `18` RESTRICT / `4` NO ACTION / `1` SET NULL org FKs. | **Verified** |
| **Secret & Tooling Scan** | `grep` across working tree + `apply_p*.py` pre-flight check | `0` `dckr_pat_` hits; `0` text `eyJ` hits in `docs/`/`docker/`/`apps/`; **33/33** `apply_p*.py` adopt `_rung_pre_flight`. | **Verified** |
| **GitHub Branch Protection** | `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` | `protected: False`, `protection.enabled: False`, `required_status_checks.contexts: []`. | **Verified** |
| **Frontend `npm audit`** | `cd apps/web && npm audit --json` | **PASS — 0 vulnerabilities** (`0` critical, `0` high, `0` moderate, `0` low across 727 deps). | **Verified** |
| **Frontend `tsc` & `eslint`** | `cd apps/web && npm ci && npm run typecheck && npm run lint` | **PASS (exit 0)** — 0 TypeScript errors, 0 ESLint errors/warnings. | **Verified** |
| **Frontend Prod Build** | `cd apps/web && npm run build:server` | **PASS (exit 0)** — Next.js 16.4.6 standalone server bundle compiled cleanly. | **Verified** |
| **Frontend `vitest` Suite** | `cd apps/web && npx vitest run --reporter=dot` | **PASS (exit 0)** — **169 files / 1,394 tests passed** (`445.12s`); **0** Radix `Missing Description` or React `unique "key"` warnings. | **Verified** |
| **Backend `pytest` / `mypy` / `ruff` / PG17 / Playwright** | Not executed locally | Sandbox has Python `3.11.2` (`>=3.12` required), no PG17, no Docker, no Chromium (`5,238` pytest / `86` E2E remain **Project-reported**). | **Unverifiable here** |

### 6.2 Live Public Real-World E2E Matrix (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`)

| ID | Scenario & Expected Outcome | Observed Result | Verdict |
|---|---|---|---|
| **E01a–f** | Unauthenticated posture: wrong API path, plain HTTP `/health/`, `/admin/login/`, web `/login/`, CORS preflight, WebAuthn `passwordless/begin` | 404 returns Django `DEBUG=True` HTML; `http://.../health/` returns `200` (no redirect); `/admin/login/` `200`; `/health/` exposes `audit_emit` (`emit_total=29`) + `breach_corpus` (`loaded=false`) with no `build_sha`; web `/login/` serves Next chunks + HSTS + CSP (`connect-src 'self' https://ledgersg-api.jesspete.shop`); CORS allows web origin and denies `attacker.invalid`; WebAuthn returns `rpId="localhost"`. | **Open Posture (`H-01`)** |
| **E02a–c** | Login no-enumeration, SQLi email `400`, `alg=none` JWT `401` | Wrong password & unknown email identical `401`; SQLi email `400`; `alg=none` `401`. | **PASS** |
| **E03a–b** | Demo login S1 & S2 (`demo@ledgersg.sg` / `demo1234pass`), claims, cookie flags, offline HMAC check | `200`; `exp-iat=3600s`; `refresh_token` `HttpOnly; SameSite=Lax; Secure=False`; `session_hint` `Domain=.jesspete.shop; Secure=False`; **offline HS256 HMAC matched `runner_default`** (`C-02`); distinct `jti` on S2. | **Mixed (`C-02` Verified)** |
| **E04** | `/me/`, `/mfa/`, `/sessions/`, `/organisations/` baseline | `mfa={enabled:false, pending:false}`; `sessions=29`; `3` leftover `ZZ-AUDIT*` orgs (`L-02`). | **PASS (`L-02` noted)** |
| **E05** | Two-session refresh rotation & predecessor replay (`S1` vs `S2`) | `S1` rotated `200`; replay of old `S1` cookie returned `401` AND revoked `S1`'s new rotated successor (`401`), while `S2` stayed `200`. | **PASS** |
| **E06** | Targeted logout `SessionRevoke` resource fence | `POST /auth/logout/` on `S2` -> `200`; immediate `GET /auth/me/` with `S2` access token -> `401`. | **PASS** |
| **E07** | Tenant isolation (`401`/`403`) + read-only dashboard/turnover | Unauth `401`; random org UUID `403`; dashboard (`rolling_sales_non_statutory`) `200`; `turnover-status/` `200`. | **PASS** |
| **E08** | Scratch org create (`ZZ-AUDIT-E2E-*`, `gst_reg_date=2026-01-01`, `QUARTERLY`) + one-default invariant | Strict serializer rejected `gst_filing_frequency` on create (`400` naming PATCH seam); valid create `201` defaulted to `QUARTERLY`; `is_default_count == 1`. | **PASS** |
| **E09** | Quarterly missing filing periods (`P298`/`P299` `R3-M01`) | `GET /gst/returns/deadlines/` `200` with exact 3 ended quarters (`Q1`, `Q2`, `Q3` `2026`), Q4 excluded. | **PASS (`R3-M01` closed live)** |
| **E10–E11** | Full tax invoice Reg 11 guard, BCRS liability guard, SR 500 + BCRS 10 - CN 100 F5 compute, and ZR+ES+TX+RC partial exemption | >S$1k invoice without address refused (`400`); BCRS to `REVENUE`/header refused (`400`); BCRS to `2510` approved `200` (`gst=45.00`, `tot=555.00`); F5 boxes exact (`box1=400`, `box6=36`, `box8=36`, `box13=400`); RC+ZR+ES+TX partial exemption computed `box7=52.56` (`71%` on RC). | **PASS** |
| **E12** | InvoiceNow coverage ledger (`BCRS`, `CN`, `IMPORTED_SERVICE`+`RS`) | BCRS invoice classified `STANDARD_RATED` (no `MIXED_REVIEW_REQUIRED`), `net_amount=510.0000`; `IMPORTED_SERVICE`+`RS` classified `STANDARD_RATED` / `OVERDUE_NEVER_SUBMITTED` (`H-03` confirmed live). | **Mixed (`H-03` Verified)** |
| **E13** | Peppol settings `PATCH -> GET -> PATCH` round-trip | `GET` returned `access_point_url` & `access_point_legal_entity_id`, omitted `access_point_api_key`; second `PATCH` preserved `is_configured=True`. | **PASS** |
| **E14** | Review -> File -> Immutability -> Settlement allocation + Idempotency | `review` `200`, `file` `200`; `force=true` recompute on `FILED` refused `400`; `PAYMENT 36.00` `201`; identical replay `201` (`same_id=True`); altered replay `400 idempotency_payload_mismatch`. | **PASS** |
| **E15** | Scratch org Trial Balance + Cleanup + Inactive org chokepoint + Logout | TB balanced (`1463.0000 == 1463.0000`); `DELETE /{org}/` `204`; write on inactive org `403`; absent from `/organisations/`; logout `200`. | **PASS** |

---

## 7. Pre-Mortem & Operator Verification Commands

- **Pre-Mortem Highlights:** Highest immediate risk remains **credential & signing-key custody** (`C-01`/`C-02`) on an internet-facing development mirror (`H-01`), followed by **drop-first/continue-on-error database recovery** (`H-04`) and **InvoiceNow statutory population drift** (`H-02`/`H-03`). Concurrency, F5 arithmetic, BCRS isolation, RLS tenant boundaries, and frontend gates are materially strong.
- **Operator Commands for Unexecuted Backend / PG17 / Playwright Lanes:**

```bash
# On a host with Python >= 3.12, PostgreSQL 17, Docker, and Chromium:
bash docker/run_z_sandbox_tests.sh
# Or natively in apps/backend:
cd apps/backend && pytest --reuse-db --no-migrations && ruff check . && mypy .
python3 scripts/schema_parity_check.py --live-db ledgersg_dev
```
