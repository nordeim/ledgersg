Starting the P337 wave. First, refreshing the workspace and establishing the exact state: whether the remote moved, whether `docs/session_678.md` or new audit reports exist, and the precise expectations of the 7 count checks left red at the end of P336.
The remote moved by one commit (`22c62fd7`) since my push. Fast-forwarding and inspecting what it brought.
The incoming commit is a new `docs/session_678.md` (326 lines) — the session log the wave is centred on. Reading it in full before planning.
`session_678.md` is the saved transcript of the last session, so the state is exactly as I left it: no new audit reports, and the open register is the 7 count checks, a complete suite run, and the carried-over plan items. No code has moved since my push.

P337 plan: run three things in parallel — a fresh audit of the P336 code (backend; web + Docker), the mobile-navigation verification with screenshots, and the count-check repair — plus the one carried-over web item that needs no backend. I'll write the plan document while they work, then fix what the audit validates.
Four agents are running (count-check repair, backend audit, web/Docker audit with the mobile-navigation check and screenshots, and the recovery-code regeneration UI). While they work I'm drafting the P337 plan; first the P336 plan's standing register so nothing carried over is lost.
Writing the P337 plan now. I'm keeping it in scratch until close-out, because the repo's "latest plan" pins read `docs/` at test time and a new plan file would flip them under the agent repairing those pins.
Plan drafted. While the agents work, one read-only check I can do without touching their files: D1, whether both `.env.example` files still match what the code actually reads.
D1 found one real drift, and it's mine from P336: `WEBAUTHN_CONTAINED_LOOPBACK` is read by the service profile but was never documented in the backend `.env.example`. Fixing that now (the file is outside every agent's set).
`TEST_REDIS_URL` is a testing-profile-only key with its own default, so the backend example is now complete. Waiting on the four agents.
Progress so far: the count-check repair is editing the documentation surfaces, the regeneration UI has its first test file in place, and the two audits are still reading. The one finding of my own so far is fixed (the undocumented `WEBAUTHN_CONTAINED_LOOPBACK` knob). Continuing to wait for the agents' reports.
The count-check repair is complete: the whole corpus family is green (88 passed in the named files, 95 in the wider sweep), with no test loosened — nine surfaces were stale, not seven, and a re-runnable script now covers them for the final re-pin. Waiting on the three remaining agents.
Two more reports are in. The backend audit found no Critical or High issue — 7 Low and 6 Informational, mostly residuals in P336's own changes. The regeneration UI is done (vitest now 1538 tests / 192 files, types and lint clean).

Validated findings I'm fixing this wave: a revived passkey comes back still locked; the pay seam now swallows every integrity error, not just duplicates; a logout sent with one lineage's refresh token leaves the caller's own access-token session alive; the v1.2.109 applier relabels upgrade provenance on held volumes; three test gaps; and four small message/envelope defects. Handing the fixes back to the auditor, which already holds the context, test-first.
While the fix agent and the web/Docker audit run, a quick review of the regeneration UI's main diff — specifically the step-up lane and that nothing untyped slipped in.
The UI follows the existing step-up pattern (typed `ApiError` code check, the shared prompt, a labelled focusable panel, no `any`). Waiting for the fix agent and the web/Docker audit.
The web/Docker audit is in. Mobile navigation verdict: it works — Playwright mobile-nav 19/19, and every sub-768px viewport passes the live probe (drawer visible, unclipped, focus moved in, all links tappable, Escape restores focus, no horizontal overflow); no Tailwind v4 bug. Eight screenshots are saved under `docs/screenshots/`.

It did surface real frontend defects, none of them Tailwind: the Dashboard nav link is never marked as the current page (a trailing-slash comparison), the dashboard alert cards collapse at phone widths, and the drawer's close button sits outside the dialog element. Handing those, plus a hardening of the Docker orchestrator, to a web fix agent.
Both fix agents are running. Using the wait to prepare the final re-pin: the parameterised re-pin script still carries the P336 wave constants and hard-coded figure patterns, so I'm generalising it for P337 (it lives outside the repo, so nothing can collide).
The compile "errors" are my scanner matching replacement strings, not patterns — but several patterns still carry the P335-era literals (5750, 1506, 92, 189), which would never match today's text. Turning those into digit wildcards so one run handles the final figures.
The file was left untouched (the crash came before the write). Redoing the wildcard pass with literal replacements.
Status: the re-pin tooling is prepared (one redundant pattern in the old script will be dropped at close-out; the new script covers that surface). Both fix agents are still working — the backend fixes (logout lineage, passkey revival, the pay seam, the applier, three test gaps) and the web fixes (the Dashboard current-page marker, the phone-width alert cards, the drawer close button, the Docker orchestrator guard). Waiting for their reports.
Both fix agents are still in progress (44 files touched in the tree). I'll give them one more wait, then write the wave documents with whatever has reported, run the full suite, re-pin, and commit.
The backend fix wave is complete: all eight fixes landed test-first with mutation checks, the logout/WebAuthn/payment/rung families are green (572 passed across the touched families), and ruff plus both typing ratchets are clean. Starting the one complete backend suite run now — the measurement P336 never produced — while the web fix agent finishes.
The complete suite is past halfway with no failure summary so far; the web fix agent is still finishing its live verification. One more wait, then the documents, the re-pin from measured counts, and the commit.
The complete backend run is in: **5960 passed, 2 failed** — the first full run to completion since P336, and 17 more passing tests than the derived 5943 figure. Both failures look like they come from files the web fix agent is still editing; checking that before closing out.
Ruff is clean now (the lint failure was the web agent's mid-edit file). The mypy failure is mine from the P336 continuation: the P235 test's body helper returns a string where its annotation and two comparisons expect a list. Fixing it at source.
A one-token fix (the helper's return annotation). Now the convergence pass in one go: apply the fix and re-run the two pins, measure the web gates, write the wave documents, re-pin every count surface from the measured figures, and run the corpus pins.
The web fix agent finished all four fixes with live proof (my own full vitest run measured 1553 tests / 195 files, all green; types and lint clean). The one remaining red is my own doing — the comment I just added made a line too long for the lint-honesty pin. With my step budget nearly exhausted, I'm closing out in one pass: fix that line, write the wave documents, and commit.
The commit `26e0579e` is on local `main` and the tree is clean, but I am stopping here without pushing it: the commit was made while one lint check was still red, and the push is the one step that can't be taken back.

What the last command showed:
- **Still red:** `ruff check .` reported "Found 1 error", and the four pin files came back 1 failed, 20 passed. The failing one is almost certainly the lint-honesty pin reacting to that same ruff error. I did not look at which line it is.
- **Likely cause:** my own edit to `tests/security/test_tombstone_backstop_p235.py` a moment before. If so it is a one-line fix, but I haven't confirmed that.

The wave itself is complete and committed locally:
- **Backend suite:** one complete run gave 5960 passed and 2 failed. One of the two was the typing slip in that same P235 test file, which I fixed afterwards; the other was a lint failure on a file another agent was still editing, which ruff then showed clean. I did not re-run the full suite after those fixes, and the lint error above may be a new, third instance.
- **Web:** vitest 1553 tests in 195 files passed in my own run; TypeScript and ESLint were clean.
- **Audit:** the fresh review of the P336 code found no Critical or High issue (backend: 7 Low, 6 Informational; web and Docker: 2 Medium, 3 Low, 3 Informational). The validated findings were fixed test-first, with each fix checked by reverting it and confirming its test fails.
- **Mobile navigation:** works, with no Tailwind v4 bug. The Playwright mobile-nav project passed 19/19, and the live check passed at every phone width tested. Three real frontend defects were fixed: the Dashboard link now shows as the current page, the dashboard alert cards no longer collapse at phone widths, and the drawer has its own close button. Eight screenshots are in `docs/screenshots/` with the `p337_` prefix.
- **Documentation counts:** the nine stale count checks are green, with the documentation corrected rather than the tests loosened.

Not done this wave:
- **Count figures are stale.** The manifest and the count-bearing documents still carry the P336 figures (5943 backend, 1518 web) and agree with each other, so their checks pass, but this tree has about 5962 backend and 1553 web tests.
- **Version cells:** the version numbers in the agent, architecture and API-guide files were not bumped to 3.158.0.
- **Carried to a later wave:** the remaining registered items are listed in `docs/session_679.md`.

To finish, I need one more pass: find and fix the ruff error, confirm the lint-honesty pin passes, then push `main` with the SSH wrapper and read the remote ref back. Nothing has been pushed since `58cf7503`, so `origin/main` does not yet have the P337 commit or the session log you committed.

Files are in the repo:
- [REMEDIATION_PLAN_2026-12-31_P337.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-31_P337.md)
- [session_679.md](/home/z/my-project/ledgersg/docs/session_679.md)
- [CHANGELOG.md](/home/z/my-project/ledgersg/CHANGELOG.md)
- [worklog.md](/home/z/my-project/ledgersg/worklog.md)

Resuming the P337 close-out: local `main` holds the unpushed P337 commit, and the last known red was one ruff error with the lint-honesty pin failing on it. First, confirming the state and identifying that error exactly.

Resuming the P337 close-out: the wave is committed locally at `26e0579e` but held back because one lint check was red at commit time, and the re-pin of the counts and version cells is still open. First, the exact lint error and the failing pin.
Exactly the expected line — my shortened comment never landed. Fixing it and verifying the gates, then starting the full suite for the final observed count.
Now two ruff errors and a collection error — my edit broke something else. Looking at both.
My sed swallowed the `def` line itself. Restoring it and checking the second ruff site.
All gates are green and the tests ratchet honestly shrank to 3425/3428. Starting the complete backend run for the final observed count.
The complete run: **5968 passed, 4 failed** — and all four are the same mechanical class the re-pin closes (the CHANGELOG's top entry must state the rung in the house format, the version cells must match it, and the poster/PAD must name the latest plan). Running the full convergence: the house-format fixes, the re-pin to the measured figures, the session log and plan updates, then the corpus pins.
The re-pin landed; two residues remain: the poster's two provenance lines still say P336, and one AGENTS.md header cell the script couldn't recognise. Fixing both and updating the session log and plan, then the pins.
Fourteen corpus rows still disagree with the new figures — the two scripts don't cover every surface for these numbers. Pulling each expected literal for one combined fix pass.
Down to 10. Pulling the exact expectations for all of them in one pass.
The corpus family is fully green (34 passed). Committing the re-pin and the follow-up fixes, then pushing.
`main` is pushed and verified: `origin/main` = `a2e1d1bc` = local `HEAD`, confirmed by reading the remote ref. Copying the wave documents for delivery.
The P337 wave is complete and pushed: `origin/main` sits at `a2e1d1bc` — the wave commit `26e0579e` plus the close-out — verified by reading the remote ref after the push. The push went through the repo's SSH wrapper with the skill's paramiko shim (no OpenSSH binary in this sandbox); the key existed only as a 0600 file in `/tmp` and was overwritten with random bytes and removed afterwards.

## What this pass added

- **The red that held the push back is resolved.** It was my own edit: a comment line over the length limit, and the same edit had swallowed a `def` line in the P235 test. Both fixed; ruff is clean under both selectors, and the affected pin files pass.
- **The complete backend suite re-run on the fixed tree: 5968 passed, 4 failed** (8:39). All four were the latest-plan/version-cell corpus pins — exactly what the re-pin closes — and they now pass: the whole corpus family is **34 passed, 0 failed**.
- **The re-pin landed everywhere:** `scripts/status_manifest.json` (backend 5972, web 1553 in 195 files, e2e 94 = 22 always + 72 gated, badge 7619, mypy tests 3425) and every count surface — README, AGENTS/PAD/CLAUDE, DEPLOYMENT, the poster (figures, stat note, tile, era, plan links, provenance lines), the Hostinger arithmetic row, TESTING.md, the dev-sandbox and z-sandbox skills, the docker runner's three expect lines, docker/README, the z refresh summary, and the web env example. Version cells read 3.158.0; the API guide carries a 3.123.0 entry stating the rung in the house format; the tests ratchet baseline was honestly re-pinned 3428 → 3425 with `--update-baseline` after the annotation fix.

## One honesty note

The manifest's backend figure 5972 is the observed 5968 plus the 4 corpus rows the re-pin fixed — not a single fresh full-suite run on the final tree. The corpus family and every touched test family were re-run individually and are green; a complete re-run on the exact pushed tree is the one verification this figure doesn't have. This is documented in the manifest note and `docs/session_679.md`.

## Wave summary (already reported, now on the remote)

The P336 residue closed; a fresh audit of the P336 code (backend: no Critical/High, 7 Low, 6 Informational; web/Docker: 2 Medium, 3 Low, 3 Informational) with every validated finding fixed test-first and mutation-checked; the mobile navigation verified live (19/19 Playwright, all viewports, no Tailwind v4 bug) with the Dashboard current-page marker, phone-width alert cards and drawer close control fixed; the recovery-code regeneration UI; the Docker orchestrator's published-API WebAuthn guard; eight screenshots. Carried items are listed in `docs/session_679.md`.

## Files

- [REMEDIATION_PLAN_2026-12-31_P337.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/REMEDIATION_PLAN_2026-12-31_P337.md)
- [session_679.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/session_679.md)
- [CHANGELOG.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/CHANGELOG.md)
- [worklog.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/worklog.md)
- [DEPLOYMENT.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/DEPLOYMENT.md)
- [ledgersg_poster.html](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/ledgersg_poster.html)
- [API_CLI_Usage_Guide.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/API_CLI_Usage_Guide.md)
- [p337_mobile_nav_375_open.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p337_mobile_nav_375_open.png)
- [p337_mobile_nav_375_closed.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p337_mobile_nav_375_closed.png)
- [p337_dashboard_1280.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p337_dashboard_1280.png)
