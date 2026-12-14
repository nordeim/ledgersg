The workspace exists with P208 already committed. Let me check the detailed state.
The state is clear: P208 is committed (HEAD `4b2a1ecf`), session_416.md and the P208 plan exist, but session_417.md is not yet created — that will be this session's log. The next wave is **P209**. Let me set up the task plan and refresh the workspace.
The pull brought in `session_417.md` (from a prior continuation) and `hostinger_vps_agent_readme.md`. Let me read the session state and key documents.
P208 已交付并推送。现在让我确认会话文件命名规范，并阅读剩余的关键文档。
P208 context is fully clear. Now let me check the environment state (sandbox likely recycled) and read the audit reports for the remaining P209 candidates.
Backend :8000 is healthy and web :3000 responds — the "DOWN" readings are just PATH issues. Let me verify PG/Redis with proper paths.
Environment survived intact (PG 17, Redis, backend :8000, web :3000). Now let me read the four audit reports to extract the remaining findings for P209.
Let me extract the specific P209 candidate findings from the reports via targeted search.
Now let me re-anchor the operational contract by reading AGENTS.md fully.
AGENTS.md 是 PAD（架构文档）。让我提取我需要的操作命令和关键部分。
Both configs exist and are mature. Now let me verify the venv and launch the baseline test matrix in the background while auditing.
收集到 3676 个测试 —— 与 P208 基准完全匹配。我先在后台启动完整基准矩阵，同时进行审计。
Baseline is running. Now let me audit the F-08/R9-L1 envelope surface — the P209 head candidate.
The exception handler surface is clear. Let me now validate the other P209 candidates: R9-L2 (lock cap), R9-L8 (dashboard threshold), and how the web client parses errors.
现在让我来测量信封（envelope）统一的波及范围——即有多少后端测试断言了 DRF 字段错误结构。
让我检查一下 R9-L8 的波及影响范围（web client 仪表盘字段消耗）以及基准测试的进展。
The dashboard trio is clear. Now let me precisely measure the serializer-envelope blast radius before scoping the wave.
基准测试进展顺利。现在让我来验证 404-handler 接口、运营商解锁预设以及网页端的 step-up 接口。
The command precedent is clear. Now let me check the web step-up surface (F-12) and the e2e mobile-nav spec.
The web step-up already threads scope (P202 closed F-12's client half). Let me read the success-envelope shape in common/views.py to design the unified envelope correctly.
The design is now clear. Let me check e2e error-shape asserts, then read the mobile-nav spec contract and the Tailwind v4 verdict reference.
Context is complete. Let me validate the remaining design surfaces: testing settings DEBUG, the device-lock model fields, and the reporting view layer.
Baseline complete: **3676/3676** — the P208 matrix reproduced. Let me finish the blast-radius measurements for the plan.
所有设计层面均已验证。让我检查一下针对 envelope unification 的 API 指南文档更新范围，然后编写 P209 计划。
The guide is narrative-typed-envelope style — the docs sweep is an addendum, not a rewrite. Now I'll write the P209 remediation plan.
Plan saved. Now TDD execution — Leg A RED first. Let me study the test conventions from a recent module.
现在让我来验证 Leg C/D 的测试表面：报告 URL 和 TOTP 测试模式。
Let me read the web's exact field-error extractor and the AuditEventLog.emit signature before writing the RED modules.
Now let me look at a P208 test module's imports/structure to match conventions exactly.
Now writing the four RED modules. Leg A first:
Now Leg B's RED module — the envelope unification:
Wait — I need to check whether the register rate limit is active in the testing profile before relying on that endpoint.
Rate limits are off in testing — safe. Now Leg C's RED module (the operator unlock):
Let me clean up the last test and tighten the typing (the mypy tests pin requires it):
Now Leg D's RED module — the dashboard threshold rename:
The file was never created (parent dir missing). Writing it to tests/integration/ instead (the reporting-surface convention):
Now let me measure the full RED across the four modules:
**Full RED measured: 23F / 6P.** Let me see the per-module breakdown:
RED ledger confirmed: A=7F/1P, B=7F/2P, C=5F/2P, D=4F/1P. Now GREEN — Leg A first (the handlers in config/urls.py):
现在开始 Leg B — 信封包装。但首先，让我检查一下登录失败路径（一个高流量访问的接口）：
The login failure is already a typed envelope (unchanged). Now implementing the Leg B wrap in common/exceptions.py:
Leg B core is in. Now Leg C — the operator unlock command:
Now Leg D — the renames:
All four GREEN cores are in. Running the modules to verify:
Still failing broadly — something systemic. Let me see the actual traceback:
The `HttpRequest` annotation is evaluated at runtime — config/urls.py lacks future annotations. Quick fix:
24/29 passing now. Two remaining groups — let me inspect the unlock failure root cause:
The transaction gets poisoned somewhere inside the command. Let me instrument decisively:
All steps pass in isolation. Let me see the actual call frames in the failing test:
The test's own refresh fails after the command returns — the poison is inside the command yet unraised. Let me probe the command call itself:
The command succeeded but the transaction was poisoned — a swallowed SQL error inside `emit`. Let me read emit's internals:
`emit` is fail-open by design — a swallowed SQL failure poisons the transaction. The probe passed though, so let me bisect inside the command itself:
`emit` returned None — it's been silently failing all along (fail-open). Let me read the append_event function body to find the constraint:
**Root cause**: `('core','totp_device')` isn't whitelisted in `audit.append_event` — the org can't derive from a user-scoped row. The honest fix: the auth shape (`app_user` + the action vocabulary) needs a new action word — a FUNCTION-only schema rung (the P134/P207 precedent). Let me check the test DB mechanics first:
`--reuse-db` — the rung applied via psql holds. Now the FUNCTION-only rung v1.2.63. Let me find the version pins and changelog conventions:
Now the schema rung — let me edit the action whitelist in `audit.append_event`:
所有站点已映射完毕。现在开始 schema v1.2.63 的修改工作：
Now fix the command's emit to the auth shape:
Now apply the rung to both live DBs. Extract the function block and constraint rider:
The function created; the COMMENT slice was truncated. Let me verify the state and run just the constraint rider:
The ALTERs were swallowed by the unterminated comment. Let me clean the junk rows, verify the function word, and run the constraint alone:
The function is updated in both DBs. Now the constraint rider alone:
Rung applied. Verify the census holds (42/141), then re-run Leg C:
Census holds 42/141. Now re-run all four modules:
27/29. Two test-side fixes needed — `/api/v1/` is a valid route (my parametrization error), and the revoked-device row should report honestly (exit 0):
**All four legs GREEN: 28/28.** Now the fallout sweep. First the version-pin sweep v1.2.62 → v1.2.63:
~45 assertion pins across the corpus. Let me sweep them to v1.2.63 (assert lines only, narratives stay):
36 files swept. Spot-checking one, then launching the full fallout matrix:
The sweep is right. The comment ladders also need the P209 line (the convention):
现在启动完整矩阵，以一次性统计 envelope fallout：
在运行该任务的同时，进行 Web 端的清扫工作 —— api-client 错误解析及仪表盘重命名：
Now the dashboard rename web sweep:
Web sweep done. Now update the vitest api-client-errors rows for the unified envelope:
在等待其运行的同时，并行运行针对 `web` 的 `vitest` 目标测试：
tsc clean, targeted tests 14/14. Checking fallout progress:
**Fallout: 15 failed / 3689 passed** — a remarkably contained fallout. Let me see all 15:
The fallout set is exactly 15 rows — the sweep is contained. Let me examine each:
All bodies mapped. Now the in-step sweep across the 7 files:
All swept. Now the action-list single-source gate — let me see its exact contract:
The word must be in EVERY CHECK list. Sweeping the older re-add blocks:
10 mentions now. Next: the lint-gate failures — run ruff on the new files:
The fixes are mechanical — run ruff --fix:
The aliased mid-file import causes E402 per line. Cleanest fix — move it to the top with the other rest_framework imports:
Now the DEPLOYMENT §13 ladder gate:
Now re-run the 15 fallout rows:
My swept lines exceed the 100-char limit. Let me find and shorten them:
Bare gate clean. Re-run the lint-gate module:
15 行已清理完毕。现在进行静态门控检测——对新产品进行 `mypy`，并运行 `ruff`：
All clean. Launching the definitive full matrix, plus the mypy product ratchet in parallel:
While the matrices run, the docs batch — starting with CHANGELOG:
CHANGELOG done. Now the API guide — version bump + P209 addendum:
Now the P209 Addendum section in the guide:
Now check the running matrices and the guide doc-test:
Product mypy 0/0. Now the tests-tree pin:
**Tests pin holds at 3441** — new modules contribute zero. Checking the other matrices:
vitest/eslint died at launch. Relaunching properly:
While they run, the docs batch — the corpus bump script next:
Now the DEPLOYMENT.md updates — the §12 MFA runbook recovery path and the §16 row:
Now the §16 revision-history row for P209:
vitest 1314/1314, eslint clean. The definitive matrix has 2 failures — let me see them:
The regex is broken by apostrophes in my new SQL comments ("report 2's"). Let me find and fix them:
p158 fixed (the apostrophes in SQL comments shifted the literal-run regex). Launching the final definitive matrix while continuing the docs batch:
Now the corpus bump script with the measured counts (3704/1314/86):
The badge is 5104 (not 5102 — I wrote it before the vitest count landed). Fixing the two docs:
While the matrix runs — the .env.example zero-drift gate:
Zero drift confirmed. Now the docker family — find the version pins and counts to sweep:
No pins to sweep in the backend docker family. Verify its gates still pass:
Docker gates 39/39. Now the sandbox SKILL's lessons section:
One corpus-drift failure. Let me see the exact mismatch:
Corpus gate green. Final full matrix as the definitive proof (background), then restart the backend daemon for e2e:
Backend restarted on the remediated tree. Let me live-verify the P209 surfaces:
The envelope legs are live (401/405 ✓). The HTML 404 on the dev daemon is the R9-H2 DEBUG=True rider — Leg A fires only with DEBUG=False (the production/testing posture, proven in the matrix). Let me verify the serializer envelope live:
The unified envelope is live. Now the e2e:full run and the rls_smoke — let me find their runners:
rls_smoke 17/17. Launching the canonical e2e:full:
While e2e runs, the screenshots. Check the current numbering and take the mobile-nav pair + desktop:
The screenshots: capture login, dashboard (with the renamed field), the mobile-nav pair at 375px, and the unified-envelope error proof:
Screenshots captured. Verifying the key ones visually:
The mobile pair is byte-identical — the drawer didn't open. Let me check the actual toggle's selector:
The pair differs now — the drawer opened. Let me fix the script to repo-relative paths and check e2e progress:
The script lives in the sandbox scripts dir (not the repo) — fine. While e2e finishes, write the worklog entry:
I accidentally replaced the whole worklog — restoring the history and prepending my entry:
Worklog restored with the new entry. Now the session log:
**Both final gates green: pytest 3704/3704 · e2e:full 86/86.** The ruff scripts gate + the plan checklist:
Plan complete. Final review of the change set before commit:
The set is complete (82 files). Final sanity: check the author config and commit:
The wave commits use the nordeim identity. Committing:
P209 已提交 (`be1a0feb`)。现在通过 SSH 包装器进行推送——准备密钥和 shim：
The push succeeded and the key was shredded. Independent remote verification:
Remote verified. Shredding my key file per the convention:
All gates green and pushed. Final TODO update:
P209 波次——信封统一波次——已完全交付并推送。以下是总结：

## 已交付（commit `be1a0feb`，已推送到 `main` 分支，远程验证）

**这四个维度**（采用 TDD 优先，完整 RED（红灯）测量为 23F/6P）：
- **Leg A — JSON 404/500 处理程序**：现在每个未知的 `/api/` 子路由和格式错误的 UUID 路径都会返回类型化的信封，而不是 Django 的 HTML（R9-L1 的生产端；根据指令，z_sandbox 的 DEBUG 页面保持不变）。
- **Leg B — 信封统一化 (F-08)**：现在每个 DRF 序列化器 400 错误和仅包含详细信息的 401/403/404/405/parse/throttle 格式都使用统一的 `{"error":{code,message,details}}` 契约，字段错误位于 `details.field_errors` 下，消息具有 Web 兼容性（toast UX 完全一致）。实际影响范围通过矩阵精确测量为 15 个故障——所有问题已在对应步骤中修复。
- **Leg C — 锁定容量操作员解锁 (R9-L2)**：`mfa_unlock_totp_device` 命令（重新密封前置条件：试运行默认，`--commit`，已审计的 `MFA_DEVICE_OPERATOR_UNLOCK` 行）+ 架构层级 **v1.2.63**（函数 + 约束修改，总数保持在 42/141）+ 恢复手册。
- **Leg D — 仪表板重命名 (R9-L8)**：`gst_threshold_amount` → `current_turnover`；alerts 键对应的双胞胎 → `gst_threshold_limit`；Web 扫描已完成。

**矩阵全部通过**：pytest **3704/3704** · vitest **1314/1314** · e2e:full **86/86**（其中 mobile-nav 为 17/17——Tailwind v4 结论已重新验证，无 bug）· mypy 0/0 + 测试锁定 3441 · tsc/eslint/ruff 为 0 · rls_smoke 17/17 · 徽章 5104。

**文档**：已交付 CHANGELOG 3.99.42、API 指南 3.99.16（统一信封契约 + 解锁手册）、DEPLOYMENT §7/§12.9/§13/§16、海报、sandbox SKILL 课程、docker 系列附录、截图 2339–2343、worklog、session_418。

交付物：[P209 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P209.md) · [session_418.md](/home/z/my-project/ledgersg/docs/session_418.md) · [CHANGELOG.md](/home/z/my-project/ledgersg/CHANGELOG.md)。

前瞻性登记：R9-L6（ACRA 有条件）、F-09（所有者的 SMTP）、以及 R9-M2(a)（所有者策略）是仅存的行——所有来自 2026-12-13 的可操作代码级审计行现已全部关闭。下一波建议进行新的审计，或者由您决定任何所有者侧的决策。
