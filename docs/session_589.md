我将开始 P291 波次迭代（前序基线：P290 已于 session 586 交付）。先建立任务清单，然后刷新工作区。
**Step 2: 刷新工作区**
工作区在 P290（`ea3d5c60`，session 586）。执行 git pull 获取最新（session 587 之后的更新）：
已更新至 `2e00c07c`（新增 `docs/session_587.md`）。P290（session 586）已交付，本次波次为 **P291**。

**Step 3+4: 审阅核心文档与会话记录**
session_586/587 已读：P290 交付于 `ea3d5c60`（backend 4960 / vitest 1389 / e2e 86 / badge 6435 / v1.2.99 / census 48/158 / 第 55 次移动端导航证明）。本波次为 **P291**——对 P290 变更集的常规自审计 + 检查新审计报告。

继续读 P290 计划与完成报告：
无新审计报告（基线仍为 2026-12-21 六份，AUDIT_INDEX 66 条稳定）。P291 输入 = 对 **P290 变更集**（`ea3d5c60`）的常规自审计。

查看 P290 变更集范围与计划惯例：
P290 变更集核心代码：`retention_service.py`(+215)、`retention_purge_admin.py`(+41)、`auth_service.py`(+8)、`apply_p288_rung.py`(+100)、`check_docker_health.py`(+48)、新测试 `test_reads_own_honesty_p290.py`(704 行)。这就是 P291 自审计范围。

**Step 5: 环境状态检查**
全部 4 服务存活（PG 17 :5432 / Redis :6379 / backend :8000 / web :3000）。验证基线状态（rung / census / backend health）：
基线验证通过：双库 v1.2.99 · census 47r+1v=48 / 158 policies · backend healthy。核心文档 P290 re-pin 一致性快查：
全部文档 P290 一致。现在执行例行 pre-wave 仪式——**第 56 次移动端导航证明**：
17/17 静态探针通过。现在做 live drawer contract（需要 API 注册→确认→登录链）：
复用探针做第 56 次证明。先确认 backend 日志位置（邮件 token 提取需要）：
backend 活着且写 /tmp/backend.log。运行第 56 次 live drawer contract 探针：
**第 56 次连续 mobile-nav 无 Tailwind-v4-bug 证明：17/17 + live drawer contract PASS**（9 链接，transition 正确）。

现在进入 P291 核心：对 P290 变更集的常规自审计。导出 P290 代码 diff 供审计：
启动 fresh-eyes 子代理审计（双轨审计第一轨），同时我亲自读变更面：
子代理超时。拆小范围重试（先审 retention_service 核心，并行我自己读其他面）：
第一轨审计完成：**0 Critical, 0 High, 1 Low（F-1 边界竞态）, 5 Info**。P290 核心修复全部审计无恙。继续第二轨——其余变更文件（rung 脚本 / docker health / auth / 新测试文件）：
双轨子代理审计完成。合并结果：**0 Critical, 0 High, 1 Medium (G-1), 4 Low (F-1, G-2, G-3, G-4), 11 Info**。

现在执行个人源验证（惯例：规划前亲自验证每项 High/Medium/Low）：
G-1/G-2 已个人验证属实。继续验证 F-1 与 G-3/G-4：
F-1/G-3/G-4 全部个人验证属实。快速核对 G-9（logout 接缝）与其余 Info 项：
G-2 家族混淆在 stamper 中同样存在（:124-126 同一探针失败→误报 damaged volume）。所有可行动发现已验证。再读 resumable arm 全貌（评估子代理 1 的 pre-existing 相邻注记是否纳入 Wave B）：
resumable arm 全貌清楚了——确认相邻注记属实（errors-arm 弃权形状下 debris 走查仍命名“reclaim by hand”，同报告自相矛盾，属于 F-1 同类）。查看 auth logout 接缝与 rung/stamper 测试位置：
G-9 验证完毕。看 d3b 的测试技法（为 stamper 新测试镜像同一惯例）：
看 p290 测试文件头部（导入/fixture/运行惯例）与 retention 测试的 helper：
测试惯例清楚。检查 check_docker_health.py 在 pytest 套件中的角色（Wave E 测试落点）：
check_docker_health.py 是独立脚本（无 test_ 函数，pytest 不收集）——Wave E 测试用 importlib 导入函数。读 G-6 与 F-5 的 copy 区域：
所有输入齐备。快速验证 G-1 的家族范围（哪些脚本直接调用 stamper）：
G-1 家族范围确认：10+ 个 apply 脚本直接导入 stamper + 独立 main()，typed guard 只在 apply_p288_rung.py。所有验证完成，现在写 P291 计划：
计划已存。现在 TDD 执行——先研究 time 导入结构与现有 fixture，然后写 RED 矩阵：
本地 time 导入确认（monkeypatch `time.time` 全局即可）。研究 p290 测试的 arm fixture 技法：
测试惯例完备。看命令的 verify 输出区域（IN-FLIGHT/DEBRIS 打印格式，为输出级 pin 设计）：
报告是 dict。快速确认 stamper 的 gate 函数名与签名（a1 测试调用需要）：
读 walk 的 manifest 行解析区域（b3 需要伪造 anchor-less 行）：
看 anchor-less 形状的既有测试技法（b3 复用）与 AuditEventLog 字段：
看 d4a 完整实现（c3 登出栅栏测试镜像其技法）：
所有技法确认。检查 stamper 的导入（测试加载需要）：
纯 stdlib，可安全加载。写 P291 RED 矩阵：
运行 RED 矩阵（预期 12 RED + 5 控制组 GREEN）：
修复 e1 的 bytes 字面量（非 ASCII 字符）：
15 失败 / 3 通过——比预期多了 d4 与 e3 两个控制组失败。逐个检查意外失败：
两个测试基建问题：(1) stamper 的 damaged copy 是小写（d3/d4 断言需大小写不敏感）；(2) dataclass 模块加载需注册 sys.modules。修复：
统一 d1 的大小写不敏感断言后重跑：
**RED 矩阵达成：13 RED + 5 控制组 GREEN**——与计划完全一致。现在逐波 GREEN 实现。先看 `_version_tuple` 以设计 per-row 检测：
实现 Wave A（stamper typed exit + 双出口 per-row 命名）：
Wave A 完成。实现 Wave B（spoken_for 集合——一份报告一个裁决）：
应用剩余 Wave B 编辑 + Wave C 的 C1（reached_link 判别器）：
现在 debris 走查的 skip 与 B3 docstring：
补齐 in_flight 字段 docstring（F-4 unstat-able bin）与 C2 登出栅栏：
C2——登出栅栏对齐：
Wave D——两文件的探针失败分支拆分：
误删了一行注释，恢复它：
插入 stamper 的探针失败分支：
Wave E——health probe 的 path 参数、全文件读取、UnicodeDecodeError 与 copy 修正：
F-5——dry-run NOTICE 与注释精确化：
全部生产编辑完成。运行 P291 矩阵验证 GREEN：
e5 是 source-pin 跨字符串拼接行的匹配问题——改为行为 pin（实际运行 dry-run 断言输出），更强：
**18/18 GREEN**。回归扫描受影响的测试族（retention p287-p290 + auth + rung 脚本族）：
437 通过。跑 lint 门禁（ruff ×3 + mypy）：
修复测试文件导入排序：
修正 `_psql_fake` 类型标注，并查 Makefile 的 mypy 规范命令：
产品 ratchet 通过。修 `_psql_fake` 标注后重跑 tests ratchet：
两个 mypy ratchet 都通过。确认矩阵仍绿，然后启动全量后端套件（后台）并行做文档工作：
后台套件运行中。并行跑 web 门禁（vitest + tsc + eslint）：
测试运行中。验证 vitest/playwright 配置（例行维护项）：
配置完好。写 p291 截图脚本（5 张 + drawer 探针内嵌，PIL 验证）：
p291-reports.png 与 login 同字节数——需验证是否真的不同（上波教训）：
reports 截图与 login 字节一致——捕获失败。排查并重拍：
这是已知 flake（P289 会话也重拍过 reports）。看 p289 的重拍脚本手法：
真实路由是 `/reports`（重定向到 login 不抛错所以 catch 未触发）。直接用正确路由重拍：
直接路由仍重定向——检查 p289/p290 当时实际拍到的 reports 是什么：
p289/p290 都拍到了真实的 reports——现在会话不跨全页加载。查会话持久化机制：
刷新流程可能被后台全量套件的负载拖超时。查套件进度，等它完成再重拍：
套件 55%。等待期间做 .env.example 漂移检查（Step 12）：
env 门禁绿（无漂移）。套件完成前先准备 CHANGELOG。查看现有结构：
查看套件进度：
套件进行中。执行 Docker 家族例行维护验证（Steps 14-15）：
Docker 家族验证完毕（四文件语法/摘要固定/census 一致；docker/ 待计数落地后 re-pin）。查套件进度：
套件完成：**3 failed + 4975 passed = 4978**（预期：3 个 corpus-pin 类滞后项，re-pin 步骤处理）。确认失败明细：
3 失败全为已知 corpus-pin 类（poster 面）。**4978 确认（4960+18）**。重启 backend（P291 代码）并检查 web 门禁：
web 门禁日志为空——前台重跑：
web 三门禁绿（1389/0/0）。backend 已重启——重拍 reports 截图：
仍重定向——负载理论不成立。手动测试 refresh 端点定位根因：
refresh 端点路径不对。查前端实际调用的 refresh 路径：
真实端点是 `/api/v1/auth/refresh/`。手动复测该链路：
API 链路正常。用浏览器网络日志定位 /reports 加载时的实际失败：
关键发现：API 调用走 `localhost:8000` 而页面在 `127.0.0.1:3000`——跨站 cookie 问题。查 p289 重拍脚本的 WEB 常量与 cookie SameSite 设置：
设计意图是 `localhost:3000 → localhost:8000`（同站）。我的脚本用 `127.0.0.1:3000` 造成跨站。看 p289 重拍脚本全文找差异：
p289 重拍脚本与我的一致却成功过。直接看 p289/p290 的 reports 截图内容到底是什么：
测试设计预期的同站链路（localhost:3000）：
**根因确认并修复**：`127.0.0.1:3000` 与 `localhost:8000` 是跨站（cookie SameSite=Lax 被拒存）——冷加载刷新链路无会话证据→重定向。用设计预期的 `localhost:3000` 同站链路后 reports 页正常、截图唯一。整套统一用 localhost 原点重拍（消除混合原点记录）：
全套 5 张完成（哈希全唯一、非空白、drawer PASS）。运行规范 e2e 全量 runner（backend 已带 P291 代码重启）：
**e2e 86/86 PASSED（POST-CHANGE）**。所有测量门禁完成。现在 corpus re-pin——先看 3 个滞后 pin 测试的断言面：
Pin 测试从 docs/ 自动推导最新计划（P291 已存在）——现在更新海报 8 个面。定位：
Poster 干净。更新 status_manifest.json：
CHANGELOG 3.113.0 条目：
CHANGELOG 完成。全面扫描 corpus 面的 P290 引用并逐面更新：
批量替换完成。逐文件审查剩余 P290 叙述面（历史引用保留，"latest" 面需更新）：
README 需要前置 P291 milestone 块。看结构：
我的批量替换误改了 P290 历史里程碑块自身的 gate 数字（应保留 4960/6435）。修复历史记录并前置 P291 块：
P290 里程碑标题被吞掉了——恢复它：
README 完成。检查其余文件的历史 gate 行是否被误改，并处理各自的 milestone/status 面：
修正 AGENTS/PAD 的 "At P290" 标签与 CLAUDE 的里程碑行：
修复 CLAUDE P290 历史块被误改的 plan 链接 + AGENTS/PAD 标签：
继续：ledgersg_SKILL 版本、TESTING/DEPLOYMENT/API guide/docker/hostinger 的剩余面：
docker/ 家族的深度面（z-summary 上游行 + runner 标签 + SKILL 目标句）：
修复 z-summary 历史行 + 前置 P291 上游行 + SKILL 目标句：
DEPLOYMENT / API guide / TESTING / hostinger 检查：
DEPLOYMENT §7 前置 P291 行；API guide 查 addendum 位置：
API guide 更新——Last Updated 行 + 前置 P291 Addendum：
DEPLOYMENT §7 前置 P291 行并检查 §12：
§12 追加 P291 一致性句：
dev-sandbox SKILL 的 P291 会话注记（含新教训）：
前置 P291 会话注记（含 localhost 同站新教训）：
修正 header 计数行，然后运行 corpus-pin 门禁验证：
海报还有一处 stat-note 漏改（4,960 → 4,978）：
Corpus pins 全绿。运行全部 corpus 门禁族：
manifest 的 wave/session_log 字段需更新 + z-summary 需 session_588 指针。先更新 manifest：
更新 z-summary 的 session 指针段（line 84）：
**63/63 truth 门禁全绿**。写 session log 与完成报告：
worklog 条目——先看现有头部结构：
前置 P291 worklog 条目：
启动最终确定性全量套件（corpus re-pin 后）：
套件运行中。最终 stale-token 清扫（区分历史引用与活跃面）：
剩余 P290 引用均为历史性。凭据清扫：
CPU 被最终套件占满——先等套件：
最后一个滞后项：海报 META 标签的 badge 数。定位修复：
无凭据泄露。最终确定性重跑（海报 meta 修复后）以诚实获得 4978/4978：
**4978/4978 GREEN——确定性全量通过。** 所有门禁测量完毕。现在 commit + push：
已提交 `eabb24f3`。通过 SSH wrapper 推送：
**推送成功——远程 main 已验证于 `eabb24f3`。** 最终清理——彻底销毁部署密钥：
## P291 波次迭代：已完成

**已推送并验证**：远程 `main` = `eabb24f3`（P291, session 588）——推送后 fetch 验证远程 ref 一致，操作员密钥已彻底 shred 无残留，工作树干净。

**本次交付内容**（计划：[REMEDIATION_PLAN_2026-12-22_P291.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-22_P291.md)）——对 P290 变更集的常规双轨自审计发现 **1 Medium, 4 Low, 11 Info，零 Critical/High**，全部在源码逐行验证：

- **Wave A** —— 畸形版本行的 typed guard 只落在 apply_p288_rung.py，**共享 stamper**（每个 apply 脚本导入的唯一写者 + 独立 re-stamp）仍会裸崩 ValueError；镜像 guard 落地 stamper，双出口只命名违规行（不再倾倒整个 ledger）
- **Wave B** —— “一份报告一个裁决”：宽限期边界竞态（arm 在 T1 判 young、debris 走查在 T2 判 aged）曾让同一文件同时被指示“勿回收”与“手动回收”；新的 `spoken_for` 集合让 manifest arms 的既有裁决获胜，且 resumable arm 弃权形状（审计中断/无锚点）的唯一证据幸存者不再被同一报告邀请销毁
- **Wave C** —— emit 侧 ValidationError（未来漂移形状）回答 errors arm，绝不误报篡改；logout 栅栏对齐 `is not None`（int-0 sid 孪生写入围栏行）
- **Wave D** —— 探针失败不再被误报为“已验证的损坏卷”（apply gate + stamper 双门拆分分支，失败探针命名自己的 stderr）
- **Wave E** —— health probe 全文件读取（4096 字节上限消除）、UnicodeDecodeError fail-closed、copy 精确化

**本波运营发现（一劳永逸根因）**：截图/探针脚本必须经 `localhost:3000` 导航（cookie 同站链）——在 `127.0.0.1:3000` 下 SameSite=Lax 刷新 cookie 不会存储，保护路由冷加载会弹回 /login（p289/p290 重拍类问题的根因）。

**测量门禁全绿**：pytest **4978/4978**（确定性重跑）· vitest **1389/1389** · e2e **86/86** 变更后 · tsc/eslint/ruff ×3/mypy 双 ratchet 0 · schema **v1.2.99 保持** · census **48/158** · badge **6453** · **第 56 次**连续 mobile-nav 无 Tailwind-v4-bug 证明 · 5 张 PIL 验证截图（localhost 原点）· 完整 corpus re-pin（manifest、README、AGENTS/PAD/CLAUDE、SKILL 2.75.0、海报 9 面、双 docker 线、DEPLOYMENT §7/§12、API guide P291 Addendum、CHANGELOG 3.113.0、worklog）。

P290 登记册延续（S-L2、apply-rung 家族注释、unique-completes 约束仍登记；z-mirror 仍归所有者——无需应用任何 rung）。

**后续建议**：您推送的 session_589 转录日志将确认下一次迭代的基线；P292 的自审计输入即本波变更集（`eabb24f3`：retention_service 的 spoken_for 家族 + 双 rung 脚本 + health probe）；所有者的 z-mirror 重建可独立验证 4978 预期行数。
