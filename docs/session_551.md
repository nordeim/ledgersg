工作区完好。我来进行 git pull 并检查最新状态。
拉取成功 — 已获取 `docs/session_549.md`。上一次完成的 wave 是 **P271 (session 548)**，因此本次 wave 是 **P272 (session 550)**。正在设置 wave TODO 列表。
Context centered. P271 (session 548) is the last completed wave: backend 4628/4628, vitest 1348, e2e 86, badge 6062, schema v1.2.89. The read family is complete; build-side decisions remain REGISTERED. Now reviewing the P271 plan for outstanding items.
P271 计划已完全执行，没有未完成的交付任务——仅剩下处于 REGISTERED 状态的项目（业主决策）。现在让我审查核心文档以及 P270 计划中的未完成项目，然后设置环境。
worklog 的末尾显示的是较旧的条目——最新的内容肯定在顶部。我来检查一下 worklog 结构和 CHANGELOG 的顶部。
语料库已完全对齐至 P271。现在让我验证环境（服务可能在沙箱切换后没有保存下来）。
后端 (:8000) 和 Web (:3000) 服务存活；Redis 宕机。让我根据沙盒技能检查 PG 的状态，并启动 Redis。
PG 17 运行正常，并且 6379 端口正在监听 —— `redis-cli` 可能只是不在 `PATH` 中。让我通过仓库自带的工具验证一下 Redis，并检查 DB 版本。
Redis 运行正常 (ping 正常)。venv 位于 `/home/z/.venv`。我来验证一下两个数据库上的 schema 版本，并检查 venv 的 Django。
后端 venv：`apps/backend/.venv`，Django 6.0.11。现在验证两个数据库上的 schema 版本。
环境已验证：PG 17 (ledgersg_dev @ v1.2.89，测试数据库已就绪)，Redis 正常运行，backend :8000 运行正常，web :3000 已响应。现在进入审计阶段 —— 让我重新阅读 P270 计划中的遗留项，并审计最近的覆盖率读取系列变更。
P270 计划已完全执行，没有遗留任务。现在我来在后台启动 `mobile-nav` e2e 验证，同时审计代码。首先检查 e2e runner 的配置。
现在开始审计 read-family 来源 —— 首先是完整的 `coverage_service.py`。
已读取完整服务 —— read family 在所有五个粒度（grains）上均保持完整。现在让我审计 GET wiring 和 P271 web 的变更（dialog + hook）。
GET wiring 已验证。现在是 P271 web 的更改——对话和 hook。
找到了一个重要的审计候选对象 —— Web 声明表单（第 83-95 行）：它硬编码了 `evidence_ref: "DECLARED-" + ref`（一个合成的、伪造的证据字符串）和 `submitted_at`，并将 `document_date` 硬编码为没有输入字段的今天。让我检查一下 vitest 测试锁定了什么，以及 API 指南对此的记录。
`r3` 测试固定了 payload，但从未检查 `evidence_ref`/`submitted_at`/`document_date` —— 这种伪造行为未被固定。让我检查一下 P271 hook 的变更以及 `e2e` coverage spec，然后通过 live scratch reproduction 验证这一发现。
e2e 运行未产生输出 — 正在检查它是否已启动。
E2E 正在运行（约 8 分钟）。在它运行的同时，让我通过一个实时的临时重现（pytest 模式——根据 P271 环境教训）在源头验证这一发现。
E2E 运行正常（已完成 5/86）。现在开始进行初步重现 —— 首先是 P271 模块的 fixture 惯用法。
已获取 Fixture 惯用语。正在编写用于本轮发现的草稿重现——即 Web 声明表单的制造臂（fabrication arms）。
**发现了一个更深层次的 bug**：Arm B 发送了 `evidence_ref: None`（如实的 null），但该行却显示为 SUBMITTED ——因为 `_bounded` 执行了 `str(payload.get(...))`，这会将 JSON null 强制转换为字面字符串 `"None"`，而这个字符串为真值（truthy）！一个 null 类型的 `exclusion_reason` 也会变成 `"None"` → 从而产生虚假的 EXCLUDED 状态。让我扩展一下草稿（scratch）以演示每一个 null-coercion 的转化路径。
**全部六个分支已在源代码中实时验证。** 发现已确认 —— 读取系列 (P268-P271) 使读取变得真实；声明写入接缝 (write seam) 仍然是 P263 证据原则的最终堡垒：

- **Web 分支**：表单硬编码了 `evidence_ref: "DECLARED-{ref}"`（合成的） → 读取为 SUBMITTED，绿色全绿提示在无证据情况下触发，DECLARED 状态无法从 UI 触达；硬编码的 `document_date=today` → 针对 P256 类型化拒绝的过去期间。
- **后端分支**：`_bounded` 的 `str(payload.get(...))` 强制将 JSON `null` 转换为字面量字符串 `"None"` → 伪造的证据 (SUBMITTED)、伪造的排除 (EXCLUDED，绕过了 P264/A06 的理由要求)，以及基于 ref `"None"` 的行。

现在进行常规重新验证。Django 6.1 的实时检查：
Django 6.1 仍处于上游阻塞状态（根据指令已跳过）。现在对常设审计报告 11–15 以及 PR1/PR3 行进行针对性检查：
所有常规行均保持不变（位于 :668 的 F7 门限，位于 :278 的共享 `_matched_counter`，仅 JSON 渲染器，"No DDL, ever" 回退，精确匹配对账，位于 :4615 的 `link_cash_evidence`，声明竞争保存点已在完整服务读取中重新读取）。正在检查 e2e 进度：
E2E 34/86 绿色。在制定计划前，让我扫描一下代码库中是否还有其他相同强制类型（coercion class）的 `str(payload.get(...))` 模式：
Coercion 类的作用范围恰好是 `_bounded`（第 627 行）——其他所有 `str(payload.get(...))` 调用点要么会进入类型化的拒绝分支，要么已经是 null 安全的。正在删除草稿并编写 P272 计划：
计划已保存。现在进入 Wave A1 —— 后端 RED 模块（TDD）。正在编写 null-honesty gate：
**RED 已确认：6/7 失败**，全部属于 fabrication 类，而实际字符串控制则通过。现在进行 A2 —— GREEN 修复：
**绿灯 7/7。** 正在运行系列回归（peppol + gst）：
两个家族均为绿色（peppol 186，gst 818）。现在进行 A3 阶段 —— vitest RED。先读取测试模块的设置：
现在让我检查一下该 hook 的 `declare` payload 类型，然后再编写 RED rows：
Payload 类型是灵活的 (`Record<string, unknown>`)。正在编写 P272 RED 行并针对新的必填日期输入更新 r3：
已确认红色 —— 让我检查一下具体是哪三个失败了，并加强 `w3`（它必须在日期字段上失败，而不是在空表单上）：
w3 轻松通过了——现将其加强，以便在 pre-fix 状态下正确触发失败（已填写 `ref` 和 `counterparty`，`date` 为空）：
**RED 已确认：4 项失败** (r3, w1, w2, w3)。现在进行修复 —— 诚实声明表单：
**绿色 13/13。** 现在完整的 Web 门控 —— vitest 全量、tsc、eslint：
vitest **1351/1351**（新增 3 个），tsc 为 0，eslint 0 错误（有 4 个已知警告）。正在检查 e2e 运行：
**E2E 86/86** —— 但这已经过时了（是在修复对话框之前启动的）。现在正在运行修改后的 E2E，同时我进行文档工作（以避免 session-548 的后台冻结）：
P272 附录已完成。现在处理 DEPLOYMENT.md 第 13 节 —— 操作员行和预期计数：
在 e2e 运行的同时（为避免 `session-548` 卡死，必须保持为轻量级文本操作），让我来更新 `DEPLOYMENT` 的 `P272` 操作员说明：
现在后端 Docker 服务脚本版本号已更新 (2.31.0 → 2.32.0)：
版本链正确。现在是 `docker/` 系列 —— 运行器的预期行和 `z-summary`：
Badge 计算规则：backend + vitest + e2e (4628+1348+86=6062)。P272 预计：4635+1351+86=6072 —— 稍后将进行测算。在 e2e 完成的同时，我先更新一下 sandbox SKILL 的经验教训（不含计数部分）：
E2E 17/86。继续处理 z-sandbox SKILL 的课程：
现在处理 P272 截图脚本 —— 复制 P271 模式：
截图脚本已就绪。让我检查一下 .env.example 的检查模式：
环境检查零偏差。现在是海报 —— 正在重新调整 P271 的行：
海报已重新定位。正在监控 e2e：
**变更后 e2e: 86/86** —— 第 37 次连续移动端导航验证。现在是后端认证运行：
4628 个通过 + 7 个失败 = 已收集 4635 个（4628 + 7 个新增）。预计会出现 Wave-D 之前的语料库门（corpus-gate）失败，但需要检查 mypy slice —— 这可能是我的新模块：
ratchet 检测到我的新模块 +1 (3429 > 3428)。正在查找类型错误：
Module green, ratchet HOLDS at 3428. Now Wave D — the corpus re-pin. First the manifest:
z-summary 需要其 P272 行 + session_550 指针：
现在将 P272 上游行添加到 z-summary 中（在 P271 行上方）：
现在是 Docker 运行器的预期行：
已重新调整 Runner。现在运行完整的 corpus gate family，以查找所有剩余的表面积：
17 个 pre-Wave-D 语料库失败 —— 即计数相关部分。让我精确地定位每一个：
所有站点已识别。正在编写重置锁定脚本（临时脚本，按惯例不提交）：
现在进行 CLAUDE.md 版本单元格和计数行对齐：
Now the CHANGELOG 3.100.5 entry at the top:
现在检查 `z-sandbox SKILL` 的 lessons 部分（CHANGELOG 承诺了三个 P272 lessons）：
z-sandbox SKILL 的 vitest 分支预期行也需要更新：
相关检查指出了具体的区域。正在修复它们：
临时重置脚本触发了 `scripts lint` 检测——其工作已完成，因此予以删除（根据既定先例，该脚本无需提交）：
Scripts gate 已通过。现在开始进行 lint 和 ratchet 门禁测试：
mypy 0/0 ✓. Now the warnings-ratchet:
警告棘轮 196/196 ✓。现在进行 C1 —— 截图捕获：
演示数据和已验证的用户已存在（12 个文档，1 个返回结果）——substrate 脚本的 verify 步骤只是在已验证的常驻数据库上无法进行幂等性处理（no-ops）。截图脚本通过 UI 登录，运行正常。正在捕获：
所有 7 个捕获 + 实时 `translate` 探测已确认。PIL 验证：
C1 已完成 — 7 张已验证的捕获件。Schema + census 持续验证中，然后进行最终认证：
**FINAL: 4635/4635 passed, ZERO-SKIP.** All gates green. Now the wave logs — worklog entry, session log, completion report:
预期的变更集。现在开始记录 worklog 条目：
现在处理会话日志和完成报告：
两个日志已保存。正在进行安全系列的最终验证运行（日志文件在最后一次之后已更改）：
**1604/1604 green.** 最终代码审查 + 提交：
提交 `ed8ab76a` 已完成。现在进行 SSH-wrapper 推送——先进行 key 设置，然后进行 dry-run：
Dry-run OK —— 这次 key 加载正常。正在执行实际推送：
Push verified — remote main at `ed8ab76` == local HEAD. Shredding my key copy:
## P272 (session 550) — 已推送到 `main`，commit `ed8ab76a`（33 个文件）

**认证：** backend **4635/4635**（4628 + 7，ZERO-SKIP）· vitest **1351/1351**（+3）· e2e **86/86**（变更后实测全跑 — **第 37 次**移动端导航无 Tailwind v4 bug 证明）· tsc/eslint **0** · mypy **0/0 + 3428/3428**（+1 捕获后，pin 保持）· ruff ×3 **0** · warnings-ratchet **196/196** · badge **6072** · schema HOLDS **v1.2.89** · census HOLDS **48/157**（双库实测）。远端 == 本地 HEAD，密钥已销毁。

**修复内容（TDD，RED 先行）：** 读取家族（P268–P271）已全部诚实，但**写入接口**仍在伪造状态——(a) 后端 `_bounded` 的 `str(payload.get(...))` 把 JSON `null` 强转为字面量字符串 `"None"`：`evidence_ref: null` → 伪造 SUBMITTED、`exclusion_reason: null` → 伪造 EXCLUDED（并绕过 P264/A06 的 OUT_OF_SCOPE 理由要求）、`document_ref: null` → 以 "None" 为 ref 键行；修复后 null 与缺省键语义一致（存 NULL / 诚实回退 / 类型化拒绝）。(b) Web 表单伪造的 `DECLARED-{ref}` 合成证据字符串退役——新增操作员自己的单据日期输入（必填）与可选的 IRAS 提交参考号输入，无参考即诚实的 DECLARED 状态。

**现场验证：** 临时复现六臂全绿（已捕获后删除）；7 张 PIL 校验截图；.env.example 零偏移；Django 6.1 仍上游阻塞（按指令跳过）；z-mirror 等待您的反馈。

关键工件：[P272 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P272.md) · [完成报告](/home/z/my-project/ledgersg/docs/P272_session550_completion_report.md) · [会话日志](/home/z/my-project/ledgersg/docs/session_550.md)。

REGISTERED 项（build-side 决策、手动行证据升级接口、cohort 模型等）待您指示。
