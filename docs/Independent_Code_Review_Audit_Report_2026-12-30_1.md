# LedgerSG — Comprehensive Code Review, Regulatory Audit, Schema/MFA/GST Deep Dive, Prior-Round Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-30 (UTC) |
| **Operating Mode** | **Mode C — Audit / Review + Live Non-Destructive E2E Verification.** No LedgerSG source, schema, config, deployment, shared-account MFA state, or GitHub setting was modified. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited HEAD** | `main` @ **`337cf87ac1d99654f26a658b122ea8471bc38a8f`** (`hostinger vps re-deploy status`; latest application wave **`307f80f2`** P335, mirror refresh **`cda8ce52`**) |
| **Schema Audited** | `apps/backend/database_schema.sql` **v1.2.108** · 14,299 lines · 794,804 bytes · SHA-256 `f35da4de73547379376cb8f885f9252f35f0c0d90e717ae27e781ea8189dbcc7` |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` (containerized `z_sandbox` mirror via Cloudflare Tunnel) |
| **Manifest (Project-Reported)** | `scripts/status_manifest.json` / `AGENTS.md`: pytest **5,750** · vitest **1,506** (189 files) · e2e **92** · badge **7,348** (`CHANGELOG` **3.156.0**) |
| **Skills Consulted** | `code-review-and-audit`, `security-and-hardening`, `evidence-driven-testing`, `verification-and-review-protocol`, `e2e-testing-lessons` (via `skills/skills-catalog.md`), plus `docker/z-sandbox-tests-execution_SKILL.md` |
| **Release Verdict** | **NO-GO** for production workloads, real taxpayer/customer data, statutory GST/InvoiceNow reliance, or uncontained public exposure. **CONDITIONAL GO** for isolated synthetic demonstration only after rotating/gating the public mirror secrets (`C-01`), closing historical credential exposure (`C-02`), and enforcing production profile hardening (`H-01`). |

> **Scope & Epistemic Disclaimer:** This is an engineering and control-design assessment, not formal legal or tax advice, not IRAS ASR/InvoiceNow accreditation, and not an exhaustive penetration test. Public `/health/` omits `build_sha`, so runtime identity cannot be cryptographically pinned to `337cf87a`, though live responses match P330–P335 behavior (`cross_site_request_refused` Origin arm, `return_filed_immutable` 409, below-direct Box 7 GL reduction, RS exclusion, and BCRS deposit exclusion).

---

## Confidence & Verification Ledger

- **Verified (Live):** Directly executed against `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/` during this session with observed HTTP statuses, headers, and payloads. Synthetic test organisations created under `demo@ledgersg.sg` used explicitly non-IRAS references (`SYNTHETIC-LOCAL-...-NOT-IRAS`), were soft-deleted (`HTTP 204`) in `finally` blocks, and sessions were terminated via `/api/v1/auth/logout/` (`HTTP 200`). No secrets, full JWTs, passwords, or private cookies are reproduced.
- **Verified (Source / Local Tool):** Exact lines read and/or executed at HEAD `337cf87a` (e.g., Python AST scan, Node execution of `decimal-gate.ts`, offline HMAC check over a review-owned token, GitHub API query).
- **Reasoned:** Logical consequence inferred directly from verified source code or runtime behavior.
- **Project-Reported:** Metrics or test counts recorded in `CHANGELOG.md`, `AGENTS.md`, `REMEDIATION_PLAN_*.md`, or `docs/z-dev-sandbox_containers_start_log_18.md`, not re-executed locally due to sandbox constraints.
- **Unverifiable-Here:** Could not be executed locally because this sandbox lacks Python 3.12+ (has 3.11.2; `pyproject.toml` requires `>=3.12` and `return_service.py:4221` uses PEP 701 multiline f-strings), PostgreSQL 17 server (`psql` client only), Docker daemon, `apps/web/node_modules`, and Chromium binaries.

| Check Target | Method | Result | Confidence |
|---|---|---|---|
| `database_schema.sql` v1.2.108 & P331–P335 diffs | `git diff`, `sha256sum`, `wc`, regex census | 0 regressions; 83 `CREATE TABLE`, 1 `CREATE VIEW`, 89 `CREATE POLICY`, 41 `RESTRICT`, 38 `CASCADE`, 51 `SECURITY DEFINER` | **Verified (Source)** |
| Live anonymous perimeter probes | `urllib` HTTPS (`User-Agent` set) | `/health/` 200 (telemetry exposed, no `build_sha`, breach corpora unloaded), 404 DEBUG HTML, `/admin/login/` 200, Next HMR dev chunks, CORS refusal, P335 Origin arm 403 | **Verified (Live)** |
| Auth, JWT, Cookies, Offline HMAC | `POST /auth/login/`, `/refresh/`, `/logout/` | HS256, `exp-iat=3600`, `tv` int + `sid`, offline HMAC matches repo `runner_default`, `secure=False` cookies, `mfa: None` | **Verified (Live)** |
| Full E2E GST F5 → Below-Direct Box 7 → F7 → GL 1600 | Live API workflow on synthetic org | F5 filed Box 7 `10.00` → GL 1600 `10.0000` (`reduction -8.00`); F7 filed Box 7 `12.00` → GL 1600 `12.0000` (`reduction -6.00`); Box 11 `50.00` left Box 8 unchanged | **Verified (Live)** |
| InvoiceNow Coverage (RS & BCRS & Pagination) | Live API workflow on synthetic org | `RS` bill → `OUT_OF_SCOPE` with IRAS exclusion text; BCRS S$10.00 deposit excluded (`net_amount=1500.0000`); `?limit=1` relative pagination works | **Verified (Live)** |
| AST Envelope Scan across all DRF views | Python `ast` over `apps/*/views` | **28 sites** still return 2-key `{"error":{"code","message"}}` without `details` (missed by P335's `test_a7a` predicate) | **Verified (Source + Live on `_same_site.py:144`)** |
| `decimal-gate.ts` adversarial exponents | Node script execution | `1e-999999999` & `0e999999999` → `dp: null` (no `RangeError`), `0.0000001e0` → `dp: 7`, `0x50` → `parseable: false` | **Verified (Local Tool)** |
| `main` branch protection & HEAD secret scan | GitHub REST API + `git grep` | `protected: False`; 0 active `dckr_pat_[A-Za-z0-9_-]{20,}` hits at HEAD (redacted placeholders remain in docs) | **Verified (Live / Source)** |
| Full `pytest` (5,750), `vitest` (1,506), Playwright (92), PG17 drill | Not run locally | Sandbox has Python 3.11.2, no PG17 server, no Docker, no Chromium | **Unverifiable-Here** (`Project-Reported` green) |

---

## 1. Executive Summary

Between December 29 and December 30, 2026 (`P330` through `P335` + mirror refresh `cda8ce52`), the LedgerSG engineering team executed an aggressive remediation campaign addressing the majority of code-level defects flagged in the December 28–29 audit wave:
- **Resolved High-Risk GST & Accounting Code Defects:** Below-direct Box 7 overrides now post a controlled GL reduction (`Cr 1600 / Dr direct expense pool`), keeping GL `1600` reconciled to filed Box 7 across both F5 and F7 (`Verified Live`: `10.0000` on F5, `12.0000` on F7). InvoiceNow coverage now excludes reverse-charge (`RS`) transactions as `OUT_OF_SCOPE`, excludes refundable BCRS deposits from `net_amount`, and enforces default bounded pagination (`Verified Live`).
- **Resolved Database & Schema Hardening:** `database_schema.sql` advanced cleanly from `v1.2.106` to `v1.2.108` with zero schema regressions, adding a value-checked populated-database reload guard (`P332`/`P334`), syncing `RECOVERY_CODE_USED` in `audit.append_event` (`v1.2.107`), validating `chk_igds_evidence`, revoking `ledgersg_app` `INSERT` on `audit.event_log` (`v1.2.108`), and fixing child ORM `org` FKs (`InvoiceLine`, `JournalLine`, `PaymentAllocation` → `PROTECT`) and destructive restore runbook/script ordering (`Verified Source`).
- **Resolved MFA & UI Edge Cases:** Re-auth failures moved to a dedicated cache lane (`reauth_locked`) with cold-key race & expired-lock sliver fixes (`P334`/`P335`), passkey lockouts clear on password reset / admin unlock (`P330`), `gst_amend` step-up prompt and `extend_f7_deadline` MFA/step-up gates are wired, `decimal-gate.ts` caps exponent expansion at 64 digits (`Verified Local`), and a narrow `Origin` arm (`P335/B`) blocks `same-site` sibling subdomain and Fetch-Metadata-less CSRF (`Verified Live`).

**However, critical deployment/governance blockers, regulatory accounting/InvoiceNow gaps, and several P335 implementation residuals remain open:**

### Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs |
|---|---:|---|
| **Critical** | **3** | `C-01` (Public JWT signing key custody), `C-02` (Unclosed historical PAT/session credential incident), `C-03` (Public mirror runs unprotected dev stack / disables all MFA trust guarantees) *(Note: prior `C-03` restore runbook defect is **Resolved**)* |
| **High** | **6** | `H-01` (Public dev deployment telemetry, DEBUG 404 URLconf leak, `/admin/`, non-`Secure` cookies, `rpId="localhost"`), `H-02` (InvoiceNow period keys on F5 tax-point clock), `H-03` (InvoiceNow lacks 2025–2031 effective-dated mandate cohorts), `H-04` (Filed GST figures never reconciled against GL `1600`/`2600`; apportionment exceptions swallowed; GST payments write no GL journal), `H-05` (`config/settings/service.py` skips production MFA/Fernet/Pepper/Proxy/CORS boot gates), `H-06` (`amend_return` and `request_f7` omit strict `REQUIRE_FILING_MFA` enforcement; `request_f7` omits step-up) |
| **Medium** | **7** | `M-01` (28 view error responses—including P335 `_same_site.py:144`—omit `details`, bypassing `test_a7a`), `M-02` (Boxes 11 & 12 do not affect Box 8 net GST — `Verified Live`), `M-03` (Advance deposit moves 100% of document's `tax_point_date`), `M-04` (SQL twin `gst.compute_f5_return` due-date & RC filter drift), `M-05` (`main` branch unprotected `protected: False`), `M-06` (`compact_demo_substrate.py` Redis sweep lacks URL password), `M-07` (`atomic_error_lint_p159.py` blind to assigned writes `x = Model.objects.create(...)` & requires Python 3.12+) |
| **Low** | **4** | `L-01` (`database_schema.sql` §15 `ALTER DEFAULT PRIVILEGES IN SCHEMA audit` retains `INSERT` grant), `L-02` (Re-auth lock keyed by `user.pk` enables DoS from stolen token; per-user step-up crosses orgs; no recovery-code regeneration), `L-03` (Web CSP omits `static.cloudflareinsights.com`; `_cors_allows` lacks `.lower()` on netloc), `L-04` (Independent full-suite execution gap + `pillow==13.0.0` upstream watch) |
| **Informational** | **2** | `I-01` (Tax/Accounting owner rulings required for Boxes 9–15, MES Box 5, Reg 35 incidental exempt, F8 S$10k OMV, F7 5% concession), `I-02` (No schema regression in v1.2.101 → v1.2.108) |

---

## 2. Architecture & Setup Audit (Codebase & Containerized Mirror)

### 2.1 Core Architecture (`AGENTS.md`, `CLAUDE.md`, `Project_Architecture_Document.md`, `README.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`)
- **Stack:** Next.js 16 / React 19 App Router frontend (`apps/web`), Django 6.0.11 / DRF backend (`apps/backend`), PostgreSQL 17 SQL-first database (`apps/backend/database_schema.sql` across 7 domain schemas: `core`, `coa`, `gst`, `journal`, `invoicing`, `banking`, `audit`), Redis 7/8 cache & Celery broker.
- **SQL-First & Unmanaged Models:** All Django models declare `managed = False`; `makemigrations` is prohibited. `TenantContextMiddleware` sets `SET LOCAL app.current_org_id` and `app.current_user_id` per request to enforce PostgreSQL Row-Level Security (`FORCE ROW LEVEL SECURITY`) under the least-privilege serving role `ledgersg_app`.
- **Token & Session Model:** Access tokens (`HS256`, `tv` + `sid` claims) reside in frontend module memory only (`apps/web/src/lib/api-client.ts`). Refresh tokens are `HttpOnly`, `SameSite=Lax` cookies scoped to `/api/v1/auth/`, paired with a non-secret `session_hint` cookie (`Domain=.jesspete.shop` on the split-host mirror) to prevent reload bounce.
- **Atomic Requests Invariant:** `ATOMIC_REQUESTS=True` commits handled `LedgerSGException` 4xx responses by design (preserving lockout counters). `scripts/atomic_error_lint_p159.py` guards against un-atomic write-then-raise bugs in service modules.

### 2.2 Containerized Mirror & Cloudflare Tunnel Setup (`docker/*`)
Review of `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, and `docs/z-dev-sandbox_containers_start_log_18.md` confirms:
- **Two Separate Docker Topologies:** `apps/backend/docker-compose.yml` is the production-oriented backend-only stack (`production` settings), whereas `docker/docker-compose-z-dev-sandbox.yml` is a 4-service **development mirror** (`db`, `redis`, `api`, `web`) exposed externally via Cloudflare Tunnel (`https://ledgersg.jesspete.shop/` → `z_sandbox_web:3000`, `https://ledgersg-api.jesspete.shop/` → `z_sandbox_api:8000`).
- **Fresh Mirror Rebuild (`cda8ce52` / `log_18`):** On 2026-12-30, the `z_sandbox` mirror volumes were purged and rebuilt from P335 (`v1.2.108`, 48/158 census), passing internal `pytest` (5,750/0/0), `vitest` (1,506/1,506), and `sanity_check` (10/10).
- **Root Cause of Live Security Exposure:** The tunnel exposes a container running `config.settings.development` and `next dev` (Turbopack HMR), using `run_z_sandbox_tests.sh:73`'s published `Z_SANDBOX_SECRET_KEY` fallback (`ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef`), leaving `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, and `Z_SANDBOX_WEBAUTHN_RP_ID` unset (defaulting RP ID to `localhost`), while `Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop` and `Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop` are set.
- **Documentation Credential Drift Note (`docker/env_settings_explained.md` vs `docs/z_sandbox_sanity_check.py`):** `env_settings_explained.md` documents `DemoPass123456!` for sanity-bootstrapped volumes vs `demo1234pass` for `bootstrap_demo_substrate_session40.sh` volumes, whereas `docs/z_sandbox_sanity_check.py:66` now sets `DEMO_PASSWORD = "demo1234pass"`, which was verified live on the freshly rebuilt mirror.

---

## 3. Deep Dive: `apps/backend/database_schema.sql` (v1.2.108) Regression Audit

### 3.1 Commit & Transition Audit (`v1.2.101` → `v1.2.108`)
Inspection of `git log -- apps/backend/database_schema.sql` and full diff review of `0c2fe255..HEAD` (`v1.2.106` → `v1.2.108`) confirm **no schema regression**:

| Revision / Wave | Schema Version | Verified DDL / Preamble Change | Assessment |
|---|---|---|---|
| `c065c89d` (P331) | `v1.2.107` | Added `'RECOVERY_CODE_USED'` to `audit.append_event()`'s `core.app_user` auth-shape whitelist (which previously lagged `chk_event_log_action` CHECK and failed with `42501`); updated changelog & fresh-boot ledger seed; paired with `scripts/apply_p331_rung.py` (verbatim extraction + `prosrc` postcondition). | **Sound, additive function-body fix.** Census unchanged (48/158). |
| `8d722733` (P332) | `v1.2.108` | (1) Added populated-database reload guard at file head before `DROP SCHEMA ... CASCADE ×7` under `\set ON_ERROR_STOP on` (`:69`), aborting unless `ledgersg_force_reload` is passed. (2) Validated `core.organisation.chk_igds_evidence` (`NOT VALID` grandfathering closed). (3) Revoked table-level `INSERT` grant on `audit.event_log` from `ledgersg_app` (both writers are `SECURITY DEFINER`). Paired with `scripts/apply_p332_rung.py`. | **Sound posture hardening.** Closes `2026-12-29_4` S-1, S-4, S-5. |
| `0f6a1843` (P334) | `v1.2.108` | Tightened reload guard to check variable **value** (nested `\if :{?ledgersg_force_reload}` → `\if :ledgersg_force_reload`), preventing `-v ledgersg_force_reload=0` / `false` (e.g. `${LEDGERSG_FORCE_RELOAD:-0}`) from triggering `DROP SCHEMA ... CASCADE`. | **Critical guard fix (`Verified Source`).** |

### 3.2 Static Invariants & Remaining Schema Observations
- **Static Census (`Verified Source`):** `83` `CREATE TABLE` statements (47 domain tables + framework/partition tables), `1` `CREATE VIEW`, `89` `CREATE POLICY`, `41` `ON DELETE RESTRICT`, `38` `ON DELETE CASCADE`, `51` `SECURITY DEFINER`.
- **Upgrade Chain Integrity (`Verified Source`):** `scripts/populated_upgrade_parity.py` (`THE_CHAIN`) includes all 6 appliers from `v1.2.102` through `v1.2.108` (`apply_p311_rung.py` → `apply_p318_rung.py` → `apply_p324_rung.py` → `apply_p325_rung.py` → `apply_p331_rung.py` → `apply_p332_rung.py`) and now fails closed (exit 2) if any applier file is missing or trails the schema header. *(Dynamic PG 17 execution of the upgrade drill is `Unverifiable-Here` locally; `Project-Reported` green in `log_18`.)*
- **Remaining Schema Gaps Identified:**
  1. **`ALTER DEFAULT PRIVILEGES` Audit Grant (`L-01`, `Verified Source`):** `database_schema.sql` §15 still contains `ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT SELECT, INSERT ON TABLES TO ledgersg_app;`. While existing `audit.event_log` had `INSERT` revoked in `v1.2.108`, any future table created in schema `audit` will automatically inherit an `INSERT` grant to `ledgersg_app` (currently registered for `v1.2.109`).
  2. **SQL Twin `gst.compute_f5_return` Drift (`M-04`, `Verified Source`):** Although `gst.compute_f5_return` has no production caller, it diverges from Python `return_service.py` / `calculation_service.py` in two places: (a) `v_filing_due := (p_period_end + INTERVAL '1 month')::DATE` (`2026-11-30` → `2026-12-30` instead of IRAS's last day of following month `2026-12-31`), and (b) the reverse-charge block (`tc.is_reverse_charge = TRUE`) omits a `d.document_type IN (...)` posting-type filter.
  3. **Rung Ledger Checksum Design (`Info`, `Verified Source`):** All appliers stamp the current schema file SHA-256 rather than the historical commit SHA-256 of each rung (intentional per `test_schema_rung_history_p244.py`, though it prevents forensic distinction of exact historical volume snapshots).

---

## 4. Deep Dive: Authentication, Session & MFA Implementation

### 4.1 Strengths Verified at Source
- **TOTP & WebAuthn Core (`mfa_service.py`, `mfa_crypto.py`, `webauthn_service.py`):** TOTP secrets are Fernet-sealed (`enc:<token>` under `MFA_ENCRYPTION_KEY`, dual-key rotation via `_PREVIOUS`), validated with constant-time compare and monotonic `last_used_counter` anti-replay under row lock, device-scoped 5-strike/15-min lockout. WebAuthn uses `webauthn==3.0.1`, single-use sealed challenges, RP ID/origin validation, and monotonic `sign_count` clone detection. Recovery codes are 128-bit peppered HMAC-SHA256 (`MFA_RECOVERY_PEPPER`), single-use, and now emit `RECOVERY_CODE_USED` validly after `v1.2.107`.
- **P330–P335 MFA/Auth Hardening Verified at Source:**
  - Dedicated cache-backed re-auth lockout lane (`reauth_locked`, 5 strikes / 15 min) with cold-key race fix (`P335/A4`) and expired-lock sliver check (`_reauth_lock_minutes(user) > 0`, `P335/A5`), preventing stolen-session account lockouts (`P334/D1`).
  - Pending TOTP enrolments expire after 10 minutes (`enrolment_expired`).
  - Passkey lockout (`_reset_live_set_ladder`) now clears on password reset and admin unlock (`auth_service.py:1100,1865,1995`).
  - `login/page.tsx:161-191` explicitly handles `webauthn_locked` and `mfa_state_changed` (focusing password field on reset) and sets recovery-code `maxLength={64}`.
  - `reports-client.tsx` wires `StepUpPrompt` for `filing`, `gst_payment`, and `gst_amend`, resets step-up lanes on org switch, and fits F7 deadline dialogs on phone landscape (`max-h-[85dvh]`).
  - Production boot gates (`production.py`) validate stripped key lengths, denylist all published dev/runner/test JWT keys and decoded Fernet byte literals (`_KNOWN_DEFAULT_KEYS`, `_PUBLISHED_DEV_FERNET_KEY_BYTES`), parse blank/padded `_config_bool` safely (`P334`/`P335`), and default `REQUIRE_FILING_MFA=True`.
  - `_same_site.py` enforces `Sec-Fetch-Site: cross-site` AND the `P335/B` `Origin` arm (refusing `same-site` sibling subdomains like `evil.jesspete.shop` and `Origin: null` with HTTP `403`, `Verified Live`).

### 4.2 Remaining MFA & Auth Vulnerabilities / Gaps

| ID | Severity | Location | Finding & Evidence | Recommended Fix |
|---|---|---|---|---|
| **C-01** | **Critical** | `docker/run_z_sandbox_tests.sh:73`, `development.py:30`, live API | **Public API Signs JWTs with a Repo-Published Key.** Offline HMAC-SHA256 over a freshly issued review access token (`HS256`, `3600s`, `tv`, `sid`) matched the repo-published `runner_default` key (`Verified Live`). Anyone reading GitHub can forge arbitrary tokens (bypassing password, TOTP, WebAuthn, and step-up checks) against the public mirror. | Withdraw/Cloudflare-Access-gate the public mirror immediately; rotate `SECRET_KEY` (and MFA/AP/Pepper secrets) out-of-band; never use `runner_default` on any network-reachable host. |
| **C-03** | **Critical** | `ledgersg.jesspete.shop`, `ledgersg-api.jesspete.shop` | **Public Mirror Defeats MFA Boundary by Running Dev Posture on Shared Owner.** `demo@ledgersg.sg` has `mfa: None` (`Verified Live`), password is public in repo/prompt, and mirror runs `development.py` (`ACCESS_TOKEN_LIFETIME=1h`, `REQUIRE_FILING_MFA=False`). | Enforce Cloudflare Access + named MFA-enrolled accounts + `config.settings.production` on any public host. |
| **H-05** | **High** | `apps/backend/config/settings/service.py` | **`service.py` Skips All Production MFA/Fernet/Pepper/Proxy/CORS Boot Gates.** `service.py` checks only `SECRET_KEY` length/prefixes; it inherits `REQUIRE_FILING_MFA=False` and runs none of `E095–E100` (`MFA_ENCRYPTION_KEY`, `MFA_RECOVERY_PEPPER`, `AP_ENCRYPTION_KEY`, `TRUSTED_PROXIES`, `CORS_ALLOW_ALL_ORIGINS`). Any Docker deployment booting `service.py` silently bypasses filing MFA and weak-Fernet checks. | Inherit or enforce the `E095–E100` checks and `REQUIRE_FILING_MFA=True` in `service.py`, or retire `service.py` in favor of `production.py`. |
| **H-06** | **High** | `apps/backend/apps/gst/services/return_service.py:3450,3710`, `gst/views.py:846` | **`amend_return` and `request_f7` Omit Strict `REQUIRE_FILING_MFA` Gate; `request_f7` Omits Step-Up.** While `file_return`, `pay_return`, `record_allocation`, and `extend_f7_deadline` (P335) refuse factor-less privileged actors when `REQUIRE_FILING_MFA=True`, `amend_return` (irreversible `FILED→AMENDED` transition) only calls `require_step_up` (passing factor-less users), and `request_f7` checks neither `REQUIRE_FILING_MFA` nor `require_step_up`. | Enforce `REQUIRE_FILING_MFA` on `amend_return` and `request_f7`, and thread `actor_id`/`actor_sid` step-up (`filing`/`gst_amend`) into `request_f7`. |
| **M-01** | **Medium** | `apps/core/views/_same_site.py:144`, `auth.py`, `members.py`, `fiscal.py`, `organisations.py`, `pdpa.py`, `peppol/views.py` | **28 View Error Responses Omit `details`, Contradicting P335 API Contract & Bypassing `test_a7a`.** Live `POST /api/v1/auth/login/` with evil sibling `Origin` returned `403 {"error":{"code":"cross_site_request_refused","message":"..."}}` with **no `details` key** (`Verified Live`). AST scan found **28 sites** across 7 view modules omitting `details`. `test_a7a` missed them because it asserted `all(isinstance(v, ast.Attribute) for v in value.values)`. | Route all 28 literals through `_typed_envelope` / include `"details": {}` and broaden `test_a7a` to forbid any `{"error": ...}` dict missing `"details"`. |
| **L-02** | **Low** | `auth_service.py:882-883`, `mfa_service.py:1063`, `mfa_service.py:577` | **MFA Hygiene Residuals.** (1) Re-auth lockout keys on `user.pk` rather than `sid`, allowing a stolen access token to lock the real user out of password/MFA changes for 15-min intervals (`P335 §3` registered). (2) Step-up window is per-user across organisations (`P335 §3` registered). (3) No endpoint/UI to regenerate recovery codes or view remaining count without full re-enrolment. | Key re-auth lane on `sid` (with `user.pk` fallback), optionally scope step-up by `org_id`, and add recovery-code regeneration (`v1.2.109` scope). |

---

## 5. Deep Dive: GST Return & InvoiceNow Regulatory Compliance

### 5.1 Live-Verified GST & InvoiceNow Closures (`P330`–`P335`)
1. **Below-Direct Box 7 GL Reduction (`Verified Live`):** On synthetic org Q1 2026 (`SR` S$1,500 + `ZR` S$500 + `ES` S$300 + `TX` S$200 [input tax S$18.00] + `TX-RE` S$100 + `RS` S$400), overriding Box 7 down to `10.00` posted `apportionment_gl: {"posted": true, "direction": "reduction", "derived": "-8.00"}`, leaving Trial Balance GL `1600` (`GST Input Tax`) at **`10.0000`** (`debit 18.00 - credit 8.00`) — exact match to filed Box 7. Amending and filing F7 with Box 7 = `12.00` reversed the F5 entry (`supersession_reversal: {"posted": false, "skip_reason": "already_reversed"}` because `amend_return` already reversed it), posted `reduction -6.00`, and left GL `1600` at **`12.0000`**.
2. **Filed-Return Immutability & Snapshot Persistence (`Verified Live`):** Recomputing a `FILED` return returned `409 return_filed_immutable`. Fresh `GET` after filing preserved `filing_declaration.computed_snapshot`, `overrides` (`computed: 57.1500` vs `filed: 10.00`), and F7 `supersession_reversal`.
3. **InvoiceNow Reverse-Charge (`RS`) & BCRS Deposit Exclusions (`Verified Live`):** On `/peppol/invoice-now-coverage/`, `BILL-00001` (`RS`) classified as `OUT_OF_SCOPE` (`net_amount: 400.0000`, `gst_amount: 0.0000`) with explicit IRAS exclusion reason; `INV-00001` (`SR` S$1,500 + BCRS S$10.00 posted to `2510`) recorded `net_amount: 1500.0000` (`gst_amount: 135.0000`), excluding the S$10.00 BCRS pass-through.

### 5.2 Remaining Regulatory & Accounting Gaps

| ID | Severity | Location | Finding & Regulatory Impact | Recommended Fix |
|---|---|---|---|---|
| **H-02** | **High** | `coverage_service.py:507-514, 782-789` | **InvoiceNow Coverage Period Membership Reuses F5 Tax-Point Clock.** `build_coverage_ledger` filters on `COALESCE(tax_point_date, issue_date)`. Under IRAS InvoiceNow rules, transmission timing follows **invoice issuance date** (or accounting posting date for purchases), not the F5 GST tax-point clock (which shifts when advance payments occur). | Decouple InvoiceNow coverage period membership to a direction-aware issuance/accounting-posting date while keeping F5 tax-point strictly for F5 boxes. |
| **H-03** | **High** | `coverage_service.py:146-170, 349-386` | **InvoiceNow Lacks Effective-Dated 2025–2031 Mandate Cohorts & Entity Exclusions.** No model/service rule evaluates GST registration date, voluntary early-adopter cohort (May 2025), new voluntary registrants (Nov 2025), compulsory cohorts (Apr 2026+), or non-taxable/overseas entity exclusions; existing small registrants' 2026 invoices appear as subject to InvoiceNow deadlines. | Add effective-dated cohort rules and entity/transaction exclusion predicates with `UNKNOWN_REVIEW_REQUIRED` fallback, gated by tax-owner sign-off. |
| **H-04** | **High** | `return_service.py:3185-3202, 4950-5070` | **Filed Figures Never Reconciled to GL `1600`/`2600`; Apportionment Errors Swallowed; Payments Write No GL Entry.** (1) `file_return` wraps `post_apportionment_adjustment` in `except Exception:` (swallowing unexpected failures as `skip_reason: "posting_error"` without blocking filing or warning on Box 6/7 vs GL `2600`/`1600` divergence). (2) `pay_return` / `record_allocation` record settlement metadata on `gst.return` / `gst.settlement_allocation` without posting `Dr 2600 / Cr 1600 / Bank` clearing entries, leaving GST control accounts un-cleared in GL. | Add pre-filing GL `1600`/`2600` vs Box `7`/`6` variance check (require explicit acknowledgement or block), fail closed or require manual override on apportionment failure, and post settlement clearing journals when GST is settled. |
| **M-02** | **Medium** | `return_service.py:1887, 2812` & **Verified Live** | **Boxes 11 & 12 Never Affect Box 8 Net GST.** Live test overriding `box11_bad_debt_relief: "50.00"` left `box7_input_tax_claimable` at `36.0000` and `box8_net_gst` at `135.0000` (`Verified Live`). Under IRAS F5 rules, bad-debt relief (Box 11) and pre-registration input tax (Box 12) are part of claimable input tax (included in Box 7 or net adjustment, depending on box-mapping). | Obtain tax-owner confirmation on IRAS Box 7/11/12 mapping (whether Box 11/12 feed Box 7 or represent memo disclosures) and enforce consistent Box 8 arithmetic. |
| **M-03** | **Medium** | `apps/banking/services/payment_service.py:784-787` | **Partial Deposit Shifts 100% of Invoice `tax_point_date`.** Receiving a partial deposit before `issue_date` sets `document.tax_point_date = payment.payment_date`, pulling 100% of the invoice's output tax into the earlier quarter rather than apportioning output tax to the deposit amount received (IRAS earlier-of rule applies only to the amount received). | Apportion advance-receipt GST by payment amount (separate deposit tax-point recognition) rather than shifting the full invoice's `tax_point_date`. |
| **I-01** | **Info** | `return_service.py` / `calculation_service.py` | **Pending Tax/Accounting Owner Confirmations:** Exact treatment of Boxes 9–15, MES imports in Box 5, Reg 35 incidental exempt supplies, F8 OMV > S$10,000 retained-asset threshold, and F7 5%-of-Box-4 concession wording (`P335 §3`). | Track formal tax-owner sign-off before statutory production use. |

---

## 6. Operational, Deployment, Security & Governance Findings

- **`C-02` (Critical) — Historical Credential Exposure Remains an Unclosed Incident:** While HEAD `337cf87a` contains zero active `dckr_pat_[A-Za-z0-9_-]{20,}` literals (`Verified Source`), the historical Docker Hub PAT (`4862665f`) and refresh JWT remain in public git history without published evidence of Docker Hub token revocation, image-layer credential audit, session-lineage purge, or git history rewrite (`Unverifiable-Here`).
- **`H-01` (High) — Public Mirror Development Posture (`Verified Live`):** Live HTTP probes confirmed:
  - `GET /health/` returns `200` with unauthenticated `audit_emit` and `breach_corpus` (`password: {loaded: false}`, `email: {loaded: false}`), and no `build_sha`.
  - `GET /api/v1/auth/mfa/status/` (and `/api/v1/does-not-exist-audit-probe/`) returns Django's yellow `DEBUG=True` technical 404 HTML disclosing the entire `config.urls` pattern list, `__debug__/`, and internal `http://localhost/...`.
  - `GET /admin/login/` returns `200` and sets a non-`Secure` `csrftoken` cookie.
  - `POST /auth/login/` sets `refresh_token` (`HttpOnly; SameSite=Lax; secure=False`) and `session_hint` (`Domain=.jesspete.shop; secure=False`).
  - `https://ledgersg.jesspete.shop/login/` serves Next.js Turbopack HMR, `next-devtools`, and `react-dom_development` bundles (`hmr: True`), and WebAuthn defaults to `rpId="localhost"`.
- **`M-05` (Medium) — `main` Branch Unprotected (`Verified Live`):** `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` returned `{"name": "main", "protected": false}` today, leaving force-push / unreviewed commits / audit-history edits unblocked.
- **`M-06` (Medium) — `scripts/compact_demo_substrate.py:536` Redis Auth Gap (`Verified Source` + `log_status` Addendum 18):** `sweep_cache_keys()` opens `redis_lib.Redis(host=host, port=port, db=db_num)` without passing the password from `REDIS_URL`, failing with `Authentication required` on password-protected Redis instances (observed live on Hostinger VPS Addendum 18).
- **`M-07` (Medium) — `scripts/atomic_error_lint_p159.py` Assigned-Write Blindness & Python 3.12 Requirement (`Verified Source` + `Local Run`):** `_is_write_call()` only inspects `ast.Expr` nodes, missing assigned writes (`row = Model.objects.create(...)`); additionally, running under Python 3.11.2 fails with `SyntaxError` on `return_service.py:4221` (PEP 701 multiline f-string).
- **`L-03` (Low) — Web CSP Cloudflare Beacon & `_cors_allows` Case Handling (`Verified Source`):** `apps/web/src/lib/csp.ts` omits `static.cloudflareinsights.com` (blocking Cloudflare's injected RUM beacon if enabled); `_same_site.py:_cors_allows()` compares `urlsplit(origin).netloc` without `.lower()` (conservative fail-closed if mixed-case Host is sent).
- **`L-04` (Low) — Unverified Local Suites & `pillow==13.0.0` Watch:** Full backend `pytest` (5,750), `vitest` (1,506), Playwright (92), and PG17 drills could not run in this sandbox (`Unverifiable-Here`); `pyproject.toml` still pins `weasyprint==70.0` (indirect `pillow==13.0.0` advisory watch).

---

## 7. Prior-Round Audit Resolution Matrix (All 7 Specified Reports)

We audited every unique root-cause finding across `2026-12-28_3.md`, `2026-12-28_4.md`, `2026-12-29_1.md`, `2026-12-29_2.md`, `2026-12-29_3.md`, `2026-12-29_4.md`, and `2026-12-29_5.md` against HEAD `337cf87a` and the live `cda8ce52` mirror:

| Prior Report ID(s) | Finding Summary | Current Status at HEAD `337cf87a` | Evidence & Notes |
|---|---|---|---|
| **28_3 / 28_4 / 29_1–5 `C-01`** | Live public API signs JWTs with repo-published `runner_default` key; incomplete production Fernet/testing-key denylists | **PARTIALLY RESOLVED (Production gates closed; Public mirror STILL OPEN — Critical)** | Production `E095–E100` now denylist `testing.py` keys and decoded Fernet bytes (`P330`/`P333`, `Verified Source`). Public API still signs with `runner_default` (`Verified Live` via offline HMAC). |
| **28_3 / 28_4 / 29_1–5 `C-02`** | Historical Docker Hub PAT & refresh JWT in git history without closure proof | **STILL OPEN (Critical)** | Clean at HEAD (`0` active `dckr_pat_*` literals, `Verified Source`); no revocation, image-audit, or history-scrub proof. |
| **28_3 / 28_4 / 29_1–5 `C-03` & 29_4 `H-05`** | `z_sandbox_db_backup_RESTORE_RUNBOOK.md` & `z_sandbox_pg_complete_database_recovery.py` double-suffix `test_ledgersg_dev` and drop live DBs before replay | **RESOLVED (`Verified Source`)** | `P330`/`P333` rewrote both artefacts: word-boundary `\b` rewrite, fresh `*_restore` replay + census/parity verification BEFORE `dropdb`/rename, `ERR`/`EXIT` API-restart traps, graceful skip when live DB unreadable. |
| **28_3 / 28_4 / 29_1–5 `H-01`** | Public mirror runs dev profile (`DEBUG=True` 404, `/admin/`, Next dev/HMR, non-`Secure` cookies, unauth `/health/` telemetry, unloaded breach corpora, `rpId=localhost`, MFA-less Owner) | **STILL OPEN (High — `Verified Live`)** | Confirmed unchanged live on `ledgersg.jesspete.shop` and `ledgersg-api.jesspete.shop` (CORS exact-origin and `session_hint` domain reload hold). |
| **28_3 / 28_4 / 29_1–5 `H-02` / `H-03`** | InvoiceNow period keys on F5 tax point; missing 2025–2031 cohorts; `RS` reverse-charge misclassified `STANDARD_RATED`; BCRS deposit inflates `net_amount` | **PARTIALLY RESOLVED (`RS` & BCRS FIXED `Verified Live`; Tax-Point Clock & Cohorts STILL OPEN — High)** | `P330` excluded `RS` (`OUT_OF_SCOPE` with IRAS text) and BCRS deposit from `net_amount` (`1500.0000`), both `Verified Live`. Period clock (`COALESCE(tax_point_date, issue_date)`) and 2025–2031 cohorts remain open (`H-02`, `H-03`). |
| **28_3 `H-05` / 29_1,5 `H-02` / 29_4 `H-04`** | Below-direct Box 7 override leaves GL `1600` diverged from filed Box 7 (`derived_negative` skip) | **RESOLVED (`Verified Source + Verified Live`)** | `P330` posts controlled reduction (`Cr 1600 / Dr direct pool`). Verified live on both F5 (`10.00` filed = `10.0000` GL) and F7 (`12.00` filed = `12.0000` GL). |
| **28_4 `H-04` / 29_3 `H-04` / 29_2 `L-02`** | ORM retention parity (`Payment.org`, `InvoiceLine`, `JournalLine`, `PaymentAllocation` `CASCADE` vs `PROTECT`) | **RESOLVED (`Verified Source`)** | `Payment`, `InvoiceLine`, `JournalLine`, `PaymentAllocation`, and P325 statutory models now use `on_delete=models.PROTECT` (`Verified Source`). |
| **28_4 `M-01` / `M-02`** | F7 `supersession_reversal` not persisted on fresh GET; org root PATCH silently drops settings keys with `200` | **RESOLVED (`Verified Live`)** | Fresh GET on F7 retains `supersession_reversal`; org PATCH with `gst_scheme` returns `400 validation_error` (`Verified Live`). |
| **29_1,2,5 `M-01` / 29_4 `M-05`** | `populated_upgrade_parity.py` silently skips missing appliers & starts at `v1.2.102` | **PARTIALLY RESOLVED (`Verified Source`)** | `P330` fails closed on missing appliers & covers `v1.2.102 → v1.2.108` (`THE_CHAIN` ×6). Pre-`v1.2.102` (`v1.2.89`) multi-rung history replay remains deferred to CI. |
| **29_1,2,5 `M-02` / 29_4 `M-04`** | Default `invoice-now-coverage/` read unbounded when `?limit=` omitted | **RESOLVED (`Verified Source`)** | `P330` enforces bounded windowing in `coverage_position()` + relative `pagination` envelope (`?limit=1` verified live). |
| **29_1,2,3 `M-03`/`M-01`/`M-04`** | `main` branch protection disabled (`protected: false`) | **STILL OPEN (Medium — `Verified Live`)** | Confirmed `protected: False` via GitHub API on 2026-12-30. |
| **29_1,2,4,5 `L-01`** | `decimal-gate.ts` throws `RangeError` on `1e-999999999` / `0e999999999` | **RESOLVED (`Verified Local`)** | `P330` added `MAX_EXPANSION_DIGITS = 64`; verified in Node returning `dp: null` cleanly. |
| **29_4 `M-01` / `M-02`** | Passkey-only lockout has no exit on password reset / admin unlock; web login shows `webauthn_locked` as invalid credentials | **RESOLVED (`Verified Source`)** | `P330` calls `webauthn_service._reset_live_set_ladder(user)` on reset/unlock; `login/page.tsx` handles `webauthn_locked` and `mfa_state_changed`. |
| **29_4 `M-03`** | No web step-up prompt for `gst_amend` | **RESOLVED (`Verified Source`)** | `P330`/`P335` added `StepUpPrompt` (`gst_amend`) and step-up lane org-switch reset in `reports-client.tsx`. |
| **29_4 `L-02` / `L-03` / `L-06`** | Stolen token locks account via re-auth; cookie endpoints CSRF-exposed; `RECOVERY_CODE_USED` dropped | **RESOLVED (with `L-02` residual)** | `P334`/`P335` added cache `reauth_locked` lane; `P333`–`P335` added `Sec-Fetch-Site` + `Origin` guard; `P331` (`v1.2.107`) added `RECOVERY_CODE_USED` to `audit.append_event`. *(Remaining: re-auth keys on `user.pk`, `_same_site.py:144` omits `details`.)* |
| **29_4 `S-1`, `S-4`, `S-5`** | `chk_igds_evidence` `NOT VALID`; schema head `DROP SCHEMA` unguarded; `ledgersg_app` `INSERT` on `audit.event_log` | **RESOLVED (`Verified Source`)** | `P332` (`v1.2.108`) + `P334` value-checked reload guard closed all three. |
| **29_4 `L-04`, `L-05`, `H-06`, `M-06`–`M-09`, `L-08`–`L-11`** | `service.py` skips boot gates; per-org step-up; GL `1600`/`2600` & payment reconciliation; Boxes 11/12; deposit tax point; `compute_f5_return` drift; `request_f7`/`amend` strict MFA | **STILL OPEN** | Carried in this report as `H-04`, `H-05`, `H-06`, `M-02`, `M-03`, `M-04`, `L-02`. |

---

## 8. Prioritized Remediation Roadmap

1. **Immediate Containment (`C-01`, `C-02`, `C-03`, `H-01`):**
   - Place Cloudflare Access (or IP allowlist) in front of `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/`, or take the dev mirror offline.
   - Rotate `SECRET_KEY`, `MFA_ENCRYPTION_KEY`, `AP_ENCRYPTION_KEY`, `MFA_RECOVERY_PEPPER`, and `demo@ledgersg.sg` credentials; purge active sessions; revoke the historical Docker Hub PAT (`4862665f`) and inspect published image layers.
   - Enable GitHub branch protection on `main` (`M-05`) requiring PR reviews and CI status checks.
2. **Pre-Release Backend & Security Fixes (`H-05`, `H-06`, `M-01`, `M-06`, `M-07`, `L-01`):**
   - Enforce `E095–E100` and `REQUIRE_FILING_MFA=True` in `config/settings/service.py` (or deprecate it in favor of `production.py`).
   - Add `REQUIRE_FILING_MFA` enforcement to `amend_return` and `request_f7` (plus `require_step_up` on `request_f7`).
   - Fix all **28 view error responses** missing `"details": {}` (starting with `_same_site.py:144`) and tighten `test_a7a` AST check.
   - Apply `v1.2.109` schema rung: remove `INSERT` from `ALTER DEFAULT PRIVILEGES IN SCHEMA audit` and fix `gst.compute_f5_return` due-date + reverse-charge document-type filters.
   - Pass Redis URL credentials in `scripts/compact_demo_substrate.py:536` and support `ast.Assign` writes in `scripts/atomic_error_lint_p159.py`.
3. **Regulatory & Accounting Sign-Off (`H-02`, `H-03`, `H-04`, `M-02`, `M-03`, `I-01`):**
   - Reconcile filed Boxes 6/7 to GL `2600`/`1600`, stop swallowing apportionment errors silently, and post GL clearing journals for GST payments.
   - Obtain tax-owner ruling on Boxes 11/12 net GST arithmetic and partial-deposit tax-point apportionment.
   - Re-key InvoiceNow coverage period membership to issuance/posting date and implement effective-dated 2025–2031 mandate cohorts.
