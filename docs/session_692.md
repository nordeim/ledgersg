Starting the next wave: refreshing the workspace and centering on `session_689.md`/`session_690.md`.
`session_690.md` is the owner's log of the P342 session — no new reports (the register holds at 99), no code changes, no new action items. This wave (P343) proceeds on the standing template. Checking the environment.
The stack is fully up. This wave's focus: close the P342-registered `actor=None` step-up shim (the top registered code-quality item), a fresh audit of the P341/P342 estate at source, and the standing validation pack. Starting with the shim — checking whether `actor=None` skips more than the step-up gate.
`actor=None` skips both the step-up gate and the P96 hierarchy guard. Checking how the always-gated sibling `change_member_role` handles its actor, and revoke's hierarchy guard.
All three membership functions share the `actor=None` default, and in each, `None` silently skips both the step-up gate and the P96 hierarchy guard. The hardening: make `actor` keyword-only and **required** — omission becomes a loud `TypeError` instead of a silent guard skip, while an explicit `actor=None` stays available as the modeled system-action shape. Enumerating every caller to size the change.
~40 test call sites across 8 files; the view always passes `actor=`. Checking which test sites already pass an actor versus which would need the explicit `actor=None`.
p87's 13 sites pass no actor (fixture shape); the guard-testing files already pass actors. Writing the RED signature-pin test first.
RED as designed. Applying the signature hardening to all three functions.
Now updating every test call site that omits the actor. Listing them precisely first.
18 sites. Before blanket-editing, reading each site's context to add the right value (`actor=None` for fixtures vs a real actor where the test's semantics want one).
p139's sites test the *target's* MFA gate — `actor=None` is right. Checking the p340, p154 and p126 sites.
p340's site is fixture setup inside a revoke-gate test — `actor=None` preserves it. My scan only caught multi-line calls; rescanning for single-line calls too.
23 sites. Applying `actor=None` to each — single-line inline, multi-line as a new argument line.
My edit script dropped the leading indent on single-line sites. Fixing all five by hand.
Three remaining spots: p87's lost indent, and missing commas before the inserted lines in p154/p139.
The five failures are all in my new file — the seeded role name guess is wrong. Checking what roles the org seed actually creates.
Only "Owner" is seeded — my helper must create its own Member role. Fixing the test file.
All 5 rows green. Running the full touched-file sweep and the static gates.
Fixing the long line, the `uuid` import placement, and marking the deliberate-TypeError rows for mypy.
Wave A is closed (22 rows green, ruff clean, mypy holds). Now Wave B — the fresh audit of the P341/P342 estate. First, the compactor's return-deletion path: checking GSTReturn for self-FKs (F7 supersession) that could RESTRICT a batch delete.
The self-FK is `SET_NULL` — safe for batch deletes. But `RetainedAsset` (F8 rows) — checking its FK's on_delete.
`RetainedAsset.return_obj` is a third **PROTECT** FK the P342 deletion block missed — the same ProtectedError class the GC taught us. Being exhaustive this time: listing every FK pointing at GSTReturn.
Full census: three PROTECT dependents exist — the P342 block handles two, **`RetainedAsset` is missed** (ReminderDelivery CASCADEs, the self-FK SET_NULLs). Writing the RED row: a stray return carrying all three dependent types, then `compact()`.
Writing the deletion-phase proof: a stray return carrying all three PROTECT dependents through `compact()`.
The census row is RED as designed; the coverage fixture needs more required fields. Fixing the fixture, then the compactor.
A second, deeper find: `gst.settlement_allocation` is append-only by a DB trigger (P239) — the P342 clearing line itself would fail on a real book. Checking the trigger's shape to mirror the compactor's surgical journal-disable doctrine.
The trigger is the immutable-evidence guarantee — the compactor's own doctrine for this class is the surgical in-transaction disable it already uses for journals. Getting the trigger's exact name.
Now fixing the compactor's deletion phase: clear `RetainedAsset`, and surgically disable the append-only trigger around the settlement delete, mirroring the journal doctrine.
Third layer: `gst.return` itself refuses FILED-row deletes (`prevent_filed_return_mutation`) — and real e2e residue IS filed. Same doctrine applies. Getting the trigger name.
Wave B closed with a real find — the P342 return-deletion phase had never met FILED residue with dependents. All 34 scripts rows green. Now Wave C: launching the full backend suite and the e2e run in parallel (the loop's e2e leg will mint the FILED returns + settlement rows that exercise the new path live).
While both run: the quick checks and static gates (no DB overlap).
All static gates green. Drafting the P343 plan while the suites run.
e2e: 90 passed / 4 skipped / 0 failed. Now the reset loop — the book now carries the FILED returns and settlement rows that exercise the hardened path live.
RESET OK — the loop closes, and the run's filed return + payment evidence (the settlement row) cleared through the hardened path live. Now the harnesses and screenshots.
Screenshots and mobile-nav evidence captured (healthy drawer, zero page errors). Waiting for the full backend suite.
6070 passed; the 3 failures should be the expected corpus pins (the poster still names P342). Confirming, then running the re-pin.
All three are the expected poster pins. Writing the P343 re-pin.
The summand needs fixing (a pinned current surface); the rest are historical lines that stay verbatim.
Corpus family green. Writing the session log, worklog entry and docker-family notes.
Final verification pass: the previously-red corpus rows plus every touched family.
The tree is exactly the intended set. Staging, secret-scanning, committing and pushing.
# P343 is committed and pushed — `1065ed90` on `main` (remote verified)

**Verified** (observed on this stack, this session)

- **The P342-registered `actor=None` shim is closed, test-first.** `actor` is now keyword-only and *required* on `invite_member` / `revoke_membership` / `change_member_role` — omitting it is a `TypeError` instead of a silent skip of both the step-up gate and the P96 role-hierarchy guard. An explicit `actor=None` remains the documented system-action shape. 5 new rows; 23 test call sites made explicit; the production view is unchanged (it always passed the actor).
- **The fresh audit found the P342 return-deletion code unexercised against its real inputs — two defects and a miss, all closed:**
  1. `RetainedAsset.return_obj` is a *third* PROTECT foreign key the P342 census missed (F8 retained-asset rows) — now cleared first.
  2. `gst.settlement_allocation` is append-only by a DB trigger (P239) — the P342 clearing line itself would have raised on any book carrying settlement evidence. It now rides the compactor's surgical in-transaction trigger-disable doctrine.
  3. A FILED stray return is guarded by the statutory-immutability trigger — same doctrine applied.
  - A census pin now fails if a fourth PROTECT FK ever appears without a clearing line, so a future schema rung that adds one fails at test time, not as a mid-reset crash.
- **The proof, live:** the full e2e run (90 passed / 4 skipped / 0 failed of 94) minted a FILED return with payment evidence on the canonical book; the reset then cleared it through the hardened path — `RESET OK`, back to canonical.
- **Backend suite:** 6073 collected, 6070 passed at run time — the 3 reds were the expected poster corpus pins (this commit's re-pin turns them green; the corpus family re-ran 246 green after it).
- **Harnesses:** zero-filing 20/20; live-API 42/44 (the two InvoiceNow coverage rows, still your registered cohort ruling).
- **Mobile navigation: works, no Tailwind CSS v4 bug** — `translate: 0px; visibility: visible`, scroll lock, Escape closes; 11 screenshots under `docs/screenshots/p343_*`, zero page errors.
- Gates: ruff ×2, mypy 0/0 and 3425/3425, atomic lint, env sweep, tsc/eslint, Docker statics + health-checker self-test — all green.

**Unchanged / registered**

- No new independent audit report landed (the register holds at 99; `session_690.md` was your log of the P342 session — read, no action items).
- Still open: the InvoiceNow cohort evaluator, the v1.2.110 rung family and the owner rulings, the z-mirror demo-account lock (no new feedback), a live Docker boot (no daemon here), and — by instruction — the z-mirror rebuild and Django 6.1.

The commit carries the plan, `docs/session_691.md`, the changelog, the corpus re-pin (6073 / 1554 / 94 / badge 7721, schema v1.2.109 unchanged), and the doc updates (DEPLOYMENT, API guide, poster, dev-sandbox skill, docker family, worklog).

Files:
- [REMEDIATION_PLAN_2027-01-01_P343.md](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/REMEDIATION_PLAN_2027-01-01_P343.md)
- [p343_dashboard_mobile_390x844_nav_open.png](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/p343_dashboard_mobile_390x844_nav_open.png)

The backend dev server's old background wrapper exited (exit 144 — the same reaping pattern as the earlier notices). Checking the actual state.
The backend dev server is genuinely down this time (api:000); the web server is fine. Restarting it.
The local stack is fully back up. Nothing else needs action:

- **Backend API (:8000):** restarted after its old background wrapper was reaped — now answering `200` with the healthy body (database connected).
- **Web dev server (:3000):** unaffected, still answering `200`.
- **Repository:** `main` clean and in sync with `origin/main` at `1065ed90` (P343). All P343 results were collected before the backend exited, so nothing in the report is affected.

Both servers are development-only and end with this sandbox. The P343 deliverables — the plan, session log, changelog, corpus re-pin (6073 / 1554 / 94 / badge 7721) and doc updates — are committed and pushed.
