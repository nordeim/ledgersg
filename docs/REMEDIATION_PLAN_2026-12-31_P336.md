# REMEDIATION_PLAN_2026-12-31 P336 — the five new independent reports validated + the P335 §3 standing register executed + the baseline's own two finds (session 677 — plan validated against the tree at `2f96ae10`; waves A–F executed with TDD)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (act only on
outcome/results feedback — none arrived); Django 6.1 the standing skip;
z_sandbox dev/demo warnings ignored BY DESIGN (`https://ledgersg.jesspete.shop`
/ `https://ledgersg-api.jesspete.shop` are the intentional dev/demo mirror —
do not change the z_sandbox dev env settings; the published-key, DEBUG,
dev-server, health-detail, cookie-`Secure`, demo-credential and demo-litter
rows are therefore NOT remediation items of this wave); `skills/` excluded
from code checking, testing, compilation.

**Register sources, all re-validated at source or by execution this session
(2026-12-31) against the pulled tree (`2f96ae10` = P335 + the owner's five
report commits; no application code moved since P335):**
- the FIVE reports that landed after P335 — `2026-12-30_1`, `_2`, `_3`, `_4`
  and `2026-12-31_1` — plus `2026-12-29_5` as the baseline reconciliation
  row, read in full and reconciled by root cause (the twelve 2026-12-30_1/2/3
  dispositions from the 2026-12-31_1 reconciliation re-checked at source).
- the P335 §3 standing register re-validated row by row: the v1.2.109 rung
  contents (present, unchanged), the `amend_return` / `request_f7` parity
  gap (present — `request_f7(org_id, return_id, reason)` takes no actor),
  the re-auth lane's pk keying (present — `auth_service.py:874-883`), the
  P159 lint's assigned-write blindness (present — `ast.Expr` only).
- the FULL environment rebuilt on a bare sandbox per the dev-sandbox skill
  (PG 17, Redis 7.2.5, the venv at Django 6.0.11, node_modules + Chromium
  1208; both databases loaded at 48/158; the §15 posture; both daemons; the
  substrate) and the **baseline measured on the unmodified tree: pytest
  5747 passed / 3 failed / 0 skipped (521 s)**. The three REDs are this
  wave's own finds — see DASH-01 and IDX-01 below; none is an invocation
  artefact (each reproduces alone in 0.2 s).

## §0 Validation ledger (what was claimed vs what the tree shows)

| Row | Claim (source) | Validated at source / by execution | Disposition |
|---|---|---|---|
| MFA-01 (12-31_1 HIGH) | a TOTP-enrolled user's passkey login never prompts for TOTP; registering a passkey needs only the password | `webauthn_service.py` holds exactly ONE `require_step_up` call (line 1124, `passkey_removal`); `begin_registration(user, password)` verifies the password and mints; `finish_assertion`'s login arm reaches `generate_tokens` (line 1045) with no TOTP check; only `login_user` enforces TOTP precedence | **Wave A1** — a `factor_add` step-up scope on the registration pair; the three passkey login entry points refuse a confirmed-TOTP user with the typed `mfa_required` (the password+TOTP lane) |
| MFA-02 (12-31_1 HIGH) | the org MFA policy PUT is gated only by `CanManageOrg` | `organisations.py:841-848` — `permission_classes = [IsAuthenticated, IsOrgMember, CanManageOrg]`, `set_policy` called directly; `STEP_UP_SCOPES` has no policy scope | **Wave A2** — an `org_policy` scope on the PUT (a weakening write needs a fresh window) |
| LOGOUT-01 (12-30_4 M-02, verified live by that auditor) | a logout with no refresh credential returns 200 "Logged out successfully", emits the LOGOUT audit row, and revokes nothing | `auth.py:250-298` — the `if refresh_token:` branch is skipped whole; the audit emit and the success body follow unconditionally | **Wave A3** — no credential → revoke the caller's OWN lineage (the access token's `sid` → `core.session_revoke`), then the truthful success; never a success without a revocation |
| REAUTH-01 (r4 L-02 / 12-30_1 L-02 / 12-30_2 M-03 / 12-30_4 M-12 / P335 BE L-3) | the re-auth failure lane is keyed by `user.pk`, so a stolen session can hold the 15-minute lock against the real user | `auth_service.py:874-883, 896-930` — `_REAUTH_FAILURES = "reauth:failures:{pk}"`, every helper keyed on `user.pk` | **Wave A4** — the lane keyed by the session `sid` when the request carries one (the lineage id survives rotation), the pk fallback for service-level callers |
| MFA-04 (12-31_1 MED) | re-registering a removed passkey creates a second row with the same `credential_id`; `.get()` then raises `MultipleObjectsReturned` | `webauthn_service.py:512-516` (live-only duplicate probe), `:826-831` (`.get()`); the partial unique index is `WHERE revoked_at IS NULL` | **Wave A5** — the duplicate probe and the lookups see revoked rows; a re-registration revives the existing row |
| MFA-05 (12-31_1 MED) | `MFA_ENABLED` / `MFA_PASSKEY_ADDED` send no out-of-band notice | `security_notification_service.py:99-148` — four `notify_*` kinds, none for a factor ADDED | **Wave A6** — `notify_mfa_enabled` + `notify_passkey_added` on the P211 outbox seam |
| MFA-07 (12-31_1 LOW) | `can_file_gst` is not in the privileged set, so a filing-only custom role files single-factor | **Validated FALSE at source** — `Role.PRIVILEGED_FLAGS` and `mfa_service._holds_privileged_role` both carry `can_file_gst` (since the P150 commit `91092c75`); a filing-only factor-less role meets `MfaEnrolmentRequired` at the filing seam (proven by the A7 pin) | **Closed as a non-finding** — pinned by `test_filing_only_role_is_privileged_p336.py`; the audit's line range was stale |
| MFA-08 (12-31_1 LOW) | the operator-unlock audit row names the TARGET as the actor; an `assert` guards an f-string SQL interpolation | `mfa_unlock_totp_device.py:168-186`; `filing_break_glass_service.py:100-113` | **Wave A8** — `--as-user` + an explicit `raise` |
| AUD-01 (12-31_1 MED, partial) | the passkey `LOGIN` audit row carries no IP / user-agent / path (the password row does) | `webauthn_service.py:1044` vs `views/auth.py:114-124` | **Wave A9** — request context threaded into the passkey login emission (the fail-open doctrine itself stays registered — see §3) |
| REG-01 (12-31_1 HIGH / 12-30_4 M-01 / P335 P237 ruling) | `request_f7` carries neither half of the filing gate; `amend_return` carries only the step-up half | `return_service.py:3710` (`request_f7(org_id, return_id, reason)` — no actor parameter), `:3526` (`require_step_up` only); `views.py:862-866` passes no actor; the web `f7-proposal-dialog.tsx` has no 403 handling | **Wave B1** — the open ruling decided: an F7 request is a statutory submission to IRAS and carries BOTH halves (the `extend_f7_deadline` shape verbatim); the web gains the request lane's step-up prompt |
| GST-01 (12-31_1 HIGH / 12-30_4 M-04 / r4 M-07) | a payment dated before its invoice moves the whole document's tax point — into a FILED period the supply then feeds NO filable return (warn-only) | `payment_service.py:780-788` — the move is unconditional; the warning names the F7 remedy | **Wave B2** — the minimal safe rule: the move NEVER lands a supply in a FILED/AMENDED period (the supply stays declared in its open period; the typed warning keeps naming the F7 remedy). The part-payment apportionment model stays an accounting-owner row (§3) |
| DASH-01 (this wave's baseline) | the dashboard's GST filing alert is SILENT on the due day | measured: `test_f_the_approaching_window_keeps_its_medium_arm` RED on 2026-12-31 alone and in the suite; `dashboard_service.py:692-696` requires `days_remaining > 0` against the CALENDAR due date, the overdue arm reads only `filing_due_date < today` rows — on a month-end `days_remaining == 0` and no arm fires; the P274 comment's premise ("the calendar due date is always ahead of today") is false on the last day of a month | **Wave B4** — the approaching arm covers `0 <= days_remaining <= 14` with a "due today" copy; the date-dependent test re-anchored + a due-today row |
| GST-06 / GST-07 (12-31_1 LOW) | `declare_incidental_exempt` reads then saves with no lock; `pay_return` suppresses `IntegrityError` with no savepoint | `return_service.py:1828-1879`, `:5124-5135` | **Wave B3** |
| IDX-01 (this wave's baseline) | `docs/AUDIT_INDEX.md` says 92 reports; five landed without a regeneration | `test_audit_index_truth_p327.py` ×2 RED at baseline; 12-30_1..4 + 12-31_1 absent from the index | **Wave F1** — `scripts/build_audit_index.py` re-run with the P336 map rows + the two pins re-aimed |
| PRI-01 (12-31_1 MED / 12-30_4 M-03 / 12-30_1 M-01) | "one typed envelope everywhere" — ≥22 hand-rolled two-key error literals still omit `details`; the P335 AST pin only flags `ast.Attribute`-valued dicts | `auth.py:228, 464, 482`, `_same_site.py:144`, `members.py` ×8, `fiscal.py` ×3, `organisations.py` ×2, `peppol/views.py` ×6, `pdpa.py:281`; the pin's filter at `test_p334_followthrough_p335.py:163-167` | **Wave D1** |
| LINT-01 (12-30_4 M-06 / 12-30_1 M-07 / P335 BE L-7) | the P159 atomic-error lint is blind to assigned writes (`row = Model.objects.create(…)`) | `atomic_error_lint_p159.py:149-157` — `_is_write_call` accepts `ast.Expr` only | **Wave D2** — `Assign` / `AnnAssign` / `NamedExpr` + the sweep |
| OPS-02 (12-30_1 M-06 / 12-30_4 M-11) | the demo compactor's Redis sweep opens Redis without the URL password | `compact_demo_substrate.py:536-539` — `redis_lib.Redis(host=…, port=…, db=…)` only | **Wave D3** — `Redis.from_url` |
| POSTURE-01 (12-31_1 DEP-04 / 12-30_4 H-02 / r4 L-04 / P335 "owner ruling") | `config/settings/service.py` runs only the key-length gate and inherits `REQUIRE_FILING_MFA=False` | `service.py:48-55`; `base.py:91`; the E095–E101 family lives in `production.py` only | **Wave D4** — the ruling decided: the service profile (the Docker/script API entrypoint) runs the SAME environment-independent boot checks and defaults filing MFA ON |
| The v1.2.109 rung (P335 §3, r4 S-3/L-08, 12-30_4 L-01/M-05) | `ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT SELECT, INSERT` (future audit tables inherit INSERT); the 1.2.90/1.2.91 fresh-boot rows stamped `STANDALONE-UPGRADE`; the `gst.compute_f5_return` twin's due-date rule (`+ INTERVAL '1 month'`) and RC block (no posting-type filter) | `database_schema.sql:5282-5283`, `:13552`, `:13674`, `:2520`, `:2917-2926` | **Wave C** — the rung lands (header 1.2.108 → 1.2.109) with `scripts/apply_p336_rung.py` |
| GST-02 / GST-08 (12-31_1 MED/LOW) | the FILED→AMENDED trigger arm excludes `filing_declaration` from the row comparison with no containment test; `computed_boxes_snapshot` has no DB-level immutability before FILED | `database_schema.sql:10616-10623` vs `:10645-10661`; `:10603-10665` | **Wave C** — the containment test joins the FILED→AMENDED arm; the pre-FILED snapshot immutability joins the rung (a snapshot may change only in the statement that re-stamps `computed_at`) |
| L-02 (r4 / 12-30_4) | recovery-code regeneration does not exist | `mfa_service.py` — no regenerate seam | **Wave C** — a step-up-gated `POST /auth/mfa/regenerate-recovery-codes/` (revokes the live set, mints eight, notifies, audits `RECOVERY_CODES_REGENERATED`) |
| H-03 (12-30_4) | the current IRAS F5/F7 box layout and the 2027 SCTP reviewer declaration are not modelled | Conflicts with the 2026-12-31_1 GST review's reading (Box 13 = revenue); both rest on secondary sources; the IRAS page body was not retrievable by either | **REGISTERED — tax-owner ruling** (the top statutory dependency). Recommended shape: an effective-dated `form_version` on `gst."return"` so mappings can be versioned without renumbering historical rows — NOT implemented blind |
| H-04 / H-05 (12-30_4) / REG-02 (12-31_1) | InvoiceNow applicability cohorts and the transaction-date clock | unchanged at `coverage_service.py:495-514`; no cohort evaluator | **REGISTERED — tax-owner ruling** |
| H-06 (12-30_4) | apportionment posting failures swallowed at filing; settlement flows post no GL journal | `return_service.py:3193-3212`, `pay_return` 4889-5290 | **REGISTERED — accounting-owner** (the posting matrix); this wave's B2 closes the omission class it can close safely |
| OPS-01 (12-30_2 H-07 / 12-30_4 H-07) | the restore runbook tolerates FK/role errors and cuts over non-atomically | `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md:87, 96-97, 152-158`; `docs/z_sandbox_pg_complete_database_recovery.py:442-478` | **Wave D5** — the replay fails on any unexpected error, the cutover quarantines before it drops |
| M-10 (12-30_4) | coverage totals/staleness iterate every row in Python | `coverage_service.py:1765-1827` | **REGISTERED** (a >100k-document benchmark is the precondition; no such volume exists to measure against) |

Checked and clean this session (not re-litigated): the five 2026-12-28/29
reports' code-level closures (every one present at source — the 2026-12-31_1
reconciliation's 58 RESOLVED-VERIFIED rows); the schema v1.2.108 fresh load
(48/158 on PG 17.12 this session, zero errors); the reload guard; the mobile
navigation's class contract at source (`shell.tsx:256-308, 479, 514, 535` —
the `translate` property in the transition list, `top-16`, `overflow-y-auto`,
the `vh`→`dvh` pair, `inert`); the MFA clean checks and the GST clean checks
of the 2026-12-31_1 report.

## §1 The validated register → waves (execution order)

- **A (authentication & MFA integrity — backend):** A1 the passkey lane's
  TOTP precedence + `factor_add` step-up; A2 the `org_policy` step-up; A3
  the truthful no-credential logout; A4 the sid-keyed re-auth lane; A5 the
  revived passkey row; A6 the factor-added notices; A7 `can_file_gst` in the
  privileged set; A8 the operator-unlock attribution; A9 the passkey LOGIN
  request context.
- **B (GST statutory seams + the dashboard):** B1 the F7 request/amend
  filing-gate parity (+ the web request lane); B2 the tax-point pull-back
  never lands in a filed period; B3 the two lock/savepoint rows; B4 the
  due-today alert arm.
- **C (schema rung v1.2.109):** C1 the audit default-privileges fix; C2 the
  two fresh-boot labels; C3 the SQL twin's due-date rule + RC posting-type
  filter; C4 the FILED→AMENDED containment test; C5 the pre-FILED snapshot
  immutability; C6 recovery-code regeneration; C7 the applier + the drill
  chain + the ledger seed + the header/census pins.
- **D (contract, lint, ops, posture):** D1 one typed envelope everywhere
  (the 22 sites + the pin); D2 the lint's assigned writes; D3 the
  compactor's Redis auth; D4 the service profile's boot gates; D5 the
  restore runbook's zero-tolerance replay + quarantine cutover.
- **E (web):** E1 the F7 request step-up lane + distinct prompt test ids
  (WEB I-3); E2 the mobile navigation re-measured first-hand (the live
  audit, the 13-viewport probe, the Playwright `mobile-nav` project — the
  standing no-Tailwind-v4-bug verdict); E3 the vitest / Playwright config
  review; E4 the dashboard chart's zero-size warning.
- **F (docs / Docker / corpus):** F1 the audit index; F2 this plan +
  `session_677.md`; F3 CHANGELOG 3.157.0 + the version cells + the manifest
  re-pin; F4 DEPLOYMENT.md's fresh-host walk, the API guide, the poster,
  the dev-sandbox skill §3d; F5 the backend Docker family; F6 the z-sandbox
  family; F7 the `.env.example` sweep, the `p336_*` screenshots, the
  worklog, the commit + the SSH-wrapper push.

## §2 Execution status and gates

(RED measured on the pulled tree before each fix; GREEN after; every pin
mutation-checked — the gate removed in turn must turn its own row RED)

- **A1 — CLOSED (TDD, RED 7/9 → GREEN 14/14).** `factor_add` /
  `org_policy` registered in both scope sets; `begin_registration` /
  `finish_registration` gated by `require_factor_add_window` (the view
  threads `actor_sid`); the three passkey LOGIN entry points refuse a
  confirmed-TOTP user with the typed `mfa_required` (the passwordless
  BEGIN stays state-blind). **Two finds of the blast-radius run, both
  closed in-wave:** (1) the first GREEN deadlocked every PRIVILEGED
  factor-less actor out of the passkey — `require_step_up` runs the P150
  enrolment gate for a factor-less actor, whose remedy IS the enrolment
  route; the exemption now lives in the central seam (`factor_add`
  binds only a factor-HOLDING actor) and is pinned; (2) the symmetric
  half — the TOTP enrolment pair (`begin_enrollment` /
  `confirm_enrollment`) was password-only too, and post-A1 a TOTP device
  added to a passkey-only account takes over its login lane; the pair
  now carries the same gate (after the `mfa_already_enabled` word —
  a confirmed device is a refusal before any write) with `sid` threaded
  from the view. Corpus re-aims (old-contract fixtures that added a
  factor to a factor-holding actor with no window): p139 ×3, p157 (via
  the deadlock fix), p179, p198 (the live-set ladder), p230 (via the
  deadlock fix). Mutants killed: 6/6.
- **A2 — CLOSED (RED 5/8 → GREEN 8/8).** `OrganisationPolicyPutView`
  gates EVERY key with `org_policy` (stamped scope, lineage-bound); the
  p157 stamping row re-aimed (the writer holds a factor + window; a
  second factor-less Owner is the stamped member). Mutant killed.
- **A3 — CLOSED (RED 5/7 → GREEN 7/7).** `auth_service.revoke_lineage`
  + the view's else-branch: a credential-less logout writes the P251
  fence row for the access token's `sid`, then the truthful success.
  The first RED run exposed a fixture confound (the login response sets
  the refresh cookie on the shared client — four rows passed before any
  change); the logout now posts from a cookie-free client. The P194
  split pin re-aimed with a foreign-lineage body token (the doctrine
  intact) + the caller's own lineage refused `refresh_revoked`. Mutant
  kills 3 rows.
- **A4 — CLOSED (RED 7/9 → GREEN 9/9; the re-auth family 79/79).** The
  lane is keyed by the calling lineage (`reauth:failures:sid:{sid}`) —
  a stolen session's lock never reaches the real user's other sessions;
  the pk-keyed lane stays byte-identical as the sid-less fallback (the
  p334/p335/p147/p140 pins hold); `change_password` gains `sid` (the
  view threads it) — the seam that ends an intrusion stays reachable
  while the stolen session is locked out. Mutant kills 7 rows.
- **A5 — CLOSED (RED 3/4 → GREEN 4/4; the WebAuthn family 1031/1031).**
  Re-registering a REMOVED credential revives its row (one row per
  credential per user); the assertion lookup prefers the live row. The
  SQL twin (`core.claim_webauthn_credential` reads by bare
  `credential_id`) joins the v1.2.109 rung. Mutants kill 2 rows.
- **A6 — rides the v1.2.109 rung** (the outbox `kind` CHECK must widen
  before the two notices can land).
- **A7 — CLOSED as a non-finding** (see §0): the pin
  `test_filing_only_role_is_privileged_p336.py` (2/2).
- **A8 — CLOSED (RED 3/4 → GREEN 4/4).** `--as-user` records the
  operator (`actor` / `actor_user_id` / `actor_email`) beside the row's
  subject; without it the row is marked `unattributed`. The schema's own
  law held: `audit.append_event` refuses an auth-shape row whose
  `entity_id` differs from `user_id` (the first GREEN run's
  `InsufficientPrivilege`), so the subject stays the unlocked account.
  The break-glass sweeper's `assert` is an explicit `TypeError`.
- **A9 — CLOSED (RED 2/3 → GREEN 3/3).** `finish_assertion(
  request_context=…)` → the passkey LOGIN row carries ip / user-agent /
  path (the view supplies it from `request.META`). Mutant kills 2 rows.
- **B1 — CLOSED (RED 5/6 → GREEN 6/6; the 32 F7/amend files 228/228).**
  `request_f7(actor_id, actor_sid)` carries the `filing` step-up + the
  strict `REQUIRE_FILING_MFA` refusal (the `extend_f7_deadline` shape);
  `amend_return` gains the strict half; the view threads the actor.
  Both halves mutation-killed. The web request lane's step-up prompt
  (E1) is NOT done this wave — registered below.
- **B2 — corrected disposition, no change.** The audit's "warn-only"
  premise predates P134: an UNACKNOWLEDGED crossing into a FILED/AMENDED
  period is the typed 409 `TaxPointFiledPeriodAckRequired` that rolls the
  whole allocation back (`test_filed_period_ack_p134.py` 20/20 by
  execution); an ACKNOWLEDGED crossing keeps the statutory (payment) date
  by the owner's registered P133 §4 design call. Registered (product):
  an "F7 owed" indicator for acknowledged crossings.
- **B3 — CLOSED (RED 4/4 → GREEN 4/4; 159 siblings).** The declaration
  locks its row inside one atomic block; the pay seam's suppressed
  `IntegrityError` rides its own savepoint.
- **B4 — CLOSED (RED 1/3 → GREEN 3/3; the reporting tree 42/42).** The
  due day is its own HIGH alert; the P274 row re-anchored to a frozen
  clock.
- **C — the v1.2.109 rung LANDED** (`scripts/apply_p336_rung.py`, applied
  to both live databases rc=0; the gate `test_p336_schema_rung_p336.py`
  6/6): the outbox kind CHECK widening, the audit default-privilege
  REVOKE, the FILED→AMENDED append-only arm, the live-first credential
  claim, the compute-snapshot immutability trigger, the 1.2.90/1.2.91
  ledger labels, the 1.2.109 ledger seed; the header bumped to 1.2.109.
  **Carried, not done:** C3 (the `compute_f5_return` SQL twin's due-date
  rule + RC filter — a large function body, deferred for a dedicated
  rehearsal), C6 (recovery-code regeneration endpoint), A6's Python half
  (the two notices + templates + call sites — the CHECK widening landed
  first so they need no further schema change). A whole-file fresh-load
  rehearsal on an empty database was NOT re-run after the rung (the
  populated-database guard requires an explicit reload); the rung was
  applied to the two live databases and gated there.
- **D1–D5, E1, E4 — NOT DONE this wave** (the step budget closed): the
  typed-envelope sweep (22 sites + the AST pin), the P159 lint's assigned
  writes, the compactor's Redis `from_url`, the `service.py` boot gates,
  the restore runbook's zero-tolerance replay, the web F7-request
  step-up lane. Each stays in §0 with its validated site line.
- **Full-suite checkpoints:** after A1 (the `tests`-scoped run) 10
  failed / 5336 passed — the three "latest plan" corpus pins (the P336
  plan file landed before the F3 version cells), DASH-01, IDX-01 ×2
  (owned below), plus this wave's own hygiene (ruff, the mypy tests
  ratchet, the p179 fixture) — all closed in-wave. The canonical bare
  invocation collects 5764 (= 5750 + this wave's new rows); the
  `tests`-scoped form misses the 418 per-app tests under
  `apps/*/tests/` + `common/tests/`.

### Continuation dispositions (session 677, later the same day)

| Item | Disposition | Evidence |
|---|---|---|
| D1 typed envelope everywhere | **DONE** — 24 sites + the 7 in `views/auth.py`; the AST pin widened (assigned shapes, `**payload`, `common/`/`config/`); exemption set empty | `test_p334_followthrough_p335.py`, `test_typed_envelope_details_p336.py` |
| D2 atomic-error lint assigned writes | **DONE** — `Assign`/`AnnAssign`/`NamedExpr` write calls read inside the walk; 47 service modules clean | `test_atomic_request_typed_error_rule_p159.py` |
| D3 compactor Redis credentials | **DONE** — sweep endpoints from `REDIS_URL`, credentials percent-decoded; `rediss://` still not handled (registered) | the compactor's test rows; a live `requirepass` Redis check |
| D4 service-profile boot gates | **DONE** — eight gates shared through `config/settings/boot_gates.py`; `REQUIRE_FILING_MFA` default True under service; the contained stack declares `WEBAUTHN_CONTAINED_LOOPBACK` (E099 → visible `W099` for the loopback pair only) | `test_service_profile_boot_gates_p336.py` (22 rows), the compose truth gate |
| D5 restore cutover quarantine | **DONE** — rename-not-drop, zero census, drop after the external health check | `test_restore_quarantine_cutover_p336.py`, the P330/P333 re-aims |
| A6 factor-added notices | **DONE** — `mfa_enabled` + `passkey_added` notices | `test_factor_added_notifications_p336.py` |
| C6 recovery-code regeneration | **DONE** — `POST /api/v1/auth/mfa/regenerate-recovery-codes/`, scope `recovery_codes`; the audit word reuses `RECOVERY_CODE_USED` with a `regenerated` marker (no schema word exists — registered) | `test_recovery_code_regeneration_p336.py` |
| E1 web F7 request lane + drawer focus | **DONE** (commit `9eeae455`) | `f7-request-step-up-p336.test.tsx`, `shell-mobile-nav.test.tsx`, the two Playwright rows |
| C3 `compute_f5_return` SQL twin | REGISTERED | — |
| F7-owed indicator | REGISTERED (product) | — |

## §3 Standing rows (unchanged unless re-classified above)

- **Tax-owner rulings:** the current IRAS F5/F7/F8 form layout + the 2027
  SCTP declaration (H-03 — the effective-dated `form_version` design is the
  recommended shape); the InvoiceNow applicability cohorts and the
  transaction-date clock (H-04/H-05).
- **Accounting-owner rulings:** the part-payment tax-point model (GST-01's
  remainder); the filed-GL/settlement posting matrix (H-06); Boxes 11/12 as
  Box-8 terms (rejected under current IRAS by 12-30_4 — not a defect).
- **Owner-side (the intentional dev/demo mirror — out of this wave's
  scope by instruction):** the published signing key, the DEBUG/dev-server
  posture, the health-detail knobs, the cookie `Secure` flag, the demo
  credential, the demo-litter organisations/sessions, branch protection,
  the historical credential incident.
- **The audit fail-open doctrine (AUD-01's remainder):** `MFA_STEP_UP`,
  `MFA_DEVICE_LOCKED`, `RECOVERY_CODE_USED` stay on the fail-open leg by the
  P184 doctrine (a security-ceremony availability trade); `emit_failed` is
  the observable.
- **Registered, unchanged:** the re-auth lane's cache dependency; the
  per-org step-up window (schema); the pre-P330 coverage-row migration
  (M-09); the coverage totals at scale (M-10); the v1.2.89 history replay
  (M-07); the drawer's safe-area inset (an iOS run); the Cloudflare beacon;
  pillow; the sub-S$5 no-action attestation (L-06); the break-glass
  detective-only posture (INFO-02 of 12-31_1).
