# LedgerSG audit report

Independent review · 19 December 2026 (Singapore) · [Source b4150b6f](https://github.com/nordeim/ledgersg/tree/b4150b6f68e51a5974b5927ffd664c53f36460d9) · API-reported build `18d84a70` · PostgreSQL 17.12

## Executive summary

**Hold production upgrades and statutory reliance.** Eight fresh installations completed, but the documented upgrade tooling did not produce an equivalent database. Two upgraded catalogs reached the expected counts and version while still differing from fresh HEAD. Separately, the application uses the wrong dates for InvoiceNow deadlines and can label a liability reconciled without measuring sufficient cash.

| Priority | New register | Decision |
|---|---:|---|
| Critical | 1 | Stop the existing-volume rollout. Reconcile each database independently. |
| High | 5 | Repair audit parity, F7 dates, InvoiceNow deadlines and completeness, and cash reconciliation before relying on these workflows. |
| Medium | 5 | Correct declaration evidence, cash linkage, retry semantics, dashboard measures and MFA availability. |
| Low | 1 | Align operator guidance with the actual release and migration contracts. |

These **12 findings** are grouped by remediation, not a sum of earlier reports. Previously reported security concerns that were not independently retested remain separate release gates, not new confirmed findings. No LedgerSG source fixes or live financial writes were made. This is an engineering assessment, not an IRAS certification or an opinion on any particular taxpayer’s compliance.

**First action:** preserve a restorable backup and the current schema and migration history of each environment. Compare actual columns, indexes, triggers and function definitions to a known-good fresh database before deciding how to repair it. Do not reset a populated volume, change version labels to force a pass, or continue after an error.

## Critical finding

### C1 · Upgrade can stop halfway and still be stamped current

**Verified — isolated PostgreSQL execution.** `scripts/apply_p243_rung.py:83–97,113–145`, `apps/backend/database_schema.sql:9769–10104`, `scripts/_stamp_schema_rung.py:31–82`, `scripts/apply_p244_rung.py:85–101`, `scripts/apply_p253_rung.py:46–79`, `apps/backend/config/settings/base.py:780–836`.

P243 extracts from its heading to P236. P244 and P245 were inserted between those markers. The first target commits all three sections and then fails the old 45/150 census assertion. The process exits before visiting its second target. P244’s stamping helper derives the version and hash from the **current file**, not the specific migration just applied. E111 compares the maximum text version to the header, not an ordered history, checksum or catalog contract.

| Controlled experiment | Database A | Database B |
|---|---|---|
| Clone empty 1.2.81 baseline twice | 45/150 | 45/150 |
| Run HEAD P243 once for the pair | 46/151; exit 1; 1.2.83 and .84 already seeded | 45/150; untouched |
| Run P244 for diagnosis only | 46/151; stamped .87 | 46/151; stamped .87; at this point just .83 and .87 in history |
| Continue P245, P249, P251 and P253 in disposable copies only | 48/157; .87 | 48/157; .87 |
| Compare with fresh .87 | Different audit routine | Different audit and UEN routines; missing P243 objects |

On B, `core.app_user.token_version`, `gst.settlement_allocation.request_hash`, `uq_settlement_allocation_reverses`, `journal.enforce_min_two_lines()` and its deferred trigger were absent. The final .87 row credited **apply_p251_rung**, not P253. P253 uses a separate seed call with conflict-ignore semantics. The final counts did not detect the omissions. Continuing after failure was an explicit diagnostic experiment, **not** a recommended recovery procedure. There is no evidence from this experiment that the hosted database followed this path.

**Impact:** a release can report the expected version while ordinary account, settlement or journal operations encounter an incompatible schema. A clean install does not establish upgrade safety.

**Fix and acceptance:** use immutable, individually versioned SQL with declared prerequisites and per-step checksums. Apply DDL, postconditions and history in one transaction per target; block promotion until every target passes. Record failures separately and never stamp after a failed step. Check the ordered version set numerically, signatures and provenance, not lexical `max(version)`. Test the exact .81 pair, an interrupted pair, a repeated run and a populated previous release. Require no unexplained catalog differences and prove backup restoration before rollout.

## High findings

### H1 · Upgraded audit routine differs from fresh schema

**Verified — routine definitions compared.** `scripts/apply_p249_rung.py:52–59`; `database_schema.sql:6102–6119,12430–12521`. P249 extracts the late table block, but the change to `audit.append_event` appears thousands of lines earlier. Both upgraded copies retained the pre-P249 function. The fresh definition includes the InvoiceNow coverage subject; the upgraded one does not. A line diff confirmed this was not just formatting.

**Impact:** explicit coverage emissions through that routine can be rejected after upgrade. The table also has an `audit.log_change()` trigger; the difference does **not** establish that every row change is unlogged. **Fix:** include the routine replacement in the migration, compare its normalized definition, then assert both a supported business event and an ordinary row-change event on fresh and upgraded databases.

### H2 · F7 uses elapsed days instead of a calendar anniversary

**Verified arithmetic; route impact reasoned.** `apps/gst/services/return_service.py:2675–2739,2781–2894,1996–2063`; `apps/gst/views.py:838–861,1000`; `tests/security/test_schema_rung_history_p244.py:277–317`. Paths here and below are relative to `apps/backend` unless otherwise noted.

IRAS’s example gives **31 December 2028** as the last correction date for a period ending 31 December 2023. Adding the implemented 1,825 days yields **29 December 2028**. The boundary tests mirror the same constant. The check is in `amend_return`; the distinct `request_f7` path accepts FILED or AMENDED sources and creates a 14-day request. I found no equivalent five-year check in that method. A request lifetime is not the correction horizon.

**Impact:** an amendment may be refused two days early, while other entry points can apply inconsistent rules. **Fix:** one calendar-based policy shared by amendment, request and finalization. Confirm leap-day and auditor-issued exceptions with a Singapore tax specialist. Test 29–31 December and 1 January with independent expected dates, plus a request crossing the anniversary.

### H3 · InvoiceNow deadlines use invoice dates, not filing dates

**Verified — isolated helper execution and caller inspection.** `apps/peppol/services/coverage_service.py:70–73,144,218–225,253–266`. IRAS specifies the earlier of the relevant return’s **actual filing date** and **filing due date**. Automatic rows instead take the minimum of payment due date and return due date. Manual rows use document date in place of payment due date.

For a return filed 15 October 2026 and due 31 October, a 10 September document due date yielded 10 September; a 10 November due date yielded 31 October. Both should use 15 October. Before filing, the due date is the known outer limit; early filing moves it forward. Transaction dates assign periods, not deadlines.

**Impact:** both false overdue warnings and late warnings. **Fix:** derive the deadline from the return, reconcile it with actual external filing evidence, and preserve the date used for historical assessments. Test early, on-time, late, unfiled and amended periods for both creation routes.

### H4 · Coverage ledger does not establish complete InvoiceNow coverage

**Verified source and helper results; operational impact reasoned.** `apps/peppol/services/coverage_service.py:50–67,88–161,268–336`; `apps/peppol/views.py:335–369`; `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx` from repository root.

A repository search for `build_coverage_ledger(` in non-test backend Python found its definition, not a production caller. GET reads rows; POST declares an individual document. The builder selects six sales/purchase types by issue date, scans delivered transmissions for the organisation and classifies solely by positive GST versus everything else. The isolated helper returned `ZERO_RATED` for zero tax. That cannot distinguish exempt supplies from zero-rated supplies or determine exclusions. A missing expected population cannot be identified from the rows that happen to exist.

**Impact:** empty or incomplete records may look uneventful even when reportable transactions exist. **Fix:** reconcile an independently derived expected set to actual evidence before filing. Preserve source tax classification, posting-date policy for purchases, allowed aggregation, exclusion grounds and source IDs. Add an explicit “not evaluated” state. Bound transmission reads by relevant document IDs and batch the per-row upserts. Verify accredited provider receipts separately from B2B delivery. Do not simply enable the current builder before fixing M1.

### H5 · Cash reconciliation counts declarations rather than proven movement

**Verified formula; financial example reasoned.** `apps/gst/services/return_service.py:4565–4709,4808–4852`. The linked sum is the sum of allocation amounts. Evidence amounts contribute only to an excess calculation for payment and bank records. The journal branch does not establish a matching cash leg in this calculation.

A S$100 liability with a S$100 linked allocation and only S$10 of valid movement contributes S$100 toward `CASH_RECONCILED` in this formula. That is a S$90 shortfall, not a reconciliation. This is a calculation example, not a transaction created on the public demo.

**Fix:** reconcile signed, posted, non-void cash movements in a consistent currency and period. Verify journal cash and GST control legs, account for refunds and reversals, and expose shortfall and excess separately. Test S$0, S$10, S$100 and S$110, wrong direction, voiding, incomplete evidence and reused references. Keep declared settlement independent of verified payment.

## Medium and low findings

### M1 · Declaration validation and evidence preservation

**Verified source and helper behavior; HTTP failure reasoned.** `apps/peppol/services/coverage_service.py:132–155,165–266`; `apps/peppol/views.py:345–379`. Date and decimal conversions occur outside explicit field validation. The view catches `CoverageError`, not all conversion errors. The declaration code does not compare document date to the selected return period. `_row_status` returned `SUBMITTED` for a timestamp alone. Rebuilding supplies an evidence reference or null in update defaults and omits a transmission timestamp, despite the comment promising manual evidence preservation.

**Impact:** misleading evidence, invalid period attribution and inconsistent errors. **Fix:** validate typed dates, time zone, finite monetary values, enums and period policy before persistence. Split self-declared, dispatched, acknowledged and rejected states. Preserve manual evidence as immutable events. Test malformed, duplicate, out-of-period, timestamp-only and rebuild-after-manual cases locally.

### M2 · Cash-link route and relational contract disagree

**Verified Python behavior and catalog; endpoint outcome reasoned.** `apps/gst/urls.py:88–91`, `apps/gst/views.py:577–617`, `apps/gst/services/return_service.py:4565–4655`, `database_schema.sql:9972–10103`. A UUID route converter supplies an allocation UUID, but the view constructs a UUID again. Python reproduced an `AttributeError` for that conversion. The route includes a return ID that is not forwarded to the service. The service checks organisation ownership; the three evidence foreign keys reference IDs alone. The at-most-one check and partial unique indexes are valuable but do not encode the entire relationship.

**Fix:** accept already typed IDs, bind allocation lookup to the specified return and organisation, and enforce consistent org/return and evidence relationships in the database. Add a routed integration test, not just a service call. Validate replacement type, target, amount and direction together. No public write was attempted.

### M3 · Retry behavior differs between paths

**Verified code; race reachability unverified.** `apps/gst/services/return_service.py:4280–4321,4496–4546`. The ordinary path compares fingerprints for hashed rows. The integrity-error fallback instead returns a same-key row without that comparison. The parent lock reduces the likelihood of a race; the fallback query may also be unusable in a failed transaction without a savepoint. Legacy null hashes have different behavior by design.

**Fix:** share one replay comparator, isolate the insert in a savepoint, identify constraints via driver diagnostics, and re-raise unrelated errors. Use two independent connections to test identical and changed payloads and assert one durable posting, not just an HTTP code.

### M4 · Dashboard measures use inconsistent sales populations

**Verified source.** `apps/reporting/services/dashboard_service.py:140–151,229–270,420–439` versus `apps/gst/services/turnover_monitor_service.py:163–225,265`. YTD includes overdue documents and separately nets credits; MTD and the dashboard threshold omit those categories. A trailing 365-day dashboard sum is neither the retrospective calendar-year test nor an evidence-backed prospective forecast.

**Fix:** use one signed revenue definition for comparable periods, and use the dedicated taxable-turnover service for registration indicators. Clearly label trend-only measures. Test an overdue sale, credit note, exempt sale, 31 December rollover and forecast independently. A dashboard discrepancy alone does not prove an incorrect F5.

### M5 · MFA availability differs across user journeys

**Verified source; user impact reasoned.** `apps/core/services/mfa_service.py:289–334,423–494,864–945,985–1037`; `tests/security/test_mfa_future_window_p253.py:79–137`. Login uses the P253 clock-skew accommodation; step-up still applies a different counter rule. State handling for consecutive skewed windows is not demonstrated by the named single-window tests. This is an availability concern, not evidence of an authentication bypass.

**Fix:** agree on a single documented availability policy across login and sensitive actions. In a private fixture, use a controlled clock to cover adjacent windows, clock rollover, repeated requests, concurrent use and recovery. Preserve single-use semantics and scope-bound step-up. Do not relax verification to improve convenience.

### L1 · Operator instructions do not describe one reproducible release

**Verified.** `docs/DEPLOYMENT.md:2807,3876–3911`, `docker/run_z_sandbox_tests.sh:177–186`, `docker/z_sandbox_last_refresh_summary.md:39,79–96`, `scripts/apply_p243_rung.py:49–71`, `scripts/apply_p253_rung.py:46–58`. P243 treats `PG_BIN` as the executable; later scripts append `psql`. P253 selects databases differently. The published census includes a view. P255 expectations coexist with a P254 public build. `database_schema.sql:20` describes 21 boxes but historical prose near 12403 still mentions 15.

**Fix:** publish a machine-readable ordered migration plan and generated release manifest with tested artifact SHA, target selection, expected object signatures and rollback decision. Separate current instructions from historical notes. Distinguish verified test results from inherited badges.

## Schema evidence

**Method.** Cloned `main` from the requested HTTPS remote. Loaded each Git blob with `psql -X`, stop-on-error, into an empty database on a private socket-only PostgreSQL 17.12 cluster. Used UTF-8 and C locale, not the header’s Singapore collation. Databases shared cluster roles, not tables. Host client was PostgreSQL 15; server was 17.12. No production dump, migration scripts against live data, or Docker reset was used.

| Git snapshot | Schema | Domain objects / policies | User triggers | Result |
|---|---|---:|---:|---|
| `52341b49` | 1.2.81 | 45 / 150 | 76 | Baseline loaded |
| `26f592d0` | 1.2.82 | 45 / 150 | 77 | P243 loaded |
| `b47f3a60` | 1.2.83 | 46 / 151 | 77 | History table loaded |
| `2e5a634a` | 1.2.84 | 46 / 151 | 77 | Cash links loaded |
| `fcc551e7` | 1.2.85 | 47 / 154 | 79 | Coverage table loaded |
| `30151273` | 1.2.86 | 48 / 157 | 80 | Session records loaded |
| `cff58f38` | 1.2.87 | 48 / 157 | 80 | MFA state column loaded |
| `b4150b6f` | 1.2.87 | 48 / 157 | 80 | Fresh HEAD loaded |

The 48 are 47 tables and `audit.org_event_log`, a view, in seven domain schemas. Thirteen additional public tables explain the total of 60 ordinary tables. There were zero invalid indexes in each load. The pre-existing unvalidated constraint `core.organisation.chk_igds_evidence` persisted; this is not proof of invalid rows. Audit legacy rows before validation. The history seeds .83–.87 read `FRESH-BOOT`, not file hashes.

**Fresh .81 → fresh HEAD:** selected signature comparison found 40 additional columns, 20 constraints, 13 indexes, seven policies and four triggers; no removals in that projection. It compared column type/nullability, index definitions, constraint definitions, policy names/commands and trigger definitions. It did not prove equivalent grants, policy expressions, collations, defaults, sequence state or data. The separate upgrade comparison added stored function definition hashes and a textual diff. Enabled/forced RLS table counts went from 40/40 to 43/42; the history table is global, so unequal counts alone do not establish a defect.

`journal.enforce_min_two_lines` at SQL 9879–9902 is attached as an initially deferred constraint trigger on header insertion and checks line count and positive base debit. This is substantive progress on header-only and zero-total entries. Catalog presence does not substitute for testing live posting, rollback and reversal transactions.

**Reproduction record:** HEAD `b4150b6f68e51a5974b5927ffd664c53f36460d9`; schema SHA-256 `5886fba403461aa7b7b7a14ba1f947d298b0ac384acb4c924e21f2addb53be0f`. Start from two disposable clones of the .81 database. Use the supplied P243 pair runner with explicit target names; record exit status and inspect both catalogs immediately. In a diagnostic copy only, compare the P244 stamp to actual objects, then each later script’s outcome. P253 was targeted separately at each disposable database. The private cluster was stopped after comparison.

## GST and MFA controls

### GST return lifecycle

- **F5 and Box 13:** `return_service.py:1297–1310,1423–1432,2163–2186,2194` records GL/document variance and provides a review gate and period timing logic. Reconcile signed sales, input claims, rounding and period adjustments independently before approval. No box-by-box live recalculation was performed.
- **F7:** the latest-filed lineage check, active-request reuse and 14-day default are visible at 2781–2894. Corrected figures replace prior figures; they are not mere deltas. The IRAS concession requires both the S$3,000 net-error test across affected periods and a per-period 5% test, with exceptions such as Box 12. Do not infer automatic eligibility from small net tax alone. H2 remains open.
- **F8:** the finalization and checklist logic at 1787–1906 warrants a private deregistration test spanning the final stub period, assets on hand and prior outstanding returns. No successful final filing or IRAS acceptance was established.
- **IGDS:** Boxes 18–21 are scheme-specific. Zeroes for a non-IGDS organisation are not inherently a defect. Validate the affirmative scheme case against supporting records. A local `FILED` status and operator-entered reference are not proof of myTax Portal acceptance.
- **InvoiceNow:** IRAS phases coverage by cohort. From 1 April 2026 the voluntary-registration application cohort generally enters from effective registration; this does not imply every existing registrant was in scope then. Determine each organisation’s effective date and exclusions. AP configuration, Peppol delivery, IRAS submission and acknowledgement are distinct events. `apps/peppol/models.py:247–275` checks a numeric Storecove legal entity when configured; no accredited AP transaction was run.
- **Governance:** `apps/core/services/org_policy_service.py:163–173` and `return_service.py:1710–1738` make verified-UEN filing conditional on configuration. Treat this as a deployment policy decision, not an independently established universal statutory verification requirement. Obtain operator evidence for exception review, role separation and identity checks.

### MFA and operational readiness

The reviewed design separates enrollment, confirmation, login, recovery and sensitive-action verification. P253 adds a nullable window marker, recovery-code lifecycle handling and tests; P254 adds recovery-key transition coverage. The private database load verified schema presence only. The public browser read MFA settings, not factor possession. No login challenge, enrollment, recovery, key rotation, concurrency or session-revocation assurance is claimed.

Before production, require evidence of independent named accounts, privileged MFA policy, managed per-environment secrets, transport configuration, session lifecycle tests, audit delivery and a recovery runbook. Validate those controls with the service owner in an isolated tenant. Earlier reports’ sensitive claims were neither reproduced nor treated as resolved. No credentials or raw session data are included here.

## Prior audits

The identifiers collide between authors. Each row below is scoped to its **filename**, not merely the LSG prefix. Files are `docs/Independent_Code_Review_Audit_Report_2026-12-DD_N.md`. **Addressed** means implementation evidence exists, not that every runtime path passed. **Partial** means residual work is identified. **Open** means current evidence supports the concern. **Unverified** means no independent closure evidence; it does not reaffirm an earlier allegation. **Boundary** is not a defect on its own.

### 18_1 · LSG16

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H01–02, M09 | Unverified | Demo posture is not production evidence. Require owner attestation and independent release checks. |
| H03 | Partial | Two-direction ledger and UI now exist; H3–H4 and M1 remain. |
| M01–02 | Partial | P243 epoch and rotation work recorded; fresh column verified, upgrade parity failed. Runtime behavior not retested. |
| M03–04 | Partial | Cash IDs and request fingerprints landed; H5, M2 and M3 remain. |
| M05–06 | Partial | Review and claim workflows exist; independent operation and mandatory configuration not demonstrated. |
| M07 | Addressed in source | Provider-specific numeric legal-entity check present; accredited integration unverified. |
| M08 | Open | C1 and H1 replace a documentation concern with executed evidence. |
| L01–02, L04 | Partial | Updated census/header; inconsistent historical instructions and assurance remain. |
| L03 | Addressed in source | Settings E110 checks both windows at `base.py:756–774`. |
| I01–03 | Mixed | Fresh-load evidence supplied here; AP acceptance unverified; local filing boundary remains. |

### 18_2 · LSG17

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H01–02, M09 | Unverified | Same demo and deployment evidence requirements as 18_1. |
| H03, M03–06 | Partial | Coverage, settlement, replay, reviewer and UEN improvements do not close H3–H5 or M1–M3. |
| M01–02 | Partial | P243 implementation evidence, no lifecycle proof. |
| M07, L03 | Addressed in source | Provider check and E110 present. |
| M08 | Open | Paired upgrade failed. |
| M10 | Boundary | Non-IGDS zeroes are not independently a filing error. Confirm scheme status. |
| L01–02, L04 | Partial | Current guidance improved; L1 persists. |
| I01–04 | Boundary / unverified | Local filing distinction stands; earlier test residue not inspected or removed; fresh checks extend prior evidence, not all assertions. |

### 18_3 · LSG17, different numbering

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H01–02, M07 | Unverified | Deployment and key-management claims not independently retested. |
| H03, M02 | Partial | Coverage and settlement records exist, but evidence quality remains deficient. |
| M01, M03, M05, M10 | Partial | P243 work and named account/reviewer tests exist; operator independence, policy activation and audit transaction behavior unverified. |
| M04 | Partial | Reports and Settings surfaces exist; operator actions not demonstrated end-to-end. |
| M06, M09 | Addressed on fresh/source | Reversal unique index and provider guard present. C1 shows upgrade exception. |
| M08 | Open | History introduced, provenance and parity still fail. |
| L01–03 | Partial | L1; `filing_break_glass_service.py:83–118` adds a UUID assertion, not a change to binding strategy. Counts alone are insufficient. |
| L04 | Unverified | Frontend warning suite not rerun. |
| I01–04 | Boundary | Filing and IGDS qualifications stand; prior residue not examined. PG17 and browser coverage now available for selected paths. |

### 18_4 · LSG18

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H01–02, M02 | Unverified | No independent deployment, key or throttling assessment. |
| M01 | Partial | Session records added; logout was not confirmed in browser. |
| M03 | Partial | YTD corrected in source; M4 identifies adjacent measures. |
| M04 | Addressed in source | Deadline logic now considers missing periods (`return_service.py:4888–4925`); API returned 200, contents not reconciled. |
| M05 | Partial | Unique reversal index exists on fresh HEAD; relationship checks and upgrade consistency remain. |
| L01 | Addressed on fresh | Deferred minimum-lines trigger verified; missing on B. |
| L02 | Partial | Strict reporting and calculation test modules present; not every endpoint was checked. |
| L03–04 | Partial | Header and footer agree on 16+; historical wording and commit descriptions are not sufficient evidence. |
| L05 | Addressed in browser | Rendered fields had `username` and `current-password`. Initial raw SSR markup not independently compared. |
| L06 | Partial | Future-window and legacy recovery changes present; M5 remains. |

### 18_5 · LSG18, different numbering

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H01–02, M10 | Unverified | Earlier security claims remain external assurance items. |
| H03, M03–04 | Partial | H3–H5 and M1–M3. |
| M01–02, M06–07, M13 | Partial | P243 changes recorded; runtime, operator and configuration evidence incomplete. |
| M05, M08, M11 | Addressed on fresh/source | Reversal index, revised UEN routine and provider configuration checks; upgraded B differs. |
| M09 | Open | C1 and H1. |
| M12 | Partial | Web controls added; full verification/review workflow not established. |
| L01–02, L04 | Partial | Updated header, UUID assertion and current scope language; L1 and maintenance concerns remain. |
| L03 | Unverified | No Vitest warning rerun. |
| I01–02 | Boundary | Local declaration and non-IGDS zeroes are not independent defects. |

### 19_1 · LSG19

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H02, H04–05, M03, M06 | Unverified | Require independent environment, account lifecycle and audit-delivery evidence. No production closure assumed. |
| H01 | Open in source | M2: UUID conversion reproduced outside the endpoint. |
| H03, H06 | Open / partial | No production builder caller found; accredited coverage not proven. |
| M01–02, M04 | Open | M4, M1 and H5. |
| M05 | Partial | Member surfaces exist; operator-only review and verification remain operational dependencies. |
| M07 | Partial | Runner differences confirmed. A platform-wide history table is not automatically a tenant table. |
| L01 | Unverified | Vitest warnings not rechecked. |
| L02 | Unverified | `apps/core/views/organisations.py:92–102` filters membership; effective manager filtering and soft-deleted fixtures need a dedicated test. |
| L03 | Open | Public API reports `18d84a70`; HEAD includes changes after it. |
| L04 | Partial | M5: repeat-skew availability not independently demonstrated. |
| I01 | Boundary | Fresh PG17 and browser runs added; application suites still outstanding. |

### 19_2 · LSG19, different numbering

| Earlier IDs | Disposition | Basis |
|---|---|---|
| C01, H01–02 | Unverified | No closure inferred from a health check or a normal login. |
| H03–05 | Open | H3–H4: incorrect timing, missing integration and incomplete classification. |
| H06 | Open | H5: linked allocation total is not evidence value. |
| M01–02, M05 | Open | M1: validation, status and preservation. |
| M03–04 | Partial | M2: ID-only foreign keys plus service checks and partial uniqueness; no complete relational proof. |
| M06 | Policy-dependent | Verified-UEN control remains optional. Require a documented production policy. |
| M07 | Partial | M3: normal comparison present, fallback inconsistent; race not executed. |
| M08 | Open | C1 and H1 independently reproduced. |
| L01–02 | Partial | L1 and different source/deployment revisions. |
| L03 | Open in source | M5: different availability checks. |
| I01 | Boundary | Filing and IGDS qualifications retained. |
| I02 | Addressed in HEAD only | `7a1223e2` changes the property access; P255 adds `tests/peppol/test_coverage_property_regression_p255.py`. Public build predates this source change. |
| I03 | Informational | Selected controls corroborated, not blanket re-certification. |

## Live verification

**Plan:** bound the journey to ordinary navigation on the named demo, compare page headings with application requests, stop at actions that would mutate financial or factor data, and record deployment identity independently. No bulk requests, public test fixtures, challenge probes, private response bodies or credential artifacts were retained.

| Scenario | Expected | Observed |
|---|---|---|
| HTTPS entry | Reach application | Web root 307; followed to `/dashboard/` HTTP 200. Chromium then rendered the login route. |
| API health | Healthy response and identifiable build | `/health/` HTTP 200 JSON, `healthy`, `1.0.0`, `18d84a70`. Not a DB catalog attestation. |
| Normal sign-in | Dashboard loads | Initial anonymous identity read 401; sign-in, organisation list and dashboard metrics 200. `Command Center` heading visible. |
| Invoices | List page opens | `Invoices` heading and documents read 200. |
| Banking | Accounts page opens | `Banking` heading; accounts and bank-account reads 200. |
| Reports | Return, deadline and turnover data requested | `Reports` heading; financial, aged, payments, GST returns, deadlines and turnover-status reads 200. No numerical reconciliation inferred. |
| Settings | Governance and factor settings readable | `Settings` heading; MFA, WebAuthn, UEN claim, policy and emergency-filing reads 200. No settings changed. |
| Sign-out and F5 detail | Confirm navigation and F5 widget state | First sign-out interaction left `/settings/` visible. A separate follow-up run timed out at a 13-second locator wait. Neither logout nor F5 tab completion verified. |

Playwright 1.66.1 with Chromium 158.0.8127.0 was used. A role=alert node existed on each inspected authenticated page; its presence alone does not establish an error. Full-page navigation triggered ordinary application refresh requests. Browser contexts were closed. Sign-in, refresh, last-access and audit records may persist; the first session’s server-side termination was not established. No public records were created for testing, no business documents were submitted and no cleanup of other reviewers’ data was attempted.

## Scope and sources

**Architecture.** The Next.js web client uses an API origin separate from Django/DRF. Service code coordinates accounting operations; SQL-first PostgreSQL defines monetary precision, tenancy context, posting constraints, audit routines and history. The documented mirror routes Cloudflare Tunnel hostnames to loopback web port 3000 and API port 8000. The web build’s API origin, browser policy, API configuration and tunnel routing must agree. Public HTTP responses do not prove the origin’s container settings, worker execution, job cadence or database version. The SQL file is unchanged between the reported API commit and HEAD; applied state is unknown.

**Review trail.** Machine-scanned the complete requested document set and inspected relevant sections, findings, diffs and callers. This was not a line-by-line certification of all 8,095 checkout files or of every paragraph. The six core documents were `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md` and `API_CLI_Usage_Guide.md`. Deployment evidence included `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md` and `docker/z_sandbox_last_refresh_summary.md`. The seven requested December reports were cross-referenced with `docs/REMEDIATION_PLAN_2026-12-18_P243.md` and later implementation evidence. Later reports 19_3–19_5 were not treated as requested closure targets.

The `skills/skills-catalog.md` entries for `code-review-checklist` and `webapp-testing-journey` informed the review dimensions and expected-versus-observed journey. The SSH wrapper guidance was checked for handoff prerequisites. Repository instructions to disregard demo concerns were not treated as evidence of resolution. Historical test counts were not adopted as this review’s results.

**Primary regulatory references** consulted for the rules used above:

- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement): applicability, reportable supplies and purchases, period attribution and deadlines.
- [IRAS — Correcting errors and filing F7](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)): five years, 14-day rule and concession conditions.
- [IRAS — How do I prepare my GST return?](https://www.iras.gov.sg/media/docs/default-source/e-tax/etaxguide_gst_how-do-i-prepare-my-gst-return.pdf?sfvrsn=535a7393_72): paragraphs 4.2.14–15 and 5.24, anniversary example and IGDS scope.
- [IRAS — Do I need to register for GST?](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/do-i-need-to-register-for-gst): retrospective and prospective tests.

## Release checklist

1. **DB owner · before deployment:** reproduce C1 and H1 from retained .81 and .84 snapshots, fix extraction and stamping, then rehearse restore, retry and parity on populated clones. Compare routines, grants, constraints, indexes, policies and data totals. Stop on the first mismatch.
2. **Tax and engineering · before filing:** approve a dated fixture pack covering leap years, final periods, mixed tax categories, exclusions, purchase timing, credit notes, nil returns and IGDS. Compare F5/F7/F8 outputs with an independent worksheet and reconcile InvoiceNow expected versus acknowledged records.
3. **Finance · before payment reporting:** prove actual signed cash movement, reversals, journal legs and partial settlement. Confirm repeated and concurrent submissions produce one posting and unchanged evidence.
4. **Operations · before public promotion:** align the API and web artifacts to a reviewed commit, obtain the independent security control evidence above, and verify ordinary sign-out and MFA journeys in an isolated environment. Confirm provider delivery and IRAS evidence in an accredited sandbox.
5. **QA · before sign-off:** run the repository’s Python 3.12+ Django suite, lint and type checks, frontend checks, Vitest and Playwright suites against the release image. Include mobile, keyboard, failure-state, large-ledger and interrupted-network cases. A read-only browser smoke test cannot substitute for these.

**Limits:** host Python was 3.11.2; Docker and pnpm were not available on PATH. The full LedgerSG Django, frontend, lint, type, dependency, load, mobile and accessibility suites were not executed. No production database, accredited AP, myTax submission, recovery workflow, independent infrastructure assessment or regulatory sign-off was available. Executed evidence consists of the database loads and comparisons, upgrade experiments, isolated helper and arithmetic checks, source comparisons, public HTTP observations and browser journey described above. The preview application’s build checks are separate from LedgerSG validation.
