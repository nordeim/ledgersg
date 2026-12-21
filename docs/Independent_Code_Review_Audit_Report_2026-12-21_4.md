# LedgerSG — Comprehensive Code Review, Schema / MFA / GST Audit, Prior-Round Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-21 (UTC) |
| **Operating Mode** | **Mode C — Independent Audit / Review with Executed Verification & Live E2E Validation.** Zero files in the cloned `ledgersg/` repository and zero canonical records or MFA settings on the live demo tenant were modified. |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`b0483df32efd566d7bf2c9c861216da153159400`** (post-P284 + `d3312859` z-sandbox patch) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` |
| **Live API Build Observed** | `status: "healthy"`, `database: "connected"`, `version: "1.0.0"`, `build_sha: "d3312859"` |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.96** (`13,499` lines, `740,820` bytes; documented census `48` domain objects / `157` RLS policies) |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-20_{1,2,3,4,5,6,7,8}.md` (written against P273 / `v1.2.89` / live `2e803f7e`) |
| **Skills Consulted (`skills/`)** | `code-review-and-audit` (Native CLI Fallback Protocol), `verification-and-review-protocol` (Iron Law & Gate Function), `cso` (attacker / boundary / impact / challenge), `webapp-testing-journey` (expected-vs-observed live contract probes) |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory GST/InvoiceNow filing reliance, or held-volume upgrades (`v1.2.89 → v1.2.96`).** **CONDITIONAL GO for isolated synthetic demonstration only** (after external access containment and signing-key rotation). |
| **Schema Verdict** | **FRESH-LOAD ADDITIVE & REGRESSION-FREE AT SOURCE (`v1.2.89 → v1.2.96`)** (static SQL/trigger/grant audit clean); **HELD-VOLUME IN-PLACE UPGRADES INCOMPLETE / RISKY** due to missing `apply_p274`/`apply_p275` rung scripts (`v1.2.90`/`v1.2.91` columns omitted), `apply_p279_rung.py` unconditionally overwriting `v1.2.96` purge carve-outs if re-run, and multi-DB stamp masking across `apply_p278..p282_rung.py`. |

> **Confidence Key (Section 13):**
> - **Verified** — directly executed and observed during this audit (`git` history/diffs, static SQL scans, Python apply-script extraction tests, `apps/web` `npm ci` / `tsc` / `eslint` / `next build` / `npm audit` / `vitest`, and live HTTP/API E2E scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`).
> - **Reasoned** — directly traced in `b0483df3` source/DDL without executing that exact runtime branch locally.
> - **Assumed** — explicit stated precondition.
> - **Unverifiable** — sandbox environment lacked Python 3.12+ (has `3.11.2`), PostgreSQL 16/17 server/binaries, Docker daemon, `ruff`, `mypy`, `pytest` environment, and Playwright/Chromium shared libraries.
>
> *Security hygiene: No password, JWT, refresh token, cookie value, TOTP seed, recovery code, or encryption key value is printed in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs | Summary |
|---|---:|---|---|
| **Critical** | **2** | **F-C01**, **F-C02** | **F-C01 (Deployment):** Live API (`d3312859`) still signs HS256 JWTs with the repo-published `Z_SANDBOX_SECRET_KEY` fallback (`Verified` live). **F-C02 (Build/CI Gate):** `tsc --noEmit` and `npm run build:server` **fail** at HEAD `b0483df3` on `coverage-dialog-review.test.tsx(148,9)` (`TS2322`), contradicting `status_manifest.json` / `CHANGELOG.md` `tsc 0` claims (`Verified` locally). |
| **High** | **7** | **F-H01** … **F-H07** | **F-H01:** Public mirror runs `DEBUG=True` (HTML URLconf 404s), public `/admin/login/`, plaintext HTTP `200`, non-`Secure` cookies, Next.js Turbopack dev server, report-only API CSP, and MFA-less shared Owner (`Verified` live). **F-H02:** InvoiceNow coverage still uses F5 tax-point period basis (`COALESCE(tax_point_date, issue_date)`), lacks a per-org phased applicability/cohort model, and materialises reverse-charge purchases (`BILL-00001` `RS` + `IMPORTED_SERVICE`) as reportable `STANDARD_RATED`/`PENDING` (`Verified` live & at source). **F-H03:** `InvoiceNowSettingsCard` prefills `access_point_url` and `access_point_legal_entity_id` from `GET /peppol/settings/` and sends them unconditionally on save, **but `PeppolSettingsView.get` omits both fields**, silently wiping AP credentials on any subsequent save (`Verified` live & at source). **F-H04:** `coverage_position()` omits `LATE_SUBMITTED` and `TIMING_UNKNOWN` from `totals["submitted"]` (all `totals` read `0` while 2 evidenced rows exist) (`Verified` live). **F-H05:** `CoverageDialog` renders a green "all-clear" when `totals.review_required > 0` (`MIXED_REVIEW_REQUIRED` / `UNKNOWN_REVIEW_REQUIRED`) and `never_submitted + declared === 0` (`Verified` at source). **F-H06:** BCRS deposit lines (`is_bcrs_deposit=True`, `OS`) on standard-rated invoices cause `_component_amounts()` to classify ordinary SR invoices (`INV-00001`) as `MIXED_REVIEW_REQUIRED` (`REVIEW_REQUIRED`) (`Verified` live). **F-H07:** `apply_p274`/`apply_p275` (`v1.2.90`/`v1.2.91`) rung scripts are absent (leaving `content_checksum`/`build_version` uncreated on held-volume upgrades), and `apply_p279_rung.py` unconditionally overwrites `coverage_guard_manual_evidence()` without the `v1.2.96` purge carve-out (`Verified` at source). |
| **Medium** | **7** | **F-M01** … **F-M07** | **F-M01:** Multiple `is_default=True` memberships per user (`R16-M02`) remain **unresolved** (`organisation_service.py` and `auth_service.py` were omitted from commit `7e74a9ec`; live user holds `14` → `15` `is_default: true` rows) (`Verified` live & at source). **F-M02:** `npx vitest run` exits non-zero due to 1 unhandled rejection (`ReferenceError: window is not defined` in `auth-provider.tsx:205` from `providers-index.test.tsx`) plus 15 lines of Radix `DialogTitle` warnings (`Verified` locally). **F-M03:** `supersede_declaration()` fetches `original` without `select_for_update()` outside `transaction.atomic()` (concurrent double-POST can hit trigger `RAISE EXCEPTION` → 500) and omits `critical=True` on `AuditEventLog.emit()` (`Reasoned`). **F-M04:** `submit_manual_evidence()` and `count_unmaterialised_source_documents()` omit `declaration_status="ACTIVE"` filter, risking stale/superseded row collisions (`Reasoned`). **F-M05:** `CoverageDialog` renders `{row.deadline}` instead of `{row.effective_deadline ?? row.deadline}`, hiding the backend's early-filing manual deadline projection (`Verified` at source). **F-M06:** Multi-DB stamp masking (`"ordered-history gate" in stamp.stdout`) persists in `apply_p278..p282_rung.py`, `_ordered_history_gate` fails open on `proc.returncode != 0`, and `apply_p253_rung.py` still inline-seeds (`Verified` at source). **F-M07:** `_supply_type()` still maps `ME` (Major Exporter Scheme Import) to `ZERO_RATED`, `TRUSTED_PROXIES=127.0.0.1` collapses tunnel audit IPs, `main` lacks branch protection, and `archive_return()` omits supersession/reversal/evidence metadata fields (`Reasoned` / `Verified`). |
| **Low** | **2** | **F-L01**, **F-L02** | **F-L01:** `CoverageDialog` badge grid uses `sm:grid-cols-5` for 6 `BADGES` items (`REVIEW` wraps unevenly), and `InvoiceNowSettingsCard` Save button does not disable on `urlInvalid || entityIdInvalid` (`Reasoned`). **F-L02:** `InvoiceNowCoverageView.post` reads raw `dict` without a strict DRF serializer (`Verified` at source). |
| **Informational** | **2** | **F-I01**, **F-I02** | **F-I01:** Local `FILED` / `iras_confirmation` / `ap_configured` remain local tracking; no live myTax submission, C5 activation, or Storecove sandbox receipt was executed (`Verified`). **F-I02:** Sandbox lacks Python 3.12+, PG 16/17, Docker, and Chromium (`Verified`). |
| **Total** | **20** | | **Substantial P274–P284 closures verified live (`OS`/`NA` F5 compute, SGT date, manual supersession & deadline projection, settlement `PAYMENT+REFUND` math, non-cash journal refusal, overdue alerts, retention DDL/ORM guards), offset by new regressions (`tsc` build break, `InvoiceNowSettingsCard` wipe, `totals` omission, BCRS `MIXED_REVIEW_REQUIRED`) and unshipped `R16-M02`.** |

---

## 2. Scope, Architecture & Documentation Review

Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, and `skills/skills-catalog.md`.

- **Architecture & Container Topology:** `docker/docker-compose-z-dev-sandbox.yml` runs 4 services (`db` `postgres:17-trixie`, `redis`, `api` running Django 6.0.11 `config.settings.development` under least-privilege `ledgersg_app` with `FORCE RLS`, and `web` running Next.js 16.4.6 `next dev`). Cloudflare Tunnel exposes `https://ledgersg.jesspete.shop/` (`:3000`) and `https://ledgersg-api.jesspete.shop/` (`:8000`).
- **Live Sync Verification (`Verified`):** `GET https://ledgersg-api.jesspete.shop/health/` returned `build_sha: "d3312859"`, matching `docker/z_sandbox_last_refresh_summary.md` (P284 refresh at `68cd9402` + `d3312859`, fresh volumes at `v1.2.96`, census `48/157`).
- **Documentation & Status-Surface Drift (`Verified`):**
  - `scripts/status_manifest.json` and `CHANGELOG.md` claim `tsc 0` and `vitest 1381 (168 files)` green at P284; local execution proved **`tsc --noEmit` fails** (`TS2322`) and **`vitest` exits non-zero** with 1 unhandled rejection (`window is not defined`).
  - `CHANGELOG.md:100` and commit `7e74a9ec` claim **P274 Wave H** demoted prior `is_default=True` memberships in `organisation_service.py` and ordered `auth_service.py` reads — `git show --stat 7e74a9ec` proves neither file was modified in P274.

---

## 3. Comprehensive Audit Findings (Ordered by Severity)

### Critical

#### F-C01 — Live Public API Signs JWTs with the Repository-Published Fallback Key
- **Location:** `docker/run_z_sandbox_tests.sh:62`; `apps/backend/config/settings/base.py`; live `https://ledgersg-api.jesspete.shop/`.
- **Description:** The live mirror runs with `Z_SANDBOX_SECRET_KEY` (`"ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef"`), which is committed verbatim in `docker/run_z_sandbox_tests.sh` and `docker/z_sandbox_last_refresh_summary.md`.
- **Evidence (`Verified` live):** After logging in as `demo@ledgersg.sg`, offline HS256 recomputation over the freshly issued access token (`d3312859`) matched the token signature (`hmac_matches_published_fallback: true`). No forged tokens were created or sent.
- **Impact:** Anyone reading the public repository can forge valid HS256 bearer/refresh tokens for any known user UUID, bypassing password, TOTP, WebAuthn, and lockout controls.
- **Severity:** **Critical** *(Deployment-scoped; owner-acknowledged dev-mirror posture, hard production blocker).*
- **Recommended Fix:** Gate both hostnames behind Cloudflare Access, inject a high-entropy runtime-only `SECRET_KEY`, add published-key startup denylist checks in `production.py`, revoke all existing sessions, and rotate `AP_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY`, and `MFA_RECOVERY_PEPPER`.
- **Confidence:** **Verified**.

#### F-C02 — TypeScript Typecheck and Next.js Production Build Fail at HEAD (`b0483df3`)
- **Location:** `apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx:146-150`.
- **Description:** `renderDialog()` invokes `<CoverageDialog open organisationId="org-1" returnId="ret-1" />`, passing non-existent prop `organisationId` instead of `orgId` and omitting required `onClose`.
- **Evidence (`Verified` locally):** Both `npm run typecheck` (`tsc --noEmit`) and `npm run build:server` (`next build`) exited with error code 2 / failed typecheck:
  `src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx(148,9): error TS2322: Property 'organisationId' does not exist on type 'IntrinsicAttributes & { open: boolean; onClose: () => void; orgId: string; returnId?: string | undefined; }'.`
- **Impact:** Production web builds (`build:server`) are broken on `main`; the P281–P284 `tsc 0` claim in `status_manifest.json` and `CHANGELOG.md` is false.
- **Severity:** **Critical** *(Production build / CI gate failure).*
- **Recommended Fix:** Update `coverage-dialog-review.test.tsx:146-150` to pass `orgId="org-1"` and `onClose={vi.fn()}`, and verify `npm run typecheck && npm run build:server` exit 0 in CI.
- **Confidence:** **Verified**.

---

### High

#### F-H01 — Public Mirror Exposes Development Server, `DEBUG=True` HTML, `/admin/login/`, Plaintext HTTP, and Non-`Secure` Cookies
- **Location:** `docker/docker-compose-z-dev-sandbox.yml`; `apps/backend/config/settings/development.py`; live public web & API.
- **Description:** The internet-facing mirror serves Django `development` settings and `next dev` (Turbopack HMR) rather than production profiles.
- **Evidence (`Verified` live):**
  - `GET http://ledgersg-api.jesspete.shop/health/` returns `200` with no HTTPS redirect (`Location: null`).
  - `GET https://ledgersg-api.jesspete.shop/api/v1/definitely-not-a-route/` returns `404` Django `DEBUG` HTML exposing URLconf patterns.
  - `GET https://ledgersg-api.jesspete.shop/admin/login/` returns `200` Django administration login HTML.
  - `POST /api/v1/auth/login/` sets `refresh_token` and `session_hint` cookies with `Secure=False`.
  - API responses emit `content-security-policy-report-only` (not enforced); web `/login/` serves Turbopack dev chunks with `'unsafe-eval' 'unsafe-inline'`.
  - `GET /api/v1/auth/mfa/` for shared Owner `demo@ledgersg.sg` returns `{"enabled": false, "pending": false}`.
- **Impact:** Cleartext cookie/token risk on hostile networks, route disclosure, expanded admin attack surface, and unattributed shared privileged account.
- **Severity:** **High**.
- **Recommended Fix:** Serve `config.settings.production` (`DEBUG=False`, `ENABLE_ADMIN=False`, `Secure` cookies, enforcing CSP, HTTPS redirect) and `npm run build:server && npm run start:prod`, behind Cloudflare Access, with named MFA-enabled accounts.
- **Confidence:** **Verified**.

#### F-H02 — InvoiceNow Coverage Still Uses F5 Tax Point, Lacks Applicability Cohorts, and Reports Reverse-Charge Purchases as Reportable
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:205-264, 319-321, 389-396`.
- **Description:** Three statutory InvoiceNow alignment gaps carried in the project's `REGISTERED` register remain open:
  1. `build_coverage_ledger()` selects documents using `COALESCE(tax_point_date, issue_date)` (the F5 time-of-supply basis) instead of IRAS's InvoiceNow transaction-date rule (document issuance date for invoiced supplies; issuance or posting date for purchases).
  2. No per-organisation phased applicability/cohort state (`2025`–`2031` voluntary/compulsory cohorts, overseas/RC-only exclusions) gates coverage obligation or `OVERDUE_NEVER_SUBMITTED`.
  3. Reverse-charge (`IMPORTED_SERVICE` + `RS` or OVR quartet) and other IRAS-excluded supplies (deemed supplies, exempt financial/DPT, import permits) are not excluded (`NOT_REQUIRED`).
- **Evidence (`Verified` live & at source):** In live `E07_E09_org_a`, an approved `PURCHASE_INVOICE` (`BILL-00001`) with `supply_class="IMPORTED_SERVICE"` and tax code `RS` materialised in `GET /peppol/invoice-now-coverage/` with `supply_type: "STANDARD_RATED"`, `submission_status: "PENDING"`, `exclusion_reason: null`.
- **Impact:** Early payments misassign invoices across InvoiceNow periods; not-yet-mandated businesses or excluded reverse-charge transactions are flagged as overdue/reportable.
- **Severity:** **High**.
- **Recommended Fix:** Separate `coverage_transaction_date` from F5 `tax_point_date`; add per-org applicability/cohort status (`NOT_YET_MANDATED`, `EXCLUDED`) and explicit `NOT_REQUIRED` exclusion taxonomy for RC/deemed/exempt-financial/import-permit transactions outside overdue/compliance denominators.
- **Confidence:** **Verified**.

#### F-H03 — `InvoiceNowSettingsCard` Silently Wipes `access_point_url` and `access_point_legal_entity_id` on Subsequent Saves
- **Location:** `apps/backend/apps/peppol/views.py:156-168` (`PeppolSettingsView.get`); `apps/web/src/app/(dashboard)/settings/components/invoicenow-settings-card.tsx:82-83, 107-121`.
- **Description:** P274 added `access_point_url` and `access_point_legal_entity_id` inputs to `InvoiceNowSettingsCard`, prefilling them from `settings.access_point_url ?? ""` and `settings.access_point_legal_entity_id ?? ""` and unconditionally sending both in `PATCH`. However, `PeppolSettingsView.get()` never includes `access_point_url` or `access_point_legal_entity_id` in its response!
- **Evidence (`Verified` live & at source):** In live `E13`, `PATCH /peppol/settings/` with Storecove `access_point_url` and `access_point_legal_entity_id` returned `200, is_configured: true`. Immediately calling `GET /peppol/settings/` returned only `["access_point_provider", "auto_transmit", "enabled", "is_configured", "participant_id", "retry_attempts", "status"]` (`peppol_get_has_url: false`, `peppol_get_has_lei: false`).
- **Impact:** After configuring Storecove AP settings, reloading Settings prefills both fields as `""`; changing `auto_transmit` or `retry_attempts` and clicking Save sends `""` for both fields, overwriting the stored URL and Legal Entity ID and breaking `is_configured`.
- **Severity:** **High**.
- **Recommended Fix:** Return `"access_point_url": settings.access_point_api_url` and `"access_point_legal_entity_id": settings.access_point_legal_entity_id` (non-secret fields) in `PeppolSettingsView.get()` (and `None` when absent), and keep `api_key`/`client_id` write-only.
- **Confidence:** **Verified**.

#### F-H04 — `coverage_position()` Omits `LATE_SUBMITTED` and `TIMING_UNKNOWN` Rows from `totals`
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:1551-1575`.
- **Description:** `_row_status()` returns `"LATE_SUBMITTED"` (evidence present, `localdate(submitted_at) > deadline`) or `"TIMING_UNKNOWN"` (evidence present, `submitted_at is None`), but `coverage_position()` only increments `totals["submitted"]` when `status == "SUBMITTED"`.
- **Evidence (`Verified` live):** In a disposable org with one `TIMING_UNKNOWN` declaration (`SUP-TU-1`) and one `LATE_SUBMITTED` declaration (`SUP-LS-1`), `GET /peppol/invoice-now-coverage/` returned:
  `rows: [('SUP-LS-1', 'LATE_SUBMITTED'), ('SUP-TU-1', 'TIMING_UNKNOWN')]`
  `totals: {'submitted': 0, 'declared': 0, 'pending': 0, 'overdue': 0, 'excluded': 0, 'never_submitted': 0, 'review_required': 0}`
- **Impact:** `totals.submitted` undercounts evidenced submissions, `sum(totals)` does not equal `len(rows)`, and `CoverageDialog` displays `SUBMITTED 0` despite evidenced rows existing.
- **Severity:** **High**.
- **Recommended Fix:** Count `status in {"SUBMITTED", "LATE_SUBMITTED", "TIMING_UNKNOWN"}` in `totals["submitted"]` (and optionally add additive `late_submitted` / `timing_unknown` disclosure counters).
- **Confidence:** **Verified**.

#### F-H05 — `CoverageDialog` Renders Green "All-Clear" When `review_required > 0`
- **Location:** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:344-388`.
- **Description:** P274 gated the green all-clear on `!ledger_stale && missing === 0 && extra === 0 && stale === 0`, but P280/P281 added `totals.review_required` without adding `(totals?.review_required ?? 0) > 0` to the gap condition at line 364.
- **Evidence (`Verified` at source):** In `coverage-dialog.tsx:364-388`, when `missing/extra/stale == 0`, `never_submitted == 0`, `declared == 0`, and `review_required == 2` (the exact shape of `POSITION` in `coverage-dialog-review.test.tsx`), the component falls through to the `else` branch rendering `"Every covered document carries its submission evidence or an honest exclusion."`.
- **Impact:** Operators with unresolved `MIXED_REVIEW_REQUIRED` or `UNKNOWN_REVIEW_REQUIRED` documents receive a green compliance all-clear banner.
- **Severity:** **High**.
- **Recommended Fix:** Add an explicit branch before the green all-clear when `(totals?.review_required ?? 0) > 0`, instructing the operator to resolve the flagged documents' tax classifications and recompute.
- **Confidence:** **Verified**.

#### F-H06 — BCRS Deposit Lines Cause Standard-Rated Invoices to Classify as `MIXED_REVIEW_REQUIRED`
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:226-263` (`_component_amounts`).
- **Description:** Standard-rated Singapore beverage/retail invoices carrying a statutory BCRS container deposit line (`is_bcrs_deposit=True`, tax code `OS` per `2510 Deposits Received`) are scanned line-by-line by `_component_amounts()`. Because `is_bcrs_deposit` lines are not skipped, the deposit line registers an `"OS"` component alongside `"SR"`, yielding `len(families) > 1` → `MIXED_REVIEW_REQUIRED`.
- **Evidence (`Verified` live):** In `E07`, `INV-00001` (`SR 1000.00 + GST 90.00` + `BCRS deposit 50.00 OS, is_bcrs_deposit=True`) was classified as `supply_type: "MIXED_REVIEW_REQUIRED"`, `submission_status: "REVIEW_REQUIRED"`, `components: [{"family": "SR", ...}, {"family": "OS", "net": "50.0000", "gst": "0.0000"}]`.
- **Impact:** Every normal standard-rated invoice carrying a BCRS deposit (mandatory Apr 2026) triggers a false `REVIEW_REQUIRED` classification and disappears from `SUBMITTED`/`PENDING` denominators.
- **Severity:** **High**.
- **Recommended Fix:** Skip `getattr(line, "is_bcrs_deposit", False)` lines inside `_component_amounts()` (mirroring `calculation_service.py`'s BCRS exclusion from F5 boxes) or record BCRS pass-through separately without triggering `MIXED_REVIEW_REQUIRED`.
- **Confidence:** **Verified**.

#### F-H07 — Held-Volume Upgrade Path Incomplete (`v1.2.90`/`v1.2.91` Missing Scripts) and `apply_p279_rung.py` Re-Run Clobbers `v1.2.96` Purge Carve-Out
- **Location:** `scripts/apply_*.py` (`apply_p278_rung.py`..`apply_p282_rung.py`); `scripts/apply_p279_rung.py:90-143, 203-206`.
- **Description:**
  1. There are **no** `scripts/apply_p274_rung.py` (`v1.2.90`) or `scripts/apply_p275_rung.py` (`v1.2.91`) scripts. `grep` across `scripts/apply_*.py` confirms `content_checksum` and `build_version` (`v1.2.91`) are never added by any apply script. A held volume upgrading from `v1.2.89` via `apply_p278..p282` will lack `content_checksum` and `build_version` (causing ORM `Unknown column` errors in `build_coverage_ledger` and `declare_document`) and will lack `audit.append_event`'s `ORDER BY`.
  2. `apply_p279_rung.py:90-143` embeds a hardcoded `_TRIGGER_DDL` for `gst.coverage_guard_manual_evidence()` **without** the `v1.2.96` `app.retention_purge` carve-out, and line 204 executes it unconditionally even when the pre-flight warns the columns already exist. Re-running `apply_p279_rung.py` on a `v1.2.96` database silently strips the purge carve-out.
- **Evidence (`Verified` at source):** `ls scripts/apply_*.py` + `grep -rn "content_checksum\|build_version" scripts/apply_*.py` (`NONE in apply scripts`) + `apply_p279_rung.py:90-143, 203-206`.
- **Impact:** Held-volume upgrades from `v1.2.89` to `v1.2.96` will crash coverage writes on missing `content_checksum`/`build_version` columns; out-of-order re-run of `apply_p279_rung.py` regresses `v1.2.96` retention purge.
- **Severity:** **High**.
- **Recommended Fix:** Add `scripts/apply_p274_rung.py` (`v1.2.90`) and `scripts/apply_p275_rung.py` (`v1.2.91`); update `apply_p279_rung.py` to skip `_TRIGGER_DDL` if the trigger already carries `SUPERSEDED` (or extract the latest body via `_extract_guard` as `apply_p282_rung.py` does); rehearse `v1.2.81 → v1.2.96` on populated PG17 and diff full `pg_catalog` definitions against fresh `v1.2.96`.
- **Confidence:** **Verified**.

---

### Medium

#### F-M01 — Multiple `is_default=True` Organisations Per User Remains Unresolved (`R16-M02`)
- **Location:** `apps/backend/apps/core/services/organisation_service.py:387-393`; `apps/backend/apps/core/services/auth_service.py:433`; `apps/backend/database_schema.sql:425`.
- **Description:** Although `CHANGELOG.md:100` and commit `7e74a9ec` state P274 Wave H implemented "new-default demotion + ordered reads", `git show --stat 7e74a9ec` proves neither `organisation_service.py` nor `auth_service.py` was changed. `_assign_owner_role()` still inserts `is_default=True` without demoting prior defaults, `generate_tokens()` still runs unordered `.filter(user=user, is_default=True).first()`, and `core.user_organisation` has no partial unique index `UNIQUE (user_id) WHERE is_default`.
- **Evidence (`Verified` live & at source):** `GET /api/v1/auth/organisations/` for `demo@ledgersg.sg` returned `14` of `14` memberships with `is_default: true`; after creating scratch Org A, the count increased to `15` of `15`, and JWT `default_org_name` became `"ZZ-AUDIT-E2E-A-63650"`.
- **Impact:** Every org creation leaves multiple `is_default=True` rows, making JWT `default_org_id` nondeterministic.
- **Severity:** **Medium**.
- **Recommended Fix:** Demote `UserOrganisation.objects.filter(user=user, is_default=True).update(is_default=False)` inside `_assign_owner_role()`, order `generate_tokens()` deterministically, and add a partial unique index `UNIQUE (user_id) WHERE is_default` (after data cleanup) in a schema rung.
- **Confidence:** **Verified**.

#### F-M02 — Vitest Exits Non-Zero Due to Unhandled Rejection (`window is not defined`) & Emits Radix `DialogTitle` Warnings
- **Location:** `apps/web/src/providers/auth-provider.tsx:205`; `apps/web/src/providers/__tests__/providers-index.test.tsx`; `apps/web/src/app/(dashboard)/banking/__tests__/page.test.tsx`.
- **Description:** Running the full frontend unit suite shows all 168 files / 1,381 assertions passing, **but Vitest exits non-zero (`Errors 1 error`)** due to an unhandled rejection (`ReferenceError: window is not defined` inside `checkSession`'s `finally { setIsLoading(false); }` after jsdom teardown in `providers-index.test.tsx`), plus 15 lines of Radix `DialogContent requires a DialogTitle` warnings.
- **Evidence (`Verified` locally):** `npx vitest run` logged `Unhandled Rejection: ReferenceError: window is not defined ... at checkSession src/providers/auth-provider.tsx:205:7 ... This error originated in "src/providers/__tests__/providers-index.test.tsx"` and `Errors 1 error`.
- **Impact:** CI/local `npx vitest run` returns a non-zero exit code despite passing assertions, risking false-positive masking or broken gates.
- **Severity:** **Medium**.
- **Recommended Fix:** Await/clean up pending `checkSession` promises or guard unmount in `providers-index.test.tsx` / `auth-provider.tsx`, and supply `DialogTitle` in banking page test mocks.
- **Confidence:** **Verified**.

#### F-M03 — `supersede_declaration()` Lacks Row Lock (`select_for_update`) and Critical Audit Enforcement
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:1281-1370`.
- **Description:** `supersede_declaration()` reads `original = InvoiceNowCoverageDocument.objects.get(...)` outside `transaction.atomic()` without `select_for_update()`, and calls `AuditEventLog.emit(...)` without `critical=True` (default `critical=False` is fail-open).
- **Evidence (`Reasoned` from source):** Under concurrent double-POST `supersede/`, both requests see `ACTIVE`; the second executes `UPDATE ... declaration_status = 'SUPERSEDED'` against an already-`SUPERSEDED` row, causing `trg_coverage_guard_manual` (`v1.2.93`) to `RAISE EXCEPTION` (`InternalError` → HTTP 500) instead of typed `400 coverage_already_superseded`. Additionally, `emit()` without `critical=True` violates the function docstring ("a correction that cannot be audited does not happen").
- **Impact:** Concurrent supersession requests crash 500; failed audit emissions would not roll back the supersession.
- **Severity:** **Medium**.
- **Recommended Fix:** Move the `original` lookup inside `transaction.atomic()` with `.select_for_update()` (matching `return_service.py` patterns) and pass `critical=True` to `AuditEventLog.emit()`.
- **Confidence:** **Reasoned**.

#### F-M04 — `submit_manual_evidence()` and `count_unmaterialised_source_documents()` Omit `declaration_status="ACTIVE"` Filter
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:689-693, 1444-1452`.
- **Description:** P279 introduced `declaration_status="ACTIVE"`|`SUPERSEDED` and updated `build_coverage_ledger()`, `declare_document()`, and `coverage_position()` to filter `declaration_status="ACTIVE"`, but missed `count_unmaterialised_source_documents()` (line 690) and `submit_manual_evidence()` (line 1445).
- **Evidence (`Reasoned` from source):** In `submit_manual_evidence()`, `.filter(...).first()` without `declaration_status="ACTIVE"` or `order_by` can select a `SUPERSEDED` row when an active successor shares the same `(direction, document_type, document_ref)`. In `count_unmaterialised_source_documents()`, a `SUPERSEDED` row whose `document_ref` matches a missing source document suppresses `missing_source_rows`.
- **Impact:** Evidence upgrade can target a superseded row or fail unpredictably; staleness count can falsely report `0`.
- **Severity:** **Medium**.
- **Recommended Fix:** Add `declaration_status="ACTIVE"` to both queries and add regression tests with a superseded chain.
- **Confidence:** **Reasoned**.

#### F-M05 — `CoverageDialog` Displays Stored `row.deadline` Instead of Projected `effective_deadline`
- **Location:** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:438`; `apps/web/src/hooks/use-organisation.ts:125-149`.
- **Description:** P274 added `effective_deadline` to `coverage_position()` so immutable manual declarations project the collapsed early-filing deadline (`"2026-12-21"` instead of `"2026-12-31"`). However, `CoveragePosition` in `use-organisation.ts` omits `effective_deadline`, and `coverage-dialog.tsx:438` still renders `{row.deadline}`.
- **Evidence (`Verified` live & at source):** Live `E10` confirmed `SUP-B-001`/`SUP-B-002` carry `deadline: "2026-12-31"` and `effective_deadline: "2026-12-21"`; `coverage-dialog.tsx:438` renders `{row.deadline}`.
- **Impact:** Operators viewing early-filed periods in `CoverageDialog` see the stale pre-filing due date for manual rows even though the status uses the collapsed deadline.
- **Severity:** **Medium**.
- **Recommended Fix:** Add `effective_deadline?: string | null;` to `CoveragePosition["rows"][number]` and render `{row.effective_deadline ?? row.deadline}` in `coverage-dialog.tsx:438`.
- **Confidence:** **Verified**.

#### F-M06 — Multi-DB Stamp Masking in `apply_p278..p282_rung.py`, Fail-Open History Gate, and `apply_p253_rung.py` Inline Seed
- **Location:** `scripts/_stamp_schema_rung.py:72-75, 132-145`; `scripts/apply_p253_rung.py:39-43`; `scripts/apply_p278_rung.py:181-193` (and `p279..p282`).
- **Description:** Three migration-runner assurance gaps (`AUD-M02`) remain:
  1. `_ordered_history_gate()` returns `True` when `proc.returncode != 0` (masking connection/query errors as "fresh-boot").
  2. `apply_p278..p282_rung.py` suppress non-zero `_stamp_schema_rung.py` exits whenever `"ordered-history gate" in stamp.stdout`, which masks a fatal SQL error on `db[1]` if `db[0]` printed the gate message.
  3. `apply_p253_rung.py` still stamps `'1.2.87'` inline as `'manual'` without `_stamp_schema_rung.py` or a postcondition probe.
- **Evidence (`Verified` at source):** Direct inspection of `_stamp_schema_rung.py` and `apply_p278..p282_rung.py`.
- **Severity:** **Medium**.
- **Recommended Fix:** In `_ordered_history_gate`, return `True` only when SQLSTATE is `42P01` (`undefined_table`); distinguish `ALREADY_AHEAD` (exit code e.g. 3) from fatal SQL errors per-DB in `_stamp_schema_rung.py`; migrate `apply_p253_rung.py` to `_stamp_schema_rung.py`.
- **Confidence:** **Verified**.

#### F-M07 — Residual Scope, Operational & Archival Gaps (`ME` Classification, Tunnel Client IP, Branch Protection, Archive Field Completeness)
- **Location:** `coverage_service.py:242`; `docker/env_settings_explained.md` (`Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1`); GitHub `main` branch settings; `retention_service.py:111-219`.
- **Description:**
  1. `_component_amounts()` still classifies `ME` (Major Exporter Scheme Import) as `ZR` (`ZERO_RATED`) rather than import/excluded (`MED-02` residual).
  2. Public mirror trusts `127.0.0.1` (`X-Forwarded-For`), which behind Cloudflare Tunnel (`docker0` bridge `172.18.0.1`) collapses client audit-log IPs and per-IP rate-limit buckets (`R16-M01`).
  3. `main` has no branch protection (`R16-M06` / `LSG26-M07`, owner repo-settings action).
  4. `retention_service.archive_return()` archives all 4 child tables (`P284`), **but** omits `evidence_ref`, `submitted_at`, `exclusion_reason`, `declaration_status`, `supersedes_declaration_id`, `supersession_reason` on `coverage`, omits `status`, `reverses_allocation_id`, `linked_*` on `allocations`, and omits `box9..17`/`19`/`21`, `filed_at`, `iras_confirmation`, `filing_declaration` on `return` (`Reasoned`).
- **Severity:** **Medium**.
- **Recommended Fix:** Map `ME` per IRAS tax-owner ruling; configure `TRUSTED_PROXIES` to include the tunnel peer and key on `CF-Connecting-IP` in production; enable GitHub branch protection on `main`; expand `archive_return()` to serialize full statutory evidence/audit columns for all archived entities.
- **Confidence:** **Verified** (source/config) / **Reasoned** (impact).

---

### Low & Informational

- **F-L01 (`Reasoned`):** `coverage-dialog.tsx:313` uses `sm:grid-cols-5` for 6 `BADGES` items (`REVIEW` wraps to a lone second row on desktop); `invoicenow-settings-card.tsx:287` omits `|| urlInvalid || entityIdInvalid` from the Save button's `disabled` attribute (clicking Save with invalid URL/LEI is a silent no-op).
- **F-L02 (`Verified` at source):** `InvoiceNowCoverageView.post` (`peppol/views.py:424`) still parses raw `dict` payloads inside `declare_document()` rather than using a strict DRF serializer (`AUD-M06`).
- **F-I01 (`Verified`):** Local `FILED` status, `iras_confirmation`, `peppol_settings.is_configured`, and `c5_activation_verified: false` represent local records only; no live myTax submission, C5 activation, or Storecove AP receipt was exercised.
- **F-I02 (`Verified`):** Sandbox runtime limits: Python `3.11.2` (`>=3.12` required), no PostgreSQL 16/17 binaries, no Docker daemon, no `ruff`/`mypy`, and no Chromium shared libraries.

---

## 4. Database Schema Regression Audit (`apps/backend/database_schema.sql` v1.2.89 → v1.2.96)

Reviewed `git diff 7b064512..HEAD -- apps/backend/database_schema.sql` (`+618/−33` lines across 7 schema rungs: `P274 v1.2.90`, `P275 v1.2.91`, `P278 v1.2.92`, `P279 v1.2.93`, `P280 v1.2.94`, `P281 v1.2.95`, `P282 v1.2.96`) and ran static analysis over all `13,499` lines (`740,820` bytes):

| Rung | Wave | Changes to `database_schema.sql` | Regression Verdict |
|---|---|---|---|
| **v1.2.90** | P274 (`7e74a9ec`) | `gst.enforce_allocation_append_only()` attribution freeze (`linked_at`/`linked_by` immutable after first attachment); `audit.append_event()` `ORDER BY uo.accepted_at DESC, uo.created_at DESC LIMIT 1`. Census holds `48/157`. | **Clean at source** (closes `DB-01`/`M01`). *Missing `apply_p274_rung.py` (`F-H07`).* |
| **v1.2.91** | P275 (`1ca4a995`) | `content_checksum CHAR(16)` + `build_version VARCHAR(12)` on `gst.invoicenow_coverage_document`; `coverage_guard_manual_evidence()` one-shot `evidence_ref`/`submitted_at` carve-out + non-manual `DELETE` allowance. Census holds `48/157`. | **Clean at source.** *Missing `apply_p275_rung.py` (`F-H07`).* |
| **v1.2.92** | P278 (`dfc848e8`) | 10 statutory FKs flipped `ON DELETE CASCADE` → `ON DELETE RESTRICT` (`gst.return`, `invoicing.document`, `gst.peppol_transmission_log`, `gst.retained_asset`, `gst.settlement_allocation`, `gst.invoicenow_coverage_document`). Census holds `48/157`. | **Clean at source** (closes `LSG26-M05` cascade risk). |
| **v1.2.93** | P279 (`768456d0`) | `declaration_status` (`ACTIVE`/`SUPERSEDED`), `supersedes_declaration_id`, `supersession_reason`, `superseded_at`, `superseded_by_id`; partial unique index `uq_invoicenow_coverage_document WHERE declaration_status = 'ACTIVE'`; one-shot `SUPERSEDED` flip in `coverage_guard_manual_evidence()`. | **Clean at source** (closes `LSG26-H06`). *`apply_p279_rung.py` clobber risk (`F-H07`).* |
| **v1.2.94** | P280 (`3919eb0a`) | `supply_type` widened `VARCHAR(16) → VARCHAR(24)`, CHECK admits `MIXED_REVIEW_REQUIRED`/`UNKNOWN_REVIEW_REQUIRED`; `ck_coverage_gst_only_standard` admits `MIXED_REVIEW_REQUIRED`. | **Clean at source** (closes `LSG26-M03`). |
| **v1.2.95** | P281 (`f37fce64`) | 8 nullable `NUMERIC(19,4)` component columns `component_{sr,zr,es,os}_{net,gst}` on `gst.invoicenow_coverage_document`. | **Clean at source.** |
| **v1.2.96** | P282 (`59b9d2cb`) | `retention_until DATE` (`trg_return_retention_stamp` derived `period_end + 5 years`) + `legal_hold BOOLEAN` on `gst.return`; `prevent_filed_return_mutation` + child guard `app.retention_purge = 'authorised'` & metadata arms; 3 `RETENTION_*` words across all 9 `chk_event_log_action` blocks. | **Clean at source.** |

- **Static Schema Invariants (`Verified`):** Top/bottom banners match `v1.2.96`; `25 ENABLE RLS` / `24 FORCE RLS`; `88 CREATE POLICY`; `48 SECURITY DEFINER`; `0` adjacent-literal missing-comma defects; all `9` `chk_event_log_action` blocks carry the exact same `49` unique action words.
- **Apply-Script Extraction Proof (`Verified`):** Executing `apply_p243_rung._extract()` against HEAD `database_schema.sql` returned `8,451` chars / `149` lines / `74` non-comment DDL lines (`guard_foreign_rungs: None`), proving `CRIT-01`/`AUD-C01` is resolved at source. Live PG17 load and populated `v1.2.81 → v1.2.96` upgrade/catalog comparison remain **Unverifiable** in this sandbox (`F-I02`).

---

## 5. MFA & Authentication Deep Audit

Reviewed `apps/core/services/mfa_service.py`, `auth_service.py`, `views/auth.py`, `views/organisations.py`, and live auth/session behavior (`E04`–`E06`):

- **Closed & Verified:**
  - **Mid-Flight Device Disappearance (`2026-12-20_2 M02` / `_5 R16-M04` / `_7 M02` / `_8 AUD-M03`):** `mfa_service.verify_login_code()` (`lines 905-920`) now fails closed with `ValidationError(..., code="mfa_state_changed")` instead of returning single-factor success.
  - **TOTP Replay/Skew Parity & SessionRevoke RLS Fence:** `step_up()` shares `_replay_refused()` with login; `refresh_access_token()` keeps `SessionRevoke` lookup inside `transaction.atomic()` with `set_config('app.current_user_id', ..., true)` (`E05` verified live: S1 logout revokes S1 access & refresh tokens `401` while S2 remains `200`).
  - **Active-Org Filtering (`2026-12-20_4 H05`):** Live `GET /api/v1/organisations/` returned `['Ledger Demo Pte Ltd']` (`1` active), while `?include_inactive=true` returned `14`.
- **Open:** `F-C01` (published JWT key on mirror), `F-H01` (MFA-disabled shared Owner on mirror), and `F-M01` (`14/14` → `15/15` `is_default: true` rows).

---

## 6. GST Returns, Settlement & InvoiceNow Compliance Audit

- **Closed & Verified Live on `d3312859`:**
  - **F5 Arithmetic & IRAS Reg 11:** `>S$1,000` invoice without customer address refused `400`; Demo Org F5 boxes verified (`Box 1=1300.0000`, `Box 6=117.0000`, `Box 8=117.0000`, `Box 13=1300.0000`).
  - **`OS`/`NA` F5 Compute (`GST-01`/`HIGH-01`/`R16-H01`):** Approved `OS` (`INV-00004`) and `NA` (`INV-00005`) invoices now compute `200` with explicit `exclusion_reason` and `OUT_OF_SCOPE` / `EXCLUDED`.
  - **SGT Early-Filing Date & Manual Deadline Projection (`GST-02`/`GST-03`/`AUD-H03`/`AUD-H04`):** Filing Nov 2026 (due `2026-12-31`) on `2026-12-21` SGT collapsed automatic `INV-00001` deadline to `2026-12-21` and projected `effective_deadline: "2026-12-21"` on manual declarations `SUP-B-001` / `SUP-B-002`.
  - **Manual Supersession (`LSG26-H06`), Overflow (`MED-03`), & Void Staleness (`P268`):** `POST /supersede/` returned `200`; `net_amount` overflow returned `400 coverage_invalid_amount`; voiding `INV-00005` (`NA`) surfaced `extra_source_rows: 1`, `ledger_stale: true`.
  - **Settlement `PAYMENT+REFUND` Math (`HIGH-02`), Non-Cash Journal Refusal (`FIN-01`/`AUD-H06`), & Idempotency:** Linking non-cash sales invoice journal refused `400 cash_evidence_journal_no_cash_leg`; `PAYMENT 45 + PAYMENT 10 + REFUND 10` against `45.00` liability yielded `linked_sum: "45.00"`, `reconciled_cash: "45.00"`, `cash_shortfall: "0.00"`, `CASH_RECONCILED`; altered replay returned `400 idempotency_payload_mismatch`.
  - **Overdue Unfiled Return Alert (`R16-H02`):** Unfiled Q1-2026 return triggered `GST Filing OVERDUE` (`HIGH`) in `GET /reports/dashboard/alerts/`.
- **Open Defects:** `F-H02` (F5 tax-point basis, no applicability cohort, RC `BILL-00001` reported as `STANDARD_RATED`/`PENDING`), `F-H03` (`PeppolSettingsView.get` omits `access_point_url`/`legal_entity_id`), `F-H04` (`LATE_SUBMITTED`/`TIMING_UNKNOWN` omitted from `totals`), `F-H05` (`CoverageDialog` green all-clear over `review_required > 0`), `F-H06` (BCRS deposits trigger `MIXED_REVIEW_REQUIRED`), `F-M03`, `F-M04`, `F-M05`, `F-M07`.

---

## 7. Reconciliation of Previous Audit Rounds (`2026-12-20_1.md` through `_8.md`)

All findings across the 8 `2026-12-20` audit reports (audited at P273 / `v1.2.89` / live `2e803f7e`) are reconciled against **HEAD `b0483df3` and live `d3312859` (P284, `v1.2.96`)**:

| Finding Theme & Prior Report IDs | Status at HEAD (`b0483df3` / `d3312859`) | Verification Evidence |
|---|---|---|
| **`apply_p243_rung.py` `_extract()` 0 DDL** (`_3 CRIT-01`, `_4 H03`, `_8 AUD-C01`) | **RESOLVED at source (P274)** | Python check extracted `8,451` chars / `74` DDL lines; PG17 upgrade unrun locally. |
| **`apply_p244`/`apply_p251` tip stamp & warn-only** (`_3 HIGH-03`, `_4 H03`) | **RESOLVED at source (P274)** | `--rung-version` + fatal `sys.exit(1)` added. |
| **Multi-DB stamp masking, fail-open gate, `apply_p253` inline seed** (`_6 M06`, `_7 M05`, `_8 AUD-M02`) | **OPEN (`F-M06`) + NEW (`F-H07`)** | `_ordered_history_gate` fail-open, `apply_p278..p282` stdout masking, missing `p274`/`p275` scripts, `p279` clobber risk. |
| **`OS`/`OP` F5 Compute HTTP 500** (`_1 GST-01`, `_3 HIGH-01`, `_5 R16-H01`, `_6 H01`, `_7 H02`, `_8 AUD-H01`) | **RESOLVED (P274, Verified live)** | `OS` (`INV-00004`) & `NA` (`INV-00005`) compute `200` with `OUT_OF_SCOPE`/`EXCLUDED`. |
| **`NA`/`ME` Misclassification** (`_3 MED-02`) | **PARTIALLY RESOLVED (`F-M07`)** | `NA` → `OUT_OF_SCOPE` verified live; `ME` → `ZERO_RATED` remains. |
| **InvoiceNow tax-point basis, applicability cohort, RC/excluded transactions** (`_1 GST-04`, `_2 H01–H03`, `_5 R16-H04`, `_6 H02/H05`, `_7 H03–H05`, `_8 AUD-H02`) | **OPEN (`F-H02`)** | Registered forward; live `BILL-00001` (`IMPORTED_SERVICE`/`RS`) → `STANDARD_RATED`/`PENDING`. |
| **UTC `.date()` truncation on `filed_at`** (`_1 GST-03`, `_2 H04`, `_5 R16-H05`, `_6 M03`, `_7 H06`, `_8 AUD-H03`) | **RESOLVED (P274, Verified live)** | Uses `_tz.localdate()`; early filing stamped `2026-12-21` SGT. |
| **Manual declarations stale pre-filing deadline** (`_1 GST-02`, `_5 R16-H05`, `_6 H03`, `_7 H07`, `_8 AUD-H04`) | **RESOLVED (API) / PARTIAL (UI `F-M05`)** | API projects `effective_deadline: "2026-12-21"` (`Verified` live); `CoverageDialog` renders `row.deadline`. |
| **Manual declarations immutable w/o correction path** (`_2 H06`, `_6 H03`, `_7 H08`, `_8 AUD-H04`) | **RESOLVED (P279/P280, Verified live)** | `POST /supersede/` returned `200` (`F-M03` race/audit hardening needed). |
| **`CoverageDialog` green all-clear over stale ledger** (`_1 UI-01`, `_3 MED-01`, `_5 R16-H06`, `_6 H04`, `_7 M11`, `_8 AUD-H05`) | **PARTIALLY RESOLVED (`F-H05`)** | Stale/missing/extra counts gated in P274; **new gap:** `review_required > 0` still shows green all-clear. |
| **Mixed/missing supply certainty & late evidence** (`_2 M03`, `_6 M04/M05`, `_7 M03/M04`) | **RESOLVED (`P276`/`P280`/`P281`) except `F-H04`/`F-H06`** | `MIXED_REVIEW_REQUIRED`, `UNKNOWN_REVIEW_REQUIRED`, `LATE_SUBMITTED`, `TIMING_UNKNOWN` shipped; `F-H04` (`totals` omits late/unknown) & `F-H06` (BCRS → `MIXED`). |
| **`declare_document` `NUMERIC(19,4)` overflow 500** (`_3 MED-03`) | **RESOLVED (P274, Verified live)** | Returns `400 coverage_invalid_amount`. Raw dict POST (`_8 AUD-M06`) remains (`F-L02`). |
| **Settlement `PAYMENT+REFUND` sign math, non-cash journal, bank currency, UI** (`_1 FIN-01`, `_3 HIGH-02/MED-01/MED-04`, `_4 H02`, `_5 R16-H07`, `_6 M02`, `_7 H09`, `_8 AUD-H06`) | **RESOLVED (P274, Verified live)** | Liability-signed math (`45.00`), non-cash journal refused `400`, `BankAccount.currency` gated, UI updated. |
| **`linked_at`/`linked_by` trigger mutability** (`_1 DB-01`, `_2 M01`, `_5 R16-M03`, `_6 M01`, `_7 M01`, `_8 AUD-M01`) | **RESOLVED at source (P274, `v1.2.90`)** | Frozen once any `linked_*` FK is attached. |
| **Dashboard overdue alert, base currency, `UNAVAILABLE` UI schema** (`_1 UI-02/FIN-02`, `_3 MED-05`, `_5 R16-H02/M05`, `_6 L01`, `_7 M08/M09`, `_8 AUD-L01`) | **RESOLVED (`P274`/`P277`, Verified live)** | `GST Filing OVERDUE` surfaced; base currency used; `UNAVAILABLE` schema & banner added; rolling-sales relabelled. |
| **`InvoiceNowSettingsCard` AP onboarding UI** (`_3 MED-01`) | **BROKEN ROUND-TRIP (`F-H03`, Verified live)** | UI added inputs, but `PeppolSettingsView.get` omits `access_point_url` & `access_point_legal_entity_id`. |
| **MFA mid-flight deactivation fail-open** (`_2 M02`, `_5 R16-M04`, `_7 M02`, `_8 AUD-M03`) | **RESOLVED at source (P274)** | Raises `400 mfa_state_changed`. |
| **Multiple `is_default=True` orgs per user** (`_5 R16-M02`) | **OPEN (`F-M01`, Verified live & at source)** | Claimed in P274 Wave H, **never committed** in `7e74a9ec`; live user has `14` → `15` `is_default: true`. |
| **Statutory evidence cascade / retention** (`_2 M05`, `_7 M06`) | **RESOLVED (`P278`/`P282`–`P284`, `v1.2.92`/`v1.2.96`)** | 10 DB `RESTRICT` + 9 ORM `PROTECT` + `retention_until`/`legal_hold` + export-before-purge (`F-M07` archive fields). |
| **Deactivated orgs in `GET /organisations/`** (`_4 H05`) | **RESOLVED (P263, Verified live)** | Active-only default (`1` org); `?include_inactive=true` (`14`). |
| **Published key, `DEBUG=True`, HTTP, cookies, dev server, IP collapse, branch protection** (`_2 H05/M07`, `_3 CRIT-02/HIGH-04/MED-06`, `_4 C01/M05`, `_5 R16-C01/H03/M01/M06`, `_7 C01/H01/M12`, `_8 AUD-C02`) | **OPEN (`F-C01`, `F-H01`, `F-M07`)** | Re-verified live on `d3312859` (owner-acknowledged dev mirror posture). |
| **Frontend ESLint warnings & Vitest stderr** (`_3 LOW-02`, `_8 AUD-L02`) | **ESLint 0W RESOLVED; Vitest/TSC REGRESSED (`F-C02`, `F-M02`)** | ESLint `0E/0W` and `npm audit 0`; **`tsc` & `build:server` FAIL (`TS2322`)**; Vitest hits 1 unhandled rejection + 15 Radix warnings. |

---

## 8. Executed Verification Ledger

### 8.1 Local Repository, Schema & Frontend Gates (`b0483df3`)

| Check | Command / Scope | Observed Result | Confidence |
|---|---|---|---|
| **Git & Schema Diff** | `git clone`, `git diff 7b064512..HEAD -- apps/backend/database_schema.sql`, `git show --stat 7e74a9ec` | HEAD `b0483df3`; `v1.2.89 → v1.2.96` (`+618/−33`); `organisation_service.py`/`auth_service.py` absent from `7e74a9ec`. | **Verified** |
| **Schema Static Analysis** | Python AST/regex scan of `apps/backend/database_schema.sql` | `13,499` lines; `v1.2.96` banners match; `25 ENABLE / 24 FORCE RLS`; `88 CREATE POLICY`; `0` missing-comma defects; `9` × `49`-word `chk_event_log_action`. | **Verified** |
| **Rung Extraction Check** | `PG_BIN=/usr/bin/true python3` (`apply_p243_rung._extract`) + `grep` over `apply_*.py` | `apply_p243_rung._extract`: `8,451` chars / `74` DDL lines (`guard_foreign_rungs: None`); `0` occurrences of `content_checksum`/`build_version` in `apply_*.py`. | **Verified** |
| **Web Typecheck (`tsc`)** | `cd apps/web && npm ci && npm run typecheck` | **FAIL (exit 2):** `coverage-dialog-review.test.tsx(148,9): error TS2322` (`F-C02`). | **Verified** |
| **Web Production Build** | `cd apps/web && npm run build:server` | **FAIL:** Next.js compiled then failed TypeScript check on `TS2322` (`F-C02`). | **Verified** |
| **Web Lint & Audit** | `cd apps/web && npm run lint && npm audit --omit=dev && npm audit` | ESLint: **0 errors, 0 warnings**; `npm audit`: **0 vulnerabilities**. | **Verified** |
| **Web Unit Suite** | `cd apps/web && npx vitest run` | `168 files / 1,381 tests passed`, **FAIL exit non-zero (`Errors 1 error`: `ReferenceError: window is not defined`)** + 15 Radix `DialogTitle` lines (`F-M02`). | **Verified** |
| **Backend `pytest` / `ruff` / `mypy` / PG17 / Playwright** | Not executed locally | Sandbox has Python `3.11.2` (`>=3.12` required), no PostgreSQL 16/17, no Docker, no Chromium (`F-I02`). | **Unverifiable** |

### 8.2 Live Public Real-World E2E Matrix (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`, `build_sha: d3312859`)

*All mutating tests ran in freshly created disposable organisations (`ZZ-AUDIT-E2E-*`), every one of which was soft-deleted (`DELETE /api/v1/{org_id}/` → `204`), verified absent from `GET /api/v1/organisations/` (`['Ledger Demo Pte Ltd']` only), and followed by `POST /api/v1/auth/logout/` (`200`). Zero changes were made to `Ledger Demo Pte Ltd` or `demo@ledgersg.sg` MFA/password.*

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01–E03** | HTTPS `/health/`, plain HTTP, API 404/admin, web `/login/` CSP/HSTS/Turbopack, CORS | `/health/` `200` (`build_sha: "d3312859"`); HTTP `200` no redirect; `/api/v1/...` `404` DEBUG HTML; `/admin/login/` `200`; `/login/` `200` w/ HSTS, enforcing CSP, Turbopack dev markers; CORS reflects allowed origin, refuses `attacker.invalid`. | **Mixed (`F-H01`)** |
| **E04–E05** | Login JWT/HMAC/cookies, `is_default` count, two-session rotation & `SessionRevoke` RLS fence | TTL `3600s`, `sid`/`tv` present, **HMAC matches published key (`F-C01`)**, cookies `Secure=False`, `mfa={enabled:false}`, **`14/14` `is_default: true` (`F-M01`)**; S1 refresh `200` → logout `200` → S1 access `401`, S1 refresh `401`, S2 `200`. | **Mixed (`F-C01`, `F-M01`; `E05` PASS)** |
| **E06** | Active-org filter & Demo Org canonical reads | `default_orgs=['Ledger Demo Pte Ltd']` (`include_inactive=14`); `dashboard_state=ok`, `gst_threshold_basis=rolling_sales_non_statutory`, `alerts=['Overdue Invoices', 'GST Filing OVERDUE', 'GST Filing Approaching']`; Demo Jan-2026 F5 `Box 1=1300`, `Box 6=117`, `Box 8=117`, `Box 13=1300`. | **PASS** |
| **E07–E09** | Scratch Org A: `R16-M02` re-check, Reg 11 `>S$1k` gate, `SR+BCRS`, `CN`, `ZR`, `ES`, `OS`, `NA`, `SR+ZR`, `RS` RC purchase, void staleness | `is_default: true` rose `14 → 15` (`F-M01`); no-addr `>S$1k` `400`; F5 compute **`200`**; `OS` & `NA` → `OUT_OF_SCOPE`/`EXCLUDED`; `ZR` → `ZERO_RATED`; `ES` → `EXEMPT`; `SR+ZR` → `MIXED_REVIEW_REQUIRED` (`REVIEW_REQUIRED` w/ `components`); **`SR+BCRS` → `MIXED_REVIEW_REQUIRED` (`F-H06`)**; **RC `BILL-00001` → `STANDARD_RATED`/`PENDING` (`F-H02`)**; void `NA` → `extra_source_rows=1`, `ledger_stale=true`. | **Mixed (`F-H02`, `F-H06`, `F-M01`)** |
| **E10–E12** | Scratch Org B (`MONTHLY` Nov 2026): overflow `400`, manual `DECLARED` → evidence upgrade, `supersede`, early filing on `2026-12-21` SGT, settlement `PAYMENT+REFUND` + non-cash journal refusal, overdue Q1 alert | Overflow `400 coverage_invalid_amount`; `supersede` `200`; evidence upgrade `200`; early file `200` → auto `INV-00001` `deadline=2026-12-21`, manual `deadline=2026-12-31` / **`effective_deadline=2026-12-21`**; non-cash JE link **`400 cash_evidence_journal_no_cash_leg`**; `idem_mismatch` `400`; `PAYMENT 45 + 10 + REFUND 10` → `linked_sum=45.00`, `reconciled_cash=45.00`, `cash_shortfall=0.00`, `CASH_RECONCILED`; Q1 unfiled → `GST Filing OVERDUE`. | **PASS** |
| **E13** | `LATE_SUBMITTED` & `TIMING_UNKNOWN` `totals` check; Peppol Settings `PATCH` → `GET` round-trip | `SUP-TU-1` (`TIMING_UNKNOWN`) + `SUP-LS-1` (`LATE_SUBMITTED`) yielded **`totals.submitted = 0`** (all `totals` `0`, **`F-H04`**); `PATCH /peppol/settings/` `200` (`is_configured=True`) → `GET` **omitted `access_point_url` & `access_point_legal_entity_id` (`F-H03`)**. | **FAIL (`F-H03`, `F-H04`)** |
| **E14** | Cleanup | All scratch orgs `DELETE 204`; remaining active orgs `['Ledger Demo Pte Ltd']`; all sessions logged out `200`. | **PASS** |

---

## 9. Prioritized Remediation Roadmap & Verification Commands

1. **P0 — Fix Broken TypeScript/Build Gate & Vitest Unhandled Rejection (`F-C02`, `F-M02`):**
   - Fix `coverage-dialog-review.test.tsx:148` (`orgId="org-1"` + `onClose={vi.fn()}`) and resolve the `auth-provider.tsx:205` / `providers-index.test.tsx` unhandled rejection.
2. **P0 — Contain Public Mirror & Rotate Secrets (`F-C01`, `F-H01`):**
   - Gate hostnames behind Cloudflare Access, deploy `config.settings.production` + `next build && next start`, inject non-public secrets, enforce HTTPS/HSTS/`Secure` cookies, and retire shared `demo@ledgersg.sg`.
3. **P1 — Fix Coverage & Peppol Settings Regressions (`F-H03`, `F-H04`, `F-H05`, `F-H06`, `F-M03`, `F-M04`, `F-M05`):**
   - Return `access_point_url` and `access_point_legal_entity_id` in `PeppolSettingsView.get()`.
   - Include `LATE_SUBMITTED` and `TIMING_UNKNOWN` in `totals["submitted"]`; skip `is_bcrs_deposit` lines in `_component_amounts()`; gate `CoverageDialog` all-clear on `review_required === 0` and render `effective_deadline ?? deadline`.
   - Lock `original` with `select_for_update()` and `critical=True` in `supersede_declaration()`; add `declaration_status="ACTIVE"` to `submit_manual_evidence()` and `count_unmaterialised_source_documents()`.
4. **P1 — Complete `R16-M02` Default-Org Fix & Held-Volume Upgrade Scripts (`F-M01`, `F-H07`, `F-M06`):**
   - Actually commit `organisation_service.py` default demotion + ordered `auth_service.py` read + partial unique index; add `apply_p274_rung.py` / `apply_p275_rung.py`; harden `apply_p279_rung.py` and `_stamp_schema_rung.py`.
5. **P2 — Resolve Regulatory InvoiceNow Model (`F-H02`, `F-M07`):**
   - With tax-owner sign-off, decouple InvoiceNow `coverage_transaction_date` from F5 `tax_point_date`, implement per-org applicability cohorts (`2025`–`2031`), exclude reverse-charge/statutory-excluded transactions (`NOT_REQUIRED`), and verify `ME` classification.

### Commands to Verify Unexecuted Gates on a Host with PG17 / Docker / Python 3.12+
```bash
# 1. Full z-sandbox mirror suite (backend 4807, web 1381, e2e 86) + frontend production build
cd apps/web && npm run typecheck && npm run build:server
bash docker/run_z_sandbox_tests.sh

# 2. Held-volume v1.2.81 -> v1.2.96 upgrade rehearsal & catalog diff against fresh v1.2.96
# Load v1.2.81 (52341b49) into disposable PG17 DB, run apply_p243..p282 in sequence,
# then diff pg_class / pg_constraint / pg_index / pg_trigger / pg_proc / pg_policies against fresh v1.2.96.
```
