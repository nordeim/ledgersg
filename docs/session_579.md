Pulled `docs/session_577.md`. Let me read it and the key state docs to rebuild context.
P285 is fully delivered and pushed (`53aa2e41`). Now I'll set up this new wave iteration (P286). Let me create the TODO plan and start the environment + document review in parallel.
PG 和 Redis 已关闭（沙箱环境已回收）。6 份 2026-12-21 的审计报告在 P285 中已处理完毕。我来在重启服务的同时，并行查看一下剩余的工作。
PG data and root survive. Let me start both services now.
Redis is up. But `ledgersg_test` is missing. Let me investigate the running PG instance.
Environment is fully alive: PG (both DBs at v1.2.97, 158 policies), Redis, Django backend (:8000), and Next dev server (:3000) all running. Now let me review the docs in parallel — delegating core-docs review while I read the P285 plan and completion report.
Both reports are in. Now let me spot-verify the key residual claims against the codebase myself before planning P286.
R3-M02 is minor UX polish. Now let me audit the recent P285 code changes at their key seams — this is the baseline audit the user asked for. Let me delegate deep seam review to a subagent while I check the mobile nav and test configs.
The seam audit found real defects in the P285 wave itself — including a HIGH-severity GUC clobber that breaks second-org creation under production RLS. Let me check the playwright config and mobile-nav setup, then verify a few remaining details.
All key claims verified. Let me check the remaining design-critical details for the schema rung wave — DELETE usage on the six auth tables and the default-creation order.
Key design facts confirmed: membership is created with `is_default=True` BEFORE the demotion loop (must reorder for the unique index), and no app-layer DELETE exists on the six auth tables. Let me verify the cleanup patterns and GUC setup in create_organisation.
All design facts confirmed. Let me locate the two web surfaces for Wave E (dashboard gst_payable card + settlement refusal message).
I have all the facts needed. Let me review the P285 plan's structure to match its conventions, then write the P286 plan.
The P285 plan structure is clear. Two final design checks before writing the P286 plan — app-role delete tests and `accept_invitation` default handling (both affect the rung's safety).
All design checks pass — the p147 delete runs on the superuser connection (unaffected by REVOKE), and the default read is already deterministic. Now let me write the P286 plan.
Plan saved. Let me validate the remaining seam references before executing, then start Wave A.
A2 confirmed — no `is_active` check, and the bulk update needs RLS verification for D2 safety. Let me check the user_organisation RLS policies.
Critical discovery — the update policy is org-scoped, so `set_default_org_view` may be RLS-no-op'd entirely under the serving role. Let me check the middleware's GUC behavior for non-org routes.
The middleware sets only `current_user_id` for non-org routes — confirming `set_default_org_view` is fully RLS-no-op'd under the serving role (silent no-op demotion + no-op promotion). A2's scope now includes the per-row org-context fix. Let me read the B1 and C1 seams.
All seams verified. Now executing Wave A. First, let me check the test patterns for app-role service lanes and the organisation INSERT policy.
Now let me write the Wave A RED tests. First, a quick check of the earlier steps' RLS viability under the app role (chart of accounts function + uen claim policy).
Let me check the organisation SELECT policy and how the middleware reads orgs for non-org routes (needed for the A2 design).
Design complete. Let me check the existing set-default-org test conventions, then write the Wave A RED tests.
Now writing the Wave A RED test file.
RED confirmed for a1a — the GUC reads the prior org. Let me see all five RED states.
All 4 RED exactly as designed — and a2b's failure shape (promotion lands, demotion no-ops) is itself an exhibit of the A1 clobber: the fixture's second creation leaves the GUC at the FIRST org, so the view's RLS context favors the wrong row. Now implementing A1.
A1 GREEN. Now A2 — the set-default-org view fix.
Wave A GREEN (5/5). Running the affected families for regressions.
Wave A complete (5 new + 169 regression rows green). Now Wave B — the replay-revocation availability decoupling.
I have the C1 conventions. Writing the Wave B RED test — the audit-writer outage scenario.
RED confirmed — the outage RuntimeError escapes exactly as diagnosed. Implementing the fix.
The structure is correct. Let me update the function's docstring to reflect the new doctrine, then run the tests.
Wave B complete (22 green). Now Wave C — first, live-verify the dead 42P01 detector claim.
Confirmed live — no SQLSTATE at default verbosity, and VERBOSITY is a psql variable not a server GUC. Let me test the correct invocation forms.
`-v VERBOSITY=verbose` works. Let me read the full stamper to write the C1/C2 fixes precisely.
Now let me read the apply_p285_rung.py stamp block (C2) and the p253 SEED_SQL context (C3).
Let me study the P285 Wave F test conventions for the stamper (they may already have a scratch-DB harness).
The scratch-DB harness pattern is established. Let me check apply_p285_rung.py's env conventions and whether the schema seeds a 1.2.87 history row.
Now writing the Wave C RED tests using the established scratch-DB harness.
5 RED as designed — and c1b (passing now) reveals a critical design constraint: after the fix, the message-text arm would match BOTH the genuine fresh boot AND the damaged held volume. The discriminator must be a namespace probe. Implementing C1 with that design.
Now C2 — the exit-3 branch in apply_p285_rung.py, and C3 — the p253 stamper migration.
Now C3 — rewriting apply_p253_rung.py to route through the shared stamper.
Now rewiring p253's main() to route the stamp through the shared stamper.
Updating the c3b test to scope the RUNG DDL to the scratch DB via DB_NAME.
Two remaining failures teach the real design: (1) the fresh-boot pass-through must bootstrap the ledger table itself (the INSERT always failed on the missing table — the path was never coherent end-to-end); (2) my p253 docstring contains the literal `'manual'` string the source-pin forbids. Let me check the ledger DDL shape first.
Now fixing the p253 docstring's literal `'manual'` mention.
Wave C complete (24 green). Now Wave D — the schema rung v1.2.98. Let me study the schema file's canonical sections first.
Now writing the Wave D RED tests, then the implementation. First the test file.
All 6 RED — but d2b should pass pre-fix. Let me check its failure reason.
Fixture issue — `role_id` is NOT NULL. Fixing both tests to create a role.
Now let me study apply_p285_rung.py's full body to model the p286 rung script on it.
Now writing the rung script. Let me check the live FK constraint name and the seed area placement first.
Now implementing the schema file edits. First a final safety check — no DELETE on the six tables anywhere in scripts/management commands.
No deletion paths. Now the schema file edits — all seven arms.
The changelog is newest-first — v1.2.98 belongs at the top. Fixing the order, then adding the file-tail rung section.
Now the file-tail §P286 rung section and the footer version.
Schema file done. Now the rung script.
Now applying the rung to both live databases.
The dev DB applied cleanly, but the test DB carries orphaned journal.entry rows (pytest's committed-outside-transaction artifacts) — the validated FK refuses. The honest fix: try validated first, fall back to NOT VALID with a loud orphan count (never delete statutory records to make a constraint land). Updating both the rung script and schema tail.
The test DB still shows 2 orphan grants. Let me identify them.
The two extras are Django framework tables (`auth_group*`) created by migrate in the core schema — covered by the §15c deliberate framework grants, outside the domain census. The repo's census convention excludes them (`auth_%`, `django_%`, `token_blacklist_%`). Updating both the test and the rung probe.
Rung applied — both DBs at v1.2.98. Running the Wave D tests.
psycopg placeholder escaping — the `%` in LIKE patterns needs doubling.
The expected version-pin bump. Updating the P285 pin to 1.2.98.
Now a full fresh-load smoke test of the schema file into a scratch DB.
Same lesson as Wave E: the auth tables are created later in the file — the six REVOKEs must live only in the file-end section. Moving them.
Fresh load fully verified: 48/158 census, v1.2.98, RESTRICT FK, zero orphan grants. Running the wider regression families.
Wave D complete. Now Wave E — the web surface. Let me study the dashboard test conventions and the coverage dialog's totals type.
Writing the E1 backend RED test.
RED — but the fixture violates `chk_box18_net`. Let me check the constraint.
Clean RED. Implementing E1 in the dashboard service.
E1 backend GREEN. Now the frontend arms. Let me study the dashboard card test and the settlement dialog.
Writing the Wave E frontend RED tests.
3 RED as designed. Let me check how the dashboard schema parses, then implement all three arms.
The hook is type-level only. Let me check the coverage dialog test mock pattern, then implement all three arms.
Updating the E2 test arm with the proper hook mocks, then implementing.
Now implementing the three frontend arms — E1 (schema + card), E2 (totals type + disclosure line), E3 (settlement link).
Now E2 — the totals type and the disclosure line in the coverage dialog.
Now E3 — the settlement dialog's pre-filing link.
Same JSX pitfall as P285 — a comment can't be the first child of a ternary branch. Fixing.
My mock shape was wrong (`{ data: metrics }` vs `metrics` directly), and E2 needs the dialog mock. Fixing both.
The dashboard renders its loading state at assertion time — the truth tests use `findBy`. Making the E1 assertions async.
The edit dropped E2's closing brace. Fixing.
The evidence hook mock returns undefined. Fixing the mock shapes.
Wave E GREEN (4/4). Running tsc + eslint + the affected vitest families.
All frontend gates green. Now Wave F — the strict serializers for the coverage POST paths.
The service carries the domain validation; the serializer is the boundary guard (unknown keys + top-level types). Let me check the peppol serializers module.
Cleaning up the f1d scaffolding cruft before running.
3 RED + 1 GREEN as designed. Let me check how the settings serializer's ValidationError surfaces (the envelope shape), then implement.
Let me check whether the declare POST also carries the supersession vocabulary before finalizing the field sets.
Vocabulary confirmed. Implementing the boundary serializers.
Now wiring the three POST views to the boundary serializers.
Wave F complete (283 green). Now Wave G — doc honesty. Let me fix the stale surfaces.
The lines 626-672 are historical narratives (accurate as history — they stay). The live gate at line 139 is the actionable fix. Let me check the 02-test-db.sh pin first, then fix the gate.
The `%%` escaping was wrong for a markdown file — reverting to single `%`.
Now G2 — the PAD domain-objects row.
Updating the PAD schema table with the live per-schema counts.
Now G3 — generating the AUDIT_INDEX.md register from the 66 reports.
Many reports use a different heading format. Let me check and improve the focus extraction.
Wave G complete (66-report register). Now the gate phase — lint/mypy first, then the full suite.
Ruff clean. The mypy gate is the tests ratchet — let me find the repo's invocation.
3429 vs the 3428 pin — my new tests added one. Let me find it.
+1 over the pin. Let me find the new error in my test files.
All gates hold. Starting the full backend suite in the background while I proceed with the standing deliverables.
The .env.example templates exist and are tested. Let me verify the sweep passes, then move to the Docker deliverables.
Docker (a) done. Now the docker (b) line — checking the z-sandbox runner's pins.
All docker-line surfaces mapped. The count pins need the measured suite results — let me check the full suite progress and run vitest.
While the suites run, let me capture the p286 screenshots. First check the capture script usage and the dev servers.
The backend runs with `--noreload` — it needs a restart to serve the remediated code.
The 8 standing surfaces are pixel-verified. The P285 set also included p285-*.png named captures — let me find that path.
The p285 set was captured via agent-browser. Let me load the skill and capture the p286 set.
Nav is open with 8 links rendering. Let me run the proper Tailwind v4 transition probe on the actual drawer element.
The 51st consecutive no-Tailwind-v4-bug proof: the drawer's live computed `transitionProperty: "transform, translate, visibility"` — the exact contract. Verifying all 5 shots with PIL and closing.
All 5 screenshots verified. Checking suite progress.
Vitest died silently (the known P285 issue). Re-running with constrained workers.
Vitest is running. While both suites finish, let me prepare the doc updates — starting with the API guide's coverage section.
While the suites run, let me update DEPLOYMENT.md for v1.2.98.
Pytest is actively working (24.6% CPU). Vitest died again — rerunning with a single worker.
Vitest is running (37 files). Let me update the dev-sandbox SKILL with this session's experience.
The SKILL census comments hold. The count pins need the suite results. Let me check the poster structure meanwhile.
While the suites run, let me study the manifest regeneration mechanism.
46 failures — mostly the expected re-pin drill. But the total (4457) is 400 short of 4850. Let me investigate.
4457 collected from tests/ — but P285 certified 4850. The app-level test trees must ride a different path. Checking.
The canonical scope is bare `pytest` (collects app-level trees too). My `tests/` invocation missed ~393. Also b1 failed in-suite but passed standalone — let me check both.
b1 passes with those neighbors. Bisecting the interference — first half vs second half of the security family.
The pair failures were their own version-pins, not b1. Let me get b1's actual in-suite traceback directly.
The b1 failure is the caplog capture: `critical_records` is empty in-suite. Some earlier test disables log propagation. Searching.
No global disable. The suspect is logging reconfiguration — searching for dictConfig/LOGGING overrides.
The repo's documented "logger-orphaning class" — a sibling's `dictConfig(disable_existing_loggers=True)` orphans the logger tree mid-suite. The house fix: probe the module's OWN logger reference. Let me find the dictConfig caller and apply the idiom.
The testing profile's `disable_existing_loggers: True` + any `call_command` test re-orphaning the tree. Applying the repo's p103 house-idiom: probe the module's own logger reference.
b1 clean in the family. Checking the ruff note.
b1 resolved. Now the 45 re-pin failures — let me examine their shapes and update them all.
The blanket replace risks hitting historical narrative. Restricting to assertion lines only.

Now the remaining failure classes. Let me check each.
Now the README database row and the apptier test.
The re-pin sweep fixed those. Now let me start the full canonical suite (bare `pytest` scope) and vitest, then update the poster and corpus surfaces.
Vitest died again — likely memory contention with the running pytest. I'll run it after pytest completes. Meanwhile, the z-summary and remaining docs.
4868 passed + 7 doc-pin failures = 4875 total (exactly 4850+25). Now running vitest alone (memory now free), then fixing the 7 doc surfaces.
1388 vitest total (1306 + 82 across both runs, all 169 files green). Final measured counts: **backend 4875 · web 1388 · e2e 86 · badge 6349**. Now the corpus re-pin wave.
All corpus gates green. Now the poster — the last failing surface.
All 42 doc gates green. Now the CHANGELOG, worklog, and session doc.
Now the session doc and worklog entry.
All doc gates green. Now the e2e:full run.
**e2e 86/86 passed** (6.5m). Now the final full-suite verification and commit.
The owner's pulled session_577.md was the P285 continuation upload — per the repo's numbering pattern (wave log N, continuation N+1, next wave N+2), P286's log belongs at session_578. Fixing the numbering.
All gates green. Final changeset review and commit.
Committed to main (`34e5a90e`). Now the push via the SSH wrapper per the documented procedure.
The P285 shim survives at `/home/z/my-project/bin/ssh`. Writing the key, dry-run, then push.
Dry-run passed — remote would advance `4eb33762..34e5a90e`. Real push:
**P286 — "the ratchet's own teeth" (the self-audit wave + the registered rung family)** 已完全交付并推送：commit `34e5a90e` 到 `main` 分支，地址为 `git@github.com:nordeim/ledgersg.git`（远端引用已验证 `34e5a90 == HEAD`；操作员密钥已销毁）。共 100 个文件，+3028/−220。

**这轮波次的内容：** 依托所有者对 P284/P285 波次本身的审计要求，自查发现了四个真实缺陷 —— 包括一个**高优先级的 GUC 覆盖问题**（C3 降级循环导致 `create_organisation` 的后半部分在错误的组织 RLS 上下文中运行；服务角色的第二个组织创建静默回滚，而超级用户 pytest 通道对此视而不见）。随后执行的波次：**A** 组织创建正确性（重新排序 + GUC 恢复 + 应用角色通道；设置默认组织（set-default-org）的类型化拒绝 + 服务角色切换），**B** 重放撤销在审计写入器宕机时依然存活，**C** 迁移机制收尾（实时验证了失效的 `42P01` 检测器 → `VERBOSITY=verbose` + 命名空间探测 + 引导程序；exit-3 合约；p253 共享标记器来源），**D** 注册阶梯（rung）**v1.2.98**（六个身份验证表 `REVOKE` 权限，一个默认局部唯一索引，`journal.entry` `RESTRICT`），**E** Web 界面（未申报负债行，延迟/时间披露，结算 File F5 链接），**F** 严格覆盖 `POST` 边界（类型化拒绝未知键/非标量），**G** 文档诚信（实测 48/158 门限，48 个对象的 PAD 行，包含 66 个报告的 `AUDIT_INDEX.md`）。

**实测门限，全部通过：** pytest **4875/4875** · vitest **1388** (169 个文件) · tsc 0 · eslint 0 · ruff 0 · mypy 0/0 + 3428/3428 · schema **v1.2.98** 两个数据库 · 普查（census）48/158 · e2e **86/86**（第 51 次连续移动导航无 Tailwind-v4-bug 证明 —— 实时抽屉探测：`transition-property: transform, translate, visibility`）。5 张 PIL 验证的 `p286` 截图 + 8 个常设规范界面。

关键产物：[P286 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-22_P286.md) · [session_578.md](/home/z/my-project/ledgersg/docs/session_578.md) · [AUDIT_INDEX.md](/home/z/my-project/ledgersg/docs/AUDIT_INDEX.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md) · [CHANGELOG.md](/home/z/my-project/ledgersg/CHANGELOG.md)。

存档清除（archive-purge）事务边界（R2-DB-03/R6-M06）是 P287 的第一个候选；z-mirror 重建和 Django 6.1 仍由所有者自行决定处理/跳过。
