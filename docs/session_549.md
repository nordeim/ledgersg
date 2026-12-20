工作区完好，P270 commit `6a1e2957` 已推送到远程。我来拉取并检查新文件。
`session_547.md` 刚刚从远程拉取（commit `4edb5462`）。现在让我按照指示，聚焦于最近的两个 session 日志。
上下文已压缩并重置。当前状态：**P270 (session 546) 已完成并推送** —— commit `6a1e2957`，后端 4613→4621，badge 6050，schema 保持 v1.2.89；`session_547.md` 是该周期的上游记录。下一个迭代是 **P271 (session 548)**。现在开始执行。
P270 计划和报告已内化。现在的登记状态：read family 已完成（P268 period/extras → P269 identity/missing → P270 content/stale）；build-side 决策保持为 REGISTERED 等待 owner 确认。现在正在验证环境。
Backend (:8000 healthy, DB connected) and web (:3000 responding) are up. PG/Redis probes were silent — checking directly.
All four services up (PG 17 rootless, Redis, backend :8000, web :3000). Verifying schema state on both DBs.
psql 挂起了（提示输入密码）。让我改用仓库自带的工具来代替。
连接成功（密码有效）——只有我的表名错了。正在查找真实的版本表。
两个数据库都处于 **v1.2.89** —— 环境已完全验证 (PG 17 ✓, Redis ✓, backend ✓, web ✓)。现在进入审计阶段：先检查 P270 的 `diff`，然后是 `read-family` 的源代码。
P270 diff 结构已确认。现在正在审计 `read-family` 的源码——完整的 `coverage_service.py`。
服务已完成全面映射。现在进行 GET 接入 —— `views.py` 的覆盖部分。
GET 关联已验证（三选一激活）。现在开始审计候选缺口——首先，检查 P269/P270 测试模块已经确定的内容。
P269 a3 / P270 a5 将手动同行手册固定为准则——该分支已关闭。现在正在调查候选方案：总数中的 DECLARED 行（已断言但无证据）。正在检查 API 指南文档和前端消费情况。
现在正在检查前端 CoverageDialog 对 totals/statuses 的使用情况。
The web dialog renders 4 totals badges + a never_submitted callout, and its declaration form always sends synthetic evidence. Now examining the totals/never_submitted semantics and the P249 body doc.
UI 的绿灯声明是：“每个涵盖的文档都带有其提交凭证或合理的排除。” 让我检查一下 DECLARED 行（无凭证、无排除）是否落入任何 bucket —— 查找 P249/P263 的文档正文。
P249 r5 将 `never_submitted` 固定为初始语义。现在正使用一个临时副本（scratch reproduction）进行实时验证（P270 准入准则）—— 一个已申报（DECLARED）的行（有 `submitted_at`，无凭证）已从所有数据桶（buckets）中消失。
Fixture 惯用法已确认。现在进行临时重现——在实时树（live tree）上演示 `DECLARED` 行的总量隐形问题。
基于迁移的设置在这里无法运作（SQL-first 架构）。正在检查套件本身的 DB 设置。
测试数据库已经包含该 schema（`--no-migrations`）。更简单的方法：以一个临时的 pytest 模块作为复现步骤。
The scratch run recreated the test DB without the schema. Reloading per TESTING.md §4 (SQL-First contract).
Schema reloaded (v1.2.89). Re-running the scratch reproduction.
Phase 1 needs a `localdate` patch (today is past the Q1 deadline). Fixing the scratch.
我之前的不变性（invariant）有误 — `never_submitted` 在设计上与 pending/overdue 重叠。真正的检查方法：四个互不相交的桶（buckets）之和必须等于 len(rows)。
草稿因编辑而变得混乱——正在干净地重写。
**GAP 已在源头确认** —— DECLARED 行（有提交但无证据）读取到的 `totals` 为全零：被每个 bucket 和 UI 的绿色 all-clear 所遮蔽。这是同一读取系列（read-family）的 totals-grain 部分（P268 period → P269 identity → P270 content → P271 totals）。在处理之前，让我检查一下 P263 关于 DECLARED 语义的文档。
P263 附录已将 `DECLARED` 记录为一等状态；而总计聚合早于该拆分，且从未包含该成员。已确认发现结果。正在清理临时文件（scratch files）并进入常规重新验证阶段。
现在进行常规重新验证——针对审计报告 11-15 行及 PR1/PR3 表面的定向检查。
所有常规行均保持不变。现在进行 Django 6.1 的实时重新检查。
Django 6.1：仍处于上游阻塞状态（`django-celery-beat` 2.9.0 锁定 `Django<6.1`）——已注册，已跳过。现在进行移动端导航的实时验证（36）。
正在后台（`nohup`）启动 `backend baseline suite`，并同时在 `foreground` 中运行标准的 `e2e` full proof —— 使用独立的 DB。
e2e 86/86 已通过。正在确认专门针对 mobile-nav 的行（36个）。
移动端导航实时验证已记录 — e2e 86/86，使用标准 full runner（内部包含 live mobile-nav 系列；独立 `translate` 合约行已通过）。**连续第 36 次无 Tailwind-v4-bug 记录。** 正在检查后端基线。
Baseline at 64%. While it finishes, examining the vitest coverage-dialog tests that the web fix will touch.
已理解完整的 Web 测试环境。正在检查基线套件的进度。
后端套件似乎卡住了（CPU 冻结，日志 2 分多钟未更新）。正在排查。
The process is genuinely stalled (timer sleep, no CPU) — the sandbox froze the background job when the foreground e2e ran. Killing it; P270's certification at this exact tree (4621/4621, docs-only delta since) stands as the baseline. Now writing the P271 plan.
Database session cleaned. Now saving the P271 remediation plan.
Now Wave A1 — the RED backend module.
**RED 已确认：6/7 失败**，全部属于 missing-`declared` 类（a4 的 never-submitted 原则已满足）。现在进行 A2 —— GREEN 修复。
GREEN 7/7。正在运行 family regression 并检查 exact-dict 断言。
peppol family 178/179 —— 一个失败的用例是 P264 并发竞争测试（concurrency race test）。我正在检查它是否是不稳定测试（flaky）引起的（我的修改没有触及 `declare` 路径）。
持续失败 —— 正在检查详细信息（我的修改仅涉及 `coverage_position`，未触及 `declare` 路径）。
一个 DB 状态错误（`django_content_type` 中的 null `name`）—— 可能是我重新加载 schema 后产生的残留。正在 stash 以确认 `pre-change` 状态。
在干净的树结构中已存在预存问题——这是由我的 `schema reload` 引起的 `DB-state` 残留。正在检查 `django_content_type`。
`Table` 为空 —— 正在检查 `schema` 文件中为 `django_content_type` 填充了什么数据。
正在对比 dev DB 的 content-type 表（正在运行）与 test DB 的。
已找到根本原因：我最初的独立脚本 `DiscoverRunner` 删除了测试数据库，并运行了部分迁移（contenttypes 0001 留下了一个过时的 4 列 `name` 表），随后我的架构重新加载使用 `CREATE TABLE IF NOT EXISTS` 对其进行了无操作（no-op）处理。文档记录的环境仅包含架构（3 列）。正在干净地重建测试数据库。
Peppol 系列 **179/179**（172 + 7 个新增）。数据库修复已完成——残留问题源于我最初的独立临时脚本（`DiscoverRunner` 部分迁移），而非代码库；文档中仅含 schema 的设置是正确的。现在开始处理 gst 系列。
gst family **818/818**。现在是 Wave A3 —— web 端。先编写 RED 测试。
现在将 P271 RED 行追加到 vitest 模块中。
**Web RED 已确认：4 个失败。** 现在进行修复 —— 对话框 + 类型。
需要两处调整：r1 的预期提示计数（现在计算两个未证明的数量：3 个），以及 p2 的匹配器（“DECLARED”同时匹配徽章标签和 Chip）。
Web 模块状态为 GREEN 10/10。正在运行完整的 web gates (vitest + tsc + eslint) 以检查连锁反应。
所有 web 检查均通过 — vitest **1348/1348** (1343+5)，tsc 0，eslint 0 错误（4 个警告）。Wave A 完成。现在开始全后端认证运行。
4622 通过 + 6 失败 = 收集到 4628 (4621+7)。正在验证这 6 个失败是否为预期的 pre-Wave-D corpus-gate 类。
`mypy` 测试棘轮 +13 —— 我的新模块存在类型错误。我正在修复它们（从未重新 `re-pin`）。
Module mypy-clean, 7/7 green. Verifying the tests ratchet returns to the pin.
Ratchet 固定在 3428。正在检查 p160 lint 门失败的原因。
p160 为绿色。正在检查剩余的 `corpus-gate` 失败情况（预期为 `pre-Wave-D` 类）。
有 3 个失败是预期的 `pre-Wave-D` `corpus` 类别（版本单元格、计划命名、海报 `prov`）。正在运行剩余的 `ratchet`。
All ratchets green (mypy 0/0 + 3428/3428, ruff ×3 0, warnings 196/196). Now the post-change e2e full run.
**e2e 86/86 post-change.** Now Wave C — the deliverables. First the screenshots script.
所有 7 个已捕获 —— `transition-property: transform, translate, visibility` 已在捕获过程中实时验证。现在进行 PIL 验证。
C1 已完成。现在进行 C2 — .env.example 扫查。
C2 零漂移。现在是文档批次——首先是 API 指南。
API 指南已完成。现在进行 DEPLOYMENT.md 第 13 节。
DEPLOYMENT 已完成。现在进行 corpus 重新锁定 — 从 manifest 开始。
The guide's banner stayed at the P250 era through P270 (addenda only). Running the corpus gates to see what's still open.
海报和 hostinger 行仍处于重新定位（re-aim）状态。正在查找确切的站点。
现在进行 z-summary 的 P271 上游行 + 实时预期计数。
现在进行 sandbox SKILL 的 P271 课程。
现在处理 AGENTS.md 中的覆盖率行。
AGENTS 没有 per-wave 行——header 和 status 表已重新固定。现在对任何陈旧的计数进行最后的清理扫描。
所有表面已重新调整目标。正在运行完整的 corpus gate 系列。
我在 z-sandbox SKILL 上的修改很草率 —— 正在读取整个段落以重新干净地编写它。
**所有 86 个语料库门控均已通过。** 正在检查 re-pin 脚本是否为暂存文件（按照惯例，从不提交）。
根据 P269/P270 的先例，`repin` 脚本保持不被提交（`scratch`）。现在进行 `worklog` 条目记录。
现在开始处理 session log 和 completion report。
Logs and report saved. Cleaning scratch scripts and running the final backend certification.
另外两个 gate 发现了表面。正在检查。
两个闸门均已通过。最终确认运行。
**FINAL: 4628/4628, ZERO-SKIP.** All certification gates green. Reviewing the working tree before commit.
34 个文件 — 确切的预期集合，无残留。正在提交。
Commit `84dd23ef` 已提交，代码树干净。现在进行 SSH wrapper 推送 —— 先进行密钥设置。
预运行成功 (`4edb5462..84dd23ef`)。正在执行实际推送。
推送已验证 —— 远程 `main` 分支位于 `84dd23ef`，密钥已销毁。进行最终完整性检查。
## P271 (session 548) — 已推送到 `main`，提交哈希 `84dd23ef` (34 个文件)

**认证：** 后端 **4628/4628** (4621 + 7，零跳过) · vitest **1348/1348** (+5) · e2e **86/86** (实时后端，变更后运行) · tsc/eslint **0** (4 个固定警告) · mypy **0/0 + 3428/3428** (在 +13 的捕获后，模块类型检查通过 — 固定检查保持不变，未重新固定) · ruff ×3 **0** (在 I001/F841 捕获后) · 警告阈值 (warnings-ratchet) **196/196** · 徽章 **6062** · 架构保持 **v1.2.89** · 普查保持 **48/157** · 语料库门禁 **86/86 通过**。远程仓库 == 本地 HEAD，密钥已销毁。

**修复内容 (TDD，RED 优先):**
- **覆盖率总计的状态词汇诚实度 (DECLARED 存储桶)** — 这是一个已涵盖的文档，其行带有 `submitted_at` 但没有 `evidence_ref` (P263 操作员断言准则)，导致其读取状态为 `DECLARED`，但**未落入任何总计存储桶中**：P249 的总计早于 P263 的状态拆分，因此该行在已涵盖的文档上读取到全零的总计字典，而 UI 的绿色全清除 ("carries its submission evidence or an honest exclusion") 在此之上显示为 FALSE。新增的 `declared` 总计成员 — 五个不相交的存储桶现在可以对每一行进行精确计数；`never_submitted` 保持其从未尝试过的准则 (仅限 PENDING+OVERDUE)。Web 对话框：DECLARED 徽章 + 带样式的芯片，且缺口标注在**两个**未提供证据的群体上触发。
- **发现环境问题：** 最初的临时复现使用了独立的 `DiscoverRunner` — 它针对 SQL 优先的测试数据库运行了 Django 迁移，并留下了一个旧版的 4 列 `django_content_type`。已通过先例删除-重载进行修复；教训已记录在沙盒 SKILL 中 (仅限 pytest 临时运行)。

**现场验证：** 移动端导航 **86/86 完整运行器 — 连续第 36 次**无 Tailwind-v4 错误；7 张经过 PIL 验证的截图；.env.example 零偏移；Django 6.1 仍在上游阻塞 (根据指令已跳过)；z-mirror 等待您的反馈。

关键工件：[P271 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P271.md) · [完成报告](/home/z/my-project/ledgersg/docs/P271_session548_completion_report.md) · [会话日志](/home/z/my-project/ledgersg/docs/session_548.md) · [CHANGELOG](/home/z/my-project/ledgersg/CHANGELOG.md)。

已注册的构建侧决策 (校验和列、版本戳、批量插入、删除策略、同类群组模型、过账工作流、保留策略) 等待您的指示。
