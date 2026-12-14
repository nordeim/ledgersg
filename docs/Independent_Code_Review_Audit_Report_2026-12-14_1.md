# LedgerSG — Independent Code Review, Regulatory Audit, Prior-Report Reconciliation & Live-Edge Validation

| Field | Value |
|---|---|
| Audit date | 2026-12-14 |
| Mode | Mode C — audit/review; no LedgerSG application source changed |
| Repository | `https://github.com/nordeim/ledgersg` |
| Current `main` | `7586edf65f609b6607812e45f8e3b87c8d41d4c3` |
| Reviewed source / live build | `5ed53f1c30b9e6f565392d3f4ed92d777501f217` |
| Source/deployment comparison | Live reports the parent of `main`; the intervening commit modifies `docker/README.md` only |
| Public web | `https://ledgersg.jesspete.shop/` |
| Public API health | `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` |
| Primary focus | MFA/TOTP/WebAuthn, GST F5/F7/F8, IRAS alignment, RLS, accounting evidence and public deployment posture |
| Release recommendation | **NO-GO for real customer data, real credentials or statutory books on the public tunnel. Conditional sandbox/pilot use only.** |

> This is an engineering review, not legal advice, an IRAS certification, a penetration test, or proof that the repository suites pass. Confidence labels are **Verified** (executed or directly inspected), **Reasoned** (logical inference from traced code/contracts), **Assumed** (a stated premise), and **Unverifiable** (not established in this environment).

---

## 0. Honesty and verification ledger — read before relying on this report

### 0.1 Evidence actually obtained

1. **Source identity — Verified.** GitHub's commit API returned current `main` at `7586edf6`. The public API returned `build_sha = 5ed53f1c…f217`. The latter is the parent of `main`; the later commit is Docker-documentation-only.
2. **Public live GETs — Verified.** The root and v1 health endpoints returned `status=healthy`, `database=connected`, `version=1.0.0`, and the same build SHA. The web root returned HTML containing Next development HMR/Turbopack and `.next/dev` artifacts. `/login/` returned a POST form with labelled email/password fields and forgot-password/register links.
3. **Current implementation — Verified at source.** Decisive MFA, organisation-policy, organisation-create, GST-return, serializer and regression-test paths were inspected through source pinned to `5ed53f1c`. P206–P211 remediation plans and commit records were used as navigation, not accepted as proof without checking implementation/tests.
4. **Prior findings — Verified as a reconciliation.** Forty-six rows from reports 1–4 are mapped in §7. Duplicate IDs across reports are intentionally retained so each earlier register can be traced.
5. **IRAS rules — Verified against primary public guidance.** The negative-Box-13 rule, IGDS Boxes 18–21, Comptroller-approval/monthly-filing requirement, Box-5 scope and filing precision were checked against current IRAS pages/search extracts cited in §6.

### 0.2 What was not done — explicit limitations

- **No local clone or full repository gate.** The review used GitHub-pinned raw source/API reads rather than a local `git clone`. `pytest`, `vitest`, `tsc`, ESLint, Ruff, mypy, Playwright, RLS smoke and `docker/run_z_sandbox_tests.sh` were **not run**. Manifest totals (`3777` backend, `1314` web, `86` E2E; badge `5177`) are repository claims, not results observed in this session.
- **Very large historical documents were not read line by line.** `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, Docker runbooks and the four audit reports were consulted through current heads, contract sections, finding registers and remediation-relevant passages. Remote reader truncation prevented a truthful claim of complete line-by-line review of every historical note.
- **No authenticated E2E.** The demo password was not submitted. No login, organisation creation, MFA enrollment, lockout firing, GST filing/payment, F7/F8, WebAuthn ceremony, invitation, password reset or write of any kind was performed. No shared live state was changed.
- **No browser automation.** No Chromium session, accessibility scan, reload-persistence test, cookie capture or virtual authenticator was available. The HTML/form observations are HTTP-level evidence only.
- **No header/CORS/transport matrix.** The available reader did not expose response headers or redirect chains. An HTTP health URL returned health content, but that alone does **not** prove plaintext was served without a redirect. Current `Secure` cookie flags, HSTS and CORS behavior therefore remain unverified here.
- **Skills boundary.** `skills/skills-catalog.md` was consulted for the code-review/security/E2E skill families. The Docker `z-sandbox-tests-execution` procedure was read for topology and rerun requirements. No unexecuted skill orchestrator is represented as having run.

These limits are finding **LSG-11**, and they qualify every source-closure statement below.

---

## 1. Executive summary

LedgerSG has made substantial, concrete progress since the four 2026-12-13 reports. The current tree contains real fixes for the non-IGDS IGDS-section escape, payment-date/detail evidence, period-creation error swallowing, manual-journal source/control-account posting, organisation-policy MFA RLS invisibility, IGDS settings reachability, Box-13 variance/BCRS classification, frequency transitions, API error envelopes, TOTP operator recovery and out-of-band security notifications.

The repository's broad statement that every earlier code-level row is closed is nevertheless too strong:

- The blank-UEN collision is fixed, but global UEN squatting and existence disclosure remain.
- IGDS is writable, but enabling it is an evidence-free self-declaration even though IRAS requires Comptroller approval.
- Four-eyes filing exists, but is optional and defaults off; the 14-day privileged MFA onboarding window remains.
- Payment date/detail defects are fixed, but one-shot positive-only payment evidence does not reconcile partial, under- or over-payment.
- Current README status/roadmap surfaces still contradict the implemented MFA/test posture.

Two operational Highs remain the release blockers: a public development-serving topology and a repository-published Owner credential model. Current credential validity was **not** re-tested, and is therefore labelled Assumed rather than Verified.

### 1.1 Current findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 0 | — |
| High | 2 | LSG-01, LSG-02 |
| Medium | 4 | LSG-03, LSG-04, LSG-05, LSG-06 |
| Low | 3 | LSG-07, LSG-08, LSG-09 |
| Informational | 2 | LSG-10, LSG-11 |

### 1.2 Prior-report reconciliation at a glance

| Current status | Rows | Meaning |
|---|---:|---|
| Resolved | 23 | Current implementation/regression contract inspected |
| Partial | 6 | Important residual remains; not honestly “closed” |
| Open | 8 | Mostly the same operational exposure repeated across reports |
| Design / parked | 2 | Explicit boundary, not counted as a defect |
| Not independently re-verified | 7 | Historical/live claim not re-executed here |
| **Total** | **46** | Reports 1–4, original IDs retained |

### 1.3 Highest-value positive results (source-verified unless stated otherwise)

- Fernet-sealed TOTP secrets with previous-key decrypt-only rotation and fail-closed plaintext/missing-key handling.
- Password re-auth for enrollment/disable, fresh step-up on disarm, and lockout-aware password verification.
- Atomic anti-replay (`last_used_counter < matched`), conditional single-use recovery-code consumption and atomic lock-ladder selection.
- Session-lineage (`sid`) and scope-stamped step-up; `filing` and `role_grants` require their own stamp.
- A narrowly scoped security-definer organisation-policy resolver closes the original app-role RLS fail-open.
- Non-IGDS nonzero Box 19/21 filing is refused with `igds_section_requires_approval`; approved-IGDS identity arithmetic remains.
- F5/F8 overlap controls, filed-period locks, derived-box ownership and Box-13-only negative-value refusal are present.
- BCRS deposit posting to revenue/other-income is refused; a nonzero Box-13 GL variance requires REVIEWED before filing from COMPUTED.
- Declared GST payment dates are persisted in organisation-local time and the detail response carries the payment block.
- API error envelopes and JSON `/api/` 404/500 handlers are unified for non-DEBUG profiles.

---

## 2. Architecture and deployment understanding

### 2.1 Application layers

1. **Web:** Next.js 16 / React 19 App Router, TanStack Query, Radix primitives, in-memory access token, HttpOnly refresh cookie and a JS-readable session-hint marker. The public HTML currently exposes development-server artifacts.
2. **API:** Django 6 / DRF service layer, SimpleJWT, typed domain errors, Redis/Celery support, pyotp and maintained WebAuthn verification.
3. **Data:** SQL-first PostgreSQL schema with unmanaged ORM mirrors, `NUMERIC(19,4)` money, transaction-local tenant GUCs, FORCE RLS, immutable journal/audit records and statutory triggers. Repository documents claim schema v1.2.65 with 42 domain objects and 141 policies; those counts were not independently queried.
4. **GST:** 21-box F5 model, F7/F8 lifecycles, historical tax rates, reverse charge, partial-exemption/apportionment, filing declarations and local myTax-reference evidence.
5. **Deployment:** a four-service z-dev-sandbox mirror (PostgreSQL, Redis, API, web) exposed via two Cloudflare Tunnel hostnames. The runner rebuilds baked application images, verifies both database censuses, seeds a demo substrate, and runs backend/web/E2E sequentially.

### 2.2 Control boundaries that matter

- RLS defends against application query mistakes; the application role remains a trusted component.
- `SET LOCAL`/transaction-local tenant and user GUCs are security-critical on non-organisation auth routes as well as org-scoped routes.
- `FILED` is a local statutory record of a manual declaration, not an IRAS acceptance event.
- Browser step-up proves a fresh factor in a session/scope; it does not prove legal-entity ownership, IGDS approval or four-eyes independence.
- The public tunnel is a development/demo topology, not evidence of the production profile's security headers/cookies.

---

## 3. Current findings — ordered by severity

### LSG-01 — Public development server remains exposed

- **Severity:** High
- **Location:** Live `https://ledgersg.jesspete.shop/`; `docker/docker-compose-z-dev-sandbox.yml`; Docker environment runbooks.
- **Description:** The public web response contains Next development-only HMR, Turbopack and `.next/dev` artifacts. The API is healthy, but the deployment remains a demo mirror rather than a production boundary.
- **Evidence:** Current HTML references `browser_dev_hmr-client`, Turbopack chunks and `/app/.next/dev/server` paths. Current runbooks describe development Django settings and the Next dev server. DEBUG exception bodies, cookie flags and transport redirects were not re-tested.
- **Impact:** Development tooling expands information disclosure and attack surface. It is unsuitable for real credentials, customer records or statutory books. This is operational exposure, not proof of a new application-code vulnerability.
- **Recommended fix:** Access-gate the demo. For real use, serve the standalone Next production build and Django production profile, enforce HTTPS/HSTS, set `Secure` cookies, disable DEBUG, remove development paths, and capture an external header/cookie smoke test.
- **Confidence:** **Verified** for development-serving exposure; **Unverifiable** for the other header/cookie details in this session.
- **Prior IDs:** R1-F-04, R9-H2, R8-H2 (reports 3/4).

### LSG-02 — Repository-published Owner credential remains the public-demo trust model

- **Severity:** High
- **Location:** `docker/env_settings_explained.md`; `scripts/bootstrap_demo_substrate_session40.sh`; live demo account.
- **Description:** Current runbooks still publish the demo Owner identity and password. Earlier rounds observed successful login; this audit did not submit the credential and therefore does not claim current validity as Verified.
- **Evidence:** The current Docker reference identifies the account as Owner and publishes the password (not repeated here). Reports 1–4 recorded successful login. Refresh documentation describes reseeding the same substrate.
- **Impact:** If valid, any reader can act as Owner, mutate shared organisations, alter MFA/policies and contaminate audit evidence. Reseeding can restore a known credential unless the seed changes.
- **Recommended fix:** Remove the password from current docs/seeds, rotate it at the identity store, invalidate refresh tokens and gate the tunnel with Cloudflare Access or equivalent. Use disposable per-reviewer organisations and credentials.
- **Confidence:** **Assumed** for current validity; **Verified** for publication and Owner role.
- **Prior IDs:** R1-F-05, R9-H1, R8-H1 (reports 3/4).

### LSG-03 — Global UEN uniqueness permits squatting and an existence oracle

- **Severity:** Medium
- **Location:** `apps/backend/apps/core/serializers/organisation.py::ensure_uen_available`; `apps/backend/apps/core/services/organisation_service.py::create_organisation`.
- **Description:** P206 fixed only the blank-UEN collision. Any verified user can still probe or reserve another legal entity's UEN without proving control of that entity.
- **Evidence:** `ensure_uen_available` performs a global `Organisation.objects.filter(uen=uen)` check and returns the explicit duplicate-UEN message. Creation verifies the user's email, not UEN/GST ownership. Blank values are now normalised to `NULL`, which does not change global duplicate behavior.
- **Impact:** A user can infer whether a UEN is registered and pre-empt legitimate onboarding. Format validation does not prove entity ownership.
- **Recommended fix:** Add an entity-claim/verification and dispute workflow before enforcing global uniqueness. Use neutral, rate-limited initial-onboarding responses and audit suspicious claims without exposing other tenant data.
- **Confidence:** **Verified**.
- **Prior ID:** R1-F-03, second half unresolved.

### LSG-04 — IGDS approval is an evidence-free self-declaration

- **Severity:** Medium
- **Location:** `apps/backend/apps/core/serializers/organisation.py::OrganisationSettingsSerializer`; `tests/core/test_igds_write_surface_p207.py`.
- **Description:** P207 correctly made the state reachable, but a privileged operator can set one boolean without approval reference, effective date, evidence attachment or explicit attestation record.
- **Evidence:** `test_b1_the_approval_lands_and_forces_monthly` submits only `{'igds_approved': True}` and expects success plus MONTHLY frequency. Tests cover GST consistency and `gst_settings` step-up, not approval evidence. P206 makes this boolean the gate for Boxes 18–21.
- **Impact:** Mistaken or unauthorised self-assertion opens the IGDS-only section and changes filing cadence. A session factor does not establish IRAS approval.
- **Recommended fix:** Model evidence-bearing IGDS status: approval reference, approved/effective dates, mandatory attestation and optional evidence attachment, all immutably audited. Display “declared by operator; not verified with IRAS” and apply independent review where four-eyes is enabled.
- **Confidence:** **Verified**.
- **Prior ID:** R1-F-02, write surface resolved; control-depth residual.

### LSG-05 — GST payment evidence accepts any positive one-shot amount

- **Severity:** Medium
- **Location:** `apps/gst/services/return_service.py::pay_return`; `tests/gst/test_gst_payment_p149.py`; API guide P149/P206.
- **Description:** Payment-date/detail issues are fixed, but the contract validates positivity and one-shot recording, not reconciliation to the liability, partial settlement or under/overpayment.
- **Evidence:** P149 tests cover a full `900.00` payment, zero refusal and second-payment refusal; no underpayment/overpayment/variance case is specified. The guide describes positive one-payment evidence and a Paid presentation. No additional reconciliation rule was found in the reviewed contract.
- **Impact:** A nominal amount can become the sole settlement evidence against a much larger liability and be presented as paid. Instalments cannot be represented faithfully.
- **Recommended fix:** Prefer append-only payment allocations with summed settled/outstanding amounts and PARTIALLY_PAID/PAID/OVERPAID states. At minimum, require a variance reason for amounts different from expected liability and do not label a partial entry “Paid”.
- **Confidence:** **Reasoned** from the current contract and regression coverage; not live-executed.

### LSG-06 — Maker-checker filing and immediate privileged MFA remain optional

- **Severity:** Medium
- **Location:** `org_policy_service.py::four_eyes_filing_enabled`; `mfa_service.py::_gate_privileged_enrolment`; P208/P209 plans.
- **Description:** P208 adds a real four-eyes policy, but it defaults off and absent/corrupt data reads off. The 14-day factor-less privileged onboarding window remains unchanged.
- **Evidence:** `four_eyes_filing_enabled` is true only for explicit `{'enabled': true}`. P208 deliberately retains the P150 window; P209 leaves shortening it as an owner decision. Docker refreshes can wipe/reseed demo state.
- **Impact:** A single Owner can review/file under the permitted bootstrap/policy configuration. Strong controls exist but are not guaranteed by default.
- **Recommended fix:** Default four-eyes on for multi-filer production organisations and display the single-filer exception at filing. Require Owner/Approver MFA at creation or use a short one-time setup window that cannot be renewed by reseeding. Show active policy posture on the filing screen.
- **Confidence:** **Verified**.
- **Prior ID:** R9-M2, optional implementation delivered; default-policy residual.

### LSG-07 — Organisation creation maps every `IntegrityError` to UEN duplicate

- **Severity:** Low
- **Location:** `apps/core/services/organisation_service.py::create_organisation`.
- **Description:** The period-creation blanket handler was narrowed in P206, but organisation creation retains the same misclassification pattern.
- **Evidence:** `Organisation.objects.create` is wrapped in `except IntegrityError` and unconditionally raises the UEN-duplicate field error.
- **Impact:** A CHECK, FK or unrelated concurrent integrity failure can receive a misleading remedy and lose its true failure category. Serializers prevent many ordinary cases, so this is Low rather than Medium.
- **Recommended fix:** Handle only the named UEN unique SQLSTATE/constraint as duplicate; map or re-raise all other integrity failures truthfully. Add a non-UEN constraint-failure regression test.
- **Confidence:** **Verified**.

### LSG-08 — Current-status documentation remains contradictory

- **Severity:** Low
- **Location:** `README.md` Current Status/Roadmap; `scripts/status_manifest.json`.
- **Description:** The README badge reports 5,177 tests while component rows retain older totals (924 frontend / 2,235 backend). Its roadmap still lists 2FA/MFA as unimplemented.
- **Evidence:** Current manifest reports backend=3777, web_unit=1314, e2e=86. Current MFA services and regression tests exist.
- **Impact:** Operators cannot tell which surface is authoritative; the roadmap understates implemented security controls. This is a recurrence of the earlier drift class.
- **Recommended fix:** Generate every current-status row from the manifest. Replace the MFA roadmap item with remaining policy work (default enforcement/four-eyes) and link to the live control matrix.
- **Confidence:** **Verified**.
- **Prior IDs:** R1-F-10, R8-L3.

### LSG-09 — MFA resolver test misses mismatched user argument/GUC

- **Severity:** Low
- **Location:** `tests/security/test_mfa_policy_resolver_p207.py::test_a3_no_cross_tenant_disclosure`.
- **Description:** The resolver closes the original RLS fail-open, but the cross-tenant test uses user A for both `app.current_user_id` and the resolver argument. It does not test user B's UUID under user A's context.
- **Evidence:** The test sets the GUC to `user_a.id`, calls `resolve_enforced_mfa_bindings(user_a.id)`, then checks only that org B is absent.
- **Impact:** Future removal of a caller-binding predicate could create cross-tenant org/role disclosure while this test stays green. This is an assurance gap, **not** an assertion that arbitrary IDs are currently accepted.
- **Recommended fix:** Add a mismatched argument/GUC test expecting zero rows or a permission error. Revoke PUBLIC EXECUTE where practical and grant only to the serving role.
- **Confidence:** **Verified** for the missing test; current function-body exploitability **Unverifiable** through the available reader.

### LSG-10 — FILED is a manual declaration record, not IRAS acceptance

- **Severity:** Informational / design boundary
- **Location:** `docs/ADR-P154-myTax-submission-integration.md`; API guide P154/P209.
- **Description:** LedgerSG prepares figures and stores an operator-supplied reference. No direct myTax/Corppass submission was verified.
- **Impact:** An authorised human must still submit and reconcile official acknowledgement. This is not a defect when disclosed.
- **Recommended fix:** Keep the disclosure beside every FILED badge and export filing reference, as-filed boxes, computed snapshot, declaration hash and payment/variance evidence.
- **Confidence:** **Verified**.

### LSG-11 — Authenticated E2E and repository suites were not independently run

- **Severity:** Informational / verification limit
- **Evidence:** Public GETs and source inspection were executed; authenticated browser/API scenarios and all repository suites were not.
- **Impact:** “Resolved” in this report means current source/regression evidence, not a fresh public live proof. Historical live outcomes and manifest counts remain claims.
- **Recommended fix:** Execute §8 on an isolated fresh organisation and attach redacted status/envelope evidence plus full-suite summary logs.
- **Confidence:** **Unverifiable** for the unexecuted results.

---

## 4. MFA implementation audit

| Control | Verdict | Current evidence / residual |
|---|---|---|
| Secret confidentiality | Implemented | Fernet envelope, previous-key decrypt-only rotation, fail-closed unsealed/missing-key behavior |
| Enroll/disable re-auth | Implemented | Shared lockout-aware password verifier; fresh step-up on disarm |
| Anti-replay | Implemented | Conditional UPDATE requires a newer matched RFC-6238 timestep |
| Recovery codes | Implemented | Hashed, normalised entry; conditional `used_at IS NULL` consume; recovery resets lock ladder |
| Lock ladder and cap | Implemented | Five-attempt threshold, atomic ladder `Case`, terminal cap and audit/notification |
| Operator recovery | Implemented | Dry-run-by-default management command; explicit `--commit`; no public HTTP unlock |
| Step-up isolation | Implemented | `sid` + TTL + scope; filing/role grants require their own stamp |
| Org-specific policy under RLS | Implemented | P207 scoped security-definer resolver; add LSG-09 negative test |
| Out-of-band notices | Implemented at source | Lock, disable and recovery-code use ride durable outbox; production transport not exercised |
| Privileged default posture | Residual risk | 14-day factor-less window and optional four-eyes remain (LSG-06) |
| WebAuthn ceremonies | Not exercised | No authenticator/browser ceremony in this session |

**MFA conclusion:** The underlying TOTP lifecycle is materially robust and substantially better than a checkbox-only implementation. The remaining concern is policy composition: bootstrap grace, optional segregation and test coverage at a security-definer boundary.

---

## 5. GST return implementation and regulatory audit

### 5.1 Primary-source rules checked

1. **Negative values:** IRAS permits minus signs for credit-note/reversal amounts but not in Box 13 (Revenue).
2. **IGDS boxes:** Boxes 18–21 apply to approved IGDS businesses and are unavailable to most filers.
3. **IGDS approval/cadence:** IGDS requires application to and approval by the Comptroller and monthly GST filing.
4. **Box 5:** Includes standard-rated purchases for which GST can be claimed and zero-rated purchases; disallowed-input-tax expenses are excluded.
5. **Precision:** Boxes 6 and 7 use two decimal places; other boxes use whole dollars with cents dropped.
6. **Box 13:** Is accounting revenue from the P&L and can differ from Box 4. Non-operating asset disposals, grants and gross receipts collected for others are excluded.

Primary references:

- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Import GST Deferment Scheme (IGDS)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds)>
- IRAS e-Tax Guide, **GST: Import GST Deferment Scheme**, Eleventh Edition, published 2026-01-30: <https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_import-gst-deferment-scheme.pdf>

### 5.2 Control results

| Control | Verdict | Current evidence / residual |
|---|---|---|
| Per-line half-up GST | Implemented | Current calculation/source and regression families; independent core workbench supplied |
| Derived boxes | Implemented | Boxes 4/8/18/20 are server-derived; client cannot set them |
| Negative Box 13 | Implemented | Narrowed to the IRAS single non-negative box |
| Non-IGDS Box 19/21 | Implemented | P206 typed refusal and approved-IGDS identity tests |
| IGDS provenance | Residual risk | Boolean self-declaration lacks approval evidence (LSG-04) |
| F5/F8 overlap | Implemented | Service and DB-trigger overlap controls |
| Period-create integrity | Implemented | Exact duplicate handling only; other integrity failures surface typed |
| Box-13 variance/BCRS | Implemented | Review gate and revenue/other-income deposit refusal |
| Payment date/detail | Implemented | Declared local date and detail payment block |
| Payment amount reconciliation | Residual risk | Positive-only one-shot evidence (LSG-05) |
| F7/F8 live journeys | Not exercised | Source/historical evidence only here |
| Direct IRAS acceptance | Design boundary | Manual myTax declaration/reference; no direct submission claim |

### 5.3 Independent core-arithmetic oracle

The delivered interactive workbench uses scaled `bigint` values, per-line symmetric half-up cent rounding and no floating-point money arithmetic. Its mixed scenario independently derives:

| Box | Calculation | Result (SGD) |
|---|---|---:|
| 1 | Standard-rated sale | 1,000.55 |
| 2 | Zero-rated sale | 500.00 |
| 3 | Exempt sale | 200.00 |
| 4 | 1 + 2 + 3 | 1,700.55 |
| 5 | Claimable taxable purchase; denied purchase excluded | 400.00 |
| 6 | `1000.55 × 9% = 90.0495` → half-up cents | 90.05 |
| 7 | `400 × 9%` | 36.00 |
| 8 | 6 − 7 | 54.05 |
| 13 | Operating sales in the core scenario | 1,700.55 |

The workbench also supports reverse charge, denied input tax, zero-rated purchases, BCRS exclusion, manual boxes, non-IGDS refusal, negative-Box-13 detection and payment-variance detection. It is intentionally a **core arithmetic oracle**, not a replacement for LedgerSG's full P&L-based Box-13 sourcing, apportionment, F7 or F8 engines.

---

## 6. Live-edge observations and E2E status

| Scenario | Result | Confidence |
|---|---|---|
| `GET /health/` | Healthy, database connected, build `5ed53f1c…f217` | Verified |
| `GET /api/v1/health/` | Same healthy result and build | Verified |
| `GET /` web | HTML includes HMR/Turbopack/`.next/dev` artifacts | Verified |
| `GET /login/` | POST form; email/password labels; recovery/register links | Verified |
| `GET http://…/health/` | Health content returned; redirect chain unavailable | Reasoned only; not a plaintext-service verdict |
| Demo login | Not executed; password not submitted | Unverifiable |
| TOTP lifecycle | Not executed | Unverifiable |
| GST create→compute→review→file→pay | Not executed | Unverifiable |
| F7/F8/WebAuthn/lockout ladder | Not executed | Unverifiable |
| CORS/headers/cookies/plaintext redirect | Not established | Unverifiable |
| Full repository suites | Not executed | Unverifiable |

No live writes occurred, and no foreign/shared organisation was touched.

---

## 7. Prior-report resolution matrix

“Resolved” means current source/regression evidence was inspected. “Not independently re-verified” deliberately avoids converting historical claims into this round's live evidence.

| Report / ID | Finding | Status | Wave | Current evidence |
|---|---|---|---|---|
| R1 F-01 | Non-IGDS IGDS-section filing escape | Resolved | P206 | Typed Box 19/21 refusal and regression tests |
| R1 F-02 | `igds_approved` no write surface | **Partial** | P207 | Writable state exists; evidence-free approval is LSG-04 |
| R1 F-03 | Blank-UEN collision + UEN squat/oracle | **Partial** | P206 | Blank→NULL fixed; ownership/oracle remains LSG-03 |
| R1 F-04 | Public development posture | **Open** | Operator | Current development HTML artifacts |
| R1 F-05 | Published Owner credential | **Open** | Operator | Still published; current validity not re-tested |
| R1 F-06 | Box-13 variance/BCRS revenue | Resolved | P208 | Review gate and account-class refusal |
| R1 F-07 | Registration date/frequency visibility | Resolved | P207 | 30-day bound and payload fields |
| R1 F-08 | Error-envelope inconsistency | Resolved | P209 | Unified DRF/JSON handlers; DEBUG posture remains operational |
| R1 F-09 | No security notifications | Resolved | P211 | Lock/disable/recovery outbox notifications |
| R1 F-10 | Documentation/status drift | **Partial** | P213–P215 | README contradictions remain LSG-08 |
| R1 F-11 | FILED self-attestation boundary | Resolved | P209 | Explicit manual myTax disclosure |
| R1 F-12 | Step-up ergonomics | Resolved | P202/P209 | Scope threading and explanation |
| R2 R9-H1 | Published Owner credential | **Open** | Operator | Same exposure as LSG-02 |
| R2 R9-H2 | Public development/transport posture | **Open** | Operator | Development serving verified; other legs not re-probed |
| R2 R9-M1 | Manual journal source/control-account forgery | Resolved | P206/P208 | MANUAL-only source and control-account guard |
| R2 R9-M2 | Filing MFA/four-eyes not enforced in practice | **Partial** | P208/P209 | Optional toggle and grace-window residual LSG-06 |
| R2 R9-L1 | HTML/inconsistent errors | **Partial** | P209 | Production fixed; public DEBUG family remains with LSG-01 |
| R2 R9-L2 | No cap-lock operator unlock | Resolved | P209 | Audited management command |
| R2 R9-L3 | Non-IGDS override | Resolved | P206 | Duplicate of F-01 |
| R2 R9-L4 | Wrong F7 route in copy | Resolved | P206 | `request-f7/` correction |
| R2 R9-L5 | Dead API-guide routes | Resolved | P207 | Guide sweep and resolver doc-test |
| R2 R9-L6 | UEN/GST checksum | Design / parked | Parked | Format-only disclosed; ownership is separately open |
| R2 R9-L7 | Decimal repr leak | Resolved | P206 | Plain value formatting |
| R2 R9-L8 | Dashboard threshold misnomer | Resolved | P209 | `current_turnover` / `gst_threshold_limit` |
| R3 R8-H1 | Published Owner credential | **Open** | Operator | Same exposure as LSG-02 |
| R3 R8-H2 | Public DEBUG/plaintext/cookie posture | **Open** | Operator | Development verified; other legs not re-probed |
| R3 R8-M1 | Shared-mirror default-org residue | Not independently re-verified | Operator | No authenticated org inspection |
| R3 R8-M2 | GST fixes lacked live re-proof | Not independently re-verified | P206 | Current source inspected; no new live filing |
| R3 R8-L1 | Passkey route/doc gap | Resolved | P207 | Canonical routes swept; no ceremony executed |
| R3 R8-L2 | Guessed org route 404 | Resolved | P207/P209 | Canonical routes and JSON handling |
| R3 R8-I1 | Build provenance | Resolved | P201 | Current health SHA independently observed |
| R3 R8-I2 | Session-hint Domain | Not independently re-verified | P202 | No browser reload/cookie capture |
| R3 R8-I3 | Suite counts unverified | Not independently re-verified | N/A | Manifest read; no suites run |
| R4 R8-H1 | Published Owner credential | **Open** | Operator | Same exposure as LSG-02 |
| R4 R8-H2 | Public development/transport posture | **Open** | Operator | Same exposure as LSG-01 |
| R4 R8-H3 | Org-policy MFA lookup RLS fail-open | Resolved | P207 | Scoped resolver; negative-argument test gap LSG-09 |
| R4 R8-M1 | Non-IGDS IGDS overrides | Resolved | P206 | Typed refusal and approved control |
| R4 R8-M2 | Payment date ignored | Resolved | P206 | Declared local date persists; amount residual LSG-05 |
| R4 R8-M3 | Blanket period-creation swallow | Resolved | P206 | Duplicate-only handling; other failures typed |
| R4 R8-L1 | Payment missing from detail | Resolved | P206 | Payment block and `paid_at` present |
| R4 R8-L2 | Frequency transition uncontrolled | Resolved | P208 | Live-return refusal |
| R4 R8-L3 | Architecture-document drift | **Partial** | P213–P215 | README recurrence LSG-08 |
| R4 R8-I1 | Manual myTax boundary | Design / parked | ADR-P154 | Explicit design boundary |
| R4 R8-I2 | Mirror availability events | Not independently re-verified | Operator | Currently healthy; no outage-cause analysis |
| R4 R8-I3 | Shared test-data residue | Not independently re-verified | Operator | No authenticated census |
| R4 R8-I4 | Verification limits | Not independently re-verified | N/A | This round states its own limits |

---

## 8. Required next E2E execution — planned, **not represented as run**

Use an isolated fresh organisation owned by a disposable reviewer identity. Never fire lockout tests against the shared demo Owner. Store tokens in a `chmod 600` temporary directory, redact them from logs, and destroy the directory on exit. Set the demo/reviewer password through an interactive secret prompt or secret manager, never a command-line literal or committed script.

| Stage | Real-world scenario | Required evidence |
|---|---|---|
| 1 | Health/build and production headers/cookies | Status, build SHA, redirect chain, HSTS/CSP, `Secure`/`HttpOnly`/SameSite attributes |
| 2 | Fresh verified user and isolated org | Verified-email journey, org ID, Owner role, no cross-org reads |
| 3 | Password-only challenge and TOTP enrollment | Password re-auth, sealed server state, no secret in logs |
| 4 | Fresh-code login and replay | First succeeds; same timestep replay refused |
| 5 | Recovery-code fallback | One code succeeds once; second use refused; remaining-count notice queued |
| 6 | Lock ladder on a disposable account | 5-strike lock, escalation, cap behavior, operator unlock; never shared account |
| 7 | Session/scope-bound step-up | Same-session filing scope passes; different `sid`/scope refused; refresh preserves `sid` |
| 8 | Mixed F5 arithmetic | Boxes 1/2/3/4/5/6/7/8/13 exactly match §5.3 |
| 9 | Non-IGDS filing gate | Box 19/21 nonzero override → typed refusal; no partial FILED transition |
| 10 | IGDS evidence path | Current boolean behavior documented; then verify the new approval-evidence design after remediation |
| 11 | Filed-period lock and F7 | Back-post/void/journal refused; F7 proposal is explicit and never auto-applied |
| 12 | Payment evidence | Declared local date, under/overpayment and instalment behavior; current gap reproduced safely |
| 13 | Four-eyes/MFA policy | Reviewer≠filer under strict policy; single-filer exception explicit; past-grace factor-less privileged actor refused |
| 14 | Browser persistence/accessibility | Login→dashboard→reload, logout, keyboard dialogs, reduced motion, axe scan |
| 15 | Cleanup | Delete/deactivate only the reviewer-owned scratch org; confirm no audit-orphan or foreign mutations |

Canonical repository gate to run on the provisioned mirror:

```bash
bash docker/run_z_sandbox_tests.sh
```

Required acceptance evidence: exit code plus complete summary blocks for backend, web and E2E, both-database 42/141 census, RLS smoke, and a clean restoration of plain container configuration. Do not report green from a truncated `tail`.

---

## 9. Pre-mortem and residual risk

| Failure mode | Current treatment / remaining concern |
|---|---|
| Malicious or malformed input | Strong typed validation and unified envelopes in many paths; LSG-07 shows a remaining broad integrity-error mapping. Fuzz money, UUID, UEN and manual-box inputs. |
| Concurrent MFA attempts | Conditional anti-replay/recovery/lock updates are present. Continue race tests across separate database connections, not only sequential service calls. |
| Concurrent filing/payment | Row locks and one-shot payment write exist; instalment/allocation redesign must preserve idempotency and lost-update protection. |
| Cross-tenant access | RLS is substantial. Security-definer functions need argument/GUC mismatch tests and least-privilege EXECUTE grants (LSG-09). |
| Shared demo contamination | Published Owner/reseeded substrate is not an isolation boundary (LSG-02). Use disposable users/orgs and never lock the shared account. |
| Partial SMTP/AP failure | Outbox durability and best-effort delivery avoid breaking business requests. Monitor PENDING/failed drains and alert on sustained failures. |
| Empty/null data | Blank UEN now NULL and unpaid detail has a null triple. Add explicit tests for zero lines, missing approval evidence, missing policy rows and corrupted JSON policy values. |
| Scale | SQL-first pagination/query budgets are documented but not rerun. Test large ledger/F5 windows, N+1 regressions and export memory bounds. |
| Schema upgrades | SQL-first rungs require explicit application on held volumes. Verify each rung and column, not only object/policy counts. |
| Statutory misstatement | IGDS evidence and payment reconciliation are current design gaps. Preserve immutable declarations, variance reasons and human-review evidence. |

---

## 10. Prioritised remediation and acceptance evidence

1. **P0 — Contain the public demo boundary (same day).** Rotate/remove the published Owner credential, gate the tunnel, serve production profiles/builds, and capture HTTPS/cookie/header evidence.
2. **P1 — Replace UEN reservation with entity claims.** Neutral rate-limited onboarding, ownership/dispute flow and anti-squat/oracle regressions.
3. **P1 — Add IGDS approval provenance.** Reference/effective dates, attestation, immutable audit trail and honest “not verified with IRAS” presentation.
4. **P1 — Model GST settlement rather than a payment flag.** Under/overpayment and instalments reconcile to filed liability with explicit states.
5. **P1 — Make privileged policy explicit.** Production four-eyes default, visible single-filer exception, bounded non-renewable MFA setup window and resolver negative tests.
6. **P2 — Close assurance gaps.** Non-UEN IntegrityError regression, manifest-generated README, complete Docker matrix and isolated authenticated browser/API evidence.

---

## 11. Final determination

**NO-GO for production customer data or statutory books on the public tunnel.** The source is materially improved and the core MFA/GST mechanics are often sophisticated, but production readiness depends on control defaults, evidence provenance, deployment posture and independent execution—not test-count badges or closure prose alone.

For a restricted sandbox/pilot, proceed only after containing LSG-01/LSG-02, then close LSG-03 through LSG-06 before representing the system as having complete entity-onboarding, IGDS, settlement and filing-segregation controls.

---

## Appendix A — Source locations most relevant to the next reviewer

- `apps/backend/apps/core/services/mfa_service.py`
- `apps/backend/apps/core/services/org_policy_service.py`
- `apps/backend/apps/core/services/organisation_service.py`
- `apps/backend/apps/core/serializers/organisation.py`
- `apps/backend/apps/gst/services/return_service.py`
- `apps/backend/apps/gst/serializers.py`
- `apps/backend/tests/security/test_mfa_policy_resolver_p207.py`
- `apps/backend/tests/core/test_igds_write_surface_p207.py`
- `apps/backend/tests/gst/test_igds_file_seam_p206.py`
- `apps/backend/tests/gst/test_payment_evidence_p206.py`
- `apps/backend/tests/gst/test_gst_payment_p149.py`
- `apps/backend/tests/gst/test_box13_variance_gate_p208.py`
- `apps/backend/tests/core/test_security_notifications_p211.py`
- `docker/run_z_sandbox_tests.sh`
- `docker/z-sandbox-tests-execution_SKILL.md`
- `scripts/status_manifest.json`

## Appendix B — Confidence shorthand used in this report

- **Verified:** direct live observation or current source/test inspection.
- **Reasoned:** conclusion follows from a traced contract/source but was not executed.
- **Assumed:** a stated premise, specifically current validity of the published demo credential.
- **Unverifiable:** not established with the available environment; requires the commands/scenarios in §8.
