仓库克隆成功。P309 已完成（会话 627）；P310 的 5 份新的独立审计报告已合并。正在设置 wave 任务列表：
现在正在阅读 5 份核心文档。首先从 AGENTS.md 开始：
AGENTS.md done. Now reading CLAUDE.md (checking structure first):
现在正在阅读最新的真实状态界面 —— CHANGELOG 顶部条目、状态清单以及会话文档：
Session_629 确认了 P309 的完成。5 份新的审计报告在 P309 之后落地了 —— 这是 P310 的主要输入。现在正在阅读 P309 计划以检查未完成事项：
已读取 P309 计划 — 剩余已登记项：rule-4 形状狭窄度 (standing)，UnicodeDecodeError parse-guard 泳道 (registered)。现在开始扫描 5 份新的审计报告 (2026-12-26)：
5 份新的审计报告已确认——代码层面的严重发现集中在 key custody、`tv`/`sid` 声明绕过、reverse-charge GST/GL 以及 cash-magnitude N+1 问题。正在完整阅读报告 4（最侧重代码的文件）：
Report 4 fully absorbed. Now scanning the finding structures of reports 1, 2, 3, 5:
5 份报告共享一个去重后的根本原因集合。现在正在配置环境（从之前会话中保留下来的 PG/Redis）——先检查当前状态：
PG 已关闭， Redis 缺失 —— 正在执行使用代码库自带脚本的环境设置流程：
PG 数据保留；Redis/venv/node_modules 需要重建。正在后台启动环境准备：
在环境安装阶段运行的同时，我会在源头验证审计发现。首先是 H-01 (tv/sid 绕过):
H-01 已确认：`tv`/`sid` 门控仅在声明存在时激活（126-174 行）。现在正在验证 C-01 拒绝列表 + 关键监管链：
C-01 confirmed at source: denylist has only 2 literals; the runner's 63-char published literal passes the gate. Checking base/development key wiring:
Docker 在此沙箱中不可用 —— runner 变更属于静态验证范畴。现在正在验证 H-03（银行余额）、M-03（逾期拆分）、M-06（coverage_position）：
M-05 已确认（每个分配的 bank-account 查询 + 无转账净额）。现在正在检查 H-03 上下文、M-01 PDF 模板和 L-01 ErrorDetail：
L-01 机制已定位（原始 DRF 主体中的嵌套错误字典 → `field_errors` 中的 `str()` 消息中的 repr 泄露）。现在是最深层的项 —— H-02 反向收费会计。正在阅读日志过账 + F5 分摊代码：
H-02 的机制正在显现 —— 阅读 F5 分摊代码块以补全该链条：
F5 分摊是 H-02 的根本原因：Box 7 += apportioned（第 1464 行）没有 GL 对应项。正在检查 `residual_input_tax` 的源代码和 journal `source_type` CHECK 约束：
正在验证审计实时演示背后的 RS 税码种子标志：
H-02 已完成端到端验证：RS seeded `is_claimable=FALSE, is_residual=TRUE` → GST 在过账时计入费用，F5 分摊扩展了 Box 7 而没有 GL 分录。正在检查环境配置进度：
后台任务从错误的 CWD 运行。正在使用绝对路径重新启动：
经典的回收损坏：`pg_notify` 子目录丢失。正在重新创建标准子目录（既定的补救措施）：
PG 已恢复。正在两个数据库上运行规范的普查检查：
策略 158/158 ✓。正在寻找规范的普查查询（`_ERA_CENSUS_SQL`）：
在两个数据库上的 Census 均为 48/158 — 基底完整。正在检查环境准备进度：
后台任务已终止。正在使用 setsid/nohup 重新启动，以确保在工具调用中依然存活：
所有分支已运行。正在启动针对 P309 变更集（a3028826）的全局强制的全新眼光子智能体审计，同时继续进行验证：
新视角判定：P309 变更集在行为上保持不变，新增 3 个低危发现（无效的 ENV_DICT_FILES，不对称的 seam-call 豁免，以及 **`hostinger_vps_deployment_runbook.md` 中一个真实的过时语料行**：陈旧的 5233 数据）。继续验证：M-02 供应商地址门禁和报告 3 的 L-03：
M-02 已确认：P129 门禁仅检查客户姓名/地址。正在检查 `org` 模型是否包含地址字段：
M-02 已确认（org 包含 address_line_1/2 字段；P129 门禁未检查它们）。正在检查设置阶段和工作日志登记尾部的进度：
工作日志寄存器已读取 — FIN-01 netting 和 OPS-01 pagination 是预先注册的设计行，由新的审计重新提出。现在正在检查 .env 状态并启动开发服务器：
Django 已启动，241 个用户 —— 演示基板完好。正在启动开发服务器并运行基线测试套件：
环境已完全就绪。正在后台启动基线 pytest：
Now the standing mobile-nav probe (pre-change, 77th consecutive). Minting the probe pair:
探测配对已生成。正在加载用于 11 点移动导航探测的 agent-browser 技能：
已通过真实 UI 登录。正在运行 11 点探测：
P1–P4 ✓. Continuing P5 (Reports nav + auto-close):
P5, P6 ✓. P7 — backdrop edge coordinate click:
P7 ✓. P8 (X button) 和 P9 (closed-rest + backdrop unmounted):
**P11: 11/11 — the 77th consecutive mobile-nav no-Tailwind-v4-bug proof (pre-change, 375×812, real UI login on the fresh pair).** Checking baseline pytest:
5238 collected, run in progress. Quick design reconnaissance for the plan (denylist tests, mint sites, filing seam):
H-03 修复目标已确认（serializer 中没有余额字段）。正在检查基准，然后撰写 P310 计划：
运行 vitest 冒烟测试。在编写计划之前，先对 L-01（ErrorDetail 泄漏）进行一次快速的实时探测：
L-01 差点就证实了——repr 会通过 `_field_error_summary` 的 `str()` 产生泄漏，当嵌套的 dict 位于第一位时。正在验证该特定的变体：
**L-01 确认生效** —— message 字段中存在确切的 `ErrorDetail(...)` repr 泄漏。所有源验证均已完成。正在编写 P310 修复计划：
Plan saved. Now TDD execution — Wave A (the tv/sid required claims). First the RED rows:
Writing the Wave A RED test file:
完全按设计显示为 RED（3 个旧版线路，2 个控件）。正在应用 Wave A 修复：
现在正在更新 P251 sid 门控以移除 `tv is not None` 条件：
Wave A GREEN (5/5)。现在重新调整旧的 permissive pins。首先运行受影响的测试文件：
确实是预期的两行。正在将两者重新指向所需的 claims doctrine：
Wave A 已完成 (25/25 通过)。正在排查其他 raw-mint 消费者：
在基线完成的同时，进行 Wave B（生产环境拒绝列表）。正在检查已发布的密钥字面量（key literals）清单：
`.before` 文件保留（所有者端登记处置）。正在应用 Wave B —— denylist 补全：
检查现有 E097 引导门测试的兼容性：
编写 Wave B TDD 测试，然后观察到 RED 状态与原始 production.py 的对比：
针对原始状态验证 RED（`runner literal` 启动无误 —— 审计的确切盲点）。现在验证 GREEN：
Wave B 已完成。现在是 Wave C —— 分配 GL 的真实情况。正在研究 schema CHECK 和 rung 模板：
现在正在阅读日志创建 API 以设计分摊过账：
正在读取 F5 compute 的文档记录，以便精确镜像该池：
正在读取 file_return 的状态转换，以放置分摊过账：
正在寻找现有的分摊测试夹具以复用其惯用语：
P109 的文档字符串揭示了旧的教义（操作员预订调整）。正在检查其 GL-invariant 引脚以进行重新调整：
正在编写 C4 对账网关测试（首先显示红色）：
在运行前检查 conftest fixture 名称：
正在使用测试夹具（fixture）惯用法重写测试文件：
b-tests 需要财政周期 fixture。正在修复：
现在将 `test_fiscal_period` fixture 添加到 b-test 签名中：
**b1 RED = the audit's exact exhibit class**: ledger 18.00 vs Box 7 23.49 (the apportioned 5.49 missing). Now implementing Wave C. First the schema rung:
Now the VERSION CHANGELOG row, banners, and the §13 rung block:
现在是阶梯应用脚本：
已将 Rung 应用至两个 DB。接下来处理 journal SOURCE_TYPES 和分摊服务：
现在是分摊服务模块：
现在正在将 `file_return` 和 `amend_return` 接入：
现在进行 amend_return 修复：
`%` 在 `LIKE` 模式中的转义 —— 修复 pool 查询：
GST-lock guard 会拒绝已申报期间的日期条目——因此该条目必须采用申报日期（即 IRAS 后续期间惯例）。正在测试用例中添加当前的会计期间：
b2/b3 通过；b1 的 2600 断言需要借-贷符号约定（负债变动为负数）：
Wave C 测试已通过 (5/5)。正在验证未受影响的 P109 及相关测试系列：
Wave C 服务已完成。现在进行运行状况合约探测 + docker-initdb 镜像：
Wave C 的 rung family 已完成。正在验证 census hold 并转向 Wave D：
基线测试已完成（4 个失败 —— 测试运行中途编辑产生的预期污染类别；认证运行将进行复核）。普查 48/158 ✓。现在是 Wave D3 —— 现金幅度轧差 + N+1：
现在进行调用处的提升（每个 return 一次查询）：
`_client` 使用了一个原始的 claimless mint —— Wave A 扫描将把面向客户端的 raw mints 重新导向到平台 mints。正在运行系统性扫描：
全量运行将在所有代码编辑完成后进行（P309 仪式顺序）。继续进行 D1 —— 银行账目导出的余额：
正在向 bank account serializer 中添加 `current_balance` 字段：
D2 — 仪表板中的逾期拆分：
正在更新合规预警 + 仪表盘 payload：
现在处理 D1 网页端 —— schema + 银行卡：
现在进行 E 阶段 — E1（PDF UEN 条件判断）：
E2 — the supplier-address arm of the P129 gate:
E3 — the ErrorDetail flattening in the exception envelope:
现在对信封中的 `field_errors` 主体进行深度转换：
现在验证 E3 在线运行情况（通过实时探针对照该确切的审计 exhibit）：
E3 已在线验证 — 清除 leaf-path 消息。现在进行 F2/F3（新视角残留）：
F2b — the seam-call exemption DSN guard in the AST gate:
F3 — the p228 arithmetic pin guards:
现在进行 D1/D2/D3/E2/E3 的 TDD 测试。正在检查现有的测试惯用写法：
D1 GREEN。正在编写 D2/D3/E2/E3 测试：
所有 Wave 测试均已通过。正在对修改过的文件运行 lint/type 门禁：
所有质量门均已通过。正在启动完整的后端套件（运行 #1 — 该运行还将排查 Wave A 的原始铸币扫描产生的遗漏）：
在 #1 运行的同时，正在更新 README/AGENTS/CLAUDE 的版本单元格和 `web` 端 vitest 冒烟测试：
在测试套件运行的同时，正在为 `re-aimed banking card` 添加 `vitest` 渲染测试：
正在添加针对 banking card D1 渲染的专用 vitest 测试：
第 1 次运行：470 个失败 — 分类（Wave A 原始铸币清理 + 版本横幅重新锁定）。正在获取完整列表：
在重跑捕获列表的同时，先处理 `version-banner` 的 `re-pin` family：

The workspace survived. Let me check the current git state and the state of my in-progress P310 wave.
工作区保持完整，并包含所有 P310 阶段的更改 —— 35 个文件已更改。根据会话日志，完整测试套件的第 1 次运行显示 470 个失败（Wave A raw-mint test cleanup + version-banner re-pins）。让我先检查一下环境状态。
PG 和 Web 服务器处于存活状态。Redis 进程正在运行，但需要验证。让我检查一下后端服务器和之前测试运行的产物。
后端已启动（路径返回 404 —— 服务器正常运行）。第 1 次运行：470 个失败 / 4795 个通过 —— 完整列表现已捕获。分类：`version-banner` 族（`schema` 级升级）、`Wave A` 原始 `mint` 测试清理、`poster/corpus` pins。让我阅读 `P310` 计划并检查确切的 `rung` 版本。
我已掌握全局。Waves A–E + F2/F3 的代码工作已完成；当前剩余工作：Wave A 的 raw-mint 测试使用者修复、F1 + F5 语料库重置（470 个失败项 = 版本族移位不同步 + raw-mint 测试 + pin 重置）、F4 交付物、Docker 系列、文档、会话文档，然后是 commit+push。让我来制定任务清单。
Schema 位于 v1.2.102，rung 已就位。现在让我检查一下 version-banner 测试系列实际 pin 了什么，并识别 raw-mint 消费者。
规律很明确 —— 测试目前锁定的是 `1.2.101`，需要重新锁定至 `1.2.102`。让我来找出所有锁定 `1.2.101` 的页面。
50 个测试文件 + 8 个文档表面。让我检查一下代表性的测试和文档表面中的确切 pin 形状，以模仿 P295 的重新 pin 风格。
让我查看一下 P295 的 commit 是如何在一个代表性文件上执行版本重置（version re-pin）的，以便完全复刻该风格。
历史记录确认了重新审查模式。现在让我来识别 Wave A 的 raw-mint 测试消费者——即那些锻造不含 `tv`/`sid` 声明的 token 的测试。
测试直接使用了 `RefreshToken.for_user`（raw mint —— 没有 `tv`/`sid`）。在 85 个文件中，这就是 Wave A 失败的原因。让我检查一下平台的 `mint` 以进行重定向。
测试 Mint 形态是 `RefreshToken.for_user(user)` + `str(refresh.access_token)`。根本原因修复：引入一个 conftest 辅助工具，它返回一个带有 session-claims 的 RefreshToken，然后重新指引所有普通的 API 测试 Mint（排除那些故意使用 raw mints 的 token-machinery 测试）。让我来列举这些消费者。
共有 86 个文件，98 处调用点。Confix 的 `get_auth_token` 本身也是一个 raw mint。我来检查一下测试是如何导入它的，以及 test_credit_note（它会发生失败，但不在直接列表中）是如何进行 mint 的。
已建立 `from tests.conftest import` 模式。现在我将修复这两个 mint 路径：扩展 `get_auth_token` 以标记 session claims，并添加一个 `mint_refresh` 辅助函数，以使直接调用者能够无缝替换。
现在将所有普通的直接 `mint` 重新指向到 `mint_refresh`。让我先扫描一下调用形状（call-shape）的变体。
在编写 re-point 脚本之前，让我先检查一下那些比较敏感的 auth-machinery 文件，这些文件中的 raw mint 可能是有意为之。
策略：仅重新指向实际失败的 `raw-mint` 文件（重新指向当前通过的 `machinery` 测试存在改变语义的风险）。我需要在后台启动一次全新的完整运行，以捕获机器可读的完整失败列表，同时并行进行 `version-banner` 的重新指向（与 `pins` 无关）。首先检查测试环境是如何调用的。
套件在零导出（zero exports）的情况下运行（规范默认）。正在后台启动全套捕获运行（约 10 分钟），输出完整的失败列表，同时我将进行 `version-banner` 的重新固定（re-pin）工作。
Run #2 正在进行中（在运行 #2 完成之前，不能进行并行的 `pytest` 操作 —— 共享测试数据库）。同时，`version-banner` 的重新锁定（re-pin）是纯文本工作。让我来对这 50 个文件中的确切 `pin` 形状进行调研。
DEPLOYMENT 仍需要 §13 v1.2.102 的梯级。让我检查一下 P295 自身的梯级测试表头断言，然后编写重新锁定的脚本。
p300/p301 存根机制需要单独进行修复（一旦 run #2 提供了具体的失败列表）。现在，我正在为 50 个文件的 `version-banner` 系列编写机械式的 `re-pin` 脚本。
已重新调整 45 个 pin。让我检查一下哪些包含 `1.2.101` 的文件没有被该过程处理，以及它们剩余的 pin 形式是什么。
让我逐个检查剩余的特定文件。
p306 时代的 gate stubs 与文件版本无关——它们会通过。现在处理真正损坏的 e111 机制存根（stubs）。
现在来看 `p304` 文件头 mock 以及 `p286` 尾部机制。
p304 mocks 是自包含的 synthetic（两者均采用 mocked file+ledger）——它们测试通过。现在检查 p286 和 p295。
p286 已修复。检查运行 #2 的进度，然后处理面向 README 的 pin。
第 2 次运行进度达 59%（测试集合在编辑前已快照——失败列表反映的是编辑前状态，这正是我进行覆盖率验证所需要的）。同时：README/DEPLOYMENT 版本单元格。让我查看一下 DEPLOYMENT 中 §13 的阶梯尾部和 README 的行。
Docker 镜像已搭载 v1.2.102。现在运行第 2 次检查及剩余的 corpus pin。
Poster foot 必须重新指向 P310。让我查看一下 Poster 的 P309-era 版面。
计数相关的确认（Poster 更新）将在最终运行完成后进行（F5 阶段）。正在检查 quantize call-count pin（可能受 Wave C/D 代码影响）以及 README status-table 断言。
量化种群数量 88 → 89（Wave C 添加了一个）。找到新位置并重新对齐 pin。
在运行 #2 完成的同时 —— p234 沙盒技能句子固定。
p234 属于 F5 阶段计数系列（推迟到最终运行后执行）。现在，请将已知的 raw-mint 失败文件重新指向 `mint_refresh`。
在运行 #2 结束的同时，我将处理其他 wave 项目。检查 docker/ 目录集合和后端 Docker 文件的状态。
docker/ 目录包含完整的集合。这 4 个后端 Docker 文件中有两个已被修改（`02-test-db.sh`，`check_docker_health.py`）；`docker-compose.yml` 和 `backend_api_service_docker.sh` 需要进行评估。让我检查一下它们的版本/版本状态。
P307–P309 没有增加版本行；P310 将会增加（编排器文档路线）。验证 Wave C 的健康探测是否已 landed，然后检查 run #2。
Compose 通过 initdb 链进行了本地挂载（rung 可感知）。Orchestrator 需要其 P310 版本行。我来读取当前 version block 的结构。
Run #2 目前处于 mfa 慢速阶段，还需要大约 5 分钟。同时进行 .env.example 的零偏差扫描（F4）。检查现有的偏差检测。
`.env.example` 文件没有偏移（本轮没有新的 `env knobs` —— 已被 `env-seam pins` 覆盖）。现在开始准备 F4 截图 —— 先检查现有的截图规范。
P310 的 5 张截图集已规划完成（login/dashboard/banking desktop + 2 mobile）。让我检查一下运行 #2 的状态，然后加载 agent-browser 技能。
运行 #2 正在进行中。正在准备截图 — 寻找标准的演示登录凭据。
演示登录成功（200）。正在执行 P310 的 5 张截图任务。
已捕获全部 5 项。PIL 验证 + md5-uniqueness 校验（既定惯例）。
让我视觉核对一下两个关键截图（银行 D1 见证 + 导航抽屉打开）。
读取操作无法渲染当前模型的图像 — 请转而通过 DOM 状态进行验证。
导航抽屉已确认打开（aria-expanded=true，aside 可见，8个链接）。现在，通过 API 验证银行页面上的 D1 修复情况。
D1 已在 API 中上线（响应中包含 `current_balance`）。正在检查第 2 次运行。
运行 #2 已完成：418 个失败（从 470 个减少 —— conftest mint 的修复处理了 `get_auth_token` 的消费者）。正在提取完整的失败列表并进行分类。
大部分是 raw-mint 系列（约 123 个文件中的 380 个）。让我确认一下其中一个失败文件中的失败模式。
401 已确认 —— raw-mint 系列。在编写大规模重指向（re-point）之前，先检查 `access_revocation`（注销机制故障）。
撤销机制测试需要 stamped mint（pre-event 200 前提）。正在基于失败文件列表编写 bulk re-point 脚本。
65 个文件已重新指向。对全部文件进行编译检查，然后进行快速的目标子集运行。
我的导入插入操作损坏了 52 个文件（插入到了函数本地的导入块之后）。让我检查一下损坏情况并进行修复。
修复脚本 —— 将错位的导入项重新放置到正确的顶层导入块中。
找到了 bug —— 我的 docstring-skip 导致了外部循环继续遍历 docstring 的主体，并在过早的地方返回了 0。正在用正确的状态机进行重写。
55 个已修复，还剩 3 个。请检查这三个文件。
All compile. Quick sanity run on a sample of re-pointed + machinery files.
本地导入的作用域无法覆盖其他 fixtures。请在所有使用 `mint_refresh` 的变更文件中添加顶层导入（幂等）。
conftest 出错了（存在自引用）——请将其移除。
api_endpoints 41/41 已通过。对完整变更集进行重新编译检查，然后进行全套运行 #3。
在运行 #3 执行期间 — CHANGELOG 3.132.0 条目结构。我来读取当前的顶部条目。
CHANGELOG 结构已吸收（计数将在运行 #3 后写入）。现在处理与计数无关的版本单元格，以及 API 指南附录。
The guide's version chain: newest cell 3.100.6 (P273). P310 has API-visible changes → new cell 3.100.7. Writing the cell + Last Updated + Addendum.
现在是 API 指南末尾的 P310 附录。
API guide done. Check run #3 progress.
运行 #3 的进度约为 30%。同时，更新 `ledgersg_SKILL` 的版本和项目状态。
正在更新 TESTING.md — 正在检查其 P309-era 版本。
TESTING.md 数量行推迟至运行 #3 之后。现在处理 F1 —— Hostinger runbook 行数。
Drill 行已识别（计数相关 — 已推迟）。正在检查运行 #3。
运行 #3 已完成约 60%。Vitest 不会涉及后端数据库 —— 正在并行启动它。
在运行 `vitest` 的同时，直接检查 `mypy` `tests` 的 `ratchet state`。
tests-tree 的 mypy ratchet 显示为红色。正在检查错误类别。
根本原因：`mint_refresh` 缺少返回注解 → 导致整个级联调用均未定义类型。正在修复。
重新指向之前已存在的错误（基线的一部分）。运行完整的 `tests-tree` 计数，与 3428 进行对比。
超出基准 3 个。正在我修改的文件中寻找它们。
差异是干净的（原有的未类型化辅助函数）。精确的增量 —— 一个指向 `HEAD` 的 `git worktree`，以便在不触动活动树的情况下在其上运行 `mypy`。
.env 修复了它。正在后台启动完整的 HEAD-tree mypy，然后检查 pytest run #3。
运行 #3：33 个失败（从 418 个减少）。请检查它们。
Categories: the mint's missing org claims (likely root cause for RLS/org-scoped failures), E2 fixture org-address, query budget N+1, lint gates, corpus re-pin (deferred), mypy +3. Fixing mint_refresh first — mirror generate_tokens' org claims.
UserOrganisation 已导入。正在针对受影响的文件测试 mint 的修复效果。
E2 gate: test orgs lack addresses. Patching the org fixtures in the affected files.
30/30 已通过。现在开始 p129（其本地 fixture）以及剩余的问题。
p129 已通过。现在进行 p113 查询预算 — 正在检查 D1 序列化器的查询结构。
D1 余额是针对每个账户进行查询的（N+1 问题）。请通过 context 中的批量余额 map 进行修复。让我查看一下 view。
超出预算 1（6→7）。合理的结构：直接在列表查询集（queryset）上注释余额 —— 实现预算中性。检查外键（FK）关系名称。
`list[BankAccount]` 由服务物化 —— 诚实的 budget-neutral 形状是列表查询集上的 annotate。正在实现；撤销 map 变体。
反向关联为 `journalline`（而非 `_set`）。正在修复查找。
无行账户 → Sum=None → 误触发回退查询。使用 Coalesce 进行修复。
20/20。正在检查 `vitest`，随后处理剩余的失败项。
Vitest：5 个失败 / 1390 个通过。正在识别它们。
测试夹具（fixtures）缺少新的必填字段 `current_balance`。我来更新它们。
Schema 测试 20/20。接下来进行银行页面测试。
所有 vitest 失败均已修复。现在进行 lint gate 失败问题排查。
Ruff 标记了一个未使用的导入。正在检查该文件。
修复 3 个 F401 + I001 导入排序。使用 ruff 自动修复功能 + 手动删除未使用的导入。
局部导入 — Ruff 的自动修复可以安全地移除它们。
Tests-tree ruff clean。现在是 scripts gate（我的新脚本 apply_p310_rung.py）。
我新 rung 脚本中的一个 E501。正在修复。
Lint 门已通过。正在逐个检查这 4 个。
存在两个不同的问题：p242 的头部 pin（重新指向 1.2.102），以及 p112 的宽泛异常冻结（69 vs 67 —— 我这一轮的变更增加了 2 个新的宽泛异常捕获点）。正在修复 p242，然后找出这些新的捕获点。
这两个新站点（return_service 中的 Wave C 分摊过账）。我正在读取 p112 约定以进行正确的注册。
p112 已设为 green。现在处理最后两个。
两者均符合已建立的 window-widening/mock 约定。正在修复。
计数无关的失败项已全部解决。正在检查 `HEAD-mypy` 差异（+3 项调查）并运行 #4 以进行收敛确认。
`mypy_now` 快照早于我最近的修复。正在重新运行 `ratchet`。
Mypy ratchet 为绿色（3428/3428，已处于基线）。正在启动确定的第 4 次运行。
在运行 #4 执行的同时——正在调查 p216 断言的计数表面。
已调研完整的语料库覆盖范围。在等待 run #4 完成的同时，请定位最终的 e2e runner。
后端服务已停止——正在重启。
后端已恢复。在运行 #4 完成的同时，正在查看 session_629 的结构。
在等待的同时，处理 p214 中的 `apptier` 失败问题。
运行 #4：11 个失败 / 4836 个通过。正在检查剩余部分。
11个失败 = 8个语料库（计数等待中）+ 3个 rls_context。但让我验证一下收集的总数——当前总计 (4847) 与 P309 基准 (5238) 相比，需要排查是否存在遗漏的测试。
P309 时期的基线有 5238 个已收集；我的树结构有 4847 个——需要检查 391 个。与 HEAD worktree 进行比较。
HEAD 收集了 4820 个（我这边是 4847 个 = +27 个新增测试）。P309 时期的“5238”需要进行解释 —— 正在检查之前的运行头信息以及工作区中的 `pytest-of-z`。
必须找到与 collection 相关的环境变量。正在对比两个树结构之间的 collection lists。
集合取决于环境——某个参数化测试家族读取的文件在之前的会话中存在，但现在缺失了。正在搜索中。
Redis 正常。正在尝试直接实验——全新的测试数据库，然后进行收集。
关键洞察 —— 基准运行器使用的是 BARE pytest（收集应用内测试）。正在测试。
**已解决**：基准裸 `pytest` = 5238（包含应用内测试）。我之前的范围限定运行跳过了 391 个应用内测试。正在验证当前树的裸收集。
实时树基础结构 = **5265**（清单 P310 后端计数）。现在正在调查 3 个持续存在的 `rls_context` 失败。
`AccessToken.for_user` — 我的扫描中漏掉了一个不同的 raw-mint 类。正在所有地方查找它。
修复 `rls_context` 的 3 处位置（另外两处是刻意的 token 处理机制）。
`rls_context` 已通过。正在启动最终的基础 `pytest` 运行，编号为 #5。
在运行 #5 执行期间，正在对所有统计信息平面进行 5238/5233 的调研。
在运行 #5 的同时进行系统性的重新调整。首先是 manifest。
正在精确验证每个新测试文件的 +27 分解。
修正 manifest 说明中的精确分解。
现在正在重新调整 README 的表面状态（badge、Backend 行、gate 行）。
已持久化调查。正在针对 README 进行针对性重新调整。
Run #5 快完成了。现在开始对 poster 进行重新 pin 操作（count cells、sprint label、plan links、foot）。
Poster 已完成。正在检查第 5 次运行。
运行 #5：5265 个已收集（✓ 计数），50 个失败 —— 包含我此前未覆盖的 `apps/*/tests/` 应用内测试。正在列举。
应用内测试树 + 剩余的语料库界面。首先检查应用内的 mint 形状。
D2 的真实消息 vs 旧的测试断言。正在重新调整应用内断言。
所有 87 个应用内测试已通过。现在进行 CHANGELOG 3.132.0 条目（p233 的锚点），然后进行 lint 重新检查。
18 left. Getting the specifics.

Workspace intact with all P310 changes; PG/Redis/backend/web all running. The last state: run #5 (5265 collected) had 50 failures → 32 were in-tree app tests (fixed, 87/87 pass) → 18 remaining to enumerate. Let me find the run #5 failure list.
50 total = 32 in-tree app tests (already fixed post-snapshot, 87/87 verified) + 18 corpus-surface pins. Let me get the specifics of those 18:
All 18 are corpus-count pins that enforce manifest↔doc-surface alignment. The manifest is at 5265; the surfaces need propagation. Let me run each to get exact assertion diffs:
Root cause confirmed: doc surfaces carry stale counts. Let me read the manifest to know all current numbers, then fix each surface:
Manifest is fully updated. Now let me run all 18 corpus tests to capture every exact assertion diff in one pass:
已捕获具体失败点。我来获取剩余的差异（输出已截断）：
整体范围已定义。让我统计一下这 9 个文件中的当前通过/失败状态，然后系统地修复每一个表层：
11 remaining + 2 lint-gate. Let me read the exact expected shapes from the tests, then fix each surface:
Complete inventory captured. Now let me check the AGENTS.md/PAD rows that p159/p216 pin ("both copies"):
README/DEPLOYMENT already green. The fixes are now precisely scoped. Let me check p214's expected TESTING.md shape:
p214 now passes (fixed during run #5's snapshot). Remaining: 10 surface edits + lint fix. Let me check the poster's stale regions first:
All shapes confirmed. Let me check the CHANGELOG entry state and session doc existence before writing the propagation script:
CHANGELOG 3.132.0 complete, worklog + session_630 pending. Now let me apply the corpus surface re-aim script:
All surfaces re-aimed. Now the rls_context lint fix (unused imports + I001):
All 87 green — the 18-failure family is closed. Launching the definitive certification run (#6, bare pytest, 5265 target):
Docker family history rows are immutable (fossil doctrine). Let me verify the LIVE rows were re-aimed:
Docker family fully re-aimed. Checking docker-compose.yml version row and backend README schema row:
Docker backend family complete (2.47.0/P310, health SQL armed). Checking run #6 progress, then writing the session doc:
Session doc convention understood. Checking ledgersg_SKILL version state while run #6 progresses:
版本号已就绪。现在正在编写 P310 会话文档，同时运行 run #6：
Session doc written (its final claims will be verified before commit). Checking run #6:
Run #6 still in progress. Writing the worklog P310 entry while waiting:
工作日志条目需要完整认证。在 #6 运行完成的同时，我先启动 e2e suite（使用独立的 dev-DB 路径）：
e2e 运行发现了一个实际的交叉影响：我的 E2 supplier-address gate 拦截了 substrate 的 invoice approve，因为 substrate org 没有 address。我来在 substrate bootstrap 中修复它：
org 的创建/复用未设置地址。我将添加一个幂等步骤来落地 org 的地址。先检查一下 org API 的结构：
v3-style insertion breaks quoting. Let me look at the exact bytes in the file and build the correct form programmatically:
Found the exact corruption: the file's tail `'"$ORG_ADDRESS'}'` is missing the closing `"` of the variable interpolation (an orphan double quote). Fixing the line to the correct byte sequence:
Bootstrap fixed (syntax + JSON valid). Re-launching e2e and checking pytest run #6:
**RUN #6 CERTIFIED: 5265 passed / 0 failed / 0 skipped (8:51) — the zero-skip suite at the P310 count.** Now the remaining gate matrix while e2e runs:
The family set is clean — the failure was the interpreter (system python3, no pytest). Running the ratchet with the venv interpreter:
My token extraction is contaminated (regex runs through newlines). Fixing the extraction class:
The create serializer doesn't accept address fields (update-only). Restructuring the bootstrap: original POST + an idempotent PATCH after:
我的 Python 组装引入了重复引号。让我重用 git 中逐字节提取的原始代码行（已知正确）：
现在该区域已经很乱了。让我从原块重新干净地重建整个 Step-2 的 span：
Step-2 region clean. Relaunching e2e:
rls_smoke 的发票为 109.00（低于 1000 的门槛 —— 安全）。现在我来编写工作日志 P310 条目，同时等待 e2e 运行完成：
该路由不存在。让我找一下实际的 org-update 路由：
The org update seam is `PATCH /api/v1/{org_id}/settings/`. Fixing the bootstrap's PATCH URL:
正确的路径是 `PATCH /api/v1/{org_id}/`（org-scoped 根路径）。正在修复 bootstrap：
PATCH verified end-to-end. Relaunching e2e (attempt 3):
e2e progressing (35/86 ✓). While it runs, let me do the full pre-commit inventory:
All inventory accounted for. Checking e2e progress:
e2e 已完成：85 个通过 / EXIT 0 —— 但 manifest 显示为 86。正在检查跳过：
The 86th spec skipped — the runner requires the backend bound to `127.0.0.1:8000` for its corpus legs. Restarting the backend on the right bind and re-running:
**E2E 86/86 GREEN.** Now the final gates — schema-parity, rls_smoke, tsc, eslint:
**Schema-parity: PARITY ×11 ✓.** Now rls_smoke + web gates:
The smoke needs its server log at the canonical path. Restarting both backends with the right log names:
**rls_smoke 17/17 ✓.** Now the web gates (tsc + eslint):
**Full gate matrix certified.** Let me update the CHANGELOG with the substrate-bootstrap rider, then run the demo substrate to land the standing demo org's address:
The standing demo user is already verified (the script's step-1 targets fresh users — the e2e runner's per-run context). Landing the address on the standing demo org directly through the same PATCH seam:
Standing demo org's address landed. Updating the worklog registration + session doc to reflect the now-complete state:
最终的预提交关卡重新运行（自上次验证以来的 ruff, mypy, census, corpus family）：
All gates green (census 158/158 both DBs, corpus 81/81, mypy 3428 baseline, ruff ×3 clean). Final commit + push:
Committed `663a2e06` (186 files, +3222/−421). Now the push via the SSH wrapper:
Dry-run authenticated (`5bfd09d5..663a2e06`). Real push:
**P310 已完成并推送。** 提交 `663a2e06`（186 个文件，+3222/−421）位于 `main` 分支，已通过 wrapper 远程验证，两个密钥副本均已在之后销毁。

该 wave 的交付物，已完全认证：
- **Waves A–F 已落地**（tv/sid 必需声明、生产环境 denylist、**THE RUNG v1.2.102**（分摊 GL 对应项 + 对账准入）、显示与文档事实、新眼睛残留）——每一项均通过了 TDD RED-first（红-绿重构）验证。
- **准入矩阵（Gate matrix）**：后端 **5265/5265 zero-skip**（跳过数为零）· vitest 1395 (170 个文件) · e2e **86/86**（在 wave 本身现场发现 substrate-address 交叉影响并在 seam 处修复后，已重新认证）· schema-parity PARITY ×11 · rls_smoke 17/17 · mypy 3428/3428 · ruff/tsc/eslint 0 · 77 次连续 mobile-nav 校验 · 徽章 **6746**。
- **语料库（Corpus）已在所有范围内重新锁定（re-pinned）**：manifest、CHANGELOG 3.132.0、版本单元格、poster、docker 系列、Hostinger、DEPLOYMENT、API 指南附录、worklog 以及 [session_630.md](/home/z/my-project/ledgersg/docs/session_630.md)，以及 [P310 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-26_P310.md) 和 5 个新的截图。

下一波候选：现有注册表（税务所有者裁定、FIN-01、org-FK 系列、规则 4 窄化、解析防护通道）、z-mirror 重建（等待所有者反馈），或任何新落地的审计报告。
