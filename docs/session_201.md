仓库已克隆，当前处于 `main` 分支。现在我来读取关键文档。该仓库有着悠久的修复冲刺（remediation-sprint）历史（最近的 commit 提到到了 P89）。让我来阅读核心文档。
Now let me read the governing docs — AGENTS.md status block, CLAUDE.md, README.md, ledgersg_SKILL.md, session_198, P89 report, and worklog head.
I have the P89 picture. Now let me read AGENTS.md (top status + key sections), README.md, ledgersg_SKILL.md, and worklog head.
I now have the full P89 picture. This session is **session_200 / the P90 sprint**. The P90 register from prior docs: SECURITY DEFINER read functions (honestly unmotivated) + F-13 remainder (third-rail). Let me now check the environment state and read the setup/runbook docs.
PG data survives but the server is down. Let me read the sandbox-setup runbook skill (the repo's own environment doctrine) before restarting the stack.
The runbook is clear. Let me survey what survived, then start PG and kick off the long installs in parallel.
PG data + binaries survive; Redis build is gone; chromium cache holds 1200 (stale — repo pins 1.58.2/1208); venv + node_modules gone. Starting PG from surviving data now:
The classic P39 shape: `pg/data` lost empty housekeeping subdirs. Recreating them and retrying:
Recovery is progressing — auto-created WAL dirs, now missing `pg_replslot`. Creating it and retrying:
Data is intact — recovery reached end-of-recovery checkpoint. Just missing more empty dirs. Creating the full standard set:
PG is up with both databases surviving. Verifying schema state and roles:
Counts differ from expectations (dev: 45/103, test: 39). Let me inspect what's in there — P89 added §20, and the schema may include views:
Dev DB is fully intact (all domain tables incl. P89's `core.email_invitation`, plus Django framework tables in `core`). Roles survive. Now let me kick off the three long installs in parallel via the repo's daemonizer (which survives tool calls):
All three installs are daemonized. While they run, let me continue the core-docs phase — the Tailwind v4 validation report first (the mobile-nav focus the user called out):
The Tailwind v4 report documents 5 engine-level traps, all previously fixed. The mobile-nav verification is `scripts/mobile-nav-audit.js` (17/17) + `scripts/translate-probe-session53.js`. Let me check install progress and read the README status surfaces:
venv + npm done; redis still compiling. Installing matching chromium (1208) now in the background:
Both builds done. Installing Redis, creating .env files, and starting the stack:
The W001 is the documented benign warning. Starting both dev servers:
Backend up, demo login 200 — substrate survived. Starting the web dev server:
Full stack is up. Now Phase: **baseline reproduction** — daemonizing pytest (run 1) and vitest in parallel:
While the suites run, starting the **audit of recent P89 changes** — first the invitation service and members views:
Backend P89 surfaces look clean. Checking suite progress and continuing the frontend audit:
The shell is fully remediated (P12-P23 contracts all visible). Checking globals.css theme pins and the P89 register page:
**pytest run 1: 1405 passed** — matches the P89 gate. Starting pytest run 2 while vitest finishes:
**vitest: 845/845 (101 files)** — matches. Running tsc + eslint:
Found a real audit finding: **4 unused-var warnings in the P88/P89 e2e specs** (0 errors, gate passes — but it's dead-code cruft the repo's own doctrine targets). Let me inspect:
All 4 are genuine dead variables from the P89 spec edits — registered as a P90 finding. Waiting for pytest2, then running the standing probes:
**pytest ×2: 1405 passed both runs.** Now the standing probes — mobile-nav audit, translate probe, mypy ratchet, env sweep:
Full readiness gate green. Running the e2e:full baseline in the background while continuing the audit:
While e2e runs, continuing the audit sweep — npm audit + pip-audit, and checking the deferred register:
Audits green (npm 0, pip-audit 0, git tree clean). Let me sweep the recent P89 frontend surface and check ruff globally:
All audit-log references are `.emit` writers — the SECURITY DEFINER read functions remain honestly unmotivated (re-verified live). Checking e2e progress:
While the e2e runs, auditing the P89 e2e spec in full:
The spec audit found a genuine latent flaw: line 230 `find((i) => i.id)` grabs the FIRST pending invitation — not necessarily the one for this test's email (the exact failure mode the P89 session noted live). Let me check the other dead vars in members.spec.ts:
Seeing a possible duplicated `const suffix` line — verifying the actual file bytes (the P89 session documented display-mangling artifacts):
File is clean — display artifact. The 4 dead vars are confirmed real. Checking e2e progress and one more surface — the register rate limit interaction documented in P89:
Found stale doc content: DEPLOYMENT §9 says "795 vitest tests (97 files)" — the current count is 845 (101 files). Let me check what the corpus drift gate pins vs what's stale:
The drift gate pins §7 but not §9 — so that "795 vitest" line is ungated staleness. Checking e2e progress:
**e2e:full baseline: 63/63 (4.6m)** — the complete P89 gate matrix is reproduced with zero live defect. Running the last standing probe (p83):
**p83 probe: 9/9 PASS.** The audit phase is complete — full baseline reproduced, findings identified. Now let me check the README milestone table structure for the docs batch, then write the P90 remediation plan:
Before writing the plan, let me validate the F2 TDD-red path — checking the development register throttle and how the spec would behave with a decoy invitation present:
Development raises the budgets — the RED repro is safe. Now writing the P90 remediation plan (validated against the codebase this session):
Plan saved. Now executing **T1 RED-first** — seeding the decoy invitation, then running the revoked-token spec standalone to prove the latent flake:
Decoy seeded. Running the revoked-token spec standalone — expecting RED:
It passed — the own invitation sorts newest-first, so the first-row grab is coincidentally correct here. But **test 1** (invite-unregistered row) uses single-match locators — with the decoy row present it should collide under strict mode (the exact P89 live failure). Verifying:
**RED confirmed** — the exact P89-observed failure mode reproduced deterministically: `strict mode violation: getByText(/no account yet/i) resolved to 2 elements` with a leftover invitation present. The real defect class is **unscoped row assertions across the spec family**. Let me check the serializer fields before writing the fix:
Serializer exposes `email` — the fix is sound. Applying the GREEN fixes to `email-invitations.spec.ts`:
The type declaration needs the `email` field added for the new find predicate:
Now the GREEN verification — re-running both specs with the decoy still present:
**T1 GREEN — 3/3 with the decoy present** (cruft-insensitivity proven live). Cleaning up the decoy:
One leftover from the intentional RED run — withdrawing it too (the self-cleaning doctrine):
Substrate clean. Now **T2** — removing the three dead vars in members.spec.ts:
Checking that removing `memberToken` didn't orphan the `LoginResponse` interface or other usages:
Both still used elsewhere. Verifying **T2 GREEN** — eslint zero warnings:
The removed line was `ownerToken`'s only consumer in that test. Removing it too:
**eslint 0/0 + tsc 0.** Proving the removals are behavior-free — running members.spec.ts live:
members.spec 4/4. Now **T3** — the backend scaffold ruff fix:
Ruff tree-wide clean, diff purely cosmetic. Daemonizing the POST-change pytest (proof of inertness + gate run 1) while starting the docs batch:
DEPLOYMENT.md §3 already teaches the mkdir repair (P39). Let me read the intro to that block, then check the sandbox skill's §9 gap precisely:
The DEPLOYMENT.md P39 recovery is already complete — the genuine gap is the sandbox skill's destructive-only rows. Now the **T4 docs batch** — first DEPLOYMENT §9's stale count:
Now reading §16's head to add the P90 revision entry:
P90's entry goes right after the P89 entry (the established insertion point). Writing it now:
Now updating the sandbox-setup skill — the non-destructive PG recovery doctrine (the genuine gap):
Checking pytest3, then the governing headers batch:
**Post-change pytest: 1405 passed.** Updating CLAUDE.md's governing header:

The workspace was reset mid-sprint — the P90 work (uncommitted) is gone, though `pg` data survived. This is now the P90 sprint restarted on a fresh clone. Let me set up the task plan and rebuild.
PG binaries + data survive. Let me read the repo's setup script and key runbook docs to restart correctly.
Session_199 is the P89 transcript — P89 is fully pushed. This session is the **P90 sprint** (session_200), restarted from scratch on a fresh clone. Let me read the sandbox-setup runbook to rebuild the environment by the repo's own doctrine.
The runbook is clear. The previous session recovered the surviving PG data via the non-destructive path (the P39 empty-dir repair) — exactly the doctrine it planned to add to §9. Let me replicate it: recreate the lost housekeeping dirs and start PG.
Startup is in WAL recovery. Let me wait for it to complete.
Recovery ran but the end-of-recovery checkpoint hit more missing nested dirs (`pg_logical/snapshots`). Creating the full standard set and retrying:
PG is up on surviving data. Verifying both databases, then kicking off the three long installs in parallel via the repo's daemonizer:
Both databases + roles survived intact (dev: 45 tables/103 policies — P89 state; test: 39). Kicking off the three long installs in parallel via the repo's daemonizer:
While installs run, let me read the governing docs (todo #2) — AGENTS.md status block, CLAUDE.md header, README surfaces.
The P90 register is clear. Let me check install progress and read the remaining governing surfaces (CLAUDE header, README badge):
All three installs are running. Continuing the docs review — README badge/corpus surfaces and the P89 plan:
I have the complete picture. Let me check install progress:
Installs progressing. While they run, let me re-verify the P90 audit findings on this fresh clone — first the e2e spec row-scoping issue:
Finding A confirmed on the fresh clone — line 230 `find((i) => i.id)` (first-row grab) and line 130 `getByText(/no account yet/i)` (unscoped). Let me check members.spec.ts for the dead vars and similar unscoped assertions:
All findings verified. Now checking DEPLOYMENT §9's stale count and the ruff state:
The insertion point for the P90 entry is between P89's and P87's entries. Checking install progress now:
venv + Redis done. Starting Redis and checking npm status:
Redis up. npm finished — verifying and installing the matching chromium:
chromium-1208 installed. Now the .env files and both dev servers:
Backend up, demo login 200 — the substrate survived. Starting the web dev server:
Full stack up. Now baseline reproduction — daemonizing pytest run 1 + vitest in parallel:
While suites run, let me execute the static gates (tsc + eslint — safe to run concurrently) and read the repo skills catalog:
The exact P90 finding reproduced: **4 unused-var warnings (0 errors)** — plus the known `ownerToken` cascade in members.spec.ts:125 once `orgId` goes. Now the repo skills catalog (the standing ask):
The catalog confirms the relevant skills (tdd, code-review, e2e-testing-lessons, nextjs16-tailwind4 — the mobile-nav probe re-proves the Tailwind verdict at gate time). Checking suite progress:
**pytest run 1: 1405 passed** — matches the P89 gate. Daemonizing run 2 + running the backend static gates:
Ruff findings confirmed — the scaffold trio (conftest.py I001 + manage.py W293 ×2), cosmetic. Checking vitest:
Full baseline green: pytest ×2 (1405), vitest 845/845, tsc 0, mypy 596, env sweep zero-drift. Starting e2e:full baseline, then writing the P90 plan:
e2e:full baseline running. Now writing the P90 plan (todo #5). First, quick verification of the README milestone table + API guide addendum shape:
Writing the validated P90 remediation plan:
Plan saved. Checking e2e baseline progress, then executing **T1 RED-first**:
**e2e:full baseline: 63/63** — the full P89 gate matrix reproduced, zero live defect. Now executing **T1 RED-first** — seeding the decoy invitation:
Decoy seeded. Running the spec standalone — expecting RED:
**RED confirmed deterministically** — `strict mode violation: getByText(/no account yet/i) resolved to 2 elements`, the exact P89-observed failure mode. Let me verify the serializer exposes `email` before writing the fix:
Serializer exposes `email` — fix is sound. Applying the GREEN fixes:
All three edits landed. **GREEN verification** — re-running with the decoy still present:
**T1 GREEN — 3/3 with the decoy present.** Cleaning up the decoy per the substrate self-cleaning doctrine:
Decoy + a RED-run leftover both withdrawn (exactly the failed-run-leftover class the fix guards against). Re-running on the clean substrate:
T1 complete. Now **T2** — the dead-var removal in members.spec.ts:
T2 edits landed. Verifying the GREEN — eslint/tsc, then the live spec run:
**T2 GREEN** — eslint 0/0, tsc 0, spec 4/4 live. Now **T3** — the scaffold ruff fix:
**T3 GREEN — ruff tree-wide 0.** Daemonizing the POST-change pytest ×2 (inertness proof) while starting the docs batch:
Now **T4 — the docs batch**. First DEPLOYMENT §9's stale count:
Now the §16 P90 revision entry:
Now the sandbox-setup runbook §9 — the non-destructive PG recovery doctrine:
Adding the e2e row-scoping convention row too (the spec-authoring doctrine lives in this runbook):
Now the CLAUDE.md governing header. Checking the header's full extent first:
The convention is a stack of priors. Writing the P90 header update:
Now the AGENTS.md P90 status block (top-insertion convention):
Now the README P90 milestone row:
Now the API guide (3.24.0 header + P90 addendum):
Writing the P90 addendum (inserted after the P89 addendum) + the header version bump:
Now the posters. Checking their count surfaces:
Posters updated. Checking the POST-change pytest progress:
**POST-change pytest: 1405 passed** — scaffold fix inert. Daemonizing run 2, then writing the worklog + session docs + P90 report:
Worklog updated. Kicking off the POST-change vitest while running the static probes:
All probes green (mobile-nav 17/17, translate PASS, p83 9/9). Starting e2e:full POST-change + running the audits:
Audits green (npm 0, pip-audit 0 findings — only the local-package informational line). Now the .env.example verification (todo #11):
.env.example verified — zero drift (the sweep proof), all P89 keys templated. Checking suite progress:
**POST-change pytest ×2: 1405 both.** While vitest/e2e finish, reviewing the change set:
Change set is clean. Waiting for the remaining suites:
**All POST-change gates green** (vitest 845/845, e2e:full 63/63). Now the screenshots — compactor first, then the canonical pair:
Captures done — numbered **704-711** (the formula: 640 + (session−192)×8). My docs say 696-703 — fixing all references:
**All 8 screenshots pixel-verified (704-711).** Now writing the P90 report:
Now session_200.md — checking the session-log convention first:
Session log written. Final verification pass before the commit — re-running the static gates and reviewing the full diff:
All gates green. Reviewing the full change set for the commit:
The complete change set. Now the commit — checking git identity first:
Committed as `b749fb2a` on main, tree clean. Now the push via the SSH wrapper — reading the instructions first:
The wrapper's default remote is stale — needs the `--remote` override for ledgersg. Checking for an ssh binary and the shim:
paramiko installed. Materializing the key and creating the shim outside the repo:
The ssh_command pattern matches my shim's parser. Let me simplify the shim's stdio bridge with threads (more robust for the pack protocol):
**Dry-run green** — authenticated, remote untouched, `2a4f07f0..b749fb2a` staged. Executing the real push:
**Pushed and remote-verified** (`refs/heads/main @ b749fb2a == local HEAD`). Shredding the operator key per the contract:
Key shredded, shim removed, tree clean. Final remote verification via HTTPS (no key needed):
The P90 sprint is complete — all 13 todos closed, committed, and pushed. Final summary:

**Environment (the surviving-data recovery path)** — the sandbox recycled again mid-sprint; the PG data directory survived half-alive and was recovered **non-destructively** (recreate the missing empty housekeeping dirs → WAL recovery → both databases intact at the full P89 state: dev 45 tables/103 policies, test 39, zero data loss). Redis, venv, node_modules and chromium-1208 rebuilt per DEPLOYMENT §2-§11.

**The audit** — the complete P89 baseline reproduced before any change (pytest **1405 ×2** · vitest **845/845** · e2e:full **63/63** · mypy **596/823** · p83 9/9 · env sweep zero-drift). The full-sprint audit surfaced four real finds, all in test/scaffold/docs trees — zero product-code changes needed; the SECURITY DEFINER register re-verified honestly unmotivated for the fifth consecutive sprint.

**The remediation (TDD RED-first, per the [P90 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-04_P90.md))** —
- **T1 (headline)**: the e2e row-scoping defect class in `email-invitations.spec.ts` — the P89 session's own live flake, now reproduced **deterministically** with a seeded decoy (strict-mode violation), fixed with row-scoped assertions + the email-keyed invitation find; **GREEN with the decoy still present**.
- **T2/T3**: the 4 dead e2e vars removed (eslint **0/0**), the scaffold ruff drift closed (**0 tree-wide**), both proven behavior-free live.
- **T4**: DEPLOYMENT §9's stale count fixed + the §16 P90 revision; the sandbox runbook gained the non-destructive PG recovery row + the e2e row-scoping convention; CLAUDE 2.88.0 / AGENTS / README milestone / API guide 3.24.0 addendum (honest: no API-surface change) / both posters / worklog / session_200 / the [P90 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-04_P90_REPORT.md).
- **Deliverables**: 8 pixel-verified screenshots (704-711) in `docs/screenshots/`; `.env.example` re-verified zero-drift.

**The gate** — all green POST-change: pytest 1405 ×2 · vitest 845 · e2e 63/63 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596/823 · **mobile-nav 17/17 + translate — the 27th consecutive sprint with no TailwindCSS v4 bug** · corpus gate 4/4 (manifest intentionally unmoved — no suite-count change) · npm/pip audits 0.

**Pushed** as `b749fb2a` to `main` on `git@github.com:nordeim/ledgersg.git` via the SSH wrapper (dry-run first, remote ref verified `b749fb2a`, keys + shim shredded). No new branch was created. The P91 register (SECURITY DEFINER read functions + F-13 remainder) is handed forward in all governing docs.
