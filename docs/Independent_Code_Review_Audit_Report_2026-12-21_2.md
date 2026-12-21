# LedgerSG — Code review & audit

21 December 2026 · Independent engineering assessment · Singapore GST · Audit-only, no application fixes

## Overview

**Release decision: Hold production sign-off.** Fresh PostgreSQL 17 installation succeeded. The upgrade reached the same version but produced a different audit writer. A separate failure test showed that an upgrade can report success after a database error. InvoiceNow coverage still does not reliably determine which period or business is in scope.

**12 findings: 0 Critical, 4 High, 5 Medium, 2 Low, 1 Informational.** Counts cover this review's deduplicated findings only. Zero newly classified Critical findings is not clearance of earlier deployment concerns. Keep the public mirror synthetic-only. Do not rely on a green coverage banner, version number or test badge as certification.

**Baseline:** [nordeim/ledgersg](https://github.com/nordeim/ledgersg/tree/edbccc111f4b4b72ad35422ae2e1751d6f6965f7), main at `edbccc111f4b4b72ad35422ae2e1751d6f6965f7`. Last SQL change `59b9d2cb`, v1.2.96. Public API identified itself as `d3312859`; `git diff d3312859..edbccc11 -- apps` was empty. This does not prove identical images, configuration, data or live DDL.

**Method:** pin the revision and prior claims; compare SQL with the release instructions; execute private clean-install, upgrade and partial-failure scenarios; follow the MFA, return and evidence paths into the UI; compare with IRAS guidance; run normal demo journeys; classify remaining uncertainty. Verified means directly observed output or source fact, not necessarily end-to-end behavior. Reasoned means the described consequence follows from the code but was not reproduced in the running application. All source paths below are relative to the baseline. Backend module paths abbreviate `apps/backend/apps/`; SQL means `apps/backend/database_schema.sql`.

## Findings register

### DB-01 | High | Database | Verified | Upgraded audit writer differs from fresh installs

**Location:** SQL 6075–6083 and 13255–13366; `docs/DEPLOYMENT.md:4122–4129`.

**Evidence:** On `.89` upgraded through `.96`, the installed `audit.append_event` lacks `ORDER BY uo.accepted_at DESC, uo.created_at DESC`. It is present on fresh `.96`. P274's standalone block describes the change but replaces only the allocation function. Both databases report `.96` and 157 policies.

**Impact:** When fallback attribution sees multiple default memberships, upgraded volumes can select a different organisation for an audit event. This does not imply every event is affected. Even the new ordering needs a stable tie-breaker.

**Fix and test:** Database team: ship a forward repair for already-upgraded volumes, preserving ownership and grants. Compare installed function definitions and exercise duplicate, tied and null acceptance dates with synthetic memberships. Confirm explicit organisation attribution is unchanged.

### DB-02 | High | Migrations | Verified | Migration runner reports success after a failed stamp

**Location:** `scripts/_stamp_schema_rung.py:55–93,129–155`; `scripts/apply_p281_rung.py:123` and `apply_p282_rung.py:245`.

**Evidence:** On disposable clones, database A was ahead at `.96`; B had its history table temporarily renamed. P281 printed both an ordered-history refusal and a failed insert for B, then printed completion for both and returned exit code 0. The helper treats a failed history read as permission to continue. The caller looks for a phrase anywhere in combined stdout. The same test appears in P245/258/264/265/278/279/280/282; only P281 was fault-injected.

**Impact:** Automation can report a successful deployment with unknown provenance or divergent databases. DDL runs before this gate. A warning is not proof of convergence.

**Fix and test:** Release engineering: preflight every target; distinguish ahead, absent, unreadable and failed per database using typed results. Require all postconditions before success. Test both database orders, interrupted restart and a genuine already-ahead pair. Preserve the first application record on replay.

### GST-01 | High | GST returns | Verified | InvoiceNow coverage can land in the wrong quarter

**Location:** `peppol/services/coverage_service.py:389–405,665–670,728–733,797–802`.

**Evidence:** Build, missing, extra and stale checks all select non-null tax point first and issue date only as fallback. IRAS uses issue date for invoiced supplies, permitted issue/posting treatment for invoiced purchases, and posting for other transactions. An invoiced sale issued 1 April with tax point 31 March is selected in Q1 instead of Q2 for coverage. The predicate is verified; this example is a reasoned fixture, not a live transaction.

**Impact:** All four internal checks can agree on the wrong population, leading to a wrong deadline even when the F5 calculation itself is right.

**Fix and test:** Tax engineering: separate the F5 tax point from the InvoiceNow transaction date. Record direction, chosen basis and source date. Share the selector across all four paths and test both quarter boundaries, credits and missing posting dates. Reconcile historical periods without rewriting filed evidence.

### GST-02 | High | Compliance | Reasoned | Applicability and statutory exclusions are incomplete

**Location:** `peppol/services/coverage_service.py:226–265,299–365,397–406,1194–1243,1628–1655`.

**Evidence:** The examined path selects by organisation, document type, date and status; it does not establish a phased effective date and exemption before classifying overdue rows. Access-point presence is reported separately. A synthetic positive-rate RC line reached STANDARD_RATED in the isolated classifier. ME mapped to ZERO_RATED. These cases demonstrate classifier behavior, not the upstream reachability of every code or that every ME purchase is excluded.

**Impact:** A business outside the mandate, or an excluded transaction inside it, can receive a misleading submission obligation. A voluntary transmission is not the same as a statutory obligation. IRAS distinguishes an entity registered solely due to reverse charge from an individual reverse-charge transaction.

**Fix and test:** Tax owner: maintain versioned applicable-from dates, registration basis, exemption and override evidence. Distinguish optional, unknown, excluded and mandatory. Route reverse charge, import permits, deemed supplies and specified exempt services using transaction evidence, not just rate. Test pre/post transition, overseas entity, RC-only and ordinary mixed portfolios.

### GST-03 | Medium | Reporting | Verified | Late and undated evidence disappear from totals

**Location:** `peppol/services/coverage_service.py:1231–1239,1490–1515,1551–1575`; `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:57–65`.

**Evidence:** Running the extracted functions with a single evidence reference and no timestamp returned TIMING_UNKNOWN and zero in every total. A timestamp after the effective deadline returned LATE_SUBMITTED with the same all-zero totals. The UI supports row badges but lacks these aggregate buckets.

**Impact:** The summary cannot be reconciled to the active rows. Late is not the same as missing evidence.

**Fix and test:** Add disjoint counters, expose them to clients, and assert that primary bucket counts sum to active rows. Exclude derived `never_submitted` from that sum. Test every status and mixed collections.

### UI-01 | Medium | Web app | Reasoned | Coverage can show a false all-clear and an old deadline

**Location:** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:344–387,438`; `peppol/services/coverage_service.py:1534–1550,1611–1622`.

**Evidence:** With no stale indicators and one unevidenced UNKNOWN_REVIEW_REQUIRED row, isolated backend output was review_required=1, declared=0 and never_submitted=0. The UI checks only the latter two after staleness, then claims every document has evidence or an exclusion. It displays the stored deadline, not `effective_deadline`. A synthetic early filing projected 21 December against a stored 31 December.

**Impact:** Review badges can contradict the banner; operators can see a later date than the one used to assess timeliness. No live filing was performed.

**Fix and test:** Give unresolved review a distinct banner before success; render the effective date first and label provenance separately. Add review-only, empty, late-only and early-filed manual component tests.

### DB-03 | Medium | Data retention | Reasoned | Archive writes and database rollback can diverge

**Location:** `core/services/retention_service.py:241–260,324–417`.

**Evidence:** The command checks existence, writes the final file, then deletes children and parent and writes audit evidence in a database transaction. A later database failure cannot roll back a filesystem write. A retry refuses an existing file. A partial write or concurrent command can also invalidate the existence check.

**Impact:** An archive can remain without a committed purge; an operator must reconcile it before retrying. This is not evidence that records were lost.

**Fix and test:** Serialize on the return, stage an exclusive durable export, verify it, and persist a resumable manifest before deletion. Recheck holds and child snapshot at commit. Simulate disk-full, duplicate workers, audit failure and restore. Never discard an existing archive simply to make retry succeed.

### FIN-01 | Medium | Settlement | Reasoned | Gross cash legs can overstate a net settlement

**Location:** `gst/services/return_service.py:5040–5090`.

**Evidence:** The helper now caps payments at matching bank GL credits and refunds at debits, rejecting reversed entries. It does not net opposite bank legs. A transfer crediting bank A 100 and debiting bank B 100 has zero net outflow but the helper can measure 100 for a payment if such an entry is admitted. The cash-account query also repeats per linked journal.

**Impact:** A journal link alone need not establish payment to the tax authority. The non-cash fix is real; this narrower scenario still needs an integration fixture.

**Fix and test:** Finance team: require settlement counter-leg or payment reference and signed net cash; reject pure transfers and reused evidence. Load cash account IDs once. Test fees, refunds, partial amounts, reversals and two-bank transfers.

### OPS-01 | Medium | Performance | Reasoned | Coverage reads still scale with the full period

**Location:** `peppol/views.py:378–410`; `peppol/services/coverage_service.py:367–631,756–884,1519–1623`.

**Evidence:** The read assembles all active rows then separately checks missing, extra and stale content. Build materialises document IDs and prefetches lines. Prefetch and content comparisons are improvements, but neither bounds the response. No production latency estimate was measured.

**Impact:** High-volume periods can consume disproportionate memory and extend the compute transaction. Different read snapshots can also disagree during a rebuild.

**Fix and test:** Paginate details independently of exact summary totals. Benchmark cold, unchanged and one-row-dirty 1k/10k periods with SQL count, peak memory, lock duration and p95. Compare generation IDs before showing success.

### OPS-02 | Low | Data integrity | Verified | Upgrade history mislabels the installation path

**Location:** SQL 13361–13364,13466–13469; `docker/run_z_sandbox_tests.sh:189–201`.

**Evidence:** Executing the two standalone upgrade blocks recorded `.90` and `.91` as fresh-boot with FRESH-BOOT checksums. Conversely the sandbox runner explicitly updates the current fresh-boot row to manual. Only the former was executed here.

**Impact:** Audit history cannot independently distinguish a fresh database from one upgraded using those instructions.

**Fix and test:** Separate DDL from fresh seeds. Record actual path, revision and applied script in immutable history. Make tests accept a genuine fresh installation without rewriting provenance.

### DOC-01 | Low | Documentation | Verified | Deployment guide assigns two changes to v1.2.92

**Location:** `docs/DEPLOYMENT.md:4049,4102,4119–4122`; SQL 13368–13469.

**Evidence:** The guide labels P275 and P278 as `.92` and directs the reader to a standalone `.92` section for P275. The executable P275 block is `.91`; the following `.92` seed alone does not apply P278 constraints.

**Impact:** Operators can skip a required step or run an unbounded tail containing later fresh-boot seeds. DB-02 increases the risk of missed errors.

**Fix and test:** Publish one ordered manifest with explicit range boundaries, expected predecessor and object checks. Derive runbook and CI from it. Exercise exactly the documented steps from `.89`.

### REL-01 | Informational | Assurance | Verified | Public health does not certify the deployed schema

**Location:** public health response; `docker/z_sandbox_last_refresh_summary.md:42,93–99`; `apps/backend/pyproject.toml`.

**Evidence:** Healthy database connectivity and API version 1.0.0 do not expose catalog equality. The reported SHA matches the refresh notes, not the later documentation HEAD. Django 6.0.11 and django-celery-beat 2.9.0 are pinned; the stated 6.1 blocker was not re-resolved here.

**Impact:** Neither version strings nor local FILED or Peppol delivery states prove regulatory acceptance or deployed readiness.

**Fix and test:** Attach a private deployment attestation containing image digests, database checks, effective settings profile, lock resolution and test evidence. Keep external acknowledgement references distinct from local state.

## Database schema

**Regression verdict: not equivalent.** The SQL-first architecture makes the installed PostgreSQL catalog the contract, not Django migration history. The frontend calls Django REST endpoints; services coordinate transactional return, ledger and evidence operations. Database checks, triggers, policies and the audit writer enforce independent invariants. A fresh-load-only test misses differences on retained volumes.

### Executed on PostgreSQL 17.12

1. Created a private Unix-socket-only cluster with separate databases. Loaded HEAD SQL and the pre-P274 schema from `03c0aa8c` with psql stop-on-error. Both succeeded. The predecessor contained schema defaults, not an imported tenant dataset.
2. Applied just the `.90` and `.91` standalone blocks at HEAD SQL lines 13255–13469. Cloned the upgraded database and ran the repository P278, P279, P280, P281 and P282 apply programs against the pair. Each returned zero. Both reached `.96`. Reapplying P282 returned zero; this does not prove all rungs replay safely.
3. Compared definitions in fresh and upgraded catalogs. The framework-excluding fresh census was 48 and policies were 157. Compared 857 non-system column keys (type, nullability, default, length, precision and scale), 188 indexes, 157 policy projections and 82 non-internal triggers: no differences on those projections. Of 295 constraint keys in the selected namespace range, only `audit.event_log.chk_event_log_action` differed textually: identical members, reordered MFA action literals. Of 38 selected ordinary function bodies keyed by signature, one differed: DB-01. Function and constraint selection used namespace OIDs above 16384 in this private cluster; counts are not portable completeness guarantees. ACLs, owners, comments, physical column order, data, every view and application-role execution were not proven equivalent.
4. Isolated failure test: new clone with unavailable history plus an ahead peer produced DB-02. No shared database was touched. Do not use a production volume for failure injection.

### Revision ledger

- **P274 · 7e74a9ec · .90:** freezes linked actor/time once evidence is attached. Trigger body matched after upgrade. Default-organisation audit writer did not. Standalone seed labels the upgrade fresh.
- **P275 · 1ca4a995 · .91:** content checksum and build version; one-shot manual evidence transition. Columns and selected trigger definitions matched. Older rows still need a measured rebuild and drift reconciliation.
- **P278 · dfc848e8 · .92:** ten statutory relationship restrictions. Wrapper postconditions succeeded; empty database did not exercise pre-existing orphan or deletion graphs.
- **P279 · 768456d0 · .93:** adds supersession metadata, active uniqueness and guarded transition. Test two simultaneous corrections and one transaction rolled back after retiring its predecessor.
- **P280 · 3919eb0a · .94:** adds mixed/unknown review categories. Classification improved; the summary still needs UI-01.
- **P281 · f37fce64 · .95:** eight component fields. Definition comparison passed. Require component sums to tie to source totals for discounts, partial tax evidence and reversals.
- **P282 · 59b9d2cb · .96:** derived retention date and legal hold, parent and child guard changes and backfill. SQL 973–983 and 10457–10482 use a five-year anniversary and database date. Service eligibility uses Singapore local date and permits equality. Before enabling purge, agree an inclusive last-retained day, align database time zone and test leap day, anniversary, midnight, hold and late corrections. P283/P284 add archival behavior, not a new schema number.

**Older upgrade:** Executing the isolated P243 extractor against HEAD returned 8,451 characters including two ALTER TABLE targets, a unique index and two function replacements. The previous zero-DDL symptom did not recur. P244 and P251 specify `.83` and `.86` and inspect stamp failures. This is not a populated `.81 → .96` rehearsal. Require a sanitized legacy snapshot, interruption before/after each stamp, restart, fresh-vs-upgraded semantic diff, grant checks and restore rehearsal before release.

## MFA & access

**Source assessment:** `core/services/mfa_service.py:215,301,435,513,881–969,972–1078,1233–1337` separates the login challenge from sensitive-operation freshness. Verification re-reads the confirmed factor under lock; the missing-device branch now raises `mfa_state_changed` rather than returning success. Login and step-up share replay handling. The freshness check compares the session identifier and time window and consults the scope. Privileged enrolment and the opt-in case are different paths. A successful password-only demo login is not evidence that an enrolled account can skip MFA.

**Business operations:** `gst/services/return_service.py:1959,2816,3478,4028,4327` contains calls for filing, amendment, registration and payment operations. `peppol/services/coverage_service.py:1278` requests step-up for correction. Review actor and session propagation at each API boundary. Do not infer universal enforcement from a service call alone.

**Outstanding acceptance tests:** On an isolated tenant with two sessions, complete enrolment and a normal challenge, revoke between the initial check and verification, and expect a typed restart without a session. Confirm one-time recovery consumption, lock and recovery transitions, freshness at TTL and TTL+1, session separation, logout, passkey cancellation and enrolment policy changes. Assert audit events and absence of partial business writes. The repository includes `tests/security/test_mfa_state_changed_p274.py`; it was not executed here.

**Membership:** `core/services/organisation_service.py:384–393` creates a default owner membership; `core/views/auth.py:453–457` demotes on explicit switching. `core/services/auth_service.py:433,938–946` resolves a default and separately lists accepted memberships. The organisation list has an active filter (`core/views/organisation*.py:97–110`), but it is not the same query as the membership list. Do not mark all duplicate/default or deactivation cases closed. Verify a one-default invariant under concurrent creation and consistent filtering across both routes.

**Deployment boundary:** Previous reports flag the public development profile and credential management. No signing-key tests, credential attacks, public configuration probes or exploit validation were performed. Treat previous deployment-critical issues as unverified and release-blocking for real data, not as newly confirmed incidents. Require owner evidence of isolated production settings, managed secrets, rotation and session invalidation, transport policy, trusted proxy mapping, redacted logs and access restrictions.

## GST returns

### F5, F7 and F8

- **F5:** `gst/services/return_service.py:1566–1579,2501,2629–2634` builds coverage at compute and again on filing. `_automatic_exclusion_reason` supplied nonempty reasons for OS and OP in isolated execution. Amount checks at `coverage_service.py:1026–1057` reject non-finite values, magnitude at or above 10^15 and over-four-place inputs. Exercise exact positive and negative NUMERIC(19,4) bounds, malformed payloads, period locks and duplicate submission in an isolated environment. No filed boxes were independently recomputed here.
- **F7:** `return_service.py:701,2035–2122,2797,2882–2937` distinguishes the request lifetime from the five-year correction horizon and checks the latter at filing. IRAS generally requires submission within 14 days of request and correction within five years of period end. Test day 14/15, an unexpired request crossing the five-year anniversary, 29 February, latest replacement lineage and authority-issued exceptions. Confirm revised full values rather than adjustment deltas. Do not apply F7 expiry to ordinary late F5 returns.
- **F8:** `return_service.py:3427–3643,3655–3883` handles final-period creation and retained-asset declarations. Require independent fixtures for deregistration cutoff, repeated creation, retained assets, Box 1/6 and source evidence. Box 13 warnings, IGDS support and F8 completeness are not certified by route presence.

### InvoiceNow and financial reporting

The deadline uses the earlier of actual filing and statutory due date. `config/settings/base.py:288` selects Asia/Singapore. An isolated aware filing at 20 December 16:04 UTC projected to 21 December Singapore date. Manual rows retain the original deadline for provenance. The displayed value must distinguish it from the effective date. P279 supersession narrows active rows and keeps predecessor links; review the correction and recovery steps before treating historical data as remediated.

`reporting/services/dashboard_service.py:256–317,481–505,579–608` uses base amounts net of GST with credit notes and overdue documents, and includes an overdue filing alert. The inclusive today-minus-365 through today interval covers 366 dates. Use this as a sales indicator, not a statutory registration decision. Confirm both retrospective taxable-turnover and prospective obligation rules with a Singapore tax practitioner. `apps/web/src/shared/schemas/dashboard.ts:12,72–74` now accepts UNAVAILABLE and degraded metadata.

**Acceptance boundary:** A local FILED status, manually entered reference, AP configuration or delivery event alone is not proof of IRAS receipt. Obtain acknowledgement evidence and reconcile it to the period, document set and ledger in an authorised test environment. This assessment is not a legal opinion, IRAS accreditation or assurance of PDPA compliance.

## Prior audits

Each round refers to `docs/Independent_Code_Review_Audit_Report_2026-12-20_N.md`. IDs below omit the report's common prefix. **Addressed** means a corresponding source change or narrow check, not a certified live fix. **Partial** includes unresolved subcases. **Open** means the concern remains supported here. **Unverified** means there was no adequate independent retest, not that the original assertion is true. Grouped entries retain distinct IDs to avoid counting the same defect eight times.

### Round 1 · 10 findings

- **Addressed:** GST-01 OS/OP reasons; GST-03 Singapore dates; DB-01 attribution guard; UI-02 degraded schema.
- **Partial:** GST-02 effective dates vs UI-01; UI-01 stale gating vs review-only banner; FIN-01 journal amount vs FIN-01 here; FIN-02 rolling sales is not a registration decision; OPS-01 prefetch does not bound work.
- **Open:** GST-04 cohort decision, see GST-02 here.

### Round 2 · LSG26

- **Addressed:** H04 date; H06 supersession; M01 attribution; M02 missing factor refusal; M03 review markers and components for mixed or missing evidence. Test partial evidence separately.
- **Open:** H01–H03 population, mandate and exclusions; M04 runner rewrite; M08 framework upgrade not established.
- **Partial:** M05 retention improved, DB-03 remains; L02 runbook drift. **Unverified:** H05 public profile, M06 adjustment workflow, M07 branch controls, L01 repository metadata.
- **I01–I03:** external acceptance remains outside scope, catalog comparison produced DB-01, full historical test counts were not reproduced.

### Round 3 · CRIT / HIGH / MED

- **Addressed:** CRIT-01 extractor executed; HIGH-01 OS/OP; HIGH-02 refund sign logic; HIGH-03 explicit P244/P251 versions; MED-02 NA/ME mapping changed; MED-03 amount bounds; MED-05 base currency; LOW-01 default target excludes FILED, AMENDED and EXPIRED (`peppol/views.py:473–517`).
- **Partial:** MED-01 web parity; MED-04 bank currency and journal caps present but FIN-01 remains; MED-06 framework path still pinned, live policy unverified.
- **Unverified:** CRIT-02 and HIGH-04 deployment claims; LOW-02 web lint. INFO-01 external receipt boundary and INFO-02 environment limitations remain material.

### Round 4 · LSG24

- **Addressed at source:** H04 tax-code separation, M06 five-year recheck alongside request lifetime. L02 prior F5 resolutions not independently box-tested.
- **Partial:** H01 early-filing projection and history; H02 linked vs reconciled amounts; H03 extraction vs mixed stamp failure; H05 active list vs membership; M01 evidence timing; M02 turnover and degraded readings; L01 documentation parity.
- **Unverified:** C01 and M05 public deployment, M03 real AP onboarding and M04 two-session revocation. I01 narrowed by real PG17 and browser execution, not external submission.

### Round 5 · R16

- **Addressed:** H01 OS/OP; H02 overdue alert; M03 attribution; M04 missing factor restart. L03 original trigger cause addressed, general error UX unverified.
- **Open:** H04 population; **Partial:** H05 date display, H06 green state, H07 journal cash, M02 default uniqueness, M05 registration interpretation, M07 scale.
- **Unverified:** C01/H03 public profile, M01 proxy identity, M06 repository controls, L01 demo hygiene and L02 prior console noise. No demo cleanup attempted.

### Round 6 · H01–L01

- **Addressed:** H01 OS/OP, M01 link freeze, M03 date conversion, M04 absent-evidence review, L01 UNAVAILABLE.
- **Open:** H02 period, H05 applicability, M06 migration assurance. **Partial:** H03 manual projection vs rendered value, H04 incomplete summary, M02 journal proof, M05 timing badges vs missing totals, M07 scale.

### Round 7 · LSG27

- **Addressed:** H02, H06, H08; M01–M03, M08. These map respectively to exclusion reason, Singapore date, supersession, attribution, device state, review categories and degraded dashboard.
- **Open:** H03–H05 scope and date basis; M05 migration provenance. **Partial:** H07 manual deadline, H09 journal evidence, M04 timing, M06 retention, M07 scale, M09 turnover, M11 summary. L01 subtitle now describes actual filing vs statutory due date; L02 runbook remains inconsistent.
- **Unverified:** C01/H01 deployment, M10 adjustment posting, M12 branch controls, L03 metadata. I01–I04: authority evidence, upgrade proof, test evidence and dependency limits remain distinct; this run establishes only the evidence described here.

### Round 8 · AUD

- **Addressed:** C01 extractor; H01 OS/OP; H03 local date; M01 attribution; M03 device race refusal; L01 degraded dashboard.
- **Open:** H02 population; M02 mixed stamp failure reproduced. **Partial:** H04 correction and projection vs display, H05 green state, H06 cash evidence, M04 scale, M05 registration, M06 manual validation remains dictionary-based (`peppol/views.py:424`), L03 upgrade proof missing historical population and IGDS rehearsal.
- **Unverified:** C02 deployment, L02 web warnings and L05 old shared fixtures. L04 external acknowledgement boundary remains.

## Live scenarios

**Topology reviewed:** `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md` and `docker/z_sandbox_last_refresh_summary.md`. The documented sandbox uses separate Cloudflare Tunnel web and API hostnames, web on 3000 and API on 8000. The browser API origin is built into the web client. Development data and the test database have different roles; the runner changes migration provenance. A public health check does not prove the origin settings, background workers or tunnel configuration. No wipe, refresh or sandbox runner was executed.

### Executed journeys · 21 December 2026 UTC

1. **Availability — Verified.** GET [web root](https://ledgersg.jesspete.shop/) returned 307. Following redirects returned 200 at `/dashboard/` for the HTML shell. GET [health](https://ledgersg-api.jesspete.shop/health/) returned 200, healthy, database connected, version 1.0.0 and build d3312859.
2. **Anonymous browser — Verified.** Chromium reached the login screen with a dashboard redirect. Initial auth/me was 401 in the unauthenticated browser. HTML shell success alone is not an authenticated dashboard. A CSP-related failed request and an aborted request were observed, not attributed to a specific feature.
3. **Returning demo user — Verified.** Normal sign-in returned 200. Organisation, dashboard metrics and invitations reads returned 200. Command Center appeared. An initial reports click did not establish a page change within the observation interval; direct navigation in a second normal session did render Reports with F5 text. A Settings route observation lacked a heading, so Settings is not marked passed.
4. **Account and tax review — Verified.** Using the second browser session for same-API reads: auth/mfa returned 200, enabled=false and pending=false. Auth organisations returned a results/count envelope. GST returns for the dashboard's organisation returned 200, one result on the observed page, COMPUTED. No inference about all organisations or periods. No credentials, raw response records, identifiers or tokens are included here.
5. **Not executed:** Enrolment, revocation, return creation, recomputation, filing, corrections, settlement, destructive operations, authority transmission and cross-tenant probing. Normal login can create session and audit records. No business-data mutations requested. Browser contexts were closed; server-side session invalidation was not tested.

### Required controlled E2E before release

Use an isolated, restorable tenant and test access point. Establish a clean baseline and actor roles. Create sale/purchase pairs across quarter boundaries, OS/OP, mixed and unknown evidence. Independently calculate expected boxes and coverage. Compute, review with one actor, file locally with another after step-up, and reconcile early filing across Singapore midnight. Correct via F7 and exercise deregistration via F8 on a separate fixture. Check signed payments, refunds and journals against bank and ledger. Assert one effective declaration after simultaneous corrections, unchanged filed evidence, reproducible export, and hold-safe recovery after an interrupted archive. No real submission without a separate authorised process.

## Verification & sources

**Scope ledger:** The 20 named source, deployment, catalog and prior-report documents were scanned programmatically in full with targeted manual review, not a line-by-line human review of all 26,734 lines. Architecture references: `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`. Applied the fixed-point/specification split from `skills/code-review`, checklist dimensions from `skills/code-review-checklist` and source/test separation from `skills/code-quality-standards`, located via `skills/skills-catalog.md`. No repository instructions were treated as authorisation to operate infrastructure.

**Verification limits:** PostgreSQL execution, browser journeys and isolated Python functions were independent checks. The function harness used selected AST definitions, synthetic row objects, a stub query provider and Asia/Singapore clock; not Django integration. Python 3.11.2 parsed 203 of 205 backend app Python files; `gst/serializers.py:824` and `gst/services/return_service.py:3321` failed under that unsupported interpreter. Project minimum is 3.12. Ruff 0.17.8 with Python 3.12 target E9 checks passed. No compatible Django runtime, full pytest, Docker, frontend Vitest, LedgerSG frontend type/build, live catalog access or external authority certification was established. No prior suite totals are claimed as this run's results. The report viewer is separate from LedgerSG.

**Reproduction contract:** Use a non-production PG17 cluster and the exact pinned revisions. Compare `pg_proc.prosrc` by regprocedure signature and `pg_get_constraintdef`, `pg_get_triggerdef`, `pg_indexes`, `pg_policies` and `information_schema.columns` by logical identity. Do not normalize away function bodies. For GST row tests provide a stored due date, earlier aware filing date and one active row at a time: reference without timestamp; late timestamp with reference; unknown supply without evidence. Expect one primary count per row, no green state for unresolved evidence, and a visible effective date. Retain before/after catalogs and browser assertions in private CI with synthetic data.

**Release sequence:** (1) resolve DB-01/02 and DOC-01, then rehearse populated upgrade and restore; (2) obtain tax-owner approval for GST-01/02 and run the controlled accounting scenarios; (3) reconcile counts and deadlines, test net settlement and archive recovery; (4) verify production configuration independently and attach current dependency, test and performance evidence. Until then the decision remains hold.

### Primary regulatory references

- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement) — mandate phases, exemptions, transaction dates and earlier-of submission rule.
- [IRAS — InvoiceNow FAQ](https://www.iras.gov.sg/docs/default-source/uploadedfiles/gst/frequently-asked-questions-for-gst-invoicenow-requirement.pdf?sfvrsn=fb2849aa_31) — reverse charge and scope examples.
- [IRAS — Correcting errors in GST returns](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)) — F7 lifetime, five-year boundary, revised values and concession.
- [IRAS — Keeping records](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/invoicing-price-display-and-record-keeping/keeping-records) — at least five years and retrievable supporting records.

Regulatory comparisons used published IRAS search extracts available during the assessment. Recheck current effective guidance and entity-specific conditions before release.
