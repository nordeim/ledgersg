# LedgerSG — Remediation Plan (P55 Sprint: The Substrate-Reset Entry Point — The Trilogy Composed, the INFO-54-1 Closed)

**Date:** 2026-11-30 (session 124)
**Base commit:** `f0bc3397` (main — post-P54 + the session-123 log)
**Method for execution:** TDD at the execution level — the RED is the missing entry point reproduced on the base tree (`scripts/p55-probe-substrate-reset.js`: **2 of 2 scenarios broken**, S1 drifts the demo book deterministically via the p47 probe then finds `make substrate-reset` absent — `make: *** No rule to make target`; S2 the full-path idempotence and the functional proof unproven); the GREEN is the same probe green on the remediated tree (one command → both substrate stories reset: the demo book canonical [the P53 compactor] + the probe set at 0 [the P54 GC], the full path idempotent over the bootstrap, the marker journeys green on the reset state, and the final reset leaving the delivered canonical world) + the full live gate re-run + the full matrix. `skills/` excluded from all checks/tests/compilation; **zero production source files in the diff** (the backend `.py` and the web `src/` trees are untouched — the changes are the new root Makefile, the new reset script, the new probe, the capture/verify scripts, and the docs); no schema changes (v1.2.2 carries forward); no new spec files (the probe is the standing gate, the p44–p54 convention).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — **the root Makefile** (NEW, the repo's first): the `substrate-reset` entry point INFO-54-1 named, plus `substrate-reset-full` (the `--full` path) and a help target. The PYTHON resolution prefers the backend venv's interpreter, falling back to `python3`; the DB_* env passes through untouched (the dev defaults live in the scripts).
- [ ] T2 — **the reset script** (`scripts/reset_substrate.py`, NEW): the single composition — (1) the GC (`scripts/gc_probe_orgs.py` — the probe set → 0, idempotent), (2) the compactor (`scripts/compact_demo_substrate.py` — the demo book → the canonical 12 + 0 payments, idempotent, the cache invalidated), (3) the reset's OWN verification via the ORM (the canonical contract: exactly 12 documents with the exact numbers [CN-00001, INV-00001..00011], CN-00001 APPROVED 218.00, 0 payments, the arithmetic raw 1635.00 / netted 1417.00, the probe set at 0) — any mismatch is exit 1 (the reset is a gate, not just an action). `--full` prepends the idempotent bootstrap (`scripts/bootstrap_demo_substrate_session40.sh` against the live stack — register-or-login, reuse-or-create: the §9 fresh-DB recovery path, a no-op reuse on a healthy book). The parseable `RESET OK — canonical N documents · M payments · probe set U users / O orgs · aged A` line for the probe.
- [ ] T3 — **the standing probe** (`scripts/p55-probe-substrate-reset.js`): S1 drifts the demo book deterministically (the p47 probe: the unallocated payment + its void + the JEs), asserts the drift is real, runs `make substrate-reset`, and asserts the canonical contract + the probe set at 0. S2 runs `make substrate-reset-full` (the bootstrap reuses everything on a healthy book; the same canonical contract — the full-path idempotence), then the p53 probe re-run green on the reset state (the functional proof: the p53 probe's S2 IS the marker-journeys-on-the-compacted-substrate gate — the DB fully alive post-reset; the p46 probe's no-growth contract is deliberately NOT the proof here: it requires existing markers, which the reset just compacted away, so the self-healing mint would read as growth — a contract-shape discovery from the first GREEN execution), then the final `make substrate-reset` (the delivered state: canonical + 0).
- [ ] T4 — the probe GREEN: 2/2 PASS on the remediated tree.
- [ ] T5 — the full live gate: `npm run test:e2e:full` **48/48** on the reset substrate (RUN ALONE — the P54 lesson: no browser-driving gates concurrent with the e2e; the serial order is pytest+vitest first, e2e alone, the browser gates last).
- [ ] T6 — the full matrix re-run on the remediated tree: backend 1199P/0F/5S (unchanged — zero backend files) · vitest 779/779 (unchanged — zero `src/` files) · `tsc` 0 · eslint 0E/0W (alone) · rls_smoke 13/13 · mobile-nav 17/17 (the seventy-eighth + seventy-ninth settlements) + the `translate` probe · the P46-P54 probes re-PASS · **the P55 probe 2/2** · ruff 148/73 exact · `make lint-mechanical` exit 0 · `npm audit` 0 · `build:server` green + `prod-csp-smoke.js` 5/5 · the coverage ratchet green.
- [ ] T7 — 8 DOM-verified + pixel-verified screenshots (392-399, the session-108/112/116/120 capture conventions): the standing surfaces on the reset canonical state (the capture script's own substrate gate asserting the canonical contract first — now backed by `make substrate-reset` itself).
- [ ] T8 — the `.env.example` zero-drift sweep re-run (the P55 surfaces read the same DB_* variables the siblings read).
- [ ] T9 — the docs truth pass: README (the P55 milestone + the Overall row P0–P55), CLAUDE 2.55.0 → 2.56.0, AGENTS (the header truths + the P55 lesson: **the composition entry point is itself a gate — the reset verifies the contract it resets to, and the full path must be idempotent over its own recovery**), SKILL 2.41.0 → 2.42.0, PAD 3.44.0 → 3.45.0, DEPLOYMENT (the P55 revision note + `make substrate-reset` in §9's substrate story — the single command the two tools needed), the API guide validated (**NO bump — no contract change; the reset is a DB-level tooling client**), ci.yml check, the worklog, the session-124 log, this plan's report.
- [ ] T10 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper (the `--remote git@github.com:nordeim/ledgersg.git` override) + the post-push raw logs (session-125/126).

---

## 1. The audit (Mode C) — the findings

### Medium (the headline)

**E2E-P55-M1 — the substrate tools are siblings with no single entry point (the registered INFO-54-1, closed one sprint after its registration): three tools, three invocations, no reset contract.**

- **The measured state (this session, base tree `f0bc3397`):** the P53 compactor (`scripts/compact_demo_substrate.py`) resets the demo book's canonical story; the P54 GC (`scripts/gc_probe_orgs.py`) collects the probes' scratch substrate; the session-40 bootstrap (`scripts/bootstrap_demo_substrate_session40.sh`) mints-or-reuses the canonical story on a fresh DB (the §9 path). Three tools, three manual invocations, three output contracts — and **no single command that takes the whole substrate to the canonical world** (the demo book canonical + the probe set at 0) **and verifies it did**. The operational story ("reset the world before the captures / after the drift / on a fresh host") is a two-step ritual with no gate: a half-run (the GC without the compactor, or vice versa) leaves the world half-reset and nothing fails.
- **The fix (T1+T2):** the root Makefile's `substrate-reset` target + the composition script whose last step is a VERIFICATION (the reset is a gate: exit 1 if the canonical contract or the zero-probe-set is not exactly true), with `--full` prepending the idempotent bootstrap (the §9 recovery path, a no-op reuse on a healthy book — the full path idempotent over its own recovery).

### Low

**E2E-P55-L1 — the docs truths: the standard roll-forward.** README (the P55 milestone + the Overall row P0–P55), CLAUDE 2.56.0, AGENTS (the header gate row + the P55 lesson), SKILL 2.42.0, PAD 3.45.0, DEPLOYMENT (the P55 revision note + the single command in §9), the worklog + the session-124 log + this plan's report. **The API guide stays un-bumped** — no API contract changes (the reset speaks the ORM and subprocesses its siblings, not the API; the `--full` path's bootstrap uses the documented public endpoints).

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` 17/17 (the seventy-eighth settlement) + the `translate` probe PASS; the trap-4 site statically clean; the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current** — `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` driving **779 unit specs (92 files) + 48 e2e specs**, all green through the configs this session. No config changes required.
- **The recent-changes audit (the P54 commits):** the GC + the p54 probe re-read — sound (the two-phase JE delete, the PROTECT-web order, the trigger bypass/re-arm; the probe's cycle proof). The delivered P54 state verified present this session: **0 probe orgs, the demo book canonical (12 documents, 0 payments)**.
- **The environment:** the RECOVERED-host path again (the recycle kept everything; the stack answered before any rebuild).

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

The evidence set (`scripts/p55-probe-substrate-reset.js`):
1. **S1** (the single command): the p47 probe drifts the demo book (deterministic), the drift is asserted real, then `make substrate-reset` → **`make: *** No rule to make target 'substrate-reset'` → exit 2 → FAIL**.
2. **S2** (the full-path idempotence + the functional proof): never reached (S1 fails first).

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1+T2 | **The root Makefile + the reset script** — the composition (GC → compactor → verify), the reset as a gate (exit 1 on any contract mismatch), `--full` (the idempotent bootstrap prepended), the parseable RESET line. | S1 flips: one command → the canonical contract + the probe set at 0. |
| T3 | **The probe** (S1 + S2 as above). | S2 flips: `--full` idempotent over the healthy book (the same canonical contract), the p53 compacted-substrate journeys green on the reset state, the final reset leaving the delivered canonical world. |

### Phase 3 — the full gate matrix (the remediated tree, the reset substrate)

1. The full live gate: `npm run test:e2e:full` **48/48**, run ALONE (the P54 lesson enforced in the run order).
2. The full matrix: backend **1199P/0F/5S** · vitest **779/779 (92 files)** · `tsc` 0 · whole-tree eslint **0E/0W** (alone) · `rls_smoke` **13/13** · `mobile-nav-audit.js` **17/17** (the seventy-ninth settlement) + the `translate` probe PASS · the P46-P54 probes re-PASS · **the P55 probe 2/2** · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · ruff **148/73** exact · `npm audit` 0 · the coverage ratchet green.
3. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/392-399_*_session124.png`, md5-unique) — the standing surfaces on the reset canonical state (`make substrate-reset` run before the captures).
4. The `.env.example` truth sweep re-run (zero drift).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P55 milestone section; the Overall row P0–P55 |
| CLAUDE.md | version 2.55.0 → 2.56.0, the status block, the P55 milestone |
| AGENTS.md | the header gate row; the P55 lesson (the composition gate) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.41.0 → 2.42.0 |
| Project_Architecture_Document.md | version 3.44.0 → 3.45.0; the reset entry point in the tooling story |
| docs/DEPLOYMENT.md | the P55 revision note; `make substrate-reset` in §9 (the single command) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — no contract changes |
| worklog.md | the session-124 entry (prepended) |
| docs/session_124.md | the polished session log |
| .github/workflows/ci.yml | the header counts (if stale) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the substrate tools' missing single entry point (E2E-P55-M1 — closes the registered INFO-54-1 one sprint after its registration; the substrate trilogy is composed: the compactor [P53] + the GC [P54] + the bootstrap [`--full`] → one gated command).

**Registered this sprint (documented residuals, not shipped):** none material (the composition closed the register's newest line; no new residual surfaced by the execution).

**Still deferred (with rationale, unchanged unless noted):** INFO-52-1's response-size trade (drift-controlled since P53); INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); INFO-45-1 (the cold-reload 401 console-noise class — observed again this session); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P54 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the 2-scenario probe output on the base tree — the drift real, the entry point absent).
- The GREEN: the probe 2/2 PASS (the single command → the canonical + the zero probe set; the full path idempotent; the marker journeys green on the reset state; the final reset leaving the delivered world) + the full live gate 48/48 on the reset substrate.
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 779/779 · ruff 148/73 · 17/17 · 13/13 · 5/5 · 48/48).
- **Zero production source files in the diff**; `skills/` untouched by all checks; `git status` shows only the intended files.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P55` convention; the session-124 log; the worklog entry; 8 pixel-verified screenshots (392-399); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits (the code, the screenshots, the docs) to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-125/126).

## 6. Open decisions (resolved with judgment)

- **A root Makefile (the repo's first), not a backend target.** The three composed tools live at the repo root (`scripts/`), and the entry point's story is repo-level ("clone → `make substrate-reset`"); the backend Makefile stays backend-local.
- **The reset is a gate, not just an action.** Its last step verifies the contract it resets to (the canonical 12 with exact numbers, 0 payments, the arithmetic, the zero probe set) and exits 1 on any mismatch — a half-run fails loudly instead of silently.
- **Subprocess composition, not imports.** The siblings each self-bootstrap Django and own their argparse; the parent subprocesses them (clean isolation, each tool's output preserved) and bootstraps Django only for its own verification step.
- **`--full` = the idempotent bootstrap prepended.** The bootstrap (register-or-login, reuse-or-create) is the §9 fresh-DB recovery path; on a healthy book it is a no-op reuse, so the full path is idempotent over its own recovery — the probe asserts exactly that. The destruction-recovery story stays the bootstrap's own (the p50 probe's S2 pins it on a fresh org; the fresh-DB e2e proof pins the §9 flow).
- **The probe's drift is minted deterministically** (the p47 probe — a payment + its void + the JEs on the demo book), not assumed from whatever the baselines left.
- **The mobile-nav verdict needs no code change** (17/17 + the translate probe PASS); **the vitest/playwright configs need no change** (verified in place, current, driving the full suites green).
