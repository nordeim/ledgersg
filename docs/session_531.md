A new session begins. Surveying the recycled workspace and pulling upstream:
Upstream moved (`e76be0da` → `d631aba2`). Restarting web + redis, then pulling:
The upstream commit is the owner's push of my own session-528 log — docs-only, no new audits, no code changes. Checking Docker availability and the P261 tree state, then surveying for this session's honest register:
The tree is at the P261 state (manifest P261/4487/5916, clean, services up). Docker still unavailable → the mirror refresh stays standing. No new audits in the pull, so this session's honest register comes from what the last session actually left behind: **the reminder-outbox full-suite flake** (the one backend failure that passed 12/12 in isolation and in the re-run — it cost a 12-minute re-run and undermines the certification bar's determinism) and the **stale-web-server attach lesson** (the e2e casualty class). Verifying corpus alignment first, then investigating the flake's mechanism:
The root cause is now plain. Reading the last pieces before writing the plan — the recipients filter (the audit's M-04, to scope the wave honestly) and the beat-side caller:
The root cause is now fully established. Reading the P186 module's header conventions and checking for any other sweep callers before writing the plan:
**Root cause established.** The flake's mechanism, verified against source:

- `send_filing_due_reminders()` iterates orgs in the order `core.list_organisation_ids(FALSE)` returns them — a `SETOF uuid` SQL function with **no ORDER BY** (heap-scan order, non-deterministic in a `--reuse-db` full-suite DB with hundreds of org rows).
- On delivery failure the per-claim `except Exception` block **re-raises** (`raise` at line 352) — killing the whole sweep mid-loop.
- When the scan order happens to put org **B before org A**, org B's simulated SMTP failure aborts the sweep **before org A is ever swept** → org A's `sent_at` evidence never lands → the test's "org A's evidence survives org B's failure" assertion fails. The test passed when A happened to come first.

This is a genuine contract violation, not just a flake: the P186 plan's own decision (3) says *"the sweep keeps iterating orgs; an org-B send failure raises past the per-org loop, the run reports {...} and exits non-zero"* — the intent was per-org isolation with completion of the sweep, but the shipped `raise` aborts the whole loop, and the audit's own words ("A later-org failure and retry repeats earlier successful sends") presume A-before-B ordering that the unordered lister never guarantees. The module's docstring even promises "org A never re-sends when org B's retry re-enters" — but org A is never even *sent* when B comes first.

Writing the remediation plan:
Plan saved. Now the Wave A RED rows — appending the determinism + no-raise rows to the P186 module:
Now writing the Wave A RED rows — updating the partial-failure row to the real contract and adding the determinism + no-raise rows:
**RED confirmed: 3 failed, 11 passed** — exactly the honest shape (the 3 rows that pin the new contract fail at the bug; the 11 existing rows untouched). Now the fix — the `_list_org_ids` seam + the raise dropped:
**GREEN: 14/14** — the 11 existing rows plus the 3 new contract rows all pass. Updating the task-seam docstring (Wave A cleanup), then the sweep-family regression + lint gates:
Launching the full certification in the background (all suites in parallel):
All three certification suites launched. While they run — Wave B (the sandbox-skill lesson) and the corpus re-pin to P262 (backend 4487+3=4490, badge 5916+3=5919):
The e2e run hit **the same stale-web-server attach class** (port 3000 in use, "Another next dev server is already running" → the runner's own web server never started, zero checks ran, exit 1). This is the Wave B lesson happening live in my own session — my session-start `npm run dev` attached to a recycled PID. Fixing the environment properly (kill the stale server, clean restart) and re-running e2e:
While the e2e re-run goes — the Wave B lesson pinned into the sandbox skill (now doubly earned: this session hit the exact same class at session start):
Now the screenshots while the certification suites finish:
**Mobile-nav discipline verified live again at 375px** (`translate-x-0`, computed `translate: 0px`, visible — the twenty-seventh consecutive verification). Capturing the desktop shots:
All 5 screenshots PIL-verified. Writing the logs while the certification finishes:
e2e **86/86** and the web suites green (vitest 1343, tsc/eslint 0, ratchets OK), but the backend run shows **2 failed, 4487 passed** and the tests-mypy ratchet head looks like a failure. Reading both:
Both mypy fix-passes landed (the +4 annotation findings gone, the module back to 0) and the z-summary pointer pin is green (4/4). Both full-suite failures were my own edit fallout, now fixed. Re-running the backend certification:
**The count is honestly 4489, not 4490.** The module went 12 → 14 rows (+2 NEW rows: r1 and r3; the r2 row was an in-place *update* of an existing test, not an addition) — my manifest pin of 4490/5919 over-counts by one. The certification's 4489 passed is the truth. Re-pinning everything to the honest counts (4489/5918):
Those two are the intentional "4489 not 4490" honesty notes — correct as written. Now re-verifying the count-sensitive pins (the p110 arithmetic, the docs pins that read the manifest) before the final commit:
All 32 count-sensitive pin rows green with the corrected 4489/5918. The corpus is coherent. Committing and pushing:
**P262 is complete and pushed.** Remote `main` verified at `3a49d49c` (== local HEAD), operator key shredded, working tree clean.

## Session summary — P262 (session 530), the per-org isolation made real

**What this session was:** the upstream pull was the owner's push of my own session-528 log — docs-only, no new audits. The wave came from the **session-528 certification's own disclosed flake**, root-caused at source instead of re-run until green ([REMEDIATION_PLAN_2026-12-19_P262.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P262.md)).

**The bug (a real contract violation, not timing luck):** the filing-reminder sweep iterated orgs in `core.list_organisation_ids(FALSE)`'s order — a `SETOF uuid` SQL function with **no ORDER BY** (heap-scan order, non-deterministic in a `--reuse-db` full-suite DB with hundreds of org rows) — and on a delivery failure the per-claim `except` block **re-raised**, killing the whole sweep mid-loop. When the scan order put org B before org A, org B's simulated SMTP failure aborted the sweep before org A was ever swept: org A's `sent_at` evidence never landed, and the P186 module's "the per-org isolation the audit asked for" was only ever order-luck. The P186 plan's decision (3) intended the sweep to keep iterating with the failure counted; the shipped `raise` delivered abort-without-completion.

**The fix (TDD, RED 3/11 → GREEN 14/14):** the raise dropped — the failure is counted + logged (the exception stack rides the beat log), the failed claim stays unstamped (the 15-minute lease recovers it on the next run), the sweep continues; the `_list_org_ids` seam lets the order-independence rows force the adversarial B-before-A order. The 2 new rows + the 1 updated-in-place row (its `pytest.raises` harness had been asserting the bug's own shape).

**The certification (all green after the fix passes):** backend **4489/4489** (run 1's two failures were my own edit fallout — the +4 mypy annotations and the z-summary pointer — both fixed; the manifest was then corrected to the honest 4489/5918 when the collection count exposed my +3 assumption as +2-new+1-updated, and all 32 count-sensitive pin rows re-verified green) · vitest **1343/1343** · e2e **86/86** (the first run hit the stale-web-server attach class *again* — port 3000 held by a recycled PID, zero checks executed; the killed-stale-PID restart ran green, and the lesson is pinned in the sandbox skill's P262 rebuild lessons) · tsc/eslint **0** · mypy **3432/3432 + 0/0** · ruff + lint-scripts clean · badge **5918** · schema holds v1.2.87 · census holds 48/157 · mobile-nav discipline live-verified at 375px again (`translate-x-0`, computed `translate: 0px`) · 5 screenshots PIL-verified at the true 375×812 viewport · `.env.example` sweep zero-drift.

**Committed & pushed:** `3a49d49c` on `main` — 30 files: the fixed sweep + the seam, the 3-row test additions/updates, the plan/report/session logs, 5 screenshots, and the full corpus re-pin (manifest P262/4489/5918, CHANGELOG 3.99.95, version cells 3.99.95/2.169.0, poster, API guide P262 Addendum, sandbox skill P262 lessons, docker family 2.23.0, p110 arithmetic).

**The standing register:** the NEXT z-mirror refresh remains REGISTERED (Docker still unavailable in the authoring sandbox); the dev/demo-posture family stays IGNORED per your standing instruction (the z_sandbox dev environment is unchanged).
