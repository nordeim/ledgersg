# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive and Live-Evidence Report

| Field | Value |
|---|---|
| Repository | `https://github.com/nordeim/ledgersg` |
| Audited `main` HEAD | `976b74e2b6bfd4f2bdf9da9951753ff6ac8483b1` |
| Application wave | P353 |
| Schema | v1.2.109; no schema-file change after P338 |
| Mode | Audit / review only; no upstream source, account, deployment or GitHub setting changed |
| Release verdict | **NO-GO for production, real taxpayer/customer data, statutory books or production GST/InvoiceNow reliance** |

> **Evidence boundary.** Source was inspected through GitHub raw files and APIs at the named HEAD. This environment did not provide a local checkout, PostgreSQL/Docker runtime, arbitrary authenticated HTTP client or executable browser session. Public unauthenticated GETs and primary IRAS pages were observed directly. Authenticated E2E, full suites and a fresh schema load were not executed here. Earlier audit results and repository manifests are labelled **Project-reported**, never represented as new execution.

## 1. Executive summary

This review contains **28 deduplicated findings: 0 Critical, 7 High, 13 Medium, 5 Low and 3 Informational**. No new Critical finding is asserted without fresh proof of effective live key equality. Seven High findings block production:

1. public development/key custody;
2. current IRAS form labels and missing 2027 SCTP reviewer model;
3. Regulation 34 computation using the regulation 33 numerator;
4. missing InvoiceNow cohort/exemption decisions;
5. InvoiceNow period membership using the F5 tax-point clock;
6. incomplete filed-GST/GL reconciliation; and
7. residual service-profile key/proxy parity.

The SQL-first schema remains the strongest component. The v1.2.109 rung is coherent and no schema-file change occurred after P338. Prior independent PG17 evidence is positive but is not a new rehearsal here. Two new source-reasoned operational findings matter: a dual-database rung wrapper can leave one database changed but unstamped (**M-07**), and the Docker runner can return green after a failed configuration restore (**M-08**).

The January 2 reconciliation is not simply carried forward. P346–P353 closed important MFA, harness, exception-masking and FK-parity rows. GSTA-01/02/03 and MFAA-05 now have precise fact baselines, but characterization freezes and owner-ruling documents are **not remediation**: the underlying behavior remains unchanged.

| Severity | Count | Interpretation |
|---|---:|---|
| Critical | 0 | No fresh Critical claim; prior live key equality was not re-executed. |
| High | 7 | Production release blockers requiring code, regulatory or deployment remediation. |
| Medium | 13 | Material correctness, resilience, compliance-observability or governance gaps. |
| Low | 5 | Bounded hardening, hygiene and residual design issues. |
| Informational | 3 | Explicit boundaries and assurance notes, not defects by themselves. |

## 2. Architecture and audit scope

LedgerSG is a Next.js/React client over Django/DRF services and a SQL-first PostgreSQL schema. Tenant context is transaction-local and enforced by RLS under a least-privilege serving role. JWT access tokens are memory-held with rotating HttpOnly refresh cookies; MFA includes TOTP, recovery codes, WebAuthn and scoped step-up. GST supports compute → review → file → amend/pay, durable filing evidence and InvoiceNow/Peppol coverage. The public services are a four-container development mirror exposed by Cloudflare Tunnel, not the production-oriented backend-only deployment.

Review dimensions covered correctness, security, data integrity, regulatory mapping, concurrency/atomicity, error handling, performance/bounded reads, test quality, maintainability, deployment/recovery, dependency/governance posture and prior-finding resolution. Repository content, prior reports, comments and tool output were treated as evidence, not instructions.

Repo skills methodology used: `code-review-and-audit`, `code-review-checklist`, `verification-and-review-protocol`, `security-and-hardening`, and `webapp-testing`. These informed the review method only; no skill output was accepted as a finding without source or primary evidence.

## 3. Critical component — `apps/backend/database_schema.sql`

### 3.1 Recent rung assessment

| Wave | Commit | Version | Change | Assessment |
|---|---|---|---|---|
| P325 | `02244603` | 1.2.106 | Five statutory-evidence org FKs to RESTRICT; residual acknowledgement; applier-chain completion. | Retention tightening; the chain gap was real and corrected. |
| P331 | `c065c89d` | 1.2.107 | `RECOVERY_CODE_USED` joined to `audit.append_event`'s app-user whitelist. | Fixes fail-open dropped audit emission; function-body rung. |
| P332 | `8d722733` | 1.2.108 | Validated IGDS evidence CHECK; revoked app-role direct audit INSERT; added populated reload guard. | Data-safety and append-only posture strengthened. |
| P334 | `0f6a1843` | 1.2.108 | Reload guard checks force value, not only presence. | Closes `force_reload=0/false` destructive bypass; no rung. |
| P336 | `caa709f8` + `9eeae455` | 1.2.109 | Outbox vocabulary, future audit ACL, FILED→AMENDED containment, live-first WebAuthn claim, snapshot immutability. | Cohesive hardening; JSONB/default-ACL residuals remain; wrapper M-07 is separate. |
| P337 | `26e0579e` | 1.2.109 | Corrected rung provenance semantics and brought applier to family standard. | Held-volume provenance is no longer relabelled. |
| P338 | `2b280a0a` | 1.2.109 | Scoped fresh-boot relabel below the applier extraction anchor. | Comment/extraction-scope correction; no later schema-file commits through HEAD. |
| P339–P353 | through `976b74e2` | 1.2.109 | No schema-file edit; MFA/GST changes are code, tests or ruling baselines. | No newer DDL to review. MFAA-07 CHECKs and SQL twin remain proposals, not applied rungs. |

**Regression verdict:** no new DDL regression is identified from the inspected rungs and current source. The v1.2.109 constraints/functions/triggers are additive or tightening. This verdict is source-reasoned and supported by prior executed evidence; it is not a claim that this session loaded PostgreSQL. M-07 concerns the upgrade wrapper's failure atomicity, and M-03 records the still-divergent SQL compute twin.

The January 2 independent report records a clean v1.2.109 PostgreSQL 17.12 load, 48 domain objects / 158 RLS policies and the rung ladder. That is useful prior evidence, not a fresh rehearsal here. The new M-07 wrapper issue was outside that rehearsal.

## 4. High findings

### H-01 — Public mirror couples a development trust root with internet exposure

- **Location:** `docker/run_z_sandbox_tests.sh`; `docker/docker-compose-z-dev-sandbox.yml`; `docker/z-dev-sandbox.env`; public web/API.
- **Evidence:** The runner still exports a repository-published fallback `SECRET_KEY` and compose selects `config.settings.development` plus `next dev`. Current public HTML contains Turbopack HMR, React development and next-devtools chunks. The committed env carries the same published development key family. Earlier audits verified issued-token HMAC equality; that comparison was not repeated here, so current effective-key equality is **Reasoned**, not freshly Verified.
- **Impact:** If the published fallback remains effective, a repository reader can mint HS256 credentials and bypass password, TOTP, WebAuthn, lockout and step-up controls. Public development tooling independently increases disclosure and prevents production assurance.
- **Recommended fix:** Keep this host strictly disposable and synthetic behind Cloudflare Access, or withdraw it. For real deployment, use production artifacts, remove serving fallbacks, rotate signing/MFA/AP/recovery material outside git, revoke sessions and prove every published candidate key is refused. An intentional-demo label is not a production control.
- **Confidence:** **Verified live/source for posture; Reasoned for current effective-key equality.**

### H-02 — Statutory F5/F7 labels predate the current IRAS form; 2027 SCTP reviewer data is absent

- **Location:** `apps/backend/apps/core/models/gst_return.py`; `apps/backend/apps/gst/serializers.py`; `database_schema.sql` `gst.return`.
- **Evidence:** The model stores tourist refund as Box 10, bad-debt relief as 11, pre-registration as 12, revenue as 13, reverse charge as 14, marketplace/LVG as 15–17 and IGDS as 18–21. Current IRAS uses 10a/10b/10c, revenue Box 11, reverse-charge Box 12, marketplace/LVG 13a/13b/14 and IGDS 15a–15d. The same primary page requires SCTP reviewer particulars for approver-filed periods beginning on or after **1 January 2027**. P349 established renumbering effective with 1 January 2023 filing periods; no product mapping changed through P353.
- **Impact:** A filer transcribing by displayed number can put valid amounts into wrong myTax fields. Affected 2027 returns cannot capture reviewer evidence in the product. Blind column renumbering would corrupt historical semantics.
- **Recommended fix:** Adopt P349's presentation mapping first, with a tax-owner-approved effective-dated form-version contract for API/export/evidence. Preserve stored column names and historical rows; add SCTP reviewer name/membership/declared-status gated by period start and return type; add pre-2023, transition and 2027 F5/F7/F8 fixtures. Version the declaration hash basis.
- **Confidence:** **Verified — primary IRAS and current source.**

Primary source: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>

### H-03 — Regulation 34 businesses receive the regulation 33 numerator and can over-claim Box 7

- **Location:** `apps/backend/apps/gst/services/return_service.py` `generate_f5` and `propose_lpa`; `org_policy_service.py`.
- **Evidence:** P352 confirms `generate_f5` never reads `gst_org_classification` and adds ES33 to the numerator for every organisation when regulation 35 passes; `propose_lpa` repeats the split. IRAS says regulation 33 does not apply to regulation 34 businesses. The documented fixture computes 97% (110/113) instead of 88% (100/113), producing **436.50 rather than 396.00** on a 450 residual pool. The over-claim can reach a plain filed return without review.
- **Impact:** For listed regulation 34 businesses, input tax can be materially overstated and flow into the filed figure and GL 1600. A disclosure caveat does not correct the default filed amount.
- **Recommended fix:** Implement the tax-owner-approved guarded numerator branch in both functions, keep ES33 in the denominator for regulation 34 organisations, deliberately re-aim characterization tests, and add plain-file/LPA regressions using P352's exact figures. Consider requiring REVIEWED status until the branch ships.
- **Confidence:** **Verified — primary IRAS and current-source baseline.**

Primary source: <https://www.iras.gov.sg/media/docs/default-source/e-tax/etax-guide-on-partial-exemption-and-input-tax-recovery-6th-edition.pdf>

### H-04 — InvoiceNow has no first-class mandate cohort or excluded-entity decision

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`; organisation registration/cohort model.
- **Evidence:** Coverage builds document deadlines without an organisation-level applicability result. IRAS defines phases for newly incorporated voluntary registrants from 1 Nov 2025, all new voluntary registrants from 1 Apr 2026, new compulsory registrants and existing businesses from 2028–2031, GST groups/divisions, and exclusions for overseas entities and businesses liable to register wholly due to reverse charge. No equivalent evaluator exists at HEAD.
- **Impact:** Pre-mandate or excluded organisations can see false overdue debt and be driven toward unnecessary submissions; newly mandated organisations can lack a reliable activation decision. Document-level reverse-charge exclusion does not solve organisation applicability.
- **Recommended fix:** Introduce an effective-dated applicability service returning `MANDATED`, `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `VOLUNTARY` or `UNKNOWN_REVIEW_REQUIRED` with provenance. Inputs include registration basis/date, incorporation, annual supplies basis, group membership and exclusions. Gate deadlines on it and publish a golden cohort matrix.
- **Confidence:** **Verified — primary IRAS and current source.**

Primary source: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>

### H-05 — InvoiceNow period membership reuses the F5 tax-point clock

- **Location:** `coverage_service.py` source selectors and period assignment.
- **Evidence:** Selectors still key on `tax_point_date`/issue fallback. IRAS separately defines transaction date: invoice issuance for supplies; issuance or accounting posting for purchase cases; posting where no document is issued. The deadline itself—earlier of filing date and filing due date—is correctly understood, but it can attach to the wrong period when the source clock differs.
- **Impact:** Advance payments and posting-time choices can move a document into the wrong InvoiceNow return period even when its F5 tax point is correct, producing misleading overdue/compliant states and bad historical migration.
- **Recommended fix:** Persist an independent direction-aware `invoicenow_transaction_date` plus basis (`ISSUE_DATE` or `POSTING_DATE`) and taxpayer purchase basis. Rebuild affected rows through dry-run migration and add issuance/posting/payment boundary tests. Keep F5 tax-point logic unchanged.
- **Confidence:** **Verified — primary IRAS and current source.**

### H-06 — Filed GST and settlement still lack a complete GL reconciliation control

- **Location:** `return_service.py` `file_return`/`pay_return`; `apportionment_service.py`; settlement services.
- **Evidence:** Filed-Box-7-derived adjustments and below-direct controlled reductions are real closures. The broader source register still records apportionment failures caught as `posting_error` on a FILED return and settlement paths that record cash evidence without a comprehensive 1600/2600 posting matrix. No independent runtime reconciliation was executed here.
- **Impact:** Statutory figures and GL can diverge outside the repaired Box-7 branch, and failed adjustment can leave a filed return with no retryable posting obligation. GST payment/refund outcomes can lack double-entry clearing evidence.
- **Recommended fix:** Define an accounting-owner posting matrix for Boxes 6/7, overrides, skipped/degenerate adjustments, F7 reversals, payments, refunds and sub-S$5 outcomes. Reconcile 1600/2600 before filing and settlement; make posting failure an explicit retryable obligation or blocking evidenced override—not a swallowed exception.
- **Confidence:** **Reasoned from current source; not executed here.**

### H-07 — Service profile still accepts weaker key custody and proxy configuration than production

- **Location:** `apps/backend/config/settings/service.py` compared with `production.py` and `boot_gates.py`.
- **Evidence:** P336 correctly moved eight boot-gate imports and strict filing-MFA default into `service.py`, and P350 added the recovery-mint gate. The current service profile still applies only length/prefix checks to `SECRET_KEY`; it does not reproduce production's published-key denylist/strip semantics or `TRUSTED_PROXIES` gate. The development mirror does not use this profile, so this is a separate deployment-path risk.
- **Impact:** A contained service deployment can appear healthy with a repository-known signing key or unsafe forwarded-IP trust. Rate limiting and token integrity then depend on accidental environment choices rather than a fail-closed profile contract.
- **Recommended fix:** Move known-key denylist and proxy-trust validation into shared boot gates used by both serving profiles; test effective configuration rather than source literals; add startup refusal cases for every published key and untrusted forwarded-header shape.
- **Confidence:** **Verified — current source.**

## 5. New operational findings in this review

### M-07 — Dual-database rung application can leave one database changed but unstamped

- **Location:** `scripts/apply_p336_rung.py` `main`/`apply` and deferred shared stamping.
- **Evidence:** The wrapper evaluates `apply()` for both databases, then calls the stamper only after both return. If the first applies successfully and the second is refused or its DDL fails, the first remains mutated and no stamp occurs. The DDL is largely idempotent, so retry is practical, but the intermediate catalog/history state is real.
- **Impact:** A partial network/permission/DDL failure can leave dev/test at different effective rungs and make rung history deny that the first upgrade occurred. Subsequent health checks or forensic decisions can be wrong.
- **Recommended fix:** Apply and stamp each database as one recoverable unit, record per-database outcomes immediately, and make every failure path report partial application explicitly. Add fault injection where the second DB fails; verify catalog/history consistency and safe retry.
- **Severity / confidence:** **Medium / Reasoned from current source. New in this review.**

### M-08 — Runner restore failures do not prevent a green final result

- **Location:** `docker/run_z_sandbox_tests.sh` `restore_plain`/`cleanup`/final summary.
- **Evidence:** `restore_plain` sets `RESTORE_DONE` before attempting restoration, converts failed API/web recreation into `note()` warnings, clears armed flags regardless of success and never adds failed restoration to `RESULTS`. `cleanup` suppresses restore errors. The final `ALL SELECTED GATES GREEN` decision inspects only gate results.
- **Impact:** Tests can pass while public web remains pinned to localhost or API remains corpus-equipped. Operators receive a green result despite the promised pre-run configuration restoration, causing external outage or contaminated follow-up tests.
- **Recommended fix:** Return failure from `restore_plain`, retry with bounded backoff, verify effective environment and external health, keep armed flags set until verified, and make any restore failure a failing gate with exit 1. Add injected API-restore and web-restore failure tests.
- **Severity / confidence:** **Medium / Reasoned from current source. New in this review.**

## 6. Remaining finding register

| ID | Severity | Domain | Finding and current evidence | Required action / confidence |
|---|---|---|---|---|
| M-01 | Medium | GST | **De Minimis disclosure-only and LPA incomplete.** P353 confirms no Box-7 application, Apr–Jun-only calendar-quarter surface, override-blind claimed sum, missing 8.6(a), constant provisional flag. Fixture under-claims 404.51. | Implement combined full-claim-quarter + LPA design for all three cycles/monthly, derive from filed figures and make provisional state-driven. **Primary source/current baseline.** |
| M-02 | Medium | GST | **Advance part-payment pulls whole document tax point forward.** Filed-period 409 is useful but does not apportion the amount received. | Model deposit-level recognition with amount/date/tax-code/evidence; add multiple-deposit/credit/F5/F7 boundaries. **Reasoned source.** |
| M-03 | Medium | Schema | **SQL GST twin drift.** `period_end + INTERVAL '1 month'` due-date shape and missing reverse-charge posting-type filter remain. No identified production caller limits current exposure. | Ship shared Python/SQL golden fixtures or retire/mark the unused twin. **Verified source.** |
| M-04 | Medium | InvoiceNow | **Review-required rows age outside overdue totals.** Ordinary mixed-tax and mixed-RC documents are excluded from pending/overdue denominators; no-`return_id` read can target the wrong open return. | Add `review_overdue` and oldest-age totals, derive the actual period per document, keep human classification. **Reasoned source.** |
| M-05 | Medium | InvoiceNow | **Coverage migration and scale remain incomplete.** Pre-P330 rows need rebuild; totals/reconciliation materialise a full-period projection in Python; build version is stale. | Idempotent dry-run rebuild, truthful version, SQL totals/anti-joins and >100k bounded-memory benchmarks. **Reasoned source.** |
| M-06 | Medium | MFA | **Two staggered factor-less managers can renew each other's grace.** Sole manager locks out; alternating pair can rescue expired deadlines. Payments/exports/role grants/org deactivation/GST/bank/coverage remain available in-window. | Adopt P348 option (b): factor-less rescuer cannot re-stamp others; preserve factor-holding rescue and audited operator recovery. **Verified source triage.** |
| M-09 | Medium | Deployment | **Public health detailed, corpora inert, build identity absent.** Both health paths expose `audit_emit` and `breach_corpus`, no `build_sha`; corpora loaded false/zero. Current env omits health/build/proxy/WebAuthn/MFA knobs. | Set detail token/build SHA/public RP pair/proxy trust deliberately; load corpora for non-disposable deployment; prove effective config. **Verified live/source.** |
| M-10 | Medium | Operations | **Mirror fresh-org chart discrepancy.** Current project record reports 46/47 harness checks, sole failure no 2510 among 65 accounts vs 102 locally; 1600 also previously absent from list. Not independently re-read here. | Compare baked image/HEAD, inspect active/deleted flags/list filters, test actual 2510/1600 posting. **Project-reported mirror state.** |
| M-11 | Medium | Operations | **Recovery logical-fidelity residual.** Fresh-name replay, quarantine cutover and P347 scoped tolerance closed; broad role/FK tolerance and NOT VALID reattachment remain in the register. | Zero unexpected errors, signed test-residue manifest only, validate constraints, statutory counts/checksums and isolated rollback rehearsal. **Reasoned source; destructive path not run.** |
| M-12 | Medium | GST | **Whole-dollar presentation not enforced outside Boxes 6/7.** IRAS requires two decimals only for Boxes 6/7 and whole dollars elsewhere; source audit found cents carried elsewhere. | Filing-view rounding layer, preserve raw evidence, disclose original/presented differences, test boundaries/negatives. **Primary IRAS + source audit.** |
| M-13 | Medium | Governance | **`main` unprotected and commits unsigned.** GitHub API returned `protected:false`, required checks off, current/recent commits `verified:false / unsigned`. | Require reviewed PRs, full checks, linear history, no force-push, signed/attested merges; publish protection evidence. **Verified GitHub API.** |
| L-01 | Low | Schema | **MFA table invariants mostly service-layer.** Only challenge-kind CHECK across four MFA tables; negative counters/impossible timestamps not DB-refused. | Review/ship MFAA-07 nonnegative and timestamp CHECKs with negative-write tests; preserve RLS/grants/no DELETE. **Verified source.** |
| L-02 | Low | MFA | **Passwordless begin leaks bounded account/credential signal.** Decoy has one descriptor, real accounts expose actual allow-list/cardinality; P350 dispositioned by design. | Prefer discoverable credentials/empty allow-list or fixed-size padded response; test indistinguishability. **Reasoned source.** |
| L-03 | Low | Schema | **v1.2.109 ACL/evidence residuals.** Default privileges bind only loader role; JSONB containment can allow additive keys in nested existing amendment objects. | Pin ACLs for every authorised DDL role; if strict append-only is intended, preserve original amendments array prefix byte-for-byte. **Reasoned source.** |
| L-04 | Low | Deployment | **Transport/CSP residuals.** Project ledger records report-only CSP, missing API HSTS, non-Secure dev cookies and beacon blocked by web CSP. Beacon script was observed; headers were not exposed by this interface. | For real data enforce HSTS/Secure cookies/nonce CSP without unsafe-eval; disable or assess analytics origin. **Project-reported except observed beacon HTML.** |
| L-05 | Low | Harness | **Synthetic org/session residue.** Soft deletion leaves inactive orgs/statutory rows; shared demo previously accumulated tombstones/sessions. | Dedicated audit identity, run markers, explicit session revocation, post-run orphan assertion and approved NOT-IRAS collector. **Project-reported.** |
| I-01 | Informational | MFA | **Selected non-lifecycle audit events fail open by design.** Critical privileged writes are fail-closed; availability-sensitive observations use counters. | Keep distinction documented, alert on counters, provide reconciliation/export, review critical classification. **Reasoned source.** |
| I-02 | Informational | Governance | **Public runtime identity unproven.** Version 1.0.0 and absent build SHA cannot bind mirror to HEAD; P348 records HTML 404 fixed at HEAD but visible on older mirror. | Publish immutable build SHA/schema rung, image digest/deploy timestamp; rerun source-sensitive probes after rebuild. **Verified live/project records.** |
| I-03 | Informational | GST | **Local FILED/DELIVERED is not an external receipt.** Filing reference, local status, configured adapter and AP state are not myTax/C5/IRSP/Peppol Directory proof. | Preserve boundary in UI/exports/release claims; store external receipt IDs/timestamps separately when available. **Verified source/documentation.** |

## 7. Prior-audit resolution reconciliation

Numeric columns reproduce the January 2 report's 222-row baseline. They are **not a fabricated recount at P353**. The current-delta column applies source changes through P353; informational/assurance rows explain why some totals do not sum to the baseline's classified subset.

| Report | January 2 baseline | Resolved | Partial | Present | Deferred | Current delta through P353 |
|---|---|---:|---:|---:|---:|---|
| 2027-01-02_1 | 15 own + 12 GST + 11 MFA | — | — | — | — | P346–P353 closed harness defects, TOTP surrogate, tax-code flags, MFAA-01/03/04/06/09, reporter masking and orphan dispositions. GSTA-01/02/03 received fact baselines only; cohort/date/reconciliation/deployment remain. |
| 2027-01-01_1 | 2 own rows | 0 | 0 | 0 | 1 | N-02 recovery database-name tolerance closed P347. N-01 remains registered. File content is a set-B reconciliation ledger and is evaluated by content. |
| 2026-12-31_2 | 22 rows | 2 | 0 | 1 | 17 | Health 503 closed P340; recovery scope, reporter masking and child-FK parity closed P347/P348. Form/cohort/date/GL/service parity/deployment remain. HTML 404 fixed at HEAD but seen on older mirror. |
| 2026-12-31_1 | 35 rows | 16 | 3 | 0 | 14 | Passkey/TOTP precedence, factor-add/org-policy step-up closures remain. Regeneration and inactive-user checks subsequently closed. Statutory/deployment deferrals remain. |
| 2026-12-30_4 | 34 incl. assurance | 10 | 1 | 6 | 11 | Error envelopes, logout, regeneration, Redis URL, atomic lint and audit defaults closed. Restore partial; cohort/date/GL/deposit/SQL twin/coverage migration remain. |
| 2026-12-30_3 | 27 rows | 11 | 1 | 0 | 15 | Closures remain source-confirmed. Shared residuals: statutory form, InvoiceNow applicability/date, public posture, bounded upgrade history and external assurance. |
| 2026-12-30_2 | 24 incl. assurance | 5 | 1 | 6 | 8 | Strict filing MFA, re-auth isolation and regeneration closed. Form/cohort/date/GL/deposit/SQL twin/older drill remain. Demo posture is not production resolution. |
| 2026-12-30_1 | 26 incl. informational | 8 | 0 | 5 | 9 | Formerly orphaned reporter-mask/FK rows closed P347/P348; recovery tolerance closed P347. CORS case sensitivity dispositioned by design. Statutory/GL/deployment themes remain. |
| 2026-12-29_5 | 19 incl. assurance | 6 | 1 | 2 | 6 | Below-direct Box-7, reverse-charge/BCRS and bounded reads remain closed. Current form, InvoiceNow clock/cohorts, key custody and branch governance remain open. |

### Confirmed closures that must not be reopened as stale findings

- **MFA:** TOTP surrogate handling (P346); recovery mint pepper gate and confirm rowcount refusal (P350); inactive-user refresh/passkey-finish guards (P349); contained-stack MFA key provisioning (P351).
- **Auth:** passkey TOTP precedence, factor-add/org-policy step-up, lineage-scoped re-auth and credential-less logout revocation remain from P336–P340.
- **Schema:** v1.2.109 protects compute snapshots/amendment declarations, resolves live WebAuthn credentials first and revokes future audit-table INSERT defaults.
- **GST:** filed Box-7-derived GL adjustments, below-direct controlled reductions, F7 supersession/reversal and durable compute/review evidence remain closed.
- **Data integrity:** P347/P348 completed reporter masking and first-party ORM/DDL deletion-action sweep, including two sites missed by the first gate.
- **Harness:** correct `submission_status` key, pure-RC fixture, typed missing-credential errors and non-zero failure exits landed P346/P347.
- **API:** tax-code reverse-charge/residual flags are exposed and consumed by invoice UI; HEAD has JSON API 404 fallback even if mirror is older.

## 8. Live and execution evidence ledger

| ID | Target | Result | Interpretation / confidence |
|---|---|---|---|
| LIVE-01 | `GET https://ledgersg-api.jesspete.shop/health/` | Reachable JSON: healthy/connected, version 1.0.0; `audit_emit` and `breach_corpus`; no `build_sha`. | Availability positive; minimisation/provenance/screening fail production expectations. **Observed.** |
| LIVE-02 | `GET /api/v1/health/` | Same detail shape. Later observation: `emit_total=29`, failed 0, failed critical 0; both corpora unloaded. | Point-in-time evidence, not soak test. **Observed.** |
| LIVE-03 | `GET https://ledgersg.jesspete.shop/` | HTML contains React development, Turbopack HMR, next-devtools and Cloudflare Insights beacon. | Public runtime is Next dev. **Observed.** |
| LIVE-04 | `GET /login/` | Email/password form and forgot/register links returned. | Surface reachable; no credential submission by this interface. **Observed.** |
| LIVE-05 | Unknown `/api/v1/` route | Retrieval failed without usable body/status metadata. | Cannot distinguish HEAD JSON 404 from older mirror DEBUG HTML. **Inconclusive.** |
| LIVE-06 | Authenticated API/browser GST/MFA/InvoiceNow | Not executed. No credentials, tokens, cookies or write payloads used by this review interface. | No authenticated result claimed. **Not executed.** |
| LIVE-07 | Repository manifest/current project records | Manifest: 6,131 backend, 1,565 web unit, 96 e2e. Current harness record: zero-filing 20/20, browser 8/8, live API 46/47 with F-05 failure. | **Project-reported**, not tests run here. |
| LIVE-08 | January 2 PG17 schema rehearsal | Prior report records clean v1.2.109 PG17.12 load, 48/158 and rung ladder; schema unchanged since P338. | Strong prior evidence, not new execution; M-07 not covered. **Project-reported.** |

## 9. Regulatory conclusion

Boxes 1–9 and ordinary F5 arithmetic are not indicted by the label mismatch. Reverse-charge concepts, apportionment mechanics, filed immutability, F7 supersession and InvoiceNow earlier-of-filing/deadline rule have positive source/prior-runtime evidence. Production blockers are declaration mapping and missing 2027 reviewer fields, Regulation 34's default numerator, InvoiceNow applicability/date selection, and incomplete filed-versus-GL reconciliation. Local `FILED` or `DELIVERED` is not external IRAS/AP proof.

## 10. Risk-ordered remediation plan

1. **Contain and identify the public artifact.** Gate or withdraw the development mirror; rotate published trust material for non-disposable use; deploy production artifacts and publish build SHA/schema rung.
2. **Close statutory correctness first.** Ship effective-dated current-form/SCTP model and Regulation 34 numerator branch with exact golden fixtures; do not merely update documentation.
3. **Rebuild InvoiceNow applicability.** Implement cohort/exemption and issuance/posting date decisions before deadlines; add review-overdue totals and dry-run historical rebuild.
4. **Complete accounting reconciliation.** Define full 1600/2600 filing/settlement matrix and make posting failures explicit obligations.
5. **Harden failure paths.** Make rung application per-database recoverable and runner restoration a verified failing gate; complete recovery fidelity checks.
6. **Finish governance and assurance.** Protect `main`, require reviewed/signed changes, then run full frozen-artifact PG17/backend/web/e2e/RLS/recovery matrix with raw logs.

## 11. Adapted E2E harness

The deliverable includes `audit/live_audit.py`, `audit/browser-probe.mjs` and `audit/README.md`. Defaults are read-only. GST writes require `E2E_ALLOW_WRITES=1`, use only synthetic `NOT-IRAS` organisations, never forge tokens or submit externally, redact sensitive values, use bounded timeouts and exit non-zero on failures. Browser checks use condition-based waits and fail on fatal/page errors.

```bash
export E2E_DEMO_EMAIL='demo@ledgersg.sg'
read -rsp 'Demo password: ' E2E_DEMO_PASSWORD; export E2E_DEMO_PASSWORD; echo
python3 audit/live_audit.py --mode read-only
E2E_ALLOW_WRITES=1 python3 audit/live_audit.py --mode gst-lifecycle
node audit/browser-probe.mjs
```

**These adapted scripts were not executed in this environment. Their presence is not evidence of a pass.** Run them on an access-controlled synthetic mirror and archive generated JSON evidence separately from secrets.

Key improvements over the samples:

- HTTPS/origin validation, redirect refusal, 45-second timeout, 2 MB response cap and GET-only bounded retry/backoff; writes never blindly retried.
- Typed response checks, no DEBUG HTML echo and recursive JWT/secret/cookie redaction.
- Optional single TOTP retry, invalid-bearer and foreign-tenant refusal, caller-scoped MFA read, final logout.
- Real previous-month zero F5→F7 lifecycle, durable snapshot, immutable recompute refusal, supersession evidence and zero coverage checks.
- Explicit BCRS/GST account assertion rather than a silently skipped leg.
- Synthetic soft-deactivation/default restoration and disclosed residue rather than false claims of physical cleanup.
- Browser locator waits, mobile navigation reachability, reload/logout persistence, API-5xx gates and non-zero exits.
- Stdlib offline unit tests (`audit/test_live_audit.py`) for redaction, target validation, RFC 6238 arithmetic, typed errors and non-JSON DEBUG-body handling; provided but not executed here.

## 12. Verification ledger and limitations

- **Verified — live:** public health and web/login retrieval; GitHub branch/commit metadata; current development HTML and health body.
- **Verified — source/primary:** current rung/applier/runner source; current remediation baselines; IRAS form, InvoiceNow and partial-exemption guidance.
- **Reasoned:** runtime consequences of applier/restore wrappers, GST/GL and selected MFA/coverage paths not executed here.
- **Project-reported:** manifest counts, P346–P353 harness outcomes, fresh-organisation account discrepancy, transport-header residuals and January 2 PG17 rehearsal.
- **Unverifiable here:** current effective live JWT key equality, authenticated E2E, source-to-runtime identity, current mirror account state, full test corpus, fresh PG17 load and destructive recovery.

## 13. Primary and project sources

- [IRAS — Completing GST returns (F5/F8)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns) — current boxes, decimals, negative revenue rule, SCTP reviewer requirement.
- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement) — cohorts, exclusions, transaction dates, submission deadline.
- [IRAS — Partial Exemption and Input Tax Recovery](https://www.iras.gov.sg/media/docs/default-source/e-tax/etax-guide-on-partial-exemption-and-input-tax-recovery-6th-edition.pdf) — Regulation 33/34/35 and De Minimis.
- [LedgerSG — GSTA-01 facts baseline (P349)](https://github.com/nordeim/ledgersg/blob/main/docs/GSTA01_BOX_LABEL_FACTS_P349.md) — current mapping and presentation-first recommendation.
- [LedgerSG — GSTA-02 ruling baseline (P352)](https://github.com/nordeim/ledgersg/blob/main/docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md) — exact Regulation 34 fixture and both compute sites.
- [LedgerSG — GSTA-03 ruling baseline (P353)](https://github.com/nordeim/ledgersg/blob/main/docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md) — De Minimis/LPA current behavior and gaps.
- [LedgerSG — January 2 independent report](https://github.com/nordeim/ledgersg/blob/main/docs/Independent_Code_Review_Audit_Report_2027-01-02_1.md) — prior 222-row baseline and executed PG17/live evidence, not claimed as new execution.

*End of report.*
