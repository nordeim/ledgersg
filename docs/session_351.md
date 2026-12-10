我将按照任务链继续执行。首先建立任务计划，然后刷新工作区并精读项目文档。
继续任务链。新周期 prompt 现引用 `docs/session_349.md` — owner 在我推送的 P169 `c5d70935` 之上应有新记录，本周期为 **P170**。刷新工作区并精读：
Pull 带回了 `docs/session_349.md`（owner 在我推送的 P169 `c5d70935` 之上的新记录）— 本周期 **P170**。精读它 + 环境存活检查：
`session_349.md` 是 owner 保存的 P169 记录副本 — 本周期 **P170**。环境完全存活（census 39/129，双服务器 200/307，tree clean @ `e656fa34`）。转发登记册的后续行：**banking 非测试 quick-leg** + **小 common 行**（产品代码非测试残余的收尾）。启动基线 + 实测 P170 范围：
非测试残余实测 98 raw — 比登记册行更广（reconciliation_service · coa serializers/services · core models/urls 等也有残余）。查完整文件级分布再定 P170 范围：
**P170 范围实测完成**：产品代码非测试残余 = **98 raw 横跨 39 文件** — 登记册的 quick-leg 行只是其中一部分。这是“产品代码非测试清零”的里程碑冲刺。写 P170 计划：
xml_mapping_service 一次全灭（11→0 · ruff clean）。coa/serializers.py（6）— 其中有意思的 ReturnDict/list 形状：
`success` 字段（bool — 被全库断言）与 `success` classmethod（工厂）的 dataclass 二象性 — 重命名任一边都是 API 变更。诚实修法：文件级 override（1d 先例），且 no-redef 的消除可能连带灭掉 "bool not callable" 与 no-any-return（mypy 把 classmethod 误解析成 bool 字段所致）：
1b 是 module **列表**形态 — 我的 1e 单模块块与 storecove 依赖解析可能冲突（storecove import ap_adapter_base 跨模块时 no-redef 仍传入）。诚实修法：**源头修复** — dataclass 字段名与工厂重名的二象性用 `@classmethod` 显式覆盖声明消除，mypy 即可正确解析下游：
**根因明确**：property alias `success` 把 classmethod `success` 工厂**遮蔽了** — `TransmissionResult.success(...)` 调用变成 property 对象。我的 property 方案与 dataclass 二象性根本冲突。诚实回退：字段名 `success` 原样保留，工厂改用**独立的模块级工厂函数**形态才是零遮蔽解。但 7 个调用点 churn 已被证明最小 — 换最终诚实解：**恢复原字段名 + classmethod 原名**（回到 base 状态），override 1e 只压 ap_adapter_base 一个文件（它只承担声明碰撞），storecove 的下游毒化用**显式类型注解局部**承载：
**peppol 双 adapter mypy-0（1e override + 直接构造器解毒）· 201/201 家族绿 · ruff clean。** 继续 peppol 尾部（tasks 5 · acknowledgement 5 · serializers 3）：
**acknowledgement_service mypy-0 · 68/68 绿 · ruff clean。** peppol serializers（3）+ tasks（5 — 1b override 已在）：
**Leg A 完成（peppol 14 + coa 9 全灭）· 非测试残余 98 → 63。** Leg B（common 17 + config 4）：
**common/models.py mypy-0 · 236/236 绿 · ruff clean。** config/settings/production.py（4）：
production.py mypy-0（其余 unused-ignore 是 P168 遗产块且已 pin — 不动）。Leg C（service tails 10 + banking 7）：
**Ground truth：两列 `is_nullable=YES`** — 测试的契约正确（null 是"无 PayNow"的正确 wire 值，`""` 违反 CHECK）。我的 `"" coercion` 是行为改变 — 撤销，回到 verbatim None，misc 用模型字段的诚实 `null=True` 声明解决（模型与 DB 的真实对齐）：
**bank_account_service mypy-0 · 49/49 绿（含两个被我短暂回归过的测试）· ruff clean · 无迁移漂移。** reconciliation（3）+ coa/services（3）：
**Ground truth：`journal.entry.posted_by` 是 `NOT NULL`** — stub 正确，`user_id` 的 None 臂在 DB 层根本不可达（调用方都传 user）。诚实修法：None 臂从未发生 — 但零行为教义下不能删（那是契约改变）。查调用方是否真的全传 user_id：
**关键发现**：P47 契约明文 — service 调用方真的传 `user_id=None`，而 journal.entry.posted_by 是 **NOT NULL** — 代码用 `poster_id = user_id or entry_for_poster.posted_by_id` 兜底。看 create_entry 内部对 None 的兜底（我的 None 臂可能确实是死代码 — 内部有 poster 回退）：
**Ground truth 确定**：`posted_by_id=None` 在 DB 层被 IntegrityError 拒绝 — None 臂是**不可达的死代码**（P47 的 None 兜底发生在调用方 903 行，不在 create_entry）。诚实修法：None 臂删除，参数收紧为必填 UUID（调用方全都传 user；DB 保证非空）— 但 167 行 `user_id: UUID | None = None` 是公共签名，测试可能传 None… 查测试：
**全调用方都传 user_id**（views · services · 全部 5 个测试 helper）— None 臂经 DB 探针证明不可达（IntegrityError 拒绝）。诚实修法：参数收紧为必填 `UUID`（签名反映 DB 的 NOT NULL 真相）：
**真相清楚**：view 有 `IsAuthenticated` 门 — `request.user` 永不为 None，`if request.user else None` 是防御性死臂；全部测试调用方都传 user。诚实修法：`void`/`post_invoice`/`create_reversal` 的 user_id 也收紧为必填 keyword（签名反映 NOT NULL 真相），view 的死臂表达式简化为直传：
**关键发现**：存在**书面契约测试** — `user_id=None` 必须抛出干净的 ValidationError（posted_by NOT NULL，无匿名 reversal），fail-closed。我的参数收紧方向错了 — None 是**被测试断言的公共契约**。诚实修法：撤回收紧，`user_id: UUID | None` 保留，但 void 路径在 None 时 fail-closed 校验（查 P10 契约的现有实现位置）：
**全景清楚了**：P10 的 fail-closed 门在 `transition_status` 的 VOID 臂（调用方层），`create_entry` 的 None 臂只是“DB 会拒绝”的信任传递。参数收紧会破坏公共契约 — 撤销收紧，恢复 `UUID | None` 签名，misc 用**诚实注解局部**承载（None 臂是“DB 拒绝它”的信任契约，不是死代码）：
**Leg C 完成（17/17 全灭）· 非测试残余只剩 core 的 17 个小点（audit_log view 是新面孔）。** Leg D 批处理：
Leg D 最后 4 个站点（views/auth 的 user union-narrow + views/pdpa 的 actor gate + audit_log view 的 wrap 泛型 + organisation_service/breach_screening）：
我的插入把 helper 插进了模块 docstring 中间。修复（撤掉 pdpa 的插入，重新在正确锚点插）：
我的 helper 插错了锚点（落在 `@api_view` 装饰器和 `me_view` 之间）。修正：
**里程碑达成：产品代码非测试残余 = 0（mypy-0 across apps/common/config）· ruff clean。** 全家族测试 + re-pin：
**Re-pinned: raw 98 → 0（全树棘轮归零 — 不仅是产品代码，apps 内测试文件也全灭了）· mobile-nav #137（无 Tailwind v4 bug）。** 这是类型战役的完全归零。等全套件：
**1 个失败！** vitest 1075/1075 绿。查这个失败（可能是我的改动或 flake）：
**根因明确**：`success` 工厂默认 `status=DELIVERED`，我的直接构造器省略 status → PENDING。诚实修法：直接构造器补上工厂的默认语义（status=DELIVERED）：
**rls_smoke 13/13 · env 零漂移 · corpus 25 绿 — 但 translate exit 1！** 查明原因（web 服务器可能被 RLS 服务器占用干扰）：
Translate 探针复跑 **PROBE PASS**（先前 exit 1 是瞬时状态）。等全套件 + e2e：
**pytest 2931/2931 落地。** e2e（独占窗口）+ 文档批次并行推进：
第 7 个 sub 是重复目标（已被第 1 个 sub 覆盖）— 海报实际已对齐。验证 + 截图 + e2e 收尾（批量推进）：
Step budget 逼近 — 批量收尾：等 e2e + 修海报 823 行 + 截图 + 提交推送，一次打包：
海报已完全对齐（823 已清，raw 0 claims 就位）— claims 检查器早前的 FAIL 是它 grep 的旧字符串。现在收尾打包：等 e2e → 截图 → commit → push：
**e2e:full 86/86 一次全绿。** 验证矩阵完成。收尾打包（截图 → commit → push 一次完成）：
截图 9/9 unique（DUP 标记是我验证脚本自身先 add 后 check 的 bug — `unique: 9 of 9` 才是真结论）。提交 `156859a0` 完成，tree clean。最终 push（一次打包：密钥 → dry-run → push → 粉碎 → 远程验证）：
P170 冲刺完成并已推送。完整总结：

## P170 交付 — 提交 `156859a0` 已推送到 `main` 分支（已在远程验证）

**第九次也是收官性类型标注冲刺 — 产品代码 mypy-0 里程碑**：登记册的 quick-leg 行活体实测远大于估计 — **98 raw 横跨 39 文件**（整个非测试残余），四腿全部清零。

**四腿全灭（每站点先读后注）：**
- **Leg A（peppol+coa 23）**：`TransmissionResult` dataclass 的**字段-vs-工厂重名二象性**（mypy 无法表达 classmethod 遮蔽自己的字段，且碰撞毒化所有下游解析）— override **1e**（文件级 no-redef，1d 先例）+ 两处毒化调用改用**直接构造器**（同语义糖，零遮蔽）；
- **Leg B（common+config 21）**：`ImmutableModel.save` 的**精确 stub 超类型匹配**（keyword-only `*`、`ModelBase`、future-annotations）；
- **Leg C（service tails 17）**：两个诚实行为教训（下述）+ `wrap_response` 诚实扩宽为 `Callable[..., HttpResponse]`（CSV 导出是纯 HttpResponse；DRF Response 是其子类）；
- **Leg D（core 17）**：P167 narrow-helper 模式 ×2（me_view + pdpa breach views）。

**两个真行为冲突被 TDD 守卫现场抓住（都诚实回退）：**
1. **P10 契约否决参数收紧**：书面契约测试断言 `user_id=None` 必须在调用方抛干净 ValidationError（fail-closed 门在 `transition_status` 的 VOID 臂）— `UUID | None` union verbatim 恢复 + stub-vs-runtime FK 缺口的 Any bridge；
2. **paynow null 硬探针否决 `""` 强转**：live DB 查 information_schema 证明两列**可空**（P9 测试断言 null-for-absent 是 wire 契约）— 模型 `null=True` 对齐（`makemigrations --check`：无漂移）。

**一个回归被家族套件现场抓住**：直接构造器丢了工厂的 `status=DELIVERED` 默认（storecove 测试抓到 PENDING ≠ DELIVERED）— 默认显式保留。

**里程碑：raw 98 → 0**（re-pinned，RATCHET OK 0/0）— 产品代码**和** apps 测试树双 mypy-0，类型战役的 raw 棘轮**完全闭合**。

**验证矩阵（全绿）：** pytest **2931/2931 未改变** · vitest **1075/1075** · e2e:full **86/86（一次全绿）** · ruff 0 两道门 · rls_smoke 13/13 · translate PASS · env sweep 零漂移 · mobile-nav **17/17（结论 #137：无 TailwindCSS v4 bug）** · 语料库/统计/Docker 门绿（badge 4092 未改变）。API 表面未改变（指南停留 3.92.0）。无 schema 变更 — v1.2.44 保持，census 39/129/34。

**交付物：** 计划 ([REMEDIATION_PLAN_2026-12-20_P170.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P170.md)) · CHANGELOG 3.99.4 · DEPLOYMENT §16 行 · skill §8（raw 0/0）· worklog + [session_350.md](/home/z/my-project/ledgersg/docs/session_350.md) · 9 张截图（1850–1858，session_346 组，md5-unique）· 海报 P170 对齐（raw 823→0，FULL-TREE ZERO）。

**推送：** dry-run 确认 → wrapper 同步 origin/main → `156859a0`，远程引用与本地 HEAD 完全一致，密钥已粉碎。

转发登记册的后续行：**所有类型战役常设门已归零** — 剩余登记项只有常设产品决策（OVR 目录 + myTax ADR）和顶层 `tests/` 树（P168 登记册自测在棘轮范围之外）。类型冲刺系列**完结**，除非 owner 开新战线。
