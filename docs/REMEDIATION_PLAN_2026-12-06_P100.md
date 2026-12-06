# LedgerSG Remediation Plan P100 — The Number-at-Approval Batch (A18: the Legal Number Moves to Approval; Drafts Carry Non-Legal References)

**Date:** 2026-12-06 (session 220/221)
**Inputs:** the two independent audit reports (`..._1.md`, `..._2.md` — the register item re-validated in code this session) + the P99 report's forward register (§1)
**Prior:** P99 (`d60d8423` + `eb5872c2` + `88355cd6` + the session-219 log commit `7a58c93e`, pushed; the F5 Boxes 16–21 completion + the per-run E2E credentials)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first; the SQL-First architecture (schema v1.2.8 → **v1.2.9** this sprint); `skills/` excluded from every gate.

## 0. The environment + the baseline (re-verified this session)

The surviving-stack re-entry (no recycle loss): PG 17 rootless on 5432 (31 domain
objects / 103 policies — the documented state), Redis 7.2.5 on 6379, the backend dev
server on :8000 answering `/api/v1/health/` (`{"status": "healthy", "database":
"connected"}`), the web dev server on :3000, the venv, node_modules. The canonical demo
substrate live (7 organisations). **Baseline BEFORE any change:** pytest **1536P/0F/0S**
(exactly the P99 recorded state), vitest 849/849 re-run as part of the gate (below).

## 1. The audit validation (the register item, in code, TODAY)

**The P99 seams spot-verified in code** (the surviving-stack entry — no drift): the six
`gst.return` box16–21 columns + `chk_box18_net`/`chk_box20_total` + the ALTER block
(`database_schema.sql:748ff`, `:806ff`), the `OVERRIDABLE_BOX_FIELDS` four-manual-box
extension, `F5_BOX_LABELS` 21 entries (`reports-client.tsx:713`), the `e2e/creds.ts`
seam + `e2e-full-runner.mjs`, the 848–855 screenshot set, the API guide 3.33.0 addendum —
all present at HEAD.

**Closed by prior sprints and re-verified (no action):** the P95–P99 register (§1 of the
P99 plan — unchanged this session).

**Open (validated in code TODAY, the P100 scope):**

- **A18 (report 1, LOW/Audit) — CONFIRMED at every layer.**
  `DocumentService.create_document` consumes a legal sequence number at DRAFT creation
  (`document_service.py:263` — `_get_next_document_number(org_id, document_type)` before
  the INSERT at :288). An abandoned or voided-as-draft document leaves a permanent,
  unexplainable gap in the issued series — IRAS expects tax invoices serially numbered
  with gaps explainable (voids-after-issue retain their numbers correctly today; the
  draft-consumption is the defect). **The fix per the audit's own recommendation:**
  allocate the legal number on APPROVAL; carry a separate, clearly non-legal reference
  while pre-approval.
  **The full surface, mapped this session:** the numbering exists only at
  `create_document` (:263) — `approve_document` (:932) and the generic
  `transition_status` (:514, its APPROVED branch :564) flip status with NO number
  action; the journal narration embeds the number (`journal_service.py:521` —
  `"AP for {invoice.document_number}"`, so the allocation must precede the posting
  inside the same transaction); `convert_quote_to_invoice` (:620) creates the invoice
  via `create_document` (a DRAFT row) and moves the QUOTE to APPROVED directly (its own
  `save()`, :680–682); `send_email` is gated to APPROVED/settled
  (`document_service.py:1209` — nothing customer-facing happens pre-approval, which is
  what makes number-at-approval safe); the PDF view has no status gate (a DRAFT's PDF
  renders its reference — truthful for a non-issued document); the DDL's
  `invoicing.document.document_number` is `VARCHAR(30) NOT NULL` under
  `uq_doc_org_type_number UNIQUE(org_id, document_type, document_number)`
  (`database_schema.sql:1074`, `:1137`); the update serializer exposes only
  due_date/reference/notes (the number is never user-settable); the web renders
  `document_number` as a bare string on every surface (list rows, detail `h1`,
  dialogs — no format logic anywhere in `src/`).
  **The blast radius, measured:** e2e — `quotes.spec.ts:304/339` pin `QT-\d+` on the
  DRAFT quote heading (SALES_QUOTE is NON-fiscal and keeps creation numbering — the pin
  stays green), `:324` pins `INV-\d+` on the converted invoice AFTER the spec's own API
  approve (:295–298) — green; `credit-notes.spec.ts:248/452` pin `INV-\d+` on the
  original invoices (P14/H-4 requires the credit-note target to be issued — post-approval
  by construction) — green. pytest — five `INV-00001`-pattern hits in three files
  (`conftest.py:358/350` ORM-created DRAFT rows carrying a legal number — the exact
  contract class the new CHECK will refuse; `test_invoice_operations.py:345/350` same
  class; `test_credit_note_email_gate_p39.py` docstrings only) plus
  `test_quotes_p8.py:207` (`invoice["document_number"].startswith("INV-")` on the
  CONVERTED invoice at its creation — a DRAFT row, the pin must move to the new
  contract) and `:126` (`QT-` at creation — the carve-out keeps it green). vitest —
  the fixtures mock their own payloads (status-agnostic shapes; no format pins on
  DRAFT-created numbers). The concurrency test
  (`test_document_sequence_concurrency_p96.py`) calls the SQL function directly —
  unaffected.

**Registered forward (validated, deliberately not executed — with reasons):**
A14 (account security — reset/verify flows, a workstream of its own), M-03 (PDPA —
ditto: inventory + consent + export/erase), M-06 (single-source DDL), M-07 (retention
matrix), M-08 (IRAS ack reconciliation), F-13, the live Docker build-and-boot proof
(still no daemon in this sandbox).

## 2. The design (validated against every surface above)

**Scope — the FISCAL types only** (`SALES_INVOICE`, `SALES_CREDIT_NOTE`,
`SALES_DEBIT_NOTE`, `PURCHASE_INVOICE`, `PURCHASE_CREDIT_NOTE`, `PURCHASE_DEBIT_NOTE`):
the legal number is allocated at the approval transition. **The NON-fiscal types**
(`SALES_QUOTE`, `PURCHASE_ORDER`) keep creation-time numbering — their number IS the
customer-facing identifier by design (the quote PDF heading, the conversion's
"Quote {QT-…}" reference, the SENT-to-customer flow for quotes; no IRAS seriality duty
attaches to a quotation).

**The draft reference:** `DRAFT-{12-hex}` derived from the document's own UUID
(pre-generated at creation, deterministic uniqueness; 48 bits of the UUID — collision
negligible and the UNIQUE(org, type, number) constraint backstops it). VARCHAR(30)
fits (18 chars); clearly non-legal; renders through every existing web surface
unchanged (a bare string).

**The allocation sites (both under the row lock, inside the atomic block, BEFORE
the journal posting so the narration carries the legal number):** `approve_document`
(:932) and the APPROVED branch of `transition_status` (:564). `convert_quote_to_invoice`
needs no change — the invoice it creates is a DRAFT (it carries the reference; the
user's subsequent approval allocates), and the QUOTE it approves keeps its own
creation-time number.

**The DB enforcement (the repo's CHECK doctrine — type-aware, status-gated):**
`chk_document_number_allocation` on `invoicing.document`:
non-fiscal types → always TRUE (their numbering is creation-time by design);
fiscal + DRAFT/SENT → `document_number LIKE 'DRAFT-%'`;
fiscal + APPROVED/PARTIALLY_PAID/PAID/OVERDUE → `document_number NOT LIKE 'DRAFT-%'`
(the legal number must exist — the journal, the email PDF, the Peppol transmission all
sit behind these statuses);
fiscal + VOID → always TRUE (the voided-after-issue row retains its legal number; the
voided-as-draft row never had one — both histories are lawful, exactly the audit's
"voids retain numbers (good)" plus the new abandoned-draft class).

**The existing-database ALTER path (the P99 convention):** renumber the pre-approval
fiscal rows (status DRAFT/SENT, number NOT LIKE 'DRAFT-%') to references derived from
their own ids — their old numbers were never LEGALLY issued (no journal, no email, no
Peppol — all gated behind APPROVED), so rewriting them loses nothing and frees the
illusion of consumption; the sequence counter is NOT rewound (historical gaps stay
explainable as pre-v1.2.9 legacy, and never recur); then `DROP CONSTRAINT IF EXISTS` +
`ADD CONSTRAINT` idempotently.

**The serializer/API surface:** shape-stable — `document_number` carries the DRAFT-
reference value pre-approval and the legal number from approval on. ADDITIVE VALUE
semantics only (documented in the API guide addendum).

## 3. The plan (TDD, RED-first)

### T1 — schema v1.2.9: the allocation CHECK + the ALTER path

**The DDL (`database_schema.sql`):**
- `chk_document_number_allocation` beside `uq_doc_org_type_number` (the truth table
  above, the comment naming the A18 contract).
- The idempotent ALTER block: the renumbering UPDATE (fiscal, DRAFT/SENT, not already
  `DRAFT-%` — idempotent by its own WHERE) + `DROP CONSTRAINT IF EXISTS` +
  `ADD CONSTRAINT`.
- The header Version → **1.2.9** + the VERSION CHANGELOG entry (the P18 gate derives
  the header from the changelog — they must agree).
- **Both databases re-loaded from the file** (the documented full-wipe convention);
  `manage.py migrate` for the framework tables on dev; the substrate re-bootstrapped;
  31/103 re-verified.

**RED tests (`tests/invariants/test_number_at_approval_p100.py`):**
1. The DRAFT contract: `create_document(SALES_INVOICE)` → `document_number` LIKE
   `DRAFT-%` AND the sequence row's `next_number` UNMOVED (no consumption).
2. The non-fiscal carve-out: `create_document(SALES_QUOTE)` → `QT-00001` at creation
   (the sequence consumed — quotes keep their identifier).
3. The approval allocation: `approve_document` → the legal number from the sequence
   (`INV-00001`), persisted, and the journal narration carries it.
4. The gap thesis: two drafts, one abandoned, the other approved → the issued series
   is gap-free (the abandoned draft never consumed a number).
5. The transition path: DRAFT → SENT (the reference retained) → APPROVED via the
   generic endpoint (the number allocated at the APPROVED step only).
6. The CHECK bites: fiscal DRAFT row with a non-DRAFT- number → `IntegrityError`;
   a QUOTE DRAFT row with `QT-00001` → accepted (the carve-out); a fiscal APPROVED
   row with a `DRAFT-` number → `IntegrityError`; a fiscal VOID row with either
   shape → accepted (both histories lawful).
7. The schema shape: the CHECK exists in `pg_constraint` on a fresh load.

### T2 — the Python truth: the service allocation sites

- `document_service.py`: `create_document` mints the reference for the fiscal types
  (the pre-generated id derivation) and keeps `_get_next_document_number` for the
  non-fiscal types; `approve_document` allocates the legal number before the status
  flip + journal post (update_fields extended with `document_number`);
  `transition_status`'s APPROVED branch allocates identically. A `FISCAL_TYPES`
  constant beside `DOCUMENT_TYPES` (the single seam the CHECK and the service share).
- **The blast-radius pin-shares (the P99 doctrine — the fixtures honour the new
  contract, their intent unchanged):** `conftest.py`'s ORM-created DRAFT rows carry
  `INV-00001` today → references (or approval, per the fixture's own intent);
  `test_invoice_operations.py:345/350` same class; `test_quotes_p8.py:207`'s
  converted-invoice pin moves to the DRAFT-reference truth (the fields the frontend
  hook consumes — id + number — are still present; the number is the reference at
  the DRAFT the conversion lands on). The RED run surfaces anything else.

### T3 — the live proof + the standing audits

- e2e:full **63/63 under the per-run credentials** (the standing L-04 gate) — the
  quotes/credit-notes journeys are expected green BY DESIGN (the pins sit on
  post-approval surfaces); any surprise is investigated, never pinned around.
- mobile-nav 17/17 + the translate probe (the standing TailwindCSS-v4 watch — the
  thirty-EIGHTH consecutive sprint).
- The screenshots: the DRAFT invoice detail carrying its `DRAFT-` reference (the A18
  money shot), the same invoice APPROVED carrying its legal `INV-` number, the quote
  flow unchanged (`QT-` at draft), the list mixing references and legal numbers, the
  dashboard, the reports + banking surfaces, the mobile nav.

## 4. The verification gate (POST-change, the full table)

pytest (full suite, ×2 — the corpus manifest moves **1536 → 1536+N**) · vitest
(849 → 849+N if any pin lands; zero expected) · `ruff check .` 0 tree-wide ·
`make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet 595 FLAT (or
measured-justified) · env sweep zero drift · mobile-nav 17/17 + translate ·
rls_smoke 13/13 as `ledgersg_app` · e2e:full 63/63 under the per-run credentials ·
the corpus manifest move + the six status surfaces · the schema gates (the v1.2.9
header + the changelog entry + the DEPLOYMENT §13 ladder row) · screenshots
(the session block, pixel-verified) · the Docker static gates re-run green (the
P93/P94/P95/P98 set — the 31-object health probe is column-count-invariant).

## 5. The standing briefs

Docker: no compose/orchestrator change this sprint (the P98 turnkey stack stands; the
initdb path loads `database_schema.sql` so v1.2.9 lands with it — config-level only,
the live proof stays registered forward: no daemon in this sandbox). Docs: the P100
report + session_220 + the worklog entry + the README/AGENTS/CLAUDE status heads +
the DEPLOYMENT ladder (v1.2.9) + the API guide 3.34.0 addendum (the document_number
value semantics at the invoicing seam: `DRAFT-…` pre-approval for the six fiscal
types, the legal number at APPROVED, quotes/orders unchanged) + both posters' stat
counters + the dev-sandbox skill's numbers. `.env.example`: zero new keys expected
(no new knobs — the numbering is not configurable by design).
