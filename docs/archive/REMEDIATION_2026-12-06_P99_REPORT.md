# LedgerSG Remediation Report P99: The F5 Completion Batch (A11: the Boxes 16–21 as Typed Columns + the Derived-Box CHECKs + the Whole-Dollar Filing Presentation) + L-04 (the Per-Run E2E Credentials) + the Substrate's False-OK Class

**Date:** 2026-12-06 (session 218/219)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P99.md` (validated against the codebase before execution — the register items re-verified in code, the statutory box semantics corroborated against the IRAS myTax F5 help surface + the ABSS/NetSuite/Xero box tables fetched this session, TDD RED-first)
**Prior:** the P98 report (`docs/REMEDIATION_2026-12-06_P98_REPORT.md`, executed at `1cbfbfe5`/`b2d3156b`, pushed; the golden-test batch + the Docker agent ergonomics)

## 0. The environment + the baseline

The SURVIVING-STACK re-entry (no recycle loss): PG 17 on 5432 (31 domain objects /
103 policies — the documented state), Redis 7.2.5 on 6379, both dev servers, the
backend venv, web node_modules — but the canonical demo substrate had been lost
(0 organisations on entry) and was reloaded through the idempotent §9 bootstrap.
**Baseline before any change:** pytest **1526P/0F/0S** (41.86s,
exactly the P98 recorded state) — the P98 seams spot-verified in code on entry
(the recognition control leg, the MADE twin, the base-column reads, the
seed/manage orchestrator subcommands).

## 1. The audit validation (the register, in code)

**A11 — CONFIRMED at every layer** (the sprint's semantic core): the schema
models 15 boxes — the DDL stops at `box15` (database_schema.sql:740), the model,
the serializer's 15-key payload, `OVERRIDABLE_BOX_FIELDS`, the SQL function's
15-box INSERT (its comment says "all 15 boxes"), the web panel's 10 labels —
and the whole-dollar filing presentation is absent everywhere. The statutory
truth (corroborated across the IRAS myTax F5 help surface + the ABSS/NetSuite/Xero
box tables, fetched this session): Box 16 = the LVG value supplied as
redeliverer/marketplace operator on behalf of third parties; Box 17 = the filer's
own imported LVG; **Box 18 = net GST per Box 8 (derived)**; Box 19 = deferred
import GST payable; **Box 20 = Box 18 + Box 19 (derived)**; Box 21 = the value of
goods imported under the scheme. IRAS filing practice (the F7-concession
guidance): the non-tax VALUE boxes (1, 2, 3, 5, 13, 14, 15, 16, 17, 21) file in
whole dollars — cents dropped toward zero, never rounded.

**L-04 — CONFIRMED** (the sprint's test-infra item): fourteen spec files carried
the hardcoded `?? "demo@ledgersg.sg"` / `?? "demo1234pass"` fallbacks; the
`test:e2e:full` script passed no credentials; the substrate bootstrap honours
the env pair; `auth/logout/` exists for the teardown blacklist.

**Registered forward (validated, deliberately not executed):** A14 (account
security — reset/verify flows, a workstream), M-03 (PDPA — a workstream: the
inventory, consent/DNC, export/erase), **A18 (the number-at-approval move — the
blast radius validated this session: `quotes.spec.ts:303-338` pins `QT-\d+` on
the DRAFT quote heading and `INV-\d+` on the converted invoice; the numbering
at draft is pinned across the invoices/credit-notes journeys — moving the legal
number to approval is a deliberate user-visible contract change that deserves
its own sprint)**, M-06 (single-source DDL), M-07 (retention matrix), M-08
(IRAS ack reconciliation), F-13, the live Docker build-and-boot proof (still no
daemon in this sandbox).

## 2. The remediation (TDD RED-first — 9 RED → GREEN, 1 pre-green pin)

1. **T1 — schema v1.2.8** (`database_schema.sql`): the six columns
   (`box16_lvg_marketplace`, `box17_lvg_own_supply`, `box18_net_gst_copy`,
   `box19_deferred_import_gst`, `box20_total_tax`, `box21_imports_under_scheme`)
   + the status-gated CHECKs `chk_box18_net` / `chk_box20_total` beside the
   box4/box8 pair + the existing-database ALTER block (six `ADD COLUMN IF NOT
   EXISTS` + `DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT`) + the
   `gst.compute_f5_return` INSERT extended to write the derived pair (a 15-box
   INSERT violates the new CHECKs at status 'COMPUTED') + the header bump and
   the changelog entry (the P18 version gate derives the header from the
   changelog — it fails structurally if they disagree). **Both databases
   re-loaded from the file** (the documented full-wipe convention), the
   framework migrate on dev, the grants, the substrate reloaded.
2. **T2 — the Python truth**: the model's six fields; `OVERRIDABLE_BOX_FIELDS`
   gains the four manual boxes (16/17/19/21 — the A11 evidence capture);
   `generate_f5` WRITES box18/box20; `file_return` recomputes them after any
   box19 override (exactly the box4/box8 doctrine); the serializer's `boxes`
   carries all 21 keys (ADDITIVE) + the NEW `filing_amounts` whole-dollar
   presentation. **The RED run found the expected blast radius** (not defects,
   the schema change's pin-shares): four pre-existing test fixtures created
   COMPUTED returns without the derived pair → the new CHECKs refused them —
   each fixture now honours the v1.2.8 contract (the fixtures' intent
   unchanged).
3. **T3 — the web panel**: `F5_BOX_LABELS` 10 → 21 (the scheme boxes 9-12, 15,
   the LVG/imports half 16-21, the derived pair marked with its identity); a
   vitest case pins the 21-box panel.
4. **T4 — L-04**: the runner `apps/web/scripts/e2e-full-runner.mjs` (mint the
   per-run email/password/UEN → bootstrap the substrate under them → run
   Playwright → blacklist the refresh token at teardown); the seam
   `apps/web/e2e/creds.ts` (a missing pair is a visible error — never a silent
   demo fallback); the fourteen-spec mechanical sweep; a vitest trio pins the
   seam. **The live proof: e2e:full 63/63 under the per-run generated
   credentials** (4.2m), the teardown blacklist verified (200). Three
   build-truth finds fixed in passing: the `err as Error` TS cast in a .mjs
   (a SyntaxError), the runner's cwd (Playwright found no tests from
   `scripts/`), and the per-run org's UEN collision (the unique-UEN mint —
   the substrate script's `E2E_DEMO_UEN` knob, the documented §9 default
   unchanged).
5. **The substrate's false-OK class closed**: step 5's count guard now COMPUTES
   a pre-existing DRAFT return (the interrupted-run residue the P50 comment
   itself names) instead of echoing "F5 return OK" over an uncomputed
   substrate — found live when the capture script's F5 surface showed no
   boxes.

## 3. The gate (POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest | **1536P/0F/0S ×2** (1526 + 10 the F5 batch) |
| vitest | **849/849 (102 files)** (845 + 4: the 21-box panel case + the creds trio) |
| e2e:full | **63/63 under the per-run generated credentials** (the L-04 live proof) |
| `ruff check .` | **0 tree-wide** |
| `make lint-mechanical` | **0** |
| `make format-check` | **0** (362 files — the P98 Docker-gate file's pre-existing drift found and fixed: its two long strings, the P98 session's own blind-spot class) |
| mypy ratchet | **595/823, measured FLAT** (the +1 the new serializer method introduced — the missing `dict[str, str]` type parameter — fixed in-sprint) |
| mobile-nav | **17/17** + translate — the THIRTY-SEVENTH consecutive sprint, **no TailwindCSS v4 bug** |
| rls_smoke | **13/13 as `ledgersg_app`** |
| build:server + prod-CSP-smoke | green + **5/5** |
| corpus-truth | the manifest moved: backend **1526 → 1536**, web **845 → 849**, badge **2434 → 2448**; the six surfaces in the same batch |
| schema gates | the version header 1.2.7 → **1.2.8** (the P18 gate derives it from the changelog); the DEPLOYMENT §13 ladder gains the v1.2.7 → v1.2.8 step |
| env sweep | **zero drift** (the e2e runner's `E2E_DEMO_UEN` is run-generated, never stored — documented in the web template) |
| screenshots | **848-855** pixel-verified (the standing surfaces on the reset canonical substrate) |

## 4. The honest notes

- **No Docker change this sprint** (the plan's standing decision): the P98
  turnkey stack stands; the four static stack gates (P93/P94/P95/P98) re-ran
  green in the suite; the health check's 31-object probe is column-count
  invariant.
- The four fixture updates (p18/p14/P17/immutability) are the schema change's
  pin-shares, not regressions — each fixture's INTENT is unchanged; they now
  honour the derived-box identities the DB enforces.
- The pre-existing `format-check` drift in the P98 Docker-gate file was found
  by this sprint's gate run and fixed mechanically — the P98 session's
  "format-check 0" claim did not hold for that file (the same class as the
  P98 session's own I001-at-HEAD opener).
- The per-run e2e user rows remain in the dev database after each run
  (documented dev-only residue); the run's credential material expires at
  teardown (the refresh-token blacklist).
- The statutory box semantics were corroborated across the IRAS myTax F5 help
  surface and three secondary sources (ABSS, NetSuite, Xero) fetched this
  session — no box label was invented from memory.
