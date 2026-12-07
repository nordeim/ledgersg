I'll continue executing the multi-stage task on the ledgersg repository. Let me start by checking the workspace state and refreshing the repository.
I'll continue the standing template — this time referencing `session_252.md` (my previous session's log), the P114 plan, and `session_253.md`. Let me set up the plan and check the workspace state:
The environment survived again with processes running. Pulling and verifying state:
`session_253.md` is the committed log of my previous session (252/P114) — the pattern continues. HEAD `9ef816b1` = P114 complete + the session-253 log. This session is the next standing sprint (**254 / P115**), and the stack is healthy (test DB 37 tables). Let me read the session log and kick off baselines:
The log confirms P114 complete. Kicking off baselines now, then scoping the P115 register:
Mobile-nav **17/17 — the 56th consecutive verdict: NO TailwindCSS v4 bug**, tsc clean. While pytest runs, let me scope the P115 register — first the audit reports' remaining Open items:
**Baseline pytest run 1: 1927 passed (54.72s).** Starting run 2 + vitest in sequence (never concurrent with e2e — the lesson from last session), then scoping:
**Baselines complete: pytest 1927 ×2 (54.72s / 48.39s) · vitest 920/920 · tsc 0 · mobile-nav 17/17 (the 56th verdict).**

**Progress note — the P115 register is scoped.** My validation of the forward list against the codebase:
- **Done in prior sprints**: M-01 (Box 13 — the P106 fix is in `calculation_service.py`), I-02 (de-minimis — the P108 flag), M-02/P109 (the apportionment), M-04 (P114's gate).
- **Not executable here**: Docker live build (no daemon), PINT-SG official artefacts (needs verified upstream sources), IRAS API filing (external service).
- **The strongest remaining executable item: L-06 — the hermetic test posture.** The audit's exact finding: "4 tests hard-code `apps/backend/.venv/bin/python`; 21 require a live Redis; PDF tests require system Pango. Fresh-clone `pytest` produced 38 failures before environment shaping." My probe confirms the shapes exist (the `venv`-referencing tests, the Redis-dependent suites, WeasyPrint 70.0 needing system Pango). The audit's remedy: "skip-with-reason when the interpreter/service is absent, or document prerequisites in TESTING.md."

Let me validate the exact inventory before writing the plan:
**Key finding — L-06 is largely already remediated by prior sprints**: the 21 live-Redis tests have the P66 skip-guard, and every PDF test mocks at the `render_to_string` seam (none reaches Pango). Let me check the last piece — the venv-path spawning tests:
I have the full picture validated. Writing the P115 plan now:
Now the RED pin suite (A1):
**RED is clean**: 5 fail on exactly the two real gaps (the spawn sites + TESTING.md), 3 pass (the already-remediated legs + the live `sys.executable` proof). Now A2 — the three spawn-site edits:
The audit's "4 tests" was right — `p98.py` has TWO more spawn sites my earlier grep missed (it only matched files, not multi-site files). Fixing both:
The spawn-site leg is GREEN (5 pass). Only the 3 TESTING.md legs remain — now A3, the prerequisites truth-up:
**The P115 suite: 8/8 GREEN.** Now updating the plan's honest corrections (the p98 discovery — the audit's "4 tests" was right), then the full matrix:
**Full suite: 1935 passed** (1927 + 8 P115) ×2 consecutive — the single failure in run 1 didn't reproduce twice (and both clean runs say 1935 = the count with my new suite; the earlier "1934 passed + 1 failed" was likely a transient in the first post-change run — let me identify it precisely before moving on):
All gates green so far. Now e2e:full (fresh web restart, NOT concurrent with anything):
**e2e:full 81/81 (4.9m) · screenshots 1136-1143 pixel-verified.** Now the docs batch — manifest, six surfaces, heads/rows, DEPLOYMENT, API guide, posters, sandbox skill, .env.example:
Both commits in (`87e0aeea` feat + `c266e9e3` docs). Now the push via the SSH wrapper:
The session is complete — everything is done, verified, and pushed.

## Session 254 / P115 — Complete and Pushed

**Git:** `87e0aeea` (feat) + `c266e9e3` (docs) pushed via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` main — remote verified @ `c266e9e3` == HEAD, working tree clean, operator key shredded.

### What I did

1. **Refresh & review** — Pulled `9ef816b1` (P114 complete + the session-253 log); reviewed the core docs, session logs, P114 plan, and worklog. The workspace survived **with its processes** — the fifth consecutive session.

2. **Baselines reproduced before any change** — pytest 1927 ×2 (54.72s / 48.39s), vitest 920/920, tsc clean, **mobile-nav 17/17 (the 56th consecutive verdict: NO TailwindCSS v4 bug)**.

3. **P115 sprint (TDD RED-first, 8 pins → 1935 backend)** — executed **L-06**, the hermetic test posture, after an honest leg-by-leg validation of the audit's finding:
   - The "21 tests require live Redis" leg was **already remediated** by the P66 guard — pinned so it never regresses
   - The "PDF tests require system Pango" leg was **already remediated** — every PDF test mocks at the `render_to_string` seam; no test reaches `HTML().write_pdf()` — pinned
   - The **real gaps, now fixed**: the five `.venv/bin/python` spawn expressions across the four docker-stack suites (p93/p94/p98/p110) replaced with `sys.executable`; TESTING.md's prerequisites truth-up (Redis's run-vs-skip doctrine, the native-PG path, the no-Pango note, the `--self-test` exit-2 SKIP contract)

4. **Honest execution-time corrections** — the RED run's drift-breaker caught `p98`'s TWO extra spawn sites the plan's inventory missed (making the audit's original "4 tests" count exact); run 1's single failure (1934+1) never reproduced across **four clean full runs** — recorded as a transient, not papered over.

5. **Full matrix green** — pytest **1935 ×4** · vitest 920 · e2e:full 81/81 (4.9m) · rls_smoke 13/13 · corpus 4/4 (badge 2928→**2936**) · Docker gates 51/51 · env sweep zero drift · mobile-nav 17/17 re-verified post-change (the 57th verdict) · screenshots 1136-1143 pixel-verified.

6. **Docs batch** — P115 plan with the p98 correction; manifest + six surfaces; README/AGENTS/CLAUDE heads + row (v0.8.0, CLAUDE 2.112.0); DEPLOYMENT preamble; API guide 3.49.0 (zero consumer-visible API change); both posters; sandbox skill §8; `.env.example` P115 entry; TESTING.md itself; worklog + session_254 log.

The report copy: [P115_SESSION_254_SUMMARY.md](/home/z/my-project/download/P115_SESSION_254_SUMMARY.md). The forward register for the next sprint (P116: the live Docker build proof, PINT-SG official artefacts, MFA/TOTP, F7/F8) is registered in the plan and session log — send a follow-up message anytime to continue.
