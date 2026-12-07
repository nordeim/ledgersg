# Remediation Plan — P120: the reverse-charge attribution (H-01)
# + the FX-fallback disclosure (H-02) — the F5 statutory-correctness
# completion

> **Date:** 2026-12-07 · **Sprint:** P120 · **Session:** 262
> **Source registers:** audit 1
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_1.md`) and
> audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_2.md`),
> findings re-validated against the **P119-remediated** codebase (HEAD
> `4b54d6cb`, schema v1.2.20) BEFORE this plan was written.
>
> **Baseline reproduced before any change:** backend **1997** (run 1,
> 56.70s; the ×2 confirmation rides the post-change gate) · tsc 0 ·
> mobile-nav **17/17 — the 66th consecutive verdict: NO TailwindCSS v4
> bug** · the stack survived with its processes (the ninth consecutive
> session: PG 17 :5432, Redis, backend :8000 health 200, web :3000,
> /tmp/backend.log 15 MB — under the §7a OOM threshold).

## 0. The validation ledger

### The P119 forward register, re-validated against the v1.2.20 tree

The two audits' remaining statutory P0/P1 items — **audit 1 H-01 (the
RS reverse-charge over-claim)** and **audit 2 H-02 (the silent F5
FX-fallback)** — are both live and both F5-engine items. Both audits
were re-validated this session, leg by leg:

1. **H-01 (audit 1) — CONFIRMED, still live at v1.2.20.** The seed
   (`database_schema.sql:3274`) carries `RS` with
   `is_claimable = TRUE`, so `get_f5_box_amounts` adds the FULL RC GST
   to Box 7 (`tax_box == 7 and is_claimable`), while the P109
   apportionment machinery covers only the `TX-RE` residual pool.
   Reverse charge applies **only to businesses not entitled to full
   input-tax recovery** (a partially-exempt filer) — the full
   code-claim overstates Box 7 and understates Box 8 (net GST
   under-declared). The audit's own verification: "A real RC business
   will under-declare net GST (Box 8)."
   The engine seam for the fix already exists and is green:
   `if is_residual: boxes["residual_input_tax"] += gst_amount` (the
   P109 pool) + the return-level standard method
   (`return_service.py:329-347`: residual × rate →
   `box7_input_tax_claimable += apportioned`). The RS surface is
   SQL-only (the Python `IRAS_TAX_CODES` org-seed deliberately stops
   at its 8 core codes and does NOT include RS — verified by grep;
   the org-creation path is unaffected).
2. **H-02 (audit 2) / L-02 (audit 1) — CONFIRMED, still silent.**
   `get_f5_box_amounts` reads
   `SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount))` —
   unstamped (pre-P82 or direct-created) rows fall back to the
   TRANSACTION-currency column with no signal to the filer; for an FX
   document that misstates every SGD box. The P95/P82 stamping covers
   all legal paths, but legacy rows and out-of-band writers still
   produce the fallback shape. The audit's fix: "make the fallback
   loud (count + surface)".
3. The rest of the register (H-03 MFA, H-04 the period-lock trigger,
   M-01 the catalogue parity, M-03/M-04/M-05, H-05, F-13, the doc
   archival, the live Docker/AP proofs) stays as registered — none is
   executable this session (external services, or their own
   multi-sprint surfaces per the P119 plan's forward ledger).

### The scope decision

**P120 executes the two F5 statutory-correctness items as one
coherent sprint** — both were the audits' top remaining statutory
findings, both ride the same `get_f5_box_amounts`/`generate_f5`
surface, and the RS fix composes with the existing P109 machinery
(the audit's own recommended fix: "feed the residual part into the
existing standard-method apportionment. Default RC input tax to not
claimable until attributed"). The FX-fallback disclosure lands as the
backend loud-surface (the count + the response payload); the F5-panel
UI note is registered forward (a web-source change would move vitest
counts and deserves its own pass).

## 1. The design

### A. The RS reverse-charge attribution (schema v1.2.21)

The `RS` code becomes a **residual** code (the TX-RE precedent):
`is_claimable = FALSE` (fail-closed — RC input tax never enters Box 7
by code) + `is_residual_input_tax = TRUE` (the RC GST flows to the
P109 residual pool, apportioned at return compute by the standard
method: taxable/total supplies, the whole-percent rate). The
self-charge mechanics (Box 14 the RC amount, Box 1 the deemed supply,
Box 6 the output tax) are UNCHANGED — the audit's fix changes only
the input-tax attribution.

- **The seed** (line 3274): `is_claimable` TRUE → FALSE.
- **The idempotent P120 block** (fresh installs + the ladder): 
  `UPDATE gst.tax_code SET is_claimable = FALSE,
  is_residual_input_tax = TRUE WHERE code = 'RS' AND (is_claimable =
  TRUE OR is_residual_input_tax = FALSE)` — covers the system row AND
  every org-scoped RS copy (existing hosts re-run via the §13 ladder
  rung; the WHERE makes the second pass a no-op).
- **The audit's RED example**, exactly constructible: SR sales
  5,500 + ES sales 4,500 + an RS purchase 5,000 → Box 1 = 10,500
  (incl. the 5,000 deemed supply), Box 3 = 4,500, taxable = 10,500,
  total = 15,000 → **rate = 70%**; the RC GST 450 → Box 6 = 450,
  residual pool = 450 → **Box 7 = 315** (the audit's own numbers).
- Schema discipline: version bump v1.2.20 → v1.2.21, the changelog
  row, the §13 ladder rung, both dev databases updated, the version
  pins moved in-step (the derived-version doctrine), 35/117
  UNCHANGED (a data-level UPDATE — no tables, no columns, no
  policies).

### B. The FX-fallback disclosure

`get_f5_box_amounts` gains a `legacy_fallback_rows` count — the
number of contributing rows whose base columns are unstamped
(`COALESCE(dl.base_line_amount, 0) = 0`, the exact rows the
transaction-currency COALESCE fallback reads) — returned alongside
the boxes; `generate_f5` copies it onto the return row's compute
response payload so the filer (and the e2e/read surfaces) can see
when a period's figures ride legacy fallback data. The count is
disclosure-only: no figure changes (the fallback arithmetic stays —
the audit's "excluding fallback rows or gating behind REVIEWED" legs
are registered forward as data-remediation work, not this sprint).

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/gst/test_rc_apportionment_p120.py` (NEW, ~8 tests):
  the audit's exact example (rate 70% → Box 7 = 315, NOT the full
  450); the fail-closed default (no apportionment context → Box 7
  excludes the RC GST entirely until the standard method apportions);
  the self-charge unchanged (Boxes 14/1/6); the stored workings
  (residual_input_tax/apportionment_rate/apportioned_input_tax); the
  100%-recovery case (fully taxable → the full 450 recovered through
  the apportionment, never by code); the schema pins (the seed's
  is_claimable=FALSE + the P120 UPDATE block + the v1.2.21 header +
  the changelog row).
- **A2 —** the schema edits (v1.2.21) + both DBs + the §13 rung + the
  version-pin in-steps.
- **A3 —** the blast-radius sweep: the tie-out/GOLDEN/reconciliation
  suites that pin the old full-claim shape get honest in-step updates
  (the RC input tax is apportioned, not code-claimed).
- **B1 —** `tests/gst/test_f5_fallback_disclosure_p120.py` (NEW,
  ~4 tests): the count is present and 0 on a fully-stamped period;
  the count fires on an unstamped legacy row; generate_f5 carries it
  in the payload; the SQL's FILTER shape pins the arithmetic.
- **B2 —** the engine + return-service payload implementation.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1997 + ~12) · vitest 920 (no web-source change) ·
tsc 0 · eslint 0 errors · ruff 0 tree-wide · mypy ratchet ≤ 690/823 ·
**e2e:full 81/81 ×2** (truncate /tmp/backend.log first — the §7a
lesson; never concurrent with pytest) · rls_smoke 13/13 · the corpus
gate (manifest bumped FIRST) · the Docker static gates · the env
sweep (no new Django settings) · the mobile-nav probe (the 67th
verdict) · the screenshots (the session-262 set, 1200-1207) · the
schema gates (v1.2.21 header + changelog + the §13 rung; 35/117
unchanged).

## 4. Registered forward (deliberately not executed)

The F5-panel UI note for the fallback count · the fallback-row
exclusion/gating legs (data remediation) · H-04 the period-lock DB
trigger (the P15 item) · H-03 MFA/TOTP + step-up · M-01 the
tax-code catalogue parity (one source + the IRAS catalogue re-fetch)
· M-03 the audit-coverage extension · M-04 the superadmin central
helper · M-05 the role-password hardening · the stamp-before-status
reorder (the §11e full-freeze enabler) · the M-06/L-06 doc archival ·
H-05 the changed_fields window disclosure · audit-2 M-04/M-05/M-07 ·
F-13 · the live Docker build proof · the live InvoiceNow AP
round-trip · IRAS API filing.
