# LedgerSG — Remediation Plan (P54 Sprint: The Probe-Org GC — The Scratch Substrate's Own Compaction, the INFO-53-1 Closed)

**Date:** 2026-11-30 (session 120)
**Base commit:** `55856f5d` (main — post-P53 + the session-119 log)
**Method for execution:** TDD at the execution level — the RED is the MEASURED accumulation reproduced on the base tree this session (`scripts/p54-probe-probe-org-gc.js`: **2 of 2 scenarios broken**, S1 the probe set measured with no GC tool in existence, S2 the functional proof on a GC'd DB unproven); the GREEN is the same probe green on the remediated tree (the GC executed, the probe set at 0, the idempotence proven, the demo org's canonical set intact, and the REAL p52 probe — the biggest scratch-org minter — re-run green on the GC'd DB) + the full live gate re-run + the full matrix. `skills/` excluded from all checks/tests/compilation; **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the new GC script, the new probe, the capture/verify scripts, and the docs); no schema changes (v1.2.2 carries forward); no new spec files (the probe is the standing gate, the p44–p53 convention).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — **the GC** (`scripts/gc_probe_orgs.py`): a Django-ORM, transaction-wrapped tool that deletes the probe substrate — every user whose email matches the probes' own self-announcing signature (`*@ledgersg.example.sg` — the p50/p51/p52 probes mint `p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg` per run), their orgs ("P50/P51/P52 Probe s? Pte Ltd"), and everything org-scoped beneath them (documents + lines, contacts, journal entries + lines, payments + allocations, bank accounts, sequences, fiscal periods, roles, memberships, audit rows — the Django collector's dependency order handles the RESTRICT/PROTECT web: payments before contacts, memberships before roles, bank accounts before accounts). The ledger's line-immutability trigger (`trg_journal_line_immutable` — the product invariant the P53 compactor already learned to speak) is surgically disabled ONLY inside the atomic block and re-armed before commit; a failure anywhere rolls the guard back to armed. `--dry-run` prints the plan; `--report` counts without deleting (the probe's measurement mode); the run prints the before/after; **idempotent by construction** (a second run finds nothing). The demo org and every non-probe user are untouched by the email signature's construction.
- [ ] T2 — **the standing probe** (`scripts/p54-probe-probe-org-gc.js`): S1 measures the accumulation (`--report` pre), runs the REAL GC, then asserts — the probe set at **0 users / 0 orgs / 0 documents** post-GC, the IDEMPOTENCE (a second GC deletes 0), and the demo org's INTACTNESS (the login works, the canonical 12 rows all present — INV-00001..00011 + CN-00001, the aged report answering). S2 runs the REAL p52 probe (the biggest scratch-org minter: the 311-CN scratch orgs + the p11 spec × 2) on the GC'd DB — the functional proof that the auth, the org creation, the mint, and the spec all still work post-GC (no FK/trigger/RLS damage).
- [ ] T3 — the probe GREEN: 2/2 PASS on the remediated tree.
- [ ] T4 — the full live gate: `npm run test:e2e:full` **48/48** on the GC'd DB (the demo-org proof at full strength).
- [ ] T5 — the full matrix re-run on the remediated tree: backend 1199P/0F/5S (unchanged — zero backend files) · vitest 779/779 (unchanged — zero `src/` files) · `tsc` 0 · eslint 0E/0W · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-sixth + seventy-seventh settlements) + the `translate` probe · the P46-P53 probes re-PASS · **the P54 probe 2/2** · ruff 148/73 exact · `make lint-mechanical` exit 0 · `npm audit` 0 · `build:server` green + `prod-csp-smoke.js` 5/5 · the coverage ratchet green.
- [ ] T6 — 8 DOM-verified + pixel-verified screenshots (384-391, the session-108/112/116 capture conventions): the standing surfaces on the canonical state (the substrate gate asserting the canonical contract before any capture — the GC must not touch the demo book).
- [ ] T7 — the `.env.example` zero-drift sweep re-run (the P54 surfaces read the same DB vars the compactor reads).
- [ ] T8 — the docs truth pass: README (the P54 milestone + the Overall row P0–P54), CLAUDE 2.54.0 → 2.55.0, AGENTS (the header truths + the P54 lesson: **the probes that mint scratch state to prove contracts must also name their mint's signature, so the state they accumulate is collectable — a signature-based GC beats a row-by-row cleanup, and it speaks the same DB guards the product's own immutability triggers enforce**), SKILL 2.40.0 → 2.41.0, PAD 3.43.0 → 3.44.0, DEPLOYMENT (the P54 revision note + the GC in §9's substrate story next to the compactor), the API guide validated (**NO bump — no contract change; the GC is a DB-level tooling client**), ci.yml check, the worklog, the session-120 log, this plan's report.
- [ ] T9 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper (the `--remote git@github.com:nordeim/ledgersg.git` override) + the post-push raw logs (session-121/122).

---

## 1. The audit (Mode C) — the findings

### Medium (the headline)

**E2E-P54-M1 — the probe substrate's accumulation (the registered INFO-53-1, closed one sprint after its registration): the DB grows forever with the probes' minted scratch state, and no collection path exists.**

- **The measured accumulation (this session, base tree `55856f5d`, the live DB):** **33 probe users + 33 probe orgs** (of 49 total users — 67% of the DB's users are probe mints), carrying **1234 documents, 300 journal entries, 38 contacts** — every one minted by the p50/p51/p52 probes' per-run scratch states (the p52 probe alone mints two orgs carrying 311 CNs each per run: a 210-CN org and a 101-CN org). The growth: every standing-gate run of the p50/p51/p52 probes adds 2–3 more users+orgs+their data, forever. The DB's working set grows with every CI cycle, invisible to every gate (the orgs are RLS-isolated — no cross-org effect), exactly the class the P53 sprint closed for the demo org.
- **The signature (self-announcing, the P53 lesson applied):** the probes mint their users as `p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg` and their orgs as "P50/P51/P52 Probe s? Pte Ltd" — the mint announces itself in the email domain, exactly as the e2e journeys' line descriptions announce themselves with the `e2e` prefix. A signature-based GC needs no row-by-row allowlist and stays correct as the probes evolve (a future p55 probe that keeps the convention is collected automatically).
- **The fix (T1):** the GC — the signature-based (every user with an `@ledgersg.example.sg` email), FK-safe (the Django collector's dependency order over the org-scoped tree, the line-immutability trigger surgically bypassed inside the atomic block and re-armed before commit), `--dry-run`/`--report` modes, idempotent reset.

### Low

**E2E-P54-L1 — the docs truths: the standard roll-forward.** README (the P54 milestone + the Overall row P0–P54), CLAUDE 2.55.0, AGENTS (the header gate row + the P54 lesson), SKILL 2.41.0, PAD 3.44.0, DEPLOYMENT (the P54 revision note + the GC in §9), the worklog + the session-120 log + this plan's report. **The API guide stays un-bumped** — no API contract changes (the GC speaks the ORM, not the API).

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` 17/17 (the seventy-sixth settlement) + the `translate` probe PASS; the trap-4 site statically clean; the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current** — `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` driving **779 unit specs (92 files) + 48 e2e specs**, all green through the configs this session.
- **The recent-changes audit (the P53 commits)** — the compactor + the p53 probe re-read: sound (the trigger bypass is transactional and re-arms; the cache invalidation is best-effort-logged; the probe's canonical arithmetic was corrected by the execution and pins the live contract).
- **The environment:** the RECOVERED-host path again (the recycle kept everything; the stack answered before any rebuild).

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

The evidence set (`scripts/p54-probe-probe-org-gc.js`):
1. **S1** (the probe set): the accumulation's context documented (the audit's measurement: 33 users / 33 orgs / 1234 documents / 300 JEs on the base tree), then the GC's `--report` → **the tool does not exist → exit 1 → FAIL**.
2. **S2** (the functional proof on a GC'd DB): never reached (S1 fails first).

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1 | **The GC** — the signature-based deletion (every `*@ledgersg.example.sg` user + their orgs + everything org-scoped), the Django collector's dependency order, the line-immutability trigger bypass inside `transaction.atomic()`, `--dry-run` / `--report`, idempotent, before/after printed. | S1 flips: the probe set at 0/0/0 post-GC + the idempotence (a second run deletes 0) + the demo org's canonical 12 rows intact (the API assertions). |
| T2 | **The probe** (S1 + S2 as above). | S2 flips: the REAL p52 probe PASSES on the GC'd DB (the auth, the org creation, the 311-CN mint, the p11 spec × 2 — the functional proof). |

### Phase 3 — the full gate matrix (the remediated tree, the GC'd DB)

1. The full live gate: `npm run test:e2e:full` **48/48** on the GC'd DB.
2. The full matrix: backend **1199P/0F/5S** · vitest **779/779 (92 files)** · `tsc` 0 · whole-tree eslint **0E/0W** · `rls_smoke` **13/13** · `mobile-nav-audit.js` **17/17** (the seventy-seventh settlement) + the `translate` probe PASS · the P46-P53 probes re-PASS (each minting its fresh scratch state — then a FINAL GC run before the captures, the cycle the P54 story tells: mint → prove → collect) · **the P54 probe 2/2** · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · ruff **148/73** exact · `npm audit` 0 · the coverage ratchet green.
3. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/384-391_*_session120.png`, md5-unique) — the standing surfaces on the canonical demo state.
4. The `.env.example` truth sweep re-run (zero drift).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P54 milestone section; the Overall row P0–P54 |
| CLAUDE.md | version 2.54.0 → 2.55.0, the status block, the P54 milestone |
| AGENTS.md | the header gate row; the P54 lesson (the probes' mint signature) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.40.0 → 2.41.0 |
| Project_Architecture_Document.md | version 3.43.0 → 3.44.0; the GC in the tooling story |
| docs/DEPLOYMENT.md | the P54 revision note; the GC in §9 (the substrate story, next to the compactor) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — no API contract changes |
| worklog.md | the session-120 entry (prepended) |
| docs/session_120.md | the polished session log |
| .github/workflows/ci.yml | the header counts (if stale) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the probe substrate's accumulation (E2E-P54-M1 — closes the registered INFO-53-1, one sprint after its registration; with it the P53 compaction story is complete at both layers: the demo org's story restorable, the probe substrate collectable).

**Registered this sprint (documented residuals, not shipped):**
- **INFO-54-1:** the GC and the compactor are separate tools over adjacent substrate classes (the demo org's e2e fodder vs the probes' scratch orgs). A single `make substrate-reset` entry point (compactor + GC + the bootstrap re-run) is the registered refinement for the day the two stories need one command.

**Still deferred (with rationale, unchanged unless noted):** INFO-52-1's response-size trade (drift-controlled since P53); INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); INFO-45-1 (the cold-reload 401 console-noise class — observed again this session); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P53 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the 2-scenario probe output on the base tree — the accumulation documented, the GC absent).
- The GREEN: the probe 2/2 PASS (the probe set at 0, the idempotence, the demo org intact, the p52 probe green on the GC'd DB) + the full live gate 48/48 on the GC'd DB.
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 779/779 · ruff 148/73 · 17/17 · 13/13 · 5/5 · 48/48).
- **Zero production source files in the diff**; `skills/` untouched by all checks; `git status` shows only the intended files.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P54` convention; the session-120 log; the worklog entry; 8 pixel-verified screenshots (384-391); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits (the code, the screenshots, the docs) to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-121/122).

## 6. Open decisions (resolved with judgment)

- **Signature-based, not row-by-row** (the P53 lesson applied): the GC's key is the probes' own email domain `@ledgersg.example.sg` — self-announcing, forward-compatible (a future p55 probe keeping the convention is collected automatically), and visible when it fails (the probe's post-GC zero assertion catches a probe that stops signing).
- **Org-delete via the Django collector, not hand-rolled cascades.** The collector's dependency order already respects the RESTRICT/PROTECT web (payments before contacts, memberships before roles, bank accounts before accounts); the only guard needing surgery is the journal-line trigger, bypassed exactly as the P53 compactor learned.
- **The users are deleted too.** The probe users are as much mint as their orgs (67% of the DB's users); their deletion cascades the token/membership rows. The demo user and every real user are outside the signature by construction.
- **A separate GC, not a compactor flag.** The two substrate classes have different owners (the demo org's story vs the probes' scratch state) and different signatures (line descriptions vs email domain); the registered INFO-54-1 notes the single-entry-point refinement.
- **S2 uses the p52 probe** — the biggest scratch-org minter (311 CNs × 2 orgs + the p11 spec × 2): proving the GC against the heaviest mint is the strongest functional proof that the DB is undamaged.
- **The mobile-nav verdict needs no code change** (17/17 + the translate probe PASS); **the vitest/playwright configs need no change** (verified in place, current, driving the full suites green).
