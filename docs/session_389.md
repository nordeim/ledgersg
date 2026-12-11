本会话从上一循环的收尾状态继续（session_388 是属主对我 P188 会话的原始记录；推送后密钥与 shim 已销毁，树在 `ea89728d` 干净）。首先 `git pull`。
拉取 `e77d8ad7`（携带 `docs/session_388.md` 的属主日志提交）。核对登记表：P188 已落地（M-07 有界语料读取器），下一个登记表头为 **M-08**（F8 留存资产——"披露而非完整申报工作流"）。
巡检沙箱：**第 6 次连续全量幸存** —— PG 17（dev 库 54 个域对象 + 演示基底的 13 org/53 user，test 库 42，两库策略各 133，v1.2.51 的 `gst.reminder_delivery` 在位）、Redis、venv、node_modules、两个 dev server 全部存活。
规定基线复核批：静态家族 267 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #165 **17/17**（无 TailwindCSS v4 bug）；vitest/playwright 配置复核（floor 不动，纯后端循环）；全量 pytest **3157/3157**。
M-08 源码级测绘：`create_f8_final`（1616 行）把 $10,000 规则写在 `notes` + 序列器的 `final_return_disclosure` 块里——纯披露；全仓无任何 `retained_asset` 行（无清单、无申报捕获、无核对表）。P151 的 `filing_declaration` JSONB 先例 + P156 的 `incidental-exempt` POST 先例 + P186 的新表 rung 模板正是本任务的家法形状。
撰写并保存 P189 整改计划 `docs/REMEDIATION_PLAN_2026-12-11_P189.md`（分类纪要先行）：**清单是新表 `gst.retained_asset`**（v1.2.52 ADDITIVE-ONLY：OMV、`input_tax_claimed` 历史事实、`going_concern_transfer` 旗标；UNIQUE(return_id, description)；§17b 四策略 RLS + P133 类审计触发器 + 显式 app-role 授权）；**申报 JSONB 列骑在 return 上**（P151 NULL-即诚实形状：申报总额、显式零申报、持续经营例外——三个显式申报）；**核对表是只读面，绝不做 file_return 门**（reg-28/P111 披露教义；门会重新引入"平台与库存意见相左即无法申报"的静默库存失败模式，这正是教义要防的）；**Box 1/6 路由仍是运维自己的覆盖**（审计自己的置信注记："完整性缺口，而非每张 F8 都错的断言"）。**API 3.98.0 → 3.99.0**（三个新端点 + 两个新响应键——P182 以来第一个 minor 升级）。
TDD RED：写 `tests/gst/test_retained_asset_schedule_p189.py`（16 行：4 清单 + 4 申报 + 3 阈值 + 2 核对表 + 2 混合历史 + 1 API）。RED：**16/16 全败**（所有面在基线上都不存在）。
Leg B（schema rung）：v1.2.52 块写入 `database_schema.sql`（表 + §17b 四策略 + updated_at 触发器 + 审计触发器 + JSONB 列 + 表/列注释 + 头部 1.2.52 + VERSION CHANGELOG 条目 + census 注释 41/137/35 + 显式 GRANT）。**§13 阶梯方式应用到两个活库**（从 "P189. The retained-asset schedule rung" 标记到 GRANT 行抽取块，psql -f）：census 55/43 对象、策略 137、零错误、基底完好（13 orgs）。首次应用暴露 `set_updated_at` 触发器缺 DROP-IF-EXISTS（重跑撞名）——补齐后幂等。
Leg C（服务 + 序列器 + API）：`_get_f8_for_declaration` 共享门（org 范围 + F8-only + DRAFT/REVIEWED-only；FILED 即不可变）+ `add_retained_asset`/`remove_retained_asset`（IntegrityError → 类型化 `retained_asset_duplicate` 拒绝）+ `declare_final_return`（三显式申报的交叉校验：申报总额必须等于清单"已申报进项税类"之和——两个数字都进拒绝消息；none 申报要求清单为空；持续经营例外要求全表同旗标；FILED 拒绝）+ `build_final_return_checklist`（五行只读面，`never_blocks_filing: True`）；`RetainedAsset` 非受管镜像模型 + JSONB 列；序列器（`retained_asset_schedule` + `final_return_checklist` + 两个输入序列器 + 披露块申报回显）；三个视图 + 路由（P156 模板）。GREEN 途中三处测试形状修正：**陈旧实例陷阱**（服务返回值才带申报，fixture 的 `draft_f8` 不带——用返回实例）、**核对表 omv 行必须点名依据**（申报在场时说 "DECLARED"）、**reverse() 命名空间**（`gst:` —— app_name 骑在 include 上）。GREEN：**16/16**。
**同行重钉波（本轮最大的工程量——P158 约定首次全树铺开）：** v1.2.52 rung 移动了 schema 头、census（对象 40→41、策略 133→137、审计覆盖表 35→36、CREATE TABLE 语句 39→40）和 Docker 集群一致性 pin。重钉触碰 **26 个测试文件**：版本头 pin（扫描 36 文件、68 个 pin：tests/gst + tests/invariants + tests/security + tests/core）、census 行（p107/p109/p111/p121/p122/p131/p133/p136/p137/p139/p150/p186 + p123 孪生）、Docker 一性链（p98/p104/p106/p110/p141 + `check_docker_health.py` 的 EXPECTED_* 对 + 自测假输出 + `02-test-db.sh` 的 fail-closed EXPECTED 对——p141 教义：过期的集群会让正确加载数据库的 db 容器崩溃循环）+ 文档 census 面（DEPLOYMENT §4 校验注释 40→41、§13 阶梯新增 v1.2.51→v1.2.52 步、SKILL §3 对象/策略计数 + §6 约定-6 行）。**升级脚本课：** `scripts/bump_status_corpus_p189.py` 改为**可重跑**（幂等徽章步——P186–P188 脚本在部分通过后重跑即死；本轮收敛用了三趟）+ 锚点审计纪律保持（所有 P188 品牌替换对先重瞄再跑，P186/P187 教训延续）。
门证明矩阵（全部实测）：pytest **3173/3173 ×2** · vitest **1234/1234**（150 文件）· tsc 0 / eslint 0E（3 个既有警告）· ruff ×3 门归零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 裁决 #166 变更后 **17/17**（无 TailwindCSS v4 bug）· e2e:full **86/86** · 静态 + 语料库/对等/文档索引/env 门升级后全绿 · 会话-388 截图 8/8（槽 2200–2207）。
语料库升级：backend 3157→**3173**，badge 4477→**4493**，十个 CURRENT-状态面一次跑齐。
文档批次：DEPLOYMENT §4 + §13 + §16（P189 历史行）· API 指南 **3.99.0** + P189 附录（新端点表 + CLI 语义）· CHANGELOG 3.99.22 · SKILL §3/§6 计数。worklog 顶部新增 Session 388 / P189 条目；本 session_389.md 记录如上。计划 TODO 勾选后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 388 / P189 — F8 留存资产清单（M-08 完结；新表 rung v1.2.52 + 三显式申报 + 五行核对表；API 3.99.0）

**任务链执行：** 第 6 次全量幸存循环（零重建）；同行重钉波首次全树铺开（26 个测试文件 + Docker 一性链 + 文档 census 面）。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P189.md`）：** `gst.retained_asset` 清单表（OMV + 进项税历史事实 + 持续经营旗标）+ return 上的 `retained_asset_declaration` JSONB（P151 NULL-即诚实）+ 三新端点 + 五行只读核对表（`never_blocks_filing`）；平台永不计算销项税——Box 1/6 仍是运维覆盖。TDD：16 行模块 RED 16/16 → GREEN 16/16。API 指南 3.98.0→3.99.0（P182 以来第一个 minor）。

**同行重钉波：** v1.2.52 头 pin（68 个）、census（对象 41/策略 137/审计覆盖 36/CREATE TABLE 40）、Docker 一性链（`check_docker_health.py` 41/137 + 自测假输出 + `02-test-db.sh` fail-closed 对）、DEPLOYMENT §4/§13、SKILL §3/§6。升级脚本改可重跑（幂等徽章步）。

**验证：** pytest **3173/3173 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #166，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2200–2207）· 语料库徽章 **4493** · 静态家族全绿。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** AUD-08（停用因子要求），其后 AUD-13 合规措辞文案。
