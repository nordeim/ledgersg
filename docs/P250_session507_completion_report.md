# LedgerSG P250 — Session 507 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** backend pytest **4388/4388 (exit 0, zero skips — the hold)** · vitest **1343/1343 (165 files)** · e2e **86/86 (the 50th consecutive mobile-nav proof — 11/11 rows)** · tsc/eslint/build clean · the security family **1525 green** · badge 5817 · `.env.example` zero-drift. **Committed & pushed: main** (remote-verified via the SSH wrapper).

## The wave (the coverage ledger's web surface, per [docs/REMEDIATION_PLAN_2026-12-18_P250.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P250.md))

The register's follow-on row (the P246-P248 family's own pattern: backend first, then the surface): **the CoverageDialog** on the reports page — the per-return posture beside the returns it covers.

1. **The position badges** — SUBMITTED / PENDING / OVERDUE / EXCLUDED: the backend's computed-at-read figures, never a client-side re-derivation.
2. **The never-submitted gap callout** — the audit's own "required documents never attempted": the compliance posture's own disclosure, visually distinct when the gap is non-zero.
3. **The activation honesty, verbatim** — `is_configured` is the AP presence, NOT the C5/IRAS activation; SG Peppol Directory onboarding is the organisation's own setup (the H03 naming ask, rendered in the UI).
4. **The ledger rows table** — the direction/channel/reference/counterparty, the earlier-of deadline (the GST filing date vs the document's own due date), the computed status badge (the OVERDUE_NEVER_SUBMITTED row visually distinct), the evidence ref, the exclusion's honest reason.
5. **The INWARD declaration form** — the P249 POST (the manual purchases / the non-Peppol evidence), with the typed `coverage_duplicate_document` / `coverage_period_filed` refusals surfaced inline, never a generic error.
6. **The wiring** — the returns table's **Coverage** row action (the P246 Settlement precedent — the FILED rows) + the conditional mount (the P150 payment-dialog pattern — the position query fires only when the dialog opens, so the existing reports tests needed no mock extension).
7. **The plumbing** — the `useCoveragePosition` / `useDeclareCoverageDocument` hooks (the use-organisation family) + the `invoiceNowCoverage` endpoint (the optional `?return_id=`).

**7 TDD vitest rows RED-first all green** (the 5-row dialog module + the endpoint row + the r5 wiring row). Web **1336 → 1343** — the exact predicted count. The corpus re-pin: the badge 5817, the manifest P250/session_507, the version cells 3.99.83, the poster's tiles + sprint labels + plan links, the docker runner's expect-lines, the z-summary's session pointer, the SKILL's wave label — the security family re-certified 1525 green. Backend holds **4388**; e2e holds **86**.

## The certifications

- Backend: **4388/4388 exit 0** (the hold — the backend did not change this wave).
- e2e: **86/86** — the 50th consecutive mobile-nav live proof (all 11 rows).
- Six screenshots (2913-2918, verified non-blank); `.env.example` zero-drift (SWEEP OK).
- The doc ring: CHANGELOG 3.99.83, the API guide 3.99.55, [session_507b_remediator_walk.md](/home/z/my-project/ledgersg/docs/session_507b_remediator_walk.md).

## Remaining (the next session's first items)

- The REGISTERED rows: **the logout access-token scoping design** (the register's last design row); the docker/ z-mirror's in-container re-verification at 1343.

The register after the wave: **CLOSED** the coverage ledger's web surface; **REGISTERED** the logout scoping + the z-mirror re-verification; **IGNORED** the dev/demo-posture family per the owner's standing instruction (no z_sandbox env changes).
