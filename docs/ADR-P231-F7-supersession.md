# ADR-P231 — The F7 Supersession Lifecycle (the amendment-request redesign)

**Status:** Accepted (P231, session 467, 2026-12-16)
**Schema rung:** v1.2.73 (`database_schema.sql`; `scripts/apply_p231_rung.py`)
**Finding:** LSG9-M03 (`docs/Independent_Code_Review_Audit_Report_2026-12-16_1.md`) — validated at source session 467
**Gates:** `tests/gst/test_f7_supersession_p231.py` (15 rows) + the hardening family in `tests/security/test_seam_hardening_p231.py`

## Context

The F7 (the GST error-disclosure return) existed as a single-row-per-period
DRAFT minted by `request_f7` (P111) with a proposal assistance view (P153)
and a confirm trail at filing. The independent audits' M03 finding, validated
at source this session, named four lifecycle defects:

1. **No successive supersession.** The table-level
   `UNIQUE(org_id, return_type, period_start, period_end)` allowed exactly
   ONE F7 per period EVER — after the first F7 filed, the next correction
   could never be requested. Worse, `request_f7`'s idempotence query carried
   no status filter: a second request RETURNED the terminal FILED F7 (the
   report-6 live reproduction).
2. **No source lineage.** The F7 row carried no link to the record it
   corrects (the lineage lived in a notes string); `propose_f7_figures`
   sourced the F5 with `.order_by("created_at").first()` — F5-centred (an
   F8 source or an F7-corrects-F7 chain was invisible; the OLDEST F5 was
   never the honest source anyway).
3. **No request-expiry enforcement.** IRAS: "submit your GST F7 within 14
   days" of the request or the request is deleted; an IRAS officer may
   provide a different deadline. `filing_due_date` was set (request + 14
   days) but `file_return` never consulted it — an expired request stayed
   fileable forever.
4. **No supersession stamping.** Filing an F7 never marked the corrected
   record — the source kept its FILED status (the `amend_return`
   transition existed but was never driven by the F7's own filing).

## Decision

### 1. The lineage triple (schema, additive)

`gst."return"` gains three nullable columns:

- **`source_return_id UUID`** — the FILED record this F7 corrects (an F5,
  F7 or F8; the period's latest filing at request time). The link is
  successor-owned: the statutory source row stays immutable post-filing
  (the §11e doctrine); a `superseded_by` column on the SOURCE was rejected
  because it would require a post-filing write to the immutable record.
- **`requested_at TIMESTAMPTZ`** — the request clock's own anchor (the
  14-day window runs from the REQUEST, never the row's `created_at`, which
  is the row's own mint).
- **`revision_no INTEGER`** — the period's F7 sequence, 1-based, stamped
  under the source row lock (race-free: the active-only idempotence holds
  the partial unique, and the count runs inside the same transaction). An
  explicit column over a derived count: deterministic under concurrency,
  queryable without a chain walk.

NULL everywhere = a pre-rung row (the honest legacy state; the proposal's
fallback and the filing's stamping both tolerate it).

### 2. The unique-constraint split

The table-level UNIQUE is DROPPED (the auto-named
`return_org_id_return_type_period_start_period_end_key`) and replaced by
two partial unique indexes:

- **`uq_gst_return_f5_f8_period`** — `(org_id, return_type,
  period_start, period_end) WHERE return_type IN ('F5', 'F8')`: the
  pre-P231 semantics for F5/F8 byte-for-byte (one F5, one F8, per period
  per type, any status).
- **`uq_gst_return_f7_active`** — `(org_id, period_start, period_end)
  WHERE return_type = 'F7' AND status IN ('DRAFT', 'COMPUTED',
  'REVIEWED')`: ONE ACTIVE amendment request per period, unlimited
  historical (FILED/AMENDED) F7s — the successive-supersession contract
  (F5→F7→F7 produces distinct linked records).

No existing data can violate either partial (both are strictly more
permissive than the dropped constraint). The P201 overlap trigger needs
no change (non-F5 rows pass through by design — F7s share the amended
source's window).

### 3. The request lifecycle (service)

`request_f7`:

- validates the named source is the period's LATEST filed record (the
  stale-source refusal, typed `stale_f7_source` — the lineage tracks
  myTax's latest; a request naming a superseded record refuses instead of
  forking the lineage). The latest-filed resolution is
  `COALESCE(filed_at, created_at)` descending (legacy direct-ORM rows
  carry no `filed_at`).
- returns the existing F7 only while it is ACTIVE
  (DRAFT/COMPUTED/REVIEWED — the partial unique's own set); a terminal F7
  mints the SUCCESSOR: a new row, `revision_no` = the period's F7 count +
  1, `source_return_id` = the latest filed record, `requested_at` = now,
  `filing_due_date` = localdate()+14 (unchanged).

### 4. The expiry gate + the auditor extension (filing)

`file_return` refuses an F7 whose `filing_due_date` < today with the typed
`f7_request_expired` (filing ON the due date passes — the day-14 boundary).
F5/F8 statutory due dates are NOT request expiries (a late F5 files with
its late evidence — the filed_late disclosure family); the gate is F7-only
by construction.

The IRAS officer's different deadline is a property of the REQUEST, not a
filing-time parameter: `extend_f7_deadline` (service + the
`returns/<id>/extend-f7-deadline/` route, CanFileGST) records the new
deadline with an evidence trail (≥10-char reason, the P179 doctrine) on an
ACTIVE F7 only — the previous deadline and the reason land in the notes.
The person extending the deadline is not the filer; the extension is
recorded BEFORE filing.

### 5. The supersession stamp (filing)

Filing an F7 marks its SOURCE return AMENDED in the same transaction,
under the source's row lock: the status, the notes line
(`[stamp] Amendment: superseded by the F7 revision N (id) — its revised
figures replace this filing.`), and the `filing_declaration["amendments"]`
append (the `amend_return` shape, plus `superseded_by_f7` + `f7_revision`).
The FILED→AMENDED transition is the §11e immutability trigger's own
sanctioned write (status/notes/declaration only). A legacy NULL-source F7
stamps nothing.

### 6. The proposal + confirm-trail source resolution

`propose_f7_figures` and the P153 confirm trail resolve the source via the
F7's OWN `source_return_id` first; the fallback (pre-rung NULL rows) is
the period's LATEST filed return of ANY type (`COALESCE(filed_at,
created_at)` descending, self-excluded). The F5-centred
`.order_by("created_at").first()` is gone.

### 7. The read surface

The detail serializer exposes the lineage triple, read-only (the service
seam is the sole writer — the P229 cutoff doctrine's own shape).

## Consequences

- The F5→F7→F7 and F8→F7 lineages produce distinct, linked, sequenced
  records; no terminal UUID is ever reused; expired requests refuse at
  the filing seam; the auditor exception has an audited path.
- The census HOLDS at 42/141 (columns and indexes move neither the table
  nor the policy count).
- The register's remaining statutory redesigns (the F8 public creation
  route M04, the payment reconciliation M05, the UEN claim-verification
  M06, the filing-governance defaults M07) each remain their own
  rung+ADR wave — this ADR covers the register's head item only.
