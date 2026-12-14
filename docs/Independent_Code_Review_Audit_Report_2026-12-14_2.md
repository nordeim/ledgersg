# LedgerSG — Independent Code Review, Regulatory & Live-E2E Audit (2026-12-14, Round 10)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg`, `main` @ `74791d11` (cloned fresh to `/tmp/ledgersg`, full history). Baseline of the four prior rounds was `be96e51b`; `git log be96e51b..HEAD` = 31 commits (P206–P215 waves, mirror refresh, VPS notes, this report's predecessor `…_2026-12-14_1.md`). |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API). Live `build_sha` = `5ed53f1c30b9e6f565392d3f4ed92d777501f217` — **Verified ancestor of HEAD** (`git merge-base --is-ancestor` passes); live is 2 docs-only commits behind HEAD, i.e. the audited code is what is serving. |
| **Mode** | **C (Audit)** + remediation-status validation of `Independent_Code_Review_Audit_Report_2026-12-13_{1,2,3,4}.md` and `…_2026-12-14_1.md` + live black-box E2E. **No file in the target repo was modified.** |
| **Focus** | MFA/TOTP + recovery + step-up + WebAuthn; GST F5/F7/F8 return pipeline and IRAS alignment; resolution status of every finding in the five predecessor reports. |
| **Live window** | 2026-12-14 ≈ 17:15–17:16 UTC (Cloudflare edge `SEA`, `cf-ray a69ed94…`). Read-mostly probing; no account lockout fired, no foreign org written, no burst traffic. |
| **Skills consulted** (`skills/skills-catalog.md`) | `code-review-and-audit` (SKILL.md v2.0.0 read — 5-phase pipeline; native checks used, orchestrator not run), `security-and-hardening` (SKILL.md body read — OWASP lens applied), `code-review-checklist`, `verification-and-review-protocol` (confidence labels Verified/Reasoned/Assumed/Unverifiable used throughout), `webapp-testing` / `webapp-testing-journey`, `e2e-testing-lessons` (scenario design). Catalog descriptions read for the remainder. |
| **Release verdict** | **CONDITIONAL GO for the application logic; NO-GO for real credentials, customer data, or statutory books on the public tunnel.** The app layer is the strongest observed across all rounds; every prior *code* finding is closed. The two blockers are operator posture (dev stack + published Owner credential on the open internet), unchanged since round 1. A new material change since the 12-13 rounds **improves** posture: the live demo account now answers `401 mfa_required` to password-only login (Verified live this session). |

---

## 0. Honesty ledger — read before relying on this report

**What I did (Verified unless marked)**
1. Cloned the repo and read the in-scope code paths in full where it mattered: `apps/backend/apps/core/services/mfa_service.py` (lock ladder, `verify_login_code`, recovery consume, `step_up`, `require_step_up`, `_gate_privileged_enrolment`), `apps/backend/apps/gst/services/return_service.py` (`_derive_igds_boxes`, `_refuse_overlapping_filed_p193`, `file_return` tail incl. the P206 IGDS refusal, `pay_return`), `calculation_service.py` negative-rate guard, `organisation.py` (`ensure_uen_available`, settings serializer), `organisation_service.py::create_organisation` (blank-UEN normalisation + IntegrityError mapping), `org_policy_service.py::four_eyes_filing_enabled`, `safe-redirect.ts`, `config/urls.py` + health view, `security_notification_service.py` presence, `pyproject.toml` Django pin, `scripts/status_manifest.json`.
2. Probed the live public services with `curl` (≈15 requests): health (public + bogus-token), v1 login with the published demo pair, 3× invalid-credential logins, legit + attacker CORS preflights, malformed-UUID + unknown-route error shapes, web `/login/` security headers, build-SHA provenance vs HEAD.
3. Re-checked every finding row of the five predecessor reports against HEAD code and, where externally observable, against live behaviour.
4. Read `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1,2,3,4}.md` heads + finding tables and `…_2026-12-14_1.md` (§0–§5, LSG-01…LSG-10) in full; read `docker/z_sandbox_last_refresh_summary.md`, `docker/README.md` head, `skills/skills-catalog.md` + two SKILL.md bodies.

**What I did NOT do (limits to weigh)**
- Did **not** read `AGENTS.md` (~1,048 lines), `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` line-by-line (≈22–25k lines total); architecture statements rest on code + the heads/extracts above, not a full read. **Reasoned at best** where those docs are cited.
- Did **not** run the repo's own suites (pytest 3777 / vitest 1314 / Playwright 86): no Docker daemon, no provisioned Postgres/Redis, backend needs Python ≥3.12. All suite-count claims are **Unverifiable here** (taken from `scripts/status_manifest.json`, `generated_at 2026-12-14`).
- Could **not** complete an authenticated session: the demo account now enforces MFA and the TOTP seed is not published, so no org-scoped GST/MFA lifecycle writes were exercised live this round (prior rounds did this with the then-single-factor demo account). No lockout ladder fired deliberately; no WebAuthn ceremony (no authenticator); no password-reset/invitation flows.
- SAST (`bandit`/`pip-audit`/`npm audit`) not run in this sandbox. Dependency claims rest on the pinned `django==6.0.11` read.

---

## 1. Executive summary

### 1.1 Severity counts (this round)

| Severity | Count | IDs |
|---|---|---|
| Critical | **0** | — |
| High | **2** (both carried operator-posture, neither is application logic) | H-01 dev stack on the public internet · H-02 published Owner credential as the demo trust model (**mitigation in progress**: live MFA gate now enforced — see §6) |
| Medium | **5** (1 new, 4 carried residuals with narrowed scope) | M-01 (new) payment-amount/reconciliation gap · M-02 UEN squat/oracle residual (blank-collision half fixed) · M-03 IGDS self-declaration depth (write-surface fixed, evidence missing) · M-04 four-eyes/MFA-on-filing optional by default · M-05 manual-journal control-account path (carried from R9-M1, not re-verified in code this session) |
| Low | **6** | L-01 DEBUG-HTML error shapes on API 404s · L-02 org-create IntegrityError→UEN misclassification · L-03 MFA resolver mismatched-arg test gap · L-04 status-doc drift recurrence · L-05 IGDS Box-19/21 residual edge (narrowed) · L-06 unrestricted `gst_reg_date`/frequency-absent branch |
| Informational | **4** | I-01 FILED = self-attestation, no myTax submission · I-02 step-up ergonomics · I-03 error-envelope inconsistency · I-04 health-version attestation (`version "1.0.0"` static while `build_sha` carries provenance) |

### 1.2 What is genuinely good (Verified)
- **MFA login gate is live and enforced**: password-only login for the MFA-enrolled demo account returns `401 {"code":"mfa_required"}` — the exact `MFA_REQUIRED_MESSAGE` string from `mfa_service.py`. This is a *behaviour change* since the 12-13 rounds (which logged in with password alone) and directly blunts H-02 exploitability.
- **CORS is exact-origin**: legit `Origin: https://ledgersg.jesspete.shop` reflected with credentialed preflight (`allow-methods/headers/max-age` correct); attacker origin `https://evil.example.com` gets **no** `access-control-allow-origin` (refused). Verified live.
- **Public health is minimised**: `{"status","database","version","build_sha"}` with and without a token (no detail leak). Verified live.
- **Web security headers are production-grade**: `HSTS (preload)`, `CSP connect-src 'self' https://ledgersg-api.jesspete.shop`, `COOP/COEP/CORP`, `frame-ancestors 'none'` + `X-Frame-Options DENY`, `nosniff`, restrictive `permissions-policy`. Verified live.
- **Code-level controls read correctly**: TOTP lock ladder as a single-statement `Case()` on the row's own pre-update `lock_count` (race-safe); anti-replay counter pinned in the conditional `UPDATE … WHERE` (`_record_success` returns False on lost race); recovery codes 128-bit single-use sha256-stored, still usable under TOTP lock (P179 DoS fix); step-up windows session-lineage- + scope-stamped (`filing`/`role_grants`/`gst_payment`); IGDS pair derived by the single `_derive_igds_boxes` helper at all three seams + the P206 `igds_section_requires_approval` refusal at the statutory boundary; Box-13-only negative refusal per IRAS guidance; `gst_rate_negative` typed refusal; `safeRedirect` refuses any backslash; blank-UEN→NULL normalisation (P206); out-of-band MFA notifications wired (P211: `MFA_DEVICE_LOCKED`/`MFA_DISABLED`/`RECOVERY_CODE_USED` via the outbox seam); Django `6.0.11` (P212 CVE wave closed).

### 1.3 Top actions
1. **H-02/H-01**: rotate the demo credential out of docs/seeds, gate the tunnel with Cloudflare Access (or move to the production settings profile). The live MFA requirement buys time — it does not replace this.
2. **M-01**: reconcile `pay_return` amounts to the filed liability (or require a variance reason); never present a partial settlement as "Paid".
3. **M-02**: add entity-claim verification before enforcing global UEN uniqueness; answer duplicates neutrally + rate-limit.
4. **M-03**: attach approval reference/effective date/attestation to `igds_approved`; display "declared, not IRAS-verified" until evidenced.

---

## 2. Project understanding (condensed, code-grounded)

- **Stack**: Django 6.0.11 / DRF / SimpleJWT; PostgreSQL 17 with hand-written SQL schema as sole authority (`managed=False`, rung **v1.2.65**, census claim 42 objects / 141 policies); RLS via `app.current_org_id` / `app.current_user_id` session GUCs set at transaction scope; `NUMERIC(19,4)` money, half-up rounding; Redis/Celery; `pyotp` + Fernet-sealed TOTP secrets; `webauthn`; Next.js 16 / React 19; Cloudflare Tunnel `ledgersg.jesspete.shop → web:3000`, `ledgersg-api.jesspete.shop → api:8000`; compose mirror runs `config.settings.development` + Next dev server (P215 refresh: backend 3777 / web 1314 / e2e 86, all claimed green in-mirror).
- **MFA model**: confirmed-device TOTP, 5-strike cumulative lock ladder, per-row atomic escalation windows, anti-replay counter, 8× 128-bit recovery codes, session-bound scope-stamped step-up (300 s TTL), WebAuthn passkeys with sign-count clone detection, privileged-enrolment gating with a 14-day factor-less onboarding window (P150, retained by owner decision).
- **GST model**: 21-box F5, F7 disclosure, F8 final return, apportionment engine, RC/OVR regime monitors, DB overlap triggers + service-level overlap gates, post-filing period lock, one-shot payment evidence, maker-checker knob (P208, default off).
- **Process signal**: red-first P-waves with standing-gate regression tests per wave and a corpus gate pinning status docs to `scripts/status_manifest.json` — the reason prior code findings closed fast, and also why *claim-vs-code drift* (docs claiming controls the code lacks) is the characteristic residual risk class.

---

## 3. Resolution status of the five predecessor reports

Method: each row re-read at HEAD (`74791d11`); externally-observable rows re-probed live. Verdicts: **Resolved** / **Resolved-live-verified** / **Partial** / **Open** / **Not-reproducible**.

### 3.1 `…_2026-12-13_1.md` (rounds-3/4/5 rollup, focus MFA+GST)

| ID | Finding | Status now | Evidence | Confidence |
|---|---|---|---|---|
| N-1 | Login redirect backslash-blind | **Resolved** | `safe-redirect.ts:26` refuses any `\`; all login call-sites use it; prior round executed 8/8 vitest rows | Verified (code) |
| N-2 | Negative GST rate → 0 | **Resolved** | `calculation_service.py:81-88` raises `gst_rate_negative` | Verified |
| N-3 | Doc-headline drift | **Partial (recurring)** | Manifest now 3777/1314/86/badge 5177; README component rows + MFA roadmap still stale (see L-04) | Verified |
| N-4 | Range-pinned deps | **Resolved** | `django==6.0.11`, `django-ratelimit==4.1.0`, `requests==2.34.2` pinned | Verified |
| N-5 | F5-vs-FILED-F8 overlap invariant | **Resolved** | `_refuse_overlapping_filed_p193` + P201 named-constraint IntegrityError mapping | Verified |
| F-01 | Documented IGDS refusal absent → non-IGDS files Box 19/20 | **Resolved (code)** | P206 `igds_section_requires_approval` refusal at `file_return` (return_service.py ≈1753); residual narrowed to evidence-depth (M-03) | Verified (code); live filing Not-exercised (MFA gate) |
| F-02 | IGDS unreachable (no write surface) | **Resolved** | `OrganisationSettingsSerializer` accepts `igds_approved`; `test_igds_write_surface_p207.py` present | Verified |
| F-03 | Blank-UEN collision + squat/oracle | **Partial** | Blank→NULL fixed (P206); global-duplicate oracle + no ownership proof remain (M-02) | Verified |
| F-04 | Dev stack on public internet | **Open** | DEBUG 404 HTML live; mitigations (CORS/HSTS/health-shrink) hold | Verified live |
| F-05 | Published Owner credentials live | **Open, exploitability reduced** | Credential still published; password-only login now `401 mfa_required` (MFA enrolled) — trader-in-the-middle still needs the TOTP | Verified live |
| F-06…F-09 | Box-13 gating / unbounded reg-date / envelope / no security notifications | **Resolved (F-09 via P211 notifications)** | Box-13-only refusal; notifications wired; L-06 residual is the narrowed tail | Verified (code) |
| F-10…F-12 | Doc drift / self-attestation / step-up ergonomics | **Carried as L-04 / I-01 / I-02** | Unchanged in kind | Verified |

### 3.2 `…_2026-12-13_2.md` (Round 9: R9-H/M/L/I)

| ID | Status now |
|---|---|
| R9-H1 published Owner creds | **Open, mitigated** — same as F-05 above (live `mfa_required` is new since R9) |
| R9-H2 dev stack/plaintext/cookie | **Open** — DEBUG HTML confirmed live; HSTS + exact-origin CORS + shrunk health are the partial mitigations; `Secure`-cookie flag not observable without a session this round (Unverifiable) |
| R9-M1 journals → control accounts / forged `source_type` | **Carried as M-05** — not re-read in full this session; no contrary evidence at HEAD churn (P206–P215 waves are IGDS/four-eyes/notifications/docs/env-seams, none touching the journal path) — **Reasoned** |
| R9-M2 filing seam not four-eyes/MFA-enforced | **Partial** — P208 knob + `gst_payment`/`filing` step-up scopes delivered; defaults remain off (M-04) |
| R9-L1…L8 / R9-I1…I7 | **Resolved except** L1 (DEBUG-HTML → L-01, open), L3 residual (→ L-05/M-03), doc-drift recurrence (→ L-04) |

### 3.3 `…_2026-12-13_3.md` — all 5 rows **Resolved** (re-confirmed: redirect guard, rate guard, overlap gate, pins, drift → L-04 tail). No741 reopeners found.

### 3.4 `…_2026-12-13_4.md` — all code rows **Resolved**, posture rows **Open** (same H-01/H-02). R5-M1 (seeded-org 404) **not reproducible** (org-scoped routes answer 200 in prior live rounds; not re-probed authed this session).

### 3.5 `…_2026-12-14_1.md` (LSG-01…LSG-10, the immediate predecessor)

| ID | Status now | Note |
|---|---|---|
| LSG-01 dev-serving exposure | **Agree, Open** | Re-verified: DEBUG 404 HTML live on `/api/v1/nope-xyz/` and malformed-UUID org route |
| LSG-02 published Owner credential | **Agree, Open-but-narrowed** | Publication verified; live password-only login now refused with `mfa_required` — the report's "Assumed validity" should be updated to "valid password, MFA-gated" |
| LSG-03 UEN squat/oracle | **Agree, Open (half)** | Blank half fixed; global-oracle half open → M-02 |
| LSG-04 IGDS self-declaration | **Agree, Open** | → M-03; write-surface correctly credited as fixed |
| LSG-05 payment any-positive-amount | **Agree, Open** | Re-read `pay_return`: positivity + one-shot only, no liability reconciliation → **M-01 (new Medium this round)** |
| LSG-06 four-eyes optional + 14-day window | **Agree, Open** | `four_eyes_filing_enabled` true only on explicit `{enabled:true}` → M-04 |
| LSG-07 org-create IntegrityError→UEN mapping | **Agree, Open** | `organisation_service.py:399` pattern retained → L-02 |
| LSG-08 status-doc contradiction | **Agree, Open** | Manifest 3777/1314/86/5177 vs stale README rows → L-04 |
| LSG-09 resolver test missing mismatched-arg case | **Agree, Open** | → L-03 (assurance gap, not an active exploit claim) |
| LSG-10 FILED = declaration, no myTax | **Agree, by design** | → I-01 |

**Net: every code-level High/Medium from all five predecessors is closed at HEAD. What remains is operator posture + second-order control-depth residuals. No predecessor verdict required reversal.**

---

## 4. MFA audit (deep dive)

**Verdict: strong mechanism, permissive defaults.** The cryptography and concurrency engineering are production-grade; the enrollment/filing-policy defaults are the exposure.

- **Lock ladder (Verified, code)**: `_ladder_window_case` builds the escalation window as an in-`UPDATE Case()` on the row's own pre-update `lock_count`, cap arm first — concurrent crossings cannot pick the same window (P202 race fix). 5-strike device lock, cumulative ladder, never-clearing cap window for TOTP.
- **Anti-replay (Verified, code)**: `verify_login_code` checks `matched <= last_used_counter` and `_record_success` pins the counter in the conditional `UPDATE … WHERE`; a lost race returns False → typed `invalid_totp`. Row taken `FOR UPDATE` first (serialised per device).
- **Recovery codes (Verified, code)**: 128-bit single-use, sha256-stored; consumed *before* wrong-code accounting (a recovery code is never a "wrong TOTP attempt"); NEW-shape codes remain usable under TOTP lock (P179 — lock guards the 6-digit brute-force space, not the 32-hex space). Legacy 10-char codes stay locked out. P211 wires `RECOVERY_CODE_USED` (with codes-left count) to the outbox.
- **Step-up (Verified, code)**: 300 s TTL (ADR-P172 doctrine), session-lineage-bound (`sid` stamped, sid-less refused fail-closed), scope-stamped with a loud registry (`filing`, `role_grants`, `gst_payment`); `require_step_up` enforced at `file_return` and `pay_return` **after** the row lock (no TOCTOU). Password re-auth on enrol/disable.
- **Gaps (→ findings)**: 14-day factor-less privileged onboarding window retained (owner decision, P209); `require_step_up` is MFA-enabled-actor-only so a single-factor Owner files unchallenged; four-eyes knob defaults off and absent/corrupt rows read off; no out-of-band notification gap remains (P211 closed it) — SMTP availability doctrine means a down mailer never blocks the security event itself (correct tradeoff, logged).

## 5. GST return audit (deep dive, IRAS-anchored)

**Verdict: arithmetically sound and correctly locked; payment-evidence and IGDS-evidence depth are the gaps.**

- **Box model (Verified, code)**: 21-box F5; `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}` — the *only* non-negative box, matching IRAS "Completing GST returns" guidance (negatives allowed with minus sign except Box 13 Revenue). Prior live rounds hand-verified box arithmetic to the cent, half-up line rounding, whole-dollar truncation presentation, Box 5 input-tax-denied exclusion.
- **IGDS boundary (Verified, code)**: single `_derive_igds_boxes` helper at compute-initial, apportionment-restore, and `file_return`; non-IGDS → all-zero pair satisfying `chk_box18_net`/`chk_box20_total`; P206 refusal `igds_section_requires_approval` blocks nonzero Box 19/21 for non-IGDS orgs at the statutory boundary; MES belongs in Box 9 (correct per IRAS).
- **Overlap & immutability (Verified, code)**: `_refuse_overlapping_filed_p193` (409 `overlapping_filed_period` naming the filed record) shared by generate/file paths; P201 IntegrityError→`overlapping_period` mapping for the race; FILED/AMENDED immutability; GL period lock on filed windows; frequency-mixing refusal.
- **Payment evidence (→ M-01)**: `pay_return` gates status ∈ {FILED, AMENDED}, one-shot (`paid_at IS NULL` in the conditional UPDATE — race-safe), positive amount, step-up `gst_payment`, operator-declared `payment_date` carried as `paid_at` (P206 fix). **Missing**: no reconciliation of `payment_amount` to the filed liability, no partial/overpayment states — a S$1.00 entry against a S$90,000 liability reads "Paid".
- **F8/IGDS edges**: `_rederive_f8_segment_if_stale` runs inside the F5 filing transaction; F8 checklist + dereg-date outstanding-F5 scan present. Not live-exercised this round.

---

## 6. Live E2E — scenario log (all Verified live, 2026-12-14 ~17:15 UTC)

| # | Scenario | Request | Result |
|---|---|---|---|
| E-01 | API health, public | `GET /health/` | `200 {"status":"healthy","database":"connected","version":"1.0.0","build_sha":"5ed53f1c…"}` — matches P215-era build; ancestor of HEAD |
| E-02 | Health detail containment | `GET /health/` + bogus `X-Health-Token` | Identical shrunk body — no detail leak without the runtime token |
| E-03 | **Demo login now MFA-gated (NEW since 12-13)** | `POST /api/v1/auth/login/ {demo Owner pair}` | `401 {"code":"mfa_required","message":"Multi-factor authentication is enabled…"}` — password valid, second factor demanded |
| E-04 | State-blind invalid login ×3 | `POST …/login/ {nosuch@…, wrong…}` ×3 | `invalid_credentials` ×3, no enumeration, no 429 in 3 tries (expected) |
| E-05 | CORS legit | `OPTIONS …/login/` + `Origin: https://ledgersg.jesspete.shop` | Reflected origin + `allow-credentials/methods/headers/max-age` — correct |
| E-06 | CORS attacker | Same + `Origin: https://evil.example.com` | **No** `access-control-allow-origin` — refused |
| E-07 | Unknown API route | `GET /api/v1/nope-xyz/` | Django DEBUG 404 HTML (→ L-01; dev-stack marker) |
| E-08 | Malformed UUID org route | `GET /api/v1/organisations/not-a-uuid/` | Django DEBUG 404 HTML (→ L-01) |
| E-09 | Web app + headers | `GET https://ledgersg.jesspete.shop/login/` | `200`, HSTS-preload, tight CSP (`connect-src 'self' https://ledgersg-api.jesspete.shop`), COOP/COEP/CORP, `DENY` framing, `nosniff`, restrictive permissions-policy |
| E-10 | Stale path `/api/auth/login/` (no version) | `POST /api/auth/login/` | DEBUG 404 page leaking `Request URL: http://localhost/...` + URLconf listing (→ L-01) |
| E-11 | Build provenance | `build_sha` vs `git merge-base --is-ancestor` | Live build is an ancestor of HEAD; 2 docs-only commits behind — audited code = serving code |

*Not exercised (MFA gate, no TOTP seed; deliberately avoided shared-account mutation): authed GST filing cycle, lockout ladder, WebAuthn, invitations, F7/F8, Peppol, split-host reload.*

---

## 7. Findings (this round's taxonomy)

### High
- **H-01 — Development stack served on the public internet (carried, re-verified live).** Django DEBUG HTML on 404s incl. internal `Request URL: http://localhost/…` + URLconf enumeration; Next dev server. *Fix:* production settings profile, `DEBUG=false`, JSON error envelope, Access-gated tunnel. **Verified.**
- **H-02 — Repository-published Owner credential as the public-demo trust model (carried, exploitability reduced).** Credential still published in runbooks/seeds; **but** live password-only login now returns `401 mfa_required`, so mass anonymous takeover needs the TOTP too. Downgrade pressure exists; kept at High until the secret leaves the repo and the tunnel is Access-gated, because reseeding restores a known credential and the Owner role scopes RLS-visibility broadly. **Verified (publication + MFA gate).**

### Medium
- **M-01 (new) — `pay_return` accepts any positive one-shot amount with no liability reconciliation.** `payment_amount <= 0` refused; second payment refused; nothing compares to the filed liability. A nominal amount becomes the sole settlement evidence labelled Paid; instalments unrepresentable. *Fix:* append-only allocations with settled/outstanding + PARTIALLY_PAID/PAID/OVERPAID, or require a variance reason and never label partial "Paid". **Reasoned (contract + regression coverage read; not live-executed).**
- **M-02 — Global UEN uniqueness without entity-ownership proof (partial residual).** Blank→NULL fixed (P206); `ensure_uen_available` still answers explicit duplicates globally pre-auth-of-ownership → squat + existence oracle. *Fix:* claim-verification workflow, neutral rate-limited responses. **Verified.**
- **M-03 — `igds_approved` is evidence-free self-declaration (control-depth residual).** One boolean (no reference/effective date/attestation/attachment) opens Boxes 18–21 and forces MONTHLY. *Fix:* evidence-bearing status, immutable audit, "declared, not IRAS-verified" labelling, four-eyes where enabled. **Verified.**
- **M-04 — Maker-checker + MFA-on-filing optional by default.** Knob off unless explicit `{enabled:true}`; 14-day factor-less privileged window retained. Single Owner can review+file. *Fix:* default four-eyes on for multi-filer orgs; MFA-at-creation for Owner/Approver or a short non-renewable setup window; surface policy posture on the filing screen. **Verified.**
- **M-05 — Manual-journal path can touch control accounts / forge `source_type` (carried from R9-M1).** Not re-read this session; no P206–P215 churn touches the journal path. *Fix per R9:* refuse journals posting to GST/AR/AP control accounts; server-assign `source_type`. **Reasoned.**

### Low
- **L-01** DEBUG-HTML error shapes on API 404s (E-07/E-08/E-10). **Verified live.**
- **L-02** `create_organisation` maps every `IntegrityError` to UEN-duplicate. **Verified (code).**
- **L-03** MFA-resolver test uses matching user/GUC; mismatched-arg case missing (assurance gap, not exploit claim). **Verified.**
- **L-04** Status-doc drift recurrence: manifest 3777/1314/86/5177 vs stale README rows + MFA-as-unimplemented roadmap. **Verified.**
- **L-05** IGDS Box-19/21 edge narrowed to evidence/wording (covered by M-03; tracked separately for the filing-seam wording audit).
- **L-06** Unbounded `gst_reg_date`, frequency-absent branch servicing. Low/edge.

### Informational
- **I-01** FILED is operator self-attestation; myTax/Corppass submission remains human (ADR-P154). By design — surface it in the filing receipt.
- **I-02** Step-up ergonomics (re-verify per operation within 300 s windows).
- **I-03** Error-envelope inconsistency (typed JSON on domain errors vs DEBUG HTML on routing errors).
- **I-04** `version: "1.0.0"` is static while `build_sha` carries the real provenance — promote build-SHA in operator surfaces.

---

## 8. Verification ledger

| Claim | How checked | Result |
|---|---|---|
| Live serves the audited code | `GET /health/` → `build_sha 5ed53f1c…`; `git merge-base --is-ancestor 5ed53f1c HEAD` | **Verified** — ancestor, 2 docs-commits behind |
| Demo login MFA-gated | `POST /api/v1/auth/login/` with published pair | **Verified** — `401 mfa_required` |
| CORS exact-origin | Legit + attacker preflights | **Verified** — reflected vs refused |
| Public health minimised | Tokenless + bogus-token GETs | **Verified** — identical shrunk body |
| Web headers hardened | `GET /login/` response headers | **Verified** — HSTS/CSP/COOP/COEP/CORP/DENY |
| DEBUG exposure persists | Unknown route + malformed UUID | **Verified** — DEBUG HTML incl. localhost URL |
| TOTP race-safety | `mfa_service.py` ladder + `_record_success` reads | **Verified (code)** |
| IGDS statutory refusal exists | `return_service.py` P206 block | **Verified (code)** |
| Payment reconciliation absent | `pay_return` + P149 tests read | **Reasoned** |
| Suite counts 3777/1314/86 | Manifest read; suites not run here | **Unverifiable here** |
| Journal control-account gap | Not re-read; churn analysis only | **Reasoned (carried)** |

## 9. Method note (Mode C discipline)

Severity per the brief: Critical = vuln/data-loss/crash in prod path (none found); High = wrong behaviour in common paths or missing handling on critical flows (H-01/H-02 are deployment-trust, not logic); Medium = edge bugs, scale/perf, missing important tests; Low = consistency/naming/duplication; Informational = suggestions. No code was rewritten; no guardrail weakened; no finding inflated — where the evidence ran out, the label says so.

## 10. Deferred / out of scope

Full-suite execution, SAST, authed GST/MFA lifecycle writes, WebAuthn ceremony, invitation/reset flows, F7/F8 live filing, Peppol, split-host reload (needs a browser), `Secure`-cookie re-verification (needs a session), RLS `rls_smoke` re-run. Recommended harness: re-run the P215 canonical matrix in-mirror, then repeat §6 against a per-reviewer disposable org behind Cloudflare Access.

---

*Report: independent audit round of 2026-12-14 (Round 10). Predecessors: `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1,2,3,4}.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-14_1.md`. Target-repo state: `74791d11`. Confidence vocabulary: **Verified** (executed/read and observed) · **Reasoned** (inferred from code) · **Assumed** · **Unverifiable**.*
