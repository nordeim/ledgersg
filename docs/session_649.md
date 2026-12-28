工作区在会话循环后得以保留。让我检查一下仓库状态，并重新确认我所处的确切位置。
工作区在会话循环中得以保留，并且我看到 P319 提交已在本地存在。让我确认一下实际完成了哪些内容以及还有哪些尚未完成 —— 首先是推送状态、`docker/` 文件夹以及 venv。
重要更新：origin/main 已推进到本地 HEAD (ac3aca02) 之后并指向 cb70bf89 —— 新的提交已从外部提交。会话 646 (P319) 已完全完成并推送。让我执行 pull 操作，看看有什么新变动。
新增了一个提交：`docs/session_647.md` ——上一次会话的完成日志。我来读取它和 P319 计划，以确认已落地内容和待处理事项。
Session 647 确认 P319 已完全执行、验证、提交并推送。新的 wave 迭代是 P320。让我检查一下环境健康状况和 P319 计划中未完成的事项。
环境完全完好（venv、后端 :8000、Web :3000、PG、Redis 均在运行中）。让我为 P320 波次设置任务计划，并阅读 P319 计划以全面了解已登记的行。
已完全理解 P319 计划 —— §1 (A–F) 已全部执行，§3 的常设行均为持有人的侧栏任务。现在我来在后台启动最终基线测试套件，然后审核 P319 代码。首先，确认规范的测试调用。
工作区确认 P319 最终版为 5327/0/0。现在，我将在后台启动 P320 基准测试套件，同时并行审计 P319 代码变更。
基线套件运行中 (PID 30414)。现在让我审核实际的 P319 diff —— 这是我必须严格验证的最新代码更改面。
现在让我详细审计核心 P319 的后端 diff —— 先从 return_service.py 开始（最大的改动）。
目前的 `diff` 看起来很稳健。一个需要验证的审计点：`review` seam 重新派生了 `box4/box8` —— “与 `file lane` 相同的四个” —— 让我确认一下 `file lane` 究竟重新计算了什么，以便确认 `review seam` 是否真正对齐。
`review` `seam` 的顺序和一致性已验证。现在进行 `serializer`/`view`/`authentication` 的变更。
后端 Surface 已验证无误。让我检查基准套件的进度，然后审计前端的新增内容。
基准测试进程在进度达到 14% 时意外死亡。让我检查一下日志并正确重启。
后台运行进程在运行中过早终止（SIGHUP 相关问题）。正在使用 `setsid` 重新启动以实现完全分离。
Two concurrent suite runs — my earlier kill check was wrong (I checked the wrapper PID, not pytest). Killing both and relaunching one clean instance.
测试套件正在单个实例上运行。继续进行审核——即 `reports-client` 的行操作连接（风险最高的集成点）。
前端连接已验证。现在，让我根据当前代码树重新验证 2026-12-27 的 4 份审计报告——正在提取每份报告的审计结果及其所声称的状态。
P318/P319 修复了 2026-12-27 的所有可操作行；待办行属于所有者侧。现在开始进行全新的深度审计——验证我的 P319 代码所依赖的辅助逻辑：`_derive_igds_boxes`、`TaxCodeService.get_tax_code_by_code`，以及 `file_return` 中的门控顺序。
TaxCode 解析正确。现在是 file_return 门顺序和 declaration 字段类型。
`file_return` 的审计顺序已确认（顺序为：stale gate → P108 → P319 refusal → P125 → apply）。让我检查一下测试套件的进度，并查询此次波次的 Pillow CVE 状态。
CVE 现在有了上游修复版本：13.1.0（NVD：“13.1.0 之前的 Pillow 包含该漏洞”）。长期的 pillow 关注项已成熟，可以进行升级。让我检查一下当前的版本锁定（pin）和已安装的版本。
PyPI 显示最新的版本仍然是 13.0.0 —— 修复版本可能还没有发布。让我仔细核实一下版本列表。
Pillow 的修复尚未发布（PyPI 最大版本为 13.0.0）——监察项记录如下。现在进行前端契约审计：将四个新对话框的 payload 与后端序列化器进行比对。
所有四个 UI 合约链均已确认一致。现在正在审计 Wave B 钻取电池的实现（审计中剩下最大的 P319 接口）。
钻取电池已验证。深度排查——邻近通道上的同类审计：`amend_return` 是否接受 box 覆盖而不带审查门（同一种 M-01 类）？还有 `generate_f5`/`force-recompute`。
`amend` 通道是干净的（没有 `boxes` 参数 —— 修订的数据通过 `F7` 流转）。还有一个同类检查 —— `F7` 提案申请通道：
F7 提案是纯读取——数据通过 P108 审查门路由。现在开始排查 P318 表面（同样属于“最近波次”）：r3 的修复说明中提到了“披露失败的逆转。目前辅助程序在拒绝时返回 None”——让我验证一下 P318 的 supersession 逆转是否妥善处理了这一点。
P318 的反转披露已完成（包含所有三个结果）。正在检查基准套件状态。
安全树运行至 60%。在等待的同时，让我运行前端基线门（tsc + eslint + vitest）——它们与后端套件不共享数据库。
tsc 正常。现在运行 vitest 基准测试。
两个基线均为 GREEN：pytest 5327/0/0，vitest 1412/1412，tsc 0。让我对 2026-12-26 的报告进行交叉检查，确认没有遗漏任何独有的发现，然后运行 eslint + e2e 基线。
Mostly consensus families. Two rows from the 12-26 r5 report deserve verification: H-07 (banking opening balance as account balance) and M-02 (receivables overdue including supplier bills). Let me check their current state.
H-07 已修复（P310 D1）。现在是 r5 的 M-02 —— 应收账款逾期排除供应商账单：
r5 的 M-02 已修复（仅限 AR 系列）。所有 8 份报告的可操作行均已验证。正在运行 eslint，并检查 e2e 调用设置。
正在后台启动完整的 e2e 套件（运行程序会管理其自身的后端生命周期），随后在运行期间进行静态操作。
这启动的是普通运行器，而不是规范的完整运行器（后者会生成凭证并重启后端）。现在终止它并切换到 `test:e2e:full`。
E2E 运行正常。在执行期间 —— `.env.example` 的 zero-drift 梳理（即当前 at-cutoff 的任务行）。让我检查一下 P319 使用的现有 sweep 脚本。
Sweep 通过，零漂移。对四个新的 `api-client` URL 构建器与后端 `URLconf` 进行关键静态检查（vitest 会对 API 进行 mock，因此路径不匹配只能通过实时验证来捕获——而 session 646 仅对 F7 请求进行了实时验证）：
所有四个 URL 构建器均与后端路由完全匹配。E2E 仍在运行中——让我检查一下进度，并开始起草 P320 计划。
mypy 输出需要检查——4287 个错误与 3428 行的 ratchet 相比表明我调用的方式不正确（或者是 `tail` 掩盖了退出代码）。让我找一下规范的调用方式。
所有 mypy ratchet 均已通过 (0/0 product, 3428/3428 tests)。基线测试已完成。让我检查一下 .env.example 的新增内容，然后查看 e2e 的进度。
E2E 进度为 30/86。现在开始编写 P320 修复计划——本轮的真实记录：P318/P319 审计结论（无缺陷）、三个未走通（un-walked）的实时验证流程，以及交付物。
计划已保存。正在监控 e2e 以确保其完成，然后执行 Wave A（实时演练）。
**E2E: 86/86 green (6.4m)** ——第86次连续移动端导航无 bug 证明。基线完整。现在进行 A 波 —— 实时三个流程走查。首先验证后端状态和演示登录。
该演示账户被 e2e 锁定测试用例锁定（这是预期的副作用）；正确的密码是 `demo1234pass`。正在按照运行程序自身的惯例解锁：
演示登录正常，演示机构可用。正在检查之前会话中现有的退货基础数据：
先前会话的载体已存在：已归档的 F5 (2026-Q1) + F7 草稿。正在检查 `extend-f7-deadline` 服务的门控逻辑，以及 F8 是如何创建的：
流程很清晰。计划：通过 SQL 准备基片（dereg date），然后逐步完成每个 API 端点。正在查找 create-f8 路由：
**Walk 1 GREEN** — deadline extended with the full evidence trail. Now Walk 2: F8 creation.
**Walk 2 GREEN** — F8 created (201, DRAFT 2026-04-01..04-15). Now Walk 3: retained-assets add/delete.
存在一行数据（重新添加成功）。让我清晰地捕获 delete-seam 的证据：
**Walk 3 GREEN** — add (201) + delete (200)，计数已验证。现在走查 4：declare-final 并使用与计划一致的声明。
所有步骤均已通过，包括 detail-read echo。现在进行一个 negative probe —— 类型化拒绝通道（带分歧的声明）：
类型化的拒绝触发了 `retained_asset_total_mismatch` —— 负向通道已验证。Wave A 的实证记录已完成。正在清理演示基片（撤销注销日期，移除演练的 F8），以确保后续演示流程的整洁：
基板已清理。现在开始进行覆盖率重测（B 行）——首先检查 vitest 覆盖率的分级结构：
Hooks 层级 pin = 79（行/函数/语句），66 分支。正在运行覆盖率重测（仅限 vitest——在此期间进行纯文本工作）：
在进行覆盖率测量的同时，正在识别需要为 P320 进行重新锁定的 corpus pin 测试（由于存在新的计划文件，这些测试将会改变）：
在覆盖率测量的同时，让我加载用于截图阶段的 `agent-browser` 技能：
浏览器截图计划已设定（4 张截图：GST 桌面端（含延长截止日期）、F7 请求对话框、仪表盘桌面端、移动端导航打开）。正在检查覆盖率测量进度：
覆盖率重测已记录：hooks 层级 76.39/75.36/76.03/64.44，对比 79/79/79/66 的固定值 —— 环境偏差这一行完全符合注册要求。正在提取该运行的最终计数：
1412/1412 伴随着测量已完成的层级错误。B 行已关闭。现在进入浏览器截图阶段：
已登录。正在捕获仪表板桌面屏幕截图：
Dashboard 已获取。现在正在导航至报告页面，以查看 F7 行及其延长的截止日期：
GST 选项卡清楚地显示了遍历的效果（F7 行上的截止日期为 2027-02-15 + “延长截止日期”/“申请 F7”操作）。正在捕获 GST 桌面端：
F7 对话框已捕获。正在关闭对话框（未提交——substrate 已经包含其 F7），然后是 mobile nav 的证明：
移动端导航在所有 8 个链接的情况下打开——第 86 个不间断运行证据。正在捕获：
所有 4 张截图均已捕获并完成 PIL 验证。现在开始进行语料库重钉（corpus re-pin）——定位每一个重新钉住的位面（re-pin site）：
计数保持不变——仅 `version`/`wave`/`label` 表面发生变更。在检查测试是否固定了 `version` 单元格后，我将更新所有表面：
现在开始进行重新锁定编辑。首先是清单：

P320 计划已确认 —— Wave A（现场演练）和 Wave B（覆盖率 + 截图）已在最后一个窗口完成。剩余：语料库重钉（corpus re-pin）、`.env.example` 截止时扫描、`worklog` + `session_648`、提交与推送。Git 状态显示目前尚未进行任何重钉编辑（仅计划 + 4 张截图未追踪），因此我将从头开始进行重钉。正在定位所有重钉位置：
已确定所有重置（re-pin）位点。由于 P320 仅涉及证据（无代码变更），因此计数保持不变（5327/1412/86）—— 重置（re-pin）涵盖了版本单元、波形标签（wave labels）、清单行（manifest row）、变更日志（CHANGELOG）、API 指南附录、海报系列以及课程。让我来提取每个位点的准确当前行：
The corpus pin machinery is clear — `scripts/status_manifest.json` drives the pins. Let me read the remaining pin tests to know exactly which doc cells must move for P320:
所有计数项均维持不变（仅证据波）；波次标签项已开始变动。现在让我查看每个 P319 标签项位点的具体文本，从 poster 开始：
已全部确认 —— P319 已完成并推送，P320 计划和截图已就绪，接下来的重点完全是语料库重置 + 关闭。让我开始进行重置编辑，首先是清单（manifest）：
在固定配置 (79/79/66/79) 下测得的 hooks tier：lines 76.39 / functions 75.36 / branches 64.44 / stmts 76.04 —— 环境漂移行已确认。现在开始 corpus 的 re-pin，首先是 manifest：
Manifest 已更新。现在进行 CHANGELOG 3.141.0 条目的修改：
CHANGELOG 3.141.0 landed. Now the version cells and At-P status lines:
Version cells done. Now the API guide 3.107.0 addendum (prepend the new version line):
API guide done. Now the poster P319→P320 family:
README 的 `standing-gate` `badge` `cell` 是过时的（`6787`，而 `manifest` 中为 `6825`）——这是一个未固定的（unpinned）表面，它实际上是本次运行本身的发现。正在修复该问题并更新 README 中的波次标签：
README 已更新完毕。接下来是 DEPLOYMENT.md 中的 expect-lines：
Docker family done. Now the dev-sandbox skill — its P319 lessons block gets the P320 lessons (the live-walk class):
现在对 `.env.example` 在截止时进行零漂移扫描：
在截止时间进行零漂移清理。现在运行 `corpus pin family`，以捕获我可能遗漏的任何重置表面：
所有 84 行 corpus pin 均为绿色。正在后台启动确定性的完整后端套件（P320 规范运行），同时我进行收尾工作：
套件正在运行（PID 9609）。现在是 worklog Session 648 的条目（在顶部添加）：
在测试套件运行的同时，对存活表面上残留的 P319 标签进行最后一次清理：
所有残留的 P319 提及均为合规的各时代历史记录。变更集符合预期。现在让我来撰写会话日志 —— 首先检查 session_646 的结构：
On pace (53% at 2 min). Writing the session log now:
60% 处。在它运行的同时，让我准备 push 基础设施 —— 读取 wrapper skill：
未找到 `shim` — 正在根据该技能的 Appendix A 进行重新部署。正在检查 `paramiko` 的可用性：
System python has paramiko. Deploying the shim to a workspace bin dir (outside the repo):
在测试套件运行的同时，验证预先存在的 `vitest`/`playwright` 配置文件（已完成的长期指令项）：
推进顺利 (77%)。正在检查远程 push 的 git 远程配置：
4 个失败 —— 正在详尽调查：
Two failure classes: (1) my operator error — I exported `PG_BIN` as the directory, the skill's own lesson says it must be the full `psql` binary path; (2) a real pin failure in `test_corpus_pins_p234.py` (which I hadn't included in my earlier pin-family run) — a `5112` fossil in the z-sandbox skill. Investigating:
Root causes clear: (1) I exported `PG_BIN` as the directory — the skill's own lesson specifies the full `psql` binary path; (2) my §0.1 verb form "holds the target at" breaks the p234 pin's grammar — the counts-hold doctrine verb is "the target HOLDS at" (P303's own rule). Fixing both:
所有 85 行现在都通过了。正在使用修正后的 `PG_BIN` 接缝重新启动最终的完整测试套件：
在测试套件运行时，请如实记录该事件——完善 `dev-sandbox` 技能的 P320 教训，并加上这两条新课程：
现在将真实的双轮记录写入会话日志和工作日志中：
为了准确起见，正在完善两个日志中的 pin-family 数值（初始的 84/84 运行未包含 p234；p234 在最终运行中被发现并修复）：
处理集干净。在等待测试套件运行期间，起草提交信息：
**最终测试集：5327 通过 / 0 失败 / 0 跳过** —— 全部通过。正在提交变更集：
已提交 `22d4d227`。现在通过 SSH 包装器进行推送 —— 先进行身份验证预检的试运行（dry-run）：
Dry-run 已通过 — key 已通过验证。正在执行实际推送：
Push verified — remote main @ 22d4d227. Shredding the operator key per the runbook:
P320 已完全关闭。最终状态已验证：代码树清洁，分支已与 origin 同步，远程引用已验证。

## P320 — 证据浪潮完成

**本次会话完成的工作**（从上下文压缩窗口恢复，当时语料库重置正处于挂起状态）：

- **语料库重置** — 清单 P320/session_648（计数保持：5327/1412/86/6825 — 无新增行，仅证据浪潮），CHANGELOG 3.141.0，版本单元格（AGENTS/PAD 3.141.0，技能 2.94.0，CLAUDE 2.204.0），API 指南 3.107.0 P320 附录，海报 P320 系列，README/AGENTS/PAD/DEPLOYMENT/TESTING 预期行，docker 系列，hostinger 总和，开发-沙盒 P320 经验
- **本浪潮自有的发现并修复** — README 标准门徽章单元格读取为 6787（P318 时代的化石），而清单显示为 6825，这是 P319 重置遗漏的一个未固定表面
- **最终收尾测试套件：5327 通过 / 0 失败 / 0 跳过** — 第一次尝试测量为 5323+4，全部属于操作员级别（`PG_BIN` 目录缝隙 ×3 + p234 “目标保持”动词形式）；两者均已修复，重新运行通过，并固定为开发-沙盒经验 (e)/(f)
- `.env.example` 零偏移清理已在截止时间执行；语料库固定族在重置后通过（84/84 + p234 绿色）

**关键交付物**：[REMEDIATION_PLAN_2026-12-28_P320.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-28_P320.md)，[session_648.md](/home/z/my-project/ledgersg/docs/session_648.md)，`docs/screenshots/` 下的 4 张 P320 截图。

**已提交 `22d4d227` 并通过 SSH 包装器推送到 main 分支** — 远程引用已验证 @ 22d4d227，操作员密钥已按操作手册销毁。现有寄存器：z-mirror（所有者端，无反馈）、Django 6.1 跳过、pillow L-06 监控（修复仍未发布）。
