# REMEDIATION PLAN — 2026-12-18, P246: the settlement-ledger web surface (the audit reports' productization ask — the web UI trio's first row, executed TDD-first)

**The state at the start of this wave:** P245's certification stands at
pytest 4377/4377 (exit 0) · vitest 1318 · e2e 86 (the 45th mobile-nav
proof) · badge 5781 · schema v1.2.84 · census 46/151 · mypy 0/0 +
3432/3432 · ruff ×2 clean. The P245 register's productization row is
this wave: **the web UI surfaces** (the settlement ledger / the UEN
claim position / the break-glass record) — the settlement ledger is
the first surface, riding the just-landed P239→P245 backend family
(the allocations ledger, the position read with the cash arm, the
link-cash endpoint).

## The scope decision (ADR-P246-0)

The backend has carried the settlement family since P239, but the
web UI still surfaces only the one-shot Pay seam (the PaymentDialog
— the reports page's own comment: "the settlement evidence on the
FILED statutory record"). The audit's productization ask (the
reports' M04/M12 rows, the owner's session instruction "the web UI
surfaces trio") needs the ledger itself in the UI. This wave lands
**the SettlementDialog** — the reports page's third dialog:

1. **The position read's figures** — the liability, the payments/
   refunds sums, the outstanding/credit figures, the state badge
   (OUTSTANDING → PARTIAL → SETTLED → OVERPAID…).
2. **The cash arm (the P245 productization)** — the
   `cash_state` disclosure (DECLARED_SETTLED / PARTIAL_CASH_LINKED
   / CASH_RECONCILED) beside the declared state, with
   `linked_sum`, `unlinked_amount`, and the bank-side
   `unmatched_cash` figure — the honest two-tier evidence posture
   (the declared figures vs the DB proof that money moved).
3. **The allocations table** — the append-only ledger rows
   (type/amount/date/reference/status + the reversal pointer), the
   POSTED/REVERSED badge family.
4. **The link-cash action** — the P245 endpoint's web surface: a
   payment picker (the org's `banking.payment` rows via the
   existing `usePayments` hook) + the typed-refusal surfacing
   (`cash_evidence_already_linked` 409, the one-only/validation
   400 family — the ApiError.code toast family, the PaymentDialog
   precedent).

The trio's other two surfaces (the UEN claim position, the
break-glass record) stay REGISTERED — each needs its own wave; the
InvoiceNow purchases/C5 wave (H03) and the logout scoping design
remain REGISTERED.

## THE CLIENT SEAMS

### The endpoints (src/lib/api-client.ts — the `endpoints.gst` family)

- `returnSettlement: (id) => /api/v1/${orgId}/gst/returns/${id}/settlement/`
- `allocationLinkCash: (returnId, allocationId) =>
  /api/v1/${orgId}/gst/returns/${returnId}/allocations/${allocationId}/link-cash/`

### The hooks (src/hooks/use-reports.ts — the family beside usePayGSTReturn)

- `useSettlementPosition(orgId, returnId)` — the query
  (`[orgId, "gst", returnId, "settlement"]`), enabled when both
  ids exist.
- `useLinkCashEvidence(orgId)` — the mutation (the POST with the
  evidence key), the typed 409/400 toast family, the
  `cash_evidence_already_linked` 409 rendered as the conflict
  message (never a generic failure), the invalidation of the
  settlement + gst queries.

### The dialog (src/app/(dashboard)/reports/settlement-dialog.tsx)

The PaymentDialog's shape family (the shared dialog primitives, the
Zod-free lean form): the figures grid, the cash-arm disclosure band,
the allocations table, the inline link form (the payment select +
the link button per POSTED-unlinked row). **The Tailwind v4
discipline** (the owner's standing ask): only the compiled-in
utility family, no arbitrary-value runtime classes, the
`translate` property transitions (never `transform:`) — the
Tailwind-V4-Validation-Report's rules.

### The reports page (reports-client.tsx)

The row action beside Pay: **Settlement** (a tertiary button on the
FILED/AMENDED rows) opening the dialog with the row's return id.

## THE TDD MODULE (RED first — `src/app/(dashboard)/reports/__tests__/settlement-dialog.test.tsx`)

- **r1**: renders the position figures (the liability, the state
  badge) from a mocked query.
- **r2**: renders the cash arm — the DECLARED_SETTLED vs
  CASH_RECONCILED disclosure + the linked/unlinked figures.
- **r3**: renders the allocations table rows + the POSTED/REVERSED
  badges.
- **r4**: the link action — picking a payment + submitting fires
  the mutation with the right body; the 409 surfaces the conflict
  message (the ApiError.code family).
- **r5**: the dialog's lean shape — no dialog when the row is not
  FILED (the caller's guard).

The hooks' own rows ride the existing use-reports test family's
patterns (the msw/server mocking convention — check the module's
own shape; if the dialog-level rows cover the contract, the
hook-level module stays lean: the dialog rows + the endpoint
constants row).

## The gates + the corpus

- The four web gates: tsc --noEmit, eslint, vitest run, the build
  (the four-command convention).
- The corpus: the vitest count moves 1318 → 1318+N (the new rows)
  + the badge 5781 → 5781+N; the manifest wave/session fields →
  P246/session_503; the corpus-gate family re-run green.
- e2e stays 86 (the dialog is a form+table surface — the vitest
  rows carry it; the e2e corpus holds this wave, the next e2e
  proof is the 46th mobile-nav run at the wave's close).
- Backend: the tree's backend is untouched except the corpus docs
  (the manifest-driven doc rows) — the spot-recert of the touched
  families + the full-suite recert at the close.

## The deliverables (the wave's tail)

The screenshots (the session-503 set — the reports page's new
dialog among them), the `.env.example` zero-drift sweep, the doc
ring (CHANGELOG 3.99.79, the API guide's settlement-section note
if its wording moved, the z-refresh summary's P246 entry, the
version cells), the worklog, the session_503b walk, the commit +
the SSH push.

## The register after this wave

- **REGISTERED (unchanged)**: the InvoiceNow purchases/non-Peppol
  C5 coverage wave (H03); the web UI surfaces' REMAINING two (the
  UEN claim position, the break-glass record); the logout
  access-token scoping design.
- **IGNORED (the owner's standing instruction)**: the
  dev/demo-posture family (no z_sandbox env changes).
- **CLOSED this wave**: the settlement-ledger web surface (the
  productization row's first third).
