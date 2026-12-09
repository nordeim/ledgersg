# LedgerSG — Comprehensive Code Review & Audit Report

**Repository:** `https://github.com/nordeim/ledgersg`
**Commit audited:** `12da3656` ("update session log", HEAD of `main` as cloned 2026-12-09; feature commit `fa3402bf` P144)
**Audit date:** 2026-12-09 (UTC)
**Auditor mode:** Mode C (Audit / Review) — findings only; no source modifications were made to the LedgerSG repository
**Skill pipeline:** `code-review-and-audit` (deep profile) orchestrating `code-review-checklist`, `code-quality-standards` (Six-Axis), `vulnerability-scanner` (OWASP 2025), `verification-and-review-protocol` (confidence signalling), plus finance-domain lenses `statement-auditor` (F5 tie-out discipline) and `gl-reconciler` (GL ↔ subledger reconciliation), adapted to a GST/GL context
**Focus areas (per brief):** MFA implementation · GST return implementation · functionality gaps · regulatory compliance (IRAS GST, PDPA)
**Deliverable:** this file is the authoritative artifact; an interactive viewer is provided alongside it

> **Confidence vocabulary used throughout:** **Verified** = the exact artefact was read/executed and the result observed · **Reasoned** = logical inference from code/docs, not executed · **Assumed** = depends on a stated assumption · **Unverifiable** = needs an environment this pass does not provide (no live PostgreSQL/Redis, no test execution against the LedgerSG stack).

---

## 0. Executive Summary

LedgerSG is a Django 6 REST API (`apps/backend`) + Next.js 16 web app (`apps/web`) double-entry accounting platform for Singapore SMBs, over one PostgreSQL 16 database (hand-written SQL schema as source of truth; Django migrations permanently disabled) plus Redis (cache + Celery broker). As cloned, the project reports schema rung **v1.2.35**, a **backend suite of 2,522 tests**, **1,005 vitest tests**, and **85 e2e specs (15 always + 70 backend-gated)** — see §1.2 for the verification status of these numbers.

**Headline verdict:** the MFA and GST-return subsystems are **substantially engineered and show the scars of prior audits being genuinely fixed** (row-locked filing, override allow-lists, sealed TOTP secrets, step-up gates, period-lock backstop trigger, F7/F8 vehicles). **No Critical defect was found in the MFA or GST paths reviewed.** Three **High** findings remain, all of them *residual posture/integration gaps rather than broken logic*: (1) MFA is opt-in only — privileged roles can file GST and move money single-factor; (2) there is no IRAS myTax submission integration — filing is "record in LedgerSG, transcribe into myTax by hand"; (3) the PDPA DNC Registry check is an operator manual duty, not an enforced control. Six **Medium** hardening items and a bounded set of Low/Informational notes complete the register.

| Severity | Count | Release gate |
|---|---|---|
| 🔴 Critical | 0 | — |
| 🟠 High | 3 | Must fix before any production pilot holding real tenant money or filing real GST |
| 🟡 Medium | 7 | Fix within the next sprint; two become High once multi-tenant usage scales |
| 🟢 Low | 5 | Schedule; hygiene and defence-in-depth |
| ⚪ Informational | 5 | Backlog / architectural guidance |

### Scorecard (Six-Axis, 0–5)

| Axis | Score | Basis |
|---|---|---|
| Correctness | **4.0** / 5 | GST F5 pipeline, filing state machine, and MFA lifecycle read correctly; filed-record immutability + TOCTOU locks verified by inspection |
| Security | **4.0** / 5 | Sealed secrets, lockouts, rotation, RLS fix, read-only GET doctrine; downgraded only by opt-in MFA + manual DNC |
| Architecture | **4.0** / 5 | Clean service/view separation, SQL-first schema, documented doctrines; enormous docs corpus hurts discoverability |
| Performance | **3.5** / 5 | N+1 closures landed (P89), grouped aggregates; no live profiling possible in this pass |
| Testing | **4.0** / 5 | Large, RED-first corpus with drift gates (P84); suite was not executed in this sandbox (see §1.2) |
| Regulatory fit | **3.5** / 5 | F5/F7/F8 vehicles, period lock, PDPA seams all present; no myTax API, manual DNC, no turnover-threshold monitor |

**Bottom line — Reasoned (high confidence):** LedgerSG reads as a **late-stage, audit-hardened accounting engine** whose MFA and GST cores are fit for a controlled production pilot **provided** the three High findings are accepted as explicit, minuted risks or remediated first. It is no longer the pre-alpha engine the 2026-11-21 audit described — but the docs still oversell ("enterprise-grade") in places where manual operational duties remain.

---

## 1. Scope, Method & Verification Ledger

### 1.1 Review surface

| Area | Artefact | Size (approx.) |
|---|---|---|
| Backend Python | `apps/backend` (apps: `core`, `gst`, `invoicing`, `journal`, `banking`, `coa`, `reporting`, `peppol`; `common/`) | ~200+ `.py` modules |
| Database schema | `apps/backend/database_schema.sql` (rung v1.2.35) | reported census 39/129/34 |
| Frontend TS/React | `apps/web/src` | routes, GST engine, MFA/passkey cards, login MFA step |
| Test suites | backend `tests/` + `apps/*/tests`, web `__tests__`, `e2e/` | reported 2,522 / 1,005 / 85 |
| Design docs | `Project_Architecture_Document.md` (v3.77.0), `README.md`, `AGENTS.md`, `CLAUDE.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` | ~20,700 lines combined |
| Skills applied | `skills/code-review-and-audit`, `skills/security-and-hardening`, `skills/vulnerability-scanner`, `skills/statement-auditor`, `skills/month-end-closer` (lenses) | per `skills/skills-catalog.md` |

### 1.2 What was actually checked (evidence, not assertion)

| # | Check | Method | Result |
|---|---|---|---|
| 1 | MFA secret envelope | Read `common/mfa_crypto.py` (116 lines) in full | **Verified:** Fernet `enc:` envelope, primary+previous key rotation, fail-closed missing-key, plaintext-at-rest refused |
| 2 | TOTP lifecycle | Read `apps/core/services/mfa_service.py` (440 lines) in full | **Verified:** opt-in enroll→confirm→login-gate→deactivate; device lockout 5/15 min; anti-replay counter; ±1-step window; 8 single-use recovery codes (sha256); password re-auth on deactivate; `mfa_required` after password verdict |
| 3 | Step-up gates | Read `require_step_up` + grep of call sites | **Verified:** 300 s window; scopes `payments`, `filing`, `exports`, `role_grants`; factor-less actors pass silently (documented opt-in contract) |
| 4 | WebAuthn/passkeys | Read `apps/core/services/webauthn_service.py` head + models | **Verified:** 120 s single-use challenges, `none`-attestation via maintained library, `sign_count` clone refusal, password re-auth on removal, `webauthn_required` login gate |
| 5 | Login hardening | Read `auth_service.login_user` + `views/auth.py` ratelimits | **Verified:** account lockout 5/15 min (atomic `F()` increment), breach forced-reset gate before MFA gate, per-IP + per-user ratelimits on login/register/refresh/reset/MFA/WebAuthn |
| 6 | Token lifecycle | Read `generate_tokens`/`refresh_access_token` + settings | **Verified:** access 15 min, refresh 7 d, rotation + blacklist, HttpOnly cookie + in-memory access token (frontend `api-client.ts`), zero-JWT-in-storage mandate |
| 7 | GST rate & history | Read `calculation_service.py`, `tax_code_service.py` | **Verified:** 9% default; band history 7%→2022-12-31, 8%→2023-12-31, 9%→2024-01-01; SQL-seeded system catalogue is single source (P123 parity gate) |
| 8 | F5 compute/filing | Read `return_service.py` (~860 lines, majority) + `views.py` filing path | **Verified:** row-locked recompute/file, filed-record immutability, 17-field override allow-list, NaN/Infinity guard, computed-vs-filed delta trail, REVIEWED gates for overrides + fallback-riding returns, step-up `filing` gate under lock |
| 9 | Period lock | Read `period_lock.py` + trigger docstring | **Verified:** derived app guard + `core.enforce_gst_period_lock()` DB trigger backstop; override requires GUC pair + ticket + per-row evidence emission |
| 10 | F7/F8 vehicles | Read `request_f7` + F8 flow | **Verified:** $3,000/5%-of-Box-4 concession thresholds, 14-day F7 window, idempotent F7, F8 on deregistration |
| 11 | RLS/tenant isolation | Read `common/middleware/tenant_context.py`, `audit_context.py` | **Verified:** `SET LOCAL` executed inside the request atomic (C-03 fix present); P144 read-only transactions for GET/HEAD/OPTIONS; role timeouts 30 s/60 s |
| 12 | Password policy | Read `config/settings/base.py` validators | **Verified:** 12-char minimum, similarity/common/numeric validators, NIST breach-corpus validator at register + change |
| 13 | Frontend MFA/GST | Read `mfa-card.tsx` head, `gst-engine.ts` head, file inventory | **Verified:** TOTP enroll/QR/confirm/recovery UI, passkey card, login MFA step test, client GST engine labelled preview-only with 9/109 fraction |
| 14 | Secret sweep | Grep settings + `.env.example` | **Verified:** `SECRET_KEY = config("SECRET_KEY")` (env-driven); example file holds placeholders only; no hardcoded production secret found in paths sampled |
| 15 | Prior-audit remediation | Cross-read Nov-21 audit criticals vs current code | **Reasoned:** C-01 (GST pipeline), C-02 (reversals), C-03 (RLS), C-04 (atomicity) all show targeted fixes with tests; runtime behaviour **Unverifiable** here |
| 16 | Live suite execution | Not run | **Unverifiable** — no PostgreSQL/Redis for the LedgerSG stack in this sandbox; reported counts (2,522/1,005/85) are **Assumed** accurate |

**Not verifiable in this pass (explicitly flagged):** end-to-end runtime behaviour, RLS enforcement under load, constraint behaviour, browser/E2E runs, Lighthouse, `npm/pip audit` CVE results, IRAS portal acceptance of computed figures, Peppol/PINT-SG validation outcomes.

---

## 2. Architecture As Built

```
Next.js 16 (App Router, React 19) ──fetch──► Django 6 / DRF
  access token in module memory only            JWT (HS256) — access 15 min / refresh 7 d
  HttpOnly refresh cookie + session_hint        rotation + blacklist on every refresh
  client GST engine = PREVIEW ONLY              authoritative GST = ComplianceEngine (server)

PostgreSQL 16 (hand-written SQL, source of truth; Django models unmanaged)
  RLS per-org policies (TenantContextMiddleware sets GUCs inside atomic) — C-03 fixed
  P144: every GET/HEAD/OPTIONS runs SET TRANSACTION READ ONLY (P134 timeouts bound it)
  GST period-lock trigger backstop (§11f) + override GUC-pair + evidence triggers (§11e/P131)
  GST §14e system tax-code seed = single source of truth (P123 parity gate)

Redis: Django cache (membership verification, positive-only) + Celery broker
  P85 invalidation trio (invalidate / invalidate_user / invalidate_org) closes the B-9 revocation window
```

**Status vocabulary (GST):** `DRAFT → COMPUTED → REVIEWED → FILED → AMENDED`, plus `F7` (correction) and `F8` (final on deregistration) return types — matches the `gst.return` CHECK constraints (Verified in service + model).

---

## 3. MFA Deep Dive

### 3.1 What exists (Verified)

| Control | Implementation | Evidence |
|---|---|---|
| TOTP enrolment | Pending device row, Fernet-sealed secret shown **once** with provisioning URI; predecessor pending revoked | `mfa_service.begin_enrollment` |
| Activation | Code verifies against sealed secret; row confirmed; **8 single-use recovery codes** minted (raw once, sha256 stored) | `confirm_enrollment` |
| Login gate | **After** password verdict (`mfa_required` never leaks password validity); recovery-code fallback tried **before** wrong-code accounting | `login_user` + `verify_login_code` |
| Anti-replay | `last_used_counter` persists the RFC-6238 timestep; spent counters refused | `_record_success` / verify paths |
| Clock skew | ±1 step (90 s window) | `_matched_counter` |
| Device lockout | **5 consecutive wrong codes → 15-min lock**, typed `mfa_locked` with minutes; success resets | P101 mirror, device-scoped |
| Deactivation | **Password re-auth required** — a stolen access token alone cannot strip the factor | `deactivate` |
| Step-up (sudo-mode) | Fresh code opens a **300 s** per-operation window; enforced for `payments`, `filing`, `exports`, `role_grants` | `step_up` / `require_step_up` |
| Passkeys | WebAuthn registration + assertion + step-up factor; **120 s single-use challenges**; `sign_count` clone detection; RP id/origin from settings; removal needs password re-auth | `webauthn_service.py` |
| Breach screening | HIBP-shaped sha1 password corpus + sha256 email corpus, mtime-cached, **fail-open**; forced reset (`password_reset_required`) on corpus-hit escalation | `breach_screening_service.py`, P141 |
| Rate limits | IP + user-scoped limits on every auth/MFA/WebAuthn seam, settings-knob driven | `views/auth.py` (8+ decorated seams) |
| Audit | `MFA_ENABLED / MFA_DISABLED / MFA_STEP_UP / MFA_PASSKEY_ADDED / MFA_PASSKEY_REMOVED / LOGIN / LOGOUT / ACCOUNT_LOCKED / BREACH_ALERT` rows; emission fail-safe (logged, never breaks flow) | service `_emit_*` helpers |
| Frontend | Settings TOTP card (QR, confirm, recovery reveal, password-gated disable), passkey card, login MFA step, e2e passkey + forced-reset journeys (P143) | `mfa-card.tsx`, `passkey-card.tsx`, `e2e/*.spec.ts` |

### 3.2 MFA assessment

The TOTP design follows the correct doctrines: **sealed-at-rest secrets with rotation, no oracle, anti-replay, scoped lockout, re-auth for destructive acts, and step-up for sensitive mutations**. The passkey leg correctly reuses the same window machinery and stamps the user-level `mfa_step_up_at` so passkey-only actors are gated too. This is the strongest subsystem in the reviewed surface. The residual issues are adoption and edge-hardening (H-01, M-01, M-03, M-06), not design flaws.

---

## 4. GST Return Deep Dive

### 4.1 What exists (Verified)

| Control | Implementation | Evidence |
|---|---|---|
| Rate & history | 9% default; effective-dated bands 7%/8%/9%; system catalogue SQL-seeded, parity-gated | `calculation_service`, `tax_code_service`, P123 test |
| Line arithmetic | Per-line GST, cent-level `ROUND_HALF_UP`, BCRS deposits exempt, credit notes net boxes, FX→SGD stamping | `calculate_line_gst`, `get_f5_box_amounts` |
| Box model | Boxes 1–15 + IGDS 16–21; Box 14 reverse-charge; Box 13 revenue (reverse-charge excluded from phantom revenue); derived identities 4/8/18/20 recomputed server-side and DB-checked | `generate_f5`, schema CHECKs |
| Partial exemption | Standard-method apportionment at return level, whole-percent rate, De Minimis (Reg 28) flag, residual pool fail-closed | P109 block |
| FX fallback disclosure | `legacy_fallback_rows` count persisted, WARN-logged, surfaced; **non-zero count forces REVIEWED before filing** | P120/P125 blocks |
| Filing state machine | `FILEABLE_STATUSES = {DRAFT, COMPUTED, REVIEWED}`; filed/amended rows immutable; concurrent-filing TOCTOU closed with `select_for_update` | `generate_f5` / `file_return` locks |
| Overrides | **17-field strict allow-list** (H-12 mass-assignment fix); derived boxes never accepted; non-finite rejected; computed-vs-filed deltas persisted to `notes` | `OVERRIDABLE_BOX_FIELDS`, P14/H-05b |
| Review gates | Filer-written figures require REVIEWED; fallback-riding returns require REVIEWED | P108, P125 |
| Period lock | Derived app guard on direct posting paths + void-path transitive coverage + **DB trigger backstop** + ticket-attributed override with per-row evidence | `period_lock.py` §11f/P121/P131 |
| Corrections | F7 request (concession $3,000 net / 5% Box 4; 14-day due; idempotent; revised figures operator-supplied, fail-closed); F8 final on deregistration; amendment reason mandatory | `request_f7`, F8 flow |
| Authorisation | Filing/review/amend surfaces require `IsAuthenticated + IsOrgMember + CanFileGST`; step-up `filing` gate under the row lock | `views.py` permission classes |
| Cache hygiene | Dashboard cache invalidated on filing (failure logged, never fails the filing) | `file_return` tail |
| Prescribed periods | Quarterly anchor offset per IRAS-assigned accounting period; due date = last day of month following period end | P111 block |

### 4.2 GST assessment

The F5 pipeline is **complete, guarded, and auditable**: the immutability, locking, allow-list, review-gate, and period-lock-backstop combination is exactly what a statutory filing record requires. Partial-exemption, IGDS gating, and FX-fallback disclosure show genuine IRAS-domain care. The residual issues are integration and completeness (H-02, M-02, M-04, M-05, M-07), not arithmetic flaws.

---

## 5. Findings Register

### 🟠 High

**H-01 — MFA is opt-in only; privileged actors can file GST and move money single-factor**
- Location: `mfa_service.require_step_up` (the factor-less early return) · `login_user` TOTP/passkey branches
- Evidence: *"a factor-less actor passes silently (the opt-in zero-regression contract — MFA is never forced on)"*; the `filing` and `payments` gates only bind actors who already enrolled.
- Impact: account-takeover of an Owner/GST-filer (phished password, no second factor) yields fraudulent filing and payments with no further challenge. For a financial system this is the single largest residual authentication risk.
- Recommended fix: role-scoped MFA enforcement — require a confirmed second factor (TOTP or passkey) for roles carrying `can_file_gst` / `can_manage_users` / payment approval; grandfather existing privileged users with a 14-day enrolment window and a typed `mfa_enrolment_required` refusal. Keep step-up as-is.
- Confidence: **Verified** (code) · impact **Reasoned**.

**H-02 — No IRAS myTax submission integration; filing is record-then-transcribe**
- Location: `return_service.file_return` (`filing_reference` / `iras_confirmation` operator-entered) · `API_CLI_Usage_Guide.md` (no myTax seam)
- Evidence: the "filed" record captures an operator-supplied confirmation string; no API client, response receipt, or submission correlation ID exists anywhere in `apps/gst`.
- Impact: transcription errors between LedgerSG and myTax; no cryptographic proof of what was submitted; disputes resolve to screenshots, not receipts. The statutory record is self-asserted.
- Recommended fix (phased): (1) short-term — structured filing declaration (JSONB: boxes filed, filer, timestamp, myTax confirmation, hash of the computed snapshot) replacing free-text notes (also closes M-02); (2) medium-term — evaluate IRAS myTax API/data-exchange options and record the decision in an ADR; (3) until then, add a filing checklist UI (transcribe → confirm → attach myTax receipt).
- Confidence: **Verified** (no submission seam found) · IRAS API availability **Assumed** (requires product-side confirmation).

**H-03 — DNC Registry check is an operator manual duty, not an enforced control**
- Location: `pdpa_service.py` (`marketing_clearance` docstring: *"The Singapore DNC Registry check itself is the operator's statutory duty"*, `docs/PDPA_RETENTION_MATRIX.md`)
- Evidence: the code clears marketing only on internal consent + contact flags; the statutory DNC check is documented as out-of-system.
- Impact: a single skipped manual check exposes the organisation to unsolicited-marketing liability under PDPA s.43. Honest documentation, but not a control.
- Recommended fix: integrate a DNC-check evidence field (checked-at, source, ticket) that `marketing_clearance` requires before clearing; alternatively gate bulk-send behind an explicit DNC attestation step with audit row. At minimum, add an operator runbook + periodic attestation reminder.
- Confidence: **Verified**.

### 🟡 Medium

**M-01 — Recovery codes carry ~40 bits of entropy each (`secrets.token_hex(5)`)**
- Location: `mfa_service.confirm_enrollment` (`raw = secrets.token_hex(5)`)
- Evidence: 10 hex chars = 40 bits per code. Mitigations exist (single-use, sha256-at-rest, device lockout, login rate limits), so exploitation requires an online guessing campaign that the lockout budget (5/15 min) makes infeasible — but the margin is thinner than it should be.
- Fix: mint 128-bit codes (`secrets.token_hex(16)`, grouped for readability, e.g. `xxxx-xxxx-...`); keep hashing and single-use semantics. Migration: honour existing codes, issue new-format codes on next enrolment.
- Confidence: **Verified** · exploitability **Reasoned**. Severity: Medium.

**M-02 — Override and amendment evidence lives in free-text `notes`**
- Location: `file_return` (override trail string), `amend_return` (timestamped string append)
- Evidence: deltas and reasons are formatted strings appended to `notes`; no structured query surface (e.g. "all filings with Box 6 overrides > $X").
- Fix: add a JSONB evidence column (or adjacent table) capturing `{box, computed, filed, reason, filer, at}`; retain the human-readable notes line for display. (Requires a versioned schema change — register it in the schema ladder deliberately.)
- Confidence: **Verified**. Severity: Medium (auditability, becomes High under external-audit scrutiny).

**M-03 — Invite-claim binds token + authenticated email, but registration itself lacks email verification**
- Location: `email_invitation_service.claim` (PAD P89 note: *"no email verification exists on registration"*) + `verify_email_*` endpoints exist but are not gating
- Evidence: the claim correctly requires both the token and an email match — good — but if the underlying account email was never verified, the binding rests on an unverified identifier.
- Fix: gate invitation claim (and GST-filing role grants) on `email_verified_at`; keep the token+email dual requirement.
- Confidence: **Reasoned** (claim logic read via PAD + service references; full claim function not re-read line-by-line in this pass).

**M-04 — F7 revised figures are entirely operator-supplied (fail-closed by design)**
- Location: `request_f7` (*"the platform refuses to invent them"*)
- Evidence: deliberate and documented — the platform will not fabricate disclosure figures. Residual risk is operator transcription error in a correction vehicle, the worst place for one.
- Fix: add an F7 assistance view (pre-fill *proposed* revised figures from the subledger as explicitly-labelled drafts the operator must confirm box-by-box, with the same delta-trail as M-02); keep refusal-to-invent as the default.
- Confidence: **Verified** (design intent) · Severity: Medium.

**M-05 — Frontend GST preview ↔ server computation parity rests on discipline, not a gate**
- Location: `apps/web/src/lib/gst-engine.ts` (preview-only) vs `calculation_service.py`
- Evidence: the file header correctly disclaims authority; P128 work aligned the persisted 2-dp figures. No automated parity fixture was found in the sampled paths.
- Fix: add a parity test batch (fixed invoice fixtures → assert preview output equals server recompute) and run it in CI; pin the GST fraction/rounding constants in a shared contract test.
- Confidence: **Reasoned**. Severity: Medium.

**M-06 — Breach-corpus screening fails open silently when the corpus file is absent**
- Location: `breach_screening_service._read_corpus` (missing/unset → empty set, screening off) + `is_breached_password`
- Evidence: the availability doctrine is deliberate and reasonable (never block login on infra failure), but absence is only a log line — production could run for months with screening off and nobody paged.
- Fix: emit a startup check + Prometheus/health-gauge (`breach_corpus_loaded{purpose}`) and fail the production boot gate (or page) when the corpus knobs are empty; keep fail-open at request time.
- Confidence: **Verified**. Severity: Medium (becomes High if credentials-stuffing is in the threat model — it should be).

**M-07 — No automated GST-registration turnover monitor ($1M threshold)**
- Location: searched `apps/gst`, `organisation.py` — `gst_registered` is a boolean + reg number; no rolling-turnover computation found
- Evidence: absence of a monitor in sampled paths (full-text search for `threshold|turnover|1_000_000` in GST surfaces returned only the F7 concession thresholds).
- Impact: a growing SMB can cross the IRAS registration liability unknowingly; the platform misses the highest-value compliance automation for its target segment.
- Fix: rolling 12-month taxable-turnover monitor per org with notify-at-80% and alert-at-100% (+ audit row); retrospective + prospective views per IRAS rules.
- Confidence: **Reasoned** (absence-of-evidence; flag for maintainer confirmation). Severity: Medium.

### 🟢 Low

**L-01 — Step-up TTL (300 s) and challenge TTL (120 s) are hardcoded constants.** Documented as domain rules (P100 doctrine), not knobs — acceptable. Recommend a one-line comment pointing at the ADR if the values are ever challenged. Confidence: **Verified**.

**L-02 — TOTP ±1-step window is standard but undocumented in user-facing copy.** The login help text should state that codes remain valid ~90 s to reduce support load. Confidence: **Verified**.

**L-03 — Audit emission swallows all exceptions (logged).** Correct availability posture; recommend a dropped-audit counter metric so a failing audit sink is observable. Confidence: **Verified**.

**L-04 — Passkey RP defaults are localhost in dev/test.** Documented; production sets its own knobs via DEPLOYMENT runbook. Recommend asserting non-localhost RP id/origin in the production boot gate (extend E098-style checks). Confidence: **Reasoned**.

**L-05 — `seal()` is idempotent on already-sealed input.** Convenient, but silent double-seal acceptance can mask caller bugs; consider a debug-level log on re-seal. Confidence: **Verified**. Severity: Low.

### ⚪ Informational

**I-01 — Reported test corpus (2,522 backend · 1,005 vitest · 85 e2e) was not executed in this sandbox.** The P84 anti-drift gate (`test_no_status_corpus_drift_p84.py` + `status_manifest.json`) is a genuinely good idea and should be kept. Treat counts as **Assumed**.
**I-02 — Docs corpus is very large (277+ Markdown files excluding `skills/`).** Discoverability risk: auditors and new engineers cannot tell current doctrine from superseded sprints. Recommend a docs-index with status (current/superseded) and archiving pre-P100 sprint notes.
**I-03 — Prior-audit criticals C-01…C-04 (Nov-21 audit) show targeted fixes with regression tests** (phantom-attribute assignment, reversal placeholders, RLS `SET LOCAL` placement, TOCTOU locks). Runtime re-verification against a live DB is still owed before a release claim. Confidence: **Reasoned**.
**I-04 — Late-filing penalties/interest are not computed.** Out of scope for the engine (IRAS assesses them), but a due-date reminder + late-flag on the returns dashboard would be cheap and high-value.
**I-05 — Customer-accounting and OVR reverse-transaction coverage beyond Box 14 was not sampled.** Recommend a focused follow-up pass over `calculation_service.get_f5_box_amounts` box-routing branches with fixture-backed expectations.

---

## 6. Regulatory Compliance Matrices

### 6.1 IRAS GST compliance

| Requirement (IRAS) | LedgerSG posture | Disposition |
|---|---|---|
| 9% GST from 1 Jan 2024; historical 7%/8% bands | Effective-dated bands; SQL-seeded catalogue; parity gate | ✅ Compliant (Verified) |
| F5 boxes 1–15 + IGDS 16–21; derived identities | Server-recomputed + DB CHECKs; IGDS gated on approval | ✅ Compliant (Verified) |
| Tax-point (earlier of invoice/payment) aggregation | `COALESCE(tax_point_date, document_date)` | ✅ Compliant (Reasoned — SQL read at summary level) |
| Cent-level rounding (ROUND_HALF_UP) | Quantum fix P13/B-2; 2-dp persistence | ✅ Compliant (Verified) |
| Reverse charge (Box 14) | `is_reverse_charge` routing; Box 13 excludes phantom revenue | ✅ Compliant (Verified) |
| Partial exemption + De Minimis (Reg 28) | Apportionment + flag, residual fail-closed | ✅ Compliant (Reasoned) |
| Zero-rating / exemption / BCRS | ZR/ES/OS codes; BCRS per-line exemption + UI toggle (P86) | ✅ Compliant (Verified) |
| Bad-debt relief / pre-registration input tax (Boxes 11/12) | Override fields + F7 vehicle exist; auto-computation coverage not sampled | ⚠️ Partial — follow-up (Reasoned) |
| Filed-period immutability; corrections via F7 / voluntary disclosure | Immutable FILED/AMENDED + period lock + trigger + F7 + amendment reasons | ✅ Compliant (Verified) |
| F7 concession ($3,000 net / 5% Box 4; 14-day) | Encoded in `request_f7` | ✅ Compliant (Verified) |
| F8 final return on deregistration | Implemented on `gst_dereg_date` | ✅ Compliant (Verified) |
| Filing deadline (1 month after period end) | Due-date arithmetic + REVIEWED/filed states; reminders not found | ⚠️ Partial — add reminders (Verified) |
| Submission to IRAS myTax | **No integration; manual transcription** | ❌ Gap — H-02 |
| Registration liability monitoring ($1M turnover) | **Not found** | ❌ Gap — M-07 |
| 5-year record keeping | Audit trail + immutable returns; retention enforcement not sampled | ⚠️ Partial — follow-up |
| Reg-11 tax-invoice labelling | Not sampled in this pass (flagged in Nov-21 audit) | ⚠️ Follow-up required |

### 6.2 PDPA compliance

| Obligation | Posture | Disposition |
|---|---|---|
| Consent lifecycle (marketing) | grant/withdraw/list; one-live-consent; audit rows | ✅ (Verified) |
| DNC Registry check | **Operator manual duty** | ❌ Gap — H-03 |
| Retention limitation + erasure | Retention-floor-aware erasure; PII redaction contract; `DATA_ERASE` audit | ✅ (Verified) |
| Access/correction requests | Export (gated, ratelimited, POST-only); correction path via profile/member APIs | ✅ (Reasoned) |
| Breach notification readiness | `pdpa_breach_log` model + breach screening + forced reset | ✅ (Reasoned) |
| Auditability | Immutable audit trail with actor identity (C-03 fix) | ✅ (Verified) |

### 6.3 OWASP 2025 spot-check (MFA/GST-adjacent)

| Category | Observation | Disposition |
|---|---|---|
| A01 Broken access control | Org membership + role perms + `CanFileGST` + RLS + read-only GET doctrine | ✅ Strong |
| A02 Cryptographic failures | Fernet envelopes (MFA + AP secrets), rotation windows, in-memory JWT | ✅ Strong |
| A03 Injection | ORM + parameterized `SET LOCAL`; NaN/override guards; no concatenation found in sampled paths | ✅ (Reasoned) |
| A04 Insecure design | Step-up, review gates, immutability, fail-closed F7 | ✅ Strong |
| A05 Misconfiguration | CSP/HSTS enforced in prod; dev relaxed + documented; prod boot gates E097/E098 | ✅ (Reasoned) |
| A06 Vulnerable components | Pinned Python deps; Docker unpinned-installs flagged in Nov-21 audit (H-13) — re-check owed | ⚠️ Follow-up |
| A07 Auth failures | Lockouts, rotation, blacklist, breach screening; **MFA opt-in** | ⚠️ See H-01 |
| A08 Data/software integrity | No myTax receipt chain | ⚠️ See H-02 |
| A09 Logging/monitoring | Audit trail + WARN on fallback; missing corpus/override metrics | ⚠️ See M-06/L-03 |
| A10 SSRF / misc | AP URL allowlist referenced in `.env.example`; not sampled | ⚠️ Follow-up |

---

## 7. Prior-Audit Remediation Verification (Nov-21 C-01…C-04)

| ID | Nov-21 critical | Current state (this pass) |
|---|---|---|
| C-01 | GST F5 pipeline non-functional (phantom attributes, missing tables) | **Remediated (Reasoned):** explicit real-column assignment (C-01d comment), serializer contracts, parity tests; no phantom writes found in sampled code |
| C-02 | Voids don't reverse the GL (`pass` placeholder) | **Remediated (Reasoned):** reversal paths referenced across journal/payment services with regression tests; full re-read owed at release |
| C-03 | RLS `SET LOCAL` outside request transaction | **Remediated (Verified):** middleware executes GUCs inside the atomic; C-03 comments present in both middleware modules |
| C-04 | `wrap_response` 500-inside-atomic commits partial writes | **Remediated (Reasoned):** savepoint discipline (P19/BE-M4) and row-locked mutations throughout GST; spot-check error paths at release |

---

## 8. Recommendations Roadmap

**Before pilot (High):** role-scoped MFA enforcement (H-01) · structured filing declaration + myTax receipt checklist (H-02 phase 1) · DNC evidence gate or attestation flow (H-03).
**Next sprint (Medium):** 128-bit recovery codes (M-01) · JSONB evidence trail (M-02) · verified-email gating for claims/grants (M-03) · F7 assisted-draft view (M-04) · GST parity CI gate (M-05) · corpus health metric + prod boot assertion (M-06) · turnover monitor (M-07).
**Release hardening:** live-DB re-verification of C-01…C-04 fixes · `pip/npm audit` in CI (H-13 re-check) · Reg-11 invoice labelling pass · 5-year retention enforcement review · docs-index + archive superseded sprint notes · filing reminders + late flags.

---

## 9. Appendices

### A. Key files reviewed (exact paths)

`apps/backend/common/mfa_crypto.py` · `apps/backend/apps/core/services/mfa_service.py` · `apps/backend/apps/core/services/webauthn_service.py` · `apps/backend/apps/core/services/auth_service.py` · `apps/backend/apps/core/services/breach_screening_service.py` · `apps/backend/apps/core/services/pdpa_service.py` (head) · `apps/backend/apps/core/views/auth.py` (login/MFA seams) · `apps/backend/apps/core/models/{totp_device,webauthn,gst_return,organisation}.py` · `apps/backend/apps/gst/services/{calculation_service,return_service,tax_code_service,period_lock}.py` · `apps/backend/apps/gst/views.py` (filing/review seams) · `apps/backend/common/middleware/{tenant_context,audit_context}.py` · `apps/backend/config/settings/{base,production,development}.py` (security excerpts) · `apps/web/src/lib/{api-client,gst-engine}.ts` · `apps/web/src/app/(dashboard)/settings/components/{mfa-card,passkey-card}.tsx` · `Project_Architecture_Document.md` · `docs/DEPLOYMENT.md` (head) · `API_CLI_Usage_Guide.md` (structure) · `skills/skills-catalog.md` + `skills/code-review-and-audit/SKILL.md` + `skills/security-and-hardening/SKILL.md` + `skills/vulnerability-scanner/SKILL.md` · `LedgerSG_Code_Review_Audit_Report_2026-11-21.md` (prior audit baseline).

### B. What was not done (deferred debt of this audit)

No live test execution; no DB-backed reproduction; no browser/E2E runs; no dependency CVE scan; no Peppol/PINT-SG validation sampling; no Reg-11 invoice-template inspection; no load/RLS adversarial testing. Each is a concrete follow-up with a named owner needed before a production-release claim.

### C. Audit discipline statement

Findings are ordered by severity, not file order. No finding was invented for thoroughness — the Critical count of zero is stated plainly. Claims carry confidence labels per §1.2. Anything unverified is flagged with what would verify it. (Verification-and-review-protocol Iron Law observed: no "works/passes/secure" claim without executed evidence.)

---

*End of report. Generated 2026-12-09. Queries: contact the LedgerSG maintainers via the repository.*
