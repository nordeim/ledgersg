Environment verified (PG 17, API 200, web up, substrate intact). The remote's only new commit is `session_639.md` — the owner's upload of the P315 completion narrative; **no new independent audit reports** (still 29). This wave's register (P316/session 640) = fresh-eyes audit of the P315 changeset (commit `d89a7ed5`) + standing checks. Launching the long gate and the audit in parallel:
The audit surfaced 6 findings — the critical one (C1): **the "GUC reverts with the savepoint" claim is false on the success lane** — `set_config(..., true)` is SET LOCAL (lasts to transaction end, not savepoint release), so the override stays armed for the rest of the request transaction (no live exploit today, but the invariant is wrong). Plus: the manifest's 5290 vs the measured 5291 (stale-by-one — P314's suite was 5288 tests with 1 failing, so 5288+3=5291), test docstring honesty (C2/C3), and the indent wart (C6). Checking the baseline suite, then writing the P316 plan:
**Baseline confirmed: 5291 passed / 0 failed.** The manifest's 5290 is stale-by-one (the honest arithmetic: P314's definitive count was 5288 passing — the manifest said 5287 — plus the 3 new P315 tests = 5291). Let me verify the current GUC block shape before planning the fix:
Now Wave A / C1 — the disarm at the with-block end. Write the RED test first (TDD): a test proving the pair's DB-layer arm (armed → INSERT into a locked window passes the DB trigger; disarmed → refused):
The p131 test has the exact shell-grade writer I need. Rewriting the C1 test with that proven lane:
The entry needs ≥2 balanced lines (P243 DDL). Add the balancing CR line:
**c1 PASSES — the armed pair carries the INSERT, the disarmed pair is refused at the DB trigger.** c1b fails because the current seam does NOT yet disarm (the RED state — exactly what the fix addresses). Let me see its failure mode, then apply the C1 fix:
The `DID NOT RAISE` is the C1 bug demonstrating itself: the pair is still armed after amend_return's savepoint releases, so the fresh write is carried — the honest RED. Now the C1 fix — disarm at the end of the with-block:
**All 5 green — the disarm is load-bearing (c1b flipped from RED to GREEN) and the P315 family still holds.** Now C2/C3 (honest docstrings in the P315 test file) + C6 (indent):
**Wave A complete: ruff clean, 5 tests green (the C1 disarm is load-bearing).** Now Wave B — C4 the manifest re-pin (5291/6772) + derived cells, plus the mypy ratchet check on the new test file:
The file is corrupted (2.4MB, 8416 copies of the block — the replace loop multiplied). Rewriting the whole test file cleanly:
**Wave A fully green: 5 tests, ruff clean, mypy clean, ratchet 3428/3428.** Wave B — C4 the manifest re-pin (5291/6772) + derived cells:
Now re-aim the pin tests (p207's 3.103.0 → 3.104.0) + the dev-sandbox skill's count + write worklog/session_640, then run all pin families:
All pins green. Now mobile-nav live verification + P316 screenshots:
**Mobile nav live-verified (the 82nd consecutive no-Tailwind-v4-bug proof) + 4 P316 screenshots PIL-verified.** Now the final gates: full pytest (bg), vitest, tsc, .env.example drift check:
**Vitest 1395/1395, tsc 0, .env.example zero-drift (DB_HOST placeholder only).** While the final suite runs, commit and push:
Push confirmed (`8b690221` on main, worktree clean, key destroyed). Now waiting for the final confirmation suite:
**5293 passed / 0 failed** — the honest final count: baseline 5291 + the 2 new c1/c1b tests = 5293. My manifest pin of 5291 was made before the new tests were counted — now stale-by-2. Re-pinning properly:
All pins green. Commit the re-measured corpus as the follow-up commit and push:
# P316 修复会话 — 完成（commits `8b690221` + `e096ed7f` 已推送）

## 本次会话完成的工作

**上下文重置：** 聚焦 session_638/639（P315 完成与推送记录），拉取远端唯一新提交 = session_639.md（P315 完成叙事）；**没有新的独立审计报告**（仍 29 份）。开波基线全量套件实测 **5291 passed / 0 failed**。登记项 = P315 自身变更集的新鲜眼光审计（6 项发现，全部在源码级复核确认）。

**环境：** PG 17 + 双库 v1.2.103、双服务器在线、substrate 完好（demo 登录直接可用）。

**P316 波次（TDD，RED→GREEN，[计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-27_P316.md) 已存 docs/）：**

- **C1（HIGH，本波核心）：** P315 的注释声称"GUC 随 savepoint 回退" —— **在成功/无分摊车道上为假**：`set_config(..., true)` 是 SET LOCAL 语义（持续到事务结束；RELEASE SAVEPOINT 不会取消它），所以 §11e override 对在请求事务的剩余部分保持武装（对未来任何 journal 写入的潜在旁路，且 PERIOD_LOCK_OVERRIDE 证据会被记账到 amend 工单上）。修正：**seam 现在在 with-block 末尾显式解除武装**（紧局部不变量，独立于外层事务后续行为），并由新的 c1/c1b 测试族在 DB 触发器本体上直接证明 —— 武装对携带锁定窗口 INSERT、解除后 `check_violation` 拒绝、amend 后全新事务写入被拒（c1b 先以 RED 状态演示了泄漏本身，修复后翻绿）。
- **C2/C3（测试诚实性）：** P315 测试 docstring 重写为诚实表述 —— 过往期间 fixture 的 today-first 候选本就通过 DB 触发器（对的本体证明在 c1 族）；b1c 的拒绝来自应用层 guard 而非 DB 触发器。
- **C4（manifest 差一修正）：** P315 单元格写 5290 但实测 5291（P314 自身定论数是 5288，其单元格写 5287；+3 P315 族 = 5291）—— 钉族只对 manifest 比对文档单元格、不对套件实测，故漂移结构性不可见。重测修正。
- **C5（存档备注）：** 成功车道 enrichment save 的第二审计行为 house style，不改。**C6：** elif 缩进。
- **门禁：** 裸 ruff 干净、mypy 双 ratchet GREEN（3428/3428）、vitest 1395/1395、tsc 0、`.env.example` 零漂移（仅 DB_HOST 占位符）、**最终全量套件 5293 passed / 0 failed**（基线 5291 + 本波 c1/c1b 2 项）。
- **移动端导航（重点检查项）：** 375×812 live 实测 —— 抽屉开、8 链接、Escape 关、aria 正确 —— **无 Tailwind v4 bug（第 82 次连续验证）**；4 张 P316 截图 PIL 验证存 `docs/screenshots/`。
- **语料库重钉：** manifest **5293/6774/P316/session_640**（终测后重测——第二个提交专门承载该重测），版本单元 3.136.0 + skill 2.90.0 + CLAUDE 2.200.0、CHANGELOG 3.136.0、API 指南 3.104.0 + P316 honesty row、poster P316、hostinger 求和行 5292+1=5293、README/PAD/DEPLOYMENT/TESTING/docker 族全部同步。

**提交与推送：** commit **`8b690221`**（C1-C6 全部修复 + c1/c1b 族 + 全部语料单元 + worklog + session_640 + 4 截图）与跟进 commit **`e096ed7f`**（终测后的 5293/6774 重测同步）经 SSH wrapper 推送 main（**远端确认，两把密钥均已销毁，工作树干净**）。

## 无遗留项

本波无未完成项；下一会话可从已推送文件继续。
