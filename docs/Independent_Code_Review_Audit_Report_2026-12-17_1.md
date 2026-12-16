# LedgerSG — Independent Code Review, Schema/MFA/GST Regression Audit, Prior-Audit Reconciliation & Live E2E Validation

| Field | Value |
|---|---|
| Report date | 2026-12-17 (evidence gathered 2026-12-16 22:00 – 2026-12-17 UTC) |
| Mode | **Mode C — audit/review.** No LedgerSG source, schema or test was modified. |
| Repository / HEAD reviewed | `https://github.com/nordeim/ledgersg` @ `84cc15ab` (1,246 commits; docs-only commits above `1eec42d0` / P235) |
| Schema reviewed | `apps/backend/database_schema.sql` **v1.2.76**, 10,855 lines (audited baseline in the prior reports: v1.2.68) |
| Live build under test | API `build_sha` = `a19e9a7e…` (P235 tree; the two later commits are docs/status only) |
| Live targets | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/` (API) |
| Skills applied | `code-review-and-audit` (native-CLI fallback protocol; its Python runner was not used, nothing was claimed from it), `security-and-hardening`, `verification-and-review-protocol` principles, `evidence-driven-testing` |
| **Release verdict** | **NO-GO for real credentials, customer data, statutory books or production filing on the public mirror.** One Critical finding was re-verified live this round. Substantial statutory/schema work (P226–P235) is real and verified at the DB level. |

> Engineering review. It is not legal advice, IRAS certification or a penetration test. Confidence labels: **Verified** (executed/observed this round), **Reasoned** (inferred from code, not executed), **Assumed**, **Unverifiable**. No password, token, cookie value or key is reproduced; the one credential used is the demo credential the requester supplied.

---

## 0. Executive summary

### 0.1 Findings by severity (this round, deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG11-C01 |
| High | 2 | LSG11-H01, LSG11-H02 |
| Medium | 8 | LSG11-M01 … M08 (**three are new this round**: M01, M02, M03) |
| Low | 7 | LSG11-L01 … L07 (**five are new**) |
| Informational | 4 | LSG11-I01 … I04 |
| **Total** | **22** | |

### 0.2 Headlines

1. **The Critical key-compromise finding is still open and was re-verified live.** The HS256 signature on an access token issued to me by the live API validates against the signing key that is published in the repository (`docker/` runner/compose/docs). Anyone who reads the repo can mint a token for any user UUID. I checked this only against my own token. I did not forge a token for any other identity.
2. **Schema regression check: no regression found in v1.2.69 → v1.2.76.** I scanned the removed lines of all nine schema commits. I fresh-loaded v1.2.76 into a scratch PostgreSQL and ran 15 behavioural probes. All the P224–P235 statutory controls I exercised held (see §3).
3. **Three new DB-integrity gaps were found by execution** (§2): the balance trigger checks only `base_*` columns; `journal.entry.entry_date` is not tied to its fiscal period; `posting_txid` is client-writable at INSERT. The first two are the more material.
4. **One new reporting defect (Reasoned):** the P&L and Balance Sheet still sum transaction-currency `debit`/`credit` but label the result in base currency. P98 fixed this only for the trial balance.
5. **Prior-round reconciliation:** of 19 distinct prior finding rows re-checked (plus one group of Low/Informational rows not re-verified), **5 are closed**, **4 are partially closed** and **10 remain open** (§5). The open rows are mostly deployment and identity posture (published key, dev profile, shared Owner, dev envelope keys, throttling) plus UEN, settlement evidence, the `chk_box18/20` escape clause, the token TTL and the health disclosure. The code-level schema Mediums from the previous round (`fiscal_year_id`, F7 supersession, rate mutability, dashboard period) are closed.
6. **The live demo is functionally healthy and enforces several IRAS rules correctly** (§4): GST rounding, the full-tax-invoice customer-address rule above S$1,000, the F5 frequency-pattern lock, no filing of an open period, box-override evidence, and tax-rate immutability.

---

## 1. Verification and honesty ledger

### 1.1 What I executed (Verified)

| # | Activity | Method | Result |
|---|---|---|---|
| 1 | Clone repo; read `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, the three prior reports and the five `docker/` documents | `git clone`; head/section/grep reads | The corpus is ~2 MB. I read the executive/architecture/security sections and the finding-bearing sections in full, and used targeted greps for the rest. I did **not** read all 2 MB line by line. |
| 2 | Schema history scan | `git show -U0` over the 9 schema commits since v1.2.68, removed-lines only | 9 commits examined, 0 unexplained removals (§3.1) |
| 3 | Fresh load of v1.2.76 | `psql -f` into a scratch DB on **PostgreSQL 15.19** | 1 error (the intentional PG ≥ 16 guard); everything else loaded (see LSG11-L05) |
| 4 | Catalog census | SQL on the loaded DB | §3.2 |
| 5 | 15 behavioural DB probes as `ledgersg_app` | `SET ROLE`; scripted in two SQL files | §3.3 |
| 6 | Live edge probes | `curl` and a Python client | §4.1 |
| 7 | Live authenticated E2E (read paths on the demo org; write paths on a **scratch org I created**) | Python client against the public API | §4.2–4.4 |
| 8 | JWT signing-key check | Local HMAC recomputation over **my own** token vs. keys published in the repo | **Match** (LSG11-C01) |
| 9 | MFA / GST / reporting source review | Direct reading of `mfa_service.py` (1,090 lines), `return_service.py` seams, `reporting/views.py`, `journal_service.py` | §6, §7 |

### 1.2 What I did **not** do (Unverifiable or not performed here)

- **I did not run the repository's own test suites.** The claimed 4,117 pytest, 1,314 vitest, 86 e2e, mypy ratchet and `rls_smoke` results are the repository's own claims. I neither confirmed nor refuted them. Reproduce with `bash docker/run_z_sandbox_tests.sh` on a Docker host.
- I had no Docker host and no PostgreSQL 16/17. The schema was loaded on **PG 15.19**. A PG16-only construct could behave differently, but the load produced no other error.
- **MFA enrolment and step-up were not exercised live.** Enabling MFA on the shared demo Owner would lock out other users, and earlier reports recorded an MFA-enrolment lockout incident. MFA findings come from source review only.
- I could not file or amend a live return. The period is still open, and the platform correctly refuses. F7, F8, payment and amendment paths were reviewed at schema/source level and by the DB probes. The API was not driven through them.
- GitHub branch protection cannot be read without admin rights (Unverifiable).
- Prior-report **Low/Informational rows not named in §5 were not individually re-verified.**

### 1.3 Residue left on the live mirror (mine, all labelled)

- Organisation `ZZ-AUDIT-SCRATCH-20261217 Pte Ltd` (`1665c5a7-…`), containing 1 contact, 5 draft invoices, 1 approved invoice and 1 F5 return. It was soft-deactivated (`DELETE` → 204, then `is_active:false`). The rows remain.
- Organisation `ZZ-AUDIT-UEN-PROBE` (`601a71d9-…`), soft-deactivated, **UEN `209999999Z` is still reserved by it** (a live consequence of LSG11-M04).
- Roughly 25 refresh sessions on `demo@ledgersg.sg` from repeated logins. The demo org itself was only read.
- 14 failed logins for a non-existent address (`nobody-audit@example.invalid`).

Because the mirror is reseeded by the runner, this residue should disappear on the next refresh.

---

## 2. Findings — ordered by severity

### Critical

#### LSG11-C01 — Live JWTs are signed with a key published in the repository *(carried; now re-Verified live)*
- **Location:** `docker/run_z_sandbox_tests.sh`, `docker/docker-compose-z-dev-sandbox.yml` (`x-dev-env` → `SECRET_KEY`), `docker/z_sandbox_last_refresh_summary.md` / `README.md` (the value is printed in prose), `config/settings/base.py:350` (`SIMPLE_JWT.SIGNING_KEY = SECRET_KEY`).
- **Evidence (Verified):** `POST /api/v1/auth/login/` returned an HS256 access token (`alg=HS256`, `typ=JWT`, payload keys `user_id, sid, jti, default_org_id, default_org_name, iat, exp`). Recomputing HMAC-SHA256 over `header.payload` with the key string published in `docker/` reproduced the token signature exactly. The two Django-settings literals (`development.py` / `testing.py`) did **not** match, so that earlier fallback is retired. The compose/runner key is the effective one.
- **Impact:** Anyone who can read the public repo and knows or guesses a user UUID can mint accepted access tokens, for every tenant on the mirror. The only remaining gates are membership and session checks. `sid` / `jti` are claims the forger chooses.
- **Severity:** Critical. Blocks release.
- **Fix:** Inject a high-entropy key that is not in the repo (secret manager or untracked `.env`). Remove the literal from docs, scripts and `z_sandbox_last_refresh_summary.md`. Add a boot assertion that refuses to start if the effective signing key equals any value in a published-candidates list. Revoke all sessions after rotation. Longer term, use asymmetric signing (RS/EdDSA).
- **Acceptance evidence:** A token signed with the old key gets 401; the key fingerprint differs from every published candidate; a regression test pins the assertion.
- **Confidence:** Verified.

### High

#### LSG11-H01 — The internet-facing tunnel serves the development profile *(carried; Verified)*
- **Evidence:**
  - `GET /nonexistent-xyz/` returns Django's technical 404 page containing `DEBUG = True` and the URLconf listing. Unknown `/api/v1/…` routes return that HTML page, not the JSON error envelope.
  - `/admin/login/` returns **200**. Admin is enabled in the development profile; production gates it with `ENABLE_ADMIN`.
  - `GET http://ledgersg-api.jesspete.shop/health/` (plain HTTP) returns **200 with content**. There is no redirect to HTTPS at the edge, although HSTS is set on the web host.
  - The web CSP is `script-src 'self' 'unsafe-eval' 'unsafe-inline'` (dev profile); the API CSP is **report-only**.
  - The `refresh_token` cookie is `HttpOnly; SameSite=Lax; Path=/api/v1/auth/` but has **no `Secure` flag**. The `session_hint` cookie has no `Secure` flag either (the source ties both to `not DEBUG`).
  - Access-token TTL is 3,600 s (the development TTL).
- **Impact:** Disclosure of internals, an extra password-reset and session attack surface, tokens or cookies sent in clear on any plain-HTTP request, and a longer credential-theft window.
- **Fix:** Cloudflare Access in front of both hostnames for a demo. For anything real: production Django (Gunicorn), a Next production build, "Always Use HTTPS", `ENABLE_ADMIN` off, enforcing CSP, Secure cookies, production throttles.
- **Confidence:** Verified.

#### LSG11-H02 — The shared Owner credential is published, valid and MFA-less *(carried; Verified)*
- **Evidence:** `demo@ledgersg.sg` / the published password logs in. The role is **Owner** (`can_manage_org`, `can_manage_users`, …). `GET /auth/mfa/` → `{"enabled": false}`. The account and org are re-created on every runner refresh (`created_at` is today).
- **Impact:** Any reader of the repo has Owner on the shared org, can invalidate other reviewers' evidence, and can mutate statutory records. Because the account has no factor, the 14-day enrolment grace (LSG11-M05) keeps privileged seams open.
- **Fix:** Per-reviewer disposable identities, or a read-only Viewer on the public mirror. Remove the password from the docs.
- **Confidence:** Verified. Whether publication is an accepted risk is the owner's call. Acceptance does not remediate the finding.

### Medium

#### LSG11-M01 — P&L, Balance Sheet and `get_account_balance` still aggregate transaction-currency columns *(NEW; Reasoned)*
- **Location:** `apps/reporting/views.py` `_get_profit_loss` (≈L208–214), `_get_balance_sheet` (≈L262–298); `apps/journal/services/journal_service.py:922` (`get_account_balance`, used by `journal/views.py:271`).
- **Evidence:** These paths do `Sum(F("credit") - F("debit"))` and then label the result with `Organisation.base_currency`. The comment at `journal_service.py` ≈L945 documents that P98/M-04 fixed exactly this defect for `get_trial_balance` (now `base_debit`/`base_credit`), and states "the pre-P98 sums … mixed TRANSACTION-currency amounts". `coa/services.py`, `calculation_service.py` and the DB balance function use `base_*`. The sibling reports were never aligned.
- **Impact:** Once any foreign-currency document is posted (P82 FX basis), the P&L, Balance Sheet and per-account balance add raw USD/EUR amounts to SGD and call the total SGD. The Balance Sheet "balanced" flag can then be wrong in either direction. The statutory GST boxes are unaffected (they use `base_*`), so the financial statements would disagree with the F5.
- **Severity:** Medium, because it is a wrong-figure defect in a common report once FX is used. Pure-SGD books are byte-identical.
- **Fix:** Switch the four aggregates to `base_debit`/`base_credit`. Add an FX regression test: a USD invoice at 1.35 must show the SGD base in P&L, BS and the account balance.
- **Confidence:** Reasoned (source-traced; the schema probe confirmed `debit` and `base_debit` are independent columns). I did not drive an FX document through the live API.

#### LSG11-M02 — The DB double-entry trigger validates only `base_debit`/`base_credit`, and nothing ties them to `debit`/`credit` *(NEW; Verified by execution)*
- **Location:** `journal.validate_balance()` (schema ≈L2136) and `journal.line` (`base_debit`/`base_credit` default 0; constraints only `chk_base_debit_xor_credit`, `chk_debit_xor_credit`, `chk_exchange_rate_positive`).
- **Evidence (scratch DB, as `ledgersg_app`):**
  - A journal entry with one line `debit=50, credit=0` inserted without `base_*` **committed**. Totals read 50.0000 vs 0.0000. The trigger saw 0 = 0.
  - A balanced entry of 100/100 passed (the control case).
- **Impact:** The headline claim "double-entry integrity enforced via triggers" holds only if the application populates `base_*` correctly. The service layer does (live probe: an unbalanced API post was refused with 400). A future code path, a data-fix script, an import, or a direct SQL writer with `ledgersg_app` can commit a one-sided ledger in the transaction-currency dimension, or set `base_*` to a value that does not equal `debit × exchange_rate`. The `debit`/`credit` columns still feed the P&L and BS (LSG11-M01).
- **Fix:** Extend `validate_balance` to also check `SUM(debit) = SUM(credit)` per currency, and add a CHECK or trigger `base_debit = round(debit × exchange_rate, 4)` (±rounding line policy). Alternatively make `base_*` GENERATED/derived. Add a schema regression test.
- **Confidence:** Verified (DB level). App-level exposure: Reasoned.

#### LSG11-M03 — No DB constraint ties `journal.entry.entry_date` to its fiscal period *(NEW; Verified by execution)*
- **Evidence:** On the scratch DB an entry dated **2027-06-05** was inserted against fiscal period `2026-01-01..2026-01-31` / FY2026 (`INSERT 0 1`, rolled back). The P226 compound FKs (`fk_entry_period_year`, `fk_entry_fiscal_period_org`, `fk_entry_fiscal_year_org`) correctly bind period ↔ year ↔ org, but not the **date**. The live API does refuse dates with no open period (400 "No open fiscal period found for date 2031-01-01" and "…1999-01-01"), so the app resolves the period by date correctly.
- **Impact:** The ledger invariant "entry belongs to the period that contains its date" depends entirely on the service layer. A bug or direct writer can post into a closed or locked period under a different date, which is a period-close and audit concern (SFRS/Companies Act record-keeping, GST period locks key on `entry_date`).
- **Fix:** Add a BEFORE INSERT trigger (or an exclusion-style check via a lookup) asserting `entry_date BETWEEN fp.start_date AND fp.end_date` for the referenced period. Pin it with a probe test.
- **Confidence:** Verified.

#### LSG11-M04 — UEN is globally reserved on an unverified claim and acts as an existence oracle *(carried; Verified live)*
- **Evidence:** `POST /organisations/` with the demo org's UEN → `400 "An organisation with this UEN already exists."`; with a fresh UEN → `201`. The deactivated probe org **still holds** its UEN.
- **Impact:** Anyone can squat a competitor's UEN or enumerate which UENs have tenants. The claim is not verified against ACRA/Corppass.
- **Fix:** Separate "claimed" from "verified" UEN. Reserve globally only after verification. Return a neutral, rate-limited response. Release the UEN on org deactivation.

#### LSG11-M05 — Filing governance: a factor-less privileged actor passes every step-up seam inside the enrolment window *(carried; Reasoned + Verified precondition)*
- **Evidence:** `require_step_up` → `_gate_privileged_enrolment` returns without refusal while `mfa_enrolment_deadline > now` (14-day window). The demo Owner has no factor (Verified). Four-eyes filing is enforced only when the org policy is on or ≥ 2 filing-capable members exist (`file_return`).
- **Impact:** A new org's sole Owner can review and file F5/F7/F8 with no second control for 14 days from enrolment (and every reseed restarts the window). That is a self-attestation of a statutory return.
- **Fix:** Default `require_four_eyes_filing` and privileged-MFA to on for GST-registered orgs. Make the grace non-renewable. Show the policy posture in the filing response.
- **Confidence:** Reasoned (the filing path was not reachable live).

#### LSG11-M06 — Login IP throttling does not engage *(carried; Verified behaviour, cause Reasoned)*
- **Evidence:** 14 consecutive failed logins for a non-existent identity all returned `401`; no `429`. The development profile carries elevated throttles. Per-account lockout is a separate, per-user control that I did not test, to avoid locking the shared demo account.
- **Impact:** Unthrottled credential stuffing and password spraying against a public host. A spray across many emails never triggers a per-account lock.
- **Fix:** Production throttle profile; confirm `TRUSTED_PROXIES` / `X-Forwarded-For` handling so the limiter keys on the real client IP behind Cloudflare. A regression test with a proxy header.

#### LSG11-M07 — The public profile fixes the MFA and AP envelope keys in source *(carried; Verified at source)*
- **Evidence:** `config/settings/development.py` lines 34/37 define `AP_ENCRYPTION_KEY` / `MFA_ENCRYPTION_KEY` as base64 literals ("dev-only-throwaway…"). The live stack runs the development profile (see H01).
- **Impact:** Any TOTP seed or AP credential stored on the mirror is decryptable by anyone with a DB dump or backup.
- **Fix:** Inject non-public keys on any externally reachable profile. Add the same boot assertion as for C01. Re-enrol devices after exposure.

#### LSG11-M08 — GST settlement evidence is one-shot and unreconciled *(carried; Reasoned)*
- **Evidence:** `pay_return` is guarded by `paid_at IS NULL` (a conditional write); a second payment is a typed refusal. There is no allocation ledger, partial payment, overpayment or refund state.
- **Impact:** IRAS payments can be part-paid, corrected or refunded. A one-shot field cannot represent them.
- **Fix:** Append-only settlement allocations with idempotency keys and outstanding/overpaid/refund states, kept separate from the statutory amounts.

### Low

| ID | Finding | Evidence / fix | Confidence |
|---|---|---|---|
| LSG11-L01 *(new)* | `journal.entry.posting_txid` is client-writable at INSERT. | A row inserted with `posting_txid=1` was stored as given. The P227 immutability trigger stops later change, and the seal correctly refused a later-transaction line insert on a real entry (probe T4). Impact is narrow: only the inserting session's own entry can carry a forged lineage. Fix: a BEFORE INSERT trigger forcing `NEW.posting_txid := txid_current()`. | Verified |
| LSG11-L02 *(new)* | `PATCH /gst/tax-codes/{id}/` on a seeded code returns **200** for `f5_supply_box` / `f5_tax_box` changes but silently ignores them. The `name` of the current SR row **is** editable. | Rate edits are properly refused (`statutory_field_immutable`, 400). The box mapping is unchanged (mapping not mutable). The silent 200 is a false success, so return 400 like `rate`. Lock `name` for statutory codes (`is_system` was `False` on the current SR row while 29/37 rows are system). | Verified |
| LSG11-L03 *(new)* | `GET /auth/sessions/` flags no session `is_current` (all `false`, including the one just created). | A current-session indicator is used for revoke-others UX. Fix the sid comparison. | Verified |
| LSG11-L04 *(new)* | Input handling polish: `?limit=abc` is silently ignored (200); unknown API routes return an HTML page instead of the JSON error envelope. | Return 400 for non-numeric `limit`. Add a JSON 404 handler under `/api/`. | Verified |
| LSG11-L05 *(new)* | The PG ≥ 16 version guard raises an error but the script continues under a plain `psql -f`. | On PG 15.19 only that one error appeared, and the load completed. Add `\set ON_ERROR_STOP on` or an explicit `\quit` after the guard. | Verified |
| LSG11-L06 *(carried)* | `chk_box18_net` / `chk_box20_total` keep an escape clause (`box18=0 AND box20=0 AND box19=0`) that lets a non-DRAFT return carry zero boxes. | Present on the v1.2.76 load. Impact is bounded because box 8 / box 13 have their own checks and the filing gate recomputes. Tighten or document. | Verified |
| LSG11-L07 *(carried)* | Commits are unsigned (20 of the last 20 are `N`). Branch protection is Unverifiable. | Require PR review, required checks and signed commits/tags. | Verified (signing); Unverifiable (protection) |

### Informational

- **I01 — Health discloses the full git SHA** (`build_sha`) and a static `version: "1.0.0"` to unauthenticated callers. Useful for provenance, so consider token-gating it. The repo already has a `HEALTH_DETAIL_TOKEN` knob.
- **I02 — Documentation drift remains.** `AGENTS.md` says its header "no longer carries a per-wave status note" but lines 1–~530 are still P82–P89 per-wave notes. The PAD says "33 Tables + 1 View"; the fresh load shows **41** base tables in the 7 domain schemas (core 20, coa 3, gst 7, journal 2, invoicing 4, banking 4, audit 1). Commit messages run to several kilobytes. The review burden is real; generate headers from `scripts/status_manifest.json` and cap commit subjects.
- **I03 — Edge bot protection:** Cloudflare returned 403 to the default Python user-agent and allowed a browser-like UA. This is a positive control, noted so other automated reviewers are not surprised.
- **I04 — Repository claims not re-executed** (see §1.2): pytest/vitest/e2e/mypy numbers and `rls_smoke 17/17`.

---

## 3. Schema regression assessment (the most critical component)

### 3.1 History scan — removed lines only, nine commits v1.2.69 → v1.2.76

| Commit | Rung | Removed content | Assessment |
|---|---|---|---|
| `1f2d3ab7` P226 | 1.2.69 | `v_box13_gl_variance := v_box13 - v_box13_document_basis;` | Replaced by the out-of-scope-aware formula in the next rung; not a control loss. |
| `1fadac42` P227 | 1.2.70 | the timestamp `seal_line_insert()` body + trigger; `AND tc.is_output = TRUE`; the OOS variance term | The timestamp seal is **replaced** by the `posting_txid` seal (verified working, T4). The commit message reports a "fresh-load seal clobber CRITICAL" fix, and on the fresh v1.2.76 load the trigger is present and effective. |
| `05f4ebb3` P228 | 1.2.71 | four `(v_box1 - v_rc_value)` expressions | Reverse-charge dead-term removal and a stored OOS column; the formulas were rewritten, not dropped. Reasoned from diff and the GST engine tests the repo reports. |
| `f9b70b44` P229 | 1.2.72 | `email_verified_at` line reflowed | An access-revocation cutoff column was added; it is additive. |
| `ba414cec` P230 | 1.2.72 | none | Application seam only. |
| `f8fb0cd6` P231 | 1.2.73 | `UNIQUE(org_id, return_type, period_start, period_end)` | **Replaced** by two partial unique indexes: `uq_gst_return_f5_f8_period` (F5/F8) and `uq_gst_return_f7_active` (one active F7 per period; FILED/AMENDED/EXPIRED F7s may accumulate). This is the intended supersession design. See the note below. |
| `bd2253ed` P232 | 1.2.74 | the old status CHECK and one comment | The CHECK was widened to add `EXPIRED`. The old list remains a subset. |
| `2b621f62` P233 | 1.2.75 | `NEW.notes LIKE (OLD.notes \|\| '%')` ×2 | **A bug fix, not a regression:** `LIKE` treated `%` and `_` in the old notes as wildcards. It is replaced with an exact `left(NEW.notes, length(OLD.notes)) IS NOT DISTINCT FROM OLD.notes` prefix test. Edge: if both notes are NULL the append clause is false, so a no-op write is refused. That is acceptable (fail-closed). |
| `1eec42d0` P235 | 1.2.76 | none (additions only) | The EXPIRED tombstone UPDATE/DELETE backstop. |

*Note on P231.* The new self-FK `fk_gst_return_source_return … ON DELETE SET NULL` is harmless today because the immutability trigger refuses any delete of a FILED/AMENDED/EXPIRED row. If that trigger were ever relaxed, a `SET NULL` cascade would silently erase lineage. Consider `ON DELETE RESTRICT`.

### 3.2 Catalog census on the fresh v1.2.76 load (Verified)

| Check | Result |
|---|---|
| Domain tables with an `org_id` column but **no RLS** | **0** |
| RLS-enabled domain tables without `FORCE ROW LEVEL SECURITY` | **0** |
| `SECURITY DEFINER` functions in domain schemas | 8 |
| …of which `EXECUTE`-able by PUBLIC | **0** (closes prior LSG9-L01) |
| …of which without a pinned `search_path` | **0** |
| Float/double columns in domain schemas | **0** |
| `ledgersg_owner`/`ledgersg_app` roles | non-superuser, no `BYPASSRLS` |
| New compound FKs on `journal.entry` | `fk_entry_fiscal_year_org`, `fk_entry_fiscal_period_org`, `fk_entry_period_year` present |

### 3.3 Behavioural probes (Verified, scratch DB, `SET ROLE ledgersg_app`)

| # | Probe | Expected | Observed |
|---|---|---|---|
| T1 | App role, no `app.current_org_id` | 0 rows | 0 rows |
| T1b/c | Org A context reads own rows; inserts an Org B row | 2 rows; RLS violation | 2 rows; `new row violates row-level security policy` |
| T2 | Balanced entry in its own transaction | commit | committed |
| T4 | Add lines to a posted entry in a **later** transaction | refuse | refused (`posted in a different transaction`) |
| T6 | UPDATE posted entry (`narration`, `posting_txid`) | refuse | refused ("immutable … create a reversal") |
| T7 | DELETE posted line / entry | refuse | refused (lines: trigger; entry: `permission denied`) |
| T8 | Org A entry referencing Org B fiscal year and period | refuse | refused by `fk_entry_fiscal_year_org` |
| T9 | UPDATE/DELETE `audit.event_log` as app role | refuse | `permission denied` |
| T11 | UPDATE an EXPIRED tombstone | refuse | refused (P235 arm) |
| T12 | DELETE an EXPIRED tombstone | refuse | refused (revision-history message) |
| T13 | Rewrite a FILED box | refuse | refused (statutory record) |
| T14 | DELETE a FILED return | refuse | refused |
| T15 | Overlapping F5 period | refuse | refused by `GST-P201` |
| **T3** | One-sided entry written without `base_*` | refuse | **committed** → LSG11-M02 |
| **T10** | Entry dated outside its period | refuse | **accepted** → LSG11-M03 |
| **T5** | Forged `posting_txid` at INSERT | refuse/override | **stored as supplied** → LSG11-L01 |

**Determination:** no regression in the P226–P235 waves. The three gaps are pre-existing design gaps that the seal and balance doctrines do not cover.

---

## 4. Live real-world E2E

### 4.1 Edge and transport (unauthenticated)

| Probe | Result |
|---|---|
| `GET /health/`, `/api/v1/health/` | 200, `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"a19e9a7e…"}` |
| Plain-HTTP `/health/` | **200** (no HTTPS redirect) → H01 |
| API response headers | `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, COOP; the CSP is **report-only**. |
| Web `/` | 307 → `/dashboard`; HSTS `max-age=31536000; includeSubDomains; preload`; CSP carries `unsafe-eval`/`unsafe-inline` (dev) |
| `/admin/login/` | **200** → H01 |
| Unknown path | Django debug 404 (`DEBUG = True`) → H01 |
| No token / malformed token on `/auth/me/` | 401 with the JSON envelope / 401 `token_not_valid` |
| Default Python UA | 403 from Cloudflare (browser-like UA accepted) |

### 4.2 Authenticated demo-org scenarios (read-only)

Org `Ledger Demo Pte Ltd` (GST-registered, monthly, SGD), Owner role.

| Scenario | Result |
|---|---|
| Login | 200 in ~1 s. Tokens in the body; a refresh cookie (`HttpOnly`, `Path=/api/v1/auth/`, 30 d) and a hint cookie; no `Secure` flag (H01). |
| `/auth/me/`, `/auth/organisations/`, sessions, MFA status | 200; `mfa.enabled=false`. |
| IDOR probe: a **membership id** used as an org id | 403 `unauthorized_org_access` on every route. The tenant guard holds. |
| Org detail/summary/settings/members/roles/fiscal-years | 200 (FY2026 open) |
| Accounts 65, contacts 1, documents 12, journal entries 12, tax codes 37, trial balance 3 | 200 |
| Invoicing summary | `total_outstanding 1417.00`, 11 invoices + 1 credit note, all APPROVED (prior A3-M01 closed). |
| Dashboard metrics | `current_gst_period` = 2026-12-01..31, due 2027-01-31, 45 days (the dynamic MONTHLY period; prior LSG10-M06 closed) |
| `banking/accounts/` | 404 (route is not mounted under that name; I did not pursue it) |

### 4.3 Scratch-org write scenarios

| Scenario | Result |
|---|---|
| Create org (minimal body) | 201; QUARTERLY default; the seeded tax codes 37 rows with rate history (7% → 8% → 9% from 2024-01-01) |
| Register for GST | 200 |
| Contact name containing `<script>…` | 201; stored verbatim and returned as JSON (output encoding is the client's job; React escapes by default). |
| SR invoice 1,000.00 on 2026-12-10 | 201; `gst_total 90.0000`, `total_incl 1090.0000` |
| SR 33.33 | `gst 3.00` (2.9997 → 3.00), correct 2-dp rounding |
| SR 0.05 | `gst 0.00` (0.0045 → 0.00) |
| Approve SR invoice > S$1,000 with no customer address | **400**: "A full tax invoice … above S$1,000 requires the customer's address" — an IRAS tax-invoice particular, correctly enforced. |
| Same after adding an address | 200; document numbered `INV-…` |
| Approve ZR invoice | 200 → journal entry Dr 1200 / Cr 4000 (500.00 each) |
| Negative qty / 5-dp price / > 19-digit price / bad tax-code UUID / bad date / no lines / empty body | 400/404 typed envelopes, with no 500s |
| Journal debits ≠ credits (100.00 vs 99.99) | 400 `Debits (100.0000) must equal credits (99.9900)` |
| Post to a header account | 400 (header accounts are not postable) |
| Entry dated 2031-01-01 / 1999-01-01 | 400 `No open fiscal period found` |
| Create F5 as MONTHLY on a QUARTERLY org | 400 `filing_frequency_conflict` (one accounting-period pattern per registrant) |
| Create F5 QUARTERLY 2026-10-01 | 201; due **2027-01-31** (1 month after period end, correct) |
| Compute F5 | 200 COMPUTED; Box 2 = 500.00, Box 4 = 500.00, Box 13 = 500.00. The DRAFT SR invoice is correctly **excluded** from the boxes. |
| Review F5 | 200 REVIEWED |
| Approve an SR invoice after review | The REVIEWED snapshot keeps its old boxes (`box1 0`, `box6 0`). A plain recompute is refused (needs `force_recalculate`). At filing the P145 `computed_at` staleness gate is supposed to refuse; **Reasoned**, because the period is open and I could not file. |
| File while the period is open | **400**: "first fileable day is 2027-01-01" |
| File with box overrides and no 10-char reason | **400** evidence requirement |
| PATCH SR `rate` | 400 `statutory_field_immutable` (prior LSG10-M01 closed for the rate) |
| `create-f8` without a deregistration date | 400, with the remedy named. The route is publicly reachable (prior LSG9-M04 route closed). |
| UEN of the demo org / a fresh UEN | 400 "already exists" / 201 → M04 |
| 14 wrong logins | 14 × 401, no 429 → M06 |
| `?search=' OR 1=1--` | 200, 0 rows (parameterised; no injection) |

### 4.4 Not exercised live

MFA enrolment/step-up/recovery, WebAuthn, F7 request/expiry, F8 filing, GST payment, amendment, FX documents, Peppol, bank import, PDPA export, role grants. They were reviewed at source/schema level (§6, §7) but not driven.

---

## 5. Prior-audit resolution matrix

Reports reconciled: `Independent_Code_Review_Audit_Report_2026-12-16_1.md` (LSG9, 17 rows), `_2.md` (LSG10, Round 12) and `_3.md` (LSG9 carry-forward set). The three overlap heavily; rows are deduplicated by root cause. Status key: **CLOSED** (verified fixed), **PARTIAL**, **OPEN**, **NR** (not re-verified).

| Prior ID(s) | Subject | Status now | Evidence |
|---|---|---|---|
| R1 C01 / R2 C01 / R3 C01 | JWT signed with a published key | **OPEN** | Live signature match (LSG11-C01). The two settings-file literals are retired (no match). |
| R1 H01 / R2 H01 / R3 H01 | Dev serving on the public tunnel | **OPEN** | DEBUG 404, `/admin/` 200, plain HTTP 200, cookies without Secure |
| R1 H02 / R2 H02 / R3 H02 | Published shared Owner, MFA off | **OPEN** | Login works; `mfa.enabled=false` |
| R1 M01 / R2 M02 | `fiscal_year_id` tenant-blind; year/period mismatch | **CLOSED** | Compound FKs present; T8 refused |
| R1 M02 / R2 M03 | The P224 timestamp seal is bypassable by interleaving | **PARTIAL** | The seal is now `posting_txid`-based and refuses later-tx inserts (T4). Residual: forged value at INSERT (L01). The two new gaps (M02, M03 above) are adjacent. |
| R1 M03 / R3 M01 | F7 supersession, lineage, 14-day expiry | **CLOSED** (schema/source) | `source_return_id`, `requested_at`, `revision_no`, `uq_gst_return_f7_active`, the EXPIRED tombstone with a DB backstop (T11/T12). Live F7 not driven. |
| R1 M04 / R3 M02–M03 | F8 unreachable; completeness | **PARTIAL** | `returns/create-f8/` is routed and gated (live 400 with the remedy). Completeness and OMV/going-concern validation not driven. |
| R1 M05 / R3 M04 | One-shot GST settlement | **OPEN** | `paid_at IS NULL` one-shot (M08) |
| R1 M06 / R3 M05 | UEN squatting and oracle | **OPEN** | Verified live (M04) |
| R1 M07 / R2 M05 / R3 M06 | Sole-filer self-attestation; privileged MFA optional | **PARTIAL** | The seam gates and the four-eyes policy exist and scale to ≥ 2 filers. The default remains permissive (M05). |
| R1 M08 / R2 M08 / R3 M07 | Dev MFA/AP keys fixed in source | **OPEN** | `development.py` L34/L37 |
| R2 M01 | Statutory GST rate/box mapping editable in place | **CLOSED** (residual L02) | `rate` refused with 400; box mapping unchanged. A 200 no-op and an editable `name` remain. |
| R2 M04 | Login IP rate limit not engaging | **OPEN** | 14 × 401, no 429 (M06) |
| R2 M06 | Dashboard GST period/due date hard-coded | **CLOSED** | Monthly demo → Dec-2026; quarterly scratch → Q4 with the correct due date |
| R1 L01 | Seven SECURITY DEFINER with PUBLIC EXECUTE | **CLOSED** | Census: 0 of 8 PUBLIC-executable |
| R1 L03 / R3 L04 | Status/assurance wording drift | **PARTIAL** | Manifest pinning exists; AGENTS header and the table count still drift (I02) |
| R3 L03 | `chk_box18/20` escape clause | **OPEN** | Constraint text unchanged (L06) |
| R3 L01 / R1 H01 residual | Access-token TTL after MFA arm | **OPEN** | 3,600 s observed (dev TTL) |
| R1 I02 | Health exposes full build provenance | **OPEN** | I01 |
| R1 L02, L04 / R3 L02, I01–I03 / R2 Lows | Runner output truncation, branch protection, notification inertness, other Lows | **NR / Unverifiable** | Commit signing re-checked (unsigned). The rest were not re-verified. |

**Tally (rows in the table above):** CLOSED 5 (fiscal-year tenant FK; F7 supersession; rate/box-mapping mutability; dashboard period; SECURITY DEFINER PUBLIC execute), PARTIAL 4 (seal lineage; F8; governance; status drift), OPEN 10 (C01, H01, H02, settlement, UEN, dev envelope keys, login throttling, `chk_box18/20`, token TTL, health provenance), plus 1 not-re-verified group.

**Interpretation.** The code-level statutory and schema rows were largely worked off in P226–P235. What is still open is mostly a deployment and identity posture (published key, dev profile, shared Owner credential, dev envelope keys, throttling). Those are exactly the rows a Cloudflare Access gate plus a correct secret injection would remove. No amount of schema work closes them.

---

## 6. MFA assessment (source review; not exercised live)

**Strong controls observed in `mfa_service.py` (1,090 lines):**
- TOTP verification compares the encoded bytes with `hmac.compare_digest`, over a ±1-step window. It does not raise on non-ASCII input (an earlier AUD-07 crash is closed).
- Anti-replay is an atomic conditional UPDATE (`last_used_counter IS NULL OR < matched`) inside the write, so two concurrent submissions of the same code cannot both succeed.
- A lock ladder with a cumulative cap; a success resets the whole ladder.
- Twelve scope-bound step-up windows (`filing`, `gst_amend`, `gst_payment`, `payments`, `exports`, `role_grants`, `mfa_deactivate`, `passkey_removal`, `org_deactivation`, `gst_registration`, `gst_settings`, `bank_details`). The window is session-lineage-bound (`mfa_step_up_sid`), and a sid-less caller fails closed. An unregistered scope raises `ValueError` rather than passing.
- WebAuthn is a second factor with its own service. The `WEBAUTHN_RATELIMIT_IP/USER` knobs are now live env settings (P234).

**Residuals:**
1. **Grace window (M05):** a factor-less privileged actor passes every seam for up to 14 days.
2. **Dev envelope keys (M07):** the stored seeds on the mirror are decryptable.
3. **Access-token lifetime** is 1 h in development. A stolen token outlives a step-up window.
4. A future-step TOTP match (+1) pins `last_used_counter` ahead of the clock, which briefly rejects the user's own current code. That is standard TOTP behaviour, noted only for support runbooks.
5. Live behaviour (lockout counters, recovery codes, step-up TTL) was **not** tested, because of the shared-account risk.

**Regression verdict for MFA in P226–P235:** none observed in the schema diffs (no MFA table removals) or in the source read. Not run against the repo's MFA tests.

---

## 7. GST and regulatory assessment

| Area | Observation | Status |
|---|---|---|
| Rates | Seeded 9 % (from 2024-01-01), 8 % (2023), 7 % (pre-2023) with effective dates; documents on a date with no effective row are refused | Aligned (Verified) |
| Rounding | Line GST rounds to 2 dp (2.9997 → 3.00; 0.0045 → 0.00) | Verified |
| Tax invoice particulars | Full tax invoice above S$1,000 requires the customer's address; simplified invoices at or below | Aligned (Verified) |
| F5 boxes | Server-derived. Draft documents excluded. Box 13 reconciled to GL with a stored out-of-scope column (P228). | Verified (boxes), Reasoned (GL variance) |
| Filing guards | An open period cannot be filed; override boxes need a ≥ 10-char reason; a reviewer ≠ filer rule under four-eyes policy; a computed-at staleness gate | Verified (first two); Reasoned (others) |
| Filing frequency | One accounting-period pattern per registrant | Verified |
| F5 immutability | A FILED row is rewrite- and delete-proof; AMENDED allows append-only evidence; EXPIRED is terminal | Verified (T11–T15) |
| F7 | A 14-day request window; the tombstone and successor design; extension seam with evidence | Reasoned (code + schema; not driven live) |
| F8 (final return) | Public route exists; requires deregistration date; completeness not driven | Partial |
| Payment | One-shot evidence only | **Gap** (M08) |
| Reporting currency | P&L/BS not base-currency safe | **Gap** (M01) |
| Record-keeping (5 yrs) and PDPA | Immutable ledger and audit log, with PDPA subject-access and an audit export. Not exercised live. | Reasoned |
| IRAS e-filing | The platform records the filing reference; it does **not** transmit to myTax. The app discloses this boundary. | Informational |

The statutory data model has few outright errors. The main compliance exposure is the combination of a sole self-attesting filer (M05) and an unauthenticated forgery path (C01), because the filing declaration then proves nothing about who attested.

---

## 8. Review-dimension coverage and pre-mortem

| Dimension | Coverage this round |
|---|---|
| Correctness | DB probes T1–T15; live scenarios §4.3; reporting source trace (M01) |
| Security | JWT key, edge posture, throttling, UEN oracle, IDOR probe, injection probes, MFA source |
| Data integrity | M02, M03, L01, constraint census |
| Error handling | Typed 400/403/404 envelopes verified; L04 for the HTML 404 |
| Performance | Login ~1 s; list endpoints sub-second. No load test (out of scope; Unverifiable at scale). |
| Testing | The repo's own suites were **not run** (§1.2). Three new regression tests are recommended below. |
| Maintainability | I02 (documentation volume and drift); P-numbered wave notes in headers |
| Dependency health | `npm audit` / `pip-audit` were **not run** (no installed environment). Not assessed. |
| Operability | Health endpoint OK. Build SHA exposure (I01). The runner and the Cloudflare tunnel are documented. |

**Pre-mortem — what most likely goes wrong next:**
1. A third party mints tokens from the published key (C01) and alters or exfiltrates the demo org. If the mirror is ever pointed at real data, every tenant is exposed.
2. An FX-denominated invoice produces a P&L that disagrees with the F5 and the trial balance (M01).
3. A data-fix script or a new service writes ledger rows without `base_*` (M02) or with the wrong date (M03), and the DB accepts them.
4. A sole Owner files an F5 inside the MFA grace window with no second control (M05).
5. Credential stuffing against `/auth/login/` goes unthrottled (M06).

---

## 9. Prioritised remediation

**P0 — same day (containment, no code risk)**
1. Put Cloudflare Access (or equivalent) in front of both hostnames, or take them down.
2. Rotate the JWT signing key to non-public material. Revoke all sessions. Delete the literal from `docker/*` and the docs. Add the boot-time published-key assertion (C01, M07).
3. Remove the shared Owner credential from docs and seeds; use per-reviewer identities or a Viewer (H02).
4. Turn on "Always Use HTTPS" at Cloudflare; disable `/admin/` and DEBUG on the public stack (H01).

**P1 — correctness and statutory integrity (1–2 sprints)**
5. Switch P&L / BS / `get_account_balance` to `base_*`, with an FX regression test (M01).
6. Add the transaction-currency balance check and the `base = round(debit × rate)` guard to the DB (M02).
7. Add the `entry_date ∈ period` trigger (M03) and force `posting_txid := txid_current()` (L01).
8. Default four-eyes filing and privileged MFA for GST-registered orgs; make the grace non-renewable (M05).
9. Settlement allocation ledger (M08). Verified-UEN model (M04).

**P2 — assurance**
10. Real throttles behind Cloudflare with a trusted-proxy test (M06).
11. Fix L02–L06 (silent 200, `is_current`, JSON 404, version guard, box escape clause). Consider `ON DELETE RESTRICT` on the F7 lineage FK.
12. Regenerate status headers from the manifest; cap commit subject length (I02).
13. Branch protection plus signed commits (L07).

### Suggested regression tests (concrete)
- `test_schema_balance_both_dimensions`: insert lines with `debit ≠ credit` and `base_* = 0` → expect an exception at COMMIT.
- `test_entry_date_within_period`: entry dated outside `fiscal_period` → expect an exception.
- `test_posting_txid_not_client_writable`: INSERT with `posting_txid = 1` → stored value equals `txid_current()`.
- `test_pnl_bs_use_base_currency`: a USD invoice at a rate of 1.35 → P&L revenue equals the SGD base.
- `test_effective_jwt_key_not_published`: boot with each published key candidate → expect a startup refusal.

---

## 10. Final determination

- **Schema (most critical component):** **No regression found** in v1.2.69 → v1.2.76. The RLS, SECURITY DEFINER, immutability, F5/F7/F8 trigger and compound-FK controls all behaved as documented on a fresh load. Three pre-existing gaps (M02, M03, L01) are real and execution-verified, but none is a P226–P235 regression.
- **MFA:** The implementation is strong at source. The open risks are policy defaults (M05) and key hygiene (M07), not algorithmic flaws. Live exercise was deliberately not done.
- **GST:** The statutory engine is coherent and several IRAS rules are enforced correctly in the live system. The gaps are settlement evidence (M08), the currency basis of the financial statements (M01), and F7/F8 paths I could not drive live.
- **Deployment:** The public mirror does not meet any production bar. The Critical finding is confirmed by direct observation.
- **Verdict:** **NO-GO** for real data. **Conditional GO for a disposable, access-gated demo** once P0 items 1–4 are done.

---

## Appendix A — Decisive source and evidence locations

- `docker/run_z_sandbox_tests.sh`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z_sandbox_last_refresh_summary.md` — published signing key (C01).
- `apps/backend/config/settings/base.py:350` — `SIGNING_KEY = SECRET_KEY`.
- `apps/backend/config/settings/development.py:25,34,37` — `DEBUG = True`, envelope-key literals.
- `apps/backend/database_schema.sql` — `journal.validate_balance` (≈L2136), `journal.seal_line_insert` (§ at ≈L9360), `gst.prevent_filed_return_mutation` (§11e and the rung re-application), `uq_gst_return_f7_active`, `fk_entry_*`.
- `apps/backend/apps/reporting/views.py` ≈L193–309; `apps/journal/services/journal_service.py` ≈L900–965 — M01.
- `apps/backend/apps/core/services/mfa_service.py` — `_matched_counter`, `_record_success`, `require_step_up`, `_gate_privileged_enrolment`.
- `apps/backend/apps/gst/services/return_service.py` — `file_return` (open-period, override, four-eyes, F7 expiry), `pay_return` (one-shot).

## Appendix B — Method notes and reproduction

- Clone: `git clone https://github.com/nordeim/ledgersg.git`.
- Schema load (needs a PG 16+/17 instance; I used 15.19): create a database, then `psql -v owner_password=… -v app_password=… -f apps/backend/database_schema.sql`.
- JWT-key capability check (use your own token and never print it): split the access token on `.`; compute `base64url(HMAC_SHA256(key, header + "." + payload))`; compare it with the third segment. Do **not** use it to mint tokens for other identities.
- Live client note: send a browser-like `User-Agent`; Cloudflare blocks the default library UA.
- Scripts used were scratch files outside the repo and are not part of the deliverable. The scratch database was dropped.
- Native-CLI fallback was used instead of the skill's Python orchestration scripts. No result in this report is attributed to a tool that was not run.
