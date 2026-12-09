# LedgerSG — Remediation Report P68: The Dead Seam (the P0/L-06 Residue — Unreferenced Service Methods, the Test-Only Money Class, the Never-Imported Dependencies, and the Unrendered Banking Component, on Both Stacks)

**Date executed:** 2026-12-01 (session 156) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-12-01_P68.md` · **Base:** `cd3f854d` (the user's session-155 log commit over the P67 pushes)
**Sandbox path:** a FULL-SURVIVAL recycle — the repo, PG (binaries + data dir + socket), Redis, the backend venv, node_modules and the :3000 web server all survived; only the two daemonised backends needed re-daemonisation (:8000 as `ledgersg`, :8001 as `ledgersg_app` via the double-fork daemonizer). The substrate was reset to canonical and every P67 baseline number reproduced exactly BEFORE any change.

---

## 1. The executed deletions (all proven dead by live reference sweeps BEFORE the plan was written; all gates re-run after)

### P68-M1 (the headline): the P0 audit's L-06 dead-code register — closed after 47 sprints, on BOTH stacks

**The provenance:** the P0 audit (`LedgerSG_Code_Review_Audit_Report_2026-11-21.md`, L-06) registered exactly this class — "Dead code and duplicate money abstractions (`py-moneyed` is a declared but unused dependency)... **Delete; one money type only**" — and the P0 remediation de-phantomed `get_f5_json` (fixed its phantom attrs) instead of deleting it. The class stood through every sprint since.

**The findings, every one proven by the session's own sweeps (AST def-collection + whole-tree token/reference counting, then targeted greps):**

- **8 zero-reference service-layer methods** (verified: zero references anywhere in apps/common/config/tests/scripts — only the def line):
  - `apps/gst/services/calculation_service.py` — `calculate_tax_inclusive_gst` (the tax-inclusive back-calculation; the LIVE GST paths speak `calculate_line_gst`/`calculate_document_gst`, called from `gst/views.py` and `document_service.py`) and `validate_gst_precision`.
  - `apps/gst/services/return_service.py` — `get_f5_json` (the P0 L-06 item itself: API-shaped, never routed to any view).
  - `apps/gst/services/tax_code_service.py` — `validate_tax_code_for_invoice` and `get_current_gst_rate`.
  - `apps/peppol/services/transmission_service.py` — the three private `_get_mapping_service`/`_get_generator_service`/`_get_validation_service` lazy accessors (the attributes they wrap are used DIRECTLY at the real call sites; the accessors were never called — dead since the pre-P0 "PEPPOL completion" scaffold).
- **The `Money` class** (`common/decimal_utils.py:285-362`, ~78 lines) — production code exercised ONLY by its own `TestMoneyClass` (7 tests): test-only production code, the duplicate money abstraction the P0 audit said to delete (the repo's documented convention is `money()`).
- **`py-moneyed==3.0`** — a declared dependency NEVER imported anywhere in the backend (the P0 audit's exact words: "a declared but unused dependency"). Removed from `pyproject.toml` (no lockfile exists) + uninstalled from the venv.
- **`next-themes@^0.4.6`** — the npm sibling: declared, never imported (zero `next-themes`/`ThemeProvider`/`useTheme` references). Removed via `npm uninstall` (package.json + package-lock.json together).
- **`match-suggestions.tsx`** (+ its 130-line test file) — a presentational component NEVER rendered since the pre-P0 scaffold commit `b7283de4` ("banking components", 2026-03-06); its only importer was its own test; no backend payment-match endpoint exists. The exact "dead weight presenting as capability" class.

**The fix (TDD, RED-first on BOTH stacks):**
- **RED (backend):** the new standing gate `tests/security/test_no_dead_service_methods_p68.py` — an AST walk of the service seam (`apps/*/services/*.py` + `apps/*/tasks.py`) collecting every non-dunder, non-framework-dispatch def, then a whole-tree token/reference count over apps + common + config + tests + scripts: a def whose name appears ONLY at its own def site(s) is dead and flagged. The counting is deliberately CONSERVATIVE (tokens anywhere — comments, docstrings, same-named siblings — count as references: the gate can never false-flag; a masked dead method is a false negative, not a false positive). **RED on the base tree: the walk found exactly the 8 dead methods** (the first run's self-contamination lesson encoded: the gate's own self-tests use SYNTHETIC names only — naming a REAL dead method in a parametrize fixture would mask exactly the method it stands for). Self-tests 8/8 green (the tolerated shapes: referenced methods, same-name siblings, module-level functions; the flagged shapes; the dunder/framework-dispatch skip).
- **GREEN (backend):** the 8 methods deleted (surgical line-span deletions — the diffs are pure removals: 153 lines from the three GST/return services, 12 from the transmission service); the `Money` class + its `TestMoneyClass` tests deleted; `py-moneyed` removed from pyproject + uninstalled; `typing.Any` import retired (its only consumer was `get_f5_json`); the gate **GREEN 0 findings**.
- **RED (web):** the new standing vitest gate `src/__tests__/orphan-graph.test.ts` — the import-graph reachability walk (collect every src file, resolve relative + `@/`-alias imports INCLUDING dynamic `import()` specs, seed from the Next.js entry surface — the app-router files + `proxy.ts` — and assert every file is reachable; the dynamic-import + convention-file handling is the audit's own false-positive lessons encoded: the first probe's naive regex flagged `invoice-form.tsx` [dynamically imported by its wrapper] and `proxy.ts` [the Next 16 middleware convention]). **RED on the base tree: found `match-suggestions.tsx` as the sole orphan.**
- **GREEN (web):** the component + its test deleted; `next-themes` uninstalled; the gate **GREEN** (3/3, including the seed-population and the dynamic-import-resolution self-tests).

**The measured consequences (all honest, all re-gated):**
- pytest: **1236P/0S → 1238P/0S** (−7 the Money tests +9 the backend gate), two consecutive full-suite runs.
- vitest: **786 → 783** (94 files — −1 the deleted test file +1 the new gate; −6 the component's tests +3 the gate's).
- The mypy ratchet: **859 → 849, re-pinned DOWNWARD via `--update-baseline`** (the deletions shrink the count — the shrink-only ratchet's own documented convention; `make lint-mypy` exit 0 at 849/849).
- The vitest coverage `src/app/**` floor re-measured at the SHRUNKEN surface: lines 77 → 76, statements 76 → 75 (the dead component was test-exercised — its covered lines left the tier's denominator; the ratchet follows floor(measured), the P65 convention, tracking a smaller file set — not a weakening against a live surface). `test:coverage` exit 0 at the re-pinned floors.

### P68-M2: the standing audits — all re-walked, all green

- **Mobile-nav (the user's standing concern): working as expected, NO TailwindCSS v4 bug — the FIFTH consecutive sprint of live proof:** the 17/17 standalone audit (including the `[v4] space-y explicit-margin trap check`), the translate probe PASS (the closed/mid-flight/open transitionProperty shape), e2e:full 53/53, the CI-shape 15P/38S.
- **The vitest + playwright suites (the user's standing ask): validated PRESENT and CI-wired — no gap.** vitest 783/783 (94 files) + the coverage ratchet exit 0; playwright 53/53 live + 15P/38S no-backend; both configs mature (the live-suite serialisation encoded in the config itself).
- **The schema-vs-live drift check (NEW dimension this session): ZERO drift.** A scratch DB (`p68_schema_check`) loaded from the shipped `database_schema.sql`, then compared against the live dev DB: **all 99 RLS policies byte-identical** (the pg_get_expr renderings) and **the full `pg_dump --schema-only` surfaces identical** (the only diff: pg_dump's random restrict token). The SQL-First source-of-truth contract holds exactly. The scratch DB was dropped after the comparison.
- **The suite-health extensions:** a tautological-assertion sweep over the backend tests tree (the natural next class after dead/vacuous skips — assertions that cannot fail): **0 findings**; a vacuous-shape sweep over the web suites (vitest + playwright test bodies with zero assertions): **0 findings**. The health register holds at the zero-skip state.
- npm audit 0 (re-run); the p46 marker-reuse probe re-PASS; the p62/p63 probes 5/5 + 4/4; the outdated-package register unchanged (Django 6.0.10 → 6.1.3 etc. — deliberate conservatism, its own decision).

### P68-M3: the corpus truth pass + the docs batch

- **README:** the badge **2075 → 2074 = 1238 + 783 + 53** (recomputed truthfully); the Test Suite Breakdown — stale since the P4 era (1199/779/48, "2,026 tests passing") — **brought to the live numbers** (1238 backend / 783 frontend / 53 e2e / 2,074 total; the e2e row 48 → 53 specs, 11+37 → 15+38); the Backend/Overall rows + the new P68 milestone section.
- **DEPLOYMENT.md:** §7's expected count 1236 → 1238 with the P68 genealogy; §16's revision history records the P68 walk (prepended).
- **API_CLI_Usage_Guide.md:** the P68 addendum — no API-surface change (none of the deleted methods was ever routed; the guide's surfaces re-validated live this session: the login → organisations → documents → aged → dashboard walk, byte-stable).
- **`.env.example`** (root + both apps): the zero-drift sweep re-executed live (the backend's 16 decouple reads + 2 framework keys = the 18-key template; the web's 2 live variables) + the P68 entry.
- **The corpus headers:** CLAUDE.md 2.65.0 → 2.66.0 + the status prepend; AGENTS.md's status header (the P68 story prepended, the P67 story preserved); `ledgersg_SKILL.md` 2.49.0 → 2.50.0 + project_state; PAD 3.54.0 → 3.55.0 + the P68 note.
- **The screenshots:** 8 captures on the reset canonical substrate (`docs/screenshots/496-503_*_session156.png`), each DOM-truth asserted before capture + pixel-verified (1280×800 / 375×667, non-blank, unique md5 per file) + the capture/verify scripts (`scripts/capture-screenshots-session156.js` + `scripts/verify-screenshots-session156.py`).

## 2. The P68 gate (measured on the remediated tree, every number executed)

pytest **1238P/0F/0S** (two consecutive runs — the zero-skip suite holds) · the p62 probe **5/5** · the p63 probe **4/4** · the no-dead-skips gate (in-suite) · the no-vacuous-skips gate (in-suite) · the **no-dead-service-methods gate (NEW, in-suite, 9/9)** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **849/849** (re-pinned DOWNWARD from 859 — the deletions shrink the count; the shrink-only ratchet's documented convention) · ruff production 0 · ruff tests E501 0 · vitest **783/783 (94 files)** + `test:coverage` exit 0 at the re-pinned floors (two consecutive runs) · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with both backends stopped (then re-daemonised) · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** (the FIFTH consecutive sprint — the standing concern: NO TailwindCSS v4 bug) · `make substrate-reset` **RESET OK (canonical 12/0/1417.00)** · 8 screenshots (496–503) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (the P68 entry logged) · npm audit 0 · the p46 marker-reuse probe re-PASS · `manage.py check` 0 errors.

## 3. What P68 deliberately did not do (the carry-forward)

- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the migration-weight product decisions, registered and carried again.
- The read-side architectural limit (registered P67 with evidence) — unchanged, no consumer materialised.
- The outdated-package register (Django 6.0.10 → 6.1.3 etc.) — deliberately conservative for a financial codebase; its own decision.
- The inherent app-witness residual (the P65 honest limit) — unchanged.
- The standing P21–P67 carry-forward register otherwise unchanged.

## 4. Confidence labels

- The dead-seam findings: **proven by execution** (the reference sweeps + targeted greps — zero references anywhere for every deleted def/dep/component; the deletions' diffs are pure removals).
- The remediation: **proven by execution** (both gates RED for exactly the right reasons → GREEN; the full matrix re-measured on the remediated tree, two consecutive backend + vitest runs).
- The schema-vs-live drift check: **proven by execution** (the scratch-DB load + the 99-policy + full-surface comparisons, identical).
- The mobile-nav verdict: **proven by execution** (17/17 + the translate probe + e2e 53/53 + the CI-shape 15P/38S).
- The API-guide re-validation: **proven by execution** (the live login → orgs → documents → aged → dashboard walk this session).
- The coverage-floor re-pin: **proven by execution** (the engine-measured 76.85/75.86 on the shrunken surface; exit 0 at floor(measured)).
