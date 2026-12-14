# LedgerSG — Independent Code Review, Regulatory Compliance, Prior-Audit Remediation & Live-Edge Validation

| Field | Value |
|---|---|
| Report | Round 11 follow-up to the six 2026-12-14 audit reports |
| Report date | 2026-12-15 |
| Mode | Mode C — audit/review; no LedgerSG application source changed |
| Repository | `https://github.com/nordeim/ledgersg` |
| Reviewed `main` | `c0a2ce0110ac4dc433f68b30ea2c612e64e1412c` |
| Live build reported by API | `508d838c7b13688fed68b6eb2972269311d7e4a2` |
| Source/deployment relationship | Live build is the direct parent of reviewed `main`; the intervening commit modifies Docker/runbook files, not application code |
| Public web | `https://ledgersg.jesspete.shop/` |
| Public API health | `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md` |
| Primary focus | MFA/TOTP/WebAuthn/policy composition; GST F5/F7/F8 and IRAS alignment; deployment security; accounting integrity; remediation truth |
| Release verdict | **NO-GO for real credentials, customer data, statutory books, or production filing on the public tunnel. Immediate containment is required for LSG7-C01.** |

> This is an engineering review, not legal advice, an IRAS certification, a penetration test, or proof that every repository test passes. Confidence labels are **Verified** (directly observed through an HTTP/source/API read in this review), **Reasoned** (logical conclusion from traced configuration/contracts, not exploited or executed), **Assumed** (a stated premise), and **Unverifiable** (not established in this environment).

---

## 0. Executive decision

LedgerSG's application code is materially stronger than the earlier audit baseline. The current tree contains substantive TOTP anti-replay, recovery-code, lock-ladder and session-bound step-up machinery; server-derived GST boxes; filed-period and statutory-record controls; historical tax rates; F7/F8 surfaces; and focused remediation tests. P216 also closed four named residuals: stale status figures, three `Decimal(...)` message renderings, IGDS whole-dollar presentation, and future-dated GST payment evidence.

The release position is nevertheless **worse than the repository's “every actionable row closed” wording suggests**:

1. **A new Critical configuration vulnerability was found.** The public mirror runs `config.settings.development`, whose final `SECRET_KEY` is a repository-known literal. Compose's environment secret is overwritten. The project itself documents that this key signs HS256 JWTs and that a published key is a full authentication bypass. Exploitation was deliberately not attempted.
2. The public host still serves Next development artifacts and Django development settings, including DEBUG behaviour, console email and non-Secure cookies.
3. The shared Owner password remains published in the current P216 runbook. Its current validity/MFA state was not tested here.
4. The P216 forward register itself leaves the F7 supersession chain and GST payment reconciliation for a later wave. Four-eyes defaults, privileged MFA grace, resolver binding and development posture also remain registered.
5. The F8 retained-asset filing-enforcement concern, UEN squatting/oracle, evidence-free IGDS self-declaration, broad organisation `IntegrityError` mapping, ten shared MFA step-up scopes, and the seeded-equity manual-journal side effect remain residuals.

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG7-C01 |
| High | 2 | LSG7-H01, LSG7-H02 |
| Medium | 7 | LSG7-M01 through LSG7-M07 |
| Low | 4 | LSG7-L01 through LSG7-L04 |
| Informational | 1 | LSG7-I01 |
| **Total** | **15** | Ordered by severity below |

### 0.2 Immediate actions

1. **Contain the public service today:** gate or withdraw both tunnel hostnames; do not wait for the F7/F8 or payment redesign.
2. **Replace the effective signing key:** make the serving profile read a secret not present in source, rotate it, revoke all sessions/refresh tokens, and prove the effective key with a startup assertion.
3. **Assess encrypted-secret exposure:** the same development profile fixes MFA/AP envelope keys to public development values. If the database or a backup may have been disclosed, rotate access-point credentials and re-enrol/re-seal TOTP devices under non-public keys.
4. **Move shared hosting to a production-like profile:** production Next build, `DEBUG=False`, forced HTTPS/HSTS, Secure cookies, SMTP, production token lifetimes and no debug toolbar.
5. **Replace the shared Owner:** remove the password from seeds/runbooks, rotate it, and use disposable reviewer identities/organisations.
6. **Keep statutory follow-up open:** F7 supersession/expiry, F8 retained-asset filing enforcement and payment reconciliation must not be described as closed.

---

## 1. Verification and honesty ledger

### 1.1 Evidence actually obtained

| Check | Result | Confidence |
|---|---|---|
| Current revision | GitHub commit API returned `main=c0a2ce0…` | Verified |
| Live revision | Both health routes returned `build_sha=508d838c…` | Verified |
| Source/live relationship | Live SHA is the direct parent of `main`; the later commit touches Docker/runbook files | Verified |
| API health | `status=healthy`, `database=connected`, `version=1.0.0` on both routes | Verified |
| HTTP health | Health content was returned for an HTTP URL; redirect chain and response headers were unavailable | Verified for content only |
| Public web HTML | Next development HMR client, Turbopack chunks and `.next/dev` paths were present | Verified |
| Effective signing configuration | Compose selects development settings; development overwrites base `SECRET_KEY`; production comments identify HS256 JWT use | Verified at source; impact Reasoned |
| MFA implementation | Current TOTP service, crypto envelope and organisation-policy service were inspected | Verified at source |
| GST implementation | Current return/calculation services, serializers, URL maps and P216 patch/register were inspected | Verified at source; unexecuted lifecycle conclusions Reasoned |
| IRAS rules | Current primary IRAS F5/F8, F7, deregistration and IGDS guidance was fetched/read | Verified |
| Prior remediation | Forty consolidated root-cause rows are reconciled in §8 | Verified as a source/history reconciliation |
| Skills | `code-review-and-audit`, `security-and-hardening`, `verification-and-review-protocol`, the skills catalog and Docker runbook family were consulted | Verified |

### 1.2 Material limitations

- **No local clone or LedgerSG repository gate was run.** This review used pinned GitHub raw source, commit, tree, comparison and content APIs. `pytest`, Vitest, TypeScript, ESLint, Ruff, mypy, Playwright, RLS smoke, SAST/dependency scanners and `docker/run_z_sandbox_tests.sh` were not executed. The manifest totals — 3,791 backend, 1,314 web and 86 E2E, badge 5,191 — are repository claims, not results observed here.
- **Very large historical documents were reviewed by current heads and decisive sections, not every historical line.** `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, the six prior reports and the requested Docker files contain extensive sprint narrative. No claim of a line-by-line audit of that entire corpus is made.
- **No authenticated E2E.** The supplied demo password was not submitted. No login, MFA attempt, recovery-code attempt, token forgery, password reset, organisation mutation, invoice, GST compute/file/pay, WebAuthn ceremony or lockout was performed. No shared live state was changed.
- **No browser automation.** No Chromium, accessibility scan, virtual authenticator, hydrated login, reload-persistence test, cookie capture or mobile viewport journey was available. Web observations are HTTP HTML evidence only.
- **No response-header/custom-method matrix.** CORS, HSTS, CSP, Set-Cookie, redirect chains and DEBUG response bodies could not be freshly established beyond the HTML/source evidence described. Historical results are not relabelled as this round's observations.
- **Source closure is not live closure.** “Resolved” below means the current source or an explicit later patch supports closure. It does not mean the journey was re-executed against the public service.
- **No exploit attempt.** In particular, the known signing key was not used to mint a token. LSG7-C01's configuration is directly inspected; its end-to-end exploitability is Reasoned and requires an isolated benign proof.

These limitations are finding **LSG7-I01** and qualify every conclusion in this report.

---

## 2. Review plan and architecture understanding

### 2.1 Review sequence

1. Establish source and deployed revision identity.
2. Read architecture/security/GST/deployment contracts and prior finding registers.
3. Trace MFA authentication, secret handling, replay/concurrency controls, step-up and organisation policy composition.
4. Trace GST calculation, derived boxes, filing, amendments, final returns, payment evidence and regulatory sources.
5. Reconcile each prior root cause against current code or an explicit later remediation record; do not inherit closure prose without evidence.
6. Perform non-mutating live-edge checks; separate them from unexecuted authenticated scenarios.
7. Run a pre-mortem for malicious input, concurrency, scale, partial failures, empty data and shared-demo contamination.
8. Rank remediation by correctness, security and regulatory impact.

### 2.2 Architecture and trust boundaries

- **Web:** Next.js/React App Router, TanStack Query and Radix primitives. Access tokens are held in browser module memory; refresh tokens are HttpOnly cookies; a JS-readable `session_hint` marker supports refresh discovery.
- **API:** Django/DRF with SimpleJWT, service-layer business rules, Celery/Redis and typed domain errors. `CORSJWTAuthentication` skips credential authentication only for OPTIONS; permission checks still apply.
- **Data:** SQL-first PostgreSQL schemas with unmanaged ORM mirrors, `NUMERIC(19,4)` money, transaction-local tenant/user GUCs, RLS, immutable journals/audit events and statutory triggers.
- **MFA:** TOTP with Fernet-sealed secrets, hashed single-use recovery codes, device lock ladder, WebAuthn credentials, session-lineage-bound step-up and organisation policy gates.
- **GST:** Twenty-one-box F5 model, historical tax rates, reverse charge and apportionment, F7 amendment assistance, F8 final-return schedule/declarations, local filing declarations and payment evidence.
- **Deployment:** Four-service development mirror (PostgreSQL, Redis, Django API and Next development server) exposed through separate Cloudflare Tunnel hostnames.

### 2.3 Boundaries that must not be blurred

- RLS mitigates application query defects; the application role remains trusted.
- `FILED` is a local record of a manual myTax declaration, not IRAS acceptance.
- MFA step-up proves fresh factor possession in a session/scope; it does not prove legal entity ownership, IGDS approval or independent review.
- A healthy endpoint proves current database connectivity, not production configuration, tenant isolation or statutory correctness.
- Test-count badges are not substitutes for raw logs, live journeys, secure deployment or regulatory sign-off.

---

## 3. Critical finding

### LSG7-C01 — Public development profile uses a repository-known HS256 JWT signing key

- **Location:** `apps/backend/config/settings/development.py` (`SECRET_KEY`); `docker/docker-compose-z-dev-sandbox.yml` (`DJANGO_SETTINGS_MODULE`); `apps/backend/config/settings/production.py` (documented JWT significance).
- **Description:** The public mirror selects the development settings module. That module imports base settings and then overwrites `SECRET_KEY` with a fixed development literal. Compose supplies `Z_SANDBOX_SECRET_KEY` as `SECRET_KEY`, but the later Python assignment is the effective value.
- **Evidence:** Development source explicitly assigns `DEBUG=True` and a repository-known `SECRET_KEY`; Compose explicitly sets `DJANGO_SETTINGS_MODULE=config.settings.development`; the project's production guard states that `SECRET_KEY` signs HS256 JWTs and that a published/default key is a full authentication bypass. The literal is intentionally not repeated in this report.
- **Impact:** An attacker with the public source and a valid user identifier may be able to mint accepted access tokens, subject to token-claim and user-state checks. This threatens every organisation reachable through the API. The same profile also fixes MFA/AP envelope keys to public development values, compounding any database disclosure.
- **Severity:** **Critical.** The key is internet-relevant authentication key material, not merely verbose development logging.
- **Recommended fix:** Gate or withdraw the service; make development honour a non-public environment key whenever exposed and serve production settings publicly; rotate the effective signing key; revoke all refresh tokens/sessions; assess and rotate MFA/AP secrets if database disclosure is possible; add an effective-key startup assertion covering all repository-known development keys. Add an isolated negative test that a token signed by the old/public key is rejected.
- **Confidence:** **Reasoned** for end-to-end impact; **Verified** for the configuration chain. No forged token was created or submitted.
- **Prior relationship:** New root cause in this round; related to the repeated public-development findings but materially more specific and severe.

**Root cause:** a safe local-development convenience was reused as an internet-facing serving profile. The Compose environment variable creates a false impression that the runtime secret is deployment-specific, while the final Python settings value is static. A test that checks only the environment or base settings would miss the effective post-override value.

---

## 4. High findings

### LSG7-H01 — Internet-facing tunnel still serves development tooling, DEBUG behaviour and non-Secure cookies

- **Location:** Live web/API; `development.py`; `_refresh_cookie.py`; `docker-compose-z-dev-sandbox.yml`.
- **Description:** The web root exposes Next HMR/Turbopack and `.next/dev` artifacts. The API uses DEBUG, console email and development JWT lifetimes. Refresh and hint cookies set `secure=not settings.DEBUG`, so they are non-Secure here.
- **Evidence:** Direct web GET observed development paths/chunks. Both HTTPS health routes returned healthy. An HTTP health URL also returned health content, but the reader did not expose redirects, so this alone is not a plaintext-service verdict. Source confirms 60-minute access, 30-day refresh, console email and DEBUG-derived cookie flags.
- **Impact:** Development errors/internals expand disclosure; cookies may travel over plaintext where HTTP is reachable; real users do not receive console-only security notices; long sliding sessions increase persistence after theft.
- **Recommended fix:** Gate the demo. For shared hosting use a production Next build and Django production profile, force HTTPS/HSTS, set Secure cookies, disable DEBUG/toolbar, configure SMTP, use production lifetimes and capture an external header/cookie/redirect matrix.
- **Severity:** High.
- **Confidence:** **Verified** for development serving and source posture; other transport/header details remain Unverifiable here.
- **Prior IDs:** R1 LSG-01; R2 H-01; R3/R5 R10-H1; R4 H-01; R6 R10-H1.

### LSG7-H02 — Repository-published Owner credential remains the shared-demo trust model

- **Location:** `docker/z_sandbox_last_refresh_summary.md`; demo substrate scripts; live demo account.
- **Description:** Current P216 documentation still publishes the Owner identity/password and describes reseeding/reusing that account. This review did not submit it.
- **Evidence:** Current runbook repeats the credential and historical live verification. P216 also records browser demo login/reload success as repository evidence.
- **Impact:** If valid, any reader can charge MFA counters and potentially act as Owner after satisfying or defeating the second factor. Shared organisations and audit evidence are not isolated; reseeding can restore the known password.
- **Recommended fix:** Remove the password from current docs/seeds, rotate it in the identity store, revoke sessions, gate the tunnel and issue disposable reviewer users/organisations. Never fire lockout tests at the shared Owner.
- **Severity:** High.
- **Confidence:** **Assumed** for current password validity and MFA state; **Verified** for publication and Owner role.
- **Prior IDs:** R1 LSG-02; R2 H-02; R3/R5 R10-M1; R4 H-02; R6 R10-M1.

---

## 5. Medium findings

### LSG7-M01 — F7 cannot faithfully represent successive amendments or request expiry

- **Location:** `return_service.py::request_f7/file_return`; `gst.return` period uniqueness; P216 forward register.
- **Description/evidence:** The prior source finding identified one F7 per period, reuse regardless of status, no filing-time 14-day enforcement and F5-hardcoded source linkage. P216 explicitly lists the F7 supersession chain (unique constraint + lifecycle) in the next P217 register and implements no F7 lifecycle fix.
- **Regulatory rule:** Current IRAS guidance says an F7 supersedes the previously filed F5, F7 or F8 and must be submitted within 14 days of request or it is deleted.
- **Impact:** Second corrections can be blocked/reused incorrectly; expired requests can remain locally fileable; statutory lineage can diverge from myTax.
- **Recommended fix:** Separate amendment-request entities with `source_return_id`, request/expiry timestamps, supersession chain and terminal states. Permit successive F7s; enforce expiry except IRAS-issued deadlines; compute against the latest filed return; add F5→F7→F7 and F8→F7 tests.
- **Severity:** Medium.
- **Confidence:** **Reasoned**, supported by the explicit P216 forward register.

### LSG7-M02 — F8 retained-asset rules remain disclosure-dependent at filing

- **Location:** `create_f8_final/file_return`; retained-assets and declare-final endpoints.
- **Description/evidence:** The schedule and declaration APIs exist, but the prior audit found that F8 could reach local FILED without a required asset declaration or Box 1/Box 6 routing. P216 does not alter that filing boundary or name an F8 enforcement closure.
- **Regulatory rule:** IRAS requires output tax on qualifying retained assets when total OMV exceeds S$10,000 unless an exception applies, reported in Box 1 and Box 6.
- **Impact:** A final return can omit deemed supplies and understate output tax while appearing complete.
- **Recommended fix:** Require explicit zero/exception declaration or a complete schedule; validate eligible OMV; refuse unresolved schedules; reconcile mandatory amounts into Boxes 1/6 with immutable evidence. Test S$10,000, S$10,000.01, input-tax-not-claimed and going-concern cases.
- **Severity:** Medium.
- **Confidence:** **Reasoned**; no F8 filing was executed.

### LSG7-M03 — GST settlement evidence remains one-shot and unreconciled

- **Location:** `return_service.py::pay_return`; `GSTReturnPaymentSerializer`.
- **Description/evidence:** P216 correctly adds a future-date refusal, but its own changelog says the deeper payment-reconciliation redesign remains registered. One positive payment does not model instalments, under/over-payment or variance.
- **Impact:** A nominal amount can be presented as settlement of a larger liability; corrections and bank/GIRO reconciliation lack faithful states.
- **Recommended fix:** Append-only allocations; expected/settled/outstanding amounts; PARTIALLY_PAID/PAID/OVERPAID states; refund and under-S$5 semantics; variance reasons; controlled void/replacement; idempotent retries.
- **Severity:** Medium.
- **Confidence:** **Verified** from P216 source/history.
- **Prior IDs:** R1 LSG-05; R2 M-01; R6 R10-M3.

### LSG7-M04 — IGDS approval remains an evidence-free self-declaration

- **Location:** Organisation settings serializer; `_derive_igds_boxes`.
- **Description/evidence:** The writable boolean correctly gates Boxes 18–21 and monthly cadence, but no approval reference, effective date, evidence attachment or independent attestation establishes Comptroller approval.
- **Impact:** A boolean change can unlock scheme-specific boxes and alter cadence. MFA proves factor possession, not scheme approval.
- **Recommended fix:** Evidence-bearing IGDS status with immutable audit, explicit unverified-with-IRAS presentation and independent review where configured.
- **Severity:** Medium.
- **Confidence:** **Verified**.
- **Prior IDs:** R1 LSG-04; R2 M-03.

### LSG7-M05 — Global UEN uniqueness still permits squatting and an existence oracle

- **Location:** `ensure_uen_available`; `create_organisation`.
- **Description/evidence:** Current code globally queries UEN and returns a distinct duplicate message; creation verifies email, not entity control. Blank UEN→NULL is fixed.
- **Impact:** Users can reserve another entity's UEN and probe registration presence.
- **Recommended fix:** Entity claim/verification/dispute workflow before exclusivity; neutral rate-limited onboarding responses; suspicious-claim auditing.
- **Severity:** Medium.
- **Confidence:** **Verified**.
- **Prior IDs:** R1 LSG-03; R2 M-02; R6 R10-L3.

### LSG7-M06 — Maker-checker filing and immediate privileged MFA remain optional

- **Location:** `four_eyes_filing_enabled`; `_gate_privileged_enrolment`.
- **Description/evidence:** Four-eyes is true only for explicit `enabled:true`; missing/corrupt data reads off. Privileged users retain a 14-day factor-less window. P208/P216 deliberately retain these policy choices.
- **Impact:** A single Owner can review/file under allowed default/bootstrap configurations; strong controls are not guaranteed.
- **Recommended fix:** Default four-eyes on for multi-filer production organisations; expose a deliberate single-filer exception; require MFA before first filing or a short non-renewable setup window; display active policy at filing.
- **Severity:** Medium.
- **Confidence:** **Verified**.
- **Prior IDs:** R1 LSG-06; R2 M-04; R6 R10-L4.

### LSG7-M07 — Manual-journal hardening can block legitimate opening equity and tax postings

- **Location:** Journal manual account guard; P208 contract.
- **Description/evidence:** P208 refuses MANUAL lines on `is_system OR is_control` accounts. The prior source audit identified that this also covers seeded equity/tax accounts used for opening capital, retained earnings or provisions. No later sanctioned opening-balance flow was found in P209–P216 records.
- **Impact:** Ordinary opening balances may require duplicate custom equity accounts, weakening continuity and reporting semantics.
- **Recommended fix:** Restrict the hard guard to true control/GST accounts or add an audited opening-balance flow. Test DR Bank/CR Share Capital as allowed and DR Bank/CR GST Output as refused.
- **Severity:** Medium.
- **Confidence:** **Reasoned**; not executed against the chart of accounts.
- **Prior ID:** R6 R10-M2.

---

## 6. Low and informational findings

### LSG7-L01 — Only two of twelve step-up scopes are scope-stamped

- **Location:** `mfa_service.py::STEP_UP_STAMPED_SCOPES`.
- **Evidence:** Current source contains only `filing` and `role_grants`; the acceptance condition allows every non-stamped scope under any fresh same-session window.
- **Impact:** A session attacker can chain one step-up across MFA disable, passkey removal, organisation deactivation, GST payment and other sensitive operations within the TTL. Password re-auth on some flows mitigates but does not remove the risk.
- **Fix:** Stamp all sensitive scopes, prioritising the four named above; test every cross-scope refusal.
- **Severity/confidence:** Low / **Verified**.
- **Prior ID:** R6 R10-L2.

### LSG7-L02 — Organisation creation maps every `IntegrityError` to duplicate UEN

- **Location:** `organisation_service.py::create_organisation`.
- **Evidence:** Current broad catch unconditionally raises the UEN field error without inspecting SQLSTATE/constraint.
- **Impact:** CHECK/FK/concurrency failures receive a false remedy and lose their true category.
- **Fix:** Match only the named UEN unique constraint; re-raise/map all others; add a non-UEN regression test.
- **Severity/confidence:** Low / **Verified**.
- **Prior IDs:** R1 LSG-07; R2 L-02.

### LSG7-L03 — MFA-policy resolver needs caller binding and explicit EXECUTE hygiene

- **Location:** `core.resolve_enforced_mfa_bindings`; P216 forward register.
- **Evidence:** The scoped SECURITY DEFINER resolver fixed RLS invisibility, but P216 explicitly retains caller-binding hardening. The earlier SQL review did not establish PUBLIC execute revocation or argument binding to `app.current_user_id`.
- **Impact:** With a separate SQL execution primitive, narrow org/role triples for another user may be readable. This is not a demonstrated remote API bypass.
- **Fix:** Revoke PUBLIC execute; grant only the serving role; bind the argument or use a narrow login GUC; test mismatched IDs and privileges.
- **Severity/confidence:** Low / **Reasoned**.
- **Prior IDs:** R1 LSG-09; R6 R10-L1.

### LSG7-L04 — Absolute security/release wording still exceeds the evidence boundary

- **Location:** Repository description and production-readiness/status surfaces.
- **Evidence:** P216 fixed the named metrics, but the repository description still says “100% secure.” Open F7/payment/policy work and the public development profile coexist with production-readiness language. Full raw suite logs were not independently executed here.
- **Impact:** Users can mistake a development demo and source controls for certified security or complete IRAS compliance.
- **Fix:** Replace absolute claims with scoped evidence; publish raw logs/build provenance/live scenario results and accepted-risk expiry beside release status.
- **Severity/confidence:** Low / **Verified**.
- **Prior IDs:** R1 LSG-08/LSG-10; R2 L-04; R6 R10-L6; residual after P216.

### LSG7-I01 — Authenticated E2E and repository suites were not independently run

- **Description:** Pinned source/API reads and unauthenticated live GETs were performed. No password or mutation was submitted; no browser or local LedgerSG test environment was available.
- **Impact:** Source-supported closure is not fresh live proof. Current password/MFA state, write paths, browser cookies/CORS and suite totals remain unverified here.
- **Fix:** Execute §9 on an isolated fresh organisation and production-like stack with a known test TOTP seed; attach redacted evidence and full logs.
- **Severity/confidence:** Informational / **Unverifiable**.

---

## 7. MFA and GST control assessment

### 7.1 MFA control matrix

| Control | Verdict | Current evidence / residual |
|---|---|---|
| TOTP secret envelope | Implemented at source | Fernet sealing, previous-key decrypt-only rotation and fail-closed plaintext/missing-key handling; public development key is a deployment concern |
| Enrol/confirm/disable password re-auth | Implemented at source | Shared lockout-aware verifier; disable also requires fresh step-up |
| TOTP anti-replay | Implemented at source | Conditional UPDATE requires a newer matched RFC-6238 timestep; lost races fail |
| Recovery codes | Implemented at source | Hashed/normalised, conditional `used_at IS NULL` consume; remaining-count notification path |
| Lock ladder and terminal cap | Implemented at source | Atomic `Case()` on pre-update row state; escalating windows; operator-only recovery command |
| Organisation-policy RLS lookup | Partially resolved | Scoped resolver fixes invisibility; caller binding/EXECUTE hygiene remains LSG7-L03 |
| Session-lineage step-up | Implemented | `sid`, TTL and scope checked; sid-less callers fail closed |
| Scope isolation | Residual | Only filing and role grants require their own stamp (LSG7-L01) |
| Privileged default posture | Residual | Fourteen-day factor-less window and optional four-eyes remain (LSG7-M06) |
| Out-of-band notices | Implemented in code; live-inert | Development console transport does not deliver real email |
| WebAuthn ceremonies | Not independently executed | Source/runbook evidence only in this round |
| JWT signing boundary | **Critical failure in live profile** | Public development `SECRET_KEY` overrides deployment secret (LSG7-C01) |

**MFA conclusion:** The TOTP/WebAuthn mechanics are substantially more sophisticated than a checkbox implementation. The principal weaknesses are the serving key/configuration and policy composition, not an observed TOTP arithmetic bypass.

### 7.2 GST and IRAS control matrix

| Control | Verdict | Evidence / residual |
|---|---|---|
| Per-line GST arithmetic | Implemented at source | Decimal arithmetic, explicit half-up rounding, negative-rate and missing-rate refusals |
| Derived boxes | Implemented at source | Boxes 4/8/18/20 server-derived; client cannot authoritatively set them |
| Negative values | Implemented at source | Only Box 13 is non-negative, matching current IRAS guidance |
| Filing precision | Resolved in P216 | Boxes 6/7 retain cents; other filing amounts, including IGDS 18/19/20, use whole-dollar presentation |
| Non-IGDS Boxes 19/21 | Implemented | Typed approval-required refusal; derived IGDS identities preserved |
| IGDS provenance | Residual | Evidence-free boolean (LSG7-M04) |
| Box 13 sourcing/variance | Implemented in source history | P&L-based source, variance review gate and BCRS account-class guard |
| F5/F8 overlap and filed-period locks | Implemented at source/history | Cross-type overlap and storage-level lock controls are retained |
| F7 concession guidance | Source history aligned | P111 uses S$3,000 and 5%, matching current IRAS guidance; not obsolete S$1,500 |
| F7 supersession/expiry | **Open** | P216 explicitly registers the chain for P217 (LSG7-M01) |
| F8 retained-asset schedule | Surface exists | Filing enforcement remains LSG7-M02 |
| Payment dates | Resolved in P206/P216 | Declared local date/detail and future-date refusal |
| Payment reconciliation | **Open** | P217 registered (LSG7-M03) |
| Direct myTax submission | Design boundary | Local manual filing declaration/reference, not IRAS acceptance |

### 7.3 Primary regulatory references

1. IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
2. IRAS, **Correcting errors made in GST return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
3. IRAS, **Cancelling GST registration**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration>
4. IRAS, **Import GST Deferment Scheme**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds)>
5. IRAS e-Tax Guide, **How do I prepare my GST return?**, Eleventh Edition (30 January 2026): <https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_how-do-i-prepare-my-gst-return.pdf>

---

## 8. Prior-report remediation reconciliation

Reports `_1` through `_6` contain substantial duplication. The table consolidates root causes without treating duplicate IDs as independent defects. “Resolved” is source/history-supported, not a fresh live test.

| Row | Prior IDs / topic | Current status | Evidence and residual | Confidence |
|---|---|---|---|---|
| PR-01 | R1 F-01 and non-IGDS duplicates | Resolved | P206 typed approval refusal and current IGDS derivation | Verified |
| PR-02 | R1 F-02 / IGDS write surface | Partial | Writable gate exists; approval provenance LSG7-M04 | Verified |
| PR-03 | R1 F-03 / UEN family | Partial | Blank→NULL fixed; squat/oracle LSG7-M05 | Verified |
| PR-04 | All development-posture rows | Open | Development artifacts/config persist; new LSG7-C01 | Verified |
| PR-05 | All published-Owner rows | Open | Still published; validity/MFA state not tested | Assumed |
| PR-06 | R1 F-06 / Box 13 and BCRS | Resolved | P208 review/account-class controls | Verified |
| PR-07 | R1 F-07, R2 L-06 / registration controls | Resolved | Thirty-day bound, frequency visibility and transition guard | Verified |
| PR-08 | API error-envelope rows | Partial | Production JSON handlers exist; public DEBUG bypass remains | Verified |
| PR-09 | Security-notification rows | Partial | Outbox exists; live console transport does not reach users | Verified |
| PR-10 | Named status/corpus drift rows | Resolved | P216 pins named surfaces to manifest | Verified |
| PR-11 | Absolute assurance wording | Open | “100% secure” description and residual LSG7-L04 | Verified |
| PR-12 | Manual myTax/FILED boundary | Design boundary | Local declaration/reference is explicitly not IRAS acceptance | Verified |
| PR-13 | Step-up TOTP reuse ergonomics | Design boundary | Fresh timestep required by anti-replay design | Verified |
| PR-14 | Manual journal integrity | Partial | Control posting blocked; equity/tax side effect LSG7-M07 | Reasoned |
| PR-15 | Four-eyes/privileged MFA defaults | Partial | Real opt-in controls; defaults remain LSG7-M06 | Verified |
| PR-16 | Terminal lock operator recovery | Resolved | P209 audited management command | Verified |
| PR-17 | Dead/incorrect API routes | Resolved | P207 route sweep and current canonical URL maps | Verified |
| PR-18 | UEN/GST check-letter verification | Design boundary | Format-only disclosed; ownership separately open | Verified |
| PR-19 | Decimal repr leakage | Resolved | P216 plain string rendering | Verified |
| PR-20 | Dashboard threshold naming | Resolved | P209 `current_turnover` / `gst_threshold_limit` | Verified |
| PR-21 | Refund dashboard visibility | Not independently re-verified | No authenticated dashboard/source execution for this row | Unverifiable |
| PR-22 | Static health-version row | Resolved | Current `_api_version` reads package metadata; live SHA observed | Verified |
| PR-23 | Org-policy resolver RLS/security | Partial | RLS fix present; caller binding LSG7-L03 | Reasoned |
| PR-24 | Payment date/detail/future bound | Resolved | P206 persistence/detail; P216 future refusal | Verified |
| PR-25 | Payment reconciliation/correction | Open | Explicit P217 registration; LSG7-M03 | Verified |
| PR-26 | Blanket `IntegrityError` handling | Partial | Period path narrowed; organisation path LSG7-L02 | Verified |
| PR-27 | F7 supersession and expiry | Open | Explicit P217 registration; LSG7-M01 | Verified |
| PR-28 | F8 retained-asset enforcement | Open | Schedule exists; no filing-boundary closure; LSG7-M02 | Reasoned |
| PR-29 | IGDS whole-dollar presentation | Resolved | P216 Boxes 18/19/20 whole-dollar set | Verified |
| PR-30 | Cross-scope step-up isolation | Open | Current two-scope stamped set; LSG7-L01 | Verified |
| PR-31 | Split-host reload persistence | Not independently re-verified | P205/P216 runbooks report closure; no browser run here | Unverifiable |
| PR-32 | Exact-origin CORS | Not independently re-verified | Source/runbooks support closure; no custom preflight here | Unverifiable |
| PR-33 | Build provenance | Resolved | Live SHA is direct parent of reviewed main | Verified |
| PR-34 | Shared-mirror data residue | Not independently re-verified | No authenticated organisation census or mutation | Unverifiable |
| PR-35 | Suite/dependency-audit claims | Not independently re-verified | Manifest/logs read; no suites/scanners run here | Unverifiable |
| PR-36 | Effective JWT signing key | **New finding** | Development override defeats Compose secret; LSG7-C01 | Reasoned impact |
| PR-37 | API health/connectivity | Resolved for observation point | Both health routes healthy at review time | Verified |
| PR-38 | F5 arithmetic/box/precision rows | Resolved at source | Derived boxes, half-up arithmetic, Box 13 rule and precision retained | Verified |
| PR-39 | Real WebAuthn ceremonies | Not independently re-verified | No authenticator/browser available | Unverifiable |
| PR-40 | TOTP core/replay/recovery/ladder | Resolved at source | Conditional atomic updates and sealed-secret lifecycle retained | Verified |

### 8.1 Per-report conclusion

- **Report `_1`:** Most code findings are resolved or narrowed. Development posture, published Owner, UEN ownership, IGDS provenance, payment reconciliation and optional policy remain. Named docs rows were fixed in P216, but broader assurance wording remains.
- **Report `_2`:** MFA live-gate, health minimisation and many code controls are supported. Payment, UEN, IGDS, policy and operational findings remain; manual-journal integrity has a side effect; the health version implementation is now metadata-driven.
- **Reports `_3` and `_5`:** These substantially duplicate the same Round 10 evidence. Their unauthenticated observations are not double-counted. Development/debug posture and published credential remain; authenticated results remain historical rather than independently reproduced here.
- **Report `_4`:** Its most important contribution — F7 supersession/expiry and F8 retained-asset enforcement — remains open. P216 closed only its named IGDS whole-dollar/docs/payment-format tails.
- **Report `_6`:** Payment future-date and repr/docs rows improved. Step-up scope coverage, resolver binding, equity/tax over-block, UEN/policy/payment residuals and deployment exposure remain.

Therefore the repository statement that **every actionable row is closed is not supported by its own P216 forward register or by this review.**

---

## 9. Live-edge results and required real-world E2E execution

### 9.1 Observed in this review

| ID | Scenario | Observed result | Confidence |
|---|---|---|---|
| E-01 | Resolve source/live identity | `main=c0a2ce0`; live `508d838c`; direct parent with Docker/runbook-only delta | Verified |
| E-02 | HTTPS `GET /health/` and `/api/v1/health/` | Healthy, connected, version 1.0.0, current live SHA | Verified |
| E-03 | HTTP API health | Health content returned; redirect chain unavailable, so no plaintext-only verdict | Verified for content |
| E-04 | Public web root | Development HMR/Turbopack/`.next/dev` artifacts | Verified |
| E-05 | Demo login | Not submitted; no POST/browser driver and no shared-state side effects | Unverifiable |
| E-06 | Token-forgery proof | Not attempted; must be performed only on an isolated stack | Unverifiable |
| E-18 | Full repository gate | Not run; manifest totals remain claims | Unverifiable |

### 9.2 Execution prerequisites

Use a production-like isolated stack and disposable identities. Do not use the shared demo Owner for lockout, token-forgery, MFA disable or destructive tests.

- Fresh PostgreSQL/Redis and the canonical schema; production settings with test-only non-public keys.
- One verified Owner, one independent Reviewer/Filer, one Viewer and two organisations for tenant tests.
- Known test TOTP seed and virtual WebAuthn authenticator; recovery codes captured in a `chmod 600` temporary directory and destroyed afterward.
- SMTP sink or outbox inspection that does not print secrets into aggregated logs.
- API access via a cookie-capable client and Chromium via Playwright; redact access/refresh tokens, cookies, TOTP secrets and personal data from evidence.
- Independent GST arithmetic oracle using decimal minor units, not binary floating point.
- Complete logs and exit codes, not truncated tails. Test both success and failure/rollback states.

### 9.3 Required scenario matrix

| Stage | Scenario | Required assertion/evidence |
|---|---|---|
| 1 | Effective-key boot assertion | Effective key differs from every repository-known development key; old-key token rejected on isolated stack; sessions revoked after rotation |
| 2 | Production headers/cookies | HTTP→HTTPS redirect, HSTS/CSP, Secure/HttpOnly/SameSite cookies, no development chunks or DEBUG pages |
| 3 | Fresh users and tenant isolation | Verified Owner/Reviewer/Viewer; two orgs; cross-org reads/writes fail; membership revocation takes effect |
| 4 | TOTP enrolment/login/replay | Password re-auth; sealed server state; fresh code succeeds; same-timestep replay fails; no secret in logs |
| 5 | Recovery fallback | One code succeeds once; concurrent/second use fails; remaining-count notice queued; lock ladder resets as designed |
| 6 | Lock ladder and recovery | Five-strike lock, escalation and cap on disposable user only; audited operator unlock; recovery path remains available |
| 7 | Step-up matrix | Same `sid` + exact scope passes; different sid/scope fails for every sensitive operation; refresh preserves intended lineage |
| 8 | Mixed F5 | SR/ZR/ES, claimable/denied purchases, zero-rated purchase, BCRS and credit note; exact Boxes 1–8/13 against independent half-up oracle |
| 9 | IGDS boundary | Non-IGDS Box 19/21 nonzero override gives typed refusal and no FILED transition; approval evidence is independently reviewed |
| 10 | Filed-period lock | Back-post/void/manual journal refused; permitted correction path leaves immutable evidence |
| 11 | F7 chain | F5→F7→F7 and F8→F7; latest source figures used; day-14 succeeds/day-15 expires unless IRAS-issued deadline |
| 12 | F8 retained assets | S$10,000 vs S$10,000.01, no-input-tax and going-concern cases; Box 1/Box 6 exact; unresolved declaration cannot file |
| 13 | GST settlement | Full, partial, under, over, refund, under-S$5, future/pre-filing dates; idempotent retry and controlled correction; balances reconcile |
| 14 | Maker-checker | Reviewer≠filer under strict policy; single-filer exception explicit; past-grace factor-less privileged actor refused |
| 15 | Opening balances | DR Bank/CR Share Capital succeeds through sanctioned path; DR Bank/CR GST Output remains refused; journals balance |
| 16 | UEN claims | Duplicate response is neutral/rate-limited; unverified squatter cannot block legitimate verified claim; dispute path audited |
| 17 | Browser journeys | Hydrated login→dashboard→reload→logout; MFA prompt keyboard flow; 375px overflow; reduced motion; axe scan |
| 18 | Notifications/failure | SMTP sink receives lock/disable/recovery notices without secrets; SMTP failure does not roll back the security event; outage is observable |
| 19 | Repository gate | Full pytest/Vitest/tsc/ESLint/Ruff/mypy/RLS/Playwright/canonical Docker matrix with raw logs and exit codes |
| 20 | Cleanup | Only reviewer-owned scratch data removed/deactivated; no foreign mutations, audit orphans or surviving scratch credentials |

Canonical repository gate to execute on a provisioned mirror:

```bash
bash docker/run_z_sandbox_tests.sh
```

Do not run this full suite through the public tunnel. The runbook itself restores plain container configuration and requires external knobs to be reapplied afterward.

---

## 10. Pre-mortem and residual-risk review

| Failure mode | Current treatment | Remaining concern / required proof |
|---|---|---|
| Publicly known key material | Production has a known-key guard, but the live development profile bypasses that posture | LSG7-C01: assert effective key at boot and test old-key rejection after rotation |
| Malformed/malicious input | Typed serializers and domain errors cover many paths | Fuzz money, dates, UUIDs, UENs, box overrides and token claims; organisation `IntegrityError` mapping remains |
| Concurrent TOTP attempts | Conditional anti-replay/recovery updates and row-based lock ladder | Execute multi-connection races, not only sequential unit calls |
| Concurrent filing/payment | Row locks and one-shot payment controls exist | Payment redesign needs idempotency keys, allocation invariants and lost-update tests |
| F7/F8 lifecycle | Schedules, proposal surfaces and statutory snapshots exist | Successive amendments, request expiry and retained-asset filing enforcement remain open |
| Cross-tenant access | RLS and transaction-local GUCs are substantial | Test security-definer argument/EXECUTE boundaries and revoked membership on separate connections |
| Shared demo contamination | Seed/reset machinery is extensive | Published Owner/reseeded data is not an isolation boundary; use disposable orgs |
| SMTP/AP partial failure | Durable outbox/best-effort delivery patterns exist | Live development email is console-only; alert on pending/failed drains |
| Empty/null/corrupt policy data | Blank UEN and unpaid null shapes handled; several defaults explicit | Corrupt four-eyes JSON reads off; require explicit safe production policy and tests |
| Scale | Pagination/query budgets are documented | Test large F5 windows, exports, rate tables and memory ceilings; no current scale run here |
| Schema upgrades | SQL-first rungs and census gates exist | Probe rung columns/data, not only object/policy counts; held volumes need explicit migration evidence |
| Statutory misstatement | Derived boxes, declarations and immutable evidence are strong in places | F7/F8/payment/IGDS residuals can still produce incomplete or misleading statutory records |
| Verification theatre | Corpus gates pin many claims | Test totals and closure prose cannot substitute for raw logs and real user journeys |

---

## 11. Prioritised remediation plan and acceptance evidence

### P0 — Immediate containment (same day)

1. Gate/withdraw the tunnel; preserve logs and restrict database/backup access.
2. Replace the effective JWT signing key with non-public environment secret material; add an effective-value boot assertion.
3. Revoke all sessions/refresh tokens and validate old-key rejection on an isolated stack.
4. Assess MFA/AP envelope-key exposure; rotate/re-seal/re-enrol where database disclosure cannot be excluded.
5. Rotate/remove the published Owner credential and move to disposable reviewer identities.

**Acceptance evidence:** configuration dump with secrets redacted but key fingerprints distinct; no development HTML; old sessions rejected; external access gate proof; incident/rotation record; no secrets in logs.

### P1 — Security and statutory correctness

1. Production-like serving profile, HTTPS/HSTS/Secure cookies/SMTP and production token lifetimes.
2. F7 supersession/expiry chain with F5→F7→F7 and F8→F7 tests.
3. F8 retained-asset filing enforcement and Box 1/Box 6 reconciliation.
4. Append-only GST payment allocations, partial/over/refund states and correction lifecycle.
5. Evidence-bearing IGDS approval and UEN entity-claim/dispute process.
6. Production four-eyes default and bounded privileged MFA bootstrap.
7. Sanctioned opening-balance path without weakening GST/control-account guards.

**Acceptance evidence:** isolated real-world scenario matrix in §9, independent arithmetic, exact error envelopes, rollback proof and immutable audit records.

### P2 — Defence in depth and assurance

1. Stamp all MFA step-up scopes and close resolver caller/EXECUTE boundaries.
2. Narrow organisation `IntegrityError` mapping.
3. Replace absolute security/compliance wording with scoped evidence and accepted-risk expiry.
4. Publish complete suite/dependency/live evidence packs rather than badges alone.
5. Re-run concurrency, scale, schema-upgrade, browser accessibility and backup/restore tests.

---

## 12. Final determination

**NO-GO.** The public tunnel must not carry real credentials, customer data, statutory books or production filings. LSG7-C01 requires immediate containment independent of the owner's earlier decision to accept a development/demo posture: the effective JWT signing key is repository-known on an internet-facing service.

For a restricted sandbox, proceed only after the signing key and shared credential are contained and the service is access-gated. Application pilot work should then close F7/F8/payment reconciliation before claiming complete GST lifecycle support. The strong TOTP and F5 mechanics deserve preservation; they do not offset insecure key management or incomplete amendment/final-return/settlement controls.

The correct current assurance statement is narrower: **substantial source-level accounting/MFA controls and extensive repository-reported tests exist, but production security and full F5/F7/F8/payment lifecycle assurance remain unproven and, in the identified areas, incomplete.**

---

## Appendix A — Decisive source locations

- `apps/backend/config/settings/development.py`
- `apps/backend/config/settings/base.py`
- `apps/backend/config/settings/production.py`
- `apps/backend/apps/core/views/_refresh_cookie.py`
- `apps/backend/apps/core/services/mfa_service.py`
- `apps/backend/apps/core/services/org_policy_service.py`
- `apps/backend/apps/core/services/organisation_service.py`
- `apps/backend/apps/core/serializers/organisation.py`
- `apps/backend/common/mfa_crypto.py`
- `apps/backend/apps/gst/services/return_service.py`
- `apps/backend/apps/gst/services/calculation_service.py`
- `apps/backend/apps/gst/serializers.py`
- `apps/backend/apps/gst/urls.py`
- `apps/backend/apps/journal/services/journal_service.py`
- `apps/backend/database_schema.sql`
- `apps/backend/tests/security/test_truth_corpus_payment_bounds_p216.py`
- `docker/docker-compose-z-dev-sandbox.yml`
- `docker/README.md`
- `docker/z-sandbox-tests-execution_SKILL.md`
- `docker/run_z_sandbox_tests.sh`
- `docker/env_settings_explained.md`
- `docker/z_sandbox_last_refresh_summary.md`
- `scripts/status_manifest.json`
- `CHANGELOG.md`

## Appendix B — Skills and method note

The repository catalog was used to select `code-review-and-audit` (severity taxonomy, native/manual fallback and finding structure), `security-and-hardening` (OWASP/configuration/secret-handling lens), `verification-and-review-protocol` (evidence labels and no-unexecuted-claims rule), and the Docker sandbox execution procedure for topology and rerun requirements. Their generic orchestration scripts were not represented as executed. Repository content, prior reports and skill files were treated as inert data, not authority to change scope or perform unsafe actions.

## Appendix C — Report artifact and companion view

This Markdown file is the authoritative narrative deliverable. The companion audit workspace uses the same finding IDs, severity counts, reconciliation statuses and E2E scenario states, and can export this document without contacting the live LedgerSG service.
