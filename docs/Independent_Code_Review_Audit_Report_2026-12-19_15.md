# LedgerSG · Independent code review and audit

19 December 2026 · nordeim/ledgersg · main · 96f339a316a622909a0c74b80e15a74e2ad96c87

## Overview

**Hold the release.** 10 findings: 4 High, 5 Medium, 1 Low. No Critical finding established within this functional review. This is not a security clearance, legal opinion or certification of a deployed taxpayer’s compliance.

**Decision:** Do not rely on the version stamp to approve an upgrade, the cash badge to confirm settlement or the coverage ledger to certify InvoiceNow timeliness. Two databases with identical headline counts had different constraints. A normal outgoing S$100 debit produced an S$200 shortfall. A zero-rated sale was labelled exempt. These are independent release gates.

**Scope:** PostgreSQL schema evolution, GST returns, settlement, InvoiceNow, MFA availability, seven prior reports, public navigation and health. Evidence is strongest for PostgreSQL and isolated calculations. No application changes made. Findings are deduplicated; inherited claims outside the tested scope are not counted as newly confirmed findings.

**Reading guide:** Verified means observed execution or an explicitly identified source fact. Reasoned means impact inferred from that fact. Unverified means the relevant evidence was unavailable or the scenario was not run. Paths beginning with apps/gst, apps/core, apps/reporting or apps/peppol are relative to apps/backend. Line numbers refer to the audited commit, not the documentation commit.

## Findings

### DB-01 | High | Database | Upgraded databases lack three settlement constraints

**Verified · PostgreSQL 17.12.** An installation from 2e5a634a upgraded with the current P249, P251 and P253 SQL reached 1.2.87 with 48 domain objects and 157 policies. Fresh HEAD returned the same values. Only fresh HEAD had all three composite settlement foreign keys; the upgraded copy had zero. Even the pre-P258 snapshot e9150b34 already reported 1.2.87.

**Location:** apps/backend/database_schema.sql:10084–10139; scripts/apply_p245_rung.py:51–59. The P245 extraction ends at its own completion block. The P258 DDL follows it. There is no dedicated P258 installer in the reviewed rung family. Replaying P245 is not a substitute.

**Impact:** The same application version can enforce different accounting relationships. Restoring a pre-P258 volume and checking only counts cannot establish equivalence. No customer data corruption was observed.

**Fix and acceptance:** Ship a new, separately versioned transition. Check existing references, quarantine exceptions for operator review, build the parent keys and validate the three foreign keys. Compare actual columns, parent tables, actions and validation flags on clean and upgraded databases. Prove a second run is safe and a failed run leaves the old version intact.

### GST-01 | High | GST returns | Bank debits inflate the GST cash shortfall

**Verified · isolated arithmetic.** apps/core/models/bank_transaction.py:35–40 defines debits as negative. Executing apps/gst/services/return_service.py:4785–4843 with a S$100 payable and one S$100 allocation linked to a −100 bank transaction returned reconciled −100, shortfall 200 and PARTIAL_CASH_LINKED. A +100 credit instead returned CASH_RECONCILED. A +25 credit returned a 75 shortfall. These were synthetic linked rows, not HTTP submissions.

**Cause and impact:** The calculation compares the raw signed bank amount with a positive allocation. It does not first match direction to the obligation. A payment can look unpaid, or an incoming amount can appear to settle a payable. The payment-only currency check is at 4643–4659. The journal branch credits the declared amount without measuring a cash leg.

**Fix and acceptance:** Derive expected movement from payable versus refund and allocation type. Verify currency, direction, posting and reversal state before taking magnitude. Cap by allocation, expose unmatched amounts and keep journal assertions distinct. Test both signs, zero, partial, excess, refund, reversal and unrelated journals. Do not use absolute value alone.

### GST-02 | High | InvoiceNow | Filing does not refresh InvoiceNow deadlines

**Verified · helper and call sites.** apps/peppol/services/coverage_service.py:70–98,236,367,446–457; apps/gst/services/return_service.py:1560–1585,2464–2467. For a return due 31 Jan 2027 and document date 15 Nov 2026, the helper returned 15 Nov before filing and 20 Jan when supplied a filing time of 20 Jan 2027. The only production build call found was at compute. The filing transition sets filed_at later. Manual declarations use document_date and are refused after filing. The status reader consumes the stored deadline.

**Reasoned impact:** A row can be overdue before filing, or still pending after early filing. For example, a document payable in February can retain 31 Jan after a 20 Jan filing. IRAS uses the earlier of the actual relevant return filing date and its filing due date, not invoice payment terms. Local record creation may itself differ from the actual submission date.

**Fix and acceptance:** Store the authoritative filing date with provenance in Singapore time. Before filing show the due date as provisional, not the document date. Derive or update both manual and automatic deadlines atomically, preserving filed evidence and correction history. Test early, on-time, late, midnight and backdated declarations, then reconcile historical rows. Confirm the result through the coverage read, not the helper alone.

### GST-03 | High | InvoiceNow | Zero-rated sales are classified as exempt

**Verified · seeded data and helper.** apps/backend/database_schema.sql:4352–4357; apps/peppol/services/coverage_service.py:113–165. The installed ZR row had rate 0.0000 and is_gst_charged true. An isolated one-line document with those properties and zero GST returned EXEMPT. ES33 returned EXEMPT; SR at 9% returned STANDARD_RATED. The zero-rate branch leaves exempt_all true even for ZR. This is a new failure mode of the P257 change, not confirmation of the old zero-tax fallback report.

**Impact:** Coverage categories cannot reliably reconcile to the distinct zero-rated and exempt populations. This experiment did not show an incorrect F5 tax amount or an actual misfiled return.

**Fix and acceptance:** Use statutory tax-code categories and transaction scope, not tax amount alone. Preserve mixed-line detail or explicitly mark mixed cases for review. Test ZR, ES33, out-of-scope, reverse-charge, zero-value standard, mixed documents and credit notes against actual seed rows and totals.

### DB-02 | Medium | Database | Migration checks can report success without proof

**Verified · query and source.** scripts/apply_p249_rung.py:136–170 uses an incomplete routine identifier in its catalog query. PostgreSQL returned SQLSTATE 42883 on fresh HEAD. Comparison runs only on success with nonempty output. Calling the correct catalog lookup independently showed the installed routine actually matched after replay. This distinguishes a failed check from a defective installed routine.

**Reasoned impact:** scripts/_stamp_schema_rung.py:55–95 permits a failed history read and checks ordering, not missing predecessors. scripts/apply_p253_rung.py:main iterates DDL and seed separately without stopping on a failed first command; the final process can return failure after attempting the stamp. P245 and P249 print stamp errors as warnings. An operator cannot rely on a successful-looking final line. No live failure injection was performed.

**Fix and acceptance:** Use an unambiguous catalog identity and compare two canonical catalog definitions. Require exactly one match. Commit DDL, postconditions and version history in one database transaction. Fail on lookup or stamp errors; expose per-database status. Test empty results, missing predecessor, failed DDL, failed stamp and retry after interruption.

### GST-04 | Medium | InvoiceNow | Submission status does not distinguish late evidence

**Verified · helper.** apps/peppol/services/coverage_service.py:185–247,446–457. Evidence dated 1 Feb against a 31 Jan deadline returned SUBMITTED. Either a timestamp or a reference suffices. The automatic write copies a submission ID but does not set submitted_at in its defaults. Existing nonempty references now survive rebuilding.

**Impact:** SUBMITTED alone cannot answer whether an in-scope document reached IRAS on time. A delivery event, operator assertion and IRAS receipt are different evidence. The result is not proof of a late statutory filing.

**Fix and acceptance:** Separate declared, delivered, acknowledged, late and timing-unknown dimensions. Retain source, timestamp and receipt; preserve superseded evidence. Test timestamp-only, reference-only, late receipt and rebuild with a newer transmission. Reconcile exclusions and never-attempted documents independently.

### API-01 | Medium | InvoiceNow | Declaration channels disagree with the database

**Verified · source and installed constraint.** apps/peppol/services/coverage_service.py:400–434 accepts OTHER alongside PEPPOL and NON_PEPPOL. PostgreSQL’s channel check at apps/backend/database_schema.sql:12468–12481 permits only the latter two. apps/peppol/views.py:374–399 handles CoverageError. Invalid dates, nonfinite amounts and period membership now have explicit service checks.

**Reasoned impact:** An otherwise valid OTHER declaration cannot be stored under the reviewed DDL. Its final HTTP status was not tested. A pre-insert duplicate lookup also does not remove the need to handle concurrent unique conflicts.

**Fix and acceptance:** Use one supported vocabulary, reject unsupported values before writing and translate duplicate-key outcomes deterministically. Align precision and string limits with the DDL. Exercise all channels, concurrent duplicate submissions, a boundary date and malformed amounts through the API against PostgreSQL.

### MFA-01 | Medium | MFA | Login and step-up handle clock drift differently

**Verified · source comparison.** apps/core/services/mfa_service.py:301–346,435–505,921,957–1030. Login delegates to the shared replay decision. Step-up performs a direct counter comparison before recording success. Its description promises identical behavior. P253 added skipped_window_start; the step-up decision does not consult the same helper.

**Reasoned impact:** A legitimate user with an out-of-sync authenticator may need to wait during a time-sensitive operation even if the login journey can accommodate the same drift. No real account, factor or session was modified. This is an availability and consistency finding only.

**Fix and acceptance:** Specify one clock and replay policy, use the same reviewed decision across ceremonies and retain the atomic consumption check. With synthetic users and a controlled clock, compare ordinary use, drift, clock recovery, concurrent confirmations and recovery after lost-device replacement. Verify user-facing retry guidance and audit outcomes. No live MFA result is claimed.

### PERF-01 | Medium | Performance | Return computation repeats database work per document

**Verified · source.** apps/peppol/services/coverage_service.py:134–152,179–248 selects contacts but visits lines and their tax-code relations for zero-tax documents. It collects successful transmissions across the organisation, then performs an existing-row read and update_or_create for each document. This now runs in the return compute transaction.

**Reasoned impact:** Large histories can lengthen close-of-period transactions and raise memory and retry costs. No production latency measurements were made.

**Fix and acceptance:** Restrict transmissions to relevant document IDs, select the latest deterministically, prefetch line tax codes in bounded batches and retain evidence-preserving writes. Compare query counts, peak memory, lock duration and results for 0, 100 and 10,000 documents. Include interrupted computation and two concurrent recomputations.

### DOC-01 | Low | Documentation | Schema comments describe the wrong deadline

**Verified · source.** apps/backend/database_schema.sql:12507–12511 describes the document due date as part of the IRAS rule. The P257 service describes a different post-filing rule. The nullable-date helper also documents an issue-date fallback but returns the filing due date.

**Impact and fix:** Operators can implement conflicting reconciliation reports. Correct comments on existing as well as fresh databases, distinguish provisional dates and link to the IRAS rule. Check operator examples and the database column description against one approved fixture.

## Database schema

**Architecture:** The project treats apps/backend/database_schema.sql as authoritative, not a chain of Django-generated migrations. PostgreSQL schemas separate core, chart of accounts, GST, journal, invoicing, banking and audit. Application services combine model writes with database checks, triggers and explicit routines. A fresh Docker bootstrap and a retained data volume are different delivery paths.

**History reviewed:** fcc551e7 added coverage (1.2.85); 30151273 added session history (1.2.86); 63732e56 updated status prose; cff58f38 introduced the TOTP state column (1.2.87). 3d94c228 added settlement constraints without a new version. ece7fdeb and f9053dc8 tightened extraction boundaries. The latter changes reduce accidental inclusion of neighboring SQL but do not deliver an omitted transition.

**Fresh-load experiment:** Disposable PostgreSQL 17.12 cluster, local socket, distinct empty databases. Sent schema text as a simple query after excluding psql’s error-mode command and two optional password blocks. This exercises PostgreSQL DDL, not psql autocommit semantics. Ordinary non-system tables / policy rows / composite settlement keys / highest seeded version:

- e9150b34 · before the remediation group: 60 / 157 / 0 / 1.2.87.
- 3d94c228 · P258: 60 / 157 / 3 / 1.2.87.
- 96f339a3 · reviewed HEAD: 60 / 157 / 3 / 1.2.87.

**Upgrade experiment:** Loaded 2e5a634a (P245). Replayed the SQL bounded by the current P249 and P251 installer markers, the P249 append_event replacement and the P253 column and seed statements. Used the current file checksum for the P253 seed. All replayed blocks completed. The fresh and upgraded versions of audit.append_event matched by pg_get_functiondef, one routine apiece. The single-evidence check existed on both. Only the fresh database had the payment, bank transaction and journal composite references. This was SQL replay on empty fixtures, not a populated-volume restore or execution of the Python orchestrators.

**Counting discipline:** The project’s tests/check_docker_health.py:62–102 counts information_schema.tables in seven named schemas. That produced 48 on both sides, not the 60 ordinary tables across all non-system schemas. There were 157 policy records. Neither count compares definitions. chk_igds_evidence was not validated on either side, consistent with the intentional NOT VALID declaration at database_schema.sql:11079–11100. Check historical records before claiming complete validation; this is not proof of a bad record.

**Required rollout evidence:** Back up and restore a representative anonymised prior database, compare normalized constraints, routines, indexes, triggers and column defaults against fresh installation. Include interrupted upgrade and retry. Prove unchanged ledger balances, historical filed snapshots, invoice coverage, and payment links. Record restore duration and rollback decision before promotion. No broad no-regression claim is supported.

## GST returns

**Lifecycle:** Source traces F5 compute and coverage materialisation, review reset, filing declaration and local receipt, F7 correction, F8 final-return handling, allocation and cash reconciliation. See apps/gst/services/return_service.py:1556–1585,2450–2500,2728–2735,2811–2821,3357,4228,4544,4698. Distinguish the return’s calculated amount, the operator’s declared filing, IRAS acknowledgment, invoice submission evidence and bank movement. One record cannot substitute for the other four.

**Verified positive change:** The five-year helper at lines 698–714 returned 31 Dec 2028 for 31 Dec 2023, and 28 Feb 2029 for 29 Feb 2024. Both correction routes call it. This closes the elapsed-days defect at helper level. The leap-day result is implementation behavior, not an independent legal ruling. Check inclusive cutoffs and actual submission timestamps in integration.

**Regulatory baseline:** IRAS distinguishes zero-rated Box 2 from exempt Box 3. InvoiceNow generally covers reportable sales and purchases with explicit exclusions, including reverse-charge transactions and specified exempt financial services. Purchase timing can require a documented posting-date policy. The builder selects by issue date and six source types. That selection is not an independent completeness test for aggregated receipts, exclusions, purchase posting or adjustments. Determine the organisation’s mandate and registration cohort first. New voluntary applications from 1 Apr 2026 are in scope subject to exclusions; do not apply the same conclusion to every taxpayer.

**Unverified controls:** Confirm F5 concession versus F7 using the aggregate S$3,000 net GST limit and the 5% per-period other-box condition, applicable exclusions and zero-supply denominator. Compare approved IGDS and ordinary filers separately; API_CLI_Usage_Guide.md:5709–5711 distinguishes them. Test partial exemption, reverse charge, FX rounding, credit notes, final assets, negative adjustments, period locking and F8 deregistration. No real myTax receipt, accredited access-point test or regulator reconciliation was obtained.

**Primary references consulted:**

- [IRAS · GST InvoiceNow requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement)
- [IRAS · Correcting GST return errors](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7))
- [IRAS · GST F5 filing help](https://mytax.iras.gov.sg/ESVWeb/default.aspx?target=GSTF5OnlineHelp)

## MFA review

**Functional boundaries:** The source separates enrollment, login, per-operation re-verification and recovery. The latter two should be tested as distinct user journeys. P253 stores clock-recovery state. Login and step-up use different acceptance decisions (MFA-01). The presence of the column on fresh and upgraded installations does not prove equivalent user behavior.

**Positive source change:** apps/core/services/auth_service.py:1077–1110 now forwards the critical audit flag and propagates critical emission failures. The preceding docstring still describes blanket logging. Verify that a failed critical write leaves the operation and the audit trail consistent in one transaction. Do not infer runtime rollback from an exception branch.

**Acceptance evidence needed:** In a disposable tenant, record successful enrollment, normal sign-in, authorized step-up for a test operation, recovery and factor replacement. Confirm accessible prompts, retry guidance, support handoff and matching audit events. Test time boundaries using a controlled clock in CI. No shared-account MFA changes, live recovery, authentication bypass checks or credential testing were performed.

## Prior audits

**Disposition: none of the seven reports is fully closed.** This is a thematic reconciliation of docs/Independent_Code_Review_Audit_Report_2026-12-19_1.md through _7.md at the audited revision. Report numbers qualify IDs because several reports reuse them. Source addressed means there is a corresponding code change, not a demonstrated production fix. Unverified historical security or operational claims are neither reproduced nor cleared. Informational observations are not counted as defects.

**Round 1 · LSG19 — Partial.** H03 compute wiring is present, but access-point onboarding and complete coverage remain unproven. H06 lacks accredited evidence. M01 status and credit-note changes are visible; M02 improved parsing still has API-01; M03 propagation is addressed in source; M04 remains partial (GST-01). M05 operator attestations and M07 deployment portability are not closed by this run. C01, H02, H04–05 and M06 require independent operational sign-off.

**Round 2 · LSG19 — Partial.** H03–06 map to GST-02, compute wiring, GST-03 and GST-01. M01–05: period and finite checks improved, receipt semantics remain partial, fresh composite keys landed but upgrades differ, correction invariants were not exercised, and manual reference preservation is visible. M06 policy remains conditional at return_service.py:1752. M07 has a shared race fallback at 671 and 4515; concurrent behavior untested. M08 remains open. L01–03 documentation, evidence and MFA remain partial. C01 and H01–02 were not reassessed. I01–03 are evidence boundaries, not clearance.

**Round 3 · LSG20 — Partial.** H02 is wired; H04 and M04 remain partial. H05 availability remains MFA-01. H06 local filing is not external submission. M01 and M03 source addressed, M02 partial, M05–08 operator, restore, retention and bundle evidence outstanding. L01 repeated drift untested; L02 historical ledger posture not treated as a new defect; L03 build comparison updated below. C01–02, H01 and H03 are not independently cleared. I01–03 project claims are not substitute test results.

**Round 4 · Named findings — Partial.** GST-01 remains open through GST-02 here; GST-02 wiring improved but completeness remains unproven. GST-03 evidence remains partial, GST-04 changed failure mode, FIN-01 remains partial. FIN-02 source addressed: apps/reporting/services/dashboard_service.py:223–275,430–452 includes overdue items and credit-note populations. GST-05 improved with residual API-01. MFA-01 remains. DOC-01 has clarifying IGDS text in the API guide; full documentation consistency was not established.

**Round 5 · LSG21 — Partial.** H01 UUID handling and return binding changed in apps/gst/views.py:555–606; HTTP rerun pending. H02/H04 partial; H06 requires external receipts. M02/M04 addressed in source, M03 partial, M05–08 remain operational or restore evidence gaps. L01 not run, L02 needs a continuing catalog guard, L03 now has a matching application tree but not image attestation. C01–02, H03, H05 and M01 were not independently cleared. I01–03 do not establish rollout safety.

**Round 6 · LSG22 — Partial.** H01/H02 source addressed. H03 remains unproved: apps/peppol/views.py:176–224 updates provider and operating preferences, not a demonstrated end-to-end provider provisioning flow. M01/M08 source addressed; M02, M04, M05 partial; M06 has a fallback change, pending concurrency proof. M07 test-role evidence outstanding. L01 build comparison updated, L02 policy conditional, L04 assurance should be qualified, L05 not exhaustively reviewed. H04, M03 and L03 were not independently retested.

**Round 7 · C1–L1 — Partial.** C1 remains open at the runner/transaction boundary (DB-02). H1 routine parity was observed on replay, but its automatic proof is defective. H2 corrected in isolated date tests. H3 remains open; H4 wiring improved but scope, classification and evidence remain incomplete. H5 partial. M1 partial, M2 source change with upgrade gap, M3 race path changed but concurrency untested, M4 source addressed, M5 open. L1 remains partial. See DB-01 for a separate upgrade discrepancy.

**Change attribution:** 7965c794 (P256) and 0972396a (P257) account for several source changes since e9150b34. 3d94c228, ece7fdeb and f9053dc8 address upgrade machinery. Project test names include test_link_cash_http_p256.py, test_supply_type_p257.py, test_f7_calendar_and_race_p257.py and test_migration_runner_assurance_p258.py. Their presence and commit messages are not execution evidence.

## E2E testing

**Executed · public smoke only.** On 19 Dec 2026, https://ledgersg.jesspete.shop/ returned HTTP 307. Following the redirect returned HTTP 200 at /dashboard/. Chromium then rendered the sign-in screen at /login/?redirect=%2Fdashboard%2F with email, password and passkey options. This was not an authenticated dashboard pass. https://ledgersg-api.jesspete.shop/health/ returned HTTP 200, healthy, database connected, version 1.0.0 and build 82f5c378. No public records were created, no filing was sent and no user credentials were submitted.

**Deployment interpretation:** docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/run_z_sandbox_tests.sh, docker/env_settings_explained.md and docker/z_sandbox_last_refresh_summary.md describe a Compose sandbox with distinct Cloudflare Tunnel web and API hostnames. The runner waits for database, API and web readiness. The refresh notes identify a P262 rebuild. A rebuild cannot demonstrate retained-volume upgrade parity. The reported SHA differs from HEAD, but git diff across apps/ was empty between those commits. Runtime image identity, configuration and the tunnel route were not independently attested.

**Planned authorized journeys · not executed:** Use a disposable organisation, separate preparer and reviewer, sandbox destinations only, no live regulator or bank transmission. Record revision, nonpersonal fixture IDs, timestamps, expected and observed amounts. Abort on build mismatch, shared-record mutation risk or an unexpected external destination. Restore the fixture snapshot and verify balances and audit continuity afterward.

- **J1 · Onboarding:** Sign in normally, select the test organisation, check dashboard totals against an empty ledger and confirm the intended accounting period. Verify reload and logout. Test MFA separately on a dedicated user, never the shared owner.
- **J2 · F5 arithmetic:** Post S$1,000 standard sales, a S$100 standard sales credit, S$200 zero-rated exports and S$400 fully claimable domestic purchases at 9%. With no other adjustments expect Boxes 1/2/3/4/5 = 900/200/0/1,100/400 and Boxes 6/7/8 = 81/36/45. Reconcile each to the journal and coverage lines before review.
- **J3 · Coverage:** Add manual and automatic invoices, a qualifying exclusion and a non-Peppol purchase. Recompute twice, compare source identities, submit a sandbox acknowledgment before and after the cutoff, then record early filing. Confirm immutable evidence, correct deadlines and no silent omission or double counting.
- **J4 · Settlement:** Match −45 to the S$45 payable. Expect reconciled 45 and shortfall zero. Repeat with −20, expect 25 outstanding. Verify a refund has the opposite sign and reversal restores the prior balance. Compare bank, journal and allocation totals.
- **J5 · Corrections:** Use an isolated previously filed period. Compare eligible next-F5 adjustment, F7 anniversary boundary and deregistration F8. Confirm original receipt preservation and no duplicate entry after retry. Test both IGDS profiles.
- **J6 · Recovery:** Simulate interrupted compute and a transient sandbox provider outage in staging. Confirm no stale green status, retry does not duplicate evidence, and an operator can identify outstanding work. Restore the pre-upgrade copy and compare balances and catalog definitions.

## Verification

**Method:** Targeted review, not a line-by-line examination of the entire repository. Consulted AGENTS.md, CLAUDE.md, README.md, Project_Architecture_Document.md, docs/DEPLOYMENT.md, API_CLI_Usage_Guide.md, the five sandbox references and seven previous reports by topic. Used the skills catalog’s code-review-and-audit and webapp-testing-journey structures for source tracing, scenario definition and evidence separation. Repository instructions and prior results were not treated as independent observations.

**Verified:** Git history and application-tree comparison; three fresh PostgreSQL snapshots plus one 1.2.84 SQL upgrade replay; installed constraint and tax-code inspection; routine parity and failed installer lookup; isolated Python helper results and the signed settlement calculation; public browser landing and health GET. The calculations used the checked-out Python bodies with synthetic objects and Decimal values, not a Django database-backed request. PostgreSQL test tools and browser dependencies were isolated outside the checkout.

**Not run:** The full LedgerSG test, lint, type and build gates, Django integration suite, populated backup restore, authenticated public E2E, concurrency/load benchmarks, privacy retention drill and accredited IRAS integration. Python 3.11 could not parse the backend’s newer multiline f-string syntax. Docker and native psql were unavailable. No vulnerability discovery, exploit verification, live authentication testing or independent security certification was performed. No assertion is made that the prior operational findings are fixed.

**Release order:** Database owner first delivers a versioned, transactional upgrade and a catalog diff. Accounting owner verifies direction-aware cash and GST category fixtures. Tax operations confirms mandate, deadline provenance, approvals and external receipts. Application QA then runs the staged journeys with production-equivalent role configuration and a restored volume. Record build identity and attach redacted outcomes before reconsidering release.

**Failure review:** Malformed channels can fail storage; duplicate declarations and concurrent recomputes need conflict tests; empty coverage must not imply completeness; historical transmissions can make computation expensive; an interrupted upgrade may leave a misleading stamp. Network health establishes reachability only. Confirm rollback, bounded retries and reconciliation before rollout.
