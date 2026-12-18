# REMEDIATION PLAN — 2026-12-18, P249: the GST InvoiceNow coverage ledger (audit 1's LSG16-H03 — the register's heaviest row, executed TDD-first)

**The state at the start of this wave:** P248's certification
stands (vitest 1336/1336 · backend 4377/4377 · e2e 86/86 the 48th
proof · badge 5799 · schema v1.2.84 · census 46/151). The
register's heaviest remaining row: **H03 — the GST InvoiceNow
scope gap** (audit 1's LSG16-H03, High): "Current IRAS guidance
requires covered supplies **and purchases**, including documents
not issued through Peppol, to reach IRAS by the earlier of the
relevant GST filing date and due date… No purchase/received-document
submission flow or reconciliation of all covered documents that
were never submitted was found."

## The scope decision (ADR-P249-0)

The codebase has sales documents (`core.InvoiceDocument` — the
invoice/credit-note family with the supply classification) and the
Peppol B2B transmission log (`PeppolTransmissionLog` — document_id,
status, iras_submission_id) — but **no purchase model** and **no
coverage ledger**: nothing computes which covered documents (both
directions, Peppol and non-Peppol) must reach IRAS, by when, and
which were never submitted. `is_configured` conflates AP presence
with C5/IRAS activation.

This wave lands **the coverage ledger's backend core** (the H03
remedy's own first item: "a distinct GST InvoiceNow compliance
ledger"):

1. **The model** (`peppol/models.py` — `InvoiceNowCoverageDocument`):
   one ledger row per covered document — `direction` (OUTWARD /
   INWARD), `channel` (PEPPOL / NON_PEPPOL), `document_type`
   (INVOICE / CREDIT_NOTE / DEBIT_NOTE), `document_ref`,
   `document_date`, `counterparty_name` + `counterparty_uen`
   (nullable), `supply_type` (STANDARD_RATED / ZERO_RATED / EXEMPT
   / OUT_OF_SCOPE), `net_amount` + `gst_amount`, `deadline` (the
   earlier of the period's `filing_due_date` and the document's
   own due date — computed at the row's creation), the submission
   facts (`submitted_at` nullable, `evidence_ref` nullable — the
   AP/IRAS evidence), `exclusion_reason` (nullable — the honest
   exclusions), `source_document` (nullable FK — the sales rows
   link `InvoiceDocument`), UNIQUE (org, period, direction,
   document_type, document_ref) — the honest identity.
2. **The service** (`peppol/services/coverage_service.py`):
   - `build_coverage_ledger(org, return_obj)` — materialise the
     OUTWARD rows from the period's issued documents (the
     Peppol-transmitted get channel=PEPPOL + the submission
     evidence from the transmission log's `iras_submission_id`;
     the rest are NON_PEPPOL and pending their evidence);
     idempotent (the re-run updates, never duplicates).
   - `declare_document(org, return_obj, payload)` — the manual
     INWARD declaration (purchases/received documents) and the
     non-Peppol OUTWARD evidence — the typed refusals: the
     duplicate, the filed-period refusal.
   - `coverage_position(org, return_obj)` — the honest position:
     the rows by direction/channel, the **never-submitted set**
     (the coverage gap — the audit's own "required documents
     never attempted"), the **overdue set** (the deadline passed
     and no evidence — the earlier-of boundary), the exclusions,
     the C5/IRAS activation honesty (the settings' own
     `is_configured` is the AP presence, NOT the activation —
     the position says so).
3. **The API** (`peppol/views.py` + `urls.py`):
   `GET /api/v1/{org_id}/peppol/invoice-now-coverage/?return_id=`
   (member-readable — the compliance posture is the members'
   business, the UEN-claim/break-glass read doctrine) and `POST`
   (the declaration — CanFileGST, the filer's own act).
4. **The honest copy**: the README's "InvoiceNow/Peppol
   transmission Complete" becomes the Peppol B2B transmission +
   the coverage ledger (the H03 rename ask: the current
   functionality is named honestly until an accredited sandbox
   proves the full requirement).

The web surface (the coverage panel) is NOT this wave — the
backend ledger is the H03 core; the panel registers as the next
web row (the P246-P248 family's own pattern: backend first, then
the surface).

## THE TDD MODULE (RED first — `apps/peppol/tests/test_coverage_service_p249.py`)

- **r1**: the build — the period's issued sales documents
  materialise (the Peppol-transmitted row carries the channel +
  the IRAS evidence; the non-Peppol row is NON_PEPPOL + pending).
- **r2**: the earlier-of deadline — a document due BEFORE the
  filing due date takes its own date; one due after takes the
  filing date (the boundary both ways).
- **r3**: the idempotence — a second build updates, never
  duplicates (the count holds).
- **r4**: the declaration — a purchase row declares (INWARD +
  NON_PEPPOL), the duplicate refuses with the typed code, the
  exclusion carries its honest reason.
- **r5**: the position — the never-submitted set (the gap), the
  overdue computation at the read (a pending row past its
  deadline is OVERDUE_NEVER_SUBMITTED), the totals by kind.
- **r6**: the activation honesty — the position reports the
  settings' own is_configured as the AP presence, NOT the C5
  activation (the honest naming).

## The view tests (`test_coverage_view_p249.py`)

The GET's shape (the position + the rows), the member read, the
POST's declaration + the typed refusals, the non-member 403, the
non-filer POST 403.

## The gates + the corpus

- The schema rung v1.2.85 (the migration: the ledger table +
  its unique index) — the census moves 46 → 47/151 (the migration
  family's own gate).
- Backend 4377 → 4377+N; web holds 1336; e2e holds 86; the badge
  re-pins; the manifest P249/session_506; the corpus-gate family
  green.
- The README honest copy + the docs ring (CHANGELOG, the API
  guide's coverage endpoints, the version cells).

## The deliverables (the wave's tail)

The screenshots (the session-506 set — the API's live position
among them via the API guide's own curl shape), the `.env.example`
zero-drift sweep, the worklog, the session_506b walk, the
completion report, the commit + the SSH push.

## The register after this wave

- **CLOSED this wave**: the H03 coverage ledger's backend core
  (the model + the service + the API + the honest naming).
- **REGISTERED**: the coverage panel web surface (the ledger's
  member surface); the logout access-token scoping design.
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).
