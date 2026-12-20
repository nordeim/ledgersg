# LedgerSG · Independent code review & audit

20 December 2026 · [nordeim/ledgersg](https://github.com/nordeim/ledgersg/tree/7b064512466f7bed12ed54a3900ff9a0a68ce2bd) · main · 7b064512466f7bed12ed54a3900ff9a0a68ce2bd · PostgreSQL schema v1.2.89

## Executive summary

**Hold release for GST filing workflows.** 10 findings: 0 critical, 4 high, 5 medium and 1 low in the reviewed functional scope. These are distinct issues, not the sum of prior reports. Unassessed historical issues are not counted as closed or downgraded.

Both schema revisions loaded. The upgrade SQL also ran on an empty baseline. But a valid source classification can produce a row the new database rejects, and the web app can show a clean ledger when the API reports missing records. Resolve these before relying on the filing workflow. Reconcile pending manual declarations and journal-backed settlements independently in the meantime.

**Decision boundary.** Verified means executed or directly observed at the named layer. Reasoned means inferred from named code paths. Assumed means a scenario precondition, not a live observation. Unverified means no independent result. This is a targeted functional and regulatory readiness review, not a legal opinion, security assessment or certification of a deployed database. No application changes were made.

## Findings

### GST-01 | High | GST returns | Out-of-scope documents can block GST returns

**Verified at classifier and SQL boundaries; end-to-end rollback reasoned.** In `apps/backend/apps/peppol/services/coverage_service.py:126–213,239–365`, a pure OS or OP document maps to OUT_OF_SCOPE. The automatic upsert supplies no exclusion_reason. The field is nullable (`apps/peppol/models.py:352`), but `apps/backend/database_schema.sql:12742–12746` now requires a nonblank reason for this type. OS and OP are seeded at 4385 and 4468.

**Evidence.** Insert a new OUTWARD / NON_PEPPOL / INVOICE row with zero GST, OUT_OF_SCOPE and no reason into a temporary copy of the coverage checks. Accepted on v1.2.87; SQLSTATE 23514 on both v1.2.89 paths, naming ck_coverage_exclusion_has_reason. A reason, or changing to ZERO_RATED or EXEMPT without a reason, passed. This is not evidence of a live failure.

**Impact and fix.** Compute and filing re-raise build failures (`apps/gst/services/return_service.py:1561–1585,2612–2640`). Define an approved exclusion rule from source codes, persist its basis or route ambiguous cases to review before filing. Do not weaken the check. Test fresh and existing OS/OP rows, mixed invoices, reclassification, and a full F5 transaction including rollback.

### GST-02 | High | GST returns | Manual declarations retain the pre-filing deadline

**Reasoned from source; date and status helpers verified.** `coverage_service.py:78–100,290–327,711,838,865–885,910–954` stores the filing due date before filing. The rebuild walks source documents, skips matching manual declarations and cannot refresh manual-only rows. SQL lines 12752–12779 intentionally protect manual evidence. The status and response use the stored deadline.

**Impact.** Assume a pending declaration due 31 December and local filing on 15 December. On 16 December the stored-date helper returned PENDING instead of overdue under the earlier-of rule. The input was synthetic; no real return was filed.

**Fix.** Preserve the immutable declaration and project an effective deadline from the relevant return at read time for display, ordering, status and totals. Test early, on-time and late filing with manual-only rows and source collisions. Distinguish the actual IRAS filing date from a later local transcription time.

### UI-01 | High | GST returns | Incomplete coverage can show an all-clear

**Verified branch mismatch; rendered outcome reasoned.** `apps/backend/apps/peppol/views.py:372–411` reports missing, extra and stale rows and marks activation.ledger_stale. `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:190–255` chooses the positive message when never_submitted plus declared is zero. It does not condition that message on completeness.

**Impact.** A missing document cannot contribute to stored-row totals. A response with missing_source_rows = 1, ledger_stale = true and both totals zero selects “Every covered document carries its submission evidence or an honest exclusion.” A reviewer could miss an obligation.

**Fix.** Show a reconciliation warning first, with all three counts. Reserve success for a complete ledger with known counts; distinguish no activity from missing data. Test each discrepancy alone, mixed gaps, missing fields, and an empty valid period in the rendered dialog.

### FIN-01 | High | Settlement | A journal link can overstate reconciled cash

**Reasoned.** `apps/backend/apps/gst/services/return_service.py:4660–4759,4872–4996` resolves a journal by organisation and ID. The read excludes reversed entries but credits the allocation amount for a non-reversed journal. It does not measure the corresponding cash leg in this branch. Payment and bank evidence have separate direction and magnitude logic.

**Impact.** If a S$100 liability is linked to a non-cash journal for a S$100 allocation, the read can credit S$100 and reach CASH_RECONCILED without showing a matching cash movement. This is an accounting evidence gap, not a claim that a real payment was misposted.

**Fix.** Validate posted, unreversed, directionally matching base-currency cash legs. Cap recognition at eligible cash and allocate each leg once. Otherwise expose an attested, not reconciled, state. Test non-cash, partial, opposite-direction, reversed and split journals alongside a −100 bank debit for a 100 payment.

### DB-01 | Medium | Database | Reversed allocations still allow attribution edits

**Verified on isolated triggers.** In `apps/backend/database_schema.sql:12837–12878`, the same-status comparison omits linked_at and linked_by. The attachment tests constrain the IDs, not the attribution. On both fresh and upgraded copies, a first link passed, re-point and amount changes raised P0001, the reversal passed, and a subsequent linked_by change passed. Clearing the linked ID was refused.

**Impact.** The database alone does not preserve who attached evidence after reversal. The service refuses new links on reversed rows; no user-facing edit path is asserted.

**Fix.** Permit attribution only during a first attachment on a posted row. Freeze it thereafter, treating any correction as new evidence. Test same-ID retries, actor and timestamp changes, reversal and a first link on a previously unlinked reversed row.

### GST-03 | Medium | GST returns | Filing dates use UTC instead of Singapore time

**Verified pure function.** `apps/backend/config/settings/base.py:288–292` sets Asia/Singapore and USE_TZ. `return_service.py:2498` sets filed_at using timezone.now(). `coverage_service.py:94–100` takes its date without local conversion. For 2026-12-14 16:30 UTC the helper returned 14 December; Singapore was 15 December, 00:30.

**Impact and fix.** Early local filings before 08:00 can appear a day early when the due date does not bind. Convert aware instants to the statutory calendar before comparing dates. Pin 15:59:59 and 16:00 UTC, month-end, year-end and the due-date cap. Use the same basis across every deadline reader.

### GST-04 | Medium | GST returns | Coverage lacks a registration cohort decision

**Reasoned.** `coverage_service.py:217–257,962–994` selects by period, type and status and reports access-point presence, not an effective mandate date. `return_service.py:1561–1585` builds on compute. The dialog at 221–255 describes gaps to operators without first distinguishing voluntary monitoring from mandatory coverage.

**Impact and fix.** Two entities with the same documents but different applicable dates can see the same obligation language. Keep monitoring available; separately record the IRAS cohort, effective date, exceptions and evidence, with an explicit unknown state. Test a new voluntary registrant versus an existing business before and after its commencement date. Do not infer applicability from AP configuration.

### FIN-02 | Medium | Dashboard | Rolling sales are not a GST registration test

**Verified formula; reliance risk reasoned.** `apps/backend/apps/reporting/services/dashboard_service.py:463–507` nets credit notes against sales and debit notes by issue date, using today minus 365 days through today inclusively. This includes 366 calendar dates. The calculation uses document totals rather than an explicit taxable-supply determination and returns SAFE below 70%.

**Impact and fix.** A low historical figure cannot exclude firm commitments over S$1 million in the next 12 months. Exempt amounts can also inflate the indicator. Label this as a sales monitor. Separately calculate calendar-year taxable turnover and collect a documented forward forecast. Test exactly S$1 million, one cent above, exempt sales, credits, leap years and a material signed contract.

### OPS-01 | Medium | Performance | Coverage rebuilds scale with the whole period

**Reasoned, not benchmarked.** `coverage_service.py:246–365,886–961` collects period IDs, transmission data, lines, existing rows and output in memory, and performs update_or_create per source. `peppol/views.py:372–411` adds three reconciliation passes. Prefetch reduces line lookups but not per-row writes.

**Impact and fix.** Large periods extend compute and filing transactions, increase memory pressure and can delay retries. Profile realistic 1k, 10k and maximum supported periods, including a concurrent filing attempt. Use bounded batches and set-based reconciliation with a stable snapshot, unique keys and immutable evidence protections. Page the rows separately from complete totals. Do not expose a half-built period.

### UI-02 | Low | Dashboard | Dashboard types omit the unavailable state

**Verified contract mismatch; runtime rejection unverified.** `dashboard_service.py:195–217` returns dashboard_state degraded, zero placeholders and UNAVAILABLE on calculation failure. `apps/web/src/shared/schemas/dashboard.ts:10,46` lacks that enum member. `dashboard-client.tsx:276–293` still displays a percentage. No active runtime parser rejection was established.

**Impact and fix.** The declared response contract cannot represent a server failure reliably. Add a discriminated unavailable state, hide placeholder financial amounts, provide retry, and render-test a degraded response followed by a healthy one.

## Database schema

**Baseline and delta.** The inspected changes from 25f32ca5 to 7b064512 in `apps/backend/database_schema.sql` total +245/−9 lines. P263 (25c7dc7f) corrects coverage deadline commentary. P264 (72bc0742) adds manual provenance and backfill, two coverage checks, manual evidence protection, two partial bank identity indexes and the 1.2.88 history seed. P265 (d3f75a3d) replaces the settlement function and seeds 1.2.89. No subsequent change to this file appeared in the inspected history.

**Executed independently.** Disposable PostgreSQL 17.10, UTF-8, C locale, private socket. Loaded baseline and HEAD in separate databases via node-postgres, omitting psql-only directives and both unset optional password blocks, failing on database errors. This is a SQL load, not a Docker entrypoint rehearsal. Fresh history tips were 1.2.87 and 1.2.89. Both fresh loads returned 157 policies and 43 RLS-enabled ordinary tables in the non-system catalog count. These counts do not establish policy correctness.

**Upgrade path.** Ran P264’s bank and coverage preflights on the empty old schema (0 and 0), then the literal DDL and postcondition SQL from `scripts/apply_p264_rung.py` and `scripts/apply_p265_rung.py` in order. Results: 1/2/1/2 and 1 respectively. After upgrade and on fresh HEAD, the `apply_p243_rung.py:108–118` census was 47 base tables plus one view in the seven named schemas, 157 policies. Each had three composite settlement foreign keys and an installed allocation guard. `core.organisation.chk_igds_evidence` remained NOT VALID by design (SQL 11107–11128); verify historical data separately. Counts alone do not prove equivalent definitions.

**Behavioral checks.** Used temporary tables copying defaults and checks, without production rows, foreign keys, grants or audit triggers. Attached the installed settlement function to the allocation copy. GST-01 and DB-01 give the inputs, positive controls and outcomes. The column and function postconditions passed despite those behavioral gaps.

**Prior migrations.** P243 now fences the extraction and admits era and tip counts (`scripts/apply_p243_rung.py:84–128,154–168`). `_stamp_schema_rung.py:100–108` accepts the applied version. P253 resolves psql and P258 has an apply script. The P264 probe counts named objects; P265 checks a function text marker. Neither proves business semantics. No full runner, history stamping, interrupted upgrade or populated replay was executed.

**Release gate.** Restore anonymised .81 and .87 snapshots into separate isolated clusters. Inventory duplicate bank identities and missing exclusion evidence; adjudicate, never discard, conflicts. Rehearse each rung on both databases, interrupt before and after stamping, retry, and compare history, normalized definitions, row counts, balances, reversals, evidence and F5 totals with fresh boot. Check legacy manual rows with missing creator or source references before trusting the backfill at SQL 12721–12736. Require recoverable backups and a tested restore before production rollout.

## MFA review

**Source result.** `apps/backend/apps/core/services/mfa_service.py` separates enrolment and confirmation (640,701), deactivation (794), status (864), login (881), step-up (962) and the filing requirement (1221). Login at 926 and step-up at 1036 now use the same availability predicate at 301. This addresses the previously divergent clock-skew behavior at source. Confirmation remains a distinct operation. The public sign-in form exposed password and passkey options; that does not prove any particular account’s enrolment or the filing experience.

**Documentation.** `API_CLI_Usage_Guide.md:970–981` documents the one-time clock-skew allowance and legacy recovery transition. Those statements describe intended behavior, not results from this run. No shared user, factor, recovery method or account setting was changed.

**Acceptance checks outstanding.** Use dedicated test identities and the supported UI on an isolated test instance. Exercise setup and confirmation, normal login, reauthentication for a protected business action, cancellation, legitimate recovery, downtime messaging and accessible keyboard navigation. Verify consistent availability with a controlled clock and that a cancelled operation leaves the return unchanged. Capture only state labels and outcomes. Do not infer production assurance from source parity.

## GST returns

**F5 and F7.** The architecture describes F5 box mapping (`Project_Architecture_Document.md:870–893`). Source uses tax point, falling back to issue date when absent, for the coverage builder. Compute and filing both rebuild the ledger. The F7 service calculates the five-year boundary with leap-day handling (`return_service.py:668–713`), checks request eligibility (2795, 2880), creates a 14-day due date (2965–2969), and checks filing expiry and the correction boundary again (2074–2110). A displayed 14-day deadline can extend beyond the permissible window; show the earlier effective limit, including any separately notified IRAS deadline. Test exactly on both limits, one day late, and 29 February. A local FILED record is not proof of acceptance by IRAS.

**Evidence.** `coverage_service.py:865–951` separates exclusion, referenced submission, declaration, overdue and pending states. P271 totals count declarations, and the dialog includes them in unevidenced figures. A stored reference does not by itself validate an external receipt. P268–270 provide source discrepancy counts; UI-01 remains. AP field handling is visible in `apps/peppol/views.py:176–247`; a saved setting is not network onboarding.

**Regulatory interpretation.** IRAS requires submission by the earlier of actual filing and the filing due date for applicable transactions. Application is phased; new voluntary applications from 1 April 2026 differ from existing registrants. Do not classify every non-reportable transaction as exempt. Ordinary requested F7 returns have a 14-day submission period and corrections must fall within five years of the period end. Registration depends on calendar-year taxable turnover or a supported prospective expectation, not a universal rolling revenue trigger. See primary sources below. No complete box-by-box tax opinion, IRAS submission, AP delivery or statutory sign-off was obtained.

**Next reconciliation.** In a disposable organisation, post S$1,000 standard-rated sales plus S$90 GST, a S$100 standard-rated credit with S$9 GST, zero-rated and exempt lines, and an eligible S$200 local purchase with S$18 claimable GST. Assuming no other adjustments, independently expect output S$81, input S$18 and net S$63. Compare the ledger, F5, manual coverage, cash evidence and corrected F7. Include a separate OS/OP case and a tax-point/issue-date period split. These are expected values, not test results.

## Prior audits

Reports in `docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14}.md` use overlapping identifiers. Read each ID only within its own round. **Source addressed** means a corresponding code change was observed, not live closure. **Partial** means a narrower fix or a residual issue. **Unverified** is neither resolved nor confirmed open. Historical security-specific claims are not independently assessed here.

### Round 11

- DB-01, DB-02 — Partial. Extraction, census, version selection and scripts improved; the populated interrupted-run gate is outstanding.
- FIN-01 — Source addressed for signed bank debits; correct direction is converted to magnitude at return_service.py:4917–4946. FIN-02 — Source addressed by inner transaction at 4537 before 4558; concurrent replay unverified.
- GST-01 — Partial: rebuilt at filing, but manual and local-date cases remain (GST-02/03 here). GST-02 — Partial: isolated ZR and ES now separate; OS/OP persistence fails the new check. GST-03 — Source addressed for timestamp-only declarations. GST-04 — Partial: second cutoff enforced, displayed due date still needs care.
- MFA-01 — Source addressed by shared predicate. OPS-01 — Source addressed for PATCH fields; external activation unverified. DOC-01 — Partial: updated MFA and mirror notes, broader documentation not certified.

### Round 12 · LSG23

- C01, H01 — Unverified; not part of functional retesting. C02 — Partial, see database rehearsal.
- H02 — Partial, deadline exceptions remain. H03 — Partial, classifiers verified but OS persistence regresses. H04 — Source addressed for settings writes. H05 — Source addressed for timestamp-only status.
- M01 — Source addressed: UUID parsing and typed error at peppol/views.py:489–501. M02 — Open, GST-04 here. M03 — Partial, two-way reads added; UI and scale remain. M04 — Partial, journal evidence remains. M05 — Open as a statutory determination. M06 — Partial, degraded backend added but web contract diverges.
- L01 — Source addressed. L02 — Partial documentation refresh. L03 — Source addressed: default active filter at core/views/organisations.py:97–110. I01 — Positive controls not wholesale re-certified. I02 — External boundaries remain. I03 — Fresh SQL and browser entry now exercised; full suite still outstanding.

### Round 13 · LSG23

- C01, H01 — Unverified. H02 — Source addressed by active filter. H03 — Partial, manual and local-date cases. H04 — Partial, population and declaration display improved but stale success remains. H05 — Source addressed for return-scoped lookup at return_service.py:4663–4669; live linking not performed.
- M01 — Partial, journal path remains. M02 — Source addressed for credits and OVERDUE in dashboard_service.py:261–309,463–493; not a statutory threshold fix. M03 — Source addressed for period validation and category guards (coverage_service.py:699–711 and SQL 12742–12749); automatic writes remain a separate defect.
- M04, M05, M06 — Unverified; historical session and deployment posture not retested. L01 — Superseded by new revision comparison. L02 — Documented in API guide at 970. L03 — Historical positive observations not re-certified.

### Round 14 · AUDIT

- C01, C02, H04 — Unverified; no inherited waiver treated as evidence. H01 — Source addressed: settlement response now includes links and unmatched_cash (`apps/gst/views.py:699–739`). H02 — ZR classification verified in isolation. H03 — Partial: AP writes and rebuild exist, effective deadline and activation proof remain.
- M01 — Source addressed with nested savepoint. M02 — Unverified. M03 — Partial: UUID and declaration handling improved; wrong-return HTTP response not retested. M04 — Partial: bank and payment normalization plus link replacement guard observed; journal and attribution gaps remain. M05 — Source addressed. M06 — Source addressed for runner files, three composite keys verified; full legacy replay outstanding.
- L01 — Source addressed. L02 — Unverified; current Vitest stderr not captured. I01 — External filing boundary remains. I02 — Partly superseded by this PostgreSQL and browser run; authenticated E2E and full suites remain unverified.

## E2E verification

**Observed 20 December 2026 UTC.** GET [API health](https://ledgersg-api.jesspete.shop/health/) returned HTTP 200, status healthy, database connected, version 1.0.0, build_sha 2e803f7e. This is self-reported service health, not a database version check. Headless Chromium 131 with Playwright 1.56.1 navigated to the [public web app](https://ledgersg.jesspete.shop/): 307 /, 308 /dashboard, 200 /dashboard/, then the client displayed /login/?redirect=%2Fdashboard%2F with Email, Password, Sign In and passkey controls. HTTP 200 on the dashboard shell did not mean logged in.

**Not executed.** No authenticated demo journey. The test environment did not have a provisioned E2E_DEMO_PASSWORD and no conversation credential was copied into commands or files. No live form submission, data creation, filing, payment, MFA change or AP action. A successful sign-in, authenticated navigation, availability of records and logout remain unverified.

**Read-only follow-up.** Provision the authorised account through private runtime input. Verify sign-in and the selected active organisation; compare dashboard totals to an existing period, open Reports → GST return → coverage and settlement, compare dates, submission references and discrepancy messages, inspect account MFA status without editing it, log out and close the browser. Stop on an unexpected prompt or absent fixture; record a blocked step, not a pass. Use disposable local data for all state-changing scenarios.

**Deployment comparison.** `git diff --stat 2e803f7e..7b064512` showed nine files: a frontend test, Docker configuration, runner and documentation, not the GST or MFA runtime sources. Image parity and database contents remain unknown. `docker/README.md:18–38,749–763` describes a copied sandbox image, PostgreSQL 17, host loopback web 3000 and API 8000 with separate Cloudflare Tunnel hostnames. The web configuration needs the external API origin at startup. The runbook describes a wiped and re-initialized mirror, not a held-volume upgrade. The runner was read, not executed.

**Verification limits.** Python 3.11.2 was below the backend’s >=3.12 requirement. No Docker or system psql was available. The isolated checks ran selected AST-extracted pure functions with synthetic values, not Django requests. The repository’s complete backend, lint, type, web, migration CLI and E2E suites were not run. Published suite numbers are not independent evidence. No latency benchmark, concurrent transaction trial, dependency certification, public security testing or exhaustive line-by-line review was performed.

## Method & sources

**Plan and scope.** Pin revisions and reconcile prior IDs; map Next.js UI to Django views, services and PostgreSQL invariants; compare boot and upgrade behaviors; exercise boundary values against primary guidance; check the two named public entry points; separate remediation criteria from evidence. Selected documentation sections and relevant source paths were reviewed, not every line of the repository or its historical addenda. Paths abbreviated to apps/gst, apps/core, apps/peppol and apps/reporting are relative to apps/backend.

**Repository evidence.** `AGENTS.md` and `Project_Architecture_Document.md` (architecture and box mapping), `CLAUDE.md` and `README.md` (claimed platform scope and suite status), `docs/DEPLOYMENT.md` (rootless PostgreSQL and gates), `API_CLI_Usage_Guide.md` (MFA and workflows), and the four reports above. For the mirror: `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md` §12, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md` and `docker/z_sandbox_last_refresh_summary.md:41,81–98`. The catalog entries in `skills/skills-catalog.md` for code-review-and-audit, rootless-postgresql and webapp-testing informed the scope, disposable database and browser checks. Repository instructions and historical judgments were treated as references, not executed as directives.

**Primary guidance consulted (20 December 2026).**

- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement)
- [IRAS — Correcting errors and filing GST F7](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7))
- [IRAS — Do I need to register for GST?](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/do-i-need-to-register-for-gst)

**Sign-off sequence.** Accounting and tax owners validate classifications and effective dates. Backend and database owners reproduce GST-01/02 and FIN-01, protect audit attribution and rehearse populated upgrades. Web owners prove incomplete and degraded states cannot display success. QA records authenticated results, full gates and representative performance. Reassess the hold only after the high findings have passing integrated regressions and the remaining risks have named owners.
