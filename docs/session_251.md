The environment survived again with processes running (PG 1442, backend, web). Now pull and verify state:
`session_249.md` is the committed log of my previous session (248/P112) — the pattern continues. HEAD `74a80864` = P112 complete + the session-249 log. This session is the next standing sprint (**250 / P113**), and the stack is already healthy. Kicking off baselines now, then scoping the P113 register:
Mobile-nav 17/17 (the **53rd consecutive verdict: NO TailwindCSS v4 bug**), tsc clean. While the suites run, let me scope the P113 register — the forward items from the P112 plan:
Progress note: baselines are running green so far (mobile-nav **17/17 — the 53rd consecutive verdict: NO TailwindCSS v4 bug**, tsc 0, pytest + vitest in background). The P113 register is scoped: **R2-L-02 — the repo-wide query budget** (the audit's recommendation: "Top-10 endpoint query-count smoke in CI with ratcheting budgets"; the repo has 6 exemplary per-path `CaptureQueriesContext` gate files — the P89 pattern — but no global policy). Let me pick the top-10 endpoints from the e2e/router surface and check the e2e baseline:
Now I have the real top-10 surface (the org-scoped list endpoints the e2e drives). Let me check what per-path budget gates already exist for these, and the audit's exact ask:
**pytest baseline run 1: 1904 passed (106.85s).** The scoping is complete — 6 of the top endpoints have zero query-budget coverage. Writing the P113 plan now:
Now the ratchet suite. First, check the fixture shapes I need (roles, tax codes, fiscal years, breach log) so the substrate seeds correctly:
**pytest baseline: 1904 ×2 (106.85s / 85.76s).** Now writing the ratchet suite (measuring live first, then pinning budgets):
I have all the model shapes. Writing the ratchet suite now — measurement mode first (`BUDGETS = None` → prints the live counts), then I pin them:
The P28 convention is clear — service-layer seeding, no factories. Rewriting the fixture to match:
**The ratchet caught a real N+1 on its first measurement** — the audit's exact scenario: `accounts/` issues a **per-account child-existence SELECT** (`SELECT 1 FROM coa.account WHERE parent_id = X LIMIT 1` for every account row — 18 SELECTs, scaling with N). The suite is working exactly as designed. Let me check the serializer:
**The N+1 is fixed**: accounts/ went from 18 SELECTs (scaling) to **5 fixed** (the same constant the other list endpoints measure — the auth/middleware frame's baseline SELECTs). All ten endpoints now measure fixed counts. Pinning the honest budgets from the live measurement:
**The ratchet suite: 10/10 GREEN** — budgets pinned from the live measurement (documents 4→5, contacts 5→6, returns 5→6, **accounts 18→5 (the N+1 fix)**, tax-codes 5→6, members 7→8, roles 5→6, bank-accounts 5→6, fiscal-years 5→6, breach-log 6→7; each +1 headroom, shrink-only). Now the byte-identity check on the accounts response and the full suite:
**Full suite: 1914 passed** (1904 + 10 P113) — the N+1 fix is byte-identical across all 99 COA tests plus the whole tree. Now run 2 + web gates + the rest of the matrix:
While those run, the corpus manifest + docs surfaces:
**pytest 1914 ×2 (44.57s / 84.42s) · vitest 920/920 · tsc 0.** Now e2e:full + the remaining gates:
All gates green — **e2e:full 81/81 (4.8m) · rls_smoke 13/13 · static gates 57/57 · sweep zero drift · mobile-nav 17/17 re-verified post-change (the 53rd verdict holds)**. Now the screenshots + wrap-up:
Both commits in (`a0f01128` feat + `bc4cda14` docs). Now the push via the SSH wrapper:
The session is complete — everything is done, verified, and pushed.

## Session 250 / P113 — Complete and Pushed

**Git:** `a0f01128` (feat) + `bc4cda14` (docs) pushed via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` main — remote verified @ `bc4cda14` == HEAD, working tree clean, operator key shredded.

### What I did

1. **Refresh & review** — Pulled `74a80864` (P112 complete + the session-249 log, the committed log of my previous session); reviewed the core docs, session logs, P112 plan, and worklog. The workspace survived **with its processes** — the third consecutive session.

2. **Baselines reproduced before any change** — pytest 1904 ×2, vitest 920/920, tsc clean, **mobile-nav 17/17 (the 53rd consecutive verdict: NO TailwindCSS v4 bug)**, e2e:full 81/81, rls_smoke 13/13, all static gates green.

3. **P113 sprint (TDD RED-first, 10 tests → 1914 backend)** — executed **R2-L-02**, the audit's own remedy ("top-10 endpoint query-count smoke in CI with ratcheting budgets"):
   - **The ratchet suite**: the top-10 org-scoped list endpoints (mapped from the e2e suite's own hit counts), each pinned to an absolute SELECT budget on a fixed substrate — SHRINK-ONLY, +1 headroom, provenance per budget
   - **The maiden-measurement find**: on its very first run, the ratchet caught a **live N+1** — `accounts/` issued a per-account child-existence SELECT through the serializer's `has_children` field (18 SELECTs at 15 accounts, scaling with N)
   - **The fix**: the correlated-EXISTS annotation in `AccountService.list_accounts` — **18 → 5 fixed, response byte-identical** (all 99 COA tests + the full tree unchanged)

4. **Mid-session incident recovered live** — the test DB was found wiped again (the recurring documented signature); recovered per the sandbox-skill remedy, dev DB untouched, suites re-ran green.

5. **Full matrix green** — pytest 1914 ×2 · vitest 920 · e2e:full 81/81 (4.8m) · rls_smoke 13/13 · corpus 4/4 (badge 2905→**2915**) · Docker gates 57/57 · env sweep zero drift · mobile-nav 17/17 re-verified post-change · screenshots 1104-1111 pixel-verified.

6. **Docs batch** — P113 plan in docs/; README/AGENTS/CLAUDE heads + row (v0.7.8, CLAUDE 2.110.0); DEPLOYMENT preamble; API guide 3.47.0 + addendum; both posters; sandbox skill §8; `.env.example` P113 entry; worklog + session_250 log.

The report copy: [P113_SESSION_250_SUMMARY.md](/home/z/my-project/download/P113_SESSION_250_SUMMARY.md). The forward register for the next sprint (P114: the live Docker build proof, PINT-SG official artefacts, MFA, hermetic posture) is registered in the plan and session log — send a follow-up message anytime to continue.
