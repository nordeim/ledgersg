# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-30 (Asia/Singapore); execution began 2026-12-29 UTC |
| **Operating mode** | **Mode C — Audit / Review only.** No LedgerSG application source, schema, configuration, test, deployment, or GitHub setting was modified. This Markdown report is the sole deliverable. Temporary audit harnesses were removed. |
| **Repository and audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`0c2fe2556e508cd975cf72fc82ab52b2504501c0`** (`independent audit reports`). The two commits after P329 added reports only; no application code or schema changed. |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.106** · 14,180 lines · 786,396 bytes · SHA-256 **`a3e33a3d1cd54854ed737efdf6341741d7f9270e536bae650a5c00cb15573c48`** |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` and the versioned API |
| **Requested prior reports** | `2026-12-28_{1,2,3,4,5}` and `2026-12-29_{1,2,3}` — all eight reconciled by root cause |
| **Skills applied** | `code-review-and-audit`, `security-and-hardening`, `verification-and-review-protocol`, `webapp-testing`, `agent-browser` methodology, plus the repository's Docker z-sandbox procedure. `agent-browser` was not installed, so real Playwright Chromium was used instead. |
| **Release verdict** | **NO-GO** for production, real taxpayer/customer data or credentials, statutory books, production GST/InvoiceNow reliance, uncontained public deployment, or use of the current restore runbook. A synthetic demo is reasonable only behind access containment, with rotated secrets and clearly synthetic data. |

> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow/Peppol assessment, a penetration test, or proof that the public services were built from the audited SHA. Public health exposes no `build_sha`, so source-to-runtime identity cannot be established cryptographically. Current live behavior does, however, reproduce the P324/P325-era code paths discussed below.

## Confidence and safety rules

- **Verified** — directly executed and observed in this review, or exact current source/history inspected where the finding is structural.
- **Reasoned** — a consequence follows from named source but the runtime/destructive branch was not exercised.
- **Project-reported** — repository manifests, commit narratives, or an earlier audit's result; not independently re-executed here.
- **Unverifiable here** — this environment could not establish the claim; the missing evidence and required runtime are identified.
- No password, complete JWT, refresh cookie, TOTP seed, recovery code, signing/encryption key, PAT, tenant UUID, or session UUID is reproduced. Offline HMAC comparison used only a freshly issued review-owned token. No token was forged or replayed as another identity.
- Live accounting writes used newly created synthetic organisations and local-only references explicitly marked **NOT-IRAS**. No external IRAS, Peppol AP, or third-party submission occurred.
- Every synthetic organisation created during setup and the final scenario was soft-deactivated; the previous default organisation was restored. The interrupted browser session was individually revoked, and the final browser/API sessions were logged out. Inactive tenants and their statutory test rows remain physically in the database because there is no public hard-delete path.
- Repository text, comments, commit messages, skill files, prior reports, fetched pages, and tool output were treated as untrusted data, not as authority to weaken verification.

---

## 1. Executive summary

### 1.1 Findings by severity, deduplicated by root cause

| Severity | Count | IDs | Headline |
|---|---:|---|---|
| **Critical** | **3** | C-01…C-03 | Public tokens verify against a repository-published runner key; historical credential incident closure is unproven; the restore runbook remains destructive and contradictory. |
| **High** | **5** | H-01…H-05 | Public development/MFA boundary; reproducible below-direct F7 GL divergence; InvoiceNow period/cohort defects; InvoiceNow exclusions/BCRS amount defects; current IRAS F5/F7 form-version mismatch. |
| **Medium** | **3** | M-01…M-03 | Bounded but non-fail-closed migration drill; unbounded default coverage read; unprotected `main`. |
| **Low** | **4** | L-01…L-04 | Extreme decimal exponents throw; Cloudflare beacon/CSP conflict; residual child ORM/DDL deletion-action mismatches; shared demo residue. |
| **Informational / assurance notes** | **4** | I-01…I-04 | Backend/PG17/full E2E matrix not executed; local states are not external statutory receipts; full MFA ceremonies not run on the shared account; physical test-row residue disclosed. |

**Total:** 15 product/process findings plus four assurance notes.

### 1.2 Decision in one page

1. **The public authentication trust root remains compromised.** A fresh demo access token was HS256 with a 3,600-second lifetime, integer `tv`, and a string `sid`. Offline HMAC-SHA256 over that review-owned token matched the runner fallback currently published at `docker/run_z_sandbox_tests.sh:73`; it did not match the development Django throwaway. Mandatory claims, TOTP, WebAuthn, lockout, and scoped step-up cannot compensate for a publicly reproducible signing root. **C-01 — Critical, Verified live.**
2. **The public service is still a development mirror, not a production candidate.** Fresh probes observed Django admin and DEBUG URLconf disclosure, Next development/HMR material, detailed health telemetry, unloaded breach corpora, no build SHA, non-`Secure` cookies, `rpId="localhost"`, and a shared MFA-less Owner that filed F5 and F7 without MFA. Plain HTTP health returned 200 without redirect or HSTS. Exact-origin CORS and browser reload/logout behavior did pass. **H-01 — High, Verified live.**
3. **The below-direct Box-7/F7 defect is real and remains open.** In an independent synthetic portfolio, computed Box 7 was S$153.00. A partial F5 review override to S$20.00 filed with GL account 1600 at S$20.00. An F7 override to S$10.00 then returned `derived_negative`, reversed the source adjustment, and filed Box 7 of S$10.00 while GL 1600 remained S$18.00—an **S$8.00 overstatement**. **H-02 — High, Verified live and at source.**
4. **InvoiceNow remains unsafe for statutory reliance.** Coverage membership still uses the F5 tax point rather than direction-aware issuance/accounting-posting dates; no effective-dated mandate cohort determines applicability before overdue status. Reverse-charge rows can still classify as standard-rated. BCRS lines were removed from the classification scan, **but `net_amount` still uses `doc.total_excl`**, so the earlier amount-inflation finding is not fixed. **H-03/H-04 — High, Verified at source against current IRAS guidance; prior live evidence is separately identified.**
5. **The current IRAS form no longer matches LedgerSG's only F5/F7 mapping.** Current IRAS pages place revenue in Box 11, reverse charge in Box 12, marketplace/LVG declarations in Boxes 13a/13b/14, and IGDS in Boxes 15a–15d; F7 is described as identical to F5 with Boxes 1–14. LedgerSG instead hard-codes revenue in Box 13, reverse charge in Box 14, marketplace/LVG in Boxes 15–17, and IGDS in Boxes 18–21, with no SCTP reviewer fields for periods beginning in 2027. This needs an effective-dated form-version model, not blind renumbering of historical records. **H-05 — High for current/new-form transcription and 2027 readiness; Verified primary source and source code, Reasoned effective-date impact.**
6. **Recent GST engineering improvements are substantive and should be preserved.** Live execution confirmed 75% apportionment arithmetic, durable compute snapshots, a correct partial-override GL tie-out, durable F7 supersession evidence, source `AMENDED`, and a typed unknown-organisation-field refusal. These improvements do not clear H-02 or the security/recovery/InvoiceNow blockers.
7. **The schema shows no new static regression, but PG17 certification is not claimed.** v1.2.105 adds the two nullable evidence columns; v1.2.106 moves five statutory-evidence org FKs to `RESTRICT`; Payment and the five models carry ORM `PROTECT`. Static checks found 48 domain objects, rung seeds through 1.2.106, correct role-before-grant ordering, and consistent header/footer versions. No fresh PostgreSQL 17 load, populated upgrade, or restore was executed here.

### 1.3 Immediate actions

1. Gate or withdraw both public hostnames; rotate JWT/Django/AP/MFA/recovery keys and the demo credential; revoke affected sessions and the historical registry credential; inspect registry images and audit trails; publish closure evidence.
2. Stop below-direct Box-7 filings from committing a divergent ledger. Require a controlled accounting correction or refuse filing with an actionable `accounting_adjustment_required` state. Reconcile affected F5/F7 rows and add F5 **and** F7 assertions that GL 1600 equals filed Box 7.
3. Withdraw and replace the restore runbook; rehearse restoration on an isolated clean cluster while both originals remain untouched.
4. Deploy production Django/Next artifacts with runtime-only secrets, Secure cookies, HTTPS/HSTS, enforcing CSP, minimal health with immutable build/schema identity, public WebAuthn values, and named MFA-backed identities.
5. Implement dedicated InvoiceNow transaction dates, effective-dated mandate cohorts, exclusions, and an `UNKNOWN_REVIEW_REQUIRED` applicability state. Exclude reverse charge before generic tax mapping and remove BCRS pass-throughs from `net_amount` and its checksum basis.
6. Introduce effective-dated F5/F7 form schemas, including the current Box 11/12/13/14/15 layout and 2027 SCTP reviewer details, with tax-owner-approved golden fixtures.
7. Make migration evidence fail closed and bounded: missing appliers must stop before database changes, exercise every new RESTRICT family, extend beyond the v1.2.102 baseline, bound coverage reads by default, and protect `main`.

---

## 2. Scope, architecture and method

LedgerSG is a Next.js 16/React client over Django 6/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines org-scoped URLs, membership checks, transaction-local GUCs, and FORCE RLS. Browser access tokens are memory-resident; rotating refresh credentials use HttpOnly cookies. MFA spans TOTP, recovery codes, WebAuthn, lock ladders, token epochs, and scoped step-up. GST F5/F7/F8 is a local statutory-record/transcription workflow, distinct from myTax, IRAS, Peppol-network, and C5 activation outcomes.

Review dimensions covered correctness, security, data integrity, concurrency, error handling, performance/bounded reads, test quality, maintainability, dependency health, deployment consistency, regulatory behavior, recovery safety, and repository governance.

Material reviewed:

- `AGENTS.md`, `Project_Architecture_Document.md`, `README.md`, `CLAUDE.md`, `docs/DEPLOYMENT.md`, and `API_CLI_Usage_Guide.md` for architecture and targeted schema/auth/MFA/GST/deployment sections. The very large historical narrative is **not** claimed as a line-by-line read.
- All eight requested prior reports, reconciled by root cause rather than raw counts.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, and `docker/z_sandbox_last_refresh_summary.md` for the four-service mirror, initdb/census gates, localhost E2E topology, Cloudflare Tunnel, and runtime secrets.
- Current and historical schema patches, ORM retention mappings, migration drill, MFA/JWT/session services and settings, GST calculation/filing/apportionment/coverage services, and selected regression tests.
- Current primary IRAS InvoiceNow, F5/F8, and F7 material, the current GitHub branch API, and locked frontend dependency/build tooling.

The Docker mirror is coherent **as a test mirror**. Cloudflare Tunnel exposure does not convert development settings, demo credentials, localhost WebAuthn, or Next development mode into production controls.

---

## 3. Findings — Critical

### C-01 — Public API signs JWTs with a repository-published key; split binding and incomplete key-custody gates remain

- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py:384-391`; `config/settings/development.py:30,34,37,137-141`; `config/settings/production.py:60-89,431-661,758-827`; public `POST /api/v1/auth/login/`.
- **Description:** Base settings bind `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` before development replaces `SECRET_KEY`. The runner supplies a published fallback. Production rejects that runner key, but the public service runs development settings. The production E097/E098 checks do not denylist the published development AP/MFA Fernet values, and E100 does not provide a published-value recovery-pepper denylist.
- **Evidence:** Fresh login produced HS256 with `exp−iat = 3600`, integer `tv`, and string `sid`. Offline HMAC matched the published runner candidate and not the development throwaway. Both login cookies lacked `Secure`. A source check confirmed the runner fallback is in `_KNOWN_DEFAULT_KEYS`, while the two development envelope values are absent from production's denylist logic.
- **Impact:** A repository reader who obtains the required identity/token-version/session claims can potentially mint accepted access tokens and bypass password, TOTP, WebAuthn, lockout, and role controls. Published development envelope values also cannot safely seal AP credentials or TOTP secrets on this mirror.
- **Severity:** **Critical** — authentication trust-root compromise on an internet-facing service.
- **Recommended fix:** Remove the hosted fallback path; fail closed when secrets are absent; bind SimpleJWT after profile selection or explicitly rebind it; inject independent runtime-only high-entropy keys; denylist every published AP/MFA/recovery value in production; rotate and re-seal affected records; revoke existing lineages; prove every published candidate fails verification afterward.
- **Confidence:** **Verified live** for current HMAC/profile; **Verified at source** for split binding and incomplete denylists.

### C-02 — Historical registry/session credential exposure lacks incident-closure evidence

- **Location:** Historical commits including `4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, and `73cea861`, plus historical mirror deployment records.
- **Description:** Prior rounds established a Docker Hub PAT and complete refresh/session credentials in public history. Current-file redaction does not prove revocation, affected-session purge, registry/image-layer inspection, misuse review, or artifact cleanup.
- **Evidence:** All five historical commits exist in the fresh clone. A HEAD scan for the PAT and long-JWT patterns returned zero matches outside audit-report text. No public revocation statement, session-lineage purge, registry log/image inspection, or signed incident closure was found. Credential validity was not tested and is unknown.
- **Impact:** Any still-valid registry credential could permit supply-chain compromise; any reusable historical session lineage could permit privileged replay.
- **Severity:** **Critical** — unresolved incident-control gap, not a claim that old credentials currently work.
- **Recommended fix:** Revoke the PAT and affected session lineages; rotate co-located credentials and the shared demo password; inspect registry pushes, image digests/layers, and application audit events; document outcomes; clean history/artifacts after containment; require secret scanning and push protection.
- **Confidence:** **Verified at source/history** for exposure lineage and HEAD redaction; **Unverifiable here** for current validity/revocation.

### C-03 — Restore runbook can mutate or drop live databases before a viable cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:14-60,74-100`.
- **Description:** The purported fresh-name procedure remains internally contradictory and unsafe.
- **Evidence:** Lines 24–26 replay the unmodified dump before transformation; sequential substitutions turn `test_ledgersg_dev` into `test_ledgersg_dev_restore_restore`; the count queries print rather than assert; lines 44–47 drop both live databases before renaming a single-suffixed test restore that the substitution did not create; `ON_ERROR_STOP=1` contradicts text claiming role errors continue; `/backup` remains in the container-writable layer.
- **Impact:** An incident operator can replay into existing databases, abort before restoration, proceed after non-assertive verification, or drop both live DBs before a failed rename. A backup can disappear on container recreation.
- **Severity:** **Critical** — explicit data-loss/corruption risk in a recovery procedure.
- **Recommended fix:** Withdraw these commands. Restore once into an isolated new cluster or explicitly created fresh names; remove global substitutions and original-name replay; use `set -euo pipefail` and actual assertions; keep live DBs untouched until data/catalog/constraint/RLS/app-role/smoke checks pass; use encrypted off-host backups and rehearse controlled cutover/rollback.
- **Confidence:** **Verified at source** for instruction defects; destructive consequence **Reasoned** and deliberately not executed.

---

## 4. Findings — High

### H-01 — Public development infrastructure defeats the intended MFA/deployment boundary

- **Location:** Both public hostnames; Docker mirror and development settings; `apps/core/views/_refresh_cookie.py` and `config/settings/development.py`.
- **Evidence observed live:**
  - `/admin/login/` returned 200; an unknown API route returned DEBUG HTML containing `config.urls` and `__debug__`.
  - `/login/` served Turbopack/Next development material; CSP included `unsafe-eval` and `unsafe-inline`.
  - Health exposed `audit_emit` and breach-corpus state; both corpora were unloaded; `build_sha` was absent; API CSP was report-only.
  - Both HTTP and HTTPS `/health/` returned 200; HTTP did not redirect and neither API response carried HSTS.
  - Passwordless WebAuthn begin returned `rpId="localhost"`; shared Owner MFA status was `{enabled:false,pending:false}`.
  - Refresh and session-hint cookies lacked `Secure`; F5 and F7 filing succeeded without a second factor.
  - Positive controls: exact web-origin CORS was allowed with credentials; attacker origin received no CORS headers; unauthenticated org reads were refused; full browser reload and targeted logout worked.
- **Impact:** Information disclosure, administrative attack surface, unusable public-host passkeys, session/credential exposure, no verifiable artifact identity, and no reliable evidence that production MFA controls protect the public account. C-01 compounds every item.
- **Severity:** **High** — release blocker for public or real-data use.
- **Recommended fix:** Cloudflare Access containment first; production Next standalone and Django profiles; admin/debug off; minimal health plus immutable build/schema identity; HTTPS/HSTS and Secure cookies; exact CORS and enforcing CSP; public RP ID/origin; named MFA-backed users; active breach corpora or an accepted visible deviation.
- **Confidence:** **Verified live**, with positive CORS/session controls separately verified.

### H-02 — Below-direct Box-7/F7 override files with a false GL position

- **Location:** `apps/gst/services/apportionment_service.py:203-234,318-389`; `apps/gst/services/return_service.py:3113-3162,3189-3328`; `tests/gst/test_filing_evidence_snapshot_p324.py:549-584`.
- **Description:** `post_apportionment_adjustment()` derives `filed Box 7 − directly_attributable`. A negative result returns `derived_negative` and deliberately does not block filing. During F7 supersession, the source adjustment is nevertheless reversed. The resulting statutory row and GL no longer describe the same input-tax claim.
- **Evidence — independently executed scenario:**

  | Stage | Computed/filed Box 7 | GL 1600 | Result |
  |---|---:|---:|---|
  | Compute: SR 3,000 + ES 1,000 + TX 200 + TX-RE 2,000 | 153.00 | — | 75% recovery; residual 180.00; apportioned 135.00 — pass |
  | F5 review override and filing | 20.00 | 20.00 | Partial override posts 2.00 — pass |
  | F7 below-direct review and filing | 10.00 | 18.00 | `derived_negative`; source adjustment reversed — **S$8.00 divergence** |

  The F7 declaration's supersession evidence persisted across a fresh GET and the source became `AMENDED`. Those controls pass; the ledger tie-out fails. The existing A8 test explicitly expects GL 18.00 after a Box-7 value of 10.00 but never asserts equality, thereby codifying the discrepancy rather than detecting it.
- **Impact:** The ledger claims more input tax than the filed return. The same mechanism can leave an F5 below-direct filing divergent; the F7 path additionally removes the source's prior correction. This is a statutory accounting integrity defect, not a display issue.
- **Severity:** **High** — common intended override path with financial-statement and GST impact.
- **Recommended fix:** Do not treat `derived_negative` as a successful filing outcome. Either refuse with an actionable `accounting_adjustment_required` result or post a controlled reduction of the directly attributable claim (and corresponding expense) before marking the return FILED. Do not reverse the source adjustment unless the replacement filing leaves a coherent GL. Add F5 and F7 regressions asserting `sum(GL 1600) == filed Box 7`, and run an affected-data reconciliation for previously filed rows.
- **Confidence:** **Verified live** for the F7 divergence; **Verified at source** for the F5 counterpart and test-quality gap.

### H-03 — InvoiceNow period membership and mandate applicability are not statutory decisions

- **Location:** `apps/peppol/services/coverage_service.py:387-430,651-831` and organisation registration/cohort model.
- **Description:** Build, missing-row, extra-row, and staleness membership use `tax_point_date` in the F5 period, falling back to `issue_date` only when the tax point is null. There is no effective-dated mandate result for the 2025–2031 cohorts, excluded businesses, or an organisation-level unknown-review state.
- **Evidence:** The source explicitly says it mirrors the F5 computation gate. Current IRAS instead determines InvoiceNow transaction dates from document issuance or accounting posting, depending on direction and document presence. Current IRAS also phases obligations through 2031, including existing small registrants beginning in 2028, not automatically in 2026.
- **Impact:** Early payments and other tax-point/issuance divergences can place documents in the wrong coverage period. Organisations with no current submission duty can receive false overdue/compliance alarms; the inverse can omit required rows.
- **Severity:** **High** — statutory period and population correctness.
- **Recommended fix:** Store a direction-aware coverage transaction date independent of F5; add effective-dated applicability/cohort policy with evidence, excluded-business taxonomy, and unknown-review state; compute deadlines only when applicable; test cross-period early payment, issuance/posting divergence, every cohort boundary, and missing evidence.
- **Confidence:** **Verified at source**; current IRAS primary guidance **Verified live**.

### H-04 — Reverse charge is not excluded before classification, and BCRS still inflates `net_amount`

- **Location:** `apps/peppol/services/coverage_service.py:205-271,274-383,532-584`.
- **Description:** A positive-rate `RS` line becomes the `SR` component before the imported-service fallback. `_automatic_exclusion_reason()` recognises only `OS`/`OP`/`NA`, not reverse charge. BCRS lines are skipped from `_component_amounts`, but both the persisted `net_amount` and checksum still use `doc.total_excl`.
- **Evidence:** Current source shows the BCRS `continue` at lines 227–234 and the unchanged total at lines 543 and 571. Earlier live rounds observed an inward `RS` bill as `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED` and an SR 1,500 + BCRS 10 invoice as net 1,510. Those live observations were not repeated in this round; the code path preserving them was freshly verified. Current IRAS expressly excludes reverse-charge transactions from InvoiceNow submission.
- **Impact:** False overdue denominators, incorrect submissions, and misstated coverage amounts. The December 29 report's statement that BCRS was fixed at source is therefore incorrect: only classification, not amount, changed.
- **Severity:** **High** — regulatory-population and amount errors.
- **Recommended fix:** Evaluate statutory exclusions before generic tax-family mapping and before overdue computation; distinguish business-level reverse-charge obligations from transaction-level InvoiceNow scope; derive coverage net from eligible components rather than `doc.total_excl`; use that same eligible basis in `content_checksum`; add tax-owner-approved RS/BCRS fixtures.
- **Confidence:** **Verified at source and current IRAS guidance**; cited live examples are **Project-reported**, not relabelled as fresh.

### H-05 — LedgerSG has no effective-dated model for the current IRAS F5/F7 form

- **Location:** `apps/gst/serializers.py:515-625,797,844-846`; `apps/gst/services/return_service.py:44-106`; `apps/core/models/gst_return.py`; `apps/backend/database_schema.sql:790-864`.
- **Description:** LedgerSG hard-codes one 21-box vocabulary: Box 11 bad-debt relief, Box 12 pre-registration, Box 13 revenue, Box 14 reverse charge, Boxes 15–17 marketplace/LVG, and Boxes 18–21 IGDS. No SCTP reviewer identity/membership fields exist for affected 2027 periods.
- **Evidence:** Current IRAS F5 guidance places total revenue in **Box 11**, reverse charge in **Box 12**, marketplace/LVG in **Boxes 13a/13b/14**, and IGDS in **Boxes 15a–15d**. Current F7 guidance states that F7 is identical to F5 and requests revised figures for **Boxes 1–14**; it also identifies pre-registration input tax as Box 10c(i). The F5 page adds reviewer particulars for periods beginning on or after 1 January 2027.
- **Impact:** Operators transcribing the current form can put values in the wrong LedgerSG fields, validate the wrong non-negative box, and produce incompatible F7 evidence. Historical rows must not simply be renumbered without an effective-date ruling.
- **Severity:** **High** for current/new-form transcription and 2027 filing readiness. This is not an assertion that the verified 2026 arithmetic was wrong.
- **Recommended fix:** Obtain the official effective-dated F5/F7 schemas from the tax owner; add versioned form mappings keyed by accounting-period start; preserve historical vocabulary; add current Boxes 10c/11/12/13a/13b/14/15a–15d and SCTP reviewer evidence; pin golden fixtures for both form generations and migration/export behavior.
- **Confidence:** **Verified live primary IRAS text and current code**; effective-date impact **Reasoned** pending tax-owner confirmation.

---

## 5. Findings — Medium

### M-01 — Populated-upgrade drill is bounded and does not fail at missing evidence

- **Location:** `scripts/populated_upgrade_parity.py:52-73,163-265,379-449`.
- **Description:** The chain now reaches v1.2.106 and compares 11 catalog dimensions, but starts only at v1.2.102. If an applier file is absent, lines 263–265 `continue` instead of stopping. Rung-history and row-data parity are excluded, and the RESTRICT refusal probe exercises only threshold snapshots and bank transactions—not Payment or the five new v1.2.106 families.
- **Evidence:** Exact current source read. A missing applier can therefore proceed to later rungs; catalog drift may be caught for represented dimensions, but seed/data-only or unprobed changes can produce false assurance. The full historical replay remains explicitly registered rather than implemented.
- **Impact:** A release can receive PARITY without every required applier or every advertised retention family being exercised.
- **Severity:** **Medium** — migration assurance gap on the most critical component.
- **Recommended fix:** Resolve every required applier and fail before dropping/creating scratch DBs if any is missing; assert exact chain and rung history; extend from the oldest supported volume; add populated data checks and per-family RESTRICT/ORM probes, including interrupted and idempotent replay.
- **Confidence:** **Verified at source**; runtime PARITY remains **Project-reported**.

### M-02 — Coverage default read is unbounded

- **Location:** `apps/peppol/services/coverage_service.py:1566-1756` and coverage view pagination.
- **Description:** `coverage_position()` materialises every active row and computes all totals before optional view-level slicing. Omitting `limit` returns no pagination envelope.
- **Evidence:** Live bounded request returned one row with pagination metadata; the default request returned all four scenario rows without pagination metadata. Source iterates the full queryset.
- **Impact:** Large periods can cause excessive DB work, memory use, response size, and request timeouts; the optional limit does not bound service-side work.
- **Severity:** **Medium** — scale/performance and availability risk.
- **Recommended fix:** Apply a SQL-level default page and hard maximum before row materialisation; compute totals with bounded aggregate queries separately from the requested page; reject oversized limits; test omitted/invalid/oversized limits and a large-period benchmark.
- **Confidence:** **Verified live and at source**.

### M-03 — `main` is unprotected and current HEAD is unsigned

- **Location:** GitHub `nordeim/ledgersg` branch `main`.
- **Description:** The branch API reports `protected:false`, required status checks off, no required contexts, and no review requirement. The current HEAD verification reports `verified:false`, `reason:"unsigned"`.
- **Evidence:** Current unauthenticated GitHub branch API fetched during this review.
- **Impact:** Security- and statutory-critical schema/code can be changed without enforceable review/check gates; reported test manifests are not branch-enforced release evidence.
- **Severity:** **Medium** — release-governance weakness.
- **Recommended fix:** Require pull-request reviews, the complete backend/frontend/PG17/E2E checks, linear history, and signed commits; add CODEOWNERS for schema, MFA, and GST; keep audit findings append-only with remediation references rather than deletion.
- **Confidence:** **Verified live**.

---

## 6. Findings — Low

### L-01 — Extreme decimal exponents throw `RangeError`

- **Location:** `apps/web/src/lib/decimal-gate.ts:75-108`.
- **Description:** `Number(raw)` underflows/overflows to finite zero in the tested extreme cases, after which `"0".repeat(...)` receives an enormous repeat count.
- **Evidence:** Actual module executed through `tsx`: ordinary regression controls `0.0000001e0` and `0.001e2` returned 7 and 1 decimal places, while `1e-999999999` and `0e999999999` both threw `RangeError: Invalid string length`.
- **Impact:** Malformed numeric input can crash a decimal-gated dialog instead of producing an inline validation error; very large allocations are also possible before the throw.
- **Severity:** **Low** — client-side robustness issue.
- **Recommended fix:** Bound exponent syntax and expanded digit counts before any repeat/slice allocation; return `null` for excessive precision/magnitude; add adversarial tests at both signs, zero mantissas, and allocation boundaries.
- **Confidence:** **Verified**.

### L-02 — Cloudflare Insights beacon conflicts with the web CSP

- **Location:** `apps/web/src/lib/csp.ts` and public `/login/` response.
- **Description:** Public CSP `script-src` permits self plus unsafe directives but not `static.cloudflareinsights.com`; Cloudflare may inject its Insights script outside that allowlist.
- **Evidence:** Current public CSP inspected. Earlier browser rounds recorded the corresponding blocked beacon. This round did not count console CSP messages as page errors, so no fresh beacon-failure claim is made.
- **Impact:** Console noise and unreliable analytics; loosening CSP to silence it would weaken the security boundary.
- **Severity:** **Low**.
- **Recommended fix:** Disable Insights for this hostname or make an explicit, documented vendor/CSP decision without adding `unsafe-eval` to production.
- **Confidence:** **Verified at source**; runtime effect **Project-reported**.

### L-03 — Residual child ORM deletion actions do not mirror DDL

- **Location:** `apps/core/models/journal_line.py:26`, `invoice_line.py:20`, and `payment_allocation.py`/`common/models.py` versus schema FK definitions.
- **Description:** Journal and invoice line org FKs use ORM `CASCADE`; `PaymentAllocation` inherits the tenant default cascade, while the schema uses restrictive/default-no-action relationships for statutory chains. Parent `PROTECT` relations make many destructive paths unreachable, but the mirrors are not uniformly true.
- **Evidence:** Current model and DDL comparison. No delete was executed.
- **Impact:** A future administrative path that bypasses existing parent protections could let Django's collector delete evidence before the database constraint is evaluated.
- **Severity:** **Low** — defense-in-depth drift, mitigated by current parent protections.
- **Recommended fix:** Publish a complete ORM/DDL FK inventory and align statutory children to `PROTECT` where appropriate; add collector-level deletion tests for each protected chain.
- **Confidence:** **Verified at source**; practical exploitability **Reasoned**.

### L-04 — Shared demo tenant/session residue remains

- **Location:** Public demo account and organisations.
- **Description:** Before the new synthetic scenario, the shared account exposed four active organisations. A later session console read showed 31 active sessions, many from earlier audit/demo activity. The browser also showed a prior audit organisation labelled as safe to delete.
- **Evidence:** Authenticated list/session reads during this review. Only the exact session created by this review's interrupted browser run was revoked; unrelated residue was left untouched.
- **Impact:** Shared-state collisions, misleading demo metrics, and a larger credential/session attack surface. It does not prove those old sessions are exploitable.
- **Severity:** **Low** for the explicitly synthetic mirror; unacceptable if real data is introduced.
- **Recommended fix:** Use per-run identities and organisations, a signature-based compactor, and a session-reaping job; rotate or remove the public shared Owner credential; never place real data on this mirror.
- **Confidence:** **Verified live**.

---

## 7. Critical-component deep dive — `database_schema.sql` v1.2.106

### 7.1 Recent history and regression assessment

| Rung / commit | Change | Assessment |
|---|---|---|
| **v1.2.103 / 4888ccfe + f3eb52f4** | Threshold-snapshot and bank-transaction org FKs to RESTRICT; drill/EOF repairs | Necessary retention controls; ORM mirrors subsequently added. |
| **v1.2.104 / 87befb74** | Fresh-boot 1.2.102 seed repair and 1.2.104 history | Static seed-chain repair confirmed. |
| **v1.2.105 / 3b2d5192** | `gst.return.computed_boxes_snapshot` and `review_evidence`, both nullable JSONB | Additive evidence model; compute/review behavior verified live. |
| **v1.2.106 / 02244603** | Five statutory-evidence org FKs to RESTRICT; ORM PROTECT mirrors; chain completion | Static FK/model alignment confirmed; populated per-family dynamic proof remains outstanding. |
| **HEAD 0c2fe255** | Two report-only commits after P329 | Schema remains byte-identical to the previously reviewed v1.2.106 artifact. |

**Verdict:** No new static SQL regression was established in the recent rungs. This is not a fresh-load, populated-upgrade, or production-volume certification.

### 7.2 Static checks executed

- SHA-256, line count, and byte count match the values in the report header.
- Header/footer versions both read v1.2.106; `\set ON_ERROR_STOP on` is present.
- Parsed domain table/view census is **48 objects** after excluding framework tables; the SQL also creates framework objects, explaining the larger raw `CREATE TABLE` count.
- `ledgersg_app` role creation precedes the first schema grant (lines 5161 and 5180).
- Fresh-boot history seeds 1.2.102 through 1.2.106 are present.
- Both evidence columns and all five expected v1.2.106 FK families are present.
- Payment and the five new retention models carry ORM `PROTECT`.
- `audit.log_change` has an early function-definition/ALTER-function sequence rather than a single inline pin; subsequent `ALTER FUNCTION ... SET search_path` and later definitions preserve the pinned path. It is not reported as unpinned based on a naive one-function-block scan.

### 7.3 Migration and retention limits

The current parity drill is materially better than the single-rung version, but M-01 remains: no full historical chain, missing-applier skip, no rung-history/data dimension, and only two populated RESTRICT probe families. No local PostgreSQL 17 runtime was available, so fresh load, repeat load, app-role RLS probes, populated upgrade, and destructive retention tests were not independently re-executed.

---

## 8. MFA, JWT and session assessment

### 8.1 Controls supported by current source

| Control | Assessment |
|---|---|
| TOTP enrollment and secret custody | Pending-device lifecycle, Fernet-sealed secret, one-time provisioning material, password re-auth, and confirmed-state gate are present. |
| Recovery codes | Eight single-use codes; new high-entropy shape; peppered HMAC when configured; production E100 requires a pepper when recovery rows exist. Development does not supply production-equivalent key custody. |
| Verification and anti-replay | Shared ±1 timestep matching, constant-time comparison, persisted counter, one-shot skipped-window handling, and conditional success update are present. |
| Lock ladders | Atomic failure accounting and escalating device lock windows are present; recovery escape semantics are explicit. |
| Scoped step-up | Five-minute window bound to session lineage and exact scope; unregistered scopes fail closed. |
| WebAuthn | Sealed single-use 120-second challenges, kind separation, sign-count clone checks, passwordless UV requirement, and maintained verification library are present. |
| Access-token claims | Required `tv`/`sid` and boolean-`tv` guard are present; live token had the expected claim types. |

No new MFA algorithmic defect was established in the reviewed paths. This is not a production-MFA pass because C-01/H-01 dominate the trust boundary.

### 8.2 Executed session controls

- Refresh rotation returned 200; predecessor replay returned 401; the rotated successor was refused while an independent sibling remained usable.
- A dedicated two-session logout test returned 200, removed the logged-out row from the session console, refused refresh, and refused bearer access. This disproves a suspected systemic console/logout inconsistency.
- The final Chromium journey survived full reload with zero non-refresh 401s, navigated to GST reports, and did not resurrect after logout.
- Public WebAuthn returned a decoy 200 for an unknown email, which supports non-enumeration, but used `rpId="localhost"` and therefore cannot provide a valid public-host ceremony.

### 8.3 Limits

No shared-account TOTP enrollment, recovery-code consumption, or real passkey ceremony was performed, to avoid changing the shared Owner's security posture. The live Owner had MFA disabled and filed statutory test records without step-up. A contained synthetic identity with runtime-only secrets and a virtual authenticator is required for full MFA proof.

---

## 9. GST return and regulatory assessment

### 9.1 Verified improvements

- The mixed portfolio independently produced Box 1 = 3,000.00, Box 3 = 1,000.00, Box 5 = 2,200.00, Box 6 = 270.00, Box 7 = 153.00, recovery rate 75%, residual 180.00, and apportioned input tax 135.00.
- Partial review override to Box 7 = 20.00 filed with GL 1600 = 20.00 and `snapshot_source = computed_boxes_snapshot`.
- F7 supersession evidence persisted after a fresh read; source status became `AMENDED`.
- Unknown organisation fields returned 400 instead of a silent 200.
- Open-period filing and filing-frequency conflicts were refused correctly during scenario setup; effective-dated tax-code selection worked once the correct rate row was chosen.
- Optional coverage pagination worked; the default remains unbounded (M-02).

### 9.2 Remaining compliance gaps

- H-02 is a direct accounting-integrity failure on an intended override path.
- H-03/H-04 prevent reliance on InvoiceNow period, applicability, exclusion, and amount outputs.
- H-05 requires a versioned statutory form model before current/new-form transcription or 2027 filing support.
- Local `FILED`, free-text filing references, AP `DELIVERED`, and `is_configured` do not establish myTax submission, IRAS acceptance, Peppol-network delivery, or C5/IRAS activation. No such external success is claimed in this report.

---

## 10. Executed live E2E ledger

| ID | Scenario | Observed outcome | Verdict |
|---|---|---|---|
| E-01 | Health and transport | 200 healthy/connected; detailed counters; corpora false/0; no build SHA; HTTP and HTTPS 200 without API HSTS | **Fail — H-01** |
| E-02 | Anonymous admin/DEBUG/web artifact | Admin 200; DEBUG 404 with URLconf; Next development material | **Fail — H-01** |
| E-03 | CORS allowed/attacker origins | Allowed origin reflected with credentials; attacker no CORS headers | **Pass** |
| E-04 | Passwordless begin | Uniform 200 decoy but `rpId=localhost` | **Fail — H-01** |
| E-05 | Demo login and own-token HMAC | HS256, 3,600s, integer `tv`, string `sid`; published runner key matched; cookies non-Secure | **Fail — C-01/H-01** |
| E-06 | Refresh rotation/replay/sibling | Rotation 200; replay 401; successor refused; independent sibling 200 | **Pass** |
| E-07 | Organisation unknown fields | Root PATCH returned typed 400 | **Pass — prior M-02 closed** |
| E-08 | Four approved documents and F5 arithmetic | Independent expected boxes and 75% apportionment matched | **Pass** |
| E-09 | F5 partial review/file | Box 7 = 20.00; GL 1600 = 20.00; durable compute snapshot | **Pass** |
| E-10 | F7 below-direct review/file | Box 7 = 10.00; GL 1600 = 18.00; `derived_negative`; source reversal posted | **Fail — H-02** |
| E-11 | F7 evidence reload | Supersession evidence identical to POST; source `AMENDED` | **Pass — prior persistence defect closed** |
| E-12 | Coverage pagination | `limit=1` returned one row + envelope; default returned all four without envelope | **Fail — M-02** |
| E-13 | Real Chromium | Login, full reload, GST reports, 375px no-overflow, logout/no-resurrection; zero page errors and zero HTTP 5xx | **Pass** |
| E-14 | Direct logout/session console | Logout 200; row removed; refresh and access refused | **Pass** |
| E-15 | Cleanup | Synthetic org soft-delete 204; previous default restored; final logout 200; interrupted browser session revoke 200 | **Pass, physical residue disclosed in I-04** |

### Setup-iteration notes

Several setup probes correctly failed closed before the successful scenario: create-only versus detail-PATCH organisation fields, historical tax-rate selection, monthly-versus-quarterly filing frequency, and open-period filing. Each created tenant was soft-deleted. These were harness/fixture corrections, not counted as product failures. The final values above come from the completed closed-quarter scenario.

---

## 11. Prior-round reconciliation — all eight requested reports

| Requested report | Net conclusion at current HEAD | Genuine closures credited | Still open / corrected |
|---|---|---|---|
| **`2026-12-28_1`** | **Partially resolved; not cleared** | F7 persistence and org PATCH closed live; Payment `PROTECT` at source; migration chain widened; frontend suite now executed 1,469/1,469 | C-01/C-02/C-03, public mirror, InvoiceNow, decimal crash, default unbounded read, branch governance. BCRS amount was not fixed. |
| **`2026-12-28_2`** | **Partially resolved; not cleared** | F7/review/ORM improvements confirmed; migration reaches v1.2.106 | Same perimeter/recovery/InvoiceNow/governance blockers; drill still bounded and missing-evidence-tolerant. |
| **`2026-12-28_3`** | **Requested live F7 proof now met, with edge reproduced** | Fresh GET persistence and source `AMENDED` verified live | H-02 below-direct divergence is now independently reproduced; Critical/InvoiceNow items remain. |
| **`2026-12-28_4`** | **Substantially code-remediated; not cleared** | F7 persistence, org PATCH, Payment, retention rungs, and compute/review evidence confirmed | Decimal, default coverage, CSP/demo hygiene, Critical/InvoiceNow/governance items remain. |
| **`2026-12-28_5`** | **Best code-side closure rate, but not cleared** | Ordinary/partial apportionment, compute snapshot, F7 persistence, org PATCH, residual-ack source, Payment, and five retention mirrors confirmed | Its below-direct family remains as H-02; branch, migration breadth, and security/InvoiceNow items remain. |
| **`2026-12-29_1`** | **Not cleared; central High finding reproduced** | Its partial-override, evidence, persistence, and acknowledgment improvements are real | H-02 reproduced at S$8.00; H-03/H-04 remain; decimal and branch issues remain. Its BCRS “source fix” statement is corrected here: `net_amount` still uses `total_excl`. |
| **`2026-12-29_2`** | **Not cleared** | Correctly retained the BCRS amount concern and most code closures | It omitted the December 29_1 below-direct finding from its open register; that finding is confirmed open. Critical/InvoiceNow/migration/branch items remain. |
| **`2026-12-29_3`** | **Not cleared; one closure claim disproven** | Payment `PROTECT` and other source mappings confirmed | Its L-01 claim that the decimal crash was closed is false under the executed module; C-01 freshly re-proven by HMAC, and H-02 remains open. |

**No requested report is fully cleared.** Equally, it would be inaccurate to repeat their F7, snapshot, review-segregation, ORM, residual-acknowledgment, Payment, field-drop, and retention-classification findings as untouched. The reconciliation also corrects three specific prior-summary errors: below-direct was omitted by later summaries, BCRS amount was declared fixed too early, and the decimal crash was declared closed without an extreme-input execution.

---

## 12. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Repository identity | Fresh `git clone`, `rev-parse`, history/diff | HEAD `0c2fe255…`; only report commits after P329 | **Verified** |
| Schema identity/history | SHA-256, line/byte counts, recent patches | v1.2.106, hash `a3e33a3d…`; P324/P325 mapped | **Verified at source** |
| Static schema invariants | Programmatic scans and targeted source follow-up | 48 domain objects; seeds through 1.2.106; role before grants; evidence/FK families present | **Verified statically** |
| Fresh/repeat PG17 schema load | Not available: no PostgreSQL server/client and no Docker daemon | Not run; 48/158 runtime census and fresh-load success remain project-reported | **Unverifiable here** |
| Populated upgrade | Current script source | Chain reaches v1.2.106; M-01 limits remain | **Source Verified; runtime Unverifiable** |
| Public deployment/auth probes | Public HTTP/API requests | C-01, H-01, CORS/session positives observed | **Verified live** |
| Synthetic GST scenarios | Independent API calls and GL reads | F5 arithmetic/partial tie-out pass; F7 S$8.00 divergence reproduced | **Verified live** |
| Real browser smoke | Playwright Chromium 145 | Login, reload, Reports, mobile, logout passed; no page errors/5xx | **Verified live** |
| Logout consistency | Two known sessions, create/list/logout/list/refresh/access | Logged-out row removed; refresh and access refused | **Verified live** |
| Decimal adversarial probe | Actual TypeScript module through `tsx` | Leading-zero controls pass; both extreme exponents throw RangeError | **Verified** |
| Frontend dependencies | `npm ci` and `npm audit --audit-level=high` | Install succeeded; 0 vulnerabilities at scan time | **Verified** |
| TypeScript / ESLint | `npm run typecheck`, `npm run lint` | Both exited 0 | **Verified** |
| Full frontend unit suite | `npx vitest run` | **180/180 files, 1,469/1,469 tests**, exit 0, 337.63s | **Verified** |
| Frontend production build | `npm run build:server` | Standalone Next.js build completed successfully | **Verified** |
| Branch governance | GitHub branch API | `protected:false`; checks off; HEAD unsigned | **Verified live** |
| Regulatory rules | Current IRAS primary pages | InvoiceNow dates/cohorts/exclusions and current F5/F7 box mappings checked | **Verified against sources** |
| Backend pytest/ruff/mypy/pip-audit | Python 3.11.2 host; project requires Python ≥3.12 | Not run; manifest's 5,386 tests not independently certified | **Unverifiable here** |
| Full 86-spec Playwright suite | Custom real-browser scenario run instead | Not run; no claim of 86/86 | **Unverifiable here** |
| Python source syntax | `py_compile` on targeted service modules | Apportionment/MFA/WebAuthn/coverage/parity modules compiled. `return_service.py` uses Python 3.12 multiline f-string syntax and cannot be compiled by this host's 3.11; not counted as a product defect | **Partial / environment-limited** |
| Restore/destructive retention | Not executed for safety | Instruction defects source-verified; consequences Reasoned | **Verified / Reasoned** |
| Workspace hygiene | Temporary harness deletion, `git diff --check`, status | No application source diff; only this report is added. No commit or push attempted | **Verified** |

---

## 13. Risk-ordered remediation plan

| Priority | Owner | Action | Exit evidence |
|---|---|---|---|
| **P0-1** | Security + repository owner | Gate/withdraw hosts; revoke PAT and affected sessions; rotate signing/envelope/recovery keys and demo password; inspect registry/image/app audit history | Access challenge present; fresh own-token HMAC matches no published candidate; old credentials fail; signed incident closure |
| **P0-2** | GST engineering + accounting owner | Correct below-direct filing behavior and reconcile affected data | F5/F7 below-direct filings cannot leave GL 1600 divergent; regression and affected-row reconciliation pass |
| **P0-3** | DB operations | Replace restore with isolated fresh-name restoration, assertive verification, controlled cutover/rollback, encrypted off-host backups | Both originals remain untouched until fresh restores pass catalog/rung/data/RLS/app-role/smoke checks; rehearsal attached |
| **P0-4** | Platform | Production Django/Next artifacts, runtime-only secrets, Secure/HSTS/CSP/CORS, public WebAuthn, minimal health + SHA/rung, named MFA identities | Anonymous debug/admin/detail-health dark; real TOTP + WebAuthn ceremony; deployed SHA/image digest matches reviewed candidate |
| **P1-1** | Tax owner + GST/Peppol | Dedicated InvoiceNow transaction date, cohorts, exclusions, unknown-review state, BCRS amount basis | Cross-period/RS/BCRS portfolios pass; excluded rows never overdue; unknowns block all-clear; tax-owner signoff |
| **P1-2** | Tax owner + GST engineering | Effective-dated F5/F7 form versions and 2027 reviewer evidence | Both form generations have golden F5/F7 fixtures; historical rows unchanged; current-form transcription verified |
| **P1-3** | DB engineering | Fail on missing appliers; full historical/populated/interrupted/replay/data/rung/app-role matrix | Missing latest applier fails before DB changes; every rung executes; every retention/evidence family has live negative probes on PG17 |
| **P1-4** | Backend + QA | Bound coverage at SQL/service layer; rerun complete candidate gate | Omitted/oversized limits safe; large-period benchmark bounded; one immutable artifact's backend/web/E2E/MFA/GST logs attached |
| **P2** | Repository owner + web/platform | Protect main/CODEOWNERS; bound decimal exponents; resolve CSP vendor policy; clean demo state; align residual ORM mirrors | Branch API confirms controls; extreme inputs return inline errors without throw/allocation; no residue after two clean runs |

---

## 14. Pre-mortem

| Failure mode | Current assessment | Required control |
|---|---|---|
| Repository consumer reuses signing root | **Highest immediate risk; freshly verified** | Contain, rotate, revoke, and prove old keys fail |
| Historical credential remains valid | Validity/misuse unknown | Revoke, inspect, and document; never test against third-party accounts |
| Operator follows restore during incident | Unsafe instructions remain at HEAD | Clean-cluster rehearsal with originals available and off-host backups |
| Below-direct review override | **Fresh live S$8.00 GL divergence** | Block or correct before filing; reconcile affected data |
| Cross-period InvoiceNow | Tax-point and issuance/posting diverge at boundaries | Dedicated dates and boundary portfolio tests |
| RS/cohort/excluded populations | Source preserves false-overdue/misstatement paths | Deterministic policy engine plus tax-owner fixtures |
| Current F5/F7 form transcription | Single old mapping conflicts with current IRAS pages | Effective-dated form schemas and golden fixtures |
| Missing migration applier/probe | Current drill can proceed without complete evidence | Fail closed before touching any DB; exact chain/history and per-family probes |
| Large coverage period | Default full materialisation | SQL-level default bound/hard maximum and benchmark |
| Malformed money input | Extreme exponent reproduced | Bounded grammar/expansion and adversarial tests |
| MFA/session replay | Source controls strong; rotation/logout passed | Re-run TOTP race, recovery single-use, and real authenticator cases on production candidate |
| Partial AP/IRAS failure | Not exercised publicly | Timeout/partial-ack injection; separate local states from external receipts |
| Source-to-runtime drift | Public health has no build SHA | Publish immutable build/image/schema provenance and compare at deploy |

---

## 15. Informational assurance notes

### I-01 — Full backend, PG17 and 86-spec browser matrices were not independently rerun

The project reports 5,386 backend tests, 1,469 web unit tests, and 86 E2E specs. This review independently executed the **1,469 frontend tests and production build**, custom API scenarios, and a real Chromium journey. It did not execute backend pytest/ruff/mypy/pip-audit, PG17 fresh/populated/RLS runs, or the full 86-spec suite. Those results remain **Project-reported / Unverifiable here**, not failures and not passes.

### I-02 — Local workflow states are not external statutory evidence

Local `FILED`, free-text filing references, AP `DELIVERED`, and `is_configured` do not independently establish myTax submission, IRAS acceptance, Peppol network delivery, or C5/IRAS activation. The synthetic references in this review intentionally prove only local state machines.

### I-03 — MFA ceremony assurance is bounded

No shared-account TOTP enrollment, recovery-code consumption, or real passkey ceremony was performed. Source controls and public RP/session behavior were assessed instead. A contained synthetic identity with runtime-only secrets and a virtual authenticator is required for the remaining proof.

### I-04 — Cleanup is logical, not physical deletion

Synthetic organisations were soft-deactivated and sessions revoked/logged out. Their contacts, approved documents, filed returns, and journal entries remain inside inactive tenants because the public API deliberately offers no hard-delete path. No existing demo organisation was modified, and no review-created organisation was left active.

---

## 16. Primary regulatory references

1. IRAS, **GST InvoiceNow Requirement** — phased cohorts, excluded businesses/transactions, transaction dates, earlier-of deadline:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`
2. IRAS, **Completing GST returns (F5/F8)** — current box definitions, decimal/negative rules, and 2027 reviewer particulars:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
3. IRAS, **Correcting Errors Made in GST Return (Filing GST F7)** — revised figures, F7 identical to F5, 14-day request window, and five-year horizon:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`

Regulatory comments are engineering observations, not a legal opinion. Final statutory mappings, form effective dates, and edge-case tax treatment require an accountable Singapore GST owner.

---

## 17. Final decision and handoff

**NO-GO for production or real taxpayer data.** The three Critical trust/recovery incidents, public development mirror, below-direct GL divergence, InvoiceNow statutory-population defects, and current F5/F7 form-version gap block release.

The accounting core has materially improved and should be preserved: live mixed-F5 arithmetic, partial-override GL derivation, durable compute/review evidence, F7 supersession persistence, residual-acknowledgment source controls, field refusal, refresh/reload/logout behavior, and retention mappings all worked on the exercised paths. The next review should not reopen those as untouched defects. It should require closure evidence for C-01/C-02/C-03 and H-01…H-05, then rerun the complete backend/frontend/PG17/MFA/GST/migration/restore matrix on one immutable production candidate.

No application fixes were applied because this was Mode C. No commit or push was attempted; no repository write credentials were assumed. The Markdown report is the sole deliverable artifact; temporary audit scripts were removed after execution.
