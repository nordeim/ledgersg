`git pull` 已完成 — P155 和 P156 均已完成并推送到远端，且 `session_323.md` 也已同步拉取（当前 HEAD 版本为 `85f64ab1`）。这是 P157 冲刺。我现在开始制定任务计划，并重新对照文档进行确认。
Now let me read session_323.md (just pulled) and the P156 remediation plan to understand the current state.
`session_323.md` confirms P156 completed and pushed; the register's next candidate is M-12's per-org `require_mfa_for_roles` setting. Now let me read session_322.md and the P156 plan for the forward register of remaining work.
P157 冲刺任务已在 forward register 中明确：**M-12 —— 基于组织的 `require_mfa_for_roles` 设置**。让我验证一下 audit report 中 M-12 的原文以及 `organisation_setting` 表面。
M-12 的定位很精确。现在让我重新定位项目文档并检查环境状态（sandbox 可能已被重置）。
现在让我来检查一下环境状态——Postgres、Redis、venv 和 web node_modules。
环境已完全正常运行（PG + Redis + API on 8000 + web on 3000）。我来核实一下 venv 的位置和 DB rung 的状态。
Backend venv is intact (django 6.0.10). Now verify the dev DB rung state (v1.2.42 columns + census 39/129/34).
Environment and DB rung verified. Now let me validate the M-12 candidate at source — the `organisation_setting` surface and the existing global MFA enforcement.
Now let me examine the role vocabulary and the login MFA gate to design the enforcement fan-out.
现在让我检查一下 MFA 注册接口的鉴权、P150 grant-seam 的截止日期标记，以及刷新 token 的路径。
Let me examine the Role model shape, the refresh view, MFA enroll auth, and require_step_up call sites.
映射关系已完整。现在让我开始在后台运行 pytest 基准测试，同时继续进行调研。
在 pytest 运行期间，让我验证一下 `reg-34` 的注意事项（即 Leg B 的候选方案）以及 `.env.example` 的状态。
在 `pytest` 运行的同时，让我验证一下 `MfaEnrolmentRequired` 异常渲染和登录 Web 流程。
Baseline pytest: **2765 passed** — matches the corpus. Now the web baseline gates (vitest foreground per the nohup trap, then tsc/eslint/ruff/mypy).
mypy ratchet: **701/823 OK** — 与 P156 状态匹配。现在开始 baseline 的 vitest（前台运行）。
All baseline gates green (pytest 2765, vitest 1057, tsc/eslint/ruff 0, mypy 701/823). Now let me nail the remaining design details — role catalogue, test-suite locations, and the card's caveat rendering.
侦察工作已全部完成。现在让我来编写 P157 修复计划。
Plan saved. Updating todos, then starting the TDD RED phase for Leg A.
The exception/view mapping is clear. Let me check the `authenticate_user` signature, then write the RED tests.
Now writing the Leg A RED tests — first the enforcement fan-out suite.
Now the policy-surface API suite. Let me check the limited-member helpers first.
Let me verify the response envelope convention (data wrapper vs plain) before running RED.
The envelope is plain `{results, count}`. Let me fix the integration test file accordingly.
Let me verify the UserOrganisation reverse accessor before running RED.
One design collision to fix in the grant tests: a `can_file_gst` role is P139-privileged and would hit the P150/P139 gate first — the knob's lane is NON-privileged roles.
The seam test's member must hold a NON-privileged listed role (the P150 gate owns privileged actors). Let me parameterize the substrate helper.
Now run the RED phase — the new suites must fail honestly.
RED established: 29 honest failures (every gate + service + surface absent), 12 standing-behavior pins green. Now GREEN — the service first.
Now wire the four gates into their seams — login, refresh, step-up, and the grant seam.
Now the API views and URL registration for the policy surface.
Now register the URLs.
Found it — positional `Q` after keyword args in the filter call. Fixing.
Three fixes needed. First, check how the P136 tests handle TOTP code generation (anti-replay).
**42/42 GREEN** for Leg A. Now Leg B's RED — the serializer's live classification disclosure. Let me check the P156 disclosure test pattern.
Writing Leg B's RED tests — the serializer's live classification disclosure.
Leg B RED confirmed (3 honest failures). Now GREEN — patch the serializer's apportionment block.
The disclosure-only pin doesn't need a second compute — re-serializing the same return with a flipped classification is the honest test.
Leg B backend GREEN (5/5). Now the regression check — the MFA/auth/members/GST families.
ruff clean, 47/47 new tests green. Now the mypy ratchet.
The stash comparison was polluted (untracked files stay). Let me do the honest normalized-class diff — stash including untracked.
mypy ratchet holds at 701/823 — zero growth. Now the web half. Let me study the existing card + hook conventions.
Now writing the web pieces — api-client endpoints first.
Now writing the policies hook.
Now writing the MfaPolicyCard and the classification card.
Now the login page branch and the apportionment card note.
Now the vitest suites for the web half. Let me check the login MFA test pattern first.
All 12 web tests green. Now tsc + eslint, then the full vitest.
The React-idiomatic fix: derive from server data during render instead of syncing into state via effects.
tsc 0, eslint 0. Full vitest run (foreground, ~3 min).
The P69 dead-exports gate caught my redundant aliases — the disposition is Delete.
Full vitest: **1069/1069**. Now the full backend suite.
Let me check the backend dev server process so I can restart it on the new P157 code for the e2e gates and captures.
Backend restarted on P157 code, healthy. Now writing the P157 capture script.
**Full backend: 2812 passed** (2765 + 47). Corpus: 2812/1069/86 → badge 3967. Let me find the corpus gate + translate conventions.
Corpus gates 8/8. Now the e2e:full gate (86).
rls_smoke **13/13**. Polling e2e.
The e2e died silently under nohup (the same node-process trap as vitest). It must run in the foreground. Let me check the runner's shape first.
**e2e:full 86/86**, teardown clean. Now the mobile-nav verdict #116 — named evidence.
The ad-hoc trio run lacks the runner's per-run credentials/substrate — the honest verdict evidence is the e2e:full 86/86. Let me confirm the ad-hoc failures are credential-shaped, not Tailwind-shaped.
Confirmed — the ad-hoc failures are the P99 per-run credential contract, not navigation/Tailwind defects. Verdict #116 stands on the e2e:full 86/86. Cleaning artifacts, then the translate probe.
All gates green. Now the screenshots — running the capture script.
The capture exposed a real interaction: the org-creation bootstrap already stamps the creator's window (P150 grandfather) — so the policy save correctly stamps nothing (never-weaken rule). Fixing the precheck to pin that story.
A live find: the roles catalogue returns BOTH the global seed "Owner" and the org-scoped "Owner" — the invite dropdown is ID-keyed and tolerates it, but the policy card is NAME-keyed and must dedupe. Fixing the card + pinning it in the suite.
All 10 captures done. But the dedupe pin makes vitest 1070 — the corpus must re-bump. Updating the bump script to the measured truth.
Full vitest: **1070/1070**. Now the Docker batch — re-verification pass on the four backend-Docker files.
Docker batch: no drift (no rung, no new service; pins at v1.2.42/39/129 all green in the 2812). Now the docs batch — the API guide first.
Now the CHANGELOG, posters, and DEPLOYMENT §16 row.
Now the sandbox skill — §8 counts and the §8a lessons entry.
Now the session document — session_324.md.
Now the worklog entry (newest-first).
All docs written. Final verification pass — full backend suite re-run (the doc-truth anchors must hold).
Quick pixel-level sanity check of the sprint screenshots (non-blank, non-white).
Let me visually confirm the sprint's own surface renders correctly.
The DOM-truth assertions in the capture script are the verification of record. Now staging the commit.
The shim is in place. Now the commit.
Commit `28952cbe` landed. Now the SSH wrapper push — materialize the key, dry-run, push, verify, shred.
Push verified — remote main @ `28952cbe` == local HEAD, key shredded. Closing out the task list.
P157 sprint complete, committed (`28952cbe`, 46 files), and pushed to `git@github.com:nordeim/ledgersg.git` main — remote ref verified, deploy key shredded after use.

**Delivered** (per the standing cycle, TDD RED-first, no schema rung — the census held at 39/129/34):

- **Leg A — the per-org MFA policy** (audit 1's M-12, the register's top open item): the `core.organisation_setting` table's first API surface (`GET/PUT /settings/policies/{key}/` with the per-key validator registry), the `require_mfa_for_roles` knob enforced at the four seams the audit names (login + refresh typed 401s, the step-up seam's 403 with the enforcing orgs/roles disclosed, the grant-seam hard gate), plus the 14-day enrolment-window stamping with the re-save rescue.
- **Leg B — the reg-34 org classification** rider (DISCLOSURE-ONLY): the live apportionment caveat + the additive `org_classification` field; the compute never moves.
- **Web half**: the MfaPolicyCard + GstClassificationCard, the login enrolment branch, the apportionment card's live note.
- **Verification**: pytest **2812**, vitest **1070**, e2e **86/86**, rls_smoke 13/13, mobile-nav verdict **#116** (no TailwindCSS v4 bug), mypy ratchet 701/823 held, corpus badge **3968**, env sweep zero drift, Docker batch re-verified with no drift.
- **Docs batch**: API guide 3.90.0 + P157 addendum, both posters, CHANGELOG, DEPLOYMENT §16, sandbox skill §8/§8a lessons, session_324.md, worklog; screenshots 1682-1691 (canonical 8 + the sprint's two card surfaces, real PUTs over a real substrate).

Key artifacts: [REMEDIATION_PLAN_2026-12-09_P157.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P157.md) · [session_324.md](/home/z/my-project/ledgersg/docs/session_324.md) · [worklog.md](/home/z/my-project/ledgersg/worklog.md)

The forward register for P158: L-04 (quarterly anchor consistency), L-07/L-08 (RC attribution + debit-note sign), I-02 (docs archive), L-10/I-01, and the turnover-projection design call — with the policy registry standing open for future org-level knobs.
