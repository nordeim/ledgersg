我将首先评估工作区的当前状态，然后系统地执行这项多阶段任务。
The workspace exists with prior work. Let me check the git state and understand what's been done.
The repo is at P173 (matching the user's references to session_355 and the P173 plan). Let me set up the task plan and refresh the workspace.
The pull brought owner updates including `docs/session_356.md`. Let me review the new files first.
session_356.md is the raw P173 log (pushed by the owner). The next session will be P174/session_357. Let me read the new owner-pushed files.
现在我来检查环境状态（服务可能已被回收）并审查关键文档。我将并行启动文档审查子代理，同时亲自检查环境。
Environment is fully live (PG 17, Redis, backend :8000, web :3000). Now let me review the mandated docs — I'll delegate the large core-doc reviews to parallel subagents while reading the current-state docs myself.
Both briefings are in. Now let me read the P173 remediation plan and the worklog tail for the forward register.
I have the full picture. The next session will be **P174 / session_357**. Now let me validate the codebase state — baseline gates and the mandated audit-report re-validation. First, checking health and audit report sizes.
后端运行正常。让我从文档中获取准确的测试命令，然后启动基准套件和并行审计验证代理。
现在启动针对实时代码库的两个并行审计重验证子智能体（即 P173 找到上一个实际缺陷的循环原则）。
Substantial new findings from both agents. Per the cycle doctrine, I must verify these live myself before planning. Let me check the key claims while pytest runs.
NEW-1 verified — `allocate()` accepts `actor_sid` but both create-with-allocations callers don't pass it and have no slot. Let me verify the require_step_up gate logic and the views.
NEW-1 fully verified. Now verifying the web-side swallowing and the beat-task RLS-blindness (NEW-01).
The web form path failed (wrong path guess). Let me find the correct file and verify the RLS/beat claims.
NEW-01 verified — the RLS policies block NULL-GUC workers. Let me check what role the celery containers actually connect as, and verify the web form retry swallowing.
Both NEW-1 (backend seam + web silent swallow) and NEW-01 (RLS-blind workers, `DB_USER: ledgersg_app`) are verified live. Checking the remaining new findings and pytest progress.
pytest 基线：**2946/2946 已通过**。所有主要发现已验证。让我完成剩余的小验证并检查 schema 中现有的 SECURITY DEFINER 先例。
All findings verified. Now let me get the exact gate commands from the sandbox SKILL §8 and run the baseline gates.
I have the exact gate commands. Running the baseline gates now.
eslint clean (3 documented warnings). ruff needs the venv path:
The Makefile's inline scripts-select is the old shape; the authoritative scripts gate is the repo-root pyproject profile. Let me run that.
All ruff gates green (the Makefile inline-select was the stale shape). Mobile-nav baseline: 17/17. Now the translate probe and vitest.
All baseline gates green (pytest 2946, vitest 1078, tsc 0, eslint 0E, ruff 3×, mypy 0/0, env sweep, mobile-nav 17/17, translate PASS). Now let me study the implementation patterns for the P174 plan — the SECURITY DEFINER precedent and turnover monitor.
我已获取模式。让我收集其余的实现细节——P173 Web 重试形状、路由以及现有的 sweep 测试。
Let me check the existing sweep tests and the pdpa RLS policy before writing the plan.
All claims verified. Now writing the P174 remediation plan.
Plan saved. Now the plan-validation pass against the code before executing.
我有确切的 P173 模板。我来查找银行测试目录以及 create-with-allocations 的现有 fixtures。
All shapes gathered. Writing the Leg A RED test file:
Now running the RED phase:
RED confirmed (6 failed / 1 pass — the fail-closed arm, the P173 shape). Now GREEN — the backend fix:
Now the view threading:
Leg A backend GREEN (7/7). Now the web half — first the RED vitest rows. Let me study the test file's mock setup:
Adding the P174 RED row to the make-payment-form test:
RED confirmed. Now the web fix in both forms:
Adding the mirror P174 row to the receive-payment-form test:
Leg A GREEN (backend 7/7 + web 18/18). Running the family gates before Leg B:
Family gates green. Now **Leg B** — the schema rung. Let me find the exact insertion point in database_schema.sql:
Leg B RED tests need cross-connection row visibility. Let me check how existing RLS tests handle this:
Let me check how the existing tests pin the transmitting sweep dispatch:
I have all shapes for Leg B. Writing the RED test file:
RED confirmed (10 failed). Now GREEN — the schema rung v1.2.45:
Now the rung DDL block before the VERSION CHANGELOG section:
Let me do the insertion in two anchored steps instead:
Schema rung landed. Now the task re-wiring — first the transmitting sweep:
现在开始 mark_overdue 和 ack_sla 扫描：
Unicode dash issues — using Python anchored replacement:
现在处理清理任务（NEW-C 修复 — unscoped 变为 all-orgs 扫描）：
接下来进行核心违约时间扫描和营业额监控：
Now the seed description fix:
现在将 v1.2.45 阶梯应用到两个实时数据库（dev + test）中：
Two fixes: SETOF functions need `SELECT *` (no column name), and the test's model import path:
Leg B GREEN (10/10). Now the version-pin family re-pin (the P160 convention). Let me study the p160 script:
The p160 suite's census locator must keep its OWN rung marker (the P160 convention's live lesson). Restoring it:
Pin family in-step. Now running the affected test families:
All 475 green. Now **Leg C** — the residuals. First the ADR citation fix:
Now DEPLOYMENT §6b beat sample and the MASTER_EXECUTION_PLAN line:
Now the MfaEnrolmentRequired docstring amendment:
Now the useAllocatePayment typed branch (Leg C item 5) — RED first:
The hook's own 409-skip doctrine is the pattern. RED first — the typed-403 skip test:
RED confirmed. Now the hook fix:
Leg C GREEN (43/43 + tsc 0). Now the full verification matrix — starting with the complete backend suite:
Three real fixes needed. First the import sort, then the DEPLOYMENT §13 ladder, then the p18 contract update:
Now the p18 cleanup-test contract update:
Full backend: **2963/2963**. Now the corpus bump (badge 4110 → 4130). Let me study the P173 bump script:
Corpus gates green. Now the full vitest + web gates:
Cleaner fix — keep UUIDs from the cursor rows:
Mypy 0/0 again. Now the post-change mobile-nav + translate + rls_smoke:
rls_smoke 13/13. Now the e2e:full gate (the long one):
**e2e:full: 86 (85 passed + 1 documented skip)** — the full matrix is green. Now the deliverables batch. First, checking the API guide's P149 note and whether the banking seam is documented:
Now the CHANGELOG:
接下来是截图。让我研究一下 P173 的捕获脚本规范：
No P173-specific verifier exists — the convention was an inline check. Let me write a compact P174 verifier using the same decode logic:
我的方差公式与约定的不一致。让我检查一下原始的实现：
Screenshots verified 9/9. Now the poster alignment:
No gate pins the poster (the claims check was ad-hoc vs the manifest — aligned). Now the sandbox SKILL §8 update:
现在是工作日志条目和会话日志：
All diffs are accounted for (in-code version references re-pinned in-step). Now the worklog entry:
以下是会话日志 (session_357.md)：
Session log saved. Now the final full verification (the two-consecutive-runs doctrine). Backend first:
所有测试门控均已通过，连续两次运行无误。现在是提交序列 —— 首先进行占位符清理，然后是 SSH wrapper 设置：
清理完毕。现在进行提交，随后进行 SSH wrapper 推送。正在阅读 wrapper 指南：
The shim is in place. Now staging and committing:
已提交至 `919e36da`。现在通过 SSH wrapper 进行推送 —— 将密钥保存至仓库外部，先进行 dry-run：
Dry-run green (fast-forward `d2b09625..919e36da`). Now the real push:
**P174 / session 357 — 已交付并推送。** 远程 `main` 分支已在 `919e36da` 验证，代码树整洁，部署密钥已销毁。

## 本次循环发现并修复的内容

审计重新验证发现了**两个任何审计都未提及的实时缺陷**：

1. **银行 sid-seam 孪生问题 (高)** — `create_*_with_allocations` 在调用受 sid 门控的 `allocate` 时未传入 `actor_sid`，导致所有启用 MFA 的操作员在 Web 端唯一的分配界面上被拒绝 403 错误。已通过 TDD RED-first 修复（7 行后端代码 + 2 行 vitest 代码，完全镜像 P173 模板）。
2. **Beat-sweep RLS 失明问题 (高)** — 在已记录的 `ledgersg_app` 角色下，8 个计划任务（beat tasks）中有 6 个的发现查询返回了 0 行数据：法定 s26D 警报、ack-SLA、OVERDUE 标记、Peppol 回退和营业额快照均静默失效。已通过模式运行（schema rung）**v1.2.45 FUNCTION-ONLY**（三个 SECURITY DEFINER 列表器 + 五个重新连线的任务）修复，并通过基于 app-role 的两连接实时数据库（live-DB）证明进行了固定（pinned）。

此外：所有 Low 级别残留问题（ADR 引用、§6b 节拍示例、MfaEnrolmentRequired 文档字符串、allocate-hook 403 跳过）。

**完整矩阵绿色通过 ×2**：pytest 2963 · vitest 1081 · e2e 86 · tsc/eslint/ruff/mypy 0 · rls_smoke 13/13 · 移动端导航 **17/17 — 结论 #140：无 TailwindCSS v4 bug**（已重新验证）· 徽章 4110 → **4130** · census 统计保持在 39/129/34。9 张经过像素验证的截图、CHANGELOG 3.99.7、部署/API 指南/海报/SKILL 全部对齐。

关键文件：[P174 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-10_P174.md) · [会话日志](/home/z/my-project/ledgersg/docs/session_357.md) · [工作日志](/home/z/my-project/ledgersg/worklog.md)。

**后续登记（诚实，未执行）**：测试树类型化剩余部分（约 4031）、M-06 接缝 ADR、M-08 Box-13 schema 运行、I-04 提醒流程、接缝风格注册提示。
RED confirmed. Now the web fix in both forms:
Adding the mirror P174 row to the receive-payment-form test:
Leg A GREEN (backend 7/7 + web 18/18). Running the family gates before Leg B:
Family gates green. Now **Leg B** — the schema rung. Let me find the exact insertion point in database_schema.sql:
Leg B RED tests need cross-connection row visibility. Let me check how existing RLS tests handle this:
Let me check how the existing tests pin the transmitting sweep dispatch:
I have all shapes for Leg B. Writing the RED test file:
RED confirmed (10 failed). Now GREEN — the schema rung v1.2.45:
Now the rung DDL block before the VERSION CHANGELOG section:
Let me do the insertion in two anchored steps instead:
Schema rung landed. Now the task re-wiring — first the transmitting sweep:
现在开始 mark_overdue 和 ack_sla 扫描：
Unicode dash issues — using Python anchored replacement:
现在处理清理任务（NEW-C 修复 — unscoped 变为 all-orgs 扫描）：
接下来进行核心违约时间扫描和营业额监控：
Now the seed description fix:
现在将 v1.2.45 阶梯应用到两个实时数据库（dev + test）中：
Two fixes: SETOF functions need `SELECT *` (no column name), and the test's model import path:
Leg B GREEN (10/10). Now the version-pin family re-pin (the P160 convention). Let me study the p160 script:
The p160 suite's census locator must keep its OWN rung marker (the P160 convention's live lesson). Restoring it:
Pin family in-step. Now running the affected test families:
All 475 green. Now **Leg C** — the residuals. First the ADR citation fix:
Now DEPLOYMENT §6b beat sample and the MASTER_EXECUTION_PLAN line:
Now the MfaEnrolmentRequired docstring amendment:
Now the useAllocatePayment typed branch (Leg C item 5) — RED first:
The hook's own 409-skip doctrine is the pattern. RED first — the typed-403 skip test:
RED confirmed. Now the hook fix:
Leg C GREEN (43/43 + tsc 0). Now the full verification matrix — starting with the complete backend suite:
Three real fixes needed. First the import sort, then the DEPLOYMENT §13 ladder, then the p18 contract update:
Now the p18 cleanup-test contract update:
Full backend: **2963/2963**. Now the corpus bump (badge 4110 → 4130). Let me study the P173 bump script:
Corpus gates green. Now the full vitest + web gates:
Cleaner fix — keep UUIDs from the cursor rows:
Mypy 0/0 again. Now the post-change mobile-nav + translate + rls_smoke:
rls_smoke 13/13. Now the e2e:full gate (the long one):
**e2e:full: 86 (85 passed + 1 documented skip)** — the full matrix is green. Now the deliverables batch. First, checking the API guide's P149 note and whether the banking seam is documented:
Now the CHANGELOG:
接下来是截图。让我研究一下 P173 的捕获脚本规范：
No P173-specific verifier exists — the convention was an inline check. Let me write a compact P174 verifier using the same decode logic:
我的方差公式与约定的不一致。让我检查一下原始的实现：
Screenshots verified 9/9. Now the poster alignment:
No gate pins the poster (the claims check was ad-hoc vs the manifest — aligned). Now the sandbox SKILL §8 update:
现在是工作日志条目和会话日志：
All diffs are accounted for (in-code version references re-pinned in-step). Now the worklog entry:
以下是会话日志 (session_357.md)：
Session log saved. Now the final full verification (the two-consecutive-runs doctrine). Backend first:
所有测试门控均已通过，连续两次运行无误。现在是提交序列 —— 首先进行占位符清理，然后是 SSH wrapper 设置：
清理完毕。现在进行提交，随后进行 SSH wrapper 推送。正在阅读 wrapper 指南：
The shim is in place. Now staging and committing:
已提交至 `919e36da`。现在通过 SSH wrapper 进行推送 —— 将密钥保存至仓库外部，先进行 dry-run：
Dry-run green (fast-forward `d2b09625..919e36da`). Now the real push:
**P174 / session 357 — 已交付并推送。** 远程 `main` 分支已在 `919e36da` 验证，代码树整洁，部署密钥已销毁。

## 本次循环发现并修复的内容

审计重新验证发现了**两个任何审计都未提及的实时缺陷**：

1. **银行 sid-seam 孪生问题 (高)** — `create_*_with_allocations` 在调用受 sid 门控的 `allocate` 时未传入 `actor_sid`，导致所有启用 MFA 的操作员在 Web 端唯一的分配界面上被拒绝 403 错误。已通过 TDD RED-first 修复（7 行后端代码 + 2 行 vitest 代码，完全镜像 P173 模板）。
2. **Beat-sweep RLS 失明问题 (高)** — 在已记录的 `ledgersg_app` 角色下，8 个计划任务（beat tasks）中有 6 个的发现查询返回了 0 行数据：法定 s26D 警报、ack-SLA、OVERDUE 标记、Peppol 回退和营业额快照均静默失效。已通过模式运行（schema rung）**v1.2.45 FUNCTION-ONLY**（三个 SECURITY DEFINER 列表器 + 五个重新连线的任务）修复，并通过基于 app-role 的两连接实时数据库（live-DB）证明进行了固定（pinned）。

此外：所有 Low 级别残留问题（ADR 引用、§6b 节拍示例、MfaEnrolmentRequired 文档字符串、allocate-hook 403 跳过）。

**完整矩阵绿色通过 ×2**：pytest 2963 · vitest 1081 · e2e 86 · tsc/eslint/ruff/mypy 0 · rls_smoke 13/13 · 移动端导航 **17/17 — 结论 #140：无 TailwindCSS v4 bug**（已重新验证）· 徽章 4110 → **4130** · census 统计保持在 39/129/34。9 张经过像素验证的截图、CHANGELOG 3.99.7、部署/API 指南/海报/SKILL 全部对齐。

关键文件：[P174 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-10_P174.md) · [会话日志](/home/z/my-project/ledgersg/docs/session_357.md) · [工作日志](/home/z/my-project/ledgersg/worklog.md)。

**后续登记（诚实，未执行）**：测试树类型化剩余部分（约 4031）、M-06 接缝 ADR、M-08 Box-13 schema 运行、I-04 提醒流程、接缝风格注册提示。
