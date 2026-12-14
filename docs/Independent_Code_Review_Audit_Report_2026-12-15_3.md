# LedgerSG — Independent Code Review, Regulatory Audit, Prior-Report Reconciliation & Live Real-World E2E

| | |
|---|---|
| **Repository** | `github.com/nordeim/ledgersg` @ `86a0bfee` (HEAD at clone; schema v1.2.65, manifest backend 3791 / web 1314 / e2e 86) |
| **Live build under test** | API `/health/` → `build_sha 508d838c…` (**Verified**: `git diff --stat 508d838c HEAD` touches only `docker/*.md`, `docker/run_z_sandbox_tests.sh`, `docs/*` — no application code — so source review at HEAD applies to the live build) |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/` (API) |
| **Executed** | 2026-12-14 ≈ 23:17 → 23:40 UTC (mirror clock; 2026-12-15 SGT) |
| **Mode** | C (Audit) with live verification; no repository code was modified |
| **Skills applied** | `code-review-and-audit` (tiered method, severity taxonomy), `security-and-hardening` (OWASP lens), `webapp-testing-journey` / `e2e-testing-lessons` (plan → execute → inspect → evidence), `verification-and-review-protocol` (no un-run claim of success) |

---

## 0. Read this first — honesty ledger, and one incident I caused

### 0.1 ⚠️ Test-induced side effect on the shared demo account (action needed from the operator)

While exercising the MFA lifecycle live I **armed TOTP on `demo@ledgersg.sg` and failed to disarm it.**

- **Cause (my defect, not the product's):** my script kept the TOTP secret only in process memory. Its `finally` cleanup first logged in, then called step-up with the *same* 30-second TOTP counter that login had just consumed. The platform's anti-replay correctly refused that second use (`invalid_totp`), the cleanup aborted, and the process exited with the secret gone. The recovery codes were likewise never persisted.
- **Current state (Verified, 23:3x UTC):** `GET /auth/mfa/` → `{"enabled": true}`; password-only login → `401 mfa_required`. **The published demo credential no longer logs in.** Anyone using it for the owner's own testing will be blocked.
- **No legitimate recovery path from outside.** Disarm requires password **and** a fresh step-up (scope `mfa_deactivate`), and step-up needs the TOTP code. `mfa_unlock_totp_device` only clears *lockout counters* (read in source); it does not disarm. There is no email I can read for password-reset. I deliberately did **not** try to bypass the control — in particular I did **not** forge a token with the published signing key (see A3-C01), because that would be circumventing the control I was asked to audit.
- **Operator remediation (Reasoned — not executed; you must run it):**
  ```bash
  sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -c "
    UPDATE core.totp_recovery_code SET revoked_at = now()
      WHERE revoked_at IS NULL AND device_id IN (
        SELECT id FROM core.totp_device
         WHERE user_id = (SELECT id FROM core.app_user WHERE email='demo@ledgersg.sg'));
    UPDATE core.totp_device SET revoked_at = now()
      WHERE revoked_at IS NULL
        AND user_id = (SELECT id FROM core.app_user WHERE email='demo@ledgersg.sg');"
  ```
  (Table/column names read from `database_schema.sql:6689` and the model's `db_table`; the audit trigger at schema line ~2891 only redacts secrets from the audit row. The connecting role must bypass FORCE-RLS — the compose superuser `ledgersg` does per `docker/README.md`.) Alternatively re-seed with `scripts/bootstrap_demo_substrate_session40.sh`.
- **Why it is also a finding:** this is a live reproduction of prior-report **R10-M1** ("published password + MFA enrolment = anyone can lock the demo out"). Enrolment needs only the password; there is no self-service recovery. See A3-H02.

### 0.2 Other residue left on the live mirror (all clearly labelled)

| Residue | Where |
|---|---|
| Scratch org `ZZ-AUDIT-E2E-1797290378` (id `53ad8596-681c-4f58-82e5-ecc4b47724b0`), owned by demo user: 1 contact, 5 approved docs + 1 backdated draft, 1 manual journal (owner drawings), one F5 that I filed → amended, one F7 draft | demo user's 2nd/3rd org (a prior audit's `ZZ-AUDIT-SCRATCH-20261214` org was already there) |
| One unverified registration `audit-e2e-<epoch≈1797290xxx>@example.test` (cannot log in; email never verified) | `core.app_user` |
| ~30 demo logins, 14 failed logins against nonexistent `rl-probe-N@example.test` identities | auth/audit logs |
| The **Ledger Demo Pte Ltd** org data was read only, never written | — |

### 0.3 What was and was not done

| Done (Verified unless stated) | Not done / limits |
|---|---|
| Cloned repo; read: the first ~14 KB of `AGENTS.md` (of 96 KB); section outlines of the PAD and `docs/DEPLOYMENT.md`; the `docker/` runner header, `env_settings_explained.md` and `z_sandbox_last_refresh_summary.md` (first ~6–9 KB each), tunnel-config highlights; the outline + findings/matrix sections of all six target reports and the P216 CHANGELOG entry head. `README.md`, `CLAUDE.md` and `API_CLI_Usage_Guide.md` were only **grepped** (route lists, status counts), not read | **The listed Markdown files total ≈ 2.4 MB (README 507 KB, DEPLOYMENT 495 KB, API guide 449 KB, CLAUDE 224 KB). I did not read them end-to-end.** I read headers, tables of contents, the sections relevant to MFA/GST/deploy/tunnel, and grepped the rest. Statements about those documents are limited accordingly. |
| ~35 live API scenarios + 4 web probes (§6) with a scripted harness; offline JWT-signature check | **I did not run the repo's own suites** (pytest 3791 / vitest 1314 / Playwright 86) — that requires the Docker stack, PG 17 + Redis; not available in this sandbox. All "suite green" statements below are the repo's claims, not mine. |
| Source reading of `mfa_service`, `return_service` (filing/payment gates), `calculation_service`, `journal_service`, `document_service`, `organisation_service`, settings profiles | No browser UI E2E (no Chromium in the sandbox). UI claims are limited to HTTP-level probes of the web host. |
| Checked IRAS rules against iras.gov.sg pages (§5.3) | Cross-**user** tenant isolation not tested: registering a 2nd user needs an emailed link I cannot read. I tested cross-**org** isolation (same user, different tenants) and random-org access instead. |
| | Post-incident MFA-dependent paths (filing F7, IGDS toggle, role grants) could not be driven to completion once the factor was lost; those are labelled Reasoned. |

Confidence tags: **V** Verified (executed/observed) · **R** Reasoned (code inspection) · **A** Assumed · **U** Unverifiable here.

---

## 1. Executive summary

LedgerSG's core accounting/GST engine is, in my testing, **correct and well-defended**: all 9 F5 boxes I checked matched an independent oracle; the filed-period lock, re-file refusal, future-dated-payment refusal, Reg-11 tax-invoice address rule, pre-registration GST refusal, JWT tamper/`alg=none` refusal, tenant isolation and the full TOTP/recovery/step-up lifecycle all behaved as documented.

The risk is concentrated in **how the live mirror is deployed** and in a **small set of unfixed functional/compliance gaps** that the repo's own status text ("every actionable row … closed") overstates.

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | 1 | A3-C01 |
| **High** | 2 | A3-H01, A3-H02 |
| **Medium** | 6 | A3-M01 … A3-M06 |
| **Low** | 6 | A3-L01 … A3-L06 |
| **Informational** | 5 | A3-I01 … A3-I05 |

**Top actions (in order):**
1. **Rotate `SECRET_KEY` on the live API now** (A3-C01) — my own live access token verifies against the key published in the repo. One env var + restart; the production profile already has a boot gate (`production.py` H-06) — the live host simply doesn't run it.
2. Run the mirror under the production settings profile / production Next build, behind Cloudflare Access (A3-H01), and stop publishing a working Owner password (A3-H02).
3. Fix the two small functional defects that are real regardless of posture: `DocumentSummaryView` totals (A3-M01) and the manual-journal guard blocking Share Capital (A3-M02).
4. Restore the demo account (§0.1).

**Prior-report reconciliation (§7):** of the rows in the six `2026-12-14` reports, the **code-level rows the repo says it closed are mostly genuinely closed** (verified live or at source), but **the repo's blanket "every actionable row closed" claim is not accurate**: at least 8 substantive rows remain Open or Partial (UEN oracle, IGDS evidence, payment reconciliation, `IntegrityError` mis-mapping, optional MFA/four-eyes, the Share-Capital journal regression, HTML errors under DEBUG, resolver-argument trust), and the posture family is Open by explicit owner decision.

---

## 2. Architecture as understood (docs + code)

- **Web:** Next.js 16 / React 19 / Tailwind v4 SPA (`apps/web`), Playwright + Vitest.
- **API:** Django 6 + DRF (`apps/backend`), SimpleJWT HS256, Celery/Redis, **SQL-first** PostgreSQL 17 schema (`database_schema.sql`, 42 objects / 141 RLS policies, FORCE-RLS, non-superuser serving role `ledgersg_app`), multi-tenancy by `org_id` + RLS GUC.
- **Mirror topology (docker/README, env_settings_explained):** four containers `z_sandbox_{db,redis,api,web}` from `docker-compose-z-dev-sandbox.yml`, **`config.settings.development`**, Cloudflare Tunnel with two hostnames (web → :3000, api → :8000). Secrets are the documented dev values (`Z_SANDBOX_SECRET_KEY`, DB/Redis passwords).
- **Control boundaries that matter here:** step-up window is session-lineage (`sid`) bound; two scopes (`filing`, `role_grants`) are stamped; filing = operator self-attestation (myTax submission is manual — ADR-P154).

---

## 3. Findings (this round) — ordered by severity

### A3-C01 — CRITICAL · Live API signs JWTs with a secret that is published in the repository
- **Evidence (V):** I took the access token issued to me by `POST /api/v1/auth/login/` and recomputed `HMAC-SHA256(header.payload)` offline with the `Z_SANDBOX_SECRET_KEY` value printed in `docker/env_settings_explained.md` / `docker/z_sandbox_last_refresh_summary.md`. **The signature matched** (harness T07). `ALGORITHM=HS256`, `SIGNING_KEY = SECRET_KEY` (`base.py:349-350`); the compose passes that same value to the API container.
- **Impact:** anyone who reads the repo can mint a syntactically valid access token for any `user_id` they know. Mitigations that *may* limit it (**U** — I intentionally did not forge a token): a server-side `sid` lineage/blacklist check, `IsOrgMember` membership checks, step-up for sensitive actions. The demo Owner's UUID is returned to anyone holding its password. Regardless, signing-key disclosure collapses the authentication boundary and is Critical by the severity taxonomy. (Independently flagged as `LSG7-C01` in `…_2026-12-15_1.md`; this round upgrades it from Reasoned to **Verified**.)
- **Fix:** generate a ≥50-char random `SECRET_KEY`, inject via env/secret store (never in docs), restart (invalidates all tokens). Replace the literal in the two docs with `<generated>`. Optionally move to asymmetric signing so the verifier never holds the signer.

### A3-H01 — HIGH · Internet-facing mirror runs the development stack (carried from LSG-01 / H-01 / R10-H1; re-verified)
| Probe | Result |
|---|---|
| `GET /api/v1/does-not-exist/` | **Django DEBUG HTML 404 with URLconf disclosure** (T03, V) |
| `GET /api/v1/not-a-uuid/gst/returns/` | same DEBUG HTML (V) |
| `GET https://ledgersg.jesspete.shop/` | `307` whose HTML body contains the **Next dev-server error payload with container paths (`/app/.next/dev/…`)**, the Turbopack HMR client and `next-devtools` bundles (V) |
| Login throttle | **14 rapid failed logins → 14×`401`, no `429`** (prod default is `10/minute`; dev profile raises it) (V) |
| Cookies | `refresh_token` and `session_hint` have **no `Secure`** (`secure=not settings.DEBUG`, `_refresh_cookie.py:64,77`) (V) |
| Token lifetime | access 3600 s (dev) vs 900 s prod default (V) |
| Web CSP | `script-src 'self' 'unsafe-eval' 'unsafe-inline'` (dev build requirement) (V) |
| API `Strict-Transport-Security` | absent from API responses (Cloudflare may add at edge; not observed) (V) |
- **Note on owner posture:** the repo declares this family "IGNORED per the owner's standing instruction". That is a legitimate risk-acceptance for a throw-away demo, but it is **not** a fix: with A3-C01 + A3-H02 the demo is now a fully compromised surface, and Owner-role data in it is public. If anything real is ever put behind these hostnames, this is a release blocker.
- **Fix:** `DJANGO_SETTINGS_MODULE=config.settings.production` (+ the E098/E099 boot gates), `next build && next start` image, `TRUSTED_PROXIES` for Cloudflare, Cloudflare Access on both hostnames (documented in `docker/readme_cloudflare_tunnel_config.md` but not applied).

### A3-H02 — HIGH · Published Owner credential (`demo1234pass`) — and any holder can lock the owner out
- **Evidence (V):** the supplied credential logs in; Owner of *Ledger Demo Pte Ltd* and of a second scratch org. Password-only enrolment (`POST /auth/mfa/` + `/confirm/`) succeeded with no email verification or approval, which is how I (inadvertently) locked the account (§0.1).
- **Impact:** public takeover/denial-of-service of the demo tenant; with A3-C01, tokens can be minted without the password at all.
- **Fix:** rotate; gate the tunnel with Access; for a public demo, seed a **read-only Viewer** account and keep Owner credentials out of the repo; add an operator-only "disarm" management command alongside `mfa_unlock_totp_device` so a lost factor is recoverable without raw SQL.

### A3-M01 — MEDIUM · Document summary mis-states "outstanding" and "overdue" (new, **functional bug**, Verified live)
- **Evidence (V):** demo org: 11 approved sales invoices totalling S$1,635.00 and one approved sales credit note of S$218.00. `GET …/invoicing/documents/summary/` → `total_outstanding: "1853.00"` (= 1,635 **+** 218), `overdue_count: 12`. The correct net receivable is **S$1,417.00**, and a credit note is not "overdue".
- **Root cause (R→V):** `invoicing/views.py:585-597` sums `total_incl` over *all* document types in the outstanding statuses with no sign and no AR/AP split, and counts credit notes in `overdue_count`. (The P89 N+1 rewrite preserved the "byte-identical" arithmetic, so the existing summary suite pins the defect.)
- **Impact:** a headline dashboard figure shown to owners overstates receivables by 2× the credit-note value and would also add payables into "outstanding".
- **Fix:** restrict to invoice/debit-note types, subtract credit notes (or exclude and report separately), split AR vs AP, exclude credit notes from overdue; add a regression test with one credit note + one purchase invoice.

### A3-M02 — MEDIUM · Manual-journal guard blocks the seeded Share Capital account (carried R10-M2 / LSG7-M07; **still open**, Verified live)
- **Evidence (V):** scratch org, `POST …/journal-entries/entries/` `source_type=MANUAL`: DR 6000 / CR **3000 Share Capital / Owner's Equity** → `400 system_control_account`; same entry to non-system equity 3300 → `201`; CR 3100 Retained Earnings → `400` (the latter is intended). Source: `journal_service.py:~258` filters `Q(is_system=True) | Q(is_control=True)`; the seed marks 3000 `is_system=True`.
- **Impact:** a company cannot book its opening/issued capital by journal — a fundamental first-day accounting action — and the P208 fix for the GST-control forgery (which is **verified working**: control accounts refused) over-reaches.
- **Fix:** guard on `is_control` (+ an explicit allow-list for `3000`/opening-balance), not `is_system`; or provide a sanctioned opening-balance endpoint.

### A3-M03 — MEDIUM · GST payment evidence is one-shot and unreconciled (carried LSG-05 / M-01 / R10-M3; Verified live)
- **Evidence (V):** filed return with net GST S$45.00 → `POST …/pay/` `payment_amount: 0.01` → `200 "Payment recorded"`; the second call with the S$44.99 remainder → `400 "one payment per return"`. The return now permanently carries `payment_amount 0.01` as its sole settlement evidence. (Date half *is* fixed: future date → `400 future_dated_payment`, zero → `400`.)
- **Impact:** under-/part-payments and instalments are unrepresentable; settlement records can mislead an auditor.
- **Fix:** append-only payment allocations with outstanding/overpaid states (the repo has registered this as a dedicated ADR/schema wave — still outstanding).

### A3-M04 — MEDIUM · UEN uniqueness is global and discloses existence (carried LSG-03 / M-02 / R10-L3; Verified live)
- **Evidence (V):** an authenticated user creating an org with another tenant's UEN (`202612345D`, the demo org) receives `400 {"uen": "An organisation with this UEN already exists."}`.
- **Impact:** existence oracle and squatting (first claimant owns a real company's UEN). Mitigant: registration requires an emailed verification link (observed: `register` is non-enumerating and unverified accounts cannot log in).
- **Fix:** make UEN non-unique-per-claim or require ownership proof (ACRA/Corppass or document) before it is globally reserved; return a neutral rate-limited message.

### A3-M05 — MEDIUM · `igds_approved` is an evidence-free self-declaration (carried LSG-04 / M-03)
- **Evidence (R):** `OrganisationSettingsSerializer.igds_approved` is a plain `BooleanField` (`serializers/organisation.py:422`); toggling opens F5 Boxes 18–21 and forces MONTHLY. IRAS requires Comptroller approval. Live toggle not executed (post-incident step-up gate blocked it — itself evidence the `gst_settings` step-up works for MFA-armed users).
- **Fix:** store approval reference + effective date + attestation (+ audit), label "declared, not IRAS-verified".

### A3-M06 — MEDIUM · Filing governance defaults: a sole, factor-less Owner can file straight from `COMPUTED` with any reference string (LSG-06 / LSG-10 / M-04 — partially mitigated)
- **Evidence (V):** with no MFA armed, I `POST`ed `…/file/` `{"filing_reference": "AUDIT-REF-0001"}` on a `COMPUTED` (never `REVIEWED`) return → `200 FILED`, recorded as `iras_confirmation`. Mitigations observed (R/V): four-eyes is **auto-enforced when ≥2 members hold `can_file_gst`** (`return_service.py:1479-1483`); once MFA is armed, filing demands a `filing`-stamped step-up (V: F7 file → `403 mfa_step_up_required`, `scope: filing`); a filed return cannot be re-filed (V).
- **Remaining gap:** single-filer orgs and not-yet-enrolled privileged users (14-day grace) can self-file with no second control; `filing_reference` has no plausibility check. `FILED` is, by design (ADR-P154), a declaration — the receipt copy says so (R).
- **Fix:** default four-eyes ON for orgs with an Owner who is also the only filer **or** require MFA enrolment at org creation for privileged roles; show the policy posture on the filing screen.

### Low

| ID | Finding | Evidence |
|---|---|---|
| **A3-L01** | **Credit note can be issued and approved against a DRAFT (unapproved) original.** `_validate_credit_note_reference` rejects only `VOID` originals (`document_service.py:~990`). | V: CN created against a DRAFT invoice → approved `200`. Fix: require the original to be `APPROVED`+. |
| **A3-L02** | **Arming MFA does not revoke pre-existing sessions.** An access token minted before enrolment still authenticated (`GET /auth/mfa/` → 200) after the factor was enabled; deactivation *does* blacklist all tokens (`mfa_service.py:655`). | V (access token). Refresh-token behaviour not tested. Fix: blacklist other sessions at confirm. |
| **A3-L03** | **`IntegrityError` → "UEN already exists" for every constraint** on org create/update (`organisation_service.py:92,399`; `views/organisations.py:467`). | R (carried LSG-07). Any other unique/check violation is mis-reported. Fix: inspect `exc.__cause__.diag.constraint_name`. |
| **A3-L04** | **MFA-policy resolver `core.resolve_enforced_mfa_bindings(p_user_id)` trusts its argument** and the test suite lacks a mismatched-user case (carried LSG-09 / R10-L1). | R: grep of `test_mfa_policy_resolver_p207.py` finds no mismatched-argument row. |
| **A3-L05** | **Only 2 of 12 step-up scopes are stamped** (`STEP_UP_STAMPED_SCOPES = {filing, role_grants}`, `mfa_service.py:~965`): one fresh code opens `gst_payment`, `gst_amend`, `exports`, `mfa_deactivate`, etc. (carried R10-L2). | V (source). Design trade-off; document or stamp the money-moving scopes. |
| **A3-L06** | **Security notifications are inert on the live host:** dev profile `EMAIL_BACKEND = console` (`development.py:58`) — lock/disable/recovery-use mails are written to the container log, not delivered (carried R10-L5). | V (source). |

### Informational
- **A3-I01** `GET /health/` exposes full `build_sha` and a static `version: "1.0.0"` (unauthenticated) — useful provenance, minor fingerprinting.
- **A3-I02** `mfa_required` vs `invalid_credentials` after a *correct* password confirms password validity (V; honest-UX trade-off documented as P194).
- **A3-I03** Registering a GST number such as `M90345678K` is accepted with no checksum/lookup (format-only; parked R9-L6).
- **A3-I04** The status "manifest" JSON stores a ≈20 KB single-line narrative `note`; CHANGELOG entries are multi-thousand-character paragraphs; 500 KB README. The truth-corpus gate keeps *numbers* aligned (V: README/CLAUDE/AGENTS/PAD all contain 3791 and none contain 3777), but readability for a human reviewer is poor.
- **A3-I05** The tunnel doc's "reload bounces to /login" limitation appears addressed: `session_hint` now carries `Domain=jesspete.shop` (V header). Browser reload not tested.

---

## 4. MFA deep-dive

### 4.1 Live lifecycle result (all Verified; demo account, harness `M-*`)
| # | Scenario | Expected | Observed |
|---|---|---|---|
| M-01 | enrol with wrong password | refuse | `400 invalid_credentials` ✅ |
| M-02 | enrol | secret + `otpauth://` URI | ✅ (secret shown once) |
| M-03 | status after enrol | `pending` | ✅ |
| M-04 | confirm with wrong code | refuse | `400 invalid_totp` ✅ |
| M-05 | confirm with valid TOTP | activate + recovery codes | `200`, **8 recovery codes, 32 chars each** ✅ |
| M-06 | password-only login | gated | `401 mfa_required` ✅ |
| M-07 | login wrong TOTP | refuse | `401 invalid_totp` ✅ |
| M-08 | login valid TOTP | 200 | ✅ |
| M-09 | **replay** same TOTP code | refuse | `401 invalid_totp` ✅ (atomic counter pin works) |
| M-10 / M-11 | recovery code login / **reuse** | once only | `200` then `401` ✅ |
| M-12 | step-up scope `filing` | 5-min window | `200` + expiry ✅ |
| M-13 / M-14 | bogus scope / malformed code | typed 400 | `invalid_step_up_scope` / `400` ✅ |
| — | `mfa_deactivate` without step-up | 403 gate | `403 mfa_step_up_required` (ttl 300, scope `mfa_deactivate`) ✅ |
| — | filing an F7 after arming, no stamped window | 403 gate | `403 mfa_step_up_required`, `scope: filing` ✅ |
| M-15 | cleanup | disarm | ❌ **harness failure — see §0.1** |

### 4.2 Source assessment (R)
Strengths: Fernet-sealed secret (`unseal(device.secret)`), password re-auth for enrol/confirm/disable via the lockout-aware verifier, `FOR UPDATE` device row serialising step-up writes, anti-replay counter, single-use recovery codes, escalating lock ladder (15 min → 1 h → 24 h; 10th lock caps), `sid`-bound step-up (a token with no `sid` is refused — fail-closed), scope registry validated server-side, `mfa_deactivate` itself gated (P190), revoke-all-tokens on disarm, org-policy resolver as a narrow `SECURITY DEFINER` function.

Gaps: A3-L02 (arming doesn't revoke other sessions), A3-L04 (resolver argument trust), A3-L05 (2/12 scopes stamped), A3-L06 (notifications inert on live), A3-H02 (no operator **disarm** command; only lockout-clear), and the *optional-by-default* posture for non-privileged users (A3-M06).

---

## 5. GST return (F5/F7/F8) deep-dive

### 5.1 Independent oracle — scratch org, GST-registered 2026-01-01, QUARTERLY (Verified)
Inputs (all approved): SR sale 1,000.00 · ZR sale 500.00 · ES sale 200.00 · SR credit note 100.00 · TX purchase 400.00 · **BL (blocked) purchase 100.00**.

| Box | Oracle | LedgerSG | |
|---|---:|---:|---|
| 1 std-rated | 900.00 | 900.00 | ✅ (credit note netted) |
| 2 zero-rated | 500.00 | 500.00 | ✅ |
| 3 exempt | 200.00 | 200.00 | ✅ |
| 4 total supplies | 1,600.00 | 1,600.00 | ✅ |
| 5 taxable purchases | 400.00 | 400.00 | ✅ (BL excluded) |
| 6 output tax | 81.00 | 81.00 | ✅ |
| 7 input tax | 36.00 | 36.00 | ✅ (BL denied) |
| 8 net GST | 45.00 | 45.00 | ✅ |
| 13 revenue | 1,600.00 | 1,600.00 | ✅ |

Also on the demo org: Jan-2026 return (10×S$50 + S$1,000 − S$200 CN) → Box 1 **1,300**, Box 6 **117.00** — matches my hand computation from the 12 documents ✅.

### 5.2 Regulatory checks against primary sources
| Rule (source) | Result |
|---|---|
| Box 5 **excludes** purchases where input tax is disallowed (Reg 26/27) — iras.gov.sg *Completing GST returns* | ✅ `BL` code has no F5 purchase box. *(I initially suspected this was a bug; the IRAS page confirms it is correct — not a finding.)* |
| Boxes 6 & 7 carry cents; **other boxes whole dollars, cents dropped** (IRAS: rounding instead of dropping is an F7-worthy error) | ✅ `filing_amounts` truncates (`ROUND_DOWN`): Box 1 `900`, Box 6 `81.00` |
| Quarterly filing due one month after period end | ✅ 31 Mar → 30 Apr |
| No GST before registration date | ✅ invoice dated 2025-12-20 refused: "Cannot charge GST before the GST registration date" |
| Reg 11 simplified-vs-full tax invoice (> S$1,000 needs customer address) | ✅ approval refused until contact address added |
| Filed period is locked to new/void documents and manual journals; corrections via F7/amend | ✅ approve and void inside a FILED period both `400 GST-locked` |
| Filed return cannot be re-filed; only FILED can be amended | ✅ `return_already_filed`, `Only filed returns can be amended` |
| Late filing | Observed `filed_late: true, days_late: 229` flag only; no penalty computation (outside product scope — informational) |
| F7 request (14-day lifecycle) | `request-f7` is idempotent while an F7 is open (V); **successive amendments after a *filed* F7 could not be tested** (MFA gate after the incident) — carried M-01 stays **Not re-verified** |
| F8 retained-asset/ deemed-supply gating | Not re-tested (carried M-02: **Not re-verified**) |
| GST payment evidence | A3-M03 |
| IGDS evidence | A3-M05 |

### 5.3 Primary sources consulted
IRAS *Completing GST returns (F5/F8)* and *Conditions for claiming input tax* (iras.gov.sg, accessed during this run). Web-search snippets, not the IRAS PDFs, were my access path — treat the rounding wording as **Reasoned-from-snippet** and confirm against the current IRAS form guide before relying on it.

---

## 6. Live E2E scenario log (UTC 2026-12-14 23:17–23:40)

| ID | Scenario | Result |
|---|---|---|
| T01 | API health | ✅ `healthy`, DB connected, `build_sha 508d838c` |
| T02/T04 | Unauthenticated access to `/auth/me/` and org-scoped route | ✅ `401` typed envelope |
| T03 | Unknown route format | ❌ DEBUG HTML (A3-H01) |
| T05 | CORS preflight from `https://evil.example` | ✅ no ACAO; legit origin allowed with credentials |
| T06 | Demo login | ✅ 200; cookies lack `Secure` ❌ |
| T07 | Token signature vs repo-published key | ❌ **matches** (A3-C01) |
| T08–T11 | `me`, organisations (2 orgs, Owner), MFA status, sessions | ✅ |
| A-tamper / A-none | Tampered signature; `alg=none` token | ✅ both `401` |
| U04 | Login error parity known vs unknown user | ✅ identical body (~1 s each, no obvious timing oracle) |
| U01/U02 | Register (non-enumerating message), weak password | ✅ / ✅ `400` |
| U03 | Create GST-registered org | ✅ 201 |
| X-idor1/2 | Demo doc & return IDs addressed via scratch-org path | ✅ `404` |
| X-rand | Random org UUID | ✅ `403 unauthorized_org_access` |
| X-bad | Malformed org id | ⚠️ DEBUG HTML 404 |
| Docs | Reg-date gate, Reg-11 address, approve/void lock, F5 oracle ×9, file, re-file, pay-future/zero/nominal, amend | see §5 |
| J | Manual journal: 2600/3100 refused ✅; 3000 refused ❌ (A3-M02); 3300 allowed ✅ | |
| RL-01 | 14 failed logins/min | ⚠️ no throttle (A3-H01) |
| UEN-01 | Duplicate UEN | ❌ existence oracle (A3-M04) |
| W-01/W-02 | Web host serves dev build; CSP `unsafe-eval` | ❌ / ⚠️ |
| M-* | MFA lifecycle | §4 (cleanup ❌) |

---

## 7. Prior-report resolution matrix (`2026-12-14_1` … `_6`)

Legend — **Resolved** (closed, evidence below) · **Partial** · **Open** · **Design** (accepted boundary) · **N/R** (not re-verified). Evidence tag in brackets.

### 7.1 `_1` (LSG-01 … LSG-11)
| ID | Status | Evidence |
|---|---|---|
| LSG-01 dev stack public | **Open** | [V] A3-H01 |
| LSG-02 published Owner credential | **Open** | [V] A3-H02 |
| LSG-03 UEN squat/oracle | **Open** | [V] A3-M04 |
| LSG-04 IGDS evidence-free | **Open** | [R] A3-M05 |
| LSG-05 payment unreconciled | **Open** (date half Resolved) | [V] A3-M03 |
| LSG-06 four-eyes/MFA optional | **Partial** | [V/R] A3-M06 |
| LSG-07 every IntegrityError → UEN | **Open** | [R] A3-L03 |
| LSG-08 status-doc contradictions | **Resolved** | [V] manifest 3791/1314/86/5191 appears in README, CLAUDE, AGENTS, PAD; no `3777` residue; gate `test_truth_corpus_payment_bounds_p216.py` exists (**not run by me**) |
| LSG-09 resolver test misses mismatched arg | **Open** | [R] A3-L04 |
| LSG-10 FILED = self-declaration | **Design** | [V] arbitrary reference accepted; declaration block present on the return |
| LSG-11 suites not independently run | **Partly superseded** | live E2E now executed; repo suites still **not run** by me |

### 7.2 `_2`
H-01 **Open** · H-02 **Open** · M-01 (=LSG-05) **Open** · M-02 (=LSG-03) **Open** · M-03 (=LSG-04) **Open** · M-04 (=LSG-06) **Partial** · **M-05 manual-journal forgery: Resolved** [V: 2600/3100 refused; but regression A3-M02] · L-01 DEBUG-HTML errors **Open** [V] · L-02 **Open** · L-03 **Open** [R] · L-04 docs drift **Resolved** [V] · L-05 Box 18–20 whole-dollar **Resolved** [R: P216 `_WHOLE_DOLLAR_BOXES` extended; list head read] · L-06 reg-date/frequency edge **N/R** · I-01 **Design** · I-02 info · I-03 **Open** [V] · I-04 static `version` **Open** [V].

### 7.3 `_3` and `_5` (R10-H1, R10-M1, R10-L1…L3 + their inherited 2026-12-13 matrices)
`_5` is a near-duplicate of `_3` — `diff` shows they differ only in the reconciliation-summary paragraphs (counts/wording), not findings. Rows: R10-H1 **Open** [V] · **R10-M1 (JSON error envelope unreachable under DEBUG=True) Open** [V: T03] · R10-L1 `mfa_required` oracle **Design/Open** [V] · **R10-L2 repr leaks Resolved** [V: zero `!r}` occurrences remain in `return_service.py`] · R10-L3 docs drift **Resolved** [V]. The inherited F-xx / R9-xx / R8-xx rows collapse onto the LSG rows above; posture rows (F-04, F-05, R9-H1/H2, R8-H1/H2) are **Open**; code rows I sampled (non-IGDS Box 19/21, Box-13 variance, payment date, period-create, frequency transition, error envelopes in non-DEBUG) — payment date and period-lock/lock-after-file/re-file behaviours **Resolved** [V]; the others **Resolved [R]** (closure tests exist, not re-run).

### 7.4 `_4` (H-01/02, M-01…06, L-01…05)
H-01/02 **Open** · M-01 F7 successive amendments **N/R** (open F7 idempotent [V]; post-filed-F7 untested) · M-02 F8 retained-asset gating **N/R** · M-03 **Open** · M-04 **Open** · M-05 **Open** · M-06 **Partial** · L-01 **Open** · L-02 resolver arg **Open [R]** · L-03 operator-unlock-without-audit **N/R** (docstring + `AuditEventLog.emit` at line 159 present; atomicity not re-read) · L-04 **Resolved** · L-05 Box 18–20 cents **Resolved [R]**.

### 7.5 `_6` (R10-H1, M1…M3, L1…L6)
H1 **Open** · **M1 published password + armed MFA ⇒ lock-out: Open and now empirically reproduced** (§0.1) · **M2 manual-journal guard blocks seeded equity: Open** [V] · M3 payment evidence **Partial** (date ✅ [V], amount ❌ [V]) · L1 resolver trust **Open [R]** · L2 2/12 scopes stamped **Open [V source]** · L3 UEN oracle **Open [V]** · L4 four-eyes opt-in **Partial** · L5 notifications inert on live **Open [V source]** · L6 status drift **Resolved [V]**.

### 7.6 Roll-up and assessment of the repo's own claim
Approximate counts — IDs overlap across the six reports (e.g. `_2` M-01 ≡ `_1` LSG-05), so rows are de-duplicated by substance, not by ID:

| Status | Rows (distinct, approx.) |
|---|---:|
| Resolved | 11 |
| Partial | 4 |
| Open (code / functional / compliance) | 9 |
| Open (deployment posture family, owner-accepted) | 3 |
| Design / accepted boundary | 4 |
| Not re-verified | 5 |

The P216 changelog entry and `docker/README` assert that every actionable row is closed and the posture family is intentionally ignored. **Accurate for what P216 itself lists** (four residuals — truth-corpus, repr leaks, whole-dollar boxes, payment-date bound — all confirmed), **but too strong as a blanket claim**: UEN oracle, IGDS evidence, `IntegrityError` mapping, resolver trust, Share-Capital journal block and optional four-eyes were neither fixed nor (in the portions I read) registered as accepted residuals. The payment-reconciliation redesign *is* explicitly registered. I only read the head of the CHANGELOG; if a register elsewhere accepts the others, the status above becomes "Design", not "Resolved".

*Out of scope but cross-checked:* two newer reports (`…_2026-12-15_1/_2`) exist. Their `LSG7-C01` (published JWT key) is confirmed Verified here; `LSG7-M07` (journal guard) is confirmed Verified here.

---

## 8. Review dimensions (Mode C coverage)

| Dimension | Result |
|---|---|
| Correctness | A3-M01, A3-M02, A3-L01; GST arithmetic correct |
| Security | A3-C01/H01/H02; A3-L02/L04/L05/L06; authn tamper/IDOR/CORS controls hold |
| Data integrity | Period locks, single-payment `UPDATE … WHERE paid_at IS NULL` guard, row-locked filing — hold; A3-M03 |
| Error handling | A3-L03; DEBUG HTML (A3-H01); typed JSON envelopes otherwise consistent |
| Performance | N+1 batching visible (P89); unaffected by findings; no load test run |
| Testing | Repo claims 3791/1314/86; **not run by me**; gaps: A3-M01 pinned the bug, A3-L04 |
| Maintainability | A3-I04 |
| Consistency / Dependencies | Repo reports pip-audit/npm audit clean (P212) — **not re-run** |

**Pre-mortem for the live mirror:** token minting via the published key → data exposure/modification of the demo tenant; account lock-out by any password holder (already occurred); DEBUG pages leaking internals; unthrottled password guessing. None require sophisticated access.

---

## 9. Prioritised remediation

| # | Action | Fixes | Effort |
|---|---|---|---|
| 1 | Rotate `SECRET_KEY`; scrub literal from docs | A3-C01 | minutes |
| 2 | Production settings + `next start` image + Cloudflare Access | A3-H01 | hours |
| 3 | Rotate/remove Owner credential; Viewer-only public demo; add `mfa_disarm` operator command | A3-H02 | hours |
| 4 | Fix `DocumentSummaryView` (types, sign, AR/AP) + RED test | A3-M01 | 1–2 h |
| 5 | Guard on `is_control`, allow opening-balance to 3000 | A3-M02 | 1–2 h |
| 6 | Payment allocations (ADR + schema rung) | A3-M03 | wave |
| 7 | UEN ownership proof / neutral errors; IGDS evidence fields | A3-M04/M05 | wave |
| 8 | Four-eyes default for single-filer orgs; MFA at creation for privileged roles | A3-M06 | wave |
| 9 | Low rows (credit-note original status, session revoke on arm, constraint-name mapping, resolver binding + test, stamp money scopes, real SMTP on live) | A3-L01…L06 | days |

**Acceptance evidence to re-run after fixes** (all from this harness): T03 → JSON 404; T07 → signature mismatch; RL-01 → `429` by request 11; cookie `Secure`; summary endpoint returns 1,417.00 on the demo org; 3000 journal accepted; S$0.01 payment against S$45.00 refused/`PARTIALLY_PAID`.

---

## 10. Reproduction notes (no secrets beyond the credential you supplied)

```bash
# A3-C01 — offline, against a token issued to you (no request to the server)
python3 - <<'PY'
import hmac,hashlib,base64,sys
tok=sys.argv[1] if len(sys.argv)>1 else input("access token: ")
key=input("published SECRET_KEY (see docker/env_settings_explained.md): ").encode()
h,p,s=tok.split(".")
calc=base64.urlsafe_b64encode(hmac.new(key,f"{h}.{p}".encode(),hashlib.sha256).digest()).rstrip(b"=").decode()
print("signature matches published key:",calc==s)
PY
# A3-H01
curl -s https://ledgersg-api.jesspete.shop/api/v1/does-not-exist/ | grep -c URLconf
# A3-M01 (after login) GET /api/v1/<org>/invoicing/documents/summary/   → total_outstanding 1853.00 vs 1417.00 expected
```

## 11. Final determination

- **Engine quality (F5 arithmetic, locks, MFA lifecycle, tenant isolation): strong; verified live.**
- **Release posture of the public mirror: not acceptable for anything beyond a disposable demo** — Critical key exposure plus two Highs, all deployment-level and cheap to fix.
- **Genuine product defects to schedule:** A3-M01, A3-M02 (small), then the compliance-depth rows (A3-M03…M06).
- **Hand-off:** (1) restore the demo account (§0.1), (2) delete or keep the labelled scratch residue (§0.2), (3) re-run the harness after remediation, (4) have someone with Docker run the repo's own suites — I could not. No repository file was changed by this audit; this report is the only deliverable.
