I'll continue from where the last session left off: P269 work is committed locally but the push failed due to the SSH key issue. The user has re-sent the key and requested the next full wave iteration (P270). Let me first assess the current workspace state.
Local state shows the P269 commit `755b4c71` is already in sync with `origin/main`. Let me fetch the remote to check for new upstream commits (session_545.md, PR1/PR3 docs referenced by the user).
P269 的推送已完成（远程仓库已有相关记录），且上游有一个新的提交 `69ef406a update session log`。让我来拉取并检查它。
The push from the last session **did succeed** — `755b4c71` (P269) is on the remote, and the owner pushed its session log as `session_545.md`. This cycle is **P270**. Let me set up a task plan and review the standing state.
P269 计划的 §1 已注册模型基线表——这是本周期的基础。现在让我验证环境状态（服务、数据库、服务器）并检查 P269 代码差异。
Backend is healthy. Let me locate PG/Redis tooling and verify both.
Environment is fully up (PG connected, Redis on 6379, backend healthy, web dev server). Now the code audit of recent waves — the P269 commit diff first.
P269 身份修复已成功应用。现在让我审核当前的 `coverage_service.py` 状态 —— 读取系列（P268 周期分支，P269 身份分支，额外读取）以及构建端。
The read family is clear. Now let me look at the GET wiring (views.py) — how `missing`/`extra` are exposed — and the P269 test module's idioms.
现在让我重新验证 PR1/PR3 规范文档以及 P269 完成报告的现有登记册。
PR1/PR3 are standing historical docs (P250-era) whose key claims were remediated across previous waves. Let me do the targeted re-validation pass against the current tree.
All PR1/PR3 standing claims hold at the current tree. Now let me review the audit reports 11–15 status for this cycle's targeted re-validation.
All standing audit rows hold. Now let me complete the P269-diff audit — the ratchet filter and the p159 gate row.
P269's diff audits clean. Let me kick off the backend baseline suite in the background while I continue the audit, then verify the content-drift gap at source.
Now let me validate the content-drift gap at source with a scratch reproduction — demonstrating the reads' current silence under content drift.
**Gap CONFIRMED at source**: after a source edit (amounts 100→250 / date), both reads answer `missing=0 extra=0` while the row carries the stale values — the GET presents a false all-clear. This is the content-grain arm of the read family (P268 period → P269 identity → **P270 content**).

Let me check the baseline suite and run the mobile-nav live check.
The runner passes args through to playwright. Let me run the mobile-nav live proof now (the 35th consecutive) — in parallel with the background pytest suite (separate test DBs, no conflict).
**移动端导航在线测试：7/7 通过 —— 连续第 35 次验证无 Tailwind-v4-bug**（抽屉使用了 v4 的 `translate` 属性系列）。让我检查一下基线套件的进度，并继续进行审计。
While the suite runs, let me read `coverage_position` — where the new stale key will wire in.
完整的全貌已经呈现。让我检查一下 view-level 测试、manifest 状态以及 env 清理工具。
在确定计划之前，让我阅读一下辅助函数 `_supply_type` 和 `_counterparty_name` —— 它们定义了对比基础。
The comparison basis is settled. Let me check the mypy ratchet mechanics (whether new test modules move the 3428 pin) and the vitest config, then write the plan.
The mypy tests ratchet counts errors (not rows) — a clean new module keeps the pin. Now the standing Django 6.1 re-check, live:
Django 6.1: still BLOCKED upstream (`django-celery-beat 2.9.0` pins `Django<6.1,>=2.2`) — REGISTERED, skipped per owner instruction. Let me check the baseline suite and then write the plan.
While the suite completes, let me verify the frontend doesn't consume the coverage GET keys (additive key → no web change), then write the plan.
The frontend consumes only `totals`/`rows` — the additive key needs no web change (vitest holds). Now let me write the P270 remediation plan.
Plan saved. Now let me check the baseline suite, then write the RED module.
Suite still running. Let me write the RED module now (run it once the baseline finishes).
在 RED 运行之前，让我先对照 wiring 模块验证一下 `auth_client` fixture 和 URL 惯用法。
URL fixed. Now I wait for the baseline suite to complete before the RED run (the shared-DB discipline).
Baseline suite: **4608 passed + 5 failed** — the failures should be the corpus gates reacting to the new P270 plan file (the expected pre-Wave-D class). Let me confirm each failure is that class.
The mypy tests ratchet is +2 (my new module has 2 typing errors — must fix, never re-pin). Let me inspect the other failures precisely.
All 4 corpus failures are the expected pre-Wave-D class (plan file + counts). The mypy +2 is my module's own defect — let me find and fix the typing errors.
Both errors are the RED state itself (the function doesn't exist yet) — they'll vanish at GREEN. Now the RED run:
**RED confirmed: 8/8 failed** (the missing function). Now GREEN — the `count_stale_source_documents` implementation in `coverage_service.py`:
实现已落地。现在进行 views.py 中的 GET 连接：
6/8 green; a3 and a6 need inspection:
The DB's own domain rules fired: approved document **numbers are immutable** (IRAS sequentiality) and documents can't return to DRAFT. Let me check the exact constraints to correct my test arms.
The domain rules surface: approved document **numbers are immutable** (the trigger) and VOID requires `void_reason`. Let me check the model's void field and any other triggers on document updates.
The trigger freezes only the number — status/amounts/dates/type stay free. Let me correct the module: a3 becomes the deadline arm (the number arm is structurally unreachable — the DB's own immutability rule), and a6 uses VOID + void_reason.
Let me also move the "both reads carry their side" pin to a4 (the type edit makes the new identity missing) and update the module docstring with the immutability discovery.
Now update the module docstring with the number-immutability discovery:
Let me correct the module docstring's finding paragraph — the number arm was never demonstrable (the trigger blocks it); the claim must match what was verified.
Now re-run the module — and update the plan's arm list to match the corrected rows.
**Root cause found**: per P263, `_coverage_deadline` rides the RETURN's filing dates — never the document's payment term. The read is correct; my test premise was wrong. The real deadline arm is a `filing_due_date` edit on the return. Let me fix a3.
**GREEN: 8/8.** Let me update the plan's arm list to match the corrected rows, then run the family regression.
One more plan correction — the §0 finding row claims a number-edit demonstration that the DB trigger actually prevents:
Plan aligned. Now the family regression — peppol + gst families:
Both families green (peppol 172 = 164+8 ✓, gst 818). Let me verify the mypy tests ratchet state (the +2 should be resolved now).
Tests mypy ratchet holds at 3428/3428. Now Wave C — the screenshots script first.
All 7 captured, v4 translate family intact. Now the PIL verification:
Same shape as P269 (drawer is fullPage). Let me redo the verification with the family's assertion shape:
Screenshots verified. Now the `.env.example` sweep:
Env sweep: zero drift (48-key parity; both deliberate absences documented). Now start the full certification suite in the background while I write the docs batch.
Let me also update the API guide's main coverage-GET body (the P268 pattern updated it in-step):
Now DEPLOYMENT.md §13 — the operator row and expected count:
The count-dependent surfaces wait for the measured count. Meanwhile, the sandbox SKILL lessons (not count-dependent):
Now the backend Docker service script version bump:
Suite at 29%. Meanwhile, let me run the web gates (vitest, tsc, eslint) — independent of the backend suite:
Ruff ×3 green. Let me check the web gates and backend suite progress:
The background web-gates job died silently. Let me re-run vitest in the foreground:
Web gates green: vitest **1343/1343**, tsc **0**, eslint **0 errors (4 standing warnings)**. Backend suite check:
**Measured: 4617 passed + 4 failed = 4621 collected** (the +8 confirmed). Let me verify the 4 failures are the expected corpus-gate class:
Exactly the expected 4 (the poster/manifest re-aim family). Let me confirm ZERO-SKIP, then run the corpus re-pin.
ZERO-SKIP confirmed. Now the corpus re-pin — let me find every count-bearing row across the corpus files:
Now let me check the remaining count sites (hostinger, poster, docker SKILL) and then run the corpus re-pin:
Now the corpus re-pin script with specific sweeps (the P234 doctrine):
The 4th README pair was actually DEPLOYMENT.md's line. Let me fix the script:
Part 1 done. Let me check whether README carries a P269 milestone row (the P270 milestone prepend decision):
This README comment shows 4612 — potentially a P269 re-aim miss. Let me check the P269 diff for this line:
**A real P269 corpus defect surfaced**: the P269 re-aim wrote the *projected* 4612 into README's expected-output comment and the 4613 correction missed this line — exactly what the p84 gate caught. Fixing it to the measured P270 count:
Now the manifest:
Now the CHANGELOG 3.100.3 entry:
现在让我验证一下在重新 `re-pin` 之后，`corpus gates` 是否已变为绿色（通过）：
README's intro line carries the P269-era projected **6,041/4612** — another p84-caught drift. Let me read the p110 gate expectation, then fix all three sites:
**All 29 corpus gates GREEN.** Now the logs — worklog entry first:
Session log saved. Now the final certification runs — e2e full + backend suite in parallel, then the ratchets sequential:
Mypy product ratchet flags 9 errors in my new service code. Let me inspect and fix:
The FK is Optional — mypy can't narrow through the ORM filter. The explicit None-check fix:
Both mypy ratchets green (0/0 + 3428/3428). Quick ruff check on the service edit, then wait for the parallel runs:
The backend suite shows 2 unexpected failures. Let me inspect:
Two more surfaces missed. Let me find and fix both:
The gate reads `docker/README.md` — the missed surface. Let me fix both:
The e2e run died silently (empty log). Let me investigate and re-run:
Background npm jobs die in this sandbox — running e2e in the foreground:
**e2e 86/86 (6.3m)**. Now the final backend confirmation run, then the warnings-ratchet (sequential):
While the suite runs, the completion report:
**CONFIRMED: 4621/4621, ZERO-SKIP.** Final gate — the warnings-ratchet (sequential):
All gates green. Let me update the todos and review the working tree before commit:
32 files — exactly the expected set, no strays. Final integrity sweep, then commit:
Commit `6a1e2957` landed (32 files, clean tree, fast-forward parent `69ef406a`). Now the SSH wrapper push — key setup first:
Key written (399 bytes, byte-exact). The wrapper dry-run:
**Dry-run clean** (`69ef406a..6a1e2957`). The real push:
Push verified — remote == local HEAD (`6a1e2957`). Final key cleanup:
## P270 (session 546) — 已推送至 `main` 分支，提交哈希 `6a1e2957` (32 个文件)

**认证：** 后端 **4621/4621** (4613 + 8, ZERO-SKIP) · vitest **1343/1343** · e2e **86/86** (live backend, 6.3m) · tsc/eslint **0** (4 个固定警告) · mypy **0/0 + 3428/3428** · ruff ×3 **0** · warnings-ratchet **196/196** · badge **6050** · schema **保持 v1.2.89** · census **保持 48/157**。远程仓库 == 本地 HEAD，密钥已销毁。

**已修复内容 (TDD，RED 优先)：**
- **缺失读数的诚实性 (stale read，读数系列的内容分支)** — 在构建之后，对源单据金额的修改被读取为 `missing=0 extra=0`，而行中携带的是过期的净额/GST (通过临时重现现场验证)。新增 `count_stale_source_documents` 以审计构建所物化的相同内容；GET 请求增加了 `stale_source_rows` + 三选一的 `ledger_stale`。
- **RED 阶段浮现了领域规则** — 法律单据编号在批准后被冻结 (`trg_document_number_immutable`，IRAS 顺序性)，VOID 需要 `void_reason`，截止日期的偏移分支是 *申报回执 (RETURN)* 的申报到期日 (P263 法定对，绝非单据的付款条件) — 已作为约定固定，不可达分支保留为深度防御。
- **P269 时代的语料库漂移**被 p84 门禁捕获 (README 带有 *预测的* 4612/6,041) — 已重新调整为测量值。

**实时验证：** 移动端导航 **7/7 — 连续第 35 次**无 Tailwind-v4-bug 证明；7 张经 PIL 验证的截图；.env.example 无偏移 (zero-drift)；Django 6.1 仍在上游阻塞 (已按指令跳过)；z-mirror 等待您的反馈。

关键工件：[P270 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P270.md) · [完成报告](/home/z/my-project/ledgersg/docs/P270_session546_completion_report.md) · [会话日志](/home/z/my-project/ledgersg/docs/session_546.md) · [变更日志](/home/z/my-project/ledgersg/CHANGELOG.md)。

注册的构建侧决策（校验和列、版本戳、批量插入 upsert、删除策略、同类群组模型、过账工作流、保留策略）等待您的指示。
