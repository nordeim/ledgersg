# ADR-P232 — The F8 Public Creation Route + the P231-Regression Repairs

**Status:** Accepted (P232, session 469, 2026-12-16)
**Schema rung:** v1.2.74 (`database_schema.sql`; `scripts/apply_p232_rung.py`)
**Findings:** LSG9-M04 (`docs/Independent_Code_Review_Audit_Report_2026-12-16_1.md`) + the session-469 fresh-eyes audit of the P231 changes (the HIGH runtime-confirmed regression) — validated at source session 469
**Gates:** `tests/gst/test_f8_creation_route_p232.py` (13 rows) + `tests/gst/test_f7_repairs_p232.py` (11 rows)

## Context

Two threads met in this wave.

**The register's head statutory item (LSG9-M04):** the F8 final return's
service seam (`create_f8_final`, P111/P195) existed and was tested — but NO
route invoked it (31 call sites, all tests). The audits' words: "a real
deregistration journey cannot be completed publicly." Worse, the
filing-completeness half was disclosure-only: the retained-asset
declaration was optional at filing (`build_final_return_checklist` is
explicitly `never_blocks_filing`), and the schedule could mutate UNDER a
standing declaration (`add_retained_asset` reset the review stamps but
never voided the declaration).

**The P231 regression (the session-469 fresh-eyes audit's HIGH,
runtime-confirmed):** `request_f7` accepts an AMENDED source (the P158
doctrine: "the REVISED figures ride the F7 flow"), but the P231
supersession stamp wrote the AMENDED source row and the §11e immutability
trigger sanctions ONLY `OLD.status='FILED' AND NEW.status='AMENDED'` (plus
the one-shot payment write) — the AMENDED→AMENDED evidence append matched
no sanctioned clause and the WHOLE filing transaction died as an unhandled
500. The documented amend-then-F7 lifecycle was unfileable post-P231; the
ADR-P231 assumption ("the source is FILED at stamp time") never covered
the amend-first flow.

Alongside: the expired-F7 "fresh request" remedy was undeliverable (the
idempotence returned the same dead DRAFT forever — IRAS's "the request is
deleted" unimplemented); `extend_f7_deadline` accepted past dates (a
backdated "extension" bricks the window); the middleware's cutoff pin
missed the session-authenticated early-return path; the serializer's
"read-only" lineage triple was 2/3 writable; fresh installs landed a
duplicate FK on `source_return_id` (the CREATE TABLE's inline REFERENCES
beside the rung's named DO-block FK).

## Decision

### 1. The public creation route (the deregistration journey's own step)

`POST /api/v1/{org_id}/gst/returns/create-f8/` —
`GSTReturnCreateF8View`: `[CORSJWTAuthentication]` +
`[IsAuthenticated, IsOrgMember, CanFileGST]` (the F8 family's own posture:
retained-assets/declare-final), an EMPTY request body (the segment derives
from the org's own filing record, never client input), the
`GSTReturnDetailSerializer` 201 response.

**The step-up scope decision:** `gst_registration` — the org toggle's own
ceremony. The F8 creation is the deregistration journey's statutory step;
the P218 scope-stamping doctrine would otherwise force a SECOND step-up
ceremony seconds after the org-toggle's own. A new `gst_final_return`
scope was rejected as operator-hostile with no security gain inside the
5-minute window. The service threading is the declare-final precedent's
(`actor_id: UUID | None = None`): the ROUTE always threads the actor; the
31 test call sites (service-level, actor-less) are untouched.

### 2. The filing-completeness gate

`file_return`'s F8-conditional block (beside the outstanding-F5s gate,
under the row lock) refuses a NULL `retained_asset_declaration` with the
typed `retained_assets_undeclared`: the audit's own acceptance line
("require explicit zero/exception declaration or complete schedule …
unresolved declarations cannot file"). The declaration cross-checks
themselves stay `declare_final_return`'s own (the operator's attestation);
the gate closes the filing seam only.

### 3. The declaration staleness closure

`add_retained_asset` / `remove_retained_asset` VOID any standing
declaration (NULL + the notes evidence line) when the schedule mutates —
the `_reset_f8_review_on_mutation` class applied to the declaration: the
certification dies with the evidence it certified. A server-side
re-derive was rejected: the declaration is the OPERATOR's attestation (the
declare-final cross-checks); the remedy is the two-call re-declare.

### 4. The trigger's third sanctioned write (the regression repair)

`prevent_filed_return_mutation` gains the AMENDED-row evidence-append
clause: `OLD.status='AMENDED' AND NEW.status='AMENDED'` with only
`(notes, filing_declaration, updated_at)` changed — the SAME
evidence-append class the P151/M-02 clause sanctions for the FILED→AMENDED
transition (no figure mutation, no status change, append-only evidence).
The alternative (skipping the stamp on AMENDED sources) was rejected: the
supersession evidence (the declaration's amendments append, the notes
line) is the statutory trail; the skip would silently lose the F7 linkage
on the corrected record. The stamp's `previous_status` is now captured
from the source row (the Z10 hardcode fix: the AMENDED-source case
records "AMENDED").

### 5. The EXPIRED tombstone (the IRAS deleted-request semantics)

The status CHECK widens with `'EXPIRED'` (the live constraint
`return_status_check`; the model's STATUS_CHOICES mirrors). At
re-request, an ACTIVE F7 whose window is gone (`filing_due_date <
localdate()`) is retired (status → EXPIRED + the notes line) and the
SUCCESSOR mints (the fresh 14-day window; `revision_no` counts the
tombstone — the history survives). A row DELETE was rejected: the
revision sequence and the statutory-record doctrine both demand the row
survive; the tombstone frees the `uq_gst_return_f7_active` partial unique
by construction (EXPIRED is outside its ACTIVE set). The LAZY retirement
(at re-request, the only consumer that needs the tombstone) over a beat
task: `file_return` already refuses the expired row under either status
(`f7_request_expired` on DRAFT-expired; the not-in-FILEABLE refusal on
EXPIRED).

### 6. The seam hygiene set

- **The extension validation:** `new_deadline < localdate()` refuses with
  the typed `invalid_deadline` — a past date is a brick, not an extension.
  A future-but-shortening date is ALLOWED (the officer's own direction;
  the evidence trail records the previous → new pair).
- **The middleware session-path pin:** the early-return path (Django's
  session-authenticated `request.user`) consults the row it already
  carries: a post-EPOCH `access_revoked_before` (the column's epoch
  default is the schema's "no event ever" marker) yields ANONYMOUS —
  fail-closed. A session predates the revocation-event model (no iat to
  floor-compare); the epoch-vs-stamp distinction is the honest
  implementable form.
- **The serializer triple:** `Meta.read_only_fields` carries the lineage
  triple — the ADR-P231 claim ("the service seam is the sole writer")
  enforced at the field level.
- **The fresh-install FK dedup:** the CREATE TABLE's `source_return_id`
  drops the inline `REFERENCES` — the v1.2.73 named DO-block FK
  (`fk_gst_return_source_return`, `ON DELETE SET NULL`) is the sole
  constraint; the P232 rung drops the auto-named duplicate if a pre-P232
  fresh load created it (fresh and upgraded hosts are identical).

## Consequences

- The deregistration journey is publicly complete: set the dereg date
  (the step-up-gated settings PATCH) → POST `create-f8/` (the shared
  `gst_registration` window) → build the schedule → declare → file. The
  M04 deeper pieces (the retained-asset exact-box compute into Boxes 1/6,
  the cross-cancellation supplies, the outstanding-PAYMENTS gate) stay
  REGISTERED — each its own wave (the one-wave-one-rung cadence).
- The amend-then-F7 lifecycle files again; the supersession evidence is
  honest on both source statuses.
- An expired F7 request is a first-class tombstone: the lister shows it,
  the re-request mints the successor, the revision history survives.
- The trigger's sanctioned-write set is now THREE: the FILED→AMENDED
  transition, the one-shot payment, the AMENDED-row evidence append. The
  RAISE message names all three.
- The v1.2.74 rung is constraint-and-trigger-only: the census HOLDS at
  42/141 (no tables, no policies).
