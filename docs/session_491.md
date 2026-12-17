工作树干净，本地 HEAD `fe1f69b3`（P237 register-execution wave，M04–M07 + W11 已完成）。先刷新远端：
远端有一个新提交 `ad70c746`（session_489.md — 上一波次日志记录）。工作区现已处于 `ad70c746`。让我来读取关键文档 — 首先是新的 `session_489.md` 和 `P237` 修复计划（其定义了 “next items”）：
session_489.md confirms the P237 wave (M04–M07 + W11, commit `fe1f69b3`) was completed and pushed last session. Now reading the P237 plan — which defines the "next items" register:
P237 计划已内化。当前登记册的“后续项目”（注册剩余项）：**M04-deeper**（自动包含 compute + cross-cancellation，非 schema）、**M05-deeper**（allocation ledger，schema rung）、**M06-deeper**（claim-verify UEN lifecycle，schema rung）、**M07-deeper**（break-glass record，schema rung）。现在让我阅读 session_488.md（P237 波日志）和 CHANGELOG/worklog 的顶部内容进行验证：
P237 wave 记录已内化。现在正在验证文档化的状态行与代码库，并检查环境健康度：
已确认状态行：AGENTS 3.99.70 / CLAUDE 2.157.0 / README badge 5573 (backend 4171 · web 1316 · e2e 86)。现在进行清单检查和五项服务环境健康检查：
PG/backend/RLS/web all alive. Redis binary path needs locating:
Redis 服务器正在 6379 端口监听。正在通过 Python 进行验证：
All five services alive (PG 5432, Redis +PONG, :8000 200, :8001 200, :3000 307-redirect). Now verifying the P237 five legs at source:
M07 标志已确认。正在定位实际的服务文件：
W11/M04/M05/M07 已在源码中确认。正在定位 M06 neutral copy 和 mfa_service：
所有五个 P237 阶段已在源码中验证（W11 两种放置位置 1867/1897，M04 门控 1754，M05 3812/3825，M06 中性副本 + 旧的 oracle 副本仅在历史注释中，M07 标志+门控+mfa_service:900）。现在我来从 SKILL 中获取规范命令，并检查 P237 测试模块是否存在：
已确认 P237 测试模块。正在读取持久化输出中的规范命令：
这是 Docker 运行程序。让我从测试文件中获取本地规范的调用：
已识别出标准接口。正在检查后端 `.env` 的 `pytest` 配置，并启动验证矩阵 —— 在后台运行 `pytest`，同时运行快速门禁（fast gates）：
`testing.py` 仅从环境变量中读取 `DB_NAME`（默认为 `test_ledgersg_dev`）——安全。正在后台启动完整的 `pytest` 基准测试，然后在其运行的同时执行快速门禁：
ruff ×3 为 green，mypy 0/0 + 3432/3432，env 扫描零漂移。现在进行 web 门禁检查：
vitest 1316/1316 ✓. 现在针对 :8001 的 RLS 服务器进行 rls_smoke，并运行 live-DB 探针：
rls_smoke 17/17 ✓。探测需要后端 venv 的 psycopg3：
Live-DB 探测在两个数据库上均显示为全绿（ALL GREEN）——census 保持为 42/141，v1.2.77 探测正常。在 `pytest` 完成的同时，让我来界定下一个登记项（M04-deeper）的范围——从审计报告中 grep `auto-include` + `cross-cancellation` 的定义：
LSG13-M01 的确切建议：P237 完成了后半部分（文件时类型化拦截）；M04-deeper 是前半部分 —— **在计算时自动包含到 Boxes 1/6** + 跨境/跨类型族群。正在阅读报告 4 中的 LSG15-M05 以获取第二个视角：
已获取完整的审计范围。M04-deeper = **自动包含计算**（在计算时将符合条件的留存资产视为视同供应 (deemed supply) 放入 Box 1/6）+ **跨界 (straddle) 家族**（LSG13-M01 的验收证据：S$10,000/S$10,000.01、已申报/未申报、持续经营 (going-concern)、混合历史 (mixed-history)、跨界供应 (straddling-supply) 的情况）。正在检查 pytest 进度，随后界定计算接合点的范围：
现在正在读取 P237 M04 文件时间门 (file-time gate)（资格推导以共享/复用）以及留存资产模型（retained-asset model）：
RetainedAsset 模型已内化 —— 注意 P111 “从不计算”的教义，M04-deeper ADR 必须将其停用。现在进行 F8 标记和声明结构分析：
尚未实现 straddle 系列（仅在注册表中进行注释）。正在读取 `create_f8_final` 以理解 F8 时间段的结构：
正在阅读审计报告以及 P237 测试模块中关于 straddle family 的定义：
审计报告将该分类家族命名为 acceptance evidence。正在检查现有 F8 接口和清单中关于 pre-cancellation-supply 的处理情况：
Checklist 已理解。正在检查 pytest 基准进度，随后读取 F8 测试系列所固定的 P237 测试模块 fixtures：
The P237 fixtures give me the pattern. Now checking `_rederive_f8_segment_if_stale` and any SQL compute twin that must ride the same change:
Segment re-derivation 仅移动窗口，从不改变框 —— 很好。正在检查 SQL 孪生 `gst.compute_f5_return` 是否与 F8 计算相关联：
SQL 对应副本仅创建 F5（从不创建 F8）—— auto-include 仅限于 Python 服务接口。正在检查现有测试语料库中是否有任何 generate_f5-on-F8-with-assets 的用例：
**pytest baseline: 4171/4171 passed (527s) — P237 verified.** 语料库中没有 F8-with-schedule 计算固定装置（auto-include 是新增的）。正在检查测试固定装置是如何为 straddle 系列提供分段供应的：
已理解完整的提交范围。正在检查 `checklist` copy 上的语料库固定数据（corpus pins）（我的更新不得破坏这些固定数据）：
核对 DDL 的 CHECK 标识（重新推导必须满足数据库约束）：
已确认 CHECK 标识（DRAFT 之上的 box4 = 1+2+3, box8 = 6−7, 18/20 对）。范围界定已完成。正在更新待办事项（todos）并编写 P238 计划：
计划已制定。现在进行 RED 阶段。首先验证 `_derive_igds_boxes` 的行为（非 IGDS 结构）：
在编写 RED 测试之前，正在检查 `declare_final_return` 和 `_org_can_file_count` 的状态门：
声明适用于 DRAFT/COMPUTED/REVIEWED（拒绝 FILED/AMENDED/EXPIRED）—— a7 流程有效。正在检查 `review→file` 模式是否适用于现有的 `real-review` fixture：
p145 review→file 模式已在单人组织上得到验证。正在检查 `test_accounts` 的返回结构，然后编写 RED 模块：
所有 fixture 结构已确认。正在编写 RED 测试模块：
现在正在测量 RED（自动包含行必须失败，控制行必须通过）：
**RED 测量值：8 项失败（自动包含行）对比 3 个通过的控件（a4/a5/c2）——完全符合设计**（a7a 未能诚实地完成整个流程：在修复前，P237 门甚至阻止了申报路径）。现在执行 GREEN —— `generate_f5` 中的自动包含块：
区块已落地。正在验证 RetainedAsset 的导入，随后运行 compute 行：
所有 9 行计算均已通过（GREEN）。现在开始检查清单真实性分支（诚实分支）（c1 仍为红色（RED））：
11 行全部显示为绿色。正在运行 F8 + compute 系列回归测试：
Full gst family 716 passed. Now the RetainedAsset docstring re-aim (the P111 freeze → the ADR-P238 doctrine):
Docstring 已重新调整。正在后台启动完整的 pytest 测试矩阵（预期 4171 + 11 + p187 quantize 重新固定）：
Ruff 和 mypy 已通过。在 pytest 运行期间，正在检查 p187 量化种群 pin 现在是否需要重新固定（我的区块添加了一个生产环境 `.quantize`）：
p187 pin: 82 → my change adds TWO `.quantize` sites (the compute block + the checklist branch). Waiting for pytest to confirm, then re-pin in-step. Checking progress:
4 处失败 —— 均为预期的 corpus-pin 系列（P237 也是同样的类型）：poster 的 schema-version/sprint/foot 表面必须指向 P238，且 p187 quantize 种群 82 → 84。正在验证实际数量，随后检查 poster 表面：
计数确认为 84。后端数量 4171 → 4182（+11），徽章 5573 → 5584。正在阅读 P237 增量脚本以进行镜像：
P237-bump 模式已内化。首先，在原位重新锁定 p187 (82 → 84)：
p187 已重新固定。现在正在读取确切的 p213/p228 断言，以了解海报表面必须包含的内容：
p213 门控：poster tile + all plan links → P238。现在正在查找所有包含 4171 计数的表面，以进行 P238 的升级：
API 指南位于仓库根目录（3.99.42）。现在开始收集每个表面的确切字符串以用于 bump 脚本：
All surface strings gathered. Writing the P238 bump script:
除了 z-SKILL 目标句（一次 MISS — 很可能是换行导致的差异）之外，所有扫描均已完成。正在读取实际文本：
The sentence carries `**P237**` bold markers. Fixing the sweep:
Bump 脚本已修正。现在处理 3.99.71 的 CHANGELOG 条目：
3.99.70 标题被消耗了 —— 在其正文前进行恢复：
CHANGELOG 已恢复 (3.99.71 → 3.99.70 → 3.99.69)。现在处理 API 指引声明 —— 先检查 p207 gate window 和当前的 header 结构：
p207 window 为 36000，带有阶梯保留协议。正在读取指南的头部结构：
结构已理清（阶梯式连接）。现在正在检查 `p207` 最新的头断言：
p207 断言已理清。正在检查 compute 路由名称以确保指南语句的准确性：
Compute 路由 = `POST /api/v1/{org_id}/gst/returns/{return_id}/`。在前面加上 P238 指南语句：
两个笔记都在 36000 以内 —— 窗口保持不变。正在更新 P238 就地叙述的 p207 门控和新头断言：
所有 corpus-pin 门控已更新。正在运行 pin 家族以确认 green：
All 41 pins green. Adding the missed poster sweep to the bump script for the record:
Launching the second full pytest (expect 4182 green):
在执行 `pytest` 的同时，在修复后的代码树（即 `--noreload` 服务器）上重新启动后端守护进程。正在获取标准的重启命令：
在补救后的代码树上重启两个后端守护进程：
Both servers live on the P238 tree. Running rls_smoke against the fresh :8001:
rls_smoke 17/17, Docker self-test PASS。接下来是截图（编号为 2841+）。正在检查捕获脚本的约定：
The recent convention numbers past the previous set (2840 → 2841+). Checking the capture script's login approach and demo credentials:
捕获脚本遵循单一的 `in-page-navigation` 序列（P237 课程）。正在检查报告页面的应用路由：
The tabs: trial-balance (default) + gst-f5. Checking pytest progress, then writing the capture script:
5 more corpus surfaces to re-aim. Diagnosing each:
Six surfaces: AGENTS ×3, PAD ×3, README Backend-Suite row, poster meta. Fixing all:
All 5 green. Launching the third full pytest + vitest in parallel:
vitest 1316/1316 ✓。正在编写 P238 截图捕获（在修复后的组合上进行单序列页内导航）：
5/6 captured — the nav shot duplicated the settings page. Re-capturing 2846 on a different route:
All 6 captures verified. Checking pytest progress, then writing session_490.md:
现在正在前置 worklog 条目（Session 490）：
**pytest 4182/4182 — zero failures.** 现在进行最后的 e2e:full（前台 — 背景死亡教训）。正在检查 runner 命令：
**e2e:full 86/86 (6.2m) — 第35次连续 mobile-nav 实时证明，无 TailwindCSS v4 错误。** 正在对最终测试树进行最后的 lint/类型门控检查：
所有检查项均为绿色（通过），共 31 个文件 —— 正好是本次波次范围（web 树未改动 → 本会话的 tsc/eslint/vitest 测试运行依然有效）。正在将执行记录追加到 P238 计划中：
已追加执行记录。正在将所有内容暂存以进行提交：
Commit `3b62cb19` on main, tree clean. Now the SSH wrapper push — deploying the key outside the repo and running the dry-run:
Dry-run OK（wrapper 每次运行后都会清理密钥）。正在为正式 push 重新部署密钥：
Push verified (`ad70c746..3b62cb19`, remote == local HEAD). Destroying the key file per convention:
Session 490 / P238 已完成 — 寄存器的下一行已执行并推送。

**最后一波验证优先**：所有五个 P237 阶段已在源码中重新确认，且树上的基准矩阵为绿色（pytest 4171 · vitest 1316 · 快速门控 · rls_smoke 17/17 · 双方数据库上的 census 42/141）。

**P238 = M04-deeper，已完整执行**（根据 P237 寄存器原则——三项 schema-rung 行保持 REGISTERED 状态，每一项都需要其独立的波次）：
- **ADR-P238 自动包含计算**：`generate_f5` 现在将符合条件的留存资产视为视为供应（deemed supply）纳入 Boxes 1/6（分为分摊后的位置、分位四舍五入的 9% 税额、Boxes 4/8 重新推导、幂等重计算）；操作员旅程不再需要手动进行 box 覆盖；P237 文件门保持作为后备。
- **跨期系列**（LSG13-M01 的验收证据）+ **检查清单读取接口的真实性** + RetainedAsset 文档字符串重定向。TDD：8 RED 对比 3 个对照，11 GREEN。

**矩阵**：pytest **4182** · vitest 1316 · tsc/eslint/ruff/mypy 0 · mypy 测试 3432/3432 · rls_smoke 17/17（在重新启动的服务器上） · **e2e 86/86 — 第 35 次连续 mobile-nav 测试，无 TailwindCSS v4 错误** · env sweep 零漂移 · census 保持 42/141（无 rung）。Corpus → badge **5584**，所有 truth 表面已重新对齐，CHANGELOG 3.99.71，截图 2841–2846。

已交付：提交至 main 分支的 `3b62cb19`，通过 SSH 包装器推送，远端验证，密钥已销毁。建议的下一波：**M05-deeper**（结算分配账本 — schema rung）。
