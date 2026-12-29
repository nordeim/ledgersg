# LedgerSG — Final Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Live E2E Validation

**Audited repository:** `https://github.com/nordeim/ledgersg.git`  
**Audited branch / commit:** `main` at `ea6b61bac3144082022390f774f8910b16fedb3e`  
**Schema:** `apps/backend/database_schema.sql` v1.2.104, 14,080 lines, SHA-256 `c8a08ba6a8160880039830dc9f888049312ceeb34fff59d49d73fa726a99adba`  
**Public runtime assessed:** `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/`  
**Execution window:** 2026-12-28 UTC  
**Final synthetic scenario marker:** `INDEPENDENT-AUDIT-1798498086`  
**Release decision:** **NO-GO for production or real taxpayer data. Conditional synthetic demonstration only after containment.**

## Confidence and safety rules

- **Verified** means executed and observed in this review, or read directly at the audited commit where the finding is purely structural.
- **Reasoned** means a consequence inferred from verified code or instructions but not dynamically exercised.
- **Project-reported** means an upstream claim retained only as historical evidence, not as this review's result.
- **Unverifiable here** identifies exactly what this environment could not establish.
- No forged authentication token was created. Offline HMAC comparison used only a token issued to this reviewer through the supplied demo login.
- No destructive restore, real taxpayer submission, external Peppol/IRAS transmission, shared-account MFA enrollment, or production database administration was attempted.
- Live writes were confined to newly created synthetic organisations. Local `FILED` states used references explicitly marked `SYNTHETIC-LOCAL-...-NOT-IRAS`.
- Secrets and complete tokens are deliberately omitted from this report.

## 1. Executive summary

### 1.1 Findings by severity, deduplicated by root cause

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **3** | C-01, C-02, C-03 |
| **High** | **4** | H-01, H-02, H-03, H-04 |
| **Medium** | **5** | M-01, M-02, M-03, M-04, M-05 |
| **Low** | **3** | L-01, L-02, L-03 |

### 1.2 Decision in one page

1. **The public API still signs access tokens with a repository-published key.** A fresh demo access token used HS256 and a 3,600-second lifetime. Offline HMAC comparison of that review-owned token matched the `runner_default` secret published in `docker/run_z_sandbox_tests.sh`. Production now rejects that key at boot, but the public service runs the development profile and is not protected by that production gate. **C-01 — Critical, Verified live.**
2. **Historical registry/session credential exposure remains an incident without closure evidence.** Redaction at HEAD is not revocation, session-lineage purging, image inspection, or history/artifact cleanup. Current credential validity was not tested. **C-02 — Critical, exposure Verified; current revocation Unverifiable here.**
3. **The restore runbook remains unsafe and internally contradictory.** It first replays the unmodified dump against original database names, then performs a global substitution that produces `test_ledgersg_dev_restore_restore`, and finally drops both live databases before renaming a test-restore database that the substitution did not create. It also says role errors continue while using `ON_ERROR_STOP=1`. **C-03 — Critical instruction defect, Verified; destructive consequence Reasoned and deliberately not executed.**
4. **The public mirror is a development deployment and weakens every MFA assurance claim.** Live probes observed Next development/HMR material, Django admin and DEBUG route disclosure, detailed unauthenticated health telemetry, unloaded breach corpora, non-`Secure` cookies, `rpId="localhost"`, and MFA disabled on the shared Owner. **H-01 — High, Verified live.**
5. **InvoiceNow is not safe for statutory reliance.** The implementation uses the F5 tax point for period membership, has no effective-dated mandate decision, and incorrectly includes excluded reverse-charge and pass-through amounts. In the new live scenario, a small existing registrant's 2026 rows were all marked overdue although that cohort begins in 2028; its reverse-charge bill was `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`; and a refundable BCRS deposit increased coverage net amount from S$1,500 to S$1,510. **H-02/H-03 — High, Verified live and against current IRAS guidance.**
6. **The most important recent GST engineering changes are real, not cosmetic.** The independently calculated mixed F5 matched every expected box, numeric bounds failed closed without changing state, the F5 apportionment journal posted, and the F7 filing reversed the source adjustment and marked the source `AMENDED`. These improvements do not clear the security, InvoiceNow, persistence, or recovery blockers.
7. **Two fresh defects remain directly reproducible.** The F7 `supersession_reversal` disclosure appears in the filing response but disappears after a fresh GET because it is assigned after the final save. The organisation root PATCH silently discards settings-only keys with `200 OK`. **M-01/M-02 — Verified live and at source.**
8. **The latest schema patch shows no new static SQL regression, but dynamic schema certification is incomplete.** P318 correctly restores the missing v1.2.102 fresh-boot history row and adds v1.2.104. No schema commit followed P318 through the audited HEAD. However, no PostgreSQL 17 runtime was available for a fresh load, and the populated drill still replays only v1.2.102 to v1.2.103, not the current or a multi-rung chain. **No dynamic fresh-load claim is made.**

### 1.3 Immediate actions

1. Gate or withdraw both public hostnames; rotate every published trust-chain key and the demo credential; revoke affected session lineages and the historical registry credential; inspect images and audit logs; publish closure evidence.
2. Replace and rehearse the restore runbook on a clean, off-host cluster while both originals remain untouched. Do not execute the current instructions.
3. Introduce effective-dated InvoiceNow applicability/cohort and exclusion decisions, direction-aware issuance/posting transaction dates, and BCRS pass-through exclusion. Require tax-owner approval of the rules and golden fixtures.
4. Persist the F7 disclosure before returning, mirror `PROTECT` on `Payment.org`, and add database-refresh and ORM-deletion regression tests.
5. Derive and run the complete populated migration chain through the current rung on PostgreSQL 17, including fresh, populated, interrupted, replay, app-role, and data-integrity probes.

## 2. Scope, architecture and method

### 2.1 Architecture assessed

- Next.js 16 / React 19 frontend with client-memory access tokens, an HttpOnly refresh cookie and a JavaScript-readable session hint.
- Django 6 / DRF backend with service-layer accounting, SimpleJWT, TOTP, WebAuthn, scoped step-up and Celery/Redis.
- SQL-first PostgreSQL schema with unmanaged ORM mirrors, seven domain schemas, RLS, database triggers and rung-history/applier tooling.
- Outbound InvoiceNow/Peppol integration plus a separate InvoiceNow coverage ledger.
- A four-service **development mirror** (`db`, `redis`, `api`, `web`) exposed through a two-hostname Cloudflare Tunnel. This is distinct from the production-oriented backend-only Docker stack.

### 2.2 Material reviewed

The review covered the requested architecture, deployment, API/CLI and Docker documents; the skills catalog and the `code-review-and-audit`, `agent-browser`, and z-sandbox execution skills; recent schema commits and patches; authentication, MFA, WebAuthn and tenant/session code; GST F5/F7/F8 calculation, filing, apportionment and coverage services; ORM/DDL retention mappings; and all nine requested prior reports.

Review dimensions included correctness, security, data integrity, concurrency, error handling, performance and bounded reads, test quality, maintainability, dependency health, deployment consistency, regulatory behavior, recovery safety and repository governance.

### 2.3 Executed and not executed

**Executed:** full clone and history inspection; source and patch review; static schema invariants; anonymous HTTPS probes; CORS preflights; real browser login/reload/logout; two-session refresh/replay/logout; isolated six-document GST workflow; local F5/F7 filing; coverage reads; negative numeric bounds; organisation PATCH behavior; cleanup; locked frontend dependency install and audit; TypeScript; ESLint; full Vitest; standalone frontend build; and an adversarial decimal regression test.

**Not executed:** backend pytest/ruff/mypy, backend dependency audit, PostgreSQL fresh load, populated applier drill, full 86-spec Playwright suite, real authenticator/TOTP enrollment, external IRAS/Peppol submission, destructive restore, credential validity testing, or production administration. Python 3.11.2, no PostgreSQL client/server and no Docker daemon were available locally; the backend requires Python 3.12 or newer and PostgreSQL 17 for the relevant certification.

## 3. Findings — Critical

### C-01 — The live API signs JWTs with a repository-published key

- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/development.py:25-37,132-141`; public `POST /api/v1/auth/login/`.
- **Description:** The public development mirror uses a secret published in the repository. The production denylist at `production.py:60-89` does not protect a service running development settings.
- **Evidence:** Fresh login returned HS256 with `exp - iat = 3600`, integer `tv` and string `sid`. Offline HMAC-SHA-256 verification of the review-owned access token matched only the published `runner_default` candidate. Live HTML, DEBUG pages and the development token lifetime independently corroborate the profile.
- **Impact:** Anyone with the repository can reproduce the signing root and potentially mint accepted identities or authorities, bypassing passwords, TOTP, WebAuthn, lockout and role checks. No forged token was needed or attempted to establish the custody failure.
- **Severity:** **Critical** — authentication trust-root compromise on an internet-facing service.
- **Recommended fix:** Contain the hostnames; move to production settings and artifacts; use independent runtime-only high-entropy keys for Django/JWT/AP/MFA; remove split-binding ambiguity; rotate and re-seal secrets; revoke all existing lineages; prove every published candidate fails verification afterward.
- **Confidence:** **Verified live.**

### C-02 — Historical registry and session credential exposure lacks closure evidence

- **Location:** Git history including `4862665f` and the finding-deletion commits `ec4a81d2`, `75e6bd1e`, `73cea861`; historical mirror deployment records.
- **Description:** A Docker Hub PAT and a complete refresh/session credential were publicly committed. Current-file redaction does not revoke credentials, invalidate sessions, inspect published image layers or remove exposed history.
- **Evidence:** Exposure and historical patches are documented in the audited history and previous reports. No repository evidence establishes PAT revocation, session-lineage purge, image inspection, misuse review or a dated history/artifact remediation plan. Secret values were not reproduced or tested here.
- **Impact:** Possible registry/supply-chain and account/session compromise for the entire exposure window.
- **Severity:** **Critical** — incident closure is required even if current validity is unknown.
- **Recommended fix:** Revoke and rotate; purge affected session lineages; inspect registry images, access logs and application audit events; document scope and dates; clean history/artifacts using a controlled plan; publish evidence that the old credentials fail.
- **Confidence:** **Verified exposure/history; Unverifiable current validity and revocation.**

### C-03 — The restore runbook can destroy the only good test database and cannot run as written

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:14-60,74-82`.
- **Description:** Step 2 first runs the original dump against original names. The selected `sed` expression applies `ledgersg_dev -> ledgersg_dev_restore` before `test_ledgersg_dev -> test_ledgersg_dev_restore`, so the test name becomes `test_ledgersg_dev_restore_restore`. Step 4 then drops both live databases and tries to rename `test_ledgersg_dev_restore`, which was not created. `ON_ERROR_STOP=1` also contradicts the statement that role errors are allow-listed and replay continues.
- **Evidence:** Direct line-by-line instruction review and substitution tracing. The destructive sequence was not run.
- **Impact:** At best, immediate restore failure; if an operator reaches the switch, the live test database is dropped without a viable renamed replacement. The later `NOT VALID` residue lane also targets live names and undermines a single fail-closed narrative.
- **Severity:** **Critical** — explicit recovery-path data-loss risk.
- **Recommended fix:** Remove the original-name replay; restore once into genuinely fresh names with identifier-safe, single-pass transformations; assert database names, schemas, objects, policies, constraints, rung history, row checksums and application behavior; only then perform a reversible cutover. Rehearse on a clean cluster with encrypted off-host backups and a rollback owner.
- **Confidence:** **Verified instruction defect; Reasoned consequence.**

## 4. Findings — High

### H-01 — Public development infrastructure defeats the intended MFA/deployment boundary

- **Location:** Both public hostnames; `docker/docker-compose-z-dev-sandbox.yml`; development settings and cookie configuration.
- **Description:** The internet-facing mirror serves development artifacts and operational detail while using a shared, MFA-less Owner and non-production WebAuthn/cookie settings.
- **Evidence:** `/admin/login/` returned 200; an unknown API route returned a DEBUG 404 containing `config.urls` and `__debug__`; web login HTML contained Turbopack/HMR, Next devtools and React development material; public health returned audit counters and `breach_corpus.loaded=false` with no build SHA; login cookies lacked `Secure`; passwordless begin returned `rpId="localhost"`; `/auth/mfa/` returned `{enabled:false,pending:false}`. API responses lacked HSTS while the web response included it. Exact-origin CORS did pass.
- **Impact:** Information disclosure, unusable public passkeys, larger session/credential attack surface and no reliable evidence that production MFA controls protect the public account.
- **Severity:** **High** — release blocker for public/real-data use.
- **Recommended fix:** Cloudflare Access containment first; production Next standalone and Django production profiles; no public admin/debug routes; minimal health with immutable build/schema identity; HTTPS/HSTS and Secure cookies; exact public WebAuthn RP/origin; named MFA-protected users; active breach corpora or an accepted visible deviation.
- **Confidence:** **Verified live.**

### H-02 — InvoiceNow period and mandate-cohort decisions are not statutory decisions

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:386-430`; status/deadline logic at `1215-1260`; organisation registration/cohort model.
- **Description:** Period membership deliberately reuses `COALESCE(tax_point_date, issue_date)` from F5. IRAS instead uses the invoice issuance date or accounting-posting date, depending on direction/document. There is no effective-dated applicability result for the 2025-2031 cohorts, excluded businesses, or an `UNKNOWN_REVIEW_REQUIRED` mandate state at the organisation level.
- **Evidence:** The source states that it mirrors the F5 tax-point computation. In the live synthetic org with a 2025 registration date and small supplies, all six 2026 documents were marked `OVERDUE_NEVER_SUBMITTED`. Current IRAS guidance places an existing small registrant's relevant cohort in 2028, not 2026.
- **Impact:** Transactions can be assigned to the wrong return and organisations can receive false overdue/compliance alarms before their mandate starts. Conversely, a wrong date can omit transactions from the required period.
- **Severity:** **High** — statutory period and population correctness.
- **Recommended fix:** Store a direction-aware `coverage_transaction_date` independent of F5; add an effective-dated applicability/cohort policy with evidence, excluded-business taxonomy and unknown-review state; compute deadlines only when applicable; test cross-period early payment, issuance/posting divergence and every cohort boundary.
- **Confidence:** **Verified at source and live; regulatory rule Verified against current IRAS guidance.**

### H-03 — Reverse charge is falsely overdue and BCRS pass-through inflates coverage amounts

- **Location:** `_supply_type` and amount composition in `apps/backend/apps/peppol/services/coverage_service.py`; live coverage endpoint.
- **Description:** An `IMPORTED_SERVICE` purchase coded `RS` becomes `STANDARD_RATED` before the supply-class exclusion fallback. Current IRAS guidance excludes reverse-charge transactions from InvoiceNow submission. The coverage net amount also includes a BCRS refundable deposit even though the engine treats it as a non-revenue pass-through.
- **Evidence:** Live `BILL-00002` (`RS`, imported service) returned `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`, net S$1,000. Live `INV-00001` returned net S$1,510 although its taxable service amount was S$1,500 and the remaining S$10 was a refundable BCRS deposit.
- **Impact:** False overdue denominators, unnecessary/incorrect submissions and misstated statutory coverage values.
- **Severity:** **High** — reproduced regulatory-population and amount errors.
- **Recommended fix:** Classify reverse-charge and other IRAS excluded transactions as excluded with reason before generic SR mapping; keep the business-level reverse-charge obligation separate from transaction-level InvoiceNow scope; exclude BCRS principal from submission net and totals while retaining accounting evidence; add tax-owner-approved fixtures.
- **Confidence:** **Verified live and against current IRAS guidance.**

### H-04 — `Payment` retains an ORM cascade against the database `RESTRICT`

- **Location:** `apps/backend/apps/core/models/payment.py:12`; `common/models.py:55-72`; `database_schema.sql:1702-1708`.
- **Description:** P318 mirrored `PROTECT` for threshold snapshots, bank transactions and journal entries, but `Payment` still inherits `TenantModel.org` with `on_delete=models.CASCADE`. The DDL correctly specifies `ON DELETE RESTRICT`.
- **Evidence:** Direct model and DDL comparison. Django's deletion collector can collect and delete payment children before the database evaluates the organisation FK. The public API soft-deactivates organisations, so this is not claimed as an anonymous exploit.
- **Impact:** A privileged ORM organisation deletion can erase statutory payment records despite the database's stated retention control.
- **Severity:** **High** — data-loss risk in an administrative path.
- **Recommended fix:** Override `Payment.org` with `on_delete=models.PROTECT` and a matching related name; add an ORM deletion test for an organisation whose only statutory child is a payment, plus direct-SQL refusal and full FK/ORM parity checks.
- **Confidence:** **Verified at source; dynamic deletion consequence Reasoned, not executed.**

## 5. Findings — Medium

### M-01 — F7 supersession disclosure is not persisted

- **Location:** `apps/backend/apps/gst/services/return_service.py:2882,2955,3008-3135`.
- **Description:** `gst_return.save()` persists the filing declaration before the F7 block assigns `declaration["supersession_reversal"]`. There is no subsequent save.
- **Evidence:** The live F7 filing response contained `{posted:true, entry_id, entry_date}`; an immediate fresh GET returned no `supersession_reversal`. The source return did become `AMENDED`, proving that the supersession path itself ran.
- **Impact:** The durable statutory record loses the reversal entry ID/date or skip reason, while immediate API consumers and in-process tests can falsely appear correct.
- **Severity:** **Medium** — audit-evidence persistence defect.
- **Recommended fix:** Complete the supersession block before the declaration save, or save `filing_declaration` and `updated_at` afterward using the trigger-sanctioned additive update. Add `refresh_from_db()` assertions to every success and skip-lane test.
- **Confidence:** **Verified live and at source.**

### M-02 — Organisation detail PATCH silently drops settings-only/unknown keys

- **Location:** `apps/backend/apps/core/serializers/organisation.py:870-907`; organisation detail view.
- **Description:** `OrganisationUpdateSerializer` lacks an unknown-key gate. `gst_dereg_date` and `gst_filing_frequency` belong to the settings PATCH, but the root PATCH accepts and discards them with 200.
- **Evidence:** On the disposable org, root `PATCH {"gst_dereg_date":"2026-10-15"}` returned 200 and the subsequent detail still contained `gst_dereg_date:null`. Create and settings serializers already demonstrate explicit-refusal patterns.
- **Impact:** API/CLI/agent callers receive false success and later fail dependent workflows such as F8 creation.
- **Severity:** **Medium** — common integration correctness and false-success semantics.
- **Recommended fix:** Reject every undeclared key with a typed 400; for settings-only keys, name `PATCH /api/v1/{org_id}/settings/` in the error. Add no-op and unknown-key contract tests.
- **Confidence:** **Verified live and at source.**

### M-03 — Populated parity does not cover the current rung or multi-rung history

- **Location:** `scripts/populated_upgrade_parity.py:51-60` and its CI lane.
- **Description:** The drill improved to 11 catalog dimensions and app-role probes, but `THE_CHAIN` contains only `apply_p311_rung.py`, the v1.2.102 to v1.2.103 transition. Its fresh comparison target is v1.2.104.
- **Evidence:** Direct script review. The latest schema patch changes fresh-boot history, exactly the sort of difference a current-rung, multi-rung drill should cover.
- **Impact:** CI can report parity without exercising the current seed rung, older populated upgrades, interrupted replay or cross-version data/history equivalence.
- **Severity:** **Medium** — release-assurance gap on the most critical component.
- **Recommended fix:** Version-derive the full applier chain; include current seeds and rung history; compare statutory data as well as catalogs; add interrupted/replayed upgrades and app-role/RLS tests for every supported baseline.
- **Confidence:** **Verified at source.**

### M-04 — `main` is unprotected and audit closure governance is weak

- **Location:** GitHub branch settings and historical finding-deletion commits.
- **Description:** Direct pushes can reach `main` without required reviews or checks. Historical commits removed Critical findings without linked remediation evidence; no motive is inferred.
- **Evidence:** Current GitHub API returned `protected:false`, `enabled:false`, `enforcement_level:"off"`, and empty required checks/contexts at the audited HEAD. HEAD commit verification was unsigned.
- **Impact:** Schema, authentication and GST changes can ship without enforced independent review, while mutable audit artifacts can obscure release status.
- **Severity:** **Medium** — release-control and assurance-integrity gap.
- **Recommended fix:** Protect `main`; require PR review, CODEOWNERS for schema/auth/GST, all CI gates, signed commits where practical, secret scanning/push protection, and append-only finding closure records.
- **Confidence:** **Verified live via GitHub API; history Verified.**

### M-05 — Coverage remains unbounded unless every caller opts into pagination

- **Location:** `apps/backend/apps/peppol/views.py:373-453`; `coverage_service.py:1566-1756`.
- **Description:** `coverage_position()` materialises every row. The view slices only when `limit` is supplied; without it, all rows are returned. Optional pagination does not impose a safe default or a database-bound read.
- **Evidence:** Source control flow shows the unbounded default. Live `?limit=100&offset=0` did return the pagination envelope, so the optional feature works but does not close the default scale issue.
- **Impact:** Large ledgers can cause excessive queries, memory, serialization and response time on a read-only request transaction.
- **Severity:** **Medium** — predictable scale/reliability issue.
- **Recommended fix:** Default to a bounded page with a hard maximum, push filtering/count/slicing into SQL, and preserve totals separately. Keep an explicit compatibility/export lane if unbounded output is genuinely required.
- **Confidence:** **Verified at source; optional pagination Verified live.**

## 6. Findings — Low

### L-01 — Extreme negative scientific notation crashes the shared decimal gate

- **Location:** `apps/web/src/lib/decimal-gate.ts:56-98`.
- **Description:** `Number("1e-999999999")` underflows to finite zero, then `expandDecimal()` calls `"0".repeat(-point)` with an enormous length.
- **Evidence:** A focused Vitest regression asserting no throw failed with `RangeError: Invalid string length`. The scratch test was removed afterward. Existing 13 decimal-gate tests pass and do not cover this boundary.
- **Impact:** Pasting a crafted exponent into a consuming dialog can throw during rendering and attempt an unbounded allocation. This is a client-side robustness issue, not a claimed server vulnerability.
- **Severity:** **Low.**
- **Recommended fix:** Bound exponent magnitude and expansion work before `.repeat()`, reject values beyond the relevant backend precision/magnitude limits, and add extreme positive/negative exponent and allocation-budget tests.
- **Confidence:** **Verified by executed regression.**

### L-02 — Residual organisation cascades need an explicit retention inventory

- **Location:** `database_schema.sql` organisation FK clauses.
- **Description:** Static scanning found 18 remaining `REFERENCES core.organisation(id) ON DELETE CASCADE` clauses. The major threshold, bank transaction, journal and payment DDL keys are restricted, but residual tables are not uniformly classified.
- **Evidence:** Direct static count and DDL review. Soft-deactivation is the normal public lifecycle, which mitigates but does not replace an ORM/SQL retention inventory.
- **Impact:** Future administrative deletion can produce inconsistent retention across statutory and operational records.
- **Severity:** **Low** — residual privileged-path data-governance debt.
- **Recommended fix:** Publish a per-FK operational/statutory classification, align ORM and DDL deliberately, and test every statutory `PROTECT`/`RESTRICT` pair.
- **Confidence:** **Verified at source.**

### L-03 — Shared demo state and audit residue weaken repeatability

- **Location:** Public demo account and substrate-reset lifecycle.
- **Description:** Baseline login listed three active organisations, including a pre-existing `ZZ-AUDIT-E2E-1228194926`, plus `Demo Tenant Two` and `Demo Organisation`. MFA was disabled on the shared account. This review's own iterations required soft deletion because no hard-delete API exists.
- **Evidence:** Authenticated organisation list at baseline; browser default organisation showed the same pre-existing audit org. Five synthetic organisations created during iterative scenario development were soft-deactivated; the successful final scenario returned cleanup 204. None was left active by this review.
- **Impact:** Shared mutable state makes independent results harder to interpret and leaves inactive statutory/test artifacts by design.
- **Recommended fix:** Use per-run isolated accounts/organisations, deterministic cleanup and a visible inactive-artifact register; rotate the shared demo password and disable real-data use.
- **Confidence:** **Verified live.**

## 7. Critical-component deep dive — `database_schema.sql`

### 7.1 Recent commits and regression verdict

- Latest schema-changing commit: `87befb74` (P318). No later schema commit exists through `ea6b61ba`.
- P318 changed 22 lines: header/end version v1.2.104, the missing v1.2.102 fresh-boot insert, a correctly labelled v1.2.103 insert, and the new v1.2.104 insert plus rung comments.
- Static verification found fresh-boot rows for 1.2.100, 1.2.101, 1.2.102, 1.2.103 and 1.2.104 in order. This closes the skipped-history defect described in the commit.
- `GST_APPORTIONMENT` is present in the journal source vocabulary. Threshold snapshot, bank transaction, journal entry and payment organisation FKs are `ON DELETE RESTRICT` in the DDL.
- SECURITY DEFINER functions reviewed have a pinned `search_path` either inline or through a subsequent `ALTER FUNCTION`; `audit.log_change` uses the latter and must not be falsely flagged by a body-only scan.
- No new static SQL regression was established in P318. This is a **static verdict only**, not a fresh-load or populated-upgrade certification.

### 7.2 What remains unproven

No local PostgreSQL 17 runtime was available. Therefore this review does **not** claim:

- successful `ON_ERROR_STOP` fresh initialization;
- the documented 48-object / 158-policy runtime census;
- trigger execution, RLS behavior or direct-SQL retention probes;
- parity between a populated upgraded database and a fresh v1.2.104 database;
- safe execution of any restore instruction.

The populated drill's single old rung and the absent current-rung lane are M-03. The production release must attach actual catalog and application-role evidence, not another textual assertion.

### 7.3 ORM and recovery posture

The P318 ORM mirrors for threshold snapshots, bank transactions and journal entries are genuine improvements. `Payment` is the remaining high-impact mismatch (H-04). Residual cascades require classification (L-02). The restore runbook is a separate release blocker (C-03); it must not be used as evidence of recoverability.

## 8. MFA, WebAuthn and session assessment

### 8.1 Controls present at source

- TOTP secrets and WebAuthn challenges use a Fernet envelope; raw TOTP secrets/recovery codes are disclosed only during enrollment.
- TOTP verification uses constant-time byte comparison, a ±1-step clock window, a monotonic anti-replay counter and a narrow one-shot skipped-window availability exception.
- Wrong-code accounting uses atomic updates and an escalating device-lock ladder; successful verification resets it. Recovery codes are single-use, and production requires a recovery pepper when outstanding rows exist.
- Deactivation requires password re-authentication. Security events revoke prior access through epoch/cutoff and session-lineage mechanisms.
- Step-up windows are scoped and bound to the session lineage. Production defaults mandatory MFA for privileged filing/payment paths.
- WebAuthn uses the maintained `webauthn` package, single-use 120-second challenges, kind checks, credential revocation residue, sign-count clone detection and set-wide probe throttling.
- `tv` and `sid` are required access-token claims; boolean `tv` is explicitly refused.

These are substantial controls. They are not evidence that the public mirror is secure while C-01/H-01 remain.

### 8.2 Live session results

| Check | Observed result | Verdict |
|---|---|---|
| Access token | HS256, 3,600 seconds, required `tv`/`sid`; published HMAC match | **Fail — C-01** |
| Refresh rotation | 200 with a new pair | **Pass** |
| Rotated predecessor replay | 401 | **Pass** |
| Successor after replay | 401; the lineage was revoked | **Pass** |
| Independent sibling lineage | Still 200 after the other lineage replay | **Pass** |
| Targeted sibling logout | 200; subsequent access 401 | **Pass** |
| Browser login and reload | `/dashboard/` before and after reload | **Pass** |
| Browser logout | Returned to `/login/?redirect=%2Fdashboard%2F` | **Pass** |
| MFA status | `{enabled:false,pending:false}` on shared Owner | **Fail for public posture** |
| WebAuthn begin | `rpId:"localhost"` on the public hostname | **Fail — public ceremonies unusable** |
| Cookies | Refresh HttpOnly and SameSite=Lax, but both cookies lacked `Secure` | **Fail for public posture** |

A real TOTP enrollment, recovery-code replay and virtual-authenticator WebAuthn ceremony were deliberately not performed against the shared account. Their dynamic production assurance remains **Unverifiable here**, not a pass.

## 9. GST return and regulatory assessment

### 9.1 Independent live mixed-portfolio arithmetic

The scenario created and approved six documents in a fresh synthetic GST-registered org: SR S$1,500 plus BCRS S$10, a S$100 SR credit note, ZR S$500, ES S$200, TX S$300 and imported-service RS S$1,000. Every amount below was calculated independently before reading the return.

| Box | Expected | Observed | Result |
|---|---:|---:|---|
| 1 — Standard-rated supplies | 2,400.00 | 2,400.00 | Pass |
| 2 — Zero-rated supplies | 500.00 | 500.00 | Pass |
| 3 — Exempt supplies | 200.00 | 200.00 | Pass |
| 4 — Total supplies | 3,100.00 | 3,100.00 | Pass |
| 5 — Taxable purchases | 1,300.00 | 1,300.00 | Pass |
| 6 — Output tax | 216.00 | 216.00 | Pass |
| 7 — Input tax claimable | 108.00 | 108.00 | Pass |
| 8 — Net GST | 108.00 | 108.00 | Pass |
| 13 — Revenue | 2,100.00 | 2,100.00 | Pass |
| 14 — Reverse charge | 1,000.00 | 1,000.00 | Pass |

Recovery rate was 90%; apportioned residual input tax was S$81.00, producing the S$27 TX + S$81 residual = S$108 Box 7 result. Filing posted a `GST_APPORTIONMENT` adjustment with `posted:true` and an entry ID/date. No external submission occurred.

### 9.2 Validation, review, filing and supersession

| Probe | Observed result | Verdict |
|---|---|---|
| Review Box 6 = `1e15` | Typed 400 `validation_error`; status stayed `COMPUTED` | Pass |
| Review Box 6 = `1.00001` | Typed 400 `validation_error`; status stayed `COMPUTED` | Pass |
| Plain review then local F5 filing | `REVIEWED` then `FILED` | Pass |
| F5 apportionment adjustment | Posted true with durable entry identity in the filing response | Pass |
| F7 request, compute and local filing | Succeeded; source became `AMENDED` | Pass |
| F7 immediate supersession disclosure | Present with posted reversal entry identity | Pass |
| Same disclosure after fresh GET | Missing | **Fail — M-01** |

The F7 reversal path is therefore live and substantive, but its disclosure persistence is defective. This review did not independently sum the final GL account 1600 after F7; a complete release oracle should assert both net GL equality and durable declaration equality.

### 9.3 InvoiceNow regulatory results

| Live row | Observed | Required interpretation |
|---|---|---|
| `BILL-00002`, imported-service RS | `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED` | Reverse-charge transaction is excluded from InvoiceNow submission |
| `INV-00001`, SR 1,500 + BCRS 10 | Net `1510.0000` | Pass-through deposit must not inflate the submission supply amount |
| All six 2026 rows in small existing registrant | `OVERDUE_NEVER_SUBMITTED` | Applicability/cohort must be evaluated before an overdue state is possible |
| Coverage `?limit=100&offset=0` | Pagination envelope present | Optional pagination works; default remains unbounded |

Current IRAS guidance was independently fetched and confirms: phased 2025-2031 adoption; reverse-charge transactions excluded; issuance/accounting-posting transaction dates; and filing by the earlier of actual filing date and return due date. Local `FILED`, free-text filing references, access-point configuration and `DELIVERED` are not IRAS/myTax/C5 activation or acknowledgement evidence.

## 10. Executed live E2E ledger

| ID | Scenario | Observed outcome |
|---|---|---|
| E-01 | Anonymous `/health/` and `/api/v1/health/` | 200 healthy/connected; detailed counters, corpora false/0, no build SHA, no API HSTS |
| E-02 | Anonymous web login | 200; development/HMR/devtools/React development material; public API in CSP |
| E-03 | Admin and unknown API route | Admin 200; DEBUG 404 with route detail |
| E-04 | CORS allowed and attacker origins | Allowed origin reflected with credentials; attacker received no ACAO/ACAC |
| E-05 | Passwordless begin | 200 but `rpId=localhost` |
| E-06 | Demo login and offline own-token HMAC | HS256, 3,600s, published `runner_default` match |
| E-07 | Two-session refresh/replay/logout | Rotation, lineage kill, sibling survival and targeted logout all correct |
| E-08 | Real browser | Login, dashboard, reload persistence and logout passed |
| E-09 | Synthetic org and six approvals | Org and all six documents created/approved successfully |
| E-10 | Mixed F5 | Every independently expected box matched; 90% recovery and S$81 residual |
| E-11 | Numeric review boundaries | Both typed 400s; no state mutation |
| E-12 | Local F5/F7 lifecycle | Filing/apportionment/supersession succeeded; F7 disclosure lost after reload |
| E-13 | Coverage and root PATCH | RS false overdue, BCRS-inflated amount, cohort false overdue; settings key silently dropped |
| E-14 | Cleanup | Final synthetic org soft-delete 204; browser/API sessions logged out |
| E-15 | Frontend gates | npm audit 0; TypeScript/ESLint/full Vitest/standalone build exited 0 |
| E-16 | Adversarial decimal regression | Failed as intended with `RangeError`, proving L-01; scratch test removed |

### Cleanup and residue statement

Five synthetic organisations were created across iterative development of the scenario and soft-deactivated. The final successful scenario's cleanup returned 204; a repeated delete on the first failed iteration returned the inactive-organisation guard, corroborating the first cleanup. No review-created organisation remained active. The API provides no hard-delete path, so inactive records and their statutory test artifacts remain, which is disclosed rather than described as complete physical deletion. No existing demo organisation, shared MFA configuration or external service was modified.

## 11. Prior-round reconciliation

### 11.1 Root-cause disposition matrix

| Root cause | Current disposition | Evidence / qualification |
|---|---|---|
| Published JWT signing root | **Open — C-01** | Fresh own-token HMAC match |
| Historical PAT/session exposure | **Open — C-02** | Revocation and incident closure unproven |
| Unsafe restore | **Open — C-03** | Current runbook still defective |
| Public development mirror | **Open — H-01** | Fresh live probes |
| Required `tv`/`sid`; boolean `tv` guard | **Closed at source** | Required claims observed live; source guard present |
| Refresh rotation/replay lineage and scoped logout | **Closed / re-verified live** | E-07 |
| TOTP recovery/lock/anti-replay implementation | **Source-strong; public assurance open** | No shared-account enrollment; C-01/H-01 govern |
| Public WebAuthn RP configuration | **Open — H-01** | `localhost` observed |
| F5 apportionment GL counterpart | **Closed / re-verified live** | Posted adjustment observed |
| F7 source-apportionment double posting | **Substantially closed** | F7 reversal posted and source amended; final GL sum not independently queried |
| F7 supersession disclosure persistence | **Open — M-01** | Fresh live reproduction |
| Review override segregation | **Implemented; bounds re-verified** | Numeric bounds live; divergent-tender test not repeated |
| F7/F8 UI flows and F8 SR derivation | **Closed at source/test level** | Full frontend suite passed |
| Zero-basis apportionment warning | **Closed at source** | Tax treatment remains a tax-owner decision, not a silent zero |
| Box magnitude/precision bounds | **Closed / re-verified live** | Both typed refusals, state unchanged |
| Threshold/bank/journal ORM retention mirrors | **Closed at source** | P318 `PROTECT`; dynamic delete not run |
| Payment ORM retention mirror | **Open — H-04** | Still inherited CASCADE |
| Residual org CASCADE inventory | **Open — L-02** | 18 clauses require classification |
| Fresh-boot seed chain | **Closed statically** | 1.2.100–1.2.104 rows present |
| Populated/current/multi-rung upgrade assurance | **Open — M-03** | One old rung only; no PG17 execution here |
| Bank balance, overdue split, cash netting, document/error display | **Closed at source / prior live evidence** | Not all re-executed in this round |
| Coverage optional pagination | **Partially closed** | Envelope works live |
| Coverage default bounded read | **Open — M-05** | No-limit path remains unbounded |
| InvoiceNow transaction date/cohort | **Open — H-02** | False 2026 cohort overdue reproduced |
| InvoiceNow exclusions/BCRS | **Open — H-03** | RS and S$1,510 amount reproduced |
| Provider test race and reported portability items | **Closed to the executed extent** | Full Vitest passed; P318 source patches present |
| Decimal extreme exponent | **Open — L-01** | New regression executed |
| Branch protection / audit governance | **Open — M-04** | Current API `protected:false` |
| Demo hygiene and CSP/observability residue | **Open or not fully re-verified** | Demo state live; Cloudflare beacon not rechecked |
| Local filing versus external statutory receipt | **Boundary remains** | No myTax/IRAS/C5 evidence claimed |

### 11.2 Per-report conclusion

| Prior report | What is genuinely resolved | What remains open |
|---|---|---|
| `2026-12-27_1` | Threshold ORM mirror, provider race, portability items; major F5/apportionment improvements | C-01/C-02/C-03, public mirror, InvoiceNow, Payment residual, parity, governance |
| `2026-12-27_2` | Same core engineering closures; required claims and display family remain closed | Same perimeter blockers; declaration persistence and default coverage bound |
| `2026-12-27_3` | F7 double-post reversal, review segregation, F7/F8 UI, zero-basis warning, fresh seed | C-03 and InvoiceNow remain; M-01 persistence is a new residual; tax-owner zero-basis treatment remains a decision |
| `2026-12-27_4` | ORM parity for three models, boolean `tv`, test fixes, migration dimensions | Payment, public key/mirror, restore, InvoiceNow, branch governance |
| `2026-12-28_1` | Its source observations are confirmed; full frontend suite/build pass | Its M-01, M-02, Payment H-04 and decimal L-01 all reproduced/confirmed; no clearance |
| `2026-12-28_2` | P318/P319 engineering improvements and live GST arithmetic corroborated | Its Critical trio, public mirror, InvoiceNow, parity and branch findings stand |
| `2026-12-28_3` | H-04 three-model closure corroborated; this round adds live F7 execution | Its H-05 was a verification gap, not a proven product bug; GL sum and PG17 still outstanding; core blockers stand |
| `2026-12-26_5` | Required claims, apportionment GL, bank balance, overdue split, cash/display fixes materially closed | Credentials, public mirror, InvoiceNow, restore, default unbounded read and branch governance |
| `2026-12-26_3` | Same functional closures; coverage now has optional pagination | Same perimeter/compliance issues; default read, migration assurance and demo hygiene |

**No requested report is fully cleared.** Equally, their F7, review-segregation, ORM, pagination, display, cash-netting, seed and test findings must not be repeated as if P310-P323 never landed.

## 12. Deployment and configuration review

The documented external topology is a development mirror whose images contain a copied repository, with loopback ports published through Cloudflare Tunnel. The web bundle and CSP read `NEXT_PUBLIC_API_URL`; the session-hint domain enables split-host reload persistence; exact-origin CORS is configured. Those mechanisms behaved as documented for allowed CORS and reloads.

The mirror intentionally has no Celery/beat services, while development runs tasks eagerly. Therefore asynchronous production behavior, retry/timeout behavior and worker-side tenant context are not proven by this public host. The documented dev/demo secrets and the public shared account must never be interpreted as production controls.

The runner itself is detailed and evidence-oriented, but it also publishes the key matched in C-01. Suite counts in `scripts/status_manifest.json` are useful expected values, not independent release evidence. This review's observed frontend gate was a real process exit 0; backend and full Playwright counts remain project-reported here.

## 13. Risk-ordered remediation plan

| Priority | Action | Acceptance evidence |
|---|---|---|
| **P0-1** | Contain hosts; rotate/revoke JWT, Django, AP, MFA, demo and historical credentials; inspect sessions/images/audit trails | Anonymous admin/debug/detail-health closed; all published HMAC candidates fail; old PAT/session credentials fail; signed incident closure |
| **P0-2** | Production deployment and named MFA identities | Production build/settings, Secure/HSTS, correct RP ID/origin, active corpora or accepted deviation, real TOTP + WebAuthn ceremony, immutable build/schema SHA |
| **P0-3** | Replace and rehearse restore | Both originals remain untouched until fresh restores pass catalog, rung, row-checksum, RLS and application tests; reversible cutover and rollback attached |
| **P1-1** | InvoiceNow applicability, transaction dates and exclusions | Every cohort boundary, RS, BCRS, cross-period issuance/posting and unknown-review fixture passes; no 2026 overdue state for the demonstrated cohort; tax-owner signoff |
| **P1-2** | F7 persistence and Payment retention | Fresh GET retains every disclosure lane; ORM and direct-SQL payment-child org deletion both refuse; no regression in F5→F7→F7 GL equality |
| **P1-3** | Complete schema certification | PostgreSQL 17 fresh load, full populated current/multi-rung/interrupted/replay lanes, 11 dimensions plus rung history/data and app-role probes all green |
| **P2-1** | API contract hardening | Root PATCH rejects unknown/settings-only keys; coverage defaults bounded with SQL paging; extreme exponents return inline errors without throw/allocation |
| **P2-2** | Governance and repeatability | Branch protection/CODEOWNERS/required checks; append-only audit closures; per-run identities and two consecutive residue-free E2E runs |
| **P2-3** | Full candidate gate | Backend lint/types/tests/dependency audit, full browser/MFA/GST matrix, external failure injection and immutable logs tied to one artifact |

## 14. Pre-mortem

| Failure mode | Current assessment | Required control |
|---|---|---|
| Repository consumer reuses signing root | Highest immediate risk; own-token match verified | Contain, rotate, revoke and prove old keys fail |
| Historical credential remains valid | Validity and misuse unknown | Revoke, inspect and document; never test against third-party accounts |
| Operator follows restore during incident | Instructions can fail early or drop the test DB before valid rename | Clean-cluster rehearsal only; off-host encrypted backup and rollback |
| InvoiceNow false overdue/submission | Reproduced for cohort, RS and BCRS | Deterministic policy engine plus tax-owner golden fixtures |
| Fresh or old volume appears upgraded | Drill misses current and historical rungs | Full version-derived chain with data/history and app-role checks |
| F7 audit review relies on durable declaration | Immediate response is complete; stored record is not | Persist before return and assert after database refresh |
| Privileged ORM deletion erases payments | Source mismatch verified; dynamic path not run | `PROTECT` mirror and deletion regression |
| Large coverage period exhausts request resources | Default no-limit path builds every row | SQL-level default bound and hard maximum |
| Malformed money input crashes UI | Extreme exponent reproduced | Bounded grammar/expansion and adversarial tests |
| Partial AP/IRAS failure is mistaken for success | Not exercised publicly | Timeout/partial-ack injection; separate local states from external receipts |

## 15. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Repository identity | Full `git clone`, `rev-parse`, branch API | `main` at `ea6b61ba` | **Verified** |
| Recent schema history | `git log`, P318 patch review | Last schema commit `87befb74`; no later schema change | **Verified** |
| Schema identity/static invariants | Hash, line count, seed/FK/function scans | v1.2.104; seed chain corrected; no new static regression found | **Verified statically** |
| Fresh PG17 schema load | Not available | Not run; 48/158 remains project-reported | **Unverifiable here** |
| Populated upgrade | Script source review | Only v1.2.102→1.2.103; no execution | **Verified scope gap; runtime Unverifiable** |
| Public health/web/admin/DEBUG | HTTPS requests | Development posture and detailed exposure observed | **Verified live** |
| Key custody | Fresh login + offline HMAC on own token only | Published `runner_default` matched | **Verified live** |
| Session controls | Two independent sessions | Rotation, replay kill, sibling survival and logout passed | **Verified live** |
| Browser workflow | `agent-browser` real Chromium | Login, reload persistence and logout passed | **Verified live** |
| MFA ceremony | Deliberately not changed on shared account | Status and RP begin checked; full ceremony not run | **Partially Verified / remainder Unverifiable** |
| GST money chain | Six new approved docs and independent arithmetic | All expected boxes matched | **Verified live** |
| F5/F7 filing | Local-only synthetic references | Filing and reversal succeeded; disclosure missing after GET | **Verified live** |
| InvoiceNow | Coverage read + current IRAS sources | Cohort, RS and BCRS defects reproduced | **Verified live/regulatory sources checked** |
| Decimal robustness | Temporary Vitest regression, then removal | `RangeError` reproduced | **Verified** |
| Frontend dependency/types/lint | `npm ci`, `npm audit`, `tsc`, `eslint` | Install clean, 0 vulnerabilities, type/lint exit 0 | **Verified** |
| Full frontend suite/build | `npx vitest run && npm run build:server` | Both exited 0; expected repo corpus is 177 files / 1,451 tests | **Verified process result** |
| Backend suite/lint/types/deps | Python 3.11 and no project environment | Not run; manifest counts not independently certified | **Unverifiable here** |
| Full 86-spec Playwright | Real browser smoke only | Full suite not run | **Unverifiable here** |
| Branch governance | Current GitHub branch API | `protected:false`, no required checks | **Verified live** |
| Regulatory rules | Current IRAS primary pages/guides | Cohorts, exclusions, transaction dates, F5/F7 rules checked | **Verified against sources** |
| Restore consequence | Instruction tracing only | Defect verified; destructive effect reasoned, not executed | **Verified / Reasoned** |

## 16. Primary regulatory references

1. IRAS, **GST InvoiceNow Requirement** — phased cohorts, excluded businesses/transactions, transaction-date and earlier-of-deadline rules:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`
2. IRAS e-Tax Guide, **Adopting GST InvoiceNow Requirement for GST-Registered Businesses**:  
   `https://www.iras.gov.sg/docs/default-source/uploadedfiles/gst/e-tax-guide_gst-invoicenow-requirement.pdf`
3. IRAS, **Completing GST returns (F5/F8)** — Boxes 6/7 cents, other boxes whole dollars, negative amounts and Box 13 revenue:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
4. IRAS, **Correcting Errors Made in GST Return (Filing GST F7)** — revised figures, supersession, 14-day request window and five-year correction horizon:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`
5. IRAS, **Responsibilities of GST-registered businesses** — registration, invoicing and record obligations:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/responsibilities-of-a-gst-registered-business/1`

Regulatory comments are engineering observations, not a legal opinion. Final statutory mappings and edge-case tax treatment require an accountable Singapore GST owner.

## 17. Final decision and handoff

**NO-GO for production or real taxpayer data.** The three Critical trust/recovery incidents, the public development mirror, the InvoiceNow statutory-population defects and the remaining ORM retention mismatch block release.

A **conditional synthetic demonstration** is reasonable only after access containment, credential rotation and explicit non-production labeling. The accounting core has materially improved: the live F5 arithmetic, numeric boundaries, apportionment posting, refresh-lineage controls and browser session behavior all worked. The next report should not reopen those as untouched defects; it should demand durable evidence for the remaining items and execute the PostgreSQL, backend, MFA and full-browser gates on one immutable production candidate.
