# Session 687 — 2027-01-01 (P341: the date-rollover wave)

**Scope and method.** The P340 register (`docs/REMEDIATION_PLAN_2027-01-01_P340.md`) re-validated at source on the unchanged code tree; the remediated estate then proven from a clean state — the full Playwright suite and both audit harnesses on a freshly seeded book — on the first day of a new year. Plan: `docs/REMEDIATION_PLAN_2027-01-01_P341.md`. Every fix RED first.

**Found and fixed (the estate, not the product).**
- Six backend test files depended on the run date (`test_turnover_monitor_p155`, `…_statutory_p182`, `test_rc_ovr_regime_p203`, `test_p223_audit_followups`, `test_dashboard_sibling_parity_p256`, `test_apportionment_lanes_p312`). The three turnover/regime files froze nothing while the views read the real clock (the completed-year basis moved on New Year); the others dated fixtures literally or opened only today's period. All clock-relative now; the diffs rebuilt from HEAD after a whole-file `ruff format` had added ≈700 lines of noise.
- The e2e suite from a fresh book: 22 failures on the accumulated database, 19 of them estate defects — `organisations.results[0]` is a deactivated synthetic org after earlier runs (`403 organisation_inactive`; 24 sites → `pickDemoOrg`), plus date literals in the `reports` and `banking` specs. Two filing specs file into a period that must have ENDED; on a first-year book they now skip with an explicit reason. Clean run: **91 passed / 3 skipped / 0 failed** (derived: the full run's 91/2/1 plus the two rows re-run to skips).
- The mobile navigation: works, no Tailwind v4 bug (`translate: 0px`, `visibility: visible`, scroll lock, Escape closes) — `docs/screenshots/p341_*`, 11 PNGs + evidence.
- `scripts/bootstrap_demo_substrate_session40.sh`: idempotent for the standing (already-verified) identity — login-first, ceremony skipped (RED first with a stub API: `tests/security/test_substrate_bootstrap_idempotent_p341.py`, 2 rows). `scripts/gc_probe_orgs.py`: statutory-evidence rows removed before the probe org (no more `ProtectedError`).
- The harnesses: `_original_default` read the login envelope one level too shallow; fixed in both. Local runs: zero-filing all PASS; live-API 42/44.

**Environment.** The sandbox stack from the prior session (PG 17 rootless, Redis, the backend venv, the web dev server) still up; a fresh demo identity (`demo.p341@ledgersg.sg`, UEN `202612346M`) seeded the canonical book — the canonical UEN is held by the long-lived demo organisation and the ownership gate refuses a second registration of it.

**Open.** The reset path's VERIFY on an emptied canonical world (recovery = the fresh-identity bootstrap); the two InvoiceNow coverage rows (cohort ruling); the v1.2.110 rung family and the owner rulings (unchanged); the z-mirror demo account lock (operator-side; the mirror and the Hostinger demo are unreachable from this sandbox).

**Pre-existing at HEAD.** `tests/security/test_recovery_artefacts_p330.py` carries two red rows (f2c, g1a) — untouched this wave, deterministic here; the owner's post-P340 commit `f7942b8f` changed the recovery script's parity step to skip on an unreadable dump section where the P330 row expects an abort. Registered for an owner ruling (abort vs skip).

**Corpus.** Manifest P341/session_687: backend 6057 (+2), web unit 1554 (+0), e2e 94 (+0), badge 7705; schema v1.2.109 HOLDS; CHANGELOG 3.162.0; AGENTS/PAD 3.162.0; ledgersg_SKILL 2.112.0; CLAUDE 2.223.0; API guide 3.127.0; AUDIT_INDEX 99 reports re-pinned to P341.
