# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit and Prior-Finding Reconciliation

| Field | Value |
|---|---|
| Report date | 2026-12-18 |
| Mode | Mode C — independent audit/review. No LedgerSG source, schema, test, credential, MFA device, or live accounting record was changed. |
| Audited repository snapshot | `nordeim/ledgersg` `main` @ `e5861f5e4908001552f4e9ddc4186e0ac62a3756` |
| Live API build | `b6a59f9e6a2892acdac0b74b84279ab21924d705` |
| Source/live relationship | GitHub comparison `b6a59f9e...e5861f5e`: two commits ahead; changed files are deployment/documentation records, not application or schema code. |
| Schema | `apps/backend/database_schema.sql` v1.2.81; 651,806 bytes; blob `62ef97463db845b2ba33bb297213e03c59c0982f` |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Requested prior reports | `2026-12-16_3`, `2026-12-17_1`, `2026-12-17_2`, `2026-12-17_3`, `2026-12-17_4` |
| Release decision | **NO-GO for real credentials, customer data, statutory books, production filing, or IRAS-mandated InvoiceNow use on the public mirror. Synthetic-demo use only after external access containment.** |
| Schema decision | **Conditional at source; no fresh PostgreSQL 16/17 load was executed in this review, so an independent fresh-boot/no-regression claim is not made.** |

> Engineering review, not legal advice, IRAS certification, an accredited InvoiceNow assessment, or a penetration test. **Verified** means directly observed through an executed HTTP/API/source fetch in this review. **Reasoned** means a conclusion traced through current source and primary documentation but not dynamically exploited. **Assumed** identifies an explicit premise. **Unverifiable** means the available environment could not establish the result. No password, access token, cookie, TOTP seed, recovery code, encryption key, or published signing-key value is reproduced.

---

## 0. Executive summary

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG16-C01 |
| High | 3 | LSG16-H01, LSG16-H02, LSG16-H03 |
| Medium | 9 | LSG16-M01 through LSG16-M09 |
| Low | 4 | LSG16-L01 through LSG16-L04 |
| Informational | 4 | LSG16-I01 through LSG16-I04 |
| **Total** | **21** | Deduplicated by root cause; deployment-only risks are identified separately from application defects. |

### 0.2 Decision in one page

1. **The P236–P242 remediation is substantial, not cosmetic.** Current source contains the journal balance/date/transaction-ID backstops, F8 retained-asset compute and file gates, append-only settlement allocations, expiring UEN claims, sole-filer break-glass records, the P242 partial unique index, and the breach-flag access cutoff. MFA anti-replay and recovery-code consumption use conditional updates, and step-up windows are session- and scope-bound.
2. **The public mirror remains unsafe for real data.** Its current web response contains Next development/HMR/devtools assets and server source paths; plain-HTTP health returns content without an HTTPS redirect. The current runner and refresh record still publish the development signing-key chain and deterministic Owner credential. The present live HMAC match was not re-run, so current key exploitability is **Reasoned**, not claimed as freshly verified.
3. **A new regulatory gap blocks an InvoiceNow “Complete” claim for businesses already in scope.** Current IRAS guidance requires covered **supplies and purchases**, including documents not issued over Peppol, to be submitted to IRAS by the earlier of the GST filing date and due date. LedgerSG’s reviewed integration maps only the organisation as supplier and has no purchase/received-document submission or “covered but never submitted” reconciliation workflow. This affects new voluntary GST registrants from 1 April 2026 now; later phases broaden the population.
4. **The settlement finding is only partially resolved.** P239 adds a useful immutable allocation ledger, but allocations are free-text declarations with no bank transaction, payment, or GL linkage. `SETTLED` means declarations sum to Box 8, not that cash has been reconciled. Reusing an idempotency key returns the original row without a request fingerprint, so a changed amount/reference can be silently treated as a retry.
5. **Two access-revocation races remain.** A pre-event access token minted in the same whole second as the cutoff survives by deliberate strict-`<` logic. The P242 regression test sleeps 1.1 seconds before asserting revocation, confirming the uncovered boundary. Refresh minting also explicitly remains non-linearized against a concurrent security-event stamp, leaving a narrower successor-token resurrection window.
6. **Governance closures need sharper claims.** Break-glass review is an operator-shell attestation with caller-selected `--as-user`, not an enforced independent reviewer. UEN verification is an operator evidence-reference workflow; PENDING claims are reservations, not proof of entity ownership, and are not shown to gate statutory filing or InvoiceNow transmission.
7. **The latest schema rider is correctly shaped at source, but migration operations are not production-portable.** The P242 partial unique index is present after the table it depends on in the current dependency-ordered DDL region, and its regression tests exist. However, the rung apply scripts hardcode sandbox paths, hostnames, database names, and credentials and there is no schema-migration ledger. Fresh-load success recorded by the project is not a held-volume upgrade proof.

### 0.3 Immediate actions

1. Put both public hostnames behind Cloudflare Access or withdraw them; preserve logs and keep only synthetic data.
2. Replace the effective JWT key with non-public high-entropy material, reject every published candidate at startup, revoke all sessions, and repeat the offline key check on an isolated stack. Rotate the development MFA/AP envelope keys as well.
3. Replace the shared Owner with disposable per-reviewer identities and organisations. Serve production Django/Next with `DEBUG=False`, standalone Next, HTTPS-only ingress, HSTS, Secure cookies, enforced CSP, production throttles, and real notification delivery.
4. Before claiming GST InvoiceNow compliance, implement or explicitly integrate the AP’s IRAS/C5 activation and reconciliation flow, cover purchases and non-Peppol documents, and prove coverage by the earlier filing/due date against an accredited sandbox.
5. Add real cash linkage to settlement allocations, request fingerprints for idempotency, and a linearized session-version model for security-event revocation.
6. Run fresh PG17 schema-load, held-volume upgrade, two-user RLS, MFA concurrency, F5/F7/F8 boundary, settlement concurrency, backup/restore, and real AP sandbox tests. Do not substitute suite counts or census counts for these checks.

---

## 1. Verification and honesty ledger

### 1.1 Performed in this review

| Area | Method and observed result | Confidence |
|---|---|---|
| Revision pinning | GitHub repository/commit/tree APIs resolved `main` to `e5861f5e`; schema blob metadata resolved v1.2.81 and size 651,806 bytes. | Verified |
| Live/source ancestry | GitHub comparison from live `b6a59f9e` to audited `e5861f5e` showed two documentation/deployment-only commits. | Verified |
| Live health | HTTPS `/health/` and `/api/v1/health/` returned `healthy`, `database=connected`, `version=1.0.0`, `build_sha=b6a59f9e`. | Verified |
| Plain transport | Plain-HTTP `/health/` returned the same healthy JSON rather than an HTTPS redirect. | Verified |
| Public web | `/` returned Next development chunks, Turbopack HMR/devtools references, and `/app/.next/dev` source paths. `/login` exposed the login form. | Verified |
| Anonymous endpoint behavior | Requests to `/api/v1/auth/me/` and a deliberately unknown API path failed in the fetch tool; it did not expose reliable status/body evidence, so no current 401/404 DEBUG claim is made from those calls. | Unverifiable |
| Required documentation | Current architecture, developer, README, deployment, API/CLI, Docker topology, environment, runner, refresh, and skills material reviewed through current heads and finding-bearing sections. Multi-hundred-KB historical addenda are not represented as line-by-line reads. | Verified as section-based review |
| Schema/remediation source | Current schema header/rider evidence, P239–P242 apply/test artifacts, journal invariant tests, F8 tests, UEN and break-glass services/models/commands inspected. | Verified at fetched source |
| MFA source | Current `mfa_service.py`, `auth_service.py`, `authentication.py`, and P242 cutoff tests inspected. | Verified at fetched source |
| GST source | Current calculation, return-service sections, serializers, views, F8 tests, settlement schema/model/plan/session contract inspected. | Verified at fetched source; the 4,538-line return service was not dynamically executed |
| InvoiceNow source | Storecove adapter, transmission service/tasks/views/models/settings, acknowledgement service, XML mapping, and routes inspected. | Verified at fetched source |
| Regulatory rules | Current IRAS F5/F8, F7, cancellation, IGDS, and GST InvoiceNow pages fetched directly. Current Storecove documentation search results used for integration questions. | Verified primary guidance |
| Prior findings | Five requested reports reconciled by root cause; prior evidence is not relabelled as this round’s execution. | Verified as documentary reconciliation |
| Skills | `code-review`, `code-review-and-audit`, `security-and-hardening`, and `verification-and-review-protocol` methods applied. Their orchestration scripts were not run and no scanner result is claimed. | Verified method use only |

### 1.2 Not executed or not established

- A local `git clone` was not available through the permitted workspace commands. The audit uses the GitHub API/raw source pinned to exact commits instead; no claim is made that a local clone or working-tree diff was run.
- No Docker daemon, PostgreSQL 16/17 instance, backend pytest suite, Vitest suite, Playwright runner, Ruff, mypy, TypeScript check, npm audit, pip-audit, RLS smoke, backup/restore, load test, or held-volume migration was executed. Repository-reported **4292 / 1316 / 86** results are evidence authored by the project, not fresh independent evidence.
- No authenticated POST, browser automation, MFA enrolment, TOTP replay, WebAuthn ceremony, GST computation/filing/payment mutation, organisation creation, AP transmission, or HMAC recomputation was performed. The supplied credential was not used, and **no live residue was created**.
- The full 651,806-byte schema and 225 KB return service were reviewed through fetched source, focused artifacts, tests, and current history, not executed line by line. Absence from a truncated fetch is never used alone as proof of absence; findings cite positive source or explicit contracts.
- Branch protection, production CSP/cookie headers, real SMTP, real Access Point configuration, SG Peppol Directory status, C5/IRAS activation, database encryption at rest, and production performance remain unverified.
- Prior Low/Informational rows not named in the reconciliation are grouped as not independently re-verified rather than silently marked closed.

### 1.3 Public-side effects

This review performed read-only GETs only. It created no users, organisations, sessions, documents, returns, allocations, MFA devices, or Access Point submissions. No destructive probe, token forgery/replay, credential reset, MFA change, or shared-demo mutation was attempted.

---

## 2. Architecture and trust boundaries assessed

LedgerSG is a Next.js/React frontend over Django/DRF services with unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines request transactions, transaction-local GUCs, membership checks, composite keys, and FORCE RLS. JWT access tokens are held in browser module memory; refresh tokens rotate through HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, per-device lock ladders, and scoped/session-bound step-up. GST filing is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery is asynchronous through Storecove, with MLR/IRAS acknowledgement fields and an exception queue.

The decisive boundaries are:

1. **HS256 signing key:** disclosure can become token-minting capability; RLS and MFA do not restore that trust boundary.
2. **Application database role:** RLS mitigates application query defects but does not make a compromised trusted role safe.
3. **Security-event time:** JWT `iat` has whole-second precision; revocation needs a session/version model that does not depend on ambiguous event ordering.
4. **Operator evidence:** UEN verification, filing references, payment references, IGDS declarations, and break-glass reviews can be attestations rather than externally verified facts.
5. **IRAS/AP boundary:** `FILED` is local. Peppol B2B delivery, IRAS C5 receipt, and statutory coverage are different states and must not share an unqualified “Complete” label.
6. **Deployment topology:** the public pair is explicitly the z-development mirror. Development controls are appropriate for loopback testing, not for internet-facing financial records.

---

## 3. Findings — ordered by severity

## Critical

### LSG16-C01 — The public development signing-key fallback remains in the effective JWT chain

- **Location:** `docker/run_z_sandbox_tests.sh` configuration exports; `docker/docker-compose-z-dev-sandbox.yml` `x-dev-env`; `apps/backend/config/settings/base.py` `SIMPLE_JWT.SIGNING_KEY`; `docker/z_sandbox_last_refresh_summary.md`.
- **Description:** The current runner still supplies a repository-published development signing-key fallback and Compose injects it into the development API, whose SimpleJWT configuration signs HS256 tokens with that key. The current refresh record continues to document the same development secret chain. No current production-only rejection of the published candidate was found in this path.
- **Evidence:** Current source and refresh configuration are directly present. Earlier independent reports verified an HMAC match against their own tokens on the same chain. This review did not obtain a fresh token and therefore does **not** claim a new live HMAC match. The key value is intentionally omitted here.
- **Impact:** If the published candidate remains effective, anyone with public source and a target user UUID may be able to mint accepted tokens, subject to user state, membership, lineage, revocation, and step-up checks. This threatens every tenant and all accounting evidence on the mirror.
- **Severity:** **Critical** for any non-synthetic deployment.
- **Recommended fix:** Gate the hostnames first. Remove the fallback, inject a non-public high-entropy key, refuse every published candidate in every settings profile, rotate/revoke all sessions, and store only redacted effective-key fingerprints as release evidence. Asymmetric signing may be a later improvement, but it is not a substitute for removing the current key.
- **Confidence:** **Verified** for the current configuration chain; **Reasoned** for current live exploitability; earlier live matches are historical evidence only.

## High

### LSG16-H01 — Internet-facing development serving and plaintext HTTP remain directly observable

- **Location:** Public web/API; `docker/docker-compose-z-dev-sandbox.yml`; `apps/backend/config/settings/development.py`.
- **Description:** The public web serves a Next development build and the API is configured as the development mirror. Plain HTTP is usable. Development settings enable DEBUG, console mail, longer token lifetimes, larger login budgets, and non-production cookie behavior.
- **Evidence:** The current `/` response includes Turbopack HMR, Next devtools, and development source paths. Plain-HTTP `/health/` returned 200 JSON with no redirect. Current Compose selects `config.settings.development`. Current unknown-route DEBUG output and cookie flags were not re-observed and are not asserted as fresh evidence.
- **Impact:** Development internals increase information disclosure; plaintext transport and development session/cookie/throttle settings weaken credential protection and abuse resistance. This is incompatible with real financial data.
- **Severity:** **High**.
- **Recommended fix:** Serve production Django and standalone Next with `DEBUG=False`, admin restricted or unmounted, HTTPS-only redirect/HSTS, Secure cookies, enforced CSP, production token lifetimes and throttles, real SMTP/workers, and no development chunks. Acceptance requires header/cookie matrices and a production 404 with no route map.
- **Confidence:** **Verified** for current web development artifacts, Compose profile, and plaintext HTTP; other development consequences are **Reasoned** from current settings.

### LSG16-H02 — Deterministic shared Owner credentials prevent containment and per-person accountability

- **Location:** Demo substrate/bootstrap documentation and current Docker refresh records.
- **Description:** The same published demo Owner credential is recreated by the substrate and remains part of the documented public mirror. A shared Owner can mutate organisations, financial records, filing state, and MFA configuration. Its present MFA state could not be checked without logging in.
- **Evidence:** Current source/refresh docs explicitly identify the deterministic credential and its Owner role. No current login or MFA-state result is claimed; the last prior report observed an MFA lock, illustrating why shared-account state is not durable evidence.
- **Impact:** Any reader can attempt Owner access or consume login/factor counters; actions cannot be attributed to a distinct human. A shared account also makes safe independent audit and revocation difficult.
- **Severity:** **High** for production; accepted only as an explicitly contained disposable-demo risk.
- **Recommended fix:** Disable the public shared Owner or gate it behind Cloudflare Access. Use per-reviewer disposable identities and organisations, unique random credentials, mandatory MFA, and automated cleanup. Never reseed a deterministic public Owner on a hostname carrying real data.
- **Confidence:** **Verified** for current published deterministic identity and role; current login/MFA status is **Unverifiable** here.

### LSG16-H03 — GST InvoiceNow scope is incomplete for businesses already subject to the 2026 requirement

- **Location:** `apps/backend/apps/peppol/services/{transmission_service,xml_mapping_service}.py`, routes/tasks/models; README InvoiceNow “Complete” claims.
- **Description:** Current IRAS guidance requires covered **supplies and purchases**, including documents not issued through Peppol, to reach IRAS by the earlier of the relevant GST filing date and due date. LedgerSG’s reviewed mapping treats the organisation as supplier and the contact as customer, with sales invoice/credit-note transmission. No purchase/received-document submission flow or reconciliation of all covered documents that were never submitted was found in the reviewed integration. `is_configured` does not establish C5/IRAS activation or SG Peppol Directory onboarding.
- **Evidence:** IRAS’s current GST InvoiceNow page explicitly includes standard-rated, zero-rated, and exempt supplies **and purchases**, states that non-Peppol documents must also be submitted, and gives the earlier-of filing/due-date deadline. Current Peppol routes expose transmission logs, settings, acknowledgements, and an exception queue, not purchase ingestion/submission or coverage reconciliation. The exception queue covers overdue/stuck/rejected transmissions, not required documents never attempted.
- **Impact:** A new voluntary GST registrant from 1 April 2026 can be non-compliant even while the product reports InvoiceNow/Peppol “Complete.” Later phases broaden the impact. Auto-transmit on approval does not prove complete or timely IRAS coverage.
- **Severity:** **High** for currently in-scope businesses; **Medium** as a forward-gap for later-phase organisations.
- **Recommended fix:** Implement a distinct GST InvoiceNow compliance ledger for sales and purchases, non-Peppol documents, exclusions, due dates, attempts, AP/IRAS evidence, and never-submitted coverage. Integrate and verify AP C5/IRAS activation and SG Peppol Directory registration. Rename current functionality to “Peppol B2B transmission” until an accredited sandbox proves the full requirement. Add end-to-end tests for covered purchases, non-Peppol invoices, credit/debit notes, exclusions, and filing/due-date boundaries.
- **Confidence:** **Verified** for the primary rule and reviewed source scope; live accredited-AP behavior is **Unverifiable** here.

## Medium

### LSG16-M01 — Same-second pre-event access tokens survive every access-cutoff security event

- **Location:** `apps/backend/apps/core/authentication.py` `CORSJWTAuthentication.get_user`; `apps/backend/apps/core/services/auth_service.py` `_pre_cutoff`; `apps/backend/tests/security/test_breach_flag_cutoff_p242.py`.
- **Description:** Revocation floors the cutoff to a whole second and rejects only tokens whose `iat` is strictly earlier. A token minted before the security event but within that same second therefore survives. This applies to the MFA/password/passkey/reset cutoff family and the new breach-flag cutoff.
- **Evidence:** `_pre_cutoff` explicitly documents the strict-`<`, same-second-survives rule. The P242 pre-flag token test calls `time.sleep(1.1)` before stamping the breach flag, so it does not cover the boundary. The source comment claiming every other pre-flag token dies is broader than the implemented guarantee.
- **Impact:** A stolen access token can remain valid for the rest of its TTL when revocation happens in its issue second. This is a narrow but real security-lifecycle gap, especially on the 60-minute development profile.
- **Severity:** **Medium**.
- **Recommended fix:** Add an integer `session_version`/security epoch to the user and every token; increment it atomically on every security event and require an exact match at resource access and refresh. Alternatively, maintain a same-second JTI deny set. Do not “fix” this by delaying users or guessing sub-second JWT timestamps. Add a regression test that mints the pre-event token and stamps the cutoff without sleeping, plus a fresh post-event login control.
- **Confidence:** **Verified at source**; dynamic exploit not run.

### LSG16-M02 — Refresh successor minting is not linearized with security-event revocation

- **Location:** `apps/backend/apps/core/services/auth_service.py` `_mint_time_cutoff` and refresh-rotation call path.
- **Description:** The refresh flow re-reads `access_revoked_before` immediately before a successor mint, but its own comment states that full linearisation is only registered. A security event can commit after this second read and before token creation/persistence; the successor then post-dates the cutoff and can revive the lineage.
- **Evidence:** `_mint_time_cutoff` explicitly describes the remaining mint-span race and the absence of a `SELECT FOR UPDATE` linearisation. The second read shrinks the window but does not eliminate it.
- **Impact:** A precisely timed refresh concurrent with password reset, MFA change, passkey change, or breach flagging can receive a valid successor after the intended global revocation.
- **Severity:** **Medium**.
- **Recommended fix:** Use one consistent `AppUser` row lock in both security-event stamping and refresh rotation, with documented lock ordering to avoid deadlocks. Evaluate the cutoff and create the successor under that lock, preferably using the session-version remedy in M01. Add two-connection barriers that force the event between the old read and the mint and assert no successor survives.
- **Confidence:** **Verified at source**; race not dynamically reproduced.

### LSG16-M03 — Settlement reconciliation does not reconcile to cash or the general ledger

- **Location:** `gst.settlement_allocation` DDL in `scripts/apply_p239_rung.py`; `apps/backend/apps/core/models/settlement_allocation.py`; P239 service contract.
- **Description:** P239 reconciles signed operator allocation rows to filed Box 8. The table contains amount/date/free-text reference but no bank transaction, banking payment, cash account, or journal-entry linkage. There is no database proof that money moved or that a settlement journal was posted.
- **Evidence:** The complete P239 column contract has no cash/GL identifier. The documented position state derives solely from allocation sums and the filed liability. The previous finding requested liability/cash reconciliation; this implementation closes liability arithmetic but not cash verification.
- **Impact:** `SETTLED`, `OVERPAID`, or `REFUND_RECEIVED` can be reached from unsupported declarations while cash and GST liability accounts remain unreconciled. This weakens accounting and statutory evidence.
- **Severity:** **Medium**.
- **Recommended fix:** Link each allocation to an organisation-scoped `banking.payment`, imported `bank_transaction`, or explicit journal entry; validate amount/date/currency/org and prevent duplicate cash reuse. Distinguish `DECLARED_SETTLED` from `CASH_RECONCILED` until linked evidence exists. Add an unmatched-cash exception queue and cent-exact GL/bank tie-out tests.
- **Confidence:** **Verified at source**.

### LSG16-M04 — Idempotent allocation replay has no changed-payload detection

- **Location:** `gst.settlement_allocation(return_id, idempotency_key)` and the P239 `record_allocation` contract.
- **Description:** The idempotency-first read returns the same row before other gates. The schema stores no canonical request hash, and the documented contract does not compare amount, type, payment date, reference, or reversal target. Reusing a key with a different payload can therefore return success for the original operation rather than a conflict.
- **Evidence:** The P239 plan/session says a retried key returns the same row before any gate; the complete DDL has no request-fingerprint column. Same-payload retry and uniqueness are useful controls, but they do not detect operator/client drift.
- **Impact:** A caller that retries with an amount/reference changed by mistake may believe the new instruction was recorded when only the old row was returned. This is an API correctness and financial-evidence problem, not a double-charge bug.
- **Severity:** **Medium**.
- **Recommended fix:** Canonicalise the mutable request fields, store SHA-256 with the original row, return the original only for byte-identical requests, and answer `409 idempotency_key_reused` for a mismatch. Include reversal target and allocation type in the fingerprint. Add same-key/different-amount, reference, date, type, and target tests, plus concurrent different-payload tests.
- **Confidence:** **Reasoned** from the explicit service contract and schema; the exact API response was not executed.

### LSG16-M05 — Break-glass “independent review” is an operator attestation, not an enforced independent control

- **Location:** `apps/backend/apps/core/management/commands/filing_break_glass_admin.py`; `apps/backend/apps/core/services/filing_break_glass_service.py`; `apps/backend/apps/core/models/filing_break_glass.py`.
- **Description:** The operator command accepts any existing account through caller-selected `--as-user` and stamps that account as reviewer. Shell access is the actual trust boundary; the product does not authenticate a distinct reviewer or establish reviewer independence. An ACTIVE grant is usable before review by design, with no review-by deadline.
- **Evidence:** `_operator` resolves an arbitrary supplied email/UUID. The command describes the result as independent review, while the model treats review as metadata that never affects grant usability. No second organisational reviewer exists by construction.
- **Impact:** Audit evidence can state “independent” without proving a distinct person, independent authority, or timely post-incident review. This is a governance gap, not a remote HTTP bypass—the command deliberately has no public endpoint.
- **Severity:** **Medium**.
- **Recommended fix:** Authenticate the operator through the host/IdP rather than a free identity argument; enforce `reviewed_by != created_by`, reviewer eligibility, and an immutable evidence reference. Add `review_due_at`, block subsequent grants for overdue unreviewed incidents, and alert on use without completed review. If shell-based post-review is the accepted design, label it “operator attestation” rather than proven independence.
- **Confidence:** **Verified at source** for identity selection and review semantics; organisational misuse is **Reasoned**.

### LSG16-M06 — UEN claim verification is not a statutory-use control and lacks a shown historical-identity safeguard

- **Location:** `apps/backend/apps/core/services/uen_claim_service.py`, `apps/backend/apps/core/management/commands/uen_claim_admin.py`, P240 API contract; Peppol supplier mapping.
- **Description:** P240 creates an organisation immediately with a PENDING UEN reservation. Verification is an operator evidence-reference action, not automated ACRA/CorpPass proof. The reviewed P240 lifecycle does not require VERIFIED status before GST filing or Peppol transmission. Expiry/release can clear the current organisation UEN while historical documents may still need the original legal identity.
- **Evidence:** `claim_uen_for_new_org` creates PENDING alongside a usable organisation; the API guide describes no filing/transmission gate tied to VERIFIED. `XMLMappingService._validate_peppol_requirements` checks only that a UEN exists, not its claim state. Operator verification accepts a free-text evidence reference. The report does not assert that historical rendering definitely changes; that specific impact needs a regression test.
- **Impact:** An unverified claimant can reach statutory workflows during the reservation window, and release/transfer semantics may complicate historical evidence if identity is read live rather than snapshotted.
- **Severity:** **Medium**.
- **Recommended fix:** Limit PENDING organisations to drafts; require VERIFIED—or a time-bounded, reviewed LEGACY exception—before filing and Peppol/IRAS transmission. Snapshot UEN/legal name/GST identity on every issued document and filed return so release/transfer never rewrites history. Record the evidence verification method, reviewer, and review date.
- **Confidence:** **Verified at source** for claim status and Peppol gate; statutory-gate absence is **Reasoned** from the reviewed lifecycle; historical-render impact is **Unverifiable** until tested.

### LSG16-M07 — Storecove configuration can report configured without its mandatory `legalEntityId`

- **Location:** `apps/backend/apps/peppol/models.py` `OrganisationPeppolSettings.is_configured`; `services/ap_storecove_adapter.py`; `services/transmission_service.py`; settings view defaults.
- **Description:** P81 correctly added `access_point_legal_entity_id` for Storecove’s mandatory DocumentSubmission field, but `is_configured` checks only active/provider/API URL/API key. A missing legal entity ID therefore passes configuration and fails later at the AP boundary.
- **Evidence:** The property’s boolean expression omits `access_point_legal_entity_id`; the adapter constructor and P81 comments identify it as mandatory; Storecove’s API documentation says `legalEntityId` (or a response-specific `receiveGuid`) is required. Settings creation does not supply it by default.
- **Impact:** Users see `status=configured` and can initiate a transmission that should have been refused locally, producing avoidable failed logs and operational confusion.
- **Severity:** **Medium**.
- **Recommended fix:** Add provider-specific validation requiring a positive legal entity ID for Storecove, and validate participant/routing prerequisites before creating a log. Return a typed `NOT_CONFIGURED` naming the missing field. Add tests for every partial configuration tuple and assert the AP is never called.
- **Confidence:** **Verified at source**; live AP failure not executed.

### LSG16-M08 — Schema rung application is host-specific and has no durable migration ledger

- **Location:** `scripts/apply_p239_rung.py` through `apply_p242_rung.py`; Docker refresh procedure.
- **Description:** The apply scripts hardcode an author-specific `psql` path, loopback host, two database names, and a static development password. They apply one rung at a time and check selected censuses/objects, but there is no `schema_migrations` table recording version, checksum, applied time, and result. The mirror’s routine remedy for multi-rung drift is volume wipe/re-init, appropriate only for disposable data.
- **Evidence:** Current scripts contain those fixed values directly. The P242 script exits on the first failed database and can leave databases at different states. Project documentation itself notes that census counts do not detect column/function-only drift.
- **Impact:** Fresh demo loads can be healthy while a held production volume is partially upgraded or silently missing a function/rider. Host-specific scripts are not a reliable enterprise migration path for irreplaceable ledgers.
- **Severity:** **Medium**.
- **Recommended fix:** Introduce ordered, transactional, environment-driven migrations with a durable ledger, checksums, backup/restore proof, per-database idempotency, and explicit forward-only recovery. Never require a wipe for real data. Verify full object/function/privilege definitions, not only table/policy counts. Keep sandbox-only helpers clearly labelled and out of production runbooks.
- **Confidence:** **Verified at source**; no current live drift is alleged.

### LSG16-M09 — The public development profile uses fixed MFA and Access Point envelope keys

- **Location:** `apps/backend/config/settings/development.py`; public development Compose profile.
- **Description:** Development contains fixed labelled throwaway keys for the MFA and AP encryption envelopes. Because the public mirror runs that profile, encryption at rest offers no meaningful additional boundary after a database/backup disclosure.
- **Evidence:** Current development settings and Compose profile are explicit. No live encrypted row was decrypted or accessed.
- **Impact:** Anyone obtaining the database or backup and the public source can potentially unseal TOTP device secrets and AP credentials. TOTP seed exposure undermines the second factor; AP key exposure can enable external invoice actions.
- **Severity:** **Medium** in the public mirror; acceptable only for isolated synthetic development.
- **Recommended fix:** Inject unique random envelope keys from the deployment secret manager, rotate using the existing previous-key dual-read mechanism, re-seal rows, revoke active AP credentials, and refuse published keys on any externally reachable boot.
- **Confidence:** **Verified at source**; data exploitation not attempted.

## Low

### LSG16-L01 — The manual Docker skill is stale against its own P242 runner and schema

- **Location:** `docker/z-sandbox-tests-execution_SKILL.md` §§0, 3, 5–6; compare `docker/run_z_sandbox_tests.sh` and `docker/README.md`.
- **Description:** The skill’s current header targets 4292/1316/86 and 45/150, but manual sections still tell operators to expect 42/141 and 1314; another section says 4117. Its localhost discussion also retains an older hardcoded `ALLOWED_HOSTS` statement after the environment seam landed.
- **Impact:** Following the manual fallback can produce false census failures and misleading assurance. The canonical runner is current, so this is not a schema defect.
- **Severity:** **Low**.
- **Recommended fix:** Generate every expected count and census from `scripts/status_manifest.json` and the schema header at run time; test manual commands as well as the runner.
- **Confidence:** **Verified**.

### LSG16-L02 — Schema/model comments retain contradictory contracts

- **Location:** `apps/backend/database_schema.sql` top banner; `apps/backend/apps/core/models/{uen_claim,filing_break_glass}.py` docstrings.
- **Description:** The schema banner says “all 15 primary boxes” although the implemented form has Boxes 1–21. Model comments still describe position reads as materialising expiry, while current services deliberately compute expiry without writes under the read-only GET doctrine.
- **Impact:** Operators can form the wrong filing and transaction model, and future edits may reintroduce the read-only 500 that P241 fixed.
- **Severity:** **Low**.
- **Recommended fix:** Update comments in the same change as behavior and add a documentation assertion for the 21-box and compute-only-read contracts.
- **Confidence:** **Verified**.

### LSG16-L03 — UEN and break-glass window settings accept unsafe durations

- **Location:** `apps/backend/apps/core/services/{uen_claim_service,filing_break_glass_service}.py` `_window_days`; base settings.
- **Description:** Both helpers coerce to `int` and otherwise fall back, but do not enforce a positive upper-bounded range. A very large value creates a long-lived UEN squat or emergency filing grant; zero/negative values cause immediate expiry and availability surprises.
- **Impact:** A configuration typo can silently weaken the exact time limits introduced to close governance findings.
- **Severity:** **Low**.
- **Recommended fix:** Validate at boot with explicit ranges and actionable errors; keep conservative defaults and test zero, negative, non-numeric, and excessive values.
- **Confidence:** **Verified at source**.

### LSG16-L04 — Current assurance wording exceeds the demonstrated scope

- **Location:** README production/InvoiceNow/performance claims and current status surfaces.
- **Description:** “Production Ready,” “InvoiceNow/Peppol transmission Complete,” and precise cache/query/API performance figures coexist with a development public mirror, the H03 scope gap, no current live AP proof in the reviewed evidence, and no reproducible benchmark artifact in this review.
- **Impact:** Release consumers may mistake test count and local readiness for production/compliance certification.
- **Severity:** **Low**.
- **Recommended fix:** Separate verified, reasoned, and unverified claims in the README itself; link raw benchmark/AP evidence and scope every readiness statement to a deployment profile and regulatory phase.
- **Confidence:** **Verified for wording and current contrary evidence**; performance itself is **Unverifiable**.

## Informational

### LSG16-I01 — No independent fresh-schema regression verdict is available

The latest P242 index and its placement/tests are present at source, and project records report clean PG17 fresh loads with 45/150. This review did not execute PostgreSQL. Therefore the correct statement is **“no new schema regression confirmed at source; fresh-boot and held-volume behavior remain independently unverified,”** not “the schema is proven regression-free.”

### LSG16-I02 — Storecove status/evidence route needs an accredited sandbox contract test

`StorecoveAdapter.check_status` calls `GET /api/v2/document_submissions/{id}`. Storecove’s current getting-started/API material prominently documents `/document_submissions/{guid}/evidence` (and evidence types), while another Storecove FAQ still describes the base URL for status. This is a **Reasoned integration risk, not a confirmed defect**. Prove the exact deployed route and response schema in sandbox; consider the evidence endpoint and webhook path rather than relying on the ambiguous legacy route.

### LSG16-I03 — Local `FILED` remains a declaration, not IRAS acceptance

The API guide correctly describes record-then-transcribe and keeps myTax/Corppass integration deferred. Filing references are operator supplied. This is an acceptable disclosed boundary, provided every receipt, dashboard badge, export, and marketing statement retains it.

### LSG16-I04 — Assurance areas not measured

No dependency vulnerability, scale, concurrency throughput, browser accessibility, branch-protection, real notification, backup/restore, or production AP verdict is issued. The project’s reported scans/tests may be useful evidence, but they are not independently reproduced here.

---

## 4. Recent `database_schema.sql` regression assessment

### 4.1 What current source supports

| Wave | Current source evidence | Assessment |
|---|---|---|
| P236 / v1.2.77 | Journal tests target base-vs-transaction consistency, per-currency balance, entry-date/fiscal-period containment, INSERT transaction-ID coercion, and fail-closed `ON_ERROR_STOP`. | Material closure of prior executed DB counterexamples; execution not rerun here. |
| P237 | Filing strict-MFA profile, F8 box-completeness gate, settlement amount floor, neutral UEN copy, F7 expiry ordering. | Appropriate typed service gates; deeper lifecycle work assessed separately. |
| P238 | F8 tests cover S$10,000.01, straddling actual supplies, idempotent recompute and exceptions. | Correct qualifying class and box identities at source; current IRAS agrees Box 1/6 treatment. |
| P239 / v1.2.78 | New settlement table has positive amounts, idempotency uniqueness, POSTED/REVERSED states, append-only trigger, three org RLS policies, no DELETE grant. | Strong evidence-ledger improvement; M03/M04 remain. |
| P240 / v1.2.79 | UEN claims have PENDING/VERIFIED/expiry/release/transfer states, operator audit actions, three RLS policies, lazy release. | Squatting window is bounded; M06 remains. P241 compute-only read rider addresses the stale-GET 500 class. |
| P241 / v1.2.80 | Break-glass records, org-scoped expiry, strict sole-filer conditions, critical audit events, payment MFA gates. | Useful emergency governance; M05 remains. |
| P242 / v1.2.81 | Partial unique `uq_filing_break_glass_one_active (org_id) WHERE status='ACTIVE'`; both banners v1.2.81; placement after table creation; typed race mapping test. | Correct at source. The race-mapping test mocks `IntegrityError`, so it proves error translation, not two-connection uniqueness by itself; the separate direct duplicate test addresses the DB invariant. |

### 4.2 Regression controls that are genuinely strong

- `ON_ERROR_STOP` is set in the schema itself, closing the bare `psql -f` continuation problem.
- The P242 partial index avoids over-blocking EXPIRED/REVOKED history while enforcing one ACTIVE grant.
- New tenant evidence tables use FORCE RLS and app-role grants rather than relying only on service filters.
- F8 compute uses current IRAS’s qualifying class: assets with input tax claimed plus assets obtained as part of a going-concern transfer; the whole-business going-concern exception and S$10,000 “exceeds” boundary are distinguished.
- Filing presentation keeps exact subledger values internally and exposes whole-dollar `filing_amounts` outside Boxes 6/7, matching current IRAS guidance.
- Schema version banners are aligned at v1.2.81, resolving the prior banner drift.

### 4.3 Required schema proof before production

1. Load the exact v1.2.81 file with `ON_ERROR_STOP=1` into empty PG17 dev/test databases; capture full logs.
2. Upgrade a copy of a real-shaped v1.2.76 volume through v1.2.77–v1.2.81 without a wipe; compare columns, constraints, indexes, triggers, function bodies, grants, RLS policies, and audit vocabulary against fresh load.
3. Run direct app-role negative probes for both currency dimensions, period dates, forged transaction IDs, late inserts, duplicate ACTIVE grants, cross-org allocations/claims, definer EXECUTE, and terminal updates/deletes.
4. Run two-connection races for break-glass creation, settlement correction/idempotency, UEN claim/release, MFA TOTP/recovery, and refresh/security-event revocation.
5. Dump and restore the result, re-run health and accounting tie-outs, and record checksums. A 45/150 census alone is not acceptance evidence.

---

## 5. MFA assessment

### Effective controls visible at source

- TOTP verification uses maintained `pyotp`, a ±1-step window, and a persisted last-used counter. `_record_success` places the anti-replay predicate in the UPDATE, so a concurrent second use loses.
- Recovery-code consumption is a conditional single-row UPDATE, closing check-then-set replay. New codes are high-entropy and only hashes are stored.
- Enrollment is serialised on the user row; device verification uses row locks. Lock accounting uses atomic `F()` updates and an in-database escalation ladder.
- Enrollment/disarm requires password re-authentication; disarm also requires scoped step-up and revokes sessions with critical audit emission.
- Step-up scopes are registry-validated and the stamped scope set equals the registry. Windows require the same session lineage ID.
- Production defaults require filing MFA for privileged filers, including both GST payment seams. The emergency record never substitutes for a credential.

### Residuals

- M01 and M02 mean “logout everywhere” is not absolute at same-second and refresh-mint boundaries.
- M09 makes envelope encryption ineffective after a public-development database/backup disclosure.
- Current live MFA state, browser error mapping for initial `mfa_locked`, actual anti-replay behavior, WebAuthn clone detection, recovery under lock, and operator unlock were not executed. The latest web test-count increase is consistent with a login fix but is not used as proof of browser behavior.

---

## 6. GST and regulatory assessment

| Area | Current assessment | Confidence |
|---|---|---|
| F5 arithmetic and presentation | Decimal arithmetic, derived boxes, Box 13 non-negative rule, Box 6/7 cents, other filing amounts whole-dollar, and IGDS-specific Boxes 18–21 align with current IRAS at source. | Reasoned from current source + primary rule; no current live computation |
| F7 corrections | Successive lineage and 14-day request expiry are materially improved. Current IRAS also has a five-year correction boundary; a dedicated current boundary test should be included in the rerun matrix rather than inferred from missing excerpts. | Partial source evidence |
| F8 final return | P237/P238 address the previously executed zero-box retained-asset defect, including actual/deemed supply coexistence and exception classes. | Closed at source, live re-proof required |
| Settlement | Partial/full/excess/refund/correction states and immutable evidence are real; cash linkage and changed-payload idempotency are open. | Partial |
| IGDS | Approval evidence, declared-vs-verified wording, audit words, and IGDS-only box presentation are consistent with current IRAS. Actual Comptroller approval remains external evidence, not something software can infer. | Reasoned |
| UEN | Time-limited reservation and audited operator transfer improve squatting recovery; statutory use and historical identity need controls. | Partial |
| InvoiceNow | PINT-SG mapping, AP idempotency, asynchronous delivery, acknowledgement queue, and AP credential sealing are meaningful. Current mandatory scope/coverage/activation is not complete. | Open H03/M07/I02 |
| Records | IRAS requires at least five years, including after cancellation. Append-only patterns help, but production retention also requires backup/restore and hard-delete/cascade testing. | Partial operational proof |
| myTax | Deferred and disclosed; no direct IRAS submission is claimed by this audit. | Verified documentary boundary |

Primary regulatory sources consulted:

- [IRAS — Completing GST returns (F5/F8)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns)
- [IRAS — Correcting Errors Made in GST Return (F7)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7))
- [IRAS — Cancelling GST registration](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration)
- [IRAS — Import GST Deferment Scheme](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds))
- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement)

---

## 7. Prior-audit resolution matrix

**Status meanings:** **Closed at source** = current implementation/tests support closure but this round did not rerun the journey. **Partial** = material remediation exists but a named residual remains. **Open** = current source/live evidence still supports the finding. **By design** = not a defect under current IRAS/application scope. **Not re-verified** = no silent closure inferred.

### 7.1 Deduplicated root-cause roll-up

| Prior root issue | Current status | Current evidence / residual |
|---|---|---|
| Published JWT signing key | **Open — C01** | Current fallback/configuration remains; fresh live match not run. |
| Public development serving, DEBUG/HTTP/cookies | **Open — H01** | Current Next development artifacts and plaintext HTTP verified; other subclaims reasoned from current settings. |
| Shared deterministic Owner | **Open — H02** | Current substrate/refresh records preserve it; current MFA state unknown. |
| F7 terminal reuse, lineage, request expiry | **Closed at source** | P231/P237 lineage and expiry work; day-boundary and five-year tests still required. |
| F8 public creation/declaration | **Closed at source** | P232 routes and prior executed evidence; not rerun. |
| F8 retained-asset Box 1/6 completeness | **Closed at source** | P237 file gate + P238 compute tests; live re-proof required. |
| Settlement nominal one-shot/unreconciled | **Partial — M03/M04** | P237/P239 add exact liability and allocations; cash linkage/fingerprint remain. |
| UEN squatting/oracle/recovery | **Partial — M06** | P237 neutral copy + P240 claims; statutory-use/history controls remain. |
| Maker-checker and privileged MFA | **Partial — M05** | Production strict filing/payment MFA and break-glass landed; reviewer independence remains. |
| Access tokens surviving MFA/security events | **Partial — M01/M02** | P229/P230/P242 cutoffs cover more surfaces; same-second and refresh races remain. |
| MFA/AP development envelope keys | **Open — M09** | Current public development profile retains fixed keys. |
| Base-vs-transaction journal balance | **Closed at source** | P236 backstop and direct negative test family. |
| Entry date outside fiscal period | **Closed at source** | P236 period-window trigger/test family. |
| Client-writable posting transaction ID | **Closed at source** | P236 INSERT coercion/test family. |
| P&L / Balance Sheet base-currency basis | **Closed at source per P236 remediation record** | Not independently re-executed in this review; include FX report oracle in rerun. |
| Tax-code statutory PATCH silent-ignore | **Closed at source** | P236 update serializer now declares pass-through statutory fields and service adjudicates immutability. |
| Schema version banner drift | **Closed** | Current head/tail both v1.2.81. |
| Missing `ON_ERROR_STOP` | **Closed at source** | `\set ON_ERROR_STOP on` is present near schema start. |
| Missing-comma audit vocabulary | **Closed at source; execution rerun required** | P222 scanner/live-census controls remain part of project evidence; no merged-word issue newly found. |
| Journal tenancy/late INSERT lineage | **Closed at source** | P224/P226/P227/P236 layered controls; exact pooler/interleaving rerun required. |
| IGDS evidence-free declaration and misleading label | **Closed at source** | P221/P223 evidence/label/write paths; actual external approval remains operator evidence. |
| Negative journal 500 and settings unknown-key success | **Closed at source** | Typed validation/refusal family retained; no current live probe. |
| Audit emission poisoning / org existence | **Closed at source** | P223/P233 writer/savepoint/trigger controls; direct app-role rerun required. |
| MFA resolver PUBLIC EXECUTE/binding | **Closed at source** | P220 resolver/EXECUTE remediation; fresh definer census not rerun. |
| Step-up scope coverage | **Closed at source** | Stamped scope set equals registry in current MFA service. |
| `chk_box18/20` all-zero escape | **By design** | Current IRAS makes Boxes 18–21 IGDS-specific; non-IGDS zero/blank representation is intentional, not proof of a wrong return. |
| Health detail disclosure | **Improved/closed for reviewed body** | Current public body is status/database/version/build SHA only; build provenance is intentionally public. |
| Split-host reload | **Closed per current deployment record** | Session-hint domain knob and prior live proof; not browser-tested here. |
| Initial `mfa_locked` web error mapping | **Reasoned closed; not independently verified** | Current login changed with two added web tests at P242; no browser MFA-lock journey run. |
| Public throttling | **Open/Not freshly probed** | Development budgets remain high; no 61st-attempt/429 test run. |
| Security notifications | **Partial/Not freshly verified** | Outbox and production SMTP implementation exist; current mirror console/eager delivery is not user-effective proof. |
| Documentation/status drift | **Partial — L01/L02/L04** | Current manual skill and assurance wording still drift despite stronger corpus gates. |
| Dependency findings | **Not re-verified — I04** | No npm/pip audit run; no vulnerability claim made. |
| Performance/scale/restore | **Not re-verified — I04** | No benchmark or restore run. |

### 7.2 Per-report conclusions

- **`Independent_Code_Review_Audit_Report_2026-12-16_3.md` (LSG9):** Its F7/F8/UEN/settlement/governance forward register is no longer wholly open. F7, F8 creation/completeness, and journal/schema rows materially closed; settlement, UEN, break-glass review, access cutoff, deployment keys, shared Owner, and dev serving are open or partial as mapped above. Its `chk_box18/20` concern is now treated as intentional non-IGDS representation under current IRAS.
- **`…2026-12-17_1.md` (LSG11):** The three executed journal invariants have direct P236 backstops. Settlement/UEN/filing governance received P239–P241 implementations but are only partial for the reasons in M03–M06. The published key/dev/shared-Owner findings persist. Base-report closure is accepted from the remediation record only and explicitly queued for independent FX verification.
- **`…2026-12-17_2.md` (LSG13):** Its live F8 defect has a targeted compute/file remediation; successive F7 lineage is substantially closed. The S$0.01 settlement class now has typed refusal plus a real allocation ledger, but not real cash reconciliation. InvoiceNow’s broader statutory scope was not closed by the Peppol work and is newly elevated here.
- **`…2026-12-17_3.md` (LSG14):** The tax-code silent-ignore and schema banner rows are closed. Deployment/key/Owner/throttle risks persist. UEN/settlement/filing rows are partial. The report’s access-revocation “same-second residual” was accurately documented and should not have been treated as complete elimination.
- **`…2026-12-17_4.md` (LSG15):** The two direct DB counterexamples are addressed by P236; F8 and settlement received P238/P239; the breach-flag cutoff gained P242. The same-second boundary remains, so RB2/Y18 is only **substantially** rather than absolutely closed. The initial `mfa_locked` UI row is marked reasoned-closed from the current web change record, not freshly verified.

**Overall prior-audit verdict:** substantial resolution, but a blanket “all findings closed” statement is unsupported. The correct state is a smaller set of persistent deployment risks plus specific residual correctness/governance gaps and new InvoiceNow/compliance findings.

---

## 8. Real-world E2E validation plan

### 8.1 Safety and evidence rules

- Use an isolated per-run reviewer identity and organisation. Do not mutate the shared demo Owner, its MFA state, its canonical returns, or its settings.
- Public tests: read-only checks, login/session journeys, and synthetic data only. Security races, direct SQL, clock travel, and destructive concurrency belong on an isolated PG17 stack, not the public tunnel.
- Store tokens in process memory only; never print them. For an offline key check, use only the tester’s own token; do not forge/replay another user’s token.
- Prefix every artefact with a unique run ID and record IDs in a private evidence log. Use the established compactor/teardown rather than hard-deleting statutory evidence.
- Capture full HTTP status/error envelopes and full suite logs. A healthy endpoint, 45/150 census, or truncated test tail is not acceptance evidence.

### 8.2 Scenario matrix

| ID | Scenario | Expected evidence | Where |
|---|---|---|---|
| E01 | HTTPS health + build ancestry | Healthy/connected plus build SHA; source comparison contains no unexpected app/schema delta. | Public |
| E02 | Plain HTTP and production headers | After hardening: HTTP redirects to HTTPS; HSTS, enforced CSP, Secure cookies, no development chunks/DEBUG output. | Public after containment |
| E03 | Login, reload, logout | Login lands on dashboard; full reload retains session; logout invalidates refresh and returns to login. | Public isolated identity |
| E04 | Anonymous and tenant negatives | Anonymous business API 401; User A cannot read/write Org B by ID; revoked membership fails closed. | Public + isolated two-user |
| E05 | Own-token signing-key check | Every published candidate fails; new effective fingerprint differs; old sessions revoked. No other-user forgery. | Isolated stack |
| E06 | Mixed F5 oracle | SR 999.99 + ZR 1000 + exempt 250 + OS 10 − SR credit 100 gives Box1 899.99, Box2 1000, Box3 250, Box4 2149.99, Box6 81.00, Box13 2159.99; Box13 OOS disclosure 10.00. | Isolated synthetic org |
| E07 | Filing presentation | Filing amounts outside Boxes 6/7 omit cents; Boxes 6/7 keep cents; negative values accepted except Box 13; derived boxes tie exactly. | Isolated |
| E08 | F7 lifecycle | Two successive F7s have distinct IDs/source chain/revised full figures; day-14 expiry refuses; correction older than five years is explicitly adjudicated. | Isolated with clock control |
| E09 | F8 asset matrix | S$10,000 vs S$10,000.01; claimed/unclaimed/acquired-going-concern; whole-business exception; mixed actual/deemed supply; idempotent recompute; Boxes 1/4/6/8 exact. | Isolated |
| E10 | Settlement state machine | Full, partial, over, refund, sub-S$5, duplicate retry, changed-payload conflict, two concurrent payments, correction and double-reversal reconcile to liability and linked cash to the cent. | Isolated |
| E11 | MFA anti-replay and recovery | Two concurrent submissions of one TOTP yield one success; one recovery code yields one success; lock escalation works; new-shape recovery works under lock; notifications contain no secret. | Isolated |
| E12 | Revocation boundaries | Pre-event token minted with no sleep is refused after MFA/breach/password events; concurrent refresh cannot mint a successor across the event; fresh post-event login works. | Isolated two connections |
| E13 | UEN lifecycle | PENDING can draft but not file/transmit; expiry releases exactly once; concurrent claims have one winner; transfer preserves historical document identity; LEGACY is reviewed/time-bounded. | Isolated |
| E14 | Break-glass governance | Only strict sole-filer shape can create; one ACTIVE under concurrency; expired/revoked never open filing; reviewer==creator refuses; overdue unreviewed use alerts/blocks next grant. | Isolated |
| E15 | InvoiceNow configuration and scope | Missing legalEntityId refuses before AP; sandbox submission receives 201/TRANSMITTING; actual evidence/webhook drives terminal state; purchases and non-Peppol covered documents are submitted by earlier filing/due date; excluded transactions are not sent. | Accredited AP sandbox |
| E16 | Schema fresh/upgrade/restore | Fresh v1.2.81 and v1.2.76→v1.2.81 held-volume schemas match; direct negative SQL passes; dump/restore preserves all invariants and financial tie-outs. | Isolated PG17 |
| E17 | Notification and partial network failure | SMTP/AP timeout, 429, 500, malformed ack, retry idempotency and dead-letter/exception queues are actionable; no secret appears in logs. | Isolated + AP sandbox |
| E18 | Browser accessibility/mobile | Keyboard-only MFA/filing dialogs, visible focus, no axe serious/critical findings on tested pages, 375px no horizontal overflow, reduced-motion journey. | Public read-only + isolated workflows |

### 8.3 Canonical project suite rerun

On a Docker host with no real data, use the repository’s exact current procedure:

```bash
bash docker/run_z_sandbox_tests.sh
```

Require full logs showing the manifest-derived backend/web/e2e totals, 45/150 on both fresh databases, no skipped forced-reset/MFA journeys, and restored plain configuration. Then run E05–E18 above; the canonical suite does not cover every acceptance boundary identified here.

---

## 9. Review-dimension coverage and pre-mortem

| Dimension | Result |
|---|---|
| Correctness | Strong focused remediations; settlement cash semantics, idempotency mismatch, revocation races, and InvoiceNow scope remain. |
| Security | Public signing/development/shared-Owner posture blocks release. MFA concurrency is otherwise thoughtful; revocation needs a versioned model. |
| Data integrity | RLS, composite keys, exact balance, tombstones, and append-only patterns are substantial. Held-volume migration and cash/GL tie-out need proof. |
| Error handling | Typed domain refusals are consistently better than generic 500s. Storecove partial configuration should fail before network activity. |
| Performance | Not measured. Existing numeric performance claims are not certified by this review. |
| Testing | Focused tests are valuable, but some labels exceed what mocks prove. Real concurrency/fresh-upgrade/AP/restore tests remain necessary. |
| Maintainability | Service boundaries are clear; oversized narrative docs, stale manual runbooks, and host-specific migration scripts impede safe operation. |
| Consistency | Schema banners and canonical runner improved; manual skill and assurance wording still drift. |
| Dependency health | Not independently scanned; no assertion of zero vulnerabilities. |
| Regulatory compliance | F5/F8/IGDS guidance aligns in important areas. InvoiceNow statutory coverage is incomplete for currently affected businesses. |

### Pre-mortem

1. **Malformed/malicious input:** typed serializers and DB checks cover many classes; continue fuzzing money, dates, UUIDs, UENs, manual boxes, idempotency keys, token claims, and ack payloads.
2. **Concurrency:** conditional updates are strong in MFA; revocation, settlement changed-payload races, UEN release, and break-glass creation still require real two-connection tests.
3. **Scale:** no >100k-document/ledger benchmark, query-plan review, queue-drain test, or pagination soak was run.
4. **Partial network failure:** AP/SMTP timeout/retry logic exists, but actual evidence routes, dead-letter behavior, and duplicate prevention need sandbox failure injection.
5. **Empty/null/legacy data:** LEGACY UEN holders, pre-rung paid returns, null IGDS states, and pre-declaration filings need explicit migration/read tests.
6. **Upgrade failure:** a rung can succeed on one database and fail on another; a migration ledger and restore drill are mandatory before real data.
7. **Secret disclosure:** rotate JWT/MFA/AP keys and revoke sessions before log/backup analysis; never print decrypted evidence in audit artifacts.
8. **Regulatory scope change:** InvoiceNow phases broaden through 2031; coverage rules and exclusions need versioned regulatory fixtures and review dates, not a one-time “2026 compliant” badge.

---

## 10. Prioritized remediation and acceptance gate

### P0 — containment and key custody

- Gate/withdraw public hostnames; rotate JWT/MFA/AP keys; revoke sessions/AP credentials; replace shared Owner; move to production serving and HTTPS-only.
- **Accept:** no public candidate validates an own-token signature on isolated stack; old sessions fail; no development artifacts/DEBUG; HTTP redirects; per-user MFA-backed identities; real notification delivery.

### P1 — statutory correctness and trust evidence

- Implement InvoiceNow full scope/coverage/activation; link settlement to cash/GL; require verified UEN for statutory use; enforce independent break-glass review.
- **Accept:** accredited AP sandbox proves sales+purchases+non-Peppol coverage and evidence by earlier filing/due date; unmatched declarations cannot read cash-reconciled; PENDING UEN cannot file/transmit; reviewer independence and overdue review are enforced.

### P2 — revocation, idempotency, and schema operations

- Add session versions, allocation request fingerprints, provider-specific configuration validation, bounded lifecycle windows, and durable environment-driven migrations.
- **Accept:** no-sleep revocation and forced-refresh-race tests pass; same-key/different-payload returns 409; partial AP configuration never reaches network; held-volume upgrade+restore matches fresh schema.

### P3 — independent release evidence

- Run the full canonical matrix plus E01–E18, dependency scans, real browser accessibility, backup/restore, scale, and failure injection. Publish raw logs with secrets redacted and claims mapped to exact evidence.
- **Accept:** no unexplained skips; every Critical/High row has executed closure evidence; every deferred row has an owner, risk acceptance, and expiry.

---

## 11. Final determination

**The public mirror is NO-GO for real credentials, customer data, statutory books, production filing, or mandatory InvoiceNow use. Restrict it to contained synthetic demonstrations.**

**The application’s F5/F7/F8, journal, RLS, MFA, and evidence-ledger work has materially improved and should not be dismissed.** The latest schema rider is sound at source. Nevertheless, this review does not independently certify a fresh schema boot or held-volume upgrade, and the current code still has meaningful revocation, settlement, configuration, governance, and migration gaps.

**Most importantly, “Peppol transmission complete” is not equivalent to “GST InvoiceNow requirement complete.”** For currently affected registrants, purchases, non-Peppol documents, IRAS/C5 activation, due-date coverage, and delivery evidence must be implemented and proven before a production compliance claim is defensible.

The defensible release statement is:

> LedgerSG v1.2.81 contains substantial source-level remediations across schema, MFA, and GST. Public deployment remains development/demo-grade. Independent PG17 fresh/upgrade/restore and authenticated E2E evidence is outstanding. Production and IRAS-mandated InvoiceNow use remain blocked by C01/H01–H03 and the named medium-severity residuals.

---

## Appendix A — Decisive source locations

- `apps/backend/database_schema.sql` v1.2.81 and `scripts/apply_p236_rung.py` through `apply_p242_rung.py`
- `apps/backend/apps/core/{authentication.py,services/auth_service.py,services/mfa_service.py}`
- `apps/backend/apps/core/services/{filing_break_glass_service,uen_claim_service}.py`
- `apps/backend/apps/core/management/commands/{filing_break_glass_admin,uen_claim_admin}.py`
- `apps/backend/apps/core/models/{settlement_allocation,uen_claim,filing_break_glass}.py`
- `apps/backend/apps/gst/services/{calculation_service,return_service}.py`, serializers, and F8/settlement tests
- `apps/backend/apps/peppol/{models.py,views.py,tasks.py}` and `services/{ap_storecove_adapter,transmission_service,acknowledgement_service,xml_mapping_service}.py`
- `docker/{docker-compose-z-dev-sandbox.yml,run_z_sandbox_tests.sh,README.md,z-sandbox-tests-execution_SKILL.md,env_settings_explained.md,z_sandbox_last_refresh_summary.md}`
- `docs/Independent_Code_Review_Audit_Report_2026-12-16_3.md` and `...2026-12-17_{1,2,3,4}.md`
- `docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md` (project-authored, not independent)

All source statements refer to commit `e5861f5e4908001552f4e9ddc4186e0ac62a3756` unless explicitly identified as live output or primary regulatory guidance.

## Appendix B — Evidence labels for major claims

| Claim | Label |
|---|---|
| Live build `b6a59f9e`, healthy DB connectivity | Verified |
| Audited/live application code ancestry differs only by docs/deployment records | Verified |
| Public Next development artifacts and plaintext HTTP health | Verified |
| Current effective published JWT key can mint accepted tokens | Reasoned; not re-executed |
| P242 unique index and both v1.2.81 banners exist | Verified at source |
| Fresh PG17 schema load and 45/150 census | Project-reported; Unverifiable independently here |
| Same-second access-token survival and non-linearized refresh race | Verified at source; dynamic exploit not run |
| Settlement lacks cash/GL linkage | Verified at source |
| InvoiceNow covered-purchase/coverage workflow absent in reviewed integration | Verified at fetched source; accredited live behavior unverified |
| Canonical 4292/1316/86 suites green | Project-reported; not rerun |
| Current authenticated browser/MFA/GST/AP behavior | Unverifiable here |
