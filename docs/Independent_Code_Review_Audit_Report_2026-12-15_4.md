# LedgerSG — Independent Code Review, Regulatory Compliance, Prior-Audit Validation & Live Scenario E2E

| Field | Value |
|---|---|
| Audit date | 2026-12-14 UTC (2026-12-15 SGT); live work approximately 23:21–23:51 UTC |
| Mode | Mode C — audit/review and remediation validation. No LedgerSG application source, schema, manifest or test was changed |
| Repository | `https://github.com/nordeim/ledgersg.git`, cloned into the workspace |
| Reviewed `main` | `86a0bfee7cc5af2fed99ec937295b15761a362c6` |
| Live build reported by health | `508d838c7b13688fed68b6eb2972269311d7e4a2` |
| Source/deployment relationship | Live SHA is an ancestor of reviewed HEAD; `git diff 508d838c..HEAD -- apps` is empty |
| Public web | `https://ledgersg.jesspete.shop/` |
| Public API | `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md` |
| Primary focus | MFA/TOTP/WebAuthn/policy composition; GST F5/F7/F8 and IRAS alignment; deployment security; accounting integrity |
| Release verdict | **NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel. Immediate signing-key rotation and containment are required.** |

> This is an engineering review, not legal advice, an IRAS certification, a penetration test, or proof that every repository test passes. Confidence labels are **Verified** (executed or directly inspected with the channel stated) · **Reasoned** (logical conclusion from traced source/contracts, not executed on that path) · **Assumed** · **Unverifiable** in this environment.

---

## 0. Honesty and verification ledger

### 0.1 Evidence actually obtained

1. **Fresh clone and provenance — Verified.** The repository was cloned at `86a0bfee`. Both health routes reported `508d838c`. Ancestry and the empty application diff to HEAD were checked locally.
2. **Required documents and skills — Verified as section-based review.** The architecture, authentication, middleware, GST, deployment and current-status sections of `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md` and `API_CLI_Usage_Guide.md` were reviewed. The five requested Docker runbooks and the canonical runner were read. The skills catalog and the bodies of `code-review-and-audit`, `security-and-hardening`, `code-review-checklist`, `verification-and-review-protocol`, `webapp-testing-journey` and `e2e-testing-lessons` were applied through their native/manual fallback. No generic skill orchestrator is represented as executed.
3. **Prior reports — Verified.** All six requested 2026-12-14 reports were read. Their conflicting closure statements were treated as leads, not evidence. §7 preserves their original IDs and identifies incorrect or over-broad conclusions.
4. **Current source — Verified at source.** MFA login/enrolment/replay/recovery/step-up/WebAuthn, organisation policy and UEN handling, GST calculation/filing/amendment/payment/F8 schedules, SQL resolver/grants, journal controls, deployment settings and operator recovery were inspected.
5. **Authenticated synthetic scenario — Verified with a bounded exception.** One new organisation was created and used exclusively. Its mixed sale/purchase books and Q3 F5 were computed successfully. Filing, payment and IGDS mutation scenarios then stopped at the real `mfa_step_up_required` gate. No existing demo organisation, shared book, real IRAS endpoint, MFA factor or lock counter was intentionally changed.
6. **Key-management proof without exploitation — Verified.** The access token issued to this reviewer was decoded locally and its HS256 signature recomputed against repository-published candidates. It matched the default in `docker/run_z_sandbox_tests.sh`; it did not match the separate static Django development `SECRET_KEY`. No token was forged or submitted.
7. **Live API/transport/browser matrix — Verified.** Health, HTTP and HTTPS, CORS allow/deny, DEBUG errors, public admin, cookies, authenticated organisation setup, mixed F5 arithmetic, UEN duplicate behavior, filing/MFA gates, journal controls, deregistration settings, and a hydrated Chromium invalid-login/protected-route journey were executed.
8. **Local quality/security gates — Verified.** Web typecheck, ESLint, all 1,314 web tests in 160 files, standalone production build and npm audit passed. `pip-audit` checked all 21 pinned Python runtime dependencies with no known vulnerability. Bandit output was triaged rather than quoted as raw alarm counts.
9. **IRAS primary guidance — Verified against current public pages.** F5/F8 decimal and negative-value rules, F7 supersession and 14-day expiry, F8 retained-asset/cross-cancellation rules, and IGDS approval/monthly filing were checked against the official sources in §5.1.

### 0.2 Material limitations

- **No canonical backend/container matrix.** The sandbox has Python 3.11 (the backend requires 3.12+), no Docker daemon, no PostgreSQL 17 and no Redis. `pytest`, Ruff, mypy, RLS smoke, the 86-test Playwright suite and `docker/run_z_sandbox_tests.sh` were not run. Repository/Docker-refresh totals of 3,791 backend and 86 E2E remain **Unverifiable here**, not failures.
- **MFA lifecycle ceremonies were not mutated.** The shared demo account later reported TOTP enabled. I did not enrol/disable a factor, submit a wrong TOTP, consume recovery codes, fire the lock ladder, or run a real WebAuthn authenticator. Those mechanisms are graded at source unless a live gate is explicitly stated.
- **Filing-dependent live checks stopped safely.** Q3 remained `REVIEWED`; no F5/F7 became `FILED`, no payment was recorded and no IGDS state changed. Live payment reconciliation, F7 succession and non-IGDS filing refusal are therefore source findings, not claimed live reproductions.
- **The shared demo identity is mutable.** The initial password login returned HTTP 200. Approximately eight minutes later the same identity reported `mfa.enabled=true` and all sensitive operations required step-up. The interval is not presented as an MFA bypass: another actor may have enrolled a factor in that window. This itself demonstrates why a shared public Owner is unsuitable for audit evidence.
- **Cleanup is incomplete and disclosed.** Synthetic organisation `92813bc7-0ecd-43a9-919c-efc36aef3a54` (name `Isolated Audit audit-1797290826`) remains active because its deletion also returned `403 mfa_step_up_required`. It contains only the synthetic records described in §6. No existing organisation was modified. An operator with the current factor should deactivate it after review; its synthetic UEN remains reserved until the entity-claim design is corrected.
- **Historical narrative was not treated as current proof.** The large documents contain extensive sprint history. Current code and executable observations take precedence over closure prose, badges and prior reports, including this repository's later 2026-12-15 reports.

---

## 1. Executive summary

LedgerSG has substantial accounting and MFA engineering: exact per-line decimal arithmetic, server-derived boxes, immutable declarations, conditional anti-replay/recovery updates, session-lineage-bound step-up, period locks, RLS and focused regression tests. The live mixed F5 matched an independent oracle exactly, and the public browser's invalid-login path was state-blind and free of page/5xx errors.

The repository's claim that every actionable prior finding is closed is nevertheless incorrect:

- A live access token is signed by a **repository-published Compose default key**. This is a release-blocking secret-management failure. The precise root cause differs from the later report's static-development-key hypothesis; both are documented in LSG-C01.
- F7 supersession/expiry and payment reconciliation remain explicitly deferred by P216. F8 is more incomplete than earlier reports state: there is no public creation route and no writable deregistration date. If an F8 row already exists, its filing path still does not require the retained-asset declaration or Box 1/Box 6 reconciliation.
- UEN ownership, IGDS provenance, privileged-policy defaults, opening-balance behavior and several defence-in-depth controls remain open.
- The public deployment serves development tooling over plain HTTP with DEBUG HTML, public admin and non-Secure development cookies. Exact-origin CORS, minimised health output and strong web headers are real mitigations, not a production boundary.

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG-C01 |
| High | 2 | LSG-H01, LSG-H02 |
| Medium | 9 | LSG-M01 through LSG-M09 |
| Low | 6 | LSG-L01 through LSG-L06 |
| Informational | 4 | LSG-I01 through LSG-I04 |
| **Total** | **22** | Ordered by severity below |

### 1.2 Highest-value positive results

- Live mixed F5: Boxes 1/2/3/4/5/6/7/8/13 exactly `1000.55 / 500.00 / 200.00 / 1700.55 / 400.00 / 90.05 / 36.00 / 54.05 / 1700.55`.
- Live filing, IGDS settings and organisation deactivation all failed closed with `403 mfa_step_up_required`; no partial state transition occurred.
- TOTP source includes password re-authentication, Fernet envelopes, conditional anti-replay and recovery consumption, atomic lock-ladder selection, and session/scope-aware step-up.
- WebAuthn source includes maintained-library verification, sealed single-use challenges, UV enforcement for passwordless login and spec-aware sign-count handling.
- Exact-origin CORS was observed: the real web origin was reflected with credentials; `https://attacker.invalid` received no allow-origin header.
- Public health exposed only status/database/version/build SHA, including with a bogus detail token.
- The browser rejected a non-existent account with generic `invalid_credentials`, set no cookies, rendered no accounting data, and redirected `/dashboard/` to `/login/?redirect=%2Fdashboard%2F`.
- Local web: 1,314/1,314 tests passed, TypeScript/ESLint/build passed, npm audit 0; Python runtime audit 0 known vulnerabilities.

---

## 2. Architecture and deployment understanding

- **Web:** Next.js 16/React 19 App Router, TanStack Query and Radix primitives. Access tokens are held in module memory; refresh/session evidence uses cookies. The public mirror serves `next dev`, not the standalone build.
- **API:** Django 6.0.11/DRF/SimpleJWT, service-layer business rules, unmanaged ORM mirrors, typed errors, Redis/Celery support, pyotp and maintained WebAuthn verification.
- **Data:** SQL-first PostgreSQL schema v1.2.65, seven domain schemas, `NUMERIC(19,4)`, transaction-local org/user GUCs, FORCE RLS, immutable journals/audit records and statutory triggers. The documented 42-object/141-policy census was not independently queried here.
- **MFA:** TOTP plus recovery codes and WebAuthn; per-user enrolment deadlines and org role policies; 300-second session-lineage-bound step-up; only `filing` and `role_grants` are scope-stamped.
- **GST:** 21-box F5, F7 assistance, F8 schedule/declarations, historical tax rates, reverse charge, apportionment, local filing declarations and payment evidence. `FILED` is a local record of a manual myTax declaration, not IRAS acceptance.
- **Public topology:** Four-service z-dev-sandbox mirror (PostgreSQL 17, Redis, Django development server, Next development server) behind two Cloudflare Tunnel hostnames. Celery/Beat are absent from this mirror. The production guide correctly calls for Gunicorn, production Django settings, standalone Next and TLS; that is not the public deployment tested.
- **Key chain:** Base settings construct `SIMPLE_JWT["SIGNING_KEY"]` from the environment before development overrides Django's `SECRET_KEY`. The Compose environment therefore drives JWT signing. The externally observed value is the runner's published fallback, not the later static development literal.

---

## 3. Findings — ordered by severity

## Critical

### LSG-C01 — Live JWTs are signed by a repository-published Compose default key

- **Location:** `docker/run_z_sandbox_tests.sh:59`; `docker/docker-compose-z-dev-sandbox.yml:28-37`; `apps/backend/config/settings/base.py:343-350`; `apps/backend/config/settings/development.py:27-37,135-141`.
- **Description:** The public API issues HS256 access tokens signed with the runner's repository-known fallback `Z_SANDBOX_SECRET_KEY`. This is active key material on an internet-reachable service.
- **Evidence:** Locally recomputing the signature of this reviewer's own live token matched that published runner default. The same token did not match the static `development.py` `SECRET_KEY`. Base settings capture `SIMPLE_JWT["SIGNING_KEY"]` from the environment before the development profile rebinds Django's `SECRET_KEY`, which explains the exact chain and corrects the later report's root-cause hypothesis. No forged token was created or submitted.
- **Impact:** Anyone with the public source and a valid target user UUID can plausibly mint accepted access tokens, subject to user-state and membership checks. The demo account's UUID was not harvested and no cross-tenant exploit was attempted, so end-to-end account takeover is **Reasoned**, not claimed as reproduced. Public MFA/AP envelope defaults compound a separate database-disclosure scenario (LSG-M09).
- **Recommended fix:** Immediately gate or withdraw both public hostnames. Deploy a high-entropy environment secret not present in any repository/runbook, rotate it, revoke every refresh/session token, and assert at startup that the effective JWT key differs from every published development/default value. Add a negative test proving tokens signed by all old/public candidates are rejected. Preserve logs for incident assessment and reissue demo credentials only after containment.
- **Severity:** Critical — authentication key compromise in the live production path; blocks release.
- **Confidence:** **Verified** for the live signature match and configuration chain; **Reasoned** for exploit impact.

## High

### LSG-H01 — Internet-facing development serving, plaintext HTTP, DEBUG/admin and insecure-cookie posture

- **Location:** Public web/API; `docker-compose-z-dev-sandbox.yml:29,37,193-238`; `development.py:25,58,241-248`; `_refresh_cookie.py:56-80`.
- **Description:** The public tunnel exposes the development mirror rather than a production serving profile.
- **Evidence (Verified live):** `http://` API health and web login each returned **200 without an HTTPS redirect**. Unknown API routes returned HTML Django technical 404 content with `Request URL:`. `/admin/login/` returned 200 and a CSRF cookie without `Secure`. Web HTML contains Turbopack, `next-devtools` and `.next/dev`; its CSP permits `unsafe-eval` and `unsafe-inline`. API CSP is report-only. The web HSTS header is present but does not repair an origin that still serves HTTP. Source sets refresh/hint `secure=not DEBUG`; this review captured a non-Secure `session_hint`, not a refresh cookie.
- **Impact:** Development route/internal disclosure and attack surface, insecure transport/session behavior, console-only email, and long development token lifetimes. This is unsuitable for real accounting evidence even where application controls are correct.
- **Recommended fix:** Gate the demo with Cloudflare Access immediately. For real use, serve production Django/Gunicorn and standalone Next, enforce HTTP→HTTPS and HSTS, set `DEBUG=False`, use `Secure` cookies and SMTP, remove public admin/debug routes, enforce CSP, and add external header/cookie/redirect smoke assertions.
- **Severity:** High.
- **Confidence:** **Verified live and at source.**

### LSG-H02 — Repository-published shared Owner credential remains the public-demo trust model

- **Location:** `docker/env_settings_explained.md:6-15`; `docker/z_sandbox_last_refresh_summary.md:58-59`; demo seed path; live demo identity.
- **Description:** Current runbooks publish a deterministic Owner identity/password and reseeding instructions. A count excluding prior independent-audit reports still found the password in **134 tracked files**. It is not repeated here.
- **Evidence:** The supplied password succeeded once during this review. The identity subsequently reported TOTP enabled, and filing/IGDS/deactivation required step-up. MFA therefore mitigates immediate password-only actions but does not establish isolation or non-repudiation. Source also intentionally charges a no-code correct-password probe against the device lock counter (`auth_service.py:238-273`), so publication creates a griefing vector as well as a credential risk.
- **Impact:** Any reader can attempt Owner access, charge shared factor counters and contaminate shared evidence if a factor is reset/reseeded or exposed. Reseeding can restore the known password. Concurrent reviewers can change one another's authentication state, as this review's timing illustrates.
- **Recommended fix:** Remove the password from current docs/seeds and history where practical, rotate it at the identity store, invalidate sessions, gate the tunnel and use disposable per-reviewer users/organisations. Refuse known demo credentials on non-isolated deployments. Never use the shared Owner for lockout, MFA or destructive tests.
- **Severity:** High as a deployment/trust-model issue; current MFA reduces but does not remove it.
- **Confidence:** **Verified** for publication, password validity at observation time and live MFA gates.

## Medium

### LSG-M01 — F7 cannot model successive amendments or enforce the 14-day request lifecycle

- **Location:** `return_service.py:1856-1867,2019-2123`; `database_schema.sql:887`; P216 forward register at `docs/REMEDIATION_PLAN_2026-12-14_P216.md:219-220`.
- **Description/evidence:** One F7 is unique per period. `request_f7` returns an existing F7 regardless of DRAFT/COMPUTED/REVIEWED/FILED/AMENDED status; no filing-time expiry refusal exists; proposal and declaration source queries hard-code `return_type="F5"`. Current IRAS states F7 supersedes a previously filed F5, F7 or F8 and is deleted if not submitted within 14 days of request. P216 explicitly leaves this redesign registered.
- **Impact:** A second correction can reuse a terminal row, expired local requests can remain fileable, and F7→F7/F8→F7 lineage can be missing or wrong. Local statutory history can diverge from myTax even though no direct submission occurs.
- **Recommended fix:** Add explicit `source_return_id`, supersession/revision identity, request/expiry timestamps and terminal states. Permit historical F7s while allowing one active request per source/period. Enforce expiry except IRAS-issued deadlines, and compute against the latest filed source. Add F5→F7→F7, F8→F7, expired re-request, day-14/day-15 and declaration-lineage tests.
- **Severity:** Medium.
- **Confidence:** **Reasoned** from complete source/schema traces and current IRAS; live filing was MFA-blocked.

### LSG-M02 — F8 cannot be initiated through the public API/UI; its required deregistration date is silently unwritable

- **Location:** `return_service.py:2405-2543` (`create_f8_final`); `apps/gst/views.py`; `apps/gst/urls.py`; `core/serializers/organisation.py:363-573`; `core/views/organisations.py:458-478`.
- **Description/evidence:** `create_f8_final` is called by tests but by no GST view, and no creation route exists. Its error tells the operator to set `gst_dereg_date` through settings, but that field is absent from `OrganisationSettingsSerializer`. A live PATCH with `{"gst_dereg_date":"2026-09-30"}` returned **200** with `updated_fields: []`, falsely saying “Settings updated successfully.” No web source reference to an F8 creation journey was found.
- **Impact:** An external user cannot start the final-return workflow at all. The no-op success response is particularly dangerous: an operator can believe deregistration was recorded when it was not, and post-cancellation GST rules will not engage.
- **Recommended fix:** Add a typed, permission- and step-up-gated deregistration surface that persists the effective cancellation date and validates outstanding returns. Route `create_f8_final` explicitly (or create it through that surface), return the actual field in settings reads/writes, reject unknown setting keys instead of silently succeeding, and add a browser/API create→declare→review→file E2E.
- **Severity:** Medium — complete final-return feature unavailability plus misleading success on a statutory setting.
- **Confidence:** **Verified at source and live for the no-op settings response.**

### LSG-M03 — Existing F8 rows can file without retained-asset declaration or required Box 1/Box 6 reconciliation

- **Location:** `return_service.py:351-549,1399-1418,2405-2543,2546-2822`; `tests/gst/test_retained_asset_schedule_p189.py:306-331`.
- **Description/evidence:** The checklist explicitly returns `never_blocks_filing: True`, and a test pins that behavior. `file_return` checks outstanding F5s but does not require `retained_asset_declaration`, an explicit no-assets declaration, a going-concern exception, or output-tax reconciliation. The checklist's Box 1/Box 6 item becomes done only after FILED/AMENDED, so it cannot be a pre-filing control. Current IRAS requires qualifying retained assets above S$10,000 and certain pre-cancellation supplies in Boxes 1 and 6 unless an exception applies.
- **Impact:** If an F8 exists through internal/service data, it can be marked locally FILED with incomplete deemed-supply output tax, creating false assurance. LSG-M02 currently prevents the normal external journey but does not make this filing boundary safe.
- **Recommended fix:** Require an explicit zero/exception declaration or a complete reconciled schedule before filing. Above S$10,000 without an exception, require appropriate Box 1/Box 6 amounts or an independently reviewed variance. Model/declare pre-cancellation supplies delivered/performed before cancellation but invoiced/paid later. Test S$10,000 vs S$10,000.01, no-input-tax, going-concern and cross-cancellation cases.
- **Severity:** Medium.
- **Confidence:** **Reasoned** from source/tests and current IRAS; no F8 runtime filing was executed.

### LSG-M04 — GST payment evidence is one-shot and unreconciled to liability or filing date

- **Location:** `return_service.py:2825-2934`; `serializers.py:1017-1049`; P216 register at lines 191-193.
- **Description/evidence:** `pay_return` checks FILED/AMENDED, positive amount, one-shot `paid_at IS NULL`, step-up and (since P216) not-future date. It never compares amount to Box 8/Box 18, supports no instalments/partial/overpayment/refund state, and has no controlled void/correction. There is no lower bound preventing a date before filing. P216 explicitly leaves partial/over-payment redesign registered.
- **Impact:** A nominal amount can become the sole settlement evidence against a much larger liability and read as paid. Impossible pre-filing settlement chronology and data-entry errors cannot be corrected faithfully. Bank/GIRO reconciliation cannot rely on these fields alone.
- **Recommended fix:** Prefer append-only payment allocations with settled/outstanding sums and PARTIALLY_PAID/PAID/OVERPAID states plus idempotency keys. At minimum require a variance reason for amounts different from expected liability, never label partial entries Paid, reject/refine pre-filing dates, model refunds separately, and provide an audited correction path.
- **Severity:** Medium.
- **Confidence:** **Reasoned** from the current contract; live payment was MFA-blocked before its domain gate.

### LSG-M05 — Global UEN uniqueness still permits squatting and an existence oracle

- **Location:** `core/serializers/organisation.py:25-42`; `core/services/organisation_service.py:66-97`.
- **Description/evidence:** Blank UEN normalisation to NULL is fixed, but `ensure_uen_available` performs a global check and returns an explicit duplicate-UEN error without proving entity control. A live duplicate request against the synthetic UEN returned 400 with `uen: An organisation with this UEN already exists.` Creation verifies the user's email, not UEN/GST ownership.
- **Impact:** A verified user can infer whether a legal entity is registered and reserve its UEN before legitimate onboarding. Soft-deactivating the synthetic org does not solve global reservation.
- **Recommended fix:** Introduce entity-claim verification and dispute handling before global exclusivity. Use neutral, rate-limited onboarding responses and audit suspicious claims without exposing tenant data.
- **Severity:** Medium.
- **Confidence:** **Verified at source and live.**

### LSG-M06 — IGDS approval remains an evidence-free self-declaration

- **Location:** `OrganisationSettingsSerializer` (`igds_approved`); `tests/core/test_igds_write_surface_p207.py`; current IRAS IGDS guidance.
- **Description/evidence:** The writable/monthly-forcing surface exists, but one boolean is sufficient—there is no approval reference, effective date, evidence attachment or attestation record. The P206 filing gate treats that boolean as the Comptroller-approval fact. Current IRAS requires application/approval and monthly filing.
- **Impact:** Mistaken or unauthorised self-assertion can open Boxes 18–21 and alter filing cadence. MFA step-up proves factor possession, not legal scheme approval.
- **Recommended fix:** Model approval reference, approved/effective dates, mandatory attestation and optional evidence attachment, all immutably audited. Display “declared by operator; not verified with IRAS” and apply independent review where enabled.
- **Severity:** Medium.
- **Confidence:** **Verified at source; Reasoned for resulting statutory risk.** Live mutation correctly stopped at MFA before this boolean could change.

### LSG-M07 — Maker-checker and immediate privileged MFA remain optional by default

- **Location:** `org_policy_service.py:162-179`; `mfa_service.py:904-1074`; `return_service.py:1454-1505`.
- **Description/evidence:** Four-eyes is true only for explicit `{'enabled': true}` and absent/corrupt data reads off. The synthetic org had no policy row. The 14-day factor-less privileged window remains. Strict policy is real, but not guaranteed; single-filer exceptions permit self-review/file.
- **Impact:** A single Owner can review/file under permitted bootstrap/default configuration. Strong controls exist but their presence is not their enforcement.
- **Recommended fix:** Default four-eyes on for multi-filer production organisations and display the single-filer exception at filing. Require Owner/Approver MFA at creation or use a short non-renewable setup window. Show active policy posture on the filing screen and test corrupt/missing policy data.
- **Severity:** Medium.
- **Confidence:** **Verified at source and live for default absence.**

### LSG-M08 — Manual-journal control guard blocks ordinary opening capital/equity entries

- **Location:** `journal_service.py:234-276`; seeded chart accounts.
- **Description/evidence:** Every MANUAL line on `is_system OR is_control` is refused, not just AR/AP/GST controls. Seeded equity accounts are system rows. A live balanced DR Synthetic Operating Bank / CR Share Capital request returned **400 `system_control_account`**, reproducing the side effect in the isolated org. GST/AR/AP control postings should remain prohibited.
- **Impact:** Routine opening balances and capital injections have no clear manual path, pushing users toward incorrect operating accounts or unsupported workarounds.
- **Recommended fix:** Narrow the guard to the actual subledger/GST control family, or provide a sanctioned opening-balance/capital-injection service with its own source type and audit controls. Add DR Bank/CR Share Capital success and DR Bank/CR GST Output refusal regressions.
- **Severity:** Medium.
- **Confidence:** **Verified at source and live.**

### LSG-M09 — Public development profile fixes MFA/AP envelope keys to repository-known values

- **Location:** `development.py:32-37`; `common/mfa_crypto.py`; Compose's development profile selection.
- **Description/evidence:** `MFA_ENCRYPTION_KEY` and `AP_ENCRYPTION_KEY` are fixed public development literals. They are distinct from the JWT key chain in LSG-C01. TOTP secrets are correctly Fernet-sealed, but the serving profile's envelope key is public.
- **Impact:** If the database or a backup is disclosed, sealed TOTP seeds and access-point credentials can be decrypted, enabling factor forgery or AP impersonation. This requires a second data-disclosure event; no such event was performed or established.
- **Recommended fix:** Use deployment-specific envelope keys from a secret manager. Rotate AP credentials and re-enrol/re-seal TOTP devices under non-public keys where database exposure cannot be excluded. Add effective-key boot assertions for every public serving profile.
- **Severity:** Medium — defence-in-depth key exposure with a database-disclosure prerequisite.
- **Confidence:** **Verified at source; Reasoned for impact.**

## Low

### LSG-L01 — Only 2 of 12 step-up scopes are actually scope-stamped

- **Location:** `mfa_service.py:941-1064`.
- **Description/evidence:** `STEP_UP_STAMPED_SCOPES = {'filing','role_grants'}`. The other ten scopes accept any fresh same-session window, including `mfa_deactivate`, `passkey_removal`, `org_deactivation` and `gst_payment`.
- **Impact:** A window opened for one ordinary purpose can satisfy another sensitive operation within five minutes. Documentation can overstate “scope-stamped” coverage.
- **Recommended fix:** Stamp every scope, at minimum disarm/removal/deactivation/payment, and pin a scope×session refusal matrix.
- **Severity:** Low.
- **Confidence:** **Verified at source.**

### LSG-L02 — MFA policy resolver trusts its argument and broad EXECUTE posture

- **Location:** `database_schema.sql:2742-2774,4743`; `org_policy_service.py:208-245`; `tests/security/test_mfa_policy_resolver_p207.py`.
- **Description/evidence:** `SECURITY DEFINER core.resolve_enforced_mfa_bindings(p_user_id)` filters on the supplied UUID, not `app.current_user_id`. The schema grants EXECUTE on all core functions to `ledgersg_app`; no function-specific PUBLIC revoke was found. The test uses matching user/GUC, not a mismatched argument.
- **Impact:** Given SQL execution as the app role (for example a separate injection), another user's narrow org/role bindings can be queried. This is defence in depth, not an established HTTP exploit.
- **Recommended fix:** Revoke PUBLIC EXECUTE, grant only the required role, bind the argument to a documented login/user GUC and add mismatched-argument/EXECUTE tests. Correct the comment's absolute “foreign returns nothing” claim.
- **Severity:** Low.
- **Confidence:** **Verified at source; Reasoned for prerequisite impact.**

### LSG-L03 — Operator-unlock audit is non-atomic and fail-open

- **Location:** `mfa_unlock_totp_device.py:142-176`.
- **Description/evidence:** The command updates the device, refreshes it, then calls `AuditEventLog.emit` without `critical=True` and without an encompassing `transaction.atomic()`. The default emit path can swallow audit failure. The command itself exists and is dry-run-by-default; earlier “no operator unlock” claims are outdated.
- **Impact:** A real unlock can commit without the required audit record, weakening recovery forensics.
- **Recommended fix:** Wrap reset+emit in one transaction and use the critical/fail-closed emit contract. Add an audit-writer-failure rollback test.
- **Severity:** Low.
- **Confidence:** **Verified at source.**

### LSG-L04 — Organisation create/update maps unrelated IntegrityError to UEN duplicate

- **Location:** `organisation_service.py:77-97,396-404`.
- **Description/evidence:** Both paths catch broad `IntegrityError` and unconditionally return the UEN-duplicate field error. The period-creation handler was narrowed, but this sibling remains.
- **Impact:** CHECK/FK/unrelated concurrent failures receive a misleading remedy and lose their actual category.
- **Recommended fix:** Handle only the named UEN unique SQLSTATE/constraint and re-raise/map all other integrity failures truthfully. Add a non-UEN constraint regression.
- **Severity:** Low.
- **Confidence:** **Verified at source.**

### LSG-L05 — Security notifications are wired but not user-effective on the public mirror

- **Location:** `security_notification_service.py`; `development.py:58`; mirror topology.
- **Description/evidence:** Lock/disable/recovery notices correctly ride the outbox with best-effort delivery, but development uses the console email backend and no Celery/Beat service runs in the mirror. Mailbox delivery was not observed.
- **Impact:** A real Owner on this host would not receive out-of-band lock/disable/recovery notices. Closing the code row does not close operational effectiveness.
- **Recommended fix:** Configure authenticated SMTP and a worker/drain in any shared deployment; monitor PENDING/failed outbox rows and run a mailbox sink E2E. Label the mirror row “implemented in code, console-only live.”
- **Severity:** Low for the demo; High if real users rely on this deployment.
- **Confidence:** **Verified at source/deployment; Unverifiable for live mailbox delivery.**

### LSG-L06 — Closure/documentation assurance still outruns the code and evidence

- **Location:** P216 verification/session claims; current README and status surfaces; prior reports.
- **Description/evidence:** P216 fixed the named status-count drift, repr leakage, IGDS presentation and future-date bound. It did not close F7, F8, payment reconciliation, deployment/key management, UEN/IGDS provenance, policy defaults or step-up coverage; its own forward register says so. “Every actionable row closed” is therefore false. Some prior reports also claimed manual-journal forgery or absent operator recovery incorrectly.
- **Impact:** Release decisions can be based on a closure badge rather than residual statutory/security risk. Contradictory audits make independent reconciliation necessary.
- **Recommended fix:** Replace absolute closure prose with a machine-generated finding register carrying owner, status, evidence, accepted-risk reason and expiry. Include source-only vs live-verified status and explicit deferred debt.
- **Severity:** Low.
- **Confidence:** **Verified.**

## Informational

- **LSG-I01 — Manual myTax boundary:** `FILED` means recorded as filed locally with an operator-supplied acknowledgement reference, not direct IRAS submission/acceptance. This is a disclosed design boundary, not a defect. Keep it prominent in filing receipts and reports.
- **LSG-I02 — MFA oracle/lockout tradeoff:** `mfa_required` follows a correct password and no-code probes charge the device counter. This is documented intentional throttling, not classified separately as a bypass. With a published shared password it becomes an operational griefing vector covered by LSG-H02.
- **LSG-I03 — Other regulatory/integration scope:** Late-payment penalty estimation is not modelled; Peppol validation is a local subset; full PDPA legal compliance, real AP certification, backup/restore, scale/failover and SMTP delivery were not established. No claims are made in those areas.
- **LSG-I04 — Verification limits:** Backend/container suite, real TOTP/WebAuthn ceremonies, F7/F8/payment filing, tenant isolation with two independent users, and authenticated browser reload remain outstanding. The safe isolated reproduction recipe is in §10.3.

---

## 4. MFA implementation assessment

| Control | Current assessment | Evidence / residual |
|---|---|---|
| Secret at rest | Implemented with a deployment-key caveat | Fernet envelope, previous-key decrypt-only rotation, fail-closed plaintext/missing-key behavior; public mirror key is LSG-M09 |
| Enrol/confirm/disable re-auth | Implemented | Shared lockout-aware password verifier; enrolment serialisation; fresh step-up on disarm |
| TOTP comparison | Implemented | RFC-6238 through pyotp; encoded-byte `hmac.compare_digest` avoids non-ASCII 500s |
| Anti-replay | Implemented at source | Conditional UPDATE requires a newer matched timestep; lost race returns invalid_totp |
| Recovery codes | Implemented at source | 128-bit, normalised, SHA-256 stored, conditional single-use consumption and remaining-count notice |
| Lock ladder/cap | Implemented at source | Atomic `Case()` on pre-update count; escalating windows; terminal cap; operator recovery exists |
| Operator recovery audit | Partial | Dry-run command exists; LSG-L03 non-atomic/fail-open audit |
| Session step-up | Partially scoped | `sid` + TTL; only filing/role_grants scope-stamped (LSG-L01) |
| Org policy under RLS | Original fail-open closed | SECURITY DEFINER resolver; caller-binding/EXECUTE assurance remains (LSG-L02) |
| Privileged defaults | Residual risk | 14-day window and optional four-eyes (LSG-M07) |
| WebAuthn | Strong source design, not ceremony-verified | Sealed per-kind challenges, 120s TTL, UV requirement, sign-count checks, malformed-input bounds |
| Notifications | Code wired, mirror console-only | LSG-L05 |
| Live sensitive gates | Verified | Filing, IGDS settings and deactivation each returned `mfa_step_up_required` without mutation |

**MFA conclusion:** The underlying mechanisms are materially robust, but key management, policy defaults, partial scope coverage and shared operations prevent a production-grade assurance claim. The initial login/status timing is not used as evidence of an MFA bypass.

---

## 5. GST return and regulatory assessment

### 5.1 Primary rules independently checked

- **F5/F8:** Boxes 6 and 7 use two decimal places; all other boxes omit cents. Negative values are allowed except Box 13. F8 must also account for qualifying retained assets and pre-cancellation supplies in Boxes 1 and 6.
- **F7:** Correct errors in F5/F7/F8 through F7 unless the administrative concession applies. Submit within 14 days of request or it is deleted. F7 supersedes the previous F5, F7 or F8.
- **F8:** File all outstanding returns; retained assets above S$10,000 in the defined class require output tax unless the going-concern/other exception applies. Supplies delivered/performed before cancellation but invoiced/paid later also belong in the final return.
- **IGDS:** Approved GST-registered businesses defer import GST to monthly returns; Boxes 18–21 are not generally available.

Primary references:

- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Correcting errors (GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
- IRAS, **Cancelling GST registration**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration>
- IRAS, **Import GST Deferment Scheme**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds)>

### 5.2 Controls that hold

| Control | Verdict | Evidence |
|---|---|---|
| Per-line half-up GST | Implemented and live-verified | Exact mixed F5 below; negative-rate typed refusal in source |
| Derived boxes | Implemented | Boxes 4/8/18/20 server-derived; client cannot set them |
| Negative Box 13 | Implemented | Narrow single non-negative box matches IRAS |
| Non-IGDS Box 19/21 | Implemented at source | Typed filing refusal; live path stopped earlier at MFA, so not live-reproven |
| F5/F8 overlap/frequency/period locks | Implemented at source | Service and DB controls present |
| Box 13 GL variance/BCRS | Implemented at source | Review gate and revenue/other-income deposit refusal |
| Filing precision | Implemented | Whole-dollar set includes 18/19/20; exact figures remain in `boxes` |
| Payment date/detail/future bound | Implemented at source | Declared local date and detail block; P216 future refusal |
| F7/F8 lifecycle | **Incomplete** | LSG-M01/M02/M03 |
| Payment reconciliation | **Incomplete** | LSG-M04 |
| Direct IRAS submission | Not implemented, disclosed | Manual myTax acknowledgement boundary |

### 5.3 Independent live arithmetic oracle

Synthetic books in the isolated org:

- Sales: SR S$1,000.55, ZR S$500.00, ES S$200.00.
- Purchases: claimable TX S$400.00; denied TX-E S$100.00 (excluded from Box 5/7).
- Per-line GST: `1000.55 × 9% = 90.0495` → half-up `90.05`; input `400 × 9% = 36.00`.

| Box | Independent result | Live result |
|---|---:|---:|
| 1 — Standard-rated supplies | 1,000.55 | 1,000.55 |
| 2 — Zero-rated supplies | 500.00 | 500.00 |
| 3 — Exempt supplies | 200.00 | 200.00 |
| 4 — Total supplies | 1,700.55 | 1,700.55 |
| 5 — Taxable purchases | 400.00 | 400.00 |
| 6 — Output tax | 90.05 | 90.05 |
| 7 — Input tax claimed | 36.00 | 36.00 |
| 8 — Net GST | 54.05 | 54.05 |
| 13 — Revenue | 1,700.55 | 1,700.55 |

The return remains REVIEWED because filing requires a fresh factor. This is an arithmetic verification, not evidence of an IRAS submission.

---

## 6. Live scenario E2E results

### 6.1 Identity, key and transport

| Scenario | Observed result | Verdict |
|---|---|---|
| HTTPS health, both routes | 200 healthy/connected, `build_sha=508d838c…` | Pass |
| Live SHA vs reviewed HEAD | Ancestor; no application diff | Pass |
| Own live access-token signature | Matches published runner default; not static dev literal | **Fail → LSG-C01** |
| HTTP API health / web login | Both 200, no redirect | **Fail → LSG-H01** |
| Unknown API route with JSON Accept | 404 HTML with DEBUG/localhost markers | **Fail → LSG-H01** |
| Django admin | 200; CSRF cookie lacks Secure | **Fail → LSG-H01** |
| CORS actual web origin | Exact origin + credentials | Pass |
| CORS attacker origin | No allow-origin header | Pass |
| Public/bogus-token health | Minimised body only | Pass |
| Unauthenticated `/auth/me/` | 401 JSON `not_authenticated` | Pass |

### 6.2 Authenticated isolated scenario

| Stage | Observed result | Verdict / limitation |
|---|---|---|
| Demo login | Initial 200; later identity reports TOTP enabled | Shared mutable state; not an MFA-bypass claim |
| Create isolated GST org | 201; only new org used | Pass |
| Duplicate UEN | 400 explicit existing-UEN message | **Reproduced → LSG-M05** |
| Default four-eyes | No policy row | **Confirmed → LSG-M07** |
| Mixed sale/purchase approval | 200; balanced books created | Pass |
| F5 compute | Exact independent oracle in §5.3 | Pass |
| Review | REVIEWED | Pass |
| Filing | 403 `mfa_step_up_required`; remains REVIEWED | Gate pass; filing not executed |
| Non-IGDS Box 19 override | Same MFA 403 before statutory gate | Source-only LSG control; not live-reproven |
| Future payment | Same MFA 403 before payment domain gate | P216 future rule not live-reproven |
| F7 request on unfiled source | 400 validation error | Correct source-state gate; succession not reached |
| Opening capital journal | 400 `system_control_account` | **Reproduced → LSG-M08** |
| IGDS settings | 403 step-up; no state change | Gate pass; evidence-free declaration not executed |
| Deregistration date PATCH | 200 “updated successfully”, `updated_fields=[]` | **Reproduced → LSG-M02** |
| Org deactivation | 403 step-up | Gate pass; cleanup remains outstanding |

No real filing reference, payment, TOTP code, recovery code or external IRAS call was used.

### 6.3 Hydrated Chromium journey

- At 375 px, the login form had labelled Email/Password, `method=post`, Sign In and passkey actions; viewport and scroll width were both 375. At 1280 px, both were 1280.
- After explicitly waiting for React hydration, a non-existent account submitted to the real API returned **401 `invalid_credentials`** and rendered “Invalid email or password. Please try again.” No cookies were set and no password appeared in the URL.
- `/dashboard/` redirected to `/login/?redirect=%2Fdashboard%2F`; no accounting data appeared.
- No page exceptions or HTTP 5xx responses were observed. Development HMR noise was not counted as an application defect.
- The first harness attempt timed out before a request and was discarded as harness timing, consistent with the need to wait for hydration.

---

## 7. Prior-report resolution and contradiction matrix

“Resolved” means the current source supports the named fix; it does not silently promote source inspection to live proof. Duplicate IDs across reports are retained by report number.

| Root cause / prior IDs | Current status | Evidence / qualification |
|---|---|---|
| Public development posture — R1 LSG-01; R2 H-01; R3/R5 R10-H1; R4 H-01; R6 R10-H1 | **Open, worse key context** | Reproduced live; LSG-H01 and LSG-C01 |
| Published Owner credential — R1 LSG-02; R2 H-02; R3/R5 R10-M1; R4 H-02; R6 R10-M1 | **Open, MFA-mitigated** | 134 tracked files excluding prior audits; LSG-H02 |
| Non-IGDS filing escape — R1 F-01; R2 R9-L3; R4 R8-M1 | **Resolved at source** | Typed refusal at `file_return`; live MFA gate prevented new filing proof |
| IGDS write surface — R1 F-02 | **Resolved with residual** | Writable/monthly force exists; evidence-free status is LSG-M06 |
| Blank-UEN collision — R1 F-03(a) | **Resolved** | Blank→NULL; no new collision tested, source inspected |
| UEN squat/oracle — R1 F-03(b,c); R2 M-02; R4 M-04; R6 L3 | **Open** | Live duplicate oracle; LSG-M05 |
| Box 13 variance/BCRS — R1 F-06 | **Resolved at source** | Review/account-class controls retained |
| Registration date/frequency visibility/transition — R1 F-07; R2 L-06; R4 R8-L2 | **Resolved at source** | 30-day bound, payload fields and live-return transition guard |
| Error-envelope inconsistency — R1 F-08; R2 R9-L1; R3/R5 R10-M1 | **Partial** | Typed domain errors work; public DEBUG routing errors remain HTML |
| Security notifications — R1 F-09 | **Partial operationally** | Outbox wiring exists; live console-only (LSG-L05) |
| Named status-count drift — R1 LSG-08; R2 L-04; R3/R5 R10-L3; R4 L-04; R6 R10-L6 | **Named rows resolved, closure drift remains** | P216 re-aimed status surfaces; LSG-L06 |
| Manual myTax/FILED boundary — multiple F-11/I rows | **Design boundary** | Local declaration/reference, no direct IRAS acceptance |
| Step-up ergonomics/TOTP reuse | **Unchanged design tradeoff** | Anti-replay requires a fresh timestep |
| Manual journal provenance/control accounts — R2 R9-M1 | **Original resolved; side effect open** | MANUAL-only + controls; live opening-capital overblock LSG-M08 |
| Four-eyes/practical MFA filing — R2 R9-M2; R1 LSG-06; R4 M-06 | **Partial** | Real policy/step-up, defaults/grace remain LSG-M07 |
| TOTP cap/operator unlock — R2 R9-L2; R3/R5 R10-I1 | **Resolved with new Low** | Command exists; audit atomicity LSG-L03 |
| Wrong F7 route in error text — R2 R9-L4 | **Resolved** | Canonical `request-f7/` present |
| Dead `/generate/` and passkey/org route documentation — R2 R9-L5; R3 R8-L1/L2 | **Resolved as route/doc issues** | Canonical maps inspected; guessed routes are not vulnerabilities |
| UEN/GST check-letter verification — R2 R9-L6 | **Design/format boundary** | Format-only disclosed; ownership is separately open |
| Decimal repr in operator messages — R2 R9-L7; R3/R5 R10-L2 | **Resolved** | P216 plain `{value!s}` rendering |
| Dashboard threshold naming — R2 R9-L8 | **Resolved at source** | `current_turnover` / `gst_threshold_limit` |
| Org-policy RLS fail-open — R4 R8-H3 | **Original High resolved; residual Low** | Resolver exists; argument/EXECUTE assurance LSG-L02 |
| Payment date ignored/detail omitted — R4 R8-M2/R8-L1 | **Resolved at source** | Declared local date and payment detail block |
| Future payment date — R6 R10-M3 (date half) | **Resolved at source** | P216 bound; live MFA prevented reproduction |
| Payment reconciliation/correction — R1 LSG-05; R2 M-01; R4 M-03; R6 R10-M3 | **Open** | Explicitly deferred; LSG-M04 |
| Period-creation blanket IntegrityError — R4 R8-M3 | **Resolved at source** | Unique/trigger/other failures differentiated |
| Organisation IntegrityError mapping — R1 LSG-07; R2 L-02; R4 L-01 | **Open** | LSG-L04 |
| F7 supersession/expiry — R4 M-01 | **Open** | P216 explicitly registers it; LSG-M01 |
| F8 retained-asset filing enforcement — R4 M-02 | **Open** | LSG-M03; additionally creation is unreachable (LSG-M02) |
| IGDS whole-dollar presentation — R4 L-05 | **Resolved** | Boxes 18/19/20 in whole-dollar set |
| Step-up scope coverage — R6 R10-L2 | **Open** | Two of twelve scopes; LSG-L01 |
| Resolver arbitrary target/test gap — R1 LSG-09; R4 L-02; R6 R10-L1 | **Open, defence in depth** | LSG-L02 |
| Operator-unlock audit — R4 L-03 | **Open** | LSG-L03 |
| Build provenance | **Resolved and re-verified** | Live ancestor with no app diff |
| Health `version` static literal concern | **Implementation improved** | `_api_version()` reads installed package metadata; live still reports product version 1.0.0, SHA carries build identity |
| Exact-origin CORS | **Resolved live** | Allowed vs attacker matrix passed |
| Health-detail containment | **Resolved live** | Public and bogus-token responses minimised |
| Split-host reload persistence | **Not independently re-verified** | Runbooks claim closure; this review had no durable authenticated browser session |
| Shared-mirror residue/default org | **Persists operationally** | Shared public account; new synthetic org disclosed |
| Refund dashboard visibility — R2 R9-I6 | **Not independently re-verified** | No authenticated refund fixture was created |
| Real WebAuthn ceremony | **Not executed** | Source review only |
| Full backend/container counts | **Unverifiable here** | Web 1,314 independently passed; backend 3,791/E2E 86 remain repo claims |
| Live JWT signing key | **New Critical, root cause corrected** | Runner default matched, static dev literal did not; LSG-C01 |
| F8 public creation/deregistration surface | **New Medium** | No route and live no-op setting; LSG-M02 |

### 7.1 Per-report conclusion

- **Report `_1`:** Correctly retains operational, UEN, IGDS, payment and policy residuals. Its named docs row improved. It did not identify the live signing key or F8 reachability.
- **Report `_2`:** Strong live CORS/MFA observations, but its “every code finding closed” conclusion is too broad; its carried manual-journal M-05 was not re-read and should not be repeated as an open forgery issue.
- **Reports `_3` and `_5`:** Substantially duplicate evidence and contain the erroneous “no operator unlock” statement. Their closure counts are not additive proof.
- **Report `_4`:** Correctly identifies the important F7/F8 and payment gaps. Current source confirms them; F8 is additionally unreachable externally. Its IGDS presentation tail was fixed by P216.
- **Report `_6`:** Correctly identifies payment, scope, resolver and opening-balance issues. Its operator-notifications and frequency conclusions require the qualifications above.

---

## 8. Executed verification ledger

| Check | Command/channel | Observed result |
|---|---|---|
| `npm ci --ignore-scripts` | Locked web install | 611 packages; install audit 0 |
| `npm run typecheck` | TypeScript | Exit 0 |
| `npm run lint` | ESLint | Exit 0 |
| `npm test -- --run` then JSON reporter | Vitest | **160 files, 1,314/1,314 passed, 0 failed/pending/todo** |
| `npm run build:server` | Next standalone build | Exit 0 |
| `npm audit --json` | Dependency audit | 0 vulnerabilities across 727 resolved dependencies |
| `pip-audit --no-deps --disable-pip` over backend runtime pins | PyPI advisory audit | 21 dependencies, 0 known vulnerabilities |
| Bandit over backend apps/common/config excluding tests | SAST | 1 High (intentional HIBP SHA-1), 4 Medium-low-confidence constant SQL/placeholder false positives, 20 Low; no new finding after triage |
| Live public API/transport | curl matrix | Results in §6.1 |
| Live synthetic API scenario | Stdlib HTTP harness | Results in §6.2; Q3 not filed |
| Real Chromium | Playwright | Results in §6.3 |
| `docker/run_z_sandbox_tests.sh` | Not run | No Docker daemon; Python/PG/Redis substrate absent |
| Backend pytest/Ruff/mypy/RLS/86 Playwright | Not run | Unverifiable here, not represented as pass or fail |

The first Python scanner install was blocked by PEP 668 and venv support was absent; an isolated temporary venv was then provisioned. The first dependency audit attempted installation under Python 3.11 and correctly failed on Django's 3.12 floor; the final audit used exact pinned requirements without installation.

---

## 9. Pre-mortem and residual risk

| Failure mode | Current treatment / remaining concern |
|---|---|
| Malicious/malformed input | Typed serializers and domain envelopes cover many paths; unknown settings keys still produce a false success (LSG-M02), and broad IntegrityError mapping remains (LSG-L04). Fuzz dates, UENs, UUIDs, box overrides and token claims. |
| Concurrent MFA attempts | Conditional anti-replay/recovery/lock updates are present. Multi-connection race tests remain necessary; no live race was executed. |
| Concurrent filing/payment | Row locks and one-shot conditional writes exist. F7 revision identity and payment allocation redesign must preserve history and idempotency. |
| Cross-tenant access | RLS is substantial. Resolver argument/EXECUTE needs negative tests; no independent two-user tenant test was possible. Never infer isolation from a single-owner session. |
| Public key/session compromise | Live key is public. Rotate before any further real use; old-key rejection and session revocation must be proven on an isolated stack. |
| Shared demo contamination | Published Owner/reseeded state is not an isolation boundary. This review left one disclosed synthetic org because MFA prevented cleanup. |
| Partial SMTP/AP failure | Durable outbox/best-effort patterns exist, but console-only mirror delivery and absent workers mean live alerts are not effective. Monitor drains and failures. |
| Empty/null/corrupt data | Blank UEN and unpaid null shapes are handled. Missing/corrupt policy defaults read off; unknown setting keys need explicit rejection. |
| Scale | SQL pagination/query budgets are documented but not rerun. Load-test large ledgers/F5 windows, exports and corpus reads. |
| Schema upgrades | SQL-first rungs need column/data verification on held volumes, not just 42/141 counts. Backup/restore was not executed. |
| Statutory misstatement | F7/F8/payment/IGDS residuals can create incomplete or misleading records. Preserve immutable declarations, lineage, variance reasons and human review. |
| Verification theatre | Test totals and closure prose are not evidence. Keep raw logs, live states, negative controls and accepted-risk expiries. |

---

## 10. Prioritised remediation and acceptance evidence

### 10.1 P0 — immediate containment (same day)

1. Gate/withdraw both public hostnames.
2. Replace the effective JWT key with a non-public secret; rotate it and revoke sessions. Assert the effective key at boot and prove every old/public candidate fails.
3. Assess MFA/AP envelope exposure; rotate/re-seal/re-enrol where database disclosure cannot be excluded.
4. Rotate/remove the published Owner password and move to production-like serving with HTTPS/HSTS/Secure cookies/SMTP.
5. Preserve incident-relevant logs and identify any real (non-synthetic) data that may have been placed on the tunnel.

**Acceptance evidence:** external access-gate proof; no development HTML; redacted key fingerprints distinct from all public candidates; old sessions rejected; no plaintext HTTP; production cookies; mailbox smoke; incident/rotation record.

### 10.2 P1 — statutory and accounting correctness

1. F7 supersession/expiry chain with F5→F7→F7 and F8→F7 tests.
2. Public deregistration/F8 creation plus mandatory retained-asset and cross-calculation gates.
3. Append-only GST settlements with partial/over/refund states and correction lifecycle.
4. Evidence-bearing IGDS approval and UEN entity-claim/dispute workflow.
5. Sanctioned opening-balance path without weakening GST/control-account guards.
6. Explicit production four-eyes/MFA defaults with bounded, non-renewable bootstrap.

**Acceptance evidence:** isolated real-world journeys with exact arithmetic, typed refusals, rollback, immutable lineage and independent review evidence.

### 10.3 P2 — defence in depth and assurance

1. Stamp all step-up scopes; close resolver caller/EXECUTE boundaries.
2. Make operator-unlock audit atomic; narrow IntegrityError mapping; reject unknown settings.
3. Configure SMTP/workers and test notification delivery/failure behavior.
4. Generate a residual register instead of absolute closure prose, with owner/status/evidence/expiry.
5. Re-run the full canonical matrix and independent browser/concurrency/scale/backup tests.

### 10.4 Required isolated re-run matrix

Use a fresh Docker mirror and disposable identities, not the public shared Owner:

1. Effective-key boot assertion and old-key token rejection.
2. Production headers/cookies and HTTP→HTTPS.
3. Two organisations with Owner/Reviewer/Viewer; cross-org read/write denial.
4. TOTP enrol→fresh login→same-timestep replay refusal→single-use recovery→lock ladder→operator unlock rollback.
5. Session/scope step-up matrix for all twelve scopes, including refresh lineage.
6. Mixed F5 with SR/ZR/ES, claimable/denied/zero-rated purchases, BCRS and credit notes.
7. Non-IGDS refusal with no FILED transition; IGDS evidence approval path.
8. Filed-period locks and F7 F5→F7→F7 plus F8→F7; day-14/day-15 behavior.
9. F8 at S$10,000 and S$10,000.01, no-input-tax and going-concern cases, plus cross-cancellation supplies.
10. Full/partial/under/over/refund payments, idempotent retries and controlled correction.
11. Four-eyes reviewer≠filer and past-grace factor-less privileged refusal.
12. Opening capital succeeds; GST control-account manual posting remains refused.
13. Browser login→dashboard→reload→logout, mobile/keyboard/reduced-motion/axe checks.
14. Mailbox sink notifications with no secrets and visible failure monitoring.
15. Canonical `bash docker/run_z_sandbox_tests.sh`, retaining complete logs and both-database census/column evidence.
16. Cleanup only reviewer-owned data; verify no foreign mutations or audit orphans.

---

## 11. Final determination

**NO-GO.** The public tunnel must not carry real credentials, customer data, statutory books or production filings. LSG-C01 requires immediate containment independent of any earlier acceptance of development/demo posture: the live JWT signing key is repository-known and was cryptographically confirmed against a real issued token.

For a restricted sandbox, proceed only after signing-key/shared-credential containment and access gating. Application pilot work should then close F7/F8/payment reconciliation before claiming complete GST lifecycle support. The strong F5 arithmetic and MFA mechanisms deserve preservation; they do not offset insecure key management, development exposure or incomplete amendment/final-return/settlement controls.

The defensible current assurance statement is: **substantial source-level accounting/MFA controls, an exact live mixed-F5 result and independently verified web/dependency checks exist, but production security and full F5/F7/F8/payment lifecycle assurance remain incomplete.**

---

## Appendix A — Decisive source locations

- `docker/run_z_sandbox_tests.sh` and `docker/docker-compose-z-dev-sandbox.yml`
- `apps/backend/config/settings/{base,development}.py`
- `apps/backend/apps/core/services/{auth_service,mfa_service,org_policy_service,organisation_service,webauthn_service,security_notification_service}.py`
- `apps/backend/apps/core/management/commands/mfa_unlock_totp_device.py`
- `apps/backend/apps/core/serializers/organisation.py`
- `apps/backend/apps/gst/services/{calculation_service,return_service}.py`
- `apps/backend/apps/gst/{serializers,views,urls}.py`
- `apps/backend/apps/journal/services/journal_service.py`
- `apps/backend/database_schema.sql`
- `docs/REMEDIATION_PLAN_2026-12-14_P216.md`
- `scripts/status_manifest.json`

## Appendix B — Report artifact and change control

This Markdown file is the authoritative deliverable. No application code, schema, package manifest, lockfile, test or existing audit report was modified. Temporary live-harness files and token-bearing evidence are excluded from the deliverable and were removed after the sanitized results were recorded. No real secrets, access tokens, TOTP seeds, recovery codes or cookie values are reproduced here.
