# Prior-audit reconciliation — set B (reports 2026-12-30_2, _3, _4 and 2026-12-29_5)

Repo: `/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/ledgersg` · HEAD `b5116870` (2027-01-01) · last code wave P339 (`f358b3d0`) · schema v1.2.109.
Method: read-only source inspection at HEAD. CHANGELOG / `docs/REMEDIATION_PLAN_2026-12-31_P336..P339.md` / AUDIT_INDEX were used only as pointers; every status below is backed by the current file content quoted. No test suite was executed (no database in this sandbox). The GitHub API was rate-limited (unauthenticated), so branch protection could not be re-queried.

Status vocabulary: RESOLVED · PARTIALLY RESOLVED · NOT RESOLVED · DISPUTED · UNVERIFIABLE.

Context that governs many rows: the project's P336–P339 plans carry an explicit scope doctrine — "z_sandbox dev/demo mirror warnings ignored BY DESIGN … the published-key, DEBUG, dev-server, health-detail, cookie-`Secure`, demo-credential and demo-litter rows are therefore NOT remediation items" (P336 header). Those rows are therefore unchanged at source and are marked NOT RESOLVED below, with the by-instruction classification noted rather than treated as a fix.

---

## 1. Report `Independent_Code_Review_Audit_Report_2026-12-30_2.md`

### 1.1 Summary table

| ID | Sev | Claim (one line) | Status | Confidence |
|---|---|---|---|---|
| C-01 | Critical | Public mirror signs JWTs with the repo-published runner key | NOT RESOLVED (owner-side by instruction) | High |
| C-02 | Critical | Historical registry/session credential incident lacks closure evidence | UNVERIFIABLE | High (no closure artefact in repo) |
| H-01 | High | Internet-facing services run the development mirror | NOT RESOLVED (by instruction) | High |
| H-02 | High | `service.py` bypasses production boot gates | RESOLVED | High |
| H-03 | High | IRAS F5/F7 current layout + 2027 SCTP declaration absent | NOT RESOLVED (registered, tax-owner) | High |
| H-04 | High | InvoiceNow applicability lacks cohort/mandate decision | NOT RESOLVED (registered) | High |
| H-05 | High | InvoiceNow period membership reuses F5 tax point | NOT RESOLVED (registered) | High |
| H-06 | High | Filed GST figures / settlement lack full GL reconciliation | NOT RESOLVED (registered, accounting-owner) | High |
| H-07 | High | Restore tolerates broad FK errors; non-atomic cutover | PARTIALLY RESOLVED | High |
| M-01 | Medium | Deposit moves the whole document's tax point | NOT RESOLVED (registered) | High |
| M-02 | Medium | Strict filing-MFA parity unresolved for F7 request/amend | RESOLVED | High |
| M-03 | Medium | User-keyed re-auth lock allows cross-session denial | RESOLVED | High |
| M-04 | Medium | SQL `gst.compute_f5_return` twin drifted | NOT RESOLVED (registered v1.2.110) | High |
| M-05 | Medium | Atomic-write lint misses assigned ORM writes | RESOLVED | High |
| M-06 | Medium | Populated-upgrade proof starts at v1.2.102 | NOT RESOLVED (registered) | High |
| M-07 | Medium | `main` unprotected; commits unsigned | UNVERIFIABLE (protection) / unsigned confirmed locally | Medium |
| M-08 | Medium | Pre-P330 coverage rows need explicit rebuild | NOT RESOLVED (registered) | High |
| L-01 | Low | Recovery-code regeneration unavailable | RESOLVED | High |
| L-02 | Low | Rung-history checksum is not a state fingerprint | DISPUTED (documented design) | High |
| L-03 | Low | Mobile safe-area unimplemented | NOT RESOLVED (registered) | High |
| R-01…R-22 | — | Closures retained by the report | RESOLVED (retained; see 1.3) | Medium–High |
| A-01…A-04 | — | Assurance limits | UNVERIFIABLE | — |

Counts (20 findings): RESOLVED 5 · PARTIALLY RESOLVED 1 · NOT RESOLVED 10 · DISPUTED 1 · UNVERIFIABLE 3.

### 1.2 Detail

**C-01 — NOT RESOLVED.** The runner fallback is still published and the public compose still runs the development profile; base binds SimpleJWT to the environment `SECRET_KEY` and the dev profile never rebinds `SIGNING_KEY`.
- `docker/run_z_sandbox_tests.sh:93` — `export Z_SANDBOX_SECRET_KEY="${Z_SANDBOX_SECRET_KEY:-ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef}"`
- `apps/backend/config/settings/base.py:418` — `"SIGNING_KEY": SECRET_KEY,` (with `SECRET_KEY = config("SECRET_KEY")` at line 28)
- `docker/docker-compose-z-dev-sandbox.yml:88` — `DJANGO_SETTINGS_MODULE: config.settings.development`; `:81` — `SECRET_KEY: "${Z_SANDBOX_SECRET_KEY:?…}"`
- `apps/backend/config/settings/development.py:137-141` rebinds only the lifetimes, not the key.
Project classification: intentional dev/demo mirror, owner-side (P336 scope doctrine). Not a fix.

**C-02 — UNVERIFIABLE.** No incident-closure artefact exists under `docs/` (grep for incident/revocation/closure documents returned only older remediation plans). Closure requires Docker Hub PAT revocation evidence, registry/image inspection and a session-lineage purge record from the owner.

**H-01 — NOT RESOLVED.** Same posture as C-01: `docker/docker-compose-z-dev-sandbox.yml:77` — `DEBUG: "true"`; `:318` — `command: sh -c "npx next dev -p 3000 -H 0.0.0.0"`; the demo credential is still documented at `docker/readme_cloudflare_tunnel_config.md:39` (`demo@ledgersg.sg / demo1234pass … the STANDING mirror volume answers DemoPass123456!`). By instruction, unchanged.

**H-02 — RESOLVED.** `apps/backend/config/settings/service.py:36` — `from .boot_gates import *  # noqa: F401,F403 — the shared boot gates (P336/D4)`; `:88` — `REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=True)`. `config/settings/boot_gates.py` registers E095–E101 (+W097) once and `production.py:41` imports the same module, so both serving profiles share the gates. Test: `apps/backend/tests/security/test_service_profile_boot_gates_p336.py`, `test_backend_docker_compose_truth_p336.py`. Note: the service profile keeps `SECURE_HSTS_SECONDS = 0` / `SESSION_COOKIE_SECURE = False` (lines 182–188) — the "relaxed HTTPS" half of the finding is unchanged by design (loopback stack).

**H-03 — NOT RESOLVED.** Static 21-box model unchanged; no `form_version`/SCTP fields anywhere in `apps/backend/apps` or the schema (grep empty). `apps/backend/apps/core/models/gst_return.py:107-108` — `box13_total_revenue = models.DecimalField(` / `max_digits=19, decimal_places=4, default=0, db_column="box13_total_revenue"`; `:110-111` `box14_reverse_charge_supplies`. Registered for a tax-owner ruling (P336 §0 H-03, P339 §3).

**H-04 — NOT RESOLVED.** No cohort evaluator: grep for `NOT_YET_MANDATED|EXCLUDED_BUSINESS|VOLUNTARY|cohort|mandate` in `apps/backend/apps/peppol/services/coverage_service.py` returns only the unrelated `UNKNOWN_REVIEW_REQUIRED` supply-type literal (lines 364/435/1701). Registered.

**H-05 — NOT RESOLVED.** `coverage_service.py:507-513` — `period_basis = Q(` / `tax_point_date__gte=gst_return.period_start,` / `tax_point_date__lte=gst_return.period_end,` (repeated at 783–786, 857–860, 926–929). No `invoicenow_transaction_date` / `ISSUE_DATE` / `POSTING_DATE`. Registered.

**H-06 — NOT RESOLVED.** `apps/backend/apps/gst/services/return_service.py:3238-3239` — `except Exception:  # noqa: BLE001 — never block a statutory filing` / `# The filing itself is the statutory act; a posting` … `declaration["apportionment_gl"] = {"posted": False, "skip_reason": "posting_error", …}` (3252–3256). `pay_return` (4989–5340) contains no journal posting (grep for JournalEntry/journal in that range: only the `nothing_payable` comment). Registered (accounting-owner posting matrix).

**H-07 — PARTIALLY RESOLVED.**
- Fixed (cutover): live pair is renamed to quarantine before the restores take the live names, dropped only after the external health check — `docs/z_sandbox_pg_complete_database_recovery.py:588-589` `"""P336/D5: RENAME the live pair to <db>_quarantine_<stamp> (both`; `:792` `def _drop_quarantine()` after `external.api_health`. Runbook `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:136-141` mirrors it. Tests: `tests/security/test_restore_quarantine_cutover_p336.py`.
- Remaining (replay): psql exit status ignored (`runbook:87` `|| true`; script `:470` `ok = n_other == 0` while `rc` is only reported), all FK validation failures tolerated on any database (`script:468` `n_fk = len(re.findall(r"violates foreign key constraint", out))`; runbook `:96-97` `FK=$(grep -c 'violates foreign key constraint' …)` / `test "$((OTHER - ROLE - FK))" = "0"`), failed constraints re-attached `NOT VALID` (runbook `:171`; script `:676`), no explicit test-residue manifest and no statutory row/checksum reconciliation beyond the organisation-count parity (runbook `:118-120`).

**M-01 — NOT RESOLVED.** `apps/backend/apps/banking/services/payment_service.py:784-787` — `if document.document_type.startswith("SALES") and payment.payment_date < (` / `document.tax_point_date or document.issue_date` / `):` / `document.tax_point_date = payment.payment_date` — the whole-document move is unchanged (no part-payment apportionment). The filed-period landing is guarded (P134): `:815-816` `if not acknowledge_filed_period:` / `raise TaxPointFiledPeriodAckRequired(`. The project's disposition is "corrected, no change" for the crossing and registered (accounting-owner) for the apportionment model (P336 §0 GST-01/B2).

**M-02 — RESOLVED.** `return_service.py:3842-3844` (`request_f7`) — `mfa_service.require_step_up(actor_id, scope="filing", sid=actor_sid)` / `if dj_settings.REQUIRE_FILING_MFA and (` / `mfa_service.filing_actor_is_factorless_privileged(actor_id)`; `amend_return` carries the strict half at `:3580-3581`; the view threads the actor (`apps/gst/views.py:865`, `:1020`). Test: `tests/gst/test_f7_request_filing_gate_p336.py`.

**M-03 — RESOLVED.** `apps/backend/apps/core/services/auth_service.py:891` — `_REAUTH_FAILURES_SID = "reauth:failures:sid:{sid}"`; `:895-904` `_reauth_lane_keys` returns the sid lane when a lineage is carried, the pk lane otherwise; `verify_password_with_lockout(…, reauth=True, sid=sid)` at every MFA/passkey/password seam (`mfa_service.py:698-704, 759, 898-904`; `webauthn_service.py:463-469, 515, 1231-1237`), views pass `sid=mfa_service.actor_sid(request)` (`views/auth.py:405, 925, 957, 995, 1035, 1094, 1130, 1291`). Test: `tests/security/test_reauth_lane_sid_keyed_p336.py`.

**M-04 — NOT RESOLVED.** `apps/backend/database_schema.sql:2520` — `v_filing_due := (p_period_end + INTERVAL '1 month')::DATE;` (Python: `return_service.py:917` `filing_due_date = date(due_year, due_month, monthrange(due_year, due_month)[1])`); RC block `:2918-2926` filters only `AND tc.is_reverse_charge = TRUE` with no document/posting-type filter. Registered for v1.2.110 (P336 C3, P338, P339 §0).

**M-05 — RESOLVED.** `scripts/atomic_error_lint_p159.py:214-216` — `if isinstance(node, (ast.Expr, ast.Return)):` … `elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):`. Tests d2a–d2i and c3a–c3c in `tests/security/test_atomic_request_typed_error_rule_p159.py`.

**M-06 — NOT RESOLVED.** `scripts/populated_upgrade_parity.py:63-70` — `THE_CHAIN = [` / `"apply_p311_rung.py",` … `"apply_p336_rung.py",` — still begins at the v1.2.102 baseline; `:61-62` "The full v1.2.89 replay … stays REGISTERED". Registered.

**M-07 — UNVERIFIABLE.** `https://api.github.com/repos/nordeim/ledgersg/branches/main` answered "API rate limit exceeded"; `gh` is not installed. Locally: `git log --format='%G?'` prints `N` for HEAD `b5116870` and every recent commit (unsigned). Check: authenticated `GET /repos/nordeim/ledgersg/branches/main` → `protected`, and `GET …/commits/<sha>` → `commit.verification.verified`.

**M-08 — NOT RESOLVED.** `coverage_service.py:46` — `SCHEMA_BUILD_VERSION = "1.2.97"`; no rebuild/migration command for pre-P330 rows exists (grep for rebuild/rebuild-coverage commands empty). Registered (P336 §3).

**L-01 — RESOLVED.** `apps/backend/apps/core/views/auth.py:1365` — `def mfa_regenerate_recovery_codes_view(request: Request) -> Response:` (`POST /api/v1/auth/mfa/regenerate-recovery-codes/`); `mfa_service.py:994` `require_step_up(user.id, scope="recovery_codes", sid=sid)`, live set revoked via `.update(revoked_at=now, …)`, audit emit. Web UI: `apps/web/src/app/(dashboard)/settings/__tests__/regenerate-recovery-codes-p337.test.tsx`. Tests: `tests/security/test_recovery_code_regeneration_p336.py`. Remainder (registered): the audit word reuses `RECOVERY_CODE_USED` with a `regenerated` marker until the v1.2.110 rung adds `RECOVERY_CODES_REGENERATED`.

**L-02 — DISPUTED.** The report itself records that the apply-file checksum is classified as intentional provenance (P335); P339 §0 re-affirms "the rung-history checksum is apply-file provenance by design … REGISTERED (design limitation)". Documented intended behaviour; the recommended catalog fingerprint is an enhancement, not a defect fix.

**L-03 — NOT RESOLVED.** grep for `safe-area|viewport-fit|env(safe` across `apps/web/src` returns nothing; `apps/web/src/components/layout/shell.tsx:336` keeps `h-[calc(100vh-4rem)] supports-[height:100dvh]:h-[calc(100dvh-4rem)]` with no inset. Registered (an iOS device run is the precondition).

**A-01…A-04 — UNVERIFIABLE.** Dynamic schema load, full test corpus, authenticated MFA ceremonies and deployment/credential posture all need a running system or owner evidence; nothing in the tree can substitute.

### 1.3 Retained closures R-01…R-22 (re-checked at HEAD)

| ID | Closure | Status | Evidence read |
|---|---|---|---|
| R-01 | Restore fresh-name order + abort traps | RESOLVED (retained) | runbook `:72-80` anchored single-pass rewrite, asserted `= "2"` / `= "0"`; `:57` `set -euo pipefail` + ERR trap |
| R-02 | Below-direct Box 7 controlled reduction | RESOLVED (retained) | `apportionment_service.py:310` `if derived_raw < 0:` → `_post_entry(… direction="reduction" …)`; `tests/gst/test_below_direct_reduction_p330.py` |
| R-03 | Durable compute/review evidence | RESOLVED (retained) | v1.2.105 columns present; `database_schema.sql:14503` "the compute-time snapshot is evidence" |
| R-04 | Persisted F7 supersession | RESOLVED (retained) | `return_service.py:3258-3265` P324/M-1 relocation comment (stamp before the filing save) |
| R-05 | Unknown org PATCH fields refused | RESOLVED (retained) | `tests/core/test_org_patch_unknown_fields_p324.py` |
| R-06 | Zero-basis residual acknowledgement | RESOLVED (retained) | `return_service.py:2100` `residual_acknowledged: bool = False` gate (`:2114-2118`) |
| R-07 | Applier chain reaches the current rung | RESOLVED (retained) | `THE_CHAIN` ends at `apply_p336_rung.py`; fail-closed resolution `:217-223` |
| R-08 | Populated reload guard + truthy force | RESOLVED (retained) | `database_schema.sql:69` `\set ON_ERROR_STOP on`; guard text `:77-98` |
| R-09 | `RECOVERY_CODE_USED` in the audit writer | RESOLVED (retained) | `database_schema.sql:6152` whitelist includes `'RECOVERY_CODE_USED'` |
| R-10 | Passkey probe locks cleared by recovery lanes | RESOLVED (retained, spot-check) | `_charge_required_probe` at `webauthn_service.py:226`; P330 follow-through test file present — not re-read line by line |
| R-11 | Re-auth separated from account lock; race/expiry fixed | RESOLVED (retained) | `auth_service.py:924-948` `cache.incr` / `cache.add` racer handling |
| R-12 | Enrolment TTL + recovery remaining count | RESOLVED (retained) | `mfa_service.py:1030-1050` `recovery_codes_remaining` |
| R-13 | WebAuthn transports / grouped input hardened | RESOLVED (retained, spot-check) | `webauthn_service.py:493` `_string_transports` normaliser |
| R-14 | Fetch-Metadata + Origin guards on cookie-minting routes | RESOLVED (retained) | `views/auth.py:155, 216, 275, 1258` `refusal = refuse_cross_site(request)` |
| R-15 | F7 deadline extension step-up + strict MFA | RESOLVED (retained) | `return_service.py:4055-4068` |
| R-16 | Web amendment step-up / retry feedback | RESOLVED (retained) | `apps/web/src/app/(dashboard)/reports/__tests__/amend-step-up-p330.test.tsx`, `amend-refusal-feedback-p333.test.tsx` |
| R-17 | Bounded, stably ordered coverage reads | RESOLVED (retained) | `coverage_service.py:1664` `DEFAULT_ROW_LIMIT = 200`; `:1806` `order_by("deadline", "document_ref", "direction", "document_type", "id")` |
| R-18 | Reverse-charge and BCRS coverage builder fixed | RESOLVED (retained) | `coverage_service.py:215` `_eligible_net_amount`, `:292`/`:470` `_is_reverse_charge_line` |
| R-19 | Decimal expansion capped | RESOLVED (retained) | `apps/web/src/lib/decimal-gate.ts:61` `const MAX_EXPANSION_DIGITS = 64;` |
| R-20 | ORM/DDL retention mirrors | RESOLVED (retained) | see 12-29_5 L-03 below |
| R-21 | Atomic period creation + expired-F7 refusals | RESOLVED (retained) | `return_service.py:118` `_is_unique_violation` (P337 narrowing); `:276` `_refuse_expired_f7_request` |
| R-22 | Zero-cent apportionment legs dropped | RESOLVED (retained) | `tests/gst/test_apportionment_zero_leg_p333.py` |

---

## 2. Report `Independent_Code_Review_Audit_Report_2026-12-30_3.md`

### 2.1 Summary table

| ID | Sev | Claim | Status | Confidence |
|---|---|---|---|---|
| C-01 | Critical | Production JWTs signed by a repository-published key | NOT RESOLVED (owner-side by instruction) | High |
| C-02 | Critical | Historical credential exposure lacks closure evidence | UNVERIFIABLE | High |
| C-03 | Critical | Restore runbook could mutate/drop live databases | RESOLVED (reversible cutover; `/backup` durability caveat remains documented) | High |
| H-01 | High | Public dev mirror residue (demo password, cookies, beacon) | NOT RESOLVED (by instruction) | High |
| H-02 | High | Cross-site cookie-minting gaps | RESOLVED | High |
| H-03 | High | InvoiceNow period clock (tax-owner ruling) | NOT RESOLVED (registered) | High |
| H-04 | High | InvoiceNow cohorts / RS-BCRS-RC exclusions | NOT RESOLVED (registered) | High |
| M-01 | Medium | Populated-upgrade drill bounds (missing-applier skip) | RESOLVED | High |
| M-02 | Medium | Coverage default read unbounded | PARTIALLY RESOLVED (rows bounded; totals/reconciliation unbounded) | High |
| M-03 | Medium | `main` unprotected | UNVERIFIABLE | Medium |
| M-04 | Medium | Split-domain reload bounce | UNVERIFIABLE (source knob exists since P202; mirror export unknown) | Medium |
| L-01 | Low | Decimal-gate exponent crash | RESOLVED | High |
| L-02 | Low | CSP beacon noise | NOT RESOLVED (registered) | High |
| L-03 | Low | Pillow advisory | UNVERIFIABLE | Medium |
| L-04 | Low | CASCADE/retention inventory | RESOLVED (ORM mirrors aligned; classification documented; standalone table not produced) | High |
| L-05 | Low | Demo-tenant residue | NOT RESOLVED (owner-side) | High |
| I-01 | Info | v1.2.109 rung queued | RESOLVED (rung landed in P336) | High |
| I-02 | Info | Coexisting filing prompts | UNVERIFIABLE (UX observation; not re-driven live) | Low |
| GST-01 | — | F5 due-date SQL/Python twin drift | NOT RESOLVED (registered v1.2.110) | High |
| GST-02 | — | RC block lacks posting-type filter | NOT RESOLVED (registered v1.2.110) | High |
| GST-03 | — | InvoiceNow period membership reuses F5 clock | NOT RESOLVED (registered) | High |
| GST-04 | — | No effective-dated mandate cohorts | NOT RESOLVED (registered) | High |
| GST-05 | — | Below-direct Box-7/F7 false GL position | RESOLVED | High |
| MFA-R1 | — | JWT key bound to published dev secret | NOT RESOLVED (= C-01) | High |
| MFA-R2 | — | Re-auth lane pk-keyed | RESOLVED | High |
| MFA-R3 | — | `amend_return` / `request_f7` lack the strict block | RESOLVED | High |
| MFA-R4 | — | Split-domain `session_hint` reload bounce | UNVERIFIABLE (= M-04) | Medium |

Counts (27 rows incl. GST/MFA table rows): RESOLVED 9 · PARTIALLY RESOLVED 1 · NOT RESOLVED 11 · UNVERIFIABLE 6.

### 2.2 Detail

**C-01 — NOT RESOLVED.** Same evidence as 1.2 C-01. The report's narrower framing ("production must refuse the published dev key") holds for the production profile only (`production.py:96-112` `_KNOWN_DEFAULT_KEYS` includes the runner key and the dev throwaway); the public mirror runs the development profile.

**C-02 — UNVERIFIABLE.** As 1.2 C-02.

**C-03 — RESOLVED.** The original destructive defects (unmodified replay, double suffix, print-not-assert, drop-before-rename, `ON_ERROR_STOP` contradiction) are gone: runbook `:72-80`, `:103-110` (census `= "48"`, policies `= "158"` asserted on both fresh databases), `:128-141` quarantine rename. Test: `tests/security/test_restore_quarantine_cutover_p336.py`. The `/backup` location caveat is unchanged but now documented (runbook `:202-209`, "DIES on container recreation").

**H-01 — NOT RESOLVED.** Demo credential still published (`docker/readme_cloudflare_tunnel_config.md:39`, `:43` "rotate it (or gate the tunnel with Cloudflare Access)"); mirror `DEBUG: "true"` (`docker-compose-z-dev-sandbox.yml:77`). Owner-side by instruction.

**H-02 — RESOLVED.** `apps/backend/apps/core/views/_same_site.py:114-134` `is_cross_site` / `refuse_cross_site` (Origin arm when `Sec-Fetch-Site` is not `same-origin`; opaque `null` refused); four cookie-bearing call sites `views/auth.py:155, 216, 275, 1258`. Tests: `tests/security/test_same_site_origin_arm_p335.py`, `test_same_site_auth_guard_p333.py`, `test_same_site_webauthn_finish_p334.py`.

**H-03 / H-04 / GST-03 / GST-04 — NOT RESOLVED.** See 1.2 H-05 / H-04.

**M-01 — RESOLVED.** `scripts/populated_upgrade_parity.py:215-223` — `if not applier.is_file():` … `"MISSING from this checkout — the chain cannot replay every "` … `raise SystemExit(2)` (up-front, before any scratch database is created); the chain tail must match the schema header.

**M-02 — PARTIALLY RESOLVED.** Rows: `coverage_service.py:1664` `DEFAULT_ROW_LIMIT = 200`; `:1808-1809` `windowed = limit is not None or row_count > DEFAULT_ROW_LIMIT`; `common/pagination.py` caps explicit limits at `MAX_PAGE_LIMIT`. Totals: `:1815` `for values in effective_rows.values(` iterates every effective row in Python; `apps/peppol/views.py:444-462` still runs the three reconciliation counters on each read. (The unbounded-totals residue is 12-30_4 M-10, registered.)

**M-03 — UNVERIFIABLE.** As 1.2 M-07.

**M-04 / MFA-R4 — UNVERIFIABLE.** The code-side remedy the report asked for ("env-driven cookie Domain") has existed since P202 (`git log -S` → `30417ff6`, 2026-12-13): `apps/backend/apps/core/views/_refresh_cookie.py:48` `raw = getattr(settings, "SESSION_HINT_COOKIE_DOMAIN", "")`; `config/settings/base.py:145` reads it; the mirror compose exposes it as `SESSION_HINT_COOKIE_DOMAIN: "${Z_SANDBOX_SESSION_HINT_DOMAIN:-}"` (`docker-compose-z-dev-sandbox.yml:139`); test `tests/core/test_session_hint_domain_knob_p202.py`. Whether the live mirror exports `Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop` cannot be read from the tree (default is host-only). Check on the mirror: `docker exec z_sandbox_api env | grep SESSION_HINT` and a post-login full reload.

**L-01 — RESOLVED.** `apps/web/src/lib/decimal-gate.ts:61` `const MAX_EXPANSION_DIGITS = 64;`; test `apps/web/src/lib/__tests__/decimal-gate.test.ts`.

**L-02 — NOT RESOLVED.** `apps/web/src/lib/csp.ts:39` — `? "script-src 'self' 'unsafe-eval' 'unsafe-inline'"` (dev) and no `static.cloudflareinsights.com` anywhere in the file. Registered.

**L-03 — UNVERIFIABLE.** Pillow is not a direct pin in `apps/backend/pyproject.toml` (transitive via `weasyprint==70.0`); no Python lockfile; `pip-audit` cannot run here. Check: `pip-audit` in the built backend image.

**L-04 — RESOLVED.** ORM mirrors aligned (see 12-29_5 L-03); the 13-cascade/5-restrict classification is documented at `database_schema.sql:10854`. A standalone inventory table was not produced (documentation remainder only).

**L-05 — NOT RESOLVED.** Owner-side demo state; nothing in the tree addresses it beyond the existing compactor (`scripts/compact_demo_substrate.py`).

**I-01 — RESOLVED.** v1.2.109 landed (`database_schema.sql:6` `Version: 1.2.109`; rung block at `:14304+`; `scripts/apply_p336_rung.py` in `THE_CHAIN`; gate `tests/security/test_p336_schema_rung_p336.py`).

**I-02 — UNVERIFIABLE.** Informational UX observation; the amendment/filing prompts exist (`amend-step-up-p330.test.tsx`, `f7-deadline-step-up-p334.test.tsx`) but coexistence was not re-driven in a browser.

**GST-01 / GST-02 — NOT RESOLVED.** `database_schema.sql:2520` and `:2918-2926` as quoted in 1.2 M-04.

**GST-05 — RESOLVED.** `apportionment_service.py:310-345` controlled reduction (see 12-29_5 H-02); period creation narrowed to the exact duplicate race (`return_service.py:1294-1297`, `:118` `_is_unique_violation`).

**MFA-R1 — NOT RESOLVED** (= C-01). **MFA-R2 — RESOLVED** (= 12-30_2 M-03). **MFA-R3 — RESOLVED** (= 12-30_2 M-02).

---

## 3. Report `Independent_Code_Review_Audit_Report_2026-12-30_4.md`

### 3.1 Summary table

| ID | Sev | Claim | Status | Confidence |
|---|---|---|---|---|
| C-01 | Critical | Public API signs JWTs with a repo-published key | NOT RESOLVED (owner-side by instruction) | High |
| C-02 | Critical | Historical credential exposure lacks closure evidence | UNVERIFIABLE | High |
| H-01 | High | Public dev infrastructure defeats MFA/deployment boundary | NOT RESOLVED (by instruction) | High |
| H-02 | High | Service profile bypasses production gates | RESOLVED | High |
| H-03 | High | IRAS F5/F7 mapping + SCTP absent | NOT RESOLVED (registered) | High |
| H-04 | High | InvoiceNow applicability cohorts/exclusions absent | NOT RESOLVED (registered) | High |
| H-05 | High | InvoiceNow period uses F5 tax point | NOT RESOLVED (registered) | High |
| H-06 | High | Filed GST / settlement lack GL reconciliation | NOT RESOLVED (registered) | High |
| H-07 | High | Restore FK tolerance + non-atomic cutover | PARTIALLY RESOLVED | High |
| M-01 | Medium | Strict MFA parity for F7 request/amend | RESOLVED | High |
| M-02 | Medium | No-credential logout returns false success | RESOLVED | High |
| M-03 | Medium | 22 error literals omit `details` | RESOLVED | High |
| M-04 | Medium | Partial deposit moves whole document tax point | NOT RESOLVED (registered) | High |
| M-05 | Medium | SQL GST twin drift | NOT RESOLVED (registered) | High |
| M-06 | Medium | Atomic lint misses assigned writes | RESOLVED | High |
| M-07 | Medium | Populated-upgrade proof begins at v1.2.102 | NOT RESOLVED (registered) | High |
| M-08 | Medium | `main` unprotected | UNVERIFIABLE | Medium |
| M-09 | Medium | Pre-P330 coverage rows need migration | NOT RESOLVED (registered) | High |
| M-10 | Medium | Coverage totals/staleness unbounded | NOT RESOLVED (registered) | High |
| M-11 | Medium | Compactor omits Redis URL auth | RESOLVED | High |
| M-12 | Medium | User-keyed re-auth lock | RESOLVED | High |
| L-01 | Low | Future audit tables inherit INSERT | RESOLVED | High |
| L-02 | Low | Recovery-code regeneration unavailable | RESOLVED | High |
| L-03 | Low | Rung checksum not a state fingerprint | DISPUTED (documented design) | High |
| L-04 | Low | Mobile safe-area unimplemented | NOT RESOLVED (registered) | High |
| L-05 | Low | Cloudflare beacon CSP-blocked | NOT RESOLVED (registered) | High |
| L-06 | Low | Sub-S$5 closeout attestation missing | NOT RESOLVED (registered) | High |
| L-07 | Low | minimatch dev advisory | RESOLVED | High (lockfile) |
| A-01…A-06 | — | Assurance notes | UNVERIFIABLE | — |

Counts (32 findings): RESOLVED 10 · PARTIALLY RESOLVED 1 · NOT RESOLVED 14 · DISPUTED 1 · UNVERIFIABLE 6.

### 3.2 Detail (only rows with new evidence beyond sections 1–2)

**M-02 — RESOLVED.** `apps/backend/apps/core/views/auth.py:327-328` — `# audit row (nothing had been revoked). The caller's access` … `auth_service.revoke_lineage(caller, sid=caller_sid, reason="LOGOUT")` in the no-credential branch; the credential branch also fences the caller's own lineage (`:317-318`). `auth_service.revoke_lineage` at `auth_service.py:1349`. Tests: `tests/security/test_logout_without_credential_p336.py`, `test_logout_credential_lineage_p337.py`.

**M-03 — RESOLVED.** Independent AST scan (read-only script over `apps/*/views*.py`, `common/*.py`, `config/**`) found **0** hand-rolled `{"error": {"code","message"}}` or bare two-key error dicts lacking `details`. `apps/backend/apps/core/views/_same_site.py:148` — `"details": {},`. Tests: `tests/security/test_typed_envelope_details_p336.py` plus the widened pin in `test_p334_followthrough_p335.py`.

**M-10 — NOT RESOLVED.** See 2.2 M-02; additionally `coverage_service.py:813-830` materialises `values_list("document_type", "document_number")` identity sets and sums in Python (no SQL anti-join). Registered pending a >100k-document benchmark.

**M-11 — RESOLVED.** `scripts/compact_demo_substrate.py:613` — `client = redis_lib.Redis.from_url(` (configured universe; password/TLS/db from the URL, `rediss://` → SSL); the passwordless loopback companion is built explicitly (`:622-628`, `password=None, ssl=False`). Test: `apps/backend/tests/scripts/test_substrate_tools_env_resolution_pr4.py`.

**L-01 — RESOLVED.** v1.2.109 rung `apps/backend/database_schema.sql:14338` — `ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT ON TABLES FROM ledgersg_app;` (the base DDL at `:5271-5272` still reads `GRANT SELECT, INSERT ON TABLES TO ledgersg_app;` and is overridden later in the same load). Test: `test_the_audit_default_privileges_grant_select_only` in `tests/security/test_p336_schema_rung_p336.py` (queries `pg_default_acl`).

**L-06 — NOT RESOLVED.** `return_service.py:5122-5125` — `if _liability <= 0:` … `code="nothing_payable",` — refusal only; grep for attest/no_payment/no_action in the file finds no closeout workflow. Registered.

**L-07 — RESOLVED.** `apps/web/package-lock.json:4162-4163` — `"node_modules/@typescript-eslint/typescript-estree/node_modules/minimatch": {` / `"version": "11.0.31",` (≥ 11.0.25); `js-yaml` 4.3.3 (`:7604-7605`). `npm audit` itself was not re-run here (no install); the pin satisfies the advisory range. Test: not applicable (lockfile pin; P339 recorded `npm audit` 0).

**A-01…A-06 — UNVERIFIABLE.** Backend/Playwright matrices, full MFA ceremonies, restore rehearsal, external statutory receipts, Pillow scan and scale/concurrency tests all require a running system.

---

## 4. Report `Independent_Code_Review_Audit_Report_2026-12-29_5.md`

### 4.1 Summary table

| ID | Sev | Claim | Status | Confidence |
|---|---|---|---|---|
| C-01 | Critical | Public tokens verify against the runner key; split binding; incomplete denylists | PARTIALLY RESOLVED (envelope-key denylist added in P330; signing root and split binding unchanged) | High |
| C-02 | Critical | Historical credential exposure lacks closure evidence | UNVERIFIABLE | High |
| C-03 | Critical | Restore runbook can mutate/drop live databases | RESOLVED | High |
| H-01 | High | Public dev infrastructure / MFA boundary | NOT RESOLVED (by instruction) | High |
| H-02 | High | Below-direct Box-7/F7 override files a false GL position | RESOLVED | High |
| H-03 | High | InvoiceNow period membership / mandate not statutory | NOT RESOLVED (registered) | High |
| H-04 | High | RC not excluded before classification; BCRS inflates `net_amount` | RESOLVED (new rows; historical rebuild = 12-30_4 M-09) | High |
| H-05 | High | No effective-dated model for the current IRAS F5/F7 form | NOT RESOLVED (registered) | High |
| M-01 | Medium | Populated-upgrade drill bounded; tolerates missing evidence | PARTIALLY RESOLVED | High |
| M-02 | Medium | Coverage default read unbounded | PARTIALLY RESOLVED | High |
| M-03 | Medium | `main` unprotected; HEAD unsigned | UNVERIFIABLE (protection) / unsigned confirmed locally | Medium |
| L-01 | Low | Extreme decimal exponents throw `RangeError` | RESOLVED | High |
| L-02 | Low | Cloudflare beacon vs CSP | NOT RESOLVED (registered) | High |
| L-03 | Low | Child ORM deletion actions do not mirror DDL | RESOLVED | High |
| L-04 | Low | Shared demo tenant/session residue | NOT RESOLVED (owner-side) | High |
| I-01…I-04 | Info | Assurance notes | UNVERIFIABLE (I-02: documented boundary, not a defect) | — |

Counts (15 findings): RESOLVED 5 · PARTIALLY RESOLVED 3 · NOT RESOLVED 5 · UNVERIFIABLE 2.

### 4.2 Detail (only rows with new evidence)

**C-01 — PARTIALLY RESOLVED.** Fixed since this report's baseline (`0c2fe255`): the two published development envelope keys are now denylisted for the serving profiles — `apps/backend/config/settings/boot_gates.py:49-50` — `"ZGV2LW9ubHktdGhyb3dhd2F5LWFwLWtleS0wMDAwMDA=",` / `"ZGV2LW9ubHktdGhyb3dhd2F5LW1mYS1rZXktMDAwMDA=",` (absent from `production.py` at `0c2fe255`; added in P330 `388c7d2b`, moved to `boot_gates.py` in P336 `58cf7503`; compared as decoded bytes via `_is_published_fernet_key`). Not fixed: the published runner signing key (`docker/run_z_sandbox_tests.sh:93`), the base-before-profile `SIGNING_KEY` binding (`base.py:418`) and the dev profile on the public mirror. The recovery-pepper denylist sub-claim is moot (development publishes no pepper; `MFA_RECOVERY_PEPPER` defaults to `""`).

**H-02 — RESOLVED.** `apps/backend/apps/gst/services/apportionment_service.py:310` `if derived_raw < 0:` → `:319` `reduction = (-derived_raw).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)` → `:340-345` `return _post_entry(` … `direction="reduction",`. Test: `tests/gst/test_below_direct_reduction_p330.py`; `tests/gst/test_filing_evidence_snapshot_p324.py` re-aimed.

**H-04 — RESOLVED (for newly built rows).** `coverage_service.py:215` `def _eligible_net_amount(doc: Any) -> Decimal:` is the persisted `net_amount` and checksum basis (`:641`, `:669`, `:986`); reverse charge is evaluated before generic mapping (`:292` `if _is_reverse_charge_line(line):`, `:325`, `:383`, `:470`). Tests: `tests/peppol/test_p330_follow_through_p331.py`, `test_supply_classification_review_p280.py`. Historical rows are not rewritten (12-30_4 M-09, registered).

**M-01 — PARTIALLY RESOLVED.** Fixed: missing applier is fail-closed (`populated_upgrade_parity.py:217-223`), chain complete through v1.2.109. Remaining: baseline still v1.2.102 (`:63`); the populated RESTRICT probe still exercises only two families — `:316` `for fam in ("gst.threshold_snapshot", "banking.bank_transaction"):` — not Payment or the five v1.2.106 families; no rung-history/row-data dimension.

**L-03 — RESOLVED.** `apps/backend/apps/core/models/journal_line.py:31` `org = models.ForeignKey("Organisation", on_delete=models.PROTECT, db_column="org_id")`; `invoice_line.py:24` same; `payment_allocation.py:27` `on_delete=models.PROTECT,`; `payment.py:49` `on_delete=models.PROTECT,`. Tests: `tests/peppol/test_p330_follow_through_p331.py` (C1, `PaymentAllocation.org`), `tests/banking/test_payment_org_protect_p324.py`, `tests/core/test_statutory_fk_retention_p325.py`.

**I-01…I-04 — UNVERIFIABLE.** Assurance notes (gates not rerun; external receipts; MFA ceremonies; physical residue). I-02 describes a documented boundary (local `FILED`/`DELIVERED` are not statutory receipts), not a defect.

---

## 5. Regressions / new findings

No regression attributable to the P336–P339 fixes was identified in the files inspected. Two observations (not regressions, low severity) are recorded for completeness:

1. **Default-privilege scope of the v1.2.109 ACL fix.** `database_schema.sql:14338` — `ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT ON TABLES FROM ledgersg_app;` carries no `FOR ROLE`, so it binds only objects created by the role that loads the schema; a future audit table created by a different role would still follow that role's defaults. The fresh-load path also still executes the base `GRANT SELECT, INSERT` (`:5271-5272`) before the rung revokes it. Pinned by `test_the_audit_default_privileges_grant_select_only`; verify on a live volume that the applier role equals the table-creating role.
2. **Restore replay tolerance regex.** `docs/z_sandbox_pg_complete_database_recovery.py:467` — `n_db = len(re.findall(r'ERROR:\s+database ".*" already exists', out))` tolerates a pre-existing database of *any* name, while the comment scopes the tolerance to "a database OUTSIDE the renamed pair". The stale `*_restore` pair is dropped first (`:453-455`), so the practical exposure is small; tighten the pattern to the two restore names. (Pre-existing code; listed because H-07 remains open on this seam.)

---

## 6. Verification ledger

| What | How | Result |
|---|---|---|
| Repo identity | `git log`, `git remote -v`, `%G?` | HEAD `b5116870` unsigned; all recent commits `N`; remote `nordeim/ledgersg` |
| Pointer map | Read `docs/REMEDIATION_PLAN_2026-12-31_P336/P337/P338/P339.md` in full | Used only to locate fix sites |
| Key custody | `docker/run_z_sandbox_tests.sh`, `docker-compose-z-dev-sandbox.yml`, `config/settings/{base,development,service,production,boot_gates}.py`, `git log -S` on the envelope literal | C-01/H-01 unchanged; H-02 fixed; envelope denylist added P330 |
| Filing gates | `apps/gst/services/return_service.py` (grep + reads at 2092, 2391–2407, 3225–3265, 3495–3581, 3776–3850, 3971–4068, 4989–5140), `apps/gst/views.py:865,1020` | request_f7/amend/extend/pay gates present; apportionment swallow and `nothing_payable` remain |
| Apportionment | `apps/gst/services/apportionment_service.py:306-345` | controlled reduction present |
| Coverage | `apps/peppol/services/coverage_service.py` (46, 206–215, 292–325, 383–470, 494–516, 641–669, 805–830, 1664, 1765–1835), `apps/peppol/views.py:395–471` | no cohort evaluator; tax-point basis; rows bounded, totals unbounded; RC/BCRS builder fixed |
| SQL twin / rung | `database_schema.sql` (6, 69, 77–98, 2454–2522, 2915–2930, 5268–5274, 10854, 14304–14338), `_PUBLISHED_DEV_FERNET_KEYS` | twin drift present; audit default-INSERT revoked by rung |
| Auth / MFA | `apps/core/services/auth_service.py` (876–975, 1349–1361), `mfa_service.py` (698–704, 759, 898–904, 943–1012, 1030–1050), `webauthn_service.py` (226, 463–469, 493, 515, 738, 1231–1237), `apps/core/views/auth.py` (286–340, 1365–1395), `apps/core/views/_same_site.py`, `_refresh_cookie.py:36-60` | re-auth sid lane; logout fence; regeneration; Origin arm; hint-domain knob |
| Error envelope | Read-only AST scan script (`/tmp/recon_scan/err_literal_scan.py`, run with `python3 -I`) + grep cross-check (`40` `"error": {` sites, `33` with `details`, remainder are `_typed_envelope`/comment lines) | 0 two-key literals without `details` |
| Restore | `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:56-240`, `docs/z_sandbox_pg_complete_database_recovery.py` (outline + 452–486, 641–690) | quarantine cutover present; replay tolerance remains |
| Tooling | `scripts/atomic_error_lint_p159.py:189-216`, `scripts/populated_upgrade_parity.py` (56–70, 205–225, 310–330, 440–475), `scripts/compact_demo_substrate.py:468-628` | lint shapes; fail-closed chain; `Redis.from_url` |
| Web | `apps/web/src/lib/decimal-gate.ts:61`, `csp.ts:39-40`, `components/layout/shell.tsx:330-336`, `apps/web/package-lock.json` (minimatch, js-yaml), grep for safe-area/viewport-fit | decimal cap; CSP/safe-area unchanged; minimatch 11.0.31 |
| ORM retention | `apps/core/models/{journal_line,invoice_line,payment,payment_allocation}.py` | PROTECT mirrors present |
| Governance | `curl api.github.com` (rate-limited), `gh` (absent) | branch protection UNVERIFIABLE; HEAD unsigned locally |
| Tests cited | `ls`/`grep` of `apps/backend/tests/**` and `apps/web/src/**/__tests__` for the named files | all named test files exist; none executed |
