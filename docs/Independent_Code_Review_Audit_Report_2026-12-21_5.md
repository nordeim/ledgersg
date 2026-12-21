# LedgerSG — Independent Code Review & Audit Report (2026-12-21 · Round 5 of the 21 Dec series)

| | |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` · HEAD `4d5c0f78` ("independent audit reports") |
| **Code baseline** | P284 / schema **v1.2.96**. The live build reports `build_sha d3312859`. The diff `d3312859..HEAD` touches documentation and archive files only, so the live code matches HEAD. |
| **Review date** | 2026-12-21 (UTC) |
| **Mode** | Audit (Mode C) with a verification ledger. No application code was modified. |
| **Skills used** | `code-review-and-audit`, `security-and-hardening`, `code-quality-standards`, `verification-and-review-protocol`, `webapp-testing-journey` (from `skills/`). The skills' Python runners were not executed. I used the native-CLI fallback each skill prescribes. |

> **Confidence labels.** **Verified** means I executed it and observed the result. **Reasoned** means inferred from source and not executed. **Assumed** means it rests on a stated assumption. **Carried** means taken from a prior report and not re-checked here. **Unverifiable** means the environment does not allow checking it.

---

## 1. Executive summary

### 1.1 Verdict

**Release decision:**
- **NO-GO** for any deployment holding real tenant or tax data, or reachable by untrusted users, in its current public form.
- **CONDITIONAL GO** for the current public mirror as a labelled development demo.

**Why NO-GO.** Four items block real-data use:
- **Forgeable tokens (C-01).** The live API signs JWTs with a key that is published in the repository, so anyone can forge a token.
- **Debug server exposed (H-01).** The public API is a Django development server with DEBUG on, the admin login exposed, plain HTTP accepted and a non-`Secure` refresh cookie.
- **Production build fails (H-02).** The web app's `tsc` and production build fail at HEAD.
- **InvoiceNow rules (H-03).** The coverage rules still do not match IRAS rules. This is a documented, deliberate position, but it is not safe for compliance-critical use.

**Where the work is strong.** The critical component, `apps/backend/database_schema.sql`, shows **no regression** across v1.2.90 → v1.2.96. I loaded it cleanly into PostgreSQL 17.5. The census is intact at 157 policies, and the new retention and RESTRICT-FK controls are present as described. The F5 return on the live demo organisation reconciles exactly to its source documents. The MFA fail-open defect raised by four earlier reports is fixed at source.

I also found **new defects** that none of the 12 earlier reports named. The most important are in the retention and RLS interaction (§3).

### 1.2 Findings by severity (this round, deduplicated by root cause)

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | C-01 |
| High | 4 | H-01, H-02, H-03, H-04 |
| Medium | 9 | M-01 … M-09 |
| Low | 5 | L-01 … L-05 |
| Informational | 4 | I-01 … I-04 |

Of these, **C-01, H-01, H-02, H-03, M-03, M-07, M-08 and M-09** re-confirm findings that earlier reports raised and that are still open at HEAD (M-03 and M-08 with new evidence). **H-04, M-01, M-02, M-04, M-05, M-06 and the Low items are new** to this round.

### 1.3 Prior-round resolution at a glance

The 10 requested reports contain roughly 100 numbered findings. They collapse into 25 root-cause families (§7):

| Status | Families |
|---|---|
| **Resolved** (at source, catalog or live) | 6 |
| **Partially resolved** | 6 |
| **Still open** | 8 |
| **Not re-verified here** (needs the full Python 3.12 stack) | 5 |

I also reconciled reports `2026-12-21_3` and `2026-12-21_4`, which you did not list. They post-date the ten you named and are part of the same series.

### 1.4 Immediate actions (ordered)

1. Rotate `SECRET_KEY` on the public mirror to a random, runtime-only value. This invalidates every outstanding token. Remove the fallback default from `docker/run_z_sandbox_tests.sh` (C-01).
2. Either take the public mirror down or serve it with a production-profile configuration (H-01). If it stays up as a demo, it must hold no real data.
3. Fix the one-line test typing error in `coverage-dialog-review.test.tsx` so that `tsc` and `build:server` pass. Then add a CI gate (H-02).
4. Add an RLS `DELETE` policy for `gst.invoicenow_coverage_document`, or stop relying on app-role deletes of stale rows (H-04).
5. Decide the InvoiceNow period basis and applicability cohort with the owner or a tax adviser (H-03).
6. Enable branch protection with required checks on `main` (M-07).

---

## 2. Scope, method and evidence boundaries

### 2.1 What was read
- **Reading was selective, not line-by-line.** `AGENTS.md`, `CLAUDE.md`, `README.md`, the Project Architecture Document, `docs/DEPLOYMENT.md` and the API/CLI guide run to 0.1–0.5 MB each. I read their status headers and targeted sections (the AGENTS/PAD head, then grep-driven reads), not every line. Treat statements about those documents' full content as Reasoned.
- The Docker documentation (`docker/README.md`, `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`, the run script and the compose file) was read for topology, settings and credentials, again selectively.
- For the 12 prior audit reports I extracted every finding heading and read the bodies selectively. Their load-bearing claims were then checked against code, the database or live behaviour (§7).
- Source was read in `coverage_service.py`, `return_service.py`, `auth_service.py`, `mfa_service.py`, `retention_service.py`, `organisations.py` and `coverage-dialog.tsx`.

### 2.2 What was executed (all Verified)

| # | Check | Result |
|---|---|---|
| X1 | Loaded `database_schema.sql` v1.2.96 into **PostgreSQL 17.5** (scratch instance with the real role set) | 0 errors |
| X2 | Catalog census and invariant queries | §3 |
| X3 | Behavioural DB tests as `ledgersg_app` (RLS and the retention GUC) | §3 |
| X4 | `npm ci` then `tsc --noEmit` on `apps/web` | **1 error** |
| X5 | `npm run build:server` (production build) | **fails at type-check** |
| X6 | `vitest run` | **168 files / 1381 tests pass, exit 0** |
| X7 | 8 scripted live E2E sessions against both public URLs | §5 |

### 2.3 What was NOT executed
- **Backend pytest** (4807 tests claimed). The project needs Python 3.12 and a full Django stack, and this sandbox has Python 3.11. All test totals in this report are project-reported.
- **Playwright e2e (86 claimed).** No browser was available.
- **Live write-path journeys** such as creating invoices, filing returns, MFA enrolment or deleting rows. I kept the shared demo organisation read-only on purpose, so I did not mutate it. This means I did not run live regression tests for the OS/OP-crash fix or the BCRS classification.
- **Held-volume (populated) upgrade replays** of the `apply_pNNN_rung.py` scripts.
- **A migration-catalog diff** between a fresh load and a live database. I had no database access to the live host.
- **Legal conclusions.** Statutory points are engineering observations, not tax or legal advice.

### 2.4 Handling of untrusted content
Repository documents are treated as data. Two points are worth stating:
- Some documents in the repository contain instruction-style text addressed to coding agents (for example "use `sudo docker` syntax" and session handoff rules). I did not act on any of it. Everything I ran came from your task statement.
- The repository publishes dev credentials, in both the run script and the summary documents. I report them as a finding (C-01, M-06). I did not use any of them to access a system other than offline HMAC verification of my own session token.

---

## 3. Critical component — `apps/backend/database_schema.sql`

### 3.1 Change set reviewed
Five schema commits since P278 (all dated 2026-12-21):

| Commit | Rung | Change |
|---|---|---|
| `dfc848e8` | v1.2.92 / P278 | Ten FKs flipped from `ON DELETE CASCADE` to `RESTRICT` (statutory evidence chain) |
| `768456d0` | v1.2.93 / P279 | Declaration supersession (`declaration_status`, chain columns, third guard carve-out) |
| `3919eb0a` | v1.2.94 / P280 | Six-value `supply_type` vocabulary plus MIXED/UNKNOWN review markers |
| `f37fce64` | v1.2.95 / P281 | Eight per-family component amount columns |
| `59b9d2cb` | v1.2.96 / P282 | `retention_until` (derived), `legal_hold`, floor trigger, authorised-purge GUC carve-out, three new audit action words |

I also reviewed the earlier P274/P275 rungs (v1.2.90, v1.2.91) in `database_schema.sql`.

### 3.2 Regression verdict: **no regression found**

| Invariant | Observed (PG 17.5) | Result |
|---|---|---|
| Fresh load of the full file | 0 errors, PG 16+ guard passes | ✔ Verified |
| Tables / views | 47 tables + 1 view (`audit.org_event_log`) = **48 objects**, matching the documented census | ✔ Verified |
| RLS policies | **157** (INSERT 41 · SELECT 43 · UPDATE 42 · DELETE 31), matching the documented census | ✔ Verified |
| RLS enabled | 43 of 47 tables. The 4 without it are reference or identity tables: `coa.account_type`, `coa.account_sub_type`, `core.currency`, `core.app_user`. No `org_id` table lacks RLS. | ✔ Verified |
| `FORCE ROW LEVEL SECURITY` | 42 of 43 enabled tables. The exception is `core.schema_rung_history`. | ✔ Verified (see I-02) |
| `SECURITY DEFINER` functions (10) | All pin `search_path` | ✔ Verified |
| Ledger immutability | `journal.entry` has `no_delete` and `immutable` triggers. `journal.line` has `immutable`, `insert_seal` and `balance_check` triggers. | ✔ Verified |
| `gst.return` statutory immutability | `trg_gst_return_statutory_immutable` fires on UPDATE and DELETE. The retention stamp trigger fires on INSERT and UPDATE. | ✔ Verified |
| P278 RESTRICT flips | Present for `gst.return`, `invoicing.document`, transmission log, retained asset, settlement allocation and coverage rows | ✔ Verified (DDL diff) |
| P282 floor | `retention_until := period_end + 5 years`, always overwritten by the stamp trigger. The delete carve-out needs the GUC and `legal_hold = FALSE` and `retention_until <= today`. | ✔ Verified (source) |
| Version / history | `core.schema_rung_history` seeds 1.2.92 and 1.2.96 with `FRESH-BOOT` provenance | ✔ Verified |

**Positive note on `journal.entry`.** `journal.entry` still has `ON DELETE CASCADE` to `core.organisation`. However, the `trg_journal_entry_no_delete` trigger refuses any delete, so an organisation delete cannot erase the ledger. The cascade is therefore inert. It is still worth tightening for clarity (L-01).

### 3.3 New schema-adjacent findings

These are runtime-behaviour defects of the shipped schema. The earlier reports reviewed the DDL statically and did not run it under the serving role.

#### H-04 — High — Source-linked coverage rows can never be deleted by the application (RLS has no DELETE policy)
- **Location:** `gst.invoicenow_coverage_document` has SELECT, INSERT and UPDATE policies but no DELETE policy. It has `FORCE RLS`, and `ledgersg_app` holds a `DELETE` grant. `apps/peppol/services/coverage_service.py:611-620` deletes stale rows with the ORM.
- **Evidence (Verified on PG 17.5, schema v1.2.96).** Connected as `ledgersg_app` with `app.current_org_id` set, I issued `DELETE` against a non-manual, source-linked row that the role could `SELECT`. The result was **`DELETE 0`** and the row remained. There was no error. The compose file confirms the live API runs as `DB_USER=ledgersg_app`, so RLS is in force.
- **Impact:**
  - When an invoice is voided, or its tax point leaves the period, the "stale materialisation" row is never removed.
  - The ledger then reports `extra_source_rows > 0` forever.
  - The voided document can keep surfacing as a pending, overdue or reportable InvoiceNow row.
  - The suites cannot catch this because they run as superuser (the P174 "pytest superuser blind spot" in the repo's own history; the runner sets `DB_USER` to the superuser).
- **Fix:** Add `CREATE POLICY rls_delete_invoicenow_coverage ... USING (org_id = core.current_org_id() AND NOT is_manual)`, matching the manual-evidence guard's intent. Add an app-role live-DB test that deletes a stale row. The same audit should cover the other tables with a DELETE grant but no DELETE policy: `core.totp_device`, `core.totp_recovery_code`, `core.webauthn_credential`, `core.webauthn_challenge`, `core.password_reset_token` and `core.email_verification_token`. Those are probably handled by soft-revoke or by SECURITY DEFINER purge functions, but I could not confirm that for every table.
- **Confidence:** Verified at database level. Reasoned for the application path.

#### M-01 — Medium — The authorised retention purge cannot run under the documented runtime role
- **Evidence:**
  - `retention_service.purge_return` deletes `gst."return"`, settlement allocations and coverage rows through the ORM and raw SQL.
  - `ledgersg_app` has **no DELETE grant** on `gst.return` or `gst.settlement_allocation` (Verified from the catalog).
  - Coverage rows have no DELETE policy (H-04).
  - The purge tests run as the superuser, so they never see this.
- **Impact:** An operator running `manage.py retention_purge_admin --purge` under the serving credentials gets a permission error or a silent 0-row delete. It would work only for a superuser or a `BYPASSRLS` role. Neither the command's docstring nor `DEPLOYMENT.md` says which role to use.
- **Fix:** Document and enforce the purge role. A dedicated `ledgersg_retention` role with narrow DELETE grants and a purge-scoped RLS bypass is the cleaner option. Alternatively, move the purge into a `SECURITY DEFINER` function. Add a test that connects as that role.
- **Confidence:** Verified (grants and RLS). Reasoned (end-to-end command behaviour, not executed).

#### M-02 — Medium — The purge carve-out is an unauthenticated session GUC
- **Evidence (Verified):**
  - Any session can `SET app.retention_purge = 'authorised'`. I did this as `ledgersg_app`.
  - In `gst.enforce_allocation_append_only` and `gst.coverage_guard_manual_evidence`, the carve-out is **unconditional**. It does not check the floor, the legal hold or the caller's role.
  - Only the `gst.return` arm also checks `legal_hold = FALSE` and `retention_until <= now()::date`.
- **Current exposure is contained.** In my test the row was still protected by RLS (no DELETE policy), and the app role has no DELETE grant on `settlement_allocation` or `return`. Containment depends on grants and policies, not on the guard.
- **Risk:** Any future grant, new DELETE policy or SQL-injection path in the app role turns the GUC into a one-line tamper switch for append-only statutory evidence. If H-04 is "fixed" by adding a plain DELETE policy for all rows, manual declarations become deletable with the GUC.
- **Fix:** Gate the GUC on membership of a purge role (for example `pg_has_role(session_user, 'ledgersg_retention', 'member')`). Apply the floor and hold checks to every child guard. Use the Singapore civil date rather than `now()::date` (DB timezone).
- **Confidence:** Verified (GUC settable). Reasoned (exploit chain).

#### I-01 — Informational — Retention floor basis
`retention_until = period_end + 5 years` is a defensible reading of the IRAS five-year rule. IRAS counts some records from the transaction date and Companies Act records from the end of the financial year. The owner or tax adviser should confirm the basis. The `legal_hold` design is sound.

---

## 4. MFA and authentication assessment

### 4.1 Verified remediations at source
- **Fail-open closed.** `mfa_service.verify_login_code` now raises `mfa_state_changed` when the confirmed device vanishes mid-login (`mfa_service.py:905-918`). This closes `LSG26-M02`, `R16-M04`, `LSG27-M02` and `AUD-M03` (Verified, source).
- **Login gate order** (`auth_service.py:256-300`): password verdict first, then the MFA gate, then token minting.
  - A correct password with no code returns `mfa_required`. The device-scoped wrong-code counter is charged.
  - A locked device returns `mfa_locked`.
  - Recovery codes are consumed atomically.
  - Passkey (`webauthn_required`) is a separate factor path.
- **Lockout:** 5 consecutive failures lock the account for 15 minutes. The login rate limit is 10/min per IP and 30/min per user in the base profile, and **60/120 per minute in the development profile, which is what the live mirror runs**.

### 4.2 Live observations (Verified)

| Check | Result |
|---|---|
| Wrong password and unknown email return identical status and body | ✔ 401 `invalid_credentials`, same message (no user enumeration) |
| `alg=none` token | ✔ 401 |
| Garbage or missing bearer | ✔ 401 |
| Type-confused or oversized login payload | ✔ 400 with a validation error, no 500 |
| Logout then reuse of the access token | ✔ 401 (the session id is revoked) |
| Rotated refresh token replayed | ✔ 401 "revoked" |
| **After that replay, the newest refresh token still works** | ✘ **200**, so no token-family revocation (see M-05) |
| Refresh cookie | `HttpOnly; SameSite=Lax; Path=/api/v1/auth/` but **no `Secure` flag** (see H-01) |
| Access token lifetime | **3600 s**. The base profile is 900 s and `development.py:139` overrides it to 1 h. |

### 4.3 Residual MFA posture
- `mfa_required` after a correct password is an acknowledged two-step oracle. Throttling is present, and this is an accepted trade-off (P194).
- With the signing key public (C-01), **MFA is bypassable by forging tokens**, because a forged access token never touches the login gate. Fixing C-01 is a precondition for any MFA assurance claim.
- I did not exercise TOTP or WebAuthn enrolment, recovery or step-up live, because the demo user has no factor enrolled and enrolling would mutate it. The suites report these paths as covered. I could not verify that independently.

---

## 5. Live E2E ledger — `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/`

All steps were run on 2026-12-21 against the live services as `demo@ledgersg.sg`. Every step was read-only apart from login, refresh and logout. A throwaway email address (not the demo account) was used for the throttle probe, so the demo account was never locked.

| # | Scenario | Observed | Result |
|---|---|---|---|
| E1 | `GET /health/` | 200 `{"status":"healthy","database":"connected","build_sha":"d3312859"}` | ✔ |
| E2 | Web `/` | 307 to `/dashboard`. Strong headers: HSTS, CSP, XFO, COOP/COEP/CORP, Permissions-Policy. Static paths 308 to the trailing-slash form. | ✔ |
| E3 | Login (demo) | 200; access token plus refresh cookie | ✔ |
| E4 | **JWT signature against the repository-published `Z_SANDBOX_SECRET_KEY` fallback** | **Signature verifies (HMAC-SHA256 match).** Only my own token was checked, offline. | ✘ **C-01** |
| E5 | Auth failures and `alg=none` | See §4.2 | ✔ |
| E6 | Cross-tenant access to a random org UUID | 403 `unauthorized_org_access` | ✔ |
| E7 | CORS preflight from `https://evil.example` | 200 with **no** `Access-Control-Allow-Origin`. Preflight from the web origin is allowed, with credentials. | ✔ |
| E8 | `GET /api/v1/nope/` (404) | **Django DEBUG technical 404 page with the URLconf listing** | ✘ H-01 |
| E9 | `GET /admin/login/` | 200, "Django administration" | ✘ H-01 |
| E10 | `http://ledgersg-api.../health/` (plain HTTP) | 200, no redirect | ✘ H-01 |
| E11 | Org list | One org, "Ledger Demo Pte Ltd". A second, **deactivated** org (`ZZ-AUDIT-E2E-A-63650`) is hidden from the list. | see M-04 |
| E12 | Deactivated-org reachability | `GET /{inactive_org}/` → **200**, `members/` → 200, `gst/returns/` → 200 | ✘ M-04 |
| E13 | **F5 return reconciliation** | Documents: INV-00001 1000.00 + 10 × 50.00 − CN-00001 200.00 = **net 1300.00, GST 117.00**. Return boxes: Box 1 = 1300, Box 6 = 117, Box 8 = 117, Box 13 = 1300. **Exact match.** | ✔ |
| E14 | Return status and deadlines | Jan 2026 F5 is `COMPUTED`, due 2026-02-28, "296 days late". `missing_periods` lists the unfiled periods. | ✔ |
| E15 | Dashboard alerts | The "GST Filing OVERDUE" alert is present (`R16-H02` resolved) | ✔ |
| E16 | Dashboard `gst_payable` | `0.0000` while a computed, overdue return carries 117.00 | see L-03 |
| E17 | InvoiceNow settings GET | Returns enabled, participant, status and similar fields. The payload **omits `access_point_url` and `access_point_legal_entity_id`**. | ✘ M-03 |
| E18 | Rate-limit probe (14 failed logins on a throwaway email) | 14 × 401, no 429 | informational (dev profile is 60/min) |
| E19 | Frontend `/login` | 200; page title and branding render | ✔ |

**Not executed live** (see §2.3): invoice creation, filing, payments, banking, Peppol transmission, MFA enrolment, the browser UI journey, and mobile viewport checks.

---

## 6. Findings register

### 6.1 Critical

#### C-01 — The live API signs JWTs with a key published in the repository (STILL OPEN)
- **Evidence (Verified live):**
  - The HS256 signature of a freshly issued access token verifies against the fallback value in `docker/run_z_sandbox_tests.sh:62`.
  - The same value appears in `docker/z_sandbox_last_refresh_summary.md`.
  - The compose file requires `Z_SANDBOX_SECRET_KEY`, but the run script supplies the default when the variable is unset.
- **Impact:**
  - Anyone who has read the public repository can sign an access token with the live key. Whether a forged token for another user is accepted also depends on the `tv` (token version) and `sid` (session) claims, which the server checks. I did not attempt to forge a token for any user (Reasoned: the signature check is the first gate and it passes).
  - A token that passes the signature gate bypasses password login, lockout and the MFA login gate. It still has to name a valid user, session and token version.
  - User ids are UUIDs, so guessing is hard, but any id that leaks (in an API response, an audit row or a log) becomes sufficient.
- **Fix:**
  - Rotate the key and generate it at deploy time (`openssl rand -hex 32`).
  - Make the run script fail when the variable is unset.
  - Add a boot gate that refuses any `SECRET_KEY` that equals a known published value, and add a CI test for it.
  - Consider asymmetric signing or a separate JWT key.
- **Prior reports:** `CRIT-02`, `R16-C01`, `LSG24-C01`, `LSG27-C01`, `LSG31-C02` and `F-C01`. The owner's "dev posture" standing instruction is noted. It is not a mitigation for a public URL.

### 6.2 High

#### H-01 — The public API/web is a development deployment with privileged surfaces (STILL OPEN)
- **Verified live:**
  - DEBUG technical 404 with the URLconf listing.
  - `/admin/login/` reachable.
  - Plain HTTP accepted on the API.
  - Refresh cookie without `Secure`.
  - 1 h access tokens.
  - The CSP on the API is **Report-Only** (the web CSP is enforced).
  - `session_hint` is set with `Domain=jesspete.shop` (the parent domain).
- **Cause:** `DJANGO_SETTINGS_MODULE=config.settings.development`, `DEBUG=true` and the Django dev server (`docker-compose-z-dev-sandbox.yml:18-37`).
- **Fix:**
  - Create a `production`-profile compose override: gunicorn, DEBUG off, admin removed or IP-allow-listed.
  - Force HTTPS at the Cloudflare edge ("Always Use HTTPS").
  - Set `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` and `Secure` on the refresh and `session_hint` cookies.
  - Enforce the CSP.
- **Prior reports:** `HIGH-04`, `R16-H03`, `LSG27-H01`, `LSG31-H04`, `F-H01` and `LSG24-M05`.

#### H-02 — Type-check and production build fail at HEAD (STILL OPEN; the docs say otherwise)
- **Verified:**
  - `npx tsc --noEmit` reports one error, at `coverage-dialog-review.test.tsx(148,9)`.
  - `npm run build:server` fails at "Running TypeScript" with that same error. The test renders `<CoverageDialog open organisationId=… returnId=… />`, but the component takes `orgId` and `onClose`.
  - The error was introduced by commit `f37fce64` (P281).
- **Contradiction with project claims:** the PAD and `AGENTS.md` headers state **"tsc 0"** at P284. That is false at HEAD. The 1381 vitest tests still pass because vitest does not type-check. The project's claims-registry gate did not catch the drift.
- **Impact:** A clean checkout cannot produce the web production artefact. The live mirror is unaffected only because it runs `next dev`.
- **Fix:** Pass `orgId="org-1"` and `onClose={() => undefined}` in the test. Add `tsc --noEmit` and `build:server` to a required CI job. Make the corpus-truth gate execute `tsc`, not only read documents.
- **Prior reports:** `LSG31-H03` and `F-C02`.

#### H-03 — InvoiceNow coverage rules do not match the IRAS basis (STILL OPEN, by design)
- **Verified at source:**
  - `coverage_service.py:379-393` places a document in a period by `COALESCE(tax_point_date, issue_date)`, the F5 tax-point basis (P265).
  - Prior reports say IRAS InvoiceNow timing follows the transaction/invoice date. I did not re-fetch IRAS primary sources this round.
  - There is no per-organisation applicability or cohort model. Some excluded classes, such as reverse-charge purchases, can still appear as reportable.
  - `NA` and `ME` tax codes are folded into the OUT_OF_SCOPE and ZERO_RATED components (`coverage_service.py:215-250`). `ME` is a GST-suspended import, which is not a zero-rated supply.
- **Impact:** Quarter assignment and "overdue" status can be wrong for documents issued near a period boundary. The coverage ledger is positioned as compliance evidence. Local FILED and Peppol DELIVERED states are not IRAS acceptance.
- **Fix:** Obtain an owner or tax decision on the basis, record it in an ADR, and add the cohort model. Hold the feature out of any "compliant" claim until then.
- **Prior reports:** `LSG26-H01/H02/H03`, `LSG27-H03/H04/H05`, `LSG31-H01/H02`, `F-H02`, `GST-01/02` (21_2).

#### H-04 — see §3.3

### 6.3 Medium

| ID | Title | Evidence and impact | Fix | Confidence |
|---|---|---|---|---|
| **M-01** | Retention purge cannot run under the runtime role | §3.3 | Dedicated purge role, or a SECURITY DEFINER function | Verified / Reasoned |
| **M-02** | Purge carve-out is an unauthenticated GUC | §3.3 | Gate the GUC on role membership; apply floor and hold checks to all child guards | Verified / Reasoned |
| **M-03** | `InvoiceNowSettingsCard` can blank the access-point URL and legal-entity id | The settings GET omits both fields (E17). The card initialises them to `""` (`invoicenow-settings-card.tsx:82-83`) and PUTs `""` (lines 113-114). The view writes any key present (`peppol/views.py:227-243`). | Return the two fields from GET (masked as needed), or send only changed fields | Verified (GET payload, source). The blanking PUT was not executed. |
| **M-04** | A deactivated organisation stays fully reachable, and the token's default org points to it | E12. `Organisation.is_active=False` is honoured only by the list view (`organisations.py:109-110`). The middleware does not check it, and the deactivation path itself releases the UEN. The refresh cookie's `default_org_id` for the demo user is the deactivated `ZZ-AUDIT-E2E-A-63650` org. Writes were not tested. | Refuse org-scoped mutations when inactive (read-only allowed with an explicit flag). Do not embed an inactive org as the default claim. Clean the leftover audit orgs from the demo account. | Verified (reads) / Reasoned (writes) |
| **M-05** | Refresh-token replay does not revoke the family | E-series in §4.2: after a rotated token is replayed (401), the newest token still refreshes (200). A stolen-then-rotated token gives the attacker no access, but a replay that is detected does not log out the legitimate session or alert. | Revoke all outstanding refresh tokens for the `sid` on replay detection and emit a CRITICAL audit row | Verified live |
| **M-06** | Published dev credentials | The repo documents `Z_SANDBOX_DB_PASSWORD`, `Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` and the Redis password. Ports are loopback-bound (Verified in compose), which limits the DB and Redis exposure. The values still enable any local-network pivot and are reused as test requirements. | Generate per-deployment secrets. Keep test-only values in a clearly separate file. | Verified (docs, compose) |
| **M-07** | `main` has no branch protection | GitHub API for `branches/main` returns `protected: false`. Schema-critical commits land directly on `main`. | Require PRs, the CI gates (including H-02) and a review for `database_schema.sql` | Verified (unauthenticated API; the value can be hidden from unauthenticated callers, so confirm in repo settings) |
| **M-08** | `CoverageDialog` still gives a false all-clear, and shows the stored deadline | The green "Every covered document carries its submission evidence…" branch fires whenever `never_submitted + declared == 0` (`coverage-dialog.tsx:381-386`). It does not look at `totals.review_required`, and `coverage_position()` does not count `LATE_SUBMITTED` or `TIMING_UNKNOWN` in `totals` (`coverage_service.py:1546-1576`). It also renders `row.deadline` (line 438), not the projected `effective_deadline`. | Add `review_required`, `late_submitted` and `timing_unknown` to `totals` and to the all-clear condition. Render `effective_deadline`. | Verified (source) |
| **M-09** | Held-volume upgrade path is incomplete | Scripts exist for P278–P282 only. There is no apply script for the v1.2.90 and v1.2.91 rungs (P274, P275). `apply_p279_rung.py` is reported to re-run over the v1.2.96 carve-out (carried). Fresh loads are fine (X1). Populated volumes can only be wiped and rebuilt, or upgraded by hand. | Provide idempotent, version-stamped scripts for every rung, with a catalog-equivalence check between fresh and upgraded databases | Verified (listing) / Carried (clobber claim) |

### 6.4 Low and informational

| ID | Title | Notes |
|---|---|---|
| **L-01** | `journal.entry` / `banking.payment` FKs to organisation remain CASCADE | Inert for `journal.entry` (no-delete trigger). Make `journal.entry` consistent (`RESTRICT`) and confirm `banking.payment` retention. |
| **L-02** | Docs contradict reality | PAD/AGENTS headers claim `tsc 0` (H-02). The `docker` runbook still carries older expected counts (carried from `LSG26-L02`). |
| **L-03** | Dashboard `gst_payable` shows 0.00 while a computed, overdue return owes 117.00 | Probably "filed and unpaid only", but the label reads as total liability. Rename it or show the unfiled computed amount separately. Reasoned. |
| **L-04** | Demo data hygiene | `gst_registered=true` but `gst_registration_regime='NONE'` on the demo org. Several leftover `ZZ-AUDIT-*` orgs under the demo user. |
| **L-05** | `session_hint` cookie scoped to the parent domain | Non-sensitive but shared with every `*.jesspete.shop` host. Scope it to the web host. |
| **I-02** | `core.schema_rung_history` is not `FORCE RLS` | Intentional (migration tooling writes it). Document it. |
| **I-03** | Reference tables without RLS, including `core.app_user` | By design, because login precedes tenant context. Keep the column-level grant discipline. |
| **I-04** | Project-reported test totals | 4807 backend / 86 e2e are not independently re-run here. Vitest 1381 was re-run and matches. |

### 6.5 Findings that did NOT reproduce
- **`F-M02` (21_4): "vitest exits non-zero due to an unhandled rejection."** In my run, vitest exited **0** with 168 files and 1381 tests passing. Radix `DialogTitle` warnings were not investigated. I did not reproduce the claim.
- **`LSG26-L01` ("100% secure" claim):** I found no such string in `README.md`, `AGENTS.md`, `CLAUDE.md` or the `pyproject.toml` files. The GitHub description cannot be checked from the checkout, so I mark this Unverifiable.

---

## 7. Prior-audit reconciliation

Counts of individual finding IDs differ per report. The table groups them by root cause, which is how the later reports themselves converged.

| # | Root-cause family | Reports raising it | Status at HEAD | Evidence |
|---|---|---|---|---|
| 1 | OS/OP out-of-scope documents crash F5 compute (CHECK `ck_coverage_exclusion_has_reason`) | 20_1 GST-01; 20_3 HIGH-01; 20_5 R16-H01; 20_6 H01; 20_7 H02; 20_8 AUD-H01 | **Resolved at source** | `_automatic_exclusion_reason` supplies the reason (`coverage_service.py:329-361`); the CHECK is intact in the schema. No live OS/OP journey run. Reasoned. |
| 2 | Manual declarations keep a pre-filing deadline | 20_1 GST-02; 20_5 R16-H05; 20_6 H03; 20_7 H07; 20_2 H06 | **Partially resolved** | Server projects `effective_deadline` and P279 supersession exists (Verified, source and schema). The dialog still shows the stored deadline (M-08). |
| 3 | Filing timestamp truncated in UTC | 20_1 GST-03; 20_2 H04; 20_6 M03; 20_7 H06 | **Resolved at source** | `_tz.localdate(gst_return.filed_at)` (`coverage_service.py:172`, `:1235`). Verified (source). |
| 4 | UI false all-clear | 20_1 UI-01; 20_5 R16-H06; 20_6 H04; 21_4 F-H05 | **Partially resolved** | Ledger-staleness gating added. `review_required`, `LATE_SUBMITTED` and `TIMING_UNKNOWN` still do not gate it (M-08). |
| 5 | Journal link overstates reconciled cash; REFUND sign | 20_1 FIN-01; 20_3 HIGH-02; 20_5 R16-H07; 20_6 M02; 20_7; 20_8 | **Resolved at source** | Liability-signed `linked_sum` with the admission gate (`return_service.py:4943-4975`). Gross-vs-net cash-leg residual (21_2 FIN-01) not re-checked. |
| 6 | Allocation `linked_at/linked_by` mutable | 20_1 DB-01; 20_2 M01; 20_5 R16-M03; 20_6 M01 | **Resolved (catalog)** | `enforce_allocation_append_only` references `linked_at` (Verified in the catalog). Behavioural test not executed. |
| 7 | InvoiceNow period basis uses the F5 tax point | 20_2 H01; 20_6 H02; 21_1 H01; 21_2 GST-01; 21_4 F-H02 | **Open** | H-03. |
| 8 | No applicability or cohort model; excluded classes reportable | 20_1 GST-04; 20_2 H02/H03; 20_7 H04/H05; 21_1 H02; 21_2 GST-02 | **Open** | H-03. |
| 9 | Supply classification invents certainty (mixed/missing) | 20_2 M03; 20_3 MED-02; 20_6 M04 | **Partially resolved** | P280 added the six-value vocabulary and review markers (Verified, schema). `NA`/`ME` folding remains (H-03). BCRS lines mixed-review (21_4 F-H06): Reasoned open, because the coverage service has no BCRS awareness (grep zero). |
| 10 | Repo-published JWT signing fallback | 20_3 CRIT-02; 20_4 C01; 20_5 C01; 20_7 C01; 21_1 C02; 21_4 F-C01 | **Open** | C-01 (Verified live). |
| 11 | Public mirror is a dev deployment | 20_3 HIGH-04; 20_4 M05; 20_5 H03; 20_7 H01; 21_1 H04; 21_4 F-H01 | **Open** | H-01 (Verified live). |
| 12 | MFA mid-flight fail-open | 20_2 M02; 20_5 M04; 20_7 M02; 20_8 | **Resolved at source** | `mfa_state_changed` (Verified, source). |
| 13 | Five-year retention vs cascade design; evidence archive partial | 20_2 M05; 21_1 C01; 21_2 DB-03 | **Partially resolved** | FKs RESTRICT, floor, hold (Verified). Purge usability and the GUC gate are new issues (M-01, M-02). Archive completeness (P283/P284) not verified. |
| 13a | Migration-provenance / `schema_rung_history` honesty | 20_2 M04; 20_6 M06; 21_2 OPS-02 | **Not re-verified** | History rows carry `FRESH-BOOT` provenance. Not re-checked on a populated volume. |
| 14 | Multiple default orgs per user | 20_5 M02; 21_4 F-M01 | **Open** | The DB has no unique index on the default flag (catalog query returned none). Ordering is deterministic since P274, but the constraint is not enforced. The live token's default points at an inactive org (M-04). |
| 15 | Missing overdue and unfiled return alert | 20_5 R16-H02 | **Resolved** | Alert present live (E15). Verified. |
| 16 | Migration scripts: P243 extraction zero DDL; `--rung-version` and stamp failures | 20_3 CRIT-01/HIGH-03; 21_2 DB-02 | **Partially resolved** | `apply_p244/p251` now carry `--rung-version` (grep). P243 extraction and held-volume runs not re-executed (M-09). |
| 17 | Rate-limit identity collapses to the Docker bridge | 20_5 R16-M01; 21_4 F-M07 | **Not re-verified** | The compose sets `TRUSTED_PROXIES=127.0.0.1` per docs. A live check needs a spoofed-header test, which I avoided. |
| 18 | `main` unprotected | 20_2 M07; 20_5 M06; 21_1 M03 | **Open** | M-07. |
| 19 | Dashboard threshold ≠ statutory registration test; currency basis | 20_1 FIN-02; 20_3 MED-05; 20_5 M05 | **Not re-verified** | Carried. The live demo's metrics are SGD-only, so they do not exercise the currency case. |
| 20 | Coverage rebuild cost scales with the full period | 20_1 OPS-01; 20_5 M07; 21_2 OPS-01 | **Partially resolved** | Transmission scan scoped to the period (P263). Not benchmarked. |
| 21 | Web test tree blocks `tsc`/build | 21_1 H03; 21_4 F-C02 | **Open** | H-02 (Verified). |
| 22 | `declare_document` HTTP 500 on NUMERIC overflow | 20_3 MED-03 | **Not re-verified** | Source comments at `coverage_service.py:911,1042` describe a guard. No live test. |
| 23 | `supersede_declaration` row lock; ACTIVE filter on evidence submit | 21_4 F-M03/F-M04 | **Not re-verified** | Carried. |
| 24 | Settings card wipes access-point fields | 21_4 F-H03 | **Open (new evidence)** | M-03. |

Families 13a, 17, 19, 22 and 23 are the ones I could not close here. They need a Python 3.12 environment with the full stack.

---

## 8. GST F5 / F7 / F8 and InvoiceNow observations

Regulatory points below are engineering observations, not legal advice.

- **F5 arithmetic (Verified live).** The demo return reconciles exactly: net sales 1300.00, GST 117.00 at 9%, credit-note netting correct. All 21 box fields are returned. Box 5, 7, 9 to 12, and 14 to 21 are zero as expected for this data.
- **Return lifecycle.** The `COMPUTED` and overdue state is surfaced, with `filing_late`, `days_late` and `f7_window_closed` fields. `FILED` is local state and not IRAS acceptance (`I-01` in earlier reports, still true).
- **Filing dates** use the Singapore civil date in the coverage code paths I read (`timezone.localdate()`, Asia/Singapore). `now()::date` is used inside the DB purge guard, which runs in the DB session timezone (see M-02).
- **Immutability.** A filed return is protected at the database level. The audit trigger fires on insert, update and delete.
- **F7, F8 and the retained-asset schedule** are implemented and guarded by the retention RESTRICT chain. I did not execute them.
- **InvoiceNow:** open items are in H-03. The local ledger state must not be described as IRAS acceptance.
- **Retention:** the five-year floor is a reasonable default (I-01).

---

## 9. Pre-mortem — most likely failure modes

1. **A token is forged against the public mirror** (C-01) and used to read or alter data in any organisation the forger can name. This is the highest-probability, highest-impact risk.
2. **A voided invoice keeps a ghost coverage row** (H-04), producing a "never submitted" InvoiceNow gap on a return that was filed correctly.
3. **A retention purge fails in production** (M-01) the first time an operator runs it with the serving credentials, or someone "fixes" it by widening grants and the GUC becomes a tamper switch (M-02).
4. **A release is cut from HEAD** and the web build fails (H-02).
5. **A user deactivates an organisation expecting it to freeze** and it keeps accepting activity (M-04).

---

## 10. Remediation plan and acceptance gates

| Priority | Action | Acceptance gate |
|---|---|---|
| P0 | Rotate and generate `SECRET_KEY`. Add a boot gate against known values. | A previously valid token returns 401. A CI test fails when `SECRET_KEY` equals a published value. |
| P0 | Production-profile compose for the public mirror. Edge HTTPS. `Secure` cookies. | `GET /nope/` returns a plain 404. `/admin/` is not public. `http://` redirects. The refresh cookie carries `Secure`. |
| P0 | Fix the test typing error. Add `tsc` and `build:server` to a required CI job. | `npm run typecheck` and `npm run build:server` exit 0 on a clean checkout. |
| P1 | RLS DELETE policy for source-linked coverage rows, plus an app-role test | An app-role `DELETE` of a stale source row removes it. A manual row stays protected. |
| P1 | Dedicated retention role, GUC role-gate, floor and hold checks on all child guards | The purge succeeds under the purge role only. A `SET` in the app role cannot delete evidence. |
| P1 | Decide InvoiceNow basis and cohort (ADR). Update `coverage_service` and the UI wording. | A boundary-date fixture (issue date and tax point in different quarters) lands in the ADR-chosen quarter. |
| P2 | Dialog: `review_required`, `late_submitted`, `timing_unknown` in totals and all-clear. Render `effective_deadline`. | A vitest test with each state shows no green banner. |
| P2 | Settings GET returns AP fields. | A save with unchanged fields does not alter stored values (e2e or contract test). |
| P2 | Inactive-org write refusal. Do not use an inactive org as the default claim. | Mutations on an inactive org return a typed 403. |
| P2 | Refresh-family revocation on replay | After a replayed token, the newest token returns 401 and a CRITICAL audit row exists. |
| P2 | Branch protection. Rung scripts for v1.2.90 and v1.2.91. Catalog-equivalence check (fresh vs upgraded). | CI blocks direct pushes. An upgraded volume's catalog hash equals a fresh load's. |

**Commands for the user to re-run the unverified gates** (Python 3.12, PG 16+/17):
```bash
# backend
cd apps/backend && pytest -q          # project reports 4807 passed
# schema oracle (PG 17)
createdb ledgersg_audit && psql -v ON_ERROR_STOP=1 -d ledgersg_audit -f database_schema.sql
# web
cd apps/web && npm ci && npm run typecheck && npm run build:server && npx vitest run
```

---

## 11. Verification ledger

| Claim | How checked | Result | Confidence |
|---|---|---|---|
| Schema v1.2.96 loads with no errors on PG 17.5 | `psql -f database_schema.sql`, `grep -c ERROR` on the log | 0 errors | Verified |
| 157 policies; 47 tables + 1 view | `pg_policies`, `pg_tables`, `pg_class` | matches the documented census | Verified |
| `ledgersg_app` `DELETE` on a non-manual coverage row returns 0 rows | SQL as `ledgersg_app` with org GUC | `DELETE 0`, row remains | Verified |
| `SET app.retention_purge` succeeds as `ledgersg_app` | SQL | `authorised` | Verified |
| JWT signature matches the published fallback | offline HMAC on my own token | match | Verified |
| Live debug/admin/plain-HTTP/cookie/TTL findings | HTTP requests | as §5 | Verified |
| F5 Jan 2026 reconciles to documents | API reads plus arithmetic | exact | Verified |
| `tsc` error, `build:server` failure | executed | 1 error, build exit 1 | Verified |
| vitest 1381 pass | executed | exit 0 | Verified |
| `main` unprotected | GitHub REST, unauthenticated | `protected: false` | Verified (caveat in M-07) |
| OS/OP crash fixed | source and schema CHECK read | fix present | Reasoned |
| MFA fail-open fixed | source read | `mfa_state_changed` | Reasoned (source) |
| Backend pytest, Playwright, held-volume upgrades | not run | | Unverifiable here |

**Cleanup.** The scratch PostgreSQL instance was stopped, and the clone is unmodified (`git status` clean). The only artefacts are `node_modules` in the clone (git-ignored) and this report.

**Suggested commit grouping for fixes:**
1. Secrets and deploy profile (C-01, H-01).
2. Web typing and CI gate (H-02).
3. Schema RLS/retention rung v1.2.97 (H-04, M-01, M-02).
4. InvoiceNow decision ADR plus code (H-03, M-08).
5. Small fixes (M-03, M-04, M-05).
