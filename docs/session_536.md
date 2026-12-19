Session 536 — the P265 wave (the standing-register
closure: the framework alignment, the tax-point basis,
the linkage guard, and the runner honesty).

The upstream pull (`155c2334`) was the owner's push of
session_535 (the P264 session's own transcript) +
`docs/session_534.md`. The P264 baseline confirmed at
the tree: backend 4573, badge 6002, schema v1.2.88,
census 48/157 — the worklog's own top entry. This
wave's inputs: the standing registers of P263 §3 +
P264 §3, each item re-validated at source in this
sandbox before admission, plus the task's mandated
deliverable batch.

The independent re-validation pass first — the five
audit reports 11–15 re-verified end-to-end against the
post-P264 tree: every FIXED finding confirmed in code
(the settlement cash fields, the coverage semantics
family, the migration-runner stamps, the parity
family). The pass surfaced TWO genuine residuals
P263/P264 missed, both admitted as this wave's Waves
D + F: `apply_p245_rung.py` still fail-open on its
stamp (the exact F2 defect class the P263 wave fixed
for p249/p253 but never for p245), and the two Wave-G
doc rows P263 claimed but never landed (the docker/
README census rows still reading v1.2.58/42/141; the
README IGDS wording contradicting the guide's gated
behavior).

The register's own rows investigated next, at source:
the N-08 dependency analysis DONE (the F5 boxes compute
on `COALESCE(tax_point_date, document_date)` while the
coverage ledger filtered `issue_date` alone — the
reconciliation was structurally inconsistent; the fix
reuses the codebase's own `period_basis` idiom verbatim
from return_service.py:2240); the allocation re-pointing
gap CONFIRMED (the P245 carve-out's UPDATE branch
admitted value→different-value and value→NULL — the
service seam refuses re-linking, the DB trigger was the
missing twin); the vitest act() warnings root-caused
(the setup file never set `IS_REACT_ACT_ENVIRONMENT`).

The Django 6.0.11 → 6.1.4 upgrade was ATTEMPTED IN-WAVE
and is BLOCKED UPSTREAM — the attempt's own evidence:
django-celery-beat 2.9.0 (the latest release on the
2026-12-20 index, pre-releases included) pins
`Django<6.1` in its own metadata, making the pyproject
set UNSOLVABLE for fresh hosts (ResolutionImpossible —
the z-sandbox backend image build breaks). The
ecosystem fact the attempt surfaced: Django 6.1 removed
`RemovedInDjango61Warning` (the module now ships
`RemovedInNextVersionWarning` + the calendar-versioned
`RemovedInDjango2028Warning`) — pre-documented in
pytest.ini for the wave that re-opens it. The pivot: the
runtime holds 6.0.11, the STUBS align to it —
django-stubs 5.2.9 (the 5.2 line — a pre-existing
mismatch) → 6.0.9 (the 6.0 line).

The waves executed in order, TDD-first:

**Wave A** — the stubs alignment. Seven stubs-induced
mypy errors at the source (six genuine typing
improvements: the get_or_create nullable-FK/char
defaults, the alert_level literal, the id__in list, the
TypedDict row signature — plus one plugin-synthesized
import chain under `django_celery_beat.models`,
resolved with the config's own untyped-third-party
override convention). The tests ratchet re-measured
HONESTLY at 3430 (the stubs alignment tightened typing
— re-pinned DOWN from 3431, the P235 documented
exception). The full-suite proof: green at 4573 + the
stub change moved zero runtime rows.

**Wave B** — the coverage period-basis alignment (N-08).
Four RED rows first (the P263 golden-fixture idiom):
the payment-moved-tax-point INTO-period row (the P179
scenario, was missing from the ledger), the issued-IN-
period-but-tax-point-elsewhere row (was overcounted),
the tax_point-NULL control (issue_date drives,
unchanged), the deadline-derivation control. Then the
filter fix — the `period_basis` Q idiom verbatim, the
row fields unchanged. GREEN; the coverage family
151/151.

**Wave C** — the allocation linkage re-pointing guard
(the last immutability sibling, the v1.2.89 rung). Four
RED schema-family rows (re-point refused · unlink
refused · fresh attach admitted · the identical
re-attach idempotent — the POSTED→REVERSED correction
flip unaffected). The trigger's UPDATE branch admits
ONLY fresh attachment (NULL → value); the banner
v1.2.88 → v1.2.89; NEW `scripts/apply_p265_rung.py`
(the apply_p264 pattern: pre-flight probes, CREATE OR
REPLACE inside one transaction, the postcondition
probe, the rung-versioned stamp) — proven live on BOTH
databases, idempotent re-run safe. The allocation/
settlement family 62/62; census HOLDS 48/157 (a
trigger body moves neither count).

**Wave D** — the migration-runner p245 closure (the
re-validation pass's own find). The RED row first
(the F6 row in the P263 family: a failed stamp must be
FATAL, the stamp must carry the rung's version). The
fix: the stamp failure aborts (SystemExit(1), never
"warning" then "done"), the stamp call passes
`--rung-version 1.2.84`. GREEN.

**Wave E** — the act() hygiene. The setup flag first
(`IS_REACT_ACT_ENVIRONMENT = true` — the "not
configured" family vanishes), then the genuine wraps
fixed per-file across 16 files (the unawaited
fireEvent.submit helper, the focus/mousedown calls
outside act, the provider context clicks, the payment-
dialog submit) — 17 warning files → 1. The suite holds
1343/1343. The p198 residual (the RTL asyncWrapper
DESIGN interaction — waitFor deliberately clears the
flag during react-query resolution) REGISTERED after
the speculative flush was reverted: 16 of 17 files
clean, the last needs an RTL upstream change or a
per-test transport-mock redesign — not papered over.

**Wave F** — the doc-truth residuals. The docker/README
census rows re-pinned to the live pair (v1.2.89 /
48/157); the README IGDS wording aligned to the guide's
approved/non-approved split.

**Wave G** — the deliverables batch. The 7 screenshots
(login · dashboard · banking · reports · settings ·
mobile dashboard · mobile nav drawer — PIL-verified
non-blank, distinct hashes; the mobile-nav capture at
the true 375×812 viewport: `transition-property:
transform, translate, visibility` — the Tailwind v4
translate family intact, the 30th consecutive
no-Tailwind-v4-bug proof). The .env.example drift sweep
ZERO-DRIFT. The DEPLOYMENT fresh-host ladder re-validated
at the new counts + the v1.2.89 rung row. The API
guide's P265 Addendum (five consumer-visible changes).
The poster's labels re-pinned. The sandbox SKILL updated.
The backend Docker service script 2.24.0 → 2.25.0; both
compose files config-verified. The docker/ z-sandbox
series re-aimed at this wave's counts.

**Wave H** — the corpus re-pin. Backend 4573 → **4582**
(9 new rows: the coverage basis 4 · the linkage guard
4 · the p245 closure 1), badge **6011**, the manifest +
CHANGELOG 3.99.98 + the PAD/README standing gates +
CLAUDE 2.172.0 + the schema-version in-step family
(the twin-alignment header, the rung-history stamp
probes, the health checker's stamp SQL, DEPLOYMENT §7,
the z-sandbox SKILL sentence, the docker runner's
expect-lines, the z-summary's P265 upstream row) — the
security+invariants corpus 1847 green after the sweep.

**The certification:** backend **4582/4582** (4573 + 9
new rows, ZERO-SKIP, the canonical bare-`pytest` scope)
· vitest **1343/1343** (165 files — the act() hygiene
landed, zero warnings outside the registered p198
residual) · e2e **86/86** (the live-backend full run —
mobile-nav 17/17, the 30th consecutive proof) ·
tsc/eslint **0** · the tests mypy ratchet **3430**
(re-pinned DOWN from 3431 — the stubs alignment's own
measured value) · the product ratchet **0/0** · ruff
**×3 0** · badge **6011** · schema **v1.2.89** · census
HOLDS **48/157**.

**The register after:** REGISTERED — the z-mirror image
REBUILD (standing; Docker unavailable in the
authoring sandbox); the Django 6.1 upgrade re-opened
the day django-celery-beat ships a 6.1-compatible
release (the block + the warning-family move
pre-documented); the reconciliation adjustment-posting
workflow; the retention/cascade conflict; the two-way
coverage reconciliation + the per-org applicability
model; the statutory taxable-turnover monitor; the F7
request-lifetime interplay; the GitHub repository
description change (the owner's action); the p198
asyncWrapper residual (RTL upstream or a per-test
transport-mock redesign). IGNORED — the dev/demo-
posture family (the owner's standing instruction).

---

**输入：** P263/P264 两个 wave 的常设备忘录（standing
register）逐项在源码层重新验证后才准入 — 五份独立审计报
告 11–15 由独立复核通道端到端重验（全部 FIXED 项在代码中
确认；该通道发现的两个漏网残留 — p245 戳记的 fail-open 与
两条文档行 — 即本 wave 的 Wave D + F）。

**已修复（全部 TDD 优先，新增 9 行）：**
- **Wave A：** Django 6.1.4 升级在 wave 内实际尝试后确认
  被**上游阻塞**（django-celery-beat 2.9.0 锁 `Django<6.1`，
  新装主机不可解）— 转向 django-stubs 5.2.9 → 6.0.9 的对
  齐式升级，6 处真实类型修复，tests ratchet 诚实下调至 3430
- **Wave B：** 覆盖账本的期间归属改用 F5 自身的计税点基准
  （N-08 — 对账结构与申报框计算口径一致化）
- **Wave C：** 分配链接 re-point 守卫（最后一个不可变性兄
  弟）+ v1.2.89 rung（apply_p265_rung.py 双库实测幂等）
- **Wave D：** apply_p245_rung.py 戳记失败改为致命退出
- **Wave E：** vitest act() 卫生（setup 旗标 + 16 个文件
  的真实包裹修复；p198 的 RTL asyncWrapper 残留登记在案）
- **Waves F+G+H：** 文档真值残留、7 张截图（375px 移动导
  航第 30 次无 Tailwind v4 bug 证明）、.env.example 零漂
  移、后端 Docker 2.25.0、语料重定位至 4582/6011

**认证：** 后端 **4582/4582** · vitest **1343** · e2e
**86/86** · tsc/eslint **0** · mypy 3430/0-0 · ruff ×3 **0**
· 徽章 **6011** · schema **v1.2.89** · census 保持
**48/157**。

**后续登记：** Django 6.1（等 django-celery-beat 跟进）·
z-mirror 镜像重建（沙箱无 Docker）· 对账调整过账工作流 ·
p198 asyncWrapper 残留。按您的常设指示，z_sandbox 演示环
境未做更改。
