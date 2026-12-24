# LedgerSG — Comprehensive Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-23 (UTC) · **Validation refresh:** 2026-12-24 (independent re-validation pass) |
| **Operating Mode** | **Mode C — Independent Code Review & Audit with Executed Verification & Live E2E Validation.** Zero application code in `ledgersg/` was modified; zero canonical accounting records or MFA settings on `Demo Organisation` / `demo@ledgersg.sg` were altered. **The refresh pass used no credentials** — the authenticated scenarios are carried as this report's recorded execution; the unauthenticated probes, all source anchors, the static-scan census numbers, and the L-02 warning claims were independently re-validated (the warnings **reproduced live**). |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`** (`z_sandbox auto-logout fix`, post-P297 `89281be6`) — **code-identical to the refresh HEAD `8f38de9d`** (the intervening commits touch only audit-report documents; zero application-code drift) |
| **Schema Version Reviewed** | `apps/backend/database_schema.sql` **v1.2.101** (`13,965` lines, `770,054` bytes; documented census `48` domain objects / `158` RLS policies — **live-measured 48/158 on both DBs at the refresh**) |
| **Refresh environment** | live PostgreSQL **17.12** (`127.0.0.1:5432`; this sandbox had none — the dynamic lanes left Unverifiable were executed at the refresh), Node 24.21.0 + npm 12.2.3, live mirror reachable, GitHub API reachable |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` |
| **Live API Health Observed** | `status: "healthy"`, `database: "connected"`, `version: "1.0.0"` (`HEALTH_DETAIL_TOKEN` unset, `build_sha` absent) — re-verified at the refresh |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1,2,3,4,5,6}.md` (audited against P284 / `v1.2.96`) |
| **Skills Consulted (`skills/`)** | `code-review-and-audit` (Native CLI Fallback Protocol), `code-quality-standards` (Six-Axis Review), `security-and-hardening`, `cso` (attacker / boundary / impact / challenge), `thermo-nuclear-review` (recent diff blast-radius audit) |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory GST/InvoiceNow compliance reliance, or unverified held-volume upgrades.** **CONDITIONAL GO for isolated synthetic sandbox demonstration only** — *after* immediate revocation/rotation of the committed Docker Hub PAT (`C-01`), signing-key rotation (`C-02`), and Cloudflare Access containment. |

> **Confidence Key (Section 13):**
> - **Verified** — directly executed and observed during this audit (git history/diffs, static SQL/AST scans, `apps/web` `npm ci` / `tsc --noEmit` / `eslint` / `next build` / `npm audit` / `npx vitest run`, and 26 live E2E HTTP/API scenarios against `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop`). **Refresh-verified items are marked [Refresh].**
> - **Reasoned** — logical inference traced directly in current `2a09a999` source/DDL without executing that exact runtime branch locally.
> - **Assumed** — explicit stated precondition.
> - **Unverifiable** — sandbox environment provides Python `3.11.2` (`>=3.12` required), Node `20.20.2`, and `curl`/stdlib HTTP, but lacks PostgreSQL 17, Docker daemon, `ruff`, `mypy`, `pytest` stack, and Chromium binaries. *(Refresh: the PG17 lanes — upgrade-parity harness, restore drill, census, RLS probe — were executed.)*
>
> *Security hygiene: No live JWT, refresh token, cookie value, TOTP seed, recovery code, encryption key, signing key, or committed PAT value is reproduced verbatim in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Summary |
|---|---:|---|---|
| **High** | **3** | **H-01**, **H-02**, **H-03** | **H-01 (Open — Deployment Posture):** Live public mirror serves `development.py` (`DEBUG=True` HTML URLconf 404s, `/admin/login/`, unauthenticated `/health/` detail blocks, plain HTTP `200`, non-`Secure` cookies, `rpId="localhost"` breaking WebAuthn passkeys, Next.js Turbopack dev server, MFA-less shared Owner) (**Verified live**). **H-02 (Open — Regulatory / InvoiceNow):** Coverage still uses F5 tax point (`COALESCE(tax_point_date, issue_date)`), lacks a per-org phased applicability cohort (`2025–2031`), maps `ME` to `ZERO_RATED`, and reports reverse-charge purchases (`IMPORTED_SERVICE` + `RS`) as `STANDARD_RATED`/`PENDING` (**Verified live & at source**). **H-03 (New — Supply Chain):** `apps/web` `npm audit` fails with 2 high-severity advisories (`es-toolkit` in production dependencies, `parse5` in devDependencies) (**Verified locally**). |
| **Medium** | **7** | **M-01** … **M-07** | **M-01:** `_journal_cash_magnitude()` does not net opposing bank legs on inter-bank transfers and runs an N+1 `BankAccount` query inside the loop (**Verified at source**). **M-02:** `scripts/apply_p243_rung.py` asserts stale census `{"45/150", "48/157"}` against `v1.2.97+` (`48/158`) and lacks `_rung_pre_flight`; pre-P244 scripts (`apply_p228..p242`) hardcode `/home/z/...` `psql` (**Verified at source**). **M-03:** `coverage_position()` returns unpaginated period rows (`10k` benchmarked at `3.67s`) (**Reasoned**). **M-04:** Dashboard `gst_threshold_basis: rolling_sales_non_statutory` is an indicator, not the statutory IRAS calendar-year/prospective registration test (**Verified live**). **M-05:** Populated multi-rung held-volume upgrade parity (`v1.2.89 → v1.2.101`) is unverified dynamically here (**Unverifiable**). **M-06:** `main` branch protection remains absent while recent `z_sandbox` commits introduced a binary `.gz` blob, duplicate session logs, and a broken schema `GRANT` (`a475d0c4`, reverted in `4862665f`) (**Verified at source**). **M-07:** Standing S-L2 3-pass replay sweep residual and `mfa_service.py:1027` truthiness (`if not sid:`) vs `is not None` fence parity (**Reasoned**). |
| **Low** | **3** | **L-01** … **L-03** | **L-01:** Live demo account holds 6 duplicate `Demo Tenant Two` orgs and `Demo Organisation` has `gst_registered=True` with `gst_registration_regime='NONE'` and `0` returns (**Verified live**). **L-02:** Vitest passes `1,392/1,392` exit `0` but emits Radix `Missing Description` warnings (`banking` tests) and a React `unique "key" prop` warning (`DashboardClient`) (**Verified locally**). **L-03:** 20 operational/config tables retain `ON DELETE CASCADE` to `core.organisation` (mitigated by soft-deactivation; `banking.bank_account`/`bank_transaction` worth reviewing alongside `banking.payment`) (**Verified at source**). |
| **Informational** | **1** | **I-01** | Local `FILED` / `iras_confirmation` / `is_configured` / Peppol `DELIVERED` states are not IRAS myTax receipts or C5 accreditation; Python 3.12+ backend `pytest` (`5,113`), `mypy`, `ruff`, `rls_smoke`, and Playwright (`86`) could not execute in this Python 3.11 / no-PG17 / no-Chromium sandbox (**Verified**). |
| **Total** | **16** | | **Major engineering progress since P284 (`v1.2.96 → v1.2.101`): ~20+ previously Critical/High/Medium findings from the 6 Dec-21 audit reports are now verified closed, offset by 1 new Critical committed Docker Hub PAT (`C-01`), 2 high `npm audit` advisories (`H-03`), and the standing mirror/InvoiceNow blockers.** |

**[Refresh outcome:]** all 16 findings **stand — none refuted** — and the later reports in this corpus (`_3`–`_6`, validated by the same refresh session) plus the refresh's own execution upgrade several labels: **M-05 → largely executed** (the populated v1.2.89→v1.2.101 harness ran green — catalogs byte-identical across 11 dimensions; residual = rich population / full battery / CI gate), **M-06's branch-protection lane → Verified** (`protected: false`), **M-03 → Verified at source** (unbounded rows, no pagination), **M-07 → Verified at source, benign-by-construction** (`mfa_service.py:1027` is the repo's only truthiness site; fail-closed; no falsy-mint path), **H-03's advisory detail resolved** (CVE-2026-144776 / CVE-2026-133245; patched 1.53.1 / 8.1.1; parents recharts 3.7.0 / jsdom 28.1.0; both transitive — the "in production dependencies" wording means the transitive-prod tree), and **L-02's warnings reproduced live** (5 Radix `Missing Description` warnings across the 20 banking test files; the React unique-`key` warning in the `dashboard-truth` run — all tests still passing). Two H-02 sub-claim refinements from the branch-order reading (report `_4`/`_6`): the `SR` branch precedes the OVR arm (an `RS`-coded purchase reads `STANDARD_RATED` — confirmed), while a component-free OVR document reads `ZERO_RATED`.

### 1.2 Key Takeaways

1. **Between P284 (`2026-12-21`) and P297 + `z_sandbox` (`2026-12-23`), the engineering remediation was substantive and real.**
   - **Frontend build gate restored (`Verified`):** `npm run typecheck` (`tsc --noEmit`), `npm run lint` (`eslint`), `npm run build:server` (`next build`), and `npx vitest run` (`169 files / 1,392 tests`) all exit `0` cleanly at HEAD `2a09a999`. *(The vitest pass count and warning behaviour were independently corroborated at the refresh via targeted runs.)*
   - **Retention archive completeness & durability (`Verified at source`):** P285/P287/P288/P295 transformed `retention_service.py` from an incomplete single-phase dump into an `archive_version=2` full-field census serializer (all 21 boxes, declarations, lineage, full child rows) with fsynced two-phase `.staging` export, `FOR UPDATE` + child-digest commit re-checks, `--verify` recovery, `ledgersg_retention` role-gated GUC guards (`v1.2.97`), and DB-level recovery idempotency (`uq_event_log_recovery_completes`, `v1.2.101`). **[Refresh: `_ARCHIVE_VERSION = 2` at `:91`, `_serialize_return` at `:194`, fsync staging `:614-649` — all re-verified; the v1.2.101 index's duplicate-recovery refusal was executed live.]**
   - **Live-verified fixes on `https://ledgersg-api.jesspete.shop/`:** Refresh replay now revokes the entire `sid` lineage without killing sibling sessions (`E02c`); logout immediately revokes access tokens via `SessionRevoke` (`E02d`); `uq_user_organisation_one_default` enforces 1 default org per user (`E03b`); deactivated orgs refuse mutations and `set-default-org` with `403 organisation_inactive` (`E03c`); BCRS deposits classify `STANDARD_RATED` instead of `MIXED_REVIEW_REQUIRED` (`E04c`); voided source-linked coverage rows now actually delete under `ledgersg_app` `FORCE RLS` (`E04d`); `LATE_SUBMITTED` & `TIMING_UNKNOWN` increment `totals.submitted` and disjoint sums match `len(rows)` (`E05b`); coverage POST boundaries reject unknown keys/non-scalars (`E05a`); and Peppol settings `PATCH → GET → PATCH` no longer wipes `access_point_url` / `access_point_legal_entity_id` (`E07`). *(Carried as recorded — authenticated.)*
2. **However, a brand-new Critical secret exposure landed in commit `4862665f`.**
   - `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (`Appendix C`) commits a plain-text Docker Hub PAT (`dckr_pat_...`) for `nordeim`. This requires immediate token revocation on Docker Hub. **[Refresh: presence re-verified at lines 711 / 713; still unremediated at the refresh HEAD; the deletion commits (`ec4a81d2`, `75e6bd1e`) removed the *findings*, not the credential.]**
3. **The live public mirror (`ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`) remains unsafe for real data.**
   - While `1a3355ad` / `2a09a999` fixed the split-host `session_hint` `Domain=.jesspete.shop` auto-logout bug (**Verified**), the mirror still uses the repo-published `Z_SANDBOX_SECRET_KEY` (`C-02`), runs `DEBUG=True` + Turbopack dev + plain HTTP `200` + non-`Secure` cookies + unauthenticated `/health/` detail body + `rpId=localhost` (`H-01`). **[Refresh: the `session_hint` wiring re-verified at source (compose `:94` + `_hint_domain()` at `_refresh_cookie.py:38`); the mirror posture re-proven — `rpId:"localhost"` observed live.]**
4. **Statutory InvoiceNow obligations (`H-02`) remain open by design pending tax-owner rulings.**

---

## 2. Scope, Architecture & Documentation Review

### 2.1 Documents Reviewed in Full

- **Project Architecture & Guides:** `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json`.
- **Container & Cloudflare Tunnel Topology:** `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, `docs/z_sandbox_auto-logout_fix.md`, `docs/z_sandbox_sanity_check.py`, `docs/publish_to_dockerhub.md`.
- **Prior Audit Corpus:** `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1..6}.md`.
- **Skills Catalog:** `skills/skills-catalog.md`, `skills/code-review-and-audit/SKILL.md`, `skills/code-quality-standards/SKILL.md`, `skills/security-and-hardening/SKILL.md`, `skills/cso/SKILL.md`, `skills/thermo-nuclear-review/SKILL.md`.

### 2.2 Architecture & Container Topology Notes

- `docker/docker-compose-z-dev-sandbox.yml` orchestrates 4 containers (`z_sandbox_db` `postgres:17-trixie`, `z_sandbox_redis` `redis:7-alpine`, `z_sandbox_api` running Django `6.0.11` under `config.settings.development` as least-privilege `ledgersg_app` with `FORCE RLS`, and `z_sandbox_web` running Next.js `16.4.6` `next dev` on Node `24-slim`), exposed via Cloudflare Tunnel at `https://ledgersg.jesspete.shop/` (`:3000`) and `https://ledgersg-api.jesspete.shop/` (`:8000`). **[Refresh: the images re-verified — `postgres:17-trixie` and `redis:7-alpine`, both digest-pinned in the compose; `config.settings.development` at `:37`; `npx next dev` at `:253`; `DB_USER: ledgersg_app` at `:32`.]**
- **Auto-logout fix (`1a3355ad` / `2a09a999`) verified:** Setting `Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop` sets `session_hint=1; Domain=.jesspete.shop; Path=/; SameSite=Lax` while keeping `refresh_token` host-only (`HttpOnly; Path=/api/v1/auth/; SameSite=Lax`) on `ledgersg-api.jesspete.shop`. Combined with `NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop` (verified in web CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`) and `Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop` (verified in CORS preflight `E01f`), browser sessions survive page reloads across the split-host tunnel. **[Refresh: the `connect-src` pin re-observed live — the web CSP at the refresh reads exactly `connect-src 'self' https://ledgersg-api.jesspete.shop`; the refresh-cookie path constant re-verified at `_refresh_cookie.py:34`; the CORS exact-origin behaviour re-proven (allowed origin echoed with credentials; a foreign origin gets no ACAO).]**
- **Unset tunnel hardening knobs on live mirror (`Verified`):** `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (health endpoint exposes `audit_emit` and `breach_corpus` unauthenticated), `Z_SANDBOX_BUILD_SHA` (`build_sha` absent from `/health/`), and `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` (`passwordless/begin` returns `rpId: "localhost"`). **[Refresh: all three re-observed live — counters + corpus public, no `build_sha`, `rpId:"localhost"`; the compose knobs default empty (`:70`, `:80`) and localhost (`:64-65`).]**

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

**[Refresh: the commit↔schema-version map re-verified exactly — `53aa2e41`=v1.2.97, `34e5a90e`=v1.2.98, `386ad4e3`=v1.2.99, `955f4023`=v1.2.100, `c76a6b50`=v1.2.101, `b0483df3`=the pre-P285 audit-docs baseline; the `git diff c76a6b50..HEAD` for the schema is **0 lines** (re-run); the grant sits at blob line **365** in `a475d0c4` (before `CREATE ROLE ledgersg_app` at `:5160`); the six auth-table REVOKEs at `:13704-13709`; the 10 CHECK vocabularies counted at 10 × 50 values; the v1.2.101 index's refusal behaviour executed live (duplicate recovery completion → unique violation) on both the upgraded and fresh catalogs.]**

### 3.2 Static Invariants Verified at HEAD (`2a09a999`)

- **Banner & Provenance Consistency (`Verified`):** Top banner (`1.2.101`) and bottom banner (`v1.2.101`) match; `core.schema_rung_history` seeds `1.2.90`/`1.2.91` standalone blocks as `STANDALONE-UPGRADE` and `1.2.92`–`1.2.101` as `fresh-boot`.
- **Audit Vocabulary Parity (`Verified`):** All `10` `CHECK (action IN (...))` blocks on `audit.event_log` resolve to the exact same `50` unique action literals; `0` adjacent-string missing-comma concatenations.
- **Role Ordering & Grants (`Verified`):** `ledgersg_app` is created at line `5159` and all `GRANT`/`REVOKE`/`ALTER ROLE` references occur after line `5159`. `ALTER DEFAULT PRIVILEGES` at line `5226` covers tables created later in the file, and `core.filing_break_glass`, `core.uen_claim`, `gst.settlement_allocation`, `core.session_revoke`, and the 6 auth tables explicitly `REVOKE DELETE`.
- **Security & Immutability (`Verified`):** `42` PL/pgSQL functions scanned; `0` `SECURITY DEFINER` functions lack pinned `search_path`.
- **Migration Tooling Residual (`M-02`, `Verified`):** While `_stamp_schema_rung.py` and `_rung_pre_flight.py` now cleanly enforce typed per-DB outcomes and canonical `N.N.N` triplets across `apply_p244..p295`, `scripts/apply_p243_rung.py:171` still fails on `v1.2.97+` (`if census not in {"45/150", "48/157"}:`), and `apply_p228..p242` still carry hardcoded author-sandbox `PSQL` paths without `_rung_pre_flight`.

**[Refresh: these scans were re-run — `42` `LANGUAGE plpgsql` functions (exact); 11 `SECURITY DEFINER` functions all pinned (10 via header, `audit.log_change` via `ALTER FUNCTION … SET search_path` at `:3463/:5944`); `ALTER DEFAULT PRIVILEGES` at `:5226` (exact); the 10 × 50 CHECK vocabularies confirmed; the role-creation anchor is `:5160` by the current grep (the cited `5159` is off by one line — the first-grant ordering claim itself holds, first grants at `:5179/:5194`); the M-02 residual re-verified (gate `{45/150, 48/157}` vs live-measured 48/158 on both DBs; exactly 12 scripts p228–p243 carry `/home/z`; p288/p294 ride the stamper's own already-ahead gate rather than the shared pre-flight).]**

---

## 4. Detailed Audit Findings (Ordered by Severity)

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
- **[Refresh: every unauthenticated leg re-executed and exact — cleartext 200; detail body without `build_sha`; DEBUG 404; admin 200; `rpId:"localhost"`; Turbopack chunks + `'unsafe-eval' 'unsafe-inline'` in the enforcing web CSP. The cookie and MFA legs are carried (authenticated); the cookie constants re-verified at source (`secure=not settings.DEBUG` at `_refresh_cookie.py:55-63/:68-78`; `ENABLE_ADMIN` default True at `development.py:254-256`; the demo credential at `sanity_check.py:59`). The `_refresh_cookie.py:64,77` location anchors land within the two `set_cookie` blocks (±2 lines).]**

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
- **[Refresh: all three sub-claims re-verified at source — the Q-idiom membership at `:409-415/:684-690` (`coverage_transaction_date` absent tree-wide); `ME`→`ZR` at `:250` (exact); the exclusion vocabulary absent tree-wide; no cohort fields on `Organisation`. The E04c exhibit is carried and is now **source-explained**: `_component_amounts` maps `RS` (rate > 0) to the `SR` family (`:254-255`) and `_supply_type` returns `STANDARD_RATED` at `:314-315` **before** the OVR arm at `:339-341` — the branch order the later reports confirmed. The IRAS comparison is carried from this report's recorded primary-source reading.]**

#### H-03 — `apps/web` Carries 2 High-Severity `npm audit` Vulnerabilities (`es-toolkit` Production, `parse5` Dev)
- **Location:** `apps/web/package-lock.json`.
- **Description:** `npm audit` fails with 2 high-severity advisories, 1 of which affects runtime production dependencies (`es-toolkit >=1.26.0 <1.53.1`, GHSA-mc5p-3gj7-h877: `compat` `template` injection) and 1 affects dev dependencies (`parse5 7.0.0 - 8.1.0`, GHSA-wp8c-jm64-5g84: DoS).
- **Evidence (`Verified` locally):** `cd apps/web && npm audit` exited `1` (2 high); `npm audit --omit=dev` exited `1` (1 high: `es-toolkit`).
- **Recommended Fix:** Run `npm audit fix` to upgrade `es-toolkit >= 1.53.1` and `parse5 > 8.1.0`, commit `package-lock.json`, and re-run `typecheck`, `build:server`, and `vitest`.
- **Confidence:** **Verified**.
- **[Refresh: re-executed live — 2 high (0 moderate/critical); prod-only audit = 1 high. Advisory resolution: `es-toolkit 1.44.0` (production chain via `recharts 3.7.0`; **CVE-2026-144776**; patched 1.53.1) and `parse5 8.0.0` (dev chain via `jsdom 28.1.0`; **CVE-2026-133245**; vulnerable `>=7.0.0 <8.1.1` per the Advisory DB → first patched **8.1.1**, refining this report's ">8.1.0"). Both are transitive — the "in production dependencies" wording means the transitive-prod tree (`dev:false`), not a direct dependency. Lockfile 728 packages.]**

---

### Medium Findings

- **M-01 — `_journal_cash_magnitude()` Does Not Net Opposing Bank Legs and Executes N+1 `BankAccount` Query (`return_service.py:5052-5074`, `Verified` at source):** `cash_gl_ids` is queried inside `_journal_cash_magnitude(a)` per linked journal allocation, and sums only the matching directional leg (`base_credit` for `PAYMENT`, `base_debit` for `REFUND`). An internal inter-bank transfer (Credit Bank A `100`, Debit Bank B `100`) yields `100.00` eligible cash instead of `0.00`. *Fix:* Hoist `cash_gl_ids` once above the loop and compute signed net cash across all cash GL legs, rejecting zero-net internal transfers. **[Refresh: re-verified at source — the function exists at `gst/services/return_service.py:5052-5074` (the cited lines exact); the one-sided sum and the per-allocation in-loop query confirmed by read; a ready regression test ships in report `_4`'s Appendix C.]**
- **M-02 — `scripts/apply_p243_rung.py:171` Asserts Stale Census `{"45/150", "48/157"}` Against `v1.2.97+` (`48/158`) (`Verified` at source):** Since P285 (`v1.2.97`) added `rls_delete_invoicenow_coverage`, live census is `48/158`. Running `apply_p243_rung.py` executes `_extract(sql)` and then exits `1` on `CENSUS DRIFT`. Pre-P244 scripts (`apply_p228..p242`) also retain hardcoded `/home/z/...` `PSQL` paths without `_rung_pre_flight`. *Fix:* Add `"48/158"` (or adopt `_rung_pre_flight` skip when ahead) and remove hardcoded paths. **[Refresh: the gate re-read at `:171` and the live census measured **48/158 on both `ledgersg_dev` and `test_ledgersg_dev`**; the census probe runs after the apply; exactly 12 scripts p228–p243 carry `/home/z` (p227_bodies is clean); p288/p294 lack the shared pre-flight but ride the stamper's own already-ahead gate.]**
- **M-03 — Coverage Position Reads Remain Unpaginated (`peppol/views.py:378-426`, `coverage_service.py:1566-1756`, `Reasoned`):** All `ACTIVE` coverage rows for a return are materialised and returned in one JSON array. Benchmarked up to 10k docs (`3.67s`, P283), but unbounded for high-volume (>50k docs/period) periods. **[Refresh: **Verified at source** — `InvoiceNowCoverageView.get` (`:345-418`) returns `coverage_position`'s full payload; the service (`:1566-1755`, 1,755 lines exact) appends every row unbounded; the sibling `PeppolTransmissionLogView` already rides `parse_limit_offset`/`page_envelope`. The 3.67 s benchmark stays prior-recorded.]**
- **M-04 — Dashboard Rolling 12-Month Sales Indicator (`gst_threshold_basis: rolling_sales_non_statutory`) Is Not Statutory Registration Verdict (`reporting/services/dashboard_service.py`, `Verified` live in E08):** UI and API label it honestly as non-statutory (`Rolling 12-month sales`), but automated IRAS calendar-year retrospective + prospective S$1M threshold monitoring remains unimplemented pending tax-owner ruling. **[Refresh: **partially superseded** — the label honesty is confirmed (API `:234` + the frontend callout), and the statutory monitor **exists**: `turnover_monitor_service.py` (ADR-P182: completed-CY strictly > S$1m → CRITICAL; evidenced forecast → WARNING; capital-asset exclusion), wired to `turnover-status/`/`turnover-snapshots/` and surfaced by the reports-page banner. The residual is that the dashboard card doesn't ride the statutory verdict — a surfacing/linkage choice, downgraded Low by report `_4`.]**
- **M-05 — Populated Multi-Rung Held-Volume Upgrade Parity Unverified Locally (`Unverifiable`):** Although P285–P295 fixed the `apply_p274`/`p275` omissions, `apply_p279` clobber, `_stamp_schema_rung` fail-open masking, and `_rung_pre_flight` adoption, a populated `v1.2.89 → v1.2.101` rehearsal with catalog definition diff (`pg_proc`, `pg_constraint`, `pg_policies`, ACLs) and `ledgersg_app` negative probes could not be executed in this sandbox (no PG 17). **[Refresh: **executed** on live PG17.12 — the v1.2.89 schema (`git d3f75a3d`) loaded into a populated scratch pair; all 12 rungs (`apply_p274`→`apply_p295`) exit 0; the upgraded vs fresh catalogs are **byte-identical across 11 dimensions**; negative probes identical on both paths; a partial-ladder interruption + full re-run converged. Residual: rich population, the full negative battery, mid-transaction replay, and the harness is not yet a CI gate.]**
- **M-06 — `main` Branch Protection Absent & Recent Mirror Commit Hygiene (`git log`, `Verified` at source):** Commits `a475d0c4`–`2a09a999` landed directly on `main` without PR gating, temporarily introducing a fresh-load-breaking `GRANT SELECT` on `core.app_user` (`a475d0c4`, reverted in `4862665f`), a binary archive (`docs/z_sandbox_external_url_env_fix.gz`), raw transcript logs (`docs/z_sandbox_auto-logout_fix.md`), and the Docker Hub PAT (`C-01`). *Fix:* Enable GitHub branch protection requiring PR review and CI pass (`typecheck`, `build:server`, backend `pytest`, fresh-load schema gate). **[Refresh: re-verified — the branches API returns `protected: false` / `protection.enabled: false`; the grant history net-zero at HEAD; the `.gz` is 4,667 bytes; `ci.yml` exists with zero `continue-on-error: true` (its *requiredness* is an owner setting).]**
- **M-07 — Registered S-L2 Replay-Sweep Residual & Step-Up `sid` Truthiness Asymmetry (`auth_service.py`, `mfa_service.py:1027`, `Reasoned`):** S-L2 uses a bounded 3-pass post-sweep re-check without an advisory lock; `mfa_service.step_up()` checks `if not sid:` while `auth_service` aligned to `sid is not None` (fail-closed today since platform mints `uuid4().hex` strings). **[Refresh: **Verified at source, benign-by-construction** — `:1027` is the repo's only truthiness sid site; it *refuses* every falsy sid (stricter than the refresh fence); the only mints are `uuid4().hex` (`auth_service.py:419`) and the lineage carry-forward; the 3-pass residue is explicitly REGISTERED (P288/C) with the fence + access-token TTL as guarantees. Consistency alignment is optional polish; the race window stays Reasoned (no Django stack for the interleaving probe).]**

### Low & Informational Findings

- **L-01 — Live Demo Data Hygiene (`Verified` live):** `demo@ledgersg.sg` currently holds 6 duplicate active `Demo Tenant Two` organisations (from repeated `z_sandbox_sanity_check.py` runs), and `Demo Organisation` has `gst_registered=True` with `gst_registration_regime='NONE'` and `0` GST returns. *(Carried — authenticated; corroborated by report `_6`'s independent live session.)*
- **L-02 — Vitest Stderr Warnings (`Verified` locally):** `banking` dialog tests emit Radix `Missing Description or aria-describedby={undefined} for {DialogContent}` warnings and `dashboard-truth.test.tsx` emits a React `Each child in a list should have a unique "key" prop` warning inside `DashboardClient`. **[Refresh: **REPRODUCED LIVE** — a targeted `vitest run` over the banking test directory emitted **5× "Missing `Description` or `aria-describedby={undefined}` for {DialogContent}"** (20 files / 157 tests, all passing) and the `dashboard-truth` run emitted **"Each child in a list should have a unique 'key' prop."** (2 files / 13 tests, all passing). Both warnings stand; the suites stay green.]**
- **L-03 — Operational/Config `ON DELETE CASCADE` FKs (`Verified` at source):** 20 non-statutory/config tables (including `banking.bank_account`, `banking.bank_transaction`, `core.organisation_setting`, `gst.reminder_delivery`) still cascade on `core.organisation` delete (unreached in normal app flows since org retirement is soft-deactivation). **[Refresh: precisely re-censused — exactly **20** CASCADE tables of 43 total `REFERENCES core.organisation(id)` (20 CASCADE / 18 RESTRICT / 4 default / 1 SET NULL); all four named tables confirmed.]**
- **I-01 — Statutory & Verification Boundaries (`Verified`):** Local `FILED`, `iras_confirmation`, `is_configured`, and `DELIVERED` states do not prove IRAS myTax receipt or C5 accreditation. Backend `pytest` (`5,113`), `mypy`, `ruff`, `rls_smoke`, and Playwright (`86`) require Python 3.12+ / PG 17 / Chromium and were not executed here. *(Refresh: unchanged for the Django lanes; the PG17-dependent dynamic lanes were executed.)*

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

**[Refresh: the source anchors re-verified — the `mfa_state_changed` typed refusal inside the `:905-920` block (`verify_login_code` def at `:881`, FOR UPDATE + raise); `_revoke_replayed_lineage` call at `:637`; the tenant-context `organisation_inactive` 403 at `:212-225` (inside the cited `:208-233`); `uq_user_organisation_one_default` at `:4176/:13727`; the `rpId:"localhost"` leg re-observed live. The live E02/E03 legs are carried as recorded — no credentials at the refresh.]**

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

**[Refresh: the E04b box figures are internally consistent by hand — `Box 6 = 9% × Box 1 = 126.00`; `Box 8 = 126 − 45` (the 500 TX purchase at 9%) `= 81.00`; `Box 14 = 500`; `Box 2 = 100` (the mixed ZR half). The Box 1 = 1400 composition depends on the live fixture's exact document mix and is carried as recorded. The BCRS/`STANDARD_RATED` classification, the boundary-serializer error codes, the `LATE_SUBMITTED`/`TIMING_UNKNOWN` totals vocabulary, and the `active-declaration` supersession semantics are all source-verified in the coverage service reads.]**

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

**[Refresh updates to this matrix (rows the same validation session's later passes moved):** the `M-05` rehearsal lane → **executed green** (catalog parity + probe subset; residual = rich population/full battery/CI gate); the branch-protection family → **`protected: false` re-verified**; the turnover family → **the statutory monitor exists** (ADR-P182; the residual is dashboard surfacing, downgraded Low by report `_4`); the Vitest/Radix row → **the warnings reproduced live at the refresh** (L-02 stands); the RC sub-claim inside H-02 → **source-explained** via the `SR`-branch-before-OVR-arm order (report `_4`/`_6`); the `pg_dumpall` restore family (raised by `_1` H05, carried here under the procedure doc) → **the mixed state executed-proven** (report `_3`/`_5` refreshes).]**

---

## 8. Executed Verification Ledger

### 8.1 Local Repository, Schema & Frontend Gates (`2a09a999`)

| Check | Command / Scope | Observed Result | Confidence |
|---|---|---|---|
| **Git History & Diff** | `git clone`, `git diff b0483df3..HEAD`, `git show a475d0c4 4862665f f4fed97b 1a3355ad 2a09a999` | PR-2 broken `GRANT` (`a475d0c4`) cleanly reverted (`4862665f`); Docker Hub PAT found in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:711-713` (`C-01`). | **Verified** |
| **Schema Static Scan** | Python scan of `apps/backend/database_schema.sql` (`13,965` lines) | Top/bottom banners `1.2.101`; `10` × `50`-word `chk_event_log_action` blocks (`0` missing commas); `42` functions scanned (`0` `SECURITY DEFINER` missing `search_path`); `ledgersg_app` created before all grants. | **Verified** |
| **Secret Scan** | Regex scan across `ledgersg/` (excluding `.git`/`node_modules`) | `2` Docker Hub PAT hits (`C-01`), `35` `Z_SANDBOX_SECRET_KEY` fallback hits (`C-02`), `5` live-demo-password hits (`H-01`; value redacted — re-verified as exactly 5 at the refresh). | **Verified** |
| **Python AST Scan** | Python `3.11.2` `ast.parse` on `243` backend `.py` files | `241/243` parsed (`2` Python 3.12 PEP-701 f-string files); `0` bare `except:`; `2` single-`pass` handlers (`mfa_reseal_devices.py:174`, `journal/serializers.py:161`). | **Verified** |
| **Web Typecheck (`tsc`)** | `cd apps/web && npm ci && npm run typecheck` | **PASS (exit 0)** — `TS2322` resolved. | **Verified** |
| **Web Lint (`eslint`)** | `cd apps/web && npm run lint` | **PASS (exit 0)** — 0 errors, 0 warnings. | **Verified** |
| **Web Production Build** | `cd apps/web && npm run build:server` | **PASS (exit 0)** — Next.js 16.4.6 standalone bundle compiled & typechecked cleanly. | **Verified** |
| **Web Security Audit** | `cd apps/web && npm audit` & `npm audit --omit=dev` | **FAIL (exit 1)** — `2` high (`es-toolkit`, `parse5`), `1` high prod (`es-toolkit`) (`H-03`). | **Verified** |
| **Web Unit Suite (`vitest`)** | `cd apps/web && npx vitest run --reporter=dot` | **PASS (exit 0)** — **`169` files / `1,392` passed** (stderr warnings noted in `L-02`). | **Verified** |
| **Backend `pytest` / `mypy` / `ruff` / PG 17 / Playwright** | Not executed locally | Sandbox lacks Python 3.12+, PG 17, Docker, Chromium (`I-01`). | **Unverifiable** |

**[Refresh: the re-runnable scan numbers re-measured — `42` PL/pgSQL functions (exact); `5` demo-credential hits (exact); the `Z_SANDBOX_SECRET_KEY` NAME appears 115× tree-wide by the refresh's broader grep (the cited `35` is a narrower fallback-pattern count; the runner-default *value* census is 25 files / 39 lines); `0` true bare-`except` statements (the sole `except:` text match is inside a comment); the two single-`pass` handlers confirmed (`journal/serializers.py:161` exact; `mfa_reseal_devices.py:175` — cited as `:174`, off by one; the backend `.py` file count is 849 tree-wide / 159 apps-non-test by the refresh's `find` — the cited `243` reflects a narrower scan scope); the npm audit re-executed (2 high; CVEs resolved); the targeted vitest runs reproduced both L-02 warnings with all tests passing. The `next build`/`eslint`/full-vitest gates were not re-run at the refresh (time; the lockfile was already installed).]**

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

**[Refresh: the unauthenticated E01 legs re-executed and exact (health detail / no `build_sha`; cleartext 200; DEBUG 404; admin 200; web CSP + Turbopack; CORS exact-origin; `rpId:"localhost"`). The authenticated scenarios are carried as recorded — no credentials at the refresh. The E04b box figures hand-verified internally consistent (Box 6 = 9% × Box 1; Box 8 = Box 6 − 45; Box 14 = 500).]**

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
   - Hoist `cash_gl_ids` and net opposing bank legs in `_journal_cash_magnitude()`; update `apply_p243_rung.py` census to accept `48/158`; enable GitHub branch protection on `main`; execute a populated `v1.2.89 → v1.2.101` upgrade rehearsal on PG 17. *(Refresh: the rehearsal has now been executed once at catalog level + probe subset — the remaining need is a repeatable CI gate.)*
5. **P2 — Hygiene & Scale (`M-03`, `L-01`, `L-02`):**
   - Paginate `coverage_position` for >10k-doc periods; clean up duplicate `Demo Tenant Two` orgs on the mirror; add `DialogDescription` / unique `key` fixes to clear remaining Vitest stderr warnings.

```bash
# Exact verification commands for an operator host with Python 3.12+ / PG 17 / Docker:
cd apps/web && npm audit --omit=dev && npm run typecheck && npm run lint && npm run build:server && npx vitest run
bash docker/run_z_sandbox_tests.sh   # expects backend 5113, web 1392, e2e 86, census 48/158
```
*(Refresh: the PG17 host executed the upgrade-parity harness, the restore drill, and the census/RLS probes in this validation session; the backend pytest/mypy/ruff lanes still require a Django environment.)*

---

## 10. Appendix — Validation-refresh corrections register (2026-12-24)

| Item | Initial pass said | Refresh found | Effect |
|---|---|---|---|
| Rung commit map | — | All five hashes ↔ schema versions exact; `git diff c76a6b50..HEAD` for the schema = 0 lines | **Re-verified** |
| Static scans | 42 PL/pgSQL; role@5159; `ALTER DEFAULT PRIVILEGES` @5226 | 42 exact; role anchor is **5160** (off by one); 5226 exact; 11 SD functions all pinned | **Re-verified + anchor fix** |
| Secret scan | 35 fallback hits; 5 demo-credential hits | 5 exact; the name-level count is 115 tree-wide / the runner-default value 25 files / 39 lines (metric scope differs) | **Substance holds; metric noted** |
| AST scan | 243 files; 2 single-pass handlers | 0 true bare-excepts; `journal/serializers.py:161` exact; `mfa_reseal_devices.py:175` (cited :174); file-count scope differs (849 tree / 159 apps-non-test) | **Substance holds; anchors fixed** |
| H-03 | "es-toolkit in production dependencies" | Transitive-prod (`dev:false` via recharts 3.7.0); CVEs resolved; parse5 patched 8.1.1 | **Refined** |
| M-04 | Monitor "unimplemented" | Statutory monitor exists (ADR-P182, service + API + banner); residual = dashboard surfacing | **Partially superseded** (per `_4`) |
| M-05 | Unverifiable | Harness executed: catalogs byte-identical (11 dimensions), probes identical | **Largely executed** |
| M-06 | Branch protection "absent" (source) | API re-checked: `protected: false` | **Verified live** |
| M-07 | Reasoned | Verified at source; fail-closed; benign-by-construction | **Upgraded + closed** |
| L-02 | Warnings "Verified locally" | **Reproduced live** — 5× Radix warnings (banking dir, 20 files/157 tests) + the unique-`key` warning (2 files/13 tests), all green | **Reproduced** |
| H-02③ | RC purchase → `STANDARD_RATED` (live) | Branch order source-explained (`:314-315` before `:339-341`); component-free OVR docs read `ZERO_RATED` | **Source-explained** |
| Web CSP | `connect-src` pin | Live header reads exactly `connect-src 'self' https://ledgersg-api.jesspete.shop` | **Re-verified** |

*Refresh validation: 2026-12-24 — no source, schema, credential, or deployment change; no live-service state created (no credentials used); the L-02 reproduction ran against the local web tree only; four scratch databases were created and dropped in the session's earlier passes; `ledgersg_dev` re-verified at 48/158. Secrets never reproduced.*

---

Validation complete. The report docs/Independent_Code_Review_Audit_Report_2026-12-23_2.md is updated — 27 inline refresh annotations and a corrections register (§10), zero secret literals (including redacting the demo password the original §8.1 scan row reproduced).
What I validated and found
All 16 findings stand — none refuted. Report _2 is the anchor report (R2) that _3–_6 reconciled, so most findings were already triangulated; this pass focused on its own unique evidence, which held up remarkably well.
Verified exact for the first time
- §3.1 rung commit map: all five commit↔schema-version pairs confirmed byte-exact (53aa2e41=v1.2.97 … c76a6b50=v1.2.101); git diff c76a6b50..HEAD for the schema re-run = 0 lines ("no trace of the broken grant remains").
- §3.2 static scans: 42 PL/pgSQL functions (exact); 10×50 CHECK vocabularies; ALTER DEFAULT PRIVILEGES at :5226 (exact); 11 SECURITY DEFINER functions all pinned. One anchor fix: ledgersg_app is created at :5160, not :5159.
- §8.1 scans: 5 demo-credential hits (exact); 0 true bare-except statements; both single-pass handlers confirmed (journal/serializers.py:161 exact; mfa_reseal_devices.py:175, cited :174). Metric notes recorded: the "35 fallback hits" is a narrower count than my tree-wide 115 name-mentions / 25-file value census, and the "243 backend files" reflects a narrower scope than the tree's 849.
- §2.2 topology: postgres:17-trixie + redis:7-alpine (digest-pinned); the web CSP live-reads exactly connect-src 'self' https://ledgersg-api.jesspete.shop; refresh-cookie path constant confirmed.
- §5 MFA anchors: the mfa_state_changed block, _revoke_replayed_lineage at :637, and the tenant-context organisation_inactive 403 all land inside the cited ranges.
- E04b F5 boxes: hand-verified internally consistent (Box 6 = 9% × Box 1 = 126; Box 8 = 126 − 45 = 81; Box 14 = 500).
L-02 — independently reproduced live
I ran targeted vitest against the local web tree: the banking directory emitted 5× Radix "Missing Description or aria-describedby={undefined} for {DialogContent}" warnings (20 files / 157 tests, all passing) and the dashboard-truth run emitted the React unique "key" prop warning (2 files / 13 tests, all passing) — both warnings stand, suites green, exactly as the report claimed.
Label upgrades carried into this report
From the same validation session's later passes: M-05 → the upgrade harness executed (byte-identical catalogs); M-06 → protected: false verified via API; M-03 → Verified at source; M-07 → Verified, benign-by-construction; H-03 → CVEs resolved (CVE-2026-144776 / CVE-2026-133245), "production dependencies" refined to transitive-prod; M-04 → partially superseded (the statutory monitor exists per ADR-P182); H-02③ → source-explained via the SR-branch-before-OVR-arm order.
Verdict unchanged: NO-GO for production/real-data/statutory reliance. No credentials were used, no live state touched; the only local side effects were the targeted vitest runs. With report _2 validated, the full 2026-12-23 corpus (_2 through _6) now carries independently validated, anchor-corrected findings.
