本会话从上一循环的收尾状态继续（session_390 是属主对我 P189 会话的原始记录；推送后密钥与 shim 已销毁，树在 `bd0f30d9` 干净）。首先 `git pull`。
拉取 `59664e22`（携带 `docs/session_390.md` 的属主日志提交）。核对登记表：P189 已落地（M-08 留存资产清单），下一个登记表头为 **AUD-08**（MFA 停用仅需密码——"deactivate() 不要求当前 TOTP/恢复码或通行密钥断言；被劫持会话加密码即可在宽限窗口内剥离因子。修复：要求新鲜 step-up（或因子本身）才能停用；除非还有另一因子，否则阻止特权成员停用"）。
巡检沙箱：**第 7 次连续全量幸存** —— PG 17（dev 库 55 个域对象 + 演示基底 16 org/66 user [被 e2e 运行养大]，test 库 43，两库策略各 137，v1.2.52 的 `gst.retained_asset` 在位）、Redis、venv、两个 dev server 全部存活。
规定基线复核批：静态家族 267 行全绿；Docker 家族 78 行全绿；mobile-nav 裁决 #167 **17/17**（无 TailwindCSS v4 bug）；vitest/playwright 配置复核（本循环 web 计数会动）；全量 pytest **3173/3173**。
AUD-08 源码级测绘：`mfa_service.deactivate()`（447 行）= P145 密码重验 + P184 原子尾，**无 step-up 门**（grep：`require_step_up` 站点是 file/pay/gst_payment——MFA 面从不在列）；视图不传 sid；UI 只 POST 密码。可复用件已就位：`require_step_up`（5 分钟 sid 联络窗口，类型化 403，details 携带 scope/ttl/factor）、`actor_sid(request)`（令牌 sid 声明）、`_holds_privileged_role`（七控制旗标）、UI 的 `StepUpPrompt` 家族（audit-log-card、members-card 已在用）。
撰写并保存 P190 整改计划 `docs/REMEDIATION_PLAN_2026-12-11_P190.md`（分类纪要先行）：**门即家法仪式**——`require_step_up(scope="mfa_deactivate")` 骑在设备读取与 P184 尾之间（密码门保持第一 [P145 计数器]；无因子者保持 `mfa_not_enabled` [门对其永不运行]；持因子者须出示窗口）；**特权条款由设计满足、登记不实现**——平台是每用户一因子（`uq_totp_device_live` + P185 单挑战通行密钥教义；`status()` 报告单一姿态），"另一因子"从不存在，窗口本身就是被停用因子的持有证明；视图传 `actor_sid`（P149 血统教义：无 sid 或异血统 fail-closed），403 天然越过 `except ValidationError`（独立异常类）；**UI 加入 StepUpPrompt 家族**（mfa-card 第三面）。API 3.99.0 → 3.99.1（PATCH 级：停用行加入受门缝族）；§12.10 列表五 → 六缝。无 schema rung——census 保持 41/137/35。
TDD RED：写 `tests/security/test_mfa_deactivate_step_up_p190.py`（14 行：4 窗口 + 3 顺序 + 3 sid + 2 特权 + 2 视图）。RED：**13 败 / 1 过**（过的是无因子行——计划所料；212 秒是真 TOTP 时间步等待）。Leg B：服务签名加 `sid`，门装在设备读取后、原子尾前（docstring 带 AUD-08 纪要）；视图 `sid=mfa_service.actor_sid(request)`。GREEN 前两处测试形状修正：`UserOrganisation` 的外键是 `org` 不是 `organisation`（TypeError 命名）；模块时区导入改为 `django.utils.timezone as dj_tz`。GREEN：**14/14**。
**同行重瞄波（教义自己的行）：** p136/p184/p146 的停用行——三模块 7 行——以 `_open_window` 帮手重瞄（下一步码；注册仪式耗掉了当前时间步的计数器）；p136 视图行改为双臂断言（无窗口 403 + 仪式后 200——缝自身的新契约）。p136 帮手初版把 `mfa_service` 当模块级名引用而 NameError（行内局部导入教义）；修正后 48/48。p184 12/12、p146 7/7。
Leg C（UI）：mfa-card 的 disable catch 加 `mfa_step_up_required` 分支（audit-log-card 模式：`setStepUp(true)` + 从 `error.details` 取因子）；`<StepUpPrompt scope="mfa_deactivate">` 渲染进 show-disable 块；`onVerified` 重发同一 `{password}` 变体。tsc 0。**两条 vitest 课：** 拒绝必须用**被 mock 模块**的 ApiError 构造（卡片的 `instanceof ApiError` 读的是 mock 的类——普通 Error 子类落到通用分支）；重发后的断言须用 disabled-**消息**（状态行自渲"off"文案——findByText 多元素）。套件 9/9（3 新 + 6 旧）。
门证明矩阵（全部实测）：pytest **3187/3187 ×2** · vitest **1237/1237**（150 文件）· tsc 0 / eslint 0E（3 个既有警告）· ruff ×3 门归零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 裁决 #168 变更后 **17/17**（无 TailwindCSS v4 bug）· e2e:full **86/86** · 静态 + 语料库/对等/文档索引/env 门升级后全绿 · 会话-389 截图 8/8（槽 2216–2223）。
语料库升级：backend 3173→**3187**（+14），web 1234→**1237**（+3），badge 4493→**4510**。p190 升级脚本三处活抓：缺 vitest 期望行对（`docker/run_z_sandbox_tests.sh`）；新侧模板里 `{password}` 被当 f-string 变量插值（NameError）；三个 web 计数面 p84/p159 门自己点名（CLAUDE.md Frontend 行、PAD 孪生 Frontend-Unit 行——升级脚本从没碰过它们；门抓到了漏，家法成立）。
文档批次：DEPLOYMENT §12.10（五→六缝，AUD-08 行）+ §16（P190 历史行）· API 指南 **3.99.1** + P190 附录（两门仪式配方）· CHANGELOG 3.99.23 · 海报（badge 4510）· SKILL §8（pytest + vitest 行）。worklog 顶部新增 Session 389 / P190 条目；本 session_390.md 记录如上。计划 TODO 勾选后提交并经 SSH wrapper 推送 main，密钥用后销毁。

## 会话 389 / P190 — MFA 停用 step-up 门（AUD-08 完结；六缝家族；无 rung）

**任务链执行：** 第 7 次全量幸存循环（零重建）；教义行重瞄波（3 模块 7 行）；升级脚本三活抓。

**本轮（计划 `docs/REMEDIATION_PLAN_2026-12-11_P190.md`）：** `deactivate()` 加 sid 参数 + `require_step_up(scope="mfa_deactivate")` 门（密码第一 [P145 计数器]→无因子 `mfa_not_enabled`→窗口要求→P184 原子尾）；视图穿 `actor_sid`（P149 血统）；mfa-card 加入 StepUpPrompt 家族。特权条款由设计满足（每用户一因子——窗口即持有证明），登记不实现。TDD：14 行模块 RED 13/1 → GREEN 14/14。API 3.99.0→3.99.1；§12.10 五→六缝；无 schema rung（census 保持 41/137/35）。

**验证：** pytest **3187/3187 ×2** · vitest **1237/1237** · tsc 0 / eslint 0E · ruff ×3 零 · mypy 0/0 · rls_smoke 13/13 · mobile-nav 17/17（裁决 #168，无 TailwindCSS v4 bug）· e2e:full **86/86** · 截图 8/8（槽 2216–2223）· 语料库徽章 **4510** · 静态家族全绿。

**推送：** main 分支本地提交后经 SSH wrapper 推送，密钥用后销毁。**下一个登记表头：** AUD-13（合规措辞文案），其后 mypy 测试余量。
