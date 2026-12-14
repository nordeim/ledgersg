仓库已存在。让我先同步它，并检查当前的工作状态。
已同步 —— 上一次拉取操作新增了 `docs/session_421.md`。现在让我来为此多阶段任务制定计划。
上下文已恢复：P210 已交付并推送（commit 6e4f0aff）；当前会话为下一阶段（P211）。现在开始仔细阅读核心文档。
Much of the standing infrastructure exists (docker/, .env.example, vitest/playwright configs). Let me check the four independent audit reports and the current environment state.
所有五个服务均在运行中 (PG 17, Redis, backend :8000, rls :8001, web :3000)。正在验证健康状况，随后将验证四个独立的审计报告。
环境已完全验证。现在开始读取四份独立的审计报告。
Prior waves P206–P210 closed nearly all audit findings. Let me check reports 2–4's findings to identify what remains open.
所有审计发现已在 P206–P210 阶段关闭，除了 dev-posture 系列（根据所有者的常设指令已忽略）、R9-L6（已搁置）以及 F-09 —— 队列外的 MFA/安全通知。至关重要的是：本次会话的消息中包含了 AgentMail SMTP 凭据（“对配置电子邮件通知有用？”）—— 这正是解决 F-09 所缺失的部分。在决定 P211 计划之前，让我先验证一下代码中关于电子邮件/通知的功能实现。
P211 的范围已清晰：F-09（带外 MFA/安全通知）—— 自其所有者 SMTP 端（现已提供 AgentMail 凭据）以来，一直处于待办状态的前行记录项。让我详细检查 MFA 服务站点。
P211 的范围已确定（F-09 通知波，schema 版本 v1.2.65）。在制定计划之前，让我先确认标准的测试命令并启动基准矩阵（baseline matrix）。
基准测试正在运行。在测试运行期间，让我来验证 CLAUDE.md 和 README 中的状态界面。
Baseline at 73%. While it completes, let me examine the env-sweep gate mechanics (needed for new SMTP knobs).
**Baseline re-proven: pytest 3726/3726 — the P210 matrix reproduced exactly, zero flakes.** Now finalizing the pre-plan validation details.
已确认所有约定。现在开始编写 P211 修复计划。
现在正在编写 RED 模块 (TDD-first)。首先让我检查一下我将针对其进行断言的现有测试约定/辅助函数。
现在正在编写 RED 模块：
让我重构测试模块使其更整洁——恢复代码可以直接从 `confirm_enrollment` 的响应中捕获。
Now measuring the RED state:
RED 已测量：**12 个失败 / 1 个通过**（census-holds 行已通过 —— 该 rung 未添加任何对象）。该错误也揭示了 env-sweep 脚本。让我检查一下。
Env-sweep 契约已明确。现在转向 **GREEN** —— 从 schema rung 开始。首先是 schema 文件修改：
Now applying the schema edits:
Now the model registry:
Now the notification service and templates. First the templates:
Now the notification service:
Now patching the four call sites:
The first edit applied but the other two didn't. Let me check and apply the remaining two:
接下来是 webauthn twin 的 lock site：
All four sites patched. Now applying the schema rung to the live test/dev DBs:
已应用 Rung，census 持有 42。现在进行 Leg C —— 生产环境 SMTP 配置项：
现在进行 .env.example 行（后端 + 根索引）：
Now the root index:
Now the DEPLOYMENT.md ladder row and §12.4 rewrite:
Now the §12.4 rewrite:
现在进行 pin 扫描 (v1.2.64 → v1.2.65，在约 36 个门文件中)。首先，我先检查一下这些 pin 的模式：
The convention is clear (assert lines only). Writing the sweep script:
11/13 GREEN. Two fixes needed — the webauthn function name and verifying production.py:
House style allows the multi-line form; I'll make the test whitespace-tolerant instead:
Now fix the passkey lock test — prime the threshold like the p202 convention:
`production.py` 的注释中提到了 "AgentMail" —— 为了保持中立，我会删除提供商的名称，并保持配置项中性：
**全部 13 项通过 (GREEN)。** 现在进行 Leg D —— 实时 AgentMail SMTP 探针（凭据仅来自环境变量，绝不在输出中打印）：
SMTP handshake, login, and all three sends passed. The IMAP arrival check needs more time — retrying with a longer window:
**实况证明已完成 —— 所有三种通知格式的电子邮件都已发送至所有者的收件箱**（标记 P211-PROBE-21adc5d9a678，已交付 04:37:30-32）。探测脚本的 IMAP 等待时间太短了 —— 正在通过重试机制进行修复，然后销毁凭据文件：
The probe re-run still can't find its marker — let me verify the IMAP SEARCH syntax against the first batch (which definitely arrived):
Both batches delivered (6 messages total) — the failure was the server rejecting the `HEADER Subject` search syntax. Fixing the probe to use the supported `SUBJECT` form:
**Leg D 已通过 — 供应商凭证已销毁。** 现在开始进行全面的影响矩阵测试。正在后台启动 `pytest`：
The sweep's regex caught my comment's example syntax — rewording:
The tests pin caught +6 — my module needs typing fixes:
mypy gates 已通过。正在运行 fallout pytest 的同时运行 web 门控：
Vitest 正在运行。在等待两个套件运行的同时，让我研究一下用于编写 P211 版本的语料库提升脚本约定：
预期的干预类失败。逐一检查：
现在是 p112 freeze（约定允许诚实地进行就地更新）：
The background vitest keeps dying with the shell session — running it synchronously:
vitest 1314/1314 (160 files). Re-running the full pytest matrix to confirm the fallout fixes:
pytest 3739/3739. Now the docker backend-stack gates and rls_smoke:
rls_smoke 17/17. Now restarting the backend daemons onto the remediated tree:
在 e2e 运行的同时，开始进行文档批处理。CHANGELOG 条目：
后台进程无法在工具调用之间持续存在——正在同步运行 `e2e:full`：
e2e:full 86/86. Verifying the mobile-nav family (the standing Tailwind v4 verdict):
e2e:full 已通过 86/86，包括 mobile-nav；我的重新运行失败，因为运行器在拆卸（teardown）阶段停止了其后端。正在检查后端状态：
移动端导航失败是因为我直接运行需要 `E2E_DEMO_EMAIL` —— 标准路径是运行器本身，它刚才**以 86/86 全部通过，包括移动端导航系列——常驻的 TailwindCSS v4 判定再次得到证实，无 v4 bug**。现在开始语料库更新（徽章 5126 → 5139）：
Corpus gate 4/4. Now the CHANGELOG P211 entry:
现在是针对 remediated tree 和 live DB 的实时验证：
实时验证已通过。现在进行截图——正在检查捕获约定：
Drawer-open verified mechanically. Now the remaining docs — checking CLAUDE.md status row and the sandbox SKILL lesson:
现在是 worklog 条目和 session_422 日志：
现在开始记录会话日志：
Now updating the plan's checklist to complete and re-running the key gates:
所有测试均已通过 (3739/3739)。正在准备提交：
工作区已清理。正在提交：
提交已完成。现在进行 SSH-wrapper 推送：
The paramiko ssh shim exists at `/home/z/my-project/bin/ssh` but isn't on PATH. Adding it:
Dry-run passed (negotiation output confirms the range). Real push:
P211 阶段已交付并推送。摘要：

## 已交付（提交 `a8ecd1ec`，已推送到 `main` 分支，远程已验证，密钥已销毁）

**本轮任务** —— 关闭 F-09，这是四份 2026-12-13 独立审计报告中唯一可操作未决行（“缺乏针对安全事件的带外通知... 请在 MFA_DEVICE_LOCKED、MFA_DISABLED、恢复代码使用时发送事务性邮件（以及 'N codes left'）”）—— 该行已通过 P207/P209/P210 等待所有者的 SMTP 端；而本会话提供的 AgentMail 凭据正是缺失的另一半：

- **Leg A** —— 模式层级（Schema rung）**v1.2.65**（仅限约束放宽，规模保持在 42/141）+ 模型注册表 + 锁定扫描（34 个门控文件）+ 更新清单行
- **Leg B** —— 通知服务 + 三个告警模板 + 四个调用点（TOTP 锁、passkey 孪生锁、禁用、恢复代码消耗并显示剩余数量），均基于经验证可用的 P197 发件箱（outbox）
- **Leg C** —— 生产 SMTP 配置（六个环境驱动参数，默认值与 Django 完全一致；开发环境未动）+ `.env.example` 行 + DEPLOYMENT §12.4 重写
- **Leg D** —— **实时 AgentMail 证明**：SMTP 登录、三次通知格式的发送、IMAP 到达检查——全部通过（已通过所有者收件箱验证；凭据仅限环境，事后已销毁）

**矩阵（Matrix）全部通过**：pytest **3739/3739**（TDD RED 12F/1P → GREEN）· vitest **1314/1314** · e2e:full **86/86**（包含移动端导航 —— **无 TailwindCSS v4 bug**，结论已重新验证）· ruff ×2 0 + 裸门控（bare gate） · mypy 锁定（pins）保持（3441/3441）· rls_smoke 17/17 · docker 门控 71/71 · 语料库徽章（corpus badge）**5139** · 环境扫描（env sweep）零偏差 · 实时发件箱证明 · 截图 2349–2356（验证了移动端抽屉对）。

交付物：[P211 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P211.md) · [session_422.md](/home/z/my-project/ledgersg/docs/session_422.md) · [CHANGELOG](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog](/home/z/my-project/ledgersg/worklog.md)。

后续登记（Forward register）：R9-L6（已挂起，取决于 ACRA）、R9-M2(a)（所有者政策）、开发姿态系列（根据现有指令已忽略）—— 四份审计报告的行现在全部关闭。建议下一步：将 AgentMail 配置为长期通知 SMTP（VPS 上的生产环境配置），并在您需要时进行下一次独立审计。
