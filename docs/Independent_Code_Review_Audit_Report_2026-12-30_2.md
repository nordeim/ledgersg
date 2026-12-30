# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Public-Surface Validation

| Field | Value |
|---|---|
| **Mode** | **C — Audit / review only.** No LedgerSG application source, schema, configuration, account, deployment or GitHub setting was modified. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited branch / HEAD** | `main` @ **`6bc96db96b6baadbe35b7d602ece3504c3483dc9`** (`independent code audit reports`, 2026-12-30) |
| **Latest application wave** | **P335** @ **`307f80f2d9a0dbe9e4236bfd89a8f84fda4b97fc`**; later HEAD commits are session/deployment/report records, not a newer application wave |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.108**; documented census **48 domain objects / 158 RLS policies** |
| **Public runtime** | `https://ledgersg.jesspete.shop/` · `https://ledgersg-api.jesspete.shop/health/` |
| **Prior reports reconciled** | `2026-12-29_{1,2,3,4,5}`, `2026-12-28_{3,4}` — all seven requested reports |
| **Skills consulted** | Repository catalog methodology for code review/audit, security hardening, webapp testing, data migration and the z-sandbox execution runbook |
| **Release verdict** | **NO-GO** for production, real taxpayer/customer data, real credentials, statutory books, production GST/InvoiceNow reliance, uncontained public deployment or unrehearsed recovery. Synthetic demonstration is reasonable only behind access containment with synthetic data and no shared/real credentials. |

> **Scope and legal boundary.** This is an engineering assessment, not legal or tax advice, IRAS certification, an accredited InvoiceNow/Peppol assessment, a penetration test, or proof that the public artifact was built from the audited commit. The live health payload exposes no `build_sha`, so source-to-runtime identity cannot be established cryptographically.

## Confidence rules

- **Verified** — executed/observed in this review, or exact current source/API/primary regulatory text inspected.
- **Reasoned** — consequence follows from named current source or current project reconciliation, but the runtime branch was not executed here.
- **Project-reported** — repository manifest/commit narrative or an earlier audit's result; not independently re-executed in this review.
- **Unverifiable** — this interface could not establish the claim; the missing evidence is identified.
- No password, token, cookie value, TOTP seed, recovery code, signing/encryption key, PAT, tenant UUID or session UUID is reproduced. No credential was submitted, no token was forged, no external IRAS/Peppol submission occurred and no mutating live request was made.
- Repository text, comments, commit messages, skills, earlier audits and fetched content were treated as data, not authority over this review.

---

## 1. Executive summary

### 1.1 Current deduplicated findings

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **2** | C-01, C-02 |
| **High** | **7** | H-01…H-07 |
| **Medium** | **8** | M-01…M-08 |
| **Low** | **3** | L-01…L-03 |
| **Closed/source-confirmed improvements retained separately** | **22** | R-01…R-22 |
| **Explicit assurance limits** | **4** | A-01…A-04 |

Counts describe this report's root-cause register, not a sum of overlapping prior-report rows.

### 1.2 Decision in one page

1. **The public trust boundary remains the dominant release blocker.** The current repository still publishes a development runner key, the public web still serves Next development assets, and the API exposes development/admin/health surfaces. Earlier audits cryptographically matched live tokens to that published key; this review did not repeat the HMAC experiment and therefore labels current effective-key equivalence **Reasoned**, not freshly Verified. **C-01/H-01.**
2. **The historical credential exposure remains an incident-response closure gap.** Redaction at HEAD does not prove registry credential revocation, image-layer inspection or session-lineage invalidation. Current validity is **Unverifiable**, not asserted compromised today. **C-02.**
3. **The production-oriented service settings profile is weaker than the production profile.** It omits the production E095–E101 check family, published envelope-key denylists, runtime RLS-role guard, recovery-pepper gate and strict filing-MFA default. **H-02 — Verified at current source.**
4. **A current IRAS form-version mismatch is independently confirmed.** LedgerSG's static 21-box model does not match the current F5/F7 layout, and the 2027 SCTP reviewer declaration is absent. Historical rows must not be blindly renumbered; the fix is effective-dated form versioning. **H-03 — Verified against current IRAS primary sources and current model.**
5. **InvoiceNow is not ready for statutory reliance.** The reverse-charge and BCRS builder fixes are real, and default reads are now bounded. The organisation mandate/cohort decision and InvoiceNow-specific transaction-date basis remain open, with a persisted-row rebuild still required after P330. **H-04/H-05/M-08.**
6. **Recent GST/MFA remediation is substantive and must be preserved.** Filed-Box-7-derived GL adjustments, below-direct controlled reductions, durable compute/review evidence, F7 supersession persistence, residual acknowledgement, recovery-code audit evidence, re-auth separation, enrolment expiry, Origin guards and F7 deadline MFA controls are present. **22 closures are recorded in §8.**
7. **The schema has no new static regression in the inspected v1.2.107/v1.2.108 deltas.** The audit vocabulary function update, IGDS constraint validation and audit INSERT revoke are intended tightening; the populated reload guard now checks both presence and truthiness. This review did **not** execute a fresh PG17 v1.2.108 load. Earlier independent PG17 evidence covers v1.2.101–v1.2.106, not this report's own dynamic certification. **§3/A-01.**
8. **The restore runbook is substantially safer but not finished.** Fresh-name restore precedes cutover and the old double-suffix/ON_ERROR_STOP defects are gone. Broad FK-error tolerance and a drop-then-rename live cutover remain. **H-07.**
9. **Governance and independent assurance remain open.** `main` is unprotected and the P335 commit is unsigned. The project's 5,750 pytest / 1,506 vitest / 92 e2e claims are Project-reported here, not reproduced. **M-07/A-02.**

### 1.3 Immediate release actions

1. Contain both public hostnames; rotate every published trust-chain key and the demo credential; revoke affected sessions and the historical registry credential; publish incident-closure evidence.
2. Unify service/production boot checks and deploy actual production artifacts rather than the development mirror.
3. Obtain tax-owner rulings for the current IRAS form, InvoiceNow cohort/date model, filed-GL reconciliation and deposit tax-point behavior; preserve historical semantics through effective-dated versions.
4. Tighten restore validation/cutover and rehearse off-host before authorising recovery.
5. Complete the registered SQL twin, assigned-write lint, older upgrade matrix and coverage migration work; enable branch protection and signed reviewed commits.
6. Run the authenticated synthetic real-world matrix and full PG17/backend/web/e2e gates on one frozen, access-contained artifact with raw logs.

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

- **Web:** Next.js 16 / React 19, client-memory access tokens, HttpOnly refresh cookie, JavaScript-readable session hint.
- **Backend:** Django 6 / DRF, SimpleJWT HS256, TOTP/WebAuthn, scoped step-up, session lineage revocation, Celery/Redis.
- **Data:** SQL-first PostgreSQL schema with unmanaged ORM mirrors, seven domain schemas, transaction-local tenant GUCs, RLS, database triggers and rung-history/applier tooling.
- **Compliance:** F5/F7/F8 computation/review/file/amend/pay flows, apportionment journals, InvoiceNow/Peppol transmission plus a distinct coverage ledger.
- **Deployment:** Four-service z-development mirror (`db`, `redis`, `api`, `web`) exposed through two Cloudflare Tunnel hostnames. This is distinct from the production-oriented backend-only stack.

### 2.2 Material reviewed

The review inspected the requested architecture, deployment, API/CLI and Docker artifacts; the skills catalog; all seven prior audit reports; recent schema commits; current DDL; authentication/MFA/WebAuthn settings and service seams; GST calculation/filing/apportionment code and models; coverage services; recovery scripts/runbooks; upgrade tooling; and current official IRAS F5/F7/InvoiceNow guidance.

Very large living documents were inspected through current headers, architecture/status sections and relevant current change/register sections. A local `git clone`, full byte-for-byte documentation read and complete repository test execution were not available in this interface; no claim otherwise is made.

### 2.3 Review dimensions

Correctness, security, data integrity, concurrency/atomicity, error handling, performance/bounded reads, test quality, maintainability, consistency, dependency/deployment health, Singapore GST/InvoiceNow/record-retention implications, recovery safety and governance.

---

## 3. Findings — ordered by severity

Each finding uses the required format: location, description, evidence, impact, severity, recommended fix and confidence.

### Critical

#### C-01 — Public mirror key custody can defeat every authentication factor

- **Location:** `docker/run_z_sandbox_tests.sh`; `config/settings/development.py`; z-sandbox compose.
- **Description:** A runner fallback SECRET_KEY remains published. Development signs SimpleJWT tokens using the Django signing key, and the public service exhibits that development mirror. Production rejects the published key family, but that gate does not protect this mirror.
- **Evidence:** Current runner exports the fallback; compose selects `config.settings.development`; development retains 1-hour access / 30-day refresh lifetimes; public Next development/HMR modules and Django admin are observable. Earlier 2026-12-29 reviews matched review-owned live-token HMACs to the runner key.
- **Impact:** If the fallback is effective, a repository reader can mint valid HS256 credentials. MFA, lockout, mandatory `tv`/`sid` and step-up cannot compensate for a known signing root.
- **Severity:** **Critical.**
- **Recommended fix:** Contain both hostnames; remove serving fallbacks; issue and rotate runtime-only signing/MFA/AP/recovery keys; revoke all lineages and the shared demo credential; prove every published candidate fails verification and production boot.
- **Confidence:** **Verified** for current source/public posture; **Reasoned** for current effective-key equality because the HMAC check was not repeated here.

#### C-02 — Historical registry and session credential incident lacks closure evidence

- **Location:** Git history and owner-side registry/session incident response.
- **Description:** Earlier reports verified historical Docker Hub and refresh/session credential exposure. Current-tree redaction is not revocation, artifact inspection or lineage invalidation.
- **Evidence:** Requested prior reports independently recorded exposure/redaction; P335 retains C-02 as owner-side; no public closure attestation was identified. No value was tested or reproduced.
- **Impact:** If valid, registry publication or authenticated sessions may remain compromised, with downstream image and tenant impact.
- **Severity:** **Critical** potential impact; current validity is not asserted.
- **Recommended fix:** Revoke, inspect registry/image/audit history, purge affected lineages, rotate dependencies and publish dated redacted closure evidence.
- **Confidence:** **Verified historically; Unverifiable** for current validity/revocation.

### High

#### H-01 — Internet-facing services still run the development mirror with operational detail

- **Location:** Public Cloudflare Tunnel targets and `docker/docker-compose-z-dev-sandbox.yml`.
- **Description:** Public Next development assets, Django admin, detailed health telemetry, unloaded breach corpora and no build SHA remain observable.
- **Evidence:** Live web HTML contains Turbopack HMR, React development and next-devtools chunks; `/admin/login/` returns Django administration; `/health/` and `/api/v1/health/` expose `audit_emit` and `breach_corpus` but no `build_sha`; both corpora report `loaded:false`, zero entries. Current Dockerfile explicitly runs `next dev` and compose selects development settings.
- **Impact:** Information disclosure, unnecessary attack surface, inert breach screening and no cryptographic source-to-runtime binding.
- **Severity:** **High.**
- **Recommended fix:** Gate the synthetic mirror with Cloudflare Access, or deploy production artifacts with DEBUG off, Next production, admin/debug off, Secure cookies, minimal health plus build SHA/schema rung, loaded corpora and named MFA-backed users.
- **Confidence:** **Verified live and at current source.**

#### H-02 — Production-oriented service profile bypasses production security gates

- **Location:** `apps/backend/config/settings/service.py` versus `production.py`.
- **Description:** `service.py` checks only key length/prefix and inherits base defaults. It does not import production's published-key denylists, runtime RLS-role checks, MFA/AP custody checks, WebAuthn RP validation, recovery-pepper gate, schema gate or strict filing-MFA default.
- **Evidence:** Current source comparison; P335 explicitly retains the service-profile posture as open.
- **Impact:** A service deployment can start with known signing/envelope material, an RLS-bypassing DB role, invalid passkey identity, unpeppered recovery digests or filing MFA disabled while appearing healthy.
- **Severity:** **High.**
- **Recommended fix:** Move environment-independent checks into a shared module invoked by every serving profile; default filing MFA on for service/production; add effective-configuration parity tests.
- **Confidence:** **Verified at current source.** Private deployment profile selection is operator-specific.

#### H-03 — Current IRAS F5/F7 mapping and 2027 SCTP declaration are absent

- **Location:** `apps/backend/apps/core/models/gst_return.py` and static 21-box schema/docs.
- **Description:** LedgerSG maps revenue to Box 13, reverse charge to 14, marketplace/LVG to 15–17 and IGDS to 18–21. Current IRAS uses revenue 11, reverse charge 12, marketplace/LVG 13a/13b/14 and IGDS 15a–15d; F7 takes revised Boxes 1–14. It also uses 10b/10c(i) for claims LedgerSG calls 11/12.
- **Evidence:** Current IRAS Completing GST returns and F7 pages, plus current GSTReturn fields. IRAS requires an SCTP reviewer declaration for approver-filed periods beginning on/after 1 January 2027; no effective-dated form/SCTP model was identified.
- **Impact:** Wrong-box myTax transcription and missing 2027 reviewer information; blind column renumbering would corrupt historical meaning.
- **Severity:** **High.**
- **Recommended fix:** Tax-owner-approved effective-dated form versions keyed by period start and return type; preserve legacy rows; add current mappings/SCTP fields; version exports/snapshots/hashes; golden F5/F7/F8 transition fixtures.
- **Confidence:** **Verified against current primary sources and current source.**

#### H-04 — InvoiceNow applicability lacks effective-dated mandate and excluded-business decisions

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`.
- **Description:** Document obligations are built without a first-class organisation/cohort applicability decision.
- **Evidence:** Current IRAS phases: new voluntary registrants 2025/2026; existing businesses 2028 (≤S$200k), 2029 (≤S$1m), 2030 (≤S$4m), 2031 (>S$4m), with group/division and compulsory-registrant rules and entity exclusions. P335 retains the proper cohort row for tax-owner action. Earlier live audits observed pre-mandate rows marked overdue.
- **Impact:** False overdue/compliance queues for businesses not yet mandated or excluded; unnecessary or incorrect submissions.
- **Severity:** **High.**
- **Recommended fix:** Versioned applicability using registration basis/date, incorporation, annual supplies, group membership and exclusions; return `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `VOLUNTARY` or `UNKNOWN_REVIEW_REQUIRED` before document deadlines.
- **Confidence:** **Reasoned** from current source/register and Verified IRAS rules; live cohort matrix not rerun.

#### H-05 — InvoiceNow period membership uses the F5 tax point rather than its own transaction dates

- **Location:** Coverage source selectors and period assignment.
- **Description:** Coverage shares the F5 `COALESCE(tax_point_date, issue/document date)` basis rather than InvoiceNow issuance/posting-date rules.
- **Evidence:** Current IRAS defines supplies issuance, other-supplies posting and purchase issuance-or-posting cases; P335 re-validates the proper date/cohort issue as present; prior source/live reviews located the shared selectors and misclassification.
- **Impact:** Payment-driven tax-point changes can move documents into the wrong InvoiceNow period despite correct F5 treatment.
- **Severity:** **High.**
- **Recommended fix:** Independent direction-aware `invoicenow_transaction_date` and provenance (`ISSUE_DATE`/`POSTING_DATE`), taxpayer purchase basis, dry-run migration and boundary fixtures.
- **Confidence:** **Reasoned** from current P335 register and prior exact-source/live evidence; IRAS rule **Verified**.

#### H-06 — Filed GST figures and settlement lack comprehensive GL reconciliation

- **Location:** GST filing, override, apportionment and payment services.
- **Description:** P324/P330 fixed filed-Box-7-derived adjustments, but Box 6/other overrides, GST payment settlement and disclosed non-posting branches do not form a complete ledger reconciliation control.
- **Evidence:** Current apportionment code posts filed-figure adjustments and controlled reductions; P335 retains H-06 for accounting-owner disposition; earlier source review identified non-blocking apportionment and payment paths without GST-control journals.
- **Impact:** Filed statutory figures and GL can diverge outside the repaired branch; manual obligations may never be posted and settlement may lack double-entry evidence.
- **Severity:** **High.**
- **Recommended fix:** Accounting-owner posting matrix for Boxes 6/7, overrides, skips, payment/refund and sub-S$5 outcomes; reconcile 1600/2600 at filing/settlement; block or require accountable acknowledgement when reconciliation fails.
- **Confidence:** **Reasoned**; repaired Box-7 branch **Verified at source**, broader runtime reconciliation **Unverifiable here**.

#### H-07 — Restore rewrite accepts broad FK failures and has a non-atomic cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`; `z_sandbox_pg_complete_database_recovery.py`.
- **Description:** P330/P333 fixed original-name replay, double suffixes, missing assertions and abort traps. The replay still ignores psql exit status, tolerates all role/FK errors, can re-attach failed constraints `NOT VALID`, and drops both live DBs before two separate renames.
- **Evidence:** Current runbook uses `|| true`, accepts `OTHER - ROLE - FK == 0`, describes NOT VALID re-attachment, then drops both live databases before renaming the restore pair.
- **Impact:** Structurally complete but logically corrupt restores can pass; a mid-cutover fault can leave a mixed old/new pair or extended outage.
- **Severity:** **High.**
- **Recommended fix:** Zero unexpected errors; zero dev FK errors; only an explicit test-residue manifest on test; statutory row/checksum reconciliation; quarantine-rename live DBs first, verify the switched application, then drop quarantines after a rollback window.
- **Confidence:** **Verified at current source; destructive path deliberately not executed.**

### Medium

#### M-01 — A deposit can move the whole document's tax point

- **Location:** `apps/banking/services/payment_service.py`.
- **Description/Evidence:** Earlier exact-source review found payment date assigned to the document-level tax point; P335 retains M-07 for accounting-owner ruling. Current IRAS generally uses earlier invoice/payment with part-payment implications.
- **Impact:** Full invoice output tax may accelerate into the wrong period.
- **Severity:** **Medium.**
- **Recommended fix:** Model part-payment tax-point events or apply an approved invoice-tax-point rule; add quarter-crossing deposit/balance/credit-note tests.
- **Confidence:** **Reasoned; dynamic re-proof and tax ruling required.**

#### M-02 — Strict filing-MFA parity is unresolved for F7 request and amendment

- **Location:** `request_f7` and `amend_return`.
- **Description/Evidence:** P334/P335 completed deadline-extension step-up and strict gates. P335 explicitly registers request/amend strict parity separately; the P330 web `gst_amend` prompt addresses enrolled actors, not factor-less privileged policy.
- **Impact:** Inconsistent mandatory-MFA control across statutory correction workflows.
- **Severity:** **Medium.**
- **Recommended fix:** Control-owner ruling; if mandatory, apply identical strict gates/tests including grace, break-glass and permissions; otherwise document risk acceptance.
- **Confidence:** **Verified from current change/register evidence.**

#### M-03 — User-keyed re-authentication lock permits short cross-session denial

- **Location:** `core/services/auth_service.py` re-auth lane.
- **Description/Evidence:** P334 separated re-auth from account lock and P335 fixed race/expiry defects. P335 BE L-3 retains the user-pk key and recommends `sid` keying.
- **Impact:** A stolen session can repeatedly impede the legitimate user's password/MFA/passkey management for bounded 15-minute windows; email reset remains an exit.
- **Severity:** **Medium.**
- **Recommended fix:** Session-lineage/device keying with safe legacy fallback, out-of-band notices, cross-session isolation and cache-failure tests.
- **Confidence:** **Verified as a current documented design residual; not exploited.**

#### M-04 — SQL GST twin remains semantically drifted

- **Location:** `database_schema.sql gst.compute_f5_return` versus Python services.
- **Description/Evidence:** P335 confirms a due-date drift (`+ INTERVAL '1 month'` can yield 30 December vs last day) and a reverse-charge block missing the six-posting-type filter. A 12-file parity family exists; the function has no production caller.
- **Impact:** Direct SQL consumers can receive different statutory due dates/figures from API consumers.
- **Severity:** **Medium** because this is a SQL-first public computation surface, despite no production caller.
- **Recommended fix:** Ship registered v1.2.109 function rung/applier and execute identical month-end/mixed-document fixtures through both engines.
- **Confidence:** **Verified from current source-level reconciliation; SQL not executed here.**

#### M-05 — Atomic-write static gate misses assigned ORM writes

- **Location:** `scripts/atomic_error_lint_p159.py`.
- **Description/Evidence:** P335 fixed missing-ledger fail-open and import aliases but leaves assignment-shaped writes such as `entry = Model.objects.create(...)` outside its detector.
- **Impact:** Assigned write followed by typed refusal outside an atomic block may commit partial financial state while the gate stays green. No specific vulnerable production call is asserted solely from this limitation.
- **Severity:** **Medium.**
- **Recommended fix:** Inspect `ast.Assign`, `AnnAssign` and `NamedExpr`; add violating assignment fixtures and mutation proof.
- **Confidence:** **Verified tooling gap; call-site sweep still required.**

#### M-06 — Populated-upgrade proof begins at v1.2.102

- **Location:** `scripts/populated_upgrade_parity.py THE_CHAIN`.
- **Description/Evidence:** Current chain correctly covers p311/p318/p324/p325/p331/p332 through v1.2.108 with 11 dimensions and app-role probes; source explicitly leaves the full v1.2.89 replay registered.
- **Impact:** Older supported volumes may encounter unexercised rung gaps or drift.
- **Severity:** **Medium.**
- **Recommended fix:** Oldest-supported-rung matrix with populated data, replay, interruption/resume, wrong-baseline refusal and rollback on PG17; publish an explicit support floor if intentionally bounded.
- **Confidence:** **Verified source/scope; drill not rerun here.**

#### M-07 — Main branch is unprotected and recent commits are unsigned

- **Location:** GitHub branch and commit metadata.
- **Description/Evidence:** Branch API returns `protected:false`, required checks off; P335 commit returns `verified:false`, `unsigned`.
- **Impact:** Unreviewed/force-pushed changes can alter the accounting trust root without expected gates; provenance is weaker.
- **Severity:** **Medium.**
- **Recommended fix:** Required reviews/CI, linear history, signed maintainer commits, force-push/delete restrictions and published settings evidence; future audit remediation append-only.
- **Confidence:** **Verified through current GitHub API.**

#### M-08 — Pre-P330 coverage rows require explicit migration/rebuild

- **Location:** Coverage materialisation lifecycle.
- **Description/Evidence:** P330 fixed reverse-charge exclusion and BCRS amount logic; P335 separately retains the pre-P330 coverage rebuild. New builder correctness does not itself rewrite old rows.
- **Impact:** Existing tenants may retain stale `STANDARD_RATED`/overdue labels or inflated historical coverage amounts.
- **Severity:** **Medium.**
- **Recommended fix:** Dry-run/checksummed per-organisation rebuild with checkpoints, rollback, affected-row reporting and materialisation-version disclosure.
- **Confidence:** **Reasoned; affected-row count Unverifiable here.**

### Low

#### L-01 — Recovery-code regeneration remains unavailable

- **Location:** MFA recovery lifecycle / future v1.2.109 register.
- **Description/Evidence:** Remaining count and audited single-use consumption now exist; deliberate user rotation/regeneration remains registered.
- **Impact:** Users with exhausted or potentially disclosed sets lack a controlled self-service rotation path.
- **Severity:** **Low.**
- **Recommended fix:** Step-up-gated regeneration revoking the old set, notifying out of band and emitting non-secret audit evidence.
- **Confidence:** **Verified registered gap.**

#### L-02 — Rung-history checksum is not a complete state fingerprint

- **Location:** `core.schema_rung_history` apply-path stamps.
- **Description/Evidence:** Different rung rows can carry the same current-file hash; P335 explicitly classifies this as an intentional design choice.
- **Impact:** The checksum alone cannot prove catalog equivalence or absence of out-of-band DDL.
- **Severity:** **Low.**
- **Recommended fix:** Retain apply-file provenance and add a normalized catalog fingerprint/link to the 11-dimension parity report; do not silently redefine existing semantics.
- **Confidence:** **Verified design limitation.**

#### L-03 — Mobile safe-area treatment remains unimplemented

- **Location:** Web shell/mobile navigation.
- **Description/Evidence:** P335 added vh/dvh fallback and inert backdrop but deliberately did not add a no-op safe-area class without `viewport-fit=cover` and a coordinated layout review.
- **Impact:** Notched iOS devices may still obscure fixed/sticky controls despite Chromium geometry passes.
- **Severity:** **Low.**
- **Recommended fix:** Audit all fixed/sticky surfaces, adopt viewport/safe-area policy coherently and verify on physical iOS/device lab.
- **Confidence:** **Verified from current register; device behavior Unverifiable here.**

---

## 4. Schema regression deep dive — most critical component

### 4.1 Recent intended deltas

| Wave / rung | Current source change | Static assessment |
|---|---|---|
| **P324 / v1.2.105** | Adds nullable `gst.return.computed_boxes_snapshot` and `review_evidence` JSONB | Additive evidence model; no table/policy count change |
| **P325 / v1.2.106** | Five statutory-evidence org FKs `CASCADE → RESTRICT` | Retention tightening; census-blind |
| **P331 / v1.2.107** | Recreates `audit.append_event` with `RECOVERY_CODE_USED` in the user-auth whitelist | Closes fail-open missing audit event; function-body/census-blind |
| **P332 / v1.2.108** | Validates `chk_igds_evidence`; revokes direct app-role INSERT on `audit.event_log`; seed row | Constraint/ACL tightening; writers remain SECURITY DEFINER |
| **P332/P334 reload guard** | Pre-drop population probe, file-level `ON_ERROR_STOP`, explicit truthy force flag | Prevents accidental destructive reload, including `force_reload=0/false` bypass |

**Conclusion:** No new static regression was identified in these inspected deltas. The current DDL header and EOF agree at v1.2.108; the rung seed rows through v1.2.108 are present; recent changes are additive or tightening. This is **not** a fresh-load or runtime certification.

### 4.2 Prior dynamic evidence, kept distinct

Report `2026-12-29_4` executed seven fresh PostgreSQL 17.12 loads for v1.2.101–v1.2.106 and reported 48 objects / 158 policies, with catalog diffs limited to intended changes and a v1.2.101→v1.2.106 upgraded catalog identical to fresh v1.2.106. That is useful independent prior evidence; it was **not re-executed by this review** and does not cover v1.2.107/v1.2.108 dynamically.

### 4.3 Current schema/tooling residuals

- **M-04:** SQL GST function due-date and reverse-charge population drift.
- **M-05:** Atomic-write linter misses assignment-shaped ORM writes.
- **M-06:** Full older-history populated upgrade matrix not covered.
- **L-02:** Apply-file checksum is not a complete catalog-state fingerprint.
- **H-02:** Service-profile boot path can omit the checks intended to protect the schema's serving assumptions.

### 4.4 Required dynamic proof before release

1. Fresh v1.2.108 load on the exact production PG17 image with `ON_ERROR_STOP` and full 11-dimension census.
2. Current populated v1.2.102→v1.2.108 chain plus oldest supported baseline, replay and interrupted/resumed runs.
3. App-role negative tests: no tenant read without GUC, cross-org refusal, audit direct INSERT refusal and writer success.
4. Destructive guard tests on a populated sentinel database with absent/false/true/malformed force values.
5. SQL-vs-Python GST golden fixtures for month-end due dates and all document types.
6. Backup/restore rehearsal on an isolated cluster with statutory row/checksum parity and rollback proof.

---

## 5. MFA review

### 5.1 Controls now present at source

- Fernet-sealed TOTP secrets, pending/confirmed/revoked lifecycle, anti-replay counters and device locks.
- Single-use recovery codes, pepper support, remaining-count read and `RECOVERY_CODE_USED` audit emission.
- WebAuthn challenge/credential lifecycle, malformed transport normalization, passkey probe-lock recovery through password/admin recovery lanes.
- Separate re-auth lock lane with cold-key race and expired-lock fixes; stale enrolment expiry.
- Scoped/session-stamped step-up and web `gst_amend` flows.
- Fetch Metadata and Origin checks on login, refresh, logout and WebAuthn assertion-finish cookie-minting routes.
- Strict filing MFA and step-up on F7 deadline extension; consistent typed envelopes.
- Production profile denylists published signing/envelope keys and validates RP/runtime-role/recovery posture.

### 5.2 Remaining MFA findings

- **C-01:** Known development trust root on the public mirror dominates all factor controls.
- **H-02:** Service profile bypasses production MFA/key/runtime checks.
- **M-02:** Strict factor-less privileged parity unresolved for F7 request/amendment.
- **M-03:** User-keyed re-auth lane permits bounded cross-session denial.
- **L-01:** Recovery-code regeneration missing.

### 5.3 What was not proved

No shared-account MFA state was changed. No TOTP enrollment, recovery-code consumption, passkey ceremony, step-up or lockout scenario was executed in this interface. Prior project e2e claims are not relabeled as this review's results.

---

## 6. GST and regulatory review

### 6.1 Current IRAS versus LedgerSG mapping

| Meaning | LedgerSG static model | Current IRAS primary guidance | Assessment |
|---|---|---|---|
| Tourist refund | Box 10 | Box 10a | Subfield mapping required |
| Bad-debt / reverse-charge refunds | Box 11 | Box 10b | Mismatch |
| Pre-registration claims | Box 12 | Box 10c(i) | Mismatch |
| Total revenue | Box 13 | Box 11 | Mismatch |
| Reverse-charge imports/LVG | Box 14 | Box 12 (value subfields in guidance) | Mismatch |
| Remote-services marketplace | Box 15 | Box 13a | Mismatch |
| LVG marketplace/redeliverer | Box 16 | Box 13b | Mismatch |
| Own imported LVG | Box 17 | Box 14 / 14a in F7 correction guidance | Mismatch |
| IGDS | Boxes 18–21 | Boxes 15a–15d | Mismatch |
| Net GST | Boxes 8 plus derived 18/20 | Current F5 uses Box 8; F7 asks Boxes 1–14 | Versioned export required |
| SCTP reviewer | No identified model | Required declaration for approver-filed periods beginning on/after 2027-01-01 | Missing effective-dated declaration |

This finding does **not** imply that historical IRAS forms never used LedgerSG's layout. It requires a tax-owner-approved effective-dated model rather than retrospective mutation.

### 6.2 GST accounting closures that hold at source

- Compute-time and review-stage evidence persists.
- Filing declaration uses the persisted compute baseline.
- Box 7 adjustment derives from the filed value, cent-quantised HALF_UP.
- Below-direct Box 7 posts a controlled reduction instead of leaving the old S$8-class mismatch.
- F7 supersession and apportionment reversals are typed/persisted.
- Residual input tax with no attribution basis requires acknowledgement.
- Zero-cent allocation legs are dropped without changing exact totals.
- Period creation is atomic and expired F7 compute/review is refused.

### 6.3 InvoiceNow primary rules checked

Current IRAS confirms:

- Phased obligations for new voluntary registrants from 2025/2026 and remaining businesses from 2028–2031.
- Excluded overseas entities and businesses liable to register wholly due to reverse charge.
- **Reverse-charge transactions themselves need not be submitted**, which supports the P330 builder fix and does not eliminate organisation-level applicability logic.
- Earlier of actual GST filing date and filing due date.
- Direction-specific issuance/posting transaction-date rules.

### 6.4 Local state is not external proof

A local `FILED` status, free-text filing reference, AP `DELIVERED` state or configured Storecove adapter is not an IRAS myTax acknowledgement, C5 activation, accredited IRSP status or external statutory receipt. Product copy and release decisions must preserve that distinction.

---

## 7. Public-surface and E2E evidence

### 7.1 Executed in this review

| Scenario | Method | Observed result | Verdict / confidence |
|---|---|---|---|
| Repository HEAD | GitHub API | `main` = `6bc96db9`; P335 = `307f80f2` | **Verified** |
| API health | GET `/health/`, `/api/v1/health/` | Healthy/connected, `audit_emit` 27 with zero failed/critical at second observation, both corpora unloaded, no build SHA | Reachable; H-01 **Verified** |
| Web root | GET public root | HTML includes development/HMR/React development/next-devtools assets | Reachable; H-01 **Verified** |
| Login view | GET `/login/` | Email/password labels and forgot/register links returned | Read-only render **Verified**; no submit |
| Django admin | GET `/admin/login/` | Django administration login returned | H-01 **Verified** |
| Governance | GitHub branch/commit APIs | `protected:false`; required checks off; P335 unsigned | M-07 **Verified** |
| Regulatory rules | Official IRAS F5/F7/InvoiceNow pages | Current mapping, SCTP, phases, dates, exclusions captured | H-03/H-04/H-05 **Verified primary sources** |

### 7.2 Not executed — explicit, not a pass

- Demo authentication and authenticated dashboard navigation.
- Contact/invoice/approval/payment/allocation/void/credit-note workflows.
- GST compute → review → file → F7 amend → pay/settle scenarios and GL reconciliation.
- MFA enrollment, TOTP/recovery login, WebAuthn ceremony, step-up, lockout and teardown.
- Synthetic organisation creation/cleanup and session logout.
- Fresh PG17 schema load, populated upgrade drill, RLS smoke and recovery rehearsal.
- Backend pytest, frontend vitest, Playwright, lint/type/dependency gates.

**Reason:** The available interface provided read-only source/URL retrieval, not arbitrary POST/session browser automation or a local Docker/PG17/test runtime. The supplied demo credential was not used or stored. No live writes occurred, so no cleanup was required.

### 7.3 Required next E2E matrix on a contained synthetic tenant

1. Named Owner + Viewer + Accountant users; organisation and role isolation.
2. Standard/zero/exempt/reverse-charge/BCRS invoices and credit notes across period boundaries.
3. Deposit/part-payment, full payment, void/unallocate/reconcile and FX cases.
4. Mixed F5 computation with independent expected boxes; current-form transcription fixture.
5. Review override above/below direct Box 7, Box 6 override, filing declaration and 1600/2600 reconciliation.
6. F7 request/deadline/extension/amend/reversal, F8 final return and sub-S$5 settlement.
7. TOTP enrollment/replay/recovery/disable, passkey registration/login/removal, step-up scopes and recovery reset.
8. InvoiceNow cohort/date/exclusion matrix and migration of pre-P330 rows.
9. Reload guard, oldest supported upgrade, RLS negative probes and isolated recovery rehearsal.
10. Logout/session cleanup and evidence that no external IRAS/Peppol submission occurred.

---

## 8. Prior-round reconciliation

### 8.1 Source-confirmed closures retained

| ID | Closure | Wave / evidence | Remainder |
|---|---|---|---|
| R-01 | Restore fresh-name order and abort traps | P330/P333 | H-07 validation/cutover residuals |
| R-02 | Below-direct Box 7 controlled GL reduction | P330/P333 | Broader H-06 reconciliation |
| R-03 | Durable compute/review evidence | P324/v1.2.105 | — |
| R-04 | Persisted F7 supersession/reversal result | P324 | — |
| R-05 | Unknown organisation PATCH fields refused | P324 | — |
| R-06 | Zero-basis residual acknowledgement | P325/P326 | — |
| R-07 | Current applier chain reaches v1.2.108 | P325–P332 | M-06 older history |
| R-08 | Populated reload guard and truthy force check | P332/P334 | Dynamic release rehearsal still required |
| R-09 | Recovery-code audit event works through writer whitelist | P331/v1.2.107 | — |
| R-10 | Passkey probe locks cleared by recovery lanes | P330 | — |
| R-11 | Re-auth separate from account lock; race/expiry fixed | P334/P335 | M-03 user-keyed lane |
| R-12 | Enrolment TTL and recovery remaining count | P334 | L-01 regeneration |
| R-13 | WebAuthn transports/grouped recovery input hardened | P331 | — |
| R-14 | Fetch Metadata + Origin guards on four cookie-minting routes | P333–P335 | Live cross-browser matrix not run here |
| R-15 | F7 deadline extension step-up + strict filing MFA | P334/P335 | M-02 request/amend parity |
| R-16 | Web amendment step-up/retry feedback | P328–P335 | — |
| R-17 | Bounded, stably ordered coverage reads | P330/P333 | — |
| R-18 | Reverse-charge and BCRS coverage builder fixed | P330 | M-08 persisted rebuild |
| R-19 | Decimal expansion capped at 64 digits | P330 in current `decimal-gate.ts` | — |
| R-20 | ORM/DDL retention mirrors strengthened | P318/P324/P325 | Dynamic deletion proof remains release gate |
| R-21 | Atomic period creation and expired-F7 refusals | P333 | — |
| R-22 | Zero-cent apportionment legs dropped | P333 | — |

### 8.2 Requested reports

| Report | Baseline | Closed since | Still carried / refined |
|---|---|---|---|
| `2026-12-29_1` | P329 / v1.2.106 | Below-direct Box 7; bounds; reverse-charge/BCRS; restore order | C-01/C-02/H-01; mandate/date; older drill; governance |
| `2026-12-29_2` | P329 / v1.2.106 | Restore; decimal gate; current chain; coverage bounds | Key/incident/public mirror; InvoiceNow; branch |
| `2026-12-29_3` | P329 / v1.2.106 | Evidence/supersession; below-direct GL; Payment PROTECT; current rungs | Trust root; InvoiceNow statutory model; independent assurance |
| `2026-12-29_4` | P325+ / v1.2.106 | Passkey recovery; webauthn copy; amend UI; re-auth account lock; enrolment/audit; reload guard; S-1/S-4/S-5 | Service profile; re-auth/step-up design; regeneration; SQL twin; filed GL; deposit; restore residual |
| `2026-12-29_5` | P325+ / v1.2.106 | Negative Box 7; reverse-charge/BCRS; default pagination | Current form mismatch independently confirmed; date/cohort; public trust |
| `2026-12-28_4` | P323 / v1.2.104 | F7 persistence; org PATCH; evidence; residual ack; retention; current chain | Security/deployment/InvoiceNow; independent runtime proof |
| `2026-12-28_3` | P323 / v1.2.104 | ORM retention; F7 reversal; box bounds; apportionment; required token claims | C-01/C-02/H-01; InvoiceNow; governance/full-gate reproduction |

### 8.3 Claims intentionally not carried forward

- **“Every InvoiceNow reverse-charge/BCRS defect remains open” — false at current source.** P330 fixed builder classification and amount basis; cohort/date and persisted migration remain separate.
- **“Below-direct Box 7 still skips with `derived_negative`” — false at current source.** P330 posts the controlled reduction.
- **“The schema reload guard requires the caller to set ON_ERROR_STOP” — false.** The schema itself sets it before the guard.
- **“The original restore runbook still double-suffixes and drops first” — false at current source.** P330/P333 rewrote it; H-07 records only residuals.
- **“Bad-debt/pre-registration boxes should be added again to net GST” — not accepted without a tax ruling.** Current guidance includes their amounts in Box 7; standalone declaration boxes are not automatically an additional Box 8 term.
- **“All-green project suites are independently verified here” — false.** They remain Project-reported.

---

## 9. Risk-ordered remediation roadmap

| Order | Action | Owner | Done-when evidence |
|---:|---|---|---|
| 1 | Contain public mirror; rotate signing/MFA/AP/recovery keys and demo credential; revoke sessions/PAT; inspect artifacts | Security + Platform | Hostnames gated/withdrawn; all published candidates fail; lineage revocation and incident closure published |
| 2 | Unify service/production security gates; deploy production artifacts | Platform + Backend | Effective-config parity tests; no dev/HMR/admin/detail health; build SHA present; filing MFA default on |
| 3 | Implement effective-dated current F5/F7/F8 form + SCTP declaration | Tax owner + GST engineering | Signed mapping ADR, versioned schema/export/evidence, golden pre/post-2027 fixtures |
| 4 | Implement InvoiceNow applicability and independent transaction dates | Tax owner + InvoiceNow engineering | Cohort/date/exclusion golden matrix; no false pre-mandate overdue; migration dry-run and rebuild report |
| 5 | Complete filed-GL/payment reconciliation and deposit tax-point ruling | Accounting owner + GST engineering | 1600/2600 reconciles for overrides/F5/F7/pay/refund; deposit boundary scenarios pass |
| 6 | Finish restore validation and quarantine-based reversible cutover | Platform + DBA | Zero unexpected/FK errors on dev; statutory parity; isolated rollback rehearsal |
| 7 | Ship SQL twin rung, assigned-write lint and recovery regeneration | Backend + Security | Dual-engine parity; assignment mutation fails gate; audited regeneration journey |
| 8 | Expand populated upgrade coverage to supported floor | DBA + QA | PG17 matrix including populated/replay/interruption/app-role/rollback evidence |
| 9 | Enable branch protection, required reviews/CI and signed commits | Engineering leadership | Branch settings evidence; append-only remediation process |
| 10 | Execute contained authenticated E2E and full frozen-artifact gates | QA + Platform | Raw logs for backend/web/e2e/RLS/PG17/recovery; synthetic cleanup and no external submissions |

---

## 10. Assurance limits and pre-mortem

### A-01 — Dynamic schema assurance

No fresh v1.2.108 PG17 load or v1.2.108 populated upgrade was run in this review. Required: exact container/PG17 runtime and raw catalog/test output.

### A-02 — Project test corpus

P335 reports 5,750 backend, 1,506 web unit and 92 e2e tests, clean lint/type gates and parity. These counts are **Project-reported**, not this review's results. Required: frozen checkout, supported runtime, full raw logs and artifact hash.

### A-03 — Authenticated workflows and MFA ceremonies

Not executed. Required: browser/HTTP automation with arbitrary POST/session handling on an access-contained synthetic tenant, with cleanup and no third-party submissions.

### A-04 — Deployment, credential and legal posture

Current private environment values, registry/session revocation, Cloudflare Access configuration, external myTax/AP receipts, legal interpretations and production customer scale cannot be established from public source alone. Required: owner evidence and tax/legal sign-off.

### Pre-mortem

- **Malicious input:** Decimal bounds, typed errors, strict serializers and key/Origin controls are substantial; public signing-root and service-profile gaps remain dominant.
- **Concurrency:** Filing row locks/idempotency/reversal controls exist at source; no concurrency stress test was run. Re-auth and assigned-write residuals remain.
- **Scale/bounded reads:** Coverage now defaults to 200 with totals and stable order; no >100k-document load test was run.
- **Partial upgrade/network failure:** Current rung chain and recovery ordering improved; older upgrade coverage, restore error filtering and reversible cutover remain open.
- **Empty/null/legacy data:** Evidence snapshots have honest legacy fallbacks; pre-P330 coverage rows and effective-dated regulatory versions require data migration rather than code-only fixes.
- **Credential compromise:** Production denylists help only profiles that invoke them; public development and service-profile paths can bypass that assurance.

---

## 11. Verification ledger

| Check | How | Result | Confidence |
|---|---|---|---|
| Repository identity | GitHub APIs/raw source | HEAD and P335 pinned | Verified |
| Architecture/operations | Requested project and Docker documents | SQL-first/RLS/MFA/GST/container topology traced; no claim of local full-suite execution | Verified source |
| Public health | Two unauthenticated GETs | Healthy/connected; telemetry and unloaded corpora; no SHA | Verified |
| Public web/admin | Unauthenticated GETs | Development assets and Django admin present; login labels render | Verified |
| Schema recent commits | DDL/history inspection | No new static v1.2.107–v1.2.108 regression identified; dynamic proof not run | Reasoned for runtime, Verified static |
| MFA/GST current state | Source and current P330–P335 records | 22 closures separated from residuals | Verified at source |
| IRAS rules | Official primary pages | Form mapping/SCTP/cohorts/dates/exclusions confirmed | Verified |
| Prior audits | Seven requested reports reconciled by root cause | Fixed items closed; open items carried; false/stale claims rejected | Verified source |
| Authenticated E2E | Not available | Not run; no credentials used; no writes | Unverifiable |
| Full local gates | Not available | Not run; project counts not independently reproduced | Unverifiable |

## 12. Primary evidence links

- Repository: <https://github.com/nordeim/ledgersg>
- Audited HEAD: <https://github.com/nordeim/ledgersg/commit/6bc96db96b6baadbe35b7d602ece3504c3483dc9>
- P335 application wave: <https://github.com/nordeim/ledgersg/commit/307f80f2d9a0dbe9e4236bfd89a8f84fda4b97fc>
- Current schema: <https://raw.githubusercontent.com/nordeim/ledgersg/main/apps/backend/database_schema.sql>
- Current P335 reconciliation register: <https://raw.githubusercontent.com/nordeim/ledgersg/main/docs/REMEDIATION_PLAN_2026-12-30_P335.md>
- IRAS Completing GST returns: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS F7 corrections: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
- IRAS GST InvoiceNow Requirement: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- Public web: <https://ledgersg.jesspete.shop/>
- Public health: <https://ledgersg-api.jesspete.shop/health/>
- Branch metadata: <https://api.github.com/repos/nordeim/ledgersg/branches/main>

---

**Final gate:** Every requested report is represented; schema, MFA and GST receive dedicated analysis; recent closures are not reopened as stale findings; current IRAS primary sources are cited; every unexecuted scenario is explicitly marked rather than presented as a pass. **NO-GO stands until the critical trust-boundary, deployment, current-form and statutory InvoiceNow issues are closed and independently re-verified.**
