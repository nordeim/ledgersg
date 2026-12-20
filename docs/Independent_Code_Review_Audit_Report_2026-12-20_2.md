# LedgerSG — Independent Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation and Public-Endpoint Validation

| Field | Value |
|---|---|
| Report date | 20 December 2026 |
| Mode | Mode C — independent audit/review. No LedgerSG source, schema, canonical accounting record, membership, MFA device or deployment setting was modified. |
| Repository | `https://github.com/nordeim/ledgersg.git` |
| Source baseline | `main` @ **`7b064512466f7bed12ed54a3900ff9a0a68ce2bd`** |
| Live backend baseline | **`2e803f7e5e6b0da8b3f2f4b15f589db255c992d5`**, self-reported as `2e803f7e` by public health |
| Source/live delta | The intervening commit changes a web test and Docker/documentation files; the commit file list contains no backend application or schema change. Backend findings below therefore apply to both baselines unless stated otherwise. |
| Schema reviewed | `apps/backend/database_schema.sql` **v1.2.89**, documented census **48 domain objects / 157 RLS policies** |
| Recent schema commits traced | P263 `25c7dc7f`, P264 `72bc0742`, P265 `d3f75a3`; v1.2.87 → v1.2.89 |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14}.md` |
| Release decision | **NO-GO for production statutory reliance, real customer data, real credentials or live GST/InvoiceNow compliance use. Conditional synthetic-demo use only behind external access containment.** |
| Schema decision | **Do not certify fresh-load or held-volume upgrade parity from this review.** Recent rungs are predominantly additive and materially improved, but current DB integrity and provenance issues remain, and no PostgreSQL migration/load was executed in this environment. |

> Engineering review, not legal advice, an IRAS certification, an accredited InvoiceNow assessment or a penetration test. **Verified** means directly observed in current source, repository metadata, primary guidance or a public response during this review. **Reasoned** means a source-backed inference whose runtime branch was not executed here. **Unverifiable** identifies an environment boundary. No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption key or signing-key value is reproduced in this report.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | **0** | No current Critical finding was independently reproduced. Earlier Critical deployment allegations are not relabelled as current verified exploits without a fresh probe. |
| High | **6** | LSG26-H01 … LSG26-H06 |
| Medium | **8** | LSG26-M01 … LSG26-M08 |
| Low | **2** | LSG26-L01 … LSG26-L02 |
| Informational | **3** | LSG26-I01 … LSG26-I03 |
| **Total** | **19** | Deduplicated by root cause; verification limitations are separated from product defects. |

### 1.2 Decision in one page

1. **The newest InvoiceNow period-basis change is a regulatory regression risk.** P265 deliberately moved coverage membership from issue date to `COALESCE(tax_point_date, document_date)` so it matches F5 computation. Current IRAS InvoiceNow guidance instead assigns supplies by document issuance date (or posting date where no invoice exists), with a separate issuance/posting choice for purchases. F5 tax-point period assignment and InvoiceNow transaction-period assignment are related but not interchangeable. **LSG26-H01**.
2. **The coverage engine does not yet model who is actually required to submit, or all statutory exclusions.** IRAS phases the mandate from 2025 through 2031 and excludes reverse-charge transactions, deemed supplies, exempt financial services/digital-payment-token transactions and import permits. The engine can mark not-yet-mandated or excluded populations overdue. **LSG26-H02/H03**.
3. **The filing-date correction still has an eight-hour daily edge case.** `_coverage_deadline` calls `filed_at.date()` on an aware timestamp rather than converting to Singapore local date. A filing between midnight and 08:00 SGT can receive the previous UTC date and an over-early deadline. **LSG26-H04**.
4. **The public mirror remains a development deployment, not a production service.** Current web HTML exposes Next development/Turbopack/HMR assets and a development build marker; the Django admin login remains publicly reachable; the runner and development profile retain public development defaults. Health is usefully reduced to status/connectivity/version/build. Current signing-key reuse was **not** re-tested. **LSG26-H05**.
5. **Manual InvoiceNow declarations are immutable without a supported correction path.** The P264 trigger refuses every manual-row UPDATE/DELETE, while the routed API exposes create/read only and the model has no reversal/supersession lifecycle. An operator mistake cannot be corrected through the product without privileged database intervention. **LSG26-H06**.
6. **The v1.2.89 allocation trigger closes re-pointing but leaves linkage provenance mutable.** `linked_at` and `linked_by` are excluded from the row comparison and are not independently pinned, so a status-unchanged UPDATE can rewrite who/when attached evidence while retaining the same evidence ID. **LSG26-M01**.
7. **MFA is substantially improved, with one residual fail-open race.** Login and step-up now share replay/skew handling, recovery codes are pepper-capable, step-up is scope/session-bound and token revocation is broader. However, a mid-flight factor deactivation makes `verify_login_code` return successfully when its confirmed device disappears. **LSG26-M02**.
8. **Most actionable findings in reports 11–14 have real source remediations.** Confirmed source closures include the P243 era-aware census/object probes, ZR classification, filing-seam coverage rebuild, AP onboarding fields, inactive-organisation filtering, shared MFA replay policy and the v1.2.88/v1.2.89 evidence guards. Deployment findings remain intentionally open, migration assurance is only partial, and this round identifies new gaps rather than declaring the earlier reports fully cleared.

### 1.3 Immediate actions

1. **Separate the two date models before any InvoiceNow reliance:** retain the F5 tax-point engine for F5, but add an InvoiceNow-specific transaction-date rule by direction and document availability. Add cross-period early-payment and posting-date tests derived from the IRAS examples.
2. **Add applicability and exclusion as first-class states:** `NOT_YET_MANDATED`, `EXCLUDED_NO_SUBMISSION`, `IN_SCOPE_PENDING`, `SUBMITTED_EVIDENCED` and `UNKNOWN_REVIEW_REQUIRED`; never collapse these into overdue/compliant counters.
3. **Use Singapore civil dates:** convert the filing timestamp with the organisation/Asia-Singapore timezone before taking the date; test 00:00, 07:59, 08:00 and 23:59 SGT around the filing due date.
4. **Contain the mirror:** Cloudflare Access or withdrawal of both public hostnames, high-entropy runtime secrets, session revocation, production serving profile, HTTPS-only edge, named MFA-backed users, and synthetic data only until independently re-tested.
5. **Add append-only correction semantics for manual declarations:** supersession/reversal rows, reason, actor, timestamp, audit event and position-read exclusion of superseded rows. Do not make statutory evidence silently editable.
6. **Pin the complete linkage tuple at the DB:** once attached, `linked_payment_id`/`linked_bank_transaction_id`/`linked_journal_entry_id` plus `linked_at`/`linked_by` must all be immutable; only the controlled correction lifecycle may change state.
7. **Re-run release evidence on a frozen artifact:** fresh PG17 load, genuine v1.2.81→v1.2.89 upgrade, interruption/resume, catalog-definition comparison, app-role HTTP scenarios, two-connection MFA/settlement races, and real browser/API workflows. Counts alone are insufficient.

---

## 2. Scope, architecture, method and evidence boundaries

### 2.1 Architecture and trust boundaries assessed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS. Browser access tokens are held in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up.

GST F5/F7/F8 is a **local statutory-record and transcription workflow**, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are distinct external states. The public pair is the four-service development mirror (PostgreSQL, Redis, Django, Next development serving) exposed through Cloudflare Tunnel.

The decisive boundaries reviewed were:

- **Statutory correctness:** document population, transaction period, tax classification, filing/deadline arithmetic, corrections and retention.
- **Database integrity:** additive rungs, immutable accounting evidence, tenant-safe foreign keys, migration provenance and catalog parity.
- **Authentication:** MFA replay, recovery, session lineage, step-up scope, factor lifecycle races and token revocation.
- **Deployment:** public development settings, secret custody, transport, admin surface, health disclosure, build provenance and branch protection.
- **Assurance:** whether source claims and test-count claims are supported by evidence actually executed in this review.

### 2.2 Method and skills

The repository's `code-review-and-audit` and `verification-and-review-protocol` skills were reviewed. Their local orchestration scripts and a cloned working tree were not available in this workspace, so the documented native/manual fallback was used: immutable GitHub source/API inspection, recent-commit tracing, manual tactical review, primary-source regulatory comparison and safe public GETs. **No audit script, backend suite, Playwright suite, PostgreSQL load, Docker run or vulnerability scanner is claimed as executed by this review.**

Review dimensions covered: correctness, security, data integrity, error handling, concurrency, performance cues, testing/assurance, maintainability, deployment consistency and dependency/framework constraints.

### 2.3 What was and was not executed

**Executed/observed in this review:**

- GitHub branch, commit and file metadata at the SHAs above, including current `main` branch protection metadata.
- Current source for the affected GST, InvoiceNow, MFA, organisation, migration and deployment paths, plus relevant regression-test source.
- Current IRAS primary guidance for InvoiceNow scope, transaction dates, phased applicability and F7 correction rules.
- Public JSON/HTML fetches to backend health, API root, web root, web login and Django admin login.
- A plain-HTTP health fetch returned the same health body; the fetch tool did not expose redirect chains/final URL, so this does **not** establish whether HTTPS redirection occurs.

**Not executed / unverifiable here:**

- `git clone`, local grep/test/debug execution against a full checkout, `pytest`, `ruff`, `mypy`, `pip-audit`, `vitest`, Playwright, Docker, PostgreSQL 16/17 fresh load, held-volume upgrade, backup/restore or direct catalog inspection.
- Authenticated demo login, POST/PATCH/DELETE workflows, MFA enrolment/ceremonies, invoice/GST mutations, two-session refresh/logout tests, cross-tenant authenticated tests or browser DOM automation. The available web-fetch interface supports retrieval, not a stateful browser or arbitrary POST workflow. The supplied demo credential was therefore not used and no live records were mutated.
- A fresh offline HMAC comparison against a newly issued live token. Earlier reports' signing-key exploit result is historical evidence, not a current verified exploit in this report.
- Response-header inspection, redirect-chain inspection, CORS preflight and WebAuthn browser ceremonies.

These are **scope limitations, not passes**. Section 11 supplies the exact follow-up scenarios and evidence required.

---

## 3. Findings — High severity

### LSG26-H01 — InvoiceNow coverage uses the F5 tax point instead of the InvoiceNow transaction-date rule

**Location:** `apps/backend/apps/peppol/services/coverage_service.py`, `build_coverage_ledger`; P265 change and `apps/backend/tests/peppol/test_coverage_period_basis_p265.py`.

**Description:** P265 changed source-document membership to `COALESCE(tax_point_date, document_date)` and added tests requiring an invoice issued outside the period but tax-pointed inside it to appear, and the inverse to disappear. That is coherent for reconciling to F5, but it is not the current IRAS InvoiceNow transaction-date rule.

**Evidence:**

- The P265 plan, API-guide addendum and test module explicitly require the F5 `COALESCE` basis.
- IRAS's current “GST InvoiceNow Requirement” page states that the relevant return covers the period when the transaction occurs. For supplies with an invoice, transaction date is the **document issuance date**; for other supplies it is the accounting-system posting date. Purchases may use supplier-document issuance or posting date in the documented input-tax case.
- Primary source: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement> (Scope of Invoice Data Submissions and Deadlines).

**Impact:** an early payment can move an issued invoice into a different InvoiceNow return/deadline population from the population IRAS defines. Documents can be omitted from the required return, included in the wrong return, or given an incorrect overdue state. This is a regression risk introduced by the recent P265 “alignment,” even though it improves F5/internal reconciliation.

**Recommended fix:** introduce a dedicated `coverage_transaction_date` decision, not a reused F5 `period_basis`: OUTWARD document issued → `issue_date`; OUTWARD no document → posting date; INWARD → organisation's documented issuance/posting election with evidence. Preserve the F5 tax-point computation separately and surface any intentional variance instead of forcing identical populations.

**Required regression tests:** payment before issue in a prior period; payment after issue in a later period; NULL tax point; purchase using posting-date input-tax election; credit/debit notes; cross-year boundaries.

**Confidence:** **Verified** current code/test intent and IRAS rule; runtime misassignment **Reasoned**, not replayed.

### LSG26-H02 — No per-organisation InvoiceNow applicability/cohort model drives overdue status

**Location:** `apps/peppol/services/coverage_service.py`, coverage position/status; P263–P265 standing register (“per-org applicability/cohort model”).

**Description:** the engine computes coverage obligations and `OVERDUE_NEVER_SUBMITTED` without a first-class organisation implementation date/cohort decision. The current remediation register itself leaves the applicability/cohort model open.

**Evidence:** current IRAS guidance phases mandatory adoption: newly incorporated voluntary registrants from 1 Nov 2025; all new voluntary registrants from 1 Apr 2026; new compulsory registrants and existing businesses in annual-supply bands from 2028–2031; GST groups/divisions on their own timeline. Overseas entities and businesses liable wholly due to Reverse Charge are excluded.

**Impact:** a business with no current statutory obligation can be shown as overdue/non-compliant; an excluded entity can receive unnecessary work; a mandated business can lack a reliable implementation-date control. False compliance alarms undermine every coverage KPI and deadline banner.

**Recommended fix:** persist registration basis (voluntary/compulsory), application and effective dates, incorporation date, 2025 Box-4 annual-supply band/extrapolation evidence, group/division status, overseas/RC-only exclusion and the myTax-notified implementation date. Compute applicability before row status and retain an operator-overridable, independently reviewed implementation-date record.

**Confidence:** **Verified** missing registered capability and current IRAS phased rule; runtime status effect **Reasoned**.

### LSG26-H03 — Reverse-charge and other excluded transactions can be materialised as reportable/overdue

**Location:** `coverage_service.py`, `_COVERED_STATUSES` and `_supply_type` OVR-family mapping.

**Description:** `_supply_type` maps `IMPORTED_SERVICE`, `IMPORTED_LVG`, `REMOTE_SERVICE` and `LVG` to `ZERO_RATED`, described as an “out-of-scope-but-reported family.” Current IRAS guidance says reverse-charge transactions need **not** be submitted. The same exclusion list also covers deemed supplies, exempt financial services/digital-payment-token transactions and import permits.

**Evidence:** current source docstring/mapping and IRAS “Scope of Invoice Data Submissions and Deadlines” → “Invoice data for the following transactions need not be submitted.”

**Impact:** reverse-charge rows can be treated as zero-rated submissions and become `OVERDUE_NEVER_SUBMITTED`, creating false non-compliance and potentially encouraging unnecessary submissions. The four-label supply classifier cannot express the statutory reason for exclusion.

**Recommended fix:** evaluate statutory exclusions before generic supply classification. Persist an exclusion taxonomy and reason (`REVERSE_CHARGE`, `DEEMED_SUPPLY`, `EXEMPT_FINANCIAL_OR_DPT`, `IMPORT_PERMIT`, `OUT_OF_SCOPE_OTHER`) and a `NOT_REQUIRED` status excluded from overdue and submission-rate denominators. Add one routed test for every IRAS exclusion and for a genuinely reportable zero-rated control.

**Confidence:** **Verified** current mapping and primary-source exclusion; runtime overdue transition **Reasoned**.

### LSG26-H04 — Filing timestamp is truncated in UTC/server date semantics, not Singapore civil date

**Location:** `coverage_service.py`, `_coverage_deadline` (approximately lines 70–90 at the reviewed baseline).

**Description:** the corrected earlier-of rule uses:

`gst_return.filed_at.date() if filed_at is not None else None`

An aware Django timestamp represents an instant; calling `.date()` does not perform the Singapore-local conversion required for a statutory filing day.

**Evidence:** direct current source. The same function correctly changed the other arm to `min(filed, filing_due_date)` and rebuilds at filing, so this is a residual boundary defect, not the old document-due-date bug.

**Impact:** for a filing at 2026-05-01 00:30 SGT (2026-04-30 16:30 UTC), the code can use 30 April rather than 1 May. When that is earlier than the filing due date, every rebuilt coverage row can receive a deadline one day too early and become overdue prematurely.

**Recommended fix:** use the organisation's Asia/Singapore civil timezone (`timezone.localdate(filed_at, ZoneInfo("Asia/Singapore"))` or the project's organisation-timezone equivalent), and explicitly define whether local preparation time or externally acknowledged filing time is being recorded.

**Required tests:** 00:00, 07:59, 08:00 and 23:59 SGT; early/on-time/late filing; DST-independent UTC Instant assertions; filing-seam rebuild through the routed API.

**Confidence:** **Reasoned** from direct source; no live early-morning filing was created.

### LSG26-H05 — Public mirror remains unsafe for real data or production credentials

**Location:** `docker/run_z_sandbox_tests.sh`, `apps/backend/config/settings/development.py`, Cloudflare Tunnel deployment; public web/API.

**Description:** the publicly reachable service is intentionally a development mirror. The runner supplies repository-published development defaults; development settings enable DEBUG, long-lived development JWTs, console email and development encryption keys. The current web HTML identifies development/Turbopack/HMR assets and a development build marker. `/admin/login/` returns the Django administration login page.

**Evidence:**

- Current public web root HTML contains Turbopack development chunks, HMR client code and `"b":"development"`.
- Current public `/admin/login/` retrieval returned “Django administration.”
- Current runner still exports a predictable `Z_SANDBOX_SECRET_KEY` fallback and other development defaults.
- Positive control: public health returned only `status`, `database`, `version`, `build_sha`, with no detailed audit/corpus blocks.

**Impact:** real customer data or real credentials would sit behind a shared, publicly documented demo/development posture with a large debugging and operational surface. If the published signing fallback is active, prior reports demonstrated token forgery; this review did not re-test that condition and therefore does not claim it as currently exploited.

**Recommended fix:** treat the existing hostnames as synthetic-demo only. Gate or withdraw them; inject high-entropy secrets; revoke all sessions; rotate demo/recovery/envelope material; use named MFA-backed identities; serve production Next/Django profiles; enforce HTTPS/HSTS at the edge; remove public admin/debug surfaces; then rerun the previous signing-key, cookie, CORS and session tests.

**Confidence:** **Verified** current development exposure and source defaults; current signing-key reuse and plain-HTTP redirect behavior **Unverifiable** with the available fetch evidence.

### LSG26-H06 — Manual coverage declarations have no controlled correction mechanism

**Location:** v1.2.88 `gst.coverage_guard_manual_evidence`; `apps/backend/apps/peppol/urls.py`; `declare_document` / `InvoiceNowCoverageView`; `test_manual_preservation_p264.py`.

**Description:** the P264 trigger refuses every UPDATE or DELETE when `OLD.is_manual` is true. The only coverage route is `invoice-now-coverage/` with the create/read workflow; no supersede, reverse, withdraw or correction route is registered. The model lifecycle has no equivalent of settlement's `REVERSED` + replacement pattern.

**Evidence:** direct trigger and URL source; P264 tests pin preservation and refusal but do not establish a correction journey.

**Impact:** a wrong date, counterparty, amount, channel or evidence reference remains permanently operative in the coverage position. Rebuild deliberately skips the manual row, so it cannot self-heal. Operators must leave a known incorrect statutory record, create a differently keyed duplicate, or use privileged database intervention—none is an acceptable controlled accounting correction workflow.

**Recommended fix:** retain immutable original evidence but add `supersedes_declaration_id`, terminal `REVERSED`/`SUPERSEDED` state, reason/actor/timestamp and an audit-critical correction transaction. Position reads must use only the effective successor while preserving the entire chain for five-year evidence retention.

**Confidence:** **Verified** route and trigger surface; operational impact **Reasoned**.

---

## 4. Findings — Medium severity

### LSG26-M01 — P265 permits `linked_at` / `linked_by` provenance rewrites

**Location:** `scripts/apply_p265_rung.py`, `_RUNG_DDL`, `gst.enforce_allocation_append_only`; matching v1.2.89 schema rung.

**Description:** the status-unchanged carve-out compares `to_jsonb(OLD/NEW)` after removing the three linked IDs **and `linked_at`, `linked_by`, `updated_at`**. The three IDs are pinned attach-once, but no condition pins `linked_at` or `linked_by` after attachment.

**Evidence:** direct SQL. An UPDATE retaining the same linked ID while changing only `linked_by`/`linked_at` satisfies the first branch and returns NEW. P265 tests named in the wave cover re-point, unlink, fresh attach and identical re-attach, not metadata-only mutation.

**Impact:** the ID of the cash evidence remains intact, but the actor/time assertion about who attached it can be rewritten at the DB layer, weakening audit provenance and investigation evidence.

**Recommended fix:** distinguish initial attachment from all later updates. On initial attachment, require and set actor/time through the trusted service; thereafter require every `linked_*`, `linked_at` and `linked_by` field to be `IS NOT DISTINCT FROM` OLD. Add direct SQL tests for metadata-only and combined mutations as the app role.

**Confidence:** **Reasoned** from deterministic trigger logic; not executed against PostgreSQL here.

### LSG26-M02 — Mid-flight MFA deactivation can turn a pending login into single-factor success

**Location:** `apps/backend/apps/core/services/mfa_service.py`, `verify_login_code`.

**Description:** when `_confirmed_device(user)` returns no row, the function returns successfully. The comment explicitly treats a mid-flight deactivation as “single-factor again.” The login flow reached this verifier because a confirmed device existed at the earlier gate.

**Evidence:** direct current source and control-flow comment.

**Impact:** a password-verified login racing a legitimate factor disable can complete without a second factor. This is a narrow race, but security-state transitions should fail closed rather than reinterpret the original authentication decision under a different factor policy.

**Recommended fix:** return a typed `mfa_state_changed`/`mfa_required` refusal and force a fresh login. Re-check the factor state and token epoch in the same transaction immediately before minting the JWT pair. Add a two-connection regression test that pauses after initial MFA detection, deactivates the factor, then attempts login completion.

**Confidence:** **Reasoned**; race not dynamically reproduced.

### LSG26-M03 — Supply classification still invents certainty for mixed or missing evidence

**Location:** `coverage_service.py`, `_supply_type`.

**Description:** positive aggregate GST immediately yields one document-level `STANDARD_RATED`; otherwise the strongest component wins `SR > ZR > ES > OS`. With zero tax and no line evidence, the documented fallback is `ZERO_RATED`.

**Evidence:** direct source docstring and control flow.

**Impact:** mixed documents lose their component composition, and missing metadata becomes a confident zero-rated assertion rather than an explicit unknown. This may distort coverage totals and hide documents requiring review. It does not by itself prove an F5 Box 2/3 arithmetic error.

**Recommended fix:** preserve component-level amounts/classifications for mixed documents, or mark the document `MIXED_REVIEW_REQUIRED`; use `UNKNOWN_REVIEW_REQUIRED` for absent evidence and exclude unknowns from compliant/overdue denominators until resolved.

**Confidence:** **Reasoned** from source; no mixed-document live fixture was posted.

### LSG26-M04 — Test runner rewrites fresh-boot migration provenance to `manual`

**Location:** `docker/run_z_sandbox_tests.sh`, “P244 ledger arming”; `core.schema_rung_history`.

**Description:** the runner executes `UPDATE core.schema_rung_history SET applied_by='manual' ... WHERE applied_by='fresh-boot'` to satisfy an apply-path test. The comment says the mirror initdb load “IS its apply path,” but the resulting row no longer records how the schema was actually provisioned.

**Evidence:** direct current shell source and matching refresh documentation.

**Impact:** tests can pass while provenance distinguishes neither a true held-volume apply nor a fresh boot. This weakens the migration-ledger assurance introduced to close earlier DB-02 findings and can conceal exactly the provenance drift operators need to investigate.

**Recommended fix:** preserve `fresh-boot`; teach the test to accept a fresh boot with the current file hash as a distinct valid posture, or insert a separate truthful verification event. Never mutate provenance solely to satisfy a gate. Test fresh-load and held-volume paths independently.

**Confidence:** **Verified** source behavior; assurance impact **Reasoned**.

### LSG26-M05 — Five-year retention conflicts with cascade-delete design

**Location:** `gst.invoicenow_coverage_document` organisation/return foreign keys and Peppol transmission models; P264 standing register (“retention/cascade conflict”).

**Description:** the schema/model family includes `ON DELETE CASCADE` relationships while IRAS requires records for at least five years, including after cessation/deregistration. Application soft deletion reduces routine exposure but does not remove owner-level cascade risk.

**Evidence:** current model/register and IRAS InvoiceNow page reiterating five-year record keeping.

**Impact:** a privileged hard delete or future cleanup job can erase coverage/transmission evidence before the statutory retention floor. Append-only triggers do not help if a parent cascade removes rows without passing through the intended application path.

**Recommended fix:** prohibit hard deletion of statutory organisations/returns; introduce retention-aware archival/legal hold, `RESTRICT` where appropriate, and a separately authorised purge only after the retention floor and legal-hold checks. Test owner-role cascades, not merely app-role grants.

**Confidence:** **Reasoned** from current design and registered unresolved item.

### LSG26-M06 — Exact bank reconciliation has no supported adjustment-posting workflow

**Location:** `apps/banking/services/reconciliation_service.py`; P264 reconciliation exactness change and standing register.

**Description:** P264 correctly removed the automatic ≤S$1 unexplained-variance acceptance. Exact matching is now required, but the fee/rounding/FX adjustment-posting workflow remains registered rather than implemented.

**Evidence:** current P264 remediation plan/register.

**Impact:** legitimate bank charges, rounding and FX differences cannot be completed through one controlled reconciliation flow. Operators must manually post an adjustment first, with account/GST decisions outside the reconciliation guardrail; inconsistent manual treatment can stall or corrupt reconciliation.

**Recommended fix:** add a reviewed adjustment proposal with explicit account and GST treatment, balanced journal posting, immutable linkage to both bank/payment rows, and exact post-adjustment reconciliation. Do not restore silent tolerance-based auto-matching.

**Confidence:** **Verified** as a current registered functionality gap; accounting impact **Reasoned**.

### LSG26-M07 — `main` has no branch protection or required status checks

**Location:** GitHub repository branch metadata for `main`.

**Description:** the API returned `protected: false`, `protection.enabled: false`, and no required status checks at the audited baseline.

**Evidence:** `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` during this review.

**Impact:** the extensive local CI/test doctrine is not enforced by the hosting branch itself. Direct pushes, history changes or merges without the required gates can reach the deployment source, weakening supply-chain assurance for a statutory accounting system.

**Recommended fix:** protect `main`; require linear history, reviewed PRs, the full backend/web/E2E/migration lanes, code-owner review for schema/auth/GST paths, and disallow force pushes/deletion. Keep deployment tied to the verified merge commit.

**Confidence:** **Verified** current repository metadata.

### LSG26-M08 — Current dependency/framework upgrade path remains blocked and must not be claimed complete

**Location:** `pyproject.toml`, P265/P266 framework register.

**Description:** the Django 6.1 upgrade was attempted but blocked because `django-celery-beat 2.9.0` constrains Django below 6.1. Runtime remains Django 6.0.11 with aligned stubs.

**Evidence:** current P265/P266 plans and dependency constraint analysis recorded there; no independent package resolver run was performed here.

**Impact:** this is not itself a vulnerability finding, but production documentation must not imply a completed 6.1 upgrade. Future security patches and framework support need a maintained compatibility plan, not forced pins or removal of `django-celery-beat` constraints.

**Recommended fix:** retain the solvable pinned set, track an upstream compatible release, and perform a separate framework-upgrade wave with a full schema/framework-table diff and all gates. Run `pip-audit`/`npm audit` on the actual release environment before deployment.

**Confidence:** **Reasoned** from current project records; dependency resolution **Unverifiable** here.

---

## 5. Findings — Low severity and informational

### LSG26-L01 — Repository description still makes an absolute “100% secure” claim

**Location:** GitHub repository description.

**Description/Evidence:** the current repository title/description retrieved during this review ends in “100% secure,” despite the registered owner action to replace it and the unresolved findings above.

**Impact:** the claim is not evidence-backed and conflicts with the project's otherwise careful confidence labeling.

**Recommended fix:** replace it with a scoped statement such as “SQL-first double-entry accounting with RLS, MFA and GST F5 preparation; see assurance register for current scope.”

**Confidence:** **Verified**.

### LSG26-L02 — Docker runbook retains contradictory expected counts/census values

**Location:** `docker/z-sandbox-tests-execution_SKILL.md` §§3, 6 and failure-triage examples.

**Description/Evidence:** the header/current manifest correctly names 48/157 and 1361 web tests, while later procedure text still says expect 42/141 and 1359. `docker/README.md` also retains older per-suite expected counts in manual sections.

**Impact:** operators following the runbook rather than only its header can misclassify a healthy run as drift or patch the wrong gate.

**Recommended fix:** derive every expected value from `scripts/status_manifest.json` at run time; avoid duplicate numeric literals outside dated historical transcripts.

**Confidence:** **Verified**.

### LSG26-I01 — Local FILED and Peppol DELIVERED are not equivalent to IRAS acceptance

**Location:** product/API contract and deployment boundary.

**Evidence:** documentation correctly describes record-then-transcribe F5 handling and separates AP presence from C5/IRAS activation. No current myTax/C5/accredited AP sandbox acceptance evidence was produced in this review.

**Impact:** consumers must not interpret local `FILED`, AP configuration, or transmission delivery as proof of statutory filing or IRAS InvoiceNow acknowledgement.

**Recommended action:** preserve these distinctions in every UI badge/export and require externally evidenced acknowledgement before a statutory “accepted” state.

**Confidence:** **Verified** boundary; external acceptance **Unverifiable**.

### LSG26-I02 — Schema census and version are not catalog-equivalence proof

**Location:** release assurance.

**Evidence:** current E112 object-count and migration probes improve detection, but prior defects included changed function bodies and constraints with unchanged object counts. The runner also rewrites provenance (M04).

**Impact:** `v1.2.89` and `48/157` alone cannot prove that fresh and upgraded databases enforce identical rules.

**Recommended action:** compare catalog-derived column, constraint, index, trigger, policy, grant and function-definition manifests between fresh and upgraded databases; include negative behavior probes.

**Confidence:** **Verified** assurance limitation.

### LSG26-I03 — Test totals are project-reported, not independently re-executed here

**Location:** `scripts/status_manifest.json`, Docker refresh summary.

**Evidence:** the current manifest reports backend 4637, web 1361 and E2E 86; the P273 refresh record reports a final green run at `2e803f7e`. Public health independently confirms the build identifier and connectivity only.

**Impact:** these figures are useful project evidence but are not this audit's execution evidence.

**Recommended action:** publish immutable CI run links/logs and artifact checksums, then rerun the same frozen build in the release environment.

**Confidence:** **Verified** provenance distinction.

---

## 6. Recent `database_schema.sql` regression review

### 6.1 Rung-by-rung assessment

| Change | Source-backed purpose | This review's verdict |
|---|---|---|
| v1.2.82 / P243 | token epoch, settlement fingerprint/reversal backstop, UEN sweeper, journal min-lines trigger | Useful additive controls. Current `apply_p243_rung.py` now accepts the era-correct 45/150 or current 48/157 and checks four rider objects. No fresh/upgrade execution performed here. |
| v1.2.83–v1.2.87 | rung history, settlement linkage, coverage ledger, session revoke, TOTP skipped-window handling | Material security/compliance additions. P258's missing held-volume composite-FK transition now has `apply_p258_rung.py`. Prior defects are not evidence of current failure without replay. |
| v1.2.88 / P264 | manual provenance/immutability, declaration CHECKs, bank-import identities | Correct direction, but manual evidence now lacks a product correction lifecycle (H06). Pre-flights refuse duplicates/invariant violations rather than deleting accounting rows. |
| v1.2.89 / P265 | attach-once cash-evidence linkage | Re-point/unlink closure is real at source, but actor/time metadata remains mutable (M01). The same wave's code-only tax-point coverage change creates H01 regulatory risk. |
| P266–P273 | no schema-rung move; E112 object-count proof and coverage UI/read improvements | No new schema regression identified in inspected delta. E112 remains count-based and is supplemented, not replaced, by catalog-definition and behavior tests. |

### 6.2 What cannot be certified

A complete fresh SQL parse, `ON_ERROR_STOP` load, v1.2.81→v1.2.89 upgrade, interrupted/resumed migration and fresh-vs-upgraded catalog comparison were not executed. Accordingly:

- **Do not interpret this report as “no schema regression.”**
- **Do not promote a populated database on version/census alone.**
- Preserve restorable backups and the actual catalog/history before remediation.
- Verify both databases independently and compare behavior under the least-privilege app role, not only as superuser.

### 6.3 Positive schema controls observed

- Additive composite tenant-evidence keys and reversal guards address earlier cross-organisation and race classes.
- Migration scripts increasingly use explicit postconditions, fail-fatal stamps and data pre-flights.
- Manual evidence is protected from silent rebuild overwrites.
- TOTP replay/skipped-window state and session-revocation tables support the improved MFA/session design.
- Current coverage/organisation code includes regression-test modules tied to prior live findings.

These are source observations, not a substitute for a fresh PostgreSQL execution certificate.

---

## 7. MFA assessment

### 7.1 Improvements verified at source

- Login and step-up both call `_replay_refused`; the earlier divergent raw counter pre-check is gone.
- Replay accounting uses conditional UPDATE predicates to reject concurrent reuse.
- The skipped-window mechanism has a one-shot availability exception while preserving the high-water anti-replay pin.
- Recovery codes use 128-bit new-shape values, legacy revocation, normalization and optional server-peppered HMAC with dual-read migration.
- Step-up windows are session-lineage and operation-scope bound; unregistered scopes fail loudly.
- Sensitive lifecycle actions revoke tokens and emit critical audit events; password verification and lockout handling are reused across arming/disarming paths.

### 7.2 Residual posture

- M02 is a fail-open lifecycle race and needs a two-connection test.
- No live TOTP enrollment, recovery-code login, passkey assertion, lockout ladder, step-up isolation or disable/revoke ceremony was executed in this round.
- The public demo user's MFA state was not queried because authenticated POST/login was unavailable; no claim is made that the shared account is currently enrolled or unenrolled.

**MFA verdict:** materially improved at source; no new bypass was demonstrated, but production approval requires the race fix and fresh browser/API evidence.

---

## 8. GST F5/F7/F8 and InvoiceNow assessment

### 8.1 F5/F7/F8 controls visible in current design

- Decimal arithmetic, per-line half-up GST rounding, explicit missing/negative rate refusals and no silent 9% default.
- F5 lifecycle, immutable filed records, structured filing declarations, review/file/pay/amend paths and settlement evidence.
- F7 five-year correction window and supersession lineage; F8 final-return flow.
- IRAS currently describes the F7 administrative concession as net GST error ≤ **S$3,000** plus the 5% non-GST criterion, and requires revised—not adjustment-only—figures. This audit did not find enough current implementation evidence to certify a concession-eligibility engine; no claim is made that one exists.
- IRAS F7 requests have a 14-day completion lifetime; the project's F7 request-lifetime interplay remains a registered product decision and should be resolved explicitly rather than inferred.

### 8.2 InvoiceNow release blockers

H01–H04 and H06 collectively prevent statutory reliance: wrong-period populations, wrong applicability, wrong exclusions, local-date errors and no correction path. M03 further prevents an honest completeness denominator for mixed/unknown evidence.

### 8.3 Compliance features that should remain

- Earlier of actual filing date and filing due date is the correct deadline pair; only the civil-date conversion needs correction.
- Manual exclusion reasons and bounded/typed declaration inputs are useful.
- AP API keys are write-only, AP URLs require HTTPS, and provider-aware configuration checks avoid silent onboarding no-ops.
- Separating local FILED from external acknowledgement is essential and should not be “simplified” into one badge.

---

## 9. Reconciliation of prior reports 11–14

**Status vocabulary:** **Closed-source** means the current source contains the remediation but this review did not rerun the original dynamic repro. **Verified-source** means this review directly inspected the relevant current code. **Partial** means material residual work remains. **Open** means no adequate current remediation was found. Historical live results are not relabelled as this round's live results.

| Prior finding/family | Reports | Current verdict | Evidence / residual |
|---|---|---|---|
| P243 extraction sends comments / wrong post-rung census | 11 DB-01; 12 migration C02 | **Closed-source** | Current `apply_p243_rung.py` uses guarded extraction, era-aware 45/150 or 48/157, and four object probes. Original PG upgrade not replayed. |
| Stamp/probe fail-open and missing P258 held-volume constraints | 11 DB-02; 14 M06 | **Partial** | `apply_p258_rung.py`, rung-versioned/fatal stamp patterns and object probes now exist. M04 provenance rewriting and absent independent fresh-vs-upgrade proof remain. |
| Signed bank debit doubles shortfall | 11 FIN-01 | **Closed-source, dynamic recheck required** | P263 records direction/currency/journal-leg and view-envelope remediation with regression tests. The affected 5,085-line service was not dynamically exercised here. |
| Settlement view drops cash fields | 14 AUDIT-H01 | **Closed-source** | P263 Wave A1 explicitly addresses the service/view mismatch; routed API verification remains required. |
| Allocation race fallback outside savepoint | 14 M01 | **Closed-source** | P263 adds savepoint/typed race handling. Two-connection replay not run here. |
| Refresh/logout GUC and lineage revocation | 12/13 session family; 14 M02 | **Closed-source, dynamic recheck required** | P256/P263 remediation plus token epoch/session-revoke controls. No fresh two-session test in this round. |
| InvoiceNow deadline uses document due date / no filing rebuild | 11 GST-01; 12/13/14 deadline family | **Closed for original defect; new H04** | Current code uses filing due pre-filing and `min(filed_at,due)` after filing with rebuild. UTC `.date()` boundary remains. |
| Zero-rated mapped to exempt | 11 GST-02; 13/14 H02/H03 | **Verified-source closed for pure ZR** | Tax-code identity dispatch and P263 tests explicitly pin ZR, ES, OS and SR. Mixed/missing evidence remains M03. |
| Timestamp-only `SUBMITTED` | 11/12/14 evidence family | **Closed-source** | P263 evidence-state remediation and regression module. External acknowledgement still not proven (I01). |
| Invalid coverage UUID / channel `OTHER` causes 500 | 12/14 M03; 11 API-01 | **Closed-source** | P263 typed UUID/channel handling and view/service tests. No live POST replay here. |
| AP onboarding fields silently discarded | 11 OPS-01; 12/14 H03/H04 | **Verified-source closed** | Serializer now includes URL/API key/client/legal-entity fields, write-only secrets, HTTPS and numeric validation. |
| MFA login/step-up replay divergence | 11 MFA-01; 14 M05 | **Verified-source closed; new M02** | Both paths now share `_replay_refused`; factor-disappearance login race remains. |
| Deactivated organisations returned by default | 13 H02; 14 L01 | **Verified-source closed** | `OrganisationListCreateView` filters `is_active=True` unless `include_inactive` is explicitly requested. |
| Cash linkage re-pointing | 14 M04 residual | **Partial** | v1.2.89 pins linked IDs attach-once; M01 leaves actor/time mutable. |
| Coverage build never called / empty ledger | 12/13 H04 | **Closed-source; current scope logic still unsafe** | Compute/filing seams now build/rebuild coverage. H01–H03 affect the correctness of the resulting population. |
| Exact reconciliation tolerance | PR family adjacent to 11–14 | **Closed original tolerance; M06 functionality gap** | Exact match is enforced, but adjustment posting is still registered. |
| `act()` warnings / test hygiene | 14 L02 | **Closed-source** | P265/P266 record setup and deterministic-wait remediation; not rerun here. |
| Public signing fallback, DEBUG/dev serving, shared demo Owner, admin/HTTP posture | 11–14 C01/C02/H01/H04 | **Open deployment family** | Current public development HTML/admin route and source defaults remain. Current HMAC, cookie and redirect behavior not re-tested; do not inherit old exploit claims as fresh evidence. |
| E111/census insufficient for full migration equivalence | 11 DB-02; 12 migration family | **Partial / I02** | E112 adds object-count proof; catalog-definition/behavior parity still required. |

**Net conclusion:** no prior report should be quoted as “fully cleared.” Most application-level rows have credible remediations; deployment, full migration equivalence and the new InvoiceNow applicability/date/correction issues keep the release blocked.

---

## 10. Public endpoint observations

| Probe | Observed result | Confidence / limitation |
|---|---|---|
| `GET https://ledgersg-api.jesspete.shop/health/` | JSON: `status=healthy`, `database=connected`, `version=1.0.0`, `build_sha=2e803f7e` | **Verified** body retrieval; detailed internal health blocks were absent. |
| `GET https://ledgersg-api.jesspete.shop/api/v1/health/` | Same reduced health body/build | **Verified**. |
| `GET https://ledgersg-api.jesspete.shop/api/v1/` | API root JSON with health/auth/organisation endpoint links | **Verified**. |
| `GET http://ledgersg-api.jesspete.shop/health/` | Health body returned | **Verified retrieval only**; final URL/redirect chain not exposed, so no HTTPS-enforcement verdict. |
| `GET https://ledgersg.jesspete.shop/` | HTML includes Next development/Turbopack/HMR chunks and development marker | **Verified** development-serving posture. |
| `GET https://ledgersg.jesspete.shop/login` | Email/password form and register/forgot-password links | **Verified** public form retrieval; no submission. |
| `GET https://ledgersg-api.jesspete.shop/admin/login/` | Django administration login page | **Verified** route exposure; no authentication attempt. |
| Authenticated demo workflows | Not run | **Unverifiable with available interface**; not a pass/fail result. |

The public health result is consistent with the P273 deployment record, but it does not prove suite health, schema equivalence, MFA correctness or statutory correctness.

---

## 11. Required real-world E2E and migration follow-up plan

The following scenarios are **planned, not executed**. Use synthetic data and isolated organisations. Set the demo password interactively in `LEDGERSG_DEMO_PASSWORD`; do not place credentials or tokens in shell history, logs or the report.

| ID | Scenario and procedure | Required observable evidence | Current status |
|---|---|---|---|
| E01 | Login → me → refresh → reload → logout; repeat with two distinct sessions | Correct user/org envelope; rotated old refresh rejected; only logged-out lineage revoked; reload remains authenticated; cookies Secure/HttpOnly/SameSite as intended | Not run |
| E02 | TOTP enroll/confirm → TOTP login → recovery-code login → scoped step-up → disable | Raw secret/recovery codes shown once; same code replay rejected; one-step skew and skipped-window behavior correct; scope A does not open scope B; disable revokes sessions | Not run |
| E03 | Pause login after confirmed-device detection, deactivate factor on second connection, resume login | Must refuse with typed state-change/re-authentication-required response; no single-factor JWT mint (M02 regression) | Not run |
| E04 | Owner and Viewer across two organisations | Viewer cannot mutate; foreign org IDs return indistinguishable 403/404 policy; no cross-org contact/document/coverage/cash data | Not run |
| E05 | Create SR, ZR, ES, OS, mixed and missing-metadata documents plus credit notes | F5 boxes and coverage classifications reconcile; mixed/unknown require review rather than invented certainty | Not run |
| E06 | Compute → review → locally file an F5 at 00:30 SGT, before due date | Filing declaration persists; coverage rebuild uses Singapore filing date; deadline is `min(SGT filing date,due)` (H04 regression) | Not run |
| E07 | Invoice issued in period A with early payment/tax point in period B; purchase posting-date control | InvoiceNow membership follows IRAS issuance/posting rule independently of F5 tax-point boxes (H01 regression) | Not run |
| E08 | Not-yet-mandated existing registrant, voluntary 2026 registrant, overseas/RC-only entity | Only mandated entity becomes due/overdue; other cohorts read NOT_YET_MANDATED or EXCLUDED (H02 regression) | Not run |
| E09 | Reverse charge, deemed supply, exempt financial/DPT and import-permit fixtures | All read NOT_REQUIRED with statutory reason and never enter overdue denominator; genuine ZR control remains in scope (H03 regression) | Not run |
| E10 | Manual declaration typo → controlled correction → rebuild | Original retained immutably; successor effective; reason/actor/time audited; no duplicate contribution (H06 regression) | Not run |
| E11 | S$100 payable allocation linked to −100 bank debit, +100 credit, partial/excess/void evidence | Only eligible direction/state/currency/journal evidence reconciles; exact outstanding/credit amounts | Not run |
| E12 | Direct SQL metadata-only update after cash linkage as app role | DB refuses `linked_at` and `linked_by` rewrites; fresh attachment and correction reversal still work (M01 regression) | Not run |
| E13 | Fresh PG17 `ON_ERROR_STOP` schema load; genuine .81→.89 upgrade; interrupted/resumed apply | Same catalog-definition manifest and negative behavior on fresh/upgraded DBs; truthful distinct provenance; restorable backup | Not run |
| E14 | Bank fee/FX/rounding reconciliation | Balanced reviewed adjustment journal, exact match, immutable evidence and reversible correction | Not run |
| E15 | Production-profile negative tests | No DEBUG HTML/admin public surface; HTTPS redirect/HSTS; restricted CORS; non-public secrets; production Next assets; no sensitive health detail | Not run |

### 11.1 Minimum migration oracle

For both fresh and upgraded databases, capture and diff:

1. schemas, tables, columns, defaults and generated expressions;
2. CHECK/FK/UNIQUE constraints and their `pg_get_constraintdef` definitions;
3. indexes and predicate expressions;
4. triggers, timing and function OIDs;
5. `pg_get_functiondef` bodies;
6. RLS enabled/forced flags and policy expressions;
7. app-role grants and `SECURITY DEFINER` execute privileges/search paths;
8. rung-history version, checksum and truthful provenance;
9. negative behavior probes for cross-tenant reads/writes, double reversal, linked-metadata mutation, journal imbalance and immutable filed returns.

### 11.2 Release acceptance gate

Do not release until H01–H06 are remediated and E01–E13 have passing evidence on the exact frozen artifact. M01/M02 are release-blocking for the affected evidence/authentication guarantees even though their severity is Medium. Deployment E15 is mandatory before real data or credentials are allowed.

---

## 12. Pre-mortem and residual risk

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Considerable typed validation exists (UUID/channel/date/decimal/string bounds, HTTPS AP URL, strict GST rate inputs). Current authenticated invalid-input replay was not run. |
| Concurrency | Replay, allocation and duplicate-declaration races have source remediations. M02 is a remaining MFA lifecycle race; settlement/coverage races still require two-connection proof. |
| Scale | Coverage prefetch/scoped scans and settlement `select_related` work address known N+1 classes. No load test, large ledger pagination test or query plan review was executed. |
| Partial network/AP failure | Transmission lifecycle distinguishes attempts from delivered evidence. No timeout, retry, circuit-breaker or partial-ack failure injection was executed. |
| Empty/NULL data | NULL due dates and missing GST rates have explicit handling. M03 shows missing classification evidence can still become confident ZERO_RATED. |
| Migration interruption | Scripts are improved but no interruption/resume test was run; M04 and I02 prevent a provenance/parity certificate. |
| Data retention/deletion | Append-only controls are strong in places; M05 cascade/retention design remains unresolved. |
| Public exposure | H05 remains the dominant operational risk; synthetic-demo containment is mandatory. |

---

## 13. Verification ledger

| Check | Method | Result |
|---|---|---|
| Source and live identity | GitHub branch/commit API + public health | **Verified** main `7b064512…`; live `2e803f7e…`; intervening file list has no backend/schema delta. |
| Recent schema changes | Commit/path history, rung scripts, P263–P265 remediation records | **Verified at source** v1.2.89; **not dynamically certified**. |
| P243 prior critical upgrade defect | Current `apply_p243_rung.py` inspection | **Verified source remediation**; original failure not replayed. |
| P265 allocation guard | Trigger SQL inspection | **Verified re-point/unlink guard; Reasoned M01 metadata gap**. |
| InvoiceNow deadline | Current function + IRAS primary source | **Verified rule pair; Reasoned H04 local-date defect**. |
| InvoiceNow period/cohort/exclusions | Current source/tests + IRAS primary source | **Verified source/guidance mismatch; runtime effects Reasoned** (H01–H03). |
| MFA policy | Current service inspection | **Verified shared replay policy and recovery/session improvements; Reasoned M02 race**. |
| Prior report reconciliation | Current source vs each named finding | **Verified/Reasoned per row in §9**; no blanket clearance. |
| Public API health | Two HTTPS GET paths | **Verified healthy JSON/build** only. |
| Public web posture | HTML and admin/login retrieval | **Verified development assets and admin route**. |
| Authenticated E2E | Not available through retrieval-only interface | **Unverifiable**; scenarios supplied, not represented as executed. |
| Local backend/frontend tests | No cloned working tree/test runner | **Unverifiable here**; project-reported totals kept distinct. |
| PostgreSQL/Docker migration tests | No local checkout/PG/Docker execution in this workspace | **Unverifiable here**; exact oracle supplied. |
| Dependency vulnerability scan | Not executed | **Unverifiable here**; no “zero vulnerabilities” claim. |

---

## 14. Source references

### 14.1 LedgerSG immutable baselines

- Repository/main: <https://github.com/nordeim/ledgersg/tree/7b064512466f7bed12ed54a3900ff9a0a68ce2bd>
- Live backend parent: <https://github.com/nordeim/ledgersg/tree/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5>
- Coverage service: <https://github.com/nordeim/ledgersg/blob/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5/apps/backend/apps/peppol/services/coverage_service.py>
- Coverage P265 tests: <https://github.com/nordeim/ledgersg/blob/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5/apps/backend/tests/peppol/test_coverage_period_basis_p265.py>
- P265 linkage apply script: <https://github.com/nordeim/ledgersg/blob/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5/scripts/apply_p265_rung.py>
- MFA service: <https://github.com/nordeim/ledgersg/blob/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5/apps/backend/apps/core/services/mfa_service.py>
- Organisation views: <https://github.com/nordeim/ledgersg/blob/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5/apps/backend/apps/core/views/organisations.py>
- P243 apply script: <https://github.com/nordeim/ledgersg/blob/2e803f7e5e6b0da8b3f2f4b15f589db255c992d5/scripts/apply_p243_rung.py>
- Public z-sandbox runner: <https://github.com/nordeim/ledgersg/blob/7b064512466f7bed12ed54a3900ff9a0a68ce2bd/docker/run_z_sandbox_tests.sh>
- Prior reports: `docs/Independent_Code_Review_Audit_Report_2026-12-19_11.md`, `_12.md`, `_13.md`, `_14.md` at the source baseline.

### 14.2 Regulatory primary sources

- IRAS, **GST InvoiceNow Requirement** (phases, exclusions, scope, transaction dates, earlier-of deadlines and five-year records): <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)** (five-year corrections, S$3,000/5% administrative concession, revised figures, 14-day request completion): <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
- IRAS, **Responsibilities of GST-registered businesses** (accurate/timely returns and records): <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/responsibilities-of-a-gst-registered-business>

---

## 15. Final decision

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST filing or mandatory InvoiceNow reliance on the reviewed tree/public mirror. The codebase has absorbed a large number of prior findings and the MFA/schema controls are materially stronger, but the current InvoiceNow engine still lacks the regulatory applicability/date/exclusion semantics required for truthful compliance status, and manual corrections plus DB evidence provenance remain incomplete.

**Conditional synthetic-demo GO** only after external access containment, non-public secrets, synthetic records and clear non-production labeling. A production reconsideration requires H01–H06 remediation, M01/M02 closure, honest migration provenance, and executed E01–E15 evidence on the same immutable release artifact.
