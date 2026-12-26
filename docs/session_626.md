工作区完好，P307 已提交并推送。现在让我拉取最新代码，并按照指示将上下文集中于 session 622/623。
session_623.md 刚从远程仓库拉取下来了——一个新的 commit 已经合入了。让我检查一下合入了什么内容。
上下文现在已明确：P307（会话 621/622）已由前任智能体完成并推送——包括 AST gate 单次遍历优化。用户侧的 `docs/session_623.md` 记录了该完成情况。按照协议，我是下一个阶段（P308）。让我集中精力阅读最新的会话文档。
session_623 确认 P307 已完全完成并推送 (b9e2e0d7)，并建议下一个 wave (P308) 的目标。现在让我确定下一个 wave 的关键输入：新的审计报告以及 P307 计划中的遗留事项。
自 P307 以来没有新的审计报告落地（最新的是 2026-12-23 系列，已被之前的浪潮消耗/验证）。P308 的工作必须来自：注册表的常设行 + P307 计划的残留项 + 现行指令的完整性验证。让我阅读 P307 计划和合并后的登记册，以找出还有哪些待办事项。
P307 计划已完全执行。现在让我检查整合后的审计登记册，看看是否有待处理的事项，并读取 worklog/CHANGELOG 的头部内容。
The register's 14 open items are all owner-side/ruling-bound — no pending engineering work registered. Let me verify the durable sweeps at source and check the worklog/CHANGELOG heads.
Let me check P307's own registered-items paragraph in the worklog — the current standing state after P307.
现在让我了解一下工作台（engineering-side）的常态行——检查它们在登记册中的原始注册情况。
P307 已完全完成；P308 的输入是持续性 register 的工程侧行 + 针对 P307 变更集的 fresh-eyes 审计。我先设置 TODO 计划，然后启动环境检查和 fresh-eyes 审计。
PG 和 Redis 已停止运行；venv/web 已就绪，开发服务器似乎已启动。让我按照代码库的惯例启动 PG 和 Redis。
检测到相同的回收损坏类型（pg_serial + pg_snapshots 为空子目录 —— 已重新创建）。现在检查 timezonesets 的 Default 文件，然后启动 PG。
PG 已启动（pg_ctl 超时是已知的误报 —— pg_isready 确认正在接受连接）。现在处理 Redis 和数据库普查。
Redis is down and the test DB reads 36 (ad-hoc form). Per session_623, the canonical census query gives the true reading — let me find it in the repo.
在两个数据库上进行人口普查 48/158 —— 基准完整。现在从其 rootless 树中启动 Redis。
环境已启动 (PG + Redis)。现在请验证两个开发服务器和演示环境。
环境已完全恢复运行 (PG + Redis + API 状态正常 + 登录返回 200)。现在启动针对 P307 变更集的 fresh-eyes 子智能体审计，同时进行移动端导航 (mobile-nav) 探测。
一份扎实的“新视角”评估报告（共 13 项发现 —— 确实存在 P308 输入的残留登记册）。现在开始对关键发现进行渠道 2 的个人源码验证。
F-3 已完全验证 —— pin 会在 export posture 下 false-RED。所有关键发现已确认。现在开始 mobile-nav 探测（第 75 次连续预变更）。
现在运行 mobile-nav 探测仪式。首先通过 API 生成一对新数据。
确认接口为 `/verify-email/confirm/`。我之前的错误调用取代了 token——正在提取最新的 token 并确认。
已验证。现在通过真实 UI 登录并运行 11 点探测。
P3 ✓ (`transform, translate, visibility`)。P4 ✓ (抽屉组件打开：`transform=none`, `visibility=visible`)。现在进行 P5：报告链接 + 自动关闭。
P5 ✓ (/reports/ + auto-close)。现在处理 P6：Escape 关闭。
P6 ✓ (Escape 已关闭，抽屉已隐藏)。现在进行 P7：背景边缘坐标点击。
P7 ✓ (边缘点击已关闭)。现在处理 P8：X 按钮关闭。
P8 ✓。现在处理 P9（backdrop 已卸载）+ P10（控制台零错误）。
**Mobile-nav probe: 11/11 — the 75th consecutive no-Tailwind-v4-bug proof, executed pre-change.** Now launching the baseline pytest in the background while gathering plan materials.
基准测试正在运行中。现在让我阅读 Wave 设计的关键文件：p285 中的 `_env()` 辅助函数以及 AST 门（AST gate）的结构。
测试框架结构已理解。现在让我读取 F-7 目标 (test_db_conn.py) 和 F-8 目标 (_pg_seams.py) 以进行 Wave 设计。
两个目标文件均已被理解。现在我来检查基准进度，并在撰写 P308 计划之前定位语料库表面。
所有 F-9 表面已识别。基准测试正在通过。现在正在编写 P308 补救计划。
P308 计划已保存。现在我来检查基准，然后执行 Wave A TDD。
基线测试进度 60%。在等待其完成的同时，我先读取一下我即将锁定的确切位置（p224/p245/p306）。
现在让我检查现有的导入惯用法，然后编写 RED 优先的 pin 文件。
现在正在编写带有所有 Wave 类别的 P308 RED-first pin 文件。
Pin 文件需要在两个测试中进行修正（针对规范沙盒的空二进制节点判定，以及 monkeypatch 注解惯用法）。让我检查一下现有的注解形式。
现在检查基准测试是否已完成，然后再观察 RED。
在基线运行完成的同时，我来准备 Wave A 修复 —— 读取 p286 的 `_env()` 精确块。
在基线完成的同时，让我检查一下 `no-print` 门的作用域（`test_db_conn.py` 中充满了打印语句）。
Ruff 通过了 `test_db_conn.py` —— 在 `tests` 树中打印内容是被允许的（门控范围仅限生产环境）。正在等待基线完成的同时准备 Wave 修复。
基准测试完成：**4 failed / 5219 passed** —— 4 个未修改的 HEAD 处的失败。让我来诊断一下。
4 个失败 = 3 个 `poster-plan` `re-pin-owed`（我的 P308 计划文件推进了寄存器 —— 符合预期类别）+ 1 个 `mypy` `ratchet`（可能是我在运行中途写入的 `pin` 文件）。让我验证一下 `p235`。
Pin 文件需要 mypy 注解修复（+4 误差 —— P307 也采用了相同的模式）。现在开始修复。
现在观察 pin 文件中的 RED（剩余部分应当为 GREEN）。
6 个已如预期设为 RED（设为 GREEN 的 5 个是 protection/standing pins —— 有一个较为薄弱，让我将其加强以实际执行 `require_psql`）。
现在开始应用 Wave A —— 即三个 `setdefault` seam 采用。
现在来看该 gate 的 rule 4 和 parse guard。
现在是 gate 的 rule 4 实现。
Rule 4 已实现。现在是 RED 证明：针对这三个原始副本运行 gate。
RED-proof 观察到：规则 4 针对原始版本准确回答了这三个位置。正在恢复修复后的文件并验证 GREEN 状态。
Wave A GREEN（gate + env-dict pins）。现在应用 Wave C2 —— 即 `_pg_seams.py` 的 empty-knob 归一化，以及 require_psql 的 file-guard。
Wave C2 已应用。现在处理 Wave C1 —— 校验 pin 的姿态修复。
Wave C1 已应用。现在开始 Wave D1 —— `test_db_conn.py` 的健康度修复。
现在验证所有 wave 是否为 GREEN —— pin 文件、gate、parity 文件以及诊断程序本身。
**所有 24 项均已通过（GREEN）** —— 所有代码波次均已完成。现在进行导出状态验证（F-3 合并关卡）：在导出 `TEST_PG_HOST` 的情况下运行 hygiene pin。
导出运行如预期那样挂起了（机械文件连接到了不存在的 sentinel 主机 —— 接缝（seam）在工作）。仅运行 hygiene pin，并带上导出：
Export-posture 测试通过。现在进行针对 P307 之前原始副本的 Wave B RED-proof。
Wave B RED-proof 已被观测到。现在，将在零导出规范姿态下，对这些机械文件进行独立处理。
Mypy: 3428/3428 — 精确的棘轮基线。正在确认 p235 切片现已为 GREEN。
p235 测试通过。Wave D 现在开始进行 F-9 计数标签修正（共 5 个表面）。
现在进行 F-10 — docker 系列 stale attributions。
F-10 已完成。所有波次（waves）的代码均已完成。现在启动权威的完整 pytest 运行 #1。
正在捕获 P308 五张截图（先清理 Cookie 后截取登录界面）。
截图已验证 5/5。正在检查 `pytest` 进度，随后准备文档更新。
Web 门禁已通过（tsc 0, eslint 0, audit 0）。现在开始后端生成门禁。
Ratchet 受到并发 pytest 运行的干扰（资源争用 —— 已知的 P306 课程）。将在 pytest 完成后重新运行。正在检查进度。
运行 #1：**3 个失败 / 5230 个通过**（收集了 5233 个 = 5223 + 10 个新 pin，符合预期）。正在确认这 3 个失败是否为 poster re-pin-owed class。
确如预期的 poster re-pin-owed 类。现在正在重新运行 warnings-ratchet（解决资源争用问题）。
vitest: 1394/1394（保持不变）。现在开始 e2e —— 先检查 dev server 绑定形式（被强制重置的 spec 需要 127.0.0.1:8000 惯例）。
**e2e: 86/86**，伴随清理关闭（teardown closure）。现在进行 schema-parity 和最终普查。
**schema-parity：PARITY ×11。** 已测量最终三重组合：**backend 5233 / vitest 1394 / e2e 86 → badge 6713**。现在开始语料库重置（re-pin）——枚举所有计数表面。
现在开始进行 corpus 重新锁定。首先，读取 3 个 poster-era pin 的要求（必须重新锁定的 cell）。
正在执行 corpus 重新固定 —— 首先展示每个 surface 中 count cells 的确切上下文。
计数单元格已更新。现在正在检查可能需要重新对齐的 P307 时代标注（混用时代与计数）。
现在重新调整 manifest —— 新的 P308 头部叙事 + 计数 + 修正后的 P308 段落标签。
Poster 已完全重新 pin。正在验证这 3 个 poster-era pin 现在是否已变为 GREEN。
所有 13 个 poster pin 已通过（GREEN）。正在扫尾其余表面的逗号形式计数。
 blanket replace 很可能已经损坏了历史 era-narrative 单元格。我正在审计所有替换站点的上下文。
已完成分类。正在恢复两个 `era-records`，并重新调整 `SKILL states`。
P307 会话记录段落本身存在盲目替换损坏。正在对其进行修复，并插入 P308 会话记录。
现在是 CHANGELOG 3.130.0 条目。
现在进行 API 指南的 P308 附录。
现在是 worklog 的 P308 条目。
现在是会话文档。正在检查 session_622 的配对约定。
正在编写 session_624（波次自身的日志）和 session_625（执行记录配套文档）。
现在运行 corpus pin 系列，以验证完整的 re-pin 状态。
所有 249 个测试点均已通过。正在启动最终认证运行 #2（语料库重新 pin 后的完全清理）。
虽然 run #2 执行了，但我来把 P308 行添加到 README 的计数叙述中（即行堆叠惯例）。
**认证：5233 通过，0 失败，0 跳过 —— 确保零跳过测试套件正常运行。** 现在按照惯例进行 rls_smoke 门禁测试。
应用角色密码是已记录的占位符（开发环境一致性约定）。正在启动 :8001 应用角色服务器并运行 rls_smoke。
**rls_smoke: 17/17**，带有明确的 `backend-log` 缝隙。正在清理冒烟测试服务器并进行最终的预提交检查。
全部清理完毕。正在进行提交前的最后阶段。
已提交 (08b15dd4，36个文件)。现在正在阅读 SSH wrapper 指令以准备推送。
该 wrapper 合约已理解。正在将 operator key 具体化并运行 dry-run。
Dry-run 已通过认证。正在执行实际的推送操作。
The P308 wave is complete and pushed. Final summary:

**P308 (session 624/625) — the seam family's own completeness** — landed and pushed to `main` (commit `08b15dd4`, remote-verified, operator key + wrapper temp key both destroyed).

- **Input**: the fresh-eyes audit over the P307 changeset (13 findings, every load-bearing one re-verified at source) — no new audit reports after the 2026-12-23 set; the register's open rows all owner-side
- **Waves A–D**: the env-dict PGHOST lane joined the seam (×3 files + AST gate rule 4, RED-proven against pristine copies), the missing coverage pins (p306-t7 + p224/p245 call-sites), the export-posture robustness (hygiene pin + empty-knob doctrine + `require_psql` guard), the `test_db_conn.py` hygiene (leak-free + `pytest.fail`), the count-label corrections (+6/+14)
- **Gates**: pytest **5233/5233 zero-skip**, vitest 1394/1394, e2e 86/86, rls_smoke 17/17, schema-parity PARITY ×11, census 48/158, mypy ratchet 3428/3428, badge **6713**; mobile-nav 11/11 — the **75th consecutive** no-Tailwind-v4-bug proof; screenshots PIL-verified 5/5
- **Corpus re-pinned**: 3.130.0 / 2.84.0 / 2.194.0 across every surface; the [plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-26_P308.md), [CHANGELOG](/home/z/my-project/ledgersg/CHANGELOG.md), [worklog](/home/z/my-project/ledgersg/worklog.md), session_624/625 all landed

Next wave (P309) candidates: the newly registered gate-scope rows (scripts/ tree, f-string DSN blind spot) or any new audit reports when they land.
