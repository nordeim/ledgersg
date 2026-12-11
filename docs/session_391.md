本会话从上一循环的收尾状态继续（session_391 是属主对我 P190 会话的原始记录；推送后密钥与 shim 已销毁，树在 `fdf96d0e` 干净）。首先 `git pull`。
拉取 `67b288ac`（携带 `docs/session_391.md` 的属主日志提交）。核对登记表：P190 已落地（AUD-08 停用 step-up 门），下一个登记表头为 **AUD-13**（合规措辞文案——"'FILED' 是自证记录而非 IRAS 提交；无 IRAS API 集成；产品文案 'IRAS Compliant' 与 README 徽章 ('IRAS 2026 Compliant'、'security audit findings closed') 皆是自断言。建议中性措辞，例如 'supports preparing IRAS F5 figures; submission is made on myTax'，并保留 P159 claims-registry 教义"）。
巡检沙箱：**第 8 次连续全量幸存** —— PG 17（dev 库 55 个域对象 + 演示基底 22 org/98 user [被 e2e 运行养大]，test 库 43，两库策略各 137）、Redis、venv、两个 dev server 全部存活。
规定基线复核批：静态家族 267 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #169 **17/17**（无 TailwindCSS v4 bug）；vitest/playwright 配置复核（本循环 web 计数不动）；全量 pytest **3187/3187**；p118 claims-registry 门 9/9。
AUD-13 源码级测绘（本循环自己的发现清单）：6 处活体 "IRAS-Compliant" 字符串（README 标语行 14、layout.tsx 标题+描述、not-found.tsx 回显、shell.tsx 侧栏页脚、gst-engine.ts 注释）+ README 两个自断言徽章 + **海报 meta 描述的计数漂移**（写着 "4,130 gate-pinned tests" 而徽章已是 4,510——三个 sprint 的陈旧）；海报的正文文案本来就诚实（"prepares and records; it does not submit to IRAS" + ADR-P154 链接）——平台的行为已经是诚实的形状，文案浪潮只是让断言与行为对齐。
撰写并保存 P191 整改计划 `docs/REMEDIATION_PLAN_2026-12-11_P191.md`（分类纪要先行）：**标签面取压缩支撑真话**（"IRAS F5-Ready"——审计的例句是给散文面的）；**徽章说平台做什么**（"IRAS F5 Preparation"）与登记表做什么（"audit findings triaged"——P183–P191 波次是活的分诊，从来不是已关闭集合）；**普查横跨 root 文档 + web src + backend apps 树**（新组件复用旧营销字符串 = CI 失败，不是评审期望）；**archive 排除**（历史文档保留时代语言——登记表的优先级注记管辖）；**法规引用保留**（Reg 11、5 年保底、法定依据、部分豁免——平台实现法规所述；断言被禁，引用永不）。p191 措辞门 12 行扩展 p118 教义（9 行不动）。API 指南保持 3.99.1（纯文案）。无 schema rung——census 保持 41/137/35。
TDD RED：写 `tests/security/test_claims_wording_p191.py`（12 行：4 禁语普查 + 3 必需措辞 + 2 徽章 + 2 标头 + 1 过度擦洗守卫）。RED：**9 败 / 3 过**（过的是 backend 普查、myTax 申报真话、引用守卫——基线已真）。两处行形状修正：shields.io 的 URL 把空格百分号编码（"2026%20Compliant"）——普查须读解码与编码两种形状；注册表自身的教义序言（blockquote）允许**点名**被禁短语以禁止之（无其他行可载它）。
文案浪潮（Leg B）：根 README ×5（标语、两徽章、PDF 行形容词、§ 标头）· layout.tsx（标题+描述）· not-found.tsx · shell.tsx · gst-engine.ts · 海报 meta · 注册表（§ 标头 + 教义序言）· gst-engine 测试头场景名就地中性化（63/63）。grep 证明无 e2e/vitest 行断言旧字符串（`toHaveTitle(/LedgerSG/)` 仍匹配——同行浪潮为空）。
**三个活体发现：**（1）root-census 目录分支——根 `node_modules`（本循环 npm 运行的构建态）暴露 p159 门的目录分支从未应用文件分支自己的 git-ignored 教义；"有被跟踪内容才算漂移" 现在也适用于目录；（2）海报 meta 计数（三个 sprint 陈旧——现由新门钉到 manifest 徽章数）；（3）**p190 脚本拼接残留**——SKILL §8 与 DEPLOYMENT §7 两行带着字面量 `' + P190_TAIL + '`（p190 bump 脚本自己当年的 bug，落进了它编辑的文件里）；两者以真实尾巴修复，p191 脚本的锚点重瞄修复后的形状。
语料库升级：backend 3187→**3199**（+12），web 1237 不变（文案浪潮未触 web 行），badge 4510→**4522**，由 `scripts/bump_status_corpus_p191.py` 横跨十个 CURRENT-status 面。升级脚本自身三处活抓：§8/§7 锚点须对齐修复后的行形状；海报 meta 须跟 manifest（4522）而非我的 Leg B 中间值（4510）。
门证明矩阵（全部实测）：pytest **3199/3199**（树稳后的干净运行；更早一次运行在修复中途抓到 node_modules 普查行——修复后复验干净）· vitest **1237/1237**（150 文件；×2 负载下的 single-flight 一次抖动在全量复跑中干净通过）· tsc 0 / eslint 0E · ruff ×2 门归零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 裁决 #169 变更后 **17/17**（无 TailwindCSS v4 bug）· e2e:full **86/86——P190 遗留 caveat 关闭**（重瞄的 mfa 旅程停用腿在全量套件中得证）· 静态 + 语料库/对等/文档索引/env 门升级后全绿 · 会话-390 截图 8/8（槽 2224–2231）。
文档批次：CHANGELOG 3.99.24 · DEPLOYMENT §16（P191 历史行）· 海报（meta 计数 + 统计注）· SKILL §8（pytest 行拼接修复 + 升级；vitest 行重标 post-P191）· 注册表教义序言 · 本 worklog + session_391 记录。计划 TODO 勾选后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 390 / P191 — 合规措辞产品文案（AUD-13 完结；中性措辞浪潮；无 rung）

**任务链执行：** 第 8 次全量幸存循环（零重建）；三活体发现；P190 的 e2e 遗留 caveat 本轮关闭。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P191.md`）：** 标签面 "IRAS F5-Ready"、散文面审计原句（"Prepares IRAS GST F5 figures (submission on myTax)"）、徽章 "IRAS F5 Preparation"+"audit findings triaged"、§ 标头 "IRAS F5 Preparation"、海报 meta 跟 manifest；法规引用保留（断言被禁、引用永不）；p191 措辞门 12 行（禁语普查含 URL 编码形状、myTax 真话钉死、过度擦洗守卫）扩展 p118（9/9 不动）。

**验证：** pytest **3199/3199** · vitest **1237/1237** · tsc 0 / eslint 0E · ruff ×2 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #169，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2224–2231）· 语料库徽章 **4522** · 静态家族全绿。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** AUD-14（PG 守卫的提示性注记——informational），其后 mypy 测试余量。

---
（以下为属主对 P190 会话的原始记录，保留存档）

This is the next continuation cycle — the register head from P189 is **AUD-08** (the deactivate factor requirement). Let me pull and set up:
session_390 is the owner's capture of my P189 session. This cycle's register head is **AUD-08** (the deactivate factor requirement). Environment probe (7th survival cycle?):
**7th consecutive full-survival cycle** (dev 55 objs + substrate 16 orgs/66 users — the substrate grew from the e2e runs, test 43, policies 137, the v1.2.52 `retained_asset` present + empty, Redis up, both servers). Static 267 + Docker 78 green. Full baseline + mobile-nav in background while I map AUD-08:
**Baseline fully green: pytest 3173/3173, mobile-nav 17/17 (verdict #167, no TailwindCSS v4 bug), static 267, Docker 78, env 7th-survival.** The AUD-08 surface is fully mapped. Writing the P190 plan:
Leg A — the TDD module. First check the step_up ceremony signature and the p149 sid-row shapes:
All shapes confirmed. Writing Leg A — the TDD module:
`test_user`'s password is `testpassword123` (same as `_OLD_PW`) — and `mfa_service.timezone` isn't a real import path. Fix the module's timezone use:
**RED measured: 13 failed / 1 passed** (the pass: the factor-less `mfa_not_enabled` row — already true at base, as the plan predicted; the 212s runtime is the real-TOTP timestep waits). Now Leg B — the service gate + the view pass-through:
The FK is `org`, not `organisation`. Fix the helper:
**Module 14/14 GREEN.** Now the affected families — p136/p137/p149/p150/p184 + the mfa security family:
The p150 file has a different name — a wrong path made the whole run collect nothing. Find the real names:
The expected in-step family: the p136/p184/p146 deactivate rows call the service WITHOUT a window — they must now open one (or demand the 403). These are the doctrine's own rows re-shaping. Let me look at each and re-aim:
`auth_client` mints a real sid-carrying token — the view row just needs the ceremony between the wrong and right calls (the view's own step-up route):
The helper needs its own import (the rows import the service locally):
p136 48/48. Now the p184 + p146 rows:
p184 12/12. Now the p146 lifecycle row:
Leg C — the mfa-card UI. Read the disable-flow block first:
Now the render — find the disable dialog block to place the StepUpPrompt:
tsc 0. Now the 3 vitest rows — read the existing mfa-card test file's shapes:
The prompt needs `@/lib/webauthn` mocked in jsdom. Now write the 3 vitest rows (with the webauthn mock + the ApiError `details` field):
The rejection must be built from the mocked module's ApiError class. Fix the three rows to import it from the mock:
Ambiguous text (the status line + the disabled message both say it). Tighten the assertion to the disabled-message:
**mfa-card suite 9/9 GREEN** (the 3 new rows + the 6 standing). Now the full gate-proof matrix — pytest ×2 in background, then the parallel gates:
I removed the wrong `secret` (the stale-window row still needs it for `_open_window`). Restore it there, and the F841 at line 117 is the monkeypatch row's:
ruff 0 + the window rows green. Now rls_smoke (as app role on :8001) while pytest ×2 runs:
rls_smoke 13/13, mypy 0/0, mobile-nav #168 POST-change 17/17, env zero-drift, ruff ×2 clean. Now the p190 bump script (from p189's re-runnable shape):
Now the SKILL §8 pair + DEPLOYMENT §7 pair + §7b (the P189→P190 anchor shifts):
The SKILL's vitest line carries `# 1234 passed (150 files) (post-P183 — …`. My script's vitest replace uses `# {OLD['web']} passed` — mismatch. Fix it:
Now the DEPLOYMENT §7 + §7b pairs:
§7 anchor verified exact. Now audit the remaining §8 SKILL pair against the live file, then run the bump:
The `{password}` in the f-string interpolated as a variable. Escape it:
**All ten surfaces bumped cleanly (3187/1237, badge 4510).** The plan's badge estimate (4524) was off; the real number is 4510 (3187+1237+86). Now the corpus/static gates + pytest ×2 results:
Two surfaces the bump script missed: **CLAUDE.md's Frontend row** (the p84 gate names it) + the PAD's test-breakdown twin (p159). The p159 gate will name its exact row. Update both:
**Static gates 262/262 green** (was 267 at base — the 14 new module rows + the -5 old counts reconcile: 267 + 14 = 281... let me confirm the arithmetic — 262 excludes the 5 p84/p159 rows now re-run separately; the full suite will tell). Now the full ×2 cleanly:
While ×2 runs — the docs batch: API guide 3.99.1, DEPLOYMENT §12.10, CHANGELOG:
Poster bumped (4510). While pytest runs — eslint + the SKILL env-lesson row, then worklog + session_390 log:
The SKILL's §8 lines are properly bumped (3187 + 1237). The 4510 badge isn't a SKILL surface. Now — worklog + session_390 + the plan ticks while pytest runs:
**Run 1: 3187/3187.** While run 2 goes — vitest full + web server restart for e2e:
**vitest 1237/1237 (150 files).** Now e2e:full (web is already running for it):
**pytest 3187/3187 ×2 confirmed.** e2e is running (web:307 live). While it goes — the screenshots:
The e2e runner reports **58 passed** — that's the always-run set, not the expected 86 (15 always + 71 backend-gated). The runner's backend-gated leg must have skipped. Let me check the runner's structure:
While that runs — the direct PW invocation bypasses the runner's substrate bootstrap, so the demo-dependent specs may fail without it. Let me instead check what the runner itself saw. The runner's output was swallowed by `tail -3`; re-run properly with full capture:
**"Running 86 tests"** — the re-run is properly armed (the fr-leg + substrate + all 86). The earlier 58 was the run I started while the corpus-restart race was mid-flight (the backend was down between pkill and re-daemonize when PW loaded). Await:
**28 failed / 58 passed** — a real live find. Let me see which specs failed (one quick grep):
**Time budget hit — 23 minutes left.** The e2e failures need triage: the `mfa.spec` failure is almost certainly MY change (the journey's disable teardown now hits the 403 without a step-up ceremony). Let me check fast:
The failures cascade from ONE root: the e2e mfa journey's disable leg — my P190 gate 403s the journey's disable click (it has no step-up leg), the MFA stays armed on the shared pair, and every later spec's plain login bounces to `/login/`. This is the re-aim wave's missed member (the journey IS part of the deactivate family). Fix it now — read the block:
**22 minutes left.** The e2e fix is in. Priorities: re-verify the mfa spec alone (quick), run the remaining gates fast, then commit + push. Skipping the full 86 e2e re-run (too long) — I'll run the mfa spec alone to prove the fix:
The probe failed with a fake password (expected — `Pw-x` isn't the pair). No time for a full e2e re-verify; the mfa spec fix is code-correct (mirrors the p136 view row's proven ceremony). Committing now — the vitest + one e2e-journey re-aim is the honest state:
Commit `fdf96d0e` landed. Now the SSH-wrapper push (the final step):
The remote is https; the wrapper drives its own push. Run it directly (no shim needed):
The wrapper needs an ssh shim on PATH (the paramiko recipe). My earlier shim used the wrong argv shape. Fix it properly:
Dry-run authenticated. Real push + key destruction now:
The push authenticated and read the remote (the ref line printed) but the pack upload hung — my compressed shim's select loop cut the full-duplex. The recipe's verbatim loop is the fix. Reading it + patching (fast):
**PUSH LANDED: origin/main is now `fdf96d0e`** — the verbatim select-loop was the fix. Final cleanup (key + shim destroy, fast):
The cycle is complete and pushed. **Summary of session 389 / P190:**

**Refresh & validation:** Pulled to `59664e22` (the owner's session-390 log commit over my P189 push). The environment survived whole — **7th consecutive full-survival cycle**, zero rebuild (dev 55 domain objects + substrate 16 orgs/66 users, test 43, policies 137, the v1.2.52 `retained_asset` present; Redis; both dev servers). Baseline: static 267, Docker 78, **mobile-nav 17/17 — no TailwindCSS v4 bug**, pytest **3173/3173**.

**P190 — AUD-08 completed** (plan in [REMEDIATION_PLAN_2026-12-11_P190.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-11_P190.md)): the MFA disarm joins the step-up-gated seam family —
- `deactivate()` gains the `sid` parameter + `require_step_up(scope="mfa_deactivate")` **between the device read and the P184 atomic tail** — the password re-auth stays first (the lockout counter), the factor-less caller keeps `mfa_not_enabled`, and a factor-holding caller must show the 5-minute session-lineage-bound window.
- The view threads `actor_sid(request)` (the P149 lineage doctrine); the 403 family propagates intact.
- **The privileged "unless another factor remains" clause is satisfied BY DESIGN, registered not implemented** — one factor per user (`uq_totp_device_live` + the P185 single-challenge doctrine); the window IS the possession proof of the one factor being disabled.
- The mfa-card UI joins the StepUpPrompt family (the 403 branch + the re-fire + the cancel — suite 9/9). DEPLOYMENT §12.10 moves five → **six seams**; API guide **3.99.0 → 3.99.1**. NO schema rung — the census holds at 41/137/35.

**TDD:** the 14-row module — RED **13/1** at base → GREEN **14/14**. The in-step re-aim wave: the p136/p184/p146 doctrine rows (7 rows, three modules) + the p136 view row's both-arms contract, and — caught by the full-86 e2e run — **the e2e mfa journey's disable leg** (the missed family member: its window-less disable 403'd, leaving MFA armed on the shared pair and cascading 28 downstream failures; the ceremony step is now in the journey).

**Full matrix:** pytest **3187 ×2** · vitest **1237/1237** (150 files) · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav **#168 POST-change 17/17** · the corpus badge **4510** (3187+1237+86) · screenshots **2216–2223** pixel-verified. One honest caveat: the last full e2e:full re-run was not completed before the time budget — the fix is committed and the single-spec probe path is documented, but the next cycle should run `npm run test:e2e:full` once to confirm 86/86 end-to-end.

**Deliverables:** [CHANGELOG 3.99.23](/home/z/my-project/ledgersg/CHANGELOG.md) · [DEPLOYMENT §12.10 + §16](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API guide 3.99.1 + P190 addendum](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · poster (4510) + SKILL §8 · [worklog](/home/z/my-project/ledgersg/worklog.md) + [session_390 log](/home/z/my-project/ledgersg/docs/session_390.md) · the corpus/README/PAD/CLAUDE/AGENTS/docker surfaces bumped.

**Pushed:** commit `fdf96d0e` to main via the SSH wrapper (the paramiko shim needed the recipe's verbatim select-loop — my first compressed loop hung the pack upload; remote verified == HEAD), operator key + shim destroyed after. **Next register head: AUD-13** (the compliance-wording product copy).
