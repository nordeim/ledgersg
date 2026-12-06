The remote is at `3717301e` but local HEAD is `faed5ad0` — the P107 commits are not yet on GitHub, and the remote has a commit we don't have locally. Let me fetch and investigate.
The remote is one commit ahead. Let me see what that commit contains.
The remote's extra commit adds `docs/session_236.md` — the final session log from the prior conversation. Everything else (the full P107 remediation) is already committed and pushed. Let me pull that commit locally and verify the complete state of the environment.
`session_236.md` 是上一轮会话的完整日志——整个 P107 冲刺已结束。让我验证一下 P107 提交的作者身份，并检查是否存在任何遗留的未提交状态，然后验证运行时环境。
所有提交都是由相同的身份创建的。现在让我验证一下运行时环境（进程在会话重启后可能无法存活）。
The full stack survived — PG 17, Redis, backend :8000, web :3000. Let me run final health verification and confirm all deliverables are in place.
Backend is healthy. The DB uses socket+trust auth — let me query via the socket.
Total policies: 117 across 7 schemas — matches. Now the version-tracking mechanism:
Version is pinned in the DDL header + tests (no runtime version table — that's the repo's convention). Let me check the version pin test and then run the definitive final verification — the full backend suite.
The version-pin convention checks the DDL file header. Now the definitive final verification — the full backend suite (double-run convention from the repo):
1361 vs the documented 1779 — the invocation must include more than `tests/`. Let me check the repo's convention:
The canonical invocation is bare `pytest` from the backend root. Let me run it properly (twice, per the repo's double-run convention):
**1779 passed** — exact match with the P107 documented count. Run 2 for the double-run convention:
Backend gate: **1779 × 2** — exact reproduction of the documented baseline. Now the web side (vitest):
The `basic` reporter isn't valid in this vitest version — rerunning with the default reporter:
**vitest 910/910** — exact match. Now verifying all deliverable files are present in the committed tree:
All deliverables present. Let me run the final remaining gate — the full Playwright e2e suite — to complete the verification matrix on this exact tree:
**e2e:full 77/77** — the complete verification matrix is green. Final check: working tree state after all these runs:
Everything is verified and complete. The working tree is clean, and local HEAD (`3717301e`) exactly matches the remote `refs/heads/main` on GitHub — nothing left to commit or push.

## Final Status Report — P107 Sprint Complete

**Session continuity:** The prior session (log: [session_236.md](/home/z/my-project/ledgersg/docs/session_236.md)) completed the entire P107 remediation and pushed it. This session re-synced (`git pull` brought in the final session-log commit) and re-verified every gate live on the surviving stack (PG 17 at v1.2.15, Redis, backend :8000, web :3000).

**Verification matrix re-run this session — all green:**

| Gate | Result | Matches P107 docs |
|---|---|---|
| Backend pytest (double run) | **1779 passed × 2** (46.7s / 47.0s) | exactly |
| Web vitest | **910/910** (113 files, 149.8s) | exactly |
| Playwright e2e:full | **77/77** (4.7m) | exactly |
| DB schema | v1.2.15 — `assessed_notifiable_at` + `pdpc_due_at` probed live | exactly |
| RLS policies | 117 across 7 schemas | exactly |
| Backend health | `{"status": "healthy", "database": "connected"}` | — |

**What shipped in the two pushed commits** (`d58be828` feat + `faed5ad0` docs, plus `3717301e` session log):

- **PDPA s26D breach-notification clock** — schema v1.2.15, first-notifiable-wins stamping, 3-calendar-day SGT deadline (statutory basis re-verified), derived `clock_status`, daily beat sweep, web clock chip. Includes the sprint's own live-caught bug fix (calendar-day distance vs. ceil-of-hours, pinned by 2 regression tests)
- **Audit-log CSV export** — digest-trailered, bounded at 10,000 rows
- **Hygiene cut** — zero production `print()`, npm audit advisory closed
- **Docs batch** — P107 plan, session_235/236, worklog, README/AGENTS/CLAUDE 2.104.0, DEPLOYMENT §13 ladder, API guide 3.41.0, both posters, sandbox skill, `.env.example` re-verified, screenshots 976–982
- **Mobile nav** — 45th consecutive TailwindCSS v4 verdict: NO BUG (live 375px probe; mobile-nav specs passed again in today's 77/77 run)

**Key artifacts:** [P107 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P107.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [screenshots](/home/z/my-project/ledgersg/docs/screenshots/) · [.env.example](/home/z/my-project/ledgersg/.env.example)

**Next steps** (already registered in the plan's §3 forward register, for a future P108): GST apportionment (M-02), TX-E semantics, time-of-supply, F7/F8/IGDS confirmations, PINT-SG artefact vendor + live AP round-trip, broad-except narrowing batch, date-line sweep, L-6 sealed suite.

我将根据实际仓库状态，对之前计划中的每一项进行细致的重新验证，然后修复发现的任何遗漏、提交并推送代码。让我先从当前状态开始。
修改后的文件出现在我上次检查时还干净的工作树中。让我看看完整的列表和 diff，以了解发生了什么变化。
有一个 P108 冲刺已在工作树（working tree）中开始，但未完成——包含一个新的整改计划、新的测试文件和跨后端/网页/文档的修改。该会话已提前终止。让我完整阅读 P108 计划，并评估哪些工作已经完成，哪些尚未完成。
P108 冲刺（“F5 statutory-truth batch”）已在工作树中实施但尚未完成——该会话在运行门禁和提交之前已停止。我的任务是：根据计划验证每一项，运行完整的门禁矩阵，修复遗漏，然后提交并推送。让我先审查一下实际的 diff。
架构差异 (A1/A4/C1 + 幂等块 + 变更日志) 已完成。现在开始处理后端 Python 差异：
所有后端项目已实现。接下来是新的测试文件（RED→GREEN 状态）和修改后的 pin：
Web 测试已就绪。现在检查文档批处理进度：
Manifest 已更新为 P108 数值 (backend 1807, web 916, e2e 79, badge 2802)。现在检查 P108 还有哪些未完成的部分 —— 数据库迁移状态、会话日志、工作日志以及截图：
P108 状态：实现 + 文档已完成；缺失：会话日志、工作日志条目、截图、门禁验证、提交/推送。数据库已打补丁（存在 `tax_point_date`，TX-E 框为空）。让我验证测试数据库并检查 `TX-E` 行，然后运行后端套件：
两个数据库都已应用 v1.2.16 版本。现在运行后端测试套件（预期根据 manifest 为 1807）：
**1807 个通过** —— 完全符合 manifest。运行 2（双跑惯例）：
Backend **1807 × 2**。现在是机械检查关卡 (ruff / format / mechanical / mypy)：
ruff 和 format 已通过。Makefile 使用了系统 `ruff`（不在 PATH 中）——请使用 venv 二进制文件运行相同的机械命令：
mypy raw run 不符合 repo ratchet 规范。让我检查一下 Makefile 中 mypy ratchet 的调用方式：
mypy ratchet: OK (679/823). 后端所有检查通过。现在开始 web 检查 — tsc, eslint, vitest:
tsc clean，eslint 0 个错误（1 个预先存在的警告，与 P107 相同）。现在 vitest（期望 916）：
**vitest 916/916** —— 与 manifest 完全匹配。:8000 端口上的后端开发服务器（以 `--noreload` 启动）仍在运行修改前的代码 —— 正在使用 P108 代码将其重启，然后再运行 e2e：
服务器于 15:18 启动——可能是在 P108 变更之后。让我通过实时 API 查询一个 P108 专属特性来验证一下：
服务端修改时间 (14:58) 早于服务端启动时间 (15:18) —— :8000 端口的服务端确实在运行 P108 代码。Web 开发服务端支持热重载。正在运行 e2e:full（通过 runner 预期为 79）：
78 个通过，1 个失败 —— 但失败原因是 `worker process exited unexpectedly (SIGKILL)`，即在 `verify-email` 路径上发生了沙盒 OOM 杀掉进程（与 P108 无关）。正在单独重新运行该 `spec` 以确认是否只是临时波动：
被跳过（skip）了 —— 这些 spec 受到 e2e_gated（需要 runner 的 substrate 预配）的限制。正在重新运行完整的 runner —— SIGKILL 是由于沙箱（sandbox）内存压力引起的偶发故障（flake）：
同一个文件中另一个不同的测试因相同的 `SIGKILL` 而终止 —— 这证实了属于 `sandbox` OOM（内存溢出），而非代码问题。我来检查一下内存压力并降低占用，然后重新运行：
`next-server` 占用了 1GB RAM (4GB sandbox)。:8001 端口上还有一个 `rls_smoke` 服务器（160MB）仍在运行，这是 e2e 所不需要的。让我检查一下 e2e 运行器使用的是它自己的服务器还是 :3000 端口上的那个，然后释放内存：
Runner 针对 :8000/:3000 运行。正在结束未使用的 :8001 rls_smoke 服务器（160MB），并检查 Playwright worker 数量：
确认：沙箱限制为 4GB 的 cgroup，内核 OOM killer 终止了一个 1.76GB 的进程 —— 温热的 Next.js dev server 是导致内存压力的原因。正在重启它以释放累积的 dev-compile 内存，然后重新运行 e2e：full：
全新的开发服务器已启动（按文档记录为 307），已恢复 2.5GB 可用空间。正在重新运行 e2e:full：
**e2e:full 79/79** —— 完整的 P108 门控矩阵已通过。现在开始处理剩余项：移动端导航探测（结论 #46）、rls_smoke、文档审查、截图、工作日志、会话日志、提交、推送。首先进行移动端导航探测：
**探针通过 17/17 —— 第 46 个连续的 TailwindCSS v4 判定：无 BUG**（375/800/1280 完整遍历 + v4 陷阱扫描）。现在进行 rls_smoke —— 正在重启 :8001 运行时角色服务器并运行它：
**rls_smoke 13/13**。正在释放 :8001 服务器，然后细致地检查 docs batch 差异：
README 已对齐（已通过运行中的 corpus gate 进行机器验证）。正在抽查其余的文档界面 —— DEPLOYMENT 阶梯、API 指南附录、海报、沙盒技能、.env.example：
All docs surfaces are complete. Remaining: P108 screenshots, worklog entry, session log, commit, push. Let me check the P107 screenshot capture convention to build the P108 batch:
现在正在审查 web diffs 以设计 P108 捕获（税点行 + F5 chips）：
网页实现已完成，并包含 testid。现在我来读取新的 e2e spec，以便为截图复用其 provisioning 方法：
e2e spec 展示了配置模式。现在让我检查一下 ORM-provisioning 截图所需的服务签名（document create/approve, payment allocate, F5 compute）：
现在正在编写 P108 截图配置脚本（P107 约定）：
RS 对于新组织不存在 —— 让我检查一下为该组织实际上植入了哪些税码：
RS 不在 org-creation seed 中（它是 bootstrap-substrate 专用的）。让我参考 schema 自身的 RS seed 行，来直接创建它：
Provisioning 已成功。正在验证实际数据中的两项 P108 硬断言（F5 flags + tax-point move）：
Tax-point move verified: issue 2026-12-05 → tax point 2026-11-28. Now the F5 boxes:
F5 计算完全符合设计（box3=100, box14=50, box8=0 → 两个 flag 均触发）。现在开始编写捕获脚本：
核心截图 (983) 已捕获。断言正则表达式（assertion regex）预期为 ISO 日期，但页面渲染显示为 "28 Nov 2026" —— 正在修复断言：
All 7 captures with DOM truths asserted. Now the pixel-verification script:
全部已完成像素级验证。让我直观地确认一下这两张核心截图：
两个 money shots 均已通过 DOM-truth 断言和像素验证（此仓库的约定——捕获脚本在截图前断言了精确的 chip 文本）。现在检查新的脚本文件是否通过了 repo 的 lint gate：
所有脚本检查均已通过。正在检查 no-print gate 的范围（我的 provision 脚本中使用了 print）：
No-print gate 的范围仅限于 `apps/common/config` —— 脚本不受影响（与 P107 约定相同）。现在正在编写 worklog P108 条目。让我先检查一下当前的 head 格式：
Now writing the P108 worklog entry (newest-first convention):
现在是会话日志 —— `docs/session_237.md`（遵循之前会话日志的叙述风格）：
最终提交前检查 —— 完整状态以及运行时日志目录：
所有预期的更改；`runtime logs` 目录保持 `untracked`（即之前的会话约定）。最终检查 — 重新运行 `corpus drift gate`，以确保 `worklog/docs` 的新增内容没有破坏 `pinned surfaces`：
两个 gates 均已通过。在提交之前，让我先验证一下 P107 commit 拆分约定中具体包含了什么：
语料库门控已通过。现在执行两阶段提交（功能 + 文档 —— 仓库约定）。暂存功能批次：
功能提交已完成。接下来是文档批次（排除运行时日志）：
两个提交都在 `main` 分支上，除了运行时日志外，工作树很干净。现在通过 SSH 封装器进行推送。正在设置操作员密钥（仓库外部，0600）：
bin 目录中已包含来自上一个会话的 paramiko ssh shim。正在写入操作员密钥并运行 dry-run：
包装器的默认远程仓库 (remote) 是旧的 ely-beauty 项目——我需要使用 `--remote` 覆盖参数指向 ledgersg。让我检查一下它的 CLI：
试运行 (Dry-run) 成功 — 实现快进式推进 `3717301e..fe9fa2f8`。正在执行实际推送：
Push verified (`remote @ fe9fa2f == local HEAD`). Shredding the operator key and final verification:
## 最终状态报告 — P108 冲刺完成、已提交并已推送

**我的发现：** 之前中断的会话在工作树中留下了一个**未完成的 P108 冲刺**（“F5 statutory-truth batch”）：完整的实现、测试和文档批次——但未经验证且未提交。本次会话已将其妥善完成。

**P108 交付的内容**（[计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P108.md)，已针对审计进行验证）：

- **供应时间基准 (IRAS earlier-of rule)** — 模式 **v1.2.16**：`invoicing.document.tax_point_date`，在批准时打戳，当付款早于发票时在分配时移回；**两种** F5 实现均聚合 `COALESCE(tax_point_date, document_date)`；跨越 FILED 边界的移动会记录操作员警告，从不阻塞现金
- **申报审查门限 (audit 2's H-01c)** — 箱体检索（box overrides）现在需要先经过 `REVIEWED`（类型化的 400，行锁）；普通申报保持免审查（API 指南 3.42.0 中标注为 BREAKING）
- **TX-E Box 5 排除 (audit 1's M-03)** — 种子 `f5_purchase_box` 5 → NULL + 实时主机的幂等 UPDATE
- **免税额 + 分摊警告** — `net_gst_de_minimis` + F5 读取及网页面板上的 `warnings`

**本次会话运行的验证矩阵 — 全部通过：**

| 门限 | 结果 |
|---|---|
| Backend pytest ×2 | **1807 × 2** (48.75s / 48.18s) |
| vitest | **916/916** (113 个文件) |
| e2e:full | **79/79** (4.9分) |
| Mobile-nav 探测 | **17/17 — 第 46 次连续 TailwindCSS v4 结论：无缺陷** |
| rls_smoke / corpus 门限 | **13/13** / **4/4** (徽章 2802) |
| ruff · format · mechanical · lint-scripts | 0 / 0 / 0 / 0 |
| mypy 棘轮 / tsc / eslint | 679/823 正常 / 0 / 0 个错误 |
| 截图 983–989 | 已进行 DOM 真值 + 像素验证 |

**坦诚的重述：** 前两次 e2e 运行各丢失了一个测试，原因是**不同的** SIGKILL 故障——这被根本原因追溯到内核 OOM killer（4GB 沙箱 cgroup vs 1.02GB 预热的 Next.js 开发服务器），而不是代码。在重启新的开发服务器并关闭残留的 :8001 rls 服务器后，第三次运行顺利通过了 79/79。捕获配置脚本还发现了两个实际缺陷（组织创建时缺失 RS 代码；`approve_document` 需要用户）——两者均已修复并合并到脚本中。

**交付物：** `main` 分支上的两次提交（`ef769168` feat + `fe9fa2f8` 文档）已通过 SSH 包装器**推送到 `git@github.com:nordeim/ledgersg.git`** — 包装器自身的验证确认远程 `@ fe9fa2f == local HEAD`，操作员密钥已销毁，树干净。产物：[P108 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P108.md) · [session_237](/home/z/my-project/ledgersg/docs/session_237.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [截图 983–989](/home/z/my-project/ledgersg/docs/screenshots/)

**前向登记（针对未来的 P109）：** M-02 分摊归因表 + TX-E 拆分，纯发票前定金 GST 单证，M-8 规定期限/F7/F8/IGDS，PINT-SG 伪影供应商 + 实时 AP 往返，宽 except 批次，日期线扫描，hermetic 套件。
Provisioning 已成功。正在验证实际数据中的两项 P108 硬断言（F5 flags + tax-point move）：
Tax-point move verified: issue 2026-12-05 → tax point 2026-11-28. Now the F5 boxes:
F5 计算完全符合设计（box3=100, box14=50, box8=0 → 两个 flag 均触发）。现在开始编写捕获脚本：
核心截图 (983) 已捕获。断言正则表达式（assertion regex）预期为 ISO 日期，但页面渲染显示为 "28 Nov 2026" —— 正在修复断言：
All 7 captures with DOM truths asserted. Now the pixel-verification script:
全部已完成像素级验证。让我直观地确认一下这两张核心截图：
两个 money shots 均已通过 DOM-truth 断言和像素验证（此仓库的约定——捕获脚本在截图前断言了精确的 chip 文本）。现在检查新的脚本文件是否通过了 repo 的 lint gate：
所有脚本检查均已通过。正在检查 no-print gate 的范围（我的 provision 脚本中使用了 print）：
No-print gate 的范围仅限于 `apps/common/config` —— 脚本不受影响（与 P107 约定相同）。现在正在编写 worklog P108 条目。让我先检查一下当前的 head 格式：
Now writing the P108 worklog entry (newest-first convention):
现在是会话日志 —— `docs/session_237.md`（遵循之前会话日志的叙述风格）：
最终提交前检查 —— 完整状态以及运行时日志目录：
所有预期的更改；`runtime logs` 目录保持 `untracked`（即之前的会话约定）。最终检查 — 重新运行 `corpus drift gate`，以确保 `worklog/docs` 的新增内容没有破坏 `pinned surfaces`：
两个 gates 均已通过。在提交之前，让我先验证一下 P107 commit 拆分约定中具体包含了什么：
语料库门控已通过。现在执行两阶段提交（功能 + 文档 —— 仓库约定）。暂存功能批次：
功能提交已完成。接下来是文档批次（排除运行时日志）：
两个提交都在 `main` 分支上，除了运行时日志外，工作树很干净。现在通过 SSH 封装器进行推送。正在设置操作员密钥（仓库外部，0600）：
bin 目录中已包含来自上一个会话的 paramiko ssh shim。正在写入操作员密钥并运行 dry-run：
包装器的默认远程仓库 (remote) 是旧的 ely-beauty 项目——我需要使用 `--remote` 覆盖参数指向 ledgersg。让我检查一下它的 CLI：
试运行 (Dry-run) 成功 — 实现快进式推进 `3717301e..fe9fa2f8`。正在执行实际推送：
Push verified (`remote @ fe9fa2f == local HEAD`). Shredding the operator key and final verification:
## 最终状态报告 — P108 冲刺完成、已提交并已推送

**我的发现：** 之前中断的会话在工作树中留下了一个**未完成的 P108 冲刺**（“F5 statutory-truth batch”）：完整的实现、测试和文档批次——但未经验证且未提交。本次会话已将其妥善完成。

**P108 交付的内容**（[计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P108.md)，已针对审计进行验证）：

- **供应时间基准 (IRAS earlier-of rule)** — 模式 **v1.2.16**：`invoicing.document.tax_point_date`，在批准时打戳，当付款早于发票时在分配时移回；**两种** F5 实现均聚合 `COALESCE(tax_point_date, document_date)`；跨越 FILED 边界的移动会记录操作员警告，从不阻塞现金
- **申报审查门限 (audit 2's H-01c)** — 箱体检索（box overrides）现在需要先经过 `REVIEWED`（类型化的 400，行锁）；普通申报保持免审查（API 指南 3.42.0 中标注为 BREAKING）
- **TX-E Box 5 排除 (audit 1's M-03)** — 种子 `f5_purchase_box` 5 → NULL + 实时主机的幂等 UPDATE
- **免税额 + 分摊警告** — `net_gst_de_minimis` + F5 读取及网页面板上的 `warnings`

**本次会话运行的验证矩阵 — 全部通过：**

| 门限 | 结果 |
|---|---|
| Backend pytest ×2 | **1807 × 2** (48.75s / 48.18s) |
| vitest | **916/916** (113 个文件) |
| e2e:full | **79/79** (4.9分) |
| Mobile-nav 探测 | **17/17 — 第 46 次连续 TailwindCSS v4 结论：无缺陷** |
| rls_smoke / corpus 门限 | **13/13** / **4/4** (徽章 2802) |
| ruff · format · mechanical · lint-scripts | 0 / 0 / 0 / 0 |
| mypy 棘轮 / tsc / eslint | 679/823 正常 / 0 / 0 个错误 |
| 截图 983–989 | 已进行 DOM 真值 + 像素验证 |

**坦诚的重述：** 前两次 e2e 运行各丢失了一个测试，原因是**不同的** SIGKILL 故障——这被根本原因追溯到内核 OOM killer（4GB 沙箱 cgroup vs 1.02GB 预热的 Next.js 开发服务器），而不是代码。在重启新的开发服务器并关闭残留的 :8001 rls 服务器后，第三次运行顺利通过了 79/79。捕获配置脚本还发现了两个实际缺陷（组织创建时缺失 RS 代码；`approve_document` 需要用户）——两者均已修复并合并到脚本中。

**交付物：** `main` 分支上的两次提交（`ef769168` feat + `fe9fa2f8` 文档）已通过 SSH 包装器**推送到 `git@github.com:nordeim/ledgersg.git`** — 包装器自身的验证确认远程 `@ fe9fa2f == local HEAD`，操作员密钥已销毁，树干净。产物：[P108 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P108.md) · [session_237](/home/z/my-project/ledgersg/docs/session_237.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [截图 983–989](/home/z/my-project/ledgersg/docs/screenshots/)

**前向登记（针对未来的 P109）：** M-02 分摊归因表 + TX-E 拆分，纯发票前定金 GST 单证，M-8 规定期限/F7/F8/IGDS，PINT-SG 伪影供应商 + 实时 AP 往返，宽 except 批次，日期线扫描，hermetic 套件。
