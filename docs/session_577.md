Let me start reviewing the core documentation files.
Now I understand the current state: P284 wave completed (archive completeness). Session 575 is the latest handoff. Let me delegate core-docs review to subagents while I read the new audit reports myself.
Excellent context. Now let me read the 6 new independent audit reports — the key input for this remediation wave.
The reports are large. Let me extract the key findings systematically.
Let me extract the detailed findings from each report.
The audit reports are extensive. Let me start the environment setup (long-running) while I continue analyzing. First, let me check the setup scripts.
Comprehensive findings matrix obtained. Let me check environment setup progress and validate key findings against the codebase.
The background jobs failed due to cwd issues. Let me re-run them properly with absolute paths.
PostgreSQL is ready. Redis is building. Let me start the venv setup and check the sandbox SKILL for the DB init steps.
Let me check setup progress and initialize the databases.
While setup runs, let me validate the critical audit findings against the codebase. Starting with the build-breaking test defect.
已确认：测试使用了 `organisationId`，但组件需要 `orgId` + `onClose`。让我验证一下其他关键发现。
Confirmed. Let me validate the remaining findings in parallel.
Vitest and Playwright configs already exist. Let me check the CI workflow and the mobile nav spec.
Schema still loading. Let me continue validating findings while checking setup progress.
All key findings validated. Let me check the mobile nav component and setup progress.
The schema load failed silently. Let me re-run it properly.
Dev DB loaded (48/157 census confirmed). Let me prepare .env files while the test DB loads.
Web and venv setups complete. Let me verify the backend works and check the test DB.
Both DBs loaded. Let me check Redis and run a quick pytest smoke test.
Environment verified. Let me start the full baseline pytest in the background and verify the tsc defect.
tsc defect CONFIRMED (TS2322 at line 148). Let me check the docker folder state — the user's instructions reference files that may already exist.
All docker files already exist — the user's standing instructions cover updating them. Let me check baseline progress and write the remediation plan.
Let me check how the census counts are pinned in tests, to understand the schema-rung blast radius.
Now I have the full picture. Let me write the P285 remediation plan following the repo's conventions.
Plan written. Let me validate the remaining plan details against the codebase before executing.
All validations complete. Let me check baseline progress and begin executing Wave A.
Now let me implement Wave A. First A1 — the build-gate fix (TDD: the RED state is the current tsc failure I already reproduced):
Now let me look at the CoveragePosition type and the dialog to implement A2 and A3:
Now let me write the RED tests for A2/A3 (TDD), appending to the P281 test lane:
RED confirmed for A2. But A3 passed spuriously (date collision with row-mixed's deadline). Let me fix the test to use a unique date.
RED confirmed for A2 + A3. Now implementing GREEN in coverage-dialog.tsx:
I need to fix the JSX syntax — a comment can't be the first child of a ternary branch:
Now add `effective_deadline` to the CoveragePosition row type:
A3 green. Let me debug the A2 failure:
The regex doesn't match "document(s)". Let me fix the test matcher:
Wave A core complete — 7/7 tests + tsc exit 0. Now A4 (Save button) — let me check the settings card:
A4 done. Now let me check the DialogTitle warnings (A5) by running the affected test files:
The window rejection does NOT reproduce (confirming R5/R6). The DialogTitle warning reproduces. Let me find its source:
Four dialogs lack DialogTitle. Let me fix all four with sr-only titles (A5):
Wave A complete (157 banking tests pass, no warnings). Now Wave B — the Peppol engine. Let me check baseline and start B1:
Now let me write the B1 RED test file:
RED confirmed. Implementing the B1 fix:
B1 GREEN. Let me check baseline status (running concurrently could interfere):
Baseline at 78%, no failures. Let me write the remaining Wave B tests while it finishes. First, reading the code under test:
Now I have the conventions. Let me write the B2 test (totals honesty):
14 baseline failures — mostly grant-related (my §3 blanket grant was too broad) + corpus pins (expected — my new P285 plan file changed "latest plan"). Let me check the canonical grants script:
My blanket grant broke the least-privilege posture. The schema file itself contains all REVOKEs. Let me reload the test DB and re-apply the full REVOKE set on dev:
Direct DB shows correct privileges. Let me re-run the single failing test:
The test reads the DEV DB, and my grep missed multi-line REVOKEs. Let me fix the dev DB properly:
The ratchet shows +1 drift. Let me check if my new test files caused it:
The +1 was my own new test file — fixed, ratchet green. The 3 corpus-pin failures are expected (my new P285 plan file changed "latest plan"; resolved at re-pin). Now let me run B2 RED:
RED confirmed (both fail — b2b fails on the missing `late_submitted` key). Implementing B2:
The test needs tz-aware datetimes. Let me fix:
B2 GREEN. Now B3 — BCRS deposit skip. Let me check the F5 engine's exclusion and the existing component tests:
BCRS = Beverage Container Recovery Scheme deposits (GST-exempt pass-through). Let me write the B3 RED test:
RED confirmed. Implementing the B3 fix:
B3 GREEN. Now B4+B5 — let me read the exact code sections:
Now writing the B4+B5 test file:
My tests need fixes (reason param + doc_status enum). Let me check:
RED confirmed (4 rows). Implementing B4+B5:

I have the full plan context. Per the session log, Wave A (A1-A5) and B1-B3 are GREEN; I was mid-implementation of B4+B5. Let me check the exact state of the current diff, and restart the services (processes were killed by the recycle).
B4+B5 are not yet implemented (diff only contains B2+B3). Let me look at the RED test file and the current code sections, then implement.
Now let me read the current code sections for B4+B5.
B4+B5 are not yet implemented. Before continuing, let me set up my todo list and restart the services (PG/Redis processes were killed by the recycle).
PG and Redis are both running. Let me verify the databases and backend env wiring.
Env templates and docker files already exist at HEAD. Let me verify the dev DB schema state (the ledgersg_dev DB).
Both DBs are intact at v1.2.96. Let me confirm the current RED state of the B4+B5 tests, then implement.
RED confirmed for b4a. I previously identified (end of last session) that test b5b's design is unachievable — superseding the successor creates a NEW ACTIVE row with the same identity, so the count can never read 1 with an honest ACTIVE filter. Let me verify the key semantics before redesigning it.
`critical=True` is supported. Now let me check existing tests that exercise these seams (to avoid breaking P279-era expectations), then implement.
Reason-first ordering is safe (the missing-reason test uses a valid ACTIVE declaration). Now let me implement: first the b5b test redesign (the re-pointed chain — the constructible exhibit), then the service changes.
Test redesigned. Now the B4 implementation in `supersede_declaration`:
B4 done. Now B5 — the ACTIVE filters in `submit_manual_evidence` and `count_unmaterialised_source_documents`:
Now run the B4+B5 tests plus all existing suites on these seams:
The docstring's literal "select_for_update" phrase creates a false position hit. Rewording the docstring so the code is the only occurrence:
Wave B complete — 44 passed. Moving to Wave C (session integrity). Let me examine the three seams.
Now let me find the existing refresh-rotation test conventions for the C1 RED lane:
Let me check the RLS policies on `core.session_revoke` (the replay write must survive RLS in an unauthenticated refresh context):
I have the full picture. Writing the C1 RED test file first:
C1 RED confirmed. Implementing the fix in `auth_service.py`:
Now adding the `_revoke_replayed_lineage` helper. Let me find the insertion point after the logout seam:
The replay exits at the earlier SimpleJWT `check_blacklist` catch (line 503), before my hook. Let me read that section and wire the revocation there:
The helper must take the RAW token string (decode without verification, like the logout seam) so it can be called from the constructor-catch site too. Refactoring:
The audit writer enforces an auth-shape vocabulary on `core.app_user` rows. Let me check the `append_event` function's rules to pick the right entity shape:
The app_user shape allows only the auth vocabulary — `LOGOUT` is the truthful action (a replay-forced logout of the lineage). Fixing both the service and the test:
c1a now passes; the revocation fires (tokens=1 in the log). Let me see the actual failing assertion in c1b:
The test imports the wrong ValidationError class — the repo's convention is `common.exceptions`. Fixing:
Two findings: (1) c1a's code assertion is too narrow (the sweep's blacklist refuses at the constructor, before the fence — same 401, different seam); (2) the existing cookie test pins the pre-C1 doctrine ("the family survives") — the audit finding demands the stricter reuse-detection doctrine. Let me check all tests that replay rotated tokens:
The other replay tests only assert 401 (unaffected). Now updating the one test that pins the obsolete family-survives doctrine, and relaxing c1a's seam assertion:
C1 fully GREEN (59 passed). Now C2+C3 — let me read both seams:
The middleware is the single seam covering all org-scoped mutations. Let me read its org resolution logic:
Let me map all org-scoped mutation endpoints via the URLconf:
The org-scoped views mount at `/api/v1/{org_id}/...` — middleware-covered. The C2 refusal belongs in the middleware (one chokepoint). Let me check the organisation RLS policy, then write the C2+C3 RED tests:
c2a/c2b properly RED. Fixing the fixture's gst_reg_date (CHECK violation):
All 5 RED as expected. Implementing the three fixes — first the middleware refusal:
Now the claim fix (C2d) and the demotion (C3):
Now C3 — the demotion in `_assign_owner_role`:
All 6 GREEN. Running the affected families:
Wave C complete (431 passed on the affected families). Moving to Wave D — the archive field census. Let me study the retention serializer and the GSTReturn model:
Now the GSTReturn model's full field list:
Let me check the existing retention archive tests (P283/P284) before writing the Wave D RED tests:
Writing the Wave D RED test file:
All 4 RED. Implementing the archive extension in retention_service.py:
The fixture needs `box20 = box18 + box19` (610). Fixing:
Now updating the P283 envelope test (the version bump is the deliberate contract change):
The census demands the raw `component_*` keys at the top level too. Adding them beside the nested view:
Wave D complete (19 passed). Now Wave E — the schema rung v1.2.97. Let me study the latest rung conventions and the census mechanism:
Now let me locate the final forms of the three guards and the grants section in the schema file:
Applying all schema edits (guards, policy, role provisioning, seeds, header):
The coverage arm is identical in both forms (use replace_all to keep them in sync); the allocation arm is unique. Re-applying:
My edit text appears in the file despite the reported failure. Let me check what actually landed via git diff:
The first call partially applied (only the prevent_filed arm). Applying the remaining edits individually:
All schema edits verified. Now the rung script — let me study the full p282 rung structure:
Now writing the p285 rung script:
Now the Wave E RED test file (before running the rung):
6 RED as expected (e1/e1b already green — script + schema carry the forms). Now run the rung against both DBs:
PG_BIN conflict: the apply scripts expect the binary, the stamper expects the directory. Fix: put the bin dir on PATH and unset PG_BIN:
Rung applied and stamped. Now the census re-pins — boot proof, health check, p141 pins:
Live DB: 158 policies, 48 tables. Now the census re-pins + test fixes:
Now fixing the e2b/e3a test rows:
The live body wraps the comparison across lines. Fixing the e3a fragment assertions and the e2b savepoint pattern:
Wave E GREEN (8/8). Now the 02-test-db.sh census pin (also a standing-instruction file):
The schema file fails to load. Let me find the actual error:
The grants block must move to the file end (after all tables exist). Moving it:
The DELETE policy references `is_manual` (added by a later ALTER in the file). Moving the policy block to the file end:
Fresh load clean: 158 policies, seed landed. Re-running the census-coherence suites:
The sed broke indentation. Fixing:
Census family green. Now the deferred archive schema version (1.2.96 → 1.2.97 in retention_service + P283 test):
The allocation table's column is `return_id`, not `gst_return_id`. Verifying both columns:
Wave E complete. Now Wave F. Let me find the v1.2.90/v1.2.91 sections in the schema file:
Let me verify which allocation-guard forms carry the E3 arm (there are two candidate bodies):
Wave E complete. Marking progress and moving to Wave F:
Now implementing Wave F. First F3+F4 in `_stamp_schema_rung.py`:
The standalone SQL branch is malformed (a stray `--` comment swallows the SET clause). Fixing:
Now F2 (p279 preflight) and the callers' phrase-matching. Let me view the relevant sections:
Implementing typed exit codes in the stamper, then updating all callers:
Now updating all 9 callers to use the typed exit code (no phrase-matching):
Now F2 — the p279 clobber preflight:
Now F1 — the two missing rung scripts:
Now the F4 section-seed provenance change. Let me locate both RUNG-section seeds:
Both seeds re-labelled. Now the Wave F test file:
The tests need psql on PATH for the stamper's `which psql` fallback. Fixing `_env`:
All 8 Wave F tests pass. Running the migration-machinery family for regressions:
Now the DEPLOYMENT.md ladder relabels (F4's doc arm):
Wave F complete. Smoke-running both new rung scripts end-to-end:
The SKIP branch works. Now the big gates — full backend suite first:
The failures are the standard in-step re-pin drill plus two structural issues. Let me examine the immutable-body tests first:
Now Group 1 — syncing the §11e body and apply_p235_rung.py with the E3 arm:
Now the lint/mypy gates:
All 13 in two files. Fixing them:
The mypy ratchet holds exactly. Now the census-pin tests — let me examine their assertion shape:
Both counts are 158. Now the bulk census-pin update across the remaining test files:
Now the doc-dependent failures. First the CHANGELOG v1.2.97 entry:
Let me get each doc test's exact expectations:
Now the doc updates. First the poster:

工作区完好，所有 Wave 修改均已保留。服务需要重启（沙箱已回收）。让我检查一下设置脚本并重启它们。
Venv 位于 `apps/backend/.venv`。现在重启 PG 和 Redis：
PG 已经在运行（正在接受连接）并且 Redis 已启动。让我验证一下数据库状态和 schema 版本：
PG 和 Redis 都在运行（在沙箱回收中幸存了下来）。psql 卡在密码提示上了。让我检查一下 auth 配置：
Unix socket 是 `trust`，TCP 需要 scram。通过 socket 目录连接：
Dev DB 位于 v1.2.97 —— P285 rung 已应用。环境完好。让我检查一下我正在修复的与文档相关的测试失败（CHANGELOG + poster）的当前状态：
让我获取完整的修改后状态，并检查已经完成了哪些文档更新：
海报和 DEPLOYMENT 更新已部分完成。让我阅读 P285 计划以确认波次结构，并找到与文档相关的测试：
所有波次 A–F 已完成。我目前处于最后的关卡阶段（文档更新、全套测试通过、截图、Docker、提交）。让我来制定剩余的待办事项列表：
现在让我运行依赖于文档的测试系列，以查看需要修复的具体内容：
Only 2 failures left. Let me find the manifest generator and the README status table:
清单需要 P285 重新生成，且 README 需要更新 schema 行。按照仓库的惯例（“corpus 重新锁定采用测量计数”），我需要先运行完整的测试套件，然后根据测量计数重新锁定所有内容。让我检查一下 corpus 锁定测试，以映射所有需要这些计数的关键面：
让我检查一下 `pytest` 配置并在后台启动完整的后端测试套件，同时处理前端验证：
在测试套件运行的同时，我来执行一下前端门控检查。首先检查 Web 设置：
`tsc` 0, `eslint` 0。让我检查一下 `.env.example` 的状态和 `vitest` 的进度：
所有 `.env.example` 文件均已存在并被追踪。测试套件进度为 15%。在测试套件运行的同时，我先根据该计划的 wave 总结，起草 CHANGELOG 中的 P285 条目：
pytest 进度 52%，目前没有失败。在等待其运行完成的同时，我来检查一下 Docker (a) 后端文件，以规划更新：
The backend compose is mature (built over P94–P229, loads the live schema file). Let me check the docker/ directory state for the second line:
docker/ 目录是从之前的波次中完整构建出来的。让我检查一下测试进度，并查看 z-sandbox 刷新摘要规范：
Vitest 进程在没有输出的情况下终止了。让我以带有 tee 的前台任务方式重新运行它：
parity 测试要求在 manifest 提升时更新 runner + README 的计数。让我检查一下它们当前的计数：
在测试套件运行完成的同时，让我列举出所有 `corpus-pin` 测试面：
测试套件执行完毕。让我获取完整的失败列表和统计数量：
完整测试套件：**4842 个通过，8 个失败** —— 这 8 个失败均是预期的语料库重新固定类（`CHANGELOG` 条目、`README` 版本行、清单重新生成、海报、z-sandbox `SKILL` 标签、lint 门禁）。一旦这些表面更新，最终的后端计数 = **4850**。

让我检查一下 `vitest` 并查看 `lint` 门禁的失败情况：
我批量进行的 `sed` 重新固定 (re-pin) 导致行超出了 100 个字符。让我找出所有这些问题并妥善修复：
sed 命令将注释插入到了行中间，导致断言消息失效。让我查看全部 13 个站点并编写一个合适的修复脚本：
Let me write a precise fix script for all 13 sites:
Ruff 检查通过。让我检查一下 vitest 的进度：
Vitest 一直崩溃并输出为空。让我通过受限的 worker 显式捕获退出码，以便进行调试：
**Vitest: 1384 passed (168 files), exit 0.** 新计数：后端 4850，web 1384，e2e 86（待确认），徽章 6320。现在让我读取这两个 z-sandbox SKILL pin 测试，以获取确切的预期结果：
SKILL 目标句需要写入计数。让我查看并修复该部分：
SKILL 已修复。现在让我检查一下 changelog-head 测试的具体预期，然后编写 CHANGELOG 条目：
schema 文件的 VERSION CHANGELOG 缺少 v1.2.97 行。让我查看一下格式并添加它：
Schema changelog 已添加。接下来是 CHANGELOG 条目 —— 整个 re-pin 中最大的一部分：
CHANGELOG 已完成。现在是 manifest bump 脚本 —— 让我检查一下最新的惯例：
我理解这些约定。工作日志条目提到了每个波次的 Docker 服务脚本版本号递增。让我检查一下它的版本和 pins：
让我构建更新脚本，首先列举当前确切的计数短语：
让我检查一下 SKILL 差异——我需要确认在 P285 中没有进行 mirror run（它被推迟了）：
我在波次期间的编辑不够严谨——它声称进行了一次并未发生的 P285 mirror run，并留下了悬空的 P276 文本。让我查看完整部分并进行妥善重建：
现在让我研究一下 P284 提交是如何处理语料库清扫的，以便精确地遵循其约定：
P284 提交规范已完全明确。让我检查一下 `z_sandbox_last_refresh_summary` 差异以及 `session_574.md` 的格式：
让我看看 P284 upstream 行以及 z-summary 中当前与计数相关的行：
P284 的 DEPLOYMENT diff 仅有 2 行 —— 让我来看看具体是哪几行：
变更集很大。让我来生成语料库文件中所有计数出现的完整清单，以便对它们进行分类：
完整清单已归类。让我检查一下剩余的 schema-version 当前状态声明以及 apptier 测试：
让我检查一下 hostinger SKILL 的 P284 diff，以确认其扫掠范围：
已确认 Hostinger 扫描。现在让我查看 z-summary 的 upstream-row 部分，以追加 P285 行：
现在我将编写包含所有精确替换的主 P285 语料库更新脚本：
脚本在 poster 处中途失败了。让我将 `sub` 具有幂等性并重新运行（已应用的部分将会跳过）：
重新固定完成。让我重新运行 doc-test 系列以进行验证：
All 95 doc-pin tests pass. Let me start the full backend suite in the background and write the API guide addendum meanwhile:
现在让我检查一下 Playwright e2e 配置，同时运行后端测试套件：
e2e:full 运行器需要运行后端。让我检查一下后端 `.env` 并启动开发服务器：
套件运行至 25%。在它运行的同时，让我验证一下 DEPLOYMENT.md 中的 fresh-host walkthrough 以及 .env.example 的对齐情况：
`env.example` 文件已被测试覆盖且已通过。让我检查一下测试套件的进度并准备 `e2e` 基础设施：
5 failures to triage. Let me examine each:
结算测试在独立运行下通过了（已知的偶发失败）。让我检查一下 p103 漂移测试：
现在来看这两个 p216 真值语料测试：
p216 测试携带了其自身在步骤中的版本锁。让我来更新它们：
现在进行 API guide 路由测试：
The extractor finds my 3 bare routes; the fix is to use the guide's real org-scoped forms. Let me correct the addendum:
所有 37 个测试已通过。我再运行一次完整测试套件以验证 4850，同时编写会话文档：
现在是完成报告——让我先检查一下 `docs index` 测试是否需要注册新文件：
在测试套件运行的同时，让我来追加工作日志条目：
现在是 Docker 服务脚本版本更新 (Docker (a) 交付物)：
Docker (a) 文件已确认。让我检查一下 `env_settings_explained.md` 中是否存在任何 `current-status` 计数界面：
**4850 passed, 0 failed** —— 后端测试套件在 manifest 数量上已通过（GREEN）。现在启动用于 e2e 和截图的开发服务器：
两个服务器均已启动。让我检查一下 `screenshots` 目录以及 `agent-browser` 技能：
agent-browser 已就绪。让我捕获 P285 的屏幕截图（P284 系列）：
演示登录失败 —— 开发数据库（dev DB）中可能缺少演示数据。让我检查并填充（seed）：
现在是移动端配对（375×812 + nav-open 验证）：
已捕获全部 5 张截图，且移动端导航功能正常（展开时显示链接）。让我用 PIL 核验一下，然后运行 e2e 测试套件：
后台任务异常终止。让我改为使用 daemonize wrapper（设计上可存活）：
2 个 e2e 失败需要排查：
找到了 —— A5 的 `sr-only` `DialogTitle` 在 `e2e` `heading locators` 中引发了 `strict-mode` 违规。让我检查一下 `quotes` 的那个：
A5 的 sr-only 标题在 Receive Payment 对话框中创建了两个匹配的标题。让我查看一下失败的规范代码行和对话框组件：
我来检查一下 ReceivePayment 对话框组件（A5 对话框之一）：
A5 对话框在可见的 h3 旁边添加了 sr-only 标题。e2e 规范需要进行 disambiguation。我来检查所有受影响的 e2e 定位器：
存在两个定位器歧义。让我使用更完善的对话框名称定位器来修复这两个 spec（A5 的 sr-only 标题提供了该定位器）：
两个规范均已修复。正在重新运行 e2e 测试套件：
**86 个通过** — e2e 全部通过（GREEN）。让我验证一下总结和移动端导航（mobile-nav）的证明：
e2e 86/86 测试通过，且移动端导航验证通过（`translate` 过渡合约保持不变）。让我重新验证 `tsc`（已修改端到端（e2e）规范），并检查 README/AGENTS/CLAUDE 中的 Docker 说明：
所有检查点均已通过。现在进行最终审查并提交。让我检查一下完整的变更集：
变更集已清理。让我运行最后一次验证测试（文档固定、lint、协调器、Docker 系列），它们覆盖了提交后的所有变更：
全部通过 — 144 个测试已通过，ruff 检查无误。现在是最终提交：
Committed to main (`53aa2e41`). Now the push via the SSH wrapper — let me follow the documented procedure:
No `ssh` binary — the SKILL's Appendix A paramiko shim path applies. Let me read it:
现在将 shim 写入 repo 外部，并配置好 key：
密钥已验证。现在进行 dry-run：
Dry-run passed — remote authenticates and would advance `cf000782..53aa2e41`. Real push:
P285 已完全交付并推送。完整认证信息摘要：

**P285 — “证据的自身可信度”（六份报告的收敛波次）**已完成：从 B4+B5（修正竞争 + ACTIVE 过滤器）中断处恢复了会话，然后完成了 Wave C（会话完整性）、Wave D（归档字段普查）、Wave E（schema rung v1.2.97 — RLS DELETE 策略 + `ledgersg_retention` 角色网关，普查 48/158）、Wave F（迁移机制），接着进行了完整的语料库重新锁定（manifest、CHANGELOG 3.107.0、README/AGENTS/CLAUDE/PAD、海报、API 指南附录、docker two-line、worklog）。

**测得的网关，全绿（通过）：** pytest **4850/4850**（0 失败，0 跳过）· vitest **1384**（168 个文件）· tsc **0** · eslint 0/0 · ruff 0 · mypy 保持 3428 · schema **v1.2.97** · e2e:full **86/86**（连续第 50 次移动端导航无 Tailwind-v4-bug 验证 —— 在 375×812 分辨率下，抽屉的 `translate` 转换效果已实时验证）。A5 sr-only 对话框标题带来的两个 e2e 标题定位器歧义已在规范中修复（现在通过对话框的可访问名称进行固定 —— 这是更强的 a11y 形式）。

**已推送：** 提交 `53aa2e41` 到 `main` 分支，位于 `git@github.com:nordeim/ledgersg.git`（远程引用已验证 `53aa2e4 == HEAD`；操作员密钥已销毁）。共 114 个文件，+4411/−346，包括 5 张新的 PIL 验证截图和三个已恢复的 rung 脚本。

关键工件：[P285 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-22_P285.md) · [session_576.md](/home/z/my-project/ledgersg/docs/session_576.md) · [完成报告](/home/z/my-project/ledgersg/docs/P285_session576_completion_report.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [CHANGELOG.md](/home/z/my-project/ledgersg/CHANGELOG.md)。

z-mirror 重建仍然是所有者唯一待处理的项目（其首次运行说明 —— 在测试矩阵之前使用 `apply_p285_rung.py` 升级卷 —— 已记录在 z-sandbox SKILL 和 z-summary 中）。
