I'll continue from where the previous session left off. Let me first check the current workspace state and re-establish my bearings.
The P193 commit `c422a11b` appears to have been made. Let me check the full state — whether it was pushed, and whether session_396.md and other pending artifacts exist.
Working tree is clean and up to date with origin/main. Let me verify whether the P193 commit was actually pushed, and check the commit's full file list.
The P193 commit was already pushed, and the remote has a newer commit `28fa7966` that I need to pull. Let me update my workspace and examine the new commit.
The remote commit added `docs/session_396.md` from the repo owner. Let me read it along with session_395.md to understand the current status and what's expected.
Now I have the full picture: session_396.md documents that the P193 wave was completed, committed (`c422a11b`), and pushed with all gates green. The remote's newest commit is the owner adding that session log. Let me set up my working plan for this session.
The previous wave (P193) is fully completed and pushed. The register head is now **P194 — the auth/session wave (audit 2's H-05)**. Let me read the minuted design and the original audit finding.
I now have the full P194 design scope (7 legs: H-05 header-gated refresh split, M-2 oracle posture, M-3 TOTP cap, M-04 passwordless enumeration, M-05 forced-reset at refresh, M-08 step-up policy, M-09 WebAuthn hardening). First I need to re-establish the environment after the sandbox recycle. Let me check what survived.
The environment survived — PG 17, Redis, backend (:8000), app-role server (:8001), and web (:3000) are all running. Let me verify they're healthy and the database is at the P193 state.
Health is green. The psql/redis-cli binaries need full paths. Let me verify DB state and find the demo credentials.
Environment verified live: demo login 200, web 307→dashboard, PG trigger present, 137 policies. Now let me check the test runner entry points and kick off the baseline matrix.
All gate commands identified. Launching the baseline matrix — long runs (pytest, vitest) daemonized in background, fast gates inline:
Fast gates green: ruff ×2, mypy 0/0, tsc 0, eslint 0E/0W. Now rls_smoke (independent of the vitest server):
rls_smoke 15/15 — matches the P193 claims. While pytest/vitest run, let me read the P194-scope audit findings in detail.
I have all 7 P194-scope findings. Now let me validate them against the current codebase. First the H-05 contract surfaces:
M-05 validated at the current tree. Now the WebAuthn surfaces (M-04, M-09):
M-04 and M-09 validated at source. Let me read `begin_passwordless` fully to understand the differential:
M-04 shape fully understood. Now the M-08 step-up census surfaces:
M-2/M-3 validated. Now let me check the step-up refusal shape, the frontend step-up handling, and the bank-detail surfaces for the M-08 design:
While the baseline runs, let me check the remaining design details — the e2e passkey spec, the settings allowlist, and the webauthn remove/finish order:
Vitest baseline: **1240/1240 (151 files)** — matches P193 claims exactly. While pytest finishes, let me review the P193 plan structure to mirror it for P194:
pytest at 68%. Now let me write the P194 remediation plan following the house convention:
The P194 plan is saved. Updating my task list and starting Leg A (the H-05 header-gated split):
**pytest baseline: 3247/3247** — the pushed state is fully confirmed green. Now let me read the remaining Leg A sites:
Now let me read the logout view and check the existing WebAuthn test machinery for reuse:
Let me check how P193's health-gate tests pass headers (the pattern to copy):
I have all the patterns. Writing the Leg A RED module:
**Leg A RED measured: 7 failed / 4 passed** — exactly the designed RED (the 7 browser-shape rows fail; the API-client rows pass at base since today everyone gets the full body). Now the GREEN fix — the single-source helper:
Now wiring the four mint sites and two input gates in auth.py:
Now let me run the Leg A module to measure GREEN:
Syntax error in my webauthn edit — a missing closing parenthesis. Fixing:
Two test bugs on my side: (1) APIClient persists login cookies so the "no cookie" refresh row wasn't cookie-less; (2) the logout view requires an authenticated caller. Fixing the test module:
The service raises `common.exceptions.ValidationError` (typed seam), not SimpleJWT's TokenError. Fixing the assertion:
**Leg A GREEN: 11/11.** Now the re-aim wave — running all 12 blast-radius test files to find the consumers that break:
9 failures across 4 files — the re-aim sites. Let me examine each:
The `_login` helper in test_refresh_cookie.py needs the header flag parameter:
Only the re-aimed row reads the body refresh. Now the last file — test_auth_api.py:
**All 180 rows green across the 12 blast-radius files.** Now the frontend + e2e re-aim. First the TS types:
Now the e2e spec type declarations and the auth-provider TS types:
These mocks model the API-client envelope (legitimately carries refresh) — the parser reads only `.access`, so they pass. Let me update the stale comment and verify:
The body-refresh consumers are all covered. Running the three affected test families to close Leg A:
Lint fixed, celery test passes standalone (order flakiness — will watch in full run). **Leg A complete.** Now Leg B — the forced-reset re-check at refresh (M-05). Writing the RED module:
**Leg B RED: 3 failed / 1 passed** — exactly as designed. Now the fix in the refresh path:
The second refusal carries the P112 revoked message but a generic code. The row's intent (blacklist proof) is the message — fixing the assertion:
**Leg B GREEN: 55/55.** Now Leg C — the passwordless begin state-blindness (M-04). First the finish gate order:
The finish gates exist (P146 F-09) but run BEFORE signature verification — leaving a residual differential (garbage-signature probing reveals locked state). The audit wants enforcement "after a valid credential identifies the caller". Let me check what P146 pins before moving them:
The p146 rows pin valid-proof refusals — which hold under after-verify placement. Writing the Leg C RED module (state-blind begin + the finish placement):
RED measured: 3 failed / 6 passed as designed. But the garbage row answered `webauthn_credential_unknown` — let me check its payload shape:
Found it — my garbage row built the payload with a fresh authenticator (a different key/credential id) instead of the registered one. Fixing:
**Leg C RED confirmed: 3/9.** Now the fix — the state-blind begin + the after-proof finish gates:
Now moving the finish gates after the verification:
Four P142 rows pin the old begin-gate behavior that M-04 explicitly supersedes — re-aiming them in-step to the state-blind contract:
**Leg C GREEN: 61/61** across all WebAuthn families. Now Leg D — the guarded pre-check (M-09). Writing the RED module:
**Leg D RED: 6 failed / 2 passed** — every malformed shape escapes the typed family at base. Now the guarded pre-check:
Let me simplify the tuple indirection to direct strings:
**Leg D GREEN: 29/29.** Now Leg E — the central step-up registry + five new gates. Reading the gate plumbing surfaces:
Critical design check — the P150 grandfather window interacts with the rls_smoke PATCH row. Let me verify the enrolment gate semantics:
Writing the Leg E RED module — the registry + five gates:
**Leg E RED: 13 failed / 5 passed** — exactly the designed RED (10 gate rows + 3 registry rows). Now the implementation. First the central registry:
Now the five gates. First the passkey-removal gate (service + view):
Now the view side (pass the sid) and the org views gates:
Now the three org-view gates (deactivate, GST toggle, settings subset):
Now the conditional GST-settings gate — reading the PATCH flow:
Now the bank-details gate:
Now the MfaStepUpRequired docstring census rewrite, then run the module:
Three distinct issues: the org-detail 404 (wrong route shape), the banking models import path, and a test design error (I enrolled a passkey on the "factor-less" row). Let me check the routes and model locations:
**Leg E module GREEN: 18/18.** Now checking the standing families that call `remove_credential`:
Re-aiming the three P139 removal rows with the step-up ceremony (the P194 in-step convention):
The family run is slow — launching the full pytest suite daemonized in the background while I wire the frontend StepUpPrompt surfaces:
Now the GST-classification card and bank-account edit UI:
The settings form is profile-only (the gate never binds it). Now wiring the GST toggle in settings-client and the bank-account dialog:
Now wiring the hooks (skip-toast) and the component surfaces. First `use-organisation.ts`:
Now the settings-client component side — the GST toggle's prompt + panel:
Now the bank-account-dialog wiring:
tsc and eslint both clean. Checking the background pytest run, then adding the vitest prompt rows:
The webauthn prompt flow hits `begin`/`finish` mocks (the assertion pair), not `stepUp`. Fixing the row:
**8/8 green.** Now the e2e passkey.spec re-aim:
Leg E execution complete. Checking the mid-run pytest, then Leg F (the TOTP ladder — schema rung v1.2.54):
Writing the Leg F RED module — the TOTP escalating ladder:
**Leg F RED: 7 failed / 1 passed** — exactly as designed. Now the schema rung v1.2.54:
Now the idempotent rung block and changelog entry:
Applying the rung to both live DBs (idempotent block only):
The column is live on both DBs. Now the model field and the service escalation:
Now the service escalation — the ladder constants, `_record_wrong_code`, `_record_success`, `_gate_locked`, and the recovery reset:
The new audit action word needs vocabulary registration — let me check how the MFA lifecycle words were added:
The function extraction over-captured. Let me find append_event's true extent:
The function rider is applied on both DBs. Re-running the Leg F module:
Two fixes: the emission must key on the update's rowcount (the lock transition), and the reset row needs a strictly-later timestep code (the anti-replay rule):
The version-pin family re-aim wave (the P193 in-step convention) + the p136 audit-count row. First the p136 row:
The background midrun pytest process is polluting the shared test DB with concurrently committed rows — it's stale anyway (started mid-implementation). Killing it; the final full matrix will be the authoritative gate:
The residue persisted in the shared test DB. Let me examine the leftover rows:
The residue is from my mid-run kill (a transaction=True test's cleanup never ran). Cleaning and re-running:
The audit row passes. Now the version-pin family re-aim sweep (1.2.53 → 1.2.54):
Let me run the full version-pin family to see exactly which pins fail:
All failures are the current-header pins. Writing the in-step re-aim sweep (the P193 convention):
The p103 single-source drift gate caught the incomplete vocabulary sweep — the word must ride EVERY ladder block (the house doctrine). Fixing all sites:
All green. One design item from the plan remains — the recovery-code escape must reset the ladder (the cap's way back). Adding the fix and its row:
The draft is wrong — recovery codes are hash-only after mint. Let me check the p145 pattern and rewrite the row:
**Leg F GREEN: 15/15.** Verifying the census claims (41 tables / 137 policies / 35 triggers):
The census gates inside the passing test modules are the authority — all green. Now **Leg G — the M-2 oracle posture**. Writing the RED module:
**Leg G RED: 6 failed / 1 passed.** Now the fixes — first the claim surfaces:
Wrong file for the docstring edit — applying to the right files:
Now the API guide's P136 addendum wording:
Three fixes: case-insensitive assertions, the guide path depth, and the lock check in the no-code branch:
**All Legs A–G GREEN.** Updating the plan status and launching the full post-change matrix:
The gates caught my regressions. Fixing the ruff findings first:
Ruff clean. Now the 6 mypy regressions:
Applying the house narrowing pattern (audit_log's shape) at my five sites + the annotation:
mypy ratchet 0/0 again. Verifying the narrowed gates still pass and checking the background runs:
While the full runs continue, starting Leg H — the corpus bump script:
While the counts settle, the CHANGELOG and guide version surfaces:
The function extraction over-captured. Let me find append_event's true extent:
The function rider is applied on both DBs. Re-running the Leg F module:
Two fixes: the emission must key on the update's rowcount (the lock transition), and the reset row needs a strictly-later timestep code (the anti-replay rule):
The version-pin family re-aim wave (the P193 in-step convention) + the p136 audit-count row. First the p136 row:
The background midrun pytest process is polluting the shared test DB with concurrently committed rows — it's stale anyway (started mid-implementation). Killing it; the final full matrix will be the authoritative gate:
The residue persisted in the shared test DB. Let me examine the leftover rows:
The residue is from my mid-run kill (a transaction=True test's cleanup never ran). Cleaning and re-running:
The audit row passes. Now the version-pin family re-aim sweep (1.2.53 → 1.2.54):
Let me run the full version-pin family to see exactly which pins fail:
All failures are the current-header pins. Writing the in-step re-aim sweep (the P193 convention):
The p103 single-source drift gate caught the incomplete vocabulary sweep — the word must ride EVERY ladder block (the house doctrine). Fixing all sites:
All green. One design item from the plan remains — the recovery-code escape must reset the ladder (the cap's way back). Adding the fix and its row:
The draft is wrong — recovery codes are hash-only after mint. Let me check the p145 pattern and rewrite the row:
**Leg F GREEN: 15/15.** Verifying the census claims (41 tables / 137 policies / 35 triggers):
The census gates inside the passing test modules are the authority — all green. Now **Leg G — the M-2 oracle posture**. Writing the RED module:
**Leg G RED: 6 failed / 1 passed.** Now the fixes — first the claim surfaces:
Wrong file for the docstring edit — applying to the right files:
Now the API guide's P136 addendum wording:
Three fixes: case-insensitive assertions, the guide path depth, and the lock check in the no-code branch:
**All Legs A–G GREEN.** Updating the plan status and launching the full post-change matrix:
The gates caught my regressions. Fixing the ruff findings first:
Ruff clean. Now the 6 mypy regressions:
Applying the house narrowing pattern (audit_log's shape) at my five sites + the annotation:
mypy ratchet 0/0 again. Verifying the narrowed gates still pass and checking the background runs:
While the full runs continue, starting Leg H — the corpus bump script:
While the counts settle, the CHANGELOG and guide version surfaces:

Workspace intact with P194 legs A–G changes in the working tree (58 files, +1077/−201). Let me re-establish the plan state and check the background matrix runs.
The plan is clear — I'm at Leg H (corpus bump + docs batch), with the full post-change matrix launched in the background. The pytest/vitest processes have finished, so let me collect their results.
vitest post-change is green (**1242/1242, 151 files**), but the final pytest run has **13 failures** to triage. Let me see the full failure list and what command was run.
13 failures to triage — mostly the expected re-aim family (step-up gates on GST/passkey surfaces, the docs-ladder row for Leg H, the version pin). Let me see the actual failure reasons.
All 13 failures classify cleanly: the step-up re-aim family (p184×3, p146, p139, p8, p11, test_organisation_settings), the version/doc pins (p107, p91), the broad-except freeze (p112), a ruff bare-gate finding (p160), and the trigger-coverage row (p126). Let me work through them in order, starting with the details of p126 and p112.
p126 needs investigation — the org seed lands only 5 tax_code CREATE audit rows instead of 18+. Let me check if it failed in the midrun too, then reproduce it in isolation.
p126 fails deterministically in isolation and appeared only after the post-midrun edits — it's NOT residue. Let me read the test and find what the seed path expects.
The seed path itself is under-delivering (5 of 18 codes). Let me find the `test_tax_codes` fixture and the org seed function to see what changed.
The fixture creates exactly 5 codes — so the org-creation seed (18 codes) never ran. Let me trace the `test_organisation` fixture and the seed trigger path in the schema.
The test counts ALL tax_code CREATE rows in the DB with no org filter — this may depend on accumulated append-only audit rows. Let me check the live test DB state and understand the base-vs-final difference.
Confirmed: the shared test DB has only 1 accumulated tax_code CREATE row — the residue my cleanup wiped carried the `>= 18` count. Let me understand the deterministic in-session path: which earlier tests commit seeded orgs with the 18-code seed.
Let me check how CI prepares the test DB — that tells me whether p126's `>= 18` is deterministic in a fresh environment or depends on accumulated rows.
`pytest.mark.security = django_db(transaction=True)` — those tests COMMIT. But CI uses a fresh schema-loaded DB each run, so a fresh schema load must itself leave tax_code audit rows. Let me check the dev DB (freshly loaded from the schema this cycle) to confirm.
A fresh schema load leaves 117 tax_code CREATE audit rows — CI is always green on that fresh state. My mid-cycle cleanup wiped the shared test DB below that baseline. The correct repair is the documented fresh reload. But first let me triage the other families — the step-up re-aim rows (p8, p11, organisation_settings).
The failing p8 actor is privileged + factor-less with no grandfather stamp — the re-aim is the conftest's own P150 posture (14-day stamp). Let me check my Leg E module's ceremony pattern, then look at each failing row's actor.
Now let me read the p146 and p139 failing rows to complete the re-aim picture.
Now the p11 and test_organisation_settings rows, plus checking the sign-count/revoked check order in the assertion finish for the p139 re-aim.
All 13 failures are now fully triaged. My fix plan:
1. **p126**: reload `test_ledgersg_dev` from the schema (my mid-cycle cleanup wiped the seed audit rows below the fresh-load baseline that CI always has)
2. **p8/p11/settings rows**: stamp the actors with the P150 14-day grandfather deadline (the conftest's own posture)
3. **p184/p146/p139**: perform the step-up ceremony + pass the sid (the P194 in-step convention)
4. **p107**: re-aim the missed 1.2.53 pin → 1.2.54; **p91**: DEPLOYMENT §13 ladder row (Leg H)
5. **p112**: identify the new broad-except and narrow it; **p160**: fix the ruff finding

Let me start with the quick ones — ruff and the p112 diff.
ruff: one fixable I001 (my Leg E import block). p112: the freeze grew to 54 — let me find which of my edits added the new annotated broad-except.
The new broad except is my Leg B best-effort blacklist. Let me check the house precedent for best-effort blacklist error handling before choosing narrow vs freeze-bump.
House precedent found: the rotation's own blacklist catches only `AttributeError` (:440), and logout catches `TokenError` first. My Leg B site should narrow to `(AttributeError, TokenError)` — no broad except, freeze holds at 53. Let me apply both quick fixes.
Two remaining findings — the E501 on my Leg E signature and TC003 in my Leg A helper. Fixing both:
Leg A/B green (46). Now the p107 version pin re-aim — the sweep missed this one.
The sweep re-aimed the header pin but missed the `changelog_head` pin at line 203. Re-aiming it in-step:
Now the three grandfather-stamp re-aims. p8's `_make_limited_member` first:
Three API families green (25). Now the passkey-removal ceremony re-aims — p184 first. I'll reshape `_passkey_payload` to return the authenticator too and add the window helper.
The two registration rows still unpack the old single-value shape — fixing their call sites:
p184 green (12/12). Now p146 — checking its `_register_passkey` helper:
p146 green (7/7). Now p139 — checking the credential-revoked vs sign-count check order in the assertion finish before re-aiming that row:
The revoked check fires before the sign-count check — the p139 re-aim is safe. Checking p139's `_enroll_passkey` helper, then applying the edit:
p139 already has my `_p194_open_step_up_window` helper from the Leg E wave — the revoked-credential row was just missed. Applying the same ceremony:
All four modules green (78 passed). Now the p126 repair — reload `test_ledgersg_dev` from the schema. Let me check the local load pattern from the setup scripts:
The documented reload path is clear. Executing the fresh reload of `test_ledgersg_dev` (roles are cluster-wide so their passwords survive the DB drop):
Fresh state restored: 37 seed tax_code CREATE rows (≥ 18), 137 policies, `lock_count` present. Re-running p126 and the affected families:
p126 green. Only p91's DEPLOYMENT §13 ladder row remains — that's the Leg H docs item. Adding the v1.2.54 step now:
All 13 failures resolved. Let me collect the new-corpus count and launch the full post-change matrix in the background.
Matrix launched. While it runs, Leg H begins — first the corpus bump script (the P193 shape) and the status manifest:
I have the P193 script shape. Let me get the per-module row counts for the P194 note:
66 new rows: backend 3247 → 3313, web → 1242, e2e 86, badge 4641. Checking matrix progress, then the docs batch — starting with CHANGELOG:
The daemonized pytest/perf failed to launch — the shell's working directory reset between commands. Relaunching with absolute paths:
All three matrix runs daemonized. Now the docs batch — first the API guide's version and the surfaces needing the P194 contract updates:
Let me find where the newest addenda sit in the guide to place the P194 addendum correctly:
Placing the P194 addendum before the P193 one:
Now the version line — prepending 3.99.3:
The addendum claims the curl examples carry the header — I must make the standing refresh/logout chapters truthful. Let me find and update them:
Updating the three standing examples to carry the API-client header:
Refining the addendum's wording to be precise (not every example needs the header — only token-minting ones):
Guide done. Now the CHANGELOG 3.99.27 entry:
The CHANGELOG entry structure is clear. Let me check the matrix progress before writing the verification paragraph with real numbers:
pytest at 58%, perf done (12 passed), vitest running. While they finish — DEPLOYMENT §16's P194 history row:
Now the AGENTS.md/CLAUDE.md heads (the L-6-style drift check):
CLAUDE moved 2.140.0 → 2.141.0 at P193 — so P194: 2.142.0, and AGENTS tracks CHANGELOG: 3.99.27. Applying:
The log is stuck at the p190 module for 45+ seconds. Let me investigate — check what that module runs and whether a DB lock is held:
The pytest process is stuck computing in Python (idle-in-transaction on DB side). `test_mfa_deactivate_step_up_p190.py` was in my modified files — let me check what Leg E changed there:
CPU at 0.0% — it's in `time.sleep` (line 94, the TOTP boundary wait). Let me check the context of that wait:
The module legitimately sleeps ~30s per boundary-wait row — it's slow, not stuck. Letting it run. Meanwhile, the worklog — reading its head:
The worklog convention is clear — I'll write the P194 entry after the matrix lands. Checking progress:
While the matrix runs, the `.env.example` verification (the plan says no new knobs this wave — the ladder constants are module-level):
No new env knobs — `.env.example` verified. Now the P193 screenshot script to re-aim for session 397:
Writing the P194 screenshot script (session 397, slots 2249+):
Still in the boundary-wait module. Meanwhile, running the quick static gates (mypy + ruff tests gate + tsc + eslint):
That's the wrong mypy invocation — the house uses a ratchet. Finding the gate command:
Mypy ratchet clean. Now tsc + eslint:
tsc has 2 real errors in my Leg E passkey-card test rows (the pipe masked the exit). Let me look at those lines:
The `ApiError` arg order is `(status, message, errors, code, details)` — my rows put the code in the `errors` slot. Yet the rows passed... let me check how the card branches on the 403:
The card checks `err.code === "mfa_step_up_required"` — with my arg order that should be false. Let me re-run the module to see the true state:
The standalone run has an alias-resolution quirk (the full-suite run resolves it). But the tsc error is real regardless. Let me read the card's full catch block to understand why the rows passed:
The catch branches on `err.code` — with my arg order it shouldn't render. Let me check the test file's mock setup — maybe ApiError is aliased there:
The file's own `vi.mock` defines a 3-arg ApiError — that's why rows pass at runtime while tsc reads the REAL class. Let me check the mfa-card test's established pattern (its rows passed tsc):
The house pattern: a `stepUpRefusal()` factory casting the mocked constructor. Applying the same shape to the passkey-card test:
Still in the boundary-wait module. Meanwhile, running the quick static gates (mypy + ruff tests gate + tsc + eslint):
That's the wrong mypy invocation — the house uses a ratchet. Finding the gate command:
Mypy ratchet clean. Now tsc + eslint:
tsc has 2 real errors in my Leg E passkey-card test rows (the pipe masked the exit). Let me look at those lines:
The `ApiError` arg order is `(status, message, errors, code, details)` — my rows put the code in the `errors` slot. Yet the rows passed... let me check how the card branches on the 403:
The card checks `err.code === "mfa_step_up_required"` — with my arg order that should be false. Let me re-run the module to see the true state:
The standalone run has an alias-resolution quirk (the full-suite run resolves it). But the tsc error is real regardless. Let me read the card's full catch block to understand why the rows passed:
The catch branches on `err.code` — with my arg order it shouldn't render. Let me check the test file's mock setup — maybe ApiError is aliased there:
The file's own `vi.mock` defines a 3-arg ApiError — that's why rows pass at runtime while tsc reads the REAL class. Let me check the mfa-card test's established pattern (its rows passed tsc):
The house pattern: a `stepUpRefusal()` factory casting the mocked constructor. Applying the same shape to the passkey-card test:

I'll re-establish my bearings first — checking the workspace state, the passkey-card test file I was fixing, and whether the background matrix runs survived.
Environment survived — PG, Redis, backend :8000/:8001, web :3000 all up, with the P194 working tree intact. Let me check the background matrix runs and the passkey-card test file I was fixing.
后台矩阵运行未能跨会话边界保存（沙箱回收）。我将修复 `tsc` 错误，然后重新运行权威的完整矩阵。首先，处理 `passkey-card` 测试文件：
现在让我看看 mfa-card 测试中的成熟模式（即 `stepUpRefusal()` 工厂）：
这种内部模式是一个通过桥接 `tsc` 的强制转换工厂（该文件自带的 `vi.mock` 定义了一个 3 参数的 `ApiError`）。让我阅读 `passkey-card` 测试的开头，以便正确放置该工厂：
Now applying the house factory pattern to the passkey-card test:
工厂模式已应用。现在正在验证 tsc、eslint 和 passkey-card 模块：
所有静态门禁均已通过：tsc 0, eslint 0E/0W, passkey-card 8/8。现在让我启动权威的完整事后矩阵（在后台以守护进程方式运行 pytest 和 vitest），并在其运行期间检查 Leg H 文档项：
两个矩阵已启动。让我重新检查 `pytest` 的调用（`-x` 标志会导致在出现第一个故障时停止，从而使完整的计数丢失）并检查 `tests` 目录结构：
正在正确重新启动完整的 pytest 矩阵（无 `-x` —— 我需要最终的完整计数）：
venv 路径不对。让我来定位一下实际的 venv：
未安装 `--timeout`（非本地环境参数）。正在不使用该参数重新启动：
pytest is running (94% CPU). While the matrices run, let me check the state of the Leg H docs items — CHANGELOG, the corpus bump script, and the screenshot script:
CHANGELOG 仍然需要 3.99.27 条目。让我检查其他 Leg H 工件 —— bump 脚本、DEPLOYMENT 阶梯和截图脚本：
现在我已经掌握了 Leg H 的完整状态：DEPLOYMENT 已完成，API 指南已完成，截图脚本已存在（需要运行），但缺少 corpus bump 脚本、CHANGELOG 条目以及工作日志。让我检查一下 bump 脚本规范和 manifest：
我已经掌握了 P193 版本的结构。P194 版本需要经过验证的最终统计数据——让我先检查一下矩阵的进度：
pytest 进度为 39%。vitest 日志为空 —— 让我检查一下它的进程：
vitest 挂了，且日志为空。让我检查一下 package.json 中的 test scripts 并重新运行：
两个矩阵运行中。在它们完成的同时，让我研究一下 CHANGELOG 3.99.26 条目结构，以便起草 P194 条目：
现在，在起草 CHANGELOG 条目之前，让我先核实一下 API 指南、AGENTS 和 CLAUDE 的当前状态：
所有版本表面均已对齐（指南 3.99.3 + 附录，AGENTS 3.99.27，CLAUDE 2.142.0）。让我为剩余的 P194 关闭操作制定 TODO 计划：
在矩阵运行的同时，让我先阅读一下 P194 方案，以便起草精确对应这些分支（legs）的 CHANGELOG 条目：
我已经拿到了完整的计划。让我检查一下矩阵进度：
While the matrices run, let me verify the screenshot script and the e2e runner diff are ready:
截图脚本已准备就绪。我来验证一下 :8000 端口的后端是否正在运行已修复的代码树（而不是过时的代码树）：
两个后端服务器都以 `--noreload` 运行，且使用的是过期代码（始于 00:45/00:05；代码编辑时间为 02:15）。它们必须重启以运行修复后的代码树，然后才能进行 e2e 测试和截图。我现在来重启它们：
:8000 运行正常。我来验证 :8001 以及修复后的契约是否已上线（不使用 header 的登录应返回没有 `refresh` 键的 token）：
响应已被截断——让我精确解析一下 token keys：
The H-05 split is live on the server — the browser envelope carries `access` + `access_expires` only; the API-client header renders `refresh`. Let me verify :8001 too:
两台服务器均运行在已修复的代码树上。现在让我从实际的 diff 中收集精确的事实，以编写 CHANGELOG 条目：
我已经掌握了核心事实。让我检查一下矩阵的进度，然后起草 CHANGELOG 条目：
现在正在将 CHANGELOG 3.99.27 条目写入到 3.99.26 条目上方：
这次编辑意外删除了 3.99.26 的标题行——我新的 `new_str` 没有在末尾重新追加它。现在开始修复：
已恢复 CHANGELOG 结构。让我验证一下 version-pin 门（p107 的 changelog_head 已被重定向以期望 3.99.27）：
Schema changelog 上的引脚已经通过。让我运行文档门控系列，以确认 CHANGELOG 条目能够顺利通过：
文档审查全部通过 (57)。让我清点一下新模块的行数，以核对预期的语料库数据：
由于 parametrize 的存在，原始定义计数与扩展行数有所不同。让我精确地 collect-only：
确切地说，即 66 个新测试用例 —— 后端 3247 → 3313 已确认设计。让我检查一下矩阵进度：
vitest 在 2 个文件后意外终止（可能是与 pytest 并行运行时产生的内存压力所致）。正在降低 worker 数量后重新启动：
Vitest 正在推进。现在让我研究一下 P193 工作日志条目的结构，以便编写 P194 条目：
工作日志需要最终的矩阵编号，所以我将在这些任务完成后进行编写。同时，让我运行一下截图（任务 8）—— 两台开发服务器都运行着修复后的代码树：
已捕获全部 9 张截图。让我来验证它们是否为真实且非空白的图像：
“nonwhite”计数表明这是一个深色主题的 UI。让我抽查其中一个来视觉确认一下：
我无法在此处查看图像。让我使用仓库内置的 pixel-verify 规范来验证截图：
旧的验证脚本使用了旧的表面名称。让我写一个快速的 session-397 方差检查：
All 9 screenshots pixel-verified. Let me check the matrix progress:
pytest 运行结束：**2895 个通过** —— 但这少于预期的 3313。收集的测试数量似乎不对。让我调查一下：
完整测试树收集到了 2895 个 —— 但 P193 基准测试声称有 3247 个。两者的差异一定是由于调用方式不同导致的。让我检查一下 `Makefile` 的约定：
`make test` 是单纯的 `pytest`。让我比较一下它的收集计数：
纯 `pytest` 刚好收集到 **3313** 个 —— 这是权威的测试用例计数。我显式运行的 `pytest tests/` 漏掉了 418 行（位于 `tests/` 之外的测试文件）。让我找找它们在哪里，然后运行完整的测试用例集：
每个模块都出现了两次——让我看看完整的路径：
这次重复是真实的，并非虚假 —— 直接运行 `pytest` 会收集应用自身的 `apps/*/tests/test_*.py` 文件（418 行），外加主测试套件（2895 行）= 3313 行。这就是完整的测试矩阵形态。我运行的部分用例已全部通过；现在启动完整测试：
完整测试套件正在运行。同时，让我收集 bump 脚本所需的准确当前状态文本（P193 形状生成的结果）：
现在是用于 bump 脚本的剩余表面的确切当前字符串：
README 的前端行已陈旧（1234，P184 之前）—— P193 脚本在该处静默失效。让我检查一下 corpus-truth gate 锁定了哪些内容，以确保我的修复保持合规：
在编写脚本之前，让我先确认 CLAUDE/PAD/AGENTS 中剩余的替换对：
已确认所有配对。让我检查一下 README 中过期的 Frontend 行的具体文本，然后编写 bump 脚本：
现在正在编写 P194 corpus bump 脚本：
脚本已准备好，但我先不运行它，直到矩阵验证了总数。正在检查进度：
vitest 又挂了。我来检查一下内存情况和 OOM 追踪记录：
1.9 GiB available — 内存压力较大。我将等待 pytest 运行结束，然后单独运行 vitest。与此同时，我将重新验证 `.env.example` 是否符合代码库（这是计划的 Leg H 项目）：
`.env.example` 已对齐 — 所有配置项均已覆盖，没有新增项。正在检查矩阵进度：
在 `pytest` 运行的同时，让我针对新文件验证一下 `ruff` 门控（包括新的 `bump` 脚本，`lint-scripts` 门控已覆盖这些文件）：
脚本检查门在我的新更新脚本中发现了一个可修复的问题。让我查看并修复它：
所有验证检查均已通过。正在检查 `pytest` 进度：
仍在 p190 模块中（2021 已通过）。等待的同时，让我来更新 P194 计划的 §4 复选框：
计划已更新。让我轮询 pytest：
**pytest: 3313/3313 已通过** —— 正好是预期的计数。现在开始独立运行 vitest：
**rls_smoke: 15/15.** 现在是 mypy ratchet gate：
**mypy ratchet: 0/0.** Checking vitest progress:
vitest 在后台运行时总是终止。让我改用较长的超时时间在前台运行它：
**vitest: 1242/1242 (151 个文件)。** 现在是 e2e 全量测试环节。让我先检查一下运行器（runner）的要求：
运行器自行管理后端重启。正在以完全分离的方式启动 e2e:full：
e2e:full 正在运行且已通过。在它运行的同时，让我来执行语料库更新：
所有表面已更新 (4641)。现在重新运行固定这些表面的门控：
所有 docker 静态门在数据更新后均已通过 (62)。正在检查 e2e:full 的进度：
e2e 正在运行中（已运行 14 个 spec）。现在开始编写 worklog P194 条目：
工作日志条目已写入。正在检查 e2e:full 的进度：
23 个 spec 已通过，0 个失败。正在等待运行结果。在此期间，让我定位一下 mobile-nav spec 以查看其结论：
出现了 10 个错误 —— 让我来排查一下：
尾部的失败看起来像是运行中产生的后端可用性问题。让我检查一下 :8000：
后端已启动（由运行器于 02:58 重启）。让我等运行结束并获取失败详情：
运行结束：**72/86** —— 尾部连续有 14 个用例失败，且 teardown 登录返回了 401 错误。让我诊断一下运行器的后端重启问题：
演示登录功能正常——当前的后端没有问题。让我从日志中提取实际的失败详情：
这些运行（run）的失败详情没有记录到行缓冲日志（line-buffered log）中。决定性的测试是：现在针对已恢复的后端（restored backend）重新运行其中一个失败的 spec：
quotes 测试规范现在已经通过 —— 失败是暂时的。语料库后端日志应该能说明真实情况。让我找一下：
quotes spec 在恢复后的后端上通过了 —— 这些是瞬态故障。让我验证一下最复杂的失败 spec（无密码流程 —— P194 涉及过该路径）：
无密码规范复现了故障 —— 这是一个真实的 P194 候选回归问题。让我来获取失败详情：
UI 密码登录未跳转到 dashboard。我来从错误上下文中读取页面状态：
登录页面显示 `webauthn_required` —— 演示账号已启用 passkey 标记。让我检查一下数据库状态：
演示账户拥有一个处于活跃状态的 passkey —— 让我来看看它是什么时候创建的，以及是谁创建的：
凭据是在协调世界时 (UTC) 03:09:53 创建的 —— 这发生在我独立重新运行之后，而不是在完整测试套件运行期间。让我来确认一下时间：
测试规范头文件揭示了它 —— 密码测试规范在运行对上注册了一个 passkey。让我仔细读取一下具体的流程：
时间线解析：重新运行 1 之前，密码验证通过，添加了 passkey（残留了 03:09:53），随后失败；重新运行 2 遇到了我自己的残留问题（在共享演示中显示 `webauthn_required` —— P123 背弃）。首先，清理该残留，然后找出真实运行失败的原因：
完整运行的错误详情保存在 traces 中。让我检查一下完整运行中遗留的错误上下文：
完整运行的错误痕迹已被覆盖。让我检查运行器自身的重启标记以及完整的日志行数，然后重新运行完整的测试套件：
语料库后端从一开始就已准备就绪（符合设计），且 `spec 72` —— 即 `LOCKOUT JOURNEY` —— 在尾部的失败用例之前立即通过。让我来阅读一下那个测试：
锁定测试使用了一个临时用户（throwaway）。让我阅读一下运行器（runner）的语料库生成（corpus mint）——并检查专线（dedicated pair）是如何注册的，以及设置了什么样的登录状态（login state）：
e2e 测试运行是独立的（在 vitest 之后 16 秒开始）。让我列出全部 14 个失败用例，并分析它们的共同模式：
所有规格 73-86 均失败 —— 这是在 `password-reset` 集群（高频登录）之后出现的连续尾部。测试 `rate-limit` 理论：
没有触发速率限制（25×401，无 429）。破坏性登录返回的 401 状态码指向了 `breach-screening` 的派生逻辑。让我读取一下实际的筛选逻辑：
筛选程序仅针对电子邮件（专线专用）。剩下唯一可能的线索是：一个在运行对（run pair）上留下确认因子（confirmed factor）的测试用例（spec）—— 而重新设计的 `passkey.spec` 移除环节是主要的怀疑对象。让我检查一下当前测试用例中关于移除操作的具体代码：
passkey spec 被排除了（它的最终纯登录重新验证已通过）。让我检查一下 67-72 号 specs（password-reset cluster），看看是否有对 run pair 的操作：
passkey spec 在运行对上已顺利结束。但 teardown 的 401 错误意味着运行对依然处于异常状态 —— 让我直接查询其 DB 状态：
当前运行配对（run pair）上残留了三个未被撤销的 passkey 和一个已确认的 TOTP —— 但在 specs 40-72 期间登录是正常的。让我获取一下具体的时间戳，看看是哪个 spec 留下的：
时间线已解码：无密码规范（密码登录正常，于 03:04:19 添加了其 passkey）在Ceremony步骤中失败，导致后续所有测试失败。让我检查一下我的 P194 波次中是否修改了此规范：
passwordless.spec 本身没有改变 —— 一定是 P194 的后端/前端修改在某处导致了路径中断。让我阅读一下该 spec 文件的其余步骤：
**已找到根本原因。** `passwordless.spec` 的清理操作（步骤 5）执行了密码移除流程，但在 Leg E 的重新调整（re-aim）过程中被遗漏了——403 `step-up prompt` 导致流程挂起，passkey 保持激活状态（`OoOcZcfz_6` 未被撤销），并污染了每个后续 spec 的登录。让我检查一下是否还有其他移除点，以及 TOTP 遗留问题：
没有其他移除站点。TOTP 有一个 `revoked_at` —— mfa 规范的禁用会撤销该设备（无害的残留数据）。现在修复 —— 重新调整 `passwordless.spec` 的清理流程，添加 `step-up` 仪式（`passkey.spec` 的复制源）：
TOTP 残留已被撤销（来自 `mfa.spec` 的清除操作）——只有 `passwordless.spec` 的 `passkey` 是真正的 bug。正在进行重构：
清理完毕。先进行快速静态检查，然后在执行完整运行前，用一次性配对（throwaway pair）验证该 spec：
依然失败 —— 让我看看新的故障点：
新故障：设置页面的 passkey 卡片从未渲染。让我看看页面快照：
设置页面需要我的探测未提供的组织（substrate）——这是一次独立的运行限制，而非 spec bug。我将通过探测进行验证，随后进行清理，接着以规范的方式重新运行完整测试集：
两者均正常。正在启动重新设计的完整 e2e 测试套件（最后一个关闭网关）：
重新运行为绿色且速度很快。在它运行的同时，让我检查一下我这一轮的 e2e diff（p10/p11 的头部添加内容）：
**86 已完成，0 失败！** 让我确认一下完整的总结：
**e2e:full 86/86 通过 (6.4分钟)** —— 移动端导航 17/17，已使用 header 刷新了 teardown blacklist。正在验证新运行的 pair 残留这次是否已清理：
运行对已完全撤销——两个拆卸操作均正常工作，环境干净整洁。现在，使用实际执行结果更新工作日志和 CHANGELOG：
现在正在用最终数据更新 CHANGELOG 的 gate-proof 段落，以及计划的 checkbox：
让我验证一下 (j) 段落之后的 CHANGELOG 结构：
结构清晰。现在计划中的 §4 复选框和 Leg E 的备注（第八个站点）：
现在进行最后一轮 doc-gate 测试（所有文档编辑已提交）：
**85/85 docs gates green.** The full matrix is closed. Now the local commit — first the complete change census:
完整的普查符合波次。现在进行本地提交，并附带 P194 内部风格的提交信息：
Commit created. I spotted two typos in the message ("CORPUS/DICS", "2249-2248+2249-2257") — amending before the push:
提交 `986c7d7e` 已清理（97 个文件，+3737/−261）。现在进行推送——首先重读 SSH 包装脚本说明：
已收到指示 —— 此仓库需要 `--remote` 覆盖。让我检查一下包装器的参数和 ssh 的可用性：
默认远程仓库已经是 ledgersg ——很好。不过缺少 `ssh` 二进制文件；该技能需要一个 paramiko shim。让我阅读一下附录 A 并检查是否存在现有的 shim：
来自 P193 推送的 shim 依然存在于 `/home/z/my-project/bin/ssh`。让我验证一下它和 paramiko：
Shim + paramiko 已准备就绪。正在将操作员密钥写入一个 0600 权限的临时文件中（在仓库之外），然后进行验证：
写入操作只能在 /home/z 下进行 —— 密钥存储在仓库外部、`~/.ssh/` 下（根据规则 4）：
Key 已解析（ed25519）。现在进行 dry-run（验证身份，不更新任何引用）：
模拟运行（Dry-run）通过 — 远程分支将在 `28fa7966..986c7d7e` 处快进（fast-forward）。现在进行实际推送：
**推送已验证：`986c7d7e` 已位于 GitHub 的 main 分支。** 现在根据操作员合同粉碎操作员密钥：
一切已顺利完成。正在关闭 TODO 列表：
P194（身份验证/会话波次）已完全关闭、提交并推送。本阶段续接完成的工作如下：

**Leg H 完成（上阶段中断处）**
- **tsc 修复**：passkey-card 测试的 `ApiError` 参数结构 —— 使用 `stepUpRefusal()` 类型转换工厂（mfa-card 内部模式）；tsc 0 / eslint 0E/0W
- **完整测试矩阵执行**：pytest **3313/3313**（纯 `pytest` 内部结构 —— 应用的 `tests/` 运行遗漏了 418 个应用层级的行；66 个新的 P194 行完全符合预期计数），vitest **1242/1242**（151 个文件），ruff ×2 0，mypy ratchet 0/0，rls_smoke 15/15
- **语料库更新**（`scripts/bump_status_corpus_p194.py`，覆盖率 3313/1242/86 → **徽章 4641**），外加两个实时过时表层的修复：README 中 P183 时期的 Frontend 行（1234）以及 docker/README 中 P191 时期的 web-unit 头部（1237/150）；更新后的 gate 重新运行：49 行文档真实性测试 + 62 行 docker 静态测试，全部通过
- **e2e:full 86/86** —— 首次运行 (72/86) **捕获到了 Leg E 遗漏的第 8 个重新对齐点**：`passwordless.spec.ts` 的清理程序仍在使用旧的仅密码移除方式，导致运行对的凭据保持激活状态（数据库分析技术：未撤销的 `created_at` 时间戳），从而导致后面 14 个规范的运行失败；已使用 CDP step-up 仪式重新对齐，清理了残留，重新运行 **86/86** 且两个凭据均已撤销 —— 移动端导航结论为 **17/17，无 Tailwind v4 错误**
- **文档批次**：CHANGELOG 3.99.27，工作日志 P194 条目，指南 3.99.3，DEPLOYMENT §13/§16，海报/SKILL 数量，AGENTS/CLAUDE 头部，`.env.example` 已重新验证（所有 `config()` 参数均已覆盖），截图 **2249–2257** 像素已验证

**已交付**：在 main 分支上提交了 `986c7d7e`（97 个文件，+3737/−261），已通过 SSH 包装器推送到 `git@github.com:nordeim/ledgersg.git` 并验证远程引用，操作员密钥已销毁。前向注册现在包含 P195（F8 法定波次）和 P196（列表/UX 波次）。

如果需要，后续步骤：开始 P195 的调查，或者让所有者记录下一个会话日志，我可以直接提取。
