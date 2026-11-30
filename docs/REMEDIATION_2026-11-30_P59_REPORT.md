# LedgerSG — Remediation Report P59: The CI Blind Spot — The Mobile-Nav Contract That Never Ran in CI

**Date executed:** 2026-11-30 (session 138) · **Report written:** 2026-11-30 (session 140, the P60 truth-completion sprint — this file is the artifact the P59 session's time budget could not write; every claim below is re-verified against the pushed tree at commit `856bf901` and its successors)
**Plan:** `docs/REMEDIATION_PLAN_2026-11-30_P59.md` (committed `70c7d194`) · **Code:** `a088f442` · **Screenshots + the mypy re-pin:** `54486660` · **Logs:** `856bf901`
**Base:** `520430a5` (post-P58) · **Sandbox path:** the SECOND consecutive partial recycle (repo/Redis/venv/node_modules gone; the PG data dir survived — the §3 repair path)

---

## 1. The executed fixes (all TDD, RED-first)

### FE-P59-M1 — `apps/web/e2e/mobile-nav-ci.spec.ts` (the headline)

The mobile-nav contract (the user's standing concern: the Tailwind v4 `translate` transition, the P13/H-2 visibility trap, the P12 overlay/Escape contract, the desktop band) only ever ran against a live dev stack: `mobile-nav.spec.ts` carries a file-level `test.skip(!apiUrl)`; the CI e2e subset ran the 11 no-backend files only; the standalone 17/17 audit needs a backend login; the P23 vitest suite asserted class tokens, not compiled CSS.

The fix: a no-backend spec that route-mocks the three auth calls (`/auth/login/`, `/auth/me/`, `/auth/organisations/`) with faithful fixtures (the exact live response shapes, the `session_hint` cookie header, the real dashboard-metrics object), logs in through the REAL login UI, then asserts the compiled-CSS contract at 375/1280.

- RED: 4/4 failed on the first run (the login POST never completed).
- Two hard-won lessons in the route-mocking, both now documented in the spec's comments:
  1. **Playwright's route registration is LIFO** — the catch-all `**/api/v1/**` must be registered FIRST (consulted last) or it shadows the specific fixtures.
  2. **A parenthesized/em-dashed mock token value breaks the auth flow** (`MOCK_ACCESS` carried a prose aside; the simplified token works).
- GREEN: 4/4. **The CI-shape proof: 15 passed / 38 skipped with the backend process STOPPED** (was 11 passed before P59). The live `e2e:full`: **53/53** — the spec is a clean superset (route interception takes precedence over a live backend).

### FE-P59-M2 — the vitest compiled-CSS companion

`apps/web/src/components/layout/__tests__/shell-compiled-transition-css.test.ts` (3 tests): feeds the REAL `globals.css` (the app's `@theme` + `@import "tailwindcss"` + `@import "tw-animate-css"`) plus the Shell's REAL class list through the REAL Tailwind 4.2.1 `compile()` engine, and asserts the emitted rules:

- `.transition-\[transform\,translate\,visibility\]` → `transition-property: transform,translate,visibility` (the v4 standalone-property contract — a transform-only emission is the Trap 5(b) dead-config shape);
- `.-translate-x-full` → `--tw-translate-x: -100%` + `translate: var(--tw-translate-x) var(--tw-translate-y)` (the STANDALONE translate property, not v3's `transform: translateX(...)` matrix);
- the `md:translate-x-0` / `invisible` / `md:visible` variants at the desktop band;
- `duration-300` → `transition-duration: 300ms` (a 0s duration means nothing interpolates — the snap shape).

jsdom cannot apply the compiled stylesheet, so the engine-output assertion IS the compiled truth. RED-proven: dropping `translate` from the class list fails the test; restoring passes 3/3.

Two engine lessons, both in the test's comments: `compile()` needs an explicit `loadStylesheet` (the `@import` resolution), and `build()` takes an ARRAY of candidates (a single joined string emits nothing).

### BE-P59-M2 — `make lint-scripts` (INFO-P58-1 closed)

The `scripts/` tree (the probes, the substrate trilogy, the ratchets) sat outside every lint gate — exactly how the P58 L-batch (unused imports, dead counters) survived. The new Makefile target runs the same closed-class mechanical selector over `../../scripts`, wired as a CI step after lint-mechanical. **43 mechanical findings → 0**: 39 auto-fixed (F401×25, I001×14) + 4 hand-fixed (the `mypy_ratchet.py` B904 raise-from pair; the `gc_probe_orgs.py` dead counter — `deleted_entries` now feeds the DELETED line with the actual two-phase count instead of the pre-count; the `rls_smoke.py` dead local). Every touched script's own probe re-run green (ratchet OK, rls 13/13, the GC's collect dry-run, the P58 probe S1/S5). The non-mechanical remainder (E501×27, S603/S606 subprocess shapes — intentional in dev tooling) stays registered.

### BE-P59-M3 — the E501 production batch

37 lines wrapped across 19 files (`scripts/p59_wrap_e501.py` carries the exact pairs; line-wrapping only). Production E501 **37 → 0** (the tests-tree 76 stayed registered per the two-tree convention — closed the next sprint by P60). The wrap exposed `invoicing/tasks.py`'s missing `list[str]` type params — the mypy count SHRANK: **RATCHET OK 859/860**, honestly re-pinned to **859** (`scripts/.mypy_baseline`).

### BE-P59-M4 — the S110 polish

The four silent `except: pass` sites now log their root cause at debug: the two XSD schema loads in `xml_validation_service.py` (the fail-closed posture at `_validate_xsd` still reports the ABSENCE — P9/S-3 unchanged), the no-DB rollback guard in `common/exceptions.py`, the invalid-token return in `tenant_context.py`. **S110: 4 → 0.** Pytest 1199P/5S re-proven (the fail-closed gates all assert the closed posture).

## 2. The P59 gate (measured on the remediated tree)

backend pytest **1199P/0F/5S** · `make lint-mechanical` 0 · `make lint-scripts` 0 (new) · `make lint-mypy` **859/859** (re-pinned from 860) · ruff production E501 **0** / S110 **0** (N818×1 registered) · vitest **786/786** (94 files — 783 + the 3 companion tests) · tsc 0* · eslint 0* · the no-backend CI-shape playwright run **15P/38S** · e2e:full **53/53** · rls_smoke **13/13** · mobile-nav **17/17** + the translate probe PASS · the P46-P58 standing probes re-PASS (the P58 probe 5/5) · `make substrate-reset` RESET OK · 8 screenshots (424-431).

\* **the honest asterisk:** the tsc/eslint zeros were true for the sprint's final tree as measured — but the P60 audit found the P59 companion had shipped an UNUSED `@ts-expect-error` that makes `tsc --noEmit` fail TS2578 on the pushed tree. The P59 session ran vitest + eslint on the new file but never re-ran the tsc gate after the diff. The defect and its fix are P60-C1 (commit `39b789b3`): the directive's premise (Tailwind 4.2.1 ships no types for `compile`) was false — the import is fully typed and the directive is simply deleted. This report records the regression rather than papering over it: a report that hides its sprint's own defect is a false report.

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/424-431_*_session138.png`): the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-pixel before capture.

## 4. What P59 deliberately did not do (the carry-forward)

- **The P59 report file** — written by P60 (this file).
- **The tests-tree E501 ×76** — closed by P60.
- **The docs version batch** (README P59 section, CLAUDE/AGENTS status lines, PAD/SKILL, the ci.yml "11 specs" comment) — closed by P60.
- **N818** (`LedgerSGException`, 18 usages) — the standing rename-churn deferral, unchanged.
- **The schema/product decisions** (INFO-48-1 persisted-recognition-state, INFO-48-2 currency-allocation model, the audit-log RLS `WITH CHECK (TRUE)` surface) — registered, not this sprint's.
- The standing P21-P58 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The nav contract's CI coverage: **proven by execution** (the backend-stopped run).
- The compiled-CSS companion's RED: **proven by execution** (the dropped-`translate` run).
- The mypy shrink: **proven by the ratchet's own count** (859 < 860, re-pinned with the tool's `--update-baseline`).
- The tsc regression: **proven by execution** (TS2578 on the pulled tree, before the P60 fix).
