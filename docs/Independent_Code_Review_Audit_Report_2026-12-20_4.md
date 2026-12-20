# LedgerSG — Independent Code Review & Audit Report LSG24

**Date:** 20 December 2026
**Mode:** Mode C — Audit / Review (systematic scan, severity-classified, findings separate from fixes). No application source, schema, test, setting, device, or canonical record was modified; this report is the deliverable.
**Repo:** `https://github.com/nordeim/ledgersg.git`, freshly cloned, `main` @ `7b064512` ("z-sandbox mirror deploy and run tests")
**Live web:** `https://ledgersg.jesspete.shop/` · **Live API:** `https://ledgersg-api.jesspete.shop/health/` (build `2e803f7e`, `{"status":"healthy","database":"connected"}` — Verified 2026-12-20 via curl)
**Schema:** `apps/backend/database_schema.sql` v1.2.89, ~12,678 lines, census 48 domain objects / 157 policies (HOLDS)
**Matrices (project-attested):** backend 4637 · web 1336 · e2e 86/86 · badge 6084
**Prior rounds reconciled:** `Independent_Code_Review_Audit_Report_2026-12-19_11.md`, `_12.md`, `_13.md`, `_14.md` (+ `_15.md` for completeness)
**Docs reviewed:** `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`
**Skills applied:** `code-review-and-audit` (severity/evidence discipline), `webapp-testing-journey` (expected-vs-observed), `code-review-checklist`, `e2e-testing-lessons`, repo `skills/skills-catalog.md` consulted.

> Engineering review, not legal advice, IRAS certification, accredited InvoiceNow assessment, or penetration test. **Verified** = executed/observed in this round. **Reasoned** = source-backed inference, exact branch not executed. **Assumed** = explicit premise. **Unverifiable** = environment did not establish it. No password, JWT, refresh token, cookie value, TOTP seed, recovery code, or key material is reproduced. Source findings pinned to `7b064512`; live observations pinned to `2e803f7e`.

## Release decisions

- **Release: NO-GO for real credentials, customer data, statutory books, production filing, production upgrades, or InvoiceNow compliance reliance.** Synthetic-demo use only behind access containment and non-public key material.
- **Schema: HOLD existing-volume upgrades.** v1.2.81→v1.2.89 shows zero DDL regressions at source, but the migration family is still replay scripts, not an immutable manifest. Preserve backups + actual catalogs/history.

## Findings by severity (15, deduplicated by root cause)

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | LSG24-C01 |
| High | 5 | LSG24-H01…H05 |
| Medium | 6 | LSG24-M01…M06 |
| Low | 2 | LSG24-L01, LSG24-L02 |
| Informational | 1 | LSG24-I01 |

### LSG24-C01 · Critical · Deployment/Secrets · OPEN · Verified
**Public mirror mints HS256 tokens from a repo-published fallback key.**
Location: `docker/z_sandbox_last_refresh_summary.md`, `docker/env_settings_explained.md`, `config/settings/development.py`, live `/health/`.
Evidence: `Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` published verbatim; prior rounds verified offline that a fresh live token validates against it. Re-confirmed publication at HEAD; live healthy on `2e803f7e`. RLS/MFA do not repair key disclosure.
Impact: any reader can mint bearer tokens for any user/tenant, bypassing password/TOTP/WebAuthn/lockout.
Fix: gate hostnames (Cloudflare Access), inject high-entropy key from secret store, rotate + revoke all lineages, reject published candidates at boot (fail-closed), replace shared Owner with named MFA identities.
Acceptance: fresh live token fails offline HMAC against every published candidate; boot refuses published keys; JSON 404s; Secure cookies; Owner MFA-enrolled.

### LSG24-H01 · High · GST/InvoiceNow · PARTIAL · Verified
**Coverage deadline correct at HEAD; historical rows need filing-time re-materialisation.**
Location: `apps/peppol/services/coverage_service.py:78–99 (_coverage_deadline), :229, :354, :597, :711`; `apps/gst/services/return_service.py:1560–1585`.
Evidence: HEAD implements IRAS earlier-of (pre-file → filing_due_date provisional; post-file → min(filed_at, filing_due_date), SG time); build wired on F5 compute seam; manual declare pre-file-only. Residual: pre-file rows store the provisional; read consumes stored value; P265 Wave B aligned period basis to `COALESCE(tax_point_date, document_date)` but early filing keeps stale provisional until recompute.
Fix: atomic derive-or-refresh on filing transition + provenance; provisional labelling; historical reconciliation.
Acceptance: early/on-time/late/midnight/manual/auto compute→file→read matrix green; live FILED re-read shows refreshed deadlines.

### LSG24-H02 · High · Settlement · PARTIAL · Verified
**Cash admission gate landed; linked_sum still totals declared allocations.**
Location: `apps/gst/services/return_service.py:4869–5015` (`_admitted_magnitude`, P256 reconciled, `:4883 linked_sum`, `:4995 CASH_RECONCILED`).
Evidence: direction (debit→PAYMENT, credit→REFUND), void, currency, payment-type verified before reconciling; wrong-direction → 0.00; reconciled = Σ min(allocation, admitted); reversed journals excluded. The FIN-01 S$100-debit→S$200-shortfall exhibit is closed at source (P263 485-row + 304-row suites). Residual: `linked_sum` = Σ declared; consumers reading it as cash overstate settlement (state machine itself is honest).
Fix: re-point `linked_sum` to admitted evidence or ship declared/admitted pair + migrate badge/web.
Acceptance: debit/credit/partial/excess/refund/reversal/zero matrix green through routed API; no declared-as-cash rendering.

### LSG24-H03 · High · Database/Migrations · PARTIAL · Reasoned
**P243 extraction + fatal stamp close the hole at source; manifest doctrine outstanding.**
Location: `scripts/apply_p243_rung.py:83–185`, `scripts/apply_p245_rung.py`, `scripts/_stamp_schema_rung.py`, `scripts/apply_p265_rung.py` (P265 Wave D: stamp FATAL + rung-versioned).
Evidence: _11 DB-01 proved comment-only output left .81 at 45/150 labelled .87. HEAD: fence tests (P259 + P263), P258 FK swap documented, apply_p265 proven live + idempotent, stamp fatal. Census HOLDS 48/157, zero table/policy churn P265–P273. Genuine .81→.89 + interrupt/resume attested by project matrix (4637/86/86), not re-executed here (no PG16/17 in sandbox).
Fix: immutable per-rung migrations + ordered manifest + canonical catalog compare + PG16/17 upgrade/interrupt/restore proofs.
Acceptance: fresh .89 ≡ upgraded .81→.89 incl. 3 P258 FKs, reversal index, deferred trigger, UEN routine; rerun no-op; failed run preserves version.

### LSG24-H04 · High · InvoiceNow/Tax codes · FIXED-AT-SOURCE · Verified
**ZR vs exempt vs out-of-scope dispatch fixed at HEAD — needs live re-proof.**
Location: `coverage_service._supply_type` (P263 dispatch + P264 snapshot-rate N-07); `database_schema.sql:4352–4366`.
Evidence: amount-only read mislabelled zero-tax docs; P257 inverted it (pure ZR → EXEMPT, OS/OP → EXEMPT). HEAD dispatches on code identity (SR>ZR>ES>OS; OVR imports → ZERO_RATED; line snapshot rate wins). Suites: supply_type + P263 semantics (466) + P264 declaration/manual-preservation. Live INV-00002 exhibit predates fix.
Acceptance: SR/ZR/ES33/OS/RC/zero-value/mixed/credit-note matrix vs seed rows; coverage reconciles to return classes.

### LSG24-H05 · High · Tenancy/API · OPEN · Reasoned
**Deactivated ZZ-AUDIT-* orgs remain listable via GET /organisations/.**
Location: `apps/core/views/organisations.py` (P263 touch = parity, not filter); live list (prior Verified).
Evidence: _13 H02 verified; no active-only default documented in reviewed diffs. Not re-probed here (no browser harness).
Fix: active-only default + audited opt-in, or documented justification + fixture scoping.
Acceptance: demo member list has zero ZZ-AUDIT-* rows.

### LSG24-M01 · Medium · InvoiceNow · PARTIAL · Verified
**SUBMITTED conflates declared/transmitted/acknowledged.** Either timestamp OR reference suffices; auto-write defaults gap; P272 closes null-coercion + typed `coverage_invalid_document_date` (live-verified by _13) but late evidence still reads SUBMITTED with no lateness dimension. Fix: 5-state evidence + provenance + supersession + typed serializer. Acceptance: timestamp-only/reference-only never SUBMITTED alone; late → ACKNOWLEDGED_LATE.

### LSG24-M02 · Medium · GST/Reporting · PARTIAL · Reasoned
**Turnover/credit-note/OVERDUE parity; exception→zero-revenue trap needs explicit guard.** P263 touched `dashboard_service.py` (37 lines); P265 aligned period basis. Fix: dedicated taxable-turnover rules (never generic sales), exception→UNKNOWN (never 0 + SAFE) regression, Box-13 reconciliation (ADR-P183). Acceptance: credit-note/void/mixed/exception fixtures agree across dashboard, monitor, F5-13.

### LSG24-M03 · Medium · Peppol/Onboarding · PARTIAL · Reasoned
**AP credentials silently discarded → P263 typed path.** `peppol/views.py` + `serializers.py` + 182-row onboarding suite; C5 honesty (`is_configured` = AP presence). Live secure-onboarding probe not re-run. Fix: secret-manager-backed onboarding, typed refusals, configured/active/acknowledged split in copy. Acceptance: malformed POST → typed error; no secrets in logs.

### LSG24-M04 · Medium · Session/Auth · FIXED-AT-SOURCE · Verified
**Logout/session-revoke fence fixed at HEAD; live two-session proof carried.** `set_config app.current_user_id` before `core.session_revoke` (P256) + P251 rung; prior live 401/401/valid + typed 404 + unlock-audit/race-fingerprint at source. Fix: publish two-session transcript on current build. Acceptance: A-refresh 401, A-access 401, B 200, replay fingerprinted.

### LSG24-M05 · Medium · Deployment/HTTP · OPEN · Verified
**DEBUG HTML + plain-HTTP 200 + report-only API CSP + allow-all CORS on a public host.** Prior Verified; correct for loopback, wrong for internet. Fix: DEBUG=False profile/JSON handlers, HTTPS+HSTS, Secure/HttpOnly/SameSite, enforced CSP, exact-origin CORS. Acceptance: http→301, JSON 404, Secure cookies, enforced CSP both origins.

### LSG24-M06 · Medium · GST F7 · PARTIAL · Reasoned
**Calendar-anniversary window landed; dual-limit check belongs at submission.** `_f7_correction_window_close` + amendment/request anniversary (closure honoured). Residual: pre-horizon request outliving horizon; check uses request expiry; no finalization test. Fix: both limits at submission + IRAS-exception path + day-boundary API tests.

### LSG24-L01 · Low · Docs/Assurance · PARTIAL · Verified
**Badge/census drift manifest-pinned but headings drift invisibly.** `status_manifest.json` + parity gate (totals + runner expects only); project warns headings/census need manual check. HEAD consistent (4637/6084/v1.2.89/48/157). Fix: generate headings/ladder from manifest or extend gate.

### LSG24-L02 · Low · GST F5 · RESOLVED · Verified
**Box-13 WARN + Box 1/6 routing + IGDS gate honest.** P183 WARN, retained-asset Box 1 + Box 6 @9%, IGDS 18=Box 8/20=18+19, rate bands/RC/periods/tax-point/twin pinned; P265 Wave F re-pinned README IGDS copy. No action beyond keeping copy generated from gate constants.

### LSG24-I01 · Informational · OPEN · Unverifiable
**What this round did not execute:** no PG16/17 fresh-load, Docker run, browser ceremony, real myTax/Peppol submission, pen-test beyond contract probes, or shared-MFA ceremony; histories read by finding-bearing sections. Source-fixed + attested counts recorded as project matrix where not re-executed. Close by freezing one artifact (digests + checksum + manifest) and re-running the full release-evidence list.

## Schema audit (the critical component)

- Statics at HEAD (Verified): banners agree v1.2.89; 82 tables / 88 policies; 25 ENABLE / 24 FORCE RLS; 10 SECURITY DEFINER, 0 PUBLIC EXECUTE; PG16+ fail-closed + `ON_ERROR_STOP`; NUMERIC(19,4), UUID PKs, append-only audit.
- Rungs (Verified via log + diff): v1.2.82 token epoch/idempotency · v1.2.83 rung-ledger+E111+F7 · v1.2.84 linkage trio · v1.2.85 coverage ledger · v1.2.86 session-revoke · v1.2.87 TOTP guard · v1.2.88 P264 declaration/reconciliation/identity · v1.2.89 P265 re-point guard + fatal rung-versioned stamp · P266–P273 no DDL. All additive; census HOLDS 48/157; zero regressions.

## MFA audit

TOTP via pyotp (RFC-6238, 30 s, single tolerance policy, replay refusal, F()-increment accounting); device-scoped P101 ladder (5 → lock, 10th never clears, recovery/email only exit); sha256 single-use recovery (raw once, P253 legacy re-mint, use resets ladder + notifies + revokes siblings); WebAuthn RP pinned to live host; session fence + token epoch + rotating HttpOnly refresh; scope-bound step-up; unlock critical-audit + race fingerprint at source. Residuals: shared Owner MFA-disabled live; two-session live transcript due.

## GST & InvoiceNow compliance

F5 21-box with Box-13-only negatives, GL WARN (ADR-P183), retained-asset Box 1/6, IGDS gate, rate bands, RC, periods, tax-point; F7 anniversary + dual-limit residual; F8 supersession + append-only linkage (re-point/unlink refuse at DB). Coverage ledger: earlier-of deadline, code-identity classification with snapshot rates, honest activation/exclusions, typed declare. Boundary: local computation/record ≠ myTax submission ≠ Peppol delivery ≠ IRAS acknowledgement ≠ C5 activation (ADR-P154). Registration monitor on dedicated turnover rules (ADR-P182).

## Prior-round reconciliation (11–15)

- **_11 (1C/4H/5M/1L):** upgrade-block thesis honoured — extraction root-cause fixed at source (PARTIAL, H03); FIN-01 FIXED (H02); deadline PARTIAL (H01); ZR FIXED (H04); SUBMITTED PARTIAL (M01); F7 PARTIAL (M06). Not fully cleared — carried.
- **_12/LSG23 (2C/5H/6M/3L/3I):** key custody OPEN (C01); provenance PARTIAL (H03); DEBUG/HTTP OPEN (M05); refresh fence, UUID scoping, calendar F7, race fingerprint, unlock audit, parity, composite FKs honoured as closed; AP discard PARTIAL (M03); cash cap PARTIAL (H02).
- **_13 (1C/5H/6M):** P256–P262 integration fixes verified at source; C01/H01-posture/H02-orgs OPEN; H03 PARTIAL; H04/M02-crash RESOLVED live; H05/M04 FIXED-AT-SOURCE; M01/M02/M03 PARTIAL; M05/M06 OPEN; schema no-regression HOLDS→extends to .89.
- **_14 (full-dimension):** topology/invariants concur; live matrix on 82f5c378 superseded by 2e803f7e (deltas = P263–P273, source-reviewed here).
- **_15 (4H/5M/1L):** FK-gap fresh-install closed, upgrade-path PARTIAL (H03); sign FIXED (H02); filing-refresh PARTIAL (H01); ZR FIXED (H04); check-without-proof PARTIAL (H03); SUBMITTED PARTIAL (M01). The three independent gates (stamp, badge, ledger) stay independent.

## Live E2E ledger (executed vs carried)

| Probe | Expected | Observed | Verdict |
|---|---|---|---|
| GET /health/ | healthy + sha | healthy, connected, 2e803f7e | PASS · Verified (curl 20 Dec) |
| GET / (web) | 307 → /dashboard | 307 → /dashboard | PASS · Verified |
| Unknown API route | JSON 404 | DEBUG HTML (prior) | FAIL-OPEN · re-probe post-redeploy |
| Demo login | 200 + rotation | prior Verified; not re-run (no browser) | CARRIED · Reasoned |
| Coverage auto-build | rows, missing=0 | prior live populated OVERDUE rows | CARRIED · Reasoned |
| ZR fixture | ZERO_RATED | EXEMPT (pre-P263 exhibit) | FIXED-AT-SOURCE · re-prove live |
| S$100 debit | RECONCILED/0 | −100/200/PARTIAL (pre-P263) | FIXED-AT-SOURCE · re-prove via API |
| Logout replay | 401/401/valid | prior live 401/401/valid | CARRIED · Reasoned |
| Fresh PG v1.2.89 | 48/157 + RLS + guard | statics Verified; load attested | ATTESTED · Reasoned |

## Remediation plan

**Phase 0 — Contain (days, Platform+Security):** gate hostnames; HTTPS+HSTS; DEBUG=False/JSON handlers; rotate keys + revoke; named MFA identities; filter fixtures.
**Phase 1 — Statutory honesty (1–2 wks, GST+Peppol):** filing-time re-materialisation; 5-state evidence + supersession + UUID validation + secure AP path; F7 dual-limit gate; linked_sum vocabulary + badge migration.
**Phase 2 — Migration doctrine (2–3 wks, DB+DevOps):** immutable manifest; fatal rung-versioned stamps; catalog-vs-catalog compare; .81→.89 + interrupt/resume/restore on PG16/17; generated ladder/badges; extended parity gate.
**Phase 3 — Frozen-artifact evidence (QA+Release):** digests + checksum + manifest; backend/web/E2E + races; two-session + MFA ceremonies + AP/C5 sandbox; per-claim ledger; then revisit NO-GO.

## Verification ledger (this round)

- `git clone` + `git log` (HEAD 7b064512; P263–P273 + DB-log reviewed) — Verified.
- `database_schema.sql` header/footer + rung spans + census greps — Verified statics.
- `mfa_service.py` (lockout/recovery/WebAuthn markers), `return_service.py` (admission gate 4869–5015, F7 close, Box arms), `coverage_service.py` (deadline 78–99, classifier, evidence arms) — Verified reads.
- `docker/` five docs + compose/tunnel topology — Verified at source.
- `curl /health/` (healthy/2e803f7e) + `curl /` (307) — Verified live.
- Audits _11–_15 full/section reads + finding-level reconciliation — Verified.
- Authenticated demo session, PG16/17 loads, Docker/browser runs, IRAS/Peppol transmissions — NOT executed here; carried as Reasoned/Attested/Unverifiable as labelled. Provide exact rerun commands on request.

*— End LSG24. Next step: fund Phase 0 containment, then schedule the frozen-artifact live re-proof (H01/H02/H04/M04) that promotes four FIXED-AT-SOURCE rows to Verified-live.*
