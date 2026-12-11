本会话从上一循环的收尾状态继续（session_386 是属主对我 P187 会话的原始记录；推送后密钥与 shim 已销毁，树在 `7a2c4f69` 干净）。首先 `git pull`。
拉取 `d737b0d4`（携带 `docs/session_386.md` 的属主日志提交）。核对登记表：P187 已落地（M-06 环境舍入补全），下一个登记表头为 **M-07**（breach 语料读取的内存无界化）。
巡检沙箱：**第 5 次连续全量幸存** —— PG 17（dev 库 54 个域对象 + 演示基底的 10 org/40 user，test 库 42，两库策略各 133，v1.2.51 的 `gst.reminder_delivery` 在位）、Redis、venv、node_modules、两个 dev server 全部存活。
探测课自身的教训：**没有 `db_schema_version` 表** —— 版本号活在 schema 文件头（v1.2.51）；我的探测脚手架发明了这个表名（"13 张表"的读数是探测以无 search_path 的用户连库所致）。根less `psql` 位于 `~/my-project/pg/root/usr/lib/postgresql/17/bin/`（PATH 须带上）。
规定基线复核批：静态家族 267 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #163 **17/17**（无 TailwindCSS v4 bug）；vitest/playwright 配置复核（floor 不动，纯后端循环）；全量 pytest **3142/3142**。
M-07 源码级测绘：`_read_corpus` 的 `fh.read().splitlines()` + 按 mtime 世代缓存的完整 frozenset；`corpus_status` 走同一读取器（每次健康检查都握着整个集合）；全仓无任何尺寸旋钮。活探针确认审计场景：健康流量可反复强制大装载。
撰写并保存 P188 整改计划 `docs/REMEDIATION_PLAN_2026-12-11_P188.md`（分类纪要先行）：**读取器全面流式化**（`_probe_corpus` 逐行对比唯一探测摘要，O(1) 内存，永不建集合；P137 时代的 mtime 缓存连同其持有的集合一并删除——它的价值是摊销一个已不存在的集合构建，成本正是审计点名的 O(N) 内存）；**仪表盘走 metadata-only**（`_count_corpus` 只数行，P153 的 `{loaded, corpus_entries}` 健康形状不变——健康流量再也不能强制大装载）；**新旋钮 `BREACH_CORPUS_MAX_BYTES`**（默认 256 MiB，0 = 无界）超限读作 OFF 但响亮（`logger.error`）——可用性教义自身的臂膀（绝不 boot 门、绝不登录阻断器）；**拒绝排序文件二分查找方案**（会给运维的即插 HIBP 导出强加格式契约——可用性教义禁止的新失败模式）；畸形/半行永不命中而合法摘要仍命中（无解析、无崩溃面）。**无 schema rung**（census 保持 40/133/35），**无 API 契约变更**（3.98.0 原样 + P188 附录）。
TDD RED：写 `tests/security/test_bounded_corpus_reader_p188.py`（15 行：4 流式探测 + 3 仪表 + 3 上限 + 2 可用性 + 2 容错 + 1 RSS）。RED：**5 败 / 10 过**（缓存符号钉、计数助手钉、上限+响亮日志行、诚实计数行、RSS 行）。
Leg B（读取器重写）：`_probe_corpus`（流式成员探测）+ `_count_corpus`（metadata-only 计数）+ `_over_ceiling`（尺寸上限守卫）；`_CORPUS_CACHE` 删除；三个公开探测者与日扫路径全部改走流式；扫的早退门从"集合空"改为"计数零"。Leg C：旋钮进 `base.py`（默认 268435456）+ `.env.example` 模板；p137 的 mtime-cache 行重新瞄准流式语义（改写后下一次探测即观察到——文件语义而非缓存语义）+ 其模块 docstring 措辞更新。GREEN：**15/15**。
活发现一：p188 升级脚本的 §7b 插入劈进了 DEPLOYMENT assert 的续行括号中间（`bump_status_corpus_p188.py:249` 语法错误，由全量跑的 scripts-lint 门抓住）——修复，并把 README expected-output 行（P187 自己的漏网、p84 语料门的捕获）纳为脚本自有的 §7b 表面，此后每次派生自动携带。
活发现二（**logger-孤儿交互**）：上限行的 caplog 捕获在全家族跑中一无所获，单独跑却通过——按模块对半二分定位到 `test_iras_ack_reconciliation_p103.py`，其自身 docstring 就写明了机制（某兄弟测试的 `dictConfig(disable_existing_loggers=True)` 会永久孤儿化既有 logger）。修复即 p103 房规：探测**模块自身的 `logger` 引用**（monkeypatch），绝不重新 `getLogger`。教训钉入 p188 模块 docstring + SKILL §9（附二分检索配方）。
门证明矩阵（全部实测）：pytest **3157/3157 ×2** · vitest **1234/1234**（150 文件）· tsc 0 / eslint 0E（3 个既有警告）· ruff ×3 门归零（p188 脚本进净集）· mypy 0/0 · rls_smoke 13/13 · mobile-nav 裁决 #164 变更后 **17/17**（无 TailwindCSS v4 bug）· e2e:full **86/86** · 静态 + 语料库/文档索引/env 门升级后全绿（README expected-output 行现已同步）· 会话-386 截图 8/8（槽 2192–2199）。
语料库升级：`bump_status_corpus_p188.py`（P187 的锚点审计教训延续：派生后逐一重瞄四个 P187 品牌替换对再跑）。backend 3142→**3157**，badge 4462→**4477**。
文档批次：DEPLOYMENT §16（P188 历史行）· API 指南版本保持 3.98.0 + P188 无契约变更附录 · CHANGELOG 3.99.21 · SKILL §9 logger-教训 + §8 计数行由脚本重钉。
worklog 顶部新增 Session 386 / P188 条目；本 session_387.md 记录如上。计划 TODO 勾选后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 386 / P188 — 有界语料读取器（M-07 完结；流式探测 + metadata-only 仪表 + 尺寸上限；无 rung、无契约变更）

**任务链执行：** 第 5 次全量幸存循环（零重建）；探测课自身的教训（无 `db_schema_version` 表——探测发明了表名；psql 路径记入 SKILL）。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P188.md`）：** 读取器全面流式化（O(1) 内存，集合与 mtime 缓存一并退役）；仪表盘 metadata-only 计数（P153 健康块形状原样）；新旋钮 `BREACH_CORPUS_MAX_BYTES`（默认 256 MiB，0 = 无界）超限响亮失败-开放；畸形/半行容错（无解析面）。TDD：15 行模块 RED 5/10 → GREEN 15/15，含 RSS 行（~1 MiB 语料探测的 RSS 高水位增量 < 4 MiB）。

**活发现：** ① 升级脚本 §7b 劈入 DEPLOYMENT assert 续行（语法错误，scripts-lint 门抓住）——修复并将 README expected-output 行纳为脚本表面；② logger-孤儿交互（兄弟测试 dictConfig 孤儿化 `ledgersg.security`，上限行全家族跑一无所获）——p103 房规修复：探测模块自身 logger 引用；二分检索配方入 SKILL §9。

**验证：** pytest **3157/3157 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #164，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2192–2199）· env 扫描零漂移（新旋钮入模板）· 语料库徽章 **4477** · 静态家族全绿。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** M-08（F8 留存资产表 + Box-13 实体规则），其后 AUD-08 停用因子要求、AUD-13 合规措辞文案。
