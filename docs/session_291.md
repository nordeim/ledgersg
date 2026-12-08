Repo cloned. Now let me review the core documentation files.
Let me check the latest commit and verify the state of all deliverables from the task.
All P139 deliverables are in place. Let me verify the remaining task-specific items (vitest/playwright configs, Docker files, worklog) are complete.
The entire original task is complete and pushed (`012093aa`). This continuation session follows the established engagement pattern: restore the recycled environment, verify standing gates, then execute the next prioritized sprint from the forward register. Let me read the sandbox skill for the canonical restore procedure.
I have the full restore procedure. Now let me kick off the environment restoration in parallel legs: PG (surviving data), Redis (rebuild), backend venv, web node_modules.
PG data survived but lost its empty housekeeping subdirs (the P39 shape). Let me recreate them and start PG, while kicking off the Redis/venv/npm legs in the background.
The missing nested dir is `pg_logical/snapshots`. Let me create it and restart.
PG is up. Let me verify the databases and schema state, then kick off the other restore legs in parallel.
Both databases at v1.2.33 with the §P139 rung live (129 policies, webauthn tables present). Now the parallel restore legs: Redis, backend venv, web node_modules.
Both legs are building. While they run, let me review the audit reports' forward-register findings to select the next sprint.
Now let me check the build progress and study the MFA seams for the next sprint while legs finish.
Venv leg complete with webauthn 3.0.1. While chromium downloads and Redis builds, let me study the MFA seams for the next sprint.
All restore legs are complete. Let me verify chromium version and set up the .env files + start dev servers.
Backend is up with the demo substrate alive (login 200). Now the web server.
Full stack restored. Now let me check the canonical gate commands and run the standing baselines.
While the baseline runs (~80s), let me study the login page's TOTP step and MFA card for the sprint design.
Let me check the baseline progress and study the P136 test conventions for the TOTP window handling.
Backend baseline: 2454 passed — exactly the manifest. Now launch vitest baseline in the background and study the settings knobs.
While vitest runs, let me study the MfaCard disable flow and login MFA step for the e2e design.
Vitest baseline: 987/987. Now launch the e2e:full baseline in the background while I write the P140 plan.
Let me check django-ratelimit's decorator capabilities for method scoping, and the login lockout mechanism.
The `method` parameter scopes limits to POST — the GET status stays unlimited. Let me check e2e progress and the manifest structure.
While e2e runs, let me check the doc-truth gate and CHANGELOG conventions for the docs batch.
The e2e baseline is running. While it finishes, let me write the P140 remediation plan.
Plan saved. Let me check the e2e baseline completion.
All three baselines verified (backend 2454, vitest 987, e2e 82/82). The environment is fully restored. Now executing P140 — first the RED retrofit suite. Let me study the P136 test conventions.
Now let me write the RED retrofit test suite.
Now let me write the RED totp helper vitest suite.
Now the RED vitest suite for the totp helper:
Now confirm both RED suites fail for the right reasons:
RED confirmed. Now the GREEN phase — the knobs, callables, decorators, and dev raises.
Now the ratelimits.py callables:
Now the three decorators in auth.py:
Now the development.py raises:
Three test bugs (name mangling, regex spacing, and decorator-block capture). Let me fix them:
Retrofit GREEN (9/9). Now the totp helper implementation:
Helper GREEN. Now let me study the login page's mfa step rendering details for the spec.
The login UI's `maxLength={6}` input blocks the backend's 10-char recovery-code fallback — a real gap the journey must fix to walk the full contract. Let me check the vitest conventions and make the enablement change.
Now the TDD RED for the recovery-code UI enablement — extend the login step suite first:
RED confirmed. Now the GREEN fix on the login page's totp input:
GREEN. Now let me check the recovery codes rendering for the spec, then write the mfa e2e spec.
All surfaces mapped. Now writing the mfa e2e spec:
Now restart the backend (--noreload needs a manual restart for the new decorators) and study the standalone spec-run convention:
The bootstrap ran without the pair env. Let me re-run passing the pair like the runner does:
The contaminated-pair class (the P139 lesson). Let me mint a fresh pair, bootstrap, and run once:
The disable succeeded — the failure is a strict-mode double match (both off-paragraphs match the regex). Let me scope the assertion to the unique affordance:
The mfa spec passes. Now the full gates: e2e:full in the background while I run the static gates (tsc/eslint/ruff/mypy).
Static gates all green (ruff 0, tsc 0, eslint 0, mypy 683 zero growth). Let me run the full backend suite to confirm the new count:
Backend: 2463 passed (2454+9). Let me check e2e progress and run vitest:
e2e round 1: 83/83. Now the vitest full suite:
Vitest: 997/997. All gates green. Now the mobile-nav probe (verdict #102) and the docs batch. First the manifest bump:
Mobile-nav: 17/17 — verdict #102. Now the docs batch — manifest first:
Manifest bumped. Now let me run the corpus gate to enumerate the surfaces needing updates:
Now updating the README surfaces (badge, intro, Backend Suite row, expected-output):
The Frontend Unit and E2E rows need truth updates too (not gate-pinned but status surfaces). Let me update them:
README done. Now CLAUDE.md, AGENTS.md, PAD, DEPLOYMENT surfaces:
Now the CLAUDE Frontend row, PAD row, and DEPLOYMENT surfaces:
Now AGENTS.md head, then re-run the corpus gate:
Corpus gate green. Now the CHANGELOG row:
Now the API guide 3.73.0 — the MFA trio sections + the recovery-code login note:
Now the posters:
Let me also truth-fix the stale domain stats in both posters (129 policies, 39 objects):
Now the sandbox skill §8 numbers:
Let me add this session's PG-restore lesson to the skill's recycle notes:
Docs surfaces done. Let me verify the env sweep + remaining gates:
All gates green. Now the screenshots — let me study the session-288 capture script to mirror:
Now let me write the session-290 capture script with the TOTP surfaces:
All 8 captured. Let me pixel-verify and visually check the sprint-specific surfaces:
Pixel-verified (all 99%+ non-white, content waits satisfied). Now the worklog entry:
Worklog done. Now round 2 of the verification matrix — backend + e2e re-runs:
Backend round 2: 2463 passed. Waiting for e2e round 2:
e2e round 2: 83/83 — the ×2 clean proof. Now the final placeholder sweep and commit prep:
No real placeholders. Now the commit in the house style:
Committed `a4a012fc`. Now the push via the SSH wrapper — let me read the runbook:
Now the push setup — paramiko install, key, and shim deployment:
Dry-run clean (remote at `012093aa`, fast-forward verified). Now the real push:
The P140 sprint is complete and pushed. Final verification of the remote state:
The P140 sprint is complete, committed as `a4a012fc`, pushed to `main` with remote-ref verification, and the operator key shredded.

**What this session accomplished:**

- **Environment restored from the deepest recycle yet** — PG survived only as a data directory (the nested `pg_logical/snapshots` + `pg_logical/mappings` housekeeping dirs were the trap); Redis, venv, and node_modules rebuilt from source. Baselines reproduced exactly before any change: backend **2454** · vitest **987/987** · e2e:full **82/82**.
- **P140 executed (TDD RED-first, posture-only, v1.2.33 holds):** the P136 MFA-trio ratelimit retrofit (four knobs + method-scoped decorators; the deactivate's `authenticate()` lockout bypass was the real gap), the recovery-code login enablement (the UI's `maxLength=6` physically blocked the backend's fallback — a genuine find), and the MFA e2e journey with its pyotp-pinned RFC-6238 helper.
- **Final matrix:** backend **2463 ×2** · vitest **997/997** · e2e:full **83/83 ×2** · tsc/eslint/ruff 0 · mypy zero growth · corpus gate · mobile-nav **17/17 (verdict #102: no TailwindCSS v4 bug)** · screenshots 1360–1367 pixel-verified.

Key files: [P140 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P140.md) · [session_290 log](/home/z/my-project/ledgersg/docs/session_290.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [API guide 3.73.0](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md).

The forward register's head is now the forced-reset escalation for breach-alert hits — ready whenever you want the next sprint.
