# Session 306 — P148: The SQL-Twin Alignment Rung v1.2.37 + the Pay-Stub Product Call

**Date:** 2026-12-09 · **Base:** `18c51c76` (the user's session-305 record; P147 landed at `c84301a3`)
**Inputs:** the P147 plan's §4 forward register + audit report _3; the user's standing cycle (no new directive this time — the script list in the prompt now names only the consolidated `setup_leg_*` set, confirming P147's consolidation)
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P148.md`

## 1. What this session was

The standing cycle: refresh (the user's `18c51c76` carried `docs/session_305.md` — the record of my P147 work), baselines exact (pytest 2605, vitest 1009, mobile-nav 17/17 — verdict #109: no TailwindCSS v4 bug, translate PASS), then the forward register's top two items as P148. No frontend changes this sprint — both legs are backend/SQL.

## 2. The two legs (TDD RED-first)

- **Leg A — F-06 the SQL-twin alignment rung v1.2.37** (the P146-registered design, twice forward-registered): `gst.compute_f5_return` aligned with the Python truth on **six seams** — the legacy fallback `COALESCE(NULLIF(base_line_amount,0), line_amount)` in every box sum; the positive status list (`'APPROVED','SENT','PARTIALLY_PAID','PAID','OVERDUE'`); the P95 RC deemed-supply (the RC value enters Box 1 + its output tax Box 6, not Box 14 alone); Box 13's mapped-lines join (`INNER JOIN gst.tax_code ... f5_supply_box IN (1,2,3)` — out-of-scope never enters revenue); Box 9 manual-only (the ZP fill removed); the P145 RC-excluded apportionment/De Minimis basis (the RC value leaves the numerator AND the denominator) — plus the **recompute idempotence** (the prior COMPUTED row is replaced; a FILED period still fails closed via the UNIQUE). A FUNCTION-BODY-ONLY rung: the census UNCHANGED at 39/129/34, the header 1.2.36 → 1.2.37, the fresh function applied to BOTH databases, **25 in-step version-pin bumps** (the succession convention), the DEPLOYMENT §13 ladder row. The 8-test suite: six behavioral pins (RED-verified against the divergent twin) + the source gates.
- **Leg B — F-13 the pay-stub product call** (the P147-registered decision): the dead `POST …/returns/{id}/pay/` route dropped — the URL pattern + `GSTReturnPayView` + `GSTReturnPaymentSerializer` + the stub service method (the honest 400 that could never succeed; a route that can never succeed is a lie in the API contract). The payment rung returns at this path with a real implementation (the payment columns + the gateway seam). The 2-test removal pin (the source gate + the census test).

## 3. The test-design finds this session

- **The vacuous-pass trap:** the Box-9 test initially passed vacuously — my ZP fixture used a random code (`ZP{hex}`) that never matched the twin's literal `tc.code = 'ZP'` filter; and the basis test agreed with the pre-rung twin by accident (the pre-rung Box 1 never includes RC, so the pre-P145 basis coincidentally computes the same rate). Both fixed to discriminate (the literal seed code via `get_or_create`; the basis test pins Box 1 == 200 — the RC inclusion — alongside the rate).
- **The fixture-injection shape:** the conftest fixtures (`test_organisation`, `test_accounts`) inject only into plain pytest classes (module-level `pytestmark = pytest.mark.django_db`), never a `unittest.TestCase` — and the class needs the `Test` prefix for collection.

## 4. The verification matrix

pytest **2615** (2605 + 10: the 8-test twin suite + the 2-test removal pin; the corpus gate 4/4 — the manifest 2615/1009/85, badge **3709**) · vitest **1009/1009** (no frontend change; the baseline holds) · tsc 0 · eslint 0 · ruff 0 tree-wide · mypy ratchet **RATCHET OK — 681** (IMPROVED from 684: the dead stub's removal shrank the count) · e2e:full **85/85** · rls_smoke **13/13** · the mobile-nav 17/17 (verdict #109: NO TailwindCSS v4 bug) · translate PASS · the screenshots (session 306: the canonical 8 at **1552-1559** + the sprint's own surface **1560** the twin-parity assertion) · the API guide **3.81.0** + the P148 addendum (the pay removal — the API-breaking delta documented; the twin alignment noted as transparent) · both posters (the ds1 P148 head entry + the qw4 stat 3709) · the CHANGELOG 3.81.0 · the DEPLOYMENT §13 ladder row + §7's expected count · `docs/session_306.md` + the worklog entry.

## 5. The forward register (P149 candidates)

The plan's §3: F-12 (the jti-bound step-up window), audit 2's schema-carrying rows (H-01 the role-scoped MFA enforcement, H-02/M-02 the structured declaration, H-03 DNC, M-04 F7 assist, M-05 parity CI, M-06 the corpus gauge), and the payment rung (the real `pay_return` — the payment columns + the gateway seam, returning at the dropped path).
