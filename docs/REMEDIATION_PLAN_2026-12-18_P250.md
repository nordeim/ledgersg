# REMEDIATION PLAN — 2026-12-18, P250: the GST InvoiceNow coverage ledger's web surface (the P249 backend's member panel — the P246-P248 web-trio family's own pattern, executed TDD-first)

**The state at the start of this wave:** P249's certification
stands (backend 4388/4388 · vitest 1336/1336 · e2e 86/86 the 49th
proof · badge 5810 · schema v1.2.85 · census 47/154). The
register's next row: **the coverage ledger's WEB surface** — the
member panel that reads the P249 position.

## The scope decision (ADR-P250-0)

The P249 backend landed the distinct coverage ledger
(`gst.invoicenow_coverage_document`, the service's
build/declare/position, the GET/POST
`/api/v1/{org_id}/peppol/invoice-now-coverage/` surface). Nothing
in the web app reads it. The P246-P248 family's own pattern
(backend first, then the surface) closes here: the **CoverageDialog**
on the reports page — the per-return posture beside the returns it
covers.

1. **The endpoint** (`src/lib/api-client.ts`): `invoiceNowCoverage`
   (the org-scoped Peppol family — `?return_id=` optional).
2. **The hook** (`src/hooks/use-organisation.ts` — the P247/P248
   family): `useCoveragePosition(returnId?)` — the honest defaults
   (loading, the error envelope, the empty position).
3. **The component** (`src/app/(dashboard)/reports/coverage-dialog.tsx`
   — the P246 SettlementDialog precedent): the **CoverageDialog** —
   the position badges (SUBMITTED / PENDING / OVERDUE / EXCLUDED
   with the honest counts), the **never-submitted gap callout**
   (the audit's own "required documents never attempted" — the
   overdue set is the compliance posture's own disclosure), the
   **activation honesty note** (`is_configured` is the AP presence,
   NOT the C5/IRAS activation — the H03 naming ask, verbatim in the
   UI), the ledger rows table (the direction/channel/type/reference,
   the earlier-of deadline, the computed status badge, the evidence
   ref, the exclusion's honest reason), and the **declaration form**
   (the INWARD purchase declaration — the P249 POST with the typed
   refusals surfaced inline: `coverage_duplicate_document` /
   `coverage_period_filed`).
4. **The wiring** (`reports-client.tsx`): the returns table's
   **Coverage** row action (the P246 Settlement precedent — the
   per-return posture opens the dialog with that return's
   position).

## THE TDD MODULE (RED first — the card module + the endpoint row)

- **r1**: the position read — the badges render the honest totals
  (the submitted/pending/overdue/excluded counts from the position
  envelope), the never-submitted gap callout carries the overdue
  count, the activation note names the C5/IRAS honesty verbatim.
- **r2**: the rows table — the ledger rows render (the direction,
  the channel, the reference, the earlier-of deadline, the computed
  status badge, the evidence ref), the OVERDUE row is visually
  distinct (the compliance gap is the disclosure).
- **r3**: the declaration form — a valid INWARD declaration submits
  (the POST envelope), the typed duplicate refusal surfaces inline
  (the 400's code → the honest copy, never a generic error).
- **r4**: the honest states — the loading skeleton, the error
  envelope's copy, the empty position (no rows: the "no covered
  documents yet" truth, never a fake zero-posture).
- **r5**: the wiring — the returns table's Coverage action opens
  the dialog (the return's own position), the dialog closes clean.
- **r6**: the endpoint — `invoiceNowCoverage` builds the honest URL
  (the optional return_id param).

The settings-page family's auto-mock extended in-step (the
P247/P248 convention — the new hook's honest default preserved).

## The gates + the corpus

- The four web gates clean: tsc · eslint · vitest (web 1336 → 1343,
  the real count) · the standalone build. Tailwind v4 discipline
  held (the compiled-in utility family only — no legacy config).
- Backend holds 4388; e2e holds 86 (the 50th mobile-nav proof on the
  recert run); the badge re-pins 5810 → 5817; the manifest
  P250/session_507; the corpus-gate family green.

## The deliverables (the wave's tail)

The screenshots (the session-507 set), the `.env.example`
zero-drift sweep, the worklog, the session_507b walk, the
completion report, the commit + the SSH push.

## The register after this wave

- **CLOSED this wave**: the coverage ledger's web surface (the
  member panel).
- **REGISTERED**: the logout access-token scoping design; the
  docker/ z-mirror's in-container re-verification at the new
  counts.
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).
