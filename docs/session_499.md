工作区是干净的，且已与 origin 同步 —— 自上次上下文摘要以来，已有显著的进展：P240（session 494，census 44/147）**以及** P241（session 496，census 45/150，register 已关闭）都已提交并推送。让我刷新一下，看看当前状态。
拉取更新了 `docs/session_497.md`（所有者新建的文件，155行）。让我阅读它以及关键的最新文档。
This is the owner's log of the P241 session. Key line at the end: the schema-rung register is now **empty**, and the suggestion is a fresh independent audit to re-baseline. Let me read the P241 plan to see what "next items" it registers.
P241 计划的登记册是空的，且上一个会话本身记录的下一步（session_497 第 155 行）是进行一次全新的独立审计，以重新确立代码库的基准。现在让我刷新核心文档并检查环境状态（沙盒回收会终止所有正在运行的服务）。
所有 5 个服务都处于运行状态（PG :5432、Redis :6379、backend :8000、app-role :8001、web :3000）。让我来制定本次会话的计划。
路由是组织作用域的 —— 让我正确地探测它。
两个守护进程都携带 P241 代码（来自新路由的类型化 401）。现在开始对两个生产数据库进行普查。
在两个线上数据库中，Census **45/150** — P241 环境已确认。现在让我从 session_496/worklog 中查找标准门禁（canonical gate）调用，然后启动验证矩阵。
venv 已在 `apps/backend/.venv` 中确认。正在启动验证矩阵 —— 先在后台运行 pytest（耗时约 8-9 分钟），与此同时，并行运行快速门控检查。
ruff ×3 已通过，mypy 的两个 ratchets 均已通过（product 0/0，tests 3432/3432 —— 这是 two-tree 惯例；直接调用 `mypy apps common config` 会看到 apps/**/tests 文件，这些文件受 tests ratchet 管辖，而非 product gate）。现在开始剩余的后端快速门控检查。
验证邮件 token 步骤失败 —— 这是日志通道问题（session_497 中记录的教训：明确日志路径）。让我找一下 :8001 守护进程是在哪里记录日志的。
rls_smoke 17/17. 现在进行环境扫描、Docker 健康自检以及前端门控检查。
前端门禁已通过（vitest 1316/1316，tsc 0，eslint 0）。正在检查 pytest 的进度。
pytest 进度为 64%，运行正常。在运行完成期间，让我刷新一下剩余的文档——从 session_496.md（P241 波次日志）和 CHANGELOG 头部开始。
session_496 已内化。现在让我研究一下这四个审计报告的结构以及 P236 审计响应先例，以设计 P242 重新基准（re-baseline）审计浪潮。
这四份报告的基准版本均为 schema v1.2.76（P226-P235 时代）——自那之后的四个 rungs (P238-P241) 以及 P236/P237 尚未经过审计。这正是重新基准化（re-baseline）的价值所在。让我检查一下 pytest 的进度，并研究 P236 审计响应的先例。
P236 先例已内化（V系列审查结果表 → B行修复）。现在让我从这四份报告中提取未解决的遗留问题，以构建重新基准线的核对范围。
Report 1's open rows map mostly to landed waves (settlement→P239, UEN→P240, governance→P237/P241) or the IGNORED family. Two potentially-open code-level rows remain: the access-token TTL (revoke_session rider) and production-profile throttling. Let me check their current state, plus the fates of the V17 standing rows.
生产环境 TTL 为 15 分钟（开发环境 1 小时 —— 属于被忽略的镜像系列），且 P130 的 fail-closed 代理检查已合入。剩余的悬而未决的问题是 `revoke_session` 的 TTL 边界处理：即已签发的 access token 是否在会话撤销后仍能存活。我来检查一下 `auth session` 机制。
`revoke_session` 的 TTL 限制已在 P229/P230 中落地（`access_revoked_before` 截止时间，每个端点均设有类型化的 401 `access_revoked` 拒绝响应）。让我检查一下剩余的挂起行：W11、Y17、Y18、`refresh-straddle`/`mint-span` 残差。
Y18（breach-flag cutoff）和 Y17（e2e cascade teardown）是之前登记的遗留任务。让我来验证 Y18 在当前代码中的状态。
Y18 看起来仍然处于开启状态：`_alert_user` 标记了标志，但没有截止时间。我来阅读一下登录拒绝衔接处以确认 Token 的处理方式。
Y18 确认仍然处于打开状态（标记处仅对呈现的 refresh 进行了黑名单处理；没有 `access_revoked_before` 截止时间 —— 预先存在的 access token 在达到 TTL 前一直有效）。这是 P242 的一个真实修复候选对象。让我检查一下 pytest 的进度，然后继续进行审计范围映射。
UX/scope 说明：overdue-filing 提示在到期日当天或之后变得静默，以及剩余仪表盘界面中 `today` 的线程处理问题。让我检查一下它们在当前代码树中的状态。
已确认 Milestone set {14, 3, -1} — D+1 处的一个逾期警报会触发，但从 D+2 起开始静默（属于 UX/scope 决策，保持为 REGISTERED）。接下来处理关于 dashboard 的 `today`-threading 的注意事项。
pytest 已经过了缓慢区域，零失败。现在进行对未经审计的 P238-P241 接口的初步审查——让我来规划一下自 v1.2.76 基线以来的变化。
自 v1.2.76 以来有约 3,237 行应用代码插入——这就是从未经过审计的表面。在 pytest 运行的同时，让我对 P241 突破玻璃（break-glass）服务（最新、审查最少的代码）进行初步审查。
The `_expire_stale` sweeper uses an f-string SQL literal (P144 workaround, type-guaranteed UUID). Let me check its lint posture and read the rest of the service.
P241 服务已读取并清理完毕。有一个检查项：`one-live-record`（单条有效记录）不变式是在服务层实现的——是否存在数据库层面的局部唯一索引作为兜底？让我检查一下 §P241 的 rung DDL。
发现一个真实的新问题：`core.filing_break_glass` 在 DDL 中没有针对“每个组织仅限一个实时（ACTIVE）记录”的部分唯一索引 —— 这仅为服务层实现（V2/V3 的确切类，仓库自身的“服务门控 + 数据库后盾”原则）。让我检查一下 P240 的 `uen_claim` 是否有相同的情况。
`uen_claim` 的预留由 `org-table` 的 `UNIQUE` `uen` 支持（“结构设计保护” —— 已在 `DDL` 中记录）。`break-glass` 行没有类似的机制。让我验证一下 `P239` 分配的 `DDL`，然后检查 `pytest`。
pytest **4280/4280** —— 在规范裸调用中零失败。P241 树已完全验证，除了最后一关：e2e:full，它必须在前台运行。现在开始执行。
**e2e:full 86/86 (6.5m) — the 41st consecutive mobile-nav live proof, no Tailwind v4 bug.** The last wave (P241) is now FULLY validated on this environment.
继续进行审计：对这四个 rungs 进行回归评估（采用报告中的 removed-lines 方法）。
发现几个被移除的 vocabulary/whitelist token —— 请确认每一个是否仍然存在于当前的 schema 中（属于 reformat-class removals 或真正的 regressions）。
已清理 — 所有删除的 token 均为 `reformat-class`（词汇表块重写）。**四个 rungs 中无回归。** 现在开始对 P240 `uen_claim` 服务进行深度审查（特别是 P240-rider 的 `compute-only` seam）。
`ensure_uen_available` 的 docstring 标记了一个已推迟的 schema 建模缺陷（UNIQUE 中的空白与 NULL 不一致）。让我验证一下当前的实际行为 —— 空值 UEN 是否会发生冲突？
模型在 ORM 路径上将空白 `uen` 写入为 NULL（无冲突）——这是文档中记录的延迟细枝末节，并非缺陷。静态审查足够了；现在进行实证检测（报告自带的方法）。首先：针对两个新 rung 函数的 definer 套件以及 RLS 状态。
两个探测（probe）均通过（10 个 definer，0 个 public-EXEC；RLS 已启用并强制启用）。现在进行寻找 #1 的实探（live probe）：数据库是否支持为一个组织同时维护两条 ACTIVE 的 break-glass 记录？
**Finding #1 PROVEN by execution**: two ACTIVE break-glass rows land for one org (rolled back, no residue). The DB has no backstop for the "one live record" invariant. Now the Y18 live probe: does a flagged user's pre-flag access token keep authenticating?
探测结果被调试日志刷屏掩盖了，且清理过程遇到了 FK。正在抑制日志并正确重新运行。
**Y18 PROVEN live**: pre-flag access token answers 200 after the flag stamps. Both fix rows now have execution evidence. Continuing the audit: dependency health + mobile-nav source posture.
移动端导航/Tailwind v4：已清理（P23 独立 `translate` 修复完好，CSS 优先的 `@theme`，无旧版配置 —— 41 次连续 e2e 验证）。依赖项：0 个漏洞 / 无损坏需求。让我快速浏览一下 P238/P241 剩余的差异（retained_asset, mfa_service），以完成从未审计过的检查。
审计审查全面已完成。在编写计划和模块之前，让我先检查一下 P236 多族群（multi-family）波次的模块命名规范。
两个具有描述性的模块名称（遵循 P236 多家族命名惯例）。在编写计划之前，让我先梳理一下 `v1.2.80` `version-pin` 测试系列，以便调整版本。
85 个 pin sites 携带 version era —— 即 repin 系列。我已经完全掌握了情况。让我读取要 patch 的确切 `_alert_user` seam，然后编写 P242 计划。
`screen_login` 在 `generate_tokens` 之前运行——`cutoff` 标记自然位于 `discovery mint` 之前（没有 `same-second ambiguity`；其他设备的 `pre-flag token` 会失效）。让我检查一下针对 `race-catch contract row` 的 `catch-test` 先例。
P239 提供了完全相同的 live double-INSERT 先例。现在让我检查一下现有的违规测试是如何模拟语料库的（针对我的 b-rows 的 fixture 模式）。
Fixture 模式已明确。我现在已经拥有所需的一切。正在编写 P242 计划（即注册表）。
现在是审计报告本身（上一节中引用的计划）。
两条记录均已写入。现在进入 TDD —— 首先研究 P241 模块的 fixture 规范，然后编写 RED 模块。
All seams confirmed. Writing the two RED modules now.
让我检查一下最新模块中的 `fixture-annotation` 约定（`tests-tree` 的 `mypy` ratchet 要求完整的注解），并修复我的 b1 stray 参数。
Post-ratchet 模块完全避免了使用 `settings` fixture（改为使用 `override_settings`）——这就是零 mypy 行的模式。正在重写 Module B 以符合规范。
两个 RED 模块已编写完毕。在 RED 运行之前，快速验证一下 `FilingBreakGlass` 模型的字段名。
模型字段已确认。正在未修复的分支上运行 RED 阶段。
RED 确认了发现行——但 b1/b4 轻松通过了：`access_revoked_before` 默认为 EPOCH（`1970-01-01`），因此 “not None” 始终为真。正在将 b1/b4 修复为断言一个真实的最新时间戳（在未修复的版本树（tree）上会执行正确的 RED）。
**RED 已确认 — 8 个失败 / 4 个诚实对照**，完全符合计划预期。现在进入 GREEN 阶段。首先：定位 schema banner 对以及 §P241 头部，以放置 §P242 rung。
我已找到所有的修改点。正在应用 §P242 rung 和 banner 重新 pin。
应用 rung。现在进行服务捕获（RB1b）和标记截止（RB2）。
现在进行 RB2 缝合处：`_alert_user` 截止时间标记。
两个服务修复已应用。现在运行 `apply` 脚本（`apply_p241` 先例），用于将 rung 应用到两个生产数据库。
已在两个 DB 上启用 Rider，census 保持为 45/150。现在进行 GREEN 运行。
All four residuals are test-shape issues: the top banner carries "1.2.81" (no "v"), pg_index deparser normalizes the predicate cast, and b2/b5 hit the documented same-second boundary (mint and stamp in one second — the P229 semantics; a REAL pre-flag token is from an earlier second, so the rows need the P229 `sleep(1.1)` convention). Fixing the test shapes.
**GREEN: 12/12.** Both fix families landed. Now the in-step fast gates on the new code (ruff + mypy ratchets).
Mypy ratchets 两者均保持不变（新增 0 行）。模块 A 中有两个未使用的导入需要删除。
已完成，12/12。现在进入阶段 D。在后台启动全量 `pytest` 运行（即预期的 repin 之前的语料库收集），同时我构建 `repin` 脚本。
显示乱码（session-497 已知问题——文件内容有效）。现在让我对测试树中的实时 version-pin 行进行采样，以构建确切的 P242 模式。
在 run-1 采集的同时，让我研究一下 `bump` 脚本（即 P241 先例），以准备 P242 的语料库更新。
所有引脚形状均已分类。正在编写 P242 重置引脚脚本。
Repïn 脚本已准备就绪。正在检查运行 1 的记录以获取权威的 pin 清单。
Run 1 harvested: **46 failed / 4246 passed** (the expected pre-repin family). Mapping the classes.
预期由 40 个模块中的 46 个 version-pin 失败组成。现在映射计数 pin（4280/5682 行），这些行将随 bump 一起移动。
计数 Pin 是动态的（docs 与 manifest 对比）。让我获取完整的失败列表，以确保覆盖每个类别。
All classes mapped — except p160's lint-gate rows, which should pass. Let me inspect why they failed.
p160 验证机制在我的模块中发现了两个真实的 lint 问题（SIM117 嵌套 with，TC003 Path 导入）。正在修复这两个问题。
Lint 已通过，12/12。正在应用重置脚本。
已移动 42 个 pin。现在是 CHANGELOG 3.99.75 条目——读取当前顶部结构。
正在 CHANGELOG 中添加 3.99.75 条目。
现在是 API guide 3.99.47 的 PREPEND。
现在正在检查 p207 的指南头部断言（窗口 + newest-head token）。
The window HOLDS (P215 at 47824 < 48000). Extending p207's in-step docstring + the newest-head assertions.
现在清理重置脚本的插入内容，并在 p207 中添加 P242 断言。
现在进行 DEPLOYMENT.md — §4 计数行和 §13 阶梯行。
§4/§13 已完成。正在查找 §4 验证注释（census pin）。
数量保持不变 (45)；扩展验证注释以记录 P242 rider 的保持状态。
DEPLOYMENT.md 已完成。现在正在构建 bump 脚本 —— 首先验证每个 sweep 目标的当前确切字符串。
所有目标已映射。正在编写 P242 bump 脚本。
所有扫描已清理。正在检查剩余的 README/poster 版本数据（p225/p213 系列的固定行）。
两个遗留项：README 中的 Database 行以及海报的 foot-prov。正在修复这两个问题。
Now the backend README's schema row (p214 pins it to the header).
Doc ring 已完成。正在被修复的树上启动 run 2（残留环测量）。
在运行 2 执行的同时，让我研究一下 P241 截图脚本（以借鉴用于会话 498 集，槽位 2865-2870）。
正在编写 P242 截图脚本，并并行运行它（截图涉及 `:3000/:8000` → `ledgersg_dev`，不会与 `pytest` 在 `test DB` 上的运行产生冲突）。
所有六张截图均已通过验证（大小正常，六个不同的哈希值）。正在检查运行 2，同时编写 session_498.md。
session_498.md 已编写。正在检查运行 2。
8 个残留项 —— 第二轮 doc-truth 环（与 P241 的形态相同）。正在检查每一个。
p183 的裸 "1.2.80" pin（我的 repin 模式漏掉了的一种形态）+ p216 的 README Database 行。正在获取其余部分的具体失败详情。
**p110 gate 发现了一个我引入的真实 bug**：我的 §P242 索引块位于 §P241 header（最新优先的 ladder）上方，但在 fresh boot 时，§P241 尚未创建 `core.filing_break_glass` → 全量加载在 9089 行中止。DDL 区域是依赖有序的；该索引必须位于 §P241 块之后。这是 fresh-boot gate 在完成其工作（被我误归类为 run 1 中的 version-pin 类）。在修复前，让我获取剩余的 residual 细节。
所有映射已完成。关键的修复优先：将 §P242 数据块移动到依赖顺序的正确位置（在 §P241 块之后，§P240 标头之前）。首先找到 §P241 块的末尾。
全新启动证明通过（0 个错误，census 45/150，索引已就位）。现在修正应用脚本的提取锚点（该数据块现在位于 §P241 之后）。
Rider 已重新应用。现在进行 doc-truth 残余环 — 查找确切的 AGENTS/PAD/CLAUDE 行。
现在处理这两个测试侧的 pin：p183 的裸 pin，以及 p207 的窗口扩大。
现在进行 p207 窗口扩宽（48000 → 52000）。
**All 72 rows green** — the residual ring is closed (the fresh-boot gate proves the dependency-order fix). Launching run 3 (certification) + the fast gates.
ruff ×3 + mypy 均已通过。在 run-3 执行的同时，准备写入 worklog 的 Session 498 前置内容。
现在正在修正 session_498.md，以包含来自 run 2 的真实 fresh-boot-catch 故事。
Run 3 早期，零失败。现在重启两个后端守护进程以使其携带 P242 服务变更（--noreload 守护进程在修复前已启动）。
该服务脚本是 Hostinger 时代的产物 —— 沙箱守护进程（sandbox daemons）是直接启动的（与之前的会话相同）。在修复后，通过相同的命令 + 日志通道重启两者。
:8001 需要应用角色的密码（而不是超级用户密码）。正在查找。
两个守护进程均已使用 P242 代码，并已验证为最新版本（两端均为类型 401）。正在两者上重新运行 `rls_smoke` + `census`，并在前端门控上重新运行。
**pytest 4292/4292 — zero failures.** 认证运行状态为绿色（正常）。正在重新运行环境扫描 + Docker 自检，然后是最后一个节点：e2e:full 前台运行。
**e2e:full 86/86 (6.3m) — the 42nd consecutive mobile-nav live proof, no Tailwind v4 bug.** 改进后的代码树的完整矩阵状态为绿色。正在准备变更集以进行提交。
60 个修改 + 14 个新增 —— 整个变更集连贯一致。`.env.example` 已被追踪，且与代码库零偏差（代码扫描 46/47/0）。现在提交，然后是 SSH wrapper 推送。首先是提交。
已提交为 `52341b49`。现在进行 SSH wrapper 推送 —— 正在阅读 wrapper 技能说明。
位于 `/home/z/bin/ssh` 的 paramiko shim 已在 PATH 中（上一个会话的部署）。正在执行 wrapper 过程：部署 key，进行验证，执行 dry-run，然后 push。
Key 已解析 (ed25519)。进行试运行，然后执行实际推送。
试运行清理 — 远程仓库从 `9686e630` 快进（fast-forward）到 `52341b49`。正在执行正式推送。
**P242 已完成并推送。** 最后一轮状态更新：
**P242 — the re-baseline audit wave — is complete and pushed to main** (`52341b49`, remote verified by the wrapper's own gate, deploy key shredded).

**What this session did:**

1. **Validated the last wave first** (the standing doctrine): the full matrix on the unmodified P241 tree — pytest 4280/4280 · vitest 1316 · e2e:full 86/86 (the 41st consecutive mobile-nav live proof, no Tailwind v4 bug) · all gates green · census 45/150 on both live DBs.

2. **Executed the session-497 recommendation** — the fresh-eyes re-baseline over the never-externally-audited P236–P241 era (the four external reports' baseline was v1.2.76). The record: [Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md](</home/z/my-project/ledgersg/docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md>) + [REMEDIATION_PLAN_2026-12-17_P242.md](</home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-17_P242.md>). Regression assessment clean; definer/RLS/vocabulary/mobile-nav/dependency-health probes all green; every prior finding re-dispositioned — zero orphans.

3. **Two execution-proven Medium findings, both landed TDD-first** (8 RED / 4 honest controls → 12/12 GREEN): **RB1** — the break-glass "one live record" invariant had no DB backstop (my live probe landed two ACTIVE rows); fixed with the v1.2.81 partial-unique index rider (census holds 45/150) + the typed race-catch. **RB2** — the Y18 breach-flag residual: a flagged user's pre-flag token rode its TTL (live probe: 200 on /auth/me/); fixed as the seventh security-lifecycle event — the discovery login survives by construction, other devices die at their next request.

4. **The honest catch**: the p110 fresh-boot gate proved my first rider draft rode above the table it indexes (dependency-order) — the block now rides after §P241, the fresh-boot proof re-ran clean.

5. **Final certified matrix**: pytest **4292/4292** · vitest 1316/1316 · tsc/eslint/ruff ×3 0 · mypy 0/0 + 3432/3432 · rls_smoke 17/17 · env sweep zero-drift · Docker self-test PASS · e2e:full **86/86** (the 42nd mobile-nav proof, no Tailwind v4 bug). Corpus re-aimed (badge 5,694); records landed: [session_498.md](</home/z/my-project/ledgersg/docs/session_498.md>), worklog, CHANGELOG 3.99.75, API guide 3.99.47, DEPLOYMENT §4/§13, poster, screenshots 2865–2870.

**Suggested next steps:** the register now holds only owner-scope rows (branch protection, the UX/scope notes, Y17) — and my report's own closing recommendation stands: a fresh **external** independent audit round (the `Independent_Code_Review_Audit_Report_*` convention, other models) would be the strongest instrument before any production-credential posture. Alternatively, I can proceed with the UX/scope rows (the overdue-alert cadence, the dashboard `today` threading) as the next wave on your word.
