# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Finding Reconciliation and Executed E2E

| Field | Value |
|---|---|
| Report date | 2026-12-19 |
| Mode | **Mode C — independent audit/review with executed validation.** No application source, schema, test, setting, MFA device, or canonical accounting record was modified. Only this report was added. |
| Audited repository | `https://github.com/nordeim/ledgersg.git`, `main` @ `858999d503ab834905d3851b014478d45eab97d0` |
| Live API build | `18d84a70`, independently returned by both public health routes |
| Live/source relationship | HEAD is newer. The five changed application files between those revisions contain type annotations, a runtime `is_configured` property-call fix, and a production-check narrowing; `database_schema.sql` is unchanged. Live findings are never silently attributed to HEAD, and HEAD-only fixes are not claimed as live fixes. |
| Schema at HEAD | `apps/backend/database_schema.sql` **v1.2.87**, 12,641 lines, SHA-256 `5886fba403461aa7b7b7a14ba1f947d298b0ac384acb4c924e21f2addb53be0f` |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,4,5}.md` |
| Release decision | **NO-GO for real credentials, customer data, statutory books, production filing, or IRAS-mandated InvoiceNow reliance on the public mirror. Contained synthetic-demo use only after external-access containment.** |
| Schema decision | **Fresh-load GO with reservations.** v1.2.81 and v1.2.87 both loaded successfully on isolated PostgreSQL 17.12 with `ON_ERROR_STOP`; no reviewed column or audit action was removed. Two remaining direct-write integrity gaps were reproduced. Held-volume upgrade, PG16, and backup/restore were not executed. |

> Engineering review, not legal advice, IRAS certification, an accredited InvoiceNow assessment, or a penetration test. **Verified** means directly executed or observed in this round. **Reasoned** means traced through current source without executing that exact branch. **Assumed** identifies an explicit premise. **Unverifiable** means the available environment did not establish the result. No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption key, or published signing-key value is reproduced.

---

## 0. Executive summary

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG19-C01 |
| High | 6 | LSG19-H01 through LSG19-H06 |
| Medium | 8 | LSG19-M01 through LSG19-M08 |
| Low | 3 | LSG19-L01 through LSG19-L03 |
| Informational | 3 | LSG19-I01 through LSG19-I03 |
| **Total** | **21** | Deduplicated by root cause; public deployment risks are distinguished from application defects. |

### 0.2 Decision in one page

1. **The public mirror remains critically unsafe for real use.** A freshly issued access token’s HS256 signature matched the repository-published development signing-key candidate. The web still serves Next development artifacts; plain HTTP returns content; Django DEBUG pages and admin are public; cookies lack `Secure`; and the shared Owner has MFA disabled. This is directly observed live evidence, not an inference from documentation.
2. **The schema’s recent additions are substantive and fresh-load cleanly.** The token epoch, journal minimum-lines trigger, settlement request fingerprint and reversal index, migration-rung ledger, cash-link columns, InvoiceNow coverage table, session revocation table, and TOTP skipped-window column are present. The v1.2.81→v1.2.87 comparison shows 45→48 domain objects and 150→157 policies, with no reviewed dropped column or audit action.
3. **MFA/session remediation is materially improved.** `token_version` closes the same-second revocation class for newly minted tokens, refresh minting locks the user row, and logout writes a session-lineage revocation. The explicit live API logout test passed: the revoked access and refresh tokens returned 401 while a distinct session remained valid. A narrow step-up availability residual remains.
4. **The prior InvoiceNow High finding is not resolved.** The automatic ledger builder has no production caller; the canonical live coverage read returned zero rows; the deadline algorithm uses the invoice payment/issuance date instead of the earlier of the GST return’s actual filing date and filing due date; zero-tax documents are indiscriminately labelled zero-rated; and no C5/IRAS activation or accredited AP proof exists.
5. **Live declaration probes found four additional defects.** The API stored a deadline of 2026-11-15 when the relevant filing due date was 2027-01-31; an invalid channel produced a typed `internal_error` HTTP 500; a 2020 document was accepted into a 2026 return; and a timestamp without an evidence reference produced `SUBMITTED`.
6. **Settlement is also only a partial closure.** `CASH_RECONCILED` is based on declared allocation amounts, not actual linked cash amounts. At the SQL boundary, the application role linked Organisation A’s allocation to Organisation B’s journal entry, and an opposite-type S$9,999 correction of a S$100 payment committed. The new one-replacement unique index did reject a second correction.
7. **Independent frontend and browser evidence is strong but does not offset these defects.** TypeScript and ESLint completed cleanly; 165 files / 1,343 Vitest tests passed; production `npm audit` reported zero vulnerabilities. Real Chromium journeys passed login, reload, all main routes, GST F5 tab, mobile navigation, logout, and post-logout protection with no page errors or API 5xx responses.

### 0.3 Immediate actions

1. Put both public hostnames behind Cloudflare Access or withdraw them; keep only synthetic data. Rotate the effective JWT key to non-public high-entropy material, reject every published candidate at startup, revoke all sessions, and rotate the development MFA/AP envelope keys.
2. Replace the deterministic shared Owner with disposable per-reviewer identities and organisations. Serve production Django and standalone Next with `DEBUG=False`, HTTPS-only ingress, HSTS, `Secure` cookies, production token lifetimes/throttles, real workers and user-effective notification delivery.
3. Stop representing InvoiceNow as complete. Wire coverage materialisation into compute/read/file flows; implement the IRAS filing-date deadline; derive supply/exclusion categories from line-level tax and transaction semantics; require submission evidence; and prove sales, purchases and non-Peppol coverage in an accredited AP sandbox.
4. Make settlement evidence truthful: reconcile actual cash amounts and direction, use tenant-composite evidence keys, enforce correction type/amount invariants at the database boundary, and do not label declared sums as cash-reconciled.
5. Add a strict coverage request serializer, period-membership validation, and tests that execute the HTTP failure paths rather than only service happy paths. Complete held-volume migration, restore, concurrency, and real MFA/AP test evidence before production sign-off.

---

## 1. Verification and honesty ledger

### 1.1 Executed in this review

| Area | Method and observed result | Confidence |
|---|---|---|
| Repository | Cloned the public repository; pinned HEAD `858999d503ab834905d3851b014478d45eab97d0`; inspected schema and application history. | **Verified** |
| Required architecture/docs | Reviewed the named architecture, developer, README, deployment, API/CLI, Docker topology, runner, environment, refresh, skills catalog, and all five prior reports. Large historical addenda were reviewed by relevant sections, not represented as line-by-line reads. | **Verified — section-based** |
| Skills | Applied `code-review-and-audit`, `code-quality-standards`, `verification-and-review-protocol`, and `agent-browser` methods. Their orchestration scripts were not represented as run. | **Verified — method use** |
| Fresh schema at HEAD | Extracted official PostgreSQL 17.12 binaries into an isolated scratch directory; loaded v1.2.87 with `ON_ERROR_STOP`. Result: success; 48 domain objects / 157 policies; 10 SECURITY DEFINER functions with zero PUBLIC EXECUTE. | **Verified** |
| Baseline schema | Loaded P242/v1.2.81 into a second isolated database. Result: success; 45 objects / 150 policies. Compared schema dumps, columns, and audit action vocabulary. | **Verified** |
| Direct SQL attacks | Valid balanced entries committed; header-only, all-zero, unbalanced, and out-of-period entries were rejected; a second reversal was rejected; no-GUC app-role organisation reads returned zero rows. Two invalid shapes committed and are reported below. | **Verified** |
| Live API | Ran health, transport, development posture, anonymous/CORS/tenant negatives, own-token metadata and HMAC comparison, canonical GST/coverage reads, synthetic declaration scenarios, and explicit two-session logout. | **Verified against `18d84a70`** |
| Live browser | Playwright Chromium 145: login, full reload, invoices/reports/banking/ledger/contacts/settings, GST F5 tab, 375px overflow, mobile menu/Escape, UI logout, cookie clearing, protected-route refusal. | **Verified** |
| Frontend gates | `npm ci`, `npm run typecheck`, `npm run lint`, `npx vitest run --silent`, and `npm audit --omit=dev`. Result: clean type/lint; 165 files / 1,343 tests passed; zero production dependency vulnerabilities. | **Verified** |
| Primary regulation | Fetched IRAS’s current GST InvoiceNow Requirement page, including scope, transaction dates, exclusions, and the actual filing-date/filing-due-date deadline. | **Verified primary guidance** |

### 1.2 Not executed or not established

- The full backend **4,434 pytest** suite, Ruff, mypy, pip-audit, the canonical **86-spec** Playwright suite, RLS smoke, and the repository’s complete Docker runner were not independently run. Repository totals remain project-authored claims, not this report’s evidence.
- No held-volume v1.2.81→v1.2.87 migration, PostgreSQL 16 load, pg_dump/pg_restore drill, two-connection race harness, high-volume benchmark, or backup encryption review was performed.
- No TOTP enrollment/replay/lockout ceremony, WebAuthn ceremony, recovery-code consumption, real mailbox check, real Storecove/IRAS/C5 submission, MLR acknowledgement, or myTax submission was performed. The shared Owner’s MFA configuration was deliberately not changed.
- The live `is_configured` property-call defect visible in build `18d84a70` was not triggered with a configured organisation; HEAD contains its fix. Its live impact is **Reasoned** from the exact live-version source.
- Public demo state changed between reads (the selected canonical return was COMPUTED, not the FILED return described by older reports). Historical figures are therefore not re-asserted as current facts.

### 1.3 Public side effects and containment

- One unique synthetic GST-registered organisation was created and soft-deactivated with HTTP 204 after declaration tests. A previous failed harness attempt’s synthetic organisation was also cleaned with HTTP 204 on the following run. Declaration rows remain inside the deactivated synthetic org as evidence; no canonical organisation was edited or deleted.
- No invoice, journal, settlement, filed return, MFA device, access-point submission, or real credential was created or changed. Tests used only login/logout and disposable organisation/return/coverage records.
- The explicit API logout test and Chromium UI logout test revoked their own sessions and cleared their cookies. A small number of sessions from aborted harness attempts were not individually revoked and remain subject to the development refresh expiry; this is disclosed rather than described as complete session cleanup. Rotating the shared Owner credential and revoking all demo sessions is recommended.
- No secret value appears in this report or its emitted result summaries. The HMAC check used only this reviewer’s own token and returned a boolean.

---

## 2. Architecture and trust boundaries assessed

LedgerSG is a Next.js/React frontend over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines request transactions, transaction-local GUCs, membership checks, composite keys in parts of the model, and FORCE RLS. JWT access tokens reside in browser memory; refresh tokens rotate through HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, device lock ladders, and scoped/session-bound step-up. GST F5/F7/F8 filing is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery is asynchronous through Storecove, while the new coverage ledger attempts to track the separate GST InvoiceNow obligation.

The public pair is the four-service **development mirror** behind Cloudflare Tunnel, not the production-oriented backend stack. The decisive trust boundaries are:

1. **HS256 signing key:** disclosure can become token-minting capability; RLS and MFA do not repair that boundary.
2. **Application database role:** RLS mitigates application query defects but does not make arbitrary writes by the trusted role safe. Database invariants still matter.
3. **Session security epoch and lineage:** `token_version` addresses time ordering; `sid` addresses per-session logout. Both must be present on newly issued tokens and checked on every business view.
4. **Operator versus external evidence:** filing references, UEN verification, break-glass review, coverage declarations, and settlement references are attestations unless tied to independent evidence.
5. **IRAS/AP boundary:** Peppol B2B delivery, IRAS C5 receipt, GST InvoiceNow statutory coverage, and a locally FILED return are different states.
6. **Cash-evidence boundary:** an allocation declaration and a linked cash object must agree in tenant, direction, currency, and amount before `CASH_RECONCILED` is defensible.

---

## 3. Recent schema audit — the critical component

### 3.1 Fresh load and regression comparison

| Measure | v1.2.81 baseline | v1.2.87 HEAD | Verdict |
|---|---:|---:|---|
| Fresh PostgreSQL 17.12 load with `ON_ERROR_STOP` | PASS | PASS | **Verified** |
| Domain objects | 45 | 48 | +3: rung history, coverage, session revocation |
| Policies | 150 | 157 | +7 |
| SECURITY DEFINER functions with PUBLIC EXECUTE | 0 of 10 | 0 of 10 | No privilege regression observed |
| Audit action words | 46 | 46 | No removed action; no merged-word regression observed |
| Reviewed columns removed by v1.2.87 | — | **0** | No column regression in catalog comparison |
| Header/end schema banners | v1.2.81 | v1.2.87 | Consistent |

The v1.2.87 history adds real controls rather than only version prose:

- **v1.2.82:** `core.app_user.token_version`; settlement `request_hash`; `uq_settlement_allocation_reverses`; UEN sweeper `FOR UPDATE SKIP LOCKED`; deferred `trg_journal_entry_min_lines`.
- **v1.2.83:** `core.schema_rung_history`, runtime SELECT-only access, and fresh-boot/apply provenance.
- **v1.2.84:** settlement cash/GL evidence columns, at-most-one evidence CHECK, duplicate-live-evidence partial uniques, and append-only linkage carve-out.
- **v1.2.85:** `gst.invoicenow_coverage_document` with RLS and audit trigger.
- **v1.2.86:** `core.session_revoke` with user-scoped RLS and no DELETE grant.
- **v1.2.87:** `core.totp_device.skipped_window_start` for the one-shot future-window availability exception.

### 3.2 Executed attack probes

| Probe | Expected | Observed | Result |
|---|---|---|---|
| Balanced two-line entries in two orgs | Accept | Committed | **PASS — Verified** |
| Header-only journal entry | Reject at constraint firing | `0 line(s), Σbase_debit = 0` | **PASS — Verified** |
| Two all-zero lines | Reject | `2 line(s), Σbase_debit = 0.0000` | **PASS — Verified** |
| Dr 100 / Cr 90 | Reject | `UNBALANCED … Diff=10.0000` | **PASS — Verified** |
| Entry dated outside fiscal period | Reject | Period-window exception | **PASS — Verified** |
| Second correction of one target | Reject | `uq_settlement_allocation_reverses` | **PASS — Verified** |
| Opposite-type S$9,999 correction of S$100 payment | Reject | **Committed** | **LSG19-M04 — Verified** |
| App role links Org A allocation to Org B journal | Reject | **Committed** | **LSG19-M03 — Verified** |
| App role with empty org GUC reads organisations | Zero rows | Zero rows | **PASS — Verified** |

**Schema conclusion:** no fresh-load or reviewed catalog regression was found. That is not equivalent to full production migration certification. The two committed counterexamples above show that the service-gate-plus-DB-backstop doctrine remains incomplete at the new cash/correction edges.

---

## 4. Findings — ordered by severity

## Critical

### LSG19-C01 — Live JWTs validate against the repository-published signing-key candidate

- **Location:** `docker/run_z_sandbox_tests.sh:62`; `docker/docker-compose-z-dev-sandbox.yml` development environment; `apps/backend/config/settings/base.py` SimpleJWT `SIGNING_KEY`; live API.
- **Description:** The public development configuration still permits the committed fallback to become the HS256 signing key.
- **Evidence:** A fresh live access token used HS256, a 3,600-second TTL, `sid`, and `tv`. HMAC-SHA256 over its header/payload using the repository-published candidate matched its signature. Only the boolean result is recorded. **Verified live.**
- **Impact:** Any reader with the public source and the required user claims may be able to mint accepted tokens, subject to user state, membership, epoch, lineage, and step-up checks. This threatens every tenant and all accounting evidence on the mirror.
- **Severity:** **Critical** for any non-synthetic or reachable deployment.
- **Recommended fix:** Gate the hostnames first; inject non-public high-entropy material from a secret manager; refuse every repository-published candidate in every profile; revoke all sessions; repeat the own-token non-match check on an isolated stack. Do not treat asymmetric signing as a substitute for key rotation.
- **Confidence:** **Verified** for the current live cryptographic match and configuration chain.

## High

### LSG19-H01 — Internet-facing development serving, DEBUG/admin exposure, plaintext HTTP, and non-Secure cookies

- **Location:** Public web/API; development Compose/settings; `_refresh_cookie.py` effective response behavior.
- **Description:** The public web contains `next-devtools`, Turbopack and `/app/.next/dev` paths. Unknown API routes return HTML DEBUG pages; `/admin/login/` is public; plain-HTTP health returns 200 rather than redirecting; refresh and hint cookies lack `Secure`. Access TTL is one hour in the live development profile.
- **Evidence:** Live statuses: plain HTTP 200; admin 200; anonymous business API 401; DEBUG HTML 404. Browser CSP is enforced, but development HMR WebSockets fail with 502 and Cloudflare’s beacon is blocked by CSP. **Verified live.**
- **Impact:** Source/route disclosure, enlarged attack surface, credential exposure on plaintext transport, and weak production abuse/session controls.
- **Severity:** **High** for a public financial application; acceptable only behind a deliberately contained synthetic-demo boundary.
- **Recommended fix:** Production Django and standalone Next, `DEBUG=False`, admin restricted or unmounted, HTTP→HTTPS redirect, HSTS, `Secure` cookies, production throttles/lifetimes, real Celery/SMTP, and no development chunks.
- **Confidence:** **Verified.**

### LSG19-H02 — Deterministic shared Owner with MFA disabled prevents containment and accountability

- **Location:** Demo substrate and public identity; live `/auth/mfa/`.
- **Description:** The documented shared Owner credential remains usable, and live MFA state is `{enabled:false, pending:false}`.
- **Evidence:** Demo login returned 200; organisation-scoped reads succeeded; MFA read returned disabled. **Verified live.**
- **Impact:** Any reader can attempt Owner access, mutate financial/filing state, consume counters, or attempt MFA takeover. Actions cannot be attributed to a distinct human.
- **Severity:** **High** outside a contained synthetic demo.
- **Recommended fix:** Cloudflare Access plus disposable per-reviewer identities/orgs, random credentials, mandatory MFA, automated cleanup, and no deterministic public Owner reseed.
- **Confidence:** **Verified.**

### LSG19-H03 — InvoiceNow deadline uses payment/issuance dates instead of the GST return’s filing dates

- **Location:** `apps/peppol/services/coverage_service.py:70-73, 144, 218-220`; schema column comment at `database_schema.sql:12472-12473`.
- **Description:** Automatic rows use `min(document.due_date, gst_return.filing_due_date)` and manual rows use `min(document_date, filing_due_date)`. IRAS instead requires submission by the earlier of the date the relevant GST return is **actually filed** and its **filing due date**.
- **Evidence:** A disposable Q4-2026 return had filing due date **2027-01-31**. A declaration dated 2026-11-15 stored deadline **2026-11-15**, not 2027-01-31. IRAS primary guidance was fetched directly. **Verified live and against primary regulation.**
- **Impact:** The system can mark documents overdue months early, drive incorrect exception queues and operator behavior, and disregard the actual filing date once a return is filed early.
- **Severity:** **High — regulatory correctness.**
- **Recommended fix:** Derive the relevant return’s transaction period, compute `min(actual_filed_date or filing_due_date, filing_due_date)`, recompute/file-stamp consistently, and replace the misleading schema/model/test comments. Add early-filed, on-time, late-filed, and document-payment-terms oracle tests.
- **Confidence:** **Verified.**

### LSG19-H04 — Automatic InvoiceNow coverage is not wired into production behavior

- **Location:** `apps/peppol/services/coverage_service.py:98-162`; `apps/peppol/views.py:334-384`; production references to `build_coverage_ledger`.
- **Description:** `build_coverage_ledger` is called by its tests, but no production caller invokes it. GET only reads existing rows; POST only creates manual declarations. Compute/file flows do not materialise source documents into coverage.
- **Evidence:** Repository-wide call-site review found only the function definition and test calls. The selected canonical live return’s coverage read returned zero rows and all-zero totals. **Verified at source; live shape consistent.**
- **Impact:** A business can have issued/received documents yet see an empty, apparently zero-gap coverage position. The core “required documents never attempted” control is therefore absent unless a caller manually populates every row.
- **Severity:** **High.**
- **Recommended fix:** Invoke idempotent materialisation at compute/read/file and relevant document/transmission write seams, with an explicit filed-evidence snapshot. Add an API test that creates source documents and proves they appear without calling the builder directly.
- **Confidence:** **Verified at source; live result corroborates but does not alone prove the call graph.**

### LSG19-H05 — Automatic supply/exclusion classification does not implement the IRAS transaction scope

- **Location:** `coverage_service.py:49-67, 88-95, 109-154`.
- **Description:** `_supply_type` returns only `STANDARD_RATED` for positive GST and `ZERO_RATED` for every zero-tax document. Automatic rows never become `EXEMPT` or `OUT_OF_SCOPE`, and the builder does not derive IRAS exclusions such as reverse charge, exempt financial services/digital-payment-token arrangements, deemed supplies without an underlying sale, or import permits.
- **Evidence:** The two-value function and unfiltered six-type document mapping are explicit in current source. IRAS’s scope includes standard-rated, zero-rated and exempt transactions, with specific exclusions. **Verified at source and primary regulation.**
- **Impact:** Exempt and out-of-scope documents are mislabelled; excluded transactions can be presented as required; the resulting coverage population and totals are unreliable even if the builder is wired.
- **Severity:** **High — regulatory correctness.**
- **Recommended fix:** Derive classification from line-level tax codes and transaction semantics, not document GST total. Model the IRAS exclusion catalogue explicitly, preserve reasons/evidence, and add mixed-line, credit/debit-note, reverse-charge, exempt-financial-service, deemed-supply and import tests.
- **Confidence:** **Verified at source; external behavior Reasoned because no accredited submission was attempted.**

### LSG19-H06 — `CASH_RECONCILED` can be true without sufficient actual cash evidence

- **Location:** `apps/gst/services/return_service.py:4799-4852`.
- **Description:** `linked_sum` sums each linked **allocation’s declared amount**, not the linked payment/bank/journal amount. If a S$100 allocation links a S$1 payment, `linked_sum` is still S$100 and can produce `CASH_RECONCILED`. Journal links have no evidence amount read at all; `unmatched_cash` only handles evidence greater than the allocation.
- **Evidence:** The formulas are explicit in current source. **Reasoned** from code; no live underfunded-link scenario was created.
- **Impact:** A return can display cash-reconciled while cash is missing, underlinked, or only nominally linked. This recreates the original declaration-versus-reconciliation problem behind a stronger label.
- **Severity:** **High — financial evidence integrity.**
- **Recommended fix:** Reconcile signed actual evidence amounts and direction against allocation and Box-8 liability; require amount/currency/tenant compatibility; surface underlink and overlink separately; do not infer reconciliation from the allocation’s own amount.
- **Confidence:** **Reasoned.**

## Medium

### LSG19-M01 — Coverage declaration validation produces a 500 and accepts documents outside the return period

- **Location:** `coverage_service.py:177-245`; `peppol/views.py:344-384`.
- **Description:** Channel and supply type are passed to DB CHECKs without service validation; date/decimal parsing can also raise native exceptions. The view catches only `CoverageError`. No check requires `document_date` within the selected return period.
- **Evidence:** `channel=NOT_A_CHANNEL` produced HTTP 500 with code `internal_error`. A 2020-01-01 document was accepted into the Q4-2026 return with HTTP 201. **Verified live.**
- **Impact:** Untyped production failures and misplaced statutory coverage records.
- **Severity:** **Medium.**
- **Recommended fix:** Introduce a strict request serializer with unknown-field rejection, enum/date/decimal/timezone validation, period-membership rules, typed `CoverageError` mapping, and malformed-input HTTP tests.
- **Confidence:** **Verified.**

### LSG19-M02 — Timestamp-only declarations are labelled `SUBMITTED` without an evidence reference

- **Location:** `coverage_service.py:227-245, 253-265`.
- **Description:** `_row_status` returns `SUBMITTED` when either `evidence_ref` **or** `submitted_at` is present. The declaration path permits either independently.
- **Evidence:** A declaration with only `submitted_at` and no `evidence_ref` returned `SUBMITTED`. **Verified live.**
- **Impact:** An operator can create a green submission state without any AP/IRAS receipt or other evidence identifier, weakening the compliance ledger’s meaning.
- **Severity:** **Medium.**
- **Recommended fix:** Require an evidence reference and submitted timestamp together for SUBMITTED; keep unverified declarations in a separate `DECLARED_UNVERIFIED` state; distinguish AP-confirmed from operator-attested evidence.
- **Confidence:** **Verified.**

### LSG19-M03 — Settlement cash links are not tenant-safe at the database boundary

- **Location:** `database_schema.sql:9980-9988` (single-UUID FKs); `return_service.py:4636-4653` (application-only org guard).
- **Description:** The three evidence FKs reference only object IDs, with no `(org_id, evidence_id)` composite relationship or tenant trigger.
- **Evidence:** As `ledgersg_app`, with Org A’s GUC, an UPDATE linked Org A’s allocation to Org B’s journal entry and committed. **Verified on PostgreSQL 17.12.**
- **Impact:** A service bug or other trusted-role writer can attach cross-tenant cash evidence and corrupt reconciliation/audit meaning despite RLS.
- **Severity:** **Medium.**
- **Recommended fix:** Add composite tenant keys/FKs or a validated linkage trigger for all three evidence kinds; test cross-tenant payment, bank transaction, and journal links as the app role.
- **Confidence:** **Verified.**

### LSG19-M04 — Correction type and amount invariants remain unenforced in SQL

- **Location:** `database_schema.sql:10013-10069`; service-only guard at `return_service.py:4393-4428`.
- **Description:** The DB trigger requires a POSTED same-return target and the new index permits only one correction, but it does not require the replacement’s type or amount to agree with the target.
- **Evidence:** A REFUND of S$9,999 reversing a PAYMENT of S$100 committed; only the second correction was rejected by the unique index. **Verified.**
- **Impact:** Direct/trusted-role writes can create nonsensical correction evidence even though the normal service path refuses it.
- **Severity:** **Medium.**
- **Recommended fix:** Enforce same allocation type and the intended correction amount rule in the trigger, lock the target, and preserve the one-correction index. Add direct-SQL tests for type, amount, wrong-return, and race cases.
- **Confidence:** **Verified.**

### LSG19-M05 — Coverage rebuild can lose submission timing and overwrite manual evidence

- **Location:** `coverage_service.py:131-154`.
- **Description:** The builder comment says transmission timestamp rides into coverage, but defaults never set `submitted_at`. A DELIVERED log with no `iras_submission_id` can therefore remain unsubmitted. `evidence_ref` is set to `None` when no transmission exists, so a same-key source-linked rebuild can clear a prior manual reference despite the preservation comment.
- **Evidence:** These paths are explicit in current source. **Reasoned**; no destructive rebuild test was run against live evidence.
- **Impact:** False pending/overdue states and loss of operator-provided evidence.
- **Severity:** **Medium.**
- **Recommended fix:** Set submission timestamp from the transmission, preserve manual evidence unless a newer authoritative receipt replaces it, and test DELIVERED-without-IRAS-ID plus manual-then-rebuild sequences.
- **Confidence:** **Reasoned.**

### LSG19-M06 — Verified-UEN statutory gates remain optional and default-off

- **Location:** `org_policy_service.py:59`; `return_service.py:1712-1733`; `peppol/services/transmission_service.py:244`; `tests/core/test_uen_statutory_gate_p243.py:19`.
- **Description:** PENDING/expired claims are refused only when org policy `require_verified_uen_filing` is enabled. VERIFIED and LEGACY proceed; the default is OFF.
- **Evidence:** The optional policy and its default are explicit in source/tests. **Reasoned** for production behavior because the live org’s policy was not changed.
- **Impact:** The prior “PENDING UEN is only a reservation” concern remains operationally open unless every statutory deployment enables and monitors the policy. LEGACY also needs bounded review.
- **Severity:** **Medium.**
- **Recommended fix:** Default the strict gate ON for production, require an explicit time-bounded reviewed exception for LEGACY/off states, and expose posture in release health/reporting.
- **Confidence:** **Verified at source; deployment effect Reasoned.**

### LSG19-M07 — Concurrent idempotency-race fallback still returns a row without checking its fingerprint

- **Location:** `return_service.py:4541-4545`.
- **Description:** Normal replay compares `request_hash`. In the `IntegrityError` race fallback, an existing row with the same key is returned directly without recomputing/comparing the fingerprint.
- **Evidence:** The fallback is explicit in current source. **Reasoned**; no two-connection changed-payload race was run.
- **Impact:** A narrow concurrent same-key/different-payload race can still return the stale row with a success shape.
- **Severity:** **Medium.**
- **Recommended fix:** Apply the same fingerprint comparison in the race fallback and return the typed mismatch when different; add a real two-connection test rather than a mocked exception test.
- **Confidence:** **Reasoned.**

### LSG19-M08 — Production migration/upgrade assurance remains incomplete despite the rung ledger

- **Location:** `core.schema_rung_history` at `database_schema.sql:9924-9963`; current rung seeds; apply scripts.
- **Description:** The ledger is a useful addition, but a fresh v1.2.87 database contains only rows for 1.2.83–1.2.87, not the complete prerequisite history. No independent held-volume upgrade or restore was executed, and version comparison/ordering should not rely indefinitely on lexical `MAX(varchar)`.
- **Evidence:** Fresh DB query returned five `FRESH-BOOT` entries. **Verified.** Operational consequences beyond current versions are **Reasoned**.
- **Impact:** The ledger proves recent rows, not a complete migration chain or restorability. Future three-digit rungs can make lexical ordering misleading.
- **Severity:** **Medium — operability/release assurance.**
- **Recommended fix:** Record ordered numeric rung components and complete provenance/prerequisites; test fresh, held-volume, failed-rung recovery, and restore paths; distinguish “current version present” from “full migration history verified.”
- **Confidence:** **Verified for current ledger contents; Reasoned for upgrade risk.**

## Low

### LSG19-L01 — Current-status and operator documentation still drift

- **Location:** `docker/z-sandbox-tests-execution_SKILL.md:128-142` still illustrates `42/141`; `README.md:121` retains a P236 standing gate; `Project_Architecture_Document.md:882` retains the older Box-13 document-sum wording while `AGENTS.md:873` describes GL sourcing.
- **Description:** Several active manuals contradict the manifest/current architecture despite extensive corpus gates.
- **Evidence:** Direct current-file reads. **Verified.**
- **Impact:** Operators can assert the wrong census or implement the wrong reporting model, weakening otherwise strong runbooks.
- **Severity:** **Low.**
- **Recommended fix:** Generate all current operational figures and Box-13 semantics from one concise source; archive historical addenda outside active setup paths.
- **Confidence:** **Verified.**

### LSG19-L02 — Assurance wording and commit traceability exceed the demonstrated evidence

- **Location:** README “Production Ready”/performance assurance areas; recent `Add files via upload` and `update session log` commit subjects.
- **Description:** Broad production/performance language coexists with NO-GO deployment evidence and unrun scale/restore tests. Recent history still contains non-descriptive commit subjects.
- **Evidence:** Direct source/history review; no scale or restore benchmark was run. **Verified for wording/history; performance remains Unverifiable.**
- **Impact:** Reviewers and operators may overestimate release readiness and struggle to trace critical schema/auth changes.
- **Severity:** **Low.**
- **Recommended fix:** Scope claims to named executed evidence and use conventional, behavior-specific commit messages for critical changes.
- **Confidence:** **Verified.**

### LSG19-L03 — The TOTP future-window availability fix does not cover step-up

- **Location:** `mfa_service.py:1008-1015` versus login’s `_replay_refused` at 909.
- **Description:** Login uses the new one-shot skipped-window predicate, but `step_up` still refuses every `matched <= last_used_counter` before `_record_success` can apply the exception.
- **Evidence:** Direct source comparison. **Reasoned**; no step-up clock-skew ceremony was run.
- **Impact:** After a +1 code is accepted, a legitimate current-window code can remain unavailable for up to one 30-second step during step-up, even though login handles it.
- **Severity:** **Low — bounded availability residual.**
- **Recommended fix:** Use `_replay_refused` consistently at every TOTP verification seam and add login, enrollment, and step-up future/current/replay tests.
- **Confidence:** **Reasoned.**

## Informational

### LSG19-I01 — myTax and Boxes 18–21 boundaries remain disclosure items, not new defects

- `FILED` remains a local declaration with an operator reference, not proof of IRAS submission. Keep the prepare-only label beside every filed badge.
- The all-zero Boxes 18–21 representation can be valid for non-IGDS filers. The older blanket “zeroed Box 18/20” concern should not be inflated without IGDS/approval context.

### LSG19-I02 — Live coverage property fix differs between live and HEAD

- Build `18d84a70` calls `settings_row.is_configured()` although the current model defines it as a property; HEAD removes the parentheses. A configured-org live read is therefore **Reasoned** to fail on the older build, while HEAD contains the fix and a regression test. This was not dynamically triggered and is not counted as a separate current-HEAD finding.

### LSG19-I03 — Positive controls independently observed

- Anonymous business API returned 401; random tenant access returned 403; attacker-origin CORS was refused while the real web origin was allowed.
- Explicit per-session logout behaved correctly; browser reload and logout also behaved correctly.
- Fresh journal min-lines, balance, period-window, one-replacement, and no-GUC RLS controls held under direct execution.
- Type/lint/unit/frontend production dependency gates completed successfully as listed above.

---

## 5. Prior-audit resolution matrix

Statuses mean: **Closed** — current source and/or executed evidence supports closure; **Partial** — material implementation landed but a root-cause residual remains; **Open** — the finding persists; **By design** — not a defect under the stated regulatory scope; **Not re-verified** — no fresh evidence is claimed.

| Root cause / prior family | Current status | Evidence and qualification |
|---|---|---|
| Published JWT signing key (all five reports) | **OPEN — LSG19-C01** | Fresh own-token HMAC match on live `18d84a70`. |
| Development serving/DEBUG/plain HTTP/cookies (all five) | **OPEN — H01** | Direct live responses and cookie attributes. |
| Shared Owner/MFA disabled (all five) | **OPEN — H02** | Live login and MFA status. |
| Same-second access cutoff residual | **Closed at source for new `tv` tokens** | `generate_tokens` stamps the current epoch; `CORSJWTAuthentication` exact-matches it. Live token carries `tv`. No security-event race was dynamically replayed. |
| Refresh successor-mint race | **Closed at source** | `AppUser.objects.select_for_update()` wraps cutoff/epoch read, predecessor blacklist, successor mint/outstand. Two-connection proof remains outstanding. |
| Access token survives logout | **Closed at source and Verified live** | `core.session_revoke` exists; explicit API logout revoked only the target lineage; the other session survived. Browser logout also cleared cookies and protected routes. |
| TOTP anti-replay, conditional recovery consumption, lock ladder | **Closed at source** | Conditional updates and row locks remain. No live ceremony was induced. |
| Legacy recovery-code offline brute-force risk | **Substantially closed** | 128-bit codes, legacy sibling revocation, optional HMAC pepper with production E100 gate. Production key custody was not inspected. |
| TOTP future-window availability | **Partial — L03** | Login has one-shot handling; step-up retains the old pre-check. |
| Settlement idempotency payload blindness | **Partial — M07** | Normal path has canonical request hash; race fallback bypasses the comparison. |
| Settlement one-active correction / double reversal | **Partial — M04** | Unique index blocked the second correction; opposite-type/extreme amount still committed. |
| Settlement declarations not cash/GL reconciled | **Partial — H06/M03** | Evidence links and separate cash states landed, but amount truth and tenant-safe DB linkage remain defective. |
| UEN squatting/permanent reservation/oracle | **Partial — M06** | Expiring claims, release, sweeper lock and neutral copy landed; statutory gate is optional/default-off and LEGACY remains an exception. |
| Break-glass self-review/re-review and create race | **Closed at source** | Self-review refusal, immutable first review, one-ACTIVE unique index. Independent operator-channel execution was not performed. |
| Storecove `legalEntityId` configuration gap | **Closed at source** | Provider-aware `is_configured` requires a numeric legal entity for Storecove; no live AP call was made. |
| Migration scripts/no durable rung history | **Partial — M08** | Environment-driven rung tools and history exist; fresh ledger holds five recent entries, not full migration/restore proof. |
| Dashboard revenue excludes OVERDUE and credit notes | **Closed at source** | `query_revenue_ytd` includes OVERDUE and subtracts SALES_CREDIT_NOTE. No new live FX/overdue fixture was created. |
| Overdue and missing GST deadlines | **Closed at source** | Unfiled lower bound removed; expected missing periods derived from frequency/registration. No live clock-travel test was run. |
| Header-only/all-zero journal entries | **Closed — Verified** | Direct SQL now rejects both at constraint firing. |
| Base/period/txid journal invariants | **Closed at source; balance/period re-executed** | Fresh schema contains the controls; unbalanced/out-of-period direct probes failed closed. Txid was not re-attacked this round. |
| Tax-code silent statutory PATCH | **Not re-verified this round** | Existing strict-immutability implementation remains; no shared tax code was mutated. |
| F7/F8 lifecycle and retained assets | **Closed at source; not re-executed** | Current lineage/tombstone, five-year F7 bound, and retained-asset compute/gates remain. No new statutory record was filed. |
| Unknown request fields / strict calculate serializer | **Closed at source** | Strict serializers and typed unknown-field refusal are present. Coverage has a new, separate validation gap (M01). |
| Login autocomplete and mobile UI | **Closed at source/browser** | Current autocomplete tokens remain; 375px and mobile keyboard journey passed. |
| Split-host reload and CORS | **Closed — Verified live** | Full reload remained on dashboard; attacker origin refused; real origin allowed. |
| InvoiceNow purchases/non-Peppol/coverage/C5 | **OPEN / materially incomplete — H03/H04/H05/M01/M02/M05** | Table/UI/manual declaration exist, but automatic wiring, correct deadline/scope, evidence integrity and accredited activation proof are missing. |
| Boxes 18–21 all-zero escape | **BY DESIGN for non-IGDS** | Do not treat as a defect without IGDS context. |
| Health detail disclosure | **Closed for reviewed body** | Public health contains only status/database/version/short build SHA. |
| Public throttling | **Not re-verified** | No high-volume login burst was attempted; older reports conflict by build/proxy posture. |
| Security notifications | **Not re-verified** | No real mailbox was available; console/eager development delivery is not user-effective proof. |
| Dependency health | **Frontend production: Verified zero audit findings; backend: Not re-verified** | No claim is made about Python dependencies from the frontend result. |
| Scale/performance/restore | **Not re-verified** | No benchmark or restore drill; README numeric performance claims are not certified. |

**Overall prior-audit verdict:** substantial remediation is real, especially schema, journal, token epoch/refresh, per-session logout, frontend UX, UEN/break-glass mechanisms, and focused GST lifecycle work. A blanket “all findings closed” statement remains unsupported. Public containment, InvoiceNow correctness/scope, settlement evidence truth, and several direct-write/validation edges remain release blockers.

---

## 6. Executed live E2E matrix

### 6.1 API and security posture — build `18d84a70`

| ID | Scenario | Observed result | Verdict |
|---|---|---|---|
| E01–E02 | HTTPS `/health/` and `/api/v1/health/` | Both 200: healthy, connected, version 1.0.0, build `18d84a70` | **PASS** |
| E03 | Plain HTTP health | 200, no HTTPS redirect | **FAIL — H01** |
| E04 | Public web | Development markers and source paths; enforced CSP present | **FAIL — H01** |
| E05 | Anonymous `/auth/me/` | 401 | **PASS** |
| E06–E07 | Unknown API route and admin login | DEBUG HTML 404; admin 200 | **FAIL — H01** |
| E08 | CORS | Attacker origin refused; real web origin allowed | **PASS** |
| E09 | Own token metadata/HMAC | HS256, 3600s, `sid` + `tv`; published-candidate signature match | **FAIL — C01** |
| E10 | Cookie attributes | Refresh HttpOnly/Lax, hint domain-scoped/Lax; both non-Secure | **FAIL — H01** |
| E12 | Shared MFA state | Disabled, no pending enrollment | **FAIL — H02** |
| E14 | Random tenant UUID | 403 | **PASS** |
| E18 | Canonical coverage read | Zero rows/all-zero totals | **FINDING — H04** |
| E19–E20 | Disposable org and Q4 return | Created; filing due 2027-01-31 | **PASS** |
| E21 | Coverage deadline | Stored 2026-11-15 instead of filing due 2027-01-31 | **FAIL — H03** |
| E22 | Invalid declaration channel | HTTP 500 `internal_error` | **FAIL — M01** |
| E23 | 2020 document in 2026 return | HTTP 201 accepted | **FAIL — M01** |
| E24 | Timestamp without evidence ref | `SUBMITTED` | **FAIL — M02** |
| E25 | Synthetic org cleanup | HTTP 204 | **PASS** |
| Explicit logout | Two independent API-client sessions | Target access/refresh 401; other access 200; second logout 200 | **PASS** |

### 6.2 Real Chromium journeys

| ID | Journey | Observed result | Verdict |
|---|---|---|---|
| B01 | Credential login | Reached `/dashboard/` | **PASS** |
| B02 | Full page reload | Stayed `/dashboard/` | **PASS** |
| B03 | Main routes | Invoices, reports, banking, ledger, contacts, settings rendered real content | **PASS** |
| B04 | GST F5 tab | Tab found and activated | **PASS** |
| B05 | 375×812 viewport | `scrollWidth == clientWidth == 375` | **PASS** |
| B06 | Mobile navigation | Menu opened, Invoices link visible, Escape sent | **PASS** |
| B07 | UI logout | Returned to login; refresh and hint cookies cleared | **PASS** |
| B08 | Protected route after logout | Returned to login | **PASS** |
| B09 | Runtime errors | Zero `pageerror`; zero non-HMR API 5xx | **PASS** |

The blocked Cloudflare analytics beacon and failed development HMR WebSockets were classified as development/deployment evidence, not functional application errors.

---

## 7. Review-dimension coverage and pre-mortem

| Dimension | Assessment |
|---|---|
| Correctness | Strong journal/session/frontend improvements; InvoiceNow deadline/wiring and settlement evidence semantics contain release-significant defects. |
| Security | Public signing key and development/shared-Owner posture dominate. CORS, RLS no-GUC, epoch, refresh lock, and per-session logout are meaningful defence layers, not a cure. |
| Data integrity | Fresh-load catalog is coherent and several backstops held under attack. Cross-tenant evidence links and correction shape remain open. |
| Error handling | Many typed domain refusals work; coverage malformed input reaches `internal_error`, proving the new surface did not inherit the older validation discipline. |
| Performance | Not measured at scale. Existing numeric cache/query/response claims are not certified. No unbounded-list regression conclusion is made from the small demo. |
| Testing | 1,343 frontend tests independently passed. New coverage tests exercise the builder directly but miss its missing production caller, real deadline, malformed HTTP inputs, and classification breadth. Backend totals were not independently run. |
| Maintainability | Service seams and regression culture are substantial. Oversized narrative docs, stale active manuals, and duplicated status claims continue to obscure the operational truth. |
| Dependency health | Production npm audit was zero in this run. Python dependency health was not independently scanned. |
| Regulatory compliance | F5/F7/F8 and record-retention work remains substantial. InvoiceNow scope/deadline/evidence is not production-ready; myTax remains manual; optional UEN policy needs production enforcement. |

### Pre-mortem

1. **Malformed/malicious input:** coverage enum/date/decimal/period inputs need boundary validation and fuzz tests; token `tv`/`sid` handling should remain fail-closed on all business views.
2. **Concurrency:** use real two-connection tests for refresh/security-event races, idempotency fallback, settlement correction/linkage, UEN expiry, and break-glass creation. A mocked `IntegrityError` is not concurrency proof.
3. **Scale:** coverage materialisation can scan all period transmissions/documents; test >100k documents/ledger lines, queue drain, query plans, and bounded paging before performance claims.
4. **Partial network failure:** AP/SMTP timeout, 429, malformed acknowledgement, duplicate retry, and dead-letter behavior need sandbox failure injection. Console email and local FILED status are not delivery evidence.
5. **Empty/null/legacy data:** DELIVERED without IRAS ID, pre-rung NULL request hashes, LEGACY UEN claims, pre-declaration filings, and missing coverage rows need explicit migration/read oracles.
6. **Upgrade failure:** test each rung on a held volume, both databases, failure mid-rung, checksum drift, restore, and application-role negative SQL. A fresh schema and object count are insufficient alone.
7. **Secret disclosure:** rotate JWT/MFA/AP keys and revoke sessions before relying on logs/backups. Keep raw tokens and recovery artifacts out of audit evidence.
8. **Regulatory change:** maintain versioned IRAS fixtures and review dates. The current IRAS page already contains later-phase changes; “2026 compliant” is not a durable unqualified badge.

---

## 8. Prioritized remediation and acceptance gates

### P0 — containment and key custody

- Gate/withdraw public hosts; rotate JWT/MFA/AP keys; revoke sessions; replace the shared Owner; move to production serving and HTTPS-only cookies/transport.
- **Accept:** no published candidate validates an own-token signature; old sessions fail; no dev chunks/DEBUG/admin; HTTP redirects; Secure cookies; distinct MFA-backed identities; real notification delivery.

### P1 — InvoiceNow statutory correctness

- Wire automatic materialisation; implement actual-filing/filing-due deadlines; derive scope/exclusions; require evidence; add strict validation and period checks; preserve transmission/manual evidence; verify C5 and directory activation in an accredited sandbox.
- **Accept:** source-created sales, purchases and non-Peppol documents appear without direct builder calls; mixed tax/exclusion fixtures reconcile; malformed inputs return typed 400s; no evidence-free SUBMITTED; accredited AP evidence proves timely coverage.

### P1 — settlement financial evidence

- Reconcile actual cash amounts/direction; enforce tenant-composite links and correction invariants; compare fingerprints in the race fallback.
- **Accept:** underlinked cash cannot read CASH_RECONCILED; cross-tenant evidence fails as app role; wrong-type/amount correction fails; concurrent same-key changed payload cannot return stale success.

### P2 — governance and MFA finish

- Enforce verified-UEN policy in production with bounded reviewed exceptions; apply skipped-window logic to all TOTP seams; validate real key custody and notification delivery.
- **Accept:** PENDING cannot file/transmit in production; no current-window step-up lockout; concurrent TOTP/recovery tests pass without sleeps; notifications reach a real mailbox without secrets.

### P2 — migration and independent release evidence

- Complete rung history and numeric ordering; run fresh PG16/17, held-volume, restore, concurrency, load, backend matrix, full 86-spec E2E, RLS smoke, Ruff/mypy/pip-audit, and AP failure tests.
- **Accept:** raw complete logs with no unexplained skips; every Critical/High finding has executed closure evidence; deferred rows have an owner, risk acceptance, and expiry.

---

## 9. Final determination

**The public mirror is NO-GO for real credentials, customer data, statutory books, production filing, or mandatory InvoiceNow reliance. Restrict it to a contained synthetic demonstration.**

**The schema itself has no fresh-load or reviewed catalog regression at v1.2.87.** The direct SQL probes validate important new controls, and the MFA/session and frontend remediations are substantive. Nevertheless, the schema still permits two invalid evidence shapes, and fresh-load success does not prove held-volume upgrade or restore safety.

**The five prior reports are substantially but not completely resolved.** The correct current statement is not “all findings closed”: public key/development/shared-Owner risks remain directly verified; InvoiceNow has new release-blocking correctness and wiring gaps; settlement remains partially declarative; and several concurrency, policy, migration, and documentation residuals persist.

The defensible release statement is:

> LedgerSG v1.2.87 loads cleanly on PostgreSQL 17.12 and contains substantial, independently confirmed schema, journal, authentication, and frontend improvements. The public deployment remains development/demo-grade with a live published-key signature match. InvoiceNow and settlement are not yet reliable statutory/cash evidence systems. Production use remains blocked by LSG19-C01 and LSG19-H01–H06, with the named medium-severity residuals requiring remediation or explicit risk acceptance.

---

## Appendix A — decisive source and evidence locations

- `apps/backend/database_schema.sql` v1.2.87, especially lines 9769–10100 and 12418–12640.
- `apps/backend/apps/core/authentication.py:88-175`.
- `apps/backend/apps/core/services/auth_service.py:410-468, 690-768, 944-1077`.
- `apps/backend/apps/core/services/mfa_service.py:266-333, 423-615, 864-1043`.
- `apps/backend/apps/core/services/filing_break_glass_service.py:361-400`.
- `apps/backend/apps/gst/services/return_service.py:4250-4936`.
- `apps/backend/apps/peppol/services/coverage_service.py` (full 350-line module).
- `apps/backend/apps/peppol/models.py:193-271, 286-386`.
- `apps/backend/apps/peppol/views.py:306-417`.
- `apps/backend/tests/peppol/test_coverage_service_p249.py` and `test_coverage_view_p249.py`.
- `docker/{README.md,run_z_sandbox_tests.sh,z-sandbox-tests-execution_SKILL.md,env_settings_explained.md,z_sandbox_last_refresh_summary.md}`.
- IRAS primary source: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`.

## Appendix B — confidence summary for major claims

| Claim | Label |
|---|---|
| v1.2.81 and v1.2.87 fresh-load successfully on PG17.12 | **Verified** |
| No reviewed dropped column or audit action between those versions | **Verified** |
| Journal min-lines/balance/period and second-reversal controls hold | **Verified** |
| Opposite-type/extreme correction and cross-tenant journal link commit | **Verified** |
| Live own-token signature matches published candidate | **Verified** |
| Public development/plaintext/shared-MFA-less-Owner posture | **Verified** |
| Live coverage deadline, 500, out-of-period and evidence-free submission defects | **Verified** |
| Automatic coverage builder has no production caller | **Verified at source** |
| `CASH_RECONCILED` can overstate actual linked cash | **Reasoned** |
| Step-up skipped-window residual | **Reasoned** |
| Idempotency race fallback mismatch | **Reasoned** |
| Current live behavior equals every HEAD-only fix | **Not claimed** |
| Full backend matrix, held-volume upgrade, restore, accredited AP and real MFA ceremonies | **Unverifiable in this round** |
