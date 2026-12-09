我将开始 P157 循环。首先，重新定位工作区并拉取远程仓库中更新的状态。
P157 已经提交并推送了（HEAD `5019bd0d`，包含 `feat(p157)` 于 `28952cbe`）。当前的任务是 P158 周期。让我仔细阅读一下提示词中引用的四个关键文档。
Session 324/325 已确认：P157 已完成。P158 的后续任务包括 L-04、L-07/L-08、I-02、L-10/I-01 以及 turnover-projection 的设计决策。现在让我阅读 P157 计划的后续任务以及工作日志的最新条目。
接下来是工作日志（最新的在最前面）以及审计报告条目：
现在，让我重新验证两份命名审计报告中的 forward-register 项目。正在搜索剩余的候选项目（L-04, L-07/L-08, I-02, L-10/I-01）：
现在让我检查一下审计报告 2 中待解决的问题，以及这些候选项目最新的处理记录：
我现在已经理解了进度寄存器。根据该模板，我必须首先设置环境，重新验证基线，然后精确界定 P158 候选项的范围。让我从环境（PG data dir 在重置后依然存在）和核心文档开始。
仓库根目录下有 109 个文件（审计 1 中的 I-02 库规范问题确认为实）。现在让我加载 sandbox 设置技能并启动环境。
让我检查一下 sandbox 技能所述的环境存活状态：
PG 数据在重置后得以保留；Redis、venv、node_modules 和 chromium-1208 需要重建。让我并行启动所有安装（按照 §5 中 P98 的 multi-leg 模式）：
The extracted share/ tree is incomplete. The deb cache should have survived — re-running the repo's setup script (idempotent re-extraction):
PG 已就绪。现在正在并行启动三个长时间的安装任务（Redis 构建、后端 venv、Web node_modules —— 采用带有 done 标记的后台运行模式），随后加载 schema：
普查验证结果为 39/129。正在应用 app-role grants 并验证 schema rung 版本：
在安装运行的同时，让我进行指定的文档审查。检查核心文档的大小：
AGENTS.md 即 PAD（版本 3.77.0）。让我先在源头定位 I-01 metric-drift 项目和 L-10 ATOMIC_REQUESTS 相关内容：
L-09 已在源头修复（`used_at` 上的条件 `UPDATE`）。正在检查安装进度：
后台任务被终止（skill 中已记录该 trap）。正在改用仓库中基于 daemonize 脚本的方案：
所有三个 legs 都在运行中。在它们安装的同时，让我重新验证一下源头上 L-04（锚点一致性）的候选方案：
我现在可以清楚地看到 L-04 的锚点不一致问题（向后 `floor` 对比向前 `ceil`）。让我检查一下 `recompute/review-stamp` 和 `amend_return` 的相关逻辑：
我来检查一下固定当前锚定形态的 P111 测试，以及 API 的契约：
P111 合约的文档中说明为“在开始日期或之后的第一个锚点”。让我检查一下其他 consumer 和其他带有月中开始日期的测试固定数据：
L-04 已完全确定范围。接下来是 L-07/L-08 —— 源代码中的 RC seed codes 和 debit-note sign：
现在让我读取 SQL box-compute，以理解 Box 7/residual routing：
SQL compute 已映射。接下来是用于 Box 7 残差孪生和 L-08 借记单符号的核心：
Python 双胞胎同样是完全由数据驱动的。现在让我检查平台中 `debit-note` 域的含义（GL 过账 + 文档类型）：
该平台将两个借记通知方向（DN/PDN）进行了建模。现在执行 L-08 明确要求的 IRAS-form 领域确认（网络调研）：
IRAS 的搜索结果 #11 是关键——“仅在针对未征收 GST 的交易索款时，才应开具借项通知单。”让我来获取 IRAS 的权威文本：
IRAS 页面是 JS 渲染的。让我获取官方 F5 完成指南（achibiz 镜像的 PDF）以及 Tally/NetSuite 上新加坡税码的说明：
IRAS 页面需要 JS 渲染。让我使用 agent-browser 技能来权威地渲染它们：
**L-08 领域确认（决定性）**：IRAS（更新于 2026-11-02）：借记通知单（debit note）是“向应得信用额度的供应商（suppliers from whom credit is due）”开具的，且“必须显示与信用通知单（credit notes）要求相同的详细信息”——即，买方的 PDN 记录的是来自供应商的到期信用，并抵减采购（purchase-REDUCING）。让我检查一下 GL 发布端（posting seam）以确定影响范围（blast radius）：
GL 记账凭证记录了来自 P11/C-1 的加法设计（“借记通知单保留发票方向”）。让我来评估一下测试夹具中的影响范围：
PDN 没有直接的 F5 箱体固定 —— 影响范围是可控的。正在检查报告/仪表板对 PDN 的处理方式：
让我检查剩余的接口 —— `aged_service`、`calculate_document_gst` 以及用于 PDN 的 demo substrate：
我来精确地验证一下 P11 贴现测试（posting test）和集成测试（conftest）中的 PDN 固定装置（fixtures）：
PDN 测试覆盖率已确认影响范围。接下来是 parity-twin 测试位置和 version-pin 家族：
现在让我检查一下环境安装进度：
所有前置条件已完成。正在验证 chromium 版本匹配情况（即 chromium-1208 trap）：
Environment complete (chromium-1208, playwright 1.58.2, django 6.0.10, Redis live). Writing .env files and starting the stack:
后端已启动 (401 = 新数据库，符合预期)。正在引导标准基板：
完整技术栈已上线。正在通过 daemonizer 在后台启动基线 `pytest`，同时完成指定的文档审查：
ledgersg_SKILL.md 已吸收（SQL-First、money NUMERIC(19,4)、reversals doctrine、locked stack）。现在进行 CLAUDE.md 顶部的处理以及根 artifact 清单（针对 I-02）：
CLAUDE.md 已吸收。仓库根目录下存有 98 个 .md 文件以及 .docx/.pdf —— I-02 已确认。在规划存档移动之前，让我检查一下哪些测试会对文档路径进行控制（claims registry, corpus gates）：
Doc-gating 测试仅固定实时文档——归档移动是安全的。正在检查基线 pytest 的进度：
pytest 正在运行（输出通过管道传输至 tail — 结束时会有 done-marker）。同时，还有更多的侦察工作：corpus manifest、状态栏脚本以及 DEPLOYMENT §13 ladder：
已确认 3968/2812/1070/86 的清单锁定。现在是 §13 阶梯形式与 §16 冲刺（sprint）表格：
现在是 env-sweep 门机制和 .env.example 的当前状态：
基线异常：20 个 RLS 相关失败 (2792 通过 — 总计 2812 个，数量正确)。让我来诊断一下：
P122 加固移除了内联占位符 —— 角色密码来自 `psql` 的 `--set` bootstrap。让我来查找该文档中记载的机制：
根本原因：我加载架构时未包含 `--set=app_password`（P122 bootstrap 链），因此 `ledgersg_app` 保持为 NOLOGIN。正在两个数据库上设置记录在案的开发环境一致性密码（sandbox 技能 §0.2）：
在重新运行基线的同时，检查营业额监控（设计决策）和 API 指南状态：
API 指南版本为 3.90.0；turnover monitor 已映射。接下来是 vitest/playwright 配置和 poster 状态（常规重验）：
两个测试配置文件均为最新，且配有固定模式。接下来是标准的截图捕获脚本和 pytest 进度：
**基线 pytest：2812 个用例通过** — 正好是 P157 corpus。接下来是 ruff + mypy，然后是 web 网关：
mypy 输出的结构需要归一化精确的棘轮机制。我来检查一下 config 并计算归一化后的 class 计数：
在 701 处没有归一化候选匹配。让我找一下 repo 中实际的 ratchet 脚本：
让我从 P156/P155 计划文档中查找确切的 ratchet 验证命令：
已确认重置 cwd 的奇怪行为（每次调用都会重置为 `/home/z/my-project` —— 那些神秘的 0 是不存在的 venv）。正在捕获真实的整个目录运行：
让我再尝试一个假设，然后确定进度：
The documented method (§8a-quater: strip `:line:`, sort -u) gives **486 normalized classes** at base on `mypy apps` — I'll adopt that as the P158 ratchet base and note the basis honestly. Now the web gates:
**基线矩阵上的所有门禁均已通过**（pytest 2812，vitest 1070/1070，tsc/eslint/ruff 0，mypy 基准已记录）。最后进行影响范围检查——SALES_DEBIT_NOTE 的仪表盘测试锁定：
已确认无仪表盘 Pin。最终排查项 —— 组织创建的核心代码 seed（针对 RS-AT 系统 Row 问题）：
侦察已完成。C3 需要一个最终判定 —— 关于 `is_credit_note` 的 RC/税务分支翻转：
All RC/tax legs flip uniformly on `is_credit_note` — the GL change is one line. Final checks: the parity batch and GL↔F5 invariant suites for PDN coverage:
影响范围已完全包含。所有侦察工作已完成——现在开始编写 P158 修复计划：
计划已保存。现在正在登记任务清单，并根据既定循环开始 TDD 执行：
**Leg A RED 阶段。** 正在研究 P111 套件的 fixture 约定以进行复刻：
让我研究一下 file_return 测试是如何构建它们的 fixture 的（P145/P151 测试套件）：
我已经掌握了完整模式。正在编写 Leg A RED 测试套件：
**分支 A 红色（测试未通过）：4 个真实失败** ——锚点测试未通过，因为预期是前进而实际为倒退；`stamps` 不出所料地被保留了下来。现在是绿色（测试通过）—— 修复 `return_service.py`：
Edits 1-2 已应用。正在修复剩余的命名注释：
测试 bug：两次调用都使用了同一个 org，所以第二次调用时会跳过已存在的周期。正在通过第二个 org 进行修复：
**Leg A GREEN：53 项通过** — 所有相邻项均保持不变。正在标记进度，并转向 Leg B RED：
正在研究 P120 RC 测试 fixture 模型，用于 Leg B 套件：
让我研究一下用于 parity test 的 twin-alignment invocation pattern：
正在编写 Leg B RED 套件：
**阶段 B RED：8 个诚实失败 + 2 个常绿 pin。** 现在进入 GREEN —— 添加 seed row、ladder rung 以及 version bump。首先检查 header/changelog 的结构：
现在执行 GREEN —— schema seed、ladder rung、header bump 以及 changelog：
正在对两个线上数据库应用阶梯步骤（即针对现有主机的幂等 INSERT）：
描述超过了列限制。正在检查 DDL 限制：
`description` is VARCHAR(150). Shortening in both the seed and ladder block:
GL 测试需要一个未结财务期间。正在添加 fixture：
post_invoice 需要 user_id。正在添加 test_user fixture：
AP 分段代码不正确。正在检查 AP 账户解决方案：
**分支 B 绿色：10 个通过。** 现在正在查找 version-pin 系列损坏（原地更新）：
所有 26 个 = 已记录的原位重新固定。正在逐一检查每个固定形状：
让我一次性查看所有 pin 文件的断言行：
p91 门现在需要 DEPLOYMENT §13 阶梯步骤。正在编写统一的 pin-update 脚本：
All pins replaced. Now the P123 catalogue spec and the DEPLOYMENT §13 ladder:
**完整 pytest 测试通过：2832个通过** (2812 + 10 Leg A + 10 Leg B)。Leg B 已完成。现在进行 Leg C —— 首先检查 PDN 创建的验证形状：
PDN 不需要 `related_document`。让我检查一下 aged netting 的内部实现，以确定测试断言的形状：
正在检查仪表板的 `_netted_outstanding` 结构：
现在正在寻找用于 fixture conventions 的 aged-report 测试：
我正在写入 Leg C RED 测试套件：
预期为绿色的 pin 状态测试也失败了 —— 这是 fixture 问题。正在检查：
**分支 C 红色：8 个真实失败 + 3 个固定引脚。** 现在进入绿色阶段。正在读取双生的 Box 5 聚合（我尚未查看的唯一块）：
所有三个采购 CASE 分支具有相同的形状。正在应用 GREEN 修改 —— 首先是 Python 计算：
现在是 SQL 对应部分 —— 三个采购侧的 CASE 分支加上 Box-14 RC 块：
双生的四个块已翻转。现在是 GL 过账和子账面：
接下来是子账面 —— 仪表板和时效服务：
接下来是仪表盘的应付账款调用：
双函数已在文件中完成更新——现在的实时数据库（live DBs）需要重新应用（§13 阶梯方式）。正在提取并应用：
RS（不可抵扣）行没有 1600 分支 —— 非抵扣部分已资本化到费用中。正在修正测试预期：
账龄折算功能正常 (1635.0000) —— 仅类型不匹配 (来自 annotate 的 str)。正在放宽断言：
**分支 C GREEN：11 个已通过。** 现在进行全面的回归检查：
**完整 pytest 测试通过：2843 个通过** (2812 + 31 个新)。当前质量门禁 — ruff 和 mypy 规范差异：
mypy：514 对比基准 486 —— +28 个新增类别，棘轮违例。正在根据基准进行校验：
Stash 测量结果与之前的 base 存在冲突（511 对比 486）—— mypy 缓存污染。正在使用清除后的缓存测量两个状态：
已清除缓存的基础 = 486，与原始测量值完全一致。现在当前状态已更新：
+3 个真实新增类（"514" 是缓存污染）。正在源头进行修复：
**mypy 棘轮：486，无新增类。** 正在重启新代码上的后端并运行完整测试：
vitest 1070/1070, tsc 0, eslint 0. 现在执行 e2e:full (优先执行 OOM 截断)：
**e2e:full 86/86 — 首次运行无报错**（移动端导航判定 #117 随之执行 — 无 Tailwind v4 bug）。现在执行 rls_smoke + translate：
rls_smoke 13/13. 接下来进行翻译检测：
探针需要 >= 3 个飞行中样本，实际获取到 2 个——这是冷编译时序产生的一个伪影。正在重新运行预热后的用例：
**通过** (冷启动抖动)。完整的门控矩阵为绿色。现在对新的 schema 文件进行诚实的全新加载测试：
全新加载无误，census 为 39/129，RS-AT 正确。3 行 RS 是 P131 历史频段。正在检查 RS-AT 是否也应包含这些频段：
RS-AT 应包含 P131 历史区间（追溯归因 RC 解析）。正在添加到两个历史区间块：
8%/7% 的行已就位。现在处理受保护的 §13-ladder 块（约 5839 行）—— 正在检查现有的主机如何获取 bands：
现在将 band 行应用到两个 live DBs（受保护的 INSERT，§13 方式），并重新验证 fresh-load：
全新加载已验证，包含所有三个 RS-AT eras。正在检查相关的 band/catalogue 系列：
一切正常。现在进行语料库更新 —— 正在读取生成器约定：
我正在编写 P158 语料库更新脚本（即 P157 算法）：
Corpus bump 已完成，P84 gate 4/4。现在进行 Docker batch —— 检查这四个文件：
Census pins 未变 (39/129)，且容器加载挂载了相同的 schema 文件。正在显式运行 Docker gates 以获取指定的证明证据：
Docker gates 已通过。现在处理截图——正在研究最新的 canonical capture script：
我正在检查 tax-code list surface（RS-AT 在 UI 中出现的位置）：
RS-AT 将出现在 org 的下拉菜单中（系统行可见）。正在读取 P157 捕获脚本的 canonical-8 流程：
研究 API 载荷形状以获取捕获 fixtures（来自 substrate bootstrap）：
Corpus bump 已完成，P84 gate 4/4。现在进行 Docker batch —— 检查这四个文件：
Census pins 未变 (39/129)，且容器加载挂载了相同的 schema 文件。正在显式运行 Docker gates 以获取指定的证明证据：
Docker gates 已通过。现在处理截图——正在研究最新的 canonical capture script：
我正在检查 tax-code list surface（RS-AT 在 UI 中出现的位置）：
RS-AT 将出现在 org 的下拉菜单中（系统行可见）。正在读取 P157 捕获脚本的 canonical-8 流程：
研究 API 载荷形状以获取捕获 fixtures（来自 substrate bootstrap）：

我将继续 P158 周期的收尾工作。会话在截图准备阶段中断，先重新锚定工作区状态。
仓库目录被重置删除了（PG 数据仍持久化在 `/home/z/my-project/pg`）。P158 的代码工作未提交即丢失，需要重新 clone 并重做。先确认远端状态和本地残留。
`scripts/` 目录保留了 P158 的关键改动脚本（pdn_twin_flip.py、repin_p158.py、fix_rsat_desc.py、mypy_ratchet.py）——这些编码了丢失的代码改动。先读取它们以加速重建，同时 clone 仓库。
远端 HEAD 仍是 `5019bd0d`（P157）——P158 的代码工作确实未提交即丢失。但四个持久化脚本编码了核心改动。读取剩余脚本以加速重建。
三个重建脚本在手（version-pin 重钉、RS-AT 描述修复、SQL twin 翻转、mypy 棘轮）。现在检查 tool-results 中是否有 P158 会话的更多重建线索，并读取 sandbox skill 以启动环境。
tool-results 保存了 P158 会话的完整 bash 输出（114.6KB）——这是重建的黄金材料。先读 sandbox skill 启动环境，然后挖掘 tool-results。
环境勘测：PG 二进制+数据幸存，Redis/venv/node_modules/chromium-1208 全部需要重建（3GB RAM / 2 核）。PG 数据处于 P158 会话的突变状态，直接重新 initdb 以获得干净基座。写环境重建脚本（P98 marker-driven 模式）并启动。
环境重建已启动（4 legs 并行）。趁安装期间，挖掘 tool-results 中的 P158 会话输出以重建丢失的改动。
只有超长输出被持久化（11 个文件）。逐个检查最大最有价值的文件——特别是 pytest 全量运行和测试套件内容。
tool-results 只含早前侦察的 manifest/README 输出，测试套件与代码编辑内容已彻底丢失——需要凭会话日志描述 + 仓库约定重写。先检查 L-04 锚点问题的源码现场。
找到了 L-04 的病灶：第 238 行 `period_start_m = (m // 3) * 3` 是向后 floor，而 P111 合约（及 offset 分支）是向前 ceil——“起始月当天或之后的第一个锚点”。先检查 P111 套件是否固定了旧的 floor 行为。
P111 套件确认：所有现存测试用例都在精确锚点上（floor 和 ceil 产生的结果一致），修改 calendar 分支安全。现在读两份审计报告中 L-04/L-07/L-08 的准确措辞——P158 范围的 source of truth。
L-04 有三个子项：锚点不一致、REVIEWED 重算留下过期的 reviewed_at/by 戳、amend_return 命名过期。检查后两者的现状。
第 501-503 行确认了 L-04 的第二个子项：REVIEWED 回退到 COMPUTED 时未清除 `reviewed_at/by`。现在查看 `amend_return` 的命名问题。
Leg A 范围完全确认（3 个子项）。现在勘察 Leg B：schema 中 RC 税码 seed 行（RS）的现状与 §13 ladder 结构。
RS 码现状确认。现在看 §13 ladder 最新 rung（v1.2.42）的结构作为 v1.2.43 rung 的模板，以及 header/changelog。
现在勘察 P131 历史费率区间块（seed + ladder 两处），RS-AT 需要 8%/7% 追溯区间。
两个区间块结构在手。现在找 P123 catalogue spec（需要加 RS-AT 行）和 Python 计算服务中 Box 5/7/14 的 PDN 逻辑（Leg C）。
P123 规范结构在手。现在勘察 Leg C：`calculation_service.py` 的 Python box compute（PDN 符号）+ GL 过账 + 子账本。
Python twin 的符号 CASE 在第 262 行。现在看 GL 过账路径（document_service）中 PDN 的方向处理。
GL 过账确认——所有分支都由 `is_credit_note` 驱动，一行改动。现在看子账本：aged_service 和 dashboard 的净额逻辑。
aged_service 结构清晰：PDN 从 PAYABLE_TYPES 移到 netting 集合。现在看 dashboard_service 的对应逻辑。
Leg C 的四个改动点全部定位（Python sign CASE、SQL twin、GL is_credit_note、aged+dashboard netting）。检查环境安装进度，然后开始写计划文档与代码。
四条并行安装全部完成（缓存幸存，速度极快）。验证服务状态，然后检查 schema §15 的 app_password 加载要求。
环境全绿（PG 17.12 + Redis PONG + chromium-1208）。现在按 skill §3 建角色与双库，加载原始 v1.2.42 schema 作为基线。
Census 39/129 正确。写 .env 并后台启动基线 pytest（2812 预期），同时开始写 P158 计划文档。
基线在 .env 写入前启动导致 SECRET_KEY 缺失。重启基线。
基线运行中（20 秒已到 23%）。趁此读 P157 计划文档以沿用其结构，写 P158 计划。
写 P158 计划文档前，快速抓取审计报告中 forward register 条目（L-10/I-01/I-02）的准确措辞。
现在写 P158 修复计划文档（沿用 P157 结构与命名约定）。
计划文档已存。注册 TODO 清单并检查基线进度。
现在研究 P111 套件的头部与 fixture 约定，然后写 Leg A RED 套件。
约定齐备。写 Leg A RED 测试套件。
修正 `test_no_period_starts_before_the_request_month` 中的占位 org2 糟糕写法。
Leg A 套件就绪。检查基线进度并运行 Leg A RED。
**基线 2812 通过（70 秒）**——原始基座确认无漂移。运行 Leg A RED。
**Leg A RED：6 诚实失败 + 4 常绿 pin**——预期形态（5 锚点 + 1 戳，4 pin 确认保留行为）。应用 GREEN 修改。
**Leg A GREEN：29 通过**。现在查所有消费 create_return_periods / reviewed 戳的相邻套件，确认无暗桩。
**Leg A 完成：127 相邻全绿**。开始 Leg B——研究 P120 RC 测试 fixture 模型与 P148 twin-alignment 调用模式。
conftest fixture 约定齐备。看 P148 twin-alignment 的调用模式，然后写 Leg B RED 套件。
P106 GL 测试模式齐备。写 Leg B RED 套件。
**Leg B RED：9 诚实失败 + 4 常绿 pin**。开始 Leg C——先查 aged 报表测试约定。
写 Leg C 前查 conftest 的 test_tax_codes fixture。
写 Leg C 前需确认 SQL twin 的 box1/box6（销售侧）块是否已带符号，以精确设计 parity 测试。
SQL twin 结构完全清晰——parity 测试可精确设计（PCN+RS 线在两真相间分歧）。写 Leg C RED 套件。
**Leg C RED：10 诚实失败 + 1 销售侧 pin**。三个 RED 阶段全部诚实。现在 Leg B GREEN——schema v1.2.43 头部与 changelog。
现在插入 §14e 的 RS-AT seed 行（RS 之后，display_order 96）。
RS-AT seed 行已入。现在加两个历史区间块的 RS-AT 行（8% 与 7%）。
现在加 §13 ladder 的 P131 VALUES 块中的 RS-AT 区间行，并插入 v1.2.43 rung。
Ladder rung 就位。现在加 changelog 行（v1.2.42 行之前）。
Schema 五处编辑完成。现在加 P123 规范行，然后跑 repin 脚本与 twin flip 脚本。
P123 规范行就位。运行 repin 脚本（26 个版本 pin v1.2.42→v1.2.43）。
第一次运行已替换成功（第二三次运行的 MISS 是脚本非幂等的预期表现）。但仍有 5 个文件含 1.2.42——检查具体内容。
残留的 1.2.42 都在注释中（描述版本跃迁历史）。确认无断言仍固定 1.2.42。
发现 P123 套件自己的 header pin（repin 脚本未覆盖）。修正它。
检查是否还有其他套件固定旧版本的 changelog 新行断言。
版本 pin 全部一致。运行 SQL twin flip 脚本（Leg C 的 schema 半边）。
四大块全部翻转。现在进行 Python 半边的四处 Leg C 修改。
现在进行 GL 过账切换（`journal_service.py`）。
现在 aged_service 翻转（净额集合改为列表）。
第一处成功，第二处字节不匹配。重读文件实际内容。
aged_service 完成。检查旧常量的其他消费者，并更新 dashboard_service。
Leg C 四处修改完成。现在写脚本：将 v1.2.43 rung + P131 区间行 + twin 函数体应用到 dev DB（既有主机路径），并幂等重放验证；test DB 全新重载。
Ladder 应用成功且幂等（重放 INSERT 0 0），三区间行验证正确。现在重载 test DB（全新 v1.2.43），验证 twin 函数体已刷新。
test DB 重载失败（census 41 异常）。检查加载日志找错误。
`&&` 链在函数签名检查失败处中断——schema 重载根本没执行（41 是基线运行后的状态）。先查 2 张多出的表，再正确重载。
多余 2 表是 Django auth 表（基线运行产物，无害）；twin 函数体确认已含 PDN。正确重载 test DB。
test DB 全新重载干净（39/129 保持、3 个 RS-AT 区间、twin 已翻转）。运行三个套件的 GREEN。
28 过 6 败。逐个看失败详情。
修好 uuid。查 aged 报告的 totals 键名。
totals 键是 `outstanding_total` 且为字符串格式。看返回结构并修测试。
MultiEdit 原子失败。重读文件精确字节后逐个修。
前三处已应用，只有 parity 标题断言未替换。单独修第 291 行。
修复 description-fits 测试的正则误报——改为拼接相邻字面量组并检查长度。
**三套件全绿：34 通过**。跑全量 corpus（预期 2846）。
**2846 过 / 1 败**——p91 门要求 DEPLOYMENT §13 阶梯含 v1.2.43 步骤（丢失会话同样撞过此门）。看该测试期望与 §13 格式。
§13 阶梯为正序（旧→新）。找到 v1.2.42 块尾部，追加 v1.2.43 步骤。
p91 门通过。重跑全量确认首跑全绿，然后进入质量门禁（ruff + mypy 棘轮）。
**全量 2847 通过**（2812 + 34 新 + 1 个 P123 参数化新例）。修 ruff 的 5 个错误。
第二个 edit 属于另一个文件（MultiEdit 单文件限制）。分文件处理。
ruff 全绿。现在进行 mypy 棘轮检查（基线 486 归一化类，清缓存测量）。
+1 新类（487 vs 486）。找出新增错误类。
用 git stash 测基线差集（tracked-only stash 不影响 `mypy apps`——未跟踪的只有测试文件）。
新类是我写的裸 `list` 注解。修复为 `list[str]`。
**mypy 棘轮 486 保持，零新增类**。后端质量门全绿。现在跑 web 门禁（vitest/tsc/eslint）。
tsc 报 TypeScript 未安装——检查 npm install 是否完整。
npm install 完整（605 包，0 漏洞），tsc 也在 .bin。直接用 .bin/tsc 重试。
tsc 0。检查 vitest 进度并跑 eslint。
vitest 仍在跑。趁机启动 e2e 所需的服务器栈（后端 + substrate + web dev server）。看 skill §7 的启动流程。
§7-§8 流程在手。启动后端栈（migrate → daemonize → substrate bootstrap → web）。
vitest 完成（rc=0），后端 401（新库预期）。确认 vitest 计数，bootstrap substrate，启动 web。
技术栈全绿（登录 200 / web 307）。后台启动 e2e:full（预期 86）。
rls_smoke 期望 8001 端口的独立实例。查其用法。
**rls_smoke 13/13 绿**。跑 mobile-nav audit + translate probe + env sweep。
脚本崩溃 + cwd 重置。看具体错误。
**mobile-nav 17/17 通过——裁定 #117：无 TailwindCSS v4 bug**（移动端导航正常）。跑 translate 与 env sweep。
翻译探针失败——正是丢失会话遇到的冷编译时序假象（需 ≥3 飞行中样本）。预热后重跑。
**translate PASS**。趁 e2e 运行，做语料库更新（P84 门禁：manifest 2847/1070/86 + badge 4003）。
P84 六面 + manifest 全部定位。写语料库更新脚本（P157 算法：先 badge URL，逗号形态复原）。
P84 门 4/4。搜索三份合同文档中的过时计数残留。
e2e 仍在跑（23/86）。趁机审查 Docker 四文件对 v1.2.43 的适配。
Docker 栈成熟（P94/P95/P119/P122 层级）。查四文件中的版本引用与 Docker 门覆盖。
Docker 文件版本无关（运行时读取 schema 文件版本）。检查 sandbox 是否有 docker 守护进程可做真实容器验证。
无 docker 守护进程（与历届一致——p110/p141 为文件契约门，已全绿）。Docker 批次结论：四文件版本无关、契约门通过、无需改动。现在找截图捕获脚本。
P157 的 canonical 8 是 1682-1689。P158 将是 1692-1699 + 本冲刺自有的 1700。研读 P157 捕获脚本的 fixture 约定。
读取 P157 脚本的 throwaway org 创建与 API fixture 部分（1690/1691 的 mint 流程）。
查 API 指南中单据创建的载荷形状（P158 fixture 需要 PI + PDN）。
载荷形状齐备（documents API + approve + contacts + tax-codes + accounts）。查 reports 页 Aged AP 的 UI 切换控件。
检查 e2e 进度，同时查 GST returns 创建与计算的 API 形状。
看 substrate 引导脚本如何查账户与税码（复制其可用模式到捕获脚本）。
形状齐全。先写捕获脚本，等 e2e 完成后再执行（§0.9 探针不并发纪律）。
e2e 到 62/86。趁机开始文档批次——查 API 指南当前版本与结构。
API 指南 3.90.0。找 P157 addendum 的位置与结构作为 3.91.0 的模板。
写 API 指南的 P158 addendum（3.91.0）并更新版本行。
验证 addendum 中“系统行随每个 org 列表”的说法与 tax-codes 端点行为一致。
系统行默认包含——addendum 准确。查 e2e 状态并找 CHANGELOG 与海报。
CHANGELOG 与海报模式清晰。写 3.91.0 CHANGELOG 条目 + 更新两张海报。
qw4 的 sprint 计数 129 是历史遗留（不逐冲刺递增），只更新 tests 统计与标签。查 ds1 的可见正文计数。
ds1 可见统计行“2552 backend tests”疑似过时。比对 P157 对该海报的改动范围。
P157 惯例：ds1 顶部加注释块、qw4 更新统计。本次额外把 ds1 可见的过时“2552”改为 2847（更严格对齐）。执行海报更新。
海报完成。写 CHANGELOG 3.91.0 条目。
CHANGELOG 完成。查 e2e 状态。
**e2e:full 86/86 首跑全绿**——门禁矩阵全绿。执行截图捕获脚本。
canonical 8 全部捕获成功。fixture 在账户查找处失败——调试 org 种子图表的实际形状。
用 demo 账户检查 accounts API 的返回形状。
逐步排查原始响应。
后端正常。查 org-creation 种子图表的实际账户码表。
种子名称是 “Rental Expense”。查 accounts 序列化器的字段名（可能不是 `code`）。
序列化器有 `code` 字段。直接查库看 throwaway org 的实际账户与 API 响应形状。
DB 中账户齐全（102 个含 6100 Rental Expense）。查该 org 所有者邮箱并用 curl 复现 accounts 调用。
**404——路径错误**：正确路径是 `/accounts/`（无 `coa/` 前缀，substrate 脚本可证）。修捕获脚本。
路径修复验证（65 个活跃账户含 6100）。重跑捕获脚本。
fixture 铸造成功但 generate 端点 404。查 gst urls 的实际 generate 路由。
没有独立 generate 路由——生成的动作在 detail 视图的 POST 上。确认。
generate 动作是 detail 端点的 POST。修捕获脚本路径并重跑。
generate 200 但字段 undefined——查 wrap_response 信封结构。
boxes 嵌套在 `boxes` 键下。修捕获脚本断言路径并重跑。
1700 已捕获（dogfood 全过）。1701 的 DOM 真相失败——查 F5 面板实际的 box 渲染。
面板渲染的是 P146 全元申报额（分丢弃）。读 `get_filing_amounts` 确认实际 DOM 字符串。
DOM 将显示 box5=“800”（全元）与 box7=“72.00”（税额精确）。更新 1701 的 DOM 真相并重跑；之后统一停用四个残留的 fixture org。
10 张截图全部捕获。但 cleanup 的 PATCH 404——找正确的 org 更新路由并停用全部 5 个残留 fixture org。
捕获已完成，脚本清理已修。现在停用 5 个残留 fixture org（各自 owner 的 DELETE 调用）。
5 个残留 org 全部停用（204）。验证 10 张截图文件并做非空白检查。
10 张截图全部验证。现在更新 sandbox skill 的 §8 计数行（特别是 mypy 基准变更 486）与 §8a 教训。
写 §8 三处更新 + 新 §8a-septies 教训块的脚本。
skill 更新完成。加 DEPLOYMENT §16 的 P158 行。
DEPLOYMENT §16 完成。验证 README/AGENTS/CLAUDE 中的 Docker 替代部署文档准确性。
输出被超长行污染。用行级定位找 README 的 Docker 章节标题。
README Docker 章节全面且准确（census 39/129 保持——DATA-ONLY rung 无漂移）。检查 DEPLOYMENT.md 是否已有从 git clone 开始的全新主机分步指南。
DEPLOYMENT 已是从 git clone 开始的完整分步指南（§1-§16），且本轮已全部更新到位。现在写 session_326.md——先看 session_325 的结构惯例。
写 session_326.md（P158 会话记录）。
写 worklog.md 条目（newest-first 置顶）。
worklog 完成。最终验证：全量 pytest（所有文档编辑后重击门禁）+ git status 复核。
恢复误删的 .eslintcache（构建产物噪音），然后复核 diff 统计并提交。
一切就绪。撰写符合仓库惯例的 P158 提交信息并提交。
提交 `e4a459d0` 已落。读 how-to skill 获取 wrapper 的准确调用方式。
工具链齐备（paramiko shim 在 push_bin）。写入 SSH key（0600，仓库外），然后 dry-run。
shim 缺 paramiko 模块。安装到用户目录。
**Dry-run 成功**（远端 main 在 `5019bd0d`，协商推进到 `e4a459d0`）。执行真推。
**推送成功并已验证远端 ref == 本地 HEAD**（`5019bd0d..e4a459d0`）。按 skill 第 6 步销毁操作员 key 并做最终确认。
P158 周期已完整闭环并推送。会话从工作区被重置、未提交工作全部丢失的状态下重锚定：凭仓库外持久化的辅助脚本与逐条源码重验证，完整重做了三个 Leg——L-04 锚点统一向前 + 复核戳清理、L-07 的 RS-AT 可归属进项税码（schema v1.2.43 DATA-ONLY rung）、L-08 买方借项通知单全平台净额化（双税额真相 + GL + 双子账本），全部 TDD RED-first。门禁矩阵全绿：pytest 2847 · vitest 1070 · e2e 86/86 · mypy 棘轮 486（换用清缓存归一化基准）· mobile-nav 17/17（裁定 #117：无 TailwindCSS v4 bug）· corpus badge 4003。截图 1692-1701、计划文档、session_326、worklog、API 指南 3.91.0、双海报、DEPLOYMENT §13/§16、sandbox skill 全部更新；已以 `e4a459d0` 提交到 main 并经 SSH wrapper 推送，远端 ref 已验证等于本地 HEAD。

下一步建议：P159 可从 forward register 起步（L-10 ATOMIC_REQUESTS 规则文档化 + lint、I-01 PAD 指标漂移、I-02 根目录归档迁移、audit 2 的 L-04 passkey RP 生产门）。
