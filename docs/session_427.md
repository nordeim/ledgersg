我将从上次中断的地方继续，开展 ledgersg 的维护工作流程。让我先制定一个任务计划并检查当前工作区的状态。
The repo was already cloned in a previous session. Let me check its current git status and refresh it.
The repo is on main, clean, with P212 as the latest commit — previous sessions completed extensive remediation waves (P206–P212). Let me refresh the workspace and start reviewing the documentation.
The pull brought in `docs/session_425.md` — the log of the P212 session. Now let me check file sizes and read the core docs.
Session 425 confirms the P212 wave was delivered and pushed. This session continues the standing workflow (next wave = P213). Now let me read the core docs. Starting with AGENTS.md:
The file is large. Let me read it in chunks.
Let me find the structural sections of AGENTS.md to focus on the operational content:
AGENTS.md internalized. Now let me examine the structure of the other core docs to read them efficiently:
CLAUDE.md and README.md are largely historical milestone registers. Let me read their current-status sections plus the REMEDIATION_PLAN P212:
The docs have extremely long lines. Let me read them with line-length capping:
Now let me check the skills catalog and the dev-sandbox skill doc:
Now let me read the dev-sandbox setup skill doc — the key environment doc:
I've internalized the docs. Now let me survey what survived in the sandbox (per §1 of the dev-sandbox skill):
Full survival shape — venv, node_modules, chromium-1208, Redis, PG binaries + data all survived. Now let me start the services:
All four services are live — full survival with processes. Let me verify the databases and run the readiness checks:
Environment intact — 42 product tables + framework tables, schema v1.2.65. Let me verify the venv Django version and start the baseline pytest matrix (daemonized per sandbox convention):
基线测试正在运行（约 7 分钟）。同时，让我运行标准态势检查（pip-audit + npm audit —— 即 P212 会话频率行）：
Both posture checks clean (pip-audit 0, npm audit 0). Let me check Docker availability for the z-sandbox mirror work, and audit the mobile nav component:
No Docker in this sandbox (same as prior sessions — docker gates are static inside the pytest suite). Now let me audit the mobile nav component per the owner's standing ask:
移动端导航栏的实现完好，已应用所有文档中记录的修复（P23/FE-M1 translate-in-transition-list，P13/H-2 可见性隐藏，聚焦陷阱）。现在让我对最近的 P211/P212 变更进行审计，并以全新的视角审视：
Manifest reads 3742/1314/86/badge 5142 — consistent with P212. While the baseline runs (~31%), let me re-validate the four independent audit reports:
All four audit reports' structures confirmed. Per prior sessions every code-level row is closed (P206–P211). Let me do a fresh docs-staleness sweep — the drift class P212's F-A closed — plus verify the P211 call sites:
Let me examine the context of each 6.0.10 reference to classify historical vs. live-stale:
Found a genuine live-stale surface: `docs/ledgersg-hostinger-vps-deployment_SKILL.md` still names Django 6.0.10 in LIVE operational rows — the exact drift class P212's F-A closed. Let me verify more of this class and check the docker runner expect-lines:
The docker family is current (P212 addenda + runner expect-lines all 3742/5142). But the Hostinger VPS deployment skill carries stale live rows. Let me examine its full staleness surface:
Found another genuine drift class on the poster. Let me examine the full stats block:
Confirmed genuine drift on the poster: 129 policies (live: 141), 39 objects (live: 42), stale sr-only fallback 4,268, and "latest P178". This plus the Hostinger skill staleness forms the P213 head — the unpinned-surface truth sweep. Let me continue surveying for the full extent of this class:
现在让我调查一下 `.env.example` 文件（根目录下的那个有 45KB —— 异常），并检查海报的剩余过时标记：
The poster carries a whole P178-era stale family including schema v1.2.47 (live: v1.2.65). Let me check how the corpus bump script handles the poster, and where the census constants are pinned:
Census constants pinned across many standing gates. Let me verify the P211 call sites and check baseline progress:
All four P211 call sites verified. Let me read the p198 census gate to borrow its schema-parse idiom for the new gate design:
在基准测试完成的同时，让我验证一下 `.env.example` 中的 SMTP 行，并检查基准进度：
Baseline is deep in the invariants family. Let me locate the mypy tests pin and the corpus runner's expect-lines to plan the in-step updates:
The mypy tests pin is `scripts/.mypy_tests_baseline` (3441) — my new gate module must be fully typed so the pin holds. Let me check the baseline status:
**基准已确认：pytest 3742/3742 (7:01)** — P212 矩阵已完全复现。让我检查一下 Hostinger 技能第 542 行的上下文，然后撰写 P213 计划：
现在让我先启动 vitest 的准备工作检查（已守护进程化），同时撰写 P213 计划：
Now I have the full stale inventory. Let me check the API guide version pin gate and the P212 screenshot script convention (needed for the plan):
Vitest 仍在运行中。现在让我编写 P213 补救计划：
计划已保存。现在进行 Leg A — RED gate 模块。让我检查一下 p198 gate 的 pytest 标记（DB 查询模式）：
Now let me write the RED gate module (Leg A):
Now let me measure the RED state against the current tree:
**RED measured: 9 failed / 0 passed** — every row failing on the stale figures exactly as the plan predicted. Now Leg B — the surface corrections. First the poster:
现在冲刺阶段 tile 和两个计划链接：
Poster fixed. Now the Hostinger skill corrections:
Now let me measure GREEN:
Two fixes needed: the regex catches my own historical comment, and a newline in the Hostinger row. Let me tighten both:
The trailing space before `\s*` breaks the newline match. Fixing:
**GREEN: 9/9 passed.** RED→GREEN complete. Now Leg C — the docs batch. Let me study the P212 bump script convention:
Let me check the docker README addendum shape and the start log 6 forward note (both need P213 rows):
Now let me write the P213 corpus bump script following the P212 convention:
All ten corpus surfaces bumped. Let me verify the corpus gate stays green, then write the docker-family addenda:
The corpus bump moved the manifest to 3751 — the Hostinger rows must follow in-step (exactly what the gate exists to enforce). Updating:
两个门均为绿色。现在是 docker-family 附录（P212 F-A 约定 —— 每一波都会在两个界面上写入其附录）：
Now the z-sandbox SKILL addendum:
Now the start_log_6 forward note P213 line:
Now the CHANGELOG entry. Let me study the P212 entry's exact shape:
Now the API guide version bump to 3.99.20:
Now the sandbox SKILL lessons section:
Now the session log `docs/session_426.md`:
现在来看 worklog 条目：
Docs batch done. Now Leg D — the full matrix. First check the vitest readiness result, then start the full pytest:
**vitest: 1314/1314 (160 files)** confirmed. While the full pytest runs, let me run the web static gates:
The new module has one E501 (docstring example line too long). Fixing it — wrap, not suppress:
The bare + mechanical + scripts ruff gates are all clean. Now the mypy ratchet + tests pin:
The tests pin caught +1 typing row in my module. Let me find and fix it:
The clean pin-holding fix: read the manifest JSON directly (typed) instead of the cross-tree import that costs a mypy row. Applying:
Module clean on all three gates. Re-verify the tests pin holds:
Mypy pins hold (0/0 + 3441/3441). Check the full pytest progress and run the env sweep:
Mobile-nav 17/17 + translate probe PASS. Now the screenshots script:
**POST-CHANGE MATRIX: pytest 3751/3751** — zero existing tests moved. Now the e2e:full run. Let me find the canonical runner:
While e2e runs (~6.3 min), let me verify the backend Docker surfaces (standing task list item):
All backend Docker surfaces current (v2.11.0 orchestrator, digest-pinned PG 17-trixie, census 42/141 in initdb). Let me monitor the e2e run:
**e2e:full 86/86 (6.3m)** — mobile-nav family green, no TailwindCSS v4 bug. Now the rls_smoke gate:
rls_smoke 17/17. Kill the daemon and run the live proofs on :8000:
Login 200. Now the P210 read-posture live proofs:
所有实时证据均呈绿色。现在开始截图（P213 捕获集 2365–2372）：
All 8 screenshots captured. Let me verify the drawer pair differs mechanically (the standing convention):
Drawer pair verified differing (hash + brightness 18.0 → 7.6). Now the final verification sweep and commit preparation:
All surfaces clean (remaining matches are historical register rows, carried verbatim by doctrine). Now let me prepare the commit — first the SSH wrapper instructions:
All checks green. Now the commit:
Commit `03e1d00b` created, tree clean. Now the push — materialize the key and run the wrapper:
Dry-run passed. Now the real push:
**P213 delivered and pushed** — remote main verified at `03e1d00b`, key shredded, tree clean. Let me finalize the task list:
## P213 wave delivered — pushed to `main` as `03e1d00b` (remote verified, key destroyed)

**The head this session** — the standing stale-live-figure sweep (the drift class P212's F-A closed on the docker family) found the same class on **two more unpinned surfaces**: the poster's stat tiles (129 RLS policies vs live 141; 39 objects vs 42; the 4,268 no-JS/screen-reader fallback vs the 5,142 badge; stale schema/prov/sprint rows) and the Hostinger skill's live rows (Django 6.0.10 vs the 6.0.11 pin; P205-era suite figures). Fixed TDD-first: the standing gate `test_unpinned_surface_truth_p213.py` (RED 9F → GREEN 9/9) now pins both families to the live manifest/schema-header/DB-census/pyproject-pin/plan-register — the drift class is structurally shut.

**Matrix all green:** baseline pytest 3742/3742 before any change → post-wave **3751/3751** (zero existing tests moved) · vitest 1314/1314 · e2e:full 86/86 — mobile-nav family inside, **no TailwindCSS v4 bug** (also 17/17 probe + translate PASS) · mypy pins hold (0/0 + 3441/3441) · ruff ×2 + bare clean · rls_smoke 17/17 · corpus gate 4/4 (badge 5142 → 5151) · pip-audit/npm-audit 0/0 · live proofs (login + read-posture 200) · screenshots 2365–2372 (drawer pair verified differing).

**Environment survived intact** (PG 17 both DBs at v1.2.65, Redis, backend, web, venv on Django 6.0.11); all four audit reports re-validated (code rows closed; dev-posture ignored per your standing instruction).

Deliverables: [P213 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P213.md) · [session_426.md](/home/z/my-project/ledgersg/docs/session_426.md) · [CHANGELOG 3.99.46](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [API guide 3.99.20](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · [poster](/home/z/my-project/ledgersg/docs/ledgersg_poster.html).

Forward register: the posture pair + stale-surface sweep are now per-session rows (the gate automates these two families; new unpinned surfaces still need the manual sweep); R9-L6 stays parked; the docker z-sandbox mirror needs only an image rebuild at your next refresh (no schema/venv work).
Poster fixed. Now the Hostinger skill corrections:
Now let me measure GREEN:
Two fixes needed: the regex catches my own historical comment, and a newline in the Hostinger row. Let me tighten both:
The trailing space before `\s*` breaks the newline match. Fixing:
**GREEN: 9/9 passed.** RED→GREEN complete. Now Leg C — the docs batch. Let me study the P212 bump script convention:
Let me check the docker README addendum shape and the start log 6 forward note (both need P213 rows):
Now let me write the P213 corpus bump script following the P212 convention:
All ten corpus surfaces bumped. Let me verify the corpus gate stays green, then write the docker-family addenda:
The corpus bump moved the manifest to 3751 — the Hostinger rows must follow in-step (exactly what the gate exists to enforce). Updating:
两个门均为绿色。现在是 docker-family 附录（P212 F-A 约定 —— 每一波都会在两个界面上写入其附录）：
Now the z-sandbox SKILL addendum:
Now the start_log_6 forward note P213 line:
Now the CHANGELOG entry. Let me study the P212 entry's exact shape:
Now the API guide version bump to 3.99.20:
Now the sandbox SKILL lessons section:
Now the session log `docs/session_426.md`:
现在来看 worklog 条目：
Docs batch done. Now Leg D — the full matrix. First check the vitest readiness result, then start the full pytest:
**vitest: 1314/1314 (160 files)** confirmed. While the full pytest runs, let me run the web static gates:
The new module has one E501 (docstring example line too long). Fixing it — wrap, not suppress:
The bare + mechanical + scripts ruff gates are all clean. Now the mypy ratchet + tests pin:
The tests pin caught +1 typing row in my module. Let me find and fix it:
The clean pin-holding fix: read the manifest JSON directly (typed) instead of the cross-tree import that costs a mypy row. Applying:
Module clean on all three gates. Re-verify the tests pin holds:
Mypy pins hold (0/0 + 3441/3441). Check the full pytest progress and run the env sweep:
Mobile-nav 17/17 + translate probe PASS. Now the screenshots script:
**POST-CHANGE MATRIX: pytest 3751/3751** — zero existing tests moved. Now the e2e:full run. Let me find the canonical runner:
While e2e runs (~6.3 min), let me verify the backend Docker surfaces (standing task list item):
All backend Docker surfaces current (v2.11.0 orchestrator, digest-pinned PG 17-trixie, census 42/141 in initdb). Let me monitor the e2e run:
**e2e:full 86/86 (6.3m)** — mobile-nav family green, no TailwindCSS v4 bug. Now the rls_smoke gate:
rls_smoke 17/17. Kill the daemon and run the live proofs on :8000:
Login 200. Now the P210 read-posture live proofs:
所有实时证据均呈绿色。现在开始截图（P213 捕获集 2365–2372）：
All 8 screenshots captured. Let me verify the drawer pair differs mechanically (the standing convention):
Drawer pair verified differing (hash + brightness 18.0 → 7.6). Now the final verification sweep and commit preparation:
All surfaces clean (remaining matches are historical register rows, carried verbatim by doctrine). Now let me prepare the commit — first the SSH wrapper instructions:
All checks green. Now the commit:
Commit `03e1d00b` created, tree clean. Now the push — materialize the key and run the wrapper:
Dry-run passed. Now the real push:
**P213 delivered and pushed** — remote main verified at `03e1d00b`, key shredded, tree clean. Let me finalize the task list:
## P213 wave delivered — pushed to `main` as `03e1d00b` (remote verified, key destroyed)

**The head this session** — the standing stale-live-figure sweep (the drift class P212's F-A closed on the docker family) found the same class on **two more unpinned surfaces**: the poster's stat tiles (129 RLS policies vs live 141; 39 objects vs 42; the 4,268 no-JS/screen-reader fallback vs the 5,142 badge; stale schema/prov/sprint rows) and the Hostinger skill's live rows (Django 6.0.10 vs the 6.0.11 pin; P205-era suite figures). Fixed TDD-first: the standing gate `test_unpinned_surface_truth_p213.py` (RED 9F → GREEN 9/9) now pins both families to the live manifest/schema-header/DB-census/pyproject-pin/plan-register — the drift class is structurally shut.

**Matrix all green:** baseline pytest 3742/3742 before any change → post-wave **3751/3751** (zero existing tests moved) · vitest 1314/1314 · e2e:full 86/86 — mobile-nav family inside, **no TailwindCSS v4 bug** (also 17/17 probe + translate PASS) · mypy pins hold (0/0 + 3441/3441) · ruff ×2 + bare clean · rls_smoke 17/17 · corpus gate 4/4 (badge 5142 → 5151) · pip-audit/npm-audit 0/0 · live proofs (login + read-posture 200) · screenshots 2365–2372 (drawer pair verified differing).

**Environment survived intact** (PG 17 both DBs at v1.2.65, Redis, backend, web, venv on Django 6.0.11); all four audit reports re-validated (code rows closed; dev-posture ignored per your standing instruction).

Deliverables: [P213 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P213.md) · [session_426.md](/home/z/my-project/ledgersg/docs/session_426.md) · [CHANGELOG 3.99.46](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [API guide 3.99.20](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · [poster](/home/z/my-project/ledgersg/docs/ledgersg_poster.html).

Forward register: the posture pair + stale-surface sweep are now per-session rows (the gate automates these two families; new unpinned surfaces still need the manual sweep); R9-L6 stays parked; the docker z-sandbox mirror needs only an image rebuild at your next refresh (no schema/venv work).
