# The z-dev-sandbox mirror — a second, fully-contained Docker setup

`docker/docker-compose-z-dev-sandbox.yml` reproduces the development
sandbox this repo is built in — **four services** (PostgreSQL 17, Redis
7, the backend venv serving the development settings with Django's dev
server, and the web app on the Next dev server), the **code and the
complete dev/test schemas deployed automatically when the image is
built** — so an independent host can run the same suites and validate
the same results.

> **P336 refresh (2026-12-31, remediation wave P336 item F6):** the
> family is brought level with the four-service development sandbox that
> was rebuilt and proven on a bare host this session (PostgreSQL 17 on
> :5432 with `ledgersg_dev` AND `test_ledgersg_dev` loaded from
> `apps/backend/database_schema.sql` — 48 tables / 158 RLS policies;
> Redis 7 on :6379; the API on :8000; the web app on :3000). The mirror
> is INTENTIONALLY a testing/development/demo environment — DEBUG on,
> the two dev servers, the demo credentials — and
> `https://ledgersg.jesspete.shop` / `https://ledgersg-api.jesspete.shop`
> are this same dev stack behind a Cloudflare Tunnel. What moved: the
> gate runner now runs the full native gate set (`vitest`, `tsc`,
> `eslint`, the Playwright `mobile-nav` project live — 17 rows, zero
> skips — beside the backend suite and the e2e:full leg), the compose
> header and env guidance were corrected, and every variable the
> compose and the two apps read is tabulated in
> `docker/env_settings_explained.md`. Validation of the Docker side at
> this refresh is STATIC (no Docker daemon on the authoring host — see
> "Honest boundaries"); the same gate set was run green natively.

It is the *mirror* stack; `apps/backend/docker-compose.yml` (the P110
stack) remains the production-oriented backend-only deployment. The
differences, stated plainly:

| | P110 (`apps/backend/`) | z-mirror (`docker/`) |
|---|---|---|
| Purpose | contained backend serving | independent test mirroring |
| Services | db + redis + api + celery + beat | db + redis + api + **web** |
| PostgreSQL | **17-trixie** (P179: the same live-verified digest as the mirror — the pre-P179 16 contract retired) | **17-trixie** (the sandbox's own: Debian 13 + PG 17) |
| Code | bind-mounted (live editing) | **COPIED at build** (image = repo); the repo root is additionally mounted **read-only at `/repo`** in api+web (and at `/repo-scripts` in api) since P170 — the suites' repo-relative tests need the monorepo layout |
| Schema | initdb chain | same initdb chain, **both DBs verified** |
| Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P284 tree at
> `68cd9402` + fix `d3312859`, 2026-12-21): a system prune up
> front (0B — the prior post-prune had cleared the reclaimable
> set; disk holds 91%/14G free), volumes WIPED (by instruction)
> and re-initdb'd at schema **v1.2.96** (seven rungs above the
> prior mirror load v1.2.89: P274 v1.2.90, P275 v1.2.91, P278
> v1.2.92, P279 v1.2.93, P280 v1.2.94, P281 v1.2.95, P282
> v1.2.96 — P283/P284 added no rung; the census HOLDS
> **48/157** both databases; the schema file's bytes moved,
> +618/−33 lines, so the runner's ledger stamp re-armed to the
> new live sha256 `b7519e66…`), api+web images rebuilt from HEAD
> (the P274–P284 waves; backend 4637 → 4807, web 1361 → 1381 —
> incl. the P274 eight-audits convergence through the P284
> archive-completeness FK census). Run 1 read backend
> 4805/2-failed with web 1381 + e2e 89 green: both failures were
> the p235 mypy slice over ONE error — P274's precision check at
> `coverage_service.py:1051` negated `Decimal.as_tuple().exponent`
> (typed `Literal['n','N','F'] | int`; 3429 > pin 3428) —
> narrowed with an `isinstance(exponent, int)` guard
> (behavior-identical: the finite guard above already refuses the
> str-exponent shapes; the targeted slice re-ran 2/2 green and
> the owner committed it as `d3312859` "z-sandbox fix patch"
> mid-run). Run 2 (final): ALL SELECTED SUITES GREEN — backend
> **4807 passed** (720s), web **1381 passed (168 files)**, e2e
> **86 passed** (8.4m). Post-load probes: census 48/157 both
> DBs, the ledger stamp `1.2.96|manual|b7519e66…` both DBs,
> `chk_event_log_action` words intact, demo login OK. External
> phase: the seven knobs re-applied (`BUILD_SHA` = HEAD
> `d3312859`, fresh health token, hint-domain closure intact) —
> CORS refusal, health + `build_sha`, `rpId`, CSP, browser
> login + reload-survives all re-verified live.
> Prior refreshes: P273 (`2e803f7e`, volumes wiped at v1.2.89,
> full matrix 4637/1361/86 run 3 after the ripgrep Dockerfile
> fix + the web auth-provider wait fix), P262 (`82f5c378`, volumes wiped at v1.2.87,
> full matrix 4489/1343/86 first pass, ledger stamp re-armed to
> the P255–P262 file's new hash), P254 (`18d84a70`, volumes wiped at v1.2.87,
> full matrix 4431/1343/86 after six at-source mypy fixes incl.
> the coverage_service property-call runtime bug + the p244
> psql-shim/ledger-stamp runner arming), P242 (`b6a59f9e`, volumes wiped at v1.2.81
> after a 1.983GB system prune, full matrix 4292/1316/86, census
> 45/150), P235 (`a19e9a7e`, volumes wiped at v1.2.76
> after a 3.43GB system prune, full matrix 4117/1314/86 after
> the upstream scripts-lint fix + the runner's PIPESTATUS
> capture fix), P225 (`aca87402`, volumes wiped at v1.2.68,
> full matrix 3879/1314/86 after the poster re-aim + forwarder
> listen-wait hardening), P222 (`bb420eb8`, volumes wiped at v1.2.67,
> full matrix 3853/1314/86 first pass; the bug #4 word census
> verified on the fresh load), P221 (`3622aa4d`, volumes wiped at v1.2.67,
> full matrix 3842/1314/86 after two at-source fixes — bug #4
> below + the outgrown guide-window pin; one p186 timing flake
> re-proven in isolation), P216 (`508d838c`, volumes wiped at v1.2.65,
> full matrix 3791/1314/86 first pass), P215 (`5ed53f1c`, volumes wiped at v1.2.65,
> full matrix 3777/1314/86 — the host-disk-full failure class
> diagnosed + closed, pitfall #23, and the runner hardened:
> census move-aside covers named root files; FR mint retries;
> register/confirm channel warm-up), P205 (`2e3c1a2d`, volumes wiped at v1.2.61,
> full matrix 3594/1312/86, reload bounce closed live), P200 (`51fc0dfa`, images rebuilt on HELD
> v1.2.57 volumes, CORS residual closed live, targeted rows),
> P199 full matrix 3449/1278/86 at v1.2.57 (session_403), P192
> 3200/1237/86 at v1.2.52, P178 3022/1119/86 at v1.2.47. The
> P199 refresh fixed, at source, the register accept-panel
> wrong-session flip the mirror runs exposed (see Bugs found by the
> mirror, item 3) and three runner substrate-arming gaps (pitfall
> #21/#22). The procedure below is the
> exact one that produced those numbers; the pitfalls section explains
> every deviation from the naive commands and why it is required.

## The canonical procedure (one command)

```bash
bash docker/run_z_sandbox_tests.sh            # build + up + substrate + every gate
bash docker/run_z_sandbox_tests.sh --no-e2e   # the gate set minus the e2e:full leg
bash docker/run_z_sandbox_tests.sh --e2e-only # just the e2e:full leg (stack already up)
```

The runner's gates, in order — each prints `[PASS]`/`[FAIL]` with its
summary line, and **any failure exits non-zero**:

| Gate | Where it runs | What it is |
|---|---|---|
| backend pytest | api container, `/repo/apps/backend` | `python -m pytest -q -p no:cacheprovider` with the testing overrides (`DB_NAME=test_ledgersg_dev`, superuser `DB_USER`, `config.settings.testing`), unprivileged (`-u 65534`) |
| web vitest | web container, `/app` | `npx vitest run` — the web unit suite |
| web tsc | web container, `/app` | `npx tsc --noEmit` |
| web lint | web container, `/app` | `npm run lint` (eslint) |
| web playwright mobile-nav | web container, `/app` | `npx playwright test --project=mobile-nav`, **live**: the browser leg is armed first so the rows that need `E2E_API_URL` run; zero skips and zero failures are required (17 rows) |
| e2e full | web container, `/app` | the repo's e2e runner (`scripts/e2e-full-runner.mjs`) with the forced-reset legs armed — skipped with `--no-e2e` |

Flags: `--skip-build`, `--skip-up`, `--no-e2e`, `--no-mobile-nav`,
`--backend-only`, `--web-only`, `--e2e-only`. `--web-only` runs vitest +
tsc + lint + mobile-nav; `--no-e2e --no-mobile-nav` is the cheap path
(no container is recreated). The script leaves the stack **running in
its pre-run configuration** — the web container is restored to the
`NEXT_PUBLIC_API_URL` it carried before the run, the api container
plain (corpus off) — and restores everything it touches on the host
(trap-protected, also on Ctrl-C). Evidence logs land in
`docker/logs/<stamp>/`. The rest of this document is the manual
equivalent, with the reasoning.

## First boot (a freshly-cloned host)

```bash
# The four required dev secrets (the sandbox's own .env values work):
export Z_SANDBOX_SECRET_KEY="any >=50-char dev value (signs dev JWTs only)"
export Z_SANDBOX_DB_PASSWORD="the postgres superuser bootstrap password"
export Z_SANDBOX_APP_PASSWORD="CHANGE_ME_IN_PRODUCTION"   # see the parity warning below
export Z_SANDBOX_REDIS_PASSWORD="the redis requirepass value"

# Build (the code lands in the image — a git pull + rebuild IS the
# deploy) and gate on health:
docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
```

**Parity warning — `Z_SANDBOX_APP_PASSWORD`:** in development this must
be `CHANGE_ME_IN_PRODUCTION`, the schema §15 dev-parity password.
Thirteen RLS/security tests connect directly as `ledgersg_app` with
exactly that password (sandbox skill §0.2); a "real" random password
fails them all with `password authentication failed` even though the
stack itself is healthy. (In production the P110 flow rotates it —
never in this mirror.)

**Compose interpolation trap:** every `docker compose` subcommand —
including innocent `ps`, `logs`, `down` — fails with
`required variable Z_SANDBOX_* is missing` unless the four vars are
set, because the file uses `:?` guards. Prefix compose calls with
`sudo env Z_SANDBOX_SECRET_KEY=… … docker compose …` (as the script
does) when running under `sudo`. Plain `sudo docker exec|ps|logs`
against named containers needs no vars.

The `db` service (postgres:17-trixie — the same generation the
Debian 13 sandbox runs, and the same digest as the P110 stack since
P179) loads the initdb chain on its **empty-volume first boot**:
`01-schema.sql` (the schema file, mounted LIVE from
`apps/backend/database_schema.sql` so a fresh volume always boots the
file's CURRENT banner and the census moves with the repo) into
`ledgersg_dev` → `02-test-db.sh` (the same schema into
`test_ledgersg_dev` — the both-databases doctrine; it then verifies
BOTH databases fail-closed against the current census pair and the
rung probes) → `03-app-role.sh` (the `ledgersg_app` role's password +
the completion marker the healthcheck gates on) → `04-demo-substrate.sh`
(the dev/test object-count parity assertion — the demo substrate itself
is seeded through the API after `up`, see the next section).
**A schema-rung change on an existing volume** never re-runs initdb
(initdb runs only on an empty volume). Two remedies: apply the current
rung host-side on both databases (`python3 scripts/apply_p332_rung.py`
for the v1.2.108 posture rung — the latest of the `apply_p*_rung.py`
chain), or wipe (`docker compose down -v`) and let the fresh initdb
reload the file. **The populated-database guard (P332):** the schema
file opens with `DROP SCHEMA … CASCADE` and now REFUSES a load over a
database that already carries the LedgerSG schemas (ON_ERROR_STOP
aborts, nothing is touched) unless `psql -v ledgersg_force_reload=1` is
passed deliberately — so a bare reload can never wipe a populated
volume, and the initdb chain (which only ever loads fresh databases)
is unaffected. A stale volume surfaces as a failed rung probe in the
census gate or the health probes, never as silently wrong behaviour.
(The historical volume notes for the pre-P285 rungs — v1.2.47 to
v1.2.89 — are retained in the addenda below as the dated record.)

**Stale-volume symptoms and the exact remedy.** A volume first booted
on an older rung answers the census pair or a rung probe wrong: rerun
the runner after applying the current rung (`python3
scripts/apply_p332_rung.py`, both databases) or wipe the volumes. The
runner's census gate names the remedy on a mismatch.

**Build time expectation:** the web build context is large (host
`node_modules` rides along unless dockerignored — ~790 MB observed)
and its transfer dominated the first build (~7 min of a ~13 min
build). Subsequent builds reuse layers but still transfer the context.
The backend build (apt + `pip install -e ".[dev]"`) is ~2 min.

## The demo substrate (the post-up step)

The sandbox's demo org/user (the one the screenshots and e2e run
against) is seeded **through the API**, not initdb — it needs the api
service answering. After `up --wait`:

```bash
# inside the api container (bash — the script is NOT python; the
# /repo-scripts mount is the P170 repo-root mount's scripts/ subset):
docker exec z_sandbox_api bash /repo-scripts/bootstrap_demo_substrate_session40.sh \
  http://127.0.0.1:8000
# …or from the host against the published port — BUT since P197 the
# register/verify step needs the verification token from the api
# container's stdout (the console email backend), so stream the
# container log to the file the bootstrap reads first (the canonical
# runner does exactly this; without it a fresh DB dies with
# "no verification token in /tmp/backend.log"):
sudo docker logs -f z_sandbox_api > /tmp/backend.log 2>&1 &
E2E_BACKEND_LOG=/tmp/backend.log \
  bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
```

It is idempotent — reuse-what-exists, exactly as `DEPLOYMENT.md` §9
documents. If the demo login answers `account_locked` (a prior e2e
run's negative-login specs can lock the shared demo account), unlock
it first (dev DB only):

```bash
docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -c \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'"
```

## Running the suites inside the mirror

> **P226 — the evidence-log family:** the canonical runner
> (`docker/run_z_sandbox_tests.sh`) now tees every suite's COMPLETE
> output to `docker/logs/<stamp>/*.log` (timestamped artifacts,
> gitignored), prints the failing-identity block + the artifact path on
> any failure, and FAILS outright if an evidence log cannot be written
> — the P225 refresh's "one failing sibling was lost to the runner's
> tail-3 truncation" can never recur (report 1's LSG9-L02). The manual
> per-suite sections below keep their short console tails.

### Backend (expect the manifest's `backend` count — see "Expected suite totals" below)

The bare `docker exec z_sandbox_api python -m pytest -q` is **wrong**
in this stack — the container exports `DB_NAME=ledgersg_dev`,
`DB_USER=ledgersg_app` and `DJANGO_SETTINGS_MODULE=development`, and
`config/settings/testing.py` reads `DB_NAME` from the environment, so
the suite would target the **dev** database as the app role under
development settings. The working invocation (the P110 orchestrator's
`stack_test` overrides, plus workdir/env fixes for the read-only
mount):

```bash
# one-time container prep — survives only until the container is
# recreated. git, ripgrep and the psql path shim are BAKED into the
# current api image (docker/z-sandbox-backend.Dockerfile); only the
# loopback forwarder is a real per-run step:
docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=… z_sandbox_api \
  python3 /repo/docker/z-sandbox-loopback-forwarder.py

# host prep (the script does this + restores after): move every
# non-whitelisted top-level DIR aside (the root-census gate) and shim
ln -s /opt/venv apps/backend/.venv        # only if apps/backend/.venv is absent

# the nobody-owned ruff cache dir (as root — /repo is read-only)
docker exec z_sandbox_api sh -c \
  'mkdir -p /tmp/ruff-cache-nobody && chown 65534:65534 /tmp/ruff-cache-nobody'
# the suite, unprivileged
docker exec -u 65534:65534 -w /repo/apps/backend \
  -e HOME=/tmp \
  -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg \
  -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -e TEST_PG_HOST=127.0.0.1 \
  z_sandbox_api python -m pytest -q -p no:cacheprovider
```

Why each piece:

- **`-w /repo/apps/backend`** — run from the *mounted* tree, not the
  image's `/app` copy: ~25 test files resolve the repo root as
  `Path(__file__).parents[4]` and walk `docs/`, `scripts/`,
  `.github/`; from `/app` they die at collection (`IndexError: 4`) or
  read wrong paths (`/apps/backend/apps/peppol/schemas`).
- **`-u 65534:65534` + `HOME=/tmp`** — the pytest leg runs as
  `nobody`: three chmod-000 unreadability rows (p288-a2c, p289-a4a,
  p292-a4) answer DID NOT RAISE when the reader is root (root reads
  through mode-000 files). The nobody-owned `RUFF_CACHE_DIR` is created
  first because `/repo` is read-only.
- **Loopback forwarder** (`docker/z-sandbox-loopback-forwarder.py`,
  stdlib-only): `config/settings/testing.py` defaults the cache to
  `redis://localhost:6379/1` and several tests connect directly to
  `host=127.0.0.1 port=5432` — inside the api container those loopback
  ports are empty (services live at `db`/`redis` DNS names, Redis
  behind `requirepass`). The forwarder relays `5432→db:5432` plain and
  `6379→redis:6379` with a one-shot AUTH injection whose `+OK` it
  consumes, keeping client RESP framing aligned. It dies on container
  restart/recreate — restart it after any such event.
- **`RUFF_CACHE_DIR` + `-p no:cacheprovider`** — `/repo` is a
  read-only mount; ruff and pytest would otherwise fail trying to
  write caches into it (the scripts-lint gate test hits this first).
- **`.venv` shim** — the lint-gate tests exec
  `apps/backend/.venv/bin/ruff`; the image venv is `/opt/venv`. The
  absolute symlink resolves inside the container. Create it only if
  absent; remove it after the run.
- **Move-aside** — the root-census gate
  (`test_root_artefact_census_p159`) whitelists exactly
  `{apps, docs, scripts, skills, docker, .git, .github, .ruff_cache}`
  at the root; any other top-level *directory* on the host (session
  junk: `.venv`, `backup.docker`, …) fails it. The script moves such
  dirs to a sibling backup dir for the backend run and restores them.

### Web unit (expect the manifest's `web_unit` count — see "Expected suite totals" below)

```bash
docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'
docker exec -w /app z_sandbox_web npx vitest run
```

Run from the **image tree** (`/app`), not the mount: the image's
`node_modules` come from `npm ci` at build and are complete, while a
host `node_modules` may be stale (observed: missing the declared
`tw-animate-css`, which breaks the compiled-CSS contract tests).
The `/docs` symlink exists solely so the GST-parity fixture test —
which reads `docs/parity_fixtures/gst_parity_p152.json` five levels
above its source file — resolves into the mounted repo.

### Web type-check and lint (the two static gates — zero problems = green)

```bash
docker exec -w /app z_sandbox_web npx tsc --noEmit     # the `npm run typecheck` gate
docker exec -w /app z_sandbox_web npm run lint         # eslint
```

Both run from `/app` for the same reason as vitest (complete
`node_modules`); neither touches the containers, so the runner always
has them in the cheap path.

### Playwright mobile-nav project (live — 17 rows, zero skips)

The `mobile-nav` project (`apps/web/playwright.config.ts`: Chromium at
a Pixel 5 viewport over the three `mobile-nav*.spec.ts` files) is the
mobile-navigation contract's gate. Ten of its rows are backend-free
(`page.route()` mocks); the seven in `mobile-nav.spec.ts` **skip
without `E2E_API_URL`** and sign in through the e2e creds seam, so a
green run of all 17 needs the live browser leg:

```bash
# 1. the browser leg (the localhost rule below): recreate web pinned to
#    http://localhost:8000, install the tools a web recreate wipes
#    (python3 for the relay, chromium for Playwright), start the HTTP relay
NEXT_PUBLIC_API_URL=http://localhost:8000 sudo env … docker compose -f docker/docker-compose-z-dev-sandbox.yml up -d --wait web
docker exec z_sandbox_web sh -c 'apt-get update -qq && apt-get install -y -qq --no-install-recommends bash curl python3 && npx playwright install --with-deps chromium'
docker exec -d -e LOOPBACK_HTTP=1 -e Z_SANDBOX_REDIS_PASSWORD=… z_sandbox_web python3 /repo/docker/z-sandbox-loopback-forwarder.py

# 2. the project, live: CI stays unset so Playwright REUSES the compose
#    web service's dev server on :3000
docker exec -w /app \
  -e E2E_API_URL=http://localhost:8000 \
  -e E2E_DEMO_EMAIL=demo@ledgersg.sg -e E2E_DEMO_PASSWORD=demo1234pass \
  z_sandbox_web npx playwright test --project=mobile-nav
# expect the list reporter's last line: "  17 passed (…)" — a line that
# reads "N passed, M skipped" means the browser leg was not armed.
```

The demo pair is the substrate's standing credentials (the "demo
substrate" section above); the runner passes exactly these values and
fails the gate on any skip, any failure, or fewer than 17 passes. Run
it from `/app` — Playwright's `outputDir` cannot live on the read-only
`/repo` mount.

### E2E (expect the manifest's `e2e` count — see "Expected suite totals" below)

The runner's e2e:full leg — the one gate the `--no-e2e` flag skips (it
is the long leg: ~9 minutes plus its container arming). It shares the
browser leg the mobile-nav gate armed, then arms the forced-reset
corpus pair (an api recreate) and streams the api log into the web
container; afterwards the runner restores api plain and web to its
pre-run `NEXT_PUBLIC_API_URL` (on a tunnel host that is the public API
origin — never the loopback value).

Never run bare `npx playwright test` for the live suite: the specs
expect the **runner's** per-run credentials (`E2E_DEMO_EMAIL/
PASSWORD/UEN`), its substrate bootstrap, and its teardown. Run the
repo's runner inside the web container:

```bash
# prep ONCE per web-container recreation (recreates wipe these):
docker exec z_sandbox_web sh -c \
  'apt-get update -qq && apt-get install -y -qq bash curl python3 && \
   npx playwright install --with-deps chromium && \
   ln -sfn /repo/scripts /scripts && ln -sfn /repo/docs /docs'
# chromium must match @playwright/test (1.58.2 → chromium-1208) —
# install AFTER the version resolves, never from a stale cache.
# (The documented alternative — `build web --build-arg WITH_PLAYWRIGHT=1`
# — produces the same layer at image-build time, at full-context cost.)

# the browser must speak to http://localhost:8000 — see "the localhost
# rule" below. Recreate web with that NEXT_PUBLIC_API_URL, then start
# the HTTP relay in it:
docker exec -d -e LOOPBACK_HTTP=1 -e Z_SANDBOX_REDIS_PASSWORD=… \
  z_sandbox_web python3 /repo/docker/z-sandbox-loopback-forwarder.py

# stream the api log into the web container (the email-token channel
# several specs read at /tmp/backend.log). Start this LAST, after all
# recreates — it dies whenever api or web is recreated:
sudo docker logs -f z_sandbox_api 2>&1 \
  | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log' &

docker exec -w /app \
  -e E2E_API_URL=http://localhost:8000 \
  -e E2E_BACKEND_LOG=/tmp/backend.log \
  -e E2E_FORCED_RESET_EMAIL=… -e E2E_FORCED_RESET_PASSWORD=… \   # see below
  z_sandbox_web node scripts/e2e-full-runner.mjs
```

**The localhost rule.** Three independent mechanisms pin the browser
leg to the *name* `localhost`, and each produces a distinct failure
cluster when violated (all observed live):

1. Django's development `ALLOWED_HOSTS` — the env-read default
   `["localhost", "127.0.0.1"]` (`config/settings/development.py`; the
   compose does not plumb the variable) rejects `Host: api:8000` with
   `DisallowedHost` — service-name addressing never works
   browser-side.
2. Cookies are host-scoped (ports ignored): `session_hint` +
   refresh cookies set for host `127.0.0.1` are invisible to JS on
   origin `http://localhost:3000` (and vice versa), so the pre-flight
   refresh never fires and full page loads bounce to `/login`
   (session/members/credit-notes failures).
3. The WebAuthn RP id defaults to `localhost`; a browser on
   `http://127.0.0.1:3000` cannot complete passkey/passwordless
   ceremonies against it.

So: browser origin `http://localhost:3000` (the Playwright default —
do **not** set `PLAYWRIGHT_BASE_URL` to the IP form), API at
`http://localhost:8000` via the web container's loopback relay
(`LOOPBACK_HTTP=1` binds `127.0.0.1:8000 → api:8000`; `localhost`
resolves there). The dev server must be recreated with
`NEXT_PUBLIC_API_URL=http://localhost:8000` for its client bundle to
call that address — compose parameterises it
(`${NEXT_PUBLIC_API_URL:-http://api:8000}`); restore the default
afterwards.

**Forced-reset legs.** The runner arms them by re-daemonizing a
host-process backend — impossible across containers (its `pgrep`
sees nothing; by design it then fails soft and the spec skips:
85 passed / 1 skipped). To arm them for real, do manually what the
runner does on a host (the script automates exactly this):

1. Mint a **fresh** dedicated pair per run (its lifecycle is
   single-use: first login completes + flags, second is refused, the
   reset cures — reusing a pair across runs fails deterministically).
2. Write the one-line corpus (sha256 of the lowercased email) to a
   file inside the repo mount, e.g. `docker/.e2e-breach-corpus.txt`.
3. Recreate `api` with `BREACH_EMAIL_CORPUS_FILE=/repo/docker/<file>`
   (compose passthrough; empty = screening off). Verify via
   `/api/v1/health/` → `breach_corpus.email.loaded == true`.
4. Register the dedicated pair **after** the armed restart.
5. Export `E2E_FORCED_RESET_EMAIL/PASSWORD` into the runner's
   environment (the runner preserves `process.env`; its own mint
   attempt fails soft as above). Afterwards recreate `api` plain and
   delete the corpus file.

**Runner-from-`/app` note:** the runner derives repo-relative paths
from its own location, so from the image tree it needs `/scripts`
(its substrate step) symlinked — and its Playwright `outputDir`
cannot live under the read-only `/repo` mount, which is why the run
stays in `/app`.

## Pitfalls, symptoms & fixes (distilled from the live runs)

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | `required variable Z_SANDBOX_* is missing` on `compose ps/down` | `:?` interpolation guards run for every subcommand | `sudo env Z_SANDBOX_… docker compose …` always |
| 2 | 13 RLS tests: `password authentication failed for ledgersg_app` | custom app password | dev parity: `CHANGE_ME_IN_PRODUCTION` |
| 3 | 25 collection `IndexError: 4` + path asserts (`/apps/backend/apps/peppol/schemas`) | tests resolve repo root by `parents[4]`; image copy is backend-only | `/repo` mount + run pytest from `/repo/apps/backend` |
| 4 | cache/membership tests: `ConnectionError … localhost:6379` | `testing.py` hardcodes `redis://localhost:6379/1` (no auth); container Redis is `redis:6379` + requirepass | loopback forwarder with AUTH injection (dies on recreate — restart it) |
| 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) |
| 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` |
| 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) |
| 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) |
| 9 | census reads **above 48** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → the current pair, 48/158 at v1.2.108 |
| 10 | git-dependent tests fail | no `git` in the api image — only on an image older than the 2026-12-25 rebuild round: git and ripgrep are BAKED into `docker/z-sandbox-backend.Dockerfile` since (the runner keeps an idempotent `command -v git \|\| apt-get install` line for older images) | rebuild the api image; on an old image `apt-get install git` in api (lost on recreate) |
| 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture |
| 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) |
| 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames |
| 14 | passkey/passwordless ceremonies fail | RP id `localhost` vs origin `127.0.0.1` | localhost rule |
| 15 | email-token specs find no/stale tokens | `/tmp/backend.log` absent or replayed history | streamer started **last** (dies on any recreate); fresh forced-reset pair per run |
| 16 | `mkdir …/test-results` ENOENT under `/repo/apps/web` | Playwright outputDir on ro mount | run the runner from `/app` |
| 17 | anything freshly installed "disappears" | recreates wipe the container layer (apt packages, chromium, forwarders, symlinks, `cp`'d fixes) | order: recreates first, installs second, streamer last; rebuild images for code changes |
| 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 89/89) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake |
| 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header |
| 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing (option 1), or **the P202 `SESSION_HINT_COOKIE_DOMAIN` knob (option 2 — SHIPPED; applied + verified live at the P205 refresh: both CLI browsers stay on `/dashboard/` across a full reload)**: set it to the shared registrable domain (the mirror's passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`) and the hint morsel carries `Domain=`; the HttpOnly refresh token stays host-only; see External access above |
| 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) |
| 22 | mirror reruns only: substrate bootstrap fails *again* (`no verification token` / `confirm rejected twice`) on a verified standing demo; forced-reset spec stuck at `/login/` | two P197 edges the mirror arming missed: the bootstrap demands a live token confirm even for an already-verified user (resend is a calm no-op; the token history died with the last api recreate), and the mirror's forced-reset pair was registered but never verified (native runner verifies it — `e2e-full-runner.mjs` §1b — the verified-email login gate then refuses the pair) | runner (2026-12-12): skip the bootstrap when demo login + substrate documents already exist; verify the forced-reset pair from the streamed log exactly like the native runner |
| 23 | intermittent 500s on WRITE paths only (register 500, confirm `internal_error`, empty confirm bodies, one outbox flake) while reads stay green; eventually the DB checkpointer PANICs `No space left on device` and crash-loops once | the HOST disk reached 100% (`/Home1` 139G/147G): Docker builder cache (13.4GB) + stale images squeezed out WAL checkpoint temp writes and log writes first — reads survive, writes fail | check `df -h` on the Docker root BEFORE debugging app code; `sudo docker builder prune -f` reclaimed 11.13GB at the P215 refresh (disk back to 91%, 14G free) and every transient vanished (steady-state loops 3/3 green). Prune between refresh cycles; never debug a write-path 500 on a full disk |
| 24 | playwright `mobile-nav` answers `10 passed, 7 skipped` | the seven rows in `mobile-nav.spec.ts` skip without `E2E_API_URL` (green-by-default contract) — the browser leg was not armed: web still serves the `http://api:8000` bundle, the HTTP relay is absent, or the demo pair was not passed | the runner arms the leg (`[FAIL]` on any skip); manually: recreate web with `NEXT_PUBLIC_API_URL=http://localhost:8000`, install python3 + chromium in web, start the `LOOPBACK_HTTP=1` relay, pass `E2E_API_URL` + `E2E_DEMO_EMAIL/PASSWORD` |
| 25 | after a runner or e2e run on the tunnel host, the public site's CSP names `http://api:8000` / the browser cannot reach the API | a restore that hard-coded the loopback `NEXT_PUBLIC_API_URL` | the P336 runner captures the web container's `NEXT_PUBLIC_API_URL` before any browser-leg recreate and restores THAT value (also on Ctrl-C); recreate web by hand with the public origin if an older runner left it loopback |

## Bugs found by the mirror (fixed at source)

Running as the least-privilege `ledgersg_app` role (which the native
superuser dev sandbox never exercises) exposed two real serving bugs
on the non-org-scoped auth routes, where the tenant org GUC is unset:

1. **Email-invitation claim always 404'd** (`invitation_not_found`
   with a provably correct token+hash): `claim()` fetched with
   `select_related("org", "role")`, and RLS hides
   `core.organisation`/`core.role` rows when the org GUC is NULL, so
   the INNER JOIN eliminated the invitation row itself. Fix
   (`apps/core/services/email_invitation_service.py`): bare fetch,
   then pin `app.current_org_id` transaction-locally via
   `set_config` before the joined reads/writes.
2. **Membership accept always 500'd**: `accept_membership()` saved
   under the `user_organisation` UPDATE policy
   (`org_id = current_org_id()`), which matches 0 rows with the GUC
   unset → Django's `update_fields` guard raised. Fix
   (`apps/core/services/membership_service.py`): same transaction-
   local GUC pin before the save.

3. **Register accept panel flipped for the wrong signed-in user**
   (found live 2026-12-12, P199 refresh): `showAcceptPanel` keyed on
   *any* live session (`user && inviteToken`), so a browser context
   carrying another account's session (the e2e specs' owner login via
   `page.request` cookies) flipped the register form to the accept
   panel mid-fill — inputs detached deterministically in the mirror
   (container auth timing) while the native sandbox won the same race
   (fast local `/auth/me`). The panel copy even named the *form's*
   email while signed in as someone else. Fix
   (`apps/web/src/app/(auth)/register/register-form.tsx`): the panel
   requires the signed-in user's email to match the invitation email,
   and the copy names `user.email`. Cascade observed: the failed
   claim journeys left outstanding invitations that strict-mode
   locator counts in later specs (members) then trip on — reruns on a
   polluted volume fail there too; wipe or compact between e2e runs.

4. **The audit-action CHECK silently lost two vocabulary words**
   (found live 2026-12-15, P221 refresh): in `database_schema.sql`'s
   final `chk_event_log_action` re-derive, the line
   `'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'` was missing
   its trailing comma before `'MFA_DEVICE_LOCKED'` — Postgres
   concatenates string literals separated only by a newline, so the
   CHECK admitted the single bogus word
   `'IGDS_APPROVAL_WITHDRAWNMFA_DEVICE_LOCKED'` and neither real
   word. Every `MFA_DEVICE_LOCKED` / `IGDS_APPROVAL_WITHDRAWN` audit
   emit then failed its CHECK: swallowed fail-open in production
   (audit rows silently lost — the device-lock and IGDS-withdrawal
   evidence never landed), and in the test suite the swallowed error
   poisoned the enclosing transaction (`InFailedSqlTransaction` at
   the next query — 36 backend failures on a fresh mirror load,
   while DBs whose constraint predates/anticipates the file never
   see it). The P221 gate's own live-apply masked it the same way.
   Fix (`apps/backend/database_schema.sql` line 8683): the missing
   comma. Regression shape: a fresh-load constraint-word census
   (the live `pg_get_constraintdef` word list must contain both
   words as separate entries) — verified at this refresh; the
   file-wide adjacent-literal scan found no other defective site
   (the remaining hits are intentional multi-line literals).
   **Class closure (P222, upstream):** the standing gate
   `tests/security/test_audit_vocab_live_census_p222.py` (the
   adjacent-literal scanner over all seven vocabulary blocks +
   the live word-for-word census) found SIX more latent sites of
   the same class in the intermediate blocks — executed
   standalone on any re-apply they would merge the same words;
   all fixed file-internally (no rung), and this P222 mirror
   refresh re-verified the census on a fresh load (39 words, 0
   merged, both DBs). The mirror's own scan pattern was narrower
   than the gate's per-block scanner — the gate is the authority.

The two P170 fixes are behaviour-identical under the superuser posture (the
backend suite: 3777 passed under the current manifest counts); item 3
changes only the wrong-session case (the web suite: 1314 passed — the
P200 flip-guard row included). All
three are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code
that joins or writes org-scoped tables must pin the org GUC first** —
grep the fix sites for the pattern.

## Verification checklist

```bash
# census (framework-excluding form — see pitfall #9), both DBs -> 48 / 158 at v1.2.108 (the pair 02-test-db.sh and the runner's gate pin):
docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%'"
curl -s http://127.0.0.1:8000/api/v1/health/     # 200, database connected
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/   # 307
docker exec z_sandbox_redis redis-cli -a "$Z_SANDBOX_REDIS_PASSWORD" --no-auth-warning ping   # PONG
```

Expected suite totals: backend **6106 passed** · web **1565 passed (195 files)** · e2e **94 passed** — the counts track
`scripts/status_manifest.json` (the corpus-truth manifest; the
P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`
pins this row and the runner's expect-lines to the manifest — the
mirror runs the SAME suites from the SAME tree, so the manifest IS
the honest expectation; the re-pin is never hand-typed).
**P336 addendum (2026-12-31):** the gate set the runner executes was
brought level with the native development sandbox — beside the backend
suite, vitest and e2e:full it now runs `tsc --noEmit`, `npm run lint`
and the Playwright `mobile-nav` project live (17 rows, zero skips — the
manifest's e2e note carries the 17). The manifest stayed at the P335
wave through this refresh (the P336 re-pin is its own item): the three
expect-lines and this row now read 6106 / 1565 / 94 (the P338 re-pin
has since landed); the runner reports a
count that differs from the manifest as a NOTE, never as a failure —
the gate is the suite's exit code. Natively, on the reference sandbox
this refresh mirrors, the same gates answered: vitest 1565 passed (195
files), tsc 0 errors, eslint 0 problems, `mobile-nav` 17 passed; the
Docker side was validated statically only (see "Honest boundaries").
The last
**P206 addendum (2026-12-14):** the repo's canonical counts moved
3594 → **3615** backend (+21 the file-seam-integrity wave's rows — the
IGDS refusal family, the payment-evidence pair, the period-creation
integrity narrowing, the journal MANUAL-only guard, the UEN NULL
normalisation, the rider pair; NO schema rung — the census HOLDS at
42/141, the pins stay v1.2.61, so a mirror refresh needs NO volume
wipe — only the image rebuild for the baked app code). The next
`bash docker/run_z_sandbox_tests.sh` expect-line is 3615/1312/86
(badge 5013).

**P207 addendum (2026-12-14):** the repo's canonical counts moved
3615 → **3647** backend (+32 the MFA-policy-resolver wave's rows — the
resolver rung `core.resolve_enforced_mfa_bindings` [audit 4's R8-H3:
the org-policy MFA consult's RLS-invisible knob read under the app
role on auth routes, closed by the SECURITY DEFINER resolver], the
IGDS onboarding write surface [F-02 — the settings PATCH's
`igds_approved` under the gst_settings step-up + the MONTHLY force +
the exposure pair], the registration-date bound [F-07], the
API-guide route sweep's doc-test [R9-L5]). Schema rung **v1.2.62 —
FUNCTION ONLY**: the census HOLDS at 42/141, but a mirror refresh
must now also apply the function (the idempotent
`CREATE OR REPLACE FUNCTION core.resolve_enforced_mfa_bindings` from
the schema file on BOTH databases — NO volume wipe needed, the
rung is data-inert; the initdb fresh load carries it by
construction). The next `bash docker/run_z_sandbox_tests.sh`
expect-line is 3647/1312/86 (badge 5045).

**P208 addendum (2026-12-14):** the repo's canonical counts moved
3647 → **3676** backend (+29 the filing-seam-four-eyes wave's rows —
the `require_four_eyes_filing` policy toggle [R9-M2: the strict
reviewer≠filer mode at the filing seam], the manual-journal
control-account guard [R9-M1's account half — the
`test_accounts` fixture now mirrors the real seed's flags], the
frequency-transition control [R8-L2], the Box-13 variance gate + the
BCRS deposit guard [F-06]). **NO schema rung** — the census HOLDS at
42/141, the pins stay v1.2.62, and NO function application is needed
on a mirror refresh (every leg is application-level — image rebuild
alone carries the code). The next `bash
docker/run_z_sandbox_tests.sh` expect-line is 3676/1312/86 (badge
5074).

**P211 addendum (2026-12-14):** the out-of-band security-notification
wave (audit report 1's F-09 closed — the AgentMail SMTP side arrived):
backend 3726 → **3739** (+13 the p211 security-notification modules —
the three notification kinds MFA_DEVICE_LOCKED / MFA_DISABLED /
RECOVERY_CODE_USED riding the P197 outbox seam, the notification
service + the three plain-text templates + the four call sites, the
production SMTP knobs + the live AgentMail relay proof); web holds at
**1314**; e2e holds at 86 — badge **5139**. **Schema rung
v1.2.66 — CONSTRAINT-WIDENING ONLY** (the `core.email_outbox.kind`
CHECK gains the three notification kinds; the census HOLDS at
42/141): a mirror refresh on a HELD volume needs the rung's idempotent
DROP + re-ADD block applied to both databases (the
`docs/z-dev-sandbox_containers_start_log_6.md` forward note carries
the statement pair), a wipe-and-reseed needs nothing. The runner's
expect-lines read **3739/1314/86** (badge 5139).

**P216 addendum (2026-12-14):** the truth-corpus +
payment-evidence-bounds wave — the six 2026-12-14 round-10 audit
reports (`docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md`)
validated at the live tree; their four actionable residuals closed:
(1) the truth-corpus drift family — the CURRENT-status surfaces the
p84 gate did NOT pin re-aimed at the manifest truth source (the
AGENTS/PAD headers' P201-era sentence, the PAD's Total-Passing/
stack/census rows, the CLAUDE backend+database rows, the README
roadmap's unchecked 2FA/MFA row — now checked DONE P136→P211);
(2) the three `{value!r}` repr-leak sites in `return_service.py`
moved to the plain rendering; (3) the IGDS whole-dollar presentation
tail — Boxes 18/19/20 join `_WHOLE_DOLLAR_BOXES` (IRAS: only Boxes
6 and 7 carry cents); (4) the payment-date upper bound — a future
`payment_date` on the pay endpoint answers the typed 400
`future_dated_payment` (the serializer bound + the service parity
seam). The standing gate
`tests/security/test_truth_corpus_payment_bounds_p216.py` (14 rows)
pins all four families. **A mirror refresh at THIS rung needs NO
schema work and NO venv work** — v1.2.66 and Django 6.0.11 both
hold; the rebuild simply bakes the new tree (the runner's
expect-lines read **3791/1314/86**, badge 5191 at THIS rung — the
count-bump edit rides the standing `run_z_sandbox_tests.sh`
expect-lines convention; the living figures live in the Expected
suite totals row above — P230 restored the historical figures this
addendum originally carried, ending the retroactive re-aim that
made it contradict its own era). The dev/demo posture family deliberately untouched per
the owner's standing instruction.

**P215 addendum (2026-12-14):** the host-adaptation env-seam merge
wave — the Hostinger VPS change request CR-1…CR-4
(`docs/changes_merge_request_with_justifications.md`, the pending
upstream decision Addendum 8 records) merged upstream as four
default-parity env seams: CR-4 the Playwright `webServer.url`
readiness probe honours `PLAYWRIGHT_BASE_URL` (the `baseURL` line's
own expression — a hardcoded loopback probe never reuses the
running server on a host where the dev server is reachable at the
env URL but not at loopback); CR-2 the testing cache `LOCATION`
honours `TEST_REDIS_URL` (invocation-env-only, the P62/BE-C1 DB_NAME
doctrine — the CR document's `config()` form measurably resolves an
EMPTY `.env` row to `''` instead of the default, the empty-row trap);
CR-1 the development `ALLOWED_HOSTS` honours the env seam in the
base profile's own `Csv()` idiom; CR-3 the five live-DB DSN test
files (9 sites) honour `TEST_PG_HOST` via the concatenation form
(the literal VPS socket path merged NOWHERE — the never-merge guard
row pins that). Closed by the standing gate
`tests/security/test_host_adaptation_env_seams_p215.py` (13 rows:
the seam rows + the default-parity controls + the env-honour
subprocess proofs + the never-merge guard): backend 3764 → **3777**
(+13 the gate's own rows); web holds at **1314**; e2e holds at 86 —
badge **5177**. NO schema rung — v1.2.66 holds, the census HOLDS at
42/141; NO production behaviour change — the seams default
byte-identical, so the canonical/CI/docker behaviour is UNCHANGED
by construction (the mirror itself never sets any of the four env
names; the e2e readiness probe still reuses the running :3000 dev
server). A mirror refresh needs ONLY the image rebuild (the baked
tree picks up the new gate module + the re-aimed expect-lines). The
runner's expect-lines read **3777/1314/86** (badge 5177) at THIS
rung (the living figures live in the Expected suite totals row —
the P230 historical-restoration convention).

**P214 addendum (2026-12-14):** the app-tier doc-truth wave — a docs +
standing-gate wave (no production code, no schema rung, no web-code
change, no image-layer change): the drift class P213's gate shut on
the poster + Hostinger families was found on the app-level operator
docs (`apps/backend/README.md` — the Python floor, the schema row,
the NUMERIC census, the dead pytest path, the make-migrate guard
row, the nonexistent endpoint row; `apps/backend/TESTING.md` — the
test-DB name, the migration doctrine, the tail count; the web
STARTUP_GUIDE/README pair — the foreign paths, the dead npm
scripts, the reserved flags), closed by the standing gate
`tests/security/test_apptier_doc_truth_p214.py` (13 rows pinning
the app-tier family to the live truth sources — the pyproject, the
schema header, the test-DB census, the URL resolver, the Makefile,
the settings' canonical DB name, the package.json scripts, the
manifest): backend 3751 → **3764** (+13 the gate's own rows); web
holds at **1314**; e2e holds at 86 — badge **5164**. NO schema
rung — v1.2.66 holds, the census HOLDS at 42/141; the venv stack
is untouched (Django 6.0.11 holds; pip-audit + npm audit re-proven
**0 vulnerabilities** this session). A mirror refresh needs ONLY
the image rebuild (the baked tree picks up the new gate module +
the re-aimed expect-lines). The runner's expect-lines read
**3764/1314/86** (badge 5164).

**P213 addendum (2026-12-14):** the unpinned-surface truth wave — a
docs + standing-gate wave (no production code, no schema rung, no
web-code change, no image-layer change): the drift class P212's F-A
closed on the docker family was found on two MORE unpinned surfaces
(the poster's stat-tile family + the Hostinger skill's live rows —
the P178/P205-era figures), closed by the standing gate
`tests/security/test_unpinned_surface_truth_p213.py` (9 rows pinning
both families to the live truth sources — the manifest, the schema
header, the test-DB census, the pyproject pin, the docs/ plan
register): backend 3742 → **3751** (+9 the gate's own rows); web
holds at **1314**; e2e holds at 86 — badge **5151**. NO schema
rung — v1.2.66 holds, the census HOLDS at 42/141; the venv stack is
untouched (Django 6.0.11 holds; pip-audit + npm audit re-proven **0
vulnerabilities** this session). A mirror refresh needs ONLY the
image rebuild (the baked tree picks up the new gate module + the
re-aimed expect-lines). The runner's expect-lines read
**3751/1314/86** (badge 5151).

**P212 addendum (2026-12-14):** the dependency-security wave — the
Django 6.0.10 → **6.0.11** patch bump (the seven-CVE pip-audit
register the standing posture check surfaced; the manifest's
`django==6.0.11` flows into every image build automatically — no
image-layer pin exists to re-aim) + the tests/security
`test_dependency_security_floor_p212.py` gate (the CVE floor + the
manifest↔venv coherence rows, +3): backend 3739 → **3742**; web holds
at **1314**; e2e holds at 86 — badge **5142**. NO schema rung —
v1.2.66 holds, the census HOLDS at 42/141, a mirror refresh needs
ONLY the image rebuild. pip-audit + npm audit re-proven **0
vulnerabilities** at the bumped tree. The runner's expect-lines read
**3742/1314/86** (badge 5142).

**P210 addendum (2026-12-14):** the read-posture unification wave
(the external API authorization audit's six validated findings):
backend 3704 → **3726** (+22 — the banking 403 typed-envelope family
[X-1: the ten plain-string sites raise the typed `permission_denied`,
the message text unchanged], the fiscal-year list read spill [X-2:
the GET joins the sibling periods posture, member-open], the GST
returns read gate [X-3: the list/detail GETs member-open, the writes
keep `CanFileGST` at the method level], the global-role seed
idempotence [X-4], the contact DELETE bodyless-204 verb [X-6]); web
holds at **1314**; e2e holds at 86 — badge **5126**. **Schema rung
v1.2.64 — DATA-SEED ONLY** (the §14a system-roles seed becomes the
five guarded `WHERE NOT EXISTS` INSERTs; the census HOLDS at 42/141).
A mirror refresh on a HELD volume needs NO rung application — the
guards live in the schema FILE (a fresh initdb carries them by
construction; an existing volume's role rows are untouched — the
guard prevents the re-run class, never performs surgery). The next
`bash docker/run_z_sandbox_tests.sh` expect-line is 3726/1314/86
(badge 5126).

**P209 addendum (2026-12-14):** the repo's canonical counts moved
3676 → **3704** backend (+28 the envelope-unification wave's rows —
the JSON 404/500 fallback handlers for `/api/` [R9-L1's production
half: the unknown sub-routes and malformed-UUID paths answer the
typed envelope, never Django HTML], the DRF-native error-envelope
unification [F-08: every serializer 400 and detail-only
401-405-429 shape rides the ONE `{"error":{code,message,details}}`
contract, the field errors under `details.field_errors`], the
lock-cap operator unlock [R9-L2: the `mfa_unlock_totp_device`
command — dry-run default, `--commit`, the audited
`MFA_DEVICE_OPERATOR_UNLOCK` row], the dashboard threshold rename
[R9-L8: `gst_threshold_amount` → `current_turnover` on the
dashboard; the alerts twin → `gst_threshold_limit`]) and 1312 →
**1314** web (+2 the unified-envelope contract rows in
`api-client-errors`). **Schema rung v1.2.63** (FUNCTION rider +
CONSTRAINT rider — `audit.append_event`'s auth-shape action
vocabulary gains `MFA_DEVICE_OPERATOR_UNLOCK`, and the
`chk_event_log_action` CHECK re-derives with the word; the census
HOLDS at 42/141). A mirror refresh on a HELD volume needs the two
idempotent rung blocks re-applied from the schema file on BOTH
databases (the full `CREATE OR REPLACE FUNCTION audit.append_event`
+ the drop-and-re-add ALTER pair) — or the volume wipe (a fresh
initdb carries the rung by construction; the rung is data-inert for
existing rows). The next `bash docker/run_z_sandbox_tests.sh`
expect-line is 3704/1314/86 (badge 5104).

FULL LIVE mirror run is the provenance row above (2026-12-19, P262,
4489/1343/86 at schema v1.2.87 — system prune + volume wipe by
instruction + image rebuild, census HOLDS 48/157, green first
pass with no in-step defects; the P254 refresh before it wiped
at v1.2.87 (census 45/150 → 48/157) and fixed six mypy errors +
the coverage_service property-call runtime bug in-step, the
full re-run clean 4431/1343/86; the P242 refresh before it wiped at v1.2.81 after a
1.983GB system prune, green first pass 4292/1316/86; the P235 refresh
before it wiped at v1.2.76 after a 3.43GB system prune and fixed
the upstream scripts-lint findings + the runner's PIPESTATUS
capture bug in-step, the full re-run clean 4117/1314/86; the P225 refresh
before it wiped at v1.2.68 after the poster re-aim + forwarder
hardening, and the P222 refresh before that was green
first pass at v1.2.67 with the bug #4 word census verified, and the
P221 refresh before that exposed bug #4 + the
outgrown guide-window pin, both fixed at source upstream and closed
as a class by the P222 gate; the P205 refresh before that
before that wiped at
v1.2.61 with the same shape, and the P200 refresh before that rebuilt
the images on the held volumes and re-verified the changed rows +
the external surface —
see the provenance row); the P201 counts (3504/1287/86) were proven
NATIVELY in the authoring sandbox (the P201 matrix — the same suites
from the same tree at the same schema rung); a fresh Docker host
re-validates live: apply the v1.2.58 rung (or wipe the volume),
rebuild the api+web images from HEAD, and export
`Z_SANDBOX_BUILD_SHA=$(git rev-parse HEAD)` so the mirrored health
body self-reports the build commit (the P201 provenance knob). Run suites
**sequentially**, never overlapping a substrate-probing suite (the
sandbox skill §0.9 race doctrine applies unchanged).

## External access via Cloudflare Tunnel (two-hostname topology)

Verified live 2026-12-11 (P179 rebuild, `agent-browser` +
`playwright-cli`): the loopback services can be published through a
Cloudflare Tunnel as `https://ledgersg.jesspete.shop/` (web :3000) and
`https://ledgersg-api.jesspete.shop/` (api :8000). The containers and
ports stay loopback-bound; the tunnel dials them from the host.

**The one required configuration** — recreate `web` with the external
API origin. Both the client bundle (`API_BASE_URL`) and the CSP
(`connect-src 'self' ${apiUrl}`, `src/lib/csp.ts` via `src/proxy.ts`)
read `NEXT_PUBLIC_API_URL` at dev-server start, so a recreate (no
rebuild) is enough:

```bash
sudo env NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
  Z_SANDBOX_SECRET_KEY=… Z_SANDBOX_DB_PASSWORD=… \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=… \
  docker compose -f docker/docker-compose-z-dev-sandbox.yml \
  up -d --wait --force-recreate web
# verify: curl -sI https://ledgersg.jesspete.shop/ | grep -i content-security-policy
# -> connect-src 'self' https://ledgersg-api.jesspete.shop
```

Without it the CSP ships `connect-src 'self' http://api:8000` — the
service name is unresolvable (and mixed-content) from any real
browser. CORS: with the knob unset, development settings keep the
DX `CORS_ALLOW_ALL_ORIGINS = True` default; with
`Z_SANDBOX_CORS_ORIGINS` set, the P200 fix (`51fc0dfa`) turns
allow-all OFF and the explicit list binds instead (production
settings require the exact list either way). Verified live:
preflights 200 for the allowed origin, login → organisations →
dashboard metrics all 200, zero page errors.

**P193 hardening knobs (applied live 2026-12-12; two more plumbed
by the P201/P202 compose change, applied at the P205 refresh):**
the compose now plumbs all seven (`docker/env_settings_explained.md`
carries the table and the execution records). The values set on
this tunnel:
`Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` = the real web hostname/origin
(passwordless begin now answers `rpId = ledgersg.jesspete.shop` —
was `localhost`), `Z_SANDBOX_CORS_ORIGINS` = the web origin,
`Z_SANDBOX_TRUSTED_PROXIES` = `127.0.0.1` (the tunnel's loopback peer
is the immediate proxy, so per-client rate limiting can key on the
forwarded chain), and a random `Z_SANDBOX_HEALTH_DETAIL_TOKEN`
(public `/api/v1/health/` verified shrunk to
status/connectivity/version; the compose healthcheck sends the token
and stays healthy). **CORS residual CLOSED at P200 (verified live
2026-12-12 after the api image rebuild):** the P199 caveat — dev's
unconditional allow-all overriding the knob, attacker origins
reflected with credentials — was the mirror's own live find; the
fix honors the knob (set → allow-all OFF + the explicit list
binds; unset → the DX default). Post-rebuild probes: allowed
origin reflected exactly, attacker origin receives NO CORS
headers, localhost refused while the knob is set. Note the
mechanism: the knob only binds once the api IMAGE carries the
fix (the dev server serves the baked `/app` copy — the
pre-rebuild containers kept reflecting attacker origins with the
knob set). This dev mirror must still never carry real data
(demo credentials, DEBUG settings). **Two further knobs applied
at the P205 refresh:** `Z_SANDBOX_BUILD_SHA` = `git rev-parse HEAD`
(the public health body now carries the additive build-provenance
`build_sha` beside the trio — no detail-block leak), and
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the shared registrable domain
(the split-host reload closure below — verified live).

**Split-host session persistence — CLOSED at the P205 refresh
(option 2, applied live).** The limitation as it stood while the
knob was unset: a **full page reload bounces to `/login`** — the
JS-readable `session_hint` cookie was host-only (no `Domain`
attribute — `_refresh_cookie.set_session_hint`), so it lived on
the API hostname and was invisible to JS on the web hostname; the
pre-flight refresh never fired after the in-memory access token
was lost on reload (the refresh cookie itself would be sent —
same registrable domain ⇒ same-site — but the client never
attempted it without the hint). Closure (2) is now the live
posture: **`SESSION_HINT_COOKIE_DOMAIN` set to the shared
registrable domain** (`Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`
on this tunnel) — the hint morsel carries `Domain=` (verified on
the wire), the delete clears under the same domain, and the
HttpOnly refresh token deliberately stays host-only on the API
host. Verified live 2026-12-13 in BOTH CLI browsers: demo login →
`/dashboard/` → full reload → **stays on `/dashboard/`** (the
pre-flight silent refresh fires; zero page errors in
agent-browser). Option (1), single-hostname tunnel routing,
remains available but is no longer required for reload
persistence. Unset keeps the host-only posture byte-identical.
Passkey/passwordless
ceremonies additionally need `WEBAUTHN_RP_ID=<web hostname>`
(default `localhost`, `config/settings/base.py`) on the tunnel
topology.

Dev-only artefacts seen through the tunnel (harmless, do not chase):
Next HMR websocket `502`s, and Cloudflare's injected Insights beacon
blocked by `script-src` (the site CSP is doing its job).

Two things the P336 refresh states plainly about this topology. (1)
The development `ALLOWED_HOSTS` default is `localhost,127.0.0.1`
(`config/settings/development.py`, env-read but not plumbed by the
compose), so the tunnel's origin request must present a Host that list
accepts — cloudflared's `httpHostHeader` (or an equivalent origin
rule). The live verifications above passed, so the operator's tunnel
configuration already does this; that configuration is operator-side
and not in this repo. (2) Running the gate runner on the tunnel host is
safe: it pins the web container to `http://localhost:8000` only for
the browser leg and restores the `NEXT_PUBLIC_API_URL` it found before
the run — the public origin — when it ends, including on Ctrl-C.

## Publishing the ports (a CI host)

Everything binds loopback by default. To let other machines (or agents)
drive the stack, export the `*_BIND` knobs deliberately — the same
per-service decision the P110 stack documents:

```bash
export Z_SANDBOX_API_BIND=0.0.0.0   # the API on every interface
export Z_SANDBOX_DB_BIND=0.0.0.0    # psql access for agents
export Z_SANDBOX_WEB_BIND=0.0.0.0   # the dev server
```

## Honest boundaries

- **P336 (2026-12-31) — the Docker side is validated STATICALLY on the
  authoring host:** the compose file parses (PyYAML 6.0.4: four
  services, each with a healthcheck; `api` gated on healthy `db` +
  `redis`, `web` on healthy `api`), every `${VAR}` it interpolates is
  tabulated in `docker/env_settings_explained.md` (18/18), the runner
  is `bash -n` clean and its control flow was exercised end-to-end
  against stubbed `docker`/`sudo`/`curl` binaries (gate accounting,
  exit codes, the browser-leg arm/restore, the cleanup trap) — NOT
  against a Docker daemon, which the authoring host does not have. The
  in-container commands themselves are the ones proven live at the
  P335-and-earlier refreshes; the two new legs (`tsc`, `lint`) and the
  mobile-nav gate were proven natively on the reference sandbox (the
  same commands from `apps/web`), not in the containers. A Docker host
  re-validates them with one `bash docker/run_z_sandbox_tests.sh`.
- **Port 8000 is deliberate.** The API serves on :8000 because the e2e
  tooling expects it (`apps/web/playwright.config.ts`,
  `scripts/e2e-full-runner.mjs`'s `RUNSERVER_PATTERN`,
  `NEXT_PUBLIC_API_URL`'s default). The :8001 of the session docs is
  the SECOND, app-role dev instance some sessions run beside it
  (`rls_smoke` as `ledgersg_app`) — not a port the e2e config reads,
  and not a service this compose defines.
- **Daemon proof complete (2026-12-10):** the compose and both
  Dockerfiles were built and booted on Docker 29.7.2 and all three
  suites ran green inside the containers (see above). The earlier
  "statically validated only — no Docker daemon in the authoring
  sandbox" boundary is retired for this host class; a *different*
  host still needs its own first build (registry pulls are
  digest-pinned: `postgres:17-trixie@sha256:97fb5337…af1a9` — the
  multi-platform manifest; the owner-specified layer
  `0fcd3693…c121` is its amd64 layer — and `node:24-slim@sha256:115c0283…d27b8`).
- The mirror has **no celery/beat services** (unlike P110): tasks
  that assume a worker (e.g. anything not eager/online) behave
  differently here — the e2e runner's backend-restart legs fail soft
  (visible skip) for the same cross-container reason. Development
  settings run tasks inline where the suite needs them. **P176: the
  api service still seeds the beat rows at every boot** (the
  `python /repo-scripts/seed_beat_tasks.py` line in its command —
  the mirrored sandbox's dev DB carries the nine seeded
  PeriodicTask rows, matching the source-sandbox posture; the
  SCHEDULER itself is absent by design, the rows are the
  faithful-mirror state).
- The mirror does NOT reproduce the sandbox's rootless-PG socket path
  or its `/home/z` layout — the services are containerized
  equivalents, not byte-identical processes. The loopback forwarder
  and the `/repo` mount exist precisely to bridge the handful of
  places tests hardcode the sandbox topology.
- Serving runs as `ledgersg_app` (FORCE RLS applies) — deliberately
  stricter than the native sandbox's superuser dev server. Two real
  bugs were found that way (above); treat any new failure that only
  reproduces in the mirror as a serving-role bug until proven
  otherwise, not as mirror noise.

## P341 note (2027-01-01, session 687) — the seed target's standing-identity path

The compose seed target runs the repo's canonical substrate bootstrap. That script is now idempotent for an
ALREADY-VERIFIED demo identity: it tries the login first and skips the email-verification ceremony when the
login succeeds (the register is calm for an existing address and the resend for a verified one is silent by
design, so a re-run on a live stack used to die at the token step). A fresh database still registers,
confirms from the backend log and logs in exactly as before. Static checks only this wave (YAML, `bash -n`,
`py_compile`, `tests/check_docker_health.py --self-test` PASS) — no Docker daemon on the sandbox.

## P342 note (2027-01-01, session 689) — the reset path is green end-to-end

The compose stack's seed/reset path closes its loop: `reset_substrate.py --full` (run with the venv python — the GC
leg imports Django through `sys.executable`) walks bootstrap → GC → compactor → VERIFY to `RESET OK`, and the
compactor now collects GST-return residue (everything but the canonical 2026-01 F5) in addition to the document /
payment / contact / journal nets. The demo-org resolution also skips soft-deleted organisations — the member list's
own P263 convention. Static checks + the health checker's self-test PASS this wave; no Docker daemon on the sandbox
for a live boot.

## P343 note (2027-01-01, session 691) — the reset loop proven against FILED residue

The compose stack's reset path is now exercised against the hardest residue class: a full e2e run's FILED return
with payment evidence clears through the compactor's hardened deletion phase (the F8 retained-asset rows — a third
PROTECT dependent — plus the append-only settlement ledger and the FILED-return statutory guard, each surgically
disabled inside the transaction and re-armed before commit). The loop holds: e2e run → reset → canonical. Static
checks + the health checker's self-test PASS this wave; no Docker daemon on the sandbox for a live boot.

## P344 note (2027-01-01, session 693) — the harness trio is complete

The browser probe joins the two Python harnesses as a validated, target-configurable script: against a local
stack it answers 8/8 checks with zero page errors and captures the journey's API calls (the loopback names are
equivalent; only `/api/` paths are captured). Static checks + the health checker's self-test PASS this wave; no
Docker daemon on the sandbox for a live boot.

## P345 note (2027-01-01, session 695) — the full-matrix verification wave

Every suite in the corpus executed live in one session on the current tree (pytest 6106, vitest 195 files / 1565
rows, the e2e loop with the reset back to canonical, both Python harnesses, the browser probe). The in-container
equivalent is one `bash docker/run_z_sandbox_tests.sh` on a Docker host. Static checks + the health checker's
self-test PASS this wave; no daemon on the sandbox for a live boot.
