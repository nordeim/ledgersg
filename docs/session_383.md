我从上一会话的交接点继续（session 382 已记录 P185 交付并推送 `6b7998c6`；本次会话为同一沙箱的延续）。首先 `git pull`。
拉取 `78368d06`（携带 `docs/session_382.md` 的属主日志提交），工作树干净。核对 worklog 头与登记表：前向登记头为 **M-05**（提醒重试不幂等）。
巡检沙箱：**首次全量幸存** —— PG 17（两个库都在 v1.2.50 rung，p185 索引在位）、Redis PONG、venv、node_modules、两个 dev server（:8000 登录 200、:3000 返回 307）全部存活。零重建：探测（pg_isready → PONG → 登录 200 → 307）即完成确认。SKILL 的 §1 full-survival 注记补上 P186 形态。
规定基线复核批：静态家族 249 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #159 17/17 —— 无 TailwindCSS v4 bug；全量 pytest 基线 **3118/3118**。vitest/playwright 配置复核（floor 不动，本轮纯后端）。
M-05 源码级确认：`filing_reminder_service.send_filing_due_reminders` 的 docstring 自己写着"the dedup is the DAY, not a stored stamp"（P176 无状态教义，对其缺口是诚实的）；`_deliver_reminder` 发信时全树没有任何投递记录表。审计的修复文本给出精确形状：`(return_id, milestone_day, recipient)` 唯一投递证据行 + org A 成功、org B 失败、重试、并发四类测试。
撰写并保存 P186 整改计划 `docs/REMEDIATION_PLAN_2026-12-11_P186.md`（分类纪要先于代码）：claim-first → send → stamp `sent_at`；15 分钟租约回收崩溃 worker；已 stamp 的行永不重领；里程碑键是集合成员（14/3/-1）而非日历日；org-A/org-B 半失败隔离；备选方案（通用邮件 outbox 派发器、写后记录、按到期日键）逐条纪要否决。这将是 **P139 以来第一张新表**：census 39/129/34 → 40/133/35。
TDD RED：写 `test_reminder_outbox_p186.py`（12 行：2 幂等 + 2 半失败 + 2 claim 语义 + 2 证据 + 2 schema + 2 回归）。RED 落定：**11 败 / 1 过**（未配置 filing-capable 成员的回归行在基线就通过 —— 既有静默形态）。
Leg A（schema rung v1.2.51，ADDITIVE-ONLY）：§P186 块按 P104 文件尾约定落位 —— CREATE TABLE IF NOT EXISTS gst.reminder_delivery（UNIQUE 三元组 + milestone CHECK (14,3,-1) + 租约两列）+ §17b 四策略手写块（§12 生成器集保持历史 19 不动）+ P133 类审计触发器 + 显式 app-role GRANT（P138 自含rung约定）+ REMINDER_SENT 词汇进全部 **五处** action-CHECK（P152 DNC 先例）+ append_event 实体白名单对（P96/P104 活行教义）。两库幂等应用。第一版 census 查询数出 42 —— 教训：必须用 p137 的规范化过滤器（排除 django_%/auth_%/token_blacklist_%），修正后 40/133 精确。
Leg B（claim seam）：`_claim_delivery` 的 INSERT 包在 savepoint 里 —— 活教训：django_db 的环境事务会被裸 IntegrityError 毒化，catch 分支需要一个内层 atomic（保存点）才能继续，这正是 ORM 表达 ON CONFLICT DO NOTHING 的正确形态；三词结果词汇 **CLAIMED / DEDUPED / LEASE_HELD**（我的测试初版把活跃租约写成 DEDUPED —— 设计自身的事实是 LEASE_HELD，测试改为钉三态）。逐收件人 claim→send→stamp 循环 + per-org 失败隔离（failed 计数 + exc 日志 + 重抛给 Celery 重试语义）+ beat 日志新增 deduped/failed 两个附加键。p176 的返回字典形状钉同步重钉。
Leg C：ReminderDelivery 镜像模型（ThresholdSnapshot 先例）+ 注册表按字母序。
**重钉家族（本循环的特有工程面）**：`p186_repin_census.py` 重钉 11 个 census 套件的 24 行断言（含 in-step 注记，历史箭头行不动）+ 5 处断言消息措辞 + p111 文件推导表数 38→39 + `p186_repin_version_family.py` 重钉版本家族 105 tokens + **Docker 集群自有的六处 pin**（check_docker_health.py 的 EXPECTED 对与自测假值、p98/p104/p106/p110/p141、02-test-db.sh 的 fail-closed 对 —— p141 相干性门逐一抓出）+ p91 文档计数家族（DEPLOYMENT §4 验证注释、SKILL §3 验证注释与 convention-6 头 40/133）+ **p112 broad-except 冻结 52 → 53**（本循环唯一新增的蓄意 catch，按 P139/P179 诚实提升约定在门自身的 docstring 里纪要）。mypy ratchet 抓出我新代码的 4 个 no-untyped-def —— 补注解归零。
门证明矩阵（全部实测）：ruff ×3 零 · mypy ratchet 0/0 · env 扫描零漂移 · rls_smoke 13/13（app-role :8001，§7a 约定）· vitest **1234/1234**（150 文件，先停 web dev server 防 OOM；tsc 0 / eslint 0E[3 个既有警告]，跑完重启 web）· mobile-nav 裁决 #160 变更后 **17/17**（无 TailwindCSS v4 bug）· 全量 pytest **3130/3130 ×2** · e2e:full **86/86**。
语料库升级：`bump_status_corpus_p186.py`（从 p185 派生时两处活教训：OLD 字典常量必须手工核对 —— 派生只改了 BACKEND 没改 OLD，首跑半途而废；SKILL §8 的锚点也须对准 post-P185）—— 最终 backend 3118→**3130**，badge 4438→**4450**，九个状态面全绿；README 的 expected-output 注释行与 DEPLOYMENT §7 由 corpus 门抓出后补钉。文档批次：DEPLOYMENT §4/§7/§13（v1.2.51 梯级行）/§16（P186 历史行）· API 指南版本保持 3.98.0 + P186 无契约变更附录 · CHANGELOG 3.99.19 · SKILL §0 convention-6、§1 全幸存形态、§3、§8 计数行。
截图：`node scripts/capture-screenshots-session.js 383` —— 槽位 **2168–2175**（640 + (383−192)×8）。8/8 像素校验通过。
worklog 顶部新增 Session 383 / P186 条目；本 session_383.md 记录如上。计划 TODO 勾选后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 383 / P186 — 申报提醒投递发件箱（M-05，登记表头；P139 以来第一张新表）

**任务链执行：** 首次全量幸存循环（零重建，探测即确认）；基线全绿之外 M-05 在源码级确认（docstring 自认）；计划先行（claim-first/租约/集合成员键/org 隔离，备选逐条纪要）。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P186.md`）：** `gst.reminder_delivery` 的 UNIQUE(return_id, milestone_day, recipient_email) 让每次扫描重试幂等 —— claim-first（savepoint 包裹的 INSERT，IntegrityError 分支即 ON CONFLICT DO NOTHING）、发送、盖 `sent_at`；15 分钟租约回收崩溃 worker，已盖戳行永不重领；org-A/org-B 半失败隔离（A 的证据幸存、重试时 B 重领 A 去重）。schema rung **v1.2.51 ADDITIVE-ONLY**（census **39/129/34 → 40/133/35**，P139 以来第一张新表）；§17b 四策略、P133 类触发器、REMINDER_SENT 五处词汇、实体白名单对全部随表落地。无 API 契约变更（3.98.0 原样，beat 日志两个附加键）。TDD：12 行模块 RED 11/1 → GREEN 12/12。

**验证：** pytest **3130/3130 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #160，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2168–2175）· env 扫描零漂移 · 语料库徽章 **4450** · 重钉家族全绿（census 24 行、版本 105 tokens、Docker 六处、p91 文档计数、p112 冻结 53）。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** M-06（4dp 汇总舍入上下文），其后 M-07 有界语料读取、M-08 F8 留存资产表、AUD-08 停用因子要求、AUD-13 合规措辞文案。
