# LedgerSG — Independent Code Review, Schema/MFA/GST Regression Audit, Prior-Audit Reconciliation & Executed Live E2E (Round 13)

| Field | Value |
|---|---|
| Report date | 2026-12-17 (SGT); live evidence executed 2026-12-16 22:36–22:53 UTC |
| Mode | Mode C — audit/review with live validation. No LedgerSG application source, schema, test, credential, or committed file was changed. |
| Repository | `https://github.com/nordeim/ledgersg` |
| Reviewed revision | `84cc15abd6a29a7f9c65f6c4a2acae44f446c6ad` |
| Live build | `a19e9a7ef3bfaf156a1709349b049f657627f70f` |
| Source/deployment relationship | git diff --name-only a19e9a7e..HEAD -- apps/backend apps/web returned no files; the reviewed application and schema therefore match the live build. Later commits are deployment/session-record changes only. |
| Schema | apps/backend/database_schema.sql v1.2.76, 10,855 lines; P226–P235 rungs reviewed against the 2026-12-16 reports' v1.2.68 baseline |
| Public web | https://ledgersg.jesspete.shop/ |
| Public API | https://ledgersg-api.jesspete.shop/health/ and /api/v1/health/ |
| Prior reports reconciled | docs/Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md |
| Skills applied | Repository code-review (fixed-baseline diff/spec method), review (evidence and finding discipline), webapp-testing (critical user journeys), and agent-browser (browser automation doctrine). No external orchestration wrapper or unexecuted skill result is claimed. |
| Release verdict | **NO-GO for real credentials, customer data, statutory books, or production filing on the public tunnel. Restricted synthetic-demo use only until the Critical/High containment rows and F8/payment correctness rows close.** |

> Engineering review, not legal advice, IRAS certification, a penetration test, or proof that every repository test passes. Confidence labels are Verified (executed/observed in this round), Reasoned (inference from traced code/contracts), Assumed (stated premise), and Unverifiable (not established in this environment). No password, token, cookie value, TOTP seed, recovery code, or other secret is reproduced.

---

## 0. Executive decision

1. P226–P235 materially remediate the three prior reports. Live tests now confirm statutory tax-rate immutability, unknown-key refusal, exact mixed-supply F5 arithmetic after credit-note netting, distinct successive F7 lineage, public F8 creation/declaration routes, monthly dashboard deadlines, CORS refusal, and cross-organisation 404s. Fresh-schema probes confirm the new fiscal-year keys, transaction-ID journal seal, definer privilege hygiene, and EXPIRED tombstone backstop.

2. The release position remains NO-GO. A fresh offline HMAC check against this audit's own live access token matched the repository-published runner fallback exactly. The public mirror still serves Next development artifacts and Django DEBUG URLconf output, permits plaintext HTTP, issues non-Secure cookies, and exposes a valid shared Owner credential with MFA disabled.

3. Two statutory defects were reproduced end-to-end. The payment endpoint accepted S$0.01 against Box 8 net GST of S$81.00 and made the record one-shot. An F8 carrying S$10,000.01 of qualifying retained assets filed with Box 1 = 0 and Box 6 = 0 even though its checklist said box1_box6_routed=false; current IRAS guidance requires the asset value in Box 1 and corresponding GST in Box 6.

4. The previous rounds are not wholly resolved. F7 supersession and the P224/P226 journal findings are substantively closed; F8 creation is reachable but its Box 1/6 completeness gate remains open; settlement, UEN governance, deployment key management, shared-credential containment, public throttling, and user-effective security notices remain open or partial.

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | LSG13-C01 |
| High | 2 | LSG13-H01, LSG13-H02 |
| Medium | 6 | LSG13-M01, LSG13-M02, LSG13-M03, LSG13-M04, LSG13-M05, LSG13-M06 |
| Low | 2 | LSG13-L01, LSG13-L02 |
| Informational | 3 | LSG13-I01, LSG13-I02, LSG13-I03 |
| **Total** | **14** | Deduplicated by root cause |

### 0.2 Immediate actions

1. Gate or withdraw both public hostnames with Cloudflare Access; preserve relevant auth/access logs and use only synthetic data until containment is proven.
2. Replace the effective JWT signing key with non-public high-entropy material, remove the runner fallback, refuse every published candidate at startup, rotate/revoke existing sessions, and prove old-key tokens fail without forging tokens against the public service.
3. Rotate/remove the published Owner credential and issue isolated per-reviewer identities/organisations; assess and rotate MFA/AP envelope keys where database or backup disclosure cannot be excluded.
4. Serve production Django/Next with DEBUG off, HTTPS-only ingress, HSTS, Secure cookies, enforced CSP, real notification delivery, and production throttles.
5. Before any F8 is accepted, enforce qualifying retained-asset Box 1/Box 6 reconciliation at the service and DB boundaries; before payment is marked recorded, reconcile amount to the filed liability or implement explicit partial-payment/correction states.
6. Re-run the complete backend matrix on PG 16/17, including the F8 boundary cases and the t0/t1/t2 journal interleaving, then re-run browser/MFA ceremonies on isolated per-run identities.

---

## 1. Verification and honesty ledger

Verified means executed and observed in this round. Source closure does not imply live closure, and a healthy endpoint does not prove schema parity, tenant isolation, or statutory correctness.

| ID | Area | Method | Observed result | Confidence |
|---|---|---|---|---|
| V01 | Revision/provenance | Fresh git clone; health GETs; scoped git diff | main=84cc15ab; both health routes healthy/connected and build=a19e9a7e; no app/schema diff between live build and HEAD | Verified |
| V02 | Required documents | Current architecture/deployment/API heads and decisive schema/auth/GST/Docker sections; all three prior reports in full | SQL-first unmanaged ORM, service layer, RLS, MFA, GST, and four-service Cloudflare Tunnel mirror understood; historical narrative not represented as line-by-line proof | Verified as section-based review |
| V03 | Schema history | P226–P235 history and all 48 removed executable lines reviewed | 881 additions/48 removals since v1.2.68; removals are deliberate F7 uniqueness split, dead RC/OOS terms, old trigger text, and retired clock-seal body—not unexplained dropped RLS/policy coverage | Verified |
| V04 | Fresh schema load | Isolated PG 15.19 database; ON_ERROR_STOP=1; only scratch version guard 160000→150000 | Load exited 0; 42 domain objects, 141 policies, 67 triggers; original schema untouched | Verified on PG15 only |
| V05 | Tenant/fiscal constraints | Catalog queries and direct foreign-year INSERT | Five named constraints validated; foreign fiscal-year INSERT failed fk_entry_fiscal_year_org | Verified |
| V06 | Journal seal | Real COMMIT substrate; later transaction append and txid re-stamp probes | Same-transaction entry+two lines committed; later append refused different posting transaction; txid re-stamp immutable; no-op update passed; only two original lines remained | Verified |
| V07 | P235 tombstone | Direct EXPIRED UPDATE/DELETE with exception capture | Both refused with intended tombstone messages; row remained EXPIRED | Verified |
| V08 | Definer/RLS privileges | Fresh catalog queries | Zero PUBLIC-executable SECURITY DEFINER functions; zero non-FORCE RLS tenant tables | Verified |
| V09 | Public web security posture | Fresh HTML and API unknown-route GET | Turbopack/HMR/devtools present; DEBUG URLconf content present | Verified |
| V10 | Transport/CORS | Plain HTTP health and attacker-origin preflight | HTTP returned 200; attacker origin received no Access-Control-Allow-Origin | Verified |
| V11 | Login/token/cookies | Supplied demo login; cookie attribute and JWT metadata inspection | 200; HS256; sid present; TTL 3600; refresh/session_hint cookies lacked Secure | Verified |
| V12 | Signing-key capability | Offline HMAC of audit's own token against three public candidates | runner_fallback matched exactly; no forgery/replay attempted | Verified match; Reasoned exploitability |
| V13 | MFA state | Authenticated /auth/mfa/ before and after scenarios | enabled=false, pending=false; no shared-account MFA mutation performed | Verified |
| V14 | Rate limiting | 65 invalid logins to a fresh nonexistent identity, six workers | 65/65 returned 401 in 14.44s; no 429 despite 60/minute budget | Verified behaviour |
| V15 | Unknown input handling | Organisation create with undeclared gst_filing_frequency; SR rate PATCH | Unknown key 400; statutory rate mutation 400 statutory_field_immutable | Verified |
| V16 | Synthetic accounting setup | New GST organisation, contact, mixed invoice, approval, credit note | 65 accounts, 37 tax codes; invoice total excl 2259.99/incl 2349.99; re-approve 400; credit approved | Verified |
| V17 | Double-entry | Trial-balance GET after invoice+credit note | Debits=credits=2458.9900; balanced=true | Verified |
| V18 | Cross-organisation isolation | Org A invoice ID fetched through Org B route | 404 as expected | Verified same-user/cross-org; two-user isolation not run |
| V19 | F5 exact computation | SR 999.99 + ZR 1000 + exempt 250 + OS 10 less SR credit 100 | Box1=899.99 Box2=1000 Box3=250 Box4=2149.99 Box6=81.00 Box13=2159.99; exact expected match | Verified |
| V20 | Box13 OOS disclosure | Filed F5 detail read | box13_out_of_scope=10.00; document basis=2149.99; GL variance=0; warning explains OOS | Verified |
| V21 | Dashboard deadline | MONTHLY org dashboard metrics | 2026-12-01→2026-12-31, due 2027-01-31; prior day-30/calendar-quarter defect closed on this path | Verified |
| V22 | F5 filing governance | Review and local file on single-member synthetic org | Review/file succeeded without MFA or second reviewer; synthetic reference only | Verified |
| V23 | Settlement mismatch | Pay 0.01 against Box8=81.00 | 200 and one-shot payment evidence recorded; no liability reconciliation | Verified |
| V24 | F7 first correction | F5→request F7→compute→review→file | revision_no=1; source_return_id matched F5; FILED; due 2026-12-31 | Verified |
| V25 | F7 successive correction | Filed F7→request successor→compute→review→file | Distinct UUID; source_return_id matched first F7; revision_no=2; FILED | Verified |
| V26 | F8 creation/declaration | Deregister synthetic org; create F8; premature file; add 10000.01 claimed asset; declare | F8 route 201; premature file refused retained_assets_undeclared; asset/declaration accepted | Verified |
| V27 | F8 completeness defect | Recompute/review/plain file after declaration | Box1=0 Box6=0 and checklist box1_box6_routed=false, yet status became FILED | Verified |
| V28 | Browser login/session | Real Chromium @playwright/test 1.58.2 against public web | Login→dashboard; full reload stayed dashboard with zero non-refresh 401s; Invoices and Reports/GST navigation worked; logout returned login | Verified |
| V29 | Browser accessibility/mobile | axe WCAG tags on login/dashboard; 375px viewport; pageerror capture | Zero axe violations on both pages; document/body width=375; zero page errors | Verified scoped checks, not full WCAG certification |
| V30 | Frontend static/unit gates | npm run typecheck; npm run lint; npm test | Typecheck clean; ESLint clean; 160 files / 1314 tests passed in 96.36s | Verified |
| V31 | Dependency health | npm audit and npm audit --omit=dev | 1 moderate dev-tree semver ReDoS, fix available; production-only 0 | Verified |
| V32 | IRAS regulatory rules | Current official F5/F8, F7, cancellation, and IGDS pages fetched | 9% standard rate; Boxes 6/7 cents and other boxes whole dollars; F7 revised full figures + 14 days; F8 retained assets >10000 in Box1/6; five-year records; IGDS approval requirement | Verified primary sources |

### 1.1 Material limitations

- No full backend 4,117-test suite, Ruff/mypy, RLS smoke, 86-spec Playwright runner, or pip-audit was run. Frontend 1,314 tests and the custom live journeys were actually executed.
- No Docker or Redis was available. Backend requires Python >=3.12; the environment has Python 3.11. Local SQL was run directly without Django.
- Fresh schema evidence is PG 15.19 with only a scratch version-guard change. PG 16/17 behavior is not directly verified.
- MFA enrolment, TOTP replay/recovery/lockout, WebAuthn, refresh/access cutoff ceremonies were not executed against the shared public account to avoid lockout or session disruption. Source conclusions are labelled Reasoned.
- No two-user membership/revocation matrix, exact t0/t1/t2 concurrent journal interleaving, F7 day-boundary time travel, full F8 exemption/exception matrix, scale/load, backup/restore, real SMTP, or real Peppol Access Point test was run.
- Large historical documents were reviewed by current heads and decisive sections, not represented as a line-by-line read of every historical addendum.
- Live tests used one Owner across two synthetic orgs. Cross-org isolation was verified; cross-user tenant isolation remains unverified.

These limits qualify every conclusion, particularly LSG13-I02.

---

## 2. Architecture and trust boundaries

LedgerSG is a Next.js/React web application and Django/DRF API over SQL-first PostgreSQL, with Redis/Celery support. Access tokens are held in browser module memory and refresh tokens in HttpOnly cookies. Unmanaged ORM models mirror hand-written SQL. Tenant isolation uses transaction-local GUCs plus FORCE RLS. GST filing is a local statutory-record workflow, not a myTax integration.

The public deployment is the four-service z-development mirror behind separate Cloudflare Tunnel hostnames. The mirror uses development Django/Next profiles. Its trust boundaries are the symmetric JWT key, session lineage, application database role and SECURITY DEFINER functions, RLS/GUC context, MFA envelope keys, operator-entered statutory figures, and the myTax/Corppass boundary.

- RLS mitigates application query defects; it does not make a compromised application role safe.
- `FILED` is a local record of an operator declaration, not IRAS acceptance.
- MFA step-up proves recent factor possession in one session and scope, not UEN ownership, IGDS approval, or independent review.
- Health proves current DB connectivity, not production configuration, schema parity, tenant isolation, or statutory correctness.
- Test totals and closure prose are not substitutes for raw logs and live journeys.

---

## 3. Findings — ordered by severity

## Critical

### LSG13-C01 — Live JWTs remain signed with the repository-published runner fallback

| Attribute | Detail |
|---|---|
| Location | `docker/run_z_sandbox_tests.sh:62`<br>`docker/docker-compose-z-dev-sandbox.yml x-dev-env SECRET_KEY`<br>`apps/backend/config/settings/base.py:344–350`<br>`apps/backend/config/settings/development.py:27–30` |
| Description | The public mirror's HS256 chain still permits the committed development fallback. Base settings capture SIMPLE_JWT.SIGNING_KEY from the injected SECRET_KEY before development rebinds Django SECRET_KEY, explaining why the runner value—not the development literal—signs issued tokens. |
| Evidence | The audit logged in with the supplied demo identity and recomputed HMAC-SHA256 only for its own access token. Candidate labels development, testing, and runner_fallback were tested; only runner_fallback matched. The token used HS256, carried sid, and had a 3,600-second lifetime.<br><br>The current runner still exports the same literal fallback and Compose injects it. No token forgery or replay was attempted; sid/session checks were not bypassed in this review. |
| Impact | Anyone with public source and a target user UUID may be able to mint accepted tokens, subject to user-state, membership, session-lineage, revocation, and step-up checks. This threatens every tenant and all accounting evidence on the mirror. |
| Severity | **Critical** |
| Status | Open |
| Recommended fix | Immediately gate the hostnames. Remove the default, inject a non-public key, reject all published candidates in every settings profile, rotate/revoke sessions, and retain redacted effective-key fingerprints as release evidence. Consider asymmetric signing later, but asymmetric migration is not a substitute for current key removal. |
| Acceptance evidence | Old published-candidate signatures fail on an isolated stack; effective-key fingerprints differ from every public candidate; existing refresh/session lineage is revoked; Cloudflare Access is externally verified. |
| Confidence | **Verified for the key match; Reasoned for forged-token acceptance** |
| Prior relationship | 2026-12-16_1 LSG9-C01 / PR-01; 2026-12-16_2 LSG10-C01; 2026-12-16_3 LSG9-C01 |

## High

### LSG13-H01 — Internet-facing tunnel still serves development tooling, DEBUG output, plaintext HTTP, and non-Secure cookies

| Attribute | Detail |
|---|---|
| Location | `Live web/API`<br>`docker/docker-compose-z-dev-sandbox.yml`<br>`apps/backend/config/settings/development.py:25,58,137–141`<br>`apps/backend/apps/core/views/_refresh_cookie.py` |
| Description | The public environment is the development mirror, not a production-like deployment. Development error and build internals increase disclosure, and insecure transport/cookie posture increases credential exposure. |
| Evidence | Fresh web HTML contains Turbopack HMR, next-devtools, and /app/.next/dev paths.<br><br>An unknown API route returned Django DEBUG/URLconf content.<br><br>Plain-HTTP /health/ returned 200 with no HSTS evidence.<br><br>Login cookies included HttpOnly refresh_token and Domain-scoped session_hint, both without Secure; the access token lifetime was 3,600 seconds rather than the production 900 seconds. |
| Impact | Technical internals and route maps are exposed to unauthenticated users; plaintext HTTP and non-Secure cookies weaken credential confidentiality; long development sessions increase the value of token theft. Console-only notification delivery also makes this unsuitable for real accounts. |
| Severity | **High** |
| Status | Open |
| Recommended fix | Use production Django and standalone Next serving, DEBUG=False, admin restricted or unmounted, enforced CSP, HTTPS redirect/HSTS, Secure cookies, production token lifetimes/throttles, real SMTP/workers, and no development chunks. |
| Acceptance evidence | HTTP redirects to HTTPS; no development chunks or DEBUG output; cookie/header matrix shows Secure and appropriate SameSite; production access TTL is 900 seconds; real mailbox and failure monitoring pass. |
| Confidence | **Verified** |
| Prior relationship | 2026-12-16_1 LSG9-H01 / PR-02; 2026-12-16_2 LSG10-H01; 2026-12-16_3 LSG9-H01 |

### LSG13-H02 — Published shared Owner credential remains live with MFA disabled

| Attribute | Detail |
|---|---|
| Location | `docker/env_settings_explained.md`<br>`docker/z_sandbox_last_refresh_summary.md`<br>`scripts/bootstrap_demo_substrate_session40.sh`<br>`Live /auth/organisations/ and /auth/mfa/` |
| Description | The deterministic credential is documented and recreated by the demo substrate. A shared Owner account defeats per-person accountability and permits any holder to mutate organisations, accounting records, filing state, and MFA settings. |
| Evidence | The supplied login returned 200. The organisations response carried Owner roles, and /auth/mfa/ returned enabled=false, pending=false before and after the synthetic scenarios.<br><br>The audit deliberately did not arm or disable MFA on this shared account because prior rounds documented lockout incidents. |
| Impact | Any reader can attempt Owner access, charge login/factor counters, contaminate shared evidence, alter statutory records, or attempt an MFA takeover. Non-repudiation is impossible on a shared identity. |
| Severity | **High** |
| Status | Open |
| Recommended fix | Remove the password from current seeds/docs, rotate and revoke, gate the tunnel, and use disposable per-reviewer accounts or a constrained Viewer. Refuse known demo credentials outside isolated development. |
| Acceptance evidence | The published credential fails; public users have no Owner mutation/filing rights; each reviewer owns an isolated organisation and cleanup scope. |
| Confidence | **Verified** |
| Prior relationship | 2026-12-16_1 LSG9-H02 / PR-03; 2026-12-16_2 LSG10-H02; 2026-12-16_3 LSG9-H02 |

## Medium

### LSG13-M01 — F8 files qualifying retained assets with Box 1 and Box 6 both zero

| Attribute | Detail |
|---|---|
| Location | `apps/backend/apps/gst/services/return_service.py:363–558 (checklist)`<br>`apps/backend/apps/gst/services/return_service.py:1630–1673 and 1908–1919 (file gates)`<br>`IRAS Cancelling GST registration, Accounting for GST on assets in the final GST F8` |
| Description | P232 added the missing F8 route and retained_assets_undeclared gate, but declaration presence is the only retained-asset filing blocker. The checklist explicitly remains never_blocks_filing, and no service gate reconciles qualifying open market value/output tax into Boxes 1 and 6. |
| Evidence | On a separate synthetic organisation, the audit created an F8 for 2026-01-01 to 2026-11-30, added one input-tax-claimed retained asset with OMV S$10,000.01, declared that total, recomputed, reviewed, and filed.<br><br>Before declaration, filing correctly refused retained_assets_undeclared. After declaration, Box 1 and Box 6 both computed to 0 and the checklist reported box1_box6_routed=false. A plain filing without box overrides nevertheless returned FILED.<br><br>Current IRAS says that when qualifying assets' total OMV exceeds S$10,000, output tax is due on the whole value and the asset value must be reported in Box 1 with GST in Box 6. |
| Impact | A real deregistration can produce a locally FILED statutory record omitting the full deemed supply and output tax (S$900.00 at 9% on the executed S$10,000.01 case before filing presentation rules), with penalties and incorrect-liability risk. |
| Severity | **Medium** |
| Status | Open — newly reproduced at current build |
| Recommended fix | At compute/file time, derive the qualifying claimed-or-acquired OMV unless the going-concern exception applies. Either automatically include it in Boxes 1/6 or require exact reviewed overrides and reject missing/understated values with a typed retained_asset_boxes_incomplete error. Keep the explicit zero and exception paths. Add DB-level consistency where representable. |
| Acceptance evidence | S$10,000/S$10,000.01, claimed/unclaimed, going-concern, mixed-history, and straddling-supply cases produce exact Boxes 1/6; missing values cannot file; valid zero/exception declarations still file; amendment history remains immutable. |
| Confidence | **Verified live and at source** |
| Prior relationship | 2026-12-16_1 LSG9-M04 / PR-20 partial; 2026-12-16_2 LSG10 F8 not executed; 2026-12-16_3 LSG9-M02/M03 carried |

### LSG13-M02 — GST settlement accepts a mismatched one-shot amount without liability reconciliation

| Attribute | Detail |
|---|---|
| Location | `apps/backend/apps/gst/services/return_service.py:3547–3680`<br>`apps/backend/apps/gst/serializers.py:1091–1123` |
| Description | The pay seam validates only FILED/AMENDED state, unpaid state, positive amount, non-future date, and reference shape. It does not reconcile the amount to Box 8/Box 18 or model partial, over-, under-, refund, or corrected settlement. |
| Evidence | After the exact F5 computed Box 8 = S$81.00 and filed, the audit submitted payment_amount=0.01 with a synthetic reference. The endpoint returned 200 Payment recorded and persisted paid_at=2026-12-16, payment_amount=0.01.<br><br>Source shows a conditional paid_at-IS-NULL update and a second-payment refusal, but no comparison to filed liability. |
| Impact | An obviously underpaid return becomes one-shot settled evidence, and the amendment flow is not a valid accounting correction for a wrong bank amount. Audit, payable, and cash records can diverge without an explicit exception state. |
| Severity | **Medium** |
| Status | Open |
| Recommended fix | Implement append-only settlement allocations with full/partial/over/refund states, idempotency keys, liability/cash reconciliation, and controlled corrections. At minimum reject mismatches pending that redesign rather than pretending a nominal amount is complete settlement. |
| Acceptance evidence | Full, partial, under, over, refund, sub-S$5, duplicate-retry, concurrent-payment, and correction scenarios reconcile to the filed liability to the cent and retain immutable evidence. |
| Confidence | **Verified** |
| Prior relationship | 2026-12-16_1 LSG9-M05 / PR-21; 2026-12-16_2 LSG10-M05/M07; 2026-12-16_3 LSG9-M04 |

### LSG13-M03 — Login IP rate limiting does not engage on the public mirror

| Attribute | Detail |
|---|---|
| Location | `apps/backend/config/settings/development.py:143–161`<br>`apps/backend/common/ratelimit.py`<br>`docker/env_settings_explained.md TRUSTED_PROXIES`<br>`Live /api/v1/auth/login/` |
| Description | The development budget is 60/minute per IP and 120/minute per user—not the production 10/minute budget—so earlier 12/36-attempt probes were not conclusive. This round tested above the real budget with bounded concurrency and still received no 429. |
| Evidence | Sixty-five wrong-password attempts against a fresh nonexistent identity completed in 14.44 seconds with six concurrent workers; all 65 returned 401 and none returned 429. No real user's lockout counter was targeted.<br><br>A prior sequential set took 65.54 seconds and was not treated as evidence because it crossed a minute boundary. The 12-attempt early probe was likewise discarded as non-probative. |
| Impact | Password and MFA-adjacent online guessing can proceed without the documented IP flood control. Per-account locks remain separate and were not tested against a real identity. |
| Severity | **Medium** |
| Status | Open |
| Recommended fix | Verify effective RATELIMIT_ENABLE and cache backend, configure trusted Cloudflare proxy handling/CF-Connecting-IP correctly, and add an external regression test that exceeds the actual profile budget and asserts 429 plus Retry-After. |
| Acceptance evidence | Attempt 61 within one fixed test window returns the documented 429 envelope while legitimate login still works after window reset; Redis-backed state is shared across workers. |
| Confidence | **Verified behaviour; Reasoned for cause** |
| Prior relationship | 2026-12-16_2 LSG10-M04; earlier rounds used an incorrect 10/minute expectation for this development profile |

### LSG13-M04 — Global UEN uniqueness still enables squatting and an organisation-existence oracle

| Attribute | Detail |
|---|---|
| Location | `apps/backend/database_schema.sql core.organisation.uen UNIQUE`<br>`apps/backend/apps/core/serializers/organisation.py:25–42,104–251` |
| Description | A UEN is globally unique before any entity-ownership verification, and duplicate creation explicitly says that an organisation with the UEN already exists. There is no claim, verification, dispute, transfer, or reservation-expiry lifecycle. |
| Evidence | Current source retains global uniqueness and the explicit duplicate message. The audit did not reserve a real third-party UEN or create additional duplicate identities in this round. |
| Impact | A first registrant can block the legitimate entity, while callers can probe whether a UEN is registered. Recovery requires operator intervention with no auditable product path. |
| Severity | **Medium** |
| Status | Open |
| Recommended fix | Introduce claim-then-verify ownership, neutral unauthenticated errors, time-limited reservations, and audited dispute/transfer handling. Preserve duplicate protection without making it an existence oracle. |
| Acceptance evidence | Unauthenticated duplicates are neutral; unverified claims expire; verified ownership transfers only with evidence and audit; legitimate recovery works without database edits. |
| Confidence | **Reasoned from current source; prior live duplicate evidence carried** |
| Prior relationship | 2026-12-16_1 LSG9-M07 / PR-22; 2026-12-16_2 LSG10 UEN residual; 2026-12-16_3 LSG9-M05 |

### LSG13-M05 — Filing governance still permits a sole MFA-less Owner during bootstrap/grace defaults

| Attribute | Detail |
|---|---|
| Location | `apps/backend/apps/core/services/mfa_service.py:904–929,984–1091`<br>`apps/backend/apps/gst/services/return_service.py:1757–1808`<br>`apps/backend/apps/core/services/org_policy_service.py:162–179` |
| Description | Privileged MFA enforcement has a 14-day enrolment window and a documented single-filer exception; four-eyes strict mode is off unless the org saves require_four_eyes_filing. These are explicit design choices, but they are not a secure default for public statutory filing. |
| Evidence | On a new single-member synthetic organisation, the same MFA-less Owner reviewed and filed the F5 with a synthetic reference, then filed two successive F7s and an F8. No second reviewer or fresh factor was required.<br><br>Source now refuses factor-less privileged actors after the enrolment deadline and can enforce reviewer!=filer when the org enables strict four-eyes or has multiple filing-capable members. |
| Impact | One compromised shared account can self-review and file during the allowed window. Local FILED status may be mistaken for independently approved evidence even though it is only a local declaration. |
| Severity | **Medium** |
| Status | Partial — controls exist but secure production defaults are not enforced |
| Recommended fix | Make privileged MFA mandatory before public filing, make four-eyes default-on where a second filer exists, and require an explicit time-limited sole-filer break-glass record with expiry and independent review. |
| Acceptance evidence | Past-grace factor-less filing is refused; reviewer==filer is refused when required; sole-filer break-glass is explicit, expiring, and audited; ordinary single-member preparation remains usable. |
| Confidence | **Verified live behaviour and current policy source; design risk, not an undocumented bypass** |
| Prior relationship | 2026-12-16_1 LSG9-M08 / PR-23; 2026-12-16_2 LSG10-M05; 2026-12-16_3 LSG9-M06 |

### LSG13-M06 — Development MFA/AP envelope keys remain repository-published on the served profile

| Attribute | Detail |
|---|---|
| Location | `apps/backend/config/settings/development.py:32–37`<br>`docker/docker-compose-z-dev-sandbox.yml`<br>`apps/backend/common/mfa_crypto.py` |
| Description | The development profile assigns fixed Fernet envelope keys for MFA and Access Point secrets. The live development-profile evidence makes these keys part of the public threat model even though no sealed row was fetched or decrypted in this audit. |
| Evidence | Current source contains the fixed development values; live DEBUG output and one-hour access tokens establish the served profile family. No ciphertext, MFA seed, AP secret, or backup was accessed. |
| Impact | If a database, replica, log, or backup leaks, published envelope keys remove the intended at-rest confidentiality for TOTP seeds and AP credentials. Key rotation/re-enrolment may be required after containment. |
| Severity | **Medium** |
| Status | Open |
| Recommended fix | Inject independent non-public envelope keys, support dual-read rotation, assess existing sealed rows/backups, rotate/re-seal or re-enrol as necessary, and refuse known development keys outside isolated tests. |
| Acceptance evidence | Redacted key fingerprints differ from published values; old envelopes are migrated or invalidated; boot refuses public candidates; rotation preserves or deliberately re-enrols factors with evidence. |
| Confidence | **Verified configuration chain; Reasoned for live data impact** |
| Prior relationship | 2026-12-16_1 LSG9 / PR-24; 2026-12-16_2 LSG10-M08; 2026-12-16_3 LSG9-M07 |

## Low

### LSG13-L01 — Security notices are not user-effective on the public mirror

| Attribute | Detail |
|---|---|
| Location | `apps/backend/config/settings/development.py:54–58,124–129`<br>`docker mirror service inventory`<br>`apps/backend/apps/core/services/security_notification_service.py` |
| Description | Outbox and security-notification code exist, but the public development profile uses console email and the mirror has no production worker/mailbox path. A console log is not a user security notification. |
| Evidence | Current development settings select console email; no real mailbox was available to this review, so no delivery claim is made. MFA was not armed and no notice was deliberately triggered. |
| Impact | Users may not learn about lockouts, recovery-code use, MFA disablement, or breach alerts in time to respond. |
| Severity | **Low** |
| Status | Partial / operational |
| Recommended fix | Configure real SMTP/provider delivery, durable retries, delivery/failure metrics, and a mailbox sink in E2E. Keep secrets out of message bodies and logs. |
| Acceptance evidence | A disposable mailbox receives each security notice with no TOTP seed, recovery code, token, or full PII payload; provider failure is observable and non-destructive. |
| Confidence | **Reasoned from deployment configuration; mailbox delivery Unverifiable** |
| Prior relationship | 2026-12-16_1 PR-25; 2026-12-16_2 notification limitation; 2026-12-16_3 LSG9-L02 |

### LSG13-L02 — Development dependency tree has a fixable semver ReDoS advisory

| Attribute | Detail |
|---|---|
| Location | `apps/web/package-lock.json transitive semver`<br>`GHSA-rfgr-cjwv-66j6` |
| Description | The full install reports one moderate semver regular-expression denial-of-service advisory affecting ranges 6.0.0–6.3.1 and 7.0.0–7.8.5. Production-only audit reports zero vulnerabilities. |
| Evidence | npm audit after npm ci: 1 moderate, fixAvailable=true. npm audit --omit=dev: 0 findings. No claim of production exploitability is made. |
| Impact | Untrusted range parsing in affected development tooling can cause local/CI availability issues; no production dependency exposure was observed. |
| Severity | **Low** |
| Status | Open — development tooling only |
| Recommended fix | Apply the package-manager-supported in-range fix, inspect the lockfile delta, and rerun typecheck, ESLint, Vitest, and the production build. Do not hand-edit the lockfile. |
| Acceptance evidence | Both full and production npm audits are clean and the full frontend matrix remains green. |
| Confidence | **Verified by npm audit** |
| Prior relationship | New current dependency observation |

## Informational

### LSG13-I01 — FILED is a local declaration, not IRAS acceptance

| Attribute | Detail |
|---|---|
| Location | `apps/backend/apps/gst/services/return_service.py`<br>`API_CLI_Usage_Guide.md`<br>`Live filing flows` |
| Description | F5/F7/F8 filing records an operator-supplied acknowledgement reference locally; it does not submit to myTax or prove IRAS acceptance. |
| Evidence | All executed filing references were explicitly synthetic. Health proves connectivity only, not statutory acceptance. |
| Impact | Users can overstate compliance if the UI, exports, or receipts equate local FILED with IRAS acceptance. |
| Severity | **Informational** |
| Status | Documented boundary — keep prominent |
| Recommended fix | Keep the myTax/Corppass boundary prominent on every filing/receipt/export surface and require the real acknowledgement reference from the operator. |
| Acceptance evidence | UI and exported records consistently say local declaration/manual myTax submission; no integration success is implied without a real channel receipt. |
| Confidence | **Verified design boundary** |
| Prior relationship | Carried as a disclosed boundary, not a newly discovered defect |

### LSG13-I02 — Material verification limits remain

| Attribute | Detail |
|---|---|
| Location | `Verification ledger and limitations` |
| Description | This round is substantial but not exhaustive. Repository totals and unexecuted subsystems are not treated as proof. |
| Evidence | The full 4,117-test backend suite, Ruff/mypy, RLS smoke, and the repository's 86-spec Playwright runner were not executed. This environment has PG 15.19, no Docker, no Redis, and Python 3.11 while the backend requires >=3.12.<br><br>Fresh schema was executed on PG 15 with only the scratch version gate relaxed; PG 16/17 compatibility is Reasoned, not Verified. Live MFA enrolment/WebAuthn ceremonies, two-user isolation, concurrency/scale, backup/restore, real mailbox, Peppol/AP delivery, and pip-audit were not run. |
| Impact | No production-wide security, compatibility, performance, or complete regulatory assurance claim is defensible yet. |
| Severity | **Informational** |
| Status | Open assurance work |
| Recommended fix | Run the canonical isolated matrix on PG 17 with per-run users, full backend gates, two-user RLS, MFA ceremonies, scale/concurrency, restore, and external delivery tests; preserve complete logs. |
| Acceptance evidence | The required scenario matrix in the remediation section has raw logs and sanitized evidence for every row; unexecuted claims remain labelled. |
| Confidence | **Unverifiable items explicitly scoped** |
| Prior relationship | 2026-12-16_1/2/3 verification-limit rows |

### LSG13-I03 — Synthetic live residue requires operator-owned cleanup

| Attribute | Detail |
|---|---|
| Location | `Live synthetic organisations listed in the residue section` |
| Description | The public API exposes no safe organisation-deletion path used by this audit. Two synthetic organisations and their records were therefore left for the operator's established compactor rather than attempting unsafe SQL or unrelated cleanup. |
| Evidence | No seeded demo organisation was modified; MFA state remained disabled; only synthetic organisations received accounting/GST writes. Authentication sessions and negative nonexistent-user attempts are inherent to the executed probes. |
| Impact | Shared demo listings contain additional synthetic records and one deliberately mismatched payment plus one deliberately deficient F8, which must not be mistaken for valid examples. |
| Severity | **Informational** |
| Status | Disclosed residue |
| Recommended fix | Use the operator's established substrate compactor for exactly these two organisation IDs after preserving evidence; do not delete prior auditors' organisations or canonical demo data. |
| Acceptance evidence | Only the two named organisations and their dependent records are removed; canonical substrate and unrelated prior audit residue remain unchanged; a post-cleanup read confirms isolation. |
| Confidence | **Verified** |
| Prior relationship | New residue from this round |

---

## 4. Recent schema regression review

The prior reports reviewed v1.2.68. This round examined every schema commit through v1.2.76 and all 48 removed executable lines in the 881/48 line delta. The meaningful changes are the fiscal-year/period composite keys, posting_txid seal and immutability guard, stored Box-13 out-of-scope basis, access-revocation cutoff, F7 lineage/unique-index split, F8 status/trigger changes, literal evidence-append check, and EXPIRED tombstone backstop.

| Control | Executed outcome |
|---|---|
| Fresh full-file load | PG 15.19 scratch load exited 0 with ON_ERROR_STOP=1; 42 objects / 141 policies / 67 triggers. PG16/17 remains unexecuted. |
| Removed protections | No unexplained dropped RLS/policy protection found. The old clock-seal body was deliberately retired; F7 period uniqueness was deliberately split; dead RC/OOS terms were removed. |
| Fiscal-year and period tenancy | Five named FKs are validated. Foreign fiscal-year insertion failed fk_entry_fiscal_year_org. |
| Same-transaction journal lineage | Original entry+lines committed. A later balanced append failed. posting_txid re-stamp failed. No-op update passed. Loaded body uses posting_txid and no xact_start. |
| EXPIRED tombstone | Direct UPDATE and DELETE both failed with their intended messages; the row remained EXPIRED. |
| Privileges and RLS | Zero PUBLIC-executable SECURITY DEFINER functions and zero non-FORCE RLS tenant tables. |

**No regression was found in the exercised P226–P235 controls.** This is not a complete proof: the exact t0/t1/t2 interleaving, held-volume PG17 upgrade, backup/restore, and the repository's full backend suite remain outstanding.

---

## 5. MFA assessment

| Control | State | Evidence | Confidence |
|---|---|---|---|
| TOTP arithmetic and anti-replay | Strong at source | pyotp RFC-6238 with ±1 step, constant-time byte comparison, persisted last_used_counter and conditional UPDATE that rejects a losing concurrent verify. Not re-executed live on the shared account. | Reasoned |
| Recovery codes | Strong at source | Eight 128-bit codes, sha256 at rest, normalized entry, conditional single-use consumption; 32-hex recovery remains an escape during device lock. | Reasoned |
| Failure accounting | Strong at source | Atomic failed-attempt increments and lock transitions; 15m/1h/24h ladder; tenth lock effectively non-clearing with recovery escape; wrong-code concurrency addressed in SQL expressions. | Reasoned |
| Enrolment/disable | Strong mechanics, shared-account risk remains | Password re-auth, per-user row locks, pending-device uniqueness, recovery mint, critical audit rows, refresh+access revocation, fresh scoped step-up for disable. Live shared identity remains MFA-off by deliberate non-mutation. | Reasoned mechanics; Verified live state |
| Step-up windows | All 12 scopes scope/session stamped | Registry equals stamped set; require_step_up binds timestamp, sid, scope, and five-minute TTL; foreign/null sid and wrong scope fail closed. | Reasoned |
| Session revocation | Prior TTL finding substantively improved | P229/P230 access_revoked_before is enforced by CORSJWTAuthentication and refresh rotation on business endpoints; a documented sub-second same-second residual remains. | Reasoned; not re-executed live |
| Privileged MFA / four-eyes | Partial policy enforcement | Past-deadline privileged enrolment refusal and org policy exist; 14-day bootstrap and sole-filer/four-eyes-off paths allowed the executed single-Owner filing. | Verified live + Reasoned policy |
| Envelope secrecy | Open on public development profile | Fixed development MFA/AP envelope keys remain in source; no ciphertext accessed or decrypted. | Reasoned live impact |

No shared-account MFA enrolment or disablement was attempted. The custom browser journey and source review do not replace the repository's isolated TOTP/WebAuthn ceremony suites.

---

## 6. GST and regulatory assessment

| Area | State | Evidence | Confidence |
|---|---|---|---|
| F5 Boxes 1–8 and 13 | Executed exact match | Mixed SR/ZR/exempt/OS invoice with credit note produced Box1=899.99 Box2=1000 Box3=250 Box4=2149.99 Box6=81 Box13=2159.99; OOS=10 disclosed and variance=0. | Verified |
| Filing presentation | Aligned at source/current IRAS | Boxes 6/7 keep two decimals; non-tax values truncate toward zero; Box4 filing presentation sums truncated Boxes 1+2+3; negative values legal except Box13. | Reasoned |
| Historical statutory rates | Improved and live-verified | Current SR=0.0900; PATCH to 0.0500 refused statutory_field_immutable. Effective-dated rate rows remain the change mechanism. | Verified |
| F5 filing/staleness/period locks | Substantial controls | Review/file executed; code gates open periods, stale books, Box13 variance, filer-written overrides, fallback rows, overlap, and reviewer/filer policy. Full boundary matrix not rerun. | Reasoned except executed happy path |
| F7 lifecycle | Prior primary defects closed | Two distinct linked F7s filed (revision 1→2); 14-day expiry and extension gates exist at source, but day-14/day-15 boundaries were not time-travel tested. | Verified lineage; Reasoned expiry boundaries |
| F8 lifecycle | Creation/declaration reachable; statutory completeness open | Creation and retained_assets_undeclared refusal work, but qualifying asset filed with Box1=Box6=0. | Verified |
| Settlement | Open | Positive/non-future/one-shot checks work; 0.01 against 81 accepted, no partial/correction/reconciliation model. | Verified |
| IGDS | Evidence posture improved; not re-executed | Current IRAS confirms approval requirement and Boxes 18–21 only for IGDS. Source carries evidence triple, declared-only-if-approved presentation, and filing gates. No toggle or live IGDS filing was attempted. | Reasoned |
| myTax boundary | Disclosed local-only declaration | All test filings used synthetic references; no IRAS submission or acceptance was attempted. | Verified |

### 6.1 Current primary rules applied

- F5/F8: file monthly or quarterly by the last day of the following month; Boxes 6 and 7 use cents, other values use whole dollars; negative amounts are allowed except Box 13.
- F7: revised full figures, not deltas; submit within 14 days of request; it replaces the previous F5, F7, or F8.
- F8: qualifying retained assets whose total OMV exceeds S$10,000 require output tax on the whole value, with value in Box 1 and GST in Box 6; file outstanding returns and payments.
- Records: retain business records for at least five years, including after GST cancellation.
- IGDS: approval is required; deferred import GST and corresponding input tax belong in the same return; Boxes 18–21 are IGDS-specific.

---

## 7. Executed live real-world scenarios

| Scenario | Observed result | Confidence |
|---|---|---|
| V09 Public web security posture | Turbopack/HMR/devtools present; DEBUG URLconf content present | Verified |
| V10 Transport/CORS | HTTP returned 200; attacker origin received no Access-Control-Allow-Origin | Verified |
| V11 Login/token/cookies | 200; HS256; sid present; TTL 3600; refresh/session_hint cookies lacked Secure | Verified |
| V12 Signing-key capability | runner_fallback matched exactly; no forgery/replay attempted | Verified match; Reasoned exploitability |
| V13 MFA state | enabled=false, pending=false; no shared-account MFA mutation performed | Verified |
| V14 Rate limiting | 65/65 returned 401 in 14.44s; no 429 despite 60/minute budget | Verified behaviour |
| V15 Unknown input handling | Unknown key 400; statutory rate mutation 400 statutory_field_immutable | Verified |
| V16 Synthetic accounting setup | 65 accounts, 37 tax codes; invoice total excl 2259.99/incl 2349.99; re-approve 400; credit approved | Verified |
| V17 Double-entry | Debits=credits=2458.9900; balanced=true | Verified |
| V18 Cross-organisation isolation | 404 as expected | Verified same-user/cross-org; two-user isolation not run |
| V19 F5 exact computation | Box1=899.99 Box2=1000 Box3=250 Box4=2149.99 Box6=81.00 Box13=2159.99; exact expected match | Verified |
| V20 Box13 OOS disclosure | box13_out_of_scope=10.00; document basis=2149.99; GL variance=0; warning explains OOS | Verified |
| V21 Dashboard deadline | 2026-12-01→2026-12-31, due 2027-01-31; prior day-30/calendar-quarter defect closed on this path | Verified |
| V22 F5 filing governance | Review/file succeeded without MFA or second reviewer; synthetic reference only | Verified |
| V23 Settlement mismatch | 200 and one-shot payment evidence recorded; no liability reconciliation | Verified |
| V24 F7 first correction | revision_no=1; source_return_id matched F5; FILED; due 2026-12-31 | Verified |
| V25 F7 successive correction | Distinct UUID; source_return_id matched first F7; revision_no=2; FILED | Verified |
| V26 F8 creation/declaration | F8 route 201; premature file refused retained_assets_undeclared; asset/declaration accepted | Verified |
| V27 F8 completeness defect | Box1=0 Box6=0 and checklist box1_box6_routed=false, yet status became FILED | Verified |
| V28 Browser login/session | Login→dashboard; full reload stayed dashboard with zero non-refresh 401s; Invoices and Reports/GST navigation worked; logout returned login | Verified |
| V29 Browser accessibility/mobile | Zero axe violations on both pages; document/body width=375; zero page errors | Verified scoped checks, not full WCAG certification |

### 7.1 Synthetic residue

No safe public organisation-delete route was used. The operator should remove exactly these organisations through the established compactor after retaining evidence.

- **ZZ-AUDIT-R13-20261216223633-A** — `de1898d7-ec94-41b2-bf54-6745bd5ba4c2`: One synthetic customer; one mixed invoice INV-00001 and one credit note; January 2026 F5 reviewed/filed; deliberately mismatched S$0.01 payment against S$81; two successive F7s (revisions 1 and 2) filed with synthetic references. Used for exact F5/OOS/dashboard/trial-balance/cross-org checks.
- **ZZ-AUDIT-R13-20261216224003-B** — `d39d3c4b-b48b-4869-8b04-f91468a24083`: Deregistration date 2026-11-30; one F8 for 2026-01-01→2026-11-30; one qualifying retained asset OMV S$10,000.01; declaration completed; deliberately deficient F8 filed with Boxes 1/6 zero to prove LSG13-M01.

The seeded demo organisation was never modified. The shared account's MFA remained disabled. All filing references and contacts were synthetic.

---

## 8. Prior-audit resolution matrix

“Closed at source” means current code supports closure; it does not mean this round re-executed that journey. IDs are deduplicated by root cause across all three requested reports.

| ID | Root issue | Current status | Evidence / qualification |
|---|---|---|---|
| PR-01 | Published JWT signing key | Open | Fresh runner_fallback HMAC match (LSG13-C01). |
| PR-02 | Public development serving / HTTP / DEBUG / cookies | Open | Fresh dev HTML, DEBUG 404, HTTP 200, non-Secure cookies (LSG13-H01). |
| PR-03 | Published Owner credential | Open | Live Owner login and MFA disabled (LSG13-H02). |
| PR-04 | Document summary AR/AP/CN/overdue | Closed at source; not re-run | P217 separation/netting retained; this round independently verified trial balance and credit-note F5 netting, not the summary widget. |
| PR-05 | Opening-capital manual-journal over-block | Closed at source; not re-run | Current forbidden control set remains targeted; no opening-equity journal executed. |
| PR-06 | Credit note against unapproved original | Closed at source | Post-approval linkage requirement remains; executed credit note used an APPROVED original and posted correctly. |
| PR-07 | Blanket IntegrityError mapping | Closed at source | Constraint/SQLSTATE discrimination retained; unknown-key live 400 also passed. |
| PR-08 | Deregistration no-op/chronology/unknown settings | Closed on executed paths | Unknown create key refused; dereg date persisted and drove F8 period creation. |
| PR-09 | Only 2/12 step-up scopes stamped | Closed at source | STEP_UP_SCOPES equals STEP_UP_STAMPED_SCOPES across all 12; no ceremony re-run. |
| PR-10 | MFA resolver argument/PUBLIC EXECUTE and other definers | Closed on fresh schema | Zero PUBLIC-executable SECURITY DEFINER functions after full fresh load. |
| PR-11 | Operator-unlock non-atomic audit | Closed at source; not re-run | Atomic critical audit implementation retained. |
| PR-12 | Evidence-free IGDS toggle | Closed at source; not re-run | Evidence triple/checks/audit retained; no live toggle this round. |
| PR-13 | IGDS evidence-only writes and labels | Closed at source; not re-run | Declared-only-if-approved read/write paths retained. |
| PR-14 | Negative journal amount caused 500 | Closed at source; not re-run | Min-value typed refusal retained in serializers/tests. |
| PR-15 | Audit emission transaction poisoning | Closed at source | Non-critical savepoint and critical fail-closed split retained. |
| PR-16 | Missing live organisation at audit writer | Closed at source | Writer checks live organisation; fresh schema loaded writer functions without error. |
| PR-17 | Missing-comma audit vocabulary regression | Closed on reviewed file/fresh load | Current schema loaded successfully; no merged-word failure surfaced in audit/trigger probes. Exact live vocabulary census not independently reproduced. |
| PR-18 | P224 journal tenancy and late INSERT | Closed on executed controls; exact interleaving Reasoned | Composite year key, later-transaction seal, txid re-stamp, no-op, and same-transaction control all passed on fresh schema. |
| PR-19 | F7 succession/source lineage/14-day expiry | Substantively closed; boundary partially verified | Distinct revision 1 and 2 with correct source chain filed live. Expiry/extension code exists; day-boundary not executed. |
| PR-20 | F8 creation/retained/cross-cancellation completeness | Partial — new LSG13-M01 | Public create route and undeclared refusal work; qualifying asset still files with Boxes 1/6 zero. |
| PR-21 | GST payment reconciliation | Open | 0.01 accepted against 81 and one-shot recorded. |
| PR-22 | UEN squatting/oracle | Open | Global uniqueness and explicit duplicate message remain; no ownership/dispute lifecycle. |
| PR-23 | Four-eyes/privileged MFA bootstrap | Partial / governance open | Policy controls improved, but live single MFA-less Owner filed throughout synthetic lifecycle. |
| PR-24 | MFA/AP envelope defaults | Open | Fixed development keys remain; live impact not decrypted/tested. |
| PR-25 | Security notifications user-effective | Partial operationally | Outbox exists; console development transport and no real mailbox verification remain. |
| PR-26 | MFA arming and old access sessions | Closed at source with documented residual | P229/P230 cutoff now covers access and refresh on business endpoints; same-second boundary remains documented. |
| PR-27 | Whole-dollar/negative-box presentation | Closed at source against current IRAS | Primary source confirms cents only for Boxes 6/7 and negatives except Box13; serializers match. |
| PR-28 | Status/assurance drift | Partial | Manifest-pinned totals matched the executed 1314 frontend tests, but broad all-findings-closed prose still overstates remaining deployment/statutory gaps. |
| PR-29 | CORS/split-host reload/browser accessibility | Closed on executed paths | Attacker CORS refused; full reload stayed dashboard with zero 401s; axe/login/dashboard and 375px checks passed. |
| PR-30 | Suites/dependency scans independently executed | Partial | Frontend typecheck/lint/1314 tests and npm audits run. Full backend, 86-spec runner, RLS smoke, Ruff/mypy, and pip-audit not run. |

### 8.1 Per-report conclusions

- `2026-12-16_1`: Critical/High containment, payment, UEN, governance, envelope, and notice rows remain. Its P224 fiscal-year/seal concerns are now addressed by executed controls. F7 is substantially closed; F8 is only partial because LSG13-M01 remains.
- `2026-12-16_2`: Mutable statutory tax codes, fiscal-year integrity, txid seal, dashboard due date, unknown create keys, and definer privileges are fixed on executed paths. Its public rate-limit finding remains after a corrected 60/minute test. F8 was not executed in that report and is now shown still deficient.
- `2026-12-16_3`: Its broad “every actionable code row shut” statement is no longer accurate for F8 or settlement. F7 supersession, F8 public creation, access revocation, CORS/reload, and the frontend assurance improvements are real, but deployment and statutory-lifecycle rows were not all closed.

**Overall:** the three prior audits are materially but not completely resolved. A blanket all-findings-closed claim is unsupported by this round's live F8, settlement, key, and deployment evidence.

---

## 9. Review-dimension coverage and pre-mortem

| Dimension | Result |
|---|---|
| Correctness | Exact F5 and journal controls passed; F8 retained-asset completeness and settlement mismatch are real current defects. |
| Security | Published JWT key dominates; public development serving/shared Owner, throttling, UEN, envelope keys remain. CORS and cross-org 404 passed. |
| Data integrity | Fresh schema constraints, txid seal, RLS FORCE, tombstone guards passed. F8 filed content and payment evidence remain unreliable. |
| Error handling | Unknown-key, statutory-rate, re-approval, premature-F8, and cross-org refusals were typed and useful. No swallowed errors introduced by this review. |
| Performance | No load/scale benchmark. Rate-limit concurrency was a bounded abuse-control probe, not a performance test. |
| Testing | Frontend gates independently green; custom live browser/API and fresh SQL probes executed. Backend canonical suite and several boundary classes remain outstanding. |
| Maintainability | Service seams and focused regression tests are strong. Very large historical documents and broad closure prose impede independent review. |
| Consistency | Live build matches reviewed app/schema. Manifest frontend total matched exactly. Some documentation still overstates overall remediation. |
| Dependency health | Production npm audit 0; one moderate dev-only semver advisory with fix. Python dependencies not scanned. |
| Regulatory compliance | Current IRAS primary sources support F5 presentation and F7 changes. F8 zero-box filing and unreconciled settlement block statutory reliance. |

| Failure mode | Current treatment | Remaining required proof |
|---|---|---|
| Public key/session compromise | RLS, sid, membership, revocation, and step-up provide layers but cannot restore a public symmetric signing key. | Contain hostnames, rotate/revoke, prove every public candidate fails on an isolated stack. |
| Malicious or malformed financial input | Typed serializers and DB constraints covered exercised invalid keys/rates/reapproval/cross-org cases. | Fuzz money, dates, UUIDs, UENs, evidence-only writes, token claims, and manual boxes. |
| Concurrent TOTP or filing/payment attempts | Conditional updates/row locks exist at source; one-shot payment write is race-safe but semantically incomplete. | Multi-connection anti-replay, recovery, filing, settlement idempotency and correction tests. |
| Journal insertion race | posting_txid identity and immutable guard passed fresh-load sequential probes. | Run exact A-starts-t0/B-posts-t1/A-appends-t2 and pooler/long-idle cases on PG17. |
| Cross-tenant data access | RLS/FORCE, composite keys, membership, and same-user cross-org 404 passed. | Two users, revoked membership, every definer, every org-scoped route, both fiscal relations. |
| Statutory misstatement | F5 computation and F7 lineage are strong in exercised paths. | Close F8 Box1/6 and settlement reconciliation before any real filing; run complete boundary matrix. |
| Partial SMTP/AP failure | Outbox and deferred patterns exist at source; public console/development channel is not user-effective. | Mailbox sink, provider failure injection, retry/drain monitoring, no secrets in notifications. |
| Schema upgrade drift | Fresh load is clean and function bodies/probes cover key rungs; 42/141 alone is not enough. | PG17 held-volume upgrade, every rung column/constraint/function/privilege, backup/restore. |
| Verification theatre | This report distinguishes executed evidence, source inference, and unrun items; frontend claims independently matched. | Complete raw backend/e2e logs, accepted-risk register with owners/expiry, generated current-status surfaces. |

---

## 10. Prioritised remediation plan

### P0 — immediate containment

1. Cloudflare Access/withdraw hostnames; preserve logs and confirm only synthetic data exists.
2. Rotate JWT and assess MFA/AP envelope keys; revoke sessions; reject every published candidate.
3. Rotate/remove shared Owner credential and issue isolated identities.
4. Move to production serving, HTTPS-only, Secure cookies, DEBUG off, real notifications and throttles.

### P1 — statutory correctness and abuse controls

1. Enforce F8 retained-asset Box1/6 reconciliation with exact threshold/exception tests.
2. Replace one-shot nominal GST payment with append-only reconciled settlement/correction states.
3. Repair public rate limiting and verify 61st-attempt 429 with Retry-After.
4. Implement UEN claim/verify/dispute handling; enforce production MFA/four-eyes defaults or explicit expiring break-glass.

### P2 — assurance and operability

1. Run full PG17 backend/RLS/E2E matrix, exact journal interleaving, two-user tenancy, MFA ceremonies, F7/F8 boundary cases, concurrency/scale/restore.
2. Configure real notification delivery/failure monitoring and real AP sandbox verification.
3. Fix dev semver through npm and rerun full gates; add pip-audit evidence.
4. Generate current status/residual register from one source; preserve complete logs and sign release artifacts.

**Release acceptance requires the relevant executed evidence, not only code presence:** external gate and key-rotation proof; F8 exact figures; cent-exact settlement; 429 behavior; two-user tenancy; full PG17 logs; MFA/browser ceremonies; backup/restore; and notification/AP delivery evidence.

---

## 11. Final determination

**NO-GO for real credentials, customer data, statutory books, or production filing on the public tunnel. Restricted synthetic-demo use only until the Critical/High containment rows and F8/payment correctness rows close.**

The defensible assurance statement is:

> P226–P235 close many prior schema, MFA, F7, and frontend findings with strong focused controls. Fresh SQL, live browser/API scenarios, and frontend gates independently verify substantial progress. The public symmetric signing key and development/shared-Owner posture still block safe use, while F8 retained-asset filing and GST settlement can persist materially incorrect statutory evidence. Complete backend/PG17/MFA/concurrency assurance remains outstanding.

---

## Appendix A — Primary sources and decisive artifacts

- [IRAS — Completing GST returns (F5/F8)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns)
- [IRAS — Correcting Errors Made in GST Return (Filing GST F7)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7))
- [IRAS — Cancelling GST registration](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration)
- [IRAS — Import GST Deferment Scheme](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds))
- [LedgerSG reviewed revision 84cc15ab and live build a19e9a7e](https://github.com/nordeim/ledgersg/tree/84cc15abd6a29a7f9c65f6c4a2acae44f446c6ad)
- [GHSA-rfgr-cjwv-66j6 — node-semver ReDoS](https://github.com/advisories/GHSA-rfgr-cjwv-66j6)

### Decisive source locations

- `apps/backend/database_schema.sql` v1.2.76
- `apps/backend/apps/core/services/mfa_service.py`
- `apps/backend/apps/core/authentication.py`
- `apps/backend/apps/gst/services/{calculation_service,return_service,tax_code_service}.py`
- `apps/backend/apps/gst/{serializers,views,urls}.py`
- `apps/backend/apps/reporting/services/dashboard_service.py`
- `apps/backend/tests/security/test_tombstone_backstop_p235.py`
- `apps/backend/tests/security/test_schema_ladder_order_p227.py`
- `apps/backend/tests/security/test_posting_txid_immutability_p227.py`
- `docker/{docker-compose-z-dev-sandbox.yml,run_z_sandbox_tests.sh,README.md,z-sandbox-tests-execution_SKILL.md,env_settings_explained.md,z_sandbox_last_refresh_summary.md}`
- `docs/Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md`

### Artifact control

This Markdown report is the authoritative narrative deliverable. The companion fullstack register uses the same structured source for finding IDs, severity counts, reconciliation statuses, review notes, and Markdown export. No upstream commit, push, application fix, token forgery/replay, or unsafe live deletion was performed.
