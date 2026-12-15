# LedgerSG — Independent Code Review, Schema Regression, MFA/GST Compliance and Live E2E Audit

| Field | Value |
|---|---|
| Report date | 2026-12-15 |
| Mode | Mode C — audit/review and remediation validation; no application source, schema, test, manifest or lockfile changed |
| Repository | `https://github.com/nordeim/ledgersg.git` |
| Reviewed `main` | `8005922ac3bd214fd73c9937b363c9e8269c8755` |
| Live build reported by API | `bb420eb8aee6cef35a186f6f03d4494799d83a01` |
| Source/deployment relationship | Live SHA is an ancestor of reviewed HEAD; `git diff bb420eb8..HEAD -- apps` is empty, so later commits are documentation/deployment-only |
| Schema reviewed | `apps/backend/database_schema.sql`, v1.2.67 plus the P222 file-internal audit-vocabulary repairs |
| Live targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-15_{1,2,3,4}.md` |
| Primary focus | Recent schema changes; MFA/TOTP/WebAuthn/session policy; GST F5/F7/F8/payment/IGDS; regulatory alignment; real browser/API journeys |
| Release verdict | **NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel. Immediate signing-key rotation and access containment remain necessary.** |

> This is an engineering review, not legal advice, an IRAS certification, a penetration test, or proof that every repository test passes. Confidence labels are **Verified** (executed or directly observed in this review), **Reasoned** (logical conclusion from traced source/contracts), **Assumed** (a stated premise), and **Unverifiable** (not established in this environment). No secret value, access token, TOTP seed, recovery code or cookie value is reproduced.

---

## 0. Executive decision

LedgerSG has substantial accounting and authentication engineering. The live mixed-book F5 matched an independent decimal oracle in all nine checked boxes; credit-note-corrected AR/AP summary figures were correct; the opening-capital journal succeeded; non-IGDS overrides, re-filing and back-posting were refused; cross-organisation reads failed closed; declaration and withdrawal audit rows were visible; and a real Chromium login → dashboard → reload → Reports → logout journey completed without page or 5xx errors.

P217–P222 also resolved many prior code findings: document-summary arithmetic, opening-equity over-blocking, credit-note originals, constraint-specific error mapping, writable deregistration date, all twelve step-up scopes, atomic operator unlock, resolver argument/EXECUTE hygiene, and the audit-action missing-comma class.

The release position remains **NO-GO**, and the repository must not be described as having every actionable row closed:

1. **The live JWT signing key is still repository-published.** A token issued to this reviewer verified offline against the public runner fallback. No token was forged or submitted.
2. **The public mirror remains a development deployment over plaintext HTTP**, with DEBUG HTML, public Django admin, Next development artifacts, non-Secure cookies and a valid shared Owner password. That account currently has MFA disabled.
3. **Successive F7 correction is reproducibly broken.** After filing a first F7, requesting another returned HTTP 201 with the same already-FILED row. The source also lacks filing-time 14-day expiry enforcement and hard-codes F5 lineage.
4. **F8 remains externally unreachable and its filing boundary does not enforce retained-asset evidence or Box 1/Box 6 reconciliation.** The P217 deregistration-date no-op is fixed, but that does not create an F8 journey.
5. **GST settlement remains one-shot and unreconciled.** S$0.01 was accepted against a S$45.05 liability, after which the S$45.04 remainder was refused.
6. **P221 introduced a live IGDS evidence bypass.** Evidence-only PATCHes persisted a future approval date and then a NULL approval date while approval remained active. The new database CHECK does not require the date either.
7. **P221 also introduced a schema audit-integrity gap.** The `core.organisation` special case in `audit.append_event` assigns the caller-provided UUID without proving that the organisation row exists, contrary to the writer's live-subject invariant.

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG8-C01 |
| High | 2 | LSG8-H01, LSG8-H02 |
| Medium | 9 | LSG8-M01 through LSG8-M09 |
| Low | 4 | LSG8-L01 through LSG8-L04 |
| Informational | 3 | LSG8-I01 through LSG8-I03 |
| **Total** | **19** | Deduplicated by root cause |

### 0.2 Immediate actions

1. Gate or withdraw both public hostnames; preserve relevant logs.
2. Replace the effective JWT signing key with non-public high-entropy secret material, revoke sessions/refresh tokens, and prove every published candidate is rejected on an isolated stack.
3. Rotate/remove the published Owner credential and stop reseeding it onto a public host. Use disposable reviewer identities/organisations or a read-only demo role.
4. Serve production Django and standalone Next with HTTPS-only ingress, HSTS, Secure cookies, no public admin/DEBUG pages and real SMTP/workers.
5. Add the P221/P222 follow-up regressions in §4 before the next schema wave: evidence-only IGDS writes and nonexistent-organisation audit anchors.
6. Keep F7, F8 and payment lifecycle work open until the live scenarios in §7 pass with faithful historical records.

---

## 1. Scope, method and verification ledger

### 1.1 Review sequence

1. Cloned the repository and pinned reviewed and deployed revisions.
2. Reviewed the current architecture, schema, MFA/GST, API and deployment contracts, the requested Docker runner/runbooks, and the repository skills catalog.
3. Applied `code-review-and-audit` for severity/evidence structure and `webapp-testing-journey` for plan → execute → inspect → evidence browser validation. The generic orchestration scripts were not represented as executed.
4. Reconciled the four prior reports by root cause rather than adding duplicate IDs.
5. Traced recent commits P217–P222 and the full decisive schema/MFA/GST paths.
6. Ran independent static schema checks, available local web/dependency gates, a bounded synthetic API scenario and a hydrated Chromium journey.
7. Checked the decisive rules against current primary IRAS pages.
8. Ran a pre-mortem for malformed input, concurrency, scale, partial failures, empty data and shared-demo contamination.

### 1.2 Evidence actually obtained

| Check | Result | Confidence |
|---|---|---|
| Fresh clone and revision identity | HEAD `8005922a`; live `bb420eb8`; ancestor with no application diff | Verified |
| Required document review | Current heads plus architecture, schema, MFA/GST, security, deployment, API and Docker execution sections; complete runner/env/refresh-summary review | Verified as section-based review |
| Four prior audits | Findings, live claims and reconciliation matrices read and deduplicated | Verified |
| Recent schema history | P220 resolver rung, P221 IGDS rung, P222 seven vocabulary repairs and their regression tests inspected | Verified |
| Independent schema scan | Seven vocabulary blocks, no adjacent-literal defects, 39 distinct final actions, required words present | Verified |
| Live health | Both health routes healthy, DB connected, version 1.0.0, build `bb420eb8` | Verified |
| Live API scenario | 81 logged request/result rows; no HTTP 5xx; one isolated synthetic organisation per run | Verified |
| Independent F5 oracle | Nine of nine checked boxes matched exactly | Verified |
| Browser journey | Real Chromium, mobile and desktop, login/reload/Reports/logout, axe and storage checks | Verified |
| Local web gates | TypeScript 0, ESLint 0, 160 files / 1,314 tests passed, standalone production build passed | Verified |
| JavaScript dependency audit | `npm audit` exit 0; 727 dependencies, 0 known vulnerabilities | Verified |
| Source hygiene | `bash -n docker/run_z_sandbox_tests.sh` and `git diff --check` passed | Verified |
| Primary regulatory guidance | Current IRAS F5/F8, F7, cancellation and IGDS pages fetched/read | Verified |

The large historical documents (`AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md` and `API_CLI_Usage_Guide.md`) contain extensive sprint narrative. They were reviewed through current heads and decisive architecture/security/GST/deployment/API sections, not claimed as a line-by-line reading of every historical paragraph. Current source and fresh execution take precedence over closure prose.

### 1.3 Material limitations

- **No canonical backend/container matrix.** This environment has Python 3.11, no Docker daemon, no PostgreSQL client/server and no Redis. `pytest`, Ruff, mypy, RLS smoke, the 86-test repository Playwright suite and `docker/run_z_sandbox_tests.sh` were not run. Their repository-reported results are not relabelled as this review's results.
- **No independent fresh-schema load or live SQL census.** The static file was scanned and live audit writes were observed, but this review did not query `pg_get_constraintdef`, the 42/141 object/policy census, column presence or SECURITY DEFINER privileges directly. P222's fresh-load matrix remains repository/runbook evidence.
- **No MFA mutation ceremonies.** The shared Owner was not enrolled, disabled, locked or recovery-code tested. No TOTP code, WebAuthn authenticator or password reset was used. Those controls are graded at source except where a live gate is explicitly stated.
- **No external statutory or financial side effects.** Local F5/F7 records used clearly synthetic filing references. No myTax/IRAS submission, real GST payment, Peppol transmission or external email was performed.
- **No destructive or exploit testing.** No forged token, `alg=none` token, cross-user token, brute-force run, lockout probe or direct SQL call was submitted. Offline verification of this reviewer's own token signature is not an authentication bypass.
- **Scale, backup/restore, failover, concurrency races, full PDPA and AP certification were not established.** No load test, database restore, multi-connection MFA race, real mailbox or access-point ceremony was run.
- **Browser accessibility is scoped.** Axe reported no violations on the tested login and dashboard views; that is not a WCAG certification of every route or dialog.

### 1.4 Live-test containment and residue

The existing `Ledger Demo Pte Ltd` books and settings were read only. Authentication necessarily created normal login/logout audit activity. No existing organisation's documents, returns, policies or settings were changed.

Four synthetic organisations were created during iterative harness correction and **all four were deactivated with HTTP 204**:

| Organisation ID | Furthest state reached | Cleanup |
|---|---|---|
| `f00102a4-8d81-4121-ade6-05d9b59fedf0` | IGDS scenarios and contacts | Deactivated |
| `c2565c1c-d653-4b70-8eb9-17029676b46e` | IGDS, six approved documents and summary | Deactivated before F5 creation |
| `a9d42d64-6ea1-4176-9bf2-986fac1662c9` | Above plus opening journal and a computed, unfiled Q3 F5 | Deactivated |
| `06aa8e99-77e1-4619-b75e-afe2d5157117` | Full scenario including local F5/F7 filing and S$0.01 payment evidence | Deactivated |

These are soft deletions, not physical erasure; synthetic records and reserved UENs remain in the audit trail/database. An operator can hard-clean them under the project's retention/GC procedure if appropriate. The first Cloudflare attempt was rejected with error 1010 before application mutation and created nothing. The API and browser sessions were logged out, and temporary credential files were removed.

---

## 2. Architecture and trust boundaries

- **Web:** Next.js 16/React 19 App Router, TanStack Query and Radix primitives. Access tokens live in module memory; the refresh token is an HttpOnly cookie and a JS-readable `session_hint` drives refresh discovery. The live host serves Next development output, although the standalone production build passes locally.
- **API:** Django 6/DRF with SimpleJWT HS256, service-layer domain rules, typed error envelopes, Redis/Celery support and request-scoped transactions. Safe methods are intended to run read-only.
- **Data:** SQL-first PostgreSQL schema v1.2.67 with unmanaged ORM mirrors, seven domain schemas, exact decimal money, transaction-local org/user GUCs, FORCE RLS, immutable journals/audit records and statutory triggers. The documented 42-object/141-policy census was not independently queried here.
- **MFA:** TOTP with Fernet-sealed secrets, hashed single-use recovery codes, device lock ladder, WebAuthn credentials, session-lineage (`sid`) and scope-bound step-up, plus organisation/role enforcement policy.
- **GST:** Twenty-one-box F5 model, historical tax rates, reverse charge/apportionment, F7 assistance, F8 schedule/declarations and local filing/payment evidence. `FILED` is a local record of a manual myTax declaration, not IRAS acceptance.
- **Deployment:** Four-service development mirror (PostgreSQL 17, Redis, Django runserver and Next dev) exposed through separate Cloudflare Tunnel hostnames. Celery/Beat are not part of this public mirror; development email is console-only.
- **Effective JWT key chain:** Base settings construct `SIMPLE_JWT["SIGNING_KEY"]` from the Compose environment before development rebinds Django's `SECRET_KEY`. Consequently the active live signature matches the runner's public fallback, not the later static development literal. This confirms the fourth prior report's corrected root cause and disproves the first report's narrower static-key explanation.

Security boundaries that must remain explicit:

- RLS mitigates application query defects; the application role and SECURITY DEFINER functions remain trusted.
- MFA step-up proves fresh factor possession for a session/scope, not legal entity ownership, IGDS approval or independent review.
- A healthy endpoint proves connectivity, not production configuration, schema parity, tenant isolation or statutory correctness.
- Test-count badges and runbook closure prose are not substitutes for raw execution evidence.

---

## 3. Findings — ordered by severity

## Critical

### LSG8-C01 — Live HS256 JWTs are still signed by a repository-published runner fallback

- **Location:** `docker/run_z_sandbox_tests.sh:59`; `docker/docker-compose-z-dev-sandbox.yml:28-37`; `apps/backend/config/settings/base.py:343-350`; `apps/backend/config/settings/development.py:132-141`.
- **Description:** The public Compose mirror can use a repository-known fallback as its `SECRET_KEY`, which base settings capture into `SIMPLE_JWT["SIGNING_KEY"]`. The public tunnel still uses this value.
- **Evidence:** A live access token issued to this reviewer had `alg=HS256`, a 3,600-second lifetime and an `sid` claim. Offline HMAC-SHA256 recomputation matched the published runner fallback and did not match the separate static development `SECRET_KEY`. No token was forged or submitted.
- **Impact:** Anyone with the public source and a valid target user UUID may be able to mint accepted access tokens, subject to user-state, membership and session checks. This threatens every organisation reachable through the API. End-to-end account takeover was deliberately not attempted.
- **Severity:** **Critical** — internet-relevant authentication key compromise; blocks release.
- **Recommended fix:** Gate the tunnel; inject a high-entropy non-public secret; rotate it; revoke all refresh/session tokens; assert at startup that the effective `SIMPLE_JWT` key differs from every repository/runbook candidate; add old-key negative tests on an isolated stack. Consider asymmetric signing for future key separation.
- **Confidence:** **Verified** for the live signature match and configuration chain; **Reasoned** for exploit impact.

## High

### LSG8-H01 — Internet-facing development serving, plaintext HTTP, DEBUG/admin and non-Secure cookies

- **Location:** Live web/API; `development.py`; `_refresh_cookie.py`; `docker-compose-z-dev-sandbox.yml`; Docker refresh summary.
- **Description:** The public tunnel exposes a test mirror rather than a production serving profile.
- **Evidence:** Plain-HTTP API health and web login each returned 200 without an HTTPS redirect. An unknown API route returned 404 HTML with Django DEBUG/URLconf content; `/admin/login/` returned 200; web HTML contained Turbopack, `next-devtools` and `.next/dev`; API responses lacked HSTS; refresh and hint cookies had `Secure=false`; access-token lifetime was 3,600 seconds. Development source also enables console email and elevated rate limits.
- **Impact:** Route/internal disclosure, unnecessary admin/debug attack surface, insecure transport/session behaviour, ineffective user email and longer stolen-token utility. This is unsuitable for real accounting evidence even where domain controls are correct.
- **Recommended fix:** Immediately add Cloudflare Access or withdraw the mirror. For real use, serve production Django/Gunicorn and standalone Next, enforce HTTP→HTTPS and HSTS, set `DEBUG=False`, use Secure cookies and SMTP, remove public admin/debug routes, enforce CSP, and add external header/cookie/redirect smoke assertions.
- **Severity:** High.
- **Confidence:** **Verified live and at source.** An owner decision to accept demo posture is risk acceptance, not remediation.

### LSG8-H02 — Repository-published shared Owner credential is valid again and MFA is disabled

- **Location:** `docker/env_settings_explained.md`; `docker/z_sandbox_last_refresh_summary.md`; demo seed path; live demo identity.
- **Description:** Current runbooks and seed procedures publish a deterministic Owner identity/password and recreate it on volume refreshes.
- **Evidence:** The user-supplied credential succeeded with HTTP 200. The account is Owner of `Ledger Demo Pte Ltd`; `GET /auth/mfa/` returned `enabled=false, pending=false`. No lockout or no-code probe was attempted.
- **Impact:** Any reader can authenticate as Owner while this state persists, contaminate evidence, mutate statutory books and change authentication state. Shared accounts eliminate non-repudiation and reviewer isolation. The fresh P222 reseed demonstrates why a one-time MFA reset is not a durable fix.
- **Recommended fix:** Remove the password from current docs/seeds and history where practical, rotate it at the identity store, revoke sessions, gate the tunnel and use disposable per-reviewer identities/organisations. A public demo should use a constrained Viewer, not Owner. Refuse known demo credentials outside isolated development.
- **Severity:** High.
- **Confidence:** **Verified** for publication, current password validity, role and MFA state.

## Medium

### LSG8-M01 — F7 reuses a terminal row and still lacks expiry and correct supersession lineage

- **Location:** `return_service.py:1889-1934,2052-2150`; `gst.return` period uniqueness; `file_return`.
- **Description:** One F7 is unique per org/type/period and `request_f7` returns an existing row regardless of status. The request due date is set to +14 days, but no filing-time expiry refusal exists. F7 declaration/proposal source queries hard-code `return_type="F5"`.
- **Evidence:** Live, a first F7 was computed, reviewed and filed. Requesting a successive F7 returned HTTP 201 with the **same UUID and `status=FILED`**. IRAS states that F7 supersedes the previously filed F5, F7 or F8 and is deleted if not submitted within 14 days (unless an IRAS auditor supplies a deadline).
- **Impact:** A second correction cannot receive a faithful new disclosure vehicle; expired requests can remain locally fileable; F7→F7 and F8→F7 lineage can diverge from myTax history.
- **Recommended fix:** Add explicit `source_return_id`, supersession/revision identity, request/expiry timestamps and terminal states. Permit historical F7s while allowing one active request per source/period. Enforce expiry except IRAS-issued deadlines and compute against the latest filed source. Add F5→F7→F7, F8→F7, expired re-request and day-14/day-15 tests.
- **Severity:** Medium.
- **Confidence:** **Verified live for terminal-row reuse; Reasoned for expiry and F8 lineage.**

### LSG8-M02 — F8 still has no public creation route despite the repaired deregistration setting

- **Location:** `return_service.py:2438` (`create_f8_final`); `apps/gst/views.py`; `apps/gst/urls.py`; organisation settings surface.
- **Description:** `create_f8_final` remains a service seam used by tests, with no GST view or route invoking it. P217 added `gst_dereg_date` to settings but did not add the final-return creation journey.
- **Evidence:** Current URL maps contain retained-asset and declaration routes but no create-F8 route. Live PATCH persisted `gst_dereg_date=2026-09-30` and read it back, proving the earlier silent no-op is fixed without proving F8 reachability.
- **Impact:** An external user cannot initiate the final-return workflow through the supported API/UI, even with a valid cancellation date.
- **Recommended fix:** Add a typed, permission- and step-up-gated deregistration/F8 creation endpoint and UI journey; validate outstanding returns; return the created F8; test create → schedule/declaration → review → file in a fresh organisation.
- **Severity:** Medium.
- **Confidence:** **Reasoned from complete route/source traces; settings persistence Verified live.**

### LSG8-M03 — F8 filing does not enforce retained-asset or cross-cancellation Box 1/Box 6 completeness

- **Location:** `return_service.py:354-549,1423-1451,2438-2871`; `gst/serializers.py:849-923`.
- **Description:** The final-return checklist explicitly returns `never_blocks_filing: True`. `file_return` checks outstanding F5s but does not require a retained-asset declaration, an explicit zero/exception, or output-tax reconciliation. Cross-cancellation supplies are disclosed, not automatically derived and reconciled at filing.
- **Evidence:** Current IRAS requires qualifying retained assets above S$10,000 and supplies delivered/performed before cancellation but invoiced/paid later to be included in Box 1 and Box 6 unless an exception applies. The current code leaves those amounts to manual overrides without a pre-filing gate.
- **Impact:** If an F8 exists through internal/service data, it can become locally FILED with incomplete deemed-supply output tax and false completeness assurance. The missing public route does not make this boundary safe.
- **Recommended fix:** Require explicit zero/exception declaration or a complete reconciled schedule before filing; validate eligible OMV; reconcile mandatory amounts into Boxes 1/6 with immutable evidence; model cross-cancellation supplies. Test S$10,000, S$10,000.01, no-input-tax, going-concern and straddling-supply cases.
- **Severity:** Medium.
- **Confidence:** **Reasoned from source/tests and primary IRAS guidance; no F8 runtime filing was executed.**

### LSG8-M04 — GST payment evidence remains nominal, one-shot and unreconciled

- **Location:** `return_service.py:2874-2983`; `GSTReturnPaymentSerializer`; `gst.return` payment columns.
- **Description:** Payment evidence never compares amount to liability and permits only one positive payment. There is no instalment, partial/overpayment, refund, correction or bank/GIRO allocation model. The service also has no lower bound preventing a pre-filing settlement date.
- **Evidence:** Live, future and zero amounts were refused. A S$0.01 payment against S$45.05 then returned 200 and stamped `paid_at`/payment evidence; the S$45.04 remainder was refused with a validation error.
- **Impact:** A nominal amount can become the sole settlement evidence against a much larger liability. Partial payments and data-entry errors cannot be represented or corrected faithfully, so the record is not reliable bank/GIRO reconciliation evidence.
- **Recommended fix:** Introduce append-only payment allocations with expected/settled/outstanding sums, `PARTIALLY_PAID`/`PAID`/`OVERPAID` states, refund and under-S$5 semantics, idempotency keys, variance reasons and controlled correction/void. Preserve the working future-date and positive-amount gates.
- **Severity:** Medium.
- **Confidence:** **Verified live; pre-filing chronology Reasoned from source.**

### LSG8-M05 — P221 IGDS evidence can be invalidated through evidence-only PATCHes; the DB CHECK is incomplete

- **Location:** `OrganisationSettingsSerializer.validate()` at `serializers/organisation.py:578-638`; `views/organisations.py:475-513`; `database_schema.sql:8565-8570`.
- **Description:** Reference/date validation runs only when `igds_approved` is present and turning on. Evidence-only writes bypass the future-date and required-date checks and do not emit the typed declaration audit event. `chk_igds_evidence` requires only a reference when approved, and only reference-null when off; it does not enforce the date or the claimed full-triple coherence.
- **Evidence:** Initial approval without evidence returned 400 with no mutation; approval with reference/date returned 200, forced MONTHLY and added one declaration audit row. A subsequent PATCH containing only `igds_approval_date=2027-01-01` returned 200, persisted that future date and added no declaration audit row. A following date-only NULL PATCH also returned 200 and left `igds_approved=true` with a reference but no date.
- **Impact:** An organisation can retain active IGDS privileges and monthly cadence while its statutory evidence is impossible or incomplete, precisely the class P221 was intended to close. Audit history does not identify the evidence-only mutation with the new typed event.
- **Recommended fix:** Validate the instance-merged IGDS state whenever **any** IGDS evidence field changes; require nonblank reference and non-NULL non-future date for every approved write; audit evidence changes; make the DB CHECK enforce the same minimum coherence; decide and document whether attestation is mandatory. Add future/null evidence-only, same-value resubmission and direct-ORM regression tests.
- **Severity:** Medium.
- **Confidence:** **Verified live and at source.**

### LSG8-M06 — Global UEN uniqueness still permits squatting and an existence oracle

- **Location:** `ensure_uen_available`; `create_organisation`; `core.organisation.uen` uniqueness.
- **Description:** Creation verifies the user's email, not control of the legal entity. A globally unique UEN is reserved by the first claimant, and duplicate requests receive a distinct field error.
- **Evidence:** A live duplicate-UEN create returned 400 validation error; current source returns `An organisation with this UEN already exists.` Blank-UEN normalisation remains fixed.
- **Impact:** A verified user can infer whether an entity is registered and reserve its UEN before legitimate onboarding. Soft-deactivating audit organisations does not release that reservation.
- **Recommended fix:** Introduce entity-claim verification/dispute handling before global exclusivity; use neutral rate-limited onboarding responses and audit suspicious claims without exposing tenant data.
- **Severity:** Medium.
- **Confidence:** **Verified live and at source.**

### LSG8-M07 — Maker-checker and immediate privileged MFA remain optional under the default/bootstrap posture

- **Location:** `org_policy_service.py:162-179`; `mfa_service.py:984-1089`; `return_service.py:1487-1538`.
- **Description:** Four-eyes is true only for explicit `{"enabled": true}`; missing/corrupt data reads off. Privileged users receive a 14-day factor-less bootstrap window, and single-filer organisations have an explicit self-review/file exception.
- **Evidence:** In the isolated one-member organisation, the demo Owner had no MFA and personally reviewed, filed and recorded payment evidence. These actions followed the documented exception/grace rules, not an MFA bypass.
- **Impact:** Strong controls exist but are not guaranteed. A sole, factor-less Owner can create statutory local records with an operator-supplied reference under an allowed default configuration.
- **Recommended fix:** Default four-eyes on for multi-filer production organisations; display a deliberate single-filer exception at filing; require MFA before first privileged filing or a short non-renewable setup window; surface active policy posture on the filing screen.
- **Severity:** Medium.
- **Confidence:** **Verified live for the permitted single-filer path; policy impact Reasoned.**

### LSG8-M08 — Public development profile still fixes MFA/AP envelope keys to repository-known values

- **Location:** `development.py:32-37`; `common/mfa_crypto.py`; Compose development profile selection.
- **Description:** `MFA_ENCRYPTION_KEY` and `AP_ENCRYPTION_KEY` are fixed public development literals. This is separate from the JWT key chain.
- **Evidence:** Current source retains both literals and the public mirror uses development settings.
- **Impact:** If the database or a backup is disclosed, sealed TOTP seeds and access-point credentials can be decrypted, enabling factor forgery or AP impersonation. A second data-disclosure event is required; none was performed or established.
- **Recommended fix:** Use deployment-specific envelope keys from a secret manager. Rotate AP credentials and re-enrol/re-seal TOTP devices where database exposure cannot be excluded. Assert effective keys at startup for every public serving profile.
- **Severity:** Medium — defence-in-depth key exposure with a database-disclosure prerequisite.
- **Confidence:** **Verified at source; Reasoned for impact.**

### LSG8-M09 — P221's organisation audit anchor skips the live-subject existence check

- **Location:** `database_schema.sql:5693-5759`, especially `5746-5755`; `audit.append_event` EXECUTE grants.
- **Description:** Every ordinary whitelisted audit source is queried for a live row and its `org_id`; NULL then refuses the write. The new `core.organisation` branch instead executes only `v_org_id := v_src_id`, without selecting the organisation.
- **Evidence:** Direct source comparison shows no existence lookup in that branch. The function is SECURITY DEFINER and the application role has EXECUTE. The P221 tests cover positive declaration/withdrawal events but no nonexistent-organisation refusal.
- **Impact:** Given SQL execution as the app role (for example a separate injection), a caller can append an audit event anchored to an arbitrary/nonexistent organisation UUID, undermining the writer's stated “live whitelisted subject row” invariant and forensic attribution. This is **not** an established HTTP exploit.
- **Recommended fix:** Replace the assignment with `SELECT id INTO v_org_id FROM core.organisation WHERE id = v_src_id`; preserve the existing NULL refusal. Add nonexistent-UUID, real-organisation and cross-tenant tests, and prove PUBLIC cannot execute the writer while the required app path still works.
- **Severity:** Medium — audit-integrity edge requiring a SQL-execution prerequisite.
- **Confidence:** **Reasoned from complete source trace; not executed against the database.**

## Low

### LSG8-L01 — Settings labels non-IGDS and withdrawn organisations as `igds_verification="declared"`

- **Location:** `views/organisations.py:409-418`; compare `OrganisationSerializer.get_igds_verification` at `serializers/organisation.py:45-56`.
- **Description:** Settings GET hard-codes `"declared"`; the organisation serializer correctly returns `"none"` unless approved.
- **Evidence:** Baseline settings returned `igds_approved=false` with `igds_verification="declared"`; after withdrawal, all evidence fields were NULL but the label remained `"declared"`.
- **Impact:** Read surfaces disagree and can falsely suggest an active declaration, weakening the honest-labelling goal of P221.
- **Recommended fix:** Return `"declared"` only when `org.igds_approved` is true, otherwise `"none"`; add baseline and withdrawal API tests across both read surfaces.
- **Severity/confidence:** Low / **Verified live and at source.**

### LSG8-L02 — Security notifications are implemented but not user-effective on the public mirror

- **Location:** `security_notification_service.py`; `development.py:58`; public mirror topology.
- **Description:** P211 correctly adds durable outbox kinds and production SMTP knobs, but the serving development profile uses console email and the four-service mirror has no Celery/Beat worker.
- **Evidence:** Current settings/topology inspected; no real mailbox was available or tested.
- **Impact:** A real Owner on this host would not receive lock/disable/recovery notices. Closing the code row does not close operational effectiveness.
- **Recommended fix:** Configure authenticated SMTP and a worker/drain on shared deployments, monitor PENDING/failed outbox rows and run a mailbox-sink E2E without logging secrets.
- **Severity/confidence:** Low for a synthetic demo; higher if real users rely on this host / **Verified at source; live delivery Unverifiable.**

### LSG8-L03 — Arming MFA revokes refresh tokens but existing access tokens still ride out their TTL

- **Location:** `mfa_service.py:553-593`; development JWT lifetimes.
- **Description:** P146 added `blacklist_all_user_tokens` during enrolment confirmation. The code explicitly states that the acting access token rides out its TTL; the live development TTL is one hour.
- **Evidence:** Source inspection; no MFA ceremony was performed in this round.
- **Impact:** A stolen access token can remain useful after the user arms MFA until expiry or another revocation event. The earlier “no revocation at all” finding is outdated, but immediate access-token invalidation is not provided.
- **Recommended fix:** Keep production lifetimes short and, if immediate revocation is required, add an access-token version/denylist check and an enrolment race test. Document the residual explicitly.
- **Severity/confidence:** Low / **Reasoned from source; refresh-token revocation implemented, access-token residual remains.**

### LSG8-L04 — Current-status and closure wording still outruns evidence

- **Location:** `README.md:107-119` and current assurance surfaces.
- **Description:** The “Current Status” table still lists 924 frontend tests, 2,235 backend tests and schema v1.2.19, while the current header/manifest says 1,314, 3,853 and v1.2.67. “Production Ready/Complete” wording coexists with the open F7/F8/payment/security findings.
- **Evidence:** Direct document read and locally observed test/schema versions. P222's forward register is more honest than earlier blanket closure claims, but P221 now needs reopening for LSG8-M05/L01/M09.
- **Impact:** Operators can make release decisions from stale counts or closure badges rather than residual risk.
- **Recommended fix:** Generate the status table from the manifest or mark it historical; maintain a machine-readable residual register with owner, status, evidence, accepted-risk reason and expiry. Distinguish source-only from live-verified closure.
- **Severity/confidence:** Low / **Verified.**

## Informational

- **LSG8-I01 — Manual myTax boundary:** `FILED` is a local declaration with an operator-supplied acknowledgement reference, not direct IRAS submission or acceptance. This is a disclosed design boundary, not a defect. Keep it prominent in filing receipts and reports.
- **LSG8-I02 — Verification limits:** Backend/container tests, real TOTP/WebAuthn ceremonies, F8 runtime filing, direct SQL privilege/census checks, independent two-user tenant tests, concurrency/scale/restore and real mailbox/AP delivery remain outstanding. The safe isolated re-run matrix is in §11.
- **LSG8-I03 — Test artefacts and warnings:** Four synthetic organisations remain soft-deactivated as disclosed in §1.4. The Vitest run passed but emitted React `act(...)` and Radix dialog-title/description warnings in some test modules; these should be triaged separately rather than hidden by the green exit code.

---

## 4. Recent schema audit and regression assessment

### 4.1 Recent waves

| Wave | Relevant change | Assessment |
|---|---|---|
| P217 | Code-level summary/journal/credit-note/integrity/settings fixes | Positive; summary, opening capital and deregistration persistence verified live |
| P218 | Full step-up scope stamping and atomic operator unlock | Positive at source; registry sets now match and unlock uses one atomic block with `critical=True` |
| P219 | Retained-asset duplicate vs other IntegrityError mapping | Positive at source; does not close the F8 filing gate |
| P220 / v1.2.66 | Resolver binds non-NULL GUC to argument; revokes PUBLIC EXECUTE, grants app role | Positive at source/static scan; NULL-GUC remains an explicitly trusted operator path |
| P221 / v1.2.67 | Three IGDS evidence columns, one NOT VALID CHECK, whitelist branch and two audit actions | **Partial regression:** initial evidence flow works, but LSG8-M05, M09 and L01 require follow-up |
| P222 / v1.2.67 file-internal | Missing comma fixed across seven audit-action lists; live/file parity gate added | Positive; independent scan and live declaration/withdrawal writes support closure of this defect class |

### 4.2 P222 missing-comma class

The independent scanner found:

- exactly seven `action IN (...)` vocabulary blocks;
- zero adjacent string-literal concatenation shapes;
- 39 distinct actions in the final block;
- separate `IGDS_APPROVAL_DECLARED`, `IGDS_APPROVAL_WITHDRAWN`, `MFA_DEVICE_LOCKED`, `MFA_DEVICE_OPERATOR_UNLOCK` and `RECOVERY_CODE_USED` entries.

Live declaration and withdrawal each added one readable audit row. That is meaningful runtime evidence that the final deployed constraint accepts the two previously affected actions. It is not a substitute for the unexecuted direct `pg_get_constraintdef` parity query or a fresh local schema load.

### 4.3 Required schema follow-up tests

1. `audit.append_event` with a random `core.organisation` UUID must raise the existing unknown-org refusal and insert nothing.
2. The same call with a real organisation must derive that organisation, not caller-supplied tenant state.
3. Approved IGDS plus NULL/future date must fail through API and direct ORM/database writes.
4. Evidence-only reference/date/attestation changes must be validated and critically audited according to policy.
5. Baseline and withdrawn settings must return `igds_verification="none"`.
6. Re-run fresh `ON_ERROR_STOP` loads into both databases and diff live constraint words, columns and function definitions—not only 42/141 counts.

---

## 5. MFA and session-control assessment

| Control | Current assessment | Evidence / residual |
|---|---|---|
| TOTP secret at rest | Implemented with deployment-key caveat | Fernet envelope and fail-closed crypto source; public mirror key is LSG8-M08 |
| Enrol/confirm/disable re-auth | Implemented at source | Shared lockout-aware password verifier; disarm also requires scoped step-up |
| TOTP anti-replay | Implemented at source | Conditional counter updates; no live replay performed this round |
| Recovery codes | Implemented at source | Hashed, normalised, conditional single-use consumption and remaining-count notice |
| Lock ladder/operator recovery | Improved | Atomic conditional ladder; P218 unlock uses one transaction and critical audit |
| Step-up scope isolation | **Resolved at source** | `STEP_UP_STAMPED_SCOPES == STEP_UP_SCOPES` for all 12; foreign SID/null scope fails closed by code |
| Org-policy resolver | **Resolved at source/static scan** | Non-NULL GUC binding and PUBLIC revoke present; direct SQL tests not run here |
| Arming session revocation | Partial | Refresh tokens revoked; existing access token rides TTL (LSG8-L03) |
| Privileged default posture | Residual | Fourteen-day factor-less window and optional four-eyes (LSG8-M07) |
| Out-of-band notices | Code implemented; mirror-inert | Console transport/no worker (LSG8-L02) |
| WebAuthn ceremonies | Not independently executed | Maintained verifier and source controls only; no authenticator used |
| Public shared identity | Failed operationally | Valid Owner password and MFA disabled (LSG8-H02) |

The underlying TOTP/WebAuthn mechanics are materially stronger than a checkbox implementation. The principal current risks are key management, public shared operations, policy composition and incomplete lifecycle assurance—not an observed TOTP arithmetic bypass.

---

## 6. GST and regulatory assessment

### 6.1 Primary rules checked

1. **F5/F8:** Boxes 6 and 7 use two decimals; other boxes omit cents. Negative amounts are allowed except Box 13. F8 also accounts for qualifying retained assets and cross-cancellation supplies in Boxes 1 and 6.  
   <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
2. **F7:** Required when the concession does not apply; submit within 14 days or the request is deleted; supersedes the previous F5, F7 or F8. The concession remains S$3,000 net GST and 5% for other boxes.  
   <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
3. **F8 cancellation:** File all outstanding returns; account for qualifying assets above S$10,000 and supplies spanning cancellation, subject to exceptions.  
   <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration>
4. **IGDS:** Approved GST-registered businesses defer import GST to monthly returns; Boxes 18–21 are scheme-specific.  
   <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds)>

### 6.2 Control matrix

| Control | Verdict | Evidence / residual |
|---|---|---|
| Per-line GST arithmetic | **Verified live** | Exact half-up result for S$1,000.55 at 9%; nine-box oracle passed |
| Derived boxes | Implemented and live-checked | Boxes 4/8 and non-IGDS 18/20 derivation behaved as designed |
| Filing precision | Implemented at source | Boxes 6/7 retain cents; other filing amounts, including 18/19/20, use whole-dollar presentation |
| Negative values | Implemented at source | Only Box 13 is non-negative, matching IRAS |
| Non-IGDS Boxes 19/21 | **Verified live** | Typed `igds_section_requires_approval`; status remained REVIEWED |
| Box 13 GL basis/variance | Implemented and live-checked for zero variance | Box 13 matched S$1,600.55 document/oracle basis |
| Filed-period locks | **Verified live** | Re-file and backdated approval refused |
| F7 lifecycle | **Open** | LSG8-M01, including live terminal-row reuse |
| F8 creation/lifecycle | **Open** | LSG8-M02/M03 |
| IGDS evidence | **Partial with new defects** | Initial gate/audit works; LSG8-M05/L01 |
| GST payment evidence | **Open** | LSG8-M04 |
| Direct myTax submission | Disclosed non-feature | Local manual declaration only; no direct IRAS acceptance claimed |
| Peppol/PDPA end-to-end compliance | Not established in this review | No external AP, full PDPA or legal certification asserted |

---

## 7. Executed live real-world scenarios

### 7.1 Unauthenticated and session probes

| Scenario | Observed result | Verdict |
|---|---|---|
| HTTPS `/health/` and `/api/v1/health/` | 200 healthy/connected, build `bb420eb8` | Pass |
| Live SHA vs reviewed HEAD | Ancestor; no application diff | Pass |
| Plain-HTTP API health / web login | 200 without HTTPS redirect | **Fail — LSG8-H01** |
| Unknown API route | 404 HTML DEBUG/URLconf content | **Fail — LSG8-H01** |
| Django admin | 200 | **Fail — LSG8-H01** |
| Web HTML | Turbopack/devtools/`.next/dev` | **Fail — LSG8-H01** |
| CORS actual web origin | Exact origin reflected with credentials | Pass |
| CORS attacker origin | No allow-origin/credentials | Pass |
| Demo login | 200, access lifetime 3,600s, MFA disabled | **Fail operationally — LSG8-H02** |
| Own token offline signature | Matches public runner fallback; not static dev literal | **Fail — LSG8-C01** |
| Refresh/hint cookies | HttpOnly refresh as expected; both `Secure=false`; hint Domain present | **Fail on Secure; reload closure pass** |
| API/browser logout | API 200; browser returned to login | Pass |

### 7.2 Synthetic organisation and accounting scenario

Inputs, all in a new Q3-2026 organisation and approved before the filed-period lock:

- Sales: SR S$1,000.55, ZR S$500.00, ES S$200.00.
- Sales credit note: SR S$100.00 against the SR invoice.
- Purchases: claimable TX S$400.00; denied TX-E S$100.00.
- Expected arithmetic: output S$90.05 − S$9.00 = S$81.05; input S$36.00; net S$45.05.

| Stage | Observed result | Verdict |
|---|---|---|
| Baseline IGDS settings | `approved=false`, `verification=declared` | **Fail — LSG8-L01** |
| IGDS approval without evidence | 400; no mutation | Pass |
| Approval with reference/date | 200; MONTHLY; one declaration audit row | Pass |
| Evidence-only future date | 200; future date persisted; no new declaration audit | **Fail — LSG8-M05** |
| Evidence-only NULL date | 200; approval remained active with NULL date | **Fail — LSG8-M05** |
| IGDS withdrawal | Evidence triple cleared; one withdrawal audit row; label still declared | Audit pass; **label fail — LSG8-L01** |
| Synthetic summary | AR/legacy S$1,681.60; AP S$545.00; overdue count 3 | Pass — matches independent totals |
| Canonical demo summary | AR/legacy S$1,417.00; AP S$0; overdue 11 | Pass — prior summary defect resolved |
| Opening capital journal | DR expense / CR Share Capital S$10 → 201 | Pass — prior over-block resolved |
| GST-control journal | Not constructible through the fresh public account fixture | Not re-verified; source guard remains |
| Q3 F5 Boxes 1/2/3 | 900.55 / 500.00 / 200.00 | Exact match |
| Q3 F5 Boxes 4/5 | 1,600.55 / 400.00 | Exact match |
| Q3 F5 Boxes 6/7/8 | 81.05 / 36.00 / 45.05 | Exact match |
| Q3 F5 Box 13 | 1,600.55 | Exact match |
| Review | REVIEWED | Pass |
| Non-IGDS Box 19/21 override | 400 `igds_section_requires_approval`; still REVIEWED | Pass |
| Local F5 filing | 200 FILED with synthetic local reference | Pass within manual boundary |
| Re-file | 400 `return_already_filed` | Pass |
| Backdated approval after filing | 400 validation error | Pass |
| Future / zero payment | Both 400 | Pass |
| S$0.01 payment against S$45.05 | 200; payment evidence stamped | **Fail — LSG8-M04** |
| S$45.04 remainder | 400 one-payment refusal | **Fail — LSG8-M04** |
| First F7 | Computed, reviewed and locally FILED | Pass |
| Successive F7 request | 201 with same UUID, status FILED | **Fail — LSG8-M01** |
| Deregistration date | Persisted/read back 2026-09-30 | Pass — prior no-op resolved |
| Demo return addressed through scratch org | 404 `not_found` | Pass |
| Random org UUID | 403 `unauthorized_org_access` | Pass |
| Duplicate UEN | 400 explicit validation error | **Fail — LSG8-M06** |
| Scratch cleanup | HTTP 204 for all four organisations | Pass; soft-deactivated residue disclosed |

No request in the final 81-row result log produced HTTP 5xx.

### 7.3 Hydrated Chromium journey

- At 375 px, the protected `/dashboard/` route redirected to `/login/?redirect=%2Fdashboard%2F`; no accounting data was rendered.
- Email and Password labels were present; viewport and scroll width were both 375; reduced-motion was active.
- A nonexistent account produced 401 and generic “Invalid email or password”; no password appeared in the URL.
- Demo login returned 200 and landed on `/dashboard/`; the visible Command Center data loaded.
- LocalStorage/sessionStorage contained zero entries, no JWT and no password.
- Full reload stayed on `/dashboard/`; split-host reload persistence is therefore **Verified resolved** for this journey.
- Reports navigation worked at desktop width; logout returned to login.
- Axe reported zero violations on the tested login and dashboard views; no page exceptions or HTTP 5xx responses were observed.

---

## 8. Prior-audit resolution matrix

“Resolved” means supported by current source and, where stated, fresh execution. It does not silently promote unexecuted backend tests to live proof.

| Root cause / prior IDs across reports `_1`–`_4` | Current status | Evidence in this round |
|---|---|---|
| Live/public JWT signing key — `_1` LSG7-C01; `_2` A-01; `_3` A3-C01; `_4` LSG-C01 | **Open** | Live signature match to runner fallback; LSG8-C01. `_4`/`_3` had the correct key chain; `_1` static-only explanation was incomplete |
| Public development posture — all H01 families | **Open** | HTTP, DEBUG/admin, Next dev, insecure cookies re-verified |
| Published Owner credential / shared-demo lockout risk — all H02 families | **Open, currently unmitigated by MFA** | Login 200 and MFA disabled after fresh reseed |
| Document summary AR/CN/AP/overdue — `_3` A3-M01 | **Resolved** | P217; canonical S$1,417 and synthetic AR S$1,681.60/AP S$545/overdue 3 verified |
| Opening-capital over-block — `_1` M07; `_3` M02; `_4` M08 | **Resolved** | P217; live 201; control-family guard retained in source |
| Credit note against DRAFT original — `_3` A3-L01 | **Resolved at source** | P217 requires post-approval original; not separately live-replayed |
| Blanket organisation IntegrityError→UEN — `_1` L02; `_3` L03; `_4` L04 | **Resolved at source** | Constraint name/SQLSTATE inspected; unrelated failures take honest typed path |
| Deregistration date silent no-op — `_4` M02 (one half) | **Resolved** | P217 field present and live persistence/readback |
| F8 public creation route — `_4` M02 (other half) | **Open** | Still no route; LSG8-M02 |
| F8 retained-asset/cross-cancellation filing gate — `_1` M02; `_2` B02; `_4` M03 | **Open** | `never_blocks_filing=True`; LSG8-M03 |
| F7 supersession/expiry/source lineage — `_1` M01; `_2` B01; `_4` M01 | **Open** | Live same-FILED-row reuse; source expiry/F5 lineage; LSG8-M01 |
| GST payment reconciliation/correction — `_1` M03; `_2` B03; `_3` M03; `_4` M04 | **Open** | Live nominal acceptance and remainder refusal; LSG8-M04 |
| Future payment date — `_3`/`_4` payment sub-row | **Resolved and live-verified** | Future and zero both 400 |
| IGDS evidence-free boolean — `_1` M04; `_2` B04; `_3` M05; `_4` M06 | **Partial / new regressions** | Initial evidence/audit works; evidence-only bypass and label defects; LSG8-M05/L01 |
| UEN squatting/oracle — `_1` M05; `_2` B05; `_3` M04; `_4` M05 | **Open** | Live duplicate validation and source; LSG8-M06 |
| Optional four-eyes/privileged grace — `_1` M06; `_2` B06; `_3` M06; `_4` M07 | **Open / documented policy residual** | Factor-less single-filer review/file/payment path executed; LSG8-M07 |
| Public MFA/AP envelope defaults — `_4` M09 | **Open** | Static development values remain; LSG8-M08 |
| Only 2/12 step-up scopes stamped — `_1` L01; `_3` L05; `_4` L01 | **Resolved at source** | P218 full 12-scope registry and foreign/null refusal matrix present |
| Resolver argument trust/PUBLIC EXECUTE — `_1` L03; `_2` C02; `_3` L04; `_4` L02 | **Resolved at source/static scan** | P220 GUC binding and revoke/grant pair; direct SQL not rerun |
| Operator-unlock non-atomic/fail-open audit — `_4` L03 | **Resolved at source** | P218 atomic block and `critical=True`; failure rollback test exists but was not run here |
| Security notifications live-inert — `_1`/`_2`/`_3`/`_4` notification rows | **Partial operationally** | P211 outbox exists; development console/no worker remains; LSG8-L02 |
| Arming MFA leaves old sessions — `_3` A3-L02 | **Partial** | Refresh revocation implemented; access-token TTL residual; LSG8-L03 |
| Non-IGDS Box 19/21 escape | **Resolved and live-verified** | Typed 400; no FILED transition |
| F5 arithmetic/negative/precision/Box 13/BCRS family | **Resolved for tested paths** | Nine-box live oracle; source controls retained; no claim of exhaustive GST coverage |
| Manual myTax/FILED boundary | **Design boundary** | Synthetic local filing references; no IRAS acceptance asserted |
| Exact-origin CORS | **Resolved live** | Allowed origin exact; attacker received no CORS headers |
| Split-host reload persistence | **Resolved live** | Real Chromium full reload stayed on dashboard |
| Build provenance | **Resolved live** | New build SHA observed; no app diff to reviewed HEAD |
| Health static version concern | **Implementation improved** | `_api_version()` reads package metadata; live version 1.0.0 plus SHA |
| Assurance/status drift — `_1` L04; `_2` I03; `_4` L06 | **Open** | Stale Current Status table and open residuals; LSG8-L04 |
| Authenticated E2E/browser not previously run — `_1` I01 and `_2` limits | **Substantially addressed here** | Full synthetic API and Chromium journeys executed; backend/container suite still outstanding |
| P222 missing-comma regression introduced after the four reports | **Resolved for identified class** | Seven blocks clean, 39 final actions, live declaration/withdrawal audit rows |
| P221 organisation audit live-subject invariant — new this round | **Open** | No live-row lookup in special branch; LSG8-M09 |

### 8.1 Per-report conclusion

- **Report `_1`:** Most named code residuals were addressed by P217–P220. Its critical key conclusion remains correct in substance, but the active key is the Compose runner fallback rather than the later static development `SECRET_KEY`. F7/F8/payment/UEN/policy/deployment remain open; IGDS is only partially closed and has new defects.
- **Report `_2`:** Its explicit verification limitations are now partly superseded by this round's authenticated API/browser execution and web gates. Its critical/high findings remain open. F7, F8, payment, UEN and policy remain; journal, scope, resolver and integrity-mapping rows are resolved; IGDS and notifications remain partial.
- **Report `_3`:** Summary, opening capital, credit-note original, integrity mapping, scope coverage and resolver findings were remediated. Payment, UEN, optional governance, development exposure and shared credentials remain. MFA arming is only partially resolved because access tokens still ride their TTL. The report's live key-chain conclusion is supported.
- **Report `_4`:** P217 fixed only the deregistration-settings half of M02; F8 creation and filing enforcement remain open. P218/P220 closed scope, unlock and resolver rows at source. P221/P222 improved IGDS/audit vocabulary but introduced or exposed LSG8-M05, M09 and L01. F7/payment and the critical/high findings remain open.

**Conclusion:** the statement “every actionable prior finding is closed” is not supported by current source, live results or the remaining forward register.

---

## 9. Quality, security, performance and dependency review dimensions

| Dimension | Result |
|---|---|
| Correctness | New live defects LSG8-M01/M04/M05/L01; strong F5/summary/opening-capital results |
| Security | LSG8-C01/H01/H02 dominate; exact CORS, random-org and cross-org return controls passed |
| Data integrity | Filed locks and derived F5 identities held on tested paths; payment/F7/F8 and audit-anchor issues remain |
| Error handling | Typed domain refusals worked on tested paths; public DEBUG still bypasses JSON error envelopes for unknown routes |
| Performance | P217 summary uses DB-side aggregates and live results were correct; no load/scale/query-count run, so no performance assurance claimed |
| Testing | Web 1,314 tests passed; live API/browser scenarios executed; backend/container matrix unavailable; new P221 regressions show missing edge coverage |
| Maintainability | Service layering and typed scope registry are clear; duplicate historical status narrative and inconsistent settings read shape need cleanup |
| Consistency | Organisation serializer and settings serializer disagree on IGDS verification; local FILED semantics otherwise consistently disclosed |
| Dependency health | npm audit 0 across 727 resolved dependencies; Python audit not run, so no Python vulnerability claim |
| Browser/UI | Mobile/reload/logout worked; axe clean on two tested views; development bundle remains deployment issue |

The Vitest command exited 0 with **160 files and 1,314 tests passed**. The standalone Next build also exited 0. Warnings emitted by tests were retained in the evidence rather than suppressed (LSG8-I03).

---

## 10. Pre-mortem and residual-risk review

| Failure mode | Current treatment / observed evidence | Remaining concern / required proof |
|---|---|---|
| Public key/session compromise | Live public signing key cryptographically confirmed | Rotate, revoke and prove old-key rejection on isolated infrastructure before further real use |
| Malformed/malicious input | Typed validation worked for tested IGDS/payment/box cases | Fuzz money, dates, UUIDs, UENs, evidence-only writes and token claims; direct DB coherence needs M05/M09 fixes |
| Concurrent TOTP attempts | Conditional anti-replay/recovery/lock updates in source | Execute multi-connection races; no live MFA race was run |
| Concurrent filing/payment | Return row locks and one-shot conditional payment update exist | F7 revision identity and payment allocation redesign need idempotency/lost-update tests |
| Cross-tenant access | Cross-org return 404 and random org 403 | Test two independent users, revoked membership and every SECURITY DEFINER argument/EXECUTE path as the app role |
| Audit-row loss/forgery | P222 comma class fixed and live IGDS rows visible | M09 permits arbitrary org anchors under a SQL prerequisite; test writer failure rollback and nonexistent subjects |
| Shared demo contamination | Four synthetic orgs soft-deactivated; existing books untouched | Public Owner remains valid and MFA-less; hard-clean scratch only under retention policy |
| Partial SMTP/AP failure | Durable outbox/best-effort patterns in source | Live console/no worker; real delivery and outage monitoring unproven |
| Empty/null/corrupt data | Blank UEN handling and initial IGDS missing-evidence gate work | Null approval date now reproduced; missing/corrupt four-eyes policy reads off |
| Scale | Pagination/query budgets documented | Load-test large ledgers, F5 windows, exports, corpus reads and memory ceilings |
| Schema upgrades | P222 adds file/live vocabulary gate | Independently load fresh both DBs and compare columns/functions/data, not just 42/141 counts |
| Statutory misstatement | F5 arithmetic, locks and declarations strong on tested paths | F7/F8/payment/IGDS residuals can still create incomplete or misleading statutory records |
| Verification theatre | This report separates live, source and repository claims | Preserve raw logs and accepted-risk register; do not restore blanket closure wording |

---

## 11. Prioritised remediation and acceptance evidence

### P0 — Immediate containment (same day)

1. Gate/withdraw both public hostnames.
2. Replace the effective JWT key with non-public secret material; rotate and revoke sessions.
3. Assess MFA/AP envelope-key exposure and rotate/re-seal/re-enrol where database exposure cannot be excluded.
4. Rotate/remove the published Owner password and stop public reseeding.
5. Preserve logs and establish whether any non-synthetic data was placed on the tunnel.

**Acceptance evidence:** external access-gate proof; redacted effective-key fingerprints distinct from every public candidate; old tokens rejected; no HTTP service, development HTML or DEBUG pages; Secure cookies; incident/rotation record; no secrets in logs.

### P1 — New regressions and statutory correctness

1. Fix LSG8-M09 live-subject lookup and add direct app-role negative tests.
2. Fix LSG8-M05/L01 validation, DB coherence, typed audit and read-label consistency.
3. Implement F7 supersession/expiry with F5→F7→F7 and F8→F7 tests.
4. Add public deregistration/F8 creation plus mandatory retained-asset and cross-calculation gates.
5. Replace one-shot GST payment evidence with append-only allocation/reconciliation states.
6. Add UEN entity-claim/dispute handling and explicit production MFA/four-eyes defaults.

**Acceptance evidence:** the exact failing live cases in §7 become typed refusals or faithful new records; invalid writes roll back; immutable audit rows identify actor/source/evidence; independent GST arithmetic remains unchanged.

### P2 — Deployment and defence in depth

1. Production Django/Next, HTTPS/HSTS/Secure cookies/SMTP/workers and production token lifetimes.
2. Re-run full step-up scope×session tests, MFA enrol/replay/recovery/lock races and WebAuthn virtual-authenticator ceremonies.
3. Configure real notification delivery/failure monitoring and access-token revocation semantics.
4. Replace stale status prose with a generated residual register.
5. Run the canonical `bash docker/run_z_sandbox_tests.sh` on a Docker/PG17/Redis host, retaining complete logs and both-database column/constraint/function evidence.

### P3 — Required isolated re-run matrix

1. Effective-key boot assertion and every old/public key rejection.
2. HTTP→HTTPS, HSTS/CSP, Secure cookies and no development artifacts.
3. Two users/organisations with Owner/Reviewer/Viewer and revocation isolation.
4. TOTP enrol → fresh login → same-timestep replay refusal → single-use recovery → lock ladder → atomic operator unlock.
5. All 12 step-up scopes with same/foreign SID and same/foreign scope.
6. Mixed F5 with SR/ZR/ES, claimable/denied/zero-rated purchases, BCRS and credit notes against an independent decimal oracle.
7. Non-IGDS refusal and evidence-bearing IGDS create/edit/withdraw lifecycle.
8. Filed-period locks and F7 F5→F7→F7 plus F8→F7, day-14/day-15 behavior.
9. F8 S$10,000 vs S$10,000.01, no-input-tax, going-concern and cross-cancellation cases.
10. Full/partial/under/over/refund payments, idempotent retry and controlled correction.
11. Maker-checker reviewer≠filer and past-grace factor-less privileged refusal.
12. Opening capital succeeds while GST/AR/AP control postings remain refused.
13. Browser login→dashboard→reload→logout, mobile/keyboard/reduced-motion/axe on every critical workflow.
14. Mailbox sink notifications without secrets and visible delivery-failure monitoring.
15. Fresh schema load, live constraint/column/census parity, backup/restore and held-volume upgrade checks.
16. Cleanup only reviewer-owned data, with no foreign mutations or audit orphans.

---

## 12. Final determination

**NO-GO.** The public tunnel must not carry real credentials, customer data, statutory books or production filings. LSG8-C01 requires immediate containment independent of any earlier acceptance of development/demo posture, and LSG8-H02 is currently exploitable as an ordinary shared login rather than merely a theoretical credential risk.

For a restricted synthetic sandbox, proceed only after signing-key/shared-credential containment and access gating. P217–P222 materially improved the code, but P221 needs a corrective follow-up for evidence-only writes, read labels and audit-source existence. F7/F8/payment work must remain open until their live lifecycle records are faithful.

The defensible current assurance statement is: **strong tested F5 arithmetic and several verified accounting/MFA controls exist; web tests/build and real browser journeys pass; production security, schema-level audit invariants and complete F7/F8/payment/IGDS lifecycle assurance remain incomplete.**

---

## Appendix A — Decisive source locations

- `apps/backend/database_schema.sql:2753-2796,5612-5790,8565-8698`
- `apps/backend/config/settings/{base,development,production}.py`
- `apps/backend/apps/core/services/{mfa_service,org_policy_service,organisation_service,security_notification_service}.py`
- `apps/backend/apps/core/serializers/organisation.py:382-685`
- `apps/backend/apps/core/views/organisations.py:365-538`
- `apps/backend/apps/core/management/commands/mfa_unlock_totp_device.py`
- `apps/backend/apps/gst/services/{calculation_service,return_service}.py`
- `apps/backend/apps/gst/{serializers,views,urls}.py`
- `apps/backend/apps/journal/services/journal_service.py`
- `apps/backend/apps/invoicing/{views.py,services/document_service.py}`
- `apps/backend/tests/security/test_{step_up_stamping_unlock_audit_p218,mfa_resolver_execute_binding_p220,audit_vocab_live_census_p222}.py`
- `apps/backend/tests/core/test_igds_evidence_p221.py`
- `apps/backend/tests/invoicing/test_summary_journal_org_truth_p217.py`
- `docker/{docker-compose-z-dev-sandbox.yml,run_z_sandbox_tests.sh,README.md,z-sandbox-tests-execution_SKILL.md,env_settings_explained.md,z_sandbox_last_refresh_summary.md}`
- `scripts/status_manifest.json`

## Appendix B — Local verification commands and outcomes

| Command/channel | Outcome |
|---|---|
| `npm ci --ignore-scripts` | 611 packages installed; install audit 0 |
| `npm run typecheck` | Exit 0 |
| `npm run lint` | Exit 0 |
| `npm test -- --run --reporter=dot` | Exit 0; 160 files, 1,314 tests passed |
| `npm run build:server` | Exit 0; standalone production build |
| `npm audit --json` | Exit 0; 727 dependencies, 0 vulnerabilities |
| `npx playwright install chromium` + real browser harness | Journey passed after host runtime dependencies installed |
| Independent Python schema scanner | 7 blocks, 0 adjacent-literal defects, 39 final actions |
| `bash -n docker/run_z_sandbox_tests.sh` | Exit 0 |
| `git diff --check` | Exit 0 |
| `pytest` / Ruff / mypy / RLS / canonical Docker matrix | **Not run in this environment**; no pass/fail claim |
| Python dependency advisory audit | **Not run**; no vulnerability claim |

## Appendix C — Report artifact and change control

This Markdown file is the authoritative deliverable. No application code, schema, package manifest, lockfile, existing audit report or test was modified. Temporary browser/API harnesses and credential-bearing files are not deliverables and were removed after sanitized results were recorded. Live synthetic organisations and their consequences are disclosed in §1.4 rather than omitted.
