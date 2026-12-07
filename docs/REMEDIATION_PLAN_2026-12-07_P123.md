# Remediation Plan — P123: the tax-code catalogue (audit 1's M-01)

> **Date:** 2026-12-07 · **Sprint:** P123 · **Session:** 265
> **Source register:** audit 1
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_1.md`),
> finding M-01 re-validated against the **P122-remediated** codebase
> (HEAD `191cd64c`, schema v1.2.23) BEFORE this plan was written.
>
> **Baseline reproduced before any change:** backend **2031** (run 1,
> 60.95s; the ×2 confirmation rides the post-change gate) · tsc 0 ·
> mobile-nav **17/17 — the 72nd consecutive verdict: NO TailwindCSS v4
> bug** · the stack survived with its processes (the twelfth
> consecutive session: PG 17 :5432, backend :8000 health 200, web
> :3000).

## 0. The validation ledger

**M-01 (audit 1, Medium) — CONFIRMED, and worse than filed.** The
finding: "Tax-code catalogue: gaps and two sources of truth … one
authoritative seed (the SQL) … Add a parity test. Extend the reserved
list to all system codes. Add `DS`, `ES33`/`ESN33`, `NG` and `ME` with
F5 mappings and tests." Verified live against the v1.2.23 tree:

1. **Two sources:** `tax_code_service.py`'s module-level
   `IRAS_TAX_CODES` (8 codes: SR ZR ES OS TX IM BL NA) vs the schema
   seed's 13 current system codes (SR ZR ES OS TX TX-E BL ZP EP OP RS
   TX-RE NA). The audit's diff holds exactly: `IM` is Python-only
   (23 per-org copies across the seeded orgs, zero system rows);
   `ZP EP OP RS TX-RE TX-E` are SQL-only.
2. **The `ES` mismatch is systemic, not one code:** the CREATE TABLE
   declares `is_gst_charged BOOLEAN NOT NULL DEFAULT TRUE` (line 701,
   "Added for model alignment") and **no seed INSERT ever sets it** —
   ALL 13 current system rows carry the blind default `t`, so the
   `?is_gst_charged=false` API filter (a live query param in
   `gst/views.py`) returns nothing, and the exempt/out-of-scope codes
   are indistinguishable from the 9% ones. The Python constant's
   per-code values (ES/OS/NA `False`) are the real semantics; the DB
   row is the bug.
3. **The system rows' `name` is NULL** for all 13 — the seed INSERTs
   never set it either (the model + the org seed + the API surface
   all carry `name`).
4. **The reserved guard covers only the 8 Python codes** — an org can
   create a custom `RS` / `TX-RE` / `ZP` that shadows the system code
   (the audit's exact gap).
5. **The missing codes (the roadmap note: "Confirm catalogue against
   IRAS first"):** the IRAS primary page is not fetchable from this
   sandbox; the operational vendor implementation of the IRAS list
   (NetSuite's Singapore GST tax codes, quoting the code definitions)
   confirms **DS** ("the GST Act provides that a supply has taken
   place even though no goods or services are provided" — a
   standard-rate SALES code), **ES33** ("Exempt supplies made under
   Regulation 33"), **ESN33** ("Exempt supplies that are not covered
   under Regulation 33"), and **ME** ("Goods imported under the Major
   Exporter Scheme and Third Party Logistics Scheme" — 0%, imports
   with GST suspended). **`NG` does NOT exist in the sourced
   catalogue** (the closest is `NR`, non-registered purchases) — the
   audit marked the list "Assumed pending confirmation", and NG is
   hereby scoped OUT honestly. The F5 box mappings for the four
   verified codes follow the repo's own established box model
   (SR→1/6, ZR→2, ES→3, TX/ZP→5/7) + the P120 RC doctrine ("Box 1 the
   deemed supply, Box 6 the output tax").

## 1. The design (schema v1.2.24 — seed data only, 35/117 unchanged)

- **Single source — the SQL seed, read from the DB at runtime.** The
  module-level `IRAS_TAX_CODES` dict is replaced by a lazy, cached
  `get_system_tax_codes()` accessor over the live system rows
  (`org_id IS NULL`, the current band, `is_active`, not deleted). The
  three consumers read it: (a) `create_tax_code`'s reserved guard — a
  live query, so the reservation automatically covers **every system
  code** (18 after this sprint), not a hand-list; (b)
  `seed_default_tax_codes` — copies the same deliberate 8-code core
  (SR ZR ES OS TX IM BL NA, the P109 scope note) from the system rows
  instead of the constant; (c) `get_iras_tax_codes_info` — from the
  rows. No import-time DB access (the lazy cache); `gst/services/__init__.py`'s
  re-export updated. Drift becomes structurally impossible: one
  storage.
- **The seed corrections:** every current-catalogue INSERT gains
  `is_gst_charged` (the real per-code value — the blind default is
  retired) and `name`. Per-code semantics: `t` for SR ZR TX IM BL ZP
  RS TX-E TX-RE (the GST machinery applies, including zero-rating at
  0% per the Python's own ZR precedent); `f` for ES OS EP OP NA.
- **The idempotent correction UPDATE for existing hosts** (the §13
  ladder rung, the P120-RS precedent): system rows' `is_gst_charged`
  per code + `name` backfilled; org-scoped copies untouched (they
  were seeded from the Python constant with the correct values).
- **IM joins the system catalogue** (9%, input, claimable, Box 5/7 —
  the Python's own IM shape): importers stop depending on per-org
  copies.
- **Four new system codes, vendor-verified:** `DS` (9%, output, Box
  1/6 — a deemed supply is a standard-rated supply; the P120 RC
  doctrine's own boxes), `ES33` + `ESN33` (0%, output, Box 3 — the
  exempt split the Peppol mapper comments call distinct),
  `ME` (0%, input, Box 5, no tax box, `is_gst_charged` FALSE — under
  MES the GST is suspended at customs, no charge event;
  `is_claimable` TRUE per the ZP shape).
- **No `NG`** — unsourceable; registered as pending with the audit's
  own caveat.
- **No table, no view, no policy, no enum change: 35 domain objects /
  117 policies UNCHANGED** (seed DML only). Schema v1.2.23 →
  **v1.2.24**, the changelog row, the §13 ladder rung, the version
  pins in-step (NINE sites now: p103/p107/p108/p109/p110/p111/p120/
  p121/p122).

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/gst/test_tax_code_catalogue_parity_p123.py` (NEW,
  ~14 tests). RED pins: the 18-code current system set; every code's
  flags + F5 boxes + non-NULL name (the literal catalogue spec — the
  reviewable parity gate); ES/OS/EP/OP/NA/ES33/ESN33/ME
  `is_gst_charged` FALSE in the DB; no module-level `IRAS_TAX_CODES`
  dict in the service; the reserved guard refuses a custom `RS`,
  `TX-RE`, `DS` (the SQL-only codes the old 8-code guard allowed);
  the org seed copies the system rows (its ES org copy carries the
  system row's values); `?is_gst_charged=false` returns only the
  f-codes; the v1.2.24 header + changelog; 35/117 unchanged.
- **A2 —** the schema v1.2.24 edits (the seed corrections + the new
  rows + the correction UPDATE + header + changelog), the service
  rewrite (the accessor + the three consumers), the `__init__.py`
  export, the nine pin in-steps, the §13 rung.
- **A3 —** the docs: DEPLOYMENT (the v1.2.24 rung + the P123
  preamble), CHANGELOG, the manifest + the six surfaces, README
  (v0.8.8), AGENTS/CLAUDE heads, the API guide (3.57.0 — the
  tax-code list/`is_gst_charged` filter semantics + the new codes),
  both posters, the sandbox skill, `.env.example` (the P123 entry),
  the worklog, the session_265 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (2031 + ~14) · vitest (no web-source change) · tsc 0
· eslint 0 errors · ruff 0 tree-wide · mypy ratchet ≤823 (no findings
on the sprint's lines) · **e2e:full 81/81 ×2** (truncate
/tmp/backend.log first — the §7a lesson; never concurrent with
pytest) · rls_smoke 13/13 · the corpus gate (manifest bumped FIRST) ·
the Docker static gates · the env sweep · the mobile-nav probe (the
73rd verdict) · the screenshots (the session-265 set) · the schema
gates (v1.2.24 header + changelog + the §13 rung; 35/117 unchanged).

## 4. Registered forward (deliberately not executed)

The F5-panel UI note for the fallback count · the fallback-row
exclusion/gating legs (data remediation) · H-03 MFA/TOTP + step-up ·
M-02 the BDR/Tourist-Refund disclosure decision · M-03 the
audit-coverage extension · M-04 the superadmin central helper · the
stamp-before-status reorder (the §11e full-freeze enabler) · the
M-06/L-06 doc archival · H-05 the changed_fields window disclosure ·
audit-2 M-04/M-05/M-07 · F-13 · the IRAS primary-source
re-verification of the catalogue (when the sandbox can reach IRAS) ·
the live Docker build proof · the live InvoiceNow AP round-trip ·
IRAS API filing.
