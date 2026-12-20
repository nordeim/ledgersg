# LedgerSG — Independent Code Review & Audit, Schema/MFA/GST Regression Review, Prior-Round Reconciliation and Live Public E2E

| | |
|---|---|
| **Repository** | `nordeim/ledgersg`, branch `main`, HEAD `103ac8bf` ("add independent audit reports"). Application source is identical to `7b064512` apart from docs and docker files. |
| **Live build under test** | `build_sha=2e803f7e`, reported by `https://ledgersg-api.jesspete.shop/health/` |
| **Schema under test** | `apps/backend/database_schema.sql` v1.2.89 (P265) |
| **Date** | 2026-12-20 (live probes ran 15:17–15:35 UTC) |
| **Mode** | Audit (Mode C) with executed live verification. No application code was changed. |
| **Not a legal opinion** | The IRAS/GST statements below are engineering compliance observations, not tax advice. |

---

## 0. Executive summary

**Decision: hold release for GST filing and InvoiceNow workflows. Do not put real data on the public mirror.**

The newest `database_schema.sql` work (v1.2.81 → v1.2.89) is **additive and I found no regression in it**. The core accounting engine behaved correctly in my live scenarios. F5 box arithmetic, the trial balance, tax-code effective-dating, zero-rated classification and cross-tenant refusal all held.

The compliance risk is in the **GST filing and InvoiceNow layer** that was built on top of that engine.

- One of those defects I reproduced end-to-end on the live site. An approved out-of-scope (OS/OP) invoice makes **F5 computation return HTTP 500** for its whole period (R16-H01).
- The public mirror still uses the repository-published JWT signing key. This is the deployment finding that matters most (R16-C01).

### 0.1 Findings by severity (deduplicated by root cause, this round's register)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | R16-C01 (deployment-scoped) |
| High | 7 | R16-H01 … R16-H07 |
| Medium | 7 | R16-M01 … R16-M07 |
| Low | 3 | R16-L01 … R16-L03 |
| Informational | 4 | R16-I01 … R16-I04 |

Confidence labels follow your rubric: **Verified** (executed and observed), **Reasoned** (code inspection, not executed), **Assumed**, **Unverifiable**.

### 0.2 What I did and did not do (read this before relying on the report)

| Activity | Status |
|---|---|
| Clone repo, inspect `git log`, diff `database_schema.sql` v1.2.81 → v1.2.89 | **Done (Verified)** |
| Load `database_schema.sql` v1.2.89 into **PostgreSQL 17.12** with `ON_ERROR_STOP=1`; census, RLS and grant queries; constraint proof | **Done (Verified)** |
| Same load on PG 15.20 (fail-closed version guard check) | **Done (Verified)**: it refuses with "requires PostgreSQL 16 or higher" |
| Live API E2E against `ledgersg-api.jesspete.shop`, about 70 calls | **Done (Verified)** |
| Live real-browser E2E (Playwright/Chromium) against `ledgersg.jesspete.shop`: login, dashboard, 8 routes, reload | **Done (Verified)** |
| Review of `AGENTS.md` | **Partial**: the preamble, principles, architecture, DB/security sections and headings |
| `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` | **Not read in full** (about 1.9 MB of prose, of which `DEPLOYMENT.md` and `API_CLI_Usage_Guide.md` are about 520–540 KB each). I used headings, `grep`, and read the API guide where it was needed for payloads. |
| `docker/*` documents | **Partial**: the first ~9 KB of `z_sandbox_last_refresh_summary.md` and the live topology as observed. The other four files were not read. |
| Prior audit reports 11–15 and 20-1/20-2 | Each report's findings list or section outline was read in full. **20-1 findings: read in full. 20-2 high/medium findings: read; sections 9–13 were not read line by line.** Reports 20-3 and 20-4 exist in the repo; they were outside the request and **I did not assess them**. |
| Backend `pytest` (4,637) and web `vitest` (1,361) suites | **NOT RUN**. All suite totals in this report are project-reported, not independently re-executed. |
| Docker/compose stack, a real v1.2.81 → v1.2.89 incremental upgrade | **NOT RUN** (Unverifiable here) |
| Forging tokens, MFA mutation, load/DoS tests, cross-tenant attack with a second user | **Deliberately not done** |

The skills used from `skills/` were `code-review-and-audit` (tiered-pipeline method; its Python runners were not present, so I used the documented native-CLI fallbacks), `e2e-testing-lessons` (hybrid API + UI approach), and `security-and-hardening` / `verification-and-review-protocol` (evidence-before-claims discipline).

### 0.3 Immediate actions (ordered)

1. **Stop trusting the public mirror with anything real (R16-C01, R16-H03).**
   - Rotate `SECRET_KEY` to a high-entropy runtime-only value and revoke all sessions.
   - Withdraw both hostnames, or put Cloudflare Access in front of them.
   - Serve with the production profile and `DEBUG=False`.
2. **Fix R16-H01 now.** It is a small, deterministic fix. Persist an exclusion basis for OS/OP rows, or route them to review. Add a full-F5 transaction test that includes an OS/OP document.
3. **Close the overdue-filing blind spot (R16-H02).** An unfiled, 295-day-late F5 currently produces no dashboard alert.
4. **Separate the InvoiceNow date and applicability model from the F5 tax-point model (R16-H04, R16-H05).**
5. **Add branch protection and required checks on `main` (R16-M06).**

---

## 1. Architecture and live topology (as understood)

From `AGENTS.md` and observed behaviour:

- **Backend:** Django 6 + DRF with SQL-first unmanaged models (`database_schema.sql` is the source of truth), a service layer, and a `TenantContextMiddleware` that sets `app.current_org_id` and `app.current_user_id` per request. Postgres RLS enforces the tenant boundary.
- **Frontend:** Next.js 16 / React 19. The access token lives in memory; the refresh token is an HttpOnly cookie.
- **Live exposure:** Cloudflare Tunnel exposes web `:3000` and api `:8000` from a docker "z-dev-sandbox" mirror.
- **Live observations:**
  - `/health/` returns a minimal public body: status, database, version and 8-character `build_sha`.
  - CSP and HSTS are present on the web host.
  - CORS refuses a foreign origin and allows the web origin.
  - The audit-log IP is the docker bridge address `172.18.0.1`.
- **What the web tier is actually running:** a **Next.js development server**. Turbopack HMR chunks (`[turbopack]_browser_dev_hmr-client`) are served in `/login/`, and `wss://…/_next/webpack-hmr` fails with 502 on every page.

---

## 2. Findings

### Critical

#### R16-C01 — The live API still signs and validates JWTs with the repository-published key *(deployment-scoped; owner's "dev posture" standing instruction noted, but reported anyway)*
- **Location:** live `ledgersg-api.jesspete.shop`. The key literal is in `docker/z_sandbox_last_refresh_summary.md` as `Z_SANDBOX_SECRET_KEY`.
- **Evidence (Verified):** I logged in as the demo user and took **my own** access token. Recomputing HS256 over `header.payload` with the published key reproduced the token signature: `HMAC match: True`. Claims include `user_id`, `sid`, `tv`, `default_org_id`; the lifetime is 3600 s.
- **Impact:** anyone who can read the public repo holds the signing key. Combined with a target user UUID (**Reasoned:** obtainable from member rosters or invitations, and the demo user's own UUID is returned to any logged-in demo session), that is potential account takeover for any user. Refresh tokens are signed with the same key. **Reasoned:** I did not forge a token. The `sid` and `tv` checks may add friction for an attacker, but they are not secrets.
- **Fix:** runtime-only random `SECRET_KEY`, invalidate all sessions, and use a boot guard that refuses any known literal outside local dev.
- **Status vs earlier rounds:** this is LSG23-C01 / AUDIT-C01. It is **still open**.

### High

#### R16-H01 — An approved out-of-scope (OS/OP) invoice makes F5 computation fail with HTTP 500 *(independent confirmation of 2026-12-20_1 GST-01)*
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:186–205` (`_supply_type` returns `OUT_OF_SCOPE` for OS/OP-only documents) and `:341–362` (the `update_or_create` defaults contain no `exclusion_reason`). The SQL check at `database_schema.sql` (v1.2.89) requires a non-blank reason for that type.
- **Evidence (Verified, three layers):**
  1. **DB, real v1.2.89 on PG17.** Inserting a row with `supply_type='OUT_OF_SCOPE'` and no reason raises `violates check constraint "ck_coverage_exclusion_has_reason"`. The same row with a reason is accepted. The constraint definition reads `supply_type <> 'OUT_OF_SCOPE' OR (exclusion_reason IS NOT NULL AND btrim(exclusion_reason) <> '')`.
  2. **Source:** the defaults above never set the reason.
  3. **Live end-to-end** (my own org `ZZ-AUDIT-R16-780224`, shared account):
     - I created and approved a S$300 SALES_INVOICE with tax code `OS` dated 2026-10-10 (`INV-00003`).
     - `POST …/gst/returns/{Q4-2026 id}/` returned **`500 {"error":{"code":"internal_error",…}}`**.
     - I voided `INV-00003`, approved an SR invoice, and recomputed. The result was **200**, with Box1=1000.00, Box2=500.00, Box3=200.00, Box4=1700.00, Box6=90.00, Box8=90.00, Box13=1700.00.
- **Impact:** a GST-registered business with any out-of-scope sale in a period cannot compute or file that period's F5. The only workaround found is voiding a legitimate document, which is itself a record-integrity hazard. The operator sees a generic 500.
- **Fix:** define the exclusion rule from the source code (OS/OP), persist the basis, or route ambiguous cases to review. Do **not** weaken the DB check. Test fresh and existing OS/OP rows, mixed documents, reclassification, and a full F5 compute and file transaction.

#### R16-H02 — Overdue and unfiled GST returns raise no dashboard alert
- **Location:** `apps/reporting/services/dashboard_service.py:567` (`if days_remaining <= 14 and days_remaining > 0:`).
- **Evidence (Verified live + source):**
  - The demo org's Jan-2026 F5 is `COMPUTED`, `filing_late: true`, `days_until_due: -295`.
  - `GET …/reports/dashboard/alerts/` lists only "Overdue Invoices" and "GST Filing Approaching (31 Dec 2026)". The 295-day-late return never appears.
  - The alert keys on `last_ended_prescribed_period`, so once its due date passes it rolls to the next period and earlier unfiled periods vanish.
- **Impact:** late GST filing carries IRAS penalties, and the "command centre" is silent about it. A user who misses the window is told nothing after the day it expires.
- **Fix:** alert on every return whose due date is past and whose status is not FILED/PAID, with severity escalating by days late. Test the boundary (`days_remaining == 0`) and multiple unfiled periods.

#### R16-H03 — The public mirror is a development deployment with several exposed surfaces
All **Verified** live:
- A Django `DEBUG` HTML 404 page is served to API clients on unknown routes, and `GET /admin/login/` returns 200 publicly.
- Plain `http://ledgersg-api…/health/` returns 200 with no redirect to HTTPS.
- The `refresh_token` Set-Cookie has `HttpOnly; SameSite=Lax; Path=/api/v1/auth/` but **no `Secure`** flag. The code ties `Secure` to `!DEBUG`, and `DEBUG = True` in `development.py`.
- The web tier is the Next.js dev server (see §1). The CSP allows `script-src 'unsafe-eval' 'unsafe-inline'`. The API CSP is report-only.
- The Cloudflare Insights beacon is blocked by the web CSP, so every page logs a console error.
- The demo credentials are shared and public by design; the account has MFA disabled (`GET /auth/mfa/` → `{"enabled": false}`).
- **Impact:** low-friction compromise of any real data placed there. Combined with R16-C01 it is trivially takeover-able. 
- **Fix:** see §0.3 item 1. This repeats LSG23-H01, AUDIT-C02/H04 and LSG26-H05; it is **open**.

#### R16-H04 — InvoiceNow coverage population rules are not the IRAS rules *(source Verified; IRAS rule per 20-2, not re-fetched by me)*
- **Location:** `coverage_service.py:229–243`, `:126–215`.
- **Tax-point basis:** period membership uses `COALESCE(tax_point_date, document_date)` (the F5 tax-point basis). The 2026-12-20_2 audit reads IRAS's InvoiceNow page as using document issuance (or posting) date instead. I did not independently fetch the IRAS page.
- **Reverse-charge and overseas families:** these are mapped to `ZERO_RATED` (`:200–206`, supply_class quartet). Per 20-2, IRAS excludes reverse-charge and some other transaction classes from submission.
- **Applicability:** no per-organisation applicability or cohort concept exists, so mandate phasing cannot influence status.
- **Impact:** wrong population and false overdue signals. This is LSG26-H01/H02/H03 and 20-1 GST-04; it is **open**.
- **Fix:** a dedicated `coverage_transaction_date` rule by direction, explicit statuses (`NOT_YET_MANDATED`, `EXCLUDED_NO_SUBMISSION`, `UNKNOWN_REVIEW_REQUIRED`, …), and a recorded cohort and effective-date evidence model.

#### R16-H05 — Coverage deadlines use the UTC date, and manual declarations keep a frozen pre-filing deadline
- **Evidence (Verified at source):**
  - `coverage_service.py:95` takes `gst_return.filed_at.date()` on an aware UTC timestamp, while `return_service.py:2498` sets `filed_at = timezone.now()`. `TIME_ZONE='Asia/Singapore'` is configured, but `.date()` on a UTC-aware datetime ignores it.
  - A filing between 00:00 and 08:00 SGT receives the previous day's date, so the "earlier-of" deadline can be one day early.
  - The 20-1 audit also shows that manual-only declarations are skipped by the rebuild and keep the stored deadline.
- **Fix:** convert to Asia/Singapore with `timezone.localdate()`. Project the deadline at read time for manual rows. Add a supersession lifecycle for corrections (the DB trigger makes manual rows write-once, and the API offers no correction path, per 20-2 H06).

#### R16-H06 — The coverage dialog can show an "all-clear" while source documents are missing
- **Evidence:**
  - **Verified live (preconditions):** for my Q4-2026 return, before recompute, `GET …/peppol/invoice-now-coverage/?return_id=…` returned `rows: []`, all `totals` zero, `missing_source_rows: 3` and `ledger_stale: true`.
  - **Reasoned (rendering):** `reports/coverage-dialog.tsx:190–255` selects the positive message when `never_submitted + declared == 0` without checking completeness. I did not render the dialog.
- **Fix:** show a reconciliation warning when missing, extra or stale counts are non-zero, and reserve success for a complete ledger.

#### R16-H07 — A journal link can overstate reconciled settlement cash *(carried from 2026-12-20_1 FIN-01)*
- **Status:** **Reasoned, not re-verified by me.** `return_service.py:4660–4759` credits the allocation amount for any non-reversed journal link without measuring its cash leg.
- **Fix:** validate posted, unreversed, direction-matching cash legs and cap recognition.

### Medium

#### R16-M01 — Audit-log IP and rate-limit identity collapse to the docker bridge
- **Evidence:** the audit-log LOGIN rows for the demo user carry `"ip_address": "172.18.0.1"` (**Verified**). The documented mirror sets `TRUSTED_PROXIES=127.0.0.1`, so `X-Forwarded-For` from Cloudflare is not honoured.
- **Impact:** the IRAS audit trail and PDPA records lose real client attribution (**Verified**). **Reasoned:** per-IP throttles then share one bucket across all public users, which is a self-DoS and a brute-force-masking risk.
- **Fix:** trust the Cloudflare edge hop (`CF-Connecting-IP` from the tunnel network), and test both audit IP and throttle keying behind the tunnel.

#### R16-M02 — Multiple "default" organisations per user; nothing in the DB prevents it
- **Evidence (Verified):**
  - `GET /auth/organisations/` returns 11 memberships, **all `is_default: true`**.
  - `organisation_service.py:391` creates every new Owner membership with `is_default=True` without demoting the previous one.
  - A PG17 catalog query shows `core.user_organisation` has only `(id)`, `(user_id, org_id)` and two plain indexes. There is no `UNIQUE (user_id) WHERE is_default`.
- **Consequences:**
  - The JWT carries `default_org_name = "ZZ-AUDIT-P273-A-78163"`, from an unordered `.first()` at `auth_service.py:433`.
  - The web UI shows "Ledger Demo Pte Ltd" only because `order_by("-is_default","org__name")` breaks the tie alphabetically.
  - **Reasoned:** the audit-append function resolves the org for auth-shaped events with `LIMIT 1` on `is_default` and no `ORDER BY` (`database_schema.sql` ≈ line 6018), so LOGIN audit rows can be attributed to a nondeterministic organisation.
- **Fix:** demote prior defaults in `create_organisation` (or compute at read time), add the partial unique index in a new schema rung with a data fix, and add `ORDER BY` to the audit lookup.

#### R16-M03 — `settlement_allocation` attribution (`linked_at`/`linked_by`) stays mutable *(Verified at source; trigger not re-executed)*
- **Location:** `database_schema.sql` ≈12837–12878. The "same-row" fast path compares `to_jsonb(NEW) - linked_* - linked_at - linked_by - updated_at` and returns `NEW`, so attribution edits always pass, including after reversal.
- **Fix:** freeze the whole linkage tuple once attached. This matches 20-1 DB-01 and 20-2 M01.

#### R16-M04 — MFA login fails open when the confirmed device vanishes mid-flight
- **Evidence (Verified at source):** `mfa_service.py:881–905`: `if device is None: return` (the comment says "the account is single-factor again").
- **Reasoned risk:** narrow race (needs a concurrent deactivation), but the failure mode is a pending login completing without the second factor. Matches LSG26-M02.
- **Fix:** re-read the user's factor state under the lock and fail closed (typed refusal), with a two-connection regression test.

#### R16-M05 — The dashboard registration-threshold indicator is not the statutory test
- **Evidence (Verified live):**
  - `gst_threshold_basis: "rolling_sales_non_statutory"`.
  - The UI shows "GST Threshold 0% **SAFE**, SGD 1,300.00 / SGD 1,000,000.00".
  - A separate statutory endpoint `gst/turnover-status/` exists and uses the completed calendar-year basis.
- **Fix:** relabel the card as a sales monitor or source it from the statutory endpoint. This is carried from LSG23-M05 / 20-1 FIN-02. The honest label exists in the payload, but the UI badge still says SAFE.

#### R16-M06 — `main` has no branch protection
- **Evidence (Verified):** the GitHub API reports `"protected": false` for `main`, and `.github/workflows/ci.yml` exists but nothing enforces it. Repeats LSG26-M07.

#### R16-M07 — Coverage rebuild cost scales with the whole period inside the compute transaction *(Reasoned, not benchmarked)*
- Per-document `update_or_create` plus three reconciliation passes. Carried from 20-1 OPS-01.

### Low

- **R16-L01 — Shared demo account is polluted.** It holds 11 organisations, of which 10 are `ZZ-*` test orgs from earlier audit rounds, and this round added a further one (`ZZ-AUDIT-R16-780224`). This makes R16-M02 visible and burdens the login/org list. **Fix:** reset the demo data and use disposable users.
- **R16-L02 — Browser console noise on every page:** HMR WebSocket 502s, the CSP-blocked Cloudflare beacon, a Recharts `width(-1)/height(-1)` warning on the dashboard chart. All are consistent with the dev-server and CSP posture.
- **R16-L03 — The 500 on R16-H01 yields no actionable message.** Per §7 of your quality standards, an operator should get a typed error naming the offending document(s).

### Informational

- **R16-I01 — Positive controls (all Verified live):**
  - F5 boxes for SR 1000 / ZR 500 / ES 200 were exactly right.
  - ZR is classified `ZERO_RATED` and ES as `EXEMPT` in the coverage ledger (the earlier "ZR → EXEMPT" defect is fixed).
  - The trial balance was balanced (debits equal credits, 2,390.00 each).
  - Voiding works, and effective-dated tax codes are enforced (my first SR attempt used a superseded 7% row and was correctly refused).
  - Approval is refused without an open fiscal period.
  - `file/` requires a `filing_reference`.
  - A random org UUID returns 403 `unauthorized_org_access`, and unauthenticated calls return 401.
  - A foreign `Origin` receives no CORS allow header.
  - A malformed `return_id` returns a typed 400 (formerly a 500).
- **R16-I02 — Organisation creation defaults `gst_filing_frequency` to QUARTERLY.** Creating MONTHLY periods is then refused (`filing_frequency_conflict`). This is a deliberate rule, but it surprised my harness and may surprise users.
- **R16-I03 — Stored markup:** a contact name `<img src=x onerror=alert(1)>` is stored verbatim by the API (201). React escapes text by default (Reasoned); I did not render it in the UI. Server-side output encoding in PDFs/emails is not verified.
- **R16-I04 — Routes `/gst/`, `/accounts/` and `/journal/` return the app's 404 page.** The real navigation is `invoices`, `quotes`, `contacts`, `ledger`, `banking`, `reports`, `settings`. This is not a defect.

---

## 3. `database_schema.sql` regression review (the critical component)

| Check | Method | Result |
|---|---|---|
| Version/commits | `git log -- database_schema.sql` | v1.2.81 → v1.2.89 across P249–P265 |
| Net diff `52341b49..HEAD` | `git diff --stat` + grep of removed lines | +927 / −19. The only removed non-comment, non-blank code line is `('core','filing_break_glass')`, which gained a trailing comma to append `('gst','invoicenow_coverage_document')`. **Verified: no dropped constraint, policy, trigger or grant.** |
| Fresh load, PG 17.12 | `psql -v ON_ERROR_STOP=1 -f` | **Exit 0, no ERROR** (Verified) |
| Fail-closed version guard | load on PG 15.20 | Aborts: "requires PostgreSQL 16 or higher" (Verified, a positive control) |
| Census | catalog queries | **47 tables + 1 view = 48; 157 RLS policies**, equal to the documented 48/157 (Verified) |
| Tenant isolation coverage | every table with an `org_id` column | **All have RLS enabled** (0 exceptions). RLS-less tables: `coa.account_type`, `coa.account_sub_type`, `core.currency`, `core.app_user` (reference/global by design) |
| FORCE RLS | catalog | Only `core.schema_rung_history` has RLS without FORCE (ledger table, `SELECT`-only for the app role, no tenant data) |
| App-role privileges | `role_table_grants` | `ledgersg_app`: `audit.event_log` = INSERT, SELECT only; `gst.return` and `journal.entry` have no DELETE. Roles are non-superuser and non-BYPASSRLS. |
| New CHECK | constraint definition and insert test | `ck_coverage_exclusion_has_reason` works as designed; the *service* violates it (R16-H01) |
| Gaps | catalog | No unique default-org index (R16-M02); the allocation trigger's attribution gap (R16-M03) |
| Real incremental upgrade v1.2.81 → v1.2.89 | not run | **Unverified.** The audit-round concern (an upgrade that skips P243 objects) was reportedly fixed in P259/P260, but I only proved the *fresh* path. |

**Verdict: Verified no regression introduced by the recent schema commits on a fresh install. The two schema-level gaps above are pre-existing design gaps, not regressions.** Counts and catalog-equivalence of an upgraded database remain unproven.

---

## 4. MFA review

| Area | Observation | Confidence |
|---|---|---|
| Live demo account | `GET /auth/mfa/` → `{"enabled": false, "pending": false}`, so the shared account is single-factor | Verified |
| TOTP anti-replay | A shared `_replay_refused()` (`mfa_service.py:301–345`) with a one-shot `skipped_window_start` is used on the login path | Reasoned |
| Step-up / login parity | Not re-verified by me. 20-2 reports they now share the policy. | Not verified |
| Recovery codes | Login path accepts 128-bit/32-hex codes even while the TOTP device is locked. The lock protects the 6-digit space. | Reasoned (source read) |
| Mid-flight deactivation | **Fails open** (R16-M04) | Verified at source |
| Tokens | Access lifetime 3600 s; `sid` and `tv` claims present. | Verified |
| Session list | `/auth/sessions/` works and marks `is_current` | Verified |

I did not enrol, change or deactivate any factor on the shared account.

---

## 5. GST F5 / F7 / InvoiceNow compliance notes (not a legal opinion)

- **F5 arithmetic is sound** on the tested mix (SR/ZR/ES). Box 4 = 1+2+3, Box 6 = 9% × standard-rated base, Box 8 = Box 6 − Box 7. The schema models 21 boxes; I exercised 1–4, 6, 8, 13.
- **Not exercised live:** F7 (voluntary disclosure), F8, bad-debt relief, reverse-charge boxes, IGDS, apportionment, filing and amendment end to end.
- **Filing requires a reference** (`filing_reference` required). The local FILED state is not IRAS acceptance. Per project docs, submission to myTax is out of band (LSG26-I01).
- **Record retention:** the 5-year retention requirement conflicts with cascade-delete design (20-2 M05, Reasoned, not re-verified by me).
- **Due-date logic is correct for the standard cases I saw:** monthly Nov → 31 Dec; quarterly Q4-2026 → 31 Jan 2027. R16-H05 covers the timezone edge.
- **Registration monitor:** see R16-M05.

---

## 6. Reconciliation of previous audit rounds

Method: I compared the findings of each report to HEAD in three ways. (a) I re-tested them live. (b) I re-read the cited source. (c) Where I did neither, I relied on the later reports' own reconciliation (2026-12-20_2 §9 reconciles 11–14). The final column says which. **I did not independently re-test every item**, and counts such as "closed" are only as strong as the last column.

HEAD has **no application-code commits after the P273 baseline** used by reports 20-1/20-2. Those two reports' findings therefore *cannot* have been resolved by code changes since. I confirmed this from `git diff 7b064512..HEAD` (docs only) and `2e803f7e..7b064512` (docs, docker Dockerfile, container logs).

### 6.1 Reports 19_11 – 19_15

| Theme (report IDs) | Current status at HEAD | Basis |
|---|---|---|
| Upgrade path skips P243 schema objects; migration checks report "current" without proof (11 DB-01/02, 12 C02, 15 DB-01/02) | **Partially resolved.** Census/version now era-aware and fresh load gives 48/157. A genuine incremental upgrade is unproven. | Fresh load Verified; upgrade not run |
| Published JWT signing key (12 C01, 14 C01) | **OPEN** | Verified live (R16-C01) |
| Public dev serving, DEBUG, admin, HTTP, non-Secure cookies, shared Owner without MFA (12 H01, 14 C02/H04) | **OPEN** | Verified live (R16-H03) |
| Zero-rated classified as exempt (11 GST-02, 12 H03, 14 H02, 15 GST-03) | **RESOLVED** | Verified live: ZR → `ZERO_RATED`, ES → `EXEMPT` |
| OS/OP mis-collapsed into EXEMPT (12 H03) | **Fixed, but replaced by a worse defect (R16-H01)**: OS/OP now OUT_OF_SCOPE and hits the DB check | Verified |
| InvoiceNow deadlines stale after filing (11 GST-01, 12 H02, 15 GST-02) | **Partially resolved.** Filing seam rebuilds. Residuals: UTC date, manual rows (R16-H05). | Source Verified |
| Timestamp-only evidence reported as SUBMITTED (11 GST-03, 12 H05, 14 M03, 15 GST-04) | **Reported fixed in later rounds**; not re-tested | Not verified by me |
| AP onboarding fields silently ignored (11 OPS-01, 12 H04, 14 H03) | **Reported fixed** (20-2 §1.2 item 8) | Not verified by me; live `peppol/settings` reads `not_configured` |
| Malformed `return_id` → 500 (12 M01, 14 M03) | **RESOLVED** | Verified live (typed 400) |
| Bank debits double the cash shortfall (11 FIN-01, 15 GST-01) | **Reported fixed in P263/P264**; not re-tested | Not verified by me |
| Settlement cash proof (12 M04, 14 M04) | **Partially resolved**: residual R16-H07 | Reasoned |
| Dashboard threshold / fail-open (12 M05/M06) | **Partially resolved**: payload now carries `dashboard_state` and `gst_threshold_basis`, but UI still shows SAFE (R16-M05) | Verified live |
| Coverage cohort/applicability (12 M02, 20-1 GST-04) | **OPEN** | Verified at source (no model) |
| Step-up vs login replay/skew (11 MFA-01, 12 L01, 14 M05, 15 MFA-01) | **Reported unified**; login path reviewed, step-up not re-read | Partly verified |
| Idempotency/race fallback outside savepoint, refresh clears GUC (14 M01/M02) | **Not re-verified** | Not verified by me |
| Inactive organisations listed (12 L03) | **Reported fixed** (20-2) | Not verified by me |
| Documentation overstates closures (11 DOC-01, 12 L02, 15 DOC-01) | **Partially**; AGENTS.md now defers status to CHANGELOG/manifest | Reasoned (sampled) |

### 6.2 Reports 2026-12-20_1 and 2026-12-20_2 (the newest, written against the current code)

| ID | Title | Status | Basis |
|---|---|---|---|
| 20-1 GST-01 | OS/OP documents block GST returns | **OPEN — reproduced live** | Verified (R16-H01) |
| 20-1 GST-02 / 20-2 H06 | Manual declarations keep the pre-filing deadline; no correction path | **OPEN** | Reasoned |
| 20-1 UI-01 | Incomplete coverage shows an all-clear | **OPEN** (preconditions Verified) | R16-H06 |
| 20-1 FIN-01 | Journal link overstates reconciled cash | **OPEN** | Reasoned |
| 20-1 DB-01 / 20-2 M01 | `linked_at`/`linked_by` mutable | **OPEN** | Verified at source (R16-M03) |
| 20-1 GST-03 / 20-2 H04 | UTC date instead of SGT | **OPEN** | Verified at source (R16-H05) |
| 20-1 GST-04 / 20-2 H02 | No cohort/applicability model | **OPEN** | R16-H04 |
| 20-1 FIN-02 | Rolling sales is not a registration test | **OPEN** | Verified live (R16-M05) |
| 20-1 OPS-01 | Coverage rebuild scale | **OPEN** | Reasoned |
| 20-1 UI-02 | Dashboard type omits unavailable state | **OPEN** | Not re-checked |
| 20-2 H01 | Tax-point vs InvoiceNow transaction date | **OPEN** | Source Verified; IRAS rule per report |
| 20-2 H03 | Reverse-charge/excluded materialised as reportable | **OPEN** | Verified at source (`_supply_type` OVR mapping) |
| 20-2 H05 | Public mirror unsafe | **OPEN** | Verified live |
| 20-2 M02 | MFA mid-flight deactivation fail-open | **OPEN** | Verified at source |
| 20-2 M03 | Supply classification invents certainty | **OPEN** | Verified at source (the "honest fallback" returns `ZERO_RATED`) |
| 20-2 M07 | `main` unprotected | **OPEN** | Verified |
| 20-2 M04/M05/M06/M08, L01/L02 | Test-runner provenance, retention vs cascade, reconciliation adjustments, dependency path, "100% secure" claim, doc counts | **Not re-verified** | Not verified by me |

**Bottom line:** the earlier rounds' code-level fixes mostly landed. The three prior-round deployment findings (key, dev posture, shared account) did **not**. The newest two rounds' findings are all still open, and I reproduced the most serious one live.

---

## 7. Live E2E ledger

Hybrid API + browser approach (per `e2e-testing-lessons`). All results are **Verified** unless noted.

| # | Scenario | Result |
|---|---|---|
| E01 | `GET /health/` | 200 `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"2e803f7e"}`. HTTP also answers 200 (R16-H03). |
| E02 | Web `/` → `/dashboard` redirect → login | 307 then 308; the unauthenticated dashboard routes to login |
| E03 | API login `demo@ledgersg.sg` | 200 in about 1.5 s; refresh cookie HttpOnly, no `Secure` |
| E04 | JWT inspection | claims `sid`, `tv`, `default_org_*`; lifetime 3600 s; HMAC matches the published key (R16-C01) |
| E05 | `/auth/me`, `/organisations`, `/sessions`, `/mfa` | 200. 11 orgs, all `is_default` (R16-M02). MFA off. |
| E06 | Demo-org reads: settings, members, tax codes, accounts, trial balance, contacts, documents, summary, bank accounts, payments, dashboard metrics and alerts, peppol settings and exception queue, audit-log, fiscal years, GST returns/deadlines/turnover-status/coverage | All 200. Known 404s are non-routes (`journal-entries/`, `gst/summary/`). Latency 260–680 ms. |
| E07 | Dashboard vs reports consistency | Dashboard YTD revenue 1,300.00 equals trial-balance revenue 1,500 − 200; AR 1,635 − 218 = 1,417 equals the receivables card; output tax 135 − 18 = 117 equals Box 6 on the Jan-2026 return. **Consistent.** |
| E08 | Browser: login → dashboard → `/reports/`, `/invoices/`, `/banking/`, `/settings/`, `/contacts/` → reload | All render; the session survives reload (`/dashboard/`). One expected 401 on the initial `/auth/me` before refresh. |
| E09 | Browser console | HMR WebSocket 502s, CSP-blocked CF beacon, Recharts size warning (R16-L02) |
| E10 | CORS | Foreign origin: no `Access-Control-Allow-Origin`. Web origin: allowed with credentials. |
| E11 | New org `ZZ-AUDIT-R16-780224` (GST-registered) | 201. GST number format enforced. |
| E12 | Contact create; SR invoice with a superseded tax-code row | 400 "not effective on the document date" (positive control) |
| E13 | ZR / ES / OS invoices created and approved | 201 + 200. Numbers `INV-00001..3`. |
| E14 | Approve an invoice dated 2027-01-10 | 400 "No open fiscal period" (positive control) |
| E15 | Create F5 periods with MONTHLY on a QUARTERLY org | 400 `filing_frequency_conflict` (by design) |
| E16 | **Compute Q4-2026 F5 with an approved OS invoice** | **500 internal_error (R16-H01)** |
| E17 | Void the OS invoice, add an SR invoice, recompute | 200. Boxes 1/2/3/4/6/8/13 = 1000/500/200/1700/90/90/1700 |
| E18 | Coverage ledger after E17 | ZERO_RATED / EXEMPT / STANDARD_RATED correct; totals pending 3 |
| E19 | Trial balance | 2,390.00 / 2,390.00 balanced |
| E20 | File with no `filing_reference` | 400 field error |
| E21 | Cross-org probe (random UUID), no-auth calls | 403 / 401 |
| E22 | Malformed coverage `return_id` | 400 typed (`coverage_invalid_return_id`) |
| E23 | Stored markup in contact name | 201 stored verbatim (R16-I03) |

**Data I created on the shared live service (please clean up):**
- Organisation `ZZ-AUDIT-R16-780224` (id `1b8ebf66-21ff-4873-bf4b-192cb89b3e67`).
- Two contacts (one with a markup-bearing name).
- Invoices `INV-00001..4`, with `INV-00003` voided.
- Three DRAFT invoices dated 2027-01-10 (approval was refused: no open fiscal period).
- Two return periods (Q4-2026 computed, Q1-2027 computed empty).
- About 10 login sessions for the demo user.

I did **not** file a return, change MFA, modify the pre-existing "Ledger Demo Pte Ltd" data, forge a token or run load tests.

---

## 8. Verification ledger and repro commands

| Claim | How checked | Result |
|---|---|---|
| Schema v1.2.89 loads on PG17 | `psql -v ON_ERROR_STOP=1 -f database_schema.sql` | Verified, exit 0 |
| 48 objects / 157 policies | `pg_class`, `pg_policies` | Verified |
| Schema diff is additive | `git diff 52341b49..HEAD` | Verified |
| H01 DB constraint | temp-table INSERT with and without reason | Verified |
| H01 live | scenario script: OS invoice → compute → 500 | Verified |
| C01 key reuse | HS256 recomputation on my own token | Verified |
| M02 | live org list + catalog index list | Verified |
| H02 | live alerts + source line 567 | Verified |
| Test suites | not run | Unverifiable here |

Repro sketches:

```bash
# C01 (own token only)
python3 - <<'PY'
import hmac,hashlib,base64
tok="<your own access token>"; key=b"<Z_SANDBOX_SECRET_KEY from docker/z_sandbox_last_refresh_summary.md>"
h,p,s=tok.split("."); sig=base64.urlsafe_b64encode(hmac.new(key,f"{h}.{p}".encode(),hashlib.sha256).digest()).rstrip(b"=").decode()
print(sig==s)
PY
# H01: in a GST-registered test org, approve a SALES_INVOICE using tax code OS, create the period,
#      then POST /api/v1/{org}/gst/returns/{return_id}/   -> expect 500
# M02:  GET /api/v1/auth/organisations/  -> every membership reports is_default=true
# DB:   psql -d <pg17 db> -c "select indexdef from pg_indexes where tablename='user_organisation'"
```

Suggested local gate for whoever fixes these (the standing project gates, not run by me): `pytest` in `apps/backend` against the PG17 test DB, `npx vitest run`, `tsc --noEmit`, `eslint`, `ruff`, `mypy`, and the e2e lane.

---

## 9. Pre-mortem and residual risk

- **Highest-probability failure:** a real customer with one out-of-scope sale cannot compute that period's F5 near the deadline (R16-H01), and the dashboard does not warn them after they miss it (R16-H02).
- **Highest-impact failure:** real data on a mirror whose signing key is public (R16-C01).
- **Unknowns:** upgrade-path correctness, concurrency races (settlement, MFA, idempotency), PDPA/retention behaviour, the real Peppol Access Point and IRAS submission path, performance at scale, and whether the 4,637 + 1,361 tests pass at HEAD.

## 10. Final decision and conditions

**Conditional: not releasable for GST filing/InvoiceNow, and the public mirror must be treated as hostile.** Release can be reconsidered when:

1. R16-C01 and R16-H03 are closed.
2. R16-H01 and R16-H02 are fixed with regression tests.
3. The InvoiceNow date, applicability and exclusion model is decided (R16-H04/H05/H06).
4. A frozen-artifact run exists with a real v1.2.81 → v1.2.89 upgrade, a catalog-definition comparison, and the full test gates.

*No application files were modified in the course of this audit.*
