# REMEDIATION PLAN — 2026-12-18, P247: the UEN claim position web surface (the web UI trio's second row — LSG16-M06's productization half, executed TDD-first)

**The state at the start of this wave:** P246's certification stands
(vitest 1325/1325 · backend 4377/4377 · e2e 86/86 the 46th proof ·
badge 5788 · schema v1.2.84 · census 46/151). The trio's second row:
**the UEN claim position** — the P240/P241 backend family's member
surface productized (audit 1's LSG16-M06: "the claim lifecycle is
operator-shell-only; members cannot see the reservation posture").

## The scope decision (ADR-P247-0)

The backend is rich — `get_uen_claim_position` (the honest state
read: the computed effective state, never a GET-path write) +
`UENClaimPositionView` (GET `/api/v1/{org_id}/uen-claim/`,
member-open per the P210 read doctrine) + the filing gate
(`require_verified_uen_filing`, the P241-era statutory control).
The web app has NO surface: `grep uen_claim apps/web/src` is empty.
The gap is the productization one — the same shape as P246: the
backend's own truth, shown.

This wave lands **the UenClaimCard** — the settings page's card
family's newest member (beside the GST classification card, the
org's identity section):

1. **The lifecycle badge** — PENDING / VERIFIED / EXPIRED /
   RELEASED (plus the LEGACY-bridge posture: the pre-rung holding,
   disclosed), the honest copy for each (a PENDING claim is a
   *reservation*, not a verified identity).
2. **The window** — `days_remaining` + `expires_at` (the honest
   countdown; a PENDING claim past its window reads EXPIRED — the
   computed-state doctrine).
3. **The evidence record** — `evidence_reference` + `verified_at`
   (the operator's verification record; empty on PENDING with the
   "the operator shell verifies" disclosure).
4. **The statutory posture** — the filing-gate disclosure: when the
   org's claim is not VERIFIED, the card names the gate (the
   `require_verified_uen_filing` policy — the filing refusal the
   P241 wave wired), never a silent surprise at File time.

The trio's last surface (the break-glass record) stays REGISTERED;
the InvoiceNow purchases/C5 wave (H03) and the logout scoping stay
REGISTERED.

## THE CLIENT SEAMS

### The endpoint (src/lib/api-client.ts — the org family)

- `uenClaim: (orgId) => /api/v1/${orgId}/uen-claim/` (the
  `endpoints.org` family's own row — check the family's shape and
  follow it).

### The hook (src/hooks/use-organisation.ts — beside useGstRegistration)

- `useUenClaimPosition(orgId)` — the query
  (`[orgId, "organisation", "uen-claim"]`), the envelope's typed
  shape (`{ uen_claim: {...} }` — the API's own envelope).

### The card (src/app/(dashboard)/settings/components/uen-claim-card.tsx)

The settings card family's shape (the shared Card primitives, the
compiled-in Tailwind utility family only — the v4 discipline): the
badge + the window + the evidence rows + the posture band. No
mutation — the lifecycle actions ride the operator shell (the
P210 doctrine); the card is the honest read.

### The settings page (settings-client.tsx)

The card joins the grid (the org identity section — beside the GST
classification card).

## THE TDD MODULE (RED first — `src/app/(dashboard)/settings/components/__tests__/uen-claim-card.test.tsx`)

- **r1**: renders the VERIFIED posture — the badge + the evidence
  record (the reference + the verified date).
- **r2**: renders the PENDING posture — the reservation copy (a
  reservation, not a verified identity) + the window countdown +
  the filing-gate disclosure.
- **r3**: renders the EXPIRED posture (the computed state — the
  past-window PENDING reads EXPIRED, days_remaining 0).
- **r4**: renders the LEGACY bridge — the pre-rung holding
  disclosure (no claim row; the org's own UEN).
- **r5**: the loading/absent states — the skeleton, never a
  fabricated position.

## The gates + the corpus

- The four web gates (tsc / eslint / vitest run / the standalone
  build); the settings family's mock blocks extended in-step (the
  P246 lesson — check which modules mock `use-organisation`).
- The corpus: vitest 1325 → 1325+N; the badge 5788 → 5788+N; the
  manifest P247/session_504; the corpus-gate family green (the
  docker README totals row, the poster tiles, the CLAUDE frontend
  row, the z-sandbox runner lines — the full sweep).
- e2e holds 86; the 47th mobile-nav proof at the wave's close.
- Backend untouched (the docs ring only); the full recert at the
  close (the counts must read 4377).

## The deliverables (the wave's tail)

The screenshots (the session-504 set — the settings page's new card
among them), the `.env.example` zero-drift sweep, the doc ring
(CHANGELOG 3.99.80, the API guide note, the z-refresh P247 entry,
the version cells), the worklog, the session_504b walk, the commit
+ the SSH push.

## The register after this wave

- **REGISTERED (unchanged)**: the web UI trio's LAST surface (the
  break-glass record); the InvoiceNow purchases/C5 wave (H03);
  the logout scoping design.
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).
- **CLOSED this wave**: the UEN claim position web surface (the
  trio's second row).
