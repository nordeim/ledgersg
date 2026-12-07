# Remediation Plan — P113: the repo-wide query budget

> **Date:** 2026-12-07 · **Sprint:** P113 · **Session:** 250
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P112-remediated**
> codebase BEFORE this plan was written (HEAD `74a80864`).
>
> **Baseline reproduced before any change:** backend **1904 ×1**
> (106.85s; run 2 + vitest in flight) · vitest 920/920 expected · tsc 0
> · mobile-nav **17/17 — the 53rd consecutive verdict: NO TailwindCSS
> v4 bug** · e2e:full 81/81 expected · the stack live (PG 17 :5432,
> Redis :6379 PONG, backend :8000 login 200, web :3000 307).

## 0. The validation ledger

### The finding (R2 L-02, verbatim from the audit)

> **L-02 — Low — N+1 proven on 3 paths; no repo-wide query budget**
> · Location: P89 gates (payment-void, cash-position,
> DocumentSummaryView: 4/6/18 → ≤2/≤2/≤5)
> · Description: *Exemplary per-path RED-first gates; no global policy
> stops the next feature reintroducing the class.*
> · Recommendation: **"Top-10 endpoint query-count smoke in CI with
> ratcheting budgets."** · Confidence: Reasoned · Status: Open

### Re-validation against the P112 code (this session)

- The audit's named per-path gates all stand and pass
  (`test_n1_batch_query_counts_p89.py`,
  `test_detail_query_counts_p29.py`,
  `test_reconcile_query_counts_p30.py`,
  `test_pagination_pushdown_p28.py` — the P28/P29/P30/P89 lineage).
- **Zero `assertNumQueries` usage tree-wide** (the audit's "no global
  policy" confirmed at the mechanization level: the 6 existing gate
  files are hand-written `CaptureQueriesContext` per-path suites).
- **The top-10 surface mapped from the e2e suite** (the endpoints the
  product actually drives; 62/46/32/24/18/16/14 hits):
  1. `invoicing/documents/` (list) — P28 gate stands
  2. `invoicing/contacts/` (list) — P28 gate stands
  3. `gst/returns/` (list) — **no gate**
  4. `accounts/` (list) — **no gate**
  5. `gst/tax-codes/` (list) — **no gate**
  6. `members/` (list) — **no gate**
  7. `pdpa/breach-log/` (list) — **no gate**
  8. `roles/` (list) — **no gate**
  9. `banking/bank-accounts/` (list) — **no gate**
  10. `fiscal-years/` (list) — **no gate**
  (+ `pdpa/subject-access/`, `banking/payments/` — payments has the
  P28/P30 lineage; subject-access rides the breach-log surface)

### The doctrine this sprint follows

The audit's remedy is a **ratchet**, not a one-off: a single CI suite
that measures the top endpoints' SELECT counts on a FIXED substrate
and fails when a count EXCEEDS its recorded budget — budgets may only
shrink (the P112 freeze pattern, applied to query counts). The
existing per-path gates stay untouched (they pin the *N+1-class*
invariants: count-independence); the new suite pins the *absolute*
budgets of the top-10 list endpoints (the next feature that
reintroduces the class fails CI with the exact endpoint + count).

## 1. The work items (TDD, RED-first)

### P113-A — the top-10 query-budget ratchet suite

- **A1 —** `tests/performance/test_top_endpoint_query_budgets_p113.py`
  (NEW `tests/performance/` package; ~12 tests RED-first): one test
  per top-10 endpoint + the two ride-alongs, each
  1. seeding a FIXED substrate (N rows per table — the e2e story's
     own counts: 12 documents, contacts ≥ 5, 2 returns, accounts ≥ 20,
     tax-codes ≥ 5, members 2, breach-log 1, roles ≥ 3, bank-accounts
     1, fiscal-years 1),
  2. hitting the endpoint through `auth_client` under
     `CaptureQueriesContext`,
  3. asserting `SELECTs_touching_the_table <= BUDGET` where BUDGET is
     the **live-measured count at plan time, +1 headroom** (recorded
     per endpoint in the suite's BUDGETS dict — the ratchet: a
     regression fails with the endpoint name + both numbers; a
     shrinking count is a newsworthy GREEN that lets the budget be
     lowered, never raised).
- **A2 —** the ratchet discipline: the BUDGETS dict carries each
  budget's provenance comment (the measured count, the date, the
  headroom rule). Budget bumps are FORBIDDEN without a plan note —
  the test message says so.

### P113-B — the missing-gate endpoints' first measurement

- **B1 —** for the 8 ungated endpoints, the A1 tests ARE their first
  gates (the audit's "no global policy" closed for exactly the
  surface the product drives). If any measurement comes back with a
  count-independence smell (SELECTs scaling with the seeded N), the
  sprint STOPS and downgrades that endpoint to the P89-style
  count-independence gate instead (the honest fix, not a budget over
  an N+1).

### P113-C — the standing pins

- **C1 —** the suite runs in the default CI matrix (no special mark —
  it must run in the plain `pytest -q` pass; ~12 tests, expected wall
  clock < 15s).
- **C2 —** the corpus manifest + the six status surfaces
  (1904 → 1904+N).

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1904+N) · vitest 920 (no web-code change expected —
re-run to prove) · tsc 0 · eslint 0/0 · ruff 0 · mypy ratchet
≤682/823 · **e2e:full 81/81** · the mobile-nav probe (the 54th
verdict) · rls_smoke 13/13 · the corpus gate 4/4 (the manifest bumped
FIRST) · the Docker static gates 57/57 · the env sweep zero drift ·
the screenshots (the canonical session-250 set) pixel-verified.

## 3. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) · the
PINT-SG official artefact vendoring + the live AP round-trip
(R1-M-06) · MFA (R2-M-03) · L-06 hermetic posture · the PAD/doc-corpus
archival refactor · the directly-exempt attribution leg + the annual
true-up + the reg-33 numerator rules (the P109 residuals) · the F7
annual-consolidation mode · the F8 straddling-supplies computation ·
IRAS API filing integration · F-13.
