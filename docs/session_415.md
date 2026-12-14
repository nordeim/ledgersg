I'll start by assessing the workspace state and setting up a plan for this comprehensive remediation task.
The workspace exists with prior progress. Let me refresh the repo and set up my task tracking.
Environment is already running (PG 17, Redis, Next dev). Let me establish my task plan and then review the core documentation.
The core docs are massive. Let me read the most decision-relevant sections: the recent status surfaces (changelog top, session_413, P205/P206 plans).
P206 was completed and pushed by the prior session (commit `24b179ad`). The session_413 log and P206 plan recommend R8-H3 (org-policy MFA RLS fail-open) as the next wave's head. Let me verify the current environment state and the remaining audit findings before planning P207.
Environment fully verified (PG 17.12 with 141-policy census on both DBs, Redis PONG, backend healthy, web up). Now let me extract the remaining audit findings — starting with R8-H3, the recommended P207 head.
I now have the full audit landscape. The P207 candidates are validated in the P206 forward register. Let me validate the remaining findings at this tree — starting with R8-H3 (the recommended head), then F-02, and the riders.
R8-H3 validated at the source. Let me examine the schema's RLS policy for `core.organisation_setting` and existing SECURITY DEFINER precedents.
Now let me understand the test infrastructure for app-role regressions and the P157 MFA policy tests.
The app-role HTTP regression infrastructure exists (rls_smoke on :8001 with `ledgersg_app`). Now let me validate F-02 (igds_approved write surface) at this tree.
Let me check the remaining rider findings' current state and the app-role test pattern.
All key findings validated. Let me verify the mobile nav fix, test configs, and docker pieces are intact at this tree.
The mobile-nav fix is intact at `shell.tsx:290`. Now let me understand the schema rung mechanics — how the last rung (v1.2.61) was applied and how the census/version are pinned.
The status is fully mapped. Now let me launch the baseline test matrix in the background (canonical invocation) while I continue the audit.
While the baseline runs, let me understand how the census (42 objects / 141 policies) is measured, to plan the schema rung correctly.
The app-role test precedent (`_connect_as_app` psycopg pattern) is established. Let me check the remaining schema details for the resolver function design.
Baseline is running green. Let me read the rest of `gate_login_enrolment` and the P150 window logic for the RED test design.
Let me check the step-up gate behavior for factor-less users (needed for Leg B test design) and locate the step-up tests.
The baseline continues. Now a critical design check — how the repo's existing SECURITY DEFINER writers coexist with FORCE RLS (the pattern my resolver must follow).
All design pieces validated. Let me check baseline progress and then write the P207 plan.
While the baseline completes, let me write the P207 remediation plan.
Plan saved. Let me monitor the baseline completion.
The baseline is progressing through the slow app-role security family. While it runs, let me write the Leg A RED test module. First, checking how P157 creates the policy knob row.
Now let me write the Leg A RED test module.
Let me align my test with the established P157 pattern.
**Baseline: 3615/3615 passed** — the P206 matrix reproduced exactly. Now let me measure Leg A RED.
**Leg A RED measured: 5 failed / 6 passed** — exactly as designed (A1's fail-open gap pin passes; the resolver rows fail). Now GREEN: the schema rung first.
Now let me examine the exact pin-line shapes across the ~33 files for the mechanical sweep.
All pin shapes confirmed. Now the schema rung — header bump, resolver function DDL, and changelog row.
Schema rung landed. Now the version-pin sweep script.
The census pins hold (no docker changes needed). Now apply the resolver to both DBs idempotently.
Function is live with pinned search_path and STABLE volatility. Now the service rewire.
The app-role connection can't see the uncommitted ORM transaction. Let me check the transaction=True precedent.
The resolver rows need transaction=True for cross-connection visibility. Let me set the class-level mark.
**Leg A GREEN: 11/11.** Now re-run the touched families to confirm zero drift.
All touched families green. Now **Leg B — the IGDS write surface**. Let me examine the serializer's validate() and the model field.
Now writing the Leg B RED test module.
Routes confirmed. Let me fix the B7 assertion and measure Leg B RED.
**Leg B RED: 9 failed / 1 passed.** Now GREEN — serializer, view scope, envelopes.
I need to restructure the monthly-obligation logic (B2's refusal must not be silently forced). Let me fix it.
Now the view's `_GST_CRITICAL_SETTINGS` and the GET envelope:
**Leg B GREEN: 10/10.** Re-run the touched families.
Now **Leg C — the gst_reg_date bound**. Let me check the create view flow first.
**Leg C RED: 2 failed / 3 passed.** Now GREEN — the bound in both serializers.
**Leg C GREEN: 5/5.** Re-run touched families for Leg B+C together.
Now **Leg D — the guide route sweep + doc-test**. Let me first prototype the route extraction to see what's documented vs. registered.
Now let me map each dead mention to the real registered routes.
I have the complete route map. Let me write the doc-test (RED) with the trap whitelist and wildcard-aware comparator.
**Leg D RED: 3 failed / 2 passed.** Now the guide sweep.
The generate replacements need site-specific care. Let me inspect each site's exact context first.
The backend's own response messages carry the dead route — a code-level rider. Let me check for pinning tests, then fix.
No test pins the messages. Fix the code rider, then the guide sweep.
Now the site-specific guide sweep:
Sweep applied. Now the guide's version header bump to 3.99.14 with the P207 note.
Now prepend the 3.99.14 version note to the guide's chain.
**Leg D GREEN: 5/5.** All four legs GREEN. Now the static gates.
Ruff clean. Now the mypy gates.
Resolver test at 0 mypy errors. Now the other three files:
Both trees measure identically at 3442 — the +1 over the pin is pre-existing drift (not from my files). The honest fix: a one-row shrink.
**RATCHET OK (tests) — 3441/3441 — the pin holds.** Let me verify the shrunk file still runs its tests:
Now launching the full post-change pytest matrix, and doing the docs batch while it runs.
7 cross-family failures — my changes broke gates. Let me diagnose each.
The no-naive-today doctrine: `date.today()` → `timezone.localdate()`.
The None actor flows into the resolver. The old ORM was None-tolerant — restore that contract:
All 7 p149 tests green. Let me pin the None contract in the P207 module, then re-verify all the failed families.
All fixed. Launching the definitive full pytest matrix.
**DEFINITIVE: pytest 3647/3647 — zero failures** (3615 + 32 new rows). Update the corpus script numbers and run it.
Corpus gate green. Now the web gates — vitest, tsc, eslint.
tsc and eslint clean. Now start the app-role server for the HTTP regression.
Now the app-role HTTP regression script — the audit's named row. Let me check rls_smoke's token-channel pattern first.
The refusal fires with 401 (the no-oracle doctrine's envelope). Adjusting the assertion to the honest shape:
**App-role MFA HTTP regression: 10/10 green** — the audit's exact named row proven live. Checking vitest:
The background vitest died silently (the known sandbox behavior). Running in foreground:
**vitest: 1312/1312 (160 files).** Now the e2e:full foreground run.
**e2e:full: 86/86 (6.2m)** — mobile-nav 17/17 re-proven. Now the docker four-piece gates and rls_smoke.
**rls_smoke: 17/17 as ledgersg_app.** Now the .env.example zero-drift sweep.
Env sweep zero-drift (backend 38 keys; the 3 web reads are the documented env-only conventions). Now the screenshots — let me check the existing capture mechanism.
Let me verify the :8000 backend serves the remediated code before capturing.
The :8000 daemon is `--noreload` — it must be restarted onto the remediated tree.
Remediated tree live on :8000 with the new surfaces. Now the screenshot script for session 414.
Screenshots verified real. Let me sweep the docker family for stale version references, then update the worklog and plan checklist.
Now the plan checklist, session log, and worklog.
Now the doc-surface gates as the wave's last act (post-bump).
All doc gates green. Preparing the commit — let me review the complete change set.

The session log is complete. Let me verify the P207 plan checklist and the worklog's final state.
The commit hasn't happened yet — the session died right at "review the complete change set". Note: plan checklist item 8 was pre-checked, but the commit+push is NOT done. Also the session log mentions `scripts/mfa_app_role_regression.py` and `scripts/bump_status_corpus_p207.py` — let me verify those exist.
All 16 untracked + 54 modified files are present. The interrupted step was reviewing the change set before commit. Since the sandbox may have been recycled (running processes not kept), let me check the environment state first, then review the diff.
Environment survived: PG, Redis, and web :3000 all running. The backend on :8000 responded with a 404 page for that URL — let me check the correct health route.
The login endpoint shows a RuntimeError — let me investigate before proceeding.
False alarm — that's Django's standard APPEND_SLASH behavior for POST without trailing slash. Let me verify with the slash:
Backend :8000 is live on the remediated tree (typed JSON envelopes). Now let me review the complete change set — the interrupted step. Starting with the core code changes:
The pin sweep is consistent across test files. Let me review the docs batch and remaining diffs:
Worklog is complete. Let me verify the remaining doc surfaces briefly:
All doc surfaces carry their P207 addenda. The change set is complete and matches the session log exactly. Now let me run a targeted re-verification battery to confirm the tree is still green before committing — the 4 new P207 modules plus the touched families.
32/32 green on the new modules. Now the touched families spot-check:
Security family 1286/1286 green. But ruff shows a possible issue — let me check each gate separately:
The "error" is only a path artifact — `scripts/` doesn't exist under `apps/backend/`. Let me run the canonical invocations from the right roots:
所有检查均已通过。代码树状态已确认。在提交之前，我先检查一下提交规范的规范以及 Git 配置：
The convention: substantive wave commits are authored as `nordeim <nordeim@users.noreply.github.com>`. Let me do a final quick scan of the remaining smaller diffs:
All surfaces carry coherent P207 addenda. Final checks — the manifest badge and API guide version:
所有内容已验证。现在让我暂存所有内容并准备提交：
All 18 added files are legitimate deliverables. Now the commit, following the P206 convention:
Commit `09d36d91` landed on main — 72 files, 2580 insertions. Now the push. Let me check the wrapper skill doc for the exact invocation:
The procedure is clear. The wrapper's default remote is from another project, so I must pass `--remote git@github.com:nordeim/ledgersg.git`. Setting up the key file outside the repo:
No ssh binary on PATH — the wrapper's preflight will fail. The skill doc covers this with the paramiko shim (Appendix A). Let me read it:
I have the shim recipe. Let me check paramiko availability and set up the shim outside the repo:
System python3 has paramiko 5.1.0. Let me get the rest of the shim code:
Now let me assemble the complete shim at `/home/z/my-project/bin/ssh` (outside the repo checkout, per the skill's rules):
Shim installed and parses. Now the key sanity check, then the dry-run:
Dry-run green — the key authenticates, remote main is at `70dd2b60`, and the push would advance to `09d36d91`. Now the real push:
Push succeeded and remote verified. Now shred the operator key and clean up:
远程 main 分支已通过独立的 HTTPS 通道确认与本地 HEAD 一致——处于 `09d36d913cac29d0af25862fca43c434e91bc5a3`。P207 任务已完整交付。

## 续接会话总结

上一阶段在进行变更集提交前中断了；本次续接阶段已完成了剩余工作：

**提交前验证** — 环境完好（PG 17, Redis, web :3000, 后端在修复后的代码树上运行 :8000）。重新运行了 P207 门禁：4 个新测试模块 **32/32**，涉及系列 **41/41**，完整安全系列 **1286/1286**，全部 4 个 ruff 门禁通过。审查了完整的变更集（v1.2.62 解析器、服务重连、IGDS 写入接口、reg-date 限制、路线扫描、pin 扫查、文档批次——全部符合会话日志）。

**提交与推送** — 提交至 `09d36d91`（提交人为 nordeim，共 72 个文件 / 插入 2580 行，仅限 `main` 分支），通过 `ssh_git_wrapper_v3.py` + paramiko shim 推送（此沙箱环境中没有 OpenSSH 二进制文件）至 `git@github.com:nordeim/ledgersg.git`。推送后验证了远程引用；密钥已被销毁。工作日志、session_414 日志、P207 计划、截图 (2321–2329) 和 `.env.example` 均已包含在提交中。

**下一步** — P208 的候选任务已登记在计划的前向登记册中：R9-M2（四眼提交接口）或 F-08/R9-L1 envelope-unification 任务被建议作为下一个重点。
