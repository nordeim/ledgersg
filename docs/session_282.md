The workspace survived. Let me refresh from remote and check the exact state.
上一个会话实际上已经完成了 P134 并进行了 commit + push（`origin/main` 位于 `dfd3933b`）。让我刷新并验证一下当前状态，然后检查存在哪些 session 文档。
Pull 引入了包含新 commit 的 `session_280.md`。让我看看有什么新变化并阅读关键文档。
完整情况现在清楚了：**P134 已完成并推送**（`dfd3933b` + 后续日志提交 `ce0acd3a`）。本次新会话为 **session 281 / sprint P135**。我来制定 TODO 计划，并从 P134 计划的 forward register 中确定 P135 的范围。
当前登记册已完全确定。执行 P134 后的集合为：H-01 live half（不可执行）· H-02 MFA（长期）· **H-03 的导出消费者分支（高，可执行）** · F-05 deep half（架构相关）· **M-05 canonical hosts（中等，可执行）** · **I-03 30-day issuance duty（信息性，可执行）** · Docker live proof（无 daemon）· IRAS API（长期）。

P135 范围：**Leg A = H-03 的分支 · Leg B = M-05 · Leg C = I-03** —— H-02 需要专属的冲刺（sprint）（根据审计路线图为 1-2 个冲刺；今日不作为第三个分支仓促推进）。现在让我来验证一下环境。
四项服务均已启动。在做出任何修改之前，让我先重现完整的基线（固定惯例）。首先是 AGENTS.md 中的基线规范：
Backend baseline: **2292 passed** — exact match. Now the web gates:
vitest: **945/945** — exact match. Now ruff + mypy ratchet:
Ruff clean，但 mypy 返回 0 是错误的——计数统计肯定不对。让我检查一下规范的 mypy 调用：
mypy 显示为 675，但预期的 ratchet 是 683 —— 这很可能是一种不同的标准调用方式。让我来找一下：
存在标准的棘轮机制：`scripts/mypy_ratchet.py`。我来正确地运行它：
已匹配规范棘轮值 683/823。现在进行 env 扫描 + 移动端导航检测（第 95 个判定结果）：
**基准已完全重现：2292 · 945/945 · tsc 0 · eslint 0/0 · ruff 0 · mypy 683≤823 · env 零漂移 · 移动端导航 17/17 — 第 95 次判定：无 TailwindCSS v4 漏洞。**

现在进入验证阶段 — 对照代码库验证这三个 P135 候选方案。Leg A 先触发 (H-03)：
No dedicated F5 CSV export exists — the consumers are the serializer, panel, filing envelope, and amendment path. Let me read `generate_f5`, `file_return`, and the filing gate precisely:
来自 `COMPUTED` 的 RED-first 测试已在 P125 中存在。剩下的待办事项是 **envelope/audit propagation** 和 **runbook note**。让我精确评估一下具体差距：
P124 的笔记已确认。现在让我检查 P133 的审计覆盖率普查 —— 以查看 gst-filing 的 audit row 是否被统计为缺失：
P133 的覆盖率是 DB-trigger 级别的 —— 这是另一个层面的问题。让我检查一下 `gst.gst_return` 是否已被 trigger 覆盖（这将意味着 FILING 动作已经被审计了）：
`gst.return` 被 DB-trigger 审计过 —— 申报操作在数据库层面进行了审计。我来检查一下修正路径（计数重新计算）：
Leg A 已精确界定。现在让我研究一下 P130 `tax_point_warnings` 惯例（要镜像的内部结构）以及 GST 返回序列化器：
Leg B 验证 —— API 客户端基础推导和 dev host 的结构：
M-05 的形状很清晰。现在进行 Leg C (I-03) 验证 —— 30天开具职责 + 现金折扣字段：
在审批路径上不存在 30 天强制执行。已存在行级折扣；无发票级现金折扣字段（注册前瞻）。现在让我阅读 C1 设计的发票审批流程：
现在是 I-03 的开票视图信封结构：
两项审批接口均依赖 `InvoiceDocumentDetailSerializer` —— 这是合理的单一切入点。我来验证一下这些序列化器的使用范围（详情 vs 列表）：
三部分已全部验证。我来读取序列化类结构以及 P120 测试规范（针对 RED 套件模式）：
三部分均已针对代码树验证完毕。在撰写 P135 计划之前，现在先梳理完整的内部格式章节结构：
发现：序列化器**已经有了 `warnings` 字段**（P108/E 法定警告）。让我来阅读一下 `get_warnings`：
`warnings` 列表（普通字符串）在每一个 GST envelope 上都已存在 —— A 部分是精准追加。现在检查 invoice serializer 的对应部分：
三个组成部分已在代码树中完全验证完毕。让我检查一下 DEPLOYMENT 中关于 runbook 位置的 P125 说明：
Shell 界面是挂载点。已收集所有验证数据 —— 现在开始编写 P135 计划：
Plan saved. Now **Leg A — the RED suite**. Let me read the P125 test file for the REVIEWED filing fixtures to mirror:
正在编写 Leg A RED 测试套件：
**A 部分红色（未通过）：4 个失败 / 1 个通过** —— 由于正确原因（缺少条目）导致失败；静默测试通过（设计准则，P124 规范）。现在进入 GREEN（通过）阶段 —— 单一接缝修改：
**Leg A GREEN: 5/5.** Checking for regressions in the existing warnings-asserting suites:
Leg A complete. Now **Leg C RED** — first check the `create_test_invoice` helper signature:
RED 原因正确（`KeyError: 'warnings'`）。修复 fixture 引用 —— 在本地添加 draft-with-lines fixture：
**Leg C RED: 5/5** 全部因正确原因失败。接下来进入 GREEN 阶段 —— 序列化器新增内容：
C部分绿色通过，但草稿测试传递了默认的 `approved_at` 而不是 `NULL` —— predicate pin 并没有真正测试未批准的形状。正在修复 helper：
两项后端测试套件均已 **GREEN: 10/10**。现在执行完整后端回归扫描 + ruff：
**完整后端：2302 通过 (2292+10) — 零回归。**接下来是 **Leg B (M-05)** — Web 的 origin-mismatch 警告。首先导出 API base seam：
接下来进行 RED vitest 测试套件。先检查一下 P134 组件 + 测试约定：
组件已设计。让我查看一下 shell 的渲染以确定挂载点：
挂载点位于 `<main>` 的顶部。先编写 RED 测试：
RED 已确认。接下来是该组件：
测试全部通过。现在将其挂载到 Shell 中：
现在进行 web 质量门禁 — tsc, eslint，接着是完整的 vitest：
React 19 lint 标记了 effect setState。更规范的做法是使用 `useSyncExternalStore` —— 无需 effect，且天然支持 hydration-safe：
完整 vitest 测试套件：
**完整 Vitest：950/950。** 三项任务全部通过。现在开始文档/语料库批次——优先更新清单（P133 规范）：
Bumping the manifest first (house rule):
正在使用一个脚本更新所有固定界面：
Corpus gate green. Updating the sandbox skill §8 numbers:
现在是 DEPLOYMENT 批次 —— 前言 + 申报人操作手册 + 规范主机说明。阅读头部区域：
现在处理 §9 中的 canonical-host 开发运行手册说明：
我来修改关于 `e2e` 覆盖的一条不严谨的表述（属于 Node 端调用，不涉及浏览器 Cookie）：
.env.example 单行代码（仅注释）：
Env sweep clean. Now API_CLI_Usage_Guide.md:
现在开始处理 CHANGELOG：
现在是 AGENTS/CLAUDE 头部内容：
接下来是那两张海报：
海报已完成。现在重新运行 doc-truth 门禁：
All doc-truth gates green. Now the runtime verification round. Finding the canonical invocations:
现在进行 rls_smoke —— 启动 :8001 app-role 实例并运行冒烟测试：
rls_smoke: **13/13 as ledgersg_app**。终止 8001 实例，然后运行 e2e:full（带有 log-truncation 惯例）×2：
第一轮 81/81。第二轮：
e2e:full ×2：**81/81 两次均为首跑无误**。现在进行 mypy 棘轮检查和 mobile-nav（第 96 次）：
mypy 683≤823 · **mobile-nav 17/17 —— 第 96 次判定：无 TailwindCSS v4 漏洞。**接下来进行 Docker 静态门控：
p110: 14/14 · **全量 pytest 第二轮：2302**。正在检查 Docker 守护进程的可用性（实时验证约束）：
标准情况：无守护程序（已注册转发）。现在开始截图 —— session-281 设置。正在读取 P279 捕获脚本以供适配：
正在编写 session-281 截图脚本：
已捕获全部 8 个。进行像素级校验：
The model isn't vision-capable here — the pixel-density verification plus content-based DOM waits stand as the proof (consistent with prior sessions). Checking the CLAUDE.md version line convention:
现在是 worklog 条目：
现在是 session_281.md 日志 —— 参照 session_279 的规范：
进行最后一轮 doc-truth 清理，然后提交：
更改集已验证且完整。现在是 SSH wrapper push 约定：
Wrapper 约定已理解。现在进行提交。暂存除 P133 一次性辅助脚本之外的所有内容：
Shim 已就绪。执行推送流程——密钥放入临时文件、进行 dry-run、正式 push、销毁数据：
Dry-run verified. Real push:
推送已验证 — 远程仓库 `main @ 716e55d == 本地 HEAD`，密钥已销毁。最终的 TODO 清理：
**P135 / session 281 已完成并推送** —— 续接之前的 sprint：P134 已经完成并推送（`dfd3933b`），因此本次会话执行了 P134 前瞻登记中的可执行余项 —— **警告信封传播 (the warning-envelope propagation)**（三个腿，TDD RED-first，零 DDL —— schema v1.2.30 保持不变）：

- **H-03 的信封腿（高危）**：旧回退硬警告现在通过一个接缝（`GSTReturnDetailSerializer` 法定的 `warnings` 列表）在每个返回信封（detail / generate-recompute / file / review / pay）上传递；加上申报者手册（DEPLOYMENT §12.8）。
- **M-05 的 UI 部分**：Shell 上的 `OriginMismatchWarning`（http-guard，hydration-safe store read）+ §9 中的规范主机对 (canonical-host pair)。
- **I-03**：发票详情序列化器上的 IRAS 30 天开票义务披露；现金折扣部分如实向前登记。

**验证矩阵（全部执行）：** 后端 **2302 ×2** · vitest **950/950** · tsc/eslint/ruff 0 · mypy 683≤823 · e2e **81/81 ×2** · rls_smoke 13/13 · 语料库徽章 3333 · doc-truth 45 · 移动端导航 **17/17 —— 第 96 次裁决：无 TailwindCSS v4 bug** · 截图 1328–1335 像素已验证。

**已推送：** `origin/main @ 716e55d` 通过 SSH wrapper —— 密钥已销毁。

关键交付物：[P135 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-08_P135.md) · [session_281.md](/home/z/my-project/ledgersg/docs/session_281.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md)

**下一步（P136 登记项）：** H-02 MFA/TOTP —— 长期登记项的首个，值得其专属的 sprint/计划（根据审计自己的路线图为 1–2 个 sprint）；然后是 H-01 live half（需要 Storecove 凭据）、F-05 的深层部分、I-03 的现金折扣显示部分。
