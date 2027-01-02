# LedgerSG — Comprehensive Independent Code Review, Regulatory Audit & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2027-01-02 (UTC / Asia/Singapore) |
| **Operating Mode** | **Mode C — Audit / Review + Live Non-Destructive E2E Validation.** Zero source, schema, configuration, test, or GitHub files in the audited repository were modified. |
| **Repository & Audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`976b74e2b6bfd4f2bdf9da9951753ff6ac8483b1`** (`z_sandbox verify fix applied`, 2027-01-02 18:11:04 +0800); latest application code wave **`dd9329a9`** (**P353** / session 711, `CHANGELOG.md` **3.174.0**) |
| **Schema Audited** | `apps/backend/database_schema.sql` **v1.2.109** (`14,544` lines, `806,921` bytes, SHA-256 `4705bbbde4a32462c3bbee33ad9b9515b4107d315185478941e4f387d8744dec`; project-reported census `48` domain objects / `158` RLS policies) |
| **Live Public Targets Tested** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` (rebuilt mirror observed live with `demo@ledgersg.sg` `created_at = 2027-01-02T18:15:50+08:00`) |
| **Prior Reports Audited (9)** | `2027-01-02_1`, `2027-01-01_1`, `2026-12-31_2`, `2026-12-31_1`, `2026-12-30_4`, `2026-12-30_3`, `2026-12-30_2`, `2026-12-30_1`, `2026-12-29_5` |
| **Skills Applied (`skills/`)** | `code-review-and-audit`, `code-review-checklist`, `security-and-hardening`, `verification-and-review-protocol` (selected via `skills/skills-catalog.md`, treated strictly as review methodology) |
| **Release Verdict** | **NO-GO** for production workloads, real taxpayer/customer data, statutory GST/InvoiceNow reliance, or uncontained public exposure. **PASS (with documented findings)** for isolated synthetic dev-mirror demonstration. |

> **Confidence & Verification Legend**
> - **Verified** — directly executed and observed against the live public services, local Playwright/Chromium, `npm audit`, or exact static/AST inspection on cloned HEAD `976b74e2`.
> - **Reasoned** — logical consequence directly inferred from inspected source/DDL without executing that runtime branch locally.
> - **Project-Reported** — suite counts and parity results recorded in `scripts/status_manifest.json` (`6,131` pytest / `1,565` vitest / `96` e2e / badge `7,792`) and `CHANGELOG.md`, not re-executed locally due to sandbox constraints.
> - **Unverifiable** — environment lacks PostgreSQL 17 server, Python 3.12+ (`Python 3.11.2` installed), and Docker daemon; dynamic PG17 schema load, backend `pytest`/`ruff`/`mypy`, and full 96-spec Playwright runs could not be executed locally.
> - *Safety hygiene: all live synthetic accounting writes used isolated `ZZ-AUDIT-*` organisations with `-NOT-IRAS` references, soft-deleted (`204`), original default organisation restored (`200`), and all test sessions logged out (`200`). No secret/PAT/session cookie/full JWT is reproduced.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Headline |
|---|---:|---|---|
| **Critical** | **2** | **C-01**, **C-02** | **C-01:** Public API continues to sign HS256 JWTs with the repository-published `Z_SANDBOX_SECRET_KEY` fallback (`Verified` live via offline HMAC on own token). **C-02:** Historical Docker Hub PAT and session-credential exposure in git history lacks public revocation/purge closure evidence (`Unverifiable` validity). |
| **High** | **6** | **H-01** … **H-06** | **H-01:** Public host serves an internet-exposed development mirror (`DEBUG=True` HTML 404 URLconf leak, `/admin/login/` 200, `next dev` HMR/`'unsafe-eval'` CSP, non-`Secure` cookies, `rpId="localhost"`, plain-HTTP 200 without HSTS, no `build_sha`). **H-02:** `config/settings/service.py` still omits `production.py`'s `_KNOWN_DEFAULT_KEYS` denylist, `.strip()`, `"change-me"` check, and `RATELIMIT_IP_META_KEY`/`TRUSTED_PROXIES` gate. **H-03:** Current IRAS F5/F7 form layout (`10a/b/c`, `11` Revenue, `12` RC, `13a/b`, `14` LVG, `15a–d` IGDS) and **2027 SCTP reviewer declaration** remain absent (`GSTA-01` facts landed in P349; tax-owner ruling pending). **H-04:** Regulation 34 business classification is disclosure-only and overstates Box 7 (`GSTA-02` baseline landed in P352; tax-owner ruling pending). **H-05:** InvoiceNow coverage lacks effective-dated 2025–2031 mandate cohorts and uses F5 `tax_point_date` instead of direction-aware issuance/posting dates (`GSTA-05`). **H-06:** Filed GST figures are not reconciled against GL `1600`/`2600`, apportionment failures swallow as `posting_error`, and GST settlement `/pay/` & `/allocations/` post no GL clearing journal (`GSTA-06`). |
| **Medium** | **9** | **M-01** … **M-09** | **M-01 (NEW — Verified live & at source):** `CORSJWTAuthentication` raises SimpleJWT's `AuthenticationFailed(..., code="access_revoked")` which misses `_DRF_NATIVE_CODE_MAP.get(type(exc), "error")`, returning `error.code = "error"` with `details: {"code": "access_revoked"}` on 401 instead of `error.code = "access_revoked"`. **M-02 (NEW root cause — Verified live & at source):** `AccountService.list_accounts` silently filters `parent__isnull=True` when `code`/`search`/`account_type`/`is_bank`/`parent_id` are omitted, hiding all 37 seeded child accounts (`2510`, `1600`, `2600`, `2100`, `1200`, `1100`) — this is the real cause of `2027-01-02_1` `F-05` and `audit_live_api.py`'s 46/1/47 failure, NOT a mirror seeding deficit. **M-03:** `GSTA-03` De Minimis disclosure-only under-claim & Apr–Jun-only LPA (`P353` baseline landed). **M-04:** Mixed-tax invoices park in `MIXED_REVIEW_REQUIRED` / `REVIEW_REQUIRED` and never count toward `overdue`/`never_submitted` totals (`F-04`/`GSTA-04`). **M-05:** `gst.compute_f5_return` SQL twin carries due-date and RC posting-type drift (queued for `v1.2.110`). **M-06:** Part-payment deposit shifts 100% of invoice `tax_point_date`. **M-07:** Restore script/runbook retains broad FK tolerance and non-atomic cutover residuals (`H-07`). **M-08:** `main` branch unprotected (`protected: false`) and commits unsigned (`%G? = N`). **M-09:** Coverage totals/staleness unbounded Python scans (`coverage_position()`), stale `SCHEMA_BUILD_VERSION = "1.2.97"`, pre-P330 rows unmigrated, and `populated_upgrade_parity.py` starts at `v1.2.102`. |
| **Low** | **7** | **L-01** … **L-07** | **L-01:** `MFAA-05` two-manager staggered factor-less enrolment grace renewal loop (`P348` triage landed). **L-02:** `MFAA-07` MFA tables lack DB `CHECK` constraints (`P350` `v1.2.110` proposal annexed). **L-03:** `Box 11`/`12` remain memo-only and do not move `Box 8` (`Verified` live). **L-04:** Web CSP blocks Cloudflare-injected `static.cloudflareinsights.com` beacon (`Verified` in Playwright console). **L-05:** `database_schema.sql` §15 `ALTER DEFAULT PRIVILEGES IN SCHEMA audit` lacks `FOR ROLE` scoping on `v1.2.109` revoke; `gst.prevent_filed_return_mutation` blocks `NULL -> dict` declaration introduction; `claim_webauthn_credential` fallback lacks `ORDER BY`. **L-06:** Fail-open audit emission legs (`MFA_STEP_UP`, `MFA_DEVICE_LOCKED`, `RECOVERY_CODE_USED`) and `RECOVERY_CODE_USED` overloading for regeneration. **L-07:** Mobile safe-area insets unimplemented (`shell.tsx`), `_cors_allows` case-sensitive netloc (confirmed intentional by `P346`), and shared demo-account tombstone accumulation. |
| **Informational** | **3** | **I-01** … **I-03** | **I-01:** Local `FILED` / `DELIVERED` / `is_configured` remain local workflow states, not IRAS/myTax/C5 statutory receipts. **I-02:** Full `pytest` (`6,131`), `vitest` (`1,565`), Playwright (`96`), and PG17 load/upgrade drills are `Project-Reported` only in this sandbox. **I-03:** Transitive `weasyprint==70.0` / `pillow` watch (`npm audit` is 0 vulnerabilities). |

### 1.2 Major Progression Since `2027-01-02_1` (Waves P346–P353)

Between `0cc26c03` (audited in `2027-01-02_1`) and HEAD `976b74e2` (`P346`–`P353` + owner `z_sandbox` verify updates), the team resolved multiple high-value items while **preserving schema `v1.2.109` with zero regressions**:
- **Closed at Source (`Verified`):**
  - `2026-12-31_2` **C-02** (`health_check` `@transaction.non_atomic_requests` landed at `P340`, `config/urls.py:93`).
  - `2026-12-31_2` **C-01b** (`MaskingReporterFilter` masking `REDIS|CELERY|DSN|AMQP|BROKER|LOCATION|_URL|CSRF` landed at `P347`, `config/settings/reporter_filter.py`).
  - `2026-12-31_2` **M-05** (all 8 divergent child model FKs aligned to `DO_NOTHING` + whole-tree `pg_constraint` parity gate at `P347`/`P348`).
  - `2027-01-01_1` **N-02** (recovery script `already exists` regex scoped to `{TEST_DB,DEV_DB}{RESTORE_SUFFIX}` at `P347`).
  - `2027-01-02_1` **MFAA-03** (surrogate-safe TOTP comparator at `P346`), **MFAA-06** (`is_active` re-checked on refresh rotation + passkey login finish at `P349`), **MFAA-04** (`confirm_enrollment` honours `_record_success` rowcount at `P350`), **MFAA-01** (`MFA_RECOVERY_PEPPER_REQUIRED` runtime mint gate in `production`/`service` at `P350`), **P351** (contained stack `docker-compose.yml` + `backend_api_service_docker.sh` now mint & require `MFA_ENCRYPTION_KEY` and `MFA_RECOVERY_PEPPER`), **MFAA-09** (`deactivate` docstring corrected at `P351`).
  - `2027-01-02_1` **GSTA-09 / F-15** (`TaxCodeListSerializer` & `TaxCodeDetailSerializer` expose `is_reverse_charge` and `is_residual_input_tax` at `P346` — **`Verified` live**; web `invoice-line-row.tsx` renders hints at `P347`).
  - `audit_live_api.py` & `audit_zero_filing.py` fixed to read `submission_status`, split pure-RC purchase, and exit non-zero on failures (`P346`/`P347`).
  - `docs/AUDIT_INDEX.md` consumption map backfilled for all 100 reports (`P347`–`P353`).
- **Triage & Ruling Baselines Landed (`Verified`):** `MFAA-05` (`P348`), `GSTA-01` (`P349`, establishing 1 Jan 2023 effective date), `MFAA-07` (`P350` `v1.2.110` proposal), `GSTA-02` (`P352` with freeze gate), `GSTA-03` (`P353` with freeze gate).

---

## 2. Scope, Architecture & Methodology

### 2.1 Architecture & Documentation Reviewed
Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docs/AUDIT_INDEX.md`, `docs/REMEDIATION_PLAN_2027-01-02_P346.md` through `_P353.md`, `docs/GSTA01..03`, `docs/MFAA05/07`, and the Docker family (`docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-dev-sandbox-verify.sh`, `docker/z-dev-sandbox-verify.env`, `docker/z-dev-sandbox.env`, `docker/z-dev-sandbox.sh`, `docker/readme_cloudflare_tunnel_config.md`).

### 2.2 Skills Applied
Consulted `skills/skills-catalog.md` and applied:
- `skills/code-review-and-audit/SKILL.md` (tiered pipeline & severity taxonomy)
- `skills/code-review-checklist/SKILL.md` (12-category tactical scan)
- `skills/security-and-hardening/SKILL.md` (OWASP Top 10, secrets, auth, headers, cookies)
- `skills/verification-and-review-protocol/SKILL.md` ("Iron Law" — no claims without fresh verification evidence)

---

## 3. Critical Component Audit: `apps/backend/database_schema.sql` (`v1.2.109`)

**Verdict: NO REGRESSION.**
- **Commit History (`git log apps/backend/database_schema.sql`):** Inspected `8d722733` (`P332` v1.2.108), `0f6a1843` (`P334` reload-guard value check), `caa709f8`/`9eeae455` (`P336` v1.2.109), `26e0579e` (`P337`), and `2b280a0a` (`P338`). Waves `P339`–`P353` did not alter `database_schema.sql`, preserving `v1.2.109` intact.
- **Static Invariants Verified at HEAD `976b74e2`:**
  - `14,544` lines, `806,921` bytes, SHA-256 `4705bbbde4a32462c3bbee33ad9b9515b4107d315185478941e4f387d8744dec`.
  - Header (`-- Version: 1.2.109`) and EOF footer (`LedgerSG v1.2.109`) match.
  - `\set ON_ERROR_STOP on` sits at line 69, preceding the populated-database reload guard (lines 91–117) and `DROP SCHEMA ... CASCADE`.
  - Value-checked reload guard (`\if :{?ledgersg_force_reload}` → `\if :ledgersg_force_reload`) ensures `-v ledgersg_force_reload=0` / `false` aborts rather than wiping populated databases.
  - Static DDL counts: `83` `CREATE TABLE` statements (47 domain tables + framework/partition tables), `1` `CREATE VIEW`, `89` `CREATE POLICY`, `53` `SECURITY DEFINER`.
  - `chk_event_log_action` (10 blocks; final block 34 words + `audit.append_event` whitelist): **0 merged words** with embedded spaces/newlines.
  - `v1.2.109` hardening items verified at source: `email_outbox_kind_check` widened (`MFA_ENABLED`, `MFA_PASSKEY_ADDED`); `ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT ON TABLES FROM ledgersg_app`; `gst.prevent_filed_return_mutation` `FILED->AMENDED` append-only JSONB containment `<@` + prefix `left()` check; `core.claim_webauthn_credential` live-first resolution (`revoked_at IS NULL`); `gst.prevent_snapshot_rewrite` (`trg_return_snapshot_immutable`) blocking snapshot changes unless `computed_at` updates; `1.2.90`/`1.2.91` fresh-boot relabel placed safely below the rung-applier extraction fence.
- **Dynamic Boundary (`Unverifiable` locally):** No PostgreSQL 17 server binary exists in this sandbox; fresh PG17 load and `populated_upgrade_parity.py` remain `Project-Reported` green (`P353`) and previously independently verified at `v1.2.109` in `2027-01-02_1`.
- **Known Queued Schema Debt (registered for `v1.2.110`):** `gst.compute_f5_return` SQL twin drift (`M-05`), `ALTER DEFAULT PRIVILEGES` missing `FOR ROLE` (`L-05`), `MFAA-07` MFA table CHECK constraints (`L-02`), and `RECOVERY_CODES_REGENERATED` audit/outbox vocabulary (`L-06`).

---

## 4. MFA, Authentication & Session Deep Dive

### 4.1 Controls Verified Sound at Source & Live
- **Token & Cookie Design (`auth.py`, `auth_service.py`, `_refresh_cookie.py`):**
  - Browser-shaped `POST /api/v1/auth/login/` omits `refresh` from the JSON body (`{"tokens": {"access", "access_expires"}}`) and sets `HttpOnly; SameSite=Lax; Path=/api/v1/auth/` `refresh_token` + `Domain=.jesspete.shop` `session_hint` (`Verified` live).
  - Explicit API clients (`X-LedgerSG-API-Client: v1`) receive `refresh` in body; refresh rotation blacklists the predecessor; replay of a rotated refresh token triggers `_revoke_replayed_lineage` and kills the rotated successor (`Verified` live: `401 Refresh token has been revoked.`).
  - Cross-site guard (`_same_site.py`): blocks `Sec-Fetch-Site: cross-site` AND `same-site` sibling subdomains (`Origin: https://evil.jesspete.shop`) with `403 cross_site_request_refused` and `"details": {}` (`Verified` live).
- **MFA & Privilege Controls (`mfa_service.py`, `webauthn_service.py`, `org_policy_service.py`):**
  - TOTP precedence over passkey login (`_refuse_totp_precedence`), `factor_add` step-up on adding a second factor, `org_policy` step-up on policy PUT, `sid`-keyed re-auth lockout lane (`_reauth_lane_keys`), passkey revival & lock reset on re-enrolment, `is_active` re-checks on refresh rotation and passkey finish (`P349`), `confirm_enrollment` `_record_success` rowcount check (`P350`), surrogate-safe TOTP comparator (`P346`), `MFA_RECOVERY_PEPPER_REQUIRED=True` in `production`/`service` (`P350`), and contained-stack auto-minting of `MFA_ENCRYPTION_KEY`/`MFA_RECOVERY_PEPPER` (`P351`).

### 4.2 Open MFA / Auth Defects
1. **`C-01` (Critical, Verified Live):** The live mirror still signs HS256 JWTs with the published fallback key in `docker/run_z_sandbox_tests.sh:93` (`hmac.compare_digest` matched on review-owned demo access token).
2. **`H-02` (High, Verified at Source):** `config/settings/service.py:70-77` still only checks `len(SECRET_KEY) < 50` and `startswith(("django-insecure", "django-secret-key-for-"))` — it lacks `production.py:96-136`'s `_KNOWN_DEFAULT_KEYS` denylist (which includes the 63-char z-sandbox key), `.strip()`, `"change-me"`/`"change_me"` checks, and the `if RATELIMIT_IP_META_KEY and not TRUSTED_PROXIES` fail-closed check.
3. **`M-01` (Medium — NEW, Verified Live & at Source):** Credential-less logout (`POST /api/v1/auth/logout/` without refresh credential) successfully revokes the caller's `sid` lineage, and subsequent `GET /api/v1/auth/me/` returns `401` — **however**, the JSON response body is:
   `{"error": {"code": "error", "message": "Session revoked by a security event; sign in again.", "details": {"code": "access_revoked"}}}`
   Root cause: `CORSJWTAuthentication.get_user()` (`apps/core/authentication.py:9`) raises `rest_framework_simplejwt.exceptions.AuthenticationFailed(..., code="access_revoked")` (a subclass of DRF's `AuthenticationFailed`). In `common/exceptions.py:425`, `_envelope_drf_native` executes `_DRF_NATIVE_CODE_MAP.get(type(exc), "error")`, which fails exact-type lookup on SimpleJWT's subclass, defaults `error.code` to `"error"`, and leaks `"code": "access_revoked"` into `details`! Furthermore, `test_logout_without_credential_p336.py:111` asserted `"sign in again" in str(response.data).lower()` rather than `response.json()["error"]["code"] == "access_revoked"`, letting the regression pass undetected.
4. **`L-01` / `MFAA-05` (Low, Verified at Source):** Staggered two-manager factor-less grace renewal loop (`P348` baseline landed; owner ruling pending).
5. **`L-02` / `MFAA-07` (Low, Verified at Source):** MFA tables lack DB `CHECK` constraints (`P350` proposal annexed for `v1.2.110`).

---

## 5. GST Return, Chart of Accounts & InvoiceNow Deep Dive

### 5.1 Live-Verified GST & InvoiceNow Behaviour
- **Mixed F5 Arithmetic & Apportionment (`Verified` live):** Box 1 `1,900.00`, Box 2 `500.00`, Box 3 `300.00`, Box 4 `2,700.00`, Box 5 `700.00`, Box 6 `171.00`, Box 7 `57.15`, Box 8 `113.85`, Box 13 `2,300.00`; 87% standard-method apportionment (`residual 45.00 -> apportioned 39.15`).
- **Below-Direct Box 7 & F7 GL 1600 Tie-Out (`Verified` live):** F5 review override `Box 7 = 10.00` posted `reduction -8.00` to GL `1600` (`10.0000`); F7 override `Box 7 = 12.00` reversed F5 entry, posted adjustment, and reconciled GL `1600` to `12.0000` with durable `computed_boxes_snapshot` and `supersession_reversal`.
- **Immutability & Zero-Activity (`Verified` live):** Recomputing a `FILED`/`AMENDED` return returns `409 return_filed_immutable` with `"details": {}`. Zero-activity F5→F7 lifecycle passes `20/20`.
- **Tax Code Flags & Exclusions (`Verified` live):** `GET /gst/tax-codes/` now returns `is_reverse_charge: true` on `RS` and `is_residual_input_tax: true` on `TX-RE` (`P346`). Pure-RC bill classifies `OUT_OF_SCOPE` / `EXCLUDED` with IRAS exclusion text. When `2510` is fetched via `?code=2510`, adding a S$10.00 BCRS deposit line produces `net_amount = 2300.0000` (BCRS deposit properly excluded!). Pagination `?limit=1` returns 1 row + relative `pagination` envelope.
- **Settlement Allocation (`Verified` live):** `POST /gst/returns/{f7_id}/allocations/` records partial `PAYMENT` (`50.00`) and honours `idempotency_key` on retry (`201` returning identical allocation ID), while GL `2600` (`-171.0000`) / `2610` (`null`) remain untouched (`H-06`).

### 5.2 New Root-Cause Discovery: `M-02` (`F-05` CoA Child-Account Hiding)
- `2027-01-02_1` `F-05` and `REMEDIATION_PLAN_2027-01-02_P346.md` §2 attributed the absence of `2510 Deposits Received` in `GET /accounts/?is_active=true` and `GET /accounts/?limit=500` (returning `65` accounts instead of `102`) to a mirror-side seeding deficit.
- **Root Cause (`Verified` live & at source):** `core.seed_default_chart_of_accounts` seeds all 102 accounts properly on the mirror. However, `AccountService.list_accounts` (`apps/backend/apps/coa/services.py:111-116`) executes:
  ```python
  elif not code and not search and not account_type and is_bank is None:
      queryset = queryset.filter(parent__isnull=True)
  ```
  This hides all **37 child accounts** (`1010..1410`, `1510..1750`, `1600`, `2100..2610`, `2710..2740`) whenever no filter is passed — even when `?limit=500` or `?is_active=true` is specified! Proved live on a brand-new org: `?is_active=true` (`65`), `?limit=500` (`65`), `?code=2510` (`1`, `2510` present!), `?account_type=LIABILITY` (`17`, `2510` & `2600` present!), `?account_type=ASSET` (`24`, `1600` present!).

### 5.3 Open Statutory & Accounting Compliance Gaps
- **`H-03` (`GSTA-01`):** Boxes 10–21 follow the pre-2023 IRAS numbering (`10/11/12/13/14/15–17/18–21`) instead of current IRAS (`10a/10b/10c/11/12/13a/13b/14/15a–d`), and **2027 SCTP reviewer particulars** (effective for periods beginning 1 Jan 2027) are absent.
- **`H-04` (`GSTA-02`):** Regulation 34 classification is disclosure-only; `generate_f5` and `propose_lpa` apply Reg 33's `taxable + ES33` numerator (9-point Box 7 overstatement in the P156 fixture).
- **`H-05` (`GSTA-05`):** InvoiceNow coverage lacks 2025–2031 mandate cohort applicability and reuses F5 `tax_point_date` instead of direction-aware issuance/posting dates.
- **`H-06` (`GSTA-06`):** Filed GST figures have no pre-filing GL `1600`/`2600` tie-out gate; `file_return` swallows apportionment posting failures as `skip_reason: "posting_error"`; `/pay/` and `/allocations/` create no GL clearing journal.
- **`M-03` (`GSTA-03`):** De Minimis satisfaction is disclosure-only (`P353` baseline: S$404.51 under-claim vs Appendix 3), `propose_lpa` covers only Apr–Jun calendar-quarter filers, sums override-blind `apportioned_input_tax`, and omits para 8.6(a).
- **`M-04` (`GSTA-04`/`F-04`):** Mixed-tax invoices become `MIXED_REVIEW_REQUIRED` / `REVIEW_REQUIRED` and never appear in `overdue` or `never_submitted` totals.
- **`M-06`:** Partial sales deposit shifts 100% of invoice `tax_point_date` backward (`payment_service.py:811-814`).
- **`L-03` (`M-02` in `12-30_1`):** `Box 11`/`Box 12` overrides are memo-only and do not affect `Box 8` (`Verified` live: Box 11 `50.00` left Box 8 at `161.0000`).

---

## 6. Reconciliation of All 9 Specified Prior Audit Reports

| Report | Baseline Wave | Resolution Status at HEAD `976b74e2` (incl. `P346`–`P353`) | What Was Verified Closed Since Report | What Remains Open / Registered |
|---|---|---|---|---|
| **`2027-01-02_1`** | `P345` (`0cc26c03`) | **Substantially Triaged & Remediated** | Harness `F-01`/`F-02`/`F-09` (`P346`/`P347`), `MFAA-03` (`P346`), `MFAA-06` (`P349`), `MFAA-01`/`MFAA-04` (`P350`), `MFAA-09` + contained MFA keys (`P351`), `GSTA-09`/`F-15` (`P346`), `F-10` JSON 404 confirmed at HEAD (`P348`), baselines landed for `MFAA-05`/`GSTA-01`/`MFAA-07`/`GSTA-02`/`GSTA-03` (`P348`–`P353`) | `F-05` (real cause `M-02` identified here), `F-04`/`GSTA-04`, `GSTA-01`..`08` tax/accounting rulings, `MFAA-02` (by design), `MFAA-05`, `MFAA-07` (`v1.2.110`), `F-06`..`F-12` mirror posture |
| **`2027-01-01_1`** | `P339` (`b5116870`) | **Orphans Closed; Core Register Carried** | `N-02` recovery `already exists` regex scoped (`P347`); `12-31_2` `C-01b` & `M-05` closed (`P347`/`P348`); `AUDIT_INDEX` backfilled (`P347`) | `C-01`/`C-02`/`H-01` mirror/incident; `H-03`..`H-07`; `M-04`/`M-06`/`M-07`/`M-08`; `L-03` safe-area; `service.py` key/proxy gates |
| **`2026-12-31_2`** | `P339` (`edc0d904`) | **Critical Outage & C-02/C-01b/M-05 Closed; H-02 Open** | Live DB outage resolved (`healthy`); `C-02` (`health_check` `@non_atomic_requests`) fixed (`P340`); `C-01b` (`MaskingReporterFilter`) fixed (`P347`); `M-05` (child FK `DO_NOTHING`) fixed (`P347`/`P348`) | `C-03` (`C-01` key custody + historical PAT), `H-01` dev mirror, **`H-02` `service.py` `_KNOWN_DEFAULT_KEYS`/`TRUSTED_PROXIES` STILL OPEN**, `H-03`..`H-06`, `M-02`..`M-07`, `L-01`..`L-06` |
| **`2026-12-31_1`** | `P335` (`0bbc351f`) | **All Code-Level MFA/GST/Envelope Bugs Closed** | `MFA-01` (TOTP precedence + `factor_add`), `MFA-02` (`org_policy` step-up), `LOGOUT-01`, `REAUTH-01` (`sid` lane), `REG-01` (`request_f7` gates), `MFA-03`/`04`/`05`/`08`, `GST-02`/`06`/`07`/`08`, `PRI-01` (`details`), `OPS-02` (Redis URL), `DEP-04` (`boot_gates.py`) | `DEP-01`/`02`/`03` (mirror/key custody), `service.py` `_KNOWN_DEFAULT_KEYS` remainder, `GST-01` (100% tax-point shift), `REG-02` (InvoiceNow), `OPS-01` (restore residuals) |
| **`2026-12-30_4`** | `P335` (`0bbc351f`) | **Code Rows Closed; Trust/Regulatory Register Open** | `H-02` (`boot_gates.py`), `M-01`/`M-02`/`M-03`/`M-06`/`M-11`/`M-12`, `L-01`/`L-02`/`L-07` (`npm audit` 0) | `C-01`/`C-02`, `H-01`, `H-03`..`H-07`, `M-04`/`M-05`/`M-07`..`M-10`, `L-03`..`L-06` |
| **`2026-12-30_3`** | `P335` (`6bc96db9`) | **Code Rows Closed; Trust/Regulatory Register Open** | `M-01` (drill fail-closed), `H-02` (Origin arm), `v1.2.109` rung (`I-01`), recovery-code regen (`L-01`), F7/amend parity (`MFA-R3`) | `C-01`/`C-02`, `H-01`, `H-03`/`H-04` (`GST-03`/`04`), `GST-01`/`02` (SQL twin), `M-03` (`main` protection), `L-02`/`L-03` |
| **`2026-12-30_2`** | `P335` (`6bc96db9`) | **Code Rows Closed; Trust/Regulatory Register Open** | `H-02` (`boot_gates.py`), `M-02`/`M-03`/`M-05`, `L-01` (`regenerate-recovery-codes`), `v1.2.109` (`R-01`..`R-22` retained) | `C-01`/`C-02`, `H-01`, `H-03`..`H-07`, `M-01`/`M-04`/`M-06`..`M-08`, `L-03` |
| **`2026-12-30_1`** | `P335` (`337cf87a`) | **Code Rows Closed; Trust/Regulatory Register Open** | `H-05` (`boot_gates.py`), `H-06` (`request_f7`/`amend_return`), `M-01` (28 error envelopes), `M-06` (compactor Redis), `M-07` (atomic lint), `L-01` (`v1.2.109` default revokes), `L-02` (`sid` re-auth + regen), `L-03` (`_cors_allows` dispositioned by design) | `C-01`/`C-02`/`C-03`, `H-01`, `H-02`/`H-03`/`H-04`, `M-02`/`M-03`/`M-04`/`M-05`, `service.py` key/proxy remainder |
| **`2026-12-29_5`** | `P329` (`0c2fe255`) | **Substantially Code-Remediated; Core Register Open** | `C-03` (restore rewrite), `H-02` (below-direct GL reduction), `H-04` (new-row RS/BCRS exclusions), `L-01` (`decimal-gate.ts` 64-digit cap), `L-03` (all child ORM FKs aligned at `P347`/`P348`) | `C-01`/`C-02`, `H-01`, `H-03` (period clock/cohorts), `H-05` (current IRAS form), `M-01`..`M-03`, `L-02`/`L-04` |

---

## 7. Deployment, Docker & Cloudflare Tunnel Audit

- **Documentation & Container Parity (`docker/`):** `docker/docker-compose-z-dev-sandbox.yml`, `docker/run_z_sandbox_tests.sh`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/z-dev-sandbox.sh`, and `docker/z-dev-sandbox-verify.sh` are coherent for a 4-service **testing/demo mirror** behind Cloudflare Tunnel (`https://ledgersg.jesspete.shop/` → `:3000`, `https://ledgersg-api.jesspete.shop/` → `:8000`).
- **Live Mirror Posture (`Verified` on 2027-01-02):**
  - The mirror was rebuilt today (`demo@ledgersg.sg` `created_at = 2027-01-02T18:15:50+08:00`) and includes `P336`–`P353` behaviours (e.g., `details: {}` on `cross_site_request_refused`, `TaxCode` `is_reverse_charge`/`is_residual_input_tax`, `Close navigation` mobile drawer button).
  - `docker/z-dev-sandbox.env` omits `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_TRUSTED_PROXIES`, and `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` (and `P351` noted `MFA_ENCRYPTION_KEY`/`MFA_RECOVERY_PEPPER` are omitted on the mirror). Consequently, `/api/v1/health/` exposes telemetry unauthenticated without `build_sha`, passkeys bind to `rpId="localhost"`, `/api/v1/does-not-exist/` leaks Django `DEBUG=True` HTML, `/admin/login/` returns `200`, cookies lack `Secure`, plain HTTP API returns `200` without HSTS, and `next dev` serves HMR/dev chunks with `'unsafe-eval'` CSP.

---

## 8. Live Real-World E2E Test Execution Ledger

Executed on 2027-01-02 against `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/` using `demo@ledgersg.sg` / `demo1234pass`:

| Harness | Outcome | Key Verified Observations |
|---|---|---|
| `apps/web/audit_live_api.py` (repo script) | **46 passed / 1 failed / 47 (exit 1)** | Mixed F5 arithmetic, 87% apportionment, pure-RC `OUT_OF_SCOPE`, F5/F7 GL `1600` tie-outs (`10.0000` / `12.0000`), `return_filed_immutable` 409, and cleanup all passed. The 1 failure is `F-05` (`2510` missing from `?is_active=true`/`?limit=500` due to `M-02` `parent__isnull=True`). |
| `apps/web/audit_zero_filing.py` (repo script) | **20 passed / 0 failed / 20 (exit 0)** | Zero-activity F5→F7 lifecycle, durable `computed_boxes_snapshot`, `no_entry_to_reverse`, `AMENDED` transition, and cleanup passed. |
| `apps/web/audit-browser-probe.mjs` (repo script) | **8 / 8 passed (exit 0)** | Login, reload session persistence, `/reports/`, `/invoices/`, logout, no resurrection, 0 page errors. |
| Expanded API E2E (`/tmp/audit_expanded_api.py`) | **54 passed / 1 failed / 55** | Confirmed CORS allow/refuse, Fetch-Metadata + sibling-Origin `403`, browser body omitting `refresh`, `HttpOnly` refresh rotation + replay killing successor, foreign org `403`, `?code=2510` proving `2510` exists & BCRS S$10.00 excluded (`net_amount=2300.0000`), `?limit=1` pagination, `Box 11` memo-only, partial GST settlement allocation + idempotency. **The 1 failure surfaced `M-01` (`error.code = "error"` on `access_revoked` 401).** |
| Expanded Browser E2E (`/tmp/pw-audit/audit_browser_expanded.mjs`) | **14 / 14 passed (exit 0)** | Mobile `390x844` + desktop `1280x800`: unauth `/` → `/login/`, passkey button, login → `/dashboard/`, mobile drawer `[role="dialog"]` + `Close navigation` + `Escape`, 0 horizontal overflow, full reload persistence, Reports GST F5 tab, `/invoices/new/`, Settings MFA/Passkey/Policy cards, logout + reload no-resurrection, 0 page errors, 0 API 5xx. |

---

## 9. Detailed Findings Register (Standard Format, Ordered by Severity)

*(Every finding below carries Location · Description · Evidence · Impact · Severity · Recommended Fix · Confidence.)*

### Critical Findings

- **`C-01` — Public API signs HS256 JWTs with repository-published runner key**
  - **Location:** `docker/run_z_sandbox_tests.sh:93`; `docker/z-dev-sandbox.env:9`; `apps/backend/config/settings/base.py:418`; `development.py:30,137-141`.
  - **Description:** `base.py` binds `SIMPLE_JWT["SIGNING_KEY"]` to `SECRET_KEY` before `development.py` rebinds `SECRET_KEY`. The live mirror runs `development` settings with `Z_SANDBOX_SECRET_KEY` from `z-dev-sandbox.env:9`.
  - **Evidence:** Offline HMAC-SHA256 over a freshly issued demo access token matched the published 63-char fallback key (`hmac_matches_runner_key: true`, `exp-iat = 3600`, `tv = 0`).
  - **Impact:** Anyone reading the repository can forge HS256 Owner tokens for any user/organisation on the public mirror, bypassing all password/MFA/step-up controls.
  - **Severity:** **Critical**
  - **Recommended Fix:** Place public mirror behind Cloudflare Access (or take offline), rotate `Z_SANDBOX_SECRET_KEY` to an out-of-repo random key, remove committed secret defaults from `z-dev-sandbox.env` and `run_z_sandbox_tests.sh` fallback, and revoke all active sessions.
  - **Confidence:** **Verified** (live token HMAC + source).

- **`C-02` — Historical Docker Hub PAT & session-credential exposure lacks incident-closure evidence**
  - **Location:** Historical commits (`4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, `73cea861`) and owner-side registry/session records.
  - **Description:** Prior audit rounds documented a historical PAT and session tokens in git history; HEAD is scrubbed, but no public revocation/purge attestation exists.
  - **Evidence:** Historical commits remain in cloned history; no closure report found in `docs/`.
  - **Impact:** Unverified risk of prior credential validity or unpurged lineages.
  - **Severity:** **Critical**
  - **Recommended Fix:** Confirm and publish dated, redacted incident closure (PAT revocation, image digest inspection, session purge).
  - **Confidence:** **Verified** (history) / **Unverifiable** (current revocation).

### High Findings

- **`H-01` — Public internet-facing host exposes development infrastructure**
  - **Location:** Live `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/`; `docker/docker-compose-z-dev-sandbox.yml`.
  - **Description:** Public services serve `next dev` and Django `DEBUG=True` directly to the open internet without Cloudflare Access or production hardening knobs.
  - **Evidence:** Observed live: `/api/v1/does-not-exist-audit-probe/` returns Django `DEBUG=True` HTML 404 (`Page not found at ...`), `/admin/login/` returns `200`, `/health/` exposes unauthenticated `audit_emit`/`breach_corpus` (`loaded: false`) with no `build_sha`, plain HTTP `/health/` returns `200` without HSTS, `passwordless/begin/` returns `rpId: "localhost"`, cookies omit `Secure`, and web HTML loads `hmr-client` / `next-devtools` with `'unsafe-eval'` CSP.
  - **Impact:** Route/internals disclosure, inert breach screening, dead public passkeys, non-`Secure` cookie transport, and unverified runtime provenance.
  - **Severity:** **High**
  - **Recommended Fix:** Gate `*.jesspete.shop` behind Cloudflare Access or deploy `config.settings.production` + `next build && next start` with runtime-only secrets, `Secure` cookies, HSTS, enforcing CSP, `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, and public `WEBAUTHN_RP_ID`/`ORIGIN`.
  - **Confidence:** **Verified** (live probes & Playwright).

- **`H-02` — `config/settings/service.py` omits `production.py` key-custody denylist and proxy-trust gates**
  - **Location:** `apps/backend/config/settings/service.py:70-77` vs `apps/backend/config/settings/production.py:96-136`.
  - **Description:** While `boot_gates.py` (`E095`–`E101`) and `MFA_RECOVERY_PEPPER_REQUIRED=True` were shared with `service.py` (`P336`/`P350`), `service.py`'s module-level `SECRET_KEY` check still lacks `_KNOWN_DEFAULT_KEYS`, `.strip()`, `"change-me"`/`"change_me"`, and `if RATELIMIT_IP_META_KEY and not TRUSTED_PROXIES`.
  - **Evidence:** Inspected `service.py:70-77` at HEAD `976b74e2`: the 63-char published `ledgersg-z-dev-sandbox-...` key passes `len >= 50` and does not start with `django-insecure` or `django-secret-key-for-`, so `service.py` boots with a published JWT signing key and accepts spoofable proxy settings.
  - **Impact:** A Docker deployment booted under `config.settings.service` (used by `apps/backend/docker-compose.yml`) silently accepts a repo-published JWT signing key and misconfigured `RATELIMIT_IP_META_KEY`.
  - **Severity:** **High**
  - **Recommended Fix:** Move `_KNOWN_DEFAULT_KEYS`, `.strip()`, `"change-me"`/`"change_me"`, and `TRUSTED_PROXIES` validation into a shared module imported by both `production.py` and `service.py`, with parity tests.
  - **Confidence:** **Verified** (at source).

- **`H-03` — Pre-2023 IRAS F5/F7 box numbering and missing 2027 SCTP reviewer declaration (`GSTA-01`)**
  - **Location:** `apps/backend/apps/core/models/gst_return.py`; `apps/backend/apps/gst/serializers.py`; `apps/backend/database_schema.sql`.
  - **Description:** Boxes 10–21 use pre-1 Jan 2023 IRAS numbering instead of current `10a/10b/10c/11/12/13a/13b/14/15a–d`, and 2027 SCTP reviewer particulars are absent.
  - **Evidence:** Confirmed against `docs/GSTA01_BOX_LABEL_FACTS_P349.md` and current models/serializers at HEAD.
  - **Impact:** Transcription errors into myTax and missing statutory 2027 reviewer evidence.
  - **Severity:** **High**
  - **Recommended Fix:** Adopt `GSTA-01` option (a)/(b) per tax-owner ruling via effective-dated form-version labels/exports and add 2027 SCTP reviewer fields while preserving historical `FILED` records.
  - **Confidence:** **Verified** (at source & `GSTA01` primary citations).

- **`H-04` — Regulation 34 classification is disclosure-only and overstates Box 7 (`GSTA-02`)**
  - **Location:** `apps/backend/apps/gst/services/return_service.py:1564-1577, 4295-4310`; `docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md`.
  - **Description:** `generate_f5` and `propose_lpa` apply Regulation 33's `taxable + ES33` numerator regardless of `gst_org_classification = "regulation_34_business"`.
  - **Evidence:** `test_gsta02_ruling_freeze_p352.py` and `GSTA02` baseline confirm a 9-point recovery-rate overstatement (`97%` vs `88%`) on the P156 fixture.
  - **Impact:** Review-free Box 7 over-claim for Regulation 34 businesses unless manually overridden.
  - **Severity:** **High**
  - **Recommended Fix:** Execute `GSTA-02` option (b) (`7.1(d)(ii)` numerator branch in both `generate_f5` and `propose_lpa`) upon tax-owner sign-off.
  - **Confidence:** **Verified** (at source).

- **`H-05` — InvoiceNow coverage lacks 2025–2031 mandate cohorts and uses F5 `tax_point_date` (`GSTA-05`)**
  - **Location:** `apps/backend/apps/peppol/services/coverage_service.py:507-514` (and lines `783, 857, 926`).
  - **Description:** No organisation-level effective-dated mandate/exemption evaluator exists, and period membership reuses F5 `COALESCE(tax_point_date, issue_date)` instead of InvoiceNow issuance/posting dates.
  - **Evidence:** Confirmed at source in `coverage_service.py` at HEAD.
  - **Impact:** Non-mandated or excluded businesses receive false compliance/overdue statuses, and advance payments shift documents across InvoiceNow periods.
  - **Severity:** **High**
  - **Recommended Fix:** Implement versioned applicability cohorts (`NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `VOLUNTARY`, `UNKNOWN_REVIEW_REQUIRED`) and direction-aware `invoicenow_transaction_date`.
  - **Confidence:** **Verified** (at source).

- **`H-06` — Missing GL `1600`/`2600` filing reconciliation, swallowed apportionment errors, and unposted GST settlement journals (`GSTA-06`)**
  - **Location:** `apps/backend/apps/gst/services/return_service.py:3238-3257, 4989-5340`.
  - **Description:** `file_return` catches `Exception` on apportionment posting and records `skip_reason: "posting_error"` without blocking or reconciling Box 6/7 against GL `2600`/`1600`; `/pay/` and `/allocations/` update return/allocation tables without posting `Dr 2600 / Cr 1600 / Bank` journals.
  - **Evidence:** Confirmed at source (`return_service.py:3238-3257`) and live (`2600: -171.0000`, `2610: null` after `50.00` allocation).
  - **Impact:** Statutory returns and GL GST control accounts can diverge silently on `posting_error` or manual overrides, and GST cash settlement lacks double-entry ledger clearing.
  - **Severity:** **High**
  - **Recommended Fix:** Add pre-filing Box 6/7 vs GL `2600`/`1600` reconciliation check (fail-closed or explicit ack), retry/remediation surface for `posting_error`, and accounting-owner-approved settlement clearing journals.
  - **Confidence:** **Verified** (live & at source).

### Medium Findings

- **`M-01` (NEW) — Revoked access token (`access_revoked`) answers `error.code == "error"` instead of `"access_revoked"`**
  - **Location:** `apps/backend/common/exceptions.py:307-318, 424-435`; `apps/backend/apps/core/authentication.py:9, 95-206`; `apps/backend/tests/security/test_logout_without_credential_p336.py:111`.
  - **Description:** `CORSJWTAuthentication.get_user()` raises SimpleJWT's `AuthenticationFailed(..., code="access_revoked")`. `_envelope_drf_native()` looks up `_DRF_NATIVE_CODE_MAP.get(type(exc), "error")`, which misses SimpleJWT's subclass, emits `"code": "error"`, and moves `"code": "access_revoked"` into `details`.
  - **Evidence:** Observed live after credential-less logout (`GET /api/v1/auth/me/` → HTTP 401 `{"error": {"code": "error", "message": "Session revoked by a security event; sign in again.", "details": {"code": "access_revoked"}}}`), contradicting `DEPLOYMENT.md:21` and `API_CLI_Usage_Guide.md:4`.
  - **Impact:** Any client branching on `error.code === "access_revoked"` receives `"error"` instead, breaking the documented typed-envelope contract.
  - **Severity:** **Medium**
  - **Recommended Fix:** In `_envelope_drf_native()`, extract `body.pop("code", None)` or `getattr(detail, "code", None)` (or walk `isinstance(exc, ...)` over `_DRF_NATIVE_CODE_MAP`) so `"access_revoked"` (and SimpleJWT codes) sit at `error.code` with `details: {}`, and assert `response.json()["error"]["code"] == "access_revoked"` in `test_logout_without_credential_p336.py`.
  - **Confidence:** **Verified** (live & at source).

- **`M-02` (NEW Root Cause) — `AccountService.list_accounts` silently hides all 37 child accounts (`2510`, `1600`, `2600`, `2100`, `1200`, `1100`) on unfiltered/active-only reads**
  - **Location:** `apps/backend/apps/coa/services.py:109-116`; `apps/web/audit_live_api.py:331-351`.
  - **Description:** When `code`, `search`, `account_type`, `parent_id`, and `is_bank` are omitted, `list_accounts` injects `queryset.filter(parent__isnull=True)`. Thus `GET /accounts/?is_active=true` and `GET /accounts/?limit=500` return only 65 top-level rows, omitting `2510 Deposits Received`, `1600 GST Input Tax`, `2600 GST Output Tax`, etc.
  - **Evidence:** Verified live on a fresh synthetic org: `?is_active=true` (`65`, no `2510`), `?limit=500` (`65`, no `2510`), `?code=2510` (`1`, `2510` found!), `?account_type=LIABILITY` (`17`, `2510` & `2600` found!), `?account_type=ASSET` (`24`, `1600` found!). Refutes `P346`'s assumption that the mirror lacked `2510`.
  - **Impact:** Breaks API consumers and `audit_live_api.py` (`46/1/47`, causing BCRS coverage checks to be skipped on every run) and misleads operators inspecting `/accounts/`.
  - **Severity:** **Medium**
  - **Recommended Fix:** Add explicit `?top_level=true` (or `?include_children=true`) opt-in rather than silently filtering `parent__isnull=True` when `limit` or `is_active` is queried, or update `audit_live_api.py` to query `?code=2510` / `?account_type=LIABILITY` if top-level default is intentional.
  - **Confidence:** **Verified** (live & at source).

- **`M-03` — De Minimis is disclosure-only and LPA excludes May/Jun tax-year & monthly filers (`GSTA-03`)**
  - **Location:** `apps/backend/apps/gst/services/calculation_service.py:620`; `return_service.py:1637, 4183, 4263`; `docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md`.
  - **Description:** Computed Box 7 claims only apportioned residual even when De Minimis is satisfied (under-claim); `propose_lpa` only runs on Apr–Jun quarters, reads override-blind `apportioned_input_tax`, lacks para 8.6(a), and emits `"provisional": True` as a constant.
  - **Evidence:** Confirmed in `GSTA03` baseline and `test_gsta03_ruling_freeze_p353.py`.
  - **Impact:** Under-claimed input tax in satisfied quarters and missing mandatory LPA surface for non-calendar-quarter and monthly filers.
  - **Severity:** **Medium**
  - **Recommended Fix:** Execute `GSTA-03` recommendation `(a)+(c)` upon tax-owner ruling.
  - **Confidence:** **Verified** (at source).

- **`M-04` — Ordinary mixed-tax invoices park in `REVIEW_REQUIRED` and are excluded from overdue totals (`F-04`/`GSTA-04`)**
  - **Location:** `apps/backend/apps/peppol/services/coverage_service.py:336-435, 1740-1763`.
  - **Description:** Invoices combining `SR` + `ZR` + `ES` lines classify as `MIXED_REVIEW_REQUIRED` / `REVIEW_REQUIRED` and are excluded from `overdue` and `never_submitted` counters.
  - **Evidence:** Confirmed live (`INV-00001` → `MIXED_REVIEW_REQUIRED` / `REVIEW_REQUIRED`).
  - **Impact:** Unsubmitted mixed-tax invoices never raise an overdue alert until manually resolved.
  - **Severity:** **Medium**
  - **Recommended Fix:** Surface `review_overdue` counter or separate review status from deadline compliance.
  - **Confidence:** **Verified** (live & at source).

- **`M-05` — SQL twin `gst.compute_f5_return` due-date and RC posting-type drift**
  - **Location:** `apps/backend/database_schema.sql:2520, 2918-2926`.
  - **Description:** Uses `+ INTERVAL '1 month'` instead of last-day-of-following-month and lacks `document_type IN (...)` on reverse-charge lines.
  - **Evidence:** Inspected at source; registered for `v1.2.110`.
  - **Impact:** Diverges from Python engine if ever invoked directly.
  - **Severity:** **Medium**
  - **Recommended Fix:** Sync `gst.compute_f5_return` in the `v1.2.110` rung.
  - **Confidence:** **Verified** (at source).

- **`M-06` — Partial sales deposit shifts 100% of invoice `tax_point_date` backward**
  - **Location:** `apps/backend/apps/banking/services/payment_service.py:811-814`.
  - **Description:** Any advance payment before `issue_date` moves the entire invoice's `tax_point_date` (mitigated for locked periods by `409 TaxPointFiledPeriodAckRequired`).
  - **Evidence:** Inspected at source.
  - **Impact:** Pulls 100% of output tax into the deposit period rather than apportioning to the deposit received.
  - **Severity:** **Medium**
  - **Recommended Fix:** Apportion advance-receipt GST by deposit amount per accounting-owner ruling.
  - **Confidence:** **Verified** (at source).

- **`M-07` — Restore script/runbook retains broad FK tolerance and non-atomic cutover residuals (`H-07`)**
  - **Location:** `docs/z_sandbox_pg_complete_database_recovery.py:468-470, 588-589, 676`; `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`.
  - **Description:** Quarantine cutover and scoped `n_db` (`P347`) landed, but psql errors are still filtered post-hoc (`n_other == 0` ignoring `n_fk`) with `NOT VALID` constraint re-attachment.
  - **Evidence:** Inspected at source.
  - **Impact:** Silent referential-integrity degradation after restore.
  - **Severity:** **Medium**
  - **Recommended Fix:** Zero-error replay validation with manifest-bounded dev residue and off-host rehearsal.
  - **Confidence:** **Verified** (at source).

- **`M-08` — `main` branch unprotected and commits unsigned**
  - **Location:** GitHub `nordeim/ledgersg` `main` branch; `git log`.
  - **Description:** GitHub API returns `protected: false`, `required_status_checks: off`, and `git log --format='%G?'` returns `N` on all recent commits.
  - **Evidence:** Queried GitHub REST API and local git log live on 2027-01-02.
  - **Impact:** Unreviewed or force-pushed changes to `main` are not blocked at repository governance level.
  - **Severity:** **Medium**
  - **Recommended Fix:** Enable branch protection on `main` (PR reviews, CI status checks, block force-push) and require signed commits.
  - **Confidence:** **Verified** (live).

- **`M-09` — Coverage scalability, stale `SCHEMA_BUILD_VERSION`, pre-P330 row rebuild, and `v1.2.102` drill floor**
  - **Location:** `apps/backend/apps/peppol/services/coverage_service.py:46, 813-830, 1815`; `scripts/populated_upgrade_parity.py:63`.
  - **Description:** `SCHEMA_BUILD_VERSION` reads `"1.2.97"` vs `v1.2.109`; `coverage_position()` iterates all `effective_rows.values(...)` in Python; no pre-P330 persisted row rebuild exists; upgrade parity starts at `v1.2.102`.
  - **Evidence:** Inspected at source.
  - **Impact:** Unbounded Python memory/CPU on large >100k periods and stale legacy rows.
  - **Severity:** **Medium**
  - **Recommended Fix:** Push totals aggregation to SQL, bump `SCHEMA_BUILD_VERSION` with rung, add idempotent coverage rebuild command, and widen drill baseline as needed.
  - **Confidence:** **Verified** (at source).

### Low & Informational Findings (Summary)

- **`L-01` (`MFAA-05`):** Two staggered factor-less managers can alternate policy re-saves to renew 14-day grace (`P348` baseline recommends option `(b)`). *Verified at source.*
- **`L-02` (`MFAA-07`):** MFA tables rely on GRANT/REVOKE and service validation without DB `CHECK` constraints (`P350` proposal for `v1.2.110`). *Verified at source.*
- **`L-03` (`Box 11`/`12`):** Memo-only overrides leave `Box 8` unchanged (`Verified` live: `Box 11 = 50.00`, `Box 8 = 161.0000`).
- **`L-04` (CSP Beacon):** Cloudflare-injected `static.cloudflareinsights.com` triggers 10 console CSP errors in Chromium (`Verified` live).
- **`L-05` (Schema Hygiene):** `database_schema.sql:14338` `ALTER DEFAULT PRIVILEGES` lacks `FOR ROLE`; `prevent_filed_return_mutation` blocks `NULL -> dict` declaration introduction; `claim_webauthn_credential` fallback lacks `ORDER BY`. *Verified at source.*
- **`L-06` (Audit Leg):** Non-lifecycle MFA events (`MFA_STEP_UP`, `MFA_DEVICE_LOCKED`, `RECOVERY_CODE_USED`) ride fail-open `emit(critical=False)`; `RECOVERY_CODE_USED` is overloaded for regeneration pending `v1.2.110`. *Verified at source.*
- **`L-07` (UX / Ops Hygiene):** Mobile `env(safe-area-inset-*)` absent (`shell.tsx:336`); demo user accumulates soft-deleted `ZZ-AUDIT-*` tombstones (`3` active + soft-deleted rows). *Verified at source / live.*
- **`I-01`–`I-03`:** Local `FILED`/`DELIVERED` states are not external IRAS/C5 receipts; full `pytest`/`vitest`/Playwright/PG17 suites are `Project-Reported` only here (`npm audit` independently verified **0 vulnerabilities**); `weasyprint==70.0` transitive `pillow` remains a watch item.

---

## 10. Pre-Mortem, Risk-Ordered Remediation Roadmap & Verification Ledger

### 10.1 Pre-Mortem (Top Failure Modes)
1. **Forged Owner JWT on public mirror (`C-01`):** Any reader of `docker/run_z_sandbox_tests.sh` or `z-dev-sandbox.env` can sign valid HS256 tokens for the public API until the key is rotated and the mirror gated.
2. **`service.py` deployed with published key (`H-02`):** `apps/backend/docker-compose.yml` boots `service.py`, which passes `manage.py check` even with the 63-char published key.
3. **2027 IRAS statutory filing mismatch (`H-03`/`H-04`):** Filing periods starting `2027-01-01` require SCTP reviewer particulars and current box numbering; Regulation 34 filers over-claim Box 7 without manual override.
4. **Client error-code mismatch (`M-01`) & hidden CoA children (`M-02`):** Clients checking `error.code === "access_revoked"` see `"error"`, and clients listing `/accounts/` miss `2510`/`1600`/`2600`.

### 10.2 Risk-Ordered Action Plan
1. **[Immediate / Owner — `C-01`, `C-02`, `H-01`]:** Gate `*.jesspete.shop` behind Cloudflare Access (or take offline), rotate `Z_SANDBOX_SECRET_KEY`/Fernet/pepper/demo credentials outside git, purge sessions, publish `C-02` closure evidence, and switch public hosting to `production` + `next build`.
2. **[Backend Quick Wins — `H-02`, `M-01`, `M-02`]:**
   - Extract `_KNOWN_DEFAULT_KEYS`, `.strip()`, `"change-me"`, and `TRUSTED_PROXIES` into a shared check imported by `service.py` (`H-02`).
   - Fix `_envelope_drf_native()` in `common/exceptions.py:425` to lift `access_revoked` (and SimpleJWT `detail.code`) into `error.code` and pin it in `test_logout_without_credential_p336.py` (`M-01`).
   - Resolve `AccountService.list_accounts` `parent__isnull=True` default surprise or update `audit_live_api.py` to query `?code=2510` so `audit_live_api.py` exercises BCRS and passes 47/47 (`M-02`).
3. **[Tax & Accounting Owner + `v1.2.110` — `H-03`..`H-06`, `M-03`..`M-05`, `L-01`..`L-03`]:** Issue rulings on `GSTA-01` (option `(a)` + 2027 SCTP), `GSTA-02` (option `(b)`), `GSTA-03` (options `(a)+(c)`), `MFAA-05` (option `(b)`), InvoiceNow cohorts/clock, and GL settlement journals; land `v1.2.110` rung (`compute_f5_return` SQL twin, `MFAA-07` CHECKs, `RECOVERY_CODES_REGENERATED`).
4. **[Governance & Release Verification — `M-07`..`M-09`]:** Protect `main`, require signed commits, harden restore validation, push coverage totals to SQL, and re-run the full `6,131 / 1,565 / 96` + PG17 matrix on a frozen production candidate.

### 10.3 Verification Ledger

| Target | Method | Result | Confidence |
|---|---|---|---|
| Repo & HEAD | `git clone`, `git log -n 20`, `%G?` | HEAD `976b74e2` (unsigned `N`), clean working tree | **Verified** |
| Schema `v1.2.109` static invariants | Python script over `database_schema.sql` | 14,544 lines, SHA `4705bbbd...`, header/footer `1.2.109`, `ON_ERROR_STOP` line 69, 0 merged `chk_event_log_action` words | **Verified (Source)** |
| Error envelope AST/regex scan | Python scan across `apps/backend` | 0 2-key error dicts missing `details`; **1 live SimpleJWT subclass bug (`M-01`)** | **Verified (Source + Live)** |
| CoA `2510` / `1600` / `2600` query probe | Live `GET /accounts/` with 5 query variants | `?is_active=true` & `?limit=500` return 65 (`parent__isnull=True`); `?code=2510` returns `2510` | **Verified (Live + Source)** |
| `apps/web` dependencies | `npm audit` & `npm audit --omit=dev` | **0 vulnerabilities** | **Verified** |
| GitHub governance | `GET /repos/nordeim/ledgersg/branches/main` | `protected: False` | **Verified (Live)** |
| Sample repo E2E harnesses | `audit_live_api.py`, `audit_zero_filing.py`, `audit-browser-probe.mjs` | `46/1/47` (`F-05`/`M-02`), `20/20`, `8/8` | **Verified (Live)** |
| Expanded API & Browser E2E harnesses | `/tmp/audit_expanded_api.py` + `/tmp/pw-audit/audit_browser_expanded.mjs` | `54/1/55` (exposed `M-01`), `14/14` browser checks (0 page errors, 0 API 5xx) | **Verified (Live)** |
| Full `pytest` (6,131), `vitest` (1,565), `e2e` (96), PG17 load/parity | Not executable in this sandbox (Python 3.11.2, no PG17, no Docker) | Operator commands: `make -C apps/backend test lint-mechanical lint-mypy`; `cd apps/web && npm run lint && npm run typecheck && npm test`; `python3 scripts/populated_upgrade_parity.py` | **Unverifiable here** (`Project-Reported` green) |
