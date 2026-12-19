# LedgerSG — Independent Code Review, Schema / Migration / MFA / GST / InvoiceNow Audit, Prior-Round Reconciliation and Executed Live E2E

| Field | Value |
|---|---|
| **Report ID** | **LSG23 / 2026-12-19_8** |
| **Mode** | **Mode C — independent audit/review with executed live API scenarios.** No LedgerSG application source, schema, test, setting, shared MFA device, or canonical accounting record was modified. This report is the only intended tracked addition. |
| **Audited repository** | `https://github.com/nordeim/ledgersg.git`, freshly cloned, `main` @ **`ee164b29832c660e324eb27a2cdfc314b9f2877e`** |
| **Live API build** | **`82f5c378`**, returned by `GET https://ledgersg-api.jesspete.shop/health/` |
| **Source/live rule** | Source findings are pinned to `ee164b29`; live observations are pinned to `82f5c378`. The live build is not assumed to contain the two later commits, and source-only remediations are not called live fixes without a live probe. |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.87**, 12,679 lines as returned by the file reader; header and footer both identify v1.2.87 |
| **Public targets** | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| **Prior reports reconciled** | `Independent_Code_Review_Audit_Report_2026-12-19_{1,2,3,4,5,6,7}.md` |
| **Release decision** | **NO-GO for real credentials, customer data, statutory books, production filing, production upgrades, or InvoiceNow compliance reliance. Synthetic-demo use only behind external access containment and non-public key material.** |
| **Schema decision** | **HOLD existing-volume upgrades.** The newest DDL contains useful additive backstops, but this round did not execute a fresh PostgreSQL 16/17 load. The migration/apply path has a **Critical** correctness/provenance failure and must not be used to promote a populated database. |

> Engineering review, not legal advice, IRAS certification, an accredited InvoiceNow assessment, or a penetration test. **Verified** means directly executed or observed in this round. **Reasoned** means a source-backed inference whose exact runtime branch was not executed. **Assumed** identifies an explicit premise. **Unverifiable** means the environment did not establish the result. No password, JWT, refresh token, cookie value, TOTP seed, recovery code, encryption key, or signing-key value is reproduced here.

---

## 0. Executive summary

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **2** | LSG23-C01, LSG23-C02 |
| **High** | **5** | LSG23-H01 through LSG23-H05 |
| **Medium** | **6** | LSG23-M01 through LSG23-M06 |
| **Low** | **3** | LSG23-L01 through LSG23-L03 |
| **Informational** | **3** | LSG23-I01 through LSG23-I03 |
| **Total** | **19** | Deduplicated by root cause; deployment, application, migration, and assurance issues are distinguished. |

### 0.2 Decision in one page

1. **The public mirror remains unsafe for real use.** A freshly issued live access token’s HS256 signature matched the repository-published runner fallback key. Plain HTTP returned health content, an unknown API route returned Django DEBUG HTML, `/admin/login/` returned 200, the refresh and hint cookies lacked `Secure`, and the shared Owner reported MFA disabled. These are current live observations, not inherited allegations.
2. **The migration remediation is not safe to ship.** P243 now refuses the correct post-P243 census from a v1.2.81 baseline because it expects the final 48/157 census immediately. The shared stamper still writes the schema file’s current version rather than the rung just applied; P249 can therefore stamp v1.2.87 after applying only v1.2.85. Its parity-probe failure and stamp failure paths are also non-fatal. The older interrupted-pair/false-current class remains open in a new form.
3. **InvoiceNow has real progress but remains statistically and operationally unreliable.** F5 compute now materialises rows and the live scenario produced three rows with `missing_source_rows=0`. However, all three deadlines were the document/payment date rather than the statutory filing-based deadline; zero-rated and out-of-scope invoices both became `EXEMPT`; a timestamp without evidence became `SUBMITTED`; AP credential fields were silently discarded; and a malformed return UUID still produced HTTP 500.
4. **Authentication/session remediation is materially better.** The retained rotated refresh token from a logged-out lineage returned 401, its access token returned 401, and a distinct session remained valid. The link-cash negative route returned a typed 404 rather than the old 500. The account-unlock critical-audit flag and the settlement race-fallback fingerprint are now propagated at source.
5. **Schema and settlement hardening are real but incomplete.** P258 adds org-composite evidence foreign keys, and the settlement position now caps payment/bank evidence at the allocation amount. It still does not establish void status, direction, or a journal cash leg before using `CASH_RECONCILED`.
6. **The previous seven reports are not all resolved.** High-confidence closures include the refresh RLS fence, link-cash UUID/return scoping, calendar-anniversary F7 window, idempotency race fingerprint, critical unlock audit, MTD/YTD/OVERDUE/credit-note parity, and composite tenant evidence keys. Public key/runtime risk, migration provenance, InvoiceNow correctness, AP configuration, evidence semantics, and several cash/completeness boundaries remain open or partial.

### 0.3 Immediate actions

1. **Contain and rotate first:** gate or withdraw both public hostnames; rotate the JWT signing key to non-public high-entropy material; reject every published candidate; revoke all sessions; rotate development envelope/recovery secrets; replace the shared Owner with named MFA-backed identities.
2. **Stop existing-volume upgrades:** preserve restorable backups and actual catalogs/history. Do not reset populated volumes or re-stamp versions to force a pass. Replace the apply family with immutable, individually versioned, prerequisite-checked, transactional migrations and verify both targets independently.
3. **Stop statutory reliance on InvoiceNow:** correct filing-based deadlines, derive scope/classification from authoritative tax-code and exclusion semantics, separate declared/transmitted/acknowledged evidence, validate every UUID at the HTTP boundary, and provide a secure AP onboarding path.
4. **Reconcile cash and turnover honestly:** reject void/wrong-direction evidence, prove journal cash legs, and use the dedicated taxable-turnover rules rather than a generic trailing sales total. Never turn a dashboard exception into zero revenue and a `SAFE` threshold.
5. **Re-run release evidence on a frozen artifact:** fresh and held-volume PG16/17, interrupted and resumed migrations, app-role HTTP tests, two-connection races, full backend/frontend/browser suites, real MFA ceremonies, and accredited AP/C5 sandbox evidence.

---

## 1. Scope, architecture and method

### 1.1 Architecture and trust boundaries assessed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines org-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS. Access tokens are held in browser memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders and session/scope-bound step-up. GST F5/F7/F8 is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are separate external states.

The public pair is the four-service development mirror behind Cloudflare Tunnel: PostgreSQL, Redis, Django and Next development serving. The decisive boundaries are:

1. **HS256 key custody:** disclosure can become token-minting capability; RLS and MFA do not repair it.
2. **Migration provenance:** object counts and a current version label do not prove that every rung, function and constraint exists.
3. **Pre-auth RLS context:** login/refresh paths must establish the verified user GUC before reading user-scoped rows.
4. **Statutory evidence:** local `FILED`, an operator timestamp, B2B delivery, IRAS acknowledgement and C5 activation are different facts.
5. **Tax semantics:** document amount alone cannot distinguish standard-rated, zero-rated, exempt, out-of-scope, reverse-charge and excluded transactions.
6. **Cash evidence:** an org-valid foreign key is not proof of cleared, non-void, correctly directed cash.

### 1.2 Documents and skills

Reviewed the requested `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, all five named Docker documents/runner files, `skills/skills-catalog.md`, and all seven prior reports. Large historical documents were reviewed by architecture, deployment, schema-rung, MFA, GST, InvoiceNow and finding-bearing sections; this was **not** represented as a line-by-line read of every historical addendum.

Applied the repository’s `code-review-and-audit` severity/evidence discipline and `webapp-testing-journey` expected-versus-observed approach. The orchestration scanner was not represented as run. Live tests used direct HTTP and a browser harness; source review used exact files, call-site searches and Git history.

### 1.3 Primary regulatory anchors

- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement): submission scope, exclusions, transaction dates and filing-based deadlines.
- [IRAS — Do I need to register for GST?](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/do-i-need-to-register-for-gst): taxable-turnover definition and retrospective/prospective tests.
- [IRAS — Correcting Errors Made in GST Return (F7)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)): five-year calendar boundary and correction rules.

The current IRAS InvoiceNow page describes phased dates, including voluntary-registration cohorts from 2025/2026 and later existing-business/compulsory-registration cohorts through 2031. An unqualified “every GST organisation is obligated now” interpretation is therefore incorrect.

---

## 2. Critical findings

### LSG23-C01 — A live access token still validates against the repository-published runner signing key

- **Location:** `docker/run_z_sandbox_tests.sh:50-65`; `apps/backend/config/settings/base.py` SimpleJWT signing-key chain; live API build `82f5c378`.
- **Description:** The public mirror accepts HS256 tokens signed with a key candidate published in the repository’s runner configuration.
- **Evidence:** After normal demo login, this review recomputed HMAC-SHA256 over only its own access token. The signature matched the extracted **runner-fallback** candidate. Only the boolean result is recorded; no token or key value is retained here. **Verified live.**
- **Impact:** A source reader with the required user/session claims may be able to mint accepted tokens, subject to user state, membership, token epoch, lineage and step-up checks. This threatens every tenant and all accounting evidence on the mirror.
- **Severity:** **Critical** for any reachable deployment, even a nominal demo, because the credential is public and the service is internet-accessible.
- **Recommended fix:** Gate the hostnames first; inject non-public high-entropy key material from a secret manager; refuse all repository-published candidates in every profile; revoke all sessions; repeat the own-token non-match check. Rotate MFA/AP envelope and recovery secrets independently.
- **Confidence:** **Verified.**

### LSG23-C02 — The apply/stamp path can still stop halfway or mark an incomplete database current

- **Location:** `scripts/apply_p243_rung.py:121-194`; `scripts/_stamp_schema_rung.py:31-34,55-93,96-136`; `scripts/apply_p249_rung.py:136-170`.
- **Description:** Four source-level defects preserve the prior migration-critical class:
  1. P243 applies only the v1.2.82 riders and then requires census **48/157** (`apply_p243_rung.py:159`). A v1.2.81 baseline starts at 45/150 and P243 intentionally adds no table/policy, so the correct immediate result is 45/150, not 48/157. The script exits on that result and the outer loop never reaches the second target.
  2. `_stamp_schema_rung.py` derives the stamp from the **current schema header** (v1.2.87), not the migration being applied. Applying P249/v1.2.85 can therefore write v1.2.87 without the P251/P253 objects.
  3. The ordered-history gate checks only the numerically latest existing version. It does not require the complete prerequisite set or per-rung checksums.
  4. P249 skips parity enforcement when its function-definition probe fails or returns empty, and a failed ledger stamp is printed as a warning before the script prints `done` and exits successfully.
- **Evidence:** Direct control-flow and constant inspection. P259 changed the P243 assertion from its era value to the live final census; this fixes re-runs on an already-current database but breaks the documented baseline-upgrade shape. **Verified at source; exact database outcome Reasoned from the deterministic census rules.**
- **Impact:** One database can be left changed while its twin is untouched; a later database can carry a current version label while missing token, session-revocation or TOTP columns. Version/count checks can report green over an incompatible schema.
- **Severity:** **Critical** — production upgrade/data-integrity risk.
- **Recommended fix:** Use immutable per-rung migrations with declared prerequisites and per-rung versions/checksums; apply DDL, catalog postconditions and history in one transaction per target; stamp the rung applied, never the repository tip; fail on every probe/stamp error; test a populated .81 pair, interruption after each statement, retry and resume, and fresh-vs-upgraded normalized catalogs/functions/grants.
- **Confidence:** **Verified at source / Reasoned runtime impact.** No PG16/17 migration was executed in this environment.

---

## 3. High findings

### LSG23-H01 — Public development serving, DEBUG/admin exposure, plaintext HTTP and non-Secure cookies persist

- **Location:** Public web/API; `docker/docker-compose-z-dev-sandbox.yml`; `apps/backend/config/settings/development.py:21-37`; refresh-cookie response behavior.
- **Evidence:** Live `http://…/health/` returned **200 healthy** rather than an HTTPS redirect; an unknown API route returned **404 HTML DEBUG**; `/admin/login/` returned **200 HTML**; the refresh cookie was HttpOnly/Lax but not Secure and the hint cookie was Lax but not Secure; the shared account’s MFA read returned `enabled:false`; public web HTML contained Next development/Turbopack paths. **Verified live.**
- **Impact:** Cleartext credential/session exposure on hostile networks, route/source disclosure, unnecessary administrative attack surface, and no meaningful individual attribution for the shared Owner.
- **Recommended fix:** Cloudflare Access or withdrawal; production Django/Next serving; `DEBUG=False`; typed JSON errors; no public admin/debug-toolbar; HTTPS-only ingress and HSTS on both hosts; Secure cookies; named MFA-backed users and user-effective notifications.
- **Confidence:** **Verified.**

### LSG23-H02 — InvoiceNow deadlines still use document/payment dates before filing and are not rebuilt at filing

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:70-98,223-245`; `apps/backend/apps/gst/services/return_service.py:1561-1584`; `API_CLI_Usage_Guide.md:406-414`.
- **Description:** `_coverage_deadline` uses `min(filed_at, filing_due_date)` only after filing. Before filing it still uses `min(document.due_date, filing_due_date)`; manual declarations substitute `document_date`. IRAS defines the deadline as the earlier of the actual GST return filing date and the return filing due date. A customer payment term is not an arm of that rule. The only production builder caller is F5 compute; there is no filing-time caller to materialise the claimed post-filing correction.
- **Evidence:** In the live synthetic Q4 return (filing due **2027-01-31**), three approved documents due **2026-10-01** produced three coverage deadlines of **2026-10-01**. A manual declaration also stored **2026-10-01**. **Verified live and at source.**
- **Impact:** Documents can be marked overdue months before the statutory deadline. Early filing does not reliably tighten existing rows, undermining exception queues and compliance claims.
- **Recommended fix:** Before actual filing, use the filing due date as the outer deadline; after evidenced filing, use the earlier of actual filing date and due date. Rebuild in the same transaction as filing and preserve the historical basis. Test early/on-time/late/unfiled/amended returns and null payment terms.
- **Confidence:** **Verified.**

### LSG23-H03 — Zero-rated and out-of-scope invoices are both persisted as `EXEMPT`

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:113-165,179-245`; tax-code seeds in `apps/backend/database_schema.sql` around 4352-4388 and 4575-4584.
- **Description:** For a zero-rate line, the loop never sets `gst_charged_any` unless rate > 0 and never clears `exempt_all`, so ZR becomes `EXEMPT`. OS also becomes `EXEMPT`. Mixed zero/exempt documents collapse similarly. The builder has no authoritative exclusion decision for out-of-scope, reverse-charge, exempt-financial-service or OVR cases.
- **Evidence:** Live approved ZR and OS invoices each had S$100 net/S$0 GST. After F5 compute, both ledger rows were **`EXEMPT`**; the SR control was `STANDARD_RATED`. **Verified live.** IRAS separately names standard-rated, zero-rated and exempt submission data and excludes transactions outside the stated scope.
- **Impact:** Required zero-rated data is misclassified; out-of-scope data can be presented as required exempt data; downstream counts and submissions can be wrong in both directions.
- **Recommended fix:** Dispatch on stable tax-code codes/IDs and line-level F5 mappings, not amount/rate inference. Define mixed-document behavior and explicit exclusion grounds. Add ZR, ES, OS, RC, OVR, mixed, credit/debit-note and purchase-side golden fixtures.
- **Confidence:** **Verified.**

### LSG23-H04 — AP onboarding fields are still accepted as a silent no-op

- **Location:** `apps/backend/apps/peppol/serializers.py:8-16`; `apps/backend/apps/peppol/views.py:175-233`; `apps/backend/apps/peppol/models.py` configuration property.
- **Description:** `PeppolSettingsSerializer` declares no API key, API URL, client ID or legal-entity ID fields. Plain DRF serializer behavior drops the undeclared keys. No alternate non-test API writer was found in the call-site scan.
- **Evidence:** Live PATCH with dummy AP URL/key/legal-entity values returned **200**, `updated_fields: []`, and `is_configured: false`. **Verified live.**
- **Impact:** A tenant cannot complete Storecove onboarding through the documented settings API/UI, so the transmission path cannot become operational from tenant-facing configuration.
- **Recommended fix:** Add a manager-only, write-only, strictly validated AP onboarding serializer; seal secrets at rest; never return the key; allow only approved HTTPS AP hosts; require a numeric legalEntityId for Storecove; test create/rotate/read-back-redacted flows and audit without secret payloads.
- **Confidence:** **Verified.**

### LSG23-H05 — A timestamp without evidence is still reported as `SUBMITTED`

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:369-378,417-458`.
- **Description:** `_row_status` returns `SUBMITTED` when `evidence_ref` **or** `submitted_at` is present. The manual path does not require an evidence reference or acknowledgement.
- **Evidence:** A synthetic declaration with `submitted_at` but no evidence returned 201; the following GET showed **`submission_status: SUBMITTED`** and **`evidence_ref: null`**. **Verified live.**
- **Impact:** Self-declared intent can look like completed statutory submission, weakening the coverage totals and audit trail.
- **Recommended fix:** Model `DECLARED`, `DISPATCHED`, `DELIVERED_B2B`, `SUBMITTED_IRAS`, `ACKNOWLEDGED`, `REJECTED` and `EXCLUDED` separately. Require immutable evidence for submitted/acknowledged states and never infer IRAS submission from a timestamp alone.
- **Confidence:** **Verified.**

---

## 4. Medium findings

### LSG23-M01 — Malformed `return_id` still produces HTTP 500

- **Location:** `apps/backend/apps/peppol/views.py:426-445`.
- **Evidence:** `GET …/invoice-now-coverage/?return_id=not-a-uuid` returned **500 `internal_error`** on live build `82f5c378`. The raw value reaches the UUID ORM filter without typed parsing. In contrast, invalid date, invalid channel and out-of-period declaration probes returned the correct typed 400s.
- **Impact:** Malformed client input bypasses the standard error contract and creates avoidable production noise.
- **Recommended fix:** Parse with the shared UUID query-param helper and return a typed 400; add GET and POST routed tests for malformed, unknown and cross-org IDs.
- **Confidence:** **Verified.**

### LSG23-M02 — Coverage is built without an organisation applicability/cohort decision

- **Location:** `apps/backend/apps/gst/services/return_service.py:1561-1584`; `apps/backend/apps/peppol/services/coverage_service.py:168-255`.
- **Description:** Every F5 compute invokes the builder. No implementation-date, voluntary/compulsory cohort, overseas-entity, reverse-charge-only, GST-group or exclusion decision gates materialisation.
- **Evidence:** Source call graph plus current IRAS phased guidance. **Verified at source; impact Reasoned.**
- **Impact:** Organisations not yet obligated can receive misleading pending/overdue positions, while special-regime exclusions are not represented as a first-class decision.
- **Recommended fix:** Store an evidence-backed applicability decision and implementation date per organisation, version the IRAS rule set, and return `NOT_APPLICABLE`/`NOT_YET_REQUIRED` separately from `PENDING` and `EXCLUDED`.
- **Confidence:** **Reasoned.**

### LSG23-M03 — The completeness/staleness check is one-sided and the builder is unbounded

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:179-245,258-281`; `apps/backend/apps/peppol/views.py:334-363`.
- **Description:** `missing_source_rows` compares only source `document_ref` values with stored refs. It does not detect orphaned rows after void/date/status changes, changed tax/amount/deadline values, duplicate counterparty references, or stale evidence. The builder loads all delivered transmissions for the organisation and performs per-document row/evidence/line work in one transaction.
- **Evidence:** Direct query and loop inspection. **Verified at source; scale impact Reasoned.**
- **Impact:** A stale or over-complete ledger can read `missing_source_rows=0`; large organisations can incur long transactions and high memory/query counts.
- **Recommended fix:** Reconcile an expected stable-ID set both ways; include source checksum/version and last successful refresh; detect extras and changed rows; batch transmissions by relevant document IDs and bulk upsert; test voids, moved periods, duplicate supplier references and >100k-document periods.
- **Confidence:** **Reasoned.**

### LSG23-M04 — Settlement cash state still does not prove valid cash movement

- **Location:** `apps/backend/apps/gst/services/return_service.py:4544-4695,4776-4868`; composite FKs at `apps/backend/database_schema.sql:10094-10138`.
- **Description:** Org-composite keys and `min(allocation, evidence)` are valuable fixes. The linker still does not reject voided payments, validate payment type/direction, or apply equivalent bank-transaction currency/state/direction checks. The journal branch contributes the full allocation without measuring a matching cash leg.
- **Evidence:** The service fetches only org/id evidence; the position reads `Payment.amount`/`BankTransaction.amount`; `CASH_RECONCILED` depends on the resulting sum. **Verified at source; financial impact Reasoned.**
- **Impact:** Void, reversed, wrong-direction or merely asserted journal evidence can still support a reconciled badge.
- **Recommended fix:** Require posted, non-void, same-currency, correctly directed evidence; account for reversals/refunds; prove journal cash/GST legs; otherwise retain `LINKED_UNVERIFIED`, not `CASH_RECONCILED`.
- **Confidence:** **Reasoned.**

### LSG23-M05 — Dashboard threshold status is not the IRAS taxable-turnover determination

- **Location:** `apps/backend/apps/reporting/services/dashboard_service.py:430-474`.
- **Description:** The query sums all sales invoices/debit notes over a trailing `today-365 … today` interval and subtracts credit notes. It does not restrict the amount to taxable supplies or implement the calendar-year retrospective test and evidence-backed prospective forecast.
- **Evidence:** Source filters versus current IRAS guidance, which includes standard/zero-rated supplies and excludes exempt, out-of-scope and capital-asset sales.
- **Impact:** Exempt/out-of-scope-heavy businesses can be over-warned; users may confuse a rolling sales indicator with a statutory registration conclusion.
- **Recommended fix:** Use the dedicated turnover monitor for statutory indicators; label this metric as a non-statutory rolling sales trend; test calendar boundaries, leap years, exempt/out-of-scope/capital sales and prospective evidence.
- **Confidence:** **Reasoned.**

### LSG23-M06 — Dashboard exceptions become zero figures and a `SAFE` compliance state

- **Location:** `apps/backend/apps/reporting/services/dashboard_service.py:184-213`.
- **Description:** A broad exception around dashboard computation returns `_get_empty_dashboard()`, including zero revenue, zero GST and `gst_threshold_status: SAFE`.
- **Evidence:** Direct control flow. **Verified at source; failure impact Reasoned.**
- **Impact:** A database/query defect can be indistinguishable from a healthy nil position and suppress an actionable warning.
- **Recommended fix:** Return an explicit unavailable/error state with correlation ID and retry affordance; preserve partial data only with per-metric status; never convert computation failure to `SAFE`.
- **Confidence:** **Reasoned.**

---

## 5. Low findings

### LSG23-L01 — Step-up retains a different replay/skew availability rule from login

- **Location:** `apps/backend/apps/core/services/mfa_service.py:301-341,435-501,876-925,957-1030`.
- **Description:** Login calls `_replay_refused`, including the P253 skipped-window exception. Step-up still pre-checks `matched <= last_used_counter` before `_record_success`, so the same skipped current window can be rejected at step-up. A second consecutive future jump also only stamps when `skipped_window_start is None`.
- **Impact:** Legitimate users can pass login and then fail a sensitive action until the next window. This is an availability issue, not an observed bypass.
- **Recommended fix:** Share one verification/replay policy across enrollment, login and step-up while preserving single-use semantics; add controlled-clock adjacent-window and repeated-journey tests.
- **Confidence:** **Verified at source / Reasoned user impact.**

### LSG23-L02 — Current operator documentation overstates several closures

- **Location:** `API_CLI_Usage_Guide.md:391-402,406-443`; migration and coverage comments named above.
- **Description:** The guide says filed rows re-materialise on F5 compute, one tolerance policy governs every TOTP arm, and migration assurance compares routine definitions before stamping. The implementation lacks the filing-time caller, retains a distinct step-up pre-check, and skips parity on probe failure.
- **Impact:** Operators and maintainers may rely on behavior that does not exist.
- **Recommended fix:** Mark these rows partial until executable acceptance tests pass; keep dated history separate from the current contract.
- **Confidence:** **Verified.**

### LSG23-L03 — Organisation list still has no active-status filter

- **Location:** `apps/backend/apps/core/views/organisations.py:92-104`.
- **Description:** The list filters only membership and does not exclude `is_active=False`.
- **Impact:** Deactivated audit/test organisations remain mixed with active organisations unless the client filters them. This can confuse default-org selection and inflate roster counts.
- **Recommended fix:** Default to active organisations and add an explicit manager-only `include_inactive=true` option, or document and test the current management contract.
- **Confidence:** **Verified at source; live presentation not separately measured.**

---

## 6. Informational findings and positive controls

### LSG23-I01 — Several prior high-risk defects have credible closure evidence

- **Refresh lineage fence:** retained rotated refresh after logout returned **401**, target access returned **401**, and a distinct session returned **200**. **Verified live.**
- **Link-cash route:** a well-formed negative call returned typed **404 `not_found`**, not the former 500. **Verified live.**
- **Coverage validation:** invalid date/channel/out-of-period returned typed 400 codes. **Verified live.**
- **F5 materialisation:** F5 compute returned 200 and the coverage read reported `missing_source_rows=0` with three expected source rows. **Verified live.** This does not make their contents correct.
- **F7 calendar rule:** `_f7_correction_window_close` uses calendar anniversary with leap-day normalisation and is shared by amend/request. **Verified at source.**
- **Other source closures:** race-fallback fingerprint comparison, account-unlock `critical=True` propagation, P258 org-composite evidence FKs, and MTD/YTD/OVERDUE/credit-note parity.

### LSG23-I02 — External statutory boundaries remain explicit requirements

No real myTax submission, accredited AP transmission, IRAS/C5 acknowledgement, SG Peppol Directory activation, real mailbox notification, WebAuthn ceremony or independent operator attestation was performed. `FILED` remains local evidence. `activation.c5_activation_verified` is hard-coded false in the coverage read, which is honest but not an integration certification.

### LSG23-I03 — This round does not certify fresh schema load, full tests or interactive browser behavior

The environment had Python 3.11.2, no `psql`, no Docker and no PostgreSQL 16/17 server. Frontend dependency installation and Chromium download initially succeeded, but the subsequent browser command timed out and later typecheck/lint commands also timed out without usable results. No Vitest, TypeScript, ESLint, npm-audit, backend pytest, Ruff, mypy, RLS-smoke or production-build pass is claimed. Project-authored P262 records are secondary evidence, not this review’s execution.

---

## 7. Recent schema and migration review

### 7.1 What was inspected

- Header/footer and fail-closed PostgreSQL 16+ guard in `database_schema.sql`.
- Git history through HEAD and recent schema patch sizes: P258 **+47**, P259 **+6/-1**, P260 **+62/-76** lines.
- P243 journal/UEN/token/settlement riders; P251 session revocation; P253 TOTP skipped-window state.
- P258 org-composite settlement evidence FK block at SQL 10094-10138.
- P249/P258/P260 extraction guards and `audit.append_event` companion logic.
- Current migration apply/stamp control flow and its postconditions.

### 7.2 Positive source observations

- The schema starts with `\set ON_ERROR_STOP on` and rejects PostgreSQL <16.
- The P258 block adds parent `(org_id,id)` uniqueness and three org-composite evidence FKs, addressing the prior direct-SQL cross-tenant linkage class.
- `core.session_revoke` has user-scoped ENABLE/FORCE RLS policies and no DELETE grant.
- `core.totp_device.skipped_window_start` is additive and nullable.
- The extraction guard now rejects foreign rung headers before database access; P249 includes the audit-function replacement in its rung pair.

### 7.3 Regression conclusion

**No fresh-load no-regression certification is issued.** Static source shows meaningful additions, but P260 relocations and the P258 constraint swap require execution on PG16/17 with catalog and behavioral comparisons. The live health endpoint cannot attest the database catalog. The supported upgrade path is affirmatively **not safe** because of LSG23-C02.

The schema file also intentionally drops/recreates domain schemas at SQL 92-106. It is a fresh-install artifact, not an in-place migration. Never run it against a populated production database as an upgrade shortcut.

---

## 8. Prior seven-report reconciliation

Statuses: **Closed** = current source and/or executed evidence supports the named narrow closure; **Partial** = substantive work landed but a material root-cause residual remains; **Open** = current evidence supports the concern; **Unverified** = not independently established, neither a pass nor a reaffirmed defect.

| # | Deduplicated prior finding family | Current status | Current evidence |
|---:|---|---|---|
| R01 | Published JWT signing key | **Open — C01** | Fresh own-token HMAC match on live `82f5c378`. |
| R02 | Dev serving/DEBUG/admin/HTTP/cookies | **Open — H01** | Direct live responses and cookie attributes. |
| R03 | Shared deterministic Owner, MFA off | **Open — H01** | Login and MFA read verified; no shared MFA mutation attempted. |
| R04 | Dev MFA/AP envelope secrets | **Open at source** | Fixed development literals remain; live cryptographic envelope use not independently tested. |
| R05 | Same-second access-token security epoch | **Closed at source** | `sid` and `tv` present on live token; epoch code remains. No fresh two-writer race. |
| R06 | Refresh mint-span race | **Closed at source** | Locked user-row read/mint remains; no new two-connection race executed. |
| R07 | Refresh-token resurrection after logout | **Closed** | Retained successor returned 401; other session survived. |
| R08 | TOTP future-window availability | **Partial — L01** | Login exception exists; step-up pre-check and repeated-jump residual remain. |
| R09 | Recovery-code entropy/hash/pepper | **Closed at source** | 128-bit shape, HMAC dual-read and production E100 remain; key custody not inspected. |
| R10 | Link-cash UUID double-cast/return scope | **Closed** | Source passes typed IDs and return ID; live negative returned 404. |
| R11 | Cross-tenant settlement evidence at SQL | **Closed at source** | P258 org-composite FKs present; no fresh PG17 attack executed. |
| R12 | Settlement declared-vs-cash amount truth | **Partial — M04** | Amount cap fixed; void/direction/journal proof remains. |
| R13 | Idempotency normal/race payload mismatch | **Closed at source** | Shared race fallback comparator exists; concurrency not replayed. |
| R14 | Double-reversal DB backstop | **Closed at source** | Existing unique index remains; no new schema regression found in reviewed source. |
| R15 | Break-glass self-review/re-review | **Closed at source** | Typed refusals remain. Independent operator channel remains a boundary, not proof of external review. |
| R16 | UEN sweeper lock/status guard | **Closed at source** | `FOR UPDATE SKIP LOCKED` and `AND status='PENDING'` remain. |
| R17 | UEN statutory gate/provider gate | **Partial** | Gates exist, but verified-UEN filing remains policy-dependent/default-off and operator verification is attestation. |
| R18 | Account-unlock critical audit | **Closed at source** | `critical` is forwarded and re-raised. |
| R19 | Dashboard OVERDUE/credit-note parity | **Closed for named queries** | MTD/YTD/rolling queries updated. New threshold/fail-open findings are M05/M06. |
| R20 | Migration interrupted pair/audit-function parity | **Open — C02** | Extraction improved; census, per-rung version and failure-path defects remain. |
| R21 | F7 elapsed-day and request-path gap | **Closed at source** | Calendar-anniversary helper shared by both paths. |
| R22 | InvoiceNow materialisation | **Partial** | F5 compute builds rows; deadline/category/applicability/completeness residuals remain. |
| R23 | InvoiceNow declaration validation/evidence | **Partial — H05/M01** | Several typed 400s fixed; malformed UUID 500 and timestamp-only SUBMITTED persist. |
| R24 | Storecove legalEntityId/AP onboarding | **Partial — H04** | Provider-aware model check exists; tenant-facing configuration is still a no-op. |
| R25 | Build provenance lag | **Improved, not fully verified** | Live now reports `82f5c378`, much closer to HEAD; exact artifact/source equivalence was not diff-verified after shell failure. |
| R26 | Inactive organisations in list | **Open — L03** | Current query has no active filter. |
| R27 | Frontend warnings/full suites/browser | **Unverified** | This round’s harness did not complete; prior passes are not relabelled. |
| R28 | PDPA, scale, restore, real AP/C5/SMTP | **Unverified** | No new execution evidence; these remain release-assurance items. |

### 8.1 Report-specific notes

| Prior report | Resolution summary |
|---|---|
| **2026-12-19_1** | H01 link-cash, H02 refresh RLS, M01 dashboard and M03 unlock audit are closed by current source/live evidence. C01/H04/H05 deployment items persist. H03 InvoiceNow, M02 malformed input, M04 cash semantics, M05 operator policy, L02 inactive orgs and L04 step-up/skew remain open or partial. |
| **2026-12-19_2** | Per-session logout and composite tenant linkage are closed. InvoiceNow deadline/classification/evidence, AP onboarding, migration assurance and cash validity remain open/partial. Earlier PG17 fresh-load and browser results are not claimed as this round’s runs. |
| **2026-12-19_3** | H01 API discoverability is subordinate to the still-live DEBUG exposure. H02 InvoiceNow, H04 cash, H05 shared privileged MFA and H06 external-proof boundary remain. H03 refresh fence is closed. M01 dashboard and M03 unlock are closed; M02/M04/M06/M08 remain partial/open. |
| **2026-12-19_4** | GST-01, GST-03, GST-04 remain directly reproduced. GST-02 is partial because compute now builds but completeness/applicability remains. GST-05 is partial because several 400s work but UUID/evidence defects remain. FIN-01 is partial; FIN-02’s named MTD/rolling parity is closed. MFA-01 remains. DOC-01 was not independently re-verified. |
| **2026-12-19_5** | C01/C02 public posture remains. H01 link-cash and H03 refresh fence are closed. H02 InvoiceNow and H04 cash are open/partial. M01 dashboard, M02 invalid declaration family and M06 idempotency fallback are closed or improved as itemised above; the malformed UUID and evidence arms remain. Build SHA is improved; real external AP/C5 proof remains outstanding. |
| **2026-12-19_6** | C01 public key remains. H01 link-cash and M03 refresh fence are closed. M01 dashboard, M06 race fallback and M08 unlock audit are closed at source. H02/H03/M05 InvoiceNow and M04 SQL/cash family remain partial/open. R25’s test-lane blind spot is still relevant: this round again found HTTP behavior that service-level green claims did not establish. |
| **2026-12-19_7** | H2 F7 calendar and M3 race fallback are closed. C1 migration and H1 routine parity remain open/partial through C02. H3/H4/M1 InvoiceNow remain reproduced or source-supported. H5/M2 cash are partial. M4 dashboard parity is closed for the named queries, with M05/M06 identifying the remaining statutory/failure semantics. L1 runbook truth remains open through L02/C02. |

**Overall:** there is no defensible blanket statement that the seven reports are resolved. The closure is substantial in authentication and selected accounting controls, but the release-blocking public-key, migration and InvoiceNow families remain active.

---

## 9. Executed live E2E and verification ledger

### 9.1 Live scenario matrix

| ID | Scenario | Observed result | Verdict |
|---|---|---|---|
| E01/R01 | HTTPS health and build | 200, healthy, connected, `build_sha=82f5c378` | **Pass — connectivity only** |
| R01 | Own-token published-key check | HS256 signature matched the extracted runner fallback | **FAIL — C01** |
| E02 | Plain HTTP health | 200 healthy content, no HTTPS-only behavior | **FAIL — H01** |
| E03–E04 | Unknown API route and admin login | DEBUG HTML 404; admin HTML 200 | **FAIL — H01** |
| E05 | Attacker-origin CORS preflight | 200 with no `Access-Control-Allow-Origin` | **Pass** |
| E06/E08/R02 | Login, token claims, MFA, cookies | 200; 3600s TTL; sid/tv present; MFA disabled; cookies non-Secure | **Mixed — H01** |
| E09 | Cleanup capability preflight | Disposable organisation deactivated with 204 | **Pass** |
| R03–R04 | Synthetic GST org and Q4 return | Org 201; one period 201; due 2027-01-31 | **Pass** |
| R06 | Three real invoice workflows | ZR/OS/SR drafts approved; S$100 each; SR GST S$9 | **Pass** |
| R07–R08 | F5 compute and automatic coverage | Compute 200; three rows; missing count zero; ZR/OS both EXEMPT; all deadlines 2026-10-01 | **FAIL — H02/H03** |
| R09 | Timestamp-only declaration | 201; GET reports SUBMITTED with null evidence | **FAIL — H05** |
| R10–R12 | Invalid date/channel/out-of-period | Typed 400 `coverage_invalid_document_date`, `coverage_invalid_channel`, `coverage_document_outside_period` | **Pass** |
| R13 | Malformed return UUID | 500 `internal_error` | **FAIL — M01** |
| R14 | AP configuration PATCH | 200; updated fields empty; configured false | **FAIL — H04** |
| R15 | Well-formed link-cash negative | Typed 404 `not_found`, not 500 | **Pass** |
| R16/E24 | Synthetic cleanup | Every created scenario org deactivated with 204 | **Pass** |
| S01–S02 | Refresh → logout → retained refresh replay | Target access 401; retained refresh 401; other session 200 | **Pass — R07 closed** |
| S03/R17/E28–E29 | Session cleanup | Independent sessions logged out successfully | **Pass** |

### 9.2 Public side effects and cleanup

- Three uniquely labelled synthetic organisations were created across the preflight and scenario passes. All three were soft-deactivated with HTTP 204. No canonical organisation was edited or deleted.
- The full scenario created one contact, three approved invoices, one Q4 return, three automatic coverage rows and one manual declaration inside its own synthetic org. That org was deactivated afterward; no external AP or myTax transmission occurred.
- No shared MFA device, recovery code, password, canonical return, journal entry, payment or AP configuration was changed.
- API sessions used for the scenarios were logged out. The later interactive-browser attempt timed out before yielding evidence; whether it issued any browser session could not be established, so complete browser-session cleanup is **not claimed**.

### 9.3 Local/repository verification

| Check | Result | Confidence |
|---|---|---|
| Fresh clone and HEAD pin | Clone succeeded; HEAD `ee164b29832c…` | **Verified** |
| Recent Git history | P258/P259/P260 schema patch sizes and commit sequence inspected | **Verified** |
| Required docs and seven prior reports | Finding-bearing sections reviewed; historical addenda not represented as line-by-line reads | **Verified — section-based** |
| Critical source paths | MFA/auth, GST return/settlement, coverage, dashboard, schema and migration scripts inspected | **Verified at source** |
| IRAS primary guidance | InvoiceNow scope/deadline, registration turnover and F7 rules fetched | **Verified** |
| Frontend dependencies | `npm ci` succeeded (611 packages); Chromium binaries downloaded | **Verified** |
| Browser journey | Timed out without usable observations | **Unverifiable** |
| Typecheck/lint/unit/audit/build | Commands timed out or failed to execute; no pass/fail claim | **Unverifiable** |
| Backend suite/Ruff/mypy/RLS smoke | Not run; Python 3.12+, dependencies and database unavailable | **Unverifiable** |
| Fresh/held-volume PG16/17 and restore | Not run; no PostgreSQL binaries/server or Docker | **Unverifiable** |

---

## 10. Review dimensions and pre-mortem

| Dimension | Assessment |
|---|---|
| **Correctness** | Session/logout, F7 and link-cash improved. InvoiceNow deadline/classification/evidence and migration version logic contain release-significant defects. |
| **Security** | Published live signing key dominates. Refresh RLS fence and attacker-origin CORS are positive; public development/shared-Owner posture remains unsafe. |
| **Data integrity** | Composite evidence FKs and amount caps help. Migration provenance and cash validity are incomplete. |
| **Error handling** | Several typed coverage 400s now work. Malformed UUID still reaches 500; dashboard failure becomes healthy-looking zero data. |
| **Performance** | No benchmark. Coverage’s all-history scan and per-document work need bounded/batched scale tests. README numeric performance claims are not certified. |
| **Testing** | Live scenario tests exposed defects despite project green-suite claims. App-role HTTP, migration failure, direct-SQL and real-browser coverage remain necessary. |
| **Maintainability** | Shared services and regression culture are strong. Divergent deadline/TOTP/migration documentation and giant historical runbooks obscure the current contract. |
| **Consistency** | Local FILED versus external evidence, dashboard metric definitions and error envelopes need one canonical vocabulary. |
| **Dependency health** | Not established in this round; no successful npm/pip audit result is claimed. |
| **Regulatory compliance** | F5/F7 controls are substantial, but InvoiceNow scope/deadline/evidence and taxable-turnover interpretation are not production-ready. Applicability is cohort-dependent. |

### Pre-mortem

1. **Malicious input:** strict field/UUID/enum/date/decimal parsing must cover every route; error envelopes must never disclose DEBUG state.
2. **Concurrency:** rerun refresh/security-event, idempotency, settlement correction/linkage, UEN and break-glass races with independent connections, not mocks alone.
3. **Scale:** test coverage expected-set reconciliation and transmission joins on realistic high-volume quarters with bounded memory, locks and retries.
4. **Partial external failure:** AP/SMTP timeout, 429, malformed acknowledgement, duplicate retry and dead-letter behavior need failure injection. Local FILED/timestamps are not delivery evidence.
5. **Empty/legacy data:** null due dates, pre-rung request hashes, LEGACY UENs, existing manual declarations and missing coverage rows need explicit migration/read oracles.
6. **Upgrade failure:** preserve backups; test every rung on populated held volumes, both targets, mid-rung interruption, retry, checksum drift and restore. Never continue after an unexplained error.
7. **Secret disclosure:** rotate JWT/MFA/AP/recovery material and revoke sessions before relying on existing logs/backups; keep raw artifacts out of reports and logs.
8. **Regulatory change:** version IRAS rules and applicability dates; “2026 compliant” is not a durable or organisation-independent claim.

---

## 11. Prioritised remediation and acceptance gates

### P0 — Contain the live mirror

- Gate/withdraw public hosts; rotate signing and envelope/recovery keys; revoke sessions; retire the shared Owner; production serving, HTTPS/HSTS and Secure cookies.
- **Accept:** no published key validates an own-token signature; old sessions fail; anonymous admin/debug probes fail safely; HTTP redirects; named MFA-backed identities; real notification delivery.

### P0 — Freeze and repair the migration path

- Preserve backups and actual per-database catalogs/history. Implement immutable rung artifacts, prerequisites, per-rung versions/checksums and atomic postconditions. Remove current-header stamping and all fail-open probe/stamp branches.
- **Accept:** populated .81 pair upgrades match fresh HEAD in columns, constraints, indexes, policies, grants and normalised function definitions; interrupted/retry runs cannot skip a target or stamp an unapplied rung; restore drill passes.

### P1 — Make InvoiceNow correct before calling it operational

- Filing-based deadlines with filing-time rebuild; stable tax-code/exclusion mapping; cohort/applicability state; two-way expected-set reconciliation; strict UUID/body validation; immutable evidence state machine; secure AP onboarding.
- **Accept:** ZR/ES/OS/RC/OVR/mixed/purchase/credit fixtures reconcile to an independently reviewed worksheet; pre/early/on-time/late filing deadlines pass; timestamp-only rows never read submitted; malformed inputs are typed 400s; accredited AP/C5 evidence covers sales, purchases and non-Peppol flows.

### P1 — Restore financial-evidence truth

- Enforce non-void, direction, currency and journal cash-leg rules; use statutory taxable-turnover services; surface dashboard failures explicitly.
- **Accept:** void/wrong-direction/underfunded evidence cannot reconcile; partial/excess/refund cases are exact; exempt/out-of-scope/capital sales do not distort taxable-turnover decisions; injected dashboard failure never returns `SAFE` zeros.

### P2 — Complete independent assurance

- Unify TOTP availability without weakening replay protection; filter or deliberately expose inactive orgs; align current docs with executable contracts; run app-role HTTP and full backend/frontend/browser/accessibility/performance suites on one frozen SHA.
- **Accept:** complete raw logs with no unexplained skips; every Critical/High has executed closure evidence; deferred items have owner, risk acceptance and expiry.

---

## 12. Final determination

**NO-GO.** The public mirror must remain synthetic-only until its signing key and development exposure are contained. Existing-volume upgrades must stop until the migration/apply path is made transactional, rung-specific and fail-closed. InvoiceNow cannot yet support statutory reliance because current live data demonstrates wrong deadlines, wrong supply classifications and evidence-free submission states, while AP onboarding remains non-functional.

The strongest current statement is:

> LedgerSG contains substantive session, F7, link-cash, idempotency, audit and tenant-composite improvements, and its F5 compute now materialises an InvoiceNow ledger. Those improvements do not offset a live published-key signature match, a still-unsafe migration provenance model, or independently reproduced InvoiceNow deadline/classification/evidence defects. Fresh PG16/17 schema-load equivalence, full test suites and interactive browser behavior were not verified in this round.

*End of LSG23 / 2026-12-19_8. Findings and recommended fixes are reported separately; no application remediation was silently applied.*
