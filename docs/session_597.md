The workspace survived. Let me check the current state of the repo.
工作区在 P294（会话 594）提交处干净。让我从远程拉取以检查新内容（session_595，新的审计报告）。
拉取成功——新增了一个提交，带来了 `docs/session_595.md`。现在让我聚焦于最近几次会话的上下文。首先，读取会话 594 和 595 的日志。
Session 595 记录了 P294 的恢复与完成（最终 gates：pytest 5036，vitest 1390，e2e 86，badge 6512，已推送为 `955f4023`）。它指出 **P295 候选项已在 P294 计划的登记册中完成登记**。让我阅读该登记册和 P294 计划的结尾附录。
P294 计划的登记册列出了 P295 的候选项目。现在让我检查一下环境状态（沙箱重置终止了正在运行的进程——文件得以保留，但服务需要重启）。
PG 17 和 Redis 仍在运行，venv 和 node_modules 也完好无损。让我检查一下 dev servers 和 DB 状态。
psql 挂起了，可能在等待密码。让我从 .env 中获取凭据并以非交互方式使用。
所有 4 个服务 (PG, Redis, backend :8000, frontend :3000) 都在运行——环境完好。让我验证一下 DB 状态。
Environment fully intact: both DBs at v1.2.100 with 158-policy census, all 4 services running. Context is now centered. Let me set up the P295 wave plan.
Docs confirmed at P294 state; no new audit batch (66 reports, baseline = six 2026-12-21). Now let me kick off the baseline gates in the background.
Baselines 已启动。现在执行 P294 变更集审计 —— 首先是变更集的结构。
P294 changeset: 94 files, core code in auth_service/conftest/schema-rung/apply-scripts/ratchet/web-hardening + ~30 version re-pins + corpus. Let me dispatch the fresh-eyes changeset audit and the register-row re-validation in parallel.
Both audits returned with concrete findings. Per the standing discipline (fresh-eyes + personal verification of every finding), let me personally verify the key findings at source. First, check baseline progress.
Baselines green: pytest 5036/5036, vitest 1390/1390 — matches canonical. Now personal verification of every audit finding at source.
H-1 前半部分已验证。接下来处理 compose mount、settings/testing.py 和 base.py：
H-1 已在源头完全验证。现在验证 M-1 (ratchet)、L-1 (_psql) 和 L-2 (a2 cleanup)：
M-1 已验证 —— 缺少 errors 分支。现在开始处理 L-1 和 L-2：
L-1 已验证。接下来是 L-2（a2 毒物测试清理）和 L-3（陈旧数字）：
L-2 已验证 —— 清理操作仅在 teardown 时进行。现在进行 L-3（陈旧数据）处理：
All P294-audit findings personally verified. Now verifying the register candidates for admission (recovery-row, cross-user logout, apply-family):
Candidate 3 fully verified. Now spot-check the apply-family alignment claims (p253, p278):
已验证所有发现。让我通过阅读 p294 模板和代表性同级项，来评估 apply-family 的迁移规模。
The gate is ~75 lines — shared-module extraction is the right shape for 17 siblings. Let me check the test mock boundary for the existing applier tests:
The d3 test is a source pin — the established idiom for family adoptions. But I must check how test_a2 drives the applier against a fresh volume (gate semantics could break it):
全部源码已固定——迁移范围是安全的。让我检查一下版本参数化设计的同级版本拼接和共享模块习惯用法：
设计已确认。现在进行 6 份审计报告的 `STILL_OPEN` 闭包验证（P294 声称已关闭的 4 个部分）：
All 4 audit closures verified (FK RESTRICT live, mirror-initdb, 158-policies header, DEPLOYMENT apply path). The six 2026-12-21 reports are fully dispositioned. Now the standing mobile-nav verification:
已登录移动端仪表板。现在进行 11 点移动端导航探测：
Open state confirmed: `translate-x-0`, rect.x=0, 8 links, body locked. Now Escape, backdrop, re-open:
Escape closes cleanly. Now re-open, backdrop click, and link navigation:
移动端导航 11/11 通过（连续第 60 次）—— v4 的 `transition-[transform,translate,visibility]` 合约已生效，无 Bug。现在让我检查一下登出视图/服务的完整结构，以进行跨用户关卡设计：
Let me check the exception family and the refresh route's mapping pattern (the P294 C1 precedent):
Wave D 的异常检测：v1.2.100 版本测试使用 1.2.101 作为其“更新”的探针 —— 需要检查是否存在冲突：
已记录步骤内重新固定的冲突（p286-tail 探针 1.2.101→1.2.102）。现在是 p253 的 DDL，用于设计其后置条件探针：
p253 的探测设计很明确。最终设计检查 —— testing.py 结构以及 w1/w2 引脚：
All design facts verified. One last check — `logout_user` callers for the signature change:
所有调用者都与仅限关键字的添加兼容。现在开始编写 P295 计划：
计划已保存。正在更新待办事项并开始 Wave A (TDD)：
先编写 RED w3 测试：
REPO_ROOT 目前解析为 backend 目录 (parents[2])，而非 repo 根目录。正在修正边界：
RED 已确认。现在进入 GREEN 阶段 —— 在 `testing.py` 中重新绑定 `STATIC_ROOT`：
Wave A core complete. Adding the P295 note to the conftest fixture comment:
Wave A 已完成。现在进行 Wave B —— 首先检查 ratchet 的测试覆盖率：
Ratchet 判别器需要是一个可测试的提取。首先编写 RED 测试：
RED 已确认。现在进入 GREEN 阶段 —— 提取并修复分类器：
B1 GREEN 7/7。接下来是 B2/B3 —— 过时的数字：
Wave B 已完成。Wave C —— 正在读取 apply_p294 的 main() 以安全地设计 RED 测试：
C1 RED 测试 —— 添加到 `rung script` 测试类中：
RED 已确认（untyped FileNotFoundError）。GREEN — 采用 p288 形状：
d2c GREEN (7/7)。但实时的重新检查显示了一个 stamper traceback —— 正在排查：
有两个问题需要排查——测试数据库中的 21 个孤立项，以及 stamper 崩溃。让我看看完整的 stamper traceback：
根本原因比 L-1 更深——共享的 STAMPER 使用了 directory 约定，与 applier 的 binary 约定相冲突。正在检查：
The stamper itself carries the directory convention — a real convention clash my C1 fix just exposed live (new finding L-1b). Checking the stamper's standalone invocation surface:
Writing the RED d2d pin for the stamper convention clash (L-1b):
RED 已确认。GREEN — 双重容忍的 stamper：
Live applier rc=0 — 约定已关闭。d2d 仍然为红色；正在检查实际结果：
rc=3 correct — only my copy assertion is case-sensitive vs the stamper's "EARLIER". Fixing:
C1/L-1b GREEN，且 stamper 家族保持不变。接下来是 C2 —— a2 setup-side cleanup：
Wave C 已完成，且崩溃残留（crash-residue）验证已通过。现在开始 Wave D —— 即 v1.2.101 rung。正在研究 schema 的 rung 结构：
现在正在编写 v1.2.101 的 RED rung 测试。首先读取完整的 v1.2.100 测试以进行对照：
正在检查 Wave D 测试设计的 `AuditEventLog.emit` 签名：
正在检查 `event_log` 列中用于表达式索引的类型：
正在读取 b5f 测试，以便为 emit 端的 interleave pin 建模：
现在正在编写 v1.2.101 的 RED rung 测试文件：
6/7 RED（d1d 目前暂时通过——它是过度阻塞保护）。现在进入 GREEN 阶段 —— 首先通过 Python 进行字节精确的横幅编辑：
接下来是 §14 更新日志条目、内联 §3 索引、§13 rung 块以及种子行：
接下来是 seed 行和 §13 rung 块：
Checking the §0.14a apostrophe trap in my new blocks:
历史变更日志中包含所有格符号（apostrophes）——因此该限制必然更为具体。正在检查一致性测试的实际规则：
My blocks carry no COMMENT ON literals — the trap doesn't apply. Now creating the shared pre-flight module (F1 pulled ahead — apply_p295 is born on the canonical shape):
Now `apply_p295_rung.py` — born on the canonical shape:
Rung 已应用至两个数据库并已标记时间戳。GREEN 检查：
索引定义的规范化形状与我的字面断言不同。正在检查 d1c，然后修复这两个断言：
D1/D2 已通过。现在进行 D3 —— 读取两个 recovery arms 以放置 IntegrityError 捕获：
两个捕获项已提交。现在是 b5 文件中的强化交错锁定：
在 b5f 之后追加加强的 b5g interleave pin：
这次编辑遗漏了 `class TestTheConflictArmsDoctrine:` 这一行 — 正在恢复：
第二个竞态者再次回答了 RECOVERED —— 索引可能没有拒绝。正在通过诊断进行调试：
My test design mixed the two arms — the second racer re-publishes the missing final (RECOVERED is honest); the pin is the row count. Fixing:
18/18 — D3 的 interleave pin 成立。现在 D4 —— 正在定位需要进行就地重置（re-pin）的 version-family pins：
48 个文件引用了 1.2.100 —— 正在分类 pin 形状以进行精准的重新 pin：
The pin shapes are classified. Checking the special sites (p286-tail probe, docker health) before writing the re-pin script:
历史站点保留。正在编写 surgical re-pin 脚本（既定惯例）：
现在正在检查其他读取当前 head version 的 docker 探针：
Docker 探针不受版本影响。正在分批运行重新固定的 40 个文件：
存在第二个 `pin shape` —— `changelog-head` 单词。正在查找所有实例：
所有 changelog-head 引脚已固定。正在后台启动完整的 version-family 回归测试 + 其余批次：
在运行期间，清理 21 个孤立项并验证支付 FK（层级准则）：
FK 已验证，无孤立项。Wave D 核心已完成。现在进行 Wave E —— 编写跨用户登出（logout）门控的 RED 测试：
Writing the Wave E RED test file:
RED 已确认。GREEN — 在 `logout_user` 中实现网关：
现在进行 E2 — 带有 `caller_id` 和 401 映射的视图：
Wave E 已通过。登出家族回归：
登出家族 56/56。现在进行 Wave F —— 读取 sibling main() 结构以设计采用方案：
结构已盘点。正在添加 wrapper（用于 17 个的循环惯用法）并优先编写 RED 引脚：
现在是 RED F-wave 测试文件：
24 个 RED 确认了采用目标。现在正在收集用于精确修改的各兄弟节点精确循环上下文：
编写采用驱动程序（每个文件族群的显式锚点）：
p244 家族的 `_config` 也将 PG_BIN 视为目录 —— 这是同一个旧有约定冲突。正在检查：
Making the p244-family `_resolve` dual-tolerant (the L-1b family fix):
Escape bug in my template — fixing the three broken files:
p244 表现完美 —— 类型为 skip，exit 3。正在探测其他家族形态：
p274/p280/p286 网关正常工作（管道屏蔽了 rc）。p253/p258/p264 自身的 psql 解析失败了 —— 正在检查它们的结构：
所有族状（family shapes）均为 type-3。正在探测其余部分：
所有 17 个类型均为 3 —— F2 已实时验证。现在进行 F3 —— 读取合并的探测块：
现在进行 p264/p265 的 final-probe 分割以及 p253 的 new probe (F4)：
F4 — p253 的后置条件探针：
测试断言必须是换行安全的——正在归一化：
The f-string implicit concatenation breaks contiguity — fixing the normalization:
Multiple-space residue — collapsing after the replace:
所有 30 个 F-pins 均已通过。现在进行 apply-family 测试套件（可能固定了同级结构的 test pins）：
f6 pin aimed at the literal — re-aiming at the constant (same doctrine, better shape). Checking the behavioral ones:
The scratch DBs carry the 1.2.101 seed — the gate correctly skips. The tests must simulate TRUE held volumes (ledger wound back). Checking p286-tail c2b:
所有四个失败都需要进行真正的重新调整（网关的合约更严格）。正在应用：
修复 f6 缩进问题：
所有 33 个 apply-family 已通过。Wave F 已完成。正在对已更改的文件运行 lint 检查：
正在修复所有 lint 错误：
Lint 检查已全部通过。正在检查 Wave D 回归并运行 mypy ratchets：
The run captured mid-edit states. Triaging the real failures — lint gates, p287 visibility, mypy:
正在修复这 23 项 —— 对 I001 自动修复 + 缩短 E501：
Lint 检查已全部通过。接下来是 p287 可见性测试和 mypy：
Same class as f5b — the scratch ledger needs winding back to pre-rung:
这两个新错误属于 `import-not-found`（跨边界脚本）——在 import 行添加被忽略的注释：
mypy ratchet 测试通过。正在后台启动完整测试套件以获取权威的统计数量，以进行语料库重置：
在测试套件运行的同时，先进行 Wave G。首先，梳理一下 doc-truth 门控的要求：
已映射。正在逐个更新表面：
在测试套件运行期间，正在进行版本固定（version-pin）更新：
正在写入 DEPLOYMENT §13 v1.2.101 条目（先检查 v1.2.100 的结构）：
阶梯的顺序是“最旧优先” —— 我的条目必须在 v1.2.100 之下。正在重新定位：
阶梯的最近部分是最新的在前——我的位置与之匹配。正在验证门控：
现在是 README 版本行、后端 README、海报以及 z-sandbox 技能：
测试套件仍在运行中。现在是海报（schema + sprint + P295 plan 链接）：
正在更新海报的版本和迭代锁定（计数稍后处理）：
The skill's project_state needs the P295 headline prepended. Waiting for suite counts — checking progress and CLAUDE.md:
在等待 suite 运行期间，先进行 .env.example 的重新验证 (G2)：
环境扫描通过。正在检查 .env.example 中 P 系列扫描行的约定：
现在是 P295 截图 —— 正在调整 P294 捕获脚本的 P295 版本：
5 张截图已全部验证，且抽屉组件协议已在捕获内容中生效。正在检查 corpus gate 的表面列表：
套件运行至 54%。与此同时，正在将运行中发现的尾部内容追加到 P295 计划中：
§3 标题被替换了 —— 正在恢复：
最终统计：**5088 通过 + 1 预期失败**（等待 z-sandbox 重置的语料库节点）= 5089 个总数。徽章：5089+1390+86 = **6565**。正在完成所有表面的语料库重置：
现在是 z-sandbox 技能目标句（p234 门禁）：
所有 42 个 doc-truth 门禁已通过（显示为绿色）。接下来是 ledgersg_SKILL.md 的 project_state：
所有 48 个 gates 均已通过。正在检查 API 指南的登出覆盖情况（接口协议已变更）：
现在是 CHANGELOG 3.117.0：
现在是 worklog 条目：
现在是会话日志 — session_596.md：
会话日志已写入。最终验证阶段 —— 启动 vitest + tsc + eslint：

The P295 changeset (108 files) is intact and uncommitted on `main`. The last session ended mid-final-verification. Let me check the remaining git status, service state, and the session log that was being written.
All four services are running (PG 5432, Redis 6379, backend 8000, frontend 3000) and the full P295 changeset is present. The session ended right after launching final verification. Let me check the session log state and any pending verification outputs.
The session log is complete (180 lines) with definitive gate claims, but the session was cut off right as final verification was launched — I must re-verify every claimed gate myself before committing (files survived the sandbox recycle, but processes did not). Let me set up the verification battery.
时间线现在很清晰：`pytest-final1` 运行（21:52）显示有 5088 个通过 + 1 个失败（正在等待重新固定的 p234 `z-sandbox` 目标语句），随后文档被重新固定，且记录了最终的门禁 —— 但在沙箱重置后，最终验证环节（vitest/tsc/eslint）未得到确认，并且完整的 **5089/5089** 声称从未被重新运行。我必须重新验证。让我确认一下规范的命令和环境。
两个数据库已在 v1.2.101 处确认（在 21:51 由 `apply_p295_rung` 标记，恢复索引已上线，158 条策略）。现在让我启动完整的验证流程——从完整的 `pytest` 套件（最长的环节）开始在后台运行。
测试 DB 已在 v1.2.101 确认，出处为 `apply_p295_rung`。在运行 `pytest` 的同时，让我运行快速门禁（fast gates）—— `ruff`、`mypy` 和 `warnings-ratchet`。首先，是标准命令：
所有 3 个 ruff 门禁 + 仓库根目录默认配置均已通过。现在进行 mypy 门禁检查：
All fast gates green: ruff ×3 (0), mypy product 0/0, mypy tests 3428/3428, warnings-ratchet 0/0 with the errors arm live. Now the web-side gates while pytest runs:
Screenshots verified (5/5, correct viewports, non-blank). While the suites run, let me cross-check the P295 plan's TODO items against the actual files:
The plan is fully mapped — Waves A-G all implemented, §2 gate matrix mostly re-verified already. One concern: the warnings-ratchet ran its own pytest family (100s) concurrently with the background full suite — both touch `test_ledgersg_dev`, a contamination risk. Let me check the running suites.
pyest 测试进度 54%；其他测试仍在运行中。在等待的同时，让我抽检一下核心代码差异，以确认没有未完全应用修改的编辑（会话刚好在验证阶段之前中断）：
Wave E diff 已清理。让我检查一下剩余的 doc-surface 差异（CHANGELOG、worklog、.env.example、.gitignore），同时等待套件运行：
CHANGELOG 3.117.0 is complete. Checking suite progress:
All three web-gate processes died with empty logs (likely memory pressure alongside the full pytest run). vitest never prints nothing — it died. Let me re-run them sequentially with explicit exit codes:
tsc 0 and eslint 0 both verified with rc=0. Now vitest (running synchronously to avoid the earlier orphan-kill):
vitest verified: 169 files / 1390 tests, rc=0. Checking pytest, then e2e:
Suite finished: 8 failed / 5081 passed — the definitive run demands 5089. Let me triage the 8 failures:
所有 8 个失败都是 doc-truth corpus pins —— 在之前的运行中它们是绿色的，这意味着 Wave-G 的 corpus 重新 pin（发生在上一次完整运行之后）导致 manifest 和文档表面（doc surfaces）不一致。上一次会话中 5089/5089 的主张是一个未被观察到的推断。让我看看具体的不匹配之处：
Two distinct classes: (1) stale test pins still expecting v1.2.100 where docs now correctly say v1.2.101, (2) AGENTS.md version cell not re-pinned to 3.117.0. Let me read all 8 failing tests to determine the correct repair for each:
The convention is clear — each wave re-pins these test expectations with an in-step comment; P295's re-pin script missed these 8 sites. Let me read all the failing assertions precisely:
The tests already carry the P295 in-step comments but the assertion literals weren't flipped. Also note the P295 comment copy is wrong — it describes the v1.2.100 payment-FK change, not v1.2.101's recovery index. Let me read the remaining four failing tests:
Full picture established. The Wave-G corpus re-pin was inconsistent: AGENTS has the new backend count but stale Total/Version; PAD has the new Total but stale backend/Version; the z-summary pointer and setup-skill header are stale; and three p216 test literals need the in-step v1.2.100→v1.2.101 re-pin. Also checking the "170 files" figure since vitest actually reports 169:
No test pins "170 files" — but the measured truth is 169 files (both runs today). Let me classify each doc occurrence as current-state claim (fix) vs historical record (leave):
README/AGENTS/PAD/DEPLOYMENT/docker-README/hostinger carry current-state "170 files" claims; CHANGELOG 3.116.0 and worklog P294 entries are history (leave). Let me confirm the on-disk truth (169) and check for any other un-flipped v1.2.100 pins in the corpus tests:
Only the 3 p216 pins are un-flipped. Now implementing the repairs — first the test re-pins (with the corrected P295 comment copy describing the actual v1.2.101 change):
Test re-pins done. Now the doc-surface repairs — AGENTS.md first:
AGENTS fixed. Now PAD:
PAD fixed. Now the z-sandbox summary pointer rows:
Now the dev-sandbox setup skill header:
Now the 170→169 file-count truth fixes in the living docs:
现在，对于 DEPLOYMENT.md、docker/README.md 以及 hostinger 技能：
Remaining "170 files" mentions are all historical records (P294 entries in worklog/CHANGELOG/session logs) — correctly left as history. Now let me check the P295 worklog entry at the head:
Worklog entry exists. Now let me verify the 8 repairs by re-running the failing tests:
All 8 repaired (39/39 in the corpus family). Let me also verify the z-sandbox count-parity gate and run the wider doc-truth family:
241/241 doc-truth family green. Now the definitive full suite — launching in background (it survived last time) and polling without touching any doc the suite reads:
**DEFINITIVE: 5089/5089 passed, zero skip** — exactly 5036 + 53. Now the e2e lane:
e2e came back short (24 passed / 2 did not run / rc=1). Let me see the full failure picture:
The bare `playwright test` lacks the per-run minted credentials — the canonical full lane is `npm run test:e2e:full` (the runner that mints them). Running it:
**e2e 86/86, rc=0** — the full canonical lane. Every gate in the matrix is now verified first-hand. Before recording the final-phase find in the three record surfaces, let me check which tests pin those files:
Only the CHANGELOG head-version pattern is pinned — safe to amend the records. Now writing the honest final-phase record into all four surfaces. First, session_596.md's gates section:

会话日志的门控部分已存在，但上一会话在被中断前，正准备将 **最终阶段的真实记录** 写入四个记录层面——即首次决定性运行发现 8 个过期 corpus pins（前一次会话主张的 5089 是一个未经证实的推断），随后已修复并重新验证的这一事实。让我检查一下其他三个记录层面的当前状态。
四个记录面中均未包含最终阶段的记录——上一会话在进行该写入操作前正好中断。让我重新构建精确的事实：哪 3 个测试文件进行了字面量重固定，以及最终的验证数据。
p216 的重置锁定的修复已通过修正后的注释副本完成。现在让我确认语料库家族计数（39）和更广泛的 doc-truth 家族（241）仍然为 green，然后如实将最终阶段的记录写入这四个接口。
All families green. Now let me look at the P295 plan's structure to place the final-phase addendum correctly.
The plan's §4 has 3 in-flight finds; the final-phase find becomes the 4th. Let me read the CHANGELOG 3.117.0 entry and the worklog P295 entry fully to place the amendments.
CHANGELOG 结构已确认 —— P294 的先例是在 “The gates” 要点之前有一个专门的 “gate-hygiene tail” 要点。现在让我完整阅读 worklog P295 条目。
All four surfaces mapped. Now writing the honest final-phase record — first, session_596.md (new section + amended gates parenthetical):
session_596.md 已完成。现在开始处理 P295 计划的第 4 节（第 4 个执行中发现的要点）：
Now CHANGELOG 3.117.0 — the final-phase bullet before "The gates", per the P294 gate-hygiene-tail precedent:
现在是工作日志 P295 条目 —— 追加最终阶段的段落：
所有四个记录表面现在都包含了真实的最终阶段记录。我的 CHANGELOG 修改在非头部项目符号中添加了文本 “3.116.0” —— 让我验证一下不会破坏 CHANGELOG 头部锁定（head-pin），然后重新运行 doc-truth 测试系列。
129 个测试全部通过。让我确认一下没有我选择的 -k 范围之外的测试锁定了这四个已修订的文件，然后进行最后一次完整套件运行，以确保最终提交的树状态确实符合最终的 5089/5089 声明。
48/48. Now the final full-suite run at the exact commit tree. Let me check the canonical invocation, then launch it.
套件正在运行（pid 6443）。在运行期间，让我准备推送机制——重新阅读 SSH wrapper 技能和 wrapper 脚本（只读，对套件安全）。
包装器的默认远程仓库已经是 ledgersg，且不存在 `ssh` 二进制文件 —— 我需要 `paramiko` shim。之前的会话已成功推送，所以它很可能存在于仓库之外。让我找一下。
shim 已准备就绪。现在让我在准备提交信息的同时，检查一下测试套件的进度。
5% —— 套件正在运行。同时，对完整的变更集进行只读盘点：
清单完整且干净 —— 包含全部 109 个文件，无任何敏感信息。趁套件还在运行，我来草拟遵循 P 系列惯例的提交信息。正在轮询进度：
**最终确认：5089 通过，0 失败，0 跳过，耗时 8:22** —— 已在实际提交树中确认。所述内容现已完全符合实际。正在检查 P-series 的提交信息规范，随后进行提交：
已提交，提交 ID 为 `c76a6b50`。现在通过已验证的 SSH 包装器进行推送 —— 在 `/tmp` 目录下实例化操作员密钥（0600 权限，根据操作员合约置于仓库之外），并让 paramiko ssh shim 加入 `PATH`：
Dry-run 绿色 — 远端位于 `af5ad4ea`，推送将执行 fast-forward 至 `c76a6b50`。正在执行真实推送：
Push verified — remote main @ `c76a6b50` == local HEAD. Now shredding the operator key and doing final confirmation:
P295 已完全关闭。本次延续会话中已完成的工作：

**最终验证（每个环节均 firsthand 重新观测）**：沙箱回收（sandbox recycle）截断了上一次会话的最终阶段，因此我重新运行了所有内容——第一次决定性的运行捕获到 **8 个过期的语料库锁（corpus pins）**（Wave-G 重新锁定从未被观测到）：3 个断言 v1.2.100 的 p216 版本字面量，以及 AGENTS/PAD/z-summary/setup-skill 修正表面，外加一个未受保护的偏差（六个文档中的 vitest 文件数为 170 对比实际测量的 169）。所有修复均已按步骤完成，随后在提交的树上**观测到**了决定性的关口（gates）：**pytest 5089/5089（零跳过，8:22）· vitest 1390/1390 · e2e 86/86 · tsc/eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 · warnings-ratchet 0/0 · census 48/158，两个 DB 均处于 v1.2.101 · badge 6565**。

**真实记录（honest record）**：Wave-G 差距已写入所有四个记录表面（session_596.md, P295 plan §4, CHANGELOG 3.117.0, worklog.md）——这是既定的教训：语料库重新锁定（corpus re-pin）只有在决定性运行观测到它时才算通过（green）。

**已交付**：已提交 **`c76a6b50`** 到 main 分支（109 个文件：4 个新测试套件，3 个新脚本，5 张 P295 截图，计划，会话日志，`.env.example`）并推送——包装器（wrapper）验证了 `refs/heads/main @ c76a6b5 == local HEAD`，操作员密钥已销毁，工作树干净。

建议的下一步：所有者的 z-mirror 重建现在已双重解锁（P294 隔离 + P295 H-1 可写性）；镜像在该树上的首次运行将在卷处于下方时应用 `apply_p295_rung.py`。
