# Session 504b — the remediator's walk: P247, the UEN claim position web surface

The owner's `docs/session_504.md` carries the session-503 transcript;
this file records the session-504 remediator's walk (the P247 wave).

## The walk

1. **The P246 validation**: the tree stood at the certified P246
   state (`e0dbffd2` — vitest 1325/1325); the pull brought the
   owner's session log + the P246 completion report copy. The
   services were live; the P245 module + the settlement-dialog
   module spot-checked green.
2. **The P247 scope decision** (ADR-P247-0): the web UI surfaces
   trio's SECOND row — the UEN claim position (audit 1's LSG16-M06
   productization half: the backend was rich —
   `get_uen_claim_position` (the honest state read) +
   `UENClaimPositionView` (member-open) + the filing gate
   (`require_verified_uen_filing`) — but `grep uen_claim
   apps/web/src` was empty; the member surface did not exist). The
   plan: `docs/REMEDIATION_PLAN_2026-12-18_P247.md`.
3. **TDD RED**: the vitest module
   (`src/app/(dashboard)/settings/__tests__/uen-claim-card.test.tsx`)
   — 5 rows (r1 VERIFIED + the evidence record, r2 PENDING + the
   window countdown + the filing-gate disclosure, r3 the EXPIRED
   computed state, r4 the LEGACY bridge, r5 the loading skeleton).
4. **GREEN**: the UenClaimCard (the settings card family's shape —
   the shared Card primitives, the Skeleton, the compiled-utility
   Tailwind v4 discipline) + the `useUenClaimPosition` hook + the
   `uenClaim` endpoint.
5. **The selector lessons**: the badge + the posture copy both carry
   the state word (the exact-string badge matches); the filing-gate
   disclosure appears TWICE by design (the posture copy + the amber
   band — the multi-match assertion).
6. **The mock lesson (the P246 lesson's own lesson)**: the
   settings-page family uses the AUTO-MOCK form
   (`vi.mock("@/hooks/use-organisation")` — every export a bare
   vi.fn). The partial-mock spread broke the `vi.mocked(...).
   mockReturnValue` contract (the real function has no mock); the
   honest fix reproduces the auto-mock's own shape (every export a
   vi.fn) with the ONE new export given its honest default.
7. **The gates**: tsc clean, eslint clean, vitest 1330/1330 (the
   +5 rows), the standalone build clean; the corpus re-pin (web
   1325 → 1330, badge 5793) + all 16 corpus-gate modules green (the
   poster's sr-only tile fallback was the last straggler).
8. **The deliverables**: six screenshots (2895-2900, all verified
   non-blank — the settings page's new card among them), the
   `.env.example` zero-drift sweep.

## The next session's first items

- e2e:full (the 47th mobile-nav proof) — in flight at this writing.
- The backend full-suite recert at the clean P247 tree (the
  backend is untouched this wave — the corpus docs only; the
  counts must read 4377).
- The docker/ z-mirror's in-container verification (the counts
  read 4377/1330/86).
- The REGISTERED rows: the web UI trio's LAST surface (the
  break-glass record), the InvoiceNow purchases/C5 wave (H03),
  the logout scoping design.
