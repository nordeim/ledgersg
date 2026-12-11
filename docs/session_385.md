本次会话从上一循环的收尾状态继续（session_384 是属主对我 P186 会话的原始记录；推送后密钥与 shim 已销毁，树在 `f98e720d` 干净）。首先 `git pull`。
拉取 `853b87b4`（携带 `docs/session_384.md` 的属主日志提交）。核对登记表：P186 已落地（M-05 提醒发件箱），下一个登记表头为 **M-06**（4dp 汇总继承环境舍入）。
巡检沙箱：**第 4 次连续全量幸存** —— PG 17（两库 v1.2.51）、Redis PONG、venv、node_modules、两个 dev server、substrate 全部存活。§8a 探测即完成，零重建。
规定基线复核批：静态家族 249 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #161 **17/17**（无 TailwindCSS v4 bug）；vitest/playwright 配置复核（floor 不动，纯后端循环）。
全量 pytest 基线首跑触发 `test_root_artefact_census_p159`：根目录出现 `.pytest_cache` —— 本会话自己的活发现：我此前一次**错误的根目录级 pytest 调用**（收集了排除的 `skills/` 树、27 个导入错误、丢失 pytest.ini rootdir）创建了根缓存目录，并被 P186 的 `git add -A` 带入追踪。修复：untrack + 删除 + `.gitignore` 增加 `.pytest_cache/`；目录在会话中再次出现后（census 门对任何根目录、无论是否被追踪都会失败），升级为强形式：**pytest.ini 直接钉 `-p no:cacheprovider`**（此处无工作流使用 --lf/--ff；`cache_dir` 相对形式救不了根调用 —— 它锚定到同一个 rootdir；z-sandbox 运行器第 217 行早已收敛到同一旗标）。教训写入 SKILL §8（pytest 只从 `apps/backend/` 跑）。基线随后稳定：**3130/3130 ×2**。
M-06 源码级测绘：P179 的 Leg M 已修复审计点名的位置（calculation_service 汇总块），但类缺陷范围更大 —— AST 扫描：全语料 **82 个 `.quantize(` 调用，68 个无显式舍入模式，其中 60 个在生产代码**（serializers 展示面 20、partial-exemption 报表块 18、decimal_utils 自身算术助手 10、turnover_monitor 展示块 4、gst views 3、payment/aged/invoicing/invoice_line/tax_code 接缝 6）。活探针：`Decimal("1.005").quantize(Decimal("0.01"))` 在环境默认下回答 `1.00` —— 审计的精确场景在每一处残余位置仍然开放。
撰写并保存 P187 整改计划 `docs/REMEDIATION_PLAN_2026-12-11_P187.md`（分类纪要先行）：逐点显式 `rounding=ROUND_HALF_UP`（**否决**全局上下文翻转方案 —— settings 导入时改 `getcontext().rounding` 是隐形线程局部全局量，逆转审计"显式指定"教义、在各入口间制造行为分叉、静默改变第三方库算术；逐点显式是 AST 门能钉住的唯一形状）；公共契约回答：公开行净值在每个读取面都是 2dp 法定基础（P146/F-14 教义 —— 展示 quantize 就是边界）；tests/ 自身的 8 个裸 quantize 是诚实残余（测试在默认上下文下断言 floor 行为是合法的）；ROUND_DOWN 截断类保持显式不动。**无 schema rung**（census 保持 40/133/35），**无 API 契约变更**（3.98.0 原样，presentation-only）。
TDD RED：写 `tests/invariants/test_quantize_rounding_p187.py`（12 行：3 AST 门 + 3 边界 + 2 助手契约 + 2 序列化器/报表 + 2 教义）。测试形状三轮修正后（扫描排除 tests/、真实符号名 [GSTReturnListSerializer、multiply_money/divide_money]、4dp fixture 类 [MONEY_PLACES 是 4dp —— 半探针需 5dp 输入]）落定 RED：**4 败 / 8 过**。
Leg B（机械补全）：括号匹配补丁器横跨 10 个文件（serializers.py 688/693 的多行调用臂）、导入臂（invoicing/views 缺 `ROUND_HALF_UP` —— F821）、12 处 E501 折行、I001 导入排序、模块扫描器的 SIM102 单 if 修正。60 个位置全部补上显式模式。三道 ruff 门归零。
GREEN：**12/12**；受影响家族全绿（gst 369、invariants 234、banking 33、core 149、integration 527）。
门证明矩阵（全部实测）：pytest **3142/3142 ×2** · vitest **1234/1234**（150 文件，先停 web dev server；tsc 0 / eslint 0E[3 个既有警告]，跑完重启 web）· mypy ratchet 0/0 · env 扫描零漂移 · rls_smoke 13/13（app-role :8001，§7a 约定）· mobile-nav 裁决 #162 变更后 **17/17**（无 TailwindCSS v4 bug）· e2e:full **86/86** · 语料库/文档索引/架构文档漂移门全绿。
语料库升级：`bump_status_corpus_p187.py`（P186 教训应用：派生后**逐一审计每个替换对锚点**再跑 —— 九个面一次通过；唯一残余 README expected-output 注释行被 corpus 门抓住后补入脚本表面集）。backend 3130→**3142**，badge 4450→**4462**。
文档批次：DEPLOYMENT §16（P187 历史行；§13 无 rung 不动）· API 指南版本保持 3.98.0 + P187 presentation-only 附录 · CHANGELOG 3.99.20 · SKILL §8 计数行 + pytest-rootdir 教训。
截图：`node scripts/capture-screenshots-session.js 385` —— 槽位 **2184–2191**（640 + (385−192)×8）。8/8 像素校验通过。
worklog 顶部新增 Session 385 / P187 条目；本 session_385.md 记录如上。计划 TODO 勾选后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 385 / P187 — 环境舍入补全（M-06 完结；presentation-only，无 rung）

**任务链执行：** 第 4 次全量幸存循环（零重建）；基线自身的活发现（根 `.pytest_cache` 工件 —— 我自己的根目录级 pytest 错误调用所致，修复 + gitignore + SKILL 教训）；M-06 的残余测绘（AST：60 处生产裸 quantize）。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P187.md`）：** 60 处生产 `.quantize(` 全部补上 `rounding=ROUND_HALF_UP` 显式模式 —— 读取边界的精确半数平局判定不再依赖调用方线程上下文（污染 ROUND_HALF_EVEN 上下文作为对照行钉住）；decimal_utils 自身算术助手（sum_money/multiply_money/divide_money/calculate_percentage/extract_gst_from_inclusive）补齐泄漏；新 AST 门 `test_quantize_rounding_p187.py`（12 行）钉住"每个生产 quantize 必须显式命名舍入模式"，74 调用总数钉住。无 schema rung（census 40/133/35 保持），无 API 契约变更（存储 4dp 值不动）。TDD：12 行模块 RED 4/8 → GREEN 12/12。

**验证：** pytest **3142/3142 ×2**（含关闭 cacheprovider 后的确认跑）· vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #162，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2184–2191）· env 扫描零漂移 · 语料库徽章 **4462** · 静态家族 267 行全绿（root census 含强形式修复后）。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** M-07（breach 语料读取的内存有界化），其后 M-08 F8 留存资产表、AUD-08 停用因子要求、AUD-13 合规措辞文案。
