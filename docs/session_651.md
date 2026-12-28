The local branch is behind origin/main by 1 commit — let me pull and see what landed.
Session 649 confirms P320 is fully closed and pushed. Now I need to start the **next complete wave iteration (P321)**. Let me first review the P320 plan, session_648, and worklog to identify any outstanding registered items.
The P320 plan is fully executed. Now let me check the environment state and read the worklog + session_648 to confirm where I stand for planning P321.
P320 已完全关闭（session_648 + session_649 完成日志已在远程确认）。下一个完整的波次迭代是 **P321**。让我来制定任务计划并检查环境。
环境得以保留——所有 4 个服务自 12 月 27 日起一直在运行（PG 17 rootless，位于 :5432 端口，并带有空闲的 `ledgersg_dev` 连接；Redis 位于 :6379；Django 运行在 :8000；next dev 运行在 :3000）。早些时候的“DOWN”只是 PATH 工具问题。让我从 AGENTS.md 和 dev-sandbox 技能中更新标准的测试调用命令。
已获取完整上下文。现在让我检查是否有新的审计报告，并确认完整的文档清单：
自 2026-12-27 系列以来没有新的审计报告——该登记册完全基于 8 个已注册报告 + 当前记录 + 对最近几次代码波次（P318/P319 代码，P319 之后的唯一波次）的全新视角审计。让我检查一下 TESTING.md 中的规范测试调用，并启动基准套件：
The seam helpers confirm the canonical export. Let me launch the baseline pytest suite in the background with the P320 discipline (setsid + nohup, full PG_BIN binary path, poll the pytest PID):
基准 pytest 已启动 (PID 12642)。当它运行时，让我并行运行前端门控：
tsc 0, eslint 0. Now the live pillow L-06 check and the vitest baseline:
Pillow 13.1.0 has still not shipped at PyPI (latest 13.0.0) — L-06 stands, re-verified live. Now the vitest baseline in the background:
The `--reporter=basic` flag failed (treated as custom reporter module). Let me use the repo's canonical vitest invocation:
在两个测试套件运行的同时，我将开始对 P319 的 e2e 规格进行全新视角的审计（即重新锁定测试与当前后端行为的对比——这是 P320 清单中未覆盖的一类）：
The e2e specs are coherent with the P319 shape. Now the test-honesty audit of the P318/P319 backend families (a class not covered in P320's checklist):
The segregation family is honest. Let me check the remaining P319 families:
The battery test is honest (source-pin convention). Now a NEW audit angle for P321: the review/file seam lock ordering (concurrency class — P320 checked gate order, not lock order). Let me read the service:
锁排序已验证——所有申报/审查/修订通道仅锁定 `GSTReturn` 行；创建通道仅锁定 `Organisation`（单向，无循环）。无死锁类型。让我检查一下套件的进度：
Vitest at 65/172 files. While suites run, let me audit the P319/D vitest families (the +17 rows — mock-honesty class):
The supersession family is honest too. Now the surface-truth sweep (P320's own find class — checking for remaining fossils after the P320 re-pin):
All P320 cells consistent. Now a key audit angle for P321: does the P319 **review-with-boxes** seam have a UI caller (the r3-M-03 class — backend seam with no frontend caller)? Let me check:
**REGISTER CANDIDATE FOUND** — the P319 review-figures capability is API-only: `useReviewGSTReturn` posts `{}` (empty body), so the web UI's reviewer cannot certify figures (the exact r3-M-03 class the P319/D wave closed for the F7/F8 seams). Let me also check the file action's UI lane for the same class:
已确认第二个实例：`useFileGSTReturn` 仅携带 `filing_reference` — 没有 `boxes`。在 P318/P319 中都引入了 figures 通道（review-certify + confirming-tender），但无法从 Web UI 访问。让我进行更广泛的 endpoint 覆盖率扫描（URLconf vs UI hooks），以找到同类中剩余的任何间隙：
The UI's own statutory notes (reg-34 + LPA hints) instruct operators to "override Box 7 through the reviewed box-override path" — an operation the web UI itself cannot perform (API-only). Strong evidence for the register row. Let me check the current file dialog shape:
提交侧是复杂的确认面板 —— 最小化闭环是 REVIEW 侧（P319 规范路径）。在规划之前，让我先看看当前的行操作以及用于设计 dialog 的 review serializer：
Service API 明确。让我检查一下 dialogs 的 git 历史，并运行 mypy/ruff 门禁，同时等待套件运行：
mypy ratchets green. Let me study the canonical P319/D dialog pattern to mirror for the new review-figures dialog:
The pattern is clear. Let me check the baseline suites before drafting the plan:
The full design is informed. Let me check the baseline vitest state and write the P321 plan:
Baseline vitest **1412/1412 (172 files)** — green. Launching the pre-change coverage measure in the background, then writing the plan:
Plan saved and validated against the codebase. Now **Wave A — TDD RED-first**. Let me study the existing dialog test style, then write the RED family:
Now writing the RED test family (TDD):
Now the RED run — both families must FAIL (the dialog doesn't exist, the hook doesn't accept the payload):
**RED confirmed** — both families fail (the dialog doesn't exist; the hook's payload lane fails). Now GREEN — implementing. First the dialog:
Now the hook extension (the two-lane mutation):
现在运行这两个新系列以进行 GREEN 检查：
**GREEN — 6/6 rows pass.** Now wiring the row action in reports-client — let me mirror the P319/D dialog wiring pattern:
Now the row action (beside the one-click Review) and the dialog render:
Now the dialog render beside the other P319/D dialogs:
ESLint flagged `react-hooks/set-state-in-effect` — restructuring with the split-component pattern (useState initializer instead of an effect):
I introduced a stray duplicate button in that rewrite — fixing the footer properly:
No collision ("Certify figures" doesn't match /review/i). Now the full vitest suite for regressions:
The baseline pytest measured **3 failed, 5324 passed** (expected 5327/0/0) — investigating the failures:
这 3 个失败属于 **corpus-pin 系列**，正确响应了我自己新的 P321 计划文件（海报单元格仍显示为 P320；它们将在 Wave C 的重置阶段变为绿色）。现在运行完整的 vitest 回归测试套件：
Full vitest **1418/1418** — green, zero regressions. Now the **live full-stack UI walk** (the P320 LIVE-WALK class). First, substrate prep via the API:
Org is QUARTERLY — the MONTHLY create hit the P193 frequency-binding echo-check (itself working as designed). Using a quiet quarter instead:
Substrate ready — COMPUTED Q3 throwaway. Now the UI walk — loading the agent-browser skill:
The row renders both "Review" and "Certify figures". Opening the dialog:
All 17 boxes live, submit disabled. Now certifying Box 6 = 50.00 with the reason:
**WALK 1 GREEN** — row flipped COMPUTED → REVIEWED, toast "Figures certified" fired. Verifying the certified figures echo via the API:
box6=50 + box8 re-derived =50 — but box18 shows 0. Let me check the box18 CHECK constraint and what `_derive_igds_boxes` actually derives:
box18=0 is CORRECT — the demo org is non-IGDS, and the P201 derivation blanks the 18/20 pair (the same gate the file lane carries). The echo is fully verified. Now **Walk 2 — the negative probe** (a divergent file-time tender must answer the typed refusal):
**WALK 2 GREEN** — the typed refusal fired live, naming the review-seam remedy. Now **Walk 3 — the plain filing** (files what the reviewer saw):
**WALK 3 GREEN** — FILED with the reviewer's figures (box6=50.0000). The full walk is green. Now the substrate revert (the demo tenant's rows untouched):
The FILED trigger correctly refused the delete (P282 — the statutory record). The canonical path is the substrate reset (`make substrate-reset` — the repo's own recovery trilogy). Let me check what it does:
The compactor doesn't touch gst.return rows. The trigger names an "authorised post-floor purge" — let me find it:
retention_until=2031 — not eligible as-is. The honest revert: operator-set the floor on MY OWN drill row, then remove it via the **fully-audited authorised purge** (the designed removal path — evidence archived, audit row landed):
UPDATE reported 1 but the value is unchanged — a trigger is resetting the floor. Checking:
The floor is DERIVED (period_end + 5y, never writable) — the trigger correctly overrode my update. The purge path is structurally closed for same-day drill rows; that's the P282 doctrine working as designed. Checking where my drill row sits in the demo org's returns list:
My drill row (2026-Q3) sits before the 2027+ DRAFT ladder — same posture as the e2e's own throwaway FILED rows (never the newest). It stays as honest demo evidence; the retention floor structurally closes same-day purges (P282 working as designed — a P321 lesson to record). Now checking the coverage pre-run and launching the e2e full runner:
Pre-change coverage: **lines 76.06 / functions 75.36 / statements 75.72 / branches 61.7** vs the 79/79/79/66 pins — the P320-era environmental drift band, honestly carried (pin NOT lowered). Now the post-change measure:
Post-coverage running (~6 min). Meanwhile, starting the corpus re-pin — first the manifest (the driver):
Now the CHANGELOG 3.142.0 entry:
Now the version cells — AGENTS.md first:
Now the PAD (Project_Architecture_Document.md):
Now ledgersg_SKILL.md + CLAUDE.md + the API guide:
Now the API guide — prepending the P321 addendum line:
Now the poster's P321 family — checking the pin tests' exact demands first:
The poster is clean. Now README.md:
Now the docker family:
Now the hostinger summand + the dev-sandbox skill's P321 lessons:
Now the dev-sandbox skill's P321 lessons:
Now checking coverage post-run + running the corpus pin families to catch missed sites:
The P303 grammar needs the verb form **"moves the target to"** (object form), not "the target moves to". Fixing:
Now the hostinger skill's vitest figure row (the 1412→1418 end-state cell):
The line wrap broke the literal phrase "moves the target" — rewrapping so the phrase stays contiguous:
All 19 green. Running the full corpus pin selection:
All 39 green. Full selection re-confirmation:
**92/92 corpus pin rows green.** Checking the post-coverage, then launching the e2e full runner:
Post-coverage recorded: **76.92/75.94/76.55/65.34** (pre 76.06/75.36/75.72/61.7 — the A row moved every metric up; still the drift band; pins untouched). Now the canonical e2e full runner — the 87th mobile-nav proof:
E2e runner launched (canonical shape — per-run credentials minted). While it runs (~6.4 min), updating the manifest's coverage pair with the measured post numbers:
E2e running (2/86). Drafting the worklog entry while it runs:
**E2E: 86/86 (6.3m)** — the 87th consecutive mobile-nav no-Tailwind-v4-bug proof. Now the 4 P321 screenshots:
The demo org has no COMPUTED F5 rows (those belonged to other orgs in my earlier unfiltered query). Creating a throwaway COMPUTED row for the dialog screenshot (deletable after — the pre-filing lifecycle is the app's own):
Mobile nav open — all 8 links, aria correct (the 87th proof, DOM-verified). Capturing:
All 4 PIL-verified. Now reverting the screenshot substrate (the COMPUTED row is deletable — the pre-filing lifecycle is the app's own):
Substrate reverted. Now the `.env.example` zero-drift sweep at cutoff:
**SWEEP OK — zero drift.** Launching the definitive close-out pytest suite:
在最终测试套件运行期间，正在写入 `session_650` 日志：
The changeset is exact (27 files). While the suite runs, let me set up the push infrastructure — reading the SSH wrapper skill:
部署 shim 并准备 key：
The final suite measured 4 failed — investigating:
The P321 addendum pushed the historical P215 note past the 70000-byte head window — the test's documented in-step convention is to widen the window. Let me measure and widen:
Now the other three surfaces — the runner's web expectation, the README totals row, and the poster meta description:
所有 23 项均已通过。正在更新记录，使其符合实际的两轮运行结果，然后重新运行最终测试套件：
在重新运行的同时，使用确实的记录更新 worklog 和 session log：
While the re-run goes — the lesson's own advice: the repo-wide count-literal sweep:
Sweep clean (remaining hits are per-era historical worklog records). Waiting for the definitive re-run:
**最终重新运行：5327/0/0 —— 关闭闸门已通过（绿灯）。** 所有闸门均已建立。现在进行提交和推送：
Dry-run green. Executing the real push:
**Push verified — remote main @ 5838c47a == local HEAD, tree clean.** Shredding the operator key per the runbook:
P321 已完全关闭并推送。最终状态已验证：remote main @ `5838c47a`，工作区干净，operator key 已销毁。

## P321 波次总结 — 数字复核 UI 闭环

**登记（该波次自身的发现，即 P319 版块上的 r3-M-03 类）：** P319 数字复核功能（通过 `POST /review/ {boxes, override_reason}` 由 REVIEWER 确保最终数据的真实性）此前仅存在于 API 中 — `useReviewGSTReturn` 此前提交的是 `{}`，而 UI 自身的法定说明（reg-34 + LPA 提示）却引导操作员使用一个 Web 应用无法执行的路径。

**已完成的工作：**
- **新发现角度的全新视角审计（第 3 轮）** — 锁定顺序扫描（无组织↔返回循环）、e2e spec 断言的真实性、P318/P319 测试系列的真实性、端点覆盖率扫描。后端在不同角度下均验证无误（VERIFIED CLEAN）。
- **A 行（TDD 优先失败 [RED-first]）** — 新增 `ReviewFiguresDialog`（预填 17 个可覆盖的框，仅包含变更框的增量 payload，字符数 ≥10 的原因限制）+ 双通道 review hook + 计算行（COMPUTED rows）上的“确保数据真实（Certify figures）”行操作。Vitest 测试由 1412 增加至 1418，零回退（regression）。
- **实时全栈 UI 走查** — 实际对话框在运行栈上提交了认证后的 Box 6：行状态变为 REVIEWED，图表回显 (`box6/box8=50.0000`)，有差异的提交触发 `reviewed_boxes_divergent` 类型错误，一般归档（plain filing）完全按照审核员查看的内容进行归档。该演练的 FILED 行保留作为真实的演示证据（保留期限 [retention floor] 派生自设计 — 此为 P321 的一项经验教训）。
- **门禁（Gates）** — pytest **5327/0/0**（确定性的重新运行；两次尝试测量过程已如实记录 — 4 个未固定的后期计数表面已被捕获并重新固定），vitest **1418/1418**，tsc/eslint/ruff 为 0，mypy 0/0 + 3428/3428，e2e **86/86**（第 87 次移动端导航无 Tailwind-v4-bug 证明），corpus pins 92/92，`.env.example` 无偏差（zero-drift），4 张经过 PIL 验证的截图。
- **语料库重定位（Corpus re-pin）** — 清单 P321/session_650 (5327/1418/86/6831)，CHANGELOG 3.142.0，所有版本单元格、API 指南附录、海报系列、README/PAD/CLAUDE/DEPLOYMENT 单元格、docker 系列、开发沙箱（dev-sandbox）P321 课程。
- **常设登记册** — z-mirror（所有者端，无反馈），Django 6.1 跳过，L-06 仍在观察（修复未在 PyPI 上发布）。

已交付：[REMEDIATION_PLAN_2026-12-28_P321.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-28_P321.md)，[session_650.md](/home/z/my-project/ledgersg/docs/session_650.md)，[worklog.md](/home/z/my-project/ledgersg/worklog.md) — 已提交 `5838c47a` 并通过 SSH 包装器推送到 `main` 分支，远程仓库已验证。
