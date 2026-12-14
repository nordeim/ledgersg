# REMEDIATION PLAN — P215 — 2026-12-14 (session 430)

## The host-adaptation env-seam merge wave — the Hostinger VPS change request CR-1…CR-4 (docs/changes_merge_request_with_justifications.md, the pending upstream decision Addendum 8 records) merged upstream as four default-parity env seams + the standing gate that pins them

The head: the owner's Hostinger VPS operator (the cage documented in
`docs/hostinger_vps_codebase_deployment_and_testing_status.md` +
`docs/ledgersg-hostinger-vps-deployment_SKILL.md`) runs four small,
VPS-local host-adaptation patches because that CageFS host breaks
three stock assumptions (loopback TCP dead; port 6379 cage-blocked;
servers bound `0.0.0.0` reached via the public IP). Addendum 8
evaluated every patch for upstream safety and wrote the change
request `docs/changes_merge_request_with_justifications.md` (base
tree P214 `f6cf0da4`): **three of the four merge essentially as-is;
the fourth (the DSN files) must merge as an env seam, never as the
literal VPS socket path**. This session's wave is that merge:

- **CR-4 — `apps/web/playwright.config.ts` (the `webServer.url`
  readiness probe, line 140):** the probe hard-codes
  `http://localhost:3000` while `baseURL` (line 63) already honours
  `PLAYWRIGHT_BASE_URL` with exactly the same fallback shape — the
  inconsistency is visible in the file itself. On any host where the
  dev server is reachable at the env URL but not at loopback (the
  VPS), Playwright probes the wrong origin, never reuses the running
  server, and launches a doomed second one (the duplicate-dev-server
  `.next` corruption class, SKILL §14). **The merge:**
  `url: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000"`
  — env unset → the byte-identical string.
- **CR-2 — `apps/backend/config/settings/testing.py` (the test
  cache `LOCATION`, line 100):** hard-codes
  `redis://localhost:6379/1`; on a host where the test Redis lives
  elsewhere (the VPS: authenticated TCP on :16379) the test cache
  points at a dead endpoint. **The merge (the same file's own
  P62/BE-C1 doctrine for test-scoped knobs — the DB_NAME line's own
  two-arg `os.environ.get` shape):**
  `LOCATION: os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/1")`
  — env unset → the byte-identical string. The strengthening over
  the CR document's literal `config()` form is measured, not
  stylistic: decouple resolves an EMPTY `.env` row to `''` instead
  of the default (the decouple empty-row trap, verified at
  authoring time), so the canonical `.env.example`→`.env` copy flow
  would retarget the suite's cache — the P62 trap class the file's
  own doctrine encodes shut. The variable is test-invocation-only
  (the `/1` db convention, a disposable test cache — never a shared
  production Redis).
- **CR-1 — `apps/backend/config/settings/development.py` (the dev
  `ALLOWED_HOSTS`, line 45):** the base profile env-drives the
  setting (`base.py:97` — `config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())`)
  but the development profile overrides the env away with a literal
  list, so `ALLOWED_HOSTS` in `.env` is silently ignored in dev. On
  the VPS every request 400s `DisallowedHost` until the override is
  patched. **The merge (the base profile's own `Csv()` idiom — not
  the VPS's manual-split form):**
  `ALLOWED_HOSTS = _cors_config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())`
  — env unset → `["localhost", "127.0.0.1"]`, the byte-identical
  value AND type; P96's posture preserved (the *default* is still the
  explicit loopback pair, never `"*"`).
- **CR-3 — the five live-DB DSN test files (9 sites):**
  `tests/security/test_mfa_rls_write_policies_p147.py`,
  `test_mfa_rls_select_policies_p160.py`,
  `test_beat_rls_discovery_p174.py`,
  `test_lister_default_rung_p177.py`,
  `tests/gst/test_reminder_rls_p177.py` — module-level libpq DSN
  templates hard-coding `host=127.0.0.1`; on a socket-only host the
  suites cannot run at all. **The merge (the env seam, NEVER the
  literal VPS path):** `import os` +
  `_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")` +
  the concatenation form `"host=" + _PG_TEST_HOST + " port=5432
  dbname={db} …"` — env unset → the byte-identical DSN in all 9
  sites; env set to a socket directory → the Unix-socket connection
  (proven live at P214 on the VPS). The `{db}` placeholder stays
  untouched (no `{{db}}` escaping); the port stays the literal 5432
  (every canonical topology listens there).

The exposure read: the four seams are strictly-more-general forms
of today's literals — defaults byte-identical on the canonical
sandbox, CI and the Docker stack (no behaviour change by
construction), while the cage-class hosts gain a supported path. The
collision check (tree-wide grep) is re-proven at THIS tree:
`TEST_PG_HOST`/`TEST_REDIS_URL` exist nowhere upstream; no CI
workflow sets any of the four names; `PLAYWRIGHT_BASE_URL` is read
at exactly one site today (the `baseURL` line the CR-4 row
mirrors).

## 0a. Source-validation ledger (every row measured at THIS tree, `cee12663`)

- **The environment battery (re-proven before any change):** PG 17
  rootless :5432 (both databases at schema v1.2.65, the policy
  census 141), Redis :6379 PONG, the backend :8000 healthy
  `{"status":"healthy","database":"connected"}`, the web :3000 at
  307, the venv (Python 3.12.16 / Django 6.0.11), the
  vitest/playwright configs, the mobile-nav contract specs.
  (The sandbox was FULLY-RECYCLED this session — the §1–§7 rebuild
  path ran in full: `setup_pg_z.sh` after a half-alive data-dir wipe,
  the roles + both databases + the schema load [42/141], the grants
  + the P199 statutory REVOKEs, Redis 7.2.5 built from source, the
  venv, `npm install` + the matching chromium-1208, the `.env`
  files verbatim from `.env.example`, the framework migrate, the
  substrate bootstrap canonical, both dev servers up.)
- **The baseline re-proven BEFORE any change:** pytest **3764/3764**
  (zero failures — the P214 matrix reproduced exactly, zero flakes)
  · vitest **1314/1314 (160 files)** re-proven in-step.
- **The posture pair (the per-session cadence row): pip-audit 0
  known vulnerabilities** (only the editable-skip table) · **npm
  audit 0** (prod + full).
- **The four 2026-12-13 audit reports re-validated at THIS tree**
  (the standing ritual): every code-level row closed by the
  P206–P214 waves (the closure gates green inside the baseline:
  p206 file-seam-integrity, p207 MFA-policy-resolver, p209
  envelope-unification + operator-unlock, p210 role-seed
  idempotence + read-posture, p211 security-notifications, p212
  dependency floor, p213 unpinned-surface, p214 app-tier doc-truth);
  the dev-posture family IGNORED per the owner's standing
  instruction; R9-L6 parked per the P16 doctrine; the
  phone/fax-masking residuals unactionable without live canonical
  data. No new actionable rows.
- **The fresh-eyes stale-surface sweep (the standing per-session
  row):** the operator-facing live surfaces re-swept for stale
  live figures against the manifest (3764/1314/86, badge 5164,
  v1.2.65, census 42/141, Django 6.0.11) — every remaining
  stale-figure match sits in era-stamped historical narrative (the
  session logs, the P64 mark-never-rewrite doctrine) or in
  gate-pinned surfaces reading current; NO new unpinned live
  surface found.
- **The recent-changes audit (the owner's standing ask):** the
  mobile-nav shell re-read at source (the P23/FE-M1
  translate-in-transition-list fix + the P13/H-2 visibility
  contract + the focus trap — all intact); the vitest + playwright
  suites confirmed configured and running (the baseline runs); the
  CR target files re-read (the four seam sites exactly as the CR
  document records them at `f6cf0da4` — the tree has moved only
  docs-only since).
- **The CR-3 sites measured at THIS tree:** the five files carry
  the literal `host=127.0.0.1` DSNs (9 sites); none imports `os`
  today; the twin constant names preserved per file
  (`APP_DSN`/`APP_DSN_OWNER`/`OWNER_DSN`); the `{db}` placeholder
  filled later via `.format(db=…)`.

## 1. The legs (TDD — every RED measured against the current tree before its fix)

- **Leg A — the standing host-adaptation env-seam gate
  (RED-first):** the new module
  `tests/security/test_host_adaptation_env_seams_p215.py`
  (13 rows in four classes) pins the four seams to their
  default-parity contracts:
  1. **the CR-4 seam row** — `playwright.config.ts`'s
     `webServer.url` reads `process.env.PLAYWRIGHT_BASE_URL` with
     the `"http://localhost:3000"` fallback (RED: the hardcoded
     loopback);
  2. **the CR-4 parity row** — the `baseURL` fallback and the
     `webServer.url` fallback are the SAME string (the control
     that passes today and after — the one-expression contract);
  3. **the CR-2 seam row** — `testing.py`'s cache `LOCATION` reads
     the `TEST_REDIS_URL` invocation-environment seam
     (RED: the literal);
  4. **the CR-2 parity row** — the running suite's settings value
     (`settings.CACHES["default"]["LOCATION"]`, the env-unset
     session) IS exactly `redis://localhost:6379/1` (the control);
  5. **the CR-2 honour row** — a subprocess under
     `DJANGO_SETTINGS_MODULE=config.settings.testing` with
     `TEST_REDIS_URL=redis://127.0.0.1:6399/9` set produces the
     env location (RED: the setting ignores the env today);
  6. **the CR-1 seam row** — `development.py`'s `ALLOWED_HOSTS`
     reads `_cors_config("ALLOWED_HOSTS", default=…, cast=Csv())`
     (RED: the literal list);
  7. **the CR-1 parity row** — a subprocess under
     `DJANGO_SETTINGS_MODULE=config.settings.development`, env
     unset, produces exactly `['localhost', '127.0.0.1']` (the
     value AND the list type — P96's default posture);
  8. **the CR-1 honour row** — the same subprocess with
     `ALLOWED_HOSTS="localhost,example.test"` produces
     `['localhost', 'example.test']` (RED: the override ignores
     the env today);
  9.-13. **the CR-3 rows (one per DSN file)** — each file loaded
     fresh via `importlib` (a unique module name, never the
     collected module): env unset → the DSN constants are
     byte-identical to today's literals (the parity control);
     `TEST_PG_HOST=10.0.0.9` set → the DSN constants read
     `host=10.0.0.9 port=5432 dbname={db} …` (RED today: the
     literal host) — plus the never-merge guard: no DSN file
     carries the literal VPS socket path.
  GREEN: the seam edits (Leg B) — all rows green together.
- **Leg B — the seam edits (GREEN 13/13):**
  - `apps/web/playwright.config.ts` — the `webServer.url` line →
    the `baseURL` expression's own shape
    (`process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000"`);
  - `apps/backend/config/settings/testing.py` — the cache
    `LOCATION` → `os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/1")`
    (wrapped E501-clean, the file's own P62/BE-C1 test-scoped-knob
    doctrine — the DB_NAME line's own two-arg shape);
  - `apps/backend/config/settings/development.py` — the import line
    gains `Csv` and the `ALLOWED_HOSTS` row → the base profile's
    `Csv()` idiom with the P96 comment's intent kept;
  - the five DSN files — `import os` (alphabetical, ruff
    import-order) + `_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")`
    + the concatenation form at all 9 sites (the `{db}` placeholder
    untouched; the twin constant names preserved).
- **Leg C — the docs batch:** the CR document's status line →
  MERGED at P215 (the VPS follow-through note now live); the
  Hostinger status doc's Addendum 9 (the merge landed upstream; the
  VPS drops its in-tree patches at its next refresh, exporting the
  three env vars in its test/service invocations instead); the
  `.env.example`'s `TEST_REDIS_URL` documentation comment (NO
  uncommented row — the P62 doctrine the seam itself encodes: the
  knob is invocation-env-only, and an empty `.env` row would resolve
  to `''` and retarget the suite's cache); CHANGELOG **3.99.48**; the
  API guide
  **3.99.22** (the P215 register row — NO API surface change; the
  p207 guide-route gate's version pin re-aimed in-step); the corpus
  bump `scripts/bump_status_corpus_p215.py` (the ten surfaces + the
  manifest: backend 3764 → 3764+N [N = the gate's own rows], badge
  5164 → 5164+N); the docker-family P215 addenda on
  `docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md`
  (the F-A closure convention); the start_log_6 forward note's P215
  line (a mirror refresh needs NO schema work and NO venv work —
  the seams ride the baked tree); the sandbox SKILL's lessons
  section (the session's live lessons); this session log
  `docs/session_430.md`; the worklog entry.
- **Leg D — the full matrix + the live proofs + the artifacts:**
  the whole battery (below) + the live proofs on :8000 (the
  health + the login 200 + the P210 read-posture surfaces) + the
  CR-3 seams re-proven against the live socket (the
  `TEST_PG_HOST` honour measured against the sandbox's own PG
  socket directory — the seam the VPS actually uses) + the
  screenshots (the 375px mobile-nav drawer CLOSED + OPEN pair
  included — the standing TailwindCSS v4 verdict re-proven: no v4
  bug at this tree).

## 2. The fallout forecast (the honest count, pre-registered)

- The new module adds its own rows to the backend suite (the
  corpus math: 3764 → 3764 + N; N = 13); ZERO existing tests are
  expected to move (a seams + gate wave — no production-code
  behaviour change, no schema rung, no web-code behaviour change;
  the playwright config edit is a config expression, not app code).
- The mypy tests pin: the module is written fully-typed (the P213
  lesson — every helper annotated, no cross-tree import) — the pin
  is expected to HOLD at 3441.
- The subprocess rows (CR-2 honour, CR-1 parity + honour) add ~4
  subprocess spawns (~2s each) — the suite's existing
  lint-gate-subprocess convention (p98/p104/p110/p161/p178) already
  carries the class.
- The corpus bump moves the ten pinned surfaces + the manifest in
  one step (the p84 gate stays green through the bump); the
  TESTING.md tail + the Hostinger figure rows re-aimed in-step per
  the standing convention.
- The playwright-config edit re-proves tsc 0 / eslint 0 (a TS
  expression change); the e2e:full re-proves the config loads and
  the webServer readiness probe still reuses the running :3000 dev
  server (env unset on the canonical sandbox).

## 3. The verification matrix (the canonical invocations, all to run this session)

pytest 3764 + N (the full battery, single-process `pytest -q
--reuse-db --no-migrations`) · vitest **1314/1314** (160 files) ·
tsc 0 · eslint 0E/0W · ruff ×2 0 (product + scripts) + the BARE
gate clean · mypy ratchet 0/0 (product) + the tests pin
**3441/3441** · rls_smoke **17/17** (the :8001 app-role daemon) ·
the docker backend-stack gates (static — inside the suite) ·
e2e:full **86/86** (the canonical runner, the mobile-nav family
inside: the P12/A-1+A-2, P13/H-2 + M-1, P23/FE-M1
translate-contract specs — the standing TailwindCSS v4 verdict
re-proven: **no v4 bug at this tree**) · the corpus-drift gate 4/4
(badge 5164 → 5164+N) · the env sweep zero-drift · pip-audit 0 /
npm audit 0 (re-proven above) · the live proofs (the health + the
login 200 + the read-posture surfaces on :8000) · the CR-3
live-socket proof (the five DSN files' honour mode against the
sandbox's own PG socket) · the screenshots (the drawer pair
verified differing).

## 4. What this wave deliberately does NOT do

- No schema rung — v1.2.65 holds, the census HOLDS at 42/141.
- No production behaviour change — the four seams default
  byte-identical (the default-parity proof, the CR document's own
  evaluation method); no API-surface change (the guide's
  NO-API-change register row).
- The literal VPS socket path (`/home/u413004886/pgrun`) is NOT
  merged anywhere (the CR-3 never-merge guard row); the site
  `.env` values, the watchdog/bridge/PHP-proxy host artifacts and
  the `.bak` copies stay outside the repo per the CR document's
  own "Explicitly NOT proposed" section.
- The dev-posture family + the demo-credential literals stay
  IGNORED per the owner's standing instruction; R9-L6 stays parked
  per the P16 doctrine; the phone/fax-masking residuals stay
  unactionable without live canonical data.
- The era-stamped docs (ACCOMPLISHMENTS.md, AGENT_BRIEF.md, the
  session logs, the hostinger status body) stay era-stamped by
  design (the P64 mark-never-rewrite doctrine) — only the CR
  document's status line + Addendum 9 carry the merge record.
