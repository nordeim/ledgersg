# REMEDIATION PLAN — P281 (2026-12-21, session 568): the component composition + the review row's web rendering

> **The register's deeper rung.** Report 2's **LSG26-M03** offered
> two fix shapes: "preserve component-level amounts/classifications
> for mixed documents, **or** mark the document
> `MIXED_REVIEW_REQUIRED`". P280 landed the marker (the honest
> verdict, the position's exclusion bucket); this wave lands the
> FIRST shape — the component composition persisted at the coverage
> row, so a MIXED row carries its full evidence for the operator's
> resolution (the composition is no longer lost).
>
> The second row — **found in this wave's own re-audit of the
> P279/P280 changes** (the standing instruction's baseline pass):
> P280 grew the position's vocabulary (`REVIEW_REQUIRED` + the
> `review_required` counter) but the web's coverage dialog was
> never taught it — the review row renders with NO style mapping
> (the blank badge) and the dedicated counter is INVISIBLE in the
> totals badges (the P271 doctrine's own test — every totals member
> renders — now fails on the new member). The dialog's rows also
> render NO supply-class evidence at all: the composition disclosure
> (Wave A's read) has no surface yet.

## §0 The inputs and the validation pass

| Input | Class | The validated disposition |
| --- | --- | --- |
| The P280 register (`docs/P280_session566_completion_report.md`, re-read in full) | Register | z-mirror (the owner's, no feedback) and Django 6.1 (skipped per instruction) stay REGISTERED. The statutory turnover monitor, the cohort/transaction-date ruling, the IRAS-exception policy beyond F7, the ledger families' retention, the bounded-batch row (0.31s at 1k) stay REGISTERED. The GitHub metadata rows re-validated as the **branch-protection ask (R2's LSG26-M07 / R5's repeat)** — a GitHub repo-settings action, the owner's to perform (a commit cannot set branch protection); stays REGISTERED as an owner action. **The component-level amounts preservation — TAKEN (the headline).** |
| The 8 independent audit reports | Re-audit | No new findings beyond the register; R2's LSG26-M03 first-shape → Wave A. |
| The P280 tree's own gates | Baseline | pytest 4758 / vitest 1377 / e2e 86 (the 45th mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy 3428 / schema v1.2.94 / census 48/157 / badge 6221 — the baseline run re-measured before any change. |
| This wave's own re-audit (the P279/P280 diff surfaces) | The standing instruction | The P280 read-side gap found: the web dialog's `STATUS_STYLES` (7 mappings, no `REVIEW_REQUIRED`), the `BADGES` array (5 counters, no `review_required`), the `CoveragePosition["totals"]` TYPE (6 members, no `review_required`) — the P271 every-totals-member doctrine broken by the P280 backend addition. → Wave B. |

## §1 The remediation waves (executed in this order)

### Wave A — the component composition (schema rung v1.2.94 → v1.2.95, RED-first)

- **A1 (the RED lane):** `apps/backend/tests/peppol/test_coverage_components_p281.py` — (a1) the build writes the components for a mixed document (an SR line + a ZR line: two families, the net + gst amounts right); (a2) a pure SR document carries its single component; (a3) the aggregate-only document (positive GST, no line evidence) carries the SR component (net = total_excl, gst = gst_total); (a4) absent evidence carries NO components (all eight NULL); (a5) a manual declaration row carries NO components (the operator's single class — the composition is a BUILD artifact); (a6) the position's rows expose the `components` list (family, net, gst) for source rows; (a7) the rebuild keeps them fresh (a ZR line added to a pure SR document re-materialises the row: the composition + the MIXED verdict); (a8) the columns exist (the rung's probe — the model writes + reads all eight).
- **A2 (the rung v1.2.95):** `gst.invoicenow_coverage_document` gains the eight nullable columns — `component_{sr,zr,es,os}_{net,gst}` NUMERIC(19,4) NULL (NULL = the family absent from the document's evidence). **CENSUS-NEUTRAL: eight columns on an existing table add no table, no policy — the census HOLDS 48/157** (the child-table shape was weighed and set aside: a new tenant table would demand the RLS policy family + the census move for a four-row-per-document at most composition; the flat columns ride the build's OWN desired/diff/bulk machinery for free).
- **A3 (the derivation):** `_component_amounts(doc)` — the SAME identity-driven line scan `_supply_type` uses, returning the per-family sums ({family: (net, gst)}); the aggregate GST (positive, no line evidence) counts as the SR component's own evidence; absent evidence → {} (all NULL). The build's `desired` dict gains the eight members — the per-field diff + the bulk update handle them with no new write shape; the manual rows are untouched (the P264/A04 guard already skips them).

### Wave B — the review row's web rendering (the P280 gap, vitest lane)

- **B1 (the lane + the fix):** `apps/web/src/hooks/use-organisation.ts`'s `CoveragePosition["totals"]` type gains `review_required: number` (the P271 every-member doctrine); the coverage dialog's `STATUS_STYLES` gains `REVIEW_REQUIRED` (the violet review tier — visible, never silently green, never red) and `BADGES` gains the `review_required` counter; the review row gains the composition disclosure — the `components` list renders under the review marker (the Wave A read: "SR 100.00 (GST 9.00) · ZR 100.00 (GST 0.00)"), the operator's own resolution evidence. The vitest lane (`coverage-dialog-review.test.tsx`): the badge renders, the style maps, the composition renders for a MIXED row, and the P276 evidence-upgrade affordance stays ABSENT on review rows (no evidence lifetime for an unclassified row).

## §2 The P280 REGISTERED items — the re-validation ledger

| P280 REGISTERED item | This wave's disposition |
| --- | --- |
| The component-level amounts preservation for mixed documents | **TAKEN — the headline** (the eight-column composition + the derivation + the read). |
| The statutory turnover monitor; the cohort/transaction-date ruling; the IRAS-exception policy beyond F7; the ledger families' retention; the bounded-batch row | Still REGISTERED (the product/ruling rows). |
| The GitHub metadata rows (the branch-protection ask) | Still REGISTERED — **an owner's repo-settings action** (a commit cannot set branch protection; the finding's own remedy is the GitHub settings). |
| z-mirror; Django 6.1 | The owner's / skipped. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The flat columns, not the child table**: the report's "component-level amounts" does not demand a normalized child — the eight nullable columns preserve exactly the per-family amounts/classification, ride the build's existing desired/diff/bulk machinery (no new write shape), and keep the census at 48/157 (a new tenant table would demand the RLS policy family for a ≤4-row composition). The child table stays the registered alternative if the owner prefers the normalized shape.
2. **The composition is a BUILD artifact** (source rows only): the manual declaration keeps its single class (the operator asserts a whole-document verdict; the build's composition never lands on a manual row). This matches the P264/A04 ownership doctrine.
3. **The aggregate-GST document carries the SR component** (net = total_excl, gst = gst_total): the charged GST is the SR component's own evidence (the P280 doctrine) — the composition agrees with the classification verdict by construction.
4. **The REVIEW_REQUIRED tier is violet** (not amber, not red): the review row is a disclosure (the operator's to resolve), never an overdue alarm (the red tier) and never a warning about a deadline (the amber family) — the slate TIMING_UNKNOWN precedent (the honest-information tier) with the violet emphasis the review verdict deserves.

## §4 The gates after (the wave's own acceptance)

pytest **4758 → ~4766** (the component lane's ~8 rows) · vitest **1377 → ~1381** (the review-rendering lane's ~4 rows) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.94 → v1.2.95** (eight columns — census-neutral, HOLDS 48/157) · e2e holds **86** · the corpus re-pin rides the measured counts.
