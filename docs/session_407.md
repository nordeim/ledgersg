I'll start by internalizing the operating instructions from the pasted content, then set up a structured plan for this large multi-phase task. The user has explicitly instructed me to proceed with best judgment on open decisions, so I'll skip clarifying questions and begin.
No existing repo. Cloning fresh:
Repo cloned at commit `1c7496d5` (independent audit reports 3-7). Let me survey the structure and file sizes to plan my review efficiently:
The `docker/` folder already exists from a previous session — the task is review/update rather than create-from-scratch. Let me check the key files the user named:
This is a very mature repo with extensive prior sessions. Let me read the most recent session docs myself (small and critical), and dispatch subagents to digest the giant documents in parallel:
Session 405/406 confirm: P200 wave pushed (`51fc0dfa`), then the owner committed 5 new audit reports (`1c7496d5`) — my new input. Now I'll dispatch parallel subagents to digest the massive docs and validate the 5 audit reports against the codebase, while I set up the environment myself:
All 9 subagents returned a comprehensive picture. The 5 audit reports validate to a clear set of actionable findings (deduplicated):

**VALID code issues to fix (P201 wave):**
1. **HIGH (statutory)**: IGDS Boxes 18/20 leak into non-IGDS FILED returns — `file_return` seam ungated (`return_service.py:1495-1498`)
2. **MEDIUM (statutory)**: F5↔FILED-F8 overlap guard gap — F5 files over a FILED F8 (service + DB trigger)
3. **MEDIUM**: Contact role gate missing — purchase bills accept customer-only contacts
4. **LOW cluster**: backslash-blind login redirect (3 sites), negative GST rate silently→0, duplicate-window skip ignores `return_type`, frequency echo-check bypass, TOTP error-code inconsistency, FILED-status message branch, pagination `next` leaks `http://localhost`, hardcoded health `version 1.0.0`, `snapshot_sha256` excludes as-filed boxes, monthly period anchor backward
5. **INFO**: doc-head drift, 2 range-pinned deps

**INVALID/no-action**: demo-org 404 (not reproducible), NULL-frequency premise, UEN checksum (design), dev-env posture items (owner-declared intentional).

Now updating my TODO and starting environment setup. Let me read the setup scripts:
Let me check what survived from previous sessions, then run the setup legs:
Full rebuild needed — only a stale chromium-1200 survived (the known trap; repo needs 1208). Running the four setup legs:
All 4 legs green (chromium-1208 installed). Now the DB provisioning per the sandbox skill — let me extract the exact commands:
Now provisioning roles, both databases, schema load, grants, and statutory REVOKEs:
PATH doesn't persist between calls — retrying with inline PATH:
Census **42/141 on both DBs** — matches the expected numbers. Now framework tables + server startup. Let me check the daemonize procedure:
Backend up on :8000 (401 as expected on fresh DB). Bootstrapping the demo substrate:
Let me split this and diagnose:
All five services live. Running rls_smoke (17/17 expected):
verify-email token discovery failed — let me check the log family:
The :8001 server needs the app-role env + development settings (console email backend prints the token). Restarting correctly:
The known P138 trap — schema load leaves `ledgersg_app` NOLOGIN. Setting the documented password explicitly:
**rls_smoke 17/17 LIVE as ledgersg_app** — the environment battery is complete. Now the static gates baseline (ruff, mypy, tsc, eslint):
All static gates green (ruff ×2 0, mypy 0/0 + 4314/4314, tsc 0, eslint 0). Kicking off the baseline pytest run in the background:
Vitest + Playwright suites are fully configured with coverage ratchets. While pytest runs, let me examine the key code seams for the P201 legs. First the IGDS file seam (the High finding):
Let me examine the DB CHECK constraints and the REVIEWED override path to design the fix correctly:
`box19` is in the REVIEWED override list — the design must handle that. Now examining Leg B seams (the overlap guard + DB trigger):
Let me understand the F8 doctrine before designing Leg B, plus check pytest progress:
Now the DB trigger and F8 creation clamp:
The gap is confirmed in both directions. Let me study the schema rung format (v1.2.57) to write the v1.2.58 rung correctly:
No version constant pinned in tests — the rung is comment + conformance gated. While pytest runs, let me read the remaining Leg C/D seams in batch:
All seams confirmed. Let me check the F7 amend path for the same IGDS re-derivation, and pytest progress:
The design is complete. Writing the P201 remediation plan now (following the P199/P200 house format):
Plan saved. Checking the baseline pytest run:
pytest at 61%. While it runs, let me study the test conventions for the Leg A RED module:
Let me read the file_return override-merge region to place the fix precisely:
Override merge precedes the seam — design confirmed. Writing the Leg A RED test module:
Now running the RED (baseline pytest should be near done — checking it first):
pytest still running (~61%). While waiting, let me study the P196 F8 test fixture for Leg B's RED module:
Let me check how the schema conformance gate works before writing the rung:
No dereg gate on the create path — the adjacency row is valid. Writing the Leg B RED module:
The F7 block is tolerant of a source-less F7. Fixing my module's import/fixture issues:
Now the Leg C web test. Checking the lib test conventions:
Baseline pytest: **5 failed, 3446 passed** — investigating the failures before proceeding:
FK violation reproduced in isolation. Reading the test setup:
Let me probe this directly in a shell to find the root cause:
The dev DB works fine — the failure is test-DB specific. Comparing the constraint definitions on both DBs:
Both constraints identical. Let me check the AppUser model's table and testing settings' DB user:
Let me capture the full traceback's test-side frames:
The UPDATE doesn't touch `user_id` — something deeper. Writing a probe test to introspect live:
The probe PASSES — so the failure is data-dependent. Let me see the exact failing SQL:
Let me check the actual leaked rows in the test DB:
**Root cause found**: leaked PENDING outbox rows with dangling `user_id` (user never persisted). Let me verify the UPDATE behavior on a dangling row manually:
The manual UPDATE succeeds — so the failure is data-state-dependent. Checking conftest cleanup logic and transaction=True tests:
Let me read the full claim SQL block carefully:
Let me empirically test the FK behavior in a transaction with an uncommitted user:
Same-transaction works. Now testing the claim+update sequence on the dangling rows:
**Root cause established**: after an `app_user` INSERT in the same transaction, PostgreSQL's RI machinery re-checks the `email_outbox` FK on UPDATE — and my test DB holds 3 leaked rows with dangling `user_id`s from the earlier failed runs. The canonical remedy is the documented one: reload the schema into the disposable test DB only. Cleaning up and reloading:
The 5 failures were test-DB state poisoning (fixed by the documented reload). Now measuring the Leg A RED:
The non-IGDS RED row reproduces the audit's exact leak. The IGDS fixture violates `chk_igds_requires_gst` — fixing the fixture:
**Leg A RED: 2 failed (the leak rows), 2 standing pins pass** — the exact TDD shape. Now the GREEN: implementing `_derive_igds_boxes` and threading it through the three seams:
Now implementing the helper and threading the three seams:
A formatting nuance — the declaration renders `0.0000`. Fixing my test's expected value:
**Leg A GREEN (4/4 + families)**. Now Leg B RED measurement:
3 RED (guard rows), 3 GREEN (doctrine pins). Checking existing message assertions before writing the fix:
Tests pin codes only — safe to extend messages. Implementing the Leg B service + create-side guards:
Now the create-side predicate:
The create-side code is `overlapping_period` (not `overlapping_filed_period`) — fixing my test's assertion:
Now the v1.2.58 schema rung. Let me check the twin-precedent format (v1.2.53):
Now I'll update the schema: trigger function body in place, the v1.2.58 rung block, changelog entry, and the stale comment fix:
Now appending the v1.2.58 rung block and its changelog entry:
Applying the v1.2.58 rung to both live DBs (rung-only, idempotent):
The dev DB shows 56 vs 42 — investigating what changed:
Census holds (42 domain / 141 policies with the canonical filter). Now the Leg B GREEN measurement:
The trigger now refuses the INSERT — the file-time row needs the pre-existing-F5 shape (created before the F8 files). Restructuring:
Now updating the P196 control test to the new (stronger) contract:
Order issue — the stale F5 must be created while the F8 is still live. Fixing:
**Leg B GREEN: 69/69 family**. Now the doc rider — fixing the P196 plan prose:
Leg B complete. Now Leg C — the web safe-redirect guard. Checking the login page imports first:
Writing the Leg C RED test first:
RED confirmed (module missing). Writing the helper (GREEN):
Now adopting at the three login sites:
**Leg C GREEN (8/8 + tsc 0)**. Now Leg D — checking existing test locations for the D-seams:
mfa-card doesn't branch on the code — unifying to the dominant `invalid_totp`. Let me view the health view for D8 design:
Let me examine the contact create flow for D10:
Now writing all Leg D RED modules in one batch:
Now the remaining four D modules (status copy, pagination, health, snapshot hash, contacts):
`pagination_fx` lives in the p25 module — moving the D7 rows there instead:
Now the D7 rows go into the p25 module with the pin re-aim:
Now the D10 contact module:
Both conventions work. Writing the D10 module now:
Before the RED run, let me verify `create_document`'s line schema and the `test_organisation` fixture:
Now running all Leg D modules for the RED measurement:
RED measured. Checking the both-ways contact failure reason:
RED fully measured across Leg D. Implementing all GREEN fixes — D1 (negative rate):
Now D2/D3/D4 (the create-periods seams in return_service):
Now D5, D6, D7, D8, D9 in batch:
Now D7 (pagination) and D8 (health version + settings knob):
Now the `LEDGERSG_BUILD_SHA` setting in base.py:
Now D10 — the serializer mapping + document role gate:
The edit ate the class declaration — fixing:
Now the document role gate in document_service:
Now the re-aims: p136 confirm pin, p151 hash pin, frontend mock:
Now the p151 hash pin re-aim and the frontend mock:
All D fixes in. Adding the `LEDGERSG_BUILD_SHA` knob to both env examples:
Now the Leg D GREEN measurement:
_page_url works in isolation. Debugging the actual test response:
Found it — `parse_qs("?" + ...)` bakes the `?` into the first key. Fixing:
Lines need `tax_code_id` too — mirroring the p40 line shape:
All Leg D GREEN. Now Leg E — dep pins and the static gates:
Ruff has 1 unused import; mypy tests ratchet grew +70 from my new files — they need clean typing. Checking per-file errors:
Fixing the typing across all 8 new test files. First the error details:
Systematic fixes. Dropping the unreachable None-rate row and typing all 8 files:
The +2 delta is from my untyped p25 rows. Annotating them:
My hash-test edit added one `d[...]` access. Adding the None-assert (house pattern):
All static gates green (mypy tests actually shrank by 1). Now web gates:
vitest 1287/1287 (155 files, +8) but reports 1 error — investigating:
vitest confirmed clean (1287/1287, 155 files). Checking the full pytest progress:
11 failures across expected families (version-header gates + re-aim candidates) plus surprises. Examining each:
Both failures share a root cause: existing callers POST `contact_type: "CUSTOMER"` (uppercase) — the corpus already uses the vocabulary. Checking all senders, then making the mapping case-insensitive:
The web frontend already sends `contact_type` ("CUSTOMER"/"SUPPLIER"/"BOTH") — the audit's exact finding. Checking the conftest helper's mapping convention:
The model already has UPPERCASE `contact_type` — my serializer must expose it with the model's vocabulary. Rewriting:
The service derives the column from flags and takes `**kwargs` — my serializer must pop, not pass through. Fixing:
Now updating my test module to the UPPERCASE vocabulary:
Now examining the anchor pins (p158/p111) and the p99/p26/p112 gates:
The pins encode the old backward anchor; the P158 doctrine itself says forward is THE contract. Re-aiming both pins per the audit. Checking the p111 helper's start date:
Now the p99 derived-pair and p26/p112 failures:
**Critical catch**: the p99 corpus pins a legitimate box19 override capture on non-IGDS orgs (MES-deferred import GST, REVIEWED-gated) — and the DB CHECK's identity arm is the only legal shape for it. My typed refusal was over-strict; the honest design: the override flows (the P99 escape hatch), the leak stays closed (the no-override case). Revising:
Now rewriting my p201 test row to pin the capture contract:
Now rewriting my p201 test row to pin the capture contract:
Now the p26 peppol pin and p112 tree gate:
Two fixes: re-aim the p26 pin, narrow my broad except in `_api_version`:
All re-aimed families green. Now the 5 schema version-header gates:
The gates pin header==changelog-latest. Updating the header, the gate expectations, and DEPLOYMENT §13 in step:
Adding the v1.2.58 row to DEPLOYMENT §13's ladder:
The ladder is ascending — repositioning my row after the v1.2.56→57 block:
Row placed after the previous newest rung. Running all the version gates:
All gates green. Full pytest re-run to confirm:
While pytest runs, let me study the corpus bump machinery:
pytest mid-run. Meanwhile, the docs batch. First the AGENTS/CLAUDE heads:
Surgical head fix for CLAUDE.md (pointer + historical mark):
Now the CHANGELOG 3.99.34 entry. Reading the current head format:
Writing the CHANGELOG 3.99.34 entry:
CHANGELOG done. Checking pytest, then writing the bump script:
31 failures — inconsistent with the earlier state. Investigating:
The whole version-family gate set needs its in-step bump — there's a per-wave script for exactly this. Reading the P198 pattern:
Writing the P201 version-pin sweep script (mirroring the P198 convention):
The sweep is clean. Re-running the affected gates:
650/650 family rows pass. Launching the final full matrix run:
Now the API guide 3.99.8 update. Finding the specific rows to amend:
Writing the P201 addendum (inserted before the P198 one):
Heredoc unicode mangling — writing a proper script file instead:
Fixing a mangled character in the addendum title (↔):
The guide is complete. Now DEPLOYMENT §7 + §16:

The workspace survived with all P201 changes uncommitted (70 files). The session was cut off during "DEPLOYMENT §7 + §16". Let me re-establish the TODO list and verify the state of each remaining work item.
P201 计划已存在，并且 v1.2.58 阶梯（§13）已在 DEPLOYMENT.md 中。让我阅读 P201 补救计划，看看已经设计了哪些内容，以及还有哪些工作需要完成。
计划已完全制定。第 2–6 步已完成（会话日志中的所有 Legs 均为 GREEN；静态检查通过；版本扫描无误）。剩余步骤：7（完整矩阵）、8（文档批处理 —— §7/§16、海报、SKILL、docker/ 预期行、状态扫描）、9（截图、工作日志、commit、push）。让我检查一下状态清单机制和 `DEPLOYMENT.md` §7/§16 的结构。
Last wave's corpus script is `bump_status_corpus_p200.py` — a P201 one needs writing after the matrix numbers are measured. First priority: restart the environment (processes died with the sandbox recycle) and launch the full pytest matrix. Let me check the setup scripts.
The setup scripts are idempotent. Restarting PG and Redis now:
PG 和 Redis 已恢复在线。现在我来检查 venv 位置以及后端启动程序，以便让 :8000 端口的服务恢复运行：
venv 和 web deps 已就绪。后端 daemonized 已部署在 :8000 端口，并使用规范的 log path：
Starting both backend servers (:8000 daemonized + :8001 app-role for rls_smoke):
Both servers are up. Let me verify the D8 health fix is live, then launch the full pytest matrix in the background:
The health version shows "1.0.0" — need to check whether that's the installed package version (D8 fix working as designed) or the old hardcode. Let me verify:
D8 fix is working as designed — the version now derives from the installed package (pyproject's 1.0.0 is the source of truth, and health follows it). Pytest is running in the background. Now continuing the docs batch from the cut-off point — DEPLOYMENT §7 + §16. Let me find those sections:
DEPLOYMENT.md already is a fresh-host step-by-step guide. §7 (backend verification counts) and §16 (revision history) need their P201 rows. Let me look at the current §7 pytest-count text and the §16 tail:
§16 pattern confirmed — new rows go at the top. While pytest runs, I'll tackle the backend Docker config (the 4 files were untouched last session). Let me examine their current state:
The backend compose stack is mature (5 services, digest-pinned). The P201 Docker work is about aligning it with the wave's changes (health shape/build SHA, expect-lines) plus the orchestrator script. Let me check what the docker gate tests currently pin and what changed in them during the sweep:
Docker gate tests are already re-aimed to v1.2.58. Now let me check the orchestrator script and health checker for what needs P201 alignment:
Pytest 进度 61%。让我阅读 health checker 的 `_api_health` 以及 orchestrator 的 version probe，以设计 P201 docker 的改进方案：
现在让我阅读 02-test-db.sh 和 Dockerfile，以完成 Docker 设计：
Full Docker picture acquired. Now the TDD sequence for the P201 Docker wave — RED first. Let me check the gate-module convention from the P119 module:
The gate convention is text-pinning. Let me read the self-test block of check_docker_health.py before designing the RED module:
现在正在编写 P201 RED 门模块。首先检查 ruff/mypy 测试的规范：
在设计之前，让我检查一下是否有现有的验证点锁定了 `_api_health` 详情格式：
已明确。正在编写 RED gate 模块：
现在正在测量 RED：
RED：7 个失败，1 个通过（bash -n 现有行）。现在进入 GREEN —— 从 compose anchor 开始：
现在处理 Dockerfile —— ARG/ENV 烘焙：
有一个缺陷需要修复：如果 compose anchor 传递了一个空的 `LEDGERSG_BUILD_SHA`，它会在运行时覆盖 Dockerfile 中写入的 ENV。连贯的设计是：在 compose 的 `build.args` 中转发操作变量的配置（knob），同时保持镜像的 ENV 不被破坏，并让编排器的 `up` 命令将该配置默认为检出 SHA（checkout SHA）。让我来扩展 RED 模块以锁定这一逻辑：
重新考虑后：运行时 anchor 会覆盖镜像内置的 ENV——这破坏了来源声明（“容器被告知了什么”与“镜像是什么”）。更清晰的契约是仅通过 build args 来处理这个配置项。让我修改 compose 编辑内容和模块：
现在将共享构建锚点应用于 api/celery/beat：
没有可用的 docker 守护进程（已知限制 —— 静态验证）。改用 Python 验证 YAML：
Compose 合同已验证。现在修改该模块的第一行以匹配合同 B：
现在开始处理健康检查器的 GREEN 部分 —— provenance parser + `_api_health` 扩展：
Now extend the self-test with the provenance rows:
Health checker done. Now the orchestrator — first find the `.docker.env` generation block:
设计思路：构建的 SHA 必须在每次执行 `compose` 时刷新（过期的 `env-file` SHA 会是一个虚假的声明）。首先验证 P193 health gate 保持了 body 公共部分的 `version`：
`build_sha` 与 detail gate 无关 —— 探测机制运作正常。现在进行 orchestrator 的修改：
The version probe rows are precise. Now the 02-test-db.sh in-step comment:
Tightening the module's exec-probe pin, then measuring GREEN:
3 rows to fix — the Dockerfile ENV continuation shape and two regex mismatches. Let me see the exact failures:
Fixing all three — the module pins to the actual command forms, and the Dockerfile ENV onto its own line:
9/9 已通过。现在验证整个 docker gate 家族在修改后的文件上是否依然保持绿色，以及静态门禁：
Full matrix: **3495 passed, 0 failed** (launched before the docker module existed). Fixing the family test invocation:
87/87 个 Docker family 门已通过。接下来对新模块运行 mypy tests 棘轮：
Ratchet 状态保持，实际缩减至 4312/4314。现在正在验证完整的 `pytest` 摘要：
3495 个测试通过，0 个失败。正在更新 TODO 并转向 Web 端（vitest/e2e/mobile-nav）验证：
Vitest 1287/1287。现在执行 tsc + eslint，然后启动用于 e2e 的 Web 开发服务器：
端口 3000 已被某个服务占用 —— 让我确认一下它是否是残留的 dev server：
The dev server survived from the previous session (started 20:45, serving the remediated working tree). Let me check how the e2e full runner handles an existing server:
现有的服务器已被复用。正在后台启动 e2e:full，并并行进行 docs 批处理任务：
在 e2e 运行的同时 —— corpus bump 脚本的设计。正在读取 P201 数值遵循的 P200 约定：
The P200 corpus recipe is clear. Checking the current post-P200 anchor strings in each surface before writing the P201 script:
All anchors mapped. Let me find the corpus-truth gate that pins these surfaces to the manifest:
Drift gate confirmed (6 surfaces). Now writing the P201 corpus bump script:
正在验证两个 §8/§7 锚点形状，然后运行语料库更新：
Anchors confirmed. Running the corpus bump:
所有表面已更新。正在验证 drift gate 和 parity gates 是否为 green：
35/35 个 corpus gates 已通过。正在检查 e2e 进度：
e2e 日志为空，且进程已消失。正在以可见输出的方式重新运行以进行诊断：
e2e 正在运行。同时，进行 DEPLOYMENT §16 P201 的修订行。正在阅读 P200 行结构：
在撰写第 16 节（§16）行之前——验证 API 指南的 P201 附录状态：
指南指出已统一为 `invalid_totp`，而计划中写的是 `invalid_totp_code`。正在检查代码中的实际情况：
代码已统一为 `invalid_totp`（指导说明正确；我的语料库尾部（corpus tail）文字写错了）。正在修复所有相关表面的描述：
正在验证修复后 gates 是否依然通过，并检查 e2e：
Corpus gates 22/22，e2e 正常。在最终确定 §16 行之前，正在检查 mobile-nav project config：
mobile-nav specs 位于 e2e 套件中。现在正在撰写 DEPLOYMENT §16 P201 行：
已添加 §16 行。正在核对上一会话中的 CHANGELOG 和 head surfaces：
The CHANGELOG (f) matrix paragraph carries the prior session's estimates (3494/4867) — updating to the measured truths (3504/4877) and adding the Docker provenance batch:
CHANGELOG 已更新。现在正在检查 docker/ z-sandbox 系列：
镜像已成功组合。在添加 P201 对等配置之前，我先检查 start-log 的编号及其记录的内容：
All these files exist from prior sessions — the P201 job is bringing the family in-step. Checking for stale version pins in the docker/ family:
docker/README.md 中存在过期的版本引用。正在读取其状态区域以进行更新：
Runner 的 42/141 销售统计保持不变。现在进行 z-sandbox 编排（compose）配置（添加运行时溯源配置）：
现在处理 docker/README.md —— 版本引用以及 P201 的溯源补充：
Edit 1 landed; applying the remaining two verbatim:
现在进行 z-sandbox SKILL 刷新表 — 找到 P199 行的结尾：
现在是 env_settings_explained.md —— 旋钮表：
docker/ 文件家族文档已完成。现在进行 .env.example 的 zero-drift 检查 —— 寻找检查机制：
零漂移。正在检查仓库根目录下的 `.env.example`（42KB，在有轨树中）：
根 `.env.example` 是一个索引。正在检查它是否详尽地枚举了后端键：
根索引声称包含“每个活跃变量”——正在添加 P201 行：
正在检查 e2e 进度以及 README 中关于 backend Docker 路径的章节：
第 1214 行的 README 内容已过时（3094 个测试门控）。正在阅读命令块：
现在 README 中 `container-alternative` 段落的 P201 provenance 提及：
正在检查 e2e 完成：
e2e 运行进度 72/86。同时，检查 sandbox SKILL 的 env-template 部分和海报中是否存在过时的内容：
Poster 已完全更新。现在正在检查 worklog.md 格式以准备本次会话的条目：
这个会话是 Session 407 / P201。在最终验证之前 —— 检查是否存在 `screenshots gate`：
没有截图门控。正在启动最终完整的 `pytest` 运行，并在其运行期间执行 `rls_smoke`：
rls_smoke 17/17. 正在等待 e2e 完成后再截取屏幕截图（共享浏览器/服务器）：
**e2e:full 86/86 已通过。** 正在确认运行中的 mobile-nav（移动端导航）判定结果：
mobile-nav 17/17 已通过。现在进行截图 —— 检查用于登录的 demo credentials：
Demo credentials work. Checking the web routes for the capture script:
正在编写截图捕获脚本：
Fixing the module resolution (script lives outside the web package):
All desktop captures done; the mobile toggle selector needs the exact one from the e2e spec:
正在使用确切的选择器修复移动端捕获：
All captures completed. Verifying the files:
路径 Bug —— 脚本解析到了 repo 上层目录。正在检查文件实际保存的位置：
8 张截图均已就位。抽样进行视觉验证（仪表盘 + 移动端导航）：
无法使用视觉模型 —— 改为通过大小/内容启发式方法进行验证：
所有桌面截图在字节上完全一致（均为 23193 字节）—— Turbopack 冷编译占用了捕获等待的时间。正在验证并进行预热：
正在诊断实际渲染的内容 —— 正文文本探测：
登录会话在整页 `goto` 时失效。正在检查仓库现有的 capture-script 模式 (capture-p145)：
The working pattern is client-side nav clicks after login. Rewriting the capture script:
8 张截图中有 6 张是唯一的真实内容；993 重复了 996（未找到备注按钮）。正在修复 993 ——寻找真实的 statutory-notes 界面：
"View boxes" 会打开 F5 boxes 面板——这是完美的 993 界面（IGDS box seam 可见）。正在编写针对性的重新捕获：
所有 8 张截图均为真实的唯一内容。正在检查最终的 pytest 运行：
**pytest 3504/3504 — 与 manifest 完全一致。** 最终 static-gate 检查（scripts lint + product mypy）：
清理：移除一次性诊断脚本，保留两个捕获脚本（P145 先例已被追踪）：
现在，工作日志条目（Session 407 / P201）已置于顶部：
工作日志已写入。最终文档敏感门禁通过：
全部通过 (46+17)。现在进行提交序列 —— 阅读 SSH wrapper SKILL：
默认配置无 SSH 二进制文件。正在读取 SKILL 附录 A 中的 paramiko shim：
paramiko 已准备就绪。正在审查提交前的完整变更集：
所有修改都是有意的。正在检查 P200 commit-message 样式：
正在根据附录 A 构建 paramiko SSH shim（仓库外）：
现在正在写入操作员密钥（0600，/tmp）并校验指纹：
密钥已验证。正在暂存并提交 P201 wave：
Commit `0f8baed0` on main, tree clean. Now the push — shim on PATH, dry-run first:
Dry-run clean (`1c7496d5..0f8baed0 HEAD -> main`). Real push:
推送已验证（远程 main 分支 `0f8baed` == 本地 HEAD）。正在根据 runbook 销毁操作员密钥：
P201 波次已全部完成。所有 TODO 事项已完成：

## 最终状态

**已推送到 `main` 分支**：提交 `0f8baed0` — "feat(p201): the audit-residual wave" — 99 个文件，+3,174/−246 行，远程引用已验证（`git@github.com:nordeim/ledgersg.git` 上的 `refs/heads/main @ 0f8baed`），操作员密钥已按 runbook 销毁。

**本次会话在上一会话中断后完成的工作：**
- **Docker 后端溯源批次 (TDD)**：compose `x-backend-build` 锚点 + Dockerfile ARG/ENV 烘焙 + orchestrator 无缝 checkout-SHA 默认值 + 健康检查器故障保护溯源解析 — 门禁模块 RED 7/1 → GREEN 9/9，Docker 系列 87/87
- **完整矩阵**：pytest **3504/3504**（与清单完全一致） · vitest 1287/1287 · e2e:full 86/86（mobile-nav 17/17 — 无 TailwindCSS v4 bug） · rls_smoke 17/17 · mypy 0/0 + 4312/4314 · 环境扫描零漂移 · 所有静态门禁绿灯
- **语料库更新**：徽章 4816 → **4877**（跨十个表面；修正了之前的过时表述 — `invalid_totp`，以及预估计数 → 测量后的计数）
- **文档**：更新了 DEPLOYMENT §7/§13/§16 P201 行，CHANGELOG 3.99.34 矩阵修正，API 指南 3.99.8 已验证，docker/ 系列（z-sandbox compose、README、SKILL、运行器、环境文档），根目录 `.env.example` 索引 + LEDGERSG_BUILD_SHA 行
- **截图**：990–997 已捕获至 `docs/screenshots/`（包含 F5 boxes 面板 — IGDS 接缝接口）
- **工作日志 (worklog)**：已写入 Session 407 / P201 条目

前向登记事项（RC/OVR 制度 ADR、反向 F8 防护、mypy 测试 TAIL）将用于 P202。建议的下一步：z-sandbox 镜像的实时刷新（v1.2.58 升级 + 镜像重新构建）以独立复现 3504/1287/86。
