# LedgerSG — Independent Code Review, Regulatory Compliance & Live-E2E Audit (Round 9)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` — `main` @ `be96e51b` (cloned 2026-12-13; 1,140 commits). Docs-only commits sit above the deployed build. |
| **Live build under test** | `build_sha 93038159e78493d4c7ff306af6a58ceef05b4083`, read from `GET /health/` at 19:48 UTC. It is the "update session log" commit directly after P205. |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) |
| **Mode** | C (audit) plus remediation validation of rounds 3, 4 and 5, plus live E2E. No file in the target repo was modified. |
| **Focus** | MFA (TOTP / recovery codes / step-up / WebAuthn) and GST returns (F5 / F7 / F8, IRAS alignment) |
| **Skills used** (`skills/skills-catalog.md`) | `code-review-and-audit` (the repo's Native CLI Fallback Protocol: the Python orchestrator was not run, native checks were used and are listed), `security-and-hardening` (OWASP lens), `code-quality-standards`, `webapp-testing-journey` (scenario design), `verification-and-review-protocol` (evidence labels) |
| **Date** | 2026-12-13 (server clock, UTC) |

---

## 0. Honesty ledger — read first

Confidence labels: **Verified** (executed and observed this session) · **Reasoned** (read in code, not executed) · **Assumed** · **Unverifiable**.

| # | What I did | Result |
|---|---|---|
| 1 | `git clone` of the repo; read `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, the `docker/` docs and the start log. | **Not read line by line.** These docs total about 25k lines, and the tool output truncates at roughly 20 KB per call. I read the architecture / principles / F5 box model / security sections of `AGENTS.md`, the heads and headings of the others, `docker/env_settings_explained.md`, the top of `docker/README.md`, and about 500 lines of `API_CLI_Usage_Guide.md` where its payloads were needed. Claims about the remainder are **Reasoned at best**. |
| 2 | Prior audit reports 3, 4 and 5 | Read in full for findings and status tables. Reports 1, 2, 6 and 7 exist in the repo. I did **not** audit 6 and 7. IDs from reports 1 and 2 appear only where reports 3–5 re-graded them. |
| 3 | Backend gates (`pytest`, `ruff`, `mypy`, RLS smoke) | **Not run (Unverifiable here).** This sandbox has Python 3.11 (the backend needs ≥3.12), no PostgreSQL, no Redis and no Docker. Test counts quoted below are the repo's claims. |
| 4 | Web gate | **Executed:** `npm ci` plus `vitest run src/lib/__tests__/safe-redirect.test.ts` gave 8/8 passing. The full vitest, `tsc`, eslint and Playwright suites were **not** run. |
| 5 | Live E2E | **Executed** from 19:48 to 19:53 UTC (about 70 HTTPS calls). **At about 19:53 UTC the whole tunnel went down** (502, then Cloudflare 530 on both hostnames, and it had not recovered by 19:57). The cause is unknown: it could be the operator, a redeploy or a crash. I do **not** know that my traffic caused it, but I cannot rule it out. The probes cut off by the outage are listed in §6.4 and the harness is delivered for re-run. |
| 6 | Tooling | `requests` was installed with `pip --break-system-packages` and `npm ci` was run in the cloned `apps/web`. Both are scratch state outside the deliverable. |
| 7 | Writes on the live system | Only against a new org I created, `AUDIT-R9-2EB7D8 Trading Pte Ltd` (id `036561ca-4ec0-4cd2-9943-ef867ff3e2c7`), under the published demo Owner account. This is the account that `docker/env_settings_explained.md` publishes for sanity checks. No foreign org was written to, no lockout was fired, and no burst traffic was sent. The org is **left in place**, with two contacts, three invoices/bills, two manual journals, one bank account, two receipts, one FILED F5, one F7 draft and one future-period draft. It should be deactivated or deleted. The shared demo account now also holds six orgs from earlier audit rounds. |

---

## 1. Executive summary

LedgerSG is a mature, heavily self-tested Django 6 / DRF / PostgreSQL-RLS / Next.js 16 platform. **The GST arithmetic and statutory-lock behaviour I could exercise live are correct.** Specifically:

- Line-level half-up rounding gave 27.01 on 300.15 at 9%.
- IRAS Box 5 excludes input-tax-denied purchases, and the system does the same.
- Boxes 18/20 are zero for a non-IGDS org on a filed return with a non-zero Box 8. This is the previous round's open High, and it is **fixed and live-verified**.
- The GL-locked period blocks back-dated invoices, voids and manual journals after filing.
- The overlap, immutability and Box-13-only negative-value rules all held.

The remaining exposure is concentrated in three places:

1. **The public mirror's deployment posture** (unchanged since round 3).
2. **A control gap in the manual-journal path.**
3. **The MFA / four-eyes posture on the filing seam.**

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **2** | R9-H1 published Owner credentials live-valid (and committed in 12+ files) · R9-H2 public host serves a development stack in plaintext (DEBUG, no `Secure` cookie, HTTP 200, dev Next server) |
| **Medium** | **2** | R9-M1 manual journals can post straight to GST control accounts and forge `source_type` · R9-M2 filing seam is neither four-eyes nor MFA-enforced in practice |
| **Low** | **8** | R9-L1 … R9-L8 (§5) |
| **Informational** | **7** | R9-I1 … R9-I7 (§5) |

**Remediation status of the three requested prior reports** (details in §3):

- Report 5: **10 of 13 rows resolved or live-verified fixed.** R5-H2 (credentials), R5-H3 (dev stack / plaintext / cookie) and R5-M2 (DEBUG-HTML errors) are **still open**.
- Report 4: **all 5 resolved.**
- Report 3: **6 of 6 resolved or superseded.** N-3 (doc drift) recurs in a milder form.
- Every code-level High/Medium from those rounds is closed at HEAD. What remains is operator posture, plus the new findings.

**Top actions:**

1. Rotate or remove the demo Owner pair and scrub it from the 12+ repo files. Put the tunnel behind Cloudflare Access, or move to the production settings profile. This is the fourth round to say so.
2. Refuse manual journals that touch system control accounts (GST input/output, AR/AP) and refuse client-chosen document `source_type` values (R9-M1).
3. Decide and document the filing-seam control policy (R9-M2): enforce MFA enrolment for the Owner role at org creation, and offer a maker-checker toggle.

---

## 2. Target understanding (docs and code, condensed)

- **Stack:** Django 6.0.10, DRF and SimpleJWT in `apps/backend`. Next.js 16 in `apps/web`. PostgreSQL 17 with a hand-written SQL schema as the only schema authority (models are `managed=False`, rung v1.2.61 per the changelog, schema file mentions v1.2.58 for the F5/F8 trigger). RLS via session GUCs, `NUMERIC(19,4)` money, half-up rounding.
- **MFA:** `pyotp` TOTP with a Fernet-sealed secret at rest; 8 single-use 128-bit recovery codes (sha256-stored); a 5-strike device lock with a cumulative ladder; an RFC-6238 anti-replay counter pinned in the `UPDATE ... WHERE`; step-up windows bound to the session `sid` and scope-stamped for `filing` / `role_grants`; WebAuthn passkeys with sign-count clone detection and a 120 s challenge TTL.
- **GST:** 21-box F5 model, F7 error-disclosure and F8 final-return flows, an apportionment engine, regime monitors (RC / OVR), a DB overlap trigger and a post-filing period lock.
- **Deployment (`docker/`, start log 6):** the z-dev-sandbox mirror is PostgreSQL, Redis, api and web containers with code baked at build. It runs `config.settings.development` and the Next dev server, exposed by Cloudflare Tunnel as `ledgersg.jesspete.shop` (:3000) and `ledgersg-api.jesspete.shop` (:8000). **Verified live** (cookie flags, DEBUG 404 pages, dev-server stack trace in the web response).

---

## 3. Prior-round resolution matrix (reports 3, 4, 5) at HEAD / live

### 3.1 Report 5 (`…_5.md`)

| ID | Original finding | Status | How established |
|---|---|---|---|
| R5-H1 | IGDS Boxes 18/20 re-populated at the filing seam | **Resolved** | **Verified live.** A non-IGDS org with Box 8 = −62.99 was filed. `boxes` and `filing_declaration.boxes` carry 18 = 0, 19 = 0, 20 = 0 and `igds_section: not_applicable`. The shared `_derive_igds_boxes` helper is used at compute-initial, apportionment-restore and `file_return` (`return_service.py:100, 988, 1123, 1615`). Residual in R9-L3. |
| R5-H2 | Published Owner credentials live-valid | **OPEN** | **Verified live.** `POST /auth/login/` with the published pair returned 200 with a working session. See R9-H1. |
| R5-H3 | Dev stack, plaintext, `Secure`-less cookie | **OPEN** | **Verified live.** See R9-H2. Partial improvements: CORS exact-origin, web HSTS, `session_hint` `Domain=jesspete.shop`. |
| R5-M1 | Seeded demo org returns HTML 404 for its Owner | **Resolved** | **Verified live.** `GET /{demo-org}/` returned 200 JSON, `accounts/` returned 200 and `gst/returns/` returned a 200 list. |
| R5-M2 | DEBUG-HTML error shape on authenticated JSON routes | **OPEN** | **Verified live.** A malformed-UUID path and wrong sub-routes return Django's DEBUG technical 404 HTML. See R9-L1. |
| R5-L1 | Redirect guard backslash-blind | **Resolved** | `safeRedirect` is referenced 5 times in `login/page.tsx` (the import plus the call sites; the P201 commit says all three login sites adopt it). **Verified executed:** 8/8 vitest rows pass. Not browser-verified. |
| R5-L2 | Negative GST rate silently zero | **Resolved** | **Reasoned (code read).** `calculation_service.py` raises typed `gst_rate_negative`. |
| R5-L3 | Frequency binding skipped when org frequency unset | **Resolved** | **Verified live for the set-frequency path.** A MONTHLY create against a QUARTERLY org gave 400 `filing_frequency_conflict`. The unset-frequency branch is **Reasoned** (changelog and commit only). |
| R5-L4 | Duplicate-window pre-check ignores `return_type` | **Resolved** | **Reasoned.** The P201 commit makes it same-type only, and the cross-type trigger body is present in the schema (v1.2.58). Not executed. |
| R5-I1 | Pagination `next` leaks `http://localhost` | **Resolved** | **Reasoned** (changelog D7). The live list had no next page. |
| R5-I2 | Shared-mirror cross-talk | **Persists** | **Verified.** The demo user lists 7 orgs, six of them earlier audit artefacts. |
| R5-I4 | Static health version | **Partly** | `build_sha` now appears on the live health body (**Verified**). `version` still reads `1.0.0` because it is derived from `pyproject.toml`'s `version = "1.0.0"`. See R9-I3. |
| R5-I5 | TOTP ladder not live-fired | **Still not fired** | I did not fire it either (§6.4). |

### 3.2 Report 4 (`…_4.md`)

| ID | Status | Evidence |
|---|---|---|
| N-1 High (IGDS file seam) | **Resolved** | Same as R5-H1. |
| N-2 Frequency-NULL bypass | **Resolved** | Same as R5-L3. |
| N-3 Type-blind duplicate skip | **Resolved** | Same as R5-L4. |
| N-4 Lock "cap" is copy-only | **Resolved, with a new trade-off** | The 10th lock now writes a 100-year window (`DEVICE_LOCK_CAP_WINDOW`, `mfa_service.py`). This is real enforcement, but see R9-L2. **Reasoned.** |
| N-5 Email-verification login gate hampers E2E | **Persists (by design)** | Self-registered accounts cannot sign in without the emailed link and the mirror uses the console email backend. I did not complete the register → login flow live (outage). |

### 3.3 Report 3 (`…_3.md`)

| ID | Status | Evidence |
|---|---|---|
| N-1 Redirect backslash | **Resolved** | As R5-L1. |
| N-2 Negative-rate silent zero | **Resolved** | As R5-L2. |
| N-3 Doc-headline drift | **Partly resolved, recurs** | `AGENTS.md` now says the changelog and `scripts/status_manifest.json` are the status surfaces. The same file's first lines still read "At P201: pytest 3504 · vitest 1287" while the metrics table says 3594 / 1312. See R9-I5. **Verified (read).** |
| N-4 Range-pinned deps | **Resolved** | `pyproject.toml` pins `django-ratelimit==4.1.0` and `requests==2.34.2`. **Verified (read).** |
| N-5 F5 vs FILED-F8 overlap relies on an invariant | **Resolved** | P201 leg B extends the trigger and service sibling set across types; the cross-type trigger text is present in `database_schema.sql` (v1.2.58). **Reasoned** (SQL read, not executed). |
| N-6 Live E2E unverifiable | **Superseded** | Live E2E is executable. See §6. |

Also from rounds 1–2 as re-graded in rounds 3–5:

- **M-03** (split-host reload bounce) has a code fix. The live login now sets `session_hint` with `Domain=jesspete.shop` (**Verified** in `Set-Cookie`). The browser reload itself was not re-tested, so the end behaviour is **Reasoned**.
- **H-04** (cookie `Secure`) is still open (R9-H2).

---

## 4. Deep dives

### 4.1 MFA (TOTP, recovery, step-up, WebAuthn)

Verdict: **the cryptographic and state-machine design is sound.** I found no authentication bypass and no secret-handling defect. I read `mfa_service.py` in full (1,049 lines), the MFA branch of `auth_service.py`, and the `webauthn_service.py` anchors.

What I confirmed by reading the code (all **Reasoned**; I could not exercise these live, see §6.4):

- **Constant-time compare:** `hmac.compare_digest` over a ±1-step window.
- **Anti-replay:** the pin moves into the `UPDATE ... WHERE last_used_counter < matched` (`_record_success`). A second concurrent writer using the same code loses and gets `invalid_totp`.
- **Lock ladder:** it is atomic per row. The failed-attempt counter uses an `F()` expression, and the rung and window are picked inside the `UPDATE` through `Case(When(...))`.
- **At-rest and ceremonies:**
  - The secret is Fernet-sealed.
  - Enrolment and confirm require a password re-auth and lock the `AppUser` row `FOR UPDATE`.
  - `uq_totp_device_live` backstops a double begin.
  - `confirm_enrollment` blacklists all sessions on arming.
- **Recovery codes:** 128-bit, single-use, input normalised. They work while the device is locked, which is safe because the 32-hex space is not guessable.
- **Step-up:** bound to the session `sid`, scope-stamped for `filing` and `role_grants`, 300 s TTL. A sid-less caller is refused (fail-closed).
- **Deactivation:** requires the password and a fresh step-up.
- **WebAuthn:** `UserVerification.REQUIRED`, sign-count regression refused as a typed clone signal, a 120 s challenge TTL, and the RP ID and origin are knob-bound.

Observations (new findings are R9-L2 and R9-M2 in §5):

1. **Permanent lock via the no-code probe (R9-L2, Low).** A correct-password request with no `totp_code` calls `_record_wrong_code`. This is by design (the P194 oracle mitigation). The ladder is 15 min, 60 min, then 24 h for locks 3–9, and the 10th lock is a **100-year** window. Only a recovery code clears it, and a successful login resets the ladder. A party who knows the password but not the factor can therefore lock the legitimate owner's TOTP device with no TOTP guesses at all. This takes roughly eight days of un-reset probing, and the owner is not locked out of recovery if the codes were saved. It is an availability trade-off the repo states openly. It becomes serious only for owners who have lost their recovery codes, because no support unlock path is documented.
2. **Login and step-up share the one-time-code budget.** A code consumed at login cannot be reused for step-up. A filer who just logged in must wait up to 30 s for the next code (the `matched <= last_used_counter` check). This is by design and a UX note only.
3. **Grandfather window.** `_gate_privileged_enrolment` lets a privileged factor-less user through the seam gate until `mfa_enrolment_deadline` (14 days). The demo Owner (created 2026-12-13) has MFA **disabled** (`GET /auth/mfa/` → `{"enabled": false}`) and **filed an F5 live**. See R9-M2.
4. **`confirm_enrollment`** discards the boolean from `_record_success`. The device row is locked `FOR UPDATE`, so this is not exploitable. It is a consistency nit only.

**Live MFA probes: none executed to completion.** The only live MFA evidence is `GET /auth/mfa/` (status). The demo account is shared, so I did not arm MFA on it (arming blacklists all of its sessions). A fresh account cannot log in without the emailed link. See §6.4.

### 4.2 GST returns (F5 / F7 / F8) and IRAS alignment

I read `return_service.py` around the IGDS helper and `file_return` (lines 60–140 and 1520–1760), `calculation_service.py` `calculate_line_gst`, the F5 box model in `AGENTS.md`, and the views and URL map. **I did not read the 2,800-line service in full. The F8 and apportionment bodies were not read** (they are covered by the live run only for the standard-filer F5 path).

**Live results (Verified)** on `AUDIT-R9-2EB7D8`. Inputs: a sales invoice (3 × 100.05 SR 9%, 500 ZR, 2 × 250 ES) and a purchase bill (1000 TX, 200 TX-E, 50 BL).

| Check | Expected (hand-computed) | Observed |
|---|---|---|
| Line GST 300.15 × 9% (half-up) | 27.01 | 27.01 |
| Journal integrity | debits = credits | TB debit = credit = 2,689.66 |
| Input tax capitalisation | TX-E 18.00 and BL 4.50 go to expense | 6110 = 218.00, 6910 = 54.50, 1600 = 90.00 |
| Box 1/2/3/4 | 300.15 / 500 / 500 / 1,300.15 | 300.15 / 500.00 / 500.00 / 1,300.15 (whole-dollar `filing_amounts`: 300 / 500 / 500 / 1,300) |
| Box 5 (excludes input-tax-denied) | 1,000 | 1,000.00. This matches IRAS's "exclude expenses where input tax is disallowed". |
| Box 6 / 7 / 8 | 27.01 / 90.00 / −62.99 | 27.01 / 90.00 / −62.99 |
| Box 13 (GL revenue) | 1,300.15 | 1,300.15 |
| Boxes 18/19/20 for non-IGDS org | 0 / 0 / 0 | 0 / 0 / 0, declaration identical, `igds_section: not_applicable` |
| Full tax invoice above S$1,000 needs customer address | refuse approve without address | refused with the IRAS simplified-invoice explanation, then approved after the address PATCH |
| Review gate | DRAFT cannot be reviewed or filed | 400 for both |
| Box-13 negative override | refused | 400 `negative_box_value` |
| Override without reason, mass-assign box name, NaN box, blank filing reference | refused | 400 on all four |
| Immutability | re-file and force-recompute of a FILED return refused | `return_already_filed`; "filed return is immutable" |
| Period lock after filing | back-dated invoice approval, void, manual journal in the filed window refused | all three refused with "GST-locked" |
| Frequency pattern | MONTHLY on a QUARTERLY org refused | `filing_frequency_conflict` |
| Late-filing evidence | `filed_late`, `days_late` | `true`, 228. This is correct in Singapore time. |
| Declaration receipt | immutable receipt | `snapshot_sha256` present and `iras_confirmation` stored |
| F7 request | F7 for a FILED F5 | 201 (hyphen route) |

Gaps and issues (new): R9-M1 (manual journals vs GST control accounts), R9-L3 (IGDS docstring vs code), R9-L4 (error message names a nonexistent route), R9-L5 (guide drift), R9-L6 (UEN and GST number not validated), R9-I4 (IRAS submission is out of band), R9-I6 (dashboard refund display).

Regulatory notes:

- **Whole-dollar rule:** Boxes 1–5 and 13 are presented as whole dollars in `filing_amounts` while cents are kept in `boxes`. This matches the F5 form. I verified the presentation, not that the system rounds the same way as myTax for every box.
- **No IRAS integration:** the app records an operator-typed `filing_reference` (any string up to 50 characters) and shows "GST return filed successfully". Submission to IRAS happens out of band. See R9-I4.
- **IRAS rules I checked against the primary source** (the Box 5 exclusion and the S$1,000 simplified-invoice threshold): both match the implementation. I could not check the full IRAS F5 box text for 2026 line by line.

---

## 5. Findings (standard format)

### R9-H1 — HIGH · Published Owner credentials are live-valid and committed in 12+ files (R5-H2, fourth round open)

- **Location:** `docker/env_settings_explained.md`, `docker/run_z_sandbox_tests.sh`, `docker/readme_cloudflare_tunnel_config.md`, `docker/z_sandbox_last_refresh_summary.md`, `apps/web/.env.example`, 7+ `apps/web/scripts/p1xx_screenshots.mjs`.
- **Evidence (Verified):** `POST /api/v1/auth/login/` with the published pair returned HTTP 200 and a working session token (JWT `exp − iat` = 3600 s, `default_org_name` an earlier audit's org). The account is an Owner of 7 orgs, and any visitor can create further orgs and write, as I did.
- **Impact:** anyone reading the public repo owns a write-capable session on the public instance. The shared account now accumulates other people's audit data.
- **Fix:** rotate the account and seed it from `E2E_DEMO_*` env vars only. Remove the literals from docs, scripts and `.env.example`. Gate both hostnames with Cloudflare Access until then. Deactivate the audit orgs.
- **Confidence:** Verified.

### R9-H2 — HIGH · The public host serves the development profile over plaintext (R5-H3, fourth round open)

- **Evidence (all Verified live today):**
  - The API returns Django's DEBUG technical 404 for an unknown route. The page body matched `DEBUG = True` / `URLconf` / `__debug__` markers (3 hits). `/admin/` is mounted (302 to the login page).
  - `http://ledgersg-api.jesspete.shop/health/` returns **HTTP 200 over plain HTTP** (no redirect). The API sends no HSTS header.
  - The login `Set-Cookie` for `refresh_token` has `HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax` and **no `Secure`**. The cause is `secure=not settings.DEBUG` in `_refresh_cookie.py` combined with `DEBUG = True` and `SESSION_COOKIE_SECURE = False` in `development.py`.
  - The web root returned a Next **dev-server** error body with absolute stack frames (`/app/node_modules/next/dist/compiled/…`, `about://React/Server/file:///app/.next/dev/…`) and turbopack HMR script tags. The refresh-token lifetime is the dev profile's 30 days.
  - The API's CSP is **Report-Only**. The web CSP carries `'unsafe-eval' 'unsafe-inline'` in `script-src` (dev). The web host does send HSTS.
- **Impact:** information disclosure (route map, filesystem paths), a refresh token that can travel over HTTP, and weak script-injection defences. All of this sits in front of a login that is itself unprotected (R9-H1).
- **Fix:** run `config.settings.production` and `next start`, enable Cloudflare "Always Use HTTPS" and HSTS on the API host, or put both hostnames behind Cloudflare Access until then. The repo's own docs already say this.
- **Confidence:** Verified.

### R9-M1 — MEDIUM · Manual journals can post directly to GST control accounts and forge document `source_type`

- **Location:** `POST /api/v1/{org}/journal-entries/entries/` (`apps/journal/serializers.py` `JournalEntryCreateSerializer`, `journal_service.py`).
- **Evidence (Verified live):**
  1. A `MANUAL` entry dated 2026-05-15, DR 1010 / CR **2600 GST Output Tax** 10.00, returned **201**.
  2. An entry with `source_type: "SALES_INVOICE"` and no `source_id`, DR 1010 / CR 4000, returned **201** and is stored as a `SALES_INVOICE` entry.
  3. The same manual path **is** blocked inside the filed window (400 "GST-locked") and for a date with no fiscal period (400).
  4. A `grep` over `journal_service.py` found no control-account or `is_system` guard.
- **Description:** the F5 boxes are derived from document lines (Box 6/7) and GL revenue (Box 13). A manual credit to 2600 therefore moves the GL GST liability without moving Box 6. A client-chosen `source_type` also lets a user mint ledger rows that look like system postings, which weakens the audit trail's provenance.
- **Impact:** GL-to-return reconciliation breaks silently in any open period. An internal-control and audit-trail defect, not an external vulnerability.
- **Fix:** (a) refuse manual lines on system GST/AR/AP control accounts unless the caller holds a distinct privileged scope, (b) restrict the API's `source_type` to `MANUAL` and reject the document types without a matching `source_id`, (c) add a GL-vs-F5 reconciliation check to the review step. Regression: one RED-first test per rule.
- **Confidence:** Verified (behaviour). The recommended guards are design proposals.

### R9-M2 — MEDIUM · The filing seam is neither four-eyes nor MFA-enforced in practice

- **Evidence (Verified live):** the same Owner moved a return COMPUTED → REVIEWED → FILED within one second (`reviewed_at` 03:51:56.98, `filed_at` 03:51:57.28 SGT). The account has `GET /auth/mfa/` = `enabled: false` and was **not** asked for step-up or an enrolment. Code: `_gate_privileged_enrolment` passes a privileged but factor-less user until a 14-day deadline.
- **Impact:** the filing action carries no independent check on a single-user organisation, and none of the second-factor controls described in the docs apply to a new Owner for two weeks. This is consistent with the code's stated design, but it is not obvious to a reader who takes the headline claim of step-up on filing at face value. The review step does not enforce a different reviewer.
- **Fix:** (a) enforce MFA enrolment at first privileged action for the Owner role, or shorten the window, (b) add an org-level maker-checker toggle (reviewer ≠ filer) and document the single-user fallback, (c) state the grandfather window next to the "step-up on filing" claim in the docs.
- **Confidence:** Verified (behaviour); Reasoned (intent and policy options).

### Low

| ID | Finding | Evidence | Fix | Confidence |
|---|---|---|---|---|
| **R9-L1** | **Inconsistent error envelope; DEBUG-HTML on API routes.** Domain errors return `{"error":{code,message}}`. DRF serializer errors return `{"field":[...]}` or `{"non_field_errors":[...]}`. Malformed-UUID paths and unknown sub-routes return Django HTML. Cause: DEBUG (R9-H2) plus no JSON 404 handler for `/api/`. | Live: `…/documents/not-a-uuid/` → HTML 404; `…/dashboard/` → HTML 404; serializer 400 shapes. | Install a JSON 404/500 handler for `/api/` and normalise serializer errors into the envelope. | Verified |
| **R9-L2** | **TOTP device lock cap is a 100-year window and the no-code probe charges it** (§4.1, point 1). | `mfa_service.py` `DEVICE_LOCK_CAP_WINDOW`; `auth_service.py` no-code branch calls `_record_wrong_code`. | Document the recovery path and add an operator unlock, or let the cap window be a bounded long wait (the passkey twin's approach). | Reasoned |
| **R9-L3** | **IGDS residual and stale claim.** For a non-IGDS org with a non-zero Box 19 override, `file_return` re-applies the identity arm (18 = Box 8, 20 = 18 + 19). The `_derive_igds_boxes` docstring and the P201 commit message both say the caller refuses this "with a typed ValidationError / `igds_section_requires_approval`". That code string appears **nowhere** in the repo. | `return_service.py:1615-1630`; `grep igds_section_requires_approval` → 0 hits. | Either raise the typed refusal as documented or correct the docstring and commit-message claim. Add a test pinning the chosen behaviour. | Reasoned (not exercised live) |
| **R9-L4** | **Error message names a nonexistent route.** The `return_already_filed` message says `POST …/gst/returns/{id}/request_f7/`. The real route is `request-f7/`. | Live: underscore route → 404; hyphen route → 201. Source: `return_service.py:1382`. | Fix the string. | Verified |
| **R9-L5** | **Guide drift.** `API_CLI_Usage_Guide.md` documents `POST …/returns/{id}/generate/` in at least 8 places. That route does not exist. The recompute is `POST …/returns/{id}/` (`?force=true`). A P20 erratum exists at line 459, but later sections repeat the error. | Live: `/generate/` → 404; detail POST → 200 COMPUTED. | Sweep the guide and add a doc test that greps documented routes against `urls.py`. | Verified |
| **R9-L6** | **UEN and GST registration numbers are accepted without checksum or format validation.** Org created with UEN `207191428K` and GST no. `M7191428K`; a supplier with `M12345678X` also accepted. The UEN checksum is registered as parked in the repo's own plan. | Live: 201 for each. | Validate formats and the UEN check character. Wrong values break InvoiceNow/Peppol routing and invoice validity. | Verified (acceptance); Reasoned (impact) |
| **R9-L7** | **Validation text leaks Python repr.** `Invalid value for 'box13_total_revenue': Decimal('-5') …` | Live 400 body. | Format the value as a plain number. | Verified |
| **R9-L8** | **Dashboard threshold field is ambiguous.** `gst_threshold_amount` is "SGD 1,300.15" (current turnover), beside `gst_threshold_limit` "SGD 1,000,000.00" and `gst_threshold_utilization: 0`. | Live dashboard body. | Rename to `current_turnover` or show a percentage with two decimals. | Verified |

### Informational

- **R9-I1 — Outage during the audit.** Both hostnames returned 502 and then 530 from about 19:53 UTC. Cause unknown. See §0 row 5.
- **R9-I2 — Shared-mirror state.** The demo user lists 7 orgs, 6 of them from earlier rounds, 4 deactivated. Test data from different audits mixes on one account.
- **R9-I3 — Health version.** `version: "1.0.0"` comes from `pyproject.toml` while the product is 3.99.x. `build_sha` is the useful field and is present.
- **R9-I4 — IRAS submission is out of band.** The app records an operator-typed `filing_reference` (arbitrary string) and answers "GST return filed successfully". There is no outbound call. The copy can be read as "submitted to IRAS". Consider "recorded as filed" and a prominent "submit via myTax first" gate. Whether IRAS offers a submission API suitable for this product is **Unverified**.
- **R9-I5 — Doc drift persists.** `AGENTS.md` lines 1–12 cite P201 counts (3504 / 1287) while the body table says 3594 / 1312.
- **R9-I6 — Refund visibility.** After filing a −62.99 net-refund return the dashboard still shows `gst_payable: 0.0000`. A refundable amount is not shown.
- **R9-I7 — Step-up UX.** Login and step-up share one TOTP counter. See §4.1, point 2.

---

## 6. Live E2E — executed scenarios and results

All scenarios ran against `https://ledgersg-api.jesspete.shop` with `Origin: https://ledgersg.jesspete.shop`. Timings are single-sample round trips through Cloudflare (typically 215–490 ms).

### 6.1 Platform / transport probes

| # | Probe | Observed | Verdict |
|---|---|---|---|
| P1 | `GET /health/` and `/api/v1/health/` | 200 `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"93038159…"}` | Pass |
| P2 | CORS preflight from `https://evil.example` | 200 with **no** `Access-Control-Allow-Origin` | Pass |
| P3 | CORS preflight from the web origin | exact ACAO, `ACAC: true`, `max-age 86400` | Pass |
| P4 | Unknown route / malformed UUID | Django DEBUG technical 404 HTML | **Fail** (R9-H2, R9-L1) |
| P5 | `http://` API health | 200, no redirect | **Fail** (R9-H2) |
| P6 | Unauthenticated `GET /organisations/` | 401 JSON | Pass |
| P7 | `GET /api/v1/` root | JSON; docs link `https://docs.ledgersg.sg/api` | Info |
| P8 | Demo login | 200; token pair in `tokens`, refresh cookie without `Secure`, `session_hint` with `Domain=jesspete.shop` | Mixed |
| P9 | Web root | 307 to `/dashboard`; HSTS, CSP, COOP/CORP present; dev-server error body | Mixed (R9-H2) |

### 6.2 Business scenario (org `AUDIT-R9-2EB7D8`, GST-registered, QUARTERLY)

| Step | Action | Result |
|---|---|---|
| S1 | Create org with GST details | 201; COA, tax codes (SR/ZR/ES/TX/TX-E/BL … at 7/8/9%) and fiscal setup seeded |
| S2 | Create customer with `<script>` in the name; create supplier | 201, 201. The name is stored and returned as JSON text, not interpreted by the API. **UI rendering of that string was not tested.** |
| S3 | Create sales invoice (SR, ZR, ES lines) | 201; line GST 27.01, `total_incl` 1,327.16 |
| S4 | Approve above S$1,000 without customer address | 400, correct IRAS explanation. After PATCHing the address, approve gave 200 `INV-00001`. |
| S5 | Create and approve purchase bill (TX, TX-E, BL) | 200 `BILL-00001`; trial balance balanced |
| S6 | Create QUARTERLY F5 periods, generate Q1 | Boxes as §4.2 |
| S7 | Review, file | 200, 200; FILED with declaration hash |
| S8 | Negative cases (§4.2 table) | all refused as expected |
| S9 | Period-lock cases | refused as expected |
| S10 | Manual-journal cases | **R9-M1** |
| S11 | Bank account; receipts 1,000.00 and 327.16 against INV-00001 | 201, 201. Over-allocation (400 > 327.16 outstanding) refused; negative amount refused; the invoice moved to `PAID` with `amount_due 0.0000`. |
| S12 | Reports | Aged receivables empty after settlement (correct); dashboard `cash_on_hand` 1,327.16 (does not include the 20.00 posted to cash by my manual journals, which post to 1010 rather than the bank account's 1100) |
| S13 | Tenant isolation | Doc id from org A requested under org B (same user) → 404. A random org UUID the user is not a member of → 403 `unauthorized_org_access`. |
| S14 | F7 request | `request-f7/` → 201 draft F7 for the FILED period |
| S15 | Future-period creation (2027 Q1) | 201 (draft only). I did not attempt to file it. |

### 6.3 What the live run adds over round 5

- R5-H1 is now closed with a non-zero Box 8, which was the round-5 gap.
- R5-M1 (demo org 404) is closed.
- CORS and cookie-domain improvements are live.
- New: R9-M1, R9-M2, R9-L4, R9-L5, R9-L6, R9-L7.

### 6.4 Not executed (outage at ~19:53 UTC) — harness delivered, re-run advised

1. Wrong-password vs unknown-user login parity (state-blindness).
2. Tampered-JWT, `alg: none` and expired-token handling.
3. Register, duplicate register and unverified login parity; weak-password rejection.
4. Unauthenticated MFA / step-up endpoint responses.
5. WebAuthn passwordless `begin` parity for known and unknown emails.
6. Refresh-token rotation and replay (the cookie jar was captured earlier, but the probe was cut).
7. TOTP lock ladder (intentionally not fired on a shared account).
8. Browser checks (page reload after login, UI rendering of the `<script>` contact name).

Rounds 3–5 report probes 2–5 as passing; I did not re-verify them.

The harness files (`audit-e2e/lib.py`, `s1.py`–`s4.py`) are copied next to this report. They log in with the published demo pair, create their own org and run §6.2. Re-run them only against a throwaway stack.

---

## 7. Verification ledger

| Item | Method | Result |
|---|---|---|
| Clone, history, doc set | `git clone`, `git log`, `git diff --stat 32b26fbe..HEAD` | 433 files and about 19.5k insertions since report 4/5's commit |
| Previous reports 3/4/5 | Read | Matrices in §3 |
| IGDS helper / `file_return` | Read `return_service.py:60-140, 1520-1760` | Matches the live observation |
| `calculate_line_gst` | Read | Negative-rate refusal present |
| `mfa_service.py` | Read in full, 1,049 lines | §4.1 |
| `auth_service.py` MFA branch, `webauthn_service.py` anchors | Read / grep | §4.1 |
| `safe-redirect` unit tests | `vitest run` | 8/8 pass |
| Live scenarios | ~70 HTTPS calls | §6 |
| Backend suites, `tsc`, eslint, Playwright | Not run | Unverifiable here |
| IRAS Box 5 / Box 7 rules | `web_search` (IRAS completing-GST-returns page and mytax F5 help) | Implementation agrees |

---

## 8. Recommendations (priority order)

1. **R9-H1 / R9-H2:** remove the published credentials and run production settings or an access gate. No real data should enter this stack before then.
2. **R9-M1:** control-account and `source_type` guards on manual journals, with a GL-vs-F5 reconciliation line in the review step.
3. **R9-M2:** decide and document the filing-seam policy (MFA at first privileged action; optional maker-checker).
4. **Docs and message fixes** (R9-L4, R9-L5, R9-L7, R9-I5): small, and the first two can be caught by a route-vs-docs test.
5. **R9-L6:** UEN and GST number validation.
6. **R9-L2 / R9-L3:** document or soften the 100-year lock; reconcile the IGDS docstring with the code.
7. Re-run the harness plus the §6.4 probes once the stack is back, and run `bash docker/run_z_sandbox_tests.sh` on a Docker host to turn the Reasoned rows into Verified.

## 9. Limitations and hand-off

- **Not done:** PDPA legal review, Peppol certification, an IRAS submission test, a load or performance test and full-suite test execution.
- **Not committed or pushed.** I have no repository credentials in this environment. The only changes are this report and the harness copy, outside the cloned repo.
- **Left on the live system:** the `AUDIT-R9-2EB7D8` org and its data (§0 row 7). Please remove it.
- **Judgement calls:** I rated R9-M2 Medium because the behaviour is by design but the claim is easy to misread. If the operator confirms single-user orgs are an accepted tier, downgrade it to Low.
