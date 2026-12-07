我将开始这次完整的 ledgersg 修复会话。首先检查工作区状态并刷新代码库。
开始**会话 266 / P124** —— 下一个固定迭代。正在检查工作区是否存活并拉取用户的 `session_266.md` 提交。
工作区已顺利存活（连续第十三个会话），拉取带来了 `session_266.md`。正在阅读该文件，随后设置基线。
`session_266.md` 是我已完成的 P123 冲刺的叙事日志 —— 这是 **session 266 / P124**。该登记项的首要任务：**F5-panel UI 中关于回退计数的说明**（P120 FX-fallback 披露的最后一块）。正在设置基线，然后重新验证该结合点。
Mobile-nav：**17/17 — 连续第 74 次判定：无 TailwindCSS v4 bug**。TSC 为 0。正在阅读 P120 计划中关于 `fallback-disclosure` 的内容，以确定本次冲刺的关联问题。
P120 落地了后端的“计数”部分；此 sprint 是 UI 的“呈现”部分。正在检查后端的 `fallback-count` 字段和网页端的 F5 面板。
后端部分已发布（列 + 日志）。正在 web 应用中查找 F5 返回详情页。
没有专门的 GST-returns 路由 —— F5 面板位于 `reports` 页面中。正在检查那里的 GST 面板，以及 serializer 是否暴露了 `legacy_fallback_rows`。
序列化器暴露了该字段，且 F5 面板已有现成的披露说明——但缺少回退计数。正在读取该面板区域和类型化客户端。
面板是 `F5BoxesPanel`。读取它及其数据源。
面板的形状很清晰。正在检查类型化的 API 客户端是否在 return type 上携带了 `legacy_fallback_rows`。
该接缝已完全映射：钩子类型（`GSTReturnDetail`）缺少该字段，且面板缺少备注。我正在阅读现有的面板测试，以匹配内部测试模式。
测试模式很明确（mock hook payload → 渲染 → 点击 → 断言），且 payload mocks 需要同步更新该字段。我正在检查 pytest 基准，然后编写计划。
**基准：pytest 2059 (58.08s)** —— 与 P123 一致。后端链条已完成；目前仅缺少 web 部分。正在撰写 P124 计划。
计划已保存。正在读取用于编写 RED case 的 P108 describe 块及 helpers。
P108 代码块展现了完美的内部模式。正在编写 RED case —— 一个同级的 describe 代码块。
首先编写 RED 测试用例 —— 一个带有两个用例的同级 describe 块。
**RED 状态完全正确：1 个失败（缺少备注），20 个通过。** 现在进行 GREEN 编辑——先处理类型字段。
Now the panel note (after the de-minimis note, in the warning style).
现在进行相关步骤 —— 查找所有缺少该必需字段的 `useGSTReturn` mock payload。
**GREEN：21/21，TSC 0。** 独立的 payloads 原地（in-place）完成了分步 patch（P108 base 通过 `extra` 传递其 flag，loosely typed）。现在进行完整的 vitest 运行以及 eslint 检查。
**Vitest：922/922**（新增 2 个），eslint 已通过。正在运行 pytest 2 + 后端质量门禁。
`manifest` 没有 `web` 键 —— 我正在读取其真实结构，然后再更新。
徽章已完成更新，但我对 README 具体措辞的猜测错了——语料库门禁（corpus gate）现在检测到了不一致。我正在读取实际文本。
README 的两行已修复。我正在检查我之前的 CLAUDE.md 替换操作影响了哪些内容，以及其余的引用。
CLAUDE.md 未作变动（替换未找到匹配项，静默执行了）。我正在使用断言（asserts）重新执行剩余部分。
有一个检查失败了，且 badge 字符串不匹配。我正在精确识别这两者。
现在全局情况已明确。正在使用确切的字符串修复所有过期的表面。
再次猜错字符串 —— 读取语料库测试的确切 `CLAUDE.md` 检查。
Corpus gate 已通过。正在重新运行一次干净的 pytest ×2，同时进行 e2e 测试。
**Pytest 运行 2：2059 (50.77秒) — ×2 全部通过。E2e 第 1 次运行：81/81。** 现在进行第 2 次运行以及 `mobile-nav`。
**E2e：81/81 ×2。移动端导航：17/17 —— 连续第 75 次判定：无 TailwindCSS v4 错误。** 矩阵已全部通过。现在进行截图。
Screenshots 1232-1239 pixel-verified. Now the docs batch.
三个已落地；海报猜测失败。正在读取 `ds1` poster 的实际统计区块。
The ds1 poster has no web-test stat — only the comment needs the update.
我正在检查 qw4 中遗留的过时引用以及 README 的 Frontend 行，以进行仅限 Web 的冲刺更新。
qw4 已清理；README 中的 Frontend 行仍然显示为 920。正在进行版本升级，并添加 P124 说明。
所有检查均已通过。正在撰写工作日志条目和 session_266 的最终日志。
现在进行最终的提交和推送。
The Session 266 / P124 sprint is complete and pushed. Final report:

## Session 266 / P124 — the F5-panel FX-fallback note — pushed to `main` @ `7c8d708c`

**Push:** a clean fast-forward `2d1826cd..7c8d708c` via the SSH wrapper (remote verified `refs/heads/main @ 7c8d708 == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the thirteenth consecutive session), so no rebuild was needed.

**The remediation — audit 2's H-02 "make the fallback loud (count + surface)", the surface half — TDD RED-first (+2 vitest tests, 920 → 922):**

- **The seam:** P120 had landed the *count* half backend-side (the `legacy_fallback_rows` column, the compute's count + disclosure log, the serializer field) — but the F5 read surface never showed it: the filer who expanded "View boxes" saw the misstatable numbers with no note, and the typed client's `GSTReturnDetail` didn't even carry the field.
- **The fix (web-only, the first web-source sprint since P120):** `GSTReturnDetail` gains the required `legacy_fallback_rows` field; the F5 boxes panel (reports → GST F5 → View boxes) renders a warning-class note when the count > 0 — the row count, the audit's own consequence wording (the transaction-currency fallback may misstate the SGD statutory boxes) and the action (re-stamp the documents, then recompute) — quiet at 0. RED 1 failed / 20 passed → GREEN 21/21 after the two edits plus four mock-payload in-steps.
- **No e2e change (deliberate):** the trigger data (unstamped legacy rows) can't be produced legally through the API surface — the P82/P95 stamping covers every legal path, which is the audit's own note. The backend/schema are untouched: pytest 2059 holds, schema v1.2.24 holds, 35/117 unchanged.

**Your mobile-nav question:** working as expected — **17/17, the 75th consecutive verdict: NO TailwindCSS v4 bug**.

**Verification matrix (all green):** pytest **2059 ×2** (untouched) · vitest **922/922** (clean first run) · tsc 0 · eslint clean · ruff **0 tree-wide** · mypy **684≤823** · **e2e:full 81/81 ×2** (both first-run clean) · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (badge **3062** = 2059 + 922 + 81) · Docker static gates 14/14 · doc-truth gates 27/27 · env sweep zero drift · screenshots **1232-1239** pixel-verified. One honest note: the corpus-truth gate family caught me twice guessing surface wordings instead of reading the exact lines first — the gate held (exactly its purpose) and every surface now reads the measured truth.

**Docs batch:** the P124 plan, CHANGELOG, the manifest + six surfaces, the README Frontend row (v0.4.1 / 922 + the P124 note), the AGENTS/CLAUDE heads (CLAUDE 2.121.0), DEPLOYMENT (P124 preamble), API guide 3.58.0 (the API surface itself unchanged — the field was already documented), both posters, the sandbox skill §8 numbers, the `.env.example` P124 re-verification entry, the worklog, and the session_266 log.

Report copies: [P124_SESSION_266_SUMMARY.md](/home/z/my-project/download/P124_SESSION_266_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P124.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P124.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `7c8d708c`).
