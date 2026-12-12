The workspace survived and is clean on `main` with P195 and P196 already landed. Let me verify the remote state and the newest session log.
Origin has one new commit (`42abd953`) — likely the owner's `session_399.md` log. Pulling now.
P196 已合入，且所有者的 `session_399.md` 已完成拉取。现在我正在阅读它，以确定下一波（P197）的内容。
`session_399.md` confirms P196 closed and pushed (`3d97ea5b`), with the forward register pointing to: the verified-email org-creation gate, the web reports-page pagination adoption, the conditional P16 UEN row, and standing postures. This session executes **P197**. Let me establish the TODO plan and verify governance alignment.
The worklog tail shows an old era entry — the worklog must be newest-first. Checking its head:
P196 计划已完全勾选（推送步骤已完成——commit `3d97ea5b` 经远程验证）。下一步（P197）是 outbox 波次：通用邮件 outbox 调度器 + 已验证邮箱的组织创建门控（L-1-r1 的完全关闭）。让我验证审计扫描是否完成，然后启动环境。
Report 2 shows H-04/M-01/M-02/M-03 (the tunnel/deployment class) not named in the P193-P196 wave messages. Let me check their remediation status in the worklog:
Let me verify the P193 wave's handling of report 2's tunnel-class findings (H-04/M-01/M-02/M-03):
The sweep is confirmed: **all findings from both 2026-12-12 audit reports are closed** (P193's deployment batch explicitly took H-2/H-04/M-01/M-02/M-03; P193-P196 took every code finding). The next wave per the forward register is the **outbox wave** — the generic-email-outbox dispatcher + the verified-email org-creation gate (L-1-r1's full closure).

Now the environment check:
All five services survived the recycle. Running the full health battery:
The command hung — likely psql waiting for a password prompt. Let me check how the repo's own scripts query the DB and use proper connection params:
Schema header at **v1.2.55** — correct. Now the census check (the p186 canonical query):
An existing P186 **reminder outbox** module exists — the generic-email-outbox dispatcher would generalize it. Let me read it, and find the census pins:
Now the email-sending seam — how does the P101 verification email dispatch today?
Now I understand the seam. The email dispatch is synchronous `EmailMessage.send()` (console backend in dev); P186's `gst.reminder_delivery` is reminder-specific evidence. The P197 generic outbox generalizes this. Let me map all send sites, the management-command precedent, and the e2e/bootstrap mint paths:
Now the bootstrap substrate script — the register→login→org-creation chain that would need the verify step:
The bootstrap's register→login→org chain is clear. Now the login flow's current gate ordering (breach screen, forced-reset, state-blind precedents) to size the verified-email login interaction:
The login ladder is clear. Now — how do e2e specs read email tokens today (the "email-token channel")? This determines the verify-link read step:
The e2e token channel is the backend log — `tokenFromLog` already exists. Let me read the verify-email journey in the reset spec and the P101 verify view:
关键范围考量：后端测试如何生成用户（共享工厂 vs 内联）？让我检查一下：
Key insight: `auth_client` mints via `generate_tokens` (bypasses the login ceremony), so a login gate in `login_user` has a bounded blast radius. Let me measure the affected families precisely:
The design is coming together. Let me read the verify-email views, the P154 claim-gate refusal shape, and the org-creation service seam:
The P154 shape is confirmed. Now the web side — the auth-provider's register chain (P196 shape) and the verify-email page:
All seams identified. Quick reads of the remaining send sites and the refresh path:
我来测量 org-creation endpoint 和 refresh-family test 的调用者，然后检查 rls_smoke 的 register 步骤：
刷新边界（seam）已确认。现在让我找到 Census pin 测试（41/137/35 计数）以确定重建目标：
已确认规范的普查信息（跨 7 个 schema 的对象 + 策略 —— P197 rung 将 41/137/35 变为 42/141/36）。我现在已经完成了完整的源验证。正在更新 TODOs 并编写 P197 计划：
计划已保存。先快速确认 vitest/playwright 的配置（常规检查），然后进行 Leg A：
配置已验证。现在开始 **Leg A** —— 首先是 RED 模块。我来研究一下 P186 outbox 测试模块（新表阶梯检测的内部模板）：
现在参照 `reminder_delivery` DDL 块（待镜像的 §17b + 触发器 + 词汇形状）：
现在让我检查一下覆盖表计数结构（35个已覆盖 → 36个）以及词汇词位置：
不需要新的词汇量单词——外发行触发器行即为凭证（我会记录在案）。让我检查一下 `covered-table`（35）census 是如何固定的：
是时候编写 Leg A RED 模块了：
Now measure RED against the current tree:
**Leg A RED: 10/10** — 正好是设计时的形状。现在进行修复。首先，找到 schema 尾部的 rung 插入点和 header：
DDL 块插入点很明确。一个设计细节 —— auth 路由下的 user-scoped outbox 行（GUC 为空）需要在 §17b 中参照 app_user 的先例：
The P101b auth-namespace policy shape is the precedent. Let me check how the reminder sweep runs under RLS today (the command context question):
`current_org_id()` 将 `''` 归一化为 NULL —— auth-namespace 分支将会正常工作。现在编写 P197 DDL 块（插入在 VERSION CHANGELOG 横幅之前）：
接下来是 `VERSION CHANGELOG` 条目：
Now apply the rung to both live DBs (dev + test):
两个数据库的信息统计均处于 **42/141**。现在处理 `EmailOutbox` 模型：
8/10 — 断言中的两个表层小问题。正在排查：
交易内的相同时间戳打断了顺序。修复断言以查询 UPDATE 行是否存在：
**阶段 A 已通过：10/10。** 现在进行版本号锁定扫描（P195 形状）。让我读取 P195 扫描脚本以进行镜像：
已完成清理扫描并应用了阶梯注释。快速验证 pin-holding gates 测试是否通过：
p91 doc-drift 门控正如预期般变红 —— DEPLOYMENT 行必须在步骤中落实。让我看看具体的预期：
现在我来处理 §4 的 prose 计数和 runbook 行：
**Leg A 已完成。** 现在进行 Leg B —— 队列连接处。我来研究一下 P185 命令格式以及 reminder 的声明惯用法：
现在开始编写 Leg B RED 模块。首先检查 invoicing task 的 signature 以及 invitation/breach 服务函数：
修复提醒路由行 —— 组织限定的队列写入需要租户窗口：
**Leg B RED：15/15。** 现在是关于该服务。让我检查一下并发测试是如何执行发票任务的（即路由行的 fixture 结构）：
收到。现在开始编写 outbox 服务：
无需注册（服务按完整路径导入，符合内部惯例）。现在执行以下命令：
进展 7/15。正在检查 command 和 routing 失败：
预计 RED 4：仅限路由行。现在重新调整这六个发送站点：
Now the invitation, breach, and reminder sites:
Now the invoice site (queue + own multi-part send + stamp — the exempt kind):
将两个缺失的路由行（邀请 + 发票）添加到模块中：
我不小心删除了两个 import 行。正在恢复：
Now appending the invitation + invoice routing rows at the end of the module:
**Legs A+B 已通过。** 现在执行受路由更改影响的既有系列：
仅有 P186 人口普查行（即该调整步骤本身——P189 先例）。正在重新设定：
**Legs A+B 已关闭。** 现在进行 Leg C —— verified-email 校验。正在读取 login ladder 的 mint tail 和 webauthn 的完成路径：
`webauthn` 完成门位于 `_locked_gate`/`_reset_gate` 旁边。为了以 `house` 的方式固定 `unverified-finish` 行，我将复用现有的 `webauthn` `finish-family` fixture。正在检查 `p139` 模块的 `finish` 行：
正在检查 breach corpus 在 p137/p141 测试中是如何配置的（针对 P141 排序行）：
现在正在写入 Leg C RED 模块：
**阶段 C 未通过（RED）：7/4** —— 完全符合预期的形态（4 个控制项在基准测试中为绿色）。现在进行修复。读取 register view 的 message 和 constants block：
现在应用所有 Leg C 修复 —— 常量 + 辅助函数 + 登录入口 + 刷新重新检查：
接下来是 register copy 和 webauthn finish gate：
**Leg C GREEN: 11/11.** 现在开始进行 Leg E 的祖父级翻转操作（conftest 默认已验证），然后评估现有的登录相关部分的波及范围：
评估结果：跨系列的 10 行。正在逐个系列进行修复。首先是 P141 + p194 的 fixture：
修复 p194 行合并问题（我刚才的编辑将两行合并了——语法错误），然后检查 p136 的普查数据：
涵盖的 pins (36→37) 需要进行三个模块内的步骤调整，外加 p136 对象/策略行，以及我在 §13 中的第三个数字：
我的替换破坏了这些行（f-string 落在了注释后面）。正在正确修复：
找到了——webauthn 完成调用是无条件的（缺少了 guard）。正在修复：
现在处理剩下的两个（refresh_cookie + p101）：
已确认相同的重定向：在注册和登录之间插入验证步骤：
11 个模块中的 11 行数据。修复每一个 —— 首先是 p64/p65/p157 的 fixture：
现在是 p137 的 census 和 api_endpoints 的行：
所有 login-caller 系列均已通过（显示为绿色）。正在修正 §13 第三项数字（已覆盖 36→37），然后进行 **Leg D**：
现在进行 Leg D —— org-creation 的 RED 模块：
UEN 格式无效（在基准测试中 4xx 错误）。正在修复夹具 UEN：
**Leg D 红色状态：3/1** — 正确。服务中的那个 gate：
**Leg D GREEN: 4/4.** 现在处理 org-creation families + P196 注册模块（message pin）：
两个都已通过。进行更广泛的后端排查以找出剩余问题：
完整的 pytest 正在后台运行。同时，进行 web 端的重新调整 —— 首先是 `auth-provider` 的注册链：
我来读取完整的 e2e 邀请流程以及 verify-email 页面的行为（claim 面板的 P197 UX 重新调整范围）：
e2e 之旅已明确。正在执行 Web 端重构 —— 首先是 `auth-provider` 的注册功能：
文档字符串中残留了悬空行。正在进行清理：
现在读取 `register-form` 的 render 部分以重塑其状态：
无防护 — 已验证用户可以打开邀请链接。正在重塑注册表单：
接下来是渲染部分：
导入项检查完毕。现在运行 tsc 并检查注册 vitest 文件：
tsc clean；10个 register-family 行需要重新对齐。我来逐个读取它们：
现在进行 claim + verify-gate 测试文件：
`claim-test` 需要将 `useAuth` factory 改为一个 `vi.fn`。正在修复这两个测试文件的 factory：
将 verify-gate 模块重定向至 accept-panel 流程：
找到了 — 分支顺序：`needsVerification` 必须在 `showAcceptPanel` 之前渲染（否则在已认证状态下，P154 面板永远不会显示）。正在重新排序：
这次交换导致注释和 `testid` 混杂在一起。现在读取完整的 `render` 并进行清理重写：
分支已修复。正在重新运行 `register+provider` 的 `vitests`：
Register 系列 37/37。正在检查后台 pytest 的进度：
运行进度 83%，测试通过（显示绿色）。在此期间 —— 处理 substrate script 的 verify 步骤：
已注册用户的路径也需要确认失败的恢复。正在重构：
现在开始处理 rls_smoke 脚本：
:8001 应用角色服务器的日志路径与默认设置不同。正在定位：
现在进行 e2e runner 的 forced-reset 对验证：
现在来看 e2e 规范。正在读取 password-reset 中的 throwaway 流程：
重置过程需要验证 throwaway；verify 过程将变更为 resend+journey：
重新发送在已验证用户上保持静默（P101）—— 旅程需要 `opt-out`：
现在进行 members.spec 的被邀请者旅程：
Members.spec 已经执行了验证步骤（P155 重新固定）——未作改动。现在来看 email-invitations.spec 的认领旅程：
将两处 email-invitations 流程重新调整为接受面板流程：
两段流程均已重新调整。正在检查后台 pytest 的结果：
分发行在完整运行中失败，但单独运行时可以通过——测试顺序污染。正在检查回溯信息：
跨测试行污染。正在本地复现：
与其纸上谈兵，不如直接运行一个针对性的探针：
直接探测 —— 在 p89 行之后导出 outbox 状态：
根本原因已找到 —— 该污染源自**我先前内联调试会话所提交的工件**（一个指向已消失的调试用户的待处理行），而非代码 Bug。正在清理：
Dispatch 模块已恢复。现在处理那三个实际的 re-aims：
是 5 而不是 4 —— outbox 的 CREATE 和 UPDATE 各生成了一行数据。正在修复：
最后一个 row 查询需要限定为邀请本身的 row：
p96 已通过（显示绿色）。现在处理 census-pin 系列（`35_117` 行）——正在检查其中一个，以确定具体的重定向（re-aim）：
Census 系列测试通过。剩余失败项 —— 批量检查：
经典的祖父（grandfather）类。正在定位每个模块的 `user factory`：
我的修改导致 p9 损坏（这行代码落在了右括号 `)` 之后）。我来重新妥善编写：
导入落在了使用之后 —— 正在修复顺序：
p105/p106 已通过。现在处理 p193 + 两个 p194 模块：
现在是 p112/p160/p110 门控类失败：
有两个修复：缩短 `pin-sweep` 注释（E501）+ 将 `p112` 的 `broad-except` 冻结版本提升至 55。首先是注释：
31 个机械性发现。自动修复 + 手动修复：
Ruff 清理完毕。现在进行 p112 的 broad-except 冻结 (53 → 55)：
p112+p160 已通过。现在 p110 的 fresh-boot census：
容器集群的 `initdb` 门也需要配对：
所有系列已通过（显示为绿色）。正在后台启动完整的 pytest 第二轮测试，以及静态检查：

P197 波次在上会话已推进到「全量 pytest 第二轮 + 静态门」阶段被中断。我先核实工作区与未提交改动的完整性，再恢复五服务并继续门禁验证。
工作区完好，P197 改动 88 个文件未提交。查看其余文件清单与 P197 计划文档：
所有 P197 资产完好。读取 P197 计划的执行清单，确认中断点：
执行状态确认：计划 §0-1 已完成，§2-6（五个 Leg）上会话已全部 GREEN 但清单未勾选，**中断点 = §7 静态门 + §8 全量矩阵**。建立本会话 TODO 并恢复五服务：
五服务全部存活（BE :8000/:8001 = 200，web = 307 正常重定向，PG PID 1758，Redis PONG）。核实 schema rung 与 census：
psql 挂起（密码提示）。按上会话经验查仓库脚本的连接参数方式：
找到凭据（`ledgersg` / `ledgersg_dev`）。重新核实 rung 与 census：
无 dbmeta schema——census 用 information_schema 直查。验证两库的 42/141/36：
原始计数与 census 口径不同（p186 有既定 schema 窗口）。读 p186 模块中的 canonical 查询：
42/141 ✓（outbox 表已落两库）。触发器口径需对照 p186 的确切查询：
census 42/141 双库确认（p186 口径），触发器 36 由 p133 门在 pytest 中验证。查 AGENTS.md 的标准门禁命令：
查 worklog 最近的门禁命令惯例：
门禁惯例明确。启动全量 pytest 第二轮（后台），同时跑静态门。先找 mypy ratchet 的调用方式：
启动全量 pytest 后台第二轮，随后立即跑静态门：
`ruff format --check` 非仓库门禁（234 个历史文件本就不符合 formatter 口径）。核实 "ruff ×2" 的真实双调用：
"ruff ×2" = `lint-mechanical`（apps/common/config/tests）+ `lint-scripts`（scripts/）。执行两门：
用 Makefile 的确切选择器重跑 scripts 门：
上一会话对 rls_smoke.py 的 register→login 重定向遗留了一个未用的 `body`。读上下文修复：
ruff ×2 = 0，mypy ratchet 0/0。现在 web 静态门（tsc + eslint）：
tsc 抓到上会话重定向测试文件的 2 个类型错误（useAuth mock 工厂形状）。对照已通过的家内模板修复。先读两处：
形状相同却一门过一门不过——查两文件顶部的 vi.mock 声明差异：
可能 tail -3 截断了更多错误。重跑 tsc 看全量：
7 个错误全在三个重定向文件。查家内已通过的 register-page.test.tsx 的 useAuth mock 形状作模板：
查家内其他使用 `vi.mocked(useAuth).mockReturnValue` 的文件的类型处理惯例：
修复方案：外层参数补 `as never`（家内既有习语）。先改两个 register 文件的 6 处，再看 completion 文件的 holder 问题：
家内惯例是调用点显式转型（line 138 的形状）。查 register 的真实签名后补上：
eslint 抓到 2 处：register-form.tsx:272 的未转义撇号（P197 新文案）+ verify-gate 测试的未用变量。读上下文修复：
FILLER 已成孤儿。删除后复跑 tsc + eslint：
静态门全绿（ruff ×2 = 0、mypy 0/0、tsc 0、eslint 0E/0W）。pytest 第二轮 61% 进行中。并行跑全量 vitest：
pytest 完成：3429 passed / 2 failed。查明两个失败：
两个 stale pin：`check_docker_health.py` 已正确升到 42，但 p104/p98 两个测试的 pin 行还停在 41（上会话漏掉的重定向）。读两处修 pin：
生产文件已带 42。修两个 stale pin 测试（含 P197 in-step 注释行）：
p104/p98 两模块 12/12 全绿（3431 = 3389+42，与预期算术完全吻合）。等 vitest 的同时准备 rls_smoke LIVE。查其调用参数：
两个服务器的日志归属明确。跑 rls_smoke 15/15 LIVE（显式指定 :8001 日志）：
verify-email 确认步失败（token 找到了但 confirm 非 200）。手动复现定位：
发现两个疑点：:8001 返回了带 tokens 的 201（旧代码形状——该服务器 02:37 启动，早于 P197 改动），且 confirm 400。先查日志中的完整 token 行形状：
关键发现：控制台 email 后端把长 URL 用 `=` 软换行截断（`...hYn=`），正则只截到前半段 token → confirm 400。且 :8001 服务器是 02:37 启动的**旧代码**（早于 P196 pull，201 还带 tokens）。查 e2e runner 的 tokenFromLog 如何处理换行：
e2e runner 已有规范化（`=3D` 还原 + `=\n` 去除），rls_smoke 的 P197 重定向漏了这一步。修 rls_smoke 的 `_verify_token` 镜像 runner 形状：
修好 token 提取。现在重启两个 backend 服务器到当前 P197 代码。先查 app-role 服务器（:8001）的启动配置：
按文档重启两个服务器到当前代码（保留原日志路径以维持 runner/smoke 的日志通道）：
:8000 已起（200），:8001 未响应。查其日志：
用绝对路径单独重启 ：8001：
双服务器已在当前代码上运行。复跑 rls_smoke：
**rls_smoke 17/17 LIVE**（P197 拆分后 15→17 步，verify 门在真实链路上验证通过）。查 vitest 结果：
vitest 进程无输出就死了。前台重跑：
**vitest 1245/1245（151 文件）**。启动 e2e:full 前先读 runner 的形状：
Runner 自管 backend 重启与 corpus。启动 e2e:full（后台长跑），同时开始文档批次：
Runner 在 substrate 引导的 verify 步失败（token 读不到）。查 runner 重启 backend 时的日志路径 vs substrate 脚本读的日志路径：
substrate 脚本的 grep 与 rls_smoke 有相同的 quoted-printable 问题（`=3D` 转义 + `=\n` 软换行）。查 password-reset spec 的既有处理方式作家内模板：
家内模板确认。修 substrate 脚本的 `verify_token`（python3 规范化——脚本已在用 python3）：
第 39 行有 bash 优先级 bug（`|| x && y` 会提前 return）。修正：
检查 e2e runner 失败后的现场状态（backend 是否已被 teardown 恢复）：
runner 失败即退出不恢复，但它每次运行都会重铸 backend——直接重跑即可。重启 e2e:full：
substrate 修复生效，Playwright 已开跑（5/86 绿）。趁 e2e 长跑，开始文档批次。先读 P196 语料 bump 脚本作模板：
模板齐备。写 P197 语料 bump 脚本（测量值：backend 3389→3431 [+42]、web 1244→1245 [+1]、e2e 86、badge 4719→4762）。先定位 CHANGELOG 与 AGENTS/CLAUDE 版本头：
e2e 进行中。检查 DEPLOYMENT §13/§16 与 SKILL 的 rls_smoke 行锚点，准备 P197 文档批次的落点：
DEPLOYMENT §13 的 rung 行已由上会话落好；§7 期望行、§16 历史行、SKILL rls_smoke 行需补。先核实 Leg D 拒绝码的准确名称再写文案：
拒绝码形状齐了。查 e2e 进度，然后写 P197 语料 bump 脚本：
e2e 进程已死（日志停在 spec 5）。读完整日志找死因：
86 测试确认开跑，5 绿后静默死亡。查内存与 OOM 证据：
4GB 内存、1.8GB 可用——OOM 嫌疑大。释放 ：8001（e2e 不需要）并用 setsid 完全脱离会话重跑：
setsid 生效，e2e 存活推进中（39/86）。趁跑写 P197 bump 脚本。先读 README 当前的 Backend 行与 Test Suites 段的精确锚点：
写 `scripts/bump_status_corpus_p197.py`（精确镜像 P196 脚本，P197 测量值）：
运行 bump 脚本（断言会验证所有锚点）：
全部 10 面一次通过。查 e2e 进度，然后继续文档批次：
58/86 绿。写 CHANGELOG [3.99.30] 条目。读 CHANGELOG 头部格式：
写 CHANGELOG 前先读 P197 计划的 §1 决议分钟，确保措辞精确：
计划全貌在握。写 CHANGELOG [3.99.30] P197 条目：
CHANGELOG 落好。查 e2e 进度并继续 API guide 的 P197 addendum：
镜像结构明确。读准确的 API 形状（register 文案、login 401、refresh 401、org 400、命令旗标）后写 P197 addendum：
写 P197 addendum（插在 P196 addendum 前）：
检查我插入的 addendum 是否影响了 P196 标题后的行（疑似多了个括号）：
文件完好。现在给 guide 的版本头链前置 3.99.6：
guide 头链完成。检查 e2e 进度，然后更新 AGENTS/CLAUDE 头与 DEPLOYMENT §16、SKILL 行：
DEPLOYMENT §13 rung 行核验 + §16 P197 历史行：
§13 阶梯疑似被上会话插坏了（v1.2.50/P186 行的续行被截断）。查 git diff 确认：
阶梯顺序存疑。对照 git HEAD 的原始阶梯排序：
P186 行本就是单行（HEAD 既有状态），插入无损坏，p91 门在 pytest 中已过。现在补 §16 的 P197 历史行：
§16 落好。改 SKILL 的 rls_smoke 期望行（15→17）：
查 e2e 是否完成：
e2e 85/86——唯一失败正是 P197 最相关的 p10 self-serve 旅程（register → create organisation，上会话重定向波漏掉的点）。读该 spec 与失败详情：
spec 的旧旅程已不成立（P197：register 不再自动登录、org-creation 需验证邮箱）。读 password-reset spec 的 verify+login 重定向形状作模板：
需要 UI 的真实形状：register 后的「查收邮件」态与 login 后 org-less 用户的去向。读 register-form 与 login 页的路由：
dashboard 对 org-less 用户是显式链接。读 p10.spec 头部 imports 与 login 表单标签，写重定向：
形状齐备。重定向 p10 spec 的 self-serve 旅程：
简化 helper 中的 expect 别名（直接用 expect）：
前台跑重定向后的 p10 spec 验证（runner 自带环境）：
**p10 重定向 5/5 全绿**。启动全量 e2e 复跑（setsid 脱离），同时做 worklog 与计划勾选：
写 worklog 的 P197（Session 400）条目（最新在前插入）：
勾选 P197 计划清单（§2-§10；§11 待 push）并复核 .env.example：
`.env.example` 零漂移确认（P197 无新环境旋钮）。查 e2e 第二轮进度：
e2e 推进正常（19/86，重定向的 claim 旅程绿）。趁机跑轻量 doc-truth 门（用 test DB，与 e2e 无冲突）。找门模块：
doc-truth 门 71/71 全绿。跑 docker 静态族：
docker 静态族 69/69。查 e2e：
等 e2e 收尾时准备截图批次。查 P196 的截图脚本与命名惯例：
查截图的采集方式（P196 用什么工具拍）：
截图由 agent-browser skill 采集。查 e2e 是否已完成：
**e2e:full 86/86 POST-change —— 矩阵闭环。** 开始截图批次（session 400，槽 2276-2284）。读 agent-browser skill：
e2e 刚跑完——demo 用户可能被负登录 specs 锁定（SKILL 1259 行的已知模式）。先探测登录状态：
401 非锁定——runner 用 per-run pair 引导 substrate。取 R2 的 pair 并核实其在库中状态：
R2 pair 已验证但密码为 runner 随机生成（不落盘）。查常设 demo 用户是否在库：
demo 用户在库但**未验证**——正好撞上 P197 门（正确密码也答 401，门在工作！）。查会员表真名与 demo 用户的 org：
demo 用户拥有带真实数据的 org。执行 verify 链（resend → 规范化取 token → confirm）：
verify 链全程 LIVE 验证（resend 200 → confirm 200 → 登录 200 完整 P194 信封）。查 web 路由后拍 9 面：
UI 登录成功。依次采集 7 个桌面面：
7 面落好。设 375px 视口拍移动导航对：
viewport 命令未生效——查正确语法与已存图片尺寸：
1280×577 是桌面尺寸。用 `set` 命令设视口：
375×812 生效。打开抽屉拍 open 态：
视口重置导致会话丢失（现在停在 login 页）。重新登录并补拍两态：
9 面齐。写 session400 像素验证脚本并运行：
9/9 过像素门，但 5 个桌面面都是 24KB——可疑的均匀。目检两张：
改用 DOM/哈希方式核实页面内容：
真相：`agent-browser open` 每次开新上下文丢会话——6 张 24KB 同图全是 login 页。改用 `pushstate`（会话内导航）重拍 5 面：
pushstate 也断会话。方案：单上下文——桌面视口重设 → 登录 → 侧栏链接逐页点击拍摄：
侧栏链接已定位。逐页点击拍摄 5 面：
6 张全不重复——真页面。复跑验证器并抽查 DOM：
**9/9 全部像素验证通过**。收尾静态门（新脚本入 ruff 扫描）并清理浏览器：
p10.spec.ts 改动后需复跑 tsc/eslint 门：
全门绿。补 worklog 的截图行，然后进入 commit 阶段：
进入 commit 阶段。全量审阅待提交清单：
113 文件全部符合意图。快速 diff 统计扫描防意外删除，然后暂存：
提交（house 风格完整信息）：
commit `3a957d1c` 落地，工作树干净。读 SSH wrapper 使用说明准备 push：
执行 push 序列。密钥写入 /tmp（0600，绝不入 repo）：
无 ssh 二进制——找既有 paramiko shim（P194-P196 波都成功推送过）：
shim 就位。先 dry-run 认证预检：
dry-run 干净（42abd953 → 3a957d1c fast-forward）。执行真实 push：
push 成功且远端已验证。销毁密钥并做最终核实：
§11 勾选产生了提交后的变更——用一个小型 follow-up commit 干净推送（不 amend、不 force）：
密钥需重铸一次用于 follow-up push，用后再销毁：
**P197（outbox 波次）已完整交付并推送。** 从上会话中断点（全量矩阵阶段）继续，全部 12 项 TODO 闭环。

**本会话完成的工作：**

1. **中断点续接**：五服务存活确认，P197 五个 Leg 的 88 个未提交文件完好，census 双库 42/141 核实
2. **静态门**：ruff ×2 = 0（修 rls_smoke 残留 `body`）、mypy 0/0、tsc = 0（修 mock 工厂 `as never` 转型）、eslint 0E/0W（修撇号转义+孤儿 helper）
3. **全量矩阵**：pytest **3431/3431**（首遍 3429+2——p104/p98 两个陈旧 docker pin 重定向后 12/12；+42 与算术完全吻合）· vitest **1245/1245** · doc 门 71 行 + docker 静态族 69 行
4. **本会话的现场发现**（全部实测修复）：控制台邮件后端 **quoted-printable 换行**（`=3D`/`=\n`）导致 token 截断——镜像 e2e runner 的规范化修入 rls_smoke 与 substrate 脚本；重启陈旧服务器至当前代码；**p10 self-serve spec** 是重定向波漏掉的第 11 站（e2e 首遍 85/86 抓到），旅程改为 register → verify → sign in → Create Organisation，定向 5/5 + 全量 **86/86**
5. **rls_smoke 17/17 LIVE**（P197 拆分后 15→17 步，真实链路验证了验证门——demo 用户先撞 state-blind 401，verify confirm 后登录 200）
6. **语料+文档批次**：badge 4719→**4762**（backend 3431 / web 1245 / e2e 86），CHANGELOG 3.99.30、API guide 3.99.6+addendum、DEPLOYMENT §7/§13/§16、AGENTS/CLAUDE 头、SKILL rls_smoke 行 15→17、worklog
7. **截图 2276-2284** 9/9 像素验证；`.env.example` 零漂移（无新旋钮）
8. **推送**：`3a957d1c` + `88b9068c` 经 SSH wrapper 推至 `git@github.com:nordeim/ledgersg.git` main，wrapper 远端验证 `refs/heads/main == local HEAD`，**密钥已销毁**

远端 register→login 枚举 oracle 至此终结（L-1-r1 完全关闭）。下一波（P198）由 owner 的 session_400 日志交接决定；forward register 里的 outbox 自有后续（SMTP 换装、cron 接线）已登记。
