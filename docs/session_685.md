# Session 685 — 2027-01-01 — P340: the audit-register closure wave

## What this wave did

The eight independent audit reports were reconciled at source on the untouched tree (no code had changed since the prior review HEAD). The z-mirror dev/demo posture rows and the Django 6.1 upgrade are out of scope by instruction; the z-mirror rebuild is owner-side. Five validated code rows plus one new product defect were fixed test-first, each RED observed before its fix:

- **The health check's 503 under `ATOMIC_REQUESTS`** (2026-12-31_2 C-02). Two transaction openers preceded the view's `try` — Django's per-request wrapper and the audit middleware's own `atomic()`. Both are now exempt on the health path; the typed 503 with the `audit_emit` block is produced when the database is down.
- **The step-up contract completed** (the auth review's MFA-02/MFA-04). Member invite and revoke now ride the `role_grants` gate; payment creation without allocations and payment void ride the `payments` gate. A factor-less actor is untouched.
- **The MFA row locks carry their own `atomic()`** (2026-12-31_2 M-01) — no more `TransactionManagementError` for callers outside a request.
- **A new organisation's first fiscal year contains today** (NEW). A December, June or April fiscal start created on an earlier month used to seed a future-only year; the organisation could not post anything dated today.
- **The live-audit harness completes its filing legs**: it files the most recent closed period and reads the InvoiceNow coverage before filing. On the remediated local stack the F5 → GL 1600 → F7 → GL 1600 → supersession → immutability chain executes for the first time (42 PASS / 2 FAIL of 44; the two coverage rows are registered).

## Environment

Rebuilt from scratch on this sandbox with the repo's own scripts: PostgreSQL 17 rootless, Redis 7.2.5 from source, the backend venv (Django 6.0.11 / DRF 3.18.3), the web dependencies + Chromium; both databases loaded at the 48/158 census; the framework migrate, the beat seed, both daemons and the substrate bootstrap green. The lesson about background legs on this sandbox is recorded in the dev-sandbox skill's P340 addendum.

## Mobile navigation

It works at 390×844: the drawer renders all eight routes, body scroll locks while it is open, Escape closes it, and the compiled transition is `transform, translate, visibility` (the Tailwind v4 `translate` trap is avoided). There is no Tailwind CSS v4 bug. Eleven screenshots are saved as `docs/screenshots/p340_*`; the evidence JSON sits beside them.

## Gates

- Static: ruff ×2 clean · mypy 0/0 (product) + 3425/3425 (tests) · the atomic-error lint clean · the env-example sweep zero drift · the corpus + new families 204 passed.
- Web: vitest 1554/1554 (195 files) · tsc 0 · eslint 0 · npm audit 0.
- Backend, complete run on the code-fixed tree: 15 failed / 6027 passed / 7 skipped before the close-out fixes — 9 of the 15 fixed in-wave (2 from this wave's own gates, 2 audit-index, 1 mypy, 4 re-verified), 5 are a pre-existing 2027-01-01 date-rollover class, 2 recovery-drill rows are environment-bound here (the rootless `psql` on `PATH`). The complete run was not repeated on the exact final tree; the affected families were re-run green.
- Playwright: 61 passed / 30 failed / 1 by-design skip. The 30 trace to `2026-` date literals in the specs (the same rollover class) — pre-existing, registered first for the next wave. The mobile navigation was verified directly (compiled transition, scroll lock, Escape) with eleven screenshots.

## Not done

- A live boot of either Docker stack (no daemon here) — both validate statically; the health checker's self-test passes.
- The v1.2.110 schema rung family, the tax/accounting-owner rulings, the design-registered MFA rows, the two live-harness coverage rows — all registered in the plan.
- Django 6.1 and the z-mirror rebuild, by instruction.

## Files

- `docs/REMEDIATION_PLAN_2027-01-01_P340.md`, this file, `CHANGELOG.md` (3.161.0), `worklog.md`
- `apps/backend/config/urls.py`, `apps/backend/common/middleware/audit_context.py`, `apps/backend/apps/core/services/{mfa_service,membership_service,organisation_service}.py`, `apps/backend/apps/core/views/members.py`, `apps/backend/apps/banking/services/payment_service.py`, `apps/backend/apps/banking/views.py`
- `apps/backend/tests/security/test_{health_atomic_requests,mfa_lock_outside_atomic,step_up_contract_completion}_p340.py`, `apps/backend/tests/core/test_first_fiscal_year_covers_today_p340.py`
- `apps/web/audit_live_api.py`, `API_CLI_Usage_Guide.md` (3.126.0), `docs/DEPLOYMENT.md`, `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`, the version and count cells (AGENTS, PAD, README, CLAUDE, ledgersg_SKILL, the poster, TESTING.md, the docker family), `docs/screenshots/p340_*`
