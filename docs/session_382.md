I'll start by understanding the current state of the workspace and then work through this comprehensive plan.
The repo is cloned and there's already a `docker/` folder. Let me survey the documentation structure and sizes first.
This is a large, mature repo with 184+ remediation plans of history. Let me read the core docs. Given their size, I'll read the key ones directly and use subagents for parallel deep-dives.
The AGENTS.md is a huge historical log. Let me read its operational sections and key recent parts, then parallelize the deep review of other large docs with subagents.
Now let me check the sizes of the key session/plan docs to plan my reading.
The session docs reveal this is an established workflow: P184 was delivered at `d1d458b9`, and the next register heads are M-02+M-03, then M-05/M-07/M-08. This session continues the chain. Let me read the remaining key docs.
This is a continuation of an established cycle: session 380 delivered P184 (`d1d458b9`); the next register heads are **M-02+M-03** (rotation/reseal runbook + ceremony serialization). The current session continues the chain. Let me verify the remote state and read the register details.
Workspace is fresh at `c6f6a056` (remote tip). P184 is delivered. This session continues the cycle — the next register heads are **M-02+M-03**. Let me read the two 2026-12-11 audit reports to understand the register.
I now have the complete audit register picture. This session continues the cycle: **P185 = M-02 + M-03** (MFA key rotation reseal + ceremony serialization). Let me read the remaining status docs and the setup scripts, then bring up the environment (this sandbox appears fully recycled — no pg/, no bin/).
Now let me survey what survived in this sandbox and read the sandbox SKILL doc's key sections for the bring-up procedure.
Full-wipe sandbox — PG, Redis, venv, node_modules all gone. Let me read the rest of the SKILL bring-up procedure, then launch the rebuild legs in parallel.
I have the full bring-up procedure. This is a **full-wipe sandbox**. Let me launch all environment legs in parallel now (PG setup + venv + web + Redis), then do the code review work while they install.
All four environment legs are running in parallel. While they install, let me review the M-02/M-03 register-head code surfaces (the next cycle's targets) and the mandated config review.
PG is up. Let me create the roles and databases, and load the schema now.
Census 39/129 verified. Now set the app-role password (the P122 NOLOGIN note) and verify the schema version.
The P183 rung (v1.2.49) is loaded — box13 columns present. Now let me check the env legs' progress and prepare the backend .env while waiting.
Legs are progressing. While they finish, let me do the mandated code review of the M-02/M-03 surfaces (the P185 targets). First the mfa_service ceremony functions:
M-01 (P184) is confirmed landed. Now let me read the M-03 surface in webauthn_service (`_mint_challenge`, `_live_challenge`, `begin_registration`) and `begin_enrollment`'s `_live_device`:
M-03 surface confirmed: `begin_enrollment` and `_mint_challenge` lack per-user locking. Let me review the mandated configs (vitest/playwright) and the E098 boot gate (M-02's production seam):
Venv is done (Django 6.0.10). Web npm install still running, Redis still compiling. While they work, let me prepare the backend .env and run the Django framework migrate.
Migrate OK. Now start the backend dev server and bootstrap the demo substrate:
All env legs complete. The first 500 was transient — now it's the expected 401 (fresh DB, no demo user). Let me bootstrap the demo substrate:
Full stack is up: PG 17 (v1.2.49, 39/129), Redis PONG, backend :8000 with demo substrate (login 200), web :3000 (307), chromium-1208 present. Now the baseline gates. Let me find the static gate runners:
Now let me run the baseline static gates (docs-index, corpus, parity, census, runbook families) and the mobile-nav verdict:
240 static gate rows green. Now the Docker static family and the mobile-nav verdict:
Static families 240 rows + Docker 78 rows green; **mobile-nav verdict 17/17 — NO TailwindCSS v4 bug** (verdict #157 by execution on the rebuilt stack). Now the full baseline pytest (expecting 3106):
While the baseline pytest runs, let me deep-read the M-02/M-03 surfaces to complete the audit validation and prepare the P185 plan. First the webauthn finish flows and `_mint_challenge` lock status:
P184 (M-01) is fully confirmed at source. Now let me examine the M-03 begin-ceremony flows and the DDL for partial-unique constraints on the ceremony tables (to design the P185 fix):
The `webauthn_challenge` table has NO partial-unique live-row constraint per (user, kind) — that's M-03's exact finding. The TOTP side has `uq_totp_device_live` per user. Let me check the baseline pytest result:
While pytest runs, let me study the M-02 reseal surface — the existing management commands and DEPLOYMENT §12.9 rotation runbook:
Pytest is running (started 09:55, ~85s typical). Meanwhile, let me check the corpus manifest and the tail conventions for the plan:
One baseline failure — `test_pad_metric_truth_p159` (the PAD's Test Breakdown table). Let me diagnose:
The P184 corpus bump missed the Test Breakdown table rows in AGENTS.md/PAD (Backend 3094 → should be 3106, Total 4,268 → 4,426). This is a live baseline drift defect — my first fix of the cycle. Let me see the full table:
Baseline drift repaired (the P184 bump script missed the Test Breakdown table). Let me re-run the full baseline to confirm 3106 green:
While that runs, let me deep-read the remaining P185 surfaces: `_live_device` in mfa_service (its lock posture), and the webauthn `begin_passwordless`/`begin_step_up`:
I now have the full M-02/M-03 picture. Let me verify the second baseline run and check the repin script convention:
**Baseline fully green: 3106/3106, two consecutive runs** (after my PAD-drift repair). Also confirmed: vitest/playwright configs reviewed (floors unchanged — backend-only cycle). Now let me update the todos and write the P185 remediation plan. First, let me check remaining details — the session-log convention and screenshot slot formula:
All conventions confirmed. Now let me write the P185 remediation plan. The date today is 2026-12-11, and this session is 380 (session 379 was the last, per session_379.md):
The plan is saved. Now the TDD RED leg — writing the test module first. Let me check the existing MFA test idioms for fixtures:
Now I have the full test conventions. Let me write the P185 test module (TDD RED):
RED evidence captured: 8 failed / 4 passed. One test has a fixture bug (begin_login needs a live credential — should use begin_registration). Let me fix that test:
Clean RED: 7 failed / 5 passed. Let me check why the webauthn unique-violation test passed (the index shouldn't exist yet):
Good — RED for the designed reason (no index exists). Now let me execute Leg A: the schema rung v1.2.50. First the header and the index block:
Now I'll apply the schema edits — header bump, index block after the challenge table, rung at tail:
Now the rung block at the schema tail (after the P183 rung, before the changelog section header):
`NOW()` is not IMMUTABLE — can't ride an index predicate. The correct fix: make the supersede consume **all** unconsumed same-kind rows (expired rows are dead anyway — the residue doctrine), then the predicate is just `consumed_at IS NULL` (immutable-safe). Let me check whether any test pins the old supersede shape first:
The existing tests count `consumed_at=None` rows (they don't care about expiry in the supersede assertion) — so consuming ALL unconsumed same-kind rows is compatible. The index becomes `WHERE consumed_at IS NULL` (immutable-safe, no expiry predicate). Let me fix the schema:
Now fix the rung-block copy at the schema tail to match, and apply the index to both live DBs:
Index applied on both DBs. Now the repin script (p185, modeled on p183):
Repin complete (102 tokens across 34 files), suites green. Now **Leg B** — the M-03 service locks. First `begin_enrollment` in mfa_service:
The repin script touched mfa_service.py (it had version tokens). Let me re-read the section:
The repin moved the service comments in-step (the documented convention — the P183 repin did the same). Now let me re-read the begin_enrollment section and apply the lock:
Now check that `IntegrityError` is imported in mfa_service.py:
Now the webauthn side — `_mint_challenge` gains the lock and the supersede broadens to all unconsumed same-kind rows:
Now check webauthn_service's imports (transaction, IntegrityError):
Now Leg C — the reseal command. Create the management command package:
Let me remove the stray dead function at the bottom (the repo's dead-code gates would flag it):
Now run the P185 module to check the GREEN state:
11/12 GREEN. The failure row test creates two devices for one user — hitting `uq_totp_device_live`. Fix: use two users:
The CommandError propagates as its own exception class, not `SystemExit`. Let me fix the test to catch `CommandError`:
**12/12 GREEN.** Legs A+B+C complete. Now run the affected MFA/security suites to catch premise breaks:
All 208 MFA-family rows green. Now the full pytest run #1 on the remediated tree:
While that runs, let me do the §12.9 runbook rewrite (Leg C's doc half):
Now the DEPLOYMENT §13 ladder row and §16 history row. Let me find those sections:
Now I'll insert the P185 ladder row after the P183 row and the §16 history row. Let me write a script for both edits:
Still running. Meanwhile, add the §16 revision history row:
Two lint violations from my new code (the `_VE` alias in webauthn_service and an unused `seal` import in my test). Let me fix both:
Four unused imports in my test module. Let me clean them all:
My F841 fix removed `healthy` but the test body still uses it. Let me fix that reference:
All lint gates + module green (16 passed). Also need to check my earlier `import pyotp` guard mistake in webauthn_service — I removed it in the retry edit. Let me verify the ruff production gate and run the full pytest ×2 now:
While pytest runs, let me prepare the corpus bump script (modeled on p184). First check the p184 bump script's structure:
Still running. Let me write the p185 corpus bump script now:
One failure in the p158 module — likely my repin script touched its rung locator. Let me diagnose:
The schema's RS-AT literal is intact — the failure must come from my new comments introducing **unbalanced apostrophes** that break the test's literal-run regex. Let me check:
Found it — my P185 rung comment has `audit 2's` (an apostrophe inside a `--` comment). The test's regex `r"'[^']*'(?:\s*'[^']*')*"` treats it as a literal boundary, breaking the RS-AT run's parsing. Simple fix: reword without the apostrophe:
The regex-collision fixed — p158 green again. Now the full pytest ×2 (runs 3+4) with the lint fixes and comment fix in place:
While pytest ×2 runs (~2.5 min), let me check the CHANGELOG 3.99.18 entry and API guide addendum anchors:
Now let me add the P185 addendum to the API guide (before the P184 addendum) and update the version line:
Now the CHANGELOG 3.99.18 entry:
**pytest 3118/3118 ×2 measured.** Now the corpus bump script + remaining gates. Let me run the bump:
All 9 surfaces bumped (badge 4426 → 4438). Note my plan estimated 4440 with 14 rows — the module landed at 12 rows, so the badge is 4438. Let me update the plan's row-count line to match reality, then run the static gates:
Let me run the remaining lint/type gates in parallel — ruff ×3, mypy ratchet, env sweep:
All lint/type/env gates green (ruff ×3 zero, mypy ratchet 0/0, env sweep zero drift). Now rls_smoke (app-role :8001) and mobile-nav verdict:
rls_smoke 13/13 green. Now the mobile-nav verdict POST-change:
**Mobile-nav verdict #158: 17/17 — NO TailwindCSS v4 bug** (POST-change). Now vitest — stop the web dev server first (the OOM doctrine), run in foreground:
**vitest 1234/1234.** Now tsc + eslint, then restart the web dev server for the browser gates:
tsc clean, eslint 0 errors (3 pre-existing warnings — the standing state). Restart web dev server and run e2e:full:
While e2e runs (~6 min), let me write the worklog entry and session_380 log. First check the worklog convention:
Now the session_381 log (the Chinese-language narrative convention — this session continues from session_380, so the new session log is session_381):
**e2e:full 86/86** — the full gate matrix is green. Now the session screenshots (session 381, slots 2144–2151):
Screenshots landed at slots **2152–2159** (the script's session-381 formula — I had estimated 2144–2151 for "session 380" but the capture script derives from the session number 381 I passed). Let me fix the slot references in the three docs I wrote:
Now tick the plan's TODO checkboxes and update the session log's screenshot line:
Now the final gate sweep — docs-index gate with all new docs, the full static families, and a confirmation pytest run:
All gates green. Now review the changeset before committing:
Let me verify the diff scope is exactly what P185 should touch — the service diffs and a sample of the repinned files:
Repin-only diffs are clean (version tokens only — the documented convention). Now stage and commit:
Commit `6b7998c6` landed on main, working tree clean. Now the SSH-wrapper push. Let me read the procedure:
No ssh binary, no paramiko. Let me install paramiko into the venv and check for a prior shim:
**v4 is the full ssh-shim replacement** (a drop-in GIT_SSH_COMMAND binary). This is exactly what I need — the repo's wrapper v3 (in `docs/`) does the orchestration, and v4 serves as the `ssh` binary it preflights for. Let me set it up:
Key parses correctly. Now the dry-run:
The shim's shebang uses plain `python3` which lacks paramiko. Let me fix the shebang to the venv python:
The shim now authenticates — remote main is at `c6f6a056` (our base). Now the real push via the repo's wrapper:
**Push verified: remote main = `6b7998c6` == local HEAD.** Now shred the operator key and verify final state:
The push was verified by the wrapper before key destruction ("remote verified: refs/heads/main @ 6b7998c == local HEAD"); the post-shred ls-remote failure is itself proof the key is dead. Everything is complete:
The full cycle is complete and pushed. **Summary of session 381 / P185:**

**Setup & re-validation (the mandated batch):** The sandbox was fully recycled — I re-cloned the repo to `c6f6a056` (remote tip, P184 delivered), rebuilt every layer from the repo's own setup scripts (fresh PG 17 rootless cluster with both databases at the v1.2.49 rung, census 39/129 verified; Redis 7.2.5 from source; venv; web + chromium-1208; canonical demo substrate bootstrapped — login 200). Baseline gates: static families 240 rows, Docker family 78 rows, **mobile-nav verdict 17/17 — NO TailwindCSS v4 bug** (re-proven POST-change too), vitest/playwright configs reviewed (floors unchanged — backend-only cycle).

**The baseline's live find, repaired first:** the P184 corpus bump had missed the PAD's Test-Breakdown table (Backend 3094/Total 4,268 vs the manifest's 3106/4426) — caught by the repo's own `test_pad_metric_truth_p159` gate; both rows re-pinned, and my new bump script now owns both table pairs so the miss class is closed at script level.

**P185 (the register's head — audit 2's M-02 + M-03), plan in [REMEDIATION_PLAN_2026-12-11_P185.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-11_P185.md):**
- **M-03:** every begin ceremony (TOTP `begin_enrollment` + all four WebAuthn callers of `_mint_challenge`) now takes the AppUser row `FOR UPDATE` inside one `transaction.atomic()` block; schema rung **v1.2.50 INDEX-ONLY** adds the `uq_webauthn_challenge_live_kind` partial-unique backstop (predicate kept IMMUTABLE — `NOW()` can't ride an index predicate, so the supersede consumes all unconsumed same-kind rows; census holds 39/129/34)
- **M-02:** the new `manage.py mfa_reseal_devices` command (dry-run default, bounded, resumable, verify-before-write, fail-closed, zero secret logging) + the §12.9 rotation runbook rewritten around it

**TDD:** RED 7/5 at base → **12/12** after the legs. Mid-cycle catches fixed: the IMMUTABLE-predicate refusal, an apostrophe in my rung comment breaking the p158 SQL-literal regex walk, and my own lint residue.

**Full matrix (all by execution):** pytest **3118 ×2** · vitest **1234** · e2e:full **86/86** · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · env sweep zero-drift · static gates green post-bump.

**Deliverables:** [CHANGELOG 3.99.18](/home/z/my-project/ledgersg/CHANGELOG.md) · [DEPLOYMENT §12.9/§13/§16](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API guide P185 addendum](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) (3.98.0 holds — no API change) · poster + sandbox SKILL §8 aligned by the bump script (badge **4438**) · screenshots 2152–2159 pixel-verified · [worklog](/home/z/my-project/ledgersg/worklog.md) + [session_381 log](/home/z/my-project/ledgersg/docs/session_381.md).

**Pushed:** commit `6b7998c6` to main via the SSH wrapper (remote verified == HEAD, key shredded after). The backend Docker + `docker/` z-sandbox families were re-verified green by the static gates — they were already in the delivered state from prior sessions, as were the vitest/playwright suites and `.env.example` (zero drift). **Next register head: M-05** (the reminder outbox), then M-06/M-07/M-08.
