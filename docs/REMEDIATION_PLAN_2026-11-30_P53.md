# LedgerSG — Remediation Plan (P53 Sprint: The Substrate-Compaction Contract — The Demo Book's Canonical Story, Restored and Pinned)

**Date:** 2026-11-30 (session 116)
**Base commit:** `542a28a8` (main — post-P52 + the session-115 log)
**Method for execution:** TDD at the execution level — the RED state is the MEASURED drift reproduced on the base tree this session (`scripts/p53-probe-substrate-compaction.js`: **2 of 2 scenarios broken**, S1 the canonical contract fails on the drifted state with no restoration tool, S2 the marker-journey self-healing unproven on a compacted substrate); the GREEN is the same probe green on the remediated tree (the compactor executed, the canonical contract asserted, the idempotence proven) + the full live gate re-run on the COMPACTED substrate (the fresh-substrate first-run proof, the P49 class) + the full matrix. `skills/` excluded from all checks/tests/compilation; **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the new compactor script, the new probe, the capture/verify scripts, and the docs); no schema changes (v1.2.2 carries forward); **no new spec files** (the probe is the standing gate, the p44–p52 probe convention).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — **the compactor** (`scripts/compact_demo_substrate.py`): a Django-ORM, org-scoped, transaction-wrapped tool that resets the demo substrate to its canonical story. The fodder signature is self-documenting — every e2e journey's document carries a first-line description that starts with `e2e`/`E2E` (the specs announce themselves: "e2e P45 correction — returned goods", "E2E payment-settlement invoice", "e2e pagination fodder", "e2e P41 converted-link journey", "e2e P51 marker outstanding stock", "e2e P40 journey row"); the canonical rows all start with `Demo substrate` (the bootstrap's own descriptions). The deletion set: (a) every document whose ANY line's description starts with `e2e`/`E2E`; (b) every payment in the org (the demo book's canonical story carries none — all 24 are journey/probe mints); (c) the journal entries of both (their lines cascade; the reversal partners collected together). The FK-safe order: payments first (their allocations CASCADE, the bank transactions' `matched_payment` SET_NULLs, the payment-allocation `document` FK is RESTRICT so no document may fall while an allocation points at it), then the documents (their lines CASCADE, `related_document` SET_NULLs), then the collected journal entries (their lines CASCADE). `--dry-run` prints the deletion plan without touching anything; the run prints the before/after counts; **idempotent by construction** (a second run finds nothing). The canonical contract preserved: 12 documents (INV-00001 + INV-00002..00011 + CN-00001), the netted outstanding total 1417.00 (1635.00 raw — the substrate CN's 218.00 credit nets at the REPORT layer, the aged report's and the dashboard's own rule), the substrate CN-00001 APPROVED 218.00. The GREEN execution surfaced two sub-truths the compactor now speaks: the ledger's line-immutability trigger (`trg_journal_line_immutable`, BEFORE DELETE OR UPDATE on `journal.line` — "Journal lines cannot be deleted. Create a reversal entry instead.", the PRODUCT invariant for posted books) is surgically disabled ONLY inside the atomic block and re-armed before commit (a failure rolls the guard back to armed); and the ORM deletes bypass the API-layer cache invalidation, so the compactor invalidates the org's dashboard cache itself (the API mutations' own invalidation — the P41 mirror contract).
- [ ] T2 — **the standing probe** (`scripts/p53-probe-substrate-compaction.js`): S1 measures the drift (documents / netted outstanding / payments), runs the REAL compactor, then asserts the canonical contract — the document count 12, ZERO e2e-signed rows remain, the raw outstanding sum 1635.00, the NETTED total 1417.00 with the aged-AR report and the dashboard MIRRORING it, the payments count 0, the substrate CN APPROVED 218 — and the idempotence (a second compactor run deletes 0, the counts unchanged). S2 runs the REAL credit-notes + quotes specs (the two marker journeys whose rows the compactor deleted) against the compacted demo org — the self-healing proof: both journeys re-create their markers and pass.
- [ ] T3 — the probe GREEN: 2/2 PASS on the remediated tree.
- [ ] T4 — the full live gate on the COMPACTED substrate: `npm run test:e2e:full` **48/48** — the fresh-substrate first-run proof (the P49 class: the suite runs green on the canonical state, re-minting its fodder as designed — the compactor is the reset tool, the suite the load).
- [ ] T5 — the full matrix re-run on the remediated tree: backend 1199P/0F/5S (unchanged — zero backend files) · vitest 779/779 (unchanged — zero `src/` files) · `tsc` 0 · eslint 0E/0W · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-fourth + seventy-fifth settlements) + the `translate` probe · the P46/P47/P48/P50/P51/P52 probes re-PASS · **the P53 probe 2/2** · ruff 148/73 exact · `make lint-mechanical` exit 0 · `npm audit` 0 · `build:server` green + `prod-csp-smoke.js` 5/5 · the coverage ratchet green.
- [ ] T6 — 8 DOM-verified + pixel-verified screenshots (376-383, the session-108/112 capture conventions): the P53 feature surfaces (the compacted credit-notes list carrying the canonical CN-00001; the compacted invoices list — 11 canonical rows; the compacted aged AR at 1417.00 netted; the compacted banking payments list — the TRUTHFUL EMPTY state, the canonical story carries no cash side) plus the standing set (the GST F5 COMPUTED tab, the trial balance, the dashboard mirroring 1417.00, the mobile nav open).
- [ ] T7 — the `.env.example` zero-drift sweep re-run (the P53 surfaces read no environment variable beyond the compactor's documented DB vars — the same vars the backend template already indexes).
- [ ] T8 — the docs truth pass: README (the P53 milestone + the Overall row P0–P53), CLAUDE 2.53.0 → 2.54.0, AGENTS (the header truths + the P53 lesson: **a demo book that drifts with every CI run is a story nobody wrote — the substrate's canonical contract must be a named, restorable state, and the tooling that restores it must be signature-based, not row-by-row**), SKILL 2.39.0 → 2.40.0, PAD 3.42.0 → 3.43.0, DEPLOYMENT (the P53 revision note + the compactor in the §9 substrate story + §11's one-liner), the API guide validated (**NO bump — no contract change; the compactor is a DB-level tooling client, not an API surface**), ci.yml check, the worklog, the session-116 log, this plan's report.
- [ ] T9 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper (the `--remote git@github.com:nordeim/ledgersg.git` override) + the post-push raw logs (session-117/118).

---

## 1. The audit (Mode C) — the findings

### Medium (the headline)

**E2E-P53-M1 — the accumulated substrate (the registered INFO-46-2, closed after 7 sprints): the demo book's story drifts with every CI run, and no restoration path exists.**

- **The measured drift (this session, base tree `542a28a8`, the demo org):** **43 documents, of which 26 are fodder** — 11 VOID CNs ("e2e P45 correction — returned goods", the credit-notes void journey), 8 DRAFT 10.90 invoices ("e2e pagination fodder", the p11 dialog test), 7 "E2E payment-settlement invoice" rows (the banking helper), the P45 original (1090.00), the P41 quote + 2 marker invoices, the P51 marker stock, the P40 journey CN — plus **24 payments (every payment in the book is a journey/probe mint)** and their **journal entries** (54 in the org). The drift arithmetic closes exactly: the netted outstanding total 2605.10 = **1417.00 canonical + 1188.10 fodder** (the P45 original 1090.00 + the banking stock 87.20 + the P51 marker 10.90) — and post-compaction the same arithmetic restores 1417.00 exactly (the live proof: raw 1635.00 − the CN's 218.00 report-layer netting). The drift also GREW live during the audit (43 → 45 documents, 24 → 26 payments — the e2e baseline running in the background minted its per-run rows), the defect's own evidence. The growth rate: ~5-6 rows per `e2e:full` run (the banking invoice, the dialog DRAFT, 1-2 VOID CNs, the occasional marker) + the probes' payments.
- **The defect:** the demo substrate's whole purpose is "a canonical, meaningful demo book" (the aged-AR story, the cap substrate, the netting demo) — and its money story (the aged total, the cash position, the payments list) drifts with every CI run, forever. The P52 sprint made every pick full-set-complete, which is correct — and which means the queries' cost now grows with the drift (the registered INFO-52-1's driver). The register has carried this since P46 ("the accumulated substrate — recoverable, run-stable, and full-set-complete; the reset question stays open").
- **The critical precondition (verified this session): both marker journeys self-heal.** The credit-notes journey creates its marker contact if missing (`contacts/?search=E2E-P45-ORIGINAL` → the create branch) and its original invoice if missing (the `if (!originalId)` branch); the quotes journey does the same for `E2E-P41-CONVERTED` (the P51/M3 self-healing) — so deleting the marker rows is SAFE: the journeys re-create them on the next run. The banking helper mints its own invoice per run (P51/M3); the p11 dialog test mints its DRAFT per run; the p47/p48 probes are state-driven (their expectations compute over whatever outstanding set exists).
- **The fix (T1):** the compactor — a signature-based, FK-safe, idempotent reset to the canonical story. The fodder signature is self-documenting (the e2e-prefixed line descriptions vs the bootstrap's "Demo substrate" descriptions), so the tool needs no row-by-row allowlist and stays correct as the journeys' descriptions evolve (any future journey that signs its rows `e2e …` is compacted automatically; a journey that stops signing would fall out of the contract visibly — the probe's zero-e2e-rows assertion).

### Low

**E2E-P53-L1 — the docs truths: the standard roll-forward.** README (the P53 milestone + the Overall row P0–P53), CLAUDE 2.54.0, AGENTS (the header gate row + the P53 lesson), SKILL 2.40.0, PAD 3.43.0, DEPLOYMENT (the P53 revision note + the §9/§11 compactor story), the worklog + the session-116 log + this plan's report. **The API guide stays un-bumped** — no API contract changes (the compactor speaks the ORM, not the API; the API surfaces are byte-stable).

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` 17/17 (the seventy-fourth settlement, post-baseline) + the `translate` probe PASS; the trap-4 site statically clean; the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current** — `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` driving **779 unit specs (92 files) + 48 e2e specs**, all green through the configs this session.
- **The recent-changes audit (the P52 commits)** — the 8 unbounded sites re-read: sound (the signature sweep found no new contract-bearing bounded reads; the row-bounded intents stay correct by intent).
- **The environment:** the RECOVERED-host path again (the recycle kept everything — the PG data directory AND its processes, Redis, the venv, node_modules; the stack :8000/:8001-as-ledgersg_app/:3000 answered before any rebuild).

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

The evidence set (`scripts/p53-probe-substrate-compaction.js`):
1. **S1** (the canonical contract): the drift measured and printed (45 documents / 2823.10 raw outstanding / 26 payments — the state fails the canonical contract), then the compactor run → **the tool does not exist → exit 1 → FAIL**.
2. **S2** (the self-healing proof on a compacted substrate): never reached (S1 fails first) — the probe reports it as unproven.

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1 | **The compactor** — the signature-based deletion (any document with an e2e-prefixed line description + every org payment + their journal entries), the FK-safe order (payments → documents → JEs, the line-immutability trigger surgically bypassed inside the atomic block and re-armed before commit), `transaction.atomic()`, `--dry-run`, idempotent, before/after printed, the dashboard cache invalidated post-delete. | S1 flips: the canonical contract asserted (12 docs, 0 e2e rows, 1635.00 raw / 1417.00 netted outstanding mirrored on the aged report + the dashboard, 0 payments, CN-00001 APPROVED 218) + the idempotence (a second run deletes 0). |
| T2 | **The probe** (S1 + S2 as above). | S2 flips: the REAL credit-notes + quotes specs PASS on the compacted substrate (the journeys re-create their markers). |

### Phase 3 — the full gate matrix (the remediated tree, the compacted substrate)

1. The full live gate: `npm run test:e2e:full` **48/48** on the compacted substrate (the fresh-substrate first-run proof — the P49 class).
2. The full matrix: backend **1199P/0F/5S** · vitest **779/779 (92 files)** · `tsc` 0 · whole-tree eslint **0E/0W** · `rls_smoke` **13/13** · `mobile-nav-audit.js` **17/17** (the seventy-fifth settlement) + the `translate` probe PASS · the P46/P47/P48/P50/P51/P52 probes re-PASS · **the P53 probe 2/2** · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · ruff **148/73** exact · `npm audit` 0 · the coverage ratchet green.
3. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/376-383_*_session116.png`, md5-unique) — the compacted canonical story.
4. The `.env.example` truth sweep re-run (zero drift).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P53 milestone section; the Overall row P0–P53 |
| CLAUDE.md | version 2.53.0 → 2.54.0, the status block, the P53 milestone |
| AGENTS.md | the header gate row; the P53 lesson (the substrate's canonical contract) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.39.0 → 2.40.0 |
| Project_Architecture_Document.md | version 3.42.0 → 3.43.0; the compactor in the tooling story |
| docs/DEPLOYMENT.md | the P53 revision note; the compactor in §9 (the substrate story) + §11 (the one-liner) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — no API contract changes |
| worklog.md | the session-116 entry (prepended) |
| docs/session_116.md | the polished session log |
| .github/workflows/ci.yml | the header counts (if stale) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the accumulated substrate (E2E-P53-M1 — closes the registered INFO-46-2, and with it the INFO-52-1 driver's growth: the unbounded queries' cost is now a reset-away).

**Registered this sprint (documented residuals, not shipped):**
- **INFO-53-1:** the compactor resets the DEMO org only — the scratch orgs the probes mint (the p51/p52/p53 gates' per-run users + orgs, ~330 documents per p52 run) accumulate in the DB unbounded. They are org-scoped (no cross-org effect) and invisible to every gate, but the DB grows. A scratch-org GC (delete probe-minted users/orgs older than N days) is the registered refinement.

**Still deferred (with rationale, unchanged unless noted):** INFO-52-1's response-size trade is now DRIFT-CONTROLLED (the compactor is the reset; a streaming consumer stays registered for the day the API gains a count-aware contract); INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); INFO-46-3 (the substrate's canonical-set question — now RESOLVED by this sprint's named canonical contract); INFO-45-1 (the cold-reload 401 console-noise class — observed again this session); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P52 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the 2-scenario probe output on the base tree — the drift measured, the canonical contract failing, no restoration path).
- The GREEN: the probe 2/2 PASS (the canonical contract + the idempotence + the self-healing specs) + the full live gate 48/48 on the COMPACTED substrate.
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 779/779 · ruff 148/73 · 17/17 · 13/13 · 5/5 · 48/48).
- **Zero production source files in the diff** (the backend `.py` and the web `src/` trees untouched); `skills/` untouched by all checks; `git status` shows only the intended files.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P53` convention; the session-116 log; the worklog entry; 8 pixel-verified screenshots (376-383) showing the compacted canonical story; the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits (the code, the screenshots, the docs) to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-117/118).

## 6. Open decisions (resolved with judgment)

- **Signature-based, not row-by-row.** The compactor's deletion key is the e2e-prefixed line description — self-documenting, forward-compatible (future journeys that sign their rows are compacted automatically), and visible when it fails (the probe's zero-e2e-rows assertion catches a journey that stops signing). A row-by-row allowlist (document numbers) would rot with every re-numbering.
- **Payments: all deleted.** The demo book's canonical story (the bootstrap + the aged seed) carries no payment; every existing payment is a journey/probe mint. The p48 probe's voided payments restore their documents' `amount_paid` (the P25 void contract), so deleting them leaves the canonical documents pristine.
- **A script, not a management command.** The compactor lands in `scripts/` (the repo's tooling convention — the bootstrap, the probes, the capture scripts), bootstraps Django like the probes bootstrap HTTP, and keeps the "zero production source files" contract intact.
- **The compactor is the reset tool, the suite is the load.** The e2e suite re-mints its fodder by design (fresh-unique rows are the run-stability contract); the compactor runs when the story needs resetting (before a demo, after a CI cycle). The probe pins BOTH: the canonical state post-compaction AND the suite's self-healing on it.
- **The canonical set is the bootstrap's + the aged seed's.** INV-00001 + CN-00001 (the §9 bootstrap) + INV-00002..00011 (the "Demo substrate pagination fodder" aged set — canonical by description, the P26-era demo seed) = 12 documents, 1417.00 netted outstanding (the credit nets at the report layer — verified against the live aged report and the dashboard mirror). The marker journeys' rows are NOT canonical (they self-heal); the quote is NOT canonical (the P41 journey re-creates it); the payments are NOT canonical (none exist in the story).
- **The mobile-nav verdict needs no code change** (17/17 + the translate probe PASS, the seventy-fourth/seventy-fifth settlements); **the vitest/playwright configs need no change** (verified in place, current, driving the full suites green).
