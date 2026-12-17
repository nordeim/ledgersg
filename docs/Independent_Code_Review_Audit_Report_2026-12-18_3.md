# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Report Reconciliation & Live E2E Validation

| Field | Value |
|---|---|
| **Report Date** | 2026-12-18 (UTC; live checks executed 2026-12-17 21:50 – 22:30 UTC) |
| **Operating Mode** | **Mode C — Independent Audit / Review + Executed Live E2E**. No LedgerSG tracked source, schema, test, or canonical demo record was modified. |
| **Audited Repository / HEAD** | `https://github.com/nordeim/ledgersg.git` @ `a2c15911b3024e76252655ca5b09a6a202ff75f6` (code/schema parity with P242 `52341b49`; `b6a59f9e..HEAD` touches only `docker/*` and `docs/*`) |
| **Live Build Under Test** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API `build_sha`: `b6a59f9e`, `version`: `1.0.0`) |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.81** (12,007 lines; 45 domain objects across 7 schemas) |
| **Prior Audits Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-16_3.md`, `2026-12-17_1.md`, `2026-12-17_2.md`, `2026-12-17_3.md`, `2026-12-17_4.md`, and `2026-12-18_1.md` (plus `Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md` for reference) |
| **Skills Consulted (`skills/skills-catalog.md`)** | `code-review-and-audit` (native-CLI fallback protocol), `security-and-hardening`, `verification-and-review-protocol` (Iron Law), `webapp-testing`, `code-review`, `review` |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory books, or IRAS-mandated InvoiceNow filing on the current public mirror.** **GO as a restricted synthetic demo** behind access controls, with P236–P242 statutory/schema remediations verified substantially sound. |

> **Scope & Confidence Key:** Engineering audit — not legal advice, IRAS tax certification, an accredited Peppol Access Point assessment, or a formal penetration test. Every non-trivial claim is tagged per the evidence standard:
> - **Verified** — directly executed and observed in this session (HTTP/API responses, Playwright Chromium runs, Vitest/TSC/ESLint/npm-audit execution, local HMAC verification on our own token, git diff & static scans).
> - **Reasoned** — logical deduction from traced source code and schema DDL without dynamic execution of that exact branch.
> - **Assumed** — explicit stated premise.
> - **Unverifiable** — environment lacked PostgreSQL 16/17, Docker daemon, or Python 3.12+ (`pyproject.toml` requires `>=3.12`; workspace has Python 3.11.2), so `pytest` (4,292), `ruff`, `mypy`, `rls_smoke`, and fresh `psql` DDL loading could not be run locally.
>
> No issued JWT, refresh token, cookie value, TOTP secret, or private key is reproduced in this document (only the fact of the HMAC match against the repository-published fallback and token metadata).

---

## 1. Executive Summary

### 1.1 Severity Summary

| Severity | Count | Finding IDs | Summary |
|---|---:|---|---|
| **Critical** | 1 | **LSG17-C01** | Live JWTs on the `b6a59f9e` public mirror are **still cryptographically verifiable** against the repository-published `Z_SANDBOX_SECRET_KEY` fallback (`Verified` on our own issued token). |
| **High** | 3 | **LSG17-H01**, **LSG17-H02**, **LSG17-H03** | (H01) Internet-facing tunnel serves `next dev` Turbopack/HMR, Django `DEBUG = True` 404 URLconf, `/admin/login/` 200, plain-HTTP 200, and non-`Secure` cookies; (H02) Shared published Owner credential (`demo@ledgersg.sg`) with MFA disabled; (H03) InvoiceNow integration covers outbound sales only — missing purchase/non-Peppol IRAS C5 reporting and coverage reconciliation while `README.md` claims `"Complete (Phases 1-4)"`. |
| **Medium** | 10 | **LSG17-M01** … **LSG17-M10** | Same-second `access_revoked_before` survival & unlocked refresh-mint cutoff race; settlement ledger cash/GL disconnect & silent idempotency payload mismatch (`Verified live`); break-glass self-review & bare `IntegrityError` catch; missing frontend UI for P239/P240/P241; UEN claim lacks statutory-filing/InvoiceNow gating & `release_expired_uen_claims()` concurrent double-sweep risk; missing DB backstop on `reverses_allocation_id`; dev MFA/AP envelope keys active on public mirror; non-portable hardcoded rung apply scripts & absent migration ledger; Storecove `legal_entity_id` nullable/unvalidated pre-egress; email-verification/admin-unlock edge hygiene. |
| **Low** | 4 | **LSG17-L01** … **LSG17-L04** | Multi-hundred-KB narrative doc volume & `README` status overstatement vs scope; `core.uen_claim` / `filing_break_glass` read-only f-string SQL pattern; minor `apply_p242_rung.py` vs `04-demo-substrate.sh` census query divergence; React `act(...)` / Dialog `DialogTitle` test warnings in Vitest stderr. |
| **Informational** | 4 | **LSG17-I01** … **LSG17-I04** | myTax `FILED` boundary (local declaration); `chk_box18/20` non-IGDS all-zero escape (intentional per IRAS); sandbox verification limits (no local PG17/Docker/Python 3.12); clean synthetic E2E residue disclosure. |
| **Total** | **22** | | Deduplicated by root cause; deployment-mirror posture distinguished from core application defects. |

### 1.2 Key Takeaways

1. **No Schema Regression in `database_schema.sql` (v1.2.76 → v1.2.81):** Inspection of all removed lines across `1eec42d0..HEAD` confirms zero dropped tables, columns, RLS policies, triggers, or audit words. The 46-word `chk_event_log_action` vocabulary is comma-clean (`0` adjacent-literal defects), all 21 RLS-enabled tenant tables have `FORCE ROW LEVEL SECURITY`, and all 10 `SECURITY DEFINER` functions pin `search_path`, revoke `PUBLIC` execute, and grant execute to `ledgersg_app` (**Verified** at source).
2. **P236–P242 Functional & Statutory Remediations Are Real and Live-Proven:** Live API E2E tests against `https://ledgersg-api.jesspete.shop/` verified that **LSG14-M01** (tax-code statutory PATCH silent-ignore + `updated_at` bump), **LSG13-M01** (F8 retained-asset > S$10,000 Box 1/6 routing via P238 auto-include), **P239** settlement allocation state machine (`OUTSTANDING` → `OVERPAID` → `refund_exceeds_credit` → controlled correction → `SETTLED`), **P240** UEN claim `PENDING`/deactivation `RELEASED`, **P241/P242** strict four-eyes + break-glass duplicate refusal (`break_glass_already_active`), **P236** P&L/Balance Sheet tie-out, and **login IP rate limiting** (`60 × 401`, `5 × 429` on 65 concurrent attempts) are all working on the live `b6a59f9e` stack (**Verified**).
3. **Frontend Gates & Real Browser E2E Passed Independently:** On `apps/web` (`a2c15911`), `npm ci`, `tsc --noEmit` (0 errors), `eslint` (0 errors/warnings), `vitest run` (**161 files / 1,316 tests passed**), `npm audit` (0 prod & 0 dev vulnerabilities), and real Playwright Chromium journeys against `https://ledgersg.jesspete.shop/` (login, full-reload persistence with 0 reload 401s, `/invoices/`, `/reports/` incl. GST F5 tab, `/banking/`, `/ledger/`, `/contacts/` XSS escape, `/settings/`, 0 WCAG 2.2 AA `axe-core` violations, 375px zero overflow, mobile drawer open/Escape close, logout) all passed (**Verified**).
4. **Critical Deployment & Compliance Blockers Remain Open:** The live mirror still signs HS256 JWTs with the repository-published runner fallback (`Z_SANDBOX_SECRET_KEY`), runs `next dev` and Django `DEBUG=True`, exposes the shared MFA-less Owner account, lacks InvoiceNow purchase/non-Peppol IRAS C5 reporting while claiming `"Complete"`, and exhibits settlement-idempotency payload mismatch and same-second revocation residuals.

---

## 2. Architecture, Trust Boundaries & Container/Tunnel Topology

### 2.1 System Architecture Summary
- **Backend (`apps/backend`):** Django 6.0.11 / DRF 3.18.3, SimpleJWT 5.5.1 (HS256, `SIGNING_KEY = SECRET_KEY`), Celery 5.6.2 + Redis 6.4.0, WeasyPrint 70.0, `pyotp 2.12.4`, `webauthn 3.0.1`, `cryptography 51.0.1` (Fernet), `django-ratelimit 4.1.0`. Unmanaged ORM models (`managed=False`) mirror `database_schema.sql`.
- **Database (`apps/backend/database_schema.sql` v1.2.81):** SQL-first PostgreSQL 16+/17 schema across 7 domain schemas (`core`, `coa`, `gst`, `journal`, `invoicing`, `banking`, `audit` — 45 domain objects: 44 tables + 1 view; 150 RLS policies across system + domain tables) using `NUMERIC(19,4)` money precision, `SET LOCAL` GUC tenant isolation (`app.current_org_id`, `app.current_user_id`), and `SECURITY DEFINER` audit/sweeper functions. Safe HTTP methods (`GET`/`HEAD`/`OPTIONS`) execute inside `SET TRANSACTION READ ONLY` (`TenantContextMiddleware`, P144).
- **Frontend (`apps/web`):** Next.js 16.4.6 (App Router), React 19.2.3, Tailwind CSS v4 (CSS-first `@theme`), TanStack Query v5, Shadcn/Radix UI. Access tokens reside in module memory; refresh tokens use HttpOnly cookies; `session_hint` (`Domain=jesspete.shop`) triggers pre-flight silent refresh on reload across the split-host Cloudflare Tunnel.

### 2.2 Containerized z-Mirror & Cloudflare Tunnel Setup (`docker/` Review)
Per `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, and `docker/z_sandbox_last_refresh_summary.md`:
- The public URLs (`https://ledgersg.jesspete.shop/` → `:3000`, `https://ledgersg-api.jesspete.shop/` → `:8000`) expose the **4-service `z-dev-sandbox` mirror** (`db` `postgres:17-trixie`, `redis`, `api` running `config.settings.development`, `web` running `next dev` via Turbopack) behind Cloudflare Tunnel (`Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1`).
- Unlike `apps/backend/docker-compose.yml` (the production-oriented backend stack with Celery + Beat), the z-mirror intentionally runs `config.settings.development` (no Celery worker/beat container; eager/console email transport; 60-minute access TTL; 30-day refresh TTL; `ledgersg_app` serving role with `FORCE RLS`).
- Seven runtime hardening knobs were applied at the P242 mirror refresh (`BUILD_SHA=b6a59f9e`, `HEALTH_DETAIL_TOKEN`, `CORS_ALLOWED_ORIGINS=https://ledgersg.jesspete.shop`, `WEBAUTHN_RP_ID`/`ORIGIN`, `TRUSTED_PROXIES=127.0.0.1`, `SESSION_HINT_COOKIE_DOMAIN=jesspete.shop`), while `Z_SANDBOX_SECRET_KEY` and `demo@ledgersg.sg` / `demo1234pass` remain documented in `docker/run_z_sandbox_tests.sh` and `docker/z_sandbox_last_refresh_summary.md`.

---

## 3. Recent Schema Audit (`apps/backend/database_schema.sql` v1.2.76 → v1.2.81)

### 3.1 Commit-by-Commit Diff & Regression Check
Inspected `git log -- apps/backend/database_schema.sql` from `1eec42d0` (v1.2.76, baseline of the 2026-12-17 audits) through `52341b49` / `HEAD` (v1.2.81):

| Commit | Wave / Version | Changes Audited | Regression Assessment |
|---|---|---|---|
| `45bea035` | P236 (`v1.2.77`) | Added `\set ON_ERROR_STOP on`; widened `journal.validate_balance()` to check (1) base balance, (2) `base = round(debit × rate, 4)`, (3) per-non-base-currency transaction balance; added `journal.enforce_period_date_window()` (`trg_journal_entry_period_window`) and `journal.force_posting_txid()` (`trg_journal_entry_txid_force`); aligned end banner. | **Clean — No regression.** Closes LSG11-M02, LSG11-M03, LSG11-L01, LSG11-L05, LSG14-M08. |
| `89d5d440` | P239 (`v1.2.78`) | Added `gst.settlement_allocation` + `gst.enforce_allocation_append_only()` trigger + 3 §17b RLS policies (no DELETE policy/grant) + `trg_audit_settlement_allocation`. Census `42/141 → 43/144`. | **Clean — No regression** (minor backstop gap on `reverses_allocation_id` noted in **LSG17-M06**). |
| `82e1a3c5` | P240 (`v1.2.79`) | Added `core.uen_claim` + `core.release_expired_uen_claims()` (`SECURITY DEFINER`, `SET search_path = pg_catalog, core`, `REVOKE PUBLIC`, `GRANT ledgersg_app`) + one-time deactivated-org sweep + 3 §17b RLS policies + 3 `UEN_CLAIM_*` audit words + `('core','uen_claim')` whitelist. Census `43/144 → 44/147`. | **Clean — No regression** (concurrent sweeper lock nuance noted in **LSG17-M05**). |
| `d1f0da1c` | P241 (`v1.2.80`) | Added `core.filing_break_glass` + `core.expire_stale_filing_break_glass(uuid)` (`SECURITY DEFINER`, org-parameterized, `SET search_path = pg_catalog, core`) + 3 §17b RLS policies + 4 `FILING_BREAK_GLASS_*` audit words + `('core','filing_break_glass')` whitelist. Census `44/147 → 45/150`. | **Clean — No regression.** |
| `52341b49` | P242 (`v1.2.81`) | Added `CREATE UNIQUE INDEX IF NOT EXISTS uq_filing_break_glass_one_active ON core.filing_break_glass (org_id) WHERE status = 'ACTIVE'` placed **after** §P241 table creation (fixing fresh-boot dependency order). Census holds `45/150`. | **Clean — No regression.** |

### 3.2 Automated Static Schema Invariants (Executed on `database_schema.sql`)
- **Removed-lines scan (`git diff -U0 1eec42d0..HEAD`):** Only `chk_event_log_action` block rewrites, `audit.append_event` whitelist block rewrites, `validate_balance` comment update, and banner version bumps (`v1.2.75` → `v1.2.81`). Zero dropped security controls (**Verified**).
- **Adjacent-literal comma scan:** `0` missing commas across all SQL statements (`3` multi-line string literal hits were exclusively inside `COMMENT ON ...` documentation strings) (**Verified**).
- **Final `chk_event_log_action` vocabulary:** `46` distinct action tokens, zero merged tokens (**Verified**).
- **Domain Object & RLS Posture:** `45` unique domain objects (`TABLE`/`VIEW`) across the 7 schemas; `21` RLS-enabled tables all have `FORCE ROW LEVEL SECURITY` (`0` enabled-without-force); `75` `CREATE POLICY` statements (**Verified** at file level; live PG17 DB load `Unverifiable` locally).
- **SECURITY DEFINER Audit:** All `10` `SECURITY DEFINER` functions pin `search_path`, revoke `EXECUTE` from `PUBLIC`, and grant `EXECUTE` to `ledgersg_app` (**Verified** at file level).

---

## 4. MFA & Authentication Implementation Audit

### 4.1 Verified Controls (`apps/core/services/{mfa_service,auth_service,breach_screening_service,webauthn_service}.py`, `authentication.py`, `apps/web/src/app/(auth)/login/page.tsx`)
- **TOTP Core & Anti-Replay:** Uses `pyotp` with `hmac.compare_digest` on UTF-8-encoded bytes (prevents non-ASCII `TypeError` 500s). `_record_success` uses an atomic conditional `UPDATE` (`Q(last_used_counter__isnull=True) | Q(last_used_counter__lt=matched)`) to defeat concurrent TOTP code replay (**Reasoned** from source).
- **Lockout Escalation & Recovery Fallback:** 5-strike device lockout escalates `15m → 60m → 24h`, capped at `lock_count >= 10` (`DEVICE_LOCK_CAP_WINDOW = 100 years`, recovery-only exit) via atomic SQL `Case(...)` expression. 128-bit (`token_hex(16)`) SHA-256 single-use recovery codes consume atomically (`used_at=None`) and remain usable during device lock (**Reasoned** from source).
- **Cold `mfa_locked` UI Mapping (LSG15-M01 Fix):** `apps/web/src/app/(auth)/login/page.tsx:147` now handles `err.code === "mfa_locked"` regardless of `mfaStep`, preventing cold-login MFA lockouts from misreporting as `"Invalid email or password"` (**Verified** at source + covered by Vitest).
- **Session- and Scope-Bound Step-Up:** All 12 scopes in `STEP_UP_SCOPES` equal `STEP_UP_STAMPED_SCOPES`, fail-closed on unregistered scopes, and require matching `mfa_step_up_sid` (`sid` claim from JWT) + `mfa_step_up_scope` within `300s` (**Verified** at source).
- **Breach Screening & Access Cutoff (P242 RB2 / Y18 Fix):** `_alert_user` (`breach_screening_service.py:225-236`) atomically stamps `breach_alerted_at`, `password_reset_required_at`, and `access_revoked_before` before best-effort email/audit emission. Because `login_user` calls `screen_login` before `generate_tokens`, a fresh discovery-login token survives while pre-flag tokens on other devices fail with 401 `access_revoked` (subject to the same-second residual in **LSG17-M01**) (**Verified** at source).

### 4.2 MFA Gaps Remaining
- **Live mirror MFA posture:** `demo@ledgersg.sg` has `mfa: {"enabled": false, "pending": false}` (**Verified** live); `development.py` sets hardcoded `MFA_ENCRYPTION_KEY` / `AP_ENCRYPTION_KEY` literals (**LSG17-M07**) and keeps `REQUIRE_FILING_MFA = False` (grandfather grace allows sole/privileged factorless users inside the 14-day window; `production.py` flips `REQUIRE_FILING_MFA = True`).
- **Same-second access-revocation boundary & unlocked refresh re-read** (**LSG17-M01**).
- **Untested live ceremonies:** TOTP enrollment, replay, lockout escalation, recovery code consumption, and WebAuthn ceremonies were deliberately NOT triggered on `demo@ledgersg.sg` to preserve shared demo availability (`Unverifiable` live).

---

## 5. GST Return & InvoiceNow Regulatory Compliance Audit

Evaluated against current IRAS GST rules (9% standard rate from 2024; F5/F7/F8 Box 1–21 rules; Box 6/7 cents vs whole-dollar presentation; negative values allowed except Box 13; F7 14-day submission window & full-figure replacement; F8 > S$10,000 qualifying retained-asset deemed supply in Boxes 1 & 6; BCRS exclusion; 5-year record keeping; InvoiceNow GST mandatory phased adoption from 1 Nov 2025 voluntary / 1 Apr 2026 new voluntary registrants):

| Regulatory Area | Implementation & Live Evidence | Compliance Verdict |
|---|---|---|
| **Tax Rates & Historical Bands** | 9% (`SR`, `TX`, `BL`, `TX-E`, `RS`, `TX-RE`), 8% (2023), 7% (2007–2022) effective-dated. Statutory PATCH (`rate`, `f5_supply_box`, `is_gst_charged`, `code`) refused `400 statutory_field_immutable` with frozen `updated_at` (**Verified live**). | **Aligned** |
| **Tax Invoice Particulars (> S$1,000)** | Approval of > S$1,000 `SALES_INVOICE` without customer address refused `400`; succeeds after address added (**Verified live**). | **Aligned** |
| **BCRS Deposit Handling** | BCRS deposit routed to liability account `2510 Deposits Received` (refused on revenue accounts `400` in **E16b**) and excluded from F5 Boxes 1–4 and Box 13 (**Verified live** in **E22**). | **Aligned** |
| **F5 Mixed-Supply & CN Netting** | Mixed Q1 invoice (`SR 999.99 + ZR 1000 + ES 250 + OS 10 + BCRS 1`) less `SR 100` CN computed `Box 1=899.99`, `Box 2=1000.00`, `Box 3=250.00`, `Box 6=81.00`, `Box 13=2159.99` (**Verified live**). | **Aligned** |
| **F7 Error Disclosure Lineage** | `F5 → F7 (rev 1) → F7 (rev 2)` produces distinct rows with `source_return_id` and `revision_no` (`Verified live`); 14-day expiry enforced at service & DB tombstone (`EXPIRED` UPDATE/DELETE refused, `Verified` at schema). | **Aligned** (clock boundary `Reasoned`) |
| **F8 Final Return & Retained Assets** | P238 auto-include compute routes qualifying retained assets `> S$10,000` (`10000.01`) into `Box 1 = 10000.0100` and `Box 6 = 900.00` automatically (**Verified live** in **E38**); `file_return` enforces box completeness & outstanding F5s (`Reasoned`). | **Aligned** (for exercised threshold case) |
| **Financial Reporting FX Basis (P236)** | Trial Balance, P&L, Balance Sheet, and `get_account_balance` all aggregate `base_debit`/`base_credit` (`Verified` at source); live tie-out passed (`1417.00 = 117.00 + 0.00 + 1300.00`, `balanced: True`). | **Aligned** (FX document UI creation still limited) |
| **Settlement Ledger (P239)** | Append-only `gst.settlement_allocation` tracks `OUTSTANDING / PARTIAL / SETTLED / OVERPAID / REFUND` + controlled corrections (`Verified live`), **but** lacks cash/GL/payment linkage and allows idempotency payload mismatch (**LSG17-M02**). | **Partial** |
| **Filing Governance & Break-Glass (P241/P242)** | `require_four_eyes_filing` blocks sole-filer self-attestation (`400 reviewer_filer_same`); explicit break-glass allows filing (`200 FILED`) and DB index blocks duplicate ACTIVE rows (`Verified live`), **but** CLI/service review allows self-review (`LSG17-M03`). | **Partial** |
| **InvoiceNow / Peppol Scope** | Outbound `SALES_INVOICE` & `SALES_CREDIT_NOTE` UBL 2.1 XML + Storecove adapter exist, **but** no purchase/received-document IRAS C5 reporting, no non-Peppol covered-transaction submission, no C5 activation tracking, and incomplete local Schematron subset (**LSG17-H03**). | **Incomplete for Mandatory GST InvoiceNow** |

---

## 6. Findings — Ordered by Severity

### 🔴 Critical Findings (1)

#### LSG17-C01 — Live JWTs Are Signed With a Repository-Published Development Key Fallback
- **Location:** `docker/run_z_sandbox_tests.sh:62` (`Z_SANDBOX_SECRET_KEY`), `docker/docker-compose-z-dev-sandbox.yml` (`x-dev-env.SECRET_KEY`), `docker/z_sandbox_last_refresh_summary.md:6`, `apps/backend/config/settings/base.py:344-350` (`SIMPLE_JWT.SIGNING_KEY = SECRET_KEY`).
- **Description:** Compose injects the runner's documented default `SECRET_KEY` into the live `api` container, which SimpleJWT binds as the HS256 signing key.
- **Evidence (**Verified**):** A fresh `HS256` access token issued to this audit by `POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/` matched HMAC-SHA256 recomputed offline against the repository-published fallback literal (`runner_fallback MATCH=True`; `dev_throwaway MATCH=False`).
- **Impact:** Anyone reading the public repository who knows or guesses a target user UUID can forge structurally valid HS256 access tokens for any tenant on the mirror (mitigated only partially by `sid`/membership/step-up checks; `sid` is attacker-chosen in a forged payload).
- **Severity:** **Critical** (blocks any production or non-disposable data use).
- **Recommended Fix:** Gate both public hostnames behind Cloudflare Access immediately; replace `SECRET_KEY` with high-entropy secret-manager material; remove the literal from `docker/` scripts and prose; extend `production.py`'s weak-key boot refusal across all non-local profiles; revoke all sessions/tokens upon rotation.
- **Confidence:** **Verified** (live cryptographic match on our own issued token).

---

### 🟠 High Findings (3)

#### LSG17-H01 — Public Tunnel Exposes Development Tooling, `DEBUG = True` Internals, `/admin/`, Plaintext HTTP, and Non-`Secure` Cookies
- **Location:** Live deployment (`https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/`), `docker/docker-compose-z-dev-sandbox.yml`, `apps/backend/config/settings/development.py`.
- **Description:** The internet-facing mirror runs Next.js `next dev` (Turbopack HMR) and Django `config.settings.development` (`DEBUG = True`, `api_json_404` bypassed, `/admin/` mounted, report-only API CSP, 3,600s access TTL, non-`Secure` cookies).
- **Evidence (**Verified**):**
  - `GET https://ledgersg.jesspete.shop/` returns Turbopack HMR scripts, `next-devtools`, and `/app/.next/dev/...` server stack paths; browser WebSocket `wss://ledgersg.jesspete.shop/_next/webpack-hmr` fails with `502`.
  - `GET https://ledgersg-api.jesspete.shop/api/v1/nonexistent-e2e-check/` returns `404` Django `DEBUG = True` technical HTML (4,265 bytes) exposing URLconf patterns.
  - `GET https://ledgersg-api.jesspete.shop/admin/login/` returns `200` Django admin login page.
  - `GET http://ledgersg-api.jesspete.shop/health/` (plaintext HTTP) returns `200` JSON with no HTTPS redirect and no `Strict-Transport-Security`.
  - `POST /api/v1/auth/login/` sets `session_hint` (and per `_refresh_cookie.py` when `DEBUG=True`, `refresh_token`) without the `Secure` attribute; API CSP header is `content-security-policy-report-only`.
- **Impact:** Internal route/path disclosure, exposed Django admin login surface, plain-HTTP transport acceptance with non-`Secure` cookies, and 4× longer token theft window (60m vs 15m).
- **Severity:** **High**.
- **Recommended Fix:** Place Cloudflare Access in front of the dev mirror; for any real deployment, use Gunicorn + `config.settings.production`, `next build` standalone mode, `DEBUG=False`, `ENABLE_ADMIN=False`, HTTP→HTTPS redirect + HSTS, `Secure` cookies, and enforcing CSP.
- **Confidence:** **Verified**.

#### LSG17-H02 — Published Shared Owner Credential Remains Active With MFA Disabled
- **Location:** `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `scripts/bootstrap_demo_substrate_session40.sh`, live `demo@ledgersg.sg`.
- **Description:** The Owner credential for `Ledger Demo Pte Ltd` (`6061676b-a9ba-4c42-ad35-a68dce928114`) is published in repo docs, recreated automatically on mirror refreshes, and currently has MFA disabled.
- **Evidence (**Verified**):** `POST /api/v1/auth/login/` succeeded (`200`) with the published credential; `GET /api/v1/auth/mfa/` returned `{"enabled": false, "pending": false}`.
- **Impact:** Any internet user can log in as Org Owner, mutate demo accounting/settings/MFA state, or lock out other reviewers; shared credentials break non-repudiation.
- **Severity:** **High**.
- **Recommended Fix:** Gate public access via Cloudflare Access; rotate credentials and disable deterministic Owner seeding on public hosts; issue isolated per-reviewer Viewer or disposable accounts.
- **Confidence:** **Verified**.

#### LSG17-H03 — InvoiceNow Integration Scope Is Incomplete for IRAS-Mandated GST Registrants While Claiming `"Complete"`
- **Location:** `apps/backend/apps/peppol/services/{xml_mapping_service,transmission_service,ap_storecove_adapter}.py`, `README.md:90` (`"InvoiceNow/Peppol transmission ... ✅ Complete (Phases 1-4)"`).
- **Description:** Under current IRAS GST InvoiceNow guidance (phased mandate beginning 1 Nov 2025 voluntary / 1 Apr 2026 new voluntary GST registrants), businesses in scope must transmit **both supply and purchase** invoice data (including non-Peppol invoices/POS/cash-sales equivalents) to IRAS via an accredited Access Point by the earlier of the GST filing date or due date. LedgerSG's `XMLMappingService` maps only outbound `SALES_INVOICE` and `SALES_CREDIT_NOTE` (supplier = `org`, customer = `contact`), has no inbound/purchase IRAS C5 reporting flow, no reconciliation report proving all covered documents were transmitted before F5 filing, and no C5/IRAS activation check (`is_configured` checks local settings only).
- **Evidence (**Verified** at source):** `xml_mapping_service.py` (`_map_supplier(org)`, `_map_customer(contact)`, `INVOICE`/`CREDIT_NOTE` only); `transmission_service.py` (outbound `send-invoicenow` only); `README.md:90` (`✅ Complete (Phases 1-4)`), partially contradicted by `README.md:1824` (`🟡 XML generation + subset validation`).
- **Impact:** GST-registered SMBs subject to IRAS InvoiceNow requirements could wrongly rely on LedgerSG's `"Complete"` claim and fail to submit purchase or non-Peppol supply data to IRAS on time.
- **Severity:** **High** (regulatory compliance gap).
- **Recommended Fix:** Re-scope `README.md` table (`🟡 Outbound Sales Peppol PINT-SG Only — Not Full IRAS C5 Compliance`); implement purchase/non-Peppol C5 submission via Storecove's IRAS C5 APIs, pre-filing C5 coverage reconciliation, and accredited sandbox validation before claiming GST InvoiceNow compliance.
- **Confidence:** **Verified** at source + current IRAS guidance (`Reasoned` for accredited AP runtime behavior).

---

### 🟡 Medium Findings (10)

#### LSG17-M01 — Same-Second `access_revoked_before` Survival & Unlocked Refresh-Mint Race
- **Location:** `apps/backend/apps/core/authentication.py:108-113` (`CORSJWTAuthentication.get_user`), `apps/backend/apps/core/services/auth_service.py:76-112` (`_pre_cutoff`, `_mint_time_cutoff`, `refresh_access_token`).
- **Description:** `access_revoked_before` floors to whole seconds (`cutoff.replace(microsecond=0)`) and uses strict `<` (`minted_at < cutoff_second`) because JWT `iat` has 1-second resolution. Consequently, any access or refresh token minted in the **same wall-clock second** as any of the 7 security-lifecycle events (including P242 breach-flag `_alert_user`, TOTP arm/disarm, password reset/change) survives. Additionally, `_mint_time_cutoff()` performs an unlocked PK read rather than `select_for_update()` on `AppUser`, leaving a narrow race window during concurrent refresh rotation.
- **Evidence (**Verified** at source):** `authentication.py:108-109` (`minted_at < cutoff_second`); `auth_service.py:94-105` explicitly documents the unlocked read and registered linearisation deferral; `test_breach_flag_cutoff_p242.py` sleeps 1.1s before testing cutoff refusal.
- **Impact:** Pre-compromise sessions minted within the event's wall-clock second can survive revocation or rotate into a fresh lineage.
- **Recommended Fix:** Replace timestamp-second comparisons with a monotonic integer `session_version` (or `token_version`) column on `core.app_user` stamped into JWT claims (`tv`) and incremented atomically (`F("token_version") + 1`), checked with `token_tv != user.token_version` (`select_for_update` during refresh).
- **Confidence:** **Verified** at source; concurrent exploit not executed.

#### LSG17-M02 — Settlement Allocation Ledger Lacks Cash/GL Linkage & Silently Accepts Changed Payloads on Idempotency Key Reuse
- **Location:** `apps/backend/apps/gst/services/return_service.py:4203-4207` (`record_allocation`), `apps/backend/database_schema.sql:9633-9650` (`gst.settlement_allocation`).
- **Description:** (1) `gst.settlement_allocation` stores free-text `payment_reference` and `payment_date` with no FK to `banking.payment`, `banking.bank_transaction`, or `journal.entry` — `state = "SETTLED"` means operator declarations sum to Box 8, not that cash cleared the bank or posted to GL `2610 GST Payable`. (2) `record_allocation` looks up `(gst_return_id, idempotency_key)` and returns the existing row immediately without comparing a request payload hash.
- **Evidence (**Verified live** in **E31** + **Verified** at source):** Posting `amount="999.00", payment_reference="GIRO-DIFFERENT"` with the same `idempotency_key` as a prior `"50.00"` allocation returned **`201 Created`** with the old `"50.00"` row (`same_id=True`) instead of a `409 Conflict` idempotency-mismatch refusal.
- **Impact:** Callers reusing an idempotency key with corrected or different payment figures silently receive `201` for stale data; statutory settlement status is unverified against bank/GL reality.
- **Recommended Fix:** Store `request_hash` (SHA-256 of canonical `(allocation_type, amount, payment_date, payment_reference, reverses_allocation_id)`) on `gst.settlement_allocation` and return `409 idempotency_key_conflict` on mismatch; add optional/enforced linkage to `banking.payment` or `journal.entry`.
- **Confidence:** **Verified** live (idempotency mismatch) and at source (cash/GL disconnect).

#### LSG17-M03 — Break-Glass Review Permits Self-Review & `create_break_glass` Uses Bare `IntegrityError` Catch
- **Location:** `apps/backend/apps/core/services/filing_break_glass_service.py:200-215, 328-374`; `apps/backend/apps/core/management/commands/filing_break_glass_admin.py:87-105`.
- **Description:** (1) `review_break_glass()` does not reject `operator.id == record.created_by_id`, and `filing_break_glass_admin --review --as-user <email>` accepts any `AppUser` chosen by the shell caller without enforcing `reviewer != creator` or independent reviewer privilege; repeated `--review` calls also overwrite prior review metadata. (2) `create_break_glass()` catches bare `except IntegrityError` (lines 200-215) and maps every DB integrity error to `break_glass_already_active`, deviating from the repo's P234 SQLSTATE-narrowing doctrine (`23505` + `uq_filing_break_glass_one_active`).
- **Evidence (**Verified** at source):** Traced `filing_break_glass_service.py:200-215` and `328-374`.
- **Impact:** A sole filer with CLI access can self-review their own emergency filing; non-uniqueness DB failures (e.g., FK/check errors) would be misclassified as `break_glass_already_active`.
- **Recommended Fix:** Refuse `operator.id == record.created_by_id` in `review_break_glass()` (unless explicitly waived for single-user deployments), prevent silent overwrite once reviewed, and narrow `create_break_glass` `IntegrityError` handling to SQLSTATE `23505` + constraint `uq_filing_break_glass_one_active`.
- **Confidence:** **Verified** at source.

#### LSG17-M04 — Web UI Missing Surfaces for P239 Settlement Ledger, P240 UEN Claim Status & P241 Break-Glass
- **Location:** `apps/web/src/app/(dashboard)/reports/payment-dialog.tsx`, `apps/web/src/hooks/use-reports.ts:417-438`, `apps/web/src/lib/api-client.ts`.
- **Description:** While the backend exposes full P239 (`allocations/` & `settlement/`), P240 (`uen-claim/`), and P241 (`filing-break-glass/`) APIs, `apps/web/src/` contains zero references to `uen-claim`, `filing-break-glass`, `/settlement/`, or `/allocations/`. The Reports page still opens only the legacy P149 one-shot `/pay/` dialog (`"one payment per return"`).
- **Evidence (**Verified** via codebase grep + live browser check of `/reports/`):** `Record payment` on `/reports/` routes to `payment-dialog.tsx` (`/pay/`).
- **Impact:** Browser users cannot record partial GST payments, IRAS refunds, or settlement corrections, cannot see if their UEN reservation is `PENDING` (14-day expiry countdown) vs `VERIFIED`, and cannot invoke or inspect sole-filer break-glass records in the UI.
- **Recommended Fix:** Wire P239 settlement ledger drawer/dialog in Reports GST F5, P240 UEN claim badge/countdown in Settings Organisation Card, and P241 break-glass dialog when filing under strict four-eyes.
- **Confidence:** **Verified** at source and in live UI.

#### LSG17-M05 — UEN Claim Lifecycle: Unverified `PENDING` UENs Not Gated From Filing/InvoiceNow & Concurrent Sweeper Double-Process Risk
- **Location:** `apps/backend/apps/core/services/uen_claim_service.py`, `apps/backend/database_schema.sql:9444-9468` (`core.release_expired_uen_claims()`).
- **Description:** (1) `PENDING` UEN claims (unverified, 14-day reservation) still populate `core.organisation.uen`, and neither GST return filing (`file_return`) nor Peppol/InvoiceNow mapping (`_validate_peppol_requirements`) checks that the UEN claim is `VERIFIED` or `LEGACY` rather than unverified `PENDING` (or expired pending sweep). (2) `core.release_expired_uen_claims()` iterates `SELECT id, org_id, uen FROM core.uen_claim WHERE status = 'PENDING' AND expires_at < NOW()` without `FOR UPDATE SKIP LOCKED` and updates `WHERE id = v_row.id` without `AND status = 'PENDING'`, allowing two concurrent sweeper calls to double-update the same claim, overwrite `released_at`, emit duplicate audit rows, and inflate `v_released`.
- **Evidence (**Verified** at source):** `database_schema.sql:9454-9465`; `xml_mapping_service.py:209`.
- **Impact:** Unverified/squatted UENs can be used for InvoiceNow/GST artifacts during the 14-day reservation; concurrent sweepers miscount and double-audit expired rows.
- **Recommended Fix:** Add `FOR UPDATE SKIP LOCKED` and `AND status = 'PENDING'` to `release_expired_uen_claims()`; require `VERIFIED` or `LEGACY` UEN status before enabling live InvoiceNow transmission (or warn clearly in statutory workflows).
- **Confidence:** **Verified** at source.

#### LSG17-M06 — `gst.settlement_allocation.reverses_allocation_id` Lacks DB Partial Unique Backstop
- **Location:** `apps/backend/database_schema.sql:9633-9650`.
- **Description:** `reverses_allocation_id` has no `UNIQUE (reverses_allocation_id) WHERE reverses_allocation_id IS NOT NULL` partial unique index. Double-reversal prevention relies on `GSTReturn.select_for_update()` in `record_allocation()` and the `BEFORE INSERT` trigger check (`v_target_status <> 'POSTED'`). If two direct-SQL or service-bypass inserts occur concurrently before the `UPDATE status = 'REVERSED'` executes, both `BEFORE INSERT` triggers can see `POSTED`.
- **Evidence (**Verified** at source):** `database_schema.sql:9643, 9690-9703`.
- **Impact:** Potential duplicate reversal-chain entries under direct SQL concurrency (same "service gate without DB backstop" pattern fixed by P242 RB1 for `filing_break_glass`).
- **Recommended Fix:** Add `CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_reverses ON gst.settlement_allocation (reverses_allocation_id) WHERE reverses_allocation_id IS NOT NULL`.
- **Confidence:** **Verified** at source.

#### LSG17-M07 — Hardcoded Development MFA & Access Point Envelope Keys Active on Public Mirror
- **Location:** `apps/backend/config/settings/development.py:34-37` (`AP_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY`).
- **Description:** The development profile hardcodes base64 throwaway Fernet keys in version control, and the public mirror boots with `config.settings.development`.
- **Evidence (**Verified** at source):** `development.py:34-37` and `docker/docker-compose-z-dev-sandbox.yml` (`DJANGO_SETTINGS_MODULE: config.settings.development`).
- **Impact:** Any TOTP seed or Storecove AP secret stored on the public mirror is decryptable by anyone who reads the repository and obtains a DB row/backup.
- **Recommended Fix:** Inject env-sourced Fernet keys on any networked host; refuse published throwaway keys at boot outside local loopback dev; re-seal/re-enroll if real keys ever touched the DB.
- **Confidence:** **Verified** at source.

#### LSG17-M08 — Schema Rung Apply Scripts Are Non-Portable & No Migration Ledger Exists
- **Location:** `scripts/apply_p236_rung.py` through `scripts/apply_p242_rung.py` (e.g., `scripts/apply_p242_rung.py:27-29, 49`).
- **Description:** All schema upgrade scripts hardcode `PSQL = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"`, `HOST = 127.0.0.1`, `DBS = ("ledgersg_dev", "test_ledgersg_dev")`, and `PGPASSWORD = "ledgersg_secret_to_change"`. There is no `schema_migrations` / `schema_rung_history` table recording which rungs have been applied to an existing production database.
- **Evidence (**Verified** at source):** `scripts/apply_p242_rung.py:27-53`.
- **Impact:** Production operators cannot run the upgrade scripts out of the box without editing code, and no automated ledger proves whether a held volume has applied v1.2.77–v1.2.81 in order.
- **Recommended Fix:** Parameterize `PSQL` (`shutil.which("psql")`), DSN/env vars (`DATABASE_URL` / `PG*`), and introduce an idempotent `core.schema_rung_history(version, applied_at, checksum)` table checked at boot/health.
- **Confidence:** **Verified** at source.

#### LSG17-M09 — Storecove `legal_entity_id` Nullable and Unvalidated Before XML Generation / Adapter Call
- **Location:** `apps/backend/apps/peppol/services/transmission_service.py:118-138, 435-440`, `apps/backend/apps/peppol/services/ap_storecove_adapter.py:55-80`.
- **Description:** `execute_transmission_for_log` checks `settings.is_configured` and then proceeds to generate/validate XML and call `get_adapter_for_org()`, passing `settings.access_point_legal_entity_id` to `StorecoveAdapter` without verifying it is non-null/positive before AP submission (Storecove requires `legalEntityId`).
- **Evidence (**Verified** at source):** `transmission_service.py:119, 437` (`ap_storecove_adapter.py:58` types it `int | str`, while model field is nullable).
- **Impact:** Partial Storecove configuration produces late transmission failures (`FAILED` with `INTERNAL_ERROR` or Storecove 400/422) after XML hashing/validation instead of failing clearly at configuration or pre-dispatch validation.
- **Recommended Fix:** Validate `access_point_legal_entity_id` when `provider == "storecove"` at both settings save (`is_configured` / PATCH) and pre-dispatch in `execute_transmission_for_log`.
- **Confidence:** **Verified** at source.

#### LSG17-M10 — Non-Transactional `verify_email` / `unlock_member_account` Audit & `auth_service` Minor Residuals
- **Location:** `apps/backend/apps/core/services/auth_service.py:1269-1276` (`confirm_email_verification`), `apps/backend/apps/core/services/auth_service.py:1313-1318` (`unlock_member_account`).
- **Description:** (1) `confirm_email_verification` reads `row` without `select_for_update()` and updates `row.used_at` inside `transaction.atomic()` via `row.save()` instead of the atomic conditional `UPDATE ... WHERE used_at__isnull=True` pattern used in `confirm_password_reset` (line 1196). (2) `unlock_member_account` emits `ACCOUNT_UNLOCKED` via best-effort `_emit_account_audit` (`critical=False`), meaning an audit failure silently leaves an admin unlock unlogged.
- **Evidence (**Verified** at source):** `auth_service.py:1241-1276` vs `1196-1203`; `1318` vs `981-996`.
- **Impact:** Concurrent verification clicks could both pass `used_at is not None` before committing; admin unlocks lack fail-closed critical audit guarantees.
- **Recommended Fix:** Mirror `confirm_password_reset`'s conditional `UPDATE` in `confirm_email_verification` and use `critical=True` inside `unlock_member_account`'s atomic block.
- **Confidence:** **Verified** at source.

---

### 🟢 Low Findings (4)

- **LSG17-L01 — Documentation Volume & Scope Overstatement (`README.md:90` vs `:1824`, multi-hundred-KB files):** `README.md` (`~507 KB`), `docs/DEPLOYMENT.md` (`~491 KB`), `CHANGELOG.md` (`~474 KB`), and `API_CLI_Usage_Guide.md` (`~454 KB`) mix multi-thousand-character historical notes into core docs, and `README.md:90` states `"InvoiceNow/Peppol transmission ... ✅ Complete (Phases 1-4)"` despite `README.md:1824` honest scoping. **Fix:** Align `README.md:90` with `1824` and archive historical wave prose out of active handbooks. (**Verified**)
- **LSG17-L02 — F-String Sweeper Invocation in `filing_break_glass_service._expire_stale`:** Line 103 uses `f"SELECT core.expire_stale_filing_break_glass('{org_id!s}')"` rather than `%s` parameters due to P144 read-only savepoint constraints on extended-protocol prepared statements. Value is a strictly typed server-side `uuid.UUID` (no injection path), but fragile if copied by future contributors. **Fix:** Document with an explicit `UUID` assertion or replace with an `INSERT`-free read-time expiry query where possible. (**Verified** at source)
- **LSG17-L03 — Minor Census Query Divergence (`apply_p242_rung.py` vs `run_z_sandbox_tests.sh`):** `apply_p242_rung.py:64` queries `information_schema.tables` (excludes `pg_views`, though `audit.org_event_log` is a view — wait: `information_schema.tables` *includes* `VIEW` rows in PostgreSQL, matching `relkind IN ('r','v')`, so both evaluate to 45), whereas `run_z_sandbox_tests.sh:184` queries `pg_class` directly. **Fix:** Standardize on one shared helper SQL query across scripts. (**Verified** at source)
- **LSG17-L04 — Vitest React `act(...)` & Radix `DialogTitle` Warnings in Passing Unit Suite:** While all 1,316 Vitest tests pass, stderr logs multiple React `not wrapped in act(...)` warnings (`contact-picker.test.tsx`, `auth-provider-completion.test.tsx`) and a missing `DialogTitle`/`aria-describedby` warning (`banking/__tests__/page.test.tsx`). **Fix:** Wrap async state transitions in `waitFor`/`act` and supply accessible `DialogTitle`/`DialogDescription` (or `VisuallyHidden`) in test/component fixtures. (**Verified** in Vitest run)

---

### ⚪ Informational (4)

- **LSG17-I01 — myTax Filing Boundary:** `FILED` in LedgerSG is a local statutory declaration recording an operator-entered `filing_reference`, not automated myTax API transmission. Disclosed in product and docs; must remain prominent. (**Verified**)
- **LSG17-I02 — `chk_box18/20` All-Zero Escape Clause (`By Design`):** `gst."return"` allows all-zero Boxes 18–21 for non-IGDS filers per IRAS F5 guidance (Boxes 18–21 are IGDS-only). (**Verified**)
- **LSG17-I03 — Local Environment Verification Boundary:** Local sandbox lacked Docker daemon, PostgreSQL 16/17 (`psql`), and Python 3.12+ (`pyproject.toml` floor); therefore backend `pytest` (4,292), `ruff`, `mypy`, `pip-audit`, `rls_smoke`, and fresh local SQL `ON_ERROR_STOP` execution remain **Unverifiable** here and must be taken from CI / Docker mirror artifacts or re-run on a PG17 host. (**Verified**)
- **LSG17-I04 — Live Synthetic Residue Disclosure:** All live API E2E write scenarios executed exclusively against two freshly created synthetic scratch organisations (`ZZ-AUDIT-E2E-*-A/A2` and `ZZ-AUDIT-E2E-*-B/B2`), both soft-deactivated (`DELETE` → `204`, UEN `RELEASED`) upon completion. `Ledger Demo Pte Ltd` was **never mutated**; `demo@ledgersg.sg` MFA state remains `enabled: false`; and ~8 refresh sessions + 65 failed logins to non-existent `@example.invalid` addresses were generated. (**Verified**)

---

## 7. Prior-Audit Resolution Matrix (All 6 Requested Reports)

Reconciles `2026-12-16_3.md` (LSG9), `2026-12-17_1.md` (LSG11), `2026-12-17_2.md` (LSG13), `2026-12-17_3.md` (LSG14), `2026-12-17_4.md` (LSG15), and `2026-12-18_1.md` (LSG16) against HEAD `a2c15911` and live build `b6a59f9e`.

| Prior Finding Family | Status Today | Evidence & Delta vs Prior Audits |
|---|---|---|
| **Published JWT signing key** (`LSG9/11/13/14/15/16-C01`) | **OPEN (Re-Verified Live)** | Live `b6a59f9e` token HMAC-SHA256 **matches** `Z_SANDBOX_SECRET_KEY` runner literal (**LSG17-C01**). Upgrades LSG16's `Reasoned` back to `Verified`. |
| **Internet-facing dev serving / DEBUG / HTTP / non-Secure cookies** (`LSG9..16-H01`) | **OPEN (Re-Verified Live)** | Turbopack HMR, `DEBUG=True` 404 HTML, `/admin/login/` 200, plain-HTTP `/health/` 200, non-Secure cookies observed (**LSG17-H01**). |
| **Published shared Owner credential** (`LSG9..16-H02`) | **OPEN (State Reset)** | Prior `mfa_locked` state (`_17_4`) cleared by P242 volume wipe; login `200`, MFA `enabled: false` (**LSG17-H02**). |
| **InvoiceNow GST scope incomplete** (`LSG16-H03`) | **OPEN** | Sales-only mapping; no purchase/non-Peppol C5 reporting; `README:90` still says `"Complete"` (**LSG17-H03**). |
| **DB balance trigger base-only** (`LSG11-M02`, `LSG15-M02`) | **CLOSED AT SOURCE** | P236 `v1.2.77` `validate_balance()` validates all 3 arms (`base` balance, `base = round(tx × rate, 4)`, per-currency balance). Direct SQL probe `Unverifiable` locally. |
| **DB `entry_date` not tied to fiscal period** (`LSG11-M03`, `LSG15-M03`) | **CLOSED AT SOURCE** | P236 `v1.2.77` `enforce_period_date_window()` `BEFORE INSERT OR UPDATE` trigger present. Direct SQL probe `Unverifiable` locally. |
| **Client-writable `posting_txid`** (`LSG11-L01`, `LSG15-L02`) | **CLOSED AT SOURCE** | P236 `v1.2.77` `force_posting_txid()` `BEFORE INSERT` trigger forces `txid_current()`. |
| **P&L / Balance Sheet / `get_account_balance` transaction-currency aggregation** (`LSG11-M01`, `LSG15-M04`) | **CLOSED AT SOURCE + LIVE TIE-OUT** | `reporting/views.py` and `journal_service.py` now sum `base_debit`/`base_credit`; live Balance Sheet & P&L tie out (`E36`). |
| **Tax-code PATCH silent-ignore + `updated_at` bump** (`LSG14-M01`, `LSG15-M10`) | **CLOSED & VERIFIED LIVE** | `E07`: `rate`, `f5_supply_box`, `is_gst_charged`, `code` all return `400 statutory_field_immutable` and `updated_at` stays frozen (`2026-12-18T01:03:23.447485+08:00`). |
| **F8 qualifying retained-asset Box 1/6 completeness** (`LSG13-M01`, `LSG15-M05`) | **CLOSED & VERIFIED LIVE** | `E38`: P238 auto-include compute routed `10000.01` OMV into `Box 1 = 10000.0100` and `Box 6 = 900.00` automatically. |
| **One-shot GST settlement** (`LSG9-M04`, `LSG11-M08`, `LSG13-M02`, `LSG14-M05`, `LSG15-M06`, `LSG16-M02`) | **PARTIAL (Verified Live)** | P239 ledger (`E30–E34`) works for partial/over/refund/correction states, **but** lacks cash/GL linkage, lacks web UI, and silently ignores changed payloads on idempotency key reuse (**LSG17-M02**, **M04**, **M06**). |
| **Global UEN squatting / existence oracle** (`LSG9-M05`, `LSG11-M04`, `LSG13-M04`, `LSG14-M04`, `LSG15-M08`, `LSG16-M03`) | **PARTIAL (Verified Live)** | P240 `PENDING` 14-day claim + deactivation `RELEASED` verified live (`E14`, `E37`), **but** unverified UENs are not gated from filing/Peppol and concurrent sweeper lacks `SKIP LOCKED` (**LSG17-M05**). |
| **Sole-filer self-attestation / MFA grace** (`LSG9-M06`, `LSG11-M05`, `LSG13-M05`, `LSG14-M02`, `LSG15-M09`, `LSG16-M04`) | **PARTIAL (Verified Live)** | `E25–E29`: Strict four-eyes refuses sole filer (`reviewer_filer_same`); break-glass unblocks and blocks duplicates (`break_glass_already_active`), **but** `review_break_glass` lacks self-review prevention (**LSG17-M03**) and dev mirror defaults `REQUIRE_FILING_MFA = False`. |
| **Initial `mfa_locked` UI misreporting** (`LSG15-M01`) | **CLOSED AT SOURCE** | `login/page.tsx:147` handles `mfa_locked` cold; Vitest unit tests pass (`1316/1316`). Live locked-account browser repro not triggered (shared account). |
| **Breach-flag `access_revoked_before` cutoff** (`Y18`, `LSG16-M01`) | **SUBSTANTIVELY CLOSED (Residual Remains)** | P242 stamps `access_revoked_before` in `_alert_user`, **but** same-second `minted_at < cutoff_second` survival and unlocked `_mint_time_cutoff` persist (**LSG17-M01**). |
| **Login IP rate limiting not engaging** (`LSG11-M06`, `LSG13-M06`, `LSG14-M03`, `LSG15-M07`, `LSG16-L02`) | **ENGAGING LIVE (Delta!)** | **Fresh Live Probe (`E39`)**: 65 concurrent bad logins returned **`401: 60, 429: 5`** in 13.92s — rate limit now actively triggers at 60/min on `b6a59f9e`. |
| **Dev MFA/AP envelope keys in source** (`LSG9-M07`, `LSG11-M07`, `LSG14-M06`, `LSG15-M11`, `LSG16-M05`) | **OPEN** | `development.py:34-37` throwaway literals active on public dev mirror (**LSG17-M07**). |
| **Schema banner / `ON_ERROR_STOP` / `SECURITY DEFINER` PUBLIC EXECUTE / F7 lineage** | **CLOSED** | Both banners `v1.2.81`; `\set ON_ERROR_STOP on` present; 0/10 `SECURITY DEFINER` PUBLIC EXECUTE; `E35` verified F5→F7(1)→F7(2) live. |
| **Split-host reload bounce & CORS** | **CLOSED & VERIFIED LIVE** | Browser `B04` reload stayed on `/dashboard/` with `0` 401s; CORS refused `https://attacker.invalid` and allowed `https://ledgersg.jesspete.shop`. |
| **`chk_box18/20` escape clause** (`LSG9-L03`, `LSG11-L06`, `LSG15-L03`) | **BY DESIGN** | Boxes 18–21 apply to IGDS filers only (`LSG17-I02`). |
| **Health build provenance** (`LSG11-I01`, `LSG14-L02`) | **CLOSED** | Public `/health/` now returns truncated 8-char `build_sha: "b6a59f9e"`. |

---

## 8. Executed Verification & Live E2E Matrix

### 8.1 Frontend Static, Unit & Supply-Chain Gates (Executed Locally on `a2c15911`)

| Gate | Command | Result | Confidence |
|---|---|---|---|
| Clean dependency install | `cd apps/web && npm ci --no-audit --no-fund` | Exit 0 | **Verified** |
| TypeScript strict check | `npm run typecheck` (`tsc --noEmit`) | Exit 0 (0 errors) | **Verified** |
| ESLint check | `npm run lint` (`eslint`) | Exit 0 (0 errors/warnings) | **Verified** |
| Vitest unit/component suite | `npx vitest run --silent` | **161 files / 1,316 passed** (304.76s) | **Verified** |
| Dependency vulnerabilities | `npm audit` & `npm audit --omit=dev` | **0 vulnerabilities** (full & prod) | **Verified** |

### 8.2 Live API Real-World E2E Scenarios (`https://ledgersg-api.jesspete.shop/`)

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01–E06** | Health (`HTTPS`/`HTTP`), Demo settings (`igds_verification: none`), UEN (`PENDING`), Break-glass (`NONE`), Invoicing summary (`1417.00`), Dashboard dynamic Dec-2026 GST period, Trial Balance (`2689.00 = 2689.00`, `balanced: True`), Balance Sheet (`1417.00 = 117.00 + 0 + 1300.00`, `balanced: True`) | All 200 OK; exact substrate tie-out (**HTTP `/health/` 200** flags **H01**) | **Pass (func)** / **Fail (H01)** |
| **E07** | Tax-code statutory PATCH matrix (`rate`, `f5_supply_box`, `is_gst_charged`, `code`) on current `SR` | All 4 return `400 statutory_field_immutable`; `updated_at` frozen (`2026-12-18T01:03:23.447485+08:00`) | **Pass (LSG14-M01 closed)** |
| **E08–E12** | Unknown settings key (`400`), negative journal (`400`), unbalanced MANUAL journal (`400`), duplicate UEN (`400`), IDOR membership UUID (`403 unauthorized_org_access`), CORS (`attacker.invalid` refused) | All typed refusals enforced cleanly | **Pass** |
| **E13–E15** | Create scratch Org A (`201`), UEN claim starts `PENDING` (14d window), GST registration (`200`) | All expected | **Pass** |
| **E16–E21** | Contact XSS payload (`201`), BCRS on revenue account refused (`400`), mixed invoice + BCRS on `2510` (`201`), >S$1k address gate (`400`→`200`), linked `SR` credit note (`200`), cross-org doc isolation (`404`) | All statutory & tenant gates enforced | **Pass** |
| **E22–E23** | Q1 F5 compute (`Box 1=899.99`, `Box 2=1000.00`, `Box 3=250.00`, `Box 6=81.00`, `Box 13=2159.99`, BCRS excluded) & `REVIEWED` | Exact IRAS F5 arithmetic | **Pass** |
| **E24–E29** | Break-glass refused when 4-eyes off (`break_glass_not_required`), enable `require_four_eyes_filing`, sole-filer filing refused (`reviewer_filer_same`), create break-glass `ACTIVE` (`201`), duplicate refused (`break_glass_already_active`), file riding break-glass (`200 FILED`) | P241/P242 lifecycle enforced | **Pass** |
| **E30–E34** | Settlement `OUTSTANDING` → `50.00` partial → changed-payload idempotency reuse (**returns `50.00` silently: LSG17-M02**) → `40.00` overpayment (`OVERPAID credit=9.00`) → `10.00` refund refused (`refund_exceeds_credit`) → correction `31.00` (`SETTLED`) | State machine & math sound; idempotency mismatch confirmed | **Pass (calc)** / **Finding M02** |
| **E35, E37** | F5 → F7(rev 1) → F7(rev 2) lineage (`revision_no`, `source_return_id`); Org A `DELETE` (`204`) releases UEN (`RELEASED`, `uen: None`) | Lineage & P240 release verified | **Pass** |
| **E38** | Org B F8 (`gst_dereg_date=2026-11-30`, retained asset `10000.01` claimed) → compute routes into `Box 1=10000.0100`, `Box 6=900.00` (P238) | Exact P238 auto-include verified | **Pass** |
| **E39** | 65 concurrent failed logins to non-existent `@example.invalid` (13.92s, 6 workers) | `401: 60, 429: 5` — rate limit engaged at 60/min | **Pass** |
| **Edge** | JWT HMAC check (own token), `/api/v1/nonexistent/` (`404 DEBUG=True`), `/admin/login/` (`200`), plain HTTP `/health/` (`200`) | Confirms **LSG17-C01** & **LSG17-H01** | **Fail (C01 / H01)** |

### 8.3 Live Browser E2E Scenarios (Playwright Chromium 145 + `@axe-core/playwright` on `https://ledgersg.jesspete.shop/`)

| ID | Journey / Check | Observed Result | Verdict |
|---|---|---|---|
| **B01–B02** | Navigate `/` → redirect `/login/?redirect=%2Fdashboard%2F`; `axe-core` WCAG 2.0/2.1/2.2 AA scan | `0` axe violations on login | **Pass** |
| **B03–B05** | UI login as `demo@ledgersg.sg` → `/dashboard/` (`Ledger Demo Pte Ltd` visible); full `page.reload()`; `axe-core` WCAG 2.2 AA scan on dashboard | Reload stayed on `/dashboard/` with **`0` reload 401s**; `0` axe violations | **Pass** |
| **B06** | Navigate `/invoices/`, `/reports/` (incl. clicking **GST F5** tab showing `FILED 117.00`), `/banking/` (`Demo Operating`), `/ledger/`, `/contacts/` (`ZZ-AUDIT-R16 <script>alert(1)</script>` rendered harmlessly as escaped text), `/settings/` | Real backend data rendered on all pages; `0` axe AA violations; `0` API 5xxs; `0` `pageerror`s | **Pass** |
| **B07–B08** | Mobile viewport `375×812` overflow check + mobile nav drawer open (`a[href="/invoices/"]` visible) & `Escape` close | `scrollWidth === clientWidth === 375`; drawer opened and closed cleanly | **Pass** |
| **B09–B10** | UI Logout → `/login/`; console error triage | Clean logout; console errors limited to expected CF Insights CSP block, dev `_next/webpack-hmr` 502 (**H01**), and initial anonymous `/auth/me/` 401 | **Pass (UX)** / **H01 dev markers** |

---

## 9. Review-Dimension Coverage & Pre-Mortem

### 9.1 Mode C Dimension Matrix
- **Correctness:** Strong across double-entry, F5/F7/F8 boxes, BCRS liability routing, and base-currency reporting; gaps remain in settlement idempotency payload checks (**M02**) and InvoiceNow purchase/C5 coverage (**H03**).
- **Security:** Dominated by public mirror posture (**C01**, **H01**, **H02**, **M07**); application-layer tenant isolation (`404`/`403` IDOR), XSS escaping, CORS allowlist, and rate limiting (`429`) verified strong.
- **Data Integrity:** `v1.2.81` schema backstops (`validate_balance`, `enforce_period_date_window`, `force_posting_txid`, `prevent_filed_return_mutation`, `uq_filing_break_glass_one_active`) are cohesive; add `SKIP LOCKED` in `release_expired_uen_claims` (**M05**) and `reverses_allocation_id` partial unique index (**M06**).
- **Error Handling:** Typed JSON envelopes (`400`/`403`/`404`/`429`) hold across exercised business endpoints; `create_break_glass` bare `IntegrityError` (**M03**) and public Django `DEBUG=True` 404 (**H01**) need tightening.
- **Performance & Scalability:** Sub-second live list/report responses observed on demo dataset; high-volume load (>100k ledger lines) and concurrency stress remain **Unverifiable** here.
- **Testing & Maintainability:** Frontend 1,316 Vitest + TSC + ESLint verified green; backend 4,292 pytest + mypy + ruff + PG17 fresh load **Unverifiable** locally; non-portable rung scripts (**M08**) and UI parity gaps (**M04**) should be prioritized.

### 9.2 Pre-Mortem (Top Realistic Failure Modes)
1. **Token Forgery on Public Mirror (C01):** Anyone extracting `Z_SANDBOX_SECRET_KEY` from GitHub can craft HS256 JWTs for known user UUIDs unless Cloudflare Access gates the tunnel and the key rotates.
2. **Silent Settlement Retry Corruption (M02):** A client retrying `POST /allocations/` with an existing `idempotency_key` and updated `amount` receives `201` with the stale amount, causing subtle reconciliation drift.
3. **InvoiceNow Compliance Misreliance (H03):** An April 2026 GST registrant trusting the `"Complete"` README badge fails to submit purchase and non-Peppol sales invoices to IRAS by the GST filing deadline.
4. **Concurrent UEN Expiry Sweeps (M05):** Two concurrent org-create/transfer requests expiring the same `PENDING` UEN claim execute overlapping `UPDATE`s without `SKIP LOCKED`, inflating audit/sweep counts.
5. **Untracked Production Schema Drift (M08):** Manually patching a live PG17 instance without a `schema_rung_history` table risks missing a rung between `v1.2.76` and `v1.2.81`.

---

## 10. Prioritised Remediation Roadmap

| Priority | Action | Targets | Acceptance Criteria |
|---|---|---|---|
| **P0 (Immediate)** | Gate `ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop` with Cloudflare Access; rotate `SECRET_KEY`, `MFA_ENCRYPTION_KEY`, `AP_ENCRYPTION_KEY`, and `demo@ledgersg.sg` password; revoke all sessions; remove hardcoded `Z_SANDBOX_SECRET_KEY` fallback and enforce boot-time weak-key rejection in all profiles. | **C01, H01, H02, M07** | Public unauthenticated access blocked by Access; offline HMAC against every repo literal fails; old tokens return `401`. |
| **P0 (Production)** | Switch public serving to `config.settings.production` (`DEBUG=False`, `ENABLE_ADMIN=False`, `REQUIRE_FILING_MFA=True`), standalone `next build`, HTTPS redirect + HSTS, `Secure` cookies, enforcing CSP, and real Celery/SMTP workers. | **H01, M07** | HTTP→HTTPS 301/308; 404 returns JSON envelope; `/admin/` 404; cookies carry `Secure`; 0 Turbopack chunks in HTML. |
| **P1 (Regulatory)** | Update `README.md` InvoiceNow claim honestly; implement purchase + non-Peppol IRAS C5 reporting, C5 activation validation, and pre-filing coverage check; enforce Storecove `legal_entity_id` pre-egress validation. | **H03, M09, L01** | Accredited AP sandbox end-to-end test passes for sales, purchases, and non-Peppol documents before filing due date. |
| **P1 (Correctness)** | Add `request_hash` conflict detection (`409`) and cash/GL linkage to `gst.settlement_allocation` + partial unique index on `reverses_allocation_id`; add `FOR UPDATE SKIP LOCKED` to `release_expired_uen_claims()`; forbid self-review in `review_break_glass()` and narrow `IntegrityError` catch. | **M02, M03, M05, M06** | Concurrent & payload-mismatch tests pass; `release_expired_uen_claims()` returns exact 1 on concurrent calls; self-review refuses `400`. |
| **P2 (Security & UX)** | Replace whole-second `access_revoked_before` with monotonic `session_version` (`select_for_update` at refresh); build Web UI for P239 settlement ledger, P240 UEN claim, and P241 break-glass; parameterize rung scripts + add `core.schema_rung_history`. | **M01, M04, M08, M10** | Zero-sleep same-second revocation test passes; UI E2E covers settlement/UEN/break-glass; rung scripts run via env DSN. |
| **P2 (Assurance)** | Run full PG17 Docker matrix (`bash docker/run_z_sandbox_tests.sh`) with Python 3.12+ to independently verify `4292` pytest, `86` Playwright E2E, `17/17` `rls_smoke`, `ruff`, `mypy`, and `pip-audit`. | **I03** | Complete raw execution logs archived with zero unexplained skips. |
