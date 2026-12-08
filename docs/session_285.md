The workspace persists from the previous session. The pull brought in `docs/session_284.md`. Let me read the key planning documents to establish current status.
P136 (session 283) is complete and pushed. This session is **session 284 / P137** — the next register. Let me read the remediation plan and worklog to build the P137 plan.
Now let me check the worklog's latest entry and service status.
P136 已完全交付。本次会话为 **session 284 / P137** — 接下来的登记事项：H-02 的第二个 sprint。让我制定计划并验证环境。
Rung v1.2.31 已就绪（totp_device 包含 11 列）。现在让我验证基基准是否可复现。首先，从 AGENTS.md 确定标准的 gate 调用方式。
Manifesto 在 2350/961/81/badge 3392 处已确认。让我重现基准后端套件（后台运行），同时重读审计报告 2 中关于 H-02 第二个冲刺任务的审查结果。
在基准测试套件运行的同时，我将研究 P137 阶段（逐步核心、数据泄露语料库筛选、安全警报邮件）的代码库。我将启动一项针对性的探索。
出色的研究。现在让我检查基线 pytest 的结果，然后查看测试约定和审计日志导出视图的细节。
Baseline backend 复现完成：**2350 passed，用时 62.41s**（与 manifest 匹配）。现在开始进行 web 基准测试，并读取关键实现文件。
在 pytest 下，`outbox` 约定可以通过 locmem 工作。现在让我检查剩余的接缝以及 Web 端约定。
While vitest runs, let me read the mfa-card component and its test as the web conventions for the P137 surfaces, plus the audit-log export view.
Both baselines reproduced exactly (backend 2350, web 961/961). Now let me check the last implementation details — the exceptions file and the schema rung area.
已收集所有约定。现在我将编写 P137 补救计划。
计划已保存。现在根据既定纪律进入 TDD 执行阶段——首先进行 step-up 套件的 RED 测试。让我检查一下 P136 的测试文件头以确认 fixture 的结构。
现在正在编写步骤升级核心的 RED 测试套件。
该测试文件在 `change_member_role` 的签名上存在错误，且留有冗余内容。让我来修复它。
现在是违规筛选 RED 测试套件：
Now run both RED suites to confirm they fail for the right reasons:
RED 已确认 (22+13 失败)。让我检查一下支付 fixture 错误：
两个测试套件均因预期原因显示为红色。现在开始绿色阶段——优先处理 schema rung v1.2.32。让我读取 schema tail 的结构：
现在正在应用所有 schema 修改：
Schema 文件已更新。现在运行应用于两个实时数据库的单次 rung 脚本：
已确认两个数据库中的 Rung。接下来进行模型部分：
接下来处理这个类型化异常：
Now the mfa_service — reading the full current implementation to add step_up/require_step_up:
现在是 endpoint：serializer、view、URL 以及 ratelimit。首先是 serializer：
现在来看视图。让我检查一下 `auth.py` 视图中的导入，并添加 step-up 视图：
现在将 step-up view 添加到 `auth.py` 的末尾，以及 URL：
现在是 `ratelimits.py` 中的 `ratelimit` 配置和 `settings`：
现在处理四个 seam gates。首先提交：
Now the payments gate:
Now the exports gate (audit_log.py view) and the role-grants gate (membership_service):
四个 gate 已接入。运行 step-up 套件：
测试导入了错误的 `ValidationError` 类 —— 该仓库使用的是 `common.exceptions.ValidationError`。正在修复：
步骤测试套件已全绿 (GREEN) 29/29。现在进行违规筛选服务的实现：
Now the validator, email template, login hook, and beat task:
现在处理 `login_user`、`AUTH_PASSWORD_VALIDATORS` 连接以及 `beat` 任务中的登录 hook：
Now the beat task:
违规测试套件已完全通过（16/16）。现在正确修复 seed 行插入：
Both backend suites GREEN (45 tests). Now update `.env.example` for the env sweep:
Env 扫描通过 — 零偏差。接下来是 web 端。首先是 `api-client` 的接缝：
创建路径会传输 `user_id`，因此 gate 覆盖了 web payment flows。现在是共享的 StepUpPrompt 组件：
现在挂载到四个界面上。首先是支付表单：
现在开始 make-payment-form 的挂载：
P134 pin 已保持。现在处理 receive-payment-form：
现在开始挂载报告 filing action：
Now the audit-log-card export mount:
现在进行卡片中 `buildExportQuery` 辅助函数和导出按钮的渲染：
现在进行 `members-card` 的挂载（角色变更）：
tsc clean. Now the vitest suites. Let me check existing test files for the mounts:
组件已就绪。现在开始进行 mount-branch 测试。让我检查一下 payment form 的 test mock：
现在开始 audit-log-card 的导出测试：
现在是 `members-card` 的测试：
`members-card` 已通过 18/18。正在检查 `reports-client` 是否有测试文件：
The reports tests still pass. Let me add the filing branch test there:
所有 Web 测试均已通过。接下来是完整的 Web 质量门禁 — vitest 全量 + tsc + eslint：
eslint clean. Checking the full vitest result:
vitest 全量测试 **977/977**。接下来处理后端门禁 — ruff、mypy，以及 ×2 运行完整测试套件：
ruff 清理完成，但有 5 个测试失败。让我来诊断一下：
我的写入操作覆盖了一个现有的 `validators.py`。正在从 git 恢复并合并：
45/45 GREEN。让我来验证完整的变更集，并检查是否有其他意外的覆盖：
修改集干净且完整。现在进行 mypy ratchet 以及 ×2 全量后端测试套件：
Ratchet 显示 690 — 相比 683 的基准增长了 7。按规范要求零增长。正在进行排查：
修复 5 个新的 `mypy` 错误（`validators` 类型定义 + `exceptions` 添加）。首先，定位剩余的 +2：
Clean tree = 683, mine = 690 → +7. Fixing them all. Checking how sibling tasks handled the decorator error:
所有 7 个问题均已精准识别。正在使用 type ignores 对其进行适当修复（包含原因），并添加 annotations：
已实现 Mypy 零增长。最终代码检查闸门 — ratchet + ruff + suites：
所有检查均已通过。现在开始后端完整测试套件 ×2（doc-truth 的 RED 状态是预期之中）：
All 17 failures are the historical version pins (the expected mid-sprint RED — each sprint's pins follow the version bump). Let me check the pin pattern:
需要 in-step 更新 17 个 historical version pins。使用脚本更新它们：
剩下唯一的失败是 doc-truth gate（由 docs batch 关闭）。运行完整的后端套件：
现在进入运行时验证阶段——e2e:full、rls_smoke、Docker gates、mobile-nav：
P136 漏掉了应用角色权限（app-role grants）—— rls_smoke 捕获到了该问题。正在检查 schema file 中关于 token 表的权限模式（grant pattern）：
修复 P136 授权缺失 —— 在 schema 文件的 §P136 部分添加 MFA 表授权 + 应用到实时数据库：
rls_smoke 13/13 已通过 —— 实时捕获（live catch）已修复。将其锁定以确保测试始终通过：
e2e 进展顺利。在它运行的同时，进行 Docker 静态检查和移动端导航探测：
我的 GRANT 拼接位置放错了（在 `CREATE TABLE` 之前）。现在将其移动到该小节的末尾：
e2e round 1: **81/81 clean**. Now the mobile-nav probe (verdict #99) + e2e round 2:
