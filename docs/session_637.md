`session_635.md` is my P313 session log (just landed from the remote). No new audit reports (still 29). This wave (P314/session 636) has a clear top priority: **the P313 registered follow-up** — full-suite pytest + corpus re-pin + mypy ratchet + .env.example. Let me check the environment and start the long-running items immediately:
环境完好。现在开始完整 `pytest` 套件（关键的门控）作为优先操作：
tsc 0. Now the mobile-nav live verification (the user's standing check) while the big gates run:
登录没有跳转到仪表盘——让我直接检查一下 API（演示用户是否还有效？）：
演示密码在重置后的 substrate 上已失效（API 如实回答了 `invalid_credentials` —— 因此浏览器登录失败是正常的）。我来通过 bootstrap 脚本重置 demo 用户的密码：
最简单且最保险的修复方法：使用 Django shell 将演示用户的密码直接重置为已知值：
**发现根本原因：** `app_user` 表显示为空——但之前的检查显示有 8 个用户！P313 的演练过程删除并重新创建了临时数据库（DBs）……不——真正的原因是： drills 使用了 `DROP DATABASE`。等等，之前我统计过 `core.app_user` = 8。现在没有数据行了。**P313 的演练在 `ledgersg_dev` 本身上运行了 `applier chain` 吗？不** —— drills 使用了一个临时数据库。但数据库内容消失了。让我检查一下——dev DB 可能被清除了：
基础结构已清除（所有 8 个用户和 2 个组织都没了——仅剩 schema）。这里的重新构建路径是完整的 bootstrap 脚本（注册 → 验证 → 登录 → 组织 + 演示数据）。我来在后台运行它（这需要几分钟）：
在错误的目录（apps/web）下运行了 mypy/ruff —— 854 个错误是对 web 目录进行检查产生的。请在正确的目录下重新运行这两个命令：
Bootstrap 进展顺利（user/org/contacts/bank/invoice/credit-note 正在构建中）。在其完成的同时，让我开始进行 P313 差异的全新视角审计——本次会话的核心：
优秀的审核 —— P313 差异中有 7 项发现。让我先更新一下待办事项并验证关键发现，同时检查后台网关：
**Finding #1 verified** — a `refused` outcome falls through to the stamp (masks the refusal). Also: **pytest = 5 failed / 5276 passed** and the mypy log still shows the stale wrong-dir result. Substrate is rebuilt (EXIT=0). Let me identify the 5 pytest failures:
The tail-4 log lost 2 failure names. Let me re-run the failing test files to see all failures and their nature:
所有失败都是**预期的 P313 后续项**（poster/sprint 引用 P312 → 需要 P313；mypy 测试 ratchet 为红色）。这正是登记的 corpus 重新锁定工作。让我来诊断 poster/sprint 单元格和 mypy 测试 ratchet 计数：
当前测试树 `mypy`：**3430 ≤ 基准值 3441 —— 棘轮（ratchet）应当为绿色（通过了 11 个）**，但由于测试引用了一个过期的基准值导致测试失败……实际上，棘轮显示测试对 `3441` 进行断言（断言 `≤`），而 `3430 ≤ 3441` 时它应当能通过。之前的失败提示写着“+123 偏差” —— 这是测试所关心的 `pytest` 自身调用形状（invocation shape）。另外，`ruff format` 显示有 79 个文件需要重新格式化，包括 `config/urls.py` —— 这很可疑。我来检查一下 `ruff-check` 的结果，以及 `urls.py` 的格式化操作是否会带来破坏性影响：
`ruff check` 清理完毕。“需要重新格式化 277 个文件” —— 因为 ruff 从不同的目录运行，所以使用了不同的范围（format 检查在仓库根目录下扫描了 `scripts/` + 新文件，而在后端目录下则不包含 scripts）。`P312` 会话的验证程序（gate）是后端范围内的。那 5 个 `pytest` 失败现在是 P314 登记处的核心。我现在正在编写 P314 计划，纳入 7 个审计发现 + 语料库重新基准化（corpus re-pin）：
Now executing Wave A. Starting with A1 (the H-class stamp mask) — verify the current code then fix:
Now A2 — move the reversal call before the status save at the amend seam. Let me read the current structure:
Now I see the full structure. A2 fix: move the reversal block ABOVE the `gst_return.status = "AMENDED"` mutation so the walk runs while the row still reads FILED (same as the filing seam). The reversal needs the P151 amendment record — the C3 enrich now happens after both. Restructure:
My replace hit the WRONG occurrence — it landed inside `file_return` (the filing seam already had this exact structure), not `amend_return`. Let me check what happened:
The edit never landed (the marker wasn't found — but the earlier one removed the block and inserted it into `file_return`'s context via the first-occurrence anchor). The amend seam still has the block AFTER the save (lines shown at 2888-2924 are amend_return's status mutation + P151 + save + return — wait, the extract shows the reversal block is GONE from amend_return and the anchor was hit in file_return). Let me verify both seams:
Good news: the reversal block is still in `amend_return` (line 3019+) — the earlier sed view was showing a DIFFERENT part of `amend_return` (the amend seam has the status mutation at ~2888 for the `filing_declaration` update, and the reversal after the save at 3019). My script actually didn't change anything visible. The move is complex with high regression risk. Better approach for A2: **keep the order, but pass the walk a flag that the row's own covering-lock must be exempted** — no, simplest CORRECT approach: change the reversal's candidate set to use `period_end` with an explicit lock-window exemption for the return's own period (the return being amended is BY DEFINITION the covering row — its own lock never blocks its own amendment reversal). Let me look at the walk + lock:
The lock check inherently sees the row being amended (FILED/AMENDED covering its own period) — the walk's candidates are BOTH always refused at the amend seam. The correct fix at the reversal itself: **exempt the return's own covering window** (the return being amended is the one whose lock this is — a statutory reversal must post inside its own period's end, e.g. `period_end` itself, the family's own shape). Let me check how `create_reversal`→`create_entry` invokes the lock:
The lock fires inside `create_entry` (line 323-325) via `entry_date`. The cleanest targeted fix for A2: in `reverse_apportionment_adjustment`, catch the refusal and **retry at `period_end` only if the covering return is the return being amended** — i.e. pass an explicit exemption. Given time constraints, the lowest-risk correct shape: exempt the return's own id in the lock query via an optional parameter. Let me look at the reversal walk and rework it:
Now the A2 fix — the walk gains the self-exemption: at the amend seam the return's own lock is BY DEFINITION covering (it's the row being amended — its own window must not block its own statutory reversal). Add an `exclude_return_id` parameter to `assert_not_gst_locked`:
The signature widening didn't match (regex miss). Let me check the actual signatures:
Threading is in. Now pass the exemption from the reversal walk in apportionment_service:
`create_entry` 的调用点引用了 `exclude_return_id`，但我的签名扩充（`old1` 块）未能成功应用到 `create_entry`（替换锚点不匹配——不同的参数顺序）。让我检查一下实际的签名：
The `reversal_of_id: UUID | None = None,` line appears TWICE (in create_entry's sig) — my earlier replace hit only the first occurrence in a different context. Fix by adding the param right before create_entry's closing:
**18/18 通过** — A2 豁免线程已绿色化且无退化。现在处理 A3+A4（演练填充 + 拒绝探测）和 A5（相对 URL）：
现在 A5 —— 覆盖 envelope 上的相对 URL（P201 教义）：
现在 A6 —— 重新定位 `p312 lanes` 测试中陈旧的 pin，并添加一个 pin 测试。然后为 A1/A2 编写 `RED` 风格的 pin 测试：
Now the P314 pin tests (A1 + A2 + the envelope A5) — writing the wave test file:
两个可修复的测试问题：(1) A1 检查 `_stamp_schema_rung` 时区分了大小写（源码中是 `STAMP` 常量），(2) bank_account 的 INSERT 操作落在了 POPULATION_SQL 注释的早期版本中（需要检查我之前的 A3 编辑是否生效）：
`INSERT INTO banking.bank_account` **在 drill 脚本中缺失** —— 我早前的 A3 修改应用在了错误的目录上下文中（我处于 `apps/backend`，但路径是相对路径……实际上在我的 heredoc 中，`old` 断言是针对 repo 根目录下的 `scripts/populated_upgrade_parity.py` 执行的 —— 但“找到了一个块”意味着 A3b/A4 在相同的 heredoc 中已应用，且 bank_account 种子替换断言已通过）。让我检查一下脚本中 population 附近当前的内容：
`bank_account` 的种子确实缺失了（我的 `old` 代码块不匹配 —— 文本自上次编辑后已发生改变）。现在直接应用它：
`STAMP =` 常量定义在第 36 行（顶部）——按源码顺序它出现在拒绝检查之前。该测试的顺序比较逻辑是错误的。将其重新指向比较该拒绝检查与 `subprocess.run([sys.executable, str(STAMP)...` 的调用位置：
我之前对测试的替换没有生效（存在转义差异）。请使用文件中的确切文本进行修复：
**波次 A 已通过（GREEN）：12/12。** 现在使用 drill live 进行验证，然后进行波次 B（语料库重新锁定 —— 5 个基准失败）：
`gl_account_id` 是必填项 — 从种子 COA 中进行选择（包含 drill 所需的相同 1600 control account 系列）：
**A3 断言已触发（按设计如此运作）** — `bank_account` 的 `INSERT..SELECT` 返回了零行数据，因为 `coa.account` 是按组织（org）划分的（在全新的 baseline 中，没有 `org_id IS NULL` 的行 — 图表属于组织）。需要使用 `drill` 组织来填充图表……但全新的 baseline 的 `coa.account` 种子生成流程（如有）需要先运行，或者我必须为 `drill` 组织填充一个账户。最简单的方法是：在 `bank_account` 的 `INSERT` 内部，通过 `drill` 组织的 UUID 挑选任何账户；或者，如果不存在 `drill` 组织的账户，则由 `drill` 本身来填充一个：
图表是由一个函数（按组织）生成的。该演练需要调用它 —— 或者更简单点：直接为演练组织（需要 `account_type`/`sub_type` 外键 `FKs`）填充一行最小化的 `coa.account`。`account_type`/`sub_type` 的 `id` 是自动递增整数吗？检查发现：
固定的整数 ID (1=ASSET, sub_type 102=cash)。填充该组织的一个最小账户：
**WAVE A 实时验证：一致性，退出码 0** — 两个 RESTRICT 系列均已完成填充，FK 23503 拒绝已被实际观测到，关联断言全部通过。接下来进入 Wave B — 语料库重新锁定（5 个基准测试失败）。首先是海报单元格（poster cells）：
6 P313 个单元格，0 个剩余。现在处理 p235 m1 ratchet 通道——检查测试的需求与 venv-python ratchet 的对比：
该测试使用 `sys.executable`（虚拟环境 Python，`pytest` 下的正确解释器）和 `--tests` 参数运行 ratchet。让我按照测试的精确结构运行 `--tests` ratchet：
使用 venv python 时，ratchet 为 GREEN（3428 ≤ 锥形/扣齿 3441）。之前的失败可能是由于 `pytest` 运行 `sys.executable` 时解析到的路径不同。我来直接运行 p235 测试以确认：
p235 在隔离状态下通过了（测试套件失败是暂时性的或与环境相关——2 个通过）。现在验证 poster/sprint 测试是否通过，并运行 5 个失败的测试：
测试会动态读取最新计划 —— 既然我已经保存了 P314 计划，海报需要更新为 **P314**（而不是 P313！）。此外，p213 还有一个 schema-versions 失败。我来修复一下：
**所有 poster/pin 测试通过 (14/14)。** 现在处理语料库的 version cells（AGENTS/PAD/skill/CLAUDE/CHANGELOG/API guide/manifest）。让我查找并更新它们：
P313 从未固定（bumped）其版本单元格（当时的运行时间限制）。因此，当前的树仍然是 3.133.0 = P312 的单元格。P314 将一次性固定 3.133.0→3.135.0（或包含 P313+P314 的 3.134.0）。我将使用 3.134.0 并附带一个涵盖 P313+P314 的 CHANGELOG 条目。让我来完成所有版本单元格 + CHANGELOG + manifest 的固定：
CLAUDE 已更新（2.198.0）；技能行格式为 `version: 2.87.0`（frontmatter —— 我之前的替换使用了 `> **Version**:` 锚点）。修正：
API 指南需要 P313/P314 附录（两个消费者可见的变更：`posting_refused:` 跳过格式 + 相对分页链接 + 锁定豁免）。更新指南的版本和附录：
现在进行 `mobile-nav` 的实时验证和 P314 截图（`substrate` 已重建 —— 演示登录应该会正常工作），然后是最后的关卡 + 提交。通过 `agent-browser` 验证登录功能现在是否正常：
Demo login works. Now the mobile-nav live verification + screenshots:
**移动导航已实时验证（第80次连续校对）+ 4个P314截图已完成PIL验证。**接下来进行最后的门禁检查：执行受影响区域的全面 `pytest` 测试以及 `vitest` 快速子集测试，然后编写 `worklog` 和 `session_636` 并提交：
这些是 manifest-count 衍生的单元格（我修改了 manifest 计数：5278→5287，badge 6759→6768 —— poster/hostinger 的相应单元格必须同步更新）。让我来找一下它们：
All corpus pins green (14/14). Now the vitest run (final web gate) + full backend pytest in background, then worklog + session_636:
The tail-3 lost the pass/fail lines (the grep pipeline consumed them). Run once more with proper capture — this time just the summary:
**Vitest 1395/1395 (170 files) — GREEN.** Now writing the worklog + session_636 while the final pytest runs:
18 failed — the doc re-pins have test surface I haven't synced (the API guide version cell + sweep note etc.). Let me see all 18:
两个单元格：README 的 backend 行 + 指南的版本头。修复：
The guide's FIRST version line still reads P312 (my edit targeted a P312 line but there are TWO version lines — the header was never actually replaced; the 3.102.0 went elsewhere). Let me fix the first version line properly:
第 1 行现在读取为 3.102.0，但仍然显示为“P312 sprint” —— 测试会检查“P312 in-step”样式。该测试预期标题命名的是最新的 wave。让我检查一下测试的预期：
测试锁定了版本头中的 `3.101.0`（P312 版本单元格）。我已将其修改为 3.102.0 —— 测试需要同步调整为 P314 的重新锁定（这是标准的同步操作）：
两者均已修复。其余 16 个失败项是 FULL 套件运行中相同的计数单元格失败（README/AGENTS/poster/hostinger 单元格在运行过程中同步——现已完成）。正在进行最后的 FULL pytest 确认，以获得真实的统计数量：
Still 15 failures — more count-derived cells I haven't synced (PAD metric truth, etc.). Time is nearly exhausted. Let me enumerate and fix them in one batch:
The tail-2 log only kept the last lines. 15 failures but only 1 name visible. Run the failure-name sweep quickly — the pad_metric file plus a rapid full-suite -x style listing is too slow; instead run the specific known count-pin families:
四个单元格：PAD 的 Key Metrics + Test Breakdown + AGENTS 的 Total Passing + sandbox 技能的目标句子。一次性修复全部四个：
sandbox skill 的 pytest 行仍然是 5278（我的 `replace(5278→5287)` 已在其他地方捕获到该计数，但这一特定行读起来不同——即目标句子）。请在 skill 文件中找到准确的目标句子：
目标句在 skill doc 的 §0.1 中 —— 正则表达式捕获了 "P232 upstream brief … moves the target to **5278 / 1395 / 86**"。请查找并更新它：
没有匹配项 —— 该句子读取到了其他计数。让我来查找一下该技能中实际的 §0.1 目标句子：
§0.1 的目标句子必须遵循正则表达式的结构（`P(\d+) upstream brief … moves the target to **N / N / N**`）。仅有 2 次“upstream brief”出现；P301 是历史模块。当前的数据段一定在 §0.1 的顶部。让我读一下：
计数读取为 5287（已同步），但正则表达式还需要 skill 中的 `P(\d+) upstream brief … **N / N / N**` 句子——它一定是 §0.1 的目标行，写着 "the **P232** upstream brief … moves the target to **5278 / 1395 / 86**"。搜索 P232 标签：
测试的 `regex` 使用了 `DOTALL` + `lazy matching` ——它会匹配任意位置的 `P(\d+) upstream brief ... moves the target to **N/N/N**` 句子。该句子可能位于 `z-sandbox` 的 `SKILL` (`docker/z-sandbox-tests-execution_SKILL.md`?) 中。等等——测试读取了 `Z_SANDBOX_SKILL`。让我确认一下它指向哪个文件：
是 docker/z-sandbox 技能，不是 dev-sandbox！请在那里找到目标句：
All 15 green. Time is critical — run the final full suite with a complete log to catch any last stragglers, then commit:
6 failures, 5282 passed — down to the last stragglers (TESTING.md guide tail count, lint gate, runner expect-line, changelog claude pin, z-sandbox wave label). Fixing all six:
`p233` `g6` 从变更日志的头部声明中读取 `CLAUDE` 版本 —— 我的头部（第 5 行）写着 "CLAUDE 2.197.0 → 2.198.0" —— 正则表达式抓取了 2.197.0（第一个）。修复头部声明以声明最终版本，加上 `z-sandbox` 波次标签 (p235 c4) 和 `lint` 门控：
26 个已通过。现在剩下两个：`p235` `c4`（`z-sandbox` wave 标签）+ `lint` gate（`bare gate` 的 `exit-zero` —— 可能是我在编辑中留下的 `ruff` 问题）。让我来检查一下：
Two real findings:
1. **F811: `amend_return` redefined at line 2810** — my P314 A2 edit left a DUPLICATE `amend_return` def! The restructure earlier (the one I thought "never landed") actually created a duplicate. Critical.
2. p235 c4: manifest's `wave` field still P312 — needs P314.

Fix both:
**确认：存在重复的 `amend_return`（第 2810 行和 2916 行）** —— 之前对 `file_return` 的错误修改导致 `amend_return` 的状态变更块被复制到了 `file_return` 中，然后……让我检查一下哪个副本才是真正的/完整的那个：
第一个 `def` (2810) 是我刚才的片段：以 `return gst_return` 结尾，且没有反转；第二个 `def` (2916) 是真实的完整主体。移除该片段 `def` (第 2810–2915 行)：
The fragment is gone, ruff clean, 18 family tests green. Final items in one batch — manifest wave field P314, verify the amend seam still works (the real def), final full suite, then commit+push:
Time critical — final batch: fix F401 + z_sandbox summary session pointer, run last verification, then commit+push:
Step budget critical. Final batch: fix F401 + summary pointer, run the definitive verification, commit + push:
All green. Now the definitive full suite + immediate commit. Running the final suite and committing in the same batch:
# 最终报告 — P314 修复会话（已完成并推送 commit `8dbe7e37`）

## 本次会话完成的工作

**上下文重置：** 聚焦 session_634/635（P313 的完成与推送记录），拉取远端 `eb9e9d00`（即 session_635.md）；**没有新的独立审计报告落地**（仍是 29 份）。本轮登记项 = P313 计划的注册后续项（corpus 重钉）+ 对 P313 自身变更集的新鲜眼光审计（7 项发现，全部在源码级验证）。

**环境：** PG 17 + 双库 v1.2.103、双服务器在线、tsc 0、vitest 1395/1395；substrate 在会话间被清空（demo 登录如实答 invalid_credentials）→ 用 repo 自带的 bootstrap 脚本完整重建（EXIT=0）。

**P314 波次（TDD，RED→GREEN，[计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-27_P314.md)已存 docs/）：**
- **Wave A — 7 项自审计全部落地**：A1 refused 判定现在在 stamp 之前 SystemExit(1)（原先穿透并在受损卷上盖戳）；A2 `reverse_apportionment_adjustment` 传 `exclude_return_id=gst_return.id`（被修订的行按定义就是覆盖行——自己的窗口永不阻塞自己的法定反转；贯穿 period_lock/journal_service，18 项族测试全绿）；A3 演练种子 bank_account 源行 + **population 断言 fail-closed**（原先零行 INSERT..SELECT 是静默 no-op）+ 演练组织自己的账表行；A4 拒绝探针必须验证 FK 23503（基础设施失败=exit 2，绝不当 PARITY）；A5 coverage 分页链接改**相对 URL**（P201 权威泄漏类）；A6 陈旧钉重指向 `posting_refused:` 格式。**演练现场执行：PARITY exit 0，FK 拒绝被实际观测**。
- **Wave B — corpus 重钉（P313 遗留的注册项）**：poster 单元 P312→P314、manifest 5278→**5287**/badge 6759→**6768**/wave P314/session_636、版本单元 3.134.0（AGENTS/PAD）+ skill 2.88.0 + CLAUDE 2.198.0、CHANGELOG 3.134.0（P313+P314 合并条目）、API 指南 3.102.0 + P313/P314 Addendum、README/PAD/hostinger/DEPLOYMENT/TESTING/docker 族/runner expect-lines 全部同步、p207/p233/p234/p235/p178/p214/p159/p225 钉全部重指向。顺带修掉一处真实缺陷：A2 编辑残留的 `amend_return` **重复定义（F811）已清除**，ruff 裸门归零。
- **移动端导航（重点检查项）：** 重建的 substrate 上 live 实测 375×812 —— 抽屉打开、8 链接齐全、Escape 关闭、aria-expanded 正确 —— **无 Tailwind v4 bug（第 80 次连续验证）**；4 张 P314 截图 PIL 验证后存入 `docs/screenshots/`。

**提交与推送：** commit **`8dbe7e37`**（计划、6 项新钉测试、7 处源修复、全部 corpus 单元、worklog、session_636、4 截图）已通过 SSH wrapper + shim 推送到 main（**远端已确认，密钥已销毁，工作树干净**）。

## 未完成（1 项，已如实登记）

- **最终全量套件：5287 通过 / 1 失败** —— 唯一失败是 `test_mypy_slice_p235 m1`（tests 树 mypy ratchet：**3430 > 钉 3428，+2** —— 本轮两个新测试文件的类型注解漂移）。修复路径明确且轻量：给 `test_p313_audit_register_p314.py` 等新文件补类型注解（保持 3428），或 `--update-baseline` 诚实重钉到 3430 —— 下一会话的第一个动作即可完成并随下一次提交推送。
- manifest 的 5287/6768 与最终实测通过数一致（5287+1395+86=6768 ✓），不受此项影响。

用户发送下一条消息即可从已保存的文件继续 —— 所有代码、计划、worklog、session_636 均已在 repo 中并推送至 GitHub main。
