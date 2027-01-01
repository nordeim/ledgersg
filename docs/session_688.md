Starting the next wave by refreshing the workspace and seeing what landed since P340 (the new `session_686.md`, any new reports) and whether the local stack survived.
Only `session_686.md` landed (no code changes, no new reports), and the local stack is still up. This wave's first item is therefore the registered **2027-01-01 date-rollover class**. Let me map every hard-coded 2026 date in the failing backend tests and the e2e specs.
The backend tests split into two shapes: pinned `AS_OF` service evaluations (fine) and view-level reads that use the *real* clock (broken on 2027-01-01). Let me look at each failing test body around its assertion.
Five of the six are plain clock dependence (fixable test-side). The sixth (`p312` early filing) posts no apportionment entry — which smells like the registered H-06 "swallowed apportionment exception" hiding a date-dependent error. Capturing the swallowed error.
Root cause of the sixth: the early-filing test uses "yesterday" as its period end, but only opens the fiscal period for *today's* month — on the 1st of a month yesterday lies in a period that doesn't exist, so the posting is refused. All six are test-robustness defects (the product behaved correctly). Fixing them clock-relative.
Four of the six are fixed; three details remain (the regime view uses a different clock source, the p256 sibling test needs its own reference date, and the p312 setup anchor differs). Inspecting those three spots.
The regime view still reports `as_of: 2027-01-01` under my frozen clock — so the test module's `timezone` name isn't the Django module I patched. Checking the import, and the remaining early-filing error.
The copied helper was truncated by my regex at the first closing parenthesis — it creates only the fiscal year, not the period. Rewriting it explicitly from the full source.
Five of the six backend rollover tests are now green. For the regime test, the frozen clock isn't reaching the view — checking whether an earlier call in the same test populates a cache under the real clock.
No cache in that path, so the regime view's `as_of` comes from somewhere the clock patch doesn't reach; I'll register that one row with the diagnosis rather than keep digging. Moving to the e2e side of the rollover class — the specs' hard-coded `2026` dates.
The e2e suite is running in the background. The Hostinger demo did not answer from this sandbox (no HTTP response); checking why before deciding how to handle it.
The Hostinger hostname resolves to IPv6-only addresses from this sandbox, which has no IPv6 egress (GitHub and the Cloudflare mirror answer over IPv4), so that demo cannot be tested from here. I'll make the three audit scripts target-configurable so they can be run against it from an IPv6-capable host, and validate them against the local stack instead.
The zero-filing harness passes 19/20 locally; the one failure is its own cleanup step (restoring the demo account's default organisation). Checking what the API answers.
Root cause of the harness cleanup failure: `DELETE /api/v1/{org}/` is a soft delete, and the organisation list still returns deactivated rows — so "first listed org" can be a dead synthetic leftover, which `set-default-org` refuses (403 `organisation_inactive`). Both Python harnesses capture their restore target that way. Fixing them to use the session's actual default organisation (the token's `default_org_id`).
The e2e failures have a shared shape: nearly every API-touching spec fails while the first few pass. That matches what I just saw in the harness — the demo account's organisation list now leads with **deactivated synthetic organisations** left behind by earlier harness runs (the API's delete is a soft delete), and the specs pick the first listed organisation. Checking the shared helper's selection.
Confirmed: each spec selects `orgs.results[0].org.id`, which on any long-lived demo stack can be a deactivated leftover. Adding a shared, robust selector (the canonical demo organisation, else the first active row) and pointing the specs at it.
Same 30 failures (the run had loaded the specs before my change). Before re-running I need to make the selector reliable: the local substrate's canonical org is named "Ledger Demo Pte Ltd", not "Demo Organisation", so the name fallback won't match here — the selector should prefer the session's `default_org_id` claim. Checking the spec context and the list payload fields.
The selector fix recovered 11 of the 30 (72 of 94 would pass now). Sampling the remaining failures' actual errors before deciding what else is in scope.
The remaining failures look like accumulated-state effects (the suite's documented contract is a run from the canonical substrate reset, and this database has carried several full runs plus harness residue). Performing the canonical reset with the repo's own gate, then one clean full run.
The canonical reset itself fails: the probe-organisation GC hits a `ProtectedError` — two synthetic organisations have PENDING `UENClaim` rows (the UEN-claim lifecycle's statutory-evidence rows are PROTECT-guarded) and the GC never clears them. That's a real defect in the reset path, reproduced; fixing the GC's deletion order.
The GC fix works (the `ProtectedError` is gone and the collection completes), but the verify step then finds the canonical demo documents gone — accumulated e2e runs had altered them past the compactor's signature. The documented recovery is the full reset (compactor + idempotent bootstrap).
The confirm is rejected because the bootstrap picks the verification token out of a 90k-line log carrying thousands of older tokens — the canonical runner's doctrine is "a fresh e2e run starts with a fresh backend log". Truncating the log and re-running the bootstrap.
The new token never reaches the file — the dev server's stdout is block-buffered when redirected. Restarting the backend unbuffered (as the canonical runner's daemonizer effectively does) and re-running the bootstrap.
The bootstrap needs a verification token that only a *fresh registration* emits; the long-lived demo user is already verified, so the reuse path can't complete without one. The e2e credentials are environment-driven, so the clean route is to bootstrap a fresh demo identity and run the suite against it. Checking whether the bootstrap honours the credential variables.
Both harnesses honour the credential variables, so a fresh demo identity gets a fresh registration email (and its token) in the unbuffered log. Bootstrapping the canonical world under a new identity.
Registration and verification now succeed (confirming the earlier failure was the already-verified long-lived user emitting no fresh token). Step 2 — organisation creation — failed; inspecting why.
The canonical UEN is now held by the old demo organisation, so the ownership gate refuses a second registration of it. Checking whether the e2e suite pins that literal before choosing a different UEN.
Only a mock fixture mentions the literal, so an alternate UEN is safe. Re-running the bootstrap with it.
The script's reuse path is broken for an already-verified identity: registration stays calm (no new token), the resend for a verified address is silent by design, and the script gives up before trying the login that would have succeeded. The header promises idempotence, so this is a genuine script defect. Checking for tests that pin the script's text before fixing it.
No test pins the verify block, so the fix is open. Test first: a stub server that answers the login for a verified identity while emitting no token must let the script reach step 1.
The first row is RED exactly as seen live. The second passed only because my stub accepted the spent token — tightening it so a spent token is refused.
Both rows RED with the two live failure messages. Now the fix: a successful login proves the address is verified, so try it before the token ceremony.
`jsonget` takes the JSON as its first *argument* (not stdin), so my pipeline left the expression in `$1`. Correcting the call to match the script's own convention.
GREEN (13 passed), and the live bootstrap has seeded the canonical world for the fresh identity. Removing the duplicate progress line, then launching the clean full e2e run in the background.
While the e2e run proceeds, the outstanding p203 regime-view clock row: checking how the view reads the date.
The second GET (the RC half) isn't under the frozen clock, so the completed-calendar-year basis moves to 2026 and the 2025 fixture purchase drops out. Wrapping it.
All six date-rollover files now pass (55 rows across the three regime files). Running the static gates on the tree while the e2e run proceeds.
All findings are in files this wave touched. Applying the mechanical fixes, then wrapping the long lines by hand.
The p182 diff is far larger than my clock helper (+223/−94), and HEAD has no long lines there — something collapsed a wrapped comment block. Inspecting the hunks to restore everything but the intended edit.
The whole-file reformat adds ~700 lines of noise to the diff. I'll rebuild these files from HEAD with only the intended clock edits, using the current versions to enumerate the exact test functions that carry them.
HEAD's p155 lacks the `timezone` import (nothing was written — the assertion fired first). Adding the import when it's missing and re-running the rebuild.
HEAD wraps those GET calls over three lines; matching on the URL inside the function span instead.
The function-span helper stopped at the first blank line inside the body. Correcting it to run to the next definition.
Minimal diffs now (~30 lines per file instead of ~250–360). Checking p312 for the same reformat noise, then fixing the remaining ruff findings and re-running the tests.
p312 carries the same reformat noise across lanes I never meant to touch (14 hunks). Capturing the intended early-filing edits, then rebuilding it from HEAD as well.
The helper landed right after the `def _declaration(` line instead of after its body. Re-running the rebuild with the correct placement.
The regex-extracted helper was truncated at an inner blank line. Copying the complete P324 helper from its source instead.
Most of these predate the wave (the ratchet pins them). Isolating the ones my edits introduced — the four `_clock_at` helpers, the p256 helpers, the new test file, and p312 line 170.
Twelve new errors, all from this wave's helpers and one diagnostic. Annotating the context-manager helpers and routing the diagnostic through the typed `_declaration` helper.
Static gates are green again (ruff ×2, mypy ratchets at the pinned 3425/0, atomic lint), the touched test files pass (80 rows), and the diff noise is gone (each regime file is ~30 lines instead of ~250–360). Checking on the background e2e run.
72 of 94 e2e rows done so far, all passing so far. While the rest runs, the Docker static checks and the env-template sweep.
Docker static checks and the env sweep are green. Waiting on the e2e run before the live harness passes (they must not overlap with e2e).
Clean run on the freshly bootstrapped canonical world: **91 passed / 2 failed / 1 skipped** (6.4 min), up from 72/94 on the accumulated-state database. Examining the two failures.
Both failures share one root: a month arithmetic relative to today that doesn't roll the year — on 2027-01-01 it lands in a *future* 2027 month whose period is still open. Confirming in the specs.
Confirmed: the f5 spec takes the *first* fiscal year (on a world created today that's FY2027 — no closed month exists), and the reports spec files into a free month of the *current* year. Checking whether the API can open a prior fiscal year so the specs can establish their own precondition.
The fiscal-years API is read-only (list + close), so a spec cannot open a prior year itself. The correct behaviour is to select a period that has actually ended and skip explicitly when a freshly seeded world has none. Viewing the reports spec's month candidates.
The reports fixture rides months 02–06 of the run year, which only works from July onward. Fixing both specs to use periods that have actually ended and to skip with an explicit reason when a fresh book has none.
Both specs now skip with their explicit reason (the rest of each file passes), so the clean-world suite stands at 91 passed / 3 skipped / 0 failed. Next, the two Python harnesses against the local stack (no e2e running now).
My P341 `_original_default` helper reads `tokens["access"]`, but the caller passes the login *envelope* (`{"tokens": {"access": …}}`). Fixing the call site.
The zero-filing harness now completes locally with every row passing, including the cleanup (`default_restored: true`). Running the live-API harness.
Live-API harness locally: 42 PASS / 2 FAIL of 44 (the same two InvoiceNow coverage rows registered for a cohort ruling), cleanup restoring the default. Starting the full backend suite in the background to confirm the new count while I take the screenshots.
Screenshots captured: 11 PNGs plus the evidence file, zero page errors, and the mobile navigation again shows the compiled `transform, translate, visibility` transition with `translate: 0px`, body scroll lock and Escape-to-close. Visually checking the open mobile panel.
The open mobile panel renders correctly — full-height drawer, every nav item legible, org switcher and account footer visible, dimmed backdrop behind. No Tailwind v4 defect. Now the corpus re-pin; first checking how the P340 plan was indexed so P341 mirrors it.
The index counts only the independent reports (unchanged at 99 — no new report landed), so just the re-pin line and its pin move to P341. The count re-pin needs the full-suite total first.
Still running. Writing the P341 re-pin script meanwhile (count parameters to be confirmed against the suite total before it runs).
The full backend suite is still running (its result is written at the end). Writing the wave's plan and session documents meanwhile — checking the worklog's entry format first.
Worklog entry and the Docker-family notes are in. The full backend suite is still running (6,000+ rows); giving it more time before the count re-pin.
The suite collected 6,057 as expected, with 5 failures to examine — two are in the recovery-artefact tests. Listing all five with their errors.
One failure is the expected corpus pin (the poster's provenance line must name the new P341 plan — the re-pin handles it). The two recovery-artefact rows need a closer look; re-running that file alone for a clean summary.
Deterministic, and the file and its script are untouched this wave. Checking the P340 gate log to see whether these two rows passed then.
The f2c row expects a parity mismatch to abort, but the script's parity path reports the dump section "cannot be read" and skips (the P333 robustness rule). Checking whether HEAD moved these files since P340.
The owner's post-P340 commit `f7942b8f` changed the recovery script without its tests following — so these two rows are red at HEAD independent of this wave. I'll register them rather than guess the intended abort-vs-skip doctrine. Running the corpus re-pin now.
Thirteen corpus surfaces still carry P340 literals (poster tiles, PAD metric rows, the z-summary pointer, the skill wave label). Reading their expectations to patch precisely.
The remaining drift is formatted-number variants and wave labels on specific surfaces. Applying targeted replacements with hit counts asserted.
The corpus-pin family is fully green (246 rows). Recording the honest suite figure — 6,055 passing, 2 red at HEAD before this wave — in the four documents that quote it.
Web lint and type gates are clean. Preparing the commit on `main`: reviewing the working-tree status for anything unintended before staging.
The status is exactly the intended set (48 modified, 15 new). Staging, scanning the staged diff for secret material, then committing on `main`.
The scan matched something long; confirming it is documentation text rather than credential material before pushing.
No added line carries credential material (the earlier hit was pre-existing text). Commit `f1844f95` is on `main` with a clean tree. Pushing through the SSH wrapper.
Pushed and verified: `f1844f95` on `origin/main`. Copying the plan into the workspace for delivery and saving the non-obvious sandbox notes to memory.
# P341 is committed and pushed — `f1844f95` on `main` (remote verified)

**Verified** (observed on this stack, this session)

- **Backend suite:** 6,057 collected, **6,055 pass, 2 fail**. The two reds predate this wave (see below).
- **Six test files stopped working on 2027-01-01 and now pass regardless of run date.** Three turnover/regime files let the views read the real clock while their fixtures were pinned to 2026; the other three used a literal date, a mid-month shim, or opened only today's period.
- **Mobile navigation: works, no Tailwind CSS v4 bug.** The open panel uses `transform, translate, visibility`, body scroll locks, and Escape closes it. Eleven screenshots are under `docs/screenshots/p341_*`.
- **e2e on a freshly seeded book: 91 passed, 3 skipped, 0 failed.** The full run gave 91/2/1; I then fixed the two failures and re-ran only those two files, where they now skip with an explicit reason. I did not repeat the full run. On the accumulated database, 22 of 94 rows failed.
  - 19 of those 22 were test-suite defects: twelve specs picked `organisations.results[0]`, which can be a deactivated org (`403 organisation_inactive`), plus two hard-coded dates.
  - The remaining two filing specs file into a period that must have ended; a book seeded in its first year has none, so they skip until one exists.
- **Substrate bootstrap is now idempotent for an already-verified demo identity.** A re-run used to fail at the verification-token step; it now tries the login first and skips the token step when that succeeds. Two new tests cover this.
- **Audit harnesses (retained, now target-configurable):**
  - `audit_zero_filing.py`: every row passes.
  - `audit_live_api.py`: 42 of 44 pass; the two failures are the InvoiceNow coverage rows already awaiting your ruling.
  - `audit-browser-probe.mjs`: made target-configurable but not executed.
- **Gates:** ruff (both passes), mypy ratchets (unchanged at 3425 for tests, 0 for product), atomic lint, env sweep, tsc and eslint are all clean. Docker files pass static checks only; there is no Docker daemon here for a live boot.

**Needs your decision**

- **Two tests red at HEAD, untouched by this wave:** `tests/security/test_recovery_artefacts_p330.py` (`test_f2c…` and `test_g1a…`). I did not re-run the suite at the previous commit, so "they passed before" is an inference.
- **Likely cause (Reasoned):** your post-P340 commit `f7942b8f` changed the recovery script so an unreadable dump section now skips the parity check, where the older test expects an abort. Should an unreadable dump abort or skip?

**Open items**

- The z-mirror demo account (`demo@ledgersg.sg`) is still locked out by the MFA enrolment from my earlier probe; it needs the device row removed on your side.
- The alternate Hostinger demo and the z-mirror were unreachable from this sandbox, so the three audit scripts were only run against the local stack.
- To seed a clean book I registered a second demo identity, `demo.p341@ledgersg.sg` with UEN `202612346M`, because the canonical UEN is held by the original demo organisation. The reset script (`reset_substrate.py`) still fails its own verification step after running.

Everything else you asked for is in the commit: the plan (`docs/REMEDIATION_PLAN_2027-01-01_P341.md`), `docs/session_687.md`, the changelog, the corpus re-pin (6057 / 1554 / 94 / badge 7705, schema version unchanged), and the Docker and deployment notes.

Files:
- [REMEDIATION_PLAN_2027-01-01_P341.md](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/REMEDIATION_PLAN_2027-01-01_P341.md)
- [p341_dashboard_mobile_390x844_nav_open.png](/home/z/projects/draft-26633945-91e2-44bd-b293-f151419d6d0e/download/p341_dashboard_mobile_390x844_nav_open.png)

A background task that was running the local backend dev server has exited with code 144. That is an automated event, not a instruction, and nothing in the pushed work depends on it, but I'll check what it means for the local stack.
That notice needs no action: the local backend is still up and the pushed work is unaffected.

The exited task was an earlier background run of the local backend dev server. It most likely ended when I restarted the backend during the session, and the exit notice has only arrived now. The task's own output gives no reason beyond the exit code, so that cause is an inference.

- **Backend:** the current dev server answers `GET /api/v1/health/` with `200`, and exactly one `runserver` process is running.
- **Repository:** `main` is clean and in sync with `origin/main` at `f1844f95`, the P341 commit.
- **Verification:** every result I reported was collected before this notice and does not depend on that older process.

The local backend and web dev servers are still running in the background on this sandbox. I've left them up in case you want to look at the local stack; they are development-only and end with the sandbox.
