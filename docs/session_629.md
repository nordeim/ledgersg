工作区已就绪。我先拉取一下最新更改，并确认当前的 session 状态。
已拉取 `session_626.md`——`P308` 已完全完成。现在我需按照指令，重置上下文以聚焦于 `session_625` 和 `session_626`。让我仔细阅读它们。
上下文重置完成：P308（会话 624/625/626）已完成并已推送——commit `08b15dd4` + 所有权日志 `6cd137dd`。P309 的候选输入：新注册的 `gate-scope` 行（脚本/树、f-string DSN 盲点）加上任何新的审计报告。我来检查一下自上一波以来是否有新的报告落地，并审查 P308 计划中的遗留事项。
在 2026-12-23 系列之后没有新的审计报告——与 session_626 的结束行一致：P309 输入 = 注册的 gate-scope 行（脚本/树，f-string DSN 盲点）+ 对 P308 变更集的全新审视。让我先阅读 P308 计划中的未决事项和 worklog 常设登记簿，然后制定 wave 计划。
P308 计划的遗留项正是所注册的行：`F-4` 的 `gate-scope` 间隙（scripts/ 树扫描、`f-string` DSN 盲点、`env-read` 豁免交互、bin FILE 形式）。现在让我来建立该轮（wave）的 TODO 计划，然后继续进行核心文档审查。
寄存器已理解。P309 的工程侧输入：P308 审计中新注册的门范围（gate-scope）行（scripts/ 树、f-string DSN 盲点、豁免交互、bin FILE 格式）——其余常设行均在所有者/裁决侧。我来检查一下合并报告的当前尾部，并核实一些关键事实。
寄存器的最新章节是 §15 (post-P304) —— 14 行 OPEN 确切记录，全在 owner 侧，没有 wave-6 章节。总体情况已确认。现在进行环境设置。
PG 已在运行。让我检查一下 Redis 和 dev servers。
API 健康且 Web 有响应 (307)。仅存在 `redis-server` 二进制文件——让我检查一下 Redis 进程状态，如果需要，再通过 Python 进行 ping 操作。
Redis +PONG，PG up，API healthy，web 307。Ad-hoc form reads 38/26 ——让我运行规范的普查（即应回答 48/158 的那个 `_ERA_CENSUS_SQL` 形式）。
Census 48/158 已在两个数据库上确认。Demo 登录返回 401 — 让我查找一下文档中记录的 demo 凭证。
环境已完全投入运行：PG ✓，Redis +PONG ✓，API 正常 ✓，web 307 ✓，census 48/158 双数据库 ✓，demo login 200 ✓。现在让我获取 P308 变更集列表并启动全新的子代理审计。
P308 变更集 = 36 个文件；代码层面关注点是 seam 家族。现在我会在后台启动基准 `pytest`，接着启动全新的子代理审计。
Baseline 正在运行。现在启动针对 P308 变更集的全新子智能体审计（channel 1）。
一次精准的全新视角审计 — 7项发现，其中三项是实质性的（F-1 pin强度、F-2算术化石、F-3回退发散）。让我现在亲自在源码中验证每一项关键发现。
F-1 已验证 —— 两个字节完全相同的条目，仅成员断言。让我检查一下 HEAD 处的实际出现次数，然后验证 F-2 和 F-3。
F-1、F-2、F-3 三项核心负载发现已全部在源码验证。现在让我全面排查已注册的门范围（gate-scope）行（f-string DSN 盲点、scripts/ PGHOST 回退家族），并检查基准（baseline）进度。
仅有 2 个 f-string `host=` 片段：合规的 `test_db_conn.py:93` 以及 `test_pg_seam_parity_pr4.py:117` 中的某个内容。让我检查一下后者，并扫描 scripts/ PGHOST 回退机制。
**基准：5233 通过 / 0 失败 / 0 跳过 (8:04)** ——零跳过测试套件在 HEAD 下完全通过。脚本扫描：29 个 PGHOST 回退（fallbacks），全部是规范的 `127.0.0.1` 循环返回地址，零个非循环返回地址。现在让我完整阅读 AST gate 的主体，以精确设计 Wave C 的规则扩展。
The gate's four rules and the exemption mechanics are clear. Let me sweep the two registered blind-spot shapes in the live tests tree (DSN-shaped env-read defaults, bin FILE forms).
DSN 形状的 env-read 默认值：无 live 违规。Bin FILE 形式：p294:272 和 p295:98/131（均不属于 ALLOWED）中存在 live 实例——完全符合已注册的盲点。让我检查一下这些站点。
bin 文件格式有两种实时形式：p294 的 `or` 分支（不在豁免范围内）和 p295 的环境读取默认值 ×2（被环境读取豁免覆盖）。这两者都属于 p110 类环境优先的候选者模式。让我完整读取 seam helper，以便正确设计这一波（Wave）操作。
我来检查一下现有的 seam'd 文件是如何采用 bin lane（seam 合约的已批准调用形状）的，以便正确设计 rule-5 扩展。
明确的核准格式为：通过 `require_psql`/`psql_binary` 调用 `_pg_seams.SANDBOX_PGBIN_DEFAULT`（属性引用，无字面量）。注意审计中的 F-5 目前是一个实际的代码与文档字符串（docstring）不匹配问题：豁免仅覆盖了 `args[1:]`，但 seam 回退（fallback）却是 `args[0]`。现在让我检查一下 `corpus-pin` 系列（p213/p228），看看 Hostinger 算术行是否已被固定（pinned）。
确认使用 `p228` 语料库系列 — Hostinger 的算术行目前未被固定（unpinned）。现在进行变更前移动端导航探测（连续第 76 次）。首先，通过 API 生成一个新的配对。
Register 返回了 400 ——让我检查一下 `error body` 和 `register schema`。
配对已生成并验证，登录状态 200。现在通过真实 UI 进行 11 点移动端导航探测。让我加载 agent-browser 技能。
仪表板已通过配对登录（尚未创建组织——这是新注册用户的预期状态）。正在继续 P1：翻转汉堡按钮。
P1 ✓ aria-expanded=true, P2 ✓ 8 links + logo。现在 P3 (计算得出的 transition-property) 和 P4 (实时抽屉合约)。
P3 ✓ P4 ✓。现在 P5：报告链接导航 +自动关闭。
P5 ✓ (/reports/ + auto-close hidden)。现在进行 P6：重新打开 + Escape。
P6 ✓。现在进行 P7：backdrop 边缘坐标点击。
P7 ✓。现在进行 P8：X 按钮关闭。
P8 ✓ P9 ✓（背景已卸载）。接下来是 P10：控制台/页面错误。
**移动导航探针：11/11 — 连续第 76 次 Proof 无 Tailwind-v4-bug，已执行预变更。** 现在正在验证 `vitest` 和 `playwright` 测试套件是否符合要求。
在 vitest 运行的同时，让我先进行 .env.example 的零偏差扫描，并查看 docker 系列文件。
所有待交付成果均已确认。在撰写计划之前，有一个设计问题很关键：psql 是否在 PATH 中（p294 的 seam 采用解析行为）。我来检查一下并查看 vitest 的进度。
此环境的 PATH 中没有 `psql` —— `psql_binary` 的回退解析在字节上是一致的。现在，让我静态验证关于 rule-5 的 RED-proof 声明：使用提议的规则扩展运行 gate 自身的逻辑，以确认当前的干扰项集合。
规则 5 RED-proof 已验证：在 HEAD 处正好有一个违规项 (p294:272)。A2 豁免修复对于 A3 认可的修复形状是必需的。让我检查一下 vitest 的进度，然后编写计划。
在当前的 vitest 版本中，`--reporter=basic` 不是一个有效的 reporter。现在使用默认的 reporter 重新运行。
Vitest 正在运行。现在正在编写 P309 补救计划。
计划已保存。让我对照代码库再次验证计划的行声明（当前的 `_env()` 行号），并检查 `vitest`。
Vitest 仍在运行中；行号已确认。现在开始 TDD 执行 —— **阶段 A**：gate 的规则 5 + 豁免教义（先 RED 后修复）。首先是 gate 的 docstring 和常量。
现在处理 maps 函数（豁免分割）和分类（规则 5）。
门已编辑。现在开始观察 RED（红灯）状态——p294 的 or-arm 仍未进行接缝处理。
**RED 完全如设计所示** —— 规则 5 指出了 p294:272 处的 or 分 offending 内容。现在进行 A3 修复：or 分支部分采用了 seam。
该处是 p295/L-1b 双容限探测。我来检查一下同级文件中 `_pg_seams` 的导入惯用法，然后进行修复。
现在验证 A 变为 GREEN —— gate test + p294 自身的测试。
**Wave A GREEN** (10 passed)。接下来是 Wave C：p308 pin 文件中的 multiplicity doctrine + substrate fallback alignment。让我读取当前的确切内容。
验证 C1/C2 的 GREEN 状态，然后执行 C3（empty-PGHOST 规范化）。
C1/C2 GREEN。接下来是 C3 —— 首先，我来读取这三个机制文件中确切的 `_env()` 代码，以编写 RED pin。
The C3 fix shape must preserve the p308 t1 pin's exact `setdefault` shape. Let me check that pin's assertion form.
C3 修复保留了 t1 精确形状，并在其后添加了 guard。现在开始编写包含四个 pin 的 p309 pin 文件（在 empty-PGHOST pin 上先进行 RED）。
现在运行 p309 的 pin 文件 —— empty-PGHOST pin 应该为 RED，其他为 GREEN。
empty-PGHOST pin 是按设计进行的 RED 状态。f-string 包含判定（containment pin）也触发了 RED 状态—— inventory 一定包含了额外的站点。让我检查一下它具体找到了什么。
该 Pin 在其自身的断言消息中发现了第三个位置（即 "host=" 子字符串）。正在修改消息措辞以避免自引用。
已设计的 RED 状态：3 个 GREEN，empty-PGHOST RED。现在开始对三个机器文件应用 C3 修复。
**Waves A/B/C GREEN (16 passed)**。现在进行 Wave D：p228 中的 Hostinger arithmetic pin（在 fossil 上设为 RED），然后进行 fossil 修正。
正在将 Hostinger 算术 pin 添加到 p228。
在化石处显示红色。现在进行 D1 修复——即被冻结的加数。
Wave D GREEN —— 剩余的 RED 是 poster 的 foot-prov pin（即每一轮都会出现的预期的 poster re-pin-owed 类；已在 corpus re-pin 中解决）。让我检查一下 vitest 的结果以及新文件的 mypy ratchet。
`vitest` 进程被回收了，且没有输出汇总。正在同步且设置完整超时的情况下重新运行。
**Vitest: 169 个文件 / 1394 个测试通过** —— web 测试套件保持不变。现在处理 e2e 测试套件 —— 让我来查找标准的 runner 调用方式。
规范的运行器（canonical runner）是 `test:e2e:full`（已验证凭证）。现在开始运行。
**e2e: 86/86 已通过**，并进行了干净的清理。现在进行最终的 backend pytest 测试。
在运行最终测试的同时，我正在截取五张屏幕截图。首先重置视口并清除 cookies。
已截取全部 5 张截图。正在进行 PIL 验证和 md5 唯一性检查。
发生冲突——`querySelector` 点击到了错误的元素（导航栏未能打开）。正在使用基于引用（`ref-based`）的点击进行重新拍摄。
已确认 —— `[aria-expanded]` 优先匹配到了 "Switch organisation"。现在点击实际的汉堡菜单（e27）并重新截图。
抽屉已打开（“关闭导航”=true，aside 可见）——重新拍摄的截图已捕捉到该状态。正在重新验证 md5s。
**屏幕截图已通过 PIL 验证 5/5，md5 唯一。**正在检查最终运行进度。
**第 1 次运行：6 个失败 / 5232 个通过**（5238 个已收集 = 5233 + 5 个新增）。让我来诊断一下这 6 个失败。
已诊断：p160 = 我 p309 文件中未使用的 `import pytest`（实际修复）；p213/p228 = poster re-pin-owed 类；p235 = mypy ratchet。让我查看一下 p235 的详情。
ratchet 显示 +2 —— 我的新文件包含了两个 mypy 检查结果。让我来看看它们。
单文件运行正常，但完整运行多出了 2 个。让我找一下这 2 个错误出现在哪里。
发现了 +2 处：p294 的 `psql_binary()` 返回 `str | None`。通过 `assert` 进行收窄，并移除了 p309 中未使用的 `pytest` 导入。
两个 Ruff 修复：TC002（TYPE_CHECKING 代码块）和 I001（import 顺序 — p285 习惯用法）。
mypy 回到 3428 ✓。还剩一个 ruff 错误 —— 让我来看一下。
一切正常：ruff 全绿，mypy 检测通过，切片全部通过（GREEN）。等等——新的计数是 **5238**（5233 + 5），徽章将是 5238+1394+86 = 6718。现在进行语料库重置（Wave E2）。从清单（manifest）开始。
现在正在使用 P309 的数字和叙述重新调整 manifest。
Manifest 已重新固定。现在处理 runner 的 expect-lines 和版本单元格。
现在开始系统地重新调整计数指标——留意 `blanket-replace` 时代的记录。先从版本单元格开始。
现在进行系统的数量重新对齐。我将编写一个具备上下文感知的脚本来处理这些实际的数据平面。
README 已清理。现在处理 AGENTS/PAD/CLAUDE/SKILL 版本单元格和状态行。
现在进行 ledgersg_SKILL 的版本和 project_state 重定向。
现在处理海报。正在读取其计数单元格和 sprint 标签。
Poster 已重新固定。现在是 Docker 系列剩下的两个表面。
在重新调整之前，让我先查看一下该 SKILL 行的 P308 diff，以理解其惯例。
约定已明确 — P308 重写了其自身内容。现在正针对 P309 进行调整。
现在是 CHANGELOG 3.131.0 条目。
接下来是 API guide 的 P309 Addendum。
现在处理 dev-sandbox SKILL 的 P309 会话笔记。
现在处理 Hostinger targets 行以及剩余的 P308 标签。
该行必须重新对齐至 P309 数量 (5237+1=5238)，否则我的新 pin 将会报错。现在开始执行。
另一个 Hostinger 数据行。让我把代码树中所有剩余的 5233 个计数全部清除。
Corpus pins 14/14 GREEN。现在启动认证完整运行 #2，并在此期间编写会话文档。
Cert run #2 正在进行中。现在处理 `worklog` 条目。
现在是 session_627 和 session_628 文档。
会话文档已编写完成。正在检查 cert 运行进度，并同时运行 web gates。
Web gates 全部通过（tsc 0，eslint 0，npm audit 在两种模式下均为 0）。接下来处理后端常设 gates。
Warnings-ratchet 拒绝在并发 cert 运行下进行测量（这是已知的 P308 教训）——它将在 cert 运行结束后重新运行。正在等待 cert 运行完成。
第 3 次运行中出现 3 个失败——让我来诊断一下。
还有三个表面：AGENTS 的 “Total Passing” 行 (p159/p216) 和 CHANGELOG/CLAUDE 的声明 (p233 g6)。让我检查一下 pin 的具体要求。
进行了三处修复：AGENTS/PAD “Total Passing” 行以及 CHANGELOG 头部中首次提及的 CLAUDE（箭头形式破坏了正则表达式——第一个匹配项必须是当前版本）。
所有 31 个 pin 均为 GREEN。现在警告已经清除（cert run 已完成 —— 没有并发运行）。
warnings-ratchet 0/0 ✓, schema-parity PARITY ×11 ✓。现在进行 rls_smoke。
verify-email token=none —— 让我检查一下脚本是如何提取 token 的。
服务器日志必须在规范的 `/tmp` 路径下。正在终止并重新启动，并将日志写入 `/tmp/rls_backend.log`。
应用角色密码错误。让我从文档中查找已记录的规范内容。
应用角色密码已确认。正在重新启动 :8001 服务器并进行冒烟测试。
**rls_smoke: 17/17 通过，显示为 `ledgersg_app`**。正在清理 smoke server，运行 `eyJ` sweep，并启动 post-re-pin certification run #3。
`eyJ` 扫描：零实时字面量。在 `cert3` 运行的同时，正在验证后端 `Docker` 测试条目是否仍在 `seam` 上运行。
Docker 系列已被验证为 intact。现在正在运行完整的 corpus pin 系列。
Corpus pin 系列：49 已通过。在 cert3 完成的同时，正在检查 git status。
**认证运行 #3：5238 通过 / 0 失败 / 0 跳过** —— 完整门控矩阵为 GREEN。正在进行最终表面对齐抽查。
所有表面已对齐。正在更新待办事项（todos）并准备提交。
已提交 `a3028826`（34 个文件，+1088/-72）。现在通过 SSH wrapper 进行推送。
包装器流程很清晰。正在检查此仓库的 ssh shim 的可用性（远程 = `git@github.com:nordeim/ledgersg.git`）。
试运行已通过身份验证。现在执行实际推送。
P309 阶段已完成并推送。最终总结：

**P309 (会话 627/628) — 门控自身的范围补全** — 已落地并推送到 `main` 分支（提交 `a3028826`，远端已验证，操作员密钥和封装器的临时密钥均已销毁）。

- **输入**: P308 注册表自身命名的盲点行（已在测得的形状下实现 — 无新审计报告），加上对 P308 变更集 `08b15dd4` 的全新审视（7 项发现，每项核心负载均在源码中进行了重新验证）。
- **Waves (TDD RED 优先)**: AST 门控的 **规则 5**（`bin FILE` 格式 — p294 或分支是唯一的实时违规者，RED 在那一行观察到，现在用 `psql_binary` 骑乘）；豁免自身学说（seam 回退是 `args[0]` — 文档字符串与代码不匹配已修复，同时环境读取豁免变窄：DSN 形状的默认值不再被吞没）；**包含锁定**（f-string DSN 清单完全是经批准的集合 + 脚本 29 站点 PGHOST 家族值一致性）；多重性学说（调用点锁定携带预期计数 — 单站点 p224 回归现在为 RED）；空 PGHOST 环境归一化；Hostinger 算法化石已修正 + 锁定到清单。
- **门控矩阵**: 后端 pytest **5238/5238 zero-skip** (认证运行 #3) · vitest 1394 · e2e 86 · tsc/eslint/audit 0 · ruff 0 · mypy 3428/3428 · 警告 0/0 · schema-parity PARITY ×11 · rls_smoke 17/17 以 `ledgersg_app` 计 · 人口普查 48/158 (v1.2.101 保持) · **badge 6718**；**第 76 次连续** 移动导航 11/11 无 Tailwind-v4 错误证明 (预变更)；截图经 PIL 验证 5/5 md5 唯一。
- **语料库重置** 跨每个表面 (3.131.0 / 2.85.0 / 2.195.0，清单，海报，docker 家族，Hostinger，DEPLOYMENT，TESTING，沙盒 SKILL，API 指南 P309 附录，CHANGELOG，工作日志 + 会话_627/628)。

[计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-26_P309.md) · [CHANGELOG](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog](/home/z/my-project/ledgersg/worklog.md)

下一阶段 (P310) 候选：常设注册表（规则 4 形状窄度，UnicodeDecodeError 解析防护通道 — 均已注册），或着陆时的任何新审计报告。
