我将首先设置工作区并拉取仓库，然后系统地完成这项复杂的任务。
工作区已重置。我需要克隆该仓库。让我先制定一个任务计划。
仓库已克隆至 main 分支。现在让我来评估一下项目结构。
代码库已克隆。该代码库非常庞大（README 544KB，CLAUDE.md 234KB，包含 1087 个文档文件）。让我高效地将文档审阅任务委派给并行子智能体，同时亲自检查关键结构文件。
太好了。我现在对该项目有了全面的了解。关键洞察：

- **项目**：LedgerSG — 新加坡 SMB 会计平台（Django 6.0.11 后端，Next.js 16.4.6 前端，PG 17，Redis）
- **当前状态**：P293 已完成，badge 6494（pytest 5019/vitest 1389/e2e 86），schema v1.2.99
- **z_sandbox 镜像失败**（P294 的具体候选）：硬编码的 UEN `123456789A` 导致的 `UniqueViolation`，~146 个硬编码主机测试，3 个 vitest Tailwind v4 CSS 编译失败，1373 对比 1389 的收集差异

现在让我配置本地环境，并同时审查那 6 份独立审计报告。首先，让我检查一下安装脚本。
让我检查一下沙盒设置的技能文档和当前的环境状态，然后启动环境配置。
我理解设置流程。让我并行在后台启动所有 4 个设置阶段，同时审查审计报告。
PG 已准备就绪。在 Redis/venv/web 安装的同时，让我派遣并行子代理来审查并验证这 6 份独立审计报告。
所有 6 份审计报告均已验证。发现的问题已得到解决：大多数已在 P285-P293 中修复。剩余待处理项如下：
1. **Mirror 测试隔离**：`tests/conftest.py:93` 中硬编码的 UEN `123456789A`（导致 mirror 上 100 次失败/1772 次错误的原因）
2. **`docker/run_z_sandbox_tests.sh` 头部计数偏差**（157→158 个策略，4292→5019）+ `applied_by='manual'` 的来源重写
3. **`banking.payment` org-FK 仍为 CASCADE**（journal.entry 部分已修复）
4. **DEPLOYMENT.md 中 v1.2.90 的文档偏差**（append_event 排序仅包含在 apply_p274_rung.py 中，且从未被引用）

让我检查一下环境设置的进度。
PG 和 Redis 已准备就绪。由于工作目录（cwd）问题，venv/web 环境搭建失败了。让我用绝对路径重新开始。
两个环境配置均在运行中。同时，让我按照安装指南来设置数据库和 schema。
Schema 已加载，census 48/158 与 canonical 匹配。现在处理 app-role 密码、grants 以及法定的 REVOKEs。
安装正在进行中 (pip 正在安装后端依赖，playwright 正在下载 chromium-1208)。同时，我来根据技能 §6 创建 .env 文件。
Env 文件已设置。现在让我审计最近的变更集（P292、P293）—— 即用户要求进行严格代码审计的部分。
现在，让我并行分派两个任务：对 P293 变更集进行全新视角的审计（根据惯例，P294 会审计 P293），以及对 `vitest`/`playwright` 配置和移动端导航的检查。
两次审计均已完成。主要发现：
- **P293 变更集**：0 个严重/高危/中等问题；1 个低危（F-1：`falsy-user_id` 500 错误仅在重放路径中关闭——需要在 `refresh_access_token` 顶部进行单行门控）+ 5 条信息
- **移动端导航**：Tailwind v4 的修复已存在且正确；无 Bug
- **3 个镜像 CSS 编译失败**：环境问题——通过 `require.resolve` + `@vitest-environment node` 进行加固，使其能够应对镜像布局差异

现在，让我亲自验证这两个关键的镜像故障模式（UEN 固定 + 硬编码主机）。
我来检查一下 UEN validator 和那些硬编码了 UEN 的测试文件，以设计修复方案。
让我检查一下 mirror 日志中提到的具体失败测试文件，并区分 connect-to-hardcoded-host 测试与 assert-default 测试。
测试具有环境变量切入点（`TEST_PG_HOST`、`TEST_REDIS_URL`）。让我检查一下 mirror runner 是否使用了它们，并检查设置端口。
让我阅读一下实际的 z_sandbox 部署日志失败详情，以明确失败的具体形式。
让我检查一下所有创建带有硬编码 UEN 的组织的测试，以设计一个系统性的修复方案。
根本原因现已完全理清。让我检查一下环境配置的进度。
所有环境配置环节已完成。现在让我运行基准门控（baseline gates）。首先进行 Django 检查，然后并行运行基准 pytest 和 vitest。
在基线运行的同时，让我启动开发服务器并准备移动端导航验证。
后端已启动（401 = 新数据库，正如预期）。现在开始引导演示基板（demo substrate）。
两个开发服务器均已启动，基础数据已准备就绪。现在进行移动端导航验证——用户特别要求的检查项目。
**移动端导航：11/11 已通过** — 抽屉收缩、Escape 键处理、可见性切换、axe 可访问性、v4 `translate` 合约均在 375×812 分辨率下实时验证通过。当前代码中不存在 Tailwind v4 相关的 bug。让我检查一下基线测试套件的进度。
基准 pytest：**11 个失败，5008 个通过** —— 而不是标准的 5019/5019。让我检查一下这些失败。
所有 11 个失败都是 app-role 的 grant-posture 测试 —— 我大规模的授权操作覆盖了 schema 自身 §15 的精细授权。让我检查一下 schema 的 §15 授权块以精确还原它。
我明白问题所在了——我的整体授权（blanket grant）覆盖了 schema 自身的精细授权调节（v1.2.72 四重撤销、P286/D1 六重授权、p239/p240/p241 无删除授权、分类账只读）。让我从 schema 中提取完整的 REVOKE/特殊授权设置，并在两个数据库上恢复它。
让我创建一个授权恢复脚本，以重新应用 schema 自身的完整授权状态（grant posture）。
`schema_rung_history` 需要完全撤销 INSERT/UPDATE/DELETE（仅限 SELECT 的账本）。
所有 grant 测试已修复。我来更新恢复脚本并重新运行完整基线。
Vitest 一直在后台运行时中断。让我改用 daemonizer 来运行它。
Vitest 正在运行。我来并行重新运行完整的 pytest 基准测试。
在基准测试运行的同时，让我验证剩余的已登记项（rc==3 三元组，运行器来源重写）以进行规划。
确认了头部漂移（157→158 个策略，4292→5019）。让我检查一下基线进度。
在基准测试运行的同时，让我研究一下 P293 计划格式，以遵循其约定。
让我检查一下 `org` 删除路径，以评估 `banking.payment` 的 `FK` 修复，然后检查 `PDPA` 清除路径。
我已掌握完整的 rung 模式。让我检查一下 baseline 的进度，然后编写 P294 计划。
Vitest 基准：**169 个文件 / 1389 个通过** —— 符合标准。现在让我编写 P294 修复计划。
现在我已经掌握了制定该计划所需的一切。让我来撰写 P294 修复计划。
计划已保存。在执行之前，让我先验证一下剩余的审计引用代码行，并检查 `pytest` 基准。
**基准已确认：pytest 5019/5019，vitest 1389/1389** —— 均与规范计数相符。所有计划事实均已验证。现在开始进行“Wave A”的 TDD 执行。
现在进行 Wave A。首先，针对 UEN 隔离契约编写 RED 测试。
本地 fixture 与 conftest 共享该字面量 —— 已确认 M-B。现在开始编写 RED 测试。
RED 已确认。现在进入 GREEN 阶段：实现 `unique_uen()` 并将其整合进这两个 fixture 中。
现在更新 `test_api_endpoints.py` 中的本地孪生组件：
该字面值存在于我所添加 twin 的 docstring 中。让我来修复该 docstring。
Wave A 已通过 (53 个用例通过)。共享 fixture 已更改 —— 让我在后台启动完整套件作为回归检查，同时继续进行 Wave B。
现在开始 Wave B：`runner` 真值、`CSS-compile` 加固以及 `playwright` `junit reporter`。让我读取一下 `CSS` 测试当前的 `resolver`。
现在进行 Wave B4：使用基于运行时的解析和 node 环境来加固 CSS 编译测试。
解析策略已验证。现在开始编写 B4 加固。
现在添加 B4 布局独立性测试（针对 hardened resolver 的 RED→GREEN 测试）：
node 环境破坏了引用 `window` 的全局设置文件。让我使 setup 具备防御性。
CSS test 4/4 green under node environment. Now B1-B3 (runner truths) and B5 (playwright junit).
Now B5: playwright junit reporter.
Wave B 已完成。我来检查一下 Wave A 的回归测试，然后开始 Wave C。
在回归测试运行的同时，我将通过读取当前的 `auth_service` 代码来进行 Wave C 的准备。
现在正在编写 Wave C 的 RED 测试：
全部 4 个 RED 已确认，controls 均已通过。现在进入 GREEN 阶段 —— 实现 C1、C2、C5 以及 C3/C4 折叠。
现在进行 C4 折叠（本地 UUID 导入）和 C5（标记器 `applied_by` 形状检查）：
现在执行 C5 —— the stamper 的 `applied_by` 形状检查：
需要两处测试修复：正确的 `ValidationError` 导入（仓库的 `common.exceptions` 基类）以及 stamper 路径（`parents[4]`）。
Wave C 已通过。现在进行 C4 的后半部分——管理员命令中的 survivors 访问结构：
p256 在独立运行时可以通过 —— 可能存在测试顺序依赖。让我重新运行该组合以检查其确定性。
77/77 — 瞬态。现在进行 Wave D：schema rung v1.2.100。让我研究一下 v1.2.98 rung 测试模式。
正在编写 v1.2.100 的 Wave D1 rung 测试（先进行 RED）：
全部 6 个 RED。现在开始实现 schema 变更。首先是内联 FK、版本号横幅、变更日志以及 seed：
编辑 1-3 已应用。现在进行 seed 和 end banner 的编辑，并使用 python 以确保字节精度：
Rung 区块放置正确。现在正在编写 apply_p294_rung.py，并以 p288 作为约定模型：
现在开始编写 `apply_p294_rung.py`：
现在是 rc==3 三重采用 (D3)：
Now apply the rung to both local DBs and run the Wave D tests:
阶梯（Rung）已应用 —— 测试数据库（test DB）准确捕获了 3 个孤立残留行（即 NOT VALID 回退的用途）。让我清理它们并验证 FK：
该测试的 "newer" 版本 (1.2.100) 现在与新的种子冲突。请将其提升至 1.2.101：
测试自身的探针使用了字典序 `ORDER BY` —— 随着版本号变为 1.2.100，这一潜在缺陷显现了出来（'1.2.99' > '1.2.100' 是按字典序比较的）。请修改探针，使其直接查询头部对应的行：
psql 不会将 stdin 绑定到 `%s` —— 直接插值标头值（仅包含数字和点，受 repo 控制）：
BankAccount 需要一个 GL account。让我检查一下既定的测试模式：
所有 40 个 rung-family 测试均已通过。现在处理 D4 —— DEPLOYMENT.md 中 v1.2.90 的文档间距：
现在将 v1.2.100 条目添加到 DEPLOYMENT rung manifest 中：
Wave D 已完成。让我检查一下 Wave A 的回归运行，并开始更新后的全量测试套件：
这 6 个失败是 `corpus-drift` 门控（在 `schema` 1.2.100 + P294 计划中预期 —— 它们会在 `Wave E` 的 `corpus` 重新锁定时解决）以及我新代码中的 `lint`/`mypy` 门控。现在让我来修复 `lint`/`mypy` 问题：
现在进行 mypy 检查：
一切正常。让我启动权威的全量后端套件，并运行 `mypy` 棘轮：
mypy 测试 ratchet 保持在 3428/3428。在运行最终测试套件的同时，我来开始 Wave E。首先，找到需要重新锁定的语料库表面（corpus surfaces）：
让我检查一下 definitive run 的进度，并开始 corpus 的重新固定。首先是 poster：
poster re-pin 所需的一切已确认。但首先——p211 中出现了一个失败。我来检查一下：
Another in-step re-pin (the established pattern). Updating to 1.2.100:
现在进行全面的 corpus 重新固定。让我找出所有包含 P293 计数的表面：
语料库重置（re-pin）非常精细（绝不能修改历史引用）。让我检查一下偏差门限（drift gate）的具体表面列表，然后进行委派：
Corpus re-pin complete (144/145 doc-truth gates; the 1 failure needs my CHANGELOG entry). Let me check the definitive run:
在我重新固定（re-pin）之前，运行捕获到了文档——但有些可能是真实的。让我来检查一下关键的那些：
Schema 注释一致性中断 —— 我的 changelog/rung 注释中带有撇号（即文档中记录的 §0.14a 陷阱）。让我来修复它们：
The regex was too naive. Let me just re-run the actual parity test:
内联 FK 注释（第 1704 行，在 4577 行的 `RS-AT` 运行之前）仍然包含 "report 5's"。此外，变更日志中还留有 "GL's"。正在修复这两个问题：
Parity fixed. Now the header literal re-pin:
让我批量运行所有剩余的失败文件，以查看重新固定（re-pin）后的当前状态：
我的 p244 修复引入了一个 S608。正在使用 psql 的变量绑定（`: 'ver'`）—— 具有防注入能力且 lint 检查干净：
更多进行中的字面量。首先，我来检查一下 p244 a3（可能受了我的 -v 修改的影响）：
在修改 schema 文件以移除单引号之前，ledger 记录了 checksum —— 重新运行 stamper 即可重新记录：
两项修复：p103 的另一个字面值，以及 p244 中的 psql 参数顺序（`-v` 必须在 `-tAc` 之前）：
现在添加 CHANGELOG 3.116.0 条目（这将解决了 g5 问题）：
psql 的 `:'var'` 在 `-c` 中无法进行插值。请使用经校验的插值（代码库控制的值）并进行形状断言：
noqa 必须位于拼接的起始行：
所有 corpus gates 已通过。我来启动确认套件并处理剩余的 Wave E 交付成果：
现在进行 E3 —— DEPLOYMENT.md 的全新主机重写。让我研究一下它当前的结构：
DEPLOYMENT.md 中已经有了全新主机的流程。让我验证其步骤，并添加 `grant-posture` 课程（我现场学习到的内容）以及 v1.2.100 运行阶段：
快速路径已存在。现在让我找到 DEPLOYMENT §4 的 grant block 以添加 grant-posture 恢复课程：
让我更新一下 dev-sandbox skill 的 §3 grant block，并结合完整的 posture 恢复情况（E6 —— 我现场课程学习成果）：
E3/E6 已完成。现在进行 E4 —— 后端 Docker 配置。让我检查一下所有 4 个文件的当前状态：
`initdb` 链需要 `P294` 就绪：真实的溯源值以及 `v1.2.100` `RESTRICT` 探测。我来检查一下 `compose` 和健康检查结构：
Compose 已经很好地构建完成了。接下来是 P294 的 Docker 改进 —— initdb 挂载可靠性与 v1.2.100 首次启动探测：
现在，健康检查器中的稳定状态孪生探测：
Docker 系列测试通过（39 个通过）。在测试套件确认的同时，我来检查一下 README/AGENTS/CLAUDE 中关于 Docker 方法的部分：
README 的 Quick Start 缺少了 Docker 的替代方案。我来添加它：
现在处理 AGENTS.md 和 CLAUDE.md 的 Docker 指针：
AGENTS 已经有了 Docker 部分；添加 P294 的就绪状态：
CLAUDE.md 中已经涵盖了 Docker。现在处理 E2 —— 根目录下的 `.env.example` P294 扫描行：
无偏差。追加 P294 清理行：
现在是 z_sandbox 摘要中的 P294 上游行，然后是截图：
在这两个测试套件运行结束的同时，我来截取屏幕截图 (E9)。让我检查一下之前的捕获方法：
让我验证一下开发服务器（dev servers）是否已启动，并编写 P294 截图捕获：
路径解析有误 —— 截图存放在 `apps/docs/screenshots`。正在移动它们：
屏幕截图已验证 5/5，并在捕获中验证了 drawer 合约。现在处理会话日志和工作日志（E10）：
Vitest 最终版：**1390/1390**。让我检查一下 8 对 9 个链接的问题，以确保会话日志的准确性：
已确认：8 个导航链接 + 1 个侧边栏链接 = 上一份证明中的“9 个链接”。现在开始编写会话日志：
现在前置 worklog 条目：
在编辑过程中，运行过程捕获了中间状态。现在让我重新运行失败的集合：

The workspace is intact with all P294 changes uncommitted. Let me check the state of my remediation plan and the test suites.
所有服务仍在运行中（PG、Redis、后端 :8000、前端 :3000）。让我查看 P294 计划和 session_594 日志，看看具体进行到哪一步了。
The session log is complete. The last action per the summary was re-running failed test collections that captured intermediate states during edits. Let me check the state of the test suites and the worklog.
The final pytest run (final2) captured 31 failures — these were the "intermediate states" issue from the summary: the run raced with my corpus edits. Let me verify one of these test shapes, then re-run the definitive suite.
The failure mode is clear: pytest-final2 raced with my v1.2.99→v1.2.100 re-pin edits. Let me verify the current pin state of those 31 test files, then re-run the failed collections.
The re-pins are incomplete — only p110 was re-pinned to 1.2.100, the rest still pin 1.2.99. The session was cut off mid-re-pin. Let me check the schema's current version and the full set of files still pinning 1.2.99.
Schema 位于 v1.2.100；许多测试仍固定在 v1.2.99 —— 步内重置（in-step re-pin）未完成。让我从 final2 中提取确切的 31 个失败项，并确定哪些文件需要重置。
31 个失败的测试需要将固定版本从 1.2.99 升级到 1.2.100。让我检查一下已经在 `p110` 中完成的重新固定（re-pin），以遵循完全相同的约定。
The convention is clear. Now let me inspect every remaining failing file's 1.2.99 reference context to re-pin them surgically.
Let me verify all 31 failures in final2 are version-pin races (not other defects) before re-pinning.
All 31 failures are version-pin races — zero functional defects. Let me check the changelog-head and END-banner shapes the special pins read, then write the re-pin script.
Schema END banner and changelog head confirmed at v1.2.100. Now I'll write the re-pin script for all 30 remaining files, following the established P294 in-step convention.
33/33 pins moved. Now verify no live 1.2.99 pins remain, then re-run the failed collections.
Clean. Now re-run the 31 failed collections plus their sibling classes to confirm green.
Both re-pinned halves green (195 + 261 = 456). Now launch the definitive full backend suite in the background, and check the vitest final state meanwhile.
Vitest 1390/1390 confirmed final. While the definitive pytest runs, let me re-run the lint gates on the re-pinned files.
The warnings ratchet shows +3 over pin. Let me identify the new warnings.
All warnings are the same staticfiles UserWarning. Let me check the baseline and whether staticfiles/ existence affects the count.
Clean HEAD also measures 199 — the +3 is environmental (my fresh venv vs the pin-era venv), not a code regression. Let me find the warning's exact source to resolve it honestly.
Let me test the P268-era tree in my environment via a worktree to determine if the +3 came from tree changes or environment.
Decisive: the P268 tree in my environment measures exactly 196 — the pin. The +3 came from tree changes in P274–P288 waves that never ran this manual ratchet. Let me find the 3 new client-instantiating tests.
这 3 个新的 P274–P288 文件引入了警告（p275=3，p282=1，p274=1，因修改而净增加 3 个）。所有这些都是 whitenoise 开发环境噪声。根据 ratchet 的机制，可靠的修复方法是在源头消除该噪声。让我检查一下 STATIC_ROOT 和 gitignore 的状态。
STATIC_ROOT = BASE_DIR/"staticfiles", not gitignored, no session fixtures yet. The honest fix: a session-scoped autouse fixture ensuring STATIC_ROOT exists (kills the whitenoise noise at source), then re-pin the ratchet DOWN. Let me prototype the middleware-load trigger first.
The warning fires on first request through a Client. Now the TDD fix. First, let me read the conftest head for imports and style.
Now write the RED test first, following the P294 test-file conventions.
RED confirmed. Now GREEN — add the session fixture to conftest.py.
w2 green, w1 still red. Let me see the actual failure message.
The healthz route needs DB access. Any path loads the middleware chain — use a 404 probe instead.
GREEN. Now measure the family scope with the fix.
Family count collapsed 199 → 1. Let me identify the last warning, then re-pin the baseline down.
Major find: the `-p no:cacheprovider` line is a **dead ini key** — configparser parses it as option `-p no` (unknown-config warning every run), so P187's cache-disable never engaged. That's the last warning. Let me check for tests pinning pytest.ini's shape, then fix the ini.
No tests pin the line position — and `.pytest_cache` exists in apps/backend, confirming the provider was never actually disabled. Fix the ini now.
Ini fixed, provider truly disabled, zero warnings. Critical check: with cacheproprovider disabled, no test may use pytest's `cache` fixture. Also verify the definitive run's timeline.
final3: **5034 passed** — the re-pins held (without my 2 new tests, created mid-run). The `cache` usages are Django's cache framework, not pytest's fixture. Now re-pin the warnings ratchet down and verify.
Ratchet reports a collection error now — let me reproduce its exact command to see why.
The ratchet itself has a latent bug: with a legitimate **zero**-warning count, its empty-summary heuristic false-positives on the substring "error" (from `test_error_envelope_unification_p209.py` in the collected paths). That branch was never exercised before — the family never measured 0. Fix the discriminator.
**RATCHET OK — 0/0.** Honest shrink: 196 → 0. Now the definitive full suite with everything in effect (expecting 5036 = 5034 + 2 new).
While final4 runs, let me verify the e2e evidence from the earlier run (junit reporter was a Wave B5 deliverable).
final4 正在进行中。同时，对刚修改的文件（`conftest`、新测试、`ratchet` 脚本）运行 lint 检查。
HEAD passes; my function-local imports are the issue. Restructure to module-level imports matching file style.
Config-boundary interaction: mixing files across the root/backend ruff configs in one invocation. The canonical gates are boundary-scoped — run both properly.
All root-gate errors live in `skills/` — excluded by the owner's instruction. Run the root gate excluding it.
All canonical gates green; the 11 root errors are pre-existing doc-archive scripts untouched by my diff. Check final4 and re-run mypy ratchets after the conftest change.
两个 mypy 棘轮均保持稳定。现在，在 final4 完成的同时，让我来映射 corpus 中确切的 live 5034/6510 pin。
93% and progressing. Let me find the corpus-truth gate test that cross-checks all count surfaces — my updates must keep it green.
**DEFINITIVE: 5036 passed, 0 failed, 0 skipped** — warnings collapsed 1215 → 171 (whitenoise family gone suite-wide). Now run the canonical e2e suite with the junit reporter.
Now let me read the exact lines that need surgical edits in the main surfaces.
CHANGELOG structure captured. Check e2e progress before finalizing numbers.
e2e 正在执行。同时，编写语料库更新脚本（仅在 e2e 确认后执行）。
The e2e process died silently. Run it in foreground to see why.
e2e works in foreground — the background job got reaped. Run it detached with setsid.
**e2e: 86/86 passed (6.5m), junit emitted** — all gates confirmed: 5036 backend + 1390 vitest + 86 e2e = badge 6512. Quick tsc/eslint re-verify, then run the corpus re-pin.
My screenshot capture script carries the eslint errors. Let me inspect and fix it.
I introduced an error in the mobile login selector — fix it back to the original.
Whole-tree eslint clean. Re-run the rewritten capture script to regenerate and re-verify the 5 screenshots.
Screenshots verified. Now execute the corpus re-pin.
All 35 pins moved. Now update session_594.md's measured-gates section with the tail addendum.
Now insert the gate-hygiene tail (Wave F) section before the measured gates.
Fix the garbled filename typo and align the script-reference convention with the repo's provenance pattern.
Session log done. Now update the worklog entry.
Fix the missing space after my insertion and update the trailing badge/manifest counts in the certification.
Worklog updated. Now add the gate-hygiene bullet to CHANGELOG 3.116.0.
Now update the P294 plan document with the tail addendum.
Plan updated. Now check for any remaining live 5034/6510 pins I may have missed, including the docker runner.
All pins clean. Verify the manifest and re-run the corpus-truth gates.
Two fixes: the manifest note's "+15" and the poster's stat note. Let me check the gate's expectation.
Gates green. Check for any other tests that read the manifest note or docker surfaces.
All gates green. Final pre-commit sweep: check the CI diff, clean up the worktree, verify no stray artifacts.
CI diff is the junit upload (correct). One more definitive full-suite pass against the FINAL corpus state — the doc-truth gates read these surfaces at runtime.
While final5 runs, verify the docker/ folder deliverables are complete per the original instruction.
**最终权威结论：5036 个通过，0 个失败，0 个跳过**（119 个警告 = 相比 final4 有 GC 噪声波动，无棘轮限制）。一切已验证。现在准备提交。
No ssh binary — the runbook's paramiko shim (Appendix A) is needed. Let me read it.
Paramiko ready. Now write the shim, stage everything, and commit.
Extraction failed (empty file). Let me locate the code block boundaries precisely.
Shim ready. Now stage and commit everything.
The sandbox remediation commits use "Z User <z@container>" — matches current config. Commit now.
Committed `955f4023`. Now set up the SSH key and dry-run the wrapper.
Dry-run green — remote at `4da9efce`, push would be `..955f4023`. Real push now.
**P294 已完成并推送。** 从上一个会话结束的地方继续：

**已完成的内容**（恢复点：基准运行与 v1.2.100 重新锁定产生竞争）：
- **完成了 33-pin 重新锁定** — 30 个依然固定为 `1.2.99` 的测试文件已移至 `1.2.100`；两部分重新运行均通过（195 + 261）
- **基准规范尾部发现的三个潜在缺陷，均已通过 TDD 修复：**
  1. **whitenoise 闭环** — P266 警告指数棘轮（199，对比 196 pin）完全是由于每个测试客户端产生了一条 `No directory at: staticfiles/` 的警告；一个会话级 fixture 现在会在第一次客户端加载前确保 `STATIC_ROOT` 安全（新增 2 个测试，在全新检出的代码上显示为 RED）。基准已**向下重新锁定 196 → 0**
  2. **pytest.ini 死键** — P187 的 `-p no:cacheprovider` 位于 `addopts` 之外（从未生效，每次运行都会发出警告）；已修复并实时验证
  3. **棘轮的零计数 bug** — 其空摘要分支在合法的 0 上误报；已通过实际的判别器修复
- **最终确定性门控**：pytest **5036/5036** 零跳过 · vitest **1390** · e2e **86/86**（junit 已发出） · tsc/eslint/ruff ×3 0 · mypy 0/0 + 3428/3428 · 警告棘轮 **0/0** · census 48/158 保持 · 徽章 **6512**
- 所有 94 个文件的语料库重新锁定（manifest、README、AGENTS/CLAUDE/PAD、CHANGELOG 3.116.0、docker lines、poster、skills、worklog、[session_594.md](/home/z/my-project/ledgersg/docs/session_594.md)、[P294 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-23_P294.md)）— 所有文档真实性门控均通过

**已推送**：`955f4023` → `git@github.com:nordeim/ledgersg.git` main 分支，远程已验证 `@ 955f402 == local HEAD`，密钥已销毁。

**建议的下一步**：z-mirror 重建由您自行决定 — 镜像现在应该可以顺利运行套件（每次运行唯一的 UEN + 布局独立的 CSS 解析器 + 干净的基准测试树）；已登记的 P295 候选项已列在计划的 register 中。
