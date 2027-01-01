# Prior-findings ledger — set B (reports 2027-01-01_1, 2026-12-31_2, 2026-12-31_1, 2026-12-30_3, 2026-12-29_1)

Repo HEAD `0cc26c03` (2027-01-02). Read-only verification at source; no test suite executed.
Disposition sources read in full: REMEDIATION_PLAN P330, P336–P345; AUDIT_INDEX.md; CHANGELOG top entries; session_685/686.
Status vocabulary: RESOLVED-VERIFIED · RESOLVED-PARTIAL · NOT-RESOLVED · REGISTERED/DEFERRED · NOT-REPRODUCED · NO DISPOSITION FOUND.
The z_sandbox dev/demo mirror posture (DEBUG, dev secrets, demo password, report-only CSP) is treated as intentional per owner instruction and is NOT counted as unresolved.

Paths are relative to the repo root; `apps/backend/` is abbreviated `B/`.

---

## Report 1 — docs/Independent_Code_Review_Audit_Report_2027-01-01_1.md (prior-audit reconciliation, set B)

This report is itself a reconciliation of four OTHER reports (12-30_2, 12-30_3, 12-30_4, 12-29_5). Its own new findings are the two §5 observations (labelled N-01/N-02 here). The reconciliation rows it carries are listed in §1b with the status I measured at HEAD.

### 1a. New findings

| Finding ID | Title (short) | Report severity | Repo disposition (source) | Your verification status | Evidence at HEAD | Note |
|---|---|---|---|---|---|---|
| N-01 (§5 obs. 1) | v1.2.109 `ALTER DEFAULT PRIVILEGES … REVOKE INSERT` carries no `FOR ROLE` | Low | REGISTERED — P340 §0 line 23 ("the `FOR ROLE`-less `ALTER DEFAULT PRIVILEGES` (`:14338`)"), re-carried P341 §2 row 6 | REGISTERED/DEFERRED — defect present; rationale (schema rung needs owner release decision) is reasonable | `B/database_schema.sql:14338` `ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT ON TABLES FROM ledgersg_app;` (no FOR ROLE) | Queued for v1.2.110; P342–P345 carry it only as "the v1.2.110 rung family" |
| N-02 (§5 obs. 2) | Restore replay tolerance regex accepts a pre-existing database of ANY name | Low | **NO DISPOSITION FOUND** — not in P340–P345, CHANGELOG, session_68x/69x or worklog (grep `already exists`/`tolerance`/`n_db`: 0 hits) | NOT-RESOLVED | `docs/z_sandbox_pg_complete_database_recovery.py:467` `n_db = len(re.findall(r'ERROR:\s+database ".*" already exists', out))`; `:470` `ok = n_other == 0` | Orphan. Low practical exposure (stale `*_restore` pair is dropped first) but the comment scopes the tolerance to the renamed pair and the code does not |

### 1b. Reconciliation rows the report carries (status at HEAD, and whether P342–P345 moved them)

| Row (source report) | Report's status | Disposition at HEAD | Moved by P342–P345? |
|---|---|---|---|
| 12-30_2 C-01, C-02, H-01 / 12-30_3 C-01, C-02, H-01 / 12-30_4 C-01, C-02, H-01 / 12-29_5 C-01(partial), C-02, H-01 | NOT RESOLVED / UNVERIFIABLE | By instruction (P340 "Dispositioned by instruction"; mirror posture) | No — out of scope by instruction |
| 12-29_5 C-01 envelope-key denylist half | PARTIALLY RESOLVED | FIXED P330 D4 — `B/config/settings/boot_gates.py:48-50` `_PUBLISHED_DEV_FERNET_KEYS` | n/a (pre-existing) |
| 12-30_2 H-02 / 12-30_4 H-02 (service profile boot gates) | RESOLVED | FIXED P336 D4 — `boot_gates.py` imported at `service.py:36`; `REQUIRE_FILING_MFA` default True `service.py:88` | n/a (pre-existing) |
| 12-30_2 H-03,H-04,H-05,H-06 / 12-30_3 H-03,H-04,GST-03,GST-04 / 12-30_4 H-03..H-06 / 12-29_5 H-03,H-05 | NOT RESOLVED (registered) | REGISTERED tax/accounting-owner (P340 §0 line 24; P341–P345 §2 row) | No — still absent: 0 `form_version`/`sctp` symbols; 0 cohort symbols; `coverage_service.py:507,782,856` `period_basis = Q(tax_point_date__gte=…)`; `return_service.py:3254` `"skip_reason": "posting_error"` |
| 12-30_2 H-07 / 12-30_4 H-07 (restore FK tolerance, cutover) | PARTIALLY RESOLVED | Cutover FIXED P336 D5 (quarantine rename, drop after health: script `:599-639`, `:800-817`); FK tolerance/`NOT VALID` remain (`runbook:87,96-97,171`; script `:468-470,687`) | No |
| 12-30_2 M-01 (= deposit) / 12-30_4 M-04 | NOT RESOLVED (registered) | REGISTERED accounting-owner (P336 §3 → P339 §3 carry) — `B/apps/banking/services/payment_service.py:814` `document.tax_point_date = payment.payment_date` | No |
| 12-30_2 M-02 / 12-30_4 M-01 (F7 request/amend strict gate) | RESOLVED | FIXED P336 B1 — `return_service.py:3776-3782` (`actor_id`, `actor_sid`), gate `:3839-3844`; view `B/apps/gst/views.py:865-870` | n/a |
| 12-30_2 M-03 / 12-30_4 M-12 / 12-30_3 MFA-R2 (re-auth lane) | RESOLVED | FIXED P336 A4 — `B/apps/core/services/auth_service.py:891` `_REAUTH_FAILURES_SID = "reauth:failures:sid:{sid}"`, `:895` `_reauth_lane_keys` | n/a |
| 12-30_2 M-04 / 12-30_3 GST-01, GST-02 (SQL twin) | NOT RESOLVED (registered v1.2.110) | REGISTERED — `B/database_schema.sql:2520` `v_filing_due := (p_period_end + INTERVAL '1 month')::DATE;`; `:2924` `AND tc.is_reverse_charge = TRUE` (no posting-type filter) | No |
| 12-30_2 M-05 / 12-30_4 M-06 (atomic lint assigned writes) | RESOLVED | FIXED P336 D2 + P338 C3 | n/a |
| 12-30_2 M-06 / 12-30_4 M-07 / 12-30_3 M-01 (drill baseline / missing applier) | NOT RESOLVED / RESOLVED | Missing applier FIXED P330 C (`scripts/populated_upgrade_parity.py:217-223` `raise SystemExit(2)`); baseline v1.2.102 REGISTERED (`THE_CHAIN` starts at `apply_p311_rung.py`) | No (baseline) |
| 12-30_2 M-07 / 12-30_3 M-03 / 12-30_4 M-08 / 12-29_5 M-03 (`main` protection) | UNVERIFIABLE | REGISTERED owner-side (P336 §3; P339 §0 "M-07/M-08 … branch protection owner-side") | No |
| 12-30_2 M-08 / 12-30_4 M-09 (`SCHEMA_BUILD_VERSION` + pre-P330 rebuild) | NOT RESOLVED (registered) | REGISTERED (P340 §0 line 25 "`SCHEMA_BUILD_VERSION` rebuild") — `B/apps/peppol/services/coverage_service.py:46` `SCHEMA_BUILD_VERSION = "1.2.97"` while schema is 1.2.109 | No — note the constant bump itself is a one-line change that has ridden the register for 5+ waves |
| 12-30_2 L-01 / 12-30_4 L-02 (recovery-code regeneration) | RESOLVED | FIXED P336 C6 + P337 C1 — `B/apps/core/views/auth.py` `mfa_regenerate_recovery_codes_view`; `mfa_service.py:953-1012` | n/a |
| 12-30_2 L-02 / 12-30_4 L-03 (rung checksum not a fingerprint) | DISPUTED | REGISTERED design limitation (P339 §0 line 38) | No |
| 12-30_2 L-03 / 12-30_4 L-04 (mobile safe-area) | NOT RESOLVED (registered) | REGISTERED (P336 §3 "the drawer's safe-area inset (an iOS run)"; P340 "L-03 (safe-area)") | No |
| 12-30_2 R-01…R-22 | RESOLVED (retained) | Retained closures; not re-walked in this pass (the report itself re-checked them at `b5116870`; no schema rung or auth change landed since — P341–P345 record "schema v1.2.109 HOLDS") | n/a |
| 12-30_3 C-03 / 12-29_5 C-03 (restore runbook) | RESOLVED | FIXED P330 F + P336 D5 — runbook `:79-80` asserted single-pass rewrite, `:57` `set -euo pipefail`, `:136-141` quarantine rename; `/backup` caveat documented `:204` | n/a |
| 12-30_3 H-02 (cross-site cookie minting) | RESOLVED | FIXED P335 B — `B/apps/core/views/_same_site.py:114` `is_cross_site`, `:134` `refuse_cross_site`; 4 call sites in `views/auth.py` | n/a |
| 12-30_3 M-02 / 12-29_5 M-02 (coverage unbounded) | PARTIALLY RESOLVED | Rows FIXED P330 B3 (`coverage_service.py:1664` `DEFAULT_ROW_LIMIT = 200`, `:1811`); totals loop `:1815` `for values in effective_rows.values(` still iterates the whole period — REGISTERED (12-30_4 M-10) | No |
| 12-30_3 M-04 / MFA-R4 (split-domain reload) | UNVERIFIABLE | Knob exists since P202: `B/config/settings/base.py:145` `SESSION_HINT_COOKIE_DOMAIN`, `_refresh_cookie.py:48`; 12-31_1 INFO-07 re-confirmed live | n/a |
| 12-30_3 L-01 / 12-29_5 L-01 (decimal exponent) | RESOLVED | FIXED P330 E1 — `apps/web/src/lib/decimal-gate.ts:61` `MAX_EXPANSION_DIGITS = 64` | n/a |
| 12-30_3 L-02 / 12-29_5 L-02 / 12-30_4 L-05 (CSP beacon) | NOT RESOLVED (registered) | REGISTERED (P340 "L-01 (CSP beacon)") | No |
| 12-30_3 L-03 / 12-29_1 L-03 (Pillow) | UNVERIFIABLE | REGISTERED (P330 §3, P336 §3 "pillow") | No |
| 12-30_3 L-04 / 12-29_5 L-03 (CASCADE inventory / ORM mirrors) | RESOLVED | ORM PROTECT mirrors landed P318/P324/P330; classification documented `B/database_schema.sql:10854` (13 cascade / 5 restrict). Not re-opened model-by-model in this pass | n/a |
| 12-30_3 L-05 / 12-29_5 L-04 (demo-tenant residue) | NOT RESOLVED (owner-side) | By instruction | No |
| 12-30_3 I-01 (v1.2.109 rung) | RESOLVED | Landed P336 C — header `1.2.109`, rung block `:14304+`, gate `tests/security/test_p336_schema_rung_p336.py` | n/a |
| 12-30_3 I-02 (coexisting prompts) | UNVERIFIABLE | — | n/a |
| 12-30_3 GST-05 / 12-29_5 H-02 (below-direct Box-7) | RESOLVED | FIXED P330 A — `B/apps/gst/services/apportionment_service.py:310` `if derived_raw < 0:` → `:344` `direction="reduction"` | n/a |
| 12-29_5 H-04 (RC false overdue) | RESOLVED (new rows) | FIXED P330 B1 — `coverage_service.py:206` `_is_reverse_charge_line`, `:292`, `:382` OUT_OF_SCOPE arm; historical rows not rebuilt (registered) | n/a |
| 12-30_4 L-01 (audit default INSERT) | RESOLVED | v1.2.109 `:14338` (see N-01 for the FOR ROLE caveat) | n/a |
| 12-30_4 L-06 (sub-S$5 closeout attestation) | NOT RESOLVED (registered) | REGISTERED (P336 §3) | No |
| 12-30_4 L-07 (minimatch) | RESOLVED | FIXED P339 C5 (npm update) | n/a |
| 12-30_4 M-02 (credential-less logout) | RESOLVED | FIXED P336 A3 + P337 B3 | n/a |
| 12-30_4 M-03 (error literals `details`) | RESOLVED | FIXED P336 D1 | n/a |
| 12-30_4 M-11 (compactor Redis auth) | RESOLVED | FIXED P336 D3/P339 B3 — `scripts/compact_demo_substrate.py:708` `redis_lib.Redis.from_url(` | n/a |

**Did P342–P345 address this report?** No. P340 (not P342–P345) is the only wave that dispositioned it: it fixed 12-31_2 C-02 and M-01 (set A rows), registered the v1.2.110 / tax-owner / design families, and filed the mirror rows "by instruction". P341–P345 record "No new independent audit report landed since P341 … the register holds at 99" and only carry the blanket register. Of the report's own two observations, N-01 is registered (P340/P341) and N-02 is never mentioned. AUDIT_INDEX.md row 113 lists the report with an EMPTY "Consumed by" cell.

---

## Report 2 — docs/Independent_Code_Review_Audit_Report_2026-12-31_2.md

| Finding ID | Title (short) | Report severity | Repo disposition (source) | Your verification status | Evidence at HEAD | Note |
|---|---|---|---|---|---|---|
| C-01 | Live API 500 under DEBUG leaks REDIS_URL / CELERY_* credentials | Critical | By instruction (P340 §0 "Dispositioned by instruction … DEBUG=True") | REGISTERED/DEFERRED (mirror half); the reporter-filter ask has NO DISPOSITION | `B/config/settings/development.py:25` `DEBUG = True`; no `DEFAULT_EXCEPTION_REPORTER_FILTER` anywhere under `B/config`, `B/common`, `B/apps/core` | The report's second ask (mask REDIS_URL/CELERY_* in the exception reporter) is a code-level hardening that no plan cites |
| C-02 | `health_check` 500s before its 503 handler (no `@non_atomic_requests`) | Critical | FIXED — P340 §0 V1 → A1; CHANGELOG 3.161.0 line 58 | RESOLVED-VERIFIED | `B/config/urls.py:93` `@transaction.non_atomic_requests` outside `@api_view`; `B/common/middleware/audit_context.py:18` `_CONTEXT_FREE_PREFIX = "/api/v1/health/"`; gate `B/tests/security/test_health_atomic_requests_p340.py` (2 rows) | |
| C-03 | Published JWT signing key + unclosed credential incident | Critical | By instruction (P340) | REGISTERED/DEFERRED | `docker/run_z_sandbox_tests.sh:93` fallback literal; `B/config/settings/base.py:418` `"SIGNING_KEY": SECRET_KEY` | Mirror posture; incident closure unverifiable |
| H-01 | Public mirror runs dev infra (next dev, admin, non-Secure cookies, rpId localhost) | High | By instruction (P340) | REGISTERED/DEFERRED | `docker/docker-compose-z-dev-sandbox.yml:88` `config.settings.development` | Mirror posture |
| H-02 | `service.py` omits production key denylist + proxy-trust gate | High | P340 files it "by instruction" as a mirror row — **mis-scoped** | **NOT-RESOLVED** | `B/config/settings/service.py:65` `if len(SECRET_KEY) < 50 or SECRET_KEY.startswith(_WEAK_KEY_PREFIXES):` — no `_KNOWN_DEFAULT_KEYS`, `.strip()`, `change-me`; no `TRUSTED_PROXIES` gate. Those exist only in `B/config/settings/production.py:96-135`. `B/tests/security/test_service_profile_boot_gates_p336.py:252-253` asserts `not hasattr(boot_gates, "_KNOWN_DEFAULT_KEYS")` | This is the profile `B/docker-compose.yml:66` boots — NOT the z_sandbox mirror. A contained-stack boot with the published 63-char key or XFF rate-limiting without TRUSTED_PROXIES passes `manage.py check` |
| H-03 | IRAS F5/F7/F8 current box layout + 2027 SCTP declaration absent | High | REGISTERED tax-owner (P336 §0/§3; P340 §0 line 24) | REGISTERED/DEFERRED — defect present; rationale reasonable (no retrievable IRAS primary source; blind renumbering refused) | 0 matches for `form_version|sctp` in `B/apps` and `B/database_schema.sql` | 2027-01-01 has now passed — periods from that date lack SCTP fields |
| H-04 | InvoiceNow lacks effective-dated mandate cohorts / exempt gating | High | REGISTERED tax-owner | REGISTERED/DEFERRED — present | 0 cohort symbols in `coverage_service.py` | |
| H-05 | InvoiceNow period membership reuses F5 tax-point clock | High | REGISTERED tax-owner | REGISTERED/DEFERRED — present | `B/apps/peppol/services/coverage_service.py:507-508, 782-783, 856-857` `period_basis = Q(tax_point_date__gte=gst_return.period_start, …` | |
| H-06 | Filed GST not reconciled to GL; apportionment errors swallowed; settlement posts no journal | High | REGISTERED accounting-owner (P336 §0; P340 "H-06") | REGISTERED/DEFERRED — present | `B/apps/gst/services/return_service.py:3254` `"skip_reason": "posting_error"`, `:3257`, `:3743` | |
| M-01 | `select_for_update()` outside `transaction.atomic()` in `regenerate_recovery_codes` / `confirm_enrollment` | Medium | FIXED — P340 V4 → A2; CHANGELOG 3.161.0 line 60 | RESOLVED-VERIFIED | `B/apps/core/services/mfa_service.py:234` `with transaction.atomic():` in `_confirmed_device`; `:780-782` `with transaction.atomic(): TotpDevice.objects.select_for_update()` in `confirm_enrollment`; gate `B/tests/security/test_mfa_lock_outside_atomic_p340.py` (3 rows) | |
| M-02 | `SCHEMA_BUILD_VERSION` stale; pre-P330 rows not rebuilt; totals scan unbounded | Medium | REGISTERED (P340 "SCHEMA_BUILD_VERSION rebuild"; P336 §3 M-09/M-10) | REGISTERED/DEFERRED — present | `B/apps/peppol/services/coverage_service.py:46` `SCHEMA_BUILD_VERSION = "1.2.97"` (schema is 1.2.109); `:1815` full-period `.values()` loop | The version-string bump is trivial and has ridden the register since P330 |
| M-03 | `gst.compute_f5_return` SQL twin drift (due date, RC filter) | Medium | REGISTERED v1.2.110 (P340 §0 line 23; P336 C3 carried) | REGISTERED/DEFERRED — present | `B/database_schema.sql:2520`, `:2924` | P336 §1 Wave C listed C3 as a v1.2.109 member; execution "Carried, not done: C3" |
| M-04 | Part-payment sales deposit moves whole-document tax point | Medium | REGISTERED accounting-owner (P336 §3 "part-payment tax-point model") | REGISTERED/DEFERRED — present | `B/apps/banking/services/payment_service.py:811-814` | Filed-period crossing is blocked by the P134 409 (`:844-845`) |
| M-05 | Residual `on_delete=CASCADE` on non-org child FKs | Medium | **ID never cited** in P340–P345 or CHANGELOG; substance covered by the v1.2.106 classification note | NO DISPOSITION FOUND (by ID) — code unchanged | `B/apps/core/models/invoice_line.py:27,38`; `journal_entry.py:42,45,67`; `journal_line.py:33`; `consent_record.py:47`; `reminder_delivery.py:54` all `on_delete=models.CASCADE`; classification at `B/database_schema.sql:10854` | The classification note covers the 13 org-FK cascade families, not these non-org FKs the report names |
| M-06 | `main` unprotected; commits unsigned | Medium | REGISTERED owner-side (P336 §3; P339 §0) — not cited by the 12-31_2 ID | REGISTERED/DEFERRED — unverifiable here | `git log --format=%G?` not re-run; AUDIT_INDEX convention says branch protection is owner-side | |
| M-07 | Populated-upgrade drill starts at v1.2.102 | Medium | REGISTERED (P340 "parity baseline v1.2.102") | REGISTERED/DEFERRED — present | `scripts/populated_upgrade_parity.py` `THE_CHAIN` = p311, p318, p324, p325, p331, p332, p336 | |
| L-01 | Web CSP omits `static.cloudflareinsights.com` | Low | REGISTERED (P340 "L-01 (CSP beacon)") | REGISTERED/DEFERRED — not re-opened this pass | — | Mirror-side noise |
| L-02 | Schema residuals: default-privileges grant-then-revoke; `<@` NULL-init; credential claim fallback order | Low | REGISTERED v1.2.110 (P340 §0 line 23 "the three L-02 residuals (:5271, :3751-3755, :7736-7738)") | REGISTERED/DEFERRED — present | `B/database_schema.sql:5271` grant vs `:14338` revoke; `:3751-3754` `<@` arm; `core.claim_webauthn_credential` (`:14466+`) fallback `SELECT user_id … WHERE credential_id = p_credential_id;` has no `ORDER BY` | |
| L-03 | Step-up is user-wide not org-scoped; `RECOVERY_CODE_USED` overloaded for regeneration | Low | Substance REGISTERED (P336 §3 "per-org step-up window (schema)"; P337 C4 / P338 `RECOVERY_CODES_REGENERATED` v1.2.110) — 12-31_2 ID not cited; P340's "L-03 (safe-area)" is a different report's row | REGISTERED/DEFERRED | — | |
| L-04 | Fail-open audit leg on MFA_STEP_UP / MFA_DEVICE_LOCKED / recovery consume | Low | Substance REGISTERED (P336 §3 "audit fail-open doctrine … P184", carried verbatim P337→P339 §3) — 12-31_2 ID not cited | REGISTERED/DEFERRED — rationale reasonable (availability trade; `emit_failed` observable on health) | `B/apps/core/services/mfa_service.py:1022` is the only `critical=True` among the named emits | |
| L-05 | `_cors_allows()` compares `url.netloc` without `.lower()` | Low | **NO DISPOSITION FOUND** — 0 hits for `cors_allows`/`lower()` in P340–P345, CHANGELOG, worklog, sessions | **NOT-RESOLVED** | `B/apps/core/views/_same_site.py:93` `allowed.scheme == url.scheme and allowed.netloc == url.netloc` (contrast `_is_own_host` `:105` `netloc.lower()`) | Orphan; one-line fix. A CORS allow-list entry with a different host-case than the Origin is not matched, so the Origin arm refuses a legitimate same-site request (fail-closed direction) |
| L-06 | Pillow advisory watch; demo-account residue | Low | Substance REGISTERED (P330 §3 / P336 §3 "pillow"; demo residue owner-side) — ID not cited | REGISTERED/DEFERRED | — | |
| I-01 / I-02 / I-03 | Statutory boundary; suites project-reported; live E2E blocked by DB outage | Info | none (informational) | n/a | — | Excluded from counts |

---

## Report 3 — docs/Independent_Code_Review_Audit_Report_2026-12-31_1.md

| Finding ID | Title (short) | Report severity | Repo disposition (source) | Your verification status | Evidence at HEAD | Note |
|---|---|---|---|---|---|---|
| DEP-01 | Public API runs `DEBUG=True` | Critical | NOT remediation items (P339 §0 "DEP-01/02/05/06/07/08 (12-31_1)"; P340 "DEP-01…06") | REGISTERED/DEFERRED (by instruction) | `B/config/settings/development.py:25` | Mirror posture |
| DEP-02 | Public web served by `next dev` | Critical | NOT remediation items (P339 §0) | REGISTERED/DEFERRED (by instruction) | `docker/docker-compose-z-dev-sandbox.yml:318` `next dev` (per report; compose unchanged by instruction) | Mirror posture |
| DEP-03 | JWT signing key published in repo | Critical | Owner-side (P336 §3; P339 §0) | REGISTERED/DEFERRED (by instruction) | `docker/run_z_sandbox_tests.sh:93`; `B/config/settings/base.py:418` | Mirror posture |
| MFA-01 | Passkey lane bypasses TOTP; passkey registration needs no step-up | High | FIXED P336 A1 (§0 row 1; §2 "A1 — CLOSED RED 7/9 → GREEN 14/14") | RESOLVED-VERIFIED | `B/apps/core/services/webauthn_service.py:425-434` `_refuse_totp_precedence` (called `:751` begin_login, `:1123` finish_assertion login arm); `:437-446` `_require_factor_add_step_up` (called `:471` begin_registration, `:523` finish_registration) | |
| MFA-02 | Org MFA policy PUT has no step-up | High | FIXED P336 A2 | RESOLVED-VERIFIED | `B/apps/core/views/organisations.py:872-874` `mfa_service.require_step_up(actor.pk, scope="org_policy", sid=…)`; `org_policy` in `STEP_UP_SCOPES` (`mfa_service.py:1376+`) | |
| GST-01 | Payment before invoice pulls tax point into a filed period (warn-only) | High | "B2 — corrected disposition, no change" (P336 §2); F7-owed indicator REGISTERED (product) | RESOLVED-PARTIAL | 409 exists: `B/apps/banking/services/payment_service.py:844-845` `if not acknowledge_filed_period: raise TaxPointFiledPeriodAckRequired(`; no displaced-supply count / F7-owed indicator in `return_service.py` (grep `f7_owed|displaced`: 0) | The report's primary ask (refuse into FILED) was already met by P134; its second ask (per-period visibility of displaced supplies) is registered, not built |
| DEP-04 | `service.py` skips production boot gates; filing MFA defaults off | High | FIXED P336 D4 (continuation table "D4 service-profile boot gates — DONE") | RESOLVED-VERIFIED (for this report's ask) | `B/config/settings/service.py:36` `from .boot_gates import *`; `:88` `REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=True)`; `boot_gates.py` registers E095–E101 + W097/W099 | The denylist / proxy-trust remainder is 12-31_2 H-02 (NOT-RESOLVED) |
| REG-01 | `request_f7` has no step-up path; `amend_return` no strict gate | High | FIXED P336 B1 | RESOLVED-VERIFIED | `B/apps/gst/services/return_service.py:3776-3782` signature `(*, actor_id, actor_sid)`; gate `:3839-3844` (`require_step_up(scope="filing")` + `REQUIRE_FILING_MFA` refusal); `amend_return` strict half `:3580-3581`; view `B/apps/gst/views.py:865-870` threads both | Gate is skipped when `actor_id is None` — same shim class P342 registered Low for the membership seams |
| REG-02 | InvoiceNow uses F5 tax-point clock; no cohort model | High | REGISTERED tax-owner (P336 §0/§3) | REGISTERED/DEFERRED — present | `coverage_service.py:507-508` | |
| OPS-01 | Restore runbook tolerates FK/role errors; non-atomic cutover | High | P336 D5 "the replay fails on any unexpected error, the cutover quarantines before it drops" | RESOLVED-PARTIAL | Cutover FIXED: `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:136-141` rename-to-quarantine before the restores take the live names; drop only after health (`docs/z_sandbox_pg_complete_database_recovery.py:800-817`). Remaining: runbook `:87` `… 2>&1 || true`; `:96` `FK=$(grep -c 'violates foreign key constraint' …)`; `:97` `test "$((OTHER - ROLE - FK))" = "0"`; `:171` re-attach `NOT VALID`; no `VALIDATE CONSTRAINT` anywhere | The P336 claim is narrower than the report's ask: FK errors are classed as expected (pytest residue) and never validated |
| GST-02 | FILED→AMENDED trigger arm lacks `<@` containment | Medium | FIXED v1.2.109 rung (P336 C4) | RESOLVED-VERIFIED | `B/database_schema.sql:3751-3754` `OLD.filing_declaration <@ NEW.filing_declaration` in the FILED→AMENDED arm (AMENDED→AMENDED `:3789-3792`); gate `test_p336_schema_rung_p336.py` | |
| GST-03 | `snapshot_sha256` hashes only boxes+snapshot; overrides/filer outside hash | Medium | REGISTERED tax-owner (P339 §0 "GST-03 / GST-09 / GST-10 … REGISTERED — tax-owner rulings") | REGISTERED/DEFERRED | `B/apps/gst/services/return_service.py:3093` `"snapshot_sha256": hashlib.sha256(` over the snapshot | |
| GST-04 | God-class `return_service.py`; 1,403-line `file_return` | Medium | REGISTERED (P339 §0 "GST-04 / GST-05 … REGISTERED"; `override_divergence` not dead) | REGISTERED/DEFERRED — unchanged | `return_service.py` 6,315 lines; `file_return` `:2092` → next def `:3495` | |
| GST-05 | Compute population hand-copied ×8 | Medium | REGISTERED (P339 §0; rides v1.2.110 twin parity) | REGISTERED/DEFERRED | — | |
| MFA-03 | MFA ops commands read no rows under `ledgersg_app` RLS | Medium | FIXED P339 C2 | RESOLVED-VERIFIED | `B/apps/core/management/commands/mfa_reseal_devices.py:47,125,184` `with user_context(owner_id)`; `mfa_unlock_totp_device.py:51` import | |
| MFA-04 | Re-registering a removed passkey creates a duplicate row → 500 | Medium | FIXED P336 A5 | RESOLVED-VERIFIED | `webauthn_service.py:587-598` revive: `.filter(user=user, credential_id=credential_id, revoked_at__isnull=False).order_by("-revoked_at").first()` → `revived.revoked_at = None` | |
| MFA-05 | No notification when a factor is added | Medium | FIXED P336 A6 (rides v1.2.109 outbox CHECK) | RESOLVED-VERIFIED | `B/apps/core/services/security_notification_service.py:176` `notify_mfa_enabled`, `:193` `notify_passkey_added`; schema `:14336` `'MFA_ENABLED', 'MFA_PASSKEY_ADDED'` | |
| AUD-01 | Fail-open audit legs; passkey LOGIN row lacks IP/UA/path | Medium | Passkey context FIXED P336 A9; fail-open doctrine REGISTERED (P336 §3) | RESOLVED-PARTIAL | `webauthn_service.py:880` `request_context`, `:1160` `_emit_audit(user, "LOGIN", context=request_context)`, `:1293` view passes it; fail-open legs remain by P184 doctrine | |
| PRI-01 | ≥24 error literals omit `details`; P335 AST pin blind | Medium | FIXED P336 D1 (continuation "D1 typed envelope everywhere — DONE") | RESOLVED-VERIFIED | Independent AST scan (`python3 -I`, 918 files under `B/`): 0 production two-key `{"error":{"code","message"}}` dicts; the one hit is a stub fixture in `tests/security/test_substrate_bootstrap_idempotent_p341.py:62`. Pin `test_p334_followthrough_p335.py:162` `"details" not in inner_keys`; `:185` `_PENDING_MODULES = set()` | |
| DEP-05 | Public health exposes full detail; no `build_sha` | Medium | NOT remediation items (P339 §0) | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| DEP-06 | Refresh cookie lacks `Secure` | Medium | NOT remediation items (P339 §0) | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| MFA-06 | Unauthenticated passwordless begin supersedes live challenge | Low | REGISTERED (P339 §0 "MFA-06 … REGISTERED — the P185 one-live-challenge invariant") | REGISTERED/DEFERRED — rationale reasonable (rate-limited; no credential exposure) | `webauthn_service.py:403` `webauthn_challenge_required`, `:832` `_mint_challenge(user, kind="passwordless")` | |
| MFA-07 | `can_file_gst` not in the privileged set | Low | NOT REPRODUCED — "Closed as a non-finding" (P336 §0 A7) | NOT-REPRODUCED (confirmed) | `B/apps/core/models/role.py:127` `"can_file_gst",` inside `PRIVILEGED_FLAGS` (`:122`) | Report's line range was stale |
| MFA-08 | Operator-unlock audit names target as actor; `assert` guards SQL | Low | FIXED P336 A8 | RESOLVED-VERIFIED | `mfa_unlock_totp_device.py:101` `--as-user`, `:113` `options.get("as_user")`; `B/apps/core/services/filing_break_glass_service.py:104` `raise TypeError(` | |
| MFA-09 | Duplicated helpers; `FORECAST_KEY` twice; stale docstrings | Low | FIXED P339 C3 (dup constant removed; scope-equality recorded by design) | RESOLVED-VERIFIED (dup) / remainder by design | `B/apps/core/services/org_policy_service.py:60` is the only `^FORECAST_KEY` definition | |
| GST-06 | `declare_incidental_exempt` reads then saves with no lock | Low | FIXED P336 B3 | RESOLVED-VERIFIED | `return_service.py` `declare_incidental_exempt` → `with transaction.atomic(): return GSTReturnService._declare_incidental_exempt_locked(` | |
| GST-07 | `pay_return` suppresses `IntegrityError` with no savepoint | Low | FIXED P336 B3 (+ P338 B3 handler-outside-atomic) | RESOLVED-VERIFIED | `return_service.py` pay seam (`pay-seam:{return_id}` `:5263`): `try: with transaction.atomic(): … except IntegrityError` | |
| GST-08 | `computed_boxes_snapshot` mutable before FILED | Low | FIXED v1.2.109 (e) | RESOLVED-VERIFIED | `B/database_schema.sql:14497` `CREATE OR REPLACE FUNCTION gst.prevent_snapshot_rewrite()`, `:14517-14520` `trg_return_snapshot_immutable`; gate `test_p336_schema_rung_p336.py:75` | |
| GST-09 | Overrides lack cross-field sanity | Low | REGISTERED tax-owner (P339 §0) | REGISTERED/DEFERRED | — | |
| GST-10 | GST rate not re-resolved on tax-point move across 8%→9% | Low | REGISTERED tax-owner (P339 §0: "a boundary no future document can cross") | REGISTERED/DEFERRED — rationale reasonable | — | |
| GST-11 | Doc drift: period_lock "NEVER", "Django ComplianceEngine", dead import | Low | FIXED P339 C1 (comment-only) | RESOLVED-VERIFIED | `B/apps/gst/services/period_lock.py:35` "the application layer NEVER set the GUC — untrue since P314"; `apps/web/src/lib/gst-engine.ts:5` "LEDGERSG GST CALCULATION ENGINE" | |
| OPS-02 | Compactor Redis sweep opens Redis without the URL password | Low | FIXED P336 D3 (+ P339 B3 TLS → `Redis.from_url`) | RESOLVED-VERIFIED | `scripts/compact_demo_substrate.py:708` `client = redis_lib.Redis.from_url(` | |
| DEP-07 | No HSTS on API; API CSP report-only | Low | NOT remediation items (P339 §0) | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| DEP-08 | Demo user Owner of 42 orgs, 37 sessions; no GST periods | Low | NOT remediation items (P339 §0) | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| DOC-01 | Two demo passwords documented; host-only docstrings; commit message | Low | NOT REPRODUCED — "Corrected disposition — no change" (P339 §0) | NOT-REPRODUCED (confirmed) | `docker/env_settings_explained.md:167` `demo1234pass`, `:172-173` standing-volume password documented side by side; `B/apps/core/views/_refresh_cookie.py:38-44` docstring describes host-only default + Domain knob | |
| INFO-01…INFO-07 | Not-modelled GST items; break-glass detective; RLS-less globals; skill runner; chain maintainability; schema census; stale 12-30_3 rows | Info | INFO-02 registered (P336 §3 "break-glass detective-only posture"); rest informational | n/a | — | Excluded from counts |

---

## Report 4 — docs/Independent_Code_Review_Audit_Report_2026-12-30_3.md

| Finding ID | Title (short) | Report severity | Repo disposition (source) | Your verification status | Evidence at HEAD | Note |
|---|---|---|---|---|---|---|
| C-01 | Production JWTs signed by a repo-published key | Critical | Owner-side (P330 §3; P340 by instruction) | REGISTERED/DEFERRED (by instruction) | `docker/run_z_sandbox_tests.sh:93`; `B/config/settings/base.py:418` | Production denylist exists (`production.py:96-135`); service-profile gap = 12-31_2 H-02 |
| C-02 | Historical credential exposure lacks closure evidence | Critical | Owner-side (P336 §3) | REGISTERED/DEFERRED — unverifiable | — | |
| C-03 | Restore runbook could mutate/drop live databases | Critical | FIXED P330 Wave F; P336 D5 (quarantine) | RESOLVED-VERIFIED | `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:57` `set -euo pipefail`; `:79-80` `test "$(... grep -c '^CREATE DATABASE .*_restore' ...)" = "2"` / `restore_restore` `= "0"`; `:136-141` quarantine rename; `/backup` durability caveat `:204` | Report's own status was "Closed — verify by execution"; a live rehearsal remains owner-side |
| H-01 | Public dev mirror residue | High | Owner-side (P330 §3; P340) | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| H-02 | Cross-site cookie-minting gaps | High | FIXED P335 Wave B (Origin arm) | RESOLVED-VERIFIED | `B/apps/core/views/_same_site.py:114` `is_cross_site`, `:134` `refuse_cross_site`; `grep -c refuse_cross_site(request) views/auth.py` = 4 | |
| H-03 | InvoiceNow period clock | High | REGISTERED tax-owner (P330 §3; P336 §0) | REGISTERED/DEFERRED — present | `coverage_service.py:507-508` | |
| H-04 | InvoiceNow cohorts / exclusions | High | REGISTERED tax-owner | REGISTERED/DEFERRED — present (RC exclusion itself FIXED P330 B1) | 0 cohort symbols | |
| M-01 | Populated-upgrade drill bounds / missing-applier skip | Medium | FIXED P330 Wave C | RESOLVED-VERIFIED | `scripts/populated_upgrade_parity.py:217-223` `if not applier.is_file(): … raise SystemExit(2)` | Baseline v1.2.102 remainder is registered (12-31_2 M-07) |
| M-02 | Coverage default read unbounded | Medium | Rows FIXED P330 B3; totals REGISTERED (P336 §0 M-10) | RESOLVED-PARTIAL | `coverage_service.py:1664` `DEFAULT_ROW_LIMIT = 200`; `:1811-1812` window; `:1815-1823` totals loop `for values in effective_rows.values(…)` over the whole period | |
| M-03 | `main` unprotected | Medium | Owner-side (P330 §3; P336 §3) | REGISTERED/DEFERRED — unverifiable | — | |
| M-04 | Split-domain `session_hint` reload bounce | Medium | Knob exists since P202; 12-31_1 INFO-07 re-confirmed live | RESOLVED-VERIFIED (source); live mirror export unverifiable | `B/config/settings/base.py:145` `SESSION_HINT_COOKIE_DOMAIN = config("SESSION_HINT_COOKIE_DOMAIN", default="")`; `_refresh_cookie.py:48` | |
| L-01 | Decimal-gate extreme exponent crash | Low | FIXED P330 E1 | RESOLVED-VERIFIED | `apps/web/src/lib/decimal-gate.ts:61` `const MAX_EXPANSION_DIGITS = 64;`, applied `:81` | |
| L-02 | CSP beacon noise | Low | REGISTERED (P330 §3; P340) | REGISTERED/DEFERRED | — | Mirror-side noise |
| L-03 | Pillow advisory | Low | REGISTERED (P330 §3 "pillow (13.0.0 stays latest)") | REGISTERED/DEFERRED — unverifiable here (no pip-audit run) | — | |
| L-04 | CASCADE/retention inventory | Low | FIXED P330 E2 (ORM mirrors); classification documented | RESOLVED-VERIFIED (schema note; models not re-opened this pass) | `B/database_schema.sql:10854` v1.2.106 classification (5 RESTRICT statutory + 13 cascade-intended) | Standalone inventory table not produced |
| L-05 | Demo-tenant residue | Low | Owner-side | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| I-01 | v1.2.109 rung queued | Info | FIXED P336 C | RESOLVED-VERIFIED | `B/database_schema.sql:6` `Version: 1.2.109`; rung `:14304+`; applier `scripts/apply_p336_rung.py` in `THE_CHAIN` | |
| I-02 | Coexisting filing prompts | Info | none (UX observation) | n/a | — | Unverifiable without a browser |
| GST-01 | F5 due-date SQL twin drift | — | REGISTERED v1.2.110 (P336 C3 carried; P340) | REGISTERED/DEFERRED — present | `B/database_schema.sql:2520` | |
| GST-02 | RC block lacks posting-type filter | — | REGISTERED v1.2.110 | REGISTERED/DEFERRED — present | `B/database_schema.sql:2924` | |
| GST-03 | InvoiceNow period membership reuses F5 clock | — | REGISTERED tax-owner | REGISTERED/DEFERRED — present | `coverage_service.py:507` | |
| GST-04 | No effective-dated mandate cohorts | — | REGISTERED tax-owner | REGISTERED/DEFERRED — present | — | |
| GST-05 | Below-direct Box-7/F7 false GL position | — | FIXED P330 Wave A | RESOLVED-VERIFIED | `B/apps/gst/services/apportionment_service.py:310` `if derived_raw < 0:` → `:344` `direction="reduction"` | |
| MFA-R1 | JWT key bound to published dev secret | — | By instruction (= C-01) | REGISTERED/DEFERRED (by instruction) | — | |
| MFA-R2 | Re-auth lane pk-keyed | — | FIXED P336 A4 | RESOLVED-VERIFIED | `B/apps/core/services/auth_service.py:891` `_REAUTH_FAILURES_SID`, `:895` `_reauth_lane_keys` | |
| MFA-R3 | `amend_return` / `request_f7` lack the strict block | — | FIXED P336 B1 | RESOLVED-VERIFIED | `return_service.py:3580-3581`, `:3843-3844` | |
| MFA-R4 | Split-domain reload bounce | — | = M-04 | RESOLVED-VERIFIED (source) | as M-04 | |

---

## Report 5 — docs/Independent_Code_Review_Audit_Report_2026-12-29_1.md

| Finding ID | Title (short) | Report severity | Repo disposition (source) | Your verification status | Evidence at HEAD | Note |
|---|---|---|---|---|---|---|
| C-01 | Public tokens verify against the published runner key; split binding; incomplete denylists | Critical | Signing root owner-side (P330 §3); envelope denylist FIXED P330 D4 | RESOLVED-PARTIAL (by instruction for the signing root) | Denylist: `B/config/settings/boot_gates.py:48-50` `_PUBLISHED_DEV_FERNET_KEYS`. Unchanged: `docker/run_z_sandbox_tests.sh:93` fallback literal; `B/config/settings/base.py:418` `"SIGNING_KEY": SECRET_KEY` | Mirror posture; the recovery-pepper sub-claim is moot (no published pepper) |
| C-02 | Historical registry/session credential exposure lacks closure | Critical | Owner-side (P330 §3) | REGISTERED/DEFERRED — unverifiable | — | |
| C-03 | Restore runbook can mutate/drop live databases | Critical | FIXED P330 Wave F | RESOLVED-VERIFIED | runbook `:57`, `:79-80`, `:136-141` (as 12-30_3 C-03) | |
| H-01 | Public dev infrastructure defeats MFA/deployment boundary | High | Owner-side (P330 §3) | REGISTERED/DEFERRED (by instruction) | — | Mirror posture |
| H-02 | Below-direct Box-7 override files a false GL position | High | FIXED P330 Wave A | RESOLVED-VERIFIED | `B/apps/gst/services/apportionment_service.py:310-344` controlled reduction | |
| H-03 | InvoiceNow period membership / mandate not statutory | High | REGISTERED tax-owner (P330 §3 "H-03 proper") | REGISTERED/DEFERRED — present | `coverage_service.py:507-508` | |
| H-04 | Live reverse-charge row falsely overdue | High | FIXED P330 B1 | RESOLVED-VERIFIED (new rows) | `coverage_service.py:206` `_is_reverse_charge_line`, `:292` `if _is_reverse_charge_line(line):`, `:382` OUT_OF_SCOPE arm | Historical rows not rebuilt (registered) |
| M-01 | Migration parity bounded; silently skips a missing applier | Medium | Missing-applier FIXED P330 C; baseline/probe breadth REGISTERED | RESOLVED-PARTIAL | `scripts/populated_upgrade_parity.py:217-223` fail-closed; `THE_CHAIN` still begins at `apply_p311_rung.py` (v1.2.102 baseline) | |
| M-02 | Default coverage read unbounded | Medium | Rows FIXED P330 B3; totals REGISTERED | RESOLVED-PARTIAL | `coverage_service.py:1664`, `:1811`; totals `:1815` | |
| M-03 | `main` unprotected | Medium | Owner-side (P330 §3) | REGISTERED/DEFERRED — unverifiable | — | |
| L-01 | Extreme negative decimal exponent throws RangeError | Low | FIXED P330 E1 | RESOLVED-VERIFIED | `apps/web/src/lib/decimal-gate.ts:61`, `:81` | |
| L-02 | Cloudflare beacon CSP-blocked | Low | REGISTERED (P330 §3) | REGISTERED/DEFERRED | — | |
| L-03 | Pillow advisory | Low | REGISTERED (P330 §3) | REGISTERED/DEFERRED | — | |
| I-01…I-05 | Assurance notes (suites not rerun; statutory boundary; MFA ceremony; BCRS live; IRAS box-map transition) | Info | I-05's substance became H-03 (registered tax-owner, P330 §3) | n/a | — | Excluded from counts |

---

## (a) Counts summary per report

| Report | Total counted | Resolved-verified | Resolved-partial | Not-resolved | Registered/deferred | Not-reproduced | No disposition found | Info rows excluded |
|---|---|---|---|---|---|---|---|---|
| 2027-01-01_1 (own new findings) | 2 | 0 | 0 | 0 | 1 | 0 | 1 | — |
| 2026-12-31_2 | 22 | 2 | 0 | 1 | 17 | 0 | 2 | 3 |
| 2026-12-31_1 | 35 | 16 | 3 | 0 | 14 | 2 | 0 | 7 |
| 2026-12-30_3 | 27 | 11 | 1 | 0 | 15 | 0 | 0 | 0 (I-01/I-02 counted) |
| 2026-12-29_1 | 13 | 4 | 3 | 0 | 6 | 0 | 0 | 5 |

Notes: 12-31_2 "no disposition" = M-05 (ID never cited) and L-05 (never cited, defect present). 2027-01-01_1 N-02 is both "no disposition" and present at HEAD. 12-31_1 RESOLVED-PARTIAL rows: GST-01, OPS-01, AUD-01. The reconciliation rows the 2027-01-01_1 report carries for the OTHER three reports (12-30_2/_4, 12-29_5) are outside this set and are not counted.

## (b) NOT-RESOLVED and RESOLVED-PARTIAL rows

- **12-31_2 H-02 — NOT-RESOLVED.** `config/settings/service.py:65` still runs only the length/prefix `SECRET_KEY` check and has no `TRUSTED_PROXIES` gate; the `_KNOWN_DEFAULT_KEYS` denylist, `.strip()` and `change-me` checks live only in `production.py:96-135`, so the profile `apps/backend/docker-compose.yml:66` boots can start on the published 63-char key — and P340 mis-filed the row as a mirror posture item "by instruction".
- **12-31_2 L-05 — NOT-RESOLVED (and orphaned).** `_same_site.py:93` still compares `allowed.netloc == url.netloc` without `.lower()`.
- **2027-01-01_1 N-02 — NOT-RESOLVED (and orphaned).** `z_sandbox_pg_complete_database_recovery.py:467` still tolerates `database ".*" already exists` for any database name.
- **12-31_1 GST-01 — RESOLVED-PARTIAL.** The typed 409 against a FILED-period crossing is present (`payment_service.py:844-845`); the report's second ask — a per-period displaced-supply count / F7-owed indicator — is registered, not built.
- **12-31_1 OPS-01 — RESOLVED-PARTIAL.** The cutover is now quarantine-then-rename (`runbook:136-141`); the replay still uses `|| true` (`:87`), tolerates FK validation failures (`:96-97`), re-attaches constraints `NOT VALID` (`:171`) and never runs `VALIDATE CONSTRAINT`.
- **12-31_1 AUD-01 — RESOLVED-PARTIAL.** Passkey LOGIN rows now carry IP/UA/path (`webauthn_service.py:880,1160`); the fail-open emit legs on `MFA_STEP_UP` / `MFA_DEVICE_LOCKED` / `RECOVERY_CODE_USED` remain by the P184 doctrine.
- **12-30_3 M-02 / 12-29_1 M-02 — RESOLVED-PARTIAL.** Rows are windowed at 200 (`coverage_service.py:1664,1811`); totals still iterate every effective row in Python (`:1815`).
- **12-29_1 M-01 — RESOLVED-PARTIAL.** A missing applier is fail-closed (`populated_upgrade_parity.py:217-223`); the drill baseline is still v1.2.102.
- **12-29_1 C-01 — RESOLVED-PARTIAL (by instruction).** The published envelope keys are denylisted (`boot_gates.py:48-50`); the signing root / runner fallback is the intentional mirror posture.

## (c) Orphaned findings (raised by a report, never mentioned by the repo outside the report itself)

1. **2027-01-01_1 N-02** — restore replay `already exists` regex (`z_sandbox_pg_complete_database_recovery.py:467`). No plan, changelog, session log or worklog mentions it. Defect present.
2. **2026-12-31_2 L-05** — `_cors_allows()` netloc case (`_same_site.py:93`). No mention anywhere. Defect present.
3. **2026-12-31_2 M-05** — residual CASCADE on non-org child FKs. The ID is never cited; the v1.2.106 classification note (`database_schema.sql:10854`) covers the org-FK families, not the `account`/`tax_code`/`fiscal_*`/`posted_by`/`contact`/`return_obj` FKs the report names. Code unchanged.
4. **2026-12-31_2 C-01 (second ask)** — the `DEFAULT_EXCEPTION_REPORTER_FILTER` masking of `REDIS_URL`/`CELERY_*`. Only the DEBUG/mirror half was dispositioned "by instruction"; the reporter-filter half is uncited and absent (`grep DEFAULT_EXCEPTION_REPORTER_FILTER` under `config/`, `common/`, `apps/core`: 0).
5. **Weak dispositions (substance registered, ID never cited in P340–P345):** 12-31_2 L-03, L-04, L-06, M-06; 12-31_2 I-01…I-03 (informational, acceptable).
6. **Index gap:** `docs/AUDIT_INDEX.md` rows 109, 111, 112, 113 (12-30_3, 12-31_1, 12-31_2, 2027-01-01_1) have an EMPTY "Consumed by" cell even though P336 and P340 dispositioned them — the register's own convention says an empty cell means "predates the plan-map records or arrived outside a batch".

## (d) Regression risk — schema rungs v1.2.100–v1.2.109 vs gates

| Rung | Applier in `THE_CHAIN` | Gate(s) under `B/tests/security/` | Status |
|---|---|---|---|
| v1.2.100–v1.2.102 | none (baseline; full v1.2.89 replay REGISTERED) | seeds present in `schema_rung_history` | Registered, not a regression |
| v1.2.103 | `apply_p311_rung.py` | `test_populated_drill_chain_p325.py`, `test_p313_audit_register_p314.py` | Present |
| v1.2.104 | `apply_p318_rung.py` | `test_populated_drill_chain_p325.py` | Present |
| v1.2.105 | `apply_p324_rung.py` | `test_drill_fails_closed_p330.py`, `test_populated_drill_chain_p325.py` | Present |
| v1.2.106 | `apply_p325_rung.py` | `test_docker_statutory_restrict_p326.py`, `test_populated_drill_chain_p325.py` | Present |
| v1.2.107 | `apply_p331_rung.py` | `test_recovery_code_audit_p331.py`, `test_populated_drill_chain_p325.py` | Present |
| v1.2.108 | `apply_p332_rung.py` | `test_posture_rung_p332.py`, `test_docker_posture_p332.py` | Present |
| v1.2.109 | `apply_p336_rung.py` | `test_p336_schema_rung_p336.py` (12 rows incl. `test_the_audit_default_privileges_grant_select_only`, `test_the_snapshot_is_immutable_outside_the_compute`) | Present |

Every rung above the baseline has an applier in `THE_CHAIN` and at least one gate; the never-trail pin is `test_populated_drill_chain_p325.py` and the fail-closed missing-applier pin is `test_drill_fails_closed_p330.py`. The `compute_f5_return` twin (P336 C3) was listed as a v1.2.109 member in the plan but deliberately NOT landed ("Carried, not done") — it is registered for v1.2.110, not a regression. P341–P345 made no schema-file edit ("v1.2.109 HOLDS").
