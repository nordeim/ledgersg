开始新的周期 (P268)。让我先刷新工作空间，并查看上游引入了哪些内容。
拉取了 `docs/session_541.md`（我的 P267 记录）。本次循环：**P268 (session 542)**。正在重写 SSH 密钥并阅读该记录：
Transcript confirms the P267 baseline. Now verify the environment:
所有服务已就绪。验证数据库状态及实时普查：
v1.2.89 处的环境基线，census 为 48/157。现在进行定期移动端导航验证 + Django 6.1 复检：
移动端导航 7/7 (第 33 次验证)，Django 6.1 仍处于阻塞状态。现在让我检查审计报告中记录的技术切片行 —— R12 M03 的双向对账：
发现一个强有力的候选项：`count_unmaterialised_source_documents`（陈旧读取）仍然基于 `issue_date` 进行过滤，而构建（P265 Wave B）已移至 `period_basis`。让我来验证一下孪生读取：
读取 twin 使用了 `period_basis`（正确），但 `count_unmaterialised_source_documents` 仍然单独使用 `issue_date` —— 这与 build 和 staleness gate 不一致。让我检查一下现有的测试系列和 GET consumer：
让我扫描一下整个覆盖率面上是否存在其他同类基准不匹配的问题：
确认：确实有一个不匹配的站点——即 N-08 读取侧的孪生项。一个强有力的 Wave A 候选者。现在启动后端基准测试套件，并同时审计 P267 的 diff：
P267 门很干净。在运行后端套件时启动 vitest 基准测试，并继续进行覆盖率读取（coverage-read）审计：
`coverage_position` 是一致的（仅限行）。让我检查截止日期推导的一致性，并找到保留/级联登记行的来源：
截止日期已按 P263 修复。现在处理 retention/cascade 寄存器行的来源：
保留行是操作性的（演练/设计）——已注册。让我扫描其他服务，查找是否存在同类基准不匹配的缺陷：
return_service 网关是正确的；仪表板过滤器属于不同的（已注册的）类别。对于第二个候选方案 —— M03 双向读取。让我研究一下 coverage 模型，以确定孤立行检测（orphan-row detection）是否合理：
该模型包含 `is_manual` 和 `source_document` (SET NULL) —— 双向读取是合理的。让我检查一下 `_COVERED_STATUSES` 和构建的行创建，以便设计测试：
正在检查基准套件：
在编写计划之前，让我先验证一下构建（build）自身的孤儿处理机制（是删除陈旧的源行，还是让其持续存在）：
构建（Build）从不删除陈旧行——双向读取是保持准确可见性的关键。两个波次（waves）均已验证。正在编写 P268 计划：
已保存计划。正在检查基准套件：
基线已确认（后端 4596+3 个预期失败，vitest 1343）。现在进行 **Wave A RED** —— 研究用于 fixture 的 P256 布线测试：
正在编写 Wave A + B RED 测试模块：
修复 `_make_return` 中的日期算术 Bug（Decimal + date 无效）：
现在运行 RED — Wave A 必须在旧的 `issue_date` 读取上失败，Wave B 必须在缺失的函数上失败：
正确 RED：7 个失败（新行为），2 个控制通过。现在进入 GREEN 阶段 —— Wave A 优先：
现在配置 GET (加性键 + 双向标志)：
Wave A 已全部通过；仍有两个 Wave B 测试失败。正在检查：
有两个 fixture bug（我自己的）—— enum 值和 NOT NULL 的截止日期。正在检查：
**GREEN 9/9。** 现在开始对 peppol + coverage 相关组件进行回归测试：
所有覆盖率模块均已通过。现在进行 gst 系列（其 compute/filing seams 调用 build）：
gst 系列测试通过 (818)。Wave A+B 已完成。现在进行 Wave C ——首先是 API 指南附录：
现在，P268 附录已在指南顶部浮出水面：
服务脚本升级 + DEPLOYMENT 操作行：
现在处理 sandbox SKILL 的 P268 经验教训和 .env.example 清理：
已实现无偏差环境扫描。现在运行应用了源路径 CWD 修复的截图脚本：
捕获已完成，但不在预期位置。正在查找它们：
路径解析计算错误 — `apps/web/scripts` 在仓库根目录下有三层。正在移动捕获的文件并修复脚本：
截图已验证。正在将路径解析相关内容添加到 SKILL 的 P268 课程中：
现在启动完整的后端测试套件以测量新的计数，并并行运行 tsc/eslint：
tsc/eslint 无异常。在运行测试套件的同时，运行 lint 门禁（无数据库冲突）：
所有 lint 检查均已通过。正在检查测试套件进度：
**已测量：4605 个通过 + 3 个预期失败 = 4608 个总计**（4599 + 9 个新增）。徽章：4608+1343+86 = **6037**。现在开始重置语料库 —— 优先处理清单 + 变更日志（CHANGELOG）：
现在进行版本单元格 + 状态行 + AGENTS/PAD/CLAUDE 中的计数行：
现在海报的标签：
现在是 docker/ z-sandbox 系列：
括号中仍然包含 P267 的内容 —— 对其进行修复：
现在是 z-sandbox 摘要 —— 指针行 + P268 上游行：
所有 41 个语料库检查点均已通过。现在进行完整的 e2e 认证阶段：
**e2e: 86/86 (6.3分钟)。** 后端最终认证运行：
在测试套件运行的同时，以下是会话日志：
**最终认证：4608/4608 通过（无跳过）。** 现在运行 warnings-ratchet 门（因防止 DB 冲突而暂停）：
Ratchet 测量值为 196/198 —— 缩小了 2。重新向下设定基准并重新调整相关引用：
剩余的 "198" 是 P266 的历史记录（已冻结，正确）。正在验证所有 corpus gates 是否仍保持通过状态：
所有 41 个测试门均已通过。现在进行工作日志条目和完成报告：
提交前审查：
所有 33 个文件均是有意为之。正在提交：
已提交 `41021b11`。现在通过 SSH 包装器进行推送——先进行试运行（dry-run），然后正式推送：
推送已验证。最终验证 + 密钥销毁：
P268 周期已完成并交付。最终总结：

## P268 (会话 542) — 已作为 `41021b11` 推送至 `main`

**认证：** 后端 **4608/4608**（4599 + 9，ZERO-SKIP，bare-`pytest` 范围） · vitest **1343/1343** · e2e **86/86**（live-backend，6.3分钟） · tsc/eslint **0** · mypy **0/0 + 3428/3428** · ruff ×3 **0** · warnings-ratchet **196/196**（从 198 *下调*重置 —— 实际缩减） · 徽章 **6037** · schema **v1.2.89 保持不变** · census **48/157 保持不变**。远程 == 本地 HEAD，临时密钥材料已销毁，部署密钥已执行 `shred -u`。共 33 个文件。

**修复内容：**
- **Wave A — 陈旧性读取基准对齐（N-08 读取侧孪生问题）：** P265 修复将覆盖率 *构建 (build)* 移动到了税点计算本身的基准，但 *读取孪生 (read twin)*（`missing_source_rows` + `ledger_stale`）仍仅过滤 `issue_date` —— 在新构建的完全一致的账本上，移出分支读取为 *假陈旧 (FALSE-STALE)*，而移入分支读取为 *假清洁 (FALSE-CLEAN)*。现在，读取会对构建设置进行审计（逐字对应 `period_basis` 的 Q 惯用语）。TDD：4 行 RED 优先。
- **Wave B — 双向陈旧性读取（审计报告 12 的 LSG23-M03，读取切片）：** 单侧读取从未见过 *过度完整 (over-complete)* 一侧 —— 即源文档已被删除（SET NULL 外键）、作废或移出基准的行（构建从不删除它们）。新增加性 `extra_source_rows` 键 + `ledger_stale` 在任一侧触发；手动声明绝非额外行；无构建变更，无删除策略（完整模型保持为 REGISTERED）。TDD：5 行 RED 优先。
- **Waves C+D** — API 指南 P268 附录（一个消费者可见的加性变更）、DEPLOYMENT §13、海报、沙箱 SKILL（三个课程）、后端 Docker 服务脚本 2.28.0、docker/ 系列重定向、清单 4608/6037/session_542、CHANGELOG **3.100.1**、7 张经 PIL 验证的截图（已应用并修复了源码中的 `__dirname` 深度问题）以及 .env.example 零漂移。

**环境证明：** 移动导航线上 7/7 —— `transition-property: transform, translate, visibility`，这是**连续第 33 次**证明无 Tailwind v4 错误；Django 6.1 重新检查 —— 仍因 django-celery-beat 上游受阻；审计 11–15 的针对性重新验证确认了所有修复面。

**下一步注册：** z-mirror 镜像重建、Django 6.1、完整的双向对账模型（构建侧）、IRAS 例外政策、滚动季度基准（rolling-quarter basis）以及产品/所有者相关行。

关键产物：[REMEDIATION_PLAN_2026-12-20_P268.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P268.md), [完成报告](/home/z/my-project/ledgersg/docs/P268_session542_completion_report.md), [会话日志](/home/z/my-project/ledgersg/docs/session_542.md), [工作日志](/home/z/my-project/ledgersg/worklog.md)。
