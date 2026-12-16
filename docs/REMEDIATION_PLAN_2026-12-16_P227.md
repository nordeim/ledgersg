# REMEDIATION PLAN — P227 — 2026-12-16 (session 459)

## The post-P226 fresh-eyes audit wave — the fresh-load seal clobber (the ladder-ordering class, CRITICAL) + the txid re-stamp hole + the twin's dead OOS arm + the dropped report rows

The head: `9844dce3` (the owner's session-log commit on top of the
P226 push `1f2d3ab7`; the codebase unchanged since). The environment
was the FULL-SURVIVAL recycle shape (the whole stack up: PG 17 with
the v1.2.69 rung applied, Redis, the venv, node_modules +
chromium-1208, the :8000/:8001/:3000 trio — the §1 survey + the §8
readiness probe alone, zero rebuild). The baseline re-verified BEFORE
any change: **pytest 3911/3911 · vitest 1314/1314 · tsc 0 · eslint 0
· ruff ×2 0 · rls_smoke 17/17 · mobile-nav 7/7 LIVE via the repo's
own e2e:full runner — the FIFTEENTH consecutive proof, NO TailwindCSS
v4 bug** (the mobile navigation menu works as expected; the standing
verdict holds) · the census pair 141 policies on both DBs (the 42
domain tables + the documented 14-table framework residue) · 0
PUBLIC-EXECUTE definers · the v1.2.69 rung objects verified on both
live DBs.

## This session's own audit (the mandated fresh-eyes pass over the recent changes)

Three legs, all read-only against the unfixed tree: the schema-rung
review (2-a), the Python-rows review (2-b), and the three-report
closure validation (2-c — every P226-closed row re-verified present
at source/on the live DBs, 12/12). The findings below are the
validated material for THIS wave. The dev/demo posture family stays
IGNORED per the owner's standing instruction (the z_sandbox tunnel
mirrors are intentional; untouched).

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| V1 | **A fresh full-file load lands the v1.2.68 CLOCK seal, not the v1.2.69 txid seal** — the changelog ladder is newest-first, so on a fresh top-to-bottom `psql -f database_schema.sql` load the OLDER v1.2.68 rung's `CREATE OR REPLACE FUNCTION journal.seal_line_insert()` executes LAST and wins (`database_schema.sql:8660` vs `:8765`). Reproduced empirically on a scratch DB: exit 0, census 42/141, 0 PUBLIC-EXECUTE definers — and `pg_get_functiondef` returns the clock body (the N4 interleaving + N5 future-`posted_at` bypasses the rung claims to close). Every fresh deployment (DEPLOYMENT §7's quick path), every fresh Docker volume, and the next z-sandbox refresh (which MUST wipe volumes per the P226 brief) ships the DEFEATED seal with every countable gate green | **Critical** | CONFIRMED at source + scratch-load reproduction (the P226 fresh-load validation checked exit code + census + the definer probe — never the seal BODY) | Schema fix (S1) + gates (G1) + the Docker probes (D1) |
| V2 | `journal.entry.posting_txid` is app-role-mutable — the `prevent_mutation` guard list (`database_schema.sql:3221-3232`) omits it, so an app-role actor can `UPDATE journal.entry SET posting_txid = txid_current()` and insert lines in the SAME transaction: the seal passes. The v1.2.68 clock seal guarded `posted_at` (a clock the actor cannot move); the txid seal's own identity column is re-stampable — a tamper-resistance regression vs the seal it replaced | Medium | CONFIRMED at source (the rung comment "posting_txid is not a statutory column" documents the omission as deliberate for the backfill — but the backfill needs only the NULL→sentinel arm, not full mutability) | Schema fix (S2) + gate (G2) |
| V3 | The `gst.compute_f5_return` SQL twin's box-13 OOS subtraction is DEAD CODE — `v_box13_gl_variance := v_box13 − v_box13_document_basis − v_box13_out_of_scope` (`database_schema.sql:2520`) executes while `v_box13_out_of_scope` is still its `:= 0` initializer; the OOS `SELECT INTO` runs AFTER (`:2527-2546`) and the variable is never read again. The twin stores the stale variance in `gst.return` — the exact LSG10-L03 false positive P226 set out to kill, still live on the twin side. The p148 alignment gate PINS the divergence: the twin row for SR 100 + OS 50 asserts variance `50.0000` while the p226 Python gate asserts `0.00` for the same shape — two green, contradictory pins | Medium | CONFIRMED at source + the live dev DB function body + both green contradictory test pins | Schema fix (S3) + the p148 pin flip (G3) |
| V4 | Twin/Python OOS predicate drift — the twin requires `tc.is_output = TRUE` (`:2541`); Python's arm is the document-side shape (`side == "SALES"` + `supply_box IS NULL`, no `is_output` filter — `calculation_service.py:415/431`). A SALES line mis-coded with an input-side code (TX/IM/…, all `f5_supply_box IS NULL` + `is_output FALSE`) counts as OOS in Python but not the twin: the two variance figures diverge by that amount | Low | CONFIRMED at source + the live catalogue (every non-OS NULL-supply-box code is input-side) | Schema fix (S3b) + gate (G3) |
| V5 | The router's CORE org-scoped include still swallows ImportError silently (`config/urls.py:300-308` — `except ImportError: logger.exception(...)`, no re-raise, no tolerant-profile check) and the route census skips the core `""` prefix (`test_router_boot_honesty_p226.py:46-58`). If `apps.core.urls` imports but loses `org_scoped_urlpatterns`, the whole core org-scoped API (org-detail/settings/policies/members/pdpa/audit-log/fiscal) unmounts while `/health/` stays green — the residual of the exact silent-partial-outage class LSG10-L05 targeted | Medium | CONFIRMED at source | Python fix (P1) + gate (G4) |
| V6 | The dashboard "GST Filing Approaching" alert is mathematically unreachable — it keys off the CURRENT prescribed period's due date (`dashboard_service.py:466`, `0 < days_remaining <= 14`), and the current period's due date is always ≥ 28 days out (exhaustive sweep 2025-2028, every frequency/offset shape). The pre-P226 shape also never fired (constant day-30). The alert should key off the last ENDED period's due date — the filing actually upcoming | Low | CONFIRMED by exhaustive sweep (min 28 days: Jan-31 monthly → Feb-28 due) | Python fix (P2) + gate (G5) |
| V7 | SEMI_ANNUAL is storable via the settings PATCH (`organisation.py:459-462`) but `create_return_periods` refuses it with the typed `filing_frequency_conflict` (the P201 legacy doctrine) and `current_prescribed_period` silently degrades it to calendar quarters — an org can be POSTed into a state the system treats as legacy/unknown | Low | CONFIRMED at source; no live org uses it (5 MONTHLY / 1 QUARTERLY) | Python fix (P3) + gate (G6) — the WRITE surface drops the value; the DB CHECK stays permissive for pre-existing legacy rows (the P201 doctrine documented) |
| V8 | `box13_out_of_scope` never reaches an API consumer — it rides the compute payload only; `gst.return` has no such column and `GSTReturnDetailSerializer` exposes basis + variance only (`serializers.py:820-827`). A filer seeing GL 110 / basis 100 / variance 0.00 has no visibility into the 10.00 OOS that explained it — the "disclosed reconciling item" is one layer short of the consumer | Low | CONFIRMED at source | Python fix (P4) + gate (G7) — derived from stored values (`box13 − basis − variance`), no schema change |
| V9 | The tax-code statutory-refusal messages advertise remedies the API blocks — "IRAS rates and F5 box mappings change by new effective-dated rows" (the duplicate-code guard refuses a second band for the same (org, code), `tax_code_service.py:265`) and "create an organisation-specific tax code to shadow it (same code…)" (the reserved-code guard refuses every system code, `:259`). An operator with a wrong-rate custom code has NO self-service remedy the messages point at | Low | CONFIRMED at source | Python fix (P5) + gate (G8) — honest text, no behavior change |
| V10 | **R3 LSG9-L01 — the access token survives its TTL after the MFA arm** (arming revokes refresh tokens but not outstanding access tokens; fix = shorter TTL or `sid` revocation at the resource layer) — DROPPED by the P226 triage (not closed, not IGNORED, not registered). `CORSJWTAuthentication` is stock SimpleJWT (signature+expiry only); no `sid` validation exists | Low | CONFIRMED open at source by this session's closure audit (2-c) | REGISTER — the four-eyes/privileged-MFA family (PR-23), the explicit disposition (a session-design row, its own wave) |
| V11 | **R2 LSG10-I02 — stored-HTML payload output-encoding tests** — DROPPED by the P226 triage. The renderers are structurally safe (Django `render_to_string` autoescape; zero `autoescape off`/`|safe` in the invoice/quote/email templates) but nothing PINS it | Info | CONFIRMED at source (no XSS/output-encoding test exists) | Gate (G9) — the escape-assertion rows close it with evidence |
| V12 | **R3 LSG9-L03 — `chk_box18_net`/`chk_box20_total` naming overstates protection** — DROPPED by the P226 triage. The explanatory schema comment (`database_schema.sql:870-875`) PRE-DATES P226 (P206 already validated "no rung needed": the all-zero escape arm is the documented intent) | Low | CONFIRMED already-documented | CLOSED as already-satisfied (this plan's disposition note — the standing "documented" posture) |
| V13 | The P226 plan's F12 row was reported to cite "R2 LSG10-M06" where it means **LSG10-L06** (M06 is the dashboard row F4) | Info | NOT CONFIRMED at source — the plan's F12 row (line 45) already reads "R2 LSG10-L06"; the closure audit's report was inaccurate on this point (the F4 row's "LSG10-M06" citation is correct — M06 IS the dashboard finding) | No fix needed (this row's own disposition) |

## The standing register after this wave (unchanged + the V10 addition)

The four statutory redesigns (F7 supersession, F8 creation route,
payment reconciliation, UEN claim-verification) + the
filing-governance defaults + the GitHub branch-protection owner
action stay REGISTERED; **V10 (the access-token TTL / `sid`
revocation row) joins the four-eyes/privileged-MFA family (PR-23)**
— the P226 triage's silent drop corrected with an explicit
disposition. The dev/demo posture family stays IGNORED per the
owner's standing instruction.

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B)

### Schema rung v1.2.70 (the §13 ladder discipline: the edits land at the schema file, the changed function bodies re-applied to BOTH live DBs, the census HOLDS — function bodies and a historical-block edit are not policies)

- **(S1) The fresh-load seal clobber (V1):** the v1.2.68 rung block
  LOSES its `CREATE OR REPLACE FUNCTION journal.seal_line_insert()`
  + `DROP TRIGGER IF EXISTS`/`CREATE TRIGGER` DDL (the canonical
  definition lives in the v1.2.69 block ALONE — the constraint
  blocks stay untouched). The block gains the ladder-ordering
  lesson comment: an older rung must never define an object a newer
  rung rewrites — on the newest-first ladder the older body executes
  last and wins. Live DBs: no action (they already carry the txid
  seal via the incremental path); the fix is the FRESH-LOAD truth.
- **(S2) The posting_txid immutability guard (V2):** the base §11c
  `journal.prevent_mutation` gains the guard arm — a NON-NULL
  `posting_txid` may never change
  (`OLD.posting_txid IS NOT NULL AND OLD.posting_txid IS DISTINCT
  FROM NEW.posting_txid` → the immutability exception). The
  NULL-allowance arm keeps the v1.2.69 backfill (NULL→sentinel 0)
  legal on fresh loads — verified: the ONLY `UPDATE journal.entry`
  in the entire file is the backfill (line 8646), which runs after
  the column exists (8644); no statement between the trigger's
  creation (3267) and the column-add fires it. On live (v1.2.69)
  DBs every row is non-NULL → the full guard.
- **(S3) The twin's OOS ordering (V3) + the predicate alignment
  (V4):** the base `gst.compute_f5_return` — the OOS `SELECT INTO`
  moves ABOVE the variance assignment (the variance reads the
  populated figure), and the `tc.is_output = TRUE` filter DROPS from
  the OOS sum (the Python document-side definition is the one truth:
  SALES-side + `f5_supply_box IS NULL`, whatever the code's
  direction — a mis-coded input-tax sales line is a reconciling item
  on BOTH sides alike).
- **(S4) The version discipline:** the schema header + END banner
  bump v1.2.69 → v1.2.70; a v1.2.70 changelog block documents the
  wave; DEPLOYMENT §13 gains the ladder row (re-apply the §11c
  prevent_mutation body + the compute_f5_return body on BOTH
  databases — the extract-and-apply twin precedent; the v1.2.68
  block edit is file-order only); the version-pin sweep re-aims the
  p-family pins. Census: HOLDS 42/141.

### Python fixes

- **(P1) The router core seam (V5):** the core org-scoped include
  converts to the `_include_org_module` semantics — ERROR log +
  re-raise outside tests, tolerant + ERROR log inside
  (`URLCONF_TOLERANT_IMPORTS`); the from-import of
  `org_scoped_urlpatterns` rides the same seam; the census gate pins
  the core `""` prefix alongside the seven module prefixes.
- **(P2) The filing-deadline alert truth (V6):** a pure helper
  `last_ended_prescribed_period(frequency, offset, today)` in
  `return_service` (the most recent prescribed period whose end date
  is before today — the same anchor arithmetic, shifted back one
  period); the dashboard's alert block re-keys to ITS due date (the
  filing actually upcoming). The current-period card (P226's own
  fix) is untouched — its rows stay green.
- **(P3) The settings vocabulary (V7):** the settings PATCH's
  `gst_filing_frequency` ChoiceField drops `semi_annual`/
  `SEMI_ANNUAL` — new writes refuse with the choice error naming the
  allowed values. The DB CHECK stays permissive (pre-existing legacy
  rows keep the P201 typed-conflict doctrine; the model's legacy
  label entries stay for reads).
- **(P4) The OOS disclosure (V8):** `GSTReturnDetailSerializer`
  derives `box13_out_of_scope = box13 − box13_document_basis −
  box13_gl_variance` (from stored values — the identity the Python
  compute wrote; no schema change) and the Box-13 review-note site
  names the OOS figure when it is non-zero (the variance-0 +
  OOS-nonzero shape gets its own explanation line).
- **(P5) The honest remedy texts (V9):** the statutory-refusal and
  system-row messages re-aimed — no more advertising the blocked
  new-effective-dated-row and shadow-code paths; the text names the
  real remedy (the operator escalates through the catalogue
  process; name/description/is_active stay the editable family).

### Test/runner/Docker fixes

- **(D1) The seal-body probes (V1's fresh-load detectors):** the
  backend Docker initdb chain (`docker-initdb/02-test-db.sh`) and
  the health contract (`tests/check_docker_health.py`) gain the
  seal-body probe alongside the P226 definer-hygiene probe — the
  loaded/running function definition MUST contain `posting_txid`
  (the txid seal); the clock body fails the probe.

## The gate modules (Leg A — RED first, then GREEN)

1. `tests/security/test_schema_ladder_order_p227.py` — (a) the
   seal's LAST file-order definition is the txid body (parses the
   schema file; catches the clobber class deterministically);
   (b) the LIVE test-DB function body carries `posting_txid`
   (catches it in every fresh-load environment); (c) the
   duplicate-definition census: every function defined multiple
   times in the file has its last definition on the newest rung's
   side (the `prevent_mutation`/`compute_f5_return` single-census
   rows).
2. `tests/security/test_posting_txid_immutability_p227.py` — the
   app-role `UPDATE journal.entry SET posting_txid = txid_current()`
   raises the immutability exception; the untouched statutory
   columns still refuse; the legitimate reversal transition still
   passes; a no-op UPDATE (posting_txid unchanged) passes.
3. `tests/invariants/test_twin_alignment_p148.py` (the pin flip +
   new rows) — the SR 100 + OS 50 twin variance pin flips
   `50.0000` → `0.0000` (the OOS is the explained reconciling item
   on BOTH sides now); a pure-OS twin row (variance 0); the
   mis-coded input-line row (twin OOS == Python OOS — the
   `is_output` alignment).
4. `tests/core/test_router_boot_honesty_p227.py` — the core `""`
   prefix census pin + the core-seam arms (tolerant profile logs +
   skips; the default profile re-raises).
5. `tests/reporting/test_dashboard_filing_alert_p227.py` — a
   MONTHLY org within 14 days of the last-ended period's due date
   produces the alert; beyond 14 days none; the staggered-QUARTERLY
   shape (Dec-Feb org, the P111 anchor); the current-period card
   rows (p226) stay green.
6. `tests/core/test_settings_semi_annual_refusal_p227.py` — the
   settings PATCH `semi_annual` → 400 naming the allowed values;
   MONTHLY/QUARTERLY still PATCH; the P201 legacy row (a direct-DB
   semi_annual org) keeps the typed `filing_frequency_conflict`.
7. `tests/gst/test_return_detail_oos_disclosure_p227.py` — the
   detail payload carries `box13_out_of_scope` (derived: GL 110 /
   basis 100 / variance 0 → OOS 10.00); the review note names the
   OOS figure when non-zero; the zero-OOS shape carries no OOS
   noise.
8. `tests/gst/test_tax_code_message_remedies_p227.py` — the
   statutory-refusal message carries no blocked-remedy
   advertisement (no "effective-dated rows"/"shadow" for the
   blocked paths); the editable family is named.
9. `tests/invoicing/test_pdf_output_encoding_p227.py` — the
   rendered invoice/quote/email HTML escapes a hostile
   `&lt;script&gt;` contact name (autoescape pinned; the R2 I02
   close).

## The verification matrix (the wave's Definition of Done)

pytest (new total = 3911 + the P227 rows) · vitest 1314/1314 · tsc 0
· eslint 0 · ruff ×2 0 · rls_smoke 17/17 · mobile-nav 7/7 live
(re-proven BEFORE the rung lands — the standing order) · the census
HOLDS 42/141 on both live DBs · the changed function bodies applied
to BOTH live DBs · **the fresh scratch load: exit 0, census 42/141,
0 PUBLIC-EXECUTE definers, AND the seal body IS the txid version**
(the new probe — the P226 validation's blind spot closed) · the
corpus family green (the badge/manifest re-aim via the p227 bump
script) · the screenshots set refreshed under `docs/screenshots/`
(the session-459 set) · the `.env.example` zero-drift check · the
docs batch (CHANGELOG, this plan's execution record, session_459,
worklog, the API guide note, the poster, DEPLOYMENT §13's ladder
row, the sandbox SKILL convention 13, the README/AGENTS/PAD/CLAUDE
headers) · commit + the SSH-wrapper push, main only.

## The decision register (the open questions, decided)

- **The v1.2.68 block edit (S1) vs append-only history:** the §13
  ladder discipline is honored — the fix is the fresh-load TRUTH
  (the file IS the fresh-load source); an append-only reading would
  leave every fresh deployment shipping the defeated seal. The
  block edit keeps the constraint DDL (history intact) and moves
  only the function/trigger definition to its canonical home (the
  v1.2.69 block), with the lesson comment. The house precedent: the
  P224 plan heading's 42/144 typo was corrected historically.
- **The NULL-allowance arm (S2) vs a full guard:** a bare
  `OLD.posting_txid IS DISTINCT FROM NEW.posting_txid` guard would
  break the fresh-load backfill (NULL→0 fires the trigger). The
  `OLD.posting_txid IS NOT NULL AND …` shape blocks every re-stamp
  that matters (live rows are non-NULL post-rung) while keeping the
  one-time backfill legal — the minimal safe guard.
- **The is_output alignment direction (S3b):** Python's
  document-side definition is the one truth (the P226 Python gate
  pins it; the mis-coded line is a reconciling item whatever the
  code's direction). The twin drops the filter rather than Python
  gaining one — one basis, one truth.
- **The semi_annual posture (P3) vs a CHECK swap:** a DB CHECK
  tightening would break the P201 legacy doctrine (its own gate
  writes a semi_annual row directly to test the typed conflict).
  The write-surface refusal (the settings ChoiceField) closes the
  inconsistency for every NEW write; legacy rows keep the
  documented typed-refusal path. No schema change.
- **The OOS disclosure shape (P4):** derived from stored values
  (`box13 − basis − variance` — the identity the Python compute
  wrote), NOT a new DB column: the disclosure rides the existing
  payload, zero schema impact, and stays truthful because the
  stored variance is the Python compute's own value.

---

## The execution record (session 459 — the plan validated, then executed)

**Leg A (the gates, RED first):** the nine gate modules written and
proven RED on the unfixed tree for the right reasons — the seal
carried TWO definitions in file order (the last one the clock body),
the live-body control row GREEN (the test DB's incremental path had
the txid seal — the fresh-load detector's complement), the app-role
re-stamp succeeded (no exception), the p148 twin rows read the stale
50.0000 / diverged on the mis-coded line, the router's core seam
swallowed, `last_ended_prescribed_period` did not exist (the alert
rows unreachable), the settings PATCH accepted semi_annual (200),
the detail payload carried no OOS key, and the refusal messages
advertised the dead-end remedies. The controls (the noop update, the
ORM-path header guard, the served-frequency PATCH, the P201 legacy
row, the p148 six other pins, the output-encoding structural pins)
stayed GREEN on the unfixed tree — the regression guards pinned.

**Leg B (the rung, v1.2.70):** the base §11c prevent_mutation gained
the posting_txid guard (the NULL-allowance arm — verified: the ONLY
`UPDATE journal.entry` in the entire schema file is the v1.2.69
backfill, which runs after the column exists), the base
compute_f5_return's OOS SELECT INTO moved above the variance
assignment + the `tc.is_output` filter dropped (the Python
document-side definition, one truth), the v1.2.68 rung block's
seal_line_insert + trigger DDL REMOVED (the canonical definition
lives in the v1.2.69 block alone — the ladder-ordering lesson), the
version header + END banner bumped, the v1.2.70 changelog block
documented, and BOTH live databases re-applied (the extract-and-
apply twin precedent — `scripts/apply_p227_bodies.py`, verified by
body probes on both DBs).

**Leg B (the Python rows):** the router's core org-scoped include
rides the loud/tolerant seam (`_load_core_org_patterns` — ERROR log
+ re-raise outside tests, tolerant inside) + the census pins the
core `""` prefix; `GSTReturnService.last_ended_prescribed_period`
(the current-period anchor shifted back one period — the same
arithmetic, the filing-upcoming direction) + the dashboard alert
re-keyed to it (the current-period CARD untouched) + the `today`
testable anchor threaded through `get_dashboard_data` /
`generate_compliance_alerts` (the p226 alert row re-aimed in-step);
the settings vocabulary dropped semi_annual (the DB CHECK stays
permissive — the P201 legacy doctrine, its own gate row proves it);
the detail read's apportionment block derives `box13_out_of_scope`
from the stored identity + the review-note line names it; the
tax-code messages re-aimed to honest remedies.

**The fallout re-aimed in-step:** the p148 pin flips (the SR100+OS50
twin variance 50.0000 → 0.0000 + the pure-OS + mis-coded rows); the
version-pin sweep (the live header/banner pins, 34 files + the
changelog-newest pins p107/p103 + the p110 docker pin + the p148
in-step row); the p187 quantize census re-pinned 79 → 80 (the row's
own instruction); the p108/p109 fixtures gained the honest
`box13_document_basis` a REAL computed return carries (the compute
always writes basis + variance together — the basis-unset synthetic
shape never occurs in production, and the P227 derived-OOS identity
reads it); the p207 guide-note window widened 10000 → 12000 (the
measured in-step convention); the corpus bump
`scripts/bump_status_corpus_p227.py` (badge 5311 → 5347, backend
3911 → 3947, every pinned surface); the poster (P227, v1.2.70, tile
5,347, the links re-aimed); the Docker contracts (the seal-body
probe in `02-test-db.sh` + `check_docker_health.py`, the orchestrator
v2.14.0); the Hostinger skill's figures (the p110 arithmetic's
honest denominator); the P226 mirror brief amended (the P227
addendum).

**The verification matrix, executed:** pytest **3947/3947** (3911 +
36, the honest arithmetic confirmed by the clean full run) · vitest
1314/1314 (the web tree untouched this wave) · tsc 0 · eslint 0 ·
ruff ×2 0 · rls_smoke 17/17 (re-proven AFTER the twin body change —
the smoke's F5 compute step exercises it) · e2e **86/86** via the
repo's own e2e:full runner (the mobile-nav family included — the
FIFTEENTH consecutive live proof, NO TailwindCSS v4 bug, re-proven
on the remediated tree) · the census HOLDS 42/141 on both live DBs ·
**the fresh scratch load: exit 0, tables 42 / policies 141 / 0
PUBLIC-EXECUTE definers / the seal body IS the txid version
(posting_txid present, xact_start absent) / the guard present / no
NULL posting_txid** (`scripts/p227_scratch_load_check.sh` — the
P226 validation's blind spot closed) · the `.env.example` zero-drift
check: exact key parity on both template/live pairs (the root file
is the documentation index, no keys by design) · the session-459
screenshot set 2734-2743 (all 10 pixel-verified non-blank and
pairwise distinct — the reports frame rides the Balance Sheet tab,
the trial-balance duplicate class caught by the pixel check and
re-captured).

**The standing register after this wave:** the four statutory
redesigns (F7 supersession, F8 creation route, payment
reconciliation, UEN claim-verification) + the filing-governance
defaults + the GitHub branch-protection owner action + **V10 (the
access-token TTL / `sid` revocation row — the P226 triage's silent
drop, now explicit)** stay REGISTERED; the dev/demo posture family
stays IGNORED per the owner's standing instruction. V12 closed as
already-documented; V11 closed by the G9 pins; V13 resolved as a
false alarm (the plan text already carried the correct ID).
