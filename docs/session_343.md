我将开始执行这个多阶段任务链。让我先建立任务清单，然后刷新工作区。
继续执行任务链。先刷新工作区，读取 owner 新提交的 `docs/session_341.md`：
The pull brought `docs/session_341.md` — the owner's new record over my pushed P165 (`f91c08eb`). This cycle is **P166**. Reading it completely:
`session_341.md` 是我 P165 记录的所有者保存副本 —— 此周期为 **P166**。P165 寄存器的后续行：**core/views 尾部**（pdpa 5 · organisations 4）。注意：本周期的 prompt 还包含一项**新的可交付成果** —— 位于新 `docker/` 文件夹下的 `docker/docker-compose-z-dev-sandbox.yml`。正在更新计划并检查环境：
**环境完全存活** — PG、Redis、双服务器、census 39/129。启动基线（后台）+ 实测 core/views 尾部范围：
Register 名单的实测：**pdpa 15（长了 10）· organisations 18（长 14）· members 7 · audit_log 5 · fiscal 8 = core/views 尾部 53 raw**，另加 app 级 views（gst 3 · peppol 8 · invoicing 32）。先看家族分布来定 P166 的诚实范围：
家族清晰了：**(a) ratelimit 3 行 import**（pdpa — 同 P165 处置，pyproject section 1）；**(b) `str` org_id lookups 9 处**（fiscal 4 + organisations 5 — DRF 把 path param 给成 str，模型 lookup 要 UUID）；**(c) members 的 5 个 stale ignores + 2 个 arg-type**；**(d) audit_log 的 2 个 `__iter__`**（serializer 链上真实的类型问题）；**(e) pdpa 222 的 ValidationError(dict) 调用**（运行时是 Django/DRF 哪个 ValidationError？）；**(f) 31 个 no-untyped-def**（机械腿）。先验证 (e) 的运行时真相与 (d) 的调用链：
**pdpa 222 的诊断**：`ValidationError(message, code, details)` 三个参数 — 该调用把 dict 传给了 `message` 位。诚实修法：`ValidationError(details={...})` 或转成 message str。查看该文件其余同类调用与基线状态：
**pytest 基线：2931/2931 first-run 干净。** pdpa 只有 222 一处这种调用。现在验证 mypy 眼中 `str` path-param lookup 的修法先例（organisations.py 已有同样的 5 处）——查代码库的 UUID 强转约定：
**关键发现**：URL 层用的是 `<uuid:org_id>` path converter — Django 的 uuid converter 运行时给的是 **`UUID` 实例**（不是 str！）。views 却把参数注解成 `org_id: str` — **注解本身在撒谎**。诚实修法：把签名改成 `org_id: UUID`（对齐运行时真相），同时接受 `UUID | str` 兼容 DRF 兼容场景… 先验证 converter 的运行时类型：
**实锤**：URL 层给的是 `UUID` 实例 — `org_id: str` 注解在撒谎。诚实修法 = 签名改 `org_id: UUID`。但需先验证测试里怎么调用（client.get 传 str 也能跑，但直调 view 的测试传什么？）。查 members 的 stale ignores 与 invoicing/peppol/gst 的 3+8 raw 是否同族：
**完整基线复现**：pytest 2931 · vitest 1075/1075 · mobile-nav **17/17（verdict #132：无 TailwindCSS v4 bug）**。范围诊断完毕。写 P166 计划：
計画保存。执行 **Leg A**（str→UUID 签名真相）— TDD：先跑三个家族套件确认绿：
**519/519 green before.** 现在 Leg A — 三个文件的签名真相修正（`org_id: str` → `org_id: UUID`，及同族的 path params）：
签名修正后暴露了链上的下一层：**未标注的 `request` 参数**（DRF `request` 无注解时 mypy 视作 `Any`…不，`no-untyped-def` 报的是 `request` 裸参数）与函数体内仍把 `org_id` 当 str 的站点（79/129/176 — views 内部再传给下层）。读这些站点：
**确认**：`<uuid:year_id>` / `<uuid:period_id>` converter 都给 UUID 实例 — fiscal 剩余 3 处 `org_id: str` 签名是同样的谎言，一并修正：
**misc 家族全灭（0）**。peppol 缺 UUID 导入（我的 anchor 插入没命中它的导入块）。修复并确认：
**Leg A 完成：misc 家族 0 · ruff clean · 198/198 绿。** 现在 **Leg B**（audit 链）— 先验证 `AuditEvent` 模型与 service 的导入形态：
**进度更新**：Leg A 完成（misc 家族 0，198/198 绿）。Leg B 接近完成 — service 的诚实类型已落（`tuple[QuerySet[AuditEventLog], int]` + `org_id: UUID`），10/10 audit 套件绿；剩 audit_log views 的 2 处 `str`→UUID 与机械 defs（与 Leg E 合并处理）。现在 Leg B 收尾 + Leg C：
**`has_permission` 已 typed**（`Request, APIView -> bool`）— members 的 5 个 ignore 是真死配置。Leg C 执行：
**进度更新**：Legs A/B/C 全部完成（misc 0 · members mypy-0 · ruff clean · 285/285 家族绿）。现在 Leg D（pdpa）— 先验渲染器是否序列化 `details`：
**关键发现（TDD 决断点）**：两种形态**不等价** — 今天的行为把 dict 塞进了 `message` 槽（违反 API 信封的 message:str 契约），`details=` 才是诚实形态。该错误路径（invalid-mode 400）无测试锁定。查 API 指南与前端是否依赖此响应形态：
**决定（基于实测证据）**：`details=` 是代码库既有形态（mfa_service/org_policy/audit_log/payment_service 全用 `details={...}`），把 dict 塞 message 槽是 222 一处的形态违规。改为 `details=`（一个此前无测试锁定的错误路径，行为修正对齐 API 信封契约）：
**85/85 pdpa 绿。** Leg D 的 ratelimit 部分（pyproject section-1 三个模块）：
pdpa 只剩机械 defs（import-untyped 与 arg-type 全灭）。**Leg E** — 五个文件的机械 defs 大腿（AST 精确处理，P162 教训）：
**确认**：pdpa 的所有 path params 都是 `<uuid:>` converter — 全部 `str` 注解都是谎言。执行 Leg E 的 AST 精确批量：
**真相确认**：stub 把 `get_permissions` 的返型钉为 `Sequence[_SupportsHasPermission]`（协议类型）。诚实修法 = 直接采用 stub 的协议类型：
只剩 2 处 `request.user.id` 的 `UUID | None` narrow（IsAuthenticated 门内 — P165 教义）：
**五个文件 mypy-0！** ruff 自动修了 6 处（import 排序）。剩 4 个 hidden fixes — 查看它们是什么：
**222 个失败！** 大问题 — 立即诊断：
**根因找到**：`_SupportsHasPermission` 只存在于 **stubs**（类型层），不在运行时模块 — 我把它当运行时导入了。诚实修法：TYPE_CHECKING guard（该符号仅注解使用）：
**根因**：两个文件缺 `from __future__ import annotations` — 没有 它，`Sequence[_SupportsHasPermission]` 运行时求值（TYPE_CHECKING guard 里的名字不存在 → NameError）。补上即闭环：
**真根因**：`from __future__` 必须在文件头（docstring 之后立即）— 我插到了 import 块中间。修正两个文件的位置：
**542/542 家族全绿！** 收尾：ruff fix + 五文件 mypy 终验：
**完整闭环**：裸 ruff `All checks passed` · 五文件+members+service 全 mypy-0 · 542/542 家族绿。Re-pin 棘轮（353→…实际 251 raw? 验证 ratchet 基准）+ 启动全套件：
**Re-pinned: raw 314 → 251（−63）· normalized 281 → 262。** 全套件后台运行中。现在构建新交付物 — `docker/` 目录 + 镜像沙盒 compose：
**进度更新**：P166 代码腿全部落地（五文件+members+service mypy-0 · ruff clean · 542/542 家族绿 · 棘轮 raw 314→251 re-pinned）。全套件后台跑着。现在写新交付物 — docker/ 镜像沙盒（4 服务 + 构建期代码/schema 自动部署）：
现在这两个 Dockerfile + demo-substrate init 脚本：
demo substrate 的引导程序是基于 API 的（需要运行 API 服务，而不是在 initdb 中运行）。针对 initdb 的 04 环境稳妥方案：记录下该引导程序并将其作为一个副作用容器（sidecar）步骤——但对于 initdb 来说，真实的 04 方案是“禁止密码角色检查”……实际上，最真实的镜像方式是在 README 中编写引导步骤，而不是在 initdb 中添加脚本（它无法调用 API）。现在开始编写 04 init + README + .env.example：
没有可用的 `docker` daemon —— 我将使用 `YAML` 解析器静态验证该 `compose`（诚实边界已注明）。另外，`03-app-role.sh` 已经在第 03 步标记了标记，因此我的第 04 步脚本不需要再次标记 —— 我将其简化以仅进行验证：
**pytest 2931/2931 first-run 干净！** vitest 还在跑。跑其余门（rls_smoke 需要独立 server）：
**rls_smoke 13/13 · 翻译通过 · 环境扫描零漂移 · 语料库/统计/Docker 门 25 绿。** 等待 vitest + 启动 e2e，同时开始文档批次：
现在更新 README/AGENTS/CLAUDE 的 Docker 部分 + session_342 + 截图：
三个文档已更新。现在开始 session_342 + 截图 + 海报 P166：
**9 张截图验证通过**（md5-unique、非空白）。海报 P166 对齐 + e2e/vitest 确认：
**海报 8/8 claims PASS · vitest 1075/1075。** e2e 还在跑（约 6.4 分钟）。等待期间准备 commit 内容检查：
**e2e:full 86/86 — 完整矩阵全绿！** 最终步骤：变更集审查 + commit + push：
**已提交：`63a9a6ac`，工作树状态正常。** SSH wrapper push（printf 形式保留 END 标记）→ dry-run → 真实 push → 粉碎 → 远程验证：
**Dry-run OK**（7 行完整密钥）。真实 push + 粉碎 + 远程验证：
P166 冲刺完成并已推送。完整总结：

## P166 交付 — 提交 `63a9a6ac` 已推送到 `main` 分支（已在远程验证）

**第五次专项类型标注冲刺** — P165 登记册的核心标题：core/views 的尾部。此次循环的指令还包含一项新的固定交付物：**`docker/` z-dev-sandbox 镜像**。

**冲刺的核心发现 — str→UUID 签名谎言。** 每个 `view` 都读取了 `def get(self, request, org_id: str)` — 但 URL 层绑定了 `<uuid:org_id>`，并且 Django 的 uuid 转换器在运行时生成的是 **UUID 实例**（已通过真实 `URLConf` 上的 `resolve()` 验证）。注解在撒谎，而 ORM 静默地进行了强制转换。实际的修复：在 fiscal/organisations/peppol/pdpa/members/audit_log 中翻转了 **24 个路径参数** `str` → `UUID` — 零类型转换，零行为改变（542 个测试族在更改前后均通过）。

**实际的尾部处理：** `audit_read_service` 的 `tuple[QuerySet[AuditEventLog], int]` 返回值（`object` 注解破坏了每一次下游迭代）；清理了 members 的 5 个死忽略（自 P82 起已定义类型）+ withdraw UUID + unlock 窄化（P165 原则）；**pdpa 222 的信封修正** — 两种形状均已实时渲染，证明位置字典违反了信封的 `message:str` 契约，而 `details=`（代码库既定的形式）持有该契约；通过保存的 AST 脚本处理了 34 个 `def` 的机械传递。

**P166 的教训（实际的发现）：** `_SupportsHasPermission` 仅用于 **STUB（存根）** — 运行时导入破坏了 222 个测试，直到它被移动到 `TYPE_CHECKING` 下，缺失的 `__future__ annotations`（必须位于文件头部）是该陷阱的后半部分。裸 `ruff` 门禁在每次导入编辑后立即运行 — 执行了 P165 的教训。

**缩减，两个基础：** 原始 **314 → 251**（已重新固定，`RATCHET OK`）且归一化为 **281 → 262**。

**新的 `docker/` 交付物：** 该沙盒的镜像 — 4 个服务（PG 17 + Redis + 后端 `venv`，代码在构建时复制（COPY），包含 `dev` 额外依赖以便 `pytest` 可以在内部运行 + Web 开发服务器），完整的 `initdb` 链，加上一个新的步骤 04：双数据库对象计数验证（P62 原则在启动时强制执行）。静态验证（`yaml` 解析 + 契约已断言）；没有 Docker 守护进程沙盒的提示在 `docker/README.md` 中有明确说明。

**验证矩阵（全部通过）：** `pytest` **2931/2931` 未改变 · `vitest` **1075/1075** · `e2e:full` **86/86** · `tsc`/`eslint` 0 · `ruff` 0 两个门禁 · `rls_smoke` 13/13 · `translate` PASS · `env` 扫描零漂移 · `mobile-nav` **17/17 (结论 #133: 无 TailwindCSS v4 bug)** · 语料库/统计/Docker 门禁为通过 (徽章 4092 未改变)。API 表面未改变（指南保持在 3.92.0）。

**交付物：** 计划 ([REMEDIATION_PLAN_2026-12-17_P166.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-17_P166.md)) · CHANGELOG 3.99.0 · DEPLOYMENT §16 行 · skill §8 行 · README/AGENTS/CLAUDE Docker 部分 ([docker/README.md](/home/z/my-project/ledgersg/docker/README.md)) · worklog + [session_342.md](/home/z/my-project/ledgersg/docs/session_342.md) · 9 张截图 (1810–1818) · 海报 P166 对齐 (8/8 个声明通过，零 375px 溢出)。

**推送：** `dry-run` 已确认，包装器同步 `origin/main` → `63a9a6a`，远程引用与本地 HEAD 完全匹配，密钥已销毁。前向寄存器的后续行：**invoicing/views.py 32**（它自己的冲刺），`gst` 服务的 `Decimal|bool` 系列，测试文件的剩余部分。
