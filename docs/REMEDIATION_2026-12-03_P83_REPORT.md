# LedgerSG — Remediation Report P83: The Live-E2E-in-CI Pass (The Full 53-Spec Contract Gating Every Push) + The Overdue Sweep's Own Unit Contract + The Claim-Precision Register

**Date executed:** 2026-12-03 (session 185/186) · **Base:** `6ae7a575` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-03_P83.md` · **Session log:** `docs/session_186.md`
**The finding:** audit report 2's **F-05 (MEDIUM, VERIFIED)** — re-verified against `.github/workflows/ci.yml` this session before execution.

## 1. The verified finding

The `e2e-tests` job ran the no-backend subset only (15 always-green specs; the 38 backend-gated specs skip — "CI shape 15P/38S"); `test:e2e:full` (53 specs) was a local/dev-stack gate only. An API↔UI contract regression would ship GREEN from CI — the exact risk the audit named.

## 2. The executed remediation (TDD RED-first, +4 tests, all GREEN)

- **T1 — the standing probe** (`scripts/p83-probe-ci-live-e2e.py`, 9 checks): the p63/p72f3 REAL-YAML-walk idiom — asserts the workflow defines an e2e-live job owning BOTH service containers, the schema load into `ledgersg_dev`, the framework-table migrate, the backend boot, the substrate bootstrap, `E2E_API_URL` at the test step, `--workers=1`, and the ci-summary needs inclusion. **RED pre-fix** (no e2e-live job at all) → **GREEN 9/9** post-fix.
- **T2 — the e2e-live CI lane** (`.github/workflows/ci.yml`): PG 16 + Redis 7 service containers (the backend-tests job's own shape, per-run generated password); the SQL-First schema loaded into `ledgersg_dev`; the `.env` prepared from the template (DB_HOST at the service, LOG_DIR at a writable runner path); `manage.py migrate --noinput`; the backend booted in the background with a health-endpoint readiness wait (the §11 idiom); `scripts/bootstrap_demo_substrate_session40.sh` (the first-run-green contract); `npm ci` + chromium install (the bounded-retry shape); the suite: `E2E_API_URL=http://127.0.0.1:8000 npx playwright test --workers=1`; the report artifact uploaded `if: always()`; the job added to `ci-summary`'s needs + the overall-status condition. The no-backend subset job stays the fast lane (the audit's own instruction). Every step of the lane was validated against the live dev stack this session (the sed path, the migrate, the health wait, the substrate's idempotent re-run).
- **T3 — the overdue-sweep unit batch** (`tests/peppol/test_overdue_sweep_p83.py`, 4 tests): the F-10 residue — `mark_overdue_documents_task` (shipped P81, its beat row seeded by `seed_beat_tasks.py`, the seeder's idempotence test-pinned) had **zero direct tests**. The batch pins its contract: a past-due APPROVED document flips to OVERDUE; a future-dated one stays APPROVED; a DRAFT is untouched (the state machine's own guard); the sweep iterates every org (a second org's past-due document is also marked); the return shape is `{"marked": n}`.
- **T4 — the claim-precision register** (F-06/F-08/F-11 single-line items): the README security badge scoped to the closed findings register (the unfalsifiable "100%" retired); the WCAG bullet AA (matching globals.css's own verified-token claim); the Quick Start's macOS-specific `open` replaced with the host-agnostic curl check; the roadmap E2E/CI-CD items checked off (F-14's stale entries); the CLAUDE.md status-table count (1199 → the live number) + the "Latest Milestone: P40" drift corrected to P83.

## 3. The gate (post-change, every number executed)

pytest **1324P/0F/0S** (1320 + 4) · vitest **795/795** (inertness — zero web source change) · tsc 0 · eslint 0 · ruff 0 (all touched files) · mypy **631/823 — unchanged, the ratchet holds** · **e2e:full 53/53** (3.5m, the live stack) · the p47/p48/p53/p54/p55/p58/p62/p63/p72f3 probes PASS · **the new p83 probe 9/9** · **mobile-nav 17/17 + the translate probe PASS — the TWENTIETH consecutive sprint, NO TailwindCSS v4 bug (re-proven POST-change; the first translate run was the documented cold-start flake, PASS on re-run)** · 8 screenshots (616-623) DOM-truth asserted + pixel-verified · npm audit 0 + pip-audit 0 · the `.env.example` sweep holds (the P83 entry, zero drift).

## 4. The deferred register (honest, unchanged from the audit's sequencing)

P84 — the standing corpus-truth gate (every test-count line/badge pinned to the measured suite; the generated status block injected into all 8 governing docs; F-06/14/16). P85 — the membership-cache invalidation on revoke/role change + the RLS trust-boundary claim rewording + the SECURITY DEFINER read functions (F-07/08/09 remainder). P86 — the BCRS per-line UI affordance + the Quick Start/archive/LFS/skills-submodule hygiene (F-11/12/13). Period-end FX revaluation remains the roadmap item (P82's documented non-goal).
