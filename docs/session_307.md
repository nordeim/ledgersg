I'll start by refreshing the workspace and understanding the current state of the repository.
`session_305.md` is the user's record of my P147 work — no new directive, and the prompt's script list now names only the consolidated set (confirming P147's consolidation). So this is **session 306 / P148**. Starting the baselines + reading the F-06 design (the forward register's top item):
The full F-06 design is registered. Reading the twin's current body + the Python truth for the plan's anchors:
The F-06 design is fully mapped. Checking how the twin's tests invoke it (the churn scope), then writing the P148 plan:
The twin's tests apply it from the schema file directly — my schema edits flow into the tests, but their assertions may pin the divergent semantics. Writing the P148 plan now:
The P148 plan is saved. Reading the twin's test invocation pattern (the apply+call fixture) for the RED suite:
pytest baseline exact (2605). Reading the p109 helpers to reuse the fixture shapes:
All shapes confirmed. Writing the Leg A RED suite:
Verifying the factory imports + fixtures the p109 test uses:
Fixing my imports (the models live in apps.core.models; the factories in tests/conftest; the org/accounts are pytest fixtures):
Applying the same fixture transformation to the remaining five tests:
The RED proof ran (8 failed) but some are import errors, not clean assertions. Fixing the preambles with plain string replaces:
The class is a `unittest.TestCase` — pytest fixtures don't inject there. Checking the p109 house pattern + fixing:
The class names lack the `Test` prefix — renaming for collection:
The five signatures missed the earlier (crashed) swap. Fixing them:
Two tests pass vacuously (the ZP fixture doesn't match the twin's literal `'ZP'` filter; the basis rate agrees pre-alignment by accident). Fixing both to discriminate:
Perfect RED: 8/8 fail on the current twin. Checking the completed baselines, then writing the GREEN patch:
All baselines exact. Reading the twin's remaining regions for the precise GREEN anchors:
Reading the p95 RC test's twin expectations (the re-pin scope for the alignment):
Only three files call the twin (p109/p99/p108 — none use RC lines, so the aligned semantics won't break them). Writing the GREEN patch:
Leg A GREEN (8/8). Now the version-pin succession bumps + the DEPLOYMENT ladder row:
FULL BACKEND GREEN: **2613** (+8). Now Leg B — the pay-stub product call. Locating the route:
No tests or other callers reference the stub — a clean drop. Writing the RED pin + the removal:
RED correct. Reading the exact regions to remove:
Both legs committed. Launching e2e:full + the verification round:
While e2e runs, the docs batch. Finding the API guide's pay row first:
Corpus gate 4/4. Running rls_smoke + writing the session record while e2e runs:
rls_smoke 13/13. Writing the session record + worklog while e2e finishes:
**E2E:FULL 85/85.** Capturing the session-306 screenshots:
The GST surface lives at `/reports`. Capturing 1560 (the sprint surface):
All captures done. Final commit + push:
The session is complete — all commits pushed to `main` and the remote verified at `e2d517ca`. Here is the final report.

## What this session (306 / P148) did

Your `18c51c76` commit carried `docs/session_305.md` (the record of my P147 work — no new directive), and this iteration's prompt introduced no new instruction; notably, its script list now names only the consolidated `setup_leg_*` set, confirming P147's consolidation. The baselines reproduced exactly (pytest 2605, vitest 1009, mobile-nav 17/17 — verdict #109: no TailwindCSS v4 bug, translate PASS), then the forward register's top two items ran as P148 — both backend/SQL legs, no frontend changes.

**1. Leg A — the SQL-twin alignment rung v1.2.37 (F-06, twice forward-registered):** `gst.compute_f5_return` aligned with the Python truth on six seams — the legacy `COALESCE(NULLIF(...))` fallback in every box sum, the positive status list, the P95 RC deemed-supply (the RC value enters Box 1 + its output tax Box 6, not Box 14 alone), Box 13's mapped-lines join (out-of-scope never enters revenue), Box 9 manual-only (the ZP fill removed), and the P145 RC-excluded apportionment/De Minimis basis — plus the recompute idempotence (the prior COMPUTED row is replaced; a FILED period still fails closed via the UNIQUE). A function-body-only rung: census unchanged at 39/129/34, header 1.2.37, the fresh function applied to both databases, 25 in-step version-pin bumps, the DEPLOYMENT §13 ladder row. The 8-test suite was RED-verified against the divergent twin first.

**2. Leg B — the pay-stub product call (F-13):** the dead `POST …/returns/{id}/pay/` route dropped (the URL pattern, `GSTReturnPayView`, `GSTReturnPaymentSerializer`, and the stub service method — a route that could never succeed was a lie in the API contract). The payment rung returns at this path with a real implementation. A 2-test removal pin holds the family gone.

**Test-design finds worth knowing:** the vacuous-pass trap — the Box-9 test initially passed because my ZP fixture's random code never matched the twin's literal `'ZP'` filter, and the basis test agreed with the pre-rung twin by accident (the pre-rung Box 1 never included RC, so the old basis coincidentally computed the same rate); both were fixed to discriminate. Also: the conftest fixtures inject only into plain pytest classes with the `Test` prefix, never a `unittest.TestCase`.

**Verification (all executed):** pytest **2615** · vitest **1009/1009** · tsc/eslint/ruff 0 · mypy ratchet **improved** 684→681 (the dead stub's removal shrank it) · e2e:full **85/85** (8.1m) · rls_smoke **13/13** · the corpus gate 4/4 (manifest 2615/1009/85, badge **3709**) · the mobile-nav/translate probes PASS. `.env.example` unchanged (no new config knobs this sprint; the env gate passed in the suite).

**Deliverables:** the [P148 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P148.md), [session_306.md](/home/z/my-project/ledgersg/docs/session_306.md), the [worklog](/home/z/my-project/ledgersg/worklog.md) entry, the API guide 3.81.0 + the P148 addendum (the pay removal documented as the API-breaking delta), CHANGELOG 3.81.0, both posters, all corpus surfaces, the DEPLOYMENT §13 ladder row, and the screenshots **1552-1559** (pixel-verified) + **1560** (the GST reports surface — where the aligned computation meets the filer).

**Forward register (P149):** F-12 (the jti-bound step-up window), audit 2's schema-carrying rows (H-01 role-scoped MFA enforcement, H-02/M-02 the structured declaration, H-03 DNC, M-04/M-05/M-06), and the payment rung (the real `pay_return` returning at the dropped path).

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ e2d517ca == local HEAD`; the key material shredded in both copies.
