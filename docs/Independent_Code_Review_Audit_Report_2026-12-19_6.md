# LedgerSG — Independent Code Review & Audit: Schema / MFA / GST / InvoiceNow, Prior-Round Reconciliation, and Live Real-World E2E

| Field | Value |
|---|---|
| Report ID | LSG22 / 2026-12-19_6 |
| Mode | **Mode C — audit/review with executed validation** (findings only; no LedgerSG source, schema or test was modified) |
| Repository | `https://github.com/nordeim/ledgersg` `main` @ `b4150b6f` (cloned fresh). Application and schema code are identical to `858999d5`; commits after P255 (`65eaa15a`) touch only docs, docker docs and session logs |
| Live API build | `build_sha = 18d84a70` (P254) on `/health/` and `/api/v1/health/`. HEAD is newer (P255 + the owner's `7a1223e2` hot-fix) |
| Schema under audit | `apps/backend/database_schema.sql` **v1.2.87**, 12,640 lines, census 48 objects / 157 policies |
| Live targets | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) · `demo@ledgersg.sg` |
| Skills applied | `code-review-and-audit` (tiered pipeline + native-CLI fallback protocol), `code-review-checklist` / `code-quality-standards` (review dimensions), `cloudflare-tunnel` + `docker/*` docs (topology), `evidence-driven-testing` / `e2e-testing-lessons` (scenario design, evidence labelling) |
| Release verdict | **NO-GO** for real credentials, customer data, statutory books, production filing, or IRAS-mandated InvoiceNow use on the public mirror. **Conditional GO** as a synthetic demo once the dev-posture items in §6.1 are contained |
| Schema verdict | **No regression found at HEAD (v1.2.87).** A fresh load is clean and every structural invariant I probed holds. Three DB-boundary gaps are reported in §3.4 (none is a regression) |

> Engineering review — not legal advice, IRAS certification, an accredited InvoiceNow assessment or a penetration test.
> **Confidence labels.** **Verified** = I executed it and observed the result (SQL on a fresh load, HTTP on the live service, a Python repro, or a source line I read). **Reasoned** = inferred from source, not executed. **Assumed** = stated premise. **Not re-verified** = reported by an earlier round and not independently re-checked by me.

---

## 0. Executive summary

### 0.1 Result in one page

* **The core ledger holds up.** A fresh PostgreSQL load of v1.2.87 succeeds under `ON_ERROR_STOP`. No tenant table lacks RLS. Policies total 157, matching the project census. All 10 `SECURITY DEFINER` functions pin `search_path`. The journal immutability, balance and seal triggers are present. The `chk_event_log_action` vocabulary has no concatenated words (the old "missing comma" bug class), and every literal audit action emitted by application code is allowed. **Verified.**
* **Live GST arithmetic is correct.** F5 Boxes 1–8, 13 and the whole-dollar `filing_amounts` were hand-checked on the seeded demo org and on a fresh scenario org (invoice → credit note → F5). They agree with the GL: Output Tax account net 72.00 equals Box 6/8. **Verified.**
* **MFA is sound end to end on the live service.** I ran a full lifecycle on a real account and restored it (§5). Re-authentication, TOTP replay refusal, recovery-code single-use, post-enrolment session revocation and non-ASCII input handling all behave as designed. **Verified.**
* **The newest shipped features are the weak spot.** The P245 settlement-cash `link-cash` endpoint returns HTTP 500 on every well-formed call. The P249 InvoiceNow coverage ledger is never populated by any production code path. Tenants cannot configure the Access Point credentials through the API. All three were reproduced live. **Verified.**
* **Prior audit rounds.** Of 25 deduplicated root causes across the seven requested reports, **9 are CLOSED**, **9 are PARTIAL**, **6 are OPEN** and 1 was not re-verified (§9). The OPEN set is dominated by the owner-acknowledged dev-posture family. Some "closed" items have a residual in the feature that was meant to close them (for example P251 and P245).

### 0.2 Findings by severity (new + carried, this round's own verification)

| Severity | Count | IDs |
|---|---:|---|
| Critical (live posture, owner-acknowledged) | 1 | LSG22-C01 |
| High | 4 | LSG22-H01 … H04 |
| Medium | 8 | LSG22-M01 … M08 |
| Low | 5 | LSG22-L01 … L05 |
| Informational | 4 | LSG22-I01 … I04 |

The owner's standing instruction is that the dev/demo-posture family is *ignored* in remediation. I still report it, with its evidence, because the live URL is public and the evidence is current. It is segregated in §6.1 and does not weigh on the code-quality verdict.

### 0.3 Immediate actions (ordered)

1. Fix `GSTAllocationLinkCashView` (H01): drop the `uuid.UUID(...)` re-casts, pass `return_id`, and add an HTTP-level test.
2. Wire `build_coverage_ledger` into compute/read/file, correct the IRAS deadline rule, and expose AP credentials through the settings serializer (H02, H03, M05).
3. Add the repo-published runner fallback key (and a published-literal denylist) to the production `SECRET_KEY` gate (H04).
4. Net credit notes and `OVERDUE` in the dashboard MTD and threshold queries (M01).
5. Contain the public mirror: Cloudflare Access, production settings, rotated key, per-reviewer accounts (C01 and §6.1).

---

## 1. Verification and honesty ledger

### 1.1 What I did

| # | Action | Evidence | Confidence |
|---|---|---|---|
| 1 | `git clone https://github.com/nordeim/ledgersg.git`, pinned HEAD | HEAD `b4150b6f`; `git diff 18d84a70..HEAD` source delta = 7 backend files (P255 typing/`is_configured`/`cast` changes + 1 test) | Verified |
| 2 | Read governance and architecture docs | `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`: read headers and targeted sections via grep and range reads. These files total about 1.9 MB, so a full line-by-line read was not performed | Verified (scope stated) |
| 3 | Read the docker topology docs | `docker/README.md`, `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`, `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`: targeted reads (see §6) | Verified (scope stated) |
| 4 | Fresh schema load | `database_schema.sql` into a new DB on **PostgreSQL 15.19** with `-v ON_ERROR_STOP=1`. **Only change: a scratch copy with the version guard literal `160000 → 150000`** (the sandbox has no PG16+). Exit 0. The unmodified file correctly refuses PG15 (guard exit 3) | Verified (see limitation L-1) |
| 5 | Structural schema probes | Catalog queries (§3.1) | Verified |
| 6 | RLS behavioural proof for `core.session_revoke` | Executed as `ledgersg_app` with and without `app.current_user_id` (§3.3) | Verified |
| 7 | Source verification of the 7 requested reports' code-level claims | Direct reads and greps (§7) | Verified / Reasoned per row |
| 8 | Live E2E, 12 scripted scenario groups (§4–§5) | Raw outputs quoted in each finding | Verified |
| 9 | IRAS primary-source check for the InvoiceNow deadline rule | `iras.gov.sg/.../gst-invoicenow-requirement` (see M05) | Verified (web) |
| 10 | Skill pipeline | `audit_runner.py --mode security-only` ran but **its Phase 2 was skipped** (`security_scan.py not found`). Its "PASSED" is therefore *not* evidence. Per the skill's fallback protocol I substituted native greps (§8) | Verified |

### 1.2 What I did not do (stated, not hidden)

* **L-1.** No PostgreSQL 16/17 load. The 15.19 load is a strong but not identical proxy. The version guard itself is a verified fail-closed control (the stock file refuses 15).
* **L-2.** The backend test suite was not run. The project requires Python ≥ 3.12 (Django 6) and the sandbox has 3.11 and PG 15. The project's own figures (pytest 4434, vitest 1343, e2e 86) are **project-reported, Not re-verified**.
* **L-3.** No browser-driven UI E2E. The web tier was probed over HTTP only (pages, headers, CSP, redirects). No UI workflow, accessibility or visual claim is made.
* **L-4.** No Cloudflare-side or host-side inspection. I cannot confirm a Cloudflare Access policy exists; none was observed on the hostnames.
* **L-5.** Live behaviour is pinned to build `18d84a70`. See L01 on the build-provenance ambiguity.
* **L-6.** Not independently re-verified: `CASH_RECONCILED` declared-amount semantics, the PDPA retention and breach wiring, and the frontend test claims. They are carried from earlier rounds and labelled so.

### 1.3 Side effects on the public demo (disclosed)

I stayed within reversible, clearly labelled actions:

* Logins and logouts as `demo@ledgersg.sg`, plus refresh-rotation experiments (own sessions only).
* **One MFA enrol → confirm → verify → deactivate cycle on the shared demo account.** This revoked all existing demo sessions (by design) and minted then discarded 8 recovery codes. A final login confirmed the account is single-factor again.
* One `register` call against the existing demo email, to test enumeration parity. A verification email may have been sent to that address.
* **A new org `ZZ-AUDIT-R20-1797638098`** under the demo user. It holds one contact (name deliberately `AUDIT Customer <script>alert(1)</script>`), invoice `INV-00001` (approved), one approved credit note, 12 auto-created quarterly return periods, and Peppol settings `enabled=true`. It can be deleted or ignored. Earlier rounds left 12 similar `ZZ-AUDIT-*` orgs on the same account (see §6.1).
* Three malformed-input POSTs that crashed with 500. Nothing was persisted.

---

## 2. Architecture and trust boundaries as understood

* **Stack.** A Django 6 / DRF backend with a SQL-first schema (`database_schema.sql`, not Django migrations) and PostgreSQL 16+. Tenancy is shared-schema with `org_id` and RLS keyed on `app.current_org_id` / `app.current_user_id`. A Next.js web app, Celery and Redis complete it. All money is `NUMERIC(19,4)`.
* **Role model.** `ledgersg_app` is the least-privileged serving role. `ledgersg_owner` / `ledgersg` own the objects; the test suite connects as `ledgersg` (this matters, see M07).
* **Live topology (from `docker/*`).** The "z-mirror" Compose stack (db, redis, api, web) runs under **development settings** and is exposed by `cloudflared` as web→:3000 and api→:8000. Seven runtime knobs (CORS origin, WebAuthn RP-ID and origin, trusted proxies, health-detail token, build SHA, session-hint domain) are applied at `up` time. The docs themselves say the dev profile is wrong for public exposure and recommend gating with Cloudflare Access.
* **Boundaries I tested:**
  1. The edge: CF → web and CF → api, including plain HTTP, headers and CORS.
  2. Authn/z: JWT (HS256), refresh rotation, the session lineage fence, MFA.
  3. The tenant boundary: org-scoped URLs plus RLS.
  4. The statutory boundary: GST F5 computation, filing gates, InvoiceNow coverage.

---

## 3. Schema audit — `database_schema.sql` v1.2.87 (the most critical component)

### 3.1 Fresh-load structural invariants (all Verified)

| Check | Result |
|---|---|
| Load under `ON_ERROR_STOP` (PG15, guard literal lowered in a scratch copy) | exit 0; `core.schema_rung_history` shows `1.2.85 / 1.2.86 / 1.2.87 FRESH-BOOT` rows |
| Stock file on PG15 | refuses with `LedgerSG requires PostgreSQL 16 or higher` (fail-closed guard works) |
| Domain tables | 47 tables across 7 schemas (+ 1 view = the project's census of 48). The 13 `public` tables are framework tables |
| Policies | **157** (= documented census) |
| RLS enabled / forced | 43 / 42. The sole enabled-but-not-forced table is `core.schema_rung_history` (global, read-only by design; see I02) |
| Tables with an `org_id`/`organisation_id` column and **no** RLS | **none** |
| Tables without RLS | `coa.account_type`, `coa.account_sub_type`, `core.currency` (global reference) and `core.app_user` (global identity; see I03) |
| RLS-enabled tables with zero policies | none |
| `SECURITY DEFINER` functions | 10; **all pin `search_path`** |
| Permissive-looking policies | only the intended ones: `organisation` INSERT `WITH CHECK true`, `event_log` UPDATE/DELETE `false`, rung-history SELECT `true` |
| `audit.event_log` app-role grants | `INSERT, SELECT` only |
| Journal protections | triggers present: `immutable` (entry/line), `no_delete`, `balance_check`, `min_lines`, `insert_seal`, `period_window`, `txid_force`, `gst_period_lock` |
| `chk_event_log_action` | 46 literals, no duplicates, none over 27 characters, **no concatenation artefacts**. All 27 literal `action=` values emitted from non-test application code are permitted |
| Header drift | header now reads "21-box model" (previously flagged stale 15-box wording is fixed) |

### 3.2 Recent commit review (`git log -- apps/backend/database_schema.sql`)

The recent rungs P243 (v1.2.82), P244 (v1.2.83, rung ledger), P245 (v1.2.84, cash-link columns), P249 (v1.2.85, coverage ledger), P251 (v1.2.86, `session_revoke`) and P253 (v1.2.87, `skipped_window_start`) are additive. The census movement 45/150 → 48/157 matches the catalogue exactly. I found no removed constraint, trigger or policy in the rungs I inspected. **No schema regression found.** Confidence: **Verified** for the fresh-load invariants above. **Reasoned** for the per-rung diffs, which I inspected selectively rather than line by line.

### 3.3 `core.session_revoke` and RLS (behavioural proof)

Run as `ledgersg_app` inside one transaction:

```
insert as user U with app.current_user_id = U      -> INSERT 0 1
SELECT with app.current_user_id = U                 -> 1 row visible
SELECT with app.current_user_id = ''  (refresh path)-> 0 rows visible
```

This is a property of the policy `user_id = core.current_user_id()`, and `POST /auth/refresh/` is unauthenticated, so no user GUC is set. The consequence is in M03 below (**Verified** at DB level, source level and live).

### 3.4 DB-boundary gaps (not regressions)

* **Settlement cash links are not tenant-safe at the DB** (Verified at source, lines 9980–9988). `linked_payment_id`, `linked_bank_transaction_id` and `linked_journal_entry_id` are single-column FKs, with no `(org_id, id)` composite. Only the application checks the org (M04).
* **Correction invariants are service-only.** The INSERT branch of `gst.enforce_allocation_append_only` checks target status `POSTED` and the same `return_id`, but **not** allocation type or amount (Verified at source).
* **The cash-evidence carve-out lets an already-linked row be re-pointed.** An UPDATE passes the trigger when only `linked_*`, `linked_at`, `linked_by` and `updated_at` differ. Nothing stops replacing one non-null link with another (Reasoned; the audit trigger records it, but the evidence is not append-only as the table name implies).
* **Least privilege.** `ledgersg_app` holds `UPDATE`/`DELETE` on `journal.line` and `UPDATE` on `journal.entry`, and relies on triggers to refuse them. It also holds `DELETE` on `gst.invoicenow_coverage_document`. This is defence-in-depth hygiene (I04).

---

## 4. Live real-world E2E — scenario log

All scripted, all against the public URLs, timestamps 2026-12-18 23:48–00:05 UTC.

| ID | Scenario | Observation | Result |
|---|---|---|---|
| E01 | Transport and edge | `http://…/health/` → **200, no redirect**. `/health/` and `/api/v1/health/` both return `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"18d84a70"}`. Web `/` → 307 `/dashboard` | See §6.1 |
| E01c | Unknown path | **Django DEBUG "Page not found" HTML** with URLconf disclosure; `/admin/login/` → 200 | dev-posture |
| E01f | Probes (`/api/docs`, `/swagger`, `/metrics`, `/.env`, `openapi`) | all 404 | pass |
| E01h | Web headers | HSTS, `X-Frame-Options: DENY`, `nosniff`, Permissions-Policy present. **CSP allows `'unsafe-eval' 'unsafe-inline'`**; page carries `turbopack`/HMR markers; `X-Powered-By: Next.js` | dev-posture |
| E02 | CORS preflight | attacker origin and `null` → no `Access-Control-Allow-Origin`. The web origin is reflected with credentials. **Exact-origin binding works** (the P200 fix holds) | pass |
| E03 | Login | wrong password and unknown user both `401 invalid_credentials`, identical body. Cookies: `refresh_token` is `HttpOnly; SameSite=Lax; Path=/api/v1/auth/` but **no `Secure`**. `session_hint` is `Domain=jesspete.shop` | partial (Secure, dev-posture) |
| E04 | Token inspection | HS256, 3600 s TTL, claims `user_id, sid, tv, default_org_*`. **HMAC-SHA256 of my own token verifies against the repository-published runner key** | **C01** |
| E05 | `/auth/me`, `/auth/mfa/` | 200; MFA `enabled:false` (before my cycle) | observed |
| E06 | Org list | the demo user is a member of **13 orgs**, 12 of them `ZZ-AUDIT-*` from earlier audit rounds; the default org is `ZZ-AUDIT-P255-33176-REV` | §6.1 |
| E10–E15 | Reads on the demo org: org detail, dashboard, F5 returns, deadlines, turnover status, COA, P&L | 200; arithmetic checked in §4.1 | pass (+ M01) |
| E20–E22 | Isolation and auth negatives: random org UUID, no token, `alg=none` | `403 unauthorized_org_access`; `401`; `401 token_not_valid` | pass |
| E30 | `POST …/allocations/{uuid}/link-cash/` with valid-shaped ids | **500 `internal_error`**. A non-UUID `payment_id` gets a proper 400, so validation runs before the crash | **H01** |
| E31 | `POST …/peppol/invoice-now-coverage/` with `document_date:"not-a-date"`. `GET ?return_id=not-a-uuid` | both **500** | **M02** |
| P01 | `PATCH …/peppol/settings/` with `access_point_api_key/url/legal_entity_id` | `200`; `updated_fields` lists only `enabled, participant_id, access_point_provider`. `is_configured` stays **false** | **H03** |
| S01–S12 | Invoice → credit note → F5 scenario (§4.1) | see below | pass + M01 + H02 |
| Q01–Q05 | SQLi-shaped search, `limit=100000&offset=-5`, oversized login body, 12 consecutive bad logins | `200` empty; `400` typed; `400` typed; **12 × 401, no throttle observed** (budget raised under dev settings, so production throttling is **Unverifiable** here) | pass / L03 |

### 4.1 GST scenario with hand-checked arithmetic (fresh org, GST-registered)

| Step | Input | Observed | Expected | OK |
|---|---|---|---|---|
| Draft invoice | 1 × 1,000.00 SR + 2 × 250.55 ZR, no `due_date` | excl 1,501.10 · GST 90.00 · incl 1,591.10 · `due_date` defaulted to 2027-01-09 (30 days) | 1,501.10 / 90.00 / 1,591.10 | ✔ |
| Tax code selection | tax-code list returns SR rows at 9%, 8% and 7% | the 7% row was rejected: "not effective on the document date" | rate band by date | ✔ (rate-band logic works) |
| Approve (> S$1,000) | customer had no address | refused: "A full tax invoice … requires the customer's address" | IRAS simplified-invoice limit | ✔ (statutory gate) |
| Approve again | — | `400` "Only DRAFT documents can be approved" | refusal | ✔ |
| Credit note before original approved | — | refused | refusal | ✔ |
| Credit note 200.00 SR | after approval | total 218.00 | 200 + 18 | ✔ |
| F5 (quarterly org; period 2026-10-01 → 12-31) | — | **Box1 800.00 · Box2 501.10 · Box4 1,301.10 · Box6 72.00 · Box8 72.00 · Box13 1,301.10** | 1,000 − 200 = 800 · 501.10 · 1,301.10 · 9% × 800 = 72.00 | ✔ |
| GL cross-check | trial balance | AR 1,591.10 Dr / 218.00 Cr = **1,373.10**; GST Output Tax 90.00 Cr / 18.00 Dr = **72.00** | = Box 8 | ✔ |
| Seeded demo org | Jan-26: Box1 1,300 → 117.00. Dec-26: Box1 100.14 → 9.01; Box2 200.00; `filing_amounts` Boxes 1–5 are whole dollars | 9% × 100.14 = 9.0126 → 9.01 | | ✔ |
| Dashboard on the scenario org | `revenue_ytd` | 1,301.10 ✔. **`revenue_mtd` and `current_turnover` = 1,501.10** (credit note not netted) | 1,301.10 | ✘ → **M01** |
| Coverage ledger after real approved docs | `GET …/invoice-now-coverage/?return_id=…` | **`rows: []`, all totals 0** | 2 rows (invoice, credit note) | ✘ → **H02** |

Additional observations. A GST filing frequency conflict is enforced (an org whose frequency is QUARTERLY refuses a MONTHLY series). `register` for an existing email returns the same 201 message as a new address, so there is no enumeration. A stored `<script>` contact name is returned as inert JSON text; escaping on render is the web tier's responsibility and was not browser-tested (L-3).

---

## 5. MFA assessment

### 5.1 Live lifecycle on the real service (shared demo account, restored afterwards)

| Step | Result |
|---|---|
| Enrol with wrong password | `400 invalid_credentials` ("re-auth is required") |
| Enrol with correct password | 200; 32-char Base32 secret + provisioning URI |
| Confirm with wrong code | `400 invalid_totp` |
| Confirm with correct code (+ password) | 200; **8 recovery codes, each 32 hex characters (128-bit)** |
| Session impact | an access token issued before confirmation → `401 access_revoked` (the `tv` epoch fired) |
| Login without code | `401 mfa_required` |
| Login with valid code | 200 |
| **Replay of the same code** | `401 invalid_totp` (anti-replay holds) |
| Non-numeric (`12345a`) and **non-ASCII** (six `é` characters) codes | `401 invalid_totp`, **no 500** (the earlier non-ASCII crash class is closed) |
| Recovery code, first use then reuse | first 200; reuse `401 invalid_totp` (single-use holds) |
| Step-up `scope=filing` | 200 with `step_up_expires_at`. An unregistered scope is rejected with `invalid_step_up_scope` (fail-closed) |
| Deactivate | requires an `mfa_deactivate` step-up window; then 200. Final login on the demo account: single-factor again |

### 5.2 Source review of the recent P253/P254 changes

The one-shot `skipped_window_start` exception (`mfa_service.py:289-335`, `423-495`) is narrow and race-safe: the stamp is cleared by a conditional UPDATE, so a skipped window's code verifies once. The pin never regresses, and `compare_digest` runs on encoded bytes. P255's changes to this file are a type annotation only. **Reasoned**; consecutive +1 skew logins were not exercised live.

### 5.3 MFA residuals

* **Not tested live (deliberately):** device lockout ladder, WebAuthn ceremony, the +1 skew path. Lockout would have locked a shared account.
* The shared Owner (§6.1) is factorless, so `filing_actor_is_factorless_privileged` matters in practice. The strict production profile blocks this. The dev profile does not (carried; Reasoned).
* The MFA envelope key in the dev profile is a committed constant (`development.py:30-37`), which is part of the dev-posture family.

---

## 6. Deployment topology and the live posture

### 6.1 Dev-posture family (owner: "ignored" — reported for completeness, **Verified live**)

* **LSG22-C01 — Critical (posture).** The live JWTs verify against the key published in the public repository (`docker/run_z_sandbox_tests.sh` fallback). I verified my **own** token offline. I forged nothing. Anyone who reads the repo can mint HS256 tokens (`user_id`, `sid`, `tv`) for any user or tenant. **Fix:** gate both hostnames with Cloudflare Access, inject high-entropy key material, rotate (all sessions die), and do not rely on the Compose fallback default.
* Django `DEBUG` 404 pages with URLconf disclosure, `/admin/` reachable, plain-HTTP API answering 200, dev web chunks, CSP with `unsafe-eval`, and a refresh cookie without `Secure`. **Fix:** serve `config.settings.production`, `next start` (standalone), an HTTPS redirect, and enforcing CSP.
* The shared deterministic Owner (`demo@ledgersg.sg` / `demo1234pass`, printed in public docs) has no MFA and is a member of 13 orgs. Twelve are residue from earlier audit rounds, so reviewers' data are cross-visible to anyone with the credentials. **Fix:** disposable per-reviewer identities and orgs, mandatory MFA, automated cleanup.
* Credit where due: CORS is exact-origin, public health is minimal, the web tier now sends HSTS, and the `build_sha` provenance field works.

---

## 7. Findings register (this round, own verification)

### High

#### LSG22-H01 — `link-cash` endpoint returns 500 on every well-formed request
* **Location:** `apps/backend/apps/gst/views.py` `GSTAllocationLinkCashView.post` (≈ lines 590–611); `apps/gst/urls.py` (`<uuid:org_id>/<uuid:return_id>/<uuid:allocation_id>`).
* **Evidence:** the URL converters pass `uuid.UUID` objects, and the view calls `uuid_mod.UUID(org_id)` and `uuid_mod.UUID(allocation_id)`. **Python repro:** `uuid.UUID(uuid.uuid4())` → `AttributeError: 'UUID' object has no attribute 'replace'`. **Live:** valid-shaped call → `500 internal_error`. `return_id` is accepted but never passed to `link_cash_evidence`. `grep -rl link-cash tests` returns nothing, so no HTTP-level test exists. The service is tested directly, which is why the suite stayed green.
* **Impact:** the P245 cash-linkage feature and the P246 "Link Cash" UI action are non-functional. `CASH_RECONCILED` can never be reached through the product.
* **Fix:** remove the re-casts (or `UUID(str(x))`), pass `return_id` and assert that the allocation belongs to it, and add `APIClient` tests for the happy path, wrong-return, cross-org and invalid-UUID cases.
* **Confidence:** Verified (source, repro, live). **Status:** OPEN. First reported by `2026-12-19_1`.

#### LSG22-H02 — InvoiceNow coverage ledger is never populated by production code
* **Location:** `apps/peppol/services/coverage_service.py:99-161`; `apps/peppol/views.py` `InvoiceNowCoverageView`.
* **Evidence:** `grep -rn build_coverage_ledger` outside `tests/` returns only the definition and a docstring. **Live:** after approving an invoice and a credit note in the period and computing F5, the coverage `rows` list was empty. Further defects in the same function: `_earlier_of(doc.due_date, …)` raises `TypeError` for a `NULL` `due_date`; `_supply_type` maps any zero-GST document (exempt, out-of-scope, reverse-charge) to `ZERO_RATED`; and `update_or_create(defaults={"evidence_ref": None…})` would wipe manually declared evidence on rebuild.
* **Impact:** the P249/P250 "coverage ledger" and the "never-submitted gap" callout show nothing in real use. A user would read an empty "all clear".
* **Fix:** call the materialiser idempotently on compute/read/file and on document approval or transmission; classify from line-level tax codes; preserve manual evidence on rebuild.
* **Confidence:** Verified. **Status:** OPEN (the schema, service, API and UI exist, but nothing feeds them).

#### LSG22-H03 — Tenants cannot configure the Access Point (credentials are silently dropped)
* **Location:** `apps/peppol/serializers.py` `PeppolSettingsSerializer` (fields: `enabled`, `participant_id`, `auto_transmit`, `access_point_provider`, `retry_attempts`).
* **Evidence:** the model carries `access_point_api_url`, `access_point_api_key` and `access_point_legal_entity_id`, and `is_configured` requires a numeric legal-entity id (`models.py:270`), but the serializer exposes none of them. **Live:** `PATCH` returned 200 and `is_configured:false` afterwards.
* **Impact:** the P243 Storecove completeness check cannot be satisfied through the API, so outbound InvoiceNow transmission is unusable for tenants.
* **Fix:** add write-only `access_point_api_key` (encrypted at rest through the existing envelope), `access_point_api_url` and `access_point_legal_entity_id`, and return an explicit `ignored_fields` list instead of a silent 200.
* **Confidence:** Verified. **Status:** OPEN.

#### LSG22-H04 — The production `SECRET_KEY` gate does not reject the repository-published runner key
* **Location:** `apps/backend/config/settings/production.py:43-57`.
* **Evidence:** the gate rejects a two-item denylist, any key shorter than 50 characters, and a `django-insecure` prefix. The published fallback (`ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef…`, 70 characters, no such prefix) passes all three checks. `grep` finds no reference to it under `config/`, `common/` or `apps/`.
* **Impact:** an operator who copies the runner's documented defaults into a production environment boots a "production" profile with a public signing key. This is the code-side half of C01.
* **Fix:** add a published-literal denylist (and an entropy check) and apply it in every profile that is reachable from a public hostname, not only production.
* **Confidence:** Verified (source). **Status:** OPEN. This is a new framing of the carried C01 and was also noted by `2026-12-19_2`.

### Medium

#### LSG22-M01 — Dashboard MTD revenue and GST-threshold turnover diverge from YTD and the books
* **Location:** `apps/reporting/services/dashboard_service.py:229-242` (`query_revenue_mtd`), `420-448` (`query_gst_threshold_status`).
* **Evidence:** P243 fixed `query_revenue_ytd` (adds `OVERDUE`, nets `SALES_CREDIT_NOTE`) but not the two siblings. **Live, seeded demo org:** `revenue_ytd` 1,600.14 against `current_turnover` 1,800.14 (a 200.00 credit note). The dedicated `/gst/turnover-status/` shows `rolling_12m_taxable` 1,600.14, so two surfaces on one dashboard disagree. **Live, fresh org:** YTD 1,301.10 against MTD and turnover 1,501.10.
* **Impact:** the S$1M registration-threshold early warning overstates turnover when credit notes exist, and understates it for invoices that become `OVERDUE`.
* **Fix:** share one query helper across the three methods, and add a regression test that creates a credit note and an overdue invoice.
* **Confidence:** Verified (live × 2, source). **Status:** OPEN (partial fix).

#### LSG22-M02 — Coverage endpoint crashes (500) on malformed input and uses a different error envelope
* **Location:** `coverage_service.declare_document` (`date.fromisoformat`, `Decimal(str(...))`, `datetime.fromisoformat`), `peppol/views.py:344-416`.
* **Evidence:** live `document_date:"not-a-date"` → 500; `?return_id=not-a-uuid` → 500. Unknown `channel` and `supply_type` values would reach the DB CHECK as `IntegrityError` (Reasoned). The `CoverageError` envelope is `{detail, code}` rather than the platform's `{error:{code,message}}`. Declarations are blocked only for `FILED`, not `AMENDED` or `EXPIRED`, and there is no period-membership check on `document_date`.
* **Fix:** a strict DRF serializer (unknown-field rejection, enums, dates, decimals, period membership) and typed error mapping.
* **Confidence:** Verified (live, source). **Status:** OPEN.

#### LSG22-M03 — Refresh-path lineage fence is blind under `ledgersg_app` (P251 residual)
* **Location:** `apps/core/services/auth_service.py:530-543`; schema `core.session_revoke` policies (`user_id = core.current_user_id()`).
* **Evidence:** `/auth/refresh/` is unauthenticated, so no user GUC is set and the policy hides every revocation row (DB proof in §3.3). **Live sequence:** login (R1) → refresh (R2) → logout presenting R1 → refresh with **R2 returns 200**; the expected result was `401 refresh_revoked`. Refreshing with R1 returns the generic blacklist text instead of `refresh_revoked`.
* **Severity reasoning (I rate this lower than the earlier report, which rated it High).** The token pair minted from R2 is **useless at the resource layer**. The access token from the resurrected pair got `401 access_revoked` on `/auth/me`, because the authenticated path does set the user GUC. The blast radius is therefore contained to "a dead lineage can keep rotating a worthless refresh token for up to 30 days". It is still a broken control, and any resource that did not enforce the epoch would turn it into a bypass.
* **Fix:** inside `refresh_access_token`, set `app.current_user_id` transaction-locally from the verified token's `user_id` before the lookup (the pattern `mfa_service.set_login_user_context` already uses), or read through a `SECURITY DEFINER` helper. Add a `ledgersg_app`-role HTTP regression test.
* **Confidence:** Verified (DB, source, live). **Status:** OPEN.

#### LSG22-M04 — Settlement cash links and corrections lack DB-level tenant and invariant backstops
* See §3.4 (single-column FKs; the trigger does not check type or amount; `linked_*` can be re-pointed). The application guards are the only barrier. Confidence: Verified (schema source), not exercised dynamically. **Status:** OPEN. The earlier-rounds' request, "composite FKs or a validation trigger", is not yet in place.

#### LSG22-M05 — InvoiceNow deadline uses the document's due date, not the IRAS rule
* **Evidence:** `_earlier_of(doc.due_date, gst_return.filing_due_date)` (coverage_service.py). **IRAS primary source** (`iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`): submit "by the earlier of the date on which the relevant GST return is filed, or the filing due date of the relevant GST return", where the relevant return is the period of the transaction. A customer's payment term is not part of the rule. The *actual filing date* arm is not modelled at all.
* **Impact:** rows can be flagged overdue before IRAS's deadline, and early filing does not tighten the deadline. The same function treats exempt supplies and zero-rated purchases, which are in IRAS scope, with a simplified supply type.
* **Confidence:** Verified (source against primary source). **Status:** OPEN.

#### LSG22-M06 — Idempotency race fallback returns a row without comparing the request fingerprint
* **Location:** `return_service.py:4541-4545` (`raced = …first(); if raced is not None: return raced`). The normal path compares `_allocation_request_hash` (lines ≈ 4300–4315).
* **Impact:** a concurrent request that reuses an idempotency key with a *different* payload can receive the earlier row as if it matched.
* **Confidence:** Verified (source); a two-connection test would confirm the race. **Status:** OPEN (the P243 closure is incomplete).

#### LSG22-M07 — Test-role blind spot (process finding)
The backend suite connects as the object-owning role (`DB_USER=ledgersg`, per `docker/z_sandbox_last_refresh_summary.md`), which is not subject to `FORCE ROW LEVEL SECURITY` the way `ledgersg_app` is. M03 (RLS-hidden fence) and H01 (view never exercised over HTTP) are both bug classes this setup cannot see. **Fix:** run a defined subset (auth, refresh, logout, GST views) over HTTP as `ledgersg_app`. The project already has `rls_smoke 17/17`; extend it to the auth lifecycle. **Confidence:** Reasoned (setup read from docs, plus two concrete misses).

#### LSG22-M08 — Account-unlock audit is fail-open despite the `critical=True` flag
* **Location:** `auth_service.py:1090-1119` (`_emit_account_audit`), `unlock_member_account`.
* **Evidence:** the function accepts `critical: bool = False` and never uses it. The `try/except Exception` always swallows emit failures, and the docstring says emission failures are never raised. A caller passing `critical=True` gets a silent no-op parameter.
* **Impact:** an admin unlock can succeed without its `ACCOUNT_UNLOCKED` audit row.
* **Fix:** propagate `critical` to the emitter and re-raise when it is set (as `_emit_mfa_audit` does), and test by patching `AuditEventLog.emit`, not the wrapper.
* **Confidence:** Verified (source). **Status:** OPEN.

### Low

* **LSG22-L01 — Live build provenance.** The live `build_sha` is `18d84a70`, while the P255 `is_configured` fix (`coverage_service.py:329`) lives in later commits. A coverage `GET` on an org **with** a Peppol settings row returned 200 on the live host (the pre-fix code would raise `TypeError`), so the running container carries code that its reported SHA does not describe (a hot-patch). **Fix:** stamp the SHA from the image build, not a runtime env value. Verified (behaviour); the cause is Reasoned.
* **LSG22-L02 — UEN strict filing gate is opt-in** (`require_verified_uen_filing`; the demo org's `uen_claim_status` is `PENDING`, and a PENDING claim is not a verified identity). Reasoned; the policy default was not executed.
* **LSG22-L03 — Login throttle not observed:** 12 consecutive failures, all 401. Development settings raise budgets by design, so production behaviour is Unverifiable here.
* **LSG22-L04 — Overstated assurance in the docs.** `README.md` row 117 ("InvoiceNow ✅ Real transmission path") and row 90 ("Peppol B2B transmission + coverage ledger ✅") read as complete, while H01–H03 show the feature chain cannot run end to end in a tenant's hands. The README's "Suite fully green" is a project claim (Not re-verified), but a green suite did not catch H01 or M03. **Fix:** reword to "implemented, not yet operational" until H02/H03 close.
* **LSG22-L05 — Hygiene.** `common/db/backend/base.py:49` interpolates `schema` into DDL with an f-string. The values come from config, so it is not user-reachable (Informational-Low). There are 55 `except Exception` sites in non-test code. The two I read carried justifications; I did not review the rest.

### Informational

* **I01.** `FILED` remains a local declaration, not myTax acceptance (by design, disclosed; carried).
* **I02.** `core.schema_rung_history` is the only enabled-but-not-forced RLS table, and is read-only to the app role. Pin it in a test so it cannot drift.
* **I03.** `core.app_user` has no RLS and the app role can read all users (global identity table). That is a design choice (login must find users), not a defect. Keep column-level exposure under review.
* **I04.** App-role grants on `journal.*` and `gst.invoicenow_coverage_document` exceed least privilege; trigger-backed (§3.4).

---

## 8. Review-dimension coverage and pre-mortem

| Dimension | Coverage this round |
|---|---|
| Correctness | GST arithmetic (live), dashboards (live), link-cash (live+repro) |
| Security | authn/z, tenant isolation, MFA, CORS, edge; static greps for SQL string-building, `csrf_exempt`, `eval`/pickle/yaml, `verify=False`, `shell=True`. The only hits are the `CREATE SCHEMA` f-string (L05), the CSP-report `csrf_exempt` (appropriate for a browser report sink) and the intentional `verify=False` on JWT *claim reads* that still verify the signature |
| Data integrity | schema invariants, trigger inventory, event-log vocabulary |
| Error handling | 500s on malformed input (M02), swallowed audit failures (M08) |
| Performance | not profiled (login ≈ 1.0 s by design; reads ≈ 0.25–0.3 s) |
| Testing | process finding M07; backend suite **not run** (L-2) |
| Dependencies | not scanned this round (the skill's scanner script is absent from the repo's skills tree; `npm audit` / `pip-audit` were not run) |
| Documentation | L04 |

**Pre-mortem — what most likely goes wrong first in production:** (1) A filer clicks "Link Cash" and gets a generic 500. (2) A GST-registered voluntary registrant relies on an empty coverage panel and misses an InvoiceNow submission. (3) An operator reuses the documented Compose defaults and ships a publicly forgeable JWT key. (4) A threshold dashboard under-warns for a business with overdue invoices.

---

## 9. Prior-round audit resolution (the seven requested reports)

Reports: `2026-12-18_1` (LSG16) · `18_2` (LSG17) · `18_3` (LSG17′) · `18_4` / `18_5` (LSG18) · `19_1` / `19_2` (LSG19). Findings are deduplicated by root cause. **"Mine" is my own verification this round.** Anything marked *carried* was not re-checked.

| # | Root cause (report IDs) | Status | Evidence (mine) |
|---|---|---|---|
| R01 | JWT signed with the repo-published key (16-C01, 17-C01, 18-C01, 19-C01 ×2) | **OPEN** (dev-posture) | Own-token HMAC matches the published key (E04); the production gate does not deny it (H04) |
| R02 | Dev serving, DEBUG, admin, plaintext, non-Secure cookie (16-H01, 17-H01, 18-H01, 19-H04/H01) | **OPEN** (dev-posture) | DEBUG 404 page; `/admin/login/` 200; HTTP 200 with no redirect; CSP `unsafe-eval`; no `Secure` (E01/E03). HSTS on web and exact-origin CORS are improvements |
| R03 | Shared deterministic Owner, no MFA (16-H02, 17-H02, 18-H02, 19-H05/H02) | **OPEN** (dev-posture) | Login works with the published pair; 13-org membership; MFA off |
| R04 | InvoiceNow scope incomplete (16-H03, 17-H03, 18-H03, 19-H06/H03/H04/H05) | **PARTIAL** | Ledger DDL, service, API and UI shipped; never populated (H02); AP not configurable (H03); deadline rule (M05); no accredited sandbox (Unverifiable) |
| R05 | Same-second access tokens survive security events (16-M01, 17-M01, 18-M01) | **CLOSED** | After logout, A2 → `401 access_revoked`; after MFA confirm, pre-enrol token → 401 (live). The integer `tv` epoch removes the timestamp-granularity hazard (Reasoned) |
| R06 | Refresh mint not linearised (16-M02, 17-M01, 18-M02) | **CLOSED at source** | `select_for_update` on the user row at `auth_service.py:681-692` (Reasoned, not race-tested). **But** the P251 fence has a new residual (M03) |
| R07 | Settlement does not reconcile to cash/GL (16-M03, 17-M02, 18-M03, 19-M04/H06) | **PARTIAL** | Schema + service shipped; the HTTP route is broken (H01); cash-reconciled semantics follow declared amounts (*carried*) |
| R08 | Idempotency key not payload-bound (16-M04, 17-M02, 18-M04) | **PARTIAL** | Fingerprint compare exists on the normal path; the race fallback skips it (M06) |
| R09 | Reversal uniqueness lacks a DB backstop (16-M05?, 17-M06, 18-M05) | **CLOSED** | `uq_settlement_allocation_reverses` present on the fresh load. Type/amount invariants are still service-only (M04) |
| R10 | Break-glass self-review (16-M05, 17-M03, 18-M06) | **CLOSED (code)** / residual design | Self-review refused (`filing_break_glass_service.py:389`, P243 ADR-3). Review and verification remain operator-shell attestations (19-M05, *carried*, design choice) |
| R11 | UEN verification not a statutory gate (16-M06, 17-M05, 18-M07, 19-M06) | **PARTIAL** | Peppol pre-dispatch gate shipped; the filing gate is opt-in (L02) |
| R12 | UEN sweeper concurrency (17-M05, 18-M08) | **CLOSED** | `FOR UPDATE SKIP LOCKED` plus `AND status='PENDING'` guard in the schema function (`database_schema.sql:9858`) |
| R13 | No migration ledger, non-portable rung scripts (16-M08, 17-M08, 18-M09, 19-M07/M08) | **PARTIAL** | `core.schema_rung_history` exists and is seeded on a fresh load (Verified). Held-volume upgrade proof and the rung-script host fallback remain (*carried*) |
| R14 | Dev MFA and AP envelope keys (16-M09, 17-M07, 18-M10, 19-M06) | **OPEN** (dev-posture) | Constants in `development.py:30-37`; the live host runs the dev profile |
| R15 | Storecove `legal_entity_id` completeness (16-M07, 17-M09, 18-M11) | **PARTIAL** | `is_configured` now requires a numeric id (closed), but it cannot be set via the API (H03) |
| R16 | Missing web workflows: settlement, UEN, break-glass (17-M04, 18-M12) | **CLOSED (claimed)** | P246–P248 shipped per docs. **Not browser-verified** (L-3); "Link Cash" backs onto the broken route (H01) |
| R17 | `verify_email` / unlock audit atomicity (17-M10, 18-M13, 19-M03) | **PARTIAL** | `critical` flag added but not propagated (M08) |
| R18 | Status prose overstates scope (16-L04, 18-L01) | **PARTIAL** | README rewording done in P249; still overstated for what runs (L04) |
| R19 | Dashboard credit-note / OVERDUE parity (19-M01) | **PARTIAL** | YTD fixed; MTD and threshold open (M01) |
| R20 | TOTP future-window availability (18-L06a) | **CLOSED** | v1.2.87 one-shot column present; replay, recovery and non-ASCII behave (§5) |
| R21 | Recovery-code hashing (18-L06b) | **CLOSED at source** | P254 HMAC+pepper (Reasoned); live codes are 128-bit single-use (Verified) |
| R22 | Stale schema header "15-box" (18-L04) | **CLOSED** | Header reads "21-box model" |
| R23 | Cross-artifact refresh fence (19-H02) | **OPEN** (rated Medium by me) | Live resurrection of a 200 refresh; access token still refused (M03) |
| R24 | Coverage input validation / error envelope (19-M02/M01) | **OPEN** | Live 500s (M02) |
| R25 | Docker skill/runner stale vs P242 (16-L01), UUID-interpolated sweeper SQL (18-L02), a11y/`act()` warnings (18-L03) | **Not re-verified** | Outside executed scope; docker docs were updated at P255 per the diff |

**Totals:** CLOSED 9 (R05, R06, R09, R10, R12, R16*, R20, R21, R22); PARTIAL 9 (R04, R07, R08, R11, R13, R15, R17, R18, R19); OPEN 6 (R01, R02, R03, R14, R23, R24); not re-verified 1 (R25). (*R16 is "claimed closed", not browser-verified.)

**Net assessment:** the earlier rounds' *security-hardening* asks were closed well (revocation epoch, linearised refresh, DB backstops, rung ledger, MFA availability). The *feature-completion* asks shipped schema, service and UI, but several were never wired end to end. That is the dominant remaining risk, and it was invisible to the project's own green suite (M07). The newer reports `19_3`, `19_4` and `19_5` converge on the same set (H01/H02/M01/M08 equivalents) and I agree with their core claims.

---

## 10. Prioritised remediation plan and acceptance gates

**P0 — containment (no code):** Cloudflare Access on both hostnames; production settings with a freshly generated key; per-reviewer accounts with MFA; delete the residue `ZZ-AUDIT-*` orgs. *Gate:* an unauthenticated request to either host is challenged, and a token signed with the old key is rejected.

**P1 — make shipped features real:**
1. H01 `link-cash`: *Gate:* HTTP tests (happy, wrong-return, cross-org, bad UUID) green.
2. H02 + H03 + M05 + M02: wire the ledger, fix the deadline per IRAS, expose AP settings, add the strict serializer. *Gate:* an API-level test creates approved documents and sees them in coverage with the correct deadline, with no direct builder call.
3. H04: published-literal denylist in the SECRET_KEY gate. *Gate:* a test that boots production with the runner key and expects `ImproperlyConfigured`.

**P2 — correctness and integrity:** M01 (shared query helper), M03 (GUC in refresh, run as `ledgersg_app`), M04 (composite FKs or validation trigger; type/amount in the trigger), M06 (fingerprint on the race fallback), M08 (propagate `critical`).

**P3 — assurance:** M07 (app-role HTTP test lane), a PG 16/17 fresh-load plus held-volume upgrade run, stamp the build SHA from the image (L01), and an accredited Storecove/C5 sandbox round trip before any InvoiceNow claim.

### Commands the maintainer can run to reproduce

```bash
# schema fresh load (PG16+/17)
createdb audit && psql -d audit -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql
# H01 repro (no DB needed)
python3 -c "import uuid; uuid.UUID(uuid.uuid4())"
# H04: published key must be refused
grep -rn "ledgersg-z-dev-sandbox" apps/backend/config   # expect a denylist hit once fixed
# H02: callers
grep -rn build_coverage_ledger apps/backend --include=*.py | grep -v /tests/
```

---

## 11. Final determination

* **Schema (the most critical component):** **no regression at v1.2.87.** The fresh load, RLS census, grants, triggers, event-log vocabulary and rung ledger are all consistent. The remaining items are additive hardening (M04, I04). *Confidence: Verified on PG 15.19 with the guard literal lowered; Unverifiable on PG16+ in this environment.*
* **MFA:** **correct and well-defended on the live service** across enrolment, login, replay, recovery and step-up. The residual is the refresh-lineage fence (M03).
* **GST returns:** **arithmetically and statutorily sound for F5/credit-note/tax-invoice rules; incomplete for InvoiceNow** (H01–H03, M05).
* **Overall:** NO-GO for real data on the public mirror; the code path to a defensible release is short and concrete (§10, P0–P2).

## Appendix A — Decisive source locations

`apps/backend/apps/gst/views.py` (link-cash post) · `apps/gst/services/return_service.py:114, 4300-4315, 4541-4545, 4565` · `apps/peppol/services/coverage_service.py:43-100, 99-161, 177-250, 326-330` · `apps/peppol/serializers.py:8-16` · `apps/peppol/models.py:193, 253-271` · `apps/reporting/services/dashboard_service.py:229-242, 253-272, 420-448` · `apps/core/services/auth_service.py:530-543, 681-692, 1090-1119` · `apps/core/services/mfa_service.py:260-495, 864-940` · `config/settings/production.py:43-57` · `config/settings/development.py:30-37` · `database_schema.sql:9838, 9858, 9980-10075, 12555-12600`.

## Appendix B — Evidence artefacts (scratch, not committed)

E2E scripts (`/tmp/e2e/s1…s12.py`), schema load logs (`/tmp/schema_load15.log`), and the catalog-query transcripts are in the sandbox. Everything the report relies on is quoted inline above.
