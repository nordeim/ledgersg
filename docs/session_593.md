开始 P293 波次迭代。首先，刷新工作区并检查新的 `docs/session_591.md` 输入。
`docs/session_591.md` 已落地 —— 这是所有者的最新输入。我正在阅读它。
`session_591.md` is the owner's record of the P292-completion continuation (this session's prior work — the corpus straggler fix, gate re-verification, and push of `84fdac8a`). Baseline confirmed: P292 delivered, HEAD `991f27b8`. Now starting **P293 (session 592)**.
所有 4 项服务运行正常，工作区干净。正在快速进行 schema-rung 和 census 基线检查，然后启动审计。
我的 ad-hoc 探测错误（47/49 张表，没有 `core.schema_rung`）。让我找一下规范的 census 探测。
仍然是 47，且没有 `core.schema_rung` —— 我的探测方式还不是标准方式。让我找一下用于 census 的实际后端测试。
Canonical census: **48/158 on both DBs** — holds. Checking the schema rung history.
基准已验证：两个数据库上的 v1.2.99，census 48/158，所有服务运行正常。现在开始对 P292 变更集 (84fdac8a) 执行长期自我审计指令。正在首先提取完整的代码 diff。
正在针对每个 P292 系列启动并行的新视角审计子代理（已确立的“审计两次”规范）。
AUDIT-A 和 AUDIT-D 已完成，并获得了扎实的发现（无 Critical/High 级别问题；在 fence family 中有 2 个 Medium 级别的 test-evidence 缺失，以及 Low/Info residue）。AUDIT-B 出错（unmarshal 失败）——正在重试。
三次全新的视角审计已全部完成：**0 个严重，0 个高危；3 个中危（B-F1 dangling-argv IndexError，D-F1 sweep-test 证据缺失，D-F2 propagation 未经测试），约 10 个低危/信息**。现在，在规划之前，我将亲自验证源头的每一项“中危/低危”发现（既定惯例）。
B-F1 在源处确认（第 281、291 行 —— 读取未受保护的 `argv`；第 292 行的注释仅声称有值验证）。让我实际重现这两个 Medium 级别的发现。
B-F1 和 B-F3 已实证确认。现在正亲自验证 D-F1/D-F2（围栏测试证据缺失）。
D-F1 和 D-F2 已确认：`d2` 仅断言了黑名单计数（从未断言围栏行），且 `successor-propagation` 接缝没有正向测试。现在开始验证 A-F1/A-F2 和 B-F2。
A-F1/A-F2/B-F2 已确认。正在验证 D-F3/D-F4/D-F5 的加固接缝（低级）。
所有 Wave D 接缝已在源处验证。正在检查剩余的 truthiness gate（D-F6）以及 AUDIT-A 的孪生同胞位点（A-F3）。
所有中等（Medium）发现已完成个人验证。现在正在阅读剩余的设计关键区域：注销写入器 + 清理调用者（强化设计）、健康探测失败分支（code≠0 形状）以及弃用分支（针对 A-F3 双多重设计）。
现在正在读取剩余的设计关键区域：用于复数扫描设计的 resumable/compensating arms、apply-gate 的 probe-failure 复制约定，以及一个 a-series 断言形状。
现在正在阅读 apply-gate 的 `probe-failure` 副本（针对 Wave D 的 code≠0 分裂惯例）以及一个用于断言（assertion）形状的 a-series 测试。
设计区域已全部读取。在制定计划前，请先运行第 58 次连续的 `mobile-nav` 验证（波次前约定），并确认 `audit-report` 基线。
抽屉探测需要已验证的会话。让我检查一下既定探测是如何驱动它的。
**58th consecutive mobile-nav proof complete**: 17/17 probe + live drawer contract (aside `visibility: visible`, `transition-property: transform, translate, visibility`, 9 links at 375×812) — no Tailwind v4 bug. Now writing the P293 remediation plan.
计划已保存。正在执行 **Wave A** (stamper argv 缝合处) 并采用 TDD —— 先阅读完整的 stamper。
现在先编写 Wave A 的 RED 测试。让我检查一下 P292 c-series 的测试工具规范以便复用。
在编写 RED 矩阵之前，正在检查 e1 fixture 的 P291 d1 模式以及 b3 的访问层结构。
所有约定均已理解——`main()` 会传播 `SystemExit`（清晰的子进程退出）。正在为全部五个波次编写完整的 P293 RED 矩阵。
正在运行 RED 矩阵——预计新的测试会失败（显示为红色），而对照组测试则通过（显示为绿色）。
RED 矩阵完全符合设计：**14 个 RED，9 个 green（控件 + coverage-completion 引脚）**。现在开始执行。首先读取 debris walk 的尾部，以实现孪生抑制。
现在开始实施 Wave A —— stamper 的 argv 辅助函数及 canonical-triplet 强制执行。
已应用 Wave A。正在运行 a-series 以及 P292 c-series 和 P291 stamper 回归测试。
Wave A 测试已通过，无回归问题。正在开始 Wave B —— auth_service 的加固。
Wave B 已通过。正在实施 Wave C —— 全路径 survivors、twin suppression 和 admin print。
批量编辑存在重复条目（原子性失败，未应用任何更改）。正在重新执行。
第一次编辑已部分应用（非原子操作）。在继续之前，我正在检查文件状态。
所有站点已转换。现在正在 debris walk 中添加 twin-suppression helper。
现在处理 debris-walk 的 twin check，以及返回 assembly 的注释更新。
正在更新 TypedDict 注释和管理命令的打印/复制/摘要。
Wave C 已实现。现在正在将 P292 a-series 断言从 basename 重新调整为 full path。
需要进行三处修复：`_evidence_twin_of` 中的本地 Path 导入、c6 fixture 字段以及 c7 的 CommandError 处理。
现在正在实现 Wave D —— 健康探测器的 code≠0 拆分和相等比较。
c6 需要弃权形状（否则重复的行会恢复）。正在添加中断的 monkeypatch。
**所有 23 个 P293 测试通过** (14 个 RED→GREEN + 9 个全程通过)。现在处理完整的后端套件。
两个真正的 lint 检查失败（我的新代码）+ 三个预期的海报重新固定滞后项。正在检查 lint。
所有 lint 检查已通过。正在运行 mypy ratchets，然后重启到 P293 的 backend，接着运行 e2e。
`user_key` str 与 FK 查找不匹配 —— 正在让 helper 改为返回 `UUID` 对象。
Mypy ratchets 已生效，所有测试套件均已通过。正在将后端重启至 P293 代码，随后运行 e2e。
E2E 运行了 15 个常驻测试，但跳过了 71 个后端受限测试——受限运行器需要该 flag。正在检查 `config`。
存在测试失败 —— 正在检查 `bcrs-deposit-toggle` 的失败原因以确定根本原因。
这些失败是由环境引起的 —— 标准运行程序会生成单次运行的凭据。正在使用 `npm run test:e2e:full`。
**e2e 86/86 通过**（标准完整运行器，基于重启后的 P293 后端进行变更后测试）。接下来是 web 测试套件。
所有测试均已通过。现在进行 P293 的 corpus 重新锁定 (re-pin)：backend 5019 (4996+23)，badge 6494 (5019+1389+86)，CHANGELOG 3.115.0。从 manifest、CHANGELOG、TESTING.md 以及 poster 的固定项 (pins) 开始。
标准的完整语料库重新锁定。让我参照 P292 commit 的 doc diffs 来进行 P293。
现在进行截图（p293 set，localhost-origin 准则），然后是最终测试。
已通过 PIL 验证 5/5 的截图，并在捕获中包含 drawer contract。正在验证 `.env.example` 的一致性，然后进行确定性的完整运行。
此阶段未引入新的 env 变量 —— `.env.example` 保持不变。正在运行最终的全后端测试套件。
**Definitive: 5019/5019 zero-skip.** All gates green. Writing the session log, completion report, and worklog entry.
所有交付物已写入。提交前的最终状态审查。
已创建 Commit `f35c116b`。现在正通过 SSH wrapper 进行推送（来自 `/home/z/my-project/bin/ssh` 的 paramiko shim 已部署）。
P293 (session 592) 已完全交付并推送。本次会话的总结：

**审计**：对 P292 变更集（`84fdac8a`）进行双重自我审计，共发现 **3 个 Medium，9 个 Low，8 个 Info**（0 个 Critical/High）——所有关键发现均已在源码处得到验证并复现（两次 dangling-argv `IndexError`，可盖章的 4 部分版本，双重残骸拆分，fence-write 崩溃形态）。

**五个 TDD 波次**（14 个 RED→GREEN，9 个全程控制通过）：argv 接口的类型化 dangling-flag 拒绝 + canonical-triplet 强制执行；已断言 fence 行 + 已固定传播链 + lawful-claim 加固（消除了 500 错误，绝不截断密钥）+ 声明 int-sid 的 fail-closed；完整路径 survivors + 证据双重验证；health probe 的 failed-probe 拆分（G-2 教理已扩展）；承诺的 e1 副本锁。

**已测量门禁**：pytest **5019/5019** 零跳过 · vitest 1389/1389 · e2e 86/86 · tsc/eslint/ruff ×3 0 · mypy ratchets 0/0 + 3428/3428 · schema v1.2.99 保持 · census 48/158 保持 · badge 6494 · 第 58 次连续 mobile-nav 验证 · 截图 5/5 经 PIL 验证 · corpus 门禁 56/56。

已提交为 `f35c116b`（33 个文件），通过 SSH 包装器推送，并验证了远程引用，随后销毁了 operator key。

**登记册**：增加了两行新内容（step-up family 的 sid 对齐，跨用户登出 RLS 结构）；z-mirror 仍由所有者负责；Django 6.1 仍按指令跳过。下一个波次的自我审计任务将针对此 P292 变更集运行。
