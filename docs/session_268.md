I'll continue the autonomous remediation session for the ledgersg repo. Let me set up the task plan and start by checking the workspace state.
Continuing the standing sprint — now **session 267 / P125**. Checking workspace survival and pulling the user's `session_267.md` commit.
The workspace survived (fourteenth consecutive session) and the pull brought `session_267.md`. Reading it, then setting up the P125 sprint.
`session_267.md` is my P124 narrative log — this is **session 267 / P125**. Setting up the sprint: baselines first, then re-validating the register's top item (the fallback-row exclusion/gating legs).
`mobile-nav` 已从错误的目录运行（脚本位于代码库根目录）。正在正确地重新运行它并读取 P120 上下文。
移动端导航：**17/17 —— 连续第 76 次判定：无 TailwindCSS v4 bug**。TSC 为 0。我正在阅读审计中关于排除/门控的确切建议。
我正在完整阅读审计 2 中 H-02 的调查结果，以获取其具体的修复建议。
H-02 的其余阶段包括："excluding fallback rows or gating behind REVIEWED, adding a regression test, and backfilling history"（排除回退行或在 REVIEWED 之后设置门禁，添加回归测试，以及回填历史记录）。我正在读取 compute SQL 和 return 生命周期，以设计切实可行的方案。
只有当文档货币为非 SGD 时，回退机制（fallback）才是错误的。我正在检查文档货币列以及返回生命周期转换。
我正在阅读生命周期转换，并检查文档表中是否存在 `currency` 列。
`P108 gate` 正是本次冲刺（sprint）要参考的核心模式。我正在检查文档是如何携带货币的（即 `P82/P95` 盖章逻辑是如何区分 `FX` 的）。
找到了 stamping site。我正在阅读 `journal_service` 中的 `doc_rate` 逻辑。
我正在寻找 `doc_rate` 的来源（文档的货币解析）。
全貌已汇集：文档带有 `currency`+`exchange_rate`；对于 SGD 文档，fallback 是正确的（汇率 1.0），因此 backfill 可以安全地仅对 SGD 行进行 stamp，而 gate 将覆盖真正 FX 的部分。我正在检查模型字段、schema ladder 的 rung 结构以及 pytest 基准。
**Baseline：pytest 2059 (59.35s)** —— 与 P124 一致。正在更新计划，并阅读阶梯（ladder）和 P120 测试模式。
正在读取 §13 阶梯和 P108 review-gate 测试文件（file gate 测试的模式）。
P108 模式非常适合本次冲刺。正在检查 ladder 的 rung 放置位置，以及开发数据库的实际未标记行（unstamped-row）存量。
socket path 有误 —— 正在定位正确的路径。
开发数据库（dev DB）中没有未打戳（unstamped）的行（substrate 已完全打戳）—— backfill rung 是针对旧版（legacy）主机的补救措施，而不是开发数据。我正在检查 schema-version 门控以及回填将进行打戳的具体列。
所有部分已确认（10 个 version-gate 文件，三个 base_* 列）。正在撰写 P125 计划。
计划已保存。我正在优先编写两个 RED 测试文件——即 gate 和 backfill 测试套件。
Now the backfill RED suite.
正在运行这两个 RED 套件。
正在检查 RED 细节 —— 3 个错误表明我的 backfill 测试文件中存在 fixture 不匹配。
门（gate）呈红色，且带有固定引脚；回填（backfill）fixture 需要字典模式。我正在检查 P120 文件的用法。
正在将回填测试夹具修改为字典模式。
**RED 已完成：门 2 个失败 + 3 个 pin，回填 5 个失败。** 现在进入 GREEN —— 首先是 `file_return` 中的门。
现在进行 schema v1.2.25 的升级——即 §13 ladder UPDATE、header bump 和 changelog 条目。
P106c 是完全一致的先例。我正在插入 v1.2.25 版本。
**绿色：10/10。** 全套测试中的影响范围判定——版本控制步骤即将进行。
预期的步骤：10 个版本控制点 + §13 文档漂移控制点。我正在逐一更新。
两个门没匹配上。我正在仔细检查它们的精确断言。
P110 实际上已经落地了（只有其提示信息过期了）。P91 门控希望将 v1.2.25 步骤记录在 DEPLOYMENT 的第 13 节中——这是一个实际的步骤。我正在读取这两个文件。
DEPLOYMENT 的 §13 阶梯需要 v1.2.25 步骤。我正在阅读 ladder 的末尾，以便按相应风格将其附加进去。
阶梯采用降序排列（最新优先）。正在顶部插入 v1.2.25 档位，并修复 P110 消息。
正在将 v1.2.25 ladder 条目插入至最上方，并修复 P110 的过期提示信息。
**完整测试套件通过：2069**（新增 10 个）。正在运行 pytest 2 + 质量门禁 + 语料库更新。
现在开始进行 corpus 的更新（backend 2069 / badge 3072）以及各个层面的更新，此次基于已验证的准确字符串（基于经验教训）。
README 状态已更新。剩余部分：架构文档、DEPLOYMENT，随后是文档批次。
Doc-truth gates 27/27。在 pytest 2 完成的同时，我正在运行 web verification stack。
**Vitest 922/922, TSC 0, eslint clean.** Now the e2e pair.
**Pytest 2 次：2069 (69.65秒) — ×2 全部通过。E2e 运行 1：81/81。** 正在进行第 2 次运行 + mobile-nav。
**E2e：81/81 ×2。Mobile-nav：17/17 — 第 77 次连续判定：无 TailwindCSS v4 bug。** 矩阵已全部通过。接下来进行截图。
Screenshots 1240-1247 pixel-verified. Now the docs batch.
正在检查 README 中的 Backend 行，以进行版本更新。
所有门均已通过。正在编写工作日志条目和 session_267 最终日志。
现在进行最终的 commit 和 push。
The Session 267 / P125 sprint is complete and pushed. Final report:

## Session 267 / P125 — the fallback-filing REVIEWED gate + the SGD history backfill — pushed to `main` @ `5993cad0`

**Push:** a clean fast-forward `06000fb3..5993cad0` via the SSH wrapper (remote verified `refs/heads/main @ 5993cad == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the fourteenth consecutive session), so the stack needed no rebuild.

**The remediation — audit 2's H-02 final legs ("excluding fallback rows or gating behind REVIEWED, adding a regression test, and backfilling history"), TDD RED-first (+10 backend tests, 2059 → 2069; schema v1.2.25, 35/117 unchanged):**

- **The seam:** P120 made the fallback loud (the count), P124 surfaced it (the panel note) — but the filing path was unchanged: a return riding legacy fallback rows could still be filed straight from COMPUTED with no human review.
- **The gate:** `file_return` now refuses a plain filing when the stored `legacy_fallback_rows > 0` and the status is not REVIEWED — the P108 house pattern (the review transition is the explicit human acknowledgment). Satisfiable two ways: review the return, or re-stamp + recompute (the count shrinks to 0 and the plain path reopens). The count-0 normal case is unchanged.
- **The backfill (schema v1.2.25):** the §13-ladder rung stamps `base_*` for unstamped lines on **SGD** documents — the provably-correct 1.0 rate (`line_amount` IS the SGD base; idempotent by construction). **FX rows are deliberately not stamped** (the historical rate is unknowable post-hoc — those stay governed by the count + the gate, the honest conservative cut). The dev DB was verified live to be fully stamped (0 unstamped rows), so the rung is exactly the audit's "backfilling history" leg for legacy hosts.
- **The TDD discipline:** RED (the gate's 2 refusal failures + 3 design pins; the backfill's 5 — the schema anchor pin + semantics) → GREEN 10/10. The blast radius was exactly the expected 11 in-steps (the 10 schema-header version gates + the §13 doc-drift gate — DEPLOYMENT's upgrade ladder now documents the v1.2.24 → v1.2.25 step).

**Your mobile-nav question:** working as expected — **17/17, the 77th consecutive verdict: NO TailwindCSS v4 bug**.

**Verification matrix (all green):** pytest **2069 ×2** · vitest **922/922** (web untouched) · tsc 0 · eslint clean · ruff **0 tree-wide** · mypy **684≤823** · **e2e:full 81/81 ×2** (both first-run clean) · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (badge **3072** = 2069 + 922 + 81) · Docker static gates 14/14 · doc-truth gates 27/27 · env sweep zero drift · screenshots **1240-1247** pixel-verified.

**Docs batch:** the P125 plan, CHANGELOG, the manifest + all six corpus surfaces, the README Backend row (v0.8.9 / 2069 + the P125 note), the AGENTS/CLAUDE heads (CLAUDE 2.122.0), DEPLOYMENT (the P125 revision preamble + the §13 ladder's v1.2.25 step), the API guide 3.59.0 (the file endpoint's new 400 contract), both posters, the sandbox skill §8 numbers, the `.env.example` P125 re-verification entry, the worklog, and the session_267 log.

Report copies: [P125_SESSION_267_SUMMARY.md](/home/z/my-project/download/P125_SESSION_267_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P125.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P125.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `5993cad0`).
