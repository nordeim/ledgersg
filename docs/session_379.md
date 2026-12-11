我从上一会话的交接点继续（上一会话因工具基础设施失效中断；本次会话为全新沙箱）。首先检查工作区状态。
`git status` 显示大量未跟踪的 `pg/data/` 噪音且 HEAD 停在一个 "Initial commit" —— git toplevel 实际是 `/home/z/my-project`（种子仓库），`ledgersg/` 目录为空。这是一次 FULL-WIPE 循环回收：仓库检出、venv、node_modules、Redis 构建全部丢失，仅 `pg/`（集群数据 + deb 缓存 + 解出的 root）存活。
按任务规范恢复：先给种子仓库加 origin 并 fetch，把种子仓库 reset 回它自己的 initial commit（恢复种子跟踪的运行时文件），然后把仓库重新 clone 进空的 `ledgersg/` 目录。
重克隆完成，HEAD 在 `16c35dbe`（P183 + session_378 的属主日志提交），工作树干净。
按 SKILL 文档 §1 巡检存活层：PG 二进制在、Redis 构建没了、chromium 缓存是旧的 1200（应为 1208）、venv 与 node_modules 没了。三条腿（venv / web+chromium / Redis 源码构建）以 daemonize.py 并行守护运行，各自写 /tmp/env-*.log。
运行 setup_pg_z.sh 启动 PG —— 失败：`FATAL: could not open directory "pg_notify"`（P39 部分存活形态：空的 housekeeping 子目录被回收丢弃）。文档给的旧办法是抹掉 pg/data 重 initdb —— 那会清掉两个数据库。本会话的更优解：mkdir -p 补回全部缺失子目录后直接 pg_ctl 启动，集群自愈，两个数据库完整保留。
验证数据库：ledgersg_dev 与 test_ledgersg_dev 都在，box13 双列（P183 rung）在位，129 条 policy —— 集群处于 v1.2.49。Redis PONG。三条腿先后完成（VENV_LEG_OK / WEB_LEG_OK / REDIS_LEG_OK）。
后端起服：.env 从 .env.example 生成（仅 DB_HOST 改 127.0.0.1），migrate，daemonize 起服 :8000 —— demo 登录直接 200（substrate 幸存，无需重建）。Web :3000 起服 307。至此交接摘要里未验证的两项探测（Redis PONG + v1.2.49）全部补完。
按规定的基线复核批：静态门（docs-index/parity/corpus/census/runbook 24 行 + Docker 家族 84 行）全绿；health 自测为设计内 SKIP（本沙箱无 docker 守护进程）；mobile-nav 裁决 17/17 —— 无 TailwindCSS v4 bug；全量 pytest 基线 3094/3094（85 秒，重建栈上的就绪门）。
寄存器头复核：M-01 在源码级确认 —— 两个 MFA 审计辅助函数 blanket-swallow 全部异常（mfa_service.py:124 / webauthn_service.py:101），四个生命周期发射点（:391/:430/:331/:810）都骑在这个吞异常上；P126 的 critical=True 机制早在 audit_event_log.py 里，membership_service 是现成范本；P126 测试 test_emit_fail_closed_p126.py 是测试形先例。
撰写并保存 P184 整改计划 docs/REMEDIATION_PLAN_2026-12-11_P184.md（按创建日命名；分类纪要先于代码）：四个状态变更词 critical+atomic，LOGIN/MFA_STEP_UP 观测行保持 fail-open（残余可用性纪要）。
TDD RED：写 test_mfa_emit_criticality_p184.py（12 行：4 分类 + 4 回滚 + 2 fail-open 钉 + 2 happy）。首跑 10 败 —— 其中 2 败是 fail-open 钉忘了 django_db 标记（_user 会碰库），补上后 RED 证据干净落定：**8 败 / 4 过**（分类行缺 critical kwarg；回滚行 DID NOT RAISE —— 吞掉即未审计提交）。
Leg A：两个辅助函数加 `critical: bool = False` —— critical 腿不做吞异常（emit 自身的重抛直达调用方的 atomic 块），默认腿保持原样吞掉。
Leg B：四个生命周期方法 —— confirm_enrollment 的变更尾段（确认戳 + 8 码铸造 + 会话吊销 + 发射）包进一个 atomic（错误码计数留在块外，锁账本必须从类型化拒绝中幸存）；deactivate 的吊销集 + 发射一个块；finish_registration 的发射移进既有 atomic 块内（预 P184 形态发射在块外，失败会留下未审计的已植入凭据）；remove_credential 的吊销 + 发射一个块。补上模块级 transaction 导入。
GREEN：模块 12/12；全量 pytest **3106**（3094 + 12）。第二次实测 3106/3106。
门证明矩阵：ruff ×3 绿 · mypy ratchet 0/0 · tsc 0 / eslint 0E（3 个既有警告）· rls_smoke 13/13（按 §7a 起 :8001 app-role 服务跑完即关）· env sweep 零漂移 · vitest **1234/1234**（先停 web dev server 防 OOM，跑完重启）· mobile-nav 变更后 17/17（裁决 #156）· e2e:full **86/86**（先 truncate backend.log）。
语料库升级：写 scripts/bump_status_corpus_p184.py（backend 3094→3106，web/e2e 不动，badge 4414→4426），跑过 9 个状态面。corpus 门一度红 —— README 里还有一处 expected-output 注释行带着 3094，改到 P184/3106 后全部回绿。
文档批次：CHANGELOG 3.99.17 · DEPLOYMENT §16 P184 行 + §7 期望行 · API 指南版本保持 3.98.0 + P184 无契约变更附录 · 沙箱 SKILL 新增 §8a-quattuordecies（本会话的全擦重建实录：种子 git-init 陷阱、housekeeping 目录补建保库、陈旧 1200 chromium、三条并行守护腿）· 海报计数由 bump 脚本对齐。
截图：`node scripts/capture-screenshots-session.js 379` —— 脚本按会话号推导槽位，落到 **2136–2143**（640 + (379−192)×8；2128–2135 是 session 378 未用的空位）。8/8 像素校验通过；计划/CHANGELOG/DEPLOYMENT 里的槽位引用同步修正为 2136–2143。
worklog 顶部新增 Session 379 / P184 条目；本 session_379.md 记录如上。计划的 TODO 复选框全部勾选；最终门复核后提交并推送。

## 会话 379 / P184 — MFA 生命周期审计关键性（M-01，登记表头）

**任务链执行：** 全擦循环回收后重建（种子 git 陷阱解除 + 重克隆到 `16c35dbe` + 三腿并行重建 + PG 部分存活修复）；规定的复核批全绿（静态门、mobile-nav 17/17、基线 3094）；M-01 源码级确认。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P184.md`，分类纪要先行）：** 四个状态变更发射词 —— MFA_ENABLED / MFA_DISABLED / MFA_PASSKEY_ADDED / MFA_PASSKEY_REMOVED —— 全部 `critical=True`（P126 机制），且各自生命周期方法把变更尾段包进一个 `transaction.atomic()`（P126 membership 范本，自足化）；LOGIN / MFA_STEP_UP 观测词保持 fail-open（审计自身的残余可用性臂，书面纪要）。无 schema rung、无 API 契约变更（v1.2.49 + 3.98.0 原样，census 39/129/34 原样）。TDD：p184 模块 12 行，RED 8/4 起步，GREEN 12/12。

**验证：** pytest **3106/3106 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #156，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2136–2143）· env 扫描零漂移 · 语料库徽章 4426。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** M-02+M-03（轮换/reseal runbook + 仪式序列化），其后 M-05 提醒发件箱、M-07 有界语料读取、M-08 F8 留存资产表。
