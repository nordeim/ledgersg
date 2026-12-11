我从上一会话的交接点继续（session 380 已交付 P184 并推送 `d1d458b9`；本会话为全新沙箱）。首先克隆仓库。
`git clone` 完成，HEAD 在 `c6f6a056`（session 380 的属主日志提交，位于已推送的 P184 之上），工作树干净。核对 worklog 头与两份 2026-12-11 审计报告的登记表：前向登记头为 **M-02+M-03**（轮换/reseal 补全 + 仪式序列化）。
巡检沙箱：这是一次全层级回收 —— `pg/`、venv、node_modules、Redis 构建全部丢失（连 PG 集群数据都没了）。四条腿并行起建：setup_pg_z.sh（全新 initdb 集群）+ venv + web/chromium-1208 + Redis 源码构建。
数据库就绪：角色 ledgersg + ledgersg_app 建好，两个库（ledgersg_dev / test_ledgersg_dev）加载 v1.2.49 schema，census 39/129 验证通过，box13 双列在位；ledgersg_app 的 dev-parity 密码按 §0 约定 2 恢复。后端 :8000 起服，canonical substrate 通过 API 引导（登录 200）；web :3000 起服 307。
规定基线复核批：静态家族 240 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #157 17/17 —— 无 TailwindCSS v4 bug；vitest/playwright 配置复核（floor 不动，本轮纯后端）。
第一轮全量 pytest 抓到基线漂移：P184 的 bump 脚本漏掉了 PAD 的 Test Breakdown 表 —— AGENTS/PAD 还带着 Backend 3094 / Total 4,268，而 manifest 是 3106/4426。`test_pad_metric_truth_p159`（P159 建的探测器）如实报警。两行重钉到 3106/4,426，第二轮全量 3106/3106 绿。修复进 p185 bump 脚本：脚本从此同时owning Test-Coverage 和 Test-Breakdown 两对表面（该漏类在脚本层关闭）。
寄存器头源码级确认：M-03 —— `begin_enrollment`（TOTP）无锁无原子块地跑 live-read → revoke-pending → create；`_mint_challenge`（WebAuthn）同样无锁地跑 supersede → mint；DDL 遍历确认 `core.webauthn_challenge` 根本没有 live-row 部分唯一索引。M-02 —— 全树不存在任何批量 reseal 命令（apps/core/management/ 目录都不存在）；§12.9 runbook 的"设备随用户重验证惰性重封"句就是轮换的全部"完成"故事 —— 对休眠用户永不完成，unset PREVIOUS 即砖。
撰写并保存 P185 整改计划 docs/REMEDIATION_PLAN_2026-12-11_P185.md（按创建日命名；分类纪要先于代码）：用户行 FOR UPDATE + 单原子块 + DDL 兜底索引 + 类型化冲突拒绝；reseal 命令 dry-run 默认/有界/可续/写前验证/绝不记录秘密。
TDD RED：写 test_mfa_ceremony_serialization_p185.py（12 行：2 超越可观测 + 2 类型化冲突 + 4 reseal + 2 源码门 + 2 happy）。RED 证据落定：**7 败 / 5 过**（唯一违反 DID NOT RAISE——索引不存在；命令文件不存在；源码序门找不到锁）。
Leg A（schema rung v1.2.50，INDEX-ONLY）：设计即遇活教训 —— `WHERE expires_at > NOW()` 被 PG 拒绝（索引谓词必须 IMMUTABLE）。更优解：supersede 改为消费全部未消费的同 kind 行（过期未消费的行本来就是死行——TTL 是它自己的生命周期），谓词只剩 `consumed_at IS NULL`。两库 CREATE UNIQUE INDEX IF NOT EXISTS 落位；p185 repin 脚本重钉 102 tokens / 34 文件，--check 过。
Leg B（M-03 服务锁）：`begin_enrollment` 整个 read/revoke/create 序列包进一个 atomic 块，AppUser 行 FOR UPDATE 打头；`_mint_challenge` 同型（四个 begin 调用方经由单一 seam 全覆盖）；两侧 IntegrityError 各自类型化为 `mfa_enrolment_conflict` / `webauthn_challenge_conflict`。Leg C（M-02）：apps/core/management/commands/mfa_reseal_devices.py —— dry-run 默认、--batch-size/--sleep 有界、逐行提交可续、写前 PRIMARY 往返验证、失败行按 id 报告且命令非零退出、零秘密日志。§12.9 runbook 轮换段围绕命令重写。
GREEN：模块 12/12。第一轮全量抓到我自己引入的三类小错：lint 门（`_VE` 别名 + 测试模块 4 个未用导入 + F841/N801 上下文管理器形状——全部修掉，裸门回零）；p158 RS-AT 字面串接正则被我在 rung 注释里写的 `audit 2's` 撇号撞坏（该测试用相邻 SQL 字面拼接枚举描述串——注释里的撇号成了字面边界）——改写措辞后 13/13 回绿。第二轮全量 **3118/3118**，第三、四轮连测 **3118 ×2**（3106 + 12）。
门证明矩阵（全部实测）：ruff ×3 零 · mypy ratchet 0/0 · env 扫描零漂移 · rls_smoke 13/13（app-role :8001，§7a 约定，跑完即关）· vitest **1234/1234**（先停 web dev server 防 OOM，tsc 0 / eslint 0E[3 个既有警告]，跑完重启 web）· mobile-nav 裁决 #158 变更后 17/17（无 TailwindCSS v4 bug）· e2e:full 86/86。
语料库升级：bump_status_corpus_p185.py 跑过 9 个状态面（backend 3106→**3118**，badge 4426→**4438**；README 的 expected-output 注释行由 corpus 门抓到后补钉）。文档批次：DEPLOYMENT §12.9 重写 + §13 v1.2.50 梯级行（含重复残留恢复说明）+ §16 P185 行 · API 指南版本保持 3.98.0 + P185 无契约变更附录 · CHANGELOG 3.99.18。
截图：`node scripts/capture-screenshots-session.js 381` —— 脚本按会话号推导槽位 **2152–2159**（640 + (381−192)×8）。8/8 像素校验通过。
worklog 顶部新增 Session 380 / P185 条目；本 session_381.md 记录如上。计划的 TODO 复选框全部勾选；最终门复核后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 381 / P185 — 仪式序列化 + reseal 补全（M-02+M-03，登记表头）

**任务链执行：** 全层级回收后重建（重克隆到 `c6f6a056` + 全新 PG 集群 + 四腿并行 + substrate 引导）；规定基线复核批全绿之外，第一轮全量 pytest 抓到 P184 bump 漏掉的 PAD Test-Breakdown 漂移（P159 探测器如实报警，重钉修复并在 p185 脚本层关闭该漏类）；M-02+M-03 源码级确认。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P185.md`，分类纪要先行）：** 每个 begin 路径以 AppUser 行 FOR UPDATE + 单一 atomic 块串行化（P146 每设备锁 doctrine 上提到用户行）；supersede 消费全部未消费同 kind 行（谓词 IMMUTABLE 的活教训）；schema rung v1.2.50 INDEX-ONLY（`uq_webauthn_challenge_live_kind`，census 39/129/34 原样）；类型化 `mfa_enrolment_conflict` / `webauthn_challenge_conflict`；新增 `mfa_reseal_devices` 批量命令补全密钥轮换生命周期（§12.9 runbook 围绕它重写）。无 API 契约变更（3.98.0 原样）。TDD：p185 模块 12 行，RED 7/5 起步，GREEN 12/12。

**验证：** pytest **3118/3118 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #158，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2152–2159）· env 扫描零漂移 · 语料库徽章 4438。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** M-05（提醒发件箱 outbox），其后 M-06 4dp 汇总舍入、M-07 有界语料读取、M-08 F8 留存资产表。
