# LedgerSG P247 — Session 504 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** vitest **1330/1330 (exit 0)** · tsc/eslint/build clean · all 16 corpus-gate modules green · backend holds **4377/4377** · e2e **86/86** (the 47th consecutive mobile-nav proof) · badge 5793 · `.env.example` zero-drift. **Committed & pushed: main** (remote-verified via the SSH wrapper).

## The wave (the web UI trio's second row — the UEN claim position's member surface, per [docs/REMEDIATION_PLAN_2026-12-18_P247.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P247.md))

1. **The UenClaimCard** (`apps/web/src/app/(dashboard)/settings/components/uen-claim-card.tsx` — the settings page's org-identity section, beside the GST classification card): the claim lifecycle badge (PENDING / VERIFIED / EXPIRED / RELEASED / LEGACY) with the honest posture copy (a PENDING claim is a *reservation*, not a verified identity), the reservation window countdown (`days_remaining` + `expires_at`), the evidence record (the operator's verification reference + date on VERIFIED), and the **filing-gate disclosure** (the `require_verified_uen_filing` statutory control named — never a silent surprise at File time; the LEGACY pre-rung holding disclosed). DISCLOSURE-ONLY by design: the lifecycle actions ride the operator shell (the P210 read doctrine).
2. **The seams**: the `useUenClaimPosition` hook (the use-organisation family) + the `uenClaim` endpoint (`/api/v1/{org_id}/uen-claim/` — the member-open read).
3. **TDD**: 5 vitest rows RED-first, all green; the settings-page family's auto-mock reproduced with the new hook's honest default (the `vi.mocked` contract preserved).
4. **Tailwind v4 discipline held** (the owner's standing ask): only the compiled-in utility family — no arbitrary-value runtime classes; the mobile-nav surface re-proven by the 47th e2e run.

## The certification state

- The four web gates: tsc --noEmit clean · eslint clean · vitest **1330/1330** (the +5 rows) · the standalone build clean.
- The corpus: web 1325 → 1330, badge 5788 → 5793 (the manifest P247/session_504); all 16 corpus-gate modules green — the docker README's expected-totals row, the poster's P247 tiles + the sr-only fallback, the hostinger SKILL's end-state figures, the z-sandbox runner's expect-lines all swept in-step.
- Six screenshots (2895-2900, verified non-blank — the settings page with the new card among them); `.env.example` zero-drift (SWEEP OK).
- The doc ring: CHANGELOG 3.99.80, the API guide 3.99.52 note (no API shape changed), the z-refresh summary's P247 entry, the version cells (3.99.80), [session_504b_remediator_walk.md](/home/z/my-project/ledgersg/docs/session_504b_remediator_walk.md).

## Remaining (the next session's first items)

- The docker/ z-mirror's in-container verification (the counts read 4377/1330/86).
- The REGISTERED rows: the web UI trio's LAST surface (the break-glass record), the InvoiceNow purchases/non-Peppol C5 coverage wave (H03), the logout access-token scoping design.

The register after the wave: **CLOSED** the UEN claim position web surface (the productization row's second third); **REGISTERED** the trio's last surface + H03 + the logout scoping; **IGNORED** the dev/demo-posture family per the owner's standing instruction (no z_sandbox env changes).
