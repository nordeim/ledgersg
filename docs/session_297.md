I'll continue the ledgersg repository workflow from where the previous session left off. Let me set up a task plan and start executing.
仓库已克隆，目前处于包含最新修复（P142）的主分支。现在让我来查看核心文档。
Reading the session/status documents first to understand the current project state.
P142 已完成并推送。现在新的冲刺（sprint）应该是 P143。让我阅读一下 P142 修复计划，以了解登记队列和命名规范。
现在让我阅读审计报告、Tailwind 验证报告以及技能目录。
Both audits are read — their fix lists are closed by P128–P141. Now let me read the worklog tail, AGENTS.md head, and skills catalog.
The current state is clear: P142 complete, next sprint is P143 with the register head being the passwordless e2e journey. Let me read the remaining core docs.
Now let me survey the environment survival state (§1 of the sandbox skill) before starting recovery.
The recycle shape is the session-288 form: PG data survived, but Redis, venv, node_modules are gone, and chromium is stale (1200 vs required 1208). Starting the PG non-destructive recovery first.
PG recovered with both databases at v1.2.35, census 39/129 on both — the honest P142 state. Now launching the three rebuild legs (Redis, venv, npm) in parallel as daemonized jobs.
All three legs are running. While they build (~20 min), let me review the Tailwind validation report and the mobile-nav probe conventions.
Now let me examine the mobile-nav probe script and the P139 passkey e2e spec — the precedent for the P143 register head (passwordless e2e journey).
All legs progressing. Now let me audit the recent P142 code changes in detail.
Let me examine the e2e config and the breach screening service to plan the P143 sprint.
The register is clear. P143 = the two registered e2e journeys (passwordless + forced-reset). Let me check leg progress and review the capture script conventions.
Venv and web legs complete (chromium-1208 present). Redis still building. Let me verify the venv works while waiting.
The vitest/playwright suites exist and are well-configured. Let me prepare the .env files while Redis builds.
Redis leg complete. Verifying PING and starting both dev servers.
Backend up with the demo substrate intact (login 200). Starting the web dev server.
Full stack up. Now running the standing baselines before any change — first the backend suite.
Mypy ratchet gate green (683/823 — the standing state). Checking the pytest baseline.
Backend baseline reproduced exactly: 2515 passed. Now the vitest baseline.
All baselines reproduced exactly (backend 2515, vitest 1005/1005, mobile-nav 17/17 — verdict #105). Let me run the env sweep gate.
Env sweep zero drift. All baselines reproduced. Now let me validate the two audit reports' closure register at HEAD.
Audit closures confirmed at HEAD. Now reviewing the Docker deployment files (the standing requirement).
The displayed `RED='\033'` is the known display-mangling phantom (P142 §9 lesson — the byte pin holds the truth). Verifying via the transport-safe gate:
All Docker gates green (52 passed). Now let me study the e2e seams for the P143 planning — the creds and WebAuthn browser helpers.
Now studying the e2e seams for the forced-reset journey: the password-reset spec's token extraction and the substrate registration path.
Let me check the F-05 deeper half status and the statement-timeout work already done.
P134 closed F-05's executable half. Now verifying the decouple env precedence for the corpus-env restart design.
Now let me check the screenshot numbering formula for the session 296 captures.
Let me check the daemonize.py mechanics for the env-injection restart design.
All seams validated. Now writing the P143 remediation plan.
The P143 plan is saved. Now executing leg A — the passwordless e2e spec (RED: the file does not exist).
Now let me run the new spec standalone against the live stack with a minted pair (the RED/GREEN proof).
The spec failed on the first live run — a live find. Let me examine the failure.
The settings card is role-gated. Let me check the settings page's passkey card condition.
The probe user needs an org (the settings cards render only with a current org). Let me bootstrap an org for the probe pair and re-run.
The first login now fails. Let me check the account state and backend log.
Let me check the p143b user's passkey state in the DB.
Let me examine the spec's actual line 79 and trace the run's real failure point.
The credential timestamps show creation and usage 1.3s apart — let me trace the backend log for the exact ceremony sequence.
Let me check what those CREATE audit rows at 05:54:39 actually were.
Run 7 completed the passwordless ceremony (the finish 200, the dashboard fetches) but failed in the teardown, leaving a live passkey that poisons later logins. Let me run once with a fresh org-equipped pair and capture the complete output.
**The live find resolved**: not a code bug — my spec missed the honored-redirect contract (the logout-from-settings carries `?redirect=/settings/`, and the passwordless login honors it — exactly as passkey.spec.ts documents). Fixing the spec assertions:
Now minting a fresh probe pair (the previous one has a residual passkey) and re-running.
Leg A GREEN (10.6s) — the full passwordless journey works through the real browser and backend. Now leg B: the runner legs. Let me read the full runner first.
Now let me study the password-reset spec's full flow (the cure leg's precedent).
Now implementing the runner legs (the dedicated pair + corpus mint + backend restart) in the e2e-full-runner.
There's a duplicate `const here` declaration to fix.
Runner syntax OK. Now writing the forced-reset spec.
Both specs written. Let me pre-verify the forced-reset spec with a manually-armed corpus (cheaper than burning full e2e runs on spec bugs).
Leg B GREEN (7.2s). Restoring the plain backend, then launching the full e2e:full round 1 via the runner.
While e2e round 1 runs (~6 min), let me start the docs batch — first the corpus manifest.
Updating the manifest: e2e 83→85 (gated 68→70), badge 3603→3605.
Now updating the six corpus surfaces. Let me find the current shapes.
Updating all corpus surfaces. First the README (badge, intro, E2E row):
Checking the e2e round 1 progress.
The run is in-flight (output buffered until completion). Continuing the docs batch — the CHANGELOG row.
**E2E round 1: 85/85 passed.** Let me confirm the forced-reset spec ran (not skipped) and verify the runner legs' log lines.
E2E round 1 green: 85/85, both new specs passed, the runner legs armed and restored cleanly. Launching round 2 (the ×2 proof).
While round 2 runs, updating the sandbox skill (§8 numbers + the session note + the runner convention).
The §9 row is in (line 519). Checking e2e round 2.
**E2E round 2: 85/85 — the ×2 proof complete.** Now launching the full pytest round and vitest.
While pytest runs, updating the AGENTS.md head with the P143 headline.
Pytest round 1: 2515 passed (unchanged). Launching round 2 and running the web static gates.
tsc caught a real typing issue in my spec (`string | undefined`). Fixing via the creds.ts seam convention (the P99 pattern):
tsc and eslint clean. Re-verifying the refactored forced-reset spec (the armed probe) since the body changed after the green rounds.
Refactored spec green. Checking pytest round 2 and running vitest.
Running the remaining static gates (ruff, mypy, Docker gates, env sweep).
All gates green. Now the screenshots — let me check the P142 capture script pattern first.
Now the screenshots — compactor first, then the canonical 8 captures for session 296.
The canonical 8 pixel-verified. Now the sprint's own surface (1480) — the forced-reset escalation copy, demo user briefly flagged and restored.
The screenshot pixel-verified numerically. Let me visually confirm the escalation copy renders.
The DOM-truth checks in the capture script (copy visible + link visible) are the verification. Now writing the worklog entry.
Now writing the session log.
Updating the P143 plan with the honest in-sprint catch (the honored-redirect landing).
Final verification after all doc changes — re-running the full suite (the doc-truth gates ride inside pytest).
Final matrix complete: all gates green. Now the commit — checking status first.
All 28 files as expected. Reading the SSH wrapper skill for the push procedure.
The procedure is clear. Now committing all changes with the detailed conventional message.
Committed `82394ef7`. Now the push — setting up the key and checking the ssh/paramiko availability.
Key parses. Now writing the paramiko ssh shim (Appendix A of the runbook).
Writing the shim to the sandbox bin dir (outside the repo).
Dry-run clean (remote at `309ce06b`, fast-forward to `82394ef7`). The real push:
Push verified (`82394ef` == local HEAD). Shredding the operator key.
All tasks complete. Final verification of the todo list:
The P143 sprint is complete — committed as `82394ef7` on **main** and pushed to `git@github.com:nordeim/ledgersg.git` with remote-ref verification (the operator key is shredded).

**What this session did:**

- **Environment recovered** on the recycled sandbox (the RECOVERED-DATA shape: PG data survived at v1.2.35 on both databases — zero data loss via the housekeeping-dir repair; Redis, venv, and node_modules rebuilt as parallel daemon legs; chromium-1208 re-pulled). All standing baselines reproduced exactly before any change: backend **2515** · vitest **1005/1005** · tsc/eslint/ruff 0 · mypy 683/823 · mobile-nav **17/17 — verdict #105: NO TailwindCSS v4 bug** · translate probe PASS.
- **The two registered e2e journeys executed** (the P142 plan's §4 register rows 1 + 5, posture-only — no schema change, no production-code changes):
  - **The passwordless e2e journey** — the CDP virtual-authenticator ceremony through the real UI: email-only "Use a passkey instead" → the assertion → the finish's JWT pair → the honored-redirect landing → the teardown. One live catch (a spec-shape bug, honestly labelled: my first draft asserted `/dashboard`; the code correctly honors `?redirect=` — fixed in the spec).
  - **The forced-reset e2e journey** — the P141-registered dedicated-pair + corpus-minted shape at last executed: the e2e-full-runner now mints a dedicated corpus pair, restarts the backend corpus-equipped, and restores the plain backend at teardown; the spec proves the corpus-hit first login completes → the typed refusal's escalation copy → the forgot-password cure → the new-password login.
- **Final matrix (all green):** backend 2515 ×2 (unchanged — the posture-only proof) · vitest 1005/1005 · e2e:full **85/85 ×2** · rls_smoke 13/13 · corpus + Docker (52) + doc-truth gates · env sweep zero drift · screenshots **1472-1480** pixel-verified.
- **Docs batch:** the [P143 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P143.md), CHANGELOG row, manifest + six corpus surfaces (badge **3605**), DEPLOYMENT (preamble + the runner's forced-reset legs), API guide **3.76.0** + P143 Addendum, both posters, sandbox skill, AGENTS/CLAUDE heads, [worklog](/home/z/my-project/ledgersg/worklog.md), and [session_296.md](/home/z/my-project/ledgersg/docs/session_296.md).

The forward register's head is now audit 1's F-05 deeper half (the read-only-transaction doctrine for the PDF route), with the I-03 cash-discount half and the H-01 live half behind it — ready for the next sprint whenever you want it.
