# Change request — merge the Hostinger VPS host-adaptation env seams upstream (CR-1 … CR-4)

- **Status:** **MERGED UPSTREAM at P215** (session 430, 2026-12-14 —
  all four seams landed in the standing gate
  `apps/backend/tests/security/test_host_adaptation_env_seams_p215.py`
  [13 rows: the seam rows + the default-parity controls + the
  env-honour subprocess proofs + the never-merge guard]; CR-2 landed
  in the strengthened `os.environ` form — the same testing file's own
  P62/BE-C1 DB_NAME doctrine for test-scoped knobs, immune to the
  measured decouple empty-row trap (`''` vs the default) that the
  canonical `.env.example`→`.env` copy flow would trip; the
  live-socket mode re-proven against the canonical sandbox's own PG
  socket directory) · **Date:** 2026-12-14
- **Proposer context:** LedgerSG deployment on a Hostinger shared VPS
  (CageFS, no root) — full record in
  `docs/hostinger_vps_codebase_deployment_and_testing_status.md`,
  procedure in `docs/ledgersg-hostinger-vps-deployment_SKILL.md` §8.
- **Base tree analysed:** P214 (`f6cf0da4`), schema v1.2.65. All
  snippets below are against that tree.

## Why this request exists

The VPS runs four small, uncommitted host-adaptation patches
(`git status` on the VPS shows exactly those 8 files modified —
4 settings/config files + 5 test files share one patch family).
They exist because this cage breaks three stock assumptions:

1. **Loopback TCP is dead** — connecting to `127.0.0.1`/`localhost`
   always gets `ECONNREFUSED`, even to one's own listener.
   PostgreSQL is therefore reached over its **Unix socket**
   (`host=/home/u413004886/pgrun` in libpq terms).
2. **Port 6379 is cage-blocked** — Redis listens but refuses
   connections; the deployment uses authenticated TCP on :16379.
3. **Servers bind `0.0.0.0` and are reached via the public IP** —
   `localhost` URLs never work, including Playwright's
   `webServer` readiness probe.

Each patch is currently VPS-local. This document evaluates every
one for upstream safety and proposes the mergeable form of each.
**Three of the four should merge essentially as-is; the fourth
(the DSN files) must merge as an env seam, not as the literal
socket path currently running on the VPS.**

## Summary of verdicts

| ID | Change | File(s) | Verdict | Behaviour when env unset |
|---|---|---|---|---|
| CR-4 | Playwright `webServer.url` honours `PLAYWRIGHT_BASE_URL` | `apps/web/playwright.config.ts` | **Merge as-is** | Byte-identical (`http://localhost:3000`) |
| CR-2 | Testing cache URL via `TEST_REDIS_URL` | `apps/backend/config/settings/testing.py` | **Merge as-is** | Byte-identical (`redis://localhost:6379/1`) |
| CR-1 | Development `ALLOWED_HOSTS` via env | `apps/backend/config/settings/development.py` | **Merge in the base profile's `Csv()` idiom** (snippet below) | Identical list (`localhost,127.0.0.1`) |
| CR-3 | Live-DB test DSNs via `TEST_PG_HOST` | 5 test files, 9 DSN sites | **Merge as env seam only — do NOT merge the literal VPS socket path** | Byte-identical DSN strings |

Recommended merge order: **CR-4 → CR-2 → CR-1 → CR-3** (smallest
blast radius first; CR-3 is the only multi-file change).

## Evaluation method (applied identically to each CR)

1. **Default-parity proof:** with the env var unset, the proposed
   code must produce exactly today's value — otherwise it is a
   behaviour change, not a seam.
2. **Precedent check:** does the codebase already use this idiom
   (same file / settings family / test family)? A seam that matches
   an existing idiom is cheaper to maintain than a novel one.
3. **Collision check:** the proposed variable names do not exist
   anywhere upstream today (verified by tree-wide grep across
   `.github/`, `docker/`, settings, tests, and the Playwright
   config), and no CI workflow sets them — so CI behaviour is
   unchanged by construction.
4. **Live evidence:** the VPS has run the *semantics* of every
   patch below through the full battery at P214 — pytest
   3764/3764 (0 skipped, incl. the five DSN files and the
   lint-gate subprocess tests), rls_smoke 17/17, vitest 1314/1314,
   ruff/tsc/eslint clean. What remains for upstream is only the
   unset-env parity runs listed per CR.

---

## CR-4 — Playwright `webServer.url` honours `PLAYWRIGHT_BASE_URL` (merge as-is)

**File:** `apps/web/playwright.config.ts` (the `webServer` block, line 140)

**Upstream today:**

```ts
export default defineConfig({
  // …
  baseURL: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000",  // line 63
  // …
  webServer: {
    // …
    url: "http://localhost:3000",                                       // line 140
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
  },
});
```

The inconsistency is visible in the file itself: `baseURL` (line 63)
already honours `PLAYWRIGHT_BASE_URL` with exactly this fallback
expression, while the `webServer` readiness probe hard-codes
loopback. On any host where the dev server is reachable at the env
URL but not at loopback, Playwright probes the wrong origin, never
reuses the running server, and launches a doomed second one
(the duplicate-dev-server `.next` corruption class documented in
the SKILL §14).

**Proposed merge (the exact form running on the VPS, minus its
trailing comment):**

```diff
-    url: "http://localhost:3000",
+    url: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000",
```

**Safety:** env unset → identical string, identical behaviour on
canonical/CI/docker. Env set → the probe targets the same origin
`baseURL` already targets — strictly more consistent than today.
No other config surface touched; `reuseExistingServer` semantics
unchanged.

**Maintainer verification:**

```bash
cd apps/web
npx playwright test --list            # config loads, env unset
PLAYWRIGHT_BASE_URL=http://192.0.2.10:3000 npx playwright test --list   # loads with env
```

---

## CR-2 — Testing Redis cache URL via `TEST_REDIS_URL` (merge as-is)

**File:** `apps/backend/config/settings/testing.py` (line 100)

**Upstream today:**

```python
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://localhost:6379/1",
    }
}
```

**Proposed merge (the exact form running on the VPS):**

```diff
-        "LOCATION": "redis://localhost:6379/1",
+        "LOCATION": config(
+            "TEST_REDIS_URL", default="redis://localhost:6379/1"
+        ),
```

`config` is already imported in this module
(`from decouple import config`, and used for `DB_USER`/`DB_HOST`/…
at lines 72–75 with the same `default=` shape) — CR-2 follows the
file's own idiom and needs no new import. Wrapped across lines to
stay E501-clean (the tree's lint gate covers settings).

**Safety:** testing settings only — no production/dev profile reads
this. Env unset → identical location string. Env set → the test
cache points where the operator's test Redis actually is
(the VPS: `redis://:***@<public-ip>:16379/1`; CI today leaves it
unset). One operational note for the merge commit message: the
variable must only ever be set for test invocations, pointing at a
disposable test cache (the `/1` db convention), never a shared
production Redis.

**Maintainer verification:**

```bash
cd apps/backend
.venv/bin/python -c "import django; django.setup(); \
  from django.conf import settings; print(settings.CACHES['default']['LOCATION'])"
# unset: redis://localhost:6379/1 (DJANGO_SETTINGS_MODULE=config.settings.testing)
TEST_REDIS_URL=redis://localhost:6399/1 .venv/bin/python -c "…same…"
# set:   redis://localhost:6399/1
```

---

## CR-1 — Development `ALLOWED_HOSTS` via env, in the base profile's idiom

**File:** `apps/backend/config/settings/development.py` (line 45)

**Upstream today** — the base profile already env-drives this
setting, and the development profile then overrides the env away:

```python
# apps/backend/config/settings/base.py:97
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())

# apps/backend/config/settings/development.py:42-45
# P96/L-05 (audit): the wildcard is gone — the explicit loopback pair is
# the whole list (dev binds to loopback; a mis-booted host no longer
# inherits "*").
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
```

Consequence: `ALLOWED_HOSTS` in `.env` is silently ignored under
the development profile. On the VPS (services bound to `0.0.0.0`,
reached via the public IP) every request 400s `DisallowedHost`
until the override is patched out.

**Running on the VPS today** (proven live, but non-idiomatic —
manual split where the codebase's own idiom is `Csv()`):

```python
ALLOWED_HOSTS = [
    h.strip()
    for h in _cors_config("ALLOWED_HOSTS", default="localhost,127.0.0.1").split(",")
    if h.strip()
]  # host-adaptation: env-driven on this VPS (services via public IP)
```

**Proposed merge** — same seam, expressed exactly as
`base.py:97` expresses it (minimal diff, keeps the P96 comment's
intent: the *default* is still the explicit loopback pair):

```diff
-from decouple import config as _cors_config
+from decouple import Csv, config as _cors_config
 
 # P96/L-05 (audit): the wildcard is gone — the explicit loopback pair is
 # the whole list (dev binds to loopback; a mis-booted host no longer
 # inherits "*").
-ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
+ALLOWED_HOSTS = _cors_config(
+    "ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv()
+)
```

**Safety analysis:**

- Env unset → `["localhost", "127.0.0.1"]`, byte-identical value
  and type (list) to today. P96's posture is preserved: the
  *default* is still the explicit pair, never `"*"`.
- Env set → the operator's configured hosts, parsed by the same
  `Csv()` cast the base/production profiles already trust with
  this exact variable. The trust boundary does not move: whoever
  can set the process env in development already controls every
  other setting. (The one edge where the `Csv()` form and the
  VPS manual-split form can differ is a malformed/empty env
  value; matching `base.py` is the point — one behaviour for the
  variable across all profiles.)
- Alternative considered and rejected: deleting the override line
  outright (inherit `base.py`). Equivalent semantics, but a
  larger conceptual diff — the explicit development re-bind with
  its P96 comment documents intent at the exact line an auditor
  reads. The three-line form above keeps that.

**Maintainer verification:**

```bash
cd apps/backend
DJANGO_SETTINGS_MODULE=config.settings.development \
  .venv/bin/python -c "import django; django.setup(); \
  from django.conf import settings; print(settings.ALLOWED_HOSTS)"
# unset: ['localhost', '127.0.0.1']
ALLOWED_HOSTS="localhost,example.test" DJANGO_SETTINGS_MODULE=config.settings.development \
  .venv/bin/python -c "…same…"
# set:   ['localhost', 'example.test']
```

---

## CR-3 — Live-DB test DSNs via `TEST_PG_HOST` env seam (merge the seam, NOT the literal path)

**Files (9 DSN sites in 5 files):**

| File | Sites |
|---|---|
| `apps/backend/tests/security/test_mfa_rls_write_policies_p147.py:29` | `APP_DSN` |
| `apps/backend/tests/security/test_mfa_rls_select_policies_p160.py:57,63` | `APP_DSN`, `APP_DSN_OWNER` |
| `apps/backend/tests/security/test_beat_rls_discovery_p174.py:61,67` | `APP_DSN`, `OWNER_DSN` |
| `apps/backend/tests/security/test_lister_default_rung_p177.py:42,46` | `APP_DSN`, `OWNER_DSN` |
| `apps/backend/tests/gst/test_reminder_rls_p177.py:67,73` | `APP_DSN`, `OWNER_DSN` |

**Upstream today** (identical shape in all five — module-level
libpq DSN templates with a `{db}` placeholder):

```python
APP_DSN = (
    "host=127.0.0.1 port=5432 dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
OWNER_DSN = (
    "host=127.0.0.1 port=5432 dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)
```

These suites connect to a *live* PostgreSQL as two roles to
exercise RLS directly. On any host where PostgreSQL is reached
over a Unix socket (the VPS: dead loopback), `host=127.0.0.1`
fails every connection; the suites cannot run at all.

**Running on the VPS today — DO NOT MERGE THIS FORM:**

```python
APP_DSN = (
    "host=/home/u413004886/pgrun port=5432 dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
```

Merging the literal path would break all five files on the
canonical sandbox, CI, and the Docker stack (no such directory;
libpq would fail to connect), and would bake one operator's
home-directory layout into upstream. It is safe **only** on this
one VPS, which is precisely why it must not merge.

**Proposed merge — an env seam with the loopback default.** Two
design points were chosen deliberately:

1. **Concatenation, not an f-string.** The existing strings carry
   a `{db}` placeholder filled later via `.format(db=…)`.
   `"host=" + _PG_TEST_HOST + " port=5432 dbname={db} …"` keeps
   that placeholder untouched — no `{{db}}` escaping to get
   wrong, and with the default the produced string is
   byte-identical to today.
2. **A dedicated `TEST_PG_HOST`, not `DB_HOST`.** `DB_HOST` is
   the application-settings knob (decouple `.env` default
   `localhost` on a canonical dev box — a different default than
   these files want, reached through a different resolution
   path). A test-scoped name follows the existing dedicated-seam
   precedent in `test_docker_backend_stack_p110.py`
   (`PGBIN_PSQL`, `DB_HOST` read from the environment with
   loopback defaults) without coupling test transport to the
   app's `.env`.

Worked example (dual-DSN file — the other four follow the same
pattern at the sites tabled above):

```diff
+import os
+
+_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")
+
 APP_DSN = (
-    "host=127.0.0.1 port=5432 dbname={db} user=ledgersg_app "
+    "host=" + _PG_TEST_HOST + " port=5432 dbname={db} user=ledgersg_app "
     "password=CHANGE_ME_IN_PRODUCTION"
 )
 OWNER_DSN = (
-    "host=127.0.0.1 port=5432 dbname={db} user=ledgersg "
+    "host=" + _PG_TEST_HOST + " port=5432 dbname={db} user=ledgersg "
     "password=ledgersg_secret_to_change"
 )
```

Per-file notes:

- None of the five files imports `os` today (verified), so each
  gains the import (place it in the existing import block,
  alphabetical — `ruff` import-order will enforce).
- `test_mfa_rls_write_policies_p147.py` has the single `APP_DSN`
  site; its twin constant is named `APP_DSN_OWNER` in
  `test_mfa_rls_select_policies_p160.py` — preserve each file's
  existing names; only the host segment changes.
- Port stays the literal `5432`: libpq appends `.s.PGSQL.5432`
  to a socket directory, and the TCP topologies in use (canonical
  sandbox, CI service container, Docker stack) all listen on
  5432. A port seam is not proposed — no topology needs it.

**Safety:**

- Env unset → `"host=" + "127.0.0.1" + " port=5432 …"` ≡ today's
  string, byte for byte, in all 9 sites. CI/canonical/Docker
  behaviour unchanged by construction.
- Env set to a socket directory (`TEST_PG_HOST=/home/u413004886/pgrun`
  on the VPS) → libpq Unix-socket connection, proven live: all
  five files pass within the full 3764-test VPS run (with the
  literal path; the seam form produces the identical DSN string
  when the env holds that path).
- Env set to another TCP host → same mechanics, operator's choice.
- Test-only code: no production module reads these constants.

**Maintainer verification (both modes):**

```bash
cd apps/backend
# unset — must be identical to today (suite green on canonical/CI):
.venv/bin/python -m pytest -q \
  tests/security/test_mfa_rls_write_policies_p147.py \
  tests/security/test_mfa_rls_select_policies_p160.py \
  tests/security/test_beat_rls_discovery_p174.py \
  tests/security/test_lister_default_rung_p177.py \
  tests/gst/test_reminder_rls_p177.py
# set — socket-dir host (any PG reachable over a Unix socket):
TEST_PG_HOST=/path/to/pgrun .venv/bin/python -m pytest -q \
  tests/security/test_mfa_rls_write_policies_p147.py
```

---

## Explicitly NOT proposed for merge

- **The literal socket path** (`/home/u413004886/pgrun`) in any
  form — site-specific topology, breaks every other host (CR-3).
- **Site `.env` / `.env.local` values** (domain URLs, socket
  `DB_HOST`, Redis-on-:16379 URL, WebAuthn on the public IP) —
  deployment configuration, already env-shaped upstream by
  design; nothing to merge.
- **The watchdog daemon, the Unix-socket bridges, and the PHP
  domain proxy** — host operations artifacts that deliberately
  live *outside* the repo tree (`~/ledgersg_watchdog.py`,
  `~/unixbridge.py`, `~/domains/…/public_html/index.php`). They
  supervise this cage's socket topology and the shared-hosting
  PHP entry point; upstreaming them would require a product
  decision about supported deployment shapes, not a patch merge.
  Their full sources are recorded in the SKILL appendix
  (A.10–A.12) if that decision is ever taken.
- **The `.bak` patch copies** — merge scaffolding from the
  P214 refresh, not source.

## Post-merge VPS follow-through (for the record)

When CR-1…CR-4 land upstream, the VPS drops its in-tree patches
and instead exports, in its test/service invocations only:

```bash
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@<public-ip>:16379/1"
export TEST_PG_HOST=/home/u413004886/pgrun
export PLAYWRIGHT_BASE_URL=https://velvety-olivedrab-narwhal-24.hostingersite.com
# ALLOWED_HOSTS already set in the VPS .env — CR-1 makes it effective
# under the development profile with no code change there.
```

`git status` on the VPS then returns to clean (plus untracked
`.env`/venv/node_modules, as upstream expects) — which is the
steady state this request is aiming at: the cage's quirks become
environment, not code.

## Evidence index

- Deployment + refresh record: `docs/hostinger_vps_codebase_deployment_and_testing_status.md`
  (original run + Addenda 6–8: Viewer RBAC verification, P214
  refresh battery, docs/CR evaluation).
- Procedure + patch rationale: `docs/ledgersg-hostinger-vps-deployment_SKILL.md`
  §8 (patches), §11 (battery), §14 (lessons), A.13 (refresh).
- Live battery at P214 with the patches active: pytest 3764/3764
  (0 skipped), rls_smoke 17/17, vitest 1314/1314, ruff ×2 0,
  tsc 0, eslint 0, npm audit 0/0; e2e cage-blocked as documented
  in SKILL §11.1 (unchanged by these patches).
