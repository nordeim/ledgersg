# P318 修复会话 — 完成（session 644）

## 本次会话完成的工作

**上下文重置：** 聚焦 session_642/643（P317 完成记录）；拉取远端 —— 新增 4 份独立审计报告（2026-12-27_1..4）+ 镜像环境修复提交（c33dad27/14f68ce0，log_16 记录镜像端 5293/0 实测）。工作区被重置：重新 clone；PG 集群重建（旧数据目录损坏不可恢复，通过仓库自带 setup 脚本 + initdb 重建；`ledgersg_app` 登录 + `PG_BIN` 环境接缝补齐后基线重建为 **5293/0**）。

**环境：** PG 17 + 双库 v1.2.104、redis、双服务器在线、demo 基底重建（bootstrap 脚本）。

**P318 波次（[计划](docs/REMEDIATION_PLAN_2026-12-27_P318.md) 已存 docs/）：**

- **A（HIGH — r3 的 H-01，F7 超替双重入账）：** 超替块从未反转源回报的分摊日记账，而 F7 自己的申报又发布新分录 —— 总账 1600 同时携带两笔（r3 实测：Box 7 27.00、总账 36.00、2×9.00 日记账；F5→F7→F7 会三重入账）。修复：超替块在申报事务内反转源分录（复用 P316 的 override-pair + disarm 形态），结果披露在 F7 的 declaration（`supersession_reversal`）；F7 申报本身在任何结果下照常进行。新测试族 `test_f7_supersession_reversal_p318.py`（4 行：总账等式、F5→F7→F7 不三重、披露、跳过车道）。
- **B（HIGH — r1/r2/r4 的 H-04 + r3 的 H-05，ORM CASCADE 镜像绕过 DB RESTRICT）：** threshold_snapshot / bank_transaction（经 TenantModel 基类）/ journal_entry 三个镜像改为 P282 "ORM RESTRICT mirror" PROTECT 惯例。新测试族 `test_orm_retention_p318.py`（4 行，含 r1 的 threshold-only-org 实证 + 干净 org 对照）；p243 teardown 扩展（先清 journal 行 —— ORM 收集器现在在模型层拒绝）。
- **C（MEDIUM — r3 的 M-01，复核旁路披露）：** 申报 declaration 新增 `override_divergence` 块（REVIEWED-vs-filed 差异、复核人、申报人）。新测试族 `test_override_divergence_p318.py`（3 行）。完整职责分离产品形态登记到下一波（所有者的产品决策）。
- **D（LOW — r3 的 L-01，fresh-boot 种子缺行）：** THE RUNG **v1.2.104** —— 补插 1.2.102 FRESH-BOOT 行（原块在 "1.2.102" 注释下 INSERT 的却是 1.2.103；本会话自有新库实测确认）+ 1.2.104 FRESH-BOOT 行；banner 对 + E111 种子链 pin（2 行）+ 六处版本单元格测试位重钉。
- **E（MEDIUM — r1/r4 的 M-02，vitest 竞态）：** providers-index 组合测试获得姊妹族的确定性 api mock + settled wait（非抑制：unhandled-rejection 失败模式仍武装）。
- **F（MEDIUM — r1/r4 的 M-03 + 本会话自有 a3 复现，可移植性三件套）：** 平价演练的 `_psql` 纳入 PGBIN_PSQL 优先序（本会话基线在无 PATH 主机上实测 SystemExit(2)）；d2c 消毒 PATH 改用保证为空的临时目录；DSN 平价 loader 随 TEST_PG_HOST 一并弹出 TEST_PG_PORT。
- **G（镜像环境提交验证）：** period_lock 重命名验证为纯外观（a2b/p235 行不变）；容器环境修复与 log_16 镜像运行一致 —— 无需操作，记录在案。

**移动端导航（重点检查项）：** 375×812 实测 —— 抽屉开、aria 正确、Escape 关 —— **无 Tailwind v4 bug（第 84 次连续验证）**；4 张 P318 截图 PIL 验证存 `docs/screenshots/`。

**门禁：** ruff 裸门禁干净；`.env.example` 零漂移（仅 DB_HOST 占位符 + 开发实例 SECRET_KEY）；4 张截图 PIL 验证。

**计数：** 后端 **5293 + 11 命名 + 2 行 p160 lint-gate = 5306**（三个新族 4+4+3；波末全量套件实测 5306/0/0）；vitest 1395 保持；e2e 86 保持；徽章 **6787**（5306+1395+86）。

**语料重钉：** manifest P318/session_644、CHANGELOG 3.139.0、API 指南 3.105.0、版本单元格 3.139.0（AGENTS/PAD）+ skill 2.92.0 + CLAUDE 2.202.0、海报 P318/v1.2.104 族、README/AGENTS/CLAUDE/PAD/DEPLOYMENT 计数单元格、z-sandbox/dev-sandbox 标签、worklog + session_644。

**常设行（不变）：** z-mirror 镜像重建（所有者侧，仅按反馈行动）；Django 6.1（常设跳过）；C-01/C-02/C-03/H-01/H-02/H-03 所有者侧生产阻断项（z_sandbox 开发/演示环境为有意部署）；M-01 的平价演练广度（下一波候选）；完整职责分离产品形态（下一波候选）。
