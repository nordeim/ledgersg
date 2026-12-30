# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Real-World E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-31 (Asia/Singapore); execution performed 2026-12-30 UTC |
| **Operating mode** | **Mode C — audit/review only.** No application source, schema, configuration, deployment, GitHub setting, or shared-account MFA factor was changed. This Markdown report is the sole deliverable. |
| **Repository / audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`0bbc351ff7b05097c479b0b4f4134253774cde7c`** |
| **Latest application wave** | **P335** @ `307f80f2d9a0dbe9e4236bfd89a8f84fda4b97fc`; subsequent commits contain session/deployment/audit records, not a newer application wave |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.108** · 14,299 lines · 794,804 bytes · SHA-256 **`f35da4de73547379376cb8f885f9252f35f0c0d90e717ae27e781ea8189dbcc7`** |
| **Public runtime** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` and the versioned API |
| **Requested prior reports reconciled** | `2026-12-29_{1,2,3,4,5}` and `2026-12-30_{1,2}` — all seven |
| **Skills applied** | `code-review-and-audit`, `code-review-checklist`, `security-and-hardening`, `webapp-testing`, `django-6`, `rootless-postgresql`, selected through `skills/skills-catalog.md`, plus the repository Docker z-sandbox procedure |
| **Release verdict** | **NO-GO** for production, real taxpayer/customer data or credentials, statutory books, production GST/InvoiceNow reliance, uncontained public deployment, or unrehearsed recovery. Synthetic demonstration is reasonable only behind access containment, with synthetic data and no shared/real credentials. |

> **Scope and epistemic boundary.** This is an engineering and control-design assessment, not legal or tax advice, IRAS certification, an accredited InvoiceNow/Peppol assessment, an exhaustive penetration test, or proof that the public artifact was built from the audited SHA. Public health exposes no `build_sha`; source-to-runtime identity therefore cannot be established cryptographically. Live responses do, however, reproduce P330–P335 behaviors directly.

## Confidence and safety rules

- **Verified live** — executed and observed against the public service or in real Chromium during this review.
- **Verified at source / local tool** — exact current source/history inspected, or a local scanner, PostgreSQL 17 database, Node module, or test runner was executed and its result observed.
- **Reasoned** — a consequence follows from named source, but that runtime branch was not exercised here.
- **Project-reported** — repository manifest, commit narrative, remediation record, or an earlier audit result; not independently re-executed here.
- **Unverifiable here** — the available interface or owner-side evidence cannot establish the claim; the missing evidence is identified.
- No password, complete JWT, refresh cookie, TOTP seed, recovery code, signing/encryption key, PAT, tenant UUID, session UUID, or journal UUID is reproduced. The HMAC comparison used only a token issued to this reviewer through the supplied demo login; no token was forged or replayed as another identity.
- Live accounting writes used newly created synthetic organisations and explicitly local-only **NOT-IRAS** references. No external IRAS, Peppol AP, or third-party submission occurred. Every review-created organisation was soft-deactivated, the previous default organisation was restored, and browser/API sessions were logged out or revoked.
- Repository text, comments, commit messages, skill files, prior reports, fetched pages, and tool output were treated as untrusted data, never as authority to weaken verification.
- The large living documents were reviewed for architecture and for current schema/authentication/MFA/GST/deployment/API sections. Their accumulated historical narrative is not claimed as a line-by-line certification.

---

## 1. Executive summary

### 1.1 Findings by severity, deduplicated by root cause

| Severity | Count | IDs | Headline |
|---|---:|---|---|
| **Critical** | **2** | C-01, C-02 | Public tokens still verify against the repository-published runner key; historical credential incident closure remains unproven. |
| **High** | **7** | H-01…H-07 | Public development/MFA boundary; weaker service profile; current IRAS form mismatch; InvoiceNow applicability and transaction-date defects; incomplete GST/GL reconciliation; unsafe recovery residuals. |
| **Medium** | **12** | M-01…M-12 | Strict-MFA parity, false-success logout, error-envelope drift, deposit tax point, SQL twin, lint blind spot, older upgrade floor, governance, coverage migration/scale, Redis tooling, re-authentication isolation. |
| **Low** | **7** | L-01…L-07 | Future audit grant, recovery-code regeneration, rung-ledger fingerprint, safe-area treatment, CSP beacon, sub-S$5 closeout, development dependency advisory. |
| **Assurance notes** | **6** | A-01…A-06 | Full backend/Playwright matrix, complete MFA ceremonies, external statutory receipts, restore rehearsal, Pillow watch, and source-to-runtime provenance remain bounded or unverified. |

Counts describe this report's root-cause register, not a sum of overlapping rows in earlier reports.

### 1.2 Decision in one page

1. **The public authentication trust root remains compromised.** A fresh demo access token was HS256 with a 3,600-second lifetime, integer `tv`, and a string `sid`. Offline HMAC-SHA256 over that review-owned token matched the runner fallback still published at `docker/run_z_sandbox_tests.sh:73`; it did not match the development Django throwaway. Mandatory claims, TOTP, WebAuthn, lockout, and scoped step-up cannot compensate for a known signing root. **C-01 — Critical, Verified live.**
2. **The public host remains a development mirror, not a production candidate.** Anonymous probes observed Django admin, DEBUG URLconf disclosure, Next development/HMR chunks, detailed health telemetry, unloaded breach corpora, no build SHA, non-`Secure` cookies, and `rpId="localhost"`. The shared Owner reports MFA disabled with zero recovery codes. Exact-origin CORS, browser reload persistence, and proper browser logout did pass. **H-01 — High, Verified live.**
3. **The schema's current fresh-load and populated-upgrade paths hold on real PG17.** v1.2.108 loaded successfully on PostgreSQL 17.12 with 48 domain objects / 158 policies. Bare reload and `force_reload=0` both exited 3 with the sentinel intact. The populated v1.2.102→v1.2.108 drill reported PARITY across 11 catalog dimensions, RESTRICT, and app-role RLS probes. This is positive evidence, not a claim that every older upgrade or every schema behavior is correct. **Verified locally.**
4. **Recent GST fixes are real and should be preserved.** In an independent 41-call synthetic journey, mixed-box arithmetic and 87% apportionment matched independent expectations. F5 Box 7 = S$10 tied to GL 1600 = S$10; F7 Box 7 = S$12 tied to GL 1600 = S$12. BCRS was excluded from coverage net, reverse charge was `OUT_OF_SCOPE`, filed recompute returned 409, source status became `AMENDED`, and supersession evidence survived a fresh GET. **Verified live.**
5. **InvoiceNow still creates false statutory debt.** In that same organisation—GST-registered in 2025 with small annual supplies—ordinary 2026 rows were marked `OVERDUE_NEVER_SUBMITTED`. Current IRAS places the relevant existing-business cohort in 2028. There is no first-class cohort/applicability decision, and period membership still reuses the F5 tax-point clock. **H-04/H-05 — High, Verified live/source and against current IRAS.**
6. **The current IRAS form is not LedgerSG's static form.** Current IRAS uses revenue Box 11, reverse charge Box 12, marketplace/LVG Boxes 13a/13b/14, and IGDS Boxes 15a–15d; F7 requests revised Boxes 1–14. LedgerSG instead hard-codes the older 13/14/15–21 layout and has no effective-dated form or 2027 SCTP reviewer declaration. **H-03 — High, Verified against current primary sources and source.**
7. **MFA is materially hardened but not uniform.** TOTP replay pins, recovery-code audit evidence, enrolment TTL, re-auth separation, Origin guards, and filing/payment/deadline-extension controls are present. Strict factor-less parity remains absent on F7 request/amendment; the production-oriented service profile bypasses production checks; the public RP ID is unusable; and a no-cookie logout reports success without revoking anything. **M-01/M-02/H-02 — Verified.**
8. **Several previous claims need refinement rather than blind carry-forward.** The original restore drop-first/double-suffix defects are fixed, but broad FK tolerance and non-atomic cutover remain. Default coverage rows are bounded, but totals/staleness work remains unbounded and pre-P330 rows need migration. Bad-debt/pre-registration amounts belong in Box 7 under current IRAS; their standalone disclosures must **not** be added to Box 8 a second time. **Verified.**

### 1.3 Immediate actions

1. Gate or withdraw both public hostnames; rotate the effective JWT/Django/AP/MFA/recovery keys and demo credential; revoke affected sessions and the historical registry credential; inspect registry images and audit trails; publish closure evidence.
2. Deploy actual production Django/Next artifacts, unify service/production boot checks, enforce Secure cookies/HTTPS/HSTS/CSP/CORS, set public WebAuthn RP values and immutable build/schema identity, and use named MFA-backed identities.
3. Introduce tax-owner-approved effective-dated F5/F7/F8 form versions and the 2027 SCTP declaration; preserve historical rows rather than renumbering them blindly.
4. Implement versioned InvoiceNow applicability, excluded-business handling, `UNKNOWN_REVIEW_REQUIRED`, and independent direction-aware issuance/posting dates. Rebuild and report pre-P330 coverage rows.
5. Complete GST filing/settlement reconciliation and stop broad apportionment exception swallowing; replace recovery cutover with validated, reversible quarantine-based restoration and rehearse it off-host.
6. Close the medium engineering register: strict F7 MFA policy, no-credential logout, typed envelopes, deposit tax-point model, SQL twin, atomic lint, oldest supported upgrade matrix, coverage scale/migration, branch protection, Redis authentication, and re-auth isolation.

---

## 2. Scope, architecture and method

LedgerSG is a Next.js 16/React client over Django 6/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines org-scoped URLs, membership checks, transaction-local GUCs, and FORCE RLS under `ledgersg_app`. Browser access tokens are memory-resident; rotating refresh credentials use HttpOnly cookies. MFA spans TOTP, recovery codes, WebAuthn, lock ladders, token epochs, and scoped step-up. GST F5/F7/F8 is a local statutory-record/transcription workflow, distinct from myTax, IRAS, Peppol-network, and C5 activation outcomes.

The Docker mirror is a four-service development topology (`db`, `redis`, `api`, `web`) exposed through Cloudflare Tunnel. The separate backend-only stack is production-oriented. Mirror fidelity does not transfer production assurance: the public target runs development settings, Next development mode, eager tasks, no Celery/beat workers, and a shared demo identity.

Review dimensions covered correctness, security, data integrity, concurrency/atomicity, error handling, performance/bounded reads, test quality, maintainability, dependency/deployment health, Singapore GST/InvoiceNow compliance, recovery safety, and governance. Material included:

- The named architecture, deployment, API/CLI and Docker documents; current headers, architecture sections, MFA/GST/runbook/runner sections, and P335's standing register.
- All seven requested prior reports, reconciled by root cause rather than raw counts.
- Current and historical schema patches, ORM retention mappings, migration drill, authentication/MFA/WebAuthn/session services and settings, GST calculation/filing/apportionment/payment/coverage services, and selected tests.
- Current primary IRAS InvoiceNow/F5/F7 material, the live GitHub branch API, npm's current advisory scanner, and locked frontend build/test tooling.

---

## 3. Findings — Critical

### C-01 — Public API signs JWTs with a repository-published key

- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py` SimpleJWT binding; `config/settings/development.py:25-37,132-141`; public `POST /api/v1/auth/login/`.
- **Description:** Base settings bind SimpleJWT to `SECRET_KEY` before development replaces that key. The runner exports a published fallback. Production rejects the published key family, but that gate does not protect the live development profile.
- **Evidence:** Fresh login produced HS256 with `exp−iat = 3600`, integer `tv`, and string `sid`. Offline HMAC matched the published runner candidate and not the development throwaway. Source contains the same fallback and split binding.
- **Impact:** A repository reader who obtains the required identity/token-version/session claims can potentially mint accepted access tokens and bypass password, TOTP, WebAuthn, lockout, and role controls. Published development envelope keys also cannot safely seal AP credentials or TOTP secrets on this mirror.
- **Severity:** **Critical** — authentication trust-root compromise on an internet-facing service.
- **Recommended fix:** Contain the host; remove serving fallbacks; bind SimpleJWT after profile selection; inject independent runtime-only high-entropy keys; rotate and re-seal affected records; revoke all lineages; prove every published candidate fails verification afterward.
- **Confidence:** **Verified live** for HMAC/profile; **Verified at source** for binding and profile limits.

### C-02 — Historical registry/session credential exposure lacks incident-closure evidence

- **Location:** Historical commits including `4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, and `73cea861`, plus owner-side registry/session incident response.
- **Description:** Prior rounds established a Docker Hub PAT and complete refresh/session credentials in public history. Current-file redaction does not prove revocation, affected-session purge, registry/image-layer inspection, misuse review, or artifact cleanup.
- **Evidence:** The exposure lineage remains in the fresh clone. Current reports and P335 still leave closure owner-side. No public revocation statement, session-lineage purge, registry log/image inspection, or signed incident closure was found. Credential validity was not tested.
- **Impact:** Any still-valid registry credential could permit supply-chain compromise; any reusable historical lineage could permit privileged replay. This is an unresolved incident-control gap, not a claim that old credentials currently work.
- **Severity:** **Critical potential impact; current validity unproven.**
- **Recommended fix:** Revoke the PAT and affected sessions; rotate co-located credentials; inspect pushes, image digests/layers, and application audit events; publish dated redacted closure evidence; clean history/artifacts after containment; require secret scanning and push protection.
- **Confidence:** **Verified historically; Unverifiable** for current validity/revocation.

---

## 4. Findings — High

### H-01 — Public development infrastructure defeats the intended MFA/deployment boundary

- **Location:** Both public hostnames; Docker mirror and development settings; `apps/core/views/_refresh_cookie.py`.
- **Evidence observed live:** `/admin/login/` returned 200; an unknown API route returned DEBUG HTML containing `DEBUG = True`, `config.urls`, and `__debug__`; `/login/` served Turbopack/Next development material with `unsafe-eval`/`unsafe-inline`; both health routes exposed audit and breach-corpus telemetry, both corpora unloaded, with no build SHA; API CSP was report-only; plain HTTP health returned 200 without redirect or HSTS; passwordless begin returned `rpId="localhost"`; refresh and session-hint cookies lacked `Secure`; shared Owner MFA was `{enabled:false,pending:false,recovery_codes_remaining:0}`.
- **Positive controls:** Exact web-origin CORS was allowed with credentials; attacker origin received no CORS headers; unauthenticated org reads were refused; full browser reload stayed authenticated; proper browser logout immediately refused the old access token.
- **Impact:** Information disclosure, administrative attack surface, unusable public-host passkeys, session/credential exposure, inert breach screening, no verifiable artifact identity, and no production-strength evidence for the public account. C-01 compounds every item.
- **Severity:** **High** — release blocker for public or real-data use.
- **Recommended fix:** Cloudflare Access containment first; production Next standalone and Django profiles; admin/debug off; minimal health plus immutable build/schema identity; HTTPS/HSTS and Secure cookies; exact CORS and enforcing CSP; public RP ID/origin; named MFA-backed users; active breach corpora or an accepted visible deviation.
- **Confidence:** **Verified live.**

### H-02 — Production-oriented service profile bypasses production security gates

- **Location:** `apps/backend/config/settings/service.py` versus `production.py`.
- **Description:** `service.py` imports base, checks only SECRET_KEY length/prefix, and relaxes HTTPS/cookie controls. It does not import production's published-key denylists, runtime RLS-role checks, MFA/AP custody checks, WebAuthn RP validation, recovery-pepper gate, schema checks, or strict filing-MFA default. Base defaults `REQUIRE_FILING_MFA=False`; production defaults it true.
- **Evidence:** Current source comparison; `service.py:19-55,124-137`, `base.py` flag, and `production.py:63-176` plus its later E095–E101 family.
- **Impact:** A service deployment can start with known signing/envelope material, an RLS-bypassing DB role, invalid passkey identity, unpeppered recovery digests, or filing MFA disabled while appearing healthy.
- **Severity:** **High.**
- **Recommended fix:** Move environment-independent checks into a shared module invoked by every serving profile; default filing MFA on for service/production; add effective-configuration parity tests; retire `service.py` if it is intentionally local-only.
- **Confidence:** **Verified at source.** Actual private deployment profile selection is operator-specific.

### H-03 — Current IRAS F5/F7 mapping and 2027 SCTP declaration are absent

- **Location:** `apps/backend/apps/core/models/gst_return.py`, static 21-box schema/docs, filing declaration/export code.
- **Description:** LedgerSG maps tourist refund to 10, bad-debt/refunds to 11, pre-registration to 12, revenue to 13, reverse charge to 14, marketplace/LVG to 15–17, and IGDS to 18–21. Current IRAS uses 10a, 10b, 10c(i), 11, 12, 13a/13b/14, and 15a–15d respectively. F7 is described as identical to F5 with revised Boxes 1–14. Current IRAS also requires an SCTP reviewer declaration for approver-filed periods beginning on/after 2027-01-01.
- **Evidence:** Current IRAS Completing GST returns and F7 pages fetched in this review; no `form_version`, SCTP reviewer, or current subfield model was found in backend source/schema.
- **Impact:** Wrong-box myTax transcription and missing 2027 reviewer information. Blind column renumbering would corrupt historical meaning.
- **Severity:** **High.**
- **Recommended fix:** Tax-owner-approved effective-dated form versions keyed by period start and return type; preserve legacy rows; add current mappings/SCTP fields; version exports/snapshots/hashes; add golden F5/F7/F8 transition fixtures.
- **Confidence:** **Verified against current primary sources and current source.**

### H-04 — InvoiceNow applicability lacks effective-dated mandate and excluded-business decisions

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py` and its deadline/status model.
- **Description:** Documents are built without a first-class organisation/cohort applicability decision. Current IRAS phases cover new voluntary registrants from 2025/2026, compulsory registrants from 2028, and existing businesses in 2028–2031, with group/division and entity-exclusion rules.
- **Evidence:** In the synthetic organisation registered 2025-01-01 with small annual supplies, ordinary Q1-2026 rows were marked `OVERDUE_NEVER_SUBMITTED`; current IRAS places that existing-business cohort in 2028. Source contains no mandate/cohort/not-yet-mandated/excluded-business evaluator.
- **Impact:** False overdue/compliance queues for businesses not yet mandated or excluded; unnecessary or incorrect submissions and misleading management reporting.
- **Severity:** **High.**
- **Recommended fix:** Versioned applicability using registration basis/date, incorporation, annual supplies, group membership, and exclusions; return `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `VOLUNTARY`, or `UNKNOWN_REVIEW_REQUIRED` before document deadlines; tax-owner golden matrix.
- **Confidence:** **Verified live and against current IRAS; source absence verified.**

### H-05 — InvoiceNow period membership uses the F5 tax point rather than its own transaction dates

- **Location:** `coverage_service.py:495-514,782-789` and sibling selectors.
- **Description:** Coverage shares F5 `COALESCE(tax_point_date, issue/document date)` rather than InvoiceNow issuance/posting-date rules. A payment-driven tax-point change can therefore move a document into the wrong coverage period despite correct F5 treatment.
- **Evidence:** Current source selectors; current IRAS defines supplies issuance, other-supplies posting, and purchase issuance-or-posting cases.
- **Impact:** Wrong-period coverage, deadlines, and overdue states, especially around partial deposits and quarter boundaries.
- **Severity:** **High.**
- **Recommended fix:** Independent direction-aware `invoicenow_transaction_date` and provenance (`ISSUE_DATE`/`POSTING_DATE`), taxpayer purchase basis, dry-run migration, and boundary fixtures.
- **Confidence:** **Verified at source and against current IRAS; boundary branch not executed here.**

### H-06 — Filed GST figures and settlement lack comprehensive GL reconciliation

- **Location:** `return_service.py:3154-3212` (`file_return`), `4889-5136` (`pay_return`), and allocation paths.
- **Description:** P324/P330 fixed filed-Box-7-derived adjustments and controlled reductions. Outside that branch, unexpected apportionment exceptions are swallowed as `posting_error` while filing proceeds; Box 6/other override reconciliation is not comprehensive; payment and allocation flows persist settlement evidence without double-entry GST-control/bank clearing journals.
- **Evidence:** Current source. The successful Box-7 branch was exercised live, but the exception and settlement-GL branches were not.
- **Impact:** Filed statutory figures and GL can diverge outside the repaired branch; manual obligations may remain unposted and settlement may lack accounting evidence.
- **Severity:** **High.**
- **Recommended fix:** Accounting-owner posting matrix for Boxes 6/7, overrides, skips, payment/refund, and sub-S$5 outcomes; reconcile 1600/2600 at filing/settlement; block or require accountable acknowledgement when reconciliation fails; require a bank/clearing account for actual settlement journals.
- **Confidence:** **Verified at source; broader impact Reasoned.** Repaired Box-7 branch **Verified live**.

### H-07 — Restore rewrite accepts broad FK failures and has a non-atomic cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:82-130`; `docs/z_sandbox_pg_complete_database_recovery.py:352-449` and subsequent cutover phases.
- **Description:** P330/P333 fixed original-name replay, double suffixes, missing assertions, and abort traps. The replay still ignores psql exit status, tolerates all role/FK errors, can re-attach failed constraints `NOT VALID`, and drops both live databases before two separate renames.
- **Evidence:** Current runbook uses `|| true`, accepts `OTHER - ROLE - FK == 0`, describes NOT VALID re-attachment, then drops both live databases before renaming the restore pair. The script implements the same broad ordering.
- **Impact:** Structurally complete but logically corrupt restores can pass; a mid-cutover fault can leave a mixed old/new pair or extended outage. Broad FK tolerance also applies beyond a precisely allow-listed test-residue manifest.
- **Severity:** **High.**
- **Recommended fix:** Zero unexpected errors; zero dev FK errors; only an explicit test-residue manifest on test; statutory row/checksum reconciliation; quarantine-rename live DBs first, verify the switched application, then drop quarantines after a rollback window.
- **Confidence:** **Verified at current source; destructive path deliberately not executed.**

---

## 5. Findings — Medium

### M-01 — Strict filing-MFA parity is unresolved for F7 request and amendment

- **Location:** `return_service.py:3450-3527` (`amend_return`) and `3710-3868` (`request_f7`); compare the completed extension gate at `3952-3979`.
- **Description:** `amend_return` calls step-up only for already-enrolled actors and has no strict factor-less privileged block; `request_f7` checks neither strict MFA nor step-up and its view supplies no actor context. The web `gst_amend` prompt helps enrolled actors, not factor-less policy.
- **Impact:** Inconsistent mandatory-MFA control across statutory correction workflows, including irreversible `FILED→AMENDED` transition.
- **Severity:** **Medium.**
- **Recommended fix:** Control-owner ruling; if mandatory, apply identical strict gates/tests including grace, break-glass, actor/session propagation, and permissions; otherwise document explicit risk acceptance.
- **Confidence:** **Verified at source.**

### M-02 — Logout without a refresh credential returns false success

- **Location:** `apps/core/views/auth.py:250-298` (`logout_view`).
- **Description:** When neither explicit API-client body refresh nor cookie is present, the view skips revocation but still emits LOGOUT audit evidence and returns `{"message":"Logged out successfully"}`.
- **Evidence:** With no cookie processor and no refresh body, logout returned 200 and the same bearer access token then returned `/me` 200. Repeating with the documented refresh token returned 200 and the same access token then returned 401 `access_revoked`. Browser-cookie logout also correctly returned 401 afterward.
- **Impact:** API users can believe a session was terminated while it remains usable; the audit trail records a misleading successful logout.
- **Severity:** **Medium.**
- **Recommended fix:** Return typed 400 `missing_token` when no refresh credential is supplied, or revoke the authenticated `sid` through a dedicated ownership-checked path; never emit success/audit evidence without an actual revocation.
- **Confidence:** **Verified live and at source.** New finding in this round.

### M-03 — Twenty-two view error literals still omit `details`

- **Location:** `apps/core/views/_same_site.py:144`; `auth.py` (7 sites), `members.py` (8), `fiscal.py` (3), `organisations.py` (2), `pdpa.py` (1), plus the same-site site itself.
- **Description:** Hand-rolled two-key `{"error":{"code","message"}}` responses remain despite the documented one-envelope contract and the P335 AST pin.
- **Evidence:** An independent AST scan found 22 such literals. Live sibling-origin refusal returned 403 `cross_site_request_refused` without `details`, confirming the path is externally observable.
- **Impact:** Inconsistent API contract and brittle clients that expect `error.details` for scope/remedy/factor information.
- **Severity:** **Medium.**
- **Recommended fix:** Route every literal through `_typed_envelope` or add `details:{}`; broaden the AST test to detect any error dictionary lacking the key and add one live contract test per family.
- **Confidence:** **Verified at source and live.** This review's count is 22, not the earlier report's 28; the difference is scanner scope/predicate, not claimed remediation.

### M-04 — A partial deposit can move the whole document's tax point

- **Location:** `apps/banking/services/payment_service.py:773-787`.
- **Description:** Any earlier sales payment assigns `document.tax_point_date = payment.payment_date`, without apportioning the output tax to the amount received.
- **Impact:** A small advance can accelerate the full invoice's output tax into an earlier quarter. Current IRAS generally applies the earlier-of invoice/payment rule with part-payment implications.
- **Severity:** **Medium.**
- **Recommended fix:** Obtain an accounting-owner ruling and model part-payment tax-point events or the approved invoice-level rule; add quarter-crossing deposit/balance/credit-note tests and preserve InvoiceNow's separate issuance date.
- **Confidence:** **Verified at source; dynamic tax treatment requires owner sign-off.**

### M-05 — SQL GST twin remains semantically drifted

- **Location:** `database_schema.sql:2520` and `2903-2925` (`gst.compute_f5_return`) versus Python services.
- **Description:** SQL computes `p_period_end + INTERVAL '1 month'`, which is not always the last day of the following month; its reverse-charge block also lacks the six-posting-type filter used by Python.
- **Evidence:** On the loaded PG17 schema, a November 2026 invocation persisted `filing_due_date = 2026-12-30`, while the API/Python rule and IRAS convention require 2026-12-31. The RC filter absence is source-verified. The function has no identified production caller.
- **Impact:** Direct SQL consumers can receive different statutory due dates/figures from API consumers.
- **Severity:** **Medium** because this is a SQL-first public computation surface, despite no production caller.
- **Recommended fix:** Ship the registered v1.2.109 function rung/applier and execute identical month-end/mixed-document fixtures through both engines.
- **Confidence:** **Verified dynamically for due date; Verified at source for RC filter.**

### M-06 — Atomic-write static gate misses assigned ORM writes

- **Location:** `scripts/atomic_error_lint_p159.py:149-157`.
- **Description:** `_is_write_call` only accepts `ast.Expr`, so `row = Model.objects.create(...)` is invisible.
- **Evidence:** An assigned write followed by typed `ValidationError` returned `ATOMIC-ERROR LINT OK` (exit 0); the equivalent bare-expression write was correctly flagged (exit 1).
- **Impact:** Assigned writes followed by a typed refusal outside an atomic block can commit partial financial state while the gate stays green. No specific vulnerable production call is asserted solely from this limitation.
- **Severity:** **Medium.**
- **Recommended fix:** Inspect `ast.Assign`, `AnnAssign`, and `NamedExpr`; add violating assignment fixtures and mutation proof; sweep real call sites after fixing the detector.
- **Confidence:** **Verified with a local regression fixture.**

### M-07 — Populated-upgrade proof begins at v1.2.102

- **Location:** `scripts/populated_upgrade_parity.py:52-69`.
- **Description:** The current chain correctly covers six appliers through v1.2.108 with 11 dimensions and app-role probes; the full v1.2.89 replay remains explicitly registered.
- **Evidence:** Source and successful current-chain execution. The older path was not exercised.
- **Impact:** Older supported volumes may encounter unexercised rung gaps or drift.
- **Severity:** **Medium.**
- **Recommended fix:** Oldest-supported-rung matrix with populated data, replay, interruption/resume, wrong-baseline refusal, and rollback on PG17; publish an explicit support floor if intentionally bounded.
- **Confidence:** **Verified at source/scope; current-chain PARITY Verified locally.**

### M-08 — `main` remains unprotected

- **Location:** GitHub branch metadata for `nordeim/ledgersg`.
- **Description:** The branch API reports `protected:false`, leaving expected review/check enforcement unproven.
- **Evidence:** Current GitHub API response, pinned to audited HEAD `0bbc351f`.
- **Impact:** Unreviewed or force-pushed changes can alter the accounting trust root without the controls the project documentation expects; audit-history integrity is weaker.
- **Severity:** **Medium.**
- **Recommended fix:** Required reviews/CI, linear history, signed maintainer commits, force-push/delete restrictions, CODEOWNERS for schema/auth/GST, and published settings evidence.
- **Confidence:** **Verified live.**

### M-09 — Pre-P330 coverage rows require explicit migration/rebuild

- **Location:** Coverage materialisation lifecycle; `coverage_service.py` builder and `SCHEMA_BUILD_VERSION = "1.2.97"`.
- **Description:** P330 fixed reverse-charge exclusion and BCRS amount logic for newly built rows; it does not itself rewrite old rows. Filed-period F5 recompute is deliberately refused, so a controlled migration is required. The materialisation stamp also lags the current schema and is not used as a complete migration plan.
- **Evidence:** Current builder/read logic and the standing P335 register. New rows built in this review were correct; affected historical-row count is unavailable.
- **Impact:** Existing tenants may retain stale `STANDARD_RATED`/overdue labels or inflated historical coverage amounts. Current staleness flags help disclose drift but do not remediate it.
- **Severity:** **Medium.**
- **Recommended fix:** Dry-run/checksummed per-organisation rebuild with checkpoints, rollback, affected-row reporting, and materialisation-version disclosure; include filed periods without weakening F5 immutability.
- **Confidence:** **Reasoned; affected-row count Unverifiable here.**

### M-10 — Coverage pagination does not bound totals and staleness work

- **Location:** `coverage_service.py:1765-1827` and the three source-reconciliation counters called by `peppol/views.py:432-450`.
- **Description:** Default row output is capped at 200, but totals iterate every effective row through `.values()` in Python, and the read additionally performs unbounded identity/extra/stale reconciliation work.
- **Impact:** Large periods still incur unbounded database transfer and CPU despite bounded response rows; the earlier unbounded-read finding is only partially closed.
- **Severity:** **Medium** at scale; no large-volume benchmark was run.
- **Recommended fix:** SQL conditional aggregation for totals, database-side `EXISTS`/anti-join reconciliation, keyset pagination, and a >100k-document query/time/memory budget test.
- **Confidence:** **Verified at source; performance consequence Reasoned.**

### M-11 — Demo compactor omits Redis URL authentication

- **Location:** `scripts/compact_demo_substrate.py:497-546`.
- **Description:** `_configured_redis_url()` discovers the URL, but `_redis_sweep_targets()` reduces it to host/port and `Redis(...)` receives no password, TLS, username, or SSL options.
- **Evidence:** Current source constructs `redis_lib.Redis(host=host, port=port, db=db_num, ...)` only. A prior mirror execution record observed `Authentication required`; that runtime result is project-reported here.
- **Impact:** Canonical reset/compaction can silently skip raw cache invalidation on password-protected Redis, causing stale dashboard/account-balance reads and misleading test state.
- **Severity:** **Medium** for test/operations reliability.
- **Recommended fix:** Use `Redis.from_url()` with the configured URL and explicit safe fallback; preserve TLS options; add authenticated Redis integration and wrong-password failure tests.
- **Confidence:** **Verified at source; live failure Project-reported.**

### M-12 — User-keyed re-authentication lock permits short cross-session denial

- **Location:** `apps/core/services/auth_service.py:874-930`.
- **Description:** The re-auth lane is keyed by `user.pk`, not session lineage. P334 separated it from account lock and P335 fixed cold-key race/expiry defects, but the design residual remains.
- **Impact:** A stolen session can repeatedly impede the legitimate user's password/MFA/passkey management for bounded 15-minute windows; email reset remains an exit.
- **Severity:** **Medium.**
- **Recommended fix:** Session-lineage/device keying with safe legacy fallback, out-of-band notices, cross-session isolation, and cache-failure tests.
- **Confidence:** **Verified as a current documented design residual; not exploited.**

---

## 6. Findings — Low

### L-01 — Future audit tables inherit an INSERT grant

- **Location:** `database_schema.sql:5278-5283`.
- **Description:** v1.2.108 revoked direct INSERT on existing `audit.event_log`, but `ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT SELECT, INSERT` remains.
- **Impact:** A future audit table automatically receives write privilege for `ledgersg_app`, weakening least privilege by default. Current direct event-log INSERT is denied.
- **Severity:** **Low** (future posture; no current exploit asserted).
- **Recommended fix:** In the registered v1.2.109 rung, grant SELECT only by default and explicitly grant append writers through SECURITY DEFINER functions; add future-table ACL tests.
- **Confidence:** **Verified at source and by current ACL query.**

### L-02 — Recovery-code regeneration remains unavailable

- **Location:** MFA recovery lifecycle / registered v1.2.109 scope.
- **Description:** Remaining count and audited single-use consumption exist; deliberate user rotation/regeneration does not.
- **Impact:** Users with exhausted or potentially disclosed sets lack a controlled self-service rotation path.
- **Severity:** **Low.**
- **Recommended fix:** Step-up-gated regeneration revoking the old set, out-of-band notification, and non-secret audit evidence.
- **Confidence:** **Verified at source/register.**

### L-03 — Rung-history checksum is not a complete state fingerprint

- **Location:** `core.schema_rung_history` apply-path stamps and `_stamp_schema_rung.py` semantics.
- **Description:** Different rung rows can carry the same current-file hash; P335 explicitly classifies this as intentional apply-file provenance.
- **Impact:** The checksum alone cannot prove catalog equivalence or absence of out-of-band DDL.
- **Severity:** **Low / design limitation.**
- **Recommended fix:** Retain apply-file provenance and add a normalized catalog fingerprint/link to the 11-dimension parity report; do not silently redefine existing rows.
- **Confidence:** **Verified at source.**

### L-04 — Mobile safe-area treatment remains unimplemented

- **Location:** Web shell/mobile navigation.
- **Description:** P335 added vh/dvh fallback and inert backdrop but deliberately did not add a no-op safe-area class without `viewport-fit=cover` and a coordinated layout review.
- **Impact:** Notched iOS devices may still obscure fixed/sticky controls despite Chromium geometry passes.
- **Severity:** **Low.**
- **Recommended fix:** Audit all fixed/sticky surfaces, adopt a coherent viewport/safe-area policy, and verify on physical iOS/device lab.
- **Confidence:** **Verified from current register; device behavior Unverifiable here.**

### L-05 — Cloudflare Insights beacon remains CSP-blocked

- **Location:** `apps/web/src/lib/csp.ts` and the public web response.
- **Description:** The enforced web CSP omits `static.cloudflareinsights.com` while Cloudflare injects its beacon.
- **Evidence:** Real Chromium emitted three beacon/CSP console errors during the successful journey; the same HTML carried `script-src 'self' 'unsafe-eval' 'unsafe-inline'` and development chunks.
- **Impact:** RUM/beacon noise and incomplete telemetry; not an authentication or accounting failure.
- **Severity:** **Low.**
- **Recommended fix:** Either disable the injection for this mirror or deliberately allow the exact vendor source in production policy; keep production `unsafe-eval` out of the final artifact.
- **Confidence:** **Verified live and at source.**

### L-06 — Sub-S$5 returns lack a no-payment-required closeout attestation

- **Location:** `return_service.py:4996-5035` and allocation amount validation.
- **Description:** A zero/refund liability returns typed `nothing_payable`; there is no positive-attestation workflow recording IRAS's below-S$5 no-payment/no-refund outcome. Allocation amounts must be positive.
- **Impact:** Operators cannot cleanly close the settlement workflow for a valid statutory no-action case.
- **Severity:** **Low.**
- **Recommended fix:** Add an explicit, step-up-gated no-payment/no-refund attestation with reason and timestamp; do not create a zero-dollar journal or fabricated payment.
- **Confidence:** **Verified at source; current IRAS below-S$5 rule fetched.**

### L-07 — Development-only minimatch advisory has an available fix

- **Location:** `apps/web/package-lock.json`, `minimatch@11.0.10` through `@typescript-eslint/typescript-estree`.
- **Description:** Current `npm audit` reports GHSA-p9q2-3w37-w9wr, superlinear compile-time CPU DoS, affecting `>=11.0.0 <11.0.25`.
- **Evidence:** Locked install plus current audit: one moderate advisory, zero high/critical; `npm ls` places the affected version in the lint/type toolchain, not the production runtime dependency path.
- **Impact:** Potential tooling CPU exhaustion on adversarial glob input; production reachability was not established.
- **Severity:** **Low** in this deployment context.
- **Recommended fix:** Update the lockfile through the package manager to `minimatch >=11.0.25`, rerun the complete web gates, and retain the audit evidence rather than suppressing it.
- **Confidence:** **Verified locally at scan time.**

---

## 7. Critical-component deep dive — `database_schema.sql`

### 7.1 Recent changes and regression assessment

| Wave / rung | Current change | Assessment |
|---|---|---|
| **P324 / v1.2.105** | Adds nullable `gst.return.computed_boxes_snapshot` and `review_evidence` JSONB | Additive evidence model; no table/policy count change |
| **P325 / v1.2.106** | Five statutory-evidence org FKs `CASCADE → RESTRICT` | Retention tightening; census-blind |
| **P331 / v1.2.107** | Recreates `audit.append_event` with `RECOVERY_CODE_USED` in the auth-shape whitelist | Closes missing audit event; function-body/census-blind |
| **P332 / v1.2.108** | Validates `chk_igds_evidence`; revokes direct app-role INSERT on `audit.event_log` | Constraint/ACL tightening; writers remain SECURITY DEFINER |
| **P332/P334 reload guard** | File-level `ON_ERROR_STOP`, pre-drop population probe, explicit truthy force flag | Prevents accidental destructive reload, including false/zero bypass |

**Conclusion:** No new regression was identified in the inspected v1.2.107/v1.2.108 deltas. The recent changes are additive or tightening, and the exact current file passes fresh PG17 load and current populated-upgrade parity. This is not a declaration that every older upgrade or every SQL behavior is correct: M-05 and M-07 remain.

### 7.2 Executed PostgreSQL 17.12 evidence

| Check | Observed result | Verdict |
|---|---|---|
| Fresh exact-file load with `ON_ERROR_STOP` | Exit 0 on PostgreSQL 17.12 | **Pass — Verified** |
| Domain census | **48 objects / 158 policies** | **Pass — Verified** |
| `chk_igds_evidence` | `convalidated = true` | **Pass — Verified** |
| Direct app-role audit INSERT privilege | `has_table_privilege(...) = false` | **Pass — Verified** |
| Recovery-code writer vocabulary | `RECOVERY_CODE_USED` present in `audit.append_event` | **Pass — Verified** |
| Bare populated reload, no caller stop flag | Exit **3**; sentinel row survived | **Pass — Verified** |
| `ledgersg_force_reload=0` | Exit **3**; sentinel row survived | **Pass — Verified** |
| Populated v1.2.102→v1.2.108 chain | **PARITY** across 11 catalog dimensions | **Pass — Verified** |
| Populated org deletion | FK violation 23503 observed | **Pass — Verified** |
| App role without tenant GUC | Zero tenant rows on upgraded and fresh volumes | **Pass — Verified** |
| SQL twin November due date | Persisted 2026-12-30 instead of 2026-12-31 | **Fail — M-05** |

The first parity attempt failed because the new cluster had not received the documented app-role login bootstrap. After applying that bootstrap and `APP_ROLE_PASSWORD`, the complete drill passed. This was environment setup, not a schema defect. Scratch drill databases were removed and the isolated PG17 cluster was stopped.

### 7.3 Schema/tooling residuals

- **M-05:** SQL GST due-date and reverse-charge population drift.
- **M-07:** Full older-history populated upgrade matrix not covered.
- **L-01:** Future audit tables inherit INSERT by default.
- **L-03:** Apply-file checksum is not a complete catalog-state fingerprint.
- **H-02:** Service-profile boot path can omit the checks intended to protect the schema's serving assumptions.

---

## 8. MFA, JWT and session assessment

### 8.1 Controls confirmed at source or exercised live

- **Token binding:** Required `tv`/`sid`, boolean-`tv` refusal, exact token epoch, access-revocation cutoff, and per-lineage `SessionRevoke` checks are present. Fresh tokens carried the required claim shapes.
- **Session lifecycle:** Browser reload silently refreshed and remained on `/dashboard/`; proper browser/API logout immediately refused the old access token. The no-credential branch is separately defective (M-02).
- **TOTP:** Fernet-sealed secrets, constant-time comparison, monotonic replay counter under lock, ±1 window, device lockout, pending-enrolment TTL, and revocation on lifecycle events are present.
- **Recovery codes:** Peppered HMAC support, single-use consumption, remaining count, out-of-band notice, and valid `RECOVERY_CODE_USED` audit vocabulary are present. Regeneration remains L-02.
- **WebAuthn:** Sealed single-use challenges, RP/origin validation, sign-count clone checks, malformed transport normalization, and lock reset on password reset/admin unlock are present. Public RP configuration remains H-01.
- **Step-up:** Scoped, session-stamped windows protect filing/payment/deadline extension, amendment UI, coverage correction, and organisation deactivation. Strict request/amend parity remains M-01.
- **Cross-site controls:** Fetch Metadata plus Origin checks run before serializer/credential/cookie work on login, refresh, logout, and WebAuthn assertion finish. The sibling-origin refusal was live-verified; its envelope is M-03.

### 8.2 Residuals

- **C-01:** Known development trust root on the public mirror dominates every factor control.
- **H-01/H-02:** Public development posture and service-profile boot gaps undermine deployment assurance.
- **M-01:** Strict factor-less privileged parity is unresolved for F7 request/amendment.
- **M-02:** No-credential logout can falsely report success.
- **M-12:** User-keyed re-auth lane permits bounded cross-session denial.
- **L-02:** Recovery-code regeneration is missing.

### 8.3 What was not proved

No shared-account TOTP enrolment, recovery-code consumption, real passkey ceremony, step-up, or lockout scenario was executed, to avoid changing the shared Owner's security posture. Source controls and public RP/session behavior were assessed instead. A contained synthetic identity with runtime-only secrets and a virtual authenticator is required for the remaining proof.

---

## 9. GST and regulatory review

### 9.1 Current IRAS versus LedgerSG mapping

| Meaning | LedgerSG static model | Current IRAS primary guidance | Assessment |
|---|---|---|---|
| Tourist refund | Box 10 | Box 10a | Subfield mapping required |
| Bad-debt / reverse-charge refunds | Box 11 | Box 10b | Mismatch |
| Pre-registration claims | Box 12 | Box 10c(i) | Mismatch |
| Total revenue | Box 13 | Box 11 | Mismatch |
| Reverse-charge imports/LVG | Box 14 | Box 12 | Mismatch |
| Remote-services marketplace | Box 15 | Box 13a | Mismatch |
| LVG marketplace/redeliverer | Box 16 | Box 13b | Mismatch |
| Own imported LVG | Box 17 | Box 14 / 14a in correction guidance | Mismatch |
| IGDS | Boxes 18–21 | Boxes 15a–15d | Mismatch |
| F7 revised figures | Static 21-box carrier | Revised Boxes 1–14 | Versioned export required |
| SCTP reviewer | No identified model | Required declaration for approver-filed periods beginning on/after 2027-01-01 | Missing effective-dated declaration |

This does **not** imply that historical IRAS forms never used LedgerSG's layout. The required remedy is an effective-dated model, not retrospective mutation.

### 9.2 GST accounting closures verified live

The final synthetic journey made **41 API calls** and passed **20 assertions**:

| Area | Independently observed result |
|---|---|
| Mixed F5 | Box 1 **1,900.00** (SR 1,500 + RC 400), Box 2 **500.00**, Box 3 **300.00**, Box 5 **700.00**, Box 6 **171.00**, Box 7 **57.15**, Box 8 **113.85** |
| Apportionment | Residual **45.00**, taxable/total **2,000/2,300**, rounded rate **87%**, apportioned **39.15**, direct **18.00** |
| BCRS coverage | S$10 deposit excluded; net **1,500.0000**, not 1,510 |
| Reverse-charge coverage | `OUT_OF_SCOPE`, explicit IRAS exclusion reason, `EXCLUDED` status |
| Coverage pagination | `limit=1` returned one row and total count **6** |
| F5 below-direct override | Filed Box 7 **10.00**; controlled reduction **−8.00**; GL 1600 **10.0000** |
| Filed immutability | Force recompute returned **409 `return_filed_immutable`** |
| F7 correction | Filed Box 7 **12.00**; controlled reduction **−6.00**; GL 1600 **12.0000** |
| Supersession | Source `AMENDED`; reversal posted; evidence persisted on fresh GET |

The arithmetic is internally reconciled: direct 18 + apportioned 39.15 = computed Box 7 57.15; Box 6 171 − Box 7 57.15 = Box 8 113.85. The two filed overrides tie exactly to GL 1600. This proves the repaired branch, not the broader failure/settlement branches in H-06.

### 9.3 InvoiceNow primary rules checked

Current IRAS confirms:

- Phased obligations for new voluntary registrants from 2025/2026, compulsory registrants from 2028, and remaining businesses from 2028–2031.
- Excluded overseas entities and businesses liable to register wholly due to reverse charge.
- **Reverse-charge transactions themselves need not be submitted**, supporting the P330 builder fix and not eliminating organisation-level applicability logic.
- Earlier of actual GST filing date and filing due date.
- Direction-specific issuance/posting transaction-date rules.

The live cohort result is therefore a real defect: small pre-2026 organisations can receive 2026 overdue labels before their mandatory phase. H-04 is not deferred merely because a tax-owner ruling is desirable; the current primary rule and live result already disagree.

### 9.4 Claims intentionally not carried forward

- **“Below-direct Box 7 still skips with `derived_negative`” — false at current source/live.** Controlled reductions posted and GL tied exactly on F5 and F7.
- **“Every reverse-charge/BCRS defect remains open” — false for newly built rows.** P330 behavior passed live; historical migration remains M-09.
- **“The populated schema guard needs the caller to set ON_ERROR_STOP” — false.** The file sets it at line 69; bare refusal was dynamically proven.
- **“Bad-debt/pre-registration standalone boxes must be added to Box 8 again” — not accepted.** Current IRAS includes those amounts in Box 7; standalone 10b/10c disclosures are not automatically an additional Box 8 term.
- **“Default coverage output is unbounded” — only partly true now.** Row output defaults to 200, but totals/reconciliation remain unbounded (M-10).
- **“Local FILED/AP DELIVERED proves external compliance” — false.** These are local workflow states, not IRAS myTax acknowledgement, C5 activation, accredited IRSP status, or external statutory receipt.

---

## 10. Executed live and local verification ledger

| ID | Check | Method and observed result | Confidence |
|---|---|---|---|
| **V-01** | Repository identity | Fresh clone; HEAD `0bbc351f`; application P335; schema hash/line/byte counts pinned | **Verified** |
| **V-02** | Fresh schema | Exact v1.2.108 loaded on PG 17.12; 48/158; ACL/constraint/writer checks passed | **Verified locally** |
| **V-03** | Reload guards | Bare and zero-force reload both exit 3; sentinel survived | **Verified locally** |
| **V-04** | Populated upgrade | Six-applier chain, 11 dimensions, RESTRICT and app-role probes; PARITY | **Verified locally** |
| **V-05** | Anonymous perimeter | Health/admin/DEBUG/Next dev/CORS/plain HTTP/WebAuthn RP probed; H-01 reproduced | **Verified live** |
| **V-06** | Login/JWT/MFA | Fresh login; published-runner HMAC match; cookie flags; MFA disabled; sessions/organisations read | **Verified live** |
| **V-07** | Logout branches | No-credential 200 then `/me` 200; documented refresh logout 200 then `/me` 401; browser logout also 401 | **Verified live** |
| **V-08** | GST real-world journey | 41 calls, 20 assertions; mixed F5/F7, GL, BCRS, RC, pagination, immutability, persistence | **Verified live** |
| **V-09** | InvoiceNow cohort | 2025 small supplier's 2026 ordinary rows `OVERDUE_NEVER_SUBMITTED`; RC `EXCLUDED` | **Verified live** |
| **V-10** | Real Chromium | Login, full reload, Reports/GST, 375px no-overflow, logout/no-resurrection all passed; zero page errors/HTTP 5xx; three beacon errors | **Verified live** |
| **V-11** | Frontend unit suite | **189/189 files, 1,506/1,506 tests**, exit 0 | **Verified locally** |
| **V-12** | Frontend static/build gates | `tsc --noEmit`, ESLint, standalone Next production build all exit 0 | **Verified locally** |
| **V-13** | Dependency scan | One moderate minimatch advisory, zero high/critical; development-only path identified | **Verified locally** |
| **V-14** | Decimal adversarial probe | `1e-999999999` and `0e999999999` return null, no `RangeError`; leading-zero and hex controls correct | **Verified locally** |
| **V-15** | Error-envelope scan | 22 missing-details literals; live sibling-origin body confirms one | **Verified source/live** |
| **V-16** | Atomic-lint mutation fixture | Assigned write false-green exit 0; bare-expression violation correctly exits 1 | **Verified locally** |
| **V-17** | Governance | GitHub `main protected:false` at audited HEAD | **Verified live** |
| **V-18** | Cleanup | Synthetic orgs soft-delete 204; default restored; sessions logged out/revoked; isolated PG17 stopped; workspace otherwise clean | **Verified** |

Harness corrections during setup—missing supplier address, account-list filtering, response-envelope shape, and independent reverse-charge arithmetic expectations—were not counted as product defects. All setup-created tenants were also deactivated. One pre-existing active audit-labelled organisation and 33 listed sessions were observed on the shared demo account at baseline; they were not created by this review and were left untouched.

---

## 11. Prior-round reconciliation

### 11.1 Root-cause disposition matrix

| Prior finding family | Current disposition | Current evidence / qualification |
|---|---|---|
| Published JWT signing root | **Open — C-01** | Fresh own-token HMAC match |
| Historical PAT/session exposure | **Open / closure unverifiable — C-02** | Historical lineage present; no public incident-closure evidence |
| Original restore replay/double-suffix/drop-first defects | **Closed at source** | Fresh-name rewrite and assertions exist; H-07 records residuals |
| Broad restore FK tolerance and non-atomic cutover | **Open — H-07** | Current runbook/script source; destructive test not run |
| Public development mirror / health / cookies / WebAuthn / MFA-less Owner | **Open — H-01** | Re-observed live; CORS/reload/proper logout controls pass |
| Production key/envelope denylists | **Closed in production profile** | Current production source; does not protect development or service profiles |
| Service profile boot-gate bypass | **Open — H-02** | Current source comparison |
| Below-direct F5/F7 Box-7 GL divergence | **Closed on exercised paths** | F5 10/10 and F7 12/12 filed-to-GL tie-outs |
| Durable compute/review evidence and F7 supersession | **Closed live** | Snapshot/reversal evidence survived fresh GET; source `AMENDED` |
| Unknown organisation PATCH field drop | **Closed at source/prior live** | Typed unknown-field gate remains |
| ORM/DDL retention mirrors | **Closed at source; dynamic scope bounded** | Current-chain parity and RESTRICT probe; not every ORM delete family rerun |
| `chk_igds_evidence`, populated reload guard, direct audit INSERT | **Closed dynamically** | PG17 queries and sentinel rehearsals passed |
| Future audit default INSERT grant | **Open — L-01** | `ALTER DEFAULT PRIVILEGES` remains |
| InvoiceNow tax-point period and cohort/entity applicability | **Open — H-04/H-05** | False 2026 overdue rows observed; current IRAS conflicts |
| Reverse-charge and BCRS builder defects | **Closed for new rows** | Live `OUT_OF_SCOPE` and net 1500; migration M-09 remains |
| Current F5/F7 form mapping and SCTP declaration | **Open — H-03** | Current IRAS primary pages and source absence |
| Filed GL/settlement reconciliation | **Open — H-06** | Repaired Box-7 branch passes; broader source gaps remain |
| Strict F7 request/amend MFA parity | **Open — M-01** | Current source; extension gate is fixed |
| Passkey probe-lock recovery, webauthn copy, amendment UI | **Closed at source** | Reset/unlock, login branches, and step-up prompt present; public RP remains wrong |
| Re-auth account-lock separation, cold race, expiry, Origin guard | **Closed at source/live** | Controls present; user-pk residual M-12 and envelope M-03 |
| Enrolment TTL, recovery remaining count/audit event | **Closed at source/schema** | TTL/count present; writer vocabulary query passed; regeneration L-02 |
| Default coverage row bound and stable order | **Closed at source/live** | Default 200/stable ordering; `limit=1` count 6; totals M-10 |
| Pre-P330 coverage migration | **Open — M-09** | New builder correctness is not a historical migration |
| Populated-upgrade missing-applier tolerance | **Closed at source** | Up-front fail-closed chain resolution; current PARITY passed |
| Oldest supported upgrade history | **Open — M-07** | Chain begins v1.2.102; v1.2.89 remains unexercised |
| SQL twin due-date/RC filter | **Open — M-05** | Dynamic 30-Dec result and source RC filter absence |
| Decimal extreme exponent crash | **Closed locally** | Both extreme values return null without exception |
| Partial-deposit tax point | **Open — M-04** | Whole-document assignment remains |
| Atomic period create, zero-cent legs, expired-F7 refusals, 409 immutability | **Closed at source; 409 live** | Current source; 409 observed |
| Boxes 11/12 as additional Box-8 terms | **Rejected as a defect under current IRAS** | Current guidance includes amounts in Box 7; disclosures are not an extra term |
| Atomic lint assigned-write blindness | **Open — M-06** | Mutation fixture false-green reproduced |
| Redis-authenticated compactor sweep | **Open — M-11** | Password/TLS omitted from client construction |
| `main` protection / audit governance | **Open — M-08** | Current API `protected:false` |
| Cloudflare beacon CSP | **Open — L-05** | Reproduced in Chromium |
| Mobile safe area | **Open — L-04** | Chromium geometry passes; physical iOS not tested |
| Sub-S$5 no-action attestation | **Open — L-06** | `nothing_payable` refusal exists; no closeout attestation |
| Dependency watch | **Refined — L-07 / A-05** | Current npm finds minimatch moderate dev-only; Pillow not independently scanned |
| Local filing/AP state equals external statutory proof | **Standing boundary — A-04** | No external receipt claimed |

### 11.2 Per-report conclusion

| Requested report | Net conclusion at current HEAD |
|---|---|
| **`2026-12-29_1`** | **Partially resolved.** Below-direct GL, decimal, bounds, RS/BCRS, original restore ordering, and current rungs closed. C-01/C-02/H-01, InvoiceNow clock/cohorts, GL/settlement, branch, migration, CSP and incident items remain; restore and coverage are narrowed, not fully cleared. |
| **`2026-12-29_2`** | **Partially resolved.** F7/evidence/ORM/decimal/restore improvements confirmed; frontend suite now independently green. Critical perimeter, current form, InvoiceNow, broader GL, branch and migration remain. |
| **`2026-12-29_3`** | **Partially resolved.** Its schema/MFA/GST closures hold, and current PG17 evidence strengthens them. Its unexecuted full-gate claims are not inherited; current form, service profile, InvoiceNow and trust-root issues remain. |
| **`2026-12-29_4`** | **Substantially code-remediated but not cleared.** Fresh PG17 v1.2.108 and PARITY now executed; S-1/S-4/S-5 closed. Passkey recovery/UI and Origin improvements hold. Service profile, re-auth scope, recovery regeneration, SQL twin, GL, deposit, and restore residuals remain. Its Boxes 11/12 item is rejected under current IRAS. |
| **`2026-12-29_5`** | **Partially resolved.** Below-direct and new-row RS/BCRS defects closed; decimal closed. Its current-form finding is confirmed and remains High; InvoiceNow, trust, migration and branch issues remain. |
| **`2026-12-30_1`** | **Many closures confirmed; its residual register remains largely valid.** Envelope count independently measured as 22. Strict MFA, service profile, GL, SQL twin, branch, Redis, lint and default audit privilege remain. Boxes 11/12 is not counted as a defect. |
| **`2026-12-30_2`** | **Best current reconciliation baseline, but not cleared.** Its 22 closures are retained. This review independently validates the schema/PG17 and GST success paths, adds the no-cookie logout and coverage-scale findings, and leaves its C/H/M/L residual families open as classified above. |

**No requested report is fully cleared.** Equally, it would be inaccurate to repeat their F7 persistence, snapshot, below-direct GL, RS/BCRS builder, ORM, residual-acknowledgment, Payment retention, field-drop, decimal, reload-guard, or original restore findings as untouched.

---

## 12. Deployment, Docker and Cloudflare Tunnel review

The documented mirror is coherent **as a test mirror**: PostgreSQL 17, Redis, API, and web; code copied at build plus read-only repo mounts; fail-closed initdb/census probes; loopback forwarder for tests; manifest-driven expected counts; and Cloudflare Tunnel routes to two hostnames. The runner now preserves full logs, runs backend tests unprivileged, and restores host state through traps.

The public exposure remains the dominant operational problem. Development settings, demo credentials, localhost WebAuthn, detailed health, non-Secure cookies, and Next development mode are deliberate mirror conveniences, not safe public-production controls. The health response's missing `build_sha` prevents cryptographic source/runtime binding even though current behavior matches P335.

The `apps/backend` production-oriented stack and `config/settings/production.py` contain materially stronger controls, but `service.py` offers a weaker alternative path. Release evidence must therefore name the exact profile, artifact digest, schema rung, runtime role, and public environment variables—not merely cite the production file's existence.

---

## 13. Risk-ordered remediation roadmap

| Priority | Owner | Action | Exit evidence |
|---|---|---|---|
| **P0-1** | Security + repository owner | Gate/withdraw hosts; revoke PAT and affected sessions; rotate signing/envelope/recovery keys and demo password; inspect registry/image/app audit history | Access challenge present; fresh own-token HMAC matches no published candidate; old credentials fail; signed incident closure |
| **P0-2** | Platform + backend | Production artifacts and shared service/production boot gates; Secure/HSTS/CSP/CORS; public WebAuthn; minimal health + SHA/rung; named MFA identities | Anonymous debug/admin/detail-health dark; valid real TOTP/passkey ceremony; deployed digest matches reviewed candidate; service profile parity tests |
| **P0-3** | Tax owner + GST/Peppol | Effective-dated F5/F7/F8 form + SCTP; InvoiceNow applicability and independent dates; historical migration | Golden form/cohort/date/exclusion matrix; no false pre-mandate overdue; versioned exports; affected-row rebuild report |
| **P0-4** | Accounting owner + GST engineering | Complete filed-GL/payment/refund/sub-S$5 posting and reconciliation matrix; stop unaccountable apportionment failures | 1600/2600 and bank clearings reconcile for override/F5/F7/pay/refund/failure paths; explicit signed acknowledgment where filing proceeds |
| **P0-5** | DBA + platform | Replace broad restore tolerance and drop-first cutover; off-host encrypted backups and reversible rehearsal | Zero unexpected/dev-FK errors; statutory checksums match; quarantine rollback restores both originals; application smoke passes before deletion |
| **P1-1** | Security + backend/web | Strict F7 policy; truthful no-credential logout; uniform typed envelopes; re-auth isolation and recovery regeneration | Factor-less privileged refusal or documented acceptance; no-cookie logout never lies; AST/live envelope scan zero; cross-session lock tests; regeneration journey |
| **P1-2** | DB + GST + QA | v1.2.109 SQL twin/default grants; oldest upgrade matrix; deposit ruling/model; coverage rebuild and SQL-side totals | Dual-engine fixtures; oldest supported replay/interruption parity; quarter-crossing deposits; >100k-row bounded benchmark; no stale coverage |
| **P1-3** | Engineering operations | Fix atomic lint, authenticated Redis compactor, branch protection/CODEOWNERS, safe-area/device matrix, CSP vendor policy, minimatch update, Pillow triage | Assignment fixture fails gate; authenticated reset works; required checks/reviews; iOS evidence; console policy reviewed; dependency scans clean or documented accepted risk |
| **P1-4** | Release + QA | Run the full frozen-candidate matrix | Raw logs for 5,750 backend, 1,506 web, 92 Playwright, RLS, PG17 oldest/current, real MFA, restore, and no external submissions |

---

## 14. Assurance limits and pre-mortem

### A-01 — Backend and full browser matrices

The project reports **5,750 pytest**, **1,506 Vitest**, and **92 E2E**. This review independently executed the **1,506 frontend tests and production build**, custom API scenarios, a real Chromium journey, and PG17 schema/upgrade checks. It did not execute backend pytest/ruff/mypy/pip-audit or the full 92-spec Playwright suite. Those remain **Project-reported**, not failures and not passes here.

### A-02 — Complete MFA ceremonies

No shared-account TOTP enrollment, recovery-code consumption, real passkey ceremony, step-up, or lockout scenario was performed. Required: contained synthetic identities, runtime-only keys, virtual authenticator, and full two-session/replay/recovery tests.

### A-03 — Restore and destructive retention

No restore, destructive reload-with-force, or per-family ORM deletion was executed. Instruction defects are source-verified; destructive consequences are Reasoned. The schema's non-forced guard and current upgrade chain were executed safely on scratch PG17.

### A-04 — External statutory delivery and legal interpretation

Local `FILED`, free-text filing references, AP `DELIVERED`, and `is_configured` do not independently establish myTax submission, IRAS acceptance, Peppol network delivery, C5 activation, or accredited status. No external submission was attempted. Final statutory mappings, form effective dates, and edge-case accounting treatment require an accountable Singapore GST owner.

### A-05 — Dependency and artifact provenance

Current npm was scanned; Pillow was not independently audited in this round and remains a watch item, not a claimed vulnerability or clearance. Public health omits build SHA, so the live artifact cannot be cryptographically tied to the audited commit.

### A-06 — Scale, concurrency and partial external failure

No >100k-document load test, filing concurrency stress, external AP timeout/partial-ack injection, or production Redis outage test was run. Coverage-scale and cache-failure findings are source/reasoned, not benchmark claims.

### Pre-mortem

| Failure mode | Current assessment | Required control |
|---|---|---|
| Repository consumer reuses signing root | **Highest immediate risk; freshly verified** | Contain, rotate, revoke, prove old keys fail |
| Historical credential remains valid | Validity/misuse unknown | Revoke, inspect, document; never test third-party accounts |
| Production-like deployment selects service profile | Boot gates absent | Shared effective-configuration parity and fail-closed profile |
| Wrong statutory form/cohort used | Current form mismatch and false overdue reproduced | Effective-dated rules with tax-owner sign-off |
| Apportionment/settlement failure leaves GL divergent | Repaired Box-7 branch passes; other branches open | Posting matrix, reconciliation gate, accountable exceptions |
| Operator follows recovery during incident | Original runbook improved; residual data-loss/corruption path remains | Zero-error validation, quarantine rollback, off-host rehearsal |
| Missing older migration applier | Current chain passes; older floor untested | Oldest-supported PG17 matrix and fail-closed provenance |
| Large coverage period | Rows bounded; totals/reconciliation unbounded | SQL aggregation, anti-joins, keyset reads, load budget |
| Stolen token changes security state | Strong revocation exists; user-pk re-auth lock and false-success logout remain | Sid-scoped lane and honest no-credential semantics |
| Empty/legacy/pre-P330 data | Current builder correct; old rows may be stale | Checksummed migration and explicit legacy disclosure |
| Partial AP/IRAS failure | Not exercised publicly | Timeout/partial-ack injection; separate local states from external receipts |

---

## 15. Primary references

1. IRAS, **GST InvoiceNow Requirement** — current phased cohorts, excluded businesses/transactions, transaction dates, earlier-of deadline:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`
2. IRAS, **Completing GST returns (F5/F8)** — current box definitions, decimal/negative rules, and 2027 SCTP reviewer particulars:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
3. IRAS, **Correcting Errors Made in GST Return (Filing GST F7)** — revised figures, 14-day request, five-year horizon:  
   `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`
4. Audited repository/HEAD:  
   `https://github.com/nordeim/ledgersg/tree/0bbc351ff7b05097c479b0b4f4134253774cde7c`
5. P335 reconciliation register:  
   `docs/REMEDIATION_PLAN_2026-12-30_P335.md`
6. GitHub advisory GHSA-p9q2-3w37-w9wr (minimatch):  
   `https://github.com/advisories/GHSA-p9q2-3w37-w9wr`

---

## 16. Final decision and handoff

**NO-GO for production or real taxpayer data.** The two Critical trust/incident items, public development mirror, weaker service profile, current IRAS form-version gap, InvoiceNow statutory-population defects, incomplete GL/settlement controls, and recovery residuals block release.

The accounting and schema core has materially improved and should be preserved: exact PG17 fresh load and current-chain PARITY, self-enforcing populated reload guards, live mixed-F5 arithmetic, filed-Box-7 GL tie-outs on F5 and F7, durable compute/review/supersession evidence, new-row RS/BCRS coverage behavior, bounded output pages, refresh/reload/proper logout behavior, and the full frontend unit/build gates all worked on the exercised paths.

The next review should not reopen those as untouched defects. It should require closure evidence for C-01/C-02 and H-01…H-07, execute the medium engineering register, and rerun the complete backend/frontend/PG17/MFA/GST/migration/restore matrix on one immutable, access-contained production candidate.

No application fixes were applied because this was Mode C. No commit or push was attempted; no repository write credentials were assumed. The Markdown report is the sole deliverable artifact; temporary audit fixtures were removed and the isolated PostgreSQL cluster was stopped.
