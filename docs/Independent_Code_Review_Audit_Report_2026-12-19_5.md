# LedgerSG — Independent Code Review, Schema / MFA / GST / InvoiceNow Audit, Prior-Finding Reconciliation and Live Edge Validation

| Field | Value |
|---|---|
| Report ID | **LSG21 / 2026-12-19 follow-up** |
| Mode | **Mode C — independent audit/review.** No LedgerSG source, schema, credential, MFA device, or accounting record was modified. |
| Repository | `https://github.com/nordeim/ledgersg`, `main` @ **`b98073d99e449238a11d8c92d4d62c8b3e02655d`** |
| Source access | Pinned GitHub API, Raw and commit-patch reads. **A local `git clone` was not performed in this execution environment.** No full-workspace scan or local suite execution is claimed. |
| Live API build | **`18d84a70`**, returned by both public health routes |
| Source/live relationship | HEAD is newer and its tip adds an audit document. Live findings are never silently attributed to HEAD; HEAD-only source defects are not claimed as freshly reproduced live defects. |
| Schema | `apps/backend/database_schema.sql` **v1.2.87**; documented census **48 domain objects / 157 policies** |
| Public targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,4,5}.md` and `2026-12-19_{1,2}.md` (all seven requested) |
| Additional secondary evidence | `2026-12-19_3.md` (LSG20), present at current HEAD and used only to avoid carrying superseded states forward |
| Release decision | **NO-GO for real credentials, customer data, statutory books, production filing, or mandatory InvoiceNow reliance on the public mirror. Contained synthetic-demo use only after external-access containment.** |
| Schema decision | **No regression found in the reviewed v1.2.82–v1.2.87 patches. Conditional source-level result only.** This round did not execute PostgreSQL, a held-volume migration, PG16 compatibility, or backup/restore. |

> Engineering review, not legal advice, IRAS certification, an accredited InvoiceNow assessment, or a penetration test. **Verified** means directly observed through a current-source fetch or executed HTTP request in this review. **Reasoned** means traced through current source/history, with earlier execution explicitly cited where relevant. **Assumed** identifies a stated premise or project evidence not re-run. **Unverifiable** means this environment could not establish the result. No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption key, or published signing-key value is reproduced.

---

## 0. Executive summary

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 2 | LSG21-C01, LSG21-C02 |
| High | 6 | LSG21-H01 through LSG21-H06 |
| Medium | 8 | LSG21-M01 through LSG21-M08 |
| Low | 3 | LSG21-L01 through LSG21-L03 |
| Informational | 3 | LSG21-I01 through LSG21-I03 |
| **Total** | **22** | Deduplicated by root cause; deployment risk, code defects, and assurance gaps are distinguished. |

### 0.2 Decision in one page

1. **The public mirror remains unsuitable for real use.** Current source selects development settings with `DEBUG=True`; the public Django administration login is directly reachable; the development profile publishes fixed JWT/envelope secrets; and earlier same-build evidence records DEBUG error pages, cleartext health, and a live HMAC match. The exact current key and DEBUG-404 body were not re-established here and are labelled accordingly.
2. **The most important new source confirmation is that the link-cash route is still broken at HEAD.** The P245 patch and unchanged current blob show UUID path values being cast again, while `return_id` is ignored. This is not merely a missing test or a historical live incident.
3. **The recent schema work is substantive, not cosmetic.** Token epochs, journal minimum-line enforcement, idempotency fingerprints, reversal uniqueness, migration history, cash-link columns, InvoiceNow coverage, session revocation, and TOTP skipped-window state are real additions. The reviewed patches are additive and ordered. The largest remaining risks sit in service/HTTP deployment wiring and direct-SQL invariants.
4. **MFA is materially stronger but not closed.** TOTP anti-replay, lock ladders, scoped/session-bound step-up, one-shot future-window recovery, recovery-code HMAC peppering and token epochs are present. The refresh-path FORCE-RLS revocation assumption and factorless privileged development posture remain High.
5. **InvoiceNow is not complete for the current IRAS obligation.** IRAS requires covered supplies and purchases, including non-Peppol documents and credit notes, by the earlier of the actual GST return filing date and filing due date. Current code instead compares document due date with return due date and calls every zero-GST document zero-rated. Materialisation is not invoked in the reviewed read path.
6. **Settlement remains partial.** Idempotency and double-reversal controls improved, but cash reconciliation is not actual-cash truth, tenant/evidence invariants are incomplete at direct SQL, and the link-cash HTTP route is defective.
7. **The previous seven reports are not all resolved.** Epoch/refresh linearisation, recovery peppering, rung history, F7/F8 core behavior, reversal backstop, UEN statutory gate, and strict calculation/report parameters have strong closure evidence. Public secrets/runtime, refresh revocation, InvoiceNow, cash truth, link-cash, strict coverage declarations, and build provenance remain open or partial.

### 0.3 Immediate actions

1. Gate or withdraw both hostnames; keep synthetic data only. Rotate JWT/MFA/AP/recovery secrets, reject every published candidate at startup, revoke all sessions, and retire the shared Owner.
2. Deploy `DEBUG=False`, production Next.js, typed JSON errors, HTTPS-only/HSTS and Secure cookies. Remove public admin/debug-toolbar routes.
3. Fix link-cash UUID/return scoping and add HTTP-level tests. Close the refresh revocation read under `ledgersg_app` FORCE RLS with a two-session regression test.
4. Stop representing InvoiceNow as complete. Wire materialisation, implement the actual-filing-date deadline and line-level tax categories, validate declarations, require evidence, and prove sales/purchases/non-Peppol flows in an accredited AP sandbox.
5. Separate declared settlement from actual cash reconciliation and enforce tenant/evidence/correction invariants at the SQL boundary.
6. Execute held-volume PG17, supported PG16, and backup/restore tests with `ON_ERROR_STOP`; freeze the deployed SHA and re-run all gates with raw logs.

---

## 1. Verification and honesty ledger

### 1.1 Executed or directly observed in this review

| Area | Method and observed result | Confidence |
|---|---|---|
| Repository revision | GitHub `main` commit API returned `b98073d99e449238a11d8c92d4d62c8b3e02655d`; recent history and file-specific commits reviewed. | **Verified** |
| Required architecture documents | `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, and `API_CLI_Usage_Guide.md` reviewed through current Raw/API reads and finding-bearing sections. Multi-hundred-KB historical addenda were not represented as line-by-line reads. | **Verified — section-based** |
| Docker/tunnel documents | `docker/README.md`, `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`, `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`, and the Compose file reviewed. | **Verified — section-based** |
| Skills | Applied `code-review-and-audit`, `verification-and-review-protocol`, `security-and-hardening`, and `webapp-testing` methods from `skills/`. Their orchestration scripts were not run and no scanner result is claimed. | **Verified — method use** |
| Schema history | Current commit patches/history inspected for P243, P245, P249, P251, P253 and adjacent waves; current blob identity checked for the P245 link-cash view. | **Verified** |
| MFA/auth source | `mfa_service.py`, `authentication.py`, auth history, middleware and production/development settings reviewed. | **Verified — current source** |
| GST/InvoiceNow source | Coverage service/views/serializers, GST views/history, dashboard service/history and return-service patches reviewed. | **Verified — current source** |
| Live unauthenticated edge | Two HTTPS health routes, plain-HTTP health content, API root, public admin login, web login and one unmatched route attempted. See §7. | **Verified within tool limits** |
| IRAS/PDPC requirements | Current primary IRAS InvoiceNow, F5/F8, F7 and F8 cancellation guidance plus PDPC breach guidance consulted. | **Verified — primary documentation** |
| Prior findings | All seven requested reports reconciled by root cause; LSG20 used only as additional secondary evidence. | **Verified — documentary reconciliation** |

### 1.2 Not executed or not established

- **No local clone, PostgreSQL 16/17 instance, Docker daemon, backend pytest, Vitest, Playwright, Ruff, mypy, TypeScript check, npm/pip audit, RLS smoke, load test, held-volume migration, or backup/restore was executed.** Project-reported **4,434 backend / 1,343 web / 86 E2E** results and earlier independent results are cited, not relabelled.
- **No demo login, token issuance/decoding, HMAC recomputation, authenticated GET, MFA enrolment, TOTP replay, WebAuthn ceremony, GST computation/filing/payment mutation, organisation creation, coverage declaration, link-cash request, AP transmission, or destructive probe was performed.** The available web transport is GET-only and no interactive browser driver is available.
- The supplied demo credentials were therefore **not used**. No live users, sessions, organisations, documents, returns, allocations, MFA devices, or AP submissions were created or changed.
- The full 690 KB schema and 243 KB return service were assessed through current history, focused source, patches, tests, and earlier direct-SQL/fresh-load evidence—not represented as a fresh full-file execution or line-by-line audit.
- Exact current DEBUG-404 response body, final plain-HTTP redirect chain, deployed JavaScript bundle markers, real SMTP/AP delivery, C5/IRAS activation, SG Peppol Directory status, and production performance remain unverified.

### 1.3 Evidence carried from earlier reports

Earlier live HMAC matches, FORCE-RLS refresh resurrection, link-cash HTTP 500, declaration failure probes, direct-SQL settlement attacks, fresh PostgreSQL 17 loads, frontend suites, and Chromium journeys are identified as **secondary execution evidence**. They inform severity and reconciliation but are never called this round's execution.

---

## 2. Architecture and trust boundaries assessed

LedgerSG is a Next.js/React frontend over Django/DRF services with unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines request transactions, transaction-local GUCs, membership checks, and FORCE RLS. JWT access tokens live in browser module memory; refresh tokens rotate through HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, per-device lock ladders, and scoped/session-bound step-up. GST filing is a local statutory-record/transcription workflow. Peppol delivery is asynchronous through Storecove, with acknowledgement and exception records.

Decisive boundaries:

1. **HS256 signing key:** disclosure can become token-minting capability; RLS and MFA do not restore that boundary.
2. **Application database role:** RLS mitigates application query defects but does not make a compromised trusted role safe. Superuser/BYPASSRLS serving would remove the intended boundary.
3. **Pre-auth GUC context:** login/refresh/membership routes do not automatically have an org or target-user context. Every RLS-protected read must establish the correct transaction-local identity or use a deliberately scoped definer.
4. **Security-event time:** whole-second JWT `iat` comparisons are insufficient for same-second revocation; the token epoch is the correct additional control.
5. **Operator evidence:** UEN verification, filing/payment references, IGDS declarations and break-glass reviews are attestations unless backed by external evidence.
6. **IRAS/AP boundary:** local `FILED`, Peppol B2B delivery, IRAS C5/InvoiceNow receipt and myTax submission are distinct states.
7. **Deployment topology:** the public pair is a development mirror. `apps/backend/docker-compose.yml` is the production-oriented backend-only stack; `docker/docker-compose-z-dev-sandbox.yml` is the four-service development mirror behind Cloudflare Tunnel.

### 2.1 Container and tunnel reality

The z-mirror contains PostgreSQL 17, Redis, Django under `config.settings.development` as `ledgersg_app`, and Next.js development serving. Code is copied at image build and the repository is mounted read-only for tests. Cloudflare Tunnel maps the web hostname to port 3000 and API to port 8000. CORS, trusted proxies, WebAuthn RP ID/origin, health detail token, build SHA and session-hint domain are runtime knobs. Those knobs do not convert the mirror into a production deployment.

The canonical runner verifies the 48/157 census, seeds synthetic substrate, then runs backend, web and E2E suites sequentially. It uses a superuser for backend tests while serving uses `ledgersg_app`; this difference explains why service-only green suites missed FORCE-RLS and HTTP boundary defects. App-role HTTP and direct-SQL tests are therefore release requirements, not optional extras.

---

## 3. Findings — ordered by severity

## Critical

### LSG21-C01 — Internet-facing mirror exposes development runtime and Django administration

- **Location:** `docker/docker-compose-z-dev-sandbox.yml`; `config/settings/development.py`; public API host.
- **Description:** The tunnel is explicitly a development mirror with `DEBUG=True`, debug toolbar, development token lifetimes and an opt-in Django admin route. The public admin login is reachable. Prior same-build probes also observed DEBUG 404 pages and plain-HTTP health without a redirect.
- **Evidence:** Current Compose selects development settings; `development.py` sets `DEBUG=True`; `config/urls.py` mounts admin when enabled; this review directly retrieved the public Django administration login. Plain-HTTP content was returned through the fetch tool, but its redirect chain is unavailable, so the no-redirect arm is cited from LSG20 rather than re-claimed. **Confidence: Verified for current source/admin; Reasoned for the earlier DEBUG/no-redirect details.**
- **Impact:** Internal route disclosure, cleartext credential/token risk and unnecessary admin/debug attack surface. Blocks real data and credentials.
- **Recommended fix:** Gate or withdraw the hostnames; serve production Django with `DEBUG=False`; remove admin/debug-toolbar from the public URLconf; enforce HTTPS-only/HSTS, Secure cookies and typed JSON errors; repeat anonymous probes.
- **Prior status:** Open across LSG16–LSG20; current source and admin independently re-observed.

### LSG21-C02 — Published development key chain can defeat JWT and envelope trust boundaries

- **Location:** `config/settings/development.py`; `docker/run_z_sandbox_tests.sh`; SimpleJWT configuration.
- **Description:** The development profile overrides base `SECRET_KEY` with a repository-published literal and publishes MFA/AP envelope keys. The runner publishes a second candidate JWT secret. Under the declared development profile, changing the Compose `SECRET_KEY` variable does not override the later literal assignment.
- **Evidence:** Direct current-source inspection confirms the fixed development secret and envelope keys plus runner defaults. LSG19/LSG20 record a fresh live-token HMAC match against a published candidate; this review did not repeat token issuance/HMAC verification, so the exact currently effective key is not asserted. **Confidence: Reasoned.**
- **Impact:** If a published symmetric key is effective, source readers may mint accepted HS256 tokens subject to user-state, membership, lineage and step-up checks. Published envelope keys undermine encrypted-at-rest MFA/AP artifacts; a shared Owner weakens attribution.
- **Recommended fix:** Inject non-public high-entropy secrets; remove development overrides on reachable deployments; reject every published candidate in every profile; rotate/revoke sessions; rotate MFA/AP keys and recovery pepper; use disposable per-reviewer identities.
- **Prior status:** Open in all seven requested reports; configuration chain independently verified, HMAC evidence secondary.

## High

### LSG21-H01 — Link-cash HTTP route double-casts UUID path values and ignores return ownership

- **Location:** `apps/backend/apps/gst/views.py`, `GSTAllocationLinkCashView.post` (P245 patch; current blob `1e2be250`).
- **Description:** Django UUID path converters supply UUID objects, but the view calls `UUID(org_id)` and `UUID(allocation_id)` again. It accepts `return_id` yet never passes it to `link_cash_evidence`, so the service call is not scoped by the return named in the URL.
- **Evidence:** The P245 commit patch adds exactly these calls and the current `gst/views.py` blob SHA is unchanged from that patch. LSG19 independently observed HTTP 500; no mutating live request was made here. **Confidence: Verified at current source.**
- **Impact:** The endpoint can fail before service logic, breaking the SettlementDialog cash-link workflow; missing return scoping weakens financial-evidence ownership checks.
- **Recommended fix:** Pass UUID values directly or use `UUID(str(value))`; pass `return_id` and enforce allocation/return/org alignment; add HTTP tests for success, cross-return/org, malformed UUID and replay.
- **Prior status:** LSG19-H01; LSG20 called it partial, but current source confirms it remains open.

### LSG21-H02 — InvoiceNow coverage is not operational and its deadline/category semantics are wrong

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`; coverage read path; IRAS GST InvoiceNow Requirement.
- **Description:** The reviewed read path does not materialise the source-document ledger. `build_coverage_ledger` computes `min(document.due_date, return.filing_due_date)`, while IRAS requires the earlier of actual return filing date and return filing due date. `_supply_type` labels every zero-GST document `ZERO_RATED`, including exempt or other zero-GST cases.
- **Evidence:** Current source directly shows both algorithms. LSG19/LSG20 additionally report no production caller and zero live ledger rows. IRAS primary guidance (second edition, 9 March 2026) states supplies and purchases, including non-Peppol and credit notes, and the actual-filing-date/due-date deadline. **Confidence: Verified at source and primary guidance.**
- **Impact:** Covered documents can remain invisible or receive incorrect deadlines/categories; an in-scope business may miss statutory submissions despite having a coverage table and UI.
- **Recommended fix:** Materialise from the authoritative compute/read/file workflow; use actual filing date and due date; derive categories/exclusions from line-level tax semantics; include purchases and non-Peppol; require genuine evidence; prove all flows in an accredited AP sandbox.
- **Prior status:** LSG16-H03 remains open; P249/P250 added DDL/UI but not a complete statutory control.

### LSG21-H03 — Session revocation check can be hidden by FORCE RLS during refresh

- **Location:** `core.session_revoke` (v1.2.86); `auth_service.refresh_access_token`; `TenantContextMiddleware`.
- **Description:** Refresh is an unauthenticated, non-org-scoped route, so middleware establishes no target-user GUC before the service checks `SessionRevoke`. Under `ledgersg_app`, FORCE-RLS policies requiring `user_id = core.current_user_id()` can hide every revocation row, allowing a revoked lineage's refresh successor to pass.
- **Evidence:** Current middleware directly shows unauthenticated non-org requests bypassing GUC setup; P251 introduces user-scoped FORCE-RLS policies and no later auth-service commit closes this read path. LSG19 reproduced sibling refresh resurrection live; not re-executed here. **Confidence: Reasoned.**
- **Impact:** Logout can be bypassed through refresh even when access-token checks correctly return `access_revoked`.
- **Recommended fix:** Use a narrowly scoped SECURITY DEFINER lookup with explicit user/sid predicates and pinned `search_path`, or establish the verified target user's transaction-local GUC before the query. Add an app-role two-session regression test and live re-proof.
- **Prior status:** LSG19-H02 and LSG20-H03 remain open.

### LSG21-H04 — Settlement cash-reconciled state is declared-amount truth; DB invariants remain incomplete

- **Location:** `gst.settlement_allocation` (v1.2.82–v1.2.84); `link_cash_evidence`; `get_settlement_position`.
- **Description:** The position read is reported to derive `linked_sum` and `CASH_RECONCILED` from allocation amounts rather than actual linked payment/bank/journal amounts and direction. The direct-SQL boundary lacks tenant-composite evidence and correction invariants equivalent to service checks.
- **Evidence:** Current P245 DDL confirms nullable single-column evidence FKs and an append-only linkage carve-out. LSG19/LSG20 executed shortfall and cross-tenant/correction SQL probes; this review traced the schema shape but did not execute SQL. **Confidence: Reasoned.**
- **Impact:** Small or cross-tenant evidence can make an allocation appear reconciled; declared amounts and actual cash can diverge behind a green badge.
- **Recommended fix:** Separate declared settlement from cash reconciliation; use actual evidence amount/direction and shortfalls; tenant-composite keys; DB correction invariants; relabel until proven.
- **Prior status:** Cash-linkage family remains open across reports 1, 3, 5, 19_1, 19_2 and 19_3.

### LSG21-H05 — Factorless privileged filing remains possible outside the strict production profile

- **Location:** `mfa_service.require_step_up`; `production.py REQUIRE_FILING_MFA`; public development mirror.
- **Description:** `require_step_up` permits a privileged factorless actor during the 14-day enrolment window and otherwise relies on profile gates. Production sets `REQUIRE_FILING_MFA=True`, but the public mirror runs development settings and uses a shared password-only Owner.
- **Evidence:** Current MFA source directly shows `_gate_privileged_enrolment` returning during a future deadline; production.py enables the strict filing gate. Compose and the published shared demo account are current. No filing was attempted. **Confidence: Verified at source.**
- **Impact:** One shared password can satisfy filing attribution on a reachable development mirror, undermining four-eyes and break-glass non-repudiation.
- **Recommended fix:** Require a confirmed factor for privileged filing on every internet-reachable profile; remove shared privileged identities; add explicit factorless-privileged filing tests; limit grace to contained bootstrap.
- **Prior status:** LSG18/LSG19/LSG20 MFA availability and shared-Owner family remains open.

### LSG21-H06 — FILED is a local record, not evidence of myTax filing or IRAS InvoiceNow activation

- **Location:** GST return file workflow; Peppol/Storecove integration; ADR-P154.
- **Description:** The application records a filing declaration and operator-entered reference; it does not submit F5/F8 to myTax. Peppol B2B delivery, IRAS C5/InvoiceNow submission, AP configuration and myTax filing are separate states but are not all represented by external receipt evidence.
- **Evidence:** Architecture/API documentation explicitly describes record-then-transcribe and deferred Corppass integration. Coverage copy says AP presence is not C5/IRAS activation. No accredited AP or myTax evidence was available or executed. **Confidence: Reasoned.**
- **Impact:** A filer can mistake local `FILED` for statutory discharge, risking late filing/payment and incomplete InvoiceNow submissions.
- **Recommended fix:** Use boundary-labelled states (`LOCAL_RECORDED`, `B2B_DELIVERED`, `IRAS_SUBMITTED`, `MYTAX_FILED`), retain external receipt IDs/timestamps, block unqualified “Complete” claims, and obtain accredited AP and filing-process evidence.
- **Prior status:** Persistent regulatory reliance gap; honesty copy improved, external proof absent.

## Medium

### LSG21-M01 — API root omits org-scoped routes and inconsistent misses leak development HTML

- **Location:** `config/urls.py api_root`; live `GET /api/v1/`; org-scoped mounting.
- **Description:** The live root advertises only health, auth, organisations and docs although domain routes are mounted below org UUIDs. Development misses can return DEBUG HTML rather than production's typed JSON fallback.
- **Evidence:** Live root and current URLconf directly fetched. DEBUG-404 details are supported by LSG20; this round's fetch returned an error without body/status detail. **Confidence: Verified for root/source; Reasoned for current DEBUG body.**
- **Impact:** Incomplete integration contract and inconsistent error formats; debug misses compound disclosure.
- **Recommended fix:** Generate an org-scoped route table/OpenAPI from the resolver, typed JSON 404/500 in every profile, and canonical/unknown-route contract tests.
- **Prior status:** LSG20-H01, downgraded after deduplicating DEBUG exposure in C01.

### LSG21-M02 — Dashboard MTD and turnover lack YTD credit-note/OVERDUE parity

- **Location:** `dashboard_service.py`; `query_revenue_mtd`; `query_gst_threshold_status`.
- **Description:** P243 corrected YTD, but sibling MTD and rolling-turnover calculations are reported still to omit OVERDUE and fail to net sales credit notes.
- **Evidence:** Current dashboard service still calls separate revenue/turnover paths. LSG19 supplied live discrepancies; no later dashboard commit was found. No authenticated metric read was executed. **Confidence: Reasoned.**
- **Impact:** Turnover and threshold alerts can overstate liability or disagree with GL/F5/YTD.
- **Recommended fix:** One net-revenue/GL query for MTD, YTD and rolling turnover; include OVERDUE; net credit notes; add cross-surface parity tests.
- **Prior status:** LSG18-M03 → LSG19-M01 → LSG20-M01; partial.

### LSG21-M03 — Coverage declaration lacks a strict HTTP serializer and statutory validation

- **Location:** `InvoiceNowCoverageView`; `declare_document`; `peppol/serializers.py`.
- **Description:** Declaration input is parsed manually. Reviewed checks do not enforce period membership, strict channel/supply-type at the boundary, or evidence before `SUBMITTED`; `FILED` is blocked but AMENDED/EXPIRED handling is not equivalently explicit.
- **Evidence:** Current serializer module has settings/acknowledgement serializers only; service manually parses values. LSG19/LSG20 executed bad-date/channel/period/evidence probes producing 500s or invalid acceptance. **Confidence: Verified at source.**
- **Impact:** Malformed requests can become 500s or corrupt evidence; wrong-period or evidence-less submissions can be stored.
- **Recommended fix:** Strict unknown-field-rejecting serializer, enum/date/decimal/UUID validation, period/terminal-state rules, evidence-required transitions, standard envelopes and HTTP failure tests.
- **Prior status:** LSG19-M02 and LSG20-M02 remain open.

### LSG21-M04 — Account-unlock critical audit flag is not propagated to the emitter

- **Location:** `auth_service._emit_account_audit`; `unlock_member_account`; `test_account_audit_edges_p243.py`.
- **Description:** P243 adds `critical=True` at the call site, but the helper is reported not to pass it to `AuditEventLog.emit` and to swallow all emission exceptions. The test mocks the helper rather than the real emit boundary.
- **Evidence:** P243 patch confirms the call-site flag; no later functional fix was found. LSG19/LSG20 inspected the helper body and test shape. No fault injection here. **Confidence: Reasoned.**
- **Impact:** Admin unlock can succeed without its security audit row during an audit outage.
- **Recommended fix:** Propagate `critical` and re-raise on critical failure inside the unlock transaction; test the actual emit boundary with rollback verification.
- **Prior status:** LSG19-M03 and LSG20-M03 remain open.

### LSG21-M05 — Break-glass and UEN verification remain operator attestations with policy caveats

- **Location:** break-glass/UEN services and management commands; org policy defaults.
- **Description:** Self-review/re-review and UEN filing gates improved, but independent review/verification still rely on operator-shell identities and evidence references. `require_verified_uen_filing` defaults off; ACTIVE break-glass can be used before independent review without a proven escalation sweep.
- **Evidence:** P243/P247/P248/P251 history and API documentation show controls and remaining CLI workflow. No fresh shell/filing journey executed. **Confidence: Reasoned.**
- **Impact:** Evidence can be self-attested; organisations can operate without verified-UEN gating unless enabled.
- **Recommended fix:** Bind reviews to authenticated independent identities; surface review age/escalation; require review before reliance where warranted; secure-default verified UEN; disclose LEGACY status.
- **Prior status:** Four-eyes/UEN family partially resolved.

### LSG21-M06 — Held-volume upgrade/restore assurance remains unproven; one rung script retains a sandbox fallback

- **Location:** `scripts/apply_p253_rung.py`; `schema_rung_history`; rung ladder.
- **Description:** The v1.2.87 apply script falls back to a user-home PostgreSQL binary path instead of PATH. Held-volume v1.2.81→v1.2.87, PG16 compatibility and backup/restore were not executed here.
- **Evidence:** P253 patch directly contains `Path.home()/pg/root/...`. The rung ledger/E111 improve detection but do not prove migration or recovery. Earlier fresh loads are secondary. **Confidence: Verified for script; Unverifiable for upgrade/restore.**
- **Impact:** Cross-host apply failure, partial upgrades or unrecoverable backups can block production recovery.
- **Recommended fix:** Use `PG_BIN`/`shutil.which`; parameterise DSNs; apply ordered rungs on held PG17 with `ON_ERROR_STOP`; diff catalogs/ledger/census; repeat on supported PG16; prove dump/restore.
- **Prior status:** Portability substantially improved; residual and assurance gap remains.

### LSG21-M07 — PDPA retention and breach-notification controls lack fresh execution evidence

- **Location:** retention matrix/sweeps, breach logs and notification outbox.
- **Description:** Repository documentation describes retention, masking, consent and breach workflows, but this round did not execute overdue-record sweeps, notifiable assessment, regulator/affected-party delivery or retained-evidence verification.
- **Evidence:** Documentation presence is not runtime proof. PDPC guidance requires assessment within 30 calendar days after credible grounds and notification as soon as practicable, no later than three calendar days after determining notifiability. **Confidence: Assumed; assurance gap, not a proven code defect.**
- **Impact:** Broken timers/delivery could cause over-retention or missed statutory notification windows.
- **Recommended fix:** Seeded overdue/breach scenarios in isolation; assert 30-day and three-day clocks; real staging delivery with redacted evidence; retained execution log.
- **Prior status:** LSG20-M07 carried as needing proof.

### LSG21-M08 — Public web production/bundle posture is not fully re-established

- **Location:** public Next.js mirror; z-mirror web service; prior browser/header evidence.
- **Description:** Compose serves Next development. Later reports describe stronger headers, but this review could not inspect raw bundles/HMR markers or run browser accessibility/mobile journeys.
- **Evidence:** Current Compose and LSG19 establish development serving; LSG20 reports stronger headers without re-fetching bundle markers. Readability extraction removed script assets here. **Confidence: Assumed.**
- **Impact:** Development source paths/HMR/unoptimised assets may remain exposed despite improved headers; test totals do not prove deployed bundle integrity.
- **Recommended fix:** Standalone production build; assert no dev chunks/HMR/source paths; enforce CSP; repeat browser login/reload/navigation/mobile/accessibility on frozen SHA.
- **Prior status:** LSG20-M08; headers partial, bundle unverified.

## Low

### LSG21-L01 — Consecutive future-skew TOTP logins retain a fail-closed availability edge

- **Location:** `mfa_service._record_success`; `totp_device.skipped_window_start`.
- **Description:** The one-shot future-jump exception is created only when the skip stamp is NULL. Repeated +1 acceptance without consuming the current-window exception does not refresh it, so a later current-window login may wait for rollover.
- **Evidence:** Current source directly shows `is_future_jump` requires `skipped_window_start is None`. Fail-closed; no replay. **Confidence: Reasoned.**
- **Impact:** Short legitimate-holder availability delay, not an authentication bypass.
- **Recommended fix:** Document single-shot semantics; extend only with replay-safe state and tests for consecutive +1, one-shot current code, future replay and rollover.
- **Prior status:** LSG19-L04 / LSG20-L01; primary issue resolved, residual remains.

### LSG21-L02 — Global rung-history RLS posture requires an explicit drift guard

- **Location:** `core.schema_rung_history` (v1.2.83).
- **Description:** The global ledger intentionally has RLS enabled but not forced, app-readable `USING(true)` and revoked writes. Coherent today, but future org/grant changes could alter its trust model.
- **Evidence:** P244 design and later schema audits describe the sole non-FORCE table. No contradictory current rung identified; preventive maintainability item. **Confidence: Reasoned.**
- **Impact:** Future privilege drift could expose or alter migration provenance used by boot checks.
- **Recommended fix:** Pin exactly one intentional non-FORCE table, read-only grants and `USING(true)` in a schema census test; require ADR for changes.
- **Prior status:** LSG20-L02 carried as guardrail.

### LSG21-L03 — Live build provenance trails HEAD and can hide hot-patched code

- **Location:** public health `build_sha`; Git `main`; z-sandbox runtime build knob.
- **Description:** Public health reports `18d84a70` while main is `b98073d9`. Later commits include application changes and documents; earlier reports observed hot-patched behavior despite a stale label.
- **Evidence:** Both health routes and GitHub main directly fetched. The docs-only tip itself is not a runtime mismatch, but the channel cannot establish which later application changes are deployed. **Confidence: Verified.**
- **Impact:** Live behavior cannot be reliably tied to a frozen tree, weakening incident response/regression attribution.
- **Recommended fix:** Bake immutable image/tree/package SHAs into every deployment; update on any `/app` mutation; prohibit untracked hot patches; freeze mirror during verification.
- **Prior status:** LSG19-L03 and LSG20-L03 remain open.

## Informational

### LSG21-I01 — GST computation and correction controls have substantial positive evidence

Effective-dated 9/8/7% rates, mixed-supply and credit-note arithmetic, BCRS exclusions, Box 13 rules, F7 lineage/five-year window, F8 retained-asset routing, strict calculation parameters and IGDS evidence controls are substantive. Current source/history plus earlier live scenarios support this assessment; those computations were not re-run. **Confidence: Reasoned.** Preserve parity fixtures and live recomputation after every schema/return-service change.

### LSG21-I02 — Reviewed schema rungs are additive and ordered; no source regression found in inspected patches

The inspected P243/P245/P249/P251/P253 patches add token epoch, settlement fingerprints/reversal index, rung ledger, cash-link columns, coverage table, session revocation and TOTP skipped-window state without a reviewed dropped control. Census is documented as 45/150→48/157. Commit patches/history were directly inspected; earlier PG17 fresh loads are secondary, and this review did not execute a full-file census, PostgreSQL, migration or restore. **Confidence: Verified at reviewed patches.**

### LSG21-I03 — Frontend test totals are project evidence, not this round's verification

The manifest reports 4,434 backend, 1,343 Vitest (165 files) and 86 E2E tests. Earlier independent reports executed frontend typecheck/lint/Vitest/npm audit/Chromium successfully. The manifest was fetched; execution is secondary. These counts cannot offset runtime defects or prove the deployed bundle. **Confidence: Assumed.**

---

## 4. Schema audit (`v1.2.81` → `v1.2.87`)

### 4.1 Commit-by-commit regression review

| Commit | Wave / rung | Changes inspected | Regression verdict |
|---|---|---|---|
| `26f592d0` | P243 / v1.2.82 | `token_version`; settlement `request_hash` + reversal partial unique; UEN sweeper `SKIP LOCKED`; deferred journal minimum-lines trigger. Census holds 45/150. | **Clean additive patch.** Application refresh/idempotency residuals tracked separately. |
| `b47f3a60` / `a7b6060f` | P244 / v1.2.83 | `schema_rung_history`, unique version, read-only global posture, fresh-boot seed; E111 drift check; F7 five-year boundary. Census →46/151. | **Clean design.** Held-volume application still needs execution. |
| `716076a1` / `2e5a634a` | P245 / v1.2.84 | Three nullable evidence FKs, linked metadata, one-evidence CHECK, three reuse uniques, append-only linkage carve-out. Census holds 46/151. | **Additive DDL.** Cash truth and HTTP route defects remain. |
| `fcc551e7` | P249 / v1.2.85 | `invoicenow_coverage_document`, updated-at trigger, ENABLE/FORCE RLS, three org policies, audit trigger/writer whitelist. Census →47/154. | **Clean DDL posture.** Materialisation/semantics not closed. |
| `30151273` | P251 / v1.2.86 | `session_revoke(user_id,sid)`, user-scoped FORCE RLS, audit trigger, no DELETE grant. Census →48/157. | **DDL coherent.** Refresh GUC/RLS assumption is residual. |
| `63732e56` | P252 / v1.2.86 | Idempotency comments aligned from prose 409 to actual typed HTTP 400. | **Documentation-only; clean.** |
| `cff58f38` | P253 / v1.2.87 | `totp_device.skipped_window_start` ADD COLUMN ONLY + fresh-boot seed. Census holds 48/157. | **Clean additive patch.** Repeated-skew Low residual. |

### 4.2 Regression conclusion

- **Verified at reviewed patches:** no dropped table, column, policy, trigger, audit action, or security control was identified in the inspected additions. The link-cash defect is in application code, not a schema removal regression.
- **Secondary evidence:** LSG19/LSG20 report isolated PostgreSQL 17 fresh loads and direct-SQL attacks. Those results support fresh-load confidence but are not this round's execution.
- **Not established here:** complete file census, all `SECURITY DEFINER` privilege bodies, PG16/17 execution, held-volume rung order, live-object-vs-file parity, backup/restore and performance at scale.
- **Release condition:** schema source can proceed only behind the application High fixes and a held-volume/restore gate. A fresh-load green result does not prove direct-SQL settlement safety or app-role auth behavior.

---

## 5. MFA and authentication audit

### 5.1 Controls supported by current source/history

- **Token epoch:** `token_version`/`tv` exact-match closes same-second cutoff survival for platform-minted tokens; refresh linearisation uses user-row locking. Legacy `tv`-less tokens retain timestamp semantics rather than being unintentionally widened.
- **TOTP anti-replay:** conditional counter updates, device-row locking and escalating lock ladders address concurrent replay and distributed guessing.
- **Future-window availability:** `skipped_window_start` gives the jumped-over current window one acceptance without lowering the high-water counter; the future code remains single-use.
- **Recovery codes:** 128-bit new codes, normalised input, conditional single-use consume, legacy sibling revocation and HMAC-SHA-256 server pepper with dual-read migration. Production E100 requires a sufficiently strong pepper when outstanding rows exist.
- **Step-up:** 300-second, session-lineage and scope-bound windows fail closed on missing lineage/scope and support TOTP or WebAuthn.
- **Production checks:** runtime role, AP/MFA envelope keys, WebAuthn RP pair and recovery pepper fail fast on dangerous production configurations.

### 5.2 Residuals

H03 (refresh RLS), H05 (factorless privileged filing), M04 (unlock criticality), and L01 (repeated skew) remain. No new TOTP/WebAuthn ceremony was executed; prior ceremony success is secondary evidence. The public shared demo account must not be used to evaluate production MFA assurance.

---

## 6. Prior-finding reconciliation — all seven requested reports

Statuses describe finding **families**, not a one-to-one count; reports overlap and sometimes reuse IDs differently.

| Report | Resolved / substantially closed | Partially resolved | Still open |
|---|---|---|---|
| **2026-12-18_1** | Token epoch + refresh linearisation (P243); rung-history ledger (P244). | InvoiceNow DDL/UI added but statutory operation incomplete; migration portability improved. | Published key chain; settlement cash/SQL truth. |
| **2026-12-18_2** | Future-window fix (P253); recovery HMAC pepper + dual-read + E100 (P254). | Consecutive future-skew availability edge. | Factorless privileged posture outside strict production. |
| **2026-12-18_3** | Mixed supply/CN/BCRS; F7/F8 boundaries and supersession; Box 18/20 zeroes validated as non-IGDS design. | Dashboard MTD/turnover parity. | — |
| **2026-12-18_4** | Reversal backstop; UEN VERIFIED filing/Peppol gate; self-review/re-review refusals. | Operator-attestation and secure-default caveats. | Link-cash HTTP defect confirmed at current HEAD. |
| **2026-12-18_5** | Rung ledger; idempotency request fingerprint. | Session access check improved; refresh RLS fence open. | Cash truth; strict coverage period/evidence validation. |
| **2026-12-19_1** | Token epoch and recovery pepper controls. | Dashboard parity; coverage property-call fixed while larger gap remains. | `session_revoke` refresh RLS; link-cash route; build provenance. |
| **2026-12-19_2** | Frontend gates/Chromium evidence (secondary); fresh-PG17 evidence (secondary). | MFA/session remediation. | Live HMAC family; InvoiceNow declaration probes; SQL settlement linkage. |

### 6.1 Reconciliation verdict

**Not all previous findings are resolved.** High-confidence closures include the token epoch, recovery-code peppering, schema-rung history, idempotency fingerprint, double-reversal backstop, UEN statutory gate, F7/F8 core behavior, strict calculation/report inputs and the coverage `is_configured` property-call bug. The public key/runtime family, refresh revocation, InvoiceNow completeness/validation, settlement cash truth, link-cash route, factorless privileged development posture and build provenance remain open or partial.

---

## 7. Executed live edge checks and E2E limitations

| ID | Scenario | Observed result | Verdict / confidence |
|---|---|---|---|
| E01 | `GET https://ledgersg-api.jesspete.shop/health/` | Healthy JSON; database connected; version 1.0.0; `build_sha=18d84a70`. | **Pass — Verified.** Connectivity only. |
| E02 | `GET /api/v1/health/` | Same healthy body/build. | **Pass — Verified.** |
| E03 | `GET http://ledgersg-api.jesspete.shop/health/` | Healthy content returned through the fetch tool; redirect/status chain unavailable. | **Limited — Verified content; redirect behavior Unverifiable.** |
| E04 | `GET /api/v1/` | Only health, auth, organisations and docs advertised; org-scoped domains omitted. | **Fail — Verified → M01.** |
| E05 | `GET /admin/login/` | Public Django administration login page returned. | **Fail — Verified → C01.** |
| E06 | `GET https://ledgersg.jesspete.shop/login/` | LedgerSG email/password form, forgot-password and registration links reachable. | **Pass — Verified.** Form presence only. |
| E07 | Unmatched top-level GST route | Fetch returned an error without response body/status detail; current DEBUG HTML not independently established. | **Limited — Unverifiable.** |
| E08 | Demo login, authenticated GST/MFA/settlement mutations, Playwright journeys | **Not run:** GET-only web transport and no interactive browser driver. Credentials not used; no live residue. | **Not run — Unverifiable.** |

### 7.1 Required follow-up real-world scenario suite

Run the following on a frozen build with an HTTP-capable driver and Playwright, using disposable organisations and per-run identities:

1. Login → reload persistence → logout → post-logout route protection; two sessions A/B with logout A proving A access **and refresh** die while B survives.
2. TOTP enrol/confirm/recovery reveal → TOTP login → same-code replay refusal → +1 skew → current-window one-shot → future replay → recovery-code login → disable with password + fresh step-up.
3. WebAuthn registration/assertion/passwordless login/challenge-kind mismatch/sign-count clone handling.
4. Mixed F5 invoice (SR/ZR/ES/OS/BCRS) + credit note + OVERDUE; compare F5, GL, trial balance, MTD, YTD and rolling turnover to the cent.
5. F7 revision lineage, 14-day tombstone and five-year boundary; F8 retained assets at 10,000.00 and 10,000.01 with going-concern and no-input-tax exceptions.
6. Strict four-eyes sole filer → break-glass create/duplicate/review independence/file; PENDING/VERIFIED/EXPIRED/LEGACY UEN with policy on/off.
7. Settlement partial/full/over/refund/correction; same idempotency key same/different payload; concurrent double reversal; link-cash success/cross-return/cross-org/shortfall/direction/replay; repeat critical cases as `ledgersg_app` and direct SQL.
8. InvoiceNow sales/purchase/Peppol/non-Peppol/exempt/zero-rated/out-of-scope documents; actual early filing vs due date; overdue-never-submitted; bad date/channel/period/evidence/UUID; external receipt reconciliation.
9. Anonymous/cross-org IDOR, malformed UUID/body/query, CORS allowed/attacker origins, rate limiting, DEBUG/404/500 envelopes and HTTPS redirects.
10. Mobile 375px navigation, keyboard-only operation, WCAG 2.2 AA scans, empty/loading/error/success states and deployed production bundle markers.

Every mutation must use synthetic scratch organisations, have teardown, and preserve redacted request/response evidence. Do not run filing, MFA changes or shared-Owner mutations against the canonical demo account.

---

## 8. GST, InvoiceNow and PDPA regulatory assessment

| Area | Status | Basis |
|---|---|---|
| Tax bands and statutory immutability | **Aligned with strong evidence** | Effective-dated 9/8/7%; strict calculate input; earlier live immutable-field refusals. |
| F5 mixed supply, CN netting, BCRS | **Aligned with strong evidence** | Earlier live arithmetic; shared parity fixtures; current source/history. |
| Box presentation/negative rules | **Aligned** | Boxes 6/7 cents; other boxes whole dollars; negative values allowed except Box 13; IGDS-only boxes conditional. |
| F7 correction lineage/window | **Aligned with strong evidence** | Full revised figures, successor lineage, five-year correction boundary and requested-F7 tombstone. |
| F8 retained assets | **Aligned with strong evidence** | Qualifying OMV above S$10,000, input-tax/going-concern rules, Box 1/6 routing. |
| Four-eyes and break-glass | **Partial** | Enforcement improved; operator attestation/secure-default caveats (M05). |
| UEN lifecycle and filing gate | **Partial/aligned when enabled** | PENDING gate and receipts exist; policy defaults and operator verification caveat. |
| Settlement ledger | **Defective** | Link-cash route, declared-vs-cash truth and SQL invariants (H01/H04). |
| Dashboard turnover | **Defective/partial** | MTD/rolling parity gap (M02). |
| InvoiceNow/Peppol/C5 | **Defective for statutory reliance** | Materialisation, deadline/category semantics, declarations and external proof (H02/H06/M03). |
| MFA/session security | **Materially improved, not closed** | Refresh RLS and factorless privileged posture (H03/H05). |
| PDPA retention/breach | **Assurance outstanding** | Execute retention and notification clock/delivery evidence (M07). |

### 8.1 Primary regulatory anchors

- IRAS, **GST InvoiceNow Requirement**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS e-Tax Guide, **Adopting GST InvoiceNow Requirement**, Second Edition, 9 March 2026: <https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_invoicenow_requirement.pdf>
- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Correcting Errors Made in GST Return (F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
- IRAS, **Cancelling GST registration**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration>
- PDPC, **Guide on Managing and Notifying Data Breaches under the PDPA**: <https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/other-guides/guide-on-managing-and-notifying-data-breaches-under-the-pdpa-15-mar-2021.pdf>

---

## 9. Prioritised remediation roadmap

### P0 — Contain (0–72 hours)

- Gate or withdraw both tunnel hostnames; preserve logs and synthetic-only data.
- Rotate JWT/MFA/AP/recovery secrets; reject all published candidates; revoke sessions; retire shared Owner.
- Deploy production Django/Next with `DEBUG=False`, no public admin/debug, HTTPS/HSTS, Secure cookies and typed errors.

**Exit gate:** anonymous admin/debug probes fail safely; HTTP redirects to HTTPS; old tokens and every published key candidate are rejected.

### P1 — Correctness (1–2 weeks)

- Fix link-cash UUID/return scoping and add HTTP tests.
- Close refresh revocation under app-role FORCE RLS with two-session proof.
- Separate declared settlement from actual cash; enforce tenant/evidence/correction invariants at SQL.
- Require confirmed MFA for privileged filing on every reachable profile.

**Exit gate:** app-role HTTP and direct-SQL adversarial suites pass; logged-out sibling cannot refresh; cross-tenant/shortfall evidence cannot mark cash reconciled.

### P1 — Regulatory (1–4 weeks)

- Wire InvoiceNow materialisation and actual-filing-date deadlines.
- Derive line-level categories/exclusions; strict declarations with period/evidence checks and external receipt states.
- Complete sales, purchase, non-Peppol and C5/AP activation evidence in an accredited sandbox; keep myTax boundary explicit.

**Exit gate:** every IRAS-scenario document/deadline reconciles; malformed declarations are typed 400s; external receipts distinguish B2B, IRAS and myTax states.

### P2 — Assurance (3–6 weeks)

- Held-volume PG17 and supported PG16 migration plus dump/restore with `ON_ERROR_STOP`.
- Unify dashboard formulas; prove PDPA retention/breach timers and delivery.
- Immutable build provenance; full backend/web/E2E/accessibility/performance gates with raw logs.

**Exit gate:** frozen-SHA full gate green; catalog/rung ledger/census match; restore verified; live browser and compliance evidence attached.

---

## 10. Review-dimension coverage and pre-mortem

| Dimension | Result |
|---|---|
| Correctness | Link-cash, coverage algorithms, dashboard parity and settlement cash truth findings. |
| Security | Public development/key chain, refresh RLS, privileged MFA and direct-SQL tenant/evidence boundaries. |
| Data integrity | Additive schema patches positive; direct-SQL settlement and held-volume/restore gaps remain. |
| Error handling | Coverage 500/strict-envelope and account-unlock critical-audit findings; production JSON handlers present but development bypasses them. |
| Performance | N+1/caching improvements noted from history; no load test or high-volume benchmark executed. No unsupported performance claim made. |
| Testing | Large project suite counts are secondary; service-only and superuser tests missed HTTP/app-role defects. Required boundary tests specified. |
| Maintainability | Single-source rung history and policy registries are positive; giant historical documents, duplicated formulas and sandbox fallbacks need continued control. |
| Consistency | Local FILED vs external receipt vocabulary, dashboard formula parity and API error envelope consistency require work. |
| Dependency health | Current manifest/prior zero-vulnerability frontend evidence cited; no new LedgerSG dependency audit executed. |

Pre-mortem: malicious input (coverage declaration/UUID/unknown params), concurrency (refresh/logout/idempotency/reversal/UEN sweep), partial network failure (audit outbox/AP/SMTP), empty data (no open return/coverage), and scale/upgrade (held volume/census) were each either traced to a finding or explicitly left for the follow-up harness. No absence claim is based solely on a truncated source view.

---

## Appendix A — Principal artifacts reviewed

`apps/backend/database_schema.sql` history and patches · `apps/core/services/mfa_service.py` · `auth_service.py` history · `authentication.py` · `common/middleware/tenant_context.py` · `apps/gst/views.py` · `apps/gst/services/return_service.py` patches · `apps/peppol/services/coverage_service.py` · `apps/peppol/views.py` · `apps/peppol/serializers.py` · `apps/reporting/services/dashboard_service.py` · `config/settings/{base,development,production}.py` · `config/urls.py` · `docker/docker-compose-z-dev-sandbox.yml` · `docker/run_z_sandbox_tests.sh` · required architecture/API/Docker documents · `skills/` review and verification protocols · all seven requested prior audit reports · LSG20 as later secondary evidence · live public endpoints above.

## Appendix B — Confidence summary

- **Verified (this round):** current revision/history/patches; direct source observations; two health routes; API root; public admin; web login; primary regulatory guidance; documentary reconciliation.
- **Reasoned:** refresh RLS, cash/SQL boundaries, factorless privileged filing, dashboard parity, unlock criticality, and other current-source deductions without dynamic branch execution.
- **Assumed:** PDPA and deployed bundle assurance; project/prior frontend gate results.
- **Unverifiable:** authenticated E2E, live HMAC, fresh/held-volume PostgreSQL, direct SQL, migrations/restore, real MFA/AP ceremonies, full local suites, browser accessibility/performance.

*End of report LSG21. This report makes no production-compliance certification and does not modify the audited system.*
