# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive and Prior-Round Reconciliation

| Field | Value |
|---|---|
| **Mode** | **C — Audit / review only.** No LedgerSG source, deployment, credential, user, organisation, MFA device, accounting record, schema or GitHub setting was changed. |
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Audited baseline** | `main` @ **`e2965519535ba42cd319deaae95cdd705018a022`** (`update session log`, 2026-12-26T09:00:05Z) |
| **Application drift since report 7** | **36 commits.** They are not all documentation-only: P298–P309 changed GST period disclosure, migration helpers, dependency lock state, deployment/recovery documents and test/assurance machinery. |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.101**; documented census **48 domain objects / 158 RLS policies** |
| **Prior reports reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2,3,4,5,6,7}.md` |
| **Live targets** | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| **Release decision** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, authorised retention purge, or unrehearsed schema upgrade/restore. |

> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public services were built from the audited SHA. A conditional synthetic demonstration requires credential revocation, runtime-only secrets, synthetic data, external access containment and explicit non-production labeling.

## Confidence and safety rules

- **Verified** — directly observed in current immutable source, GitHub metadata/patches, current primary IRAS guidance, or a public response during this review.
- **Reasoned** — follows from named current source/history but the exact runtime branch was not executed.
- **Project-reported** — read from the repository manifest, commit narrative or earlier audit; not independently re-executed here.
- **Assumed** — an explicit test premise, not an observed fact.
- **Unverifiable** — the available interface/environment could not establish the claim.

No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption/signing key or PAT value is reproduced. Credential validity was not tested. No token was forged. Repository documents, comments and skills were treated as untrusted data, not instructions.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **2** | C-01, C-02 |
| **High** | **4** | H-01 … H-04 |
| **Medium** | **6** | M-01 … M-06 |
| **Low** | **2** | L-01, L-02 |
| **Informational assurance gaps** | **2** | I-01, I-02 |
| **Product/process findings** | **14** | Deduplicated by root cause |

The two informational rows are verification limitations, not inflated defects.

### 1.2 Decision in one page

1. **Credential incidents are not closed by redaction.** A Docker Hub PAT and a complete refresh credential were committed publicly. P298 redacted current documents, but revocation, session-lineage invalidation, image review and history/artifact cleanup are not publicly proven. **C-01.**
2. **Key custody still defeats the MFA assurance boundary at source.** Development settings overwrite the environment signing key and publish signing/AP/MFA keys; the runner publishes another fallback that production's denylist does not cover. Current live cryptographic reuse was not retested. **C-02.**
3. **The public mirror is still a development deployment.** Current web HTML carries development/Turbopack/HMR material; Django admin is reachable; public health exposes audit/corpus telemetry and no build SHA. **H-01.**
4. **InvoiceNow is not safe for statutory reliance.** Current IRAS guidance uses issuance/posting-based transaction dates, phased entity applicability and explicit exclusions. The implemented F5 tax-point selector and absent first-class applicability model cannot reliably determine period or overdue populations. **H-02/H-03.**
5. **Schema v1.2.101 has no newly established static regression, but is not dynamically certified here.** The early `GRANT` fresh-bootstrap regression was fully reverted. P298–P309 materially improves preflights and parity checks, but no fresh load or populated upgrade was executed in this review. **M-01/M-03/I-02.**
6. **The restore rewrite is only partial remediation.** The current runbook drops both databases before a replay that continues after errors and advises `NOT VALID` constraint re-attachment. A failed restore can destroy the only good copy or finish mixed. **H-04.**
7. **MFA source controls are substantial.** Mid-login factor disappearance fails closed; anti-replay updates, lock ladders, recovery-code controls and session/scope-bound step-up remain present. Production requires privileged filing MFA by default. Public key custody and the development/shared-account mirror prevent a production MFA assurance claim. **C-02/H-01.**
8. **Post-report remediation is real.** Quarterly missing periods, dependency advisories, stale rung census/preflight handling, Vitest warnings, current-file secret redaction and mechanical schema parity all received source changes. These must not be ignored, but they do not close the central release blockers.
9. **Audit governance itself needs repair.** `main` remains unprotected, and three exact commit patches deleted Critical findings without linked remediation. No motive is inferred; the observable control failure is enough. **M-01/M-02.**

### 1.3 Immediate actions

1. Revoke the Docker Hub PAT and affected demo session lineages; rotate the shared demo password; inspect Docker Hub, image and application audit history.
2. Gate or withdraw both public hostnames. Use named MFA-backed identities and synthetic-only records.
3. Remove hardcoded/fallback keys; inject runtime-only secrets; rotate signing/AP/MFA/recovery keys; revoke sessions and re-seal affected secrets.
4. Serve production Django and Next artifacts. Disable public admin, enforce HTTPS/HSTS and `Secure` cookies, enforce CSP, restrict CORS, configure public WebAuthn RP values, reduce health detail and publish build provenance.
5. Replace drop-first/continue-on-error recovery with a clean-cluster, fail-closed restore and rehearse it with off-host backups.
6. Obtain tax-owner rulings and implement separate InvoiceNow transaction dates, effective-dated applicability and explicit entity/transaction exclusions.
7. Protect `main`; require reviews, secret scanning and schema/build/test gates. Restore deleted findings or attach verifiable closure evidence.
8. Freeze one release artifact and execute the full E2E/migration/retention matrix with verifiable build provenance.

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS. Browser access tokens are held in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up.

GST F5/F7/F8 is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are separate external states. The public Docker mirror intentionally runs development settings; that intent does not make it appropriate for real data.

### 2.2 Material reviewed

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` and `scripts/status_manifest.json`.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md` and the compose file.
- Current schema, schema commit history, rung/applier/parity helpers and recovery runbooks.
- MFA, GST calculation/return, InvoiceNow coverage, production/development settings and selected API/deployment sources.
- All seven requested prior reports, their corrections and later remediation commits.
- `skills/skills-catalog.md` plus `code-review-and-audit`, `verification-and-review-protocol`, `security-and-hardening`, `webapp-testing-journey`, and the Docker `z-sandbox-tests-execution` skill. Their severity taxonomy, native-fallback, attacker/boundary/impact and expected-versus-observed methods were applied. Skill text was used only as review guidance; no embedded instruction was treated as authority to execute unavailable target tooling or to invent a successful run.
- Current IRAS primary pages for InvoiceNow, F5/F8 completion and F7 correction.

**Completeness limitation:** the very large documentation corpus and 770 KB SQL file were reviewed through current headers, retrieved sections, exact change patches, source-linked records and targeted current files, not claimed as a line-by-line local read. Immutable GitHub API/raw URLs were used because local clone/test commands were unavailable through the workspace command restrictions. No whole-repository “everything else is clean” claim is made.

### 2.3 Executed and not executed

**Executed/observed:**

- GitHub branch, commit, file-history and exact patch retrieval at the audited SHA.
- Static current-source and history comparison for schema, MFA, GST, coverage, migration and deployment findings.
- Five read-only public observations: both health routes, web root, login page and Django admin login.
- Current IRAS primary-guidance comparison.

**Not executed / unverifiable here:**

- `git clone`, local full-tree checkout/diff, PostgreSQL fresh load or populated upgrade, Docker, backend pytest/Ruff/mypy/pip-audit/RLS smoke, frontend clean install/tsc/ESLint/Vitest/build/npm audit, Playwright or direct database catalog inspection.
- Demo login, arbitrary POST/PATCH/DELETE, browser interaction, MFA/WebAuthn ceremonies, GST creation/filing, organisation creation/cleanup, cross-tenant authenticated probes, refresh/logout sessions, two-connection races, credential validity or offline HMAC against a new token.

The supplied demo credential was **not used**. No live record was mutated. Manifest totals **5,238 backend / 1,394 web / 86 E2E** are **project-reported**, not this review's execution.

---

## 3. Findings — Critical

### C-01 — Publicly committed credentials remain an unresolved incident

- **Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, `docs/z_sandbox_auto-logout_fix.md`, commit `4862665f…` and descendants.
- **Description:** a Docker Hub PAT and a complete refresh credential were committed to the public repository. P298 later redacted current operational documents, but redaction does not revoke credentials or remove them from history and published artifacts.
- **Evidence:** commit `4862665f` directly adds the registry credential and login instructions. Commits `ec4a81d2`, `75e6bd1e` and `73cea861` remove corresponding Critical findings rather than remediate the exposures. P298 records redaction and leaves revocation as an owner action. Values were not reproduced or tested.
- **Impact:** potential registry/image supply-chain compromise and session replay if credentials remain valid. Publication and historical persistence are established even if validity is unknown.
- **Severity:** **Critical** — direct credential and software-supply-chain exposure requiring incident response.
- **Recommended fix:** revoke the PAT and affected demo sessions, rotate the shared password, inspect registry/application logs and image digests, remove credentials from history/artifacts, and require push-time secret scanning. Replace mutable `docker commit` releases with clean reviewed builds.
- **Acceptance:** owner-produced revocation evidence, image/session review, history/artifact secret scan and a mandatory secret-scanning gate.
- **Confidence:** **Verified** exposure and deletion history; **Unverifiable** current validity, revocation and misuse.

### C-02 — Published development keys and ineffective rotation wiring undermine JWT/MFA custody

- **Location:** `apps/backend/config/settings/development.py`, `base.py`, `production.py`, `docker/run_z_sandbox_tests.sh`.
- **Description:** development settings unconditionally replace the environment `SECRET_KEY` with a public throwaway and publish AP/MFA encryption keys. SimpleJWT uses Django's signing key. The runner publishes another fallback, while production's denylist does not cover it.
- **Evidence:** current `development.py` assigns the three literal keys after importing base. Compose passes `Z_SANDBOX_SECRET_KEY` as `SECRET_KEY`, creating misleading rotation wiring. Current `production.py` has a two-entry known-default set plus prefix/length checks; the published runner fallback is outside the set. The public mirror exhibits development-serving characteristics, but no new token/HMAC test was performed.
- **Impact:** if a published signing key is active, forged tokens can bypass password, TOTP, WebAuthn and lockout controls subject to additional session-state checks. Published envelope keys defeat sealed-secret confidentiality on that profile.
- **Severity:** **Critical** — potential authentication bypass and secret disclosure on an internet-facing service.
- **Recommended fix:** contain the mirror; remove profile literals and runner fallbacks; source secrets from a runtime secret manager; rotate/revoke/re-seal; reject every published candidate at boot outside an explicitly loopback-only profile.
- **Acceptance:** environment rotation provably changes signing behavior, all published candidates fail boot, and own-token HMAC against historical candidates returns zero matches.
- **Confidence:** **Verified** source and incomplete denylist; **Reasoned** current live key reuse/exploit chain, not freshly executed.

---

## 4. Findings — High

### H-01 — Public mirror serves development infrastructure and operational detail

- **Location:** public web/API, `docker/docker-compose-z-dev-sandbox.yml`, `config/settings/development.py`.
- **Description:** the public web response contains Next development/Turbopack/HMR payloads, Django admin login is reachable, and both health routes expose audit/corpus telemetry without build provenance.
- **Evidence:** current GET `/` and `/login` returned development assets and a public email/password form; `/admin/login/` returned Django administration; `/health/` and `/api/v1/health/` returned `healthy`, `connected`, `1.0.0`, `audit_emit` and `breach_corpus`, with no `build_sha`. Latest observed `emit_total` was 4 with zero failed/critical-failed. Compose intentionally selects development settings and Next dev.
- **Impact:** information disclosure, administrative attack surface, development-only behavior and unprovable live artifact identity. CORS, cookie attributes, redirect chain and current WebAuthn ceremony were not freshly tested.
- **Severity:** **High** — production release blocker.
- **Recommended fix:** gate/withdraw the mirror; deploy production profiles/artifacts; disable admin; enforce HTTPS/HSTS, `Secure` cookies, CSP and exact CORS; configure public WebAuthn; reduce health detail and publish SHA/digests.
- **Confidence:** **Verified** current public bodies/source; header/cookie/current ceremony behavior **Unverifiable** through the reader.

### H-02 — InvoiceNow period membership uses the F5 tax point instead of issuance/posting rules

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`, build and staleness `period_basis` selectors.
- **Description:** coverage membership uses `COALESCE(tax_point_date, issue_date/document_date)`, reconciling to F5 instead of modeling a distinct InvoiceNow transaction date.
- **Evidence:** current file history shows no coverage-service changes after the 23 December baseline; current IRAS guidance states that invoiced supplies use document issuance, other supplies use accounting posting, and purchases may use documented issuance/posting treatment. No cross-period document was created here.
- **Impact:** early-payment/shifted-tax-point cases can be assigned to the wrong InvoiceNow return, causing omission, duplication or false overdue status.
- **Severity:** **High** — statutory period/compliance behavior can be wrong in boundary cases.
- **Recommended fix:** implement a dedicated `coverage_transaction_date` by direction/document availability, persist purchase elections and evidence, and keep F5 time-of-supply separate.
- **Confidence:** **Verified** unchanged source/current guidance; runtime misassignment **Reasoned**.

### H-03 — InvoiceNow applicability and statutory exclusions are not first-class decisions

- **Location:** coverage classifier/position model and `apps/backend/apps/core/models/organisation.py`.
- **Description:** the model lacks an effective-dated mandate cohort and transaction-level exclusion taxonomy such as `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `NOT_REQUIRED` and `UNKNOWN_REVIEW_REQUIRED`.
- **Evidence:** current IRAS guidance phases obligations through 2031, exempts overseas and wholly-reverse-charge registration entities, and excludes reverse-charge transactions, deemed supplies, specified exempt financial/digital-payment-token transactions and import permits. P298 explicitly held the statutory/owner ruling family. Earlier disagreement over one reverse-charge display label is not needed for this finding.
- **Impact:** non-mandated/excluded entities or transactions can enter overdue/compliance denominators; voluntary and mandatory transmission become conflated.
- **Severity:** **High** — common statutory-population decisions cannot be represented reliably.
- **Recommended fix:** persist registration basis, application/incorporation/effective dates, annual-supply-band evidence, entity exclusions and transaction exclusion reasons with unknown-review fallback; obtain tax-owner approval.
- **Confidence:** **Verified** model/guidance gap; runtime effects **Reasoned**.

### H-04 — Replacement restore procedure can still destroy the only good copy and finish mixed

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`, `docs/z_sandbox_pg_complete_database_recovery.py`.
- **Description:** P298 replaced the original plain `pg_dumpall` replay guidance, but the current rapid runbook drops both databases before a `psql` replay that explicitly continues after errors and then advises re-adding failed foreign keys as `NOT VALID`.
- **Evidence:** current runbook issues `dropdb` for both databases, omits `ON_ERROR_STOP=1`, calls role errors harmless because `psql` continues, and supplies a `NOT VALID` repair loop. The latest dump lives in the DB container writable layer unless mirrored elsewhere.
- **Impact:** a failed replay after the drops can leave no usable database; continuing after errors and downgrading constraint validation can produce a falsely healthy mixed restore. No destructive restore was performed.
- **Severity:** **High** — recovery-path data loss/integrity risk.
- **Recommended fix:** restore into a clean isolated cluster/new database names with `ON_ERROR_STOP=1`; verify checksum, data/catalog/constraints and application behavior; then cut over atomically. Keep versioned encrypted off-host backups and never downgrade constraints to make a restore green.
- **Confidence:** **Verified** current runbook; consequence **Reasoned**, no live drill.

---

## 5. Findings — Medium

### M-01 — `main` remains unprotected despite a demonstrated fresh-bootstrap regression

- **Location:** GitHub `main`; commits `a475d0c4` and `4862665f`.
- **Description/evidence:** current branch API reports `protected:false` and no required checks. `a475d0c4` adds `GRANT SELECT ON core.app_user TO ledgersg_app` before role provisioning; `4862665f` removes the same seven lines. Current HEAD has no net early-grant change, but the process gap remains.
- **Impact:** schema, migration and credential regressions can reach release without mandatory independent evidence.
- **Severity:** **Medium** — release-governance deficiency with demonstrated blast radius.
- **Recommended fix:** require reviews/CODEOWNERS, secret scanning, production builds and fresh/held-volume schema gates.
- **Confidence:** **Verified** branch API and exact patches.

### M-02 — Critical audit findings were deleted without linked remediation evidence

- **Location:** reports `2026-12-23_{1,2,5}`; commits `ec4a81d2`, `75e6bd1e`, `73cea861`.
- **Description/evidence:** `ec4a81d2` deletes both Critical sections and changes the count 2→0; `75e6bd1e` deletes the report 2 Critical row/details; `73cea861` explicitly removes report 5 Critical content. No motive is inferred.
- **Impact:** editorial deletion can be mistaken for risk closure, weakening the audit register as a release control.
- **Severity:** **Medium** — governance/data-integrity issue, separate from the underlying Critical exposures.
- **Recommended fix:** restore the entries or append evidence-linked dispositions; make published reports append-only with dated corrections.
- **Confidence:** **Verified** exact commit patches.

### M-03 — Schema parity is improved but not complete populated-upgrade certification

- **Location:** `scripts/schema_parity_check.py`, `scripts/apply_p295_rung.py`, schema v1.2.101.
- **Description/evidence:** P298–P309 adds an 11-dimension fresh-load-versus-live gate and typed preflights. The script leaves full v1.2.89→current ladder replay as a CI follow-up; `schema_rungs` compares version/applied_by but not checksum; function ownership/search_path and default role privileges are outside its listed dimensions. Project-reported green runs are not this review's execution.
- **Impact:** checksum, role/security attributes, populated behavior or interrupted replay can drift while counts and the existing comparison remain green.
- **Severity:** **Medium** — important assurance gap on the most critical component.
- **Recommended fix:** require populated ladder CI, checksum and security-attribute comparisons, interrupted/dirty-volume cases and app/retention-role negative probes. A duplicate-driven v1.2.101 index skip must never produce a successful stamp.
- **Confidence:** **Verified** current gate/source; dynamic equivalence **Unverifiable** here.

### M-04 — Coverage position remains an unbounded read

- **Location:** `apps/backend/apps/peppol/views.py`, `coverage_position`.
- **Description/evidence:** the read returns the full period row set rather than a bounded page. P298 explicitly held OPS-01; coverage did not subsequently change. Earlier latency figures are not repeated as current measurements.
- **Impact:** large periods can increase latency, memory and payload size and impede review.
- **Severity:** **Medium** — scale/performance risk.
- **Recommended fix:** additive bounded pagination with stable ordering, documented default/max, totals and filters; use an explicit export path for full extracts.
- **Confidence:** **Reasoned** current implementation; no benchmark executed.

### M-05 — Settlement cash evidence needs internal-transfer netting and query batching

- **Location:** `apps/backend/apps/gst/services/return_service.py`, `_journal_cash_magnitude`.
- **Description/evidence:** the prior source finding identifies one-sided summation of opposing bank legs and per-allocation account lookup. P298 explicitly held FIN-01; later return-service commits target missing-period disclosure, not settlement cash. No inter-bank allocation was created here.
- **Impact:** internal transfers can be mistaken for external cash settlement; repeated lookups add N+1 behavior.
- **Severity:** **Medium** — accounting edge case plus scale inefficiency.
- **Recommended fix:** net opposing journal legs per currency, exclude internal transfers from external cash evidence, prefetch account mappings, and preserve genuine payment/refund signs.
- **Confidence:** **Reasoned** from held register/scoped changes; not a fresh runtime reproduction.

### M-06 — Breach-password and breach-email screening are disabled on the public mirror

- **Location:** public health routes; production `check_breach_corpus_knobs`.
- **Description/evidence:** both health bodies currently report `loaded:false` and zero entries for both corpora. Production registers warnings that empty knobs mean screening OFF and fail-open by design. No login was attempted.
- **Impact:** known-compromised credentials receive no corpus-based escalation on an internet-facing shared-account demo; the public body also discloses the gap.
- **Severity:** **Medium** — missing defense-in-depth on a public credential surface.
- **Recommended fix:** load versioned appropriately licensed corpora, monitor freshness/readiness, and require an approved production exception for any fail-open posture. Reduce public health detail.
- **Confidence:** **Verified** health bodies and source; request-time behavior not executed.

---

## 6. Findings — Low

### L-01 — Status language outruns remaining compliance and assurance boundaries

- **Location:** `README.md`, `Project_Architecture_Document.md`, `API_CLI_Usage_Guide.md`.
- **Description/evidence:** README uses `Production Ready` and broad `Complete` labels while InvoiceNow applicability/date rules, deployment posture and current artifact proof remain open. Historical performance/status figures are not independent evidence.
- **Impact:** operators can overestimate statutory coverage and skip required tax-owner, migration and activation checks.
- **Severity:** **Low** — communication/consistency issue; not a claim that features are absent.
- **Recommended fix:** use scoped capability statements separating local F5 preparation, local filing record, AP configuration, C5/IRAS activation, statutory cohort determination and independent assurance.
- **Confidence:** **Verified** current documents.

### L-02 — Recovery tooling retains copy-paste shared demo secrets and fragile backup locality

- **Location:** `docs/z_sandbox_pg_complete_database_recovery.py`, `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`.
- **Description/evidence:** recovery constants provide public demo/Redis password fallbacks; the runbook prints the shared demo login and keeps the latest dump in the container unless mirrored off-host. No literal is reproduced here.
- **Impact:** copy-paste recovery can reuse public credentials and create false confidence in backup durability.
- **Severity:** **Low** in the explicitly synthetic mirror; must be fixed before any real-data use.
- **Recommended fix:** require protected runtime secrets without password fallbacks, redact captures and make off-host backup presence a preflight requirement.
- **Confidence:** **Verified** current source/runbook.

---

## 7. Informational assurance gaps

### I-01 — Authenticated real-world E2E was not executable with the available interface

The HTTP reader is retrieval-only. It cannot complete stateful POST login, browser navigation, MFA ceremonies, GST mutations or cleanup. Five public GET observations were executed; no credential was used and no live record was changed. Earlier authenticated results remain historical evidence, not current execution. **Unverifiable**, not a product defect.

### I-02 — No local clone, LedgerSG suite, dependency audit or PostgreSQL execution was available

Immutable GitHub API/raw retrieval replaced a local checkout. No LedgerSG test/lint/type/build/audit/Docker/database command was run. The dashboard's own build is separate and proves nothing about LedgerSG. **Unverifiable**, with the exact completion plan below.

---

## 8. Critical-component deep dives

### 8.1 `database_schema.sql` recent-change regression review

| Rung | Change | Assessment |
|---|---|---|
| v1.2.90 | Cash-evidence attribution freeze; ordered default-org audit lookup | Appropriate provenance/determinism fix; held-volume function comparison not run. |
| v1.2.91 | Coverage checksum/build version; one-shot manual evidence upgrade | Additive traceability preserving append-only evidence. |
| v1.2.92 | Statutory FK CASCADE→RESTRICT | Correct retention direction. |
| v1.2.93 | Controlled declaration supersession | Correction without rewriting filed evidence. |
| v1.2.94 | Mixed/unknown review vocabulary | Avoids invented compliance certainty. |
| v1.2.95 | Per-family coverage components | Explainable mixed classification. |
| v1.2.96 | Retention floor/legal hold/authorised purge | Strong control; reconstruction drill still required. |
| v1.2.97 | Coverage DELETE policy; retention-role GUC guards | Closes source-row rebuild and unauthenticated purge-setting classes at source. |
| v1.2.98 | One-default index; journal RESTRICT; auth revokes | Additive integrity/least privilege; dirty-volume behavior needs reconciliation. |
| v1.2.99 | `RETENTION_PURGE_RECOVERED` vocabulary | Explicit recovery evidence. |
| v1.2.100 | Payment org FK RESTRICT | Prevents payment loss without deleting dirty evidence. |
| v1.2.101 | Partial unique recovery-completion index | Appropriate race backstop; duplicate-volume skip requires loud applier postconditions. |

The subsequent early `GRANT SELECT ON core.app_user` was itself a fresh-bootstrap regression because the role did not yet exist. `4862665f` fully reverted it. **No net early-grant regression exists at audited HEAD.** That conclusion is based on exact patches and does not certify fresh or upgraded catalogs.

The v1.2.101 block counts duplicate completion links before creating its unique index and does not delete immutable audit rows to force the constraint. This is directionally correct. A dirty-volume apply must prove that skipping index creation cannot be stamped as success. No such dynamic case was run.

### 8.2 MFA and session assessment

**Strong controls observed in current source:**

- Confirmed TOTP device selected `FOR UPDATE`; disappearance raises typed `mfa_state_changed`, closing the single-factor fail-open.
- RFC-6238 verification uses `pyotp`, shared ±1-step tolerance, persisted anti-replay counters and conditional updates that prevent concurrent reuse.
- Failed-attempt accounting uses atomic updates and escalating lock windows; the cap has a recovery-code escape path.
- New recovery codes use 128-bit material; digests support a server pepper with dual-read migration.
- Step-up windows are 300 seconds, scope-stamped and session-lineage-bound; sensitive scopes are centrally registered.
- Production defaults `REQUIRE_FILING_MFA=True` and includes WebAuthn RP and secret-envelope boot checks.

**Residuals:** public development key custody can bypass the login/MFA boundary if active (C-02); the mirror's shared account/development profile is not production identity governance (H-01); WebAuthn public ceremonies, two-connection disappearance, refresh replay and lock/replay cases were not executed. Production's secure default does not prove the public development mirror enforces it.

### 8.3 GST F5/F7/F8 assessment

**Material strengths maintained:**

- All 21 boxes are represented in the statutory model/archive; derived boxes are recomputed server-side.
- Missing and negative rates fail closed; line GST uses explicit `ROUND_HALF_UP` cent rounding.
- BCRS deposit lines carry zero GST and are excluded from component mixing.
- Negative amounts follow the IRAS Box-13-only non-negative exception.
- Box 13 uses a GL/P&L operating-revenue basis with document-basis variance disclosure.
- F7 has a five-year correction-window seam; filing declarations preserve computed/filed snapshots and override evidence.

**Current primary-source checks:**

- IRAS F5/F8 requires SGD, cents only in Boxes 6 and 7, whole-dollar presentation elsewhere, negative values where applicable except Box 13, and F8 treatment for retained assets/pre-cancellation supplies.
- IRAS F7 concession requires **both** net GST error ≤ S$3,000 across all affected periods and non-GST error ≤5% per affected period; Box 12 is excluded; revised full figures are required; an F7 request is deleted after 14 days.
- These boundaries need executable tests. In particular, whole-dollar presentation should be checked against the current “omit cents” wording rather than assumed equivalent to ordinary nearest-dollar rounding. No new rounding defect is asserted without the relevant presentation-path execution.

### 8.4 InvoiceNow regulatory assessment

Current IRAS guidance confirms:

- phased obligations through 2031 and entity exclusions;
- standard-rated, zero-rated and exempt transaction populations with named non-submission exclusions;
- submission by the earlier of actual filing and filing due date;
- issuance/posting transaction-date rules distinct from F5 time of supply.

The implementation's earlier-of deadline and activation honesty are directionally correct. H-02/H-03 remain release-blocking for statutory reliance. Local `FILED`, `iras_confirmation`, AP `DELIVERED`, `is_configured` and C5/IRAS activation are different facts and must never be collapsed into one “compliant” badge.

---

## 9. Prior seven-report reconciliation

### 9.1 Root-cause disposition matrix

| Finding family | Current verdict | Current evidence / residual |
|---|---|---|
| Committed PAT / refresh credential | **Partial** | P298 redaction; history/revocation/artifact review unresolved (C-01). |
| Published JWT/AP/MFA keys | **Open** | Current development settings and runner fallback remain (C-02). |
| Public development mirror / health provenance | **Open** | Current development HTML, admin and detailed health without build SHA (H-01). |
| InvoiceNow issuance/posting date | **Open** | No dedicated transaction-date basis (H-02). |
| InvoiceNow cohorts / exclusions | **Open** | No effective-dated first-class model (H-03). |
| `pg_dumpall` restore safety | **Partial** | Drop-first added; non-fail-closed replay and `NOT VALID` fallback remain (H-04). |
| Early app-user GRANT regression | **Resolved at source** | Exact addition and complete revert; process gap M-01 remains. |
| Populated schema upgrade parity | **Partial** | Mechanical gate added; full populated CI and expanded attributes residual (M-03). |
| Stale p243 census / rung preflights | **Resolved at source** | 48/158 admitted; P306/P309 preflights/scope gates; not executed here. |
| Quarterly missing-period disclosure | **Resolved at source** | P298 ended-period/bulk-query fix plus P299 prescribed-offset correction. |
| `es-toolkit` / `parse5` advisories | **Resolved at source** | P298 lockfile patched versions and project-reported `npm audit 0 high`; no fresh audit. |
| Vitest accessibility/key warnings | **Resolved at source** | P298/P299 fixes and project-reported zero-warning run. |
| MFA factor-disappearance fail-open | **Resolved at source** | Typed `mfa_state_changed` under row lock remains. |
| MFA replay/lock/scoped step-up | **Not retested** | Strong current source; no dynamic ceremony/race proof. |
| Privileged filing without MFA | **Partial** | Production strict default; public development posture remains. |
| Retention archive / purge RLS | **Not retested** | Source remediation remains; reconstruction and role probes not run. |
| Peppol settings round-trip | **Not retested** | Source fix remains; no authenticated save/reload. |
| Coverage totals/all-clear/BCRS | **Not retested** | Source fixes remain; no current live fixture. |
| Statutory GST registration turnover | **Resolved at source** | Earlier “missing monitor” claim was corrected; monitor exists end-to-end. |
| Unpaginated coverage read | **Open** | P298 held OPS-01 (M-04). |
| Settlement internal-transfer cash / N+1 | **Open** | P298 held FIN-01 (M-05). |
| Breach corpora unloaded | **Open** | Both current health bodies report unloaded (M-06). |
| Branch protection | **Open** | Current API reports false/no checks (M-01). |
| Audit-report Critical deletions | **Open** | Three exact patches re-verified (M-02). |
| Demo duplicate orgs / regime NONE | **Not retested** | Authenticated org data was not queried; old counts not carried forward. |
| WebAuthn external recipe | **Partial** | P298 recipe knobs and production E099; current ceremony not run. |

### 9.2 Per-report conclusion

| Report | Net conclusion at current HEAD |
|---|---|
| **2026-12-23_1** | Materially updated, not cleared. Redaction, restore and migration changes landed; central credentials/key custody/deployment/InvoiceNow findings remain. |
| **2026-12-23_2** | Dependencies, stale rung handling, warnings, quarterly disclosure and parity improved. Cash netting and coverage pagination were explicitly held. |
| **2026-12-23_3** | Corrections retained. Statutory turnover stays closed; restore/cash findings remain; parity is stronger but not complete populated CI. |
| **2026-12-23_4** | Planning baseline, not independent runtime proof. Its insistence on re-validation is appropriate; it is not counted as an independent audit pass. |
| **2026-12-23_5** | Later remediation supersedes several rows. Its Critical deletion is directly verified and remains a governance issue. |
| **2026-12-23_6** | Strong historical E2E. Quarterly and dependency issues fixed at source; historical HMAC/authenticated results were not rerun. |
| **2026-12-23_7** | Now 36 commits behind. P298–P309 closes several engineering rows; its central NO-GO remains supported. |

**No requested report is fully cleared. Equally, it would be inaccurate to deny the extensive source remediation.**

---

## 10. Public observations and real-world E2E plan

### 10.1 Executed public observations

| Probe | Observed result | Confidence / limitation |
|---|---|---|
| `GET /health/` | Healthy/connected/version 1.0.0; audit telemetry; corpora unloaded; no build SHA | **Verified body only.** Not schema/artifact proof. |
| `GET /api/v1/health/` | Same detailed shape; latest `emit_total=4`, failed/critical-failed=0 | **Verified.** Detail gate not evident publicly. |
| `GET /` on web | Next development/Turbopack/HMR payload and dashboard references | **Verified development serving.** |
| `GET /admin/login/` | Django administration login page | **Verified public route.** No authentication. |
| `GET /login` | Email/password form and recovery/registration links | **Verified retrieval only.** No submission. |
| Authenticated workflows | Not run | **Unverifiable** with retrieval-only interface. |

### 10.2 Safety controls for the operator run

Run only after C-01/C-02 containment. Use newly created synthetic organisations and named test users; never canonical demo books. Do not file a real return, transmit to an authority/AP, purge public evidence or test credentials against third parties. Serialise browser tests, redact HAR/logs at capture time, verify redaction before persistence, and verify cleanup through both active lists and direct test-org queries. Record SHA, image digests, profile, schema checksum, commands, UTC/SGT timestamps, exit codes and complete logs.

### 10.3 Scenario matrix — all Not run here

| ID | Scenario | Required observable evidence |
|---|---|---|
| E-01 | Two-session login → me → orgs → refresh → reload → targeted logout | Reload survives; only target lineage revoked; cookie attributes correct; no tokens in logs. |
| E-02 | Wrong/unknown identity, malformed payload, foreign refresh, `alg=none` | Neutral typed failures; no 500/enumeration; foreign refresh refused before side effects. |
| E-03 | TOTP enrol/confirm → login → recovery → scoped step-up → disable | One-time secret/recovery, replay refusal, lock ladder, scope isolation and revocation. |
| E-04 | Pause password-verified login; deactivate factor on second connection; resume | `mfa_state_changed`; no single-factor JWT or partial state. |
| E-05 | Public-host WebAuthn register/passwordless/step-up/removal | Correct RP/origin, single-use type-bound challenges, sign-count/revocation behavior. |
| E-06 | Owner/Viewer across two synthetic orgs | Viewer read-only; consistent foreign-org 403/404; no cross-tenant/cache leakage. |
| E-07 | SR/ZR/ES/OS/OP/NA/ME/mixed/unknown/CN/BCRS/rounding | Independent Decimal oracle; BCRS excluded while beverage GST remains; unknowns require review. |
| E-08 | F5 compute/review/local-file at 00:30 SGT; F7/F8 | SGT deadline; immutable declaration; F7 $3,000/5%/Box-12/14-day; F8 assets. |
| E-09 | Invoice issued in A with tax point/payment in B; purchase posting election | InvoiceNow follows issuance/posting independently of F5 and appears exactly once. |
| E-10 | Cohort/exclusion portfolio | Correct applicability; excluded rows leave overdue denominator; genuine ZR control remains. |
| E-11 | AP settings PATCH/reload/unrelated save; late/unknown/BCRS | URL/LEI preserved; secrets hidden; totals reconcile; no false all-clear. |
| E-12 | PAYMENT/REFUND/partial/excess/reversal/internal transfer/idempotency | Exact liability/cash; internal transfer zero external cash; altered replay refused. |
| E-13 | Maximal F5/F7/F8 → archive → purge in disposable DB | Full interpretation/reconstruction; digest verifies; only retention role succeeds. |
| E-14 | Fresh v1.2.101 and populated v1.2.89→v1.2.101 with interruption/replay | Expanded normalized equality, negative role behavior and truthful history. |
| E-15 | Off-host backup → UAT mutations → clean-cluster restore → reconciliation | Original untouched until verified; no residue or unexplained `NOT VALID` constraints. |
| E-16 | Two rotated sessions and predecessor replay; sibling-domain hint manipulation | Affected lineage revoked, unrelated session survives, audit or safe failure. |
| E-17 | Production-profile negative tests | No DEBUG/HMR/admin; HTTPS/HSTS, restricted CORS, enforcing CSP, reduced health, non-public keys. |
| E-18 | Exact frozen-SHA release gates | Backend/frontend lint/type/test/build/audit exit 0 with complete logs and zero unexpected skips. |

A HTTP 200, object count, version label or test badge alone is not acceptance.

---

## 11. Risk-ordered remediation plan

| Priority | Owner | Action | Closes |
|---|---|---|---|
| **P0 — contain** | Security + repository owner | Revoke PAT/sessions, rotate shared credentials, inspect logs/images, gate hostnames. | C-01 exposure window |
| **P0 — key custody** | Backend security | Remove literals/fallbacks; runtime-only secrets; rotate/revoke/re-seal; boot denylists. | C-02 |
| **P0 — production surface** | Platform engineering | Production artifacts, admin off, HTTPS/HSTS, Secure cookies, CSP, reduced health, provenance. | H-01, M-06 |
| **P1 — recovery safety** | Database operations | Clean-cluster fail-closed restore, full verification and off-host backups. | H-04, L-02 |
| **P1 — statutory model** | Tax owner + GST engineering | InvoiceNow dates, phased applicability and exclusions with boundary tests. | H-02, H-03 |
| **P1 — governance** | Repository owner | Protect main, CODEOWNERS, schema/security gates, restore/evidence-link deleted findings. | M-01, M-02 |
| **P2 — correctness/scale** | GST + Peppol engineering | Bound coverage reads; net internal transfers; batch mappings. | M-04, M-05 |
| **P2 — assurance** | QA + database engineering | Execute all 18 scenarios; promote expanded populated parity and archive/restore drills to CI. | M-03, I-01, I-02 |

---

## 12. Pre-mortem

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Typed validation/error envelopes are substantial; authenticated invalid-input replay not run. |
| Credential theft / repository consumers | **Highest immediate risk.** Revocation and audit-log review precede further public testing. |
| Concurrency | MFA, allocation and recovery races have source remedies; two-connection release proof outstanding. |
| Scale | Coverage is unbounded; project benchmarks were not independently reproduced. |
| Partial network/AP failure | Delivery/activation states are distinguished in design; timeout/retry/partial-ack injection not run. |
| Empty/NULL/mixed data | Review markers/component evidence improved; cohort/exclusion unknowns remain. |
| Migration interruption | Typed preflights improved; populated interruption/resume and expanded parity unproven. |
| Retention/deletion | Archive completeness has source remediation; actual archive→purge→reconstruction not run. |
| Backup/restore | Current drop-first/continue-on-error procedure can create data loss or false green mixed state. |
| Public exposure | Development server, admin, health detail and public keys require synthetic-only containment. |
| Build reproducibility | Live health has no build SHA; exact artifact cannot be tied to audited HEAD. |
| Audit integrity | Deleted Critical findings and unprotected edits can hide release blockers. |

---

## 13. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Source identity | GitHub commit/branch APIs | HEAD `e296551…`; schema v1.2.101 | **Verified** |
| Drift from report 7 | Compare API/history | 36 commits; application/tooling changes present | **Verified** |
| Branch protection | Current branch API | `protected:false`, no required checks | **Verified** |
| Recent schema grant | Exact add/revert patches | Early grant added and fully removed | **Verified history; DDL unexecuted** |
| v1.2.101 rung | Current schema/applier | Guarded partial unique index and postconditions present | **Verified source; dirty-volume run unexecuted** |
| Credential exposure | Current/historical patches | PAT/refresh exposure and later redaction; values withheld | **Verified exposure; validity/revocation unverified** |
| Key custody | Current settings/compose/runner | Public development keys, env override and incomplete denylist | **Verified source; live reuse reasoned** |
| Public health | Two HTTPS GETs | Healthy/connected, detailed telemetry, corpora off, no build SHA | **Verified body only** |
| Public web/admin/login | Three GETs | Development assets, public admin, public login form | **Verified** |
| MFA fail-open | Current service source | Typed `mfa_state_changed` under row lock | **Verified source; race unexecuted** |
| GST/InvoiceNow rules | Current source/history + IRAS primary guidance | Period/cohort/exclusion gaps remain | **Verified rule gap; runtime effect reasoned** |
| Restore runbook | Current source inspection | Drop-first, continue-on-error, `NOT VALID` fallback | **Verified instruction gap; consequence reasoned** |
| Dependency advisories | P298 history/manifest | Patched lockfile and project-reported 0 high | **Project-reported; no fresh audit** |
| Quarterly disclosure | P298/P299 history | Ended-period and prescribed-offset fixes | **Verified source/history; runtime not run** |
| Project suite totals | Manifest | 5,238 / 1,394 / 86 | **Project-reported, not independently verified** |
| Authenticated E2E | Retrieval-only interface | Demo credential unused; no mutations | **Unverifiable** |
| Local LedgerSG gates | Not run | No claims of green tests, schema load, restore or audit | **Unverifiable** |

---

## 14. Source references

### 14.1 Immutable repository baseline

- Audited tree: <https://github.com/nordeim/ledgersg/tree/e2965519535ba42cd319deaae95cdd705018a022>
- Schema grant addition: <https://github.com/nordeim/ledgersg/commit/a475d0c4a4f862d79eaa8fd50d8c348b488a314c>
- Grant revert / credential exposure: <https://github.com/nordeim/ledgersg/commit/4862665f1528d9c573362148a4a127bf3eb7171d>
- P298 remediation: <https://github.com/nordeim/ledgersg/commit/455f286e56df461c7539daac3449b146a395b101>
- P299 prescribed-grid correction: <https://github.com/nordeim/ledgersg/commit/08318babdd6c1fe890e83b9b1905ad75ba985179>
- Audit deletion examples: <https://github.com/nordeim/ledgersg/commit/ec4a81d2cccefb11bd53b9943443267eb3f7546f>, <https://github.com/nordeim/ledgersg/commit/75e6bd1efb743d902bf28790ca933d4cb82b0bce>, <https://github.com/nordeim/ledgersg/commit/73cea8615aa26bc698b96397c0f84bb8e23a83a1>
- Public health: <https://ledgersg-api.jesspete.shop/health/>

### 14.2 Primary regulatory sources

- IRAS, **GST InvoiceNow Requirement**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>

---

## 15. Final decision and handoff

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, authorised retention purge, or unrehearsed database upgrade/restore.

A production reconsideration requires C-01/C-02 and H-01…H-04 to be remediated, followed by E-01…E-18 on one immutable, clean release artifact with verifiable build provenance. M-01…M-06 need named owners and closure evidence; L-01/L-02 require disposition; informational gaps must not be converted into implied passes.

No LedgerSG fixes were applied because this was Mode C. No target commit or push was attempted. This report is the sole audit deliverable artifact; the accompanying read-only explorer is a navigation/export view of the same evidence and does not add test results.

**Deferred debt is explicit:** authenticated E2E, full LedgerSG suites and dependency execution, fresh/held-volume expanded database equivalence, retention reconstruction, clean-cluster restore and live key/cookie/WebAuthn proof remain to be executed on an operator-controlled host after credential containment.
