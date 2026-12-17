# Session 477 — P236, the DB-invariant backstop and truth-surface wave (2026-12-17)

## The environment (the recycled-workspace rebuild)

The workspace survived the session recycle with every process
alive (PG 17 rootless serving both live DBs at v1.2.76, Redis
answering PING, the :8000 backend and the :3000 web dev server
healthy), the tree at `9684ae53` (the fourth 2026-12-17 audit
report — the P235 code tree unchanged since `1eec42d0`). The
baseline, re-verified BEFORE any change: **pytest 4117/4117 ·
vitest 1314/1314 (160 files) · tsc 0 · eslint 0** — the P235
certified matrix, reproduced on the inherited environment. The
vitest and playwright suites verified configured and green; the
mobile-nav verdict re-proven at source (the P23/FE-M1 standalone
`translate` transition property rides `shell.tsx:282-290`, Tailwind
4 CSS-first, no legacy config file — the e2e leg re-proves it live
below).

## The audit (the four independent 2026-12-17 reports reconciled finding-by-finding)

The four reports (`Independent_Code_Review_Audit_Report_2026-12-17_{1,2,3,4}.md`
— the LSG11/LSG13/LSG14/LSG15 series, all against the `a19e9a7e`
live build) read in full and re-validated finding-by-finding
against the source tree, the live dev stack, and the live
database — **every finding carries a recorded disposition in the
plan (`docs/REMEDIATION_PLAN_2026-12-17_P236.md`); zero orphans**.
The dispositions: **5 confirmed-and-fixed** (V1 the reporting FX
basis — the P&L/BS/`get_account_balance` aggregates summed the
TRANSACTION-currency columns while labelling the result in base
currency; V2/V3/V4 the journal trio's missing DB backstops — the
per-currency transaction balance, the period-date window, the
posting_txid INSERT force; V5 the tax-code PATCH silent-drop; V6
the cold-login mfa_locked masking; V11 the health build_sha full
publish), **4 refuted with live evidence** (V12 the sessions
`is_current` — the live cookie-jar probe answers `is_current: True`
on the newest row, the reports' curl probes omitted the cookie;
V13 the `limit=abc` leg — the typed 400 `validation_error` verified
live on `documents/` and `contacts/`; V14 the PUBLIC-EXECUTE
definer census — the live `aclexplode` census answers **8
definers, 0 with PUBLIC EXECUTE** on both DBs; V15 the
chk_box18/20 all-zero escape — the documented non-IGDS blank
shape, by design), **13 dev/demo-posture findings IGNORED** per
the owner's standing instruction (the z_sandbox tunnel mirror is
the INTENTIONAL dev/demo environment), the statutory big-ticket
rows stay REGISTERED (V16/V17 — M04-M07 + W11), and the minor
family (V7 the END-banner drift, V8 the ON_ERROR_STOP absence, V9
the semver advisory — fixed pre-plan by `npm audit fix`, V10 the
PAD/AGENTS 33-tables drift).

## The fix (TDD RED-first, 16 RED + 9 controls measured on the unfixed tree)

Leg A wrote the five gate modules first —
`tests/invariants/test_reporting_base_basis_p236.py` (the FX
regression row t1 RED + the SGD control t1c GREEN),
`tests/security/test_journal_db_invariants_p236.py` (the
direct-SQL probe family: the per-currency balance backstop b1 RED,
the balanced-FX control b1c GREEN, the period-window backstop b2
RED + the in-window control b2c + the service-path control b2d,
the posting_txid coercion b3 RED + the honest control b3c + the
REDESIGNED P226 sentinel control b3d, the file-level pins b1f/b2f/
b3f RED — the rung section, both banners, the ON_ERROR_STOP
header), `tests/gst/test_tax_code_patch_strictness_p236.py` (the
statutory-field 400 t3a RED, the `code` 400 t3b RED, the no-op
save skip t3c RED, the editable-family control t3d GREEN, the P226
rate-guard control t3e GREEN), `src/app/(auth)/login/__tests__/
login-mfa-locked-cold.test.tsx` (the cold-form lockout notice t4
RED), and `tests/core/test_health_build_sha_shape_p236.py` (the
public-body short-SHA t5 RED, the detail-gated full-SHA control).
The RED census: **16 gate rows RED for the right reason, 9
controls GREEN by construction** — then Leg B landed:

- **B1** — the four reporting aggregates switched to the
  base-currency columns (`F("base_credit")-F("base_debit")` and
  the mirrored debit forms) in `reporting/views.py` +
  `journal_service.get_account_balance` (`Sum("base_debit"),
  Sum("base_credit")`) — the P98/M-04 convention the trial balance
  already carried.
- **B2** — the **v1.2.77 schema rung**: `journal.validate_balance`
  gains the per-line base-vs-transaction consistency arm + the
  per-(entry, currency) transaction-balance arm; the NEW
  `journal.enforce_period_date_window()` BEFORE INSERT OR UPDATE
  trigger; the NEW `journal.force_posting_txid()` BEFORE INSERT
  trigger; the END banner re-pinned at v1.2.77 (it had drifted to
  v1.2.75); the `\set ON_ERROR_STOP on` header. The rung applied
  to BOTH live DBs via `scripts/apply_p236_rung.py` (the
  three-body identity pinned by the b*f rows); the census HOLDS at
  **42/141 on both DBs** (the in-suite census row re-verified).
- **B3** — `TaxCodeUpdateSerializer` declares the statutory
  pass-through family (typed for honest 400s on garbage); `code`
  joins `STATUTORY_FIELDS`; `update_tax_code` skips the save on an
  all-no-op PATCH.
- **B4** — `login/page.tsx`: the `mfa_locked` branch drops the
  `mfaStep &&` gate (the cold form renders the backend's lockout
  message).
- **B8** — `config/urls.py::_build_provenance`: the ungated public
  body carries `build_sha[:8]`; the detail-gated body keeps the
  full SHA.
- **B7** — the PAD/AGENTS early-summary rows re-aimed at the
  42-object census; **B5/B6** ride B2 / landed pre-plan.

## The fallout family (the legacy fixtures the new backstops exposed)

The first full-suite run surfaced three fixture classes the new
triggers correctly refused: (a) the **P224 t11/t13 probes'**
`current_date` entries against Jan-2024 fixture periods (a 2026
date against a 2024 period was never a legal shape — the window
trigger refused before the seal/FK arm under test; both probes
re-dated `'2024-01-15'`, the file's own helper convention); (b)
the **P47/P48/dashboard old-model fixtures** whose ORM-created
lines carried zeroed base columns — the per-line consistency arm
fires at Django's `_fixture_teardown` (`SET CONSTRAINTS ALL
IMEDIATE` forces the DEFERRED trigger), surfacing as "ERROR at
teardown"; the fixtures gained their explicit base columns (rate 1
⇒ base = transaction); (c) the **version-pin sweep stragglers**
(p183's DDL gate, p160's header rung, p216's three needles —
v1.2.76 → v1.2.77 with the in-step comments) + the **corpus count
surfaces the bump script missed** (the AGENTS/PAD Test Breakdown
tables 1314/4117/5,517 → 1316/4142/5,544, the CLAUDE Database row,
the docker runner's web expect-line + the docker README's
Expected-suite-totals row + its files count, the poster's meta
description) + the **p207 sweep-note window** (the version-chain
prepend pushed the P215 note to byte 29016 and the P214 to 29859 —
past the 28000 window; widened to 32000 with the in-step note and
the 3.99.41/P236/v1.2.77 assertions) + the **two new gate
modules' import placement** (the bare ruff gate's TC001/TC003
findings — the models moved into TYPE_CHECKING blocks, the
runtime-used pair kept at module scope) + **the lost 3.99.67
CHANGELOG header restored** (the P235 commit's edit had replaced
the P234 header line instead of inserting above it — the body sat
mislabeled for one wave; the header is byte-identical to
`1bb809c6`, with an honest restoration note).

## The corpus re-aim

`scripts/bump_status_corpus_p236.py` landed the manifest bump
(backend 4117 → 4142 [+25], web_unit 1314 → 1316 [161 files],
badge 5517 → 5544; the manifest's wave P236, session_log
session_477) with the corpus surfaces re-aimed (the README badge +
exec block + standing-gate rows, the AGENTS/PAD headers + version
cells + the 42-object row, the CLAUDE Database/Backend/Frontend
rows, TESTING.md, the backend README's schema line, the docker
family's expect rows, the z-summary's living rows, the Hostinger
SKILL, DEPLOYMENT). API guide **3.99.41** (the version-chain
prepend + the tax-code PATCH contract row's P236 widening).
CHANGELOG **3.99.69**. The poster re-aimed (the meta badge, the
P236 stat surfaces). The sandbox SKILL refreshed (the header
count, the P236 session-notes section). The README/AGENTS/CLAUDE
orchestrator rows re-aimed at v2.16.0 with the P236 health-contract
note. The `.env.example` family re-proven: the env sweep **SWEEP
OK** (43 config() reads, 44 template keys, missing 0; web 1/2/0 —
zero drift, no new env vars this wave).

## The final matrix (the wave's Definition of Done)

**pytest 4142/4142** (the certification re-run; zero failures,
zero errors, zero skips) · **vitest 1316/1316** (161 files) ·
**tsc 0 · eslint 0 · ruff ×3 0** · **mypy product 0/0 + the
tests-tree ratchet 3432/3432** (the standing m1 row) ·
**rls_smoke 17/17** as ledgersg_app on :8001 · **e2e:full 86/86**
(mobile-nav 17/17 — the **27TH consecutive live proof, NO
TailwindCSS v4 bug**) · **census HOLDS 42/141 on both DBs** ·
**schema v1.2.77 on both live DBs** (the three trigger bodies +
both banners + the ON_ERROR_STOP header) · the screenshots **the
session-477 set 2824-2834** (the canonical 10-page captures + the
mobile-nav pair on the remediated dev server — the 11 frames
pixel-verified non-blank, the balance-sheet vs trial-balance
frames DISTINCT, every surface hash-matching the session-475 set
where the substrate is deterministic).

## The standing register after this wave

M04's deeper pieces (the retained-asset exact-box compute into
Boxes 1/6, the cross-cancellation supplies), M05 (the payment
reconciliation), M06 (the UEN claim-verification), M07 (the
filing-governance defaults) + W11 (the stale-DRAFT-F7 gate order)
+ the standing rows (the branch-protection owner action, the
UX/scope notes, the revoke_session TTL rider, the daemon-equipped
Docker run, Y17, Y18, the refresh-straddle + mint-span residuals)
stay REGISTERED — each its own rung+ADR wave. The dev/demo posture
family stays IGNORED per the owner's standing instruction. The
mirror-residue orgs (the reports' synthetic ZZ-AUDIT-* books) are
operator cleanup on the live mirror.
