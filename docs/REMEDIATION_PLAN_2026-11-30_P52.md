# LedgerSG — Remediation Plan (P52 Sprint: The Full-Set Contract — Every Contract-Bearing Pick Sees the Complete State, Never a Bounded Subset)

**Date:** 2026-11-30 (session 112)
**Base commit:** `90407b61` (main — post-P51 + the session-111 log)
**Method for execution:** TDD at the execution level — the RED state is the executed scratch-org scenario set reproduced on the base tree this session (`scripts/p52-probe-full-set-contract.js`: **2 of 2 scenarios broken**, each failing for a distinct, named reason — the beyond-the-bound credited-map 400 in the p11 helper; the exact-border credited-map 400 + exit 1 in the bootstrap script); the GREEN is the same probe green on the remediated queries + the full live gate re-run (`npm run test:e2e:full` 48/48 — the P51 run-stability gate holds) + the two-consecutive-run proof where the matrix re-runs it. `skills/` excluded from all checks/tests/compilation; **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the e2e helper's query, the bootstrap script's two queries, two standing probes' reads, the new probe, and the docs); no schema changes (v1.2.2 carries forward); **no new spec files** (the probe is the standing gate, the p44–p51 probe convention).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — the p11 helper's CN query goes unbounded (M1 — the registered INFO-51-1, closed): `?type=SALES_CREDIT_NOTE&limit=200` → `?type=SALES_CREDIT_NOTE` (the additive full-set mode — the documented back-compat shape that returns the COMPLETE filtered set; the same mode the helper's own UNBOUNDED documents query one line above already uses, and the credit-notes journey's queries). The registered refinement ("a paginated walk") is superseded by the simpler contract-true form: the pick's ingredient must be the full set, and the API documents the no-`limit` mode as exactly that.
- [ ] T2 — the bootstrap script's two pick queries go unbounded (M1's sibling — the P50/M2 pick's own ingredients): `?type=SALES_INVOICE&status=APPROVED&limit=100` → no limit; `?type=SALES_CREDIT_NOTE&limit=100` → no limit. Same contract, same fix; the fresh-invoice fallback stays.
- [ ] T2b — the two standing probes' contract-bearing reads go unbounded (the sibling seams — the P51 lesson "audit the siblings of every fixed seam" applied to the fix's own class): `scripts/p47-probe-ar-reconciliation.js` (4 sites — the aged-AR expectation is computed over these reads; a bounded read silently mis-verifies on an accumulated substrate beyond 100 rows) + `scripts/p48-probe-posting-basis.js` (1 site — the target-invoice pick; beyond 100 APPROVED invoices the find() misses rows and the probe false-fails). The historical capture scripts (session 74-98) stay as-is — they are one-session artifacts, superseded by the current capture script (session 108, already unbounded).
- [ ] T3 — the probe GREEN: `node scripts/p52-probe-full-set-contract.js` 2/2 PASS on the remediated queries (S1 — the helper's credited map sees all 210 CNs, the beyond-bound invoice's headroom is correctly 90, nothing qualifies, the fresh-invoice fallback lands the APPROVED CN, and the probe's invoice stays untouched; S2 — the bootstrap's map sees all 101 CNs, nothing qualifies at the exact border, the fresh-invoice fallback lands the substrate CN, the script exits 0).
- [ ] T4 — the full live gate re-run on the remediated tree: `npm run test:e2e:full` **48/48** (the standing substrate's behavior is byte-identical — the queries' RESULTS are the same set at ≤200 rows; the P51 run-stability gate holds).
- [ ] T5 — the full matrix re-run on the remediated tree: backend 1199P/0F/5S (unchanged — zero backend files) · vitest 779/779 (unchanged — zero `src/` files) · `tsc` 0 · eslint 0E/0W · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-second + seventy-third settlements) + the `translate` probe · the P46/P47/P48/P50/P51 probes re-PASS · **the P52 probe 2/2** · ruff 148/73 exact · `make lint-mechanical` exit 0 · `npm audit` 0 · `build:server` green + `prod-csp-smoke.js` 5/5 · the coverage ratchet green.
- [ ] T6 — 8 DOM-verified + pixel-verified screenshots (368-375, the session-108 capture conventions): the P52 feature surfaces (the credit-notes list — the surface whose pick the fix guards; the invoices list — the pick's candidate walk; the GST F5 COMPUTED tab) plus the standing set (the dashboard, the aged AR, the trial balance, the banking payments, the mobile nav open).
- [ ] T7 — the `.env.example` zero-drift sweep re-run (executed this session on the base tree: 17/17 backend vars read [the 2 framework-read exceptions verified], the web's 2 LIVE vars read; the P52 surfaces read no environment variable).
- [ ] T8 — the docs truth pass: README (the P52 milestone + the Overall row P0–P52), CLAUDE 2.52.0 → 2.53.0, AGENTS (the header truths + the P52 lesson: **a bounded fetch is a guard over a subset of the state** — the P50 superset-guard lesson's mirror image: the P50 guard counted a superset of the contract's predicate and echoed green; the P52 fetch returns a subset of the contract's state and picks blind — both are masks, from opposite sides), SKILL 2.38.0 → 2.39.0, PAD 3.41.0 → 3.42.0, DEPLOYMENT (the P52 revision note + §9's full-set note), the API guide validated (NO bump — no contract change; the additive full-set pagination mode is documented and unchanged), ci.yml check, the worklog, the session-112 log, this plan's report.
- [ ] T9 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper (the `--remote git@github.com:nordeim/ledgersg.git` override) + the post-push raw logs (session-113/114).

---

## 1. The audit (Mode C) — the findings

### Medium-High

**E2E-P52-M1 — the bounded-list contract (the registered INFO-51-1, executed): every contract-bearing pick fetches a SUBSET of the state — the credited maps understate beyond the bound, the picks overstate headroom, and the P51/M1 cumulative-cap 400 returns through the limit; the drift direction (missed qualifying rows) mints per run.**

- **The contract:** a pick that decides "which invoice can carry this credit note" speaks a claim about the COMPLETE state of the org's invoices and credit notes. The documents list's additive pagination (`common/pagination.py`) documents two modes: an explicit `limit` (bounded, max 1000) or **no `limit` — the full filtered set** (the back-compat mode every list speaks). The P51 sprint made the p11 helper's pick cap-aware with a `limit=200` CN query; the P50 sprint gave the bootstrap's pick `limit=100` × 2 — both fixes spoke the cap formula over a BOUNDED ingredient list.
- **The execution evidence (this session, base tree `90407b61`, scratch orgs):**
  - **S1 (the p11 helper):** an org with 21 APPROVED invoices (1090.00 each) where every invoice carries 10 DRAFT CNs of 100.00 (each credited 1000/1090 — 90 of headroom, nothing qualifies). The CN list orders by `-issue_date`, so the OLDEST invoice's 10 CNs are rows 201-210 — **beyond the 200 bound** — and the credited map computes that invoice's headroom as 1090. The pick walks the invoices newest-first, correctly skips the 20 whose headroom the map sees as 90, and hands the OLDEST invoice (whose credits the map never saw) to the 272.50 CN creation → **executed 400 "Cumulative credit (1272.50) exceeds the original invoice total (1090.00)"** — the P51/M1 failure returning through the bound, on a state 10 rows past the limit.
  - **S2 (the bootstrap script, the exact border):** an org with ONE APPROVED invoice (1090.00) fully credited by 101 DRAFT CNs — one OLD CN of 218.00 (row 101, **beyond the 100 bound**) + 100 NEW CNs of 8.72 (the newest 100, all counted; 872 total). The bounded map computes headroom 1090 − 872 = 218.00 ≥ 218.00 → the pick hands the invoice to the script's 218.00 CN creation → **executed 400 "Cumulative credit (1308.00) exceeds the original invoice total (1090.00)" → the script exits 1** — the P50 recovery contract broken on this state (the loud failure is honest, but the recovery is not total).
  - **The drift direction (both surfaces):** beyond the bound, a QUALIFYING row is missed as surely as a credited-out one — the pick finds no candidate in the bounded set and the fresh-invoice fallback mints a new invoice on every run (the P46 mint-forever class — 11 duplicate invoices accumulated there before the fix).
- **The reachability:** the accumulated-substrate drift class (INFO-46-2): the standing substrate carries ~11 APPROVED invoices / ~35 CNs — far below the bounds — but every e2e run adds rows (the banking spec's per-run invoice, the journeys' markers), the operator's real books grow without bound, and the registered class is exactly "an org with more rows than the bound sees rows beyond it". The P51 sprint's own probe (S1's 3-scenario build) sat 2 orders of magnitude below the bound; this sprint's probe builds the state the register named.
- **The fix (T1+T2+T2b):** drop the `limit` params at every contract-bearing surface — the additive full-set mode (the API's own documented complete-set shape). The helper's own UNBOUNDED documents query (one line above the CN query) and the credit-notes journey's queries already speak this mode; the fix makes the credited maps speak it too. The registered paginated-walk refinement is superseded: the full-set mode is simpler, documented, and exactly the contract (a paginated walk would re-implement what the API already provides).

### Low

**E2E-P52-L1 — the docs truths: the standard roll-forward.** README (the P52 milestone + the Overall row P0–P52), CLAUDE 2.53.0, AGENTS (the header gate row + the P52 lesson), SKILL 2.39.0, PAD 3.42.0, DEPLOYMENT (the P52 revision note + §9's full-set note), the worklog + the session-112 log + this plan's report. **The API guide stays un-bumped** — no API contract changes (the additive full-set pagination mode is documented and byte-stable; the fix only changes which mode the CLIENTS request).

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` **17/17** (the seventy-second settlement) + the `translate` probe PASS; the trap-4 site statically clean; the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current** — `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` driving **779 unit specs (92 files) + 48 e2e specs**, all green through the configs this session (779/779 + the e2e baseline run); the P51 run-stability gate holds.
- **The `.env.example` sweep: zero drift both templates** (verified this session — the 15 decouple readers + the 2 framework exceptions + the web's 2 LIVE vars; the P52 surfaces read no environment variable).
- **The recent-changes audit (the P51 commits `1dbfc5ac`/`477d7759`/`029fd65a`)** — the three e2e-spec edits re-read in full (the helper's credited map, the banking picker's search-pin, the quotes marker-substrate self-healing): sound, EXCEPT the CN query's bound (M1, this sprint's finding — the P51 fix's own ingredient list); the p51 probe re-PASS 2/2 on the recovered environment; the baseline matrix exact on every gate (1199P · 779/779 · 48/48 · 17/17 · 13/13 · ruff 148/73 · CSP 5/5 · the probes).
- **The environment:** the RECOVERED-host path (the recycle kept everything — the PG data directory AND its processes, Redis, the venv, node_modules; the stack :8000/:8001-as-ledgersg_app/:3000 answered before any rebuild): the substrate verified (CN-00001 APPROVED), the §3 recovery block not needed this cycle — the strongest form of the recovery proof is the one that never has to run.

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

The evidence set (`scripts/p52-probe-full-set-contract.js`, all executed this session on scratch orgs — non-destructive to the demo substrate):
1. **S1** (the helper's bounded CN map): the REAL p11 spec run against the 21-invoice/210-CN org → **spec exit 1, 0 APPROVED credit notes, the beyond-bound invoice's credits missed by the map, the make()'s 400**.
2. **S2** (the bootstrap's bounded pick at the exact border): the REAL script run against the 101-CN org → **script exit 1, the 400 on the 218.00 creation**.

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1 | **The helper's CN query unbounded** (`?type=SALES_CREDIT_NOTE` — the full-set mode). | S1 flips: the map sees all 210 → the beyond-bound invoice's headroom 90 → nothing qualifies → the fresh-invoice fallback lands the APPROVED CN; the probe's invoice untouched (its 10 DRAFT CNs intact). |
| T2 | **The bootstrap's two pick queries unbounded.** | S2 flips: the map sees 1090 → nothing qualifies at the border → the fresh-invoice fallback lands the substrate CN → exit 0. |
| T2b | **The p47 (4 sites) + p48 (1 site) probes' reads unbounded** — the sibling seams of the same class. | Both probes re-PASS on the standing substrate (the matrix's re-run — behavior-identical at ≤100 rows). |
| T3 | **The probe GREEN:** the same two scenarios re-run on the remediated queries. | `node scripts/p52-probe-full-set-contract.js` → 2/2 PASS. |

### Phase 3 — the full gate matrix (the remediated tree)

1. The full live gate: `npm run test:e2e:full` **48/48** (the standing substrate; the queries' results are the same set at the standing counts — the byte-identical behavior proof).
2. The full matrix: backend **1199P/0F/5S** · vitest **779/779 (92 files)** · `tsc` 0 · whole-tree eslint **0E/0W** · `rls_smoke` **13/13** · `mobile-nav-audit.js` **17/17** (the seventy-third settlement) + the `translate` probe PASS · the P46/P47/P48/P50/P51 probes re-PASS · **the P52 probe 2/2** · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · ruff **148/73** exact · `npm audit` 0 · the coverage ratchet green.
3. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/368-375_*_session112.png`, md5-unique).
4. The `.env.example` truth sweep re-run (zero drift).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P52 milestone section; the Overall row P0–P52 |
| CLAUDE.md | version 2.52.0 → 2.53.0, the status block, the P52 milestone |
| AGENTS.md | the header gate row; the P52 lesson (the subset-guard lesson — the P50 superset lesson's mirror image) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.38.0 → 2.39.0 |
| Project_Architecture_Document.md | version 3.41.0 → 3.42.0; the E2E Testing section's full-set note |
| docs/DEPLOYMENT.md | the P52 revision note; §9's full-set note (the picks speak the complete-state contract) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — no API contract changes (the additive full-set mode was documented all along) |
| worklog.md | the session-112 entry (prepended) |
| docs/session_112.md | the polished session log |
| .github/workflows/ci.yml | the header counts (if stale) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the bounded-list contract (E2E-P52-M1 — closes the registered INFO-51-1 at every contract-bearing surface: the p11 helper, the bootstrap, the p47/p48 probes' reads).

**Registered this sprint (documented residuals, not shipped):**
- **INFO-52-1:** the unbounded queries trade correctness for response size — an org with a pathological document count (tens of thousands) pays a proportional JSON cost per pick. The API's own documented full-set mode has no server-side cap; a streaming/paginated consumer would bound the cost without bounding the contract. Not reachable at any realistic scale (the standing substrate: ~250 documents); registered for the day the API gains a count-aware contract.

**Still deferred (with rationale, unchanged unless noted):** INFO-51-1 CLOSED this sprint; INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); INFO-46-2/46-3 (the accumulated substrate — recoverable, run-stable, and now full-set-complete; the reset question stays open); INFO-45-1 (the cold-reload 401 console-noise class — observed again this session in the e2e run); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P51 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the 2-scenario probe output on the base tree — each failure names its defect: the beyond-bound credited-map 400; the exact-border 400 + exit 1).
- The GREEN: the probe 2/2 PASS on the remediated queries + the full live gate 48/48 on the standing substrate.
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 779/779 · ruff 148/73 · 17/17 · 13/13 · 5/5 · 48/48).
- **Zero production source files in the diff** (the backend `.py` and the web `src/` trees untouched); `skills/` untouched by all checks; `git status` shows only the intended files.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P52` convention; the session-112 log; the worklog entry; 8 pixel-verified screenshots (368-375); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits (the code, the screenshots, the docs) to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-113/114).

## 6. Open decisions (resolved with judgment)

- **Unbounded, not a paginated walk.** The register's named refinement was "a paginated walk"; the additive full-set mode is the API's OWN documented complete-set shape — the pick's ingredient contract IS the full set, and the API provides it in one request. A paginated walk would re-implement a service the API already offers, at the cost of N round trips and a page-boundary seam of its own. The helper's own documents query has spoken the unbounded mode since P11 without incident; the fix aligns the sibling query with it.
- **The sibling probes (p47/p48) are fixed in the same sprint.** The P51 lesson — audit the siblings of every fixed seam — applied to the fix's own class: the p47 probe computes its aged-AR EXPECTATION over bounded reads (a silent mis-verification hazard), the p48 probe picks its target from a bounded list (a false-fail hazard). Both are one-line, behavior-identical-on-the-standing-substrate changes; both re-PASS in the matrix. The historical capture scripts (session 74-98) are one-session artifacts superseded by the current capture script — left as historical documents.
- **The limit=1 sites are correct, not defects.** `quotes.spec.ts`'s `payments/?limit=1` (the newest payment — deliberately the first row) and the bootstrap's `journal-entries/ledger/?limit=1` (reads the envelope's COUNT, not the page) speak row-bounded INTENTS, not state-bounded picks. They stay.
- **No API guide version bump.** No API contract changes — the fix only changes which documented pagination mode the clients request. The guide's pagination contract (the additive full-set mode) was correct all along; the clients were the outliers.
- **The mobile-nav verdict needs no code change.** 17/17 + the translate probe PASS + the static trap-site check (the seventy-second settlement this session, the seventy-third post-change).
- **The vitest/playwright configs need no change.** Verified in place, current, and driving the full suites green (779 specs + 48 e2e through the configs, the coverage ratchet green).
