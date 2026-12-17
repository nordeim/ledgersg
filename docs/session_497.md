P240 已在本地提交为 `82e1a3c5` —— 上次会话在摘要编写后已完成。让我验证一下远程推送状态并重新熟悉一下情况。
远程 main 分支位于 `7502a2ff`，而本地分支位于 `82e1a3c5` —— 所有者的新提交已存在于远程。让我执行 fetch 和 pull 操作。
The owner's new commit is `docs/session_495.md` (their log of the P240 session). Let me read it, along with checking the environment state.
工作区当前已是最新状态，且包含 `session_495.md` —— 所有者关于 P240 完成会话的日志。P240 已完全发布（矩阵为 green，已推送，密钥已销毁）。根据登记册，下一阶段是 **P241 = M07-deeper（单文件绕过记录）**。自举启动以来，各项服务均处于存活状态。

让我制定本轮的计划，然后根据登记册/审计报告验证 M07-deeper 的规范。
现在让我阅读审计报告中完整的 M07-deeper 规范（报告 2 和 4）。
现在让我阅读登记册中历史波次的 M07-deeper 行，以获取预期的范围。
The M07-deeper spec is clear: **an explicit, time-limited, expiring, audited, independently-reviewed sole-filer break-glass record** — a schema-rung wave, with the payment-seam MFA question riding the same ADR. Now let me study the current filing-governance code surface.
第一个命令在 `venv` 中扫描时超时了。让我改用范围限定的 Grep 工具。
现在让我研究一下支付环节、`org census helper` 以及 P240 运行前例（即我必须复刻的 `service/command` 约定）。
现在让我验证 P240 环境的时效性（两个数据库的 census），并研究我必须为 P241 所仿效的 P240 rung/service/command 约定。
Census **44/147 on both live DBs** — P240 environment confirmed live. Let me read the §P240 rung block fully as my template.
`ledgersg` is superuser (operator-command writes bypass RLS — matches the P240 convention). Now let me map the 7 audit vocabulary sites and the §19 whitelist member.
All conventions mapped. Let me check the rls_smoke suite shape and where the P240 window key rides (docker compose + env settings doc), then write the P241 plan.
`UEN_CLAIM_WINDOW_DAYS` 仅在 backend 模板中配置 —— 新密钥也遵循相同的规则。我已经掌握了完整的设计。根据既定原则，在开始下一波任务（wave）之前，我必须先**在当前分支上完整验证 P240**。让我找到标准的门禁调用（canonical gate invocations）并启动完整矩阵。
Canonical gates identified. Let me verify both backend daemons' currency (the P239/P240 stale-daemon lesson) before launching the validation matrix.
Both daemons started after the P240 code was written (12:39/13:05, code 12:07+). Let me prove :8000 carries the P240 code (the new route's typed 401), then launch the validation matrix.
Both daemons carry P240 code (the typed 401 from the new route). Launching the validation matrix — pytest daemonized first, fast gates in parallel.
pytest 正在运行。现在进行 ruff ×3 门控检查：
Backend fast gates green (ruff ×3, mypy 0/0+3432/3432, rls_smoke 17/17, Docker self-test). Now the frontend gates:
前端门禁已通过 (vitest 1316/1316, tsc 0, eslint 0)。我来检查一下 `pytest` 的进度，并在其运行期间编写 P241 计划。
`pytest` 进度为 64%，目前运行正常。在等待其完成的同时，让我定位到 `record_allocation` 接合点（即 `strict-flag` 问题所涉及的位置）。
Both payment seams mapped. While pytest finishes, let me check which tests pin the four-eyes refusal copy (the corpus family my edit will move).
pytest is in the slow TOTP region. Let me map the remaining wiring surfaces (view imports, serializer home, API guide head) while it finishes.
e2e:full = `npm run test:e2e:full` via the runner script. While pytest finishes its slow region, let me map the exact version pin sites in the schema file for the v1.2.80 bump.
Line 10422 is another vocabulary-adjacent site — let me inspect it (the p222 census said 8 sites; I need to know all of them).
Site map complete: 8 vocabulary blocks (7 + the P240 rung rider), and §P241's own rider makes 9 — p222's a2 re-pins in-step. Checking pytest:
pytest is in the slow TOTP region (vitest ran concurrently earlier, slowing it). Let me wait and poll:
**pytest 4242/4242 (8:43)** — P240 fully validates. Now the final gate: e2e:full in the foreground.
**e2e:full 86/86 (6.5m)** — the 39th consecutive mobile-nav live proof, no Tailwind v4 bug. The P240 wave is fully validated on this environment. Now writing the P241 plan.
计划已确定。现在进行 TDD 的 RED 阶段——让我先研究一下我将要参考的 p154/p208 和 P240 测试模块中的测试 fixture 规范。
p208 模块提供了完整的 fixture 用法。让我检查一下 `conftest` fixture 以及我将在支付行中参照的 P237 严格标记模块。
The P237 shapes are clear. One design check before writing the RED module — the p218 step-up stamping census (whether a new "filing"-scope consumer breaks it):
p218 pins set equality only — a new "filing"-scope consumer is census-safe. Let me check the P240 module's command-test shape, then write the RED module.
One more surface: the pay seam's amount/date gates (my control row must land an honest payment):
Now let me read P240's a5/a6/a7 rows (the census/vocabulary/whitelist probes) to mirror them exactly:
在编写模块之前的两次最终配置检查 —— `CanFileGST` 权限结构以及gst文件视图的权限连接：
`get_permissions()` 的逐方法重写是一个既定的仓库模式。现在开始编写 RED 模块：
RED 模块已编写（36 行）。正在未修复的分支上运行它 —— RED 阶段：
**RED 已确认：30 个失败 / 6 个诚实通过。** 现在进入阶段 A —— v1.2.80 架构层级。在 §P240 标头之前写入 §P241 块（最新的优先原则）：
已插入 §P241 阶梯。现在执行原地 (in-step) 词汇域编辑（7 个站点 + P240 阶梯重推导 + 白名单成员 + 版本卡点）：
所有 schema 修改已应用。正在验证词汇块数量（p222 parity）：
9 个站点确认完毕。现在正在逐步重新固定 p222 site-count 断言 (8 → 9)：
最后一文件块对等性保持一致（所有 9 个位点均带有这些词）。正在原位重新标记 p222 的 a2：
现在，用于两个生产数据库的 apply 脚本（基于 apply_p240 的先例）：
Rung 已上线 — 两个数据库上的 census **45/150**。正在运行 Leg A 行：
**Leg A GREEN (6/6)。** 正在验证 p222 + 然后编写 Leg B (model + service)：
p222 green (11/11). Writing Leg B — the model:
Model wired. Now the settings key + env template:
现在是服务部分——Leg B 的核心：
	emit 中的 datetime 不是一个 JSON-serializable 的对象 —— 正在将其修复为 isoformat：
`critical` 是一个 `emit()` 参数（P126 原子性），而不是存储的列 —— 正在修复三个断言：
**Leg B GREEN (9/9)。** 现在进行 Leg C —— 首先进行 `file_return` 集成。为了进行 org_id gate 读取，需要进行小幅服务重构，然后进行 seam 编辑：
服务已重构。现在进行 file_return 集成 —— 定位 four-eyes 区块和 FILED 变更点：
使用 P241 carve-out 重写 four-eyes gate：
现在查看 FILED mutation 位置的 USED emission：
接下来是两个 `payment-seam` 严格块：
record_allocation 的修改占用了幂等注释的前半部分——现在将其恢复：
存在一个契约问题：严格区块（strict block）必须在 `record_allocation` 中位于幂等优先读取（idempotency-first read）之后（即 P239 “在任何 gate 能够拒绝它之前先应答该行”的契约）。将其移出：
现在正在运行 filing-seam 和 payment-seam 行 (c1–c10)：
**c1–c10 GREEN。** 现在是 API 对 —— views + URL：
正在写入 break-glass API 视图（在 `UENClaimPositionView` 和 `OrganisationSummaryView` 之间）：
现在进行 URL 配置和视图导出：
现在是操作员 shell —— `filing_break_glass_admin`：
35/36 — c11 遇到了只读交易保护。正在排查中：
P144 只读原则适用于安全方法。但 P240 的 GET 内部 sweeper 测试通过了——让我阅读一下完整的中间件以了解其作用域：
P144 的中间件将安全方法请求包裹在一个只读事务中。然而，P240 在 GET 请求内部的 sweeper 成功通过了（4242 个测试全部通过）。让我来探查一下这个机制——SECURITY DEFINER 的 SELECT 结构与直接 UPDATE 的对比：
经验证：在只读 GET 中，SECURITY DEFINER SELECT 有效，而直接 UPDATE 则会拒绝——P240 的机制至关重要。我的 ADR 中关于“不使用 SECURITY DEFINER”的决策在 P144 下是不正确的。正在修正 rung（组织参数化的 SECURITY DEFINER 过期器）：
sweeper 已进入，但我需要恢复被吞噬的 RLS 标题，并修复 §P241 标头中关于 "NO SECURITY DEFINER" 的声明：
现在将服务的 `_expire_stale` 切换为 sweeper 函数，并更新文档字符串：
接下来是 model docstring 和 sweeper contract 的测试行：
参数化的调用结构是失败的语句——P240 的探测没有参数（简单协议）。正在将封装器切换为 P240 零参数形式：
新的假设：当语句实际执行时，read-only 检查会在函数内部触发 —— P240 的循环结构在无需清理时跳过了 UPDATE。用真实数据行进行探测：
**关键发现**：即使在 `SECURITY DEFINER` 函数内部，只读检查也会在每个 DML 命令上触发——P240 的 sweeper 在 GET 中仅通过跳过循环，就“避开”了该检查。这意味着 P240 的 position-read sweeper 潜在地存在 500 报错（当存在 stale claim 时）。让我阅读 P240 b4/b5 行以映射修复范围：
探针证明：即使在 `SECURITY DEFINER` 内部，DML 也会在只读模式下触发——P240 的 `sweeper`（ sweeper）通过 GET 绕过循环，而在该路径下存在潜在的 500 错误。从 P241 开始，针对这两个服务的真实修复方案是：**compute-don't-write**（GET 时计算，不写入）+ 在写入边界（write seams）进行物化扫描。正在应用：
现在是 P240 阶段性的修复（对 `uen_claim_service` 的相关补充）：
已应用针对 P240 的 Rider（在 118 行进行 compute-only 读取）。现在正在将我的 b6/c11 行重写以符合 compute-only 合约，并添加 P240-rider 的 acceptance 行 (z3)：
现在 z3 —— P240 rider 验收行（过时索赔 GET 答案 200）：
**P241 模块全部通过 (37 行)。** 唯一的失败是 P240 baseline 的 44/147 pin —— 这是预期的 corpus family。正在进行同步重新 pin：
模块和基准测试全部通过。现在正在更新计划文档的 ADR，以反映实际落地的决策（P144 机制 + P240 骑行程序）：
计划的 ADR 现在已如实记录。首先对新代码进行快速卡点（控制拼写错误/代码检查），然后是语料库工作：
正在修复所有五个 lint 发现：
所有涉及的文件都已通过 Lint 检查。现在进行完整的快速检查：
针对 Optional-`first()` 的访问需要收窄 —— 修复这五个地方：
**mypy 0/0 + 3432/3432，模块 38/38 全部通过。** 现在进行阶段 D —— 后台启动完整的 `pytest`（corpus-pin 系列将显现），并编写 `repin` 脚本：
在 `pytest` 运行期间，让我研究一下 P240 的 repin 脚本，并找出所有需要移动的 pin 位点：
`repin` 模板非常清晰。让我来测量 `P240` 之后的实时 `pin` 表面：
让我检查一下 p133 中 covered-table 的 pin 形状以及实时测量的数值：
覆盖的计数实时为 40。让我获取 p240 repin 函数的精确代码（我之前的视图有乱码）：
显示只是乱码 —— 文件内容是有效的。正在写入 P241 repin 脚本：
Dry-run: 68 pins across the family (same scale as P240). Applying:
已移动 68 个 pin，验证结果安全。正在运行的 pytest 在 repin 之前收集了文件 —— 其 pin 系列失败是预期的统计（新类失败是可获取的数据）。在它运行的同时，让我读取一下 P240 的 bump 脚本：
P240 基调的算术逻辑很清晰：4242 + 38 = **4280**，徽章 **5682**。正在编写 P241 的更新：
有一个海报缺失 —— 让我来检查一下实际的文本：
之前的一对数据已经更新了统计数字——剩下的版本 token：
接下来是 Docker 健康检查常量：
现在是健康检查中合并的审计词汇假数据：
实测：46 个独立词，零合并。正在更新陈旧的注释：
接下来是 API 指南（3.99.46 PREPEND）以及 p207 指南头断言：
现在是 3.99.46 版本指南的 PREPEND：
指南已预置。正在测量 P215/P214 的 note 字节以用于 p207 窗口：
窗口扩展至 48000。正在更新 p207（docstring 测量 + window + P241 断言）：
现在进行 CHANGELOG 3.99.74：
p103 changelog 的 head pin 需要逐步进行 re-pin：
现在进行 CHANGELOG 3.99.74 条目。正在读取 3.99.73 的完整结构：
现在是 DEPLOYMENT.md —— §4 计数行、§7，以及 §13 阶梯：
已找到 §4 行。正在更新 counts 前缀 + 查找 §4 验证注释：
现在是 §13 ladder 的 v1.2.80 步骤（位于 v1.2.79 之上，最新的在前面）：
已部署。正在检查第一次 `pytest` 运行并清理 second-ring 文档表面：
README 中的 Database 行文本依然显示为“34 个领域表”——这是相同的 census 漂移类别。正在同步修正它：
第一次运行收集完成：76 个失败 / 4204 个通过 —— 均符合预期的 `pre-repin` 全量运行状况。正在收集数据以与已修复的类进行比对，并查找任何遗漏项：
所有 76 个已知的类别，已在磁盘上修复。正在完全修复后的代码树上启动第二次完整测试（真正的测量）：
在运行第二轮测试的同时——在最终的测试矩阵之前，后端 daemons 必须执行 `P241` 代码（这是避免过时 daemon 的经验教训）。现在正在重启它们：
守护进程未启动。正在排查：
Foreground start works — the daemonize detaches died. Retrying with a clean single invocation and same-call verification:
已在两个守护进程上验证 P241 代码（两个端口上来自新路由的输入 401）。正在检查 census：
两个数据库的 Census **45/150**。趁第二轮测试还有时间，我来编写工作日志中 Session 496 的条目：
重新调整（Repin）前需要 Fresh-boot 验证 —— 正在立即针对暂存的 scratch DB 进行验证 (p110 doctrine)：
在 **45/150** 处全新启动 CLEAN —— schema 文件已证实无误。正在运行 rls_smoke + env sweep + Docker self-test，同时 run 2 继续：
env sweep + Docker self-test green。rls_smoke 在 verify-email token 步骤失败（daemons 刚刚重启 — log channel）。正在检查：
日志中已有 token —— 冒烟测试的自动发现选错了日志。正在使用明确的日志路径重新运行：
**rls_smoke 17/17.** 正在等待运行 2 完成：
运行 2：18 个剩余 / 4262 个已通过。正在收集这 18 个以进行第二轮清理：
Docker 集群：测试锁定了常数作为源文本 + 初始化数据库文件需要重新定位。正在检查剩余四个模块的断言：
所有 18 个已映射。正在查找剩余的 `pin` 值，然后进行批量修复：
所有引脚已映射。正在应用剩余的补丁（测试源引脚 + initdb + SKILL §3）：
p141 的连贯性引脚源自我编辑过的 p110 消息 —— 正在同步更新它们：
truth-corpus 系列已全部通过 (44/44)。正在启动第三次完整测试——最终测量：
在运行第 3 次测试的同时，正在写入 `session_496.md`。正在检查 `session_494.md` 的结构：
现在是工作日志 Session 496 的内容：
这次编辑覆盖了 Session 494 的标题 —— 在其正文上方将其还原：
已恢复工作日志。正在检查第 3 次运行并准备截图脚本：
正在编写 P241 截图脚本（槽位 2859–2864）：
**pytest 4280/4280** —— 满怀诚意的测量结果。最后一关：在前台运行 e2e:full：
**e2e:full 86/86 (6.6m)** —— 第 40 次连续移动端导航在线验证，无 Tailwind v4 bug。完整矩阵已全绿。正在捕获会话截图：
全部六张截图：清晰、独特、且尺寸符合要求。现在是变更集和提交：
变更集已清理（75 个修改 + 15 个新增）。正在读取 wrapper 技能的 shim 附录以进行重新部署：
所有部分已映射完毕。先提交，再推送。正在检查 wrapper 的调用：
wrapper 已准备就绪。正在提交 P241 wave：
Committed `d1f0da1c`. Now the push — deploying the key and the paramiko shim:
Key parses. Deploying the paramiko shim (the Appendix A field-tested implementation):
试运行通过 — 远端位于 `7502a2ff`，可快进至 `d1f0da1c`。正在执行真实推送：
推送已完成 —— 包装器自身的 post-push 校验门禁确认 `refs/heads/main @ d1f0da1 == local HEAD`，部署密钥（deploy key）在重用后已被安全擦除（shredded）。最终状态检查：
P241 阶段已完成并推送。本次会话的交付内容总结如下：

**P241 = M07-deeper：唯一申报人破窗记录 (sole-filer break-glass record)** —— 这是四个审计报告中最后一个注册的 schema-rung 行，已完整落地并配备其专属的 ADR ([plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-17_P241.md)）。在做出任何更改之前，本次会话已对 P240 阶段进行了充分验证，随后以 TDD 优先（Red：30/6 → Green：38/38）落地了这一新阶段：

- **Schema v1.2.80** —— `core.filing_break_glass`（明确、7天窗口期、包含审计和运营人员评审的紧急授权）+ 组织范围内的 `SECURITY DEFINER` 清理器；两个实时数据库的统计总数 **45/150**，全新启动证明无误。
- **实时的 P144 发现**：只读 GET 事务即使在 `SECURITY DEFINER` 函数内部也会拒绝 DML —— 这引出了计算只读（compute-only-read）原则，并捕获/修复了 **P240 位置读取（position read）中潜在的 500 错误**（z3 验收行）。
- **支付接口 MFA 的解答为“是”**：两个 `gst_payment` 接口均拒绝无免无特权的操作员（`payment_mfa_required`）；针对评审/撤销的运营人员 Shell 程序，无 HTTP 攻击面。
- **完整矩阵测试通过 (Green)**：pytest **4280/4280** · vitest 1316 · ruff/mypy/tsc/eslint 0 · rls_smoke 17/17 · e2e **86/86**（第 40 次连续移动端导航验证，无 Tailwind v4 bug）。
- 已记录：session_496.md、worklog、CHANGELOG 3.99.74、API 指南 3.99.46、海报、屏幕截图 2859–2864。

以 `d1f0da1c` 提交并推送到 **main** 分支（已验证远程仓库，销毁了部署密钥）。所有四个报告的 schema-rung 注册现已 **清空 (empty)**。建议下一步：鉴于剩余注册项为空，下一阶段可能是一轮全新的独立审计，以重新对代码库进行基准测试（baseline）。
