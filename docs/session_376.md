Git pull 已拉取到 `a905fcf5` —— 远端已进入 session 374。我来为这个 P182 周期制定完整的任务计划。
The repo already has the `docker/` z-sandbox family from session 373. Now let me read the key state documents to understand where the project stands.
Session 374 confirms P181 was delivered and pushed (`801bb73d`). The forward register's head is H-02 (statutory ADR). Now let me read the P181 plan (my model) and the worklog tail.
现在我来查看这两份独立审计报告，以了解当前的审计发现情况（H-02 是下一阶段的核心）。
Now let me check audit report 1's key findings and the current state of the turnover monitor service (H-02's surface).
现在让我检查一下 DDL 合约（threshold_snapshot）、模型以及相关的 view/task 连接配置。
The codebase has no capital-asset notion yet — that's the ADR's core data-model question. Let me examine the document line surface and the F5 box aggregation.
The COA has a `FIXED_ASSET` sub-type — the capital-asset exclusion can ride the existing data model. Now let me understand the schema-ratchet mechanism and check the IRAS page for the ADR's statutory basis.
架构演进惯例已明确。现在，在规划之前，让我先验证一下环境服务是否正常运行。
Environment fully survived: PG (129 policies), Redis, both backends, web all alive. Now let me study the p155 test module, view wiring, and frontend consumption.
前端通过 `use-reports.ts` + `turnover-banner` 消费营业额状态——这是一个需要与 P182 对齐的实际前端表面。我来检查一下这些。
现在让我获取用于 ADR 法定基础的 IRAS 注册规则。
Search results cross-verify the audit's IRAS rules. Now let me check the OrganisationSetting model surface for the forecast declaration.
规划思路已逐渐清晰。让我完成对 view tests、e2e specs、docker version pins 和 static-gate scripts 的调研。
Configs reviewed — no threshold changes needed; the work lands as suites. Now the mandated audit-seam re-verification (code read):
所有五个 P179 衔接点均已确认。现在让我快速浏览一下 p155 测试的其余部分（这些是我将要重写的部分）以及 `conftest` fixture。
数据模型调研已完成。让我检查一下当前的 CHANGELOG/API 指南版本状态，然后编写 P182 计划。
调研完成。现在让我找到 `env-example` 的扫描入口和 e2e runner 的约定，然后撰写 P182 计划。
所有调研工作已完成。现在开始编写 P182 整改计划：
Plan saved. Now let me validate it against the codebase — first the mobile-nav verdict #154 (mandated) and the static-gate baseline:
Verdict #154 stands (17/17 + probe PASS). Now the static gates at base:
All baseline gates green. Now validating the plan's code anchors:
Complete picture. Now let me check the version-pin family scope (31 files pinning 1.2.47):
All anchors validated. Beginning execution — first the ADR (the product decision, minuted first):
ADR minutes. Now the TDD RED step — the p182 test module written against the NEW contract (fails against the current service):
Now capture the RED evidence against the current service:
RED captured (16 failed / 2 passed). Now the DDL rung v1.2.48 — schema file first:
现在对两个现有的数据库执行幂等性 ALTER 操作（即 P120/P178 约定）：
Test DB confirmed altered. Now the model:
Now the forecast declaration key (the P157 registry's third key):
现在来看服务的重构——核心部分。首先，我先查看一下当前具体的视图代码块：
Only the `__init__` re-export. Now the full service redesign:
Imports all resolve. Now update the views (docstrings + snapshot response columns):
现在运行 p182 模块以查看当前状态（service + DDL + model 已落地；validator + view 已完成）：
已运行 15/18。让我检查一下策略 PUT 响应的结构以及剩余的断言：
发现了三处测试侧修复（CY/rolling window 边界 + PUT response 结构）。正在修复该模块：
All 19 GREEN. Now the p155 module's premise update (the supersession):
Both green. Now check the consumers that may pin the registry key catalogue or the seams:
版本系列需要重新确定基准。正在编写 `p182` 重新确定基准脚本（遵循 `p178` 约定）：
All gates pass. Now run the broader suites to find any other consumers affected:
Backend green (345 + 371). Now the frontend leg — the TurnoverStatus type:
Now the banner copy in reports-client.tsx:
接下来是 banner 测试套件 —— 前提行 + 新增行：
Banner suite green. Now tsc + eslint:
Frontend clean. Now the backend ruff ×3 + mypy gates:
Now fix the unused import in the p182 test module:
All ruff gates green. Now mypy:
All gates green. Now the full pytest run 1 (canonical invocation):
重新 pin 过度触发了一个套件自身的 rung 定位器。我来检查并撤销：
P178 套件已修复。现在进行 §13 升级阶梯行（这是 p91 漂移控制节点要求的 P182 交付物）：
Now the full pytest re-run (run 1):
Full pytest run 1: 3082 passed. Now the vitest coverage gate (OOM doctrine — pause dev server first, foreground run):
Coverage gate exit 0 — 1232/1232 (150 files), floors unchanged. Verify the hooks-tier rows held:
Coverage gate green (exit 0, floors unchanged; hooks tier holds 72.64/61.2/70/72.34). Now pytest run 2 (×2 convention):
3082/3082 ×2. Now rls_smoke + restore the dev server:
Verdict #154 POST-change holds. Now e2e:full (canonical runner):
Full matrix green. Now the deliverables batch — screenshots first (the canonical 9-page set):
8 张截图已完成像素校验。现在开始处理语料库更新 —— 正在研究 P181 模型：
Now the P182 corpus bump — first check all surfaces' current count rows:
Now I'll write the P182 corpus bump script with exact anchors:
Corpus gates green. Now DEPLOYMENT §7's vitest line + the §16 P182 row:
Now the CHANGELOG 3.99.15 entry:
Now the API guide 3.96.0 → 3.97.0:
API guide at 3.97.0. Now the docker family's live version pins:
Now the session log (session_375.md):
现在是 worklog 条目（最新优先）：
Worklog logged. Now the final full-suite verification run:
所有 73 处变更均已确认。更新计划中的 TODO 复选框以记录完成情况：
Now the commit — stage everything and create the P182 commit:
已提交 `df976c63`，工作树已干净。现在通过 SSH 包装器进行推送 —— 首先检查已记录的流程：
Dry-run green (fast-forward `a905fcf5..df976c63`). Now the real push:
The P182 cycle is delivered, pushed, and verified. The final state:

## Session 375 / P182 — the registration monitor's statutory-basis redesign (H-02)

**The cycle's head (audit 2's H-02, the register's own next item):** the monitor rode a rolling-365 window with `>=` triggers and a trailing ×4 annualisation. The redesign (ADR-P182 first):

- **The retrospective test** — the completed calendar year strictly `>` S$1M (exactly S$1m never triggers), the application deadline **30 January** + the overdue state riding the CRITICAL alert
- **The capital-asset exclusion** — sales lines on FIXED_ASSET-sub-typed GL accounts excluded from registration turnover (disclosed, never silently dropped; still in the F5 boxes — one sale, two statutes)
- **The evidenced forecast** — the operator's own declaration (new policy key `gst_registration_forecast`: amount + required evidence basis + effective window, CanManageOrg-gated, DB-audit-trailed); the platform-invented annualisation retired to disclosed information
- **Schema rung v1.2.48** (ADDITIVE-only, census 39/129/34 unchanged) + **API guide 3.96.0 → 3.97.0** (turnover-status payload redefined + the third policy key)

**TDD:** the 19-row statutory module RED-first (16 failed at the pulled HEAD), then the service/model/views/frontend legs, then the p155 module's premise rows flipped in-step; the banner suite's 6 statutory rows.

**Verification (all by execution):** pytest **3082/3082 ×2** · vitest **1232/1232** + coverage gate exit 0 (floors unchanged, hooks tier holds 72.64/61.2/70/72.34) · tsc/eslint/ruff ×3/mypy 0/0 · rls_smoke 13/13 · mobile-nav verdict **#154 POST-change: no TailwindCSS v4 bug** (17/17 + translate probe) · e2e:full **86/86** · static gates green · screenshots 8/8 pixel-verified.

**Pushed:** `df976c63` on main (73 files, +2391/−302), remote verified equal, key destroyed after.

**Forward register's next head:** H-03/AUD-06's Box-13 GL sourcing.
Worklog logged. Now the final full-suite verification run:
所有 73 处变更均已确认。更新计划中的 TODO 复选框以记录完成情况：
Now the commit — stage everything and create the P182 commit:
已提交 `df976c63`，工作树已干净。现在通过 SSH 包装器进行推送 —— 首先检查已记录的流程：
Dry-run green (fast-forward `a905fcf5..df976c63`). Now the real push:
The P182 cycle is delivered, pushed, and verified. The final state:

## Session 375 / P182 — the registration monitor's statutory-basis redesign (H-02)

**The cycle's head (audit 2's H-02, the register's own next item):** the monitor rode a rolling-365 window with `>=` triggers and a trailing ×4 annualisation. The redesign (ADR-P182 first):

- **The retrospective test** — the completed calendar year strictly `>` S$1M (exactly S$1m never triggers), the application deadline **30 January** + the overdue state riding the CRITICAL alert
- **The capital-asset exclusion** — sales lines on FIXED_ASSET-sub-typed GL accounts excluded from registration turnover (disclosed, never silently dropped; still in the F5 boxes — one sale, two statutes)
- **The evidenced forecast** — the operator's own declaration (new policy key `gst_registration_forecast`: amount + required evidence basis + effective window, CanManageOrg-gated, DB-audit-trailed); the platform-invented annualisation retired to disclosed information
- **Schema rung v1.2.48** (ADDITIVE-only, census 39/129/34 unchanged) + **API guide 3.96.0 → 3.97.0** (turnover-status payload redefined + the third policy key)

**TDD:** the 19-row statutory module RED-first (16 failed at the pulled HEAD), then the service/model/views/frontend legs, then the p155 module's premise rows flipped in-step; the banner suite's 6 statutory rows.

**Verification (all by execution):** pytest **3082/3082 ×2** · vitest **1232/1232** + coverage gate exit 0 (floors unchanged, hooks tier holds 72.64/61.2/70/72.34) · tsc/eslint/ruff ×3/mypy 0/0 · rls_smoke 13/13 · mobile-nav verdict **#154 POST-change: no TailwindCSS v4 bug** (17/17 + translate probe) · e2e:full **86/86** · static gates green · screenshots 8/8 pixel-verified.

**Pushed:** `df976c63` on main (73 files, +2391/−302), remote verified equal, key destroyed after.

**Forward register's next head:** H-03/AUD-06's Box-13 GL sourcing.
