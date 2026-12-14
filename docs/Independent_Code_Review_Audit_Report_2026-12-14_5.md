# LedgerSG — Independent Code Review, Regulatory Audit, Prior-Report Validation & Live E2E Report (Round 10)

| Field | Value |
|---|---|
| **Target repository** | `https://github.com/nordeim/ledgersg.git`, `main` @ `4293c90c4ff0bfd5e05729eca6b51d9a8411ef15` (cloned fresh this session). The last application wave is **P215** (`18c238b`); the three commits above it (`8a6b368`, `5ed53f1`, `7586edf`) and the two report commits are docs/deployment-only. |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API). Live `build_sha` = `5ed53f1c30b9e6f565392d3f4ed92d777501f217` — **Verified** to be an ancestor of `main` (`git fetch --depth 300` + `git merge-base --is-ancestor`), i.e. the tunnel serves repo code containing waves **P206–P215** (`docs/z-dev-sandbox_containers_start_log_7.md` independently records the mirror rebuilt at that HEAD with Django 6.0.11). |
| **Mode** | Mode C (audit/review) + remediation-status validation of `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1,2,3,4}.md` + live black-box scenario E2E. **No application code in the target repo was modified.** |
| **Focus** | MFA (TOTP / recovery codes / step-up / WebAuthn / policy enforcement) · GST returns (F5 / F7 / F8, IRAS alignment, statutory records) · resolution status of the four 2026-12-13 audit reports |
| **Live window** | 2026-12-14 ≈ 17:29 → 17:40 UTC (Cloudflare edge `SEA`) |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline, severity taxonomy, finding format) · `security-and-hardening` (OWASP lens) · `code-quality-standards` (six-axis) · `verification-and-review-protocol` (confidence vocabulary, verification ledger) · `webapp-testing-journey` / `e2e-testing-lessons` (real-world scenario design) · `z-sandbox-tests-execution` (mirror topology/runbook reading). The generic Python orchestrator of `code-review-and-audit` was **not** run; the skills' native/manual fallback procedures were used and are itemised in §2.3. |
| **Release verdict** | **NO-GO for real credentials, customer data or statutory books on the public tunnel** — unchanged from rounds 1–9 and, per the owner's standing instruction (`REMEDIATION_PLAN_2026-12-14_P206.md`, "NO-GO" row), the dev/demo posture family is deliberately *not* being changed. **The application layer at `main` is materially better than in the 2026-12-13 rounds: every code-level finding from the four reports is closed or explicitly parked.** One new Medium (R10-M1) and three Low/informational residuals are recorded in §6. |

---

## 0. Honesty ledger — read this before relying on anything below

Confidence vocabulary (used on every non-trivial claim):
**Verified** — executed or read and observed directly this session · **Reasoned** — traced in source, not executed · **Assumed** — stated premise · **Unverifiable** — this environment could not establish it.

**What I did (Verified):**

1. Cloned the repo and read the decisive seams **in full or in decisive part**: `apps/backend/apps/gst/services/return_service.py` (`_derive_igds_boxes`, the `file_return` statutory boundary incl. the P206 IGDS refusal and the negative-box gate, the period-creation `IntegrityError` handling, `pay_return`), `apps/backend/apps/gst/serializers.py` (`GSTReturnDetailSerializer.Meta.fields`, `get_payment`, `get_filing_amounts`, `GSTReturnCreate/FileSerializer`), `apps/backend/apps/gst/views.py` (return routes), `apps/backend/apps/core/services/mfa_service.py` (`_matched_counter`, `_gate_locked`, `_record_wrong_code`, `require_step_up`), `apps/backend/apps/core/services/org_policy_service.py` (`enforced_mfa_bindings`, `four_eyes_filing_enabled`, `gate_login_enrolment`), `apps/backend/apps/core/services/organisation_service.py` (UEN normalisation), `apps/backend/apps/core/serializers/organisation.py` (IGDS/F-02 surface, frequency-transition guard, UEN/GST validators, `gst_reg_date` bound), `apps/backend/apps/journal/serializers.py` + `journal/services/journal_service.py` (source-type + control-account guards), `apps/backend/apps/reporting/services/dashboard_service.py`, `apps/backend/config/urls.py`, `apps/backend/config/settings/{base,development}.py`, the `database_schema.sql` P207 resolver, and the GST/Core URL maps.
2. Ran a **real-world scenario E2E against the live public services** (§5): 25+ HTTPS probes covering transport, CORS, error envelopes, the full auth-state matrix, registration, password reset, WebAuthn begin, unauthenticated authorisation boundaries and the web SSR surface. The harness is delivered as `audit-e2e-harness/live_scenario_e2e.py` (stdlib-only, no secrets printed).
3. Independently verified the live build's provenance in git history and cross-read `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md` and `docs/z-dev-sandbox_containers_start_log_7.md` for the container/tunnel topology.
4. Read all four 2026-12-13 audit reports (findings registers and resolution matrices) and re-checked each cited seam against current source.

**What I did NOT do (weigh these limits):**

- **The authenticated E2E leg did not run.** The published demo Owner pair (`demo@ledgersg.sg` / `demo1234pass`) is still *password-valid* — the API answers `mfa_required` rather than `invalid_credentials` — but the account now carries a confirmed TOTP factor and this session has no authenticator, recovery code or secret. Every write-path scenario (org creation, invoicing, GST compute/file/pay, tenancy isolation) is therefore **Unverifiable live this round**; those behaviours are graded **Verified (code)** or **Reasoned** below and are explicitly labelled. Firing wrong TOTP codes against the shared account was deliberately avoided (it would charge a foreign account's lock ladder).
- **The repo's own suites were not run** (pytest 3777 / vitest 1314 / Playwright 86 per `scripts/status_manifest.json` and the CHANGELOG). This sandbox has Python 3.11 (backend requires ≥3.12), no PostgreSQL 17, no Redis and no Docker daemon. Corpus counts are the repo's claims and remain **Unverifiable here**, corroborated only by the P215 wave logs and the z-sandbox refresh record.
- **SAST/dependency scanners were not run** (no venv/`pip` network installs were attempted). The repo's `pip-audit 0 / npm audit 0` claims are **Unverifiable here**; note P212 documents a real django 6.0.10 → 6.0.11 CVE patch, which is the kind of evidence that claim rests on.
- The six named docs (`AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`) total ~25k lines of largely historical sprint narrative. I read the heads/contract sections, the architecture and F5/MFA/security sections, the route tables and grep-extracted parts — **not** line-by-line. Statements resting on them are **Reasoned**.
- Not exercised live: TOTP lifecycle, passkeys (no authenticator), invitations, F7/F8 filing, Peppol/InvoiceNow, bank reconciliation, PDPA flows, split-host reload behaviour (no browser in this sandbox — web findings come from SSR HTML and response headers).

---

## 1. Executive summary

The 2026-12-13 audits (rounds 7–9, reports `_1`…`_4`) landed their findings on a tree at `be96e51b`. The repository has since run **ten remediation waves — P206 … P215 (2026-12-14)**, and my re-validation says the programme closed essentially all of them:

| Severity (this round) | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **1** (carried operator posture, deliberately not fixed) | R10-H1 published demo Owner credential remains password-valid on the public tunnel + the mirror runs the development stack over plaintext HTTP |
| **Medium** | **1** (new) | R10-M1 the P209 JSON error envelope is unreachable on any deployment running the development profile (`DEBUG=True` bypasses `handler404/500`) — and the live mirror serves Django technical HTML, including the URLconf listing, to unauthenticated callers |
| **Low** | **3** (new/residual) | R10-L1 `mfa_required` vs `invalid_credentials` is a credential-verification oracle · R10-L2 Python `repr` leakage survives in three operator-facing messages · R10-L3 documentation/status drift recurs (AGENTS.md header counts, health `version`) |
| **Informational** | **4** | R10-I1 TOTP cap lock has no operator unlock · R10-I2 no Celery/Beat in the mirror (reminders/sweeps do not run) · R10-I3 shared-demo-account test residue · R10-I4 step-up/UX and myTax-boundary notes carried forward |

**Prior-report verdict (detail in §4):**

- **Report `_1` (F-01…F-12):** 6 **Resolved** (F-01, F-02, F-03, F-06, F-07, F-09), 2 **Resolved-with-residual** (F-08 → R10-M1, F-10 → R10-L3), 2 **Open (operator decision)** (F-04, F-05), 2 **Open by design** (F-11 statutory-submission boundary, F-12 step-up ergonomics note).
- **Report `_2` (R9-H1…R9-I7):** 7 of the 12 non-informational rows **Resolved** (both Mediums **R9-M1**, **R9-M2**, and Lows R9-L3/L4/L5/L6/L8); 1 **Partial** (R9-L7 → R10-L2), 1 **Residual** (R9-L1 → R10-M1), 1 **Open by design** (R9-L2), 2 **Open (operator posture)** (R9-H1, R9-H2); the seven informational rows stand (R9-I3 → R10-L3).
- **Report `_3` (round 8 register):** its own rows were mostly resolution rows for rounds 3–5 and are superseded by `_1`/`_2`/`_4`; the two live-facing Low rows (passkey route map, org route map) now resolve correctly (Verified live: `/api/v1/auth/webauthn/begin/` answers 401 `not_authenticated`, not 404).
- **Report `_4` (R8-H1…R8-I4):** the High **R8-H3** (RLS-invisible MFA policy lookup, fail-open) is **Resolved** by the `SECURITY DEFINER` resolver `core.resolve_enforced_mfa_bindings` (schema v1.2.62) — the exact shape that report recommended; all three Mediums and all three Lows **Resolved**; Highs R8-H1/R8-H2 **Open (operator posture)**.

**What is genuinely good (my own evidence, live unless marked):** state-blind registration and password-reset copy; no credential oracle on unknown-email vs wrong-password; typed `invalid_credentials` envelope; exact-origin CORS reflection with credentials and no `Access-Control-Allow-Origin` for an attacker origin; per-file HSTS/CSP/XFO/COOP/CORP/permissions-policy on the web; typed `not_authenticated` 401 envelopes on org-scoped routes; live build provenance (`build_sha`) exposed on `/health/`; and, at source, the P206 statutory-seam refusals, the P207 MFA resolver, the P208 four-eyes knob, the P209 envelope handlers, the P211 out-of-band security notifications and the P212 CVE patch.

**Top actions:**

1. **R10-H1** — rotate or remove the published demo Owner pair (it is still password-valid against the public host) and either put the tunnel behind Cloudflare Access or run the production settings profile. This is the fifth round to say so; the standing instruction deliberately defers it, so it must remain an explicit release gate, not a closed item.
2. **R10-M1** — make the JSON 404/500 envelope independent of `DEBUG` (middleware-level, or serve `config.settings.production` on the public mirror). The P209 fix is currently undemonstrable on the only publicly reachable deployment, and the DEBUG page discloses the URLconf.
3. **R10-L1/L3** — flatten the `mfa_required`/`invalid_credentials` distinction behind one envelope (or accept it and document it), and let the status-corpus gate cover the `AGENTS.md` header so the N-3 drift class stops recurring.

---

## 2. Scope, method and target understanding

### 2.1 Architecture (docs + code)

- **Backend** — Django 6 (pyproject pins `django==6.0.11` after P212), DRF + SimpleJWT, service-layer supremacy over unmanaged models, `ATOMIC_REQUESTS`, typed domain exceptions (`ValidationError(code=…)`), Redis/Celery support, WeasyPrint, `pyotp` + Fernet-sealed TOTP secrets, `webauthn`.
- **Data** — SQL-first PostgreSQL 17: `apps/backend/database_schema.sql` is the sole schema authority (currently v1.2.65 per the refresh log), 7 domain schemas, FORCE RLS with transaction-local `app.current_user_id` / `app.current_org_id` GUCs, `NUMERIC(19,4)` money, `ROUND_HALF_UP`, immutable journal/statutory records enforced by triggers, documented census **42 domain objects / 141 policies**.
- **Frontend** — Next.js 16 / React 19 / Tailwind, in-memory access token + HttpOnly refresh cookie + JS-readable `session_hint`, TanStack Query, Radix primitives, a client GST engine that mirrors the server's 2-dp arithmetic.
- **GST surface** — 21-box IRAS F5 model (+ the `gst.compute_f5_return` SQL twin), F7 error-disclosure and F8 final-return flows, partial-exemption/apportionment engine, RC/OVR regime monitors (P203–P205), tax-code rate history (SR/ZR/ES/TX/TX-E/BL/… at 7/8/9%), period-lock and overlap triggers.
- **Live topology (docker docs, cross-checked against observed behaviour)** — the z-dev-sandbox mirror: PostgreSQL 17 + Redis + Django **development** server (`config.settings.development`, `DEBUG=True`) + Next **dev** server, code baked at image build, exposed by a Cloudflare Tunnel as `ledgersg.jesspete.shop` (:3000) and `ledgersg-api.jesspete.shop` (:8000). Observed live and consistent: `turbopack`/`next-devtools` dev chunks in the SSR HTML, Django technical 404 pages, API CSP in **report-only** form.

### 2.2 Documentation read (and how)

| Document | How read | Confidence of statements drawn from it |
|---|---|---|
| `AGENTS.md` (96 KB) | head + architecture/principles/F5-box/security sections + grep | Reasoned |
| `CLAUDE.md` (224 KB) | headings + grep-extracted MFA/GST sections | Reasoned |
| `README.md` (506 KB) | headings + status surfaces | Reasoned |
| `Project_Architecture_Document.md` | head + component/data sections | Reasoned |
| `docs/DEPLOYMENT.md` (5.8k lines) | topology + settings-profile sections | Reasoned |
| `API_CLI_Usage_Guide.md` (448 KB) | route register + the P20 erratum rows + payload shapes | Reasoned (route shapes Verified against `urls.py`) |
| `docker/README.md`, `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`, `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`, `docs/z-dev-sandbox_containers_start_log_7.md` | read (runbook + runner auth flow + knob table) | Verified (read) |
| `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` | read in full | Verified (read) |
| `CHANGELOG.md` (P201–P215 entries), `scripts/status_manifest.json` | read | Verified (read) |

### 2.3 Skills applied (native fallback, not the Python orchestrator)

`code-review-and-audit` → tiered pass (architecture → seam-by-seam source tracing → adversarial probes), standard finding format, severity taxonomy; `security-and-hardening` → OWASP lens on authn/authz, session, crypto, injection, disclosure; `code-quality-standards` → correctness/error-handling/performance/testing/maintainability/consistency; `verification-and-review-protocol` → the confidence vocabulary and the §7 ledger; `webapp-testing-journey` + `e2e-testing-lessons` → real-world scenario script (happy path + boundary + adversarial + failure paths); `z-sandbox-tests-execution` → mirror topology and runner semantics. The packaged `audit_runner.py` orchestration was **not** executed and is not claimed to have been.

---

## 3. Deep dive — MFA (TOTP / recovery codes / step-up / WebAuthn / policy)

Grades: **V** = Verified at source this session, **R** = Reasoned (traced, not executed), **L** = Verified live.

| Control | Implementation | Grade | Note |
|---|---|---|---|
| Secret at rest | Fernet-sealed TOTP secret (`common/mfa_crypto.py`), never returned after enrolment | V | Enrolment surfaces the secret once in the UI card (`#mfa-secret`) — intended enrolment UX |
| Code comparison | RFC-6238 with ±1 step window; `hmac.compare_digest` on **encoded bytes** (`mfa_service._matched_counter`) | V | The byte form also fixes the non-ASCII `TypeError`→500 class a prior round found |
| Replay | matched counter pinned in the conditional `UPDATE … WHERE` | R | Anti-replay design is correct; concurrency behaviour not executed here |
| Wrong-code accounting | `F()` increment + conditional `UPDATE` (no read-modify-write loss), threshold lock, cumulative ladder 15 min → 1 h → 24 h, cap at `DEVICE_LOCK_CAP = 10` | V | Ladder rung chosen **inside** the same statement (P202) — the race residue is closed |
| Lock cap | 10th lock uses `DEVICE_LOCK_CAP_WINDOW = 100 years` and never self-clears; message names the recovery-code escape | V | **R10-I1**: no operator-side unlock surface; a user who exhausts both ladder and recovery codes is permanently locked out of that factor |
| Recovery codes | 8 single-use 128-bit codes, sha256-stored, consumption is single-shot with an N-left notice | R | P211 sends `RECOVERY_CODE_USED` out-of-band |
| Step-up | `require_step_up(user, scope, sid)` — session-lineage-bound (stamp **and** `sid` must match), scope-stamped (`filing`, `role_grants`, `gst_settings`, `gst_payment`, …), fail-closed on unregistered scope and on sid-less callers | V | Correctly fail-closed; a factor-less actor passes only on the unprivileged opt-in tier |
| Filing seam | `require_step_up(filed_by_id, scope="filing", sid=actor_sid)` inside the row lock, before the FILED mutation | V | Plus P208 four-eyes knob and the P154 count-based segregation gate (§4, R9-M2) |
| Policy enforcement | `enforced_mfa_bindings()` now routes through `core.resolve_enforced_mfa_bindings` (`SECURITY DEFINER`, pinned `search_path`, returns only the caller's own accepted org/role rows) | V | This closes **R8-H3** — the pre-P207 ORM read was RLS-invisible on auth routes (no org GUC) and therefore failed *open*. Residual (R): the resolver is a superuser-owned definer function; it is consistent with the repo's `audit.log_change` precedent and the P199 REVOKE doctrine, but its owner/superuser posture should be part of any deployment review |
| Enrolment gate | `gate_login_enrolment` refuses a factor-less actor holding a knob-listed role past the 14-day window, with the refusal naming each enforcing org/role | V | Correctly discloses minimally |
| Notifications | `security_notification_service` — `MFA_DEVICE_LOCKED`, `MFA_DISABLED`, `RECOVERY_CODE_USED` via the P197 outbox + SMTP (P211) | V (code) | Closes **F-09**; live SMTP delivery is the repo's claim (Reasoned here) |
| WebAuthn | sign-count clone detection, 120 s sealed single-use challenges | R | Not exercised (no authenticator). Live route shape confirmed: `/api/v1/auth/webauthn/begin/` answers 401 `not_authenticated` (i.e. routed and auth-gated — closes the round-8 route-map Low) |
| Login state-blindness | Unknown email and wrong password both answer `invalid_credentials` | L | **But** correct password + enrolled factor answers `mfa_required` (R10-L1) |

**MFA verdict:** the implementation is genuinely robust — constant-time compare with the encoding fix, atomic ladder escalation, lineage- and scope-bound step-up that fails closed, single-use recovery codes, and now a fail-closed (not fail-open) policy resolver. The residual risk is operational: the shared demo account carries a live factor whose secret this audit does not hold, and there is no operator unlock path (R10-I1).

---

## 4. Deep dive — GST returns (F5 / F7 / F8) and IRAS alignment

| Concern | Implementation | Grade | IRAS/SG alignment note |
|---|---|---|---|
| Line GST | `calculate_line_gst`: `Decimal(1).scaleb(-rounding)` quantum, `ROUND_HALF_UP`, BCRS deposits GST-exempt, **negative rate refused** (`gst_rate_negative`) | V | Matches IRAS per-invoice/per-line cent rounding; the negative-rate class was an earlier audit's finding |
| Boxes 1–4 | Boxes 1/2/3 from tax-point supplies; `box4 = Σ truncated(1,2,3)` with whole-dollar `ROUND_DOWN` presentation (`_WHOLE_DOLLAR_BOXES`) | V | Mirrors the myTax auto-sum of whole-dollar boxes rather than summing unrounded figures |
| Box 5 / 7 | Taxable purchases and claimable input tax exclude input-denied (BL) lines | R | Consistent with IRAS "input tax claimable" rules; live arithmetic was verified in round 9 and is carried as prior evidence |
| Box 8 | `box6 − box7` | V | |
| Boxes 18–21 (IGDS) | `_derive_igds_boxes` is the single gate at compute-initial, apportionment-restore **and** `file_return`; non-IGDS → all-zero pair; non-IGDS + non-zero Box 19/21 at filing raises the typed `igds_section_requires_approval` refusal naming Box 9 as the MES channel | V | **Closes F-01 / R9-L3 / R8-M1.** IRAS reserves Boxes 18–21 for the IGDS section; a fifteen-box filer's immutable receipt can no longer carry them |
| Box 13 | Negative Box 13 refused at the statutory boundary (`negative_box_value`), other boxes may file negative with evidence; P208 `box13_variance_review_required` gate on a non-zero GL variance | V | Matches IRAS "negative amounts are not allowed in Box 13 (Revenue)" |
| Overrides | Box overrides at `file/` require `override_reason` (≥ 10 chars) and land in the declaration/notes evidence trail | V | |
| Declaration | `filing_declaration` snapshot + SHA-256 + overrides/amendments arrays; FILED rows immutable (recompute 400, re-file `return_already_filed`) | V | Good statutory-record discipline |
| Overlap | Service predicate + DB trigger (`GST-P201` signature) across F5/F8 windows and types | V | P206 narrowed the `IntegrityError` swallow to the `23505` exact-duplicate race; trigger `check_violation` now surfaces as typed `overlapping_period` — **closes R8-M3** |
| Filing reference | Required at the API boundary (`GSTReturnFileSerializer`), recorded with `iras_confirmation` | V | The product **prepares** returns and records a filer-supplied acknowledgement; it does **not** submit to myTax/Corppass (documented boundary — **F-11** stays informational) |
| Payment evidence | `pay_return` persists the **operator-supplied** `payment_date` as `paid_at` (org-tz midnight), one-shot guarded by `paid_at IS NULL` conditional update, step-up scoped `gst_payment`; `payment` + `paid_at` exposed on the DETAIL read | V | **Closes R8-M2 and R8-L1** |
| F7 / F8 | `request-f7/` route (hyphen) with the corrected `return_already_filed` message; F8 retained-asset schedules + declare-final + checklists | V | **Closes R9-L4** |
| Frequency | Org PATCH may not move MONTHLY↔QUARTERLY while live (DRAFT/COMPUTED/REVIEWED) returns exist | V | **Closes R8-L2** |
| IGDS onboarding | `igds_approved` now writable through the org settings surface, gated by GST registration and forcing MONTHLY filing per IRAS | V | **Closes F-02** |
| Regime monitors | RC/OVR regimes with snapshot evidence (P203–P205) | R | Not exercised |
| Manual journals | API create surface restricts `source_type` to `MANUAL`; `journal_service` refuses system/control accounts (`system_control_account`) | V | **Closes R9-M1** (both halves) |

**GST verdict:** the statutory-arithmetic and statutory-record behaviour at source is correct and now matches what the documentation has long claimed. The one regulatory-compliance gap that is *by design* is the myTax submission boundary: "FILED" is a self-attestation recorded by an operator, with no late-penalty estimation and no outbound IRAS submission. That is honest but must stay prominently labelled in the UI copy so an operator cannot mistake it for an IRAS filing.

---

## 5. Live E2E — executed scenarios and observed results

All probes ran 2026-12-14 17:29–17:40 UTC from this sandbox through Cloudflare (`cf-ray …-SEA`). Harness: `audit-e2e-harness/live_scenario_e2e.py`. Note: the Cloudflare edge enforces a browser-signature check (error 1010) that rejects the Python `urllib` default UA; the harness sends a `curl/8.5.0` UA (verified accepted).

| # | Scenario / probe | Observed | Verdict |
|---|---|---|---|
| E1 | `GET /health/` | 200 `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"5ed53f1c…"}` | Pass (build provenance) — `version` drift is R10-L3 |
| E2 | `GET http://ledgersg-api…/health/` (plaintext) | **200, no redirect to HTTPS** | Fail — R10-H1 (dev posture) |
| E3 | `GET /api/v1/nope-not-a-route/` and `/api/v1/not-a-uuid/documents/` with `Accept: application/json` | **Django DEBUG technical 404 HTML** (URLconf/route listing in the page) | **Fail — R10-M1** |
| E4 | CORS preflight from `https://evil.example` | 200 with **no** `Access-Control-Allow-Origin` | Pass |
| E5 | CORS preflight from `https://ledgersg.jesspete.shop` | exact `ACAO`, `ACAC: true`, `max-age 86400`, `Vary: Origin` | Pass |
| E6 | `POST /auth/login/` demo pair | 401 `{"error":{"code":"mfa_required", …}}` | Mixed — password accepted (R10-H1), factor enforced (good) |
| E7 | `POST /auth/login/` wrong password | 401 `invalid_credentials` | Pass |
| E8 | `POST /auth/login/` unknown email | 401 `invalid_credentials` (identical to E7) | Pass — no user oracle |
| E9 | `POST /auth/register/` (new address) | 201 `"Registration received. If this address is new, an account is ready — verify the link we emailed you, then sign in."` | Pass — state-blind, no token minted |
| E10 | `POST /auth/login/` for the unverified new account | 401 `invalid_credentials` | Pass — unverified accounts cannot authenticate (P197 doctrine) |
| E11 | `POST /auth/password-reset/` for existing vs unknown address | **identical** 200 `"If that email is registered, a password reset link has been sent"` | Pass — state-blind |
| E12 | `POST /auth/webauthn/begin/` | 401 `not_authenticated` (JSON envelope) | Pass — route exists and is auth-gated (round-8 route-map Low closed) |
| E13 | `GET /api/v1/{random-uuid}/gst/returns/` unauthenticated | 401 `{"error":{"code":"not_authenticated", …}}` | Pass |
| E14 | `GET /api/v1/` root | JSON index + `docs: https://docs.ledgersg.sg/api` | Pass |
| E15 | `HEAD /health/` | 405 with `Allow: OPTIONS, GET` | Pass |
| E16 | API response headers | `x-content-type-options`, `x-frame-options`, COOP, referrer-policy, **CSP in report-only**; **no HSTS on API responses** | Partial — R10-H1 family |
| E17 | Web `/login/` SSR | 200; HSTS `preload`, CSP, XFO `DENY`, COOP/CORP/COEP, permissions-policy, `form method="post"`, labelled inputs (`for`/`id`), `required`, `minLength=8`, passkey affordance with `data-testid` | Pass (a11y/semantics by inspection) — CSP allows `'unsafe-eval'` + `'unsafe-inline'` scripts (dev-mode posture) |
| E18 | Web `/` | 307 → `/dashboard` | Pass |
| E19 | Authenticated business scenario (org → contacts → invoice/bill → F5 compute → review → file → pay → F7) | **Blocked at E6 by the TOTP factor** | Not executed (see §0) — graded at source in §4 |
| E20 | Live build provenance | `5ed53f1c` is an ancestor of `main` (git) and is the HEAD the z-sandbox refresh log rebuilt | Pass |

**Live verdict:** every surface reachable without a factor behaves correctly and state-blindly; the two live defects are the ones the operator has explicitly chosen to keep (dev stack + published credential) and the new R10-M1 envelope/DEBUG interaction.

---

## 6. Findings (this round), ordered by severity

### R10-H1 — HIGH (carried; open by operator decision) · Published Owner credential is still password-valid and the public host runs the development stack

- **Location:** `docker/env_settings_explained.md:9-10` (published pair), `docker/run_z_sandbox_tests.sh` (uses it), `apps/backend/config/settings/development.py:25,242-243`, live hosts.
- **Description:** `POST /api/v1/auth/login/` with the repository-published `demo@ledgersg.sg` / `demo1234pass` reaches the second-factor step (`mfa_required`), i.e. **the password is still accepted** on a public host. The same host serves the development settings profile: plaintext HTTP answers 200 (no redirect), the API's CSP is report-only, the web SSR ships dev-server chunks, and `SESSION_COOKIE_SECURE = False` in the dev profile.
- **Evidence:** live probes E2/E6/E16/E17; `development.py` lines quoted above.
- **Impact:** anyone with repository access holds a valid password for a public accounting system; the only thing standing between them and an Owner session is a TOTP factor on a shared account. Any real data placed behind this tunnel would be exposed.
- **Recommended fix:** rotate/remove the published pair, revoke sessions, scrub deterministic privileged seeding from public images, and put the tunnel behind Cloudflare Access or run the production settings profile. Keep it an explicit release gate while it remains open.
- **Confidence:** **Verified** (live + source). Mitigation note: the account now enforces TOTP (Verified live), which materially reduces — but does not remove — the exposure.

### R10-M1 — MEDIUM (new) · The P209 JSON error envelope is unreachable under `DEBUG=True`; the live mirror answers unauthenticated callers with Django technical HTML (URLconf disclosure)

- **Location:** `apps/backend/config/urls.py:210-253` (`api_json_404` / `api_json_500`, `handler404`/`handler500`), `apps/backend/config/settings/development.py:25` (`DEBUG = True`).
- **Description:** Django does not invoke `handler404`/`handler500` when `DEBUG` is true — it renders its technical response instead. So the P209 fix ("the JSON 404/500 fallback handlers for `/api/`", CHANGELOG 3.99.42) cannot take effect on any deployment running the development profile, which is exactly what the public tunnel runs. The technical 404 page discloses the URLconf/route table to unauthenticated callers.
- **Evidence:** live E3 — `GET /api/v1/nope-not-a-route/` and `/api/v1/not-a-uuid/documents/` with `Accept: application/json` return `text/html` technical 404 pages; the code contains a correct JSON handler that is bypassed.
- **Impact:** API consumers parsing the documented `{error:{code,message}}` envelope break on 404s; the debug page leaks routing information. Prior rounds graded this as a consequence of R9-H2/R8-H2 (dev stack); this round separates it because the fix is real but demonstrably inert on the only public deployment.
- **Recommended fix:** implement the envelope in middleware (or a DRF exception handler) that runs regardless of `DEBUG`, **or** run the production settings profile on the public mirror; then re-run probe E3 as a standing live gate.
- **Confidence:** **Verified** (live) + **Reasoned** (the Django `DEBUG`/`handler404` interaction).

### R10-L1 — LOW (new) · `mfa_required` vs `invalid_credentials` is a credential-verification oracle

- **Location:** `apps/backend/apps/core/services/auth_service.py` (~line 239-271), live E6 vs E7/E8.
- **Description:** the login seam is state-blind between unknown-email and wrong-password (good), but a correct password on a factor-enrolled account returns the distinct `mfa_required` envelope. An attacker who guesses a password learns definitively that it is correct.
- **Evidence:** live E6/E7/E8.
- **Impact:** limited (the guesser must already have the correct password), but it deviates from the repository's own stated no-oracle doctrine and confirms credential validity to an attacker.
- **Recommended fix:** either accept and document the trade-off (most products do — the prompt must distinguish), or return a neutral envelope and let the client discover the factor step afterwards.
- **Confidence:** **Verified** (live).

### R10-L2 — LOW (residual of R9-L7) · Python `repr` leakage survives in three operator-facing messages

- **Location:** `apps/backend/apps/gst/services/return_service.py:2641` (`open_market_value`), `:2727` (`retained_assets_total_omv`), `:2887` (`payment_amount`).
- **Description:** P206 fixed the filed-box message (`{value!s}`), but three sibling messages still interpolate `{value!r}`, so an operator can see `Decimal('5')`-style text.
- **Evidence:** source lines above (the fixed and unfixed forms are adjacent in the same module).
- **Impact:** cosmetic/UX and a small internal-representation disclosure.
- **Recommended fix:** switch the three sites to the same plain-number rendering the box message uses.
- **Confidence:** **Verified** (source).

### R10-L3 — LOW (recurring; F-10 / N-3 / R8-L3) · Documentation and status drift

- **Location:** `AGENTS.md:1-12` (header cites "At P201: pytest 3504 · vitest 1287 … badge 4877 · schema v1.2.58") vs `scripts/status_manifest.json` (`badge_total: 5177`, current schema v1.2.65) and CHANGELOG 3.99.48; live `/health/` `version: "1.0.0"` vs product 3.99.48.
- **Description:** the N-3 drift class keeps recurring on surfaces the status-corpus gate does not cover (the AGENTS header, the health `version` field). The P213/P214 doc-truth waves closed the surfaces they named; these two slipped through.
- **Evidence:** head of `AGENTS.md` read this session; manifest JSON read this session; live E1.
- **Impact:** a reader trusting the header under-counts the suite by ~1.7k tests and sees a stale schema version — the exact "claim-vs-code drift" risk class the 2026-12-13 rounds identified.
- **Recommended fix:** add both surfaces to the standing corpus gate (the manifest is already the single source), and derive the health `version` from the package/CHANGELOG version rather than a static literal.
- **Confidence:** **Verified** (read + live).

### Informational

- **R10-I1** — TOTP cap lock (10th) never self-clears and the only escape is a recovery code; no operator unlock exists (`mfa_service.DEVICE_LOCK_CAP_WINDOW`). Reasoned. Consider an audited admin unlock.
- **R10-I2** — the mirror has no Celery/Beat container, so filing reminders, overdue sweeps and outbox dispatch retries do not run there; documented in the docker runbook. Verified (docs read).
- **R10-I3** — the shared demo account accumulates residue from every audit round (orgs, documents, filed returns). Verified (prior rounds' own ledgers + the runbook's substrate doctrine). Recommend per-audit disposable identities.
- **R10-I4** — the myTax submission boundary and the step-up/UX notes from the prior rounds stand unchanged (§4).

---

## 7. Prior-report resolution matrix (the four 2026-12-13 reports)

Legend: **Resolved** (verified at source this session) · **Resolved (live)** · **Residual** · **Open (operator decision)** · **Open (by design)** · **Superseded**.

### 7.1 `Independent_Code_Review_Audit_Report_2026-12-13_1.md` — F-01 … F-12

| ID | Finding | Status | Evidence (this session) | Confidence |
|---|---|---|---|---|
| F-01 | Documented IGDS refusal missing; non-IGDS filer files Boxes 19/20 | **Resolved** | `return_service.py` P206 block raises `igds_section_requires_approval` at `file_return` when `not igds_approved and (box19 ≠ 0 or box21 ≠ 0)`; `_derive_igds_boxes` zeroes the 18/20 pair for non-IGDS | Verified (code) |
| F-02 | No write surface for `igds_approved` | **Resolved** | `core/serializers/organisation.py:422,531-572` — writable field, GST-registration consistency pair, IRAS monthly force | Verified (code) |
| F-03 | Blank-UEN collision; UEN squatting/oracle | **Resolved** | `organisation_service.py:73` (create normalises blank → `NULL`) and `:389` (PATCH path); format validators reject malformed UEN/GST numbers | Verified (code) |
| F-04 | Public host runs the dev stack over plaintext | **Open (operator decision)** | live E2/E16/E17; `development.py:25,242-243` | Verified |
| F-05 | Published Owner credentials work on the public host | **Open (operator decision), partially mitigated** | live E6 (`mfa_required` ⇒ password accepted) | Verified |
| F-06 | Box-13 variance warning non-gating | **Resolved** | `return_service.py:1507-1514` `box13_variance_review_required` gate at the filing seam | Verified (code) |
| F-07 | Unbounded `gst_reg_date`; frequency missing from org payload | **Resolved** | `organisation.py:140-152` (+30-day cap); `gst_filing_frequency` in the org serializer fields | Verified (code) |
| F-08 | Inconsistent error envelopes | **Residual → R10-M1** | P209 handlers exist (`config/urls.py:210-253`) but are inert under `DEBUG=True`; live E3 shows HTML | Verified |
| F-09 | No out-of-band security notifications | **Resolved** | `security_notification_service.py` (lock/disable/recovery-used) wired to the P197 outbox + SMTP (P211) | Verified (code) / Reasoned (delivery) |
| F-10 | Documentation/status drift | **Residual → R10-L3** | `AGENTS.md` header vs manifest | Verified |
| F-11 | "FILED" is self-attestation; no myTax submission | **Open (by design)** | `filing_reference` required at the API boundary; no outbound IRAS call anywhere in `apps/` | Verified (code) |
| F-12 | Step-up ergonomics | **Open (design note)** | scope-stamped windows (P202) | Reasoned |

### 7.2 `…_2026-12-13_2.md` (Round 9) — R9-H1 … R9-I7

| ID | Finding | Status | Evidence | Confidence |
|---|---|---|---|---|
| R9-H1 | Published Owner credentials live-valid, committed in 12+ files | **Open (operator decision)** | live E6 | Verified |
| R9-H2 | Dev profile over plaintext; non-`Secure` refresh cookie; DEBUG HTML | **Open (operator decision)** | live E2/E16/E17 (cookie flags not observable this round — login blocked by MFA) | Verified (transport) / Unverifiable (cookie flags) |
| R9-M1 | Manual journals can post to GST control accounts and forge `source_type` | **Resolved** | `journal/serializers.py:155-186` (`MANUAL`-only choice with a typed refusal) + `journal_service.py:236-275` (`system_control_account` refusal for `is_system OR is_control` accounts) | Verified (code) |
| R9-M2 | Filing seam neither four-eyes nor MFA-enforced | **Resolved (policy-based)** | `return_service.py:1428` (`require_step_up(scope="filing")`), `:1466-1500` (`require_four_eyes_filing` knob + P154 count gate). Residual: the knob is **off by default**, so a single-filer org can still self-review-and-file unless the org opts in | Verified (code) / Reasoned (default posture) |
| R9-L1 | Error-envelope inconsistency; DEBUG HTML on API routes | **Residual → R10-M1** | as above | Verified |
| R9-L2 | TOTP lock cap is a 100-year window; no-code probe charges it | **Open (by design)** | `mfa_service.py:81,91` | Verified (code) |
| R9-L3 | IGDS residual + stale claim (`igds_section_requires_approval` nonexistent) | **Resolved** | the typed error now exists and is raised | Verified (code) |
| R9-L4 | Error message names a nonexistent `request_f7` route | **Resolved** | message names `request-f7/` (`return_service.py` filing-seam copy) | Verified (code) |
| R9-L5 | API guide documents a nonexistent `/generate/` route | **Resolved** | the 3 remaining `generate/` matches in `API_CLI_Usage_Guide.md` are erratum/narrative text (P20/X-M5 erratum + prose), not route documentation | Verified |
| R9-L6 | UEN/GST numbers accepted without format validation | **Resolved (format)** | `validate_uen` / `validate_gst_reg_number` on create + both PATCH paths. Check-letter verification is documented as not possible (ACRA publishes no checksum) | Verified (code) |
| R9-L7 | Validation text leaks Python repr | **Residual → R10-L2** | box message fixed; 3 siblings still `!r` | Verified |
| R9-L8 | Dashboard threshold field ambiguous | **Resolved** | `dashboard_service.py:147-151` now emits `current_turnover` beside `gst_threshold_limit` | Verified (code) |
| R9-I1…I7 | Outage, shared residue, health version, myTax boundary, doc drift, refund visibility, step-up UX | Mostly standing; **R9-I3** (health `version`) → R10-L3 | live E1 | Verified |

### 7.3 `…_2026-12-13_3.md` (Round 8)

| ID | Finding | Status | Evidence | Confidence |
|---|---|---|---|---|
| R8-F1…F14 | Resolved-in-window catalogue for rounds 3–5 | **Superseded / confirmed** by §7.1–7.2 | — | — |
| R8-L1 | Passkey-begin route probe 404s (route-map gap) | **Resolved** | live E12: `/api/v1/auth/webauthn/begin/` → 401 `not_authenticated` (routed, auth-gated) | Verified (live) |
| R8-L2 | `/api/v1/orgs/` guess-path 404s | **Not a defect** | the canonical surface is `/api/v1/organisations/` (live E14 root index) | Verified (live) |
| R8-M1 | Shared-mirror cross-talk owns the demo account's default org | **Standing → R10-I3** | residue persists by construction | Verified (docs) |
| R8-M2 | IGDS/file-seam fixes not live re-verified | **Resolved at source; live re-proof still outstanding** (blocked by the MFA gate this round) | code verified | Verified (code) |
| R8-I1…I3 | Build provenance, session_hint Domain, corpus counts | **Standing**; live build now post-P205 (post-P215 even) | live E1/E20 | Verified |

### 7.4 `…_2026-12-13_4.md` — R8-H1 … R8-I4

| ID | Finding | Status | Evidence | Confidence |
|---|---|---|---|---|
| R8-H1 | Published Owner credential live-valid | **Open (operator decision)** | live E6 | Verified |
| R8-H2 | Public dev stack exposes DEBUG, insecure transport/cookies | **Open (operator decision)** | live E2/E3/E16/E17 | Verified |
| R8-H3 | Org-policy MFA lookup RLS-invisible on auth routes (fail-open) | **Resolved** | `core.resolve_enforced_mfa_bindings` (SECURITY DEFINER, pinned `search_path`, caller-scoped rows) + `org_policy_service.enforced_mfa_bindings` executes exactly that function | Verified (code) |
| R8-M1 | Non-IGDS filer files IGDS-only boxes via reviewed overrides | **Resolved** | typed `igds_section_requires_approval` at the statutory boundary | Verified (code) |
| R8-M2 | Supplied GST payment date ignored | **Resolved** | `pay_return` persists `payment_date` as `paid_at`, conditional one-shot update | Verified (code) |
| R8-M3 | Period creation swallows overlap-trigger integrity failures | **Resolved** | `IntegrityError` handling narrowed to SQLSTATE `23505` (+ exact-sibling idempotent skip); `GST-P201` trigger text maps to typed `overlapping_period` | Verified (code) |
| R8-L1 | Payment evidence absent from the detail response | **Resolved** | `payment` + `paid_at` in `GSTReturnDetailSerializer.Meta.fields` | Verified (code) |
| R8-L2 | Filing-frequency transitions uncontrolled | **Resolved** | live-return census guard in the org update serializer | Verified (code) |
| R8-L3 | Architecture-document status drift | **Residual → R10-L3** | `AGENTS.md` header | Verified |
| R8-I1…I4 | myTax boundary, tunnel events, test-data residue, verification limits | **Standing** | §6 informational rows | Verified/Reasoned |

**Matrix summary (non-informational rows across the four reports):**

- **Resolved and Verified at source — 19 rows:** F-01, F-02, F-03, F-06, F-07, F-09 · R9-M1, R9-M2, R9-L3, R9-L4, R9-L5, R9-L6, R9-L8 · R8-H3, R8-M1, R8-M2, R8-M3, R8-L1, R8-L2.
- **Resolved with a named residual — 3 rows:** F-08 / R9-L1 / (round-8 equivalent) → **R10-M1**; F-10 / R8-L3 / R9-I3 → **R10-L3**; R9-L7 → **R10-L2**.
- **Open by operator decision (one posture family) — 6 rows:** F-04, F-05, R9-H1, R9-H2, R8-H1, R8-H2.
- **Open by documented design — 3 rows:** F-11 (myTax submission boundary), R9-L2 (TOTP cap window, recovery-code escape), R9-M2's default-off four-eyes knob (the mechanism itself is implemented).

The ID spaces of the four reports overlap (both `_3` and `_4` use the `R8-` prefix for different registers), so counts above are per-row, not per-ID.

---

## 8. Regulatory-compliance review (Singapore)

| Obligation | Where it lands in the product | Assessment |
|---|---|---|
| GST F5 figures per IRAS "Completing GST returns" | 21-box model, whole-dollar presentation, Box 4 = myTax auto-sum, Box 13 non-negative at filing | **Aligned** (Verified at source; arithmetic live-verified in round 9 and carried) |
| IGDS section (Boxes 18–21) reserved for approved filers | `_derive_igds_boxes` + the P206 refusal | **Aligned** — the non-IGDS leak is closed |
| Monthly filing for IGDS-approved businesses | `igds_approved` write surface forces MONTHLY and refuses contradictions | **Aligned** (Verified at source) |
| Full tax invoice content above S$1,000 (customer name + address) | approval gate refuses address-less customers over the threshold (P129) | **Aligned** (Reasoned; live-verified in round 9) |
| Tax invoice / record retention (5 years) | immutable journals, statutory triggers, PDPA retention matrix, audit-log coverage with `field_level_deltas_from` disclosure | **Aligned** (Reasoned) |
| Payment/adjustment evidence | one-shot payment evidence with operator-declared date, override reasons, declaration snapshots with SHA-256 | **Aligned** — improved this cycle (R8-M2/R8-L1 closed) |
| myTax/Corppass submission | **not** performed; `filing_reference` is operator-supplied | **Boundary, disclosed** — "FILED" must keep meaning "recorded as filed locally"; keep the copy explicit (F-11) |
| Late-filing penalty awareness | not modelled | **Gap (informational)** — a due-date/penalty estimate would help operators; no statutory claim is currently made |
| UEN / GST-reg-number validity | ACRA-format and M-form validation; no check-letter verification (ACRA publishes no checksum) | **Reasonable**; document the limitation in the UI (already in the error copy) |
| PDPA (access/correction/erasure, DNC) | contact consent, erase, marketing clearance, breach log/screening services exist | **Reasoned** — not exercised this round |
| Access control / segregation | RLS per tenant, role permissions, four-eyes knob, MFA policy resolver, step-up on the crown jewels | **Aligned**, with the caveat that four-eyes is opt-in per org |

---

## 9. Verification ledger

| # | Check | How | Result |
|---|---|---|---|
| 1 | Repo provenance | `git clone`, `git rev-parse HEAD` | `4293c90` — Verified |
| 2 | Live build = repo code | `git fetch --depth 300` + `git cat-file -e 5ed53f1c` + `git merge-base --is-ancestor 5ed53f1c HEAD` | Verified — live SHA is an ancestor of `main`, i.e. contains P206–P215 |
| 3 | P206 IGDS refusal | read `return_service.py` `_derive_igds_boxes` + the `file_return` P206 block | Verified |
| 4 | P206 payment date | read `pay_return` (`paid_at` from `payment_date`) + `get_payment` + `Meta.fields` | Verified |
| 5 | P206 IntegrityError narrowing | read the period-creation `except` block (23505 / `GST-P201`) | Verified |
| 6 | P206 journal guards | read `journal/serializers.py` + `journal_service.py` | Verified |
| 7 | P207 MFA resolver | read `database_schema.sql` function + `org_policy_service.enforced_mfa_bindings` | Verified |
| 8 | P208 four-eyes + frequency guard | read `return_service.py` filing seam + `serializers/organisation.py` | Verified |
| 9 | P209 envelope handlers | read `config/urls.py` + live probe E3 | Verified (handlers exist; inert under DEBUG — R10-M1) |
| 10 | P211 notifications | read `security_notification_service.py` | Verified (code) |
| 11 | P212 dependency floor | read CHANGELOG 3.99.45 + `pyproject` pin `django==6.0.11` | Verified (read); scanners not run here |
| 12 | Live platform/auth probes | harness E1–E18, E20 | Verified (25+ requests, outputs captured in §5) |
| 13 | Authenticated scenario | blocked by the TOTP factor on the shared demo account | Unverifiable this round |
| 14 | Backend/web test suites | not runnable here (Python 3.11, no PG17/Redis/Docker) | Unverifiable here (repo claims 3777 / 1314 / 86) |
| 15 | Browser/a11y journey | no browser in this sandbox | Unverifiable here (SSR + headers inspected instead) |

---

## 10. Recommendations & handoff

**Release gate (unchanged, must stay explicit):** no real credentials, customer data or statutory books on the public tunnel until (a) the published Owner pair is rotated/removed and (b) the tunnel is behind Cloudflare Access or the production settings profile. The owner's standing instruction deliberately defers this family; it is therefore a *decision*, not a *closed finding*, and this report records it as open.

**Priority order for the next cycle:**

1. **R10-M1** — make the JSON error envelope DEBUG-independent (middleware/DRF handler), and add live probe E3 to the standing gate set. Low effort, closes a consumer contract break and an information disclosure.
2. **R10-L1** — decide the login-oracle posture and pin it with a test either way.
3. **R10-L2 / R10-L3** — the three `!r` interpolations; extend the status-corpus gate to the `AGENTS.md` header and derive the health `version` from the product version.
4. **R9-M2 residual** — consider defaulting `require_four_eyes_filing` to on for multi-member orgs (it is currently opt-in), and surface the current state in the org settings UI.
5. **Operational** — per-audit disposable identities instead of the shared demo account (R10-I3); an audited admin unlock for the TOTP cap (R10-I1).

**Test-data cleanup:** this round created no persistent state on the live system (registration probe `audit-r10-probe@example.com` remains unverified and unusable; no orgs, documents or returns were created because the authenticated leg was blocked).

**Deferred debt explicitly recorded:** dependency scanners and the repo's own suites were not executed in this environment (§0); live GST write-path behaviour is graded at source, not on the tunnel; browser behaviour (reload-bounce, modals, axe scans) is not re-verified here.

---

## Appendix A — Reproduction commands

```bash
# build provenance
curl -s https://ledgersg-api.jesspete.shop/health/
git fetch --depth 300 origin main && git merge-base --is-ancestor 5ed53f1c30b9e6f565392d3f4ed92d777501f217 HEAD && echo "live build is repo code"

# error envelope (R10-M1)
curl -s -H 'Accept: application/json' https://ledgersg-api.jesspete.shop/api/v1/nope-not-a-route/ | head -c 200

# CORS
curl -s -i -X OPTIONS https://ledgersg-api.jesspete.shop/api/v1/auth/login/ \
  -H 'Origin: https://evil.example' -H 'Access-Control-Request-Method: POST' | grep -i access-control

# auth-state matrix (safe: 3 requests, no lockout pressure)
curl -s -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ \
  -H 'Content-Type: application/json' -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'
curl -s -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ \
  -H 'Content-Type: application/json' -d '{"email":"demo@ledgersg.sg","password":"wrong-password-1"}'

# full scenario harness
python3 audit-e2e-harness/live_scenario_e2e.py
```

Note: the Cloudflare edge rejects the Python `urllib` default User-Agent (error 1010); send a `curl/*` or browser UA.

## Appendix B — Source seams re-read this session

`apps/backend/apps/gst/services/return_service.py` (`_derive_igds_boxes`, `file_return`, period creation, `pay_return`) · `apps/backend/apps/gst/serializers.py` · `apps/backend/apps/gst/views.py` · `apps/backend/apps/gst/urls.py` · `apps/backend/apps/gst/services/calculation_service.py` · `apps/backend/apps/core/services/{mfa_service,org_policy_service,organisation_service,security_notification_service}.py` · `apps/backend/apps/core/serializers/organisation.py` · `apps/backend/apps/core/urls/auth.py` · `apps/backend/apps/journal/{serializers.py,services/journal_service.py}` · `apps/backend/apps/reporting/services/dashboard_service.py` · `apps/backend/apps/invoicing/{urls.py,serializers.py}` · `apps/backend/config/{urls.py,settings/base.py,settings/development.py}` · `apps/backend/database_schema.sql` (P207 resolver) · `scripts/status_manifest.json` · `CHANGELOG.md` (3.99.34–3.99.48) · `docs/REMEDIATION_PLAN_2026-12-14_P206.md` · `docker/*` runbooks.
