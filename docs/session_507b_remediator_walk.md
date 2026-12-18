# Session 507b — the remediator's walk: P250, the GST InvoiceNow coverage ledger's web surface

The owner's `docs/session_507.md` carries the session-506 transcript;
this file records the session-507 remediator's walk (the P250 wave).

## The walk

1. **The P249 validation**: the tree stood at the pushed `fcc551e7`
   (the pull brought the owner's session log); the services live;
   the coverage modules spot-checked green (25 rows across the
   service + view + rung + RLS families).
2. **The scope decision** (ADR-P250-0): the register's follow-on
   row — the coverage ledger's WEB surface (the P246-P248 family's
   own pattern: backend first, then the surface). The grounding:
   the reports page's Settlement row action (the P246 precedent)
   + the P150 conditional-mount pattern (the payment dialog) + the
   use-organisation hook family.
3. **TDD RED**: the 5-row CoverageDialog module + the endpoint row
   + the r5 wiring row (7 total).
4. **GREEN lessons**: the ApiError's real signature (status first,
   the typed code the 4th arg); the form clears on the declaration
   success (the test re-types before the duplicate attempt); the
   row actions gate on FILED rows (the r5 substrate needed a FILED
   row, not the substrate's REVIEWED default); the dialog mounts
   conditionally (the P150 pattern — the position query fires only
   when the dialog opens, so the existing reports tests needed no
   mock extension beyond the honest default).
5. **The gates**: vitest **1336 → 1343** (+7 — the exact predicted
   count), tsc 0, eslint 0, the standalone build 0. Tailwind v4
   discipline held (the compiled-in utility family only).
6. **The corpus re-pin**: the bump (23 rows) + the straggler sweep
   (the version cells 3.99.83, the badge URL, the docker runner's
   expect-line, the poster's tiles + sprint labels + plan links,
   the z-summary's session pointer, the SKILL's wave label) — the
   security family re-certified **1525 green**.

## The next session's first items

- The backend full recert (in flight at this writing — the expected
  4388 hold; the backend did not change this wave).
- e2e:full (the 50th mobile-nav proof).
- The REGISTERED rows: the logout access-token scoping design; the
  docker/ z-mirror's in-container re-verification at 1343.
