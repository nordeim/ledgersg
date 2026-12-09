# LedgerSG — Remediation Report P70: The Gate-Health Pass (the Standing Matrix's Own Drift — the E501 in the Shipped P69 Gate File, the New cross-spawn Critical Advisory, and the Dead Settings Keys)

**Date executed:** 2026-12-01 (session 160) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-12-01_P70.md` · **Base:** `24676a4f` (the user's session-159 log commit over the P69 pushes)
**Sandbox path:** a FULL-SURVIVAL recycle — the repo, PG (binaries + data dir + socket), Redis, the backend venv, node_modules AND the dev stack (:3000 web + both daemonised backends) all survived. The substrate was reset to canonical (`make substrate-reset` → RESET OK, 12/0/1417.00) and every P69 baseline number reproduced exactly BEFORE any change: backend 1238P/0S → 1247P/0S (the pulled tree) · vitest 786/786 (95 files) · mypy 825/825 · e2e:full 53/53 · the CI shape 15P/38S · rls_smoke 13/13 · mobile-nav 17/17 + the translate probe · the p62/p63/p46 probes · the coverage ratchet exit 0 — with **two matrix drifts standing as the sprint's own findings** (the E501 in the shipped gate file; the new cross-spawn critical advisory), each reproduced before any change.

---

## 1. The executed remediation (every finding proven live by this session's own probes; all gates re-run after)

### P70-M1 (the headline): the standing matrix's own drift — the shipped P69 gate file violates the E501 gate it ships under

`apps/backend/tests/security/test_no_dead_contract_classes_p69.py:115` was 103 characters — over the tests tree's 100-column ruff E501 floor. The P69 sprint shipped its own new gate with the long line; the standing matrix's documented claim "ruff tests E501 0" did not hold on the pushed tree (`ruff check --select E501 tests` → 1 error, reproduced before any change). The irony is the point: the gate file that enforces the dead-code register was itself the live violation of the mechanical register — exactly the class a re-walked matrix catches, and exactly why the matrix is re-walked every sprint.

**The fix (TDD — the standing gate IS the RED test):** the surgical wrap (the `if serializer_module and (...)` condition hoisted to a `drf_dispatch` local — the logical expression byte-identical, only the line breaks move). **RED → GREEN: `ruff check --select E501 tests` → 0** (repaired, not suppressed); the P69 gate re-run **9/9 unchanged** through the wrap.

### P70-M2 (High severity, dev-only exposure): the cross-spawn critical advisory, closed in-range

`npm audit` on the pushed tree: **1 critical** — cross-spawn 7.0.0–7.0.6, GHSA-ghv9-86vm-4v8m (command injection on Windows when spawning batch files), a new advisory landing after the P69 session's clean audit; the chain `eslint@9.39.3` → `cross-spawn@7.0.6`, a devDependency chain.

**The exposure honestly bounded live:** `npm audit --omit=dev` → **0 vulnerabilities** (the production bundle is clean); the advisory's vector is Windows-only (this stack and its CI run Linux); eslint's cross-spawn usage is two `spawn.sync` call sites (`--inspect-config` + `runtime-info`).

**The fix:** the package manager's own `npm audit fix` — cross-spawn 7.0.6 → **7.1.2**, the patched release INSIDE eslint's `^7.0.6` semver range: no `overrides` forcing, no package.json change, no engine-floor conflict (the cross-spawn 8 major requires Node ≥ 22.13 — incompatible with the web CI's Node 20 runner; that route deliberately NOT taken). The diff: **3 lockfile lines** (version/resolved/integrity).

**The inertness proof (the full matrix re-run on the bumped tree):** eslint 0 · tsc 0 · the dead-exports gate 3/3 · vitest **786/786 (95 files)** · the coverage ratchet exit 0 · `build:server` green · prod-CSP 5/5 · e2e:full 53/53 · the CI shape 15P/38S · **`npm audit` → 0 and `npm audit --omit=dev` → 0** (both re-verified after the bump and again after the whole remediation).

### P70-M3 (Medium): the dead settings tier — 4 zero-reader keys deleted + the NEW settings-tier standing gate (the P69 suggested-next seam, closed RED-first)

The audit's fresh seam (the P69 report's own suggested-next): every module-level `UPPER_CASE` assignment across `config/settings/*.py`, whole-tree token/reference count over apps + common + config + tests + repo scripts, the framework-contract keys (the Django core settings and the Celery/CORS/ratelimit/DRF/SimpleJWT/CSP/library families — consumed BY NAME by the framework, never by tree reference) and the `ENV_*` shapes the convention skip. The session's first hand-probe surfaced one dead key and **missed the scaffold-era trio in its truncated output; the gate's own RED walk found all four** — the gate's walk is the authoritative complete register (the P69 lesson, again).

- **The 4-key dead register:** `config/settings/testing.py:70` `MIGRATE = False` (zero readers; Django has no `MIGRATE` settings key — the real test-path migrations block has always been the pytest.ini `--no-migrations` addopt; the pretense-at-configuration class) + the scaffold-era "DECIMAL / FINANCIAL SETTINGS" trio in `config/settings/base.py:424-428` — `MONEY_PRECISION = 4`, `DISPLAY_PRECISION = 2`, `DEFAULT_CURRENCY = "SGD"` (zero readers; the live precision handling is the documented `money()` convention; the currency is carried per-document since the P33 currency-truth closure — the scaffold constants were never consumed).
- **The deletions:** the testing key (+ its false `# Prevent Django from running migrations` comment) and the whole base.py section block (the three assignments + their comments) — a pure-removal diff; the misleading `pytest.ini:19` narrative ("unmanaged models + MIGRATE=False recreate nothing") corrected to name the real mechanism.
- **The NEW standing gate:** `tests/security/test_no_dead_contract_classes_p70_settings.py` — the P69 gate's own algorithm on the settings seam (module-level UPPER_CASE assignments; the framework-contract + ENV_* skip set; in-file composition and `if KEY:` guards count as alive; conservative token counting — the gate can never false-flag). **RED on the base tree: the four-key register → GREEN 10/10** (the walk + 9 synthetic-only self-tests — the self-contamination lesson encoded a third time). The gate file itself written within the 100-column floor (M1's lesson encoded from birth).

### P70-M4: the standing audits — all re-walked, all green

- **Mobile-nav (the user's standing concern): working as expected, NO TailwindCSS v4 bug — the SEVENTH consecutive sprint of live proof:** the 17/17 standalone audit (including the `[v4] space-y explicit-margin trap check`), the translate probe PASS, e2e:full 53/53, the CI-shape 15P/38S.
- **The vitest + playwright suites (the user's standing ask): validated PRESENT and CI-wired — no gap** (vitest 786/786 (95 files) + the coverage ratchet exit 0; playwright 53/53 + 15P/38S; no config change warranted — the only dependency movement is the F-2 lockfile bump, proven inert).
- **The e2e fixture surface (the P69 suggested-next class): EMPTY — closed with evidence** (14 self-contained spec files, 3,536 lines, zero `test.extend` fixtures, zero cross-file imports: no fixture seam exists to be dead).
- **The schema-vs-live drift re-check: ZERO drift** (the scratch DB loaded from the shipped `database_schema.sql`: all 99 RLS policies byte-identical + the full pg_dump schema-only surfaces identical after normalising the random `\restrict`/`\unrestrict` tokens; the scratch DB dropped after).
- The `.env.example` zero-drift sweep: **holds** (17 backend live reads + the web's `NEXT_PUBLIC_API_URL` ⊆ the documented template; `NODE_ENV` is the framework-provided convention). npm audit 0 (repaired); the p46 marker-reuse probe re-PASS; the p62/p63 probes 5/5 + 4/4; the outdated-package register unchanged (Django 6.0.10 → 6.1.3 etc. — deliberate conservatism, its own decision); `manage.py check` 0 errors beyond the pre-existing documented W001.

### P70-M5: the corpus truth pass + the docs batch

- **README:** the badge **2086 → 2096 = 1257 + 786 + 53** (recomputed truthfully); the Test Suite Breakdown + the Backend/Overall rows (1257 with the P70 genealogy) + the Frontend row's P70 closure note + the new P70 milestone section.
- **DEPLOYMENT.md:** §7's expected count 1247 → 1257 with the P70 genealogy; §16's revision history records the P70 walk (prepended).
- **API_CLI_Usage_Guide.md:** the P70 addendum — no API-surface change (none of the deleted settings keys was read by anything; the dependency bump is dev-tooling only); the guide's surfaces re-validated live this session (the login → organisations → documents → aged → dashboard → contacts → payments walk, byte-stable).
- **`.env.example`:** the zero-drift sweep re-executed live + the P70 entry (the deletions add NO environment variable).
- **The corpus headers:** CLAUDE.md 2.67.0 → 2.68.0 + the status prepend; AGENTS.md's status header (the P70 story prepended, the P69 story preserved); `ledgersg_SKILL.md` 2.51.0 → 2.52.0 + project_state; PAD 3.56.0 → 3.57.0 + the P70 note.
- **The screenshots:** 8 captures on the reset canonical substrate (`docs/screenshots/512-519_*_session160.png` — credit notes, invoices, GST F5, aged AR, trial balance, dashboard, banking/payments, the mobile-nav drawer open), each DOM-truth asserted before capture + pixel-verified (1280×800 / 375×667, non-blank, unique md5 per file) + the capture/verify scripts (`scripts/capture-screenshots-session160.js` + `scripts/verify-screenshots-session160.py`).

## 2. The P70 gate (measured on the remediated tree, every number executed)

pytest **1257P/0F/0S** (two consecutive runs — the zero-skip suite holds; 1247 + 10 the settings gate, the deletions remove zero tests) · the p62 probe **5/5** · the p63 probe **4/4** · the no-dead-skips gate (in-suite) · the no-vacuous-skips gate (in-suite) · the no-dead-service-methods gate (in-suite) · the no-dead-contract-classes gate (in-suite, 9/9) · **the no-dead-settings-keys gate (NEW, in-suite, 10/10)** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **825/825** · ruff production 0 · **ruff tests E501 0 (repaired from 1)** · vitest **786/786 (95 files)** + `test:coverage` exit 0 at the P65 floors · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with both backends stopped (then re-daemonised) · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** (the SEVENTH consecutive sprint — the standing concern: NO TailwindCSS v4 bug) · `make substrate-reset` **RESET OK (canonical 12/0/1417.00)** · 8 screenshots (512–519) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (the P70 entry logged) · **npm audit 0 (repaired from 1 critical) + `npm audit --omit=dev` 0** · the p46 marker-reuse probe re-PASS · the schema-vs-live drift re-check **ZERO drift (99 policies byte-identical)** · `manage.py check` 0 errors beyond the pre-existing documented W001.

## 3. What P70 deliberately did not do (the carry-forward)

- The cross-spawn 8 major NOT forced (its Node ≥ 22.13 floor is incompatible with the web CI's Node 20 runner — the in-range 7.1.2 is the compatible fix; the major bump is a CI-floor decision for another day).
- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the migration-weight product decisions, registered and carried again.
- The read-side architectural limit (registered P67 with evidence) — unchanged, no consumer materialised.
- The outdated-package register (Django 6.0.10 → 6.1.3 etc.) — deliberately conservative for a financial codebase; its own decision.
- The P24-registered dormant pagination classes + the Celery scaffold + the 64 export-only web symbols — the documented keeps.
- The inherent app-witness residual (the P65 honest limit) — unchanged.
- The standing P21–P69 carry-forward register otherwise unchanged.

## 4. Confidence labels

- The E501 drift: **proven by execution** (the ruff gate RED on the pushed tree before any change → GREEN after the wrap; the P69 gate 9/9 through the wrap).
- The cross-spawn finding + fix: **proven by execution** (npm audit RED 1 critical → 0; --omit=dev 0 both before and after; the 3-line lockfile diff; the full inertness matrix re-run on the bumped tree).
- The dead-settings findings: **proven by execution** (each key verified zero-reader by targeted repo-wide grep; the gate's RED found the four-key register — including the trio the hand-probe's truncated output missed; pure-removal diffs).
- The remediation: **proven by execution** (the gate RED for exactly the right reason → GREEN 10/10; the full matrix re-measured on the remediated tree, two consecutive backend runs).
- The mobile-nav verdict: **proven by execution** (17/17 + the translate probe + e2e 53/53 + the CI-shape 15P/38S — the seventh consecutive sprint).
- The schema-vs-live drift check: **proven by execution** (the scratch-DB load + the 99-policy + full-surface comparisons, identical after normalising the random tokens).
- The API-guide re-validation: **proven by execution** (the live login → orgs → documents → aged → dashboard → contacts → payments walk this session, byte-stable).
