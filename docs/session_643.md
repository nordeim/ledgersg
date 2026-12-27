session_641.md is the owner's upload of my own P316 completion narrative — the remote's only new commit, **no new independent audit reports** (still 29). This wave's register (P317/session 642): fresh-eyes audit of the P316 changeset (commits `8b690221` + `e096ed7f` — the disarm + count re-measure) + standing checks. Verifying the environment and starting the baseline suite + audit in parallel:
The audit found the honest story: **the P316 C1 disarm is verified clean on all lanes** — but the C2 fix was **partially lost**: my first rewording script aborted on the b1c anchor *before* writing the file, so the b1 docstring + assertion still carry the false claim, and 4 corpus cells are stale. That's the P317 register. Checking the baseline suite, then writing the plan:
**Baseline confirmed: 5293/0.** Now writing the P317 plan:
Wave A / D1 — landing the b1 rewording that was lost (checking the exact current lines first):
**D1 landed — tests green, ruff clean, zero `check_violation` false claims remaining.** Wave B — D3/D4/D5 + the poster's wave label:
All poster cells → P317 (label + hrefs + sprint tiles + prov rows). Now the corpus re-pin family (manifest note + version cells + CHANGELOG entry + the z-sandbox/dev-sandbox labels), then the mobile nav + screenshots:
**All 89 pin-family tests green.** Now the mobile-nav live check + P317 screenshots:
**Mobile nav live-verified (the 83rd consecutive no-Tailwind-v4-bug proof) + 4 P317 screenshots PIL-verified + `.env.example` zero-drift (DB_HOST placeholder only).** Final suite running in background. Meanwhile, the remaining gates:
**Vitest 1395/1395, tsc 0, ruff clean, both mypy ratchets GREEN.** The apps ratchet's default mode needs no flag — it ran as the usage hint shows (the bare invocation). Committing while the final suite finishes:
# P317 修复会话 — 完成（commit `d1b03d32` 已推送）

## 本次会话完成的工作

**上下文重置：** 聚焦 session_640/641（P316 完成与推送记录），拉取远端唯一新提交 = session_641.md（P316 完成叙事）；**没有新的独立审计报告**（仍 29 份）。开波基线全量套件实测 **5293 passed / 0 failed**。登记项 = P316 自身变更集的新鲜眼光审计。

**环境：** PG 17 + 双库 v1.2.103、双服务器在线、substrate 完好（demo 登录直接可用）。

**P317 波次（[计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-27_P317.md) 已存 docs/）：**

- **审计核心结论（正面）：** P316 的 C1 disarm 在**所有车道上验证为干净** —— 正常车道在 savepoint 内解除武装；异常车道的 savepoint 回滚同时取消武装与解除；生产代码中无其他位置武装该对；c1/c1b fixture 符合 schema、无跨测试顺序依赖；徽章算术 5293+1395+86=6774 精确。
- **D1（MEDIUM，本波核心——P316/C2 修复丢失的一半）：** 第一段 b1 重写脚本在 b1c 锚点上断言失败、**写入之前中止**，导致 b1 的 docstring + 断言仍携带虚假声明 “(without the pair the INSERT was refused check_violation)”。本次落地 —— 文件中虚假声明清零，测试保持绿色。
- **D2/D3/D4/D5：** CHANGELOG 3.136.0 的 “b1/b1c 重写” 声明现在为真；重钉条目尾随求和 5292+1=5293（内部一致）；worklog Session 640 的陈旧行同步；poster 可见标签 “remediation plan (P315)” 连同整个波次单元族 → P317。
- **无新测试**（本波为 docstring/单元格诚实性修复）—— 计数保持 5293/1395/86/6774。
- **门禁：** 裸 ruff 干净、mypy 双 ratchet GREEN（3428/3428）、vitest 1395/1395、tsc 0、`.env.example` 零漂移（仅 DB_HOST 占位符）、89 项钉族测试全绿、**最终全量套件 5293 passed / 0 failed**。
- **移动端导航（重点检查项）：** 375×812 live 实测 —— 抽屉开、Escape 关、aria 正确 —— **无 Tailwind v4 bug（第 83 次连续验证）**；4 张 P317 截图 PIL 验证存 `docs/screenshots/`。
- **语料库重钉：** manifest **P317/session_642**（计数保持）、版本单元 3.137.0 + skill 2.91.0 + CLAUDE 2.201.0、CHANGELOG 3.137.0、poster/z-sandbox/dev-sandbox 标签全部同步。

**提交与推送：** commit **`d1b03d32`**（D1-D5 全部修复 + 全部语料单元 + worklog + session_642 + 4 截图）经 SSH wrapper 推送 main（**远端确认，密钥已销毁，工作树干净**）。终测套件在推送后完成确认：5293/0F。

## 无遗留项

本波无未完成项。P316 的经验教训已体现在流程里：本波的每个锚点写入都带 `assert` 确认 + 落地后 grep 复核，防止再次出现“脚本中止但以为已写入”的静默丢失。
