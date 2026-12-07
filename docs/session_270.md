Continuing the standing sprint — now **session 269 / P127**. Checking workspace survival and pulling the user's `session_269.md` commit.
The workspace survived (sixteenth consecutive session) and the pull brought `session_269.md`. Reading it to confirm the session numbering.
`session_269.md` is my P126 narrative log — this is **session 269 / P127**. Setting up the sprint: baselines first, then reading audit 2's H-05 (the register's remaining single-sprint P1).
Mobile-nav: **17/17 — the 80th consecutive verdict: NO TailwindCSS v4 bug**. TSC 0. Reading audit 2's H-05 from the repo root.
**H-05 confirmed** (audit 2's remaining single-sprint P1): "disclose the window in docs + UI banner and gate new rows" (PDPA access/correction + IRAS 5-year records). Validating the seam: the audit events API surface and the web audit page.
The web side has the audit-log card + hook. Finding the API it calls and the backend's audit endpoint.
Found the seam. Reading the backend view + the web card to design the cutoff surface + banner.
The seam is fully clear. Reading the web card + hook types and the backend settings structure to finalize the design.
`page_envelope` already carries an `extra` hook (P26/BE-M4) — the design is clean. Checking the env-reading idiom, then writing the plan.
**Baseline: pytest 2085 (61.56s)** — matches P126. The seam is fully validated. Writing the P127 plan.
我正在检查现有的 audit-log endpoint 测试模式（身份验证 + 响应结构），以匹配内部规范。
The P105 pattern is fully reusable. Writing the P127 RED suite.
**RED correct: 3 failed + 4 pins** (the gating/export posture already sealed by P106). GREEN: the setting + the view's two envelope shapes.
正在添加缺失的 `settings` import，然后重新运行。
Backend GREEN: 7/7. Now the web RED: the banner. Reading the card's existing test + render section.
The backend leg is done (7/7). Adding the web RED tests to the card's existing test file.
**RED: 1 failed** — the banner doesn't render yet. GREEN: the type + the card's banner.
**Web GREEN: 8/8.** Now the dev-backend `.env` disclosure value + the `.env.example` entry, then the full matrix.
现在正在重启 dev backend 以应用新的设置，随后运行完整测试矩阵。
后端已重启。正在验证实时信封是否携带了公开内容。
The live envelope carries the disclosure. Launching the full matrix: pytest (background) + the web gates.
Vitest 924/924 (+2), TSC 0, eslint 已通过。后端 quality gates + env sweep（必须识别出新变量）。
Two fixes needed: the sweep wants a real `AUDIT_CHANGED_FIELDS_FROM=` template line, and ruff has 1 finding. Checking the template's key section.
ruff has 1 hidden finding left, and the sweep reads `apps/backend/.env.example` (a second template). Checking both.
扫描通过，但有一个测试现在失败了。我正在检查原因。
The dev `.env` value leaks through decouple as the ambient default — the "unset" test must explicitly override to None. Fixing both findings.
Ruff clean, audit 23/23. Full-suite re-run (the fixed test included).
**Full suite: 2092** (2085 + 7). E2e run 1 + the corpus bump (backend 2092 / web 924 / badge 3097).
E2e 81/81. Corpus surfaces batch (README, architecture, DEPLOYMENT, sandbox skill).
The README's web-suite label differs from my assumption — checking it, then re-running the batch.
Redoing the batch with the correct README labels.
Doc-truth gates + e2e run 2 + mobile-nav (the 81st verdict).
E2e 81/81 ×2, mobile-nav **17/17 — the 81st verdict**. One doc-gate failure to fix.
CLAUDE.md 的 Frontend 行需要更新 —— 剩余的完整文档批次会处理这个问题。我正在检查当前的 head，然后应用完整批次。
Re-running the corpus gate + the full suite.
第 1336 行 —— CLAUDE.md 中深处的 Frontend 表行。正在修复。
所有 27 个 doc gates 均已通过。完整测试套件已完成，且全部通过。
Full suite **2092 green**. Capturing the session-269 screenshots (checking whether the settings/audit surface is among the shots).
已修复 8 张截图，但不包含设置/审计界面。我正在运行标准捕获，并添加一个一次性的横幅捕获。
横幅未渲染。正在检查 Web 服务器的模式（dev 还是构建的 bundle）以及该卡片的挂载点。
开发模式（热重载 ✓）。正在检查标签页结构 —— 该卡片很可能位于特定的标签页内。
The card is mounted inline — no tabs. Debugging: dumping what the settings page actually renders.
`/tmp` 脚本无法解析 `playwright`。我正将其移动至仓库的 `scripts/` 中（与正常运行的那个 capture 脚本处于同一位置）。
The settings goto landed back on the login page — the session isn't persisting there. Isolating: probing the URL + cookie state step by step.
Login reached the dashboard but **no cookies** and the next load 401s — a storage/race question. Dumping localStorage after login.
即使在登录后，`localStorage` 也是空的。我正在读取 `auth-provider`，查看会话实际存储的位置。
The session is HttpOnly-cookie based. Testing whether the standing capture still works right now — isolating probe vs environment.
The standing capture works — the difference must be in my probe's flow. Diffing the two scripts' login blocks.
The capture uses client-side navigation (link clicks), never a full goto — my probe's full goto needs the cookie boot. Checking whether the login response even sets a cookie in my context.
Login goes cross-origin (`localhost:8000`) and sets **no cookie at all**. Reading the api-client's token storage to understand the session model.
The refresh supposedly rides an HttpOnly cookie — re-checking with `headersArray()` (which doesn't flatten multiple Set-Cookie headers).
**Root cause found:** the dev setup is host-split (`localhost:8000` API vs `127.0.0.1:3000` page — cross-site), so Chromium drops the `SameSite=Lax` refresh cookie; the SPA survives on the in-memory access token and client-side navigation. Rewriting the banner capture to click through instead of a full goto.
The banner is captured live. Cleaning up the diagnostic artifacts (the probe set + the debug script), then the worklog + session log.
9 session-269 shots (the standard 8 + the banner). Writing the worklog + session log.
Final commit and push.
The Session 269 / P127 sprint is complete and pushed. Final report:

## Session 269 / P127 — the changed_fields window disclosure (audit 2's H-05) — pushed to `main` @ `b8c61013`

**Push:** a clean fast-forward `a9565f8a..b8c61013` via the SSH wrapper (remote verified `refs/heads/main @ b8c6101 == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the sixteenth consecutive session).

**The remediation — audit 2's H-05, the register's last single-sprint P1** ("246 historical audit rows permanently lack field-level deltas … Fix by disclosing the window in docs + UI banner and gating new rows" — PDPA access/correction, IRAS 5-year records). The remedy is disclosure, not data surgery — TDD RED-first (+7 backend tests → **2092**; +2 web tests → **924**; no schema change — the app-level fix, the schema stays v1.2.26):

- **The host-level cutoff:** the `AUDIT_CHANGED_FIELDS_FROM` setting (ISO-8601 instant, blank = full coverage) — each host pins its own P105/P106 deployment boundary; the dev sandbox pins `2026-12-06T00:00:00+00:00`.
- **The read surface:** `GET /api/v1/{org}/audit-log/` carries `field_level_deltas_from` in both envelope shapes (the paginated one rides `page_envelope`'s existing additive `extra` hook — every other endpoint byte-identical; the CSV export stays byte-identical, pinned by test).
- **The UI banner:** the settings Audit-trail card renders the disclosure when the cutoff is non-null — verified live end-to-end and screenshotted: *"Events before 2026-12-06 do not include field-level change details — change tracking shipped later, and the earlier rows were backfilled as empty."*
- **The gating pins:** every new event row carries a non-null `changed_fields`; a raw NULL insert is refused by the P106 NOT-NULL constraint; the app-level writer computes the diff.

**A live environment finding, root-caused:** the one-off banner capture initially timed out because the dev setup is host-split (`127.0.0.1:3000` page calling `localhost:8000` API — a cross-site pair), so Chromium drops the `SameSite=Lax` refresh cookie and a full page reload boots unauthenticated. The capture now navigates client-side (the same pattern every existing script uses); the host-split alignment is registered forward for a future sprint.

**Your mobile-nav question:** working as expected — **17/17, the 81st consecutive verdict: NO TailwindCSS v4 bug**.

**Verification matrix (all green):** pytest **2092 ×2** · vitest **924/924** · tsc 0 · eslint clean · ruff **0 tree-wide** · mypy **684≤823** · **e2e:full 81/81 ×2** · rls_smoke **13/13 as `ledgersg_app`** · corpus gate green (badge **3097**) · Docker static gates 14/14 · doc-truth gates 27/27 · env sweep zero drift (the new variable in both templates) · screenshots **1256-1263 + the live banner shot 1264** — all pixel-verified.

**Docs batch:** the P127 plan, CHANGELOG, the manifest + all corpus surfaces (README Backend row v0.9.1), the AGENTS/CLAUDE heads (CLAUDE 2.124.0, including the deep Frontend row the corpus gate pins), DEPLOYMENT (the P127 preamble + the host-setting guide), the API guide 3.61.0, both posters, the sandbox skill, both `.env.example` templates, the worklog, and the session_269 log.

Report copies: [P127_SESSION_269_SUMMARY.md](/home/z/my-project/download/P127_SESSION_269_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P127.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P127.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `b8c61013`).
