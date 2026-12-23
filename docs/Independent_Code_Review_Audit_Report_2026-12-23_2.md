# LedgerSG — Comprehensive Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-23 (UTC) |
| **Operating Mode** | **Mode C — Independent Code Review & Audit with Executed Verification & Live E2E Validation.** Zero application code in `ledgersg/` was modified; zero canonical accounting records or MFA settings on `Demo Organisation` / `demo@ledgersg.sg` were altered. |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`** (`z_sandbox auto-logout fix`, post-P297 `89281be6`) |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.101** (`13,965` lines, `770,054` bytes; documented census `48` domain objects / `158` RLS policies) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` |
| **Live API Health Observed** | `status: "healthy"`, `database: "connected"`, `version: "1.0.0"` (`HEALTH_DETAIL_TOKEN` unset, `build_sha` absent) |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1,2,3,4,5,6}.md` (audited against P284 / `v1.2.96`) |
| **Skills Consulted (`skills/`)** | `code-review-and-audit` (Native CLI Fallback Protocol), `code-quality-standards` (Six-Axis Review), `security-and-hardening`, `cso` (attacker / boundary / impact / challenge), `thermo-nuclear-review` (recent diff blast-radius audit) |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory GST/InvoiceNow compliance reliance, or unverified held-volume upgrades.** **CONDITIONAL GO for isolated synthetic sandbox demonstration only** — *after* immediate revocation/rotation of the committed Docker Hub PAT (`C-01`), signing-key rotation (`C-02`), and Cloudflare Access containment. |

> **Confidence Key (Section 13):**
> - **Verified** — directly executed and observed during this audit (git history/diffs, static SQL/AST scans, `apps/web` `npm ci` / `tsc --noEmit` / `eslint` / `next build` / `npm audit` / `npx vitest run`, and 26 live E2E HTTP/API scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`).
> - **Reasoned** — logical inference traced directly in current `2a09a999` source/DDL without executing that exact runtime branch locally.
> - **Assumed** — explicit stated precondition.
> - **Unverifiable** — sandbox environment provides Python `3.11.2` (`>=3.12` required), Node `20.20.2`, and `curl`/stdlib HTTP, but lacks PostgreSQL 17, Docker daemon, `ruff`, `mypy`, `pytest` stack, and Chromium binaries.
>
> *Security hygiene: No live JWT, refresh token, cookie value, TOTP seed, recovery code, encryption key, signing key, or committed PAT value is reproduced verbatim in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Summary |
|---|---:|---|---|
| **Critical** | **2** | **C-01**, **C-02** | **C-01 (New — Supply Chain / Secrets):** Plain-text Docker Hub Personal Access Token (`dckr_pat_...`) for `nordeim` committed in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (`4862665f`) (**Verified at source**). **C-02 (Open — Deployment / Auth):** Live public API signs HS256 JWTs with the repo-published `Z_SANDBOX_SECRET_KEY` fallback (**Verified live** via offline HMAC match). |
| **High** | **3** | **H-01**, **H-02**, **H-03** | **H-01 (Open — Deployment Posture):** Live public mirror serves `development.py` (`DEBUG=True` HTML URLconf 404s, `/admin/login/`, unauthenticated `/health/` detail blocks, plain HTTP `200`, non-`Secure` cookies, `rpId="localhost"` breaking WebAuthn passkeys, Next.js Turbopack dev server, MFA-less shared Owner) (**Verified live**). **H-02 (Open — Regulatory / InvoiceNow):** Coverage still uses F5 tax point (`COALESCE(tax_point_date, issue_date)`), lacks a per-org phased applicability cohort (`2025–2031`), maps `ME` to `ZERO_RATED`, and reports reverse-charge purchases (`IMPORTED_SERVICE` + `RS`) as `STANDARD_RATED`/`PENDING` (**Verified live & at source**). **H-03 (New — Supply Chain):** `apps/web` `npm audit` fails with 2 high-severity advisories (`es-toolkit` in production dependencies, `parse5` in devDependencies) (**Verified locally**). |
| **Medium** | **7** | **M-01** … **M-07** | **M-01:** `_journal_cash_magnitude()` does not net opposing bank legs on inter-bank transfers and runs an N+1 `BankAccount` query inside the loop (**Verified at source**). **M-02:** `scripts/apply_p243_rung.py` asserts stale census `{"45/150", "48/157"}` against `v1.2.97+` (`48/158`) and lacks `_rung_pre_flight`; pre-P244 scripts (`apply_p228..p242`) hardcode `/home/z/...` `psql` (**Verified at source**). **M-03:** `coverage_position()` returns unpaginated period rows (`10k` benchmarked at `3.67s`) (**Reasoned**). **M-04:** Dashboard `gst_threshold_basis: rolling_sales_non_statutory` is an indicator, not the statutory IRAS calendar-year/prospective registration test (**Verified live**). **M-05:** Populated multi-rung held-volume upgrade parity (`v1.2.89 → v1.2.101`) is unverified dynamically here (**Unverifiable**). **M-06:** `main` branch protection remains absent while recent `z_sandbox` commits introduced a binary `.gz` blob, duplicate session logs, and a broken schema `GRANT` (`a475d0c4`, reverted in `4862665f`) (**Verified at source**). **M-07:** Standing S-L2 3-pass replay sweep residual and `mfa_service.py:1027` truthiness (`if not sid:`) vs `is not None` fence parity (**Reasoned**). |
| **Low** | **3** | **L-01** … **L-03** | **L-01:** Live demo account holds 6 duplicate `Demo Tenant Two` orgs and `Demo Organisation` has `gst_registered=True` with `gst_registration_regime='NONE'` and `0` returns (**Verified live**). **L-02:** Vitest passes `1,392/1,392` exit `0` but emits Radix `Missing Description` warnings (`banking` tests) and a React `unique "key" prop` warning (`DashboardClient`) (**Verified locally**). **L-03:** 20 operational/config tables retain `ON DELETE CASCADE` to `core.organisation` (mitigated by soft-deactivation; `banking.bank_account`/`bank_transaction` worth reviewing alongside `banking.payment`) (**Verified at source**). |
| **Informational** | **1** | **I-01** | Local `FILED` / `iras_confirmation` / `is_configured` / Peppol `DELIVERED` states are not IRAS myTax receipts or C5 accreditation; Python 3.12+ backend `pytest` (`5,113`), `mypy`, `ruff`, `rls_smoke`, and Playwright (`86`) could not execute in this Python 3.11 / no-PG17 / no-Chromium sandbox (**Verified**). |
| **Total** | **16** | | **Major engineering progress since P284 (`v1.2.96 → v1.2.101`): ~20+ previously Critical/High/Medium findings from the 6 Dec-21 audit reports are now verified closed, offset by 1 new Critical committed Docker Hub PAT (`C-01`), 2 high `npm audit` advisories (`H-03`), and the standing mirror/InvoiceNow blockers.** |

### 1.2 Key Takeaways

1. **Between P284 (`2026-12-21`) and P297 + `z_sandbox` (`2026-12-23`), the engineering remediation was substantive and real.**
   - **Frontend build gate restored (`Verified`):** `npm run typecheck` (`tsc --noEmit`), `npm run lint` (`eslint`), `npm run build:server` (`next build`), and `npx vitest run` (`169 files / 1,392 tests`) all exit `0` cleanly at HEAD `2a09a999`.
   - **Retention archive completeness & durability (`Verified at source`):** P285/P287/P288/P295 transformed `retention_service.py` from an incomplete single-phase dump into an `archive_version=2` full-field census serializer (all 21 boxes, declarations, lineage, full child rows) with fsynced two-phase `.staging` export, `FOR UPDATE` + child-digest commit re-checks, `--verify` recovery, `ledgersg_retention` role-gated GUC guards (`v1.2.97`), and DB-level recovery idempotency (`uq_event_log_recovery_completes`, `v1.2.101`).
   - **Live-verified fixes on `https://ledgersg-api.jesspete.shop/`:** Refresh replay now revokes the entire `sid` lineage without killing sibling sessions (`E02c`); logout immediately revokes access tokens via `SessionRevoke` (`E02d`); `uq_user_organisation_one_default` enforces 1 default org per user (`E03b`); deactivated orgs refuse mutations and `set-default-org` with `403 organisation_inactive` (`E03c`); BCRS deposits classify `STANDARD_RATED` instead of `MIXED_REVIEW_REQUIRED` (`E04c`); voided source-linked coverage rows now actually delete under `ledgersg_app` `FORCE RLS` (`E04d`); `LATE_SUBMITTED` & `TIMING_UNKNOWN` increment `totals.submitted` and disjoint sums match `len(rows)` (`E05b`); coverage POST boundaries reject unknown keys/non-scalars (`E05a`); and Peppol settings `PATCH → GET → PATCH` no longer wipes `access_point_url` / `access_point_legal_entity_id` (`E07`).
2. **However, a brand-new Critical secret exposure landed in commit `4862665f`.**
   - `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (`Appendix C`) commits a plain-text Docker Hub PAT (`dckr_pat_...`) for `nordeim`. This requires immediate token revocation on Docker Hub.
3. **The live public mirror (`ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`) remains unsafe for real data.**
   - While `1a3355ad` / `2a09a999` fixed the split-host `session_hint` `Domain=.jesspete.shop` auto-logout bug (**Verified**), the mirror still uses the repo-published `Z_SANDBOX_SECRET_KEY` (`C-02`), runs `DEBUG=True` + Turbopack dev + plain HTTP `200` + non-`Secure` cookies + unauthenticated `/health/` detail body + `rpId=localhost` (`H-01`).
4. **Statutory InvoiceNow obligations (`H-02`) remain open by design pending tax-owner rulings.**

---

## 2. Scope, Architecture & Documentation Review

### 2.1 Documents Reviewed in Full

- **Project Architecture & Guides:** `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json`.
- **Container & Cloudflare Tunnel Topology:** `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, `docs/z_sandbox_auto-logout_fix.md`, `docs/z_sandbox_sanity_check.py`, `docs/publish_to_dockerhub.md`.
- **Prior Audit Corpus:** `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1..6}.md`.
- **Skills Catalog:** `skills/skills-catalog.md`, `skills/code-review-and-audit/SKILL.md`, `skills/code-quality-standards/SKILL.md`, `skills/security-and-hardening/SKILL.md`, `skills/cso/SKILL.md`, `skills/thermo-nuclear-review/SKILL.md`.

### 2.2 Architecture & Container Topology Notes

- `docker/docker-compose-z-dev-sandbox.yml` orchestrates 4 containers (`z_sandbox_db` `postgres:17-trixie`, `z_sandbox_redis` `redis:7-alpine`, `z_sandbox_api` running Django `6.0.11` under `config.settings.development` as least-privilege `ledgersg_app` with `FORCE RLS`, and `z_sandbox_web` running Next.js `16.4.6` `next dev` on Node `24-slim`), exposed via Cloudflare Tunnel at `https://ledgersg.jesspete.shop/` (`:3000`) and `https://ledgersg-api.jesspete.shop/` (`:8000`).
- **Auto-logout fix (`1a3355ad` / `2a09a999`) verified:** Setting `Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop` sets `session_hint=1; Domain=.jesspete.shop; Path=/; SameSite=Lax` while keeping `refresh_token` host-only (`HttpOnly; Path=/api/v1/auth/; SameSite=Lax`) on `ledgersg-api.jesspete.shop`. Combined with `NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop` (verified in web CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`) and `Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop` (verified in CORS preflight `E01f`), browser sessions survive page reloads across the split-host tunnel.
- **Unset tunnel hardening knobs on live mirror (`Verified`):** `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (health endpoint exposes `audit_emit` and `breach_corpus` unauthenticated), `Z_SANDBOX_BUILD_SHA` (`build_sha` absent from `/health/`), and `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` (`passwordless/begin` returns `rpId: "localhost"`).

---

## 3. Critical Component Audit — `apps/backend/database_schema.sql` (`v1.2.96 → v1.2.101`)

### 3.1 Recent Commit & Rung Audit

Reviewed `git log` and full `git diff b0483df3..HEAD -- apps/backend/database_schema.sql` across all commits since the 2026-12-21 audits:

| Rung / Commit | Content | Regression Assessment |
|---|---|---|
| **v1.2.97** (`53aa2e41`, P285) | Provisioned `ledgersg_retention` NOLOGIN role + narrow DELETE grants; added `rls_delete_invoicenow_coverage` policy (`NOT is_manual OR pg_has_role(session_user, 'ledgersg_retention', 'member')`); gated `app.retention_purge='authorised'` carve-out in all 3 retention triggers on `pg_has_role(..., 'ledgersg_retention', 'member')`, SGT civil date `(now() AT TIME ZONE 'Asia/Singapore')::date`, and parent return `retention_until`/`legal_hold` checks. Census `48/157 → 48/158`. | **No regression; closes critical RLS/GUC gaps** (`2026-12-21_5` H-04, M-01, M-02). Verified live (`E04d`) that `ledgersg_app` can now delete stale source coverage rows while manual evidence stays protected. |
| **v1.2.98** (`34e5a90e`, P286) | Revoked `DELETE` on 6 auth tables (`totp_device`, `totp_recovery_code`, `webauthn_credential`, `webauthn_challenge`, `password_reset_token`, `email_verification_token`) from `ledgersg_app`; adjudicated multi-default rows & added `uq_user_organisation_one_default` (`UNIQUE (user_id) WHERE is_default`); flipped `journal.entry.org_id` FK `CASCADE → RESTRICT` (with `NOT VALID` dirty-volume fallback). Census holds `48/158`. | **No regression; closes multi-default & GL cascade gaps.** Verified live (`E03b`) that creating orgs maintains `is_default_count == 1`. |
| **v1.2.99** (`386ad4e3`, P288) | Added `RETENTION_PURGE_RECOVERED` to all 10 `chk_event_log_action` CHECK sites (`audit.event_log`). Census holds `48/158`. | **No regression.** Static scan confirms all 10 CHECK blocks share the exact same 50 unique action literals with 0 missing-comma merges. |
| **v1.2.100** (`955f4023`, P294) | Flipped `banking.payment.org_id` FK `CASCADE → RESTRICT` (inline §3 + §13 DO-block). Census holds `48/158`. | **No regression; closes `2026-12-21_5` L-01 payment-retention gap.** |
| **v1.2.101** (`c76a6b50`, P295) | Added partial unique index `uq_event_log_recovery_completes ON audit.event_log ((new_data ->> 'completes')) WHERE action = 'RETENTION_PURGE_RECOVERED'` (with pre-flight duplicate check in §13). Census holds `48/158`. | **No regression; provides DB-level idempotency for `--verify` recovery.** |
| **PR-2 patch & revert** (`a475d0c4` / `4862665f`) | `a475d0c4` temporarily added `GRANT SELECT ON core.app_user TO ledgersg_app;` at line 360 (before `ledgersg_app` is created at line 5160, which breaks fresh `psql` initdb); `4862665f` **cleanly reverted** those 7 lines (`git diff c76a6b50..HEAD -- apps/backend/database_schema.sql` is empty). | **Clean at HEAD** — no trace of the broken grant remains. |

### 3.2 Static Invariants Verified at HEAD (`2a09a999`)

- **Banner & Provenance Consistency (`Verified`):** Top banner (`1.2.101`) and bottom banner (`v1.2.101`) match; `core.schema_rung_history` seeds `1.2.90`/`1.2.91` standalone blocks as `STANDALONE-UPGRADE` and `1.2.92`–`1.2.101` as `fresh-boot`.
- **Audit Vocabulary Parity (`Verified`):** All `10` `CHECK (action IN (...))` blocks on `audit.event_log` resolve to the exact same `50` unique action literals; `0` adjacent-string missing-comma concatenations.
- **Role Ordering & Grants (`Verified`):** `ledgersg_app` is created at line `5159` and all `GRANT`/`REVOKE`/`ALTER ROLE` references occur after line `5159`. `ALTER DEFAULT PRIVILEGES` at line `5226` covers tables created later in the file, and `core.filing_break_glass`, `core.uen_claim`, `gst.settlement_allocation`, `core.session_revoke`, and the 6 auth tables explicitly `REVOKE DELETE`.
- **Security & Immutability (`Verified`):** `42` PL/pgSQL functions scanned; `0` `SECURITY DEFINER` functions lack pinned `search_path`.
- **Migration Tooling Residual (`M-02`, `Verified`):** While `_stamp_schema_rung.py` and `_rung_pre_flight.py` now cleanly enforce typed per-DB outcomes and canonical `N.N.N` triplets across `apply_p244..p295`, `scripts/apply_p243_rung.py:171` still fails on `v1.2.97+` (`if census not in {"45/150", "48/157"}:`), and `apply_p228..p242` still carry hardcoded author-sandbox `PSQL` paths without `_rung_pre_flight`.

---

## 4. Detailed Audit Findings (Ordered by Severity)

### Critical Findings

#### C-01 — Plain-Text Docker Hub Personal Access Token Committed to `main`
- **Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:711-713` (introduced in `4862665f`).
- **Description:** `Appendix C — Rapid Re-Deploy / Rollback via Published Docker Images` includes a literal `docker login` command containing a live Docker Hub Personal Access Token (`dckr_pat_...`) and username (`nordeim`).
- **Evidence (`Verified` at source):** Direct file read of lines 709–714 confirms the unmasked PAT string is present in HEAD `2a09a999`.
- **Impact:** Anyone cloning or browsing the public repository can authenticate to Docker Hub as `nordeim` and overwrite `nordeim/ledgersg:{web-v1,api-v1,db-v1,redis-v1}` with backdoored container images.
- **Recommended Fix:** Revoke the PAT immediately in Docker Hub security settings, replace lines 711–713 with environment-variable or interactive stdin guidance, and scrub git history if repo policy mandates secret removal.
- **Confidence:** **Verified**.

#### C-02 — Live Public API Signs HS256 JWTs with Repository-Published Fallback Key
- **Location:** `docker/run_z_sandbox_tests.sh:62`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:54,146,171`, `docs/z_sandbox_auto-logout_fix.md:3`, live `https://ledgersg-api.jesspete.shop/`.
- **Description:** The live public API uses the repository-published `Z_SANDBOX_SECRET_KEY` fallback to sign all HS256 JWT access and refresh tokens.
- **Evidence (`Verified` live):** Offline HMAC-SHA256 verification over a freshly issued `demo@ledgersg.sg` access token (`E02`) matched the published `Z_SANDBOX_SECRET_KEY` literal (`True`).
- **Impact:** Any reader of the public repository can forge valid HS256 JWTs for arbitrary `user_id` UUIDs (subject to matching live `tv`/`sid` claims), bypassing password, MFA, WebAuthn, and lockout gates.
- **Recommended Fix:** Gate both hostnames behind Cloudflare Access, inject a runtime-only >=50-char random `SECRET_KEY` (and rotate `AP_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY`, `MFA_RECOVERY_PEPPER`), revoke all active sessions, and add all published dev/sandbox keys to `production.py`'s `_KNOWN_DEFAULT_KEYS` denylist.
- **Confidence:** **Verified**.

---

### High Findings

#### H-01 — Public Mirror Serves Development Profile (`DEBUG=True`, Public `/admin/login/`, Unauthenticated `/health/` Detail, Plain HTTP, Non-`Secure` Cookies, `rpId=localhost`, Shared MFA-less Owner)
- **Location:** `docker/docker-compose-z-dev-sandbox.yml`, `apps/backend/config/settings/development.py`, `apps/backend/apps/core/views/_refresh_cookie.py:64,77`, live endpoints.
- **Description:** Although `config/settings/production.py` implements full hardening (`DEBUG=False`, `ENABLE_ADMIN=False`, `SECURE_SSL_REDIRECT=True`, `Secure` cookies, enforcing CSP, `REQUIRE_FILING_MFA=True`), the live public host runs `development.py` + `next dev` without the optional tunnel hardening knobs (`Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_WEBAUTHN_RP_ID`).
- **Evidence (`Verified` live in E01 & WebAuthn probe):**
  - `GET http://ledgersg-api.jesspete.shop/health/` → `200` with `location=None` (cleartext HTTP accepted).
  - `GET https://ledgersg-api.jesspete.shop/health/` → `200` returning internal `audit_emit` and `breach_corpus` blocks unauthenticated, with `build_sha` absent.
  - `GET https://ledgersg-api.jesspete.shop/api/v1/nonexistent-audit-probe-xyz/` → `404` Django `DEBUG=True` HTML exposing URLconf routes.
  - `GET https://ledgersg-api.jesspete.shop/admin/login/` → `200` Django admin login page.
  - `POST /api/v1/auth/login/` → `refresh_token` (`HttpOnly`, `SameSite=Lax`, `Secure=False`) and `session_hint` (`Domain=.jesspete.shop`, `Secure=False`).
  - `POST /api/v1/auth/webauthn/passwordless/begin/` → `public_key.rpId = "localhost"` (passkeys unusable on `ledgersg.jesspete.shop`).
  - `GET https://ledgersg.jesspete.shop/login/` → Next.js Turbopack dev chunks (`'unsafe-eval' 'unsafe-inline'` in CSP).
  - `GET /api/v1/auth/mfa/` → `{"enabled":false,"pending":false}` on shared Owner `demo@ledgersg.sg` whose password is published in `docs/z_sandbox_sanity_check.py:59`.
- **Impact:** Expanded attack surface, route/health metadata disclosure, broken passkey origin binding, and cleartext cookie risk outside TLS.
- **Recommended Fix:** Serve `config.settings.production` + `npm run build:server && npm run start:prod` behind Cloudflare Access for any non-synthetic deployment; set `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, and `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` on the mirror if kept running.
- **Confidence:** **Verified**.

#### H-02 — InvoiceNow Coverage Still Uses F5 Tax-Point Basis, Lacks Phased Applicability Cohorts, Maps `ME` to `ZERO_RATED`, and Reports Reverse-Charge Purchases as `STANDARD_RATED`/`PENDING`
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:248-346, 397-429`.
- **Description:** Three registered IRAS InvoiceNow statutory alignment gaps remain open:
  1. `build_coverage_ledger()` and staleness checks select documents via `COALESCE(tax_point_date, issue_date)` (F5 time-of-supply basis) rather than IRAS's InvoiceNow transaction-date rule (document issuance date for invoiced supplies; issuance or posting date for purchases).
  2. No per-organisation effective-dated applicability cohort (`2025–2031` voluntary/compulsory phases, overseas/RC-only entity exemptions) gates `OVERDUE_NEVER_SUBMITTED`.
  3. Reverse-charge purchases (`IMPORTED_SERVICE` + `RS`), deemed supplies, exempt financial/DPT supplies, and import permits are not routed to `NOT_REQUIRED` / `EXCLUDED`, and `ME` (Major Exporter Scheme GST-suspended import) maps to `ZR` (`ZERO_RATED`) at line 250.
- **Evidence (`Verified` live & at source):** In live `E04c`, an approved `PURCHASE_INVOICE` (`supply_class="IMPORTED_SERVICE"`, tax code `RS`, `S$500.00`) materialised in `GET /peppol/invoice-now-coverage/` with `supply_type="STANDARD_RATED"` and `submission_status="PENDING"`.
- **Impact:** Early payments can misassign invoices across InvoiceNow quarters; non-mandated entities and excluded RC transactions can be flagged as overdue/reportable.
- **Recommended Fix:** Obtain tax-owner ADR sign-off; decouple `coverage_transaction_date` from F5 `tax_point_date`; implement org-level applicability cohort + transaction-level `NOT_REQUIRED` statutory exclusion rules; confirm `ME` treatment.
- **Confidence:** **Verified**.

#### H-03 — `apps/web` Carries 2 High-Severity `npm audit` Vulnerabilities (`es-toolkit` Production, `parse5` Dev)
- **Location:** `apps/web/package-lock.json`.
- **Description:** `npm audit` fails with 2 high-severity advisories, 1 of which affects runtime production dependencies (`es-toolkit >=1.26.0 <1.53.1`, GHSA-mc5p-3gj7-h877: `compat` `template` injection) and 1 affects dev dependencies (`parse5 7.0.0 - 8.1.0`, GHSA-wp8c-jm64-5g84: DoS).
- **Evidence (`Verified` locally):** `cd apps/web && npm audit` exited `1` (2 high); `npm audit --omit=dev` exited `1` (1 high: `es-toolkit`).
- **Recommended Fix:** Run `npm audit fix` to upgrade `es-toolkit >= 1.53.1` and `parse5 > 8.1.0`, commit `package-lock.json`, and re-run `typecheck`, `build:server`, and `vitest`.
- **Confidence:** **Verified**.

---

### Medium Findings

- **M-01 — `_journal_cash_magnitude()` Does Not Net Opposing Bank Legs and Executes N+1 `BankAccount` Query (`return_service.py:5052-5074`, `Verified` at source):** `cash_gl_ids` is queried inside `_journal_cash_magnitude(a)` per linked journal allocation, and sums only the matching directional leg (`base_credit` for `PAYMENT`, `base_debit` for `REFUND`). An internal inter-bank transfer (Credit Bank A `100`, Debit Bank B `100`) yields `100.00` eligible cash instead of `0.00`. *Fix:* Hoist `cash_gl_ids` once above the loop and compute signed net cash across all cash GL legs, rejecting zero-net internal transfers.
- **M-02 — `scripts/apply_p243_rung.py:171` Asserts Stale Census `{"45/150", "48/157"}` Against `v1.2.97+` (`48/158`) (`Verified` at source):** Since P285 (`v1.2.97`) added `rls_delete_invoicenow_coverage`, live census is `48/158`. Running `apply_p243_rung.py` executes `_extract(sql)` and then exits `1` on `CENSUS DRIFT`. Pre-P244 scripts (`apply_p228..p242`) also retain hardcoded `/home/z/...` `PSQL` paths without `_rung_pre_flight`. *Fix:* Add `"48/158"` (or adopt `_rung_pre_flight` skip when ahead) and remove hardcoded paths.
- **M-03 — Coverage Position Reads Remain Unpaginated (`peppol/views.py:378-426`, `coverage_service.py:1566-1756`, `Reasoned`):** All `ACTIVE` coverage rows for a return are materialised and returned in one JSON array. Benchmarked up to 10k docs (`3.67s`, P283), but unbounded for high-volume (>50k docs/period) periods.
- **M-04 — Dashboard Rolling 12-Month Sales Indicator (`gst_threshold_basis: rolling_sales_non_statutory`) Is Not Statutory Registration Verdict (`reporting/services/dashboard_service.py`, `Verified` live in E08):** UI and API label it honestly as non-statutory (`Rolling 12-month sales`), but automated IRAS calendar-year retrospective + prospective S$1M threshold monitoring remains unimplemented pending tax-owner ruling.
- **M-05 — Populated Multi-Rung Held-Volume Upgrade Parity Unverified Locally (`Unverifiable`):** Although P285–P295 fixed the `apply_p274`/`p275` omissions, `apply_p279` clobber, `_stamp_schema_rung` fail-open masking, and `_rung_pre_flight` adoption, a populated `v1.2.89 → v1.2.101` rehearsal with catalog definition diff (`pg_proc`, `pg_constraint`, `pg_policies`, ACLs) and `ledgersg_app` negative probes could not be executed in this sandbox (no PG 17).
- **M-06 — `main` Branch Protection Absent & Recent Mirror Commit Hygiene (`git log`, `Verified` at source):** Commits `a475d0c4`–`2a09a999` landed directly on `main` without PR gating, temporarily introducing a fresh-load-breaking `GRANT SELECT` on `core.app_user` (`a475d0c4`, reverted in `4862665f`), a binary archive (`docs/z_sandbox_external_url_env_fix.gz`), raw transcript logs (`docs/z_sandbox_auto-logout_fix.md`), and the Docker Hub PAT (`C-01`). *Fix:* Enable GitHub branch protection requiring PR review and CI pass (`typecheck`, `build:server`, backend `pytest`, fresh-load schema gate).
- **M-07 — Registered S-L2 Replay-Sweep Residual & Step-Up `sid` Truthiness Asymmetry (`auth_service.py`, `mfa_service.py:1027`, `Reasoned`):** S-L2 uses a bounded 3-pass post-sweep re-check without an advisory lock; `mfa_service.step_up()` checks `if not sid:` while `auth_service` aligned to `sid is not None` (fail-closed today since platform mints `uuid4().hex` strings).

### Low & Informational Findings

- **L-01 — Live Demo Data Hygiene (`Verified` live):** `demo@ledgersg.sg` currently holds 6 duplicate active `Demo Tenant Two` organisations (from repeated `z_sandbox_sanity_check.py` runs), and `Demo Organisation` has `gst_registered=True` with `gst_registration_regime='NONE'` and `0` GST returns.
- **L-02 — Vitest Stderr Warnings (`Verified` locally):** `banking` dialog tests emit Radix `Missing Description or aria-describedby={undefined} for {DialogContent}` warnings and `dashboard-truth.test.tsx` emits a React `Each child in a list should have a unique "key" prop` warning inside `DashboardClient`.
- **L-03 — Operational/Config `ON DELETE CASCADE` FKs (`Verified` at source):** 20 non-statutory/config tables (including `banking.bank_account`, `banking.bank_transaction`, `core.organisation_setting`, `gst.reminder_delivery`) still cascade on `core.organisation` delete (unreached in normal app flows since org retirement is soft-deactivation).
- **I-01 — Statutory & Verification Boundaries (`Verified`):** Local `FILED`, `iras_confirmation`, `is_configured`, and `DELIVERED` states do not prove IRAS myTax receipt or C5 accreditation. Backend `pytest` (`5,113`), `mypy`, `ruff`, `rls_smoke`, and `Playwright` (`86`) require Python 3.12+ / PG 17 / Chromium and were not executed here.

---

## 5. MFA & Authentication Deep Audit

Reviewed `apps/core/services/mfa_service.py`, `webauthn_service.py`, `auth_service.py`, `apps/core/views/auth.py`, `_refresh_cookie.py`, and `common/middleware/tenant_context.py`, plus live probes `E02a`–`E02d`:

| Control | Status at HEAD `2a09a999` | Confidence |
|---|---|---|
| **Mid-flight factor disappearance (`verify_login_code`)** | **Closed.** Raises typed `ValidationError(..., code="mfa_state_changed")` under `FOR UPDATE` lock (`mfa_service.py:905-920`). | **Verified at source** |
| **Refresh-token replay family revocation (`M-05`)** | **Closed.** Presenting a blacklisted refresh token triggers `_revoke_replayed_lineage()` (`auth_service.py:636-638`), blacklisting all outstanding tokens in the `sid` lineage and writing a `SessionRevoke` fence row (`REPLAY`) + `CRITICAL` audit row. Proven live in `E02c`: replaying old `R1` returned `401`, and the newest rotated `R1'` immediately failed `401` while independent session `S2` stayed `200`. | **Verified live** |
| **Per-session logout & `SessionRevoke` RLS fence** | **Closed.** `logout_user(..., caller_id=...)` enforces `refresh_not_owned` (`401`) before any blacklist/fence write (`P295/E1`), writes `SessionRevoke`, and immediately blocks `S2`'s access token (`401` in `E02d`). | **Verified live** |
| **Deactivated organisation chokepoint (`M-04`)** | **Closed.** `TenantContextMiddleware` (`tenant_context.py:208-233`) refuses non-safe methods on `is_active=False` orgs with `403 organisation_inactive`, while allowing safe-method audit reads (`200`), and `set_default_org_view` refuses inactive targets (`403`, `E03c`). | **Verified live** |
| **One-default-organisation invariant (`F-M01`)** | **Closed.** `_assign_owner_role` demotes prior defaults before insert (`P285/C3` + `P286/A` GUC restore) and `uq_user_organisation_one_default` (`v1.2.98`) enforces it at the DB. Proven live in `E03b`: `is_default_count == 1` across 7 orgs. | **Verified live** |
| **Login no-enumeration & `alg=none` rejection** | **Pass.** Wrong password & unknown email return identical `401 invalid_credentials` (`E02a`); `alg=none` JWT returns `401` (`E02b`). | **Verified live** |
| **WebAuthn passkey RP binding on live mirror** | **Broken on mirror (`H-01`).** `passwordless/begin` returns `rpId: "localhost"` instead of `ledgersg.jesspete.shop`. | **Verified live** |
| **HS256 Signing Root on live mirror** | **Critical risk (`C-02`).** Live tokens verify against published `Z_SANDBOX_SECRET_KEY`. | **Verified live** |

---

## 6. GST F5/F7/F8, Settlement & InvoiceNow Compliance Audit

- **GST F5 Arithmetic, Credit-Note Netting, IRAS Reg 11, BCRS, & `OS`/`NA` Compute (`Verified live`):**
  - `>S$1,000` SR invoice without customer address creates as `DRAFT` (`201`) and refuses issuance at `approve/` (`400`, `E04a`).
  - BCRS deposit lines (`is_bcrs_deposit: true`) are guarded against posting to `REVENUE` accounts (enforcing liability `2510`, observed live `400` refusal), excluded from F5 Boxes 1/6, and classified `STANDARD_RATED` in InvoiceNow coverage (`E04c`, closing `F-H06`).
  - `OS` (`300.00`), `NA` (`50.00`), `SR` (`1000.00`), `CN` (`-200.00`), `SR+ZR` mixed (`100.00 + 100.00`), and `RC` (`500.00`) compute F5 cleanly (`200`): `Box 1 = 1400.0000`, `Box 2 = 100.0000`, `Box 6 = 126.0000`, `Box 8 = 81.0000`, `Box 14 = 500.0000` (`E04b`).
- **Two-Way Coverage Lifecycle, Boundary Validation, & `ledgersg_app` `FORCE RLS` Deletion (`Verified live`):**
  - Voiding `NA` invoice flagged `extra_source_rows = 1`, and F5 recompute deleted the stale source row under `ledgersg_app` `FORCE RLS`, restoring `extra_source_rows = 0` (`E04d`, closing `2026-12-21_5` H-04).
  - `CoverageDeclarationBoundarySerializer` rejected unknown key `documentdate` (`400 coverage_unknown_field`), non-scalar `counterparty_name` dict (`400 coverage_invalid_field_type`), and `NUMERIC(19,4)` overflow (`400 coverage_invalid_amount`) (`E05a`).
  - Manual supersession (`200`), `ACTIVE`-scoped evidence upgrade (`200`), `LATE_SUBMITTED` + `TIMING_UNKNOWN` inclusion in `totals.submitted` (`primary_sum == len(rows) == 8`, `E05b`), early-filing SGT `effective_deadline` projection (`2026-12-31 → 2026-12-24`, `E06b`), and Peppol `PATCH → GET → PATCH` preservation of `access_point_url` / `access_point_legal_entity_id` (`E07`) all passed live.
- **Settlement Ledger (`Verified live` + `Reasoned`):**
  - Pre-filing settlement on `COMPUTED` return refused cleanly (`400 validation_error`, `E06a`).
  - `PAYMENT + excess PAYMENT + REFUND` netted to `SETTLED` (`allocated=81.00`, `outstanding=0.00`), altered replay refused (`400 idempotency_payload_mismatch`), and non-cash journal link refused (`400 cash_evidence_journal_no_cash_leg`) (`E06c`).
  - Open residual: `_journal_cash_magnitude()` inter-bank transfer netting + N+1 `cash_gl_ids` query (`M-01`).
- **Open Statutory InvoiceNow Gaps (`H-02`):** Tax-point period basis, missing phased mandate cohorts (`2025–2031`), `ME → ZERO_RATED`, and `RS` RC purchases reported as `STANDARD_RATED`/`PENDING` (`E04c`).

---

## 7. Reconciliation Matrix — Previous Six Audit Reports (`2026-12-21_1.md` – `2026-12-21_6.md`)

All findings from the six December 21 reports (written against P284 / `v1.2.96`) audited against current HEAD `2a09a999` (`v1.2.101`):

| Prior Finding & Reports | Current Disposition | Evidence at HEAD `2a09a999` |
|---|---|---|
| **Incomplete retention archive (`_1` LSG31-C01, `_6` C02)** | **RESOLVED** | P285/D1–D4 (`archive_version=2`, all 21 boxes + declarations + full child maps + field-census drift gate); P287/P288 two-phase staging + `--verify`; P295 `v1.2.101` (`Verified at source`). |
| **`tsc --noEmit` & `next build` fail on `coverage-dialog-review.test.tsx` (`_1` H03, `_4` F-C02, `_5` H-02, `_6` H04)** | **RESOLVED** | P285/A1 fixed props; `npm run typecheck`, `npm run lint`, `npm run build:server` all exit `0` (`Verified locally`). |
| **`InvoiceNowSettingsCard` silent AP credential wipe (`_4` F-H03, `_5` M-03, `_6` H07)** | **RESOLVED** | P285/B1 returns `access_point_url` & `access_point_legal_entity_id` on GET (`Verified live` E07). |
| **`LATE_SUBMITTED` / `TIMING_UNKNOWN` omitted from `totals` (`_2` GST-03, `_4` F-H04, `_5` M-08, `_6` H08)** | **RESOLVED** | P285/B2 counts both in `totals.submitted` + additive disclosure counters (`Verified live` E05b: `primary_sum == len(rows)`). |
| **`CoverageDialog` green all-clear over `review_required` & stored deadline (`_2` UI-01, `_4` F-H05/F-M05, `_5` M-08, `_6` M01)** | **RESOLVED** | P285/A2–A3 violet review banner gates before all-clear; renders `effective_deadline ?? deadline` (`Verified at source` + API E06b). |
| **BCRS deposits classify `MIXED_REVIEW_REQUIRED` (`_4` F-H06, `_6` M02)** | **RESOLVED** | P285/B3 skips `is_bcrs_deposit` in `_component_amounts()` (`Verified live` E04c: `STANDARD_RATED`). |
| **Missing RLS `DELETE` policy on `gst.invoicenow_coverage_document` + 6 auth tables (`_5` H-04)** | **RESOLVED** | P285/E2 `v1.2.97` (`rls_delete_invoicenow_coverage` `Verified live` E04d); P286/D1 revokes DELETE on 6 auth tables. |
| **Unauthenticated GUC retention tamper switch & role gap (`_5` M-01, M-02)** | **RESOLVED at schema** | `v1.2.97` provisions `ledgersg_retention`, gates triggers on `pg_has_role(..., 'ledgersg_retention', 'member')` + SGT date + floor/hold on child guards (`Verified at source`). |
| **Archive write vs DB rollback divergence (`_2` DB-03, `_6` M06)** | **RESOLVED** | P287/P288 fsynced `.staging`, `FOR UPDATE`, digest re-check, post-commit `os.link`, `--verify` recovery, `v1.2.101` index (`Verified at source`). |
| **Refresh replay does not revoke `sid` family (`_5` M-05)** | **RESOLVED** | P285/C1 `_revoke_replayed_lineage()` (`Verified live` E02c). |
| **Deactivated org reachable for writes / default claim (`_5` M-04)** | **RESOLVED** | P285/C2 middleware `403 organisation_inactive` + P286/A `set-default-org` refusal (`Verified live` E03c). |
| **Multiple `is_default=True` orgs per user (`_4` F-M01, `_6` M05)** | **RESOLVED** | P285/C3 demotion + `v1.2.98` `uq_user_organisation_one_default` (`Verified live` E03b). |
| **Unprotected raw coverage POST dicts (`_4` F-L02, `_6` L01)** | **RESOLVED** | P286/F1 `Coverage*BoundarySerializer` (`Verified live` E05a). |
| **`supersede_declaration` row lock & `ACTIVE` filter (`_4` F-M03/F-M04, `_6` M03/M04)** | **RESOLVED** | `select_for_update()`, `critical=True`, `declaration_status="ACTIVE"` (`Verified at source` + live E05b). |
| **`DB-01`/`DB-02`/`H01–H03`: missing `p274`/`p275`, `p279` clobber, false-success stamp (`_1` H05, `_2` DB-01/02/OPS-02, `_4` F-H07/F-M06, `_6` H01–H03)** | **RESOLVED at source / PARTIAL (`M-02`, `M-05`)** | `apply_p274`/`p275` shipped; `_stamp_schema_rung` + `_rung_pre_flight` fail-closed on `p244..p295`; `apply_p243` census `48/157` drift (`M-02`) & dynamic populated rehearsal (`M-05`) remain. |
| **Dashboard `gst_payable` 0.00 vs unfiled computed (`_5` L-03), settlement File F5 link (`_3` M02), doc drift (`_1` M02, `_2` DOC-01, `_5` L-02)** | **RESOLVED** | `unfiled_gst_liability` (`Verified live` E08), `settlement-dialog.tsx` link, `AUDIT_INDEX.md` + manifest pins (`p233/g7`). |
| **`journal.entry` & `banking.payment` org FKs (`_5` L-01)** | **RESOLVED** | `journal.entry` RESTRICT (`v1.2.98`), `banking.payment` RESTRICT (`v1.2.100`). |
| **Vitest unhandled `window` rejection & Radix warnings (`_4` F-M02, `_6` L02)** | **PARTIAL (`L-02`)** | Vitest exits `0` `1,392/1,392`; Radix `Missing Description` warnings remain in `banking` tests. |
| **Repo-published JWT fallback & public dev posture (`_1` C02/H04, `_3` C01/L01/02, `_4` F-C01/H01, `_5` C-01/H-01, `_6` C01/H09)** | **STILL OPEN (`C-02`, `H-01`)** | Verified live on mirror (`E01a–e`, offline HMAC match). |
| **InvoiceNow tax-point basis, applicability cohort, `ME`/RC exclusions (`_1` H01/02, `_2` GST-01/02, `_3` H01/02, `_4` F-H02, `_5` H-03, `_6` H05/06)** | **STILL OPEN (`H-02`)** | Verified live (`E04c` RC `STANDARD_RATED`/`PENDING`) & at source. |
| **Two-bank transfer net cash (`_2` FIN-01, `_6` M07), scale >10k (`_2` OPS-01, `_3` M03, `_6` M08), turnover (`_1` M01, `_5` M-05), branch protection (`_1` M03, `_5` M-07, `_6` M10)** | **STILL OPEN (`M-01`, `M-03`, `M-04`, `M-06`)** | Confirmed at source / live. |

---

## 8. Executed Verification Ledger

### 8.1 Local Repository, Schema & Frontend Gates (`2a09a999`)

| Check | Command / Scope | Observed Result | Confidence |
|---|---|---|---|
| **Git History & Diff** | `git clone`, `git diff b0483df3..HEAD`, `git show a475d0c4 4862665f f4fed97b 1a3355ad 2a09a999` | PR-2 broken `GRANT` (`a475d0c4`) cleanly reverted (`4862665f`); Docker Hub PAT found in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:711-713` (`C-01`). | **Verified** |
| **Schema Static Scan** | Python scan of `apps/backend/database_schema.sql` (`13,965` lines) | Top/bottom banners `1.2.101`; `10` × `50`-word `chk_event_log_action` blocks (`0` missing commas); `42` functions scanned (`0` `SECURITY DEFINER` missing `search_path`); `ledgersg_app` created before all grants. | **Verified** |
| **Secret Scan** | Regex scan across `ledgersg/` (excluding `.git`/`node_modules`) | `2` Docker Hub PAT hits (`C-01`), `35` `Z_SANDBOX_SECRET_KEY` fallback hits (`C-02`), `5` `DemoPass123456!` hits (`H-01`). | **Verified** |
| **Python AST Scan** | Python `3.11.2` `ast.parse` on `243` backend `.py` files | `241/243` parsed (`2` Python 3.12 PEP-701 f-string files); `0` bare `except:`; `2` single-`pass` handlers (`mfa_reseal_devices.py:174`, `journal/serializers.py:161`). | **Verified** |
| **Web Typecheck (`tsc`)** | `cd apps/web && npm ci && npm run typecheck` | **PASS (exit 0)** — `TS2322` resolved. | **Verified** |
| **Web Lint (`eslint`)** | `cd apps/web && npm run lint` | **PASS (exit 0)** — 0 errors, 0 warnings. | **Verified** |
| **Web Production Build** | `cd apps/web && npm run build:server` | **PASS (exit 0)** — Next.js 16.4.6 standalone bundle compiled & typechecked cleanly. | **Verified** |
| **Web Security Audit** | `cd apps/web && npm audit` & `npm audit --omit=dev` | **FAIL (exit 1)** — `2` high (`es-toolkit`, `parse5`), `1` high prod (`es-toolkit`) (`H-03`). | **Verified** |
| **Web Unit Suite (`vitest`)** | `cd apps/web && npx vitest run --reporter=dot` | **PASS (exit 0)** — **`169` files / `1,392` passed** (stderr warnings noted in `L-02`). | **Verified** |
| **Backend `pytest` / `mypy` / `ruff` / PG 17 / Playwright** | Not executed locally | Sandbox lacks Python 3.12+, PG 17, Docker, Chromium (`I-01`). | **Unverifiable** |

### 8.2 Live Public Real-World E2E Matrix (`ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`)

*All mutating tests ran inside freshly minted disposable scratch organisations (`ZZ-AUDIT-E2E-*`), every one of which was soft-deleted (`DELETE /api/v1/{org_id}/` → `204`), verified absent from `GET /api/v1/organisations/`, and followed by `POST /api/v1/auth/logout/` (`200`). Zero writes touched `Demo Organisation`.*

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **E01a–g** | HTTPS/HTTP `/health/`, 404 DEBUG leak, `/admin/login/`, Web `/login/` headers & 13 app routes, CORS preflight | `/health/` `200` (unauthenticated detail exposed, `build_sha` absent); HTTP `200`; 404 exposes URLconf; `/admin/login/` `200`; Web routes `200`/`307` with HSTS & Turbopack dev CSP; CORS allows web origin, denies `attacker.invalid`; `session_hint` carries `Domain=.jesspete.shop`. | **Mixed (`H-01`)** |
| **E02a–d** | No-enumeration login, `alg=none` JWT, offline fallback HMAC, two-session refresh replay (`M-05`), `SessionRevoke` logout | Wrong pw / unknown email identical `401`; `alg=none` `401`; **HMAC matches `Z_SANDBOX_SECRET_KEY` (`C-02`)**; replay `R1` `401` revoked newest `R1'` (`401`) while `S2` stayed `200`; `S2` logout killed `S2` access token (`401`). | **Mixed (`C-02`; `M-05` & logout PASS)** |
| **E03a–c** | Foreign org `403`, create org one-default invariant (`v1.2.98`), deactivated org chokepoint | Foreign org `403 unauthorized_org_access`; `is_default_count=1`; deactivated org returned `403 organisation_inactive` on `POST` & `set-default-org`, `200` on `GET`. | **PASS** |
| **E04a–d** | Scratch Org B (`MONTHLY`): Reg 11 `>S$1k` approve gate, BCRS `2510` guard + `OS`/`NA`/`CN`/`SR+ZR`/`RS` F5 compute, coverage `STANDARD_RATED` BCRS, voided `NA` row delete under `FORCE RLS` | Reg 11 `draft=201 → approve=400`; F5 `200` (`Box 1=1400`, `Box 2=100`, `Box 6=126`, `Box 8=81`, `Box 14=500`); BCRS → `STANDARD_RATED` (`F-H06` fixed); Mixed → `components` present; RC `BILL` → `STANDARD_RATED`/`PENDING` (`H-02`); void rebuild `extra_before=1 → extra_after=0` (`H-04` fixed). | **Mixed (`H-02`; `F-H06`/`H-04` PASS)** |
| **E05a–b** | Boundary guards (`P286/F1`), overflow `400`, manual supersession, `ACTIVE` evidence upgrade, `LATE_SUBMITTED` & `TIMING_UNKNOWN` totals | Unknown key `400 coverage_unknown_field`; non-scalar `400 coverage_invalid_field_type`; overflow `400 coverage_invalid_amount`; supersede `200`; evidence upgrade `200`; `submitted=3`, `late_submitted=1`, `timing_unknown=1`, `primary_sum=8 == rows=8` (`F-H04` fixed). | **PASS** |
| **E06a–c** | Pre-filing settlement refusal, early SGT filing `effective_deadline`, `PAYMENT+REFUND` math, idempotency mismatch, non-cash JE refusal | `COMPUTED` settlement `400 validation_error`; early file `200` projected `effective_deadline=2026-12-24` vs stored `2026-12-31`; `PAYMENT+REFUND` → `SETTLED` (`allocated=81.00`, `outstanding=0.00`), mismatch `400 idempotency_payload_mismatch`, non-cash JE `400 cash_evidence_journal_no_cash_leg`. | **PASS** |
| **E07** | Peppol settings `PATCH → GET → PATCH` round-trip | `GET` returned `access_point_url` & `access_point_legal_entity_id`, hid `api_key`, second `PATCH` preserved `is_configured=True` (`F-H03` fixed). | **PASS** |
| **E08** | Dashboard metrics (`unfiled_gst_liability`), alerts, Trial Balance (`Demo Organisation` + scratch), P&L, Balance Sheet, Aged AR | `dm=200` (`unfiled_gst_liability` present, `basis=rolling_sales_non_statutory`); `Demo Organisation` TB `totals.balanced=True` (`10868.0000` == `10868.0000`, `20` GL lines); P&L/BS/Aged AR `200`. | **PASS** |
| **E09** | WebAuthn `passwordless/begin` probe + full scratch org & session cleanup | `rpId="localhost"` (`H-01`); all `ZZ-AUDIT-*` scratch orgs deleted (`zz_remaining=[]`); all test sessions logged out (`200`). | **PASS (Cleanup)** |

---

## 9. Prioritized Remediation Roadmap & Verification Commands

1. **P0 — Immediate Secret Revocation & Mirror Containment (`C-01`, `C-02`, `H-01`):**
   - Revoke the committed Docker Hub PAT (`dckr_pat_...`) immediately on Docker Hub and scrub it from `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`.
   - Gate `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop` behind Cloudflare Access, rotate `SECRET_KEY` / encryption keys / demo credentials, and set `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_WEBAUTHN_RP_ID`, and `Z_SANDBOX_WEBAUTHN_ORIGIN` (or cut over to `config.settings.production` + `next build && next start`).
2. **P0 — Frontend Dependency Patch (`H-03`):**
   - Run `cd apps/web && npm audit fix` to resolve `es-toolkit` and `parse5` high-severity advisories, then re-verify `typecheck`, `lint`, `build:server`, and `vitest`.
3. **P1 — Regulatory InvoiceNow Alignment (`H-02`, `M-04`):**
   - Obtain tax-owner ADR sign-off; separate `coverage_transaction_date` from F5 `tax_point_date`; implement org applicability cohorts (`2025–2031`) + `NOT_REQUIRED` exclusions for reverse-charge/deemed/exempt-financial/import-permit rows; clarify `ME` classification and statutory turnover monitoring.
4. **P1 — Settlement Netting, Rung & Governance Hardening (`M-01`, `M-02`, `M-05`, `M-06`):**
   - Hoist `cash_gl_ids` and net opposing bank legs in `_journal_cash_magnitude()`; update `apply_p243_rung.py` census to accept `48/158`; enable GitHub branch protection on `main`; execute a populated `v1.2.89 → v1.2.101` upgrade rehearsal on PG 17.
5. **P2 — Hygiene & Scale (`M-03`, `L-01`, `L-02`):**
   - Paginate `coverage_position` for >10k-doc periods; clean up duplicate `Demo Tenant Two` orgs on the mirror; add `DialogDescription` / unique `key` fixes to clear remaining Vitest stderr warnings.

```bash
# Exact verification commands for an operator host with Python 3.12+ / PG 17 / Docker:
cd apps/web && npm audit --omit=dev && npm run typecheck && npm run lint && npm run build:server && npx vitest run
bash docker/run_z_sandbox_tests.sh   # expects backend 5113, web 1392, e2e 86, census 48/158
```
