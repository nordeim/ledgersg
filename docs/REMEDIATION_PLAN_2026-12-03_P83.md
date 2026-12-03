# LedgerSG — Remediation Plan P83: The Live-E2E-in-CI Pass (F-05) + The CI-visible Truth Corrections (F-10/F-11/F-06 single-line items)

**Date:** 2026-12-03 (session 185/186)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P82.md` (executed at `4d9012ae`; the user's `6ae7a575` added session_185 — the P82 transcript)
**Inputs validated this session:** audit report 2's **F-05 (MEDIUM, VERIFIED)** — *"CI never runs the live e2e suite"* — re-verified against `.github/workflows/ci.yml` this session: the `e2e-tests` job runs `npx playwright test` with **NO `E2E_API_URL`** (the 15 no-backend specs pass; the 38 backend-gated specs skip — "CI shape 15P/38S"), while `test:e2e:full` (53 specs) is a local/dev-stack gate only. The audit's recommended fix: *"CI job with PG+Redis services, schema load, bootstrap substrate, E2E_API_URL, --workers=1; keep the no-backend subset as the fast lane."*

## 1. The finding (verified in source, this session)

**The API↔UI contract is only checked on dev hosts.** The 53-spec live suite — the one that exercises real money flows through the real Django + PG + Redis stack (auth/invoices/banking/ledger/reports + the mobile-nav specs against the compiled Tailwind v4 output) — never runs in CI. A regression in the API envelope, the JWT cookie flow, or the demo-substrate contract that the backend-gated specs assert would ship GREEN from CI (the no-backend subset mocks those paths by design).

Verified seams:

1. **The workflow** (`.github/workflows/ci.yml` lines 345–396): the `e2e-tests` job has services = none; `npx playwright test` with no `E2E_API_URL`; its own comment block says *"The live suite (e2e:full, 53 specs) stays a local/dev-stack gate: it mutates shared backend state and needs Django + Redis + the demo substrate"* — the P83 premise is that this is exactly what a CI job can and should own (an ephemeral per-run PG/Redis pair, like `backend-tests` already does).
2. **The precedent in the same file**: the `backend-tests` job (lines 80–262) ALREADY runs PG 16 + Redis 7 service containers, creates `test_ledgersg_dev`, loads `database_schema.sql` via `psql -f`, and boots nothing else. The live-e2e job needs: the same services, the schema loaded into **`ledgersg_dev`** (the dev DB name the dev-stack settings read), the backend venv, `manage.py runserver` in the background, the bootstrap substrate script, and `E2E_API_URL=http://127.0.0.1:8000 npx playwright test --workers=1`.
3. **The bootstrap** (`scripts/bootstrap_demo_substrate_session40.sh`, 163 lines): takes the base URL as $1, is idempotent, and the dev e2e contract requires the FIRST run of a fresh DB to be green (P20's own fix). Re-runnable, exit-code-gated — CI-shaped.
4. **The serial contract** (`playwright.config.ts`): `fullyParallel: !liveBackend` and `workers: liveBackend ? 1` — the config itself enforces the serial live suite, so CI cannot accidentally re-introduce the race the P16/FE-M4 fix closed.

## 2. The plan (TDD, RED-first)

### T1 — the CI workflow gate (the standing probe, RED first)

A new probe `scripts/p83-probe-ci-live-e2e.py` (the p63/p72f3 idiom — a REAL YAML walk, not a grep): asserts that the workflow file defines an e2e-live job with (a) postgres + redis service containers, (b) a schema-load step targeting `ledgersg_dev`, (c) a substrate bootstrap step, (d) a backend boot step (`runserver` in the background), and (e) `E2E_API_URL` exported in the test step's env with `--workers=1`. RED today (no such job) → GREEN when the job lands. The probe joins the same idiom class as `p63-probe-gate-wiring.py` (4/4) and `p72f3-probe-ci-audit-scope.py` (5/5).

### T2 — the job itself (the fix)

A new `e2e-live` job in `ci.yml`, after `e2e-tests`, modeled on `backend-tests`' service shape:

1. `runs-on: ubuntu-24.04` (the P72 pin doctrine — no drifting `ubuntu-latest`).
2. Services: `postgres:16` (POSTGRES_USER `ledgersg`, per-run password, POSTGRES_DB `ledgersg_dev`) + `redis:7`, both health-gated (the exact options block from `backend-tests`).
3. Python 3.12 + the venv: `pip install -e ".[dev]"` (the backend-tests shape).
4. Schema load: `createdb test_ledgersg_dev` is NOT needed here; the job loads `database_schema.sql` into **`ledgersg_dev`** with `psql -f` (the dev-settings DB), then `manage.py migrate --noinput` for the framework tables (§9's documented dev-boot sequence).
5. Backend boot: `nohup python manage.py runserver 127.0.0.1:8000 --noreload &` + a `curl` readiness wait on `/api/v1/health/` (the §11 idiom).
6. Substrate: `bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000` (the e2e contract's documented first-run-green bootstrap).
7. Frontend: `npm ci` + `npx playwright install --with-deps chromium` (the bounded-retry shape from the e2e-tests job).
8. The suite: `E2E_API_URL=http://127.0.0.1:8000 npx playwright test --workers=1` (53/53 expected; the config's own serial contract).
9. The report artifact uploaded `if: always()` (the existing pattern).
10. The job is added to `ci-summary`'s `needs` + the overall-status condition (the summary must reflect the live lane).

The no-backend subset job stays untouched — the fast lane keeps its shape (the audit's own instruction: *"keep the no-backend subset as the fast lane"*).

### T3 — the F-10 test gap (the overdue sweep's own unit gate)

The audit's F-10 was closed P81-side (the `peppol-overdue-sweep` beat row + `mark_overdue_documents_task`), and the seeder's rows are test-pinned (the `TestBeatTaskSeeding` idempotence test) — but **the task function itself has zero direct test coverage** (verified: `grep -rn mark_overdue apps/backend/tests/` → 0 hits). A RED-first test `tests/peppol/test_overdue_sweep_p83.py`: an APPROVED document past its due date flips to OVERDUE; a future-dated one stays APPROVED; a non-APPROVED status is untouched; the return shape `{"marked": n}`. (The task's org-iteration + tenant-context shape needs a fixture with two orgs to pin the RLS scoping.)

### T4 — the docs-truth corrections (the F-06/F-08/F-11 single-line register)

The corpus-truth GATE (F-06's generated status block) is a P84-scale feature — deliberately NOT this sprint. But the three CI-visible single-line corrections are, because the new CI lane makes them observable on every push:

1. **F-08 (the README badge line 4)**: `security-100%25` → the scoped claim ("security: findings register closed" wording per the audit's fix note). The WCAG badge is already AA (line 6) — verified correct; line 95's "WCAG AAA Accessibility" bullet is the remaining overstatement (→ AA, matching globals.css's own header).
2. **F-11 (the README Quick Start §2)**: verified ALREADY sequenced (role+DB creation before the schema load, superuser used, Redis in prerequisites) — the P82-era fix landed. The remaining gap the audit named: the `open http://localhost:3000` line (line 1410) is macOS-specific — replace with a curl check (the §11 idiom) so it is host-agnostic.
3. **F-16/F-06 (the CLAUDE.md status table line 144)**: "1199 tests passing" → the live number (1320) + the "Latest Milestone: P40" header (line 150) → P82 (the audit's named drift; the header block above already says P82). Single-line, no structural rewrite (the full corpus-truth machinery stays P84).

### T5 — the vitest/playwright config verification (the user's explicit ask)

The repo already ships a complete Vitest + Playwright configuration (`vitest.config.ts` with the jsdom/react environment, the coverage ratchet, the per-glob lib floor; `playwright.config.ts` with the chromium default + the full-matrix opt-in, the serial live contract, the webServer self-boot). The P83 verification: (a) `npm test` (795/795) and `npm run test:coverage` both green on the CI-shaped tree — already proven by the frontend-tests job shape this session; (b) the coverage ratchet thresholds unchanged (no source change this sprint); (c) the `test:all` chain documented in package.json remains the local one-shot gate. No config-file change is required for correctness; the deliverable is the verification record in the report + the new CI lane that runs the playwright suite against a real backend.

## 3. What this plan deliberately does NOT do (the honest scope)

- **F-06's standing corpus-truth gate** (the generated status block injected into all 8 docs) — P84, per the audit's own sequencing.
- **F-07's membership-cache invalidation** (P85) and the SECURITY DEFINER read functions — architectural, registered.
- **F-12's BCRS UI affordance** (per-line toggle + gates) — P86-scale frontend work.
- **F-13's repo hygiene** (LFS/screenshots/skills submodule) — structural, needs an operator decision on history.

## 4. The expected gate (every number to be executed post-change)

pytest **1320 + T3's new tests** (the overdue-sweep unit batch) · vitest 795/795 (inertness — the web tree unchanged) · tsc 0 · eslint 0 · mypy 631/823 (unchanged) · the new probe 5/5 · `e2e:full 53/53` re-run live · mobile-nav 17/17 + translate PASS (the TWENTIETH consecutive sprint) · the README badge recomputed if the suite count moves · screenshots (the session-186 set) · the docs batch (README badge/bullet, CLAUDE status lines, AGENTS P83 header, worklog, session_186, DEPLOYMENT §15/§16 note, the API guide addendum if any observable behaviour changed — none expected: the sprint is CI + test infrastructure).

## 5. The validation record (pre-execution, this session)

- The baseline matrix reproduced BEFORE any change: **pytest 1320P/0F/0S · vitest 795/795 · tsc 0 · eslint 0 · mypy 631/823 (ratchet OK) · e2e:full 53/53 (3.8m, --workers=1) · mobile-nav 17/17 + translate PROBE PASS · the p47/p48/p53/p54/p55/p58/p62/p63/p72f3 probes PASS** — the P82 documented gate, byte-for-byte.
- The workflow's e2e job verified: no `E2E_API_URL` anywhere in `ci.yml` (grep: 0 hits outside comments); the `needs:` summary lists four jobs (no live lane).
- `mark_overdue_documents_task` verified present (`apps/peppol/tasks.py:322`) with zero direct test consumers.
- The Quick Start verified already-sequenced; the `open` line verified present at README line 1410.
