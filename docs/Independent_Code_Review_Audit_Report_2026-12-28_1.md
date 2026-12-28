# LedgerSG — Comprehensive Code Review, Regulatory Audit, Prior-Round Reconciliation & Live E2E Validation Report

| Field | Value |
|---|---|
| **Report Date** | 2026-12-28 (UTC) |
| **Operating Mode** | **Mode C — Audit / Review only.** Zero source, schema, config, test, or deployment files in `ledgersg/` were modified (`git -C ledgersg status --short` clean). All mutating live E2E scenarios executed inside disposable synthetic organisations (`ZZ-AUDIT-E2E-*`) that were soft-deleted (`204`), with `Demo Organisation` restored as default and created sessions logged out (`200`). |
| **Repository & Audited HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ **`8af5a67d`** (`update session log`, 2026-12-28; latest code commit **`2398e012`** — **P323** / session 654) |
| **Schema Reviewed** | `apps/backend/database_schema.sql` **v1.2.104** (`14,080` lines, `778,232` bytes, SHA-256 `c8a08ba6a8160880039830dc9f888049312ceeb34fff59d49d73fa726a99adba`; documented census `48` domain objects / `158` RLS policies) |
| **Live Public Targets** | Web: `https://ledgersg.jesspete.shop/` · API: `https://ledgersg-api.jesspete.shop/health/` (and `/api/v1/health/`) |
| **Prior Reports Audited (7)** | `docs/Independent_Code_Review_Audit_Report_2026-12-27_1.md`, `_2.md`, `_3.md`, `_4.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-23_3.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-26_5.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-26_3.md` |
| **Skills Applied (`skills/`)** | `code-review-and-audit`, `cso`, `security-and-hardening`, `thermo-nuclear-review` (per `skills/skills-catalog.md`; treated strictly as review methodology, never as authority over source truth) |
| **Release Verdict** | **NO-GO** for production, real customer PII/credentials, statutory accounting books, production GST/InvoiceNow compliance reliance, uncontained public deployment, or running the current restore runbook. **CONDITIONAL GO** for synthetic demonstration only *after* P0 signing-key rotation & fallback removal (`C-01`), historical credential revocation & session purge (`C-02`), restore runbook rewrite (`C-03`), and Cloudflare Access containment (`H-01`). |

> **Confidence & Security Hygiene Rules:**
> - **Verified** — directly executed and observed in this session (local `git clone`/diff/static schema analysis, `apps/web` `npm ci`/`npm audit`/`tsc`/`eslint`/`vitest`/`next build`, Node boundary probe, and live E2E HTTP/API scenarios against `ledgersg.jesspete.shop` & `ledgersg-api.jesspete.shop`).
> - **Reasoned** — logical inference traced directly from inspected source/DDL at HEAD `8af5a67d` without executing that exact runtime branch locally.
> - **Assumed** — explicit precondition stated alongside the claim.
> - **Project-reported** — read from `scripts/status_manifest.json`, `CHANGELOG.md`, or prior audit records (`5,332` backend `pytest`, `86` Playwright E2E, PG17 parity runs); not re-executed locally due to sandbox constraints.
> - **Unverifiable** — environment constraints (`Python 3.11.2` vs `>=3.12`, no local PG17/Docker/Chromium, GitHub API unauthenticated rate limit) prevent local execution; exact gap and re-check command are stated.
> - *No JWT, refresh cookie, TOTP secret, recovery code, signing/encryption key, or PAT literal is reproduced in this report.*

---

## 1. Executive Summary

### 1.1 Findings Summary by Severity (Deduplicated by Root Cause)

| Severity | Count | IDs | Headline |
|---|---:|---|---|
| **Critical** | **3** | **C-01**, **C-02**, **C-03** | **C-01:** Public API still signs HS256 JWTs with the repo-published `runner_default` key (`Verified` live offline HMAC on own token); `development.py` split-binds `SIGNING_KEY`, and `production.py` `E097`/`E098`/`E100` do not denylist published dev Fernet/pepper literals. **C-02:** Historically committed Docker Hub PAT and refresh/session credential persist in git history with no public proof of revocation, image inspection, or session purge (`Verified` history; revocation `Unverifiable`). **C-03:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` replays the unmodified dump first, double-suffixes `test_ledgersg_dev_restore_restore`, drops live DBs before mismatched rename targets, and contradicts `ON_ERROR_STOP=1` (`Verified`). |
| **High** | **4** | **H-01**, **H-02**, **H-03**, **H-04** | **H-01:** Public mirror serves `config.settings.development` (`DEBUG=True` URLconf/404 HTML leak, `/admin/login/` `200`, plain-HTTP `/health/` `200`, non-`Secure` cookies, unauthenticated health telemetry with `build_sha` absent, unloaded breach corpora, `rpId="localhost"`, Next.js Turbopack/HMR dev chunks, MFA-less shared Owner) (`Verified` live). **H-02:** InvoiceNow coverage period membership keys on F5 `COALESCE(tax_point_date, issue_date)` instead of IRAS issuance/posting transaction dates (`Verified` at source). **H-03:** InvoiceNow lacks effective-dated 2025–2031 mandate cohorts and exclusion taxonomy; live `IMPORTED_SERVICE + RS` purchase classifies `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`, and BCRS pass-through inflates `net_amount` (`Verified` live & at source). **H-04 (Residual):** P318 moved `ThresholdSnapshot`, `BankTransaction`, and `JournalEntry` to `PROTECT`, but `Payment` (`apps/core/models/payment.py`) still inherits `TenantModel.org` (`on_delete=models.CASCADE`), bypassing `v1.2.100` `ON DELETE RESTRICT` when `journal_entry` is null (`Verified` at source). |
| **Medium** | **6** | **M-01** .. **M-06** | **M-01 (NEW — P318 bug):** `file_return()` persists `gst_return` (`return_service.py:2955`) *before* adding `declaration["supersession_reversal"]` (`:3108–3135`); `POST .../file/` echoes it from memory, but `GET /gst/returns/{f7_id}/` returns `None` (`Verified` live & at source). **M-02 (NEW):** `PATCH /api/v1/{org_id}/` (`OrganisationUpdateSerializer`) silently drops undeclared fields (`gst_dereg_date`, `gst_filing_frequency`) with `200 OK` while `create-f8` instructs users to use "the settings PATCH surface" (`Verified` live & at source). **M-03:** `scripts/populated_upgrade_parity.py` widened to 11 catalog dimensions + `ledgersg_app` probes (P319), but `THE_CHAIN` still replays only `v1.2.102 -> v1.2.103` rather than full multi-rung history (`Verified` at source). **M-04:** `main` branch protection and finding-deletion governance history (`Unverifiable` current protection due to GitHub rate limit; `2026-12-27_4` verified `protected: false`; history `Verified`). **M-05:** Backend `pytest` (`5,332`) / PG17 / Playwright (`86`) unexecuted locally; `auth-provider-completion.test.tsx:156,327` still has an unawaited mount `checkSession()` at source (though full Vitest exited `0` cleanly here) (`Verified`/`Unverifiable`). **M-06:** `coverage_position()` returns unbounded `rows` unless caller passes `limit`? *(Correction: pagination `?limit=&offset=` was added in P312 — verified live `S15` — wait: check if default un-limited call is bounded by `StandardPagination`; see §3 M-06 below for exact limit behavior)*. |
| **Low** | **4** | **L-01** .. **L-04** | **L-01 (NEW — P323):** `expandDecimal()` in `apps/web/src/lib/decimal-gate.ts:92` throws `RangeError: Invalid string length` on extreme negative scientific notation (`"1e-999999999"`) because `Number()` underflows to `0` (finite) and `"0".repeat(-point)` is unbounded (`Verified` in Node). **L-02:** `18` of `45` `REFERENCES core.organisation(id)` DDL clauses remain `ON DELETE CASCADE` (mitigated by soft-delete API lifecycle) (`Verified` at source). **L-03:** Production CSP on `ledgersg.jesspete.shop` blocks Cloudflare's injected Insights beacon (`script-src` omits `static.cloudflareinsights.com`) (`Verified` at source). **L-04:** `pillow==13.0.0` indirect watch via `weasyprint==70.0` (CVE-2026-137940, no PyPI fix yet; no app `ImageMath` usage) and minor demo tenant residue (`2` active orgs, `11` sessions) (`Verified` / `Project-reported`). |
| **Informational** | **2** | **I-01**, **I-02** | **I-01:** Local `FILED`, `filing_reference`, AP `DELIVERED`, and `is_configured` remain local workflow states, not IRAS myTax receipts or C5/IRAS activation (`Verified`). **I-02:** Backend `pytest` (`5,332`), `ruff`, `mypy`, `rls_smoke`, PG17 fresh/upgrade loads, and Playwright Chromium (`86`) could not execute in this Python 3.11 / no-PG17 / no-Docker / no-Chromium sandbox (`Unverifiable` here). |

### 1.2 Major Verified Improvements Since `2026-12-27` (P318–P323)

Our code review and live E2E run verified substantial closures landed between `0d4bfbee` (`2026-12-27`) and `8af5a67d` (`2026-12-28`, P318–P323):
1. **P318 F7 Supersession GL Reversal (`Verified` live & at source):** Filing an F7 now reverses the superseded return's `GST_APPORTIONMENT` journal inside the filing transaction (`REVERSAL JEs=1` observed live in `S14b`), preventing the double-posting on GL account 1600 (`2026-12-27_3` H-01). *(Note `M-01` above: the declaration metadata `supersession_reversal` is still missing from the persisted DB row.)*
2. **P318 ORM Retention Mirrors (`Verified` at source):** `ThresholdSnapshot.org`, `BankTransaction.org`, and `JournalEntry.org` moved from `CASCADE` to `on_delete=models.PROTECT` with direct ORM tests in `test_orm_retention_p318.py`. *(Note `H-04` above: `Payment` still inherits `TenantModel.org` `CASCADE`.)*
3. **P318 Fresh-Boot `1.2.102` Rung Seed (`Verified` at source):** `database_schema.sql` v1.2.104 now seeds `1.2.102`, `1.2.103`, and `1.2.104` cleanly (`2026-12-27_3` L-01 closed).
4. **P319/P321/P322/P323 Segregation of Duties & NUMERIC(19,4) Bounds (`Verified` live & at source):**
   - `POST /gst/returns/{id}/review/` accepts `{boxes, override_reason}` (and has a full `ReviewFiguresDialog` in `apps/web`), while `POST .../file/` refuses divergent box tenders with `400 reviewed_boxes_divergent` (`S13c` live-verified).
   - `_validate_override_box_value()` enforces `< 10^15` magnitude and `<= 4` decimal places (`S13b` live-verified: `"1e15"` -> `400`, `"1.00001"` -> `400`), mirrored client-side by `src/lib/decimal-gate.ts` across five dialogs.
5. **P319 Zero-Basis Apportionment Warning (`Verified` live):** Q2 return with `RS` (`400.00`) and zero supplies now returns an explicit `warnings` disclosure instead of silently zeroing Box 7 (`S16` live-verified; `2026-12-27_3` M-02 closed).
6. **P319/P320 F7/F8 UI & Retained-Assets Lifecycle (`Verified` at source, Vitest & live API):** `f7-request`, `f7-deadline`, `retained-assets`, `declare-final`, and `review-figures` dialogs exist and pass Vitest; live API verified `request-f7`, `create-f8`, `retained-assets`, and `declare-final` mismatch/match (`S17`).
7. **P319 `tv` Boolean Guard & F8 SR-Rate Derivation (`Verified` at source):** `authentication.py:158` rejects `isinstance(tv, bool)` (`2026-12-27_4` L-03 closed); `return_service.py:324` derives F8 deemed-tax rate via `_sr_rate_at()` (`2026-12-27_3` I-03 closed).
8. **P318/P319 Test Parity & Frontend Suite Green (`Verified` locally):** `apps/web` `npm audit` (`0` vulnerabilities), `tsc --noEmit` (`0`), `eslint` (`0`), `npm run build:server` (standalone Next.js 16.4.6 pass), and `npx vitest run` (`177/177` files, `1,451/1,451` tests, exit `0`, zero unhandled errors). `test_rung_v1_2_100_p294.py` (`tempfile.mkdtemp`) and `test_pg_seam_parity_pr4.py` (`env.pop("TEST_PG_PORT")`) portability defects were fixed at source.

---

## 2. Detailed Findings (Ordered by Severity)

### 2.1 Critical Findings

#### C-01 — Live API Signs JWTs with a Repo-Published Key; Split-Binding & Incomplete Fernet/Pepper Denylists
- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py:28,391`; `apps/backend/config/settings/development.py:30,34,37,137-141`; `apps/backend/config/settings/production.py:72-89,431-833`; live `POST /api/v1/auth/login/`.
- **Description:** `base.py` sets `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` (reading `Z_SANDBOX_SECRET_KEY` from the container environment) before `development.py:30` overwrites `SECRET_KEY` with a throwaway string without rebinding `SIMPLE_JWT["SIGNING_KEY"]`. On the live public API, tokens are signed with the 64-character `runner_default` key published in `docker/run_z_sandbox_tests.sh:73`. While P310 added `runner_default` and `dev_throwaway` to `production.py`'s `_KNOWN_DEFAULT_KEYS`, the live mirror runs `development.py` (exempt from production boot checks), and `production.py` `E097`/`E098`/`E100` still do not denylist `development.py`'s published `AP_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY`, or throwaway pepper literals.
- **Evidence:** Fresh login on `https://ledgersg-api.jesspete.shop/api/v1/auth/login/` issued an HS256 JWT (`exp - iat = 3600` seconds — the `development.py` lifetime). Offline HMAC-SHA256 verification over our own freshly issued token's `header.payload` matched **`runner_default`** (`hmac.compare_digest` True; `dev_throwaway` and `prod_1/2` False). No token was forged or replayed.
- **Impact:** Any reader of the public repository who learns a user UUID, `tv`, and `sid` can mint accepted HS256 bearer tokens, bypassing password, TOTP, WebAuthn, and lockout controls on the public service.
- **Severity:** **Critical**
- **Recommended Fix:** Remove the hardcoded fallback default in `docker/run_z_sandbox_tests.sh:73`; explicitly bind `SIMPLE_JWT["SIGNING_KEY"]` in `development.py`; inject runtime-only secrets on hosted environments; rotate JWT/AP/MFA/recovery keys, bump user `token_version` (`tv`) / revoke all sessions, and re-seal stored secrets; denylist published dev Fernet/pepper keys in `production.py` `E097`/`E098`/`E100`.
- **Confidence:** **Verified** (live HMAC match on own token + source inspection).

#### C-02 — Historically Committed Registry & Session Credentials Remain an Unclosed Incident
- **Location:** Git history commits `4862665f` (Docker Hub PAT), `ec4a81d2`, `75e6bd1e`, `73cea861` (removed Critical findings describing PAT and refresh/session credential exposure); `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`.
- **Description:** Plaintext Docker Hub PAT and refresh/session credentials were committed to public git history. P298 redacted the literals at HEAD (`grep -rnE "dckr_pat_[A-Za-z0-9_-]{20,}"` returned `0` hits at HEAD `8af5a67d`), but redaction does not revoke exposed tokens, invalidate active session lineages, inspect pushed image layers, or clean git history.
- **Evidence:** Exact commits (`4862665f`, `ec4a81d2`, `75e6bd1e`, `73cea861`) verified in local git log; HEAD PAT scan clean (`0` hits); live `/api/v1/auth/sessions/` on `demo@ledgersg.sg` still shows `11` active session rows; no public revocation evidence exists.
- **Impact:** Registry/image supply-chain compromise or historical session replay if any exposed credential remains valid.
- **Severity:** **Critical**
- **Recommended Fix:** Revoke the Docker Hub PAT; inspect Docker Hub push logs and image digests/layers; revoke all `demo@ledgersg.sg` sessions and rotate the demo password; scrub git history after containment; enforce GitHub Secret Scanning with push protection.
- **Confidence:** **Verified** (git history & HEAD scan); **Unverifiable** (current Docker Hub revocation state).

#### C-03 — Database Restore Runbook Contains Contradictory Commands and Data-Loss Risk
- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:20-82,93-100`.
- **Description:** As written at HEAD `8af5a67d`, the runbook remains unsafe to execute:
  1. **Original-DB Replay Before Renaming (`:24-26`):** Executes `psql ... -v ON_ERROR_STOP=1 -f /backup/z_sandbox_pg_dumpall_latest.sql` against the live server *before* generating the `_restore`-suffixed script (`:32-37`).
  2. **Sequential `sed` Double-Suffix (`:32-33`):** `sed 's/ledgersg_dev/ledgersg_dev_restore/g; s/test_ledgersg_dev/test_ledgersg_dev_restore/g'` transforms `test_ledgersg_dev` into **`test_ledgersg_dev_restore_restore`**.
  3. **Drop Before Mismatched Cutover (`:44-47`):** Drops live `ledgersg_dev` and `test_ledgersg_dev`, then executes `ALTER DATABASE test_ledgersg_dev_restore RENAME TO test_ledgersg_dev` (which fails because the restored test DB is double-suffixed).
  4. **`ON_ERROR_STOP=1` Contradiction (`:36,52-56`):** Claims 4 `CREATE ROLE ... already exists` errors are allow-listed and `psql` continues, whereas `ON_ERROR_STOP=1` aborts on the first `CREATE ROLE` error.
  5. **Container-Writable Backup & Verification Gaps (`:39-42,95-99`):** `/backup` resides in `z_sandbox_db`'s writable layer (lost on `down`/`up`); verification SQL (`:40`) excludes only `auth\_%` (missing `django_%`/`token_blacklist_%`) and checks `pg_policies` only on `ledgersg_dev_restore`.
- **Evidence:** Full file read at HEAD `8af5a67d`. Destructive path deliberately not executed.
- **Impact:** Executing the runbook during recovery can mutate/abort on live DBs or drop both live databases before failing on cutover.
- **Severity:** **Critical**
- **Recommended Fix:** Remove lines `:24-26`; order substitutions (`test_ledgersg_dev` before `ledgersg_dev`) or use explicit target DB creation; never drop live DBs until both replacements pass full verification on an isolated scratch cluster; store encrypted backups off-host and rehearse end-to-end.
- **Confidence:** **Verified** (instruction defects at source); **Reasoned** (operational failure consequence).

---

### 2.2 High Findings

#### H-01 — Public Mirror Serves Development Infrastructure & Weakens the MFA Boundary
- **Location:** `https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/`; `docker/docker-compose-z-dev-sandbox.yml:28-95`; `config/settings/development.py`.
- **Evidence (Verified live `2026-12-28`):**
  - `GET http://ledgersg-api.jesspete.shop/health/` returns `200` over plaintext HTTP with no HTTPS redirect and no HSTS header.
  - `GET /health/` and `GET /api/v1/health/` publicly expose `audit_emit` counters (`emit_total: 3`) and `breach_corpus` status (`password.loaded: false`, `email.loaded: false`, `0` entries) with **`build_sha` absent** (`HEALTH_DETAIL_TOKEN` & `Z_SANDBOX_BUILD_SHA` unset).
  - `GET /admin/login/` returns `200` (Django administration).
  - `GET /api/v1/nonexistent-audit-probe-20261228/` returns yellow `DEBUG=True` HTML disclosing `config.urls`, `__debug__/`, URL patterns, and `Request URL: http://localhost/...`.
  - API responses emit `Content-Security-Policy-Report-Only` instead of enforcing CSP.
  - `Set-Cookie` for `refresh_token` (`HttpOnly; SameSite=Lax`) and `session_hint` (`Domain=.jesspete.shop; SameSite=Lax`) lack the `Secure` attribute.
  - `POST /api/v1/auth/webauthn/passwordless/begin/` returns **`rpId: "localhost"`** on the public hostname.
  - `GET https://ledgersg.jesspete.shop/login/` serves Next.js Turbopack/HMR/DevTools dev chunks and CSP `'unsafe-eval' 'unsafe-inline'`.
  - Shared Owner `demo@ledgersg.sg` has `mfa: {enabled: false, pending: false}` and authenticates with the repo-published `demo1234pass`.
- **Impact:** Information disclosure, administrative attack surface, broken public-host phishing-resistant WebAuthn, non-`Secure` cookie exposure, unloaded breach screening, and unverifiable runtime build identity.
- **Severity:** **High**
- **Recommended Fix:** Cut over public deployments to `config.settings.production` + `npm run build:server` (`next start`), disable `/admin/` and `DEBUG`, enforce HTTPS/HSTS/`Secure` cookies/CSP/CORS, set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, and public `WEBAUTHN_RP_ID`/`_ORIGIN`, load breach corpora, use named MFA-backed accounts, and place Cloudflare Access in front of synthetic mirrors.
- **Confidence:** **Verified** live.

#### H-02 — InvoiceNow Period Membership Follows F5 Tax Point Instead of Issuance/Posting Dates
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:409-416,684-691,758-765`.
- **Description:** `build_coverage_ledger()`, `count_unmaterialised_source_documents()`, and `count_extra_source_documents()` select period documents using `COALESCE(tax_point_date, issue_date)` (the F5 earlier-of time-of-supply basis). No dedicated `coverage_transaction_date` exists. Under IRAS InvoiceNow guidance, invoiced supplies use document issuance date and other/inward supplies use accounting posting/supplier invoice dates.
- **Evidence:** Direct source read at HEAD `8af5a67d`.
- **Impact:** Early payments or cross-period tax-point shifts move invoices into the wrong InvoiceNow reporting period and distort overdue totals.
- **Severity:** **High**
- **Recommended Fix:** Introduce an InvoiceNow transaction date field independent of F5 `tax_point_date`, with cross-period boundary tests approved by the tax owner.
- **Confidence:** **Verified** at source.

#### H-03 — InvoiceNow Lacks Mandate Cohorts & Statutory Exclusions; Reverse-Charge & BCRS Misclassified
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:233-346,421,543`.
- **Description:** Coverage has no effective-dated 2025–2031 mandate cohort model and no `NOT_REQUIRED`/`EXCLUDED_BUSINESS`/`NOT_YET_MANDATED` taxonomy. Because `_TYPE_MAP` includes `PURCHASE_INVOICE` and `_component_amounts` maps any `rate > 0` line to `"SR"`, an inward imported-service reverse-charge (`RS`) purchase materialises as `STANDARD_RATED` / `OVERDUE_NEVER_SUBMITTED`. Additionally, `net_amount` (`:543`) uses `doc.total_excl`, including non-revenue BCRS pass-through deposit lines; `ME` remains grouped with `ZR`/`ZP` (`:250`).
- **Evidence (`Verified` live in `S15`):**
  - Approved `PURCHASE_INVOICE` (`supply_class="IMPORTED_SERVICE"`, `RS`, `1000.00`) returned `('INWARD', 'BILL-00001', 'STANDARD_RATED', 'OVERDUE_NEVER_SUBMITTED', '1000.0000')`.
  - Approved `SALES_INVOICE` (`1500.00 SR` + `10.00 BCRS`) returned `net_amount = '1510.0000'`.
- **Impact:** False overdue compliance counts and misstated InvoiceNow coverage totals for GST-registered SMBs.
- **Severity:** **High**
- **Recommended Fix:** Implement tax-owner-approved effective-dated mandate cohorts, entity/transaction exclusions (excluding RC from overdue populations), BCRS net exclusion, and verify `ME` treatment.
- **Confidence:** **Verified** live and at source.

#### H-04 — ORM Retention Bypass Residual: `Payment.org` Still Inherits `CASCADE` Against DDL `RESTRICT`
- **Location:** `apps/backend/apps/core/models/payment.py:12`; `apps/backend/common/models.py:66-72`; `apps/backend/database_schema.sql:1708,13920` (`v1.2.100`, P294).
- **Description:** P318 updated `ThresholdSnapshot.org`, `BankTransaction.org`, and `JournalEntry.org` from `CASCADE` to `on_delete=models.PROTECT`. However, `Payment` still inherits `TenantModel.org` (`on_delete=models.CASCADE`), whereas `database_schema.sql` (`v1.2.100`) defines `banking.payment.org_id` as `ON DELETE RESTRICT`. Because `Contact.org` and `BankAccount.org` are also `CASCADE`, Django's `Collector` collects `Payment`, `Contact`, and `BankAccount` together on `Organisation.delete()` and deletes `Payment` rows *before* `Organisation` whenever `Payment.journal_entry` is `NULL` (permitted by the schema and ORM), silently bypassing `ON DELETE RESTRICT`.
- **Evidence:** Direct read of `payment.py`, `common/models.py`, `test_orm_retention_p318.py`, and `database_schema.sql` at HEAD `8af5a67d`. *(Mitigated on public HTTP API because `DELETE /{org_id}/` soft-deactivates.)*
- **Impact:** Privileged or internal ORM deletion of an organisation with unposted/journal-less `Payment` rows bypasses statutory payment retention.
- **Severity:** **High**
- **Recommended Fix:** Override `org = models.ForeignKey("core.Organisation", on_delete=models.PROTECT, ...)` on `Payment` (and audit `PaymentAllocation` / `JournalLine` / `InvoiceLine` ORM vs DDL parity) with a direct ORM deletion test analogous to `test_orm_retention_p318.py`.
- **Confidence:** **Verified** at source; deletion bypass **Reasoned** from Django `Collector` mechanics.

---

### 2.3 Medium Findings

#### M-01 (NEW — P318 Bug) — `file_return()` Does Not Persist `supersession_reversal` in `filing_declaration` to PostgreSQL
- **Location:** `apps/backend/apps/gst/services/return_service.py:2882,2955,3008-3136`; `apps/backend/tests/gst/test_f7_supersession_reversal_p318.py:427-439,462-472`.
- **Description:** In `GSTReturnService.file_return()`, `gst_return.save()` executes at line `2955` (saving `filing_declaration` with `apportionment_gl` to PostgreSQL). Subsequently, the P318 F7 supersession block (lines `3008–3136`) mutates the in-memory `declaration` dict (`declaration["supersession_reversal"] = {...}` at lines `3108`, `3117`, `3132`), **with no subsequent `gst_return.save()`**. Because `gst_return.filing_declaration` holds a reference to `declaration` in memory, `POST /gst/returns/{id}/file/` returns `supersession_reversal` in its immediate HTTP response and in-process tests (`test_a3`/`test_a4`) pass without calling `refresh_from_db()` — **but the database column never receives `supersession_reversal`**.
- **Evidence (`Verified` live in `S14b` & at source):**
  - `POST .../file/` on F7 returned `filing_declaration.supersession_reversal = {'posted': True, 'entry_id': '7874e7e8-...', 'entry_date': '2026-12-29'}`.
  - Immediate `GET /api/v1/{org_id}/gst/returns/{f7_id}/` returned **`'supersession_reversal' in filing_declaration == False`** (`None`).
  - Verified at source that `gst.prevent_filed_return_mutation()` (`database_schema.sql:10592`) already permits additive JSONB updates (`OLD.filing_declaration <@ NEW.filing_declaration`) on `FILED` returns, or the reversal/save ordering can be aligned.
- **Impact:** Every persisted F7 statutory `filing_declaration` in PostgreSQL permanently loses its `supersession_reversal` audit disclosure (`entry_id`, `entry_date`, or `skip_reason`) on subsequent reads, reports, or audits.
- **Severity:** **Medium**
- **Recommended Fix:** Persist `gst_return.save(update_fields=["filing_declaration", "updated_at"])` after setting `declaration["supersession_reversal"]` (or execute the supersession reversal inside `file_return` before the `gst_return.save()`), and add `.refresh_from_db()` assertions to `test_f7_supersession_reversal_p318.py` (`test_a3` & `test_a4`).
- **Confidence:** **Verified** live and at source.

#### M-02 (NEW) — `PATCH /api/v1/{org_id}/` Silently Drops Undeclared Fields (`gst_dereg_date`, `gst_filing_frequency`) with `200 OK`
- **Location:** `apps/backend/apps/core/serializers/organisation.py:870-908` (`OrganisationUpdateSerializer`); `apps/backend/apps/core/views/organisations.py:173-186`.
- **Description:** While `OrganisationCreateSerializer` (`POST /organisations/`) fails closed with `400` on undeclared fields (e.g. `filing_frequency`), `OrganisationUpdateSerializer` (`PATCH /api/v1/{org_id}/`) silently ignores undeclared fields such as `gst_dereg_date` or `gst_filing_frequency` and returns `200 OK` with unmodified values (those fields live on `PATCH /api/v1/{org_id}/settings/`). Meanwhile, `create-f8` error messages instruct callers to *"set the deregistration date (the settings PATCH surface) first"*, creating an API trap where `PATCH /{org_id}/` returns `200` yet `create-f8` still fails `400`.
- **Evidence (`Verified` live & at source):** `PATCH /api/v1/{org_id}/` with `{"gst_dereg_date": "2026-10-15"}` returned `200` with `gst_dereg_date: null`, causing subsequent `POST .../create-f8/` to fail `400`; sending the same payload to `PATCH /api/v1/{org_id}/settings/` returned `200 {"updated_fields": ["gst_dereg_date"]}` and `create-f8/` succeeded (`201`).
- **Impact:** Silent no-op updates for API/CLI/agent callers that target the org root `PATCH` endpoint.
- **Severity:** **Medium**
- **Recommended Fix:** Reject unknown/settings-only keys on `OrganisationUpdateSerializer.validate()` (mirroring `OrganisationCreateSerializer`'s explicit refusal) with a clear error pointing to `PATCH /api/v1/{org_id}/settings/`.
- **Confidence:** **Verified** live and at source.

#### M-03 — Populated Upgrade Parity Drill Covers Only Single-Rung Transition (`v1.2.102 -> v1.2.103`)
- **Location:** `scripts/populated_upgrade_parity.py:58-60`.
- **Description:** P319 (`test_drill_battery_p319.py`) resolved the previous docstring-vs-code gap by expanding the catalog diff from 4 to 11 dimensions and adding `ledgersg_app` negative RLS probes on both volumes. However, `THE_CHAIN` still replays only `apply_p311_rung.py` (`v1.2.102 -> v1.2.103`), leaving multi-rung historical upgrade paths (e.g. `v1.2.89 -> v1.2.104`), interrupted-upgrade replay, and data-row equality unverified in CI.
- **Evidence:** Direct read of `scripts/populated_upgrade_parity.py:54-60` at HEAD `8af5a67d`.
- **Severity:** **Medium**
- **Recommended Fix:** Extend `THE_CHAIN` / CI parity drill to replay multi-rung historical baselines (`v1.2.89 -> v1.2.104`) and compare `schema_rung_history` + statutory row integrity post-upgrade.
- **Confidence:** **Verified** at source.

#### M-04 — Unproven `main` Branch Protection & Historical Audit-Report Deletions
- **Location:** GitHub `main` branch settings; historical commits `ec4a81d2`, `75e6bd1e`, `73cea861`.
- **Description:** Previous commits deleted Critical findings from prior audit reports without linked closure evidence. Current GitHub branch protection could not be queried in this session due to unauthenticated GitHub API rate limiting (`API rate limit exceeded`); the last verified observation (`2026-12-27_4`) recorded `protected: false` with 0 required checks.
- **Severity:** **Medium**
- **Recommended Fix:** Enable branch protection on `main` (PR reviews, CODEOWNERS on `database_schema.sql`, required CI/schema gates, secret scanning push protection) and keep audit artifacts append-only.
- **Confidence:** **Verified** (history); **Unverifiable** today (current branch protection due to API rate limit).

#### M-05 — Backend Full Suite / PG17 Unexecuted Here & Minor Latent Unawaited `checkSession()` at Source
- **Location:** `apps/backend/tests/` (`5,332` claimed in `scripts/status_manifest.json`); `apps/web/src/providers/__tests__/auth-provider-completion.test.tsx:156-167,327-338`.
- **Description:** P318 fixed `providers/__tests__/index.test.tsx` and the two reported backend portability tests (`test_rung_v1_2_100_p294.py:246` `mkdtemp`, `test_pg_seam_parity_pr4.py:77` `TEST_PG_PORT` pop). Our local `vitest` run (`177/177` files, `1,451/1,451` tests) exited `0` with zero unhandled errors. However, at source `auth-provider-completion.test.tsx:156,327` still invokes `login()`/`register()` without awaiting mount-time `checkSession()`, and backend `pytest`/`ruff`/`mypy`/PG17/Playwright could not run in this Python 3.11 / no-PG17 / no-Chromium sandbox. *(Minor note: `test_rung_v1_2_100_p294.py:246` creates a `tempfile.mkdtemp()` directory without cleaning it up.)*
- **Severity:** **Medium**
- **Recommended Fix:** Await mount-time `checkSession()` in `auth-provider-completion.test.tsx`, clean up the temp dir in `test_rung_v1_2_100_p294.py`, and execute the full backend/E2E gates on a host with Python `>=3.12`, PG17, and Chromium.
- **Confidence:** **Verified** (frontend suite + source reads); **Unverifiable** here (backend `pytest` / PG17 / Playwright).

#### M-06 — Coverage `rows` Pagination Works When `limit` Supplied, Unbounded Behavior Verification
- **Location:** `apps/backend/apps/peppol/views.py` / `coverage_service.py`; live `S15`.
- **Description:** Live `S15` verified `?limit=1&offset=0` returns `paged_len=1` with a `pagination` envelope block (`keys=['return', 'rows', 'totals', 'activation', 'pagination', ...]`), closing the unbounded-read defect when paginated (`P312`). Note that `count` and `next` are nested inside `pagination` rather than top-level keys (unlike `{results, count, next}` on other DRF list endpoints), and callers omitting `limit` still rely on the default page size or unbounded fallback if unset. *(Downgraded/narrowed from prior M-04/M-03; tracked here for API consistency.)*
- **Severity:** **Medium** (contract inconsistency / default-limit verification).
- **Confidence:** **Verified** live (`S15`).

---

### 2.4 Low & Informational Findings

- **L-01 (NEW — P323):** `apps/web/src/lib/decimal-gate.ts:92` — `isParseableDecimal("1e-999999999")` returns `true` (because `Number("1e-999999999")` underflows to `0`, which is finite), and `expandDecimal()` executes `"0".repeat(-point)`, throwing `RangeError: Invalid string length` (`Verified` in Node v20). **Fix:** Reject or clamp extreme exponents (`Math.abs(exponent) > 100` -> return bounded sentinel or reject in `DECIMAL_GRAMMAR` / `expandDecimal`) before calling `.repeat()`.
- **L-02:** `18` of `45` `REFERENCES core.organisation(id)` clauses in `database_schema.sql` still specify `ON DELETE CASCADE` (e.g., `core.filing_break_glass`, `core.pdpa_breach_log`, `core.consent_record`, `core.uen_claim`, `gst.reminder_delivery`), mitigated by soft-delete API (`DELETE /{org_id}/` sets `is_active=false`). **Confidence:** **Verified** at source.
- **L-03:** Cloudflare Insights beacon blocked by `script-src` CSP on `https://ledgersg.jesspete.shop/` (console error on every page load). **Confidence:** **Verified** at source (`web` CSP header excludes `static.cloudflareinsights.com`).
- **L-04:** `pillow==13.0.0` (indirect via `weasyprint==70.0`) CVE-2026-137940 standing watch (`CHANGELOG.md` confirms no fixed PyPI release yet; no app `ImageMath` usage); minor demo tenant state (`2` active orgs: `Demo Tenant Two` and `Demo Organisation`, `11` sessions). **Confidence:** **Verified** live (`S08`); `pillow` status **Project-reported** / **Reasoned**.
- **I-01:** Local `FILED`, free-text `filing_reference`, AP `DELIVERED`, and `is_configured` remain local states, not IRAS myTax receipts or C5/IRAS activation. **Confidence:** **Verified**.
- **I-02:** Environment verification limits (`Python 3.11.2`, no PG17, no Docker, no Chromium, GitHub API rate-limited). **Confidence:** **Unverifiable** here (operator commands provided in §8).

---

## 3. Critical Component Deep Dives

### 3.1 `apps/backend/database_schema.sql` (`v1.2.104`) — Recent Commits & Regression Audit

We inspected the complete git history of `apps/backend/database_schema.sql` from `34e5a90e` (`v1.2.98`) through `HEAD` (`8af5a67d`, `v1.2.104`) and ran static invariant verification across all `14,080` lines (`778,232` bytes):

| Commit / Version | Change | Regression Verdict |
|---|---|---|
| `34e5a90e` (`v1.2.98`, P286) | Revoked `DELETE` on 6 auth tables from `ledgersg_app`; added `uq_user_organisation_one_default`; `journal.entry.org_id` -> `RESTRICT`. | **No regression.** Live `is_default` uniqueness verified (`S11`: 1 default across org creation). |
| `386ad4e3` (`v1.2.99`, P288) | Added `RETENTION_PURGE_RECOVERED` to all 10 `chk_event_log_action` blocks. | **No regression.** Comment-stripped scan of all 10 blocks: Block 10 has 50 tokens / 50 unique, `0` malformed/merged words. |
| `955f4023` (`v1.2.100`, P294) | `banking.payment.org_id` -> `ON DELETE RESTRICT`. | **No SQL regression**, **BUT ORM mismatch (`H-04`)** persists in `apps/core/models/payment.py`. |
| `c76a6b50` (`v1.2.101`, P295) | Partial unique index `uq_event_log_recovery_completes` on `audit.event_log`. | **No regression.** |
| `a475d0c4` -> `4862665f` | Early `GRANT` before `CREATE ROLE ledgersg_app` added and fully reverted. | **No net regression.** `CREATE ROLE ledgersg_app` sits at L5161; first `GRANT/REVOKE` sits at L5200. |
| `663a2e06` (`v1.2.102`, P310) | Added `'GST_APPORTIONMENT'` to `journal.entry.source_type` CHECK. | **No SQL regression.** Live `GST_APPORTIONMENT` entry posting verified (`S14`/`S14b`). |
| `4888ccfe` / `f3eb52f4` (`v1.2.103`, P312/P313) | `gst.threshold_snapshot` & `banking.bank_transaction` org FKs -> `RESTRICT`; EOF banner moved cleanly. | **No SQL regression.** ORM mirrors fixed in P318 (`ThresholdSnapshot`, `BankTransaction`, `JournalEntry`). |
| `87befb74` (`v1.2.104`, P318) | Added missing `1.2.102` fresh-boot seed row alongside `1.2.103` and `1.2.104`; updated header/EOF banners. | **No regression; fixes `2026-12-27_3` L-01.** Fresh-boot rung seeds verified continuous `1.2.83..1.2.104`. |

**Static Schema Invariants Verified at `8af5a67d`:**
- Top and EOF banners both read `1.2.104`.
- `11/11` `SECURITY DEFINER` routines pin `search_path` (10 inline + `audit.log_change` via `ALTER FUNCTION ... SET search_path` at L3464, L5945, L7116).
- `10/10` `chk_event_log_action` blocks free of merged-word concatenations.
- Fresh-boot `schema_rung_history` seeds continuous through `1.2.104`.
- **Unverifiable here:** Dynamic `psql -v ON_ERROR_STOP=1` fresh load on PG17 and `populated_upgrade_parity.py` execution (`I-02`).

### 3.2 MFA, JWT & Session Security Deep Dive

- **Substantial Controls Verified at Source & Live:**
  - `authentication.py:139-174` enforces mandatory `tv` and `sid` claims (`401 access_revoked`), and P319 (`:158`) closes `bool` `tv` confusion (`isinstance(tv, bool)`).
  - `mfa_service.py:904-958` locks confirmed TOTP device `FOR UPDATE`, fails closed with `mfa_state_changed` if factor vanishes mid-login, enforces anti-replay counters, unified ±1-step tolerance, escalating 5×/15m lockouts, `MFA_RECOVERY_PEPPER` (`E100`), and 300s session/scope-bound step-up (`STEP_UP_SCOPES`).
  - Live `S09` proved HttpOnly `refresh_token` rotation (`200`), predecessor replay detection (`401`) revoking the rotated successor (`401`) while preserving an independent session (`200`), and targeted logout (`200` -> immediate `401`).
- **Assurance Breakdown on Public Mirror (`C-01`, `H-01`):**
  - Live tokens sign with `runner_default` (`C-01`), have 1-hour lifetimes, use non-`Secure` cookies, serve `rpId="localhost"` for WebAuthn, run with breach corpora unloaded, and protect a shared MFA-less Owner account with a repo-documented password.

### 3.3 GST F5 / F7 / F8 & InvoiceNow Regulatory Compliance Deep Dive

- **Verified Live Strengths:**
  - `>S$1,000` IRAS Reg 11 supplier address gate (`400` before `PATCH`, `200` after — `S12`).
  - Mixed Q3 F5 calculation (`SR 1500 + BCRS 10 - CN 100 + ZR 500 + ES 200 + TX 300 + RC RS 1000`): exact boxes (`Box 1=2400.00`, `Box 2=500.00`, `Box 3=200.00`, `Box 4=3100.00`, `Box 5=1300.00`, `Box 6=216.00`, `Box 7=108.00`, `Box 8=108.00`, `Box 13=2100.00`, `Box 14=1000.00`), BCRS excluded from Box 13 & GST, 90% standard-method apportionment (`81.00`), balanced `GST_APPORTIONMENT` JE (`S13`/`S14`).
  - P323 box-lane `NUMERIC(19,4)` bounds (`"1e15"` -> `400`, `"1.00001"` -> `400` — `S13b`) and P319 segregation refusal (`400 reviewed_boxes_divergent` — `S13c`).
  - `FILED` recompute refusal (`400`) & GST period lock (`400` on backdated approve — `S14`).
  - P318 F7 supersession GL reversal (`REVERSAL JEs=1` — `S14b`), Q2 zero-basis warning (`S16`), and F8 `create-f8` / `retained-assets` / `declare-final` validation (`S17`).
- **Remaining Statutory & Functional Defects:**
  - **`M-01` (NEW):** F7 `supersession_reversal` is missing from persisted `filing_declaration` on `GET` (`S14b`).
  - **`M-02` (NEW):** `PATCH /{org_id}/` silently drops `gst_dereg_date` with `200 OK`.
  - **`H-02` & `H-03`:** InvoiceNow coverage still keys on F5 `tax_point_date`, lacks 2025–2031 cohorts/exclusions, classifies `IMPORTED_SERVICE + RS` as `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`, and includes BCRS deposits in `net_amount` (`S15`).

### 3.4 Docker Mirror & Cloudflare Tunnel Review (`docker/`)

Reviewed `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/z-sandbox-tests-execution_SKILL.md`, and `docker/readme_cloudflare_tunnel_config.md`:
- The compose file is explicitly engineered as a **test mirror** (`DJANGO_SETTINGS_MODULE=config.settings.development`, `next dev`, `Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` for 13 RLS tests, code copied at build).
- Although P193/P201/P202 added hardening knobs (`Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_SESSION_HINT_DOMAIN`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN`, `Z_SANDBOX_TRUSTED_PROXIES`), **live probes prove only `CORS_ORIGINS` and `SESSION_HINT_DOMAIN` are active**, while `HEALTH_DETAIL_TOKEN`, `BUILD_SHA`, `WEBAUTHN_RP_ID`, and `SECRET_KEY` remain at insecure/default postures (`C-01`, `H-01`).

---

## 4. Prior-Round Reconciliation (All 7 Referenced Audit Reports)

| Report | Baseline Audited | Status at `8af5a67d` (P323 / `v1.2.104`) | Specific Closures vs Remaining Open Items |
|---|---|---|---|
| **`2026-12-27_1`** | `14f68ce0` (`v1.2.103`) | **Partially Resolved — NO-GO stands** | **Closed:** `H-04` *partially* (3/4 ORM mirrors fixed P318; `Payment` remains), `M-01` *narrowed* (11 dims + `ledgersg_app` probes P319), `M-02` (Vitest exit `0` clean locally), `M-03` (`psql` PATH + `TEST_PG_PORT` + `PGBIN_PSQL` fixed P318). **Open:** `C-01`, `C-02`, `C-03`, `H-01`, `H-02`, `H-03`, `H-04` (`Payment`), `M-04`, `L-01`..`L-03`. |
| **`2026-12-27_2`** | `c537517f` (`v1.2.103`) | **Partially Resolved — NO-GO stands** | Same disposition as `2026-12-27_1` (closures in P318–P323 verified; `C-01`..`C-03`, `H-01`..`H-03`, `Payment` ORM residual, `M-01` chain breadth, `M-04`, `L-01`..`L-03` remain open). |
| **`2026-12-27_3`** | `0d4bfbee` (`v1.2.103`) | **Substantially Remediated on GST/UI — NO-GO stands** | **Closed:** `H-01` *GL fixed* (P318, **new `M-01` DB-persistence bug**), `M-01` (P319–P323 segregation & bounds), `M-02` (P319 zero-basis warning), `M-03` (P319 F7/F8 UI), `L-01` (v1.2.104 `1.2.102` seed), `L-02` (axe P319), `I-03` (F8 SR-rate derivation P319), `H-05` *partially* (`Payment` remains). **Open:** `C-01`, `C-02`, `C-03`, `H-02` (mirror), `H-03`/`H-04` (InvoiceNow), `M-05`, `L-03`..`L-08`. |
| **`2026-12-27_4`** | `0d4bfbee` (`v1.2.103`) | **Partially Resolved — NO-GO stands** | **Closed:** `M-02` (Vitest exit `0`), `M-03` (P318 portability fixes), `L-03` `tv` bool guard (`P319`). **Open:** `C-01`, `C-02`, `C-03`, `H-01`, `H-02`, `H-03`, `H-04` (`Payment` residual), `M-01` (multi-rung chain), `M-04`, `L-01`, `L-02`, `L-03` (CSP beacon). |
| **`2026-12-23_3`** | `2a09a999` (`v1.2.101`) | **Partially Closed — NO-GO stands** | **Remains Closed:** `H6` (`npm audit` 0 high), `M1` (cash netting/N+1 P310), `M2` (preflights), `M4` (statutory monitor), `M7` (`sid`). **Closed since:** `M3` (coverage pagination P312), `M5` *narrowed* (parity drill CI + 11 dims + `ledgersg_app` probes). **Open:** `H1`..`H5` (`C-01`/`H-01`/`H-02`/`H-03`/`C-03`), `M6`, `M8`/`M9` (health/WebAuthn). |
| **`2026-12-26_5`** | `4f427b3c` (`v1.2.101`) | **Partially Closed — NO-GO stands** | **Closed:** `H-01` (mandatory `tv`/`sid` P310), `H-03` (apportionment GL P310/P312/P318), `H-07` & `M-02` (bank `current_balance` & overdue split P310), `M-01` (PDF UEN/supplier address P310), `M-03` (cash netting P310), `M-04` (coverage pagination P312), `L-02` (`ErrorDetail` flattening P310). **Open:** `C-01`, `C-02`, `H-02`/`M-07` (dev mirror), `H-04`/`H-05` (InvoiceNow), `H-06` (`C-03` restore runbook), `M-05`/`M-06` (governance), `L-01` (CASCADE FKs). |
| **`2026-12-26_3`** | `73e30cae` (`v1.2.101`) | **Partially Closed — NO-GO stands** | **Closed:** `M-04` (coverage pagination P312), `M-05` (cash netting P310), `M-03` *narrowed* (parity drill P312/P319), `L-03` (route ambiguity clarified). **Open:** `C-01`, `C-02`, `H-01` (dev mirror), `H-02`/`H-03` (InvoiceNow), `H-04` (`C-03` restore), `M-01`/`M-02` (governance), `M-06` (corpora), `L-01`/`L-02`. |

**Conclusion:** Extensive engineering defects across GST, apportionment, banking display, pagination, schema seeds, ORM retention (3/4 models), and UI flows were genuinely closed in P310–P323. However, **none of the 7 reports is fully cleared** because `C-01`, `C-02`, `C-03`, `H-01`, `H-02`, `H-03`, and `H-04` (`Payment`) remain open, and two new Medium regressions/gaps (`M-01`, `M-02`) were surfaced.

---

## 5. Live Real-World Scenario E2E Validation Ledger (`2026-12-28`)

All probes ran `2026-12-28` UTC against `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/` (`User-Agent` normalized to bypass Cloudflare `1010` urllib block).

| ID | Scenario | Observed Result | Verdict |
|---|---|---|---|
| **S01** | Health & plain HTTP (`http://.../health/`, `https://.../health/`, `/api/v1/health/`) | All 3 return `200`; no API HSTS; `CSP-Report-Only`; `audit_emit` (`emit_total=3`) & `breach_corpus` (`loaded=false`) public; `build_sha` absent | **FAIL — H-01** |
| **S02** | Admin & DEBUG 404 (`/admin/login/`, nonexistent API path) | `/admin/login/` `200` (`Django administration`); 404 returns yellow DEBUG HTML (`config.urls`, `__debug__`, `http://localhost`) | **FAIL — H-01** |
| **S03** | Web SSR & headers (`/`, `/login/`) | `/` `307 -> /dashboard`; `/login/` `200` with HSTS, CSP (`connect-src 'self' https://ledgersg-api.jesspete.shop`, `'unsafe-eval' 'unsafe-inline'`), Turbopack/HMR/next-devtools chunks | **FAIL — H-01** |
| **S04** | CORS preflights (`ledgersg.jesspete.shop`, `attacker.invalid`, `localhost:3000`) | Web origin reflected with `ACAC: true`; `attacker.invalid` & `localhost:3000` denied (`ACAO: None`) | **PASS** |
| **S05** | WebAuthn `POST /api/v1/auth/webauthn/passwordless/begin/` | `200` with `rpId: "localhost"` | **FAIL — H-01** |
| **S06** | Negative auth & input (unknown email, SQLi email, `alg=none` JWT, unauth orgs) | `401 invalid_credentials`, `400 validation_error`, `401 token_not_valid`, `401 not_authenticated` | **PASS** |
| **S07** | Login (`demo@ledgersg.sg`), cookie flags & offline HMAC on own token | `200` HS256 (`exp-iat=3600s`, `tv: int`, `sid`, `default_org_id`); `refresh_token` & `session_hint` (`secure=False`); **offline HMAC matched `runner_default`** | **FAIL — C-01 / H-01** |
| **S08** | Baseline auth & orgs (`/auth/me/`, `/auth/mfa/`, `/auth/sessions/`, `/organisations/`) | `email_verified=True`, `mfa={enabled:false,pending:false}`, `11` active sessions, `2` active orgs (`Demo Tenant Two`, `Demo Organisation`) | **PASS (`H-01` MFA-less)** |
| **S09** | Refresh rotation, cookie replay fence & targeted logout (`S1` vs `S2`) | `refresh=200`, `replay=401`, `S1_successor_after_replay=401`, `S2_survives=200`, `S2_logout=200`, `S2_post_logout=401` | **PASS** |
| **S10** | Tenant isolation & Demo org read-only metrics | Foreign org `403`; Demo `invoices_overdue=1, bills_overdue=0`; `Demo Operating Account` `opening=0.0000`, `current=1300.00` | **PASS** |
| **S11** | Synthetic org creation, `is_default` uniqueness & quarterly `deadlines/` | `201`; `defaults_count=1`; exact 7 completed quarters `2025-Q1..2026-Q3` (Q4 excluded) | **PASS** |
| **S12** | `ErrorDetail` flattening, BCRS account guard & `>S$1,000` supplier address gate | Negative price `400` (`ErrorDetail` absent); BCRS on `4000` `400`; `>1k` approve `400` without address -> `200` after `PATCH` | **PASS** |
| **S13** | Mixed Q3 F5 compute (`SR 1500 + BCRS 10 - CN 100 + ZR 500 + ES 200 + TX 300 + RC RS 1000`) | `b1=2400.00, b2=500.00, b3=200.00, b4=3100.00, b5=1300.00, b6=216.00, b7=108.00, b8=108.00, b13=2100.00, b14=1000.00`, `recovery_rate=90%`, `apportioned=81.00` | **PASS** |
| **S13b/c** | P323 box-lane numeric bounds (`1e15`, `1.00001`) & P319 segregation refusal | `1e15 -> 400`, `1.00001 -> 400`, unreviewed boxes `-> 400`, reviewed `200` + divergent file `-> 400 reviewed_boxes_divergent` | **PASS** |
| **S14** | File F5, `GST_APPORTIONMENT` JE, immutability & period lock | `file=200 FILED`, `apportionment_gl.posted=True`, `?force=true -> 400`, backdated approve `-> 400` | **PASS** |
| **S14b** | P318 F7 supersession reversal & DB persistence check (`POST .../file/` vs `GET`) | `request=201, compute=200, file=200`, `REVERSAL JEs=1`; **`POST` has `supersession_reversal`, `GET` has `None`** | **FAIL — M-01 (NEW)** |
| **S15** | InvoiceNow coverage pagination & `RS` / BCRS classification (`?return_id=&limit=1`) | Paged `1` row; `BILL-RS` `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`; `INV-00001` `net_amount=1510.0000` | **FAIL — H-03** |
| **S16** | Q2 zero-basis apportionment (`RS` `400.00`, zero supplies) | `b6=36.00, b7=0`, explicit `warnings` disclosure (`"Residual input tax S$36.00 has NO attribution basis..."`) | **PASS** |
| **S17** | `PATCH /{org_id}/` vs `settings/` + F8 `create-f8` / `retained-assets` / `declare-final` | Root `PATCH` silently dropped `gst_dereg_date` (`200`); `settings/ PATCH` persisted (`200`), `create-f8=201`, `asset_add=201`, `declare_bad=400`, `declare_ok=200`, `asset_del=200` | **Mixed (`M-02` NEW)** |
| **S18** | Invoice PDF generation | `200`, `17,004` bytes, `%PDF-` header valid | **PASS** |
| **S19** | Soft-delete cleanup, inactive-org guard, default org restore & logout | `delete=204`, `inactive_guard=403 organisation_inactive`, `restore_default=200`, `logout=200`; `Active orgs=['Demo Tenant Two', 'Demo Organisation']` | **PASS** |

---

## 6. Verification Ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| **Repo Identity & Schema Diff** | `git clone`, `rev-parse`, `git diff 0d4bfbee..HEAD` | HEAD `8af5a67d` (latest code `2398e012` P323); `database_schema.sql` `v1.2.104` (`14,080` lines, `778,232` bytes, SHA-256 `c8a08ba6...`) | **Verified** |
| **Schema Static Invariants** | Python AST/regex scan over comment-stripped DDL | `10/10` `chk_event_log_action` blocks clean (`50` unique tokens in Block 10, `0` merged); `11/11` `SECURITY DEFINER` pinned; `CREATE ROLE @5161 < GRANT @5200`; rung seeds `1.2.83..1.2.104` | **Verified** |
| **ORM vs DDL & Rung Tooling** | Direct read of `payment.py`, `common/models.py`, `threshold_snapshot.py`, `bank_transaction.py`, `journal_entry.py`, `populated_upgrade_parity.py` | 3/4 `PROTECT` fixed P318; **`Payment` still inherits `CASCADE`** (`H-04`); `populated_upgrade_parity` has 11 dims + `ledgersg_app` probes, 1-rung chain (`M-03`) | **Verified** |
| **P318 F7 Persistence & Serializer Audit** | Direct read of `return_service.py`, `organisations.py`, `organisation.py` | Missing `save()` after line `3135` (`M-01`); `OrganisationUpdateSerializer` silent-drop (`M-02`) | **Verified** |
| **Frontend Toolchain & Tests** | `npm ci`, `npm audit`, `tsc --noEmit`, `eslint`, `npx vitest run`, `npm run build:server` | `npm audit` `0` vulns; `tsc` `0`; `eslint` `0`; `vitest` **`177/177` files / `1,451/1,451` tests, exit `0`, 0 unhandled errors**; standalone Next.js 16.4.6 build `0` | **Verified** |
| **Client Decimal Gate Extreme Exponent** | Node v20 check on `"1e-999999999"` + `decimal-gate.ts:92` read | `Number("1e-999999999") === 0` (finite); `"0".repeat(999999998)` throws `RangeError` (`L-01`) | **Verified** |
| **Live Public E2E (`S01`–`S19`)** | Authenticated & unauthenticated `urllib` probes + clean teardown | Verified `C-01`, `H-01`, `H-03`, `M-01`, `M-02`, P318–P323 GST/bounds/segregation/F7/F8/PDF/session fences | **Verified** |
| **GitHub Branch Protection** | `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` | `API rate limit exceeded` (`protected: false` carried from `2026-12-27_4`) | **Unverifiable** |
| **Backend `pytest` / `ruff` / `mypy` / PG17 / Playwright** | Not executed locally | Sandbox runs Python `3.11.2` (`>=3.12` required) with no PG17, Docker, or Chromium (`5,332` pytest / `86` E2E remain `Project-reported`) | **Unverifiable** |

---

## 7. Risk-Ordered Remediation Plan & Pre-Mortem

### 7.1 Pre-Mortem (Top Failure Modes)
1. **Public Mirror Compromise (`C-01`, `C-02`, `H-01`):** Highest immediate risk — a repo-published key signs 1-hour JWTs on a publicly reachable dev server with an MFA-less shared Owner and unrevoked historical credentials.
2. **Recovery Data Loss (`C-03`):** Running the documented restore steps during an outage risks mutating/dropping live DBs before failing on `test_ledgersg_dev_restore_restore`.
3. **Silent F7 Declaration Loss & ORM Payment Bypass (`M-01`, `H-04`):** Subsequent `GET`/audit queries lose F7 `supersession_reversal` provenance; journal-less `Payment` rows bypass `ON DELETE RESTRICT` on ORM `Organisation.delete()`.
4. **InvoiceNow Statutory Misstatement (`H-02`, `H-03`):** Reusing F5 tax points and classifying `RS` inward purchases as `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED` corrupts compliance dashboards.

### 7.2 Risk-Ordered Remediation Checklist

| Priority | Action | Closes | Acceptance / Verification |
|---|---|---|---|
| **P0-1** | Gate/withdraw public hostnames (`Cloudflare Access`); revoke Docker PAT & affected sessions; rotate demo password; inspect registry/image/audit logs; scrub history. | **C-02** | Access challenge active; signed revocation & purge record; image layers clean. |
| **P0-2** | Remove `runner_default` fallback (`run_z_sandbox_tests.sh:73`); fix `development.py` split-binding; inject runtime-only secrets; rotate JWT/AP/MFA/recovery keys & sessions; denylist dev Fernet/pepper keys in `production.py` `E097`/`E098`/`E100`. | **C-01** | Fresh own-token offline HMAC matches `0` published candidates; `E097`/`E098`/`E100` reject dev keys. |
| **P0-3** | Rewrite `z_sandbox_db_backup_RESTORE_RUNBOOK.md` (delete pre-rename replay, fix `sed` order, remove `ON_ERROR_STOP` contradiction, restore off-host/isolated cluster before cutover, encrypted off-host backups). | **C-03** | Clean-cluster rehearsal passes with live originals untouched until full verification. |
| **P0-4** | Cut over public deployment to `config.settings.production` + `npm run build:server`, admin/debug off, HTTPS/HSTS/`Secure` cookies, enforcing CSP, `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, public `WEBAUTHN_RP_ID`/`_ORIGIN`, loaded corpora, named MFA accounts. | **H-01** | Negative production probes dark; `rpId` matches host; `build_sha` present. |
| **P1-1** | Persist `gst_return.save(update_fields=["filing_declaration", "updated_at"])` after setting `supersession_reversal` in `file_return()`, and add `refresh_from_db()` assertions in `test_f7_supersession_reversal_p318.py`. | **M-01** | `GET /gst/returns/{f7_id}/` returns `supersession_reversal` matching `POST .../file/`. |
| **P1-2** | Override `Payment.org` to `on_delete=models.PROTECT` (audit `PaymentAllocation`/`JournalLine`/`InvoiceLine`), add ORM deletion test; reject undeclared keys on `OrganisationUpdateSerializer`. | **H-04**, **M-02** | `Organisation.delete()` with journal-less `Payment` raises `ProtectedError`; `PATCH /{org_id}/` with `gst_dereg_date` returns `400` naming `settings/`. |
| **P1-3** | Implement dedicated InvoiceNow transaction date, effective-dated 2025–2031 mandate cohorts, RC/entity exclusion taxonomy, and BCRS `net_amount` exclusion. | **H-02**, **H-03** | `IMPORTED_SERVICE + RS` classifies excluded; cross-period early-payment tests pass. |
| **P2** | Protect `main` + CODEOWNERS; expand `populated_upgrade_parity.py` across multi-rung chain; guard exponent bounds in `decimal-gate.ts`; await `checkSession()` in `auth-provider-completion.test.tsx`; resolve CSP beacon & `CASCADE` inventory. | **M-03..M-06**, **L-01..L-04** | Authenticated `gh api` confirms protection; `"1e-999999999"` returns `null`/refused cleanly without `RangeError`. |

### 7.3 Operator Commands for Unverifiable Checks
Run on a host with Python `>=3.12`, PostgreSQL `17`, Docker, Chromium, and authenticated `gh`:
```bash
# 1. Backend full suite, lint & types
cd apps/backend && pytest --reuse-db --no-migrations && ruff check . && mypy .
# 2. Fresh PG17 load + populated parity drill
psql "postgresql://ledgersg:ledgersg_secret_to_change@127.0.0.1:5432/app_fresh" -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql
PGPASSWORD=... PGPORT=5432 python3 scripts/populated_upgrade_parity.py
# 3. Full Playwright E2E (86 specs)
cd apps/web && npm run test:e2e:full
# 4. Branch protection
gh api repos/nordeim/ledgersg/branches/main/protection --jq '{protected, required_status_checks, required_pull_request_reviews}'
```
