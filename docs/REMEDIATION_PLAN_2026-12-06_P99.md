# LedgerSG Remediation Plan P99 — The F5 Completion Batch (A11: Boxes 16–21 + the Whole-Dollar Filing Presentation) + L-04 (the Per-Run E2E Credentials)

**Date:** 2026-12-06 (session 218/219)
**Inputs:** the two independent audit reports (`..._1.md`, `..._2.md` — the register items re-validated in code this session) + the P98 report's forward register (§4)
**Prior:** P98 (`b2d3156b` + the session-217 log commits, pushed; the golden-test batch + the Docker agent ergonomics)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first; the SQL-First architecture (schema v1.2.7 → **v1.2.8** this sprint); `skills/` excluded from every gate.

## 0. The environment + the baseline (re-verified this session)

The SURVIVING-STACK re-entry (no recycle loss): PG 17 on 5432 (31 domain objects /
103 policies — the documented state), Redis 7.2.5 on 6379, both dev servers (backend
:8000 answering `/api/v1/health/`, web :3000), the venv, node_modules. The canonical
demo substrate RELOADED (it had been lost — 0 orgs on entry; the idempotent
`scripts/bootstrap_demo_substrate_session40.sh` re-ran all five steps green).
**Baseline BEFORE any change:** pytest **1526P/0F/0S** (41.86s — exactly the P98
recorded state). vitest/mobile-nav/env-sweep re-run as part of the gate (below).

## 1. The audit validation (every register item, in code, TODAY)

**The P98 seams spot-verified in code** (the surviving-stack entry — no drift):
`_initial_fx_recognition` + `_post_fx_recognition` with the control-account leg,
`booked_base` read, the base-column reads in `journal_service`/`account_service`, the
`seed`/`manage` orchestrator subcommands, the P98 static gate — all present at HEAD.

**Closed by prior sprints and re-verified (no action):** the P95–P98 register (§1 of
the P98 plan — unchanged this session).

**Open (validated in code TODAY, the P99 scope):**

- **A11 (report 1) / the F5 Boxes 16–21 — CONFIRMED at every layer.** The schema
  models 15 boxes: `gst.return` DDL stops at `box15` (database_schema.sql:740), the
  model stops at box15 (`gst_return.py:81`), the serializer's `boxes` payload carries
  15 keys, `OVERRIDABLE_BOX_FIELDS` allows 13, the SQL function
  `gst.compute_f5_return` INSERTs 15 (its comment says "all 15 boxes"), and the web
  `F5_BOX_LABELS` panel renders 10. The whole-dollar filing presentation layer is
  absent everywhere. **Statutory truth (corroborated across IRAS's own myTax F5 help
  surface + ABSS/NetSuite/Xero box tables, fetched this session):** Box 16 = value of
  imported low-value goods supplied as a redeliverer / electronic-marketplace
  operator on behalf of third-party suppliers; Box 17 = value of the filer's OWN
  supply of imported LVG subject to GST; **Box 18 = net GST per Box 8 (derived)**;
  Box 19 = deferred import GST payable; **Box 20 = Box 18 + Box 19, the total tax to
  be paid to / claimed from IRAS (derived)**; Box 21 = total value of goods imported
  under the scheme. IRAS filing practice (the F7 concession guidance): non-tax VALUE
  boxes (1, 2, 3, 5, 13, 14, 15, 16, 17, 21) are filed in whole dollars — cents
  dropped, not rounded — while tax boxes keep their exact figures.
- **L-04 (report 2) / the per-run E2E credentials — CONFIRMED.** Fifteen spec files
  carry the hardcoded fallback `process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg"` /
  `?? "demo1234pass"`; `test:e2e:full` passes no credentials; the substrate
  bootstrap honours the env pair (so a generated pair bootstraps a fresh user+org+data
  with zero script change); `auth/logout/` exists for the teardown blacklist;
  `members.spec.ts` reads the env email for its visible assertion (stays correct
  under a per-run pair).

**Registered forward (validated, deliberately not executed — with reasons):**
A14 (account security — a workstream of its own: reset/verify flows), M-03 (PDPA —
ditto: inventory + consent + export/erase), **A18 (the number-at-approval move —
blast radius validated this session: `quotes.spec.ts:303-338` pins `QT-\d+` on the
DRAFT quote heading and `INV-\d+` on the converted invoice, and the numbering at
draft is pinned across invoices/credit-notes specs; moving the legal number to
approval is a deliberate user-visible contract change that deserves its own sprint,
not a tail-end of this one)**, M-06 (single-source DDL), M-07 (retention matrix),
M-08 (IRAS ack reconciliation), F-13, the live Docker build-and-boot proof.

## 2. The plan (TDD, RED-first)

### T1 — schema v1.2.8: the F5 box16–box21 columns + the status-gated derived CHECKs

**The DDL (database_schema.sql):**
- `CREATE TABLE gst.return` gains `box16_lvg_marketplace`, `box17_lvg_own_supply`,
  `box18_net_gst_copy`, `box19_deferred_import_gst`, `box20_total_tax`,
  `box21_imports_under_scheme` — all `NUMERIC(19,4) NOT NULL DEFAULT 0`, comments
  naming the IRAS box contract.
- Two new status-gated CHECKs beside `chk_box4_total`/`chk_box8_net`:
  `chk_box18_net` (status = 'DRAFT' OR box18 = box8) and `chk_box20_total`
  (status = 'DRAFT' OR box20 = box18 + box19) — the derived-box identities enforced
  exactly as the existing pair are.
- The idempotent ALTER block (the existing-database path, per the file's own
  convention): six `ADD COLUMN IF NOT EXISTS` + `DROP CONSTRAINT IF EXISTS` +
  `ADD CONSTRAINT` for the two CHECKs.
- `gst.compute_f5_return` INSERT extended: `box18` = the computed box8 value,
  `box20` = box18 + 0 (box19 has no computed source — manual) — else the INSERT
  violates the new CHECK at status 'COMPUTED'. Its comment moves from "all 15
  boxes" to all 21.
- The header Version → **1.2.8** + the VERSION CHANGELOG entry (the v1.2.7 ladder's
  own convention; the P18 gate derives the header from the changelog — it fails
  structurally if they disagree).
- **Both databases re-loaded from the file** (the documented full-wipe convention:
  DROP SCHEMA CASCADE + CREATE; `manage.py migrate` for the framework tables on
  dev; the substrate re-bootstrapped; 31/103 re-verified).

**RED tests (`tests/invariants/test_f5_boxes_16_21_p99.py`):**
1. The six columns exist on `gst.return` and the two new CHECKs exist in
   `pg_constraint` (the DB-shape proof, the `test_numeric_capacity` precedent).
2. The compute contract: `generate_f5` on a book with standard-rated supplies →
   `box18 == box8` exactly and `box20 == box18` (box19 = 0) — the derived boxes
   are WRITTEN, not left to the DB default.
3. The SQL function's INSERT survives the CHECKs: `SELECT gst.compute_f5_return(...)`
   for a fresh period → the row's box18 equals its box8.
4. The CHECK enforcement: `UPDATE gst.return SET box18 = box8 + 1` on a COMPUTED row
   → `IntegrityError` (the status-gated identity bites).
5. The filing path: filing with manual boxes 16/17/19/21 + `override_reason` →
   persisted; `box20` recomputed to `box18 + box19` AFTER the box19 override lands
   (the derived boxes always follow the filed figures — the box4/box8 precedent).
6. The allow-list: `box18`/`box20` in a filing override → 400 invalid box name
   (derived boxes are never filer-settable); boxes 16/17/19/21 accepted.

### T2 — the Python truth: the model, the service, the serializer's filing presentation

- `gst_return.py`: the six fields (db_column-exact, the model-as-mirror convention)
  with the IRAS box comments; the header comment moves to 21 boxes.
- `return_service.py`: `OVERRIDABLE_BOX_FIELDS` += box16/box17/box19/box21 (the
  manual-entry boxes with evidence — A11's own fix); `generate_f5` writes
  box18/box20 after the box8 computation; `file_return` recomputes box18 + box20
  beside the existing box4/box8 recompute block.
- `serializers.py` (GSTReturnDetailSerializer): `get_boxes` carries all 21 keys;
  a new `filing_amounts` method field — the whole-dollar FILING presentation for
  the ten value boxes (1, 2, 3, 5, 13, 14, 15, 16, 17, 21 — cents dropped toward
  zero, the IRAS F7-concession filing practice) with the exact figures kept in
  `boxes`; tax boxes keep exact cents. ADDITIVE to the payload (the P17 contract
  test pins the existing keys — none renamed, none removed).

**RED tests (the same file):**
7. The detail payload: 21 box keys; `filing_amounts.box1` = "1234" for a stored
   1234.56 (whole dollars, cents dropped) while `boxes.box1` stays "1234.56"; the
   tax boxes (6/7/8/18/19/20) carry exact figures in `filing_amounts`.
8. A whole-dollar edge: 0.99 → "0" (dropped, never rounded up), −0.99 → "0" hmm —
   negative value boxes truncate toward zero (documented in the test docstring).

### T3 — the web F5 panel: the full 21-box form

- `reports-client.tsx`: `F5_BOX_LABELS` extended from 10 to the full 21 — the
  scheme boxes (9–12, 15, 16, 17, 19, 21) labelled with their IRAS names and the
  derived pair (18, 20) marked "(= Box 8)" / "(= 18 + 19)". The panel renders
  `—` for absent keys exactly as it does today (the backend payload is additive).
- A vitest case pinning the 21-label panel (the `reports-page.test.tsx` companion).

### T4 — L-04: the per-run E2E credentials with teardown expiry

- **The seam:** `apps/web/e2e/creds.ts` — `runEmail()`/`runPassword()` read
  `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` from env with **no hardcoded fallback**
  (a missing pair is a visible error, never a silent demo login).
- **The sweep:** the fifteen spec files' `?? "demo@ledgersg.sg"` / `?? "demo1234pass"`
  fallbacks replaced by the seam (mechanical; `members.spec.ts`'s visible-email
  assertion reads the env pair and stays correct).
- **The runner:** `test:e2e:full` becomes a small wrapper that (1) generates the
  per-run pair (`e2e-<timestamp>-<rand>@ledgersg.sg` + a random password, never
  committed), (2) bootstraps the substrate with the pair (the script is already
  env-driven — a fresh user+org+full substrate per run), (3) runs Playwright with
  the pair in env, (4) tears down: login + `auth/logout/` (the refresh-token
  blacklist — the run's credential material expires at teardown; the per-run user
  row remains in the dev database, documented dev-only residue).
- **The proof:** `npm run test:e2e:full` green **63/63 under the per-run user** —
  the suite's data contract holds on a fresh org (the substrate guarantees every
  surface the specs assert against).
- A vitest case pins the creds seam (env → the pair; no env → the explicit error).

## 3. The verification gate (POST-change, the full table)

pytest (full suite, ×2 — the corpus manifest moves **1526 → 1526+N**) · vitest
(845 → 845+N) · `ruff check .` 0 tree-wide · `make lint-mechanical` 0 ·
`make format-check` 0 · mypy ratchet 595 FLAT (or measured-justified) · env sweep
zero drift · mobile-nav **17/17** + translate (the standing TailwindCSS-v4 watch —
the thirty-SEVENTH consecutive sprint) · rls_smoke 13/13 as `ledgersg_app` ·
e2e:full **63/63 under the per-run credentials** · the corpus manifest move + the
six surfaces · the schema gates (the version header + the changelog entry) ·
screenshots (the session block, pixel-verified) · the Docker static gates re-run
green (the P93/P94/P95/P98 set — unchanged this sprint unless the health probe's
31-object assertion needs the new columns; it does not — 31 tables stays 31).

## 4. The standing briefs

Docker: no compose/orchestrator change this sprint (the P98 turnkey stack stands;
the health check's 31-object probe is column-count-invariant). Docs: the P99
report + session_218 + the worklog entry + the README/AGENTS/CLAUDE status heads +
the DEPLOYMENT ladder (v1.2.8) + the API guide 3.33.0 addendum (the F5 payload
additions + the filing_amounts presentation + the F5 21-box truth) + both posters'
stat counters + the dev-sandbox skill's §5/§8 numbers. `.env.example`: zero new keys
expected (the e2e pair is run-generated, never stored).
