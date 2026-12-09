# REMEDIATION PLAN — P148 (2026-12-09, session 306)
## The SQL-twin alignment rung v1.2.37 (F-06) + the pay-stub product call (F-13)

| Item | Value |
|---|---|
| Input | The P147 plan's §4 forward register + audit report _3 (`docs/Independent_Code_Review_Audit_Report_2026-12-09_3.md`); this session's fresh source validation below |
| Base | `18c51c76` (the user's session-305 record; P147 landed at `c84301a3`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2605** · vitest **1009/1009** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (684) · e2e **85/85** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #109) · translate PASS · the corpus gate 4/4 (manifest 2605/1009/85, badge 3699) |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `18c51c76`) |
|---|---|---|---|
| **F-06** — the SQL twin `gst.compute_f5_return` diverges from the Python truth (audit 1's L-07, extended by _3's N-4) | Medium | **OPEN — this sprint (Leg A)** | The twin (`database_schema.sql:2073-2433`) vs the truth (`calculation_service.py:228-321` + `return_service.py:347-357`). **Six divergences, all confirmed at source:** (1) **Box 1** — Python adds the RC value to Boxes 1/6/14 (the P95 deemed-supply rule, `:313-321`); the twin's Box-1 query sums only `tc.f5_supply_box = 1` lines. (2) **Box 13** — Python counts only `supply_box IN (1,2,3)` (the INNER JOIN on gst.tax_code); the twin sums ALL sales lines including out-of-scope (`:2346-2362`). (3) **Box 9** — the twin fills it from ZP purchases (`:2321-2331`); Python never does (manual-only). (4) **The apportionment/De Minimis basis** — Python is the P145 RC-excluded basis (the RC value leaves the numerator AND denominator, `return_service.py:347-360`); the twin is the pre-P145 `v_box1 + v_box2` (`:2291`, `:2311`). (5) **The legacy fallback** — Python `COALESCE(NULLIF(base_line_amount,0), line_amount)`; the twin reads `base_line_amount` raw (a zero-amount legacy row undercounts). (6) **The INSERT idempotence** — the twin INSERTs a return row per call; a second call for the same period trips the UNIQUE (`:873`). No production caller (four test files invoke the twin). **The fix (the P146-registered design): align the twin — a function-body-only rung, the census UNCHANGED at 39/129/34; header 1.2.36 → 1.2.37; the rung section + changelog row; both databases.** The statuses: the twin's `NOT IN ('DRAFT','VOID')` vs Python's positive list `IN ('APPROVED','SENT','PARTIALLY_PAID','PAID','OVERDUE')` — aligned too (the positive list is the truth). |
| **F-13** — the `pay_return` stub (audit 1's M-10) | Info | **OPEN — this sprint (Leg B)** | The route 400s unconditionally ("the payment rung is not yet shipped"); no frontend caller; the audit's own recommendation: drop the dead route until the payment rung (the honest surface — a route that can never succeed is a lie in the API contract). **The product call: DROP the route + the URL pattern + the serializer + the API guide row (documented in the 3.81.0 addendum as the removal).** The payment rung lands later with a real implementation. |
| **F-12** — the user-wide step-up window (audit 1's M-06b) | Medium | **FORWARD (§4)** | The jti-bound design (which claim to bind; the refresh-rotation interplay) — design-heavy, not this sprint's lane. |
| **Audit 2's schema-carrying rows** | — | **FORWARD (§4)** | H-01 (role-scoped MFA enforcement — cleaner post-P147 but a feature, not a rung), H-02/M-02 (the structured declaration), H-03 (DNC — the parity CI shape), M-04 (F7 assist), M-05 (parity CI), M-06 (the corpus gauge). |

---

## 1. Leg A — the twin alignment rung v1.2.37 (F-06)

The function-body-only edits (the twin at `:2073-2433`):

1. **The legacy fallback + the positive status list** — every box query: `dl.base_line_amount` → `COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)`; `d.status NOT IN ('DRAFT','VOID')` → `d.status IN ('APPROVED','SENT','PARTIALLY_PAID','PAID','OVERDUE')`.
2. **Box 1 + the P95 deemed-supply** — the RC lines (the `is_reverse_charge` tax codes) join the Box-1 sum (their value) AND Box 6 (their output tax): the Box-1/Box-6 queries gain the RC join arms (the Python `:313-321` shape).
3. **Box 13** — the INNER JOIN on gst.tax_code + `tc.f5_supply_box IN (1,2,3)` (only the mapped supply lines — out-of-scope never enters revenue).
4. **Box 9** — the ZP-purchase fill REMOVED (manual-only; `v_box9 := 0`).
5. **The apportionment/De Minimis basis** — the P145 RC-excluded basis: `v_taxable := (v_box1 - v_rc_value) + v_box2`, `v_total := v_taxable + v_box3` (the RC value leaves both the numerator and the denominator; the De Minimis basis the same).
6. **The INSERT idempotence** — delete the prior F5 row for the period before the INSERT (the re-compute doctrine; the second call no longer trips the UNIQUE).

**The gates:** the census UNCHANGED (39/129/34 — function-body only); the version pins → 1.2.37 (the succession bump); the p103 drift gate (the header); the p91 ladder row (DEPLOYMENT §13). The four twin test files re-pin where they assert the divergent shapes (the p95 RC test gains the Box-1/6/8 assertions; the p109 basis tests gain the RC exclusion; the p108 tax-point tests ride the fallback change).

**RED suite:** `tests/invariants/test_twin_alignment_p148.py` — the behavioral pair via the twin's own apply+call pattern: (1) an RC line enters Boxes 1/6/14 (pre-rung: Box 14 only), (2) an out-of-scope sales line stays OUT of Box 13 (pre-rung: counted), (3) a ZP purchase leaves Box 9 at 0 (pre-rung: filled), (4) the RC value leaves the apportionment basis (pre-rung: included), (5) a legacy zero-`base_line_amount` row counts via `line_amount` (pre-rung: 0), (6) the second call for the same period returns a fresh row (pre-rung: the UNIQUE trip), + the source gates (the six conjuncts in the function body + the version pin).

## 2. Leg B — the pay-stub product call (F-13)

Drop the `pay_return` route: the URL pattern + the view + the serializer + the API guide row; the 3.81.0 addendum documents the removal (the payment rung's future home is the same path with a real implementation). The frontend caller census: none (the audit's own finding). The tests: the stub's own test file re-pins (the route is GONE — the 404 shape; the payment rung's tests return with the real rung).

## 3. Forward (registered, not executed)

1. **F-12** — the jti-bound step-up window.
2. **Audit 2's rows** — H-01 (role-scoped MFA enforcement), H-02/M-02 (the structured declaration), H-03 (DNC parity CI), M-04 (F7 assist), M-05 (parity CI), M-06 (the corpus gauge).
3. **The payment rung** — the real `pay_return` (the columns + the gateway seam).

## 4. The verification matrix (the sprint's standing gate)

pytest green (2605 + ~8 Leg A + the Leg B re-pins, minus nothing) · vitest 1009/1009 (no frontend change) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest bump + the surfaces) · e2e:full 85/85 · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the screenshots (session 306: the canonical 8 at **1552-1559** + the sprint's own surface **1560** the twin-parity assertion) · the API guide **3.81.0** (the pay_return removal) · both posters · `docs/session_306.md` + the worklog entry.
