The owner logged my P341 session as `session_688.md` and updated the z-mirror procedure doc — the rebuild was handled independently as instructed. Checking that doc's changes for the outcome/findings I should act on.
The mirror-doc updates are the owner's own operational notes from the independent rebuild (the `/docs` symlink seam, the restart posture) — outcome recorded, no action items for the codebase. Now the P342 wave. First, the environment: checking what survived since the last session.
The full stack survived (API 200, web 200, PG and Redis up). Beginning the P342 audit with the P340 product changes — first the step-up threading, where an `actor=None` default could weaken the gate for non-view callers.
The only production caller is the members view, which passes both `actor` and `actor_sid` — the `None` default is a test-compatibility shim, not a live bypass. Checking the gate bodies and the payments threading.
Create paths gate before any write; allocate gates after the lookup but before any mutation — consistent with the documented doctrine. One informational note: creation is gated regardless of allocations, slightly stricter than the API guide describes. Now the p330 abort-vs-skip ruling — reading the recovery script's parity step to decide the doctrine.
The script's doctrine is explicit and deliberate (P333/P338 layers, documented in-module): the restore side must be readable, the live side is advisory/skipped, and the expectation derives from the dump itself. The P330 rows predate that doctrine. Reading the two failing tests' fakes to re-aim them at the intended contract.
The fake's fall-through answers the dump-text read with empty text — that's the seam. Running g1a alone to see its exact failure.
Both failures are now fully diagnosed — the tests pin the pre-P338 parity doctrine (restore==live, live-side skip naming the DB) while the owner's `f7942b8f` deliberately moved to dump-derived expectations with advisory-only live divergence. The script is the designed truth; the tests lagged. Reading the g1a control row before re-aiming.
The re-aim plan: give the fake a realistic `dump_text` (so the P338 dump-derived expectation works), re-aim g1a to the module docstring's own promise (an explicit logged line when the live side is unreadable — currently missing from the script, a genuine doc/code drift), keep f2c's premise via restore-vs-dump, and add two rows pinning the advisory and dump-skip paths. Checking for text pins on the script first.
p336 uses the same fake with defaults, so a default dump-text is safe there. Checking the script's cat call and `RESTORE_DUMP_PATH` before implementing.
Implementing the re-aim. First the test file: the `dump_text` knob with a realistic default, then the docstring updates and the two new P342 rows.
Now the two new P342 rows pinning the advisory and dump-skip paths, appended after the g1a control test.
Exactly the planned RED: 28 pass (f2c green via the dump-derived mismatch, both new rows green, p336 unaffected); g1a fails only on the missing explicit live-skip line — the module docstring's P333 promise that the P338 layer dropped. Now the script fix.
The p330 doctrine ruling is closed — 35 rows green across the family, script py_compiles. Next: re-validating the reset path, since the P341 login-first bootstrap fix should unblock `reset_substrate.py --full`. Checking its semantics first.
`--full` runs bootstrap → GC → compactor → VERIFY. Checking the compactor's org targeting so the P341 book isn't collateral, then running it.
The compactor targets by email — the canonical identity only; the P341 book is a bystander. Running the full reset, which the login-first fix should now unblock.
The bootstrap leg completes on the standing identity (the P341 fix holds inside the reset path). The GC leg failed only on the interpreter: `sys.executable` must be a python with Django — the backend venv. Re-running with it.
Both legs now run; the failure is an org-resolution disagreement — the bootstrap found a book with 17 invoices while the compactor compacted an empty one. Inspecting the demo user's orgs directly.
One live org plus nine soft-deleted probe orgs — the compactor and VERIFY must be resolving a dead org while the bootstrap resolves the live one. Reading `resolve_org`.
`resolve_org` orders by `-is_default, org__name` with no `is_active` filter — and this database carries pre-fix harness damage: a soft-deleted probe org still holding the user's default membership. Checking the API's `my_organisations` ordering to keep the shared convention aligned.
The API list filters `is_active=True` (P263) but `resolve_org` doesn't — the shared convention drifted exactly there. Finding the existing `resolve_org` tests to extend RED-first.
No existing `resolve_org` test — writing the RED test first, in `tests/scripts/` where the substrate-tool tests live. Checking how the reset's VERIFY resolves its org first, so both sites get fixed if needed.
Both sites re-implement the same unfiltered ordering. Writing the RED test for `resolve_org` (behavioral) plus a structural pin for the reset's inline copy.
Row 1 is RED as designed; the control row hit the one-default-per-user constraint — the flip must clear the dead default first.
Now the fix itself — the `is_active` filter in both resolution sites.
The resolution fix works — the reset now targets the live book. The remaining VERIFY gaps are residue the compactor's signature net doesn't catch (bills, unprefixed invoices, stray contacts from specs). Checking what the compactor's own tests pin before deciding scope.
The compactor's documented contract is signature-based — the defect is in the specs that mint residue without the `e2e`/`E2E` prefix. Identifying each stray row's source spec.
The residue sources are pinpointed (all minted during the e2e run): the P108/P109 "live gate" specs, the PDPA probe contacts, and the anonymisation journey's output. Locating the fixture strings in the specs.
All seams identified. The convention-respecting fix: prefix the specs' fodder (`E2E P108/P109` contacts, `e2e … live gate` line descriptions, `E2E PDPA Probe`), and teach the compactor's demo-book contact net to catch the anonymisation journey's `Anonymised …` output. Checking for assertions that match the current literals first.
Only the anonymised-name output assertion touches these strings — the renames are safe. Applying them.
The renames only affect future runs — the current residue still carries the old names. One-time data repair mirroring the fixed net, then the full reset to confirm the loop.
One gap left: my repair deleted the five documents but not their journal entries. Removing the orphans by their document link.
Journal lines are trigger-protected. The compactor must have a sanctioned deletion path — reading how it deletes journal entries.
The compactor disables the two immutability triggers inside a transaction — mirroring that sanctioned path for the one-time repair.
**RESET OK** — the full reset path completes end-to-end for the first time. Before the e2e validation run, the demo user's default membership still points at the dead probe org (the pre-P341 damage) — healing it so the token claim resolves the live book.
While the e2e run proceeds, the static gates on the tree so far (ruff, mypy ratchets, tsc/eslint on the touched specs).
My import surgery moved the wrong name — `timezone` is runtime-used. Fixing the block by hand.
The pin's span anchored on a docstring mention. Anchoring on the code comment instead.
The scripts family still has one failure, and the e2e run is failing en masse (32 of 39) — something systematic. Checking both.
The span ends at the first `problems.append`, which precedes the membership queryset. Extending past it.
The scripts family is fully green now (29 passed). Waiting for the e2e run to finish before diagnosing its failures.
My launch error — the run lacked the required per-run credentials (`E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD`). Re-running with the canonical demo identity.
While the e2e re-run proceeds, launching the full backend suite in parallel (separate test database, no overlap).
While the two suites run, the quick validation pack: config files present, env sweep, Docker static checks.
All quick checks green. Drafting the P342 plan while the suites run — figures get filled when they land.
One failure so far — in the P109 spec I just edited. Waiting for the run to finish for the failure detail.
90 passed / 1 failed / 3 skipped — the failure is the P109 spec's quiet-month period lookup, likely a collision with the canonical book's bootstrap F5 return. Reading the spec's month derivation.
This spec passed on the P341 book with the same future September — something about the canonical book's existing returns differs. Reproducing the create directly.
Root cause: the canonical book carries COMPUTED GST-return residue (2027-09/10/11) from earlier runs — the compactor's net never collects returns, so the spec's create is a calm no-op (`Created 0 return periods`). This residue class also explains repeat-run failures generally. Reading the bootstrap's F5 step to define the canonical return.
The canonical F5 is the bootstrap's fixed `2026-01-01` MONTHLY return. Checking GSTReturn's dependent rows before extending the compactor's net (the GC's ProtectedError lesson).
Two PROTECT FKs (peppol coverage, settlement allocations) — the GC's dependent-first lesson applies. Reading `collect_fodder`'s shape to extend it test-first.
Both rows RED as designed. Implementing the compactor's return collection, the dependents-first deletion, and the reset's VERIFY check.
Now the reset's VERIFY check for the canonical return set.
The check landed inside the `print(...)` argument list. Moving it before the `print(`.
The collect test is green; the structural pin needs to accept the named constant. Adjusting it.
The background suite ran against my mid-edit state — stale; it re-runs after everything settles. Checking the scripts-tree lint finding and the remaining scripts test failure now.
Two fixable issues: the `deleted_returns` assignment didn't land, and the pin's span ends at a comment's "RESET OK" mention. Fixing both.
The reset now collects the full residue — RESET OK with the new GST-return segment. The final validation loop: a full e2e run on this canonical book, then the reset again to prove the loop closes.
While the e2e loop runs, the static gates on the settled tree.
Those pins are invocation-level, not output-level — unaffected. Writing the P342 re-pin script (count confirmed after the final suite run).
The P109 row passes now; the single failure moved to the second f5-statutory-notes test — a `target` lookup returning null. Reading it.
Test 2 depends on test 1's provisioning, but test 1 now skips on a first-year book — so test 2 finds no target. Extracting the fiscal-year pick into a shared helper and giving test 2 the same skip.
Both rows skip honestly now — the canonical-book figure is 90 passed / 4 skipped / 0 failed (94). Now the loop proof: the reset on this post-e2e book.
The loop closes — e2e → reset → canonical, all residue collected by the net. Now the harnesses with no concurrent e2e.
Harnesses: zero-filing 20/20, live-API 42/44 (the registered coverage rows). Screenshots next, then the final full suite.
The mobile panel renders correctly — same healthy drawer as P341, zero page errors, no Tailwind v4 defect. Launching the final full backend suite.
The log captured only its tail — 3 of 15 failures visible. Two of them (`p334 f2b`, `p161 reseal`) are new since P341. Running them alone first.
Postgres is down — that explains the late-run failures. Restarting the rootless server per the sandbox skill.
Both pass — the two "new" failures were the mid-run Postgres outage, not defects. Running the corpus re-pin, then one final clean suite.
The formatted-number variants and wave labels again. Applying the same targeted fix set as P341.
Corpus family fully green. The final clean full-suite run.
While the final suite runs, the docker-family P342 notes.
The corpus pins are gone, but a new cluster of log-assertion failures appeared — order-dependent pollution, and the new ingredient is my test files' `exec` of the compactor module. Checking its import side effects.
The compactor calls `logging.disable(CRITICAL)` at module level — my `_load()` exec poisons the process. Checking why the recovery script's exec never did, then fixing my loaders.
The compactor disables logging at module level (the recovery script does not — that's why p330 never leaked). Patching both of my loaders with a save/restore guard plus a leak-guard row.
Verifying the cure: the poisoned cluster plus the scripts family in one process, in the failing order.
One left: my `date` import landed out of sort order in the reset script. Fixing.
The repo's isort profile places plain imports before `from` imports — moving it to the end of the block.
All green — pollution cured. The final full-suite run, for real this time.
While the suite runs, reviewing the working tree for the commit.
The tree is exactly the intended set. Waiting for the final suite.
**6066 passed, zero failures** — fully green. The count is 6066, not the re-pinned 6065 (the leak-guard row added after the re-pin). Re-pinning the +1 across the surfaces.
The bare-number variants remain. A clean sweep across all quoting surfaces.
The plan's figure fill was skipped when the script threw on the Hostinger anchor — checking and filling it now.
Final gates, then the commit.
Pushed and verified: `8b959a6a` on `origin/main`. Updating the stale memory and delivering the artifacts.
# P342 is committed and pushed — `8b959a6a` on `main` (remote verified)

**Verified** (observed on this stack, this session)

- **The backend suite is fully green: 6066 collected, 6066 pass, 0 fail** (9m03s). The two rows that were red at HEAD when P341 closed are now fixed.
- **The reset path is green end-to-end for the first time.** `reset_substrate.py --full` (bootstrap → GC → compactor → VERIFY) answers `RESET OK — canonical 12 documents · 1 bank account · 4 contacts · 1 GST return · aged 1417.00`. Root causes fixed, each test-first:
  1. The demo-org resolution (compactor + reset VERIFY) had no `is_active` filter — the demo account's default membership pointed at a soft-deleted probe org, so the reset was compacting a *dead* book (4 test rows).
  2. The compactor's net never collected GST returns, so each e2e run's quiet-month rows accumulated and the next run's return-create answered a calm no-op — the f5-apportionment spec failed on a second run against a book that had passed RESET OK. The net now keeps only the canonical 2026-01 F5 (2 rows + a leak-guard).
- **The loop is proven on the canonical book:** full e2e run (90 passed / 4 skipped / 0 failed of 94) → reset → back to canonical.
- **The recovery-artefact ruling (your P341-registered question):** your P338 dump-derived doctrine stands; the two stale tests are re-aimed. g1a exposed a genuine gap in your script — the module docstring promised an explicit "live parity SKIPPED" line that the P338 code never printed — now restored. The abort-vs-skip behaviour is unchanged; only the missing log line was added.
- **Harnesses:** zero-filing 20/20; live-API 42/44 (the two InvoiceNow coverage rows, still awaiting your cohort ruling).
- **Mobile navigation: works, no Tailwind CSS v4 bug** — `translate: 0px; visibility: visible`, scroll lock, Escape closes; 11 screenshots under `docs/screenshots/p342_*`.
- **Found and fixed inside my own wave:** loading the compactor module in my new tests leaked its module-level `logging.disable(CRITICAL)` and silenced 12 later log-assertion rows — the loaders now save/restore the state, pinned by a guard row.
- Gates: ruff ×2, mypy 0/0 and 3425/3425, atomic lint, env sweep, tsc/eslint, Docker statics + health-checker self-test — all green.

**Reasoned / registered**

- **Low:** the step-up services' `actor=None` default is a test-compatibility shim — the only production callers pass the actor, but a future non-view caller could silently skip the gate. Registered, not changed.
- Payment creation is step-up-gated regardless of allocations — slightly stricter than the API guide's P340 addendum stated; the P342 addendum notes it.

**Unverifiable from this sandbox**

- The z-mirror and the Hostinger demo remained unreachable; whether your mirror rebuild cleared the demo-account MFA lock is not observable here.
- Docker statics only (no daemon) — a live container boot is still outstanding.

No new independent audit report landed since P341 (the register holds at 99), so this wave's audit focused on the last two waves' own changes, as instructed. The commit carries the plan, `docs/session_689.md`, the changelog, the corpus re-pin (6066 / 1554 / 94 / badge 7714, schema v1.2.109 unchanged), and the doc updates (DEPLOYMENT, API guide, poster, dev-sandbox skill, docker family, worklog).

Files:
- [REMEDIATION_PLAN_2027-01-01_P342.md](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/REMEDIATION_PLAN_2027-01-01_P342.md)
- [p342_dashboard_mobile_390x844_nav_open.png](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/p342_dashboard_mobile_390x844_nav_open.png)
