# LedgerSG — Independent Code Review, Regulatory Compliance, Prior-Audit Validation & Live E2E Report

| Field | Value |
|---|---|
| Audit date | 2026-12-14; live checks approximately 17:28–17:56 UTC |
| Mode | Mode C — audit/review, prior-remediation validation, and public black-box scenarios. No application source was changed. |
| Repository | `https://github.com/nordeim/ledgersg.git` |
| Cloned `main` | `4293c90c4ff0bfd5e05729eca6b51d9a8411ef15` |
| Deployed build reported by health | `5ed53f1c30b9e6f565392d3f4ed92d777501f217` |
| Source/deployment relationship | Deployed SHA is an ancestor of cloned HEAD. `git diff 5ed53f1c..HEAD -- apps` is empty, so the application code reviewed is the application code deployed. |
| Public targets | `https://ledgersg.jesspete.shop/`; `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports validated | `docs/Independent_Code_Review_Audit_Report_2026-12-13_1.md`, `_2.md`, `_3.md`, `_4.md` |
| Primary focus | MFA/TOTP/WebAuthn/policy enforcement; GST F5/F7/F8, IGDS, filing/payment evidence; IRAS alignment; deployment and data integrity |
| Release recommendation | **NO-GO for real credentials, customer data, statutory books, or production filing on the public tunnel.** The new F7/F8 findings also mean the application should not be described as release-clear for every supported GST amendment/final-return journey. |

> This is an engineering review, not legal advice, an IRAS certification, a penetration-test report, or proof that every repository test passes. Confidence labels are **Verified** (observed through execution or direct source inspection, with the channel stated) · **Reasoned** (inferred from traced code/contracts, not executed on that path) · **Assumed** · **Unverifiable** in this environment.

---

## 0. Honesty and verification ledger

### 0.1 Evidence obtained

1. **Fresh clone and revision comparison — Verified.** The repository was cloned at the SHA above. Health returned the deployed SHA; ancestry and the empty application diff were checked locally.
2. **Requested prior reports — Verified.** All four were read in full. Their original IDs are retained in §9; similarly named IDs in different reports are not conflated.
3. **Required documentation — Verified as a section-based review, not a line-by-line claim.** `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, all requested Docker documents, the compose file and the canonical runner were reviewed through current heads, architecture/security/GST/deployment contracts, relevant examples, execution notes, and current-status claims. These documents total more than 22,000 lines and contain extensive historical sprint narrative; this report does not claim every historical line was audited.
4. **Repository skills actually applied — Verified.** The bodies of `code-review-and-audit`, `security-and-hardening`, `code-review-checklist`, `verification-and-review-protocol`, and the Docker `z-sandbox-tests-execution` procedure were read and applied through their native/manual fallback. `skills/skills-catalog.md` was used for selection. The generic `audit_runner.py` orchestration was **not** represented as executed.
5. **Source review — Verified at source.** Decisive paths were traced in MFA/TOTP, MFA crypto, org-policy SQL resolution, WebAuthn challenge/assertion handling, organisation creation/settings, journal creation, GST calculation/return/payment/serializers, F7/F8 workflows, error handling, regression tests, SQL constraints, and deployment configuration.
6. **Local executable web gates — Verified.** Dependency installation, TypeScript, ESLint, all web unit tests, the standalone production build, and an explicit npm dependency audit ran successfully; exact results are in §10.
7. **Live API/transport matrix — Verified.** Health, provenance, bogus health tokens, HTTP and HTTPS, CORS allow/deny, DEBUG error behavior, admin exposure, unauthenticated auth routes, malformed bearer input, refresh without a token, the published demo password, and an unknown identity were probed. No token, cookie value, TOTP seed, recovery code, or password is reproduced here.
8. **Real Chromium journeys — Verified.** Desktop and 375 px login rendering, hydrated password submission, the API-driven `mfa_required` transition, one-time-code field semantics, reload behavior before authentication, network/runtime errors, and horizontal overflow were checked. The probe initially clicked before hydration and produced a native `POST /login/`; waiting for React hydrated props produced the real API journey. The initial pre-hydration result is treated as a harness timing lesson, not an application login failure.
9. **IRAS primary guidance — Verified against current public pages/search extracts.** The F5 decimal/negative-value rules, IGDS-only boxes and approval/monthly obligations, F7 supersession and 14-day expiry, and F8 retained-asset rule were checked against the sources in §8.3.

### 0.2 Material limitations

- **The demo account now requires MFA.** The published password is valid, but both direct API and hydrated Chromium login returned `401 mfa_required`. No TOTP seed or recovery code was supplied. No bypass, password reset, wrong-code lockout, or shared-account MFA mutation was attempted. Consequently, **no authenticated organisation, invoice, F5, F7, F8, payment, policy, or WebAuthn write journey was executed in this round**.
- The full backend suite, Ruff, mypy, RLS smoke, and canonical `docker/run_z_sandbox_tests.sh` matrix were **not run locally**. This sandbox has Python 3.11 (the project requires 3.12+), no Docker daemon, and no provisioned PostgreSQL 17/Redis mirror. Manifest totals and Docker refresh claims are therefore not independently certified here. The local web results are independently observed.
- No real authenticator ceremony, TOTP lock-ladder firing, refresh rotation/replay, post-MFA split-host reload, F7/F8 live filing, concurrent filing race, mailbox-content verification, backup/restore, load/failover, Peppol certification, or PDPA legal assessment was performed. Security notification wiring was inspected, but delivery to a mailbox was not independently observed.
- Current refresh-cookie `Secure` behavior could not be observed because no session was minted. Its source remains `Secure = not DEBUG`, and the public admin CSRF cookie was observed without `Secure`; the report does not pretend a current refresh cookie was captured.
- Findings are scoped to the paths reviewed. They are not a claim that no other defects exist or that the product is legally compliant as a whole.

---

## 1. Executive summary

The P206–P215 remediation work is substantive. The earlier non-IGDS override escape, payment-date loss, payment-detail omission, period-creation error swallowing, forged journal provenance/control-account posting, org-policy RLS invisibility, Box-13/BCRS issues, frequency transitions, IGDS write reachability, operator recovery, security notifications, and Django dependency patch are all present in current source with focused regressions.

The public deployment remains unsuitable for real use, and this review found two previously unreported GST lifecycle gaps:

1. **F7 cannot faithfully model successive amendments or request expiry.** One F7 is unique per period, an existing F7 is returned regardless of status, the 14-day due date is not enforced at filing, and source linkage is hard-coded to F5 even though IRAS permits F7 supersession of F5/F7/F8.
2. **F8 retained-asset controls are disclosure-only.** A final return can reach local `FILED` without the required retained-asset declaration or the Box 1/Box 6 output-tax routing that IRAS requires above S$10,000 unless an exception applies.

### 1.1 Current findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 0 | — |
| **High** | **2** | H-01 public development/insecure transport boundary · H-02 repository-published Owner credential trust model |
| **Medium** | **6** | M-01 F7 chain/expiry · M-02 F8 retained-asset/final-supply gates · M-03 payment reconciliation · M-04 UEN squat/oracle · M-05 evidence-free IGDS status · M-06 optional filing-control defaults |
| **Low** | **5** | L-01 broad organisation `IntegrityError` mapping · L-02 MFA resolver caller binding · L-03 non-atomic/fail-open operator-unlock audit · L-04 documentation drift · L-05 IGDS decimal-presentation mismatch |
| Informational | 4 | I-01 manual myTax boundary · I-02 static package version · I-03 shared-mirror state · I-04 verification limits |

### 1.2 Highest-value positive results

- **Live MFA gate:** the published password does not mint a session; API and browser both reach `mfa_required`. The browser renders a labelled 32-character input with `autocomplete="one-time-code"`; no cookies were issued before factor completion.
- **MFA source controls:** sealed TOTP secrets, password re-authentication, atomic anti-replay and recovery consumption, atomic lock-ladder selection, session/scope-bound step-up, WebAuthn per-kind single-use challenges, user verification, and sign-count checks are present.
- **F5 source controls:** per-line half-up arithmetic, negative-rate refusal, Box-13-only negative refusal, IGDS-only nonzero Box 19/21 refusal, derived-box ownership, overlap/frequency/staleness/review gates, immutable filed declarations, and post-filing locks are present.
- **Live boundary controls:** exact-origin CORS, minimised health output, protected health detail, JSON auth errors, and no unauthenticated session issuance held.
- **Local quality gates:** TypeScript, ESLint, 1,314/1,314 web tests in 160 files, standalone build, and npm audit with zero reported vulnerabilities all passed.

---

## 2. Architecture and deployment understanding

- **Backend:** Django 6.0.11/DRF/SimpleJWT, service-layer business rules, unmanaged ORM models, `ATOMIC_REQUESTS`, typed domain errors, Redis/Celery support.
- **Data:** SQL-first `database_schema.sql` at v1.2.65, seven domain schemas, `NUMERIC(19,4)`, transaction-local org/user GUCs, FORCE RLS, immutable journals/audit records and statutory triggers. Repository claims of 42 domain objects/141 policies were not independently queried here.
- **Frontend:** Next.js 16/React 19, in-memory access token, HttpOnly refresh cookie, JS-readable session hint, TanStack Query and Radix primitives.
- **MFA:** TOTP plus recovery codes and WebAuthn; per-user enrolment deadlines and org role policies; session-lineage/scope-stamped step-up; operator unlock and outbox security notifications.
- **GST:** 21-box F5 model, F7 disclosure and F8 final-return paths, partial exemption, RC/OVR monitors, declarations, local filing/payment evidence, and SQL/Python computation paths.
- **Public topology:** the four-service z-dev-sandbox mirror (PostgreSQL 17, Redis, Django development server, Next development server) behind two Cloudflare Tunnel hostnames. The compose file explicitly sets `DEBUG=true`, `config.settings.development`, and `next dev`. It has no Celery/Beat worker service. The production guide correctly calls for production Django settings, Gunicorn, standalone Next, and TLS; that is not the public mirror being tested.
- **Submission boundary:** `FILED` is a local record accompanied by an operator-supplied acknowledgement reference. It is not evidence that LedgerSG submitted to or was accepted by myTax/Corppass.

---

## 3. High findings

### H-01 — Public development stack, plaintext transport, DEBUG/admin and insecure-cookie posture

- **Location:** Public web/API; `docker/docker-compose-z-dev-sandbox.yml:18-20,28-37,193-196,202-238`; development settings/cookie configuration.
- **Description:** The internet-facing tunnel serves the development mirror rather than the production profile.
- **Evidence (Verified live):**
  - `http://ledgersg-api.jesspete.shop/health/` returned **200**, not an HTTPS redirect.
  - `http://ledgersg.jesspete.shop/login/` returned **200**, not an HTTPS redirect.
  - An unknown API route with `Accept: application/json` returned **404 text/html** containing Django DEBUG/URLconf and localhost markers.
  - `/admin/login/` returned **200** and issued a CSRF cookie without a `Secure` attribute.
  - Web HTML contains Turbopack, `.next/dev` and HMR artifacts. Browser HMR WebSockets returned 502; the Docker runbook explicitly identifies these and the CSP-blocked Cloudflare Insights beacon as development-only noise, so they are not counted as separate defects.
  - API CSP is report-only; the web development CSP includes `unsafe-eval` and `unsafe-inline`. The API response did not include HSTS; the web response did include HSTS.
- **Impact:** Route/internal disclosure, development attack surface, weak transport/session protections, and an unsafe boundary for real accounting evidence. Current MFA and exact-origin CORS reduce but do not remove this exposure.
- **Severity:** High.
- **Recommended fix:** Gate both demo hostnames with Cloudflare Access immediately. For any real use, deploy production Django settings and standalone Next behind enforced HTTPS/HSTS; use unique secrets, `Secure` cookies, enforced CSP, JSON production 404/500 responses, and no public admin/development routes. Add post-deploy smoke assertions for every item above.
- **Confidence:** Verified live and in compose/source.

### H-02 — Repository-published Owner credential remains the public-demo trust model

- **Location:** Docker environment/runner documentation and demo seed path; live `/api/v1/auth/login/`.
- **Description:** The repository still publishes a deterministic Owner password and reseeding instructions for a public accounting instance.
- **Evidence:** The current documents and runner contain the same default. Direct API and hydrated Chromium submission with that password returned `401 mfa_required`, proving the password verdict passed but the second factor was required. No session cookie was issued. Earlier reports' password-only Owner access is therefore **mitigated, not currently reproduced**.
- **Impact:** If MFA is disabled, reseeded to a factor-less state, or recovery material is exposed, any repository reader can attempt Owner access. Shared credentials also make audit evidence and synthetic data non-repudiable and let unrelated users affect one another's mirror state.
- **Severity:** High as a deployment/trust-model issue; current MFA materially lowers immediate password-only exploitability.
- **Recommended fix:** Remove the password from docs/seeds, rotate it, revoke existing sessions, and use disposable per-reviewer identities behind Cloudflare Access. Refuse known demo credentials on any non-isolated deployment. Do not rely on MFA remaining enabled on a shared account as the boundary.
- **Confidence:** Verified publication and live `mfa_required`; current full account takeover is **not** claimed.

---

## 4. Medium findings

### M-01 — F7 cannot model successive amendments or enforce the 14-day request lifecycle

- **Location:** `apps/backend/apps/gst/services/return_service.py:1856-1867,2019-2081,2108-2123`; `apps/backend/database_schema.sql:887`; `file_return` generally.
- **Description:** F7 request identity, source lineage and expiry semantics are incomplete.
- **Evidence (Verified at source):**
  1. `request_f7` accepts any FILED/AMENDED source, but looks up an existing F7 by `(org, type, period)` and returns it **regardless of DRAFT/COMPUTED/REVIEWED/FILED/AMENDED status**.
  2. The schema has `UNIQUE(org_id, return_type, period_start, period_end)`, so a second F7 for the same period cannot be represented.
  3. An expired draft is returned with its old due date rather than renewed/expired. `file_return` contains no F7 due-date expiry refusal, and no F7 expiry regression was found.
  4. Proposal and filed-delta source queries hard-code `return_type="F5"`; they do not preserve the actual source F7/F8 relationship.
  5. Current IRAS states that F7 supersedes the previously filed **F5, F7 or F8**, and that a requested F7 must be submitted within 14 days or it is deleted.
- **Impact:** A user cannot faithfully correct an earlier F7/F8, cannot renew an expired request cleanly, and can record a local F7 after the corresponding myTax request would have expired. Filed evidence can be missing or linked to the wrong source. The manual myTax boundary prevents this from proving an IRAS submission, but not from corrupting local statutory history.
- **Severity:** Medium.
- **Recommended fix:** Add an explicit `source_return_id`/supersession chain and amendment revision identity. Replace the blanket period uniqueness with a rule that permits historical F7s while allowing only one active request per source/period. Add an `EXPIRED` state or a controlled re-request workflow, and enforce expiry at filing. Use the actual source in proposal and declaration trails. Add tests for F7→F7, F8→F7, expired draft re-request, filing after expiry, and declaration lineage.
- **Confidence:** Reasoned from complete source/schema traces and current IRAS guidance; not live-executed because the demo account is MFA-gated.

### M-02 — F8 retained-asset declaration and output-tax routing do not gate filing

- **Location:** `return_service.py:351-549` (`build_final_return_checklist`), `1399-1418` and the rest of `file_return`, `2405-2543`, `2546-2822`; `tests/gst/test_retained_asset_schedule_p189.py:306-331`.
- **Description:** The F8 schedule/checklist is advisory, while the statutory filing transition does not require it.
- **Evidence (Verified at source):** The checklist explicitly returns `never_blocks_filing: True`, and its test pins that behavior. `file_return` checks outstanding F5s for F8 but never requires `retained_asset_declaration`, a no-assets declaration, or the going-concern exception. Its Box 1/Box 6 checklist item becomes done only after `FILED/AMENDED`, so it cannot serve as a pre-filing gate. IRAS requires output tax on qualifying retained assets when OMV exceeds S$10,000, reported in Box 1 and Box 6, unless an exception applies. The model also has invoice/tax-point dates but no delivery/performance date for the special F8 case of pre-cancellation supplies invoiced/paid after cancellation; only a generic reviewed override can compensate.
- **Impact:** A fresh F8 with no asset evidence can be marked `FILED` with zero or incomplete output tax, creating false assurance around a statutory final return. Post-cancellation invoicing for earlier supplies is also easy to omit.
- **Severity:** Medium.
- **Recommended fix:** Before F8 filing, require an explicit retained-assets-none declaration, a reconciled schedule/declaration, or a documented going-concern exception. Above S$10,000 without an exception, require appropriate Box 1 and Box 6 amounts or a reasoned, independently reviewed variance. Model/declare pre-cancellation supplies with later tax documents. Add missing-declaration, above-threshold zero-Box-6, exception, and post-cancellation-supply regression tests.
- **Confidence:** Reasoned from source/tests and IRAS; runtime filing was not executed.

### M-03 — GST payment evidence accepts any positive one-shot amount without liability reconciliation

- **Location:** `return_service.py:2825-2920`; `apps/backend/apps/gst/serializers.py:548-559`.
- **Description:** The P206 date/detail fixes work at source, but `pay_return` validates only FILED/AMENDED status, no previous payment, and a positive amount. It never compares the amount with Box 8/actual settlement liability and permits only one entry.
- **Evidence:** `paid_at` is populated for every accepted positive amount. No partial, underpayment, overpayment, instalment, outstanding-balance, or variance-reason rule exists in this service or the reviewed payment tests.
- **Impact:** A nominal payment can become the sole settlement evidence against a much larger liability; legitimate instalments cannot be represented faithfully. This undermines reconciliation even though it does not alter Box 8.
- **Severity:** Medium.
- **Recommended fix:** Use append-only payment allocations with summed settled/outstanding amounts and PARTIALLY_PAID/PAID/OVERPAID states. At minimum, require a variance reason for a different amount and do not present the return as fully settled.
- **Confidence:** Reasoned from current contract and tests; not live-executed.

### M-04 — Blank-UEN collision is fixed, but global UEN squatting/existence disclosure remains

- **Location:** `organisation_service.py:28-97`; organisation serializers and global UEN uniqueness.
- **Description:** Blank values now normalise to `NULL`, resolving the prior second-UEN-less-organisation collision. Any verified user can still reserve another entity's UEN without proving entity control, and explicit duplicate responses disclose registration.
- **Evidence:** Creation verifies the user's email, not UEN ownership. Duplicate handling checks/enforces a global UEN constraint. Format-only UEN/GST validation is an explicitly documented decision in `core/validators.py:1-26`, not a checksum or ownership proof.
- **Impact:** Onboarding denial/squatting and an authenticated existence oracle remain. The original R9-L6 identifier finding is therefore best classified as a documented format-validation limitation plus this unresolved ownership problem, not as an invented-checksum bug.
- **Severity:** Medium.
- **Recommended fix:** Introduce entity-claim verification/dispute handling before global exclusivity, neutral constant-shape responses, rate limits, and suspicious-claim audit. Keep blank-as-NULL.
- **Confidence:** Verified at source; no new live organisation was created.

### M-05 — `igds_approved` is an evidence-free, non-expiring self-declaration

- **Location:** `core/serializers/organisation.py:415-422,527-573`; `return_service.py:100-136,1736-1767`.
- **Description:** P207 makes the setting reachable and forces monthly filing, but one boolean opens the IGDS-only section without approval reference, effective/expiry dates, evidence attachment, or attestation.
- **Evidence:** Current tests accept only `igds_approved: true`. The boolean then controls Boxes 18–21. IRAS requires application to and approval by the Comptroller; current IGDS guidance describes monthly returns and approval valid for a notified period (the e-Tax guide states three years), so a permanent boolean cannot represent expiry/revocation.
- **Impact:** Mistaken or unauthorised self-assertion changes both the filing cadence and available statutory boxes, and can remain after actual approval lapses.
- **Severity:** Medium.
- **Recommended fix:** Model approval reference, approved/effective/expiry dates, attestation and optional evidence, immutably audited. Display “declared by operator; not verified with IRAS” until evidenced and enforce expiry/revocation at compute/file.
- **Confidence:** Verified at source and against IRAS guidance.

### M-06 — Strict maker-checker and immediate privileged MFA remain optional by default

- **Location:** `org_policy_service.py:162-179`; `mfa_service.py:904-929,968-1043`; `return_service.py:1454-1505`.
- **Description:** Strict four-eyes is enabled only by an explicit policy and absent/corrupt data reads off. The count-based reviewer/filer check still protects the REVIEWED path in multi-filer orgs, but plain computed filings need no review. Privileged factor-less users retain a 14-day enrolment window.
- **Evidence:** Current source deliberately preserves both policies. The current demo account happens to be MFA-enabled; that does not change the default for newly created Owners.
- **Impact:** A single Owner can complete filing without independent approval during the permitted bootstrap/policy configuration. This is an internal-control/secure-default risk, not a cryptographic MFA bypass.
- **Severity:** Medium for statutory-production policy; acceptable only as an explicitly disclosed single-user/demo choice.
- **Recommended fix:** Default strict maker-checker on for multi-filer production orgs, surface the active policy and single-filer exception at filing, and require Owner/Approver MFA at creation or use a short non-renewable setup window.
- **Confidence:** Verified at source.

---

## 5. Low findings

### L-01 — Organisation create/update maps every `IntegrityError` to a UEN duplicate

- **Location:** `organisation_service.py:77-97,396-404`.
- **Description:** Both handlers unconditionally translate any integrity failure into “UEN already exists.”
- **Impact:** CHECK, FK or unrelated failures receive a misleading remedy and lose their true category. Serializer validation limits common cases.
- **Recommended fix:** Handle only the named UEN unique violation/constraint; re-raise or type all others. Add a non-UEN integrity-failure regression for create and update.
- **Severity/Confidence:** Low · Verified at source.

### L-02 — MFA resolver accepts an arbitrary target UUID and its cross-tenant test does not vary it

- **Location:** `database_schema.sql:2742-2771`; `org_policy_service.py:208-245`; `tests/security/test_mfa_policy_resolver_p207.py:281-302`.
- **Description:** `core.resolve_enforced_mfa_bindings(p_user_id)` filters only `uo.user_id = p_user_id`; it never requires `p_user_id = core.current_user_id()`. The test sets user A's GUC and calls the function with user A, so it does not test user B's UUID under A's context. The current body therefore accepts a mismatched argument, contrary to the “only caller” comment.
- **Impact:** The application role can query binding/org/role names for another known user UUID at the SQL layer. Reviewed HTTP callers pass authenticated/gated user IDs, so **no public API exploit was established**. This is a least-privilege and assurance defect, not a claimed login bypass.
- **Recommended fix:** Require the argument to equal the transaction-local current user (or remove the argument and derive it), revoke PUBLIC EXECUTE and grant only the serving role, and add mismatched-GUC/argument tests.
- **Severity/Confidence:** Low · Verified at source; HTTP exploitability Unverified.

### L-03 — Operator unlock can complete without its audit event

- **Location:** `management/commands/mfa_unlock_totp_device.py:142-176`; `audit_event_log.py:100-121,160-187`.
- **Description:** The command updates the lock triple and then calls `AuditEventLog.emit` without `critical=True` or a surrounding transaction. The default emitter logs and returns `None` on failure.
- **Impact:** An audit-writer outage can leave a cap-locked account unlocked with no recovery audit row, contradicting the command's audit guarantee. This does not itself bypass authentication.
- **Recommended fix:** Wrap the reset and emission in one transaction, use `critical=True`, and add a failure-injection test asserting rollback and a nonzero command outcome.
- **Severity/Confidence:** Low · Reasoned from direct source; failure path not executed.

### L-04 — Current-status documentation remains internally contradictory

- **Location:** `AGENTS.md:3-13`; `Project_Architecture_Document.md:563-584,710,789,851`; `CLAUDE.md:1795-1804`; `README.md` current-status rows.
- **Description:** AGENTS calls the changelog/manifest the only current-status surfaces while retaining P201 figures. PAD lists 3,777 + 1,314 + 86 but `Total Passing = 4,110` instead of 5,177, Django 6.0.10 instead of 6.0.11, and 39 domain objects instead of the current claim of 42. CLAUDE retains 1,642 backend tests and schema v1.2.11. README retains older component counts.
- **Impact:** Agents and operators can rely on stale security, schema and verification claims—the same recurring N-3/F-10/R8-L3 class.
- **Recommended fix:** Generate all current figures from the manifest/schema/dependency pins and label historical snapshots explicitly. Add the PAD/CLAUDE/README surfaces to the same truth gate.
- **Severity/Confidence:** Low · Verified by direct comparison.

### L-05 — IGDS Boxes 18–20 retain cents in `filing_amounts` despite IRAS's general whole-dollar instruction

- **Location:** `apps/backend/apps/gst/serializers.py:421-446,505-538`.
- **Description:** `_WHOLE_DOLLAR_BOXES` omits Boxes 18, 19 and 20, so those values use two-decimal output. Current IRAS “Completing GST returns” says Boxes 6 and 7 use cents and **all other boxes** omit cents. Box 21 is already in the whole-dollar set.
- **Impact:** Operators transcribing an IGDS return may present values in a different precision from the public instruction. Internal four-decimal records are unaffected.
- **Recommended fix:** Confirm the live IGDS myTax field contract with a GST practitioner, then add Boxes 18–20 to the whole-dollar presentation set if confirmed and add a nonzero-cent identity fixture (18=8, 20=18+19). Preserve exact values in `boxes`.
- **Severity/Confidence:** Low · **Reasoned**, because the general IRAS text is explicit but the actual IGDS form was not exercised; this should not be changed blindly.

---

## 6. Informational items and design boundaries

- **I-01 — Manual filing:** The product prepares figures and records an operator-supplied reference; no direct myTax submission was found or attempted. UI/API wording should consistently say “recorded as filed” and keep the synthetic-vs-official acknowledgement distinction visible.
- **I-02 — Health version:** Public `version` remains `1.0.0`; `build_sha` is the useful deployed provenance and matched the reviewed application tree.
- **I-03 — Shared mirror state:** The demo identity is shared and its MFA state changed since earlier reports. This makes residue and audit outcomes time-sensitive. No foreign organisation or existing book was modified in this round.
- **I-04 — Verification limits:** Backend, full authenticated GST, real WebAuthn, mailbox and load/failover assurance remain outstanding; see §0.2. These limits are not application defects.

---

## 7. MFA assessment

### 7.1 Source controls

| Control | Current assessment | Evidence/confidence |
|---|---|---|
| Secret/challenge storage | Fernet-sealed TOTP secrets and WebAuthn challenges; previous-key decrypt-only rotation; plaintext/missing-key failures are typed. | Verified at source. Public development-key posture remains H-01. |
| Enrollment/removal | Password re-authentication for TOTP/passkey lifecycle; TOTP disable and passkey removal require fresh step-up; factor changes revoke sessions. | Verified at source. |
| TOTP verification | RFC-6238 ±1 step, encoded constant-time compare, conditional `last_used_counter` anti-replay update. | Verified at source. |
| Lockout | Five-strike counter, atomic escalation, 15m/60m/24h ladder and cap. No shared-account lockout was fired. | Verified at source; runtime ladder Unverified. |
| Recovery | Eight 128-bit single-use SHA-256 recovery artifacts; conditional consumption; usable during TOTP lock; notifications include remaining count. | Verified at source. |
| Step-up | 300-second session-lineage window with scope stamps; `filing` and `role_grants` require their own stamps; sid-less factor holders fail closed. | Verified at source. |
| Org policy | SECURITY DEFINER resolver closes the original RLS-invisible policy lookup on auth routes. | Original High resolved; L-02 records the remaining caller-binding defect. |
| WebAuthn | Per-kind sealed challenges, 120-second TTL, conditional consumption, RP/origin verification, passwordless UV requirement, sign-count regression checks and malformed-input bounds. | Verified at source; no real authenticator ceremony run. |
| Security notifications | TOTP/passkey lock, MFA disable and recovery-code use ride the outbox; mail failure does not reverse the security event. | Verified wiring only; delivery Unverified. |
| Operator recovery | Dry-run-by-default single-user management command, no HTTP unlock surface. | Present; L-03 records non-atomic/fail-open audit behavior. |

### 7.2 Live result

The current published-password journey is materially safer than in the earlier reports: API `POST /api/v1/auth/login/` returned **401 `mfa_required`**, and Chromium displayed the second-factor step. The input accepts up to 32 characters for either a TOTP or recovery code and carries `autocomplete="one-time-code"`. No refresh/session-hint cookies appeared before completion. No wrong code was submitted and no account lock was attempted.

**MFA verdict:** strong mechanisms with two low-severity recovery/resolver defects and permissive bootstrap/policy defaults (M-06). No authentication bypass was found in the reviewed paths.

---

## 8. GST and IRAS assessment

### 8.1 F5 controls that hold at source

- Per-line `ROUND_HALF_UP` GST arithmetic and typed `gst_rate_negative`/`gst_rate_missing` refusals are present. Historical live arithmetic in prior reports was not re-executed in this MFA-gated round.
- Boxes 4/8/18/20 are server-derived. Non-IGDS nonzero Box 19 or Box 21 raises `igds_section_requires_approval` at filing; the old MES escape is gone.
- Box 13 is the only non-negative box, matching current IRAS guidance. Box-13 GL variance requires REVIEWED, and BCRS deposit lines on revenue/other-income are refused.
- F5/F8 overlap, org-frequency binding, frequency-transition protection, period-open/staleness, override-reason/review, legacy-fallback review, filed immutability and post-filing locks are present.
- Manual journal API provenance is MANUAL-only; manual GST/AR/AP/system-control postings are refused. This closes R9-M1 at source.
- F5 payment declared dates now persist in local time and detail responses include `payment` and `paid_at`; M-03 is the remaining reconciliation issue.

### 8.2 F7/F8 verdict

F7 has the correct IRAS $3,000/5% disclosure concepts and a +14-day request due date, but its chain and expiry implementation is incomplete (M-01). F8 has the correct segment/due-date/outstanding-F5 concepts and useful schedules, but its retained-asset checklist explicitly does not block filing (M-02). Neither should be represented as a fully validated statutory journey without the recommended regressions.

### 8.3 Regulatory references

- IRAS, **Completing GST returns (F5/F8)**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
- IRAS, **Correcting errors (GST F7)**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`
- IRAS, **Import GST Deferment Scheme**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds)`
- IRAS e-Tax Guide, **GST: Import GST Deferment Scheme**: `https://www.iras.gov.sg/media/docs/default-source/e-tax/etaxguide_gst_import-gst-deferment-scheme.pdf`
- IRAS, **Cancelling GST registration**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration`
- IRAS, **Responsibilities of GST-registered businesses**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/responsibilities-of-a-gst-registered-business`

---

## 9. Prior-report resolution matrix

“Resolved” means the named defect is addressed in current source; it does not imply every adjacent workflow is defect-free. “Source” is not silently promoted to “live.”

### 9.1 `Independent_Code_Review_Audit_Report_2026-12-13_1.md`

| Original ID | Current status | Evidence/qualification |
|---|---|---|
| N-1 redirect backslash | **Resolved** | Shared `safeRedirect` rejects backslashes/origin changes; all login call sites use it; local web suite passed. |
| N-2 negative GST rate | **Resolved** | Typed `gst_rate_negative` precedes the zero-rate branch. |
| N-3 document drift | **Open / recurring** | See L-04. |
| N-4 range-pinned dependencies | **Resolved** | Pins remain; Django advanced to 6.0.11 for security patches. |
| N-5 F5/F8 overlap invariant | **Resolved at source** | Service and SQL guards remain; P206 also surfaces trigger failures instead of swallowing them. Backend suite not run here. |
| N-6 live E2E unavailable | **Superseded, scoped** | Public API and real Chromium were executed; authenticated GST remains unexecuted because MFA is now required. |
| F-01 non-IGDS Box 19/20 escape | **Resolved at source** | P206 typed refusal and regression tests exist; M-05 is the separate approval-evidence issue. |
| F-02 no IGDS write surface | **Resolved, residual** | Writable/monthly-forcing surface exists; evidence/expiry gap is M-05. |
| F-03 blank UEN + squat/oracle | **Partial** | Blank→NULL fixed; global squat/oracle remains M-04. |
| F-04 public development stack | **Open** | Re-verified live as H-01. |
| F-05 published Owner credentials | **Open, MFA-mitigated** | Password remains published/valid; live second factor is now required (H-02). |
| F-06 Box-13 variance/BCRS | **Resolved at source** | P208 variance review and BCRS revenue/other-income guards with tests. |
| F-07 unbounded registration date/frequency | **Resolved at source** | 30-day bound and settings frequency surface/transition control exist. |
| F-08 error-envelope inconsistency | **Partial** | Domain envelopes/JSON handlers improved; live DEBUG routing errors remain HTML under H-01. |
| F-09 no security notifications | **Resolved in wiring** | P211 outbox notifications exist; mailbox delivery not independently observed. |
| F-10 documentation drift | **Open / recurring** | See L-04. |
| F-11 manual filing/no myTax | **Design boundary** | I-01; do not interpret local FILED as IRAS acceptance. |
| F-12 step-up ergonomics | **Unchanged design note** | Shared TOTP counter can require the next timestep between login and step-up; not re-executed. |

### 9.2 `Independent_Code_Review_Audit_Report_2026-12-13_2.md`

| Original ID | Current status | Evidence/qualification |
|---|---|---|
| R9-H1 published Owner credential | **Open, MFA-mitigated** | H-02; password-only login no longer yields a session. |
| R9-H2 public development/plaintext/cookie | **Open** | H-01 re-verified; admin CSRF cookie also lacks `Secure`. |
| R9-M1 journal control accounts/forged `source_type` | **Resolved at source** | API accepts MANUAL only; P208 refuses system/control accounts and covers the original GST-output/AR examples. A later report's unsupported carry-over of this item should not be repeated. |
| R9-M2 no four-eyes/practical MFA filing control | **Partial** | Strict policy and step-up exist; defaults/grace remain M-06. |
| R9-L1 DEBUG HTML/error envelopes | **Open in live development profile** | H-01; production-profile handlers were not live-tested. |
| R9-L2 100-year lock/no operator exit | **Resolved with new Low** | Operator command exists; L-03 identifies its fail-open audit path. |
| R9-L3 non-IGDS override residual | **Resolved at source** | P206 refuses Boxes 19/21 for non-IGDS filers. |
| R9-L4 wrong F7 route in error | **Resolved** | Canonical `request-f7/` route and corrected message are present. |
| R9-L5 stale `/generate/` guide route | **Resolved at source** | Canonical detail POST remains and route-documentation regression exists; not executed here. |
| R9-L6 UEN/GST identifier validation | **Reclassified / partial** | Format validation is an explicit design choice, not a proven checksum defect; ownership/squatting remains M-04. |
| R9-L7 Decimal repr in validation | **Resolved** | Negative box messages use plain string values. |
| R9-L8 dashboard threshold naming | **Resolved at source** | P209 rename regression exists. |
| R9-I1 tunnel outage | **Not reproduced** | Both services were healthy during this window; no availability conclusion beyond it. |
| R9-I2 shared-mirror cross-talk | **Persists operationally** | Shared account/MFA state remains mutable across reviewers (I-03). |
| R9-I3 static health version | **Persists as informational** | `build_sha` supplies actual provenance (I-02). |
| R9-I4 manual IRAS submission | **Design boundary** | I-01. |
| R9-I5 doc drift | **Open / recurring** | L-04. |
| R9-I6 refund dashboard | **Not re-verified** | No authenticated dashboard fixture was available; no closure claim. |
| R9-I7 step-up UX | **Unchanged design note** | No new evidence. |

### 9.3 `Independent_Code_Review_Audit_Report_2026-12-13_3.md`

| Original ID | Current status | Evidence/qualification |
|---|---|---|
| R8-H1/H2 credentials/development stack | **Open** | H-01/H-02; credential path now requires MFA. |
| R8-M1 shared-mirror residue/default org | **Persists as operational condition** | I-03; not a code authorization finding. |
| R8-M2 IGDS/F5-F8 fixes not live-reproven | **Still not live-reproven in this round** | Current source fixes are present; MFA prevented a fresh filing cycle. |
| R8-L1/L2 guessed-route 404s | **Closed as documentation/probe issues** | Canonical auth/GST URL maps were read; guessed paths are not vulnerabilities. Live DEBUG HTML remains H-01. |
| R8-I1 build provenance | **Resolved and re-verified** | Health SHA is an ancestor of HEAD with no application diff. |
| R8-I2 session-hint domain/reload | **Code/deployment prior evidence retained; not re-verified** | No authenticated session was available for a new reload test. |
| R8-I3 corpus counts | **Partially verified locally** | Web 1,314 passed; backend 3,777 and E2E 86 remain repository/Docker-refresh claims. |
| R8-F1…F14 remediation catalogue | **Substantively holds at source** | P206–P215 builds on these controls; F7/F8 issues in M-01/M-02 are additional paths, not a reversal of the original F5 overlap/IGDS fixes. |

### 9.4 `Independent_Code_Review_Audit_Report_2026-12-13_4.md`

| Original ID | Current status | Evidence/qualification |
|---|---|---|
| R8-H1/H2 credentials/development stack | **Open** | H-01/H-02. |
| R8-H3 org-policy MFA lookup RLS-invisible | **Original High resolved at source** | P207 SECURITY DEFINER resolver exists with app-role tests; L-02 is the narrower arbitrary-target/SQL assurance defect. |
| R8-M1 non-IGDS IGDS overrides | **Resolved at source** | P206 typed refusal covers Boxes 19 and 21. |
| R8-M2 supplied payment date ignored | **Resolved at source** | Declared local date persists; exact-date tests exist. M-03 concerns amount reconciliation, not date loss. |
| R8-M3 blanket period `IntegrityError` | **Resolved at source** | P206 distinguishes unique races, trigger overlap and other failures with regressions. |
| R8-L1 payment detail omitted | **Resolved at source** | `payment` and `paid_at` are in detail fields. |
| R8-L2 uncontrolled frequency transitions | **Resolved at source** | P208 blocks changes while live returns exist; IGDS monthly obligations are separately enforced. |
| R8-L3 architecture-document drift | **Open / recurring** | L-04. |
| R8-I1 manual myTax | **Design boundary** | I-01. |
| R8-I2 availability events | **No current failure observed** | No causal inference is made from this short healthy window. |
| R8-I3 test-data residue | **Shared-state condition remains** | I-03. |
| R8-I4 verification limits | **Updated in §0.2** | Web gates are now locally verified; backend/authenticated GST remain outstanding. |

---

## 10. Executed live and local verification

### 10.1 Public API/browser scenario log

| Scenario | Observed result | Verdict |
|---|---|---|
| Root/versioned health | 200, healthy/connected, `build_sha=5ed53f1c…`; only status/database/version/build keys | Pass |
| Bogus health-detail token | Same minimised body, no detail disclosure | Pass |
| Deployed SHA vs clone | Ancestor of HEAD; no `apps/` diff to HEAD | Pass |
| Plain HTTP API and web | Both returned 200 without HTTPS redirect | **Fail → H-01** |
| CORS actual web origin | Exact origin plus credentials | Pass |
| CORS attacker origin | No `Access-Control-Allow-Origin` | Pass |
| Unknown API route with JSON Accept | 404 HTML with Django/URLconf/localhost markers | **Fail → H-01** |
| Django admin | Login 200; CSRF cookie lacks `Secure` | **Fail → H-01** |
| Unauthenticated `/auth/me/` | 401 JSON `not_authenticated` | Pass |
| Garbage bearer | 401 JSON, no protected data | Pass |
| Refresh without token | 400 JSON `missing_token`, no session | Pass |
| Demo password via API | 401 `mfa_required`; no cookie/session | Pass with H-02 context |
| Unknown user login | 401 `invalid_credentials`; no user data | Pass |
| Hydrated Chromium demo login | POST to real API → 401 `mfa_required` → second-factor UI | Pass |
| MFA input semantics | Labelled `totp_code`, max 32, one-time-code autocomplete | Pass |
| Pre-auth cookies/reload | No cookies; reload returns to initial login, with no authenticated state claimed | Pass |
| Desktop/375 px login | No horizontal overflow; viewport/scroll width 375/375 on mobile | Pass |
| Browser runtime | No page exceptions or HTTP 5xx; expected development HMR/CSP noise observed | Pass with H-01 context |
| Early pre-hydration probe | Native `POST /login/`, not API; no credentials in URL. After waiting for hydration, real API flow passed. | Harness timing note; `method="post"` safety purpose confirmed |

### 10.2 Local executable gates

| Check | Result |
|---|---|
| `npm ci --ignore-scripts` in `apps/web` | 611 packages installed; install-time audit reported zero vulnerabilities |
| `npm run typecheck` | Passed |
| `npm run lint` | Passed |
| `npm test` | **160 files, 1,314/1,314 tests passed** in 110.19 s |
| `npm run build:server` | Next.js standalone production build passed |
| `npm audit --json` | **0** info/low/moderate/high/critical across 727 resolved dependencies |
| Backend pytest/Ruff/mypy/RLS smoke | Not run: incompatible local Python and absent Docker/PG17/Redis substrate |
| Canonical Docker matrix | Not run: no Docker daemon; repository refresh reports 3,777 backend/1,314 web/86 E2E but these are not independently certified here |

---

## 11. Review dimensions and pre-mortem

- **Correctness/data integrity:** statutory state machines, source lineage, decimal arithmetic, period uniqueness, payment evidence and audit atomicity were the highest-risk areas; M-01, M-02, M-03 and L-03 resulted.
- **Security:** MFA, RLS resolver, public transport/cookies/admin, CORS, auth errors and demo trust were checked; H-01/H-02/L-02 resulted. No injection or auth bypass was established in reviewed paths.
- **Reliability/concurrency:** anti-replay, conditional consumption, row locks, period-creation error mapping, payment one-shot update and notification failure policy were inspected. Failure-injection tests remain necessary for L-03 and filing races.
- **Performance/scale:** no new N+1 claim is made. Return/proposal queries and org policy lookups were reviewed for correctness, not benchmarked. No load test or large-ledger profiling was performed.
- **Testing:** focused regressions exist for most prior fixes. Missing coverage now includes F7 supersession/expiry, F8 filing gates, resolver argument/GUC mismatch, operator-unlock audit failure, payment variance and IGDS decimal presentation.
- **Maintainability/docs:** source contains extensive historical comments; current docs still drift (L-04). The SQL-first model makes schema/service parity and explicit source links especially important for F7.
- **Dependency health:** npm audit is clean locally; Django 6.0.11 is pinned. Python dependency audit was not independently run.

Pre-mortem for the recommended remediation: schema changes must preserve filed history rather than rewriting it; F7 migration must backfill explicit source links only where provable; F8 gates must allow genuine no-asset and going-concern cases; IGDS expiry changes must not invalidate historical returns; and all new filing gates need empty/null, concurrent, malformed and legacy-row tests before production rollout.

---

## 12. Prioritized remediation plan

1. **Contain the public mirror (H-01/H-02):** Cloudflare Access, remove/rotate published credentials, revoke sessions, then production settings/standalone Next, HTTPS/HSTS, secure cookies and JSON errors.
2. **Correct F7 lifecycle (M-01):** explicit supersession/source chain, revision-aware uniqueness, expiry/re-request behavior and filing-time enforcement, with F5/F7/F8 lineage tests.
3. **Close F8 statutory gates (M-02):** mandatory declaration/evidence and above-threshold Box 1/Box 6 checks; cover the post-cancellation-supply case and exceptions.
4. **Reconcile payments (M-03):** append-only settlement allocations and truthful partial/outstanding states.
5. **Harden scheme/entity declarations (M-04/M-05):** UEN claim workflow and evidence-bearing, expiring IGDS status.
6. **Choose statutory secure defaults (M-06):** explicit production MFA/maker-checker policy rather than silently relying on bootstrap windows and opt-in controls.
7. **Close assurance Lows (L-01–L-05):** narrow integrity mappings, bind/restrict the SQL resolver, make operator-unlock audit atomic/critical, generate status docs, and confirm IGDS decimal presentation against the actual form.
8. **Re-verify on an isolated app-role stack:** run the canonical backend/web/E2E/RLS matrix, then real TOTP and virtual-authenticator journeys, full F5/F7/F8 transaction fixtures, failure injection, mailbox delivery and external production-header/cookie checks.

---

## 13. Hand-off

- **Changed by this audit:** only this report was added. No application source, schema, package manifest, lockfile, test, live organisation, live return, live MFA setting, or existing book was modified. Temporary browser/API probe files were deleted.
- **Verified directly:** revision/deployment identity, local web gates and npm audit, public API/transport behavior, hydrated Chromium MFA transition, current source implementations and current IRAS guidance.
- **Reasoned but not executed:** M-01/M-02 runtime reproductions, M-03 payment variance behavior, L-01 non-UEN integrity branches, L-02 SQL cross-user call impact, L-03 audit-writer failure, and L-05 actual IGDS form behavior.
- **Still required before production reliance:** isolated full-suite evidence, authenticated GST journeys, real passkey/TOTP lifecycle tests, and remediation of H-01/H-02 plus M-01/M-02 at minimum.
- **Commit/push:** no commit or push was made; no repository credentials or SSH wrapper were available, and publishing the report was not required to establish the findings.
