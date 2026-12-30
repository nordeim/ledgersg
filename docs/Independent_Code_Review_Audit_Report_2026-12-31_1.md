# Independent Code Review & Audit Report — LedgerSG

**Date:** 2026-12-31 · **Round:** 1 of the 2026-12-31 series
**Repository:** `nordeim/ledgersg` @ `0bbc351f` (main, 2026-12-31) · **Schema:** v1.2.108 · **Remediation state:** P335
**Live surfaces:** https://ledgersg.jesspete.shop/ (web) · https://ledgersg-api.jesspete.shop/health/ (API)
**Reviewer posture:** independent, read-only on the repository; no file in the repo was modified; no token forging and no write journeys against the live demo (see §1.4).

---

## 0. Executive Summary

LedgerSG is a mature, unusually well-instrumented codebase: 1,565 commits, ~62.7K lines of backend Python, ~33.4K lines of frontend TypeScript, a single 14,299-line SQL-first schema with 158 row-level-security policies, and a self-imposed audit culture (92 prior independent reports, each consumed by a numbered remediation wave). The core accounting and GST-compute logic is **correct for the ordinary filer** — box semantics match IRAS, the compute population is tax-point based, the period lock holds at three levels, and filed returns are immutable at both the service and the database layer. **No regression was found in the five most recent schema commits**: the full schema loaded into a real PostgreSQL 16.4 with exit 0 and zero errors, the catalogue matched every claimed invariant (47 tables + 1 view, 158 policies, rungs 1.2.102–1.2.108 present, the five RESTRICT foreign keys, the validated constraint, the revoked INSERT grant), and the populated-database guard refused every unsafe reload shape I tried.

The problems are concentrated at the edges the schema does not protect:

1. **The public deployment is a development server.** The live API runs with `DEBUG = True` (it prints Django's technical 404 page and its full URL table, including `__debug__/` and `admin/`), and the live web app is served by `next dev` (development React chunks, HMR client, a visible "Open Next.js Dev Tools" button, a CSP containing `'unsafe-eval'`). The refresh cookie is issued without `Secure`. This is the project's documented "intentional dev mirror" posture — but it is exposed to the internet under the project's own domain, and it has been deferred as "owner-side" in every wave from P324 to P335.
2. **The JWT signing key is published.** `docker/run_z_sandbox_tests.sh:73` exports a fallback `SECRET_KEY` and `docker/z_sandbox_last_refresh_summary.md:7` documents another; the live API signs with HS256. If either published value is the live key, anyone can mint an Owner token for any organisation. I deliberately did not forge a token to confirm; the 2026-12-30 report 1 states it confirmed the match live.
3. **Two MFA bypass paths exist at source.** A TOTP-enrolled user's passkey login never prompts for TOTP, and registering a passkey needs only the password (no step-up) — so a stolen password plus a stolen access token lets an attacker enrol a passkey and log in without the second factor, persistently. Separately, the organisation MFA policy endpoint (`require_mfa_for_roles`, `require_four_eyes_filing`, `require_verified_uen_filing`) is gated only by `CanManageOrg` with no step-up, so a hijacked manager session can switch the whole MFA regime off in one request.
4. **The three 2026-12-30 audit reports have not been triaged.** They landed after P335 and appear in no remediation plan. Of their 63 findings: 4 were already fixed at source, 46 are deferred by the standing register (mostly the same owner-side / tax-owner items as before), 2 are refuted by the current code, 6 are not verifiable from the repo, and **3 are genuinely open** — the typed-envelope contract is not universal (≥24 error responses omit `details`; P335's own AST pin is blind to them), the demo-compaction Redis sweep opens Redis without the URL password, and the restore runbook still tolerates FK/role errors and cuts over non-atomically.

**Counts (this report's own findings):**

| Severity | Count | One-line |
|---|---|---|
| 🔴 Critical | 3 | Public DEBUG=True API · public Next dev server · published JWT signing key |
| 🟠 High | 7 | 2× MFA bypass · tax-point pull-back into filed period · `service.py` skips boot gates · F7 request has no step-up · InvoiceNow period/cohorts (deferred) · restore runbook residual |
| 🟡 Medium | 11 | Amendment trigger gap · declaration hash too narrow · god-class `return_service.py` · compute logic ×8 · MFA ops commands under RLS · duplicate passkey rows · no factor-added notification · fail-open audit legs · envelope pin blind · health over-exposure · cookie without `Secure` |
| 🟢 Low | 14 | Concurrency/savepoint gaps · snapshot mutable pre-filing · override sanity · rate-on-issue-date · demo litter · doc drift · console warnings … |
| ⚪ Info | 7 | Not-modelled items (S108 penalty, bad-debt relief, customer accounting) · break-glass is detective · skill runner false-green · … |

**Prior-finding resolution (the nine reports requested):** 183 classified rows — **58 RESOLVED-VERIFIED, 15 RESOLVED-PARTIAL, 0 REFUTED, 3 OPEN, 91 DEFERRED-REGISTERED, 16 NOT-VERIFIABLE.** Every code-level Critical/High defect in the 2026-12-28/29 reports is fixed at source and I re-verified the fix. The 91 deferrals cluster into four repeating themes — the dev-mirror posture and its published key (owner-side), the InvoiceNow tax-point/cohorts model (tax-owner), branch protection (GitHub setting), and the parity-drill baseline. None of them is a forgotten bug; all are recorded decisions — but three of them are live exposures on the public host today.

**Recommendation:** the schema needs nothing. Fix the two MFA bypasses (MFA-01/02) and the `service.py` gate gap next — they are small, code-level, and fully within the project's control — and take the public host out of DEBUG/dev-server mode (or put it behind Cloudflare Access) before anything else.

---

## 1. Scope, Plan & Method

### 1.1 Scope (as requested)
- Deep read of `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` (architecture absorbed; line-level review focused on the areas below).
- Code review / audit with attention to **recent commits touching `apps/backend/database_schema.sql`** (the five rungs v1.2.105 → v1.2.108 plus the P334 guard edit), **MFA**, and **GST returns**.
- Reconciliation of nine prior reports (`2026-12-28_3/_4`, `2026-12-29_1…_5`, `2026-12-30_1/_2`) plus `2026-12-30_3`, which landed in the same commit and was included for completeness.
- Review of the container/tunnel documentation (`docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/docker-compose-z-dev-sandbox.yml`).
- Live end-to-end validation against the two public URLs with the demo account.

### 1.2 Plan executed (ANALYZE → PLAN → VALIDATE → IMPLEMENT → VERIFY → DELIVER)
| Phase | What was done |
|---|---|
| ANALYZE | Cloned at `0bbc351f`; mapped the tree (backend/frontend/docs/skills); read the schema header and its rung convention; extracted the five recent schema diffs; read the audit index and the project's disposition doctrine. |
| PLAN | Chose the smallest set of independent checks that would prove or disprove the user's three priority questions (schema regression? MFA sound? GST correct? are prior findings closed?): a **real-database load rehearsal** for the schema, **source-level review** for MFA and GST, **row-by-row reconciliation** of the nine reports against the P330–P335 ledgers and the tree, and a **live API + browser journey**. |
| VALIDATE | Confirmed tooling (PostgreSQL 16.4 via the Zonky embedded build + `psql` 16.2; Python 3.12; `agent-browser` 0.44; `curl`/`jq`); confirmed both public URLs were reachable before writing scenarios. |
| IMPLEMENT | Built `scripts/schema_load_rehearsal.sh` (initdb → load → catalogue inspection → guard rehearsal) and `scripts/e2e_live.py` (45 API checks + CORS + headers + debug markers). Delegated four bounded source reviews in parallel (MFA, GST, prior-findings A, prior-findings B) with explicit read-only briefs. |
| VERIFY | Re-verified at source every High/Critical claim the delegated reviews returned (MFA-01/02, GST-01/04/07, `service.py` gates, `request_f7`, the envelope sites) before carrying it into this report; inspected screenshots; re-ran the live suite three times as paths were corrected. |
| DELIVER | This report. |

### 1.3 Skills used (from `skills/skills-catalog.md`)
- **`code-review-and-audit`** — the tiered pipeline (static → security → quality → tests → perf → expert review) and the severity-tiered report format adopted here. Its `audit_runner.py` was executed in `security-only` mode: the security phase was **skipped** (`security_scan.py` not present in the skill) yet the runner printed `overall_status: PASSED` — a vacuous green, recorded as INFO-04 and not relied upon.
- **`code-review-checklist`** — the 12 tactical categories (correctness, security, performance, quality, testing, documentation, error handling, naming, type safety, React/UI, LLM, anti-patterns) applied to the MFA/GST reviews.
- **`verification-and-review-protocol`** — the Iron Law: every claim below is tagged **Verified** (executed or read at source), **Reasoned** (inferred), or **Not verified**.
- **`webapp-testing-journey` / `agent-browser`** — the live browser journey.
- Not used: `code-quality-standards` (Six-Axis) and `security-and-hardening` — their criteria are reflected in the review dimensions but the files were not opened.

### 1.4 Deliberately not done (and why)
- **No token forging.** Confirming that the live API accepts tokens signed with a published key would require minting one; that crosses from testing into exploitation of a live service. The risk is reported with its evidence and confidence stated.
- **No write journeys on the live demo.** The demo organisation holds one canonical document and is shared; earlier audit rounds left 41 litter organisations and 37 live sessions behind. Creating invoices, periods or filings would add to that. Write paths are therefore **not verified live**; the project's own e2e suite (92 specs, reported green at P335) covers them but was not executed here.
- **No project test-suite execution.** `pytest`/`vitest`/`ruff`/`mypy`/`tsc`/`eslint` were not run (no project venv or Redis in this environment). Commands for the owner are in §14.
- **Mobile viewport not verified.** `agent-browser viewport 375 812` had no effect in this environment (`clientWidth` stayed 1280); the mobile layout is therefore unverified by me.

---

## 2. Architecture Understanding (only what matters for the findings)

- **Stack.** Django 6 + DRF on PostgreSQL 16/17, Celery + Redis, Next.js 16 / React 19 / TypeScript frontend. Multi-tenancy is shared-schema with `org_id` on every tenant table and **Row-Level Security** driven by `app.current_org_id` / `app.current_user_id` session variables set per request.
- **SQL-first schema.** `apps/backend/database_schema.sql` is the single source of truth; every Django model is `managed = False`; `makemigrations` is forbidden. New work is appended as idempotent **rungs** at the end of the file (currently v1.2.108, 39 `scripts/apply_p*_rung.py` scripts carry rungs to already-populated databases). The file opens with `DROP SCHEMA … CASCADE ×7`, which is why the P332/P334 populated-database guard at the head matters.
- **Auth.** JWT access tokens (HS256) held in memory only; refresh token as an HttpOnly cookie (`Path=/api/v1/auth/`, `SameSite=Lax`); a JS-readable `session_hint` cookie gates silent refresh. MFA = TOTP (sealed with Fernet), WebAuthn passkeys, recovery codes, and **step-up** (a 300-second, scope-bound re-auth stamp) for sensitive actions. Org-level MFA policy (`require_mfa_for_roles`, four-eyes filing, UEN-verified filing) and a filing break-glass record.
- **GST.** A 21-box Form F5 model (`gst."return"`), F7 amendment requests and F8 final returns, compute → review (per-box override with a ≥10-character reason) → file (immutable, hashed snapshot) → amend, a period lock enforced in the service, in a DB trigger on `journal.line`/`journal.entry`, and by refusing to file an open period; partial-exemption apportionment with GL posting; turnover and regime monitors; InvoiceNow/Peppol transmission via Storecove with a coverage ledger.
- **Audit trail.** `audit.event_log` is append-only; the only write path is the SECURITY DEFINER function `audit.append_event`, called through `AuditEventLog.emit()`. `emit(critical=False)` is **fail-open** by doctrine (a failed emission is logged and the operation proceeds); `critical=True` re-raises and rolls the caller back.
- **Deployment.** `docker/docker-compose-z-dev-sandbox.yml` is a four-service **development mirror** (`config.settings.development`, `DEBUG=true`, `runserver`, `next dev`) that the project publishes through a Cloudflare Tunnel at the two public URLs.

---

## 3. 🔴 Critical Findings (3)

### DEP-01 · Public API runs with `DEBUG = True`
- **Category:** security misconfiguration · **Confidence:** **Verified live.**
- **Evidence:** `GET https://ledgersg-api.jesspete.shop/api/v1/does-not-exist/` → HTTP 404 `text/html`, 4,248 bytes: *"Page not found … Using the URLconf defined in config.urls … Django tried these URL patterns, in this order: `__debug__/`, `health/`, `api/v1/`, `api/v1/health/`, `api/v1/security/csp-report/`, `api/v1/auth/`, … `admin/` … You're seeing this error because you have DEBUG = True in your Django settings file."* The page also shows the internal request URL as `http://localhost/…`.
- **Impact:** Any unhandled exception on the public API renders Django's technical 500 page — full traceback, local variables, SQL queries and settings (Django masks names containing KEY/SECRET/PASS/TOKEN; everything else is shown). The routing table (including the `__debug__/` debug-toolbar route and `admin/`) is disclosed to every visitor. `ALLOWED_HOSTS` is permissive under DEBUG.
- **Root cause:** the public host is the dev mirror (`docker-compose-z-dev-sandbox.yml:39,47,212-214`); the project registers this as intentional (`REMEDIATION_PLAN_2026-12-30_P330.md` §3; 12-29_4 H-01 "by design").
- **Fix:** Serve the public host from `config.settings.production` behind a real WSGI server (the P110 stack exists for this), **or** keep the mirror but place both hostnames behind Cloudflare Access so only authenticated operators reach it. If the demo must stay public, at minimum run the API with `DEBUG=False` (the production JSON 404 handler already exists at `config/urls.py:225-240`).

### DEP-02 · Public web app is served by the Next.js development server
- **Category:** security misconfiguration · **Confidence:** **Verified live.**
- **Evidence:** The `/dashboard/` HTML loads `/_next/static/chunks/…react-dom-client_development…js`, `…next-devtools…js` and `…[turbopack]_browser_dev_hmr-client…js`; the accessibility tree exposes a button **"Open Next.js Dev Tools"**; the CSP is `script-src 'self' 'unsafe-eval' 'unsafe-inline'` (no nonce). `x-powered-by: Next.js`.
- **Impact:** Source maps and the dev overlay are reachable; HMR endpoints are exposed; the CSP is the development profile (the P16 production posture is a per-request nonce with no `unsafe-eval`). Every visitor sees the dev-tools badge.
- **Fix:** As DEP-01 — production build (`next build` + `next start`, the standalone output the repo already produces) or Cloudflare Access.

### DEP-03 · JWT signing key is published in the repository; live API uses HS256
- **Category:** cryptographic / credential exposure · **Confidence:** **Reasoned** (not exploited — see §1.4). The published literals and the HS256 header are Verified; whether the live key equals a published one is asserted by the 2026-12-30 report 1 (C-01), not by me.
- **Evidence:** `docker/run_z_sandbox_tests.sh:73` — `export Z_SANDBOX_SECRET_KEY="${Z_SANDBOX_SECRET_KEY:-<fallback>}"` (a literal default); `docker/z_sandbox_last_refresh_summary.md:7` documents a *different* dev `Z_SANDBOX_SECRET_KEY`; `config/settings/development.py:137-141` re-binds `SIMPLE_JWT` without a separate `SIGNING_KEY`, so `SECRET_KEY` is the JWT key under dev settings (`base.py:28,414`). Live login returns `{"alg":"HS256"}` tokens (E2E check A2). The two published literals differ (sha256 prefixes `2b1e7610…` vs `2a44d248…`).
- **Impact:** If the live process uses either published value, anyone can mint a valid access token for any `user_id`/`default_org_id` — including the demo Owner — and read or write any organisation's books on the public API. The production settings' deny-lists (`production.py:97-142`) refuse these literals, but the live host runs the *development* settings, where the deny-list does not apply.
- **Fix (owner-side, small):** rotate `Z_SANDBOX_SECRET_KEY` on the live host to a random ≥50-char value not present anywhere in the repo (this invalidates all live sessions); remove the fallback default from the runner (`:?` interpolation guard only); scrub the literal from `z_sandbox_last_refresh_summary.md` and git history if feasible; then re-test that a token signed with the old published key is refused.

---

## 4. 🟠 High Findings (7)

### MFA-01 · Passkey lane bypasses TOTP enrolment and requires no step-up to register
- **Category:** security (authentication bypass) · **Confidence:** **Verified at source.**
- **Location:** `apps/backend/apps/core/services/webauthn_service.py:413-450` (`begin_registration(user, password)`), `:463-569` (`finish_registration`), `:613-664` (`begin_passwordless`), `:688-749` (`begin_login`), `:1010-1045` (`finish_assertion` login arm); contrast `auth_service.py:277-294`.
- **Evidence:** `webauthn_service.py` contains exactly one `require_step_up` call — line 1124, scope `passkey_removal`. `begin_registration` verifies the password (`verify_password_with_lockout`) and mints the challenge; nothing checks for a confirmed TOTP device or a step-up stamp. `finish_assertion`'s login arm calls `generate_tokens(user)` at line 1045 with no TOTP check; only the password path (`login_user`) enforces TOTP precedence.
- **Impact:** An attacker who has a TOTP-protected user's password **and** one live access token (60 minutes on the live host) can (1) register their own passkey via `register/begin` + `register/finish`, then (2) log in with that passkey alone, never seeing a TOTP prompt. The passkey survives a password reset (`confirm_password_reset` clears only the lock ladder). The UI copy "sign-in can now use it as your second factor" (`passkey-card.tsx:105`) is misleading for this case.
- **Fix:** Add a `factor_add` step-up scope and call `require_step_up` in `begin_registration`/`finish_registration` for users who already hold a factor; refuse `begin_login`, `begin_passwordless` and the login arm of `finish_assertion` when a confirmed TOTP device exists (or require the TOTP as well). Send a notification on passkey add (MFA-05).

### MFA-02 · Organisation MFA policy can be weakened with no step-up
- **Category:** security / regulatory control · **Confidence:** **Verified at source.**
- **Location:** `apps/backend/apps/core/views/organisations.py:825-857` (`OrganisationPolicyPutView`); `org_policy_service.py:50-59, 636-661`; `mfa_service.py:1236-1252` (`STEP_UP_SCOPES`).
- **Evidence:** `permission_classes = [IsAuthenticated, IsOrgMember, CanManageOrg]` … `row, stamped = org_policy_service.set_policy(org, key, request.data)` — no `require_step_up`; `STEP_UP_SCOPES` = `filing, gst_amend, gst_payment, payments, exports, role_grants, mfa_deactivate, passkey_removal, org_deactivation, gst_registration, gst_settings, coverage_correction, bank_details` — no policy scope. The keys include `require_mfa_for_roles`, `require_four_eyes_filing`, `require_verified_uen_filing`.
- **Impact:** A hijacked manager session can switch off the organisation's MFA requirement, the maker-checker filing control and the UEN gate in a single request, and re-issue enrolment windows indefinitely. Turning four-eyes off sidesteps the break-glass record, which *is* step-up-gated and reviewed; the service's own docstring calls that escape "unaudited, unexpiring, unreviewed". The only evidence is the §11a DB trigger.
- **Fix:** Add an `org_policy` step-up scope to the PUT view; emit a `critical=True` audit row on every policy write (at least for weakening changes).

### GST-01 · A payment dated before its invoice pulls the supply's tax point into a filed period (warn-only)
- **Category:** regulatory (output tax can go undeclared) / reliability · **Confidence:** **Verified at source.**
- **Location:** `apps/backend/apps/banking/services/payment_service.py:780-788` and `:1593-1610` (`_warn_tax_point_crosses_filed_return`); `calculation_service.py:335`.
- **Evidence:** `if document.document_type.startswith("SALES") and payment.payment_date < (document.tax_point_date or document.issue_date): document.tax_point_date = payment.payment_date` followed by a **typed warning**; the comment records the design: "when a FILED/AMENDED return covers the payment-date period the statutory figures are locked and the amendment flow is the remedy (logged, disclosed in the README's known-limitations register)."
- **Impact:** A February deposit against an April invoice, after the February return is filed: the supply is omitted from April's Box 1/6 (its tax point is now February), February's filed return never had it, and nothing forces an F7. Output tax goes undeclared unless the operator acts on a one-time warning.
- **Note:** This is a **registered known limitation**, not an unknown bug — the severity reflects the regulatory consequence, not negligence.
- **Fix:** Refuse the pull-back with a typed 409 when the payment-date period is FILED/AMENDED (or require an explicit acknowledgement that auto-creates the F7 request); have `generate_f5` report a count of supplies displaced into filed periods so the omission is visible every period.

### DEP-04 · `service.py` settings module skips every production boot gate and defaults filing MFA off
- **Category:** security / regulatory · **Confidence:** **Verified at source.**
- **Location:** `apps/backend/config/settings/service.py:48-55`; `base.py:91` (`REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=False)`); contrast `production.py:254-262` and its gates E095–E101.
- **Evidence:** `service.py` performs one check — `len(SECRET_KEY) < 50 or SECRET_KEY.startswith(_WEAK_KEY_PREFIXES)` — and otherwise inherits `base`. None of E095–E101 (present only in `production.py`) run, and `REQUIRE_FILING_MFA` stays `False` unless the env sets it.
- **Impact:** The Docker/script API entrypoint (which uses `service.py`, per the P16 note) can run with filing-MFA enforcement off and without the production key/pepper/RP-origin/DEBUG gates — the controls the project advertises for "production" are not applied on that path.
- **Fix:** Move E095–E101 into a shared `check_runtime_posture()` that both `production.py` and `service.py` call; default `REQUIRE_FILING_MFA=True` in `service.py`.

### REG-01 · F7 amendment request has no step-up path; `amend_return` has no strict gate
- **Category:** regulatory control · **Confidence:** **Verified at source.**
- **Location:** `apps/backend/apps/gst/services/return_service.py:3710` (`request_f7(org_id, return_id, reason)`), `:3450` (`amend_return`), `:3526`; `apps/backend/apps/gst/views.py:846-870` (`GSTReturnRequestF7View.post`).
- **Evidence:** The service signature carries no actor or session id, so step-up cannot be enforced inside; the view calls it directly without `require_step_up`. `file_return`, `extend_f7`, `pay_return` and `record_allocation` all enforce step-up and the strict factorless refusal; `request_f7` enforces neither.
- **Impact:** A statutory amendment request to IRAS can be created from a single-factor session. The project defers this to the "P237 ruling" (dev/testing keep the grandfather doctrine) — but the gap is structural: even with `REQUIRE_FILING_MFA=True`, `request_f7` has no step-up to enforce.
- **Fix:** Thread `actor`/`sid` into `request_f7` and call `require_step_up(scope="gst_amend")` plus the strict filing gate, mirroring `amend_return`.

### REG-02 · InvoiceNow coverage uses the F5 tax-point clock and has no mandate-cohort model (deferred since 12-28)
- **Category:** regulatory · **Confidence:** Verified at source (mechanism); regulatory interpretation **Needs confirmation** (tax-owner).
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:495-514, 783, 857, 926` (`COALESCE(tax_point_date, issue_date)`); no cohort symbols anywhere in the module.
- **Evidence:** Unchanged across P324–P335; registered in every plan as "tax-owner ruling". Reverse-charge exclusion and the BCRS net-amount fix (P330 B1/B2) are landed; the cohort model is not.
- **Impact:** If IRAS applies the InvoiceNow transmission mandate by invoice-date cohorts rather than by GST tax point, the "required / covered / overdue" figures on the coverage ledger are wrong for deposit- and advance-funded suppliers.
- **Fix:** Obtain the ruling; until then label the coverage figures on the UI as "tax-point basis" so operators do not read them as the statutory cohort view.

### OPS-01 · Restore runbook still tolerates FK/role errors and cuts over non-atomically
- **Category:** reliability / data loss · **Confidence:** Verified at source (delegated read; the original C-03 fix is independently verified).
- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:87` (replay with `|| true`), `:96-97` (role/FK errors tolerated), `:152-158` (constraints re-attached `NOT VALID`); `docs/z_sandbox_pg_complete_database_recovery.py:442-478` (drops both live DBs before two separate renames).
- **Impact:** A restore that "succeeds" can leave a database with missing FKs, unvalidated constraints or a half-completed cutover. This is the residual of the 12-29_4/5 C-03 defect whose five instruction-level traps **were** fixed at P330/P333 (verified: fresh names → verify → drop → rename).
- **Fix:** Fail the restore on any FK/role error; wrap the drop-rename cutover in one transaction; `VALIDATE CONSTRAINT` before declaring success.

---

## 5. 🟡 Medium Findings (11)

| ID | Category | Location | Finding | Confidence |
|---|---|---|---|---|
| **GST-02** | lifecycle integrity | `database_schema.sql:10616-10623` vs `:10645-10661` | The FILED→AMENDED arm of `prevent_filed_return_mutation` excludes `filing_declaration` from the row comparison **without** the `<@` containment test that the AMENDED→AMENDED arm applies — a SQL-level actor can replace the as-filed `boxes`/`computed_snapshot`/`snapshot_sha256` wholesale during the amendment transition (typed box columns stay intact). | Verified |
| **GST-03** | lifecycle integrity | `return_service.py:3038-3057`; `serializers.py:629-662, 544-570` | `snapshot_sha256` hashes only `{boxes, computed_snapshot}`; overrides, reasons, filer, reference and the apportionment/F7 attestations sit **outside** the hash (and inside the same JSONB). The filer transcribes `filing_amounts`, which truncates value boxes to whole dollars while Box 8 (same value) keeps cents — up to S$0.99 disagreement on the form. | Verified |
| **GST-04** | maintainability | `return_service.py` (whole file) | 6,165 lines; `GSTReturnService` has 28 methods + 21 module helpers; **`file_return` spans 1,403 lines** (2047–3450); `override_divergence` (2996–3037) is dead code (an identical refusal at 2697-2727 fires first). The file carries many P-numbered gate-order fixes — the structure is the reason. | Verified |
| **GST-05** | maintainability / drift | `calculation_service.py:311-340`; `apportionment_service.py:73-92, 186-206`; `turnover_monitor_service.py:186-207`; `regime_monitor_service.py:126-188`; `database_schema.sql:2454-3035` | The compute population (five live statuses, posting types, `COALESCE(tax_point_date, document_date)`, base-column fallback, credit-note sign) is hand-copied into **seven Python queries across four services plus the 580-line SQL twin `gst.compute_f5_return`**; box-key lists are four separate tuples; the frontend has two label lists. Any rule change must land in eight places — the registered L-08 "SQL twin drift" is one instance. | Verified |
| **MFA-03** | reliability (operations) | `management/commands/mfa_reseal_devices.py:95-105`; `mfa_unlock_totp_device.py:106-121`; schema `:7359-7368` | Neither command sets `app.current_user_id` or bypasses RLS; `totp_device`'s SELECT policy admits only the owner's rows; the tests pass because they run as superuser. Under `ledgersg_app`, the reseal reports "live devices: 0" and exits 0 — an operator could then unset `MFA_ENCRYPTION_KEY_PREVIOUS` and make every TOTP secret undecryptable until the next boot gate. | Reasoned (depends on the shell's DB role) |
| **MFA-04** | correctness | `webauthn_service.py:512-516, 826-831`; schema `:7574-7576` | Duplicate-credential check looks only at live rows (`revoked_at IS NULL`, as does the partial unique index); re-registering a removed passkey creates a second row with the same `credential_id`; `finish_assertion` then uses `.get()` → `MultipleObjectsReturned` → 500 on every passkey login (a passkey-only user is locked out). `core.claim_webauthn_credential` also selects over both rows. | Verified (code); Reasoned (browser reuses the id) |
| **MFA-05** | security (detection) | `security_notification_service.py:99-148`; `mfa_service.py:819, 887-893`; `webauthn_service.py:537-568` | Disabling a factor, locking a device and burning a recovery code all email the user; **`MFA_ENABLED` and `MFA_PASSKEY_ADDED` do not** — and no `notify_*` exists for adding a factor. The account-takeover event is the one the victim never hears about. | Verified |
| **AUD-01** | audit integrity | `models/audit_event_log.py:160-218`; `mfa_service.py:431, 608, 1117`; `webauthn_service.py:272, 1044, 1067` | `emit()` defaults to fail-open. `MFA_STEP_UP`, `MFA_DEVICE_LOCKED`, `RECOVERY_CODE_USED` and the passkey `LOGIN` row are emitted on that leg; the passkey `LOGIN` row carries no IP/user-agent/path (the password-login row does). The project's own P331 history proves the failure mode: `RECOVERY_CODE_USED` rows were silently refused (42501) and dropped until 2026-12-30. Mitigation exists (`emit_failed` is on the health surface — and is currently exposed publicly, DEP-05). | Verified |
| **PRI-01** | contract / false-green gate | `apps/core/views/auth.py:228, 464, 482`; `_same_site.py:144`; `fiscal.py:109, 150, 200`; `organisations.py:666, 679`; `members.py` (8 sites); `peppol/views.py` (6 sites); `pdpa.py:281`; pin at `tests/security/test_p334_followthrough_p335.py:163-167` | P335's A7 claim — "ONE TYPED ENVELOPE everywhere … `details` ALWAYS present" — is contradicted by ≥24 error responses that omit `details` (e.g. `{"error": {"code": "missing_token", "message": "Refresh token is required"}}` at `auth.py:228`, which my live run also captured). The AST pin only flags dicts whose values are `ast.Attribute`, so constant- and name-valued sites pass it. | Verified (3 sites read directly; 13 same-line literals counted by grep) |
| **DEP-05** | information exposure / observability | live `/health/` | The public health body is the **full** detail (`audit_emit`, `breach_corpus`) and carries **no `build_sha`** — `HEALTH_DETAIL_TOKEN` and `LEDGERSG_BUILD_SHA` are unset, contrary to the documented external posture (P193/P201). Operators therefore cannot tell which commit the public host runs, and internals are disclosed. | Verified live |
| **DEP-06** | cookie security | live `Set-Cookie: refresh_token` | `HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax` — **no `Secure`** on a public HTTPS host (the development settings omit it under `DEBUG`). Access-token lifetime is 3,600 s (dev) rather than the 900 s production value. | Verified live |

---

## 6. 🟢 Low Findings (14)

| ID | Category | Location | Finding | Confidence |
|---|---|---|---|---|
| MFA-06 | reliability / DoS | `webauthn_service.py:328-343, 731`; `views/auth.py:1108-1142`; `ratelimits.py:120-124` | Unauthenticated `passwordless/begin` is keyed by email and consumes the user's live passwordless challenge; anyone knowing a passkey user's email can keep their in-flight ceremony failing (`webauthn_challenge_required`) every 120 s. | Reasoned |
| MFA-07 | regulatory | `mfa_service.py:1174-1196`; `return_service.py:2361-2373` | "Privileged" = any of seven control flags, **not including `can_file_gst`**; a custom filing-only role files single-factor in production unless the org policy lists it. On org-scoped seams the membership query is RLS-limited to the current org, so the "any org" docstring does not hold. | Reasoned |
| MFA-08 | audit attribution / safety | `mfa_unlock_totp_device.py:168-186`; `filing_break_glass_service.py:100-113` | Operator-unlock audit rows set `user_id` to the *target*, so they read as self-unlocks (no `--as-user`); an `assert` guards an f-string SQL interpolation and disappears under `python -O`. | Verified |
| MFA-09 | maintainability | `webauthn_service.py:119-159` vs `mfa_service.py:234-274`; `mfa_service.py:1236-1278, 1376`; `org_policy_service.py:60, 510` | Duplicated audit helpers; `STEP_UP_SCOPES` and `STEP_UP_STAMPED_SCOPES` are identical 13-element sets and the disjunct at line 1376 is always false; `FORECAST_KEY` defined twice; `refusalMessage` copied into three components; stale docstrings (`views/auth.py:889`, `ratelimits.py:173-179`); the step-up window is a reusable 5-minute stamp (by design, undocumented). | Verified |
| GST-06 | reliability | `return_service.py:1828-1879` | `declare_incidental_exempt` reads without `select_for_update` or an atomic block, then saves; a concurrent `file_return` can commit FILED in between → the DB trigger raises → 500 instead of a typed 409 (no wrong number). | Verified |
| GST-07 | reliability | `return_service.py:5124-5135` | `pay_return` wraps the allocation insert in `suppress(IntegrityError)` with **no savepoint** (the `record_allocation` seam got one at P263 for the same problem); a duplicate seam key leaves the transaction aborted → the following `refresh_from_db` raises → 500. | Reasoned |
| GST-08 | lifecycle integrity | `database_schema.sql:10603-10665`; `return_service.py:1732-1751` | `computed_boxes_snapshot` / `review_evidence` have **no DB-level immutability before FILED** (the trigger returns `NEW` for DRAFT/COMPUTED/REVIEWED); the "computed baseline" that overrides are diffed against can be rewritten by the app role during the review window. | Verified |
| GST-09 | correctness / regulatory | `return_service.py:1914-1920, 2796-2799`; `calculation_service.py:413-463` | Overrides are bounded only by an allow-list, precision checks and a ≥10-character reason — no cross-field sanity (Box 6 can be filed at 0 against a non-zero Box 1; Box 14 not matched in Box 1; Box 10 outside Box 7). Journal-only exempt or deemed supplies (e.g. realised FX gains) never reach Box 3 unless overridden by hand each period. myTax rejection behaviour needs confirmation. | Reasoned |
| GST-10 | correctness | `document_service.py:1053-1055`; `payment_service.py:780-788` | GST rate is resolved on `issue_date` at approval and is not re-resolved when a later allocation moves the tax point across the 8 %→9 % boundary (1 Jan 2024). | Reasoned |
| GST-11 | documentation drift | `period_lock.py:24-28`; `return_service.py:3312-3325, 3601-3609, 4911`; `gst-engine.ts:8` | `period_lock.py` says the application layer "NEVER" sets the override GUC while `return_service` sets both (with audit); dead import at 4911; stale "Django ComplianceEngine" reference in the frontend. | Verified |
| OPS-02 | reliability | `scripts/compact_demo_substrate.py:536-539` | The Redis sweep opens Redis **without the URL password** (the compose requires `--requirepass`) — the demo compactor's cache invalidation silently no-ops on the mirror. Un-triaged (12-30_1 M-06). | Verified (delegated) |
| DEP-07 | headers | live API responses | No `Strict-Transport-Security` on API responses (the web host sends it); the API's CSP is `report-only`. | Verified live |
| DEP-08 | operational hygiene | live demo account | The demo user is **Owner of 42 organisations** (15 named `ZZ-INDEPENDENT-AUDIT-*` / `ZZ-AUDIT-P335-*`, the rest unnamed test mints) and holds **37 live sessions**; the demo organisation has **no GST return periods**, so the public demo cannot walk a visitor through the F5 workflow; the dashboard's F5 chart renders with zero data (console warning "width(-1) and height(-1) of chart should be greater than 0" ×2). | Verified live |
| DOC-01 | documentation accuracy | `docker/env_settings_explained.md:15-16`; `apps/core/views/_same_site.py:41`, `_refresh_cookie.py:40-41`; commit `0f6a1843` message | Two documented demo passwords (`demo1234pass` and `DemoPass123456!`) although P324 §1 says no divergent literal exists; docstrings claim the hint cookie is host-only while `SESSION_HINT_COOKIE_DOMAIN` is wired and `Domain=.jesspete.shop` was observed live (my reload check W9 confirms the closure works); the P334 commit message says "no schema-file edit" while the commit adds 17 lines to `database_schema.sql`. | Verified |

---

## 7. ⚪ Informational (7)

| ID | Note |
|---|---|
| INFO-01 | **Not modelled (GST):** S108 late-filing penalty is not estimated (only a `filed_late` flag exists); bad-debt relief and the 12-month unpaid-supplier repayment are manual (Box 11); customer accounting has no box or flag; the "OCR" regime monitor has zero references in `apps/gst`; apportionment and reversal posting failures are swallowed and disclosed only in the declaration. Three items need confirmation against current IRAS guides: the RC S$1M threshold under the post-2020 regime, the IGDS Box 18–21 identities, and whole-dollar truncation vs rounding. |
| INFO-02 | **Break-glass is detective, not preventive:** the sole filer creates the record, uses it immediately, and review happens after use; review and file share one permission (`CanFileGST`). Document as accepted risk or require operator pre-approval where a second identity exists. |
| INFO-03 | **Global tables without RLS (by design):** `core.app_user` (password hashes, sealed TOTP secrets), `core.currency`, `coa.account_type`, `coa.account_sub_type` have RLS disabled — the registered architectural limit ("RLS defends against app query bugs; the app role is trusted"). |
| INFO-04 | **Skill runner false-green:** `skills/code-review-and-audit/scripts/audit_runner.py --mode security-only` skipped its only phase (`security_scan.py` not present) and still reported `overall_status: PASSED, exit_code: 0`. Do not cite it as evidence; the skill's own "Native CLI Fallback Protocol" applies. |
| INFO-05 | **Upgrade-chain maintainability:** 39 `scripts/apply_p*_rung.py` one-off scripts carry rungs to held volumes ("twin-source doctrine"). Correct, but each new rung adds a script and a ledger row; the parity drill (`populated_upgrade_parity.py`) still starts at the v1.2.102 baseline (registered CI follow-up). |
| INFO-06 | **Schema census on a fresh load:** 26 rung-ledger rows (1.2.83 → 1.2.108, all `FRESH-BOOT`), 271 idempotence NOTICEs and zero errors; 13 org FKs remain `ON DELETE CASCADE` by documented classification, 15 are `RESTRICT`. |
| INFO-07 | **Prior reports' two "invalid" rows (12-30_3):** M-02 ("coverage default unbounded — registered") is stale — the default is bounded at 200 (`coverage_service.py:1664, 1810-1812`); M-04 ("split-domain reload bounce") is already closed by `SESSION_HINT_COOKIE_DOMAIN` and was re-confirmed live by me (W9). |

---

## 8. Schema Regression Review — `apps/backend/database_schema.sql` (executed)

### 8.1 The five recent commits (read in full)
| Commit | Date | Rung | Change | Assessment |
|---|---|---|---|---|
| `3b2d5192` (P324) | 12-29 | v1.2.104 → **1.2.105** | `ALTER TABLE gst."return" ADD COLUMN IF NOT EXISTS computed_boxes_snapshot JSONB` + `review_evidence JSONB`; rung-ledger seed row | Additive, idempotent, nullable. ORM parity: `core/models/gst_return.py:168-185` declares both fields. ✅ |
| `02244603` (P325) | 12-29 | → **1.2.106** | DO block moving five statutory-evidence org FKs `CASCADE → RESTRICT` with an "already RESTRICT" no-op probe | The five constraint names match PostgreSQL's auto-generated names for the inline `org_id … REFERENCES core.organisation(id)` declarations (`:6939, 7063, 8474, 9319, 9607`). ORM `PROTECT` mirrors present on all five models. ✅ |
| `c065c89d` (P331) | 12-30 | → **1.2.107** | `audit.append_event` body: `RECOVERY_CODE_USED` joins the `core.app_user` auth-shape whitelist | Single definition in the file (line 6114, `CREATE OR REPLACE`), so a fresh load and the held-volume apply script (`scripts/apply_p331_rung.py`) share one source. ✅ |
| `8d722733` (P332) | 12-30 | → **1.2.108** | (a) populated-database guard at file head (psql `\gset`/`\if`); (b) §15 grant `SELECT, INSERT → SELECT` on `audit.event_log`; (c) end-of-file DO block: `VALIDATE CONSTRAINT chk_igds_evidence` + `REVOKE INSERT ON audit.event_log FROM ledgersg_app` | (b)+(c) are safe: no Python path inserts directly into `audit.event_log` (grep over non-test code: zero `AuditEventLog.objects.create` / raw `INSERT`; `emit()` always calls `audit.append_event`); no `GRANT` follows the final `REVOKE`. (a) see §8.3. ✅ |
| `0f6a1843` (P334) | 12-30 | 1.2.108 (no bump) | Guard fix: force flag must be **defined and truthy** (nested `\if :ledgersg_force_reload` inside `\if :{?ledgersg_force_reload}`) | Correct; no rung needed for held volumes (load-time meta-command only). Commit message inaccuracy noted (DOC-01). ✅ |

### 8.2 Fresh-load rehearsal (PostgreSQL 16.4, documented path `psql -v ON_ERROR_STOP=1 -f`)
**Result: exit 0, 0 ERROR/FATAL lines.** Catalogue against the project's claimed invariants:

| Invariant | Claimed | Observed | |
|---|---|---|---|
| Objects (7 schemas) | 48 | 47 tables + 1 view = **48** | ✅ |
| RLS policies | 158 | **158** | ✅ |
| Header version | 1.2.108 | **1.2.108**; rung ledger max **1.2.108** | ✅ |
| Rung ledger | 1.2.102–1.2.108 seeded | all present, **0 duplicate version rows**, 26 rows | ✅ |
| v1.2.105 columns | 2 nullable JSONB | `computed_boxes_snapshot`, `review_evidence` — `jsonb`, nullable | ✅ |
| v1.2.106 FKs | 5 RESTRICT | all five `ON DELETE RESTRICT`; 13 CASCADE / 15 RESTRICT overall | ✅ |
| v1.2.107 function | whitelist + SECURITY DEFINER | `RECOVERY_CODE_USED` in `pg_get_functiondef`; `prosecdef = t` | ✅ |
| v1.2.108 posture | validated + revoked | `chk_igds_evidence.convalidated = t`; **0** NOT VALID constraints remain; `ledgersg_app` INSERT on `audit.event_log = false`, SELECT `true`, UPDATE/DELETE `false` | ✅ |

### 8.3 Populated-database guard rehearsal (P332/P334) — executed
| Case | Command shape | Result | Sentinel table | 
|---|---|---|---|
| a | bare reload over populated DB | **REFUSED**, exit 3 | survives; `core` tables intact |
| b | `-v ledgersg_force_reload=0` | **REFUSED**, exit 3 | survives |
| c | `-v ledgersg_force_reload=false` | **REFUSED**, exit 3 | survives |
| d | `-v ledgersg_force_reload=notabool` | **aborted**, exit 3 (safe direction) | survives |
| e | **no** `ON_ERROR_STOP`, no flag | **REFUSED**, exit 3 — the file's own `\set ON_ERROR_STOP on` (line 69) is self-enforcing | survives |
| f | `-v ledgersg_force_reload=1` | proceeds, exit 0 (the deliberate destructive reload) | — |
| g | second forced reload | exit 0, idempotent (26 rungs / 158 policies) | — |

### 8.4 Verdict and residual notes
**No regression.** Every recent rung applies cleanly on a fresh database, every claimed post-condition holds in the catalogue, the ORM mirrors the schema for the touched objects, and the destructive-reload guard refuses all unsafe shapes. Residual observations: (1) the guard keys on the presence of *any* table in the seven schema names — an unrelated `audit` schema from another application would trigger a (safe) false refusal; (2) the file emits 271 idempotence NOTICEs on a fresh load — harmless but noisy for operators reading logs; (3) the fresh-boot seed convention is correct for every rung 1.2.102–1.2.108 (the P318 class has not recurred).

---

## 9. MFA Implementation Review — summary

**Reviewed in full:** `mfa_service.py` (1,387), `webauthn_service.py` (1,149), `org_policy_service.py` (661), `filing_break_glass_service.py` (487), `views/auth.py` (1,277), `authentication.py` (207), `common/mfa_crypto.py`, `common/ap_crypto.py`, `models/totp_device.py`, `models/webauthn.py`, `config/ratelimits.py`, both MFA management commands, the four MFA frontend components, `lib/webauthn.ts`; schema ranges 7295–7469, 7555–7774, 7868–7917.

**Findings:** MFA-01 (High), MFA-02 (High), MFA-03/04/05 (Medium), MFA-06/07/08/09 (Low), AUD-01 (Medium, shared with GST), INFO-02.

**What is correct (verified at source):**
- TOTP window ±1 step with constant-time comparison on encoded bytes; replay protection is a conditional `UPDATE … WHERE last_used_counter < matched` checked by rowcount; the device row is locked `select_for_update`; the one-shot skipped-window exception never regresses the pin.
- Lockout ladder via `F()` increments with the ladder chosen inside the lock `UPDATE`; the no-code probe is charged; recovery or success resets the ladder.
- Recovery codes: 128-bit, HMAC-peppered when configured, consumed by conditional rowcount, returned once.
- Enrolment: confirm requires a valid code (then consumed); begin takes a user-row lock; pending rows expire after 10 minutes; an enabled device is never replaced.
- Step-up: bound to session `sid` + scope + 300 s TTL; an unregistered scope raises loudly; `MfaStepUpRequired` is a 403 views do not swallow; disabling TOTP and removing a passkey both need password + step-up.
- Passkey ceremonies verify `expected_rp_id` and `expected_origin`; challenges are sealed, kind-scoped and conditionally consumed with a one-live-challenge unique index; sign-count clone detection; passwordless requires user verification; begin is state-blind with a decoy.
- Refresh re-checks org policy, the revocation cutoff and `token_version` under a row lock; arming/disarming bumps the epoch and cutoff; the access layer requires `tv` and `sid`.
- **Every MFA endpoint is rate-limited** (login 10/min per IP and 30/min per user; step-up 5/min; WebAuthn 10/min per IP and 5/min per user; deactivate/remove 5/min).
- Fernet envelope with a decrypt-only previous key; plaintext at rest refused; production boot gates for key, pepper and RP/origin pair.
- RLS: the four MFA tables use owner-only SELECT policies; the middleware sets the user context on auth routes.
- Break-glass: creation needs `CanFileGST` + a `filing` step-up window; sole-filer census; one live record; required reason; self-review refused; review stamps immutable; lazy, time-limited expiry.

**Live confirmation (demo user, not enrolled):** `GET /auth/mfa/` → `{enabled, pending, recovery_codes_remaining}`; `GET /auth/webauthn/` → `{credentials: []}`; both 200 with a valid token and 401 without. MFA enrolment was **not** exercised live (it would change the shared demo login).

---

## 10. GST Return Implementation Review — summary

**Reviewed in full:** `return_service.py` (6,165 — all nine chunks), `calculation_service.py` (682), `apportionment_service.py` (546), `period_lock.py`, `filing_reminder_service.py`, `turnover_monitor_service.py`, `regime_monitor_service.py`, `tasks.py`, `models/gst_return.py`, `lib/gst-engine.ts`, ADR-P183, ADR-P202; targeted reads of `views.py`, `serializers.py`, the schema's `gst."return"`/trigger/CHECK ranges, and `payment_service.py:770-800`.

**Premise correction (important for the record):** the brief for this review initially described Boxes 9–15 incorrectly. On the current IRAS F5, **Box 13 is Revenue** (the only non-negative box), **Box 14 is the reverse-charge value**, **Box 15 the marketplace value**; Boxes 9–12 are imports under schemes, tourist refund, bad-debt relief and pre-registration claims. The code follows the real form. (This rests on a secondary filing guide, an IRAS e-Tax-guide search snippet and ADR-P183; the IRAS page body itself was not retrievable.)

**Findings:** GST-01 (High), GST-02/03/04/05 (Medium), GST-06/07/08/09/10/11 (Low), INFO-01/02.

**What is correct (verified at source):**
- Box semantics match IRAS: Box 4 = 1+2+3 and Box 8 = 6−7 are recomputed server-side and enforced by DB CHECKs for non-DRAFT rows; Box 13's non-negative rule is gated at filing and by `chk_box13_nonnegative`; a negative Box 8 is a refund.
- Compute population: tax-point basis (`COALESCE(tax_point_date, document_date)`), five live statuses only, VOID/DRAFT excluded, posting types only, credit notes netted by sign, BCRS excluded, SGD base columns; Box 6 = Σ per-line GST (what IRAS asks for); reverse charge maps to Boxes 1/5/6/7/14.
- Partial exemption: whole-percent rate with HALF_UP, Regulation 35 test, regulation 29(3) declaration, de-minimis disclosure, longer-period adjustment proposal.
- Deadlines: monthly = last day of the following month; quarterly = last day of the month after quarter end with the prescribed offset; F7 = request + 14 days; F8 = one calendar month.
- Period lock holds at **three levels** — service guard, a DB trigger on `journal.line` insert/update and `journal.entry` insert/re-date, and filing refused while the period is open; the override needs a ticket and emits an audit row.
- Overlap prevention: service checks at create/compute/file, a DB trigger, unique indexes, and the org-level frequency binding.
- Lifecycle: FILED rows immutable at service and DB level; every mutating seam takes `select_for_update`; overrides need a ≥10-character reason and capture reviewer identity; filer-written figures must match the reviewed figures; the hash baseline is the compute-time snapshot (the P324 fix — verified, the two new columns are populated by the compute and the declaration reads them); the staleness gate blocks filing after book changes.
- Step-up and the strict factorless refusal apply at file, amend, extend, pay and allocation seams (the exception is `request_f7` — REG-01).
- Turnover monitor: completed calendar year, strict `> S$1M`, capital-asset exclusion, 30 January window. F8 gates cover outstanding F5s, the declaration and the retained-asset floor.

**Live confirmation:** `GET …/gst/tax-codes/` → 37 IRAS-classified codes with `f5_supply_box`/`f5_purchase_box`/`f5_tax_box` mappings; `GET …/gst/returns/` → 200 (0 rows); `GET …/gst/returns/deadlines/` → 200; `GET …/gst/turnover-status/` → 200. The browser's **Reports → GST F5** tab renders a clean empty state ("No GST return periods for 2026"). No return was computed, reviewed or filed live.

---

## 11. Prior-Findings Reconciliation — the nine requested reports (+ `2026-12-30_3`)

Method: every finding in every report was re-read; the project's claimed disposition was located in the consuming plan's §0 ledger (P324, P325, P330–P335); and the current tree at `0bbc351f` was checked at source for the fix. A plan saying "closed" was treated as a claim, not proof. **No test was executed** for this section; "RESOLVED-VERIFIED" means the fix is present in the code and its regression test exists and pins the behaviour (assertions read).

### 11.1 Per-report summary
| Report | Findings | RESOLVED-VERIFIED | RESOLVED-PARTIAL | OPEN | DEFERRED-REGISTERED | REFUTED | NOT-VERIFIABLE | Consumed by |
|---|---|---|---|---|---|---|---|---|
| `2026-12-28_3` | 18 | 6 | 3 | 0 | 8 | 0 | 1 | P324 §3 / P330–P335 (blanket) |
| `2026-12-28_4` | 15 | 9 | 1 | 0 | 5 | 0 | 0 | P324 §3 / P330–P335 |
| `2026-12-29_1` | 20 | 6 | 1 | 0 | 9 | 0 | 2 | P330 |
| `2026-12-29_2` | 16 | 4 | 3 | 0 | 7 | 0 | 2 | P330 |
| `2026-12-29_3` | 16 | 7 | 1 | 0 | 6 | 0 | 2 | P330 |
| `2026-12-29_4` | 37 | 20 | 4 | 0 | 13 | 0 | 0 | P330–P335 |
| `2026-12-29_5` | 19 | 6 | 2 | 0 | 7 | 0 | 4 | P330–P335 |
| **Subtotal (the eight consumed reports)** | **141** | **58** | **15** | **0** | **55** | **0** | **11** | |
| `2026-12-30_1` | 22 | 0 | 0 | **2** | 17 | 0 | 1 (+1 info) | **none — un-triaged** |
| `2026-12-30_2` | 24 | 0 | 0 | **1** | 19 | 0 | 4 | **none — un-triaged** |
| **Subtotal (the two un-triaged 12-30 reports)** | **46** | **0** | **0** | **3** | **36** | **0** | **5** | |
| *`2026-12-30_3` (included for completeness)* | *17* | *4* | *0* | *0* | *10* | *2* | *1* | *none — un-triaged* |
| **Total (nine requested reports)** | **187** | **58** | **15** | **3** | **91** | **0** | **16** | |

(Two info rows in the 12-28/29 set were grouped and are not separately classified; totals for those eight reports are 141 classified rows.)

### 11.2 What the numbers mean
- **Every code-level Critical and High defect in the 2026-12-28/29 reports is fixed at source.** I re-verified the load-bearing ones personally: the five RESTRICT FKs (schema `:14130-14183`, loaded and inspected in §8), the `RECOVERY_CODE_USED` vocabulary rung (line 6163, function body inspected in the catalogue), the populated-database guard (`:69-117`, rehearsed in §8.3), `chk_igds_evidence` validated, the INSERT grant revoked, the below-direct Box-7 GL posting (`apportionment_service.py:310-346`), the RC exclusion and BCRS net-amount fix (`coverage_service.py:206-230, 641, 669`), the `Payment` ORM `PROTECT` (`models/payment.py:47-52`), the child-FK parity trio, the restore-runbook five traps, the SameSite/Origin guard (`_same_site.py:33-45`), the F7-extend step-up, the atomic period create, the decimal gate (`decimal-gate.ts:61, 106-112`).
- **91 deferrals, four themes, all recorded decisions:** (1) the dev-mirror posture, its published signing key and the historical credential exposure — "owner-side" in every plan (these are DEP-01/02/03 above; they are live today); (2) the InvoiceNow tax-point clock and mandate cohorts — "tax-owner ruling" (REG-02); (3) `main` branch protection — a GitHub setting not readable from the repo; (4) the parity-drill baseline (v1.2.102) and the `ALTER DEFAULT PRIVILEGES`/recovery-code-regeneration items queued for a v1.2.109 rung. The Pillow advisory deferral is reasonable (no fixed release).
- **Three genuinely open rows, all in the un-triaged 12-30 reports:** `12-30_1 M-01` → PRI-01 (envelope `details`), `12-30_1 M-06` → OPS-02 (Redis sweep password), `12-30_2 H-07` → OPS-01 (restore residual). None has a disposition anywhere in the repo.
- **Project claims contradicted by the code:** (a) P335 A7 "one typed envelope everywhere" — PRI-01; (b) P324 §1 "no divergent demo-password literal" — `env_settings_explained.md:16` carries `DemoPass123456!`; (c) docstrings at `_same_site.py:41` / `_refresh_cookie.py:40-41` say the hint cookie is host-only while the Domain knob is wired and live; (d) 12-30_3 M-02/M-04 are stale (already fixed — INFO-07).
- **Not verifiable here (16 rows):** the "gates not re-run" assurance rows, GitHub branch protection, and the historical credential-revocation state.

---

## 12. Live E2E Validation — public URLs

### 12.1 API scenario suite — 40 of 45 checks passed
Executed three times (paths corrected between runs); final ledger below. Tokens and cookies were never printed; the demo account was used read-only; every session created was logged out (one probe session's refresh lineage was rotated by a manual `curl` without `-c` and could not be logged out — it is inert, since nobody holds its cookie).

| # | Scenario | Result | Note |
|---|---|---|---|
| H1 | `GET /health/` → 200 | ✅ | `status/database/version` present |
| H2 | Public health body minimised (P193 doctrine) | ❌ | full `audit_emit` + `breach_corpus`; no `build_sha` → **DEP-05** |
| A1 | Demo login → 200 | ✅ | envelope `{tokens:{access, access_expires}, user}` |
| A2 | JWT shape | ✅ | `alg=HS256`; claims `user_id, default_org_id, sid, jti, tv, exp, iat`; lifetime **3,600 s** (dev) |
| A3 | Refresh cookie HttpOnly + path-scoped | ✅ | `HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax` |
| A4 | Refresh cookie has `Secure` | ❌ | absent → **DEP-06** |
| A5 | Login rate-limit headers | ❌ (not a finding) | `django-ratelimit` emits no headers on success; login is throttled at source (`views/auth.py:138-139`, 10/min per IP + 30/min per user) |
| B1 | `GET /auth/me/` → 200 | ✅ | |
| B2 | `GET /auth/organisations/` → default org | ✅ | **42 memberships**, 15 `ZZ-*` audit-litter orgs → DEP-08 |
| C1–C4 | documents, summary, contacts, chart of accounts | ✅ | 1 document, 1 contact, 6 accounts |
| C5–C6 | journal entries, bank accounts | ✅ | 2 / 1 |
| C7–C8 | dashboard metrics, alerts | ✅ | GST payable 0.00; receivables 117.00; cash 1,300.00; 1 overdue |
| C9–C10 | trial balance, aged receivables | ✅ | |
| C11–C15 | audit log, members, roles, fiscal periods, settings | ✅ | 5 roles; 1 fiscal period |
| C16 | sessions list | ✅ | **37 live sessions** → DEP-08 |
| C17–C18 | webauthn credentials, MFA status | ✅ | not enrolled |
| C19–C20 | journal trial-balance, payments | ✅ | |
| G1–G4 | tax codes, GST returns, deadlines, turnover status | ✅ | 37 codes; **0 returns / 0 periods** → DEP-08 |
| T1 | Foreign org id → 403 `unauthorized_org_access` | ✅ | tenant isolation holds |
| L1–L2 | refresh rotates access token; `/auth/me/` with it | ✅ | |
| L3 | Wrong password → 401 `invalid_credentials` (one attempt) | ✅ | |
| L4 | Garbage bearer → 401 | ✅ | |
| L5 | Logout → 200 | ✅ | |
| L6 | Refresh after logout refused | ✅ | 400 `missing_token` — note the body has **no `details`** key (PRI-01) |
| CORS-1 | Preflight from `https://attacker-example.org` | ✅ | no `Access-Control-Allow-*` headers |
| CORS-2 | Preflight from the web origin | ✅ | exact origin reflected, credentials allowed |
| S1 | API security headers | ✅ | `nosniff`, `DENY`, `same-origin`; HSTS absent; CSP report-only → DEP-07 |
| D1 | API 404 is a plain response | ❌ | Django technical page, URL table leaked → **DEP-01** |
| D2 | Web served by a production build | ❌ | dev chunks + HMR + `unsafe-eval` → **DEP-02** |

### 12.2 Browser journey (`agent-browser`, Chromium)
| Step | Result |
|---|---|
| W1 Open `/` unauthenticated | client-side redirect to `/login/`; form renders (Email, Password, Sign in, "Use a passkey instead", Forgot password, Create account). A visible **"Open Next.js Dev Tools"** button is rendered. |
| W2 Login as demo | lands on `/dashboard/` "Command Center"; **zero page errors**; two recharts console warnings (`width(-1) and height(-1) of chart should be greater than 0`). Screenshot inspected: layout correct, GST Payable / Receivables / Cash cards populated from live data. |
| W4 Invoices | `/invoices/` renders table (`INV-00001`, Acme Trading Pte Ltd, 2026-01-15 → due 2026-02-15); no errors. |
| W5–W6 Reports → GST F5 tab | tabs Trial Balance / P&L / Balance Sheet / GST F5 / Aged AR-AP; F5 tab shows "No GST return periods for 2026" with a "Create return periods" CTA. No errors. |
| W7 Settings | 19 cards render incl. MFA policy, Sole-filer break-glass, PDPA data-breach log, Period-lock overrides, Two-factor authentication, Security keys & passkeys. No errors. |
| W9 Full page reload on `/invoices/` | stays on `/invoices/` — the `session_hint` Domain closure works live. |
| W10 Logout | returns to `/login/` within ~1.5 s with the form visible; cookies cleared. |
| W8 Mobile 375×812 | **not verified** — the viewport command had no effect in this environment. |

### 12.3 Deployment-posture reading (from `docker/` docs and the compose file)
The project's own records are candid: the mirror "is TEST MIRRORING, not serving" (`docker-compose-z-dev-sandbox.yml:30`), the dev CORS "reflects ANY origin with credentials — fine loopback-only, WRONG publicly" (`:61-63`), and the refresh summary lists "operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data" as follow-ups awaiting decision (`z_sandbox_last_refresh_summary.md:71`). The live checks show the CORS and hint-domain knobs *are* applied (CORS-1/2, W9) but the health-token and build-SHA knobs are *not* (H2), and the host still runs the dev profile. The last *executed* mirror refresh in the record is P284 (2026-12-21, schema v1.2.96); later entries (P286–P335) are briefs for a refresh that had not yet been run — consistent with the missing `build_sha` and with the demo user's `created_at` of 2026-12-30 (the substrate was re-seeded, but no build stamp was set). **I could not determine which commit the live host runs**; the live behaviour matches the P335-era code I reviewed (the `missing_token` envelope, the policy surface), so it is at least recent.

---

## 13. Prioritised Remediation Plan

| # | Action | Findings | Effort | Owner |
|---|---|---|---|---|
| 1 | Rotate the live `Z_SANDBOX_SECRET_KEY`; remove the runner fallback; scrub the literal from docs. Then re-test that old tokens are refused. | DEP-03 | S (hours) | owner |
| 2 | Take the public host out of DEBUG / dev-server mode, or put both hostnames behind Cloudflare Access; set `HEALTH_DETAIL_TOKEN` and `LEDGERSG_BUILD_SHA`; add `Secure` to the refresh cookie. | DEP-01, DEP-02, DEP-05, DEP-06, DEP-07 | M (a day) | owner |
| 3 | Add a `factor_add` step-up scope to passkey registration; refuse passkey login when a confirmed TOTP device exists (or require TOTP too). | MFA-01 | S–M | code |
| 4 | Add an `org_policy` step-up scope + critical audit row to `OrganisationPolicyPutView`. | MFA-02 | S | code |
| 5 | Move the E095–E101 gates into a shared runtime check called by both `production.py` and `service.py`; default `REQUIRE_FILING_MFA=True` in `service.py`. | DEP-04 | S | code |
| 6 | Thread actor/sid into `request_f7` and enforce step-up + the strict filing gate. | REG-01 | S | code |
| 7 | Refuse the tax-point pull-back into a FILED/AMENDED period (typed 409 or auto-F7 acknowledgement); report displaced-supply counts at compute. | GST-01 | M | code |
| 8 | Fix the FILED→AMENDED trigger arm (`<@` containment); widen the declaration hash to the whole declaration; make `computed_boxes_snapshot` immutable before FILED. | GST-02, GST-03, GST-08 | S–M | schema rung v1.2.109 |
| 9 | Harden the restore runbook (fail on FK/role errors, atomic cutover, validate constraints). | OPS-01 | S | docs/ops |
| 10 | Re-aim the P335 envelope pin at constant/name-valued dicts and add `details` to the ≥24 sites; add the Redis password to the compactor sweep. | PRI-01, OPS-02 | S | code |
| 11 | MFA hardening batch: `select_for_update`/atomic in ops commands with an RLS context, unique-index fix for re-registered passkeys, factor-added notifications, `can_file_gst` in the privileged set, operator attribution in unlock audit rows. | MFA-03/04/05/07/08 | M | code |
| 12 | Add `select_for_update`/savepoint at `declare_incidental_exempt` and `pay_return`; `critical=True` (or request context) for the passkey LOGIN row and lock/recovery events. | GST-06, GST-07, AUD-01, MFA-10 | S | code |
| 13 | Triage the three 2026-12-30 reports into a numbered wave (P336) so every row gets a disposition; add them to `docs/AUDIT_INDEX.md`. | §11 | S | process |
| 14 | Structural: split `return_service.py` (period / compute / review+file / amendment+F7 / F8 / settlement) and extract `file_return`'s gates into a named pipeline; consolidate the compute population into one SQL view or function shared by Python and the SQL twin. | GST-04, GST-05, MFA-09 | L | code |
| 15 | Clean the demo: GC the 41 litter organisations and stale sessions; create 2026 return periods so the public demo demonstrates F5; fix the dashboard chart's zero-size warning. | DEP-08 | S | owner |
| 16 | Obtain the tax-owner rulings (InvoiceNow clock and cohorts; RC threshold; IGDS identities; truncation vs rounding) and either implement or label the affected figures. | REG-02, INFO-01 | — | tax-owner |

---

## 14. Verification Ledger

| Claim | How verified | Result |
|---|---|---|
| Schema v1.2.108 loads cleanly | `scripts/schema_load_rehearsal.sh` on PostgreSQL 16.4 (Zonky build) with `psql` 16.2; `psql -v ON_ERROR_STOP=1 -f` | **Verified** — exit 0, 0 errors, 271 NOTICEs |
| Catalogue invariants (48 objects, 158 policies, rungs, FKs, constraint, grants, function body) | catalogue queries after load | **Verified** — all match |
| Populated-DB guard refuses bare / `=0` / `=false` / non-bool / no-ON_ERROR_STOP reloads; `=1` proceeds; idempotent | seven-case rehearsal | **Verified** |
| Five FK names match the DDL; single `append_event` definition; no direct-insert path; no grant after the final revoke | grep / read | **Verified** |
| ORM parity for v1.2.105/106 | read `models/gst_return.py`, five models | **Verified** |
| MFA-01, MFA-02 | read `webauthn_service.py` call sites, `begin_registration`, `finish_assertion` login arm, `OrganisationPolicyPutView`, `STEP_UP_SCOPES` | **Verified** |
| GST-01, GST-04, GST-07 | read `payment_service.py:776-792, 1593-1610`; measured `return_service.py` (6,165 lines; `file_return` 1,403 lines); grep `suppress(IntegrityError)` | **Verified** |
| DEP-04, REG-01 | read `service.py`, `base.py:91`, `production.py` gate ids, `request_f7` signature, `GSTReturnRequestF7View` | **Verified** |
| PRI-01 | read `auth.py:228/464`, `_same_site.py:144`; grep count; read the pin's filter | **Verified** |
| Live API behaviour (40/45) | `scripts/e2e_live.py` ×3 | **Verified** |
| Live browser journey | `agent-browser` + screenshots inspected | **Verified** (mobile: **not verified**) |
| DEP-01, DEP-02, DEP-05, DEP-06, DEP-07, DEP-08 | live HTTP responses / HTML / cookies | **Verified** |
| DEP-03 — published key literals, HS256 | read `run_z_sandbox_tests.sh:73`, hash-compare with the summary literal, decode my own token header | **Verified** (literals, alg) · live key equality **Reasoned** (not tested) |
| MFA-03/04/06/07, GST-07/09/10 | delegated source review; not executed | **Reasoned** |
| GST clean checks, MFA clean checks, prior-finding rows | delegated source review with file:line evidence; High/Critical re-read by me | **Verified at source** (not executed) |
| Project test suites (pytest 5,750 / vitest 1,506 / e2e 92), ruff, mypy, tsc, eslint | not run | **Not verified** — owner commands: `cd apps/backend && make test lint-mechanical lint-mypy`; `cd apps/web && npm run lint && npx tsc --noEmit && npx vitest run`; `make schema-parity` |
| Which commit the live host runs | no `build_sha`; inferred only | **Not verified** |

**Scratch evidence (not delivered):** `scratch/schema_rehearsal_result.txt`, `scratch/e2e/e2e_api_ledger.json`, `scratch/e2e/e2e_api_transcript*.txt`, `scratch/e2e/w2_dashboard.png`, `w5_reports.png`, `w6_gst_f5.png`, `w7_settings.png`; scripts `scripts/schema_load_rehearsal.sh`, `scripts/e2e_live.py`.

---

## Appendix A — Schema rehearsal transcript (abridged, second run)

```
psql (PostgreSQL) 16.2   (server: PostgreSQL 16.4, Zonky embedded build)
== 1. FRESH LOAD ==            fresh load exit code: 0   ERROR/FATAL lines: (none)
== 2. CATALOGUE ==             schemas: audit,banking,coa,core,gst,invoicing,journal
                              tables (7 schemas): 47   views: 1   RLS policies: 158
                              tables w/o RLS (global, by design): app_user, account_sub_type, currency, account_type
== 3. RUNG LEDGER ==           rung rows: 26   max version: 1.2.108   duplicate version rows: 0
                              1.2.108 … 1.2.101 all 'FRESH-BOOT'
== 4. RUNG EFFECTS ==          computed_boxes_snapshot/review_evidence: jsonb nullable
                              5 FKs -> ON DELETE RESTRICT;  13 CASCADE / 15 RESTRICT overall
                              append_event carries RECOVERY_CODE_USED: t;  SECURITY DEFINER: t
                              chk_igds_evidence convalidated: t;  NOT VALID constraints remaining: 0
                              ledgersg_app on audit.event_log: INSERT f  SELECT t  UPDATE f  DELETE f
== 5. GUARD ==                 a bare -> REFUSED exit 3 (sentinel + core tables intact)
                              b =0 -> REFUSED   c =false -> REFUSED   d =notabool -> abort exit 3
                              e no ON_ERROR_STOP -> REFUSED exit 3
                              f =1 -> exit 0 (reload)   g second =1 -> exit 0, 26 rungs / 158 policies
```

## Appendix B — Files read in full by this review (directly or via a bounded delegated read)

Schema: `apps/backend/database_schema.sql` (header + the five diffs; targeted ranges 6090–6170, 6939–6960, 7063–7101, 7295–7469, 7555–7774, 8474–8488, 9319–9333, 9607–9625, 10603–10665, 14130–14200).
MFA: the 14 backend files and 6 frontend files listed in §9.
GST: the 11 backend/frontend files listed in §10.
Audit/emit: `apps/core/models/audit_event_log.py`.
Deployment: `docker/docker-compose-z-dev-sandbox.yml` (full), `docker/z_sandbox_last_refresh_summary.md` (1–120), `docker/run_z_sandbox_tests.sh:70-76`, `docker/readme_cloudflare_tunnel_config.md` (grep), `docs/AUDIT_INDEX.md` (full).
Prior reports: all ten reports (delegated full reads); `docs/REMEDIATION_PLAN_2026-12-30_P330.md … _P335.md` (delegated, targeted).
Skills: `skills/skills-catalog.md` (1–208 + grep), `code-review-and-audit/SKILL.md`, `code-review-checklist/SKILL.md`, `verification-and-review-protocol/SKILL.md`, `audit_runner.py` (grep + one execution).
Project docs: `AGENTS.md` (1–650 via the project's own PAD), `Project_Architecture_Document.md`, `README.md`, `CLAUDE.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` (architecture absorbed; not read line-by-line — the user's priority areas were reviewed at source instead).

*End of report.*
