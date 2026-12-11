I'll continue the session 372 chain. First, let me check the current state of the workspace and services.
仓库已存在。让我检查一下 `git status` 并从远程拉取最新的更改。
本地 HEAD 位于 `bf3c6660` (P180 F-2 tier-test batch)。让我拉取最新更改并查看会话文档。
拉取成功 — 远端有新的提交：`52024757`（session 370 日志）、`bf3c6660`（P180 F-2 层级测试批处理），以及 `d5435e1c`（刚刚创建了 `docs/session_372.md` + `docker/readme_cloudflare_tunnel_config.md`）。让我设置任务计划并阅读关键会话文档。
Session 371 was the P180 sprint (F-2 coverage repair). Now let me read session_372.md (this session's brief) and the new cloudflare tunnel doc.
The owner's `d5435e1c` commit records an external Cloudflare Tunnel deployment session (ledgersg.jesspete.shop) that also merged P180 counts into `docker/README.md`. Now let me verify the environment state.
All services survived the session boundary — PG :5432, Redis :6379, backend :8000 (healthy, DB connected), app-role :8001, frontend :3000. No setup re-run needed. Now let me review the core docs.
Full context recovered. The forward register's head for P181 is the hooks-tier fragility (six 0%-covered hooks). Now let me review the core docs' current-state sections and the P180 commit diff.
现在让我查看 `vitest` config（P181 的目标 —— `hooks` 层）和 `hooks` 目录结构。
The P181 scope is clear: six 0%-covered hooks (626 lines). Now let me review the core docs' current-state sections and check the audit reports' standing register.
文档集中的数据已对齐 (3063/1189/86)。现在我来读取作为 P181 范围的六个 0% 覆盖率的 hook。
现在让我研究一下现有的 hook 测试风格，以便对测试套件进行建模。
约定已明确。现在让我来确定新套件将要涉及的端点的精确 URL 结构。
I have all endpoint shapes. Now let me locate and run the static gates for the baseline verification.
静态检查项 25 项已通过（docs-index 在 owner 的 session_372.md 中状态正常，parity 3063/1189/86）。现在开始进行 Docker 检查项系列测试：
Docker 系列 68 已通过。现在进行健康自测和环境扫描（env-sweep）检查：
Self-test PASS (exit 0; the failure was the empty grep). Let me find the env-example sweep gate:
Env sweep green. Now let me spot-verify the P179 audit seams at HEAD (the mandated audit-report re-validation):
所有五个 P179 接缝已验证。现在进行规定的移动端导航审核 —— 让我找一下 runner 约定：
Mobile-nav verdict #153: 17/17 passed — no TailwindCSS v4 bug. Now the translate probe:
Translate probe PASS (7 mid-flight samples). Now the vitest + playwright config review:
Both configs verified aligned. Now the P181 RED evidence — reproduce the hooks-tier margins via the coverage gate. Per the OOM doctrine, first check memory and pause the dev server:
Hooks tier confirmed at the fragile margins (59.29/53.05/51.33 vs floors 58/51/49/57 — margins 1.29–2.33 points) with the six 0% hooks confirmed. This is the P181 live find (F-3). Let me validate the plan's anchor points — screenshot slots, script conventions, manifest:
现在让我研究一下现有 hook 测试是如何处理 toast mocking 和 invalidation assertions 的：
我已了解所有约定。现在让我来编写 P181 整改计划：
计划已保存。现在正根据代码库验证该计划 —— 检查银行测试中的导入约定（`renderHook` 来源）：
计划已验证 — 所有约定均已确认。现在开始执行这六个阶段。首先是阶段 A（use-accounts）：
A real edge found by the tier test: `useAccounts("org-1", {})` produces a trailing bare `?` (`/api/v1/org-1/accounts/?`). The RED test pins the desired bare-URL contract — now the fix at the source:
Leg A green (7 rows). Let me verify no consumer passes an empty-filters object (the fix's blast radius):
涉及范围有限——消费者已通过已定义的过滤器或 `useRevenueAccounts` 实现了直通。接下来是阶段 B (use-audit-log)：
Leg B green (5 rows). Now Leg C (use-fiscal — the mutation-heavy suite):
Leg C green (9 rows). Now Leg D (use-pdpa — the largest surface):
Leg D green (14 rows). Now Leg E (use-peppol):
Leg E green (5 rows). Now Leg F (use-sessions):
六个测试阶段全部通过（共 42 行）。现在开始进行门校验——运行带有未更改下限的完整覆盖率门测试：
Full runs are expensive — let me read the per-file rows from the existing coverage-final.json:
The gate proof: hooks tier 59.29 → 72.64 stmts / 53.05 → 61.21 branches / 51.33 → 70 funcs, all six sources at ~100%, floors unchanged, exit 0. Now tsc + eslint:
tsc 0, eslint 0E/3W (the recorded baseline). Now the backend suite — run 1 of the ×2 convention:
2645 vs the expected 3063 — the test path convention must include more directories. Let me check the Makefile:
3063/3063 (run 1) with the canonical invocation. Now the ruff gates ×3 + mypy:
All lint + mypy gates green. Now the deliverables batch — first, study the full P180 bump script to model the P181 one:
The model is clear. Let me inspect the current exact text of every count surface before writing the P181 bump script:
I have all models. Now writing the P181 corpus bump script:
Bump landed on all 9 surfaces. Re-run the corpus gates to confirm agreement:
Corpus gates green at the new totals. Now let me check the screenshot script pair conventions:
The dev server needs restoring for the live captures. Let me resume it and create the session-373 capture script:
9 pages captured. Now the pixel verification script (modeled on the P180 one):
9/9 pixel-verified. Now the mobile-nav verdict #153 POST-change re-run + translate probe:
Verdict #153 stands POST-change. Now rls_smoke and e2e:full:
That's only 24 of 86 — wrong invocation. Let me check the e2e:full convention:
e2e:full 86/86. Now pytest run 2 (the ×2 convention):
The full matrix is green. Now the docs batch — CHANGELOG, DEPLOYMENT §16, API guide addendum:
现在正在写入 CHANGELOG 3.99.14 条目、DEPLOYMENT §16 P181 行以及 API 指南附录：
现在是 DEPLOYMENT §16 P181 行：
Now the API guide P181 addendum:
现在对新脚本运行 `lint-scripts``门`（`P180`课程——该门当场捕获了 `bump`脚本的 `F541`）：
All gates green. Now the session log — `docs/session_373.md`:
现在是 worklog 条目（最新优先）：
工作日志已记录。现在进行针对新文档树的最后静态门禁检查：
All 63 static gates green. Now the commit — check status and stage:
Committed as `801bb73d`. Now the push via the SSH wrapper — materialize the key, dry-run first:
Dry-run green — fast-forward `d5435e1c..801bb73d` verified. Now the real push:
Push verified — remote main @ `801bb73d` == local HEAD, key shredded. Final state check:
The wrapper shreds its own temp copy — my source key file needs destruction too (the after-push key-destruction doctrine):
P181 周期完成并推送。最终总结（保留关键信息）：

## 本会话（session 373 / P181）交付

**主修复 — hooks 档脆弱通过（F-3，register 的首位）：**
- 拉取的 HEAD 上实测：hooks 档 59.29/53.05/51.33/59.29 对阈值 58/51/49/57，余量仅 1.29–2.33 点；六个 0% 覆盖 hook（use-accounts/audit-log/fiscal/pdpa/peppol/sessions，626 行真实生产面）
- **六个新套件 42 行**，文件数 144→150，**阈值分毫未降**（P180 契约原样）
- **档位转绿（执行证明）：59.29→72.64 stmts / 53.05→61.21 branches / 51.33→70.00 funcs**，六个源全部 ~100%

**周期自有 RED-first 发现并修复：** `useAccounts(orgId, {})` 会追加孤立尾部 `?`（`/accounts/?`）——已在源头修复为裸 URL（定义过滤参数的 URL 字节不变；生产消费方均传已定义键，爆炸半径已验证）

**验证矩阵全绿：** pytest 3063/3063 ×2 · vitest **1231/1231** + coverage 门 exit 0 · tsc 0 · eslint 0E · ruff ×3（含新脚本过 lint-scripts）· mypy 0/0 · rls_smoke 13/13 · **移动端导航判定 #153（变更后）：无 TailwindCSS v4 bug** + translate 探针 PASS（7 中间帧）· e2e:full 86/86 · 静态门 25+68+63 行全绿 · 截图 9/9（2044-2052）

**语料/文档批次：** web 1189→1231、badge 4338→4380 全表面同步（README/CLAUDE/PAD/AGENTS/z-sandbox/海报/SKILL）；CHANGELOG 3.99.14、DEPLOYMENT §16 P181 行、API 指南零契约变更附录（3.96.0 不变）

**提交 `801bb73d`（34 文件，+2220/−26）已推送 main 并经 wrapper 远端验证一致，操作密钥用后即毁。** 遗留登记不变：H-02 法定口径 ADR 为下一周期候选之首，另 hooks 档薄覆盖同侪（use-reports 51%/use-policies 63%/use-toast 54%）已登记。
