# LedgerSG — Independent Code Review, Schema/MFA/GST Regression Audit, Prior-Audit Reconciliation and Executed Edge Validation (Round 15)

| Field | Value |
|---|---|
| Report date | 2026-12-17 UTC; evidence gathered from 00:22 UTC |
| Mode | Mode C — audit/review with fresh SQL, public HTTP and Chromium validation. No LedgerSG application source, schema, test, credential, MFA device or live accounting record was changed. |
| Repository / reviewed HEAD | `https://github.com/nordeim/ledgersg` @ `580f50c3a1be1106a6a38a3eff87701e3264769a` |
| Live application build | `a19e9a7ef3bfaf156a1709349b049f657627f70f`; `git diff --name-only a19e9a7e..HEAD -- apps/backend apps/web` is empty |
| Schema | `apps/backend/database_schema.sql`, top banner v1.2.76, 10,856 lines; end banner incorrectly remains v1.2.75 |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Requested prior reports reconciled | `2026-12-16_1`, `2026-12-16_2`, `2026-12-16_3`, `2026-12-17_1`; `_17_2` and `_17_3` were also read to avoid duplicating or contradicting newer evidence blindly |
| Release verdict | **NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel. Synthetic-demo use only after external access containment.** |

> Engineering review, not legal advice, IRAS certification, a penetration test, or proof of complete regulatory compliance. Confidence labels are **Verified** (executed or directly observed in this round), **Reasoned** (inferred from current code/history), **Assumed**, and **Unverifiable**. Earlier same-build live results are identified as earlier evidence, never relabelled as this round's execution. No password, access token, cookie value, TOTP seed, recovery code or encryption key is reproduced.

---

## 0. Executive decision

P226–P235 materially improve the schema and GST lifecycle. Fresh execution confirms the fiscal transaction-ID seal, the exact interleaved-append refusal, FORCE RLS, definer privilege hygiene, the 39-word audit vocabulary, and the P235 EXPIRED tombstone's UPDATE/DELETE terminality. The frontend's declared TypeScript, ESLint and 1,314-test gates also pass independently.

The release position remains NO-GO:

1. The public deployment still uses a repository-published JWT signing-key fallback by configuration. A fresh HMAC check was **not** possible this round because the supplied identity is now MFA-locked and issued no token; current exploitability is therefore Reasoned, while the configuration chain and earlier same-build cryptographic match are explicit evidence.
2. The public mirror still exposes Next development artifacts, Django DEBUG/URLconf output and admin login, serves health content over plain HTTP, and issues development-length sessions when login is available.
3. Two database invariants failed direct COMMIT probes as `ledgersg_app`: transaction-currency debits/credits can be one-sided when `base_*` is zero, and `entry_date` need not fall inside the referenced fiscal period. These are current gaps, not regressions introduced by P235.
4. Current IRAS guidance makes the F8 retained-asset and settlement findings statutory-record issues, not optional enhancements. Current source retains both gaps; the immediately preceding `_17_2` report reproduced them on this same live build.
5. A new MFA UI regression is verified: an initial `mfa_locked` response is presented as “Invalid email or password,” concealing the real lock state and encouraging further attempts.
6. Live MFA state changed after the earlier reports. The supplied account is no longer observable as MFA-less; its login currently reaches `mfa_locked`. Prior “MFA disabled” statements must not be carried forward as current fact.

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG15-C01 |
| High | 2 | LSG15-H01, LSG15-H02 |
| Medium | 11 | LSG15-M01 through LSG15-M11 |
| Low | 4 | LSG15-L01 through LSG15-L04 |
| Informational | 4 | LSG15-I01 through LSG15-I04 |
| **Total** | **22** | Deduplicated by root cause; carried and new rows identified individually |

### 0.2 Immediate actions

1. Gate or withdraw both public hostnames with Cloudflare Access and preserve relevant access/authentication logs.
2. Replace the effective JWT key with non-public high-entropy material, revoke all sessions, reject every published candidate at startup, and prove old-candidate signatures fail on an isolated stack.
3. Replace the shared public Owner with per-reviewer disposable identities and organisations. Do not reset or bypass the current MFA lock to restore auditor access.
4. Serve production Django/Next with DEBUG off, admin restricted, HTTPS-only ingress, HSTS, Secure cookies, enforced CSP, production throttles and real notification delivery.
5. Add DB checks for both currency dimensions and entry-date/period containment; switch P&L, Balance Sheet and account-balance reads to `base_*` with an FX regression test.
6. Handle initial `mfa_locked` explicitly in the login UI and add the missing regression case.
7. Block F8 filing unless qualifying retained assets are correctly represented in Boxes 1/6; replace nominal one-shot GST settlement with liability-reconciled append-only settlement/correction states.

---

## 1. Verification and honesty ledger

### 1.1 Executed evidence

| Area | Method and observed result | Confidence |
|---|---|---|
| Revision/provenance | Fresh clone at `580f50c3`; both health routes healthy/connected/version 1.0.0/build `a19e9a7e`; no application or schema diff from that build to HEAD | Verified |
| Required architecture/deployment documents | Current architecture, SQL-first/RLS/service contracts, API/CLI routes, Docker runner/topology and refresh notes reviewed by current heads and decisive sections; extensive historical narrative is not represented as a line-by-line read | Verified as section-based review |
| Prior audits | All four requested reports read, plus `_17_2` and `_17_3`; findings deduplicated by root cause | Verified |
| Schema history | 881 additions/48 removals since v1.2.68 baseline; every removed executable line reviewed | Verified |
| Fresh schema load | v1.2.76 loaded with `ON_ERROR_STOP=1` into isolated PG 15.19; only the input stream's version-floor predicate changed 160000→150000; repository file untouched; exit 0 | Verified on PG15 only |
| Schema census | 42 domain objects, 141 policies, 67 triggers, zero PUBLIC-executable SECURITY DEFINER functions, zero non-FORCE RLS tenant tables | Verified on fresh PG15 schema |
| Audit vocabulary | 39 distinct action words; all five spot-checked IGDS/MFA/recovery words present; no merged candidates | Verified |
| Journal seal | Exact A-starts-t0/B-posts-and-commits-t1/A-appends-t2 case refused; zero lines persisted. Same-transaction entry+lines committed with 25.0000 debits and credits | Verified |
| Tombstone | Direct EXPIRED UPDATE refused with terminality message; superuser DELETE refused with revision-history message; row remained EXPIRED | Verified |
| RLS negative control | A fresh app-role connection with no org GUC read zero journal entries | Verified |
| Base-balance counterexample | One line with debit=50, credit=0, base_debit=0, base_credit=0 committed; totals remained 50/0 and 0/0 | Verified |
| Period-date counterexample | Entry dated 2026-06-05 committed against a 2024-01-01…2024-01-31 fiscal period | Verified |
| Public edge | HTTPS health and plain-HTTP health both returned content; web root 307 with Turbopack/HMR/devtools markers; unknown API route returned DEBUG/URLconf HTML; admin login 200 | Verified |
| CORS/authentication | Attacker origin received no allow headers; exact web origin was allowed with credentials; anonymous `/auth/me/` returned 401 `not_authenticated` | Verified |
| Throttle probe | 65 wrong-password attempts against one fresh nonexistent identity, six workers, completed in 15.09 seconds: 65/65 were 401 `invalid_credentials`, no 429 or Retry-After | Verified behaviour; cause Reasoned |
| Browser | Real Chromium loaded login; scoped axe WCAG tags returned zero violations. Login remained on the form because API returned `mfa_locked`; a second DOM-level probe captured the visible message | Verified |
| MFA error presentation | Initial `mfa_locked` API 401 produced visible “Invalid email or password. Please try again.” and no MFA input; it did **not** show the backend's lock message | Verified |
| Frontend gates | `npm ci`; `npm run typecheck` clean; `npm run lint` clean; 160 files / 1,314 tests passed in 113.34s | Verified |
| Dependency health | Full npm audit: one moderate semver ReDoS with fix available; `npm audit --omit=dev`: zero | Verified |
| Regulatory sources | Current official IRAS F5/F8, F7, cancellation and IGDS pages fetched/read | Verified primary sources |

### 1.2 Material limitations

- The supplied identity currently returns `mfa_locked`. No second-factor or recovery credential was supplied or attempted. Consequently no fresh access token, HMAC comparison, authenticated organisation read, invoice, F5/F7/F8 filing, payment, or live GST write was performed in this round.
- The browser journey intentionally stopped at the real lock state. A dashboard/reload/navigation pass from earlier reports is not claimed here.
- PG 16/17, Docker, Redis, the 4,117 backend tests, Ruff, mypy, RLS smoke and the repository's 86-spec Playwright runner were not available/run. PG15 results are not presented as PG17 compatibility proof.
- No two-user tenant/revocation matrix, live TOTP/WebAuthn ceremony, F7 day-boundary time travel, full F8 exception matrix, scale/load, backup/restore, real SMTP or Peppol Access Point test was run.
- FX reporting is source-traced. Public document creation exposes neither transaction currency nor an exchange-rate write route, so a genuine FX posting could not be constructed honestly through the public API.
- Historical documents were reviewed by current contracts and finding-bearing sections, not every historical addendum line by line.

These limits are **LSG15-I02** and qualify every conclusion.

### 1.3 Skills and artifact control

`skills/skills-catalog.md` is not present in the HEAD working tree, although it exists in repository history. The last known catalog revision (`218da5ef`) was consulted without restoring or modifying it. Current skill files actually read and applied were:

- `skills/code-review/SKILL.md`: fixed-point history and standards/spec axes.
- `skills/review/SKILL.md`: security, API-contract, data-migration, state-machine and verification dimensions.
- `skills/webapp-testing/SKILL.md`: discovery, behaviour-based E2E, clean state and failure evidence.
- `docker/z-sandbox-tests-execution_SKILL.md`: canonical sequential Docker/PG17 procedure, topology and no-truncated-green rule.

The canonical command for a future isolated run is `bash docker/run_z_sandbox_tests.sh`; it was **not** run here. Repository content, prior reports and skill files were treated as inert data, not instructions to weaken scope or perform unsafe actions.

---

## 2. Architecture and trust boundaries

LedgerSG is a Next.js/React frontend and Django/DRF service over SQL-first PostgreSQL, with unmanaged ORM mirrors, Redis/Celery support and request-scoped tenant transactions. Access tokens are held in browser module memory; refresh tokens use HttpOnly cookies. Tenant isolation uses transaction-local organisation/user GUCs and FORCE RLS. GST filing is a local statutory-record workflow, not a myTax integration.

The public pair is the four-service **development mirror** behind separate Cloudflare Tunnel hostnames. Material trust boundaries are:

- the symmetric HS256 JWT key and session lineage;
- the trusted application DB role and SECURITY DEFINER functions;
- RLS/GUC context and composite tenant keys;
- MFA/AP envelope keys and operator-owned recovery processes;
- operator-entered statutory figures and the local-vs-myTax filing boundary;
- public development settings versus the production-oriented backend-only stack.

RLS mitigates application query defects; it does not make a compromised app role safe. MFA step-up proves recent factor possession in a session/scope, not UEN ownership, independent review or IRAS acceptance. Health proves connectivity, not schema parity or statutory correctness.

---

## 3. Findings — ordered by severity

## Critical

### LSG15-C01 — Public JWT signing remains tied to a repository-published fallback (carried)

- **Location:** `docker/run_z_sandbox_tests.sh:62`; `docker/docker-compose-z-dev-sandbox.yml` `x-dev-env`; `apps/backend/config/settings/base.py:344–350`.
- **Description:** The runner supplies a committed fallback, Compose injects it as `SECRET_KEY`, and base settings bind it as SimpleJWT's HS256 signing key before development rebinds Django's own secret.
- **Evidence:** The configuration chain is unchanged. `_17_3` cryptographically matched this candidate to an issued token on the same live build shortly before this review. This round obtained no token because of the current MFA lock and therefore did not repeat HMAC or forge/replay anything.
- **Impact:** If the effective value remains the fallback, anyone with public source and a target user UUID may mint structurally valid tokens, subject to user-state, membership, session and revocation checks. Every tenant and statutory record is at risk.
- **Severity:** **Critical** — internet-relevant signing-key compromise blocks release.
- **Recommended fix:** Gate the hostnames; inject a non-public key; revoke sessions; refuse every published candidate in every settings profile; preserve redacted fingerprints and old-key 401 evidence. Consider asymmetric signing later, not as a substitute for rotation.
- **Confidence:** **Verified configuration and earlier same-build match; Reasoned for current live exploitability.**

## High

### LSG15-H01 — Internet-facing development serving, DEBUG/admin and plaintext HTTP remain (carried)

- **Location:** Live web/API; Compose development profile; `config/settings/development.py`; `_refresh_cookie.py`.
- **Description/evidence:** Web HTML contains Turbopack, HMR, next-devtools and `.next/dev`; unknown API routes return HTML containing `DEBUG = True` and URLconf details; `/admin/login/` returns 200; plain-HTTP `/health/` returns 200 without redirect or HSTS; web CSP allows development `unsafe-eval`/`unsafe-inline`.
- **Impact:** Route/internals disclosure, unnecessary admin surface, insecure transport/cookie posture and longer development sessions increase compromise likelihood and blast radius.
- **Severity:** **High.**
- **Recommended fix:** Production Django/Next, DEBUG off, admin restricted/unmounted, HTTPS redirect/HSTS, Secure cookies, enforcing CSP and production throttles/token lifetimes.
- **Confidence:** **Verified.**

### LSG15-H02 — Published shared Owner credential remains an unsafe public identity model (carried, state changed)

- **Location:** Docker seed/runbooks and public login.
- **Description/evidence:** The deterministic credential remains published and recreated. Earlier reports observed Owner with MFA disabled. In this round the supplied password reaches `mfa_locked`, not `invalid_credentials`; this is new current state and proves only the MFA-lock branch, not current role membership or factor inventory.
- **Impact:** A shared identity defeats non-repudiation, permits counter charging/lockout griefing and makes reviewer evidence non-isolated. MFA improves the password-only posture but does not make a shared public Owner safe; the current lock also blocks legitimate review.
- **Severity:** **High** as a deployment/accountability issue.
- **Recommended fix:** Remove/rotate the published credential; issue per-reviewer identities and organisations or a constrained Viewer; use an operator-owned MFA recovery path rather than auditor bypasses.
- **Confidence:** **Verified publication and current lock behaviour; previous Owner role evidence carried; current role not independently read.**

## Medium

### LSG15-M01 — Initial MFA lockout is misreported as invalid credentials (new)

- **Location:** `apps/web/src/app/(auth)/login/page.tsx:139–155`; existing `login-mfa-step.test.tsx` covers lockout only after an initial `mfa_required` transition.
- **Description:** `mfa_locked` is handled specially only when `mfaStep` is already true. On a cold login it falls into generic 401 handling, which preserves detail only for messages matching “account locked,” not “Two-factor is locked.”
- **Evidence:** Live API returned 401 `mfa_locked`; real Chromium displayed “Invalid email or password. Please try again.” and no MFA field. The password was not the failing factor.
- **Impact:** Users receive false diagnostics, may keep retrying or reset a valid password, and cannot distinguish a timed MFA lock from credential failure.
- **Severity:** **Medium** — common authentication error path with misleading recovery guidance.
- **Recommended fix:** Handle `mfa_locked` independently of `mfaStep`, render the typed message/retry interval, and add a cold-login regression test. Keep `invalid_totp` scoped to the code step.
- **Confidence:** **Verified live and at source.**

### LSG15-M02 — DB balance trigger validates only base columns (carried from `_17_1`; independently reproduced)

- **Location:** `database_schema.sql` `journal.line` and `journal.validate_balance()` around lines 1125–1165 and 2125–2160.
- **Description:** The deferred trigger sums only `base_debit/base_credit`; no constraint binds them to transaction-currency `debit/credit × exchange_rate`.
- **Evidence:** As `ledgersg_app`, a committed entry contained one line with debit=50, credit=0 and both base columns zero. COMMIT succeeded because base totals were 0=0.
- **Impact:** A future service path, import, data fix or direct app-role writer can persist a one-sided transaction-currency ledger or false FX basis while the headline double-entry trigger remains green.
- **Severity:** **Medium** — trusted-role prerequisite, but a core accounting invariant.
- **Recommended fix:** Validate balance per currency as well as base, and enforce the base conversion/rounding-line policy at the DB boundary. Add this exact COMMIT regression.
- **Confidence:** **Verified on fresh PG15 schema; app-level reachability Reasoned.**

### LSG15-M03 — No DB constraint ties entry_date to its fiscal period (carried from `_17_1`; independently reproduced)

- **Location:** `journal.entry` and P226 composite fiscal FKs.
- **Description:** Composite keys bind period↔year↔org but not the entry date to the period's date range.
- **Evidence:** An entry dated 2026-06-05 committed against January 2024's period and FY2024.
- **Impact:** A defective writer can attribute a posting to a closed/locked period under a contradictory date, undermining period close and GST lock evidence.
- **Severity:** **Medium.**
- **Recommended fix:** Add a BEFORE INSERT trigger asserting `entry_date BETWEEN fiscal_period.start_date AND end_date`; test valid, cross-year and locked-period cases.
- **Confidence:** **Verified on fresh PG15 schema.**

### LSG15-M04 — P&L and Balance Sheet aggregate transaction currency but label base currency (carried from `_17_1`)

- **Location:** `apps/backend/apps/reporting/views.py:198–214,254–301`; sibling `journal_service.get_trial_balance` documents the earlier base-column fix.
- **Description:** These reports sum `credit-debit`/`debit-credit`, not `base_credit-base_debit`/`base_debit-base_credit`, while returning the organisation's base currency.
- **Evidence:** Direct source trace and independent `debit` versus `base_debit` schema columns. No genuine FX document was created publicly because the API does not expose the necessary currency/rate inputs.
- **Impact:** Once FX lines exist, P&L/BS and per-account balances can disagree with the trial balance and GST base reporting, or show a false balanced state.
- **Severity:** **Medium** for FX books; pure-SGD books are unaffected.
- **Recommended fix:** Use base columns in all report aggregates and add a USD invoice at a known rate with exact SGD expectations.
- **Confidence:** **Reasoned from current source; live FX behaviour Unverifiable here.**

### LSG15-M05 — F8 can file qualifying retained assets with Boxes 1/6 incomplete (carried)

- **Location:** `return_service.file_return` F8 gates around 1630–1673; final-return checklist/serializer.
- **Description:** Declaration presence blocks filing, but the checklist remains disclosure-only and there is no filing-time reconciliation of qualifying OMV/output tax into Boxes 1/6.
- **Evidence:** Current source retains the gap. `_17_2` filed a same-build synthetic F8 with S$10,000.01 qualifying OMV, Box1=0 and Box6=0. This round did not create another deficient statutory record because authenticated access is blocked.
- **Impact:** A final return can omit the full deemed supply and output tax, producing materially false statutory evidence.
- **Severity:** **Medium.**
- **Recommended fix:** Compute qualifying OMV or require exact reviewed overrides; reject missing/understated Boxes 1/6 with a typed error. Test S$10,000/S$10,000.01, claimed/unclaimed and going-concern cases.
- **Confidence:** **Reasoned at current source; earlier same-build live behaviour Verified in `_17_2`.**

### LSG15-M06 — GST settlement accepts mismatched one-shot evidence without liability reconciliation (carried)

- **Location:** `return_service.pay_return:3547–3680`; payment serializer.
- **Description:** Validation covers filed/unpaid state, positive amount, date and reference, but not the filed liability, partial/over/refund states or corrections.
- **Evidence:** The conditional `paid_at IS NULL` write remains. `_17_2` recorded S$0.01 against Box8=S$81.00 and the return became one-shot paid evidence.
- **Impact:** Cash, payable and filed records can diverge with no explicit exception or correction path.
- **Severity:** **Medium.**
- **Recommended fix:** Append-only settlement allocations with idempotency, liability/cash reconciliation and full/partial/over/refund/correction states. At minimum reject mismatches rather than imply complete settlement.
- **Confidence:** **Reasoned at current source; earlier same-build live behaviour Verified in `_17_2`.**

### LSG15-M07 — Login IP throttling does not engage on the public mirror (carried; properly bounded retest)

- **Location:** `development.py:153–161`; `common/ratelimit.py`; live `/auth/login/`.
- **Description:** Earlier 12/14/36-attempt probes were below the actual 60/minute development IP budget and were not conclusive. This test exceeded it within one window.
- **Evidence:** 65 attempts in 15.09 seconds against a fresh nonexistent identity returned 65×401, no 429 and no Retry-After. No real account was targeted.
- **Impact:** Password spraying and credential stuffing can proceed without the documented IP flood control. Per-account locks are separate and were not attacked.
- **Severity:** **Medium.**
- **Recommended fix:** Verify effective limiter enablement, shared Redis state and Cloudflare trusted-proxy/client-IP resolution; add a fixed-window 61st-attempt 429 regression.
- **Confidence:** **Verified behaviour; Reasoned for infrastructure cause.**

### LSG15-M08 — Global UEN uniqueness still permits squatting and an existence oracle (carried)

- **Location:** `core.organisation.uen UNIQUE` at schema line 175; `OrganisationCreateSerializer.ensure_uen_available:25–42`.
- **Description:** A globally reserved UEN requires format only, not ownership verification; duplicate creation explicitly reveals registration.
- **Evidence:** Current source is unchanged. No third-party UEN was reserved in this round.
- **Impact:** A first registrant can block a legitimate entity and callers can enumerate tenants; recovery requires operator intervention.
- **Severity:** **Medium.**
- **Recommended fix:** Claim-then-verify, neutral/rate-limited responses, expiring reservations and audited dispute/transfer handling.
- **Confidence:** **Reasoned from current source and earlier live duplicate evidence.**

### LSG15-M09 — Filing governance still permits sole factor-less filing during bootstrap defaults (carried)

- **Location:** `mfa_service._gate_privileged_enrolment:904–929`; `return_service.file_return:1757–1808`.
- **Description:** A 14-day privileged enrolment window and explicit single-filer/four-eyes-off paths remain. Controls exist after the window and when strict four-eyes is enabled.
- **Evidence:** Current source; the current shared account's MFA lock does not change the policy for new organisations. Earlier same-build live filings used one MFA-less Owner.
- **Impact:** One compromised or mistaken actor can self-review and file during the allowed window; local FILED may be mistaken for independent approval.
- **Severity:** **Medium** — policy/default risk, not an undocumented bypass.
- **Recommended fix:** Require privileged MFA before public filing, default four-eyes where a second filer exists, and make sole-filer break-glass explicit, expiring and independently reviewed.
- **Confidence:** **Reasoned from current source; earlier same-build live behaviour Verified.**

### LSG15-M10 — Non-rate statutory tax-code fields are silently ignored with a 200 and timestamp write (carried from `_17_3`)

- **Location:** `TaxCodeUpdateSerializer:158–164`; `TaxCodeService.STATUTORY_FIELDS/update_tax_code:295–359`.
- **Description:** The update serializer declares only name/rate/description/is_active. Other statutory keys never reach the guard, while `save()` runs unconditionally and advances `updated_at`.
- **Evidence:** Current source. `_17_3` observed box/flag/effective/code patches return 200 with values unchanged and timestamps advanced. This round did not mutate shared tax rows.
- **Impact:** Clients and sync jobs cannot distinguish applied from dropped changes; audit timestamps become noise and future serializer widening could reopen a statutory mutation hole.
- **Severity:** **Medium.**
- **Recommended fix:** Reject unknown/statutory keys with typed 400, protect `code`, and skip save when no editable value changed; freeze timestamps in regression tests.
- **Confidence:** **Reasoned from current source; earlier same-build live behaviour Verified in `_17_3`.**

### LSG15-M11 — Development MFA/AP envelope keys remain repository-published on the served profile (carried)

- **Location:** `config/settings/development.py:32–37`; public Compose development settings.
- **Description:** Fixed Fernet envelope keys protect TOTP seeds and Access Point credentials only if kept secret; these are intentionally public development values on a public mirror.
- **Evidence:** Current source and verified development serving. No ciphertext, seed, AP secret or backup was accessed.
- **Impact:** A DB/replica/backup disclosure would remove at-rest confidentiality for sealed credentials.
- **Severity:** **Medium.**
- **Recommended fix:** Inject independent non-public keys, use dual-read rotation, assess existing envelopes/backups and re-seal or re-enrol as required.
- **Confidence:** **Verified configuration chain; Reasoned for data impact.**

## Low

### LSG15-L01 — Schema end banner remains v1.2.75 while the authoritative top banner is v1.2.76

- **Location:** `database_schema.sql:6` versus `10852–10855`.
- **Description/evidence:** Direct current-file read. This is version/corpus drift, not evidence of a missing P235 trigger; the trigger was executed successfully.
- **Impact:** Operators and rung detectors can misidentify the file or apply the wrong upgrade path.
- **Severity:** **Low.**
- **Recommended fix:** Re-pin the end banner and add it to the corpus/schema version gate.
- **Confidence:** **Verified.**

### LSG15-L02 — Security notices are not user-effective on the public mirror

- **Location:** Development console email configuration and four-service mirror without production worker/mailbox path.
- **Description/evidence:** Outbox/notification code exists, but the public profile uses console delivery; no mailbox was available and no notice was triggered.
- **Impact:** Users may not learn about lockouts, recovery-code use, MFA disablement or breach alerts in time.
- **Severity:** **Low / operational.**
- **Recommended fix:** Real provider delivery, durable retries/failure metrics and disposable-mailbox E2E with secret-redaction assertions.
- **Confidence:** **Reasoned from deployment configuration; actual delivery Unverifiable.**

### LSG15-L03 — `chk_box18/20` all-zero escape remains broader than its name suggests

- **Location:** `database_schema.sql:914–923`.
- **Description/evidence:** The constraints accept the derived identities or all-zero Boxes 18/19/20, including when Box8 is nonzero, to support non-IGDS blank presentation. Service policy is expected to choose the valid shape.
- **Impact:** A direct writer can persist an internally contradictory IGDS-looking return that satisfies the CHECK; the constraint name overstates its guarantee.
- **Severity:** **Low** because the app role is trusted and service gates exist.
- **Recommended fix:** Rename/document the blank-shape exception and, where practical, enforce organisation-aware consistency at a trigger boundary.
- **Confidence:** **Reasoned from schema; direct write not attempted.**

### LSG15-L04 — Development dependency tree has a fixable semver ReDoS advisory

- **Location:** Web transitive semver dependencies; GHSA-rfgr-cjwv-66j6.
- **Description/evidence:** Full `npm audit` reports one moderate issue with `npm audit fix` available; production-only audit is zero.
- **Impact:** Untrusted range parsing in affected development tooling can affect local/CI availability; no production exposure was observed.
- **Severity:** **Low.**
- **Recommended fix:** Apply the package-manager-supported fix, inspect lockfile delta, and rerun typecheck, ESLint, Vitest and production build.
- **Confidence:** **Verified.**

## Informational

### LSG15-I01 — FILED is a local declaration, not IRAS acceptance

- **Location:** GST service/API and filing UI.
- **Description/evidence:** Filing stores an operator-supplied acknowledgement reference; no myTax submission was made or claimed in this review.
- **Impact:** UI/exports must not equate local FILED with IRAS acceptance.
- **Severity:** **Informational / disclosed design boundary.**
- **Recommended fix:** Keep the manual myTax/Corppass boundary prominent on every filing receipt/export.
- **Confidence:** **Verified design boundary.**

### LSG15-I02 — Material verification limits remain

- **Location:** §1.2.
- **Description/evidence:** Current MFA lock blocked fresh authenticated E2E and HMAC; no PG17/Docker/backend suite; no live MFA ceremony, two-user matrix, scale/restore/SMTP/AP test.
- **Impact:** No complete production, compatibility, security or regulatory assurance claim is defensible.
- **Severity:** **Informational assurance work.**
- **Recommended fix:** Run the isolated PG17 matrix in §10 with per-run identities and full logs.
- **Confidence:** **Unverifiable items explicitly scoped.**

### LSG15-I03 — This round left no live accounting residue; throttle/auth attempts are disclosed

- **Location:** Public mirror authentication telemetry.
- **Description/evidence:** No organisation, contact, invoice, GST return, payment, tax-code write, MFA device or session was created. No token was issued. The run made 65 failed attempts against a fresh nonexistent identity and a small number of correct-password attempts against the supplied account, all ending in `mfa_locked`.
- **Impact:** Rate-limit/lock telemetry may remain; no books were contaminated by this review. Earlier auditors' synthetic organisations were not touched.
- **Severity:** **Informational.**
- **Recommended fix:** Preserve relevant logs for the containment review; do not reset shared MFA solely for audit convenience.
- **Confidence:** **Verified.**

### LSG15-I04 — Live MFA state differs from earlier reports and must be treated as time-sensitive

- **Location:** Current login behaviour versus `_16_1` through `_17_3`.
- **Description/evidence:** Earlier same-day reports observed `enabled:false`; current behaviour is `mfa_locked`. No code/deployment commit explains a state transition because MFA devices are runtime data, not source.
- **Impact:** Repeating “shared Owner is MFA-less” would now be false. It also changes which tests are safe and possible.
- **Severity:** **Informational state observation, not a code regression.**
- **Recommended fix:** Record MFA state in every live evidence ledger with timestamp and avoid shared accounts for repeatable testing.
- **Confidence:** **Verified current lock; exact enrolment actor/time Unverifiable.**

---

## 4. Recent schema regression review

### 4.1 Change inventory since v1.2.68

| Rung | Material change | Assessment |
|---|---|---|
| P226 / v1.2.69 | Fiscal-year/period composite keys, `posting_txid`, transaction identity seal, definer EXECUTE hygiene | Positive; exact interleaving now refused and definers have zero PUBLIC execute |
| P227 / v1.2.70 | Fresh-load function-order correction and `posting_txid` immutability | Critical ladder-order fix retained; canonical seal body is transaction-ID based |
| P228 / v1.2.71 | Stored Box13 out-of-scope basis and compute corrections | Additive/statutory disclosure improvement |
| P229 / v1.2.72 | Access-revocation cutoff and reference-table grant tightening | Additive security improvement; not live-tested |
| P230 | No rung; access cutoff propagated to business authentication | Code-only improvement |
| P231 / v1.2.73 | F7 source lineage, request clock, revisions and active-only uniqueness | Resolves successive-F7 design defect at source |
| P232 / v1.2.74 | Public F8 route, EXPIRED status and append-only evidence changes | Reachability improved; F8 Box1/6 completeness remains open |
| P233 / v1.2.75 | Literal append-only evidence check and EXPIRED service terminality | Positive defense in depth |
| P234 | No rung; honest EXPIRED refusals and env parity | Code/config only |
| P235 / v1.2.76 | EXPIRED UPDATE/DELETE DB backstop | Both intended refusals independently executed |

The 48 removed lines are explained: an inline column moved to the existing upgrade block, the old F7 uniqueness rule was deliberately split, dead RC/OOS arithmetic was removed, old trigger/messages were replaced, and the bypassable clock-seal body was retired. **No unexplained RLS/policy removal was found.** This is a removed-line review, not proof that every behavior is correct.

### 4.2 Executed no-regression controls and remaining gaps

| Probe | Result |
|---|---|
| Fresh full-file load | Exit 0 on PG15 with only scratch version-floor relaxation |
| Catalog | 42 objects / 141 policies / 67 triggers |
| Definer privileges | 0 PUBLIC-executable definers |
| FORCE RLS | 0 tenant RLS tables without FORCE |
| Audit vocabulary | 39 words, no merged candidates |
| Exact t0/t1/t2 journal interleaving | Refused; zero lines persisted |
| Same-transaction posting control | Committed; 25.0000 = 25.0000 |
| EXPIRED UPDATE | Intended terminality refusal |
| EXPIRED DELETE | Intended revision-history refusal as superuser |
| No-org RLS read | 0 entries |
| Transaction-currency one-sided line | **Committed — LSG15-M02** |
| Entry date outside fiscal period | **Committed — LSG15-M03** |

**Conclusion:** no regression was found in the exercised P226–P235 controls. This is not a complete schema certification: PG17, held-volume upgrades, backup/restore, all constraints and the full backend suite remain outstanding. The two counterexamples are real current gaps and must block a blanket “double-entry integrity enforced” claim without qualification.

---

## 5. MFA assessment

| Control | Current assessment | Confidence |
|---|---|---|
| TOTP verification/anti-replay | Constant-time code comparison, ±1 timestep, persisted counter and conditional UPDATE that rejects a losing concurrent verify | Reasoned from source |
| Recovery codes | Eight high-entropy codes, hashes at rest, normalized conditional single-use consumption | Reasoned from source |
| Failure/lock accounting | Atomic counters, escalating lock ladder and operator recovery paths | Reasoned from source |
| Enrolment/disable | Password re-auth, user locks, recovery mint, critical audit and refresh/access revocation; fresh scoped step-up for disable | Reasoned mechanics; no live ceremony |
| Step-up | All 12 scopes are registry/stamp matched; timestamp, SID, scope and five-minute TTL are checked; null/foreign scope/SID fails closed | Reasoned from source |
| Access revocation | P229/P230 `access_revoked_before` covers business access and refresh paths with a documented same-second residual | Reasoned from source |
| Privileged policy | Past-deadline enrolment and org four-eyes controls exist; bootstrap and sole-filer exceptions remain | Reasoned; LSG15-M09 |
| Error presentation | Cold `mfa_locked` is misclassified as bad password | **Verified defect, LSG15-M01** |
| Envelope secrecy | Published development MFA/AP envelope keys remain | Configuration Verified; impact Reasoned |
| Current shared-account state | MFA lock is active; no bypass attempted | Verified, time-sensitive |

No algorithmic MFA regression was found in the reviewed P226–P235 diffs. The current blockers are key/identity/governance posture and the newly verified UI error mapping. Live TOTP/WebAuthn ceremonies still require isolated per-run users.

---

## 6. GST and regulatory assessment

Current IRAS primary rules applied:

- F5/F8 is filed monthly or quarterly by the last day of the following month. Figures are SGD; Boxes 6/7 use cents and other boxes whole dollars. Negative values are legal except Box13.
- F7 carries revised full figures, not deltas, must be submitted within 14 days of request, and replaces the previous F5, F7 or F8.
- F8 requires outstanding returns/payments and output tax on qualifying retained assets whose total OMV exceeds S$10,000, with value in Box1 and GST in Box6.
- IGDS requires approval; deferred import GST and corresponding input tax belong in the same return; Boxes 18–21 are IGDS-specific.
- Business records must be retained for at least five years, including after cancellation.

| Area | Assessment |
|---|---|
| F5/F7 lineage | P231 source lineage, active-only uniqueness, revision numbers and 14-day filing gate are present. Earlier same-build live evidence filed distinct revisions 1→2. Day-boundary time travel was not run here. |
| F8 | Public create/declaration and undeclared refusal exist. Qualifying retained-asset Box1/6 completeness remains open (LSG15-M05). |
| Settlement | Positive/non-future/one-shot controls exist, but liability reconciliation and correction states do not (LSG15-M06). |
| Rates/tax codes | Rate immutability exists; non-rate fields still have a silent-200 contract defect (LSG15-M10). |
| Box13/OOS | Stored OOS disclosure is present; current source supports the P228 improvement. Exact figures were not recomputed live this round. |
| Reporting currency | P&L/BS base-currency aggregation remains defective for FX (LSG15-M04). IRAS explicitly requires SGD reporting. |
| Filing governance | Step-up/four-eyes controls exist, but secure defaults remain partial (LSG15-M09). |
| myTax boundary | Local FILED is not external acceptance (LSG15-I01). |

---

## 7. Executed live real-world scenarios

| ID | Scenario | Observed result | Status |
|---|---|---|---|
| E01 | Both HTTPS health routes | 200 healthy/connected/version/build SHA | Pass, connectivity only |
| E02 | Live/source provenance | No app/schema diff between live build and HEAD | Pass |
| E03 | Plain-HTTP API health | 200 content, no redirect/HSTS | Fail — H01 |
| E04 | Public web root | 307, development markers and development CSP | Fail — H01 |
| E05 | Unknown API route/admin | DEBUG URLconf HTML; admin login 200 | Fail — H01 |
| E06 | Attacker and allowed CORS origins | Attacker receives no allow headers; exact origin allowed with credentials | Pass |
| E07 | Anonymous `/auth/me/` | 401 `not_authenticated` | Pass |
| E08 | 65 invalid logins above 60/minute | 65×401 in 15.09s, no 429 | Fail — M07 |
| E09 | Supplied login | 401 `mfa_locked`; no token; no second factor attempted | Blocked by real security state |
| E10 | Cold-login browser feedback | Generic “Invalid email or password,” not lock message | Fail — M01 |
| E11 | Scoped login accessibility | Zero axe violations for selected WCAG tags | Pass, not full WCAG certification |
| E12 | Dashboard/reload/navigation | Not reached because login correctly remained blocked | Not run |
| E13 | Authenticated GST write lifecycle | Not attempted without a valid authenticated session and isolated org | Not run |
| E14 | Live data cleanup | No writes or sessions/tokens created; no cleanup required | Pass |

The first Chromium launch failed for missing host libraries; dependencies were installed and the test rerun. A 90-second dashboard wait then timed out because the account was locked. The subsequent DOM-level probe established the actual UI result; the timeout itself is not reported as an application defect.

---

## 8. Prior-audit resolution matrix

“Closed at source” does not mean re-executed in this round. Same-build earlier live evidence is identified separately.

| Root issue across the four requested reports | Current status | Evidence / qualification |
|---|---|---|
| Published JWT signing key | **Open** | C01; unchanged chain and earlier same-build match, no fresh token this round |
| Public development serving/HTTP/DEBUG/cookies | **Open** | H01 freshly observed |
| Published shared Owner credential | **Open / state changed** | Still published; current MFA lock replaces stale “MFA off” observations |
| Document summary AR/AP/CN/overdue | **Closed at source; not rerun** | P217 changes retained |
| Opening-capital manual-journal over-block | **Closed at source; not rerun** | Targeted forbidden control set retained |
| Credit note against unapproved original | **Closed at source** | Post-approval linkage requirement retained |
| Blanket IntegrityError mapping | **Closed at source** | Constraint/SQLSTATE discrimination retained |
| Deregistration no-op/chronology/unknown settings | **Closed at source** | Writable validated date and unknown-key refusal retained |
| Only 2/12 step-up scopes stamped | **Closed at source** | Registry equals stamped set across all 12 |
| Resolver argument/PUBLIC EXECUTE and other definers | **Closed on fresh schema** | Zero PUBLIC-executable definers |
| Operator-unlock non-atomic audit | **Closed at source; not rerun** | Atomic critical audit retained |
| Evidence-free IGDS toggle / evidence-only writes / labels | **Closed at source; not rerun** | Evidence triple, checks and truthful labels retained |
| Negative journal amount caused 500 | **Closed at source; not rerun** | Typed min-value refusal retained |
| Audit emission transaction poisoning | **Closed at source** | Non-critical savepoint/critical fail-closed split retained |
| Missing live organisation at audit writer | **Closed at source** | Live-row existence check retained |
| Missing-comma audit vocabulary | **Closed on fresh schema** | 39 words, no merged candidates |
| P224 fiscal-year tenant/year pairing | **Closed on fresh schema/current source** | Composite keys present; earlier probes and current history support closure |
| P224 timestamp seal/interleaving | **Closed on executed control** | Exact t0/t1/t2 refused; same-transaction control passed |
| F7 succession/source lineage/14-day expiry | **Substantively closed; boundaries partial** | Current source plus earlier same-build revision 1→2 live evidence; no time-travel test |
| F8 creation/retained/cross-cancellation completeness | **Partial / open** | Route and declaration work; M05 remains |
| GST payment reconciliation | **Open** | M06 remains |
| UEN squatting/oracle | **Open** | M08 remains |
| Four-eyes/privileged MFA bootstrap | **Partial / governance open** | Controls improved; M09 remains |
| MFA/AP envelope defaults | **Open** | M11 remains |
| Security notifications | **Partial operationally** | Outbox exists; public delivery unproven |
| MFA arming and old access sessions | **Closed at source with residual** | P229/P230 cutoff; same-second boundary documented, not live-tested |
| Whole-dollar/negative-box presentation | **Closed at source against current IRAS** | Primary source confirms cents only Boxes 6/7 and negatives except Box13 |
| CORS/split-host reload/browser accessibility | **Partial this round** | Attacker CORS refusal and login axe pass; reload/dashboard not reached |
| Login IP throttle | **Open** | Corrected above-budget 65-attempt probe still has no 429 |
| Mutable statutory rate/box mapping | **Partial** | Rate guard exists; silent non-rate patch contract remains M10 |
| Dashboard GST period/due date hard-coded | **Closed at source / earlier live evidence** | No fresh authenticated read this round |
| P&L/BS transaction-currency aggregation | **Open** | M04 source-traced |
| Base-only DB balance validation | **Open — reproduced** | M02 committed successfully |
| Entry date outside fiscal period | **Open — reproduced** | M03 committed successfully |
| `posting_txid` client re-stamp | **Closed at source** | P227 immutability guard present; transaction seal passed |
| `chk_box18/20` all-zero escape | **Open low** | L03 remains |
| Health full build provenance | **Open informational/low** | Full SHA publicly returned |
| Schema/assurance/status drift | **Partial** | End banner drift L01; broad closure prose still exceeds open findings |
| Suites/dependency scans independently executed | **Partial** | Frontend 1,314/typecheck/lint and npm audits run; backend/full E2E/pip audit not run |

### 8.1 Per-report conclusions

- **`2026-12-16_1`:** P224 fiscal-year/seal, F7 lineage, definer and several source findings are now materially closed. Deployment, F8, settlement, UEN, governance, envelope and notification rows remain. Its F8/payment cautions were justified.
- **`2026-12-16_2`:** Rate immutability, dashboard period, fiscal-year keys, txid seal and definer privileges improved. Its login-throttle finding survives the corrected 60/minute test. Its new schema findings are joined by the independently reproduced balance/date gaps.
- **`2026-12-16_3`:** The claim that every actionable code row was shut is unsupported. F7/public F8 creation improved, but F8 content, settlement and the non-rate tax-code contract remain open.
- **`2026-12-17_1`:** Fiscal-year/F7/rate/dashboard/definer rows are largely closed as assessed there. Its P&L/base-balance/entry-date findings remain; the first is source-traced and the latter two are now independently reproduced again. Its posting-txid seal concern is addressed by the executed interleaving control.

**Overall:** substantial remediation is real, but there is no defensible “all prior findings resolved” conclusion.

---

## 9. Review-dimension coverage and pre-mortem

| Dimension | Result |
|---|---|
| Correctness | Strong P235 seal/tombstone controls and frontend gates; two DB invariant gaps, FX reporting, F8 and settlement defects remain |
| Security | Public signing-key configuration, development/shared identity, throttling, UEN and envelope keys dominate; CORS/RLS/definer controls passed |
| Data integrity | Fiscal/transaction lineage and tombstones passed; balance dimensions and period-date containment failed |
| Error handling | Typed API refusals are extensive; cold MFA lock is mapped to misleading UI copy; DEBUG HTML remains public |
| Performance | No load/scale benchmark; 65-request concurrency was an abuse-control probe, not a performance test |
| Testing | Frontend 1,314 tests independently green; backend/PG17/full browser matrix not run; two new counterexamples need permanent tests |
| Maintainability | Clear service seams and focused gates; very large narrative docs, end-banner drift and broad closure prose impede review |
| Consistency | Live build matches reviewed app/schema; live MFA state differs from prior runtime observations and is timestamped |
| Dependency health | One moderate dev semver advisory; production npm audit zero; Python dependencies not scanned |
| Regulatory compliance | Current IRAS sources support F5/F7 rules; F8 retained assets and settlement reconciliation block statutory reliance |

| Failure mode | Current treatment | Remaining proof/action |
|---|---|---|
| Public key/session compromise | Session/membership/RLS layers exist but cannot restore a public signing key | Rotate/revoke/gate and prove every public candidate fails |
| Malicious or malformed financial input | Typed serializers and many DB checks | Fuzz money/dates/UUID/UEN/evidence/manual boxes; close M02/M03 |
| Concurrent TOTP or filing/payment | Conditional counters/row locks exist | Multi-connection anti-replay, recovery, filing and settlement tests |
| Journal insertion race | Transaction-ID seal passed exact interleaving | PG17/pooler/long-idle and held-volume tests |
| Cross-tenant access | FORCE RLS and no-org zero rows passed | Two users, revoked membership, every definer/route |
| Statutory misstatement | F7 lineage and P235 terminality improved | Close F8 Box1/6, settlement and FX reporting before real filing |
| Partial SMTP/AP failure | Outbox/deferred patterns exist at source | Mailbox/provider failure injection and delivery-drain monitoring |
| Schema upgrade drift | Fresh load and rung probes pass | PG17 held-volume upgrade and backup/restore |
| Verification theatre | This report separates execution, inference and earlier evidence | Full raw backend/E2E logs and owner/expiry risk register |

---

## 10. Prioritised remediation and release evidence

### P0 — containment

1. Cloudflare Access or withdrawal; confirm only synthetic data exists.
2. Rotate JWT and assess MFA/AP keys; revoke sessions; reject every public candidate.
3. Remove shared Owner access; per-reviewer identities/organisations and operator-owned MFA recovery.
4. Production serving, HTTPS-only, Secure cookies, DEBUG/admin closed, real notifications/throttles.

**Acceptance:** external gate proof, old-key/session 401s, no development artifacts/DEBUG/admin/HTTP content, production cookie/header matrix, isolated recovery test.

### P1 — accounting and statutory correctness

1. Add both-dimension balance and base-conversion checks, period-date trigger, and base-currency report aggregates.
2. Handle cold MFA lock correctly; make tax-code PATCH strict and timestamp-honest.
3. Enforce F8 retained-asset Box1/6 reconciliation and exact threshold/exception tests.
4. Implement append-only reconciled GST settlement/corrections with idempotency and concurrency cases.
5. Verify UEN ownership and enforce production MFA/four-eyes or explicit expiring break-glass.

**Acceptance:** the exact M02/M03 COMMIT probes fail; a USD invoice produces identical base-basis TB/P&L/BS/account balances; cold lock shows correct recovery guidance; F8 threshold matrix produces exact figures; full/partial/over/refund/payment retries reconcile to the cent.

### P2 — abuse controls, operability and assurance

1. Make the 61st login attempt return 429 with Retry-After behind Cloudflare.
2. Configure real notification delivery/failure monitoring and AP sandbox verification.
3. Fix dev semver via npm; add pip-audit evidence.
4. Re-pin schema end banner/current status/residual register from one source.
5. Run the canonical isolated matrix on PG17 with per-run users:

```text
Fresh both-DB schema load and rung catalog probes
Backend pytest + Ruff + mypy + pip-audit
Frontend typecheck + ESLint + Vitest + production build + npm audits
Exact t0/t1/t2, base-balance and period-date SQL probes
Two-user/revoked-membership/RLS matrix
TOTP enrol/verify/replay/recovery/lock/unlock and WebAuthn ceremonies
F5 mixed-supply/FX/credit-note/IGDS cases
F5→F7→F7 and F8 threshold/going-concern/straddling-supply cases
Full/partial/over/refund settlement and concurrent retries
Browser login/reload/logout/mobile/keyboard/reduced-motion/scoped axe
SMTP/AP delivery failure, scale, held-volume upgrade and backup/restore
```

The repository's canonical Docker procedure is `bash docker/run_z_sandbox_tests.sh`; run suites sequentially and retain complete logs. Do not run the full suite through the public tunnel.

---

## 11. Final determination

**NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel.**

The defensible current assurance statement is:

> P226–P235 materially improve fiscal tenancy, journal lineage, F7/F8 reachability, access revocation and EXPIRED tombstone terminality. Fresh SQL independently verifies those specific controls, and the frontend's 1,314 tests, typecheck and ESLint pass. Nevertheless, public signing-key/development/shared-identity posture remains unsafe; two core journal invariants accept contradictory records; FX report aggregation is wrong for non-SGD lines; F8 retained assets and GST settlement can persist unreliable statutory evidence; and cold MFA lockout is misreported to users. Current MFA lock prevented fresh authenticated GST execution, so production-wide and complete regulatory assurance remain unproven.

A restricted synthetic demo is reasonable only after external access containment. Real accounting requires the P0/P1 evidence above, followed by the isolated PG17/MFA/concurrency/restore matrix.

---

## Appendix A — Decisive source and evidence locations

- `apps/backend/database_schema.sql`: journal tables/validation, P226–P235 rung ladder, F5/F7/F8 constraints, end banner.
- `apps/backend/apps/core/services/mfa_service.py`: anti-replay, recovery, lock, 12-scope step-up and privileged grace.
- `apps/backend/apps/core/authentication.py`: access-revocation cutoff.
- `apps/backend/apps/gst/services/{return_service,calculation_service,tax_code_service}.py`.
- `apps/backend/apps/gst/{serializers,views,urls}.py`.
- `apps/backend/apps/reporting/views.py`: transaction-currency P&L/BS aggregates.
- `apps/web/src/app/(auth)/login/page.tsx` and `__tests__/login-mfa-step.test.tsx`: cold-lock gap and missing test shape.
- `docker/{docker-compose-z-dev-sandbox.yml,run_z_sandbox_tests.sh,README.md,z-sandbox-tests-execution_SKILL.md,env_settings_explained.md,z_sandbox_last_refresh_summary.md}`.
- Requested prior reports in `docs/` and newer `_17_2`/`_17_3` for chronological deduplication.

## Appendix B — Primary sources

1. [IRAS — Completing GST returns (F5/F8)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns)
2. [IRAS — Correcting Errors Made in GST Return (Filing GST F7)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7))
3. [IRAS — Cancelling GST registration](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration)
4. [IRAS — Import GST Deferment Scheme](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds))
5. [GHSA-rfgr-cjwv-66j6 — node-semver ReDoS](https://github.com/advisories/GHSA-rfgr-cjwv-66j6)

This Markdown file is the authoritative narrative deliverable. No upstream commit, push, application fix, token forgery/replay, MFA bypass or unsafe live deletion was performed.
