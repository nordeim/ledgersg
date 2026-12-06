I'll start by refreshing the workspace and reading the key documents, including the new session logs 240 and 241 that I haven't seen yet.
The path seems different. Let me locate the workspace.
The workspace has been reset — I'll clone the repo fresh as instructed.
The clone succeeded — HEAD is at `5007766a` (newest), with sessions 240 and 241 having happened since my last session. Let me set up the task plan and read the new session logs.
session_241.md contains two concatenated narratives. Let me read session_240.md to complete the picture.
Now let me check the worklog head, the P108 plan's forward register, and survey what survived the sandbox reset.
Now let me survey what survived the sandbox reset to plan the environment rebuild.
Environment survey: PG survived (data damaged as before), ssh shim survived, chromium needs 1208, Redis and dep trees gone. Let me read the sandbox skill for canonical rebuild commands, then kick off long installs in the background while I review docs.
I have the full recovery procedure. Let me start the environment rebuild — PG repair first, then the three long install legs in the background.
PG recovered non-destructively — both DBs at v1.2.16 (35 tables, 117 policies, tax_point_date present). Now let me kick off the three long install legs in parallel as daemonized marker-driven scripts.
The three install legs are running in the background. While they run, let me review the two independent audit reports and the core documents.
Now audit report 2:
Both audit reports are now reviewed. Let me map the full remediation history since the audits (P96 onward) to determine exactly what remains open.
Now I have the full remediation history. Let me check the P106/P107 plans' forward registers to see which audit findings were explicitly deferred, and verify the possibly-still-open items in code.
环境与状态检查进展顺利。让我先检查后台安装进度，然后深入分析代码库中针对拟议 P109 范围（分摊归属 + TX-RE 拆分）的缝隙。
All three legs completed. Let me verify each component works.
Environment rebuilt. Now create the .env files and start the stack.
Backend up with login 200 — the demo substrate survived in the DB. Now start the web dev server.
Full stack is up. Now let me dive into the GST code seams for the P109 planning.
Now let me read the return_service compute flow and the SQL twin function.
让我审查一下 GST 序列化器（P108 read-surface pattern）以及 SQL 孪生对象的其余部分。
Now let me verify the IRAS partial-exemption statutory basis via web search before writing the plan — I must not invent statutory rules.
The statutory basis is confirmed. Let me verify the exact de-minimis thresholds and the standard-method formula details from IRAS pages.
让我获取 IRAS 电子税务指南 PDF 以了解标准方法和 de-minimis 规则的详情。
The de-minimis rule is confirmed (exempt supplies ≤ average $40k/month AND ≤ 5% of taxable+exempt supplies). Now the standard method formula:
The formula is confirmed: (Value of taxable supplies / Value of total supplies). Let me check the rounding rule and the RC interplay.
The statutory basis is fully verified (formula, whole-percent rounding, de-minimis thresholds). Now let me scope the date-line sweep (R2-M-05) with a grep for bare clock calls.
Only one production `.today()` site remains. Let me examine it.
The date-line sweep reduces to one seam + a standing gate. Now let me check the web F5 panel and e2e spec patterns.
I have the full picture now. Let me check the version-pin and schema-gate tests that will need in-step updates.
Let me check the existing Python-vs-SQL parity pin test to understand the comparison contract.
I have the full design. Let me check the capture script numbering and the corpus manifest structure, then write the plan.
所有约定已确认（会话 242 → 截图 1040-1047）。现在让我检查 P108 计划的结构以符合约定，然后编写 P109 计划。
Now I'll write the P109 remediation plan following the repo's standing conventions.
First, reproduce the baseline matrix before any change (the standing convention):
Baseline reproduced: **1807 ×2** (47.01s / 49.13s) + vitest **916/916** — exact match with the manifest. Now writing the P109 plan.
The plan is saved. Now let me validate the remaining anchors and begin the TDD implementation. First, the gst.return DDL and the P106 reconciliation test:
The P108 pins are substring-based — good. Let me check the web vitest pins for the warnings:
Now let me examine the P106 reconciliation test to reuse its posting approach for the residual invariant:
Now writing the RED-first P109 test file:
Now the read-surface + date-line gate test file:
Let me fix the gate test — the condition I wrote is convoluted and the pattern must catch `date_type.today()` too:
Now let me run the new tests to confirm they fail RED:
All 39 tests RED as designed. Now implementing GREEN — starting with the schema changes:
Now the schema edits — tax_code column, return table columns, TX-RE seed:
Now the gst.return attribution block:
现在是 TX-E seed 之后的 TX-RE 系统种子：
The edit mangled the ZP comment placement. Let me fix it:
Now add the TX-RE seed statement after the RS seed's INSERT closes:
Now the SQL twin function — declarations, the residual query, the rate computation, and the INSERT:
Now add the P109 idempotent block after the P108 block, plus the changelog row and header bump:
Schema done. Now the model changes:
Now the calculation_service changes — the query, the accumulator, and the two pure helpers:
Now add the two pure helpers to the calculation service:
Now the return_service generate_f5 application:
Now the serializer surface — the apportionment block and updated warnings:
Now the date-line residue fix in gst/views.py:
Now update the p103 version pin in-step:
The P108 test file also pins the header version — update in-step:
The schema needs reloading into the test DB. Let me check the schema file's drop/drop-reload conventions:
Reload the test DB with the new schema and run the P109 tests:
Two issues to fix — `ADD CONSTRAINT IF NOT EXISTS` isn't valid PostgreSQL syntax. Let me check both error sites:
The pdpa errors are pre-existing (present at HEAD too). Only my `ADD CONSTRAINT IF NOT EXISTS` is a new error — PostgreSQL doesn't support that syntax. Fixing with the DO-exception pattern:
Reload the test DB and run the P109 tests:
31 of 39 now pass. Let me diagnose the 8 failures in detail:
需要进行三处修复：gate 必须排除 `tests` 目录，serializer 需要确定性的金额字符串，并且 `_return` 辅助函数必须重新计算派生出的 `boxes`。让我检查一下 P108 辅助函数的重新计算逻辑：
Now fix the serializer money formatting and the de-minimis fixture in the invariants file:
All 39 P109 tests GREEN. Now run the full backend suite to check for regressions:
3 failures — all expected in-step pin updates. Let me check the first one's detail:
The 37-count is Django-migrate noise (session-30 lesson). Let me fix my test to count from the schema file (the P108/P91 doctrine), and update the two version pins:
Now add the DEPLOYMENT.md §13 ladder row (the p91 gate requires it):
Backend suite: **1846 passed** (1807 + 39). Now the web batch — first the typed hook:
Now the F5 panel card in reports-client.tsx:
Now the vitest pins — read the P108 test block to extend:
All vitest pass. Now tsc + eslint:
The warning is pre-existing at HEAD. Now let me examine the e2e spec and its provisioning:
现在正在编写 P109 e2e 规范（第 9 个月 — 未占用的安静月份）：
Now apply the P109 block to the dev DB and restart the backend. Then check the e2e runner setup:
The hand-rolled twin risks divergence from the schema file. Let me re-apply the file's exact function text to the dev DB:
Now restart the backend daemon (the running server holds pre-P109 code — the P99 lesson):
两个 e2e 测试均已实时通过。现在进行 corpus manifest 更新和状态界面更新。让我检查一下 drift gate 锁定了哪些界面：
Now update the corpus manifest and all surfaces:
Now the README updates — all surfaces in one scripted pass:
Now DEPLOYMENT.md, CLAUDE.md, PAD, AGENTS.md, and the sandbox skill surfaces:
Corpus gate 4/4. Now the API guide, posters, and screenshots. First let me check the capture script's provision step:
Now writing the P109 provision script:
Now the capture + verify pair for session 242:
The provision computed exactly as designed (rate 61, apportioned 5.49). Now run the capture:
All captures verified. Let me visually check the money shot:
The DOM truths + pixel verification confirm the card renders. Now the API guide addendum:
Now the posters:
Now the .env.example re-verification entry + the env sweep:
Env sweep green. Now the worklog entry:
Now the session_242.md log:
Now the full verification matrix — pytest double-run + vitest:
**1846 ×2** + **916→920 vitest** confirmed. Now e2e:full with the OOM-avoidance fresh server restart:
**e2e:full 81/81** (5.3m, zero flakes). Now mobile-nav — restart the web server first (the documented procedure):
**Mobile-nav: 17/17 — 49th consecutive verdict: NO TailwindCSS v4 bug**. Now rls_smoke:
Ruff reports 24 errors — let me check if they're from my new code:
All in my test file. Fixing the formatting — wrap long lines, remove unused imports, sort imports:
Ruff clean, 39 tests green. Final quick gates then commit:
The two-commit convention confirmed. Commit 1 — feat(p109):
The commit message got partially mangled by transport (a `[h` sequence eaten). Let me amend via a message file:
The message is fixed (the grep matched the corrected "half-away-from-zero"). Now commit 2 — docs(p109):
Both commits in place. Final sanity check at HEAD, then push:
Working tree clean, all gates green at HEAD. Now the SSH wrapper push — write the key, dry-run first:
Dry-run confirms fast-forward. Now the real push (rewriting the key since the wrapper shredded it):
Key material destroyed. Let me do the final deliverables verification:
## 最终状态报告 — P109：部分免税分摊冲刺已交付并推送

**决策：** 在 P108 完成后，会话 239/240/241 各自得出结论：“前瞻登记未变——请告知您是否需要 P109 冲刺”。您当前模板（包含“修复已识别并验证的缺口” + “对未决事项做出最佳决策”）的第三次重发，我将其视为授权，以开始执行登记表首位的任务——审计中最大的未决法定缺口（R1-M-02 + TX-RE 拆分）。在编写计划前，已针对 IRAS 主要来源（电子税务指南《GST: Partial Exemption and Input Tax Recovery》（第6版）——已实时获取并提取文本）重新验证了法定依据。

**已交付内容（TDD RED-first，先 39 项测试后代码）：** Schema **v1.2.17** — `gst.tax_code.is_residual_input_tax` + **TX-RE** 系统种子（Box 5 为是，Box 7 绝不按代码计算）；`gst.return` 分摊块（剩余池、整数百分比费率、分摊索赔、reg-28 de-minimis 标志）；在**两个** F5 实现中应用标准方法（可征税/总供应量）；已重写 GL 不变性（`∑GL(1600) + apportioned == Box 7`）；序列化器 `apportionment` 块 + reg-28 警告；报告页面 F5 卡片；e2e 测试对；日期行残留已关闭 + 不含裸当前日期（no-bare-today）的常设网关。**未更改 35 个对象 / 117 个策略。**

**验证矩阵 — 全部通过：** pytest **1846 ×2** (45.80s/47.67s) · vitest **920/920** · e2e:full **81/81** (5.3分钟，零波动) · 移动端导航 **17/17 — 第 49 次连续 TailwindCSS v4 判决** · rls_smoke **13/13** · 语料库 **4/4** (徽章 2802→2847) · Docker 静态测试 **35/35** · mypy 680/823 · ruff 0 · 环境扫描零偏移 · 截图 1040-1045 已进行像素验证。

**Git：** `5cc178a2` (feat) + `c14b1243` (docs) 已通过 SSH 包装器推送到 `main` 分支 — 包装器已验证远程 `@ c14b124 == HEAD`，密钥已销毁，工作树干净。

关键产出物：[P109 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-07_P109.md) · [session_242 日志](/home/z/my-project/ledgersg/docs/session_242.md) · [工作日志](/home/z/my-project/ledgersg/worklog.md) · [API 指南 3.43.0](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · [部署指南](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md)。P110 的前瞻登记（直接豁免归属计算、年度调准、F7/F8/IGDS、PINT-SG 供应商、44 个广义异常、测试套件密封）已记录在计划 §3 中 — 只要您一句话，我就会开始。
Now add the P109 idempotent block after the P108 block, plus the changelog row and header bump:
Schema done. Now the model changes:
Now the calculation_service changes — the query, the accumulator, and the two pure helpers:
Now add the two pure helpers to the calculation service:
Now the return_service generate_f5 application:
Now the serializer surface — the apportionment block and updated warnings:
Now the date-line residue fix in gst/views.py:
Now update the p103 version pin in-step:
The P108 test file also pins the header version — update in-step:
The schema needs reloading into the test DB. Let me check the schema file's drop/drop-reload conventions:
Reload the test DB with the new schema and run the P109 tests:
Two issues to fix — `ADD CONSTRAINT IF NOT EXISTS` isn't valid PostgreSQL syntax. Let me check both error sites:
The pdpa errors are pre-existing (present at HEAD too). Only my `ADD CONSTRAINT IF NOT EXISTS` is a new error — PostgreSQL doesn't support that syntax. Fixing with the DO-exception pattern:
Reload the test DB and run the P109 tests:
31 of 39 now pass. Let me diagnose the 8 failures in detail:
需要进行三处修复：gate 必须排除 `tests` 目录，serializer 需要确定性的金额字符串，并且 `_return` 辅助函数必须重新计算派生出的 `boxes`。让我检查一下 P108 辅助函数的重新计算逻辑：
Now fix the serializer money formatting and the de-minimis fixture in the invariants file:
All 39 P109 tests GREEN. Now run the full backend suite to check for regressions:
3 failures — all expected in-step pin updates. Let me check the first one's detail:
The 37-count is Django-migrate noise (session-30 lesson). Let me fix my test to count from the schema file (the P108/P91 doctrine), and update the two version pins:
Now add the DEPLOYMENT.md §13 ladder row (the p91 gate requires it):
Backend suite: **1846 passed** (1807 + 39). Now the web batch — first the typed hook:
Now the F5 panel card in reports-client.tsx:
Now the vitest pins — read the P108 test block to extend:
All vitest pass. Now tsc + eslint:
The warning is pre-existing at HEAD. Now let me examine the e2e spec and its provisioning:
现在正在编写 P109 e2e 规范（第 9 个月 — 未占用的安静月份）：
Now apply the P109 block to the dev DB and restart the backend. Then check the e2e runner setup:
The hand-rolled twin risks divergence from the schema file. Let me re-apply the file's exact function text to the dev DB:
Now restart the backend daemon (the running server holds pre-P109 code — the P99 lesson):
两个 e2e 测试均已实时通过。现在进行 corpus manifest 更新和状态界面更新。让我检查一下 drift gate 锁定了哪些界面：
Now update the corpus manifest and all surfaces:
Now the README updates — all surfaces in one scripted pass:
Now DEPLOYMENT.md, CLAUDE.md, PAD, AGENTS.md, and the sandbox skill surfaces:
Corpus gate 4/4. Now the API guide, posters, and screenshots. First let me check the capture script's provision step:
Now writing the P109 provision script:
Now the capture + verify pair for session 242:
The provision computed exactly as designed (rate 61, apportioned 5.49). Now run the capture:
All captures verified. Let me visually check the money shot:
The DOM truths + pixel verification confirm the card renders. Now the API guide addendum:
Now the posters:
Now the .env.example re-verification entry + the env sweep:
Env sweep green. Now the worklog entry:
Now the session_242.md log:
Now the full verification matrix — pytest double-run + vitest:
**1846 ×2** + **916→920 vitest** confirmed. Now e2e:full with the OOM-avoidance fresh server restart:
**e2e:full 81/81** (5.3m, zero flakes). Now mobile-nav — restart the web server first (the documented procedure):
**Mobile-nav: 17/17 — 49th consecutive verdict: NO TailwindCSS v4 bug**. Now rls_smoke:
Ruff reports 24 errors — let me check if they're from my new code:
All in my test file. Fixing the formatting — wrap long lines, remove unused imports, sort imports:
Ruff clean, 39 tests green. Final quick gates then commit:
The two-commit convention confirmed. Commit 1 — feat(p109):
The commit message got partially mangled by transport (a `[h` sequence eaten). Let me amend via a message file:
The message is fixed (the grep matched the corrected "half-away-from-zero"). Now commit 2 — docs(p109):
Both commits in place. Final sanity check at HEAD, then push:
Working tree clean, all gates green at HEAD. Now the SSH wrapper push — write the key, dry-run first:
Dry-run confirms fast-forward. Now the real push (rewriting the key since the wrapper shredded it):
Key material destroyed. Let me do the final deliverables verification:
## 最终状态报告 — P109：部分免税分摊冲刺已交付并推送

**决策：** 在 P108 完成后，会话 239/240/241 各自得出结论：“前瞻登记未变——请告知您是否需要 P109 冲刺”。您当前模板（包含“修复已识别并验证的缺口” + “对未决事项做出最佳决策”）的第三次重发，我将其视为授权，以开始执行登记表首位的任务——审计中最大的未决法定缺口（R1-M-02 + TX-RE 拆分）。在编写计划前，已针对 IRAS 主要来源（电子税务指南《GST: Partial Exemption and Input Tax Recovery》（第6版）——已实时获取并提取文本）重新验证了法定依据。

**已交付内容（TDD RED-first，先 39 项测试后代码）：** Schema **v1.2.17** — `gst.tax_code.is_residual_input_tax` + **TX-RE** 系统种子（Box 5 为是，Box 7 绝不按代码计算）；`gst.return` 分摊块（剩余池、整数百分比费率、分摊索赔、reg-28 de-minimis 标志）；在**两个** F5 实现中应用标准方法（可征税/总供应量）；已重写 GL 不变性（`∑GL(1600) + apportioned == Box 7`）；序列化器 `apportionment` 块 + reg-28 警告；报告页面 F5 卡片；e2e 测试对；日期行残留已关闭 + 不含裸当前日期（no-bare-today）的常设网关。**未更改 35 个对象 / 117 个策略。**

**验证矩阵 — 全部通过：** pytest **1846 ×2** (45.80s/47.67s) · vitest **920/920** · e2e:full **81/81** (5.3分钟，零波动) · 移动端导航 **17/17 — 第 49 次连续 TailwindCSS v4 判决** · rls_smoke **13/13** · 语料库 **4/4** (徽章 2802→2847) · Docker 静态测试 **35/35** · mypy 680/823 · ruff 0 · 环境扫描零偏移 · 截图 1040-1045 已进行像素验证。

**Git：** `5cc178a2` (feat) + `c14b1243` (docs) 已通过 SSH 包装器推送到 `main` 分支 — 包装器已验证远程 `@ c14b124 == HEAD`，密钥已销毁，工作树干净。

关键产出物：[P109 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-07_P109.md) · [session_242 日志](/home/z/my-project/ledgersg/docs/session_242.md) · [工作日志](/home/z/my-project/ledgersg/worklog.md) · [API 指南 3.43.0](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · [部署指南](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md)。P110 的前瞻登记（直接豁免归属计算、年度调准、F7/F8/IGDS、PINT-SG 供应商、44 个广义异常、测试套件密封）已记录在计划 §3 中 — 只要您一句话，我就会开始。
