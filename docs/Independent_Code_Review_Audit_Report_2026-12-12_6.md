# LedgerSG — Follow-up Independent Code Review, Regulatory Audit & Public-Surface Validation

| Field | Value |
|---|---|
| **Target repository** | `https://github.com/nordeim/ledgersg` |
| **Pinned source revision** | `4c3301b79a6ec2cb9be613440cc0afd2dbd8030c` (`main`, commit time 2026-12-12 15:37:08 UTC) |
| **Historical baseline** | `189b1cf9bf08f12cb7768d84bffd690ea27d6973`, findings in audit reports `_1` and `_2` |
| **Public web target** | `https://ledgersg.jesspete.shop/` |
| **Public API targets** | `https://ledgersg-api.jesspete.shop/health/`, `/api/v1/health/` |
| **Mode** | Mode C — read-only audit/review plus non-destructive public HTTP validation. No upstream code or data was modified. |
| **Primary focus** | MFA/TOTP/WebAuthn, GST F5/F7/F8, regulatory alignment, remediation verification, deployment posture |
| **Release recommendation** | **NO-GO for real credentials, customer data, statutory books, or production use of the public tunnel.** The application-layer remediations are substantial; the public deployment posture is not production-safe. |

> This is an engineering review, not a legal opinion, an IRAS certification, a penetration-test report, or proof that the public containers are byte-identical to the pinned commit.

---

## 1. Executive summary

The current tree closes most of the two previous audits' application findings. Source inspection and post-audit commit evidence confirm fixes for credential-bearing form methods, F5 period overlap, IGDS-only boxes, browser refresh-token exposure, TOTP brute-force escalation, WebAuthn state blindness and parsing, step-up coverage, F8 retained-asset classification, F8 dates/review invalidation, token-expiry metadata, and GST return pagination.

The remaining release risk is concentrated in operations rather than the originally reproduced GST arithmetic:

1. The public mirror is still explicitly a **development/test stack**. Its current profile contains repository-known Django/MFA/AP encryption constants, enables development behavior, and derives refresh-cookie `Secure` from a development `DEBUG` posture.
2. The repository still publishes a bootstrap **Owner** credential and current runbooks record successful external demo login. That credential was not used in this review.
3. The documented **split-host reload bounce** remains open: an in-memory access token is lost on reload and the API-host `session_hint` cookie is not visible to JavaScript on the web host.
4. The new F5 overlap guard deliberately covers **F5↔F5 only**. F8 is excluded; a FILED F8 is therefore not considered by that guard. The exact exploitability depends on deregistration-path guards outside the reviewed excerpt, so double-declaration impact is conditional, not claimed as reproduced.

### 1.1 Current finding counts

| Severity | Count | IDs |
|---|---:|---|
| Critical | 0 | — |
| **High** | **2** | LSG-H-01 public development/cryptographic posture · LSG-H-02 published Owner bootstrap credential |
| **Medium** | **2** | LSG-M-01 split-host reload failure · LSG-M-02 F5/F8 cross-type overlap guard gap |
| **Low** | **1** | LSG-L-01 no deployed commit/build provenance |
| Informational | 2 | LSG-I-01 manual myTax boundary · LSG-I-02 manual F8 output-tax control |
| **Total** | **7** | No critical issue was substantiated in the reviewed scope; this is not proof that none exists elsewhere. |

### 1.2 Historical remediation scorecard

| Historical register | Actionable items | Closed in source/config or explicitly residual-managed | Still open |
|---|---:|---:|---:|
| Report `_1` | 14 | 12 | 2 — H-2, H-3 |
| Report `_2` | 19 | 17 | 2 — H-04, M-03 |
| **Combined** | **33** | **29 (87.9%)** | **4 (12.1%)** |

“Closed” does not mean “reproduced by this follow-up.” Only a small public read-only subset was executed here. Most closures are **source-verified** and cross-checked against the remediation commit, not live-reverified.

---

## 2. Confidence and evidence rules

- **Verified** — directly fetched/executed and observed during this review.
- **Reasoned** — inferred from pinned source, commit patches, primary documentation, or current deployment documentation; not executed through the exact path.
- **Assumed** — depends on a stated assumption, especially source-to-deployment equivalence.
- **Unverifiable** — this environment could not establish the claim.

### 2.1 Important scope limits

1. Repository evidence was obtained through the GitHub API and pinned raw source at the revision above. A local clone and the project's Docker/PostgreSQL/Redis topology were not available in this execution environment.
2. Review was targeted, not an exhaustive read of every file in this unusually large repository. Large documentation responses were cross-checked through remediation plans, current source, and commit patches where the fetch interface truncated content.
3. No browser automation, POST-capable authenticated client, virtual authenticator, or real mailbox was available. Consequently this review does **not** claim a full UI E2E, TOTP ceremony, passkey ceremony, GST filing journey, reload journey, accessibility scan, or penetration test.
4. No synthetic account or organisation was created; no existing account was accessed; no lockout was triggered; no return was generated/filed/amended; no email, payment, InvoiceNow, or IRAS submission was attempted.
5. The public health payload exposes version `1.0.0`, not a commit SHA. Exact source-to-deployment equivalence is therefore **Assumed**, based on the supplied topology statement and behavior consistent with current source.
6. Repository test totals (`3451` backend, `1279` web, `86` E2E; manifest total `4816`) are treated as **repository claims**, not as tests executed by this review.

---

## 3. Architecture and compliance model reviewed

- **Backend:** Django 6 / DRF, service-layer business logic, unmanaged SQL-first models, `ATOMIC_REQUESTS`, typed domain errors, Celery/Redis.
- **Data:** PostgreSQL with domain schemas, `NUMERIC(19,4)`, RLS plus FORCE RLS, request-scoped tenant/user GUCs, database triggers for statutory and concurrency backstops.
- **Frontend:** Next.js 16 / React 19, in-memory access token, HttpOnly refresh cookie, `session_hint` refresh evidence, TanStack Query, Radix primitives.
- **MFA:** opt-in TOTP with Fernet-sealed secrets, single-use recovery codes, anti-replay timestep, escalating device lockout; WebAuthn/passkeys with sealed single-use challenges, credential lock ladders, password re-authentication, session-lineage-bound step-up; privileged-role enrollment enforcement.
- **GST:** historical tax-code rates, line-level half-up arithmetic, F5 state machine and 21-box model, tax-point/period locks, F7 correction assistance, F8 final-return schedules and declarations, statutory turnover monitor.
- **Deployment reviewed:** four-service z-dev-sandbox mirror (PostgreSQL 17, Redis, Django development server, Next development server), loopback-bound ports published through a two-hostname Cloudflare Tunnel. The P110 backend-only stack is the separate production-oriented path; Celery/Beat are not part of the z-mirror.
- **Submission boundary:** the current ADR deliberately records figures and myTax acknowledgement evidence for transcription; it does not submit through Corppass/myTax APIs.

Primary regulatory references checked directly:

- IRAS, **Completing GST returns (F5/F8)**: Boxes 6/7 retain cents, other boxes are whole-dollar filing amounts; negative amounts are allowed except Box 13; Box 13 follows P&L revenue and excludes non-operating items; Boxes 18–21 are IGDS-specific; reverse charge and electronic-marketplace boxes are conditional.
- IRAS, **Cancelling GST registration**: file outstanding returns; F8 is due within one month; retained-asset classes include both input-tax-claimed assets and assets acquired in a going-concern transfer; the threshold is total OMV **exceeding** S$10,000; records are retained for at least five years.
- IRAS registration guidance: retrospective liability is based on the completed calendar year above S$1m with the 30 January application window; prospective liability requires a reasonable, supportable expectation for the next 12 months.

---

## 4. Current findings

### LSG-H-01 — Public tunnel still runs a development profile with repository-known cryptographic material and insecure cookie semantics

- **Location:** `apps/backend/config/settings/development.py`; `docker/docker-compose-z-dev-sandbox.yml`; `docker/README.md`; refresh-cookie configuration.
- **Description:** The public mirror is documented and configured as `config.settings.development` with `DEBUG=True` and a Next development server. That profile assigns literal development `SECRET_KEY`, `MFA_ENCRYPTION_KEY`, and `AP_ENCRYPTION_KEY` values. The refresh cookie's `Secure` posture follows the development debug configuration. The P193/P200 hardening work improved CORS, WebAuthn RP identity, trusted proxies, and health disclosure, but did not convert this into a production profile.
- **Evidence:** The pinned development settings contain `DEBUG=True` and labelled throwaway key constants. The pinned compose file selects `DJANGO_SETTINGS_MODULE=config.settings.development` and `DEBUG: "true"`. The public root HTML contains Next development/HMR/devtools chunks and development build metadata. Current Docker documentation continues to warn that the mirror must never carry real data.
- **Impact:** Development diagnostics and long-lived development token settings increase attack surface. MFA secrets and access-point credentials sealed under repository-known keys do not have meaningful at-rest confidentiality if their database rows or backups are obtained. A non-`Secure` refresh cookie weakens transport protection if an HTTP path is reachable. These are release-blocking conditions for statutory or customer data even though the stack is suitable for isolated demonstrations.
- **Severity:** **High** — internet-facing security misconfiguration and cryptographic-protection failure. No key-based exploit was executed.
- **Recommended fix:** Serve only through a production settings profile with `DEBUG=False`, production Next standalone output, environment-injected unique keys, `Secure; HttpOnly; SameSite` refresh cookies, exact CORS/host/CSP configuration, enforced HTTPS/HSTS, production token lifetimes, and no debug toolbar/dev HMR. Rotate MFA/AP keys using the existing dual-read/reseal runbooks, invalidate existing sessions where key material or configuration changed, and block startup if development keys or a development profile are detected on a public hostname.
- **Confidence:** **Reasoned**, with the development web surface **Verified**. Plaintext redirect behavior and response cookie headers were not independently captured here.
- **Precision note:** This finding does **not** claim that the literal development `SECRET_KEY` necessarily signs SimpleJWT tokens. Base settings initialize the SimpleJWT settings dictionary from the environment before the development module overrides the Django `SECRET_KEY`; a token forgery was neither asserted nor attempted.

### LSG-H-02 — Published bootstrap Owner credential remains an operational exposure

- **Location:** `docker/env_settings_explained.md`; `scripts/bootstrap_demo_substrate_session40.sh`; current external-access runbooks.
- **Description:** Current repository documentation still publishes the demo Owner login and states that external demo login was successfully exercised after the latest mirror refresh. The credential is recreated by the bootstrap substrate.
- **Evidence:** The current environment guide explicitly identifies the configured account as Owner and records external login success. P200 documentation again records external browser demo login as green. The actual credential value is intentionally not repeated in this report.
- **Impact:** Anyone with repository access can attempt the same privileged login. If real data is ever placed in that organisation or its authorization scope is expanded, confidentiality and integrity are immediately at risk. Rotating a password once is insufficient if the public bootstrap continues to recreate a known credential.
- **Severity:** **High** for any non-demonstration deployment; accepted only behind strong access gating with synthetic data.
- **Recommended fix:** Gate the tunnel with Cloudflare Access or remove public access; disable/delete the Owner bootstrap account on exposed instances; seed a non-privileged, randomly credentialled demonstration identity only when explicitly requested; rotate existing secrets and revoke sessions; add a boot-time refusal when published/demo credentials are valid on a public deployment.
- **Confidence:** **Reasoned**. Current repository execution records support the exposure; the credential was not used by this follow-up.

### LSG-M-01 — Full-page reload still loses the authenticated session on the split-host tunnel

- **Location:** `apps/web/src/lib/api-client.ts`; refresh-cookie/`session_hint` handling; `docker/README.md` external-access limitation.
- **Description:** The access token is intentionally held only in JavaScript memory. After reload, the pre-flight refresh depends on the JavaScript-readable `session_hint`. On the two-hostname topology that host-only cookie belongs to the API hostname and is invisible to the web hostname, so no refresh is attempted and the user returns to `/login`.
- **Evidence:** Current `docker/README.md` and `docker/z-sandbox-tests-execution_SKILL.md` continue to name this as a verified known limitation and recommend single-host routing or an env-driven cookie domain.
- **Impact:** Routine reloads, bookmarks, and new-tab navigation can appear to log users out mid-work. Unsaved statutory/payment work can be lost or abandoned; support teams may misdiagnose this as expired credentials.
- **Severity:** **Medium** — common-path reliability defect, not a direct authorization bypass.
- **Recommended fix:** Prefer one public hostname with web routes and `/api/*` routed through the same origin. Alternatively implement a carefully scoped parent-domain `session_hint` cookie and validate SameSite/CORS/CSRF behavior; do not broaden the refresh token itself to JavaScript. Add an external-browser test for login → reload → protected API call → SPA navigation → logout.
- **Confidence:** **Reasoned** from current source/runbook; not browser-reproduced in this follow-up.

### LSG-M-02 — FILED F8 periods are excluded from the new F5 overlap guard

- **Location:** `apps/backend/apps/gst/services/return_service.py`, `_refuse_overlapping_filed_p193`; schema `gst.enforce_gst_period_overlap`; P193/P196 remediation records.
- **Description:** The new application guard returns immediately unless the candidate is F5 and searches only `return_type="F5"` siblings. Remediation notes explicitly describe the backstop as F5-vs-F5 and exempt F8; the P196 forward register names F5-over-FILED-F8 overlap as remaining work.
- **Evidence:** Source: `if gst_return.return_type != "F5": return` and the F5-only overlap query. Current commit history explicitly lists the F5/F8 overlap item as forward work.
- **Impact:** If another path permits an F5 to be generated or filed across a FILED F8 window, the same final-period supplies can be declared twice. Reachability depends on deregistration/filing guards not fully exercised here, so this is a confirmed guard-coverage gap with **conditional** accounting impact—not a reproduced duplicate filing.
- **Severity:** **Medium** — statutory data-integrity edge case.
- **Recommended fix:** Add cross-type overlap rules covering FILED/AMENDED F8 while preserving the intentional F7-over-source-F5 relationship. Apply the same rule in the database trigger. Add tests for F5 creation/generation/filing over a FILED F8, adjacent boundaries, F7 exemption, concurrent creation, and post-F8 deregistration behavior. If another guard already makes this unreachable, encode that invariant in a test and narrow the documentation instead of relying on implicit ordering.
- **Confidence:** **Reasoned**.

### LSG-L-01 — Public health/build metadata cannot prove deployed source provenance

- **Location:** public `/health/` and `/api/v1/health/`; container build/deploy process.
- **Description:** Both public health shapes return `status`, `database`, and `version: 1.0.0`, but no source commit, image digest, build time, or schema rung.
- **Evidence:** Both health responses were fetched directly. The current repository contains later P193–P200 changes, but the public body cannot establish which image contains them.
- **Impact:** Auditors and operators cannot prove that a remediated image is deployed or detect a stale baked `/app` copy. This matters specifically because the runbook documents a real case where a configuration fix was inert until the API image was rebuilt.
- **Severity:** **Low** — operability and auditability gap.
- **Recommended fix:** Expose a non-secret `commit_sha`, image digest, build timestamp, and schema version, or provide them on an authenticated readiness endpoint. Record the same values in structured deploy logs and the healthcheck artifact.
- **Confidence:** **Verified** for missing public provenance; the correct deployed SHA remains **Unverifiable**.

### LSG-I-01 — myTax/Corppass submission is intentionally manual

- **Location:** `docs/ADR-P154-myTax-submission-integration.md`; F5/F8 filing workflow.
- **Description:** LedgerSG prepares figures and records a filer-supplied myTax acknowledgement; it does not submit the return to IRAS.
- **Impact:** “GST return automation” must not be read as unattended statutory submission. A human with appropriate Corppass authority remains responsible for transcription, review, submission, and receipt accuracy.
- **Recommended action:** Keep the limitation prominent in product and audit language. Reopen integration only under the ADR's named credential-custody, authorization, sandbox, and developer-portal conditions.
- **Severity/Confidence:** **Informational / Reasoned**.

### LSG-I-02 — F8 retained-asset output tax remains an operator control, not an automatic calculation

- **Location:** `apps/backend/apps/core/models/retained_asset.py`; F8 checklist/declaration flow.
- **Description:** The current model correctly captures OMV, input-tax-claimed status, incoming/outgoing going-concern classifications, and evidence references. It deliberately does not calculate Box 1/Box 6 output tax; the checklist is advisory and the operator uses the evidenced Box 1/6 supply/override workflow.
- **Impact:** A complete asset schedule does not by itself prove that the final return includes the correct output tax. Mixed-rate assets, exceptions, and pre-cancellation straddling supplies still require competent review.
- **Recommended action:** Preserve the manual evidence trail, but surface a hard filing-time warning whenever the conjunct class exceeds S$10,000 and Box 1/Box 6 are absent or inconsistent, except where a documented whole-business going-concern exception applies. Consider a computed suggestion with explicit operator acceptance rather than silent posting.
- **Severity/Confidence:** **Informational / Reasoned**; not represented as an arithmetic defect.

---

## 5. Previous audit findings — resolution audit

### 5.1 Report `_1` (`Independent_Code_Review_Audit_Report_2026-12-12_1.md`)

| ID | Finding | Current verdict | Evidence and remaining qualification |
|---|---|---|---|
| H-1 | Overlapping GST periods / org frequency ignored | **Closed in source** | P193 frequency binding, create/generate/file overlap refusals, org-row serialization and DB trigger. F5/F8 residual is separately reported as LSG-M-02. |
| H-2 | Development stack exposed publicly | **Open** | Current compose and live HTML still identify development serving; see LSG-H-01. |
| H-3 | Published Owner credentials live | **Open / operational** | Current docs still publish and exercise the demo Owner login; see LSG-H-02. |
| M-1 | Ghost IDs on writes produce HTTP 500 | **Closed in source** | P193 central `ObjectDoesNotExist` → typed 404 mapping plus parameterized write-endpoint walk. |
| M-2 | `mfa_required` reveals password validity contrary to docs | **Residual managed** | P194 corrects the claim, treats the post-password two-request ceremony as intentional, and charges no-code probes into the escalating device ladder. The differential itself is not claimed eliminated. |
| M-3 | TOTP lockout self-clears with no cumulative cap | **Closed in source** | P194 adds `lock_count` and 15m → 60m → 24h escalation; success/recovery resets; lock transitions emit evidence. P198 mirrors the probe ladder for passkeys. |
| M-4 | Filing lateness disappears after filing | **Closed in source** | P193 adds derived `filed_late` and `days_late` on FILED/AMENDED list/detail surfaces. |
| L-1 | Account-enumeration behavior | **Closed in source** | P196 calm identical registration response/no token mint; P197 verified-email login gate closes the register→login differential. |
| L-2 | Health internals disclosure | **Closed; public shape verified** | `HEALTH_DETAIL_TOKEN` gate added. Both public health paths returned only status/connectivity/version in this review. |
| L-3 | Historical tax-code rows hard to select safely | **Closed in source** | P196 adds `effective_to` and row-level `is_current`, independent of the `effective_on` filter. |
| L-4 | Remedy text names a dead generation route | **Closed in source** | P193 corrects the route and adds a regression module. |
| L-5 | `access_expires` hard-coded to 15 minutes | **Closed in source** | P193 derives metadata from configured `SIMPLE_JWT['ACCESS_TOKEN_LIFETIME']`. |
| L-6 | `AGENTS.md` version/date drift | **Closed in source** | P193 re-aligns the header and corpus/version gates. |
| L-7 | UEN validation implies more than format checking | **Closed in source** | P196 explicitly discloses that no ACRA checksum is verified; backend and web copy aligned. |
| I-1…I-6 | Informational observations | **No release action implied** | Retain as design/operations context; not counted as actionable findings. |

### 5.2 Report `_2` (`Independent_Code_Review_Audit_Report_2026-12-12_2.md`)

| ID | Finding | Current verdict | Evidence and remaining qualification |
|---|---|---|---|
| H-01 | Credential forms default to GET without JS | **Closed; public forms verified** | Login, registration, and reset-password public HTML each rendered `<form method="post">`. |
| H-02 | F5 overlap / duplicate declaration | **Closed in source** | Same P193 remedy as report 1 H-1; F8 exception tracked separately. |
| H-03 | Non-IGDS returns populate Boxes 18/20 | **Closed in source** | P193 gates Python apportionment and SQL twin on IGDS status; IRAS confirms Boxes 18–21 are IGDS-specific. |
| H-04 | Public development refresh cookie lacks `Secure` | **Open** | Development profile remains deployed; cookie response headers were not independently captured. Included in LSG-H-01. |
| H-05 | Refresh token exposed in browser-readable JSON | **Closed in source** | P194 central token envelope emits refresh in JSON only for explicit `X-LedgerSG-API-Client: v1`; browser uses HttpOnly cookie. |
| H-06 | F8 going-concern acquisition class omitted | **Closed in source** | P195 adds `acquired_as_going_concern` and uses `input_tax_claimed OR acquired_as_going_concern` in the S$10,000 test. Primary IRAS wording matches. |
| M-01 | Arbitrary credentialed CORS | **Closed in source/config; not live-reverified** | P200 makes the explicit origin list override development allow-all. Current runbook records allowed-origin acceptance and attacker-origin refusal after image rebuild. |
| M-02 | Public WebAuthn RP identity remains localhost | **Closed in config; not live-reverified** | P193/P200 compose knobs set the public RP ID/origin; runbook records public `rpId`. No passkey begin POST was executed here. |
| M-03 | Split-host reload bounce | **Open** | Still a named current limitation; see LSG-M-01. |
| M-04 | Passwordless begin enumerates locked/flagged accounts | **Closed in source** | P194 makes begin account-state-blind and moves gates to assertion finish. |
| M-05 | Forced-reset state not checked on refresh | **Closed in source** | P194 blacklists the presented token and refuses with `password_reset_required`; P197 adds separate unverified-email handling without blacklisting. |
| M-06 | Token-expiry metadata wrong outside 15-minute profile | **Closed in source** | Same P193 config-derived expiry remedy as report 1 L-5. |
| M-07 | Unsafe F8 period selection and due date | **Closed in source** | P195 restricts the segment to bounded FILED/AMENDED F5s, refuses outstanding returns, and uses one calendar month with month-length clamping. P196 re-derives after later F5 filing. |
| M-08 | Step-up coverage inconsistent | **Closed in source** | P194 central scope registry plus passkey removal, org deactivation, GST registration/settings, and bank-detail gates. |
| M-09 | Malformed WebAuthn payload can produce 500 | **Closed in source** | P194 validates decoding/size and maps failures to typed `webauthn_verification_failed`. |
| M-10 | F8 review survives evidence mutation | **Closed in source** | P195 resets REVIEWED → COMPUTED and clears reviewer stamps on schedule/declaration changes. |
| L-01 | F8 Box1/Box6 checklist checks only Box 1 | **Closed in source** | P195 requires both boxes and a 9% reconciliation observation; the control remains advisory. |
| L-02 | GST return listing unbounded | **Closed in source** | P196 adds SQL limit/offset, total count and deterministic order; P198 adds web pagination. |
| L-03 | ESLint warnings | **Closed by commit evidence** | P193 records 0 errors/0 warnings; lint was not rerun here. |
| I-01…I-03 | Informational observations | **No release action implied** | Retain as design/operations context; not counted as actionable findings. |

---

## 6. MFA implementation assessment

### 6.1 Controls supported by current source

| Control | Current implementation | Assessment |
|---|---|---|
| Enrollment protection | Password re-authentication before TOTP begin/confirm and passkey registration | **Sound in source**; stolen access token alone cannot arm a factor. |
| Secret storage | TOTP secrets and WebAuthn challenges Fernet-sealed; recovery codes SHA-256 only | **Sound design**, but public development key posture is covered by LSG-H-01. |
| TOTP verification | Maintained `pyotp`, ±1 timestep, persisted last-used counter | **Sound in source**. |
| Replay/concurrency | Device `FOR UPDATE`, conditional counter update, conditional recovery-code consume | **Sound in source**; concurrency stress not run here. |
| Brute force | Five-strike device counter, cumulative lock count, 15m/60m/24h ladder; passkey probe ladder mirrors it | **Material improvement** over baseline. |
| Recovery | Eight single-use 128-bit recovery codes; normalized entry; recovery under TOTP lock for new codes | **Sound in source**; recovery resets the ladder. |
| Factor removal | Password plus fresh step-up, session revocation, critical audit emission | **Sound in source**. |
| Step-up | Five-minute window bound to user and JWT `sid` lineage; central scope registry | **Sound in source**; legacy sid-less tokens fail closed. |
| Privileged users | Enrollment deadline/enforcement for seven privileged capabilities | **Sound policy in source**; bootstrap/grace behavior needs operational monitoring. |
| Passwordless enumeration | Uniform begin; account-state enforcement after assertion | **Closed in source**. |
| WebAuthn validation | Maintained library, challenge kind/TTL/single use, malformed payload guards, sign-count policy | **Sound in source**. |
| Audit lifecycle | MFA enable/disable and passkey add/remove use critical atomic audit emission | **Sound in source**. |

### 6.2 MFA residual conclusions

- The original M-2 oracle is not honestly described as eliminated: a correct password is still necessary to reach `mfa_required`. The remediation is a truthful contract plus an escalating probe budget. Product documentation should preserve that distinction.
- No evidence from this follow-up establishes real-device WebAuthn interoperability, platform passkey synchronization behavior, clone detection on hardware, or accessibility of the ceremonies. Those remain **Unverifiable** here.
- Production key rotation/resealing and revocation after a security event are documented capabilities, but were not executed.

---

## 7. GST and regulatory implementation assessment

| Area | Current state | Regulatory assessment / residual |
|---|---|---|
| F5 period pattern | Org filing frequency drives creation; conflicting body rejected | Aligns with one accounting-period pattern; overlap backstop is a material improvement. |
| F5/F5 overlap | Create/generate/file guards plus DB trigger | **Closed in source** for F5 siblings. |
| F5/F8 overlap | F8 excluded from guard | **Open edge**, LSG-M-02. |
| Boxes 1–8 | Tax-code mapped, document/tax-point based, credit-note signs and BCRS guards | Prior audits verified arithmetic; this follow-up did not recompute a new ledger. |
| Filing rounding | Boxes 6/7 two decimals; other filing amounts whole dollars while exact subledger cents remain available | Matches current IRAS presentation guidance in source design. |
| Negative amounts | Only Box 13 is hard non-negative | Matches current IRAS guidance; avoids the earlier over-broad rejection. |
| Box 13 | GL P&L operating revenue with document-basis and variance disclosure | Matches IRAS P&L basis more closely than invoice totals; fixed-asset/non-operating exclusions need continued fixture coverage. |
| IGDS Boxes 18–21 | Python and SQL derivation gated on IGDS | Corrects prior leakage; approved-scheme manual boxes still require evidence. |
| Reverse charge / OVR | Conditional boxes and reverse-charge posting exist | Do not infer universal coverage for every partial-exemption regime; specialist review remains necessary. |
| F7 corrections | Proposal/delta assistance and confirmation evidence; no silent automatic application | Appropriate control separation; F7 must contain revised full figures when filed through myTax. |
| F8 final segment | Bounded filed periods, outstanding-return refusal, calendar-month due date | Aligns with IRAS final-return duties in source. |
| F8 retained assets | Correct conjunct class and going-concern exception representation | Prior H-06 closed; output-tax inclusion remains an operator control (LSG-I-02). |
| F8 review integrity | Evidence changes invalidate review | Good accounting control. |
| Registration monitor | Completed-CY strict `>` S$1m, capital-asset exclusion, declared forecast, 30 January deadline | Aligns with retrospective/prospective IRAS logic; rolling run-rate is informational only. |
| Filing evidence | Immutable filed records, reviewer/filer separation policy, filing reference, lateness, declaration snapshot/hash | Strong evidence model; actual myTax receipt reconciliation is still manual. |
| Records/audit | Append-only audit trail and five-year retention design | Retention operations, backup restoration, and legal-hold behavior were not tested. |

---

## 8. Public-surface validation ledger

### 8.1 Executed in this follow-up

| Check | Observed result | Confidence |
|---|---|---|
| GitHub `main` identity | API returned pinned SHA `4c3301b79a6ec2cb9be613440cc0afd2dbd8030c` | **Verified** |
| `GET https://ledgersg-api.jesspete.shop/health/` | Returned `{"status":"healthy","database":"connected","version":"1.0.0"}` | **Verified** |
| `GET https://ledgersg-api.jesspete.shop/api/v1/health/` | Same reduced health trio | **Verified** |
| `GET https://ledgersg.jesspete.shop/` | HTML includes Next dev/HMR/devtools chunks and development build metadata | **Verified** |
| `GET /login/` | Credential form rendered `method="post"` | **Verified** |
| `GET /register/` | Registration form rendered `method="post"` | **Verified** |
| `GET /reset-password/` | New-password form rendered `method="post"` | **Verified** |
| HTTP-form API health URL | Healthy JSON returned; the fetch interface did not expose redirect hops, so no HTTP→HTTPS conclusion is drawn | **Verified response / Unverifiable redirect behavior** |
| Current IRAS guidance | F5/F8 negative-box, decimal, IGDS, Box 13, retained-asset and final-return rules fetched from official IRAS pages | **Verified** |

### 8.2 Not executed — no success is claimed

- Login/logout/refresh, cookie attributes, full reload, CORS preflight with arbitrary origins, or JWT tampering.
- Registration/email verification, organisation provisioning, tenant-isolation writes, or RBAC enforcement.
- TOTP enrollment/confirm/recovery/disable, step-up, passkey registration/assertion/removal, replay, or lockout.
- Invoice/credit-note creation, approval, payment, credit allocation, tax-point changes, or period-lock behavior.
- F5 create/compute/review/file/amend/pay, F7 proposal, F8 schedules/declarations, or turnover thresholds.
- Browser accessibility, responsive layout, console errors, performance, screenshots, or JavaScript-disabled form submission.
- Project backend/web/Playwright suites, dependency vulnerability scanners, Ruff, mypy, ESLint, or TypeScript checks against the upstream tree.

### 8.3 Reproduction path for a full owner-controlled validation

The repository's canonical local/container path is:

```bash
bash docker/run_z_sandbox_tests.sh
```

That runner builds the four-service mirror, validates the 42-object/141-policy census in both databases, prepares the substrate, and runs the backend/web/E2E legs sequentially. The current runbook explicitly says **not** to run the full suites through the public tunnel. A proper follow-up should also execute isolated public smoke scenarios with synthetic accounts only after the deployment is gated and the signing/build provenance is known.

---

## 9. Prioritized remediation plan

### P0 — before any real data or credential is allowed

1. Remove public access or place the entire demo behind Cloudflare Access with synthetic data only.
2. Replace the public development mirror with the production backend profile and Next standalone server; enforce production cookies, CORS, CSP, HTTPS/HSTS, token lifetimes, and boot-time secret guards.
3. Disable the published Owner account and stop deterministic privileged credential seeding on exposed instances. Rotate credentials and revoke active sessions.
4. Rotate/reseal MFA/AP artifacts under unique environment keys; preserve dual-read only for the bounded migration window and then retire old keys.
5. Publish deployed commit/image/schema provenance and verify the running image, not merely the repository checkout.

### P1 — correctness and user-journey closure

1. Move to single-origin web/API routing and execute login → reload → refresh → protected route → logout externally.
2. Close or formally prove unreachable the F5/F8 overlap path in both service and trigger layers; add the concurrency and boundary tests listed in LSG-M-02.
3. Re-run the full P200-equivalent matrix in the production-like serving topology, including least-privilege `ledgersg_app`, Celery/Beat, email outbox, and key-rotation failure paths.
4. Repeat isolated MFA and GST browser/API journeys with independent expected arithmetic, recovery/replay cases, and actual response-header/cookie capture.

### P2 — sustained compliance assurance

1. Add filing-time F8 consistency warnings for threshold-crossing schedules and missing/implausible Box 1/6 figures.
2. Maintain IRAS-versioned regulatory fixtures for Box 13 special entities, reverse charge/partial exemption, IGDS, OVR/LVG, mixed rates, final-period straddling, and historical rate bands.
3. Add continuous deployed-SHA reporting, schema-drift checks, dependency scans, backup/restore drills, retention evidence, and alert review for MFA lock and statutory override events.

---

## 10. Pre-mortem and residual risk

| Failure mode | Disposition in this review |
|---|---|
| Malformed/malicious MFA payloads | Typed parsing guards found in source; no fuzzing or live malformed ceremony executed. |
| Concurrent TOTP/recovery/WebAuthn ceremonies | Row locks and conditional updates found in source; no concurrency stress test executed. |
| Concurrent GST period creation/filing | Org-row serialization and trigger backstop found for F5; F5/F8 and full production-role concurrency remain to be proven. |
| Empty/null/unavailable health dependencies | Reduced healthy body verified; DB-down/Redis-down behavior not exercised publicly. |
| Scale | GST list pagination is present; no load test, query plan review, or >100k-invoice benchmark performed. |
| Partial network/email/AP failure | Durable outbox and deferred transport designs exist; the z-mirror lacks Celery/Beat and no failure injection was run. |
| Key rotation and session revocation | Runbooks and dual-read design exist; public development keys and actual rotation require immediate operational attention. |
| Regulatory change/edge regimes | Primary current guidance checked for the focused rules; no claim of complete IRAS coverage or legal certification. |

---

## 11. Final conclusion

LedgerSG's current source demonstrates a serious remediation effort and closes most previously reproduced application defects, including the highest-impact MFA and GST items. The F5/F8 overlap guard gap is narrow but deserves a statutory regression test. The decisive blocker is the public operating model: a development mirror with repository-known cryptographic material, development serving behavior, and a deterministic privileged demo identity must not be treated as a production accounting system.

**Acceptance gate for changing this recommendation:** production-profile deployment evidence, demo credential removal/gating, key rotation/resealing, single-origin reload verification, F5/F8 overlap regression evidence, deployed SHA provenance, and a fresh isolated MFA/GST E2E run. Until those are observed, the public tunnel remains a demonstration environment only.

---

## 12. Principal evidence sources

- Pinned repository and commit: `https://github.com/nordeim/ledgersg/tree/4c3301b79a6ec2cb9be613440cc0afd2dbd8030c`
- Historical reports: `docs/Independent_Code_Review_Audit_Report_2026-12-12_1.md`, `..._2.md`
- Remediation plans/commits: P193 `c422a11b`, P194 `986c7d7e`, P195 `0dc3eaf0`, P196 `3d97ea5b`, P200 `51fc0dfa` as referenced by current history.
- Current implementation: `mfa_service.py`, `webauthn_service.py`, `auth_service.py`, `return_service.py`, `calculation_service.py`, `turnover_monitor_service.py`, `period_lock.py`, GST serializers/views, tenant middleware, development/base settings, retained-asset/TOTP models, z-sandbox compose and runbooks.
- IRAS — Completing GST returns: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
- IRAS — Cancelling GST registration: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration`
- Repository skills applied methodologically: `code-review-and-audit`, `security-and-hardening`, `webapp-testing-journey`, and `z-sandbox-tests-execution`; unavailable scripts/browsers were not represented as executed.
