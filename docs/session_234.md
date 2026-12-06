I'll work through this large task systematically. Let me start by setting up a plan and checking the workspace state.
Repo cloned successfully on `main`. Now let me examine the repository structure and read the core documentation files.
Now let me read the core docs. Starting with the heads and status sections of the large files, and the full recent session docs.
session_232.md documents the previous P105 session (already pushed). The last two commits are "update session log". Let me check what those are and read the remaining core docs.
Now the critical context is clear: the two independent audit reports were committed AFTER the P105 docs batch — they drive the next sprint (P106). Let me read both reports in full.
Let me read the audit reports in manageable chunks.
Now the second audit report:
I now have both audit reports internalized. Let me update my todo list and continue reading the remaining core docs (worklog tail, CLAUDE.md head, ledgersg_SKILL.md, skills catalog, setup scripts).
The P105 state is fully clear. Now let me read the environment setup docs to stand up the local stack (PG, Redis).
Now let me set up the environment. First check current state of the sandbox:
Bare sandbox — no PG, no Redis. Let me stand up the full environment per the repo's sandbox skill. First PostgreSQL:
PG 17 is live. Now roles + databases + schema, then kick off the parallel install legs:
Schema loaded at the documented v1.2.13 state (35 objects / 117 policies). Now the three parallel install legs (Redis, backend venv, web npm):
While installs run, let me continue with the doc review. CLAUDE.md head and README status table:
Let me check install progress and read the remaining key docs:
Vitest/Playwright configs confirmed live. Now let me validate the audit findings against the codebase. Starting with the highest-priority ones:
M-05 (both defects), L-02, L-03 all CONFIRMED. Now the GST posting findings (H-01/H-02):
H-01/H-02 confirmed in code (line 508 sums all GST to the input account; AP credited `total_incl` even for RS). Let me examine the tax-code model, seeds, and F5 calculation service:
Let me look at the existing journal posting tests and the payment/allocation side to scope the H-01/H-02 fix impact:
Low blast radius on existing tests for the GST posting fix. Let me validate the remaining findings in a batch:
All install legs complete. Let me see how the trigger computes `v_changed` and validate the remaining findings:
The gap is in `audit.append_event` — it never writes `changed_fields`. Let me check the Python emission path:
H-05 root cause confirmed: `append_event`/`emit()` never write `changed_fields`. Let me validate the remaining findings (erase-block, ProfileID pin):
R2-M-04 refuted (already tested at line 430). Now let me set up the backend .env and kick off the baseline test run:
While the baseline runs, let me consult the repo skills for the audit and TDD approach:
Now let me examine the actual mobile-nav drawer code in the web app:
The P23 mobile-nav fix is intact in source. Let me check the baseline progress and examine the audit scripts:
Now let me examine the Docker backend deployment files (the explicit task):
Chromium 1208 installed. Let me start the dev servers while the pytest baseline runs:
Backend up (401 = fresh DB, expected). Now bootstrap the demo substrate and start the web server:
Both servers live. Let me check baseline progress and run the standing mobile-nav audit:
One baseline failure to investigate (likely env-related). Let me check:
Baseline run 1: 1703 passed + 1 failure — traced to a latent env coupling: `.env.example` documents "blank = unset" for `RATELIMIT_IP_META_KEY`, but `decouple` returns `''` for the blank line, so the P101 default-keying test fails on a fresh `.env` created by the sandbox skill's own documented path. This is a genuine finding for the sprint (blank→None normalization at the source). Let me run baseline run 2 + vitest:
While baselines run, let me review the Docker health check script:
Let me check the standing Docker static gates so my Docker improvements don't break them:
Baselines reproduced (backend 1703+1 env-coupled fail ×2, vitest 905/905). Let me check the two .env.example files and the serializer tolerance comment:
I now have the complete validation picture. Let me check the remaining Peppol ID reference sites, then write the remediation plan:
Before finalizing the Peppol fix, let me verify the IMDA participant ID format (the audit flagged it as Reasoned, not Verified):
The `0195:SGUEN<UEN>` format is confirmed by multiple independent sources. I now have everything validated. Let me update the todo list and write the P106 remediation plan:
Plan saved. Now executing TDD RED-first. Let me study the test fixtures first:
Now let me check the environment for WeasyPrint and find the relevant test homes for the hardening pins:
I have all the patterns. Now writing the RED test files — first the GL↔F5 reconciliation invariants (P106-A):
Now the Peppol identity tests. Let me check the mapping service signature and generator profile handling:
Now the audit changed_fields tests (P106-C) and the hardening tests (P106-D):
The emission tests need real entity rows (append_event derives org from a live row). Let me check the action vocabulary and fix the tests:
Now the hardening test file (P106-D: L-01 CSP caps, L-02 bodyless 204, L-03 PDF labels, H-04 serializer exact balance, F-0 blank key):
Let me clean up the hardening test file — the F-0 class is weak and the totals test needs a real entry:
Now the rotation soak tests (D6). Let me find the P105 session test file:
Now the Docker cloud-stack gate tests (P106-E):
Now update the p93 gate for the new bind-form contract:
Let me check the p98 gate's seed assertion that my orchestrator change will affect:
Now the RED verification — all new tests must fail against the current code:
RED captured (27 failures as designed). Let me inspect the 6 fixture errors in the mixed_book fixture:
The CHECK allows `SUPPLIER`, not `VENDOR`. Fixing all my test files:
The mixed_book fixture collides with the conftest `test_tax_codes` (same org/code/effective_from). Let me offset my inline tax codes' effective_from:
All postings need `user_id` (posted_by is NOT NULL). Adding `test_user` to the posting tests:
Clean RED: 10 assertion failures + 4 pre-green boundary pins. Now the GREEN phase — first the journal posting fix (P106-A1):
Now the tax lines section — the split posting with the RC output leg:
Now update the base_* stamping loop to reuse doc_lines (the single query):
Now the Box 13 fix in calculation_service (A2):
11/14 green. Let me debug the 3 remaining failures:
All 14 GREEN. Now the Peppol identity fixes (P106-B):
Now update the docstring reference sites to the SGUEN form:
Peppol GREEN. Now the schema v1.2.14 change (P106-C). Let me check the schema header and section structure:
Now the schema v1.2.14 changes. First the header, column, and the END footer:
Now update the `append_event` function to compute the diff, and add the idempotent upgrade block:
Now add the idempotent P106c upgrade block after the append_event comment:
Now the schema peppol comment + the changelog entry + the version pin test:
Now re-apply the schema to both live DBs and run the audit tests:
Schema v1.2.14 green. Now the hardening fixes (D1-D5):
No consumers of the old message. Now D2 — the PDF heading map:
The label change is compatible with existing pins. Now D3 — the CSP report view:
Let me check the existing CSP report test pattern to align my tests:
Let me fix the CSP tests to use the proper DRF request factory:
Now D4 (serializer exact balance) and D5 (blank key):
All hardening GREEN. Now the Docker cloud-deployment completion (P106-E). First the compose bind knob:
Now the orchestrator — the API_BASE env seam, updated help, and v2.5.0:
Now the orchestrator version bump and help text updates:
Now the health check — add the app-role posture probe + policy-count pin:
Now update the self-test's FakeContainer to answer the new probes:
Now the 02-test-db.sh policy-count echo:
Two test bugs (regex + wrong variable name in assertion). Fixing:
All Docker gates green. Now the critical blast-radius check — the full backend suite:
1744 passed, 4 failed. Let me analyze each failure:
The P95 test pinned the old (defective) Box 13 behavior. This is the exact M-01 fix — update the pin with the P106 correction note:
Now fix the rotation soak assertion (rotation already blacklists predecessors — only the final successor is outstanding):
The CSP test passes alone but fails in the full suite — the P103 "logger orphaning" class (a sibling test's dictConfig). Let me apply the repo's established remedy (capture through the module's own logger attribute):
Let me use a fresh logger (immune to any dictConfig orphaning):
Now the p91 ladder test — DEPLOYMENT.md needs the v1.2.14 row. Let me check what the test requires:
**1748 passed, 0 failed** — the full backend suite is GREEN (1704 + 44 new, with F-0 closed). Now the double-run + mechanical gates:
The earlier patch left a broken string. Let me inspect and fix directly:
Ruff clean, 44 P106 tests green. Now the mypy ratchet + mechanical make gates:
The lint-scripts errors are pre-existing on HEAD (the P102-P105 screenshot scripts). Let me fix these 4 trivial lines so all mechanical gates leave green:
All mechanical gates green (mypy ratchet even shrank to 673/823). Re-run the full suite post-format, then web gates:
tsc/eslint clean. Now restart the dev servers with the new code and run e2e:full:
The whole-file reload is a full wipe (documented behavior). Re-bootstrap the substrate and restart the web server:
While e2e runs, let me start the docs batch. First check the web server and the corpus manifest mechanism:
Update the manifest first (RED), then all surfaces (GREEN):
Corpus gate 4/4. Now update the status heads (CLAUDE, AGENTS, sandbox skill):
Now add the F-0 lesson to the sandbox skill troubleshooting section:
While e2e runs, the README P106 milestone. Let me look at the P105 milestone pattern:
e2e still running. Let me update the API guide — first check its structure:
Now the posters. Let me check their structure:
The e2e process was reaped (the documented sandbox pattern). Relaunch via the daemonizer:
e2e running properly. Now the DEPLOYMENT.md fresh-host guide. Let me review its current structure:
e2e progressing. Let me update the DEPLOYMENT.md Docker section with the cloud pair:
Now the root .env.example P106 re-verification entry:
Env sweep zero drift. Check e2e progress:
Both audits clean. Now the worklog entry and session log:
32/74 done. Let me examine the screenshot capture script convention:
The canonical surfaces include the P106 money shots (gst_f5_computed, trial_balance). Check e2e:
**e2e:full 74/74.** Now the screenshots — the canonical capture for session 233:
All 8 pixel-verified. Now rls_smoke with the final code:
rls_smoke 13/13. Now the mobile-nav live walk — the 44th consecutive Tailwind v4 verdict via agent-browser:
Logged in. Now the mobile-nav probes at 375px:
The agent-browser CLI's viewport command isn't cooperating; the repo's own Playwright probes are the sanctioned live walk. Let me run both now against the live servers:
**The FORTY-FOURTH consecutive TailwindCSS-v4 verdict: NO BUG** — the mobile nav slides with the standalone `translate` property, dialog semantics hold, Escape closes, and the probes all pass. Final vitest confirmation and browser cleanup:
All gates green. Final corpus gate check and commit preparation:
All gates green, 52 files changed. Now the two-stage commit per repo convention. First the feat commit:
Now the docs commit:
Both commits landed. Now the SSH wrapper push. Let me read the wrapper docs:
Now write the operator key (outside the repo), build the paramiko shim, and verify the key:
Key verified (same ed25519 fingerprint as previous sessions). Now the wrapper dry-run:
Dry-run clean (`26d90123..09dd0bc2`). The real push:
The push is verified: remote `main` = local HEAD `09dd0bc2`, working tree clean, operator key shredded. Final state check:
**P106 sprint complete, verified, and pushed.** Two commits on `main` (`1662856a` feat + `09dd0bc2` docs) pushed to `git@github.com:nordeim/ledgersg.git` via the SSH wrapper — remote ref verified equal to local HEAD, operator key shredded, working tree clean.

**What was done (session 233 / P106 — the GL-truth + Peppol-identity + audit-diff + cloud-completion batch):**

- **Environment**: full-wipe sandbox rebuilt through the repo's own documented path (PG 17 rootless, Redis, venv, both DBs at 35 objects/117 policies); baselines reproduced (backend 1703+1, vitest 905/905) — the single failure became the sprint's own find **F-0** (blank `RATELIMIT_IP_META_KEY` coupling, fixed at the source).
- **Audit validation**: both 2026-12-06 independent reports checked finding-by-finding — H-01/H-02/M-01/M-05, H-04/H-05 confirmed; three claims refuted with file+line evidence.
- **TDD execution** (RED 27 → GREEN): the GST GL posting split (RC both-sides + AP-net + blocked-GST-to-expense + Box 13 fix) with the standing GL↔F5 reconciliation invariant; the Peppol `0195:SGUEN<UEN>` identity + ProfileID pin; schema **v1.2.14** (append_event now computes `changed_fields`); CSP caps, bodyless 204, PDF label map, exact-balance serializer, rotation soak; the Docker cloud pair (bind knob + `LEDGERSG_API_URL` + in-container least-privilege probe).
- **Gates**: backend **1748×2** · vitest 905 · e2e:full **74/74** · **mobile-nav — 44th consecutive verdict, no TailwindCSS v4 bug** · rls_smoke 13/13 · ruff/lint/format 0 · mypy 673/823 · audits 0 · screenshots 968-975 pixel-verified.
- **Docs**: plan, session log, worklog, README (+ known-limitations), AGENTS/CLAUDE heads, manifest (badge 2727), DEPLOYMENT fresh-host re-verification + cloud path, API guide 3.40.0, both posters, sandbox skill, `.env.example`.

Key artifacts: [P106 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P106.md) · [session_233](/home/z/my-project/ledgersg/docs/session_233.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [screenshots](/home/z/my-project/ledgersg/docs/screenshots/).

**Next steps**: the forward register (apportionment, breach clock M-07, PINT-SG official artefacts + live AP round-trip, posted-header freeze) is documented in the plan's §3 for the next sprint; a Docker-equipped host can now prove the live build with `./backend_api_service_docker.sh up && smoke`.
No consumers of the old message. Now D2 — the PDF heading map:
The label change is compatible with existing pins. Now D3 — the CSP report view:
Let me check the existing CSP report test pattern to align my tests:
Let me fix the CSP tests to use the proper DRF request factory:
Now D4 (serializer exact balance) and D5 (blank key):
All hardening GREEN. Now the Docker cloud-deployment completion (P106-E). First the compose bind knob:
Now the orchestrator — the API_BASE env seam, updated help, and v2.5.0:
Now the orchestrator version bump and help text updates:
Now the health check — add the app-role posture probe + policy-count pin:
Now update the self-test's FakeContainer to answer the new probes:
Now the 02-test-db.sh policy-count echo:
Two test bugs (regex + wrong variable name in assertion). Fixing:
All Docker gates green. Now the critical blast-radius check — the full backend suite:
1744 passed, 4 failed. Let me analyze each failure:
The P95 test pinned the old (defective) Box 13 behavior. This is the exact M-01 fix — update the pin with the P106 correction note:
Now fix the rotation soak assertion (rotation already blacklists predecessors — only the final successor is outstanding):
The CSP test passes alone but fails in the full suite — the P103 "logger orphaning" class (a sibling test's dictConfig). Let me apply the repo's established remedy (capture through the module's own logger attribute):
Let me use a fresh logger (immune to any dictConfig orphaning):
Now the p91 ladder test — DEPLOYMENT.md needs the v1.2.14 row. Let me check what the test requires:
**1748 passed, 0 failed** — the full backend suite is GREEN (1704 + 44 new, with F-0 closed). Now the double-run + mechanical gates:
The earlier patch left a broken string. Let me inspect and fix directly:
Ruff clean, 44 P106 tests green. Now the mypy ratchet + mechanical make gates:
The lint-scripts errors are pre-existing on HEAD (the P102-P105 screenshot scripts). Let me fix these 4 trivial lines so all mechanical gates leave green:
All mechanical gates green (mypy ratchet even shrank to 673/823). Re-run the full suite post-format, then web gates:
tsc/eslint clean. Now restart the dev servers with the new code and run e2e:full:
The whole-file reload is a full wipe (documented behavior). Re-bootstrap the substrate and restart the web server:
While e2e runs, let me start the docs batch. First check the web server and the corpus manifest mechanism:
Update the manifest first (RED), then all surfaces (GREEN):
Corpus gate 4/4. Now update the status heads (CLAUDE, AGENTS, sandbox skill):
Now add the F-0 lesson to the sandbox skill troubleshooting section:
While e2e runs, the README P106 milestone. Let me look at the P105 milestone pattern:
e2e still running. Let me update the API guide — first check its structure:
Now the posters. Let me check their structure:
The e2e process was reaped (the documented sandbox pattern). Relaunch via the daemonizer:
e2e running properly. Now the DEPLOYMENT.md fresh-host guide. Let me review its current structure:
e2e progressing. Let me update the DEPLOYMENT.md Docker section with the cloud pair:
Now the root .env.example P106 re-verification entry:
Env sweep zero drift. Check e2e progress:
Both audits clean. Now the worklog entry and session log:
32/74 done. Let me examine the screenshot capture script convention:
The canonical surfaces include the P106 money shots (gst_f5_computed, trial_balance). Check e2e:
**e2e:full 74/74.** Now the screenshots — the canonical capture for session 233:
All 8 pixel-verified. Now rls_smoke with the final code:
rls_smoke 13/13. Now the mobile-nav live walk — the 44th consecutive Tailwind v4 verdict via agent-browser:
Logged in. Now the mobile-nav probes at 375px:
The agent-browser CLI's viewport command isn't cooperating; the repo's own Playwright probes are the sanctioned live walk. Let me run both now against the live servers:
**The FORTY-FOURTH consecutive TailwindCSS-v4 verdict: NO BUG** — the mobile nav slides with the standalone `translate` property, dialog semantics hold, Escape closes, and the probes all pass. Final vitest confirmation and browser cleanup:
All gates green. Final corpus gate check and commit preparation:
All gates green, 52 files changed. Now the two-stage commit per repo convention. First the feat commit:
Now the docs commit:
Both commits landed. Now the SSH wrapper push. Let me read the wrapper docs:
Now write the operator key (outside the repo), build the paramiko shim, and verify the key:
Key verified (same ed25519 fingerprint as previous sessions). Now the wrapper dry-run:
Dry-run clean (`26d90123..09dd0bc2`). The real push:
The push is verified: remote `main` = local HEAD `09dd0bc2`, working tree clean, operator key shredded. Final state check:
**P106 sprint complete, verified, and pushed.** Two commits on `main` (`1662856a` feat + `09dd0bc2` docs) pushed to `git@github.com:nordeim/ledgersg.git` via the SSH wrapper — remote ref verified equal to local HEAD, operator key shredded, working tree clean.

**What was done (session 233 / P106 — the GL-truth + Peppol-identity + audit-diff + cloud-completion batch):**

- **Environment**: full-wipe sandbox rebuilt through the repo's own documented path (PG 17 rootless, Redis, venv, both DBs at 35 objects/117 policies); baselines reproduced (backend 1703+1, vitest 905/905) — the single failure became the sprint's own find **F-0** (blank `RATELIMIT_IP_META_KEY` coupling, fixed at the source).
- **Audit validation**: both 2026-12-06 independent reports checked finding-by-finding — H-01/H-02/M-01/M-05, H-04/H-05 confirmed; three claims refuted with file+line evidence.
- **TDD execution** (RED 27 → GREEN): the GST GL posting split (RC both-sides + AP-net + blocked-GST-to-expense + Box 13 fix) with the standing GL↔F5 reconciliation invariant; the Peppol `0195:SGUEN<UEN>` identity + ProfileID pin; schema **v1.2.14** (append_event now computes `changed_fields`); CSP caps, bodyless 204, PDF label map, exact-balance serializer, rotation soak; the Docker cloud pair (bind knob + `LEDGERSG_API_URL` + in-container least-privilege probe).
- **Gates**: backend **1748×2** · vitest 905 · e2e:full **74/74** · **mobile-nav — 44th consecutive verdict, no TailwindCSS v4 bug** · rls_smoke 13/13 · ruff/lint/format 0 · mypy 673/823 · audits 0 · screenshots 968-975 pixel-verified.
- **Docs**: plan, session log, worklog, README (+ known-limitations), AGENTS/CLAUDE heads, manifest (badge 2727), DEPLOYMENT fresh-host re-verification + cloud path, API guide 3.40.0, both posters, sandbox skill, `.env.example`.

Key artifacts: [P106 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P106.md) · [session_233](/home/z/my-project/ledgersg/docs/session_233.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [screenshots](/home/z/my-project/ledgersg/docs/screenshots/).

**Next steps**: the forward register (apportionment, breach clock M-07, PINT-SG official artefacts + live AP round-trip, posted-header freeze) is documented in the plan's §3 for the next sprint; a Docker-equipped host can now prove the live build with `./backend_api_service_docker.sh up && smoke`.
