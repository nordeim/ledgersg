# LedgerSG Remediation Report P100 — The Number-at-Approval Batch (A18)

**Date:** 2026-12-06 (session 220/221)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P100.md` (validated against the codebase before execution)
**Scope:** audit A18 — the legal document number moves from DRAFT creation to APPROVAL; drafts carry non-legal references; DB-enforced (schema v1.2.8 → **v1.2.9**)

## 1. The validation (RED-first, every claim re-measured)

**A18 — CONFIRMED at every layer** (the audit's LOW finding, validated): `create_document`
consumed a legal sequence number at DRAFT creation (`document_service.py:263` pre-P100) —
an abandoned draft left a permanent, unexplainable gap in the issued series (IRAS expects
tax invoices serially numbered with gaps explainable; voids-after-issue retain their
numbers correctly — that part was already right).

**The RED run** (the new `tests/invariants/test_number_at_approval_p100.py`, 10 cases):
7 RED exactly as designed (the draft-reference contract ×2, the approval allocations ×3,
the CHECK bites ×2, the schema shape) + 3 pre-green pins (the quote carve-out, the
void-either-history — the existing behaviours the design deliberately preserves).

**The blast radius the RED surface found** (pin-shares, the P99 doctrine — each
fixture's INTENT unchanged, now honouring the allocation contract): the shared
`create_test_invoice` factory (22 consumer files) minted `INV-00001` at DRAFT — now
status-aware (a reference for DRAFT/SENT, the legal shape for APPROVED+); the
direct-ORM approval flips (`test_fx_gl_golden_p98` / `test_fx_posting_basis_p82` /
`test_payment_fx_p82` / `test_invoice_operations`) — a shared `issue_test_document`
helper lands the legal number AT the flip; the forced-status downgrades
(`test_payment_allocation_contract_p14`, `test_concurrency_contracts_p18/p20`,
`test_payment_runtime_contract_p16`) — a DRAFT downgrade carries the reference back;
the `test_quotes_p8:207` convert pin — the converted invoice is a DRAFT and now shows
its reference (the quote's own number flows into the conversion's reference text);
the dashboard/summary/aged/n1/JSA literal-number DRAFT rows — reference-shaped. One
fixture bug found in passing: `test_credit_note_presentation_p40` discarded
`approve_document`'s return and asserted against the stale pre-approval instance.

**The design decision the failures forced (the honest one):** the CHECK's first shape
required SENT rows to carry references — the allocation tests refused it, and they were
RIGHT to: this app's SENT genuinely holds TWO populations (the pre-approval DRAFT→SENT
transition; the post-approval InvoiceNow-transmitted document restored to SENT on
unallocation — `payment_service.py:551`). **SENT joins VOID in accepting both
histories**, and the allocator now refuses a SENT row still carrying its pre-approval
reference (the H-1 refusal class extended: money settles only against issued
documents — the pre-A18 world held this by construction, every SENT carried its
creation-time number). The ALTER path's renumber UPDATE correspondingly narrowed to
DRAFT rows only (a legacy SENT row keeps its number — both histories lawful).

## 2. The remediation (what landed)

1. **Schema v1.2.9** (`database_schema.sql`): `chk_document_number_allocation` on
   `invoicing.document` — type-aware (the QUOTE/PO carve-out: their number IS the
   customer-facing identifier, creation-time by design), status-gated (a fiscal DRAFT
   must carry `DRAFT-%`; APPROVED/PARTIALLY_PAID/PAID/OVERDUE must NOT; SENT/VOID
   accept either history); the idempotent ALTER block (renumber the legacy DRAFT
   fiscal rows to references — their old numbers were never LEGALLY issued: no
   journal, no email PDF, no Peppol behind APPROVED; the sequence counters NOT
   rewound — historical gaps stay explainable as pre-v1.2.9 legacy and never recur;
   then DROP CONSTRAINT IF EXISTS + ADD). Header + changelog bumped (the P18 gate
   derives the header). **Both databases re-loaded from the file** (the full-wipe
   convention), the framework migrate on dev, the substrate re-bootstrapped.
2. **The service** (`document_service.py`): `FISCAL_TYPES` + `_draft_reference()`
   (12 hex of the document's own id — deterministic, unique by construction);
   `create_document` mints the reference for the fiscal types (the sequence
   untouched) and keeps creation-time numbering for QUOTE/PO; `approve_document` and
   the APPROVED branch of `transition_status` allocate the legal number under the
   row lock, BEFORE the journal posting (the narration carries the legal number —
   `journal_service.py:607`), persisted via `update_fields`.
3. **The allocator** (`payment_service.py`): a SENT row still carrying its reference
   is refused with the typed "not yet issued" error (the H-1 class extended).
4. **The e2e blast radius — the honest recount.** The INV-/QT- pins held exactly
   as the measurement predicted (the quote pins sit on the non-fiscal carve-out;
   the converted-invoice and credit-note-original pins sit on APPROVED documents,
   post-allocation). But the measurement's grep missed the `CN-\d+` class: the
   credit-notes spec's journey pins the DRAFT credit note's number at creation —
   FOUR pins updated to the reference contract (the creation helper, the row
   extraction, the void-dialog heading, the P45 creation heading). The re-run
   proved the corrected spec green 63/63 under the per-run credentials.

## 3. The gate (POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest | **1547P/0F/0S ×2** (1536 + 11 the A18 batch) |
| vitest | **849/849 (102 files)** — unchanged (zero web-code changes: the number renders as a string on every existing surface) |
| e2e:full | **63/63 under the per-run generated credentials** (the L-04 runner; the INV/QT pins held as predicted — the credit-notes spec's `CN-\d+` DRAFT-journey pins [the measurement's blind spot] corrected in four places; the re-run is the proof) |
| `ruff check .` | **0 tree-wide** |
| `make lint-mechanical` | **0** |
| `make format-check` | **0** (363 files — the four sweep files formatted in-batch) |
| mypy ratchet | **595/823, FLAT** (the P99 record held) |
| mobile-nav | **17/17 + translate** — the THIRTY-EIGHTH consecutive sprint, **no TailwindCSS v4 bug** |
| rls_smoke | **13/13 as `ledgersg_app`** |
| build:server + prod-CSP-smoke | green + **5/5** |
| corpus-truth | the manifest moved: backend **1536 → 1547**, web **849 (unchanged)**, badge **2448 → 2459**; the six surfaces in the same batch |
| schema gates | the version header 1.2.8 → **1.2.9**; the DEPLOYMENT §13 ladder gains the v1.2.8 → v1.2.9 step (the P91 drift gate bit until it landed — the gate working as designed) |
| env sweep | **zero drift** (no new knobs — the numbering is not configurable by design) |
| screenshots | **856-863** pixel-verified (the A18 money shots: the DRAFT reference, the approved INV-, the unchanged quote flow) |

## 4. The honest notes

- **No Docker change this sprint** (the plan's standing decision): the P98 turnkey
  stack stands; the initdb path loads `database_schema.sql` so v1.2.9 lands with it
  (config-level only); the live build-and-boot proof stays registered forward (no
  Docker daemon in this sandbox).
- The fixture sweep (16 files) is the schema change's pin-shares, not regressions;
  the forced-downgrade fixtures now model their populations explicitly (the
  post-approval SENT keeps its legal number, the pre-approval downgrade carries the
  reference) — the dual-history SENT is documented at the CHECK itself.
- The A18 audit recommendation ("allocate on approval; keep a draft reference
  separate") is implemented as scoped: the FISCAL six only — quotes and purchase
  orders keep creation-time numbering (their number is the customer-facing
  identifier by design; no IRAS seriality duty attaches to a quotation). The blast
  radius measured before execution predicted exactly the e2e outcome (zero spec
  changes); the run confirmed it.
- The register forward: **A14** (account security), **M-03** (PDPA), M-06, M-07,
  M-08, F-13, the live Docker proof.
