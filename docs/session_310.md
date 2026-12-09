# Session 310 — P150: The Privileged-Seam MFA Enforcement + the Payment UX Panel

**Date:** 2026-12-09 · **Base:** `1108fe55` (the user's session-309 record; P149 landed at `3495c2aa`)
**Inputs:** the P149 plan's §3 forward register + audit report 2; the user's standing cycle (no new directive)
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P150.md`

## 1. What this session was

The standing cycle: refresh (the user's `1108fe55` carried `docs/session_309.md` — the record of my session-308/P149 work), baselines exact (pytest 2632, vitest 1009, mobile-nav 17/17 — verdict #109: no TailwindCSS v4 bug, translate PASS), then the forward register's top two items as P150 — Leg A backend + Leg B frontend, sharing the schema rung **v1.2.39** (COLUMN-ONLY: the census unchanged at 39/129/34).

## 2. The two legs (TDD RED-first)

- **Leg A — H-01, the privileged-seam MFA enforcement (audit 2's "single largest residual authentication risk"):** the residual was precisely bounded at survey — the P139 escalation seam already refuses factor-less *escalation* into the privileged class, but the factor-less actor who *already* holds a privileged role (the org-creation bootstrap Owner — the Owner role carries every CONTROL flag — or a pre-P139 membership) passed every sensitive seam silently. The fix (the audit's own shape, on the P149 plumbing): `core.app_user.mfa_enrolment_deadline` (the 14-day grandfather); the gate's factor-less path gains `_holds_privileged_role` (the seven CONTROL flags via UserOrganisation ⋈ Role) — privileged + factor-less + deadline NULL/elapsed → the typed **403 `mfa_enrolment_required`** whose details carry the enrolment remedy; within the window the seam passes (the countdown); the unprivileged creation tier keeps the opt-in contract. The bootstrap seeding: `_assign_owner_role` stamps the factor-less creator; the rung's idempotent UPDATE seeds existing factor-less privileged members. The 10-test suite (the refusal, the window, the unprivileged silence, the elapsed deadline, the remedy details, the sid-path unchanged, the bootstrap stamp, the rung pins).
- **Leg B — the payment UX panel (the P149 API's first web surface):** the reports page's FILED row gains "Record payment" — a dialog (payment date, the amount defaulting to the return's net GST, the mandatory reference ≤ 100 chars, the non-positive amount refused at entry) → `usePayGSTReturn` → POST the P149 pay route → the **Paid badge** beside the status + the button's retirement. The `PaymentDialog` is its own file (testable); the list serializer gains `paid_at`. The 4-test vitest suite (the defaults, the mandatory reference, the payload shape, the amount gate) + the e2e flow (the API-fixture FILED return in a free 2026 month — the UI's GST tab filters by the as-at year — then the full dialog journey to the Paid badge).

## 3. The churn + the notes

- **The enrolment churn (74+15 failures at the first full run):** every existing test that exercises a sensitive seam as a factor-less privileged Owner hit the new refusal — the honest signal that the enforcement bites. The re-pins (the production-honest posture): the conftest `test_user` and the four self-creating test files (p107/p132/p96/p87) stamp the standing 14-day grandfather window — those suites exercise their own doctrines (filing, exports, hierarchy), and the enrolment doctrine has its own dedicated suite with deliberately unstamped fixtures.
- **The mock-export law (frontend):** adding `usePayGSTReturn` to the hook file broke 25 vitest tests — the reports test files mock `@/hooks/use-reports` with an explicit export list; every new export must join the mocks (the same class as P149's import-class finds).
- **The e2e year-filter subtlety:** the GST tab filters returns by the as-at year — a 2024 fixture row would never render; the flow picks the first free 2026 month from the list API before creating the period.
- **The e2e credential law:** the specs read the per-run minted pair from the runner's env (`npm run test:e2e:full`) — a direct `npx playwright test` invocation fails on the retired hardcoded fallback (P99/L-04).

## 4. The verification matrix

pytest **2642** (2632 + 10; ruff 0; mypy ratchet OK — 684/823) · vitest **1013/1013** (1009 + 4) · tsc 0 · eslint 0 · e2e:full **86/86** (85 + 1 the payment flow) · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2642/1013/86, badge **3741**) · the mobile-nav 17/17 (verdict #109: NO TailwindCSS v4 bug) · translate PASS · the screenshots (session 310: the canonical 8 at **1584-1591** + the sprint's own surface **1592** the payment dialog on the reports page) · the API guide **3.83.0** + the P150 addendum (the enrolment enforcement's consumer-visible shape + the payment UX note) · both posters · the CHANGELOG 3.83.0 · the DEPLOYMENT §13 v1.2.39 ladder row · `docs/session_310.md` + the worklog entry. `.env.example` unchanged (no new config knobs).

## 5. The forward register (P151 candidates)

The P150 plan's §3: **H-02/M-02** — the structured filing declaration (JSONB: the boxes filed, filer, timestamp, myTax confirmation, the computed-snapshot hash) replacing free-text notes; **H-03** (DNC parity CI) · **M-04** (F7 assist) · **M-05** (parity CI) · **M-06** (the corpus gauge); the myTax integration ADR.
