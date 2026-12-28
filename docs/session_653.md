工作区存在且处于最新状态。让我拉取最新更改并检查会话文档。
工作区已更新。现在让我阅读关键文档——从最近的会话和修复计划开始。
Session 651 确认 P321 已完全关闭并已推送。当前的一波是 P322。现在让我来消化核心项目文档。
现在我来读取 P321 修复计划（检查遗留项目）以及 P320 计划。
P321 计划已完全执行，登记项有待处理。现在让我阅读剩余的核心文档并检查环境状态。
现在让我检查一下环境状态——确认 4 项服务 (PG, Redis, backend, web) 是否仍在运行。
All 4 services survived and are running (PG 17, Redis, backend :8000, web :3000). Let me verify they're healthy and responsive.
All services healthy (PG connected, Redis PONG, backend healthy, web 200). Now let me review the audit reports and the P321 changeset to plan the fresh audit.
服务运行正常，P321 的变更集已确认。现在让我检查测试配置（vitest/playwright）并获取规范的测试调用。
两个测试配置均已存在且稳定（满足之前波次的要求）。现在让我获取规范的测试调用，并在后台启动基准测试套件。
现在，让我按照既定规范，在后台启动基线 pytest 测试套件。
两个基准套件都在运行中。在它们执行期间（约 10-15 分钟），让我对最新的 P321 代码进行初步审查 —— 从新的对话开始。
该对话框看起来结构良好。让我来审核一下 hook 扩展和 row action 的配置。
连接方式符合 family 模式。现在我来检查一下同级对话框中 numeric-input 验证的 family 模式。
The family convention uses zod with numeric refinement, but review-figures-dialog has no numeric gate. Let me check the backend's box validation and the file dialog's box input pattern.
Backend validation is fail-closed and robust. Let me check the P321 vitest family's honesty and the numeric-input comparison surface (F5BoxesPanel).
coverage-dialog 也使用无客户端校验的纯 `inputMode="decimal"` ——因此该对话框与代码库的整体规范保持一致。让我验证一下 detail 查询的 invalidation 是否符合 certify-success 的前缀。
Query invalidation prefix 已正确匹配。现在让我检查 `review service` 的 `status gate` ——看看在已经是 `REVIEWED` 的行上执行 `review-with-boxes` 会发生什么（`stale-row race class`）。
状态控制闸（status gate）采用了安全关闭设计（仅限 `COMPUTED`）——陈旧的 UI 竞态条件（stale-UI race）在后端会被拒绝。让我检查一下基线（baselines）的进度，并进行实时的 `pillow` 观测检查。
Pillow L-06 监控项已重新验证——PyPI 上最新版本仍为 13.0.0，修复尚未发布。现在让我扫描 4 份新审计报告中的登记册，以查找未解决的行。
ORM retention family 在 P318 中关闭了 H-04 行。让我扫描报告 3 和 4 的登记册，查找任何未处理的行。
The reports' registers are closed/standing per P318-P321. Let me check the P320 plan's standing rows and the baseline progress.
No outstanding actionable items in P320/P321 plans — all standing rows are owner-side or standing watches. Let me finish the P321 test family audit.
P321 hook family 很诚实。现在来看看用户强调的重点——移动端导航菜单。我来静态检查一下 nav 组件的 Tailwind v4 类名。
Shell 带有 `canonical` Tailwind-v4-safe 类 —— 静态布局完好。让我验证一下后端与对话框 17 项列表之间的 box-set 对齐情况。
在 17 个项盒的对等集合上实现完整对等。现在让我检查一下文件侧 UI 对话框——即文件时复选框提交功能是否具备 UI 交互通道（即相同 `r3-M-03` 类的下一个候选对象）。
文件对话框是预期的 P145 转录形态 —— 符合规范。在运行基准测试的同时，让我来运行快速的 frontend 检查（tsc + eslint）。
All ratchets green (mypy 0/0 + 3428/3428, ruff 0, tsc 0, eslint 0). Let me update progress and do the live mobile-nav probe.
Logged in. Now the mobile viewport probe — the drawer open/close cycle.
Mobile layout confirmed — the "Open navigation" button renders. Now the drawer open probe.
抽屉已打开（translate-x-0，8个链接可见，body 已锁定）。我来检查一下正确的触发器 `aria-expanded`。
The core probe is green — drawer open with the correct compiled transition property. Now the close cycle (Escape, then re-open + backdrop).
Escape cycle verified — the drawer closed fully (translate-x-full + invisible, body restored). Now the backdrop-click close test.
抽屉已打开；背影的中心被抽屉本身遮挡。我来通过右侧的一个点，在 DOM 层级点击背影。
Backdrop click closes the drawer correctly. Now the X button and link-navigation auto-close tests.
切换开关本身带有 aria-label 的切换（“Close navigation”）。让我点击它（X-close 交互操作）并测试 link-navigation 的自动关闭。
完整的 11 点移动端导航探测测试已通过 —— 侧边栏打开/关闭，转场效果编译正确，导航链接自动关闭，且 **无 Tailwind v4 bug**。让我检查一下基线进度。
Vitest baseline 1418/1418 green. While pytest continues, let me verify the reason-bound family posture — the P319/D dialogs' maxLength handling.
三个 P319/D 对话框镜像了后端通过 zod 设置的边界 —— P321 对话框是唯一一个没有镜像的（缺少 500 字符限制、缺少数值解析门）。这是 P322 的 A 行。让我来验证一下 Decimal 空格边界行为。
NON_NEGATIVE_BOX_FIELDS 已确认（仅限 box13）。让我检查一下 P321 对话框测试的剩余行，并抽查 docker 家族 + .env.example。
All deliverable families exist. Let me check the pytest progress and worklog state, then write the P322 plan.
`worklog` 结构已确认（最新在头部，324 个条目）。现在让我检查一下各波次（waves）所使用的 `hooks-tier` 覆盖率测量调用，然后编写 `P322` 计划。
Coverage invocation confirmed (`npm run test:coverage`). Now let me write the P322 remediation plan based on the validated register.
计划已保存。现在让我阅读完整的 P321 对话框测试文件，以准备符合其风格的 RED 系列。
Now let me check pytest baseline progress before writing the RED family.
Pytest is still running. Let me write the RED test family for the P322 A row (TDD RED-first).
Now the RED run — the family must FAIL (the gates don't exist yet).
**RED confirmed — 5 rows fail, the control row passes.** Now the GREEN implementation in the dialog.

I'll re-orient to the current state of the workspace, then continue from where the previous session left off (mid-TDD GREEN implementation for the P322 A-row).
工作区完好——main 分支位于 P321，包含两个来自上个会话且未提交的 P322 产物：修复计划以及 RED 测试系列。让我重新梳理这两个文件，并检查后台服务。
计划已完整并经确认。现在进行上个会话结束时编写的 RED 测试系列：
RED family 已完成并写入。Git status 显示只有未跟踪的文件——该 dialog 本身尚未被修改，因此 GREEN 的实现是确切的恢复点。让我来验证服务并读取当前该 dialog 的源码。
后端运行正常（数据库已连接），Web 开发服务器已启动。后台 pytest 已不存在（沙箱已回收）—— 最终的完成套件（close-out suite）无论如何都会在 Wave C 阶段重新运行它。现在是确切的恢复点：读取对话框源码并实现 GREEN 门控（gates）。
完整的对话源代码已内化。在实施 GREEN 之前，让我重新确认此沙箱中的 RED 状态（沙箱已被回收；无论如何，该闸门都值得重新建立），并检查现有的 P321 家族测试文件。
现在在实施之前在此沙箱中重新确认 RED 状态：
在这个沙箱中已重新确认 RED：5 个失败 / 1 个通过（控制行通过）。现在开始进行 GREEN 实现。首先，我先快速扫描一下 P321 family，以确保新增的门控不会破坏其契约：
P321 family 针对有效值进行断言 —— 新的 gate 不会影响它。现在正在对话框中实现 GREEN：
已实现所有修改。现在进行 GREEN 验证 —— 包括 P322 边界测试系列和 P321 系列：
GREEN 已确认 — 6/6 P322 行 + 4/4 P321 行，契约对有效路径保持不变。现在开始执行全套 ratchet（vitest full + tsc + eslint）：
tsc 0, eslint 0。在完整 vitest 运行期间，我来准备 LIVE walk（Wave A 关闭项：通过真实对话框进行的 malformed-value 探测 + 有效 certify）。首先检查之前是如何执行实时遍历的（登录 + 一个 COMPUTED 返回行）：
在 vitest 运行的同时，我来准备 LIVE walk。首先，检查 e2e runner 是如何进行身份验证的，并找到实时登录 credentials：
Demo credentials 已确认：`demo@ledgersg.sg` / `demo1234pass`。让我验证一下实时后端的登录情况，并找一个 COMPUTED 行（或创建临时的一次性行）用于实际操作：
登录成功。现在查找演示组织的 GST 申报表 —— 我需要一个 COMPUTED 行来执行实际操作：
已获取组织 ID。现在正在列出 GST 申报表以查找 COMPUTED 行：
所有行均为 DRAFT/REVIEWED/FILED——暂无 COMPUTED 行。根据 P321 一次性季度原则，我将为 2025-Q3 的一个静默季度创建一个一次性 return（早于所有演示梯级），并通过 API 进行计算。首先检查 compute endpoint 的结构：
计算通道为 `POST /gst/returns/{id}/?force=true`。创建一次性静默季度回报并对其进行计算：
返回了 0 个周期 —— 很可能是一个 date-floor 规则。让我检查一下 create service：
“已创建 0” 很可能意味着该窗口已存在对应的同类项。让我列出所有申报记录：
2025-Q3 的草稿行已经存在（`62c3722d` —— 我冗余的 create 被幂等地跳过了，这是 P179 窗口契约）。直接计算它：
该行已计算（静默季度，全为零——正是 P321 线上演练（live-walk）的结构）。在驱动 UI 之前，让我先检查 vitest 的进度，然后加载 agent-browser 技能：
agent-browser 已准备就绪。正在启动 LIVE 演练 —— 先登录：
已登录。正在导航至报告页面：
The GST returns table is under the "GST F5" tab:
2026 年的数据行显示为当年。我需要分页才能跳转到 2025 年的数据行：
分页已禁用——表格由顶部的日期筛选器驱动。让我检查一下 returns 面板的筛选语义：
“指定日期”（As at）输入框控制着 GST 年份。将年份微调框设置为 2025：
这个 2025-Q3 COMPUTED 行显示了 "Certify figures"。打开对话框：
对话框已打开，提交按钮已禁用（P321 原有门槛）。现在开始格式错误探测——在 Box 6 中输入 "abc"，并填写一个原本有效的原因：
实时畸形值探测为绿色（通过）——行内错误已渲染，提交保持禁用状态，往返请求从未触发。捕获此状态（该波次的产品表面截图）：
截图 1 已通过 PIL 验证。在修正之前，在同一会话中也对清空字段的情况进行快速探查：
实时确认字段已清空。现在开始绿色（通过）路径 — 将 Box 6 修正为 50.00 并提交：
该行已实时完成状态流转 COMPUTED → REVIEWED，认证数据为 50.00。验证 API 上的详情回显（box6 已认证 + 服务器派生的 box8）：
LIVE 验证已全部完成 —— 已通过真实技术栈确认 box6=50.0000，服务器派生的 box8=50.0000，以及备注中的计算值与审定值之间的 delta。波次 A（Wave A）已关闭（RED → GREEN → 实时运行）。正在捕获剩余的波次截图并检查 vitest：
移动端导航栏在 375×812 分辨率下打开，包含所有 8 个链接，已启用主体锁定（body lock）。捕获移动端导航（截图 3）：
Escape 键关闭抽屉，恢复主体。现在是第 4 张截图——返回桌面端并捕获报告桌面表面：
4 张截图已全部捕获。正在验证 `non-blank pixel ratios`：
全部 4 个已验证（暗色主题界面）。正在检查完整的 vitest 运行情况：
Vitest 仍在运行中。同时启动后端卡扣（ruff + mypy，然后是 pytest）：
Mypy 报告了 828 个错误——调用方式必须是特定配置的。正在检查标准调用：
规范门控是带有固定基线的 `mypy_ratchet.py` 脚本。正在运行两个代码质量门控：
两个 `mypy` 指标均已达标（0/0 + 3428/3428 — 与 `P321` 完全一致）。正在运行剩余的 `ruff` 指标并进行 `vitest` 测试：
Vitest 仍在缓冲中。在等待的同时，我会在后台启动最终的 pytest 测试集——首先从开发沙盒技能中检查标准的调用环境：
已在技能中记录了规范的 pytest 环境。正在后台启动最终测试套件（首次运行预计会针对尚未重新锁定的计数界面显示预期的 corpus-pin 类，然后进行重新锁定的第二次运行）：
Vitest 进程过早终止。正在读取完整日志：
Vitest 进程死亡（未使用 nohup）；pytest（使用了 nohup）存活。正在使用 nohup 重新启动 vitest：
两个大测试套件正在运行。在它们运行的同时，我来调查一下 Wave C 的 `corpus re-pin` 表面 —— 正在寻找 `manifest` 和 `pin` 测试系列：
清单很明确。现在正在查找文档表面上用于检查计数是否对应的语料库固定测试：
最准确的方法：pytest 运行将会明确指出确切的未固定（unpinned）表面。在运行期间，我来检查一下检测到新计划文件的固定（pin）测试类：
Pytest 进度为 60%。在两者都完成的同时，让我找一下哪个 pin family 会检测到新的 plan 文件：
Pinned 测试会动态读取最新的计划编号 (322)，且每个 "wave-labeled" 表面都必须匹配。Pytest 的失败将列出确切的表面。正在检查测试进度：
在运行测试套件的同时，我先检查一下海报的计数单元格和波次标签，以进行 P322 系列的更新：
海报单元格已映射。现在是 README/AGENTS/CLAUDE/PAD/DEPLOYMENT 计数单元格：
所有记录点已映射。正在检查测试套件进度：
OOM 已确认 — 4.1GB 内存无法同时运行两个测试套件以及 Chrome。正在关闭浏览器并顺序运行测试套件：
Pytest 首次运行：5324 个通过，3 个失败——这是预期的语料库锁定签名（海报表面命名了旧波次，而 docs/ 中的新计划为 P322）。现在启动 vitest（内存已释放）：
在运行 `vitest` 的同时，我正在读取 3 个失败的 `pin tests`，以精确映射所需的 `re-pin`：
3 项失败都指向了海报的 wave-label 单元格——正是已映射的 P322 系列。现在开始调查 API 指南的头部窗口 (p207) 以及 CHANGELOG 的结构：
p207 窗口遵循其自己的原位约定 —— 在编写指南附录后，我将测量 P215 备注的偏移量并加宽窗口。正在检查 vitest：
Vitest 一直静默终止。正在前台运行它以查看实际输出：
The `--reporter=basic` flag was invalid. Running the canonical form in foreground:
**vitest 1424/1424 (175 files) — 已通过 (GREEN)。** 现在是覆盖率运行（Wave B 的变更后度量）：
覆盖率运行中出现一个不稳定的超时错误（auth-provider-session — 在覆盖率检测下出现 3s waitFor 超时）。正在隔离并重新运行进行验证：
它在隔离状态下复现——但几分钟前通过了完整套件。正在检查测试：
测试通过 —— 这是一个真正的时序敏感型不稳定测试（known band，而非回归错误；完整测试套件在此已通过 1424/1424）。正在重新运行覆盖率测试以获取清晰的指标：
Hooks 层的测量值完全处于 P321 姿态（76.92/75.94/76.55/65.34 —— 低于 79/79/79/66 的锁定未变；诚实地保留了漂移区间）。正在确认本次运行的测试套件结果：
覆盖率测试套件 1424/1424 已通过（GREEN）。现在运行 e2e 完整运行器 —— 首先验证后端绑定是否正确：
后端绑定规范。正在运行 e2e full runner（预计 6-7 分钟）：
**e2e 86/86 全部通过 (6.5m)** —— B 波次完成。进入 C 波段的交付物：语料库重新锁定。首先定位所有文档中的版本单元格：
Docker 系列已确认。现在开始执行 corpus 重新锁定——从 manifest 开始：
现在是 CHANGELOG 3.143.0 的条目：
CHANGELOG 已完成。现在处理海报的 P322 系列（8 个修改）：
海报已完成。现在是 README 的计数单元格：
README 修改已完成，但有两个单元格需要 wave-label 刷新（第 111 行和 npm-test 注释）：
README 已完成。现在处理 AGENTS.md 和 PAD（单元格形状共享）：
输出显示为 PAD 内容，但我刚才编辑的是 AGENTS.md ——让我来确认一下到底发生了什么：
AGENTS.md 是 PAD 的镜像——修改已正确应用。现在正应用于 PAD：
PAD 的版本单元格已落地；其计数字格仍需要更新。现在开始应用它们：
PAD 计数单元格已完成；关于预期输出（expected-output）的注释块仍然显示旧的 172：
现在处理 CLAUDE.md 和 ledgersg_SKILL.md：
历史引用保持不变；仅有当前状态单元格 L1825 和版本单元格：
现在是 API 指南的 3.109.0 版本条目（前置在 3.108.0 之上）：
现在测量 P215/P214 的 note offsets 以加宽 p207 窗口（遵循其指定的原位约定）：
P215 现在位于 72324 —— 超过了 72000 的窗口。按照既定的就地约定将其扩展至 74000：
现在是 docker 系列和 DEPLOYMENT 的数量：
这两行在不同的文件中——正在拆分编辑：
现在是 DEPLOYMENT.md 的 vitest 行：
现在进行 dev-sandbox 技能更新（统计 + P322 课程）：
正在添加 P322 教训模块并重新设定介绍数量：
现在进行 `.env.example` 的零偏差实时检查（截止时间）：
根目录下的索引指向应用级模板。正在针对实际模板重新运行扫描：
之前的扫描约定范围不同（生产环境设置，不包括 `test-tier` 文件）。正在匹配该约定：
在既定约定下实现零偏差（47 ⊆ 48；web 1 ⊆ 2）。现在正在编写 session_652 文档 — 先检查一下惯例：
现在开始 worklog 条目（新的头部）：
工作日志已写入。首先快速验证那 3 个失败的 pin 测试，然后进行最终的完整运行：
另一个未固定（unpinned）的表面出现了（即 hostinger skill 行）。正在查找并重新固定：
§11 携带了另一个 vitest 数据：
Pin 系列测试已全部通过。正在启动最终的完整 pytest 运行：
在测试套件运行的同时，正在检查完整的变更区域：
变更集确切地属于 wave 寄存器 —— 20 个已修改 + 7 个新文件，没有冗余内容。正在轮询最终测试：
**最终测试套件：5327/0/0 — 通过（GREEN）。** 波次（Wave）的所有校验点（gates）均已完成。现在进行提交和推送 — 正在读取 SSH wrapper 技能：
该远程 wrapper 的默认设置已经是 ledgersg。现在进行本地提交——暂存（staging）并按照代码库（repo）的规范编写 P322 信息：
本地提交已合并 (`91cf220f`, 27 个文件)。现在进行 SSH wrapper 推送 —— 写入密钥（0600，仓库外）：
没有 ssh 二进制文件 — 按照 skill 的附录 A，使用 paramiko shim。正在检查现有的 workspace shim：
上个会话的 shim 位于 `bin/ssh`。正在将 PATH 放入其中并重新尝试：
Dry-run 已通过 — 已通过身份验证，推送将使 main 分支前进 `86da2c69..91cf220f`。正在执行实际推送：
**已推送并验证 — `91cf220f` 位于 GitHub 的 main 分支，远端引用等于本地 HEAD，密钥已销毁。** 最终状态检查：
P322 波次已全部完成。工作树干净，`91cf220f` 位于远程 main 分支，密钥材料已销毁。

## P322 — 波次总结

**A 行（本波次自身的发现，TDD RED → GREEN）：** P321 `ReviewFiguresDialog` 是唯一一个没有在客户端镜像后端输入边界的报告页对话框——现在已修复：17 个框输入中增加了 `isParseableDecimal` 校验（后端解析+有限对的精确镜像），仅在*已修改*的框上有单框行内错误（delta 一致），`maxLength=500` + 原因的状态层上限限制，扩展了提交校验。**实时演练**通过真实的对话框完成：格式错误的探测直接回答，无需网络往返；修正后的值实时认证（COMPUTED → REVIEWED，回显 box6/box8）。

**第四轮全新视角审计：** 后端在所有新角度上均验证无误；移动端导航第十一周期实时 DOM 验证通过——无 Tailwind v4 bug。

**校验：** pytest 5327/0/0 · vitest 1424/1424 (175 个文件) · e2e 86/86 (第 88 次连续移动端导航验证) · tsc/eslint/ruff/mypy 0 · 覆盖率配对保持 P321 姿态（未降低锁定标准） · `.env.example` 无偏移。

**交付物：** 语料库重锁定 (manifest P322/session_652, badge 6837), CHANGELOG 3.143.0, API 指南 3.109.0, 海报系列， docker/dev-sandbox/hostinger 技能更新， 4 张经 PIL 验证的截图， [session_652.md](/home/z/my-project/ledgersg/docs/session_652.md), [P322 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-28_P322.md), worklog — 全部提交并推送至 `main` 分支 `91cf220f`。

**后续步骤：** 下一波次从本次会话自身的审计角度重新开始全新视角扫描；P321 的 §3 待办行（z-mirror, Django 6.1 跳过, pillow L-06 监控）保持不变。
