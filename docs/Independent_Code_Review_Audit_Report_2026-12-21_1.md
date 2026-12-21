# LedgerSG — Independent Code Review, Schema / MFA / GST Audit and Prior-Report Reconciliation

**Report date:** 21 December 2026  
**Mode:** Mode C — audit/review; no LedgerSG source, schema, accounting record, user, MFA device, organisation, deployment setting or GitHub setting was modified.  
**Source head reviewed:** `main` @ `edbccc111f4b4b72ad35422ae2e1751d6f6965f7` (`hostinger vps deploy and test`, documentation/deployment records).  
**Application baseline:** P284 @ `85a9340a949406fb6ada5bf1dd68ebc4fe378414`; mirror fix `d3312859fa6454391d26dd4e84f467431adf43f1`.  
**Live backend observed:** `d3312859`, healthy, database connected, version `1.0.0`.  
**Schema reviewed:** `apps/backend/database_schema.sql` v1.2.96; project-recorded census 48 domain objects / 157 RLS policies.  
**Prior reports reconciled:** `docs/Independent_Code_Review_Audit_Report_2026-12-20_{1..8}.md`.

> **Release decision: NO-GO for production statutory reliance, real customer data, real credentials, live GST/InvoiceNow compliance use, or a held-volume production upgrade.** The public host remains suitable only for synthetic demonstration after external access containment and signing-secret rotation. A new retention-purge defect can permanently omit statutory evidence from the archive. InvoiceNow applicability, transaction-period and exclusion semantics remain unresolved. The current web test tree also has a documented build-blocking type defect.
>
> Engineering review, not legal advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public service is the only running deployment. **Verified** means directly observed in current source, repository metadata, primary guidance, or a public response in this review. **Reasoned** means a source-backed inference not executed here. **Assumed** identifies an explicit premise. **Unverifiable** means the available interface could not establish it. No password, token, cookie, TOTP seed, recovery code, encryption key or signing-key value is reproduced below.

---

## 1. Executive summary

### 1.1 Current finding register

| Severity | Count | IDs |
|---|---:|---|
| Critical | **2** | LSG31-C01, LSG31-C02 |
| High | **5** | LSG31-H01 … H05 |
| Medium | **3** | LSG31-M01 … M03 |
| Low | **1** | LSG31-L01 |
| Informational | **4** | LSG31-I01 … I04 |
| **Total** | **15** | Deduplicated by root cause; verification gaps are identified separately from product defects. |

### 1.2 Decision in one page

1. **The new P283/P284 export-before-purge mechanism is not a complete export.** `_serialize_return()` omits filed Boxes 9–17, 19 and 21, the structured `filing_declaration`, and other statutory evidence. Child serializers also omit submission, correction and cash-linkage evidence. The authorised purge then deletes the database records. The archive digest proves only the integrity of the incomplete JSON. **LSG31-C01 — Verified at source; purge consequence Reasoned.**
2. **The public development mirror still presents a critical key-custody risk.** The current runner publishes a fixed JWT signing fallback, the P284 execution record says the `Z_SANDBOX_*` family is unchanged, and earlier rounds verified that the same fallback signed live tokens. A fresh own-token HMAC check was not possible in this interface, so current cryptographic reuse is **Reasoned**, not newly executed. The safe action is containment and rotation regardless. **LSG31-C02.**
3. **InvoiceNow is not yet a reliable statutory obligation engine.** Current remediation registers explicitly leave the cohort/transaction-date ruling open. IRAS uses document issuance/posting dates for InvoiceNow, not the F5 tax-point shortcut. Phased applicability and exclusions are not first-class decisions, while the OVR/reverse-charge family remains classified as reportable zero-rated data. **LSG31-H01/H02 — Verified against current source records and current IRAS guidance.**
4. **Current head has a build-blocking web test defect.** The P284 Hostinger record identifies `coverage-dialog-review.test.tsx` using an obsolete prop and omitting required `onClose`; both `next build` and `tsc --noEmit` failed until a VPS-local test-only patch was applied. That patch is not in current GitHub head. **LSG31-H03 — Verified in the deployment record; independent compilation Unverifiable here.**
5. **Recent schema rungs are substantial and fresh loads are project-recorded green, but that is not upgrade parity.** v1.2.90–v1.2.96 adds attribution, retention, supersession, classification and component controls. Two project records report successful fresh v1.2.96 loads and 48/157 censuses. Neither this review nor the cited P284 refresh demonstrates a populated v1.2.89→v1.2.96 held-volume upgrade plus normalized catalog/behaviour comparison. **LSG31-H05.**
6. **Most engineering findings in the eight December 20 reports have credible source remediations.** P274–P284 addresses the OS/OP crash, NA/ME classification, Singapore deadline, manual effective deadlines, signed refunds, journal cash evidence, MFA disappearance race, dashboard health, migration extraction, UI parity, linkage attribution, manual supersession, review markers, component composition and retention. Deployment, InvoiceNow ruling, statutory turnover and full migration-equivalence rows remain open. The new archive defect means retention must not be described as fully closed.

### 1.3 Immediate actions

1. **Disable `retention_purge_admin --purge --commit`** until an explicit, model-complete archive schema and reconstruction test exist. Preserve existing archives and audit rows; do not rewrite historical evidence silently.
2. **Withdraw or Cloudflare-Access-gate both public hostnames.** Inject a new high-entropy signing key from a secret store, revoke all sessions, rotate the demo credential, replace the shared Owner with named MFA-backed identities, and re-test a newly issued own token against every published candidate.
3. **Separate InvoiceNow transaction dates from F5 tax points.** Add effective-dated organisation applicability, an evidence-backed purchase posting election, statutory exclusion states, and `UNKNOWN_REVIEW_REQUIRED` handling before calculating overdue/compliance totals.
4. **Apply the missing test-only prop fix upstream**, then run a clean `next build`, standalone `tsc --noEmit`, ESLint and Vitest on the exact release SHA without local patches.
5. **Freeze a release artifact and prove both database paths:** fresh load and populated held-volume upgrade, interruption/resume, normalized catalog definitions, RLS/grants, function bodies, and negative behaviour probes as the app role.
6. **Enable branch protection and required checks on `main`**, including production build, backend suite, schema fresh-load and upgrade-equivalence lanes.

---

## 2. Scope, method and evidence boundaries

### 2.1 Architecture and trust boundaries reviewed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS. Browser access tokens are held in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up. GST F5/F7/F8 is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are separate external states.

The review covered correctness, security, data integrity, regulatory behaviour, concurrency, error handling, migration safety, performance evidence, testing/assurance, maintainability, deployment consistency and repository governance. The highest-risk seams were the SQL schema and apply scripts, retention/purge, MFA factor lifecycle, GST return/coverage computation, settlement evidence and public deployment.

### 2.2 Repository and documentation reviewed

Consulted current source/records for:

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, and `scripts/status_manifest.json`.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, and the Cloudflare/env execution addenda.
- `skills/skills-catalog.md`; the audit followed the repository's `code-review-and-audit`, `verification-and-review-protocol`, `cso`, `code-review-checklist`, and `webapp-testing-journey` methods as described in the prior reports and catalog.
- All eight requested December 20 reports; P274 and P278–P284 remediation plans/records; current coverage, retention, organisation, model, apply-script and web-test sources.
- Current IRAS primary pages for GST InvoiceNow, GST-registered-business responsibilities, and GST F7 corrections.

**Completeness limitation:** the available HTTP reader truncates very large responses. The multi-hundred-kilobyte documentation corpus was therefore reviewed through retrieved sections, current headers, relevant addenda and source-linked records, not claimed as a line-by-line full read. `git clone`, local grep, full-tree history checkout and local test execution were unavailable through the file interface. Findings are limited to evidence actually obtained; no whole-repository “everything else is clean” claim is made.

### 2.3 Executed and not executed

**Executed/observed in this review:**

- GitHub commit/branch metadata and immutable source retrieval at the SHAs above.
- Current IRAS guidance retrieval and comparison with the current remediation register.
- Safe public GETs to both health paths, HTTP health, web root/login, and Django admin login.
- Source-level field comparison of the retention archive against the current GST return model and purge tests.

**Not executed / unverifiable here:**

- `git clone`, local checkout, full `git diff`, PostgreSQL fresh load or populated upgrade, Docker, backend `pytest`, Ruff, mypy, pip-audit, RLS smoke, frontend `tsc`/ESLint/Vitest/build, npm audit, or Playwright.
- Authenticated demo login, arbitrary POST/PATCH/DELETE, stateful browser automation, MFA enrolment/ceremonies, GST creation/filing, organisation creation/cleanup, cross-tenant authenticated probes, two-session refresh/logout tests, or two-connection race reproduction.
- Response-header/redirect-chain inspection, CORS preflight, WebAuthn browser ceremonies, offline HMAC against a new live token, or direct database catalog inspection.

The supplied demo credential was **not used**, and no live records were mutated. Project-reported test results are labelled as such throughout.

---

## 3. Current findings — Critical

### LSG31-C01 — Authorised retention purge archives only part of the statutory evidence

**Location:** `apps/backend/apps/core/services/retention_service.py`, `_serialize_return()` and `archive_return()`; `apps/backend/apps/core/models/gst_return.py`; `retention_purge_admin.py`; `tests/security/test_retention_archive_completeness_p284.py`.

**Description:** P283/P284 guarantees “archive before purge,” but the archive's explicit field maps are incomplete. `_serialize_return()` includes Boxes 1–8, 18 and 20, but omits:

- Boxes **9–17, 19 and 21**, including Box 13 revenue, reverse-charge/import/LVG declarations and manual relief boxes;
- `filing_declaration`, containing the filed 21-box snapshot, computed snapshot and SHA-256, override evidence, amendments and myTax confirmation;
- `retained_asset_declaration`, apportionment workings, filing/review/payment metadata and amendment lineage visible in the model family.

The child maps are also selective. Coverage rows omit submission evidence, counterparty UEN, exclusion/supersession details and component amounts. Allocation rows omit reversal state, evidence links and attribution. These are not merely display conveniences: they are the evidence needed to reconstruct the filed position and explain how it was settled or corrected.

**Evidence:** direct comparison of the current serializer with current model fields. The command requires an archive and then calls `purge_return`; P283/P284 tests assert file creation, selected child inclusion and digest round-trip. The P284 FK census asserts that every FK family is handled, not that every field required for reconstruction is present. A SHA-256 over incomplete JSON remains a valid hash of incomplete evidence.

**Impact:** an operator can successfully purge a past-floor FILED/AMENDED return and permanently lose filed boxes, filing receipt, declarations, correction lineage and settlement/coverage evidence that is not present elsewhere in the archive. This is a production data-loss path and invalidates the claim that the archive is a complete warm-storage tier. It does **not** allege that the five-year floor itself is bypassed; the defect is loss after an authorised post-floor purge.

**Severity:** Critical — statutory data loss in a privileged production path.

**Recommended fix:** disable the commit purge immediately. Define a versioned archive contract from an explicit statutory-evidence schema, including every return box, complete filing/retained-asset/apportionment declarations, source lineage, review/file/pay stamps, full child evidence and source-document references. Add a reconstruction test that builds a maximally populated F5, F7 and F8, archives, purges in a disposable database, and proves every required value can be restored or independently interpreted. Add a field-census gate in addition to the FK-family census. Existing archives must be treated as potentially incomplete, not silently relabelled complete.

**Confidence:** **Verified** current source and missing test oracle; **Reasoned** end-to-end data-loss consequence, not executed against a live database.

### LSG31-C02 — Repository-published signing fallback remains an active public-deployment risk

**Location:** `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, P274 session record, public API.

**Description:** the current runner still supplies a fixed repository-published `Z_SANDBOX_SECRET_KEY` fallback. The P284 mirror record says the `Z_SANDBOX_*` family is unchanged and identifies the currently observed live build. P274 explicitly left the published-key/DEBUG/public-admin family ignored as intentional dev posture. Earlier December 20 reports independently verified own-token HMAC matches against this published fallback on the preceding P273 deployment.

**Evidence:** current source publication and unchanged-runtime records are **Verified**. Current public health is `d3312859`. A new own-token signature comparison was not possible because this interface cannot perform login; therefore current live key reuse is **Reasoned**, not claimed as a fresh exploit. Public exposure and operational key custody do not depend on proving forgery again.

**Impact:** if the unchanged fallback remains active, anyone with the public repository can mint HS256 credentials, subject to whatever `sid`/token-epoch state checks can be satisfied. Passwords, MFA, rate limits and RLS do not make a disclosed signing key safe. Even if the operator rotated out-of-band, keeping canonical public-launch scripts and runbooks on a known key creates a high-risk redeployment path.

**Severity:** Critical — potential authentication bypass/account takeover; production release blocker.

**Recommended fix:** contain the hostnames first. Rotate to a runtime-only high-entropy key, revoke all sessions, rotate all other dev-public secrets, and refuse known published candidates at boot outside an explicitly loopback-only profile. Remove secrets and credentials from archived operational scripts/history going forward; deletion alone does not rotate them. Verify a fresh own token does not validate against any published candidate and that forged/tampered tokens fail closed.

**Confidence:** **Verified** current fallback publication and unchanged configuration record; **Reasoned** current live reuse; historical HMAC evidence is not relabelled as this round's execution.

---

## 4. Current findings — High

### LSG31-H01 — InvoiceNow period membership still reuses the F5 tax-point basis

**Location:** `apps/backend/apps/peppol/services/coverage_service.py`; P265/P274–P284 remediation registers; IRAS “GST InvoiceNow Requirement.”

**Description:** P265 deliberately moved coverage membership to `COALESCE(tax_point_date, document_date)` to match F5. Current P284 records still list the “cohort/transaction-date ruling” as registered. IRAS currently says an invoiced supply's InvoiceNow transaction date is the **document issuance date**; other supplies use accounting posting date. Purchases may use supplier-document issuance or posting date in the documented input-tax case. F5 time-of-supply and InvoiceNow transaction-period assignment are not interchangeable.

**Evidence:** current project register and current IRAS primary table are **Verified**. A concrete cross-period transaction was not created here.

**Impact:** early payment/tax-point scenarios can place an invoice in the wrong InvoiceNow return, omit it from the required return, duplicate it across periods, or assign an incorrect overdue state. Agreement between builder and staleness queries can conceal the shared wrong premise.

**Recommended fix:** introduce a dedicated effective-dated `coverage_transaction_date` decision by direction and document availability. Persist the organisation's supported purchase election and evidence. Keep F5 tax-point computation separate and surface intentional variances. Test early payment before issue, payment after issue, NULL tax point, credit/debit notes, adjacent quarters and year boundaries.

**Confidence:** **Verified** current rule/register mismatch; runtime misassignment **Reasoned**.

### LSG31-H02 — Applicability and statutory exclusions are still not first-class InvoiceNow decisions

**Location:** coverage classifier/position model; P280/P284 registers; IRAS phased-adoption and exclusion guidance.

**Description:** current remediation records still leave the organisation cohort/effective-date ruling open. The six-value supply vocabulary has standard/zero/exempt/out-of-scope/mixed/unknown, but no organisation-level `NOT_YET_MANDATED` or transaction-level `NOT_REQUIRED` decision with statutory reason. P280 explicitly preserves the OVR identity quartet as `ZERO_RATED`. IRAS excludes overseas entities and businesses liable wholly due to Reverse Charge, and says reverse-charge transactions, deemed supplies, exempt financial/digital-payment-token transactions and import permits need not be submitted.

**Evidence:** current source-record vocabulary and IRAS guidance are **Verified**. Current code does expose access-point configuration, but that is not evidence of mandate or C5 activation.

**Impact:** not-yet-mandated or excluded entities can be shown overdue; reverse-charge rows can enter submission/overdue denominators; mandated entities lack a reliable effective-date control. Monitoring can remain available, but it must not be presented as statutory non-compliance.

**Recommended fix:** persist registration basis, incorporation/application/effective dates, annual-supply-band evidence, group/division/overseas/RC-only status and myTax-notified implementation date. Evaluate applicability and exclusions before generic supply classification. Add `NOT_YET_MANDATED`, `NOT_REQUIRED`, `IN_SCOPE_PENDING`, `SUBMITTED_EVIDENCED` and `UNKNOWN_REVIEW_REQUIRED`, excluding the first two and unresolved unknowns from overdue/compliant denominators. Preserve an explicit voluntary-monitoring mode.

**Confidence:** **Verified** current scope and primary guidance; runtime totals **Reasoned**.

### LSG31-H03 — Current web test tree has a documented production-build blocker

**Location:** `apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx`; `coverage-dialog.tsx`; `docs/hostinger_vps_codebase_deployment_and_testing_status.md`, Addendum 16.

**Description:** the P281 review test renders `CoverageDialog` with an obsolete prop and without required `onClose`. The current P284 Hostinger record states that both `next build` type-checking and standalone `tsc --noEmit` fail at head. The VPS applied a test-only prop rename plus `onClose={() => {}}` locally and intentionally left that patch outside upstream head.

**Evidence:** **Verified** current deployment record and existence of the implicated P281 test/component. Independent compilation was not run here. The project manifest simultaneously says `tsc 0`; this is a verification inconsistency that must be resolved on a clean checkout, not hidden by a host patch.

**Impact:** a clean release build can fail even though Vitest passes. The public mirror's health does not prove reproducible buildability of current head.

**Recommended fix:** upstream the test-only correction, remove the VPS-local patch after pull, and run clean `next build`, `tsc --noEmit`, ESLint and Vitest on the exact frozen SHA. Add production build to required branch checks so test-only TypeScript cannot bypass the gate.

**Confidence:** **Verified** deployment evidence; build failure **Reasoned** from that evidence and **Unverifiable** by execution here.

### LSG31-H04 — Public host remains a development mirror with privileged attack surface

**Location:** public web/API; current Docker runner and P274/P284 execution records.

**Description:** current public web HTML contains Next development/Turbopack/HMR assets, a development build marker and absolute `/app/.next/dev/...` source paths. `GET /admin/login/` returns the Django administration login page. The public demo credential is an Owner credential by design, and the P274 record says DEBUG/admin/non-Secure-cookie/report-only-CSP findings were intentionally ignored for the dev mirror.

**Evidence:** **Verified** public HTML and admin retrieval in this review. Current demo MFA state and cookie flags were not queried because authenticated login was unavailable. The service should be treated as a development mirror, not a production deployment.

**Impact:** development tooling, source-path disclosure, public admin and shared privileged credentials materially increase attack surface and make real customer data unsafe. This compounds LSG31-C02.

**Recommended fix:** use production Django settings and a production Next build/server, disable public admin, enforce HTTPS/HSTS and Secure cookies, apply enforcing CSP, restrict CORS, remove development source/HMR output, and use named MFA-backed users. Keep the mirror explicitly labelled synthetic-only until independently re-tested.

**Confidence:** **Verified** current public development/admin posture; cookie/MFA specifics **Unverifiable** this round.

### LSG31-H05 — Fresh-load evidence does not establish populated held-volume schema equivalence

**Location:** `apps/backend/database_schema.sql`; `scripts/apply_p*_rung.py`; P274/P284 mirror and Hostinger records.

**Description:** P274 repaired the P243 zero-DDL extractor and P244/P251 stamp handling; current `apply_p243_rung.py` now begins at executable DDL and retains extraction guards. The P284 records report fresh v1.2.96 loads, 48/157 census and green suites. However, the refresh approach wipes/recreates volumes, and no reviewed record supplies a populated v1.2.89→v1.2.96 upgrade with interruption/resume and a normalized definition-level comparison. Object/policy counts cannot detect wrong function bodies, predicates, grants or constraint definitions.

**Evidence:** current apply-script source and project execution records are **Verified**. No upgrade was executed in this review.

**Impact:** a production host can carry a version/checksum label while missing or differing in critical behaviour. Repeated historical extraction/stamp defects make this an evidence requirement, not a theoretical style concern.

**Recommended fix:** freeze real populated v1.2.89 backups, apply every ordered rung to v1.2.96, inject an interruption and resume, then compare fresh and upgraded databases for columns/defaults/generated expressions, CHECK/FK/UNIQUE definitions, indexes/predicates, triggers, function bodies, RLS flags/policies, grants, SECURITY DEFINER execute privileges/search paths and rung history. Run negative app-role probes for tenant isolation, double reversal, metadata mutation, journal imbalance and immutable returns. Prove restore before promotion.

**Confidence:** **Verified** assurance gap; no allegation that every upgrade currently fails.

---

## 5. Current findings — Medium, Low and Informational

### LSG31-M01 — Statutory GST-registration turnover decision remains an owner/tax ruling

**Location:** reporting/threshold services and P274–P284 registers.

**Description:** the current dashboard has a sales/threshold monitor, but P284 still registers the statutory turnover monitor as a tax-owner ruling. Earlier live evidence explicitly called its basis `rolling_sales_non_statutory`. A rolling-sales KPI is not by itself the IRAS retrospective and prospective registration test. The current UI's final wording was not re-rendered here, so this finding does not assert that the badge remains misleading.

**Impact:** users may rely on a non-statutory KPI when making a registration decision if the distinction is not prominent and the statutory evidence model is absent.

**Recommended fix:** retain the sales monitor with explicit non-statutory labelling, and separately implement calendar-year taxable-turnover and prospective-liability evidence with unknown states, effective dates and tax-owner review. Do not infer registration safety from document-currency or gross-sales aggregates.

**Severity:** Medium — regulatory decision-support gap.

**Confidence:** **Verified** registered gap; current rendered badge **Unverifiable**.

### LSG31-M02 — Canonical test/deployment instructions contain current internal contradictions

**Location:** `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `Project_Architecture_Document.md`.

**Description:** the current skill header targets P284/48/157, but its §3 census example still says “expect: 42 141” and its web example cites older file/test totals. The runner header says “backend suite (4292)” while its expected block and manifest say 4807. The PAD database architecture table still says 45 domain objects while current manifest/run records say 48/157.

**Impact:** an operator following the canonical instructions can reject a correct database or accept stale architecture assumptions. This undermines the “single source of truth” doctrine and is especially risky around the most critical component.

**Recommended fix:** derive every expected count/version from `scripts/status_manifest.json` and the schema header at run time; remove hardcoded stale examples or mark them as dated historical transcripts. Add the skill/PAD prose to the corpus-drift gate.

**Severity:** Medium — operational correctness/maintainability.

**Confidence:** **Verified** current text.

### LSG31-M03 — `main` remains unprotected despite schema-critical direct commits

**Location:** GitHub branch metadata for `main`.

**Description:** current API metadata reports `"protected": false`, with required status checks disabled. The current build-blocking test reached head while status documents reported clean gates.

**Impact:** nothing enforces review or required CI before direct changes to the SQL-first schema, MFA or GST engine. This increases recurrence risk for exactly the migration and type defects found here.

**Recommended fix:** require pull requests, at least one independent review, linear history, and passing backend/web/build/schema fresh-load/upgrade/security lanes. Restrict direct pushes and require conversation resolution. Keep emergency owner access explicit and audited.

**Severity:** Medium — release governance.

**Confidence:** **Verified** current GitHub metadata.

### LSG31-L01 — Django 6.1 remains deferred behind `django-celery-beat`

**Location:** P274–P284 registers and dependency records.

**Description:** the project intentionally remains on Django 6.0.11 because `django-celery-beat==2.9.0` constrains Django below 6.1. This is not itself a vulnerability finding and no new advisory scan was run.

**Impact:** security/framework patch adoption depends on an upstream compatibility path and must not be indefinitely deferred without monitoring.

**Recommended fix:** track a compatible maintained beat release or isolate/replace the scheduler dependency; rerun pip-audit and the full suite on any upgrade.

**Severity:** Low — dependency-maintenance watch item.

**Confidence:** **Verified** documented constraint; current advisory exposure **Unverifiable** without a fresh scan.

### LSG31-I01 — Project-recorded green gates are useful evidence, not independent verification by this report

The P284 z-mirror record reports fresh v1.2.96 load, 48/157 census, **4807 backend / 1381 web / 86 E2E** passing at `d3312859`. Addendum 16 separately reports the same backend/web totals after environment fixes and one VPS-local web-test patch. Neither result was executed here, and the local patch means the tested tree is not byte-identical to current GitHub head.

### LSG31-I02 — Local filing and provider configuration are honestly not external acknowledgement

The application distinguishes local FILED/myTax transcription from IRAS submission, and AP presence from C5/IRAS activation/SG Peppol Directory onboarding. Preserve that distinction. No myTax submission, Storecove production delivery or IRAS acknowledgement was tested.

### LSG31-I03 — Authenticated E2E acceptance is still outstanding in this review

The public retrieval interface cannot run a stateful browser or arbitrary POST workflow. The E2E matrix in §11 is therefore planned, not executed. The supplied credential was not used and no synthetic organisation was created.

### LSG31-I04 — Additional compliance scope decisions need named ownership

The P284 register still leaves the IRAS-exception policy beyond F7 and normalized child-table composition as owner/product decisions. Current IRAS F7 guidance includes the five-year horizon, the S$3,000 plus 5% administrative-concession tests, 14-day request completion and revised—not adjustment-only—figures. These rules require an explicit product/tax-owner decision; this report does not infer non-compliance merely because a conservative F7 workflow is used. PII encryption at rest also remains a roadmap/security-design item, not an automatic legal violation finding.

---

## 6. Database schema regression review (v1.2.90 → v1.2.96)

### 6.1 Recent rungs

| Version | Wave | Source-level change | Audit disposition |
|---|---|---|---|
| **1.2.90** | P274 | Freezes allocation `linked_at`/`linked_by` after evidence attachment; orders audit organisation resolution; organisation-default demotion lands at service layer. | Addresses DB-01/LSG26-M01/R16-M03 and default-org attribution. Direct SQL concurrency not replayed here. |
| **1.2.91** | P275 | Coverage build-version/provenance and desired/diff/bulk materialisation machinery; census-neutral. | Improves rebuild correctness/performance posture. Definition-level fresh-vs-upgrade comparison not independently run. |
| **1.2.92** | P278 | Ten statutory FKs move CASCADE→RESTRICT across returns/documents, coverage, transmissions, retained assets and allocations. | Correct retention direction. P282 later fixes the ORM mirror so Django cannot bypass the DB restriction through child-first collection. |
| **1.2.93** | P279 | Adds manual-declaration supersession state, reason/actor/time, self-FK lineage and ACTIVE-only partial uniqueness. | Closes the no-correction path in source. P280 adds scoped MFA step-up for correction. |
| **1.2.94** | P280 | Widens coverage classification to `MIXED_REVIEW_REQUIRED` and `UNKNOWN_REVIEW_REQUIRED`; adjusts GST-carrying CHECK. | Ends confident labels for mixed/missing evidence. P281 fixes the model field-widen miss discovered in this rung. |
| **1.2.95** | P281 | Adds eight nullable per-family SR/ZR/ES/OS net/GST component columns. | Preserves evidence behind review markers. Model `supply_type` width corrected after a `bulk_update` truncation defect. |
| **1.2.96** | P282 | Adds derived `retention_until`, `legal_hold`, retention-metadata and authorised-purge arms; updates guard/action vocabulary. | Strong floor/hold concept, but the P283/P284 archive used by the purge is incomplete — LSG31-C01 blocks use. |

The project reports **48 objects / 157 policies throughout**. That count is not a definition-equivalence certificate.

### 6.2 Positive source evidence

- Current `apply_p243_rung.py` no longer stops at the comment header: it locates `ALTER TABLE core.app_user`, extracts executable DDL and applies foreign-rung guards.
- P282 fixes both DB-level RESTRICT and ORM `PROTECT`, closing the Django deletion-collector bypass rather than merely changing DDL.
- P284 adds an FK census so a future child table cannot silently disappear from the purge archive unnoticed.
- Two independent project deployment records report fresh v1.2.96 `ON_ERROR_STOP` loads with the expected census and green backend suites.

### 6.3 Release-blocking limitations

1. **LSG31-C01 is a regression in the new retention implementation**, even though it is service/archive code rather than a DDL syntax regression.
2. No independently executed fresh load, populated held-volume upgrade, interrupted resume or normalized catalog diff was available here.
3. The public mirror's healthy response proves connectivity only. It does not expose its catalog definitions, RLS rules, function bodies or rung history.
4. Routine wipe-and-recreate is valid for a disposable demo but is **not** a production migration strategy. Real books require a reversible, populated upgrade and restore rehearsal.

**Schema verdict:** **No new DDL regression is asserted without execution; no schema-regression-free certification is given.** Source changes are predominantly additive/guarding and project fresh-load evidence is positive, but LSG31-C01 and LSG31-H05 block production approval.

---

## 7. MFA and authentication assessment

### 7.1 Source remediations now present

- P274 changes the mid-flight confirmed-device disappearance path from fail-open success to typed `mfa_state_changed` refusal.
- Earlier P263/P254/P243-era controls provide shared login/step-up replay policy, one-step clock handling, recovery-code pepper dual-read, session lineage (`sid`), scoped step-up, token epoch (`tv`), password re-authentication for factor arming/disarming and broader session revocation.
- P280 adds a `coverage_correction` step-up scope to manual declaration supersession.
- P274 and prior suites claim atomic lock/replay accounting and revocation coverage; these exact branches were not rerun here.

### 7.2 Residual posture

No new MFA algorithmic bypass was independently established in the limited current-source pass. That is not a production MFA certification. The public shared Owner/development posture remains the dominant practical risk, and current demo MFA state was not queried. Authentication assurance requires fresh browser/API evidence on the exact artifact:

- TOTP enrol/confirm, normal login, recovery-code login, replay rejection, skipped-window behaviour and password-re-authenticated disable;
- a two-connection device-deactivation race proving `mfa_state_changed` and no JWT mint;
- scope A not opening scope B, foreign-`sid` refusal, refresh within the same lineage, and token-epoch revocation at the same-second boundary;
- passkey registration/passwordless/assertion, clone counter handling and challenge-kind binding;
- privileged-role enrolment enforcement and step-up at filing, payment, export, role grant and coverage correction.

**MFA verdict:** materially improved at source; **not dynamically verified in this round**. Public deployment remains NO-GO independently of the algorithmic improvements.

---

## 8. GST F5/F7/F8, settlement and InvoiceNow assessment

### 8.1 Closed-source engineering improvements

- Automatic OS/OP rows now carry an exclusion basis, avoiding the v1.2.88 CHECK/HTTP 500 mismatch; NA/ME dispatch is explicit; declaration numerics are bounded.
- Filing deadlines use Singapore civil dates and manual rows project an effective deadline without mutating immutable declarations.
- Settlement refunds are sign-adjusted; journal recognition measures eligible posted, unreversed, base-currency cash/bank legs and link-time guards reject ineligible evidence.
- Coverage all-clear is reconciliation-gated; settlement UI exposes cash figures and link kinds; AP onboarding inputs are present.
- Dashboard revenue uses base currency, overdue unfiled returns alert, and UNAVAILABLE/degraded states are represented.
- Mixed/missing classification now produces review markers with component evidence; manual declarations have controlled supersession and scoped step-up.

### 8.2 Open statutory risks

- **InvoiceNow transaction period:** LSG31-H01.
- **Applicability and exclusions:** LSG31-H02.
- **Turnover/registration decision:** LSG31-M01.
- **F7 exception/concession product policy:** LSG31-I04; require tax-owner review rather than inferring an automated legal decision.
- **Retention evidence completeness:** LSG31-C01.

### 8.3 Current primary-source anchors

- IRAS InvoiceNow: phased adoption from 2025–2031; overseas/RC-only entity exclusions; transaction-level exclusions; earlier-of filing/filing-due deadline; issuance/posting transaction dates; five-year records.
- IRAS responsibilities: accurate returns/payment within one month, NIL returns, proper records for at least five years, tax invoices and deregistration asset accounting.
- IRAS F7: correction within five years, S$3,000 net-GST plus 5% other-box administrative-concession tests, 14-day request completion, revised figures for all boxes and specific no-correction exceptions.

This review does not certify the engine against every IRAS rule or exception. Local FILED status is not proof of IRAS acceptance.

---

## 9. Reconciliation of the eight December 20 audit reports

**Status vocabulary:** **Closed-source** = current source/records contain a credible remediation, but this review did not rerun the original dynamic repro. **Partial** = material assurance or residual behaviour remains. **Open** = current evidence still shows the issue or the project explicitly registers it. **New regression** = the original fix introduced a new defect.

### 9.1 Cross-report root-cause matrix

| Finding family (representative IDs) | Current verdict | Current evidence / residual |
|---|---|---|
| P243 comment-only extraction / fatal rung stamps — R3 CRIT-01/HIGH-03, R8 AUD-C01/M02 | **Closed-source / upgrade assurance Partial** | Current extractor begins at executable DDL; P274 repaired versioned fatal stamps/history posture. No populated upgrade replay here. |
| OS/OP F5 compute HTTP 500 — R1 GST-01, R3 HIGH-01, R5 R16-H01, R6 H01, R7 LSG27-H02, R8 AUD-H01 | **Closed-source** | P274 automatic exclusion basis; project green suites. No new live OS/OP compute run here. |
| NA/ME classification and numeric overflow — R3 MED-02/03 | **Closed-source** | P274 explicit code families/bounds; `d3312859` adds safe Decimal exponent narrowing. |
| UTC filing date — R1 GST-03, R2 LSG26-H04, R5 H05, R6 M03, R7 H06, R8 H03 | **Closed-source** | `_coverage_deadline` now uses `_tz.localdate(filed_at)` and the earlier-of pair. |
| Manual pre-filing deadline / no correction — R1 GST-02, R2 H06, R5 H05, R6 H03, R7 H07/H08, R8 H04 | **Closed-source** | P274 effective-deadline projection; P279 immutable supersession; P280 scoped step-up. |
| Coverage false all-clear / web parity — R1 UI-01, R3 MED-01, R5 H06, R6 H04, R7/R8 UI families | **Closed-source, with new build issue** | P274 discrepancy-gated all-clear, settlement/AP/dashboard surfaces; LSG31-H03 concerns the later P281 test. |
| REFUND sign and journal/non-cash settlement — R1 FIN-01, R3 HIGH-02/MED-04, R4 LSG24-H02, R5 H07, R6 M02, R7 H09, R8 H06 | **Closed-source** | P274 signed liability figures, measured eligible journal cash legs and link-time guards. |
| Link attribution mutable — R1 DB-01, R2 M01, R5 M03, R6 M01, R8 M01 | **Closed-source** | v1.2.90 freezes attribution once linked; no direct SQL replay here. |
| MFA confirmed-device disappearance fail-open — R2 M02, R5 M04, R7/R8 equivalents | **Closed-source** | P274 typed `mfa_state_changed`; two-connection dynamic proof still required for release. |
| Mixed/missing evidence becomes confident classification — R2 M03, R6 M04 | **Closed-source** | P280 review markers; P281 per-family component evidence and model-width correction. |
| Default organisation / audit attribution nondeterminism — R5 R16-M02 | **Closed-source, concurrency not retested** | P274 new-default demotion plus ordered reads/audit resolution. |
| Overdue unfiled return hidden; dashboard base currency/degraded state — R3 MED-05, R5 H02, R8 L01 | **Closed-source** | P274 base-currency aggregates, overdue HIGH alert and UNAVAILABLE/degraded web contract. |
| Active/inactive organisation filtering — R4 LSG24-H05 | **Closed before these reports** | P263 active-only default was independently observed by several earlier reports; P274 labels the allegation stale. |
| Coverage rebuild scale — R1 OPS-01, R8 AUD-M04 | **Measurement recorded / not independently verified** | Project records 1k at 0.31s and 10k at 3.67s; no benchmark here. Bounded read-side batching remains a design watch item, not a proven budget failure. |
| Retention vs CASCADE / ORM bypass — R2 M05 and related R5 notes | **New regression / Open** | P278/P282/P283/P284 strengthens FK, ORM, floor, hold and child-family controls, but LSG31-C01 omits filed evidence from the archive. |
| InvoiceNow transaction-date basis — R1 GST-04(date family), R2 H01, R5 H04, R6 H02, R7 H03, R8 H02 | **Open** | Project still registers the ruling; current IRAS confirms separate issuance/posting rule. LSG31-H01. |
| Cohort/applicability and reverse-charge/exclusions — R1 GST-04, R2 H02/H03, R5 H04, R6 H05, R7 H04/H05, R8 H02 | **Open** | No first-class effective-dated cohort/exclusion decision; OVR family remains reportable in the current doctrine. LSG31-H02. |
| Statutory turnover monitor — R1 FIN-02, R5 M05, R8 M05 | **Open / owner-tax ruling** | P284 still registers the statutory monitor; non-statutory sales KPI must not become a registration verdict. |
| Published signing key / DEBUG / admin / HTTP / non-Secure cookies / shared Owner — R2 H05, R3 CRIT-02/HIGH-04, R4 C01, R5 C01/H03, R7 C01/H01, R8 C02 | **Open** | P274 explicitly ignored dev/demo family; current public Next dev and admin remain; signing reuse not freshly HMAC-tested. LSG31-C02/H04. |
| Proxy/client IP attribution — R5 R16-M01 | **Open deployment family / not retested** | No current authenticated audit-log probe; do not inherit old bridge-IP observation as fresh evidence. Validate `CF-Connecting-IP` and throttle identity during hardening. |
| Branch protection — R2 M07, R5 M06 and repeats | **Open** | Current GitHub API still reports unprotected `main`. |
| Migration definition/provenance parity — R2 M04, R4 H03, R8 L03 and related | **Partial** | Apply scripts improved, fresh-load records positive; full populated definition/behaviour parity remains outstanding. LSG31-H05. |
| Reconciliation adjustment and IRAS-exception policy — R2 M06/I04-related | **Owner/product decision** | P284 leaves exception policy beyond F7 registered; require a tax-owner-approved workflow, not invented automation. |
| Dependency path / lint/docs counts — R2/R3/R8 low families | **Mostly Closed-source, new documentation drift** | P266/P274 warning and lint cleanup recorded; LSG31-M02/L01 remain. |

### 9.2 Per-report conclusion

| Report | Net conclusion at current head |
|---|---|
| **2026-12-20_1** | OS/OP, manual deadline, false all-clear, journal cash, link attribution, UTC date and dashboard-state issues have source remediations. Cohort/turnover remain open; scale only has project measurements. |
| **2026-12-20_2** | UTC, manual correction, attribution, MFA race, mixed evidence and most engineering rows are remediated. Transaction date, cohort/exclusions, deployment, branch protection and full migration proof remain open. Retention is reopened by LSG31-C01. |
| **2026-12-20_3** | Migration extraction/stamp, OS/OP, refund sign, numeric bounds, NA/ME, UI parity, journal/currency and dashboard issues are remediated in source. Public key/dev posture and Django upgrade path remain open. |
| **2026-12-20_4** | Deadline, settlement presentation, classification and inactive-org rows are closed/stale as applicable. Published key and migration-equivalence assurance remain open; later waves address other registered rows. |
| **2026-12-20_5** | OS/OP, overdue alert, deadline/manual, false all-clear, journal, attribution, MFA, default-org and dashboard issues have source fixes. Key/dev posture, InvoiceNow rules, turnover, branch protection and proxy verification remain open. |
| **2026-12-20_6** | OS/OP, manual deadline, false all-clear, attribution, journal, UTC and missing-evidence issues have source fixes. Transaction period and applicability remain open. |
| **2026-12-20_7** | Broad engineering remediation is real, but its Critical/High deployment and InvoiceNow families remain open; retention needs a new fix and dynamic MFA/upgrade evidence remains outstanding. |
| **2026-12-20_8** | Migration extraction, OS/OP, UTC/manual deadlines, UI, journal, attribution, MFA, dashboard and validation rows have source fixes. Public key/dev posture, InvoiceNow rules, turnover and full held-volume assurance remain open. |

**No report should be quoted as “fully cleared.”** Equally, it would be inaccurate to say no progress occurred: most application-level engineering rows have substantive source changes and project-recorded regression coverage.

---

## 10. Public endpoint observations

| Probe | Observed result | Confidence / limitation |
|---|---|---|
| `GET https://ledgersg-api.jesspete.shop/health/` | `status=healthy`, `database=connected`, `version=1.0.0`, `build_sha=d3312859` | **Verified** body retrieval only. |
| `GET https://ledgersg-api.jesspete.shop/api/v1/health/` | Same reduced body/build | **Verified**. No internal health detail exposed in this response. |
| `GET http://ledgersg-api.jesspete.shop/health/` | Health body retrieved | **Verified retrieval only**; final URL/redirect chain unavailable, so no HTTPS-enforcement verdict. |
| `GET https://ledgersg.jesspete.shop/` | HTML includes Next development/Turbopack/HMR chunks, development marker and `/app/.next/dev` paths | **Verified** development-serving posture. |
| `GET https://ledgersg.jesspete.shop/login` | Public email/password form and register/forgot-password links | **Verified**; no submission. |
| `GET https://ledgersg-api.jesspete.shop/admin/login/` | Django administration login page | **Verified** route exposure; no authentication attempt. |
| Authenticated demo workflows | Not run | **Unverifiable** with retrieval-only interface; not a pass/fail result. |

The health result is consistent with the P284 mirror record. It does not prove schema equivalence, MFA correctness, statutory correctness, reproducible buildability or production security.

---

## 11. Required real-world E2E and migration follow-up plan

**All scenarios below are planned, not executed.** Use synthetic records in isolated organisations and named test users; never canonical demo books. Read secrets interactively or from an approved secret store, not shell history or report artifacts. Deactivate/delete only synthetic organisations and verify cleanup.

| ID | Scenario | Required observable evidence | Status |
|---|---|---|---|
| E01 | Login → me → refresh → reload → logout; two distinct sessions | Correct user/org envelope; old refresh rejected; only logged-out lineage revoked; reload survives; Secure/HttpOnly/SameSite attributes correct | Not run |
| E02 | TOTP enrol/confirm → TOTP login → recovery-code login → scoped step-up → disable | Secrets shown once; replay refused; skipped-window policy correct; scope A does not open B; disable revokes sessions | Not run |
| E03 | Pause login after confirmed-device detection, deactivate factor on second connection, resume | Typed `mfa_state_changed`; no single-factor JWT mint | Not run |
| E04 | Owner and Viewer across two organisations | Viewer cannot mutate; foreign-org policy consistent; no cross-org contact/document/coverage/cash data | Not run |
| E05 | Create SR, ZR, ES, OS, OP, NA, ME, mixed and missing-metadata documents plus credit notes | F5 boxes and coverage classifications reconcile; mixed/unknown require review; OS/OP compute succeeds with honest exclusion | Not run |
| E06 | Compute → review → locally file F5 at 00:30 SGT before due date | Declaration persists; automatic and manual effective deadlines use `min(SGT filing date,due)` | Not run |
| E07 | Invoice issued in period A with early payment/tax point in B; purchase posting election | InvoiceNow follows issuance/posting rule independently of F5 boxes; appears exactly once | Not run |
| E08 | Not-yet-mandated existing registrant, voluntary 2026 registrant, overseas/RC-only entity | Only mandated entity becomes due/overdue; other cohorts read NOT_YET_MANDATED/EXCLUDED | Not run |
| E09 | Reverse charge, deemed supply, exempt financial/DPT, import permit, genuine ZR control | Excluded rows read NOT_REQUIRED with reason and leave overdue denominator; ZR control remains in scope | Not run |
| E10 | Manual declaration typo → scoped supersession → rebuild | Original retained immutably; successor effective; reason/actor/time audited; one contribution | Not run |
| E11 | Liability allocation linked to bank debit/credit, partial/excess/void, cash and non-cash journals, REFUND | Only eligible direction/state/currency/cash-leg evidence reconciles; exact outstanding/credit and signed refund totals | Not run |
| E12 | Direct SQL metadata-only update after linkage as app role | `linked_at`/`linked_by` rewrites refused; first attachment and controlled reversal still work | Not run |
| E13 | Maximally populated F5/F7/F8 → archive → purge in disposable DB | Every required box/declaration/lineage/evidence value reconstructs; digest verifies; no silent field loss — **LSG31-C01 gate** | Not run |
| E14 | Fresh PG17 load and populated v1.2.89→v1.2.96 upgrade; interrupt/resume; restore | Normalized catalog-definition equality and identical negative behaviour; truthful provenance; restorable backup | Not run |
| E15 | Bank fee/FX/rounding reconciliation | Balanced reviewed adjustment journal, exact match, immutable evidence and reversible correction | Not run |
| E16 | Production-profile negative tests | No DEBUG/HMR/admin public surface; HTTPS/HSTS; restricted CORS; non-public secrets; production assets; reduced health | Not run |
| E17 | Clean release build at exact GitHub SHA | `next build`, `tsc`, ESLint and Vitest pass with zero host-only source patches — **LSG31-H03 gate** | Not run |

### 11.1 Minimum migration oracle

For both fresh and upgraded databases capture and diff: schemas/tables/columns/defaults/generated expressions; CHECK/FK/UNIQUE definitions; indexes and predicates; triggers and function bodies; RLS enabled/forced flags and policy expressions; app-role grants; SECURITY DEFINER execute privileges/search paths; rung version/checksum/provenance. Then run negative probes for cross-tenant reads/writes, double reversal, linked-metadata mutation, journal imbalance, immutable returns, manual supersession and post-floor purge.

### 11.2 Release acceptance gate

Do not release until C01/C02 and H01–H05 are remediated and E01–E17 pass on the exact frozen artifact. M01–M03 require named owner closure. A health response, object count, version label or test badge alone is not sufficient.

---

## 12. Pre-mortem and residual risk

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Typed UUID/channel/date/decimal/string validation is substantially improved; numeric overflow and strict preview rates have source fixes. Authenticated invalid-input replay was not run. |
| Concurrency | MFA disappearance, allocation reversal and idempotency races have source remediations. Two-connection MFA/settlement/default-organisation races still require release evidence. |
| Scale | Project benchmarks report 1k/10k coverage rebuilds within their ceiling. No independent query-plan, large-ledger or soak test was run. |
| Partial network/AP failure | Transmission states distinguish attempts from delivered evidence. Timeout/retry/circuit-breaker and partial-ack failure injection were not run. |
| Empty/NULL/mixed data | Review markers and component evidence are a material improvement. Cohort/exclusion unknowns remain unresolved. |
| Migration interruption | Extraction/stamp tooling is improved; populated interruption/resume and catalog parity are unproven. |
| Retention/deletion | FK/ORM/floor/hold controls are strong in design, but the archive's field-level incompleteness is a current Critical data-loss risk. |
| Public exposure | Published-key risk, development serving, admin and shared Owner dominate operational risk; synthetic-only containment is mandatory. |
| Build reproducibility | Current head has a documented test-only type failure and host-local patch divergence; clean frozen-SHA build evidence is required. |

---

## 13. Verification ledger

| Check | Method | Result |
|---|---|---|
| Source/live identity | GitHub commit API + public health | **Verified** main `edbccc11…`; live `d3312859…`; current mirror fix modifies Decimal exponent handling only. |
| Recent schema changes | Current rung/apply/changelog/source inspection | **Verified at source** v1.2.90–v1.2.96; **not dynamically certified**. |
| P243 extraction | Current `apply_p243_rung.py` inspection | **Verified source remediation**; original upgrade not replayed. |
| Retention archive | Direct serializer/model/test comparison | **Verified missing filed evidence**; purge consequence **Reasoned**. LSG31-C01. |
| InvoiceNow rules | Current project registers + current IRAS primary page | **Verified unresolved transaction/cohort/exclusion families**; runtime effects **Reasoned**. |
| MFA | Current remediation/source records | **Closed-source for the reported race**; no fresh ceremony/race execution. |
| Prior eight reports | Root-cause mapping to P263–P284 current sources/records | Per-row **Verified/Reasoned** as labelled; no blanket clearance. |
| Public API health | HTTPS GET on two paths + HTTP retrieval | **Verified healthy reduced JSON/build only**; redirect chain unknown. |
| Public web/admin | HTML retrieval | **Verified development assets and public admin login**. |
| Branch protection | GitHub branch API | **Verified `protected: false`**. |
| Build/typecheck | Current Hostinger execution record | **Verified documented failure/local patch**; independent build **Unverifiable**. |
| Project tests/fresh loads | P284 mirror and Hostinger records | **Project-recorded green**, not executed by this review. |
| Authenticated E2E | Retrieval-only interface | **Unverifiable**; scenarios supplied, not represented as executed. |
| Dependency vulnerability scan | Not executed | **Unverifiable**; no “zero vulnerabilities” claim. |

---

## 14. Source references

### 14.1 Immutable repository baselines

- Current head: <https://github.com/nordeim/ledgersg/tree/edbccc111f4b4b72ad35422ae2e1751d6f6965f7>
- P284 application baseline: <https://github.com/nordeim/ledgersg/tree/85a9340a949406fb6ada5bf1dd68ebc4fe378414>
- Live/mirror fix: <https://github.com/nordeim/ledgersg/tree/d3312859fa6454391d26dd4e84f467431adf43f1>
- Retention service: <https://github.com/nordeim/ledgersg/blob/main/apps/backend/apps/core/services/retention_service.py>
- GST return model: <https://github.com/nordeim/ledgersg/blob/main/apps/backend/apps/core/models/gst_return.py>
- Coverage service: <https://github.com/nordeim/ledgersg/blob/main/apps/backend/apps/peppol/services/coverage_service.py>
- P243 apply script: <https://github.com/nordeim/ledgersg/blob/main/scripts/apply_p243_rung.py>
- P274 session record: <https://github.com/nordeim/ledgersg/blob/main/docs/session_554.md>
- P284 mirror/environment record: <https://github.com/nordeim/ledgersg/blob/main/docker/env_settings_explained.md>
- P284 Hostinger record: <https://github.com/nordeim/ledgersg/blob/main/docs/hostinger_vps_codebase_deployment_and_testing_status.md>

### 14.2 Regulatory primary sources

- IRAS, **GST InvoiceNow Requirement**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS, **Responsibilities of GST-registered businesses**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/responsibilities-of-a-gst-registered-business>
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>

---

## 15. Final decision

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST filing, mandatory InvoiceNow reliance, authorised retention purge, or held-volume production upgrade.

The codebase has absorbed a large number of prior findings and the MFA/schema/GST controls are materially stronger. That progress does not offset the new archive data-loss defect, unresolved InvoiceNow applicability/date/exclusion rules, public development/key posture, current build blocker and missing populated-upgrade evidence. A production reconsideration requires the fixes and executed E01–E17 evidence on one immutable, clean release artifact.

**Conditional synthetic-demo use only** after external access containment, non-public secrets, synthetic records and clear non-production labelling.
