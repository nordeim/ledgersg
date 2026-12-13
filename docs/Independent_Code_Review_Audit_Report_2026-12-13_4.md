# LedgerSG — Independent Code Review, Regulatory Compliance, Remediation Validation & Live E2E Audit

| Field | Value |
|---|---|
| **Audit date** | 2026-12-13 (live testing completed 20:18 UTC) |
| **Target repository** | `https://github.com/nordeim/ledgersg.git` |
| **Cloned source revision** | `be96e51bdd578ff7b5b05fed12368d4852765455` (`main`) |
| **Deployed application revision** | `93038159e78493d4c7ff306af6a58ceef05b4083`, reported by public health |
| **Source/deployment comparison** | No files under `apps/` changed between those revisions; the 12 changed files are Docker/deployment documents and operations scripts, so application code is identical |
| **Public targets** | `https://ledgersg.jesspete.shop/` · `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/` |
| **Mode** | Mode C — audit/review plus remediation validation and isolated live API/browser scenarios. No application source was changed |
| **Prior reports revalidated** | `Independent_Code_Review_Audit_Report_2026-12-12_3.md`, `_4.md`, and `_5.md` |
| **Primary focus** | MFA/TOTP/WebAuthn, GST F5/F7/F8, IRAS alignment, RLS, error handling, concurrency, deployment posture |
| **Release recommendation** | **NO-GO for real credentials, customer data, statutory books, or production use of the public tunnel.** Two live deployment Highs remain; one further High is established by the RLS/auth code path. GST also has live-verified statutory-record and payment-evidence defects |

> This is an engineering review, not legal advice, an IRAS certification, a penetration-test report, or proof that every repository test passes. Confidence labels are **Verified** (executed/read and observed directly), **Reasoned** (inferred from traced source, not executed on that path), **Assumed** (a stated premise), and **Unverifiable** (not testable in this environment).

---

## 1. Executive summary

LedgerSG has a substantial service-layer accounting architecture, detailed SQL-first tenant controls, strong financial arithmetic, and an unusually large regression corpus. The P201–P205 changes close most findings in reports 3–5: the ordinary non-IGDS filing path is fixed, safe redirects and negative-rate validation are present, F5/F8 overlap checks span service and database layers, contact classification works, pagination links are relative, build provenance is exposed, split-host session persistence works, and the TOTP lifecycle is materially robust.

The current tree is not release-clear, however:

1. The public mirror still accepts the repository-published Owner credential and serves development behavior over plaintext HTTP with a non-`Secure` refresh cookie and Django DEBUG error pages.
2. The organisation-specific `require_mfa_for_roles` lookup is incompatible with the RLS context on non-org auth routes. Under the documented `ledgersg_app` role, its policy rows are invisible, so that enforcement tier can fail open.
3. A non-IGDS filer can still file IGDS-only Boxes 19 and 21 through the reviewed override path. Box 19 then deliberately repopulates Boxes 18/20 in the immutable receipt, contradicting both IRAS and the response's own `igds_section: not_applicable` marker.
4. GST payment recording ignores the required `payment_date` supplied by the operator and writes the server timestamp instead.
5. Period creation catches every `IntegrityError` as an idempotent duplicate. That can turn the new overlap trigger's `check_violation` into a silent `201 Created … 0 periods` response rather than an actionable refusal.

### 1.1 Current findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 0 | — |
| **High** | **3** | R8-H1 published Owner credential · R8-H2 public development/transport posture · R8-H3 org-policy MFA lookup invisible under RLS |
| **Medium** | **3** | R8-M1 non-IGDS IGDS-section overrides · R8-M2 supplied GST payment date ignored · R8-M3 blanket `IntegrityError` swallow |
| **Low** | **3** | R8-L1 payment evidence absent from detail response · R8-L2 filing-frequency transition remains uncontrolled · R8-L3 architecture-document drift |
| Informational | 4 | R8-I1 manual myTax boundary · R8-I2 mirror availability events · R8-I3 test-data residue · R8-I4 verification limits |

### 1.2 Highest-value positive results

- **Verified live:** the ordinary non-IGDS filing with Box 8 = S$90.00 kept Boxes 18/20 at zero. The default-path High from reports 4/5 is fixed.
- **Verified live:** independently calculated F5 Boxes 1, 2, 3, 4, 5, 6, 7, 8, and 13 matched exactly: **1000.55 / 500.00 / 200.00 / 1700.55 / 400.00 / 90.05 / 36.00 / 54.05 / 1700.55**.
- **Verified live:** TOTP enrollment, password-only challenge, fresh-code login, replay refusal, recovery-code fallback and single-use behavior, step-up requirement, scope-stamped step-up, deactivation, and clean single-factor restoration all worked.
- **Verified in Chromium:** login → dashboard → full reload → dashboard worked; login and dashboard axe scans returned no violations; logout worked; no unexpected JS or HTTP 5xx errors occurred.
- **Verified locally:** TypeScript, ESLint, standalone production build, 17 focused tests, and **1,312/1,312 web unit tests in 160 files** passed. `npm audit` reported zero vulnerabilities.

---

## 2. Scope, architecture, and method

### 2.1 Implementation understanding

- **Backend:** Django 6 / DRF, SimpleJWT, service-layer business rules, unmanaged models, `ATOMIC_REQUESTS`, typed domain exceptions, Redis/Celery support.
- **Data:** SQL-first PostgreSQL schema with seven domain schemas, `NUMERIC(19,4)`, FORCE RLS, transaction-local org/user GUCs, immutable journals/audit evidence, and statutory triggers. Current documentation describes 42 domain objects and 141 policies; that census was not independently queried in this audit.
- **Frontend:** Next.js 16 / React 19, in-memory access token, HttpOnly refresh cookie, JS-readable `session_hint`, TanStack Query, Radix primitives.
- **MFA:** TOTP with sealed secrets, single-use recovery codes, anti-replay counters, escalating lock ladder and real cap, session-lineage/scope-stamped step-up, and WebAuthn with sealed single-use challenges.
- **GST:** rate-history tax codes, per-line half-up arithmetic, tax-point-based F5 computation, F5/F7/F8 lifecycle, partial-exemption workings, F8 retained-asset schedules, declaration snapshots, and SQL/Python twins.
- **Public topology:** the four-service z-dev-sandbox mirror (PostgreSQL 17, Redis, Django development server, Next development server) behind a two-hostname Cloudflare Tunnel. This mirror has no Celery/Beat service and is explicitly documented as a development/demo stack.
- **Submission boundary:** the product prepares returns and records a filer-supplied acknowledgement; it does not submit to myTax/Corppass.

### 2.2 Review method and skills

The repository's `code-review-and-audit`, `security-and-hardening`, `frontend-ui-testing-journey`, and `z-sandbox-tests-execution` skills were applied using their native/manual fallback procedures: architecture and source tracing, OWASP/RLS analysis, regulatory-source comparison, independent arithmetic, API journeys, real Chromium journeys, accessibility scans, and a finding/verification ledger. The generic Python `audit_runner.py` orchestration was **not** represented as executed.

Reviewed material included the required architecture/developer/API/deployment documents, the three named prior reports in full, current remediation/changelog entries, Docker compose/runner/runbooks and start log 6, current MFA/GST/auth/RLS source, relevant tests, and current IRAS primary guidance. The very large historical documents were consulted by section and contract, not represented as a line-by-line audit of every historical note.

### 2.3 Environment boundaries

- The local backend runtime is Python 3.11 and PostgreSQL 15; the project requires Python ≥3.12 and documents PostgreSQL 17. Redis and Docker are unavailable. Consequently the backend pytest suite and the canonical Docker mirror matrix were **not run here**.
- The complete frontend dependency install, typecheck, lint, unit suite, production build, and dependency audit were run locally.
- Public write scenarios used a newly created synthetic organisation. No existing organisation's books were changed. The documented demo identity was used for authentication and a temporary TOTP lifecycle, then restored to `{enabled: false, pending: false}`.
- Filing references were explicitly synthetic (`AUDIT-SIMULATED-…`). **No IRAS submission or acknowledgement was obtained.** “FILED” below means the local application state only.

---

## 3. Findings (ordered by severity)

### R8-H1 — HIGH · Repository-published Owner credential remains live-valid

- **Location:** `docker/env_settings_explained.md:6-15`; `docker/run_z_sandbox_tests.sh:166-168,202-205`; public `/api/v1/auth/login/`.
- **Description:** The deterministic Owner bootstrap pair remains published and accepted by the public service.
- **Evidence:** A fresh login returned HTTP 200 and issued a working Owner session. The value is intentionally not repeated here. Source still seeds and uses the same documented default.
- **Impact:** Anyone with repository access can obtain an Owner session on a public accounting system. Any real data placed within its authorization scope would be exposed to modification and disclosure.
- **Recommended fix:** Disable or rotate the public Owner identity, revoke existing sessions, remove deterministic privileged credential seeding from public images, and place the entire demo behind Cloudflare Access until only synthetic data is present. Add a public-boot refusal for known/demo credentials.
- **Confidence:** **Verified** by live authentication and current source.

### R8-H2 — HIGH · Public development stack still exposes DEBUG and accepts insecure transport/cookies

- **Location:** `apps/backend/config/settings/development.py:24-36,45,64,124-170,231-242`; `apps/backend/apps/core/views/_refresh_cookie.py:56-80`; `docker/docker-compose-z-dev-sandbox.yml`; public web/API.
- **Description:** The tunnel serves the development profile and Next development server. Plain HTTP is accepted, the refresh cookie is not `Secure`, API CSP is report-only, and unknown API routes return Django technical 404 pages.
- **Evidence:**
  - `GET http://ledgersg-api.jesspete.shop/health/` returned **200**, not an HTTPS redirect or refusal.
  - `GET /api/v1/audit-route-does-not-exist/` returned **404 HTML** containing Django URLconf/DEBUG markers.
  - Chromium observed `refresh_token` with `httpOnly: true`, `secure: false`, `sameSite: Lax`.
  - Web login/register/reset HTML contains Turbopack markers; the web CSP includes development `unsafe-eval`/`unsafe-inline` behavior.
  - Development MFA and AP envelope keys are fixed literals in the development profile. This finding does **not** assert that the development Django `SECRET_KEY` signs live SimpleJWT tokens; base settings build that JWT dictionary before the development override. No token forgery was attempted.
- **Impact:** Route-map/internal disclosure, weak session transport, long development token lifetimes, and ineffective at-rest confidentiality for MFA/AP artifacts if their database or backups are obtained. Unsuitable for real credentials or statutory records.
- **Recommended fix:** Use production settings and a production Next standalone build; inject unique MFA/AP keys and rotate/reseal existing artifacts; enforce HTTPS/HSTS and `Secure` cookies; disable admin/debug routes at ingress; gate the tunnel until then.
- **Confidence:** **Verified** by live HTTP, HTML, browser cookie state, and source.

### R8-H3 — HIGH · Organisation-specific MFA policy lookup is RLS-invisible on auth routes

- **Location:**
  - `apps/backend/apps/core/services/org_policy_service.py:176-206` (`enforced_mfa_bindings`)
  - `apps/backend/common/middleware/tenant_context.py:136-147` (authenticated non-org context)
  - `apps/backend/apps/core/services/auth_service.py:305-314,494-505`
  - `apps/backend/database_schema.sql:113-120,3564-3603`
- **Description:** `gate_login_enrolment` and its refresh counterpart call `enforced_mfa_bindings`, which queries `core.organisation_setting` for every policy row. On `/api/v1/auth/…`, middleware sets only `app.current_user_id`; it does not set `app.current_org_id`. `core.current_org_id()` therefore returns NULL. The table's generic SELECT policy is `org_id = core.current_org_id()`, so under the documented `ledgersg_app` serving role the policy query returns no rows and `bindings` is empty.
- **Evidence:** The exact ORM query, middleware branch, helper function, and generated RLS policy were traced. `core.role` and `core.user_organisation` have membership-aware policies, so the separate global privileged-role check is not implicated in the same way; the defect is the organisation-policy table lookup. Existing P157 tests exercise the service under the test superuser and do not prove the app-role non-org HTTP path.
- **Impact:** A factor-less member of a role named only in `require_mfa_for_roles`, after the 14-day grace window, can be treated as having no enforcing bindings at login/refresh. This is a fail-open gap in a security control specifically intended for otherwise-unprivileged roles. Org-scoped `require_step_up` calls run with an org GUC and follow a different path.
- **Recommended fix:** Resolve policies through a narrowly scoped `SECURITY DEFINER` function that returns only the caller's accepted org/role bindings, or iterate authorised org contexts transaction-locally without exposing other tenants' settings. Add an app-role HTTP regression using a non-privileged listed role and an expired enrolment window for both login and refresh. Do not weaken the existing RLS policy.
- **Confidence:** **Reasoned** from a complete source/SQL path. A live reproduction was not attempted because creating a fresh verified, past-window, non-privileged identity requires mailbox or operator database access. No claim is made that the public demo account bypassed MFA.

### R8-M1 — MEDIUM · Reviewed overrides file IGDS-only boxes for non-IGDS organisations

- **Location:** `apps/backend/apps/gst/services/return_service.py:36-55,100-136,1544-1580,1611-1632`; `apps/backend/apps/gst/serializers.py:453-489`; `apps/backend/tests/gst/test_igds_file_seam_p201.py:140-165`.
- **Description:** Boxes 19 and 21 remain in the general override allow-list without an `igds_approved` check. When Box 19 is nonzero on a non-IGDS return, `file_return` deliberately restores Box 18 = Box 8 and Box 20 = 18 + 19 as a purported “MES escape hatch.” Box 21 also persists independently.
- **Evidence:** In the isolated live non-IGDS organisation:
  - Real Q3 computation produced Box 8 = **54.05**, with Boxes 18/20 = 0 and `igds_section: not_applicable`.
  - After review and filing with Box 19 = 9.00 and Box 21 = 100.00, the FILED record contained **Box 18 = 54.05, Box 19 = 9.00, Box 20 = 63.05, Box 21 = 100.00**, still with `igds_section: not_applicable` (return `a8d4a158-b9a4-4144-8c9a-9c99a3374d0b`).
  - The filing declaration carries those as-filed values; its recomputed SHA-256 matches, so the new hash correctly protects incorrect content rather than hiding it.
  - The ordinary Q2 filing (return `45a5a3b0-bc4a-4a26-a211-c538f0b0fce5`) with Box 8 = 90.00 and no IGDS overrides correctly retained Boxes 18/20 = 0.
- **Regulatory basis:** Current IRAS **Completing GST returns (F5/F8)** states that Boxes 18–21 are completed only by IGDS-approved businesses and are unavailable to most businesses. MES reporting uses Boxes 5 and 9, with suspended GST excluded from Box 7. The code's “MES-deferred import GST” rationale does not establish an IGDS-section exception.
- **Impact:** A reviewed filer can create an immutable, internally contradictory statutory receipt that directs transcription into fields the filer does not have. The default-path High is fixed; this is a narrower privileged-override residual and is therefore Medium.
- **Test/documentation issue:** `test_non_igds_box19_override_keeps_the_p99_capture` codifies the same behavior, while the P201 remediation plan/status narrative says this case meets a typed `igds_section_requires_approval` refusal. That refusal does not exist in the current service.
- **Recommended fix:** Reject nonzero Boxes 19 and 21 at compute/review/file whenever `igds_approved` is false, using the documented typed error. MES values belong in Boxes 5/9, not 19/21. Replace the test that blesses the leak with non-IGDS refusal tests, retain IGDS identity tests, and reconcile affected FILED rows via the F7 amendment trail rather than editing history.
- **Confidence:** **Verified** by live compute → review → file, source, test, and current IRAS guidance.

### R8-M2 — MEDIUM · GST payment recording discards the operator's payment date

- **Location:** `apps/backend/apps/gst/views.py:460-477`; `apps/backend/apps/gst/services/return_service.py:2690-2764`; `apps/backend/tests/gst/test_gst_payment_p149.py:65-81`.
- **Description:** The API requires `payment_date` and passes it into `pay_return`, but the service never uses that argument. It writes `paid_at = dj_tz.now()` instead.
- **Evidence:** A payment submitted with `payment_date: 2026-11-15` returned HTTP 200, but the return list recorded `paid_at: 2026-12-14T04:09:47.706091+08:00`. The existing happy-path test asserts only `paid_at is not None`, so it cannot catch this substitution.
- **Impact:** Settlement evidence can disagree with the bank/GIRO/myTax evidence date, undermining reconciliation and the reliability of the immutable payment trail.
- **Recommended fix:** Persist the supplied date in `paid_at` (with an explicit organisation-timezone convention), while keeping `updated_at = now()` as the write timestamp. Assert exact equality in service and route tests, including a date deliberately different from today.
- **Confidence:** **Verified** live and by source/test inspection.

### R8-M3 — MEDIUM · Period creation silently swallows overlap-trigger and other integrity failures

- **Location:** `apps/backend/apps/gst/services/return_service.py:860-880`; `apps/backend/database_schema.sql:7865-7912`.
- **Description:** The create savepoint catches every `IntegrityError` and executes `continue`, intended only for a concurrent exact-duplicate unique-key race. The same handler also covers the F5/F5 and F5/F8 overlap trigger, CHECK failures, and unrelated integrity errors. The API can consequently report `201` with “Created 0 return periods” instead of the actual statutory refusal.
- **Evidence:** The blanket catch is direct source. The P201 trigger raises `check_violation` for overlapping windows; it reaches the same handler. The comment even notes that an exact-window F8 collision lands in this catch, but the user receives no typed reason.
- **Impact:** Silent workflow failure and misleading success responses; the database prevents the bad row, but the operator cannot distinguish idempotence from an overlap or schema fault. It also weakens confidence in the new cross-type remediation.
- **Recommended fix:** Catch only PostgreSQL unique violation `23505` for the exact `(org_id, return_type, period_start, period_end)` key; re-raise `23514` and all other errors through the typed conflict/error mapping. Add service and HTTP tests for exact F8 collision, partial overlap, and a non-unique integrity failure.
- **Confidence:** **Reasoned** from complete source/SQL flow; no live F8 collision was created.

### R8-L1 — LOW · Payment amount/reference are not exposed in the return detail response

- **Location:** `apps/backend/apps/gst/serializers.py:345-377,534-545`.
- **Description:** `get_payment` exists but `payment` is absent from `GSTReturnDetailSerializer.Meta.fields`; `paid_at` is also absent there. The list exposes only `paid_at`.
- **Evidence:** After payment, detail response keys contained neither `payment` nor `paid_at`. The list did contain `paid_at`. Amount/reference were not retrievable through that detail envelope.
- **Impact:** Operators cannot verify the full settlement evidence through the same API used to inspect the filed return.
- **Recommended fix:** Add `payment` to the detail fields and test `paid_at`, amount, and reference on the pay response and subsequent GET.
- **Confidence:** **Verified** live and by source.

### R8-L2 — LOW · Filing-frequency transitions remain uncontrolled

- **Location:** `apps/backend/apps/core/views/organisations.py:397-464`; `apps/backend/apps/gst/services/return_service.py:644-694`.
- **Description:** Unknown/null frequencies are now refused at period creation, closing the old bypass. However, the settings PATCH can still change MONTHLY ↔ QUARTERLY while DRAFT/COMPUTED/REVIEWED periods exist, without an IRAS-approval attestation or calendar-transition workflow. MFA-enabled users need step-up, but factor-less users inside the grandfather window do not encounter a period-integrity check.
- **Impact:** Mixed calendars remain possible. Overlap checks prevent double declaration, so this is calendar governance rather than a proven misstatement.
- **Recommended fix:** Refuse frequency changes while live periods exist, or require a controlled effective-date transition with IRAS-approval evidence and migration of the calendar.
- **Confidence:** **Reasoned** from current source; not live-mutated in this audit.

### R8-L3 — LOW · Architecture-document status drift persists

- **Location:** `Project_Architecture_Document.md:3-16,560-584` and historical status sections in other large documents.
- **Description:** The PAD still opens at version 3.77.0/P144-era notes, while its metrics mix current counts with **Total Passing = 4,110**. Its own current components are 3,594 + 1,312 + 86 = **4,992**. AGENTS/CLAUDE now point to CHANGELOG + manifest, which is an improvement, but the PAD remains internally inconsistent.
- **Impact:** Agents can use stale architectural/status facts and misjudge what has actually been verified.
- **Recommended fix:** Apply the same current-status pointer and generated status block to PAD; avoid independently maintained totals. Label historical snapshots explicitly.
- **Confidence:** **Verified** by direct document comparison and arithmetic.

---

## 4. Prior-audit resolution matrix (reports 3, 4, and 5)

“Resolved” does not imply that every neighboring path is defect-free; residual items cross-reference the findings above.

| Prior ID | Current status | Evidence and qualification |
|---|---|---|
| **R3-N1 redirect backslash bypass** | **Resolved** | Shared `safeRedirect` rejects backslashes, requires same origin, and is used at all three login sites. Focused unit suite passes. |
| **R3-N2 negative GST rate silently zero** | **Resolved** | `calculate_line_gst` raises typed `gst_rate_negative` before the zero branch. |
| **R3-N3 document drift** | **Partial** | AGENTS/CLAUDE status pointers improved; PAD drift remains (R8-L3). |
| **R3-N4 range-pinned dependencies** | **Resolved** | `django-ratelimit==4.1.0`, `requests==2.34.2`. |
| **R3-N5 F5-over-FILED-F8 indirect guard** | **Resolved with error-reporting residual** | P201 service predicate and v1.2.58 trigger include FILED/AMENDED F8. Blanket catch remains R8-M3. |
| **R3-N6 live E2E unavailable** | **Superseded** | This round executed isolated API and real Chromium journeys. |
| **R4-N1 / R5-H1 IGDS file-seam leak** | **Default path resolved; override residual open** | Ordinary nonzero filing keeps 18/20 = 0 live. Box 19/21 override reproduces the inconsistency (R8-M1). |
| **R4-N2 / R5-L3 frequency conditional bypass** | **Resolved at input validation; governance residual** | Unknown/null frequency now typed-refused. Frequency transitions remain R8-L2. |
| **R4-N3 / R5-L4 type-blind duplicate skip** | **Resolved at pre-check; error-handling residual** | Exact-window pre-check now includes `return_type="F5"`. Blanket `IntegrityError` catch remains R8-M3. |
| **R4-N4 lock cap changes copy only** | **Resolved in source** | P202 makes the tenth TOTP lock effectively non-expiring and moves rung selection into the atomic UPDATE; recovery remains the exit. Deliberately not live-fired. |
| **R4-N5 email verification changes E2E logistics** | **Unchanged design, not a defect** | Verified-email login gate remains. Fresh unverified self-registration was not used as a shortcut in this audit. |
| **R5-H2 published Owner credential** | **OPEN** | Live HTTP 200 Owner session (R8-H1). |
| **R5-H3 development stack/plaintext/cookie** | **OPEN** | Live DEBUG HTML, plaintext 200, non-`Secure` cookie, Turbopack (R8-H2). |
| **R5-M1 canonical demo org HTML-404s** | **Resolved in current deployment** | Canonical `Ledger Demo Pte Ltd` org detail and returns list both returned 200 `application/json`; org `798f6281-b7cf-4377-b073-6cb22a7fb815`. |
| **R5-M2 authenticated JSON routes render DEBUG HTML** | **OPEN** | Unknown API route still returns technical HTML. Normal canonical org/returns routes return JSON. |
| **R5-L1 redirect guard** | **Resolved** | Same as R3-N1. |
| **R5-L2 negative GST rate** | **Resolved** | Same as R3-N2. |
| **R5-L3 frequency-null bypass** | **Resolved with residual** | Same as R4-N2/R8-L2. |
| **R5-L4 duplicate-window pre-check** | **Resolved with residual** | Same as R4-N3/R8-M3. |
| **R5-I1 `next` points to localhost** | **Resolved** | Live `next` was `/api/v1/8b715f29…/gst/returns/?limit=1&offset=1`, relative with no authority. |
| **R5-I2 shared-mirror cross-talk** | **Operational condition remains** | Other audit organisations are visible to the shared Owner. Use synthetic data only and namespace all probes. |
| **R5-I3 residue census** | **This round contained** | Both audit-created orgs were deactivated; FILED records remain by design (R8-I3). |
| **R5-I4 no deployed build provenance** | **Resolved** | Public health exposes `build_sha`; no `apps/` files differ between deployed and cloned revisions. |
| **R5-I5 TOTP ladder not live-fired** | **Still not fired, deliberately** | No account was locked. Replay, recovery, step-up, and teardown were live-tested instead. |
| **Report 7 contact `contact_type` issue (adjacent evidence)** | **Resolved** | Live CUSTOMER created `is_customer=true/is_supplier=false`; SUPPLIER created `is_customer=false/is_supplier=true`; purchase approval against the supplier succeeded. |

---

## 5. MFA implementation assessment

### 5.1 Controls verified in source

| Control | Assessment |
|---|---|
| Secret/challenge storage | TOTP secrets and WebAuthn challenges use the shared sealed envelope; recovery codes store SHA-256 only. Public development-key posture remains R8-H2. |
| Enrollment/removal | Password re-authentication precedes TOTP begin/confirm and passkey registration/removal; TOTP disable also requires step-up. |
| Anti-replay | Conditional counter update requires a strictly later TOTP timestep; WebAuthn challenge consumption is conditional and atomic with credential updates. |
| Brute-force handling | Five-strike counter, atomic escalation, 15m/60m/24h ladder, and a real tenth-lock cap for TOTP. Passkey retains a bounded wait because passkey-only accounts have no recovery-code escape. |
| Step-up | Five-minute window bound to session lineage. `filing` and `role_grants` require their own scope stamp; ordinary scopes share any fresh window. |
| Passwordless/WebAuthn | State-blind synthesized options for non-holders; account-state gates enforced after proof; RP/origin verified by the maintained library; malformed data and size limits handled; zero-counter platform passkeys supported. |
| Privileged roles | Seven privileged capability classes are considered separately from org-specific policy. R8-H3 is limited to the org-policy lookup, not a blanket claim that all privileged checks fail. |
| Refresh/session lifecycle | Rotation/blacklist, forced-reset and verified-email rechecks, and session-lineage preservation are present. Browser refresh body omits refresh unless the explicit API-client header is sent. |

### 5.2 Executed TOTP journey

1. Password-backed enrollment returned a base32 secret.
2. Password + current-code confirmation returned eight 32-hex recovery codes.
3. Password-only login returned `401 mfa_required`.
4. Fresh TOTP login returned 200.
5. Replaying that code returned `401 invalid_totp`.
6. Uppercase recovery-code login returned 200; replaying it returned `401 invalid_totp`.
7. Disable without a fresh window returned `403 mfa_step_up_required`.
8. `POST /auth/mfa/step-up/` with `scope: filing` returned 200 and an expiry.
9. Disable returned 200; status became `{enabled: false, pending: false}`; plain password login returned 200.

No lockout was intentionally triggered, no real-device WebAuthn ceremony was performed, and no claim is made about hardware clone detection, passkey synchronization, key rotation, or accessibility of a real authenticator ceremony. Passwordless begin did return the same option shape and one allow-credential for unknown and known non-holder emails, with `rpId = ledgersg.jesspete.shop`.

---

## 6. GST and regulatory implementation assessment

### 6.1 Independently executed transaction-backed scenario

The isolated organisation used Q3-2026 transactions:

| Item | Net (SGD) | GST treatment |
|---|---:|---|
| Standard-rated sale | 1,000.00 | 90.00 output tax |
| Standard-rated sale | 100.05 | 9.0045 → 9.00 half-up |
| Standard-rated sale | 0.50 | 0.045 → 0.05 half-up |
| Zero-rated sale | 500.00 | 0 |
| Exempt sale | 200.00 | 0 |
| Sales credit note | −100.00 | −9.00 |
| Claimable purchase (TX) | 400.00 | 36.00 input tax |
| Denied-input purchase (TX-E) | 100.00 | excluded from Box 5 and Box 7 |

| Box | Independently expected | Computed live | Result |
|---|---:|---:|---|
| 1 — standard-rated supplies | 1,000.55 | 1,000.55 | Match |
| 2 — zero-rated supplies | 500.00 | 500.00 | Match |
| 3 — exempt supplies | 200.00 | 200.00 | Match |
| 4 — total supplies | 1,700.55 | 1,700.55 | Match |
| 5 — taxable purchases | 400.00 | 400.00 | Match |
| 6 — output tax | 90.05 | 90.05 | Match |
| 7 — input tax claimable | 36.00 | 36.00 | Match |
| 8 — net GST | 54.05 | 54.05 | Match |
| 13 — revenue | 1,700.55 | 1,700.55 | Match |

The same compute returned non-IGDS Boxes 18/20 = 0. This validates per-line cent rounding, credit-note sign handling, tax-code mapping, denied-input exclusion, GL-based revenue, and the default IGDS gate for this fixture. It is not a general proof for all rate regimes or edge cases.

### 6.2 Regulatory control summary

| Area | Current assessment |
|---|---|
| F5 value/tax presentation | Boxes 6/7 retain cents; other filing amounts are presented in whole dollars. Box 4 is the sum of truncated Boxes 1–3, matching the form derivation approach. |
| Negative values | Only Box 13 is hard non-negative, consistent with current IRAS guidance. |
| Period pattern and overlap | Org-frequency binding, closed-interval overlap checks, org-row serialization, and a cross-type DB trigger are present. R8-M3 affects truthful error reporting, not the trigger's ability to block a row. |
| Filing lifecycle | FILED immutability, review for overrides/fallback rows, filing reference, stale-computation detection, SOD when multiple filers exist, period locks, and declaration hash are present. |
| IGDS | Default compute/file path fixed; override path remains R8-M1. |
| F7 | Requests are limited to FILED/AMENDED sources and receive a 14-day request expiry, consistent with current IRAS. Proposal figures are assistance, not auto-applied corrections. |
| F8 | FILED/AMENDED F5-bounded segment, outstanding-return refusal, calendar-month due date, conjunct retained-asset class, going-concern declaration, and review invalidation are present. Full F8 journeys were not run here. |
| Partial exemption | Standard-method workings, Regulation 35/33 branches, incidental declarations, De Minimis disclosure, and longer-period proposal exist. No independent partial-exemption fixture was run in this round. |
| Submission | Manual transcription + filer-supplied acknowledgement only. Product wording must continue to say preparation/recorded-as-filed, not direct statutory submission. |
| Primary-source discrepancies | R8-M1 is directly contrary to the IGDS-only section rule; R8-M2 is an evidence-integrity defect rather than an IRAS formula error. |

### 6.3 Current IRAS primary references

- **Completing GST returns (F5/F8):** `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
- **Correcting errors (GST F7):** `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`
- **Cancelling GST registration:** `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration`
- **Major Exporter Scheme:** `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/major-exporter-scheme-(mes)`

---

## 7. Live browser and API verification ledger

### 7.1 Public/API checks

| Check | Observed result |
|---|---|
| Root and versioned health | 200, database connected, `build_sha=93038159e…`; reduced body with no detail blocks |
| CORS attacker origin | No `Access-Control-Allow-Origin` |
| CORS actual web origin | Exact origin + credentials true |
| Browser login token split | Body keys `{access, access_expires}` only |
| Explicit API-client split | Body keys `{access, refresh, access_expires}` |
| Passwordless begin | State-blind shape and correct RP ID |
| Auth forms | Login/register/reset all render `method="post"` |
| Contact role mapping | CUSTOMER/SUPPLIER persisted correctly |
| Document approval | Sales invoice, credit note, and supplier purchase all reached APPROVED |
| Ordinary non-IGDS filing | Box 8 = 90.00; Boxes 18/20 = 0 |
| Declaration hash | Recomputed SHA-256 over both as-filed boxes and computed snapshot matched |
| Pagination | Relative `next`, no localhost authority |
| Canonical demo org | Detail and returns list both 200 JSON |
| Cleanup | Both audit orgs returned 204 on deactivation |

### 7.2 Real Chromium journey

| Check | Result |
|---|---|
| `/login/` reachable | 200 |
| Login axe scan (WCAG 2 A/AA, 2.1 A/AA, 2.2 AA tags) | 0 violations |
| Credential login | Reached `/dashboard/` |
| Refresh cookie | `HttpOnly=true`, `Secure=false` (R8-H2) |
| Split-host session hint | Parent-domain scoped (`.jesspete.shop`) |
| Dashboard axe scan | 0 violations |
| Full reload | Stayed on `/dashboard/`; prior split-host reload issue remains closed |
| Runtime/network health before logout | No unexpected JS errors or HTTP 5xx |
| Logout | Returned to `/login/?redirect=%2Fdashboard%2F` |

These are spot checks, not a complete WCAG 2.2 AA certification or cross-browser/device matrix.

### 7.3 Local executable gates

| Gate | Result |
|---|---|
| `npm ci --ignore-scripts` | 611 packages installed; no vulnerabilities reported |
| `npm run typecheck` | Pass, no output/errors |
| `npm run lint` | Pass, no output/errors |
| Focused safe-redirect + TOTP tests | **17/17 passed** |
| `npm test` | **160 files, 1,312/1,312 passed** |
| `npm run build:server` | Next.js 16.4.6 standalone production build passed |
| `npm audit --json` | 0 info/low/moderate/high/critical |
| Harness `py_compile`, runner `bash -n`, `git diff --check` | Pass |
| Backend pytest / Ruff / mypy | **Not run**: incompatible local Python/PostgreSQL, no Redis/Docker |
| Canonical `docker/run_z_sandbox_tests.sh` | **Not run**: no Docker daemon. Repository/start-log claims of 3,594 backend and 86 E2E are not independently certified here |

---

## 8. Operational notes, cleanup, and limitations

### R8-I1 — Manual myTax boundary

No myTax/Corppass submission was attempted. Every filing reference in this audit was synthetic. The local `FILED` status must not be interpreted as evidence of an IRAS filing. A Singapore GST practitioner should validate scheme elections, manual boxes, partial-exemption outcomes, and production operating procedures before reliance.

### R8-I2 — Tunnel availability events

The first scripted attempt encountered retryable Cloudflare 1033 responses and a later 502; no application writes occurred during that attempt. After recovery, the complete API and browser scenarios ran successfully. These are availability events, not counted as application regressions and not used to infer root cause. No load, failover, or sustained-availability test was performed.

### R8-I3 — Test-data and cleanup ledger

- Partial fixture org `10b0deca-2e1b-4f5e-8e97-407a6951e329`: deactivated (204) after the harness's ZR/ES selector mistake; no documents/returns were created there.
- Main org `8b715f29-edb2-4825-8a99-99c145215b44` (UEN `919682076X`): created two contacts, three approved documents, and two quarterly returns, then deactivated (204).
- FILED Q2 return `45a5a3b0-bc4a-4a26-a211-c538f0b0fce5`: ordinary non-IGDS control plus one synthetic payment record.
- FILED Q3 return `a8d4a158-b9a4-4144-8c9a-9c99a3374d0b`: transaction-backed IGDS override reproduction.
- Filed/payment records remain inside the deactivated org because deletion is a soft deactivate and statutory history is not hard-deleted through the API. An operator may include them in the normal probe-org GC process.
- Demo TOTP was enabled temporarily and then disabled; final status was clean and plain login worked. No lockout was triggered and no pre-existing org's documents were changed.

### R8-I4 — Verification limits

- R8-H3 and R8-M3 are complete source/SQL traces but were not reproduced live; their confidence is **Reasoned**, not **Verified** behavior.
- No full backend suite, canonical Docker matrix, real-device passkey ceremony, TOTP lockout/cap cycle, concurrent filing race, F8 finalization journey, PDPA legal assessment, Peppol certification, backup/restore drill, or IRAS submission was performed.
- The shared public mirror contains other auditors' organisations. This audit did not mutate them; dashboard content is not treated as evidence of their correctness.
- Findings are scoped to the reviewed paths, not a claim that no other defects exist.

---

## 9. Prioritized remediation plan

### P0 — Contain public exposure and close the MFA policy gap

1. Rotate/disable the published Owner credential and revoke sessions; gate the tunnel with Cloudflare Access until only synthetic data is present.
2. Move to production Django/Next settings, unique MFA/AP keys with rotation/reseal, enforced HTTPS/HSTS, secure cookies, and no debug surfaces.
3. Repair org-policy binding lookup under the app role without weakening RLS; add non-org login/refresh tests using a listed non-privileged role after its grace window.

### P1 — Statutory correctness and evidence integrity

4. Refuse Boxes 19/21 for non-IGDS organisations at compute/review/file. Replace the test that blesses the MES escape with refusal tests and reconcile affected FILED rows through F7.
5. Persist the supplied payment date; expose full payment evidence in return detail; add exact-date and readback regression tests.
6. Narrow period-creation `IntegrityError` handling to the exact unique-key race and surface overlap/check failures as typed errors.

### P2 — Governance and assurance

7. Add controlled filing-frequency transitions and current-calendar migration/attestation.
8. Generate PAD status from the manifest and mark historical snapshots clearly.
9. Re-run the full canonical backend/web/E2E matrix in the production-like app-role topology, then add the missing app-role auth-policy test, non-IGDS override refusal test, payment-date test, overlap-error propagation test, F8 journey, real passkey ceremony, and concurrency tests.

---

## 10. Final conclusion

The remediation program is real and measurable: most findings from reports 3–5 are closed, including the original default-path IGDS leak, and the live TOTP/browser experiences are substantially stronger than in the earlier rounds. Nevertheless, the current public deployment remains demonstrably unsafe for real use, the org-policy MFA tier has an app-role fail-open path, and live tests found new statutory-record and payment-evidence defects. The release gate should remain closed until R8-H1–H3 and R8-M1–M3 are remediated and re-verified on the deployed application revision.
