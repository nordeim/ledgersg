我将从上一次会话中断的地方继续——`vitest` 的 `turnover-banner` 套件正处于编写中。让我先验证一下工作区状态、`HEAD` 以及未提交的 `P155` 工作是否完好。
工作空间完好：HEAD 位于 `ac594185`（用户的 `session-319` 提交，基于我推送的 P154），Leg A 营业额监控的工作进展处于未提交状态 —— 包括上一个会话被中断时正在编写的 `vitest` 轮播条套件。后端和 Web 开发服务器依然存活。让我恢复完整的计划，并审计变更的具体状态。
The plan is fully recovered. Three lanes: **Leg A** turnover monitor (backend 15/15 GREEN at cutoff; web half in-flight), **Leg B** L-06 silent-default hard-fail (not started), **the P87-accept rider** (not started). Let me audit the exact state of the in-flight web files.
vitest suite 已编写完成（共 5 个测试）。现在让我来验证一下 banner markup、hook、endpoints 以及那 4 个已修改的现有套件。
Web 部分看起来已经完成。现在进行那 4 个已修改测试套件的 stub diff：
所有 Web 组件均已就绪。现在让我运行新的 `banner` 测试套件以及相邻的 `reports` 测试套件，以确认是否达到 `GREEN` 状态：
Leg A web 完全通过绿色状态 (GREEN) —— 横幅 5/5，相邻测试套件 33。现在确认 Leg A 后端测试套件在沙盒循环后依然通过：
Leg A is complete (backend 15/15, web 38/38). Now **Leg B — the L-06 silent-default hard-fail**. TDD RED first: let me read the current service seam and view.
现在来看视图的静默默认部分（计划中 `views.py:300`）：
在编写 RED 测试套件之前，让我先检查一下审核中 L-06 的具体范围，并找出这两个 silent-default 部分的所有调用者：
在 :432 处存在第三个常量使用点（constant-use seam），此外还有两个可能依赖该静默默认值（silent default）的现有测试。我来把这三处都读取一下：
让我检查一下 `calculate_gst_summary`（第三个常量引用）是否有任何调用者：
`calculate_gst_summary` has no callers — just the export. Now let me check the `ValidationError` convention in the gst views (how the typed code surfaces in the 400 body):
异常约定已确认：`ValidationError(msg, code="gst_rate_missing")` → 400 请求体 `{"error": {"code": ..., "message": ..., "details": {}}}`。现在让我研究一下用于 endpoint 测试的 conftest fixtures：
The P96 suite's last test (line 180) pins the silent-default contract — that's the honest churn the plan anticipates. Critical check now: does `DocumentGSTCalculationSerializer` actually declare `default_rate` (else `validated_data.get()` would silently drop it):
Two more silent-default sites found: the serializer's `default=Decimal("0.09")` (the primary injector — the view's literal is dead code behind it) and the P96 re-pin. Let me check the line serializer shape and the remaining endpoint test file:
未指定 rate 的调用方已进行全面映射。现在正在编写 Leg B RED 测试套件 —— 首先让我参考 Leg A 测试套件的风格：
现在正在编写 Leg B 的 RED 测试套件：
现在进行 RED 运行——其故障必须属于 honest-absence 类：
RED proof 是完全准确的：5 个由于确实缺失而失败的用例（缺少门控、仍然存在常量、存在摘要默认值、以及 200-not-400 的 endpoint），5 个通过的回归验证点。接下来进行 GREEN 阶段 —— 从服务衔接点开始：
服务处已完成。接下来是 serializer（实际的 injector）和 view：
现在进行 GREEN 运行——以及那个依赖旧版 `silent contract` 的 P96 re-pin：
完全如计划所示——Leg B 10/10 通过，仅有 P96 backward-compat pin 需要重新调整为 opt-in 合约：
**Leg B 已完成** — gst suite 197 green。现在开始 **rider — P87-accept gate**。让我来读取 accept seam：
这个连接点（seam）正如计划中所描述的那样。让我检查一下 P154 claim-gate 的文案类（message convention）以及对应的端点（endpoint）：
端点是 `POST /api/v1/auth/invitations/{id}/accept/`。现在让我研究一下 P87 的测试模式：
预期的变动模式已显现。让我检查一下 `_pending` 辅助函数和端点测试套件：
让我梳理一下测试套件中所有接受路径的变动：
Churn 范围：刚好有 3 个测试需要在各自的 invitee fixtures 上添加验证过的标记。让我检查一下 P154 claim-gate 测试模式以模仿其样式，然后编写 rider 的 RED 测试套件：
正在编写 rider RED 测试套件：
我正在清理我不小心留在 `org` fixture 中的冗余代码：
现在进行 RED 运行：
RED 验证：3 个确实缺失的失败，3 个回归 pin 已通过。现在开始 GREEN —— 在 `accept_membership` 中的 gate：
现在进行 rider 的 GREEN 运行——这应该会暴露出那 3 个预期的 P87/P96 churn 失败：
准确对应那 3 个预期的 churn 失败；rider 测试套件已通过。现在根据 P150 conftest 的先例重新 pin 这些 fixture。让我查看每个 helper：
现在是另外两个 re-pins：
现在对整个核心成员群体进行重新固定验证：
所有 60 个测试通过。让我验证没有其他地方引用了已弃用的常量，然后对修改过的文件运行质量门禁：
只有 docstring 中的提及保留了下来（它们记录了弃用情况），并且 ruff 检查已通过。现在进行完整的后端测试 —— 按照记录的调用方式（`pytest -q`，单进程）作为守护进程运行，以避免超时：
总计 2734 个：2732 个通过，2 个失败 —— 均为 beat-task seeding 测试，它们锁定了 seed 集合（我的 Leg A 添加了月度快照清扫行）。让我来检查这两个失败：
预期的变动——计数锁已从 7 变为 8。让我读取两个锁的位置以及 seed 行：
第一次运行创建的行数少了一行。让我阅读测试和种子脚本的逻辑：
我的重新 pin 操作修改了断言的 set，但没有修改查询的 `name__in` 过滤器。正在修复：
两个测试已通过。现在开始最终的全后端运行：
**完整后端 2734/2734 —— 首次运行全绿**（2703 + 15 Leg A + 10 Leg B + 6 rider）。现在进行后端质量检查：
mypy 的统计计数与限制（702/823）不匹配 —— 我的调用方式肯定与文档中记录的不一致。让我找一下具体的限制约定：
Ratchet 与 823 pin 的对比通过了，但计数从 702 增加到了 710 —— 我所做的更改增加了 8 个错误，这违反了计划中“从不增加”的承诺。让我来找出它们：
我来使用一个临时的 git worktree，将我变更后的错误与确切的基础状态进行对比：
工作树（worktree）缺少被 `gitignored` 的 `.env` 文件。正在复制并重新运行：
我来获取完整的 tree diff 以确定确切的 +8：
直接调用与棘轮（ratchet）不匹配。让我读取一下棘轮脚本的实际调用：
ratchet 的范围是 `apps common config --exclude=/tests/`。让我以该范围运行 base-vs-now 的对比：
差值受到了行号偏移的干扰（我在 `serializers.py` 中插入的 +4 / `views.py` 中插入的 +5 导致预先存在的错误看起来像是“新增的”）。让我去掉行号进行精确对比：
基础部分：真正新增的错误位于我两个新构建的文件中（+8个计数）。让我确认一下 `calculation_service` 中的 `:58/:80` 是否为偏移原有的错误，然后修复这些新错误：
确认了 —— 仅有 8 个确实属于新增。我来阅读我的服务 + peppol 任务先例以修复注解：
现在让我检查一下 peppol/core 任务是如何处理 `@shared_task` 装饰器类型问题的：
`untyped-decorator` 类在 base 处存在于同级任务中，但我这一轮的关卡是零新增。让我检查一下 pyproject 的覆盖配置：
文档中记录的约定存在：覆盖代码块 "1b" 抑制了特定文件中 celery 的 `untyped-decorator`（这正是 P81 的先例）。现在应用这两个修复：
现在处理 1b 覆盖扩展，遵循确切的 P81 先例：
705 —— 依然比 702 多 3。让我再对比一遍，以找出剩下的部分：
视图将 `latest_snapshot` 键分配到类型化的 status dict 中。让我看看具体的衔接点：
最简洁的修复方案：视图通过 spread 构建 envelope，而不是修改类型化的 service dict：
依然 +2 且 `ruff` 有发现。让我把这两个都看下：
Mypy 类别的差异为空 —— +2 指向我两个新视图方法中每个方法各多出的两行重复 `no-untyped-def` 代码（未注解的 `request`）。让我检查一下类型化的兄弟类是否存在于任何地方，并修复 ruff TC003：
该先例已有（`members.py` 中的 `request: Request`）。现在应用这两个修复：
**702/823 —— 计数保持完全一致。** 现在验证注释/信封（annotation/envelope）变更后的测试套件：
后端已完全通过（green）。接下来进行 Web 门控（web gates）——首先根据计划检查 e2e accept-journey 的变更范围：
`rls_smoke` 脚本需要一个运行在 :8001 端口的服务器。我来检查一下它的接口：
应用角色（app-role）密码是我在设置期间轮换的密钥。让我找到 `psql` 二进制文件，并按照 §12.3 重新轮换它：
角色已存在。正在生成一个新的随机密码，并按照 §12.3 进行轮换（仅保留在进程环境中）：
8001 服务器已作为 `ledgersg_app` 启动。正在运行 RLS 冒烟测试：
**rls_smoke 13/13.** 后端门控已全部通过。正在终止 8001 服务器，然后进行 web 门控：
vitest 未能存活 —— 当 wrapper shell 退出时，后台运行的进程链被终止了。正在重新启动，执行分离操作：
**vitest 1052/1052** (1047 + 5)。现在处理 tsc 和 eslint：
tsc 0, eslint 0。在 e2e 之前，必须重启 :8000 后端（`--noreload` = 它仍在运行修复前的代码）。正在检查 e2e runner 的配置：
后端已重启并修复。正在后台启动 e2e:full 测试套件：
一个预期的 e2e 变更：members spec 的 accept journey（在没有进行 verify 遍历的情况下执行 accept）。让我来看一下故障详情和 spec：
这个旅程需要一个 verify walk ——这正是 P154 声明旅程的先例。让我研究一下它是如何进行验证的：
运行器的默认日志路径是 `/tmp/backend.log`；我的后端目前写入的路径不同。正在使用文档中规定的路径重启后端，然后重新 pin 访问流程：
现在开始重新固定 `members spec` 中的 accept journey ——添加 `verify walk`（遵循 P154 的先例）：
现在运行重新固定的 spec。首先，mint per-run credential 对象（即 P99 runner 的约定）：
运行器协调整个状态（pair mint、corpus、后端重启）——重新运行完整的 e2e 是最可靠的验证方式：
**e2e:full 86/86 已通过。** 现在进行剩余的探测：mobile-nav verdict #114, translate, env sweep：
所有 gates 均为绿色。verdict register 就是文档本身——#114 会记录在我的文档批次中。现在是 corpus gate：manifest + badge 重新更新：
当前的 manifest 是 P154 (2703/1047/86, badge 3836)。我的数据：2734/1052/86 → badge 3872。让我研究一下 P154 的 bump script：
正在为 P155 编写 bump 脚本（Python 计算得出）：
在编写 P155 升级脚本之前，让我先获取 anchors 的确切当前字符串：
我也来检查一下 corpus gate test 断言了什么：
所有锚点已映射。正在编写 P155 bump 脚本：
测试用例中仍然保留着旧的每个测试套件的拆分——徽章已更新，但拆分部分尚未处理。正在修正顺序：
之前的失败运行已经更新了 manifest note（它优先执行）。在进行重跑之前，我先检查一下是否存在重复：
manifest 是正确的，但重新运行会导致 note 重复。使更新操作具有幂等性：
`sub_both_forms` 丢失了逗号格式的恢复（即 P154 算法）—— README 目前显示为 `**3872 tests passing**`，而不是 `**3,872**`。我来修复这两者：提交的脚本（为了记录）和 README：
**Corpus gate 4/4 — badge 3872.** 现在是截图。让我查找 P154 的 capture-script 约定：
接下来是 P155 捕获。让我梳理一下创建带有百万美元发票的新组织所需的 API 结构：
在编写 capture script 之前，还有两个 payload shape：
演示组织（Demo org）已注册 → 标语在 corresponding 中保持不显示；一次性（throwaway）的未注册组织才是真实的展示面。正在编写 P155 捕获脚本：
The canonical 8 captured. The throwaway-org leg failed at auth — let me debug the register response shape:
注册正常返回 token —— 401 错误必定是路由错误。让我验证一下组织的挂载前缀：
路由是正确的。让我用实时的 `curl` 复现一下这个 401 问题，以查看真实情况：
`curl` 正常工作（报 400 UEN 错误——格式不同）。脚本中的 401 错误意味着 `capToken` 为 undefined ——很可能是静默失败的注册。正在测试脚本的具体 payload：
payloads 在 `curl` 下均可正常工作 —— 脚本在处理过程中丢失了 token。让我向脚本中添加状态断言（status assertions）并重新运行：
找到了 — `orgCreate` 调用丢失了 `capToken` 参数（我之前写写错了）。正在修复这个 token、注册检查以及 UEN 格式（ACRA 格式验证会拒绝 `P155MON…`）：
真实的业务规则已上线 —— 一个未注册的机构无法收取 GST；提示消息指定使用免税（zero-rated）代码。Box 2（免税供应）正是监管指标 Box1+Box2 基础的一部分。正在将 fixture 切换至 ZR 代码：
组织的种子代码中没有 ZR。让我检查一下一次性组织（throwaway org）实际获得的代码，以及播种器（seeder）在哪里定义它们：
ZR 已经在 seed core 中——我的谓词必须在 `serializer` 的数据结构上失败。让我检查一下列表 `endpoint` 实际返回的内容：
ZR 已种入，其 `is_gust_charged` 为 `True`（0% 税率的目录形态）并映射到 `Box 2` —— 我的谓词错了。让我先在 `debug org` 上通过 `curl` 对完整的 ZR 固定装置（fixture）进行演练测试：
端到端试运行确认了完全符合预期的结果：**CRITICAL at 110.00% / monitored**。正在修复脚本的 ZR 谓词（Box-2 映射是真正的契约）：
**所有捕获已成功** — 1664-1672，DOM-truths 已验证，已弃用的组织已停用。现在开始清理之前失败运行中遗留的两个组织：
一个残留的仍然存在（run 2 的组织，在清理机制生效前失败了）。正在停用它：
底层已清理。让我直观地确认一下本次 sprint 自身的截图 (1672)：
无法使用视觉模型——捕获脚本本身的 DOM 真值就是验证层。让我从程序上验证文件的有效性：
截图已验证。现在进行文档批处理。首先是 API 指南 —— 让我研究一下 P154 附录的规范：
我已经准备好了约定。正在编写 P155 附录 + 版本头：
现在是 CHANGELOG：
现在来看海报。让我检查一下它们当前的 P154 状态：
海报惯例已明确（P154 保留了 sprint-count 统计数据未作变动；仅更新了 tests-stat 和 label）。正在更新两张海报：
两张海报均已更新。现在处理 DEPLOYMENT §16 的 P155 行：
接下来介绍沙盒技能 —— §8 章计数及 §8a 的经验教训：
让我检查一下技能中 §8 的 mypy 行在 P154 时是什么状态：
§8 的 mypy 行自 P130 以来一直处于陈旧状态（682）——这是需要我修复的客观偏差（P155 保持在恰好 702）。正在更新所有三个门控行 + 添加 P155 经验部分：
现在加入 §8a-quater P155 课程章节（在 §8a-ter 之后）：
又遇到了传输遗留问题——改为定位在稳定的 §8b 标题行：
技能已更新。接下来是会话记录 —— 让我研究一下 session_318.md 的结构：
正在写入 session_320.md：
现在是 worklog 条目（最新的在最前面）：
所有文档已完成。接下来是最终的验证环节——自上次完整运行以来的代码变更（`annotation` 修复、`envelope` 展开、`beat-seed` 重置）需要再进行一次确定性的完整运行：
20 个失败 —— 全是 RLS 事务隔离问题。主要嫌疑对象：我在 `rls_smoke` 网关轮换的 `ledgersg_app` 密码（该套件可能以该角色连接）。让我来验证一下：
测试依赖于文档中记录的开发默认值 (`CHANGE_ME_IN_PRODUCTION`) —— 我的轮换偏离了沙盒约定。恢复它：
RLS 测试套件已全部通过。正在修正我技能指南中的第 3 课（轮换破坏了文档化的默认约定——现已提供真实指南）：
现在进行最终的完整套件运行：
**2734 已通过 —— 最终清理完毕。** 提交前扫描 —— 包括 corpus gate、ruff、eslintcache 状态以及完整的变更集：
已清理扫除（误报 —— venv/缓存/测试名称，非我所写，无密钥材料）。正在验证完整文件数量，包括计划文档：
所有 55 个文件均已就绪。正在更新 TODO 并进行提交：
提交 `c8b6662a` 已在 main 分支。现在进行推送 —— 在 `/home/z/my-project/push_bin/` 处的 shim 仍然有效；正在重新生成 key，并在 dry-run 之前检查远程状态：
远程仓库如预期处于 `ac594185`，我的 HEAD 是 `c8b6662a` —— 纯快进（fast-forward）。通过 wrapper 将其写入暂存区（materializing the key）：
Dry-run clean — fast-forward `ac594185..c8b6662a`. The real push:
推送已成功并经过验证。进行最终的清理和独立确认：
P155 冲刺已全部完成并推送到生产环境。远程仓库的 `main` 分支已在 `c8b6662` 完成独立验证（HTTPS 检查，与本地 HEAD 一致），部署密钥已销毁，工作区干净并与 origin 同步。

**本次会话已完成的工作**（从上次中断的地方继续 —— 即 turnover-banner vitest 套件正在编写中）：

**三条 TDD RED-first 路径，全部通过（GREEN）：**
- **Leg A — 周转监控器**（审计-2 的 M-07）：后端 15/15 + web 横幅 5/5 —— `ThresholdSnapshot` 模型（托管=未在现有 DDL 上进行 False 映射），基于 F5-box 计算的滚动式 12 个月 Box1+Box2 服务，采用 DDL 自带的警报词汇表，`turnover-status`/`turnover-snapshots` API 对，每月节拍扫描（播种器的第 8 行），以及 F5 标签页横幅。
- **Leg B — 强制默认值失败（hard-fail default）**（审计-1 的 L-06）：10/10 —— `DEFAULT_GST_RATE` 已移除，序列化器的隐蔽 DRF 注入器已删除，类型定义为 `gst_rate_missing`，并将 P96 预览 pin 重新固定到选择性加入（opt-in）合同。
- **Rider — P87-accept 验证网关**：6/6 —— 最后一个未验证身份绑定的连接点已关闭（非破坏性拒绝，幂等性优先，重置了 3 个 fixture，e2e 流程完整包含验证步骤）。

**捕获的现场发现**（已记录在 skill 的 §8a-quater 中）：xdist 每个 worker 的 DB 陷阱、mypy 行偏移陷阱（在恰好 702 时保持递增——8 个真正的新错误已在源头修复）、rls_smoke 轮换陷阱（已恢复——20+ 个 RLS 套件依赖于文档中记录的开发默认值）、ZR 目录形态以及 ACRA UEN 格式。

**所有网关：** pytest 2734 · vitest 1052 · e2e 86/86 · mypy 702/823 保持不变 · ruff/tsc/eslint 0 · rls_smoke 13/13 · mobile-nav 17/17（结论 #114：无 Tailwind v4 bug） · corpus 徽章 3872 · 截图 1664-1672 · 文档批处理完成。

**下一个冲刺（P156）**（根据推进登记表）：M-09 部分豁免完成，或 M-12 的每个组织 `require_mfa_for_roles`。
