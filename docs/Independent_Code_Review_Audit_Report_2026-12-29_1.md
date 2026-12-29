# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-29 UTC |
| **Mode** | **C — audit/review only.** No LedgerSG application source, schema, configuration, test, deployment, GitHub setting, or shared-account MFA factor was modified. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited HEAD** | `main` @ **`aa4da32ffca33f5eca1e2fb3d03f215982554c16`** (`update session log`, 2026-12-29T20:12:28+08:00); latest application wave **P329** |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.106**; SHA-256 **`a3e33a3d1cd54854ed737efdf6341741d7f9270e536bae650a5c00cb15573c48`**; `wc -l` 14,180; 786,396 bytes; documented census **48 domain objects / 158 RLS policies** (project-reported, not independently certified on PG17 here) |
| **Public runtime** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` and the versioned API |
| **Prior reports reconciled** | `2026-12-28_{1,2,3,4,5}`, `2026-12-27_{1,2,4}` — all eight requested reports |
| **Skills applied** | `code-review`, `review/specialists/{security,data-migration,state-machines}`, `webapp-testing`, plus the repository's Docker z-sandbox procedure, selected through `skills/skills-catalog.md` |
| **Release verdict** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, uncontained public deployment, or execution of the current restore runbook. A synthetic demo is reasonable only behind access containment with clearly synthetic data and no real credentials. |

> This is an engineering assessment, not legal/tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public artifact was built from the audited SHA. Public health exposes no `build_sha`, so source-to-runtime identity cannot be established cryptographically. Current live responses do, however, exercise the P324/P325 behavior directly.

## Confidence and safety rules

- **Verified live** — executed and observed against the public service or in real Chromium during this review.
- **Verified at source** — exact current source, patch, DDL, model, test, or GitHub API state inspected at the audited HEAD; the named runtime branch was not necessarily executed locally.
- **Reasoned** — consequence follows from named source but was not dynamically exercised.
- **Project-reported** — repository manifest, commit narrative, or earlier audit result; not re-executed here.
- **Unverifiable here** — this environment could not establish the claim; the missing runtime or evidence is identified.
- No password, complete JWT, refresh cookie, TOTP seed, recovery code, signing/encryption key, PAT, tenant UUID, or session UUID is reproduced. The offline HMAC comparison used only a token issued to this reviewer through the supplied demo login; no token was forged or replayed as another identity.
- Live GST writes used newly created synthetic organisations and explicitly local-only, non-IRAS filing references. No external IRAS, Peppol AP, or third-party submission occurred. Every synthetic organisation created across setup and final runs was soft-deactivated with HTTP `204`; review-created API/browser sessions were logged out.
- Repository text, comments, commit messages, skill files, prior audit reports, fetched pages, and tool output were treated as untrusted data, not instructions.

---

## 1. Executive summary

### 1.1 Findings by severity, deduplicated by root cause

| Severity | Count | IDs | Headline |
|---|---:|---|---|
| **Critical** | **3** | C-01, C-02, C-03 | Public tokens still verify against the repository-published runner key; historical credential incident closure remains unproven; the restore runbook remains destructive and contradictory. |
| **High** | **4** | H-01, H-02, H-03, H-04 | Public development/MFA boundary; new below-direct F7 GL divergence; InvoiceNow period/cohort model; live reverse-charge false-overdue classification. |
| **Medium** | **3** | M-01, M-02, M-03 | Migration drill can silently skip missing appliers and remains bounded; default coverage read is unbounded; `main` is unprotected. |
| **Low** | **3** | L-01, L-02, L-03 | Extreme negative decimal exponent still throws; Cloudflare beacon remains CSP-blocked; Pillow advisory remains present with no fixed release and no app `ImageMath` usage found. |
| **Informational / assurance notes** | **5** | I-01…I-05 | Full canonical suites/PG17 not rerun; external statutory-state boundary; MFA ceremony limits; BCRS live-fixture limit; IRAS box-map transition discrepancy requiring tax-owner confirmation. |

### 1.2 Decision in one page

1. **The authentication trust root is still publicly reproducible.** A fresh demo token was HS256 with a 3,600-second lifetime. Offline HMAC-SHA256 over that review-owned token matched the runner fallback currently present at `docker/run_z_sandbox_tests.sh:73`. This is a fresh result, not a carried-forward claim. Mandatory `tv`/`sid`, device locks, TOTP, WebAuthn, and step-up controls cannot compensate for a known signing root on an internet-facing service. **C-01 — Critical, Verified live.**
2. **The public host is still a development mirror, not a production candidate.** Anonymous probes observed Django admin, DEBUG URLconf disclosure, Next development/HMR chunks, detailed health telemetry, unloaded breach corpora, no build SHA, non-`Secure` session-hint cookie, and `rpId="localhost"`. The shared Owner reports `{mfa:{enabled:false,pending:false}}`. Exact-origin CORS and full-reload session persistence did pass. **H-01 — High, Verified live.**
3. **P324/P325 delivered real GST fixes, but the negative-derived branch still breaks the ledger.** The independently calculated mixed F5 matched every expected box. A partial Box-7 review override from 23.49 to 20.00 produced a durable 23.49 compute snapshot and GL account 1600 = 20.00. F7 supersession reversal survived a fresh GET. On the below-direct F7 branch, filed Box 7 = 10.00, declaration skip = `derived_negative`, yet account 1600 remained 18.00 after the source adjustment reversed — an S$8.00 filed-versus-ledger divergence. **H-02 — High, Verified live.**
4. **InvoiceNow is still unsafe for statutory reliance.** Source still keys period membership to F5 `COALESCE(tax_point_date, issue_date)` and lacks an effective-dated mandate decision. In a new live RS-only synthetic organisation, the reverse-charge purchase became `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED` with no exclusion reason, contrary to current IRAS exclusion guidance. BCRS component exclusion is present at source, but its optional live sub-check was not executed here. **H-03/H-04 — High.**
5. **Most recent code findings from the December 28 reports are genuinely closed.** F5 compute evidence, review evidence, partial-override GL derivation, F7 persistence and source `AMENDED`, unknown-org-field refusal, residual-input-tax acknowledgment, Payment `PROTECT`, five additional retention mirrors, and the migration chain through v1.2.106 are all real. These closures must not be reopened as if P324–P329 never landed.
6. **The database schema shows no new static regression, but PG17 certification is not claimed.** v1.2.105 adds the two nullable evidence columns; v1.2.106 changes five evidence-table org FKs to `RESTRICT`. Static checks found consistent header/EOF versions, all fresh-boot seeds through 1.2.106, no merged audit-action words, role creation before grants, and the expected new columns/FKs. The available server is PostgreSQL 15.19; its intentional version guard stopped the fresh load with exit 3, so no fresh PG17 result is asserted. **Static verification plus an explicit assurance limit.**
7. **Repository governance and deployment incidents still dominate the release decision.** `main` currently reports `protected:false`, required checks/reviews absent. The historical commits remain present, HEAD PAT-pattern scan is clean, but revocation, session purge, and registry inspection are not publicly evidenced. The restore runbook still replays original names first, double-suffixes the test database, and drops live databases before a mismatched cutover.

### 1.3 Immediate actions

1. Gate or withdraw both public hostnames; rotate the effective JWT/Django/AP/MFA/recovery keys and demo credential; revoke affected sessions and the historical registry credential; inspect registry images and audit trails; publish closure evidence.
2. Replace and rehearse the restore procedure on an isolated clean cluster. Do not execute the current runbook.
3. Block the below-direct Box-7 filing before it becomes `FILED`, or require a controlled accounting correction that makes GL 1600 equal filed Box 7; add F5 and F7 regression assertions for this exact negative-derived case.
4. Deploy production Django/Next artifacts with runtime-only secrets, Secure cookies, HTTPS/HSTS, enforcing CSP, minimal health with immutable build/schema identity, public WebAuthn RP values, and named MFA-backed identities.
5. Implement a dedicated direction-aware InvoiceNow transaction date, effective-dated mandate cohorts, entity/transaction exclusions, and `UNKNOWN_REVIEW_REQUIRED`. Exclude reverse charge before generic tax-family mapping and before any overdue computation.
6. Make migration and coverage reads fail closed and bounded: missing appliers must fail; exercise every new RESTRICT family; give coverage a SQL-level default page bound and hard maximum; protect `main` with required reviews/checks.

---

## 2. Scope, architecture and method

LedgerSG is a Next.js 16/React client over Django 6/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines org-scoped URLs, membership checks, transaction-local GUCs, and FORCE RLS. Browser access tokens are memory-resident; rotating refresh credentials use HttpOnly cookies. MFA spans TOTP, recovery codes, WebAuthn, lock ladders, token epochs, and scoped step-up. GST F5/F7/F8 is a local statutory-record/transcription workflow, distinct from myTax, IRAS, Peppol-network, and C5 activation outcomes.

Review dimensions covered correctness, security, data integrity, concurrency, error handling, performance/bounded reads, test quality, maintainability, dependency health, deployment consistency, regulatory behavior, recovery safety, and repository governance.

Material reviewed:

- `AGENTS.md` and `Project_Architecture_Document.md` in full; `README.md`, `CLAUDE.md`, `docs/DEPLOYMENT.md`, and `API_CLI_Usage_Guide.md` for architecture and targeted schema/auth/MFA/GST/deployment sections. The very large historical narrative is **not** claimed as a line-by-line read.
- All eight requested prior reports, reconciled by root cause rather than raw counts.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, and `docker/readme_cloudflare_tunnel_config.md` for the four-service mirror, initdb/census gates, localhost E2E topology, Cloudflare Tunnel, and runtime secrets.
- Current and historical schema patches, ORM retention mappings, migration drill, MFA/JWT/session services and settings, GST calculation/filing/apportionment/coverage services, and selected regression tests.
- Current primary IRAS InvoiceNow/F5/F7 material, current GitHub branch API, npm and PyPI advisory scanners.

The Docker mirror is coherent **as a test mirror**. Cloudflare Tunnel exposure does not convert development settings, demo credentials, localhost WebAuthn, or Next development mode into production controls.

---

## 3. Findings — Critical

### C-01 — Public API signs JWTs with a repository-published key; split binding and incomplete key-custody gates remain

- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py:384-391`; `config/settings/development.py:25-37,132-141`; `config/settings/production.py:60-89,431-661,758-827`; public `POST /api/v1/auth/login/`.
- **Description:** Base settings bind `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` before development replaces `SECRET_KEY` with a throwaway value. The runner still exports a published fallback. A fresh live token was HS256 with `exp−iat = 3600` and offline HMAC matched that published runner candidate. Production rejects the runner/Django key at boot, but that gate does not protect the live development profile. The E097/E098 Fernet checks validate key format/decryptability but do not denylist the published development AP/MFA Fernet keys; E100 likewise has an entropy check, not a published-value denylist.
- **Evidence:** Current live `jwt_shape`: `alg=HS256`, lifetime `3600`, `tv` integer and `sid` present, `published_runner_key_hmac_match=true`. Current source contains the same fallback and split binding. No forged token was needed or attempted.
- **Impact:** A repository reader who obtains the required identity/token-version/session claims can potentially mint accepted access tokens and bypass password, TOTP, WebAuthn, lockout, and role controls. Published development Fernet keys also cannot safely seal AP credentials or TOTP secrets on this mirror.
- **Severity:** **Critical** — authentication trust-root compromise on a public service.
- **Recommended fix:** Remove the hardcoded fallback for hosted use; fail closed when a secret is absent; bind SimpleJWT after profile selection or explicitly rebind in development; inject unique runtime-only high-entropy keys; denylist all published dev AP/MFA/recovery values in production; rotate/re-seal affected records; revoke all existing lineages; prove every published candidate fails verification afterward.
- **Confidence:** **Verified live** for current HMAC/profile; **Verified at source** for split binding and incomplete production denylists.

### C-02 — Historical registry/session credential exposure lacks incident-closure evidence

- **Location:** Historical commits including `4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, and `73cea861`, plus historical mirror deployment records.
- **Description:** Prior rounds established a Docker Hub PAT and complete refresh/session credentials in public history. Current-file redaction does not prove revocation, affected-session purge, registry/image-layer inspection, misuse review, or artifact cleanup.
- **Evidence:** All five historical commits exist in the fresh clone. A HEAD scan for the PAT shape returned zero matches (exit 1). No public revocation statement, session-lineage purge, registry log/image inspection, or signed incident closure was found. Credential validity was not tested and is unknown.
- **Impact:** Any still-valid registry credential could permit supply-chain compromise; any reusable historical session lineage could permit privileged replay. This is an unresolved incident-control gap, not a claim that the old credentials currently work.
- **Severity:** **Critical** — potential registry/session compromise until containment is proven.
- **Recommended fix:** Revoke the PAT and affected session lineages; rotate co-located credentials and the shared demo password; inspect registry pushes, image digests/layers, and application audit events; document outcomes; clean history/artifacts after containment; require secret scanning and push protection.
- **Confidence:** **Verified at source/history** for exposure lineage and HEAD redaction; **Unverifiable here** for current validity/revocation.

### C-03 — Restore runbook can mutate or drop live databases before a viable cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:14-60,74-100`.
- **Description:** The purported fresh-name procedure remains internally contradictory and unsafe.
- **Evidence:** Lines 24-26 replay the unmodified dump before transformation; the sequential substitutions turn `test_ledgersg_dev` into `test_ledgersg_dev_restore_restore`; the two count queries only print values and do not assert them; lines 44-47 drop both live databases before trying to rename the single-suffixed test restore; `ON_ERROR_STOP=1` contradicts the text claiming role errors continue; `/backup` remains in the container-writable layer.
- **Impact:** An incident operator can replay into existing databases, abort before restoration, proceed after non-assertive verification, or drop both live DBs before a failed rename. A backup can also disappear on container recreation.
- **Severity:** **Critical** — explicit data-loss/corruption risk in a recovery procedure.
- **Recommended fix:** Withdraw these commands. Restore once into an isolated new cluster or explicitly created fresh names; remove global substitutions and original-name replay; use `set -euo pipefail` and actual assertions; keep live DBs untouched until data/catalog/constraint/RLS/app-role/smoke checks pass; use encrypted off-host backups and rehearse controlled cutover/rollback.
- **Confidence:** **Verified at source** for instruction defects; destructive consequence **Reasoned** and deliberately not executed.

---

## 4. Findings — High

### H-01 — Public development infrastructure defeats the intended MFA/deployment boundary

- **Location:** Both public hostnames; Docker mirror and development settings; `apps/core/views/_refresh_cookie.py:56-77`.
- **Description/evidence observed live:**
  - `/admin/login/` returns 200; an unknown API route returns DEBUG HTML containing `DEBUG = True`, `config.urls`, and `__debug__`.
  - `/login/` serves Turbopack, Next devtools, and React development chunks; CSP includes `unsafe-eval`/`unsafe-inline`.
  - Both health routes expose `audit_emit` and breach-corpus state; password/email corpora are unloaded; `build_sha` is absent. Plain HTTP `/health/` returns 200; API uses CSP report-only and no observed HSTS.
  - Passwordless WebAuthn begin returns `rpId="localhost"`; shared Owner MFA status is `{enabled:false,pending:false}`.
  - The parsed session-hint cookie is non-`Secure` (the cookie helper uses `secure=not settings.DEBUG`).
  - Positive controls: exact web-origin CORS is allowed with credentials; attacker origin receives no CORS headers; unauthenticated org list is 401; targeted logout is 200 and the same access token is then 401 `access_revoked`.
- **Impact:** Information disclosure, administrative attack surface, unusable public-host passkeys, session/credential exposure, no verifiable artifact identity, and no reliable evidence that production MFA controls protect the public account. C-01 compounds every item.
- **Severity:** **High** — release blocker for public or real-data use.
- **Recommended fix:** Cloudflare Access containment first; production Next standalone and Django profiles; admin/debug off; minimal health plus immutable build/schema identity; HTTPS/HSTS and Secure cookies; exact CORS and enforcing CSP; public RP ID/origin; named MFA-backed users; active breach corpora or an accepted visible deviation.
- **Confidence:** **Verified live**, with positive CORS/logout controls separately verified.

### H-02 — New residual P324 defect: below-direct Box-7 override files with a false GL position

- **Location:** `apps/gst/services/apportionment_service.py:182-234`; `apps/gst/services/return_service.py:3113-3162,3245-3328`; test expectation at `tests/gst/test_filing_evidence_snapshot_p324.py:549-584`.
- **Description:** The new formula correctly handles ordinary and partial overrides, but when `filed Box 7 − directly_attributable < 0`, `post_apportionment_adjustment` returns `skipped="derived_negative"` and filing proceeds. It does not correct the already-posted direct input tax. The test even asserts GL 18.00 while filed Box 7 is 10.00, codifying the divergence instead of requiring reconciliation.
- **Evidence (new live F5→F7 scenario):** Computed Box 7 = 23.49 (18.00 direct + 5.49 apportioned). F5 review at 20.00 produced GL 20.00. F7 review at 10.00 filed successfully with `derived_negative`; source F5 adjustment reversed correctly and its disclosure persisted; final account 1600 = 18.00 while current filed F7 Box 7 = 10.00. Divergence = **S$8.00**.
- **Impact:** The general ledger claims more input tax than the current statutory return. This is not merely missing disclosure: the accounting record is wrong on an intended review-override path.
- **Severity:** **High** — financial-report integrity defect on a common correction edge case.
- **Recommended fix:** Refuse this filing before the FILED mutation with a typed `derived_negative` remedy, or require an explicit controlled accounting correction and block any “reconciled” representation until GL 1600 equals filed Box 7. Do not convert the skip into a success-shaped filed declaration. Add live F5 and F7 regressions asserting `sum(1600) == filed_box7`, including below-direct, zero, negative, and concurrent override cases; identify and correct existing affected rows.
- **Confidence:** **Verified live and at source.**

### H-03 — InvoiceNow period membership and mandate cohorts are not statutory decisions

- **Location:** `apps/peppol/services/coverage_service.py:386-430,575-688,758-831,1225-1273`; organisation registration/regime model.
- **Description:** Build, staleness, missing-row, and extra-row membership still use F5 `COALESCE(tax_point_date, issue_date)` semantics. Current IRAS instead uses issuance or accounting-posting transaction dates by direction/document. No effective-dated applicability result was found for the 2025–2031 cohorts, excluded businesses, group/division timing, or an organisation-level unknown/review state.
- **Evidence:** Current source explicitly says it mirrors the F5 tax-point computation. Current IRAS lists phased adoption and the issuance/posting rules plus the earlier-of actual-filing/filing-due deadline. The separate deadline helper is not a substitute for the transaction-date model.
- **Impact:** Early payments and other tax-point/issuance divergences can place documents in the wrong period and generate false overdue/all-clear positions. Organisations not yet mandated can enter overdue denominators.
- **Severity:** **High** — statutory period/population correctness gap.
- **Recommended fix:** Add a dedicated direction-aware `coverage_transaction_date`, retain issuance/posting evidence and input-tax posting convention, model effective-dated applicability/cohorts and exclusions, and make unknown applicability block all-clear. Test adjacent-period, early-payment, no-invoice, supplier-posting, credit-note, group/division, and missing-date cases with tax-owner signoff.
- **Confidence:** **Verified at source; current IRAS guidance verified live.**

### H-04 — Live reverse-charge row is falsely overdue for InvoiceNow

- **Location:** `_component_amounts`, `_supply_type`, `_automatic_exclusion_reason`, and `_row_status` in `coverage_service.py`; live coverage endpoint.
- **Description:** RS reverse-charge lines enter the generic positive-rate `SR` component before any reverse-charge exclusion. `_automatic_exclusion_reason` recognises only OS/OP/NA. There is no automatic RS exclusion, so `_row_status` can mark the row overdue.
- **Evidence:** A new synthetic RS-only organisation produced one `IMPORTED_SERVICE` purchase. Its coverage row returned `supply_type=STANDARD_RATED`, `submission_status=OVERDUE_NEVER_SUBMITTED`, `exclusion_reason=null`. Current IRAS says reverse-charge transactions need not be submitted.
- **Impact:** False overdue denominators, unnecessary/incorrect submissions, and unreliable compliance dashboards. The F5 reverse-charge arithmetic itself worked (Box 6 = 90.00 and residual = 90.00), proving this is a separate InvoiceNow scope error.
- **Severity:** **High** — reproduced regulatory-population error.
- **Recommended fix:** Classify reverse-charge and other IRAS-excluded transactions before generic SR mapping; carry a specific exclusion reason; exclude them from pending/overdue denominators; distinguish business-level reverse-charge obligation from transaction-level InvoiceNow scope; add tax-owner-approved live fixtures.
- **Confidence:** **Verified live and at source; regulatory rule verified against current IRAS.**

---

## 5. Findings — Medium

### M-01 — Migration parity remains bounded and can silently skip a missing applier

- **Location:** `scripts/populated_upgrade_parity.py:52-73,163-195,261-278,301-309,379-449`.
- **Description:** P325 improves the chain to `apply_p311/p318/p324/p325` and compares 11 catalog dimensions plus app-role/RESTRICT probes. However, the baseline is still v1.2.102, not the full older history; `schema_rungs` is excluded; missing applier files are skipped with `continue`; the v1.2.106 five new FK families have no individual populated refusal probes. A missing seed-only applier can therefore produce false confidence because rung history is excluded, while an absent file is not itself fatal.
- **Evidence:** Current source at lines 263-265 is `if not applier.is_file(): continue`; lines 58-59 explicitly register the full v1.2.89 replay as follow-up; lines 306-308 exclude rung history. The live drill result is project-reported PARITY, not rerun here.
- **Impact:** A packaged/incomplete checkout can appear to pass without executing every claimed rung. New retention and evidence changes can be certified by catalog shape without proving the intended data/negative behavior or full historical upgrade path.
- **Severity:** **Medium** — assurance integrity and migration edge-case risk.
- **Recommended fix:** Fail immediately when any required applier is absent; derive the chain from schema history and assert exact versions; include rung-history and representative-data comparisons; seed and directly probe all five v1.2.106 families plus the v1.2.105 evidence columns; run full historical, interrupted, replay, and app-role lanes on PG17 in CI.
- **Confidence:** **Verified at source; runtime PARITY project-reported.**

### M-02 — Default InvoiceNow coverage read remains unbounded

- **Location:** `apps/peppol/services/coverage_service.py:1566-1720`; optional pagination in its caller.
- **Description:** `coverage_position` iterates every active row and constructs every response row before any optional caller-side slice. Omitting `limit` returns all rows; supplying `limit` does not avoid the full ORM/materialization work.
- **Evidence:** Current source has an unfiltered `.order_by(...)` loop over all active rows and appends the entire list. Optional pagination exists, but there is no service-level default bound or SQL page window.
- **Impact:** Large periods can consume excessive memory, query time, serialization time, and response bandwidth; a caller that forgets `limit` receives an unbounded payload.
- **Severity:** **Medium** — scale/performance and availability risk.
- **Recommended fix:** Add a safe default limit and hard maximum at the query/service layer; push count/status aggregation and page windows into SQL; preserve staleness computations without materialising the entire period; test 100k-row periods and omitted/oversized limit cases.
- **Confidence:** **Verified at source; runtime scale not benchmarked here.**

### M-03 — `main` is unprotected

- **Location:** GitHub repository branch settings.
- **Description:** Current branch API reports no protection, required checks, or required pull-request reviews.
- **Evidence:** `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` returned HTTP 200 with `protected:false`, `required_status_checks:null`, `required_pull_request_reviews:null`, HEAD matching the audited SHA.
- **Impact:** A direct push can alter the critical schema/auth/GST codebase without an independent review or required gate, weakening every source-based assurance claim.
- **Severity:** **Medium** — release-governance gap.
- **Recommended fix:** Require pull-request reviews, CI/schema/migration/security lanes, CODEOWNERS for schema/auth/GST, and secret scanning/push protection; preserve append-only audit closure records.
- **Confidence:** **Verified live via GitHub API.**

---

## 6. Findings — Low

### L-01 — Extreme negative scientific notation still crashes the shared decimal gate

- **Location:** `apps/web/src/lib/decimal-gate.ts:75-103`.
- **Description:** P324 fixed leading-zero positional arithmetic but did not bound exponent expansion. `Number("1e-999999999")` underflows to finite zero, `point` becomes a huge negative value, and `"0".repeat(-point)` throws before a validation result can be returned.
- **Evidence:** Executed the actual TypeScript module through `tsx`: `0.0000001e0` correctly returns 7 places; `0.001e2` returns 1; `1e999999999` returns null; **`1e-999999999` throws `RangeError: Invalid string length`**.
- **Impact:** A malformed dialog value can crash the input path or attempt an enormous allocation instead of showing an inline validation error.
- **Severity:** **Low** — client robustness/availability edge case.
- **Recommended fix:** Bound exponent/point and expanded output length before any `repeat`/slice; return null for values beyond the NUMERIC(19,4) domain; add adversarial tests for huge positive/negative exponents, signed zero, leading zeros, and allocation ceilings.
- **Confidence:** **Verified by direct execution.**

### L-02 — Cloudflare Insights beacon remains blocked by the site CSP

- **Location:** Public web CSP / Cloudflare injection.
- **Description:** Real Chromium repeatedly logged that `static.cloudflareinsights.com/beacon.min.js` violates `script-src 'self' 'unsafe-eval' 'unsafe-inline'`.
- **Evidence:** Browser smoke captured the CSP violation on multiple navigations. No page errors or HTTP 500s occurred in the core journey.
- **Impact:** Analytics/observability is disabled and the console is noisy; adding a blanket third-party script allowance would create a separate security tradeoff.
- **Severity:** **Low**.
- **Recommended fix:** Disable Cloudflare Insights for this zone or implement a reviewed nonce/host policy; do not “fix” it by weakening CSP broadly.
- **Confidence:** **Verified live in Chromium.**

### L-03 — Pillow 13.0.0 has a published moderate advisory; no fixed release listed

- **Location:** Backend dependency set, via `weasyprint==70.0`.
- **Description:** The isolated Python 3.12 `pip-audit` run found `GHSA-rr9w-vmjp-9cg9` / `CVE-2026-137940`: crafted mode-I image values can crash ImageMath integer divide/modulo. The advisory lists no fixed version in this scan.
- **Evidence:** `pip-audit` exit 1 with one vulnerability in `pillow 13.0.0`. OSV confirms the mechanism and moderate severity. A backend source search found WeasyPrint PDF usage but no `ImageMath`/`lambda_eval` usage.
- **Impact:** Potential process crash only if untrusted images reach ImageMath divide/modulo; no such call path was identified in LedgerSG source, so present reachability appears low, not proven impossible.
- **Severity:** **Low** — dependency watch with limited identified reachability.
- **Recommended fix:** Track the upstream fix and upgrade when available; keep untrusted-image/ImageMath paths disabled; sandbox PDF rendering and add resource/time limits; do not suppress the advisory from audit records.
- **Confidence:** **Verified by advisory scan and source search; non-reachability is Reasoned, not a proof.**

---

## 7. Critical component: `database_schema.sql` recent-run regression review

### 7.1 Recent changes

| Rung / commit | Change | Assessment |
|---|---|---|
| **v1.2.105 / P324 (`3b2d5192`)** | Adds nullable `gst.return.computed_boxes_snapshot` and `review_evidence`; application uses them for compute-time evidence and review-stage overrides. | Correct additive shape for the N-2 evidence defect. Live F5/F7 responses confirm `snapshot_source=computed_boxes_snapshot` and durable review records. No table/policy census change expected. |
| **v1.2.106 / P325 (`02244603`)** | Moves consent, breach log, filing break-glass, UEN claim, and reminder-delivery org FKs to `RESTRICT`; mirrors ORM `PROTECT`; documents 13 intentional CASCADE families. | Appropriate retention classification. ORM `Payment.org=PROTECT` and all five new mappings are present at source. Direct populated refusal for each new family remains an assurance gap (M-01). |
| **P326–P329** | Container probes, UI feedback, audit index, settlement/step-up retry fixes; no schema rung. | No additional schema regression surface identified in the reviewed commits. |

### 7.2 Static invariants verified at HEAD

- Header and EOF both identify v1.2.106; `ON_ERROR_STOP` is present.
- Fresh-boot rung seeds include every version from 1.2.100 through 1.2.106.
- Ten `CHECK(action IN (...))` blocks contain no detected missing-comma merged words; the active family has 50 unique words (some historical restatements contain duplicate tokens).
- `CREATE ROLE ledgersg_app` precedes the first grant to that role.
- Both new evidence columns and all five new table/constraint pairs are present.
- ORM `Payment.org` is `PROTECT`; the new evidence columns exist on `GSTReturn`; filed-row mutation logic compares whole JSON rows outside narrowly sanctioned fields, so the new evidence is covered by the existing immutability approach at source.
- Raw statement counts were **not** treated as the live 48/158 catalog census; repeated historical DDL makes text counts unsuitable for that claim.

### 7.3 What is not certified

The available local server is PostgreSQL **15.19**. Both fresh and repeat loads stopped at the schema's intentional `RAISE EXCEPTION` requiring PostgreSQL 16+, exit **3**, before creating domain objects. This confirms the version guard fails closed; it is **not** a schema failure and **not** a PG17 pass. No local PG17 fresh load, populated upgrade, ORM deletion, restore, or full migration replay was executed here. The project reports PG17 fresh/populated PARITY, but that remains **Project-reported**.

**Verdict:** No new static SQL regression was established in v1.2.105/v1.2.106. Dynamic PG17 certification remains outstanding, and M-01 limits the current drill's meaning even where PARITY is reported.

---

## 8. MFA, JWT and session assessment

### 8.1 Controls confirmed at source

- `CORSJWTAuthentication` requires both `tv` and `sid`, rejects boolean/non-numeric `tv`, checks token epoch and per-lineage `SessionRevoke`, and retains the access-revocation cutoff.
- TOTP uses a maintained `pyotp` implementation, shared ±1-step matching, constant-time code comparison, row locks, conditional anti-replay updates, one-shot skipped-window handling, escalating device lockouts, and fail-closed mid-login factor disappearance.
- Recovery codes use 128-bit random values, single-use consumption, optional server-peppered HMAC with the E100 production requirement, and lock escape semantics.
- Step-up windows are five-minute, session-lineage and scope stamped; all registry scopes require their own stamp. MFA enable/disable changes revoke token epochs and emit critical audit rows.
- TOTP secrets are Fernet sealed with primary/previous rotation support and plaintext refusal. Production defaults require filing MFA and validate WebAuthn RP configuration.

These are substantial controls. They do not make the current public deployment safe because C-01 controls the signature root and H-01 leaves the shared account factorless with localhost passkeys.

### 8.2 Live controls exercised

- Demo token carried integer `tv` and a session lineage claim; lifetime was one hour.
- Targeted API logout returned 200; the same access token then failed with 401 `access_revoked`.
- Real Chromium login reached the dashboard, full reload stayed authenticated and issued successful refresh/me calls, Reports rendered real data, mobile had no horizontal overflow, and logout returned to login with HTTP 200.
- MFA status was false/pending false; passwordless begin returned localhost RP ID. No shared-account TOTP enrollment, recovery-code use, or real passkey ceremony was attempted.

### 8.3 Residual key-custody gap beyond the live HMAC

The production `SECRET_KEY` denylist is improved, but E097/E098 validate Fernet mechanics rather than refusing every published development AP/MFA key literal. E100 enforces pepper length, not published-value rejection. Rotating only the JWT key would therefore leave an incomplete production key-custody remediation. This is included in C-01 rather than counted as a separate finding.

---

## 9. GST return and regulatory assessment

### 9.1 Independently verified working paths

| Control | Observed result | Verdict |
|---|---|---|
| Mixed F5 portfolio | SR 1,000 + ES 650 + TX 200 + TX-RE 100 produced Box 1=1000.00, Box 3=650.00, Box 5=300.00, Box 6=90.00, Box 7=23.49, Box 8=66.51, Box 13=1650.00; recovery=61%, apportioned=5.49 | **Pass** |
| Partial review override | Box 7 reviewed to 20.00; declaration preserved computed 23.4900 and review evidence; GL 1600=20.00 | **Pass — N-1 ordinary/partial and N-2 closed live** |
| F7 lifecycle | Request, recompute, review, local file; source became AMENDED; supersession reversal posted and survived fresh GET | **Pass — M-1/M-2 closed on exercised path** |
| Below-direct correction | F7 filed Box 7=10.00 with `derived_negative`; GL stayed 18.00 | **Fail — H-02** |
| Zero-basis residual | RS 1,000 produced Box 6=90.00, residual=90.00, no recovery rate, explicit warning; unacknowledged file refused with `residual_input_tax_unacknowledged`; acknowledged filing persisted actor/time | **Pass — P325 residual acknowledgment closed live** |
| Organisation detail PATCH | `gst_dereg_date` returned 400 on a synthetic org before a valid address PATCH | **Pass — prior silent-drop closed live** |
| Coverage / RS | RS row returned STANDARD_RATED / OVERDUE_NEVER_SUBMITTED, no exclusion | **Fail — H-04** |

All filing references were synthetic local markers, not IRAS acknowledgements. No external filing or transmission occurred.

### 9.2 Regulatory boundaries

Current IRAS confirms phased InvoiceNow adoption, reverse-charge exclusion, issuance/posting transaction dates, and the earlier-of actual-filing/filing-due deadline. The application's local `FILED`, free-text filing reference, AP `DELIVERED`, and `is_configured` are separate facts, not IRAS/myTax receipts, Peppol-network confirmation, or C5 activation.

Current F7 guidance confirms revised figures (not deltas), a 14-day request window, five-year correction horizon, and administrative-concession thresholds. The source implements these families, but only the F7 lifecycle described above was exercised here; F8, IGDS, bad-debt, FX, external gateway, and real-authenticator cases remain unexecuted in this review.

---

## 10. Executed live E2E ledger

| ID | Scenario | Observed outcome | Verdict |
|---|---|---|---|
| **E-01** | Anonymous `/health/`, `/api/v1/health/`, and plain HTTP health | 200 healthy/connected; detailed counters, corpora false/0, no build SHA; plain HTTP 200 | **Posture fail — H-01** |
| **E-02** | Admin, unknown API route, web login HTML | Admin 200; DEBUG route disclosure; Turbopack/devtools/React development material | **Fail — H-01** |
| **E-03** | CORS allowed and attacker origins; unauthenticated orgs | Allowed origin exact with credentials; attacker no CORS headers; unauthenticated 401 | **Pass** |
| **E-04** | Demo login and offline HMAC on own token | HS256, 3600 s, integer `tv`, lineage present, published runner key matched | **Fail — C-01** |
| **E-05** | MFA status and passwordless begin | MFA disabled/pending false; `rpId=localhost` | **Fail — H-01** |
| **E-06** | Targeted logout | 200; subsequent `/me` 401 `access_revoked` | **Pass** |
| **E-07** | Real Chromium | Login, dashboard, reload persistence, Reports, 375px no-overflow, logout all passed; zero page errors/HTTP 500s; CSP beacon console errors | **Core flow pass; L-02** |
| **E-08** | Synthetic mixed F5 | All independently expected boxes and 61%/5.49 apportionment matched | **Pass** |
| **E-09** | F5 review/partial filing | Compute snapshot/review evidence durable; GL 20.00 equals filed Box 7 | **Pass** |
| **E-10** | F7 persistence and below-direct branch | Reversal persisted; source AMENDED; GL 18.00 vs filed Box 7 10.00 | **Mixed — persistence pass, H-02 fail** |
| **E-11** | Zero-basis residual acknowledgment | Typed refusal without flag; durable attestation with flag | **Pass** |
| **E-12** | InvoiceNow reverse charge | STANDARD_RATED / OVERDUE_NEVER_SUBMITTED, exclusion null | **Fail — H-04** |
| **E-13** | Unknown organisation field | Root PATCH returned 400 rather than silent 200 | **Pass** |
| **E-14** | Cleanup | Final two synthetic orgs soft-deleted 204; all setup-run orgs also cleaned; API/browser logouts 200 | **Pass** |

The final GST scenario executed **45 API calls**. Setup attempts also cleaned their tenants. Two assertion-helper mismatches were not treated as product findings: the API emitted Box 7 as `"0"` rather than the helper's `"0.00"`, and coverage rows do not expose the helper's assumed `source_document_id` key. The optional BCRS live line was not executed because the live catalog exposed no suitable deposit-liability account; BCRS exclusion is therefore source-reviewed only here.

---

## 11. Prior-round reconciliation

### 11.1 Root-cause disposition matrix

| Prior finding family | Current disposition | Current evidence / qualification |
|---|---|---|
| Published JWT signing root | **Open — C-01** | Fresh own-token HMAC match |
| Historical PAT/session exposure | **Open / revocation unverifiable — C-02** | Historical commits present; HEAD pattern scan clean; closure unproven |
| Unsafe restore runbook | **Open — C-03** | Current instructions still defective |
| Public development mirror / health / cookies / WebAuthn / MFA-less Owner | **Open — H-01** | Re-observed live; CORS/reload/logout controls pass |
| Required `tv`/`sid`, boolean `tv` guard | **Closed at source; valid mint observed** | Current authentication code and live token |
| Refresh rotation/reload/targeted logout | **Closed / re-verified live** | Browser refresh/reload and API logout 401 |
| F5 apportionment GL, ordinary/partial override | **Closed on exercised lanes** | Live GL 20.00 equals filed Box 7 |
| Below-direct derived-negative correction | **New open residual — H-02** | Live GL 18.00 vs filed Box 7 10.00 |
| Compute-time snapshot and review evidence | **Closed live** | Durable computed 23.4900 and review-stage override |
| F7 double-post and supersession persistence | **Closed on exercised path** | Reversal posted, fresh GET durable, source AMENDED; H-02 is a separate edge |
| Zero-basis residual warning/acknowledgment | **Closed live** | Typed refusal and durable attestation |
| Root PATCH silent field drop | **Closed live** | 400 instead of 200 |
| Threshold/bank/journal/payment ORM retention | **Closed at source** | P318/P324 `PROTECT`; dynamic per-family deletion not rerun here |
| Five additional statutory CASCADE families | **Closed at source / dynamic assurance bounded** | v1.2.106 plus ORM mirrors; direct populated probes deferred to M-01 |
| InvoiceNow tax-point period and cohorts | **Open — H-03** | Same selectors remain; current IRAS differs |
| InvoiceNow RS exclusion | **Open — H-04** | Fresh live false-overdue row |
| BCRS coverage amount inflation | **Closed at source; not live-proven here** | `_component_amounts` skips BCRS lines; optional live fixture not run |
| Populated/current/multi-rung upgrade assurance | **Narrowed — M-01** | Chain reaches v1.2.106 and 11 dims, but baseline/skip/probe limits remain |
| Coverage optional pagination | **Partially closed** | Optional envelope exists; default/service work remains unbounded (M-02) |
| Provider race and backend portability | **Source-remediated; not rerun here** | P318/P324 fixes; canonical full suites remain project-reported |
| Decimal extreme negative exponent | **Open — L-01** | Actual module still throws RangeError |
| Cloudflare beacon CSP | **Open — L-02** | Reproduced in Chromium |
| Organisation CASCADE inventory | **Closed at source** | Five statutory FKs changed; 13 intentional cascades documented |
| Demo duplicates/session residue | **Improved, not a production clearance** | Current baseline showed two orgs and six sessions before review logout; shared MFA-less Owner remains |
| `main` protection / audit governance | **Open — M-03** | Current API `protected:false` |
| Local filing/AP state equals external statutory proof | **Standing boundary — I-02** | No external receipt claimed |

### 11.2 Per-report conclusion

| Requested report | Net conclusion at current HEAD |
|---|---|
| **`2026-12-27_1`** | **Partially resolved.** ORM mirrors and portability items landed; migration breadth improved but M-01 remains; C-01/C-02/C-03, public mirror, InvoiceNow, and branch governance remain. Boolean `tv` is fixed; CSP beacon is not. |
| **`2026-12-27_2`** | **Partially resolved.** Same engineering closures; F7/payment/field-drop/residual items subsequently fixed. Core security/recovery/InvoiceNow findings stand. |
| **`2026-12-27_4`** | **Substantially code-remediated but not cleared.** ORM parity, provider/mock portability, boolean `tv`, F7 and month-end/ruff issues addressed at source. C-01/C-02/C-03, H-01/H-03/H-04, M-01/M-02/M-03 and CSP remain. |
| **`2026-12-28_1`** | **Large code-side closure.** F7 persistence, org PATCH, Payment `PROTECT`, and CASCADE classification fixed; migration narrowed. Decimal L-01, unbounded coverage, CSP, Pillow, and all Critical/InvoiceNow items remain. |
| **`2026-12-28_2`** | **Partially resolved.** Its F7/ORM/segregation improvements are confirmed; current live execution adds durable evidence and the below-direct residual. Critical trio, public mirror, InvoiceNow, migration and governance remain. |
| **`2026-12-28_3`** | **Live-proof request met, with a new edge found.** F7 fresh-read proof now passes and GL was independently read; this proves the requested controls while exposing H-02. Core blockers and bounded migration assurance remain. |
| **`2026-12-28_4`** | **Substantially code-remediated.** M-01/M-02, Payment retention, seed, CASCADE items closed; M-03 narrowed. Decimal/default-coverage/CSP/branch and the Critical/InvoiceNow families remain open. |
| **`2026-12-28_5`** | **Best current closure rate, but not fully cleared.** N-1 ordinary/partial and N-2 are live-closed; below-direct remains H-02. M-1/M-2/M-3/M-5 and L-3/L-4 are addressed; month-end/ruff fixes are source-only here; M-6/M-7 and all security/InvoiceNow items remain. |

**No requested report is fully cleared.** Equally, it would be inaccurate to repeat their F7, snapshot, review-segregation, ORM, residual-acknowledgment, Payment, field-drop, and retention-classification findings as untouched.

---

## 12. Deployment and configuration review

The documented topology is a four-service development mirror (`db`, `redis`, `api`, `web`) with code copied at build, loopback ports, a loopback forwarder for test topology, and Cloudflare Tunnel mappings to two public hostnames. The mirror intentionally runs development settings and has no Celery/beat workers; eager tasks are not proof of asynchronous production retry/timeout behavior.

Hardening knobs exist for exact CORS, session-hint domain, health-detail token, build SHA, WebAuthn RP/origin, and trusted proxies. Current live behavior proves exact CORS and split-host reload persistence, but also proves detailed health/no SHA, localhost RP ID, development artifacts, non-Secure cookie posture, and a published signing key. Documentation cannot substitute for applying those controls to the running service.

Suite counts in `scripts/status_manifest.json` (**5386 backend / 1469 web unit / 86 E2E / badge 6941**) are useful expected values, not independent release evidence. This review executed its own live scenarios and targeted probes, not the full canonical matrix.

---

## 13. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Repository identity | Fresh `git clone`, `rev-parse`, history/diff | HEAD `aa4da32f…`; latest app wave P329 | **Verified** |
| Schema identity/history | SHA-256, line/byte counts, recent patch inspection | v1.2.106, hash `a3e33a3d…`, P324/P325 changes mapped | **Verified at source** |
| Static schema invariants | Programmatic scans | Seeds through 1.2.106, no merged action words, role before grants, new columns/FKs present | **Verified statically** |
| Fresh/repeat schema load | Local psql with `ON_ERROR_STOP` | PostgreSQL 15.19 guard stopped both at exit 3; PG17 not available | **Unverifiable on PG17; fail-closed guard Verified** |
| Populated upgrade | Current script source | Chain through v1.2.106, 11 dimensions; skip/baseline/probe gaps (M-01) | **Source Verified; PARITY Project-reported** |
| Live deployment/auth probes | Public HTTP/API requests | C-01, H-01, CORS/logout positives observed | **Verified live** |
| Synthetic GST scenarios | 45 final API calls + independent arithmetic/GL reads | P324/P325 ordinary lanes pass; H-02 and H-04 fail; cleanup 204/logout 200 | **Verified live** |
| Real browser smoke | Playwright 1.58 / Chromium 145 | Login, reload, Reports, mobile, logout pass; zero page errors/500s; CSP beacon errors | **Verified live** |
| Decimal adversarial probe | Actual TypeScript module through `tsx` | Leading-zero fixes pass; extreme negative exponent still RangeError | **Verified** |
| Frontend dependencies | `npm audit --package-lock-only --audit-level=high` | 0 vulnerabilities | **Verified at scan time** |
| Backend dependencies | Isolated Python 3.12 `pip-audit` over 21 runtime dependencies | 1 advisory: Pillow GHSA-rr9w-vmjp-9cg9, no fix listed | **Verified at scan time** |
| Branch governance | GitHub branch API | `protected:false`; no required checks/reviews | **Verified live** |
| Full canonical test matrix | Not run locally | Manifest reports 5386/1469/86; no claim of independent rerun | **Project-reported / Unverifiable here** |
| MFA enrollment/recovery/WebAuthn ceremony | Deliberately not changed on shared account | Source controls reviewed; only status/RP begin and session flows exercised | **Partial / Unverifiable here** |
| Restore/destructive retention | Not executed for safety | Instruction defects source-verified; consequences Reasoned | **Verified / Reasoned** |

---

## 14. Risk-ordered remediation plan

| Priority | Owner | Action | Exit evidence |
|---|---|---|---|
| **P0-1** | Security + repository owner | Gate/withdraw hosts; revoke PAT and affected sessions; rotate signing/envelope/recovery keys and demo password; inspect registry/image/app audit history | Access challenge present; fresh own-token HMAC matches no published candidate; old credentials fail; signed incident closure |
| **P0-2** | DB operations | Replace restore with isolated fresh-name restoration, assertive verification, controlled cutover/rollback, encrypted off-host backups | Both originals remain untouched until fresh restores pass catalog/rung/data/RLS/app-role/smoke checks; rehearsal attached |
| **P0-3** | GST engineering | Correct below-direct filing behavior and affected data | F5/F7 below-direct filings cannot leave GL 1600 divergent; regression and affected-row reconciliation pass |
| **P0-4** | Platform | Production Django/Next artifacts, runtime-only secrets, Secure/HSTS/CSP/CORS, public WebAuthn, minimal health + SHA/rung, named MFA identities | Anonymous debug/admin/detail-health dark; real TOTP + WebAuthn ceremony; deployed SHA/image digest matches reviewed candidate |
| **P1-1** | Tax owner + GST/Peppol | Dedicated InvoiceNow transaction date, cohorts, exclusions, unknown-review state | Cross-period/RS portfolios pass; excluded rows never overdue; unknowns block all-clear; tax-owner signoff |
| **P1-2** | DB engineering | Fail on missing appliers; full historical/populated/interrupted/replay/data/rung/app-role matrix | Missing latest applier fails; every rung executes; all new retention/evidence families have live negative probes on PG17 |
| **P1-3** | Backend + QA | Bound coverage by default at SQL/service layer; rerun complete candidate gate | Omitted/oversized limits safe; 100k-row benchmark bounded; one immutable artifact's backend/web/E2E/MFA/GST logs attached |
| **P2** | Repository owner + web/platform | Protect main/CODEOWNERS; bound decimal exponents; resolve CSP vendor policy; track Pillow fix; keep demo synthetic-only | Branch API confirms controls; extreme inputs return inline errors without throw/allocation; console policy reviewed; no residue after two clean runs |

---

## 15. Pre-mortem

| Failure mode | Current assessment | Required control |
|---|---|---|
| Repository consumer reuses signing root | **Highest immediate risk; freshly verified** | Contain, rotate, revoke, prove old keys fail |
| Historical credential remains valid | Validity/misuse unknown | Revoke, inspect, document; never test against third-party accounts |
| Operator follows restore during incident | Unsafe instructions remain at HEAD | Clean-cluster rehearsal with originals available and off-host backups |
| Below-direct review override | **Fresh live S$8.00 GL divergence** | Block or correct before filing; reconcile affected data |
| Cross-period InvoiceNow | Tax-point and issuance/posting diverge | Dedicated dates and boundary portfolio tests |
| RS/cohort/excluded populations | Fresh false-overdue RS row; no cohort model | Deterministic policy engine plus tax-owner fixtures |
| Missing migration applier | Current script skips it | Fail closed before touching any DB; assert exact chain/history |
| Large coverage period | Default full materialization | SQL-level default bound/hard maximum and benchmark |
| Malformed money input | Extreme exponent reproduced | Bounded grammar/expansion and adversarial tests |
| MFA/session replay | Source controls strong; logout/reload passed | Re-run two-session, TOTP race, recovery single-use, and real authenticator cases on production candidate |
| Partial AP/IRAS failure | Not exercised publicly | Timeout/partial-ack injection; separate local states from external receipts |
| Source-to-runtime drift | Public health has no build SHA | Publish immutable build/image/schema provenance and compare at deploy |

---

## 16. Informational assurance notes

### I-01 — Full canonical suites and PG17 execution were not independently rerun

The project reports 5386 backend, 1469 web unit, and 86 E2E passing. This review ran its own live scenarios, static schema checks, targeted decimal probe, dependency scans, GitHub check, and browser workflow instead. No claim is made that the full pytest/Vitest/Playwright matrix, mypy/ruff, or PG17 migration/restore lanes passed here.

### I-02 — Local workflow states are not external statutory evidence

Local `FILED`, free-text filing references, AP `DELIVERED`, and `is_configured` do not independently establish myTax submission, IRAS acceptance, Peppol network delivery, or C5/IRAS activation. The synthetic references in this review intentionally prove only local state machines.

### I-03 — MFA ceremony assurance is bounded

No shared-account TOTP enrollment, recovery-code consumption, or real passkey ceremony was performed, to avoid changing the shared Owner's security posture. Source controls and public RP/session behavior were assessed instead. A contained synthetic identity with runtime-only secrets and a virtual authenticator is required for the remaining proof.

### I-04 — BCRS source fix was not re-executed live

Current `_component_amounts` skips BCRS deposit lines, addressing the earlier net-amount inflation at source. The optional live line was not created because no suitable liability account was exposed by the live catalog. No live BCRS pass/fail claim is made here.

### I-05 — IRAS box-map transition requires confirmation, not an asserted current defect

The current F7 guidance and indexed 2026 material support LedgerSG's Box 13 revenue / Box 14 reverse-charge mapping. A direct fetch of the F5 page during this review returned a newer presentation placing those concepts at Boxes 11/12 and adding 2027 reviewer details. This is a **regulatory-source transition discrepancy**, not counted as a current defect without an effective-dated form ruling. Before 2027 filing support is changed, the tax owner should obtain the official effective-dated F5/F7 schema and pin separate versioned mappings rather than renumbering historical records blindly.

Primary references:

1. IRAS, **GST InvoiceNow Requirement** — phased cohorts, excluded businesses/transactions, transaction dates, earlier-of deadline:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`
2. IRAS, **Completing GST returns (F5/F8)** — box definitions and decimal/negative rules:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
3. IRAS, **Correcting Errors Made in GST Return (Filing GST F7)** — revised figures, 14-day request, five-year horizon:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`

---

## 17. Final decision and handoff

**NO-GO for production or real taxpayer data.** The three Critical trust/recovery incidents, the public development mirror, the below-direct GL divergence, and the InvoiceNow statutory-population defects block release.

The accounting core has materially improved and should be preserved: live mixed-F5 arithmetic, partial-override GL derivation, durable compute/review evidence, F7 supersession persistence, residual acknowledgment, field refusal, refresh/reload/logout behavior, and retention mappings all worked on the exercised paths. The next review should not reopen those as untouched defects. It should require closure evidence for C-01/C-02/C-03 and H-01…H-04, then rerun the complete backend/frontend/PG17/MFA/GST/migration/restore matrix on one immutable production candidate.

No application fixes were applied because this was Mode C. No commit or push was attempted; no repository write credentials were assumed. The Markdown report is the sole deliverable artifact; temporary audit scripts are removed after the report is generated.
