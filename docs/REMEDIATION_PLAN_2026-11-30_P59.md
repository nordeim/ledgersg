# LedgerSG — Remediation Plan P59: The CI Blind Spot — The Mobile-Nav Contract That Never Runs in CI + The Mechanical Debt Register

**Date:** 2026-11-30 (session 138)
**Prior:** `docs/REMEDIATION_PLAN_2026-11-30_P58.md` (closed by `docs/REMEDIATION_2026-11-30_P58_REPORT.md`)
**Audit scope:** the P58 artifacts themselves (the self-audit — the ratchet, the compactor, the reset gate, the GC guards, the UP rewrites) + the standing register remainder.
**Baseline reproduced before any change (all green, exact P58 numbers):** backend 1199P/0F/5S · vitest 783/783 (93 files) + coverage ratchet · tsc 0 · eslint 0E/0W · `make lint-mechanical` 0 · `make lint-mypy` 860/860 · ruff production 42 / tests 73 · rls_smoke 13/13 · mobile-nav 17/17 (the eighty-sixth settlement) + `translate` probe PASS · the P46-P58 standing probes re-PASS (P58 5/5) · `make substrate-reset` RESET OK · npm audit 0.

---

## 1. The findings (validated against the codebase this session)

### P59-1 (High — the headline): the mobile-nav contract NEVER runs in CI

The user's standing concern ("check whether the mobile navigation menu is working as expected; look out for TailwindCSS v4 related bugs") is verified green **only on a live dev stack**:

- `apps/web/e2e/mobile-nav.spec.ts` (7 tests — the toggle, Escape, auto-close, the desktop band, the visibility trap, the hit target, the axe scan, the `translate` transition) carries a file-level `test.skip(!apiUrl, ...)` — it needs `E2E_API_URL` (a live Django + Redis + the demo substrate) because it logs in through the real UI.
- The CI e2e job runs the **no-backend subset only** (11 specs: auth×3, navigation×6, p10 registration×2 — the "always-green" P18/CFG-L1 set). The nav contract is structurally absent from CI.
- The standalone `scripts/mobile-nav-audit.js` (17/17) also logs in via the dashboard (session-30 fix) — backend required.
- The vitest `shell-drawer-transition.test.tsx` (P23/FE-M1) asserts **class tokens** (`transition-[transform,translate,visibility]`, `-translate-x-full`) — it cannot catch a Tailwind v4 compilation regression (the class token stays while the compiled `transition-property` loses `translate`); the compiled-CSS truth lives only in the backend-gated probes.

**The consequence:** a Tailwind v4 upgrade, a `globals.css` refactor, a PostCSS config change, or an accidental class edit could silently break the drawer slide / visibility trap in CI, and the first signal would be a human on a phone. This is the exact regression class the repo's own Tailwind-V4-Validation-Report.md Trap 5(b) documents — dead animation config that every functional probe misses.

**The fix (T1+T2):** a NEW no-backend playwright spec `e2e/mobile-nav-ci.spec.ts` that uses `page.route()` to intercept the three auth calls (`/api/v1/auth/login/`, `/api/v1/auth/me/`, `/api/v1/auth/organisations/`) with faithful fixture bodies (the exact response shapes verified live this session), logs in through the REAL login UI, and then asserts the compiled-CSS mobile-nav contract at 375/800/1280: the toggle visible below md, the closed aside `visibility:hidden`, the open/close cycle, the overlay, the `transition-property` containing `translate` (the v4 standalone-property truth), the Escape close, and the desktop band (toggle hidden, aside sticky+visible). Plus a vitest companion that mounts the Shell with the mocked auth provider and asserts the aside's `style.transitionProperty` resolves through the REAL compiled CSS (jsdom + the app's actual stylesheet — or, if jsdom cannot load the Tailwind build, a build-time assertion documented in the spec). This makes the CI e2e subset grow 11 → 12+ files and the nav contract a **first-class, always-run CI gate**.

### P59-2 (Medium): the scripts/ tree sits outside every lint gate (INFO-P58-1, executed this sprint)

`ruff check ../../scripts` → **85 findings**: F401×25 (unused imports — including `BankTransaction`-class leftovers in probe scripts), I001×14, E501×27, S603×8, B904×2, E702×2, F841×2, F541/S108/S110/S606/SIM105×1 each. The P58 L-batch survived **because** nothing lints `scripts/`. The Makefile's `lint-mechanical` covers `apps common config tests`; the mypy ratchet covers `apps common config`.

**The fix (T3):** a new `make lint-scripts` target running the SAME closed-class mechanical selector over `scripts/` (W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741 — 39 of the 43 auto-fixable now, the rest hand-fixed), wired into the CI backend job after lint-mechanical. The E501×27 and S603/S606 (subprocess shapes in dev tooling — intentional) stay REGISTERED, not fixed this sprint (scope discipline: mechanical-only, zero behavior change, each script re-proven by its own probe after the touch).

### P59-3 (Medium): the production E501 batch — 37 lines across 19 files

The registered remainder from P58 (`docs/REMEDIATION_2026-11-30_P58_REPORT.md` §5). Hotspots: `apps/coa/services.py` ×7, `document_service.py` ×4, `common/test_runner.py` ×3, `contact_service.py` ×3, `core/urls/__init__.py` ×3. All are line-wrapping only (the ruff E501 selector is not in the mechanical set; these are the semantic-scope findings).

**The fix (T4):** the full ×37 production batch, hand-wrapped (comments and call sites — no behavior change), with the tests/-tree ×73 staying registered for a follow-up (the two-tree convention keeps production and tests separate; mixing a 110-line wrap batch in one sprint is review-noise, and the production set is the one the mypy ratchet also watches).

### P59-4 (Low): the S110 ×4 polish — log the swallowed exception

`xml_validation_service.py:63,73` (schema loads — the failure IS reported one level up by the fail-closed `_validate_xsd`, but the root cause is invisible in logs), `common/exceptions.py:212` (the no-DB rollback guard, `pragma: no cover`), `tenant_context.py:210` (the invalid-token None return — the view handles it). None are defects (verified: the fail-closed posture holds at every level); all four gain a `logger.debug` with the exception so an operator can see WHY a schema failed to load / a token was rejected.

**The fix (T5):** four `logger.debug(...)` additions. The N818 (`LedgerSGException` rename, 18 usages) stays REGISTERED — a public-API rename churn with zero behavioral gain, deferred by the same reasoning as P58.

### P59-5 (Low): the CI comment drift

`ci.yml`'s backend-test banner still narrates the count history through P57 while the tree is at P59; the ruff comment was updated to 42 in P58 but the e2e job's "11 always-run" comment will drift the moment T1 lands (11 → 12 files). One truth pass at execution time (T6).

---

## 2. What this plan deliberately does NOT do

- **No schema changes** (v1.2.2 carries forward) — the audit-log RLS `WITH CHECK (TRUE)` surface and INFO-48-1/48-2 remain registered schema/product decisions, not this sprint's.
- **No N818 rename** (18 usages, public API churn — deferred with the reasoning recorded).
- **No tests/-tree E501 batch** (×73 — the follow-up mechanical sprint; production ×37 only this time).
- **No changes to the live e2e suite's contracts** (the 49-spec set, the serial workers, the substrate dependencies — untouched; the new spec is additive and no-backend).
- **No frontend production changes** — the new spec and the vitest companion are test-tree only (`e2e/` + `__tests__/`).

## 3. The TDD contract per task

Every code change lands RED-first with the proof in the commit message:
- **T1 (the spec):** RED = the spec file absent from CI's no-backend set (`npx playwright test --list` shows 11 files, no mobile-nav contract); GREEN = the new spec passes under the no-backend run (`npx playwright test` with no E2E_API_URL) AND the live run stays green (route interception is a superset — with a backend present the fixtures still serve).
- **T2 (the vitest companion):** RED = the compiled-CSS truth untestable (the current test asserts tokens only — prove by asserting `transitionProperty` and watching it fail against a deliberately-broken class, then restore); GREEN = the companion asserts the real compiled list.
- **T3 (lint-scripts):** RED = `make lint-scripts` exits 1 at 43 mechanical findings; GREEN = exit 0 after the auto-fix + hand-fix, with every touched script's own probe re-run green.
- **T4 (E501):** RED = `ruff --select E501` production 37; GREEN = 0 (tests 73 unchanged, registered).
- **T5 (S110):** RED = the four sites swallow silently (proven by reading); GREEN = `logger.debug` at each, `ruff --select S110` production 0.
- **T6 (ci.yml truth):** the e2e comment reflects the new file count; the backend banner gains the P59 line.

## 4. The gate (post-change, the full matrix re-executed)

backend pytest · `make lint-mechanical` · **`make lint-scripts` (new)** · `make lint-mypy` (the pin must HOLD at 860) · ruff production (42 → **5**: E501 0, S110 0, N818 1 remains registered) / tests 73 · vitest 783 + the new companion (783 → 784+) · tsc 0 · eslint 0 · **the no-backend playwright run (CI shape) with the new spec** · the live e2e:full 49/49 ALONE · rls_smoke 13/13 · mobile-nav-audit 17/17 + translate probe (the live truth) · the P46-P58 standing probes · `make substrate-reset` · build:server + prod-CSP 5/5 · npm audit 0 · 8 screenshots (424-431) · the .env.example zero-drift re-verify.

## 5. The deliverables

The plan (this file) · the P59 report · the session-138 log · the worklog entry · the screenshots 424-431 · the docs truth pass (README P0-P59, CLAUDE/AGENTS/SKILL/PAD bumps, DEPLOYMENT's CI-notes, the API guide re-validated — no drift expected: zero API surface changes) · the commits + the SSH-wrapper push to main.

## 6. The open decisions (made, with reasoning)

- **Route-mock vs a CI Django service for the nav spec:** route-mock. A CI Django+Redis+schema service would double the e2e job's runtime and re-implement §1-§11 in YAML; the mocked bodies are the exact live shapes (verified this session), and the CONTRACT under test is the compiled CSS + the toggle behavior — not the backend.
- **Fixture fidelity:** the login fixture sets `document.cookie = "session_hint=1"` semantics via the interception (the response headers carry the cookie the real backend sets) so the auth provider's cold-boot path is exercised faithfully.
- **The vitest compiled-CSS approach:** jsdom does not apply Tailwind's compiled stylesheet to `getComputedStyle`. The companion therefore asserts at the SOURCE level (the class token) PLUS a build-level check: the spec greps the compiled CSS chunk for `.transition-\[transform\,translate\,visibility\]` → `transition-property: transform,translate,visibility` — the exact compiled truth the live probes check, verified against the dev build artifact. (If the chunk name is hashed/unstable, the spec reads the CSSOM via a real browser assertion instead — decided at execution time with the proof in the commit.)
