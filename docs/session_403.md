# Session 403 — the standing-register wave (P199)

The recurring session directive (the standing continuation chain). The
workspace was rebuilt from the full-wipe shape: the four setup legs
(PG 17 rootless via docs/setup_pg_z.sh, Redis 7.2.5 from source, the
backend venv, web node_modules + chromium-1208) ran daemonized in
parallel; the census verified 42/141 on BOTH databases; the app-role
grants + LOGIN; the .env files per §6; migrate + the substrate
bootstrap + the compactor; the five services live; rls_smoke 17/17 as
ledgersg_app.

**The environment battery's live find:** the SKILL §3's blanket
app-role grant block run AFTER the schema load silently defeats the
schema §15's statutory REVOKEs — the fresh rebuild's first pytest run
failed exactly ONE row (test_app_role_cannot_delete_statutory_rows)
until the REVOKEs were re-applied. The SKILL §3 now carries the
re-REVOKE rider.

**The audits re-validated at source** (both 2026-12-12 reports): every
code finding maps to a landed wave — P193's ghost-id 404 handler +
overlap trio, P194's header-gated refresh split + forced-reset
re-check, P195's F8 statutory rows, P196's paginated returns + calm
register, P197's outbox + verified-email gates, P198's passkey probe
ladder. The P16 UEN condition re-verified: ACRA publishes the FORMAT
only, no checksum algorithm — the row stays conditional.

**The mobile-nav verdict (the mandate's specific check):** 17/17 — the
drawer opens/closes, the overlay + hit-target + sticky + overflow
rows, the v4 space-y trap sweep clean. NO TailwindCSS v4 bug. (The
audit script's first run hung on Turbopack's cold /dashboard compile
on the 2-CPU box — a warmed re-run passes in seconds; not a defect.)

**P199 executed with TDD (the forward register's actionable head):**
- Leg A — the hooks-tier thin siblings: use-toast.test.tsx (11 rows)
  + use-policies.test.tsx (9 rows, incl. the stamped-window singular
  copy bug find — "a enrolment window" → "a fresh enrolment window")
  + the use-reports additions (7 rows). The hooks tier 72.75 → 79.25
  statements; the vitest hooks floor re-aimed 57/49/51/58 → 79/79/66/79.
- Leg B — the mypy tests ratchet is BORN: the --tests scope + the pin
  (scripts/.mypy_tests_baseline, born at 4473) + the Makefile
  lint-mypy-tests gate + the fixture-typed annotator's first slice
  (600 annotations across 65 files, 4647 → 4473; the conftest's own
  fixture types, never Any). The two-tree convention upgraded from
  "excluded" to "pinned, shrink-only".
- Leg C — the RC/OVR regime disclosure: the turnover banner's
  regime-note line (the P182 ADR's out-of-scope boundary made
  user-visible); copy-only.

**The matrix:** pytest 3449/3449 · vitest 1278/1278 (154 files) · tsc 0
· eslint 0E/0W · ruff ×2 0 · mypy 0/0 (product) + 4473/4473 (tests) ·
rls_smoke 17/17 LIVE · e2e:full 86/86 POST-change · the corpus badge
4782 → 4813; CHANGELOG 3.99.32; the API guide stays 3.99.7 (zero API
change); AGENTS 3.99.32 / CLAUDE 2.147.0; the poster + the SKILL §8
follow the manifest; .env.example zero-drift.

Key references: docs/REMEDIATION_PLAN_2026-12-12_P199.md, worklog.md,
CHANGELOG.md (3.99.32).
