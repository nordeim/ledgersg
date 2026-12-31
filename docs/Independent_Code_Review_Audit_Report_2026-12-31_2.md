# LedgerSG — Comprehensive Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-31 (UTC) |
| **Operating Mode** | **Mode C — Audit / Review only.** Zero source, schema, config, test, deployment, or GitHub files in the audited repository were modified. This Markdown report is the deliverable artifact. |
| **Repository & Audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`edc0d904c544ec7be2afdaf4faddfe07ceeca47c`** (`z_sandbox mirror re-deploy status`, 2026-12-31T19:24:38+08:00); latest code wave **`f358b3d0`** (**P339** / session 683) |
| **Schema Audited** | `apps/backend/database_schema.sql` **v1.2.109** (`14,544` lines, `806,921` bytes, SHA-256 `4705bbbde4a32462c3bbee33ad9b9515b4107d315185478941e4f387d8744dec`; project-reported census `48` domain objects / `158` RLS policies) |
| **Public Targets Tested** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` (and `/api/v1/health/`, `/api/v1/auth/login/`) |
| **Prior Reports Reconciled (8)** | `2026-12-29_1`, `2026-12-29_2`, `2026-12-29_5`, `2026-12-30_1`, `2026-12-30_2`, `2026-12-30_3`, `2026-12-30_4`, `2026-12-31_1` |
| **Skills Applied (`skills/`)** | `code-review-and-audit`, `security-and-hardening`, `verification-and-review-protocol`, `code-review-checklist` (selected from `skills/skills-catalog.md`; treated strictly as review methodology) |
| **Release Verdict** | **NO-GO** for production, real taxpayer/customer data or credentials, statutory books, production GST/InvoiceNow reliance, or uncontained public exposure. **Live Public Sandbox Status:** **DEGRADED / DOWN** at time of audit (`HTTP 500` on all DB-backed API routes due to `db` host resolution failure, leaking `DEBUG=True` tracebacks with unmasked broker/cache credentials). |

> **Confidence & Security Hygiene Doctrine:**
> - **Verified** — directly executed and observed against the public URLs or local source/AST/regex tools on the cloned HEAD `edc0d904`.
> - **Reasoned** — logical consequence directly inferred from inspected source/DDL without executing that runtime branch locally.
> - **Project-Reported** — metrics recorded in `scripts/status_manifest.json`, `CHANGELOG.md`, or `docs/z-dev-sandbox_containers_start_log_19.md` (`6,039` pytest / `1,554` vitest / `94` e2e), not re-executed locally due to sandbox constraints.
> - **Unverifiable** — sandbox environment constraints (Python `3.11.2` vs `>=3.12`, `psql` client only with no PG17 server, no Docker daemon, no Chromium/Playwright binary, and live API DB outage) prevented execution; exact missing runtime and verification commands are stated.
> - *No secret literal, password, Redis/broker password, JWT, refresh cookie, TOTP seed, recovery code, or PAT is reproduced in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Headline |
|---|---:|---|---|
| **Critical** | **3** | **C-01**, **C-02**, **C-03** | **C-01:** Live public API is currently failing (`HTTP 500 OperationalError: failed to resolve host 'db'`) and `DEBUG=True` exposes unmasked `REDIS_URL`, `CELERY_BROKER_URL`, and `CELERY_RESULT_BACKEND` credentials in public HTML tracebacks. **C-02:** `health_check` lacks `@non_atomic_requests`, so `ATOMIC_REQUESTS=True` crashes `/health/` with `500` before `health_check`'s `try/except` 503 handler can ever run. **C-03:** Public JWT signing key custody (`runner_default` fallback in `docker/run_z_sandbox_tests.sh:93` + `development.py` split-binding) and unclosed historical PAT/session credential incident remain open. |
| **High** | **6** | **H-01** … **H-06** | **H-01:** Public deployment exposes `DEBUG=True` URLconf/admin/tracebacks and `next dev` (HMR, `next-devtools`, `'unsafe-eval'` CSP), non-`Secure` cookies, plain-HTTP 500 without HSTS, and `rpId="localhost"`. **H-02:** `config/settings/service.py` omits `production.py`'s `_KNOWN_DEFAULT_KEYS` denylist, `.strip()`, `"change-me"` check, and proxy trust gate (`RATELIMIT_IP_META_KEY` without `TRUSTED_PROXIES`). **H-03:** Current IRAS F5/F7/F8 box layout (Box 11 Revenue, Box 12 RC, Boxes 13a/13b/14 LVG, Boxes 15a–15d IGDS) and **2027 SCTP reviewer declaration** (effective for periods beginning 1 Jan 2027) are absent. **H-04:** InvoiceNow coverage lacks effective-dated 2025–2031 mandate cohorts and exempted-entity gating. **H-05:** InvoiceNow coverage period membership still uses the F5 `COALESCE(tax_point_date, issue_date)` clock instead of direction-aware issuance/posting dates. **H-06:** Filed GST returns are not reconciled automatically against GL `1600`/`2600`, apportionment posting errors swallow to `skip_reason="posting_error"` on a `FILED` return, and `/pay/` & `/allocations/` create no GL settlement journal. |
| **Medium** | **7** | **M-01** … **M-07** | **M-01:** `mfa_service.regenerate_recovery_codes()` (and `confirm_enrollment()`) call `select_for_update()` outside an explicit `transaction.atomic()`, relying on `ATOMIC_REQUESTS=True`. **M-02:** `coverage_service.SCHEMA_BUILD_VERSION` is stale at `"1.2.97"` (schema is `v1.2.109`), pre-P330 persisted rows remain stale until rebuilt, and `coverage_position()` runs an unbounded full-period `values()` scan for totals. **M-03:** `gst.compute_f5_return` SQL twin carries registered due-date and RC posting-type drift (queued for v1.2.110). **M-04:** Part-payment sales deposits pull 100% of document `tax_point_date` backward (though unacknowledged crossing into a `FILED`/`AMENDED` period is now blocked with `409`). **M-05:** Child ORM models (`InvoiceLine`, `JournalLine`, `JournalEntry`, `ConsentRecord`, `ReminderDelivery`) retain `on_delete=models.CASCADE` on non-`org` FKs (`account`, `tax_code`, `fiscal_year`, `fiscal_period`, `posted_by`, `contact`, `return_obj`). **M-06:** `main` branch protection & signed-commit governance remain open/unverified (`M-05` in prior rounds; GitHub API rate-limited here). **M-07:** Bounded `populated_upgrade_parity.py` baseline starts at `v1.2.102` rather than full historical `v1.2.89` replay, and local PG17/pytest/Playwright suites could not be independently executed here. |
| **Low** | **6** | **L-01** … **L-06** | **L-01:** Web CSP omits `static.cloudflareinsights.com` (Cloudflare beacon conflict). **L-02:** `database_schema.sql` §15 `ALTER DEFAULT PRIVILEGES IN SCHEMA audit` still grants `INSERT` before the EOF v1.2.109 `REVOKE INSERT` overrides it; `gst.prevent_filed_return_mutation()` JSONB `<@` containment blocks `NULL -> dict` `filing_declaration` initialization on legacy rows and allows adding keys inside existing `amendments[]` elements; `core.claim_webauthn_credential` fallback lacks `ORDER BY revoked_at DESC NULLS LAST`. **L-03:** Re-auth lock is session-lineage-scoped (`sid`), but per-user step-up (`mfa_step_up_at`) still spans orgs and `RECOVERY_CODE_USED` is overloaded for regeneration (awaiting v1.2.110 vocabulary rung). **L-04:** Fail-open audit leg remains on `MFA_STEP_UP`, `MFA_DEVICE_LOCKED`, and recovery-code consumption (`emit_failed` gauge). **L-05:** `_cors_allows()` in `_same_site.py:79` compares `url.netloc` without `.lower()`. **L-06:** Upstream `pillow==13.0.0` (indirect via `weasyprint`) watch and shared demo-account tenant/session residue. |
| **Informational / Assurance** | **3** | **I-01** … **I-03** | **I-01:** Local `FILED`, `filing_reference`, AP `DELIVERED`, and `is_configured` remain local workflow states, not myTax/C5 accreditation. **I-02:** Full backend (`6,039`), Playwright (`94`), and PG17 fresh/upgrade drills are `Project-Reported` only in this environment. **I-03:** Authenticated live E2E flows could not run because the public `z_sandbox` DB host is down at audit time. |

### 1.2 What Changed in Waves P336–P339 (Since `2026-12-31_1`)

Between `0bbc351f` (P335, audited in `2026-12-31_1`) and `edc0d904` (P339 + container refresh log 19), the engineering team closed **nearly every code-level defect** raised in the 2026-12-30 and 2026-12-31_1 reports:
- **MFA & Auth Closures (`Verified` at source):** Passkey login now enforces TOTP precedence (`401 mfa_required`); adding TOTP or a passkey to an existing factor-holding account requires `factor_add` step-up; `OrganisationPolicyPutView` requires `org_policy` step-up; credential-less logout revokes the caller's own `sid` lineage (and cross-lineage refresh logout fences both lineages); re-auth failures moved to a `sid`-keyed cache lane; re-registered passkeys revive their row and reset their lock ladder; `MFA_ENABLED` and `MFA_PASSKEY_ADDED` outbox notices and recovery-code regeneration UI (`POST /api/v1/auth/mfa/regenerate-recovery-codes/`) landed; `mfa_reseal_devices` and `mfa_unlock_totp_device` now execute under `common.tenant_context.user_context()` so they work under `ledgersg_app` with FORCE RLS (`--as-user` operator attribution included).
- **GST & Envelope & Ops Closures (`Verified` at source):** `request_f7` and `amend_return` both enforce strict `REQUIRE_FILING_MFA` + step-up (with web `f7-request-step-up-prompt`); `declare_incidental_exempt` runs under `transaction.atomic()`; `pay_return` duplicate `IntegrityError` handling moved outside its savepoint (`try: with transaction.atomic(): ... except IntegrityError:`) and `_ledger_figures` checks `status="POSTED"` on `pay-seam:` rows; dashboard GST due-day alert covers `days_remaining == 0`; typed 3-key `{"error": {"code", "message", "details"}}` envelope enforced across all views/middleware/handlers (`_PENDING_MODULES` empty); `atomic_error_lint_p159.py` now walks assigned writes; `compact_demo_substrate.py` uses `Redis.from_url`; `z_sandbox_pg_complete_database_recovery.py` quarantines (renames) live DBs before cutover, drops only after health check, and aborts fail-closed on orphaned `*_quarantine_*` DBs; `apps/web` `npm audit` dev-chain advisories (`js-yaml`/`minimatch`) closed; `tests/_pg_seams.py` derives owner credentials from `settings.DATABASES`.

---

## 2. Architecture & Environment Context

LedgerSG separates concerns across:
1. **Web (`apps/web/`):** Next.js 16 (`^16.4.6`) + React 19 (`19.2.3`) + Tailwind CSS v4 + Radix UI + TanStack Query + React Hook Form + Zod (`^4.6.7`). Access tokens are kept in client memory; rotating refresh tokens use an `HttpOnly` `SameSite=Lax` cookie scoped to `/api/v1/auth/`, paired with a JS-readable `session_hint=1` cookie.
2. **Backend (`apps/backend/`):** Django `6.0.11` + DRF `3.18.3` + SimpleJWT `5.5.1` (HS256) + `pyotp==2.12.4` + `webauthn==3.0.1` + `cryptography==51.0.1` (Fernet envelopes for AP/MFA secrets) + Celery/Redis + WeasyPrint/lxml.
3. **Database (`apps/backend/database_schema.sql`):** SQL-first PostgreSQL 16+ schema (**no Django domain migrations**; 7 domain schemas: `core`, `coa`, `gst`, `journal`, `invoicing`, `banking`, `audit`; `NUMERIC(19,4)` money; transaction-local RLS GUCs `app.current_org_id` / `app.current_user_id` set via `TenantContextMiddleware` under `ATOMIC_REQUESTS=True`; `SECURITY DEFINER` audit/auth helpers; immutability triggers).
4. **Live Mirror Topology (`docker/`):** `docker-compose-z-dev-sandbox.yml` runs 4 containers (`z_sandbox_db` PG 17-trixie, `z_sandbox_redis` Redis 7, `z_sandbox_api` Django `config.settings.development`, `z_sandbox_web` `next dev`) behind Cloudflare Tunnel (`https://ledgersg.jesspete.shop` and `https://ledgersg-api.jesspete.shop`, `Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop`).

---

## 3. Detailed Findings (Ordered by Severity)

### 3.1 Critical Findings

#### C-01 — Live Public API Outage Leaks Unmasked `REDIS_URL`, `CELERY_BROKER_URL`, and `CELERY_RESULT_BACKEND` Credentials via `DEBUG=True`
- **Location:** `apps/backend/config/settings/development.py:24` (`DEBUG = True`); live runtime at `https://ledgersg-api.jesspete.shop/{health/,api/v1/health/,api/v1/auth/login/,admin/login/}` and `https://ledgersg.jesspete.shop/api/v1/health/`.
- **Description:** At the time of live testing (`2026-12-31 14:38–14:43 UTC`), the live API backend could not resolve Docker service host `'db'` (`OperationalError: failed to resolve host 'db': [Errno -2] Name or service not known`). Because `DEBUG=True` is active on the public API, Django's `ExceptionReporter` renders a ~180 KB HTML traceback page on every failing endpoint. While Django's `SafeExceptionReporterFilter` masks settings containing `KEY`, `PASS`, `SECRET`, or `TOKEN`, it does **not** mask `REDIS_URL`, `CELERY_BROKER_URL`, or `CELERY_RESULT_BACKEND`.
- **Evidence:** Directly observed HTTP `500` responses (`len=180830` on `/health/`, `len=176789` on `https://ledgersg.jesspete.shop/api/v1/health/`) containing `<title>OperationalError at /health/</title>`, Python `3.13.5`, Django `6.0.11`, `/opt/venv` paths, and unmasked `REDIS_URL`, `CELERY_BROKER_URL`, and `CELERY_RESULT_BACKEND` rows starting with `redis://:` (carrying the live Redis authentication credential). **Verified live.**
- **Impact:** Any unauthenticated internet client can read the live Redis/Celery password, internal path layout, and full Django settings structure whenever the DB container is unreachable or any unhandled 500 occurs.
- **Recommended Fix:** Never expose `DEBUG=True` to the public internet; gate the mirror behind Cloudflare Access or serve `config.settings.production` (`DEBUG=False`), and set a custom `DEFAULT_EXCEPTION_REPORTER_FILTER` subclass in `config/settings/base.py` that also masks `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`, and `TEST_REDIS_URL`.
- **Confidence:** **Verified** (live HTTP 500 observation).

#### C-02 — `health_check` Fails with `500` Before Its `503` Handler Can Run (`ATOMIC_REQUESTS=True` Without `@non_atomic_requests`)
- **Location:** `apps/backend/config/urls.py:88-186`; `apps/backend/config/settings/base.py:271` (`"ATOMIC_REQUESTS": True`).
- **Description:** `health_check()` implements an explicit `try: with connection.cursor() ... except Exception: return JsonResponse(unhealthy_body, status=503)` intended to return `503` with `audit_emit` and `breach_corpus` telemetry during a DB outage (P134/P193). However, `health_check` is **not** decorated with `@non_atomic_requests`. Because `ATOMIC_REQUESTS = True`, Django's request handler calls `make_view_atomic` -> `transaction.atomic()` -> `connection.ensure_connection()` -> `self.connect()` **before entering `health_check()`**.
- **Evidence:** Live `OperationalError` traceback on `/health/` and `/api/v1/health/` shows the exception raised inside `django/db/backends/base/base.py:279 (ensure_connection)` while entering `config.urls.health_check`, bypassing `urls.py:149-185` completely. **Verified live & at source.**
- **Impact:** During an actual PostgreSQL outage, the health endpoint's graceful `503` JSON contract and `audit_emit` outage telemetry are completely unreachable; uptime pollers and load balancers receive an unhandled `500` HTML page instead of structured `503` diagnostics.
- **Recommended Fix:** Decorate `health_check` with `@non_atomic_requests` (from `django.db.transaction`) placed above/around the view function (note: for DRF `@api_view`, wrap the underlying view or use `@non_atomic_requests` cleanly and add a regression test simulating `OperationalError` in `ensure_connection()` under `ATOMIC_REQUESTS=True`).
- **Confidence:** **Verified** (live traceback + source inspection).

#### C-03 — Published JWT Signing Key Custody & Unclosed Historical Credential Incident
- **Location:** `docker/run_z_sandbox_tests.sh:93` (`Z_SANDBOX_SECRET_KEY` fallback); `apps/backend/config/settings/development.py` + `base.py:418` (`SIMPLE_JWT["SIGNING_KEY"]` bound before `development.py` rebinds `SECRET_KEY`); historical commit `4862665f`.
- **Description:** `docker/run_z_sandbox_tests.sh:93` still exports the published 63-character `Z_SANDBOX_SECRET_KEY` fallback (`ledgersg-z-dev-sandbox-...`), and `docs/z-dev-sandbox_containers_start_log_19.md` shows the live mirror was built with that exact key. Prior audits (`2026-12-29_1..5`, `2026-12-30_1..4`) cryptographically confirmed live HS256 JWTs verified against this published fallback. Additionally, no public evidence verifies revocation/purge of the historical Docker Hub PAT (`4862665f`) or affected session lineages.
- **Evidence:** `run_z_sandbox_tests.sh:93` and `z-dev-sandbox_containers_start_log_19.md` Step 3 inspected at HEAD `edc0d904` (**Verified** at source). Live token verification could not be re-run today because `/api/v1/auth/login/` returned `HTTP 500` (**Reasoned** continuity from log 19).
- **Impact:** Anyone knowing the repository-published fallback key can forge HS256 Owner tokens for any organisation on the public mirror, bypassing password, TOTP, WebAuthn, lockout, and step-up controls.
- **Recommended Fix:** Place public mirror behind Cloudflare Access (or take offline), rotate all JWT/Django/AP/MFA/recovery/Redis keys and demo passwords outside git, revoke historical PATs and inspect image provenance, and purge all active sessions.
- **Confidence:** **Verified** (source/log 19) / **Reasoned** (live key equivalence, blocked by DB outage).

---

### 3.2 High Findings

#### H-01 — Public Mirror Exposes Development Infrastructure (`next dev`, DEBUG URLconf, Admin, Non-`Secure` Cookies, `rpId="localhost"`)
- **Location:** Live `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/`; `docker/docker-compose-z-dev-sandbox.yml`; `config/settings/development.py`.
- **Description:** Both public hostnames serve an intentional development mirror directly to the internet.
- **Evidence (Verified live at HEAD runtime):**
  - `GET https://ledgersg.jesspete.shop/login/` (and `/`, `/register/`, `/dashboard/`, `/settings/`, `/reports/`, `/invoices/`) serves `next dev` HTML containing `hmr-client`, `next-devtools`, `x-powered-by: Next.js`, and CSP `script-src 'self' 'unsafe-eval' 'unsafe-inline'`.
  - `GET https://ledgersg-api.jesspete.shop/nonexistent-probe/` returns Django's technical 404 (`Page not found at /nonexistent-probe/`), disclosing the `config.urls` URLconf including `__debug__/` and `admin/`.
  - `http://ledgersg-api.jesspete.shop/health/` answers `500` over plain HTTP with no HTTPS redirect and no `Strict-Transport-Security` header.
  - `docker/z-dev-sandbox_containers_start_log_19.md` shows `Z_SANDBOX_WEBAUTHN_RP_ID` / `ORIGIN` unset in Step 3 (falling back to `localhost` / `http://localhost:3000`, breaking passkeys on `ledgersg.jesspete.shop`), and `development.py` sets `SESSION_COOKIE_SECURE = False` / non-`Secure` refresh cookies.
- **Impact:** Defeats browser-origin passkey security, exposes internal route topology and dev tooling, and leaves cookies/CSP weakened on a public domain.
- **Recommended Fix:** Gate `*.jesspete.shop` behind Cloudflare Access for authorized testers only, or deploy actual production artifacts (`config.settings.production` + `next build && next start` standalone) with public `WEBAUTHN_RP_ID`/`ORIGIN`, `Secure` cookies, HSTS, and enforcing CSP without `'unsafe-eval'`.
- **Confidence:** **Verified** (live HTTP probes) + **Verified** (compose/log 19).

#### H-02 — `config/settings/service.py` Still Omits `production.py`'s Key-Custody Denylist and Proxy-Trust Gate
- **Location:** `apps/backend/config/settings/service.py:60-68` vs `apps/backend/config/settings/production.py:96-135`.
- **Description:** P336/D4 extracted the eight `@checks.register("database")` boot checks (`E095`–`E101`) into `boot_gates.py` and imported them into `service.py` alongside `REQUIRE_FILING_MFA = True` — closing the major `POSTURE-01` gap. However, `service.py` still implements its older minimal `SECRET_KEY` check (`len(SECRET_KEY) < 50 or SECRET_KEY.startswith(_WEAK_KEY_PREFIXES)`) and omits:
  1. `_KNOWN_DEFAULT_KEYS` (which blocks the 63-char `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` and the `dev`/`test` throwaways),
  2. `.strip()` whitespace normalization and `"change-me"` / `"change_me"` substring checks,
  3. `if RATELIMIT_IP_META_KEY and not TRUSTED_PROXIES: raise ImproperlyConfigured(...)`.
- **Evidence:** Direct comparison of `service.py:60-68` against `production.py:96-135` at HEAD `edc0d904`. **Verified at source.**
- **Impact:** A Docker/service deployment (`apps/backend/docker-compose.yml` uses `config.settings.service`) booted with the repository's 63-char `z_sandbox` key or padded `django-insecure` key, or configured for proxy XFF rate-limiting without `TRUSTED_PROXIES`, passes `manage.py check` and serves traffic silently.
- **Recommended Fix:** Move the `SECRET_KEY` custody gate and `TRUSTED_PROXIES` gate into `boot_gates.py` (or a shared helper called by both `production.py` and `service.py`).
- **Confidence:** **Verified** (at source).

#### H-03 — Current IRAS F5/F7/F8 Form-Version Mismatch & Missing 2027 SCTP Reviewer Declaration
- **Location:** `apps/backend/apps/core/models/gst_return.py`; `apps/backend/apps/gst/services/calculation_service.py`; `apps/backend/apps/gst/services/return_service.py`; `apps/backend/database_schema.sql` (`gst.return`).
- **Description:** Primary IRAS guidance (`iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`, page age Oct 2026) specifies:
  - **Box 10a**: Tourist Refund Scheme; **Box 10b**: Bad debt relief / reverse charge refund claims; (Pre-registration GST claim);
  - **Box 11**: Total revenue for the accounting period (negative amounts **not** allowed in Box 11);
  - **Box 12**: Reverse charge supplies;
  - **Boxes 13a / 13b / 14**: Electronic marketplace remote services / redeliverer & marketplace LVG / own supply of imported LVG;
  - **Boxes 15a–15d**: Import GST Deferment Scheme (IGDS);
  - **Particulars of Reviewer (SCTP)**: Mandatory prompt for Approvers on GST returns for **accounting periods beginning on or after 1 January 2027** (Yes/No; if Yes, reviewer name + SCTP membership number `ATA1234`/`ATP6789` format).
  LedgerSG hard-codes only the legacy 21-box numbering (Revenue in `box13_total_revenue`, non-negative check on Box 13, RC in `box14`, Marketplace/LVG in `box15..17`, IGDS in `box18..21`) with no effective-dated form-version schema and no SCTP reviewer fields.
- **Evidence:** Direct comparison of live IRAS documentation (fetched 2026-12-31) with `gst_return.py`, `calculation_service.py`, and `return_service.py`. **Verified.**
- **Impact:** Operators transcribing LedgerSG outputs into current myTax F5/F7/F8 forms face box-number mismatches, and returns for periods beginning 2027-01-01 onward lack statutory SCTP reviewer fields. *(Historical filed returns must NOT be blindly renumbered; an effective-dated `form_version` model is required.)*
- **Recommended Fix:** Introduce an effective-dated `form_version` model on `gst.return` (preserving historical 21-box snapshots/layout while mapping current periods to IRAS Box 10a/10b/11/12/13a/13b/14/15a–d) and add SCTP reviewer fields (`sctp_reviewed`, `sctp_reviewer_name`, `sctp_membership_no` validated as `^[A-Z]{3}\d{4}$`) for periods starting `>= 2027-01-01`.
- **Confidence:** **Verified** (primary IRAS source + codebase).

#### H-04 — InvoiceNow Coverage Lacks Effective-Dated 2025–2031 Mandate Cohorts & Excluded-Entity Gating
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`; `apps/backend/apps/core/models/organisation.py`.
- **Description:** Per current IRAS GST InvoiceNow Requirement guidance (Dec 2026 / FAQ Sep 2026), mandatory InvoiceNow phases roll out across:
  - 1 Nov 2025 (new companies registering voluntarily within 6 months of incorporation),
  - 1 Apr 2026 (all new voluntary GST registrants),
  - 1 Apr 2028 (new compulsory registrants + existing businesses with annual supplies `<= S$200k`),
  - 1 Apr 2029 (`<= S$1M`), 1 Apr 2030 (`<= S$4M`), 1 Apr 2031 (`> S$4M`),
  with statutory exemptions for overseas entities (including OVR) and businesses registered wholly due to Reverse Charge. LedgerSG's `coverage_service.py` has no cohort/effective-date applicability engine and classifies documents as `OVERDUE_NEVER_SUBMITTED` for all GST-registered organisations regardless of registration cohort or exemption.
- **Evidence:** `coverage_service.py` inspected at HEAD `edc0d904` (**Verified** at source); prior audit `2026-12-31_1` & `2026-12-30_4` observed live `OVERDUE_NEVER_SUBMITTED` on a 2025-registered small synthetic org.
- **Impact:** Non-mandated businesses (e.g., 2025 registrants not due until 2028–2031) or exempt entities see false statutory `OVERDUE_NEVER_SUBMITTED` debt.
- **Recommended Fix:** Add first-class organisation InvoiceNow applicability metadata (registration cohort, annual supplies tier, exemption basis, effective mandate date) and emit `NOT_YET_MANDATED` / `EXEMPT_ENTITY` / `UNKNOWN_REVIEW_REQUIRED` before computing overdue counts.
- **Confidence:** **Verified** (primary IRAS source + source code).

#### H-05 — InvoiceNow Coverage Period Membership Still Reuses the F5 `tax_point_date` Clock
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:511-525` (`build_coverage_ledger`).
- **Description:** `build_coverage_ledger` filters documents using `Q(tax_point_date__gte=..., tax_point_date__lte=...) | Q(tax_point_date__isnull=True, issue_date__gte=..., issue_date__lte=...)` — identical to the F5 GST return tax-point clock. Under IRAS InvoiceNow rules, InvoiceNow submission timing/membership tracks invoice issuance / accounting-system posting dates (for outward vs inward documents), which can diverge from F5 tax-point shifts (e.g., pre-invoice deposits).
- **Evidence:** `coverage_service.py:511-525` inspected at HEAD `edc0d904`. **Verified at source.**
- **Impact:** Documents whose F5 tax point shifts via payment allocation can disappear from or mis-align with the InvoiceNow coverage ledger period.
- **Recommended Fix:** Obtain tax-owner confirmation and decouple InvoiceNow period membership onto dedicated direction-aware issuance / accounting-posting dates while keeping F5 reconciliation cross-links explicit.
- **Confidence:** **Verified** (at source).

#### H-06 — Incomplete Filed-GST-to-GL Reconciliation, Swallowed Apportionment Errors, and Unposted GST Settlements
- **Location:** `apps/backend/apps/gst/services/return_service.py:3245-3270` (`file_return` `except Exception:` block) and `pay_return` / `allocations`.
- **Description:**
  1. `file_return` wraps `post_apportionment_adjustment()` in a broad `except Exception:` that logs the error and records `declaration["apportionment_gl"] = {"posted": False, "skip_reason": "posting_error"}` while still committing the return as `FILED`.
  2. Aside from apportionment adjustments on partial-exemption / Box-7 overrides, there is no hard invariant check reconciling filed `box6_output_tax` / `box7_input_tax_claimable` / `box8_net_gst` against GL accounts `2600` / `1600`.
  3. `pay_return` and `GSTSettlementAllocation` record statutory settlement metadata only (`paid_at`, `gst.settlement_allocation`), creating **no** GL journal (`Dr 2600 / Cr Bank`) or reconciliation link to a banking `Payment`.
- **Evidence:** `return_service.py:3200-3275` & `4989-5330` inspected at HEAD `edc0d904`. **Verified at source.**
- **Impact:** A transient/DB error during apportionment leaves an immutable `FILED` return out of sync with GL `1600`; GST settlement status in `gst.return` does not itself clear GL GST payable/receivable balances unless operators post separate manual journals.
- **Recommended Fix:** Obtain accounting-owner policy on whether `posting_error` should block filing or trigger a tracked remediation queue, add a pre-filing GL `1600`/`2600` vs Box 6/7 variance warning/gate, and optionally link/generate GL settlement entries from GST payments.
- **Confidence:** **Verified** (at source).

---

### 3.3 Medium Findings

- **M-01 — `mfa_service.regenerate_recovery_codes()` & `confirm_enrollment()` Call `select_for_update()` Outside `transaction.atomic()`** (`apps/backend/apps/core/services/mfa_service.py:778, 988`): Both rely on ambient `ATOMIC_REQUESTS=True` rather than opening `with transaction.atomic():` around `_confirmed_device(user)` / `TotpDevice.objects.select_for_update()`. Any non-request caller (management command, Celery task, shell) raises `TransactionManagementError` — the exact defect fixed in `declare_incidental_exempt` in P336/B3. (**Verified at source.**)
- **M-02 — Coverage Ledger Staleness & Scale Residuals** (`apps/backend/apps/peppol/services/coverage_service.py:46, 1796-1820`): `SCHEMA_BUILD_VERSION` remains `"1.2.97"` while the schema is `v1.2.109` (version-drift disclosure misstates the schema version); pre-P330 persisted rows with BCRS/RS inflation require an explicit rebuild/migration; `coverage_position()` still iterates all `effective_rows.values(...)` in Python to compute period totals before slicing `page_rows`. (**Verified at source.**)
- **M-03 — `gst.compute_f5_return` SQL Twin Drift** (`apps/backend/database_schema.sql:2454+`, P336/P337 register `C3`): The PostgreSQL PL/pgSQL twin still diverges from Python `calculation_service.py` on F5 due-date calculation and reverse-charge posting-type filtering; deferred by the project for v1.2.110. (**Verified at source / Project-Reported register.**)
- **M-04 — Sales Deposit Shifts 100% of Document `tax_point_date`** (`apps/backend/apps/banking/services/payment_service.py:768-825`): A pre-invoice sales part-payment shifts the entire invoice's `tax_point_date` back to `payment_date` rather than apportioning only the deposit amount. Note that P134's `409 TaxPointFiledPeriodAckRequired` **does** prevent unacknowledged silent crossings into `FILED`/`AMENDED` periods (correcting earlier audit claims that it was warn-only). (**Verified at source.**)
- **M-05 — Residual Child ORM `on_delete=models.CASCADE` Declarations** (`apps/backend/apps/core/models/*.py`): While `org` FKs on `InvoiceLine`, `JournalLine`, `PaymentAllocation`, `Payment`, and the 5 statutory evidence tables now use `PROTECT`, other child FKs still declare `CASCADE`: `InvoiceLine.{account, tax_code}`, `JournalLine.account`, `JournalEntry.{fiscal_year, fiscal_period, posted_by}`, `ConsentRecord.contact`, and `ReminderDelivery.return_obj`. ORM-driven deletes on those parents would trigger Django collector cascades unless blocked by DB triggers/FKs. (**Verified at source.**)
- **M-06 — Repository Governance (`main` Branch Protection & Unsigned Commits)** (P335–P339 register; prior audits confirmed `protected: False`): GitHub REST API returned `403 rate limit exceeded` during this session (`Unverifiable` live here; prior reports verified `protected: False`).
- **M-07 — Bounded Upgrade Drill & Local Execution Gap** (`scripts/populated_upgrade_parity.py`): The drill replays from `v1.2.102` (not full `v1.2.89` history), and local PG17 fresh/upgrade loads + `6,039` pytest + `94` Playwright could not be executed in this sandbox (`Unverifiable` here).

---

### 3.4 Low & Informational Findings

- **L-01 — Web CSP Omits Cloudflare Beacon Origin:** Live CSP on `https://ledgersg.jesspete.shop/login/` sends `connect-src 'self' https://ledgersg-api.jesspete.shop` and lacks `static.cloudflareinsights.com`. (**Verified live.**)
- **L-02 — Schema Minor Hardening Residuals:** (a) `database_schema.sql` §15 line 5271 still runs `ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT SELECT, INSERT` before line 14338 revokes `INSERT`; (b) `gst.prevent_filed_return_mutation()`'s `FILED->AMENDED` JSONB `<@` check refuses `NULL -> JSONB` declaration introduction on legacy rows (guarded in `amend_return`) and permits key additions inside existing `amendments[]` objects; (c) `core.claim_webauthn_credential()`'s revoked-row fallback lacks `ORDER BY revoked_at DESC NULLS LAST`. (**Verified at source.**)
- **L-03 — Step-Up & Audit Vocabulary Scope:** `mfa_step_up_at` / `mfa_step_up_sid` are user-wide rather than org-scoped (`SID`-bound across orgs on the same session); recovery-code regeneration emits `RECOVERY_CODE_USED` with `regenerated: True` and sends no outbox email pending a v1.2.110 schema rung. (**Verified at source.**)
- **L-04 — Fail-Open Audit Leg on MFA Probes/Step-Up:** `MFA_STEP_UP`, `MFA_DEVICE_LOCKED`, and recovery-code consume remain `critical=False` (P184 availability tradeoff; tracked via `/api/v1/health/` `audit_emit.emit_failed`). (**Verified at source.**)
- **L-05 — `_cors_allows()` Netloc Case Sensitivity:** `apps/backend/apps/core/views/_same_site.py:85` compares `allowed.netloc == url.netloc` without `.lower()` (unlike `_is_own_host`, which uses `.lower()`). (**Verified at source.**)
- **L-06 — Upstream `pillow==13.0.0` Watch & Demo Residue:** `weasyprint` indirect dependency watch and shared `demo@ledgersg.sg` tenant/session clutter (`Project-Reported`).
- **I-01 — External Statutory Boundary:** Local `FILED`, `filing_reference`, `DELIVERED`, and `is_configured` remain local workflow states, not myTax receipts or IRAS/C5 accreditation.
- **I-02 / I-03 — Assurance Limits:** Full `6,039` pytest / `1,554` vitest / `94` Playwright / PG17 drills are `Project-Reported` (`docs/z-dev-sandbox_containers_start_log_19.md`); live authenticated E2E journeys were blocked by the live `db` outage.

---

## 4. Deep-Dive Audits

### 4.1 Critical Component: `apps/backend/database_schema.sql` (`v1.2.109`) — Regression Review

**Verdict: NO REGRESSION detected at source.** Every recent schema edit from `v1.2.105` through `v1.2.109` (`8d722733` P332, `0f6a1843` P334, `caa709f8`/`9eeae455` P336, `26e0579e` P337, `2b280a0a` P338) is cohesive, cleanly commented, and guarded by `THE_CHAIN` appliers (`scripts/apply_p336_rung.py`).

| Invariant / Recent Change | Status at HEAD `edc0d904` | Confidence |
|---|---|---|
| Header & EOF version parity (`1.2.109`) + SHA-256 (`4705bbbd...`) | Both read `1.2.109`; `schema_rung_history` seeds `1.2.109` (`FRESH-BOOT`) | **Verified (Source)** |
| Fail-closed `\set ON_ERROR_STOP on` (line 69) | Precedes populated-database guard & `DROP SCHEMA ... CASCADE` | **Verified (Source)** |
| Populated-database guard value check (P332 + P334, lines 91–118) | Checks `pg_tables` across all 7 domain schemas; requires `ledgersg_force_reload` defined **and** truthy (`1`/`true`/`yes`/`on`) before `DROP SCHEMA` | **Verified (Source)** |
| `v1.2.108` posture (`chk_igds_evidence` VALIDATED; `INSERT` on `audit.event_log` revoked from `ledgersg_app`) | Present at lines 14260+ & §15; append-only no longer leans solely on RLS | **Verified (Source)** |
| `v1.2.109` (a) `email_outbox_kind_check` | Widened with `MFA_ENABLED`, `MFA_PASSKEY_ADDED` (lines 14328–14336) | **Verified (Source)** |
| `v1.2.109` (b) `ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT` | Revokes future-table `INSERT` from `ledgersg_app` (line 14338) | **Verified (Source)** |
| `v1.2.109` (c) `gst.prevent_filed_return_mutation` `FILED->AMENDED` | Enforces `left(NEW.notes, ...)` prefix growth + `OLD.filing_declaration <@ NEW.filing_declaration` (lines 3746–3761 & 14396–14412; identical base & rung bodies per P228) | **Verified (Source)** |
| `v1.2.109` (d) `core.claim_webauthn_credential` | Resolves `WHERE revoked_at IS NULL` first before revoked fallback (lines 7732–7739 & 14450–14460; identical bodies) | **Verified (Source)** |
| `v1.2.109` (e) `trg_return_snapshot_immutable` (`gst.prevent_snapshot_rewrite`) | Blocks changes to `computed_boxes_snapshot` unless `computed_at` is re-stamped (lines 14466–14485) | **Verified (Source)** |
| `v1.2.109` (f) `1.2.90`/`1.2.91` fresh-boot relabel (P337/P338) | Placed *below* `-- the v1.2.109 fresh-boot seed` so `apply_p336_rung.py` excludes it on held volumes | **Verified (Source)** |
| Static census (`CREATE TABLE`: 60 incl. framework/rung tables, `CREATE VIEW`: 1, `CREATE POLICY`: 83 statements / 158 project-reported active policies, `SECURITY DEFINER`: 53) | Consistent with prior waves; dynamic PG17 load & parity drill not executable here | **Verified (Source)** / **Unverifiable (PG17)** |

### 4.2 MFA, JWT & Session Security Deep Dive

| Control Area | Current Implementation (`edc0d904`) | Assessment | Confidence |
|---|---|---|---|
| **TOTP + Passkey Precedence** | `_refuse_totp_precedence(user)` runs in `begin_login`, `begin_passwordless` (finish), and `finish_assertion` (`401 mfa_required`) | Closed `MFA-01` bypass; TOTP holder cannot drop down to single-factor passkey | **Verified (Source)** |
| **Factor-Add Step-Up** | `require_factor_add_window(user, sid)` enforced in `TOTP begin/confirm_enrollment` and `WebAuthn begin/finish_registration` (`403 mfa_step_up_required`, scope `factor_add`) | Closed `MFA-01` enrollment bypass | **Verified (Source)** |
| **Org Policy Step-Up** | `OrganisationPolicyPutView.put` enforces `org_policy` step-up for factor-holding actors and `mfa_enrolment_required` past grace | Closed `MFA-02` bypass | **Verified (Source)** |
| **Credential-Less & Cross-Lineage Logout** | `logout_view` revokes caller's own `sid` when no refresh token is presented (`revoke_lineage`), and fences `caller_sid` alongside `fenced_sid` when they differ | Closed `LOGOUT-01` false-success logout | **Verified (Source)** |
| **Re-Auth Lockout Lane** | `auth_service._reauth_lane_keys` keys on `reauth:failures:sid:{sid}` / `reauth:locked:sid:{sid}` when `sid` is present; cold-key `cache.add` race and expired-lock 0-minute sliver fixed | Closed `REAUTH-01` stolen-session DoS against victim's other sessions | **Verified (Source)** |
| **Passkey Revival & Lock Reset** | `finish_registration` revives matching `revoked_at__isnull=False` row and resets `failed_attempts`, `locked_until`, `lock_count`, `last_used_at` | Closed `MFA-04` duplicate-row `MultipleObjectsReturned` & stale lock inheritance | **Verified (Source)** |
| **Recovery Code Regeneration** | `POST /api/v1/auth/mfa/regenerate-recovery-codes/` (`recovery_codes` step-up, 8 × 128-bit codes, atomic revoke+mint+audit) + Settings UI (`mfa-card.tsx`); minor `select_for_update` atomic wrapper gap (`M-01`) | Functional; `M-01` should be wrapped in `transaction.atomic()` | **Verified (Source)** |
| **Operator MFA Commands Under RLS** | `mfa_reseal_devices` and `mfa_unlock_totp_device` use `common.tenant_context.user_context()` (`app.current_user_id` only); `--as-user` attributes operator in `new_data` | Closed `MFA-03` & `MFA-08` | **Verified (Source)** |
| **Cross-Site Cookie Guard** | `_same_site.py` checks `Sec-Fetch-Site: cross-site` + `Origin` against own host & `django-cors-headers` `conf` (`403 cross_site_request_refused` with `details: {}`) | Sound design; `L-05` minor `.lower()` polish | **Verified (Source)** |
| **Profile Boot Parity & Key Custody** | `boot_gates.py` shared with `service.py`, `REQUIRE_FILING_MFA=True` default; `service.py` still lacks `_KNOWN_DEFAULT_KEYS` & `TRUSTED_PROXIES` (`H-02`); live mirror still uses published key (`C-03`) | `H-02` & `C-03` remain open | **Verified (Source)** |

### 4.3 GST Return & Regulatory Compliance Deep Dive

- **Verified Sound Engineering Controls:**
  - `request_f7`, `amend_return`, `extend_f7_deadline`, `file_return`, and `pay_return` all enforce `REQUIRE_FILING_MFA` + scoped step-up (`filing`, `gst_amend`, `gst_payment`); web `reports-client.tsx` wires `f7-request-step-up-prompt` (`E1`).
  - `declare_incidental_exempt` locks `GSTReturn` inside `transaction.atomic()`; `pay_return` isolates `pay-seam:<id>` duplicate `IntegrityError` handling outside `with transaction.atomic():` and `_ledger_figures` checks `status="POSTED"` on seam rows; `post_apportionment_adjustment` handles both apportioned (`Dr 1600`) and below-direct (`Cr 1600`) adjustments; `computed_boxes_snapshot` is DB-trigger-immutable outside recompute (`v1.2.109`); `decimal-gate.ts` caps exponent expansion at `MAX_EXPANSION_DIGITS = 64`; `dashboard_service.py` alerts on `days_remaining == 0`.
  - **2-key error envelope scan:** Python `ast` scan over `apps/backend/apps` (350+ files; excluding 2 Python 3.12 PEP 701 f-string files inspected via `grep` + `test_p334_followthrough_p335.py`) found **0** remaining 2-key `{"error": {"code", "message"}}` dicts missing `details`.
- **Open Regulatory & Accounting Gaps:** `H-03` (IRAS current box layout Box 10a/10b/11/12/13a–14/15a–d + **2027 SCTP reviewer particulars**), `H-04` (InvoiceNow 2025–2031 cohorts & exemptions), `H-05` (InvoiceNow date clock), `H-06` (filed-vs-GL reconciliation, `posting_error` swallow, settlement GL posting), `M-02` (`SCHEMA_BUILD_VERSION = "1.2.97"` & pre-P330 rebuild), `M-03` (SQL twin), `M-04` (part-payment 100% tax-point pull-back).

---

## 5. Prior-Round Audit Reconciliation (All 8 Requested Reports)

| Prior Finding Theme / ID | Source Reports | Current Status at HEAD `edc0d904` | Verification Evidence |
|---|---|---|---|
| **Public JWT signing key custody (`C-01`)** | All 8 (`12-29_1..5`, `12-30_1..4`, `12-31_1`) | **OPEN (Owner-side dev mirror)** | `run_z_sandbox_tests.sh:93` & `start_log_19.md` Step 3 still use fallback key (`C-03`) |
| **Historical PAT / session incident closure (`C-02`)** | All 8 | **OPEN / UNVERIFIABLE** | HEAD redacted, git history intact, no public revocation/purge log (`C-03`) |
| **Restore runbook destructive drop-first / double-suffix / quarantine (`C-03` / `H-07` / `OPS-01`)** | `12-29_1..5`, `12-30_1..4` | **RESOLVED-VERIFIED (at source)** | `RESTORE_RUNBOOK.md` & `z_sandbox_pg_complete_database_recovery.py` replay fresh, quarantine via `ALTER DATABASE ... RENAME`, abort fail-closed on orphans, drop after health check (P330/P333/P336/P338/P339); live recovery rehearsal `Unverifiable` here |
| **Public `DEBUG=True` / `next dev` / cookies / `rpId=localhost` (`H-01` / `CRIT`)** | All 8 | **OPEN — WORSENED LIVE** | Live API `500 OperationalError` now actively leaks unmasked `REDIS_URL`/`CELERY_*` credentials (`C-01`, `H-01`) |
| **Below-direct Box-7 / F7 GL divergence (`H-02`)** | `12-29_1`, `12-29_2`, `12-29_5` | **RESOLVED-VERIFIED (at source)** | `apportionment_service.py` posts controlled `Cr 1600 / Dr direct pool` reduction (P330); `12-30_1` & `12-30_4` also verified live |
| **IRAS current F5/F7 form layout & 2027 SCTP (`H-05` / `H-03`)** | `12-29_5`, `12-30_2`, `12-30_3`, `12-30_4` | **OPEN (Tax-owner ruling)** | Verified against Oct 2026 IRAS primary source; 2027 SCTP starts 2027-01-01 (`H-03`) |
| **InvoiceNow period clock & 2025–2031 cohorts (`H-02`/`H-03`/`H-04`/`H-05`)** | All 8 | **OPEN (Tax-owner ruling)** | `coverage_service.py:511-525` still uses F5 `tax_point_date`; no cohort engine (`H-04`, `H-05`) |
| **InvoiceNow RS false-overdue & BCRS `net_amount` inflation (`H-04`/`H-03`)** | `12-29_1`, `12-29_2`, `12-29_5` | **RESOLVED-VERIFIED (code) / PARTIAL (legacy rows)** | `coverage_service.py` excludes `RS` (`OUT_OF_SCOPE`) and BCRS deposits from `_eligible_net_amount` (P330); pre-P330 persisted rows still need rebuild (`M-02`) |
| **Unbounded InvoiceNow coverage read (`M-02`)** | `12-29_1`, `12-29_2`, `12-29_5` | **RESOLVED-PARTIAL** | `DEFAULT_ROW_LIMIT = 200` + total `ORDER BY` landed (P330/P333), but totals loop still scans all `values()` in Python (`M-02`) |
| **`service.py` skips production boot gates & `REQUIRE_FILING_MFA` (`H-02`/`H-05`/`DEP-04`)** | `12-30_1`, `12-30_2`, `12-30_3`, `12-30_4`, `12-31_1` | **RESOLVED-PARTIAL** | `boot_gates.py` (`E095`–`E101`) & `REQUIRE_FILING_MFA=True` added (P336/D4), but `_KNOWN_DEFAULT_KEYS` & `TRUSTED_PROXIES` still missing (`H-02`) |
| **Passkey TOTP bypass & factor-add / `org_policy` step-up bypasses (`MFA-01`/`MFA-02`)** | `12-31_1` | **RESOLVED-VERIFIED (at source)** | TOTP precedence, `factor_add`, and `org_policy` step-up scopes wired & pinned (P336/A1–A2) |
| **Credential-less logout false 200 (`LOGOUT-01` / `M-02`)** | `12-30_4`, `12-31_1` | **RESOLVED-VERIFIED (at source)** | `revoke_lineage` + cross-lineage fencing wired in `auth.py:293-336` (P336/A3, P337) |
| **`request_f7` & `amend_return` strict MFA parity + F7 UI (`H-06`/`M-01`/`REG-01`)** | `12-30_1`, `12-30_4`, `12-31_1` | **RESOLVED-VERIFIED (at source)** | Both gates enforce `REQUIRE_FILING_MFA` + step-up; web `f7-request-step-up-prompt` wired (P336/B1/E1) |
| **Re-auth pk-keyed DoS (`L-02`/`M-12`/`REAUTH-01`)** | `12-30_1`, `12-30_2`, `12-30_4`, `12-31_1` | **RESOLVED-VERIFIED (at source)** | `_reauth_lane_keys` keys by `sid` when present (P336/A4) |
| **MFA operator commands fail silently under `ledgersg_app` RLS (`MFA-03`) & attribution (`MFA-08`)** | `12-31_1` | **RESOLVED-VERIFIED (at source)** | Both commands wrap reads/writes in `user_context()`, `--as-user` attribution added (P336/A8, P339/C2) |
| **Passkey re-registration duplicate rows (`MFA-04`), factor-added notices (`MFA-05`), recovery regen UI (`L-02`), passkey LOGIN audit context (`AUD-01`)** | `12-30_4`, `12-31_1` | **RESOLVED-VERIFIED (at source)** | Row revival + lock-ladder reset (P336/A5, P337), `MFA_ENABLED`/`MFA_PASSKEY_ADDED` notices (P336/A6), UI + API regen (P336/C6, P337), IP/UA/path threaded (P336/A9) |
| **Deposit `tax_point_date` crossing into FILED period (`GST-01`/`M-03`/`M-04`)** | `12-30_1`, `12-30_4`, `12-31_1` | **RESOLVED-PARTIAL** | Unacknowledged crossing blocks fail-closed (`409 TaxPointFiledPeriodAckRequired`, P134); 100% document-level shift remains (`M-04`) |
| **`FILED->AMENDED` trigger (`GST-02`), `declare_incidental_exempt` lock (`GST-06`), `pay_return` savepoint (`GST-07`), snapshot trigger (`GST-08`)** | `12-31_1` | **RESOLVED-VERIFIED (at source)** | Trigger containment + `trg_return_snapshot_immutable` (`v1.2.109`), `transaction.atomic()`, `try/with atomic` outside savepoint + `status="POSTED"` seam check (P336–P339) |
| **Typed 3-key error envelope everywhere (`M-01`/`M-03`/`PRI-01`)** | `12-30_1`, `12-30_4`, `12-31_1` | **RESOLVED-VERIFIED (at source)** | 0 remaining 2-key error dicts in AST scan; `test_typed_envelope_details_p336.py` + `_PENDING_MODULES = set()` (P336–P338) |
| **`atomic_error_lint_p159.py` assigned writes, compactor Redis password/TLS, `decimal-gate.ts` `RangeError`, child `org` FK `PROTECT`, `ALTER DEFAULT PRIVILEGES` audit** | `12-29_*`, `12-30_*`, `12-31_1` | **RESOLVED-VERIFIED (at source)** | Lint walks `Assign`/`AnnAssign`/`NamedExpr`; `Redis.from_url`; `MAX_EXPANSION_DIGITS=64`; `InvoiceLine`/`JournalLine`/`PaymentAllocation` `org=PROTECT`; `v1.2.109` revokes future audit `INSERT` |
| **Filed GST/GL reconciliation & unposted settlement journals (`H-04`/`H-06`)** | `12-30_1`, `12-30_4` | **OPEN (Accounting-owner ruling)** | Swallowed `posting_error` & settlement GL absence remain (`H-06`) |
| **`gst.compute_f5_return` SQL twin drift (`M-04`/`M-05`/`C3`)** | `12-30_1`, `12-30_4` | **OPEN (Registered for v1.2.110)** | Deferred to next schema rung (`M-03`) |
| **`main` branch protection & `populated_upgrade_parity.py` baseline** | All 8 | **OPEN / BOUNDED** | `M-06`, `M-07` |
| **Non-reproduced / Refuted claims (`can_file_gst` non-privileged `MFA-07`; `override_divergence` dead `GST-04`; `DOC-01`)** | `12-31_1` | **NOT REPRODUCED** | `Role.PRIVILEGED_FLAGS` includes `can_file_gst`; `override_divergence` live at `return_service.py:3041-3115`; both demo passwords documented in `env_settings_explained.md` |

---

## 6. Live Real-World E2E Test Execution Ledger (`2026-12-31 14:38–14:43 UTC`)

| Step | Target & Action | Observed Result | Outcome |
|---|---|---|---|
| **E2E-1** | `GET https://ledgersg-api.jesspete.shop/health/` & `/api/v1/health/` | `HTTP/2 500`, `content-type: text/html`, Django `DEBUG=True` `OperationalError: failed to resolve host 'db': [Errno -2] Name or service not known` inside `ensure_connection` (`config.urls.health_check`); `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` unmasked in Settings table | **FAIL (`C-01`, `C-02`)** |
| **E2E-2** | `GET http://ledgersg-api.jesspete.shop/health/` (plain HTTP) | `HTTP 500` directly over HTTP, no HTTPS redirect, no `Strict-Transport-Security` | **FAIL (`H-01`)** |
| **E2E-3** | `GET https://ledgersg-api.jesspete.shop/nonexistent-probe/` & `/api/v1/nonexistent-probe/` | `/nonexistent-probe/` -> `HTTP 404` Django debug URLconf page (`config.urls`, `__debug__`, `admin/`); `/api/v1/nonexistent-probe/` -> `HTTP 500 OperationalError` | **FAIL (`H-01`, `C-01`)** |
| **E2E-4** | `OPTIONS https://ledgersg-api.jesspete.shop/api/v1/auth/login/` (`Origin: https://ledgersg.jesspete.shop`) | `HTTP/2 200`, `access-control-allow-origin: https://ledgersg.jesspete.shop`, `access-control-allow-credentials: true` | **PASS (CORS)** |
| **E2E-5** | `POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/` (`demo@ledgersg.sg`, both allowed Origin and `evil.jesspete.shop`) | `HTTP/2 500 OperationalError` (`failed to resolve host 'db'`) in `TenantContextMiddleware` / `ATOMIC_REQUESTS` before reaching `refuse_cross_site` or login view | **BLOCKED (Live DB Outage)** |
| **E2E-6** | `GET https://ledgersg.jesspete.shop/` (and `http://...`) | `HTTP/2 307` -> `/dashboard` (`HSTS: max-age=31536000; includeSubDomains; preload`) | **PASS (Redirect/HSTS)** / **WARN (dev chunks)** |
| **E2E-7** | `GET https://ledgersg.jesspete.shop/{login,register,forgot-password,dashboard,settings,reports,invoices}/` | All return `HTTP/2 200`, `x-frame-options: DENY`, `x-content-type-options: nosniff`, `referrer-policy: strict-origin-when-cross-origin`, `x-powered-by: Next.js`, CSP with `'unsafe-eval'` and no `static.cloudflareinsights.com`, `hmr-client` & `next-devtools` dev chunks present | **PASS (SSR Reachability)** / **FAIL (`H-01`, `L-01`)** |
| **E2E-8** | `GET https://ledgersg.jesspete.shop/api/v1/health/` (Next rewrite proxy to `api:8000`) | `HTTP/2 500` (`len=176789`, same Django `DEBUG=True` `OperationalError` from `api:8000`) | **FAIL (`C-01`, `C-02`)** |
| **E2E-9** | Authenticated real-world GST F5/F7, InvoiceNow, & MFA browser/API scenarios (`demo@ledgersg.sg`) | Not executable while `z_sandbox_db` is unreachable (`login` returns `500`) | **BLOCKED (Live DB Outage)** |

---

## 7. Risk-Ordered Remediation Plan & Pre-Mortem

### 7.1 Pre-Mortem (Top Failure Modes)
1. **Live credential leak during outage (`C-01`/`C-02`):** Proven live today — `ATOMIC_REQUESTS=True` crashes `/health/` before `try/except`, and `DEBUG=True` leaks `REDIS_URL`/`CELERY_*` passwords in public 500 HTML.
2. **2027-01-01 IRAS compliance cliff (`H-03`):** Accounting periods beginning `2027-01-01` require SCTP reviewer particulars and current Box 10a/10b/11/12/13a–14/15a–d layout; static 21-box numbering risks transcription errors.
3. **Silent `service.py` misconfiguration (`H-02`):** Booting `apps/backend/docker-compose.yml` with the published 63-char `z_sandbox` key passes `manage.py check` because `service.py` omits `_KNOWN_DEFAULT_KEYS`.
4. **Non-request `select_for_update()` crash (`M-01`):** Calling `regenerate_recovery_codes()` or `confirm_enrollment()` from a Celery task or CLI command fails with `TransactionManagementError`.

### 7.2 Sequenced Action Plan
1. **[Immediate / Ops]** Restore `z_sandbox_db` (or take `*.jesspete.shop` offline / behind Cloudflare Access), rotate all published/leaked keys (`SECRET_KEY`, `REDIS_URL` password, Fernet envelopes, demo password), purge active sessions, and confirm historical PAT revocation.
2. **[Backend — Critical]** Add `@non_atomic_requests` to `health_check` (`config/urls.py:89`) with an `OperationalError` unit test, and subclass `SafeExceptionReporterFilter` to mask `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`, and `TEST_REDIS_URL`.
3. **[Backend — High]** Move `_KNOWN_DEFAULT_KEYS` + `.strip()` + `"change-me"` + `TRUSTED_PROXIES` gates from `production.py` into `boot_gates.py` so `service.py` enforces identical key custody (`H-02`); wrap `regenerate_recovery_codes()` and `confirm_enrollment()` in `transaction.atomic()` (`M-01`); fix `_cors_allows()` `.lower()` (`L-05`).
4. **[Tax & Accounting Owner + Schema v1.2.110]** Implement effective-dated F5/F7/F8 `form_version` + 2027 SCTP reviewer fields (`H-03`), versioned InvoiceNow cohorts/exemptions and transaction-date clock (`H-04`/`H-05`), GST/GL reconciliation & settlement posting policy (`H-06`), `gst.compute_f5_return` SQL twin sync (`M-03`), `SCHEMA_BUILD_VERSION` bump + pre-P330 coverage rebuild (`M-02`), and `RECOVERY_CODES_REGENERATED` audit/outbox words (`L-03`).
5. **[Verification]** On a PG17 + Python 3.12+ host, execute `make test`, `make schema-parity`, `python3 scripts/populated_upgrade_parity.py`, `vitest`, `tsc`, `eslint`, `playwright test`, and re-run the authenticated live E2E scenarios once the mirror DB is healthy.
