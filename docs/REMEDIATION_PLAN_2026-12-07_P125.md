# Remediation Plan — P125: the fallback-filing REVIEWED gate + the SGD history backfill (audit 2's H-02 remaining legs)

> **Date:** 2026-12-07 · **Sprint:** P125 · **Session:** 267
> **Source register:** audit 2's H-02 — "Fix by making the fallback loud
> (count + surface), **excluding fallback rows or gating behind
> REVIEWED, adding a regression test, and backfilling history**." P120
> landed the loud half (the count + the disclosure log + the column),
> P124 landed the surface half (the F5-panel note). The register's top
> item since P121: the remaining two legs — the REVIEWED gate + the
> history backfill. Re-validated against the **P124-remediated**
> codebase (HEAD `06000fb3`, schema v1.2.24) BEFORE this plan was
> written.
>
> **Baseline reproduced before any change:** backend **2059** (run 1,
> 59.35s) · tsc 0 · mobile-nav **17/17 — the SEVENTY-SIXTH consecutive
> verdict: NO TailwindCSS v4 bug** · the stack survived with its
> processes (the FOURTEENTH consecutive session).

## 0. The validation ledger

**The seam (verified live, every leg):**

1. **The finding:** `get_f5_box_amounts` reads
   `SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount))` —
   unstamped rows fall back to the transaction-currency amount; for FX
   documents that misstates every SGD box. P120/P124 made it loud and
   visible (the count, the log, the panel note) but **the arithmetic
   and the filing path are unchanged**: a fallback-riding return can
   still be filed straight from COMPUTED with no human review.
2. **The lifecycle:** DRAFT → COMPUTED → REVIEWED → FILED → AMENDED
   (return_service.py:7). `review_return` (:385) is the explicit human
   transition; `file_return` (:409) enforces the P108 gate — **box
   overrides** require REVIEWED (:478-490) but **plain filings of the
   computed figures stay review-free**. The P108 house pattern is the
   template: "the REVIEWED status is the gate that already existed
   unrouted-for-<the seam>".
3. **The currency split:** the document carries `currency`
   (default 'SGD') + `exchange_rate` (default 1.0)
   (invoice_document.py:58-60); the P82 stamping writes
   `base_* = money(amount * doc_rate)` for every line on posting
   (journal_service.py:680-686). For an SGD document the rate is 1.0
   — **an unstamped SGD row's `line_amount` IS its correct SGD base
   amount**; only unstamped FX rows truly misstate. The dev DB is
   fully stamped (0 unstamped rows, live count verified), so the
   backfill is for legacy hosts — exactly the audit's "backfilling
   history" leg.
4. **The version gates:** 10 test files pin the schema header at
   v1.2.24 (the P123 in-step family) — a v1.2.25 rung must bump them
   in-step.

## 1. The design (the two legs, TDD RED-first)

- **A. The gate — `file_return` refuses fallback-riding plain
  filings.** Under the row lock, after the P108 boxes gate: when
  `gst_return.legacy_fallback_rows > 0` and the status is not
  REVIEWED, refuse — the message names the count, the consequence
  (unstamped rows; for FX documents the SGD boxes may be misstated)
  and both exits (the review transition POST /gst/returns/{id}/review/
  — the explicit human acknowledgment — or re-stamp the documents +
  recompute, which shrinks the count to 0 and reopens the plain
  path). Box-override filings are already REVIEWED-gated (P108,
  unchanged); `legacy_fallback_rows = 0` returns keep the plain
  review-free path (the normal case — no behavior change).
- **B. The backfill — schema rung v1.2.25.** The idempotent UPDATE in
  the §13 accumulated-migration ladder: stamp
  `base_line_amount = line_amount`, `base_gst_amount = gst_amount`,
  `base_total_amount = total_amount` for unstamped lines whose
  document's `currency = 'SGD'` — the provably-correct 1.0-rate rows.
  **FX documents' unstamped lines are deliberately NOT stamped** (the
  historical rate is unknowable post-hoc; those rows stay governed by
  the count + the new gate — the honest conservative cut, no invented
  rates). The header (line 6) + the VERSION CHANGELOG entry + the
  §13 rung; the 10 version-gate files bump in-step. **No table, no
  view, no policy change: 35/117 unchanged (data DML only).**
- **C. The tests.** NEW `tests/gst/test_fallback_filing_gate_p125.py`
  (the P108 test file's fixture pattern — computed_base with
  `legacy_fallback_rows=N` + reviewed_base): the plain-file refusal
  naming the review route; the REVIEWED path files; the 0-count path
  stays review-free; the boxes-override path unchanged. NEW
  `tests/gst/test_sgd_base_backfill_p125.py`: the rung's SQL —
  extracted from database_schema.sql by its anchor (the drift pin —
  the rung must exist in the schema file) — stamps an unstamped SGD
  row (all three base columns) and leaves an unstamped FX row
  untouched (the conservative cut pinned).
- **D. The count semantics:** the compute's `legacy_fallback_rows`
  COUNT (`base_line_amount = 0 AND line_amount <> 0`) shrinks to
  exactly the unbackfillable FX rows on any host that runs the rung —
  the gate + the P124 note then govern only the truly-misstatable
  rows. The dev DB: zero rows either way (verified live).
- **E. No web change:** the P124 panel note already surfaces the
  count; the File button's 400 toast carries the gate's message (the
  house error-surfacing pattern). Vitest stays 922; the e2e corpus
  files no fallback-riding return (the substrate is stamped), so
  e2e stays 81.

## 2. The work items (TDD, RED-first)

- **A1 —** the RED gate tests (test_fallback_filing_gate_p125.py).
- **A2 —** the gate edit in `file_return` (+ the in-step review of the
  P108 validation-order contract: names → reason → boxes-gate → the
  fallback-gate).
- **B1 —** the RED backfill tests (test_sgd_base_backfill_p125.py:
  the anchor-pin + the two-row semantics).
- **B2 —** the v1.2.25 rung (the §13 ladder UPDATE + the header + the
  VERSION CHANGELOG) + the 10 version-gate in-steps + the §13
  drift-gate check.
- **C —** the docs: DEPLOYMENT (the P125 preamble + the v1.2.25
  upgrade-rung note), CHANGELOG, the manifest + surfaces (schema
  v1.2.25 + the rung count), README (Backend v0.8.10 + the gate row),
  the AGENTS/CLAUDE heads (CLAUDE 2.122.0), the API guide (3.59.0 —
  the file endpoint's 400 contract), both posters, the sandbox
  skill's §8 + §13 numbers, the `.env.example` P125 entry (no new
  variable — re-verified), the worklog, the session_267 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2067+ = 2059 + the 8 new**) · vitest **922**
(unchanged, re-run) · tsc 0 · eslint 0 · ruff 0 tree-wide · mypy
ratchet ≤684 · **e2e:full 81/81 ×2** · rls_smoke 13/13 · the corpus
gate (manifest bumped FIRST) · the Docker static gates · the env
sweep · the mobile-nav probe (the SEVENTY-SEVENTH verdict) · the
screenshots (the session-267 set) · the schema gates (v1.2.25 header
+ §13 + changelog + the 10 version pins).

## 4. Registered forward (deliberately not executed)

H-03 MFA/TOTP + step-up (the long-term register) · M-02 the
BDR/Tourist-Refund disclosure decision · M-03 the audit-coverage
extension (audit 1's next roadmap Medium) · M-04 the superadmin
central helper · the stamp-before-status reorder (the §11e full-freeze
enabler) · the M-06/L-06 doc archival · H-05 the changed_fields window
disclosure (audit 2's remaining P1) · audit-2 M-04/M-05/M-07 · F-13 ·
the IRAS primary-source re-verification of the catalogue (when the
sandbox can reach IRAS) · the live Docker build proof · the live
InvoiceNow AP round-trip · IRAS API filing.
