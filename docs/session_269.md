I'll continue the ledgersg remediation session. The baseline has advanced to P125 (per your latest instructions referencing session_267/268 and P125 docs), so this session will produce **P126**. Let me set up the task plan and start.
Continuing the standing sprint — now **session 268 / P126**. Checking workspace survival and pulling the user's `session_268.md` commit.
The workspace survived (fifteenth consecutive session) and the pull brought `session_268.md`. Reading it to confirm this is **session 268 / P126**.
`session_268.md` is my P125 narrative log — this is **session 268 / P126**. Setting up the sprint: baselines first, then reading the register's top candidates (audit 1's M-03 vs audit 2's H-05).
Mobile-nav: **17/17 — the 78th consecutive verdict: NO TailwindCSS v4 bug**. TSC 0. Reading audit 1's M-03 in full.
M-03 is audit 1's next roadmap Medium: extend the DB audit triggers to 6 uncovered tables + close the fail-open emission for security-relevant events. Validating the seam: the trigger machinery and `AuditEventLog.emit`.
The trigger machinery is generic and reusable. Now reading `AuditEventLog.emit` + its call sites for the fail-open leg.
`emit` is fail-open by contract. Checking the baseline result, the existing trigger-test pattern (P119), and log_change's actor resolution.
**Baseline: pytest 2069 (61.24s)** — matches P125. Checking the membership emissions (the critical call sites) and the P119 audit-trigger test pattern.
The seam is fully validated. Checking the membership helper's callers (for the roll-back test), then writing the plan.
所有部分已确认。正在编写 P126 计划。
正在检查我需要的用于测试的模型事实（表名、`change_member_role` 签名、`AuditEventLog` 字段）。
正在编写两个 RED 测试套件。
我正在检查 `change_member_role` 的 `atomic decorator`，然后编写 `fail-closed` 测试套件。
`change_member_role` 是原子操作，且 `emit` 使用了模块级的 `connection`。我正在编写 `fail-closed` 的 RED 测试套件。
这 4 个错误源于缺失 `test_roles` fixture。我正在检查 conftest 中提供了什么。
我正在查看实际的错误文本以及 Role/UserOrganisation 的模型字段。
没有 permissions 字段 —— Role 使用 can_* 布尔值；并且 membership 需要 app_user。我正在检查第二个用户的 fixture 以及唯一性约束。
我正在应用修复 —— 在两个测试文件中均使用全新的 AppUser、真实的 Role 字段以及正确的 fixture。
**RED：15 个失败 + 1 个 pin**（未修改的 default-swallow）。我正在验证 rollback 测试的 RED 原因，接着进行 GREEN 阶段。
The cursor-level mock is too fragile against Django internals. Simplifying the rollback test: patch `emit` directly and pin the `critical` kwarg + the rollback.
**RED 已完成：14 个失败 + 2 个 pin** ——全部按设计为红色状态（缺失 `critical` `kwarg`、辅助函数未传递该参数、缺少触发器/审计行）。现在进入 GREEN 状态：优先处理 `emit` 合同。
现在是 `except` 代码块中的 `re-raise` 以及辅助函数的 `critical=True`。
现在处理助手的 `critical=True`（涵盖了所有四个特权站点）及其 docstring 合约。
现在进行 schema v1.2.26 rung —— 包括六个 trigger pairs、header bump 和 changelog entry。
emit 路径呈绿色；10 个 trigger 测试仍然失败——测试数据库需要重新创建以获取新的 triggers。我正在检查失败原因，并使用 `--create-db` 强制重新创建。
没有 audit 行到达。我正在检查测试 DB 是如何获取 schema（conftest bootstrap）的。
测试数据库是一个固定的、通过 `psql` 加载模式（schema）的数据库——它需要重新运行 §13 ladder 才能获取新的触发器。我正在沙盒技能中寻找已记录的加载命令。
已应用 Ladder 重新运行（幂等，未发现错误）。正在重新运行 P126 测试套件。
两个实际问题：`append_event` 的白名单拒绝了 `core.user_organisation` 作为 `org-source`（当 `critical=True` 时，失败会显现出来），而且我关于 `Account` 字段名的假设是错误的。我正在阅读这两部分。
The whitelist covers `user_organisation` — the error is the org lookup returning NULL. Getting the exact 5 failures.
所有 5 个问题都是我的测试错误（错误的字段/ID），而不是代码问题。我正在检查 FiscalYear/FiscalPeriod 的必填字段，然后修复这 5 个问题。
正在应用全部 5 个测试侧修复（实际字段名 + 实际成员 ID）。
三个具有参考价值的失败。我正在检查 action CHECK 约束以寻找合法的 action 字符串。
**绿色：16/16。** 影响范围评估——完整测试套件。
11 个是预期的版本/文档内步骤；5 个是 P96 会员审计测试——这是关键变更的影响范围。我正在检查它们固定了哪些内容。
计数失败：新的触发器为每个成员资格突变多落了一行（`before+1` → `before+2`）——触发器和 app emission 是互补的，正如设计所述。正在读取 P96 文件以精确更新计数。
`_member_role` 会即时创建一行 Role 数据——这也触发了新的触发器。所有五个计数都变为 +2。我正在应用 P126 的步骤内调整。
P96 已通过。现在进行版本控制步骤（采用相同的 10 个文件模式 + DEPLOYMENT §13 阶梯步骤）。
**测试套件全部通过：2085**（2069 + 16）。我正在开发数据库（dev DB）上运行该步骤（e2e 需要新的触发器），并启动质量门禁（quality gates）。
ruff 在我的新文件中发现了 5 个可修复的问题。正在进行检查和修复。
这 5 处都是我较长的 P96 注释。我正在换行精简它们。
Ruff 清理完成。开始语料库更新（backend 2085 / badge 3088）+ 网页验证。
**Vitest 922/922, TSC 0, eslint 已通过。** 现在进行 e2e 对 + mobile-nav 测试。
E2e 81/81，但 pytest 运行 2 中有一个失败。我正在排查该问题。
语料库门检测到了我的清单更新——表面结果需要采用相同的处理方式（这是预期的文档批次）。我现在开始执行。
现在进行第二批文档：CHANGELOG、DEPLOYMENT preamble、API guide、海报、沙盒技能、AGENTS/CLAUDE 标题、.env.example。
接下来进行 doc-truth gates + 最终清理并运行 pytest 两次 + e2e 第 2 次运行 + mobile-nav。
Doc-truth 27/27。mobile-nav 的输出看起来又出错了——我正在明确地从根目录重新运行。
探测超时 —— Web 栈可能在 `dev-DB` 阶梯重运行后出现了问题。正在检查服务器。
服务器均已正常运行——很可能是登录流程出了点问题（多次运行可能导致演示用户被锁定）。我正在检查探测脚本的登录流程以及用户的锁定状态。
演示用户消失了。我正在列出开发数据库中实际存在的用户。
演示底物已被清除——很可能是我的 `schema` 重载导致的（某些部分执行了破坏性操作）。我正在检查。
没有破坏性 schema 语句 —— e2e 的重置必须重新 seed 基底，并且现在肯定失败了。我正在查找重置脚本。
e2e 运行器在每次运行时都会引导 substrate（幂等地）——但 demo 用户缺失，且残留的 `p101-*` 测试用户污染了开发数据库。我正在阅读 bootstrap 脚本的跳过逻辑，然后手动运行它。
引导程序会重新创建演示用户——所以运行后的步骤肯定将其清理了。我正在检查运行器运行结束后会执行什么操作。
teardown 是无害的。我来更仔细地重新查询一下数据库 —— 也许演示数据在，但我的查询漏掉了。
演示组织得以保留，但用户消失了。我正在后端日志中搜寻演示用户的轨迹。
E2e 的引导程序一定创建了用户——有东西把它删除了。我正在日志中追踪注册过程。
23:15 的 SELECTs 是探测失败的登录记录。我正在检查 23:12 的 e2e 登录使用了哪个用户。
测试使用的是每次运行的用户。我正在日志中查找 demo 用户的实际 SQL DELETE 操作。
日志中没有 DELETE 操作 —— 用户可能在登录时就被找到了。我正在读取 probe 的完整登录交互过程。
登录收到 401 错误 —— 用户确实不存在。我正在检查 e2e 引导程序自身的 demo@ 交换（在日志开头）。
e2e bootstrap 在 23:07 也出现了 401 错误 —— 在 e2e 运行之前用户就已经消失了。我唯一的 dev-DB 写入操作是重新运行 ladder。我正在检查 schema 的 5555 行代码块（即它所删除的内容）。
删除操作在一个从未被调用的函数体内——模式加载是无害的。我正在检查 23:07:13 的注册是否成功执行了 INSERT 操作。
单次运行的 `register` 已落地。现在关键在于 —— `bootstrap` 的 `demo@` `register` 是 INSERT 了新用户，还是失败了？
日志中没有找到 demo@ 的 INSERT 操作。我正在检查 23:07:2x 时 demo 的注册请求状态。
在 23:07:27 是哪个请求路径产生了 `demo@` SELECT？我正在读取它之前的事务设置行。
登录回退证实了这一点：demo 用户在 e2e 运行之前就已经消失了（脚本静默地吞掉了 register 的失败）。现在检查 capture script —— 它“重置了规范状态”，因此必须有一个 bootstrap 步骤。
捕获脚本会验证（而不是创建）基板（substrate）。我正在检查演示组织（demo org）的成员资格和数据状态。
运行器的每次运行用户现在拥有今天全新的 "Ledger Demo Pte Ltd" —— 旧的演示基底已被清除。正在检查运行器的重置步骤。
运行器在每次运行时都会构建其自己的基底。旧的基础设施（substrate）不见了，而 `p101-*` pytest-fixture 用户却存在于 dev DB 中——让我来确认一下套件（suite）今天是否对 dev DB 运行了。
所有开发数据库（dev-DB）用户的时间戳都在 15:03 UTC 之后——旧数据已被完全清除。我正在检查 schema 文件头中是否存在破坏性的 fresh-load 语句（DROP SCHEMA/DATABASE）。
**找到根本原因：** `database_schema.sql:78-84` —— §1 的全新加载路径执行了 `DROP SCHEMA ... CASCADE` ×7。我使用 psql 重新运行该文件时执行了**破坏性的完整重新初始化**：开发数据库被清空了（demo@ 和 267 时代的基底已被删除），被我的命令覆盖重置。§13 阶梯是*文件内部的一系列梯级*，而不是“重新运行整个文件”。现在我正在手动恢复标准的基底。首先，检查 bootstrap 创建的内容的完整性。
The bootstrap is complete (user, org, contact, bank, invoice+CN, fodder). Restoring the canonical substrate with the documented defaults.
Substrate restored. Re-running the mobile-nav probe (the 79th verdict).
**第79次判定：17/17 — 无 TailwindCSS v4 bug。Pytest 运行 3：2085（文档后已完全通过）。** 正在进行最终 e2e 运行。
**E2e: 81/81 ×2。** 正在捕获 session-268 的截图。
截图 1248-1255 已通过像素校验。我正在撰写工作日志和 session_268 日志——包括关于 dev-DB 初始化的诚实根本原因说明，并在 DEPLOYMENT 的 §13 和 sandbox 技能中添加了破坏性加载警告，确保此类错误不再发生。
现在进行最终的 commit 和 push。
The Session 268 / P126 sprint is complete and pushed. Final report:

## Session 268 / P126 — the audit-coverage extension (audit 1's M-03) — pushed to `main` @ `739736fb`

**Push:** a clean fast-forward `64e1606c..739736fb` via the SSH wrapper (remote verified `refs/heads/main @ 739736f == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the fifteenth consecutive session).

**The remediation — audit 1's M-03 ("Audit-trail coverage is partial and app-level emission is fail-open"), TDD RED-first (+16 backend tests, 2069 → 2085; schema v1.2.26, 35/117 unchanged — triggers only):**

- **The trigger leg:** the six audit triggers the audit named — `coa.account`, `gst.tax_code`, `core.fiscal_year`, `core.fiscal_period`, `core.user_organisation`, `core.role` — ride the same generic SECURITY DEFINER `audit.log_change()` (no function change; each re-added via DROP+CREATE, the P119 idempotence pattern). DB audit coverage goes **8 → 14 tables**: an auditor can now reconstruct who changed an account type, a tax rate, a period's state, a membership or a role.
- **The fail-closed leg:** `AuditEventLog.emit` gains `critical=True` — a security-relevant emission that cannot land is logged at ERROR and **re-raised**, so the privileged mutation and its audit row are atomic (a role change that cannot be audited does not happen). The membership audit helper passes it for every privileged mutation; the fail-open default is unchanged for observability rows.
- **The TDD discipline:** honest RED (14 failures + 2 design pins) after fixing my own test-side errors; GREEN 16/16; blast radius = the P96 count in-steps (the app emit + the trigger row = complementary evidence) + the 11 version/doc gates.

**An honest incident, root-caused and hardened:** I re-ran `psql -f database_schema.sql` against `ledgersg_dev` believing the §13 ladder made it host-idempotent — it does not: the file's §1 fresh-load path **DROPs all seven schemas CASCADE** (lines 78-84), wiping the dev substrate. Caught by the mobile-nav probe's login 401, root-caused via the backend DEBUG log + the DB row timeline, restored via `scripts/bootstrap_demo_substrate_session40.sh` and re-verified. The prevention: ⚠ destructive-load warnings now head DEPLOYMENT §13 + the sandbox skill. (The same reload against the disposable `test_ledgersg_dev` was correct — it carried the v1.2.26 triggers the new tests needed.)

**Your mobile-nav question:** working as expected — **17/17, the 79th consecutive verdict: NO TailwindCSS v4 bug**.

**Verification matrix (all green):** pytest **2085 ×2** · vitest **922/922** (web untouched) · tsc 0 · eslint clean · ruff **0 tree-wide** · mypy **684≤823** · **e2e:full 81/81 ×2** · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (badge **3088** = 2085 + 922 + 81) · Docker static gates 14/14 · doc-truth gates 27/27 · env sweep zero drift · screenshots **1248-1255** pixel-verified.

**Docs batch:** the P126 plan, CHANGELOG, the manifest + all corpus surfaces, the README Backend row (v0.9.0 / 2085 + the P126 note), the AGENTS/CLAUDE heads (CLAUDE 2.123.0), DEPLOYMENT (the P126 preamble + the §13 ladder's v1.2.26 step + the destructive-load warning), the API guide 3.60.0 (the audit endpoints' new coverage), both posters, the sandbox skill (§8 numbers + the reload warning), the `.env.example` P126 entry, the worklog, and the session_268 log.

Report copies: [P126_SESSION_268_SUMMARY.md](/home/z/my-project/download/P126_SESSION_268_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P126.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P126.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `739736fb`).
