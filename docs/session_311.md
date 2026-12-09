Starting the P149 cycle. First, refreshing the workspace.
`session_309.md` is the user's record of my P149 work — no new directive. This is **session 310 / P150**. Starting the baselines + reading audit 2's schema-carrying rows:
`session_309.md` is the user's record of my P149 work — no new directive, so this is **session 310 / P150**. The register's top items are audit 2's H-01 (role-scoped MFA enforcement) + the payment UX. Checking the role/permission model for the H-01 design:
The `is_privileged` machinery already exists (P139). Checking its current consumers:
The design is settled — the P139 escalation seam exists, so H-01's residual is the factor-less privileged actor at the sensitive seams. Checking the baselines + the invitation bootstrap shape:
All baselines exact (2632 / 1009 / 17-17 / translate PASS). Finding the OWNER bootstrap site:
The bootstrap picture is complete. Checking the frontend's return-detail surface for Leg B:
The design is complete. Writing the P150 plan:
The P150 plan is saved. Leg A RED — checking the typed-exception pattern first:
Writing the Leg A RED suite:
RED proof: the collection fails on the missing vocabulary (`MfaEnrolmentRequired` doesn't exist) — the suite can't even load against the current code. Writing the GREEN patch (exception + model + schema + gate + bootstrap):
Two test-fixture issues (the org CHECK + the source gate's scope). Fixing:
The `_member` helper's argument order is wrong in my calls. Fixing it to derive the org from the role:
A test-design bug — a +3d deadline means the window is open (no refusal). Fixing to the elapsed shape:
**Leg A GREEN (10/10).** The churn census — the privileged factor-less actors in existing tests may now refuse at the seams:
The conftest org is created via ORM (not the bootstrap path). The honest churn fix: the `test_user` fixture stamps the standing grandfather window:
The three files pass. Checking the p96 role-hierarchy failures + the remaining singles:
p96 green. The version-pin succession bump + the full suite:
The ladder row again. Adding the v1.2.39 entry:
All 5 are import sorting — auto-fixing:
**FULL BACKEND GREEN: 2642** (Leg A complete). Now Leg B — reading the reports surface's structure:
The full picture. Checking the reports e2e spec's fixtures (the FILED-return journey):
The e2e fixture pattern is clear. Writing Leg B — first the backend rider (the list's `paid_at`), then the RED vitest:
Writing the Leg B RED test first (the dialog's own file + the vitest):
The model line has no trailing comma. Fixing:
The rider landed. Writing the Leg B RED test (the dialog's own file):
RED proof (the import fails against the missing component). Writing the GREEN — the dialog component:
Form-validation timing — adding `mode: "onChange"` + the test's async waitFor:
The click fires while the button is still disabled. Awaiting the enablement first:
**The dialog 4/4.** Now the wiring (endpoint + hook + row):
The dialog block references the wrong list variable. Checking the name:
The test mocks need the new export. Finding all of them:
**FULL VITEST GREEN: 1013.** Now the e2e flow — reading the reports spec's shape:
Writing the e2e payment flow into the reports spec:
Running the new e2e flow against the live backend:
The runner mints per-run credentials. Checking its mechanism:
The full e2e runs (~8 min). Meanwhile, the final backend round + the docs batch:
The backend holds (2642 / ruff 0 / mypy OK). Writing the docs batch while the e2e runs:
34/86 clean. Writing the session record + worklog while it finishes:
rls_smoke 13/13 on the restarted server. The worklog entry while the e2e finishes:
One e2e failure (85/86). Investigating:
The real response shapes differ. Fixing both helpers:
The password is runner-minted — re-running the full suite (the supported path, ~8 min):
While the e2e re-runs, writing the sprint-surface capture script (1592 — the payment dialog):
The generate fails. Reproducing the exact journey via curl to see the error body:
The generate route 404s — checking the real URL pattern:
The generate is a POST to the detail URL with `?force=true`. Fixing the spec + verifying via curl:
**Leg A working live** — but the demo book's Owner has no stamp (the rung's seed never ran on the dev DB). The seed is part of the rung — applying it to `ledgersg_dev` (the demo/e2e host):
The seed works (18 grandfathered, the file passes). Fixing the spec's generate URL + re-running:
While the e2e runs, committing the P150 execution:
The flow reached the dialog — but the empty period's net GST is 0.00, so the positive-amount gate disables the submit. The fixture needs a filed return with real figures (the boxes-override filing path):
The cwd drifted. Re-running from the web root:
While the e2e runs, improving the 1592 capture (fill the fields so the panel renders actionable):
1592 captured. Waiting for the e2e before the canonical captures (the same order as P149):
The boxes-filing fails. Reproducing via curl:
The derived boxes are server-computed — only the value boxes are overridable. Fixing:
The journey verifies manually. The fifth e2e run:
**E2E:FULL 86/86** (exit 0). The canonical captures + the docs batch:
Four stale rows in specific formats. Fixing them:
The earlier script crashed before the CLAUDE fix. Running it now:
**The corpus gate 4/4.** The final commit + push:
The session is complete — all commits pushed to `main` and the remote verified at `402e71c0`. Here is the final report.

## What this session (310 / P150) did

Your `1108fe55` commit carried `docs/session_309.md` (the record of my session-308/P149 work — no new directive), so this session followed the standing cycle. The baselines reproduced exactly (pytest 2632, vitest 1009, mobile-nav 17/17 — verdict #109: no TailwindCSS v4 bug, translate PASS), then the forward register's top two items ran as P150 — Leg A backend + Leg B frontend, sharing the schema rung **v1.2.39** (COLUMN-ONLY: the census unchanged at 39/129/34).

**1. Leg A — the privileged-seam MFA enforcement (audit 2's H-01, "the single largest residual authentication risk"):** the survey found the residual precisely bounded — the P139 escalation seam already refuses factor-less *escalation*, but the bootstrap Owner and the pre-P139 memberships passed every sensitive seam silently. The fix (the audit's own shape, on the P149 plumbing): `core.app_user.mfa_enrolment_deadline` (the 14-day grandfather, seeded by the rung's idempotent UPDATE); the gate's factor-less path checks the privileged class (the seven CONTROL flags) — privileged + factor-less + deadline elapsed/never-granted → the typed **403 `mfa_enrolment_required`** carrying the enrolment remedy; within the window the seam passes; the unprivileged creation tier keeps the opt-in contract. The 10-test suite. **Leg A was proven live in an unexpected way:** the demo host's Owner hit the new refusal mid-session — until the rung's own seed ran (18 factor-less privileged members grandfathered on the dev host).

**2. Leg B — the payment UX panel (the P149 API's first web surface):** the reports page's FILED row gains "Record payment" — a dialog (date, the amount defaulting to the return's net GST, the mandatory reference, the non-positive refusal) → `usePayGSTReturn` → the P149 pay route → the Paid badge. The 4-test vitest suite + the e2e flow (an API-fixture FILED return with real figures through the dialog to the Paid badge).

**The live finds worth knowing:** the mock-export law (a new hook export must join the reports test mocks — 25 vitest failures until it did); the e2e generate seam (the compute is the detail URL's own POST with `?force=true`, no `/generate/` route); the e2e response shapes; the overridable-boxes law (box4/8/18/20 are server-derived — a fixture filing overrides value boxes only); and the enrolment churn (74+15 failures — every test exercising a seam as a factor-less Owner; re-pinned honestly with the standing grandfather stamp).

**Verification (all executed):** pytest **2642** · vitest **1013/1013** · tsc/eslint/ruff 0 · mypy ratchet OK (684/823) · e2e:full **86/86** (exit 0) · rls_smoke **13/13** · the corpus gate 4/4 (manifest 2642/1013/86, badge **3741**) · mobile-nav 17/17 + translate PASS. `.env.example` unchanged (no new config knobs).

**Deliverables:** the [P150 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P150.md), [session_310.md](/home/z/my-project/ledgersg/docs/session_310.md), the worklog entry, the API guide 3.83.0 + the P150 addendum, CHANGELOG 3.83.0, both posters, the DEPLOYMENT §13 v1.2.39 ladder row, and the screenshots **1584-1591** (pixel-verified) + **1592** (the payment dialog).

**Forward register (P151):** H-02/M-02 — the structured filing declaration (JSONB); H-03 (DNC parity CI) · M-04 (F7 assist) · M-05 (parity CI) · M-06 (the corpus gauge); the myTax ADR.

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ 402e71c0 == local HEAD`; the key material shredded in both copies.
