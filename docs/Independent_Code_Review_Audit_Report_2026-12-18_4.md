# LedgerSG — Independent Code Review, Schema / MFA / GST Regression Audit, Prior-Report Reconciliation & Executed Live E2E

| Field | Value |
|---|---|
| Report date | 2026-12-18 (SGT) · live evidence executed 2026-12-17 22:38–22:58 UTC |
| Mode | **Mode C — audit/review with executed verification.** No LedgerSG source, schema, test or committed file was modified. Live side-effects are disclosed in §9. |
| Repository | `https://github.com/nordeim/ledgersg.git`, `main` @ `deb00f22` (1,278 commits). Application and schema code are identical to P242 `52341b49`; every commit since touches only `docs/` and `docker/`. |
| Live build under test | API `build_sha` = `b6a59f9e` (`/health/`) — an ancestor of HEAD; deployment/doc commits only above it |
| Schema | `apps/backend/database_schema.sql` **v1.2.81**, 12,006 lines |
| Public targets | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) |
| Skills applied | `code-review-and-audit` (its Python runner was **not** run — see §9), `evidence-driven-testing`, `cloudflare-tunnel` (topology), `security-and-hardening`/`verification-and-review-protocol` principles |
| **Release decision** | **NO-GO** for real credentials, customer data, statutory books or production filing on the public mirror. **Schema layer: GO at source** — a fresh PostgreSQL 17.12 load is clean and shows no regression against v1.2.76 (§3). |

> Engineering review — not legal advice, IRAS certification, an InvoiceNow accreditation or a penetration test.
> Confidence labels: **Verified** (I executed it and saw the result), **Reasoned** (inferred from code I read, not executed), **Assumed**, **Unverifiable**.
> No password, token, cookie value or key is reproduced in this report. One live refresh-token cookie (session 1, the first login) was echoed into my own terminal output by a probe script. It is **not** reproduced here, but it was **not** revoked: the logout test in §6.1 E16 used a second session. It expires on its own after 30 days, so treat it as exposed and revoke it when rotating the signing key (§0.3).

---

## 0. Executive summary

### 0.1 Findings by severity (this round, deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG18-C01 |
| High | 2 | LSG18-H01, LSG18-H02 |
| Medium | 5 | LSG18-M01 … M05 |
| Low | 6 | LSG18-L01 … L06 |
| Informational | 4 | LSG18-I01 … I04 |
| **Total** | **18** | The IDs use a new `LSG18` prefix because `_18_2` and `_18_3` both already use `LSG17-*` for different findings (see LSG18-L03). |

Prior-report items I could not re-verify are carried in §8 with their own status. They are **not** counted above.

### 0.2 Decision in one page

1. **The most critical component — the database schema — shows no regression.** I loaded v1.2.81 and the v1.2.76 baseline (`45bea035^`) into a real PostgreSQL 17.12 server with `ON_ERROR_STOP=1`, `pg_dump`-ed both and diffed the catalogs.
   - Nothing was removed.
   - The only "removed" lines are formatting and comments.
   - The `audit.event_log` action `CHECK` is a strict superset: +7 words, −0.
   - Census is **150 policies / 40 RLS-forced tables**.
   - `uq_filing_break_glass_one_active` is present, and 0 of 10 `SECURITY DEFINER` functions have `PUBLIC EXECUTE`.
   - Eight journal and RLS invariants were attacked by direct SQL; all held. **Verified.**
2. **The "hot" Critical is still live and I re-proved it this round.** The HS256 signature of a freshly issued production access token validates against the signing-key fallback published in the repository's `docker/run_z_sandbox_tests.sh`. Anyone who can read the public repo can mint a valid token for any user or org. **Verified live** (offline HMAC compare of my own token — boolean only).
3. **The public mirror is a development stack on the open internet** — Next.js dev server with HMR and server paths, Django `DEBUG=True` URLconf pages, `/admin/login/` reachable, plain HTTP not redirected, refresh cookie without `Secure`. **Verified live.** The owner's standing instruction treats this family as dev/demo posture; I keep it at High because the data on it is reachable by anyone.
4. **Four new, previously unreported behaviours were found by executing real scenarios:**
   - The access token still works after logout (M01).
   - The dashboard "revenue YTD / current turnover" ignores credit notes and drops invoices that become `OVERDUE`, while the GL and F5 net them (M03). The live data shows 1,500 vs 1,300.
   - The GST deadline banner cannot show an overdue unfiled return or a missing period (M04).
   - The DB lets a journal header exist with zero lines (L01).
5. **Two prior "OPEN" rows were confirmed by execution.** The settlement-allocation table has no DB-level uniqueness or amount backstop on reversals (two reversals summing 10,099 were accepted against a 100.00 allocation — M05). Login IP throttling does not engage (14 bad logins, no 429 — M02).
6. **MFA source is well-built.** Anti-replay is a conditional `UPDATE`, recovery codes are consumed by a conditional `UPDATE`, lockout increments are atomic, and step-up is session- and scope-bound. Residual notes are Low (L06). MFA was **not** exercised live (§9).
7. **GST arithmetic reconciles end to end on live data.** The ledger (AR, GST output, revenue), the trial balance (2,689.00 = 2,689.00) and the FILED F5 (Box 1 = 1,300; Box 6 = Box 8 = 117) all agree after a credit note and a void. Verified.

### 0.3 Immediate actions

1. Put both hostnames behind Cloudflare Access or take them down. Rotate `SECRET_KEY` to unpublished high-entropy material, and refuse to boot on any value present in the repo. Revoke all sessions.
2. Replace the shared Owner credential with per-reviewer disposable identities. Clean the 15 `ZZ-AUDIT-E2E-*` organisations and the audit-created FILED F5 out of the demo user (H02).
3. Serve production Django (`DEBUG=False`, gunicorn) and `next build && next start`. Add the HTTPS redirect, `Secure` cookies and an enforced CSP.
4. Fix M01 (revoke access `jti`/`sid` on logout), M03 (net credit notes, include `OVERDUE`) and M04 (include overdue and missing periods).
5. Add the three DB backstops in §7 (M05, L01).

---

## 1. Verification ledger (what I did, how, and the result)

| # | Check | Method | Result | Confidence |
|---|---|---|---|---|
| 1 | Clone | `git clone` of `nordeim/ledgersg` → 7,891 files, HEAD `deb00f22` | OK | Verified |
| 2 | Docs read | AGENTS / CLAUDE / README / PAD / DEPLOYMENT / API guide are **0.09–0.52 MB each (~1.96 MB total)**. I read headers, status blocks and the finding-bearing sections, not every line. `docker/README.md`, `docker-compose-z-dev-sandbox.yml`, the runner/skill/summary headers were read. | Partial by necessity | Verified (section-based) |
| 3 | Recent schema commits | `git log -- database_schema.sql`: P236 `45bea035`, P239 `89d5d440`, P240 `82e1a3c5`, P241 `d1f0da1c`, P242 `52341b49`. `git diff 45bea035^..HEAD`: +1,162 / −11 lines. | Reviewed | Verified |
| 4 | Fresh boot, PG 17.12 | No Docker or root here. I extracted the PGDG `postgresql-17_17.12` + `libpq5` `.deb`s with `dpkg -x`, ran `initdb` and loaded with `psql -v ON_ERROR_STOP=1 --set=app_password=… --set=owner_password=…` | **Exit 0, 0 errors** | Verified |
| 5 | Regression diff | Loaded `45bea035^` (v1.2.76) too → `pg_dump -s` of both → `diff` | 0 objects removed; 584 diff lines = additions + 3 reformatted | Verified |
| 6 | Journal/RLS/break-glass attack probes | `probe1.sql`, `probe2.sql` (appendix) executed against the fresh DB, as superuser and as `ledgersg_app` | See §3.3 | Verified |
| 7 | MFA source | Read `mfa_service.py` lines 233–440 (matcher, lockout, success pin, recovery) and 683–864 (login verify, step-up) | See §4 | Verified at source |
| 8 | GST source | `get_upcoming_deadlines`, `query_revenue_ytd`, `_netted_outstanding`, tax-code immutability guard, settlement trigger | See §5 | Verified at source |
| 9 | Live API | ~70 HTTP requests (§6). One UA string was needed: Cloudflare returns error 1010 to the default `Python-urllib` UA. I used a descriptive UA. | See §6 | Verified |
| 10 | Test suites (pytest 4292 / vitest 1316 / e2e 86), ruff, mypy, tsc | **Not run.** No Django/Redis/Node project environment for the monorepo. The project's counts are its own claims. | — | Unverifiable here |
| 11 | Browser UI | **No browser automation.** Web checked at HTTP level only (headers, SSR HTML, redirects). | — | Unverifiable here |
| 12 | PG 16 | Not run. `pgserver` (PG 16.2) lacks `pg_trgm`/`btree_gist`/`pgcrypto`; I used PG 17.12 instead. The schema's floor is 16+. | — | Unverifiable here |

### 1.1 How the live stack is built (from `docker/`)
- The "z-dev-sandbox mirror" is **four containers**: PG 17-trixie, Redis 7, an `api` image (Django `config.settings.development`, `DEBUG=true`, code COPIED at build), and a `web` image (the Next.js **dev** server).
- It is exposed through a Cloudflare Tunnel as two hostnames. The compose file's own header says "Purpose: TEST MIRRORING, not serving".
- The runner defaults `Z_SANDBOX_SECRET_KEY` to a literal checked into the repo. `docker/env_settings_explained.md` states `SimpleJWT SIGNING_KEY = SECRET_KEY` (`base.py:381`), and the live signature check below proves the deployed value is that literal.
- The five "before-you-expose" knobs (`CORS_ALLOWED_ORIGINS`, `WEBAUTHN_*`, `HEALTH_DETAIL_TOKEN`, `TRUSTED_PROXIES`, `SESSION_HINT_COOKIE_DOMAIN`) are applied: CORS is closed to foreign origins (verified §6.3). `TRUSTED_PROXIES` is not effective (M02).

---

## 2. Architecture as understood
- **Stack.** Django 6.0.11 + DRF 3.18 (SimpleJWT HS256, access TTL 3600 s measured), PostgreSQL 16+/17 with **SQL-first** schema (`database_schema.sql`; Django models are `managed=False` mirrors). Next.js 16 / React 19.2 frontend. Celery + Redis for beat tasks. Storecove/Peppol adapter for InvoiceNow.
- **Tenancy.** `org_id` on every table. RLS is `ENABLE` + `FORCE` with a `core.current_org_id()` GUC, and the app connects as non-owner `ledgersg_app`. Verified: with no GUC the app role sees 0 rows; with org B's GUC it sees 0 of org A's journal rows and 0 of org A's accounts.
- **Ledger.** Immutable journal (triggers), exact balance on base and transaction columns, period-window and posting-txid triggers, and an append-only audit log.
- **GST.** F5 boxes 1–15 + IGDS, F7, F8 (retained assets), a settlement allocation ledger (P239), UEN claim lifecycle (P240) and filing break-glass (P241).
- **Governance.** Documented doctrine is "service gate + DB backstop". Where this report finds a gap it is almost always a **missing backstop**, not a missing service gate.

---

## 3. Schema audit — `apps/backend/database_schema.sql` (the critical component)

### 3.1 Fresh-boot result
| Measure | Observed (PG 17.12, fresh DB) | Repo claim | Match |
|---|---|---|---|
| Load with `ON_ERROR_STOP=1` | exit 0, 0 `ERROR` lines | "fresh-boot CLEAN" | ✅ |
| Policies | 150 | 150 | ✅ |
| Tables with RLS enabled **and** forced | 40 / 40 (of 40 policy-bearing tables) | 40 | ✅ |
| `SECURITY DEFINER` functions | 10; **0** with `PUBLIC EXECUTE`; all have a pinned `search_path` | 10 / 0 | ✅ |
| `uq_filing_break_glass_one_active` | present, partial `WHERE status='ACTIVE'` | v1.2.81 rung | ✅ |
| End-of-file banner | `v1.2.81` | (prior `_17_3` M08/`_17_4` L01 said v1.2.75) | ✅ closed |

### 3.2 Regression diff v1.2.76 → v1.2.81 (catalog level)
- **Added:**
  - Tables: `core.filing_break_glass`, `core.uen_claim`, `gst.settlement_allocation`.
  - Functions/triggers: `journal.enforce_period_date_window`, `journal.force_posting_txid`, `gst.enforce_allocation_append_only`, `core.expire_stale_filing_break_glass`, `core.release_expired_uen_claims`, plus `trg_journal_entry_period_window`, `trg_journal_entry_txid_force` and the audit/updated_at triggers on the new tables.
  - Indexes and constraints: the one-active partial unique index, UEN and settlement indexes, FKs, the settlement `UNIQUE (return_id, idempotency_key)`, and 3 RLS policies per new table.
- **Removed:** nothing of substance.
  - `('gst','reminder_delivery')` gained a comma (a list extension).
  - The `chk_event_log_action` line was rewritten. I compared the word sets: **0 removed, 7 added** (`FILING_BREAK_GLASS_{CREATED,REVIEWED,REVOKED,USED}`, `UEN_CLAIM_{RELEASED,TRANSFERRED,VERIFIED}`).
  - The rest are comment blocks inside function bodies.
- **Verdict: no regression. Verified.**

### 3.3 Attack probes (all as SQL against the fresh DB)
| Probe | Expected | Observed |
|---|---|---|
| T1 balanced entry in one txn | accepted | ✅ accepted |
| T2 Dr 100 / Cr 90 | rejected at commit | ✅ `UNBALANCED … Diff=10.0000` (deferred) |
| T3 base columns balance but txn columns do not (LSG11-M02) | rejected | ✅ "base columns disagree with the transaction columns" |
| T4 `entry_date` outside the fiscal period (LSG11-M03) | rejected | ✅ "dated 2026-02-10 but its fiscal period runs 2026-01-01 to 2026-01-31" |
| T5 UPDATE/DELETE posted entry; UPDATE posted line | rejected | ✅ three typed refusals |
| T6 add a line to a sealed entry in a later txn | rejected | ✅ `seal_line_insert` |
| T7 forged `posting_txid` | overwritten | ✅ forced to `txid_current()` |
| T8/T11 second ACTIVE break-glass row for one org | rejected | ✅ `uq_filing_break_glass_one_active` |
| T12 RLS as `ledgersg_app`: no GUC / foreign GUC / cross-tenant INSERT | 0 rows / 0 rows / refused | ✅ |
| T12 `UPDATE`/`DELETE` on `audit.event_log` as app role | refused | ✅ `permission denied` |
| **T9 header-only entry (no lines)** | rejected | ❌ **committed** → LSG18-L01 |
| **T10 entry with one all-zero line** | rejected | ❌ **committed** → LSG18-L01 |
| **Settlement: two reversal rows vs one POSTED allocation (one with amount 9,999)** | second refused | ❌ **both accepted**, sum 10,099 vs 100 → LSG18-M05 |

---

## 4. MFA audit (source-level; not exercised live)

**Sound (Verified at source):**
- `_record_success` pins the TOTP counter with a conditional `UPDATE … WHERE last_used_counter IS NULL OR < matched`. A concurrent replay of one code loses (rowcount 0 → typed `invalid_totp`).
- `_record_wrong_code` increments with `F()` and locks with a conditional `UPDATE`. The 15 min → 1 h → 24 h → never-clearing ladder is derived inside the statement, which closes the read-modify-write race.
- `_consume_recovery_code` is a conditional `UPDATE … WHERE used_at IS NULL`; rowcount is the single-use proof.
- While a device is locked, only the new 128-bit recovery shape is accepted. Legacy 10-char codes stay locked out.
- The code comparison uses `hmac.compare_digest` on encoded bytes, so non-ASCII input cannot produce a 500.
- Step-up is session-lineage (`sid`) and scope bound. A missing `sid` fails closed, and an unregistered scope raises a loud `ValueError`.
- Secrets are sealed at rest (`unseal(device.secret)`).

**Observations** (all Low; see LSG18-L06): a +1-step code pins the counter to the future, so the *current* window's code is then refused for ≤30 s (availability only). Recovery hashes are unsalted SHA-256, which is fine for 128-bit codes but weak for legacy 10-char codes that are still honoured.

**Live MFA state:** the demo Owner logs in with no second factor (login returned tokens directly). Whether the factor-less-filer governance gate (LSG11-M05 → P241 break-glass) still lets that Owner file was **not** tested; filing would have created an immutable statutory record.

---

## 5. GST audit (F5 / settlement / deadlines / dashboard)

- **Calculator** (`POST /gst/calculate/`): 100.00 SR → 9.00 / 109.00; 0.05 SR → 0.00 (rounds correctly); ZR and ES → 0; unknown tax code → typed 404; non-numeric → typed 400. Correct at the 9% in-force rate. **Verified.**
- **Tax-code table:** 7 / 8 / 9% variants are all `is_active` for the same code and selected by effective date — correct for historical re-computation (S$ rate change 1 Jan 2023 / 1 Jan 2024).
- **F5 for Jan-2026 (FILED):** Box 1 = Box 13 = 1,300.00 (supplies net of the credit note), Box 6 = Box 8 = 117.00. This equals GL 2600 net (153 − 36) and the P&L revenue. `net_gst_de_minimis=false`, `warnings=[]`. **Reconciles. Verified.**
- **Ledger arithmetic:** trial balance 2,689.00 = 2,689.00; AR 1,417.00 equals the dashboard's `outstanding_receivables`; the void and credit-note reversals are visible in the account movement. **Verified.**
- **Defects found:** M03 (dashboard turnover), M04 (deadlines), M05 (settlement backstops). Late filing: the FILED return records `filed_late=true, days_late=293` with no penalty figure. The code comments state this is deliberate ("IRAS assesses penalties"). I treat that as by-design (LSG18-I03).

---

## 6. Live real-world E2E (executed)

### 6.1 Scenario table
| # | Scenario | Observed | Verdict |
|---|---|---|---|
| E1 | `GET /health/` | 200 `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"b6a59f9e"}`; CSP is **report-only** | ✅ (provenance exposed, L-level, owner-accepted) |
| E2 | `GET /` web | 307 → `/dashboard` → 308 → `/login/`; the 307 body contains a **dev-mode React stack trace** with `/app/.next/dev/server/…` paths | ❌ H01 |
| E3 | Login `demo@ledgersg.sg` | 200, access + `HttpOnly; SameSite=Lax; Path=/api/v1/auth/` refresh cookie, **no `Secure`** | ⚠️ H01 |
| E4 | Token inspection | HS256, 3,600 s TTL, claims include `sid`, `default_org_*` | ✅ shape / ❌ key (C01) |
| E5 | Orgs, accounts, tax codes, contacts, documents, fiscal years, members, bank accounts, GST returns, summary, trial balance, P&L, balance sheet, dashboard alerts/metrics | all 200 with correct envelopes | ✅ |
| E6 | GST calc matrix (8 cases) | see §5 | ✅ |
| E7 | Unauth / garbage / `alg=none` / stripped-signature token | 401 ×4 | ✅ |
| E8 | Random org UUID (IDOR) | 403 `unauthorized_org_access` | ✅ |
| E9 | CORS preflight: `https://evil.example`, `null`, the real web origin | no ACAO headers for the first two; correct origin + credentials for the third | ✅ (closes the old M-01) |
| E10 | 14 wrong-password logins (non-existent emails, one client) | 14 × 401, **no 429** | ❌ M02 |
| E11 | Malformed (`email` list / `password` object) and 200 KB email | typed 400, no 500 | ✅ |
| E12 | SQLi-shaped `?search='%20OR%201=1--`, `limit=999999999`, bad date | 200 empty / typed 400 / typed 400 | ✅ |
| E13 | Plain HTTP `http://…/health/` and `/login/` | **200, no redirect** (HSTS preload header is sent only over HTTPS) | ❌ H01 |
| E14 | `/admin/login/` | **200** public Django admin login | ❌ H01 |
| E15 | Unknown path / non-UUID id | **HTML Django DEBUG 404** listing the full URLconf (incl. `__debug__/`) | ❌ H01 |
| E16 | Refresh via cookie → logout → reuse | refresh 200 → logout 200 → **old access token still 200** → refresh 401 | ❌ M01 |
| E17 | Dashboard vs ledger | `revenue_ytd`/`current_turnover` = **1,500.00** vs P&L revenue and F5 Box 1 = **1,300.00** | ❌ M03 |
| E18 | Org list of the demo user | **16 organisations** (15 `ZZ-AUDIT-E2E-*`), a FILED F5 with iras_confirmation `ZZ-AUDIT-R16-X`, a stored `<script>alert(1)</script>` contact | ❌ H02 |
| E19 | Web SSR `/login/` | the title, `type=email`/`type=password` fields; `x-powered-by: Next.js`; CSP `script-src 'self' 'unsafe-eval' 'unsafe-inline'`; Turbopack HMR client referenced; no `autocomplete` attributes in the SSR HTML | ❌ H01 / L05 |

### 6.2 Reconciliation worked example (E5/E17)
Sales invoices: INV-00001 net 1,000 + ten × net 50 = **1,500** net; GST 90 + 10×4.50 = **135**. A credit note of net 200 / GST 18 and a voided net-200 invoice with its reversal net out, so GL revenue is **1,300** and GST output is **117**. The F5 agrees. The dashboard sums only `SALES_INVOICE`/`SALES_DEBIT_NOTE` with `status IN (APPROVED, PARTIALLY_PAID, PAID)`, so it reports 1,500.

### 6.3 Residue
15 failed logins and two sessions (one still active). No accounting records were created, changed or filed.

---

## 7. Findings register

### LSG18-C01 — Critical — OPEN (Verified live)
**Live JWTs are signed with a key published in the repository.**
- **Location:** `docker/run_z_sandbox_tests.sh:62` default → `config/settings/base.py:381` `SIGNING_KEY = SECRET_KEY`; also repeated in `docker/z_sandbox_last_refresh_summary.md`.
- **Evidence:** HMAC-SHA256 over `header.payload` of my freshly issued access token, computed with that literal, equals the token's signature. I did not forge or replay any token.
- **Impact:** Full authentication bypass. Any reader of the public repo can mint a token for any `user_id`/org, with the `sid` claim the app expects. Tenant isolation (RLS) does not help because the app role is trusted.
- **Fix:** Fail startup if `SECRET_KEY` is empty, shorter than 50 chars, or in a denylist containing every literal in the repo. Inject from a secret store. Rotate, then bump the user cutoff (`access_revoked_before`) for all users. Add a CI gate that greps the repo's literals against the runtime key.
- **Carried from:** LSG9-C01, 11-C01, 13-C01, 14-C01, 15-C01, 16-C01, 17-C01.

### LSG18-H01 — High — OPEN (Verified live)
**The internet-facing tunnel serves a development stack.**
- **Evidence:** §6.1 E2, E3, E13, E14, E15, E19.
- **Impact:** Source paths and stack traces leak, as does the full URLconf and an exposed admin surface. Credentials and tokens can cross the wire over HTTP (`Secure` is absent, no redirect). The `unsafe-eval` CSP defeats most XSS defence.
- **Fix:** `DJANGO_SETTINGS_MODULE=config.settings.production`, `DEBUG=False`, remove `__debug__` and gate `/admin/` by Cloudflare Access/IP. Use `next build` + `next start`. Enable Cloudflare "Always Use HTTPS" and set `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` and the refresh cookie's `secure=True`. Move CSP from report-only to enforcing.
- **Note:** owner's standing instruction classifies this as dev/demo posture; I record it because the host is public.

### LSG18-H02 — High — OPEN (Verified live)
**Shared, published Owner identity with MFA off, and the account is full of audit residue.**
- **Evidence:** the credential is in the task brief and repo docs, and it logs in with no second factor. The user owns 16 orgs, 15 of them test debris. One org holds a **FILED F5 with a fabricated IRAS confirmation string**, filed 293 days late.
- **Impact:** No per-person accountability. Statutory-state pollution (a FILED return is immutable by design) makes the demo org unusable for filing demos. Public stored-XSS strings sit in contact names (React escapes them on render; the API stores raw text).
- **Fix:** per-reviewer disposable users and orgs, reseed the demo substrate, require MFA on Owner/filing roles.

### LSG18-M01 — Medium — OPEN (Verified live)
**Access token survives logout.** After `POST /auth/logout/` the same access token still returns 200 on `/auth/me/` (TTL 3,600 s); only the refresh token is revoked.
- **Impact:** A stolen or shared-device token stays valid up to one hour after the user signs out.
- **Fix:** on logout stamp the session (`sid`) as revoked and make `CORSJWTAuthentication` check it, or blacklist the access `jti`. Consider a 5–15 min access TTL.

### LSG18-M02 — Medium — OPEN (Verified behaviour; cause Reasoned)
**Login IP throttling does not engage.** 14 consecutive failed logins from one client gave 14 × 401 and no 429.
- **Likely cause:** `TRUSTED_PROXIES` is empty or `CF-Connecting-IP` is not trusted, so the limiter keys on the tunnel's peer.
- **Impact:** unbounded online credential guessing across accounts (per-account lockout still exists, so a per-email attack is bounded).
- **Fix:** set `TRUSTED_PROXIES` to the Cloudflare ranges, then add a regression probe that asserts 429 after N attempts.

### LSG18-M03 — Medium — NEW (Verified live + source)
**Dashboard revenue YTD and "current turnover" ignore credit notes and exclude `OVERDUE` invoices.**
- **Location:** `apps/reporting/services/dashboard_service.py:244-260` `query_revenue_ytd`: `document_type IN (SALES_INVOICE, SALES_DEBIT_NOTE)` and `status IN (APPROVED, PARTIALLY_PAID, PAID)`.
- **Evidence:** live 1,500.00 vs P&L/F5 1,300.00 (credit note of 200 not netted). `apps/peppol/tasks.py:372` sets `doc.status = "OVERDUE"`, which the filter then drops. The sibling function `_netted_outstanding` and the aged report **do** include `OVERDUE` and net credit notes (their own docstring says the surfaces must mirror each other).
- **Impact:** The GST registration threshold monitor (S$1M) and the dashboard headline disagree with the books, and **fall** as invoices age into `OVERDUE`. The UI undercounts exactly when collections are weakest.
- **Fix:** derive revenue from the GL (or sum documents with `OVERDUE` and subtract `SALES_CREDIT_NOTE` in the same window). Add a RED test that dashboard revenue equals P&L revenue for a seeded org with a credit note and an overdue invoice.
- **Confidence:** the 1,500 vs 1,300 gap is Verified. The `OVERDUE` drop-out is Reasoned from source (the live invoices stayed `APPROVED`, so the beat task had not flipped them).

### LSG18-M04 — Medium — NEW (Reasoned from source; live state consistent)
**The GST deadline surface cannot show overdue or missing returns.**
- **Location:** `return_service.py:4514-4538` `get_upcoming_deadlines`: `filing_due_date__gte=today` and `status IN (DRAFT, COMPUTED, REVIEWED)`.
- **Evidence:** the demo org is a MONTHLY registrant since 2026-01-01; only January exists (FILED). `upcoming_deadlines` is `[]`, and nothing flags the nine unfiled periods or any overdue period. The generic "GST filing due in 13 days" alert is date arithmetic, not return state.
- **Impact:** Regulatory: the product's central promise ("IRAS F5-ready") fails silently on the most penalty-bearing state. IRAS late-filing and non-filing penalties accrue while the banner is blank.
- **Fix:** (a) drop the `>= today` lower bound for unfiled statuses and return `overdue=true`; (b) generate expected periods from `gst_filing_frequency` + `gst_reg_date` and flag periods with no return row.

### LSG18-M05 — Medium — OPEN (Verified by execution)
**Settlement allocation ledger lacks DB backstops for reversals.**
- **Evidence:** `gst.settlement_allocation` has only `UNIQUE(return_id, idempotency_key)`. There is no unique/partial-unique on `reverses_allocation_id`, and no equality of reversal `amount`/`allocation_type` with the target. The trigger checks "target is POSTED" with a plain `SELECT` and no lock. I inserted two REFUND rows against one POSTED 100.00 PAYMENT (100 and 9,999): both committed, sum 10,099.00.
- **Impact:** safety rests wholly on the service flipping the target to `REVERSED` in the same transaction; any other writer, bug or race can produce unbounded reversals in a ledger the repo calls append-only evidence.
- **Fix:** `CREATE UNIQUE INDEX … ON gst.settlement_allocation (reverses_allocation_id) WHERE reverses_allocation_id IS NOT NULL;` plus a trigger check `NEW.amount = target.amount AND NEW.allocation_type <> target.allocation_type`, with `SELECT … FOR UPDATE` on the target. Add a rung (v1.2.82) and a fresh-boot test.
- **Related, still open (Reasoned/carried):** idempotent replay carries no request fingerprint (LSG16-M04); allocations are not tied to a bank transaction or GL line (LSG16-M03).

### LSG18-L01 — Low — NEW (Verified by execution)
**DB permits a journal header with zero lines, and entries whose only lines are zero.** (T9/T10.) The service enforces ≥ 2 lines (`serializers.py:218`, `journal_service.py:225`), but a header-only row consumes an `entry_number` and cannot be removed (immutable, delete-refused). **Fix:** a deferred constraint trigger asserting `COUNT(lines) >= 2 AND SUM(base_debit) > 0` at commit.

### LSG18-L02 — Low — NEW (Verified live)
**Unknown request fields and query parameters are silently accepted.** `GET /reports/financial/?report=balance-sheet` and `?type=balance_sheet` return a 200 **profit-and-loss**. `POST /gst/calculate/ {"is_inclusive": true}` returns an exclusive calculation. A mistyped parameter yields a plausible but wrong statutory report. **Fix:** reject unknown params with 400 (or at least echo the resolved `report_type` prominently and require it).

### LSG18-L03 — Low — NEW (Verified)
**Audit-trail traceability.** (a) Commit `a2c15911` is titled "Replace 'Hello World' with 'Goodbye World'" but adds a 572-line audit report. (b) `_18_2` and `_18_3` both number their findings `LSG17-*` with different content (e.g. `LSG17-M01…M10` differ), so a citation like "LSG17-M05" is ambiguous. **Fix:** conventional commit messages, and a unique, monotonically increasing prefix per report file.

### LSG18-L04 — Low — Verified
**Doc/pin drift on the critical file.** The header banner says "PostgreSQL 16+", the end banner says "PostgreSQL 16". `tests/security/test_lister_default_rung_p177.py` asserts `"v1.2.67 (2026-12-15)"` as "the changelog's newest row" while the file is at v1.2.81. The comment contradicts reality even though the assertion passes. I did not run it. **Fix:** align banners; rename or retarget the stale assertion text.

### LSG18-L05 — Low — Verified (SSR HTML only)
**Login form has no `autocomplete` tokens in server-rendered HTML** (WCAG 2.2 SC 1.3.5 / password-manager support). They may be added client-side — not checked in a browser. **Fix:** `autocomplete="username"` / `"current-password"`.

### LSG18-L06 — Low — Reasoned
**MFA residuals.** (a) The ±1-step future-code acceptance advances the monotonic pin, which can refuse the legitimate current-window code for up to 30 s. (b) Legacy 10-char recovery codes are still honoured and stored as unsalted SHA-256, so an offline brute force after a DB leak is cheap. **Fix:** force re-mint of legacy codes (revoke on next login) and use HMAC-SHA-256 with a server pepper; pin to the *matched* counter only after the current-window check.

### Informational
- **LSG18-I01** — **Verified:** the fresh load on PostgreSQL **17.12** is clean. PG 16 was not tested.
- **LSG18-I02** — Scale of the documentation corpus (1.96 MB across six primary files; 838 files in `docs/`; many "update session log" commits) makes full human review impractical. Recommend a short, generated "current state" page and archiving the historical addenda.
- **LSG18-I03** — A FILED return records `days_late` but no penalty estimate; the code states IRAS assesses penalties (by design). Consider an informational estimate with a disclaimer.
- **LSG18-I04** — **Delivery note:** I committed the report locally in the clone only (§10). I did not push: this sandbox has no `~/.ssh` (verified: directory absent), so the SSH push wrapper is unavailable, and I have no authority over the upstream repository.

---

## 8. Reconciliation of prior audit findings

Status legend: ✅ CLOSED (I verified) · 🟡 PARTIAL · ❌ OPEN (I verified) · ⚪ NOT RE-VERIFIED (status rests on the repo's own claims).

| Root cause | Prior IDs | Status | Evidence this round |
|---|---|---|---|
| JWT signed with published key | 9-C01, 11-C01, 13-C01, 14-C01, 15-C01, 16-C01 | ❌ OPEN | HMAC match (C01) |
| Dev serving / DEBUG / plain HTTP / cookie flags | 9-H01, 11-H01, 13-H01, 14-H01+L03+L04, 15-H01, 16-H01 | ❌ OPEN | E2, E13–E15, E19 |
| Shared Owner credential, no MFA | 9-H02, 11-H02, 13-H02, 14-H02, 15-H02, 16-H02 | ❌ OPEN | E3, E18 |
| DB balance trigger checks only base columns | 11-M02, 15-M02 | ✅ CLOSED | T3 |
| `entry_date` not tied to fiscal period | 11-M03, 15-M03 | ✅ CLOSED | T4 |
| Journal posting-txid / sealing | P236 | ✅ CLOSED | T6, T7 |
| Schema end-banner v1.2.75 vs top v1.2.76 | 14-M08, 15-L01 | ✅ CLOSED | end banner v1.2.81 |
| `SECURITY DEFINER` PUBLIC EXECUTE | 14-L01 | ✅ CLOSED | 0 of 10 |
| Login IP throttle not engaging | 11-M06, 13-M03, 14-M03, 15-M07 | ❌ OPEN | E10 |
| GST settlement unreconciled / one-shot | 11-M08, 13-M02, 14-M05, 15-M06, 16-M03/M04 | 🟡 PARTIAL | ledger exists (P239); DB backstops absent (M05); cash/GL linkage and idempotency fingerprint ⚪ |
| `reverses_allocation_id` lacks backstop | 17(_3)-M06 | ❌ OPEN | M05 |
| Sole-filer governance | 11-M05, 13-M05, 14-M02, 15-M09 | 🟡 PARTIAL | one-active index verified; "independent review" is an operator attestation ⚪ (16-M05) |
| Break-glass bare `IntegrityError` / race | 17(_3)-M03 | ✅ CLOSED at source | `filing_break_glass_service.py:200` catch + the DB unique index |
| UEN squatting / oracle | 11-M04, 13-M04, 14-M04, 15-M08, 16-M06 | 🟡 PARTIAL | `core.uen_claim` + expiry sweeper present; behaviour not exercised ⚪ |
| Non-rate tax-code fields silently ignored | 14-M01, 15-M10 | ✅ CLOSED at source | `tax_code_service.py:346-353` `statutory_field_immutable`; not live-tested (would mutate shared state) |
| Dev MFA / AP envelope keys fixed in source | 11-M07, 13-M06, 14-M06, 15-M11, 16-M09, 17-M07 | ⚪ OPEN (carried) | same runner defaults as C01; not independently decrypted |
| F8 files with Box 1/6 zero | 13-M01, 15-M05 | ⚪ | the repo's P238 claims closure; not executed |
| P&L / BS aggregate transaction currency | 11-M01, 15-M04 | ⚪ | not exercised (single-currency demo org) |
| Same-second token survival; refresh race | 16-M01, 16-M02 | ⚪ OPEN (carried) | cutoff check present (`authentication.py:89`); comparator not re-read |
| Initial MFA lockout misreported as invalid credentials | 15-M01 | ⚪ | MFA not exercised live |
| InvoiceNow covers only own sales (no purchases/non-Peppol) | 16-H03, 17-H03 | ⚪ OPEN (carried) | regulatory/documentary; not verified by me |
| Storecove `legalEntityId` nullable | 16-M07, 17-M09 | ⚪ | not inspected |
| Migration application is host-specific; no ledger | 16-M08, 17-M08 | ❌ OPEN (Reasoned) | grep for a ledger/version-table finds none in the schema or apply scripts |
| Health exposes build provenance | 14-L02 | ❌ OPEN (owner-accepted) | `build_sha` in `/health/` |
| Dev-dependency ReDoS (semver) | 13-L02, 15-L04 | ⚪ | `npm audit` not run |
| `chk_box18/20` all-zero escape | 15-L03 | ⚪ BY-DESIGN per repo | not re-verified |
| FILED is a local declaration, not IRAS acceptance | 13-I01, 15-I01, 16-I03 | ❌ (accurate) | the demo FILED F5 carries a free-text "confirmation" |
| Assurance wording exceeds what is demonstrated | 16-L04 | ❌ OPEN | README still claims "Production/Stable" next to six NO-GO audits |

**Net:** every prior schema-layer finding I could execute against is closed or has been correctly narrowed. All 7 prior *deployment-layer* findings (JWT key, dev serving, shared Owner, throttle, cookies, provenance, keys) are **unchanged** since 2026-12-16. Of the 7 families, I re-verified 6 live and left the keys ⚪.

---

## 9. Limits, disclosures, and what would verify the rest
- **Not executed:** pytest 4292 / vitest 1316 / Playwright 86; ruff, mypy, tsc, eslint; `npm audit`/`pip-audit`; Docker; backup/restore; the `skills/code-review-and-audit` Python orchestrator. The sandbox has no project virtualenv or Docker. Where the skill's own protocol says to use native CLI fallbacks, I used them (`psql`, `pg_dump`, `diff`, `curl`/HTTP). **To verify:** `bash docker/run_z_sandbox_tests.sh` on a Docker host, plus `pytest`/`vitest` in a clean clone.
- **Not exercised live:** MFA enrolment/step-up/recovery, WebAuthn, GST filing/amending/settlement writes, invoice posting, InvoiceNow transmission, registration. These would create immutable records or alter the shared demo Owner. **To verify:** use a disposable org on a non-public stack.
- **Browser UI:** not driven (no headless browser). Accessibility beyond the SSR login markup, and UX, are unreviewed.
- **Cloudflare 1010:** the edge bans the default `Python-urllib` UA; probes used a descriptive `LedgerSG-E2E-Audit/1.0 (authorised-review)` UA. No other WAF control was bypassed.
- **Live side-effects:** two demo logins (session 1 left active — see the header note; session 2 was refreshed once and then logged out), 15 failed logins (14 against fictitious `@audit.invalid` addresses, 1 wrong-password on the demo account), no data writes.
- **Probe flaw disclosed:** my "refresh token as bearer" request in the scripted run was a no-op (it re-sent the access token), so **no claim is made** about whether refresh tokens are rejected as bearer credentials.
- **Documentation coverage:** primary docs are ~2 MB; I read sections, not every line (see §1 row 2).

---

## 10. Hand-off
- **Fixed by this review:** nothing (Mode C).
- **Verified:** schema fresh-boot on PG 17.12; no regression v1.2.76 → v1.2.81; journal/RLS/break-glass backstops; live JWT-key exposure; throttling, logout, dev-profile exposure; GST/ledger reconciliation.
- **Remains broken:** C01, H01, H02, M01–M05, L01–L06.
- **Suggested commit grouping for remediation:**
  1. secrets and profile (C01, H01);
  2. `fix(auth)` logout revocation + throttle (M01, M02);
  3. `fix(reporting)` dashboard turnover + `fix(gst)` deadlines (M03, M04) with RED-first tests;
  4. `feat(db)` rung v1.2.82: settlement reversal backstop + journal line-count backstop (M05, L01) with a fresh-boot proof;
  5. docs/traceability (L03, L04).
- **Local commit:** report added to the clone at `docs/Independent_Code_Review_Audit_Report_2026-12-18_4.md`, together with `docs/audit_probes_2026-12-18_4/` (the SQL probes), as one conventional commit. **Not pushed** (I04).

---

## Appendix A — Reproduction

```bash
# PG17 without root (Debian 12): fetch postgresql-17, postgresql-client-17 (pgdg12) and libpq5 .debs; dpkg -x into /tmp/pg17
export LD_LIBRARY_PATH=/tmp/pg17/usr/lib/x86_64-linux-gnu PATH=/tmp/pg17/usr/lib/postgresql/17/bin:$PATH
initdb -D /tmp/pg17data -U postgres --locale=C.UTF-8 -E UTF8 -A trust
pg_ctl -D /tmp/pg17data -o "-k /tmp/pg17run -p 55432 -c listen_addresses=''" -l /tmp/pg17.log -w start
createdb -h /tmp/pg17run -p 55432 -U postgres audit_fresh
psql -h /tmp/pg17run -p 55432 -U postgres -d audit_fresh -v ON_ERROR_STOP=1 \
     --set=app_password=x --set=owner_password=y -f apps/backend/database_schema.sql
# regression diff
git show 45bea035^:apps/backend/database_schema.sql > old.sql   # v1.2.76; load into audit_old, then:
pg_dump -s -x -O --no-comments audit_old > old.dump; pg_dump -s -x -O --no-comments audit_fresh > new.dump; diff old.dump new.dump
```
Probes: `docs/audit_probes_2026-12-18_4/probe1.sql`, `probe2.sql`. Replace `current_setting('probe.org')` with real org UUIDs (as I did for the second run) because the setting is session-local.

## Appendix B — Live API steps (no secrets)
`POST /api/v1/auth/login/` → `GET /api/v1/auth/organisations/` → org-scoped GETs (`accounts`, `gst/tax-codes`, `gst/returns` and `…/{id}/`, `journal-entries/trial-balance`, `reports/financial?report_type=…`, `reports/dashboard/{alerts,metrics}`, `invoicing/documents`) → `POST gst/calculate/` matrix → negative tests (§6.1 E7–E15) → `POST auth/refresh/` (cookie) → `POST auth/logout/` → `GET auth/me/` with the old access token.
