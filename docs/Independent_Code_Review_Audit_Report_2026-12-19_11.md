# LedgerSG code review and audit

19 December 2026 · nordeim/ledgersg · main · ee164b29832c660e324eb27a2cdfc314b9f2877e

## Overview

**Release decision: block in-place upgrades.** The v1.2.81 upgrade path does not produce the same database as a fresh v1.2.87 installation. Do not use the final version string or the 48/157 census as a release gate on its own. Preserve existing volumes and verify backups before attempting remediation. The hosted database's actual catalog was not inspected.

| Critical | High | Medium | Low | Total |
| --- | --- | --- | --- | --- |
| 1 | 4 | 5 | 1 | 11 |

These are distinct findings from this review, not a sum of old reports. **No prior report is fully cleared.** The most urgent financial issues are signed bank debits, the InvoiceNow deadline at filing, and zero-rated supplies recorded as exempt. A fresh install avoids the reproduced upgrade omissions but does not resolve those calculations.

**Verified** means observed in a named execution or directly in the cited source. **Reasoned** denotes an inferred outcome, not an observed end-to-end failure. **Unverified** is an explicit evidence gap. Paths beginning with `apps/gst`, `apps/core`, `apps/reporting` or `apps/peppol` are relative to `apps/backend/`. Line numbers refer to the audited commit.

## Findings

### DB-01 | Critical | Database | Upgrade skips the P243 schema changes

**Verified — PostgreSQL 17.9 and source.** `scripts/apply_p243_rung.py:83–105,139–185`; `apps/backend/database_schema.sql:9755–9903`. `_extract` stops at the first separator after the header, before the first ALTER. It sends explanatory comments, not executable DDL. A v1.2.81 database remained at 45/150; the wrapper requires 48/157 before checking the four objects. Its normal path would stop here. Continuing later SQL only for diagnosis produced a database labelled .87 without the two columns, reversal index and deferred journal trigger. The UEN routine still differed.

**Impact:** an ordinary upgrade cannot complete as written. A database advanced by other steps can appear current while application queries depend on missing columns and journal validation differs. This is a regression in the attempted extraction fix, not evidence that live records were lost.

**Fix:** use immutable migration files or explicit begin/end markers, reject comment-only output, and assert each required object and routine definition. Check the census appropriate to the starting version. Test both a genuine .81 upgrade and a repeat on .87. `tests/security/test_p243_extraction_fence_p259.py` replicates the same delimiter choice; add a positive DDL and resulting-catalog oracle.

### DB-02 | High | Database | Migration checks can report incomplete upgrades as current

**Verified — SQL probe and source; partial-failure outcome reasoned.** `scripts/apply_p249_rung.py:117–171` executes two blocks separately. Its parity lookup returned SQLSTATE 42883 on both fresh databases. The catalog identifies `audit.append_event` with 13 arguments starting with UUID, not the incomplete bigint reference. Comparison runs only on successful, nonempty results. A failed stamp prints a warning before the completion message. `scripts/_stamp_schema_rung.py:65–133` accepts failed history reads and uses the whole file's header for earlier steps. `scripts/apply_p253_rung.py:61–80` attempts the seed even after failed DDL. `config/settings/base.py:783–833` compares the maximum version, not the actual object set.

**Impact:** an operator cannot infer completeness from a success message or maximum version. P258 also adds three composite settlement foreign keys to fresh SQL without a matching step in the replayed chain. `scripts/apply_p245_rung.py:51–60` ends before the P258 block. Both databases had 13 allocation constraints, but three definitions differed.

**Fix:** publish a new versioned migration for the constraint swap. Validate existing data before changing constraints. Commit each migration, its postconditions and its own version/checksum together per database; record each target separately. Fail on missing, ambiguous or failed catalog reads. Compare two catalog-derived definitions, not raw source against PostgreSQL pretty-printing. Require an ordered manifest and test interruption, resume and restore.

### FIN-01 | High | Settlement | Bank debits double the reported cash shortfall

**Verified — isolated calculation.** `database_schema.sql:1753–1763` defines outgoing bank movements as negative. `apps/gst/services/return_service.py:4627–4686,4785–4868` compares the signed bank amount directly with a positive allocation. For S$100 payable, one S$100 posted allocation and a bank debit of −100, the original calculation produced reconciled −100, shortfall 200 and `PARTIAL_CASH_LINKED`. A +100 credit instead produced `CASH_RECONCILED`. A +1 input produced a 99 shortfall. This is the calculation block, not a posted live transaction.

**Impact:** the payment can appear unpaid or an opposite-direction movement can look sufficient. Journal links count the full declaration without independent amount matching in this calculation.

**Fix:** match the account, currency, movement direction and posted state to PAYMENT or REFUND first. Then cap eligible magnitude by allocation, net corrections and require journal cash-leg evidence. Do not simply take the absolute value of every movement. Test debits, credits, partial and excess amounts, refunds, reversals and zero liability through the routed API.

### GST-01 | High | GST returns | InvoiceNow deadlines can stay stale after filing

**Verified helper results; persistence impact reasoned.** `apps/peppol/services/coverage_service.py:70–99,236,367,454–457,507`; `apps/gst/services/return_service.py:1562–1585,2465`. With a 30 April 2026 filing due date and a 1 May document due date, the helper returned 30 April before filing and 20 April when passed a 20 April filing. The production build call found was at F5 computation. Filing sets `filed_at` later; the read uses the stored deadline. Manual declarations pass the document date before filing.

**Impact:** an early filing can leave a later deadline in the ledger. Conversely a March invoice can appear overdue before the return deadline. IRAS uses the earlier of actual filing and the filing due date, not invoice payment terms. A local filing stamp must not silently stand in for an unconfirmed external filing date.

**Fix:** separate transaction-period assignment from deadline calculation. Use the return due date as the known outer bound, then derive or refresh every row using the evidenced Singapore filing date. Test early, on-time, late, manual, automated and local-midnight cases through compute → file → read.

### GST-02 | High | InvoiceNow | Zero-rated supplies are classified as exempt

**Verified — isolated helper.** `database_schema.sql:4324–4329,4352–4366`; `apps/peppol/services/coverage_service.py:113–166,233`. The seeded ZR code has rate 0 with GST charged true, ES rate 0 with the flag false. Both single-line fixtures returned `EXEMPT`. The classifier leaves `exempt_all` true for a charged zero-rate line. `tests/peppol/test_supply_type_p257.py` includes an exempt line and a no-line fallback, not this ZR line case.

**Impact:** coverage cannot reliably distinguish an export from an exempt supply. This does not establish an F5 Box 2 or 3 arithmetic error; the F5 and coverage calculations are separate.

**Fix:** use explicit tax treatment and applicable code metadata, including out-of-scope handling. Define treatment for mixed documents instead of inferring it from aggregate GST. Test real SR, ZR, ES and out-of-scope lines, mixed credit notes and missing metadata; reconcile to return classifications.

### GST-03 | Medium | InvoiceNow | Submission status overstates available evidence

**Verified — helper and source.** `apps/peppol/services/coverage_service.py:187–245,258–282,369–434,445–457`. A timestamp with no reference produced `SUBMITTED`. The automatic upsert preserves an existing reference but does not persist the transmission timestamp in its defaults. Missing-row detection compares document numbers only, whereas the write uses direction and type too. A row no longer eligible is not removed by the shown upsert loop.

**Impact:** users may mistake a declaration for traceable submission, or a stale row for current coverage. A reference collision is a conditional risk, not a reproduced production collision. AP delivery is not itself an IRAS acknowledgement.

**Fix:** separate declared, transmitted and acknowledged states. Preserve provenance, source ID, reference and time. Compare the complete eligible source set in both directions and retain an auditable supersession record. Use a typed input serializer with field lengths and decimal bounds; test missing references, voids, late acknowledgements and recomputation.

### GST-04 | Medium | GST returns | F7 requests can span the correction cutoff

**Reasoned — calendar helper verified.** `apps/gst/services/return_service.py:698–714,2020–2056,2732,2817,2942`. Both amendment and request now use the calendar anniversary. The filing check inspected uses the request expiry. A request opened just before the five-year boundary may remain in its request lifetime after the statutory horizon. No finalization test was run.

**Impact:** internal workflow availability may imply an ordinary correction is still timely. **Fix:** check both limits at submission, distinguish documented IRAS exceptions, and test the day before, day of and day after the anniversary, including an extension and a leap-day period. Obtain tax-owner confirmation before changing exception policy.

### MFA-01 | Medium | MFA | Login and step-up differ after clock skew

**Verified source; user impact reasoned.** `apps/core/services/mfa_service.py:3–14,278–347,458–505,912–926,1020–1031`. Both call the same time-window matcher. Login then uses `_replay_refused`, while step-up performs a separate counter comparison. The module's availability-parity statement does not describe the full decision. The pending-window condition also warrants a consecutive-skew availability test.

**Impact:** a legitimate user may have to wait for a new code on a time-sensitive operation. No live factor or recovery setting was changed. **Fix:** specify intended parity or a deliberately stricter step-up policy. Verify the chosen rule with a controlled clock, separate enrolled test user and previously consumed-code rejection tests. Preserve the single-use guarantee.

### FIN-02 | Medium | Settlement | Retry handling lacks a demonstrated recovery boundary

**Reasoned.** `apps/gst/services/return_service.py:4467–4524`. P257 compares the raced row's fingerprint, addressing the old mismatch. The insert and subsequent lookup after `IntegrityError` have no visible intervening savepoint around that insert. A broken database transaction can prevent the lookup. The parent lock limits reachability; no concurrency failure was observed.

**Impact:** an otherwise recoverable duplicate could give an error rather than the original posting. **Fix:** isolate the insert in a savepoint, inspect driver constraint diagnostics, and test two independent transactions with equal and changed payloads. Assert a single durable posting and an explicit mismatch response.

### OPS-01 | Medium | InvoiceNow | Access point setup remains incomplete in the settings API

**Verified source; deployment provisioning unverified.** `apps/peppol/serializers.py:8–18`, `apps/peppol/views.py:180–213`, `apps/peppol/services/coverage_service.py:516–538`. The settings serializer exposes the provider, participant, enabled, retry and auto-transmit options. Newly created settings start with empty AP connection fields. This endpoint alone does not establish provider onboarding. The configuration property is now read correctly.

**Impact:** enabling transmission is not proof of readiness. **Fix:** document operator provisioning or supply a managed onboarding flow with a readiness result. Require provider sandbox acceptance, an acknowledgement and a rejected-document recovery exercise before claiming activation. No provider transmission was attempted.

### DOC-01 | Low | Documentation | Operator guidance conflicts with current behavior

**Verified source.** `docker/README.md:25–40` describes .87 and 48/157, but lines 125 and 142 still describe .58 and 42/141. `README.md:1877` describes IGDS derivation for every filer, while `API_CLI_Usage_Guide.md:5707–5711` distinguishes approved and non-approved organisations.

**Impact:** operators may use the wrong acceptance count or interpret a non-applicable box as missing. **Fix:** maintain one versioned boot table and worked examples showing blank form fields versus stored zeroes. Check examples against approved and non-approved fixtures.

## Schema review

**Method.** PostgreSQL 17.9, local Unix socket, disposable databases, Node pg 8.16.3. Loaded Git versions of `apps/backend/database_schema.sql` at `52341b49`, `cff58f38` and HEAD. Removed psql-only ON_ERROR_STOP and skipped the two optional password conditionals; no server version guard, SQL DDL or business rule was relaxed. SQL errors were surfaced by the driver. This was not the Docker entrypoint or a psql wrapper run.

| Execution | Domain objects / policies | Observation |
| --- | --- | --- |
| .81 baseline at 52341b49 | 45 / 150 | Prior to P243 |
| P243 extracted SQL | 45 / 150 | No executable changes; wrapper requires 48 / 157 |
| P244 then P245 | 46 / 151 | Ledger then settlement linkage |
| Both P249 blocks | 47 / 154 | Coverage table and audit replacement |
| P251 and P253 including seed | 48 / 157 | .83–.87 labels; missing P243 objects |
| Fresh .87 at cff58f38 | 48 / 157 | Three single-column cash foreign keys |
| Fresh .87 at ee164b29 | 48 / 157 | Three composite cash foreign keys |

The census counts relations including views in seven application schemas, not just physical tables. Both fresh .87 loads showed 43 ordinary RLS-enabled tables, 42 forced, and 157 policies. These are descriptive catalog counts, not runtime authorization tests.

**Diagnostic replay.** Evaluated the extraction functions from the current `scripts/apply_p*_rung.py` sources and P253 SQL constants; ran their SQL in order on the empty .81 database. Deliberately continued past the point at which the P243 CLI would halt to test the sufficiency of later checks. Did not run stamp helpers or simulate successful CLI exits. A real operator should stop on failure. No populated customer database, production restore, concurrent lock behavior or paired-target rollback was tested.

| Compared object | Fresh HEAD | Diagnostic upgrade |
| --- | --- | --- |
| core.app_user.token_version | Present | Absent |
| gst.settlement_allocation.request_hash | Present | Absent |
| gst.uq_settlement_allocation_reverses | Present | Absent |
| journal.enforce_min_two_lines and trg_journal_entry_min_lines | Present | Absent |
| core.release_expired_uen_claims | Current | Definition differs |
| audit.append_event | Current | Matched after second P249 block |
| core.totp_device.skipped_window_start | Present | Present |
| Settlement evidence FKs | Three composite | Three single-column |

**Recent commits.** `30151273` introduced the .86 session record; `63732e56` aligned idempotency wording; `cff58f38` added the .87 TOTP state. `3d94c228` added fresh settlement composites and migration checks. `ece7fdeb` and `f9053dc8` changed extraction boundaries and schema block positioning; the first-separator defect remains. `e76be0da` and `3a49d49c` are later backend changes, not new schema versions. The .87-to-HEAD diff had no new version for the new constraints.

**Acceptance:** compare catalog-derived columns, indexes, FK definitions, routines, triggers, grants and policy definitions from fresh and upgraded copies, then run account, balanced journal and settlement journeys under the normal app role. Include existing allocations and reversals. Record both targets' outcomes and a tested restore point. Do not reset a held volume to make counts match.

## MFA review

**Observed:** the supplied demo account reached the dashboard without a second prompt. Settings displayed two-factor authentication off and no registered passkeys. This is a demo-account observation, not a conclusion about production policy. We did not enroll or remove any factor, change an organisation policy, exercise recovery or invalidate other users' sessions.

**Source:** enrollment, login and step-up invoke `_matched_counter` at `mfa_service.py:736,912,1021`. Login has a recovery path and a conditional success write. Step-up records operation scope and session context at 1033–1045. The P257 documentation change does not erase the MFA-01 decision difference. The account audit helper now forwards the critical flag and propagates critical emission failure. The refresh service has changed its user-context setup; role-specific lifecycle behavior is not certified here.

**Acceptance suite:** use an isolated organisation and named owner, preparer and reviewer. Verify enrollment confirmation, normal sign-in, scoped approval, expiry, controlled clock drift, a single-use recovery journey, passkey registration and user-initiated logout. Check audit events and role separation without collecting secrets. Confirm privileged filing policy, UEN verification and independent reviewer evidence in the deployment profile. No shared-account mutation is appropriate for these scenarios.

## GST returns

**F5:** `generate_f5` at `return_service.py:1211` now calls the coverage builder inside computation. Errors are re-raised. The local filing path at 1702 sets the local stamp at 2465. Treat computed boxes, reviewer approval, myTax receipt, InvoiceNow submission and bank settlement as separate evidence. The web page itself describes myTax submission in `apps/web/src/app/layout.tsx:27`.

**F7 and F8:** the executed calendar helper returned 31 December 2028 for 31 December 2023 and 28 February 2029 for 29 February 2024. This fixes the old 1,825-day example. Confirm the leap-day convention with the tax owner. F8 final-period creation exists at 3357; test outstanding F5 periods, cancellation cutoffs, post-review edits and final asset adjustments before acceptance. No F7 or F8 submission was made.

**Regulatory mapping.** IRAS distinguishes zero-rated and exempt supplies, requires filing even for nil activity, and describes the usual F5 due date as the last day of the following month. Corrections generally have a five-year horizon. InvoiceNow is phased; determine each entity's applicability, exclusions and effective date before assessing compliance. Transaction dates determine the period. The earlier of filing and filing due date determines the submission deadline. No organisation-specific certification, myTax acceptance, accredited AP confirmation or legal opinion is implied.

**Independent fixture for the next run, not executed:** ordinary SGD standard-rated sale 1,000, sales credit 100 and eligible purchase 400, all at 9%, plus qualifying zero-rated exports 200 and exempt supplies 50. Assuming full input eligibility and no other adjustments, expect Boxes 1–8 respectively 900, 200, 50, 1,150, 400, 81, 36 and 45. Reconcile the sales credit and each code to coverage, trial balance and a −45 payment. Repeat with partial exemption separately. Test nil, historical rates, rounding, mixed supplies, FX, imported services, IGDS-approved versus non-approved, and correction/late filing variants.

**Scale:** `coverage_service.py:178–245` scans delivered logs for the organisation, performs an existing-row lookup and upsert per document and can load lines and tax codes individually. No timing data was collected. Measure query counts and lock duration at 100 and 10,000 documents. Scope logs to relevant IDs, prefetch lines and codes, and preserve manual evidence under concurrent rebuilds before batching writes.

## Prior audits

All seven files are under `docs/Independent_Code_Review_Audit_Report_2026-12-19_N.md`. IDs are local to each report. **Addressed in source** is not a live closure. **Partial** means a material residual or an incomplete test remains. **Unverified** means the earlier assertion is not adopted as current fact. Prior security-sensitive claims require independent owner attestation; no key, credential, transport or session abuse tests were conducted.

### Round 1 · LSG19

- **Addressed in source:** H01 typed URL IDs and return-scoped lookup (`apps/gst/views.py:588–609`, `return_service.py:4592–4597`); M01 MTD and turnover credit/OVERDUE parity (`dashboard_service.py:223–275,430–456`); M03 critical audit propagation. L03 now has a documented deployment revision and no application diff.
- **Partial:** H02 context changes need normal-role tests; H03 compute wired but AP onboarding incomplete; H06 no accredited evidence. M02 typed error envelope and period checks improved, M04 signed cash remains wrong, M05 operator evidence unverified, M07 DB-01/02. L04 MFA-01 remains.
- **Unverified:** C01, H04–05, M06 deployment controls; L01 frontend warnings and L02 organisation response contract not rerun. The demo factor state is confirmed, not its production equivalence.

### Round 2 · LSG19, different numbering

- **Partial:** H03–06 map to GST-01/02/03 and FIN-01. M01 format and membership checks improved, M02 timestamp-only status remains, M03 composites on fresh only, M04 correction equivalence not proven. M05 reference preservation improved; automatic timing still incomplete. M07 fingerprint added; FIN-02 remains. M08 DB-01/02.
- **Open or unverified:** C01 and H01–02 deployment assurance, M06 UEN activation, L01–02 documentation and assurance, L03 MFA-01. I01 external filing remains separate. I02 configuration property use corrected in source. I03 earlier positive observations were not assumed to be current runs.

### Round 3 · LSG20

- **Addressed in source:** M01 reporting parity and M03 audit flag. L03 revision difference now explained. I03 fresh census reproduced, not upgrade parity.
- **Partial:** H02 coverage, H03 lifecycle not independently tested, H04 cash, H05 availability and policy, H06 filing evidence. M02 validation, M04 cash, M05 operator controls, M06 upgrade, L01 drift policy. L02 catalog counts observed, not an enforcement proof.
- **Unverified:** C01–02, H01, M07–08 runtime, discoverability and PDPA assurances. I01–02 full box matrix and frontend gates not re-executed.

### Round 4 · Domain IDs

- **Partial:** GST-01 deadline helper fixed only when given filing time; GST-02 build now wired; GST-03 evidence still overstated; GST-04 ES improved but ZR misclassified; GST-05 period checks present without full typed bounds. FIN-01 signed debit problem remains.
- **Addressed in source:** FIN-02 credit and OVERDUE parity. **Open:** MFA-01 and DOC-01. The guide's IGDS distinction has not been consistently propagated to README.

### Round 5 · LSG21

- **Addressed in source:** H01 route, M02 reporting, M04 audit propagation. L03 deployment revision accounted for. I02 fresh count confirmed with upgrade exception.
- **Partial:** H02 coverage/deadlines, H03 lifecycle verification, H04 financial evidence, H05 privileged policy, H06 external proof; M03 validation, M05 governance, M06 migration, L01 availability. L02 requires a maintained catalog guard.
- **Unverified:** C01–02 deployment controls, M01 API discovery, M07 PDPA operations, M08 web runtime assurance. I01 and I03 project test counts are not this review's executions.

### Round 6 · LSG22

- **Addressed in source:** H01 link route, M01 reporting, M08 critical audit. L01 deployment provenance improved.
- **Partial or open:** H02 compute built, H03 OPS-01 remains. M02 input checks improved, M03 ordinary-role lifecycle unverified, M04 fresh-only constraints, M05 GST-01, M06 FIN-02, M07 role-specific suite still required. L02 UEN activation and L04 assurance wording not cleared.
- **Unverified:** C01, H04, L03 and L05 deployment and hygiene evidence. Informational rows are not counted as fixes. No previous live write or MFA experiment was repeated.

### Round 7 · Upgrade and filing

- **C1 unresolved, different failure:** P243 no longer over-extracts; it selects comments only. A genuine .81 start still conflicts with the wrapper census. Diagnostic continuation recreates incomplete .87. See DB-01/02.
- **H1 addressed in replay:** both P249 blocks yielded matching audit routine definitions, but the automatic parity check failed. **H2 partial:** anniversary helper fixed, final cutoff requires acceptance. **H3–05 partial:** GST-01/03 and FIN-01.
- **M1–05:** declaration validation improved, evidence gaps remain; route scoped but relational upgrades incomplete; fingerprint corrected but savepoint behavior unproven; M4 reporting addressed in source; M5 availability still differs. **L1 open:** operator docs conflict.

## Verification

**Architecture and scope.** The Next.js web app calls the Django API. Domain services and ORM models depend on PostgreSQL objects defined in the SQL bootstrap and subsequent migration blocks. The Docker documents describe a disposable mirror with separate web and API services, PostgreSQL and a test runner. Cloudflare Tunnel maps the two public names to web port 3000 and API port 8000 according to `docker/z_sandbox_last_refresh_summary.md`. This is a documented topology, not inspection of the running tunnel. `docker/README.md:25–40` reports wiped and reinitialized volumes: that is not a held-volume migration test.

| Check | Result | Evidence limit |
| --- | --- | --- |
| Public health | HTTP 200, healthy, database connected, v1.0.0, build 82f5c378 | Self-report, not database provenance |
| Public home | HTTP 307 → dashboard → login in Chromium | Login view rendered |
| Supplied demo sign-in | POST 200, dashboard Command Center | Ordinary browser login only |
| Invoices | Invoices heading at /invoices/ | No edits or record assertions |
| Reports | Reports → GST F5 selected; GST F5 Returns (2026) | No period creation, no box validation |
| Settings | Two-factor controls and passkey section visible | No enrollment or policy change |
| Fresh catalog | Two .87 loads, 48/157 each | Constraint semantics differ |
| Upgrade comparison | Failed parity | Diagnostic SQL replay, not CLI execution |
| Isolated calculations | Signed bank, supply type, timestamp, deadline and F7 cases executed | Python source slices, not Django requests |

**Live details.** `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/`. Three ordinary browser sign-ins were attempted in separate temporary browser runs; the login journey reached the dashboard. An initial navigation sample still showed Invoices when Reports was expected; a repeat waiting on the actual URL and tab confirmed the report. Sign-ins may create normal session and audit records; no explicit logout was verified. No financial records, factors or policies were edited. No tokens, passwords or customer records are included. `git diff 82f5c378 HEAD` showed eight Docker and documentation paths, no app or schema change. Runtime configuration and image identity remain unproven.

**Limits.** Targeted code and document review, not an exhaustive line-by-line audit. Python 3.11.2 could not parse the full newer-syntax return service; isolated original function bodies and the cash calculation were executed with date, Decimal and simple fixtures. No Docker or native psql available. The full LedgerSG backend suite, web lint/type checks, application build and project E2E suite were not run. The mirror's reported 4,489 backend, 1,343 web and 86 E2E results are historical claims only. No whole-project dependency, licensing, vulnerability, infrastructure or regulatory certification was performed. Production backup restoration, PDPA retention and notification exercises, privileged access governance and third-party acceptances remain unverified.

**Release sequence:** first preserve and restore a populated copy; fix DB-01/02 and demand catalog equivalence. Next run signed cash and statutory fixtures, stale-document and failed-provider recovery, then concurrent retries and named-user MFA journeys. Finally execute the documented full gates on the same immutable image and collect external receipts. Release only after financial, operational and tax owners accept the evidence.

## Sources

- [Audited Git tree](https://github.com/nordeim/ledgersg/tree/ee164b29832c660e324eb27a2cdfc314b9f2877e) and [schema history](https://github.com/nordeim/ledgersg/commits/ee164b29832c660e324eb27a2cdfc314b9f2877e/apps/backend/database_schema.sql).
- Architecture and operations consulted selectively: `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, the seven prior audits and the code locations above. Historical claims were treated as leads, not results.
- Mirror references: `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`. Runner was not executed against the public service.
- Repository methodology references: `skills/skills-catalog.md`, `skills/code-quality-standards/SKILL.md` and `skills/webapp-testing-journey/SKILL.md` for evidence review and journey-based checks.
- [IRAS GST InvoiceNow requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement) and [e-Tax Guide, section 8](https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_invoicenow_requirement.pdf?sfvrsn=d2828aad_35).
- [IRAS completing F5/F8](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns), [filing due dates](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/due-dates-and-requests-for-extension) and [F7 corrections](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)). Confirm current requirements and entity-specific exceptions with the responsible tax adviser before reliance.
