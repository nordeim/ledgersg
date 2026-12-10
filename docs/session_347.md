我将按照任务链继续执行。首先刷新本地工作区，然后逐步推进整个多阶段任务。让我先建立任务清单并检查工作区状态。
继续任务链。新周期 prompt 现在引用 `docs/session_345.md` — owner 在我推送的 P167 之上又有新记录，本周期为 **P168**。刷新工作区并精读：
Pull 带回了 `docs/session_345.md`（owner 在我推送的 P167 `ff4d8c2c` 之上的新记录）— 本周期 **P168**。精读它 + 环境存活检查：
`session_345.md` 是 owner 保存的 P167 记录副本 — 本周期 **P168**。环境完全存活（census 39/129，双服务器 200/307，tree clean @ `ad6cc40d`）。转发登记册的后续行：**invoicing services/serializers 层**（views 的上游）+ **测试文件残余**。启动基线 + 实测 P168 范围：
invoicing 层实测比预期小得多（**15 raw，非登记册估计的“整层”** — views 已在 P167 清零，剩余：peppol_integration 测试 8 · tasks 5 · contact_service 2）。这是转发登记册的精确化。看各家族的具体站点 + 测试文件残余全貌：
**关键发现**：棘轮 SCOPE = `["apps", "common", "config"]` — 顶层 `tests/` 树（4486 raw）**在棘轮范围外**，只有 `apps/*/tests/` 在范围内。P168 诚实范围 = apps 树内的残余。实测登记的测试文件残余：
**P168 范围实测完成** — 转发登记册的两行经实测修正：(1) invoicing 层残余只有 **15 raw**（views 已在 P167 清零；剩 peppol_integration 测试 8 · tasks 5 · contact_service 2）— 一个小收尾即可让 **invoicing 整个 app mypy-0**；(2) 棘轮范围内真正的下一大族是 **banking serializers 家族 46 raw**（bank_account 16 · payment 15 · bank_transaction 10 · allocation 5）。看这两块的具体家族形状：
**type-arg 先例确认**：journal serializers（已 typed 的家族）的既有形态就是 `ModelSerializer[JournalLine]` / `Serializer[dict[str, Any]]` — banking 用同一形态。写 P168 计划：
計划已存。执行 **Leg A**（invoicing 收尾）。先验证：基线落地 + celery stub 可用性 + 已 typed 测试家族的 fixture 形态：
vitest 还在跑（journal 无 tests 目录 — 之前 mypy-0 的确认是目录不存在，非先例）。查真实存在的已 typed 测试家族先例 + 等 vitest：
**无已 typed 测试目录先例**（全在 8–324 raw）— invoicing/tests 的 8 个将是**第一个 typed 测试目录**。查 peppol_integration 测试的 6 个 defs + 2 union-attr 的具体形状 + `_send_invoice_email` 链：
形状清楚了。执行 **Leg A**（TDD：先 invoicing 家族绿，再修，再绿）：
A1 全灭（6 defs + 2 union-attr → tests 目录 mypy-0）。**A2**（tasks.py 的 celery 链）— 先查 shared_task 的 stub 真相：
**Celery 无 stubs**（`shared_task(*args, **kwargs)` 运行时未类型化 — untyped-decorator 是 celery 5.6.2 的本性，且全库的 task 文件都受累：core 2 · peppol 5）。诚实修法：为 `shared_task` 建一个仓库内 **type shim**（typed wrapper），全库 task 文件共享 — 这才是源头修法（修一个 shim，所有 task 文件的 untyped-decorator 全灭）：
**既有形态找到了**：pyproject override 1b — `disable_error_code = ["untyped-decorator"]` 对带 celery 装饰器的文件（config.celery · peppol/gst tasks 等）。这是仓库的**既定诚实解**（celery 无 stubs 是第三方本性，不是代码库谎言）。invoicing/tasks.py + core/tasks.py 加入同一 override 块（源头修法 — 不逐行 ignore），然后清剩余：
**进度更新**：Leg A 收尾中 — invoicing 只剩 3 个残余：(1) `celery.app.task` 的 import-untyped（加进 override 1b 的既有列表），(2) `_send_invoice_email` 的 no-untyped-def/no-untyped-call 链（给 helper 补诚实注解，链全灭）。批量收尾：
**Leg A 完成：invoicing 整个 app mypy-0**（第四个全 typed app）· 裸 ruff clean · 家族 155/155 绿。**Leg B**（banking serializers 46）：
245/245 家族绿（before）。执行 Leg B — 四个文件的批处理（type-arg + defs + no-any-return）：
type-arg 全灭，只剩 `Any` 导入缺失（4 个文件）。补导入 + 裸 ruff 门（P165 教训：import 编辑后立即跑）：
只剩 30 个机械 defs（AST 批 — P166/P167 的已存方法）。先看该家族的 def 形状特殊性（validate_* / get_* / create / update）：
**先例确认**：journal/coa 的既有形态 — `validate(self, data: dict[str, Any]) -> dict[str, Any]` · `validate_x(self, value: str) -> str`。用 AST 批按各站点真实形状落注解：
**进度更新**：Leg B 接近完成 — AST 批落了 29/30 defs，但暴露了我脚本的括号 bug 家族（`value))` 形态）+ validate_allocations 的返型需要看真实形状（它返回 list，非 str）。逐个修正：
**进度更新**：语法全修 · 245/245 家族绿，但 mypy 显示 **54**（比预期 30 多 — 我的 AST 批把 `validate_x(self, value)` 统一标成 `value: str`，而部分字段的真相是 UUID/Decimal/list）。诚实修正：看这 54 个的真实形状：
**真相**：这些 validate 的运行时价值是 **DRF 字段值**（UUID 字段给 str，但被 ORM 接受）— `-> str` 的返型是对的（value 原样返回），但 mypy 在叫的是 `value` 参数无注解（我的批只改了部分行的括号 bug 形态）。诚实修法：value 参数显式 `str`，返回的 `value` 仍是 str — 但 no-any-return 是因为 value 无注解时是 Any。给所有 validate 站点补 value 注解：
**8 个站点的真实形状清楚了** — 这些是我批注解后 mypy 揭示的运行时真相（DRF 的 DecimalField/PrimaryKeyRelatedField 给的分别是 Decimal/模型实例）：
- `validate_opening_balance`: value 真相是 **Decimal**（`value < Decimal("0")`）
- `validate_gl_account`: value 真相是 **Account 实例**（`value.id` — PrimaryKeyRelatedField）
- `validate_transactions`: value 真相是 **list**（`txn["amount"]`）
- `validate_allocations` 返回 list（我的返型错标 str）
- `get_paynow_id` 的 obj + bank_account 202 的 dict index

逐站点诚实修正：
**Leg B 完成：banking serializers mypy-0 · 裸 ruff clean · 245/245 家族绿 · vitest 基线 1075/1075。** Re-pin 棘轮 + 全套件启动 + 剩余门：
**已重新固定：raw 216 → 162（−54）· mobile-nav #135（无 Tailwind v4 bug）。** 全套件后台运行中。剩余门 + 文档批次：
**rls_smoke 13/13 · env sweep 零漂移 · translate PASS · corpus/census/Docker 门 25 绿。** 启动 e2e（等 vitest 先完成释放内存 — P167 的教训：不并行重型套件）+ 文档批次：
**海报 8/8 claims PASS · 375px 无溢出。** 全套件还在后台（pytest 进行中）。等两者完成后启动 e2e + 截图（P167 教训：不并行重型套件）：
**pytest 2931/2931 · vitest 1075/1075 落地。** 现在 e2e（独占内存窗口）：
**e2e:full 86/86 一次全绿（无 flake）。** 现在截图（session_344 组 — 内存独占窗口）：
**9 张截图验证通过**（md5-unique、非空白 — invoice_form 与上组有像素差异，真实捕获）。变更集审查 + 最终 commit：
变更集 26 项全部符合 P168 范围。最终 commit + push：
**已提交：`38497daa`，工作树 clean。** SSH wrapper push（printf 密钥 → dry-run → 真实 push → 粉碎 → 远程验证）：
**Dry-run OK。** 真实 push + 粉碎 + 远程验证：
P168 冲刺完成并已推送。完整总结：

## P168 交付 — 提交 `38497daa` 已推送到 `main` 分支（已在远程验证）

**第七次专项类型标注冲刺** — 转发登记册的两行经活体实测修正后执行：invoicing 收尾（远小于估计）+ banking serializers 家族（棘轮范围内下一大族）。

**登记册估计的活体修正（本周期的范围诚实）：**
- invoicing 的残余实测只有 **15 raw**（P167 已清 views）— 是收尾而非整层冲刺；
- 棘轮 SCOPE 实读自脚本（`["apps","common","config"]`）— 顶层 `tests/` 树的 4486 raw **在 pin 门之外**，只有 `apps/*/tests/` 入账。

**Leg A — invoicing 收尾（15 → 整 app mypy-0，第四个全 typed app）：**
- `test_peppol_integration.py` — 代码库**第一个全 typed 测试目录**（6 个 `-> None` defs + `.first()` union 的诚实 `assert is not None` narrow）；
- `tasks.py` — celery 5.6.2 实测无 pyi：**既有 override-1b 块扩展**至 invoicing + core 的 task 文件（与 peppol/gst 同等待遇，绝不逐行 ignore）；`self: Task` + `-> Any`（bind + eager/deferred 结果 union）+ `_send_invoice_email` 全签名 + **payload 边界的显式 `UUID(org_id)` 强转**（P167 教义）；
- `contact_service.py` — `**kwargs: Any` 创建/更新表面。

**Leg B — banking serializers（46 → 0）：**
- 15 个 generics 各取自**本文件自己的 Meta.model**（journal 先例，绝不猜测）；
- AST 批的 str 默认值暴露了 **DRF 方法表面的真实形状**，逐站点按字段真相修正：`validate_opening_balance(value: Decimal)`（DecimalField）· `validate_gl_account(value: Account)`（PrimaryKeyRelatedField 给实例）· `validate_transactions(value: list[...])` · `validate_allocations -> list[...]` — **P168 教训：DRF 的 validate_x value 是其字段交付什么就注解什么，绝不打默认，读字段**；
- AST 批自身的括号 bug 家族被**立即跑的裸 ruff 门**抓住（P165 教训执行），四文件扫净。

**收缩：raw 216 → 162**（re-pinned，RATCHET OK）— 声明只带被 pin 的 raw 棘轮（P167 测量诚实教义，持续执行）。

**验证矩阵（全绿）：** pytest **2931/2931 未改变** · vitest **1075/1075** · e2e:full **86/86（一次全绿无 flake）** · ruff 0 两道门 · rls_smoke 13/13 · translate PASS · env sweep 零漂移 · mobile-nav **17/17（结论 #135：无 TailwindCSS v4 bug）** · 语料库/统计/Docker 门绿（badge 4092 未改变）。API 表面未改变（指南停留在 3.92.0）。无 schema 变更 — v1.2.44 保持，census 39/129/34。

**交付物：** 计划 ([REMEDIATION_PLAN_2026-12-19_P168.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P168.md)) · CHANGELOG 3.99.2 · DEPLOYMENT §16 行 · skill §8 · worklog + [session_346.md](/home/z/my-project/ledgersg/docs/session_346.md) · 9 张截图（1830–1838，md5-unique）· 海报 P168 对齐（8/8 claims PASS，375px 零溢出）。

**推送：** dry-run 确认 → wrapper 同步 origin/main → `38497daa`，远程引用与本地 HEAD 完全一致，密钥已粉碎。转发登记册的后续行：**banking app 的非 serializer 残余**（views/services）· **pdpa_service + core serializers 家族**（16+13+11）· **apps/*/tests/ 家族**（banking 324 · peppol 305 · reporting 225 — 专属测试 typing 冲刺）· 常设产品决策（OVR 目录；myTax ADR）。
