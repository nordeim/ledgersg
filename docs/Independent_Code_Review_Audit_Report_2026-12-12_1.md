# LedgerSG — Code Review, Regulatory Audit & Live E2E Validation Report

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` @ `189b1cf9` (main, 2026-12-12 05:21 +0800) |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/health/` (API) |
| **Audit mode** | Mode C (audit/review) + live black-box E2E. No code in the target repo was modified. |
| **Focus** | MFA/TOTP implementation, GST F5 return implementation, regulatory (IRAS) alignment |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered review pipeline, native-CLI fallback protocol), `security-and-hardening` (OWASP lens), `webapp-testing-journey` (journey-style testing), `code-quality-standards` (six-axis review) |
| **Date of live testing** | 2026-12-11 21:44 → 22:10 UTC |

---

## 0. How to read this report (honesty ledger)

Every non-trivial claim carries a confidence tag: **Verified** (I executed it and observed the result), **Reasoned** (inferred from code I read, not executed), **Assumed**, **Unverifiable** (the environment cannot check it).

**What I did not do — read before relying on this report:**

1. **I did not read the 1.6 MB of project docs line-by-line.** The six named docs total ~1.66 MB (`CLAUDE.md` 223 KB, `README.md` 474 KB, `DEPLOYMENT.md` 399 KB, `API_CLI_Usage_Guide.md` 381 KB, `AGENTS.md` 95 KB, `Project_Architecture_Document.md` 93 KB). That cannot be done responsibly in this session. I read `AGENTS.md` (PAD) headings, executive summary, principles and architecture sections, and used targeted greps and reads of the others. The docker docs (`docker/README.md` §External access/Cloudflare, `env_settings_explained.md`, `z-sandbox-tests-execution_SKILL.md` head, start-log greps) were read for the topology and tunnel facts.
2. **I did not run the project's own test suites** (3,200 pytest / 1,237 vitest / 86 Playwright). They need Postgres 17 + Redis + a Docker mirror that this sandbox does not have. Test-count claims in the repo are therefore **Unverifiable here**.
3. **No real browser was available** (no Chromium/Playwright). The "E2E" was driven at the HTTP/API level against the live public URLs, plus HTTP-level probes of the web front-end. UI behaviours (forms, modals, reload-bounce, a11y) are **not** browser-verified by me.
4. Source review was targeted, not exhaustive: `mfa_service.py` (full), `mfa_crypto.py` (full), login path in `auth_service.py`, `return_service.py` (create periods, `generate_f5`, `file_return` head), `calculation_service.py` (line GST + F5 box query + box finalisation), schema seed excerpts, exception handler, rate-limit module header. The other ~95% of ~6,900 files was not reviewed.

---

## 1. Executive summary

LedgerSG is a mature, unusually heavily self-audited Django 6 / DRF / PostgreSQL (RLS) / Next.js 16 platform. In live testing, **its core accounting and GST arithmetic was correct, tenant isolation held, and the MFA design behaved as documented** on nearly every probe. The problems I found are concentrated in (a) a real GST period-modelling defect, (b) the *deployment posture* of the live public instance, and (c) a few places where documented security claims are stronger than the observed behaviour.

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **3** | H-1 overlapping GST periods · H-2 dev-mode stack exposed on the public internet · H-3 published Owner credentials live |
| **Medium** | **4** | M-1 unhandled not-found → HTTP 500 on write endpoints (incl. GST filing) · M-2 `mfa_required` is a password oracle (contradicts docs) · M-3 no cumulative TOTP brute-force cap · M-4 filing lateness not recorded after filing |
| **Low** | **7** | L-1 → L-7 |
| **Informational** | **6** | I-1 → I-6 |

**Top three actions:** (1) add a period-overlap guard and bind `create_return_periods` to `Organisation.gst_filing_frequency` (H-1); (2) before any real data goes behind the tunnel, move the live stack off `config.settings.development` / the Next dev server and rotate or remove the published demo Owner account (H-2, H-3); (3) map `ObjectDoesNotExist` → 404 in the central exception handler (M-1).

**What passed** (all Verified live unless stated): F5 Boxes 1–8 and 13 matched my independent hand-calculation to the cent; credit-note netting; line-level half-up GST rounding; tax-rate-by-date enforcement; GST-registration-date gate; S$1,000 simplified-invoice rule; GST period lock on void/approve after filing; filing-reference required; immutable filed returns; review→file state machine; TOTP replay protection; step-up gating of filing and MFA-disable; device lockout; recovery-code single-use and lock-bypass; cross-tenant isolation on 10 probes; JWT `alg=none` / tampered-payload / refresh-as-access rejection; input-bound validation (negative qty, NUL bytes, overflow, discount > 100).

---

## 2. Project understanding (what I derived from the docs and code)

- **Stack:** Django 6 + DRF (`apps/backend`), PostgreSQL 17 with 7 domain schemas and FORCE-RLS, Redis, Celery; Next.js 16 / React 19 / TanStack Query / Zustand (`apps/web`). **SQL-first**: `database_schema.sql` is the source of truth; all models are `managed = False`; money is `NUMERIC(19,4)`, no floats.
- **Request chain:** JWT auth → `TenantContextMiddleware` sets `SET LOCAL app.current_org_id/user_id` → views are thin → `services/` hold logic. `ATOMIC_REQUESTS=True`; typed domain errors *commit* (intentional, for lockout counters), unexpected exceptions are marked rollback-only.
- **Auth:** access JWT in JS memory; refresh JWT in HttpOnly cookie (`Path=/api/v1/auth/`, SameSite=Lax, `Secure = not DEBUG`), rotation + blacklist; `sid` session-lineage claim.
- **MFA:** opt-in TOTP (pyotp, Fernet-sealed secrets, 8 × 128-bit recovery codes, device lockout, anti-replay counter, 5-minute session-bound step-up window) + WebAuthn passkeys + a per-org MFA policy and a 14-day privileged-role enrolment grace.
- **GST:** tax-code catalogue with rate history (7% → 8% → 9%), `GSTCalculationService` (line-level half-up rounding), `GSTReturnService` (period generation, F5 compute, review, file, amend, F7/F8 helpers), DB CHECKs for box identities, GST period lock on postings.
- **Live topology** (from `docker/README.md`, `env_settings_explained.md`, start log): the "z-dev-sandbox" Docker mirror (db + redis + api + web) running **`config.settings.development`** and the **Next dev server**, published via a Cloudflare Tunnel as two hostnames. This is an explicitly dev/sandbox stack — the docs say so — and it is now internet-reachable. That drives H-2/H-3.

---

## 3. Audit plan (executed)

| Phase | Activity | Method |
|---|---|---|
| A | Orientation | Clone, doc review, architecture mapping |
| B | MFA deep-dive | Read `mfa_service.py`, `mfa_crypto.py`, login gate; threat-model the factor lifecycle; live-test every transition |
| C | GST deep-dive | Read period creation, F5 compute query, filing gates; compare against IRAS guidance (web research); live-test with a hand-computable ledger |
| D | Platform/security sweep | Exception handler, cookies, CSP, rate-limit key, prod boot guards, `npm audit` |
| E | Live E2E | 13 scenario scripts (below), evidence logged, no destructive or load testing |

## 4. E2E scenario plan and results

Test identity: two self-registered accounts (`audit-a-…`, `audit-b-…@example.com`) and their own orgs. No other tenant's data was touched. No load/DoS testing; the only lockout I triggered was on my own test account's MFA device (5 wrong codes).

| # | Scenario (real-world journey) | Result |
|---|---|---|
| S0 | Recon: health, API root, unknown route, CORS preflight from foreign origin, `/admin/`, unauth access, web routes | **Findings** H-2, L-5, I-5 |
| S1 | Register (valid / weak password / duplicate), login, cookie flags | Works; **Findings** L-1, H-2 (cookie) |
| S2 | Create GST-registered Pte Ltd (bad UEN, bad GST no., valid) | Validation works |
| S3 | Chart of accounts (65 accts), tax-code catalogue | **Finding** L-3 |
| S4–S5 | Customer/supplier; sales invoice with SR/ZR/ES + rounding probes; approve; >S$1,000 invoice w/o address; legacy-rate row on 2026 doc; 9% row on 2023 doc | All guards **PASS** |
| S6 | Purchase invoice (TX), denied-input purchase (TX-E), credit note, trial balance | **PASS** (TB Dr = Cr = 2,553.60) |
| S7 | Create quarterly periods, compute F5 | **PASS** boxes; **FAIL** overlap (H-1) |
| S8 | Review → file; missing reference; file as privileged Owner without MFA (inside 14-day grace) | Gates **PASS**; **Finding** M-4 |
| S9 | MFA enrol (wrong pw, wrong code, correct), recovery codes, login gate, oracle comparison | **PASS** functional; **Finding** M-2 |
| S10 | TOTP replay, step-up gate on filing and MFA-disable, fresh-code step-up, file, re-file, regenerate filed | **PASS** |
| S11 | 5 wrong TOTP → lock; valid TOTP while locked; recovery code while locked; recovery reuse; recovery code normalisation | **PASS** as designed; **Finding** M-3 |
| S12 | Tenant isolation/IDOR (10 probes), cross-tenant contact/account/tax-code refs, `alg=none`, tampered JWT, refresh-as-access | **PASS**; **Finding** M-1 (500) |
| S13 | Ghost-ID sweep, GST period lock, 9 input-validation probes, SQLi probe, body size | Mostly **PASS**; **Finding** M-1 |

### 4.1 Independent F5 hand-calculation vs system (Q3 2026, S1/S4–S7, all Verified)

| Document (all SGD) | Net | GST |
|---|---|---|
| Sales: SR 1,000.00 + 100.05 + 0.50 | 1,100.55 | 90.00 + 9.00 (9.0045→9.00) + 0.05 (0.045→0.05, half-up) = 99.05 |
| Sales: ZR export | 500.00 | 0 |
| Sales: ES exempt | 200.00 | 0 |
| Credit note: SR | −100.00 | −9.00 |
| Purchase: TX | 400.00 | 36.00 |
| Purchase: TX-E (input tax denied) | 100.00 | 9.00 (not claimable) |

| Box | Expected | System | Match |
|---|---|---|---|
| 1 Std-rated supplies | 1,000.55 | 1,000.55 | ✔ |
| 2 Zero-rated | 500.00 | 500.00 | ✔ |
| 3 Exempt | 200.00 | 200.00 | ✔ |
| 4 Total supplies | 1,700.55 | 1,700.55 | ✔ |
| 5 Taxable purchases (excl. TX-E) | 400.00 | 400.00 | ✔ |
| 6 Output tax | 90.05 | 90.05 | ✔ |
| 7 Input tax claimed | 36.00 | 36.00 | ✔ |
| 8 Net GST | 54.05 | 54.05 | ✔ |
| 13 Revenue (GL) | 1,700.55 | 1,700.55 | ✔ |
| Filed whole-dollar view (Boxes 1–5, 13) | cents dropped | 1000 / 500 / 200 / 1700 / 400 / 1700 | ✔ |

IRAS's "Completing GST returns (F5/F8)" page (retrieved by web search) says Boxes 6 and 7 are reported to two decimals and *all other boxes omit the cents*; Box 5 covers purchases "for which you can claim GST" plus zero-rated; Box 13 may not be negative. The implementation is consistent with all three. (Confidence: Verified for system behaviour; the IRAS wording is from a search snippet of the IRAS page, not a full read — **Reasoned** for full regulatory equivalence.)

---

## 5. Findings

Ordered by severity. Format: Location · Description · Evidence · Impact · Severity · Fix · Confidence.

### HIGH

#### H-1 — GST return periods may overlap; filing frequency is never consulted (double-reporting risk)
- **Location:** `apps/backend/apps/gst/services/return_service.py::create_return_periods` (≈L327-466); `apps/gst/views.py::GSTReturnListCreateView.post`; `apps/gst/serializers.py::GSTReturnCreateSerializer`; `Organisation.gst_filing_frequency` (`apps/core/models/organisation.py:132`).
- **Description:** The frequency (`MONTHLY|QUARTERLY`) and start date are taken from the *request body*; the organisation's own `gst_filing_frequency` is referenced only by org views/serializers, never by the GST app (grep-confirmed). The only duplicate guard is exact `(org, period_start, period_end)` uniqueness, so an org can hold a quarterly Q4 and monthly Oct/Nov returns simultaneously.
- **Evidence (Verified live):** org holds `2026-07-01→09-30 FILED`, `2026-10-01→10-31 FILED` (monthly), `2026-10-01→12-31 DRAFT` (quarterly), `2026-11-01→11-30 DRAFT`. I filed the October monthly return successfully while the Q4 quarterly return covering October exists.
- **Impact:** The same October supplies/purchases can be computed into two returns. The period lock after the monthly filing would not stop the quarterly compute. This produces mis-statement of Boxes 1–8 and duplicate payment/refund exposure. IRAS assigns one accounting-period pattern per registrant.
- **Severity:** High (incorrect behaviour in a core statutory path). The *double-count end state* was not reproduced (my test documents all sit in Q3); the overlap acceptance itself is Verified.
- **Fix:** (1) In `create_return_periods`, derive frequency from the org (reject a conflicting request); (2) add a DB exclusion constraint: `EXCLUDE USING gist (org_id WITH =, return_type WITH =, daterange(period_start, period_end, '[]') WITH &&)` (needs `btree_gist`); (3) in `generate_f5`/`file_return`, refuse when an overlapping return in `FILED/AMENDED` exists. Regression test: create Q4 then monthly Oct → expect typed 400.
- **Confidence:** Verified (overlap) / Reasoned (double-count).

#### H-2 — The live instance runs the development stack on the public internet
- **Location:** deployment (`docker/docker-compose-z-dev-sandbox.yml`: `DJANGO_SETTINGS_MODULE=config.settings.development`, `DEBUG: "true"`; web = `next dev`).
- **Evidence (all Verified live):**
  | Observation | Source |
  |---|---|
  | Django DEBUG 404 page lists the URLconf (`__debug__/`, route table) for any unknown URL | `GET /api/v1/zzz/` (Accept: text/html) |
  | `Access-Control-Allow-Origin` reflects an arbitrary foreign origin **with** `Access-Control-Allow-Credentials: true` | preflight from `https://evil.example` |
  | Django admin login page is publicly mounted | `GET /admin/` → 200 |
  | Refresh cookie has **no `Secure` flag** (`secure=not settings.DEBUG`) though served over HTTPS | `Set-Cookie: refresh_token=…; HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax` |
  | Web is the Next **dev** server: Turbopack HMR client, React/Next stack frames with `/app/node_modules/...` paths embedded in HTML, `script-src 'unsafe-eval' 'unsafe-inline'` | `GET /` |
  | API CSP is `Content-Security-Policy-Report-Only` | `GET /health/` |
  | Access token 60 min / refresh 30 days (development.py overrides base 15 min / 7 d) | `docker/env_settings_explained.md`, `development.py:123-124` |
  | Rate-limit IP resolution falls back to `REMOTE_ADDR` when `TRUSTED_PROXIES` is empty (default `""`); behind a tunnel every client then shares the proxy's address | `common/ratelimit.py` header, `base.py:485-487` — **Reasoned** (I did not burst-test to avoid disrupting the service) |
- **Impact:** Information disclosure (route map, framework internals); an attack surface (admin) with no need to be public; credentialed-CORS with `Origin` reflection means any website can issue credentialed requests to the API from a victim's browser (the API's own bearer-token + SameSite=Lax design limits the practical blast radius — the refresh endpoint's cookie is not sent cross-site — but the posture is wrong for a host reachable by anyone). The shared-bucket rate-limit (if confirmed) means one client can exhaust register (5/h) / login (10/min) for all users.
- **Severity:** High for an internet-reachable host holding real data; the project's own docs call this a dev mirror, so it is *expected* for a sandbox but must not be left as a public environment with real data.
- **Fix:** Run `config.settings.production` + `next build && next start` behind the tunnel; set `ALLOWED_HOSTS`, exact `CORS_ALLOWED_ORIGINS`, `TRUSTED_PROXIES` (or key limits on `CF-Connecting-IP` after trusting only the tunnel), and block `/admin/` at the tunnel/ingress; adopt single-hostname routing to solve the documented reload-bounce too.
- **Confidence:** Verified (every row except the last, Reasoned).

#### H-3 — Documented Owner credentials work on the public host
- **Evidence (Verified):** `demo@ledgersg.sg` / the password printed in `docker/env_settings_explained.md` (and the bootstrap script defaults) returned HTTP 200 on the public API; `GET /auth/organisations/` returned "Ledger Demo Pte Ltd". I made **no write request** with it. The repo doc itself flags this ("rotate it or gate the tunnel before anything real goes behind it").
- **Impact:** Anyone who reads the public repo owns the demo org and can use it as a platform to probe (and, with the registration endpoint open and email verification not enforced, to host arbitrary content in tenant fields).
- **Severity:** High *if* the instance is used for anything but a throw-away demo.
- **Fix:** Rotate/remove; remove the literal from docs; provision per-session demo accounts or gate the tunnel with Cloudflare Access.
- **Confidence:** Verified.

### MEDIUM

#### M-1 — Not-found on write endpoints returns HTTP 500 (including the GST filing path)
- **Location:** `common/exceptions.py::custom_exception_handler` (maps `LedgerSGException`, `Ratelimited`, then DRF's default handler, which does **not** map Django's `ObjectDoesNotExist`); root causes at ≥29 un-guarded `select_for_update().get(...)` sites, e.g. `apps/invoicing/services/document_service.py:1198` (`void_document`; its docstring promises `ResourceNotFound`), `apps/gst/services/return_service.py` (`generate_f5`, `file_return`, …).
- **Evidence (Verified live, random UUIDs):** `POST …/documents/{ghost}/approve/` → 500; `…/documents/{ghost}/void/` → 500; `POST …/gst/returns/{ghost}/` (generate) → 500; `POST …/gst/returns/{ghost}/file/` → 500. The same IDs on GET endpoints return 404. A cross-tenant attempt (user B voiding user A's document through B's org path) also yields 500 — isolation held (re-reading A's invoice afterwards showed it still `APPROVED` — Verified; the rollback behaviour itself is **Reasoned** from the handler code), but it should be a 404.
- **Impact:** Wrong status codes break clients' error handling (the web client treats 5xx as server failure), pollutes error monitoring with false 5xx, and makes IDOR probing noisy. The 500 branch marks the transaction rollback-only (P13/B-1), so no partial writes — good.
- **Severity:** Medium.
- **Fix:** In the central handler: `if isinstance(exc, ObjectDoesNotExist): return 404 not_found` (log at INFO with the model name); and/or catch `DoesNotExist` in the services listed. Regression tests: one parametrised "ghost id → 404" test over all write endpoints. Fixing at the handler is the single-source change.
- **Confidence:** Verified.

#### M-2 — `mfa_required` reveals that the password is correct (contradicts the documented "no oracle" claim)
- **Location:** `apps/core/services/auth_service.py::login_user` (password verdict → counter reset → MFA gate); claim at `mfa_service.py` module docstring ("``mfa_required`` never leaks the password validity"), `API_CLI_Usage_Guide.md` P136 addendum ("the password verdict is never leaked — no oracle").
- **Evidence (Verified live):** correct password, no code → `401 mfa_required`; wrong password (with or without a junk `totp_code`) → `401 invalid_credentials`; unknown user → `invalid_credentials`.
- **Impact:** An attacker running credential-stuffing learns (a) which pairs are valid and (b) that the account has MFA, with **no** counter charged — the code resets `failed_login_attempts` on each correct password *before* the MFA gate, so the account lock does not accumulate either. This is the common industry behaviour, so exploitability is modest, but the documentation promises otherwise.
- **Severity:** Medium (claim-integrity + credential validation oracle). 
- **Fix:** Either correct the documentation ("`mfa_required` confirms the password; the MFA factor then bounds the attacker") **or** make it truly oracle-free (always demand `totp_code` in the same response shape, or return a uniform `authentication_failed` and use an MFA-challenge token). Also consider a per-account throttle for "correct-password, no-code" responses.
- **Confidence:** Verified.

#### M-3 — TOTP brute-force: the lockout self-clears and there is no cumulative cap
- **Location:** `mfa_service.py::_record_wrong_code` (counter reset to 0 on each lock), `DEVICE_LOCKOUT_THRESHOLD=5`, `DEVICE_LOCKOUT_MINUTES=15`.
- **Description (Reasoned, arithmetic):** a login accepts any of 3 codes (±1 step) → p ≈ 3×10⁻⁶ per guess. Five guesses every 15 minutes = 480/day → ≈ 0.14 % per day, ≈ 4 % per 30 days, **≈ 41 % per year** for an attacker who holds the account password and is never detected. NIST SP 800-63B recommends a cumulative cap on consecutive failures per authenticator (≤ 100), not a window that resets.
- **Mitigations observed:** replay pin, 5-attempt lock, 128-bit recovery codes, audit rows (`ACCOUNT_LOCKED`; MFA lock events — I did not verify whether the user is *notified*).
- **Impact:** Low in practice (needs the password plus a year of unobserved attempts) but the design lacks backoff/escalation and the same lock mechanism is a DoS lever (I-2).
- **Severity:** Medium → Low depending on risk appetite; I classify Medium because MFA is the compensating control for H-2-style exposure.
- **Fix:** exponential backoff (15 min → 1 h → 24 h) and/or a cumulative counter that requires recovery-code or email reset after N (e.g. 50) failures; notify the user on each device lock.
- **Confidence:** Reasoned.

#### M-4 — A late filing leaves no durable "filed late" evidence
- **Location:** `apps/gst/serializers.py::get_filing_late` (flag = unfiled **and** past due).
- **Evidence (Verified live):** Q3 2026 (due 2026-10-31) was filed on 2026-12-11; before filing `filing_late: true`, after filing `filing_late: false`. `filed_at` and `filing_due_date` are stored so lateness is derivable, but the API/UI flag, reminders and any report keyed off `filing_late` lose it. The code comment is explicit that this is intentional ("IRAS assesses penalties").
- **Impact:** A filer or reviewer cannot see from the return record that it was filed late (IRAS late-filing penalties accrue per month); the P160 banner disappears at the moment penalty exposure begins.
- **Severity:** Medium (regulatory-awareness gap, not a computation error).
- **Fix:** add `filed_late` (bool) + `days_late` derived from `filed_at::date > filing_due_date`, display on the filed-receipt card, and keep a "late filing" disclosure on the return.
- **Confidence:** Verified.

### LOW

| ID | Finding | Evidence / location | Fix | Conf. |
|---|---|---|---|---|
| **L-1** | **Account enumeration + no email verification gate.** Register returns `{"email":["Email already registered."]}` for an existing address; tokens are issued immediately with `email_verified:false`. | Live S1.3; `serializers/auth.py` `validate_email` | Return a uniform 201/202 and email the owner; require verified email before org creation/sensitive seams | Verified |
| **L-2** | **Public `/health/` discloses internals** (`audit_emit` counters, `breach_corpus.{password,email}.loaded:false`). Also shows the breach-screening corpora are **not loaded** on the live host, so only Django's common-password validator guards registration. | Live `GET /health/` | Return only `{status}` publicly; keep detail behind auth/ingress | Verified |
| **L-3** | **Tax-code list returns multiple rows per code** (SR ×3: 7 %, 8 %, 9 %) with `name:null` / `is_system:true` on the legacy rows and `is_system:false` on the 9 % org row. A client keyed by `code` (my first script) silently picks a legacy row. Server guard works (a 7 % row on a 2026 invoice → 400 "not effective on the document date"), so this is a UX/API-clarity issue only. | Live S3.1, S5.2 | Add `is_current`/`effective_to` and a `?as_of=` filter; default the picker to rows effective today | Verified |
| **L-4** | **Misleading remedy text / dead route.** `file_return`'s refusal for a FILED return says to compute first via `POST /gst/returns/{id}/generate/`; that route does not exist (`404`). Generation is `POST /gst/returns/{id}/` (`GSTReturnDetailView.post`). A FILED return gets advice that cannot apply. | Live T4b, S7.2; `return_service.py` message | Fix the message and any docs; for FILED point to the amendment flow | Verified |
| **L-5** | **Access-token expiry reported wrongly.** `generate_tokens` returns `access_expires = now + 15 min` hard-coded; development lifetime is 60 min (and any prod override would diverge). | `auth_service.py::generate_tokens`; `development.py:123` vs `base.py:319` | Derive from `settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]` | Reasoned (code) + env doc |
| **L-6** | **Doc drift / maintainability.** `AGENTS.md` (the "single source of truth") opens with ~540 lines of per-sprint release notes before its TOC, and its header (`3.77.0`, 2026-12-09, P144) trails the repo (P192; API guide 3.99.1). Combined 1.6 MB of narrative docs is hard for any agent or newcomer to trust. | `head AGENTS.md`; `git log` | Move changelog prose to `CHANGELOG.md`; keep a ≤ 500-line PAD | Verified |
| **L-7** | **Format-only identity validation.** UEN `202412345K` and GST no. `M90012345X` (arbitrary check letters) were accepted for a new org. | Live S2.2 | If a public checksum exists for the UEN, enforce it; otherwise document "format-only" in the UI | Verified accepted / Assumed checksum is expected |

### INFORMATIONAL

- **I-1 Self-attested filing.** "FILED" is recorded when the user supplies any non-blank `filing_reference` (accepted `IRAS-AUDIT-0001`). The platform does not submit to IRAS — the product copy says "submission on myTax" — but there is no format check or reconciliation against the myTax acknowledgement. (Verified.)
- **I-2 MFA lock as a DoS lever.** Anyone with the password can lock a victim's TOTP for 15 minutes; recovery codes bypass the lock (Verified, matches the documented AUD-03 design). Acceptable trade-off; note it in the threat model.
- **I-3 Step-up UX.** The code consumed at login cannot be reused for step-up (anti-replay), so the user must wait up to 30 s for the next code (Verified). Correct behaviour; add a UI hint.
- **I-4 Access tokens outlive MFA arm/disarm** (documented: only refresh tokens are revoked; access rides its TTL). Source-reviewed; I did not live-verify refresh revocation (my script's old-refresh probe aborted on a field-name error, so this is **not Verified**).
- **I-5 Web auth is client-side.** Protected routes (`/dashboard`, `/settings`) return 200 HTML shells to unauthenticated clients; data protection is entirely at the API (which refused every unauthenticated call I made — Verified). Expected for this architecture.
- **I-6 Documented limitation on the tunnel topology:** a full page reload bounces to `/login` because the `session_hint` cookie is host-only on the API hostname (`docker/README.md`). Not browser-verified by me (**Reasoned/Documented**).

---

## 6. MFA deep-dive — verdict

| Control | Design (code read) | Live result |
|---|---|---|
| Secret at rest | Fernet envelope (`enc:` prefix), key from env, rotation via `MFA_ENCRYPTION_KEY_PREVIOUS`, plaintext = hard failure, prod boot gate E098 | Not observable externally (Reasoned: sound) |
| Enrolment re-auth | Password required for begin and confirm; per-user row lock serialises begin | Wrong password → 400 `invalid_credentials` ✔ |
| Activation | Code check, 8 × 128-bit recovery codes (sha256 at rest), arming revokes refresh tokens, audit row fail-closed | 8 codes × 32 hex ✔ |
| Login gate | After password verdict; typed `mfa_required`; device lock | `mfa_required` ✔ — but see **M-2** |
| Constant-time compare | `hmac.compare_digest` on encoded bytes (non-ASCII safe) | Reasoned ✔ |
| Anti-replay | `last_used_counter` pinned in the UPDATE's WHERE | Replayed login code → `invalid_totp` ✔ |
| Lockout | 5 failures → 15 min; counter resets on lock | Locked on 5th; valid code during lock → `mfa_locked` ✔ — see **M-3** |
| Recovery codes | Single-use, normalised (case/space/dash), usable while locked (128-bit shape only) | Used while locked ✔; reuse refused ✔; uppercase accepted ✔ |
| Step-up | 5-min window bound to session `sid`; gates filing and MFA-disable; factor-less privileged actors get the enrolment countdown, then a 403 | Filing without step-up → 403 `mfa_step_up_required` ✔; same code reused → refused ✔; fresh code → filed ✔; disable without step-up → 403 ✔ |
| Privileged enrolment grace | `mfa_enrolment_deadline` = now+14 d at org bootstrap | Owner filed Q3 without MFA inside the grace window (S8.3) — **as designed**; after 14 days the gate would refuse (Reasoned, not waited-out) |
| Rate limits | per-user and per-IP decorators on MFA endpoints | Not stress-tested (deliberately) |

**Assessment:** the MFA implementation is well-built (no hand-rolled crypto, race-safe counters, fail-closed audit). The meaningful gaps are M-2 (doc-vs-behaviour oracle), M-3 (no cumulative cap), and the opt-in nature for non-privileged roles. **Not tested:** WebAuthn passkeys, per-org MFA policy (`mfa_required_for_role`), the `mfa_reseal_devices` command, rotation with `MFA_ENCRYPTION_KEY_PREVIOUS`.

## 7. GST deep-dive — verdict

**Correct and verified:** line-level half-up rounding to cents; rate selection by document date and rejection of non-effective rows; refusal to charge GST before the registration date; Boxes 1–8 and 13 arithmetic and credit-note netting; denied-input (TX-E) excluded from Box 5/7; whole-dollar presentation (cents dropped) on Boxes 1–5/13; `Box4 = 1+2+3`, `Box8 = 6−7`; filing requires `filing_reference`; review→file machine; filing refused while the period is open or the computation is stale (source); GST-locked periods refuse void and approve (S13 V2, V3b); filed returns immutable (T4c); quarterly/monthly due-date arithmetic (last day of the following month) matches the IRAS rule.

**Defects/gaps:** H-1 (overlap), M-1 (500s on generate/file for bad ids), M-4 (lateness), L-3/L-4 (API clarity), I-1 (self-attested filing). 

**Source-reviewed but not E2E-tested (declared scope boundary):** reverse-charge Box 14 treatment, partial-exemption apportionment (Regulation 33/35), FX base-column aggregation, BCRS deposit exclusion, IGDS boxes 18-21, manual-only boxes 9–12/15–17, F7/F8, amendments, bad-debt relief, payment-basis timing, Peppol/InvoiceNow. I make **no claim** about their correctness.

**Regulatory note:** the product copy ("IRAS F5-ready", "submission on myTax") correctly avoids claiming direct IRAS submission. The accuracy statements above are against IRAS web guidance accessed via search snippets, not a full legal review; a Singapore GST practitioner should validate the manual-only boxes and partial-exemption logic before relying on them.

## 8. What the live E2E left behind (cleanup)

On the live system I created: users `audit-a-811fa9b5@example.com` and `audit-b-…@example.com`; orgs "Audit Alpha Pte Ltd" (`66b01c68-a7f4-4b34-8c5a-6b74f1c351f8`) and "Bravo Pte Ltd"; one customer contact whose name is an XSS probe string (stored verbatim — output-encoding is delegated to React/Django autoescape; rendering was **not** browser-verified), a supplier, 7 documents in org A (one approved invoice, two approved bills, one approved credit note, three drafts — count re-read from the API), 4 GST returns (2 FILED, 2 DRAFT — also re-read), 8 MFA recovery codes (consumed), and one locked-then-expired MFA device on user A. Please delete these tenants/users. The demo account was only logged in and listed.

## 9. Recommended fix order and regression tests

1. **H-1** overlap guard + frequency binding — tests: `test_overlapping_period_refused`, `test_frequency_taken_from_org`, `test_file_refused_when_overlapping_filed_period_exists`.
2. **H-2/H-3** environment: production settings + built Next, `/admin/` blocked, exact CORS, `TRUSTED_PROXIES`, rotate demo.
3. **M-1** `ObjectDoesNotExist → 404` in the handler; one parametrised ghost-id test over all POST/PATCH/DELETE routes.
4. **M-2/M-3** decide the oracle posture and document or fix it; add backoff + notification.
5. **M-4** persist/derive `filed_late`.
6. L-1 … L-7 as a hygiene batch.

## 10. Verification ledger

| Check | How | Result |
|---|---|---|
| Repo cloned, commit pinned | `git clone`, `git log` | `189b1cf9` |
| Live health, headers, DEBUG/CORS/admin | curl/urllib | as H-2 |
| F5 boxes vs hand-calc | API + arithmetic | match (§4.1) |
| MFA flows (14 probes) | API with RFC-6238 implementation written for the test | as §6 |
| Isolation/IDOR (10 probes), JWT tamper (3) | API | all refused; one 500 (M-1) |
| Ghost-ID sweep (8) | API | 4 × 500 (write), 4 × 404 |
| Input validation (9) | API | 7 refused, 2 accepted (emoji/RTL text, sub-cent price) |
| Frontend `npm audit` (lockfile) | `npm audit --package-lock-only` | 0 vulnerabilities (Verified); backend deps not scanned |
| Project test suites | — | **Not run** (Unverifiable here) |
| Browser UI / a11y | — | **Not run** (no browser) |

*Test scripts were ephemeral and kept outside the deliverable; raw evidence logs contain test-account bearer tokens and are intentionally not attached. Commands are reproducible from the endpoints named above.*
