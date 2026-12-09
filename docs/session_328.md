我将开始 P159 循环。先重新锚定工作区：仓库在（fresh clone 自 e4a459d0），远端 HEAD 即 P158。
session_327.md 确认 P158 已完成推送；其结尾的下一步建议即 P159 范围：L-10 ATOMIC_REQUESTS 规则文档化+lint、I-01 PAD 指标漂移、I-02 根目录归档迁移、audit 2 的 L-04 passkey RP 生产门。
环境为 FULL-WIPE 形态：PG 二进制/数据、Redis、venv、node_modules 全部需要重建。读取 sandbox skill 后，四条并行 leg 启动（setup_pg_z.sh + Redis 7.2.5 源码构建 + venv + web/chromium-1208）。
PG 就绪后建角色+双库+加载 v1.2.43 schema（census 39/129 双库验证）+ app-role 密码 + grants + .env 文件。
后端 daemon 启动（401 新库预期）→ substrate 引导 → compactor 规范化 → web dev server 起动（307）。
基线门禁逐项复现：pytest 2847 首跑全绿 · vitest 1070/1070 · tsc/eslint/ruff 0 · mypy 486 归一化类（§8a-quater 基准，清缓存复测恰好）· mobile-nav 17/17（裁定 #118：无 TailwindCSS v4 bug）· translate PASS（冷编译假象，预热后过）· env sweep 零漂移。基线与 P158 corpus 完全一致——无漂移。
侦察验证五条腿（逐条源码验证）：L-10 的 commit 规则真实存在但未文档化+未 lint；I-01 的两处 PAD 漂移（AGENTS.md Key Metrics 2,753 vs PAD 4,003 vs Test Breakdown 2,026）；I-02 的 100 根目录 md 文件（8 个测试引用、90 个无引用归档候选）；audit 2 L-04 的 RP 默认值与五个已注册 check（E095-E098 无一断言 RP 对）；L-09 的 P145 套件缺并发提交 pin。
写 P159 计划文档（沿用 P158 结构），逐腿 TDD RED-first 执行。
Leg A RED（9 败）→ GREEN：规则文档入 PAD §2（双副本）+ DEPLOYMENT §12.7；lint 脚本（AST 走查：depth-0 写+typed raise 为 finding，# atomic-commit-intent: 为逃生舱）；七处 lockout 位点加标记。
Leg B RED（9 败）→ GREEN：双 PAD 副本的 Key Metrics/Test Breakdown/Engine（PG 17）/relations（39）/Security 行全部对齐 manifest，加日期戳正块（历史注记而非改写）。
Leg C RED（6 败）→ GREEN：git mv 90 文件入 docs/archive/ + 策略 README + 白名单 census 门。
Leg D RED（8 败+1 绿）→ GREEN：production.py 注册 E099 check（localhost RP id / localhost-or-http origin / 分裂对三类拒绝；真实对干净启动；dev/test 不注册）。
Leg E：P145 套件加 3 行并发 pin（rowcount 不对称即 single-use 证明 + loser 不落密码 + 源注释 pin）。
全量回归 2883 首跑全绿（2847+36）。ruff 0（修 6 处机械问题）。mypy 棘轮 486 恰好保持（零新增类）。
语料库更新（P84 算法）：manifest 2883/1070/86 + badge 4039，六面同步更新，p84 门 4/4。
Docker 批 71/71（未触碰 Docker 文件；p110/p141/p154 保持）。env sweep 零漂移。
文档批次：CHANGELOG 3.92.0、DEPLOYMENT §16 P159 行、worklog 置顶、本 session 文档。
