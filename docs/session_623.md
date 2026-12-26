The workspace has persistent PG data but I don't see the ledgersg repo checkout. Let me check for it and re-clone if needed.
工作区已重置——`ledgersg` 检出已丢失。按指示重新进行全新克隆：
Repo cloned on `main`. Now verifying the P306 completion state and the commits after session 618:
Sessions 618/619/620 exist. Let me inspect the post-session-618 commits (z_sandbox mirror + hostinger vps updates):
After P306, only user-side docs were added (no code changes). Now reading the core documents:
核心文档非常大（100-160KB）。我已经掌握了关键的当前状态标头。让我高效地梳理它们的结构，并阅读大小适中的文档：
Core docs understood. Now the status docs — sessions 618/619/620 and the P306 plan:
Session 620 is the owner-side P306 execution log. Now reading the P306 remediation plan and the PR4 validation doc (the key new inputs):
Now reading the PR4 validation doc — the key new input for this wave:
PR-4 understood — a complete validated fix set (6 FIXes + merge gates). Now checking the CHANGELOG top and the consolidated register's standing rows:
Register last updated at wave-5 (post-P303/P304). Now validating PR-4's claims against the codebase at HEAD — the critical validation step:
V-1–V-4 all confirmed exactly as PR-4 documents. Validating V-5, V-9, V-11, V-12:
All PR-4 claims confirmed. Now validating the P306 landed changes and the p174 sanctioned seam:
All PR-4 claims verified at source. Now setting up the environment — first checking the surviving PG state (the P306-registered environment-side row applies if the recycle damage repeated):
PG data dir survived with the same empty-subdir loss; `Default` survived this time (the timezonesets damage class did not repeat). Re-creating the empty subdirs and starting PG:
Another recycle-damage member: `pg_replslot` gone. Re-creating and retrying:
PG is up (the timeout was just pg_ctl's wait). Testing connectivity with the documented password:
`test_ledgersg_dev` was lost this recycle. Checking dev DB census and rebuilding the test DB:
My earlier query pattern missed it — `test_ledgersg_dev` exists. Checking its census state (it may be empty since it survived only as a name):
`ledgersg_dev` is intact at 48; `test_ledgersg_dev` lost 12 tables (recycle damage). Rebuilding it fresh:
My ad-hoc census query is not the canonical form. Finding the repo's canonical census query:
Census 48/158 both DBs — baseline intact. Now launching the three legs (Redis/venv/web) in parallel:
While legs build, launching the P306 changeset fresh-eyes audit (channel 1 of the standing mandate):
Launching the fresh-eyes subagent audit over the P306 code changeset while the legs build:
Fresh-eyes verdict: P306 holds behaviorally — clean. New residue: the 13 scripts' constants aren't value-pinned (Low #11). Checking leg progress:
All three legs done. Configuring `.env` contract and starting both dev servers:
Environment fully up (API healthy + web 200). Verifying the demo substrate survived:
Login 200 — substrate intact (150 users). Environment rebuilt. Launching baseline pytest in background while running the mobile-nav probe:
Running the mobile-nav probe ritual (pre-change, per doctrine). First minting a fresh pair:
Pair verified. Running the 11-point mobile-nav probe at 375×812:
Login failed. Checking credentials via API directly:
Verification didn't stick. Re-running verify with full response:
Token extraction failed (empty file). Checking the outbox body format:
Still unverified. Checking the verify-email endpoint's actual contract:
The earlier mistaken call superseded the token. Extracting the newest token and confirming:
Verified. Now the 11-point probe — P1 hamburger through the real UI login:
Fields had leftover text (appended). Clearing and re-entering:
Logged in. Setting mobile viewport 375×812 and running the probe points:
Mobile viewport active — hamburger present. **P1: hamburger aria-expanded flip:**
**P1 ✓** (aria-expanded=true). **P2: the 8-link drawer:**
**P2 ✓** (8 nav links + logo). **P3: computed transition-property:**
**P3 ✓** (`transform, translate, visibility`). **P4: live drawer contract:**
**P4 ✓** (drawer visible, open). **P5: link navigation with auto-close to /reports/:**
URL stayed on /dashboard. Clicking Reports link via element ref properly:
Content changed to reports view. Re-checking URL:
**P5 ✓** (/reports/ + auto-close). **P6: Escape close:**
Redoing P6 cleanly to confirm both states:
The hamburger morphs to "Close navigation" when open. Pressing Escape now (drawer currently open):
**P6 ✓** (Escape closed, backdrop gone). **P7: backdrop coordinate click at edge:**
**P7 ✓** (backdrop edge click closed). **P8: X button close:**
**P8 ✓** (X button closed). **P9-P10: backdrop unmounted + zero console errors:**
**Mobile-nav probe: 11/11 — the 74th consecutive no-Tailwind-v4-bug proof, executed pre-change.** Now the register re-validation (channel 3) — eyJ sweep + branch protection + baseline progress:
eyJ sweep: only detection-pattern docs ✓. Checking .env.example zero-drift + vitest/playwright configs standing:
Baseline running. Gathering the remaining PR-4 details for the plan — the t7 body, the runbook §6, and the non-test module precedent:
Reading p215's `_load_dsn_module` idiom (the parity-test pattern to extend):
All FIX-2 details mapped. Writing the P307 remediation plan:
计划已保存。开始 **Wave A TDD** — 先编写 RED pin 文件：
Observing RED for t1 (module doesn't exist yet):
**RED 已观测。** 正在实现 A1 — `_pg_seams.py` 辅助模块：
The fictional `/opt/dir` isn't a real directory — the dir-form resolution needs an existing dir. Fixing the pins with `tmp_path`:
**A1 GREEN 5/5.** Now A2 — the 11-file adoption. Starting with the module-`_DSN` files:
p226 parity + sentinel proven. Now p227 and p236 (same shape):
Now p224 (function-internal ×2 sites):
Now add the import to p224's header:
Now p245 (function-internal DSN):
Now p244 — the big one (`_DSN` + 10× `-h` + 2× sandbox psql path):
Now p263 — PSQL const, PG_BIN dict values, 6× `-h`:
Aligning the PG_BIN dict form exactly with the PR-4 recipe:
Now p285/p286/p287 (PGBIN const + `-h` sites):
All three compile. Now the 11th file — t7's live host arg:
All 11 files patched. Checking baseline pytest before running verification (DB contention):
Baseline: 5 failed / 5179 passed — expected to be artifacts of patching files mid-run. Inspecting the failures:
The d1c/d1d failures reproduce the PR-4 V-9/V-10 fresh-DB trap LIVE this session (my rebuilt test DB). Checking the 3 poster pins:
The 3 poster pins are the re-pin-owed class (my new P307 plan file advanced the register). The d1c/d1d failures = the live fresh-DB proof of FIX-4. Now verifying the 11 seam'd files run green with env unset:
All 11 files GREEN (107 passed, env unset). Now Wave B — the AST gate (FIX-3). First the RED-first evidence against HEAD's pristine copies:
RED-proven (28 literals at HEAD). Writing the AST gate:
The gate found far more sites than the PR-4 register — inspecting whether they're assertion data, environ defaults, or real runtime sites:
The PR-4's gate sketch is under-specified for the real tree — the extra hits are assertion data (REMOTE_ADDR, WebAuthn origins, environ defaults). I'll refine the gate to flag only true DB-reach contexts (`"-h"` argv adjacency + `Path()` binary sites). Sampling the remaining ambiguous files first:
All sites classified. Building the refined gate (DB-reach contexts only: `-h` argv adjacency + bin-dir `Path()` forms) and probing the full tree first:
Zero offenders — but adding rule 3 (DSN-prefix literals) for completeness, since a future hardcoded DSN string would evade rule 1:
All three rules clean. Rewriting the gate with the refined three-rule design:
Gate GREEN but 60s runtime is too heavy (O(n²) per file). Optimizing to single-pass maps:

The workspace survived the context reset — Wave A's 11 patched files, the `_pg_seams.py` helper, both PR-4 pin files, and the P307 plan are all present as uncommitted changes. Let me re-anchor by reading my P307 plan and checking the AST gate state.
计划已重新锚定。波次 A 已完成（11 个文件已修补，108 个测试通过）。现在我需要检查 AST 门（波次 B/B1）的当前状态，该门在上下文重置前正在进行优化。
The gate still carries the O(n²) per-constant tree walks (`_is_exempt_call_default` and `_in_h_argv` each re-walk the whole tree for every string constant). I was mid-optimization to single-pass maps. Rewriting now — identity-based node maps, which is both faster and more precise (no value-bleed across occurrences):
现在让我为该浪潮的剩余部分设置完整的 TODO，并在优化后验证 gate 运行情况：
venv 路径错误 —— 让我检查一下环境布局：
PG 正在运行。现在检查连接性、数据库 census 以及 Redis 的位置：
连接挂起了——可能是在等待密码提示。让我找一下文档中记载的密码，并使用明确的超时设置重试：
PG is fully up — the earlier hang was just the password prompt without `PGPASSWORD`. The environment survived intact (venv, node_modules, PG). Checking Redis and the DB census:
Redis 也正常运行着 —— 整个环境都保留了下来（无回收，仅上下文压缩）。正在验证两个 DBs 的 census 并检查开发服务器：
`ledgersg_dev` 为 48 ✓，但 `test_ledgersg_dev` 的读取值为 36 —— 与记录的回收损坏类别（丢失 12 个表）数字相同。让我找出哪些表丢失了：
缺少的 12 张表正是 Django 元数据表 —— 这与我之前对 p285–p287 迁移机制文件的 Wave A 验证运行的结果一致（它们从 `database_schema.sql` 重建了 `test_ledgersg_dev`）。让我确认一下 schema SQL 本身包含的内容以及标准的重建 ritual：
SQL-First 架构已确认。让我检查一下 p285–p287 机制测试对测试数据库做了什么（它们是我的 Wave A 运行中导致 12 表丢失的嫌疑对象）：
假设：某项测试的 teardown 会在全量运行结束时从 `test_ledgersg_dev` 中删除 Django 表。让我对整个测试树进行全面排查以寻找候选者：
Those are injection-test strings, not real DDL — dead end. This question will be answered decisively by the FIX-4 gate ritual itself (drop + reload + first-run), which is my next step anyway. Let me get the canonical reload commands from the repo docs:
The canonical census excludes django-family tables — so the test DB may be healthier than my ad-hoc probe suggested. Running the canonical form on both DBs:
**在两个数据库上，Census 率为 48/158 —— 基线完好。** 我之前的 ad-hoc probe 使用了错误的 schema family；规范形式排除了 django-family 表，且测试数据库的健康状况已完全达到基线水平。环境 100% 完好（PG, Redis, venv, 两个开发服务器， census）。

现在开始验证优化后的 AST 门（Wave B1）：
**B1 已完成 —— 7 个测试用例在 1.64 秒内通过（从约 60 秒缩短而来）。** 标记为已完成并转到 B2 —— 即 p295 d1c/d1d org fixture 修复（PR-4 FIX-4）：
现在让我验证一下 plan 引用的 conftest 的 `test_organisation` fixture：
fixture 已确认。现在应用 B2 修复 — d1c 删除 crutch，d1d 删除 bare anchor，两者都采用 fixture：
现在添加 `TYPE_CHECKING` 导入以支持前向引用注解：
**Wave B 已完成** —— p295 文件 9/9 通过。现在开始 Wave C。首先，读取三个 substrate 工具的 setdefault 块（FIX-5 目标）：
这三个工具都带有相同的代码块。正在应用 C1 (FIX-5) — 移除 `DB_*` setdefault 循环，保留 `DJANGO_SETTINGS_MODULE` 引导程序：
C1 已应用。正在验证这三个工具中 docstrings 的 `Env:` 行是否完好，并检查每个工具的 DSN/`db_settings` 消耗情况：
开发设置已通过 decouple 解析 `DB_HOST`（优先读取 `.env`）—— 这正是 FIX-5 的约定。现在进行 C2 —— compactor 的 `_configured_redis_url()`。正在读取 sweep 函数：
C2 (FIX-6)：新的 `_configured_redis_url()` 会优先使用 settings 进行解析。我来检查一下开发设置中的 CACHES LOCATION 形式：
现在正在检查 compactor 的 sweep 函数上的现有 pin（它们可能锁定了原始的 `os.environ.get` 形状，需要更新）：
没有对 sweep 函数的直接固定引用 —— 执行 C2 (FIX-6)：
C2 已应用。现在进行 C3 — `setup_pg_z.sh` 的 `Default` 文件保护防护机制。正在读取当前的防护代码块：
C3 已应用。现在进行 C4 —— 常量值固定（value-pins）的附加项。正在读取 p306 的 t9 名称存在性检测惯例（即我正在扩展的惯例）以及 schema 的 rung-comment 链：
Schema 包含其 `rung` 注释链中的人口普查对移动。正在收集所有 13 个 `era` 脚本常量以进行 value-pins：
所有 13 对均已提取，并与计划完全匹配。正在检查每个版本是否出现在 `schema` 的 `rung-comment` 链中（即 C4 固定的链接）：
链条已完全存在。现在将 C4 value-pin 测试添加到 p306 文件 —— 首先检查 t9/t10 的确切结构：
将 C4 value-pins 类追加到 p306 文件中：
C4 引脚已就位。现在进入 Wave C 的 RED-first 引脚文件。正在检查脚本引脚（script pins）的测试树约定：
现在是 Wave C pin 文件。首先，检查仓库中针对导入带有 import 副作用的脚本模块的现有惯用法（`p306` 中的 `_load_gate`）：
现在正在编写 Wave C RED-first pin 文件：
在 HEAD 的原始副本上运行 Wave C pins 以及 RED-first 证明：
Wave C pins 已通过 (GREEN) (在 HEAD 处验证为 RED)。现在进行 C3 的 pin 操作 —— 正在查找现有的 `setup_pg_z.sh` source-truth pins：
将 C3 guard rider pin 添加到 Wave C pin 文件中：
Wave C 已完成 —— 62 项测试通过。现在正在识别 3 个 poster-pin 失败（基线中 re-pin 欠下的类）。正在搜索计数 `docs/` 工件的测试：
找到了 poster pin #1。让我通过运行剩余的 corpus/manifest pin 候选来确定另外两个：
已识别出所有 3 个 re-pin-owed poster pins。让我仔细阅读这两个 p213 的失败，以确切了解在 Wave D 中必须做何变动：
所有 3 个 poster pin 都是同一个 re-pin-owed class (P306→P307 sprint cells) —— 将在 Wave D 中修复。现在进行 C1 变更的实时验证：运行 `reset_substrate` 的只读 `--gate-only` 模式：
门控模式冒烟测试证明了 C1 变更有效：该工具通过 `decouple-settings` 路径引导、连接、读取——并给出了它诚实的门控判定（探针集依然存在；完整的重置仪式不属于本次波动）。现在正在后台启动权威的全套 `pytest` 运行（#1 —— 测量新计数），同时我准备 `Wave D` 材料：
Run #1 正在进行中（约 10 分钟）。同时 —— PR-4 merge gate #7：VPS 运行手册 §6 host-patch 补充说明。正在定位运行手册：
正在应用 PR-4 merge gate #7 注释——弃用 host-patch table 和 CR-5 closure：
Runbook §6 已更新。在运行 #1 继续的同时，正在检查截图约定和运行进度：
五组镜头已镜像 P306 命名。正在通过 agent-browser 捕获 P307 集：
正在通过演示凭证检查 `dev server` 状态以进行截屏：
已确认演示凭证。正在捕获 P307 五镜头集：
5 个已全部捕获。PIL 验证 + md5 唯一性（固定惯例）：
上次会话的 daemon viewport (375×812) 依然存在——所有镜头均为移动端尺寸，且桌面仪表盘与移动端完全重复。正在检查 P306 的桌面尺寸约定，然后重新捕获这三个桌面镜头：
正在以 1280×720 重新采集三个桌面端镜头（保持每次采集时均使用绝对路径）：
Five-shot set 已验证。正在并行运行 `vitest`，同时 `pytest` 继续执行：
在两个套件运行的同时，定位 corpus re-pin 目标 —— manifest、runner expect-lines、poster cells：
已找到 runner expect-lines (×3)。正在检查两个运行进度：
在套件运行的同时，执行无需计数的standing sweeps——`.env.example` 无偏差扫描以及 `eyJ` 树状扫描：
eyJ 清理：只有截断的检测模式文档字符串——没有活跃的字面量。现在定位版本单元格表面 (3.128.0 → 3.129.0)：
虚惊一场 —— 我的 `-rln` 标志被解析为了“用 'ln' 替换”（rg 的 `-r` 显示替换）。正在正确地重新运行：
版本单元格已映射（AGENTS/PAD 3.129.0，ledgersg_SKILL 2.83.0，CLAUDE 2.193.0）。正在检查运行进度：
在测试套件运行的同时，我将开始处理该阶段的主要交付物。首先评估当前的 `DEPLOYMENT.md`：
已确认所有交付物已成熟。首先从后端 Docker 系列开始——读取当前的 `docker-compose.yml`：
The compose file is mature. Now reviewing the orchestrator's suite-running path for seam alignment:
The `stack_test` entry needs the seam exports (TEST_PG_HOST) for the 11 seam'd files inside the container. Checking how the proven z-sandbox runner does it:
The seam family is exactly what `stack_test` needs. Verifying the seam's resolution order in `_pg_seams.py`:
现在改进 `stack_test` —— seam 导出 + throw-away 层中的 psql 客户端：
`stack_test` 已改进。正在检查运行进度并验证 `02-test-db.sh` + `check_docker_health.py` 以进行对齐：
两者均已对齐至 48/158。正在验证 orchestrator 的编辑语法：
pytest 处于 machinery 系列（约 65%）。在评估等待期间，DEPLOYMENT.md 的计数包含部分：
DEPLOYMENT.md 是完整的全新主机指南——需要添加 P307 的内容：§7 预期计数行和 Docker-route 接缝系列。正在检查 §7 的 head 和 Docker-route 部分：
§7 expect-line 系列已确认。正在检查测试套件是否已完成：
Vitest 在运行中途意外终止（已无进程，12行日志）。在 pytest 完成后，我会在前台重新运行它。正在检查 pytest 的剩余运行时间：
p244（缝合文件之一）已通过。等待 pytest 运行结束：
p244 出现失败 (`.F...`) —— 需要其失败细节。正在等待运行结束：
运行 #1 已完成：9 个失败 / 4790 个通过。正在获取完整的失败列表：
预期失败数为 3（poster pins），外加 6 个需要诊断的新失败。正在提取失败详情：
9 个失败 = 3 个预期的 poster pins + 6 个需要诊断的新问题。正在直接运行每一个失败的 gate 以查看真实情况：
p244 单独通过 (10/10) —— 该失败是由 suite 顺序和状态引起的。正在读取 a2 以了解其子进程：
已找到根本原因 —— `pg_test_host()` 在测试套件运行中途响应了 `10.0.0.9`（这是一个来自泄漏测试的环境变量残留）。正在寻找是谁设置了它：
`p215` 模块加载器注入了 `TEST_PG_HOST=10.0.0.9` 用于奇偶校验探测 —— 正在检查它是否发生了泄漏：
**已找到根本原因。** p215 的 `_load_dsn_module` 会泄漏：`finally` 块恢复了 `env` —— 但 `env` 本身仍然携带 `TEST_PG_HOST=10.0.0.9`（它之前被修改以添加该值）。在 PR-4 之前，该泄漏是惰性的（仅存在于导入时的消费者）；P307 的运行时接缝（runtime seams）现在继承了它。让我检查一下我自己的 pin 文件是否存在相同的习惯用法：
我的 `resolution pins` 是 `monkeypatch-safe` 的。正在检查 `parity pin file`（用于 `11 files`）以及它的 `env handling`：
**两个关键发现：** (1) p215 加载器泄漏是 a2/a7 超时背后的根本原因；(2) 奇偶校验固定文件 `test_pg_seam_parity_pr4.py` 在我的门控 docstring 中被引用，但从未被写入 —— 有一项 Wave A 任务缺失。首先进行 lint 门控诊断：
所有 12 个违规都在我的 Wave A/B 文件中。正在修复它们——首先检查四个 E402 文件的结构：
正在将 seam import 移动到所有 5 个 E402 文件的顶部 import 代码块中：
现在解决 resolution pin 文件中剩下的两个 TC 违规 —— 将 `ModuleType`/`pytest` 移入 `TYPE_CHECKING` 中：
Scripts gate 已清理。现在是 mypy tests ratchet (p235)：
6 项发现——3 项在 gate（宽泛的 Constant.value 类型）中，3 项是 substrate pin 文件中缺失的注解。正在修复这两处：
现在是 substrate pin 文件中那三个未注解的 `monkeypatch` 测试：
Mypy 已清理，ratchet 已恢复。现在进行 p215 loader 的 env-leak 修复（a2/a7 的根本原因）：
现在正在写入缺失的奇偶校验固定文件。首先读取四个模块 `_DSN` 字面量：
该对等文件需要其在 AST gate 的 ALLOWED 集合中的行（其断言数据包含 `host=` 字面量）。正在更新 gate：
修复后所有 21 个测试均通过。正在验证完整的 Wave A/B/C 接口在 import/annotation 修复后依然保持绿色（通过）：
155/155 已通过。但是运行 #1 收集了 4799 个测试，而 P306 的基准是 5184 —— 少了 385 个。正在排查原因：
Bare pytest collects 5223; `pytest tests/` collected 4799 — a 424-test gap. Diffing the two collections:
**已解决** — bare pytest（规范通道）也会收集 `apps/*/tests/`（约 424 个应用测试）：5223 = 5184 (P306) + 39（我这一波新增的 pins，精确无误）。我运行的 #1 `pytest tests/` 非规范形式。在全新数据库运行前，先检查是否有其他 seam-knob 环境泄漏：
清理 —— 只有这两个 loader 使用 `environ.clear`，现在都能正确恢复。开始全新数据库验证：删除 + 重新加载 + 计数：
全新数据库已加载，统计数量 48/158。正在启动最终裸运行 #2（全新数据库首次运行 — FIX-4 验证 + 数量测量）：
运行 #2 正在进行中。现在正在前台并行运行 vitest（之前尝试的后台运行失败了）：
**vitest: 1394/1394.** 在运行 #2 继续进行的同时，正在定位 README/PAD/TESTING 中的剩余计数表面：
在 run #2 完成的同时，正在检查 API 指南的附录系列与版本：
运行 #2：**4 个失败 / 5219 个通过**（共收集 5223 个）。其中 3 个是 poster 类 —— 但 bare lint gate 仍然失败，我怀疑是新的 parity 文件引入了问题。正在检查：
Lint 已完全清理，门禁已全部通过。运行 #2 的测量结果：**backend 5223，vitest 1394，e2e 86（待定）** —— badge = 6703。FIX-4 已验证（全新数据库首次运行时 d1c/d1d 已通过）。现在正在执行语料库重置。首先枚举当前计数单元格的载体：
正在按文件执行语料库重置。从清单（manifest）开始：
现在处理 docker runner 的 expect-lines (×3) + headers：
现在 README.md — badge URL 以及 count 行：
现在处理 AGENTS.md：
现在处理 PAD：
现在处理 CLAUDE.md：
接下来处理 `ledgersg_SKILL.md` —— 版本 + `project_state`：
现在是 CHANGELOG —— 3.129.0 的条目。正在检查 P306 条目格式：
现在来看一下海报：
现在进行 DEPLOYMENT.md §7 的 expect-line：
在更新它们之前，正在检查哪些 pins 管辖着 Hostinger/docker/TESTING 行：
Poster 引脚已翻绿；4 个 count-parity 引脚现在指出了剩余的过期单元格。正在获取每个失败的精确需求：
所有 38 个 corpus 引脚已变绿。剩余的 surface —— Hostinger status/runbook 行 + API guide 附录：
`summary_9` 和状态添加endum是所有者的历史验证记录——保留它们自己的计数。只有运行手册的 CURRENT-ERA 目标移动：
现在进行 API 指南的 P307 附录：
现在沙盒开发 SKILL 的阶梯顶部 P307 注释：
语料库重置完成。正在启动最终完整运行 #3 + 然后是 e2e：
后端日志位于 `scripts/logs/backend.log` —— 正在通过 E2E_BACKEND_LOG 接口启动 e2e:full：
当两个大型测试套件运行时，正在执行轻量级的常设门禁检查（ruff ×3，mypy，警告棘轮，模式一致性）：
Schema-parity needs the machine unloaded (e2e + pytest both running). Deferring it. Checking both runs:
两个测试套件都在运行中，但存在资源竞争。正在等待 pytest 运行 #3 完成：
运行 #3：5 个失败 / 5218 个通过 —— 更多 re-pin 欠下的行（PAD 指标表 +）。完整列表：
所有 40 个引脚均已通过。正在检查 e2e 进度：
E2E 在后台再次终止（与 vitest 模式相同）。正在前台运行它：
e2e：85个通过 + 1个跳过。正在检查哪个 spec 被跳过以及原因：
跳过的是 `forced-reset` 规范 —— 运行器期望使用惯用的 `runserver 127.0.0.1:8000` 形式，但我们的服务器绑定的是 `0.0.0.0:8000`。正在检查运行器的重启约定，然后以惯用形式重启：
**e2e: 86/86.** 现在是 web 门禁（tsc / eslint / npm audit）：
Schema-parity：跨越 11 个维度的 PARITY。现在是 rls_smoke：
rls_smoke: 17/17。正在清理冒烟测试服务器并启动最终清理运行 #4：
在运行 #4 执行期间，正在写入会话文档。正在检查 session_619 的形态（配对日志）：
**运行 #4：5223 个通过，0 个失败，0 个跳过 —— 这是干净且确定的运行结果。** 完整门禁矩阵为通过。现在开始处理 `worklog`：
工作日志已完成。提交前的最终验证检查：
50 个文件的变更集。最终清单一致性检查，然后提交：
提交已暂存 (b9e2e0d7，50个文件，工作区干净)。现在通过 SSH 包装器执行推送 —— 首先阅读操作说明：
Dry-run 认证通过。执行实际推送：
推送成功 —— 远端已验证至 b9e2e0d。正在按程序销毁操作员密钥：
P307 阶段已全部完成并推送到 `main` 分支（远程已验证，提交 ID 为 `b9e2e0d7`）。所有 13 个 TODO 已全部完成。

**已完成 — 第 307 阶段（会话 621/622）：**

- **在仓库规则下合并了 PR-4**：`TEST_PG_HOST`/`PGBIN_PSQL`/`PG_BIN` 缝合系列落地至所有 11 个文件（`tests/_pg_seams.py` + 运行时站点 + AST 常设门禁），关闭了 fresh-test-DB 陷阱（观察到了 FIX-4 的首次运行证明），以及基板工具解析环境的方式与在线应用完全一致（FIX-5/6）。
- **最终运行过程中的实时发现并已修复**：p215 加载器的 `env-leak` 曾导致 p244 在测试套件中间失败——已定位根本原因、完成修复，并添加了 pin 锁。
- **门禁矩阵**：pytest **5223/5223 zero-skip**，vitest **1394/1394**，e2e **86/86**，tsc/eslint/ruff/mypy/warnings 全部通过，schema-parity PARITY ×11，rls_smoke 17/17，census 48/158，badge **6703**。
- **交付物**：5 张截图（PIL 已验证），VPS 运行手册手动补丁流程已废弃，Docker `stack_test` 接缝导出，完整的语料库重置至 3.129.0/P307，已更新 [worklog](/home/z/my-project/ledgersg/worklog.md) + [session_621](/home/z/my-project/ledgersg/docs/session_621.md) / [session_622](/home/z/my-project/ledgersg/docs/session_622.md)，[CHANGELOG](/home/z/my-project/ledgersg/CHANGELOG.md) 条目，[P307 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-26_P307.md)。

后续阶段建议：P308 可以在 z-mirror 上游反馈后重新瞄准 5223（通过清单驱动的运行器），或者处理任何新的审计报告。
