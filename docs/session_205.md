I'll start executing this comprehensive task. Let me first set up a TODO plan and check the local workspace state.
Workspace survived with PG/Redis/dev servers up. Checking git state and pulling the latest.
Pull brought in `session_203.md` — the transcript of my P91 session, committed by the user. HEAD is now past `642a34e0`; this session is the **P92 sprint**. Reading the new session doc and confirming the P91 state.
session_203 confirmed as the P91 transcript — fully aligned with my sprint. This is the **P92 sprint** on a surviving stack. Verifying environment survival (venv, node_modules, chromium, .env, DB state).
Full stack survived (venv, node_modules, chromium-1208, both DBs at the P91 state, backend 200, web 307). Kicking off the baseline suites in parallel.
tsc/eslint green. Running the backend static gates while suites run.
All static gates match the P91 gate. Running the mobile-nav audit + dependency audits now (translate probe deferred until suites finish — the P91 race lesson).
Mobile-nav 17/17, audits clean. Auditing the P91 surfaces + checking the unpinned root status docs for staleness.
pytest run 1 done. Checking the result + assessing the stale root status docs (AGENT_BRIEF v2.4.0 from 2026-03-15, ACCOMPLISHMENTS claiming 321 tests, BACKEND_STATUS "Phase 1 In Progress").
pytest run 1: **1409 ✓**. Checking how README/PAD reference the stale briefs (historical archive vs live surface).
**P92 headline finding confirmed**: README's Documentation Map directs coding agents to `AGENT_BRIEF.md` (v2.4.0, March 2026, "714+ tests") as live guidance. Surveying the full family of stale currency-claiming surfaces.
Current_Project_Status.md unversioned doesn't exist (only dated/archived variants — self-labeled). The finding set is now clear. Kicking off pytest run 2 + the e2e baseline, then writing the P92 plan.
Completing the audit: exact README/PAD anchor lines + the SECURITY DEFINER register sweep (seventh re-verification).
Register re-verified (7th sweep — no audit.event_log readers). All findings verified. Writing the P92 plan.
vitest **845/845 ✓**. Writing the T1 gate (RED-first).
**T1 RED 4/4** + baseline pytest ×2 complete (**1409 ✓**). Applying the GREEN fixes — the four banners first.
Now the README map rows + tree lines and the PAD tree annotations:
Still 4 failed — inspecting the actual failure details.
Same off-by-one as P91 — REPO_ROOT needs `parents[4]` (security→tests→backend→apps→repo). Fixing.
**T1 GREEN — 4/4.** Now T2 — the manifest bump (1409→1413, badge 2321) + the six surfaces.
T2 done (12 gates green). Starting the T3 docs batch — DEPLOYMENT §16 P92 entry first.
Now the CLAUDE.md header (2.90.0) and AGENTS.md P92 block.
e2e baseline **63/63 ✓** — the full P91 gate matrix reproduced. Continuing T3: the README P92 milestone row.
Now the API guide (3.26.0 + P92 addendum), posters, and runbook §8:
Now the worklog P92 entry and session_204.
session_204 written. Verifying all truth gates, then launching POST-change suites.
Static gates green POST-change. Running the env sweep and reviewing the change set while suites run.
POST-change pytest run 1: **1413 ✓**. Kicking off run 2 while waiting for vitest.
All POST-change suites green (pytest 1413 ×2, vitest 845). Now T4 — compactor + captures (736-743).
Captures **736-743 pixel-verified** (numbering matched this sprint). Running the translate probe now, then the POST-change e2e:full.
Writing the P92 report while e2e runs.
Translate **PASS** ✓, e2e at 59/63. Waiting for completion.
**e2e:full POST-change 63/63 ✓** — the full matrix is green. Final audits, then commit + push.
All green. Writing the P92 commit message and committing.
Committed `296bf8a0` on main (tree clean). Now the push — recreating the shim and materializing the key.
Pushed (`296bf8a0`). Shredding key + shim, then the keyless HTTPS verification.
The **P92 sprint is complete** — committed as `296bf8a0` to `main` and pushed to `git@github.com:nordeim/ledgersg.git`, remote ref verified via keyless HTTPS (`296bf8a0 == local HEAD`), the SSH key shredded, the shim removed, tree clean.

## What this session did

**Environment (surviving-stack re-entry)** — the whole stack came back up intact (PG 17, Redis, both dev servers, venv, node_modules, chromium-1208, both databases at the full P91 state). The `git pull` brought `session_203.md` (your committed P91 transcript). Every P91 baseline number was reproduced before any change: **pytest 1409 ×2 · vitest 845/845 · e2e:full 63/63 · tsc/eslint/ruff 0 · mypy 596/823 · p83 9/9 · env sweep zero-drift** — no live product defect.

**The audit found a genuine docs-truth defect: the stale-brief misleading-landing class.** The repo-root brief family presented March-2026 state as *current* — `AGENT_BRIEF.md` (v2.4.0: "321 tests / 94 API endpoints / 714+ tests"), `ACCOMPLISHMENTS.md` ("Frontend v0.1.2 — 321 Tests"), `apps/backend/BACKEND_STATUS.md` ("Phase 1 - Core Module (In Progress)") — while the README's Documentation Map actively directs coding agents and stakeholders to them, numbers off by thousands from the live truth. Plus the never-executed `AGENT_BRIEF_UPDATE_PLAN.md`.

**The remediation (TDD RED-first, per the [P92 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-04_P92.md))**:
- **T1**: dated ARCHIVED banners on all four files, each pointing at the live surfaces (CLAUDE.md, the README status table, `status_manifest.json`) — history preserved verbatim (mark-never-rewrite, the P64 doctrine) — plus the README map rows/tree lines and the PAD tree annotated as historical; the new standing gate `test_no_misleading_briefs_p92.py` pins **both halves** (banner + annotation), RED 4/4 proven → GREEN 4/4.
- **T2**: the corpus manifest moved again — backend **1409 → 1413**, badge **2317 → 2321** — with the six pinned surfaces in the same commit.

**Mobile navigation** — **17/17 + translate PASS, the 29th consecutive sprint with no TailwindCSS v4 bug** (the audit + e2e mobile-nav specs + the translate probe in its own sequential window). The vitest (845) and Playwright (63) suites remain configured and green; no manufactured frontend tests — the honest statement is in the plan and report.

**Docs** — [P92 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-04_P92_REPORT.md), DEPLOYMENT (§7 comment + §16 P92 entry), the sandbox runbook (§8 post-P92 numbers), CLAUDE 2.90.0, AGENTS P92 block, README P92 milestone + map annotations, API guide 3.26.0 + addendum, both posters (1413/2321/92), [worklog](/home/z/my-project/ledgersg/worklog.md), session_204, `.env.example` re-verified zero-drift, and 8 pixel-verified screenshots (736–743) in `docs/screenshots/`.

**Final gate (all POST-change, all green)**: pytest 1413P/0F/0S ×2 · vitest 845/845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596/823 · mobile-nav 17/17 · corpus/brief/schema-doc/runbook gates · p83 9/9 · npm audit 0 · pip-audit 0. The P93 register (SECURITY DEFINER read functions — still honestly unmotivated, 7th sweep; F-13 third-rail) is handed forward in all governing docs.
