I'll begin by internalizing the operating instructions and then start with refreshing the workspace and reading the project's core documents.
The workspace is fresh (no repo), so I'll clone it. Docker, pnpm, PostgreSQL and Redis are not installed yet — I'll handle those during setup.
The repo is at wave P338, so this session will be P339. Let me read the setup scripts and session logs first (small, high-signal), then the core documents.
The session logs give me the established wave pattern. Now let me check the environment prerequisites for PostgreSQL setup and start the long-running installs in the background while I keep reading.
The last commit only added the session-682 transcript, so no new audit reports landed since P338. I'll bridge the documented sandbox layout with a symlink so the repo's own scripts (many hard-code `/home/z/my-project/ledgersg`) run verbatim, then install PostgreSQL 17 rootlessly.
PostgreSQL 17 is up. Now I'll launch the Redis build, backend venv, and web dependencies in parallel (background) while I continue reading.
While those install, let me read the most recent remediation plans in full — they define the standing register I must re-validate.
The register is clear. Now let me get the Developer Handbook gate commands from AGENTS.md and check the setup legs' progress.
The venv is ready. Let me load the schema into both databases following the skill's §3 recipe (superuser load with `ON_ERROR_STOP`, the app role's LOGIN password).
Both databases loaded at the 48/158 census. Web dependencies are in. Now the app role, `.env` files, the framework migrate, and both daemons.
The 500s were only the window before Redis finished building — the API self-healed (health `healthy`, login 401 on the fresh DB as expected). Now the substrate bootstrap and the web daemon.
The full stack is up (PG 17, Redis, API :8000 with the substrate, web :3000). Let me verify the tree is clean, then launch the baseline backend suite in the background.
Useful environment finding: `/home/z/my-project` is the same directory as the draft project (a bind mount), so the documented paths already work verbatim — no symlink needed. Stray link removed, tree clean. Launching the baseline backend suite now.
The P338 diff is modest (20 files). I'll launch two parallel fresh-eyes audit agents — backend, and web+Docker with the live mobile-navigation verification — with strict read-only and test-database protections, while the baseline suite runs.
Both audits and the baseline suite are running. Meanwhile, let me cross-check the six audit reports' finding IDs against the disposition ledgers to confirm nothing is un-dispositioned.
Several rows from the 2026-12-31_1 report have no recorded disposition in any plan (GST-03/04/05/09/10/11, MFA-03/06/09, plus 12-30_4's L-03/L-07/M-07). Let me read those rows in full so I can validate each at source.
I now have a clear list of report rows with no recorded disposition. Let me check two quickly-verifiable ones (the minimatch advisory, and the current suite progress).
`npm audit` currently reports **1 high + 2 moderate** with fixes available — the AGENTS.md header's "npm audit 0 high" claim has drifted (a new js-yaml advisory). I'll check the fix shape read-only now and apply it once the web audit agent finishes (it is using node_modules).
Production exposure is zero (all three are dev-only lint/type-chain packages). I'll resolve that after the web agent finishes. Meanwhile, let me validate the un-dispositioned report rows at source, starting with GST-11 (documentation drift) and MFA-09's concrete claims.
Let me validate MFA-03 (the management commands under the app role) at source — it's the one un-dispositioned row that could be a real operational defect.
MFA-03 is confirmed at source: `core.totp_device`'s SELECT policy is `core.current_user_id() = user_id`, and both management commands query it with no tenant context — under the app role the reseal would report "live devices: 0" and exit 0. That's a contained, test-first fix for this wave. Let me check the baseline run and the suite's app-role test pattern.
Important detail: `totp_device`'s UPDATE policy requires `app.current_org_id() IS NULL` AND the user match — so the fix must set only the user GUC (not the org-scoped `tenant_context`). The baseline suite is still running on the unmodified tree, so I'll hold all edits until it finishes and continue read-only validation: the `override_divergence` dead-code claim (GST-04).
`override_divergence` is live, P318-pinned code — that audit claim doesn't reproduce. I'll draft the P339 plan in scratch (outside the repo, so the "latest plan" corpus pins don't flip mid-wave) with the §0 ledger rows validated so far.
DOC-01 doesn't reproduce: both demo-password truths are already documented (`env_settings_explained.md:173`) and the docstrings accurately describe the unset-default host-only posture. I'll record it as a corrected disposition. Let me check the baseline run.
**Progress update (P339 wave in progress):**

- **Environment rebuilt from scratch** on this bare sandbox: PostgreSQL 17 (rootless), Redis 7.2.5, the backend venv (Django 6.0.11), web `node_modules` + Chromium; both databases loaded at the 48/158 census; API on :8000 with the demo substrate; web on :3000.
- **Baseline backend suite** is running on the untouched tree; two **fresh-eyes audit agents** (backend P338 diff; web/Docker + live mobile-nav verification with `p339_*` screenshots) are working in parallel.
- **Already validated at source (read-only so far):**
  - **MFA-03 is real** — `mfa_reseal_devices` / `mfa_unlock_totp_device` query `core.totp_device` (RLS forced, `current_user_id() = user_id`) with no tenant context; under the app role the reseal reports "live devices: 0" and exits 0. Will fix test-first.
  - **GST-11 is real** (two stale comments: "the application layer NEVER sets the override GUC" — the amend seam does, with a ticket; a nonexistent "Django ComplianceEngine" cited).
  - **`npm audit` drifted** to 1 high + 2 moderate (js-yaml/minimatch, dev-only, prod exposure 0) vs the documented "0 high" — to be fixed via the package manager.
  - **Eleven report rows had no recorded disposition** (12-31_1 GST-03/04/05/09/10/11, MFA-03/06/09, DOC-01; 12-30_4 L-03/L-07) — each now has a validated disposition in the draft plan (several are tax-owner rulings or non-findings).
  - Non-findings: DOC-01 (both truths already documented), the `override_divergence` "dead code" claim (live, P318-pinned).

Continuing once the baseline finishes.
Baseline on the untouched tree: **20 failed, 5968 passed** (515.9s) — P338 recorded 5988/0, so there are 20 red rows to classify before any edit. Let me list them all.
The failing rows authenticate `psql -U ledgersg` with the env `PGPASSWORD`, but the documented pytest recipe exports the `ledgersg_app` password (`CHANGE_ME_IN_PRODUCTION`) while `ledgersg`'s documented password is `ledgersg_secret_to_change` — an invocation-environment dependency baked into the tests. Let me find every test family with that assumption to account for all 20.
The corpus family is green, so the other 13 red rows are elsewhere. I'll re-run the complete suite with the full failure list captured (background), and hold all repo edits until it finishes.
The design is clear for the 7-row PGPASSWORD class: the three drill gates should take the `ledgersg` credential from the suite's own DB settings (the P62/P215 doctrine) instead of the env `PGPASSWORD`, which the documented recipe sets to the *app* role's password. While the full baseline re-run completes, let me read the MFA unlock command and its existing tests to prepare the MFA-03 fix.
**Backend audit of the P338 code is in: Critical 0 / High 0 / Medium 0 / Low 5 / Informational 3** — all eight P338 claims hold (the pay seam matches Django's own `get_or_create` template; both envelopes typed; the schema diff is comments-only). Validated Low findings to fix test-first: the atomic lint's remaining blind shapes + two pre-existing depth-walk defects (F1/F2), the restore preflight's `LIKE` wildcard and stdout/stderr handling (F3/F4), the compactor's dropped TLS options (F5), and a pay-seam idempotency check that ignores allocation status (F8). Let me get the full baseline failure list.
All 20 baseline failures share **one root cause**: the documented pytest recipe exports `PGPASSWORD=CHANGE_ME_IN_PRODUCTION` (the *app* role's password), but nine test families and the stamper/applier scripts use that variable as the *`ledgersg`* role's password for `psql -U ledgersg`. On a correctly built sandbox (roles per the skill's §3) the documented recipe cannot go green — the P336–P338 sandboxes evidently carried an undocumented password drift. Let me enumerate every site so the fix is complete.
The baseline is fully classified: **5968 passed + 20 failed = 5988 collected** (the manifest's figure); all 20 are the one credential class. I can edit now (both baseline runs are done). Starting Wave A1 test-first — the seam helper, then the seven pass-through sites.
RED measured (5 failed / 4 controls pass). Now the seam helper and the seven pass-through sites.
Running d2d alone passes — but line 296 reveals a second pass-through shape my walk missed: `env.get("PGPASSWORD", …)` on a copy of `os.environ`. I'll widen the walk to any *read* of the key (Subscript in Load context or a `.get("PGPASSWORD")` call) and route that site through the seam too.

Continuing Wave A1: routing the p294 pass-through site through the seam, then re-verifying the whole credential class under all three exported-`PGPASSWORD` shapes.
**The web/Docker audit is also in: the mobile navigation works at every viewport, and there is no Tailwind CSS v4 bug.** Playwright `mobile-nav` 19/19; 164/164 live checks across 320/375/390/412/767 plus 768/1280; the compiled CSS carries `transition-property: transform, translate, visibility` with the `dvh` rule behind `@supports`; eleven `p339_*` screenshots saved. Audit: Critical 0 / High 0 / Medium 0 / Low 3 / Informational 3 (a weak flake-fix assertion, a stale count in the z-sandbox runner header, and a real UX defect — login values typed before hydration are wiped).

Now re-verifying the credential class under all three exported shapes.
Third shape of the same class found: three rows read `PG_BIN` from the shell assuming it names the *binary*, while the documented recipe exports the *directory* — they never rode the dual-tolerant seam. Let me enumerate and route them.
**Wave A1 closed — GREEN (140 passed) under every exported shape** (`PGPASSWORD` = the app password / unset / wrong). The 20 baseline reds were one invocation-environment class in three shapes (owner credential read from the shell; `PG_BIN` read bare as a binary; three skip-gates keyed on the wrong knob); all now ride the suite's own credential and the dual-tolerant seam, pinned by a new standing gate (`test_pg_credential_seam_p339.py`, 17 rows, with live child-pytest proofs).
With both audits in hand, I'll delegate the five backend-audit fixes (atomic lint, restore preflight, compactor TLS, pay-seam status filter) to a fix agent working on files disjoint from mine, while I take the report-row fixes (MFA-03, GST-11, the duplicate constant) and the web findings myself.
Now Wave C2 (MFA-03) test-first. Let me see how the existing operator-unlock tests build a confirmed TOTP device so the RED row uses the house fixtures.
GREEN (39 passed across the new rows and the existing MFA command families). Mutation check: force the discovery back onto the bypass path and confirm the app-role row goes RED.
Mutation confirmed (the mutant reproduces "live devices: 0"); reverted and green. Now the two comment-truth fixes (GST-11) and the duplicate constant (MFA-09).
C1 and C3 landed. Now C5 — the dev-chain advisories. Let me find the semver-compatible fix path through the package manager.
All three advisories have in-range fixes (js-yaml 4.3.3, minimatch 11.0.31). I'll update only those packages through npm so the lockfile stays within the declared ranges.
`npm audit` is back to **0 vulnerabilities** (lockfile-only: 4 entries, `package.json` untouched). Now the web findings. Let me look at the three sites.
The strengthened E1 row kills the wait-until-visible mutant at the new frame assertion (it previously only failed via the landing wait); reverted and green. Now the runner header (L2), then the login-form hydration defect (L3).
The email/password inputs are uncontrolled (no `value` binding), so the wipe isn't the classic controlled-input hydration reset. Before fixing anything I need to reproduce it (Mode B). Let me measure it live with Playwright.
The values survived in 6/6 of my runs — but with the page already compiled, hydration is fast. The auditor's wipe likely needs hydration to land *after* typing, so let to make the probe adversarial: CPU throttling 6×, fill the instant the inputs attach.
**L3 does not reproduce.** Across 12 probes (two typing shapes, an 8× CPU throttle, values placed before hydration) the login inputs kept their values and every submit fired the login POST. The inputs are uncontrolled, so hydration cannot reset them; the auditor's observation coincided with dev-server recompiles triggered by concurrent edits (a dev-only full reload), not a product defect. I'll record it as a corrected disposition with this evidence. Now the web gates.
The 375px open drawer renders correctly: in-drawer close control, the current-page marker on Dashboard, all eight links, the org switcher and account footer, with the dimmed backdrop. Let me spot-check the desktop capture too.
Both captures are real, legible renders (the desktop sidebar marks Dashboard current). While the web gates run, let me map the corpus-pin mechanism so the close-out re-pin is complete, and run the env-example drift check.
Env examples: zero drift (no new variables this wave). Now let me enumerate every count-bearing surface for the close-out re-pin.
The web gates are still running. Let me use the time for the documentation wave, starting with the dev-sandbox skill: this session's walk (§3e) and the pytest-recipe correction.
The gates are still running under CPU contention. I'll write the wave documents now with figure placeholders, then run the complete suite on the final tree, then re-pin every count surface to the observed figure (the P338 "observed, not derived" sequence). First the plan into `docs/`.
Web gates so far: **vitest 1554/1554 (195 files), tsc exit 0**; eslint still running. Now the poster's wave labels and plan links (figures follow the final run).
Now the static validation of both Docker families (D5) — no daemon here, so this is `bash -n`, YAML load, `py_compile`, and the health checker's own self-test.
Both Docker families validate statically and the health checker's self-test passes. Let me check how the orchestrator's `test` lane feeds the suite's credentials — the natural place for this wave's finding to land in the Docker family.
Both ratchets hold (product 0/0, tests 3425/3425) and the 26 new/affected rows pass. While the backend fix agent finishes, I'll prepare the close-out re-pin script (kept outside the repo, as prior waves did).
The audit index stays at its P336 re-pin (no new reports landed; the pin asserts that literal truthfully). Waiting on the backend fix agent now.
**Progress (07:03 UTC):** all documentation surfaces are drafted (plan, CHANGELOG 3.160.0, session 683, worklog, API guide 3.125.0, version cells, DEPLOYMENT, the dev-sandbox skill §3e with the corrected pytest recipe, Docker notes, poster labels); both Docker families validate statically; web gates are green (vitest 1554/195, tsc 0, eslint 0, npm audit 0); both mypy ratchets hold. The backend fix agent is finishing the last audit finding (the pay-seam status filter); then I run the complete suite on the final tree and re-pin every count surface to the observed figure.
The backend fix agent landed all six findings with RED→GREEN→mutation evidence and clean gates (two flagged deviations: a narrow false-positive rule for a raise in a DB-error handler after its own try-body write, and a `_sweep_url` helper so the URL's db can't beat the `db=` keyword). All code is now in. Starting the complete suite on the tree — run A to classify, then the re-pin, then run B as the observed final.
The push tooling is ready (the repo's own wrapper defaults to the ledgersg remote; the skill's paramiko shim runs from a scratch venv outside the repo; the key will be piped via `--key-stdin`, never written by me to disk). Checking run A.
Run A: **3 failed, 6036 passed** — the only reds are the three AGENTS.md status-header placeholders awaiting the figure (the expected corpus class). The tree collects **6039** backend rows. Re-pinning every surface to the observed figures now, then the corpus family, then the complete observed run B.
The corpus family is **99 passed**. Before the final observed run, the full Playwright suite against the live stack (it changes no tracked file).
The one skip is by design: that row needs the runner's dedicated corpus-armed credential pair (`E2E_FORCED_RESET_*`), which only the canonical `npm run test:e2e:full` runner mints. Running the canonical runner for the 94/94 figure.
**e2e: 94/94 through the canonical runner** (corpus-armed; teardown restored the plain backend). Now run B — the complete backend suite on the final tree, the observed figure.
**Run B: 6039 passed, 0 failed, 0 skipped — exit 0 (548.7 s) on the exact final tree.** The manifest figure is observed. Filling the plan's §2 and running the final static gates.
Committed `f358b3d0` on `main`, tree clean. Now the push through the repo's SSH wrapper — a dry-run first (authenticates, touches no refs), with the key piped on stdin and the skill's paramiko shim on `PATH`.
The dry-run authenticated; the remote is still at `411c3271` (no one else pushed) and the push would be `411c3271..f358b3d0`. Pushing for real.
**Pushed and verified: `origin/main` = `f358b3d0` = local HEAD** (the wrapper's own read-back plus an independent `ls-remote`). The wrapper shredded its temp key material; the key was never written to disk by me. Delivering the wave's finished documents.
The P339 wave is complete, committed to `main` as `f358b3d0`, and pushed; `origin/main` reads back equal to local HEAD.

## Mobile navigation

It works at every viewport tested, and there is no Tailwind CSS v4 bug. The Playwright `mobile-nav` project passed 19/19, and 164 live checks passed at 320, 375, 390, 412 and 767 px wide, plus the desktop band at 768 and 1280. The compiled CSS transitions `transform, translate, visibility` (the v4 `translate` trap is avoided) and wraps `dvh` in `@supports`. Eleven screenshots are saved as `docs/screenshots/p339_*`.

## What the wave found and fixed

- **The documented pytest recipe could not go green on a correctly built sandbox.** The untouched tree measured 20 failed / 5968 passed, twice. The recipe exported the app role's password as `PGPASSWORD`, while nine test families and the rung stamper scripts read it as the `ledgersg` role's password. The suite now takes that credential from its own database settings, and a new standing test guards the class. It is green whether the variable is set to the app password, unset, or wrong.
- **The P338 changes hold up.** Two fresh read-only audits found no Critical, High or Medium issue. The Low findings they raised are fixed, each with a failing test first and a check that the test fails when the fix is reverted:
  - the atomic-write lint's remaining blind spots and two older depth-walk defects;
  - the restore script's over-broad wildcard and its handling of psql output;
  - the demo compactor dropping the Redis URL's TLS options;
  - the pay seam treating a reversed allocation row as a recorded payment;
  - a P338 test assertion that could not fail for the regression it described.
- **Eleven rows from the six audit reports had no recorded disposition.** Each now has one:
  - **MFA-03 (fixed):** under the runtime database role, `mfa_reseal_devices` reported "live devices: 0" and exited cleanly, because row-level security hid every device. Both MFA operator commands now run under a per-user context.
  - **GST-11 (fixed):** two stale comments, including one claiming the application never sets the period-lock override.
  - **npm advisories (fixed):** `npm audit` had drifted to 1 high and 2 moderate, all in dev-only lint packages. Updating three packages through npm brought it back to 0.
  - **Registered:** MFA-06, GST-03, GST-09, GST-10, GST-04, GST-05, L-03, M-07 and M-08. Most need a tax or accounting ruling; the GST-04/05 consolidation waits for the next schema rung.
  - **Not reproduced:** DOC-01, the claim that `override_divergence` is dead code, and the auditor's report of login values wiped before hydration (12 of 12 probes kept them).
- **Documentation:** the plan, CHANGELOG 3.160.0, session log, worklog, API guide 3.125.0, version cells and count-bearing surfaces all carry the new figures. DEPLOYMENT.md and the dev-sandbox setup guide record this session's rebuild, including the corrected pytest recipe.

## Gates on the final tree

| Gate | Result |
|---|---|
| Backend pytest | 6039 passed, 0 failed, 0 skipped (one complete run, 548.7 s) |
| Vitest | 1554 passed, 195 files |
| TypeScript / ESLint / npm audit | 0 / 0 / 0 |
| Ruff (both gates) | clean |
| Mypy ratchets | 0/0 product, 3425/3425 tests |
| Playwright | 94/94 through `npm run test:e2e:full` |
| Corpus pins | 99 passed |

## Not done

- **Docker:** neither Docker setup could be booted here (no daemon). Both passed static checks, including the health checker's self-test, and I did not restructure the backend Docker files beyond one comment.
- **Schema v1.2.110 rung:** left for a dedicated wave, as in P337 and P338.
- **Django 6.1, the z-mirror rebuild and the dev/demo mirror settings:** untouched as you instructed.
- **`.env.example`:** unchanged; it already matches the code with zero drift, so there was nothing new to commit in it.

## Files

- [REMEDIATION_PLAN_2026-12-31_P339.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/REMEDIATION_PLAN_2026-12-31_P339.md)
- [session_683.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/session_683.md)
- [CHANGELOG.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/CHANGELOG.md)
- [worklog.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/worklog.md)
- [DEPLOYMENT.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/DEPLOYMENT.md)
- [API_CLI_Usage_Guide.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/API_CLI_Usage_Guide.md)
- [ledgersg_poster.html](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/ledgersg_poster.html)
- [ledgersg-dev-sandbox-setup-and-configation_SKILL.md](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/ledgersg-dev-sandbox-setup-and-configation_SKILL.md)
- [.env.example](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/.env.example)
- [p339_mobile_nav_375_open_viewport.png](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/p339_mobile_nav_375_open_viewport.png)
- [p339_mobile_nav_375_closed.png](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/p339_mobile_nav_375_closed.png)
- [p339_dashboard_1280.png](/home/z/projects/draft-dfbc72c4-871d-421f-83db-c461749fddb7/download/p339_dashboard_1280.png)
