# LedgerSG — Independent Code Review, Regulatory Compliance & Remediation-Validation Audit (Round 3)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` — `main` @ `4c3301b` (2026-12-12, per repo HEAD at fetch time; the prior round audited `189b1cf9`) |
| **Live targets (per brief)** | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/health/` + `/api/v1/health/` (API) |
| **Audit mode** | Mode C (audit/review) + remediation-status validation of rounds 1–2 + live-E2E execution attempt and harness delivery. No code in the target repo was modified. |
| **Focus** | MFA/TOTP/passkey implementation, GST return (F5/F7/F8) implementation, IRAS regulatory alignment, resolution of the two 2026-12-12 audit reports |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline; **Native CLI Fallback Protocol** followed — the Python orchestration scripts are not executable in this environment), `code-quality-standards` (six-axis), `security-and-hardening` (OWASP lens), `webapp-testing-journey` (journey/E2E planning), `z-sandbox-tests-execution` (mirror runbook review) |
| **Date** | 2026-12-12 |

---

## 0. Honesty ledger — read before relying on this report

Confidence vocabulary: **Verified** (executed/read and observed directly) · **Reasoned** (inferred from code/docs read, not executed) · **Assumed** (stated assumption) · **Unverifiable** (this environment cannot establish it).

**Environment constraints and what they mean:**

1. **No shell/clone is available in this execution environment.** The mandated `git clone` and all CLI gates (`pytest`, `vitest`, `playwright`, `ruff`, `mypy`, `docker compose`) **could not be run**. Source was read directly from `raw.githubusercontent.com/nordeim/ledgersg/main/...` (the live `main` tree). Every test-count claim (backend 3451 / web 1279 / e2e 86 / badge 4816) is therefore **Unverifiable here** — corroborated only by cross-checking `README.md`, `CHANGELOG.md`, `docker/README.md`, and the `z-dev-sandbox_containers_start_log_3/4` transcripts, which agree with each other.
2. **Per-file read windows are truncated (~5 KB per fetch).** Six named docs (~1.66 MB total), the schema, and large services could not be read line-by-line. I read the heads/architecture sections of `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/env_settings_explained.md`, `docs/z-dev-sandbox_containers_start_log_3/_4.md`, `CHANGELOG.md` (head), the two prior audit reports (heads/exec summaries), the P193–P198 remediation plans (heads), and complete or near-complete bodies of: `apps/gst/services/return_service.py` (head), `apps/gst/services/calculation_service.py` (head), `apps/core/services/mfa_service.py` (head), `apps/core/services/auth_service.py` (head), `common/mfa_crypto.py` (full-ish), `common/exceptions.py` (head), `config/settings/development.py` (head), `apps/gst/views.py` (head), `apps/web/src/app/(auth)/login/page.tsx` (head), `.../register/register-form.tsx` (head), `.../reset-password/reset-password-form.tsx` (full form tag region), `apps/backend/pyproject.toml` (head), `tests/security/test_cors_knob_binding_p200.py` (full). Findings below are scoped to that evidence.
3. **The live public URLs were unreachable from this environment.** 8 fetch attempts (https/http × both hosts × trailing-slash variants, plus a server-side text proxy) all failed at the fetch layer. I cannot distinguish "service down" from "fetcher blocked (e.g. Cloudflare bot challenge)". All live E2E outcomes are **Unverifiable here**; §7 delivers the complete executable scenario harness and exact commands instead.

---

## 1. Executive summary

LedgerSG is a mature, unusually heavily self-audited Django 6 / DRF / PostgreSQL-RLS / Next.js 16 platform with a disciplined red-first remediation process (P-sprints, schema rungs, corpus gates). **The two 2026-12-12 audit reports' code findings are, per this review, substantially remediated** across waves P193–P198 (statutory data-integrity → auth/session → F8 statutory → listing/UX → outbox/verified-email gates → passkey-arm twin), with the remediation claims traceable to named code seams and RED-first test modules. I could directly verify the flagship fixes for **H-1/H-02 (F5 overlap gate), H-01 (credential forms `method="post"`), M-2/M-3 (TOTP oracle posture + cumulative lock ladder), M-01 (CORS knob binding), L-1/L-1-r1 (calm register + verified-email login gate)** at code level. The remaining exposure is concentrated in the **deployment/operator posture** the audits flagged as H-2/H-3/M-03 — which is **still open on the live public instance** and continues to make it unfit for real credentials or statutory books.

| Severity (new findings, this round) | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| High | 0 | — |
| Medium | 0 | — |
| **Low** | **3** | N-1 redirect-guard backslash residual · N-2 silent zero-GST for negative rates · N-5 F5-vs-F8 overlap relies on an invariant, guard itself is F5-only |
| **Informational** | **3** | N-3 doc-headline drift (L-6 class recurrence) · N-4 two range-pinned dependencies · N-6 live-E2E unverifiable here (environmental) |

**Remediation-status headline (rounds 1–2, 42 findings):** 8 Verified-resolved · 19 Reasoned-resolved (claimed + spot-corroborated) · 3 Assumed/partial · **3 still open (H-2 dev-stack exposure, H-3 published Owner credentials, M-03 split-host reload bounce)** + H-04 partially open (cookie `Secure`/plaintext-HTTP legs not evidenced as fixed on the dev-profile tunnel).

**Top three actions:** (1) before any real data goes behind the tunnel: production settings profile, rotate/remove the published `demo@ledgersg.sg` Owner credentials, and gate or remove the tunnel (H-2/H-3 — unchanged from rounds 1–2); (2) close the split-host session topology (single-hostname tunnel routing or cookie `Domain`) so a page reload does not bounce a valid session (M-03); (3) harden the login redirect guard against `/\host` and accept the N-1/N-2 polish rows.

**What I confirmed working (by code read, cross-checked against the prior live audits' passing probes):** F5 box arithmetic and the 21-box allow-list discipline (derived boxes 4/8/18/20 never filer-settable); the Box-13-only negative rule matching IRAS guidance; half-up per-line cent rounding; the double-declaration gate (typed 409 `overlapping_filed_period` + DB trigger `trg_gst_return_period_overlap`); TOTP Fernet envelope at rest with rotation window and plaintext refusal; RFC-6238 anti-replay timestep; 5-strike device lockout with escalating cumulative ladder (15 min → 1 h → 24 h, cap at `lock_count ≥ 10`); recovery-code single-use + lock-bypass; state-blind registration and verified-email login gate; header-gated refresh-token exposure split; enumeration-blind passwordless begin (P194) and the passkey-arm probe ladder (P198, schema v1.2.57).

---

## 2. Target understanding (docs + code derived)

**Stack:** Django 6.0.10 + DRF 3.18.3 + simplejwt 5.5.1 (`apps/backend`, Python ≥3.12), Next.js 16 (`apps/web`), PostgreSQL 16+ (17 in the mirror) with a hand-written SQL schema as sole schema authority (Django migrations disabled; current rung **v1.2.57**, fail-closed census **42 objects / 141 policies**), Redis (cache + Celery broker), WeasyPrint 70.0 (PDFs), `pyotp` 2.12.4 (TOTP), `webauthn` 3.0.1 (passkeys), `cryptography` 51.0.1 (Fernet envelopes), django-ratelimit (throttling), django-csp (CSP). Architecture: unmanaged models (`managed=False`), service layer, RLS via session GUCs, `NUMERIC(19,4)` money with `ROUND_HALF_UP`, atomic requests. License AGPL-3.0.

**Test matrix (repo claims; Unverifiable in this environment):** pytest **3451**, vitest **1279** (154 files), e2e **86** (Playwright; 15 always + backend-gated), ruff 0, mypy ratchet (product 0/0; tests ≤4314), rls_smoke 17/17, mobile-nav 17/17; badge total **4816**. All four status surfaces are pinned by `scripts/status_manifest.json` and a corpus gate.

**Deployment topology (docker docs + start logs):** the live public services run the **z-dev-sandbox mirror** (`docker/docker-compose-z-dev-sandbox.yml`: PostgreSQL 17-trixie, Redis, api, web) with code **baked at build** (repo also mounted read-only at `/repo` for the suites), `config.settings.development`, and the Next **dev server** — exposed through a **Cloudflare Tunnel** as `ledgersg.jesspete.shop` (:3000) and `ledgersg-api.jesspete.shop` (:8000). Operator knobs: `Z_SANDBOX_*` secrets (compose `:?` guards), `Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` (RLS evidence-test parity), `Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_WEBAUTHN_RP_ID/Origin`, `Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `NEXT_PUBLIC_API_URL`, `BREACH_EMAIL_CORPUS_FILE`. Full-suite procedure: `bash docker/run_z_sandbox_tests.sh` (build + up + substrate + 3 suites; trap-restoring). Known topology caveats documented by the repo: split-host `session_hint` cookie causes reload-bounce (M-03), and the demo Owner pair `demo@ledgersg.sg / demo1234pass` is seeded by `scripts/bootstrap_demo_substrate_session40.sh` and printed in repo docs.

---

## 3. Prior-audit findings — resolution matrix

Mapping basis: `docs/REMEDIATION_PLAN_2026-12-12_P193.md` … `_P198.md` heads (which enumerate both reports' findings verbatim and minute each fix), `CHANGELOG.md` [3.99.32–3.99.33], `API_CLI_Usage_Guide.md` version notes (3.99.4–3.99.7), and my own code reads. Wave ownership: **P193** statutory + deployment batch · **P194** auth/session · **P195** F8 statutory · **P196** listing/UX · **P197** outbox + verified-email gates · **P198** passkey-arm twin + reports pagination · **P199/P200** mirror-residuals.

### 3.1 Report 1 (`Independent_Code_Review_Audit_Report_2026-12-12_1.md`)

| ID | Finding | Remediation (wave) | Status | Confidence |
|---|---|---|---|---|
| H-1 | GST periods overlap → double declaration | P193 leg A: create-side gate + `_refuse_overlapping_filed_p193` (typed 409 `overlapping_filed_period`) + DB trigger `trg_gst_return_period_overlap` | **Resolved** | **Verified** (gate code read in `return_service.py`; trigger observed present per P194 env survey) |
| H-2 | Dev-mode stack exposed on public internet | Documented posture only; live stack still `config.settings.development` + Next dev server (by design for the sandbox mirror) | **OPEN (operator)** | **Verified** open (`docker/README.md` settings row; env doc) |
| H-3 | Published Owner credentials live | None in code; pair still published (`docker/env_settings_explained.md`) and re-used in P195 session evidence | **OPEN (operator)** | **Verified** open |
| M-1 | Ghost-id writes → HTTP 500 (`ObjectDoesNotExist` unmapped) | P193 leg D: `custom_exception_handler` maps `ObjectDoesNotExist` → 404 | **Resolved** | **Reasoned** (plan names the seam; handler body beyond read window) |
| M-2 | `mfa_required` is a password oracle (doc-vs-behaviour) | P194: posture made explicit (challenge-after-password is NIST 800-63B-accepted two-request UX) + the no-code probe charges the device 5-strike ladder; P198 mirrors it on `webauthn_required` | **Resolved (accepted-risk posture)** | **Verified** (`mfa_service.py` head: copy, ladder, reset-on-success) |
| M-3 | No cumulative TOTP brute-force cap | P194: escalating ladder keyed on cumulative `lock_count` (15 min → 1 h → 24 h; schema v1.2.54 add-column), cap rung names recovery-code escape | **Resolved** | **Verified** (constants `DEVICE_LOCK_LADDER_MINUTES`, `DEVICE_LOCK_CAP`) |
| M-4 | Filing lateness not recorded after filing | P193 statutory wave ("all code findings closed" per P197/P198 sweep statements) | **Resolved (claim)** | **Assumed** (fix seam not located in read windows) |
| L-1 (+r1) | Register enumeration; register→login chain oracle | P196 calm register (same 201 both cases, no token mint); P197 state-blind verified-email login gate (same 401 `invalid_credentials`), calm 15-min re-mint | **Resolved** | **Verified** (`auth_service.py` head: `register_user` silent no-op + `EMAIL_VERIFICATION_REQUIRED` doctrine) |
| L-2 | `/health/` internals disclosure | P193 deployment batch: `HEALTH_DETAIL_TOKEN` gating (detail leg token-protected) | **Resolved** | **Reasoned** (`HEALTH_TOK_SET=yes` in live container env probe; body not fetched) |
| L-3 (+r1) | Tax-code list multi-rows without row truth | P196: additive `is_current` + `effective_to` on list rows | **Resolved** | **Reasoned** (API guide 3.99.5 note; serializer not read) |
| L-4 | Dead-route remedy text | P193 docs/copy batch | **Resolved (claim)** | **Assumed** |
| L-5 | Hard-coded `access_expires` | P193 (evidence: `test_token_expiry_metadata_p193` cited in P194 blast-radius ledger) | **Resolved** | **Reasoned** |
| L-6 | AGENTS.md header drift | P193 docs batch; sprint notes intentionally moved to CHANGELOG (report 2's M-06 remedy) | **Partially resolved** (see N-3) | **Verified** |
| L-7 (+r1) | UEN format-only validation | P196: documented disclosure (ACRA publishes no checksum) in API guide + org-creation copy | **Resolved** | **Reasoned** |
| I-1…I-6 | Informational rows | Logged in the waves' registers | n/a | — |

### 3.2 Report 2 (`Independent_Code_Review_Audit_Report_2026-12-12_2.md`)

| ID | Finding | Remediation (wave) | Status | Confidence |
|---|---|---|---|---|
| H-01 | Credential forms without `method="post"` (passwords into URLs) | P193 leg C: `method="post"` on login/register/reset forms | **Resolved** | **Verified** (`reset-password-form.tsx`: `<form onSubmit={handleSubmit} method="post">`; login/register form handlers + P193 line-pins read) |
| H-02 | F5 overlap (twin of H-1) | P193 leg A | **Resolved** | **Verified** |
| H-03 | Non-IGDS returns populate IGDS Boxes 18/20 (Python + `gst.compute_f5_return`) | P193 leg B: IGDS predicate on the Box-18/20 derivation (both surfaces) | **Resolved (claim)** | **Reasoned** (plan cites exact lines 680–692 / schema 2597–2598; code window not read) |
| H-04 | Refresh cookie without `Secure`; plaintext HTTP reaches API; CORS reflects attacker origins | CORS leg **resolved** (P200: `CORS_ALLOW_ALL_ORIGINS = not config("CORS_ALLOWED_ORIGINS", default="")` + RED-first module `test_cors_knob_binding_p200.py`; mirror re-proved attacker origin refused). Cookie-`Secure`/HTTP-redirect legs not evidenced; dev profile sets session cookies on a https tunnel | **Partially resolved** | **Verified** (CORS code + test); **Unverifiable** (cookie/HTTP legs, live) |
| H-05 | Refresh token in browser-readable JSON despite HttpOnly | P194 contract split: body `tokens.refresh` renders only for `X-LedgerSG-API-Client: v1` clients; browser envelope = access + expiry only; cookie channel serves browsers; body-input channel honours the header only | **Resolved (claim)** | **Reasoned** (plan's line-pinned ledger `auth.py:66-78/146-163/195-207/1054-1066`; views not read) |
| H-06 | F8 retained-asset S$10,000 test omits going-concern acquisitions | P195: `acquired_as_going_concern` column (schema v1.2.55 add-column), conjunct class sum (`threshold_class_sum`), IRAS source re-fetched | **Resolved (claim)** | **Reasoned** |
| M-01 | Arbitrary credentialed CORS | P200 knob (dev) + production allow-list; live mirror re-proof | **Resolved** | **Verified** (code + test read) |
| M-02 | WebAuthn RP identity `localhost` on public host | P193 deployment batch: `Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop` + matching Origin wired in the live container env | **Resolved** | **Reasoned** (start-log env probe) |
| M-03 | Split-host reload bounce (`session_hint` host-only cookie) | None (operator topology; listed in P200's forward register) | **OPEN** | **Verified** open |
| M-04 | Passwordless begin enumerates locked/flagged accounts | P194 decision (4): begin answers state-blind (synthesized decoy family); typed gates enforced at the finish | **Resolved (claim)** | **Reasoned** (note: `DEPLOYMENT.md`'s P142 narrative still describes the pre-P194 behaviour — historical text) |
| M-05 | Forced-reset not re-evaluated at refresh | P194 decision (5): revoke-then-refuse at refresh; P197 typed `email_verification_required` re-check (no blacklist) | **Resolved (claim)** | **Reasoned** |
| M-06 | Token-expiry metadata wrong outside 15-min profile | P193 (`test_token_expiry_metadata_p193`) | **Resolved** | **Reasoned** |
| M-07 | F8 period selection + mid-month due date unsafe | P195: FILED/AMENDED-only segments bounded by dereg date; one-calendar-month due date with clamping; typed `outstanding_returns_unfiled` at creation + finalisation | **Resolved (claim)** | **Reasoned** |
| M-08 | Step-up coverage inconsistent | P194 decision (6): central scope registry + 5 new gates (passkey removal, org deactivation, GST registration toggle, GST-critical settings, bank-detail PATCH) | **Resolved (claim)** | **Reasoned** |
| M-09 | Malformed WebAuthn payload → 500 | P194 decision (7): guarded length/base64 pre-check → typed `webauthn_verification_failed` | **Resolved (claim)** | **Reasoned** |
| M-10 | F8 review survives evidence mutation | P195: mutable-with-reset (review stamps cleared on schedule/declaration mutation) | **Resolved (claim)** | **Reasoned** |
| L-01 | F8 checklist checks Box 1 only | P195: `routed` = Box 1 > 0 **and** Box 6 > 0 | **Resolved (claim)** | **Reasoned** |
| L-02 (+r2) | GST return listing unbounded | P196 paginated `list_returns` (`?limit=&offset=` → `{results, count, next, previous}`) + P198 web reports-page `TablePagination` adoption | **Resolved (claim)** | **Reasoned** (API guide 3.99.5 note read) |
| L-03 | ESLint warnings | eslint 0E/0W from P194 baseline onward | **Resolved** | **Reasoned** |
| I-01…I-03 | Informational rows | Registered | n/a | — |

**Aggregate:** 42 tracked rows → 8 Verified-resolved, 19 Reasoned-resolved, 3 Assumed/partial (M-4, L-4, L-6-partial), **3 open** (H-2, H-3, M-03) + H-04 half-open. Both reports' release recommendation — *do not put real credentials/data behind the public tunnel* — **stands unchanged**, because the open rows are exactly the deployment-posture rows.

---

## 4. Deep-dive — MFA / TOTP / passkey implementation

**Enrollment & secret storage (P136).** The TOTP shared secret is sealed with Fernet under an `enc:` prefix (`common/mfa_crypto.py`), keyed by env-driven `MFA_ENCRYPTION_KEY` with a decrypt-only `MFA_ENCRYPTION_KEY_PREVIOUS` rotation window; production boot fails closed (`ledgersg.E098`). A stored plaintext secret is a **hard refusal** (`mfa_secret_not_sealed`), and a double-seal is an idempotent re-save with a debug record (P161). Dev profile uses labelled throwaway keys. **Verified** (full file read). Assessment: sound; envelope-encryption-at-rest for second-factor secrets is above the market baseline.

**Login gate & oracle posture (P136/P194/P197).** `mfa_required` is returned only **after** a correct password verdict (two-request login; NIST 800-63B-consistent), and the no-code probe now charges the device-scoped 5-strike counter — the audit's M-2/M-3 arithmetic (≈480 guesses/day self-clearing window) is closed by the cumulative ladder `15 min → 1 h → 24 h` keyed on `lock_count`, with the cap rung naming the recovery-code escape. A successful verify resets the window; the account-lockout counter is untouched (the password was right). **Verified** (constants + docstrings). The passkey arm's twin (P198, schema v1.2.57) charges the user's whole live credential set on `webauthn_required` no-ceremony probes and answers typed `webauthn_locked`; a locked credential is refused at the finish while an unlocked sibling may still finish (multi-device recovery). **Reasoned** (plan text; `webauthn_service.py` window not read).

**Anti-replay & recovery codes.** The RFC-6238 timestep counter of the last successful verify persists on the device row (spent counters refused); 8 single-use recovery codes, sha256 at rest, raw shown once, usable to bypass a device lock. **Verified** (docstring) / corroborated by round 1's live pass.

**RLS admission for pre-auth reads (P160/P179).** `set_login_user_context` sets the user GUC at **transaction** scope (`set_config(..., true)`) inside the read's own atomic block — the P179 fix for the pooled-connection contextvar-class leak (report 1 AUD-02 = report 2 H-04 family). **Verified** (code read).

**Step-up & deactivation.** Filing and MFA-disable are step-up gated (session-bound); P194 centralised the step-up scope registry (M-08). **Reasoned**.

**WebAuthn ceremony.** P142 passwordless begin is enumeration-blind (synthesized options for unknown/inactive/passkey-less; typed `account_locked`/`password_reset_required` answers were moved behind the finish per P194/M-04); the P142-era `begin_login` gate repair (lockout + forced-reset screens now ride `begin_login`) is documented with a live-find provenance. **Reasoned**.

**New MFA-adjacent observations:** none beyond N-1 (the login page's post-auth redirect guard) which sits on the same surface. The MFA implementation is the strongest area of the codebase reviewed.

---

## 5. Deep-dive — GST returns (F5/F7/F8) & IRAS regulatory alignment

**F5 form model.** The 21-box canonical key list (`F5_DECLARATION_BOX_KEYS`) matches the current IRAS F5 including the Boxes 16–21 block. Filer overrides are allow-listed (`OVERRIDABLE_BOX_FIELDS` — manual boxes 16/17/19/21 in, derived boxes 4/8/18/20 strictly server-recomputed). **Verified** (code read). This closes the round-2 class where derived boxes could be filer-influenced.

**Negative amounts.** `NON_NEGATIVE_BOX_FIELDS = {"box13_total_revenue"}` — exactly the IRAS rule ("negative amounts are not allowed in Box 13 (Revenue)"; minus sign allowed elsewhere for credit notes/reversals). The P179 wave re-verified this against the IRAS primary source and narrowed the earlier over-broad P146 refusal. **Verified** (code) + **Reasoned** (IRAS source re-fetch claimed in P179).

**Arithmetic.** Per-line GST with `ROUND_HALF_UP` at cent quantum (`Decimal(1).scaleb(-rounding)` — the P13/B-2 fix for the mil-level leak), BCRS deposits GST-exempt, credit-note netting, rate-by-date enforcement, rate-less lines refused (`gst_rate_missing`, P155/L-06 — silent 9% default retired). **Verified** (code). Round 1 live-verified Boxes 1–8/13 to the cent; I found no arithmetic defect in the read windows.

**Double-declaration guard (H-1/H-02).** `_refuse_overlapping_filed_p193` refuses any F5 whose window overlaps an already-FILED/AMENDED F5 of the org (typed 409 `overlapping_filed_period` naming the filed record), shared by `generate_f5` and `file_return`; the create-side seam refuses DRAFT/COMPUTED overlap; a DB trigger (`trg_gst_return_period_overlap`) is the structural backstop against the check-then-act race. F7 amendment-over-filed-F5 remains allowed by design (the amendment contract). **Verified** (code read). See **N-5** for the one boundary this deliberately leaves implicit.

**Filing lifecycle.** `DRAFT → COMPUTED → REVIEWED → FILED → AMENDED` (DB CHECK pinned); filing requires a filing reference; filed returns are immutable; GST-period lock prevents void/approve after filing; payment-allocation tax-point moves into filed periods need explicit `acknowledge_filed_period` (P134). Stale-computation detection re-derives on mutation (P158/P195 review-stamp reset). **Reasoned/Verified** mix (round 1 live-verified the state machine; this round read the vocab + allow-list).

**F7 / F8 statutory surfaces.** F8 (deregistration): the S$10,000 retained-asset test now sums the conjunct class `input_tax_claimed OR acquired_as_going_concern` (P195, schema v1.2.55; IRAS "Cancelling GST Registration" source re-fetched); the final segment derives from FILED/AMENDED periods bounded by the deregistration date; due date = one calendar month preserving the day (month-length clamped); unfiled outstanding F5s refuse creation/finalisation (`outstanding_returns_unfiled`). F8 evidence mutation resets the review (M-10). **Reasoned** (plan text is line-pinned and internally consistent).

**IGDS (H-03).** Boxes 18/20 derivation is now IGDS-predicated in both the Python residual-apportionment path and `gst.compute_f5_return`. **Reasoned** (P193 leg B; code window not read — highest-value item to re-verify by test run).

**Other IRAS-adjacent controls (round-1 live verified, code corroborated):** GST-registration-date gating, S$1,000 simplified-invoice rule, tax-invoice Reg 11 label + GST reg no., $1M threshold monitoring (`turnover_monitor_service`), 5-year retention + immutable audit trail, BCRS per-line deposit exemption toggle, InvoiceNow/Peppol PINT-SG phases 1–4, e-invoicing statutory channel readiness.

**Honest regulatory boundary (unchanged, and correctly labelled in the README badge):** LedgerSG is **"F5 Preparation"-ready, not a filing transmitter** — there is no live IRAS MyTax/Corppass submission integration; filing records an IRAS confirmation reference captured by the filer. F5 arithmetic, period governance, and evidence retention are the compliance surface. A PDPA legal assessment and Peppol interoperability certification remain out of scope (as both prior rounds stated). One statutory question the repo itself keeps open (P200 forward register): the **"F5-over-FILED-F8" posture** — see N-5.

---

## 6. New findings (this round)

**N-1 — Login redirect guard does not reject backslash host forms.** *Severity: Low · Confidence: Reasoned*
- **Location:** `apps/web/src/app/(auth)/login/page.tsx` (post-login redirect parameter handling, P16/FE-M1 guard).
- **Description:** The guard accepts any `redirect` starting with `/` except `//`. The string `/\evil.com` passes (`"/\evil.com".startsWith("//") === false`), and browsers' URL parsing normalizes `\` to `/` for special schemes, so `/\evil.com` is a scheme-relative host form.
- **Evidence:** `requested.startsWith("/") && !requested.startsWith("//") ? requested : "/dashboard"` then `router.push(redirect)`.
- **Impact:** Depending on Next.js router internals this is either a residual open redirect (CWE-601 bypass) or a thrown `SecurityError`/no-op; either way the guard is weaker than intended. Not confirmed exploitable.
- **Recommended fix:** Normalize and validate structurally: `const u = new URL(requested, window.location.origin); const ok = u.origin === window.location.origin && !requested.includes("\\");` then push `u.pathname + u.search`.
- **Confidence:** Reasoned (code read; not executed in a browser).

**N-2 — Negative GST rates silently compute zero GST.** *Severity: Low · Confidence: Reasoned*
- **Location:** `apps/backend/apps/gst/services/calculation_service.py` — `calculate_line_gst`.
- **Description:** `if rate and rate > 0:` treats a negative rate exactly like zero: `gst_amount = 0.00`, no error. The service's own doctrine ("a wrong rate is worse than an error — B-3/H-04") argues for refusing `rate < 0` explicitly.
- **Evidence:** `if rate and rate > 0: ... else: gst_amount = Decimal("0.00")`.
- **Impact:** A malformed negative rate would silently produce zero-tax lines instead of a typed refusal. Serializer-level validation may already forbid it (not verified), which would make this defence-in-depth only.
- **Recommended fix:** Raise the typed `ValidationError` for `rate < 0` in the service (and keep serializer validation as the first gate).
- **Confidence:** Reasoned.

**N-3 — Document-headline drift across the named docs (the repo's own L-6 class recurs).** *Severity: Informational · Confidence: Verified*
- **Location:** `AGENTS.md` (v3.99.33) and `CLAUDE.md` (v2.148.0) status heads; `Project_Architecture_Document.md` (v3.77.0, "2026-12-09"); `DEPLOYMENT.md` P142 narrative.
- **Description:** AGENTS/CLAUDE headline "P144 Remediated" and a 2522-test backend while the current matrix is P200 (3451/1279/86); the PAD copy is pinned at v3.77.0 duplicating the same text; DEPLOYMENT.md's P142 paragraph still describes the pre-P194 passwordless begin behaviour (typed state answers at begin) that P194 deliberately changed. The sprint-note move to CHANGELOG (report 2's M-06 remedy) explains but does not fix the stale "Status:" headline.
- **Impact:** A coding agent or human landing on the wrong doc operates on stale architecture/test facts — the exact failure L-6 flagged.
- **Recommended fix:** Replace the status headline bodies with a pointer ("current status: CHANGELOG.md + scripts/status_manifest.json") or refresh the counts at bump time; mark historical P-notes as historical.
- **Confidence:** Verified (heads read).

**N-4 — Two range-pinned dependencies deviate from the repo's pin-everything convention.** *Severity: Informational · Confidence: Verified*
- **Location:** `apps/backend/pyproject.toml` — `"django-ratelimit>=4.1,<5"`, `"requests>=2.32,<3"`.
- **Description:** Every other dependency is `==`-pinned; these two float within a range. Fine if a lockfile resolves them deterministically (not visible here); otherwise builds are not reproducible.
- **Impact:** Supply-chain reproducibility/maintenance hygiene only; both packages are mainstream and currently within known-good ranges.
- **Recommended fix:** Pin both to the versions validated in the mirror matrix, or document the range exception next to the P30-style per-file ignore comments.
- **Confidence:** Verified (file read).

**N-5 — F5-vs-F8 overlap protection is indirect (invariant-based), and the repo registers the posture as open.** *Severity: Low · Confidence: Reasoned*
- **Location:** `apps/backend/apps/gst/services/return_service.py` (`_refuse_overlapping_filed_p193`, F5-vs-F5 only: `if gst_return.return_type != "F5": return` + `return_type="F5"` filter); P196 plan text ("the P193 overlap gate … already refuses an F5 over a FILED F8's period — pinned"); P200 forward register ("the F5-over-FILED-F8 standing posture" — still listed).
- **Description:** The named gate cannot by itself refuse an F5 overlapping a FILED F8's window; the protection is *derived* from the invariant that F8 segments mirror FILED/AMENDED F5 windows (P195), so any such F5 necessarily overlaps a FILED F5. If that derivation invariant is ever relaxed (e.g. manual F8 period entry), the guard has a hole. P196's wording ("the gate already refuses") overstates what the gate code alone proves; the forward register's open item is the honest reading.
- **Impact:** Low today (invariant holds by construction); latent statutory risk (double-declaration in the deregistration window) if F8 period derivation changes.
- **Recommended fix:** Add either a direct F5-vs-FILED/AMENDED-F8 overlap conjunct to the gate or an invariant test asserting F8 windows ⊆ union of FILED/AMENDED F5 windows; then close the forward-register row.
- **Confidence:** Reasoned (code + register text read; full `create_return_periods`/F8 derivation bodies not read).

---

## 7. Live E2E validation — execution status and deliverable harness

**Status: NOT EXECUTED — Unverifiable in this environment.** Eight fetch attempts against the public targets (`https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/health/`, `/api/v1/health/`, http variants, and a server-side reader proxy) all failed at the fetch layer. No live claim in this report is marked Verified. The prior rounds' live probes (2026-12-11) remain the last executed evidence.

**What to run, on any host with network access.** Scenario plan mapped to the journey methodology (`webapp-testing-journey`: plan → execute → inspect → verify → evidence). All writes must use fresh synthetic accounts/orgs; the demo Owner pair only with the owner's authorization.

**7.1 Posture & error-contract probes (curl):**

```bash
API=https://ledgersg-api.jesspete.shop; WEB=https://ledgersg.jesspete.shop
# 1. Health + disclosure (L-2): detail must require the token
curl -s $API/health/ | python3 -m json.tool
curl -s -o /dev/null -w '%{http_code}\n' $API/api/v1/health/          # expect 200
curl -s "$API/health/?detail=1" -H "X-Health-Token: $HEALTH_DETAIL_TOKEN" # gated
# 2. CORS (M-01/H-04): attacker origin must get NO allow-origin; app origin exact
curl -s -D- -o/dev/null -H "Origin: https://attacker.invalid" $API/api/v1/health/ | grep -i access-control || echo "refused (good)"
curl -s -D- -o/dev/null -H "Origin: $WEB" $API/api/v1/health/ | grep -i access-control-allow-origin   # expect exactly $WEB
# 3. Plaintext HTTP (H-04): expect redirect-to-https or connection refusal
curl -s -o/dev/null -w '%{http_code} %{redirect_url}\n' http://ledgersg-api.jesspete.shop/health/
# 4. Cookie flags (H-04) and refresh-in-body split (H-05):
curl -s -D- -o/dev/null -X POST $API/api/v1/auth/login/ -H 'Content-Type: application/json' \
  -d '{"email":"'$E2E_DEMO_EMAIL'","password":"'$E2E_DEMO_PASSWORD'"}' | grep -i set-cookie  # expect HttpOnly; SameSite=Lax; Secure
#    body must NOT contain "refresh" unless the API-client header is sent:
curl -s -X POST $API/api/v1/auth/login/ -H 'Content-Type: application/json' \
  -d '{"email":"'$E2E_DEMO_EMAIL'","password":"'$E2E_DEMO_PASSWORD'"}' | grep -c '"refresh"'   # expect 0
curl -s -X POST $API/api/v1/auth/login/ -H 'Content-Type: application/json' -H 'X-LedgerSG-API-Client: v1' \
  -d '{"email":"'$E2E_DEMO_EMAIL'","password":"'$E2E_DEMO_PASSWORD'"}' | grep -c '"refresh"'   # expect 1
# 5. Ghost-id writes (M-1): expect 404 typed not-found, never 500
curl -s -o/dev/null -w '%{http_code}\n' -X POST "$API/api/v1/$ORG_ID/invoices/00000000-0000-0000-0000-000000000000/approve/" -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d '{}'
# 6. State-blind register (L-1): identical 201 body for fresh vs taken email
# 7. F5 overlap (H-1/H-02): file a monthly F5, then create+file a quarterly covering it →
#    expect 409 {"code":"overlapping_filed_period", ...} at create AND at generate/file
# 8. IGDS (H-03): non-IGDS org F5 → boxes 18 & 20 must be 0/absent after compute
# 9. Box-13 rule: credit-note-heavy period with negative Box 13 → typed refusal; other boxes may go negative
# 10. Returns pagination (L-02): GET /{org}/gst/returns/?limit=20&offset=0 → {results,count,next,previous}
# 11. MFA ladder (M-3): 5 wrong TOTP codes → typed mfa_locked with minutes; success resets;
#     replay of a used code → refused; recovery code single-use + lock bypass
# 12. Passwordless begin (M-04): unknown / locked / passkey-less / passkey-holding emails
#     → identical synthesized options for all non-holders (no state enumeration)
```

**7.2 Browser journeys (Playwright — mirrors `e2e/` conventions; run with `npx playwright test`):** (a) credential-form method probe: render login/register/reset with JS disabled, submit, assert the password never appears in the URL (H-01 regression pin); (b) register → emailed verify link (token from `dispatch_email_outbox --commit` log or `/tmp/backend.log`) → login; (c) TOTP enroll → activate → 2nd-factor login → replay refusal → disable with step-up; (d) passkey virtual-authenticator ceremony (password login → add passkey → logout → "Use a passkey instead" email-only login); (e) forced-reset corpus journey (P141 semantics); (f) reload-bounce check on the split-host topology (M-03 — expected to still reproduce); (g) WCAG AA spot checks (focus visibility, labels, contrast) on login/dashboard.

**7.3 Full-suite gate (Docker mirror — the authoritative claim check):**

```bash
export Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... \
       Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=...
bash docker/run_z_sandbox_tests.sh        # expect: pytest 3451 · vitest 1279 · e2e 86
```

---

## 8. Verification ledger

| What | How | Result | Confidence |
|---|---|---|---|
| F5 overlap gate + box allow-list + Box-13 rule + rounding | read `return_service.py`, `calculation_service.py` heads | code matches claims | Verified |
| TOTP envelope, ladder, anti-replay, GUC scope | read `mfa_crypto.py`, `mfa_service.py` heads | code matches claims | Verified |
| Calm register + verified-email login gate | read `auth_service.py` head | code matches claims | Verified |
| CORS knob binding (M-01) | read `development.py` + `test_cors_knob_binding_p200.py` | fixed + tested | Verified |
| H-01 `method="post"` | read `reset-password-form.tsx` (+ handler heads of login/register) | fixed | Verified |
| H-03 IGDS predicate, H-05 refresh split, H-06 F8 class, M-1 404 mapping, P194/P195/P196 legs | remediation plans' line-pinned ledgers + API-guide version notes + CHANGELOG | claimed fixed, internally consistent | Reasoned |
| Test matrix counts (3451/1279/86/4816) | cross-read README/CHANGELOG/docker README/start logs | self-consistent | Unverifiable (no runner here) |
| Live targets reachability & behaviour | 8 fetch attempts (https/http, direct + proxy) | unreachable from this environment | Unverifiable |
| Prior audits' live findings (rounds 1–2) | read both reports' exec summaries | used as historical executed evidence | Verified (as documents) |

---

## 9. Recommendations / forward register (priority order)

1. **Deployment posture (H-2/H-3):** before real data — run the production settings profile (least privilege, `DEBUG=False`), rotate and unpublish the demo Owner pair (or gate the tunnel by Cloudflare Access), enable cookie `Secure` + HTTPS redirect, and terminate TLS-only. This is the standing recommendation of all three rounds.
2. **M-03 split-host reload bounce:** single-hostname tunnel routing (path-based) or env-driven cookie `Domain`; until then, an open tab is the only durable session — document it for users of the public instance.
3. **N-1 redirect guard hardening** (structural URL validation) — small, cheap.
4. **N-5:** close the "F5-over-FILED-F8 posture" forward-register row with a direct conjunct or an invariant test; reword the P196 claim to match the code.
5. **N-2/N-4/N-3:** service-level negative-rate refusal; pin or document the two range deps; defuse the stale doc headlines with status pointers.
6. **Run the mirror matrix + the §7 harness** on a networked Docker host to convert this round's Reasoned rows to Verified (highest-value re-checks: H-03 IGDS, H-05 refresh split, M-1 404 mapping, F8 legs).

## 10. Limitations & hand-off

- No shell in this environment: `git clone`, all test/lint/type gates, and live E2E were **not executed**; exact commands are provided in §7.3/§7.1.
- Source reads were window-truncated (~5 KB/file); findings are scoped accordingly — nothing in this report asserts anything about code outside the read windows.
- No PDPA legal opinion, Peppol certification, or IRAS submission test was performed (unchanged scope from rounds 1–2).
- Commit reference `4c3301b` is the repo HEAD observed at fetch time; per-file reads are `main` as fetched on 2026-12-12.

---

**Delivery notes (outside the report file):** the live E2E leg is the one part of the brief I could not execute — the sandbox blocks outbound fetches to both `jesspete.shop` hosts (8 attempts, all transports), so I delivered the full scenario harness and exact commands instead and tagged every live claim Unverifiable. The single highest-value follow-up for the next round is running `bash docker/run_z_sandbox_tests.sh` plus the §7 harness on a networked host, which would promote the 19 Reasoned-resolved rows (especially H-03 IGDS gating and the H-05 refresh split) to Verified.
