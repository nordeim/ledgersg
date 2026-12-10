新周期开始 — prompt 现引用 `docs/session_343.md`（owner 在我推送的 P166 之上又提交了新记录），此周期为 **P167**。本周期还有一个新的固定要求：镜像的 base image 改为 **`postgres:17-trixie`**（compose + backend Dockerfile 都要用，带 owner 给定的 digest）。建立计划并刷新工作区：
Pull 带回了 `docs/session_343.md`（owner 在我推送的 P166 `63a9a6ac` 之上的新记录）— 本周期 **P167**。精读它：
`session_343.md` 是 owner 保存的 P166 记录副本 — 本周期 **P167**。转发寄存器的主行：**invoicing/views.py 32**（最大残余文件，专属冲刺）。本周期新固定要求：镜像的基座换成 **`postgres:17-trixie`**（owner 给定 digest），用于 compose + backend Dockerfile。环境存活检查 + 沙盒本身的 Trixie 实况验证：
**环境完全存活**（census 39/129）+ **沙盒实况确认**：Debian 13 (trixie) · Node **v24.23.0** · Python 3.12.16 — owner 的“镜像 Trixie 沙盒”要求与实测一致（注意：P166 的 web Dockerfile 用了 node:20，本周期应对齐沙盒真实的 Node 24）。启动基线 + 实测 P167 范围（invoicing/views 32 — 转发寄存器主行）：
**P167 范围诊断进行中** — 关键实况：`serializer.data`（many=True）运行时返回 `ReturnList`（list 子类），但 DRF stub 把静态类型钉成 `ReturnDict` — 这是 mypy 无法随 `many=True` 切换类的已知局限。查 page_envelope 调用点先例 + gst/peppol 残余 + Docker Hub 实时 digest 验证：
**先例确认**：journal/banking 的既有约定就是 `list(serializer.data)`（包装成真 list）— invoicing 的 2 处 arg-type 用同一诚实修法。peppol 已 0。gst 的 3 处 `Decimal|bool` — 查 service 的返回类型（这是 P166 登记的 service rung）：
**gst 根因找到**：`calculate_line_gst` 的返型注解是 `dict[str, Decimal | bool]`（为了容纳 `is_bcrs_exempt` flag 把所有值揉进 union）— 这是**注解层的懒惰**，运行时三个金额各自永远是 Decimal。诚实修法：TypedDict：
**pytest 基线 2931/2931 first-run 干净。** 无 TypedDict 先例 — 本 sprint 引入它作为该 service 返型的诚实形态。现在写 P167 计划：
計划已存。执行 **Leg A** — TDD：先 invoicing 套件绿基线 + 验证 URL converters：
**0 个 `str:` converter** — invoicing 全部 path params 都是 `<uuid:>`。执行签名真相批（21+ 签名 + payment/allocation 的 bank-account 路径 + Leg B 的 2 处 list() 包装一起落）：
UUID 导入实际没落（正则命中的第一个 import 前已有 docstring，replace 目标是 docstring 内行）。正确落位：
**Leg A+B 完成：misc/arg-type 全灭 · 291/291 家族绿 · ruff clean。** 现只剩 26 个机械 defs。**Leg C**（gst TypedDict）先落，然后机械批：
**Leg C 完成：gst views+service mypy-0 · 392/392 家族绿 · ripple 0。** 现在 **Leg D** — 26 个机械 defs（AST 批，P166 脚本复用）：
**进度更新**：Legs A/B/C 全绿（misc+arg-type 全灭 · gst TypedDict mypy-0 · 392/392 家族绿）。Leg D 机械 defs 后暴露 2 个真实类型谎言：(1) 三个 query-param 局部变量先声明 `str|None` 再改赋 `bool` — mypy 沿用首次绑定的类型；(2) 89 行出现一个**函数内 `from uuid import UUID`**（P166 清理时漏的同类残留 — 现在模块级已导入，它变成重复）。诚实修法：
**5 处 user-union 同族**（P165/P166 教义：IsAuthenticated 门内显式 narrow）。批量落：
**invoicing/views.py mypy-0！** ruff 收尾 + 家族套件 + 棘轮：
**662/662 家族绿 · 棘轮 216/251（headroom 35）。** 剩 3 个 ruff 发现 — 看形状：
**Leg D 完成：invoicing mypy-0 · 裸 ruff `All checks passed` · 197/197 绿。** Re-pin 棘轮 + 全套件启动，然后 Leg E（docker/ trixie 换装）：
**已重新修正：raw 251 → 216（−35）· mobile-nav #134（无 Tailwind v4 bug）。** 全套件后台运行中。Leg E — docker/ trixie 换装。首先进行实时验证：Docker Hub 的 17-trixie digest + 后端 Dockerfile 基座在 postgres 镜像上的 Python 可用性：
**Digest 活体验证**：owner 给的 layer digest `0fcd3693...c121` 确认存在，manifest digest 为 `97fb5337...af1a9`（多平台镜像 — compose 里应用 manifest digest）。执行 Leg E 换装：
现在处理 web Dockerfile —— Node 24（沙箱自身的版本 v24.23.0）。从 Docker Hub 获取实时 digest：
**双 digest 权威确认**（Hub API）：`node:24-slim` = `115c0283...` · `postgres:17-trixie` = `97fb5337...`（与 owner 给的 layer 参照一致）。更新 web Dockerfile：
现在更新 `docker/README.md` 的 trixie 对齐 + 静态验证复跑：
**Leg E 完成（静态验证 PASS）。** 全套件状态检查 + 启动 e2e + 剩余门：
**rls_smoke 13/13 · env sweep 零漂移 · translate PASS · corpus/census/Docker 门 25 绿。** pytest/vitest 还在后台。启动 e2e + 文档批次：
现在 `session_344` + `README`/`AGENTS`/`CLAUDE` 的 `trixie` 提及 + 截图（`session_343` 组）+ 海报：
截图脚本失败了（0 张输出）。查错误：
**内存压力**（792MB available — e2e 全套正在后台跑，Chromium 崩了）。等 e2e 完成后重跑截图（同一浏览器不可共存两个重型套件）：
**pytest 2931/2931 · vitest 1075/1075 落地。** e2e 还在跑（进程计数 2）。继续等：
**e2e 85/86 — 有 1 个失败！** 查明是哪个 spec、什么原因：
fill 目标是普通输入框，locator 已解析但元素不可编辑 — 时间线上正是截图脚本崩溃（内存压力 "Target crashed"）拖累了同时运行的 e2e。诚实复验：现在内存已释放，完整重跑 e2e（常设门不容偏差），之后再重跑截图：
内存已恢复（1487MB available）。e2e 重跑中（~7 分钟）。等待期间完成海报 P167 对齐：
**进度说明**：棘轮只 pin raw（216）；海报的 "normalized 231" 是我引用了 P166 记录的基数未经实测 — 现在实测 unique error classes = 28（非 231！之前 session 的 "normalized 262" 是**错误类别计数**口径不同）。诚实修正海报与 CHANGELOG 的 normalized 数字（实测 262→…直接看真实口径）:
**诚实审计结论**：我逐口径实测（unique classes 16 · unique file+msg 626 · files 115），没有一个口径能复现历史 "normalized 281→262" — P165/P166 记录里的 normalized 数字**无法复现**（很可能是当时不同的测量命令形态）。P167 的诚实做法：文档与海报只声明**可复现的 raw 棘轮 216**，normalized 口径改为实测的 unique-error-classes（28，带 --config-file 全量口径）并在 session 记录里说明这次修正。修正海报与 CHANGELOG：
**e2e 重跑 86/86 全绿 — 首轮 85/86 确认为环境负载 flake**（与截图脚本的 Chromium 内存崩溃同期）。现在内存空闲，重跑截图（session_343 组）：
**9 张截图验证通过**（md5-unique、非空白；invoice_form 与 settings 与上组有像素级差异 — 真实捕获）。海报 claims 终验 + 变更集审查：
**海报 8/8 claims PASS · 375px 无溢出 · 变更集 27 项全部符合 P167 范围。** 最终 commit + push：
**已提交：`ff4d8c2c`，工作树 clean。** SSH wrapper push（printf 密钥 → dry-run → 真实 push → 粉碎 → 远程验证）：
**Dry-run OK**（7 行完整密钥）。真实 push + 粉碎 + 远程验证：
P167 冲刺完成并已推送。完整总结：

## P167 交付 — 提交 `ff4d8c2c` 已推送到 `main` 分支（已在远程验证）

**第六次专项类型标注冲刺** — P166 登记册的主行：invoicing/views（最大残余文件）+ gst service 环节。本周期指令的固定要求：docker/ 镜像的 **Trixie 换基**。

**invoicing 环节（32 个原始错误，全族修复）：**
- **str→UUID 签名真相 — 36 个参数。** URL 表只绑定 `<uuid:>` 转换器（实测零个 `str:`），全部 `str` 注解都是 P166 的谎言家族；顺带清理了 18 个函数内重复的 uuid 导入。
- **信封包装 — 2 处。** DRF stub 把 `.data` 钉成 ReturnDict（无法随 `many=True` 切换类），但运行时返回 ReturnList（活体证明）— journal/banking 的既有 `list(serializer.data)` 先例落地两处。
- **改赋谎言。** 联系人过滤器的 `str|None`→`bool` 与文档列表的 UUID/date 解析块 — 全部改为诚实的显式新局部变量，零行为改变。
- **5 个 user-union 站点** — 一个模块级 `_authenticated_user` narrow helper（P165/P166 教义集中化）+ 26 个机械 defs。

**gst service 环节：** 代码库**第一个 TypedDict**（`LineGstResult`）— `dict[str, Decimal | bool]` 的 union 只是为了塞一个 bool flag 而把三个永远是 Decimal 的金额键揉在一起；TypedDict 给每个键真实类型，3 个下游 union-attr 全灭且**未动 views**（ripple 实测 0）。

**Trixie 换基（活体验证）：** db image → `postgres:17-trixie@sha256:97fb5337...`（Docker Hub API 权威确认的多平台 manifest digest；owner 指定的 layer digest 是同镜像的 amd64 层）；**后端 Dockerfile 的基座也换成同一 17-trixie 镜像**（其自带 python3 + 补装 python3-venv/pip — setup_leg_venv.sh 的诚实镜像）；web image → `node:24-slim@sha256:115c0283...`（沙盒自己的 Node v24.23.0）— **P166 的占位 digest 退役**。静态验证复跑通过。

**一项诚实的测量修正（本次新发现）：** 重测时发现 P165/P166 记录里的 "normalized 281→262" **在任何候选口径下都无法复现**（unique classes 16/28 · file+message 626 · files 115）。本周期起文档与海报只声明可复现、被 pin 的 raw 棘轮（**251 → 216**），normalized 口径从声明中退役 — session 日志、worklog、skill §8 均有此说明。

**验证矩阵（全绿）：** pytest **2931/2931 未改变** · vitest **1075/1075** · e2e:full **86/86**（首轮单例 bcrs flake 全量重跑后全绿 — 内存压力窗口所致）· ruff 0 两道门 · rls_smoke 13/13 · translate PASS · env sweep 零漂移 · mobile-nav **17/17（结论 #134：无 TailwindCSS v4 bug）** · 语料库/统计/Docker 门通过（徽章 4092 未改变）。API 表面未改变（指南停留在 3.92.0）。

**交付物：** 计划 ([REMEDIATION_PLAN_2026-12-18_P167.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P167.md)) · CHANGELOG 3.99.1 · DEPLOYMENT §16 行 · skill §8（含诚实修正注）· README/AGENTS/CLAUDE trixie 注 · worklog + [session_344.md](/home/z/my-project/ledgersg/docs/session_344.md) · 9 张截图（1820–1828，md5-unique）· 海报 8/8 claims PASS、375px 零溢出。

**推送：** dry-run 确认 → wrapper 同步 origin/main → `ff4d8c2c`，远程引用与本地 HEAD 完全一致，密钥已粉碎。转发登记册的后续行：**invoicing services/serializers 层**（views 的上游，专属冲刺）· **测试文件残余**（peppol test_ap_adapter 9 · payment truth 6 · dashboard tdd 5）· 常设产品决策（OVR 目录；myTax ADR）。
