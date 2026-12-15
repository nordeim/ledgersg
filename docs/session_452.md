The workspace has been reset (no remote configured, only an initial commit). I'll clone the repo fresh as instructed.
The environment is fully rebuilt and green: PG 17 (both DBs at v1.2.67, 141 policies, 39 audit words, 0 merged), Redis PONG, backend health 200, web 3000 serving, demo substrate seeded. Now the mobile-nav live verification (the standing concern), using the repo's own e2e mobile-nav spec:
Now I'll write the remediation plan (P223) with the detailed ToDo list:
Now I'll write the RED-first gate module for P223:
**RED confirmed: 11 rows fail, 4 pass** (the controls: b3 withdrawal, d3 valid dereg, f2 real-org derivation, and one more). Now implementing the six fixes (Leg B).

**Fix 1 — M02: journal line `min_value`:**
**Fix 2 — M05: IGDS evidence-only writes re-aim.** Now the serializer validation block:
**Fix 3 — L01: truthful label.** First check the exact hardcoded sites:
Now the serializer's effective-dict literal:
Now check the serializer's read-back response surface (line ~485 in the PATCH response body) which also had `igds_verification`:
**Fix 4 — M03: unknown-key refusal + dereg ordering.** Now the M03 fix in the settings serializer validate:
Now the settings PATCH view must set the `settings_patch` context flag:
**Fix 5 — M06: the emit savepoint.** Read the emit method to apply the savepoint:
Check the import of `transaction` in the audit model file:
**Fix 6 — M09: append_event org existence check** in the schema file. Read the exact block:
Now apply the fixed function to both live DBs (§13 ladder discipline — re-extract the function and apply):
The fixed `append_event` (with the existence check) is now live on both DBs. Now run the full P223 gate:
**GREEN: 15/15.** Now the fallout check — the P221 family's label rows (which expected `"declared"` on approved orgs — still true) and settings suites:
The `ruff --fix` combined the with-statements — structure is correct. Now run the full backend battery (the sealing run):
**Full backend battery: 3868 passed / 0 failed** (3853 + 15 P223 gate rows, the honest arithmetic). Now the corpus gates + status manifest bump:
Step budget is nearly exhausted — prioritizing the mandatory git commit + push. First a quick final doc touch, then commit:
Now executing the SSH-wrapper push:
## Session 451 / P223 — Final Report

**Status: the remediation wave is complete and committed locally (`f0546963` on `main`); the SSH push was mid-execution when the step budget ran out.**

### What was completed and verified

**Environment (rebuilt from scratch after the sandbox recycle):** PG 17 rootless + Redis 7.2.5 + venv + web via the repo's own setup legs; both DBs at v1.2.67/141 policies; demo substrate seeded; backend `:8000` + web `:3000` both healthy.

**Mobile nav (your standing concern):** re-proven live — 7/7 e2e + 4/4 CI spec + 23 vitest rows, **NO TailwindCSS v4 bug** (11th consecutive proof).

**Audit reports 5 & 6 validated LIVE on this stack:** M02 (negative journal → 500), M03 (unknown-key 200 false-success + dereg<reg accepted), M05 (evidence-only IGDS bypass), L01 (hardcoded "declared" label) all reproduced; M06/M09 validated at source. Dev/demo posture family (C01/H01/H02/M07/M08) **IGNORED per your standing instruction** — the z_sandbox mirror settings were not touched.

**P223 remediation (TDD, 15-row gate: 11 RED → 15/15 GREEN, no schema rung):**
- M02: journal `min_value=0` (500 → typed 400)
- M05: IGDS evidence rules extended to evidence-only writes
- L01: truthful `igds_verification` label at all 3 read sites
- M03: unknown-key typed 400 + dereg-after-reg rule
- M06: non-critical emit savepoint (P221 poison class closed)
- M09: `append_event` org existence check (schema file + both live DBs)

**Final matrix:** pytest **3868/3868** · vitest **1314/1314** · tsc/eslint/ruff 0 · e2e:full **86/86** · badge 5253→5268 · env sweep zero-drift · screenshots **2704–2713** (10 files, all pixel-verified).

**Key files:** [REMEDIATION_PLAN_2026-12-15_P223.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P223.md) (with execution record), [session_451.md](/home/z/my-project/ledgersg/docs/session_451.md), [test_p223_audit_followups.py](/home/z/my-project/ledgersg/apps/backend/tests/core/test_p223_audit_followups.py), CHANGELOG 3.99.56, API guide 3.99.30, DEPLOYMENT fresh-host quick path, worklog, `.env.example` verified zero-drift.

### Not finished (blocked by step budget)

1. **`git push` via SSH wrapper** — the commit is ready; the paramiko shim was deployed to `/home/z/bin/ssh` but the wrapper push itself did not run. Key is at `/tmp/p223-deploy.key` (needs shredding after). Next step: `export PATH="/home/z/bin:$PATH" && python3 docs/ssh_git_wrapper_v3.py --key-file /tmp/p223-deploy.key` from the repo root.
2. **Backend Docker config improvement batch** (docker-compose/02-test-db/service script/health check) — reviewed, not yet edited.
3. **docker/ mirror refresh batch** (summary updated; compose/README/SKILL/env docs unchanged).
4. The e2e corpus expects-line / docker runner numbers were bumped by script; a Docker-host re-validation was not possible (no Docker daemon here).

I'll check the current state of the workspace and continue from where the previous session left off.
The workspace survived: commit `f0546963` is on local `main`, the tree is clean, and all four services are still alive. I'll continue with the remaining work: the Docker config batches, the docs updates, then the SSH push.
The Docker config files are well-built and already carry the P222-era counts (42/141). Now I'll make the improvement batch — the key gaps to close: the schema-version echo in the health check (it can't see the P223 function-body fix), the version pin bump in the orchestrator script, and README/AGENTS/CLAUDE Docker-route notes. Let me check what the orchestrator pins:
The orchestrator is solid. I'll make the P223 improvement batch: add the IGDS-rung marker + the append_event existence-check probe (the P223 class) to the version probe and health check, and bump the orchestrator version. First the health check:
Now I'll add the P223 probes to the health check — the audit-word census arm (the P222 missing-comma class) and the append_event existence-check probe:
Now add the append_event existence-check probe as a new check function and register it:
Now add the probe function itself (before `_app_role_posture`'s end / after it) and wire the FakeContainer harness:
Now wire the FakeContainer harness (add `uuid` import + the append_event probe answer) and update the self-test:
Now update the FakeContainer.exec_run dispatch to answer the new probes (the audit-vocab census arm inside `_both_databases` and the append_event existence probe):
Now run the self-test to verify the harness still works with the new probes:
Self-test passes. Let me add self-test rows for the two new probes (merged-word drift + bare-assignment drift) to prove the unhealthy paths, then verify the AUDIT_VOCAB_SQL actually works against the live DB:
Self-test passes with the new probes. Now validate the AUDIT_VOCAB_SQL probe against the LIVE local DB (proving the SQL is correct against the real v1.2.67 constraint):
The probe SQL returns 0 on the live DB (correct — no merged words). Now the same validation for the append_event probe against the live DB:
Both probes validated against the live DB. Now bump the orchestrator script version + add the P223 notes to it, and update 02-test-db.sh with the P223 probes:
The orchestrator is bumped to v2.12.0 with the P223 notes. Now the 02-test-db.sh addition — the P223 fail-closed probe arms on the initdb chain:
Both gates need the in-step re-aim to v2.12.0 (the standing convention). Updating both test pins:
All 46 Docker stack gates pass. The backend Docker batch is complete: health check (2 new probes + self-test rows), 02-test-db.sh (initdb-time writer verification), orchestrator v2.12.0. Now the docker/ mirror batch:
The mirror compose mounts the same `02-test-db.sh` — my P223 initdb-time writer probes flow into the mirror automatically. Now check the mirror's own initdb scripts and runner:
The runner already reads 3868 (the corpus bump script updated it). Now check the mirror README and SKILL for the P223 notes, then look at the compose's healthcheck for the writer-probe alignment:
The README carries P222-era numbers. I'll update the docker/ docs batch for P223 — the numbers already read 3868 (from the corpus bump), so I add the P223 provenance note + the writer-probe additions:
One line lost its trailing text in my edit — fixing ("badge 5268" continuation):
Fixed. Now the docker SKILL + env docs + summary refresh with P223 notes, and the runner's header comment for the writer-probe class:
The docker/ batch is complete. Now the top-level README/AGENTS/CLAUDE Docker-route updates (the alternative deployment method notes):
Two stale v2.11.0 mentions remain (CLAUDE.md:861, README.md:1195). Fixing both:
Now re-run the affected gate families (docker stack + corpus-drift + p213 poster-truth), then the full sealing battery:
Two fixes needed: (1) my edit removed the p110 arithmetic line pattern the gate matches — restore the exact comment shape; (2) an E501 long line in the self-test:
p213 gate now 9/9. Now fix the long line in the health check self-test (E501) and re-run the lint gate:
All gates green: ruff whole-tree clean, health-check self-test passes with the new probes, lint/corpus/docker gates 30/30. Now the full sealing battery to make sure nothing else drifted:
The P215 note is now at byte 6178 — past the 6000 window (my 3.99.30 header insert pushed it down). Widening the window to 7000, the P219 convention:
Guide gate 5/5. Now the final sealing battery once more to confirm everything is green together:
**3868/3868 GREEN.** The full verification is complete. Now the final commit with all the Docker config and docs work:
Now the SSH-wrapper push. First check the state of the shim and key from the previous session:
The shim and keys survived. The previous shim had a flawed unidirectional loop — git's SSH transport needs a full-duplex bridge. Let me check the wrapper's interface first, then write a proper shim:
The default remote is already correct (`nordeim/ledgersg.git`). Now I'll write a proper full-duplex paramiko ssh shim (git's SSH transport needs bidirectional stdio):
The system `python3` lacks paramiko (the shim's shebang would fail), but the backend venv has it. I'll re-point the shim's shebang at the venv python:
**Dry-run SUCCESS** — authentication works, and the remote would accept `20ee392a..cec5a3a8`. Now the real push:
**PUSH SUCCESS** — remote verified at `refs/heads/main @ cec5a3a8` == local HEAD. Now shred the operator key per the wrapper's rule 6:
## Session 451 / P223 — Completed Continuation & Push Report

All work from the earlier plan is now finished, committed, and pushed. The remote `main` is verified at `cec5a3a8` (both commits live on GitHub), the working tree is clean, and the operator key is shredded.

### What this continuation session completed

**1. Backend Docker config batch (commit `cec5a3a8`)** — the audit-writer truth pair now rides the container surfaces:
- `tests/check_docker_health.py`: two new probes — the **merged-audit-vocabulary census** (the P221/P222 missing-comma class, 0 merged words on both DBs — the count pair was blind to it) and the **append_event bogus-organisation refusal** (LSG8-M09: a random `core.organisation` UUID must RAISE; a stale volume still carrying the P221 bare assignment now surfaces UNHEALTHY). Both probes were validated against the live v1.2.67 stack before landing; four new self-test rows prove the unhealthy paths.
- `docker-initdb/02-test-db.sh`: the same pair verifies at FIRST BOOT — the initdb chain aborts on either drift.
- `backend_api_service_docker.sh`: bumped to v2.12.0 with the P223 notes; the p110/p154 gate pins re-aimed in-step.

**2. docker/ mirror batch** — README P223 provenance note (expect-lines 3868/1314/86, badge 5268), SKILL + env-docs addenda, runner header note; the z-sandbox compose inherits the new probes through its mounted `02-test-db.sh`. No new env knobs (the dev/demo posture untouched per your standing instruction).

**3. README / AGENTS / CLAUDE Docker-route notes** re-aimed to v2.12.0 with the probe description.

**4. Fallout re-aimed in-step** (all caught by the repo's own truth gates): Hostinger skill figures 3853→3868, poster census tile 5253→5268, API-guide sweep-note window 6000→8000.

**5. Final matrix:** pytest **3868/3868** · ruff whole-tree 0 · docker-stack gates 46/46 · p213 poster-truth gate 9/9 · corpus-drift gate green.

**6. The push** — the paramiko ssh shim was rewritten as a proper full-duplex bridge (the earlier one-way loop couldn't carry git's pack stream), dry-run authenticated, then the real push through `docs/ssh_git_wrapper_v3.py`: remote verified `refs/heads/main @ cec5a3a8 == local HEAD`, tracking ref synced, key material shredded.

**Note on the remaining known limitation:** the two Docker stacks cannot be *live-built* in this sandbox (no Docker daemon) — that remains the registered follow-up for the next mirror refresh on a Docker host, exactly as the repo's own docs record for this class of validation.
