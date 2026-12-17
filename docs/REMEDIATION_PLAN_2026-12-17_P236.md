# REMEDIATION PLAN — P236 — 2026-12-17 (session 477)

## The DB-invariant backstop and truth-surface wave (the four 2026-12-17 independent audit reports reconciled finding-by-finding + the journal trio's missing DB backstops + the reporting FX basis + the UI truth seams)

The head: `9684ae53` (the fourth 2026-12-17 audit report; the
P235 tree unchanged since `1eec42d0`). The environment rebuilt
from scratch this session (workspace recycled — the repo
re-cloned, PG 17 rootless re-provisioned via `docs/setup_pg_z.sh`
with roles + BOTH databases loaded from `database_schema.sql`
at v1.2.76, census verified **42/141 on both live DBs**; Redis
7.2.5 built and answering PING; the venv re-created; the web
node_modules re-installed; the backend daemonized on :8000 with
the demo substrate bootstrapped; the web dev server on :3000).
The baseline, re-verified BEFORE any change: **pytest 4117/4117
(8:03, zero failures, zero skips) · vitest 1314/1314 (160
files, re-run AFTER this session's `npm audit fix`) · tsc 0 ·
eslint 0** — the P235 certified matrix, reproduced on the fresh
environment.

## This session's own audit (the four independent 2026-12-17 reports reconciled + the fresh-eyes pass over the P235 tree)

The four reports (`Independent_Code_Review_Audit_Report_2026-12-17_{1,2,3,4}.md`
— the LSG11/LSG13/LSG14/LSG15 series, all against the same
`a19e9a7e` live build) were read in full and re-validated
finding-by-finding against the source tree, the live dev stack,
and the live database — **every finding carries a recorded
disposition below; zero orphans**. The owner's standing
instruction applies verbatim: the `ledgersg.jesspete.shop` /
`ledgersg-api.jesspete.shop` tunnels are the INTENTIONAL
z_sandbox dev/demo mirror, so the dev-status and demo-credential
family (every report's C01 published-dev-SECRET_KEY, H01
dev-profile-serving, H02 shared demo credential, the dev Fernet
envelope keys, the DEBUG 404 page, the non-Secure dev cookies,
the console-email delivery, the dev-profile throttling budget on
the mirror) stays **IGNORED** — 13 of the 77 findings, all
execution-Verified by the reports and all environmental to the
dev mirror, not code defects in this tree.

The mobile-nav verdict: **CLEAN** — the 26th consecutive live
proof stands in the P235 record; the P23/FE-M1 standalone
`translate` transition property fix rides `shell.tsx:282-290`,
Tailwind 4 CSS-first (`@theme` in `globals.css`, no legacy
config file), the drawer's aria-modal/focus-trap/visibility
semantics intact at source. This session re-proves it live as
the 27th (the e2e:full mobile-nav 17/17 leg). The vitest 4 /
playwright configs verified current and green (1314/1314; the
86-spec suite re-run in the final matrix).

The findings — the validated material (the V-series; letter V
follows Z=P233, Y=P234, W=P235):

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---------|----------|------------------------|-----------|
| V1 | **The P&L, Balance Sheet and `get_account_balance` aggregate TRANSACTION-currency columns while labelling the result in base currency** (LSG11-M01 / LSG15-M04, both Reasoned at source; live FX unverifiable in the reports). `reporting/views.py:208,214,266-267,293,298` sum `F("credit")-F("debit")` / `F("debit")-F("credit")`; `journal_service.get_account_balance` (`:922`) sums `Sum("debit"), Sum("credit")` — a USD book at rate 1.35 reports USD figures under the SGD label. The P98/M-04 base-column convention already exists in `get_trial_balance` (`:962-963` — "the sums are the BASE-currency columns — the schema's own contract"); these four surfaces missed it | Medium (statutory reporting correctness for FX books; SGD-only books byte-identical — rate 1 ⇒ base == transaction per line) | CONFIRMED at source by this session's read of all five aggregates + the schema's own base-column comments (`journal.line.base_debit`: "Used for all reporting") | B1 + the t1/t2 rows |
| V2 | **The DB double-entry trigger checks ONLY the base columns — a one-sided TRANSACTION-currency line commits** (LSG11-M02 Verified on a fresh PG15 by report 1; LSG15-M02 Verified likewise by report 4). `journal.validate_balance` (`database_schema.sql:2146-2150`) asserts only `SUM(base_debit)=SUM(base_credit)`; a `debit=50, credit=0, base 0/0` line pair passes every constraint and the trigger. The service layer always posts balanced pairs (the `create_entry` money() path) — the DB backstop is the missing belt-and-braces, the exact P234/P235 doctrine (service gates + DB backstop) | Medium (the double-entry invariant's DB enforcement — per (entry, currency) group) | CONFIRMED at source + live DB by this session's trigger-body read and a live one-sided-INSERT probe against `test_ledgersg_dev` (committed today; refused only after the rung) | B2 (the v1.2.77 rung) + the b1 rows |
| V3 | **No DB constraint ties `journal.entry.entry_date` to its fiscal period's window** (LSG11-M03 / LSG15-M03, both Verified on fresh PG15 by direct SQL INSERT). The service auto-detects the period from the date (`journal_service.py:301-304`) and validates a provided one (`:1027-1044`) — but a direct SQL INSERT can post an entry dated 2026-06-05 against a Jan-2024 period, and an app-level bug could too. The composite FKs (P226) tie the period to the YEAR and the ORG — not the date to the period | Medium (the period-window invariant's DB backstop) | CONFIRMED at source by this session's read of the entry table, the P226 FK family, and the service's own window predicate (`start_date__lte=entry_date, end_date__gte=entry_date`) | B2 (the v1.2.77 rung) + the b2 rows |
| V4 | **`journal.entry.posting_txid` is client-writable at INSERT** (LSG11-L01, Verified by report 1): the column's DEFAULT is `txid_current()` but the P227 immutability trigger guards UPDATE only — a forged lineage value persists as false evidence (the §11c trigger refuses every later correction, so the forged row is immutable-by-design). The seal already renders forged non-current txids self-DoS (no line can ever join) — the residual harm is the false evidence itself + the entry_number consumption | Low (lineage-evidence integrity at the INSERT seam) | CONFIRMED at source by this session's read of the v1.2.69 rung DDL (ADD COLUMN … DEFAULT; no INSERT-time guard anywhere) and the app-code sweep (no app caller supplies the field — the default always rides) | B2 (the v1.2.77 rung) + the b3 rows (the P226 sentinel control redesigned — the sentinel becomes backfill-only, forged via `session_replication_role=replica` the way an upgraded legacy DB actually gets it) |
| V5 | **The tax-code PATCH silently drops the statutory fields it does not model** (LSG14-M01 Verified live+source; LSG15-M10 Reasoned; LSG11-L02's `name` leg). `TaxCodeUpdateSerializer` declares only `name/rate/description/is_active` — a PATCH carrying `f5_supply_box`/`f5_tax_box`/`effective_from`/… answers 200 with the fields dropped and `updated_at` bumped (the P226 `rate` guard catches only what the serializer forwards). The `code` string itself is not in `STATUTORY_FIELDS`. And a no-op PATCH (identical values) still writes | Medium (the write-once doctrine's serializer seam — the exact silent-ignore class the P223 idiom exists to kill) | CONFIRMED at source by this session's read of the serializer, the view's `**serializer.validated_data` forwarding, and the service's STATUTORY_FIELDS tuple | B3 + the t3 rows |
| V6 | **A cold login against an MFA-locked device answers `mfa_locked` FIRST, but the login form handles `mfa_locked` only when `mfaStep` is already true** (LSG15-M01, Verified live + source). `login/page.tsx:139` gates the branch on `mfaStep`; the backend's no-code path calls `_gate_locked(device)` BEFORE `mfa_required` (`auth_service.py:298-300`) — the locked user on a cold form sees "Invalid email or password. Please try again." (the 401 default), the exact masking class the P101 account_locked precedent condemns | Medium (UI truth — the lockout notice must be actionable) | CONFIRMED at source by this session's read of both seams (the backend's locked-first order + the frontend's mfaStep gate) | B4 + the t4 row (vitest) |
| V7 | **The schema file's END banner reads v1.2.75 while the top banner reads v1.2.76** (LSG14-M08 / LSG15-L01, both Verified). The P235 rung bumped the top banner and the changelog ladder but the END OF SCHEMA banner drifted | Low (schema truth — the file's two version cells disagree) | CONFIRMED at source by this session's head/tail read | B2 rides the v1.2.77 bump (both banners re-pinned) + the c-rows (the end banner joins the corpus pins) |
| V8 | **The PG ≥ 16 version guard raises but a plain `psql -f` load CONTINUES past the failure** (LSG11-L05, Verified): the DO-block exception aborts only its own statement; without `ON_ERROR_STOP` psql keeps executing the remaining 10,000+ lines against an unsupported server. Every repo-documented load path passes `-v ON_ERROR_STOP=1` (the initdb chain, the SKILL, DEPLOYMENT) — the file itself is the one surface that cannot enforce it… except it CAN: psql meta-commands ride the file | Low (load-path fail-closed hygiene) | CONFIRMED at source by this session's guard read + the psql default behaviour (ON_ERROR_STOP off) | B5 (the `\set ON_ERROR_STOP on` header line — psql-only consumers; the text-pinning tests verified unaffected) |
| V9 | **One moderate dev-tree advisory: the transitive `node-semver` ReDoS (GHSA-rfgr-cjwv-66j6)** (LSG13-L02 / LSG15-L04, both Verified by `npm audit`; production-only audit zero) | Low (dev-only supply chain) | FIXED this session pre-plan by `npm audit fix` (lockfile 9 lines, dev semver range); vitest re-run green 1314/1314 post-fix | B6 (already landed; the final matrix re-proves it) |
| V10 | **The PAD/AGENTS early summary row still says "33 Tables + 1 View (+2 public token tables)"** vs the file's own verified census row "42 domain objects (41 tables + 1 view)" at line 854/845 (LSG11-I02's drift leg) — the same file disagrees with itself two tables apart | Info (docs truth) | CONFIRMED at source by this session's grep of both lines | B7 + the c-rows |
| V11 | **The unauthenticated health body publishes the full 40-char `build_sha`** when the deploy injects `LEDGERSG_BUILD_SHA` and `HEALTH_DETAIL_TOKEN` is unset (LSG11-I01 / LSG14-L02, Verified live on the mirror). The P193 detail gate already exists; the ungated body's short-SHA form is the remaining nicety | Info (provenance disclosure minimisation — the mechanism exists, the shape tightens) | CONFIRMED at source by this session's read of `_build_provenance` and the live local body (build_sha absent locally — the knob path verified by code read) | B8 (the ungated body shortens to the 8-char form; the detail-gated body keeps the full SHA) + the t5 row |
| V12 | **REFUTED — LSG11-L03 (`GET /auth/sessions/` flags no session `is_current`)**: the live probe this session (login → cookie jar → GET with the cookie riding, the documented `/api/v1/auth/` path contract) answers `is_current: True` on the live row — the reports' curl probes omitted the cookie (current_jti=None marks nothing, by design). No defect | REFUTED by execution | REFUTED this session by the live cookie-jar probe (5 rows, row 1 True) | a pin test joins the gate family (the cookie-contract regression row) |
| V13 | **REFUTED (the paginated family) — LSG11-L04's `?limit=abc` leg**: `parse_limit_offset` → `parse_int_param` answers the typed 400 `validation_error` ("Invalid 'limit' — expected an integer, got 'abc'") — VERIFIED LIVE this session on `documents/` and `contacts/`. The unknown-route HTML 404 leg is the DEBUG profile (the `api_json_404` handler exists for DEBUG=False) — the ignored family. The residual: endpoints without pagination (e.g. `coa/accounts`) ignore `?limit` silently — documented non-paginated surfaces | REFUTED on the documented surface | CONFIRMED by execution this session | no code change (the pin test for the typed 400 already exists in the P24/P25 families) |
| V14 | **REFUTED — LSG14-L01 ("7 of 8 SECURITY DEFINER functions retain PUBLIC EXECUTE")**: the live census this session answers **8 definers, 0 with PUBLIC EXECUTE** on `test_ledgersg_dev` (reports 2 and 4's executed censuses agree; report 3's row was carried stale, Reasoned-not-executed) | REFUTED by execution | CONFIRMED this session by the live `aclexplode` census | no change |
| V15 | **BY DESIGN — LSG11-L06 / LSG15-L03 (`chk_box18_net`/`chk_box20_total` all-zero escape)**: the P111 re-add documents the non-IGDS blank shape inline (`database_schema.sql:995-997` — "a NON-IGDS filer's return leaves Boxes 18/19/20/21 blank"); the service layer gates which shape applies. The escape IS the documented IRAS shape, not a defect | BY DESIGN | CONFIRMED by this session's constraint + comment read | no change (the disposition recorded here) |
| V16 | **REGISTERED (unchanged) — the four reports' big-ticket statutory rows map to the standing register**: the F8 retained-asset exact-box compute into Boxes 1/6 (LSG13-M01 / LSG15-M05 = M04's deeper pieces), the settlement reconciliation family (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06 = M05), the UEN claim-verify lifecycle (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08 = M06), the filing-governance defaults (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09 = M07) + W11 (the stale-DRAFT-F7 gate order) — each its own rung+ADR wave. The mirror-residue orgs (the reports' synthetic ZZ-AUDIT-* books) are operator cleanup on the live mirror, not this tree | REGISTERED | Re-validated | stays REGISTERED |
| V17 | **The register re-validated at source this session**: M04's deeper pieces, M05, M06, M07 + the standing rows (the branch-protection owner action, the UX/scope notes, the revoke_session TTL rider, the daemon-equipped Docker run, Y17, Y18, the refresh-straddle + mint-span residuals, W11). The dev/demo posture family stays IGNORED per the owner's standing instruction | REGISTERED | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B, then C)

Schema rung **v1.2.77** this wave (ONE rung; the census HOLDS at
42/141 — no tables, no columns, no policies; three trigger-body
additions + two file-truth edits riding the rung): the journal
trio's DB backstops — (a) `journal.validate_balance` gains the
per-currency transaction-column arm, (b) the new
`journal.enforce_period_date_window` BEFORE INSERT OR UPDATE
trigger, (c) the new `journal.force_posting_txid` BEFORE INSERT
trigger — plus the END-banner re-pin and the `ON_ERROR_STOP`
header. NO model changes ride the rung (the three triggers are
DB-level backstops over existing columns).

### Leg A — the gate modules (RED first)

**`tests/invariants/test_reporting_base_basis_p236.py`** (the V1
gate — the P&L/BS/balance surfaces):
- **t1** — the FX regression row: a USD invoice line at rate
  1.35 (debit USD 100.00 / base SGD 135.00) through
  `create_entry`; the P&L revenue total, the Balance Sheet
  section totals, and `get_account_balance` must all answer the
  SGD base figures (135.00), never the transaction figures
  (100.00). RED today (all four surfaces answer 100.00).
- **t1c** — the SGD control: the existing SGD fixtures'
  figures stay byte-identical (rate 1 ⇒ base == transaction).

**`tests/security/test_journal_db_invariants_p236.py`** (the V2/
V3/V4 gate — direct SQL probes, the P226/P235 probe idiom):
- **b1** — the per-currency balance backstop: a direct-INSERT
  entry whose lines carry `debit=50, credit=0, base 0/0` (and
  its mirrored `credit=50` line) is REFUSED at COMMIT by the
  widened `validate_balance` ("UNBALANCED … transaction" — the
  per-currency arm's own message). RED today (the pair commits).
- **b1c** — the balanced-FX control: a genuinely balanced USD
  pair at rate 1.35 (debit/credit 100 USD each, base 135/135)
  still commits (the per-currency arm must not break honest FX
  books) — GREEN by construction today and after.
- **b2** — the period-window backstop: a direct-INSERT entry
  dated outside its fiscal period's `[start_date, end_date]`
  window is REFUSED with the trigger's own typed message. RED
  today (the audit reports' live repro). **b2c** — the in-window
  control passes; **b2d** — the service-layer posting path
  (auto-detected period) unaffected.
- **b3** — the posting_txid INSERT force: a direct-INSERT entry
  carrying a forged `posting_txid = 42` lands with
  `posting_txid = txid_current()` (the coercion, verified by
  re-read) — RED today (the forged 42 persists). **b3c** — the
  honest control (no explicit txid) byte-identical before/after.
- **b3d** — the P226 sentinel control REDESIGNED: the sentinel 0
  is now a BACKFILL-ONLY artifact — the row is created normally,
  then forged to 0 via `session_replication_role = replica`
  (superuser, the exact posture an upgraded legacy DB carries),
  triggers re-enabled, and the later line INSERT still refuses
  (the seal's own arm — unchanged behaviour, new mint path).
- **b1f/b2f/b3f** — the file-level pins: the rung section
  exists in `database_schema.sql` with all three trigger bodies
  + the version cells (top banner, END banner) both v1.2.77 +
  the `ON_ERROR_STOP` header line (the V7/V8 file-truth rows —
  RED today: the end banner reads v1.2.75, the header line
  absent).

**`tests/gst/test_tax_code_patch_strictness_p236.py`** (the V5
gate):
- **t3a** — PATCH `{f5_supply_box: 4}` (a statutory field the
  serializer never modeled) answers the typed 400
  `statutory_field_immutable` — RED today (200, field dropped).
- **t3b** — PATCH `{code: "SR-NEW"}` answers the same typed 400
  (`code` joins the statutory set) — RED today (silently
  dropped, or accepted on an org row).
- **t3c** — PATCH `{name: "…"}` with the IDENTICAL value: no
  `updated_at` bump (the no-op save skip) — RED today (bumps).
- **t3d** — the editable-family control: a genuine
  `description`/`is_active` change still lands (200, the value
  re-read).
- **t3e** — the `rate` guard's own row stays green (the P226
  contract rides unchanged).

**`src/app/(auth)/login/__tests__/login-mfa-locked-cold.test.tsx`**
(the V6 gate — vitest):
- **t4** — a cold submit (no mfaStep) whose API answers 401 +
  `code: "mfa_locked"` renders the backend's lockout message,
  NOT the generic "Invalid email or password." — RED today (the
  mfaStep gate masks it).

**`tests/core/test_health_build_sha_shape_p236.py`** (the V11
gate):
- **t5** — with `LEDGERSG_BUILD_SHA` set (override) and
  `HEALTH_DETAIL_TOKEN` unset, the public body's `build_sha` is
  the 8-char short form; with the token set and the header
  riding, the detail body keeps the full SHA — RED today (the
  public body carries the full 40 chars).

**`tests/core/test_sessions_is_current_pin_p236.py`** (the V12
pin):
- **t6** — the cookie-contract regression row: a login + GET
  `/auth/sessions/` with the refresh cookie riding answers
  `is_current: True` on the newest row (pins the REFUTED
  disposition — a future regression of the `_cookie_jti` path
  surfaces here) — GREEN today (the pin row).

### Leg B — the implementation

- **B1** — `apps/reporting/views.py`: the four aggregates
  (`_get_profit_loss`'s revenue/expense `annotate` rows, the
  `_get_balance_sheet` `_section` aggregate + the two closing
  aggregates) switch `F("credit")-F("debit")` →
  `F("base_credit")-F("base_debit")` (and the mirrored debit
  forms); `journal_service.get_account_balance` switches
  `Sum("debit"), Sum("credit")` → `Sum("base_debit"),
  Sum("base_credit")` — the P98/M-04 convention, applied to the
  four surfaces it missed.
- **B2** — the **v1.2.77 rung** in `database_schema.sql` (§13
  ladder + the canonical bodies in §10d/§11c's neighbourhood):
  (a) `validate_balance` gains the per-currency arm — a grouped
  SELECT over `(entry_id, currency)` asserting
  `SUM(debit)=SUM(credit)` per group, raising the typed
  UNBALANCED message naming the currency; (b)
  `journal.enforce_period_date_window()` BEFORE INSERT OR UPDATE
  on `journal.entry` — `NEW.entry_date` must lie within the
  referenced period's `[start_date, end_date]`; (c)
  `journal.force_posting_txid()` BEFORE INSERT on
  `journal.entry` — `NEW.posting_txid := txid_current()`
  unconditionally (the coercion; the DEFAULT's honest value is
  byte-identical). END banner re-pinned; the
  `\set ON_ERROR_STOP on` header line lands after the guard
  comment block. The rung is idempotent (CREATE OR REPLACE +
  DROP TRIGGER IF EXISTS guards) and applies to BOTH live DBs
  via the §13 discipline (a fresh reload re-proves it; the
  existing live DBs take the rung statements directly).
- **B3** — `TaxCodeUpdateSerializer` goes strict: the statutory
  family (`f5_supply_box`, `f5_purchase_box`, `f5_tax_box`,
  `is_gst_charged`, `effective_from`, `effective_to`,
  `is_input`, `is_output`, `code`) is DECLARED on the serializer
  (read-only pass-through into `validated_data`) so the service
  seam's P226 write-once guard adjudicates each with the typed
  400; `code` joins `STATUTORY_FIELDS`;
  `update_tax_code` skips `save()` when the applied updates are
  all no-ops.
- **B4** — `login/page.tsx`: the `mfa_locked` branch drops the
  `mfaStep &&` gate (the branch renders the backend's message on
  the cold form too — the P101 precedent's cold-path
  application).
- **B5** — rides B2 (the file-truth edits).
- **B6** — ALREADY LANDED pre-plan (`npm audit fix`, the
  lockfile's 9 dev-semver lines).
- **B7** — `AGENTS.md` + `Project_Architecture_Document.md`:
  the stale "33 Tables + 1 View" early-summary row re-aims at
  the 42-object census.
- **B8** — `config/urls.py::_build_provenance`: the ungated
  public body carries `build_sha[:8]`; the detail-gated body
  keeps the full SHA.

### Leg C — the corpus re-aim + the docs (after the gates go GREEN)

- **C1** — `scripts/bump_status_corpus_p236.py`: the manifest
  bump (backend 4117 → 4117+Δ, badge, wave P236, session_log
  session_477, schema v1.2.77, the end-banner cell joins the
  pinned family) + the ~30 corpus surfaces re-aimed (README's
  exec block + standing-gate rows + Database row, AGENTS/PAD
  version cells + the 42-object row, CLAUDE's Database/Backend
  rows, API guide, CHANGELOG 3.99.69, TESTING.md, the docker
  family's expect rows, the z-summary, the sandbox SKILL header,
  DEPLOYMENT §4/§9).
- **C2** — `API_CLI_Usage_Guide.md` 3.99.41: the tax-code PATCH
  strictness contract (the typed 400 on the statutory family +
  `code`), the reporting base-currency basis note, the health
  short-SHA note.
- **C3** — `docs/session_477.md` (the formal log) + the worklog
  entry + the plan's own execution record.
- **C4** — the Docker deliverables: `check_docker_health.py`
  gains the v1.2.77 rung probe (the three trigger-body identity
  probes on BOTH databases — the `validate_balance`
  per-currency arm, the `enforce_period_date_window` body, the
  `force_posting_txid` body + the `psql -v ON_ERROR_STOP`
  family unchanged); `docker-initdb/02-test-db.sh` gains the
  same initdb-time probes; `backend_api_service_docker.sh`
  version-bumps; `--self-test` PASS + the docker-stack pin
  families re-run.
- **C5** — the deliverables batch: screenshots 2824-2833 (the
  canonical 10-page set + the mobile-nav pair on the remediated
  dev server), the `.env.example` sweep re-run (no new env vars
  this wave — SWEEP OK expected), the DEPLOYMENT.md fresh-host
  step-by-step rewrite (§ the owner's standing request), the
  poster alignment pass, the sandbox SKILL refresh, the docker/
  z-sandbox family refresh (compose/README/SKILL/runner/env-
  settings/z-summary), the README/AGENTS/CLAUDE alternative-
  deployment rows.

## The execution order

1. Leg A: write the six gate modules; run them on the unfixed
   tree — the RED census recorded (every gate row RED for the
   right reason, every control green).
2. Leg B: land B1-B8; the gate family goes GREEN; the rung
   applies to both live DBs; the full dev-DB reload at v1.2.77
   re-proves the fresh-load path (the P227 ladder lesson: the
   newest-first changelog must not re-define what a newer rung
   rewrote — the rung bodies live in ONE canonical place).
3. The fallout run: pytest ×2 consecutive (the zero-skip suite),
   vitest, tsc, eslint, ruff ×3, mypy (product 0/0 + the tests
   ratchet at its pin), rls_smoke 17/17 as ledgersg_app on :8001,
   e2e:full 86/86 (the 27th consecutive live mobile-nav proof),
   the corpus gate; classification of any fallout; the corpus
   bump; the final matrix.
4. Leg C: the docs/deliverables batch (C1-C5).
5. The commit + push (the SSH wrapper, main only, the operator
   key shredded after).

## The registered remainder (unchanged)

M04's deeper pieces (exact-box compute, cross-cancellation
supplies), M05 (payment reconciliation), M06 (UEN verification),
M07 (governance defaults) + W11 (the stale-DRAFT-F7 gate order)
— each its own rung+ADR wave. The dev/demo posture family stays
IGNORED (the owner's standing instruction). The mirror-residue
orgs (the reports' ZZ-AUDIT-* books) are operator cleanup on
the live mirror.

## The execution record (appended post-completion — the P235 convention)

*(appended after execution)*

**Executed 2026-12-17, session 477** (the log: `docs/session_477.md`).
Leg A landed exactly as designed — the RED census measured on the
unfixed tree: **16 gate rows RED for the right reason, 9 controls
GREEN by construction** (the t1 FX regression + the t4 cold-form
vitest row + the t5 short-SHA row + the b1/b2/b3 probe trio + the
b*f file pins + the t3a/b/c tax-code trio). Leg B landed B1-B8 in
order; the v1.2.77 rung applied to BOTH live DBs via
`scripts/apply_p236_rung.py` (census HOLDS 42/141 on both); the
gates flipped GREEN. The fallout run surfaced THREE fixture
classes the new backstops correctly refused — (a) the P224
t11/t13 `current_date` probes re-dated inside their Jan-2024
periods (the window trigger refused a 2026 date before the arm
under test); (b) the P47/P48/dashboard old-model fixtures'
zeroed-base lines gained their explicit base columns (the per-line
consistency arm fired at Django's `_fixture_teardown` — `SET
CONSTRAINTS ALL IMMEDIATE` forces the DEFERRED trigger; "ERROR at
teardown", not a test failure); (c) the sweep/bump stragglers —
the version-pin needles (p183/p160/p216: v1.2.76 → v1.2.77), the
corpus count surfaces the bump script missed (the AGENTS/PAD Test
Breakdown tables, the CLAUDE Database row, the docker runner's
expect-lines + the docker README's Expected-suite-totals row, the
poster's meta description), the p207 sweep-note window widened
28000 → 32000, the two new gate modules' TYPE_CHECKING import
placement (the bare ruff gate's TC001/TC003), the AGENTS/PAD
version cells re-aimed at 3.99.69 (the g5 pin), and the README/
AGENTS/CLAUDE orchestrator rows re-aimed at v2.16.0. AND the lost
3.99.67 CHANGELOG header restored (the P235 commit's edit had
replaced the P234 header line instead of inserting above it —
byte-identical to `1bb809c6`, honest restoration note). Leg C
landed the corpus bump (4117 → 4142 [+25], 1314 → 1316 [161
files], 5517 → 5544), API guide 3.99.41, CHANGELOG 3.99.69, the
poster + sandbox SKILL + Hostinger SKILL + docker family re-aims,
the .env.example sweep SWEEP OK (zero drift, no new vars), the
DEPLOYMENT fresh-host guide verified current, the screenshots
2824-2834 (11 frames pixel-verified non-blank; the balance-sheet
vs trial-balance frames DISTINCT), and the final matrix: pytest
**4142/4142** (the certification re-run, zero failures, zero
errors, zero skips) · vitest **1316/1316** (161 files) · tsc 0 ·
eslint 0 · ruff ×3 0 · mypy product 0/0 + tests ratchet
**3432/3432** · rls_smoke **17/17** as ledgersg_app on :8001 ·
census HOLDS 42/141 on both DBs · schema v1.2.77 on both live DBs.
