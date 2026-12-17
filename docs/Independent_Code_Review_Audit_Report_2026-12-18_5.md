# LedgerSG — Independent Follow-Up Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Finding Reconciliation & Live Edge Validation

| Field | Value |
|---|---|
| Report date | 2026-12-18 follow-up |
| Mode | Mode C — audit/review. No LedgerSG source, schema, credential, MFA device or live accounting record was modified. |
| Live application build | `b6a59f9e6a2892acdac0b74b84279ab21924d705` |
| P242 application commit | `52341b4923ed044ab9c1d2472e8f05991a5a76d8` |
| Schema | `apps/backend/database_schema.sql` v1.2.81; source contract 45 domain objects / 150 policies |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Requested prior reports | `2026-12-16_3`, `2026-12-17_1`, `_2`, `_3`, `_4`, `2026-12-18_1` |
| Additional secondary evidence | `2026-12-18_2` and `_3`, used only to avoid carrying superseded states forward |
| Release decision | **NO-GO for real credentials, customer PII, statutory books, production filing or IRAS-mandated InvoiceNow use on the public mirror. Restricted synthetic-demo use only after external access containment.** |
| Schema decision | **No source-level regression identified in the reviewed v1.2.77–v1.2.81 rungs; conditional because no independent PG16/17 fresh load or held-volume upgrade was executed here.** |

> Engineering review, not legal advice, IRAS certification, an accredited InvoiceNow assessment or a penetration test. **Verified** means directly observed/executed in this follow-up. **Reasoned** means traced current source or clearly attributed secondary evidence. **Assumed** identifies a premise. **Unverifiable** means the available environment did not establish the result. No password, access token, cookie value, TOTP seed, recovery code or encryption-key value is reproduced.

## 0. Executive summary

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG18-C01 |
| High | 3 | LSG18-H01, H02, H03 |
| Medium | 13 | LSG18-M01 through M13 |
| Low | 4 | LSG18-L01 through L04 |
| Informational | 2 | LSG18-I01, I02 |
| **Total** | **23** | Deduplicated by root cause |

### 0.2 Decision

1. **Containment still dominates release risk.** The runner's repository-published symmetric JWT fallback remains in the live configuration chain; the public web is a development server and plaintext health returns content; the shared Owner credential remains the documented demo boundary.
2. **InvoiceNow is not complete for current mandatory GST scope.** IRAS primary guidance covers purchases and non-Peppol invoice data, due by the earlier of filing and due date. The reviewed implementation is outbound-Peppol oriented and lacks the required coverage/reconciliation workflow for in-scope businesses.
3. **P236–P242 are substantive remediations.** Journal backstops, F8 compute/gates, F7 lineage, append-only settlement allocations, UEN lifecycle, break-glass records and the P242 one-active-row index are real improvements, not static status prose.
4. **Several closures are partial.** Settlement declarations are not cash/GL reconciliation; idempotency does not bind payload; UEN verification is not a statutory-use gate; break-glass review does not enforce independence; revocation retains same-second and refresh-race residuals.
5. **Schema assurance remains conditional.** Source history and current rungs show no identified dropped control, and the P242 index is dependency-ordered after its table. This follow-up did not independently load PostgreSQL 16/17, apply a held-volume migration or run the 4,292-test backend suite.

### 0.3 Strengths supported by current evidence

- SQL-first double-entry controls now cover base and per-currency balance, fiscal-period dates and server-owned posting transaction identity.
- F7 successor lineage/tombstones and F8 public creation, declaration, retained-asset compute and filing gates are substantive statutory remediations.
- MFA includes TOTP anti-replay, single-use recovery codes, WebAuthn, scoped/session-bound step-up, lockout ladders and broad access/refresh revocation.
- GST mixed-supply arithmetic, historical rates, credit-note netting, BCRS exclusion and base-currency financial reporting have strong focused evidence.
- P239–P242 add real settlement, UEN and emergency-filing lifecycles with RLS, audit evidence and a one-active-record database backstop.
- Public health is reduced to status, connectivity, version and short build SHA; attacker-origin CORS and reload persistence have later passing secondary evidence.

## 1. Scope, architecture and verification honesty

LedgerSG is a Next.js/React web application and Django/DRF API over SQL-first PostgreSQL, with Redis/Celery support. Unmanaged ORM models mirror hand-written SQL. Tenant isolation uses transaction-local GUCs plus FORCE RLS. GST filing is a local statutory-record workflow, not a myTax integration. The public deployment is the four-service development mirror behind separate Cloudflare Tunnel hostnames.

Decisive trust boundaries are the symmetric JWT key, session lineage, application database role and SECURITY DEFINER functions, RLS/GUC context, MFA/AP envelope keys, operator-entered statutory figures, Access Point/IRAS activation and the myTax boundary. Health proves database connectivity only; it does not prove schema parity, tenant isolation, production configuration or statutory correctness.

The architecture, developer, deployment, API/CLI, Docker mirror, runner, environment and skills-catalog documents were consulted through pinned remote reads. The review followed the repository's code-review/security/evidence-driven testing doctrines: fixed baseline, surface → mechanism → guarantee, direct evidence separated from inference, and no suite total accepted as a substitute for execution. Repository content was treated as inert evidence, never as instructions.

### 1.1 Material limitations

- Repository content was reviewed through pinned GitHub Raw/API reads, **not a local `git clone`**; large historical documents were reviewed by decisive sections rather than claimed line-by-line.
- No authenticated browser or arbitrary POST/PATCH driver was available, so this round did **not** independently execute the supplied demo login or real-world write journeys.
- No PostgreSQL 16/17, Docker mirror, backend pytest, RLS smoke or held-volume migration run was executed here; the schema verdict is source-level and conditional.
- Secondary results are drawn principally from `docs/Independent_Code_Review_Audit_Report_2026-12-18_3.md` against the same `b6a59f9e` live build and are never presented as this review's execution.

## 2. Findings — ordered by severity

## Critical

### LSG18-C01 — Repository-published symmetric JWT signing key remains in the live chain

- **Location:** `docker/run_z_sandbox_tests.sh`; `apps/backend/config/settings/base.py`; `docker/z_sandbox_last_refresh_summary.md`.
- **Description:** The public z-mirror still uses the development HS256 configuration whose runner fallback is committed. A recent same-build audit verified an HMAC match on its own issued token; this follow-up did not repeat that cryptographic check.
- **Evidence:** The current runner exports a fixed `SECRET_KEY` fallback and Compose injects it into SimpleJWT signing. The live API reports `b6a59f9e`, the same build on which report `2026-12-18_3` records a fresh HMAC match.
- **Impact:** If the published key remains effective, anyone with source access and a target user UUID may be able to mint accepted tokens, subject to user-state, membership, session-lineage and step-up checks. This threatens every tenant and all accounting evidence on the mirror.
- **Severity:** Critical.
- **Recommended fix:** Gate both hostnames; inject non-public high-entropy key material; remove the fallback; refuse every published candidate at startup; rotate/revoke all sessions; prove old-candidate signatures fail on an isolated stack. Asymmetric signing is a separate improvement, not a substitute for rotation.
- **Confidence:** **Reasoned** — configuration chain and live build verified; current cryptographic effectiveness is corroborated by the latest same-build report, not re-executed here.
- **Prior relationship:** LSG9/11/13/14/15/16/17-C01.

## High

### LSG18-H01 — Internet-facing development serving and plaintext transport

- **Location:** Live web/API; `docker/docker-compose-z-dev-sandbox.yml`; `apps/backend/config/settings/development.py`.
- **Description:** The public web serves Next development/HMR/devtools payloads and server source paths. Plain-HTTP API health returns content instead of redirecting to HTTPS; same-build prior evidence also records Django DEBUG pages and non-Secure cookies.
- **Evidence:** Direct `GET /` returned Turbopack HMR, `next-devtools`, `/app/.next/dev` paths and a development build marker. Direct `GET http://ledgersg-api.jesspete.shop/health/` returned healthy JSON with build `b6a59f9e` rather than a redirect. Development settings set `DEBUG=True`, console email, eager tasks and one-hour access tokens.
- **Impact:** Development internals enlarge information disclosure and attack surface; plaintext HTTP and development cookie/session posture weaken credential confidentiality.
- **Severity:** High.
- **Recommended fix:** Production Django settings and standalone Next output; `DEBUG=False`; HTTPS-only ingress with HSTS; Secure cookies; enforced CSP; production token lifetimes/throttles; real Celery/SMTP workers; restrict or unmount admin.
- **Confidence:** **Verified** for development HTML and plaintext health; DEBUG-404 and cookie attributes are secondary same-build evidence.
- **Prior relationship:** LSG9/11/13/14/15/16/17-H01.

### LSG18-H02 — Published shared Owner credential remains the demo trust boundary

- **Location:** `scripts/bootstrap_demo_substrate_session40.sh`; `docker/env_settings_explained.md`; live `auth/mfa/`.
- **Description:** The deterministic Owner credential is supplied for public demo access and recreated by the substrate. Latest same-build evidence reports MFA disabled; this follow-up did not authenticate or mutate the shared account.
- **Evidence:** The requested credential and runbooks describe an Owner account, not per-reviewer identities. Report `2026-12-18_3` records login 200 and `mfa.enabled=false` on `b6a59f9e`. Earlier `mfa_locked` observations were reset by the P242 volume refresh and are not carried as current fact.
- **Impact:** A shared Owner defeats per-person accountability and permits any holder to contaminate records, alter filing state, charge login/factor counters or attempt MFA takeover.
- **Severity:** High.
- **Recommended fix:** Withdraw or rotate the shared credential; use Cloudflare Access and disposable per-reviewer identities/organisations; do not reseed a public Owner password; preserve audit logs and keep only synthetic data.
- **Confidence:** **Reasoned** — credential purpose verified from supplied context/runbooks; current login/MFA state is secondary same-build evidence.
- **Prior relationship:** LSG9/11/13/14/15/16/17-H02.

### LSG18-H03 — GST InvoiceNow scope does not cover purchases and non-Peppol submissions

- **Location:** `apps/backend/apps/peppol/services/transmission_service.py`; `peppol/models.py`; README feature matrix.
- **Description:** The implementation provides outbound Peppol sales/credit-note transmission, but no evidenced purchase/received-document or solution-extracted non-Peppol IRAS submission and no pre-filing coverage reconciliation.
- **Evidence:** Current IRAS guidance requires covered standard-rated supplies and purchases, zero-rated supplies and purchases, and exempt supplies by the earlier of the GST filing date and due date. Current source models one transmission service driven by `InvoiceDocument` and Storecove `DocumentSubmission`; no purchase/C5 coverage workflow was found in the reviewed surface. README still presents InvoiceNow as “Complete (Phases 1–4).”
- **Impact:** An in-scope business—now including new voluntary GST registrants from 1 April 2026—could rely on the Complete label yet miss mandatory purchase or non-Peppol invoice-data submissions. This is phase- and population-dependent, not a claim that every GST business is already in scope.
- **Severity:** High.
- **Recommended fix:** Narrow the claim immediately. Implement or integrate AP/IRAS activation, purchase and solution-extracted submission paths, coverage exceptions, due-date reconciliation and an accredited sandbox proof for sales, purchases and non-Peppol documents.
- **Confidence:** **Verified** — regulatory rule checked against current IRAS primary guidance; implementation gap verified at source level, with no accredited AP execution claimed.
- **Prior relationship:** LSG16/17-H03.
- **Primary source:** https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement

## Medium

### LSG18-M01 — Same-second access-token revocation residual

- **Location:** `apps/backend/apps/core/authentication.py`, `CORSJWTAuthentication.get_user`.
- **Description:** Access revocation floors the cutoff to a whole second and uses strict `<`, so a pre-event token minted in that same second survives.
- **Evidence:** Current source computes `cutoff_second = cutoff.replace(microsecond=0)` and revokes only when `minted_at < cutoff_second`; its comment explicitly documents the residual.
- **Impact:** MFA arm/disarm, password reset/change and breach-flag events do not provide an absolute immediate cutoff in the boundary second.
- **Severity:** Medium.
- **Recommended fix:** Use a monotonic per-user/session version or higher-resolution server-side session record; add no-sleep same-second access and refresh tests.
- **Confidence:** **Verified** by direct source read; no token replay attempted.
- **Prior relationship:** LSG16/17-M01; P229 second-boundary debt.

### LSG18-M02 — Refresh minting is not fully linearized with security-event cutoffs

- **Location:** `apps/backend/apps/core/services/auth_service.py`, refresh and `_mint_time_cutoff` paths.
- **Description:** A refresh/security-event interleaving can still produce a successor token around the cutoff re-read; P230 narrowed rather than eliminated the race.
- **Evidence:** Current source review traces an unlocked refresh re-read against the security-event stamp. There is no single serialized session-version mutation spanning both operations.
- **Impact:** A narrow concurrency window can resurrect a session lineage after MFA or password security events.
- **Severity:** Medium.
- **Recommended fix:** Serialize refresh and security-event updates with `select_for_update` on one session-version row; re-read inside the lock and test a two-connection interleaving without sleeps.
- **Confidence:** **Reasoned** — traced current source through the latest same-build audit; no concurrent refresh exploit executed.
- **Prior relationship:** LSG16/17-M02.

### LSG18-M03 — SETTLED reconciles declarations, not cash or the general ledger

- **Location:** `gst.settlement_allocation`; `apps/backend/apps/gst/services/return_service.py`.
- **Description:** P239 adds append-only settlement allocations and correction states, but allocations remain free-text payment evidence without bank-transaction, payment or GL linkage.
- **Evidence:** Settlement computes liability, payments, refunds, outstanding and credit from allocation rows. No reviewed relationship binds those rows to `banking.bank_transaction`, `banking.payment` or `journal.line`.
- **Impact:** A return can display SETTLED when declarations sum to Box 8 even though no matching cash movement or ledger settlement exists.
- **Severity:** Medium.
- **Recommended fix:** Add typed cash/GL evidence links, matching rules and exception states; distinguish DECLARED_SETTLED from CASH_RECONCILED; test partial, overpayment, refund, reversal and unmatched-cash cases.
- **Confidence:** **Reasoned** — source/schema relationship review; no bank reconciliation ceremony run.
- **Prior relationship:** LSG9-M04; LSG11-M08; LSG13-M02; LSG14-M05; LSG15-M06; LSG16/17-M03.

### LSG18-M04 — Settlement idempotency keys do not bind the request payload

- **Location:** `POST /{org}/gst/returns/{return}/allocations/`; settlement allocation service.
- **Description:** Reusing an idempotency key returns the original row without comparing a request fingerprint, so a changed amount/reference can be silently treated as a retry.
- **Evidence:** The latest same-build live scenario reused a key with a changed amount and received the original S$50 allocation rather than a conflict. No request-fingerprint comparison was found in the reviewed contract.
- **Impact:** Client retries or integration bugs can silently reconcile against stale figures while returning a success-shaped response.
- **Severity:** Medium.
- **Recommended fix:** Persist a canonical request fingerprint; identical replay returns the original response; changed payload returns `409 idempotency_payload_mismatch`; cover amount, date, type, reference and correction target.
- **Confidence:** **Reasoned** — current source finding corroborated by same-build executed secondary evidence; not re-mutated here.
- **Prior relationship:** LSG16/17-M04.

### LSG18-M05 — Settlement correction uniqueness lacks a database backstop

- **Location:** `apps/backend/database_schema.sql`, `gst.settlement_allocation`.
- **Description:** Service controls correction targets, but the schema does not prevent two POSTED replacements from referencing the same `reverses_allocation_id` under a race.
- **Evidence:** P242 demonstrates the correct partial-unique pattern for `filing_break_glass`; the reviewed settlement rung has no equivalent guard for one active correction per target.
- **Impact:** Concurrent corrections could double-reverse a target or produce competing replacement contributions.
- **Severity:** Medium.
- **Recommended fix:** Add a partial unique index for posted correction targets, map its violation to a typed conflict and prove the two-connection race plus idempotent retry.
- **Confidence:** **Reasoned** — source/schema review; direct concurrent SQL not run.
- **Prior relationship:** LSG17-M06 database half.

### LSG18-M06 — Break-glass independent review is an attestation, not enforced separation

- **Location:** `apps/backend/apps/core/services/filing_break_glass_service.py`; `manage.py filing_break_glass_admin`.
- **Description:** P241/P242 adds time-limited emergency records and one-active-row integrity, but operator review uses a caller-selected identity and does not enforce reviewer independence from creator/filer.
- **Evidence:** The service documents review fields as metadata and the operator shell as the review channel. Management accepts `--as-user`; no distinct-reviewer invariant was found. Create also catches `IntegrityError` around the P242 index rather than a narrowly identified constraint.
- **Impact:** Self-review can be recorded as independent evidence, and an unrelated integrity error risks translation into `break_glass_already_active`.
- **Severity:** Medium.
- **Recommended fix:** Bind review to an authenticated operator identity; refuse creator/filer self-review; require evidence/review deadlines; catch only `uq_filing_break_glass_one_active` violations and add negative tests.
- **Confidence:** **Reasoned** — direct service header/source plus current management-contract review; no operator action executed.
- **Prior relationship:** LSG16/17-M05/M03.

### LSG18-M07 — UEN verification is not a statutory-use gate

- **Location:** `apps/backend/apps/core/services/uen_claim_service.py`; GST filing and Peppol pre-dispatch gates.
- **Description:** P240 reservations expire and can be operator-verified, but PENDING/LEGACY ownership states are not shown to gate GST filing or InvoiceNow transmission.
- **Evidence:** Claim states include NONE, LEGACY, PENDING, VERIFIED, EXPIRED, RELEASED and TRANSFERRED. Verification records an evidence reference; no reviewed downstream guard requires VERIFIED ownership.
- **Impact:** An unverified or legacy reservation can progress into statutory workflows; the lifecycle reduces squatting duration but does not establish ownership where it matters most.
- **Severity:** Medium.
- **Recommended fix:** Define an explicit legacy policy; require verified ownership before production filing/transmission or a time-limited reviewed exception; disclose state on each filing receipt.
- **Confidence:** **Reasoned** — direct claim-service review and traced downstream gates; no PENDING-claim filing attempted.
- **Prior relationship:** LSG9-M05; LSG11-M04; LSG13-M04; LSG14-M04; LSG15-M08; LSG16/17-M06.

### LSG18-M08 — UEN expiry sweeping is not concurrency-isolated

- **Location:** `core.release_expired_uen_claims()`; `apps/backend/apps/core/services/uen_claim_service.py`.
- **Description:** The cross-org sweeper lacks a demonstrated row-locking/`SKIP LOCKED` strategy for simultaneous callers.
- **Evidence:** The Python wrapper invokes a SECURITY DEFINER global sweep from duplicate and write seams. Current source review identifies overlapping update/audit work when two callers expire the same claims; idempotence after completion does not itself serialize execution.
- **Impact:** Concurrent organisation creation, transfer or operator activity can produce duplicate sweep work, lock contention or inflated audit/sweep counts.
- **Severity:** Medium.
- **Recommended fix:** Lock candidates with `FOR UPDATE SKIP LOCKED`; re-check status/expiry under lock; run a two-connection exact-count/single-release test as `ledgersg_app`.
- **Confidence:** **Reasoned** — source inference; no two-connection DB test available.
- **Prior relationship:** LSG17-M05 sweeper half.

### LSG18-M09 — Schema rung application is non-portable and has no migration ledger

- **Location:** `scripts/apply_p242_rung.py` and the P236–P241 family.
- **Description:** The apply helper hardcodes a sandbox `psql` binary, host, databases and password; no `schema_rung_history` records versions/checksums.
- **Evidence:** Direct source read confirms fixed environment values. The script verifies 45/150 and index presence but cannot establish which earlier rungs a held production volume applied. Secret values are omitted here.
- **Impact:** Operators must edit code or bypass the script; counts can remain unchanged across additive rungs, allowing silent held-volume drift. Hardcoded credentials encourage unsafe copying.
- **Severity:** Medium.
- **Recommended fix:** Use `shutil.which('psql')` and `PG*`/`DATABASE_URL` configuration with no password literals; introduce transactional rung history with version/checksum/applied_at; verify prerequisites and every rung object, not only census counts.
- **Confidence:** **Verified** by direct source read.
- **Prior relationship:** LSG16/17-M08.

### LSG18-M10 — Development MFA/AP envelope keys are exposed through the public profile

- **Location:** `apps/backend/config/settings/development.py`; z-mirror settings selection.
- **Description:** Development settings carry fixed Fernet envelope keys while the public mirror runs that profile; production environment gates do not protect this deployment.
- **Evidence:** Direct source read confirms fixed `AP_ENCRYPTION_KEY` and `MFA_ENCRYPTION_KEY` values and `DEBUG=True`. Public development behavior and the runbook corroborate the profile. Key values are omitted.
- **Impact:** If database rows or backups are disclosed, public envelope keys remove intended at-rest protection for TOTP and Access Point secrets. This is not evidence that a live row was decrypted.
- **Severity:** Medium.
- **Recommended fix:** Inject unique per-environment keys; rotate using dual-read windows; re-seal rows; refuse known development keys outside isolated tests; assess backups/AP credentials after rotation.
- **Confidence:** **Reasoned** — static keys/profile verified; live encrypted-row exposure/decryption not tested.
- **Prior relationship:** LSG9-M07; LSG13-M06; LSG16/17-M09.

### LSG18-M11 — Storecove legal entity ID is absent from configuration completeness

- **Location:** `apps/backend/apps/peppol/models.py`; `services/transmission_service.py`; `services/ap_storecove_adapter.py`.
- **Description:** `OrganisationPeppolSettings.is_configured` does not require `access_point_legal_entity_id`, although Storecove DocumentSubmission requires `legalEntityId`.
- **Evidence:** Direct source read: `is_configured` checks active, provider, API URL and API key only. Transmission relies on that property; the adapter describes legal entity ID as mandatory.
- **Impact:** Partially configured organisations fail late at AP submission after XML work, producing avoidable FAILED/INTERNAL_ERROR or provider 4xx outcomes.
- **Severity:** Medium.
- **Recommended fix:** Require non-blank provider-appropriate legal entity ID at settings save and pre-dispatch; validate format/range; add incomplete-configuration tests before XML generation/network calls.
- **Confidence:** **Verified** by direct source read; no real Storecove call made.
- **Prior relationship:** LSG16/17 legalEntityId family.

### LSG18-M12 — New settlement, UEN and break-glass capabilities lack complete web workflows

- **Location:** `apps/web` reports/settings surfaces; corresponding API routes.
- **Description:** P239–P241 controls are meaningful, but normal users do not have equivalent end-to-end UI for allocation/correction/reconciliation, UEN position/evidence and emergency-review posture.
- **Evidence:** Current audit corpus identifies API-first implementations without matching web surfaces; P242 web unit count stayed unchanged across these backend waves. This is workflow coverage, not an assertion that APIs are stubs.
- **Impact:** API-capable operators can use the controls while ordinary accounting users cannot complete or inspect the same governance journey.
- **Severity:** Medium.
- **Recommended fix:** Build accessible settlement, UEN and break-glass panels with real envelopes, empty/error/expired states and step-up handling; add Playwright journeys for create, retry, correction, expiry and independent review.
- **Confidence:** **Reasoned** — source/corpus inference; this follow-up did not crawl every authenticated frontend route.
- **Prior relationship:** LSG17 UI parity half.

### LSG18-M13 — Email verification and admin-unlock audit edges need atomic hardening

- **Location:** `apps/backend/apps/core/services/auth_service.py`, `confirm_email_verification` and `unlock_member_account`.
- **Description:** Current source review identifies non-conditional email-token consumption and best-effort rather than critical audit emission for operator account unlock.
- **Evidence:** Latest same-build source audit contrasts email verification's read/save sequence with password reset's conditional update and identifies `critical=False` for ACCOUNT_UNLOCKED. This follow-up did not execute either flow.
- **Impact:** Concurrent verification clicks can both pass a stale `used_at` check; an audit failure may leave an admin unlock without fail-closed security evidence.
- **Severity:** Medium.
- **Recommended fix:** Consume with `UPDATE ... WHERE used_at IS NULL RETURNING`; assert one winner; emit ACCOUNT_UNLOCKED critically inside the same atomic block; add concurrency and audit-failure rollback tests.
- **Confidence:** **Reasoned** — secondary current-source finding; not independently executed or re-read in full here.
- **Prior relationship:** LSG17-M10.

## Low

### LSG18-L01 — Current-status prose overstates InvoiceNow scope and impedes review

- **Location:** README feature matrix/roadmap; CHANGELOG; DEPLOYMENT; API guide.
- **Description:** README's Complete label conflicts with outbound-only implementation scope, while very large narrative documents mix historical claims with current assurance.
- **Evidence:** Feature matrix says “Complete (Phases 1–4)” while current IRAS scope requires additional purchase/non-Peppol flows. The corpus repeatedly carries wave-era totals and historical addenda.
- **Impact:** Reviewers can mistake suite counts or prior closure prose for current regulatory coverage.
- **Severity:** Low.
- **Recommended fix:** Split generated current status from archived history; make residuals the release headline; use a precise outbound-Peppol scope statement and compliance matrix.
- **Confidence:** **Verified** by direct documentation read and IRAS comparison.
- **Prior relationship:** LSG9-L04; LSG13-I03; LSG17-L01.

### LSG18-L02 — UUID-interpolated sweeper SQL is safe today but fragile to copy

- **Location:** `apps/backend/apps/core/services/filing_break_glass_service.py`, `_expire_stale`.
- **Description:** The service interpolates a server-side UUID into a simple-protocol SELECT to work around read-only extended-protocol behavior.
- **Evidence:** Direct source shows an f-string query. The value is a typed server UUID and the comment explains the constraint; this is **not** reported as current SQL injection.
- **Impact:** Future contributors may copy the pattern with caller-controlled text or widen the input boundary during refactoring.
- **Severity:** Low.
- **Recommended fix:** Prefer a write-seam parameterized call; otherwise assert `uuid.UUID` immediately and test that non-UUID input cannot reach the query.
- **Confidence:** **Verified** by direct source read.
- **Prior relationship:** LSG17-L02.

### LSG18-L03 — Passing frontend suites still emit accessibility and `act()` warnings

- **Location:** `apps/web` contact-picker/auth-provider tests; banking dialog fixtures.
- **Description:** Latest independent frontend execution passed 1,316 tests but recorded React `act(...)` warnings and a Radix DialogTitle/Description warning.
- **Evidence:** Secondary output in report `2026-12-18_3`; this follow-up did not run LedgerSG's suite.
- **Impact:** Warnings can conceal timing regressions and leave dialog accessibility unverified despite green totals.
- **Severity:** Low.
- **Recommended fix:** Use `waitFor`/`act`, supply accessible dialog titles/descriptions, and gate new warnings without suppressing useful signals.
- **Confidence:** **Reasoned** secondary executed evidence.
- **Prior relationship:** LSG17-L04.

### LSG18-L04 — Schema header retains a stale 15-box design statement

- **Location:** `apps/backend/database_schema.sql` header.
- **Description:** v1.2.81 implements the 21-box model, but the header still describes “all 15 primary boxes.”
- **Evidence:** Direct raw-schema read shows Version 1.2.81 and that design bullet; current architecture and later rungs define Boxes 1–21.
- **Impact:** Documentation drift, not a calculation defect; it undermines the schema's source-of-truth role.
- **Severity:** Low.
- **Recommended fix:** Update to the 21-box model and add a schema-header truth assertion beside version/census gates.
- **Confidence:** **Verified** by direct source read.
- **Prior relationship:** New editorial finding.

## Informational

### LSG18-I01 — FILED is a local declaration, not myTax acceptance

- **Location:** GST filing declaration; `docs/ADR-P154-myTax-submission-integration.md`.
- **Description / Evidence:** LedgerSG records operator-entered filing references and statutory declarations; it does not submit F5/F7/F8 to myTax in the reviewed implementation. The boundary is disclosed, not a hidden stub.
- **Impact:** Users must still submit through myTax and retain the real acknowledgement; local FILED is not proof of IRAS acceptance.
- **Severity:** Informational / by design.
- **Recommended fix:** Keep the boundary prominent on every filing button, receipt, PDF and API envelope; require the actual myTax reference.
- **Confidence:** **Verified** documented/product boundary; no IRAS submission attempted.

### LSG18-I02 — All-zero Boxes 18–20 are valid for non-IGDS returns

- **Location:** `gst.return` `chk_box18_net` / `chk_box20_total`; IGDS filing rules.
- **Description / Evidence:** The zero escape is intentional for non-IGDS filers. A zeroed FILED row alone is not evidence of a computation defect. Report `2026-12-18_2`'s zeroed-row concern lacks enough reproduced IGDS context in the available excerpt to override the `_3` by-design analysis.
- **Impact:** Treating every zero row as a bug creates false findings; an IGDS-approved return with missing deferred GST still requires scenario-specific review.
- **Severity:** Informational / by design.
- **Recommended fix:** Preserve the non-IGDS escape; add an IGDS-approved positive-evidence test and include IGDS state whenever reporting zero-box anomalies.
- **Confidence:** **Reasoned** — regulatory interpretation/current contract; conflicting prior live evidence remains unresolved rather than inflated into a finding.

## 3. Recent schema regression review

| Wave | Version / commit | Change | Assessment | Residual / required proof |
|---|---|---|---|---|
| P236 | v1.2.77 / `45bea035` | Fail-closed `ON_ERROR_STOP`; base/per-currency balance arms; fiscal-period entry-date containment; server-forced `posting_txid`. | Closes base-only balance, entry-date and client-txid gaps at source; no dropped RLS/table control identified. | Held-volume proof must exercise each trigger, not only unchanged 42/141 census. |
| P239 | v1.2.78 / `89d5d440` | `gst.settlement_allocation`, append-only enforcement, three org-scoped policies; census 42/141 → 43/144. | Substantive partial/full/over/refund/correction lifecycle; no source-level regression found. | Cash/GL linkage, idempotency fingerprint and correction uniqueness remain. |
| P240 | v1.2.79 / `82e1a3c5` | `core.uen_claim`, expiry/release sweeper, three org-scoped policies; census 43/144 → 44/147. | Time-limited PENDING reservations and release-on-deactivation address permanent squatting while retaining duplicate protection. | Verification not a statutory-use gate; concurrent sweep needs isolation proof. |
| P241 | v1.2.80 / `d1f0da1c` | `core.filing_break_glass`, org-scoped expiry sweeper, three org-scoped policies; census 44/147 → 45/150. | Explicit expiring grants replace standing downgrade; read-only expiry computation avoids the P240 latent GET write. | Independent review remains operator attestation. |
| P242 | v1.2.81 / `52341b49` | `uq_filing_break_glass_one_active (org_id) WHERE status='ACTIVE'`, after the P241 table; census holds 45/150. | Correct dependency order in remediated source; apply helper checks index presence; later scans report no dropped controls. | No independent PG16/17 fresh load or held-volume upgrade in this follow-up. |

### 3.1 Schema conclusion

The source supports a **conditional no-source-regression** statement, not production certification. P236 adds previously missing journal backstops; P239–P241 are additive lifecycle tables/policies; P242's partial unique index appears after its table and has an existence probe. The project records a fresh-boot ordering defect caught and fixed before P242 completed. No removed RLS/table/audit control was identified in the reviewed rung history.

Required before production migration sign-off:

1. Fresh PG17 `ON_ERROR_STOP` load.
2. Held-volume v1.2.76→v1.2.81 upgrade with rollback and backup/restore.
3. Per-rung object/checksum history and prerequisites.
4. Direct `ledgersg_app` negative SQL.
5. Two-connection balance/date/txid/settlement/UEN/break-glass races.
6. Both-database 45/150 **plus object-specific assertions**.

Census counts alone are insufficient because columns, trigger bodies and indexes can drift while counts hold.

## 4. MFA and authentication assessment

### Credible controls at source

- TOTP enrollment/confirmation/deactivation, device lock ladders, anti-replay counter updates and atomic single-use recovery-code consumption.
- WebAuthn verification with maintained library boundaries, challenge kinds/TTL and sign-count clone handling.
- Session- and scope-bound step-up windows across registered privileged scopes.
- P229/P230 access and refresh cutoff propagation across business views; P242 breach-flag cutoff; cold `mfa_locked` frontend mapping.
- RLS and least-privilege definer hygiene as defence in depth. RLS mitigates application query defects; it does not make a compromised application role safe.

### Residuals

LSG18-M01/M02 preserve narrow revocation races; M10 exposes development envelope-key posture; M13 needs atomic email-verification/admin-unlock hardening; H02 leaves shared-identity accountability unresolved. No live MFA ceremony was induced on the shared account in this follow-up.

## 5. GST and regulatory assessment

| Area | Current assessment | Evidence boundary |
|---|---|---|
| F5 mixed supplies / credit notes / BCRS | Strong focused implementation and later same-build exact-arithmetic evidence | Secondary live evidence; not recomputed here |
| F7 correction lifecycle | Substantively closed: successors, source lineage, expiry and tombstones | Exact day-boundary time travel still required |
| F8 final return | Public creation/declarations and >S$10,000 retained-asset Box 1/6 compute/gates landed | Complete exception/exemption matrix still required |
| Settlement | Partial: append-only arithmetic/corrections landed; cash linkage, idempotency fingerprint and correction race open | M03/M04/M05 |
| UEN / filing governance | Partial: expiring claims and break-glass landed; verified-ownership gates and independent review open | M06/M07/M08 |
| InvoiceNow | **Incomplete for mandatory GST scope**: purchases/non-Peppol/coverage reconciliation missing | IRAS primary source + H03/M11 |
| myTax | Local FILED declaration with operator reference; not IRAS submission | Disclosed by design, I01 |
| Boxes 18–20 | Zero escape valid for non-IGDS; IGDS anomalies need approval context | I02; no inflated defect counted |

IRAS states that covered standard-rated supplies and purchases, zero-rated supplies and purchases, and exempt supplies are in scope, with specified exclusions. Invoice data is due by the earlier of the relevant return's filing date and due date. New voluntary GST registrants from 1 April 2026 are already within a mandatory phase; later phases apply to other populations.

Primary source: https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement

## 6. Prior-audit resolution matrix

**Closed** means current code/history supports closure, with execution caveats named. **Partial** means material implementation landed but a root-cause residual remains. **Open** means the finding persists. **By design** means the concern is not a defect under the stated regulatory scope.

| Finding family | Reports | Status | Current evidence / qualification |
|---|---|---|---|
| Published JWT signing key | All requested | **Open** | Runner fallback remains; latest same-build HMAC corroborates C01. |
| Public development / DEBUG / HTTP / cookies | All requested | **Open** | Development HTML and plaintext health directly re-observed. |
| Shared Owner / MFA | All requested | **Open** | Shared Owner remains documented boundary; latest same-build state used. |
| Invoice summary outstanding/overdue | 12-16_3 | **Closed** | P217 separation/netting and later checks; no contradictory current evidence. |
| Opening-capital journal over-block | 12-16_3 | **Closed** | Targeted control-account guard retained. |
| Negative journal amount → 500 | 12-16_3; 12-17_2 | **Closed** | Typed min_value refusal retained. |
| Unknown settings/create keys | 12-16_3; 12-17_1/_2 | **Closed** | Unknown-key typed 400 retained. |
| IGDS evidence-free toggle / labels | 12-16_3; 12-17_2 | **Closed** | Evidence triple/audit and declared-only-if-approved presentation retained; not re-run here. |
| Audit-emission transaction poisoning | 12-16_3 | **Closed** | Critical fail-closed vs non-critical savepoint split retained. |
| Audit writer missing organisation | 12-16_3 | **Closed** | Existence check and first-boot probes retained. |
| Merged audit vocabulary literals | 12-16_3 | **Closed** | P222 scanner/current scans report no merged words. |
| Journal tenancy / late INSERT / txid seal | 12-16_3; 12-17_1/_4 | **Closed** | P224/P226/P227/P236 key and trigger family present. |
| Base-only balance / period-date gaps | 12-17_1/_4 | **Closed** | P236 adds both backstops; direct PG17 replay required. |
| FX report basis | 12-17_1/_4 | **Closed** | P236 uses base_debit/base_credit; later same-build tie-out. |
| Tax-code PATCH silent-ignore | 12-17_3/_4 | **Closed** | P236 strict refusal; later same-build verification. |
| F7 succession / lineage / expiry | 12-16_3; 12-17_1/_2 | **Closed** | P231–P235 distinct successors/tombstones; clock boundary caveat. |
| F8 creation / retained-asset boxes | 12-16_3; 12-17_1/_2/_4 | **Closed** | P232/P237/P238 creation, declarations, gates and >S$10,000 compute. |
| GST settlement | All requested | **Partial** | P239 arithmetic/corrections landed; cash, idempotency and race remain. |
| UEN lifecycle | All requested | **Partial** | Neutral copy and expiring claims landed; statutory gate and sweeper remain. |
| Four-eyes / privileged MFA governance | All requested | **Partial** | Strict profile/emergency record landed; independence and public dev MFA remain. |
| Initial `mfa_locked` UI | 12-17_4 | **Closed** | Cold-login mapping and unit coverage present. |
| MFA arm/breach access revocation | 12-16_3; 12-17_4; 12-18_1 | **Partial** | TTL family closed; same-second/refresh residuals remain. |
| CORS / split-host reload | 12-17_2 | **Closed** | P200/P205 controls and later browser evidence. |
| Public login throttling | 12-17_2 | **Closed** | Latest same-build probe: 60×401 and 5×429; not repeated here. |
| User-effective security notices | 12-16_3; 12-17_2 | **Open** | Public mirror remains console/eager development delivery without real mailbox proof here. |
| Health-detail disclosure | 12-17_1 | **Closed** | Direct health exposes only status, connectivity, version and short SHA. |
| Migration portability / rung ledger | 12-18_1 | **Open** | Hardcoded apply helper/no history table directly verified. |
| InvoiceNow purchase / non-Peppol / C5 | 12-18_1 | **Open** | IRAS scope confirmed; outbound-only gap remains. |
| Boxes 18/20 all-zero escape | 12-16_3; 12-18_1 | **By design** | Valid for non-IGDS; IGDS-specific anomaly needs approval context. |

### 6.1 Per-requested-report conclusion

- **2026-12-16_3 · LSG9:** F7/F8 redesigns subsequently closed; settlement, UEN and four-eyes partial; deployment, envelope keys and user-effective notices open.
- **2026-12-17_1 · LSG11:** FX reporting and base/period/txid gaps closed by P236; settlement/UEN/governance partial; Critical/High containment remains.
- **2026-12-17_2 · LSG13:** F8 retained-asset completeness and public throttling closed by later evidence; settlement/UEN/governance partial; deployment remains.
- **2026-12-17_3 · LSG14:** Tax-code silent-ignore and schema banner drift closed; settlement/UEN/four-eyes partial; development and key findings remain.
- **2026-12-17_4 · LSG15:** `mfa_locked` UI, balance/date/FX/F8 closed; revocation improved but not absolute; statutory lifecycle residuals partial.
- **2026-12-18_1 · LSG16:** InvoiceNow scope, revocation races, settlement cash/idempotency, migration portability and legalEntityId open; UEN/break-glass partial.

No blanket “all findings closed” claim is supported. Core accounting/schema rows show substantial closure; statutory settlement/UEN/governance rows are partial; public containment and InvoiceNow scope remain decisive.

## 7. Verification ledger

### 7.1 Directly observed in this follow-up

| ID | Area | Method | Result | Confidence |
|---|---|---|---|---|
| D01 | Live API health | HTTPS GET `/health/` and `/api/v1/health/` | Both returned `healthy`, `connected`, `1.0.0`, `b6a59f9e`. | **Verified** |
| D02 | Plain transport | HTTP GET `/health/` | Same healthy JSON, no HTTPS redirect. | **Verified** |
| D03 | Public web | GET `/` | Turbopack HMR, next-devtools, `/app/.next/dev` paths and development metadata. | **Verified** |
| D04 | Login surface | GET `/login` | Email/password labels plus reset/registration links; no credentials submitted. | **Verified** |
| D05 | Source/build pin | GitHub commit API + health | Live build follows P242; later main commits are audit/deployment records. | **Verified** |
| D06 | Schema/apply source | Raw reads at live build | v1.2.81; 45/150 and index checks; hardcoded environment/no rung ledger confirmed. | **Verified** |
| D07 | Anonymous auth | GET `/api/v1/auth/me/` | Fetch tool gave generic failure without reliable status/body; no 401/404 claim. | **Unverifiable** |

### 7.2 Secondary same-build evidence — not re-executed here

- **Real browser journey:** report `2026-12-18_3` records login → dashboard, reload persistence, invoices/reports/banking/ledger/contacts/settings, logout, 375px mobile drawer and zero scoped axe violations/page errors.
- **GST scenarios:** exact mixed-supply F5/CN/BCRS figures, successive F7 lineage, F8 S$10,000.01 retained-asset Box 1=10000.01 / Box 6=900.00, and strict four-eyes/break-glass behavior.
- **Settlement/UEN:** partial/over/refund/correction math works; changed-payload idempotency reuse returned stale allocation; UEN deactivation released its claim.
- **Throttling:** 65 concurrent failed logins produced 60×401 and 5×429.
- **Frontend gates:** TypeScript/ESLint clean, 161 files / 1,316 Vitest tests passed, npm audit zero; warnings remain L03.

These are **Reasoned secondary evidence**, not this review's execution.

### 7.3 Not executed / unverifiable

- **Authenticated independent E2E:** not executed because available tools support GET/source fetches, not browser automation or arbitrary authenticated POST/PATCH. The supplied demo login and write journeys remain outstanding, not passed or failed.
- **Backend/full matrix:** 4,292 pytest, 86 Playwright, Ruff, mypy, RLS smoke and pip-audit were not run here. Repository totals are claims/secondary evidence only.
- **Database assurance:** no fresh PG16/17 load, held-volume upgrade, direct app-role negative SQL, two-user RLS, concurrency or backup/restore.
- **MFA ceremonies:** no TOTP enrol/replay/recovery/lockout, WebAuthn, step-up or concurrent revocation against the shared account.
- **External delivery:** no real SMTP, Storecove/IRAS accredited sandbox, MLR or myTax test. No AP delivery or IRAS acceptance is claimed.

## 8. Review dimensions and pre-mortem

| Dimension | Result |
|---|---|
| Correctness | Strong journal/F5/F7/F8 improvements; settlement idempotency and cash meaning remain defective for full reconciliation. |
| Security | Public key/development/shared-Owner posture dominates; CORS, RLS, typed errors and revocation are defence layers, not a cure for key disclosure. |
| Data integrity | Additive backstops are cohesive; settlement correction and UEN sweep races need concurrency proof. |
| Error handling | Typed envelopes are strong in secondary paths; legalEntityId and broad break-glass error mapping need earlier/narrower handling. |
| Performance | No scale/load claim; demo responsiveness is not a >100k-line benchmark; global sweep locking needs review. |
| Testing | Large focused suites and later frontend execution are valuable; this follow-up did not independently run them. |
| Maintainability | Service seams/regression gates are strong; non-portable migration helpers and huge current-status narratives create risk. |
| Regulatory compliance | F5/F7/F8 progress is real; InvoiceNow scope blocks Complete for in-scope businesses; myTax remains manual. |
| Dependency health | No independent LedgerSG pip/npm audit was run in this follow-up; no current vulnerability claim is inferred from badges. |

### Pre-mortem

1. **Token forgery:** contain and rotate before real identities/data; RLS cannot repair a public symmetric key.
2. **Silent settlement drift:** fingerprint idempotency and lock correction targets before automatic retries.
3. **Late InvoiceNow submission:** add a pre-filing coverage report that fails closed for in-scope uncovered documents.
4. **Held-volume schema drift:** record rung checksums and verify object-specific prerequisites before deployment.
5. **Concurrent security events:** linearize session versions and test real interleavings without sleeps.
6. **Partial provider/mail failure:** use bounded retries, idempotency, durable outboxes and user-effective alerts; never equate console output with delivery.

## 9. Prioritised remediation and acceptance evidence

| Priority | Action | Targets | Acceptance evidence |
|---|---|---|---|
| P0 | Contain public mirror | C01 H01 H02 M10 | Cloudflare Access externally verified; non-public JWT/MFA/AP keys rotated; every published candidate rejected; shared Owner withdrawn; old sessions fail. |
| P0 | Serve production profile | H01 M10 | HTTP→HTTPS + HSTS; no dev chunks/DEBUG; Secure cookies; enforcing CSP; 15-minute access TTL; real workers/SMTP. |
| P1 | Close InvoiceNow scope | H03 M11 L01 | Sales, purchases and non-Peppol submissions reconcile by earlier filing/due date in accredited sandbox; missing legalEntityId fails early. |
| P1 | Make settlement financial evidence | M03 M04 M05 | Cash/GL links reconcile; changed idempotency payload returns 409; correction race leaves one winner; evidence retained. |
| P1 | Enforce governance | M06 M07 M08 | Creator/filer cannot self-review; UEN gates follow verified/legacy policy; concurrent expiry yields one release/audit event. |
| P2 | Linearize session revocation | M01 M02 M13 | No-sleep same-second access/refresh tests pass; one session-version lock; email verification and unlock audits atomic. |
| P2 | Productize and migrate safely | M09 M12 L01 L02 L04 | Accessible web journeys; env-driven rung tools/history pass fresh PG17 and held-volume upgrades with checksums/rollback. |
| P2 | Re-run independent matrix | All scope limits | Raw 4292/1316/86 logs, two-user RLS, MFA ceremonies, concurrency, restore, real mailbox/AP evidence archived with zero unexplained skips. |

## 10. Required reproduction / completion runbook

Run the full matrix on an isolated Docker/PG17 host, using environment-injected secrets and disposable identities:

```bash
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg
git checkout b6a59f9e6a2892acdac0b74b84279ab21924d705
cat scripts/status_manifest.json
# Export all required Z_SANDBOX_* values through your secret manager.
# Never use public fallbacks for a shared deployment.
bash docker/run_z_sandbox_tests.sh
```

Non-mutating public smoke checks:

```bash
curl -fsS https://ledgersg-api.jesspete.shop/health/
curl -fsS https://ledgersg-api.jesspete.shop/api/v1/health/
curl -fsSI https://ledgersg.jesspete.shop/
```

Then use Playwright and synthetic per-run organisations for: login/logout/reload; two-user tenant isolation; mixed F5/CN/BCRS; F7 successive corrections and day-14/day-15 boundaries; F8 threshold/exception matrix; settlement retry/conflict/correction/cash reconciliation; UEN claim/expiry/verify/transfer; strict four-eyes and independent break-glass review; TOTP replay/recovery/lockout; WebAuthn and step-up; same-second revocation and concurrent refresh; mailbox/AP failure paths; and cleanup evidence. **Never arm/disarm MFA or write statutory records on the shared demo Owner.**

## 11. Final determination

**NO-GO for production or real regulatory reliance on the public mirror. GO only as a contained synthetic demo.** P236–P242 materially improve accounting, schema, MFA and GST correctness, and the requested prior audits are substantially—but not completely—resolved.

The defensible release statement is:

> Source review identifies no dropped control in the remediated v1.2.81 rung chain, subject to independent PG17 fresh/held-volume execution. Public key/development/shared-Owner posture blocks real data. InvoiceNow purchase/non-Peppol scope, settlement cash/idempotency integrity, governance independence and narrow revocation races remain open. Full independent authenticated E2E and backend/database assurance are still required.

---

### Artifact control

This Markdown report and the companion interactive viewer use the same typed finding/evidence source. No upstream commit, push, application fix, token forgery/replay, unsafe live deletion or unexecuted success claim was performed. Direct evidence is pinned to live build `b6a59f9e`; secondary evidence is explicitly attributed.
