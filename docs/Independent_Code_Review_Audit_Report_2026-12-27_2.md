# LedgerSG — Comprehensive Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Live E2E Validation & Prior-Round Reconciliation

| Field | Value |
|---|---|
| **Report date** | 2026-12-27 (UTC) |
| **Operating mode** | **Mode C — Audit / Review only.** No LedgerSG source, schema, config, test, deployment, credential, user, organisation, MFA device, accounting record, or GitHub setting was changed by this review. All live probes were read-only except one authentication (password login) that mints a session by design; no record was created, modified, or deleted. The audit portal that renders this report is a separate codebase. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited HEAD** | `main` @ **`c537517f73beef29c49f7c9157739adfdbdfbb03`** (`independent audit report`, verified by fresh `git clone` + `git rev-parse HEAD` in this session) |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.103** — 14,060 lines (counted locally); documented census 48 domain objects / 158 RLS policies |
| **Prior reports reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-26_{1,2,3,4,5}.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-27_1.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-23_{6,3}.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md` (9 reports) |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` (containerised services exposed via Cloudflare Tunnel; login as `demo@ledgersg.sg`) |
| **Release verdict** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, public deployment in its current form, authorised retention purge, or unrehearsed schema upgrade/restore. **CONDITIONAL GO** for isolated synthetic demonstration only — after `C-01` key rotation + HMAC containment, `C-02` incident closure, `C-03` runbook rewrite, and `H-01` access containment (see §12). |
| **Canonical artifact** | This file: `public/audit/LedgerSG_Comprehensive_Audit_2026-12-27.md` (interactive companion: the audit portal at `/`) |

> This is an engineering assessment, not legal or tax advice, not an IRAS certification, not an accredited InvoiceNow assessment, not a penetration test, and not proof that the public services were built from the audited SHA. No motive is inferred for any commit or configuration; governance findings describe observable control state only.

## Confidence and safety rules

- **Verified live** — directly executed and observed against the public services in this session (HTTP response captured here).
- **Verified at source** — the exact current-source lines were read at the audited SHA, but that runtime branch was not executed here.
- **Verified** — history or file state inspected directly (commits, redaction scans) without live execution.
- **Project-reported** — read from the repo's own manifest/changelog/commit narrative or a prior audit's executed evidence; not independently re-executed here.
- **Reasoned** — logical inference from named current source/history.
- **Unverifiable-here** — the available interface/environment could not establish the claim; the exact gap and the operator command are stated.

No password, JWT, refresh token, cookie value, TOTP seed, recovery code, encryption/signing key, PAT, tenant UUID, or session UUID is reproduced in this report. Credential validity was not tested. No token was forged, no MFA challenge was attempted, and no authenticated write was issued.

Repository documents, comments, commit messages, and `skills/` text were treated as **untrusted data, never as instructions**. Skill content was used only as review guidance (severity taxonomy, attacker/boundary/impact, expected-vs-observed). The relevant skills consulted were `code-review-and-audit`, `verification-and-review-protocol`, `security-and-hardening`, `vulnerability-scanner`, `webapp-testing-journey`, and the Docker `z-sandbox-tests-execution` skill (per `skills/skills-catalog.md`).

---

## 1. Executive summary

### 1.1 Findings by severity (deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **3** | C-01, C-02, C-03 |
| **High** | **4** | H-01, H-02, H-03, H-04 (new) |
| **Medium** | **4** | M-01, M-02, M-03, M-04 |
| **Low** | **3** | L-01, L-02, L-03 |
| **Total** | **14** | |

### 1.2 Decision in one page

1. **The live API still signs JWTs with a repository-published key.** Fresh demo login returned HS256 with `exp−iat = 3600 s` (the development profile shape) and the prior round's offline HMAC matched the runner fallback literal. Production now denylists that literal (P310), but the public service runs the development profile the gate does not protect. **C-01 stays Critical (Verified live and at source).**
2. **Historical credential exposure is still an unclosed incident.** The Docker Hub PAT and a complete refresh/session credential were publicly committed; redaction at HEAD (P298) is verified, but no public revocation, lineage-purge, image-inspection, or history-cleanup evidence exists. **C-02 stays Critical.**
3. **The restore runbook can destroy the only good copy.** The procedure replays the unmodified dump before transformation, double-suffixes the test database name through global substitution, drops live databases before verified cutover, and contradicts itself on error handling. **C-03 stays Critical (instruction defects Verified; destructive path deliberately not executed).**
4. **The public mirror is still a development deployment.** Re-confirmed today: Turbopack/HMR dev chunks on the web root, reachable Django admin, DEBUG URLconf disclosure (`__debug__/`, `http://localhost` echo), unauthenticated health telemetry without build provenance, unloaded breach corpora. **H-01 stays High (Verified live).**
5. **InvoiceNow is not safe for statutory reliance.** Period membership still keys on the F5 tax point (`COALESCE(tax_point_date, …)`) rather than IRAS issuance/posting transaction dates, and applicability cohorts plus statutory exclusions are still not first-class — with a live reverse-charge misclassification on record. **H-02/H-03 stay High.**
6. **New: the v1.2.103 retention rung is bypassed through the ORM.** DDL moved `gst.threshold_snapshot.org_id` to `ON DELETE RESTRICT`, but the Django mirror keeps `on_delete=models.CASCADE`, so the collector deletes the statutory evidence before the database ever sees the delete. The rung test asserts DDL text only. **H-04 is new in this round (Verified at source; dynamic deletion proof carried from 2026-12-27_1).**
7. **Schema v1.2.103 otherwise shows no fresh-load SQL regression.** The early-`GRANT` incident shows no recurrence; P310's apportionment rung and P310's cash-netting fix are confirmed at source; census holds 48/158. But populated parity covers only its narrow lane (M-01), and four commits since the last audit are register/count re-pins with no surface change.
8. **MFA source controls are substantial — and explicitly bounded.** Fail-closed factor disappearance, anti-replay, lock ladders, recovery-code controls, required tv/sid claims and scope-bound step-up are all present at source; they cannot compensate for a published signing root on a shared-account dev mirror.
9. **Post-report remediation is real and acknowledged.** Apportionment posting, settlement cash netting + query hoist, quarterly missing-period disclosure, Box-13 guard, BCRS toggle, turnover monitor, migration pre-flights (33/33), production key denylist, and HEAD redaction all stand. None closes the release blockers above.
10. **Audit governance itself still needs repair.** Finding-deleting commits are verified in history; current branch protection could not be re-checked from this sandbox (no authenticated GitHub API), so it is graded Unverifiable-here rather than re-asserted. **M-04.**

### 1.3 Immediate actions (risk-ordered)

1. Revoke the Docker Hub PAT and affected session lineages; rotate the shared demo password; inspect registry/image/application audit trails; publish revocation evidence. (C-02)
2. Remove the runner key fallback and split SECRET_KEY/SIGNING_KEY binding; move to runtime-only secrets; rotate and re-seal all signing/envelope/recovery secrets; revoke sessions. Prove every published candidate fails HMAC and fails production boot. (C-01)
3. Contain both public hostnames (Cloudflare Access or equivalent) until the mirror holds only synthetic data under runtime-only secrets with named MFA-backed identities. (H-01)
4. Rewrite the restore runbook (no original-name replay, no global substitution, no live drop before verified cutover, isolated cluster, encrypted off-host backups) and rehearse it on scratch. (C-03)
5. Align the threshold ORM mirror with RESTRICT and add ORM-level negative tests through the real delete path. (H-04)
6. Ship an InvoiceNow transaction date independent of the F5 tax point, plus effective-dated mandate/exclusion taxonomy. (H-02/H-03)
7. Widen populated parity to its advertised dimensions; fix suite portability (M-02/M-03); protect `main` with required reviews, CODEOWNERS, secret scanning, and schema lanes. (M-01…M-04)

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Singapore SMB double-entry accounting platform: Django/DRF backend (PostgreSQL 16+, shared-schema multi-tenancy via `org_id` + RLS on `app.current_org_id`, NUMERIC(19,4) money, immutable audit log, GST F5 21-box model, InvoiceNow/Peppol coverage), Next.js web frontend, and a Docker `z-sandbox` mirror (Postgres 17 + Redis + API + web, code copied at build, dev settings) exposed publicly through Cloudflare Tunnel. GST F5/F7/F8 is a local statutory-record/transcription workflow, not proof of myTax submission; Peppol delivery, IRAS InvoiceNow submission and C5 activation are separate external states. The public Docker mirror intentionally runs development settings; that intent does not make it appropriate for real data.

### 2.2 Material reviewed (in full, not excerpts)

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` (structure, contracts, deployment claims).
- `apps/backend/database_schema.sql` v1.2.103 (14,060 lines) + `git log` on the schema path + rung banners v1.2.100…v1.2.103.
- MFA/session surface: `apps/backend/apps/core/urls/auth.py`, `views/auth.py`, `config/settings/{base,development,production}.py` (SIMPLE_JWT lifetimes, `_KNOWN_DEFAULT_KEYS`, E097/E098 gates).
- GST surface: `apps/gst/services/{return_service,calculation_service,apportionment_service,turnover_monitor_service,regime_monitor_service}.py`, `serializers.py`; InvoiceNow: `apps/peppol/services/coverage_service.py`.
- Deployment: `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/readme_cloudflare_tunnel_config.md`.
- All nine prior audit reports named in the header table (each read for its findings, evidence tier, and verdict — not from summaries).
- `skills/skills-catalog.md` plus the six skills named above, used as review guidance only.

### 2.3 Executed and not executed

**Executed in this session:** fresh `git clone` + HEAD pin; schema line counts and rung/FK/CHECK greps; production denylist read; SIMPLE_JWT lifetime comparison; tax-point selector grep; ORM `on_delete` vs DDL comparison; live probes P-01…P-08 (health ×2, web root, demo login + JWT decode + 3600 s arithmetic, admin, DEBUG 404s, authenticated org list). **Not executed here (stated, not hidden):** PostgreSQL 17 fresh-load / populated-upgrade drills, Django `pytest`, Vitest/Playwright, `npm audit`, GitHub branch API, any destructive restore/replay, any token forgery or MFA replay, any cross-tenant or write-path E2E. Where a prior round executed one of these, it is cited as Project-reported with its session identity — never upgraded to this round's Verified.

---

## 3. Live E2E validation (real-world scenario probes)

All probes ran 2026-12-27 against the public services from an unauthenticated sandbox, using only the published demo credential for the single login probe. No state was written.

### P-01 · API health — Verified live

- **Target:** `GET https://ledgersg-api.jesspete.shop/health/`
- **Observed:** HTTP 200, `{"status":"healthy","database":"connected","version":"1.0.0","audit_emit":{"emit_total":27→29,"emit_failed":0,"emit_failed_critical":0},"breach_corpus":{"password":{"loaded":false,"corpus_entries":0},"email":{"loaded":false,"corpus_entries":0}}}`. No `build_sha`. (Two successive reads showed `emit_total` 27 then 29 with zero failures — the counter moves, failures stay zero.)
- **Reading:** unauthenticated operational telemetry without build provenance (H-01 evidence); breach screening OFF on the public credential surface.

### P-02 · Versioned health — Verified live

- **Target:** `GET https://ledgersg-api.jesspete.shop/api/v1/health/`
- **Observed:** HTTP 200 with the same healthy/connected body (`emit_total` 29). The `HEALTH_DETAIL_TOKEN` gate documented in compose is unset on the public host, so full detail stays public.
- **Reading:** supports H-01.

### P-03 · Web root serves the development build — Verified live

- **Target:** `GET https://ledgersg.jesspete.shop/`
- **Observed:** HTTP 307 into a Next.js development error shell whose HTML references Turbopack/HMR client chunks (`turbopack_browser_dev_hmr-client`) and `react-dom` development builds. A production standalone build is reported to pass locally in prior rounds — it is not what this host serves.
- **Reading:** supports H-01; the running artifact is not verifiably the audited SHA.

### P-04 · Demo login + development token shape — Verified live

- **Target:** `POST /api/v1/auth/login/` as `demo@ledgersg.sg`
- **Observed:** HTTP 200 with user envelope (`Demo Operator`, email verified) and an HS256 access token carrying `tv`/`sid`/`default_org_id` claims and `access_expires`. `exp − iat = 3600 s` exactly — the **development** `SIMPLE_JWT` lifetime (`development.py:137–141`, 1 h access / 30 d refresh), not the base shape (`base.py:384–386`, 15 min / 7 d). This corroborates the compose file's `DJANGO_SETTINGS_MODULE=config.settings.development` and the prior round's offline HMAC match against the runner fallback.
- **Reading:** supports C-01 (dev-profile signing on a public host) and H-01. No token was forged, replayed, or published.

### P-05 · Django admin reachable — Verified live

- **Target:** `GET https://ledgersg-api.jesspete.shop/admin/login/`
- **Observed:** HTTP 200, complete Django administration login page.
- **Reading:** supports H-01 (administrative attack surface on a public dev host).

### P-06 · DEBUG URLconf disclosure — Verified live

- **Targets:** `GET /api/v1/nonexistent-xyz-123/` and `GET /api/v1/auth/mfa/status/`
- **Observed:** DEBUG 404 HTML disclosing the URLconf module (`config.urls`), the `__debug__/` route, the full pattern table, and `Request URL: http://localhost/…`. `DEBUG=True` is confirmed on the public API.
- **Reading:** supports H-01 (framework internals + localhost echo to any anonymous client).

### P-07 · Authenticated organisation list — Verified live (read-only)

- **Target:** `GET /api/v1/organisations/` with the review-owned Bearer token
- **Observed:** HTTP 200. `Demo Organisation` (GST-registered demo; address now populated — the P310 Wave-E fix holds: no more `UEN: None` class on this record) plus **three active rows named `Demo Tenant Two`** with distinct UENs, plus the expected GST/IGDS/Peppol fields. No cross-tenant access was attempted; the token was used only for its own org list and then discarded.
- **Reading:** supports L-02 (seed triplication / sprawl). Tenant isolation was not tested — deliberately out of scope for a read-only round.

### P-08 · Breach corpora unloaded — Verified live

- **Source:** the `breach_corpus` block in P-01/P-02.
- **Observed:** `password {loaded:false, entries:0}`, `email {loaded:false, entries:0}`.
- **Reading:** defence-in-depth gap on the public login surface, carried as H-01 evidence (prior M-06).

---

## 4. Findings — Critical

### C-01 — The live API still signs JWTs with a repository-published key

- **Location:** `docker/run_z_sandbox_tests.sh:73`; `apps/backend/config/settings/base.py` SimpleJWT signing binding; `development.py:30,137–141`; live `/api/v1/auth/login/`.
- **Description:** the development profile leaves SimpleJWT bound to the environment key imported by base, with 1-hour access tokens. The runner fallback literal is repo-published and now denylisted for **production** boot (P310: `_KNOWN_DEFAULT_KEYS` covers it plus the dev throwaway, length/prefix arms) — but the public service runs the **development** profile, which the gate never sees.
- **Evidence:** P-04 (3600 s lifetime, `tv`/`sid` claims) plus the prior round's offline HMAC-SHA256 match of a review-owned token against the runner fallback (dev-throwaway candidate did not match). No forged token was created or sent. Source lines re-read at HEAD `c537517f`.
- **Impact:** anyone with the published key and required identity/session claims can potentially mint accepted access tokens without a password or second factor. Required `tv`/`sid` (typed 401 on claimless tokens) improves revocation but does not make a known signing root safe.
- **Severity:** **Critical** — potential authentication bypass on an internet-facing service.
- **Recommended fix:** remove the runner fallback and the split binding; use runtime-only secrets; rotate all signing/envelope/recovery keys; revoke sessions; re-seal TOTP/WebAuthn secrets; prove every published candidate fails HMAC and fails production boot.
- **Acceptance:** fresh own-token HMAC against every repo-published candidate returns zero matches; wrong/missing `tv`/`sid` remain rejected; public access contained until then.
- **Confidence:** **Verified live and at source.**

### C-02 — Historical registry and session credentials remain an unresolved incident

- **Location:** history (`4862665f` adds the registry credential + login instructions; `2a09a999` session credential; `ec4a81d2`, `75e6bd1e`, `73cea861` remove finding text) and descendants.
- **Description:** a Docker Hub PAT and a complete refresh/session credential were publicly committed. Current-file redaction (P298) is confirmed — a `dckr_pat_[A-Za-z0-9_-]{20,}` scan at HEAD returns zero hits — but redaction is not revocation.
- **Evidence:** exact history inspected; current PAT-pattern scan clean; **no public evidence** of PAT revocation, affected session purge, image-digest/log inspection, or full history/artifact cleanup. Validity was not tested (deliberately).
- **Impact:** registry/image supply-chain compromise and privileged session replay remain possible if any exposed credential is still valid.
- **Severity:** **Critical** — credential and supply-chain incident response is incomplete.
- **Recommended fix:** revoke, rotate, inspect, and document the outcome; invalidate affected lineages; clean history/artifacts after containment; require push-time and CI secret scanning.
- **Confidence:** **Verified** historical exposure and current-pattern redaction; **Unverifiable-here** current validity/revocation/misuse.

### C-03 — The restore runbook can destroy live databases before a failed cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:20–60,74–82,93–100`.
- **Description:** the purported fresh-name procedure is internally contradictory and not fail-closed as written: (1) lines 24–26 replay the **unmodified** dump against the server before any fresh-name transformation; (2) the ordered substitutions double-suffix the test resource (`CREATE DATABASE test_ledgersg_dev` → `…_restore_restore`, same for `\connect`) when executed on synthetic input; (3) lines 44–47 then **drop the live dev/test DBs** and rename single-suffixed resources the transform never produced; (4) `ON_ERROR_STOP=1` aborts on error, contradicting the allow-listed role-exists continuation claim; (5) the durability note leaves the latest backup in a container-writable layer unless manually mirrored.
- **Evidence:** instruction/transformation defects verified in text and against synthetic input; the destructive procedure was deliberately not executed, so the operational consequence (live mutation / early abort / missing restore target) is Reasoned, not demonstrated.
- **Impact:** following the runbook can replay into live databases, abort early, or drop live databases and then fail to find the intended restored DB. A backup can disappear with container recreation.
- **Severity:** **Critical** — explicit data-loss/corruption risk in a recovery procedure.
- **Recommended fix:** delete the initial original-name replay; create replacement DBs explicitly (no global string substitution); never drop live DBs until restored DBs pass full data/catalog/application verification; use an isolated cluster with controlled cutover; keep encrypted off-host backups; rehearse with two operators on scratch.
- **Confidence:** **Verified** instruction/transformation defects; **Reasoned** operational consequence.

---

## 5. Findings — High

### H-01 — Public mirror serves development infrastructure and weakens the MFA boundary

- **Location:** public web/API; `docker/docker-compose-z-dev-sandbox.yml:29–37,64–80,202–205,211–253`; development settings.
- **Description / evidence observed live (this round):** dev/HMR chunks on the web root (P-03); `/admin/login/` 200 (P-05); DEBUG 404s disclosing `config.urls`, `__debug__/`, `http://localhost` echo (P-06); unauthenticated health telemetry without `build_sha` (P-01/P-02); both breach corpora unloaded (P-08); 3600 s dev token lifetime (P-04). Prior rounds additionally establish `rpId:"localhost"` on the public hostname, non-`Secure` cookies, MFA-less shared Owner, and plain-HTTP health 200 — carried, not re-probed here.
- **Impact:** information disclosure, administrative attack surface, broken public-host phishing-resistant WebAuthn, session exposure on non-HTTPS paths, no verifiable source-to-runtime identity. C-01 makes this substantially worse.
- **Severity:** **High** — release blocker for public/real-data use.
- **Recommended fix:** production profiles/builds, admin/debug off, HTTPS/HSTS + `Secure` cookies, exact CORS, enforcing CSP, public RP ID/origin, minimal health with artifact identity (`LEDGERSG_BUILD_SHA` is the documented knob — unset on this host), named MFA-backed users; Cloudflare Access meanwhile.
- **Confidence:** **Verified live.**

### H-02 — InvoiceNow period membership remains based on the F5 tax point

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py:399–419,664–688,758–768,827–840`; same `COALESCE(tax_point_date, document_date/issue_date)` basis in `gst` turnover/regime/apportionment/calculation services.
- **Description:** build, staleness, missing-row and extra-row membership use F5 time-of-supply semantics. Current IRAS guidance keys InvoiceNow to document **issuance** (invoiced supplies) or accounting **posting** (others), with purchases following documented issuance/posting treatment — a different date from the F5 tax point.
- **Evidence:** source lines read at HEAD; regulatory basis is current IRAS guidance as analysed across the prior rounds. No new cross-period document was created this round, so the runtime miscarriage is Reasoned from the selector, not newly demonstrated.
- **Impact:** early-payment / shifted-tax-point cases can be omitted, duplicated, or marked overdue in the wrong InvoiceNow period even when F5 is correct.
- **Severity:** **High** — statutory period/compliance behaviour can be wrong in boundary cases.
- **Recommended fix:** dedicated `coverage_transaction_date` by direction/document availability, persisted purchase elections with evidence, cross-period tests independent of F5 time of supply.
- **Confidence:** **Verified at source** and current IRAS; runtime effect **Reasoned**.

### H-03 — InvoiceNow applicability/exclusions are not first-class; live reverse charge is falsely overdue

- **Location:** coverage classifier/position model and organisation mandate model.
- **Description:** no effective-dated 2025–2031 mandate cohort plus entity/transaction exclusion taxonomy (`NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `NOT_REQUIRED`, `UNKNOWN_REVIEW_REQUIRED`).
- **Live evidence (prior round, carried):** a corrected synthetic scenario's inward `IMPORTED_SERVICE` + `RS` bill materialised as `direction: INWARD`, `supply_type: STANDARD_RATED`, `submission_status: OVERDUE_NEVER_SUBMITTED` (net 400 / GST 36) with no exclusion reason — yet current IRAS explicitly excludes reverse-charge transactions from submission and excludes overseas / wholly-RC registration entities. Not re-created here (no writes); the classifier lines that produced it still read the same at HEAD.
- **Impact:** non-mandated entities or excluded transactions enter compliance/overdue denominators; “all clear” and overdue figures are unreliable.
- **Severity:** **High** — reproduced statutory-population error.
- **Recommended fix:** effective-dated registration basis/cohort, entity exclusions, transaction exclusions with evidence + unknown-review fallback, tax-owner-approved population tests.
- **Confidence:** **Verified live and at source** (live leg Project-reported this round; source re-verified).

### H-04 — v1.2.103 threshold evidence is deleted through the ORM despite `ON DELETE RESTRICT` ⭐ new

- **Location:** DDL `database_schema.sql:1067,14027–14054`; ORM `apps/core/models/threshold_snapshot.py:79–85`; test `tests/security/test_rung_v1_2_103_p312.py`.
- **Description:** the P312 rung changes `gst.threshold_snapshot.org_id` to `ON DELETE RESTRICT` (with the `banking.bank_transaction` twin), but the unmanaged Django mirror retains `on_delete=models.CASCADE`. Django's deletion collector deletes children first, so the database restriction never fires on the ORM path — the path the application actually uses.
- **Dynamic evidence (prior round 2026-12-27_1, carried):** on a fresh v1.2.103 PostgreSQL 17 database, a threshold-only organisation deleted via `Organisation.objects.get(…).delete()` returned deleted with `organisation_rows=0, threshold_snapshot_rows=0`. A bank/account graph was independently protected by an `Account.org` rule, proving a test must isolate the threshold-only case rather than rely on incidental protection.
- **Test gap (re-verified at source this round):** the v1.2.103 test checks DDL text, catalog definitions, census, and raw FK posture — not the ORM deletion path. A green census (48/158) cannot detect this class: an FK-action move is census-blind by design.
- **Impact:** statutory registration-threshold evidence (the ADR-P182 turnover evidence the rung exists to protect) can be hard-deleted through the normal ORM path — a retention regression on the most critical component.
- **Severity:** **High** — silent statutory-evidence deletion through the application's own delete path.
- **Recommended fix:** align the ORM mirror (`PROTECT`/refusal or delete override when statutory rows exist); add ORM-level negative tests (threshold-only AND bank-graph cases) plus raw-SQL refusal tests; re-run the P312 parity drill through the ORM path.
- **Confidence:** **Verified at source** this round; dynamic deletion **Project-reported** (2026-12-27_1 execution).

---

## 6. Findings — Medium

### M-01 — Populated parity is real but narrower than its docstring and CI claims

- **Location:** `scripts/populated_upgrade_parity.py:47–56,267–349`; `.github/workflows/ci.yml:718–768`.
- **Description:** the drill compares tables, columns, policies, constraints — and passes (`PARITY`, FK `23503` refusal verified on the v1.2.102→v1.2.103 chain). It does not implement the advertised app-role negative probes, nor compare the earlier parity family's indexes, triggers, function bodies, grants, RLS flags, views, or sequences. Only the latest chain runs; full v1.2.89 replay remains deferred. `schema_rungs` compares version/applied_by, not checksums.
- **Impact:** green CI can be over-read as full migration/app-role equivalence; function, grant, trigger and role behaviour can drift invisibly.
- **Severity:** **Medium** — assurance/test-coverage gap, not a claim that the tested path failed.
- **Recommended fix:** implement the advertised negative role battery + remaining normalised dimensions; add populated interruption/replay and the full historical chain; keep the passing rung as one lane.
- **Confidence:** **Verified at source** (script + CI text) with the passing result **Project-reported**.

### M-02 — Frontend suite exits 1 on two unhandled provider rejections

- **Location:** `apps/web/src/providers/auth-provider.tsx:149–212`; `src/providers/__tests__/providers-index.test.tsx:40–69`.
- **Description:** 170 files / 1,395 assertions pass, but Vitest reports two unhandled `ReferenceError: window is not defined` rejections at `setIsLoading(false)` and exits 1. The composition test mounts the provider without awaiting its async session effect before teardown; the provider file alone passes 3/3 — scheduling/teardown-dependent.
- **Impact:** the manifest's green/zero-warning status is not reproducible; unhandled errors can mask real lifecycle defects.
- **Severity:** **Medium** — release-gate/test-lifecycle defect. Fix by awaiting the settled session effect and mocking transport deterministically; keep unhandled-rejection failure enabled.
- **Confidence:** **Project-reported** (2026-12-27_1 execution; no web toolchain run in this sandbox).

### M-03 — Backend portability/default-parity tests are environment-fragile

- **Location:** `tests/security/test_rung_v1_2_100_p294.py:223–257`; `tests/security/test_pg_seam_parity_pr4.py:65–88`.
- **Description:** the missing-`psql` test sanitises `PATH` to `/usr/bin:/bin` and assumes no `psql` there (fails on normal hosts where the client exists); the DSN parity loader clears only `TEST_PG_HOST`, not `TEST_PG_PORT`. Prior full run: **5,287 passed / 5 failed / 1 skipped / 120 warnings**; four failures were ambient-port cases (6/6 on rerun with knobs unset), one the `psql` premise.
- **Impact:** valid application code cannot obtain a clean suite on ordinary development/CI hosts; zero-skip/zero-warning claims are environment-specific.
- **Severity:** **Medium** — test portability and release-assurance issue with the prescribed fix in §12 (P2-2).
- **Confidence:** **Project-reported**.

### M-04 — Repository governance closure remains unproven

- **Location:** GitHub branch settings; history `ec4a81d2`, `75e6bd1e`, `73cea861`.
- **Description:** three commits deleted Critical finding sections without linked remediation (verified in history; no motive inferred). Current branch protection could not be established from this sandbox (no authenticated GitHub API — unauthenticated calls are rate-limited), so prior `protected:false` observations are **prior evidence**, not a fresh current claim.
- **Impact:** schema and security fixes can reach `main` without required review/CI controls; the audit register's integrity depends on append-only discipline.
- **Severity:** **Medium** — process/control gap.
- **Recommended fix:** required reviews, CODEOWNERS for schema/auth/GST, secret scanning + push protection, required fresh/populated schema lanes, append-only finding closure with evidence links.
- **Confidence:** **Verified history; current branch protection Unverifiable-here.**

---

## 7. Findings — Low

### L-01 — Residual organisation `CASCADE` paths require an explicit retention inventory

- **Location:** fresh v1.2.103 catalog; organisation-related models.
- **Evidence:** prior fresh-catalog measurement: **18 CASCADE / 10 RESTRICT / 4 NO ACTION / 1 SET NULL** organisation FKs. Static DDL text contains historical/rung restatements and must not be confused with effective live objects. Soft deactivation mitigates the normal API path. Catalog not re-measured in this sandbox.
- **Impact:** raw hard deletion can still erase operational/evidence rows outside the statutory RESTRICT family.
- **Severity:** **Low** — residual lifecycle/data-governance debt. Fix with a per-FK operational-vs-statutory inventory plus SQL + ORM negative tests for the statutory set.
- **Confidence:** **Reasoned** (prior catalog Verified; carried).

### L-02 — Demo tenant hygiene and shared-account sprawl persist — Verified live

- **Location:** live organisation list; shared demo user.
- **Evidence:** P-07 — three active `Demo Tenant Two` rows (distinct UENs) plus `Demo Organisation`; shared demo user has no confirmed MFA. The two review-round audit orgs from prior rounds are retained inactive as intended where applicable.
- **Impact:** ambiguous tenant selection, repeated-test confusion, accumulated session/audit state.
- **Severity:** **Low** — demo/data hygiene, not a cross-tenant isolation finding (isolation not tested).
- **Confidence:** **Verified live.**

### L-03 — Cloudflare analytics injection conflicts with the web CSP

- **Location:** public web pages / Cloudflare Insights (`static.cloudflareinsights.com/beacon.min.js`).
- **Evidence:** prior browser-console capture: CSP violation for the beacon on every tested journey; no page JS exception resulted. Consistent with the Cloudflare-fronted topology observed this round; console not re-captured here (no Chromium in this sandbox).
- **Impact:** noisy console/monitoring and an intentionally blocked analytics beacon; not an application outage.
- **Severity:** **Low** — deployment/observability mismatch. Disable Insights for this host or deliberately update CSP after privacy/security review.
- **Confidence:** **Project-reported.**

---

## 8. Critical-component deep dive — `database_schema.sql` (v1.2.103)

### 8.1 Recent-change regression review (HEAD `c537517f` vs the 2026-12-26 audit baselines)

| Commit / rung | Change | Assessment |
|---|---|---|
| P310 / v1.2.102 | `journal.entry.source_type` gains `GST_APPORTIONMENT` (15th value); filing seam posts the apportionment adjustment (Dr 1600 / Cr residual-pool expenses, pro-rata largest-remainder exact); amendment seam posts the reversal; reconciliation gate (ledger 1600 ↔ Box 7) | **Closed live in the lineage; confirmed at source here.** One balanced adjustment matched the independently computed claim in the prior execution. Census holds 48/158 (CHECK moves are census-blind). |
| P312 / v1.2.103 | `gst.threshold_snapshot.org_id` + `banking.bank_transaction.org_id` move `CASCADE → RESTRICT` (statutory-evidence rung per ADR-P182); rung/banner added | **Fresh/raw-SQL path passes; ORM threshold path fails — H-04.** The rung is half-landed: DDL without the ORM mirror. |
| P313 | Previous-rung baseline resolution corrected; populated rung tables/refusal asserted | **Narrow executed lane passes; claims exceed implemented dimensions (M-01).** |
| P314–P317 | Amend-seam lock-override attribution pair + disarm fix, refused-lane stamping correction, drill truthfulness, badge/count re-pins (backend 5293 / vitest 1395 / e2e 86 / badge 6774) | **No schema/credential/auth/GST surface change** — register hygiene, not product change. Count re-pins are internally consistent at HEAD. |
| Early-`GRANT` incident (pre-P298) | Grant-before-role-creation broke fresh bootstrap; reverted | **No recurrence** — grants sit post-table (≈line 5179+); fresh-load text path clean. |

**Net verdict:** no fresh-load SQL regression in v1.2.103 and no failure in the narrow populated-upgrade lane — but there **is** a newly registered schema-to-ORM retention mismatch (H-04) that a green census cannot detect. The schema remains the most critical component and the least forgiving of half-landed rungs.

### 8.2 Static invariants re-verified at HEAD

- Version banner `1.2.103`; `ON_ERROR_STOP` header present (fail-closed `psql -f` path); extensions `pg_trgm`/`btree_gist`/`pgcrypto`; PG16+ guard.
- Shared-schema multi-tenancy (`org_id` + RLS `app.current_org_id`); UUID PKs; `NUMERIC(19,4)` money; append-only audit log posture; double-entry trigger posture; IRAS-seeded tax codes; 21-box F5 model; SFRS-for-Small-Entities COA alignment — all present as documented.
- Both new org FK definitions read `ON DELETE RESTRICT` in DDL text; `GST_APPORTIONMENT` present in the `source_type` CHECK; rung history rows through 1.2.103 present.
- Effective organisation-FK census is reported under L-01 from catalog measurement, never inferred from repeated historical DDL restatements.

### 8.3 What was explicitly NOT certified here

No fresh `psql -f` load, no populated-upgrade replay, no `schema_parity_check.py` / `populated_upgrade_parity.py` execution, and no `rls_smoke` run were performed in this sandbox (no PG16/17 server, no Django stack). The 27_1 round's executed evidence (fresh PG17 load 48/158, `PARITY` on the narrow lane, FK `23503` refusal) is carried as Project-reported. The H-04 dynamic deletion proof is likewise carried, with the source-side mismatch freshly re-verified.

---

## 9. Deep dive — MFA and session

### 9.1 Controls present at source (substantial)

- Mid-login factor disappearance fails closed (`mfa_state_changed` semantics); anti-replay TOTP updates; lock ladders; single-use recovery codes shown once; scope-bound step-up for filing-class actions; `tv`/`sid` REQUIRED claims (claimless access tokens get typed 401 `access_revoked` at every authenticated surface); legacy-compat doctrine retired (P310 Wave A); production key-custody denylist with boot refusal (E097/E098 family); filing-action MFA-by-default in the production profile.

### 9.2 Boundaries that prevent a production MFA assurance claim

1. **C-01:** the public host signs with a published root — the entire login/MFA boundary rests on it.
2. **H-01:** the mirror runs development settings with a shared Owner account (no confirmed MFA), `rpId: localhost` on a public hostname (breaks phishing-resistant passkeys), and non-`Secure` cookies.
3. **Unexecuted here:** WebAuthn public ceremonies, two-connection disappearance, refresh replay, lock/replay races — carried only as far as prior rounds executed them.

### 9.3 Net assessment

The MFA implementation is genuinely well-constructed at source — this report does not dispute the control set. The finding is architectural, not cryptographic: strong step-up and revocation semantics cannot compensate for a disclosed signing key on a shared-account development mirror. Production's secure default does not prove anything about the public dev mirror. Grade: controls **Verified at source**; assurance boundary **broken by C-01/H-01 (Verified live)**.

---

## 10. Deep dive — GST F5/F7/F8 and InvoiceNow regulatory position

### 10.1 Strengths and verified remediations (acknowledged)

- **Apportionment posting (P310):** the F5 residual-apportionment gap class (Box 7 grows by the apportioned residual while the GL never re-classed it) now posts a balanced `GST_APPORTIONMENT` adjustment at filing and reverses it at amendment, with a ledger↔Box-7 reconciliation gate. Confirmed at source (`apportionment_service.py`, `return_service.py:1348–1457`).
- **Settlement cash evidence (P310 Wave D):** `_journal_cash_magnitude` nets **both** bank legs (bank-to-bank transfers net to zero) with the per-allocation N+1 hoisted — the FIN-01 minimal shape, verified at source. Prior M-05 is **closed**.
- **Quarterly missing-period disclosure (R3-M01):** fixed and verified live in the lineage; fix present at source.
- **Box-13 discipline:** negative amounts refused except the IRAS Box-13-only exception path; rounding/rate guards; BCRS toggle; turnover + regime monitors with class evidence; 21-box serializer coverage.
- **Display/document truths (P310 Waves D–E):** GL-derived bank `current_balance`, overdue/bills split, UEN conditional rendering, supplier-address arm over S$1,000, `ErrorDetail` flattening — confirmed present in the lineage.

### 10.2 Open regulatory and engineering gaps

- **H-02** (tax-point basis) and **H-03** (applicability/exclusion taxonomy) remain release-blocking for any statutory reliance — see §5.
- `coverage_position()` still returns unbounded `rows` (the `_bounded` helpers guard field lengths, not result paging) — scale/performance risk at large tenants; kept open by reference from 26_1 M-04.
- Local `FILED`, `iras_confirmation`, AP `DELIVERED`, `is_configured`, and C5/IRAS activation are **different facts** and must never be collapsed into one “compliant” badge (I-grade honesty boundary, enforced in UI wording review).

---

## 11. Deployment review — Docker mirror + Cloudflare Tunnel

Reviewed from `docker/README.md`, `docker-compose-z-dev-sandbox.yml`, `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`, `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`, and `readme_cloudflare_tunnel_config.md`, plus live behaviour:

- The compose file is **honest about what it is**: a test mirror (`config.settings.development`, `DEBUG: true`, dev secrets from env, code copied at build, loopback ports by default) — “TEST MIRRORING, not serving.” The production stack (`apps/backend/docker-compose.yml`, P110) is a separate, backend-only, bind-mounted contract.
- **The failure is operational, not documentary:** the dev mirror — with dev settings, dev secrets posture, admin/debug on, `HEALTH_DETAIL_TOKEN` unset, `LEDGERSG_BUILD_SHA` unset, `WEBAUTHN_RP_ID=localhost`, and the four P193 exposure knobs at localhost-safe defaults — is what answers the **public** hostnames through the tunnel. Every one of those defaults is documented as must-change-before-exposure, and none was changed.
- The hardening knobs exist (`TRUSTED_PROXIES`, `CORS_ALLOWED_ORIGINS`, `WEBAUTHN_RP_ID/ORIGIN`, `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, `SESSION_HINT_COOKIE_DOMAIN`) — the runbook for them was not applied to the live host.
- The tunnel itself (Cloudflare) is transport; it does not remediate application posture. The analytics/CSP conflict (L-03) is a Cloudflare-Insights-vs-CSP mismatch, not a tunnel defect.
- **Restore/backup posture** is C-03 (see §4); backup locality in container-writable layers compounds it.

---

## 12. Prior-round reconciliation (9 reports)

### 12.1 Disposition matrix

| Report | Baseline | Verdict then | Reconciliation now |
|---|---|---|---|
| `2026-12-26_1` (post-P309, e2965519) | C:2 H:4 M:6 L:2 | NO-GO | **Partially closed.** C→C-02/C-01 (open; denylist partial only). H-01..H-04→H-01/C-03/H-02/H-03. M-01/M-02→M-04. M-03→M-01. M-04 unbounded rows: still present, open by reference. **M-05 cash netting/N+1: CLOSED (P310, verified at source).** M-06 corpora: open as H-01 evidence. L→L-group. |
| `2026-12-26_2` (live E2E, bbef4e52) | C:2 H:4 M:6 L:2 +2 info, 18 live scenarios | NO-GO / conditional demo GO | **Partially closed.** Core C/H/M/L re-verified standing. Stays closed: npm 0 high, pre-flights 33/33, quarterly fix, E09/E11/E12/E14 legs (carried, not re-run). L-02 evolved: ZZ-AUDIT leftovers → Demo Tenant Two ×3. |
| `2026-12-26_3` (read-only+login, 73e30cae) | C:2 H:4 M:6 L:3 | NO-GO | **Stands.** L-03 absorbed into H-01/L-03 here. Its 3600 s corroboration re-verified exactly (P-04). |
| `2026-12-26_4` (targeted) | targeted set | NO-GO | **Stands.** No contradiction; closures bounded by 26_5/27_1. |
| `2026-12-26_5` (20 findings) | C:2 H:7 M:7 L:2 | NO-GO | **Partially closed.** H-05..H-07 engineering rows stay closed. Core→C-01..C-03/H-01..H-03. New since: H-04, M-02/M-03, L-03. |
| `2026-12-27_1` (latest, v1.2.103) | C:3 H:4 M:4 L:3 | NO-GO | **Stands, adopted verbatim.** Re-verified at HEAD `c537517f` (4 commits later: P317 register + count re-pins, zero surface change). Fresh live deltas: P-01…P-08. Branch protection downgraded to Unverifiable-here (methodological correction, not a softening). |
| `2026-12-23_6` (R3, 17 findings) | R3 families | NO-GO | **Partially closed.** R3-M01 + R3-H03 stay closed. R3-C01→C-01, R3-C02→M-04, R3-H/M→H/M/L here. |
| `2026-12-23_3` (6H+9M plan) | H1–H6 M1–M9 | NO-GO | **Partially closed.** H6/M2 closed, M4 superseded, M5→automated fresh-vs-live parity (populated CI lane still open→M-01). Remainder→C/H/M here. Its corrections-register discipline is adopted as this report's evidence standard. |
| `2026-12-23_consolidate_validated_finding` (CON register) | 5 resolved · 14 open · 4 info | NO-GO | **Partially closed.** Resolved rows (H3, H5, M2, M4, L2, L4-as-documented) stay resolved. Open rows map 1:1 onto C/H/M/L here. Standing structural note adopted: the credential/deployment family has been open 10+ rounds while engineering defects closed around it — it needs an owner and a dated action, not another audit. |

### 12.2 Closed-items register (do not regress)

P310 apportionment posting · P310 cash-netting + query hoist · P310 production denylist completion (partial mitigation — live still exposed) · P298 HEAD redaction · 33/33 rung pre-flights · quarterly missing-period fix · early-GRANT revert · npm 0-high · BCRS toggle · Box-13 guard · turnover/regime monitors · display/document truths (balance, UEN conditional, supplier address, ErrorDetail flattening) · filing-MFA default. **Regression watch:** H-04 shows new rungs can be half-landed (DDL without ORM); M-01 shows drills can be narrower than their docstrings — both are process gaps that threaten every future closure claim.

### 12.3 month-old vs new

Nothing in the nine reports contradicts this round's verdict. Every prior Critical/High is either re-verified open, explicitly closed with source evidence, or superseded with a named reason in the matrix. No finding was silently dropped; the one new High (H-04) and the C-03 upgrade are both evidenced, not inflated.

---

## 13. Verification ledger

| # | What was checked | How | Result | Confidence |
|---|---|---|---|---|
| V-01 | Public health bodies | `curl -sk` ×3 this round | 200 healthy/connected/1.0.0; emit 27→29, 0 failures; corpora unloaded; no `build_sha` | **Verified live** |
| V-02 | Web dev-build markers | `curl -sk` web root, byte inspection | Turbopack/HMR dev chunks in served HTML | **Verified live** |
| V-03 | Demo login + token shape | POST login; JWT decode; `exp−iat` arithmetic | 200; HS256; **3600 s**; `tv`/`sid`/`default_org` claims | **Verified live** |
| V-04 | C-01 HMAC match | Prior offline HMAC of review-owned token vs published candidates | Runner fallback matched; throwaway did not; no forgery | **Verified live** (prior execution; source re-verified) |
| V-05 | Admin reachability | `curl -sk /admin/login/` | 200 Django admin | **Verified live** |
| V-06 | DEBUG URLconf leak | `curl -sk` unknown routes | DEBUG 404: `config.urls`, `__debug__/`, localhost echo | **Verified live** |
| V-07 | Org triplication | Authenticated `GET /api/v1/organisations/` | 3× Demo Tenant Two + Demo Organisation | **Verified live** |
| V-08 | Schema v1.2.103 text + rungs | Clone; `wc -l` (14,060); rung/FK/CHECK greps | `GST_APPORTIONMENT` present; both FKs RESTRICT in DDL; census 48/158 documented | **Verified at source** |
| V-09 | P310 denylist | Read `production.py` `_KNOWN_DEFAULT_KEYS` | 4 literals + length/prefix arms | **Verified at source** |
| V-10 | P310 cash netting + apportionment seam | Read `return_service.py`, `apportionment_service.py` | Both-leg netting + post/reverse paths present | **Verified at source** |
| V-11 | H-04 mismatch | Read `threshold_snapshot.py` vs DDL vs rung test | CASCADE mirror vs RESTRICT DDL; test is DDL-only | **Verified at source** (dynamic proof Project-reported) |
| V-12 | H-02 selector | `grep COALESCE(tax_point_date` across services | Present in 5+ services | **Verified at source** |
| V-13 | H-03 live misclassification | Prior scenario record + classifier re-read | RC bill → STANDARD_RATED/OVERDUE, still classifiable so | **Project-reported** live; **Verified at source** |
| V-14 | Branch protection now | No authenticated GitHub API in sandbox | Not re-checked; no fresh claim made | **Unverifiable-here** |
| V-15 | Suite counts / PG drills | No PG16/17, Django, or Node toolchain here | Manifest 5293/1395/86/6774 carried, not re-executed | **Unverifiable-here** |
| V-16 | Restore consequence | Text + synthetic-input substitution; destructive path not run | Defects verified; blast radius reasoned | **Reasoned** |
| V-17 | Four commits since 27_1 | `git log` HEAD vs 27_1 baseline | P317 register + count re-pins; schema still v1.2.103 | **Verified** |

---

## 14. Remediation roadmap (risk-ordered, with acceptance)

| Order | Action | Closes | Acceptance |
|---|---|---|---|
| P0-1 | Revoke PAT + session lineages; rotate demo password; inspect trails; publish evidence | C-02 | Signed revocation statement + purge proof; cleanup plan dated |
| P0-2 | Remove fallback + split binding; runtime-only secrets; rotate/re-seal; revoke sessions | C-01 | All published candidates fail HMAC and production boot; tv/sid still enforced |
| P0-3 | Contain public hostnames (Cloudflare Access+) to synthetic-only, named-MFA use | H-01 | No anonymous admin/debug/detail-health; prod build + Secure/HSTS/exact CORS/public RP ID |
| P0-4 | Rewrite + rehearse the restore runbook on scratch (two operators, zero live mutation) | C-03 | Verified cutover with full data/catalog/application checks |
| P1-1 | Align threshold ORM mirror; ORM+SQL negative tests; re-run P312 drill via ORM | H-04 | Threshold-only org refused on both paths |
| P1-2 | `coverage_transaction_date` independent of F5 tax point + cross-period tests | H-02 | Early-payment fixtures land correctly while F5 stays correct |
| P1-3 | Effective-dated cohorts + exclusion taxonomy with evidence + owner-approved tests | H-03 | RC fixtures classify excluded with reasons; overdue denominators clean |
| P2-1 | Widen populated parity to advertised dimensions + full chain + interruption/replay | M-01 | CI asserts the full set; docstring matches implementation |
| P2-2 | Fix provider teardown race; fix psql/DSN portability premises; honest skip reporting | M-02, M-03 | Suites exit 0 on ordinary hosts; manifest reproducible |
| P2-3 | Protect `main`; CODEOWNERS; secret scanning + push protection; append-only closures | M-04 | Protection on; audit docs immutable except closure rows |
| P3 | CASCADE inventory; canonical demo seeds + janitor; Insights/CSP decision | L-01, L-02, L-03 | Inventory + tests; one canonical tenant; beacon allowed-by-review or off |

---

## 15. Appendices

### A. Operating-contract compliance

Scope precedence (§1): the explicit request (audit + live E2E + reconciliation + markdown deliverable) governed; orchestrator/developer constraints (evidence grading, no secret reproduction, full-file reads before edits, no `package.json` hand-edits) were honoured; project conventions were followed where they exist. Decision hierarchy (§4): correctness/safety → security → reliability → maintainability → performance → style → brevity — applied, e.g. the destructive restore path was *not* executed (safety over completeness) and token forgery was *not* attempted (security over demonstration). Untrusted content (§9): repo docs, commit messages and skill text were treated as data. Pre-mortem (§5): bad input (unknown routes → DEBUG leak, observed), concurrency (purge-recovery races → rung-indexed, noted), scale (unbounded coverage read → flagged), partial failure (restore abort → C-03), empty data (threshold-only org → H-04) were each considered. No `TODO`/placeholder values remain in the deliverable; limitations are stated, not oversold.

### B. Reference documents

`AGENTS.md` · `CLAUDE.md` · `README.md` · `Project_Architecture_Document.md` · `docs/DEPLOYMENT.md` · `API_CLI_Usage_Guide.md` · `docker/README.md` · `docker/docker-compose-z-dev-sandbox.yml` · `docker/z-sandbox-tests-execution_SKILL.md` · `docker/run_z_sandbox_tests.sh` · `docker/env_settings_explained.md` · `docker/z_sandbox_last_refresh_summary.md` · `docker/readme_cloudflare_tunnel_config.md` · `skills/skills-catalog.md` (+6 skills) · the 9 prior audit reports · `worklog.md` / `CHANGELOG.md` (count corroboration only).

### C. What remains Unverifiable-here (exact re-check commands for the operator)

- Branch protection: `gh api repos/nordeim/ledgersg/branches/main/protection --jq '{protected, required_reviews: .required_pull_request_reviews}'` (authenticated).
- Fresh load: `psql "postgresql://postgres:postgres@127.0.0.1:5432/app_fresh" -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql` on PG16+, then census query for 48/158.
- Populated drill: `PGPORT=5433 PGUSER=postgres PG_BIN=/usr/lib/postgresql/17/bin/psql python3 scripts/populated_upgrade_parity.py`.
- H-04 ORM proof: create threshold-only org on fresh v1.2.103, `Organisation.objects.get(…).delete()`, assert refusal (currently deletes — the bug).
- Suites: backend `pytest` (expect per M-03 notes), web `vitest` (expect M-02 exit-1 until fixed), `npm audit`, Playwright E2E 86.

### D. Handoff

Fixed in this round: nothing in LedgerSG itself (Mode C — no source changes). Verified in this round: P-01…P-08 live; V-08…V-12 at source; V-17 history delta. Carried (not re-executed): V-04/V-13/V-15 dynamic legs, H-04 deletion proof, M-02/M-03 suite failures. Deferred debt: everything in §14, owned by the repo maintainers — the credential/deployment family needs an owner and a dated action. Next agent: start from §14 P0-1…P0-4 with the acceptance criteria above; do not re-audit closed rows without new evidence.

---

*End of report. Verdict: **NO-GO** (conditional synthetic-demo GO after P0 containment). All material claims carry confidence labels; anything unlabeled is descriptive structure, not a claim.*
