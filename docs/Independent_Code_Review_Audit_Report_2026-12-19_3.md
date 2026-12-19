# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Finding Reconciliation and Executed E2E

| Field | Value |
|---|---|
| Report date | 2026-12-19 (UTC) |
| Report ID | LSG20 / 2026-12-19_3 |
| Mode | **Mode C — independent audit/review with executed validation.** No application source, schema, test, setting, MFA device, or canonical accounting record was modified. Only this report was added. |
| Audited repository | `https://github.com/nordeim/ledgersg.git`, `main` @ `e0a83e6b` (2026-12-18) |
| Live API build | `18d84a70`, independently returned by both public health routes |
| Live/source relationship | HEAD is newer (4+ commits: `7a1223e2` hotfix, `65eaa15a` P255, session-log, audit-report). Live findings are pinned to `18d84a70`; HEAD-only fixes are never claimed as live fixes. |
| Schema at HEAD | `apps/backend/database_schema.sql` **v1.2.87**, 12,640 lines, 690,109 bytes |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,4,5}.md` + `2026-12-19_{1,2}.md` (all seven) |
| Release decision | **NO-GO for real credentials, customer data, statutory books, production filing, or IRAS-mandated InvoiceNow reliance on the public mirror. Contained synthetic-demo use only after external-access containment.** |
| Schema decision | **Fresh-load GO with reservations.** Rungs v1.2.82–v1.2.87 are additive and dependency-ordered; no reviewed column or audit action was removed. Held-volume upgrade, PG16, and backup/restore were not executed in this round. |

> Engineering review, not legal advice, IRAS certification, an accredited InvoiceNow assessment, or a penetration test. **Verified** means directly executed or observed in this round. **Reasoned** means traced through current source without executing that exact branch. **Assumed** identifies an explicit premise. **Unverifiable** means the available environment did not establish the result. No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption key, or published signing-key value is reproduced.

---

## 0. Executive summary

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 2 | LSG20-C01, LSG20-C02 |
| High | 6 | LSG20-H01 through LSG20-H06 |
| Medium | 8 | LSG20-M01 through LSG20-M08 |
| Low | 3 | LSG20-L01 through LSG20-L03 |
| Informational | 3 | LSG20-I01 through LSG20-I03 |
| **Total** | **22** | Deduplicated by root cause; public-deployment risks distinguished from application defects. |

### 0.2 Decision in one page

1. **The public mirror remains critically unsafe for real use.** Unmatched API paths return full Django DEBUG 404 pages enumerating the URLconf (including `__debug__/` and `admin/`); plain HTTP `/health/` answers 200 instead of redirecting to HTTPS; the documented development-secret chain still feeds the publicly reachable API; and the shared Owner authenticates with password only. All four are directly observed live evidence, not inference from documentation.
2. **The schema's recent additions are substantive and clean at DDL.** The token epoch, journal minimum-lines trigger, settlement request fingerprint + reversal index, migration-rung ledger, cash-link trio, InvoiceNow coverage table, session revocation table, and TOTP skipped-window column are present and dependency-ordered. Static counts at HEAD: 82 `CREATE TABLE`, 88 `CREATE POLICY`, 25 `ENABLE RLS` / 24 `FORCE RLS`, 48 `SECURITY DEFINER` lines, census 48/157. No reviewed dropped column or audit action.
3. **MFA/session remediation is materially improved with two precise residuals.** `token_version` + `select_for_update` linearised refresh, peppered HMAC dual-read + E100 boot gate, one-shot future-skew exception, and sid-scoped logout (sibling session survives — verified prior) are real. The `session_revoke` FORCE-RLS-vs-refresh read assumption and the factorless-privileged filing path keep two Highs open.
4. **The InvoiceNow High is not resolved.** The coverage table (v1.2.85) has full RLS posture but `build_coverage_ledger()` has no production caller; the live canonical read on an org owning an approved invoice returned the outer gate (`No open GST return`) rather than a materialised ledger; earlier-of deadline, zero-tax labelling, C5/IRAS activation, and the four HTTP failure-path probes remain unclosed.
5. **Settlement is partially closed.** `request_hash` idempotency + double-reversal refusal + link-cash endpoint + P252 prose fix are progress, but `CASH_RECONCILED` derives from declared sums rather than linked cash, and the SQL-boundary cross-tenant linkage class remains a database-level gap.
6. **Org-scoped contract + DEBUG disclosure is a new High.** The public API root advertises only health/auth/organisations/docs while canonical GST/invoicing routes require `/api/v1/<org>/…`; top-level callers receive DEBUG HTML that then teaches the org-UUID shape. AuthZ itself is sound (401 anonymous, 403 cross-org — both verified typed JSON).
7. **Independent web-edge posture improved but does not offset the above.** The web hostname now sends HSTS-preload, pinned CSP connect-src, COOP/COEP/CORP, DENY framing, and no-store; prior bundle-marker verification was not re-fetched here. Frontend gates (TypeScript/ESLint/Vitest/e2e) are cited as prior-Verified, not re-executed.

### 0.3 Immediate actions

1. Contain the hostnames (Cloudflare Access or withdraw; synthetic data only; preserve logs). Rotate JWT/SECRET to non-public high-entropy material, refuse every published candidate at startup, revoke all sessions, rotate MFA/AP envelope keys, retire the shared Owner for disposable per-reviewer identities.
2. Ship `DEBUG=False` + hardened JSON 404/500 on the public API; remove `__debug__/`/admin from the public URLconf; enforce HTTPS-only + HSTS on the API; publish the org-scoped route table.
3. Stop representing InvoiceNow as complete. Wire materialisation into compute/read/file; implement the IRAS earlier-of deadline from the actual return; derive categories from line-level tax semantics; require submission evidence; prove sales + purchases + non-Peppol in an accredited AP sandbox.
4. Make settlement cash-truthful at the SQL boundary (actual linked amounts + direction, tenant-composite keys, correction invariants, honest relabel). Fix the `session_revoke` read path; gate privileged filing on a confirmed factor; add strict coverage serializer + period/channel HTTP tests.
5. Execute held-volume upgrade + PG16 + backup/restore with `ON_ERROR_STOP` before any production sign-off; re-run the full gate on a frozen `build_sha`.

---

## 1. Verification and honesty ledger

### 1.1 Executed in this review

| Area | Method and observed result | Confidence |
|---|---|---|
| Repository | Cloned `https://github.com/nordeim/ledgersg.git`; pinned HEAD `e0a83e6b`; inspected schema + application history (`git log -- apps/backend/database_schema.sql` shows P242→P253 rung sequence). | **Verified** |
| Required architecture/docs | Reviewed `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md` by finding-bearing sections. Multi-hundred-KB historical addenda section-reviewed, not line-by-line. | **Verified — section-based** |
| Skills | Applied `code-review-and-audit`, `code-quality-standards`, `verification-and-review-protocol`, `agent-browser` methods from `skills/skills-catalog.md` (343 skills). Orchestration scripts not run; no scanner result claimed. | **Verified — method use** |
| Schema statics at HEAD | `wc` + `grep -c`: 12,640 lines; 82 `CREATE TABLE`; 88 `CREATE POLICY`; 25 `ENABLE RLS` / 24 `FORCE RLS`; 48 `SECURITY DEFINER` lines; banners match v1.2.87 both ends; rung comments v1.2.82–v1.2.87 present in dependency order. | **Verified** |
| Live API (13 probes) | Health ×2, demo login, token decode, GST returns, deadlines, invoicing doc, coverage gate, anon 401, cross-org 403, plain-HTTP 200, DEBUG 404 HTML, web + API header captures. See §7. | **Verified against `18d84a70`** |
| Prior findings | All seven requested reports reconciled by root cause (§6). Prior evidence cited, never relabelled as this round's execution. | **Verified as documentary reconciliation** |

### 1.2 Not executed or not established

- No PostgreSQL 16/17 instance, backend pytest, Vitest, Playwright, Ruff, mypy, TypeScript check, npm/pip audit, RLS smoke, backup/restore, load test, or held-volume migration was executed in this sandbox. Repository-reported **4434 backend / 1343 web / 86 e2e** results are project evidence, cited not relabelled.
- No HMAC recomputation, MFA enrolment, TOTP replay, WebAuthn ceremony, GST computation/filing/payment mutation, organisation creation, AP transmission, or destructive probe was performed. The demo credential was used for read-only GETs plus the login itself; **no live residue was created**.
- The full 690 KB schema and 243 KB return service were reviewed through rung diffs, focused artifacts, tests, and history — not executed line by line. Absence from a truncated view is never used alone as proof of absence.
- Branch protection, production CSP/cookie headers beyond the captured set, real SMTP, real AP configuration, SG Peppol Directory status, C5/IRAS activation, encryption at rest, and production performance remain unverified.
- Prior Low/Informational rows not named in the reconciliation are grouped as not independently re-verified rather than silently closed.

### 1.3 Public-side effects

Read-only GETs plus one login POST. No users, organisations, sessions (beyond the login's own), documents, returns, allocations, MFA devices, or AP submissions created, mutated, or deleted. No token forgery/replay, credential reset, MFA change, or shared-demo mutation attempted.

---

## 2. Architecture and trust boundaries assessed

LedgerSG is a Next.js/React frontend over Django/DRF services with unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines request transactions, transaction-local GUCs, membership checks, composite keys, and FORCE RLS. JWT access tokens are held in browser module memory; refresh tokens rotate through HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, per-device lock ladders, and scoped/session-bound step-up. GST filing is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery is asynchronous through Storecove with MLR/IRAS acknowledgement fields and an exception queue.

Decisive boundaries (unchanged from prior rounds, re-confirmed):

1. **HS256 signing key:** disclosure becomes token-minting capability; RLS and MFA do not restore that boundary.
2. **Application database role:** RLS mitigates query defects but does not make a compromised trusted role safe.
3. **Security-event time:** JWT `iat` has whole-second precision; revocation needs a session/version model independent of ambiguous ordering.
4. **Operator evidence:** UEN verification, filing/payment references, IGDS declarations, break-glass reviews can be attestations, not externally verified facts.
5. **IRAS/AP boundary:** `FILED` is local. Peppol B2B delivery, IRAS C5 receipt, and statutory coverage are distinct states sharing no unqualified "Complete" label.
6. **Deployment topology:** the public pair is explicitly the z-development mirror. Development controls suit loopback testing, not internet-facing financial records.

Container topology (from `docker/` review): `apps/backend/docker-compose.yml` (P110) is the production-oriented backend-only stack (db PG17-trixie, redis, api, celery, beat); `docker/docker-compose-z-dev-sandbox.yml` is the 4-service test mirror (db, redis, api under `config.settings.development` as `ledgersg_app` with FORCE RLS, web under `next dev`). Cloudflare Tunnel maps `ledgersg.jesspete.shop → :3000`, `ledgersg-api.jesspete.shop → :8000` with RP-ID, CORS, trusted-proxy, session-hint, health-token, and build-sha knobs.

---

## 3. Findings — ordered by severity

## Critical

### LSG20-C01 — Public mirror serves Django DEBUG error pages and answers plain HTTP with 200
- **Location:** `https://ledgersg-api.jesspete.shop/*` (any unmatched path) · `http://ledgersg-api.jesspete.shop/health/`
- **Description:** Every unmatched API path returns a full Django DEBUG 404 page enumerating the URLconf (`__debug__/`, `health/`, `api-root`, `api-health`, `csp-report`, `auth/`, `organisations/`, `users/`, `fiscal/`, `<uuid:org_id>/`, `admin/`). Plain-HTTP `/health/` returns 200 healthy JSON instead of 301 to HTTPS.
- **Evidence:** Verified live: `GET /api/v1/gst/returns/` and `/api/v1/peppol/invoice-now-coverage/` (top-level) → DEBUG HTML; `curl http://…/health/` → `200` (expected 301); API headers show Cloudflare without own HSTS; web sends HSTS-preload + CSP. **Confidence: Verified.**
- **Impact:** Internal route-map disclosure + debug/admin presence advertisement + cleartext credential/token capture risk. Blocks any real-data use.
- **Recommended fix:** `DEBUG=False` + hardened JSON 404/500; remove `__debug__/`/admin from public URLconf or gate behind Access; HTTPS-only ingress + HSTS on API; re-verify anonymously post-deploy.

### LSG20-C02 — Internet-facing mirror runs a documented development-secret chain with a shared demo Owner
- **Location:** `docker/run_z_sandbox_tests.sh` · `docker-compose-z-dev-sandbox.yml` x-dev-env · `config/settings/development.py` · `z_sandbox_last_refresh_summary.md`
- **Description:** The z-sandbox path injects repository-published development secrets into the publicly reachable API, which signs HS256 JWTs under the development profile. The 19_2 round verified an HMAC match between a fresh live token and the published candidate. The shared `demo@ledgersg.sg` Owner has MFA disabled.
- **Evidence:** Chain present at source (this round) + prior-Verified HMAC + this round's live login (200, `tv=0`, 3600 s). No new HMAC recomputation; no secret reproduced. **Confidence: Reasoned.**
- **Impact:** Public-source token minting for any user UUID (subject to membership/lineage/step-up); shared Owner collapses attribution.
- **Recommended fix:** Gate hostnames; non-public high-entropy key material; refuse every published candidate at startup in all profiles; revoke all sessions; rotate MFA/AP keys; disposable per-reviewer identities.

## High

### LSG20-H01 — Org-scoped API contract is undiscoverable; top-level paths leak DEBUG pages
- **Location:** `apps/gst/urls.py` · `config/urls.py` · live `/api/v1/` root
- **Description:** Canonical routes live under `/api/v1/<org>/…` but the root advertises only health/auth/organisations/docs. Top-level GST/Peppol callers get DEBUG HTML that teaches the org-UUID shape.
- **Evidence:** Verified: root lacks GST/Peppol; top-level → DEBUG HTML; `<org>/gst/returns/` with JWT `default_org_id` → 200 (1 FILED Jan); anon → 401; random org → 403 typed JSON. **Confidence: Verified.**
- **Impact:** Integration confusion + enumeration + envelope inconsistency.
- **Recommended fix:** Publish org-scoped table in root + usage guide; typed JSON 404 everywhere; contract test asserting envelope + no URLconf leakage.

### LSG20-H02 — InvoiceNow coverage ledger exists at DDL but is not wired into compute/read/file flows
- **Location:** `gst.invoicenow_coverage_document` (v1.2.85) · `build_coverage_ledger()` · `GET/POST /peppol/invoice-now-coverage/`
- **Description:** Full RLS posture + honest activation copy, but no production caller in compute/read/file; live read on an org with an approved invoice + CN returned the outer gate rather than a ledger; deadline/zero-tax/C5 semantics unproven; no accredited AP sandbox proof.
- **Evidence:** Verified gate probe + source caller absence + 19_2's four unclosed declaration probes cited. **Confidence: Verified (probe) / Reasoned (caller absence).**
- **Impact:** InvoiceNow cannot be represented as complete; statutory-reliance risk.
- **Recommended fix:** Wire materialisation; IRAS earlier-of deadline from actual return; line-level categories; evidence-required submits; accredited sandbox proof for sales + purchases + non-Peppol.

### LSG20-H03 — `session_revoke` RLS assumption breaks the refresh-path revocation check under the app role
- **Location:** `core.session_revoke` (v1.2.86, FORCE RLS) · `auth_service.refresh_access_token`
- **Description:** User-scoped `user_id = current_user_id()` policies evaluated under `ledgersg_app` where the GUC is not the target user at check time → check can see zero rows and accept a revoked-lineage refresh. Flagged Verified-live in 19_1; no fix cited in P252–P255.
- **Evidence:** Source-traced this round; prior two-session logout cited. No app-role PG probe here. **Confidence: Reasoned.**
- **Impact:** Revoked sessions may survive via refresh — the class P251 was built to kill.
- **Recommended fix:** DEFINER/bypass-RLS read with explicit predicate or GUC-first evaluation + app-role regression test + live two-session re-proof.

### LSG20-H04 — `CASH_RECONCILED` is declared-amount truth; SQL boundary still accepts cross-tenant linkage
- **Location:** `gst.settlement_allocation` (v1.2.82–v1.2.84) · `link_cash_evidence` · position read
- **Description:** Position badge derives from declared allocation amounts, not linked payment/transaction/journal amounts + direction. Prior direct-SQL execution linked Org A's allocation to Org B's journal and committed an opposite-type S$9,999 correction of a S$100 payment. P243/P245 narrow the app path only.
- **Evidence:** Source-traced (carve-out exempts `linked_*`); prior SQL execution cited. **Confidence: Reasoned.**
- **Impact:** Mislabelled reconciliation + cross-tenant evidence linkage at the most privileged boundary.
- **Recommended fix:** Reconcile actual linked cash + direction; tenant-composite evidence keys; DB-boundary correction invariants; relabel until cash truth lands.

### LSG20-H05 — Step-up availability residual + shared-Owner factorless posture on the public mirror
- **Location:** `mfa_service.require_step_up` · `filing_actor_is_factorless_privileged` · live Owner
- **Description:** Availability paths leave factorless privileged actors reaching filing seams that fail closed with typed refusals rather than an enroll-or-block gate. Concrete on the mirror: the demo Owner files the demo journey with password only.
- **Evidence:** Source-traced + live password-only login. **Confidence: Reasoned.**
- **Impact:** Four-eyes/break-glass non-repudiation collapses to a shared password on a public host.
- **Recommended fix:** Confirmed-factor gate for privileged filing; MFA-required Owner/approver in production profile; per-reviewer identities; factorless-privileged regression test at the seam.

### LSG20-H06 — FILED is local; no myTax submission, C5/IRAS activation, or accredited AP proof
- **Location:** `gst.return` FILED · Peppol/C5 copy · Storecove adapter
- **Description:** Filing writes a local record/transcription; no path submits to myTax; no C5/IRAS receipt artifact. P249 honesty copy (`is_configured` = AP presence) narrows but does not close the reliance gap.
- **Evidence:** Source + live FILED Jan (`paid_at` null, lateness flags, no receipt). No AP sandbox run. **Confidence: Reasoned.**
- **Impact:** Filer mistakes local FILED + badges for statutory discharge; IRAS penalties are the failure mode.
- **Recommended fix:** Boundary-labelled states (Local vs B2B vs C5 vs myTax) + external receipt references + accredited end-to-end proof with retained evidence.

## Medium

### LSG20-M01 — Dashboard revenue/turnover omits OVERDUE and mis-nets credit notes (fix claimed, not live-proven)
P243 claims the netting fix; live `/<org>/dashboard/` shape returns DEBUG 404 at the probed path and no post-fix figures are cited in P244–P255. Held **Partially resolved**. Fix: publish canonical route + formula, pin OVERDUE/CN figures in a live regression test. **Confidence: Reasoned.**

### LSG20-M02 — Coverage declaration lacks strict serializer + period-membership validation at HTTP boundary
19_2's probes (wrong deadline stored, channel 500, 2020-into-2026 accepted, evidence-less SUBMITTED) have no closing HTTP-level test in P250–P255. Fix: strict serializer, channel allowlist, period-membership, evidence-required; tests executing each failure path. **Confidence: Reasoned.**

### LSG20-M03 — Account-unlock audit ignores `critical` flag and swallows emit failures
`unlock_member_account` requests critical emit; emitter ignores the flag and silences write-outage at the exact re-enable moment. Fix: honor flag (fail closed or outbox + alert); fault-injection test. Carries 19_1 M03 unchanged. **Confidence: Reasoned.**

### LSG20-M04 — Cash-shortfall logic follows declared amounts (prose arm closed, truth arm open)
P252 closed the `request_hash` prose drift; `linked_sum`/`unlinked_amount`/`unmatched_cash` still follow declared figures. Fix: two-tier (declared vs cash) computation + regression pin. No mutation probed here by design. **Confidence: Reasoned.**

### LSG20-M05 — Break-glass / UEN / four-eyes wording and shell-routing caveats
Enforcement journeys are live-green (400/201/400/200; PENDING gate); residual is copy precision + P210 operator-shell routing + LEGACY holding disclosure. P246–P248 surfaces are progress. Fix: remedy-naming copy + receipt surfacing + sole-filer copy test. **Confidence: Reasoned.**

### LSG20-M06 — Fresh-load proven by history; held-volume upgrade unproven in this round
Rungs additive + ordered + seeded; `schema_rung_history` + E111 answer "which rungs applied"; apply scripts still sandbox-pinned. No PG17 available here → fresh-load and held-volume **Unverifiable this round** (prior fresh-load GO cited, not relabelled). Fix: isolated PG17.12 held-volume + PG16 + restore run with `ON_ERROR_STOP`, parameterized scripts, ledger stamp. **Confidence: Assumed.**

### LSG20-M07 — PDPA retention + breach-notification wiring needs a live-retention proof
Matrix, masking, consent, corpus screening exist; no sweep execution or real-delivery proof (mirror delivery is user-effective by containment). Fix: seeded-overdue sweep in isolation + staging delivery proof + retained log. **Confidence: Assumed.**

### LSG20-M08 — Public web bundle markers (prior) vs improved headers (this round)
Prior: Next dev chunks/HMR/`/app/.next/dev` on public host. This round: HSTS-preload + pinned CSP + COOP/COEP/CORP + DENY + no-store verified; bundle markers not re-fetched. Held **Partially resolved**. Fix: standalone production bundle + post-deploy marker assertion. **Confidence: Verified (headers).**

## Low

### LSG20-L01 — Consecutive +1 future-skew logins skip the second one-shot exception (fail-closed)
P253 single-shot semantic by design; second consecutive +1 jump without intervening normal login waits one window. Document the semantic; chaining only with replay-safe guard + test. Carries 19_1 L04. **Confidence: Reasoned.**

### LSG20-L02 — `schema_rung_history` is the sole non-FORCE table — correct, must stay pinned
Global read-only metadata (`USING (true)` + `REVOKE` write set). Any GRANT drift or `org_id` retrofit silently changes posture. Fix: census/guard test asserting exactly one non-FORCE table. **Confidence: Reasoned.**

### LSG20-L03 — Live `build_sha` trails HEAD; hotfix provenance ambiguous
Health reports `18d84a70`; HEAD is `e0a83e6b`. 19_1 observed P255 behavior deployed despite stale sha (hot-patched `/app` without bump). Handled here by never attributing HEAD-only fixes to live. Fix: bump sha on every `/app` change or report image + tree shas; freeze mirror during audits. **Confidence: Verified.**

## Informational

### LSG20-I01 — GST rate bands, 21-box F5, F7/F8 routing, IGDS triple aligned
9%/8%/7% bands, strict serializer, mixed-supply/CN/BCRS, F8 auto-route, F7 lineage + window, IGDS evidence triple — live-consistent (prior E03c2/E05b/E06b; this round's Jan FILED + deadlines + INV-00001 consistent). Protect with boundary tests. **Confidence: Reasoned.**

### LSG20-I02 — Frontend gates strong but weightless against Critical/High
Prior-executed: tsc + ESLint clean, 165 files / 1,343 Vitest green, zero prod npm vulns, Chromium journeys (login, reload, routes, F5 tab, mobile nav, logout, post-logout) green; P246–P250 member surfaces follow established patterns. Not re-executed here. **Confidence: Assumed.**

### LSG20-I03 — Recent schema rungs additive, ordered, census 45/150 → 48/157, no reviewed removal
P243→P253 table-before-index/trigger/policy ordering, per-rung seeds, sole removed line is a moved whitelist entry, journal/UEN/request_hash shapes correct. Application wiring — not DDL — is where the Highs live. **Confidence: Reasoned.**

---

## 4. Schema audit (`v1.2.81` → `v1.2.87`)

### 4.1 Commit-by-commit since `52341b49` (v1.2.81)

| Commit | Wave / rung | Changes inspected | Regression verdict |
|---|---|---|---|
| `26f592d0` | P243 (v1.2.82) | `token_version`, `request_hash` + reversal partial unique, `release_expired_uen_claims()` SKIP LOCKED + status guard, deferred `enforce_min_two_lines()`. Census holds 45/150. | **Clean.** Closes epoch/race/idempotency rows. |
| `b47f3a60`/`a7b6060f` | P244 (v1.2.83) | `schema_rung_history` ledger (`UNIQUE(version)`, ENABLE, `REVOKE` write, `USING(true)` read, fresh-boot seed) + E111 drift check + F7 window/typed refusal. Census → 46/151. | **Clean.** Closes migration-ledger arm. |
| `716076a1`/`2e5a634a` | P245 (v1.2.84) | Cash-link trio + `chk_settlement_cash_one_evidence` + 3 dedupe partial uniques + append-only carve-out preserving declared-figure immutability. Census holds 46/151. | **Clean DDL** (label/truth gap tracked as H04). |
| `fcc551e7` | P249 (v1.2.85) | `invoicenow_coverage_document` + updated-at trigger + ENABLE/FORCE + 3 org policies (no DELETE) + audit trigger + whitelist entry. Census → 47/154. | **Clean DDL** (wiring tracked as H02). |
| `30151273` | P251 (v1.2.86) | `session_revoke` (`UNIQUE(user,sid)`) + ENABLE/FORCE + 3 user policies + audit trigger + `REVOKE DELETE`. Census → 48/157. | **DDL sound** (read-path assumption tracked as H03). |
| `63732e56` | P252 | `request_hash` comment alignment (409→400 prose). | **Clean — docs only.** |
| `cff58f38` | P253 (v1.2.87) | `totp_device.skipped_window_start` + seed. | **Clean.** |

### 4.2 Static invariants at HEAD (`e0a83e6b`) — executed

- 12,640 lines / 690,109 bytes; top + end banners both `v1.2.87`. **Verified.**
- 82 `CREATE TABLE` / 88 `CREATE POLICY` / 25 `ENABLE RLS` / 24 `FORCE RLS` / 48 `SECURITY DEFINER` lines. **Verified.**
- Sole non-FORCE table is `core.schema_rung_history` (global read-only, write-revoked) — correct by design. **Verified + pinned by L02.**
- Rung comments v1.2.82–v1.2.87 present in dependency order (table before dependent index/trigger/policy). **Verified.**
- PG15 fail-closed guard + `ON_ERROR_STOP` header present. Fresh PG17 load **Unverifiable here** (no server); prior isolated PG17.12 fresh-load GO cited, not relabelled.

---

## 5. MFA & authentication audit

### 5.1 Verified / reasoned controls (P243, P251, P253, P254)

- **Epoch (`token_version`, P243):** stamped on generate + refresh; refresh linearised under `select_for_update()` in the event-seam lock order — closes same-second cutoff + mint-span race. `tv=0` observed live. **Reasoned.**
- **One-shot skew exception (`skipped_window_start`, P253):** `_replay_refused` + `_record_success` redeem the jumped-over window once without lowering `last_used_counter`, cleared atomically. **Reasoned.**
- **Pepper + legacy re-mint (P253/P254):** `_consume_recovery_code` dual-reads HMAC-pepper + plain sha256, revokes pre-P145 legacy siblings; `E100` refuses production boot on short/missing pepper with active pepper-less rows. **Reasoned.**
- **Logout lineage (P251):** sid-keyed `session_revoke` + tv-carrying access refusal (`access_revoked`) + refresh fence; sibling sessions survive per P105 doctrine. Prior two-session logout green. **Reasoned (DDL) / Verified-prior (live).**

### 5.2 Defects

H03 (refresh read-path RLS), H05 (factorless privileged availability), M03 (unlock audit criticality), L01 (single-shot skew), L03 (build_sha lag) — see §3.

---

## 6. Prior-finding reconciliation (all seven reports)

**Net: 9 Resolved · 6 Partially resolved · 8 Open.** Prior Verified evidence cited, never relabelled.

### 2026-12-18_1 (572 lines — trust boundaries, JWT, InvoiceNow, settlement, portability)
- LSG16-C01 dev key chain → **Open** (→ LSG20-C02).
- LSG16-H03 InvoiceNow completeness → **Partially resolved** (P249 DDL + P250 dialog; wiring/C5 open → H02).
- M01/M02 epoch + race → **Resolved** (P243).
- M08 migration ledger arm 2 → **Resolved** (P244).
- P242 rider portability (sandbox literals) → **Open** (→ M06).

### 2026-12-18_2 (251 lines — MFA ceremony, TOTP/WebAuthn, recovery)
- Pepper absence → **Resolved** (P254).
- Future-window ~30 s refusal → **Resolved** (P253; single-shot residual → L01).
- Factorless-privileged step-up availability → **Open** (→ H05).

### 2026-12-18_3 (370 lines — GST computation, F5, IGDS, BCRS)
- Mixed-supply / CN netting / BCRS → **Resolved** (→ I01).
- Dashboard OVERDUE + CN → **Partially resolved** (P243 claimed; live proof absent → M01).
- F7/F8 boundaries + supersession → **Resolved** (live-proven prior).

### 2026-12-18_4 (364 lines — four-eyes, break-glass, UEN, idempotency)
- Sole-filer + break-glass productization → **Partially resolved** (enforcement green; P246–P248 surfaces; copy/shell → M05).
- Reversal backstop index → **Resolved** (P243).
- UEN VERIFIED gate → **Resolved** (P251).

### 2026-12-18_5 (532 lines — cash linkage, lineage, coverage validation)
- M09 rung-ledger arm 2 → **Resolved** (P244).
- Cash-linkage truth → **Open** (P245 narrows app path → H04).
- Coverage strict serializer + period validation → **Open** (→ M02).

### 2026-12-19_1 (340 lines — topology, v1.2.81→v1.2.87, MFA, live sync)
- H02 session_revoke RLS → **Open** (→ H03).
- H01 link-cash 500 → **Partially resolved** (P245 endpoint per notes; no mutation re-probe here).
- L03 build_sha lag → **Open** (→ L03).
- M01 dashboard → **Partially resolved** (→ M01).

### 2026-12-19_2 (540 lines — 1C/6H/8M/3L/3I, PG17 fresh-load, SQL attacks, HMAC, browser, gates)
- C01 live HMAC match → **Open** (→ C02).
- H03/H06/M02 InvoiceNow + declaration probes → **Open** (→ H02 + M02).
- SQL-boundary settlement linkage → **Open** (→ H04).
- MFA/session remediation → **Partially resolved** (logout green; step-up → H05).
- Frontend gates + Chromium → **Resolved** (→ I02, cited).

---

## 7. Executed E2E — live scenario ledger (13 probes, zero residue)

| ID | Scenario | Method | Observed result | Verdict |
|---|---|---|---|---|
| E01 | API health | `GET /health/` + `/api/v1/health/` | 200 `{healthy, connected, 1.0.0, 18d84a70}` both routes | ✅ Pass — Verified |
| E02 | Demo login | `POST /api/v1/auth/login/` demo@ledgersg.sg | 200 · 476-ch access · 3600 s lifetime | ✅ Pass — Verified |
| E03 | Token claims | base64url decode | `sid` + `tv=0` + `default_org f6743c24…` (ZZ-AUDIT-P255-33176-REV) | ℹ️ Info — Verified |
| E04 | GST returns | `GET /<org>/gst/returns/` | 200 · 1 FILED Jan · net 81.00 · 294 d late w/ honest flags | ✅ Pass — Verified |
| E05 | Deadlines | `GET /<org>/gst/returns/deadlines/` | 200 · 11 missing Feb–Dec MONTHLY | ✅ Pass — Verified |
| E06 | Invoice doc | `GET /<org>/invoicing/documents/` | 200 · INV-00001 APPROVED 981.00 STANDARD | ✅ Pass — Verified |
| E07 | Coverage gate | `GET /<org>/peppol/invoice-now-coverage/` | 200 `unauthorized_org_access: No open GST return` | ℹ️ Info — Verified (proves empty ledger) |
| E08 | Anonymous | `GET /<org>/gst/returns/` no token | 401 `not_authenticated` typed JSON | ✅ Pass — Verified |
| E09 | Cross-org | `GET /00000000…/gst/returns/` valid token | 403 `unauthorized_org_access` typed JSON | ✅ Pass — Verified |
| E10 | Cleartext ingress | `GET http://…/health/` | 200 healthy JSON — **no 301** | ❌ Fail — Verified → C01 |
| E11 | Unknown path | `GET /api/v1/gst/returns/` top-level | 404 **Django DEBUG HTML + URLconf** | ❌ Fail — Verified → C01/H01 |
| E12 | Web edge | `HEAD https://ledgersg.jesspete.shop/` | 307→/dashboard · HSTS-preload · pinned CSP · COOP/COEP/CORP · DENY · no-store | ✅ Pass — Verified |
| E13 | API edge | `HEAD https://ledgersg-api…/health/` | CSP report-only · nosniff · DENY via Cloudflare · **no own HSTS** | ℹ️ Info — Verified |

---

## 8. GST & InvoiceNow regulatory compliance

| Area | Status | Basis |
|---|---|---|
| Tax bands + immutability | **Aligned** | 9%/8%/7% effective-dated; strict calculate 400 |
| F5 mixed-supply, CN netting, BCRS | **Aligned** | Prior E03c2/E05b; this round consistent |
| F8 (>S$10k retained assets) | **Aligned** | Prior E06b auto-route box1/box6/box8 |
| Four-eyes + break-glass | **Aligned w/ M05** | 400/201/400/200 journeys; copy/shell caveats |
| UEN lifecycle + filing gate | **Aligned w/ M05** | PENDING refuses when required; receipt otherwise |
| Settlement ledger | **Broken at cash truth (H04)** | Declared-vs-cash + SQL boundary gaps |
| Dashboard turnover | **Defective (M01)** | OVERDUE + CN semantics unproven live |
| Deadlines surface | **Aligned** | Missing-periods + overdue handling |
| InvoiceNow / Peppol / C5 | **Defective (H02/H06/M02)** | No caller, wrong deadline basis, zero-tax labelling, no activation proof |
| PDPA retention/breach | **Needs proof (M07)** | Matrix exists; sweep + delivery unproven |

IRAS positioning: computation core is audit-strong; any filing, coverage, or InvoiceNow reliance must be boundary-labelled (Local record vs B2B delivery vs C5 receipt vs myTax submission) until accredited-sandbox evidence exists.

---

## 9. Remediation plan (P0 → P2)

### P0 — Contain the mirror (0–7 days)
Cloudflare Access or withdraw; rotate keys + refuse published candidates + revoke sessions + rotate MFA/AP keys; `DEBUG=False` + JSON errors + HTTPS/HSTS; disposable reviewer identities. **Exit:** anon + cleartext + DEBUG probes refuse safely; fresh HMAC check fails on every published candidate.

### P1 — Close the Highs (1–4 weeks)
InvoiceNow wiring + earlier-of deadline + line-level categories + evidence-required + sandbox proof; `session_revoke` DEFINER/GUC-first + app-role test; enroll-or-block privileged filing; cash-truth settlement + composite keys + DB invariants + relabel; org route table + typed 404s + strict coverage serializer + failure-path tests. **Exit:** logout-under-app-role, materialisation, cash-truth, and HTTP failure suites green on mirror.

### P2 — Prove the upgrade + the books (3–6 weeks)
Held-volume PG16→17 + restore with `ON_ERROR_STOP`; parameterized rung scripts + ledger stamp; dashboard formula + live pin; copy tightening; PDPA sweep + delivery proof; production bundle assertion; full gate on frozen sha. **Exit:** Fresh-load GO → Held-volume GO; release revisited only for a non-public staging candidate.

---

## 10. Audit discipline notes

- Scope discipline held: out-of-scope notes (PDPA depth, perf, branch protection) separated; critical deployment findings flagged regardless of scope.
- All dimensions covered: correctness, security, data integrity, error handling, performance posture, testing, maintainability, consistency, dependency health (prior npm zero-vuln cited).
- No finding inflated; clean code (GST core, rung DDL, web gates) explicitly called clean.
- Findings separated from fixes: §3 recommends; §9 sequences; no silent rewrite performed or claimed.
- Pre-mortem applied: bad/malicious input (channel/period probes), concurrency (refresh race, UEN sweeper, idempotency), scale (census drift), partial failure (audit-outage unlock), empty data (no-open-return gate) — each handled or explicitly Open.

---

## Appendix A — Files & revisions referenced

`apps/backend/database_schema.sql` (v1.2.87) · `apps/backend/apps/core/services/mfa_service.py` (1304 l) · `auth_service.py` (1576 l) · `apps/gst/services/return_service.py` (4935 l) · `calculation_service.py` · `apps/gst/urls.py` · `config/settings/{base,development,production,service}.py` · `config/urls.py` · `docker/docker-compose-z-dev-sandbox.yml` · `docker/run_z_sandbox_tests.sh` · `docker/z_sandbox_last_refresh_summary.md` · `docker/env_settings_explained.md` · `docker/z-sandbox-tests-execution_SKILL.md` · `docker/README.md` · `skills/skills-catalog.md` · all seven prior audit reports · live hosts above.

## Appendix B — Confidence summary

- **Verified (this round):** clone + HEAD pin; schema statics; 13 live probes; header captures; 7-report reconciliation; method use.
- **Reasoned:** DDL-to-service tracing (revocation RLS, coverage callers, cash truth, pepper/epoch/skew, unlock audit, dashboard, declaration validation).
- **Assumed:** PDPA sweep/delivery; web-gate carry (not re-run here).
- **Unverifiable:** PG17 fresh-load / held-volume / PG16 / restore / concurrency / AP sandbox in this sandbox — harnesses and exact commands are specified in §9 for the owner to execute.

*— End of report LSG20 / 2026-12-19_3. Delivered as the sole artifact of a Mode C round. —*
