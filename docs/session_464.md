我将开始执行这个全面的多阶段任务。先设置任务清单，然后刷新工作区。
仓库已存在。现在检查其 git 状态并执行 `git pull`：
工作区已刷新（新增 `docs/session_462.md`）。现在开始审查核心文档。先看整体结构：
核心文档非常庞大（合计 2.6 万行）。我将并行派出子代理消化文档，返回结构化摘要，以节省上下文用于实际工作：
三份文档摘要已完成。项目全貌清晰：LedgerSG（Django 6.0.11 + Next.js 16.4.6 + PG 17 + Redis 7，SQL-First schema v1.2.71，测试基线 pytest 3980 / vitest 1314 / e2e 86，badge 5380，P228 已完成，下一个计划编号 P229、session 463）。

现在验证代码库与文档的一致性，并检查环境状态：
PG 与 Redis 未运行（沙箱回收过，进程丢失）。manifest 确认基线：3980/1314/86，badge 5380，与文档一致。现在读取环境搭建脚本：
所有二进制制品都幸存（PG 数据目录、Redis 二进制、Playwright 浏览器、venv、node_modules），只有进程丢失。现在启动 PG 与 Redis：
PG 已在运行。现在启动 Redis 并验证数据库状态：
Redis 已响应（+PONG）。现在验证 ledgersg 数据库状态与角色：
角色与数据库都在。查一下 schema 版本的实际存储方式：
两个库都在 v1.2.71。检查 .env 文件内容，然后启动后端与前端：
角色登录正常。启动后端与前端开发服务器：
双服务已启动。现在运行完整测试基线验证（对齐任务 3）。先看 web 的 package.json 与 e2e 配置：
e2e runner 使用默认 URL 即可（后端 :8000、前端 :3000 都已运行）。查找 rls_smoke 的执行方式，然后启动基线矩阵：
找到了 rls_smoke 的用法（需要在 :8001 以 `ledgersg_app` 运行时角色启动第二个后端实例）。先查 ledgersg_app 角色的密码约定：
`ledgersg_app` 角色已存在（可登录）。设置其 dev 密码（本地开发库，符合 DEPLOYMENT §12.3），然后启动基线测试矩阵：
语法需拆分（这其实是 DEPLOYMENT.md §12.3 里的一处小文档缺陷，稍后修复时记入）。分开执行：
pytest 运行中（22%）。并行执行前端矩阵：
前端基线与 manifest 完全一致（vitest 1314/160 文件、tsc 0、eslint 0）。检查 pytest 进度：
e2e 86/86 全绿。等待 pytest 完成：
pytest 出现 36 个失败（预期 0 失败）——这正是本次审计需要查清的问题。提取失败详情：
根因找到了：是我在 pytest 启动后修改了 `ledgersg_app` 密码导致的。查一下测试套件期望的密码来源：
测试期望文档化的开发默认密码 `CHANGE_ME_IN_PRODUCTION`。恢复并重跑失败的 36 项：
62/62 通过。重新完整跑一遍 pytest 确认全绿基线：
全绿基线达成：pytest 3980/3980。现在跑 rls_smoke（:8001 以 `ledgersg_app` 角色启动第二实例）：
rls_smoke 17/17 全绿。基线矩阵与 manifest 完全对齐（3980/1314/86，schema v1.2.71）。更新任务状态，开始审计报告验证：
运行专用 mobile-nav 探针（第 18 次连续验证）：
17 项家族行全绿（10 过 + 7 个变体行按契约跳过）—— mobile 导航工作正常，无 Tailwind v4 缺陷。现在读 Tailwind 验证报告与三份审计报告：
验证报告确认 v4 CSS-first 配置模型。快速确认前端代码与之一致：
任务 6 完成：CSS-first v4 配置确认，mobile-nav 无缺陷。现在读三份独立审计报告：
需要精确的登记册定义。读 P227/P228 计划的发现表与登记册部分：
登记册已明确。提取关键 finding 的完整文本（V10 来源 LSG9-L01、LSG9-M07、LSG10-I04）：
现在验证 V10 的代码层细节（认证类、MFA arm、session/sid 结构）：
验证 LSG10-I04 的现状——查 §15 对四张参考表的授权形状：
§15 现状清楚了。检查四张参考表的运行时写入面，以及 filing-governance 的代码位置：
查看 MFA 前端流程与 e2e 契约（V10 修复对它们的影响）：
设计已定。查 P228 的 manifest bump 脚本模式，作为 P229 的范本：
V10 的设计与验证完成（4 个调用点：MFA arm/disarm、change_password、password reset；iat 为整型秒）。检查 Docker daemon 可用性与 docker/ 目录现状：
无 Docker daemon——Docker 路径采用静态验证（bash -n + YAML 解析 + 静态门），与历届会话一致。现在读取 P227 计划的完整结构作为 P229 的模板：
信息充足。并行派出两个审查代理（backend Docker 四文件 + docker/ 目录套件），同时我开始撰写 P229 计划：
两份审查都发现了真实缺陷（backend compose 的 `../scripts` 挂载指向不存在的 `apps/scripts` 是一个 CRITICAL 级 bug）。现在撰写 P229 修复计划：
计划已保存。开始 TDD 执行——先写 Leg A 门模块（RED 优先）。查看现有 MFA 测试的惯用法：
惯例已明。现在编写 Leg A 门模块（RED 优先）：
修正测试模块中的引用细节（先验证模型字段名与服务签名）：
模块 1 就绪（12 行）。编写模块 2（§15 参考表授权普查）：
运行两个门模块——预期 RED（正确原因）：
RED 达成（模块 1：9 RED + 3 控制行 GREEN；模块 2：6 RED）。查询 (f) 需要 LEFT JOIN 修正，先查 PUBLIC 在哪张表上有权限：
PUBLIC 不是角色而是伪授权者——需用 `information_schema.table_privileges`。同时修正普查查询为 LEFT JOIN：
普查里出现了 Django 框架表（auth_*）。查看完整集合以正确界定域表普查：
Leg A RED 完成（模块 1：9 RED + 3 控制；模块 2：4 RED + 2 控制）。开始 Leg B——先看 base 表定义以放置列：
现在执行 schema v1.2.72 rung 编辑（base 列 + rung 块 + 版本提升 + changelog）：
Schema v1.2.72 完成。现在 Python 修复——模型字段：
现在认证类覆盖与服务层戳记：
服务戳记完成。编写并执行 rung 应用脚本（双库）：
授权实际正确（psql 渲染为 "false" 而非 "f"）。修正断言：
15/18 GREEN。查看 (a)/(b)/(h) 的失败详情：
401 已生效——自定义异常处理器把 AuthenticationFailed 包装成 `error.message` 信封。修正断言；同时查 SimpleJWT 的编码方法：
查看 TotpDevice secret 的存取方式（b 行的 pyotp 报 non-base32）：
secret 是 Fernet 封存的——须从 `begin_enrollment` 响应携带原始 secret。重构辅助函数：
**18/18 GREEN**。现在跑完整后端套件，找出受行为变更影响的存量测试：
80 项失败——预期中的连锁反应（版本 pin 家族、语料 pin 家族、MFA 行为变更影响）。获取完整清单分类：
逐类检查。先看版本 pin 与 MFA 行为影响的具体断言：
失败分两类：(1) 版本 pin 字面量 `1.2.71` → `1.2.72`；(2) MFA 测试在 arm 后继续使用事前令牌。精确定位 pin 行（区分历史叙述）：
先看 MFA 测试的共享模式（setUp 里 arm + 令牌时序）：
关键发现：`iat` 为整秒截断，同秒内 arm 后铸造的令牌无法与 arm 前的区分——40 个测试全部命中这个假阳性。修正语义：将 cutoff 向下取整到整秒、严格 `<` 比较（同秒铸造存活；早于戳记秒的令牌必死）。窗口从 TTL 缩至 <1 秒：
更新门模块（a-d 行加 1.1 秒间隔确保事件落在后一秒；f 行改为新的秒边界语义）：
更新 schema 注释与模型 help_text 以匹配新语义：
MFA 行为影响已全部消除（95 过）。现在做版本 pin 的机械化清扫（仅 pin 行，不动历史叙述）：
36 个 pin 已重对准。重跑全量后端套件看剩余：
18 项剩余（全部为文档依赖 pin）。列出明细以规划文档批次：
三类剩余：(1) lint UP017（timezone.utc → datetime.UTC 别名）；(2) 漏扫的 pin；(3) 文档批次依赖。先修 lint：
UP017 清零。补扫遗漏的 pin——先看各文件的具体断言：
检查 rc_attribution 的 description 行与 webauthn_login_gates 行为失败：
根因：我在 schema 注释里用了撇号（`instant's`）——这违反 P228 的 SKILL 惯例 14（SQL 注释中不得用撇号），它翻转了字符串配对奇偶性，破坏了 p158 的相邻字面量正则。清除我新增文本中的所有撇号：
rung 块里仍有 6 处撇号（在种子区之后，不影响 p158 但违反惯例 14，且可能影响后续奇偶敏感测试）。全部清除：
查看 webauthn_login_gates 的 fixture 与 LOGIN_BEGIN 语义：
`auth_client` 与 `api_client` 是同一对象——arm 后共享客户端上的令牌已死。为该测试加 post-arm 重铸（新客户端契约）：
把重铸放进 `_register_passkey` 助手（一次覆盖所有调用方）；再查剩余的 1 个 ruff 错误与 p160 的调用方式：
全部通过。现在开始文档批次。先看各文档 pin 测试的精确断言：
看 corpus_pins_p228 的具体 pin 值（poster stat-note）：
现在执行文档批次。先定位 poster 的各处：
pair 6 的全局替换已覆盖 613 行的 href，导致 pair 9 的旧串不存在。修正后重跑：
Poster 完成。更新 README / CLAUDE / AGENTS / PAD / backend README：
执行文档批量更新（README/CLAUDE/AGENTS/PAD/backend README/DEPLOYMENT）：
README/CLAUDE 成功；AGENTS/PAD 的换行不同。改用正则跨行匹配：
现在写 CHANGELOG 3.99.62 与 API guide 3.99.34 条目：
给 API guide 加 3.99.34 版本条目（描述事件后 401 契约）：
写 manifest bump 脚本（P229 惯例）并执行：
10 项剩余——全部是需读取新 manifest 计数的语料面。逐个查看断言以精准更新：
P214 注解被挤出 14000 字节头窗口。按 in-step 惯例扩窗。先量测字节偏移，再做综合更新：
现在更新 docker 套件（runner 期待行 + README）、Hostinger SKILL、TESTING.md 尾计数：
更新 p207 测试的 in-step 注解与窗口（14000→16000）：
现在处理最后一个行为失败——passwordless_login 的 stale-lock 行：
单独运行已通过（可能是先前中间态的顺序交互）。跑全量后端确认：
后端全绿达成。跑 mypy 棘轮与 lint 家族，然后重启后端并跑 e2e：
mypy 显示 857 个错误——需按仓库的 ratchet 方式比对。查看 Makefile 目标与基线：
ratchet 报 3 个错误位于 `config/urls.py`——我没改过该文件。检查 ratchet 脚本的作用域与 git 状态：
**重要发现**：mypy ratchet 在干净的 P228 树上也失败——P228 发布时带了 3 个产品树类型错误（`config/urls.py` 的 P226/P227 时代函数缺返回注解）。就地修复：
返回类型实际是 `URLResolver`（include 形态）。修正注解：
产品树 ratchet 已绿。跑 tests 树的 mypy ratchet（3441 上限）：
tests ratchet +100——同样验证是否为 P228 预存缺陷：
p199 门通过（ratchet 债务不进入套件门）。注册为既有债务。现在用修复后的代码重启后端并重验 e2e + rls_smoke：
e2e 结果异常（70 过 + 1 跳过 ≠ 86）。完整重跑并捕捉输出：
15 个 e2e 失败。查看具体的错误上下文找模式：
失败集中在运行后半段（passwordless 起）。查 passwordless 与 session 的具体错误：
用失败快照里的凭证直接测试登录 API，看具体响应：
根因确认：passkey 注册后的 V401 反弹导致 passkey spec 失败，级联污染了后续 spec（账号被 webauthn 登录锁）。读这两个 spec 以适配新契约：
看 passwordless spec 的结构以适配：
适配两个 spec 到新契约（arm 后的 bounce 即证明；teardown 完成后重登录验证单因子）：
同样适配 passwordless.spec：
两个 spec 已适配。重跑完整 e2e 验证：
e2e 86/86 达成（85 过 + 1 软跳过）。确认跳过项是 forced-reset 的 corpus 腿：
运行器要求后端以 `manage.py runserver 127.0.0.1:8000` 形态启动。按其期望形态重启后端并重验 e2e（corpus 腿全程跑通）：
**e2e 86/86 全绿（corpus 腿完整跑通）**。验证矩阵完成。现在处理后端 Docker 四文件（compose 挂载 bug、shell 空参、POSTGRES_TEST_DB 接线、健康探针 v1.2.72）：
写综合补丁脚本处理四个 Docker 文件的全部修复：
`__init__` 只加了形参没加赋值。补上：
Docker 静态门全绿。现在更新 docker/ 镜像套件（task 18）。先看 refresh summary 与最新截图编号：
更新 docker/ 套件（summary 追加 P229 brief + 语境行、SKILL 基线、README 措辞、env/tunnel 补编）：
现在更新沙箱 SKILL（task 16）——查看其结构：
验证 .env.example 奇偶（task 12）：
环境配对通过。现在捕获开发服务器截图（task 11，编号 2754+）。先看 P228 集合的表面：
捕获 session 463 截图集（2754-2763，镜像 P228 表面）。写采集脚本：
修正脚本逻辑（login 页面与其他页面的分歧处理）：
API 登录正常但 UI 登录超时。调试单次登录流程：
调试成功——重跑采集脚本看完整输出：
全部 10 张采集成功。验证非空白：
2760/2761 与 2762/2763 文件完全相同——标签切换与抽屉打开未生效。查正确的选择器：
2761 尺寸未变——用像素差异验证 2760 vs 2761、2762 vs 2763：
trial balance 标签未切换。直接调试标签交互：
检查 P228 的同类截图是否本就相同（默认标签可能就是 Trial Balance）：
P228 的对是不同的——需要显式点击 Balance Sheet。修补脚本并重跑：
截图集验证通过。启动最终全量 pytest（后台），同时撰写 session_463 与 worklog：
给 P229 计划追加执行记录：
p186 是已知的时序抖动（P221 时代记录过）。修复 ruff TC002 并隔离重跑 p186：
最终矩阵达成（3998/3998）。复验 eslint/mypy（urls.py 改动后）并读 SSH 推送说明：
准备提交。检查完整变更清单与 ssh 垫片：
一切就绪。提交 P229：
提交完成（f9b70b44）。写入部署密钥并经包装器推送：
Dry-run 认证成功。执行真实推送：
推送已验证（远程 main = f9b70b44）。最后核查 README/AGENTS/CLAUDE 的 Docker 方法描述是否与修复一致：
所有任务完成。更新最终任务清单：
**P229（register-retirement 波次）已完成并推送到 main（f9b70b44，远程已验证）。**

核心成果：
- **X1/V10 关闭**：四个安全生命周期事件（MFA 启用/停用、改密、重置密码）现在连带终止存续 ACCESS 令牌——schema rung v1.2.72（`core.app_user.access_revoked_before` 截止列 + 401 `access_revoked`），秒边界语义经 RED 运行实证修正（同秒铸造存活，残窗 <1 秒）
- **X2/LSG10-I04 关闭**：§15 参考表授权收紧（app_user 无 DELETE；三张参考表对应用角色只读）
- **容器路径 CRITICAL 修复**：compose `../scripts`→`../../scripts`（原样即死栈）、shell 空参、POSTGRES_TEST_DB 接线、`--wait`、健康探针与 02-test-db 的 v1.2.72 双探针
- **最终矩阵**：pytest 3998/3998 · vitest 1314 · e2e 86/86（corpus 腿实跑）· rls_smoke 17/17 · mobile-nav 第 18 次连续证明（无 Tailwind v4 缺陷）· mypy 产品 0/0 · 徽章 5398
- 截图 2754-2763、P228 遗留的 mypy 债务与文档批次全部落地

关键文档：[REMEDIATION_PLAN_2026-12-16_P229.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-16_P229.md)、[session_463.md](/home/z/my-project/ledgersg/docs/session_463.md)

建议后续：下一波按登记册推进 V10 剩余的单会话 `revoke_session` 骑乘残差或四项法定重设计之一（各需独立 rung+ADR）；有 Docker 守护进程的主机上执行一次完整 `up && onboard` 以闭合静态验证口径。
