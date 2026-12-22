工作区已存在。让我更新它并检查当前状态。
P286 (session 578) 已提交；session_579 刚刚下载。让我制定工作计划并阅读关键文档。
session_579 confirms P286 is fully delivered (commit `34e5a90e`). Now let me read session_578 and the P286 plan/remediation state.
Let me read the P286 plan's register section and key state docs to build the P287 baseline.
P286 的登记册非常明确。现在让我检查一下有哪些审计报告（是否有新的报告出现？）并审查 AUDIT_INDEX。
No new reports — the same six 2026-12-21 reports remain the audit baseline (already triaged by P285/P286; the register rides in P286 §4). Let me read the index and state docs, then start the environment.
现在让我启动环境（沙盒可能已被重置）并并行处理核心文档。
PG and Redis are up; web dev server is running but the venv looks missing. Let me check the details.
PG is up but the ledgersg databases are missing — the cluster was re-initialized. Let me check its state and the setup scripts.
Databases are `ledgersg_dev` / `test_ledgersg_dev`. Let me check their versions and census.
Both DBs at v1.2.98, census 48/158 — P286 state intact. Now check venv and backend.
环境已完全就绪（PG v1.2.98 ×2，Redis，后端 :8000，Web :3000，venv）。现在让我获取 P286 的更改范围并并行开始审查。
环境已确认处于 P286 状态。现在让我启动核心文档审查以及 P286 接缝自审（针对最近波次的常设指令），采用并行子代理方式，而我亲自验证登记项。
两次审查均已完成。docs 子代理发现了过时的表面；seam audit 确认了 archive-purge 的 H-1 目标，以及另外两个 Medium。让我亲自验证一下这些关键声明。
H-1 mechanism verified at source — the file write sits inside the delete transaction with no fsync, no atomic publish, no manifest. Now let me verify the register items' exact wording in the audit reports and check M-2 at source.
Register wording confirmed. Now verify M-2 (unfiled F7) at source and study the purge command surface.
M-2 已确认：`form_type` (F5/F7/F8) 存在，但未进行过滤。让我检查一下 E1 测试和卡片渲染（针对 L-1）。
Now the retention command surface for the Wave A design.
现在让我验证一下文档偏差的相关说法，并检查关键行的状态。
Doc drift confirmed at all cited lines. Now verify M-1 at source and check the standing deliverables.
M-1 已验证。现在检查常规交付成果的状态（.env.example、测试配置、Docker 相关线路）。
All standing deliverables exist. Now the mobile-nav/Tailwind v4 check. Let me find the P286 probe pattern first.
The established probe exists. Let me run it now for this wave's Tailwind v4 verification (52nd consecutive proof).
17/17 — the 52nd consecutive no-Tailwind-v4-bug proof. Let me also run the live drawer transition probe (the deeper P286-style contract check).
The exact contract holds — `transform, translate, visibility`, 9 links, hidden/visible states correct. Mobile nav is clean (no Tailwind v4 bug). Let me spot-verify the remaining Low/Info seam items.
Let me cross-check the six reports' findings coverage against the P285/P286 plans (the convergence triage).
已掌握完整情况。让我研究一下 `archive_document_and_digest`（设计 A 阶段摘要对比的核心）并检查测试配置。
The digest already excludes volatile envelope fields — the commit-time snapshot comparison is deterministic. Now check test configs and the .env sweep.
所有配置均已成熟，且 `.env.example` 已被测试覆盖。让我确认一下 `_audit` 辅助结构以及 set-default-org 的切换（B5 设计），然后编写计划。
现在让我检查一下仪表板是如何计算当前的 GST 期间（B3 设计基础）的。
所有设计事实已确认。我来快速检查一下 AGENTS 991/1004 上下文（doc-wave 范围界定），然后撰写 P287 计划。
已确认实时陈旧的门禁。我现在已经掌握了完整且经过验证的基准线。正在编写 P287 计划。
计划已保存。现在进行执行前的对齐复检——现有测试家族和 `AuditEventLog` 结构。
`--verify` 的设计很扎实。在执行之前，有一个关键检查：清除路径是在哪个数据库角色下运行的（A2 的 `select_for_update` RLS 影响）。
`ledgersg` 是超级用户 —— 测试通道绕过了 RLS（这是记录在案的盲点）。让我检查一下部署文档中记录的生产操作员路径。
部署态势已明确（`dev = superuser lane`；生产环境操作员依据 `E3b`）。关键设计事实：父行上的 `FOR UPDATE` 会与子对象 `INSERT` 时的 `FK FOR KEY SHARE` 冲突——父锁也完全阻塞了子对象的竞争。在编写 RED 测试之前，让我先检查一下 P283 的文件断言。
现在让我检查一下 a2b 锁探针的双连接先例。
Precedent clear. Now updating todos and writing the Wave A RED tests.
Let me check the p147 DSN form and adjust a2b for transaction visibility.
现在运行 RED 测试以观察故障状态。
RED confirmed (10 failed as designed, 2 contract rows pass through). Let me verify a3a's failure is the actual W1 defect.
a3a 的 RED 状态正是 W1 缺陷本身。现在正在 `retention_service.py` 中实现 GREEN。
Now the core restructure — replacing `purge_return` and adding the staging/publish/verify machinery.
The edit left a stray `@transaction.atomic` decorator above `_fsync_dir` (from the old purge_return). Removing it.
Now update the command — add `--verify` and refresh the recovery-note doctrine.
现在运行 Wave A 测试以检查状态。
Two clear fixes: a4b's final assertion (the recovery consumes the staging file — capture the digest first) and the CommandError message (enumerate the affected paths).
已确认之前失败运行所遗留的 `committed debris`。清理该残留，并确保 `a2b` 的 `org` 在每次运行中都是唯一的（自愈设计）。
The statutory guard refuses (as designed). Use the authorised path itself to clean the debris.
Now make a2b's org unique per run:
波次 A 绿色 (12/12)。现在运行受影响的保留系列以查找回归问题。
More committed debris from the earlier failing runs. Let me inspect and clean it.
Let me empirically verify whether a2b's teardown leaves debris (run it, then check).
a2b leaves committed debris (transaction=True), which breaks c9's global count on re-runs. The fix: a2b owns its cleanup (the c9 inventory counts globally).
那是修复前残留的垃圾。请再次清理它，并运行保留系列。
**Wave A complete — 66/66 across all retention families.** Now Wave B. First, the B2/B3 RED tests — let me study the P286 dashboard test conventions.
B2/B3 test conventions clear (e1a's prior-month fixtures stay counted under the new bound). Writing the RED tests.
RED 已确认 (b2, b3)。正在 dashboard service 中实现 B2+B3。
根本原因：fixture org 默认为 QUARTERLY（当前周期为 10 月至 12 月），因此 `prev_month_end` (11 月 30 日) 落在了当前周期内——排除是客观正确的，且 P286 测试的 fixture 日期需要进行 deliberate rider 更新。
现在按照同样的方式更新 b2b 的 F8 fixture 日期：
b2 的 F7 也必须位于当前周期之前（以便只通过 `return_type` 过滤器将其排除，而非 `period` 限制）：
Reporting family green (39/39). Now B4 — check if the P286 test pins the log wording.
Wording isn't pinned. Applying B4 (honest log wording), B7 (dead pair), and B8 (message) now.
措辞必须同时涵盖 request-savepoint 和 standalone-commit 路径 —— 进行精确化。
Now B7 (dead pair) and B8 (message):
Now B8 (the set-default-org message) and B5 (the flip serialization). Let me write the B5/B8 RED tests first:
让我检查一下用于复用的辅助导入，然后编写 B5/B8 的 RED 测试。
RED 已确认。现在在 views/auth.py 中实现 B5+B8：
The decorator wrapper hides the source — pin at module level instead:
All green (417). Now B1 (rung honesty) and B6 (bootstrap posture). Reading both regions:
B1 and B6 designs set. Check the schema's own role-creation guard convention first (the bootstrap grant must not break a role-less fresh cluster):
Implementing B6 (guarded bootstrap posture) and B1 (rung honesty):
Now B1 — the rung's NOTICE visibility + convalidated probe:
现在进行 B1/B6 测试。我来研究一下 P286 rung + machinery 测试工具的规范：
Writing the B1/B6 live tests (scratch-DB harness):
My harness misread — the P286 pattern uses `-U ledgersg` (superuser), not `-U postgres`. Fixing:
The fresh schema load itself lands 5 orphaned journal.entry rows — a deeper reach of M-1 than expected. Let me verify the schema's seed data:
The scratch is clean — the rung must be applying to the canonical DBs, not PGDATABASE. Checking main():
The rung iterates both PGDATABASE and PGTESTDATABASE — my scratch must own both. Fixing the invocations:
Updating the b1 test with the working replica-mode orphan insert:
Wave B complete. Now Wave C — the web card copy. Let me find the P286 vitest rows:
The vitest rows use `/unfiled/i` — they survive the copy change. Making the C1 copy change + adding the P287 row:
Wave C green. Now the lint/type gates on the changed files:
The fix: a proper TypedDict for the verify report (drops all the ignores). Applying:
现在移除该命令中所有不必要的忽略项：
Now fix the test file's B017 and TC003:
所有 lint 和 type 门禁均已通过。现在开始前端门禁和全量套件启动：
整套测试已启动。在它运行的同时——Wave D 文档。首先，API 指南中 P286 附录的结构如下：
API guide done. Checking suite progress before the count-dependent doc rows:
Suite at 8% — continuing non-count doc rows. Let me examine each drift site:
README structural rows done. Now CLAUDE.md and PAD drift rows:
Now the ledgersg_SKILL.md refresh — checking its status-bearing sections:
Header updated. Fixing the description's PG version + the body's stale count rows:
SKILL refreshed. Checking the suite + AGENTS 554 context:
Now DEPLOYMENT.md — find the purge/retention operator section:
Found another drift (the backup verify count "30"). Fixing it + adding the retention operator block:
The poster's counts wait for the suite. Now the docker lines' structural review:
Docker 引脚依赖计数。现在来看 dev-sandbox SKILL —— 正在检查其课程结构：
Appending the P287 session notes to the dev-sandbox SKILL:
64% done. While waiting — the AUDIT_INDEX regeneration check (Wave E):
Regeneration byte-identical (B7 clean). Now the manifest shape for the re-pin:
Let me restart the backend to serve the remediated code (needed for e2e later):
Suite complete: 4892 passed, 5 failed. Triaging the failures:
All 5 are the expected corpus drill (3 poster + 1 CLAUDE row + 1 scripts-lint). Investigating the two non-poster ones:
Two clear fixes: my E501 in the bootstrap DDL, and the p216 pin codified the stale v1.2.84 (my honesty fix broke it — the pin must re-aim at the live truth). Reading the pin:
现在修正我 Bootstrap DDL 中的 E501：
现在运行 vitest 套件（pytest 已完成，内存已释放）：
Vitest: 1389/1389. Verify the mypy tests-tree pin, then the corpus re-pin:
mypy 持有在 3428。现在进行 manifest + 完整的语料库重新固化 (backend 4897 · vitest 1389 · e2e 86 · badge 6372):
现在进行表面扫描——先从 README 开始：
README clean. Now the AGENTS/PAD tables + CLAUDE rows:
Now the CLAUDE header block and the poster:
CLAUDE's header is the documented N-3 doctrine — stays. Now the poster's 8 surfaces:
Poster clean. Now DEPLOYMENT + the docker lines:
Now the z-summary rows + the P287 upstream entry:
Now re-run the corpus/doc gate family to verify the sweep:
All doc gates green. Launching the final full-suite verification:
Writing the CHANGELOG 3.109.0 entry:
CHANGELOG done. Now the p287 screenshots — find the canonical capture script:
Writing the P287 capture script (the established 5-surface set):
All 5 verified. Quick visual check of the dashboard (this wave's own surface):
The vitest + pytest rows already prove the surface; the API probe shape isn't needed. Checking the final suite:
The worklog is newest-first. Writing the P287 entry (checking suite progress first):
Now the session log and completion report:
Now the README's P287 Latest Milestone section:
Checking the final suite + finding the e2e env convention:
While the suite finishes, a full diff review:
Changeset complete (30 modified + 12 new). Waiting for the final suite:
All gates green (4897/4897 — the 2 stragglers were doc surfaces, now fixed). Launching the e2e:full run:
e2e running (17/86 green). Final pre-commit review of the core diffs:
Diffs clean. Updating todos and checking e2e:
**e2e: 86/86 passed.** All gates green. Now the commit + push — reading the SSH wrapper procedure:
The wrapper defaults to the ledgersg remote. Committing first:
Committed `da1fa1c3`. Now the push — writing the operator key:
Dry-run clean (`4f7daedb..da1fa1c3`). Real push:
**P287 — “归档自身的持久性” (the archive's own durability)** 已完全交付并推送：commit `da1fa1c3` 到 `main` 分支，仓库地址为 `git@github.com:nordeim/ledgersg.git`（远端引用已验证 `da1fa1c3 == HEAD`；操作员密钥已销毁）。共 42 个文件，+812/−201。

**本次迭代内容：** 依据登记的 R2-DB-03/R6-M06 头部行，解决归档清除事务边界问题 —— 修复了写入事务内部的五个故障窗口：**A** 双阶段清除（在删除事务之外进行 fsync 的暂存导出；提交时在返回行的 `FOR UPDATE` 锁下重新检查资格 + 子快照摘要，同时通过 FK 的 `KEY SHARE` 冲突阻塞并发子 `INSERT`；提交后原子的 `os.link` 发布（永不覆盖）；重试永不被阻塞；`retention_purge_admin --verify` —— 基于 `audit-row` 作为清单的调节协议，具有自动完成中断发布、非零关键丢失/篡改检查、命名孤立文件功能），**B** P286 接缝尾部（`rung` 的 `NOT VALID` 着陆操作员可见；未归档责任限定在前期 F5/F8 —— F7 的整期 `box18` 不再伪装；类型化 409 翻转冲突；`savepoint-true` 日志；引导态势；死代码对；双真值复制），**C** 网页复制，**D** 文档诚实清理（包含 `p216` 锁定，该锁定将 CLAUDE 过期的 `v1.2.84` 行编码了 40 多次迭代）。

**实测门禁，全部通过：** pytest **4897/4897** · vitest **1389** (169 个文件) · e2e **86/86** (第 52 个连续移动端导航无 Tailwind-v4-bug 证明 —— 17/17 + 实时抽屉契约) · tsc/eslint/ruff ×3 0 · mypy 0/0 + 3428/3428 · schema **v1.2.98 保持不变** (无 `rung` —— 服务级迭代) · census 48/158 · badge 6372。5 个经 PIL 验证的 `p287` 截图；`.env.example` 无偏差；`AUDIT_INDEX` 重新生成且字节相同。

关键产出物：[P287 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-22_P287.md) · [session_580.md](/home/z/my-project/ledgersg/docs/session_580.md) · [完成报告](/home/z/my-project/ledgersg/docs/P287_session580_completion_report.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [CHANGELOG 3.109.0](/home/z/my-project/ledgersg/CHANGELOG.md)。

登记项：S-L2（重放扫描的已提交读竞争）是下一个登记的候选项目；高容量演练随所有者的 `z-mirror` 进行；`FIN-01`/`OPS-01`/`tax-owner`/`BCRS` 保持登记；`z-mirror` 和 `Django 6.1` 仍由所有者自行决定/跳过。
