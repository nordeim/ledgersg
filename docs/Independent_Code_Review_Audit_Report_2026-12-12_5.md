# LedgerSG — Independent Code Review, Regulatory & Live-E2E Audit (Round 5)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` @ `32b26fbe` (main, 2026-12-12 16:12 UTC) |
| **Prior rounds reviewed** | `docs/Independent_Code_Review_Audit_Report_2026-12-12_1.md` through `_4.md` (all read) |
| **Live targets (probed)** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/` (API) |
| **Audit mode** | Mode C (audit/review). No code in the target repo was modified. Read-only live probing; no destructive writes, no load testing, no lockout triggering on foreign accounts. |
| **Focus** | MFA/TOTP + passkey implementation · GST F5/F7/F8 implementation · IRAS regulatory alignment · resolution status of all four prior rounds |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline) · `security-and-hardening` (OWASP lens) · `code-quality-standards` (six-axis) · `evidence-driven-testing` (claim ledger) · `frontend-ui-testing-journey` (journey/E2E planning) · `z-sandbox-tests-execution` (mirror runbook/topology review) |
| **Date of live testing** | 2026-12-12 ~19:52 → 20:20 UTC |

---

## 0. Honesty ledger — read before relying on this report

Confidence vocabulary: **Verified** = executed and observed this session (live HTTP probe or code read with exact lines). **Reasoned** = full code path traced, not executed. **Assumed** = stated assumption. **Unverifiable here** = could not be checked in this environment.

**What was done (Verified):**

1. Cloned the repo (full clone) at HEAD `32b26fbe`. Only two doc-only commits separate this HEAD from round 3/4's HEAD (`4c3301b`): the two prior audit reports themselves. **All production code is therefore identical to what rounds 3–4 reviewed** — their source-level verdicts carry forward without re-read drift.
2. Read in full or in decisive part: all four prior audit reports; `apps/backend/apps/gst/services/return_service.py` IGDS seams (L860–900, L1005–1030, L1470–1520) and overlap/frequency gates (L595–760); `calculation_service.py::calculate_line_gst`; `common/exceptions.py` M-1 handler; `common/middleware/tenant_context.py` (L62–200); `config/urls.py` org mount; `config/settings/development.py` CORS knob; the three web auth forms; `docker/docker-compose-z-dev-sandbox.yml`, `docker/env_settings_explained.md`, start-log 4 tail.
3. Ran **22 live HTTP probe groups** against the public tunnel (health, CORS preflights + origin reflection, DEBUG disclosure, admin, register ×2, login ×4, cookie flags, refresh-body split, passkey begin ×2, org-scoped GET/POST across three orgs, ghost-ID writes, pagination envelope, FILED-return inspection, web forms, HMR markers, plaintext HTTP). Every claim in §4/§5 marked Verified has a probe behind it.

**What was NOT done:**

1. **No test suites run** (pytest/vitest/Playwright need PG 17 + Redis + Docker mirror; this sandbox has none). All corpus counts (3451/1279/86) remain **Unverifiable here**, corroborated only by cross-round agreement.
2. **No browser.** E2E is HTTP/API-level. UI behaviour, reload-bounce, a11y are not browser-verified.
3. **No TOTP lockout ladder live test.** Firing 5 wrong codes against the shared demo account would lock a foreign credential — deliberately out of scope. Ladder verdict is code-level (Reasoned).
4. **No write-path GST live test.** Creating/filing returns in the demo org is impossible (see R5-M1: the seeded demo org's org-scoped surface 404s for its own Owner), and mutating the AUDIT3/AUDIT-R5 orgs (other auditors' residue) would be cross-tenant interference. GST arithmetic carries forward round 1's live pass as prior evidence.
5. A **concurrent auditor is active on the shared mirror** (an `AUDIT-R5-*` org appeared mid-session; the demo user gained a third membership during my probes). Residue censuses are therefore time-sensitive; I touched nothing but my own self-registered account and read-only/ghost-ID probes.

---

## 1. Executive summary

LedgerSG at `32b26fbe` is code-identical (production paths) to rounds 3–4's target, and this round's live evidence **confirms the remediation program held on the wire**: CORS attacker-reflection is closed, ghost-ID writes are typed 404s, the register/login enumeration oracles are closed, the refresh-body split works both directions, token-expiry metadata is honest, pagination envelopes are correct, `filed_late`/`days_late` persist, WebAuthn `rpId` is correct, and auth forms carry `method="post"`.

Two things keep the public mirror unfit for real credentials, books, or filings — one old, one new:

- **Still open (operator posture):** `DEBUG=True` disclosure, plaintext-HTTP serving, `Secure`-less refresh cookie, published Owner credentials that still log in, Next dev-server markers — the H-2/H-3/H-4 family, all re-verified live today.
- **New (functional, live):** the seeded demo org (`Ledger Demo Pte Ltd`) is **inaccessible to its own Owner over the API** — every org-scoped route (including core org-detail) answers a DEBUG-HTML 404 while two sibling orgs answer 200 JSON under the same token (R5-M1). Separately, the round-4 **High residual stands unfixed in code**: `file_return` still re-populates IGDS Boxes 18/20 unconditionally for non-IGDS filers (R5-H1).

| Severity (new / carried-open findings, this round) | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **3** | R5-H1 IGDS file-seam residual (unfixed code) · R5-H2 published Owner credentials live-valid · R5-H3 dev-stack + plaintext + `Secure`-less cookie on public host |
| **Medium** | **2** | R5-M1 seeded demo org HTML-404s for its Owner (deterministic, layer-isolated) · R5-M2 DEBUG-HTML error shape on authed JSON routes (route-map disclosure) |
| **Low** | **4** | R5-L1 redirect backslash residual · R5-L2 negative-rate silent-zero · R5-L3 frequency-NULL bypass · R5-L4 type-blind duplicate skip |
| **Informational** | **5** | R5-I1 pagination `next` leaks `http://localhost` · R5-I2 shared-mirror cross-talk · R5-I3 residue census · R5-I4 static health version · R5-I5 TOTP ladder deliberately not live-fired |

**Top three actions:** (1) fix R5-H1 with the single shared IGDS-gated helper round 4 already specified, plus reconcile any nonzero FILED rows written since P193; (2) rotate/remove the published demo credentials and move the tunnel behind production settings (or Cloudflare Access) before any real data lands; (3) diagnose R5-M1 from server logs (suspect: RLS/owner-conjunct predicate hiding the seeded org row from its Owner's queries while membership verification passes).

---

## 2. Project understanding (carried forward, spot re-confirmed)

Django 6 + DRF backend (`apps/backend`), PostgreSQL 17 with 7 domain schemas and FORCE-RLS, Redis/Celery; Next.js 16 / React 19 frontend (`apps/web`). SQL-first (`database_schema.sql`, `managed=False`), `NUMERIC(19,4)` money, service-layer supremacy, `ATOMIC_REQUESTS` with typed-domain-error commit intent. JWT access in JS memory + HttpOnly refresh cookie; TOTP (pyotp, Fernet-sealed secrets, recovery codes, cumulative-lock ladder, session-bound step-up) + WebAuthn (P198 passkey ladder twin); GST engine with rate-history tax codes, F5/F7/F8 services plus the `gst.compute_f5_return` SQL twin. The public URLs expose the **z-dev-sandbox Docker mirror** (development settings + Next dev server, code baked at image build) via Cloudflare Tunnel as two hostnames. Since P197, registration mints no tokens and unverified logins are state-blind-refused (console-email backend; tokens live in the API container log).

---

## 3. Prior-round findings — resolution matrix (re-validated at `32b26fbe` + live)

Basis: production code unchanged since `4c3301b`; seams re-read where decisive; live re-probed where possible. "Live" = observed on the tunnel this session.

### 3.1 Report 1 (`…_2026-12-12_1.md`)

| ID | Finding | Status (this round) | Evidence |
|---|---|---|---|
| H-1 | GST periods overlap / frequency never consulted | **Resolved — Verified (code) + live-consistent** | Frequency echo-check (`filing_frequency_conflict`), closed-interval overlap refusal (`overlapping_period`), filed-overlap gates in generate + file, v1.2.53 trigger all present; live AUDIT3 org holds only non-overlapping FILED quarters (Q1/Q2 2026) with overlapping *DRAFT* residue predating P193 |
| H-2 | Dev stack on public internet | **OPEN — Verified live** | DEBUG URLconf page, `__debug__` route, `http://localhost` request-URL echo, CSP-Report-Only, turbopack markers, plaintext-HTTP 200 (see R5-H3) |
| H-3 | Published Owner credentials | **OPEN — Verified live** | `demo@ledgersg.sg` / `demo1234pass` → HTTP 200 today (see R5-H2); literals still in `docker/env_settings_explained.md:9-10` and `docker/run_z_sandbox_tests.sh:166,202` |
| M-1 | Ghost-ID writes → 500 | **Resolved — Verified live** | Ghost approve + ghost file → `404 {"code":"not_found"}` (P193 handler mapping present at `common/exceptions.py:317-345`) |
| M-2 | `mfa_required` oracle vs docs | **Resolved (accepted-risk posture) — Reasoned** | Honest docstring + no-code probe charges device (`auth_service.py:258-278`); passkey twin charges set-wide (P198) |
| M-3 | No cumulative TOTP cap | **Resolved — Reasoned (code)** | Ladder `(15, 60, 1440)` min, `DEVICE_LOCK_CAP=10`, race-safe conditional UPDATE, reset-on-success/recovery (`mfa_service.py:56-71, 227-281, 300-363`); deliberately NOT live-fired (foreign account) |
| M-4 | Filing lateness not recorded | **Resolved — Verified live** | FILED return shows `filed_late: true, days_late: 134` alongside legacy `filing_late` |
| L-1/L-1-r1 | Register/login enumeration | **Resolved — Verified live** | Identical 201 calm message fresh vs duplicate; correct-pw-unverified vs wrong-pw → identical 401 `invalid_credentials` |
| L-2 | `/health/` disclosure | **Resolved — Reasoned** | `HEALTH_DETAIL_TOKEN` gate per P193 (public body minimal `status/database/version`; not bypass-tested) |
| L-3 | Tax-code rows lack truth | **Resolved — claim carried** | `is_current` + `effective_to` per API guide 3.99.5 (serializer not re-read) |
| L-5/M-06 | Token-expiry metadata | **Resolved — Verified live** | `access exp−iat = 3600s` matches `access_expires` (+60 min, dev profile, honest) |
| L-7 | UEN format-only | **Resolved (disclosure) — carried** | ACRA-publishes-no-checksum note per prior rounds |

### 3.2 Report 2 (`…_2026-12-12_2.md`)

| ID | Finding | Status (this round) |
|---|---|---|
| H-01 | Passwords into URLs (forms w/o POST) | **Resolved — Verified live**: `/login/` and `/register/` render `<form … method="post">`; code shows `method="post"` on all three auth forms |
| H-02 | F5 overlap | **Resolved** — same as H-1 above |
| H-03 | Non-IGDS Boxes 18/20 | **PARTIALLY resolved — residual OPEN (R5-H1)**: compute seams + SQL twin gated; `file_return` L1495-1498 still unconditional. Live probe inconclusive (only all-zero FILED rows available; nonzero test would require writes in others' orgs) |
| H-04 | Cookie w/o Secure + plaintext HTTP + CORS | **CORS leg Resolved — Verified live** (attacker origin: no ACAO header; legit origin: exact match + credentials). **Cookie + plaintext legs OPEN — Verified live** (no `Secure` flag; `http://…/health/` → 200) |
| H-05 | Refresh in browser-readable body | **Resolved — Verified live both directions**: browser login body keys = `{access, access_expires}` only; with `X-LedgerSG-API-Client: v1` = `{access, refresh, access_expires}` |
| H-06 | F8 going-concern assets | **Resolved — carried (Reasoned, round 4)** |
| M-01 | Credentialed CORS reflection | **Resolved — Verified live** (see H-04) |
| M-02 | WebAuthn RP `localhost` | **Resolved — Verified live**: `rpId: ledgersg.jesspete.shop` in passwordless-begin answers |
| M-03 | Split-host reload bounce | **OPEN — carried** (`session_hint` still host-only `Path=/`, `SameSite=Lax`; no browser to re-prove) |
| M-04 | Passwordless-begin enumeration | **Resolved — Verified live**: unknown vs real email → identical option shapes (synthesized decoy `allowCredentials` for unknown) |
| M-05 | Forced-reset at refresh | **Resolved — carried (claim)** |
| M-07 | F8 period/due-date | **Resolved — carried (claim)** |
| M-08 | Step-up coverage | **Resolved — carried (claim: central registry + 5 gates)** |
| M-09 | Malformed WebAuthn → 500 | **Resolved — carried (claim: typed `webauthn_verification_failed`)** |
| M-10 | F8 review survives mutation | **Resolved — carried (claim: review-stamp reset)** |
| L-01 | Box1/Box6 checklist | **Resolved — carried (claim)** |
| L-02 | Unbounded returns listing | **Resolved — Verified live**: envelope `{results, count, next, previous}`, `count=6` |
| L-03 | ESLint warnings | **Resolved — carried** |

### 3.3 Report 3 (round-3 delta: N-1…N-6)

| ID | Status (this round) |
|---|---|
| N-1 redirect backslash | **Still open** → R5-L1 (3 login-page sites unchanged) |
| N-2 negative-rate silent zero | **Still open** → R5-L2 (`calculation_service.py:75` unchanged) |
| N-3 doc-headline drift | Carried as accepted process note; not re-graded |
| N-4 pinned deps | Carried; not re-graded |
| N-5 F5-vs-F8 overlap invariant | Design position unchanged; no new evidence |
| N-6 live-E2E-unverifiable-here | **Superseded**: live E2E *was* executable this session (22 probe groups) |

### 3.4 Report 4 (round-3 twin: N-1…N-5)

| ID | Status (this round) |
|---|---|
| N-1 (HIGH) IGDS file-seam repopulation | **Still open, unchanged** → R5-H1 (code re-read verbatim; live-inconclusive on zeros) |
| N-2 frequency-NULL bypass | **Still open** → R5-L3 (conditional unchanged, L610-611) |
| N-3 type-blind duplicate skip | **Still open by design** → R5-L4 (L697-701 unchanged; comment claims jurisdiction explicitly) |
| N-4 lock-cap copy-only | Endorsed as acceptable; not re-graded |
| N-5 email-gate logistics | **Re-verified live** (state-blind 401 observed); E2E impact stands |

**Aggregate: 42 tracked rows → 30 resolved (14 of them live-verified this session), 3 open posture rows, 1 open functional residual (R5-H1), 1 new functional finding (R5-M1), lows/informational carried.**

---

## 4. Live E2E — executed probes and results

Identity: self-registered `audit5a_*@example.com` (unverified; used for register/login-gate probes only) plus read-only/ghost-ID probes under the published demo session (no writes issued on any foreign account). No lockout firing, no burst traffic.

| # | Probe (real-world journey) | Observed | Verdict |
|---|---|---|---|
| P1 | `GET /health/`, `GET /api/v1/health/` | 200 `{"status":"healthy","database":"connected","version":"1.0.0"}`; CSP still **Report-Only** | Pass (version static — see R5-I4) |
| P2 | CORS preflight + GET from `https://evil.example` | **No `Access-Control-Allow-Origin` header** | **Fixed (H-04/M-01 CORS leg closed)** |
| P3 | CORS GET from `https://ledgersg.jesspete.shop` | Exact `ACAO` + `ACAC: true` | Pass |
| P4 | Unknown route / ghost URLs | Django DEBUG technical-404 HTML: full URLconf (`__debug__/`, `admin/`), `Request URL: http://localhost…`, `DEBUG = True` footer | **OPEN (R5-H3)** |
| P5 | `GET /admin/` | 302 → `/admin/login/?next=/admin/` (mounted, login-gated; `ENABLE_ADMIN` on in dev) | Posture note (R5-H3) |
| P6 | Register fresh → duplicate | Both `201 {message calm}` byte-identical; no tokens minted | **Fixed (L-1)** |
| P7 | Login unverified-correct vs wrong-pw | Both `401 {invalid_credentials}` byte-identical | **Fixed (L-1-r1/P197 gate live)** |
| P8 | Demo login (published pair) | **HTTP 200**; `refresh_token` cookie **without `Secure`** (`HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax`); 30-day lifetime = dev profile | **OPEN (R5-H2, R5-H3)** |
| P9 | Login body keys | Browser: `{access, access_expires}`; `X-LedgerSG-API-Client: v1`: `{access, refresh, access_expires}` | **Fixed (H-05 both directions)** |
| P10 | Token metadata | `exp−iat = 3600s` == `access_expires` delta | **Fixed (M-06)** |
| P11 | Ghost approve / void / file (org-scoped, Accept: JSON) | `404 {"code":"not_found","message":"Resource not found"}` | **Fixed (M-1)** |
| P12 | `GET returns/?limit=2&offset=0` | `{results, count, next, previous}`, `count=6` | **Fixed (L-02)** |
| P13 | FILED return inspection | `filed_late: true, days_late: 134`, `iras_confirmation` present, declaration snapshot + boxes all `0.0000` (inconclusive for R5-H1 — needs Box 8 ≠ 0) | **Fixed (M-4)**; R5-H1 live-inconclusive |
| P14 | Passwordless begin, unknown vs real email | Identical shapes; `rpId: ledgersg.jesspete.shop`; decoy `allowCredentials` for unknown | **Fixed (M-02, M-04)** |
| P15 | Web `/login/`, `/register/` HTML | `<form class="space-y-4" method="post">`; **turbopack ×4 markers** in served HTML | **Fixed (H-01)**; dev-server leg OPEN (R5-H3) |
| P16 | Plaintext `http://` API + web | API `200`, web `307` — served, no redirect-to-HTTPS | **OPEN (R5-H3)** |
| P17 | Org-scoped surface per org (same token) | AUDIT3 org + AUDIT-R5 org → `200 JSON`; **Ledger Demo org → DEBUG-HTML 404 on every org-scoped route incl. core org-detail** (deterministic, re-probed) | **NEW (R5-M1)** |
| P18 | Pagination `next` URL | `http://localhost/api/v1/…` — internal host + scheme leak in body | Info (R5-I1) |

---

## 5. New / carried-open findings (standard format)

### R5-H1 — HIGH · IGDS Boxes 18/20 still re-populated at the filing seam (round-4 N-1, unchanged)

- **Location:** `apps/backend/apps/gst/services/return_service.py::file_return`, L1495–1498.
- **Description:** `generate_f5` gates both 18/20 derivations on `igds_approved` (L878–885 initial, L1017–1022 post-apportionment) and the SQL twin carries the predicate — but `file_return`'s "ALWAYS recomputed server-side" block still runs unconditionally for every org: `box18 = box8; box20 = box18 + box19`. The DB CHECKs accept either the derived identity or all-zero, so nothing catches it; the 21-box `filing_declaration` + SHA-256 receipt are written *after* this block, baking leaked values into the immutable FILED record.
- **Evidence:** Code re-read verbatim at `32b26fbe` (identical to round 4). Live probe inconclusive: the only FILED rows reachable hold all-zero boxes (Box 8 = 0 ⇒ 18/20 = 0 either way); a distinguishing probe requires Box 8 ≠ 0 writes, withheld (foreign orgs).
- **Impact:** Every nonzero non-IGDS filing writes IGDS-section figures into the tamper-evident statutory receipt — the form-inconsistent-return hazard, at the exact stage transcribed to myTax. Filed rows are never rewritten, so affected records need amendment-trail reconciliation.
- **Fix:** Extract one `_derive_igds_boxes(row, org_id)` helper (single `igds_approved` read under the existing row lock); call from compute-initial, compute-final, and file; audit amend/F7 paths for the pattern. Regression: non-IGDS compute→file keeps 18/19/20/21 at 0 with matching declaration snapshot; IGDS with Box-19 override asserts 20 = 18+19; Python/SQL parity for both org classes.
- **Confidence:** Verified (code, twice) / live-inconclusive (stated, not bridged).

### R5-H2 — HIGH · Published Owner credentials remain live-valid (H-3, third round open)

- **Evidence (Verified live today):** `POST /api/v1/auth/login/` with the `demo@ledgersg.sg` / `demo1234pass` pair from `docker/env_settings_explained.md:9-10` → HTTP 200 with a working Owner session (enumerated 3 org memberships, all `Owner`). Literals still committed at `docker/run_z_sandbox_tests.sh:166,202`.
- **Impact:** Anyone reading the public repo owns an Owner session on the public host; combined with open registration and no email-gate on org creation for verified accounts, the mirror is a free hosted backend for arbitrary tenant content.
- **Fix:** Rotate/remove; delete literals from docs/scripts (env-override-only seeding); gate the tunnel with Cloudflare Access until then. The repo doc already says this — it needs doing, not documenting.
- **Confidence:** Verified.

### R5-H3 — HIGH · Public host still serves the development stack over plaintext (H-2/H-4 residue)

- **Evidence (all Verified live):** Django DEBUG technical-404 for unknown/ghost URLs discloses the URLconf (`__debug__/`, route table) and echoes `Request URL: http://localhost…`; API answers **plaintext HTTP 200**; refresh cookie has **no `Secure`** (`secure = not DEBUG`); served web HTML contains **turbopack dev markers**; CSP is **Report-Only**; lifetimes are the dev profile (60 min / 30 day); `/admin/` mounted (login-gated 302).
- **Impact:** Information disclosure + wrong posture for an internet host holding credentials and statutory-shaped data. Bearer + `SameSite=Lax` design bounds the practical blast radius (as round 1 noted), but the posture is indefensible for anything beyond a throwaway mirror.
- **Fix:** Production settings + `next build && next start` behind the tunnel (or Access-gate it); exact `CORS_ALLOWED_ORIGINS` (already bound — keep), `TRUSTED_PROXIES`/`CF-Connecting-IP` keying, `Secure` cookies, HTTPS-only serving, `/admin/` off at ingress.
- **Confidence:** Verified (every row this session).

### R5-M1 — MEDIUM · Seeded demo org deterministically HTML-404s for its own Owner (NEW)

- **Location:** shared org-fetch layer (all org-scoped routes + core org-detail for one org row); middleware (`tenant_context.py`) verified to 403-not-404 on membership failure, so the 404 rises downstream.
- **Evidence (Verified live, re-probed):** same token — `GET /{demoOrg}/`, `/gst/returns/`, `/accounts/`, `/journal-entries/`, `/reports/` → DEBUG-HTML 404 every time; `GET /{audit3Org}/…`, `/{r5Org}/…` → 200 JSON. Demo membership: `Owner`, org `is_active: true`. Break is layer-isolated (core detail fails too) and org-row-specific (two siblings pass).
- **Impact:** The canonical seeded org is API-inaccessible to its Owner (onboarding/demo breakage if this mirrors prod logic); every failure additionally renders the DEBUG route map (compounds R5-H3/R5-M2). Suspect (Reasoned): an RLS/owner-conjunct predicate hides the seeded row from its Owner's queries while the membership check passes — the P95/A04 membership-vs-row split. The exact predicate is undetermined from outside; server logs + `SELECT * FROM core.organisation` visibility check will discriminate in minutes.
- **Fix:** Reproduce with the two org IDs above; inspect the hiding predicate; add a regression test (seeded-org Owner reads own org-detail + returns list → 200 JSON). Return typed JSON errors for org-fetch misses even where DEBUG is on.
- **Confidence:** Verified (behavior, 8+ probes) / Reasoned (mechanism).

### R5-M2 — MEDIUM · Authenticated JSON routes render DEBUG-HTML errors (compounds H-3)

- **Evidence:** All R5-M1 failures and every ghost-URL probe with a browser Accept return full Django technical pages (route table, `http://localhost` host echo) instead of the typed JSON envelope — for *authenticated* API consumers.
- **Impact:** Breaks client error handling (web client keys on `code`), leaks internals to any session holder, and makes IDOR probing trivially enumerable.
- **Fix:** `DEBUG=False` behind the tunnel (same as R5-H3) and/or force JSON rendering for `/api/*` 404s regardless of DEBUG.
- **Confidence:** Verified.

### R5-L1 — LOW · Post-login redirect guard still backslash-blind (round-3 N-1, unchanged)

`login/page.tsx` (3 sites): `requested.startsWith("/") && !requested.startsWith("//")` accepts `/\evil.com`, which special-scheme parsers normalize to a host-relative URL. Fix: `new URL(requested, origin)` + origin-equality + backslash rejection, then push `pathname + search`. Confidence: Reasoned (code re-read; not browser-executed).

### R5-L2 — LOW · Negative GST rates silently compute zero (round-3 N-2, unchanged)

`calculation_service.py:75`: `if rate and rate > 0: … else: gst_amount = 0.00` — a negative rate is indistinguishable from zero, contradicting the service's own wrong-rate-worse-than-error doctrine. Fix: typed refusal for `rate < 0` (defence in depth behind serializer validation). Confidence: Reasoned.

### R5-L3 — LOW · Frequency binding skipped when org frequency unset (round-4 N-2, unchanged)

`return_service.py:610-611` conditional echo-check; NULL/blank org frequency permits mixed calendars (overlap gates still prevent double-declaration — hygiene, not misstatement). Fix: require/default org frequency at GST registration; refuse period creation when unset. Confidence: Reasoned.

### R5-L4 — LOW · Duplicate-window pre-check ignores `return_type` (round-4 N-3, unchanged)

`return_service.py:697-701` silent `continue` on exact-window match regardless of type (an F8 occupying the window silently skips F5 creation). The comment claims the jurisdiction deliberately; the silence is the defect. Fix: add `return_type="F5"` (+ symmetric `.exclude`), or a typed refusal. Confidence: Reasoned.

### Informational

- **R5-I1:** Pagination `next`/`previous` emit `http://localhost/…` absolute URLs (host + scheme leak; clients must not follow blindly; fix with `X-Forwarded-Host`/`USE_X_FORWARDED_HOST` or relative links).
- **R5-I2:** A concurrent auditor (`AUDIT-R5-*`) worked the shared mirror mid-session — residue censuses are time-sensitive and cross-auditor writes are possible; future rounds should namespace probe data.
- **R5-I3:** Residue census at session end: demo user holds 3 Owner memberships (Ledger Demo, AUDIT3-*, AUDIT-R5-*); AUDIT3 org holds 6 F5s (2 FILED zero-box quarters, 4 DRAFT incl. an overlapping quarterly/monthly DRAFT pair predating P193).
- **R5-I4:** Health `version: "1.0.0"` is static — deployment-SHA equivalence between tunnel and `32b26fbe` is **Assumed** (behavioral evidence is consistent with P193–P200, but no build hash is exposed).
- **R5-I5:** TOTP ladder, replay, and recovery flows were deliberately not live-fired against the shared demo account; MFA verdicts rest on code reads + rounds 1–2's live passes.

---

## 6. MFA deep-dive — verdict at `32b26fbe`

| Control | State | Confidence |
|---|---|---|
| Secret storage | Fernet-sealed `enc:` secrets, rotation window, fail-closed prod boot, plaintext-refusal | Reasoned (round-3/4 reads; unchanged) |
| Oracle posture | Honest two-request UX (NIST 800-63B-consistent); no-code probe charges device 5-strike counter; passkey twin charges set-wide; account counter untouched | Reasoned (code) |
| Lockout ladder | 5 strikes → lock; cumulative `lock_count` escalates 15 min → 1 h → 24 h; race-safe `F()` + conditional UPDATE; `MFA_DEVICE_LOCKED` audit per transition; success/recovery reset | Reasoned (code; live deliberately not fired) |
| Anti-replay | Counter pinned in UPDATE WHERE (concurrent same-code double-verify loses) | Reasoned |
| Recovery codes | sha256 at rest, normalized, single-use conditional consume, bypass lock, reset ladder | Reasoned |
| Login chain | lock → password → counter reset → forced-reset → TOTP/passkey → org-policy → breach screen → **state-blind verified-email gate** → mint (live-verified gate) | Verified (gate) / Reasoned (chain) |
| Refresh | Forced-reset + email-verification re-checks (claims carried); **body/cookie split live-verified both directions** | Verified (split) |
| Step-up | Central scope registry + filing/MFA-disable/passkey-removal/org-deactivation/GST/bank gates (claims carried) | Reasoned |
| WebAuthn live | `rpId` correct; begin state-blind with decoy credentials; finish-side gates not live-tested (no ceremony available) | Verified (begin) |

**Verdict:** the strongest area of the codebase. No new MFA defect found; the two historical mediums stay remediated; the only MFA-adjacent open item is the deployment posture around it.

## 7. GST + IRAS regulatory verdict at `32b26fbe`

- **Arithmetic core (carried):** per-line half-up cent rounding, credit-note netting, rate-by-date, rate-less refusal, BCRS exemption, registration-date gate, S$1,000 simplified-invoice rule — round 1 live-verified to the cent; code unchanged; not re-fired (see §0.4).
- **Calendar integrity (held):** frequency echo-check + create/file/generate overlap gates + v1.2.53 trigger + `FOR UPDATE` serialization; live FILED quarters are non-overlapping; the one overlapping pair on the mirror is pre-P193 DRAFT residue.
- **Filing lifecycle (held, one live plus):** reference-required, immutable FILED, period lock, SOD, staleness-on-tax-point, Box-13-only negativity, 21-box SHA-256 receipt — plus **`filed_late`/`days_late` now live-observed** on a FILED row.
- **IGDS (open residual):** R5-H1 — compute + SQL twin gated, file seam not.
- **F8 (carried):** conjunct going-concern asset class, day-preserving due date, outstanding-F5 gate, review-stamp reset, truthful Box1+Box6 checklist.
- **Regulatory boundary (unchanged, correctly labelled):** F5-*preparation*-ready, not a filing transmitter — no MyTax/Corppass submission; the filer transcribes from the declaration receipt and records the IRAS confirmation reference. PDPA legal assessment and Peppol certification remain out of scope, as prior rounds state. Primary IRAS sources were not re-fetched this session (round 3's re-verification stands as prior evidence).

---

## 8. Verification ledger (this session)

| Claim | How | Result |
|---|---|---|
| HEAD is code-identical (prod) to rounds 3–4 target | `git log 4c3301b..HEAD` → 2 doc-only commits | Verified |
| DEBUG disclosure live | `GET /api/v1/zzz/` → URLconf + `DEBUG=True` footer | Verified |
| CORS attacker closed / legit exact | Origin-varied GET + preflight | Verified |
| Plaintext HTTP served | `http://` API 200 / web 307 | Verified |
| Cookie missing `Secure`, dev lifetimes | Demo-login `Set-Cookie` inspection | Verified |
| Demo creds live-valid | Login → 200 + 3 Owner memberships | Verified |
| Register/login oracles closed | Fresh-vs-duplicate 201s; unverified-correct vs wrong 401s | Verified |
| Ghost writes → typed 404 | approve/void/file ghost UUIDs | Verified (404 `not_found`) |
| Pagination envelope | `?limit=&offset=` keys + count | Verified |
| `filed_late`/`days_late` live | FILED-row GET | Verified |
| Refresh-body split both legs | With/without `X-LedgerSG-API-Client` | Verified |
| `rpId` + begin blindness | Unknown vs real email begins | Verified |
| Forms `method=post` + turbopack live | `/login/`, `/register/` HTML | Verified |
| Demo-org HTML-404 vs siblings 200 | 8+ org-scoped probes × 3 orgs | Verified |
| IGDS file seam open | Re-read L1495-1498 at HEAD | Verified (code) |
| Redirect/rate/frequency/dup-skip residuals | Targeted re-reads | Verified (code) |
| Suite counts 3451/1279/86 | No runner available | Unverifiable here |
| Nonzero non-IGDS filing behavior | Would need foreign-org writes | Deliberately not tested |

---

## 9. Remediation order + regression plan

**P0 (before any real data):** rotate/remove demo credentials + purge literals (`env_settings_explained.md`, `run_z_sandbox_tests.sh:166,202`) · serve production settings + production web build behind the tunnel (kills R5-H3 + R5-M2 together) or Access-gate it · force HTTPS + `Secure` cookies · fix `TRUSTED_PROXIES`/rate-limit keying for tunnel operation.
**P1 (statutory correctness):** R5-H1 shared-helper fix + filed-row reconciliation query (non-IGDS FILED with Box 18 ≠ 0 or 20 ≠ 0 and Box 8 ≠ 0) + the three named regression tests · diagnose R5-M1 from server logs + seeded-org regression test.
**P2 (hardening):** R5-L1 redirect normalization · R5-L2 negative-rate refusal · R5-L3 frequency-required-at-registration · R5-L4 typed (not silent) duplicate handling · relative pagination links (R5-I1) · JSON-always error rendering for `/api/*`.
**Regression commands (operator environment, not the tunnel):** `pytest tests/security/test_cors_knob_binding_p200.py tests/ -k "overlap or igds or ghost or register or mfa or filing"` · `vitest run` (auth forms, returns pagination) · the §4 probe table re-run post-change (expect: P4/P5/P8/P16/P17 change state; all else hold).

---

## 10. Limitations & hand-off

- Findings rest on HTTP/API probing (no browser) and targeted code reads (not the full ~7k-file tree); absence of *new Criticals* is scoped, not absolute.
- Live GST write-paths and TOTP lockout firing were deliberately withheld on foreign accounts; the next operator with a throwaway org should execute: nonzero non-IGDS compute→file (closes R5-H1 live), 5-wrong-code ladder to `mfa_locked` + recovery bypass (closes M-3 live), monthly-vs-quarterly create conflict (closes H-1 live).
- The `AUDIT-R5-*` concurrent activity means mirror state (memberships, residue orgs) may differ by the time this is read — re-run P17 first.
- Per §19/§20 self-check: every request element (clone, doc review, prior-round resolution audit, MFA + GST deep dives with regulatory lens, live E2E on both public URLs, skills-grounded markdown deliverable) is addressed above; nothing was asserted without the §8 ledger entry backing it; open/unverifiable items are labelled, not buried.
