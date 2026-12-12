# Session 405 — the mirror-residual wave (P200)

The recurring session directive. The workspace was reset; the PG data
dir SURVIVED and was repaired non-destructively (the P90 path —
pg_notify, pg_tblspc, pg_logical/mappings recreated; the census
42/141 on both DBs; the statutory REVOKEs hold). The four setup legs
ran (PG repair-start, Redis rebuilt, the venv, web + chromium-1208);
the five services live; rls_smoke 17/17 as ledgersg_app.

**The new input:** the owner's independent z-sandbox mirror
verification (docs/z-dev-sandbox_containers_start_log_3.md) — the P199
matrix reproduced in the mirror (3449/1278/86) with two actionable
residuals: the CORS knob never binding under development settings
(live-verified against the public tunnel) and the register-form
wrong-session flip (already fixed at source in e0bd9436, without a
native test row).

**P200 executed with TDD** (docs/REMEDIATION_PLAN_2026-12-12_P200.md):
- Leg A — the CORS knob binds in dev: RED 1/2 → GREEN 2/2, then
  live-proven (the allowed origin reflected exactly; the attacker
  origin receives NO CORS header). The module's build caught the E402
  and star-import-overwrite classes on the way.
- Leg B — the register-flip guard: the new vitest row proven real by
  execution (red with the fix reverted, green restored: 6/6).
- Leg C — the mypy tests second slice: the --rewrap extension (the
  E501 class, one-param-per-line) — 159 annotations across 45 files,
  the pin 4473 → 4314, ruff clean, the families spot-proven.

**The mobile-nav verdict (the mandate's specific check):** 17/17 —
no TailwindCSS v4 bug, re-proven on the warmed server.

**The matrix:** pytest 3451/3451 · vitest 1279/1279 (154 files) ·
tsc 0 · eslint 0 · ruff ×2 0 · mypy 0/0 (product) + 4314/4314
(tests) · rls_smoke 17/17 LIVE · e2e:full 86/86 POST-change · the
corpus badge 4813 → 4816; CHANGELOG 3.99.33; AGENTS 3.99.33 /
CLAUDE 2.148.0; the poster + the SKILL follow the manifest;
.env.example zero-drift.

Key references: docs/REMEDIATION_PLAN_2026-12-12_P200.md, worklog.md,
CHANGELOG.md (3.99.33), docs/z-dev-sandbox_containers_start_log_3.md.
