# LedgerSG — Independent code audit

18 December 2026 UTC · 19 December 2026 Singapore · main · b98073d99e449238a11d8c92d4d62c8b3e02655d

**9 findings: 0 critical, 2 high, 5 medium, 2 low.** This count covers the scoped functional and accounting review only. It is not a count of all outstanding issues in the seven earlier reports.

**Recommendation: Hold release.** Do not rely on the coverage ledger for GST InvoiceNow compliance. The deadline uses the wrong dates, and no automatic ledger build was found in the application. A clean schema comparison does not establish a complete filing workflow.

**Scope:** Targeted, read-only review. Source paths below are relative to apps/backend unless otherwise noted. Verified means an observed result or directly inspected fact; Reasoned means the impact is inferred, not reproduced end to end. Unverified items are not passes. This is not a legal opinion, penetration test or statutory certification.

## Findings

### GST-01 | High | GST returns | InvoiceNow uses the wrong submission deadline

**Location:** apps/peppol/services/coverage_service.py:70–73,144,219–220; database_schema.sql:1294,12473.

**Evidence:** IRAS requires the earlier of the date the relevant GST return is filed and its filing due date. The builder compares invoice payment due date with filing due date; manual entry substitutes document date. The SQL column comment repeats the incorrect rule. In isolated execution with 30 April 2026 due, the helper returned 1 January for a 1 January document and 30 April for a 1 May payment date. If actually filed on 15 April, the correct deadline in both cases is 15 April. A null payment date, allowed by the SQL column, produced TypeError in the helper.

**Impact:** False overdue alerts, missed early-filing cutoffs and possible batch failure. The transaction date determines the relevant period, not the submission deadline.

**Recommendation:** Resolve the relevant period using the applicable sales or purchase basis. Default to filing due date until actual filing is evidenced, then take the earlier Singapore calendar date. Reconcile historical rows without rewriting receipt history. Test early, late, unfiled, null payment date and timezone boundaries. Correct the SQL comment too.

**Confidence:** Verified helper outputs and official rule; Reasoned production impact. No real filing was made.

### GST-02 | High | InvoiceNow | Coverage can omit unsubmitted documents

**Location:** apps/peppol/services/coverage_service.py:99–162,268–336; apps/peppol/views.py:306–369; apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:63 from repository root.

**Evidence:** A tracked Python search for build_coverage_ledger outside tests found its documentation and definition only. GET calls coverage_position over stored rows; POST calls declare_document. The UI reads that position. A document with no row cannot contribute to the never-submitted count. The builder itself selects issue dates and a fixed status list, not an independently reconciled return population.

**Impact:** Zero overdue records cannot distinguish full compliance from an empty or incomplete ledger. A separate external job was not established.

**Recommendation:** Establish a supported, idempotent build after document changes and before filing. Compare expected versus represented documents in both directions, display last successful refresh and mark incomplete coverage unknown. Test approved sales, purchases, credits, cancellations, excluded items, non-Peppol documents and delayed submissions. Resolve GST-01 and GST-03 before scheduling builds.

**Confidence:** Verified repository call-site search; Reasoned completeness risk. Runtime scheduling outside this repository is unverified.

### GST-03 | Medium | InvoiceNow | Submission status can overstate the evidence

**Location:** apps/peppol/services/coverage_service.py:117–156,202–216,253–265.

**Evidence:** The isolated status helper returned SUBMITTED with a timestamp but no evidence reference. The builder selects delivered transmissions and replaces evidence_ref with the submission ID or null on a matching identity. It does not copy submitted_at. The comment promises preservation, but the defaults overwrite an existing reference when the source has none. The manual path refuses an already-present identity.

**Impact:** A user declaration can look like independently evidenced submission. Rebuilding could erase an associated reference. Delivery to a buyer is not itself IRAS confirmation.

**Recommendation:** Separate declared, transmitted, evidenced and acknowledged states. Record source, time and immutable evidence history. Merge only stronger evidence. Test a manual record followed by no transmission, then delivery with and without an IRAS reference, then repeated refreshes.

**Confidence:** Verified status helper; Reasoned overwrite from update_or_create semantics. No provider contract test.

### GST-04 | Medium | GST returns | Zero tax is treated as zero-rated supply

**Location:** apps/peppol/services/coverage_service.py:88–95,141; database_schema.sql:12444–12445.

**Evidence:** The extracted helper mapped GST amounts 0, 9 and −9 to ZERO_RATED, STANDARD_RATED and ZERO_RATED respectively. The database also supports EXEMPT and OUT_OF_SCOPE, which this helper cannot return. IRAS distinguishes exempt supplies from zero-rated supplies.

**Impact:** A generated ledger can misstate the nature of a transaction. The negative value is a boundary test, not proof that production credit notes carry negative source totals. This observation does not establish an F5 arithmetic error.

**Recommendation:** Derive category from tax codes and source lines, preserve original treatment on adjustments, and split or flag mixed documents. Reconcile totals by category against the filing basis. Test exempt, zero-rated, mixed and reversed lines separately.

**Confidence:** Verified helper and SQL vocabulary; Reasoned reporting impact.

### FIN-01 | Medium | Settlement | Cash reconciliation counts declared amounts

**Location:** apps/gst/services/return_service.py:4565–4709,4814–4852; database_schema.sql:9980–10001.

**Evidence:** The service checks link identity, currency and reuse. linked_sum totals allocation amounts, not the linked cash amounts. unmatched_cash compares only evidence greater than the allocation. The journal arm has no equivalent amount comparison in this loop. A S$100 obligation and S$100 allocation linked to S$60 of cash would contribute S$100 to the threshold, not S$60.

**Impact:** CASH_RECONCILED can hide a shortfall. The example is a source walkthrough, not a database transaction executed in this review.

**Recommendation:** Normalize direction, cleared amount, reversals, currency and journal cash legs. Distinguish linked from matched and show shortfall and excess separately. Require S$40 outstanding in this example; repeat with refund, partial, voided, split and duplicate evidence.

**Confidence:** Verified summation expression; Reasoned outcome.

### FIN-02 | Medium | Reporting | Revenue metrics use inconsistent credit-note rules

**Location:** apps/reporting/services/dashboard_service.py:229–275,420–449.

**Evidence:** Fiscal-year revenue includes overdue documents and subtracts credits. Month-to-date revenue and rolling turnover include only approved, partially paid or paid sales invoices and debit notes. For a same-window S$1,500 sale and S$200 approved credit the filters imply S$1,500 versus S$1,300. The rolling query includes both endpoints of today minus 365 days through today.

**Impact:** Dashboard figures may disagree for reasons other than their periods. A rolling revenue indicator is not, on its own, a statutory registration determination.

**Recommendation:** Share a signed-document basis where the business meaning is the same. Separately define taxable turnover, period endpoints, exclusions and prospective obligations. Test credits, overdue status, fiscal year boundaries, leap days and negative net months.

**Confidence:** Verified query filters; Reasoned example. No customer totals were read.

### GST-05 | Medium | InvoiceNow | Manual declarations lack period and format checks

**Location:** apps/peppol/views.py:351–369; apps/peppol/services/coverage_service.py:179–246.

**Evidence:** The view passes a dictionary to the service and catches CoverageError. The service checks direction, type, reference, duplicate identity and FILED status. It parses dates, timestamps and decimals directly and does not establish that the transaction belongs to this return. Conversion errors are not CoverageError. Whether global handling translates them was not tested.

**Impact:** Operators may assign transactions to the wrong return or get an unhelpful validation response. No malformed live request was made.

**Recommendation:** Validate a typed declaration before writing. Enforce finite decimal scale, supported categories, timezone, evidence consistency and the appropriate issuance or posting basis. Return field errors and test period boundaries, empty dates, duplicate declarations and corrected periods.

**Confidence:** Verified local control flow; Reasoned end-to-end behavior.

### MFA-01 | Low | MFA | Login and step-up differ on clock tolerance

**Location:** apps/core/services/mfa_service.py:289–335,423–493,909,945–1025; database_schema.sql:12627–12633.

**Evidence:** The P253 device field is present in PostgreSQL. Login calls the shared acceptance helper; step-up retains a separate comparison. This supports the prior report’s concern about inconsistent availability when device and server clocks differ. It does not demonstrate an authentication bypass.

**Impact:** A legitimate user may need to wait or retry when moving from login to an action requiring confirmation.

**Recommendation:** Document whether the difference is intentional. Specify one clock-tolerance policy or a deliberate stricter step-up policy with clear recovery guidance. Verify both user journeys with a controlled clock and dedicated test account, keeping single-use guarantees intact.

**Confidence:** Verified code-path difference; Reasoned user impact. No live factor was changed or tested.

### DOC-01 | Low | Documentation | IGDS guidance contradicts the return service

**Location:** README.md:1875–1878 from repository root; apps/gst/services/return_service.py:144–181,1314–1329.

**Evidence:** The README says the current calculation derives Boxes 18–21 for every filer. The helper checks igds_approved, derives Boxes 18 and 20 for approved organizations and zeroes that pair otherwise. This does not independently verify every field in the rendered form.

**Impact:** Operators may interpret a non-applicable zero as a missing declaration or incorrectly change a return.

**Recommendation:** Document applicability, blank versus persisted zero and Box 19 source evidence separately. Publish reviewed examples for both regimes and check the filed representation against them.

**Confidence:** Verified documentation and implementation conflict.

## Schema review

### Fresh installation and regression comparison

**Verified:** PostgreSQL 16.16, private Unix socket, two empty databases in one disposable cluster. Compared 7fba05c5 (v1.2.81) and b98073d9 (v1.2.87). Git reports 639 insertions and 5 deletions for apps/backend/database_schema.sql. The SQL was loaded via node-postgres as one batch per database, excluding psql’s ON_ERROR_STOP command and the two optional password conditionals. This was not the Docker installer. Required extensions loaded. Both batches completed.

**Catalog:** Outside pg_* and information_schema, ordinary tables increased 57 → 60 and ordinary indexes 170 → 183. Comparing information_schema column names, underlying type names and nullability plus index names and noninternal trigger names gave 1,045 → 1,102 entries, 57 additions, no removals. HEAD had zero invalid indexes in pg_index. These are physical counts, not the project’s policy census.

**Replay:** Applied HEAD lines 5969–6170, 9768–10102 and 12416–12636 to the empty v1.2.81 installation: the replaced audit function and the two blocks of added DDL. Sorted catalog projections matched fresh HEAD exactly, 1,713 entries each. Projection: column signatures as above, index and noninternal trigger definitions, named constraint definitions and function body fingerprints using namespace, name and MD5 of prosrc. Fingerprints here are for comparison only. This is a hand-selected DDL replay, not proof of the migration runner or its checksums.

**Limits:** No populated conversion, concurrent writers, divergent existing objects, previous duplicate corrections, locks, interrupted migration, restore, grants, full policy equivalence, defaults, numeric precision comparison or production performance proof. FRESH-BOOT rows 1.2.83 through 1.2.87 establish seed presence only. No blanket no-regression verdict.

### Recent changes and residual risk

**P243 · 26f592d0 · 1.2.82:** Allocation request fingerprint, unique reversal target and journal trigger additions. The catalog contains uq_settlement_allocation_reverses. SQL lines 10054–10066 check a posted target on the same return. The service enforces same direction at 4419; replacement amounts are intentionally editable. Do not require equal figures without a business decision. The normal replay compares request hashes at 4306–4315; the exception fallback at 4541–4545 returns a matching row directly. A concurrent mismatch was not reproduced. Require a two-writer integration test before declaring idempotency closed.

**P244 · b47f3a60 / a7b6060f · 1.2.83:** core.schema_rung_history exists. Confirm one authoritative revision per production database, actual applied checksums, safe resumption and failure reporting. A fresh seed does not demonstrate that history.

**P245 · 716076a1 / 2e5a634a · 1.2.84:** Three cash references, at-most-one check and three unique indexes observed. Association is not monetary reconciliation; see FIN-01. Confirm corrected and reversed allocations release or retain evidence according to an explicit policy.

**P249 · fcc551e7 · 1.2.85:** Coverage table, unique identity, deadline index and updated audit function. The unique identity uses organization, return, direction, document type and reference. Include two suppliers with the same reference in acceptance fixtures; determine whether a source identifier or supplier dimension is required.

**P251–253 · 30151273 / 63732e56 / cff58f38 · 1.2.86–87:** Session record and nullable TOTP device timestamp are present. Their structural presence is not runtime certification. Include ordinary sign-in, step-up and sign-out in the release suite.

### GST return lifecycle

**F5:** apps/gst/services/calculation_service.py:470–499 derives Box 4 from Boxes 1–3 and Box 8 from Box 6 less Box 7. Box 13 uses GL revenue with document and out-of-scope reconciliation. return_service.py:1297–1310 persists the basis; around 2163 it addresses variance review. Test S$1,000 standard supplies, S$200 zero-rated, S$50 exempt, S$90 output and S$18 eligible input: expect Box 4 S$1,250 and Box 8 S$72 before other adjustments. This is an acceptance fixture, not an executed result.

**Corrections and cessation:** return_service.py:2781,3022,3354,3653,3805 exposes F7 request/proposal and F8 creation, retained assets and final declaration. Exercise original versus revised figures, prior periods outstanding, valuation basis, retained assets and review after mutation. README:1854–1874 describes operator responsibilities for deposits, small balances and asset valuation. Reconfirm those instructions with a Singapore tax practitioner; do not infer complete automation from route presence.

**Filing evidence:** A local FILED state or operator reference is not proof of IRAS acceptance. Keep the return acknowledgment, invoice-data evidence and bank settlement as three separately reconcilable records. Compare non-IGDS and IGDS forms, partial exemption, credit adjustments, foreign currency rounding and historical periods before sign-off.

**Regulatory basis:** IRAS describes phased applicability, including voluntary applications from 1 April 2026, subject to the applicable start rules. Determine each entity’s effective date. Reportable transactions include standard and zero-rated sales and purchases and exempt supplies, subject to exclusions. The transaction date selects the return; the submission cutoff is a different calculation. No assertion about the demo organization’s legal status is made.

**Source:** https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement

**Flow guide:** https://www.iras.gov.sg/docs/default-source/uploadedfiles/gst/gst-invoicenow-onboarding-guide.pdf?sfvrsn=98a2f43b_3

### Architecture and operational boundaries

**Design:** Next.js/React views and hooks call Django REST views over service-layer workflows. PostgreSQL is SQL-first; Django framework migrations are not a substitute for the application schema. Redis and Celery support asynchronous work. Document approval, ledger posting, calculation, review, filing declarations, InvoiceNow evidence and settlement are separate transitions. Test their connections, not just each table.

**Scale:** coverage_service.py:119–157 loads delivered transmission history for the organization into a dictionary and performs an update_or_create per document inside one transaction. Before enabling automation, constrain history to relevant documents, measure query count, peak memory and lock duration on realistic quarters and keep retries idempotent. No timing benchmark was executed.

**MFA:** The service exposes enrollment, confirmation, recovery handling, verification and action-specific step-up. The API guide describes privileged enrollment and scoped confirmation. Verify ordinary enrollment, confirmation, recovery, cancellation, factor replacement and accessible error messages using isolated accounts. Test supported WebAuthn and TOTP flows separately. MFA-01 is an availability observation only. No credential, session or vulnerability testing was performed.

## Prior audits

### How to read the reconciliation

**Method:** Each heading identifies a file under docs/ with prefix Independent_Code_Review_Audit_Report_ and suffix .md. IDs repeat between reports, so use the file and issue together. Closed here means only the named narrow observation is contradicted by current source or catalog evidence. Partial means a component landed but the original outcome is not established. Unlisted findings, including security issues, remain unverified, not resolved. This is a selected functional crosswalk, not exhaustive closure of every historical ID.

### 2026-12-18_1 · Partial

**LSG16:** H03 remains open (GST-01–04). M03 now has links but not amount matching (FIN-01). M04 normal payload comparison exists; race outcome remains unverified. M08 now has a migration ledger, not a proven populated upgrade. I01 superseded for fresh boot only. I02 provider evidence not tested. I03 filing-versus-acceptance distinction retained. Independent review, UEN and provider operating controls not certified.

### 2026-12-18_2 · Partial

**LSG17:** H03 remains open. M08 ledger absence closed structurally, deployment portability unverified. M10 zero IGDS copies must be assessed by filer type; zero for non-IGDS is intentional in the service, not by itself a confirmed defect. See DOC-01. No approved IGDS filing or external receipt was inspected.

### 2026-12-18_3 · Partial

**LSG17 in this file:** M02 partial cash and fingerprint support. M06 missing unique reversal index closed in catalog. M08 ledger present. M04 UI progress is visible in reports-client.tsx, use-reports.ts and coverage-dialog.tsx, but this does not prove the complete settlement, UEN and emergency-review journeys. H03 open. Provider configuration and organizational workflow concerns are not independently closed.

### 2026-12-18_4 · Partial

**LSG18 in this file:** M03 fiscal-year credit netting addressed; rolling turnover still differs (FIN-02). M04 improved: return_service.py:4898–4906 includes overdue open returns and implements missing-period lookup, called by apps/gst/views.py:1078. End-user visibility unverified. M05 unique reversal target now present. L01 journal trigger added but behavioral fixtures not rerun. L04 PostgreSQL 16+ banners align. L05 username and current-password autocomplete observed in the rendered mobile form; original server HTML not separately checked. L06 partial per MFA-01.

### 2026-12-18_5 · Partial

**LSG18 in this file:** H03, M03 and M04 remain incomplete. M05 duplicate correction index present. M09 ledger present but release orchestration unverified. M12 web coverage dialog exists; broader workflow unverified. L04 corrected: schema lines 20 and 786–787 describe the expanded box model. L01 prose drift persists in other areas. L03 frontend suite warnings not remeasured.

### 2026-12-19_1 · Open items remain

**LSG19 in this file:** H03 split: automatic materialization remains unsupported by the call search. HEAD reads is_configured as a property; 18d84a70 called it as a function. The change is visible in git diff and a regression test file exists at tests/peppol/test_coverage_property_regression_p255.py. Not rerun. M01, M02 and M04 correspond to FIN-02, GST-05 and FIN-01. M05 operational workflow and M07 production apply assurance remain unverified.

### 2026-12-19_2 · Open items remain

**LSG19 in this file:** H03 verified at helper level. M01, M02 and M05 reflected in GST-05 and GST-03. M04 same-type check exists in the service; SQL target checks are narrower. Replacing a mistaken figure need not preserve the old amount. M07 fallback comparison still not evident; concurrency not established. M08 populated-upgrade proof outstanding. L01 supported by DOC-01, L02 not closed, L03 supported at source only. I01 remains a disclosure, I02 revision difference confirmed, I03 earlier results not counted as new runs. M03 and M06 are not certified here.

## Verification

### Evidence ledger

**Verified · Repository:** Cloned https://github.com/nordeim/ledgersg.git into an isolated workspace. main at b98073d99e449238a11d8c92d4d62c8b3e02655d. No LedgerSG source edits. Reviewed selected sections and indexed the requested documents, not a full line-by-line review of the monorepo. The later 19_3 report at HEAD was not counted as an independent test or as one of the seven requested comparisons.

**Verified · Database:** Two fresh loads, one empty-baseline replay and catalog comparisons described above. No real records imported. Temporary database stopped. Isolated Python execution used the actual AST function definitions for _earlier_of, _supply_type and _row_status, not the Django ORM or HTTP stack.

**Verified · Public availability:** GET https://ledgersg-api.jesspete.shop/health/ returned HTTP 200 JSON, healthy, database connected, version 1.0.0, build_sha 18d84a70. GET https://ledgersg.jesspete.shop/ returned 307; following redirects got dashboard HTML with 200. Chromium then showed /login/?redirect=%2Fdashboard%2F with email and password controls. This is a sign-in page, not an authenticated dashboard result.

**Verified · Mobile:** At 390 × 844 the login form had username and current-password autocomplete, no document-level horizontal overflow and remained available after reload. Desktop navigation also reached the login form. No password was transmitted. There was no protected demo password binding in the execution environment; credentials were not copied into logged commands or artifacts.

**Revision mismatch:** git diff 18d84a70 HEAD -- apps shows changes in coverage service and view, auth and MFA services, production settings, test documentation and the coverage regression test. No schema file difference in this range. A health SHA is a deployment claim, not proof of actual database state, frontend version or image provenance.

**Not run:** Authenticated demo scenarios, MFA enrollment, provider submissions, statutory filing, writes, populated migrations, production restore, full pytest/Vitest/browser suites, repository lint and type gates, load tests, accessibility conformance and dependency assurance. Docker was unavailable. No conclusions about vulnerability status or security remediation. No upstream push or deployment. This report is not release approval.

### Deployment and evidence sources

**Reading map:** AGENTS.md and Project_Architecture_Document.md architecture sections; CLAUDE.md and README.md project conventions and status; docs/DEPLOYMENT.md schema guidance; API_CLI_Usage_Guide.md enrollment, step-up and filing contract. These sources state intent, not independently observed runtime outcomes.

**Sandbox:** docker/README.md describes Cloudflare Tunnel routing separate public web and API hostnames to host-loopback services. docker/env_settings_explained.md distinguishes container initialization and runtime environment settings. docker/z-sandbox-tests-execution_SKILL.md, docker/run_z_sandbox_tests.sh and docker/z_sandbox_last_refresh_summary.md describe a rebuilt mirror, prerequisites, browser warm-up, test execution and restoration. The refresh record identifies P254 at 18d84a70 and distinguishes later expectations. No rebuild, reset, pruning or runner execution against public infrastructure. Tunnel configuration was not independently inspected.

**Method:** Used the skills/skills-catalog.md entry for frontend-ui-testing-journey and its planning, browser interaction and DOM validation approach. Existing logs, test badges and prior audit assertions were treated as leads, not rerun results.

### E2E acceptance plan · Not executed beyond sign-in

**1 · Read-only public journey:** With protected credential injection and an approved demo account, sign in normally, record only build identity and non-sensitive results, reload, open Reports, verify period and organization context, compare dashboard and report totals on identical dates, open existing coverage and settlement views, then sign out. Stop at any factor challenge requiring the account holder. Do not change shared settings.

**2 · Dedicated staging:** Pin web and API to the same revision. Seed a synthetic organization and independent preparer/reviewer. Walk normal MFA enrollment and filing confirmation. Verify the F5 fixture, credits and GL variance. Compare printed declaration, ledger and dashboard. Exercise F7 corrections and F8 cessation without transmitting to IRAS.

**3 · Provider sandbox:** Account for sales and purchases on and off Peppol. Rebuild twice, check expected-versus-represented counts, manual evidence retention and pending versus acknowledged states. Simulate provider delay and retry in staging. Never interpret missing data as success.

**4 · Database rehearsal:** Restore an anonymized v1.2.81 backup in isolation. Run the supported migration process, compare schema and ledger balances, exercise journal posting and correction concurrency, interrupt and resume, and time restoration. Retain per-revision logs and reconciliation totals. Require no lost rows, double settlements or unexplained balance changes.

### Release decision

**First:** Correct GST-01 and GST-02 together with evidence preservation, classification and period validation. Obtain sign-off from the tax owner on applicability, exclusions and notification wording. Reconcile a representative quarter to provider evidence.

**Next:** Demonstrate matched cash amounts, aligned revenue definitions, MFA workflow consistency and an authenticated test run on a pinned build. Resolve documentation and named prior findings with per-issue evidence. Require separate authorized security assurance and a tested rollback before production use.

**Residual risk:** An empty-database match can coexist with incorrect financial outcomes. Approval should depend on populated upgrades and observable business results, not object counts or inherited suite totals.
