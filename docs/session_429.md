The workspace exists. Let me pull the latest changes:
Pulled successfully — session_427.md is new. The repo has advanced to P213 (commit 03e1d00b). Now let me review the core docs:
Session logs confirm P213 was delivered last session; this session continues with P214. Let me review the core docs:
Now let me check the dev-sandbox skill doc and verify the current environment state:
Full survival shape — all four services are alive. Let me verify readiness:
环境已验证 — P186 完整生存形态（所有四个服务均正常运行，Django 6.0.11，schema v1.2.65）。现在我来检查测试配置并启动基准 pytest 运行：
While the baseline runs (~7 min), let me audit the mobile nav (the standing owner ask) and check the Tailwind v4 contract:
The mobile-nav shell has all documented fixes intact (P23/FE-M1 translate-in-transition-list, P13/H-2 visibility). Let me check the focus trap and test configs:
Mobile nav fixes verified intact; vitest + playwright suites fully configured. Now let me run the posture pair (pip-audit + npm audit) while baseline runs:
Posture pair clean (pip-audit 0 / npm audit 0). Let me start vitest readiness in background and re-validate the four audit reports:
All P206–P213 closure gates verified present. Let me read the external API authorization audit doc and the P213 gate module (the most recent change):
The P213 gate module is well-formed. Now let me do the fresh-eyes stale-surface sweep across docs (the standing ritual — new unpinned surfaces):
API guide is current (3.99.20). Let me continue the fresh sweep on other claim-bearing surfaces:
apps/backend/README.md carries stale live rows — the exact drift class P213 closed elsewhere. Let me verify each:
TESTING.md also carries stale rows (ledgersg_test name, migrations doctrine). Let me check web-side candidates and the baseline:
**vitest: 1314/1314 (160 files) confirmed**. Let me check what the p84 corpus gate pins, to confirm the app-doc family is truly unpinned:
The app-tier docs are genuinely unpinned by any gate. Let me measure the remaining claims precisely for the plan:
`make migrate` is a deliberate fail-fast guard — the README lists it as a normal command. Let me verify the NUMERIC column count claim and check the baseline:
The live DB shows 61 NUMERIC(19,4) columns — the README claims 130. Let me verify the Project Structure tree claims:
**Baseline confirmed: pytest 3751/3751 (8:12, zero failures)** — the P213 matrix reproduced exactly. Let me verify the backend README's endpoint rows:
I now have the complete measured inventory. Let me study the P213 corpus bump script and related conventions for the P214 plan:
Let me verify the STARTUP_GUIDE's env-var claims and check the .env.example rows:
I have the complete measured inventory. Now let me read the rest of the P213 bump script to mirror its surface list:
All conventions mapped. Now let me write the P214 remediation plan:
Plan saved. Now Leg A — the RED gate module:
Now let me measure the RED state against the current tree:
**RED measured: 13 failed / 0 passed** — every row failing exactly as the plan predicted. Now Leg B — the surface corrections. First, the backend README:
Now the TESTING.md corrections:
Now the STARTUP_GUIDE corrections — let me see all foreign path instances:
Now applying the STARTUP_GUIDE corrections:
All dead script mentions cleared. Now the web README replacement:
All four surfaces corrected. Now measuring GREEN:
4 rows need regex re-anchoring (my corrections changed the shapes — the same mid-wave regex lesson as P213). Fixing the gate:
**GREEN: 13/13 passed.** RED→GREEN complete. Now let me verify the module passes lint/mypy gates before Leg C:
The mypy pin holds at exactly 3441. Now Leg C — the corpus bump script. First let me check the poster's P213-era surfaces that will need re-aiming:
Now let me check the exact current surface strings for the corpus bump script:
Now let me check the poster's current sprint-tile text and write the corpus bump script:
All twelve surfaces bumped. Verifying the corpus + p213 + p214 gates stay green through the bump:
All 26 gate rows green through the bump. Now the docker-family P214 addenda:
Now the start_log_6 forward note:
Now the CHANGELOG 3.99.47 entry:
Now the API guide 3.99.21 version register:
Now updating the p207 gate's version pin in-step:
The header edit mangled the P213 register row. Let me fix it properly:
p207 gate green. Now the sandbox SKILL's lessons section:
Now Leg D — starting the full matrix. First the full pytest run in background:
tsc 0 and eslint clean. Now the ruff gates:
All ruff gates clean. Now mypy product ratchet:
The pin holds at 3441. Let me check pytest progress and run the mobile-nav probe:
The mobile-nav family is backend-gated (rides e2e:full). Let me start the e2e:full matrix in background:
While the e2e matrix runs, let me write the session log and verify the standing task items (backend Docker surfaces + .env.example):
All standing Docker/env items verified current. Now the session log:
Now the worklog entry:
While tests run, let me prepare the screenshot capture script. Let me study the canonical capture flow:
Now writing the session-428 capture script (the P213 set's shape):
**rls_smoke: 17/17 green as ledgersg_app**. Checking the matrix progress:
While the suites run, the live proofs on :8000:
The read-posture probes returned 401 — let me check the auth mechanism:
The earlier 401 was my probe's token-truncation bug. Let me complete the read-posture proofs:
All live proofs green — including the corrected endpoint row live-resolving (documents count=12, the canonical substrate). Checking matrix progress:
2 pytest failures — let me identify them:
e2e:full 86/86 passed. Let me examine the 2 pytest failures:
Two in-step fixes needed: the wrapped totals row and the forbidden literal. Let me survey all landed surfaces:
Applying the two in-step fixes:
Both gates green. Starting the full-matrix re-run for the honest final count:
Now capturing the screenshots (2373–2380):
All 8 captures done. Verifying the drawer pair differs mechanically (the standing convention):
Drawer pair verified differing (hash + brightness 12.9→6.5). Let me visually verify two key captures:
All captures content-rich. Checking the final pytest run:
**FINAL MATRIX: pytest 3764/3764 (7:25, zero failures)** — exactly 3751 + 13 new rows, zero existing tests moved. Let me do the final verification sweep and prepare the commit:
All matches are historical narrative rows — live figures read 3764/5164. Now the SSH wrapper push preparation:
The shim exists in the workspace bin. Let me finalize — kill the daemon, stage, and commit:
Commit `6c4b6bdb` created. Now the push — materializing the key and running the wrapper dry-run:
Dry-run passed. Now the real push:
## P214 wave delivered — pushed to `main` as `6c4b6bdb` (remote verified, key destroyed, tree clean)

**The head this session** — the stale-live-figure sweep (the drift class P213's gate shut on the poster + Hostinger) found the **app-level operator docs**: the backend README (Python 3.13+ vs the 3.12 pin, schema v1.2.4 vs the live v1.2.65, 130 vs the live 61 NUMERIC columns, a dead pytest path, `make migrate` presented as runnable, a nonexistent endpoint row), the TESTING guide (wrong DB name, "migrations applied", Test Count 51), and the web STARTUP_GUIDE/README pair (foreign paths, dead npm scripts, reserved flags, create-next-app boilerplate). Closed TDD-first with the standing gate `test_apptier_doc_truth_p214.py` (RED 13F → GREEN 13/13), pinning the family to the pyproject, schema header, DB census, live URL resolver, Makefile, settings, package.json and manifest.

**Matrix all green:** pytest **3764/3764** (zero existing tests moved) · vitest 1314/1314 · e2e:full 86/86 — mobile-nav family inside, **no TailwindCSS v4 bug** · mypy pins hold (0/0 + 3441/3441) · ruff ×3 clean · rls_smoke 17/17 · corpus gate 4/4 (badge 5151 → 5164) · pip-audit/npm-audit 0/0 · live proofs (login + read-posture + the corrected route) · screenshots 2373–2380 (drawer pair verified differing).

**Environment survived intact** (PG 17, Redis, backend, web, venv on Django 6.0.11); all four audit reports re-validated (code rows closed; dev-posture ignored per your standing instruction).

Deliverables: [P214 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P214.md) · [session_428.md](/home/z/my-project/ledgersg/docs/session_428.md) · [CHANGELOG 3.99.47](/home/z/my-project/ledgersg/CHANGELOG.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · [API guide 3.99.21](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · [backend README](/home/z/my-project/ledgersg/apps/backend/README.md) · [TESTING guide](/home/z/my-project/ledgersg/apps/backend/TESTING.md).

Forward register: the stale-surface sweep now has three gate families; new unpinned surfaces stay a manual per-session row; the docker z-sandbox mirror needs only an image rebuild at your next refresh.
