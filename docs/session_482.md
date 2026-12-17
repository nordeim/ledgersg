The working tree is clean and the previous session's work (P236 remediation + session_479 wave) is committed locally. Let me check the sync state with the remote and whether `session_480.md` exists.
Local is behind by one commit — `4c4373f9` ("update session log"), which likely adds `docs/session_480.md`. All previous P236 work is already on origin. Let me pull and review the new session log.
Pull 成功 — `docs/session_480.md` 是来自所有者的新文件。让我阅读它以了解本次会话的期望。
`session_480.md` 记录了上一次延续的完整状态确认阶段（commit `4160edc7`，已推送）。任务链已针对已完成的 P236 树重新发起，因此本次会话的工作是：刷新（已完成）、根据代码库 meticulous review（仔细审查）所有文档、验证环境 + 完整测试矩阵，修复发现的任何偏差，然后进行 worklog + session log + commit + push。让我来制定计划。
现在让我检查环境状态并验证关键的文档状态行。
Backend and web are alive. `pg_isready`/`redis-cli` just aren't on PATH — let me locate the rootless installs per the setup scripts.
Full environment is alive (PG 17 rootless, Redis, Django runserver, Next dev). Now the document review — let me check the key status rows across the core docs.
All doc status rows are aligned (3.99.69 / v1.2.77 / 4142 / 1316 / 5544 / v2.16.0 / census 42/141). Now let me validate the live DBs — schema version, census, and the v1.2.77 rung probes.
Let me first check the repo's own canonical probe conventions in `check_docker_health.py` so I reuse exact queries rather than inventing my own.
现在，让我使用代码仓库中确切的探测 SQL，针对 bare-metal 数据库重写探测脚本。
让我简化一下——直接解析 .env，而不是使用 Django settings。
Census 探针在裸机（56/44）上读取到的结果与容器环境（42）中的不同——这是 `information_schema.tables` 的可见性造成的影响。前一次会话使用了“p186 规范查询”。让我找一下。
找到了 —— 标准的实时普查（live census）排除了 Django 框架表（`django_%`、`auth_%`、`token_blacklist_%`），它们仅存在于裸机数据库（bare-metal DBs）中。我的探测是误报（与上一次会话的模式相同）。正在修复：
所有 GREEN 在两个 bare-metal DBs 上。现在进行验证矩阵。让我检查一下标准调用约定。
已找到规范脚本。正在启动矩阵 — 首先在后台运行 pytest，同时运行 web 门控。
vitest 1316/1316 (161 files), tsc 0, eslint 0。现在进行后端静态门控检查。
mypy 产品 0/0 + 测试 ratchet 3432/3432 — 均已通过。让我检查一下 pytest 的进度。
在 pytest 运行完成的同时（63%），让我验证一下交付物。首先进行 `.env.example` 扫描。
Env 扫描零偏差。接下来处理 Docker 系列 —— 后端容器化 + z-sandbox 镜像。
在 pytest 运行完成的同时，我来准备 `rls_smoke`——检查其约定。
The `ledgersg_app` password convention is `CHANGE_ME_IN_PRODUCTION` (per DEPLOYMENT.md). While pytest finishes (78%), let me run the Docker health self-test.
Self-test PASS. Checking pytest:
**pytest 4142/4142 (524s, zero fail/err/skip)** —— 匹配到引脚。现在以 `ledgersg_app` 身份进行 rls_smoke。
Credentials verified, non-superuser. Starting the :8001 app-role server:
verify-email 步骤未能找到 token。让我检查一下 smoke 的 token 解析和服务器日志。
:8001 端口已被占用 —— 我刚才启动的服务器启动失败；健康状态 200 来自一个原有的服务器。让我检查一下：
已经有一个来自上一次会话的 `ledgersg_app` `:8001` 服务器在运行，且将日志写入了 `/home/z/my-project/logs/rls_server.log`。正在针对该服务器重新运行 smoke 测试：
**rls_smoke 17/17 GREEN (作为 :8001 上的 ledgersg_app)**。现在进行最后一项矩阵内容——e2e:full。
在 e2e 运行的同时（约 6 分钟），让我抽查一下源码中的 P236 修复。
所有 P236 修复与源码已比对确认完毕。正在检查 `vitest`/`playwright` 的配置以及 `e2e` 进度：
The backgrounded e2e died silently (the known shape from session 480). Running in foreground:
**e2e:full 86/86 (6.5m)**。让我确认一下该运行中 mobile-nav (Tailwind v4) 系列的情况：
两次连续的 e2e:full 运行 86/86 通过（每个内部包含 17/17 的 mobile-nav —— 实时验证，无 Tailwind v4 bug）。完整矩阵呈 GREEN（通过）。现在对任何残留偏差进行最终扫描：
README 的第 130 行是 P235 时代的历史记录块（是有意保留的时代印记，并非偏差）。Manifest 与所有计数均已对齐。让我对代码树进行最后的清理检查，并再次验证一次在线健康状态。
所有验证已通过，代码树无变更。现在开始编写会话日志和工作日志。让我检查一下 `session_479.md` 的格式约定：
我已经掌握了完整的情况。让我来撰写本节课的日志——`docs/session_481.md`：
Now the worklog entry — prepending Session 481:
Worklog 已更新。现在进行提交并推送。让我查看一下变更集和 SSH wrapper 的 runbook：
现在让我进行提交。首先是提交信息——遵循该仓库的规范（详细的、叙事性的提交信息）：
No `ssh` binary — need the paramiko shim (runbook Appendix A). Let me check if it survives from the previous session:
上一次会话的 shim 在 `/home/z/bin/ssh` 中保留了下来。让我验证它是否正常工作，然后提交：
Shim 正常工作。现在提交：
已创建 Commit `d4cbb5ad`。现在通过 SSH wrapper 进行推送 —— 在仓库外部部署操作员密钥：
Key parses (ed25519). Dry-run first:
Dry-run GREEN. Real push:
Push verified — remote main at `d4cbb5ad` == local HEAD. Shredding the operator key per the runbook:
The full chain is complete — everything green, zero drift, committed and pushed.

**What I found on refresh:** `git pull` brought one new commit (`4c4373f9`, the previous continuation's `session_480.md` log). All prior P236 work was already complete and pushed; every documented status row matched the codebase (badge 5544, schema v1.2.77, census 42/141, orchestrator v2.16.0).

**Verification re-run on the pulled tree (all green):** pytest **4142/4142** · vitest **1316/1316** · tsc/eslint/ruff ×3/mypy 0 · tests-ratchet **3432/3432** · rls_smoke **17/17** on the inherited :8001 app-role server · e2e:full **86/86 — twice, consecutive** (mobile-nav proof inside both runs — the 29th and 30th consecutive live proofs, **no TailwindCSS v4 bug**) · both live DBs probed (census 42/141, all three v1.2.77 trigger bodies, statutory REVOKEs) · `.env.example` sweep zero-drift · Docker health self-test PASS. One false alarm (census 56/44) resolved at the canonical p137 query — the bare-metal pair carries Django framework tables the container pair never loads.

**Zero drift found** — no code changes needed; the one candidate (README:130) is era-stamped P235 history, by design.

**Delivered:** [session_481.md](/home/z/my-project/ledgersg/docs/session_481.md) + worklog entry; commit `d4cbb5ad` on **main**, pushed via the SSH wrapper (remote verified: `refs/heads/main @ d4cbb5ad == local HEAD`), operator key shredded. No new branch. The registered items (M04–M07, W11) remain for future waves — say the word if you want one next.
