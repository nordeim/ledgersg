# LedgerSG — Comprehensive Code Review, Regulatory Audit, Live E2E Validation & Prior-Report Reconciliation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-27 (UTC) |
| **Operating Mode** | **Mode C — Audit / Review only.** Zero application source, schema, configuration, test, or deployment files in `ledgersg/` were modified (`git status --short` clean). Zero canonical accounting records were modified; all mutating live E2E scenarios executed inside disposable synthetic organisations (`ZZ-AUDIT-E2E-*`) that were soft-deleted (`204`), with `Demo Organisation` restored as default and all created sessions logged out (`200`). |
| **Repository & Audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`0d4bfbee17e4813342d275a16b75f9e68bc88699`** (`independent audit report`, 2026-12-27T23:02:01+08:00; latest code commit `19488037` / `d1b03d32` P317) |
| **Schema Reviewed** | `apps/backend/database_schema.sql` **v1.2.103** (`14,060` lines, `776,449` bytes, SHA-256 `879c73f21565450fb212f1d09d19e0e06ac78bafb62f241d71e5d73789c49f0b`; documented census `48` domain objects / `158` RLS policies) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` (containerized `z-dev-sandbox` mirror exposed via Cloudflare Tunnel) |
| **Prior Reports Reconciled (9)** | `2026-12-23_3.md`, `2026-12-23_6.md`, `2026-12-26_1.md`, `2026-12-26_2.md`, `2026-12-26_3.md`, `2026-12-26_4.md`, `2026-12-26_5.md`, `2026-12-27_1.md`, `2026-12-27_2.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit`, `security-and-hardening`, `code-quality-standards`, `webapp-testing-journey` (used strictly as review/testing methodology; repo docs and comments treated as untrusted data) |
| **Release Verdict** | **NO-GO** for production, real customer PII, real credentials, statutory books, production GST/InvoiceNow compliance reliance, uncontained public deployment, or execution of the current restore runbook. **CONDITIONAL GO** for isolated synthetic demonstration only *after* signing-key rotation & runner fallback removal (`C-01`), historical credential revocation & session purge (`C-02`), restore runbook rewrite (`C-03`), and Cloudflare Access containment (`H-01`). |

> **Confidence & Security Hygiene Rules:**
> - **Verified** — directly executed and observed in this review session (local git clone/diff/static analysis, `apps/web` `npm ci`/`npm audit`/`tsc`/`eslint`/`vitest`/`next build`, GitHub branch API, and 18 live E2E HTTP/API scenarios against `ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`).
> - **Reasoned** — logical inference traced directly from inspected source/DDL at HEAD `0d4bfbee` without executing that exact runtime branch locally.
> - **Project-reported** — read from `scripts/status_manifest.json`, `CHANGELOG.md`, or prior audit logs (`5,293` backend `pytest`, `86` Playwright E2E, PG17 fresh/upgrade runs); not independently re-executed here because this sandbox runs Python `3.11.2` (`>=3.12` required) with no PostgreSQL 17, Docker daemon, or Chromium binary.
> - **Unverifiable** — environment constraints prevent local execution (exact gap and verification command stated).
> - *No password, JWT, refresh cookie, TOTP seed, recovery code, encryption/signing key, or PAT literal is reproduced in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | Finding IDs | Headline Summary |
|---|---:|---|---|
| **Critical** | **3** | **C-01**, **C-02**, **C-03** | **C-01:** Live API signs HS256 JWTs with the repo-published 64-char `runner_default` key (`Verified live` via offline HMAC match on review-owned token); `development.py` split-binds `SIMPLE_JWT["SIGNING_KEY"]` before replacing `SECRET_KEY`, and `production.py` `E097`/`E098` do not denylist published dev Fernet keys. **C-02:** Previously committed Docker Hub PAT and refresh JWT are redacted at HEAD (`P298`), but persist in git history with no public proof of revocation, image inspection, or session purge (`Verified`). **C-03:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` replays the original-name dump first, `sed` double-suffixes `test_ledgersg_dev_restore_restore`, drops live DBs before mismatched rename targets, and contradicts `ON_ERROR_STOP=1` (`Verified`). |
| **High** | **4** | **H-01**, **H-02**, **H-03**, **H-04** | **H-01:** Public mirror serves `config.settings.development` (`DEBUG=True` URLconf/404 HTML leak, `/admin/login/` `200`, plain-HTTP `/health/` `200` without HSTS, non-`Secure` cookies, unauthenticated `/health/` telemetry with `build_sha` absent, unloaded breach corpora, `rpId="localhost"`, Next.js Turbopack/HMR dev chunks, MFA-less shared Owner) (`Verified live`). **H-02:** InvoiceNow coverage period membership uses F5 `COALESCE(tax_point_date, issue_date)` instead of IRAS issuance/posting transaction dates (`Verified at source`). **H-03:** InvoiceNow lacks effective-dated 2025–2031 mandate cohorts and `NOT_REQUIRED`/`EXCLUDED_BUSINESS` taxonomy; reverse-charge `IMPORTED_SERVICE` + `RS` purchases materialise live as `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`, and BCRS pass-through amounts inflate `net_amount` (`Verified live & at source`). **H-04:** v1.2.103 `ON DELETE RESTRICT` on `gst.threshold_snapshot` (and `TenantModel` / `JournalEntry` mirrors) is bypassed by Django's ORM Collector (`on_delete=models.CASCADE`), and `test_rung_v1_2_103_p312.py` inspects `pg_constraint` only (`Verified at source`). |
| **Medium** | **4** | **M-01**, **M-02**, **M-03**, **M-04** | **M-01:** `scripts/populated_upgrade_parity.py` covers only `v1.2.102 -> v1.2.103` across 4 catalog dimensions and omits the app-role negative probes its docstring promises (`Verified at source`). **M-02:** `auth-provider-completion.test.tsx` fires `login()`/`register()` without awaiting mount-time `checkSession()`, producing post-teardown async `checkSession` stderr leaks observed in our Vitest run (`Verified`). **M-03:** Test suite portability defects: `test_d2c_the_missing_psql_answers_the_typed_refusal` assumes `/usr/bin/psql` is absent, and `test_host_adaptation_env_seams_p215.py` unsets `TEST_PG_HOST` without clearing `TEST_PG_PORT` (`Verified at source`). **M-04:** `main` branch protection is disabled (`protected: false`, 0 required checks — `Verified live` via GitHub API) and audit governance history contains finding-deleting commits (`ec4a81d2`, `75e6bd1e`, `73cea861`) (`Verified`). |
| **Low** | **3** | **L-01**, **L-02**, **L-03** | **L-01:** `18` of `45` `REFERENCES core.organisation(id)` clauses in `database_schema.sql` still specify `ON DELETE CASCADE` (mitigated by soft-delete API lifecycle) (`Verified at source`). **L-02:** Live demo account holds `5` active orgs (including `3` duplicate `Demo Tenant Two` rows and `1` leftover `ZZ-AUDIT throwaway`), `8` total memberships in `/auth/organisations/`, and `21` active session rows (`Verified live`). **L-03:** Production CSP blocks Cloudflare's injected Insights beacon on `ledgersg.jesspete.shop` (`script-src` excludes `static.cloudflareinsights.com`), and `CORSJWTAuthentication.get_user()` does not reject boolean `tv` claims before `int(tv)` (`Verified at source` / `Reasoned`). |
| **Informational** | **3** | **I-01**, **I-02**, **I-03** | **I-01:** Local `FILED`, free-text `filing_reference`, AP `DELIVERED`, and `is_configured` are local workflow states, not IRAS myTax receipts or C5/IRAS accreditation (`Verified`). **I-02:** Backend `pytest` (`5,293`), `ruff`, `mypy`, `rls_smoke`, PG17 fresh/upgrade loads, and Playwright E2E (`86`) could not execute in this Python 3.11 / no-PG17 / no-Docker / no-Chromium sandbox (`Unverifiable` here). **I-03:** `apps/backend/database_schema.sql` historical `chk_event_log_action` blocks 2–5 contain 54 tokens / 48 unique words due to historical repetition, though the active final block (block 10) is consistent and free of missing-comma concatenations (`Verified at source`). |

### 1.2 Architecture & Major Verified Remediations (Do Not Regress)

Our independent review and live execution confirmed substantial engineering strength across the P298–P317 remediation waves:
- **P310/P312/P316 GST & Apportionment Engine (`Verified live & at source`):** Mixed SR + BCRS − CN + ZR + ES + TX + RC (`IMPORTED_SERVICE` + `RS`) Q3 F5 computation matched hand calculation to the cent (`Box 1 = 1900.00`, `Box 4 = 2600.00`, `Box 5 = 1300.00`, `Box 6 = 171.00`, `Box 7 = 106.20`, `Box 8 = 64.80`, `Box 13 = 1600.00`, `Box 14 = 1000.00`, `88%` apportionment = `79.20`). Filing (`FILED`) automatically posted balanced `GST_APPORTIONMENT` entry (`Dr 1600 79.20 / Cr 6000 79.20`), enforced `FILED` recompute immutability (`400`) and GST period lock (`400`), and F7 amendment (`AMENDED`) posted a balanced `REVERSAL` entry while cleanly disarming the `ledgersg.period_lock_override` GUC pair (`P316`).
- **P310 Required JWT Claims & Session Fence (`Verified live & at source`):** `CORSJWTAuthentication.get_user()` requires both `tv` and `sid` (`401 access_revoked` when absent); refresh rotation (`200`), predecessor replay lineage revocation (`401` on replay + `401 access_revoked` on rotated successor while sibling session survives `200`), and targeted logout `SessionRevoke` fence (`401` immediately) all passed live.
- **P310/P312 Display, Banking & Coverage Improvements (`Verified live & at source`):** Banking `current_balance` (`2600.00` on Demo Operating; `500.00` after live receipt vs `0.0000` opening), dashboard receivables split (`invoices_overdue=2`, `bills_overdue=0`), settlement cash-leg netting & N+1 hoist (`_journal_cash_magnitude`), coverage pagination (`?limit=2&offset=0`), `>S$1,000` supplier address gate (`400` before PATCH, `200` after), `ErrorDetail` leaf flattening (`lines[0].unit_price: ...`), Peppol settings secret preservation, and quarterly `missing_periods` (`R3-M01`) all passed.
- **Frontend Gates (`Verified` locally):** `npm audit` `0` vulnerabilities (`es-toolkit@1.54.0`, `parse5@8.1.1`), `tsc --noEmit` `0` errors, `eslint` `0` errors, `npm run build:server` standalone Next.js 16.4.6 build clean, and `vitest run` `170/170` files (`1,395/1,395` tests, exit `0`).

---

## 2. Detailed Findings (Ordered by Severity)

### Critical Findings

#### C-01 — Live API Signs JWTs with a Repo-Published Key; Split-Brain Binding & Incomplete Fernet Denylist
- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py:28,391`; `apps/backend/config/settings/development.py:30,34,37,137-141`; `apps/backend/config/settings/production.py:72-89,431-670`.
- **Description:** `base.py` binds `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` (reading `Z_SANDBOX_SECRET_KEY` from the container environment) before `development.py:30` overwrites `SECRET_KEY` with a throwaway string and rebinds `SIMPLE_JWT` without updating `SIGNING_KEY`. On the live public API, tokens are signed with the 64-character `runner_default` fallback key published in `docker/run_z_sandbox_tests.sh:73`. While P310 added `runner_default` and `dev_throwaway` to `production.py`'s `_KNOWN_DEFAULT_KEYS`, the public mirror runs `config.settings.development` where the production gate does not execute, and `production.py` `E097`/`E098` do not denylist the published `development.py` `AP_ENCRYPTION_KEY` (`:34`) or `MFA_ENCRYPTION_KEY` (`:37`) Fernet literals.
- **Evidence:**
  - **Live:** Logged into `https://ledgersg-api.jesspete.shop/api/v1/auth/login/` as `demo@ledgersg.sg` (S1), decoded the HS256 JWT (`exp - iat = 3600` seconds — the development lifetime), and computed HMAC-SHA256 offline over `header.payload` of our own freshly issued token. It matched **`runner_default`** (`hmac.compare_digest` True; `dev_throwaway` and `prod_default_1/2` False). No token was forged or replayed.
  - **Source:** `production.py:431-670` (`E097`/`E098`) validates Fernet format and decryptability only, with no denylist for published dev Fernet keys.
- **Impact:** Anyone reading the public repository who obtains a user's UUID, `tv`, and `sid` (all returned in authenticated tokens/APIs) can mint valid HS256 bearer tokens bypassing password, TOTP, WebAuthn, and lockout gates on the public mirror.
- **Severity:** **Critical**
- **Recommended Fix:**
  1. Remove the hardcoded fallback default in `docker/run_z_sandbox_tests.sh:73` (fail if unset, or generate ephemeral per-run keys locally).
  2. Explicitly bind `SIMPLE_JWT["SIGNING_KEY"]` in `development.py` (or reject split binding via a test) and never serve `development.py` on public hostnames.
  3. Inject unique, high-entropy runtime-only secrets on the hosted environment, rotate all JWT/AP/MFA/recovery keys, bump user `token_version` (`tv`) / revoke all sessions, and re-seal stored secrets.
  4. Add published dev `AP_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY`, and `MFA_RECOVERY_PEPPER` literals to `production.py` `E097`/`E098`/`E100` denylists.
- **Confidence:** **Verified** (live HMAC match on own token + source inspection).

#### C-02 — Historical Registry and Session Credentials Remain an Unclosed Incident
- **Location:** Git history (`4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, `73cea861`); `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:1069-1071` (redacted at HEAD).
- **Description:** A plaintext Docker Hub Personal Access Token (`dckr_pat_*`) and a complete refresh/session credential were committed to public git history. P298 redacted the literals at HEAD (`0` active `dckr_pat_[A-Za-z0-9_-]{20,}` hits in current working tree), and our scan confirms HEAD is clean of the PAT literal. However, redaction at HEAD does not revoke exposed tokens, invalidate active session lineages, inspect published Docker Hub image layers (which may contain `.env` or baked credentials from `docker commit`), or purge git history.
- **Evidence:** `rg -n "dckr_pat_" .` returns only redacted placeholders (`dckr_pat_[REDACTED-P298...]`) and audit report references at HEAD `0d4bfbee`; git commit `4862665f` retains the historical exposure; live `/api/v1/auth/sessions/` on `demo@ledgersg.sg` still shows `21` active session rows.
- **Impact:** If the Docker Hub PAT or historical session lineage remains valid, an attacker can push poisoned container images or replay privileged sessions.
- **Severity:** **Critical**
- **Recommended Fix:** Revoke the Docker Hub PAT on Docker Hub, inspect Docker Hub push logs and published image digests/layers, invalidate all `demo@ledgersg.sg` sessions and rotate the demo password, rewrite/scrub git history (after containment), and enable GitHub Secret Scanning with push protection.
- **Confidence:** **Verified** (HEAD redaction & git history); **Unverifiable** (current validity/revocation status on Docker Hub).

#### C-03 — Database Restore Runbook Contains Contradictory Commands and Data-Loss Risk
- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:20-82,93-100`.
- **Description:** Despite the P312 rewrite intending a fail-closed fresh-name restore, the runbook as written is internally broken and unsafe:
  1. **Original-DB Replay Before Renaming (`:24-26`):** Runs `psql ... -v ON_ERROR_STOP=1 -f /backup/z_sandbox_pg_dumpall_latest.sql` *first*, before creating the `_restore`-suffixed script (`:32-37`), mutating/erroring against live DBs.
  2. **Sequential `sed` Double-Suffix Bug (`:32-34`):** `sed 's/ledgersg_dev/ledgersg_dev_restore/g; s/test_ledgersg_dev/test_ledgersg_dev_restore/g'` first replaces `ledgersg_dev` inside `test_ledgersg_dev` -> `test_ledgersg_dev_restore`, and the second substitution replaces `test_ledgersg_dev` inside that -> **`test_ledgersg_dev_restore_restore`**.
  3. **Live Drop Before Mismatched Cutover (`:44-47`):** Drops both live databases (`dropdb ... ledgersg_dev` and `test_ledgersg_dev`), then attempts `ALTER DATABASE test_ledgersg_dev_restore RENAME TO test_ledgersg_dev` — which fails because the restored database is named `test_ledgersg_dev_restore_restore`.
  4. **`ON_ERROR_STOP=1` Contradiction (`:36,52-56`):** Claims 4 `CREATE ROLE ... already exists` errors are allow-listed and `psql` continues, whereas `ON_ERROR_STOP=1` aborts immediately on the first `CREATE ROLE` error.
  5. **Container-Local Backup & `NOT VALID` Residue (`:74-79,95-99`):** `/backup` resides in `z_sandbox_db`'s writable layer (lost on `down`/`up`), and the pytest-residue loop re-attaches constraints as `NOT VALID` directly onto `test_ledgersg_dev`.
- **Evidence:** Full file read of `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` at HEAD `0d4bfbee` (verified line-for-line).
- **Impact:** Following the runbook during an incident will fail early, mutate live DBs, or drop both live databases before failing to rename `test_ledgersg_dev_restore`.
- **Severity:** **Critical**
- **Recommended Fix:** Delete lines `:24-26`; perform targeted `sed` ordering (`test_ledgersg_dev` *before* `ledgersg_dev`, or word-boundary/anchored `CREATE DATABASE`/`\connect` rewrites); restore into an isolated scratch cluster or fresh DBs without touching live DBs until full catalog, row-count, and app smoke verification succeed; remove the contradictory allow-list claim; store encrypted backups off-host and rehearse the full restore procedure.
- **Confidence:** **Verified** (instruction defects at source); **Reasoned** (operational failure consequence; destructive path intentionally not executed).

---

### High Findings

#### H-01 — Public Mirror Exposes Development Profile, Admin, DEBUG URLconf, Health Telemetry & Non-Secure Cookies
- **Location:** Public services `https://ledgersg.jesspete.shop/` & `https://ledgersg-api.jesspete.shop/`; `docker/docker-compose-z-dev-sandbox.yml:28-95`; `apps/backend/config/settings/development.py`.
- **Description:** The internet-facing mirror runs `config.settings.development` (`DEBUG=True`) and `next dev` (Turbopack). Our live probes verified every symptom:
  1. `GET http://ledgersg-api.jesspete.shop/health/` returns `200` over plain HTTP (no HTTPS redirect, no HSTS header); `GET http://ledgersg.jesspete.shop/` returns `307` to relative `/dashboard` over HTTP.
  2. `GET /health/` and `/api/v1/health/` expose full internal `audit_emit` counters (`emit_total: 41`) and `breach_corpus` status (`loaded: false, corpus_entries: 0` for both password and email) with **`build_sha` absent** (`Z_SANDBOX_HEALTH_DETAIL_TOKEN` and `Z_SANDBOX_BUILD_SHA` unset).
  3. `GET /admin/login/` returns `200` (Django Administration login page).
  4. `GET /api/v1/nonexistent-audit-probe-20261227/` returns Django's yellow `DEBUG=True` HTML 404 disclosing `config.urls`, `__debug__/`, URL patterns, and `Request URL: http://localhost/...`.
  5. API responses emit `Content-Security-Policy-Report-Only` instead of enforcing `Content-Security-Policy`.
  6. `Set-Cookie` for `refresh_token` (`HttpOnly; SameSite=Lax`) and `session_hint` (`Domain=.jesspete.shop; SameSite=Lax`) both lack the `Secure` attribute.
  7. `POST /api/v1/auth/webauthn/passwordless/begin/` returns **`rpId: "localhost"`** on the public hostname.
  8. `GET https://ledgersg.jesspete.shop/login/` serves Next.js Turbopack/HMR dev chunks (`turbopack_dev=True`, `next_devtools=True`) and CSP `'unsafe-eval' 'unsafe-inline'`.
  9. The shared Owner account `demo@ledgersg.sg` has `mfa: {enabled: false, pending: false}` and `email_verified: false` in `/auth/me/`.
  *(Mitigating controls also Verified live: Cloudflare blocks spoofed `CF-Connecting-IP`; CORS reflects `https://ledgersg.jesspete.shop` with credentials and blocks `https://attacker.invalid` and `http://localhost:3000`; `/api/schema/`, `/api/docs/`, `/__debug__/` return `404`.)*
- **Evidence:** Direct HTTP/HTTPS `urllib` probes executed against both public hostnames on 2026-12-27 (Part 1 & Part 2).
- **Impact:** Exposes admin login, framework routing internals, operational telemetry, unencrypted cookie transport on HTTP downgrade, broken phishing-resistant WebAuthn on public hosts, and unprovable live build identity.
- **Severity:** **High**
- **Recommended Fix:** Place Cloudflare Access in front of both hostnames immediately; deploy `config.settings.production` (`DEBUG=False`, `ENABLE_ADMIN=False`, `SECURE_SSL_REDIRECT=True`, HSTS, `Secure` cookies, enforcing CSP, `REQUIRE_FILING_MFA=True`) and Next.js standalone production server (`npm run build:server && npm run start:prod`); set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, `WEBAUTHN_RP_ID=ledgersg.jesspete.shop`, `WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop`, and load breach corpora.
- **Confidence:** **Verified live**.

#### H-02 — InvoiceNow Period Membership Keys on F5 Time-of-Supply Tax Point Instead of Issuance/Posting Date
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:397-416, 664-688, 758-768, 827-840`; `apps/backend/apps/invoicing/services/document_service.py:1209-1210`.
- **Description:** `build_coverage_ledger()` and its three read-side reconcilers (`count_unmaterialised_source_documents`, `count_extra_source_documents`, `count_stale_source_documents`) determine InvoiceNow period membership via `COALESCE(tax_point_date, issue_date)`. In LedgerSG, allocating an advance payment moves `tax_point_date` back to the earlier payment date for GST F5 time-of-supply compliance. However, IRAS InvoiceNow guidance separates GST F5 time-of-supply from InvoiceNow transaction dates (document issuance date for invoiced supplies, accounting posting date for non-invoiced supplies, and documented issuance/posting treatment for purchases).
- **Evidence:** Source inspection of `coverage_service.py:409-416` confirms `period_basis` directly filters `Q(tax_point_date__gte=..., tax_point_date__lte=...) | Q(tax_point_date__isnull=True, issue_date__gte=..., issue_date__lte=...)`, with no `coverage_transaction_date` field anywhere in `apps/peppol/`.
- **Impact:** Invoices issued in Period B with advance payments in Period A (or vice versa) are assigned to the wrong InvoiceNow compliance period, causing false omissions or false overdue alerts.
- **Severity:** **High**
- **Recommended Fix:** Obtain tax-owner ruling and introduce an explicit `coverage_transaction_date` (derived from issuance/posting rules independent of F5 `tax_point_date`) with cross-period early-payment scenario tests.
- **Confidence:** **Verified at source**; runtime cross-period misassignment **Reasoned**.

#### H-03 — InvoiceNow Lacks Phased Mandate Cohorts & Statutory Exclusions; Reverse-Charge `RS` Purchases Flagged `OVERDUE_NEVER_SUBMITTED`
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:248-346, 386-430`; `apps/backend/apps/core/models/organisation.py`.
- **Description:**
  1. `Organisation` has no effective-dated 2025–2031 IRAS InvoiceNow phased mandate cohort, voluntary-vs-mandatory flag, or entity exclusion status (e.g., overseas/wholly-RC entities).
  2. `_supply_type()` maps `ME` into `ZERO_RATED` (`:250`) and evaluates `if "SR" in families` (`:314`) *before* `supply_class` (`:339-341`), so an imported-service reverse-charge `PURCHASE_INVOICE` (`supply_class="IMPORTED_SERVICE"`, tax code `RS`) has `gst_total > 0` and materialises as `STANDARD_RATED` and `OVERDUE_NEVER_SUBMITTED`.
  3. On a mixed `SR 1000 + BCRS 10` sales invoice, `net_amount` on the coverage row was observed live as `1010.0000` (including the S$10 statutory BCRS pass-through deposit).
- **Evidence (Verified live):** In our synthetic GST-registered org (`invoicenow_enabled=false`, no Peppol AP configured), `GET /peppol/invoice-now-coverage/` returned `6` rows all flagged `OVERDUE_NEVER_SUBMITTED`, including the inward `IMPORTED_SERVICE` + `RS` bill (`INWARD STANDARD_RATED OVERDUE_NEVER_SUBMITTED net=1000.0000`) and the `SR + BCRS` invoice (`OUTWARD STANDARD_RATED OVERDUE_NEVER_SUBMITTED net=1010.0000`).
- **Impact:** Non-mandated entities, excluded reverse-charge transactions, and BCRS pass-through amounts pollute InvoiceNow overdue denominators and compliance reporting.
- **Severity:** **High**
- **Recommended Fix:** Obtain tax-owner rulings to add effective-dated mandate cohorts, entity/transaction exclusion taxonomies (`NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `NOT_REQUIRED` for RC/deemed/exempt-financial/DPT), and exclude BCRS deposit pass-throughs from coverage `net_amount`.
- **Confidence:** **Verified live & at source**.

#### H-04 — Schema v1.2.103 `ON DELETE RESTRICT` Retention Control Bypassed via Django ORM `on_delete=models.CASCADE`
- **Location:** `apps/backend/apps/core/models/threshold_snapshot.py:79-85`; `apps/backend/common/models.py:66-72` (`TenantModel`); `apps/backend/apps/core/models/journal_entry.py:23`; `apps/backend/tests/security/test_rung_v1_2_103_p312.py:63-78`.
- **Description:** Rung v1.2.103 (P312) moved `gst.threshold_snapshot.org_id` and `banking.bank_transaction.org_id` FKs from `ON DELETE CASCADE` to `ON DELETE RESTRICT` in `database_schema.sql`. However, `ThresholdSnapshot.org` (`threshold_snapshot.py:81`) still declares `on_delete=models.CASCADE` (and `TenantModel.org` in `common/models.py:68` plus `JournalEntry.org` in `journal_entry.py:23` also declare `on_delete=models.CASCADE`). When `org.delete()` is called in Django, Django's `Collector` traverses `CASCADE` relations in Python and executes `DELETE FROM gst.threshold_snapshot WHERE ...` *before* deleting `core.organisation`, silently wiping statutory threshold evidence without triggering PostgreSQL's `ON DELETE RESTRICT`. Furthermore, `test_rung_v1_2_103_p312.py:63-78` (`test_c4_the_fk_definitions_read_restrict`) only queries `pg_constraint` rather than testing `org.delete()` behavior, despite its module docstring claiming a deletion-refusal test.
- **Evidence:** Direct source inspection of `threshold_snapshot.py:79-85`, `common/models.py:66-72`, `journal_entry.py:23`, and `test_rung_v1_2_103_p312.py:63-78` at HEAD `0d4bfbee` (corroborated by `2026-12-27_1`'s PG17 dynamic execution).
- **Impact:** Any administrative script, management command, or future code path calling `Organisation.delete()` on an org holding threshold snapshots will destroy statutory retention evidence despite the v1.2.103 DDL rung.
- **Severity:** **High**
- **Recommended Fix:** Change `ThresholdSnapshot.org` (and audit `TenantModel` subclasses: `BankTransaction`, `Payment`, `JournalEntry`) to `on_delete=models.PROTECT` matching `InvoiceDocument`, `GSTReturn`, `RetainedAsset`, and `SettlementAllocation`. Add both SQL-level and ORM `org.delete()` regression tests to `test_rung_v1_2_103_p312.py`.
- **Confidence:** **Verified at source**; dynamic ORM cascade deletion **Reasoned** (and **Project-reported** in `2026-12-27_1`).

---

### Medium Findings

#### M-01 — Populated Upgrade Parity Drill (`populated_upgrade_parity.py`) Is Narrower Than Advertised
- **Location:** `scripts/populated_upgrade_parity.py:16-22, 54-56, 274-305`.
- **Description:** The script docstring states it verifies tables, columns, RLS policies, constraints ("the same dimensions `schema_parity_check.py` diffs") plus "app-role negative probes". In reality: (1) `THE_CHAIN` only runs `apply_p311_rung.py` (`v1.2.102 -> v1.2.103`), leaving multi-rung historical upgrades (`v1.2.89 -> v1.2.103`) unexercised; (2) the comparison loop (`:274-287`) diffs only 4 catalog dimensions (`tables`, `columns`, `policies`, `constraints`), omitting triggers, function bodies, indexes, views, sequences, role privileges, and `SECURITY DEFINER` `search_path` (unlike `schema_parity_check.py`'s 11 dimensions); and (3) there is no app-role negative probe implementation in `main()` (step 3b runs `DELETE FROM core.organisation` as superuser `ledgersg`).
- **Evidence:** Full read of `scripts/populated_upgrade_parity.py` (lines 1–355) at HEAD `0d4bfbee`.
- **Impact:** Subtle function-body, trigger, index, or `ledgersg_app` grant drift across multi-rung upgrades can pass the CI `populated-upgrade-parity` job undetected.
- **Severity:** **Medium**
- **Recommended Fix:** Expand `populated_upgrade_parity.py` to diff all 11 dimensions from `schema_parity_check.py`, implement the documented `ledgersg_app` negative probes, and add a full multi-rung historical upgrade CI job.
- **Confidence:** **Verified at source**.

#### M-02 — Frontend `auth-provider-completion.test.tsx` Contains Unawaited Mount-Time `checkSession()` Race
- **Location:** `apps/web/src/providers/__tests__/auth-provider-completion.test.tsx:153-173, 315-347`; `apps/web/src/providers/auth-provider.tsx:149-212`.
- **Description:** Tests `"carries the totp_code when the second factor is supplied"` (`:153`) and `"posts the register ONCE and mints no session"` (`:316`) render `<AuthProvider>` and invoke `holder.login` / `holder.register` without waiting for `AuthProvider`'s mount-time `useEffect` (`checkSession()`) to settle. Consequently, `checkSession()` continues executing asynchronously *after* test teardown and `vi.clearAllMocks()`.
- **Evidence:** During our full `npx vitest run` execution (`170` files / `1,395` tests, exit `0`), `stderr` captured two `[Auth] Session check failed (non-auth error); keeping session state.` warnings emitted from `auth-provider.tsx:176` outside any active test block. Under slightly different microtask scheduling (as observed in `2026-12-27_1`), this dangling promise causes unhandled rejections (`exit 1`).
- **Impact:** Causes flaky non-zero Vitest CI/local exits depending on runner timing.
- **Severity:** **Medium**
- **Recommended Fix:** Await `await waitFor(() => expect(screen.getByTestId("probe")).toHaveTextContent("authed|Org A"))` (or an explicit loading-settled check) before returning from every `AuthProvider` test, and add an `AbortController`/mounted guard inside `checkSession()`.
- **Confidence:** **Verified** (observed dangling `checkSession` stderr in live Vitest run + source inspection).

#### M-03 — Backend Test Suite Environment-Portability Fragility (`psql` PATH & `TEST_PG_PORT`)
- **Location:** `apps/backend/tests/security/test_rung_v1_2_100_p294.py:235-244`; `apps/backend/tests/security/test_host_adaptation_env_seams_p215.py:404-413`.
- **Description:**
  1. `test_d2c_the_missing_psql_answers_the_typed_refusal` sets `env["PATH"] = "/usr/bin:/bin"` with comment `# no psql on this sanitized PATH`. On any standard Linux host with `postgresql-client` installed via `apt`, `/usr/bin/psql` exists, causing `apply_p294_rung.py` to find `psql` and fail the missing-psql test unless `/usr/bin/psql` is deliberately deleted (as done in the mirror Dockerfile).
  2. `test_host_adaptation_env_seams_p215.py:_load_dsn_module(relpath, None)` clears `TEST_PG_HOST` when asserting parity against `port=5432` literals, but does not clear `TEST_PG_PORT` — causing failures whenever tests run on a non-5432 PostgreSQL port (`TEST_PG_PORT=5433`).
- **Evidence:** Direct read of `test_rung_v1_2_100_p294.py:242` and `test_host_adaptation_env_seams_p215.py:404-428` at HEAD `0d4bfbee`.
- **Impact:** Causes false failures on standard developer/auditor PostgreSQL installations.
- **Severity:** **Medium**
- **Recommended Fix:** Point `test_d2c` at an empty temporary directory (`tempfile.TemporaryDirectory()`) for `PATH`; clear both `TEST_PG_HOST` and `TEST_PG_PORT` in `_load_dsn_module(relpath, None)`.
- **Confidence:** **Verified at source**.

#### M-04 — Unprotected `main` Branch & Audit Governance History
- **Location:** GitHub `nordeim/ledgersg` `main` branch settings; git commits `ec4a81d2`, `75e6bd1e`, `73cea861`.
- **Description:** Branch protection on `main` remains disabled, allowing direct pushes without pull-request reviews or required CI status checks (historically enabling an initdb-breaking `GRANT` in `a475d0c4` to land on `main` before revert in `4862665f`). Additionally, prior commits (`ec4a81d2`, `75e6bd1e`, `73cea861`) removed Critical findings from earlier audit reports without linked remediation.
- **Evidence:** Live GitHub API `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` returned `protected: False`, `protection: {'enabled': False, 'required_status_checks': {'enforcement_level': 'off', 'contexts': []}}`. Commit history verified via `git log`.
- **Impact:** Unreviewed regressions or secrets can reach `main` directly, and audit-corpus edits can obscure open release blockers.
- **Severity:** **Medium**
- **Recommended Fix:** Enable branch protection on `main` (require PR reviews, `CODEOWNERS` on `apps/backend/database_schema.sql` and `config/settings/`, required CI + schema-parity + secret-scan checks) and keep audit artifacts append-only.
- **Confidence:** **Verified live** (GitHub branch API) & **Verified** (git history).

---

### Low & Informational Findings

#### L-01 — 18 Foreign Keys to `core.organisation(id)` Still Specify `ON DELETE CASCADE`
- **Location:** `apps/backend/database_schema.sql` (across 45 `REFERENCES core.organisation(id)` clauses: `18 CASCADE`, `12 RESTRICT`, `14 DEFAULT(NO ACTION)`, `1 SET NULL` — note `2` `RESTRICT` constraints are applied via `DO` blocks at end-of-file).
- **Description:** While `journal.entry`, `banking.payment`, `gst.threshold_snapshot`, and `banking.bank_transaction` now restrict deletion at the SQL layer, 18 `CASCADE` FKs remain (e.g., `core.fiscal_year`, `core.fiscal_period`, `core.document_sequence`, `coa.account`, `core.filing_break_glass`, `core.uen_claim`). Mitigated in application code because `DELETE /api/v1/{org_id}/` performs soft-deactivation (`is_active=False`, returning `204` and blocking subsequent writes with `403 organisation_inactive`, verified live).
- **Severity:** **Low** · **Recommended Fix:** Audit remaining statutory/evidence tables (`filing_break_glass`, `uen_claim`, `fiscal_period`) for `RESTRICT` alignment alongside ORM `PROTECT`. · **Confidence:** **Verified at source** & **Verified live** (soft-delete behavior).

#### L-02 — Live Demo Account Tenant Proliferation & Session Accumulation
- **Location:** Live `demo@ledgersg.sg` account on `https://ledgersg-api.jesspete.shop/`.
- **Description:** `/api/v1/organisations/` lists 5 active organisations (`Demo Organisation`, `3× Demo Tenant Two`, and 1 leftover `ZZ-AUDIT throwaway (safe to delete)`), `/api/v1/auth/organisations/` lists 8 memberships (3 soft-deleted audit orgs), and `/api/v1/auth/sessions/` lists 21 active session rows. (At the start of our session, `ZZ-AUDIT throwaway` was set as `is_default: True`; our teardown restored `Demo Organisation` as `is_default: True`.)
- **Severity:** **Low** · **Recommended Fix:** Clean up duplicate/leftover demo tenants, purge stale sessions, and enforce an idempotent canonical demo-substrate reset. · **Confidence:** **Verified live**.

#### L-03 — Cloudflare Insights Beacon CSP Error & Minor `tv` Boolean Edge Case
- **Location:** `https://ledgersg.jesspete.shop/` (browser runtime CSP); `apps/backend/apps/core/authentication.py:153-159`.
- **Description:** (1) Cloudflare injects its analytics beacon (`static.cloudflareinsights.com`), which the Next.js CSP (`script-src 'self' ...`) blocks, generating a console error on every page load (`Reported in 2026-12-26_4` & `2026-12-27_1`; CSP header verified live). (2) In `authentication.py:154`, `int(tv)` accepts Python `bool` (`True`/`False` -> `1`/`0`) because `isinstance(tv, bool)` is not checked before `int()` (only exploitable if signing key is already compromised, C-01).
- **Severity:** **Low** · **Recommended Fix:** Disable Cloudflare Web Analytics injection on the zone or explicitly allow/remove it; add `if isinstance(tv, bool): raise AuthenticationFailed(...)` in `authentication.py`. · **Confidence:** **Verified at source** (both CSP header and `authentication.py`).

#### I-01 / I-02 / I-03 — Informational Assurance Boundaries
- **I-01 (Statutory Semantics):** Local `FILED`, free-text `filing_reference`, AP `DELIVERED`, and `is_configured` are local records only — not IRAS myTax receipts or C5/IRAS InvoiceNow activation. **Verified.**
- **I-02 (Sandbox Execution Boundaries):** Backend `pytest` (`5,293`), `ruff`, `mypy`, `rls_smoke`, PG17 fresh/upgrade loads, and Playwright Chromium E2E (`86`) could not be executed locally in this Python 3.11 / no-PG17 / no-Docker / no-Chromium sandbox. **Unverifiable here.**
- **I-03 (Historical DDL CHECK Blocks):** `database_schema.sql` contains 10 `CHECK (action IN (...))` blocks for `audit.event_log`; historical intermediate blocks 2–5 contain 54 string literals (48 unique words) due to duplicate literals, while the final active block (block 10) has 51 tokens / 51 unique words and `0` missing-comma concatenations. **Verified at source.**

---

## 3. Critical Component Audits

### 3.1 `apps/backend/database_schema.sql` (v1.2.103) — Regression & Invariant Review

We inspected the git history of `apps/backend/database_schema.sql` across all recent commits (`34e5a90e` through `0d4bfbee`) and ran static invariant checks against the full 14,060-line file (`776,449` bytes):

| Commit / Rung | Change Summary | Regression Assessment |
|---|---|---|
| `34e5a90e` (**v1.2.98**, P286) | Revoked `DELETE` on 6 auth tables from `ledgersg_app`; added `uq_user_organisation_one_default`; flipped `journal.entry.org_id` FK `CASCADE -> RESTRICT`. | **No regression.** Live `is_default` uniqueness verified (`S11`: 1 default across org creation). |
| `386ad4e3` (**v1.2.99**, P288) | Added `RETENTION_PURGE_RECOVERED` to all 10 `chk_event_log_action` blocks. | **No regression.** 10/10 blocks scanned; `0` missing-comma concatenations. |
| `955f4023` (**v1.2.100**, P294) | Flipped `banking.payment.org_id` FK `CASCADE -> RESTRICT`. | **No regression.** |
| `c76a6b50` (**v1.2.101**, P295) | Added partial unique index `uq_event_log_recovery_completes` on `audit.event_log ((new_data ->> 'completes')) WHERE action = 'RETENTION_PURGE_RECOVERED'` with duplicate pre-flight. | **No regression.** |
| `a475d0c4` -> `4862665f` (Dec 23) | `a475d0c4` added early `GRANT SELECT ON core.app_user TO ledgersg_app;` at line 365 (before `CREATE ROLE ledgersg_app` at line 5161); `4862665f` completely reverted it. | **No net regression at HEAD.** First non-comment `GRANT ... TO ledgersg_app` sits at line `5200` (after `CREATE ROLE ledgersg_app` at line `5161`). |
| `663a2e06` (**v1.2.102**, P310) | Added `'GST_APPORTIONMENT'` to `journal.entry.source_type` CHECK. | **No SQL regression.** Live `GST_APPORTIONMENT` entry posting verified (`S14`). |
| `4888ccfe` -> `f3eb52f4` (**v1.2.103**, P312/P313) | Moved `gst.threshold_snapshot.org_id` and `banking.bank_transaction.org_id` FKs `CASCADE -> RESTRICT` (`P312`), and relocated END banner to true EOF (`P313`). | **No fresh-load SQL regression**, **BUT H-04 ORM bypass exists** (`ThresholdSnapshot.org` remains `on_delete=models.CASCADE`). |

**Static Invariants Verified on `database_schema.sql` (`0d4bfbee`):**
- Version banner `1.2.103` at top and EOF; `\set ON_ERROR_STOP on` at line `69`; PostgreSQL `>= 16` guard at line `79`.
- `11/11` `SECURITY DEFINER` routines pin `search_path` (`10` inline + `audit.log_change` via `ALTER FUNCTION ... SET search_path`).
- Census documented as `48` domain objects / `158` RLS policies (`Project-reported` on PG17; dynamic PG17 fresh-load/multi-rung parity not executed here — **I-02** / **M-01**).

### 3.2 MFA & Session Security Deep Dive
- **Substantial Source Controls (`Verified at source`):**
  - `mfa_service.py:904-920` locks the confirmed TOTP device `FOR UPDATE` and raises typed `mfa_state_changed` if the factor vanished mid-login (closing single-factor fail-open).
  - `authentication.py:139-151` mandates both `tv` and `sid` on every access token (`401 access_revoked` if missing), closing the P309 claimless-token bypass.
  - `mfa_service.py:922-957, 969-1058` enforces unified ±1-step RFC-6238 tolerance, atomic anti-replay counter updates, escalating lockouts, 128-bit recovery codes with `MFA_RECOVERY_PEPPER` (`E100` boot gate), and 300-second session-lineage & scope-stamped step-up (`STEP_UP_SCOPES`).
  - `production.py:189` defaults `REQUIRE_FILING_MFA = True`.
- **Bounding Realities (`Verified live`):**
  - **C-01** defeats the cryptographic root on the public mirror (`runner_default` HS256 match).
  - **H-01** leaves `demo@ledgersg.sg` without MFA (`{enabled: false, pending: false}`), `WEBAUTHN_RP_ID="localhost"`, and `breach_corpus` unloaded (`loaded: false`).
  - Refresh rotation, predecessor replay lineage revocation, and targeted logout `SessionRevoke` all behaved correctly in live E2E (`S09`).

### 3.3 GST F5/F7/F8 & InvoiceNow Compliance Deep Dive
- **Verified Live Strengths:**
  - `ROUND_HALF_UP` line math, BCRS deposit exclusion from revenue & GST boxes (`S12`/`S13`), `>S$1,000` IRAS Reg 11 customer & supplier address gates (`S12b`), `88%` standard-method partial exemption apportionment excluding Box 14 RC from numerator & denominator (`S13`), automatic balanced `GST_APPORTIONMENT` journal (`Dr 1600 / Cr 6000`) & F7 `REVERSAL` (`S14`), `FILED` recompute refusal & GST period lock (`S14`), quarterly `missing_periods` on `gst_prescribed_offset_months` (`S11`), settlement idempotency & payload-mismatch refusal (`S16`), and Trial Balance tie-out (`2929.4000 == 2929.4000`) (`S17`).
- **Open Statutory Gaps:** **H-02** (F5 tax-point clock reused for InvoiceNow) and **H-03** (no 2025–2031 mandate cohorts or exclusion taxonomy; `IMPORTED_SERVICE + RS` classified `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`; BCRS included in coverage `net_amount`).

### 3.4 Docker Mirror & Cloudflare Tunnel Review (`docker/`)
Reviewed `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, and `docker/z-sandbox-tests-execution_SKILL.md`:
- The compose file is explicitly structured for *local test mirroring* (`config.settings.development`, `next dev`, loopback port bindings, `Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` parity for 13 RLS tests).
- Although hardening knobs (`Z_SANDBOX_TRUSTED_PROXIES`, `Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_SESSION_HINT_DOMAIN`) exist in compose, **only `CORS_ORIGINS` and `SESSION_HINT_DOMAIN` are visibly active on the live tunnel**, leaving `HEALTH_DETAIL_TOKEN`, `BUILD_SHA`, and `WEBAUTHN_RP_ID` at insecure defaults (`H-01`), and `Z_SANDBOX_SECRET_KEY` at the published runner fallback (`C-01`).

---

## 4. Real-World Scenario Live E2E Execution Ledger (`2026-12-27`)

All live tests ran against `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/` with a clean teardown.

| ID | Scenario & Steps | Observed Result | Verdict |
|---|---|---|---|
| **S01** | Unauth health & plain HTTP (`http://.../health/`, `https://.../health/`, `/api/v1/health/`) | All 3 return `200`; no HSTS on API; `CSP-Report-Only`; `build_sha` absent; `audit_emit` (`emit_total=41`) & `breach_corpus` (`loaded=false`) exposed publicly | **FAIL — H-01** |
| **S02** | Admin & DEBUG 404 probes (`/admin/login/`, unknown path, `/api/schema/`, `/api/docs/`, `/__debug__/`) | `/admin/login/` `200`; unknown route returns yellow DEBUG 404 (`config.urls`, `__debug__`, `http://localhost/`); schema/docs/`__debug__/` `404` | **FAIL — H-01** |
| **S03** | Web SSR & headers (`http(s)://ledgersg.jesspete.shop/`, `/login/`, `/dashboard`, `/invoices`, `/quotes`, `/banking`, `/reports`, `/settings`) | Root `307` -> `/dashboard` (even over plain HTTP); `/login/` & app routes `200` with HSTS + CSP (`connect-src 'self' https://ledgersg-api.jesspete.shop`), Turbopack/HMR & `next-devtools` dev chunks | **Mixed (`H-01` dev server)** |
| **S04** | CORS preflights (`https://ledgersg.jesspete.shop`, `https://attacker.invalid`, `http://localhost:3000`) | Web origin reflected with `ACAC: true`; attacker & localhost denied (`ACAO: None`) | **PASS** |
| **S05** | WebAuthn `POST /api/v1/auth/webauthn/passwordless/begin/` | `200` decoy options; returns `rpId: "localhost"` | **FAIL — H-01** |
| **S06** | Negative auth & input (unknown email, SQLi email, `alg=none` JWT, unauth org list) | `401 invalid_credentials`, `400 validation_error`, `401 token_not_valid`, `401 not_authenticated` | **PASS** |
| **S07** | Two-session login (`S1`, `S2`), JWT claims, cookie flags, offline HMAC check on own token | `200` HS256 (`exp-iat=3600s`, `tv`/`sid` present); `refresh_token` & `session_hint` lack `Secure`; **offline HMAC matched `runner_default`** | **FAIL — C-01 / H-01** |
| **S08** | Baseline auth endpoints (`/auth/me/`, `/auth/mfa/`, `/auth/sessions/`, `/organisations/`, `/auth/organisations/`) | `mfa={enabled:false,pending:false}`, `email_verified=false`, `21` active sessions, `5` active orgs (`3× Demo Tenant Two`, `1× ZZ-AUDIT throwaway`) | **PASS (`L-02` noted)** |
| **S09** | Refresh rotation, predecessor replay fence & targeted logout (`S1` vs `S2`) | `S1` rotates `200`; old `S1` replay `401` AND revokes `S1` successor (`401 access_revoked`); `S2` survives `200`; `S2` logout `200` -> immediate `401 access_revoked` | **PASS** |
| **S10** | Tenant isolation & Demo org read-only checks | Foreign org UUID `403 unauthorized_org_access`; Demo dashboard `invoices_overdue=2, bills_overdue=0`; Demo Operating `opening=0.0000, current=2600.00` | **PASS** |
| **S11** | Synthetic quarterly GST org (`ZZ-AUDIT-E2E-*`), one-default invariant & `missing_periods` | `201` org; `is_default` count = `1`; `deadlines/` lists exact Q1, Q2, Q3 `2026` quarters (Q4 excluded) | **PASS** |
| **S12** | Contacts, `ErrorDetail` flattening, BCRS account guard & `>S$1,000` supplier address gate | Negative `unit_price` -> `400 lines[0].unit_price: ...` (no `ErrorDetail(` repr); BCRS on `REVENUE` -> `400`; `>S$1k` approve without org address -> `400`, after `PATCH` -> `200` | **PASS** |
| **S13** | Mixed Q3 F5 compute (`SR 1000 + BCRS 10 - CN 100 + ZR 500 + ES 200 + TX 300 + RC RS 1000`) | `Box 1=1900.00, Box 2=500.00, Box 3=200.00, Box 4=2600.00, Box 5=1300.00, Box 6=171.00, Box 7=106.20, Box 8=64.80, Box 13=1600.00, Box 14=1000.00, rate=88%, apportioned=79.20` | **PASS** |
| **S14** | Review, File, `GST_APPORTIONMENT` JE, immutability, GST lock & F7 Amend `REVERSAL` | `FILED` `200` -> `GST_APPORTIONMENT` JE (`Dr 1600 79.20 / Cr 6000 79.20`); `?force=true` `400`; backdated Q3 invoice `400` locked; `amend/` `200` -> `REVERSAL` JE (`Cr 1600 79.20 / Dr 6000 79.20`) | **PASS** |
| **S15** | InvoiceNow coverage pagination & classification (`?limit=2&offset=0`) | `200` relative pagination (`count=6`); `BILL-RS` classified `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`; `INV-SR-BCRS` `net_amount=1010.0000` | **Mixed (`H-03` Verified)** |
| **S16** | Bank account `current_balance`, settlement idempotency & Peppol settings round-trip | Receipt `500.00` -> `Audit Bank current_balance=500.00` (`opening=0.0000`); settlement `201`, replay `201` (same ID), altered payload `400 idempotency_payload_mismatch`; Peppol `url`/`lei` preserved & secret omitted | **PASS** |
| **S17** | Trial Balance & PDF generation | Trial balance `200` (`2929.4000 == 2929.4000`, `balanced: True`); Invoice PDF `200` (`17,085` bytes, `%PDF-`) | **PASS** |
| **S18** | Soft-delete cleanup, inactive-org guard, default org restore & logout | `DELETE /{org}/` `204`; write on inactive org `403 organisation_inactive`; absent from `/organisations/`; `Demo Organisation` restored `is_default=True`; logout `200` | **PASS** |

---

## 5. Prior-Round Reconciliation (9 Audited Reports)

| Report | Baseline Audited | Key Findings Disposition at HEAD `0d4bfbee` |
|---|---|---|
| **`2026-12-23_3`** | `2a09a999` (v1.2.101) | **Partially closed.** `H6` (`npm audit` 0 vulns), `M2` (33/33 `_rung_pre_flight` + `apply_p243` census), `M4` (superseded statutory turnover monitor), `M7` (`sid` fail-closed) remain **Closed**. `H1`–`H5`, `M1` (`populated_upgrade_parity` still narrow), `M3`/`M5`/`M6`/`M8`/`M9` map into **C-01..C-03 / H-01..H-03 / M-01 / M-04** here. |
| **`2026-12-23_6`** | `8f38de9d` (v1.2.101) | **Partially closed.** `R3-M01` (quarterly `missing_periods`) & `R3-H03` (`npm audit`) **Verified Closed**; `R3-C01` -> **C-01**, `R3-C02` -> **C-02**, `R3-H01` -> **H-01**, `R3-H02` -> **H-03**, `R3-M02` (prod `REQUIRE_FILING_MFA=True` set, live mirror dev), `R3-M03` -> **M-04**, `R3-M05` -> **H-01**. |
| **`2026-12-26_1`** | `e2965519` (v1.2.101) | **Partially closed.** `M-04` (coverage pagination) & `M-05` (cash netting + N+1 hoist) **Closed** (P310/P312); `C-01`/`C-02` -> **C-02/C-01**; `H-01..H-04` -> **H-01..H-03/C-03**; `M-01..M-03` -> **M-04/M-01**; `M-06` -> **H-01**. |
| **`2026-12-26_2`** | `bbef4e52` (v1.2.101) | **Partially closed.** Quarterly fix, `npm audit`, `33/33` pre-flights, coverage pagination, and cash netting stay **Closed**; `C-01/C-02`, `H-01..H-04`, `M-01..M-03`, `M-06`, `L-01/L-02` remain **Open** (upgraded with `H-04`, `C-03`). |
| **`2026-12-26_3`** | `73e30cae` (v1.2.101) | **Partially closed.** Core `C-01/C-02`, `H-01..H-04`, `M-01..M-03`, `M-06`, `L-01..L-03` remain **Open**; `M-04` (pagination) & `M-05` (cash netting) **Closed**. |
| **`2026-12-26_4`** | `6567e60b` (v1.2.101) | **Substantially remediated on code defects; blockers remain.** `H-01` (mandatory `tv`/`sid`), `H-02` (apportionment GL), `H-03` (banking `current_balance`), `M-01` (PDF UEN), `M-02` (supplier address >$1k), `M-03` (overdue bills split), `L-01` (`ErrorDetail` flattening) all **Verified Closed**. Public key (`C-01`), InvoiceNow (`H-02/H-03`), restore (`C-03`), branch protection (`M-04`), port/psql tests (`M-03`), and CSP (`L-03`) remain **Open**. |
| **`2026-12-26_5`** | `4f427b3c` (v1.2.101) | **Partially closed.** Same P310/P312 engineering closures (`tv`/`sid`, apportionment GL, display truths, cash netting, coverage pagination); `C-01..C-03`, `H-01..H-04`, `M-01..M-04` remain **Open**. |
| **`2026-12-27_1`** | `14f68ce0` (v1.2.103) | **Stands.** All core findings (`C-01..C-03`, `H-01..H-04`, `M-01..M-04`, `L-01..L-03`) independently re-verified at HEAD `0d4bfbee`. Deltas in this review: GitHub API `main` branch protection directly verified (`protected: False`, upgrading `M-04`), and `vitest` observed at exit `0` (`170/170`, `1,395/1,395`) while confirming the dangling `checkSession()` stderr leak in `M-02`. |
| **`2026-12-27_2`** | `c537517f` (v1.2.103) | **Stands.** All `14` findings (`C-01..C-03`, `H-01..H-04`, `M-01..M-04`, `L-01..L-03`) re-verified at HEAD `0d4bfbee` (only `0d4bfbee` audit doc added since `c537517f`), strengthened by our 18 executed live E2E scenarios (`S01`–`S18`), `npm audit`, `tsc`, `eslint`, `next build`, `vitest`, and GitHub branch protection API verification. |

---

## 6. Verification Ledger & Pre-Mortem

### 6.1 Executed Verification Ledger (This Session)

| Check | Method | Result | Confidence |
|---|---|---|---|
| **Repo Identity & Schema Diff** | `git clone`, `rev-parse HEAD`, `git show`, Python DDL scan | HEAD `0d4bfbee`; v1.2.103 (`14,060` lines, `776,449` bytes, SHA-256 `879c73f2...`); `10` CHECKs (`0` concat); `11/11` `SECURITY DEFINER` pinned; role `@5161` < grants `@5200+`; `18 CASCADE / 12 RESTRICT / 14 NO ACTION / 1 SET NULL` org FKs | **Verified** |
| **ORM vs DDL & Rung Tooling** | Direct read of `threshold_snapshot.py`, `common/models.py`, `journal_entry.py`, `test_rung_v1_2_103_p312.py`, `populated_upgrade_parity.py` | `ThresholdSnapshot.org`, `TenantModel.org`, `JournalEntry.org` use `CASCADE` (`H-04`); `populated_upgrade_parity.py` diffs 4 dimensions with no app-role probe (`M-01`) | **Verified** |
| **Restore Runbook** | Full read of `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` | Original replay (`:24-26`), `sed` double-suffix (`:32-34`), drop-before-cutover (`:44-47`), `ON_ERROR_STOP` conflict (`:52`) | **Verified** |
| **GitHub Branch Protection** | `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` | `protected: False`, `required_status_checks` off | **Verified** |
| **Frontend Toolchain Gates** | `npm audit`, `npm ci`, `npm run typecheck`, `npm run lint`, `npm run build:server`, `npx vitest run` | `0` vulns; `tsc` `0`; `eslint` `0`; standalone Next.js build `0`; Vitest `170/170` files (`1,395/1,395`, exit `0`) + observed dangling `checkSession` stderr (`M-02`) | **Verified** |
| **Live Public E2E (`S01`–`S18`)** | Unauth + authenticated `urllib` scenarios against `ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop` | `C-01` HMAC match, `H-01` dev mirror, `H-03` RS coverage, F5/apportionment/GL/amendment, banking `current_balance`, replay/logout fence, cleanup all observed | **Verified** |
| **Backend `pytest` / `ruff` / `mypy` / PG17 / Playwright** | Not executed locally | Sandbox Python 3.11 (`>=3.12` required), no PG17, no Docker, no Chromium (`5,293` pytest / `86` E2E remain `Project-reported`) | **Unverifiable** |

### 6.2 Risk-Ordered Pre-Mortem & Handoff

1. **Public Mirror Compromise (`C-01`, `C-02`, `H-01`):** Highest immediate risk. A repo-published signing key actively signs 1-hour live tokens on a publicly reachable dev server with an MFA-less shared Owner and unrevoked history credentials. Gate both hostnames with Cloudflare Access, rotate all keys/credentials, revoke sessions/PAT, and cut over to `config.settings.production` + Next standalone production build.
2. **Recovery Failure (`C-03`):** Executing the current restore runbook during an incident risks mutating/dropping live databases before failing on a double-suffixed test DB name. Rewrite and rehearse off-host first.
3. **ORM Statutory Evidence Loss (`H-04`):** `Organisation.delete()` silently bypasses v1.2.103 `ON DELETE RESTRICT` on `ThresholdSnapshot` via Django's `CASCADE` collector. Move `ThresholdSnapshot` (and `TenantModel` / `JournalEntry` retention mirrors) to `on_delete=models.PROTECT` with direct ORM deletion tests.
4. **InvoiceNow Statutory Misstatement (`H-02`, `H-03`):** Reusing F5 tax-point dates and lacking phased cohorts/exclusions misclassifies reverse-charge `IMPORTED_SERVICE + RS` purchases as `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`. Implement separate `coverage_transaction_date` and tax-owner-approved cohort/exclusion models.
5. **Unexecuted Host Verification Commands:** On a host with Python `>= 3.12`, PostgreSQL `17`, Docker, and Chromium, execute:
   ```bash
   cd apps/backend && pytest --reuse-db --no-migrations && ruff check . && mypy .
   PGPASSWORD=... PGPORT=5432 python3 scripts/populated_upgrade_parity.py
   cd apps/web && npm run test:e2e:full
   ```
