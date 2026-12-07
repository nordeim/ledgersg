Starting **session 263 / P121** — the next standing sprint. Checking workspace survival and pulling the user's `session_263.md` commit.
The workspace survived (tenth consecutive session) and the pull brought `session_263.md`. Reading it, then setting up the sprint.
`session_263.md` is the narrative log of my completed P120 sprint — this is **session 263 / P121**. The top remaining register item: **H-04 (audit 2, P1) — the period-lock DB trigger**. Setting up the sprint and starting baselines.
Mobile-nav: **17/17 — the 68th consecutive verdict: NO TailwindCSS v4 bug**. TSC 0. Now re-validating audit 2's H-04 finding text and the period-lock seams.
H-04 confirmed: the fix is a BEFORE INSERT/UPDATE DB trigger + a RED-first direct-ORM back-post test. Reading the period-lock service and its call sites.
The guard covers 3 service paths; the gap is any direct-ORM writer. Now checking: does the amendment flow post inside the locked period (the override seam question), and the journal.entry column names.
**Baseline: pytest 2009 (59.37s)** — matches P120. The amend flow posts nothing inside the locked period (status change only) — the GUC override seam stays a documented operator escape hatch. Writing the P121 plan.
Plan saved. Now checking the direct-ORM journal shapes for the RED fixture.
All shapes confirmed. Checking the house RAISE pattern in the existing §11e triggers for consistency, then writing the RED suite.
Writing the RED suite now — the direct-ORM back-post tests against the (currently absent) DB trigger.
All 10 failed — but the design pins should pass at RED, so there are fixture errors. Diagnosing.
The entry requires a fiscal year. Reading the p114 fiscal-year fixture shape.
`fiscal_period_id` is also NOT NULL — resolving the matching period in the fixture.
8 RED + 2 design pins green — the expected shape, except the service-guard test. Diagnosing it.
**RED is exactly right now: 7 failed, 3 passed** (the design pins green, the audit's gaps red). One anomaly — the 35/117 count test should pass at RED. Checking whether it's a regex artifact.
My counting was naive — fixing to the house method (schema-scoped tables + views, live `pg_policies`).
**RED is exactly right: 6 failed, 4 passed.** Now implementing the trigger — finding the P119 §11e trigger block to place it after.
Applying the full implementation — the §11f trigger section, header, changelog, both DBs, and the docstring update.
Triggers live on both DBs. Updating the docstring and running the suite to GREEN.
The trigger fires correctly on the line, but the entry header lands first (an orphan). The stronger posture: refuse the entry INSERT itself — `BEFORE INSERT OR UPDATE OF entry_date, org_id`.
The live trigger is correct, but the refusal message shows the *line* trigger fired — not the entry. Running a direct SQL probe to see what the entry trigger does.
Wrong probe shapes. Let me read the full traceback of the single test to see exactly which INSERT raises.
The widened entry trigger now fires correctly. Re-running the single test to see the current state.
The trigger's refusal poisons the test's transaction (PostgreSQL aborts it) — the assertion query can't run. Wrapping the expected refusal in a nested `atomic` block (the standard Django pattern).
**P121 suite GREEN: 10/10.** Now the blast-radius arbiter — the full suite with the live trigger.
Exactly the 7 version pins (the P120 suite's own pin now included) + the §13 gate — zero behavioral fallout from the trigger. Applying the in-steps + the v1.2.22 ladder rung.
**FULL SUITE GREEN: 2019** (2009 + 10). Now the verification matrix — run 2 in the background, the quality gates in the foreground.
Ruff has 2 fixable findings now — checking and fixing them.
Ruff 0 tree-wide, 10/10 still green. Now vitest + e2e ×2 with the §7a log discipline.
Vitest 920/920, e2e 81/81 run 1 (the trigger doesn't bite the e2e flows). Checking run 2, then e2e run 2 + the corpus bump.
**The full matrix is green: pytest 2019 ×2 · vitest 920/920 · e2e 81/81 ×2 · mobile-nav 17/17 (the 69th verdict).** Now the Docker gates + the corpus manifest bump (2019 / badge 3020).
Corpus gate green. Now the README milestone row (v0.8.6) + the screenshots.
Screenshots 1208-1215 pixel-verified (the session-263 set, auto-numbered from the last set). Now the full docs batch.
All gates green. Now the worklog entry + the session_263 final log, then the commit + push.
Now the final commit and push.
**PUSH SUCCEEDED — remote verified: `main @ 85c1b7d == local HEAD`** (clean fast-forward, both key copies shredded).
The Session 263 / P121 sprint is complete and pushed. Final report:

## Session 263 / P121 — the period-lock DB trigger — pushed to `main` @ `85c1b7d8`

**Push:** a clean fast-forward `baea4fea..85c1b7d8` via the SSH wrapper (remote verified `refs/heads/main @ 85c1b7d == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the tenth consecutive session), so no rebuild was needed.

**The remediation — audit 2's H-04 (High, the registered P15 hardening item), schema v1.2.22, TDD RED-first (+10 backend tests, 2009 → 2019):**

- **The finding:** "The GST period lock is application code, not a database trigger — any writer that skips the guard can back-post into a filed period." The guard was verified enforced at exactly three service sites, with the amendment flow posting nothing inside the lock (no override needed for it).
- **The fix (the audit's own wording):** the new **§11f storage backstop** — `core.enforce_gst_period_lock()` (a BEFORE trigger function with the §11e privileged-bypass GUC seam, `ledgersg.period_lock_override='on'`, a session setting the application layer never sets) + two trigger attachments: BEFORE INSERT OR UPDATE on `journal.line` (every posting fact) and BEFORE INSERT OR UPDATE OF `entry_date, org_id` on `journal.entry` (the earliest refusal — no orphan headers — and the re-basing path). A FILED/AMENDED return covering the posting date now refuses the write at the DB level (`check_violation`), so the filed F5's statutory figures keep matching its ledger basis.
- **The RED→GREEN cycle was genuine:** the direct-ORM back-post (the audit's exact threat model — a shell-grade writer) **succeeded at RED**; the design pins (the override seam, unlocked-period freedom, the service-guard 409 contract, the 35/117 counts) were green at RED. The GREEN path also fixed the orphan-header gap (the entry trigger widened to INSERT) and adopted the nested-atomic assertion pattern (a DB-level refusal poisons the transaction). The blast radius was exactly the seven derived-version pins + the §13 ladder gate — **zero behavioral fallout** across the whole suite.

**Your mobile-nav question:** working as expected — **17/17, the 69th consecutive verdict: NO TailwindCSS v4 bug** (the repo's v4 setup is CSS-first and clean; the historical "bug" was correct CSS per the validation report).

**Verification matrix (all green):** pytest **2019 ×2** (51.18s / 79.24s) · vitest **920/920** (zero web-source change) · tsc 0 · eslint 0 errors · ruff **0 tree-wide** · mypy 695≤823 · **e2e:full 81/81 ×2** (both first-run clean — the trigger bites no legitimate flow) · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (manifest 2019 / badge **3020**) · Docker static gates 14/14 · env sweep zero drift · screenshots **1208-1215** pixel-verified · schema gates: **v1.2.22** with 35/117 unchanged (one function + two triggers).

**Docs batch:** the P121 plan, CHANGELOG, the manifest + six surfaces, README row (v0.8.6), AGENTS/CLAUDE heads (CLAUDE 2.118.0), DEPLOYMENT (P121 preamble + §13 v1.2.22 rung), API guide 3.55.0, both posters, the sandbox skill §8, the `.env.example` P121 re-verification entry, the worklog, and the session_263 log.

Report copies: [P121_SESSION_263_SUMMARY.md](/home/z/my-project/download/P121_SESSION_263_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P121.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P121.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `85c1b7d8`).
