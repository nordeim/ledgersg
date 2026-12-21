# REMEDIATION PLAN — P278 (2026-12-21, session 562): the statutory evidence chain's retention hardening + the coverage-rebuild benchmark

> **The register's two measurement/action rows.** The P277 completion
> report left the register without a named next-wave candidate; the
> re-audit of the eight reports (this cycle, against the P277 tree)
> found no new findings beyond the register — so this wave takes the
> two register rows whose remediation needs no product ruling:
> report 2's **LSG26-M05** (the five-year retention vs the
> cascade-delete design — the statutory evidence chain's FK
> hardening) and report 1's **OPS-01 measurement arm** (the
> coverage-rebuild benchmark at SCALE — "profile realistic 1k, 10k
> and maximum supported periods... Use bounded batches" — the
> register's own measurement-first doctrine).

## §0 The inputs and the validation pass (this wave's own ledger)

| Input | Class | The validated disposition |
| --- | --- | --- |
| The standing register of P277 (`docs/P277_session560_completion_report.md` §"The register after P277", re-read in full) | Register | Every row re-validated THIS cycle: the **z-mirror rebuild** — the owner's (no feedback received) → stays REGISTERED. The **Django 6.1 upgrade** — the owner's instruction: skip → stays REGISTERED. The **statutory turnover monitor** (calendar + prospective bases), the **cohort/transaction-date ruling**, the **stored mixed-supply classification**, the **adjustment-posting workflow**, the **IRAS-exception policy beyond F7**, the **GitHub metadata rows** → stay REGISTERED (the product/ruling rows). The **coverage-rebuild batching at SCALE** — the measurement arm **TAKEN (Wave B)**; the bounded-batch/set-based reconciliation itself stays REGISTERED unless the benchmark fails the budget. The **retention/cascade conflict** — **TAKEN (Wave A)**. |
| The 8 independent audit reports (`2026-12-20_1..8`) | Re-audit | Re-validated against the P277 tree: R1's OPS-01 (the rebuild scaling) → the measurement arm this wave; R1's UI-02 (the dashboard's missing UNAVAILABLE member) re-verified REMEDIATED (`dashboard.ts:12` carries UNAVAILABLE); R2's LSG26-M05 (the five-year retention vs CASCADE) → this wave's Wave A; R2's declaration-supersession ask → the REGISTERED adjustment-posting workflow row. |
| The P277 tree's own gates | Baseline | pytest 4723 / vitest 1377 / e2e 86 (the 42nd consecutive mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy holds 3428 / schema v1.2.91 / census 48/157 / badge 6186 — re-measured as this wave's baseline before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the statutory evidence chain's retention hardening (LSG26-M05, schema rung v1.2.92)

The finding: the statutory families carry `ON DELETE CASCADE` FKs
while IRAS requires the records to survive **at least five years**
(including after cessation/deregistration) — a single
`DELETE FROM core.organisation` (or a parent row's deletion) erases
the entire evidence chain. The honest hardening: the statutory
families' org/parent FKs flip CASCADE → **RESTRICT** — an org with
live statutory records refuses deletion; the archived-org path
(`is_active=False`) is the existing, honest cessation handling.

- **A1 (the rung, RED-first lane before it):** `apps/backend/tests/security/test_retention_restrict_p278.py` — the RED lane rows: (a1) the org WITH a filed return / a coverage document / a transmission log / a settlement allocation / a retained asset REFUSES deletion (the RESTRICT raise, named per family); (a2) the org with NO statutory records deletes clean (the non-statutory cascade unchanged); (a3) the document deletion with a transmission log refuses; the return deletion with a coverage row refuses; (a4) the archived org (`is_active=False`) KEEPS its records readable through the RLS window (the five-year doctrine's read side).
- **A2 (the rung v1.2.92):** ten FK flips in `apps/backend/database_schema.sql` + applied to both DBs (dev + test) + the history stamp — `gst.invoicenow_coverage_document` (org, gst_return), `gst.peppol_transmission_log` (org, document), `gst.retained_asset` (org, return), `gst.settlement_allocation` (org, return), and the two statutory parents' own org FKs (`gst."return"`, `invoicing.document`). The ledger families (journal.entry, fiscal_year...) stay CASCADE (the non-statutory operational families — the ledger's own retention is the REGISTERED retention/cascade design row's remainder).
- **A3 (the fallout pass):** the full suite re-run; any test that relied on the statutory cascade cleans its rows first (the module-owned cleanup idiom, the P179 doctrine).

### Wave B — the coverage-rebuild benchmark at SCALE (OPS-01's measurement arm, the register's measurement-first row)

- **B1:** `apps/backend/tests/perf/test_coverage_rebuild_scale_p278.py` — the honest first measurement: a 1,000-document period (documents + lines + the transmission rows, bulk-created), the full coverage rebuild (`rebuild_for_period`), the wall time RECORDED in the module's assertion message + a generous regression ceiling asserted (the first run measures; the ceiling pins the pathological class — a 10x regression refuses, not the 5% noise).
- **B2 (the register's honesty):** if the 1k measurement lands inside the budget, the bounded-batch/set-based reconciliation stays REGISTERED (the audits' batching ask is a design change, not a proven need); if it FAILS, the batching fix is the NEXT wave's headline (this wave records the measurement either way).

## §2 The P277 REGISTERED items — the re-validation ledger

| P277 REGISTERED item | This wave's disposition |
| --- | --- |
| The statutory turnover monitor (calendar + prospective bases) | Still REGISTERED (the tax-owner ruling). |
| The cohort/transaction-date ruling | Still REGISTERED. |
| The stored mixed-supply classification | Still REGISTERED. |
| The adjustment-posting workflow (the declaration supersession — R2's `supersedes_declaration_id` ask) | Still REGISTERED. |
| The retention/cascade design | **TAKEN (Wave A)** — the statutory evidence chain's arm; the ledger families' own retention stays REGISTERED. |
| The IRAS-exception policy beyond F7 | Still REGISTERED. |
| The coverage-rebuild batching at SCALE | The measurement arm **TAKEN (Wave B)**; the batching itself stays REGISTERED unless the benchmark fails. |
| The GitHub metadata rows; z-mirror; Django 6.1 | Still REGISTERED (the owner's). |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **Ten FK flips, not four families only**: the report names the coverage/transmission models, but the statutory PARENTS (gst."return", invoicing.document) cascade-deleting the same evidence through their own org FKs would leave the hardening hollow — the chain is only as protected as its weakest parent. The ledger families (journal, fiscal, coa) stay CASCADE this wave: their retention is the register's separate design row (the ledger's own retention policy is a product decision).
2. **RESTRICT, not NO ACTION**: NO ACTION (the default) still permits the delete if no orphan would result... actually NO ACTION refuses too, but RESTRICT refuses IMMEDIATELY (NO ACTION checks at the end of the statement — deferrable). The immediate refusal is the honest semantics for a statutory guard.
3. **The benchmark ceiling is generous (measured-first)**: the first honest measurement sets the pin; the ceiling exists to catch the pathological class (a 10x regression), not to guard the last 5% — a tight ceiling would flake on machine noise (the register's measurement-first doctrine).
4. **The rung applies to BOTH DBs** (dev + test) with the stamp's `--applied-by` provenance (the P265 stamp idiom).

## §4 The gates after (the wave's own acceptance)

pytest **4723 → ~4733** (the retention lane's ~7 rows + the benchmark's 2) · vitest **holds 1377** (no web change this wave) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.91 → v1.2.92** (the rung) · census re-pins (the FK count grows by none — the flips are in-place constraint replacements) · e2e holds **86** · the corpus re-pin rides the measured counts.
