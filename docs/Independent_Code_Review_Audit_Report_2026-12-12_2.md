# LedgerSG Independent Code Review, Security Audit & Live Scenario Validation

**Audit date:** 2026-12-11 (UTC)  
**Audited source:** `https://github.com/nordeim/ledgersg.git`  
**Commit:** `189b1cf9bf08f12cb7768d84bffd690ea27d6973` (`z-sandbox env updates`, committed 2026-12-11 21:21:23 UTC)  
**Public web target:** `https://ledgersg.jesspete.shop/`  
**Public API targets:** `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/`  
**Mode:** Read-only audit/review. No upstream source code was changed and no remediation is claimed.

> **Confidence vocabulary** — **Verified:** executed and observed directly. **Reasoned:** inferred from traced code and primary documentation, but not executed through that exact path. **Assumed:** dependent on a stated assumption. **Unverifiable:** this environment could not establish the claim.

## 1. Executive summary

| Severity | Count | Release meaning |
|---|---:|---|
| Critical | 0 | No critical finding was substantiated; this is not a claim that none exists outside scope. |
| High | 6 | Blocks production use until remediated and regression-tested. |
| Medium | 10 | Material security, correctness, compliance, and deployment weaknesses. |
| Low | 3 | Localized correctness, scalability, and maintainability issues. |
| Informational | 3 | Important operating boundaries and design limitations. |

**Release recommendation:** **Do not use the public tunnel for real credentials, customer data, or statutory books.** Before production release, remediate the six High findings first—especially password leakage into URLs, overlapping F5 periods, non-IGDS Boxes 18/20, and browser exposure of refresh tokens. Re-run the complete backend suite on Python 3.12+/PostgreSQL 17 and repeat the isolated live scenarios afterward.

The implementation contains substantial, working control depth: invoice/credit-note F5 arithmetic, stale-computation detection, immutable filed returns, refresh rotation and replay rejection, TOTP enrollment, recovery-code single use, TOTP anti-replay, session-bound step-up, and step-up-gated TOTP deactivation all worked in the public scenario. Those successes do not offset the independently reproduced failures below.

### Highest-priority outcomes

1. **Passwords can enter URLs.** With JavaScript disabled, the real login form submitted a GET containing both email and password. Registration and reset-password forms share the same missing-`method` pattern.
2. **F5 periods can overlap and re-declare the same supplies.** A quarterly F5 was accepted over an already-filed January monthly F5 and recomputed the same S$750 of supplies.
3. **IGDS-only boxes leak into general returns.** The Python service populates Boxes 18/20 after residual apportionment even for non-IGDS organisations; the SQL function always derives them without checking IGDS status.
4. **The public development tunnel is unsafe for credentials.** Refresh cookies are not `Secure`, plaintext HTTP reaches the API without redirect, and the API reflects arbitrary CORS origins with credentials enabled.
5. **HttpOnly does not keep the refresh credential out of JavaScript.** Login/register/refresh responses include the refresh token in JSON as well as in the cookie.
6. **The F8 retained-asset model omits an IRAS-required asset class.** Assets acquired as part of a going-concern transfer cannot be represented correctly in the S$10,000 test unless `input_tax_claimed` is also true.

## 2. Scope, architecture and method

### 2.1 Material reviewed

The review covered the requested architecture, deployment, API/CLI, Docker mirror, sandbox-runbook and environment documents; the skills catalog; and the relevant workflows in `code-review-and-audit`, `webapp-testing`, `frontend-ui-testing-journey`, and `z-sandbox-tests-execution`. Historical status badges and changelog counts were treated as historical claims, not as evidence of current correctness.

The code review traced:

- Django/DRF authentication, JWT rotation, TOTP, WebAuthn, lockout, forced reset and step-up paths;
- GST calculation, F5 period generation/computation/review/file/amend/pay flows, partial exemption, IGDS, F7/F8 services, serializers and SQL constraints/functions;
- Next.js login/register/reset forms, API client, session-hint logic and passkey settings UI;
- Development versus production settings and Cloudflare Tunnel topology;
- Relevant tests, schema definitions and dependency manifests.

Out of scope for this pass: a complete PDPA legal assessment, a full Peppol interoperability certification, an IRAS/Corppass submission test, infrastructure/host forensics, and an exhaustive review of every module in this large repository. This report is engineering analysis, not a legal opinion or an IRAS compliance certification.

### 2.2 Live-test safety and identity

All write scenarios used unique, synthetic accounts and organisations. The shared demo organisation was used only for read-only browser login/reload behavior; its security settings and books were not changed. No existing return was amended, no real payment was made, and no IRAS submission was attempted. A string explicitly labelled `AUDIT-SIMULATED-*` was used only to test the local filing-evidence state machine in an isolated organisation.

The API health payload exposes only version `1.0.0`, not a commit SHA. The user states that the public services run the current repository, and observed behavior matched the reviewed code in tested areas. **Exact source-to-deployment SHA equivalence is therefore Assumed, not independently verified.**

### 2.3 Verification ledger

| Check | How executed | Result | Confidence |
|---|---|---|---|
| Repository identity | `git rev-parse HEAD`, `git log -1` | Commit above; clean upstream checkout before test tooling | Verified |
| Public health | HTTP GET on both documented health paths | Both returned HTTP 200, `healthy`, `database=connected` | Verified |
| Extended isolated API scenario | 40 checks covering GST and TOTP | **35 PASS, 5 OBSERVED, 0 FAIL, 0 ERROR** | Verified |
| Real Chromium scenario | JavaScript-disabled login, demo login/reload, isolated virtual-authenticator passkey attempt | **3 PASS, 7 OBSERVED, 0 FAIL, 0 ERROR** after browser dependencies were installed | Verified |
| Passwordless lockout differential | Five wrong passwords on a disposable user, then passwordless begin for locked and unknown emails | Unknown: 200 decoy; locked: 401 `account_locked` | Verified |
| Web unit suite | `npm test` in `apps/web` | **150 files / 1,237 tests passed** in 103.79s | Verified |
| Web typecheck | `npm run typecheck` | Passed | Verified |
| Web lint | `npm run lint` | 0 errors, 3 warnings | Verified |
| Web dependencies | `npm ci`, `npm audit --json` | 611 packages installed; 0 reported vulnerabilities | Verified |
| Python target compatibility | Local interpreter inventory | Only Python 3.11 was available; project requires 3.12+ and uses 3.12 f-string grammar | Unverifiable locally |
| Full backend suite | Not run | Requires matching Python 3.12+, LedgerSG schema/RLS databases, Redis and project topology; public tunnel is not a valid suite substitute | Unverifiable here |
| Full official E2E suite | Not run through tunnel | Repository runbook explicitly says not to run suites through the tunnel; custom public scenarios were used instead | Unverifiable here |

## 3. High findings

### H-01 — Authentication forms can disclose passwords in URLs

- **Location:** `apps/web/src/app/(auth)/login/page.tsx:313`; `register/register-form.tsx:222`; `reset-password/reset-password-form.tsx:104`.
- **Description:** These forms define React `onSubmit` handlers but no HTML `method="post"`. Before hydration or with JavaScript unavailable, native submission defaults to GET. Password fields therefore become query parameters.
- **Evidence:** In real Chromium with JavaScript disabled, submitting non-account test values navigated to `/login/?email=…&password=…`; both `emailInQuery` and `passwordInQuery` were true. An early-hydration click produced the same behavior during reconnaissance. Registration and reset-password source has the same form pattern.
- **Impact:** Passwords can persist in browser history, reverse-proxy/Cloudflare logs, analytics, screenshots and referrer-derived systems. This is a credential-confidentiality defect in production code, not merely a development-tunnel issue.
- **Severity:** **High**
- **Recommended fix:** Set `method="post"` on every credential-bearing form and provide a safe server-side/native fallback or explicit non-JavaScript disabled state. Add browser tests with JavaScript disabled and with an intentionally early click; assert that neither the URL nor request query contains any password field. Audit existing edge/application logs for accidental credential capture and rotate any affected real credentials.
- **Confidence:** **Verified** for login; **Reasoned** for register/reset from identical source structure.

### H-02 — Overlapping F5 periods allow duplicate statutory declaration

- **Location:** `apps/backend/apps/gst/services/return_service.py:327-466`; `apps/backend/database_schema.sql:887` (unique constraint); `calculation_service.py:321-325`.
- **Description:** Period creation skips only an exact `(org, return_type, period_start, period_end)` duplicate. It never rejects overlapping F5 windows. Computation independently aggregates all documents in each requested window.
- **Evidence:** After January 2026 was computed, reviewed and marked FILED with Box 1/4/13 = S$750 and Box 6/8 = S$67.50, a quarterly return for 1 Jan–31 Mar 2026 was accepted with HTTP 201. Its computation again returned Box 1 = S$750 for the same January invoice/credit note, while also including the February residual purchase.
- **Impact:** The same supplies/output tax can be presented in multiple F5 returns, particularly after a filing-frequency change or operator error. This can cause duplicate declarations, contradictory filed records and incorrect GST payment.
- **Severity:** **High**
- **Recommended fix:** Enforce non-overlap at both service and database layers. A PostgreSQL exclusion constraint over `daterange(period_start, period_end, '[]')`, scoped to F5 and organisation, is the race-safe backstop; also return a typed 409 naming the conflicting return. Define an explicit filing-frequency transition workflow rather than allowing arbitrary mixed calendars. Add monthly-then-quarterly, quarterly-then-monthly, concurrent creation, F7/F8 exception and boundary-adjacency tests. Reconcile existing databases for overlaps before adding the constraint.
- **Confidence:** **Verified**

### H-03 — Non-IGDS returns incorrectly populate IGDS Boxes 18 and 20

- **Location:** `apps/backend/apps/gst/services/return_service.py:547-566,680-692`; `apps/backend/database_schema.sql:2551-2601`; constraints at `867-880`.
- **Description:** The Python service initially zeroes Boxes 18/20 for non-IGDS organisations, but the later `if apportioned:` block unconditionally restores Box 18 = Box 8 and Box 20 = Box 18 + Box 19. The SQL `gst.compute_f5_return` twin has no IGDS predicate at all and always inserts those derived values.
- **Evidence:** A live non-IGDS organisation with S$750 taxable supplies and S$9 residual input tax produced Box 7 = S$9, Box 8 = S$58.50, **Box 18 = S$58.50 and Box 20 = S$58.5000**, while its own payload said `igds_section="not_applicable"`. Source lines 2600-2601 show the SQL twin deriving the pair for every organisation.
- **Impact:** General 15-box filers receive values belonging to the IGDS section. Consumers transcribing the API can submit a form-inconsistent return; Python and SQL paths disagree in the ordinary non-apportionment case.
- **Severity:** **High**
- **Recommended fix:** Compute Boxes 18/20 once, after Box 7/8 is final, and gate both implementations on `core.organisation.igds_approved`. Non-IGDS must keep 18/19/20/21 blank/zero except through an explicitly designed override path. Add a shared parity fixture covering non-IGDS + residual apportionment, IGDS + apportionment, zero apportionment, and manual Box 19. Consider an org-aware database trigger/constraint because the current CHECK accepts either shape without knowing which applies.
- **Confidence:** **Verified** for Python; **Reasoned** for direct SQL-function execution from its unconditional source.

### H-04 — Public tunnel sends reusable refresh cookies without Secure and accepts plaintext HTTP

- **Location:** `apps/backend/apps/core/views/_refresh_cookie.py:42-65`; `config/settings/development.py:22,225-228`; `docker/docker-compose-z-dev-sandbox.yml:37`; public deployment configuration.
- **Description:** Cookie security is `not settings.DEBUG`; the public mirror runs development settings with `DEBUG=True`. The API has no effective HTTPS redirect/HSTS posture in this topology.
- **Evidence:** Real login responses set `refresh_token` with `HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax` but **no `Secure` attribute**. Browser cookie inspection confirmed `secure=false` for refresh and session hint. A plaintext `http://` POST to `/api/v1/auth/refresh/` reached the application and returned a JSON 400 rather than redirecting to HTTPS. The API response lacked an HSTS header.
- **Impact:** A browser can transmit a 30-day reusable refresh credential over cleartext HTTP, exposing it to network interception. Documented public Owner credentials compound the deployment risk. This finding applies to the public development deployment; production settings are intended to set Secure/HSTS and were not live-tested.
- **Severity:** **High**
- **Recommended fix:** Immediately restrict or take down the public development tunnel for anything beyond synthetic demos. Enforce HTTPS redirects at Cloudflare before origin traffic, enable HSTS on the API hostname, force `Secure` independently of DEBUG for externally reachable deployments, and use unique non-documented demo credentials. Do not diagnose this as fixed merely because production settings contain the right flags; verify the deployed response headers.
- **Confidence:** **Verified**

### H-05 — Refresh tokens are exposed to browser JavaScript despite the HttpOnly design claim

- **Location:** `apps/backend/apps/core/views/auth.py:59-79,145-164,195-208`; `apps/web/src/lib/api-client.ts` refresh/login handling.
- **Description:** Register, login and refresh return `tokens` containing both access and refresh values in JSON, while also setting the refresh cookie. The browser therefore receives the reusable refresh credential in JavaScript at issuance and every rotation.
- **Evidence:** The isolated API scenario consumed `registered["tokens"]["refresh"]` and `refreshed["tokens"]["refresh"]` directly from public JSON. The browser API client parses the same response structure to extract the access token.
- **Impact:** Same-origin malicious JavaScript/XSS can call login/refresh or observe the response and exfiltrate a long-lived refresh token, bypassing the principal benefit of HttpOnly and extending compromise beyond a short access-token lifetime. The development CSP’s `unsafe-inline`/`unsafe-eval` further weakens defense in depth on the public mirror.
- **Severity:** **High**
- **Recommended fix:** Separate browser-cookie and machine-API contracts. Browser responses should contain only the access token plus non-secret expiry metadata; refresh rotation should occur exclusively in the HttpOnly Set-Cookie channel. Preserve body-based refresh only on an explicitly separated API-client flow with appropriate CSRF assumptions. Add a contract test asserting no `refresh` key reaches the browser bundle’s responses and an XSS-threat-model review.
- **Confidence:** **Verified**

### H-06 — F8 retained-asset threshold omits assets acquired in a going-concern transfer

- **Location:** `apps/backend/apps/gst/services/return_service.py:161-184,1878-1931,1954-2058`; `apps/backend/database_schema.sql:7687-7699`.
- **Description:** The S$10,000 calculation includes only rows where `input_tax_claimed` is true. The model has an outgoing `going_concern_transfer` flag for the exception, but no independent flag for assets **acquired** as part of a business transferred as a going concern.
- **Evidence:** Both `claimed_sum` calculations filter exclusively on `a.input_tax_claimed`. Current IRAS guidance requires the test to include both assets on which input tax was claimed **and** assets obtained as part of a going-concern transfer from a GST-registered person.
- **Impact:** An organisation can understate retained-asset open market value, incorrectly conclude that the S$10,000 threshold is not crossed, and omit output tax on its final return.
- **Severity:** **High**
- **Recommended fix:** Add a distinct `acquired_as_going_concern` fact (plus MES/A3PL deemed-claimed representation if not covered elsewhere), include `input_tax_claimed OR acquired_as_going_concern` in the threshold and declaration cross-check, and keep the outgoing whole-business exception separate. Migrate historical declarations only with an explicit review process; do not infer facts from free text.
- **Confidence:** **Reasoned** from code and current IRAS primary guidance; no live F8 was created because its documented creation path is shell/service-only.

## 4. Medium findings

### M-01 — Arbitrary credentialed CORS origins on the public API

- **Location:** `config/settings/development.py:52-56`; public deployment.
- **Evidence:** An OPTIONS request with `Origin: https://attacker.invalid` returned 200 with `Access-Control-Allow-Origin: https://attacker.invalid` and `Access-Control-Allow-Credentials: true`.
- **Impact:** There is no origin allowlist on the public mirror. This permits arbitrary origins to make/read API calls whenever the browser has usable credentials; SameSite still matters and this is not, by itself, proof of cross-site session theft.
- **Recommended fix:** Serve only exact trusted web origins, separate development-only CORS from any externally reachable profile, and test an attacker origin as a release gate.
- **Severity / Confidence:** **Medium / Verified**

### M-02 — Public passkey enrollment is unusable because RP identity is localhost

- **Location:** `config/settings/base.py:418-419`; Docker external-tunnel configuration; `webauthn_service.py:81-85`.
- **Evidence:** The real begin endpoint returned HTTP 200 with `public_key.rp.id="localhost"`. Chromium on `https://ledgersg.jesspete.shop` rejected the ceremony: the RP ID was not equal to or a registrable suffix of the current domain.
- **Impact:** WebAuthn enrollment, second-factor passkey login and passwordless login cannot complete on the public app. Only TOTP was available in the tested environment.
- **Recommended fix:** Set both `WEBAUTHN_RP_ID=ledgersg.jesspete.shop` and `WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop`, then rerun virtual-authenticator enrollment/login/removal/passwordless tests. Preserve the production E099 boot check, which correctly rejects this configuration.
- **Severity / Confidence:** **Medium / Verified**

### M-03 — Split-host session persistence fails on every full reload

- **Location:** `apps/backend/apps/core/views/_refresh_cookie.py:55-65`; `apps/web/src/lib/api-client.ts:75-96,119-139`; `docker/README.md:405-418`.
- **Evidence:** After a valid demo UI login reached `/dashboard/`, a full reload landed on `/login/?redirect=%2Fdashboard%2F`. Cookies were host-only on `ledgersg-api.jesspete.shop`; JavaScript on `ledgersg.jesspete.shop` could not see `session_hint`, so no pre-flight refresh occurred.
- **Impact:** Users lose their apparent session on reload, deep-link refresh and ordinary browser reopening despite a valid refresh cookie.
- **Recommended fix:** Prefer one public hostname routing both web and `/api/*`. Avoid broadening the refresh cookie to the parent domain unless sibling-host trust is explicitly accepted. Add an external-topology Playwright test for login → reload → deep-link persistence.
- **Severity / Confidence:** **Medium / Verified**

### M-04 — Passwordless begin enumerates locked or forced-reset accounts

- **Location:** `webauthn_service.py:399-432,510-572`.
- **Evidence:** A random unknown email received HTTP 200 with decoy options; a disposable account after five wrong passwords received HTTP 401 `account_locked` for the same endpoint. `_reset_gate` similarly returns a distinct `password_reset_required` response for flagged accounts before any possession proof.
- **Impact:** The stated no-enumeration property does not hold for locked or breach-flagged accounts. An unauthenticated caller can confirm that such an account exists and infer its security state.
- **Recommended fix:** Return the same synthesized 200 shape at passwordless begin regardless of account state. Enforce lock/forced-reset at assertion finish, after a valid credential identifies the caller, without changing the external begin differential. Test unknown, passkey-less, locked, inactive, flagged and valid users for status/body/timing contracts.
- **Severity / Confidence:** **Medium / Verified** for locked state; **Reasoned** for forced-reset state.

### M-05 — Forced password reset is not re-evaluated during refresh

- **Location:** `apps/core/services/auth_service.py:183-197` versus `365-420`.
- **Evidence:** Login refuses when `password_reset_required_at` is set. Refresh loads `user_row` only to call `org_policy_service.gate_login_enrolment`; it does not check `password_reset_required_at` before blacklisting the old token and minting a successor.
- **Impact:** A session established before the breach flag can continue rotating refresh tokens after later password logins are refused. The forced-reset control is therefore incomplete for already-active sessions.
- **Recommended fix:** Re-check forced-reset state at refresh and revoke rather than rotate when set. Consider the intended first-login behavior explicitly: allow the current short access token if required, but prevent its next refresh until password retirement. Add a test that flags a user after session issuance and then attempts refresh.
- **Severity / Confidence:** **Medium / Reasoned** (the public mirror has no corpus loaded, so the exact flag transition was not live-tested).

### M-06 — Initial access-token expiry metadata is wrong outside the 15-minute profile

- **Location:** `apps/core/services/auth_service.py:267-304` compared with `415-420`; `config/settings/development.py:121-125`.
- **Evidence:** Initial registration returned `access_expires` approximately 900 seconds in the future while the JWT’s `exp-iat` was 3,600 seconds. After refresh, metadata correctly reported approximately 3,600 seconds because that path uses `SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]`.
- **Impact:** API clients see contradictory lifetime contracts depending on whether tokens came from login/register or refresh, causing premature re-login, incorrect scheduling and unreliable tests.
- **Recommended fix:** Use the configured lifetime in `generate_tokens` exactly as the refresh path does. Test registration, password login, WebAuthn login and refresh under both development and production lifetimes.
- **Severity / Confidence:** **Medium / Verified**

### M-07 — F8 period selection and mid-month due-date arithmetic are unsafe

- **Location:** `apps/gst/services/return_service.py:1753-1841`; tests `tests/gst/test_f7_f8_p111.py:249-302`.
- **Evidence:** `last_end` selects the latest F5 of **any status**, not the last FILED/AMENDED F5. Future DRAFT periods can therefore move the final segment beyond deregistration; the fallback repeats the unfiltered selection and can produce invalid dates. The due date is always the last day of the following month, not one calendar month after a mid-month period end.
- **Impact:** F8 can cover the wrong segment, fail with a database date-check error, or show an incorrect statutory deadline. Existing tests cover only a single filed period and month-end dates, leaving these cases unguarded.
- **Recommended fix:** Select only FILED/AMENDED periods bounded by deregistration, refuse F8 creation/finalization while outstanding F5s exist, and add one calendar month preserving day with month-length clamping. Test future drafts, mid-month deregistration, no prior F5, empty final segment and outstanding returns. IRAS’s liquidation example maps a 14 Nov period end to a 14 Dec deadline, not 31 Dec.
- **Severity / Confidence:** **Medium / Reasoned**

### M-08 — MFA step-up coverage is inconsistent across comparably sensitive operations

- **Location:** `webauthn_service.py:839-874`; `core/views/organisations.py:88-154,171-209,280-379`; `mfa_service.py:755-849`.
- **Evidence:** TOTP deactivation requires password plus fresh step-up, but passkey removal requires only password. Organisation deactivation, GST registration/deregistration and GST settings changes have no step-up call. The step-up call census covers filing/amend/pay, payments, exports, role grants and TOTP deactivation.
- **Impact:** A stolen privileged access token can alter organisation/GST configuration without a fresh factor; passkey removal has a weaker ceremony than TOTP removal despite equivalent security impact.
- **Recommended fix:** Define one central sensitivity policy and apply session-lineage-bound step-up to passkey removal, organisation deactivation, GST registration/deregistration, tax-critical settings and bank-detail changes. Add parity tests across TOTP and WebAuthn factors and ensure refusals return actionable typed details.
- **Severity / Confidence:** **Medium / Reasoned**

### M-09 — Malformed WebAuthn authenticator data can escape typed error handling

- **Location:** `webauthn_service.py:88-99,688-724`; `core/serializers/auth.py:115-129`.
- **Evidence:** Before the verifier’s `try/except`, user-controlled `authenticatorData` is base64url-decoded and indexed at byte 32. Invalid base64 can raise a decoding exception; short decoded data can raise `IndexError`. The serializer validates only a generic dictionary shape.
- **Impact:** A caller with a valid credential/challenge context can turn malformed ceremony input into an unhandled 500 instead of a typed 400, creating avoidable error noise and an availability edge case.
- **Recommended fix:** Validate payload structure and decoded authenticatorData length before any indexing, and include all parsing in the guarded verification path returning `webauthn_verification_failed`. Add invalid base64, empty, 1-byte, 32-byte, non-ASCII and oversized payload tests.
- **Severity / Confidence:** **Medium / Reasoned**

### M-10 — F8 evidence can change after review without invalidating that review

- **Location:** `return_service.py:1854-1876,1878-2058` compared with review invalidation at `700-713`.
- **Evidence:** `_get_f8_for_declaration` explicitly permits DRAFT **and REVIEWED** rows. Adding/removing assets or replacing final declarations does not reset `status`, `reviewed_at` or `reviewed_by_id`. Recompute, by contrast, correctly clears stale review stamps.
- **Impact:** A filing can retain a human-review attestation after the retained-asset evidence and declaration it was meant to cover have changed, weakening segregation-of-duties evidence.
- **Recommended fix:** Return mutable F8 evidence to COMPUTED and clear reviewer stamps on every schedule/declaration mutation, or make reviewed evidence immutable until an explicit unreview transition. Test add, remove and re-declare operations after review.
- **Severity / Confidence:** **Medium / Reasoned**

## 5. Low findings

### L-01 — F8 “Box1/Box6 routed” checklist checks only Box 1

- **Location:** `return_service.py:185-191,265-275`.
- **Evidence:** `routed` requires FILED/AMENDED and Box 1 > 0; it never tests Box 6 despite the item name and detail claiming both.
- **Impact:** The checklist can mark retained-asset routing complete when output tax was not recorded.
- **Recommended fix:** Require the appropriate nonzero Box 6 amount and reconcile it to the declared taxable asset value/rate, with a reasoned override path for mixed-rate histories.
- **Severity / Confidence:** **Low / Reasoned**

### L-02 — GST return listing is unbounded

- **Location:** `return_service.py:284-307`; `gst/views.py:371-402`.
- **Evidence:** `list_returns` materializes `list(queryset)` and the view returns all serialized rows without limit/offset, unlike the project’s paginated list doctrine.
- **Impact:** Long-lived organisations incur growing query, memory and response costs on every reports-page load.
- **Recommended fix:** Add deterministic ordering with an `id` tiebreaker, SQL COUNT/LIMIT/OFFSET and the standard `{results,count,next,previous}` envelope while preserving default compatibility as appropriate.
- **Severity / Confidence:** **Low / Reasoned**

### L-03 — Frontend lint is not warning-free

- **Location:** `apps/web/src/app/(auth)/login/__tests__/totp-validity-copy.p161.test.tsx:22`.
- **Evidence:** The executed ESLint run reported three unused parameters (`_email`, `_password`, `_code`), with zero errors.
- **Impact:** Minor test maintainability noise; no production behavior was implicated.
- **Recommended fix:** Remove the unused parameters or use them in the test assertion, then keep the zero-warning gate.
- **Severity / Confidence:** **Low / Verified**

## 6. Informational boundaries (not counted as defects)

### I-01 — “Filed” is a local evidence assertion, not an IRAS submission

The filing serializer requires any nonblank `filing_reference` but does not verify it with IRAS. The isolated test reference explicitly labelled `AUDIT-SIMULATED-*` was accepted and the local return became FILED. This matches the documented record-then-transcribe posture and deferred Corppass integration (ADR-P154); it is not evidence of electronic filing. Product copy and reports should consistently say **“recorded as filed”** unless a real acknowledgement has been validated. **Verified.**

### I-02 — MFA is not universally mandatory for privileged filing

A newly created Owner was able to compute, review and mark an isolated F5 filed before enabling MFA. `require_step_up` permits factorless privileged users during the documented 14-day enrolment window and preserves an opt-in tier elsewhere. This is intentional policy, not a hidden bypass, but it means “privileged roles require MFA” is not an unconditional invariant. Organisations with a strict control requirement should enforce policy before granting filing access and avoid relying on the grace window. **Verified for the scenario; Reasoned for the general policy.**

### I-03 — Synthetic audit residue remains on the development mirror

Three isolated organisations (two API scenarios and one browser scenario) and their synthetic contacts/documents/returns were created; one isolated monthly F5 per API run was marked filed with an explicitly simulated reference. A disposable locked user and additional test users also remain. Credentials were deliberately not retained, and no public destructive/database access was used. The mirror owner should remove or compact these audit artefacts using its documented substrate-maintenance process. No real organisation’s records were altered. **Verified.**

## 7. Controls that passed live validation

| Control | Observed result |
|---|---|
| Health/readiness | Both health URLs returned healthy database status. |
| Registration/org bootstrap | Unique users and GST organisations were created and seeded with tax codes and chart of accounts. |
| GST rounding | S$100.05 at 9% produced S$9.00 GST and S$109.05 total. |
| Initial F5 computation | S$1,000 invoice produced Box 1/4/13 = S$1,000 and Box 6/8 = S$90. |
| Credit-note netting | Additional S$250 credit note produced net Box 1/4/13 = S$750 and Box 6/8 = S$67.50. |
| Filing staleness | A post-compute credit note caused a typed 400 stale-computation refusal. |
| Filing evidence | Missing filing reference returned 400. |
| Review/file lifecycle | COMPUTED → REVIEWED → FILED worked in the isolated single-filer organisation. |
| Filed immutability | Forced recompute after filing returned 400 naming amendment as the remedy. |
| Refresh rotation/replay | New refresh token issued; old-token replay returned 401. |
| MFA enrollment gate | Wrong password returned 400 `invalid_credentials`; correct password issued a secret. |
| TOTP activation | Valid code enabled MFA and minted eight recovery codes. |
| Login MFA gate | Password-only login after activation returned 401 `mfa_required`. |
| Recovery code | One recovery code logged in; its replay returned 401 `invalid_totp`. |
| TOTP deactivation step-up | No-window deactivation returned 403 `mfa_step_up_required`; fresh TOTP step-up then allowed deactivation. |
| Browser console | No uncaught page errors in the completed demo and isolated browser journeys. |
| Web engineering gates | TypeScript passed; 1,237 unit tests passed; npm audit reported zero vulnerabilities. |

## 8. Regulatory compliance assessment

| Area | Assessment | Basis |
|---|---|---|
| F5 ordinary invoice/credit-note arithmetic | **Working in tested scenario** | Live values tied to documents and GL revenue. |
| Filing staleness and immutability | **Working in tested scenario** | Live typed refusals. |
| Filing calendar integrity | **Not adequate** | H-02 permits overlapping declarations. |
| Partial exemption / residual input tax | **Computation observed, IGDS interaction defective** | S$9 residual was apportioned at 100%; H-03 followed. |
| IGDS vs general-form separation | **Not adequate** | Python and SQL paths both violate non-IGDS shape. |
| Reverse charge | **Source mapping aligns with IRAS; not live-tested here** | Code includes RC value in Boxes 1/14 and output tax in Box 6, consistent with current IRAS guidance. |
| F7 error-disclosure assistance | **Present, not independently scenario-tested** | Routes/service/disclosure exist; no compliance conclusion drawn. |
| F8 period/deadline | **Material gaps** | M-07. |
| F8 retained assets | **Material understatement risk** | H-06 and L-01. |
| Electronic filing | **Not integrated** | I-01; local evidence recording only. |
| MFA/TOTP lifecycle | **Strong tested core, with coverage gaps** | Passed enrollment/recovery/step-up; M-04/M-05/M-08/M-09. |
| WebAuthn/passkeys | **Not operational on public deployment** | M-02; additional source findings M-04/M-09. |
| Transport/session security | **Public deployment not acceptable for real use** | H-04/H-05, M-01/M-03. |

### Primary regulatory references consulted

- IRAS, **Completing GST Return** — Box 1/Box 14 reverse-charge treatment and current return fields:  
  `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
- IRAS, **Cancelling GST registration** — F8 final segment, one-month duty, outstanding returns, retained-asset classes and Box 1/Box 6 treatment:  
  `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration`
- IRAS, **GST-Registered Companies Under Liquidation** — mid-month example (period ending 14 Nov due 14 Dec) and both retained-asset classes:  
  `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/other-services/gst-registered-companies-under-liquidation`
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)** — correction and rounding context:  
  `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`

## 9. Prioritized remediation and regression plan

### P0 — Contain public exposure immediately

1. Restrict the Cloudflare Tunnel or convert it to a synthetic, access-gated demo only; rotate any real credentials ever used there.
2. Enforce edge HTTPS redirect/HSTS on both hosts and Secure cookies; restrict CORS to exact origins.
3. Add `method="post"` to every credential-bearing form and deploy the JavaScript-disabled regression test.
4. Review logs/history systems for URLs containing `password=` and apply the appropriate credential-rotation and log-retention response.

### P1 — Correct statutory data integrity before release

1. Add race-safe F5 overlap prevention and reconcile existing overlaps.
2. Centralize final IGDS derivation after Box 8 and make Python/SQL parity fixtures mandatory.
3. Correct F8 period/deadline rules and add the missing acquired-going-concern asset class.
4. Invalidate review on any F8 evidence mutation; make the Box 1/Box 6 checklist truthful.

### P1 — Close authentication/session gaps

1. Remove refresh tokens from all browser-readable JSON responses while retaining an explicit separate API-client flow.
2. Re-check forced-reset state during refresh.
3. Make passwordless begin truly non-enumerating and move account-state differentiation to a verified assertion finish.
4. Normalize step-up requirements across factor removal and tax/organisation security settings.
5. Use configured token lifetime everywhere; harden WebAuthn payload parsing.

### P2 — Verification required to close this audit

- Add the regression tests named in each finding, including the two currently missing GST cross-feature cases: **non-IGDS + residual apportionment** and **filed monthly + overlapping quarterly**.
- Run the full backend suite twice on the documented Python 3.12+/PostgreSQL 17/Redis topology as the app role with FORCE RLS, not only as a superuser.
- Re-run all 1,237 web tests, typecheck, ESLint and dependency audits.
- Re-run isolated public smoke scenarios after deployment, including virtual-authenticator enrollment, second-factor login, passwordless login, factor removal and full-reload persistence.
- Produce a deployment attestation containing the exact live commit SHA, schema version/census, security headers and cookie attributes. Do not use suite counts or badges as a substitute for this evidence.

## 10. Final assessment

LedgerSG has a meaningful accounting and security core, and the tested TOTP/F5 happy paths are real rather than static demonstrations. The current tree is nevertheless **not production-ready for statutory filing or internet-facing credential use** because independently reproduced defects can leak passwords, duplicate F5 declarations, populate the wrong GST form section, and expose long-lived session credentials. The F8 model also needs further regulatory work. Remediation should be treated as a release-blocking engineering exercise with executable regression evidence, not as a documentation update.
