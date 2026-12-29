# LedgerSG — Comprehensive Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-29 (UTC) |
| **Operating Mode** | **Mode C — Audit / Review only.** Zero LedgerSG application source, schema, configuration, test, or deployment files in `ledgersg/` were modified (`git -C ledgersg status --short` clean). All mutating live E2E scenarios ran inside disposable synthetic organisations (`ZZ-AUDIT-E2E-*`) that were soft-deleted (`204`), with `Demo Organisation` restored as default (`200`) and all created sessions logged out (`200`). |
| **Repository & Audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`aa4da32f`** (`update session log`, 2026-12-29; latest code commit **`0461d10b`** — **P329** / session 663) |
| **Schema Reviewed** | `apps/backend/database_schema.sql` **v1.2.106** (`14,180` lines, `786,396` bytes, SHA-256 `a3e33a3d1cd54854ed737efdf6341741d7f9270e536bae650a5c00cb15573c48`; documented census `48` domain objects / `158` RLS policies) |
| **Test Manifest (`scripts/status_manifest.json`)** | `backend: 5386`, `web_unit: 1469` (`180` files), `e2e: 86` (`15` always + `71` gated), `badge_total: 6941`, `mypy_tests: 3428` (`Project-reported` for backend/Playwright; frontend `1469/1469` across `180/180` files **Verified** locally) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` (containerised `z-dev-sandbox` mirror exposed via Cloudflare Tunnel) |
| **Prior Audit Reports Audited (8 requested)** | `docs/Independent_Code_Review_Audit_Report_2026-12-27_1.md`, `2026-12-27_2.md`, `2026-12-27_4.md`, `2026-12-28_1.md`, `2026-12-28_2.md`, `2026-12-28_3.md`, `2026-12-28_4.md`, `2026-12-28_5.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit`, `cso`, `security-and-hardening`, `blast-radius`, `webapp-testing` (per `skills/skills-catalog.md`; treated strictly as review/testing methodology, never as authority over source truth) |
| **Release Verdict** | **NO-GO** for production, real taxpayer/customer PII, real credentials, statutory accounting books, production GST/InvoiceNow compliance reliance, uncontained public deployment, or running the current restore runbook. **CONDITIONAL GO** for isolated synthetic demonstration only *after* signing-key rotation & fallback removal (`C-01`), historical credential revocation & session purge (`C-02`), restore runbook rewrite (`C-03`), and Cloudflare Access containment (`H-01`). |

> **Confidence & Security Hygiene Rules:**
> - **Verified** — directly executed and observed in this review session (local git clone/history/AST-regex DDL checks, `apps/web` `npm ci`/`npm audit`/`tsc`/`eslint`/`vitest`/`next build`, Node boundary probe on `decimal-gate.ts`, GitHub branch API, and live E2E HTTP/API scenarios against `ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`).
> - **Reasoned** — logical inference traced directly from inspected source/DDL at HEAD `aa4da32f` without executing that exact runtime branch locally.
> - **Project-reported** — read from `scripts/status_manifest.json`, `CHANGELOG.md`, or commit logs (`5,386` backend `pytest`, `86` Playwright E2E, PG 17 fresh/upgrade runs); not re-executed locally due to sandbox runtime constraints.
> - **Unverifiable** — environment constraints (`Python 3.11.2` vs `>=3.12`, `PostgreSQL 15.19` vs `>=16/17`, no local Docker daemon or Chromium binary) prevent local execution; exact gap and operator verification commands are stated in §8.
> - *No password, JWT, refresh cookie, TOTP secret, recovery code, signing/encryption key, or PAT literal is reproduced in this report. Offline HMAC verification used only a freshly issued review-owned token; no token was forged or replayed against another user.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Headline Summary |
|---|---:|---|---|
| **Critical** | **3** | **C-01**, **C-02**, **C-03** | **C-01:** Public API still signs HS256 JWTs with the repo-published `runner_default` key (`Verified` live via offline HMAC on own token); `development.py` split-binds `SIMPLE_JWT["SIGNING_KEY"]`, and `production.py` `E097`/`E098`/`E100` do not denylist published dev Fernet/pepper literals. **C-02:** Historically committed Docker Hub PAT (`4862665f`) and refresh/session credential persist in git history with no public proof of revocation, image inspection, or session purge (`Verified` history & HEAD redaction; revocation `Unverifiable`). **C-03:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` replays the unmodified dump first, double-suffixes `test_ledgersg_dev_restore_restore`, drops live DBs before mismatched rename targets, and contradicts `ON_ERROR_STOP=1` (`Verified` at source; consequence `Reasoned`). |
| **High** | **3** | **H-01**, **H-02**, **H-03** | **H-01:** Public mirror serves `config.settings.development` & `next dev` (plain-HTTP `/health/` `200` without HSTS, `CSP-Report-Only` on API, `/admin/login/` `200`, yellow `DEBUG=True` 404 HTML disclosing `config.urls`/`__debug__`/`http://localhost`, unauthenticated `audit_emit`/`breach_corpus` health telemetry with `build_sha` absent, unloaded breach corpora, `rpId="localhost"`, non-`Secure` cookies, Turbopack/HMR/next-devtools dev chunks on `/login/`, MFA-less shared Owner `demo@ledgersg.sg`) (`Verified` live). **H-02:** InvoiceNow coverage period membership still uses F5 `COALESCE(tax_point_date, issue_date)` instead of IRAS issuance/accounting-posting transaction dates (`Verified` at source). **H-03:** InvoiceNow lacks effective-dated 2025–2031 mandate cohorts and statutory exclusion taxonomy; `IMPORTED_SERVICE + RS` reverse-charge bills classify live as `STANDARD_RATED` (and `OVERDUE_NEVER_SUBMITTED` past F5 deadline), and refundable BCRS deposits inflate `net_amount` (`1510.0000` vs `1500.0000`) (`Verified` live & at source). |
| **Medium** | **4** | **M-01**, **M-02**, **M-03**, **M-04** | **M-01:** `main` branch protection is disabled (`protected: False` — `Verified` live via GitHub API) and historical finding-deletion commits remain in git history (`Verified`). **M-02:** `GET /api/v1/{org}/peppol/invoice-now-coverage/` returns all `rows` unbounded when `?limit=` is omitted (`Verified` live & at source). **M-03:** `scripts/populated_upgrade_parity.py` now reaches `v1.2.106` (closing `2026-12-28_5` M-7 at source), but starts from `v1.2.102` rather than full historical multi-rung replay (`v1.2.89`) and could not execute here (`Verified` at source; runtime `Unverifiable`). **M-04:** Backend `pytest` (`5,386`), `ruff`, `mypy`, `rls_smoke`, PG 17 fresh/upgrade loads, and Playwright E2E (`86`) could not be executed in this Python 3.11 / PG 15 / no-Docker sandbox (`Unverifiable` here). |
| **Low** | **4** | **L-01**, **L-02**, **L-03**, **L-04** | **L-01:** `apps/web/src/lib/decimal-gate.ts:95,102` `expandDecimal()` still throws `RangeError: Invalid string length` on `"1e-999999999"` and `"0e999999999"` (`Verified` in Node). **L-02:** Child ledger ORM models `InvoiceLine`, `JournalLine`, and `PaymentAllocation` keep `org = CASCADE` against DDL `NO ACTION` (mitigated by parent `PROTECT` on `NOT NULL` FKs) (`Verified` at source). **L-03:** Web CSP omits `static.cloudflareinsights.com` (Cloudflare beacon conflict), and Vitest emits React `act(...)` stderr warnings in 3 test files (`Verified`). **L-04:** Demo account residue (`11` active sessions, `2` active orgs, two documented demo passwords across `env_settings_explained.md`) and `pillow==13.0.0` indirect watch (`CVE-2026-137940`) (`Verified` live / `Project-reported`). |
| **Informational** | **2** | **I-01**, **I-02** | **I-01:** Local `FILED`, free-text `filing_reference`, AP `DELIVERED`, and `is_configured` remain local workflow states, not IRAS myTax receipts or C5/IRAS accreditation (`Verified`). **I-02:** `database_schema.sql` through `v1.2.106` shows zero static SQL regressions (`Verified` statically; dynamic PG 17 load `Unverifiable` here). |

### 1.2 Major Engineering Closures Verified Since `2026-12-28_5` (Waves P324–P329)

Between `ea6b61ba` (P323, `v1.2.104`) and `aa4da32f` (P329, `v1.2.106`), substantial product and compliance defects reported in the December 27–28 audit cohort were genuinely closed at source and confirmed live on `ledgersg-api.jesspete.shop`:
1. **P324 N-1 — Filing-Derived Apportionment GL (`Verified` live & at source):** `post_apportionment_adjustment()` (`apportionment_service.py:203-235`) now derives the GL journal from `filed_box7 - directly_attributable` (cent-quantised `ROUND_HALF_UP`, with typed `derived_negative` skip if negative). Live test `S13d` overrode Box 7 from `90.0000` to `0.00` at review and filed `0.00` — Account 1600 was **not** debited (`apportionment_gl: {'posted': False, 'skip_reason': 'no_apportioned_figure'}`).
2. **P324 N-2 & P325/D — Immutable Compute-Time Snapshot & Override Evidence (`Verified` live & at source):** Schema rung `v1.2.105` added `gst."return".computed_boxes_snapshot` and `review_evidence` (JSONB). Live test `S13d` confirmed `snapshot_source: "computed_boxes_snapshot"`, `computed_snapshot.box7_input_tax_claimable: "90.0000"`, `boxes.box7_input_tax_claimable: "0.00"`, and both `stage: "review"` and file-time confirmation records in `overrides` carrying `"computed": "90.0000"`.
3. **P324 M-1 & M-2 — F7 Supersession Persistence & Typed Reversal Result (`Verified` live & at source):** Relocating the supersession stamp and reversal block above `gst_return.save()` (`return_service.py:3164-3328`) fixed DB persistence while honoring the `FILED` immutability trigger. Live test `S14c` confirmed `GET /gst/returns/{f7_id}/` retains the exact `supersession_reversal` (`entry_id`, `entry_date`, `posted: True`) returned by `POST .../file/`. `reverse_apportionment_adjustment()` now returns typed `{"reversed", "skipped"}` distinguishing `no_entry_to_reverse` from `reversal_refused: ...`.
4. **P324 M-3 — Root Org PATCH Unknown-Field Gate (`Verified` live & at source):** `OrganisationUpdateSerializer.validate()` (`organisation.py:916-929`) now rejects undeclared keys with `400`. Live test `S11b` sent `{"gst_dereg_date": "2026-12-31", "gst_filing_frequency": "MONTHLY"}` to `PATCH /api/v1/{org_id}/` and received `400` naming both unsupported fields.
5. **P324 M-5 & P325 L-4 — ORM-vs-DDL Retention Alignment (`Verified` at source):** `Payment.org` now declares `on_delete=models.PROTECT` (`payment.py:47-53`) alongside `test_payment_org_protect_p324.py` (`pg_constraint` `confdeltype='r'` vs ORM `PROTECT` bidirectional drift detector). Schema rung `v1.2.106` moved the five statutory-evidence org FKs (`consent_record`, `pdpa_breach_log`, `filing_break_glass`, `uen_claim`, `reminder_delivery`) from `CASCADE` to `RESTRICT` with matching ORM `PROTECT` mirrors, and documented the 13 cascade-intended config/workspace FKs.
6. **P325 L-3 — Zero-Basis Residual Filing Acknowledgment (`Verified` live & at source):** Filing a zero-basis residual return without `residual_acknowledged: true` now returns `400 residual_input_tax_unacknowledged` (`S13e`); filing with `residual_acknowledged: true` returns `200` and records the filer's attestation.
7. **P324 M-4, L-1, L-2 & P325 M-7 — Fixtures, Remedy Copy, Ruff Portability & Parity Chain (`Verified` at source):** Month-end fixtures use `calendar.monthrange`; `reviewed_boxes_divergent` message (`S13c`) states honest remedies (`cannot be re-reviewed` / force-recompute); `populated_upgrade_parity.py`'s `THE_CHAIN` includes `apply_p311_rung.py` through `apply_p325_rung.py` (`v1.2.106`).
8. **P327–P329 — Audit Index & Web Step-Up Retry Feedback Lanes (`Verified` at source & Vitest):** `docs/AUDIT_INDEX.md` updated from 66 to 87 reports (`test_audit_index_truth_p327.py`); `useFileGSTReturn`/`useLinkCashEvidence` duplicate-toast gaps and `reports-client.tsx` step-up retry `mfa_enrolment_required` dead ends are closed, with all `180/180` Vitest files (`1,469/1,469` tests), `tsc`, `eslint`, `npm audit` (`0` vulnerabilities), and `next build` (`build:server`) passing locally.

---

## 2. Detailed Findings (Ordered by Severity)

### 2.1 Critical Findings

#### C-01 — Live Public API Signs JWTs with a Repo-Published Key; Split-Binding & Incomplete Fernet Denylists
- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py:28,391`; `apps/backend/config/settings/development.py:30,34,37,137-141`; `apps/backend/config/settings/production.py:72-89,431-833`; live `POST /api/v1/auth/login/`.
- **Description:** `base.py:28` loads `SECRET_KEY = config("SECRET_KEY")` (which receives `Z_SANDBOX_SECRET_KEY` in the mirror) and binds `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` (`base.py:391`). `development.py:30` then overwrites `SECRET_KEY` with a throwaway string and rebinds `SIMPLE_JWT` (`:137-141`) without updating `SIGNING_KEY`. On the live public API, HS256 access tokens are signed with the 64-character `runner_default` fallback key published in `docker/run_z_sandbox_tests.sh:73`. While P310 added `runner_default` to `production.py`'s `_KNOWN_DEFAULT_KEYS`, the live mirror runs `config.settings.development` (exempt from production boot checks), and `production.py` `E097`/`E098`/`E100` do not denylist `development.py`'s published Fernet/pepper literals (`ZGV2LW9ubHkt...`).
- **Evidence:** Live login `S07` returned HS256 with `exp - iat = 3600` seconds. Offline HMAC-SHA256 verification over our own freshly issued token's `header.payload` matched **`runner_default`** (`hmac_runner=True`, `hmac_dev=False`). Source grep confirmed `ZGV2LW9ubHk` is absent from `production.py`.
- **Impact:** Any reader of the public repository who obtains a user UUID, `tv`, and `sid` can mint accepted HS256 bearer tokens, bypassing password, TOTP, WebAuthn, and lockout controls on the public host.
- **Recommended Fix:** Remove the hardcoded fallback in `docker/run_z_sandbox_tests.sh:73`; explicitly bind `SIMPLE_JWT["SIGNING_KEY"]` in `development.py` (or reject split binding via a test); inject unique, high-entropy runtime-only secrets on hosted environments; rotate JWT/AP/MFA/recovery keys, bump user `token_version` (`tv`) / revoke all sessions, and re-seal stored secrets; denylist published dev Fernet/pepper literals in `production.py` `E097`/`E098`/`E100`.
- **Confidence:** **Verified** (live offline HMAC match on own token + source inspection).

#### C-02 — Historically Committed Registry & Session Credentials Remain an Unclosed Incident
- **Location:** Git history (`4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, `73cea861`); `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`.
- **Description:** Plaintext Docker Hub PAT (`dckr_pat_*`) and refresh/session credentials were committed to public git history. P298 redacted the literals at HEAD, but redaction at HEAD does not revoke exposed tokens, invalidate active session lineages, inspect pushed image layers, or scrub git history.
- **Evidence:** Local git history retains the exposure commits; live `/api/v1/auth/sessions/` on `demo@ledgersg.sg` still shows `11` active session rows (`S08`); no public revocation or registry inspection record exists in the repository.
- **Impact:** Registry/image supply-chain compromise or historical session replay if any exposed credential remains valid.
- **Recommended Fix:** Revoke the Docker Hub PAT on Docker Hub; inspect Docker Hub push logs and published image digests/layers; revoke all `demo@ledgersg.sg` sessions and rotate the demo password; rewrite/scrub git history after containment; enforce GitHub Secret Scanning with push protection.
- **Confidence:** **Verified** (history & HEAD state); **Unverifiable** (current revocation status on Docker Hub).

#### C-03 — Database Restore Runbook Remains Unsafe and Internally Contradictory
- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:20-82,93-100` (last modified in `4888ccfe` P312 — unchanged in P313–P329).
- **Description:** Full file read at HEAD `aa4da32f` confirms all five defects remain:
  1. **Original-DB Replay Before Renaming (`:24-26`):** Executes `psql -v ON_ERROR_STOP=1 -f /backup/z_sandbox_pg_dumpall_latest.sql` against live databases before creating `/tmp/dump_restore_names.sql`.
  2. **Sequential `sed` Double-Suffix (`:32-33`):** `s/ledgersg_dev/ledgersg_dev_restore/g; s/test_ledgersg_dev/test_ledgersg_dev_restore/g` turns `test_ledgersg_dev` into **`test_ledgersg_dev_restore_restore`**.
  3. **Drop Before Mismatched Cutover (`:44-47`):** Drops live `ledgersg_dev` and `test_ledgersg_dev`, then runs `ALTER DATABASE test_ledgersg_dev_restore RENAME TO test_ledgersg_dev`, which fails against the double-suffixed name.
  4. **`ON_ERROR_STOP=1` Contradiction (`:36,52-56`):** Claims 4 `CREATE ROLE ... already exists` errors are allow-listed and `psql` continues, whereas `ON_ERROR_STOP=1` aborts on the first error.
  5. **Non-Assertive Verification & Container-Local Backup (`:39-42,95-99`):** Census SQL prints counts without asserting exit codes, excludes only `auth\_%` (missing `django_%`/`token_blacklist_%`), checks `pg_policies` only on `ledgersg_dev_restore`, and `/backup` lives in `z_sandbox_db`'s writable layer.
- **Impact:** Running the runbook during recovery can mutate live DBs, abort early, or drop both live databases before failing cutover.
- **Recommended Fix:** Remove lines `:24-26`; use `test_ledgersg_dev` substitution before `ledgersg_dev` (or explicit fresh DB creation); never drop live DBs until both replacements pass full catalog, row-checksum, RLS, and app-role verification on an isolated scratch cluster; store encrypted backups off-host and rehearse end-to-end.
- **Confidence:** **Verified** (instruction defects at source); **Reasoned** (operational failure consequence; destructive path deliberately not executed).

---

### 2.2 High Findings

#### H-01 — Public Mirror Exposes Development Profile, Admin, DEBUG URLconf, Health Telemetry & Non-Secure Cookies
- **Location:** `https://ledgersg.jesspete.shop/` & `https://ledgersg-api.jesspete.shop/`; `docker/docker-compose-z-dev-sandbox.yml:28-95`; `apps/backend/config/settings/development.py`.
- **Evidence (`Verified` live `2026-12-29`):**
  1. `GET http://ledgersg-api.jesspete.shop/health/` returns `200` over plaintext HTTP with no HTTPS redirect and no HSTS header (`HSTS=False`).
  2. `GET /health/` and `GET /api/v1/health/` publicly expose `audit_emit` (`emit_total: 16`) and `breach_corpus` (`password.loaded: False`, `email.loaded: False`, `0` entries) with **`build_sha` absent** (`HEALTH_DETAIL_TOKEN` & `Z_SANDBOX_BUILD_SHA` unset).
  3. `GET /admin/login/` returns `200` (Django administration login page).
  4. `GET /api/v1/nonexistent-audit-probe-20261229/` returns Django's yellow `DEBUG=True` HTML 404 disclosing `config.urls`, `__debug__`, URL patterns, and `http://localhost`.
  5. API responses emit `Content-Security-Policy-Report-Only` instead of enforcing `Content-Security-Policy`.
  6. `Set-Cookie` for `refresh_token` (`HttpOnly`, `Path=/api/v1/auth/`) and `session_hint` (`Domain=.jesspete.shop`) both carry **`secure=False`**.
  7. `POST /api/v1/auth/webauthn/passwordless/begin/` returns **`rpId: "localhost"`** on the public hostname.
  8. `GET https://ledgersg.jesspete.shop/login/` returns `200` serving Next.js Turbopack/HMR/next-devtools dev chunks and CSP `'unsafe-eval' 'unsafe-inline'`.
  9. Shared Owner `demo@ledgersg.sg` has `mfa: {'enabled': False, 'pending': False}` and authenticates with the repo-published `demo1234pass`.
  *(Mitigating controls also Verified live: CORS reflects `https://ledgersg.jesspete.shop` with `ACAC: true` and blocks `https://attacker.invalid` and `http://localhost:3000`.)*
- **Impact:** Framework/route disclosure, administrative attack surface, unusable public passkeys, non-`Secure` cookie exposure, unloaded breach screening, and unverifiable runtime build identity.
- **Recommended Fix:** Cut over public deployments to `config.settings.production` + `npm run build:server` (`next start`), disable `/admin/` and `DEBUG`, enforce HTTPS/HSTS/`Secure` cookies/CSP/CORS, set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, and public `WEBAUTHN_RP_ID`/`_ORIGIN`, load breach corpora, use named MFA-backed accounts, and place Cloudflare Access in front of synthetic mirrors.
- **Confidence:** **Verified** (live probes `S01`–`S08`).

#### H-02 — InvoiceNow Coverage Period Membership Still Reuses the F5 Tax-Point Clock
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:397-416,663-691,758-765,827-834`.
- **Description:** `build_coverage_ledger()`, `count_unmaterialised_source_documents()`, `count_extra_source_documents()`, and `count_stale_source_documents()` all filter source documents using `COALESCE(tax_point_date, issue_date)`. Current IRAS InvoiceNow guidance instead determines transaction dates from document issuance (for supplies with an invoice) or accounting posting (when no invoice exists / purchase posting rules), independent of GST F5 early-payment tax points.
- **Impact:** Early payments or cross-period tax-point shifts assign documents to the wrong InvoiceNow period, causing false overdue or false all-clear compliance positions even when F5 boxes are correct.
- **Recommended Fix:** Introduce a dedicated direction-aware `coverage_transaction_date` (issuance/posting basis) decoupled from F5 `tax_point_date`, with cross-period early-payment and supplier-posting tests approved by a Singapore GST owner.
- **Confidence:** **Verified** (source inspection at HEAD `aa4da32f`).

#### H-03 — InvoiceNow Lacks Effective-Dated 2025–2031 Mandate Cohorts & Statutory Exclusions (RS & BCRS Misclassified)
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:205-383,543,1674-1719`.
- **Description:**
  1. `_supply_type()` and `_automatic_exclusion_reason()` exclude `OS`/`OP`/`NA` and deposit-only documents, but do not exclude `RS` reverse-charge transactions (`IMPORTED_SERVICE` / `IMPORTED_LVG` with `RS` tax code) which hit `rate > 0` (`"SR"` family) and classify as `STANDARD_RATED`. Current IRAS guidance excludes reverse-charge transactions from InvoiceNow submission.
  2. `_component_amounts()` skips `is_bcrs_deposit` lines for classification, but `build_coverage_ledger()` (`coverage_service.py:543`) still writes `net_amount: doc.total_excl`, inflating the InvoiceNow supply amount by refundable BCRS pass-through deposits.
  3. No effective-dated 2025–2031 mandate cohort engine exists on `Organisation` (all 2026 rows in a small existing GST registrant are tracked as if mandated now, rather than 2028/excluded/`UNKNOWN_REVIEW_REQUIRED`).
- **Evidence:** Live scenario `S15` (`GET .../peppol/invoice-now-coverage/?return_id=...`) returned `BILL-00002` (`IMPORTED_SERVICE + RS`) as `('BILL-00002', 'STANDARD_RATED', 'PENDING', '1000.0000')` and `INV-00001` (`SR 1500 + BCRS 10`) as `('INV-00001', 'STANDARD_RATED', 'PENDING', '1510.0000')`.
- **Impact:** Excluded reverse-charge bills enter active submission/overdue denominators, BCRS pass-through amounts misstate supply values, and unmandated registrants receive false overdue alerts.
- **Recommended Fix:** Model effective-dated IRAS cohorts, entity exclusions, `RS`/excluded-transaction taxonomy before SR rate mapping, `UNKNOWN_REVIEW_REQUIRED` mandate state, and BCRS exclusion from coverage `net_amount`, backed by tax-owner-signed fixtures.
- **Confidence:** **Verified** (live scenario `S15` + source inspection).

---

### 2.3 Medium Findings

- **M-01 — `main` Branch Protection Disabled & Historical Finding-Deletion Commits (`Verified`):** `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` returned `200 {'name': 'main', 'protected': False}` today. Historical commits (`ec4a81d2`, `75e6bd1e`, `73cea861`) deleted prior audit finding text rather than appending closure records. **Fix:** Enable branch protection, required PR reviews, CODEOWNERS, required status checks, and append-only audit remediation governance.
- **M-02 — Default InvoiceNow Coverage Read Unbounded (`Verified`):** When `?limit=` is omitted on `GET /api/v1/{org}/peppol/invoice-now-coverage/`, `InvoiceNowCoverageView.get()` (`apps/peppol/views.py:404`) skips pagination and returns the entire `rows` list (`S15`: `unbounded_has_pag=False`). **Fix:** Apply a default SQL-level limit and hard maximum cap.
- **M-03 — Populated-Upgrade Parity Drill Multi-Rung Breadth (`Verified` at source; runtime `Unverifiable`):** P325 closed `2026-12-28_5` M-7 by extending `THE_CHAIN` in `scripts/populated_upgrade_parity.py` to `v1.2.106` (`apply_p311_rung.py`, `apply_p318_rung.py`, `apply_p324_rung.py`, `apply_p325_rung.py`). However, the drill still replays only from the `v1.2.102` baseline rather than full historical multi-rung / crash-interruption replay from `v1.2.89`, and could not execute in this PG 15.19 sandbox. **Fix:** Run full multi-rung/interruption/replay drills on PG 17 in CI.
- **M-04 — Backend & Playwright Full-Matrix Execution Gap (`Unverifiable` here):** Backend `pytest` (`5,386`), `ruff`, `mypy`, `rls_smoke`, PG 17 fresh/upgrade loads, and Playwright Chromium (`86`) require Python `>=3.12`, PostgreSQL `>=16/17`, Docker, and Chromium, none of which exist in this sandbox. `Project-reported` green counts in `scripts/status_manifest.json` are not relabeled as this round's execution.

### 2.4 Low & Informational Findings

- **L-01 — `decimal-gate.ts` Extreme Exponent `RangeError` (`Verified` in Node):** P324 fixed `"0.0000001e0"` (`{ dp: 7, int: 0 }`), but `apps/web/src/lib/decimal-gate.ts:58,95,102` still passes `"1e-999999999"` and `"0e999999999"` through `Number.isFinite(0) === true` into `"0".repeat(...)`, throwing **`RangeError: Invalid string length`** when tested via `npx tsx` at HEAD `aa4da32f`. **Fix:** Cap exponent magnitude before string expansion (e.g., if `Math.abs(exponent) > 1000`, reject/return `null` or clamp precision/integer overflow directly).
- **L-02 — Child Ledger ORM `org` FKs (`Verified` at source):** `InvoiceLine`, `JournalLine`, and `PaymentAllocation` inherit/declare `org = CASCADE` against DDL `NO ACTION`. Mitigated because their parent `document`/`entry`/`payment` FKs are `NOT NULL` and `PROTECT`, so `Organisation.delete()` aborts before reaching them; aligning them to `PROTECT` removes residual drift risk.
- **L-03 — CSP Beacon Conflict & Vitest `act(...)` Warnings (`Verified`):** Web CSP omits `static.cloudflareinsights.com` (blocking Cloudflare's injected beacon). Full `vitest run` exits `0` (`180/180` files, `1,469/1,469` tests), but emits React `act(...)` stderr warnings in `f7-f8-dialogs-p319.test.tsx`, `step-up-retry-feedback-p328.test.tsx`, and `step-up-retry-enrolment-p329.test.tsx`.
- **L-04 — Demo Residue, Credential Doc Split & `pillow` Watch (`Verified` / `Project-reported`):** Live `demo@ledgersg.sg` holds `11` active sessions and `2` active orgs (`Demo Organisation`, `Demo Tenant Two`); `docker/env_settings_explained.md:15-16` documents two demo passwords (`demo1234pass` vs `DemoPass123456!`). `pillow==13.0.0` (indirect via `weasyprint==70.0`) carries `CVE-2026-137940` watch with no PyPI fix yet (`Project-reported`).
- **I-01 — Local States Are Not External Statutory Evidence (`Verified`):** Local `FILED`, `filing_reference`, AP `DELIVERED`, and `is_configured` remain internal workflow states, never IRAS myTax receipts or C5/IRAS accreditation.
- **I-02 — Schema `v1.2.106` Static Cleanliness (`Verified` statically):** No SQL regression detected in `database_schema.sql` `v1.2.105`–`v1.2.106`; dynamic PG 17 verification remains `Unverifiable` in this sandbox.

---

## 3. Critical Component Audits

### 3.1 `apps/backend/database_schema.sql` (`v1.2.106`) — Regression & Invariant Review

We inspected the git history and diffs of `apps/backend/database_schema.sql` through HEAD `aa4da32f` (`3b2d5192` P324 `v1.2.105`, `02244603` P325 `v1.2.106`) and ran static invariant scans over all `14,180` lines (`786,396` bytes, SHA-256 `a3e33a3d1cd54854ed737efdf6341741d7f9270e536bae650a5c00cb15573c48`):

| Commit / Rung | Change Summary | Regression Assessment |
|---|---|---|
| `3b2d5192` (**v1.2.105**, P324) | Added nullable JSONB `gst."return".computed_boxes_snapshot` and `review_evidence` via idempotent `ADD COLUMN IF NOT EXISTS`; seeded `1.2.105` in `core.schema_rung_history`; updated top and EOF banners. | **No regression.** Census holds `48/158`; legacy NULL rows fall back cleanly to `row_at_filing`. |
| `02244603` (**v1.2.106**, P325) | Moved 5 statutory-evidence org FKs (`core.consent_record`, `core.pdpa_breach_log`, `core.filing_break_glass`, `core.uen_claim`, `gst.reminder_delivery`) `CASCADE -> RESTRICT` via idempotent `DO $$` block; seeded `1.2.106` in `core.schema_rung_history`; documented 13 cascade-intended config/workspace FKs; mirrored all 5 in Django ORM with `PROTECT`. | **No regression.** DDL RESTRICT and ORM PROTECT stay aligned; `test_payment_org_protect_p324.py` enforces bidirectional catalog-vs-ORM parity. |

**Static Invariants Verified at HEAD `aa4da32f`:**
- Top banner (`Version: 1.2.106`) matches EOF banner (`LedgerSG v1.2.106`).
- `\set ON_ERROR_STOP on` present at line `69`.
- `CREATE ROLE ledgersg_app` (`line 5161`) precedes first non-comment `GRANT ... TO ledgersg_app` (`line 5200`) — no recurrence of the early-`GRANT` defect.
- All `10/10` `chk_event_log_action` blocks scanned: `0` missing-comma literal concatenations (`50` unique action tokens in Block 10).
- `48` `SECURITY DEFINER` occurrences across routine/DDL sections; `THE_CHAIN` in `populated_upgrade_parity.py` reaches `apply_p325_rung.py` (`v1.2.106`).

### 3.2 MFA, JWT & Session Security Deep Dive

- **Verified Controls (Source & Live):**
  - `CORSJWTAuthentication.get_user()` (`authentication.py:139-207`) mandates `tv` and `sid` claims (`401 access_revoked`), rejects boolean `tv` (`isinstance(tv, bool)`), checks `access_revoked_before`, and enforces per-lineage `SessionRevoke` lookups.
  - `S09` live probes verified: refresh rotation (`200`), predecessor refresh replay (`401`) revoking the rotated successor (`401`) while preserving an independent session (`200`), and targeted logout (`200` -> immediate `401`).
  - `S06` live probes verified: wrong password (`401 invalid_credentials`), `alg=none` JWT (`401 token_not_valid`), and unauthenticated org read (`401 not_authenticated`).
  - `apps/web` P327–P329 fixes close duplicate toast feedback on `useFileGSTReturn`/`useLinkCashEvidence` and ensure `reports-client.tsx` step-up retry handlers (`handleFilingStepUpVerified` and `handlePayStepUpVerified`) render `EnrolmentRequiredPanel` on `mfa_enrolment_required` and toast skipped codes instead of hitting silent dead ends (`1,469/1,469` Vitest green).
- **Assurance Breakdown on Public Mirror:** **C-01** (`runner_default` HS256 signing root) and **H-01** (dev profile, `rpId="localhost"`, non-`Secure` cookies, unloaded breach corpora, shared MFA-less Owner) compromise the live mirror's trust perimeter.

### 3.3 GST Returns & InvoiceNow Compliance Deep Dive

- **Verified Live Strengths (P324/P325):**
  - `S13d` confirmed N-1 (filing-derived apportionment GL avoids bogus Account 1600 debit on Box 7 override to `0.00`), N-2 (`computed_boxes_snapshot` preserves `90.0000` computed baseline and review-stage `overrides`), and P325/D (consistent `"computed"` label).
  - `S14c` confirmed M-1 (`supersession_reversal` persists in `filing_declaration` across fresh `GET`).
  - `S13b`/`S13c` confirmed `1e15`/`1.00001` typed `400` bounds, `reviewed_boxes_divergent` refusal with honest remedy copy (`L-1`), and `FILED` force-recompute refusal (`400`).
  - `S13e` confirmed P325 L-3 (`400 residual_input_tax_unacknowledged` on zero-basis without flag; `200` with `residual_acknowledged: true`).
  - `S11b` confirmed M-3 (`400` on unknown root org PATCH fields `gst_dereg_date` / `gst_filing_frequency`).
- **Open Compliance Gaps:** **H-02** (F5 tax-point clock reused for InvoiceNow), **H-03** (`RS` reverse-charge bill classified `STANDARD_RATED`, BCRS deposit inflating `net_amount` to `1510.0000`, missing 2025–2031 cohorts/exclusions), and **M-02** (unbounded default coverage `rows`).

### 3.4 Docker Mirror & Cloudflare Tunnel Review (`docker/`)

Reviewed `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/z-sandbox-tests-execution_SKILL.md`, and `docker/readme_cloudflare_tunnel_config.md`:
- The compose setup is coherently engineered **for local test mirroring** (`development` settings, `next dev`, `Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` parity for 13 RLS tests, `/repo:ro` mount + `/app` baked image copy, `z-sandbox-loopback-forwarder.py`).
- Operational exposure gap remains: on the live Cloudflare Tunnel (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`), `Z_SANDBOX_CORS_ORIGINS` and `Z_SANDBOX_SESSION_HINT_DOMAIN` are active, while `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_WEBAUTHN_RP_ID`, and a private runtime `Z_SANDBOX_SECRET_KEY` are **not** applied (`C-01`, `H-01`).

---

## 4. Prior-Round Reconciliation (All 8 Requested Audit Reports)

| Report | Audited Baseline | Resolved Since Report (Verified at HEAD `aa4da32f` / Live) | Still Open at HEAD `aa4da32f` |
|---|---|---|---|
| **`2026-12-27_1.md`** | `14f68ce0` (`v1.2.103`) | **H-04** ORM threshold/bank/journal/payment retention (`PROTECT` + bidirectional drift gate P318/P324); **M-02** Vitest unhandled rejections (`1,469/1,469` exit `0`); **M-03** `psql`/PATH/`TEST_PG_PORT` portability (P318); **M-01** narrowed (11 dims + `ledgersg_app` probes + `v1.2.106` chain P319/P325); **L-01** 5 statutory CASCADE FKs moved to `RESTRICT` + 13 classified (P325). | **C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-01** (multi-rung history breadth), **M-04** (`main` unprotected), **L-03** (CSP beacon), **L-04** (demo hygiene). |
| **`2026-12-27_2.md`** | `c537517f` (`v1.2.103`) | Same closures as `2026-12-27_1.md` (ORM retention parity, Vitest stability, portability trio, parity dimensions/chain to `v1.2.106`, CASCADE classification). | Same open perimeter/regulatory/governance blockers (**C-01..C-03**, **H-01..H-03**, **M-01..M-04**, **L-03..L-04**). |
| **`2026-12-27_4.md`** | `0d4bfbee` (`v1.2.103`) | **H-04** ORM retention (`PROTECT` across all `RESTRICT` tables); **M-02** Vitest exit `0`; **M-03** portability trio; **L-03** boolean-`tv` guard (`P319`); **M-01** narrowed to `v1.2.106` + 11 dims; **L-01** CASCADE classification (`v1.2.106`). | **C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-01** (multi-rung breadth), **M-04** (`main` `protected: False`), **L-03** (CSP beacon), **L-04** (demo residue). |
| **`2026-12-28_1.md`** | `8af5a67d` (`v1.2.104`) | **H-04** `Payment.org` ORM `PROTECT` (P324); **M-01** F7 `supersession_reversal` persisted on `GET` (P324, `S14c`); **M-02** root `PATCH` unknown-field `400` (P324, `S11b`); **M-03** parity chain extended to `v1.2.106` (P325); **M-05** Vitest clean (`1,469/1,469` exit `0`). | **C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-01** (`main` governance), **M-02** (unbounded default coverage), **L-01** (`decimal-gate.ts` `"1e-999999999"` `RangeError`), **L-03** (CSP beacon), **L-04** (`pillow` / demo residue). |
| **`2026-12-28_2.md`** | `8af5a67d` (`v1.2.104`) | **M-01** populated parity drill now derives and reaches `v1.2.106` with `THE_CHAIN` complete through `apply_p325_rung.py` (P325). | **C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-02** (`main` `protected: False` + governance), **L-01** (CASCADE children / demo residue). |
| **`2026-12-28_3.md`** | `f35d952c` (`v1.2.104`) | **H-05** (F7 supersession live verification + `supersession_reversal` DB persistence) **Closed live (`S14c`)**; **M-01** parity drill chain extended to `v1.2.106`; **M-02/M-03** Vitest/portability closures stand. | **C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-04** (backend/Playwright unexecuted here), **M-05** (`main` governance), **L-03** (route/404 posture). |
| **`2026-12-28_4.md`** | `ea6b61ba` (`v1.2.104`) | **H-04** `Payment.org` ORM `PROTECT` (P324); **M-01** F7 `supersession_reversal` persisted (P324, `S14c`); **M-02** root `PATCH` unknown-field `400` (P324, `S11b`); **M-03** parity chain extended to `v1.2.106` (P325); **L-02** 5 statutory CASCADE FKs restricted + 13 classified (P325). | **C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-04** (`main` `protected: False`), **M-05** (default unbounded coverage read), **L-01** (`decimal-gate.ts` `"1e-999999999"` `RangeError`), **L-03** (CSP/demo hygiene). |
| **`2026-12-28_5.md`** | `ea6b61ba` (`v1.2.104`) | **N-1** filing-derived apportionment GL (`S13d`, P324); **N-2** `computed_boxes_snapshot` + `review_evidence` + `"computed"` label consistency (`S13d`, P324/P325); **M-1** F7 `supersession_reversal` persisted (`S14c`, P324); **M-2** typed `{"reversed","skipped"}` (P324); **M-3** root `PATCH` unknown-field `400` (`S11b`, P324); **M-4** `calendar.monthrange` fixtures (P324); **M-5** `Payment.org` `PROTECT` + drift test (P324); **M-7** parity chain to `v1.2.106` (P325); **L-1** divergence remedy copy (`S13c`, P324); **L-2** ruff path portability (P324); **L-3** `residual_acknowledged` (`S13e`, P325); **L-4** `v1.2.106` 5 RESTRICT + 13 classified (P325). | **C-01**, **C-02**, (**C-03** carried open), **H-01**, **H-02**, **H-03**, **M-6** (`main` `protected: False`), **L-5** (demo hygiene & dual documented passwords). |

**Net Reconciliation Conclusion:** Every engineering/code defect newly identified in `2026-12-28_5.md` (`N-1`, `N-2`, `M-1`–`M-5`, `M-7`, `L-1`–`L-4`) and `2026-12-28_1.md`/`_4.md` (`H-04`, `M-01`, `M-02`) has been genuinely remediated in P324–P325 and verified live/at-source. However, **none of the 8 reports is fully cleared** because the perimeter, incident, recovery, InvoiceNow statutory, and governance blockers (**C-01**, **C-02**, **C-03**, **H-01**, **H-02**, **H-03**, **M-01**, **M-02**, **L-01**) remain open.

---

## 5. Live Real-World Scenario E2E Execution Ledger (`2026-12-29`)

| ID | Scenario & Steps | Observed Result | Verdict |
|---|---|---|---|
| **S01** | Health & plain HTTP (`http://.../health/`, `https://.../health/`, `/api/v1/health/`) | All 3 return `200`; no API HSTS; `CSP-Report-Only`; `build_sha` absent; `audit_emit` (`emit_total=16`) & `breach_corpus` (`loaded=False`) public | **FAIL — H-01** |
| **S02** | Admin & DEBUG 404 (`/admin/login/`, nonexistent API path) | `/admin/login/` `200`; unknown route returns yellow `DEBUG=True` HTML (`config.urls`, `__debug__`, `http://localhost`) | **FAIL — H-01** |
| **S03** | Web SSR & headers (`http(s)://ledgersg.jesspete.shop/`, `/login/`) | Root `307`; `/login/` `200` with HSTS, CSP (`connect-src 'self' https://ledgersg-api.jesspete.shop`, `'unsafe-eval' 'unsafe-inline'`), Turbopack/HMR/next-devtools dev chunks | **FAIL — H-01** |
| **S04** | CORS preflights (`ledgersg.jesspete.shop`, `attacker.invalid`, `localhost:3000`) | Web origin reflected with `ACAC: true`; `attacker.invalid` & `localhost:3000` denied (`ACAO: None`) | **PASS** |
| **S05** | WebAuthn `POST /api/v1/auth/webauthn/passwordless/begin/` | `200` decoy options with `rpId: "localhost"` | **FAIL — H-01** |
| **S06** | Negative auth (`wrong password`, `alg=none` JWT, unauth `/organisations/`) | `401 invalid_credentials`, `401 token_not_valid`, `401 not_authenticated` | **PASS** |
| **S07** | Login (`demo@ledgersg.sg`), cookie flags & offline HMAC on own token | `200` HS256 (`exp-iat=3600s`, `tv: int`, `sid`); `refresh_token` & `session_hint` `secure=False`; **offline HMAC matched `runner_default`** | **FAIL — C-01 / H-01** |
| **S08** | Auth baseline (`/auth/me/`, `/auth/mfa/`, `/auth/sessions/`, `/organisations/`) | `email_verified=True`, `mfa={enabled: False, pending: False}`, `11` active sessions, `2` active orgs (`Demo Organisation`, `Demo Tenant Two`) | **PASS (`H-01` MFA-less)** |
| **S09** | Two-session refresh rotation, replay fence & targeted logout (`S1`/`S2`/`S3`) | `refresh=200`, `replay=401`, `S1_successor=401`, `S2_survives=200`, `S3_logout=200 -> 401` | **PASS** |
| **S10** | Tenant isolation, Demo dashboard & Demo Operating balance | Foreign org `403 unauthorized_org_access`; Demo `invoices_overdue=1, bills_overdue=0`; `Demo Operating Account` `opening=0.0000, current=1300.00` | **PASS** |
| **S11** | Synthetic org (`ZZ-AUDIT-E2E-*`), deadlines & P324 **M-3** root `PATCH` gate | Org `201`; `7` completed quarters `2025-Q1..2026-Q3`; `PATCH /{org}/` with `{gst_dereg_date, gst_filing_frequency}` returned **`400`** naming unsupported fields | **PASS (M-3 Closed)** |
| **S12** | `ErrorDetail` flattening & `>S$1,000` supplier address gate | Negative `unit_price` `400` (`ErrorDetail(` absent); `>S$1k` approve `400` before address `PATCH`, `200` after | **PASS** |
| **S13** | P323/P324 bounds, divergence `L-1` copy, **N-1/N-2** Box 7 override (`90.00 -> 0.00`) & **P325 L-3** | `1e15 -> 400`, `1.00001 -> 400`; divergent file `400 reviewed_boxes_divergent` with honest remedy copy; Box 7=`0.00` filed `0.00` with `skip_reason: no_apportioned_figure` (1600 not debited), `snapshot_source: computed_boxes_snapshot`, `computed_snap_box7: 90.0000`, review+file `overrides` recorded; Q2 zero-basis unacked `400 residual_input_tax_unacknowledged` -> acked `200` | **PASS (N-1, N-2, L-1, L-3 Closed)** |
| **S14** | P324 **M-1** F7 supersession reversal & fresh `GET` persistence | Plain Q3 `FILED` (`posted: True`) -> `request-f7` `201` -> F7 `file` `200` -> `POST` and fresh `GET` both return identical `supersession_reversal` (`posted: True`, `entry_id: 8202a05a-...`) | **PASS (M-1 Closed)** |
| **S15** | InvoiceNow coverage pagination & `RS` / BCRS classification | `?limit=2&offset=0` `200` (`count: 5`, relative `next`); unbounded `GET` omits `pagination`; `BILL-00002` (`IMPORTED_SERVICE + RS`) classified `STANDARD_RATED`; `INV-00001` `net_amount: 1510.0000` | **FAIL — H-03 / M-02** |
| **S16** | Invoice PDF generation | `200`, `16,819` bytes, valid `%PDF-` header | **PASS** |
| **S17** | Soft-delete cleanup, inactive guard, default org restore & logout | `DELETE /{org}/` `204`; post-delete write `403 organisation_inactive`; `set-default-org` `200`; `logout` `200` | **PASS** |

---

## 6. Verification Ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| **Repo Identity & Recent Diffs** | `git clone`, `rev-parse`, `git log ea6b61ba..HEAD` | HEAD `aa4da32f` (latest code `0461d10b` P329); schema `v1.2.106` (`14,180` lines, `786,396` bytes, SHA-256 `a3e33a3d...`) | **Verified** |
| **Schema Static Invariants** | Python scan over `database_schema.sql` | `ON_ERROR_STOP` `@69`; `CREATE ROLE @5161 < GRANT @5200`; `10/10` `chk_event_log_action` blocks (`0` concat); `48` `SECURITY DEFINER` refs; top/EOF banners `v1.2.106` | **Verified** |
| **ORM-vs-DDL & Parity Chain** | Python model scan + `populated_upgrade_parity.py` + `production.py` read | All `RESTRICT` models use `PROTECT`; child models (`InvoiceLine`/`JournalLine`/`PaymentAllocation`) use `CASCADE`; `THE_CHAIN` ends at `apply_p325_rung.py`; `production.py` omits `ZGV2LW9ubHk` | **Verified** |
| **Frontend Gates (`apps/web`)** | `npm ci`, `npm audit --audit-level=high`, `npm run typecheck`, `npm run lint`, `npx vitest run`, `npm run build:server` | `0` vulnerabilities; `tsc` `0`; `eslint` `0`; Vitest **`180/180` files, `1,469/1,469` tests, exit `0`** (`act(...)` warnings in 3 files); standalone Next.js 16.4.6 build `0` | **Verified** |
| **Decimal Gate Boundary (`L-01`)** | `npx tsx` on `src/lib/decimal-gate.ts` | `"0.0000001e0"` -> `{ dp: 7, int: 0 }`; **`"1e-999999999"` & `"0e999999999"` throw `RangeError`** | **Verified** |
| **GitHub Branch Protection** | `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` | `200 {'name': 'main', 'protected': False}` | **Verified** |
| **Restore Runbook (`C-03`)** | Full line-by-line read of `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` | Pre-rename replay, `sed` double-suffix, drop-before-cutover, `ON_ERROR_STOP` conflict, container-local `/backup` | **Verified** (consequence **Reasoned**) |
| **Live Public E2E (`S01`–`S17`)** | Unauthenticated & authenticated `urllib` scenarios + clean teardown | Proved `C-01`, `H-01`, `H-03`, `M-02` open AND P324/P325 `N-1`, `N-2`, `M-1`, `M-3`, `L-1`, `L-3` closed live | **Verified** |
| **Backend `pytest` / PG 17 / Playwright** | Not executed locally | Sandbox runs Python `3.11.2` (`>=3.12`), PG `15.19` (`>=16/17`), no Docker/Chromium (`5,386` pytest / `86` E2E remain `Project-reported`) | **Unverifiable** |

---

## 7. Risk-Ordered Remediation Plan & Pre-Mortem

### 7.1 Pre-Mortem (Top Failure Modes)
1. **Public Signing Root / Historical Credential Reuse (`C-01`, `C-02`, `H-01`):** Highest immediate risk — a repo-published key signs 1-hour JWTs on a publicly reachable dev server with an MFA-less shared Owner and unrevoked historical credentials.
2. **Recovery Data Loss (`C-03`):** Executing `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` during an incident risks mutating/dropping live databases before failing on `test_ledgersg_dev_restore_restore`.
3. **InvoiceNow Statutory Misstatement (`H-02`, `H-03`, `M-02`):** Reusing F5 tax points, lacking phased cohorts/exclusions, counting `RS` reverse-charge bills as `STANDARD_RATED`, and inflating `net_amount` with BCRS deposits corrupt compliance positions; unbounded default reads risk latency/OOM at scale.
4. **Client UI Crash on Extreme Numeric Input (`L-01`):** Entering `"1e-999999999"` or `"0e999999999"` in decimal-gated dialogs throws an uncaught `RangeError`.

### 7.2 Sequenced Remediation Roadmap

| Priority | Action | Closes | Acceptance Criteria |
|---|---|---|---|
| **P0-1** | Gate/withdraw public hostnames (`Cloudflare Access`); revoke Docker Hub PAT & affected session lineages; rotate demo password; inspect registry images & audit logs; scrub history. | **C-02** | Access challenge active; signed revocation & purge record; image layers clean. |
| **P0-2** | Remove `runner_default` fallback (`run_z_sandbox_tests.sh:73`); bind `SIMPLE_JWT["SIGNING_KEY"]` in `development.py`; inject runtime-only secrets; rotate JWT/AP/MFA/recovery keys & sessions; denylist dev Fernet/pepper literals in `production.py` `E097`/`E098`/`E100`. | **C-01** | Fresh own-token offline HMAC matches `0` published candidates; `E097`/`E098`/`E100` reject dev literals. |
| **P0-3** | Rewrite `z_sandbox_db_backup_RESTORE_RUNBOOK.md` (delete `:24-26` replay, fix `sed` order or use explicit fresh DBs, remove `ON_ERROR_STOP` contradiction, add assertive catalog/data/app-role gates, store encrypted backups off-host) and rehearse off-host. | **C-03** | Clean-cluster rehearsal passes with live originals untouched until verified cutover. |
| **P0-4** | Cut over public deployment to `config.settings.production` + `npm run build:server`, disable `/admin/` & `DEBUG`, enforce HTTPS/HSTS/`Secure` cookies/CSP/CORS, set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, public `WEBAUTHN_RP_ID`/`_ORIGIN`, load breach corpora, enforce named MFA accounts. | **H-01** | Negative production probes dark; `rpId` matches public host; `build_sha` present; real passkey/TOTP ceremony passes. |
| **P1-1** | Implement dedicated direction-aware `coverage_transaction_date`, effective-dated 2025–2031 mandate cohorts, `RS`/entity exclusion taxonomy, `UNKNOWN_REVIEW_REQUIRED`, BCRS `net_amount` exclusion, and SQL-level default pagination bounds. | **H-02**, **H-03**, **M-02** | `IMPORTED_SERVICE + RS` excluded; `INV-00001` `net_amount` excludes BCRS; cross-period early-payment tests pass; default coverage read bounded. |
| **P2-1** | Enable `main` branch protection, required checks, CODEOWNERS, and append-only audit governance; bound exponent magnitude in `decimal-gate.ts`; align child ORM `org` FKs to `PROTECT`; resolve CSP Insights beacon & Vitest `act(...)` warnings. | **M-01**, **L-01..L-04** | `gh api` confirms `protected: true`; `"1e-999999999"` & `"0e999999999"` return `null`/refused without `RangeError`. |

---

## 8. Operator Verification Commands (Unverifiable-Here Scope)

Run on an isolated host with Python `>=3.12`, PostgreSQL `17`, Docker, Chromium, and authenticated `gh`:
```bash
# 1. Backend full suite, lint, types & dependency audit
cd apps/backend && pytest --reuse-db --no-migrations && ruff check . && mypy . && pip-audit

# 2. Fresh PG17 load + populated parity drill (v1.2.106) + RLS smoke
psql "postgresql://ledgersg:ledgersg_secret_to_change@127.0.0.1:5432/app_fresh" -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql
PGPASSWORD=ledgersg_secret_to_change PGPORT=5432 python3 scripts/populated_upgrade_parity.py
python3 scripts/rls_smoke.py

# 3. Full Playwright E2E (86 specs) inside z-sandbox mirror
bash docker/run_z_sandbox_tests.sh
```
