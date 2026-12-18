# REMEDIATION PLAN — 2026-12-18, P245: the settlement cash/GL linkage wave (the M03 closure — the linked-evidence rung + the DECLARED_SETTLED vs CASH_RECONCILED split — the P244 register's settlement row, executed TDD-first)

**The state at the start of this wave:** P244's certification stands at
pytest 4370 · vitest 1318 · e2e 86 (the 44th mobile-nav proof) · badge
5774 · schema v1.2.83 · census 46/151 · mypy 0/0 + 3432/3432 · ruff
bare 0. The P244 register's four REMAINING rows are the input queue;
this wave executes the **settlement cash/GL linkage** (reports
_18_1#LSG16-M03, _18_2#M03, _18_5#M03) — the direct M03 continuation
of the P239/P242/P243 settlement family (P239 landed the ledger, P242
the one-active reversal backstop, P243 the payload fingerprint; M03 is
the cash-evidence half the audit family kept open).

## The scope decision (ADR-P245-0)

The audit's own recommended fix, executed completely:

1. **Link each allocation to an organisation-scoped `banking.payment`,
   imported `bank_transaction`, or explicit `journal.entry`** — the
   nullable FK trio on `gst.settlement_allocation` + the at-most-one
   CHECK + the duplicate-cash-reuse partial unique backstops.
2. **Distinguish `DECLARED_SETTLED` from `CASH_RECONCILED`** — the
   position read's new cash arm: the linked-evidence sums beside the
   declared sums, the three-state disclosure + the unlinked residue.
3. **Validate amount/date/currency/org and prevent duplicate cash
   reuse** — the `link_cash_evidence` service seam with the typed
   refusal family.
4. **The unmatched-cash exception queue** — the position read's
   `unmatched_cash` disclosure (the linked-cash sums that exceed the
   linked allocations — the bank side's own residue) + the API's
   link surface.

The register's other three rows (the InvoiceNow purchases/C5 wave
[H03], the web UI surfaces trio, the logout scoping design) stay
REGISTERED — each needs its own wave.

## THE SCHEMA RUNG: v1.2.83 → v1.2.84 (the census HOLDS 46/151 — columns + partial unique indexes move neither the table count nor the policy count, the P243 precedent)

### The linkage column family (§P245 on `gst.settlement_allocation`)

```sql
ALTER TABLE gst.settlement_allocation
    ADD COLUMN IF NOT EXISTS linked_payment_id UUID
        REFERENCES banking.payment(id),
    ADD COLUMN IF NOT EXISTS linked_bank_transaction_id UUID
        REFERENCES banking.bank_transaction(id),
    ADD COLUMN IF NOT EXISTS linked_journal_entry_id UUID
        REFERENCES journal.entry(id),
    ADD COLUMN IF NOT EXISTS linked_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS linked_by VARCHAR(100),
    ADD CONSTRAINT chk_settlement_cash_one_evidence
        CHECK (num_nonnulls(linked_payment_id,
                            linked_bank_transaction_id,
                            linked_journal_entry_id) <= 1);
```

The columns are NULLABLE (the legacy rows and the unlinked P239-era
rows keep the `DECLARED_SETTLED` posture — no backfill fiction); the
at-most-one CHECK enforces the single-evidence discipline (one
allocation links ONE cash object; a second cash object is a SECOND
allocation — the append-only doctrine).

### The duplicate-cash-reuse backstops (the P242 one-active precedent)

```sql
CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_payment
    ON gst.settlement_allocation(linked_payment_id)
    WHERE linked_payment_id IS NOT NULL
      AND status <> 'REVERSED';
CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_bank_txn
    ON gst.settlement_allocation(linked_bank_transaction_id)
    WHERE linked_bank_transaction_id IS NOT NULL
      AND status <> 'REVERSED';
CREATE UNIQUE INDEX IF NOT EXISTS uq_settlement_allocation_journal
    ON gst.settlement_allocation(linked_journal_entry_id)
    WHERE linked_journal_entry_id IS NOT NULL
      AND status <> 'REVERSED';
```

One cash object backs at most ONE live allocation (the REVERSED rows
keep their historical links — the append-only evidence); the service
seam converts the race's unique violation to the typed
`cash_evidence_already_linked` refusal.

### The comment block

The §P245 rung comment carries the M03 closure note (the audit's own
vocabulary: the DB proof that money moved, the DECLARED vs CASH split).

## THE SERVICE SEAM (`link_cash_evidence` on `GSTReturnService`)

```python
@staticmethod
def link_cash_evidence(
    org_id: UUID, allocation_id: UUID,
    payment_id: UUID | None = None,
    bank_transaction_id: UUID | None = None,
    journal_entry_id: UUID | None = None,
    linked_by: str | None = None,
) -> SettlementAllocation:
```

The validation family (the audit's own order — org, existence,
currency, then the reuse):

1. The allocation exists + is POSTED (a REVERSED row refuses
   `allocation_reversed`).
2. The evidence exists on the SAME org (the GUC/RLS org guard — the
   P170 transaction-local `set_config` family) — a cross-org link
   refuses `cash_evidence_org_mismatch`.
3. The currency matches the return's base currency (the
   `cash_evidence_currency_mismatch` refusal).
4. The evidence is not already backing a live allocation (the
   read + the unique backstop — the typed
   `cash_evidence_already_linked`).
5. The at-most-one discipline (two evidence keys in one call refuses
   `cash_evidence_one_only`).
6. The stamp: `linked_at = now()`, `linked_by`, the FK column.
7. The audit event (`settlement.cash_linked` — the §19 append-only
   writer, the P239 family's own convention).

## THE POSITION READ (`get_settlement_position` gains the cash arm)

The read keeps its declared figures untouched; the NEW fields ride
beside them:

- `cash_state`: `DECLARED_SETTLED` (no linked evidence on any live
  allocation — the honest P239 posture), `PARTIAL_CASH_LINKED`
  (some links, the linked sums < liability), `CASH_RECONCILED` (the
  linked POSTED sums >= the filed Box-8 liability).
- `linked_sum`: the linked live allocations' amount sum.
- `unlinked_amount`: the unlinked live allocations' amount sum (the
  exception queue's own figure — the declared evidence that still
  lacks its cash object).
- `unmatched_cash`: the linked cash objects' own sums that exceed
  their allocations' amounts (the bank-side residue — the audit's
  "unmatched-cash exception queue" figure).

## THE API (the P239 routing family)

`POST /api/v1/{org_id}/gst/returns/{return_id}/allocations/{allocation_id}/link-cash/`
— the member-level write (the same permission family as the
allocations POST), the typed 400/409 family, the idempotent re-link
(the same evidence key on the same allocation returns the row — the
P243 replay doctrine).

## THE TDD MODULE (RED first — `tests/gst/test_settlement_cash_linkage_p245.py`)

- **a1**: the columns exist (information_schema) + the at-most-one
  CHECK + the three partial uniques (pg_indexes).
- **a2**: the legacy posture — a P239-era allocation (no links)
  answers the position's `cash_state=DECLARED_SETTLED` (the
  no-backfill control).
- **b1**: the accept — link a `banking.payment` → the FK stamped +
  `linked_at`/`linked_by` + the position's `cash_state` moves.
- **b2**: the reuse refusal — a second allocation linking the SAME
  payment answers the typed `cash_evidence_already_linked` (409 at
  the API shape).
- **b3**: the org-mismatch refusal (`cash_evidence_org_mismatch`).
- **b4**: the currency-mismatch refusal (the audit's own validation
  family).
- **b5**: the one-only discipline (two evidence keys in one call →
  `cash_evidence_one_only`).
- **b6**: the REVERSED refusal (a reversed allocation cannot take a
  link; a reversed link does not block a replacement's fresh link).
- **c1**: the position's CASH_RECONCILED state (the linked sums cover
  the liability).
- **c2**: the PARTIAL_CASH_LINKED state + `unlinked_amount`.
- **c3**: `unmatched_cash` (the bank-side residue).
- **d1**: the API row (the typed 409 + the idempotent same-evidence
  replay).
- **e1**: the DB backstop (a direct-SQL duplicate insert violates the
  partial unique — the race's own proof).

## The deliverables (the wave's tail)

The corpus re-pin (v1.2.84 + the census HOLDS note) + the counts
bump + the manifest + the Docker health contract's linkage probes +
the doc ring (CHANGELOG, the API guide's link endpoint entry, the
status rows, DEPLOYMENT §13's ladder step, the z-refresh entry) + the
screenshots (the session-502 set) + `.env.example` zero-drift +
worklog + the session log + the commit + the SSH push.

## The register after this wave

- **REGISTERED (unchanged, owner-scope)**: the InvoiceNow
  purchases/non-Peppol C5 coverage wave (H03); the web UI surfaces
  for the settlement ledger / the UEN claim position / the break-glass
  record (the productization wave — the settlement UI now has the
  cash arm to surface); the logout access-token survival (the
  sid-keyed revocation design option).
- **IGNORED (the owner's standing instruction)**: the dev/demo-posture
  family.
- **CLOSED this wave**: the settlement cash/GL linkage (LSG16-M03 /
  M03 / LSG18-M03's cash half).
