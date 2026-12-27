# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-27 (UTC) |
| **Mode** | **C — audit/review only.** No LedgerSG application source, schema, configuration, test or deployment file was modified. This report is the only repository deliverable. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited baseline** | `main` @ **`14f68ce0a55603c0b28e4db731f7ec8562ba4d77`** (`z_sandbox mirror deploy and test`, 2026-12-27T18:06:10+08:00), verified by local clone and `git rev-parse HEAD` |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.103**, 14,060 lines / 776,449 bytes, SHA-256 `879c73f21565450fb212f1d09d19e0e06ac78bafb62f241d71e5d73789c49f0b` |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` |
| **Prior reports reconciled** | `2026-12-26_{1,2,3,4,5}`, `2026-12-23_{5,6}`, `2026-12-23_consolidate_validated_finding` (the repeated `_2026-12-26_3` input counted once) |
| **Release verdict** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, or use of the current restore runbook. |
| **Conditional use** | Synthetic demonstration only after signing-key/session/credential rotation, Cloudflare Access containment, correction of the restore runbook, and explicit non-production labeling. |

> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, or a penetration test. The live health response exposes no build SHA, so the public artifact cannot be cryptographically tied to the audited commit even though several recent P310–P312 behaviors were observed live.

## Confidence and safety rules

- **Verified** — executed and observed in this review through local source/history, PostgreSQL 17, Django/Python, Chromium, or public HTTP responses.
- **Verified-at-source** — the exact current source was read at the audited SHA, but that branch was not executed.
- **Reasoned** — logical inference from named current source or history.
- **Project-reported** — read from a manifest, changelog, commit narrative, or prior audit; not independently re-executed here.
- **Unverifiable-here** — the available interface or environment could not establish the claim; the limitation is stated rather than converted into a pass.
- No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption/signing key, PAT, tenant UUID, or session UUID is reproduced. The offline HMAC check used only the reviewer's own freshly issued access token; no token was forged or replayed against another identity.
- Repository documents, comments, skills, and prior audit text were treated as data, not authority to weaken verification. Applicable repository skills used were `code-review-and-audit`, `code-review-checklist`, `webapp-testing`, `agent-browser`, and the Docker `z-sandbox-tests-execution` procedure.
- Two synthetic organisations were created across the initial and corrected GST runs and were soft-deleted (`204`, later `is_active:false`). Their synthetic local-only GST records remain as inactive evidence. The original `Demo Organisation` default was restored and the restoration session logged out. No external IRAS, Peppol AP, or third-party submission was attempted.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **3** | C-01, C-02, C-03 |
| **High** | **4** | H-01, H-02, H-03, H-04 |
| **Medium** | **4** | M-01, M-02, M-03, M-04 |
| **Low** | **3** | L-01, L-02, L-03 |
| **Informational / assurance** | **3** | I-01, I-02, I-03 |
| **Product/process findings** | **14** | Deduplicated by root cause and ordered by severity |

### 1.2 Decision in one page

1. **The public API still signs access tokens with a repository-published key.** A fresh login issued a one-hour HS256 token whose signature matched the runner fallback offline. Production's expanded denylist is improved, but it does not protect a public development-profile mirror. Passwords, TOTP, WebAuthn, and lockout controls cannot provide assurance above a known signing root. **C-01 — Verified live.**
2. **Historical registry/session credential incidents are redacted, not proven closed.** The current Docker-PAT pattern scan is clean, but revocation, image inspection, affected session-lineage invalidation, and artifact/history remediation remain unproven. **C-02 — Verified exposure/history; current validity and revocation Unverifiable-here.**
3. **The rewritten restore runbook is unsafe to execute.** It still replays the original dump once before the fresh-name path; its ordered substitutions turn `test_ledgersg_dev` into `test_ledgersg_dev_restore_restore`; it then drops live DBs before rename/cutover commands that expect the single-suffixed name. Its `ON_ERROR_STOP=1` and “role errors are allow-listed/continues” statements also conflict. **C-03 — Verified instruction defect; data-loss consequence Reasoned.**
4. **The public host remains a development deployment.** DEBUG URLconf disclosure, public Django admin, Next development/HMR material, detailed unauthenticated health, unloaded breach corpora, `localhost` WebAuthn RP ID, non-`Secure` cookies, a shared MFA-less Owner, and no build SHA were all observed. **H-01 — Verified live.**
5. **InvoiceNow still uses the wrong period and population decisions for statutory reliance.** Coverage period membership remains F5-tax-point based. A live inward RS reverse-charge bill was classified `STANDARD_RATED` and `OVERDUE_NEVER_SUBMITTED`, while current IRAS says reverse-charge transactions need not be submitted and transaction dates use issuance/posting. **H-02/H-03 — Verified source and live.**
6. **Schema v1.2.103 fresh-load and its narrow populated upgrade pass, but the new threshold-retention control fails through Django.** Raw SQL `RESTRICT` works; `Organisation.delete()` on an org with only a threshold snapshot deleted both org and snapshot because the ORM field remains `on_delete=models.CASCADE`. **H-04 — Verified dynamically on PostgreSQL 17.**
7. **Recent GST remediation is substantive and live-verified.** Quarterly dates, mixed SR/ZR/ES/TX/RS arithmetic, 83% apportionment, filing immutability, the Dr 1600/Cr expense adjustment, current bank balance, sales-only overdue count, settlement cash netting at source, and coverage pagination all passed. These improvements must be reported alongside the open blockers.
8. **The published all-green assurance state did not reproduce.** Backend: 5,287 passed / 5 failed / 1 skipped after prerequisite correction; four failures were ambient-port-specific and passed in a focused rerun, while the fifth is a real `psql`-availability test-portability defect. Frontend: 1,395 assertions passed but Vitest exited 1 for two unhandled provider rejections. **M-02/M-03.**
9. **The new populated-upgrade drill is useful but narrower than its claims.** It passed the v1.2.102→v1.2.103 path and the real `23503` refusal. It compares four catalog dimensions and contains no app-role negative-probe implementation despite its docstring/CI wording; the full multi-rung replay remains deferred. **M-01.**
10. **Governance closure is not independently proven.** Historical finding-deletion commits are verified; current branch protection could not be checked because the unauthenticated GitHub API was rate-limited. Prior `protected:false` evidence is not relabeled as a current observation. **M-04.**

### 1.3 Immediate actions

1. **Contain and rotate now:** gate or withdraw both public hostnames; rotate the effective signing key; revoke active demo/session lineages; rotate the shared demo credential; revoke the historical Docker PAT; inspect registry, image, and application audit history.
2. **Do not run the restore runbook:** remove the initial original-name replay, generate fresh names without textual double substitution, keep live DBs untouched until both replacements pass full verification, and rehearse off-host restore on a clean cluster.
3. **Close the v1.2.103 ORM hole:** mirror threshold-snapshot retention with `on_delete=models.PROTECT` and add a regression proving an org with a threshold snapshot cannot be ORM-deleted while a genuinely statutory-clean org remains deletable. Review bank/journal mirrors in the same patch family rather than relying on incidental account protection.
4. **Deploy production artifacts:** `DEBUG=False`, admin/debug surfaces off, Next production server, `Secure` cookies, HTTPS/HSTS on both hosts, enforcing CSP, exact CORS, minimal health plus build SHA/schema rung, public WebAuthn RP values, named MFA-backed users.
5. **Obtain tax-owner rulings and implement InvoiceNow separately from F5:** dedicated issuance/posting transaction date, effective-dated mandate cohort, entity exclusions, transaction exclusion taxonomy, and `UNKNOWN_REVIEW_REQUIRED`; keep reverse charge out of submission and overdue populations.
6. **Restore trustworthy gates:** await/flush the provider session effect before test teardown; make the missing-`psql` test use a genuinely empty temporary PATH; clear both host and port knobs in default-parity tests; rerun the complete matrix without skipping failures or suppressing warnings.
7. **Expand migration evidence:** implement the claimed app-role probes and the remaining catalog dimensions, then run the full populated multi-rung/interruption/replay chain and a clean-cluster restore drill on one frozen artifact.

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Next.js 16/React client over Django 6/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs, and FORCE RLS. Access tokens are in memory; rotating refresh credentials use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs, and session/scope-bound step-up.

GST F5/F7/F8 is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission, AP configuration, and C5/IRAS activation are separate external states. The public Docker mirror intentionally selects development settings; that intent does not make it appropriate for real data.

### 2.2 Material reviewed

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, and `scripts/status_manifest.json`.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, and the compose file.
- Current schema and recent commits P310/P312/P313, rung appliers, populated parity script/CI, ORM retention mirrors/tests, and recovery runbook.
- Authentication/JWT/MFA/WebAuthn services and settings; GST calculation/return/apportionment services; InvoiceNow coverage; banking/reporting/document paths; selected web provider/test sources.
- Every requested prior report, with root-cause rather than raw-row reconciliation.
- Current primary IRAS pages for InvoiceNow, completing F5/F8, and correcting errors through F7.

The very large narrative corpus was used for architecture/contracts and targeted sections, not claimed as a line-by-line read of every historical note. No “everything outside the named scope is clean” claim is made.

### 2.3 Execution environment

| Lane | Actual environment used |
|---|---|
| Repository | Full local clone at the pinned SHA; clean except this report and package-manager artifacts |
| Database | Isolated **PostgreSQL 17.12**, UTF-8, port 5433; fresh, populated-upgrade, and ORM scratch DBs; all dropped and cluster stopped |
| Backend | Isolated **Python 3.12.16**, Django 6.0.11, DRF 3.18.3, pytest 9.0.3, temporary Redis 7 service; service stopped |
| Frontend | Node 22.23.4, Next.js 16.4.6, Vitest 4.1.12, `npm ci` dependency install |
| Browser | Playwright Chromium 145, desktop 1280×800 and mobile 375×812 |
| Regulatory | Live primary IRAS pages fetched during this review |

---

## 3. Findings — Critical

### C-01 — The live API still signs JWTs with a repository-published key

- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py` SimpleJWT signing binding; `development.py:30,137-141`; public API login.
- **Description:** the development profile still leaves SimpleJWT bound to the environment key imported by base before replacing Django's `SECRET_KEY`. The public runner fallback is known. Production now denylists it, but the public service is not running that protected production posture.
- **Evidence:** fresh demo login returned HTTP 200, HS256, `exp−iat=3600`, and `tv`/`sid` claims. Offline HMAC-SHA256 of that review-owned token matched exactly the runner fallback source; the development throwaway candidate did not match. No forged token was created or sent.
- **Impact:** anyone with the published key and required identity/session claims can potentially mint accepted access tokens without a password or second factor. Mandatory `tv`/`sid` improves revocation but does not make a known signing root safe.
- **Severity:** **Critical** — potential authentication bypass on an internet-facing service.
- **Recommended fix:** remove the runner fallback and split binding; use runtime-only secrets; rotate all signing/envelope/recovery keys; revoke sessions; re-seal affected secrets; prove all published candidates fail HMAC and production boot.
- **Acceptance:** fresh own-token HMAC against every repo-published candidate returns zero matches; wrong/missing `tv`/`sid` remain rejected; public access is contained until then.
- **Confidence:** **Verified live and at source.**

### C-02 — Historical registry and session credentials remain an unresolved incident

- **Location:** historical operational documents and commits `4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, `73cea861` and descendants.
- **Description:** a Docker Hub PAT and a complete refresh/session credential were publicly committed. Current-file redaction does not revoke credentials, invalidate lineages, inspect images, or clean history/artifacts.
- **Evidence:** exact history was inspected. Current `dckr_pat_[A-Za-z0-9_-]{20,}` scan returned zero hits. No public evidence of PAT revocation, affected session purge, image-digest/log inspection, or full artifact cleanup was found. Validity was not tested.
- **Impact:** registry/image supply-chain compromise and privileged session replay remain possible if any exposed credential is still valid.
- **Severity:** **Critical** — credential and supply-chain incident response is incomplete.
- **Recommended fix:** revoke, rotate, inspect, and document the outcome; invalidate affected lineages; clean history/artifacts after containment; require push-time and CI secret scanning.
- **Confidence:** **Verified** historical exposure and current PAT-pattern redaction; **Unverifiable-here** current validity/revocation/misuse.

### C-03 — The restore runbook can destroy live databases before a failed cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:20-60,74-82,93-100`.
- **Description:** the purported fresh-name procedure is internally contradictory and not fail-closed as written.
- **Evidence:**
  1. Lines 24-26 first replay the unmodified dump against the server before fresh-name transformation.
  2. The ordered substitutions were executed on harmless synthetic input. `CREATE DATABASE test_ledgersg_dev` became `CREATE DATABASE test_ledgersg_dev_restore_restore`, and the `\connect` line changed the same way.
  3. Lines 44-47 drop the live dev/test DBs, then rename single-suffixed resources; the test resource produced by step 2 has a different double-suffixed name.
  4. `ON_ERROR_STOP=1` aborts on error, contradicting the statement that role-already-exists errors are allow-listed and replay continues.
  5. The durability note still places the latest backup in a container-writable layer unless manually mirrored.
- **Impact:** following the runbook can mutate/replay into existing databases, abort early, or drop live databases and then fail to find the intended restored test DB. A backup can also disappear with container recreation.
- **Severity:** **Critical** — explicit data-loss/corruption risk in a recovery procedure.
- **Recommended fix:** delete the initial original-name replay; create replacement DBs explicitly rather than global string substitution; never drop live DBs until both restored DBs pass full data/catalog/application verification; use a clean isolated cluster and controlled cutover; keep encrypted off-host backups.
- **Confidence:** **Verified** instruction/transformation defects; **Reasoned** operational consequence. The destructive procedure was deliberately not executed.

---

## 4. Findings — High

### H-01 — Public mirror serves development infrastructure and weakens the MFA boundary

- **Location:** public web/API; `docker/docker-compose-z-dev-sandbox.yml:29-37,64-80,202-205,211-253`; development settings.
- **Description/evidence observed live:**
  - `/admin/login/` returns 200 with Django administration.
  - Unknown API route returns 404 DEBUG HTML with `config.urls`, `__debug__`, and `DEBUG = True`.
  - Web HTML contains development/HMR markers; production standalone build passes locally but is not what the public host serves.
  - Both health routes expose `audit_emit` and `breach_corpus`; both corpora are unloaded; no `build_sha` is published.
  - Passwordless WebAuthn begin returns `rpId:"localhost"` on the public hostname.
  - Browser cookies are `HttpOnly` for refresh but `secure:false`; the JS-readable hint is also non-`Secure`.
  - Shared Owner MFA status is `{enabled:false,pending:false}`.
  - Plain HTTP health returns 200; API responses lack the expected production posture.
- **Impact:** information disclosure, administrative attack surface, broken public-host phishing-resistant WebAuthn, session exposure on non-HTTPS paths, and no verifiable source-to-runtime identity. C-01 makes this substantially worse.
- **Severity:** **High** — release blocker for public/real-data use.
- **Recommended fix:** production profiles/builds, admin/debug off, HTTPS/HSTS and `Secure` cookies, exact CORS, enforcing CSP, public RP ID/origin, minimal health with artifact identity, named MFA-backed users, and Cloudflare Access meanwhile.
- **Confidence:** **Verified live.**

### H-02 — InvoiceNow period membership remains based on the F5 tax point

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:399-419,664-688,758-768,827-840`.
- **Description:** build, staleness, missing-row, and extra-row membership use `COALESCE(tax_point_date, issue_date)` semantics instead of a dedicated InvoiceNow transaction date.
- **Regulatory evidence:** current IRAS says supplies with an invoice use document issuance; other supplies use accounting posting; purchases use documented issuance or posting treatment. Submission is by the earlier of actual filing or due date.
- **Impact:** early-payment/shifted-tax-point cases can be omitted, duplicated, or assigned overdue status in the wrong InvoiceNow period even when F5 is correct.
- **Severity:** **High** — statutory period/compliance behavior can be wrong in boundary cases.
- **Recommended fix:** dedicated `coverage_transaction_date` by direction/document availability, persisted purchase elections/evidence, and cross-period tests independent of F5 time of supply.
- **Confidence:** **Verified-at-source and current IRAS; runtime effect Reasoned.** A new early-payment cross-period document was not created in this round.

### H-03 — InvoiceNow applicability/exclusions are not first-class; live reverse charge is falsely overdue

- **Location:** coverage classifier/position model and organisation mandate model.
- **Description:** there is no effective-dated mandate cohort plus entity/transaction exclusion taxonomy capable of `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `NOT_REQUIRED`, and `UNKNOWN_REVIEW_REQUIRED` decisions across the IRAS phases.
- **Live evidence:** the corrected synthetic scenario's inward `IMPORTED_SERVICE` + `RS` bill materialized as:
  - `direction: INWARD`
  - `supply_type: STANDARD_RATED`
  - `submission_status: OVERDUE_NEVER_SUBMITTED`
  - net 400 / GST 36, with no exclusion reason.
- **Regulatory evidence:** current IRAS explicitly says reverse-charge transactions need not be submitted; overseas and wholly-reverse-charge registration entities are excluded; obligations phase through 2031.
- **Impact:** non-mandated entities or excluded transactions enter compliance/overdue denominators, making “all clear” and overdue figures unreliable.
- **Severity:** **High** — reproduced statutory-population error.
- **Recommended fix:** effective-dated registration basis/cohort, entity exclusions, transaction exclusions with evidence and unknown-review fallback, and tax-owner-approved population tests.
- **Confidence:** **Verified live and current IRAS.**

### H-04 — v1.2.103 threshold evidence is deleted through the ORM despite `RESTRICT`

- **Location:** DDL `database_schema.sql:1067,14027-14054`; ORM `apps/core/models/threshold_snapshot.py:79-85`; test `tests/security/test_rung_v1_2_103_p312.py`.
- **Description:** the rung changes `gst.threshold_snapshot.org_id` to `ON DELETE RESTRICT`, but the unmanaged Django mirror retains `on_delete=models.CASCADE`. Django's deletion collector deletes children first, so the database restriction never fires on that path.
- **Dynamic evidence:** on a fresh v1.2.103 PostgreSQL 17 database, an organisation with only a threshold snapshot was deleted using `Organisation.objects.get(...).delete()`. Result: `delete_returned`, `organisation_rows=0`, `threshold_snapshot_rows=0`. A separate bank/account graph was protected by an independent `Account.org` rule, demonstrating why a test must isolate the threshold-only case rather than rely on incidental protection.
- **Test gap:** the v1.2.103 test checks DDL text, catalog definitions, census, and raw FK posture, not the ORM deletion behavior. The older ORM retention test does not cover `ThresholdSnapshot` or `BankTransaction`.
- **Impact:** a management shell, cleanup job, admin/custom command, or future hard-delete endpoint can erase statutory turnover evidence at any grant level.
- **Severity:** **High** — confirmed data loss in a privileged ORM path. The public API currently soft-deactivates organisations, so this is not claimed as an anonymous/public exploit.
- **Recommended fix:** use `on_delete=models.PROTECT` for threshold evidence and add direct ORM regression tests. Review `BankTransaction`/`JournalEntry` mirrors in the same family; do not depend on unrelated account protection.
- **Confidence:** **Verified dynamically.**

---

## 5. Findings — Medium

### M-01 — Populated parity is real but narrower than its docstring and CI claims

- **Location:** `scripts/populated_upgrade_parity.py:47-56,267-349`; `.github/workflows/ci.yml:718-768`.
- **Description:** the drill compares tables, columns, policies, and constraints. It does not implement the app-role negative probes described in its docstring/CI comments and does not compare the earlier parity family's indexes, triggers, function bodies, grants, RLS flags, views, or sequences. Only the latest v1.2.102→v1.2.103 chain runs; full v1.2.89 replay remains explicitly deferred.
- **Positive evidence:** the actual script passed. `apply_p311_rung.py` exited 0; postconditions verified both FKs; the populated org deletion returned FK `23503`; final result was `PARITY`.
- **Impact:** green CI can be over-read as full migration/app-role equivalence. FK-action and constraint changes are covered; function, grant, trigger, and role behavior can drift invisibly.
- **Severity:** **Medium** — assurance/test-coverage gap, not a claim that the tested path failed.
- **Recommended fix:** implement the advertised negative role battery and remaining normalized dimensions; add populated interruption/replay and the full historical chain; retain the current passing rung as one lane.
- **Confidence:** **Verified execution and source.**

### M-02 — Frontend suite exits 1 on two unhandled provider rejections

- **Location:** `apps/web/src/providers/auth-provider.tsx:149-212`; `src/providers/__tests__/providers-index.test.tsx:40-69`; `/tmp/lsg-web-vitest.log` evidence captured during review.
- **Description:** all 170 files / 1,395 assertions passed, but Vitest reported two unhandled `ReferenceError: window is not defined` rejections at `setIsLoading(false)` and exited 1. The composition test mounts the provider without awaiting its asynchronous session effect before environment teardown.
- **Isolation result:** the provider file alone passed 3/3, so the issue is scheduling/teardown-dependent, not a deterministic single-file failure. This does not clear the full-suite failure.
- **Impact:** the manifest's green/zero-warning status is not reproducible, and unhandled errors can mask real lifecycle defects.
- **Severity:** **Medium** — release-gate/test-lifecycle defect.
- **Recommended fix:** await the pending session effect/settled state before unmount, mock its transport deterministically, and keep unhandled-rejection failure enabled. Do not silence it.
- **Confidence:** **Verified full-suite failure and isolated control.**

### M-03 — Backend portability/default-parity tests are environment-fragile

- **Location:** `tests/security/test_rung_v1_2_100_p294.py:223-257`; `tests/security/test_pg_seam_parity_pr4.py:65-88`.
- **Description:** the missing-`psql` test sets `PATH=/usr/bin:/bin` and assumes no `psql` exists there. On a normal host with the client installed, the script finds it and fails later on credentials, so the expected typed exit 2 never occurs. The DSN default-parity loader clears only `TEST_PG_HOST`, not `TEST_PG_PORT`, so a non-default port invalidates its “unset” premise.
- **Evidence:** after correcting role login, loader DB, Pango, and invocation scope, the full backend result was **5,287 passed / 5 failed / 1 skipped / 120 warnings**. Four failures were the ambient-port cases; rerunning that file with the port knobs unset passed **6/6**. The remaining failure was the `psql` premise above. The single skip is the documented no-sandbox-`.env` contingency.
- **Impact:** valid application code cannot obtain a clean suite on ordinary development/CI hosts; the manifest's zero-skip/zero-warning claim is environment-specific.
- **Severity:** **Medium** — important test portability and release-assurance issue.
- **Recommended fix:** use an empty temporary directory for sanitized PATH; clear both host and port knobs for default parity while adding a separate custom-port acceptance lane; report environment-conditional skips/warnings honestly.
- **Confidence:** **Verified full run, failure details, and focused rerun.**

### M-04 — Repository governance closure remains unproven

- **Location:** GitHub branch settings and historical commits `ec4a81d2`, `75e6bd1e`, `73cea861`.
- **Description:** history includes removal of Critical findings without linked remediation. Current branch protection could not be established because GitHub returned an unauthenticated rate-limit response.
- **Evidence:** the three commit identities/subjects were verified. Prior reports observed `protected:false`, but that is **Project-reported/prior evidence**, not a fresh current observation.
- **Impact:** schema and security fixes can reach `main` without the required review/CI controls, and the audit register's integrity depends on append-only discipline.
- **Severity:** **Medium** — process/control gap; no motive inferred.
- **Recommended fix:** require reviews, CODEOWNERS for schema/auth/GST, secret scanning/push protection, required fresh/populated schema lanes, and append-only finding closure with evidence links.
- **Confidence:** **Verified history; current branch protection Unverifiable-here.**

---

## 6. Findings — Low

### L-01 — Residual organisation `CASCADE` paths require an explicit retention inventory

- **Location:** fresh v1.2.103 PostgreSQL catalog and organisation-related models.
- **Evidence:** the fresh catalog contained **18 CASCADE**, **10 RESTRICT**, **4 NO ACTION**, and **1 SET NULL** organisation FK constraints matching the catalog query used here. Static DDL text contains additional historical/rung restatements and must not be confused with effective live objects.
- **Impact:** raw hard deletion can still erase operational/evidence rows not covered by the statutory RESTRICT family; soft deactivation mitigates the normal API path.
- **Severity:** **Low** — residual lifecycle/data-governance debt.
- **Recommended fix:** document each remaining FK as operational versus statutory evidence and add direct SQL and ORM negative tests for the statutory set.
- **Confidence:** **Verified fresh catalog.**

### L-02 — Demo tenant hygiene and shared-account sprawl persist

- **Location:** live organisation list.
- **Evidence:** three active organisations share the name `Demo Tenant Two`; the two audit organisations from this review are retained inactive as intended. The shared demo user has no confirmed MFA.
- **Impact:** ambiguous tenant selection, repeated-test confusion, and accumulated session/audit state make demonstrations harder to trust.
- **Severity:** **Low** — demo/data hygiene, not a cross-tenant isolation finding.
- **Recommended fix:** canonical seed idempotence, distinct fixture names, named test users, and a janitor for expired sessions/orgs that preserves statutory evidence.
- **Confidence:** **Verified live.**

### L-03 — Cloudflare analytics injection conflicts with the web CSP

- **Location:** public web pages / Cloudflare Insights.
- **Evidence:** Chromium logged a CSP violation for `static.cloudflareinsights.com/beacon.min.js` on every tested journey. No page JavaScript exception resulted.
- **Impact:** noisy console/monitoring and an intentionally blocked analytics beacon; not treated as an application outage.
- **Severity:** **Low** — deployment/observability mismatch.
- **Recommended fix:** disable Insights for this host or deliberately update CSP after a privacy/security review; do not weaken the whole script policy to silence one vendor.
- **Confidence:** **Verified browser console.**

---

## 7. Critical-component deep dive — `database_schema.sql`

### 7.1 Recent changes and regression verdict

| Commit/rung | Change | Assessment |
|---|---|---|
| P310 / v1.2.102 | Adds `GST_APPORTIONMENT` to `journal.entry.source_type`; filing posts and amendment reverses apportionment adjustments | **Closed live:** one balanced adjustment exactly matched the independently computed claim. |
| P312 / v1.2.103 | Moves `gst.threshold_snapshot` and `banking.bank_transaction` org FKs `CASCADE → RESTRICT`; rung/banner added | **Fresh/raw SQL passes; ORM threshold retention fails (H-04).** |
| P313 | Corrects previous-rung baseline resolution and asserts populated rung tables/refusal | **Narrow executed path passes; claims exceed implemented dimensions (M-01).** |
| Earlier early-`GRANT` incident | Grant before role creation added then reverted | **No recurrence found in current file/fresh load.** |

**Net verdict:** there is no fresh-load SQL regression in v1.2.103 and no failure in the narrow populated upgrade. There **is** a new independently verified schema-to-ORM retention mismatch. A green census does not detect it.

### 7.2 Executed fresh-load evidence

On isolated PostgreSQL 17.12, with `ON_ERROR_STOP=1`:

- Load completed successfully under UTF-8.
- **48 domain objects / 158 RLS policies** measured.
- Rung history: **1.2.103 / fresh-boot**.
- Both new org FK definitions read `ON DELETE RESTRICT`.
- Every application-schema `SECURITY DEFINER` routine has an explicit `search_path`; `core.claim_webauthn_credential` uses `core, pg_temp`, with `pg_catalog` implicitly searched first by PostgreSQL and therefore not treated as a defect.
- Effective org FK census is reported in L-01 rather than inferred from repeated historical DDL.

### 7.3 Executed populated-upgrade evidence

`PGPORT=5433 PGUSER=postgres PG_BIN=/usr/lib/postgresql/17/bin/psql python3 scripts/populated_upgrade_parity.py` produced:

- previous-rung baseline loaded and representative threshold/bank rows asserted non-empty;
- `apply_p311_rung.py` exit 0 and postconditions verified;
- populated org deletion refused with SQLSTATE **23503**;
- final **`PARITY`** for its four compared dimensions.

This is meaningful positive evidence, not the full multi-rung/app-role certification described in M-01.

### 7.4 Restore and retention posture

- **Raw SQL retention:** works for the new rung and the drill population.
- **ORM retention:** fails for threshold-only organisations (H-04).
- **Restore:** unsafe as currently documented (C-03).
- **Not executed:** retention archive → authorized purge → reconstruction, full historical multi-rung interruption/replay, or clean-cluster restore. These remain assurance gaps, not passes.

---

## 8. MFA and session assessment

### 8.1 Controls verified at source and by execution

| Control | Evidence | Verdict |
|---|---|---|
| Required `tv` and `sid` | `authentication.py:139-151` rejects missing claims with typed `access_revoked`; fresh tokens carry both | **Prior H-01 closed at source; valid-mint live pass** |
| Refresh rotation/replay lineage | S1 rotated 200; predecessor replay 401; rotated successor then 401; S2 remained 200 | **PASS live** |
| Targeted logout fence | S2 logout 200; immediate S2 access-token `/me` 401 | **PASS live** |
| Reload persistence | Chromium login → dashboard → full reload stayed on dashboard and performed silent refresh | **PASS live** |
| Mid-login factor disappearance | `mfa_service.py` raises typed `mfa_state_changed` under row lock | **Verified-at-source** |
| TOTP replay/lock/step-up | Anti-replay conditional updates, lock ladder, recovery codes, session/scope-bound 300s window | **70 targeted schema/MFA/GST tests passed; source strong** |
| Privileged filing MFA | Production strict default and factor census exist | **Production source control present; public dev posture remains weak** |

### 8.2 Remaining MFA/security limits

- C-01 defeats the assurance value of every second factor if the known signing key remains active.
- H-01 leaves the public shared Owner MFA-less and WebAuthn bound to localhost.
- The public mirror allows the synthetic local filing through its development/grace posture; production's strict filing default must not be inferred from that observation.
- TOTP enrollment/recovery and real WebAuthn ceremonies were not performed against the shared public account because they would alter its security state. No claim of a live public MFA ceremony is made.

---

## 9. GST return and regulatory assessment

### 9.1 Independent live scenario and arithmetic

The corrected synthetic Q1 2026 scenario used:

- one sales invoice: SR 500 + ZR 500 + ES 200;
- one direct taxable purchase: TX 300, GST 27;
- one imported-service reverse-charge purchase: RS 400, self-charge 36;
- taxable-supply ratio: `(500 + 500) / (500 + 500 + 200) = 83%` using the engine's whole-percent method.

| Box | Independently expected | Live result | Interpretation |
|---|---:|---:|---|
| 1 | 900.00 | **900.00** | 500 SR sales + 400 RC, consistent with IRAS Box 1 RC inclusion |
| 2 | 500.00 | **500.00** | Zero-rated sales |
| 3 | 200.00 | **200.00** | Exempt sales |
| 4 | 1,600.00 | **1,600.00** | Boxes 1+2+3 |
| 5 | 700.00 | **700.00** | TX 300 + RS 400 |
| 6 | 81.00 | **81.00** | Sales output 45 + RC output 36 |
| 7 | 56.88 | **56.88** | 27 + (36 × 83% = 29.88) |
| 8 | 24.12 | **24.12** | Box 6 − Box 7 |
| 13 | 1,200.00 | **1,200.00** | Operating sales revenue; RC purchase excluded |
| 14 | 400.00 | **400.00** | Reverse-charge value |

The initial audit expectation omitted RC from Boxes 1/4 and was corrected after reviewing the engine output and primary IRAS guidance; it is not reported as a product defect.

### 9.2 Filing, GL and immutability

- Review and local-only filing returned 200 with an explicitly synthetic non-IRAS reference.
- Filing declaration carried `apportionment_gl.posted=true` and entry date 2026-12-27.
- Exactly one `GST_APPORTIONMENT` entry was found: **Dr GST Input 1600 29.88 / Cr expense 6000 29.88**.
- This closes the prior reverse-charge/apportionment GL mismatch for the exercised path.
- Forced recompute of the FILED return returned 400 with an immutable-record message.
- The local status/reference is **not** an IRAS acknowledgement; no myTax submission occurred.

### 9.3 Other live GST/coverage checks

- Missing quarterly periods were exactly Q1, Q2, Q3 2026 with correct full-quarter ends; in-progress Q4 was excluded.
- Coverage pagination returned count 3, limit 2, two rows, and a relative next URL; the third row was fetched separately.
- The RS row reproduced H-03.
- Current IRAS also confirms: Boxes 6/7 use cents, other boxes omit cents; negative values are allowed where applicable except Box 13; F7 corrections have a five-year horizon and both administrative-concession thresholds; F7 must be submitted within 14 days of request.
- F7/F8/IGDS bad-debt/foreign-currency branches were not exercised live; their passing in-repo tests are not relabeled as live E2E.

---

## 10. Executed live E2E ledger

| ID | Scenario | Observed result | Verdict |
|---|---|---|---|
| E-01 | API health, both paths | 200 healthy/connected; detailed audit/corpus telemetry; no build SHA | **Posture fail — H-01** |
| E-02 | Anonymous Chromium login form | Rendered correctly | **PASS** |
| E-03 | Demo browser login | Reached real dashboard with current figures | **PASS** |
| E-04 | Full browser reload | Stayed authenticated on dashboard | **PASS** |
| E-05 | Reports / Banking / Settings | Real TB, current bank 2,600 with Opening 0, org/MFA policy settings | **PASS; prior bank/overdue defects closed on these data** |
| E-06 | GST F5 workspace | Accessible; explicit empty-period state on demo org | **PASS** |
| E-07 | 375px dashboard | `scrollWidth=clientWidth=375`; no horizontal overflow | **PASS; CSP beacon note L-03** |
| E-08 | Two-session refresh rotation/replay | Only replayed lineage revoked; independent session survived | **PASS** |
| E-09 | Targeted logout | Access token immediately refused | **PASS** |
| E-10 | Public WebAuthn begin | `rpId=localhost` | **FAIL — H-01** |
| E-11 | Fresh own-token key comparison | Published runner fallback matched HS256 signature | **FAIL — C-01** |
| E-12 | Synthetic quarterly deadlines | Q1/Q2/Q3 full quarters, Q4 excluded | **PASS** |
| E-13 | Mixed GST compute/review/local-file | Arithmetic in §9.1 exact; FILED; immutable recompute refused | **PASS** |
| E-14 | Apportionment GL | One exact Dr 1600/Cr 6000 29.88 entry and visible declaration | **PASS** |
| E-15 | Coverage pagination | Count 3, bounded rows, relative navigation | **PASS** |
| E-16 | RS coverage applicability | `STANDARD_RATED` + `OVERDUE_NEVER_SUBMITTED` | **FAIL — H-03** |
| E-17 | Synthetic cleanup | 204 soft delete; rows retained `is_active:false`; default restored | **PASS** |
| E-18 | ORM threshold delete | Org and threshold snapshot both deleted | **FAIL — H-04** |

No live MFA enrollment, passkey ceremony, IRAS/AP submission, retention purge, or destructive restore was attempted.

---

## 11. Prior-round reconciliation

### 11.1 Root-cause disposition matrix

| Prior finding family | Current disposition | Current evidence |
|---|---|---|
| Published JWT signing key | **OPEN — C-01** | Fresh own-token HMAC match; production denylist improvement does not cure public dev mirror |
| Docker PAT / refresh credential | **PARTIAL — C-02** | Current PAT pattern redacted; revocation/history/lineage/image review unproven |
| Public dev mirror / health / cookies / WebAuthn / shared MFA-less Owner | **OPEN — H-01** | All re-observed; build SHA absent; RP ID localhost |
| Access tokens missing `tv`/`sid` bypass revocation | **CLOSED at source and valid-mint live** | Mandatory claims in authentication and issued tokens; targeted tests pass |
| Mid-login factor disappearance fail-open | **CLOSED at source** | Typed `mfa_state_changed` remains |
| Reverse-charge/apportionment F5-to-GL mismatch | **CLOSED for exercised path** | Exact live 29.88 apportionment journal and declaration |
| Banking shows opening balance as current | **CLOSED live** | Banking displays current 2,600, opening 0 |
| Dashboard receivables overdue includes supplier bills | **CLOSED live on current data** | Dashboard says two sales invoices overdue |
| InvoiceNow F5-tax-point period basis | **OPEN — H-02** | Same selectors remain; IRAS requires issuance/posting basis |
| InvoiceNow cohorts/exclusions / RC false overdue | **OPEN — H-03** | Live RS inward row is STANDARD_RATED/OVERDUE |
| Quarterly missing periods wrong | **CLOSED live** | Exact Q1–Q3 dates and Q4 exclusion |
| Settlement internal-transfer cash and N+1 | **CLOSED at source** | P310 nets debit/credit and hoists one cash-GL query per return |
| Unbounded coverage read | **CLOSED live** | Bounded rows plus relative pagination |
| Populated multi-rung/app-role parity | **NARROWED — M-01** | v1.2.102→v1.2.103 and 23503 pass; four dimensions/no role battery/full chain residual |
| Restore runbook | **OPEN / escalated — C-03** | Original replay remains; double suffix and cutover mismatch newly proven |
| Threshold/bank org FK retention | **RAW SQL CLOSED; ORM OPEN — H-04** | 23503 passes; threshold-only ORM deletion erases evidence |
| npm `es-toolkit` / `parse5` advisories | **CLOSED in this environment** | `npm ci` and `npm audit` report 0 vulnerabilities |
| Frontend typecheck/lint/build | **CLOSED in this environment** | All pass, standalone production build succeeds |
| Frontend all-green/warning-free suite | **OPEN — M-02** | 1,395 assertions pass but process exits 1 on two unhandled errors |
| Backend full-suite zero-fail/zero-skip/zero-warning status | **OPEN — M-03** | 5,287/5/1 and 120 warnings; four ambient failures rerun green; psql premise defective |
| Tax-invoice UEN `None`, supplier address, validation `ErrorDetail` | **CLOSED at source; not fully re-rendered here** | P310 guards/flattening present; no new negative PDF probe |
| `main` protection / finding deletion governance | **HISTORY OPEN; CURRENT PROTECTION UNVERIFIABLE — M-04** | Commit history verified; GitHub API rate-limited |
| Breach corpora unloaded | **OPEN — H-01** | Both health bodies report loaded false / zero entries |
| Organisation CASCADE residual | **NARROWED — L-01** | New rung moves two; current fresh catalog still has 18 CASCADE |
| Demo duplicates/regime/test leftovers | **OPEN — L-02** | Three same-name active tenants; audit rows retained inactive intentionally |
| Cloudflare beacon CSP error | **OPEN — L-03** | Reproduced in Chromium |
| Local `FILED` / AP `DELIVERED` / `is_configured` equals external statutory proof | **STANDING BOUNDARY — I-01** | Must remain separate from myTax/IRAS/C5 evidence |

### 11.2 Per-report conclusion

| Requested report | Net conclusion at current HEAD |
|---|---|
| **2026-12-26_1** | Central C-01/C-02, dev mirror, InvoiceNow, and restore findings remain. Coverage pagination, cash netting/N+1 are now closed. Populated parity improved but is narrower than claimed; restore gains the new C-03 defects. |
| **2026-12-26_2** | Its live HMAC and RS examples remain reproducible. Quarterly periods, dependencies, web build, bank balance, overdue split, GST/GL adjustment, and coverage pagination now close. Credential/dev/InvoiceNow/restore/governance residuals remain. |
| **2026-12-26_3** | Read-only posture observations remain consistent. Its unexecuted suite/database gaps are now substantially executed here: PG17 fresh/populated/ORM, backend full suite, frontend full suite/build, and authenticated Chromium/API journeys. |
| **2026-12-26_4** | Optional-claim revocation, reverse-charge GL, Banking, overdue count, supplier/UEN/error display fixes landed. `tv`/`sid` is mandatory. Public key, InvoiceNow, restore, branch governance, port/test portability, and CSP remain. |
| **2026-12-26_5** | Consolidated NO-GO remains supported, but it would be inaccurate to ignore the P310–P317 fixes: apportionment GL, display truths, coverage pagination, populated rung CI, and restore rewrite attempt are real. H-04 and C-03 are new current findings. |
| **2026-12-23_5** | npm and quarterly issues closed; populated parity improved; threshold rung still needs ORM parity; retention purge/reconstruction not rehearsed. Credential, dev, InvoiceNow, branch, duplicate, cascade, and test-warning residuals remain. |
| **2026-12-23_6** | R3-C01 HMAC and R3-H02 RS findings remain; R3-H03 dependencies and R3-M01 quarterly dates closed; R3-M02 production MFA default present but demo posture remains; R3-M04 narrowed by the actual narrow parity run. |
| **2026-12-23_consolidate_validated_finding** | CON-C1 open; CON-C2/C3 partial; CON-H1/H2 open; CON-H3 dependencies closed; CON-H4 governance history open; CON-H5 restore open/escalated. Settlement, quarterly, coverage, and several rung/parity rows closed or narrowed. Breach corpora, demo, and assurance boundaries remain. |

**No requested report is fully cleared. Extensive remediation is verified, but the central key-custody, public deployment, InvoiceNow, restore, and ORM-retention blockers prevent a production GO.**

---

## 12. Risk-ordered remediation plan

| Priority | Owner | Action | Exit evidence |
|---|---|---|---|
| **P0 — contain** | Security + repo owner | Gate/withdraw hosts; revoke PAT and session lineages; rotate signing/envelope/recovery keys and demo password; inspect registry/app logs | Access challenge present; own-token HMAC against all published keys = 0; revocation statement and image/session review |
| **P0 — recovery safety** | DB operations | Replace C-03 runbook with clean-cluster/fresh-name fail-closed restore; off-host encrypted backups | Successful rehearsal with live originals untouched, both restored DBs verified, no double-suffixed or `NOT VALID` surprise residue |
| **P0 — production surface** | Platform | Production Django/Next artifacts; admin/debug off; HTTPS/HSTS/Secure; CSP/CORS; health provenance; named MFA identities | Negative production probes dark; public RP ID correct; minimal health carries build/schema identity |
| **P1 — schema/ORM parity** | DB + backend | `ThresholdSnapshot.org=PROTECT`; audit sibling models; add direct ORM/SQL tests | H-04 regression fails before fix and refuses deletion after; clean org still deletable |
| **P1 — statutory model** | Tax owner + GST/Peppol | Separate InvoiceNow transaction date, cohorts, entity/transaction exclusions and unknown review | Cross-period early-payment and RS/exclusion portfolio tests; no false overdue denominators |
| **P1 — test trust** | QA + web/backend | Fix provider effect lifecycle and psql/port test premises; rerun all suites | Full backend/frontend processes exit 0 with failures/warnings addressed, not suppressed |
| **P2 — migration assurance** | DB engineering | Add remaining parity dimensions and app-role battery; full multi-rung/interruption/replay and retention reconstruction | Expanded normalized equality and negative role outcomes on populated volumes |
| **P2 — governance/hygiene** | Repo owner + platform | Protect main, CODEOWNERS, append-only findings, canonical demo seeds, CSP vendor decision | Protected branch evidence, required checks, no finding deletion without linked closure, unambiguous tenants, quiet console |

---

## 13. Pre-mortem

| Failure mode | Current assessment |
|---|---|
| Credential theft / public repository consumer | **Highest immediate risk.** A published key is actively used; historical credential revocation is unproven. Containment precedes further real data. |
| Restore after incident | **Unsafe.** The documented sequence can damage live DBs before a failed rename; do not use during an emergency. |
| Privileged ORM cleanup | Threshold evidence can be cascade-deleted despite the new DDL. Block hard deletes until H-04 is fixed and tested. |
| Cross-period InvoiceNow | Tax-point and issuance dates diverge at payment/period edges; current model cannot answer every statutory period reliably. |
| Reverse-charge/excluded populations | Reproduced false overdue row proves the denominator is not reliable without applicability rulings/modeling. |
| Concurrency/session replay | Refresh lineage and targeted logout passed; TOTP two-connection disappearance was source-reviewed, not re-raced here. |
| Malformed/malicious input | Strong typed validation and RLS tests exist; no broad claim beyond exercised routes. |
| Partial network/AP failure | AP delivery and activation states are distinct in design; timeout/partial-ack injection was not run. |
| Empty/NULL/mixed data | Mixed GST and empty demo F5 state worked; cohort/exclusion unknowns and residual CASCADE paths remain. |
| Scale | Coverage is now paginated at the response-slice layer; large-period SQL/build benchmarks were not performed. |
| Test false green | Backend/frontend counts alone are insufficient; process exit, unhandled errors, environment premises, and catalog dimensions must be checked. |

---

## 14. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Source identity | `git clone`, `rev-parse`, schema history/diff | HEAD `14f68ce0`; v1.2.103 | **Verified** |
| Fresh schema | PostgreSQL 17.12, UTF-8, `ON_ERROR_STOP=1` | Success; 48/158; rung 1.2.103/fresh-boot | **Verified** |
| Populated previous-rung upgrade | Repository drill over asserted threshold/bank population | `PARITY`; 23503 refusal | **Verified, bounded scope** |
| ORM threshold retention | Fresh populated DB + real Django `Organisation.delete()` | Org and snapshot deleted | **Verified defect** |
| Restore transformation | Harmless synthetic `sed` input + full runbook read | Double test-DB suffix; cutover mismatch | **Verified instruction defect; consequence Reasoned** |
| Backend targeted slice | 70 recent schema/MFA/GST tests | **70 passed** | **Verified** |
| Backend full suite | 5,293 collected on corrected actual stack | **5,287 passed / 5 failed / 1 skipped / 120 warnings** | **Verified; not green** |
| Backend ambient-port control | Focused DSN file with port knobs unset | **6 passed** | **Verified four ambient failures; remaining psql test defect** |
| Frontend static gates | `npm run typecheck`, `npm run lint`, `npm run build:server` | All exit 0; standalone build succeeds | **Verified** |
| Frontend unit suite | Full Vitest | 170 files / 1,395 assertions pass; **2 unhandled errors, exit 1** | **Verified; not green** |
| Frontend isolated provider control | Same provider test file | 3/3 pass; scheduling-dependent full-suite issue | **Verified** |
| Frontend dependency audit | `npm ci` + `npm audit --audit-level=high` | **0 vulnerabilities** | **Verified in this environment** |
| Browser journeys | Real Chromium desktop/mobile | Login/reload/routes/current balance/GST/mobile pass; CSP/RP/posture failures noted | **Verified** |
| Session lifecycle | Two logins, refresh rotation, replay, independent session, logout | All expected security outcomes | **Verified** |
| GST live scenario | Synthetic org, docs, compute/review/file/GL/coverage/cleanup | Arithmetic and GL pass; RS applicability fails | **Verified** |
| Current IRAS guidance | Primary InvoiceNow/F5/F8/F7 pages | Confirms open period/exclusion issues and passing arithmetic conventions | **Verified current source** |
| GitHub branch protection | Unauthenticated branch API | Rate-limited | **Unverifiable-here** |
| Live artifact identity | Public health | No build SHA | **Unverifiable-here** |
| Full Playwright 86-spec suite | Not run; independent scenarios used instead | Not claimed | **Unverifiable-here** |
| Public TOTP/WebAuthn ceremony | Not run to avoid changing shared account security | Not claimed | **Unverifiable-here** |
| Full multi-rung/interruption/restore/purge drills | Not run | Not claimed | **Unverifiable-here** |

---

## 15. Informational assurance notes

### I-01 — Local workflow states are not external statutory evidence

Local `FILED`, free-text filing references, AP `DELIVERED`, and `is_configured` do not independently establish myTax submission, IRAS acceptance, Peppol network delivery, or C5/IRAS activation. The synthetic reference in this review intentionally proves only the local state machine.

### I-02 — Test counts and health counters are not release proof

`emit_failed=0`, a 48/158 census, a version banner, and passing assertion counts do not establish artifact identity, ORM parity, full migration equivalence, or statutory correctness. Process exit codes, runtime behavior, negative role tests, and regulatory boundary cases are required.

### I-03 — Remaining verification debt

The full 86-spec Playwright suite, real TOTP/recovery and WebAuthn ceremonies, F8/IGDS/bad-debt/FX live cases, complete historical populated upgrade/interruption/replay, retention archive→purge→reconstruction, clean-cluster restore, and production-profile negative deployment tests remain to be run on one frozen artifact with verifiable SHA/image digests.

---

## 16. Primary regulatory references

- IRAS, **GST InvoiceNow Requirement**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>

---

## 17. Final decision and handoff

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, or use of the current restore procedure.

The next release review should not simply re-list older findings. It should require closure evidence for C-01/C-02/C-03 and H-01…H-04, then rerun the E-01…E-18 scenarios plus I-03's deferred lanes on one immutable production artifact. The substantial P310–P317 improvements—especially mandatory token claims, apportionment GL, display truth, pagination, fresh schema loading, and the narrow populated parity lane—should be preserved while the remaining blockers are fixed.

No application fixes were applied because this was Mode C. No commit or push was attempted. Temporary database/Redis services were stopped, scratch databases dropped, and audit scripts removed. This report is the sole audit deliverable artifact.
