# LedgerSG — Independent Code Review, Regulatory Audit, Remediation Validation & Live E2E Report (Round 5)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` — `main` @ `32b26fbe` ("Create Independent_Code_Review_Audit_Report_2026-12-12_4.md"), cloned fresh this session. No application commit exists after P200 (`51fc0dfa`); the four prior audit reports are the only later commits. |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/health/` (API) |
| **Mode** | C (audit/review) + remediation-status validation of reports 1–4 + live black-box E2E. **No application code in the target repo was modified.** |
| **Focus** | MFA/TOTP, GST F5 return implementation, IRAS alignment, resolution status of the four earlier audit reports |
| **Skills applied** (from `skills/skills-catalog.md` §6) | `code-review-and-audit` (severity taxonomy, finding format, manual fallback — its Python orchestrator was **not** run), plus the catalogue's security-hardening, evidence-driven-testing and journey-testing conventions applied manually. I read only the head of the `code-review-and-audit` SKILL.md. |
| **Live test window** | 2026-12-12 ≈ 19:50 → 20:10 UTC (Cloudflare edge `SEA`) |

---

## 0. Honesty ledger — read before relying on this report

Confidence vocabulary: **Verified** (I executed it or read the exact line and observed the result) · **Reasoned** (inferred from code I read, not executed) · **Assumed** · **Unverifiable**.

**What I did and did not do**

1. **The six named docs are ~1.3 MB and were not read in full.** Read: the head (~30 KB) of `AGENTS.md`; the full outlines plus the key sections of audit reports 1, 3 and 4; the headings and finding titles of report 2 (its resolution status came from report 3's matrix and my own live checks); targeted greps of `docker/README.md`, `docker/run_z_sandbox_tests.sh`, `scripts/bootstrap_demo_substrate_session40.sh` and the skills catalogue. `CLAUDE.md`, `README.md`, `DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` and `Project_Architecture_Document.md` were consulted only by grep and short reads. **`docker/env_settings_explained.md`, `docker/z-sandbox-tests-execution_SKILL.md` and `docs/z-dev-sandbox_containers_start_log_4.md` were not opened by me this round.** I relied on their content as quoted in reports 1/3/4, plus my own live probes. Treat the project-understanding section as secondary-source.
2. **I did not run the repo's test suites** (3,451 pytest / 1,279 vitest / 86 Playwright are claimed). This sandbox has Python 3.11 without the project dependencies, and has no Postgres 17 + RLS schema or Redis mirror. All test-count claims are **Unverifiable here**.
3. **No browser.** The E2E was driven at HTTP/API level against the live public URLs, plus HTTP-level probes of the web front-end (SSR HTML). UI behaviours (the reload-bounce, modals, a11y, the redirect guard) are **not browser-verified**.
4. **Source review was targeted, not exhaustive:** `mfa_service.py` (login verify, ladder, step-up, privileged gating), `return_service.py` (`create_return_periods`, `generate_f5` compute, `file_return`), `calculation_service.py` (rate path), `gst/views.py` (file view), serializer field names, `_refresh_cookie.py`, settings greps. The rest of the ~7,000 files was not reviewed.
5. **Test-data hygiene.** I used the documented sandbox demo account (`demo@ledgersg.sg`; its password is published in the repo and I deliberately do not reproduce it here). I registered no account I could log into, because email verification is now a hard login gate and the verification link only appears in the API container's log, which I cannot read. All writes went into one new organisation that I created (`AUDIT-R5-DB77B Trading Pte Ltd`). I also temporarily enrolled and then disabled MFA on the demo account (§7.3 cleanup ledger). **I did not touch the pre-existing demo org's data and did no load or DoS testing.**
6. Python's default urllib User-Agent is blocked at the Cloudflare edge (error 1010); I used a `curl/8.5.0` User-Agent, which is the same fingerprint the repo's own scripts present. This is not a security-control bypass, but it is a fact for future scripted testers (R5-I1).

---

## 1. Executive summary

LedgerSG is a mature, heavily self-audited Django 6 / DRF / PostgreSQL-RLS / Next.js 16 platform. The remediation waves P193–P200 closed most earlier findings, and I **re-verified many of them live**. The GST arithmetic, F5 period gates, MFA lifecycle and step-up gate all behaved as documented.

**The headline result of this round is that the High finding that report 4 raised on code-reading alone is real and reproduces live.** For a non-IGDS organisation, `file_return` writes IGDS-only Boxes 18/20 into the immutable FILED record and its filing declaration. The earlier "H-03 resolved" claim is therefore only half true. It is also not caught by any test: the P193 IGDS test file covers compute and the SQL twin, and has no file-seam test.

| Severity | New this round | IDs |
|---|---:|---|
| Critical | 0 | — |
| **High** | **1** | R5-H1 — IGDS Boxes 18/20 leak into every non-IGDS FILED return and its declaration (**Verified live**) |
| **Medium** | **2** | R5-M1 — pagination `next`/`previous` URLs point at `http://localhost/…` · R5-M2 — contact `contact_type` is silently ignored, so supplier contacts become customers and purchase bills accept non-suppliers |
| **Low** | **5** | R5-L1 org filing-frequency is freely mutable, so the binding is bypassable · R5-L2 monthly generator anchors backward (quarterly anchors forward) · R5-L3 declaration SHA-256 covers the *computed snapshot*, not the *as-filed boxes* · R5-L4 FILED re-file remedy text still misleading · R5-L5 inconsistent MFA error codes/field names |
| Informational | 3 | R5-I1 CF edge blocks default script UAs · R5-I2 step-up window is not scope-bound or single-use · R5-I3 `mfa_required` oracle remains by design |

**Still open from earlier rounds (re-verified live this session):** H-2 dev-mode stack on the public internet, H-3 published demo Owner credential, H-04 (refresh cookie without `Secure`; plaintext HTTP accepted), M-03 split-host reload bounce (documented, not browser-verified), plus the code-level carry-overs R3-N1 (redirect guard), R3-N2 (negative rate → zero GST) and R4-N3 (type-blind duplicate-window pre-check).

**Top actions**

1. Fix R5-H1 with a single IGDS-gated derivation helper used by compute, file, amend and F7. Add a non-IGDS compute→file regression test. Reconcile already-FILED rows through the amendment trail (query in §9).
2. Before any real data goes behind the tunnel (operator items): run `config.settings.production` plus `next build && next start`, rotate or remove the published demo password, block `/admin/` at the tunnel, and enable Cloudflare "Always Use HTTPS".
3. Fix R5-M1 (use `USE_X_FORWARDED_HOST`/forwarded-proto settings or emit relative pagination links) and R5-M2 (reject unknown fields on contact create; require `is_supplier` on bills).

---

## 2. Project understanding (secondary-source; see ledger item 1)

- **Stack:** Django 6 + DRF (`apps/backend`), PostgreSQL 17 with 7 domain schemas, FORCE-RLS and `NUMERIC(19,4)` money, Redis, Celery; Next.js 16 / React 19 (`apps/web`). SQL-first: `database_schema.sql` is the source of truth and all models are `managed = False`.
- **Request chain:** JWT → `TenantContextMiddleware` (`SET LOCAL app.current_org_id/user_id`; read-only transaction for safe methods since P144) → thin views → services. Typed domain errors are mapped centrally; `ObjectDoesNotExist` → 404 since P193.
- **Auth/MFA:** access JWT (JS memory), refresh JWT in an HttpOnly cookie (`Path=/api/v1/auth/`, `SameSite=Lax`, `Secure = not DEBUG`). TOTP is opt-in with Fernet-sealed secrets, 8 × 128-bit recovery codes, an anti-replay counter pin and a device lock ladder. A 5-minute **session-bound step-up window** gates twelve registered scopes. Passkeys are supported. A 14-day enrolment window applies to privileged roles.
- **GST:** tax-code catalogue with rate history (7 % → 8 % → 9 %), a line-level half-up calculation service, and a return service for F5/F7/F8. A DB overlap trigger, a frequency echo-check against the org's own setting and a staleness gate protect filing.
- **Live topology:** "z-dev-sandbox" Docker mirror (`config.settings.development`, Next **dev** server) exposed via Cloudflare Tunnel as two hostnames (web :3000, api :8000), per `docker/README.md` §External access. The hostnames are `session_hint`-split, which is the documented reload-bounce cause.

---

## 3. Audit plan (executed)

| Phase | Activity | Evidence |
|---|---|---|
| A | Clone; read the head of AGENTS.md; read prior reports; read skills catalogue | §0 |
| B | Code audit — MFA (`mfa_service.py`): lock ladder, replay pin, step-up, privileged gating | §5 |
| C | Code audit — GST (`create_return_periods`, `generate_f5`, `file_return`, rate path) | §6 |
| D | Re-validate every prior finding at HEAD by code read and/or live probe | §4 |
| E | Live E2E, 9 scripted scenarios (S0–S9) against the public URLs | §7 |
| F | Report | this file |

---

## 4. Resolution status of the four prior reports

Basis: code read at `32b26fbe` (**CR**) and/or live probe on 2026-12-12 (**LIVE**). "Claimed" means the repo's remediation notes say it is fixed and I could not independently check.

### 4.1 Report 1 (`…_1.md`, audited `189b1cf9`)

| ID | Finding | Status now | Evidence |
|---|---|---|---|
| H-1 | GST periods may overlap / frequency ignored | **Resolved** (with a residual, R5-L1) | LIVE: monthly request against a quarterly org → 400 `filing_frequency_conflict`; after I changed the org to MONTHLY, a monthly Oct-2026 request inside the Q4 draft → **409 `overlapping_period`**. CR: org-row lock + closed-interval predicate. **Verified** |
| H-2 | Dev stack on the public internet | **OPEN (operator)** | LIVE: Django DEBUG 404 page (URLconf listing) on `/api/v1/zzz-nope/`; `/admin/login/` → 200; web `/` HTML carries Turbopack HMR client and `/app/node_modules/...` stack frames; `/__nextjs_original-stack-frames` answers 400 (dev endpoint present); web CSP `script-src 'unsafe-eval' 'unsafe-inline'`; API CSP still `Report-Only`; access token lifetime 3,600 s. **Verified** |
| H-3 | Published Owner credentials work | **OPEN (operator)** | LIVE: the repo-published `demo@ledgersg.sg` credential logs in (HTTP 200) and lists orgs. Also still hard-coded in `docker/run_z_sandbox_tests.sh` (L166, L202). **Verified** |
| M-1 | Ghost-ID writes → HTTP 500 | **Resolved** | LIVE: ghost approve → 404 `not_found`; ghost generate → 404; ghost file → 404; ghost GET → 404. Ghost **void** returned 400 "Void reason is required" because validation runs before lookup, so the void→404 leg is *not* shown by my probe. CR: `ObjectDoesNotExist` mapping in `common/exceptions.py:317-331`. **Verified** (approve/generate/file) |
| M-2 | `mfa_required` is a password oracle | **Accepted-risk posture** (see R5-I3) | LIVE: correct password, no code → 401 `mfa_required`; wrong password → `invalid_credentials`. Behaviour unchanged; the docstring now states it honestly. **Verified** |
| M-3 | No cumulative TOTP cap | **Resolved** (see N-4 caveat in §5) | CR: `DEVICE_LOCK_LADDER_MINUTES = (15, 60, 1440)`, atomic `F()` counters, `lock_count` reset on success/recovery. Live lock not exercised (I did not want to lock the shared demo account). **Reasoned** |
| M-4 | Filing lateness not recorded | **Resolved** | LIVE: Q3 filed 2026-12-13 SGT vs due 2026-10-31 → `filed_late: true`, `days_late: 43`; the pre-filing list shows `filing_late: true`. CR: serializer-derived (`_filed_days_late_p193`), stored inputs are `filed_at` + `filing_due_date`. **Verified** |
| L-1 | Register enumeration | **Resolved** | LIVE: new, duplicate and existing (`demo@…`) emails all return the identical 201 body; unverified login → the same 401 `invalid_credentials` as wrong password and unknown user. **Verified** |
| L-2 | `/health/` discloses internals | **Resolved** | LIVE: body is `{"status","database","version"}` only. **Verified** |
| L-3 | Tax-code rows ambiguous | **Resolved** | LIVE: rows now carry `is_current`, `effective_from`, `effective_to`. **Verified** |
| L-4 | Dead-route remedy text | **Partially resolved** (R5-L4) | LIVE: the message now names the right route, but for a **FILED** return it still advises "compute the return first", which can never apply (generate refuses: "immutable. Use the amendment flow"). **Verified** |
| L-5 | `access_expires` hard-coded 15 min | **Resolved** | LIVE: `access_expires` = login time + 1 h = JWT `exp − iat` (3,600 s). **Verified** |
| L-6 | AGENTS.md headline drift | **Not resolved** | CR: `AGENTS.md` still opens "Version 3.99.33 … P144 note … 2522 tests" while the current matrix is P200 (3,451). The header-drift class recurs (R3-N3). **Verified** |
| L-7 | Format-only UEN validation | **Resolved as disclosure** | LIVE: the 400 text ends "Format validation only". **Verified** |
| I-6 / M-03 | Split-host reload bounce | **OPEN (documented)** | `docker/README.md` row 20. Not browser-verified. **Reasoned** |

### 4.2 Report 2 (`…_2.md`, audited `189b1cf9`)

| ID | Finding | Status now | Evidence |
|---|---|---|---|
| H-01 | Credential forms leak passwords via URL | **Resolved** | LIVE: SSR `/login/` and `/register/` render `<form … method="post">`. **Verified** (SSR HTML; not browser-run) |
| H-02 | F5 overlap | **Resolved** | same as H-1. **Verified** |
| H-03 | Non-IGDS returns populate Boxes 18/20 | **NOT fully resolved** — compute fixed, **file seam still leaks** | LIVE: compute shows `box18=0, box20=0, igds_section=not_applicable`; after filing the same return shows `box18=54.05, box20=54.05`. See **R5-H1**. **Verified** |
| H-04 | Refresh cookie without `Secure`; plaintext HTTP; reflected CORS | **Partially resolved; the HTTP/cookie legs are OPEN** | LIVE: CORS leg fixed (evil origin → no ACAO header; own origin reflected with credentials). `Set-Cookie: refresh_token=…; HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax` — **no `Secure`** (`_refresh_cookie.py:50,63` = `not settings.DEBUG`). `http://ledgersg-api…/health/` → **200**, not a redirect to HTTPS. **Verified** |
| H-05 | Refresh token in browser-readable JSON | **Resolved** | LIVE: login body `tokens` = `{access, access_expires}` only; the refresh token travels only in the cookie. **Verified** |
| H-06 | F8 going-concern asset omission | Not re-verified | Claimed fixed in P195. **Not verified** |
| M-01 | Credentialed CORS to arbitrary origins | **Resolved** | LIVE (above). **Verified** |
| M-02 | Passkey RP ID is localhost | Not re-verified | My probe used a non-existent route (404). **Not verified** |
| M-03 | Split-host reload | OPEN (documented) | — |
| M-04, M-05, M-07, M-09, M-10 | Passwordless/refresh/F8/WebAuthn items | Not re-verified | Claimed fixed in P194/P195. **Not verified** |
| M-06 | Token expiry metadata | **Resolved** | LIVE (see L-5). **Verified** |
| M-08 | Step-up coverage inconsistent | **Partially verified** | LIVE: with TOTP enrolled, `PATCH settings {gst_filing_frequency}` without step-up → **403 `mfa_step_up_required`**; after step-up → 200. The other four new scopes (passkey removal, org deactivation, GST registration toggle, bank details) were not exercised. **Verified** (one of five) |
| L-01, L-03 | F8 checklist / lint | Not re-verified | — |
| L-02 | Unbounded return listing | **Resolved, with a new defect** | LIVE: `?limit=1&offset=0` → `{count, next, previous, results}`. But `next` is `http://localhost/api/v1/…` (R5-M1). **Verified** |

### 4.3 Report 3 and report 4 (their own new findings)

(Both are titled "Round 3"; IDs below are prefixed R3-/R4- to avoid the `N-1` collision.)

| ID | Finding | Status now | Evidence |
|---|---|---|---|
| R3-N1 | Login redirect guard accepts `/\evil.com` | **Open** | CR: `apps/web/src/app/(auth)/login/page.tsx:69,207,273` still `startsWith("/") && !startsWith("//")`. **Verified (code)**; exploitability unverified (no browser) |
| R3-N2 | Negative GST rate silently yields 0 | **Open** | CR: `calculation_service.py:75` `if rate and rate > 0: … else: gst_amount = 0.00`. **Verified (code)**. DB/serializer may reject negatives upstream (not checked) |
| R3-N3 | Doc headline drift | **Open** | see L-6 |
| R3-N4 | Two range-pinned dependencies | Not re-checked | — |
| R3-N5 | F5-vs-F8 overlap protection indirect | Open (registered by the project) | not re-checked |
| **R4-N1** | **File seam re-derives IGDS 18/20 for non-IGDS orgs (High)** | **CONFIRMED LIVE** | CR: `return_service.py:1495-1498` runs unconditionally. LIVE repro in §7. **Verified** |
| R4-N2 | Frequency binding conditional on org field | **Superseded by R5-L1** | LIVE: the org setting is freely mutable, which is a stronger form of the same bypass |
| R4-N3 | Duplicate-window pre-check ignores `return_type` | **Open** | CR: `return_service.py` `GSTReturn.objects.filter(org_id, period_start, period_end).exists()` has no `return_type` filter. **Verified (code)** |
| R4-N4 | TOTP "cap" changes copy, not enforcement | Agreed; informational | CR: `DEVICE_LOCK_CAP = 10` only alters the message; the 24 h rung is reached from the third lock |
| R4-N5 | Email verification is a hard login gate | **Confirmed live** | LIVE: unverified login → generic 401. This blocked self-registered E2E identities, as predicted |

**Tally (rows I could classify):** resolved: **16** (14 verified live or by exact line; 2 by code reasoning only — R1 M-3 and the R1 M-2 posture); partially resolved: **4** (R2 H-03, R2 H-04, R1 L-4, R2 M-08); open: **7** (R1 H-2, R1 H-3, M-03, R1 L-6 / R3-N3, R3-N1, R3-N2, R4-N3; R4-N1 is counted under R2 H-03); **not re-verified by me: 11** (R2 H-06, M-02, M-04, M-05, M-07, M-09, M-10, L-01, L-03; R3-N4, R3-N5 — all F8, passkey, passwordless, lint and dependency-pin items).

---

## 5. MFA deep-dive — verdict

**Design strengths (Verified live unless noted)**

- Enrolment needs a password re-auth (wrong password → 400 `invalid_credentials`). Confirmation needs password plus code; a wrong code → 400 `invalid_totp_code`. Eight 32-hex recovery codes are minted.
- Login: password only → 401 `mfa_required`; wrong code → 401 `invalid_totp`; correct code → 200.
- **Replay protection works:** the same code a second time → 401.
- **Recovery code** (upper-cased) works once; replay → 401.
- **Step-up:** a GST-critical settings PATCH without a fresh window → 403 `mfa_step_up_required` (details carry TTL/scope). After `POST /auth/mfa/step-up/ {totp_code}` it passes. A replayed step-up code → 400. The window is bound to the session `sid`.
- **Deactivation** needs password (wrong → 400) and a step-up; the account returned to `{"enabled": false, "pending": false}`.
- Code (**Reasoned**, read this session): constant-time compare on encoded bytes; conditional `UPDATE` pins the counter (no double-spend race); `F()` increments (no lost updates); the recovery consume is a conditional single-row `UPDATE`; the 15 min → 1 h → 24 h lock ladder keyed on cumulative `lock_count`; the registry-checked step-up scopes fail closed on an unregistered scope; the privileged-role enrolment gate refuses when the deadline is absent or past.

**Weaknesses and observations**

| ID | Sev | Finding | Conf. |
|---|---|---|---|
| R5-I2 | Info | **The step-up window is user+session-level, not scope-bound or single-use.** `require_step_up(user_id, scope, sid)` uses `scope` only for registry membership and error details. One fresh code therefore opens *every* gated seam (filing, role grants, MFA deactivation, GST settings…) for 300 s. This is the GitHub-sudo model, so it is acceptable, but it should be in the threat model; a high-value seam (`filing`, `role_grants`) could demand a window stamped for that scope. | Reasoned (code) |
| R5-I3 | Info | `mfa_required` still confirms the password (live). The 5-strike ladder now also charges the no-code probe per the docstring (not live-exercised). Credential-stuffing signal remains; per-IP/per-account throttles and the device ladder bound it. | Verified (behaviour) |
| R5-L5 | Low | **Inconsistent contract:** confirm → `invalid_totp_code` (field `code`), login/step-up → `invalid_totp` (field `totp_code`); confirm requires a `password` the API guide may not stress. Clients must special-case. Not a security defect. | Verified |
| R4-N4 | Info | The "cap" is copy-only; the practical ceiling is ≈ 5 guesses/day after the third lock (≈ 0.5 %/yr at 3×10⁻⁶ per guess — arithmetic from the code's own constants). A password-holder can lock the victim for 24 h; recovery codes bypass the lock by design. | Reasoned |
| — | Info | A **race residue**: `_record_wrong_code` reads `lock_count` in a separate query before the conditional lock `UPDATE`. Two concurrent crossings could pick the same rung. Impact is a window one rung short, not a bypass. | Reasoned |
| — | Policy | 14-day grace lets a factor-less privileged Owner file GST (the demo user did, with no MFA). **That is the documented design** (report 2 I-02), not a defect. Regulatory note: IRAS does not mandate MFA in third-party software; this is a security-posture choice. | Verified (live filing without MFA) |

**Not exercised live:** a device lock event (to avoid locking the shared demo account), passkeys/WebAuthn, the org-level MFA policy, and the other four new step-up scopes.

---

## 6. GST return deep-dive — verdict

**Arithmetic and gates (Verified live)** — Q3-2026 hand calculation (all SGD):

| Item | Net | GST |
|---|---:|---:|
| Sales SR 1,000.00 | 1,000.00 | 90.00 |
| Sales SR 100.05 | 100.05 | 9.0045 → **9.00** |
| Sales SR 0.50 | 0.50 | 0.045 → **0.05** (half-up) |
| Sales ZR export | 500.00 | 0 |
| Sales ES exempt | 200.00 | 0 |
| Credit note SR | −100.00 | −9.00 |
| Purchase TX | 400.00 | 36.00 |
| Purchase TX-E (input tax denied) | 100.00 | 9.00 (not claimable) |

| Box | Expected | System (compute) | Match |
|---|---:|---:|:--:|
| 1 Std-rated supplies | 1,000.55 | 1,000.55 | ✔ |
| 2 Zero-rated | 500.00 | 500.00 | ✔ |
| 3 Exempt | 200.00 | 200.00 | ✔ |
| 4 Total supplies | 1,700.55 | 1,700.55 | ✔ |
| 5 Taxable purchases | 400.00 *(see note)* | 400.00 | ✔ |
| 6 Output tax | 99.05 − 9.00 = 90.05 | 90.05 | ✔ |
| 7 Input tax claimable | 36.00 | 36.00 | ✔ |
| 8 Net GST | 54.05 | 54.05 | ✔ |
| 13 Revenue | 1,700.55 | 1,700.55 | ✔ |
| 18 / 19 / 20 (non-IGDS org) | 0 / 0 / 0 | compute: 0 / 0 / 0 → **after filing: 54.05 / 0 / 54.05** | ✘ at file |

*Box 5 note (**Assumed**):* the system excludes the denied-input purchase from Box 5. I did not re-fetch the IRAS Box 5 wording this session; the earlier round's hand calculation reached the same figure. Confirm against the IRAS "Completing GST returns" guidance before relying on it.

**Other gates (Verified live):** filing requires a `filing_reference` (400 without); a review → file state machine; re-file → 400; regenerate of a FILED return → 400 "immutable… use the amendment flow"; due-date arithmetic (Q3 → 31 Oct; Jan-2027 monthly → 28 Feb 2027); frequency echo-check (400); overlap refusal (409); the rate-by-date guard (a 7 % SR row on a 2026 invoice → 400 "not effective on the document date"); negative price/quantity, discount > 100 (`discount_pct`) and NUL bytes → 400; ghost IDs → 404; pagination returns `{count,next,previous,results}`.

### R5-H1 — HIGH — IGDS Boxes 18/20 leak into every non-IGDS FILED return and its filing declaration (R4-N1, now Verified live)

- **Location:** `apps/backend/apps/gst/services/return_service.py::file_return`, L1495-1498:
  ```python
  gst_return.box18_net_gst_copy = gst_return.box8_net_gst
  gst_return.box20_total_tax = (
      gst_return.box18_net_gst_copy + gst_return.box19_deferred_import_gst
  )
  ```
  `generate_f5` gates the same pair on `igds_approved` (L875-885 and L1017-1022); `file_return` has no gate.
- **Evidence (LIVE, org with `igds_approved = false`, return `afcdd7eb-…`):**
  - After compute: `box18_net_gst_copy: "0"`, `box20_total_tax: "0"`, `igds_section: "not_applicable"`.
  - After `review` → `file`: `GET` shows `status: FILED`, `box18_net_gst_copy: 54.0500`, `box19_deferred_import_gst: 0`, `box20_total_tax: 54.0500`, `igds_section: "not_applicable"`.
  - `filing_declaration.boxes` has 18/20 = 54.0500 while `filing_declaration.computed_snapshot` has 18/20 = 0.0000 (SHA-256 prefix `cdb60848b1ed8d17`). The statutory receipt contradicts itself.
- **Why nothing caught it:** the DB checks `chk_box18_net` / `chk_box20_total` accept either the derived identity or all-zero. The only tests on this area (`tests/gst/test_igds_pair_gating_p193.py`: 4 tests) cover compute apportionment and the SQL twin; there is no `file_return` test (**Verified** by grep).
- **Impact:** every non-IGDS org (the common case) files a return whose IGDS section is populated, which the filer transcribes to myTax. Box 8 itself is right, so there is no payment error, but the immutable record is form-inconsistent. Filed rows are never rewritten, so affected rows need an explicit reconciliation. Severity High (wrong statutory record on the common path); not Critical, because no tax amount changes.
- **Fix:** one `_derive_igds_boxes(gst_return, org_id)` helper, reading `igds_approved` under the existing org/return lock, used by compute-initial, compute-final, **file** and any amend/F7 path (**not read by me**; audit them). For a non-IGDS org it forces 18 = 19 = 20 = 0. Regression tests: (a) non-IGDS compute→file keeps 18/19/20/21 = 0 and `filing_declaration.boxes` equals `computed_snapshot` for those keys; (b) IGDS compute→file with a Box 19 override gives 20 = 18 + 19; (c) Python/SQL parity for both org classes.
- **Confidence:** **Verified** (code + live).

### Other GST findings

| ID | Sev | Finding | Evidence | Fix | Conf. |
|---|---|---|---|---|---|
| R5-L1 | Low | **The frequency binding is only as strong as the org setting, which is freely mutable.** The H-1 remedy compares the request to `Organisation.gst_filing_frequency`. I changed the org QUARTERLY→MONTHLY (`PATCH settings`, no workflow, no period check) while a DRAFT quarterly Q4-2026 existed; a monthly Jan-2027 return was then created. The calendar is now mixed. Overlap gates still prevent a double declaration (monthly Oct → 409), so this is calendar integrity, not misstatement. IRAS assigns the accounting period; a registrant cannot freely re-pattern, so the platform should treat a change as a controlled event. | Live (S8, before the MFA step was corrected; the PATCH was ungated because the demo user had no factor). Step-up gates this PATCH only for factor-holding users | Refuse a frequency change while non-FILED periods exist, or require a documented IRAS-approval attestation; require the field when GST registration is set (also closes R4-N2) | Verified |
| R5-L2 | Low | **Monthly generator anchors backward; quarterly anchors forward.** `start_date = 2027-03-15`, MONTHLY → period `2027-03-01…03-31` (starts before the requested start). The P158 doctrine says "the first anchor at-or-after the start" for quarterly. | Live | Make monthly consistent (round up to the next month start) or document | Verified |
| R5-L3 | Low | **`snapshot_sha256` hashes `declaration_snapshot` (the pre-override, pre-derivation computed values), not `declaration_boxes` (the as-filed values).** The "tamper-evident receipt" therefore does not protect the figures the registrant filed. This is also why R5-H1 left a mismatch no check noticed. The hash is unkeyed and stored in the same row, so it defends only against naive edits. | `file_return` L1560-1578 (code); live: declaration `boxes` ≠ `computed_snapshot` for 18/20 | Hash the canonical JSON of both `boxes` and `computed_snapshot`; consider a keyed HMAC or an append-only audit export | Verified (code + live) |
| R5-L4 | Low | **Re-file remedy text for FILED returns is misleading** ("compute the return first…"). | Live | Branch on status: FILED → "use the amendment flow (F7)" | Verified |
| R3-N2 | Low | `rate < 0` → 0.00 GST silently. | `calculation_service.py:75` | Raise a typed `ValidationError` for `rate < 0` | Verified (code) |
| R4-N3 | Low | Duplicate-window pre-check is not scoped to `return_type = "F5"`. An F8/F7 row on an identical window would silently skip an F5 slot. | `create_return_periods` exists-check | Add `return_type="F5"` | Verified (code) |
| I-1 | Info | "FILED" is self-attested: any non-blank `filing_reference` is accepted (`IRAS-R5-AUDIT-0001`); the platform does not submit to IRAS. | Live | State in UI/receipt; optionally validate the acknowledgement format | Verified |

**Regulatory notes.** I confirmed Box arithmetic, rate-by-date, the Q3 due date and the late-filing flag. **Not assessed:** F7/F8 correctness, apportionment, reverse charge, marketplace boxes, e-invoice/InvoiceNow, PDPA and record-retention obligations, and any IRAS API integration (none exists).

---

## 7. Live E2E scenarios and results

### 7.1 Scenario matrix

| # | Journey | Result |
|---|---|---|
| S0 | Recon: health, DEBUG 404, CORS preflights (evil / own origin), `/admin/`, unauth access, web routes, plain-HTTP | **Findings**: H-2 (DEBUG page, `/admin/` 200, dev web), H-04 (HTTP 200). CORS fixed. Health body minimal |
| S1 | Register new / duplicate / existing; weak password; login unverified / wrong / unknown | Calm register ✔, generic 401 ✔, 12-char minimum ✔ |
| S2 | Demo login; token body, cookie flags, JWT claims, refresh | No refresh in body ✔; cookie lacks `Secure` ✘; 3,600 s lifetime matches `access_expires` ✔ |
| S3 | Create GST-registered Pte Ltd (bad UEN, missing GST no., valid); CoA (65 accounts); tax codes | Validation ✔; `is_current` present ✔ |
| S4 | Contacts; sales invoice (SR ×3 + ZR + ES) → approve; purchase TX + TX-E → approve; guards; ghost IDs | GST 99.05 ✔; guards ✔; ghost 404 ✔; **R5-M2** |
| S5 | Credit note (requires `related_document_id`) → approve; `discount_pct` 150 | ✔ |
| S6 | Periods: MONTHLY vs QUARTERLY org → 400; create 2 quarters; compute Q3 | Boxes ✔ |
| S7 | Review → file (no ref → 400); re-file; regenerate FILED | Gates ✔; **R5-H1** reproduced |
| S8 | MFA: wrong pw, enrol, wrong/right confirm, login ladder, replay, step-up gate, recovery code, deactivate | ✔ as designed; **R5-L1** (frequency change/overlap) and **R5-L2** observed |
| S9 | SSR form method; pagination; foreign org path; cleanup | **R5-M1**; foreign org path → 403 ✔; test org deactivated (204) |

### 7.2 Findings from the live run not already covered

- **R5-M1 (Medium) — Pagination links are unusable behind the tunnel.** `GET …/gst/returns/?limit=1&offset=0` → `"next": "http://localhost/api/v1/912a232c-…/gst/returns/?limit=1&offset=1"`. Scheme and host are wrong (`http`, `localhost`). **Reasoned cause:** DRF builds absolute URLs from `request.build_absolute_uri`. The development profile sets neither `SECURE_PROXY_SSL_HEADER` nor `USE_X_FORWARDED_HOST` (`production.py:83` sets only the SSL header, no host setting), and the tunnel evidently presents `Host: localhost`. Any client that follows `next` goes to the wrong place; at best it fails, at worst it sends a bearer token to a different local service. **Fix:** set `USE_X_FORWARDED_HOST = True` plus `SECURE_PROXY_SSL_HEADER` in every profile behind a proxy and bind `ALLOWED_HOSTS` to the public hostnames, **or** emit relative `next`/`previous`. Add a test that asserts the link's host equals the request's `X-Forwarded-Host`. **Verified** (behaviour) / **Reasoned** (cause).
- **R5-M2 (Medium) — `contact_type` is silently ignored; supplier contacts become customers.** `POST /invoicing/contacts/ {"contact_type":"SUPPLIER", …}` → 201 with `contact_type: "CUSTOMER", is_customer: true, is_supplier: false`. The create serializer reads only `is_customer` (default `true`) and `is_supplier` (default `false`); `contact_type` is output-only and DRF drops unknown input without error. The repo's own bootstrap script posts `contact_type` the same way. A **purchase invoice was then created and approved against that non-supplier contact** (no `is_supplier` check found in `document_service.py` by grep). No GST figure is affected, but AP integrity and any supplier-scoped report are. **Fix:** reject unknown/read-only fields on write serializers (or accept `contact_type` and map it); require `is_supplier` for purchase documents and `is_customer` for sales documents. **Verified** (live) / **Reasoned** (service has no role check).

### 7.3 Test-data and cleanup ledger

| Created | State now |
|---|---|
| Registrations `audit-r5-xxxxxxxx@example.com` (+ 1 duplicate and the `demo@` re-register, which are no-ops by design) | One unverified user row; cannot log in |
| Org `AUDIT-R5-DB77B Trading Pte Ltd` (id `912a232c-91c6-44cb-848f-170202610e24`) | **Deactivated** via `DELETE` → 204; data retained. Org filing frequency restored to QUARTERLY (as of the S8 step-up PATCH; **Verified**, the response said updated) |
| 2 contacts; invoices `INV-00001`, CN `CN-00001`, bill `BILL-00001`; one stray DRAFT invoice from a mis-named `discount_pct` probe | Remain inside the deactivated org |
| GST periods Q3-2026 (**FILED**, immutable), Q4-2026 DRAFT, Jan-2027 and Mar-2027 monthly DRAFT | Remain inside the deactivated org |
| MFA on `demo@ledgersg.sg` (a pending enrolment disabled in the first S8 run; then a full enrol → recovery-code use → deactivate in the second) | Verified `{"enabled": false, "pending": false}`; recovery codes of the deactivated device are not usable. Device lock counters were not left non-zero (no lock occurred) |
| Pre-existing `AUDIT3-…` org under the demo user from an earlier round | Left untouched (R2 I-03 residue persists) |

---

## 8. Other observations (not counted)

- **R5-I1.** The Cloudflare edge rejects default scripting UAs (error 1010). It is an effective low-effort bot filter, but any future scripted audit or CI health probe must send a normal UA.
- The API CSP is still `Report-Only` (a dev-profile property, listed under H-2).
- **R3-N1 note:** `/\evil.com` handling depends on Next.js router internals; treat as defence-in-depth and fix with a `new URL()` same-origin check.
- Documentation drift (L-6/R3-N3) is now a standing hazard: the repo's own "single source of truth" starts with stale facts. A top-of-file "status pointer" to `CHANGELOG.md` and `scripts/status_manifest.json` would end it.

---

## 9. Recommended fix order and regression tests

**P0 — contain exposure (operator, no code)**
1. Rotate/remove the demo credential; remove the literal from `docker/run_z_sandbox_tests.sh` (L166, L202) and the docs; or gate both hostnames with Cloudflare Access.
2. Block `/admin/` and the Next dev endpoints at the tunnel; enable Cloudflare "Always Use HTTPS"; move to `config.settings.production` and `next build && next start` when real data is expected. That also sets the refresh cookie `Secure` and removes the DEBUG page, `unsafe-eval` and the dev HMR client.

**P1 — statutory correctness**
3. **R5-H1** — shared IGDS helper + tests (a)-(c). Reconcile affected rows with a read-only query, then handle them via the amendment trail. Table and column names are from `database_schema.sql` L757/L202; run it as the owner role:
   ```sql
   SELECT r.id, r.org_id, r.period_start, r.period_end,
          r.box18_net_gst_copy, r.box20_total_tax
   FROM gst.return r
   JOIN core.organisation o ON o.id = r.org_id
   WHERE r.return_type = 'F5'
     AND r.status IN ('FILED', 'AMENDED')
     AND o.igds_approved = FALSE
     AND (r.box18_net_gst_copy <> 0 OR r.box20_total_tax <> 0);
   ```
4. **R5-L3** — hash the as-filed boxes as well.
5. **R5-L1 / R4-N2 / R5-L2 / R4-N3** — frequency-change controls, monthly anchoring, `return_type` in the duplicate pre-check.

**P2 — API correctness and hygiene**
6. **R5-M1** pagination host/scheme; **R5-M2** strict write serializers + role checks on documents; R5-L4/L5; R3-N1 and R3-N2; refresh AGENTS.md/CLAUDE.md/PAD headlines.

**P3 — verification still owed (not done by me)**
7. Run the full backend/web/e2e matrix in the mirror (`docker/run_z_sandbox_tests.sh`) after the R5-H1 patch. Browser-verify the reload bounce, the redirect guard and the passkey RP ID. Exercise the F8 items (H-06, M-07, M-10, L-01), the four untested step-up scopes, and a real device-lock cycle on a throw-away account (needs log access for the verification token).

---

## 10. Verification ledger

| Check | Method | Result |
|---|---|---|
| Repo cloned; HEAD = `32b26fbe`; no app commits after P200 | `git clone`, `git log` | Verified |
| 10 live scripted scenario scripts S0–S9 (the MFA script was run twice: the first run used wrong field names, so MFA was never confirmed and I disabled the pending enrolment; the second run is the one reported) | Python/urllib against both public URLs | Verified (outputs quoted above) |
| R5-H1 reproduced end-to-end | live compute → review → file → GET | **Verified** |
| F5 Boxes 1–8, 13 vs hand calculation | live | Verified |
| MFA lifecycle, replay, step-up gate, recovery code, deactivate | live | Verified |
| Code claims (file seam, ladder, step-up scope, redirect guard, negative rate, duplicate pre-check, cookie `Secure`) | exact-line reads at HEAD | Verified (code) |
| Pagination `next` cause; supplier-role validation absent | code reasoning/grep | Reasoned |
| Test suites, lint, type-check, build of the LedgerSG repo | **not run** | Unverifiable here |
| Browser behaviours | **not run** | Unverifiable here |
| F8, passkey/passwordless, other step-up scopes, device lock | **not exercised** | Not verified |

---

## 11. Hand-off

- **Fixed by me:** nothing in the target repo (audit mode).
- **Delivered:** this report. It is saved as `Independent_Code_Review_Audit_Report_2026-12-12_5.md`. A local copy was committed on a branch in my clone only; I had no credentials to push, so **nothing was pushed to `main`**.
- **Remaining broken (my findings):** R5-H1 (High); R5-M1, R5-M2 (Medium); R5-L1 to R5-L5 (Low); plus the carried-over operator items H-2, H-3 and H-04.
- **Deferred/unknown:** every row marked "Not verified" in §4.2 and the §9 P3 list.
- **Suggested commits when fixing:** (1) `fix(gst): gate IGDS boxes 18/20 at the file seam + regression tests`; (2) `fix(gst): hash as-filed boxes in the filing declaration`; (3) `fix(api): trusted-proxy host/scheme for pagination links`; (4) `fix(invoicing): strict contact serializers + document-role checks`; (5) `docs: refresh status headlines`.
