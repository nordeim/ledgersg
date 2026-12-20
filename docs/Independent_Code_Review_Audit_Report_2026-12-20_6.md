# LedgerSG audit report

Independent code review · 20 December 2026 · [103ac8bf](https://github.com/nordeim/ledgersg/tree/103ac8bff2cdccb0c7d79264fef4da8521701369) · PostgreSQL schema 1.2.89

## Overview

**Release decision: Hold automated GST filing and InvoiceNow compliance sign-off.** The fresh database and the last two empty upgrades agree on the objects compared. That does not establish that valid business data can pass through them. PostgreSQL rejected the shape produced for an out-of-scope invoice, and the coverage helper chose the previous day for an early-morning Singapore filing. Neither test involved submitting a return.

**13 findings: 5 high, 7 medium, 1 low.** These are distinct functional and data-quality issues in the reviewed scope, not a count of every historical allegation. No critical finding was established in that scope. This is not security clearance, an accounting certification or a legal opinion. Keep a separately reconciled transaction register until period selection, eligibility, deadlines and completeness are validated.

**Evidence convention.** Verified means observed in an executed check or directly in the named source; Reasoned identifies an inferred consequence, not a reproduced production incident. Unverified means no independent closure evidence. Locations below are relative to `apps/backend` unless prefixed otherwise. Coverage means `apps/peppol/services/coverage_service.py`; Returns means `apps/gst/services/return_service.py`; SQL means `database_schema.sql`.

## Findings

### H01 | High | GST returns | Out-of-scope invoices can block filing

**Verified components; reasoned end-to-end impact.** Coverage:177–204, 342–365; SQL:12742–12745; Returns:1565–1585, 2619–2640. A zero-tax OS line yielded OUT_OF_SCOPE. The automatic insert supplies no exclusion reason. A new row with this shape failed the copied PostgreSQL check `ck_coverage_exclusion_has_reason` (23514). Both return paths rebuild and rethrow. Existing rows with a reason are a different case.

**Fix and acceptance.** Preserve the check. Map supported excluded codes to reviewed reasons and route ambiguous classifications to review before computation. On a disposable tenant compute, recompute and file a mixed population of OS, OP, exempt and ordinary invoices. Assert one justified exclusion per excluded document, unchanged F5 amounts and no partial write on invalid evidence.

### H02 | High | InvoiceNow | Coverage can fall in the wrong quarter

**Verified source; reasoned impact.** Coverage:229–254, 410–416, 473–479, 542–548. Builder and completeness queries prefer tax point over issue date. A supply with payment on 31 March, tax point 31 March and invoice issued 2 April is selected for Q1, not Q2. Agreement between these queries can conceal the error. IRAS uses issuance for invoiced supplies, not necessarily the F5 time of supply.

**Fix and acceptance.** Separate InvoiceNow transaction date from F5 tax point. Persist the permitted basis for purchases. Reconcile adjacent periods independently; assert the example appears once in Q2 coverage without moving F5 recognition. Include credit notes, a missing tax point, and non-invoiced postings.

### H03 | High | GST returns | Manual deadlines stay stale after filing

**Verified source and trigger; reasoned user impact.** Coverage:309–324, 711, 828–838, 875–883; SQL:12752–12779. Before filing, the manual row stores the due date. Rebuild skips manual evidence and its database guard rejected a deadline update. A return due 30 April but filed 10 April can still show a manual row pending on 11 April. Manual rows also sit outside the stale-content check.

**Fix and acceptance.** Derive the effective deadline on every read from the return, keeping the declaration immutable. Provide a linked superseding declaration with reason, author and effective time rather than editing the original. Test early, on-time and late filings plus a correction; report one effective row while retaining both versions.

### H04 | High | Web app | Incomplete coverage can show an all-clear

**Verified source; reasoned rendering.** `apps/peppol/views.py:381–410` sets missing, extra and stale counts and `activation.ledger_stale`. `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:212–253` decides success using only never-submitted plus declared. With zero in both and one missing source it can show the green evidence message. That statement concerns existing rows, not completeness.

**Fix and acceptance.** Require a known complete ledger before positive status. Show missing, extra and stale counts, distinguish empty from unknown, and offer a reconciliation action. Component-test each count alone, absent fields, all-declared, and a reconciled empty period.

### H05 | High | InvoiceNow | Coverage lacks an applicability decision

**Verified source scope; reasoned compliance risk.** Coverage:52–57, 240–254, 865–901. The reviewed selector filters period, organisation, type and status. It does not establish the entity’s phased start or filter reverse-charge transactions there. The overdue predicate does not know the registration cohort. Access-point configuration is not a mandate. Upstream restrictions were not proven absent across all producers.

**Fix and acceptance.** Establish a tax-owner-approved effective-dated eligibility decision, including exclusions, before calculating gaps. Return unknown rather than overdue when inputs are absent. Exercise before/after mandate, excluded businesses, reverse charge, ordinary purchases and qualifying exports. Keep voluntary monitoring separate from statutory exceptions.

### M01 | Medium | Database | Reversal does not freeze link attribution

**Verified in PostgreSQL.** SQL:12845–12884. The unchanged-status comparison removes attribution fields, and the link predicates allow unchanged identifiers. After a payment link and POSTED → REVERSED, a change to linked_by and linked_at affected one row on the isolated table. Repointing the original payment, changing the amount and deleting the row were refused. This is a database invariant result, not evidence of a public write path.

**Fix and acceptance.** Freeze attribution after initial attachment and make reversed rows terminal. If amendments are required, record an append-only event. Test timestamp-only and author-only changes, first attachment after reversal, combined status and amount changes and permitted first links against fresh and upgraded databases.

### M02 | Medium | Settlement | Journal links can overstate reconciled cash

**Verified source; reasoned impact.** Returns:4698–4739, 4953–4973. The journal path checks identity and reversal but adds the allocated amount without measuring a matching cash leg there. A S$500 allocation linked to a non-reversed journal with only S$50 of eligible cash could contribute S$500. Bank and payment paths have separate evidence checks.

**Fix and acceptance.** Separate asserted journals from measured cash until direction, eligible account, currency and amount are verified. Test no cash line, partial, reversed, multi-line and foreign-currency journals. Require S$450 outstanding in the example, or reject the link.

### M03 | Medium | GST returns | Filing date can shift by one day

**Verified isolated calculation.** Returns:2498 sets an aware current timestamp; `config/settings/base.py:288–292` uses Singapore and timezone support. Coverage:94–99 calls date directly. For 9 April 2026 16:30 UTC, due 30 April, the helper returned 9 April rather than the Singapore civil date 10 April. That can mark a filing-day item late.

**Fix and acceptance.** Convert to the statutory Singapore date before comparing with the due date. Check 15:59:59 and 16:00:00 UTC, year rollover, null filed time and late filing in both request and background execution.

### M04 | Medium | InvoiceNow | Missing tax evidence defaults to zero-rated

**Verified isolated calculation.** Coverage:153–214. With zero GST, no lines returned ZERO_RATED. ZR alone returned ZERO_RATED, ES alone EXEMPT, OS alone OUT_OF_SCOPE, and OS plus ZR returned ZERO_RATED. The fallback and priority rule obscure differences between actual exports, missing evidence and mixed transactions.

**Fix and acceptance.** Preserve line classifications and amounts. Flag unknown and mixed evidence for reconciliation unless a documented aggregation rule applies. Verify totals separately for each category and ensure a missing code never creates proof of zero rating.

### M05 | Medium | InvoiceNow | Submission status hides late evidence

**Verified isolated calculation.** Coverage:865–883, 912–956. With deadline 1 April and a 9 April timestamp, no reference produced DECLARED and a reference produced SUBMITTED. The status does not distinguish late evidence; automatic defaults at 342–365 also omit submitted_at. Submission presence must not be read as timeliness.

**Fix and acceptance.** Retain the evidence state and add an independent on-time, late or unknown assessment. Persist authoritative transmission time with its reference. Test timestamps around local midnight, missing timestamps, late acknowledgements and resubmission.

### M06 | Medium | Database | Migration checks can overstate assurance

**Verified source.** `scripts/apply_p265_rung.py:118–127,163–190` checks a function text marker, not its trigger binding. `scripts/apply_p264_rung.py:147–165` counts constraint names without binding that count to the target relation. `docker/run_z_sandbox_tests.sh:189–203` deliberately relabels fresh-boot as manual in both mirror databases. This fixture cannot independently prove an upgrade occurred.

**Fix and acceptance.** Separate fixture metadata from deployment history. Check relation identity, validated definitions, trigger binding and enabled state, and compare a normalized manifest before stamping. A partially restored test catalog must fail verification without changing history. Keep fresh and genuinely upgraded CI jobs distinct.

### M07 | Medium | Performance | Coverage rebuilds scale with the full period

**Verified source; latency unmeasured.** Coverage:254–305, 342–366, 558–599. Prefetching and period-scoped logs improve reads, but IDs, attempts, transmission objects and existing rows are materialized. Each non-manual document still gets an update-or-create inside the return operation. A large period or concurrent retry can prolong the filing transaction. This is not a measured outage.

**Fix and acceptance.** Measure query count, memory, lock duration and p95 at 100, 1,000 and 10,000 documents. Batch reads and changed writes under a consistent snapshot. Verify retry idempotence, manual ownership, rollback and equal box totals before changing transaction boundaries.

### L01 | Low | Web app | Dashboard rejects the unavailable status

**Verified contract mismatch; runtime impact unverified.** `apps/reporting/services/dashboard_service.py:187–210` labels rolling sales non-statutory and emits UNAVAILABLE on failure. `apps/web/src/shared/schemas/dashboard.ts:10,46` accepts only SAFE, WARNING, CRITICAL and EXCEEDED. A consumer using this schema cannot parse that fallback. Not every consumer was traced.

**Fix and acceptance.** Extend the shared status vocabulary and present an unavailable state without synthesizing zero sales or a safe assessment. Contract-test the failure payload through the actual dashboard consumer and distinguish rolling sales from a registration decision.

## Database schema

**Plan and method.** Pin source, compare recent SQL edits, install the canonical schema, replay recent upgrade SQL independently, compare object definitions and challenge business constraints. No LedgerSG source, deployed schema or financial records were modified.

**Change history.** P259 ece7fdeb and P260 f9053dc8 address extraction boundaries. P263 25c7dc7f changed two lines each way in the canonical file; P264 72bc0742 added 134 and removed six, including provenance, coverage checks and bank identity indexes. P265 d3f75a3d added 111 and removed three, replacing the allocation function. The net comparison from the parent of P263 to HEAD was 245 insertions and nine deletions. Later application changes through P273 did not advance the canonical file.

**Fresh load — Verified.** PostgreSQL 17.12, local Unix socket, empty database. The SQL was sent as one driver query, omitting the psql error directive and two optional password blocks at lines 69 and 5081–5086. Seven history entries 1.2.83 to 1.2.89 reported fresh-boot. The three allocation composite references for bank, payment and journal were present and validated. This does not exercise psql autocommit, application roles or optional provisioning.

**Upgrade — Verified, limited to empty data.** In a second database load the canonical SQL from 25c7dc7f (maximum history 1.2.87). Execute the literal DDL and postcondition from each P264 and P265 script twice. Both passes yielded 1/2/1/2 and 1. Compare ordered definitions with the fresh database: 25 constraints across settlement allocation and InvoiceNow coverage, six bank transaction indexes, six non-internal triggers across those two tables and both guard function bodies matched. This was not a run of the Python orchestration, its preflights, both-target coordination or stamper. An empty retry cannot prove populated idempotence.

**Behavior — Verified with isolation.** Temporary tables copied defaults and checks with the installed guard functions attached. A valid allocation and first link succeeded. Repointing, amount edits and deletion raised P0001. Reversal succeeded. Adding a second kind of evidence failed the single-evidence check. A manual zero-rated row inserted; subsequent deadline edit and deletion raised P0001. See H01 and M01 for counterexamples. Temporary tables did not replicate foreign keys, all production triggers, grants or application transactions.

**Required upgrade rehearsal.** Use disposable copies of pre-P243, pre-P258 and populated 1.2.87 databases. Include a legacy manual declaration, orphaned source, duplicate bank identifiers, prior exclusion without a reason, reversed and active links. Run the real ordered scripts on both targets. Confirm an invalid population stops before stamp, reconcile rather than discard rows, interrupt between targets and retry. Compare constraints, indexes, functions, trigger bindings, history, row counts and monetary aggregates with an independent fresh install. Restore a backup and verify totals before rollout. No blanket no-regression conclusion is supported.

## GST and InvoiceNow

**Architecture.** The documented Next.js web client consumes a Django REST API backed by hand-written PostgreSQL and Redis. In the reviewed flow, return computation and filing both rebuild the coverage projection. Source invoices, transmission attempts, declarations and settlement evidence have different ownership. The projection can therefore stop the return transaction even when tax amounts are correct. Neither a saved F5 nor a transport attempt alone demonstrates regulatory acceptance.

**IRAS cross-check.** The [IRAS GST InvoiceNow requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement) was retrieved for this review. It describes phased applicability, including voluntary applications from 1 April 2026, exclusions including reverse charge, issuance for invoiced supplies, issuance or accounting posting for invoiced purchases, and the earlier of filing and the relevant filing due date. It also states at least five years of record keeping. This guidance concerns InvoiceNow; do not substitute it for F5 recognition rules.

**F5, F7 and F8.** Source check: Returns:698–714, 2088–2118, 2878–2886 and 2965–2970 combine a calendar anniversary helper, request lifetime and recheck at F7 filing. A request can display a later due date than the correction horizon; display the earlier operative limit. Test leap-day anniversaries, expiry, extension and exceptional cases against [IRAS F7 guidance](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)) with a tax owner. F5 box reconciliation, amended amounts, F8 final-return adjustments and actual filing were not independently certified.

**Retention.** SQL:9625–9629 and 12501–12505 contain cascade references, while mutation guards can refuse deletes. Cascade syntax alone proves neither loss nor compliant retention. Demonstrate archival, legal holds, restore and readable historical evidence before approving deletion policy. Do not exercise deletion on the shared mirror.

## MFA review

**Source-level functional result.** `apps/core/services/mfa_service.py:301,926,1036` shows login and step-up consulting the same replay decision helper. This addresses the earlier divergence in code. No clock-controlled MFA suite ran, and ordinary demo sign-in is not proof of MFA enforcement, recovery or the lifecycle outcome of pending challenges.

**Release evidence needed.** On a dedicated test tenant use the supported enrollment, sign-in, step-up, recovery and deactivation journeys. Verify expected success, cancellation and expired-state messaging against product requirements with a controlled clock. Require an explicit product decision for state changes during an unfinished sign-in and a regression test for that rule. Do not enroll or modify the shared account. Historical security assertions remain unverified; this review does not conduct vulnerability discovery or session testing.

## Previous audits

**Interpretation.** IDs are local to each dated file, especially the two different LSG23 lists. Source means the cited implementation changed, not that a production deployment passed. Partial means a residual or a missing runtime test. Unverified is not a dismissal. The crosswalk groups shared causes; security-specific assertions were not retested.

### 19 December · 11

[Report 11](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-19_11.md) — DB-01/02 partial: P243 extraction and baseline census now appear in `scripts/apply_p243_rung.py:83–189`; old populated chain unrun, M06. FIN-01 source: bank payments use debit magnitude in Returns:4890–4945. FIN-02 source: savepoint at 4537 precedes the catch at 4558; concurrent retries unrun. GST-01 partial H03/M03. GST-02 addressed for isolated ZR, M04 residual. GST-03 timestamp alone now DECLARED, M05 residual. GST-04 filing cutoff addressed in P267 source. MFA-01 source aligned. OPS-01 serializer now accepts AP fields at `apps/peppol/serializers.py:8–59`; persistence untested. DOC-01 unverified.

### 19 December · 12

[Report 12](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-19_12.md) — C01/H01 unverified. C02 partial M06. H02 partial H02/H03/M03. H03 isolated classifications improved but H01/M04 remain. H04 serializer addressed, live setup unverified. H05 timestamp status addressed; M05 remains. M01 UUID parsing now explicit in `apps/peppol/views.py:473–500`. M02 open H05. M03 partial: P268–270 add extra and stale counts; H04/M07 remain. M04 partial M02. M05/06 partial: rolling basis labeled and fallback changed, L01. L01 MFA source aligned; L02 documentation unverified; L03 active filter present in `apps/core/views/organisations.py:104–111`.

### 19 December · 13

[Report 13](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-19_13.md) — C01/H01 and M04–06 unverified. H02 active filter present. H03 partial H03/M03. H04 partial H04. H05 link path present, live mutation not attempted. M01 partial M02. M02 turnover arithmetic not independently reconciled. M03 date and category validation at Coverage:703–785, classification residual M04. L01 refreshed build comparison below. L02 shared policy source present, publication unverified. L03/I01 historical controls and environment notes are not current closure evidence.

### 19 December · 14

[Report 14](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-19_14.md) — C01/C02/H04/M02 unverified. H01 response now includes reconciliation fields at `apps/gst/views.py:732–741`. H02 ZR control passed, H01/M04 residual. H03 partial: serializer and rebuild present, manual dates unresolved. M01 savepoint present. M03 return parsing present; request-level errors untested. M04 partial M01/M02. M05 source aligned. M06 fresh composite keys verified, historical runner unproven. L01 active filter present. L02 web warnings not rerun.

### 19 December · 15

[Report 15](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-19_15.md) — DB-01 fresh and 1.2.87 baseline comparisons positive, pre-P258 path unverified. DB-02 partial M06. GST-01 magnitude normalized at source. GST-02 automatic rebuild present, H03 residual. GST-03 ZR control passed. GST-04 open M05. API-01 channel vocabulary restricted to PEPPOL and NON_PEPPOL at Coverage:754–764 and SQL:12507–12509. MFA-01 source aligned. PERF-01 partial M07. DOC-01 comment consistency not certified.

### 20 December · 1

[Report 1](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-20_1.md) — GST-01 → H01, GST-02 → H03, UI-01 → H04, FIN-01 → M02, DB-01 → M01, GST-03 → M03, GST-04 → H05, OPS-01 → M07 and UI-02 → L01 remain actionable. FIN-02 partial: a non-statutory rolling indicator is now labeled, not a registration determination.

### 20 December · 2

[Report 2](https://github.com/nordeim/ledgersg/blob/103ac8bf/docs/Independent_Code_Review_Audit_Report_2026-12-20_2.md) — H01 → H02; H02/H03 → H05; H04 → M03; H06 → H03. H05 and M02 unverified. M01 → M01; M03 → M04; M04 → M06. M05 retention unresolved, not proven data loss. M06 adjustment workflow and M07 branch settings unverified. M08 `apps/backend/pyproject.toml:5,24–27` pins Django 6.0.11 and notes an upgrade constraint; no resolver run. L01/L02 public description and runbook counts unverified. Do not infer closure from application version alone.

## Live E2E

**Topology — documented, not independently inspected.** The Docker materials describe PostgreSQL 17, Redis, web on 3000 and API on 8000, with separate Cloudflare Tunnel hostnames. The runner provisions test state; it was read selectively, not executed against shared services. Public responses cannot establish image digests, database history, tunnel configuration or production equivalence.

**Verified public smoke.** GET [web root](https://ledgersg.jesspete.shop/) gave 307 toward the dashboard; following redirects yielded HTTP 200. Chromium reached the login form. Ordinary demo sign-in returned 200 and displayed Command Center. The first Reports click remained on the dashboard at the observation point; no defect inferred. A second browser journey navigated directly to the Reports route, rendered Trial Balance, Profit & Loss, Balance Sheet, GST F5 and Aged AR / AP tabs, then selected GST F5. The 2026 returns heading and one Coverage control appeared. No claim is made about the dialog contents or amounts.

**Verified service identity.** GET [API health](https://ledgersg-api.jesspete.shop/health/) returned 200, healthy, database connected, version 1.0.0, build 2e803f7e. The committed apps diff between that revision and 103ac8bf contains only `apps/web/src/providers/__tests__/auth-provider-completion.test.tsx`. Deployment and report files also changed outside apps. The build value is self-reported, not an attestation.

**Remaining E2E plan.** On an isolated, restorable tenant compare a standard S$100 plus S$9 tax sale, zero-rated export, exempt and excluded supply, credit note, purchase and partial settlement with an independent ledger. Recompute twice, reconcile each box and each coverage count, then test a simulated early filing and correction. Inject a failed transport in a test fixture, retry and assert one evidence record. No real IRAS submission, settings edit, bank posting or MFA change belongs on the public demo.

## Verification

**Scope and method.** The checkout was cloned from [nordeim/ledgersg](https://github.com/nordeim/ledgersg). Targeted sections and searches covered AGENTS.md, CLAUDE.md, README.md, Project_Architecture_Document.md, docs/DEPLOYMENT.md, API_CLI_Usage_Guide.md, docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/run_z_sandbox_tests.sh, docker/env_settings_explained.md, docker/z_sandbox_last_refresh_summary.md and the seven linked prior reports. The skills catalog and code-review-and-audit and evidence-driven-testing references informed severity grouping and separation of runtime evidence from source inspection. This was a targeted review, not a line-by-line reading of the entire corpus or a full test-suite audit.

**Execution ledger.** Verified Git revision and history, public HTTP and Chromium smoke, PostgreSQL 17.12 fresh SQL and two empty upgrade steps, selected catalog equivalence and isolated trigger behavior. Python 3.11 executed three extracted coverage functions via AST with deferred annotations and synthetic values, not Django requests. The repo requires Python 3.12 or newer. Docker, system psql and the application stack were not available as configured. No full LedgerSG backend, web, CLI, lint, type, load or migration-runner gate ran. Existing project test counts were not used as independent results.

**Release sequence.** First fix H01 and add a populated upgrade fixture. Second agree the tax decision table for H02/H05 and reconcile adjacent periods. Third fix H03/H04 and M03/M05 together so the UI reflects the same evidence as the ledger. Fourth require measured journal evidence, immutable attribution and a real upgrade manifest. Finally run the supported application gates, controlled MFA journeys, concurrency, empty-state, restore and scale checks. Require explicit tax and release-owner acceptance for unresolved items. A healthy endpoint and matched schema objects are not substitutes for those gates.
