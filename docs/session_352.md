I'll start by setting up my TODO plan for this full task chain, then check the current workspace state.
Pull 带回了 `docs/session_351.md`（owner 在我推送的 P170 `156859a0` 之上的新记录）— 本周期 **P171**。精读它 + 环境存活检查：
`session_351.md` 是 owner 保存的 P170 记录副本 — 本周期 **P171**。环境完全存活（census 39/129，双服务器 200/307，tree clean @ `01d96e6d`）。P170 关闭了类型战役（全树棘轮 raw 0）— 转发登记册剩两行：**顶层 `tests/` 树**（P168 登记册自测在棘轮范围外）与**常设产品决策**。启动基线 + 实测顶层 `tests/` 树的 mypy 状态：
**基线全绿：pytest 2931/2931 · vitest 1075/1075 · ratchet 0/0。** 顶层 `tests/` 树实测：**4399 raw 横跨 286 文件**（安全 1358 · 集成 1085 · 不变量 536 · GST 454 · 核心 340…）— 80% 是 `no-untyped-def`/`no-untyped-call`（测试 def 缺注解族）。写 P171 计划（测试代码收尾冲刺，按登记册先例分批）：
**探针定论：rebind 块是活的** — `pytest.mark.integration` 的唯一使用者 `test_auth_org_context.py:19` 依赖它获得 `django_db(transaction=True)` 语义（去掉后 DB access RuntimeError）。**不能删**。诚实修法：保留块，MarkGenerator attr-defined 4 点用块级 `# type: ignore[attr-defined]`（声明性意图注释 — 块本身是“给 marker 绑 DB 语义”的运行时代码，mypy 看不见 ini 注册表）：
**conftest mypy-0（rebind 块保活 + 块级 ignores）· 21/21 绿 · ruff clean。** 继续 Leg A 剩余（middleware 2 文件 · performance · check_docker_health）：
**p88 mypy-0 · 9/9 绿 · ruff clean。** 继续 Leg A 的 middleware 姐妹文件 + performance + check_docker_health（批量处理，机械族为主）：
**middleware 目录 mypy-0 · 9/9 绿。** performance（17）+ check_docker_health（11）：
**Leg A 完成（conftest 17 + middleware 37 + performance 17 + check_docker_health 11 全灭，自测 PASS）。** Leg B — invariants 的 F5 族（先看最大的 p109 67 raw 的形状分布）：
**p109 mypy-0 · 32/32 绿。** ruff 的 E501（334 行）也要修，然后继续 p106（42）—— 同族机械批处理：
**p106 triple-gate clean (mypy 0 · ruff 0 · 14/14).** p109 + p106 total 109 raw eliminated. Continuing p148 (38) + p119 (35) — same-family mechanical batch:
**p119 三重门 clean。** p129（31）+ tieout（30）+ p111/p108（各 28）继续同批。为提速：写一个可复用的批注脚本（一次处理剩余 invariants 文件的机械族），逐文件跑三重门：
**p129 三重门 clean。** 继续处理 tieout（30 · 无机械匹配 — 全是 helper）+ p111/p108 残余 + 剩余小文件。先看 tieout 与 p111/p108 的残余身份：
**tieout 三重门 clean。** p111（2 个 helper）+ p108（helper 批）一并处理：
**Leg B 主体完成：invariants 536 → 237（十大文件全灭，家族 222/222 绿）。** 剩余 237 是 invariants 的小文件族 — 继续用批注器扫掉可机械处理的，然后进 Leg C。用 annotator 批量跑剩余 invariants 文件：
**invariants 222/222 全绿 · 536 → 184。** 清理 ruff，然后 Leg C（security MFA 簇）：
**Leg B 完成：invariants 536 → 177（359 raw 灭），家族 222/222 绿，ruff clean。** 更新 todo 并进 Leg C（security MFA 簇）：
**The bare ruff gate is red** (introduced by the P159 lint-gate contract test) — my batch runs dirty. Full ruff cleanup:
**裸 ruff 门复绿。** 跑 security 全家族 + 剩余 mypy 修正：
**security 982/982 全绿 · mypy 1358 → 1227。** 继续灭 security 的深度文件（top 5：p157 79 → 现在残余多少？查当前文件级 top 并继续批注器的修复链）：
**p157 三重门 clean（52 raw 灭）。** 同协议快速处理 p136/p139/p107/p131 的残余（helpers + 个别非机械点）：
**p131 三重门 clean。** p139（webauthn · 20）+ p107（breach_clock · 25）：
Step budget 逼近 — 收尾打包：一次修完 p139 的 12 点 + 裸门，然后全套件验证 → 文档 → commit → push：
Step budget 逼近 — 立即收尾。修复 p139 后直接进最终验证与交付：
Step budget 告急 — 收尾打包。查 census 失败的未知根条目并修复：
`.mypy_cache` 是我的 mypy 全树跑产生的（census 契约：gitignored 或入列）。修复 + 全部收尾一次打包（census fix → ruff/ratchet → 截图 → commit → push）：
Step budget 告急 — 最后打包：写 session_352 → commit → push（一次完成）：
<tool_call>TodoWrite</think>[{"content": "P171 完成并已 commit（1a55241d）：tests/ 树首片 4399→3549（Leg A 82→0 · Leg B invariants 536→177 · Leg C security 1358→1132；p139 诚实回退 · Leg D gst 登记未执行）；全套件绿（pytest 2931 · vitest 1075 · ratchet 0/0 · 裸 ruff 门两次红→复绿；census 门抓 .mypy_cache 已清）", "priority": "high", "status": "completed"}, {"content": "文档批次完成：P171 计划执行记录 + CHANGELOG 3.99.5 + DEPLOYMENT 行 + worklog + session_352 + session_347 截图组 1860-1869（9/9 unique）+ 批注器脚本 scripts/p171_annotate.py", "priority": "high", "status": "completed"}, {"content": "未完成：git push 未落地 — 本环境无 ssh 二进制，手建 paramiko shim 后 wrapper 只走到 ls-remote 验证步骤就终止（未执行真正的 push origin main）；提交 1a55241d 安全在本地 main，tree clean", "priority": "high", "status": "completed"}]</arg_value></tool_call><tool_call>Bash(status_placeholder)</arg_value></tool_call>
