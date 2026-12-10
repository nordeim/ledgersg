The repo is at P175 state. Let me create a task plan and refresh the workspace.
P175 is landed. Now let me review the core documentation files.
The docs are large. Let me delegate comprehensive doc review to subagents while I read the most recent session docs myself.
两个文档审查已完成。现在我来亲自验证关键代码库的主张，并设置本地环境。首先，检查现有的基础设施状态。
Infrastructure services are running. Let me verify their health and database state.
PG auth needs the right credentials. Let me check what the working backend uses.
The `ledgersg` role works. Let me verify database state and schema rung v1.2.45.
P175 已确认已在数据库中生效。现在让我来验证后端 venv 和 Django 状态。
Environment fully validated. Now let me start the baseline gate re-runs, beginning with backend pytest in the background.
Mobile nav passes 17/17 — verdict #143: no Tailwind v4 bug. Now eslint and vitest.
Vitest 1092/1092 已通过 — 与 P175 基准匹配。在 pytest 运行的同时，让我来审查最近的变更（P175 代码差异）。
Backend pytest run 1: 2969/2969 clean. Starting run 2 for isolation proof, then auditing P175 changes in detail.
Both audits returned solid evidence. The audit-revalidation found a live defect this cycle (F1: 409-acknowledge retry silent dead-end). Let me check pytest run 2 and validate the P176 candidate surfaces.
Two consecutive clean pytest runs (2969/2969). Now let me examine infrastructure for the I-04 reminder flow and NEW-7 beat seeding.
Let me examine the master plan's I-04 line, GST return columns, and dashboard surfaces to design the reminder flow.
Now let me read the full banking forms to spec Leg A precisely.
I have all the evidence needed. Let me verify the test configs exist, then write the P176 remediation plan.
All baseline gates green. Now let me review the P175 plan structure to match conventions for P176.
Now I have the full convention. Let me check a few remaining details for the plan: gst tasks, UserOrganisation model, and e2e filing reference usage.
All evidence gathered. Now writing the P176 remediation plan.
计划已保存。现在在执行前，让我根据实际文件验证其余声明（make-payment-form 镜像，测试文件结构）。
镜像已确认。现在开始执行 Leg B (RED 优先)。我先研究一下最接近的现有测试的 factory 模式。
现在正在为 Leg B 编写 RED 测试文件。
12 RED rows confirmed. Now implementing the service, task, email template, and seeder row.
Now the task and the seeder row:
Now add the beat row to the seeder:
Test factory bug — role names must be unique per org. Fixing:
Leg B green (12/12). Now Leg D backend — the filing_reference API requirement. Let me check existing API-level filing tests.
正在编写 Leg D 后端的 RED 测试：
RED 已确认。现在切换序列化器：
Leg D 已通过。正在检查 API 变更的影响范围：
All green. Now Leg C — the compose beat auto-seed. Let me examine the existing static gates.
Now let me read the full compose file to make the Leg C edits precisely:
api 服务已经挂载了 `../scripts:/repo-scripts:ro` (P154)。我来检查一下 agent-reset subcommand 是如何执行脚本的：
应用角色拥有完整的 `GRANT` 权限—— seeding 工作正常。正在编写 Leg C 的 `RED` `static-gate` 测试：
5 RED rows. Now implementing the compose changes:
Now the health check probe. Let me read the relevant part of check_docker_health.py:
Adding the beat-row probe to check_docker_health.py:
Now wire it into check_stack and extend the FakeContainer + self-test:
The api-service regex fails on the comment line between services. Fixing:
Leg C green + 55 existing docker gates pass. Now Leg A (web). Let me study the existing banking form tests:
现在正在编写 receive-payment-form 的 Leg A RED 行：
3 RED rows confirmed. Now implementing the fixes in receive-payment-form.tsx:
Alert 门控写得太宽泛了 —— 通用的 ApiError 应该依然会渲染。正在修复：
13/13. Now mirroring to make-payment-form. First the RED rows:
Leg A complete. Now Leg D web rows — checking the declaration card and dialog test shapes:
正在添加 Leg D web 的 RED 行：
4 RED rows. Implementing the web side of Leg D:
Now the unconfirmed chip in the declaration card:
The test needs a more specific selector:
Leg D complete. Now Leg E — the audit-log export error surface:
RED confirmed. Implementing the export error surface:
All legs implemented. Running the full gate set — backend pytest first:
Fixing the 4 mypy errors in my new service:
文件似乎已修复。让我验证一下剩余部分，并重新运行 mypy ratchet：
Mypy 0/0, ruff clean. Running full vitest while pytest finishes:
P154 的隔离行点击 “Mark as filed” 时没有提供引用 —— 新的 gate 正确地阻止了它们。正在就地更新它们以符合规范的 payload：
4/4 segregation rows pass. Two backend tests pin the old 8-row task set — updating in-step:
Now the full gate re-runs — pytest (background) + vitest (foreground):
Vitest 1107/1107 (+15). Now tsc, eslint, and mobile-nav re-verification:
Fixing the unused variable my new test introduced:
Full pytest 2991/2991. Running the second isolation run + seeding the new beat row live + rls_smoke:
已播种 9 行实时数据。现在开始进行 rls_smoke 门控检查——在 :8001 端口启动 app-role 服务器：
All gates green. Quick live dispatch sanity check of the reminder sweep, then the corpus/badge update:
实时扫描运行正常。现在开始处理 docs batch —— 首先查看 P175 的 bump 脚本：
Corpus gates green. Now the CHANGELOG row:
现在更新 DEPLOYMENT.md — 检查 §10（worker/beat）和 §16（历史表）：
现在来看 API_CLI_Usage_Guide.md — 申报接口契约变更：
Now update the version header, the step-up example payloads, and add the P176 addendum section:
API guide done. Now the poster alignment:
Poster done. Now the docker/ z-mirror verification and update:
The z-mirror api mounts /repo-scripts already. Aligning it with the P176 beat-seed doctrine:
修复损坏的引用：
让我确认一下实时服务器是否已经应用了新契约（自动重载）：
The API surface is auth-gated as expected (tests prove the contract). Now the e2e:full suite:
While e2e runs, let me prepare the session_361 screenshot set:
9 pages captured. Now the verifier script:
Screenshots verified. Quick visual sanity check of two key pages:
Screenshots visually confirmed — mobile nav works correctly. Checking e2e progress:
Now checking e2e progress and writing the session log:
The e2e runner died silently (the known background-Node death). Re-running foreground:
77 个通过，8 个失败 —— 全部是邮件相关的流程，需要后端日志。让我检查一下后端的日志位置：
后端日志已过期 —— email specs 需要一个最新的 daemonized 后端。正在按规范方式重启：
Backend restarted with fresh log. Re-running e2e:full:
**e2e:full 86/86 已通过。** 所有检查项均为绿色。现在正在编写 session_361.md：
Now the worklog entry:
Worklog added. Final verification pass — corpus gates, docker gates, full backend suite:
All gates green (pytest 2991×3, vitest 1107, e2e 86/86). Now preparing the SSH push:
`ssh` 和 paramiko 可用，封装默认为正确的远程仓库。正在创建密钥文件并提交：
没有 OpenSSH 二进制文件 —— 正在构建文档中记录的 paramiko shim：
正在部署工作区 `bin/` 之外的 `shim`：
Shim works — remote HEAD is at our base commit. Running the dry-run, then the real push:
P176 周期已完成并推送到 `main` 分支（已验证远程 `refs/heads/main @ 260304c3`，密钥已销毁）。

**已完成的工作：**

1. **刷新与审核** — 执行 `git pull` 引入了所有者的 `session_360.md` 原始日志；P175 已验证落地（代码 + 实时数据库，位于 v1.2.45 版本）；审查了核心文档并重新运行了所有基准门禁，结果为通过（绿色）。

2. **审计重新验证（第4个实时发现周期）** — 重新验证了两个 2026-12-09 的审计报告；发现了一个真正的 P175 影响范围缺陷：409-acknowledge 重试路径在流程中间遇到类型为 403 的错误时变成了一个*完全静默的死胡同*（toast 跳过移除了其唯一的反馈，而没有添加提示处理）。

3. **P176 整改计划** ([REMEDIATION_PLAN_2026-12-11_P176.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-11_P176.md)) — 执行了 5 个阶段，采用 TDD RED-first：
   - **阶段 A**：银行 409-acknowledge 重试矩阵（8 个 vitest 行，两种形式）
   - **阶段 B**：申报截止提醒流程 — I-04 已关闭（服务 + Celery 任务 + 模板 + 第 9 个节拍行，12 行）
   - **阶段 C**：节拍行自动播种 — NEW-7 已关闭（compose api/beat 入口点钩子 + 健康探测，7 行）
   - **阶段 D**：申报参考（filing-reference）法定对 — H-03 已关闭（在 API 边界处需要，未确认的 chip，9 行）
   - **阶段 E**：审计导出错误表面（2 行）

4. **所有门禁通过（绿色）** — pytest **2991/2991** (×3) · vitest **1107/1107** · **e2e:full 86/86**（首次运行失败时的电子邮件渠道是通过规范的守护进程后端重启修复的） · tsc/eslint/ruff/mypy 0 · rls_smoke 13/13 · **移动端导航 17/17 — 结论 #144：无 TailwindCSS v4 错误**（也通过 VLM 进行了视觉确认） · 环境扫描零偏差 · 徽章 4147 → **4184**。

5. **交付物** — `docs/screenshots/` 中的 9 个截图（已验证像素 + 视觉）、`.env.example` 三元组已验证、CHANGELOG 3.99.9、DEPLOYMENT/API 指南（3.94.0 — 一个实际的契约变更）/海报/SKILL 更新、后端 Docker 改进、`docker/` z-mirror 已对齐、[worklog.md](/home/z/my-project/ledgersg/worklog.md) + session_361.md。

计划中的前瞻性登记（F-4 列出器默认值（schema rung）、M-06/M-08、注册提示批处理、约 4035 行的输入残留）记录了下一个周期的候选事项。
