我将从上次中断的地方继续。首先，让我检查本地工作空间和仓库的当前状态。
我将开始 P97 周期。首先，读取上传的说明并验证工作空间/远程状态：
远程仓库有新进展（`cad0cd0a`）。正在拉取并检查：
`session_213.md` 是 P96 完成日志（用户提交）。正在阅读：
The P96 cycle is confirmed complete (`session_213.md` = the user-committed log). This prompt is now the **P97 sprint**. Starting the environment restart + baselines in one batched call:
服务器已启动。正在检查基准测试 + 并行审核 P97 登记项：
The AP settings are **per-org fields** (the SSRF surface is tenant-configurable). Relaunching pytest correctly + reading the transmission path:
The A15/H-02 surface is now fully mapped (per-org tenant-configurable URL + plaintext key). Final audit batch — the import service, CSP mode, and crypto availability:
Key facts: CSP is report-only (`CONTENT_SECURITY_POLICY = None`), `cryptography` is NOT installed, and my backgrounded baselines were reaped (the repo's own P87 lesson — never bare `&`). Relaunching properly + writing the plan:
Baselines running. Writing the P97 plan while they run:
T1 — the format sweep (its own commit). Running the sweep + the neutrality proof:
T1 sweep is behavior-neutral (1496 pass, format-check green). Committing it separately, then T2:
The API write path never touches the key/URL (operator-set fields) — T2 becomes the egress allow-list + ORM-level envelope. Checking the test fixtures + installing the crypto dependency:
`cryptography` installed. Reading the three T2/T3/T4 seams in one batch:
现有去重使用 `(account, date, amount, description)` 并静默跳过——审计的 key (reference) 和报告都缺失了。现在正在编写所有三个 RED 文件：
T2 集合错误正是它的 RED（缺失缝合）。正在证明 T3/T4 为 RED：
All RED proven. GREEN — the crypto envelope module first:
All seams mapped. The GREEN batch — settings, model seal, factory, pin, .env.example:
测试字符串长度为 31 字节，而非 32。正在修复：
现在处理 T3 的去重与报告，以及 T4 的生产环境 CSP。正在阅读剩余的 import_csv 区域：
**All 15 P97 tests GREEN.** The full-suite regression run + gates:
mypy flat at 595 (the stash baseline), format-check green. Full suite run 2 + server restarts:
The compound command raced. Redoing the probes cleanly:
rls_smoke **13/13** ✓. Launching e2e:full in the background + the corpus manifest move:
Corpus gate 4/4。现在是 P97 文档批次：
截图 800-807 已验证。现在是 API 指南 3.31.0 + 补充说明：
**e2e:full: 63/63** — every gate green. The final commit + push:
P97 冲刺周期已**完成**：已在 `main` 分支提交为 `0674bcbd`，已通过 SSH 包装器推送至 `git@github.com:nordeim/ledgersg.git`，并验证了远程引用与本地 HEAD 字节一致（无密钥 HTTPS 检查）。操作员密钥在推送后被销毁。

## 已完成的工作（P97 冲刺，会话 213/214）

**环境 + 基准** — 幸存环境重启（PG 17, Redis，两个开发服务器），执行 `git pull --ff-only`（远程唯一的中间更改是用户的 `docs/session_213.md` 日志），然后在进行任何更改之前重现基准：pytest **1496** · vitest **845/845**。

**审计 + 计划** — 在代码中重新验证了剩余的登记项（[P97 计划](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-05_P97.md)），然后 TDD RED 优先（10 RED → GREEN，**3 个文件中的 15 个新测试**）：

- **登记的 `ruff format` 清理**（其自身的提交 `b0314e10`） — 220 个文件，行长度为 100；`make format-check` **213 → 0**；完整套件在清理后的树上重新运行为通过，证明行为中性（根据登记规则，绝不与语义工作混合）。
- **AP 密钥信封（A15/H-02）** — `access_point_api_key` 在每次写入时通过 `common/ap_crypto.py` Fernet 信封（带 `enc:` 前缀，遗留明文透传，类型化的轮换密钥失败关闭错误）进行密封，并在出口时刻解封；`AP_ENCRYPTION_KEY` 为环境驱动；`cryptography==51.0.1` 被合并到 pins 中 — 无死依赖关卡 RED 优先捕获了未映射的 pin，现在该 convention map 已包含它。
- **AP URL 允许列表** — 如果存储了错误或恶意的 URL，适配器构造将拒绝该 URL（`AP_URL_ALLOWLIST`，默认为两个已记录的 Storecove 主机；空列表 = 拒绝所有）。
- **CSV 导入去重（H-03 余项）** — 行标识为 `(account, date, amount, reference)`，并带有针对无引用导出的描述回退；每个跳过的重复项都在响应信封中报告（`duplicates[]`），绝不静默吸收。
- **CSP 强制切换（A20）** — 生产环境强制执行 base 发布的仅报告指令集。

**最终关卡，全部通过** — pytest **1511P/0F/0S ×2** (1496+15) · vitest 845 · e2e:full **63/63** · `ruff check .` 在整个树范围内为 0 · `make format-check` **0** · mypy ratchet **595 平稳**（stash 基准） · env sweep 零漂移（记录了两个新密钥） · mobile-nav **17/17** + 翻译（连续第 35 个冲刺，无 TailwindCSS v4 bug） · rls_smoke **13/13** · 语料库清单 **1496 → 1511，徽章 2404 → 2419**，所有六个表面已移动 · 截图 **800-807** 像素验证。

**文档** — [P97 报告](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-05_P97_REPORT.md), [session_214](/home/z/my-project/ledgersg/docs/session_214.md), 工作日志，API 指南 3.31.0 + 附录，README/AGENTS/CLAUDE/PAD/海报/部署 §16 均已对齐；`.env.example` 延伸了两个新密钥。沙箱技能不需要编辑 — 本冲刺的环境路径与记录的路径没有变化。

**如实登记待办** — M-02/M-04 黄金测试批次（下一个冲刺的自然范围），A11 (F5 盒子 16–21)，A14 (账户安全)，A18，M-03，M-06/07/08，L-04，F-13，SECURITY DEFINER 读取函数，以及实时 Docker 构建/启动证明（此沙箱中没有守护进程）。
