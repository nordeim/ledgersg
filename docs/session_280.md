P133 core commit `c7d0ae3e` is already local HEAD. Let me check what remains: whether it was pushed, and the state of the docs batch items.
Remote has one newer commit (`66573f50 update session log`). Pulling it in and checking what it contains:
`66573f50` adds `docs/session_278.md` — the log of the follow-on session. The repo is now fully up to date. Let me review the key documents to understand the current state, starting with the freshest session logs and the P133 plan.
session_278.md is the raw continuation record of the P133 sprint — P133 is **complete and pushed** (`c7d0ae3e`, remote-verified). The current sprint is **P134**. Let me read the curated P133 log (`session_277.md`) for the registered forward candidates, plus the worklog head and the P133 plan.
P133 已完全落地。现在根据登记册，本次会话为 **session 279 / sprint P134**。候选推荐：F-01 option (2)、F-05、M-02 rider、H-01 live half、H-02 MFA。让我来制定计划并检查环境状态（沙箱回收——服务可能已停止）。
All four services survived: PG 5432, Redis 6379, backend :8000 (200), web :3000. Now reviewing worklog head, P133 plan, and core doc heads to confirm conventions:
核心文档已重新确认。标记待办事项 1 已完成。在进行任何修改之前，现在正在复现完整基准（固定惯例）。让我先确认一下规范的 `test invocations`：
Backend baseline: **2266 passed** — exact match. Now the web gates:
The mypy ratchet needs the canonical flags. Checking the convention:
All quality gates green. Now the env sweep + mobile-nav probe (the 93rd verdict):
**基准已完全重现：pytest 2266 · vitest 939 · tsc 0 · eslint 0 · ruff 0 · mypy 682/823 · env sweep zero drift · mobile-nav 17/17 —— 第 93 次判定：无 TailwindCSS v4 错误。** 现在进入审计阶段 —— 从两份报告中读取 P134 候选登记项：
The register is clear. Now validating each P134 candidate against the codebase. Starting with F-05's site — the tenant-context middleware:
F-05 structure confirmed. Now finding the non-DB I/O call sites (PDF/email/AP) that ride inside the request transaction:
H-01's code half was reconciled in P119/P129 — only the live receipt remains (not executable here; stays forward). Now validating Leg B's surface — the allocation serializer and the payment view:
All validation complete for the three legs. Checking the API guide's allocate section and DEPLOYMENT §13 ladder conventions for the docs batch sizing:
All legs validated. Now writing the P134 remediation plan (house format). First, the corpus manifest conventions:
Now let me study the P133 plan's full structure to mirror the house format:
所有惯例均已映射完毕。现在开始编写 P134 阶段的计划：
计划已保存。现在正在执行 **Leg A RED-first** —— app-role timeout gate。我来检查一下 P133 的 static-gate 测试约定以进行参考：
Now writing the Leg A RED test file:
RED confirmed: 5/5 failures as intended. Cleaning up one awkward leftover in the test (an unneeded importorskip):
Let me verify the edit didn't corrupt the file:
文件完好。现在是 PDF 时间预算触发器测试 (A2)。让我检查一下现有的 PDF 测试约定：
PDF 预算 + census pins 已变绿 (2/2)。现在开始 GREEN rung —— 首先，确定 schema 尾部的确切结构：
Now the GREEN edits — the v1.2.30 rung. Applying the three schema edits:
Schema edits landed. Now applying the rung to the live cluster (the two ALTERs directly — never the full file):
PG's SHOW normalizes '60s' to '1min'. Fixing the test to use the unambiguous milliseconds form:
**Leg A GREEN: 7/7.** Now Leg B — the filed-period blocking semantics. First, study the P130 crossing test conventions for the RED suite:
Key discovery: the P130 test `test_the_move_itself_still_happens` pins the old never-block doctrine — it will need an in-step contract update (this sprint IS that deliberate product call, registered in the P133 plan's §4). Writing the P134 RED suite first:
9 failed, 2 passed — but the no-crossing test should pass on current behavior. Investigating:
All RED for the right reasons (the parameter/field don't exist yet). Now the GREEN — starting with the typed exception:
现在是 payment_service.py 中的服务关口：

本地仓库目前与远程同步，且 P134 sprint 的工作尚未完成：Leg A 测试以及 schema 修改已应用，Leg B 类型化异常（typed exception）已提交，但 `payment_service.py` 的服务门控（service gate）编辑尚未落地。让我阅读 P134 计划以重构完整的 sprint 范围。
P134 计划已完全重构。现在让我来检查环境状态 —— 服务可能已经停止了（沙箱回收）。
后端和 Web 服务器仍正常运行。我来使用 Python 检查 PG/Redis（标准方式）并定位 venv。
四个服务都已正常。现在我来核实一下 Leg A 的状态 —— 实时 app-role 的超时设置以及测试套件的状态。
The live rung is applied. Now let me verify the Leg A tests still pass and check the current test files' state.
Leg A 已通过 (7/7)。现在正在检查 Leg B 的状态 —— 类型化异常的差异以及 RED 测试套件的预期。
现在开始 GREEN 实现。让我阅读 payment service 的 allocate 路径——即 P130 crossing 区块。
现在让我研究一下视图和序列化器，以及 `_warn_tax_point_crosses_filed_return` 辅助方法。
现在我已经掌握了全面信息。让我检查一下 `LedgerSGException` 基类以及自定义处理器，以确保 `details` 能够渲染到 `envelope` 中。
处理程序渲染的确切信封已通过测试。现在让我检查一下 `payment_service.py` 中的当前导入，并应用 GREEN 服务关卡。
现在正在应用 Leg B GREEN —— 首先是服务网关：
Now the crossing block — the typed refusal gate plus the acknowledged marker:
现在，这个 flag 正在通过 `create_with_allocations` 的两条路径进行传递：
Now B3 — the three serializer surfaces:
现在处理视图逻辑连接 — `PaymentAllocateView` 转发了该 flag：
receive/make 视图已经传递了 `serializer.validated_data`（其中现在包含该字段）。正在运行 Leg B 测试套件以查看 GREEN 状态：
11 个测试通过 8 个。让我查看一下剩余的 3 个 `create-path` 失败：
The create path hits the GST period lock at payment creation — the crossing is unreachable if the return is filed first. Let me check how the P130 suite handled this exact situation:
让我检查一下 `create_received` 实际上使用什么作为日记账分录日期 —— 周期锁定决定了可达性：
The create-path crossing collides with the GST period lock at the payment's own creation entry. Let me verify the lock's exact trigger point in the journal path:
The structural discovery is clear: the payment's creation entry posts at `entry_date = payment_date`, and `JournalService.create_entry` runs `assert_not_gst_locked` on every entry — so the create-with-allocations path in a filed world is refused by the **statutory period lock** (the earlier, stronger gate) before the allocation leg. The crossing window predicate is identical to the lock's. The plan's "bypass hole" premise is false at today's tree — the create path is already sealed.

The honest contract: pin the statutory-lock refusal (no orphaned payment), pin that the acknowledge flag does NOT bypass the statutory lock, and keep the flag plumbing as defense-in-depth. Rewriting the create-path tests to pin the true contract:
更新模块头部以记录该发现：
Leg B backend 11/11 GREEN. Now checking the P130-era doctrine tests that pinned the old never-block behavior — they need in-step contract updates:
The four P130 tests call `_allocate` without the flag — they now hit the refusal. Per the registered deliberate product call, these need in-step updates (the acknowledged retry preserves the P130 semantics). Let me check the P130 helper's shape:
前两次修改已生效；endpoint 的那次修改存在歧义。让我针对第 310 行的 crossing endpoint 测试进行定向修改：
两个测试套件均已通过（18/18）。让我检查一下其他可能需要该 flag 的 `allocate()` 调用位置：
所有调用点均已覆盖。正在运行完整的 banking 和 invoicing 测试套件以检查是否存在回归问题：
Now Leg C — the audit-emit metrics seam. Reading the `emit()` method and health endpoint:
接下来是 Leg C —— 先写 RED 测试。让我查阅一下现有的健康检查测试规范：
正在写入 Leg C RED 测试套件：
RED 状态已确认（该模块不存在）。现在进入 GREEN 阶段——首先是 counter registry：
Now C2 — the emit wiring in `audit_event_log.py`:
Removing the redundant module-level import (the local one inside `emit()` is the used one):
Now C3 — the health surface:
Leg C GREEN: 8/8. Now Leg B's web half (B4). Locating the payment surfaces in the web app:
现在我将实现 web 这一侧。首先是 `ApiError` 的 code/details 底层实现：
让我简化为 `parameter properties`（原始模式，最小 diff）：
现在处理 zod schemas —— 两个输入 schema 中的 flag，以及 409 详情 schema：
现在将 `typed-409` details schema 添加到 `tax-point` block 旁边：
现在处理 hooks —— `flag` 在 `allocate` payload 上流转，且 `typed-409` 跳过了通用 `toast`：
现在处理表单。我先查看表单的完整结构，然后构建共享的 confirm 组件：
现在正在创建共享的 confirm 组件：
Now wiring it into the receive form:
现在是 vitest 测试。正在读取现有的表单测试约定：
现在将 P134 confirm-retry 测试添加到两个表单测试文件中：
The cancel button needs its testid. Updating the confirm component:
现在开始制作表单测试。首先检查其测试文件的结构：
新的 `describe` 代码块位于现有 mock 的 `describe` 作用域之外。现通过正确的 `mock` 设置进行重构：
范围界定搞得太宽了。让我查看一下受影响的部分并进行精确修复：
make 测试很干净（mocks 处于 module 级别）。正在重新运行：
现在修复 `orgId` 作用域问题——在接收测试的 P134 describe 中添加本地常量：
找到了原因——测试的 `document_id` 值不是有效的 UUID（`"d-5555..."` 在 8 位十六进制数字段中仅包含 1 个字符），导致 zod 解析失败。正在修正为正确的 UUID：
两个表单套件均已通过。现在开始进行 web 质量门禁 —— tsc 和 eslint：
接下来是完整的 vitest 测试套件：
The test's `vi.mock` factory doesn't export `ApiError`, so `instanceof` crashes. Fixing both the mock factory and the contrast pairing:
刚才的修改导致嵌套结构出现了问题。让我来正确地查看并修复整个代码块：
现在重新运行完整的 `vitest` 测试套件以确认：
Full vitest: **945/945** (939 + 6 new). Now the backend quality gates — ruff and mypy:
ruff clean, 33/33。接下来是 mypy ratchet：
ratchet 顺利通过，但增加了 1 (682→683)。让我来找出多出来的那个错误：
The +1 is the new exception's `status_code` Literal assignment — the same accepted error class as its ten siblings in the file; the ratchet gate stays green (683≤823). Now the full backend pytest run:
12 failures — likely the in-step schema version pins not yet updated. Let me confirm:
这 12 个是 standing trap-list 版本锁定（rung 已落地；在中断之前，锁定的更新未生效）。我来检查一下 P133 是如何更新它们的：
模式已明确。首先验证 schema rung 的状态，然后更新所有 12 个 pin：
该 rung 已到位。现在正在检查 12 个 pin 断言：
`p91` 的失败需要 `DEPLOYMENT` §13 阶梯行（`docs batch`）。现在将 11 个 `version pins` 更新为 `v1.2.30`：
11 个 pin suites 全部通过（207/207）。正在运行完整的后端测试套件（第一轮，预期 2292）：
仅存在预期的 DEPLOYMENT-ladder 失败（该问题在 docs batch 中已关闭）。现在是 docs/corpus 批次——首先定位 manifest 和 P133 的数字：
Corpus numbers: backend 2266→2292 (+26), web 939→945 (+6), e2e 81, badge 3286→3318. Checking the corpus gate's pinned surfaces:
先提升 manifest (按照计划)，然后让 gate 定位每个 surface：
现在正在更新所有 7 个过时的界面：
Corpus gate 已通过。现在处理 DEPLOYMENT.md 的 §13 阶梯和 P134 前言：
现在正在编写 DEPLOYMENT 更新 —— P134 前导码、§13 阶梯阶梯，以及 §12.7 指标说明：
p91 已通过。现在处理 §12.7 的 metrics-seam 说明：
现在处理 API 指南 —— `typed 409` + `flag` + `health` 的附录。正在定位 `allocate` 部分：
P130–P133 的改动已包含在 version-line 的叙述中。正在编写 P134 版本头信息：
现在，在 P113 边界之前添加一个带有具体 409-retry 示例的 P134 补充章节：
现在是 CLAUDE/AGENTS 的文件头。正在检查当前的版本约定：
现在处理海报和沙盒技能编号：
qw4 已完成。现在处理沙盒技能 §8 的数据：
现在处理 CHANGELOG 条目：
现在进行 env sweep 和 Docker static gates 检查：
Env 扫查零偏差，Docker 门禁 25/25。现在开始运行时门禁——定位规范的 `e2e`/`rls_smoke`/`mobile-nav` 探针：
现在开始运行时验证环节。首先运行完整的 `pytest`（第一轮）：
后端 2292 ×2。现在进行 rls_smoke 测试（使用 app-role :8001 实例 —— 这正是 30s/60s 超时限制不能产生干扰的实时证明）：
`rls_smoke` 13/13 —— 新的 30s/60s 应用角色限制并未产生影响。现在进行 `e2e:full` ×2（在此之前已对 `/tmp/backend.log` 进行了截断）：
e2e 81/81 ×2，两次均正常。现在进行 `mobile-nav` 探测（第 94 次判定）：
移动端导航 17/17 —— 第 94 项判定：无 TailwindCSS v4 漏洞。接下来是第 279 会话的截图 —— 正在检查相关约定：
正在编写 session-279 截图捕获脚本（8 个常驻界面，1320–1327）：
已捕获 8 个中的 7 个。正在寻找真实的 `mobile-nav` 切换可访问名称：
已捕获全部 8 张截图。正在进行像素级校验（非空白、合理的非白比例）：
已通过像素校验。正在直观抽检两个具有代表性的截图：
统计数据和 DOM 等待校验已符合规范。现在正在运行 doc-truth 门控检查（claims-registry、schema-doc、hermetic）：
所有 doc-truth gates 均已通过。接下来是 worklog —— 正在读取当前 head 结构：
正在撰写 P134 工作日志条目：
接下来是 session_279 日志。正在检查 session 日志格式：
Writing the curated session_279 log:
对所有文档进行最后的完整套件运行，然后检查未追踪脚本的提交规范：
Capture scripts 已提交；p133 one-off rung helpers 保持 untracked（按照 P133 先例）。现在开始最后的 post-docs 全量运行：
清理完毕。在提交之前，对完整的变更集进行最终检查：
正在验证 .env.example 的状态（需求项 —— sweep 刚刚确认零漂移）：
`.env.example` 已被跟踪且无偏差 —— 现有的条目满足需求。现在正在设置 SSH 密钥和封装器以进行推送：
所有准备工作已就绪。正在暂存提交（不包括按惯例未追踪的 P133 一次性工具）：
57 files staged. Creating the commit:
提交 `dfd3933b` 已落地。现在开始处理推送——将密钥写入 `/tmp` 并使用 SSH 包装器：
Dry-run verified. Now the real push:
P134 冲刺已完成并已推送。以下是总结：

## 已完成工作 — P134 / 会话 279（中断会话的延续，已全部完成）

**恢复点：** 会话在任务 B 的服务阶段中断；工作区在所有四个服务（PG/Redis/后端/网页）均处于运行状态下保留了下来。所有基准在修改前均已复现（pytest 2266 · vitest 939 · tsc 0 · eslint 0 · ruff 0 · mypy 682≤823）。

**三个阶段，全部采用 TDD RED-first（测试驱动开发，先写失败测试）并转为 GREEN（通过）：**
- **任务 A — 请求事务防护栏**（审计 1 的 F-05）：app-role DB 超时阶段（`statement_timeout=30s` + `idle_in_transaction_session_timeout=60s`，模式 v1.2.30 — 仅限角色级别，未对任何表执行 DDL）+ PDF 路由时间预算触发器。7 个测试。
- **任务 B — 已归档期间阻断语义**（审计 1 的 F-01 选项 (2)）：类型化的 **409** `TaxPointFiledPeriodAckRequired`，其拒绝响应体即为披露信息；`acknowledge_filed_period` 标志贯穿三个序列化器、服务层和审计标记；**发现并固定了** CREATE 路径的法定锁（之前认为的“旁路漏洞”前提是错误的——法定锁早已查封）；两个支付表单上的网页确认重试（`FiledPeriodConfirm`）。11 个后端 + 6 个网页测试。
- **任务 C — 发送指标缝（emit-metrics seam）**（审计 2 的 M-02 补充）：进程本地计数器 + 健康状况 `audit_emit` 在 200 和 503 请求体上进行阻断（遵循可观测性中断陷阱：无基于数据库的指标）。8 个测试。

**验证矩阵（全部通过）：** 后端 **2292 ×2** · vitest **945/945** · tsc 0 · eslint 0 · ruff 0 · mypy 683≤823 · e2e **81/81 ×2** · rls_smoke 13/13（证明 30s/60s 边界从不生效） · 语料库徽章 3318 · Docker 静态关卡 · 文档真实性关卡 · env 扫描零偏移 · 移动端导航 **17/17 — 第 94 个判定：无 TailwindCSS v4 漏洞** · 截图 1320–1327 像素级验证。

**文档批次：** P134 计划、CHANGELOG、清单 + 7 个语料库表面、AGENTS/CLAUDE 头部（2.131.0）、DEPLOYMENT（前言 + §13 阶梯 + §12.7 指标段落）、API 指南 3.68.0（包含往返示例）、两个海报、沙箱技能、工作日志、[session_279.md](/home/z/my-project/ledgersg/docs/session_279.md)。

**推送已验证：** `origin/main @ dfd3933b == local HEAD`，通过 SSH 包装器，密钥在推送后已销毁。

关键交付物：[REMEDIATION_PLAN_2026-12-08_P134.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-08_P134.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md)

**后续步骤（P135 登记表）：** H-01 的实时半部分（需要 Storecove AP 凭证） · H-02 MFA/逐步验证（step-up） · F-05 的深层半部分（PDF 只读事务原则） · 现场手动 Docker 构建证明 · IRAS API 申报。
正在撰写 P134 工作日志条目：
接下来是 session_279 日志。正在检查 session 日志格式：
Writing the curated session_279 log:
对所有文档进行最后的完整套件运行，然后检查未追踪脚本的提交规范：
Capture scripts 已提交；p133 one-off rung helpers 保持 untracked（按照 P133 先例）。现在开始最后的 post-docs 全量运行：
清理完毕。在提交之前，对完整的变更集进行最终检查：
正在验证 .env.example 的状态（需求项 —— sweep 刚刚确认零漂移）：
`.env.example` 已被跟踪且无偏差 —— 现有的条目满足需求。现在正在设置 SSH 密钥和封装器以进行推送：
所有准备工作已就绪。正在暂存提交（不包括按惯例未追踪的 P133 一次性工具）：
57 files staged. Creating the commit:
提交 `dfd3933b` 已落地。现在开始处理推送——将密钥写入 `/tmp` 并使用 SSH 包装器：
Dry-run verified. Now the real push:
P134 冲刺已完成并已推送。以下是总结：

## 已完成工作 — P134 / 会话 279（中断会话的延续，已全部完成）

**恢复点：** 会话在任务 B 的服务阶段中断；工作区在所有四个服务（PG/Redis/后端/网页）均处于运行状态下保留了下来。所有基准在修改前均已复现（pytest 2266 · vitest 939 · tsc 0 · eslint 0 · ruff 0 · mypy 682≤823）。

**三个阶段，全部采用 TDD RED-first（测试驱动开发，先写失败测试）并转为 GREEN（通过）：**
- **任务 A — 请求事务防护栏**（审计 1 的 F-05）：app-role DB 超时阶段（`statement_timeout=30s` + `idle_in_transaction_session_timeout=60s`，模式 v1.2.30 — 仅限角色级别，未对任何表执行 DDL）+ PDF 路由时间预算触发器。7 个测试。
- **任务 B — 已归档期间阻断语义**（审计 1 的 F-01 选项 (2)）：类型化的 **409** `TaxPointFiledPeriodAckRequired`，其拒绝响应体即为披露信息；`acknowledge_filed_period` 标志贯穿三个序列化器、服务层和审计标记；**发现并固定了** CREATE 路径的法定锁（之前认为的“旁路漏洞”前提是错误的——法定锁早已查封）；两个支付表单上的网页确认重试（`FiledPeriodConfirm`）。11 个后端 + 6 个网页测试。
- **任务 C — 发送指标缝（emit-metrics seam）**（审计 2 的 M-02 补充）：进程本地计数器 + 健康状况 `audit_emit` 在 200 和 503 请求体上进行阻断（遵循可观测性中断陷阱：无基于数据库的指标）。8 个测试。

**验证矩阵（全部通过）：** 后端 **2292 ×2** · vitest **945/945** · tsc 0 · eslint 0 · ruff 0 · mypy 683≤823 · e2e **81/81 ×2** · rls_smoke 13/13（证明 30s/60s 边界从不生效） · 语料库徽章 3318 · Docker 静态关卡 · 文档真实性关卡 · env 扫描零偏移 · 移动端导航 **17/17 — 第 94 个判定：无 TailwindCSS v4 漏洞** · 截图 1320–1327 像素级验证。

**文档批次：** P134 计划、CHANGELOG、清单 + 7 个语料库表面、AGENTS/CLAUDE 头部（2.131.0）、DEPLOYMENT（前言 + §13 阶梯 + §12.7 指标段落）、API 指南 3.68.0（包含往返示例）、两个海报、沙箱技能、工作日志、[session_279.md](/home/z/my-project/ledgersg/docs/session_279.md)。

**推送已验证：** `origin/main @ dfd3933b == local HEAD`，通过 SSH 包装器，密钥在推送后已销毁。

关键交付物：[REMEDIATION_PLAN_2026-12-08_P134.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-08_P134.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md)

**后续步骤（P135 登记表）：** H-01 的实时半部分（需要 Storecove AP 凭证） · H-02 MFA/逐步验证（step-up） · F-05 的深层半部分（PDF 只读事务原则） · 现场手动 Docker 构建证明 · IRAS API 申报。
