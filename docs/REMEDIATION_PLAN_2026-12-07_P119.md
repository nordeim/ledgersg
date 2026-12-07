# Remediation Plan — P119: the statutory-record DB-immutability layer
# + the Peppol-identity reconciliation + the UTC-date/production-assert/
# lazy-import fixes + the Docker cloud-ergonomics batch

> **Date:** 2026-12-07 · **Sprint:** P119 · **Session:** 261
> **Source registers:** audit 1
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_1.md`) and
> audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_2.md`),
> findings re-validated against the **P118-remediated** codebase BEFORE
> this plan was written (HEAD `3c7a2ea4`, upstream of `f94345db` —
> the audited commit — plus the session-log/summary commits).
>
> **Baseline reproduced before any change (this session, on the
> full-wipe rebuilt sandbox):** backend **1961 ×2** (87.75s / 47.30s)
> · vitest **920/920** · tsc **0** · mobile-nav **17/17 — the 64th
> consecutive verdict: NO TailwindCSS v4 bug** · the translate probe
> PASS (the slide interpolates; `translate` in transitionProperty;
> Escape closes) · the stack live (PG 17 :5432 both DBs at 35
> objects / 117 policies, Redis PONG, backend :8000 health 200 +
> demo login 200, web :3000 307, the substrate seeded).

## 0. The validation ledger

### The audit registers, re-validated leg by leg this session

**Audit 1 — confirmed findings (this sprint executes the top item):**

- **H-02 (FILED returns / journal headers / approved lines are not
  DB-immutable) — CONFIRMED against the live tree and DB.** The
  trigger inventory reads exactly as the audit states: `gst.return`
  carries `trg_gst_return_updated_at` (BEFORE UPDATE) and
  `trg_audit_gst_return` (AFTER INSERT OR UPDATE — no DELETE
  coverage, no mutation guard); `journal.entry` has
  `trg_journal_entry_immutable` on **UPDATE only** — no BEFORE
  DELETE; `invoicing.document`/`document_line` carry only audit and
  `updated_at` triggers; the §15 default-privilege block grants
  `SELECT, INSERT, UPDATE, DELETE ON TABLES TO ledgersg_app`. A
  raw `UPDATE gst.return SET … WHERE status='FILED'` or
  `DELETE FROM gst.return` succeeds today. **This is the #1 item of
  the audit's own remediation roadmap.**
- **H-01 (RS reverse-charge input tax claimed at 100 % in Box 7) —
  CONFIRMED by code + seed read.** The schema seeds `RS` with
  `is_claimable = TRUE` (schema line 3127 block), so
  `get_f5_box_amounts` adds the full RC GST to Box 7
  (`tax_box == 7 and is_claimable`), while the P109 apportionment
  covers only the `TX-RE` residual pool. **Registered forward** —
  it changes filed statutory numbers (Box 7 / Box 8 for every
  partially-exempt filer) and deserves its own sprint with the
  IRAS semantics cross-checked end-to-end (the audit's own test
  example — 70 % ratio, S$5,000 RC service → Box 6 = 450,
  Box 7 = 315 — is the RED shape for that sprint).
- **M-01 (two tax-code sources of truth) — CONFIRMED** (the Python
  `IRAS_TAX_CODES` constant vs the SQL seed; the reserved-code
  guard covers the Python set only). Registered forward (the
  parity test + single-source refactor wants the IRAS catalogue
  re-fetched first — the audit itself marks the missing-code list
  **Assumed**).
- **M-02 (BDR/tourist-refund/pre-registration manual-only) —
  Reasoned-confirmed** (the `OVERRIDABLE_BOX_FIELDS` path with the
  REVIEWED gate, no BDR workflow). Registered forward.
- **M-03 (audit-trail coverage partial + fail-open emission) —
  CONFIRMED** (audit triggers on 8 of 36 tables; no
  `coa.account` / `gst.tax_code` / fiscal-period coverage).
  Registered forward.
- **M-04 (superadmin bypass broad + duplicated) — CONFIRMED**
  (`tenant_context.py:265` and the `or is_superadmin` pattern).
  Registered forward (the central-permission-helper refactor is a
  wide seam; needs its own sprint).
- **M-05 (known role password in the schema/compose defaults) —
  CONFIRMED** (`§15` `CREATE ROLE … PASSWORD
  'CHANGE_ME_IN_PRODUCTION'`; compose
  `POSTGRES_APP_PASSWORD: ${…:-CHANGE_ME_IN_PRODUCTION}`). The
  schema's own §15 note and DEPLOYMENT §12.3 already mandate
  rotation; the NOLOGIN+env-sourced hardening is registered
  forward (it breaks the 13 RLS tests' documented parity contract
  — the dev-sandbox skill §0.2 — unless paired with a test-env
  password source, a deliberate change).
- **M-06 (WeasyPrint top-level import requires Pango for module
  import) — CONFIRMED** (`document_service.py:24`). **Executed
  this sprint** (the lazy-import fix).
- **L-01 (UTC date where Singapore date is required) — CONFIRMED**
  (`peppol/tasks.py:344`, `pdpa_service.py:463`). **Executed this
  sprint.**
- **L-02 (F5 FX fallback to transaction currency is silent) —
  CONFIRMED** (`calculation_service.py:228-229`). Registered
  forward (the loud-surface fix spans the serializer + the F5 UI
  card — its own sprint).
- **L-03 (two production asserts) — CONFIRMED**
  (`members.py:180/208`). **Executed this sprint.**
- **L-04 / L-05 — Reasoned-confirmed** (middleware JWT path without
  `is_active`; PII-shaped debug lines). Registered forward
  (L-04's fix — reusing the DRF authenticator's `get_user` — and
  L-05's log hygiene are both narrow; queued behind the H-02 leg
  to keep this sprint's blast radius auditable).

**Audit 2 — confirmed findings (the P0 identity item executed this
sprint):**

- **H-01 (Peppol ProfileID internally inconsistent) — CONFIRMED,
  and the direction is now settled by the primary source.**
  `xml_generator_service.py:48` and `xml_mapping_service.py:57`
  pin `PROFILE_ID = "urn:peppol:bis:billing"`;
  `tests…/test_credit_note_completeness_p34.py:208` asserts
  `<cbc:ProfileID>urn:peppol:pint:billing-1@sg-1</cbc:ProfileID>`.
  Fetched live this session:
  **docs.peppol.eu/poac/sg/pint-sg/bis** (the OpenPeppol PINT-SG
  rulebook) and **IMDA's own TX2 annex**
  (`imda.gov.sg/…/tx2---annex---data-specifications.pdf`) both
  state: **CustomizationID =
  `urn:peppol:pint:billing-1@sg-1`, ProfileID =
  `urn:peppol:bis:billing`** for Invoice and CreditNote. The CODE
  pin is correct (P95's pin was right); the p34 FIXTURE is the
  drift (it repeats the CustomizationID in the ProfileID slot).
  **Executed this sprint** (fixture aligned + the equality gate +
  the primary-source citation).
- **H-02 (FX fallback) — CONFIRMED** (same shape as audit-1
  L-02; registered forward as above).
- **H-03 (single-factor auth) — consistent with the standing
  forward register** (MFA/TOTP is the registered long-term item).
- **H-04 (GST period lock is app-level only) — CONFIRMED**
  (`period_lock.py`'s own docstring registers the DB-trigger
  layer as the P15 hardening item). **Registered forward**: this
  sprint's immutability layer covers the sibling half (what
  happens to a FILED record's own rows); the period-lock trigger
  (blocking POSTS INTO a filed period at the DB level) is the
  complementary half and wants the amendment/reversal interaction
  matrix of its own sprint.
- **H-05 (246 historical `changed_fields` NULLs) — disclosure
  item, registered forward** (the docs/UI banner).
- **M-01 (43 broad excepts) — count reproduced (44 hits incl. the
  middleware's annotated one); the WHY-annotation census is
  registered forward.**
- **M-06 (no production guard refuses superuser/DEBUG) — mostly a
  FALSE POSITIVE, resolved honestly:** `config/settings/
  production.py` hardcodes `DEBUG = False` (line 52 — not
  env-overridable) and the `ledgersg.E095` boot guard refuses a
  superuser/BYPASSRLS serving role (verified by audit 1 §2 row
  and by the settings read this session). The audit's own
  confidence was "Reasoned (absence in sampled scope)".
- **M-02/M-03/M-04/M-05/M-07, L-01/L-02 — validated shapes,
  registered forward** per the audit's P2/P3 tiers.

### The scope decision (the honest one-theme-plus-fixes split)

The audits' statutory-behaviour changes (H-01 RC attribution,
H-02 FX-fallback loud) alter filed numbers and serializer
surfaces — each deserves its own sprint per the repo's
one-statutory-change-at-a-time discipline. **P119 executes the
infrastructural integrity layer (H-02 audit 1 — the roadmap's #1
item), the P0 identity reconciliation (H-01 audit 2), the three
narrow code fixes (L-01, L-03, M-06), and the
Docker/cloud-ergonomics batch** (which carries a real bug: the
orchestrator's `shell`/`version` entries reference
`$API_CONTAINER`/`$DB_CONTAINER`, **which are never defined** —
under `set -euo pipefail` both entries die with "unbound
variable" on any daemon-equipped host; the standing `bash -n`
gate cannot catch it).

## 1. The design

### A. The statutory-record DB-immutability layer (schema v1.2.20)

Four trigger functions, one privilege revocation, the version
bump, and the §13 ladder rung — the audit's own five-point fix:

1. **`gst.prevent_filed_return_mutation()`** —
   `BEFORE UPDATE OR DELETE ON gst.return`, row-level:
   - UPDATE: when `OLD.status IN ('FILED','AMENDED')`, allow ONLY
     the amendment transition — `OLD.status='FILED' AND
     NEW.status='AMENDED'` with every column except
     `status`/`notes`/`updated_at` byte-identical (compared via
     `to_jsonb(OLD) - …` row-minus-keys, robust to future column
     additions). Anything else on a FILED/AMENDED row raises
     (`amend_return` is the sole legitimate writer — verified:
     `file_return` touches only DRAFT/COMPUTED/REVIEWED rows,
     `request_f7`/`request_f8` create NEW rows, never mutate the
     source).
   - DELETE: raises for a FILED/AMENDED row **when it is a direct
     statement** (`pg_trigger_depth() <= 1` — verified live on PG
     17: direct DELETE fires at depth 1, FK-cascade deletes at
     depth 2), so org-level cascade cleanup (tests, the GC) keeps
     working while no `DELETE FROM gst.return WHERE status=
     'FILED'` can ever succeed.
2. **`journal.prevent_entry_deletion()`** — `BEFORE DELETE ON
   journal.entry`: raises on any DIRECT delete (depth ≤ 1), any
   role — headers join their lines in the immutability contract
   (corrections are reversals); org cascades pass.
3. **`invoicing.prevent_line_mutation_when_posted()`** —
   `BEFORE UPDATE ON invoicing.document_line`: raises when the
   parent document's status is not `DRAFT` and the row changes at
   all (`to_jsonb(OLD) IS DISTINCT FROM to_jsonb(NEW)`). The
   approval flow's FX stamping runs BEFORE the header status
   save (verified in `approve_document` — the stamp is under the
   row lock, pre-status-save), so the legal approval path is
   unaffected.
4. **`invoicing.prevent_number_mutation_when_posted()`** —
   `BEFORE UPDATE ON invoicing.document`: raises when
   `OLD.status <> 'DRAFT'` and `document_number` changes (the
   legal-number-at-approval invariant, now DB-enforced; the
   status machine / payment / void / Peppol columns stay free).
5. **`REVOKE DELETE ON gst.return, journal.entry FROM
   ledgersg_app`** — the serving credential cannot delete
   statutory records at all (belt-and-braces under the triggers;
   the audit's own leg 3). `invoicing.document`'s DELETE stays
   granted: the P114 PDPA hard-erase path legitimately deletes
   past-retention-floor documents as `ledgersg_app` (verified in
   `pdpa_service.py:504`) — the honest scoping, documented in the
   schema comment.
6. The audit-coverage leg: `trg_audit_gst_return` becomes
   `AFTER INSERT OR UPDATE OR DELETE` — with the DELETE path
   reachable only for non-statutory rows (the trigger above
   rejects FILED/AMENDED deletes first), every surviving DELETE
   (a DRAFT discarded by an operator) now writes its audit row
   (the audit's leg 4).

Schema discipline: version bump `v1.2.19 → v1.2.20`, the
changelog section inside the file, the guard idempotent
(drop-if-exists + create), the §13 ladder rung for existing
hosts in DEPLOYMENT.md, both dev databases reloaded, and the
conformance/schema gates stay green (no model change — triggers
only). The 35/117 counts are unchanged (triggers add no tables,
no policies) — `02-test-db.sh` and `check_docker_health.py`
constants stay.

### B. The Peppol-identity reconciliation (audit-2 H-01)

- The p34 fixture's expected `<cbc:ProfileID>` aligns to
  `urn:peppol:bis:billing` (the CustomizationID stays
  `urn:peppol:pint:billing-1@sg-1` — already correct).
- The mapper/generator gain the primary-source citation comment
  (the OpenPeppol PINT-SG rulebook URL + the IMDA TX2 annex +
  the fetched date) so the pin's authority is inspectable.
- The new equality gate pins fixture == generator == mapper ==
  the primary-source pair, so the three surfaces cannot drift
  apart again (the audit's "gating the equality" leg).
- The live AP round-trip / sandbox DELIVERED receipt stays
  registered forward (external service — the audit's own
  "unproven live" half).

### C. The UTC-date fixes (audit-1 L-01)

`timezone.localdate()` replaces `timezone.now().date()` at the
two sites (`peppol/tasks.py` overdue sweep, `pdpa_service.py`
retention floor), plus a frozen-clock test that pins the
Singapore date-line window (00:00–08:00 SGT, where the UTC date
is still yesterday) — the P84 date-line doctrine applied to the
two remaining offenders.

### D. The production asserts (audit-1 L-03)

The two `assert actor_user is not None` (members PATCH/DELETE)
become explicit `PermissionDenied` raises — under `python -O`
the asserts vanish and the branch would fall into a 500;
the typed handler now answers a clean 403 envelope even on the
defensive path. Tests drive the defensive branch directly with
a non-`AppUser` request.user.

### E. The lazy WeasyPrint import (audit-1 M-06)

`from weasyprint import HTML` moves from module top level into
the PDF-rendering function: a Pango-less host can now import
the whole service tree (collection no longer fails on 32 test
modules — the audit's exact reproduction); the PDF call still
requires Pango (inherent), documented in the function docstring
and TESTING.md's prerequisite note stays truthful. A gate test
asserts the module imports WITHOUT weasyprint entering
`sys.modules` (fresh subprocess).

### F. The Docker cloud-ergonomics batch (the
containerized-backend improvement)

- **The orchestrator bug fix**: `API_CONTAINER` / `DB_CONTAINER`
  are now defined (the `shell` and `version` entries die today
  with "unbound variable" under `set -u` on any daemon-equipped
  host — `bash -n` cannot see it; found by this session's code
  audit of the four files).
- **The cloud bind knobs**: `LEDGERSG_DOCKER_DB_BIND` and
  `LEDGERSG_DOCKER_REDIS_BIND` join the existing API bind knob
  (same `${VAR:-127.0.0.1}` shape) — a cloud host can
  deliberately publish PostgreSQL/Redis to the interfaces AI
  agents operate from, while the default stays loopback-only
  (the P95/A05 posture unchanged).
- **`check_docker_health.py --json`**: machine-readable health
  output (per-check verdicts + the exit code) for agent
  consumption; the self-test covers the JSON shape (no daemon,
  deterministic).
- The standing RED-first static gate pins all of it (the
  unbound-variable class, the knob trio, the JSON flag), so the
  drift cannot return.

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/invariants/test_statutory_immutability_p119.py`
  (NEW, ~10 tests) — the RED pins: FILED/AMENDED UPDATE raises;
  the amend transition passes; AMENDED re-file blocked; FILED
  direct DELETE raises; DRAFT DELETE passes; org-cascade of a
  FILED return passes (depth-2); journal.entry direct DELETE
  raises / cascade passes; `ledgersg_app` DELETE fails on
  privilege; posted-line UPDATE raises / DRAFT passes; the
  approval FX-stamp path stays green (the existing suite
  re-run).
- **A2 —** the schema DDL (v1.2.20): the four functions +
  triggers, the REVOKE, the audit-coverage extension, the
  changelog section, both databases reloaded, DEPLOYMENT §13
  rung.
- **B —** `tests/peppol/test_pint_sg_identity_p119.py` (NEW,
  ~4 tests) + the p34 fixture fix + the mapper citation.
- **C —** `tests/test_singapore_date_line_p119.py` (NEW, ~3
  tests) + the two `localdate()` fixes.
- **D —** the members.py defensive-raise fix + the 2 pin tests.
- **E —** the lazy-import move + the 2 pin tests (subprocess
  import probe + the PDF path still green via the existing
  suite).
- **F —** `tests/security/test_docker_cloud_ergonomics_p119.py`
  (NEW, ~6 tests) + the orchestrator fix + the compose knobs +
  the health-check `--json` + its self-test extension.
- **G —** the plan-validation pass: every proof path named here
  opened against the tree before execution (done — this
  ledger's CONFIRMED entries); the schema ladder re-read.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1961 + ~27) · vitest 920 (no web-source change)
· tsc 0 · eslint 0 · ruff 0 · mypy ratchet ≤ 690/823 ·
**e2e:full 81/81 via the runner** (truncate `/tmp/backend.log`
first — the §7a lesson; NOT concurrent with pytest) · rls_smoke
13/13 as `ledgersg_app` (the REVOKE must not break the serving
path) · the corpus gate (manifest bumped FIRST) · the Docker
static gates 51 + 6 new = 57 · the env sweep zero drift (no new
Django settings; the compose knobs are compose-level) · the
mobile-nav probe (the 65th verdict) · the screenshots (the
canonical session-261 set) pixel-verified · the schema gates
(v1.2.20 header + changelog + §13 ladder rung; 35/117 counts
unchanged).

## 4. Registered forward (deliberately not executed)

**H-01 (audit 1) RC input-tax attribution** (the RS residual
re-seed + the apportionment wiring + the S$5,000/70 % RED
example) · **H-02 (audit 2) FX-fallback made loud** (the
serializer + F5-card surface + the unstamped-row count) · **H-04
(audit 2) the period-lock DB trigger** (the P15 item — blocking
posts INTO filed periods, with the override matrix) · M-01 (one
tax-code source + parity test + the IRAS catalogue re-fetch) ·
M-02 (BDR workflow or the explicit non-support disclosure) ·
M-03 (audit coverage for COA/tax codes/periods/roles +
fail-closed emission) · M-04 (the central permission helper +
the support-access grant) · M-05 (NOLOGIN + env-sourced role
passwords + the placeholder detector) · H-03 MFA/TOTP +
step-up (the long-term register) · H-05 the changed_fields
window disclosure · audit-2 M-04/M-05/M-07 (log scrub, breach
corpus, retention sweeper) · L-04 (the middleware auth-path
unification) · L-05 (the PII log hygiene) · the M-06/L-06 doc
archival (the landing surfaces exist since P118) · F-13 · the
live Docker build proof (daemon-equipped host) · the live
InvoiceNow AP round-trip (R1-M-06) · IRAS API filing.
