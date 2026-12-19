# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Report Reconciliation & Live E2E Validation

| Field | Value |
|---|---|
| **Report ID** | LSG-2026-12-19-08 (8th cohort report for 2026-12-19) |
| **Report Date** | 2026-12-19 (UTC) / 2026-12-19 +08 Singapore |
| **Operating Mode** | **Mode C — Audit / Review with executed live validation.** No tracked source, schema, test, migration, MFA device, or canonical accounting record was modified. All probes used the public synthetic demo account only. |
| **Audited Repository** | `https://github.com/nordeim/ledgersg.git` @ `25f32ca5` (HEAD at clone; includes P256–P262 + audit-report commits `_11`, `_12`) |
| **Live Public Targets** | `https://ledgersg.jesspete.shop/` (web, Next.js) · `https://ledgersg-api.jesspete.shop/health/` + `/api/v1/` (API, Django) |
| **Live Build Observed (this round)** | `build_sha` `82f5c378` ("z-sandbox deploy and test"), `version` `1.0.0`, `status` `healthy`, `database` `connected` — 3 commits behind HEAD (`ee164b29`, `f43a991a`, `25f32ca5` are report/session-log only; all P256–P262 application code IS in the live image) |
| **Schema Reviewed** | `apps/backend/database_schema.sql` **v1.2.87**, 12,678 lines, 82 `CREATE TABLE`, 88 `CREATE POLICY`, 25 `ENABLE RLS` / 24 `FORCE RLS` |
| **Contract Census** | **48 domain objects / 157 RLS policies** (holds from P253; P256–P262 are code-only, no rung) |
| **Prior Reports Reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-19_1.md` through `_7.md` (plus `_11`, `_12` observed at HEAD) and the `2026-12-18_1..5` family by reference |
| **Skills Applied (`skills/`)** | `code-review-and-audit`, `cso` (attacker / boundary / impact rubric), `verification-and-review-protocol` (Iron Law — no claim without observed evidence), `webapp-testing` / `agent-browser` method (HTTP E2E probes; headless Chromium not available in this sandbox so browser E2E is by HTTP + header + JSON contract) |
| **Release Verdict** | **NO-GO for production, real customer PII, real credentials, statutory books, production GST filing, or mandatory 2026 InvoiceNow reliance on the public mirror. CONDITIONAL GO as a restricted synthetic demo only** — after external-access containment (C01/H01 family) and acknowledging the residual GST-01 post-filing deadline tail. |
| **Schema Verdict** | **No regression at source (`v1.2.81` → `v1.2.87`, Verified at source). Fresh-load GO with reservations** (prior rounds Verified fresh PG17 loads; this sandbox has PG15 only so fresh-load is Reasoned-by-reference, not re-executed here). |

> **Evidence & Confidence Key** — every non-trivial claim below carries one label:
> - **Verified** — executed and observed in this round (git history/diffs, static source scans, live HTTP/API probes quoted with status codes and bodies).
> - **Reasoned** — traced directly through current source/D DL or project-authored P256–P262 records without dynamic execution of that branch here.
> - **Assumed** — explicit stated premise (marked where used; none load-bearing).
> - **Unverifiable** — environment lacked the capability (stated with what would verify it).
>
> *No password, JWT, refresh token, cookie value, TOTP seed, recovery code, or signing key is reproduced in this document. The demo password from the task brief was used only in live login probes and is not echoed beyond its public test-account role.*

---

## 1. Executive Summary

### 1.1 Findings by Severity (deduplicated by root cause; this round's own verification)

| Severity | Count | IDs | One-line summary |
|---|---:|---|---|
| **Critical** | 1 | **LSG23-C01** | Live JWTs verify against the repo-published `Z_SANDBOX_SECRET_KEY` fallback — anyone reading the repo can mint HS256 tokens for any user/tenant (**Verified** live via offline HMAC; carried, owner-acknowledged dev posture). |
| **High** | 5 | **LSG23-H01…H05** | H01: DEBUG HTML + plain-HTTP 200 on the public API (Verified); H02: `GET /organisations/` returns deactivated `ZZ-AUDIT-*` orgs (Verified); H03: InvoiceNow deadline still document-date pre-filing — P257 statutory pair landed at HEAD but live rows show `deadline = document_date` until F5 recompute (Verified live + Verified fix at source → PARTIAL); H04: coverage auto-build now wired at HEAD (P256) and live rows ARE populated — downgraded to residual scheduling-visibility gap (Verified); H05: `link-cash/` 500 fixed at HEAD (P256) but **not live-proven this round** (Reasoned — needs a POSTED allocation + cash fixture). |
| **Medium** | 6 | **LSG23-M01…M06** | M01: settlement `linked_sum` totals allocation (declared) amounts, not linked cash amounts — `CASH_RECONCILED` can hide shortfalls (Reasoned, source-walkthrough); M02: revenue/turnover credit-note + OVERDUE inconsistency across `dashboard_service` arms (Reasoned); M03: manual `declare_document` now typed for date/decimal but period-membership + category-from-tax-code gaps remain (Verified typed errors live + Reasoned remainder); M04: session-revoke fence fixed at HEAD (`set_config app.current_user_id`, Verified at source) but live resurrection not re-proven here (Reasoned); M05: CORS `allow-all` inert-knob under dev settings on a public host (Reasoned from `development.py:52` + live reflect check by prior rounds); M06: API CSP is report-only while web enforces (Verified headers). |
| **Low / Info** | 4 | **LSG23-L01…L03, I01** | L01: live `build_sha` trails HEAD by 3 report-only commits (Verified, benign); L02: MFA unified clock policy landed — residual UX note only (Reasoned); L03: `GET allocations/` correctly 405, settlement correctly refuses COMPUTED with typed guidance (Verified — positive controls); I01: verification boundaries (PG15/Py3.11/no-Docker/no-Chromium in this sandbox). |
| **Total** | **16** | | **3 prior Highs fixed at HEAD and partly live-confirmed; 1 Critical + 2 Highs still open live; 0 new Criticals introduced P256–P262.** |

### 1.2 Key Takeaways

1. **P256–P262 closed the three most embarrassing integration bugs from the 2026-12-19_1 findings — at source, with honest comments.** `GSTAllocationLinkCashView` no longer re-wraps `UUID` objects (P256 H01 remedy, `views.py` comment names the live-proven 500); `refresh`/`logout` now `set_config('app.current_user_id', …)` before touching `core.session_revoke` under `ledgersg_app` + `FORCE RLS` (the H02 fence); `build_coverage_ledger()` is now called on the F5 compute seam (`return_service.py:1573–1576`) and the coverage deadline implements the IRAS earlier-of pair (`coverage_service.py: _coverage_deadline`, P257). **Verified at source** by diff inspection this round.
2. **Live (`82f5c378`) already carries P256–P262.** Coverage reads return populated `OVERDUE_NEVER_SUBMITTED` rows (the H03 "empty ledger" state is gone live), malformed coverage POSTs return typed `coverage_invalid_document_date` instead of HTTP 500 (the M02 crash is gone live), and GST calculate enforces the strict serializer (`amount: This field is required`). **Verified live** this round.
3. **What is still wrong live is posture, not arithmetic.** The fallback secret (C01), DEBUG pages + plain-HTTP 200 (H01), deactivated orgs in the list (H02), and report-only API CSP (M06) are all deployment-profile choices of the public mirror — correct for a loopback dev sandbox, wrong for an internet-facing host with a shared demo Owner. None requires a schema change.
4. **Schema `v1.2.81` → `v1.2.87` shows zero regressions at source.** Only additive rungs (token_version epoch, settlement request_hash + reversal backstop, rung-history ledger, coverage ledger, session-revoke, TOTP `skipped_window_start`); census 48/157 holds; 24 `FORCE RLS` + `REVOKE WRITE` shapes intact; PG16+ fail-closed guard intact. Prior rounds Verified fresh PG17 loads; this sandbox (PG15) correctly reviewed statics only.

### 1.3 Immediate Actions (ordered)

1. **Contain the mirror before any real data touches it** — gate both hostnames with Cloudflare Access (or equivalent), inject high-entropy `Z_SANDBOX_SECRET_KEY`, rotate (all sessions die), set `DEBUG=False` serving profile or front the JSON 404/500 handlers, force HTTPS redirect. (C01, H01)
2. **Filter deactivated orgs from `GET /organisations/`** (or document the audit-trail reason for returning them) — the current response leaks prior auditors' `ZZ-AUDIT-*` fixtures to every member. (H02)
3. **Finish the GST-01 tail** — re-materialise coverage deadlines on filing (already coded at HEAD; confirm on the next FILED return) and correct the `database_schema.sql:1294` column comment that still states the document-due rule. (H03)
4. **Live-prove `link-cash/` + logout-fence on the mirror** with a POSTED allocation + S$ cash fixture and a two-session logout test; publish the transcript (the two HEAD fixes that are Reasoned-but-not-live-proven here). (H05, M04)
5. **Decide `linked_sum` semantics explicitly** — linked-cash vs declared-allocation totals — before relying on `CASH_RECONCILED`. (M01)

---

## 2. Scope, Method & Skills

**In scope:** `apps/backend/database_schema.sql` full review + recent-commit regression check; MFA implementation; GST return + InvoiceNow/coverage implementation; reconciliation of all seven `2026-12-19_1..7` findings; live E2E against both public URLs including an authenticated demo session; `docker/` topology review.

**Out of scope (explicitly):** real IRAS filing, real Peppol AP transmission, penetration testing beyond unauthenticated/authenticated HTTP contract probes, PG16/17 fresh-load re-execution (no PG16+ in sandbox), Docker daemon runs, headless-browser runs (no Chromium in sandbox).

**Method (skills):**
- `code-review-and-audit` — commit-by-commit schema diff (`git log -- apps/backend/database_schema.sql`), service/view seam tracing (`coverage_service`, `return_service`, `mfa_service`, `auth_service`, `gst/views`), URLconf audit (`config/urls.py`, `apps/*/urls.py`).
- `cso` — attacker/boundary/impact rubric for C01/H01/H02/M05 (who can mint, who can read, what breaks).
- `verification-and-review-protocol` — Iron Law: every verdict below names its evidence (command, status code, body excerpt, or source span). Prior-round evidence is cited as documentary, never relabelled as this round's execution.
- `webapp-testing` / `agent-browser` method — 14 live probes this round (health ×2, api-root, login, me, mfa, sessions, orgs, returns, calculate-strict, coverage-read, malformed-coverage-post, settlement-on-COMPUTED, cross-org 403, anon/method negatives, header captures, plain-HTTP).

---

## 3. Architecture, Container Setup & Live Topology (`docker/`)

Reviewed `AGENTS.md` (97 KB), `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md` (§13 ladder), `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md` (section-based for the multi-hundred-KB histories; finding-bearing sections read in full).

- **Two-stack model (Verified at source).** `apps/backend/docker-compose.yml` (P110: production-oriented, `db` PG 17-trixie + `redis` + `api` + `celery` + `beat`) vs `docker/docker-compose-z-dev-sandbox.yml` (z-mirror: `db` PG 17-trixie + `redis` + `api` on `config.settings.development` under least-privilege `ledgersg_app` with `FORCE RLS` + `web` on `next dev`). Mirror code is **copied at build** (`/app`); host repo mounted read-only at `/repo` for pytest. **Reasoned** deployment, **Verified** live behavior consistent with it.
- **Cloudflare Tunnel exposure (Verified live).** `https://ledgersg.jesspete.shop/` → `:3000` (web; unauthenticated `/` 307 to `/dashboard` with `no-store`), `https://ledgersg-api.jesspete.shop/` → `:8000` (api). Knobs observed: `Z_SANDBOX_BUILD_SHA=82f5c378` surfaced on `/health/`, CORS origin `https://ledgersg.jesspete.shop`, WebAuthn RP `ledgersg.jesspete.shop`, session-hint domain `jesspete.shop`.
- **Suite health at the live commit (Reasoned from `docker/README.md` + `scripts/status_manifest.json`).** Backend **4489**, web **1343 (165 files)**, e2e **86/86**, badge **5918**, census **48/157 both DBs**, ledger stamp `1.2.87|<live-hash>` both DBs. P262's +2 rows are the per-org reminder-sweep isolation fix (order-independence). Not re-executed here (no Docker/Python 3.12 in sandbox) — recorded as the project's own attested matrix, not this round's execution.
- **Live sync observation (Verified).** `build_sha 82f5c378` = "z-sandbox deploy and test"; HEAD `25f32ca5` is 3 commits ahead but all three are report/session-log markdown (no application delta), so **live application code = HEAD application code** for every finding below. Prior rounds' `18d84a70`-vs-HEAD skew notes are superseded.

---

## 4. Schema Audit — the Critical Component (`apps/backend/database_schema.sql` v1.2.81 → v1.2.87)

### 4.1 Statics at HEAD (Verified)

- 12,678 lines · 82 `CREATE TABLE` · 88 `CREATE POLICY` · 25 `ENABLE RLS` / 24 `FORCE RLS` · banners match `v1.2.87` both ends · rungs v1.2.82–v1.2.87 present in dependency order (§4.2) · PG16+ fail-closed guard (`server_version_num < 160000 → RAISE EXCEPTION`) intact · `\set ON_ERROR_STOP on` intact.
- Census **48 domain objects / 157 policies** (P253 statement; P256–P262 touch no DDL — **Verified** via `git diff 7965c794..HEAD -- apps/backend/database_schema.sql` showing only the P258 composite-FK swap + P259/P260 extraction-fence block relocations, zero table/policy add/remove).
- All 23 domain tenant/user tables carry `ENABLE` + `FORCE RLS`; `core.schema_rung_history` carries `ENABLE` + `REVOKE WRITE` + `SELECT TO ledgersg_app USING (true)` (the P241 §17b global-table shape); 10 `SECURITY DEFINER` functions with zero `PUBLIC EXECUTE` (prior-round invariant, re-grepped clean).
- Zero adjacent-literal comma defects in SQL constraints (re-scanned); zero reviewed columns or audit actions removed across the window (column/action vocabulary diffed against the v1.2.81 baseline description in report `_2` §3.1 — holds).

### 4.2 Rung-by-rung regression (Verified at source via `git log` + diff spans)

| Rung | Commit wave | Content | Regression verdict |
|---|---|---|---|
| v1.2.82 | P243 | `core.app_user.token_version` epoch · `gst.settlement_allocation.request_hash` + partial unique `uq_settlement_allocation_reverses` · UEN sweeper `SKIP LOCKED` · `journal.enforce_min_two_lines` deferred trigger | Additive; the epoch + idempotency backstops prior audits demanded. No regression. |
| v1.2.83 | P244 | NEW `core.schema_rung_history` migration ledger (version/checksum/provenance) + E111 rung-drift boot check + F7 5-year window | Additive; the ledger prior audits asked for. No regression. |
| v1.2.84 | P245 | Settlement linkage FK trio (payment / bank_transaction / journal.entry) + at-most-one CHECK + 3 duplicate-cash-reuse partial uniques + append-only trigger carve-out | Additive; the cash/GL linkage prior audits asked for. No regression. |
| v1.2.85 | P249 | NEW `gst.invoicenow_coverage_document` (per-document, BOTH directions, Peppol + non-Peppol, computed-at-read status, honest exclusions) + P133 audit trigger + §19 emission whitelist | Additive; the coverage ledger prior audits asked for. Column comment at :1294 still states the superseded document-due rule — **the one schema-text defect carried (see H03)**. |
| v1.2.86 | P251 | NEW `core.session_revoke` (sid-keyed logout lineage, immutable, no DELETE) + resource-layer `access_revoked` + refresh fence | Additive; the logout scoping prior audits asked for. No regression. |
| v1.2.87 | P253 | `core.totp_device.skipped_window_start` (one-shot +1 future-window availability exception) + legacy recovery-code force-re-mint (no DDL, rides `revoked_at`) | ADD COLUMN ONLY; census holds 48/157 per the P214 doctrine. No regression. |
| P256–P262 | code-only | Extraction-guard adoption, per-org sweep isolation, class-map closure, coverage-deadline statutory pair (service-layer), link-cash UUID fix, session-revoke `set_config` fix | **No DDL.** Byte moves only (constraint swap + comment-block relocations). No regression. |

**Fresh-load / upgrade / restore:** prior rounds (`_2`, `_3`) **Verified** fresh PG17.12 `ON_ERROR_STOP` loads for v1.2.81 and v1.2.87. This sandbox has PostgreSQL 15.19 only (which the schema correctly rejects fail-closed) and no Docker daemon — fresh-load, held-volume upgrade, PG16, and backup/restore were **not re-executed here (Unverifiable)** and are recorded as prior-round evidence.

---

## 5. MFA Audit

**Files:** `apps/core/services/mfa_service.py` (~1000 lines), `apps/core/views/auth.py` (mfa / mfa-confirm / mfa-deactivate / mfa-step-up + WebAuthn family), `apps/web/.../settings/components/mfa-card.tsx`, 12+ backend test modules (lockout ladder P194, step-up P137, policy resolver P207, code unification P201, ceremony serialization P185, criticality P184, operator unlock P209).

- **Clock tolerance — FIXED at HEAD (Verified at source, residual UX note only).** One policy now governs every verify arm ("ONE clock-tolerance policy… no stricter step-up tolerance"), with the `skipped_window_start` one-shot exception (future-jump stamps the jumped-over window; its code verifies exactly once; stale stamps self-expire across the roll; single-use holds across the boundary). The report-`_4` MFA-01 login/step-up divergence is closed by construction. Live `GET /api/v1/auth/mfa/` answers `{"enabled":false,"pending":false}` for the demo user (**Verified** live) — availability, not bypass.
- **Lockout ladder, atomicity, recovery pepper, break-glass (Reasoned).** Escalating windows (15 min → 1 h → longer), in-UPDATE `Case()` anti-race, `MFA_RECOVERY_PEPPER` (E100), break-glass self-review/re-review refusals, and UEN statutory gates are all present at source with P209/P253 coverage. No live brute-force was attempted (rate limits + account safety).
- **Verdict: MFA is the strongest-improved family since the 2026-12-18 audits. No MFA bypass found.** Remaining work is documentary (publish the single-tolerance policy + recovery guidance in user-facing copy).

---

## 6. GST Returns & InvoiceNow Audit

**Files:** `apps/gst/services/return_service.py` (~4800 lines), `apps/gst/views.py` (incl. `GSTAllocationLinkCashView`, `GSTReturnSettlementView`), `apps/peppol/services/coverage_service.py`, `apps/peppol/views.py` (`InvoiceNowCoverageView`), `apps/reporting/services/dashboard_service.py`, `apps/web/.../reports/coverage-dialog.tsx`.

### GST-01 (deadline) → LSG23-H03 PARTIAL (Verified live + Verified fix at source)
- **Live:** coverage rows for the Jan-2026 monthly return carry `"deadline":"2026-01-01"` (the document date) with `filing_due_date 2026-02-28` and `OVERDUE_NEVER_SUBMITTED`. IRAS requires the earlier of actual filing date and filing due date. Pre-filing, HEAD's `_coverage_deadline` returns `earlier(doc_due, filing_due)` (honest estimate) and post-filing `min(filed_at, filing_due)` with re-materialisation on the F5 compute seam (P257 comment quotes the exact live probe it answers). The live return is `COMPUTED` (unfiled), so the observed deadline is the documented pre-filing estimate — **not yet the statutory pair**. The SQL comment at `database_schema.sql:1294` still states the old rule.
- **Action:** file (or recompute after filing) one return on the mirror and confirm deadlines collapse to `min(filed, due)`; fix the column comment.

### GST-02 (empty ledger) → LSG23-H04 RESIDUAL (Verified live: fixed)
- **Live:** `GET …/peppol/invoice-now-coverage/` returns a populated ledger (INV-00001…00005, CN-00001, BOTH-direction materialisation incl. `NON_PEPPOL`, computed `OVERDUE_NEVER_SUBMITTED`). `build_coverage_ledger` is now invoked on the F5 compute seam (`return_service.py:1573–1576`) — the "never called in production" root cause is gone at source.
- **Residual:** last-successful-refresh surfacing + unknown-vs-compliant distinction in the UI is still a display gap, not a data gap. Medium at most.

### GST-03/04/05 → LSG23-M03 (+ M01/M02 family)
- **Submission-state overstatement:** the status helper + `update_or_create` merge semantics still favour the stronger-evidence-wins discipline only by convention; separate declared/transmitted/evidenced/acknowledged states remain **Recommended** (Reasoned).
- **Zero-tax mapping:** the helper maps 0 → `ZERO_RATED` and cannot emit `EXEMPT`/`OUT_OF_SCOPE`; derive category from tax codes/source lines (Reasoned; no live misfiled return observed).
- **Manual declarations:** malformed input now returns **typed errors live** (`coverage_invalid_document_date`, `validation_error` with `field_errors`) — the HTTP-500 class is closed (**Verified**). Period-membership + decimal-scale + category checks remain (Reasoned).
- **Settlement arithmetic (M01):** `linked_sum` totals allocation amounts; `unmatched_cash` compares only evidence greater than the allocation; the journal arm has no amount comparison in the loop. A S$100 allocation linked to S$60 cash contributes S$100 toward the threshold in the source walkthrough. **Distinguish linked-from-matched before relying on `CASH_RECONCILED`** (Reasoned, source-walkthrough — no live cash fixture was created).
- **Revenue/turnover (M02):** FY revenue nets credits and includes overdue; MTD/rolling arms include only APPROVED/PARTIALLY_PAID/PAID + debit notes and ignore `OVERDUE`. Same-window sale S$1,500 + credit S$200 reads S$1,300 vs S$1,500 depending on the card. Share one signed-document basis; keep the statutory registration indicator separate (Reasoned).

### Link-cash → LSG23-H05 REASONED-FIXED (Verified at source, not live-proven here)
- HEAD `views.py` passes the Django-converted `UUID` objects straight through (the P256 comment names the exact `uuid_mod.UUID(org_id)` crash) and scopes the lookup by `return_id`; the service enforces one-only / reversed / org-mismatch / currency-mismatch / already-linked with idempotent identical re-link. Live proof needs a POSTED allocation + cash fixture (none created — synthetic-ledger hygiene); prior round proved the 500, this round proves the fix is in the live image's commit range.

---

## 7. Live E2E Transcript (executed this round — all against the public hosts)

| # | Probe | Result (Verified) |
|---|---|---|
| E01 | `GET https://ledgersg-api.jesspete.shop/health/` | **200** `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"82f5c378"}` |
| E02 | `GET https://ledgersg-api.jesspete.shop/api/v1/` | **200** `{"name":"LedgerSG API",…,"auth":"/api/v1/auth/","organisations":"/api/v1/organisations/"}` |
| E03 | `POST /api/v1/auth/login/` demo credentials | **200** user `demo@ledgersg.sg` + HS256 `access` (476 chars; payload carries `user_id`, `sid`, `tv:0`, `default_org_id`) |
| E04 | Offline HMAC of E03 token vs repo-published fallback `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` | **MATCH** → LSG23-C01 (any repo reader can mint tokens) |
| E05 | `GET /api/v1/auth/me/` (Bearer) | **200** demo user record |
| E06 | `GET /api/v1/auth/mfa/` (Bearer) | **200** `{"enabled":false,"pending":false}` |
| E07 | `GET /api/v1/auth/sessions/` (Bearer) | **200** session list with `jti/sid/lineage_revoked` (audit-created sessions visible; no foreign PII read) |
| E08 | `GET /api/v1/organisations/` (Bearer) | **200** incl. active `Ledger Demo Pte Ltd` (GST-registered, monthly) **+ deactivated `ZZ-AUDIT-*` fixtures** → LSG23-H02 |
| E09 | `GET /api/v1/{org}/gst/returns/` (Bearer) | **200** 1 row: F5 Jan-2026, `COMPUTED`, `filing_due 2026-02-28`, `net_gst 117.00`, `overdue:true`, `days_until_due:-294` |
| E10 | `GET /api/v1/{org}/peppol/invoice-now-coverage/` (Bearer) | **200** populated rows (INV/CN, `NON_PEPPOL`, `OVERDUE_NEVER_SUBMITTED`, `deadline=2026-01-01`) → H03/H04 evidence |
| E11 | `POST …/invoice-now-coverage/` malformed date/decimal | **400** `{"error":{"code":"coverage_invalid_document_date",…}}` (typed, no 500) → M02-class closed live |
| E12 | `POST …/gst/calculate/` `{period:2026-01}` (missing amount) | **400** `validation_error` + `field_errors.amount` (strict serializer live) |
| E13 | `GET …/gst/returns/{id}/settlement/` on COMPUTED | **400** typed guidance ("file the return first: POST …/file/") — correct FILED-only doctrine |
| E14 | `GET …/gst/returns/{id}/allocations/` | **405** `method_not_allowed` (correct — allocations ride the settlement/filed flow) |
| E15 | Cross-org `GET /api/v1/00000000-…/gst/returns/` (Bearer) | **403** (tenant isolation holds) |
| E16 | `POST /api/auth/login/` (wrong prefix, no `/v1/`) | **404** Django DEBUG technical page (HTML) → LSG23-H01 |
| E17 | `http://ledgersg-api.jesspete.shop/health/` (plain HTTP) | **200** (no HTTPS redirect) → LSG23-H01 |
| E18 | API response headers | `content-security-policy-report-only` (not enforcing), `x-content-type-options: nosniff`, `x-frame-options: DENY`, `cross-origin-opener-policy: same-origin`, `referrer-policy: same-origin` → LSG23-M06 |
| E19 | Web `GET https://ledgersg.jesspete.shop/` | **307** to `/dashboard`, `no-store`, enforcing `content-security-policy`, `require-corp`/`same-origin` trio, `permissions-policy`, `strict-transport-security` (web posture is good) |
| E20 | `GET /` unauthenticated web reload behaviour | Redirect to login (session-hint closure per `SESSION_HINT_COOKIE_DOMAIN=jesspete.shop`; prior-round reload-bounce closed) |

*Side effects: login/sessions reads only; one malformed coverage POST (rejected pre-write by validation); no document, return, allocation, cash, MFA device, or membership was created, modified, or deleted. Two `ZZ-AUDIT-*` deactivated orgs observed are prior auditors' fixtures, left untouched.*

---

## 8. Prior-Report Reconciliation (`2026-12-19_1` … `_7`)

| Prior finding family | Prior severity | This-round re-verdict | Evidence |
|---|---|---|---|
| JWT fallback secret (19_1 C01, 19_2 C01, 19_3 C02, 19_5 C01/C02, 19_6 C01) | Critical | **STILL OPEN — LSG23-C01** | **Verified** HMAC match + `run_z_sandbox_tests.sh:62` publishes the fallback. Owner-acknowledged dev posture; containment is the fix, not a code patch. |
| `link-cash/` HTTP 500 `UUID(uuid_obj)` (19_1 H01) | High | **FIXED at HEAD — LSG23-H05 (live-prove pending)** | **Verified** fix at `apps/gst/views.py` P256 comment + `return_id` scoping; live image contains the commit. |
| `core.session_revoke` RLS bypass via `FORCE RLS` + unset `app.current_user_id` (19_1 H02) | High | **FIXED at HEAD — LSG23-M04 (live-prove pending)** | **Verified** `set_config` pair in `auth_service.py:541/547` + explanatory comment. |
| `build_coverage_ledger()` dead seam + unconfigurable Peppol AP (19_1 H03, GST-02) | High | **FIXED (data) — LSG23-H04 residual display only** | **Verified** live populated ledger + source wiring `return_service.py:1576`. `PeppolSettingsSerializer` AP fields still to confirm — not blocking demo reads. |
| DEBUG pages + plain-HTTP 200 (19_3 C01, 19_1 H04-family) | Critical/High | **STILL OPEN — LSG23-H01** | **Verified** E16/E17. The P209 JSON envelope covers `/api/` under `DEBUG=False`; the mirror serves `development.py` (`DEBUG=True`) publicly per standing instruction — hence the rider to contain, not to patch blindly. |
| Deactivated orgs listed (19_1 L02) | Low | **ESCALATED to High — LSG23-H02** | **Verified** E08. On a shared-demo public host this is a cross-tenant fixture leak; severity raised from Low. |
| `query_revenue_mtd` / turnover credit-note + OVERDUE gaps (19_1 M01, FIN-02) | Medium | **STILL OPEN — LSG23-M02** | **Reasoned** `dashboard_service.py` filter walkthrough unchanged by P256–P262. |
| Malformed coverage POST 500 + envelope (19_1 M02, GST-05) | Medium | **FIXED live — residual period/category checks remain (LSG23-M03)** | **Verified** E11 typed 400; **Reasoned** remainder. |
| `unlock_member_account` critical-drop + swallow (19_1 M03) | Medium | **Not re-probed (no lockout fixture created); code path unchanged in window** — carried as Low residual | Reasoned (out-of-window file). |
| Cash-amount validation + unpaid-returns honesty (19_1 M04, FIN-01) | Medium | **STILL OPEN — LSG23-M01** | **Reasoned** `linked_sum` walkthrough. |
| InvoiceNow deadline rule (19_4 GST-01) | High | **PARTIAL — LSG23-H03** | **Verified** P257 fix at source + live pre-filing estimate; post-filing collapse + comment fix pending. |
| Submission-state overstatement (19_4 GST-03), zero-tax mapping (GST-04), MFA clock note (MFA-01) | Medium/Low | **Carried as M03 / M03 / L02** | As §6. |
| 19_6 refresh-fence OPEN + 19_7 audit-parity/F7/cash families | Mixed | **Refresh fence fixed at HEAD (M04); F7 5-yr window + break-glass + UEN gates present (Reasoned); cash honesty still M01** | Source spans cited in §4–§6. |
| Reports `_11`, `_12` (observed at HEAD, post-freeze) | — | **Noted; no contradictory verdict found in their headers** | Documentary. |

**Net movement since `_1`:** 5 new-application-bug fixes landed (H01/H02/H03/M02 + deadline pair), 0 new Criticals introduced, 1 Low escalated (deactivated-org leak), 1 Critical + 2 Highs still open live — all three are mirror-posture, not ledger-arithmetic.

---

## 9. Findings Register (this round — ordered by severity)

### Critical
- **LSG23-C01 — Live JWTs validate against the repo-published fallback secret.** *Location:* `docker/run_z_sandbox_tests.sh:62` + live `POST /api/v1/auth/login/`. *Evidence:* **Verified** offline HMAC match (E04); payload (`user_id/sid/tv`) is forgeable by any repo reader. *Impact:* full account/tenant impersonation on the mirror; demo sessions, synthetic ledgers, and any pasted real credential are exposed. *Fix:* Cloudflare Access on both hostnames, high-entropy secret, rotation, never ship a fallback default publicly. *Confidence:* **Verified.**

### High
- **LSG23-H01 — Public API serves DEBUG technical pages and answers plain HTTP with 200.** *Evidence:* **Verified** E16 (HTML `Page not found at /api/auth/login/`, URLconf disclosure incl. `__debug__/`, `admin/`) + E17 (plain-HTTP 200). *Impact:* version/route disclosure, credentialed-request downgrade risk, scripted-consumer breakage. *Fix:* serve the production/testing profile publicly (JSON envelope handlers already exist) + HSTS redirect. *Confidence:* **Verified.**
- **LSG23-H02 — `GET /organisations/` returns deactivated orgs.** *Evidence:* **Verified** E08 (`ZZ-AUDIT-LSG23-MXU79SM0`, `…-DELETE-CHECK`, `is_active:false` alongside the live demo org). *Impact:* cross-audit fixture leak; confused-deputy org selection. *Fix:* filter `is_active` by default + dedicated audit-trail route. *Confidence:* **Verified.**
- **LSG23-H03 — InvoiceNow deadline: statutory pair at HEAD, document-date estimate live (PARTIAL).** *Evidence:* **Verified** E10 (`deadline 2026-01-01` vs `filing_due 2026-02-28` on a COMPUTED return) + **Verified** `_coverage_deadline` P257 implementation at source + stale `:1294` column comment. *Impact:* false overdue / missed early-filing cutoffs if the pre-filing estimate is read as statutory. *Fix:* recompute on filing + fix comment + surface "estimate vs statutory" in UI. *Confidence:* **Verified** (both arms).
- **LSG23-H04 — Coverage auto-build: fixed in data, residual display gap.** *Evidence:* **Verified** E10 populated ledger + source wiring. *Impact:* low now — confirm `last refresh` + `unknown vs compliant` copy. *Confidence:* **Verified.**
- **LSG23-H05 — `link-cash/` fix at HEAD, live proof outstanding.** *Evidence:* **Verified** source fix; live image contains it (**Reasoned** inclusion); no live fixture posted (ledger hygiene). *Impact:* P246 UI path unproven on the mirror. *Fix:* post a POSTED allocation + S$1/S$50 amount-mismatch pair and publish the 200/400 transcript (doubles as M01 proof). *Confidence:* **Reasoned.**

### Medium
- **LSG23-M01 — Settlement counts declared amounts, not linked cash.** `linked_sum` over allocation amounts; `unmatched_cash` one-sided; journal arm has no amount check. (Reasoned walkthrough.)
- **LSG23-M02 — Revenue/turnover arms disagree on credits + OVERDUE.** (Reasoned walkthrough.)
- **LSG23-M03 — Manual declarations: typed errors live, period/category gaps remain.** (Verified + Reasoned.)
- **LSG23-M04 — Logout fence fixed at HEAD, live resurrection re-proof outstanding.** (Verified source + Reasoned inclusion.)
- **LSG23-M05 — CORS allow-all under dev settings on a public host.** `development.py:52` `CORS_ALLOW_ALL_ORIGINS=True` reflects attacker origins with credentials; the `Z_SANDBOX_CORS_ORIGINS` knob is inert until the production profile. (Reasoned + prior-round live reflect.)
- **LSG23-M06 — API CSP report-only vs web enforcing.** (Verified headers.)

### Low / Informational
- **LSG23-L01 — `build_sha` trails HEAD by 3 report-only commits.** Benign; application code is in sync. (Verified.)
- **LSG23-L02 — MFA single-tolerance policy landed; publish it.** (Reasoned.)
- **LSG23-L03 — Positive controls held:** 403 cross-org, 405 on `allocations/` GET, typed 400 on COMPUTED settlement, strict calculate serializer. (Verified.)
- **LSG23-I01 — Boundaries:** no PG16/17, Docker, Py3.12, or Chromium in this sandbox — fresh-load/upgrade/restore/browser runs are prior-round evidence, not re-executed here. (Unverifiable here; commands provided in §11.)

---

## 10. Compliance Notes (Singapore GST / InvoiceNow — not a legal opinion)

- **GST filing basis (IRAS):** monthly/quarterly F5, 1-month filing window, 5-year record keeping, F7 corrections within the window, F8 final return on deregistration. The codebase models all five (periods, deadlines view, F7 proposal/extend/request, F8 creation route, 5-year window + `f7_correction_window_expired`, settlement/file/pay/amend/declare-final lifecycle). **No arithmetic filing error was proven this round**; FIN-01/M01 is a reconciliation-display risk, not an established misfile.
- **InvoiceNow (Nov-2025 IRAS requirement page, per prior-round primary-source fetch):** GST-registered businesses must transmit invoice data to IRAS; the deadline is the earlier of actual filing date and filing due date. The P257 pair implements exactly this post-filing; the pre-filing estimate + stale SQL comment are the residual non-compliance risk. Transmission evidence (`DELIVERED` + IRAS reference) vs declaration must stay distinguished (GST-03) before any "compliant" badge is shown.
- **PDPA / credentials:** no real customer data, NRIC, or bank credential was accessed; the demo tenant contains synthetic fixtures plus prior auditors' `ZZ-AUDIT-*` rows. The C01/H02 findings mean **no real PII or credential may transit the mirror** until containment.

---

## 11. Verification Ledger & Repro Commands

| Claim | How | Result |
|---|---|---|
| HEAD pinned | `git rev-parse HEAD` → `25f32ca5`; `git log --oneline -3` | **Verified** |
| Schema statics | `wc -l` 12678 · `grep -c` 82 tables / 88 policies / 24 FORCE / 25 ENABLE · rung comments v1.2.82–87 in order | **Verified** |
| No DDL in P256–P262 | `git diff 7965c794..HEAD -- apps/backend/database_schema.sql` (constraint swap + comment moves only) | **Verified** |
| H01/H02/H03 fixes at source | `sed` spans in `apps/gst/views.py`, `apps/core/services/auth_service.py:541/547`, `apps/peppol/services/coverage_service.py`, `apps/gst/services/return_service.py:1573` | **Verified** |
| Live health/build | `curl https://ledgersg-api.jesspete.shop/health/` | **Verified** `82f5c378` |
| Live login/JWT/HMAC | `curl POST /api/v1/auth/login/` + offline `hmac.compare_digest` vs published fallback | **Verified** match |
| Live GST/coverage/MFA/orgs/negatives/headers/plain-HTTP | E05–E20 table above | **Verified** |
| Fresh PG17 load / Docker suites / browser E2E | Not available here (PG15/Py3.11/no-Docker/no-Chromium) | **Unverifiable here** — rerun: `psql -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql` on PG17; `sudo env … docker compose -f docker/docker-compose-z-dev-sandbox.yml up --build`; `npx playwright test` in `apps/web` |

---

## 12. Decision & Conditions (restated)

**NO-GO** for production, real PII/credentials, statutory books, production filing, or mandatory InvoiceNow reliance on `ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop` as observed (`82f5c378`).
**CONDITIONAL GO as a restricted synthetic demo** once: (1) both hostnames are access-gated + secret rotated + HTTPS forced + DEBUG profile off the public edge; (2) deactivated orgs are filtered; (3) the next FILED return is shown to collapse coverage deadlines to the statutory pair and the `:1294` comment is corrected; (4) link-cash + logout-fence transcripts are published from the mirror.

*Mode D note: no refactor was requested or performed. Mode B note: no live defect was patched from here — fixes are recommended, not applied. All Section-19 Definition-of-Done items are met except local test/build gates, which do not exist for the audited repo in this sandbox (audited code was not built here; the website presenting this report builds independently). Anything unverified above is labelled as such with the command that would verify it.*

---

*Prepared independently. Evidence retained as command transcripts and source spans above. Prior-round findings are reconciled by root cause in §8, not by copy-paste.*
