# LedgerSG — Independent Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation and Executed Public E2E

| Field | Value |
|---|---|
| Report date | 21 December 2026 (Asia/Singapore) |
| Mode | Mode C — independent audit/review. No application source, schema, canonical accounting record, organisation policy, shared MFA device or deployment setting was modified. This report is the only intended repository addition. |
| Repository | `https://github.com/nordeim/ledgersg.git` |
| Source baseline | `main` @ **`b6a1f3e89629b817f0fa0309dcd6b5e6456e706d`** |
| Runtime-relevant source baseline | **`2e803f7e`**; subsequent commits change a web test, Docker/runner/docs and audit reports, with **no backend application or schema delta** |
| Live backend baseline | **`2e803f7e`**, self-reported by public health |
| Schema reviewed | `apps/backend/database_schema.sql` **v1.2.89**, 12,914 lines, SHA-256 **`be64d7559c2e2610f9215897a2aa77fac87ceaea18ec9e95e7adb240b8dcfd69`** |
| Recent schema commits traced | P263 `25c7dc7f`, P264 `72bc0742`, P265 `d3f75a3`; P263→P265 is **+245/−9 lines** |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `2026-12-19_{11,12,13,14,15}.md` and `2026-12-20_{1,2}.md` |
| Release decision | **NO-GO for production statutory reliance, real customer data, real credentials, production upgrades or live GST/InvoiceNow compliance use. Synthetic-demo use only after external access containment and secret rotation.** |
| Schema decision | **Do not certify fresh-load or held-volume upgrade parity from this review.** Recent rungs contain material improvements, but current schema/application mismatches and migration-assurance gaps remain. No PostgreSQL migration/load was executed in this environment. |

> Engineering review, not legal advice, an IRAS certification, an accredited InvoiceNow assessment or a penetration test. **Verified** means directly observed in current source, repository metadata, primary guidance, a focused source-function execution, or a public response during this review. **Reasoned** means a source-backed inference whose complete runtime branch was not executed here. **Unverifiable** identifies an environment boundary. No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption key or signing-key value is reproduced in this report.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | **1** | LSG27-C01 |
| High | **9** | LSG27-H01 … LSG27-H09 |
| Medium | **12** | LSG27-M01 … LSG27-M12 |
| Low | **3** | LSG27-L01 … LSG27-L03 |
| Informational | **4** | LSG27-I01 … LSG27-I04 |
| **Total** | **29** | Deduplicated by root cause; assurance limitations are separated from product defects. |

### 1.2 Decision in one page

1. **The public signing-key issue is still live, not historical.** A token freshly issued to this audit by the live service validated offline against the repository-published development fallback key. This was an own-token signature comparison only; no forged token was created or sent. **LSG27-C01**.
2. **The public host is a development mirror exposed as a service.** DEBUG HTML and the Django admin are reachable, plain HTTP returns health content, refresh/hint cookies lack `Secure`, the web serves Next development assets, and the shared demo Owner reports MFA disabled. **LSG27-H01**.
3. **A current v1.2.88/v1.2.89 schema–service mismatch breaks a normal GST workflow.** An approved out-of-scope invoice causes F5 recomputation to return HTTP 500 because automatic coverage writes classify it `OUT_OF_SCOPE` without the newly mandatory `exclusion_reason`. **LSG27-H02**, reproduced live.
4. **P265 aligned InvoiceNow membership to the F5 tax point, but IRAS uses a separate transaction-date rule.** Issued supplies follow document issuance date; purchases may follow issuance or accounting posting date in the documented case. Tax-point alignment is not a valid substitute. **LSG27-H03**.
5. **Applicability and exclusions are not modelled.** Every F5 compute builds coverage without an organisation cohort/effective-date decision, and a live reverse-charge purchase became a reportable `STANDARD_RATED` row despite IRAS excluding reverse-charge transactions from InvoiceNow submission. **LSG27-H04/H05**.
6. **Both filing-date defects are live.** Automatic deadlines used 20 December when Singapore’s civil date was 21 December, proving the aware-timestamp `.date()` bug. The manual declaration retained the 31 December due date after early filing instead of receiving the effective earlier deadline. **LSG27-H06/H07**.
7. **Manual declarations are immutable without a correction lifecycle.** The trigger blocks every update/delete and no supersede/reverse/withdraw route exists. **LSG27-H08**.
8. **A journal link can still overstate reconciled cash.** Any non-reversed journal credits the full allocation without proving a matching, directionally correct base-currency cash leg. **LSG27-H09**, source-backed and not dynamically replayed here.
9. **Prior remediation is substantial but incomplete.** This run independently confirmed the ordinary F5 arithmetic, ZR/ES distinction, timestamp-only `DECLARED` state, filing-time automatic rebuild, typed UUID errors, active-organisation filtering, shared TOTP replay policy, scoped logout, canonical session revocation and browser reload persistence. The earlier reports must not be described as fully cleared.

### 1.3 Immediate actions

1. **Contain the mirror first:** withdraw or Cloudflare-Access-gate both hostnames; inject non-public high-entropy signing/envelope/recovery secrets; revoke every session; rotate the demo credential; use named MFA-backed users; serve production Django/Next profiles; enforce HTTPS/HSTS and `Secure` cookies.
2. **Stop automatic OS/OP writes from aborting F5:** derive an approved exclusion reason before insertion or persist an explicit review-required state. Keep the CHECK; do not weaken it. Add fresh and held-volume routed tests for OS, OP, mixed and reclassified documents.
3. **Separate F5 and InvoiceNow calendars:** retain tax-point computation for F5, but add an InvoiceNow-specific issuance/posting transaction-date decision by direction and document availability.
4. **Add applicability and exclusion as first-class states:** `NOT_YET_MANDATED`, `NOT_REQUIRED`, `IN_SCOPE_PENDING`, `SUBMITTED_EVIDENCED` and `UNKNOWN_REVIEW_REQUIRED`; never put these into overdue/compliant denominators by default.
5. **Use Singapore civil dates and effective deadlines:** convert aware filing timestamps before taking a date, and project the correct effective deadline for immutable manual rows at read time or through a versioned successor.
6. **Add controlled corrections and evidence proof:** append-only manual supersession, complete linked actor/time immutability, journal cash-leg verification, late-evidence status, and an MFA `mfa_state_changed` refusal.
7. **Freeze a release artifact for evidence:** fresh PG17 load, genuine v1.2.81→v1.2.89 populated upgrade, interruption/resume, normalized catalog-definition comparison, app-role HTTP scenarios, two-connection races and real browser/API workflows. Counts and a version label are insufficient.

---

## 2. Scope, architecture, method and evidence boundaries

### 2.1 Architecture and trust boundaries assessed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS. Browser access tokens are held in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up.

GST F5/F7/F8 is a **local statutory-record and transcription workflow**, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are distinct external states. The public pair is the documented four-service development mirror (PostgreSQL, Redis, Django and Next development serving) exposed through Cloudflare Tunnel.

Review dimensions covered: correctness, security, data integrity, regulatory behaviour, error handling, concurrency, performance cues, testing/assurance, maintainability, deployment consistency and dependency/framework constraints.

### 2.2 Method and skills

The repository’s `code-review-and-audit` severity/evidence workflow and `webapp-testing-journey` expected-versus-observed method were applied. The requested architecture, deployment, API, Docker and prior-audit documents were reviewed by current and finding-bearing sections; the very large historical addenda were not represented as a line-by-line read. Current source, Git history and executable public behaviour were treated as stronger evidence than status prose.

### 2.3 Executed and not executed

**Executed/observed in this review:**

- Fresh clone, current commit/path history, schema delta and current source inspection.
- Live health, admin/DEBUG/plain-HTTP/CORS/header probes and malformed-UUID contract check.
- Own-token offline HS256 comparison against the published development candidate; no token forgery or replay.
- Authenticated demo reads, refresh/logout lineage checks, canonical single-session revocation and session cleanup.
- Real Chromium login, dashboard reload, Reports, GST F5, Settings/MFA read-only navigation and logout.
- Isolated live GST scenarios with independently calculated expected values, followed by soft-deactivation of every created organisation.
- Focused source-function executions for deadline, classification, late-evidence and missing-device branches.
- Frontend install, typecheck, lint, full Vitest, production build and npm audit; backend Ruff mechanical gates.
- Current IRAS primary guidance for InvoiceNow, registration and F7; current GitHub repository/branch metadata.

**Not executed / unverifiable here:**

- Backend pytest, mypy, pip-audit, RLS smoke and the repository’s full Docker 86-spec runner. Python 3.11.2 is below the declared >=3.12 floor; Docker and PostgreSQL binaries/server were unavailable.
- Fresh or held-volume PostgreSQL 16/17 schema load, populated backup/restore, direct catalog-definition comparison or app-role direct-SQL probes.
- Live TOTP enrolment/disable/recovery, WebAuthn ceremony or shared-account MFA mutation. These were deliberately excluded to avoid changing the supplied account.
- Live settlement journal-link, direct linked-metadata mutation, large-period benchmark or two-connection MFA/settlement race.
- Real myTax/C5/accredited AP submission or acknowledgement.

These are **scope limitations, not passes**. Section 13 provides the required follow-up evidence.

---

## 3. Critical finding

### LSG27-C01 — Live access tokens still validate against the repository-published signing fallback

- **Location:** `docker/run_z_sandbox_tests.sh:62`; `apps/backend/config/settings/base.py:391`; live API `2e803f7e`.
- **Description:** The runner exports a predictable development `Z_SANDBOX_SECRET_KEY`, and SimpleJWT uses Django’s `SECRET_KEY` for HS256 signing.
- **Evidence:** After normal demo login, HMAC-SHA256 was recomputed over only this audit’s own access token. Its signature matched the extracted runner-fallback candidate. Only the boolean result is recorded. **Verified live.**
- **Impact:** A source reader who can construct valid user/session claims may be able to mint accepted tokens, subject to current user state, membership, token epoch, lineage and step-up checks. This threatens every tenant and all accounting evidence on the mirror. No third-party exploitation was attempted or alleged.
- **Recommended fix:** Gate or withdraw the hostnames first; inject high-entropy non-public key material; add published-candidate startup denylist checks; revoke all sessions; rotate MFA/AP envelope and recovery secrets independently; repeat the own-token non-match check.
- **Confidence:** **Verified.**

---

## 4. High-severity findings

### LSG27-H01 — Public development serving, DEBUG/admin exposure, plaintext HTTP and non-Secure cookies persist

- **Location:** Public web/API; `docker/docker-compose-z-dev-sandbox.yml:18,37,238`; `apps/backend/config/settings/development.py:25,139-140`.
- **Evidence:** Live `GET /admin/login/` returned 200 Django administration HTML; an unknown API route returned DEBUG technical HTML; plain-HTTP health returned 200 with content; both refresh and hint cookies lacked `Secure`; web HTML contained Turbopack/development markers; API CSP remained **report-only**. The shared account’s read-only MFA endpoint returned `enabled:false`. **Verified live.**
- **Impact:** Cleartext credential/session exposure on hostile networks, route/source disclosure, avoidable administrative attack surface, and no meaningful individual attribution for a shared privileged account.
- **Recommended fix:** Production Django/Next serving, `DEBUG=False`, no public admin/debug toolbar, HTTPS-only ingress/HSTS, `Secure` cookies, enforcing CSP, named MFA-backed users and synthetic data only until re-tested.
- **Confidence:** **Verified.**

### LSG27-H02 — Automatic OS/OP coverage rows violate the new exclusion CHECK and abort F5 compute

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:126-213,341-364`; `apps/backend/database_schema.sql:12742-12746`; compute/filing callers in `apps/gst/services/return_service.py`.
- **Description:** `_supply_type` correctly returns `OUT_OF_SCOPE` for OS/OP, but `build_coverage_ledger` supplies no `exclusion_reason`. v1.2.88 requires a nonblank reason for that type.
- **Evidence:** In an isolated live organisation, an RS purchase first computed successfully. After an ordinary OS sales invoice was approved, forced F5 recomputation returned **HTTP 500 `internal_error`**. The following coverage read reported `missing_source_rows: 1`. The previous run’s compute transaction therefore did not silently succeed with partial output. **Verified live and at source.**
- **Impact:** A valid source classification can block compute or filing and produce an untyped operational failure. This is a current schema/application regression, not merely a display issue.
- **Recommended fix:** Define the approved exclusion taxonomy from source codes and persist its basis, or route ambiguous cases to review before insertion. Preserve the CHECK. Test fresh/held-volume OS, OP, mixed, reclassification and complete F5 rollback paths.
- **Confidence:** **Verified.**

### LSG27-H03 — InvoiceNow coverage uses the F5 tax point instead of the InvoiceNow transaction-date rule

- **Location:** `coverage_service.py:227-246`; identical period-basis reads at 388-416, 472-479 and 541-548; P265 change and `test_coverage_period_basis_p265.py`.
- **Description:** Membership is selected by `COALESCE(tax_point_date, issue_date)`. That is appropriate for F5 computation but is not the separate InvoiceNow rule.
- **Evidence:** Current IRAS guidance assigns supplies with an invoice by **document issuance date**, other supplies by accounting posting date, and purchases by issuance or posting date in the documented input-tax case. Primary source: IRAS “GST InvoiceNow Requirement”, *Scope of Invoice Data Submissions and Deadlines*.
- **Impact:** Early payment can move an issued invoice into a different InvoiceNow return/deadline population from the population IRAS defines, causing omission, wrong-period inclusion or false overdue state. This is a P265 regulatory regression risk even though it improves internal F5 reconciliation.
- **Recommended fix:** Add a dedicated coverage transaction-date decision; preserve and disclose any intentional variance from F5 rather than forcing identical populations. Add cross-period early-payment, purchase-posting, credit/debit-note and cross-year tests.
- **Confidence:** **Verified** current code and IRAS rule; runtime misassignment **Reasoned**.

### LSG27-H04 — No per-organisation InvoiceNow applicability/cohort decision drives status

- **Location:** `build_coverage_ledger` and `coverage_position`; `return_service.py` compute caller.
- **Description:** Every F5 compute materialises coverage without an evidence-backed implementation date/cohort decision.
- **Evidence:** Current IRAS phases adoption from 2025 through 2031 and excludes overseas entities and businesses liable wholly due to Reverse Charge. No such applicability model or status exists in the coverage path.
- **Impact:** A business with no current statutory obligation can be shown as pending/overdue/non-compliant; an excluded entity receives unnecessary work; a mandated business lacks a reliable implementation-date control.
- **Recommended fix:** Persist registration basis, application/effective dates, incorporation date, applicable annual-supply band, group/division status, overseas/RC-only exclusion and notified implementation date with review evidence. Compute applicability before row status.
- **Confidence:** **Verified** missing capability and primary rule; runtime status effect **Reasoned**.

### LSG27-H05 — Reverse-charge and other excluded transactions can become reportable coverage rows

- **Location:** `coverage_service.py:126-213`, especially the aggregate-GST early return at 154-156 and OVR mapping at 207-213.
- **Description:** Positive GST immediately yields `STANDARD_RATED`; zero-GST OVR rows become `ZERO_RATED`. Deemed supplies, exempt financial services/digital-payment-token transactions and import permits have no statutory exclusion taxonomy.
- **Evidence:** A live `PURCHASE_INVOICE` with `supply_class=IMPORTED_SERVICE` and RS tax produced a coverage row with `supply_type: STANDARD_RATED`, no exclusion and `PENDING`. Focused source execution returned `STANDARD_RATED` for positive-GST OVR and `ZERO_RATED` for zero-GST OVR. IRAS explicitly says reverse-charge transactions need not be submitted. **Verified live/source.**
- **Impact:** Excluded rows can enter submission and exception populations, producing false non-compliance and potentially unnecessary submissions.
- **Recommended fix:** Evaluate statutory exclusions before generic classification; persist `REVERSE_CHARGE`, `DEEMED_SUPPLY`, `EXEMPT_FINANCIAL_OR_DPT`, `IMPORT_PERMIT` and other reasons with `NOT_REQUIRED`, excluded from overdue/submission denominators.
- **Confidence:** **Verified.**

### LSG27-H06 — Filing timestamps are truncated in UTC/server date semantics, not Singapore civil date

- **Location:** `coverage_service.py:78-100`, specifically `gst_return.filed_at.date()` at line 95.
- **Description:** An aware timestamp is converted with `.date()` without first converting to the statutory civil timezone.
- **Evidence:** Focused execution for 20 Dec 16:30 UTC (21 Dec 00:30 SGT) returned **20 Dec**, while Singapore’s date was **21 Dec**. Independently, the live early-filing scenario produced automatic deadlines of **2026-12-20** while the audit’s Singapore date was **2026-12-21**. **Verified at both layers.**
- **Impact:** Filings between midnight and 08:00 SGT can receive a deadline one day too early and become overdue prematurely.
- **Recommended fix:** Use the organisation/Asia-Singapore civil date before comparison and define whether the timestamp means local preparation or externally acknowledged filing. Test 15:59:59/16:00 UTC, month-end and year-end.
- **Confidence:** **Verified.**

### LSG27-H07 — Manual declarations retain the pre-filing deadline

- **Location:** `coverage_service.py:306-324,711`; immutable manual guard at `database_schema.sql:12752-12779`.
- **Description:** Filing rebuilds source-linked rows but deliberately skips manual declarations. Their stored deadline is not refreshed or projected at read time.
- **Evidence:** In the same live early-filing scenario, automatic deadlines became 2026-12-20 while the manual declaration remained **2026-12-31**, the original filing due date. **Verified live.**
- **Impact:** A pending manual row can avoid the earlier-of deadline after early filing, understating overdue status and weakening every coverage KPI.
- **Recommended fix:** Preserve immutable evidence but derive an effective deadline from the relevant return at read time, or introduce a versioned successor that carries the corrected basis. Test manual-only rows, source collisions and early/on-time/late filing.
- **Confidence:** **Verified.**

### LSG27-H08 — Manual coverage declarations have no controlled correction mechanism

- **Location:** v1.2.88 `gst.coverage_guard_manual_evidence`; `apps/backend/apps/peppol/urls.py:19-39`; `declare_document` / `InvoiceNowCoverageView`.
- **Description:** The trigger refuses every manual-row UPDATE/DELETE, while the API exposes create/read only. There is no supersession, reversal, withdrawal or correction state.
- **Evidence:** Direct trigger and route source; the preservation tests establish immutability, not a correction journey.
- **Impact:** A wrong date, amount, channel, counterparty or evidence reference remains permanently operative. Operators must leave known incorrect statutory evidence, key a duplicate differently, or use privileged database intervention.
- **Recommended fix:** Add `supersedes_declaration_id`, terminal `REVERSED`/`SUPERSEDED` state, reason/actor/timestamp and an audit-critical correction transaction; position reads use only the effective successor while retaining the full chain.
- **Confidence:** **Verified** source surface; operational impact **Reasoned**.

### LSG27-H09 — A journal link can overstate reconciled cash

- **Location:** `apps/backend/apps/gst/services/return_service.py:4956-4979`.
- **Description:** Payment and bank evidence now receive direction/void/currency checks, but any non-reversed linked journal adds the full allocation to `reconciled` without inspecting journal lines, cash account, amount, direction or base currency.
- **Evidence:** Direct current source. The comment calls this an “explicit-journal doctrine”; that is an attestation, not cash reconciliation. No live journal-link fixture was created in this run.
- **Impact:** A non-cash or underfunded journal can make a return read `CASH_RECONCILED`, misstating settlement evidence even when statutory boxes are correct.
- **Recommended fix:** Validate posted, unreversed, directionally matching base-currency cash legs; cap recognition at eligible cash and consume each leg once. Otherwise expose `ATTESTED_NOT_CASH_RECONCILED`. Test non-cash, partial, opposite-direction, reversed and split journals.
- **Confidence:** **Reasoned** from deterministic source; runtime branch not replayed.

---

## 5. Medium-severity findings

| ID / location | Description, evidence and impact | Recommended fix | Confidence |
|---|---|---|---|
| **LSG27-M01** — `database_schema.sql:12848-12865`; `scripts/apply_p265_rung.py:59-76` | **Linked actor/time remain mutable.** The status-unchanged comparison removes `linked_at` and `linked_by` as well as the evidence IDs. IDs are attach-once, but same-ID actor/time rewrites pass. This weakens provenance after linking or reversal. | Pin the complete linkage tuple after first attachment; add direct-SQL metadata-only tests as the app role. | **Reasoned** from trigger logic. |
| **LSG27-M02** — `mfa_service.py:881-910` | **Mid-flight factor deactivation fails open.** `verify_login_code` returns successfully when the confirmed device disappears. Focused source execution with no device returned `None`, confirming the success branch. A password-verified login racing factor disable can become single-factor. | Return typed `mfa_state_changed`; re-check factor state and token epoch immediately before minting; add a two-connection regression. | **Verified branch / Reasoned race impact.** |
| **LSG27-M03** — `coverage_service.py:126-213` | **Mixed/missing evidence becomes confident classification.** Positive GST yields one document-level `STANDARD_RATED`; otherwise SR > ZR > ES > OS wins; missing evidence falls back to `ZERO_RATED`. Focused execution confirmed a mixed SR+ZR document collapses to SR and no-evidence becomes ZR. | Preserve component-level amounts or use `MIXED_REVIEW_REQUIRED`; use `UNKNOWN_REVIEW_REQUIRED` for absent evidence and exclude unknowns from compliant/overdue denominators. | **Verified.** |
| **LSG27-M04** — `coverage_service.py:865-883` | **Late evidence is indistinguishable from timely submission.** Any `evidence_ref` returns `SUBMITTED` before timestamp/deadline logic. A focused late-receipt case returned `SUBMITTED`, not a late state. | Add independent evidence, acknowledgement and timeliness dimensions (`LATE_SUBMITTED`, `TIMING_UNKNOWN`); preserve receipt time/source. | **Verified.** |
| **LSG27-M05** — `scripts/_stamp_schema_rung.py:55-93`; `docker/run_z_sandbox_tests.sh:188-203` | **Migration provenance remains unreliable.** `_ordered_history_gate` returns `True` on *any* failed history query, not just a missing ledger; it checks only the latest version, not prerequisite completeness. The runner rewrites `fresh-boot` provenance to `manual` to satisfy an apply-path test. | Fail closed on query errors; require an ordered manifest/per-rung postconditions; preserve truthful fresh-boot provenance; compare full catalog definitions rather than counts. | **Verified source / Reasoned impact.** |
| **LSG27-M06** — `database_schema.sql:12501-12504` and statutory FK family | **Five-year retention conflicts with cascade-delete design.** Coverage rows cascade from organisation and return; privileged hard deletion can erase evidence despite append-only row triggers. The schema contains 50 textual `ON DELETE CASCADE` declarations, so the family requires an explicit retention review. | Prohibit statutory hard deletes; add retention-aware archive/legal hold and `RESTRICT` where appropriate; test owner-role cascades and cessation scenarios. | **Reasoned.** |
| **LSG27-M07** — `coverage_service.py:285-373,886-995`; `peppol/views.py:378-410` | **Coverage remains unbounded at scale.** Existing-row reads/prefetch/scoped transmissions are improvements, but `update_or_create` still runs per document, rows are collected in memory, reads are unpaginated and the view performs three reconciliation passes. No benchmark was run. | Use bounded batches/set-based writes, a stable snapshot, paginated row reads with complete totals and query/lock-duration tests at 1k/10k/max supported documents. | **Reasoned.** |
| **LSG27-M08** — `dashboard_service.py:195-246`; `apps/web/src/shared/schemas/dashboard.ts:10,46`; `dashboard-client.tsx:268-309` | **Degraded backend state is not represented by the web contract/UI.** Backend emits `dashboard_state: degraded` and `UNAVAILABLE`, but the frontend enum omits `UNAVAILABLE`, no source reference consumes `dashboard_state`, and the UI renders a percentage/zero-shaped figures. A failure can look like a healthy nil position. | Add a discriminated unavailable state, hide placeholders, provide retry and render-test degraded→healthy recovery. | **Verified contract mismatch / Reasoned UI outcome.** |
| **LSG27-M09** — `dashboard_service.py:463-507` | **Rolling sales are not a statutory GST registration test.** The formula uses trailing `today-365 … today` inclusively (366 dates), document totals rather than taxable-supply classification, and no prospective evidence. IRAS uses calendar-year taxable turnover or supported next-12-month expectation and excludes exempt/out-of-scope/capital-asset sales. Backend labels it non-statutory, but the visible card still says “GST Threshold” with `SAFE`. | Route statutory decisions through the dedicated turnover monitor; expose calendar and prospective bases; label this card as rolling sales and remove compliance-colored `SAFE`. | **Verified formula and IRAS rule / Reasoned reliance risk.** |
| **LSG27-M10** — `banking/services/reconciliation_service.py:442-457` | **Exact reconciliation has no supported adjustment-posting workflow.** Exact matching is now enforced, but bank fee/rounding/FX variance requires an adjustment workflow that remains registered rather than implemented. Operators must manually post outside the reconciliation guardrail. | Add reviewed adjustment proposal, explicit account/GST treatment, balanced journal, immutable linkage and exact post-adjustment reconciliation. | **Verified registered gap / Reasoned impact.** |
| **LSG27-M11** — `apps/web/.../reports/coverage-dialog.tsx:213-245`; API view `peppol/views.py:381-410` | **Incomplete coverage can show an all-clear.** The green message depends only on `never_submitted + declared == 0`, not `missing_source_rows`, `extra_source_rows`, `stale_source_rows` or `ledger_stale`. The current tests pin a clean zero posture but no stale fixture. | Render reconciliation warning first with all counts; reserve success for a complete, fresh, known ledger; add every discrepancy and empty-valid-period test. | **Verified branch / Reasoned rendered impact.** |
| **LSG27-M12** — GitHub `main` metadata | **No branch protection or required status checks.** Current API returned `protected:false`, `protection.enabled:false` and no required checks. Local CI doctrine is not enforced at the hosting boundary. | Require reviewed PRs, linear history, full backend/web/E2E/migration lanes and code-owner review for schema/auth/GST; disallow force-push/deletion. | **Verified.** |

---

## 6. Low-severity and informational findings

### Low

| ID / location | Description, evidence, impact and recommended fix | Confidence |
|---|---|---|
| **LSG27-L01** — `coverage-dialog.tsx:170-177` | **UI copy states the superseded deadline rule.** It still says “the GST filing date vs the document’s own due date,” although the backend now uses filing date vs filing due date. Correct the copy and add a contract-text test to prevent conflicting operator guidance. | **Verified.** |
| **LSG27-L02** — `docker/z-sandbox-tests-execution_SKILL.md:134-148,205-218`; `docker/README.md` manual sections | **Runbook values contradict current headers.** Procedure text still includes expected 42/141 and 1359 while current posture is 48/157 and 1361. Derive every expected value from the manifest at run time and quarantine dated transcripts. | **Verified.** |
| **LSG27-L03** — GitHub repository description | **Absolute “100% secure” claim remains.** Current repository metadata still makes that unsupported assertion despite the live findings. Replace it with a scoped, evidence-backed description. | **Verified.** |

### Informational

| ID | Assessment |
|---|---|
| **LSG27-I01 — External statutory boundary** | Local `FILED`, Peppol `DELIVERED`, an operator declaration and AP configuration are not IRAS acceptance. No myTax/C5/accredited AP acknowledgement was produced. Preserve these distinctions in every badge/export. **Verified boundary; external acceptance unverifiable.** |
| **LSG27-I02 — Migration certificate unavailable here** | No fresh PG17 load, genuine populated .81→.89 upgrade, interrupted/resumed apply or normalized fresh-vs-upgraded catalog comparison was executed in this environment. Do not interpret this report as “no schema regression.” |
| **LSG27-I03 — Test evidence is layer-specific** | This run independently proves frontend **1361/1361**, TypeScript, production build, Ruff mechanical gates and npm audit. It does not independently prove backend 4637, mypy, pip-audit, RLS smoke or the full Docker E2E 86. Project-reported totals remain project evidence. |
| **LSG27-I04 — Framework compatibility register** | Django remains 6.0.11 because `django-celery-beat==2.9.0` constrains Django below 6.1. This is not itself a vulnerability finding; do not claim a completed 6.1 upgrade. Track a compatible release and rerun the full matrix before changing pins. |

---

## 7. Recent `database_schema.sql` regression review

### 7.1 Verified change set

`git diff --numstat 25c7dc7f^..d3f75a3 -- apps/backend/database_schema.sql` returned **245 insertions / 9 deletions**. The only removed content shown by the zero-context diff was two superseded deadline comments; the remaining deleted lines were context/comment relocation. Current file length is 12,914 lines and its hash matches the P273 mirror record.

| Change | Source-backed purpose | This review’s verdict |
|---|---|---|
| P263 / v1.2.87 era | Coverage deadline comments, build/file remediation, settlement direction/currency handling, migration-script corrections | Useful fixes. Automatic rebuild is live, but UTC and manual-deadline residuals are independently reproduced. Journal evidence remains open. |
| P264 / v1.2.88 | `is_manual`, backfill, exclusion/GST CHECKs, manual-evidence trigger, bank-import identity indexes | Correct direction for provenance and dedupe, but automatic OS/OP writes now violate the CHECK (H02) and manual evidence has no correction lifecycle (H08). |
| P265 / v1.2.89 | Attach-once cash-evidence IDs | Re-point/unlink closure is real at source; actor/time metadata remains mutable (M01). The same wave’s code-only tax-point membership change creates H03 risk. |
| P266–P273 | No schema-rung move; E112 object-set checks and coverage UI/read improvements | No new schema-rung regression identified in the inspected delta. E112 remains count-based and needs catalog/behavior supplementation. |

### 7.2 Static schema observations

Textual declarations in the current file: **60 `CREATE TABLE`, 25 ENABLE RLS, 24 FORCE RLS, 82 CREATE POLICY, 48 `SECURITY DEFINER` occurrences and 50 `ON DELETE CASCADE` occurrences**. These are source-text counts, not a live catalog census and not proof of policy correctness. The project’s **48 domain objects / 157 policies** is a separate framework-excluding runtime metric and was not independently queried here.

Positive controls observed:

- PostgreSQL >=16 guard and `\set ON_ERROR_STOP on` are present.
- Composite tenant-evidence keys, settlement reversal guards and attach-once IDs address earlier cross-tenant/race classes.
- Manual evidence is protected from silent rebuild overwrite.
- TOTP skipped-window and session-revocation objects support the improved authentication design.
- P264/P265 apply scripts include object postconditions and rung-specific stamping; a standalone P258 apply script now exists.

Cautions:

- `DROP SCHEMA IF EXISTS … CASCADE` at SQL 92-98 makes the file a **fresh-install artifact**, never an in-place upgrade shortcut.
- v1.2.89’s metadata carve-out is incomplete (M01).
- The coverage CHECK and automatic writer disagree (H02).
- History-query failure remains fail-open (M05), and the mirror rewrites provenance (M05).
- Retention/cascade behavior needs a statutory design review (M06).

### 7.3 What cannot be certified

A complete fresh SQL parse/load, populated v1.2.81→v1.2.89 upgrade, interrupted/resumed migration and fresh-vs-upgraded normalized catalog comparison were not executed here. Preserve restorable backups and actual catalogs/history before remediation. Verify both databases independently under the least-privilege app role. Version strings, object counts and postcondition markers are not equivalent to business-rule parity.

---

## 8. MFA and session assessment

### Improvements independently supported

- Login and step-up both call `_replay_refused`; the earlier raw-counter divergence is gone at source.
- Replay accounting uses conditional updates; skipped-window availability, recovery-code normalization/pepper support, scope/session-bound step-up and sensitive-event revocation are present.
- Live refresh/logout testing showed the rotated access token rejected, the rotated refresh token rejected with `refresh_revoked`, and an independent session surviving with HTTP 200.
- Canonical `DELETE /api/v1/auth/sessions/{jti}/` returned 200 and revoked the selected owned session. An initial no-slash request was a harness error and is not reported as a product defect.
- Browser logout returned HTTP 200; remaining diagnostic sessions were explicitly revoked through the canonical session-revocation endpoint.

### Residual posture

- M02 is a narrow fail-open lifecycle race and needs a two-connection test.
- The public demo account is factorless, which is a demo observation, not proof of production policy. It is nevertheless unsafe as a shared internet-facing Owner.
- No shared-user MFA setting was changed. Enrolment, recovery, WebAuthn and lockout-lifecycle behavior are therefore not dynamically certified in this round.

**MFA verdict:** materially improved at source and in scoped session behavior; production approval still requires the race fix, real named-user ceremonies and removal of the public development/shared-Owner posture.

---

## 9. GST F5/F7/F8 and InvoiceNow assessment

### 9.1 Independently reproduced F5 arithmetic

In an isolated monthly organisation, the fixture contained S$1,000 SR sales, S$200 ZR sales, S$50 ES sales and S$400 eligible TX purchases, all at 9% where applicable. With no other adjustments, the independently expected and observed values were:

| Box | Meaning | Expected | Observed |
|---|---|---:|---:|
| 1 | Standard-rated supplies | 1,000.00 | **1,000.00** |
| 2 | Zero-rated supplies | 200.00 | **200.00** |
| 3 | Exempt supplies | 50.00 | **50.00** |
| 4 | Total supplies | 1,250.00 | **1,250.00** |
| 5 | Taxable purchases | 400.00 | **400.00** |
| 6 | Output tax | 90.00 | **90.00** |
| 7 | Input tax claimable | 36.00 | **36.00** |
| 8 | Net GST | 54.00 | **54.00** |

The same run produced distinct `STANDARD_RATED`, `ZERO_RATED` and `EXEMPT` coverage labels and a timestamp-only declaration read `DECLARED`, not `SUBMITTED`. These are meaningful closures; they do not offset H02–H09.

### 9.2 F7/F8 boundaries

- Current source applies the calendar five-year correction window to amendment, request and F7 filing seams. IRAS primary guidance confirms the five-year rule, 14-day request completion, revised figures, and the S$3,000 net-GST plus 5% other-box administrative-concession criteria.
- This review did not certify a complete concession-eligibility engine or every special case, including zero-supply denominators and auditor-issued deadlines.
- F8 retained-asset behavior was not re-executed here; previous reports’ F8 results are not relabelled as this round’s execution.
- Local `FILED` is not evidence of myTax receipt or acceptance.

### 9.3 InvoiceNow release blockers

H02–H08 collectively prevent statutory reliance: automatic OS failure, wrong-period population, missing applicability, missing exclusions, UTC and manual deadline defects, and no correction path. M03/M04/M11 further prevent a trustworthy completeness and timeliness denominator. H01/C01 make the public mirror unsuitable for any real compliance data.

---

## 10. Executed public E2E matrix

| ID | Scenario | Observed result | Verdict |
|---|---|---|---|
| E01 | HTTPS health and build | 200; healthy, connected, version 1.0.0, `build_sha=2e803f7e`; reduced body only | **Pass — connectivity/provenance label only** |
| E02 | Plain HTTP, admin, unknown route, cookies, Next bundle | Plain HTTP 200; admin 200; DEBUG HTML; non-Secure cookies; development assets; API CSP report-only | **FAIL — H01** |
| E03 | Own-token published-key comparison | HS256 signature matched repository fallback | **FAIL — C01** |
| E04 | Attacker-origin CORS preflight | 200 with no `Access-Control-Allow-Origin` | **Pass** |
| E05 | Login, me, MFA read, organisations | Login/me 200; demo MFA disabled; two active orgs, zero inactive by default | **Pass for contracts; unsafe shared-account posture** |
| E06 | Refresh → logout → retained access/refresh replay | Target access 401; retained refresh 401 `refresh_revoked`; independent session 200 | **Pass** |
| E07 | Canonical single-session revoke | Trailing-slash endpoint returned 200; selected owned session revoked | **Pass** |
| E08 | Real Chromium journey | Login → dashboard → reload remains dashboard → Reports → GST F5 → Settings/MFA → logout; no page/console errors | **Pass** |
| E09 | Mixed ordinary F5 | Boxes 1–8 exactly 1000/200/50/1250/400/90/36/54 | **Pass** |
| E10 | Timestamp-only manual declaration | HTTP 201; subsequent status `DECLARED`, evidence null | **Pass — original overstatement closed** |
| E11 | Early local filing and coverage rebuild | Automatic deadlines 2026-12-20 vs SGT date 2026-12-21; manual deadline remained 2026-12-31 | **FAIL — H06/H07** |
| E12 | Reverse-charge coverage | RS imported-service purchase became `STANDARD_RATED`, not excluded | **FAIL — H05** |
| E13 | OS automatic coverage write | F5 recompute HTTP 500; next read `missing_source_rows=1` | **FAIL — H02** |
| E14 | Malformed coverage return UUID | HTTP 400 `coverage_invalid_return_id` | **Pass** |
| E15 | Cleanup | Every created organisation soft-deactivated with HTTP 204; API/browser sessions logged out or revoked | **Pass** |

### Harness corrections kept separate from product findings

- A full tax invoice above S$1,000 correctly required customer address; the fixture was corrected rather than weakening the control.
- Filing a still-open period was correctly refused; the scenario moved to a closed period to test early filing.
- The first browser attempt filled fields before React hydration and emitted no login POST. Waiting for hydration produced a valid journey.
- A session-revoke request without the documented trailing slash produced Django’s APPEND_SLASH RuntimeError. Retesting the canonical URL returned 200; this is not reported as an application bug.

---

## 11. Prior-report reconciliation

**Status vocabulary:** **Closed-source** means the current source contains the narrow remediation but this review did not replay its original dynamic repro. **Verified live** means independently observed in this round. **Partial** means a material residual remains. **Open** means no adequate current remediation was found. Historical results are not relabelled as this round’s evidence.

### 11.1 Reports 11–15

| Report | Current disposition |
|---|---|
| **2026-12-19_11** | **DB-01/DB-02 Partial** — extraction, standalone rungs and postconditions improved, but fail-open history/provenance and full catalog parity remain. **FIN-01 Partial** — signed bank direction fixed at source, journal arm remains H09. **GST-01 Partial** — original filing rebuild fixed, H06/H07 remain. **GST-02 Partial** — pure ZR fixed, H02/H05/M03 remain. **GST-03 Partial** — timestamp-only fixed, late evidence M04 remains. **GST-04 Closed-source** — F7 filing-window gate now exists. **MFA-01 Closed-source** — shared replay policy, with new M02. **FIN-02 Closed-source** — savepoint present. **OPS-01 Closed-source** — AP fields present, external activation unverified. **DOC-01 Partial** — schema comment fixed, other runbook/UI drift remains. |
| **2026-12-19_12 (LSG23)** | **C01 Open and independently re-verified; C02 Partial; H01 Open.** Original deadline, ZR/OS classification, timestamp-only and malformed-UUID defects are improved or closed, with current residuals H02/H03/H05–H07/M04. **H04 Closed-source** (AP fields). **M02 Open** (cohort), **M04 Open** (journal), **M05 Open** (statutory turnover), **M06 Partial** (backend degraded added, web missing). **M03 Partial** (two-way/content counts added, UI all-clear and scale remain). **L01/L03 Closed-source/live** (replay policy and active filter); **L02 Partial** (documentation). External and migration assurance boundaries remain. |
| **2026-12-19_13** | **C01 Open; H01 Open.** **H02 Verified live closed** (inactive filtering). **H03 Partial** (deadline residuals). **H04 Closed for original empty-ledger defect**; scope correctness remains unsafe. **H05 Closed-source** for link route; no new positive cash fixture. **M01 Open** (journal). Named dashboard credit/OVERDUE parity is improved, but statutory turnover remains M09. **M03 Partial** (typed validation improved, category/cohort gaps). **M04 Verified live closed** (logout fence). **M05 Verified live closed** (attacker CORS refused). **M06 Open** (API CSP still report-only). Build-lag and MFA-policy rows improved; positive controls are not blanket certification. |
| **2026-12-19_14 (AUDIT)** | **C01/C02/H04 Open** public posture. **H01 Closed-source** — settlement view now carries cash and linkage fields. **H02 Verified live closed for pure ZR**; OS/RC/mixed residuals remain. **H03 Partial** — AP writes and rebuild exist, deadline/external activation remain. **M01/M02 Closed-source/live** (savepoint and refresh fence). **M03 Closed for original UUID/timestamp issues**, late evidence remains. **M04 Partial** (bank/payment guards improved, journal/metadata open). **M05 Closed-source** (replay). **M06 Partial** (migration). **L01 Verified live closed** (active filter). Current Vitest is green; jsdom navigation warnings remain and no blanket warning-free claim is made. |
| **2026-12-19_15** | **DB-01/DB-02 Partial** (migration assurance). **GST-01 Closed-source for signed bank debit**, H09 remains for journals. **GST-02 Partial** (deadline). **GST-03 Closed for pure ZR**, other classification gaps remain. **GST-04 Open as M04** (late evidence). **API-01 Closed-source** (channel vocabulary aligned). **MFA-01 Closed-source** (shared replay), M02 new. **PERF-01 Partial** (queries scoped/prefetched, per-row/unbounded work remains). **DOC-01 Closed for schema comment**, L01/L02 documentation residuals remain. |

### 11.2 Report 2026-12-20_1

| Prior ID | Current verdict |
|---|---|
| GST-01 OS/OP blocks returns | **Open — independently reproduced live as LSG27-H02.** |
| GST-02 manual declarations retain deadline | **Open — independently reproduced live as LSG27-H07.** |
| UI-01 incomplete coverage all-clear | **Open — LSG27-M11.** |
| FIN-01 journal overstates cash | **Open — LSG27-H09.** |
| DB-01 linked attribution edits | **Open — LSG27-M01.** |
| GST-03 UTC filing date | **Open — independently reproduced live and in focused execution as LSG27-H06.** |
| GST-04 registration cohort | **Open — LSG27-H04.** |
| FIN-02 rolling sales vs statutory registration | **Open — LSG27-M09; backend non-statutory label is useful but insufficient for the visible card.** |
| OPS-01 whole-period rebuild scale | **Partial — LSG27-M07; queries improved, per-row/unbounded work remains.** |
| UI-02 unavailable dashboard contract | **Open — LSG27-M08.** |

### 11.3 Report 2026-12-20_2

| Prior family | Current verdict |
|---|---|
| H01 tax-point period basis | **Open — LSG27-H03.** |
| H02 applicability/cohort | **Open — LSG27-H04.** |
| H03 exclusions | **Open — independently reproduced reverse-charge behavior as LSG27-H05.** |
| H04 Singapore filing date | **Open — independently reproduced as LSG27-H06.** |
| H05 public mirror | **Open — C01/H01; current signing-key reuse is now freshly verified, not inherited.** |
| H06 manual correction lifecycle | **Open — LSG27-H08.** |
| M01 linked actor/time | **Open — LSG27-M01.** |
| M02 MFA deactivation race | **Open — LSG27-M02.** |
| M03 mixed/missing classification | **Open — LSG27-M03.** |
| M04 provenance rewriting | **Open — included in LSG27-M05; fail-open history query also remains.** |
| M05 cascade/retention | **Open — LSG27-M06.** |
| M06 adjustment-posting workflow | **Open — LSG27-M10.** |
| M07 branch protection | **Open — LSG27-M12.** |
| M08 framework path | **Open as LSG27-I04; not classified as a vulnerability.** |
| L01 absolute security claim | **Open — LSG27-L03.** |
| L02 contradictory runbook values | **Open — LSG27-L02, plus stale UI deadline copy L01.** |
| I01 external acceptance boundary | **Still valid — LSG27-I01.** |
| I02 census is not catalog equivalence | **Still valid — LSG27-I02/M05.** |
| I03 project test totals not independently rerun | **Partially superseded:** this run independently proves web 1361 and Ruff mechanical gates; backend 4637/full Docker totals remain unverified here. |

**Net conclusion:** no reconciled prior report is fully cleared. The strongest closures are ordinary F5 arithmetic, ZR/ES identity, timestamp-only state, typed validation, refresh/session controls, active filtering and numerous schema/service backstops. Public signing/deployment, migration equivalence and core InvoiceNow semantics remain release blockers.

---

## 12. Verification ledger

| Check | Method | Result |
|---|---|---|
| Clone and source identity | `git clone`, `rev-parse`, history/diff | **Verified** HEAD `b6a1f3e…`; live backend `2e803f7e`; intervening changes are a web test, Docker/runner/docs and audit reports, with no backend application or schema delta. |
| Recent schema delta | Git numstat and zero-context deletion review | **Verified** +245/−9; current hash `be64d755…`; no dynamic load claimed. |
| Schema/service review | Current DDL, apply scripts, RLS/trigger/FK inspection | **Verified at source**; M01/M05/M06 and H02 identified. |
| Deadline behavior | Focused current-function execution plus live early filing | **Verified** UTC-day error and manual stale deadline. |
| Classification/evidence behavior | Focused current-function execution plus live fixtures | **Verified** RC exclusion gap, mixed/missing certainty and late-evidence status. |
| F5 arithmetic | Independent expected worksheet vs live API | **Verified** Boxes 1–8 exact. |
| Authentication/session | Real API two-session rotation/logout/revoke | **Verified** scoped revocation and independent-session survival. |
| Browser journey | Playwright Chromium 145 | **Verified** login/reload/reports/GST/settings/logout; zero page errors. |
| Public deployment | HTTP/HTML/header/cookie reads | **Verified** development exposure and published-key match. |
| TypeScript | `npm run typecheck` | **Exit 0; 0 errors.** |
| ESLint | `npm run lint` | **Exit 0; 0 errors, 4 warnings** (two React Hook Form compiler warnings and two internal-navigation warnings). |
| Vitest | JSON reporter over full suite | **1361 passed / 1361 total; 0 failed; 0 pending.** The JSON result contains 165 test-file result entries and separately reports 550 suite entries; this report asserts test counts, not a new source-file count. |
| Production web build | `npm run build:server` | **Succeeded.** Next warned about an outer sandbox package-lock, an environment-root selection warning, not a build failure. |
| npm dependency audit | `npm audit --omit=dev` and full `npm audit` | **0 vulnerabilities reported at review time for both.** |
| Backend mechanical lint | Ruff 0.15.2, backend and scripts selectors | **Both passed.** Five invalid-`noqa` warnings were emitted in one test file and should be cleaned as low-priority hygiene. |
| Backend pytest/mypy/pip-audit/RLS | Not run: Python 3.11 and no live DB/Docker | **Unverifiable here.** Do not substitute project-reported counts. |
| PostgreSQL fresh/upgrade/restore | Not run: no PG binaries/server or Docker | **Unverifiable here.** Exact acceptance oracle below. |
| External statutory acceptance | Not attempted | **Unverifiable.** No IRAS/AP acceptance claimed. |

---

## 13. Required release acceptance scenarios

| Area | Required evidence on the frozen artifact |
|---|---|
| Signing/deployment | Published candidates do not validate an own token; old sessions fail; no DEBUG/admin public surface; HTTP redirects to HTTPS; HSTS; Secure cookies; production assets; restricted CORS; named MFA-backed users. |
| MFA | Enrol/confirm, normal login, recovery, scoped step-up, scope isolation, lockout, replay/skew, disable/revoke, WebAuthn and the M02 two-connection deactivation race. |
| Schema migration | Fresh PG17 `ON_ERROR_STOP` load; populated .81→.89 upgrade; interruption after each statement; retry/resume; restorable backup; normalized columns/defaults/constraints/indexes/triggers/functions/policies/grants/provenance comparison. |
| DB behavior | Negative probes for cross-tenant access, journal imbalance, double reversal, manual and linked-metadata mutation, immutable filed returns and retention cascades under both app and owner roles. |
| InvoiceNow | Issue-vs-tax-point period splits, purchase posting election, every applicability cohort, every IRAS exclusion, mixed/missing evidence, manual correction, early/on-time/late filing at SGT midnight boundaries and stale/incomplete UI states. |
| Settlement | Correct debit/credit signs, void/reversal/currency, partial/excess/refund, non-cash and underfunded journals, split cash legs, idempotent corrections and direct SQL provenance refusal. |
| Scale/failure | 1k/10k/max-period query counts, memory and lock duration; concurrent recompute/file; AP/SMTP timeout, 429, malformed ack, duplicate retry and dead-letter behavior. |

Minimum migration oracle: compare schema/table/column defaults and generated expressions; `pg_get_constraintdef`; index predicates; trigger timing/function OIDs; `pg_get_functiondef`; RLS enabled/forced flags and policy expressions; app-role grants; `SECURITY DEFINER` execute privileges/search paths; rung version/checksum/truthful provenance; and the negative behaviors above.

---

## 14. Pre-mortem and residual risk

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Considerable typed validation exists and malformed UUID now returns 400. DEBUG is still publicly exposed and the OS path reaches an untyped 500. |
| Concurrency | Savepoint, idempotency and replay guards improved. M02 and linked provenance remain; two-connection MFA/settlement/coverage races still require proof. |
| Scale | Scoped transmissions and prefetching help. Per-row writes, full-row reads and three reconciliation passes remain unbenchmarked. |
| Partial network/AP failure | Delivery and acknowledgement are distinct at source, but no failure injection, timeout/retry/circuit-breaker test or real acknowledgement was executed. |
| Empty/legacy data | Missing evidence becomes confident ZERO_RATED; stale UI can show success; manual legacy rows need correction/effective-deadline handling. |
| Migration interruption | Scripts improved, but history-query failure is fail-open and runner provenance is rewritten. No interruption/resume test was run here. |
| Retention/deletion | Append-only row controls are strong in places; parent cascades can still erase statutory evidence. |
| Secret exposure | The published signing candidate is confirmed live. Real credentials and PII must remain off the mirror until rotation, containment and re-verification complete. |

---

## 15. Final decision

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST filing, production upgrades or mandatory InvoiceNow reliance on the reviewed tree/public mirror.

The source contains substantial remediation and this run independently confirmed meaningful controls, including exact ordinary F5 arithmetic, clear ZR/ES handling, honest timestamp-only declaration state, session revocation, active-organisation filtering, typed input handling and browser session persistence. Those improvements do not offset a freshly verified live published-key signature match, unsafe public development serving, an ordinary OS transaction that breaks F5 compute, and fundamental InvoiceNow applicability/date/exclusion/correction defects.

**Conditional synthetic-demo use only** after both hostnames are externally contained, all signing/envelope/recovery material is non-public and rotated, sessions are revoked, named MFA-backed identities replace the shared Owner, and data is explicitly synthetic. Production reconsideration requires C01/H01–H09 remediation, M01/M02 closure, truthful migration provenance and passing Section 13 evidence on the same immutable release artifact.
