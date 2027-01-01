# LedgerSG — Hostinger VPS Deployment & Testing Status Report

- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2027-01-01 (P345-era wipe-and-redeploy, Addenda 9–19)
- **Current status:** see the latest Addendum (Addendum 19 — the P345-era wipe-and-redeploy at `fd32dd9b`) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.
- **Target:** Hostinger shared VPS `194.164.64.163`, SSH user `u413004886`, host `us-bos-web1510.main-hosting.eu`
- **Source repo:** `https://github.com/nordeim/ledgersg.git` → deployed tree `~/ledgersg` at commit **`2fb03f39`** ("z-sandbox containers refresh", on top of P205 `2e3c1a2d`) — **a P205-era header record**: the live commit at any moment is the Addendum chain's latest entry (Addendum 15 = the P255 wipe at `d7f7a25d`); read the addendum chain, never this header line, for the current deployed commit
- **Headline result:** Application **deployed and verified running** (PostgreSQL 17, Redis, Django API ×2, Next.js web, demo substrate). **pytest 3594/3594 ✅ · rls_smoke 17/17 ✅ · vitest 1312/1312 ✅** (the single Node-26-only failure proven by a Node-24 rerun) · ruff/tsc/eslint clean · health endpoints 200/200, web 307. e2e:full is the last gate in flight at this writing (see §4/§9). Mid-run the host froze for ~50 min (SSH session channel + HTTP unresponsive); it recovered on its own — PG had died and was restarted; all state on disk was intact (§7).

---

## 1. Decisions made (per your "best judgement" instruction)

| # | Decision | Why |
|---|----------|-----|
| 1 | **Dedicated PostgreSQL cluster** at `~/pgdata` on port **5432**, socket `~/pgrun` (existing `~/pgdata2`:5433 left untouched) | Docs/scripts assume :5432; the existing cluster was stopped with a stale socket and unknown contents |
| 2 | **Postgres via Unix socket only** (`DB_HOST=~/pgrun`) | This CageFS host has **loopback TCP down** — even a process connecting to its own 127.0.0.1 listener gets `ECONNREFUSED` (proven in-process). Public-IP hairpin TCP works. Socket is the safe, working path |
| 3 | **Redis built with `zig cc`** (0.14.1 in `~/zig`), `-j1`, `MALLOC=libc` | No `gcc`/`cc` on the host; `g++ -x c` breaks Redis's Lua deps build |
| 4 | **Redis on TCP port 16379 + `requirepass`**, bound `0.0.0.0`, URL `redis://:***@194.164.64.163:16379/N` | Port **6379 is blocked** by the host (listener ready, connects refused — verified vs 16379 which works). A `unix://` URL breaks Celery's result-backend/broker contract (13 tests assert `redis://`), so authenticated TCP is the working option. **Security note: see §8.** |
| 5 | **Dev-path serving** (Django `runserver` + Next `next dev --webpack`), bound `0.0.0.0`, reached via public IP | No sudo → no systemd/nginx. This matches the repo's verified dev deployment (session_412 shape) and the e2e runner's expectations. Production hardening steps are listed in §8 |
| 6 | **Next dev pinned with `taskset -c 0,1`** | With 64 visible CPUs, Next's worker farm spawns until `EAGAIN`; pinning fixes it (also used for vitest/ruff/pytest subprocess gates) |
| 7 | **Three one-line host-adaptation patches** on the VPS copy only (§6) | `development.py` hardcodes `ALLOWED_HOSTS`; `testing.py` hardcodes `redis://localhost:6379/1`; 5 test files hardcode `host=127.0.0.1` DSNs — all unreachable on this host. Patches are env-driven/socket equivalents, assertions untouched |

## 2. What was deployed

| Component | Where | Access |
|-----------|-------|--------|
| PostgreSQL 17.4 (rootless RPM tree `~/pgsql`) | cluster `~/pgdata`, socket `~/pgrun/.s.PGSQL.5432`, listen 127.0.0.1 (socket-only in practice) | roles `ledgersg` (superuser) + `ledgersg_app`; DBs `ledgersg_dev`, `test_ledgersg_dev` |
| Schema (SQL-First, `database_schema.sql`) | loaded into **both** DBs with `--set=app_password=CHANGE_ME_IN_PRODUCTION` | **42 domain objects / 141 RLS policies** on each DB (matches PAD census 42/141) |
| Contrib extensions | downloaded exact-match `postgresql17-contrib-17.4-1PGDG.rhel9` RPM, extracted into `~/pgsql` (`pg_trgm`, `btree_gist`, `pgcrypto` were missing from the original extraction and blocked the schema load) | — |
| Redis 7.2.5 (built from source) | `~/redis/root/usr/bin/redis-server`, data `~/redis/data`, password in `~/.redis_pass` (mode 600) | `194.164.64.163:16379` (auth required) |
| Backend venv | `~/ledgersg/apps/backend/.venv` (Python 3.13.18, Django 6.0.10) | `pip install -e ".[dev]"` ✅ |
| Web dependencies | `~/ledgersg/apps/web/node_modules` (`npm install`, 0 vulnerabilities) + Playwright chromium-1208 in `~/.cache/ms-playwright` | — |
| API :8000 (development settings, `ledgersg` role) | daemonized via `scripts/daemonize.py backend /tmp/backend.log`, `0.0.0.0:8000` | `http://194.164.64.163:8000/api/v1/health/` → **200 `{"status":"healthy","database":"connected",…}`** |
| API :8001 (`ledgersg_app` role, for rls_smoke) | daemonized `backend8001` → `/tmp/backend-8001.log`, `0.0.0.0:8001` | health **200** |
| Web :3000 (`next dev --webpack`, taskset-pinned) | daemonized `web` → `/tmp/web.log`, `0.0.0.0:3000` | `GET /` → **307** (auth redirect, expected) |
| Demo substrate | `scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000` → **exit 0** (bank account, approved invoice, **APPROVED credit note**, pagination fodder, F5 return COMPUTED) | — |
| Env files | `apps/backend/.env` (SECRET_KEY rotated from placeholder, `DB_HOST`→socket dir, `REDIS_URL`→TCP+auth :16379, `ALLOWED_HOSTS`/`CORS_ALLOWED_ORIGINS`/`INVITATION_WEB_URL`/`WEBAUTHN_*`→public-IP forms, `DEBUG_TOOLBAR=false`) · `apps/web/.env.local` (`NEXT_PUBLIC_API_URL=http://194.164.64.163:8000`, standalone) | — |
| Repo state on VPS | `git pull` fast-forwarded to `2fb03f39`; working tree dirty **only** with the §6 host-adaptation patches + untracked `.env`/`node_modules`/`.venv` | `git -C ~/ledgersg status` to inspect |

Start/stop summary (all rootless, survive SSH logout; **not** reboot-persistent — see §8):

```bash
# PostgreSQL
~/pgsql/usr/pgsql-17/bin/pg_ctl -D ~/pgdata -l ~/pgdata/server.log start
# Redis (password: ~/.redis_pass)
~/redis/root/usr/bin/redis-server --port 16379 --bind 0.0.0.0 --protected-mode no \
  --requirepass "$(cat ~/.redis_pass)" --daemonize yes --dir ~/redis/data \
  --save '' --appendonly no --pidfile ~/redis/redis.pid --logfile ~/redis/redis.log
# Backends + web: see logs /tmp/backend.log, /tmp/backend-8001.log, /tmp/web.log
# (PIDs in /tmp/daemon-{backend,backend8001,web}.pid)
```

## 3. Host quirks discovered (evidence-backed)

1. **Loopback TCP is dead**: bind succeeds, connect to 127.0.0.1/::1/localhost always `ECONNREFUSED` — even same-process. Public-IP (`194.164.64.163`) hairpin TCP works.
2. **Port 6379 is blocked** by the cage (Redis listening, connects refused); 16379 works.
3. **No `gcc`/`cc`** (only `g++`); Redis builds with `zig cc` sequentially.
4. **64 CPUs visible** → naive worker farms (Next, ruff/rayon) die with `EAGAIN`. `taskset -c 0,1` is the fix.
5. Server load runs **25–35** from other tenants on this shared host throughout.
6. `/tmp` is `noexec` (compiled test binaries can't execute from there).

## 4. Test results

Manifest for this tree (session_412 / P205): pytest 3594 · vitest 1312 (160 files) · e2e 86 · rls_smoke 17/17 · badge 4992.

| Gate | Result | Notes |
|------|--------|-------|
| **pytest (full, taskset-pinned)** | ✅ **3593 passed, 1 skipped** in 358s | Skipped: `test_docker_backend_stack_p110.py::…test_the_live_on_error_stop_fresh_boot_load` — looks for psql at sandbox paths `/home/z/…` or `/usr/bin/psql`. **Clearing it:** re-run with `PGBIN_PSQL=$HOME/pgsql/usr/pgsql-17/bin/psql` (env seam the test itself provides). 3593+1 = 3594 manifest total ✔ |
| pytest first run (unpinned, pre-fix) | 3564 passed / **29 failed** / 1 skipped | All 29 root-caused to host topology (see §5); **re-run of exactly those 29 after fixes: 29 passed** |
| **ruff ×2** | ✅ `ruff check .` clean · mechanical selector clean | (after wrapping the 2 patch lines) |
| **tsc `--noEmit`** | ✅ exit 0 | |
| **eslint** | ✅ exit 0 | |
| **vitest** (1312 expected) | ✅ **1311 passed / 1 failed under Node 26; the 1 failure passes under Node 24 → effectively 1312/1312** | Failure: `api-client-auth.test.ts` P17/FE-L5 — `localStorage` undefined (Node 26's experimental storage global shadows jsdom's). Proven: same file **19/19 under Node v24.24.0** (`~/node24`, downloaded for this check); workstation Node 24.21 also 19/19. First run (during the §7 freeze): 811 passed + 32 worker-fork errors, 21 tests never ran — superseded by the clean rerun (237s) |
| **rls_smoke 17/17** | ✅ **17/17 steps green as `ledgersg_app`** | Repo-root invocation against :8001 |
| **e2e:full 86/86** | ❌ **Not completable on this cage** (see below) — substrate mint + teardown themselves work (runner logs substrate complete, logout 200) | Resume: §9 |
| mobile-nav 17/17 | ❌ same root cause (11/15 of the no-backend CI spec passed in the best run) | Resume: §9 |

**e2e verdict (evidence):** Chromium cannot reliably launch/resize on this CageFS host: `pthread_create: Resource temporarily unavailable (11)` → `browserType.launch: Target page, context or browser has been closed` / worker `SIGABRT`. Observed: headless-shell default config **11 passed / 4 failed** on `mobile-nav-ci.spec.ts` (the 4 failures are exactly the `setViewportSize`-first tests); full-Chrome config **83 launch failures**; SwiftShader/`--single-process`/thread-reduction args did not cure the resize crash; later runs hang under load (host load 25–35 from other tenants; daemons repeatedly killed, restarted, and re-verified — see §7). The app behavior under test is not implicated: the same specs pass on the canonical sandbox (session_412: e2e 86/86), and every non-browser gate here is green. Browsers installed: `chromium-1208` (full) + `chromium_headless_shell-1208` + ffmpeg, under Node 24.

## 5. The 29 first-run failures — root causes (all host-topology, none product)

1. **Lint-gate subprocess tests (4)** — ruff subprocesses panicked creating rayon thread pools (`Resource temporarily unavailable`, 64 CPUs). Fixed by running pytest under `taskset -c 0,1` (affinity inherited) + wrapping our E501 patch lines.
2. **Celery tenant-context / Peppol wiring (11)** — `REDIS_URL=unix://…` breaks Celery's result-backend import (`celery.backends.unix` doesn't exist) and a test asserting `broker_url.startswith("redis://")`. Fixed by §1-decision-4 (TCP Redis).
3. **Live-DB RLS/discovery tests (10)** — raw psycopg DSNs hardcoded `host=127.0.0.1` (loopback dead here). Fixed by pointing those DSNs at the PG socket dir (§6 patch 3).
4. **Beat-task sweep / invoicenow stamp / email-outbox invoice row (4)** — same Celery-backend root cause as (2).

## 6. Host-adaptation patches (VPS copy only — not upstream)

`git -C ~/ledgersg diff` shows exactly these:

1. `apps/backend/config/settings/development.py` — `ALLOWED_HOSTS` env-driven via `_cors_config` (was hardcoded `["localhost","127.0.0.1"]`).
2. `apps/backend/config/settings/testing.py` — cache `LOCATION` reads `TEST_REDIS_URL` env (default unchanged `redis://localhost:6379/1`).
3. Five test files — DSN `host=127.0.0.1` → `host=/home/u413004886/pgrun`:
   `tests/security/test_beat_rls_discovery_p174.py`, `test_mfa_rls_select_policies_p160.py`, `test_lister_default_rung_p177.py`, `test_mfa_rls_write_policies_p147.py`, `tests/gst/test_reminder_rls_p177.py`.
4. `apps/web/playwright.config.ts` — `webServer.url` reads `PLAYWRIGHT_BASE_URL` env (default unchanged `http://localhost:3000`); the hardcoded loopback probe could never reuse the running server on this host. Plus `launchOptions.args` (SwiftShader/ANGLE flags) attempted for the cage GPU-less `setViewportSize` crash (§4 e2e note).

## 6a. VPS cleanup (2026-12-13, operator-requested)

Freed **~940 MB** and removed host confusion; active deployment untouched (health re-verified 200/200/307 after):

- **Deleted:** `~/pgdata2` (43M, stopped prior cluster) + `~/pgrun2`; `~/redis-build`/`redis-build2`/`redis-build3` (249M build trees — kept `~/redis/` binary+data only); `~/zig` (397M) + `zig.tar.xz`; `~/node-v26.15.0-linux-x64` (251M) + `node24.tar.xz`; `client.rpm`/`libs.rpm`/`server.rpm`/`contrib174.rpm`/`debian-binary` (already extracted into `~/pgsql`).
- **Kept (final deployment set):** `~/pgsql` (PG 17.4 binaries incl. contrib), `~/pgdata` (active cluster), `~/pgrun` (socket dir), `~/redis` (server binary, data, log, pidfile), `~/node24` (Node v24.24.0), `~/ledgersg`, `~/tools` (pnpm), `~/.venv` (operator venv), small `pg-*.sh/md` + `extract_rpm.py` notes.
- **`~/bin` re-linked:** `node`/`npm`/`npx`/`corepack` → `~/node24/bin/*` (Node **v24.24.0** / npm 11.21.3); all PG tools (`psql`, `pg_ctl`, `initdb`, …) → `~/pgsql/usr/pgsql-17/bin/*` (were broken symlinks to a nonexistent `usr/lib/postgresql/17/bin` path); bogus `*` symlink removed. Kept: `python`/`python3` (uv CPython 3.13), `uv`/`uvx`, `bun`/`bunx`, `busybox`/`xz`/`unxz`, `pnpm`/`pnpx`.
- **`~/.profile` cleaned:** backup at `~/.profile.bak-20261213`; now a single `PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"` and single `LD_LIBRARY_PATH="$HOME/pgsql/usr/pgsql-17/lib:$HOME/pgsql/usr/lib:…"` (banner + venv activation preserved). Fresh login shell verified: Node v24.24.0 · npm 11.21.3 · psql 17.4 · Python 3.13.18, all via `~/bin`.
- **Reboot persistence:** this host has **no `crontab`/cron/at/systemd binaries** (CageFS `__crontab` alias doesn't work non-interactively), so `@reboot` entries could not be installed. Start commands are in §2; PG died twice during host freezes (fork exhaustion) and was restarted manually each time — budget for manual restart after any host reboot/freeze.

All other deployment artifacts are config/data (`.env` files, DBs, venv, node_modules), not code changes. Recommend upstreaming #1 and #2 as env seams (both are strictly more general than the hardcodes).

## 7. Incident: host became unreachable mid-verification (~07:35 UTC)

After the re-run and full-suite launch succeeded, SSH began failing at the **session-channel** stage: TCP connects, publickey auth succeeds ("Authenticated … using publickey"), then the server immediately closes the channel before any command runs (also for SFTP). HTTP on :8000/:3000/:8001 likewise stopped responding (timeouts) from outside. The host remained in this state for **~50 minutes**, while still accepting TCP+auth on :65002.

Most likely: shared-host resource exhaustion (the box ran at load 25–35 from other tenants the whole session; our pinned test runs add pressure) or a Hostinger-side throttle. **Recovery:** the host came back on its own (error stage changed to "exec request failed", then sessions worked). On recovery: PostgreSQL had died (restarted cleanly, data intact, health back to 200/200); Redis/web/backends were alive; a later duplicate-server episode killed the app daemons again and they were restarted (`scripts/daemonize.py`, health re-verified 200/200/307). All deployed files/DBs persisted throughout; the §9 resume steps were then executed (rls_smoke ✅, skip cleared ✅, vitest rerun ✅).

## 8. Security & production-hardening notes (important)

- **This is the repo's verified *dev* topology**, not a hardened production exposure: `DEBUG` dev settings, `runserver`, `next dev`, dev throwaway keys in `development.py`.
- **Redis TCP :16379 is bound to 0.0.0.0 with `requirepass`** (strong random password in `~/.redis_pass`). It's the only reachable path from the app processes on this host, but treat it as internet-facing: rotate freely, and prefer moving to the Unix-socket topology (Redis already supports it — only Celery's `redis://` expectations pushed us to TCP) when/if loopback or a private interface becomes available.
- **Ports 8000/8001/3000 are bound `0.0.0.0`** because loopback is dead and the public IP is the only working TCP path. Before any real use: put the stack behind the Hostinger/Apache domain proxy (`~/domains/…/public_html` exists) in **production settings** (`config.settings.production`, `DEBUG=false`, real `SECRET_KEY`, `LOG_DIR` writable, Gunicorn + `next build` standalone per `docs/DEPLOYMENT.md` §0/§12), and bind services to loopback/socket behind that proxy.
- **Passkeys/WebAuthn will not work** over plain HTTP public IP (relying-party/origin rules) — `WEBAUTHN_ORIGIN=http://194.164.64.163:3000` is a placeholder; needs HTTPS origin.
- **No reboot persistence**: PG/Redis/daemons were started manually. Add `@reboot` crontab lines (pg_ctl / redis-server / daemonize commands in §2) or a start script if the host reboots.
- `ledgersg_app` role password is the documented dev default `CHANGE_ME_IN_PRODUCTION` (schema bootstrap seam) — rotate for production.

## 9. Resume checklist (run when the host is back)

```bash
ssh -p 65002 u413004886@194.164.64.163   # -i ~/.ssh/id_ed25519-host-jp890 from the workstation
export PATH=$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH
# 0. revive services if needed (pg_ctl status / redis pid / daemon pidfiles in /tmp)
# 1. vitest result:   tail -20 /tmp/vitest.log        (was launched with taskset -c 0,1 npm test)
# 2. clear the 1 pytest skip:
cd ~/ledgersg/apps/backend
PW=$(cat ~/.redis_pass); export TEST_REDIS_URL="redis://:$PW@194.164.64.163:16379/1"
PGBIN_PSQL=$HOME/pgsql/usr/pgsql-17/bin/psql .venv/bin/python -m pytest -q \
  tests/security/test_docker_backend_stack_p110.py::TestSchemaFreshBootOrderingP110::test_the_live_on_error_stop_fresh_boot_load
# 3. rls_smoke (repo-root invocation):
cd ~/ledgersg && apps/backend/.venv/bin/python scripts/rls_smoke.py \
  --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log
# 4. e2e:full (backend :8000 must be the daemonized runserver at /tmp/backend.log — it is):
#    EXPECTED CAGE LIMITATION: Chromium launch/resize dies with pthread_create EAGAIN
#    under host load (see §4). Retry in quieter periods; headless-shell default
#    config (no launchOptions) is the best-known configuration (11/15 mobile-nav-ci).
cd ~/ledgersg/apps/web
E2E_API_URL=http://194.164.64.163:8000 PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 \
  taskset -c 0,1 npm run test:e2e:full
```

## 10. Evidence index

- Schema load: `objects=42`, `policies=141` on both DBs (`/tmp/schema_*.log` on VPS).
- Health: `:8000` → `{"status":"healthy","database":"connected",…}`; `:8001` → 200; web → 307.
- Bootstrap substrate: exit 0, steps 3b/4a/4b/4c/5 OK (`/tmp/bootstrap-substrate.log`).
- pytest full: **3593 passed, 1 skipped** (`/tmp/pytest-full2.log`); targeted re-run of the 29 host-topology failures: **29 passed** (`/tmp/pytest-rerun.log`).
- ruff/tsc/eslint: clean (exit 0).
- Redis: `AUTH +OK / PING +PONG / SELECT +OK` on :16379; `zig cc` build exit 0 (`/tmp/redis-build3.log`).

*Final report. A copy is at `~/codebase_deployment_and_testing_status.md` on the VPS (uploaded via scp after host recovery) and at `codebase_deployment_and_testing_status.md` in the workstation repo checkout. End-state verified **in-box** after final restart: API :8000/:8001 health 200, web :3000 307, PostgreSQL running (socket), Redis PONG on :16379. **External reachability caveat:** curls from the operator workstation to `194.164.64.163:8000/3000` time out while identical in-box curls succeed — Hostinger appears to drop inbound traffic to non-standard ports (SSH :65002 works from outside). Public access therefore requires the Apache domain proxy (`~/domains/…/public_html`, ports 80/443) in front of the services — not configured here (no domain was specified). Note also the cage repeatedly kills daemons under load (§7) — if health checks fail later, restart per §2/§9 commands; all data/config persists on disk.*


---

## Addendum (2026-12-13, follow-up) — Public domain serving WORKING

Supersedes the earlier "public reachability unverified/blocked"
notes. The Hostinger domain
**https://velvety-olivedrab-narwhal-24.hostingersite.com/** now serves
the full LedgerSG stack (frontend + API, same-origin), verified from
outside the VPS.

### How (measured failures first, then the working design)

| Approach | Measured result |
|----------|-----------------|
| `.htaccess` `[P]` proxy rewrite | Degrades to 302 redirect to raw IP:port — unusable |
| PHP proxy over TCP (loopback or public-IP hairpin) | Every connect `ECONNREFUSED` from the PHP context, though shell hairpin works |
| **PHP front-controller proxy over Unix sockets + TCP bridge (deployed)** | Works end-to-end |

- `~/domains/velvety-olivedrab-narwhal-24.hostingersite.com/public_html/.htaccess`
  rewrites non-file requests to `index.php`; the placeholder was
  preserved as `default.php.hostinger-placeholder.bak` (revert path).
- `public_html/index.php` relays over `~/pgrun/api.sock` (→ Django
  :8000) for `/api/*` and `~/pgrun/web.sock` (→ Next :3000) otherwise;
  bridges are `~/unixbridge.py` under daemonize names
  `bridge-web`/`bridge-api`. Proxied responses carry
  `x-ledgerproxy: php-unix-socket`.
- Same-origin envs: `NEXT_PUBLIC_API_URL=https://<domain>` (baked
  into the production build; CSP `connect-src 'self' https://<domain>`),
  backend `ALLOWED_HOSTS`/`CORS_ALLOWED_ORIGINS`/`INVITATION_WEB_URL`/
  `WEBAUTHN_ORIGIN`/`WEBAUTHN_RP_ID` set to the domain.
- Web now runs the **production standalone server**
  (`.next/standalone/server.js`, :3000) instead of `next dev`.
  Cage-specific build form: `CIRCLE_NODE_TOTAL=3 npx next build
  --webpack` (Turbopack build dies in its CSS worker; default
  page-data worker count `os.cpus()-1` spawns EAGAIN).

### Verified externally (workstation → domain)

Root 307 → /dashboard · /login 200 + JS/CSS chunks 200 ·
/api/v1/health/ 200 · login 200 (tokens + Secure/HttpOnly cookies
relayed) · /auth/me/ 200 · cookie refresh 200 · multipart statement
import 201 (imported=1; the probe row was deleted afterwards,
substrate restored).

### Operational notes

- The two bridges are load-bearing (502 if down) and are included
  in the SKILL's A.9 survival restart. If the host kills services,
  restart bridges + PG + Redis + backends + standalone web per
  SKILL §13/A.9 (now A.9 includes bridges).
- Full procedure, sources (bridge + proxy), and pitfalls:
  `ledgersg-hostinger-vps-deployment_SKILL.md` §15 + A.10/A.11.


---

## Addendum 2 (2026-12-13) — Keep-alive watchdog deployed (auto-restart)

**Status: IMPLEMENTED, RUNNING, externally verified.** A detached
watchdog daemon now keeps all LedgerSG services alive in the
background despite this host having no cron/systemd/at/supervisor
and a history of killing daemons under load/freeze (§0.3 of the
SKILL). Full runbook + source: `ledgersg-hostinger-vps-deployment_SKILL.md`
§13 ("Primary survival mechanism") + Appendix A.12.

### Deployed artefacts

| Artefact | Path / name |
|----------|-------------|
| Watchdog source (stdlib-only Python) | `~/ledgersg_watchdog.py` |
| Daemon (via `scripts/daemonize.py watchdog`) | pid `/tmp/daemon-watchdog.pid` |
| Log | `~/logs/watchdog.log` (self-truncates at 10 MB) |
| Heartbeat (rewritten every tick) | `~/watchdog.heartbeat` |
| Single-instance lock | `~/watchdog.lock` (flock) |

### Supervised services + health checks

The four core services, plus backend8001 and the two PHP-proxy
bridges the public domain depends on (7 total). Checks never use
loopback (dead in-cage): PostgreSQL `SELECT 1` over the Unix
socket `~/pgrun`; Redis RESP AUTH+PING on `194.164.64.163:16379`;
both backends `GET /api/v1/health/` = 200 on the public-IP
hairpin; web `GET /` ∈ {200,307,308} on :3000; each bridge probed
with a live HTTP request through its Unix socket.

### Restart policy (method)

- Tick every 15 s; restart a service after **3 consecutive**
  failed checks (~45 s), per-service exponential backoff
  60 s → 300 s cap (resets on first UP).
- **Host-distress guard**: ≥4 simultaneous failures = probable
  host freeze → defer all restarts that tick (no restart storm).
- Stops are pidfile-based, guarded by `/proc/<pid>/cmdline`
  token match (incl. Next's rewritten `next-server` title):
  SIGTERM → 10 s grace → SIGKILL for wedged processes. Starts
  reuse the exact `daemonize.py` commands of the manual
  procedure (SKILL A.9), so watchdog and manual restarts are
  identical. PostgreSQL: `pg_ctl start`, or `-m fast -w restart`
  if running-but-wedged.
- Every check is exception-wrapped; the loop cannot die from one
  bad probe. Manual modes: `--status` (read-only table),
  `--once` (immediate-restart pass; refuses while the daemon
  holds the flock).

### Verification proofs (executed live, 2026-12-13)

1. backend8001 killed (pid 2758363, 12:03:43) → watchdog
   `RESTARTING` 12:04:16 → healthy by +40 s poll, new pid
   3411825 — fully unaided.
2. Web frozen with `SIGSTOP` (pid 3080068, 12:07:45) →
   timeouts → `RESTARTING` 12:08:59 → SIGKILL path →
   relaunched 12:09:09 → healthy ~50 s later, new pid 3495092.
3. Post-test audit: exactly 1 instance of watchdog / web / each
   backend / each bridge / redis / postmaster; `--status` 7/7
   UP (exit 0); external domain root 307, login 200, health 200.

### Operations cheat-sheet

```bash
python3 ~/ledgersg_watchdog.py --status      # UP/DOWN table
tail -f ~/logs/watchdog.log                  # restart decisions
cat ~/watchdog.heartbeat                     # stale = watchdog dead
kill $(cat /tmp/daemon-watchdog.pid)         # stop watchdog only
# restart watchdog (then it converges all services itself):
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
```

### Limit (host-imposed)

Nothing in the cage can revive the watchdog itself (no
scheduler). A host reboot/reset still requires the manual A.9
procedure. Recommended external check: poll the domain and the
heartbeat age from the workstation; if stale, restart the
watchdog (above) — the only manual step remaining.

---

## Addendum 3 (2026-12-13) — Sign-in outage: root cause, watchdog fix, browser-verified

**Symptom (user-reported)**: sign-in at
`https://velvety-olivedrab-narwhal-24.hostingersite.com/login/?redirect=%2Fdashboard%2F`
did not work. The login *page* loaded fine; submitting credentials
failed.

**Root cause (two layers)**:

1. The host killed five services at once — PostgreSQL, Redis,
   backend8000 and bridge-api dead outright, backend8001
   answering HTTP 500 with no database. Every `/api/*` call
   therefore failed (through the domain: `502 Bad Gateway:
   upstream socket unavailable (…/api.sock)`), so sign-in could
   not complete. Web + bridge-web survived.
2. **Watchdog distress-guard deadlock**: the original guard
   deferred *all* restarts whenever ≥4 services were down in a
   tick. With 5 permanently down, every tick deferred again —
   recovery was postponed forever. (Log evidence: repeated
   `host distress suspected — deferring restarts this tick`
   every 15 s until manual intervention.)

**Fixes applied**:

- Manual recovery of PG/Redis/backend8000/bridge-api (SKILL A.9
  commands) — stack 7/7 UP.
- Watchdog distress guard made **bounded**: defer 4 ticks
  (~1 min), then priority recovery — one restart per tick in
  dependency order (postgresql → redis → bridge-api →
  backend8000 → backend8001 → bridge-web → web), respecting
  per-service backoff. Fixed code redeployed
  (`~/ledgersg_watchdog.py`, watchdog restarted, pid 4166232);
  SKILL A.12 source refreshed to match.
- **Mass-kill regression test**: SIGTERM to PG + Redis +
  backend8000 + bridge-api simultaneously → defer ticks →
  PG restarted 12:46:14 → Redis 12:46:29 → normal policy
  restarted backend8000 + bridge-api 12:46:44 → **7/7 UP in
  ~105 s, fully unaided**. The exact incident shape now
  self-heals.

**Browser verification (real Chromium via Playwright,
workstation)**: login page loads, demo credentials
(demo@ledgersg.sg) submit successfully, authenticated dashboard
renders with live data (org, user, overdue-invoice count).
Only benign console noise: favicon 404 and the expected
pre-login `/auth/me/` 401 probe.

**Lesson recorded**: any "defer when everything is broken"
guard needs a bound plus a dependency-ordered escape hatch —
an unbounded deferral is indistinguishable from giving up.
SKILL §13 policy point 4 + log glossary updated accordingly.

---

## Addendum 4 (2026-12-13) — Second outage: watchdog killed too; guard + local cron poller added

**Recurrence**: at ~13:43 UTC the host mass-killed PG, Redis,
backend8000 and bridge-api *and the watchdog itself* (heartbeat
stale from 13:43:54; last watchdog log line 13:43:09). API
returned 502 via the domain until manual recovery — the
distress-guard fix (Addendum 3) could not help a dead watchdog.
Also observed: PG `FATAL: remaining connection slots are
reserved for roles with the SUPERUSER attribute` at 12:55 and
13:42:54 (the backend8001 500-flap times) — `max_connections=50`
was undersized for two Django runservers; raised to **100**
(`ALTER SYSTEM` + restart; ~14 connections typical, spikes at
exhaustion moments).

**In-cage hardening added**:

- **Guard process** (`ledgersg_watchdog.py --guard`, daemonized
  as `watchdog-guard`, log `~/logs/watchdog-guard.log`): watches
  heartbeat age; >75s stale → respawns the watchdog. Proven:
  killed watchdog → guard revived it in ~100s (new pid).
- **`.profile` ensure** (backup `~/.profile.bak-20261213-watchdog`):
  on SSH login, if heartbeat >120s old and no watchdog process,
  respawns watchdog+guard. Proven via the cron poller's tier-1
  `bash -lc true` (below).
- PHP-side revival ruled out by measurement: LiteSpeed handler
  `disable_functions` includes exec/shell_exec/popen/proc_open.

**External layer — workstation cron poller (user `pete`)**:

- Script `/home/pete/bin/ledgersg-vps-poll.py`; crontab
  `*/2 * * * * /usr/bin/python3 /home/pete/bin/ledgersg-vps-poll.py`;
  cron daemon enabled + active (systemd); log
  `~/.local/state/ledgersg-poller/poller.log`.
- Every 2 min: independent domain-health probe + SSH status/
  heartbeat. Tiers: all-UP log; DOWN+fresh-heartbeat WARN only
  (watchdog owns recovery); stale heartbeat (>120s) → tier-1
  login-profile ensure → tier-2 direct daemonize spawn;
  SSH-unreachable → ALERT log.
- Testing caught and fixed an ordering bug (all-UP early return
  skipped the staleness check, missing dead-watchdog/healthy-
  services). After fix: killed watchdog+guard, waited stale
  (163s), poller revived both via tier 1 (pids 1495080/1494977).
  Cron firing proven unattended (systemd journal CMD line +
  poll log on the next even-minute boundary).

**Current state**: 7/7 services UP (`--status` exit 0), domain
health 200, three independent revival layers under the manual
A.9 fallback: watchdog → guard → workstation cron poller.
SKILL §13 (limits + external-poller subsection) and A.12
(full current watchdog source incl. `--guard`) updated to match.

---

## Addendum 5 (2026-12-14) — Post-reboot verification; monitor relocated to project docs + /etc/cron.d

Both hosts rebooted overnight. Verified state afterwards:

**VPS (cage restart ~21:30 UTC 2026-12-13)**: self-recovered
without manual start commands — watchdog/guard start lines at
21:29:37, services back in dependency order (PG socket 21:30,
bridges/backends 21:31). All 7 services UP on inspection:
pidfile-verified alive processes for PG, Redis, backend8000,
backend8001, web standalone, both bridges, watchdog + guard;
in-box health 200/200/307; heartbeat fresh, all-up. This is the
§13 layering working as designed after a real restart.

**Defect found + fixed**: watchdog/guard pidfiles pointed at
dead PIDs — `daemonize.py` writes the pidfile pre-exec, so a
later flock-refused respawn attempt clobbered it. The watchdog
now rewrites its own pidfile *after* acquiring the flock
(guard likewise); redeployed and restarted: pidfile == actual
PID for both. (Service pidfiles were unaffected — only
flock-refused respawns clobber.) A.12 embed refreshed.

**Local monitor relocated (per operator instruction)**:

- Canonical script now **`/home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py`**
  (filled from the operator's template; shebang + install docs
  updated). Nothing cron-driven lives in `/tmp` (the reboot
  wiped `/tmp/opencode` staging copies — watchdog source was
  recovered from the SKILL A.12 embed, which is why the embed
  is kept byte-identical).
- Job installed **via sudo** in **`/etc/cron.d/pete-jobs`**
  (root 644): `*/2 * * * * pete /opt/venv/bin/python3
  /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py`.
  User `pete` crontab empty (spool did not survive reboot;
  no duplicates). Cron daemon active + enabled across reboot.
  Old `~/bin/ledgersg-vps-poll.py` retired.
- **Proven firing unattended**: journal `CRON (pete) CMD
  (/opt/venv/bin/python3 …/hostinger-vps-watchdog-monitor.py)`
  at 06:20:01 and 06:22:01 local, each with an all-UP poll log
  line (heartbeat age 2–3 s).

**Current state**: VPS 7/7 UP (watchdog `--status` exit 0),
domain healthy, three revival layers intact (watchdog → guard →
workstation cron.d poller), docs synced (hash-verified).

---

## Addendum 6 (2026-12-14) — Throwaway Viewer RBAC verification (live, public domain)

**Method**: per `API_CLI_Usage_Guide.md` (P87 invite/accept lines 521-567,
P88 roles, P196 register, P197 verified-email gate). Admin (demo Owner)
invited a throwaway user as the system **Viewer** role (live flags:
every write `can_*` False, `can_view_reports` True,
`can_view_contact_pii` False); 81 recorded probes + 3 supplementary
checks, all over `https://velvety-olivedrab-narwhal-24.hostingersite.com`;
every write payload otherwise-valid (admin control: contact create
201 / deactivate, proving payload validity); destructive verbs used
random-UUID targets or same-value PATCHes. User deleted afterwards
(revoke 204 -> ORM delete; login then 401; members + substrate counts
byte-identical to baseline: 12 docs / 0 payments / 65 accounts /
1 contact / 1 bank account / 12 journal entries; 1 soft-deactivated
control-contact row remains DB-side, filtered from all lists).

**Result — no write bypass found.** All 38 Viewer write probes
**403**: org/settings/policy, account + tax-code CRUD, contact
create/patch/delete, document create/approve/void/send/
send-invoicenow/add-line/delete-line, MANUAL journal create, bank
account create, payment receive (+make shape)/void/allocate,
reconcile/unreconcile, statement import, GST return
create/file/review/recompute, fiscal open/close, peppol settings
PATCH (supplementary correct-verb check), PDPA breach-log create,
member invite/unlock/**self role-change to Owner**/self-delete.
Reads: all data reads 200 incl. PDF; contact email PII masked for
Viewer (`billing@...` -> `b***@...`, admin unmasked); audit-log +
export + subject-access 403 by design (`can_manage_org` /
`can_export_data`); GST returns list 403 (`CanFileGST` class gates
GET too); pre-accept pending member 403 on org routes; revocation
effective on the very next call (no cache window).

**Lifecycle gates proven live**: P197 unverified login = state-blind
401 `invalid_credentials` (correct password, counter untouched);
register 201 calm -> verify -> login 200 -> invite 201 pending ->
accept 200 -> org access 200 -> revoke 204 -> 403 -> user deleted
-> login 401.

**Minor gaps (all fail-closed / cosmetic — no privilege bug):**
1. Four different 403 body shapes by endpoint family (DRF
   `{"detail": ...}` vs typed `unauthorized_org_access` vs members'
   `permission_denied` vs banking's plain-string `{"error": "..."}`).
2. `GET fiscal-years/` 403 for Viewer (class-level
   `CanCreateJournals`, organisations.py:297) while
   `GET fiscal-periods/` is 200 — sibling read-posture inconsistency.
3. GST returns list/detail reads denied to Viewer despite
   read-only posture (dashboard `gst_payable` reads fine).
4. Two identical global (`org=NULL`) system **Owner** roles on this
   substrate (seeded 11 min apart; PG `UNIQUE(org,name)` cannot
   dedupe NULL-org rows) — duplicate dropdown rows, identical flags.
5. Contact DELETE answers 200 soft-deactivate vs 204 elsewhere;
   P196 guide example predates the P197 gate (register-then-login
   now needs the verification click first — the harness tripped on
   exactly this).
6. Phone/fax PII masking not live-verifiable here (canonical contact
   phone/fax are empty; email masking proven; phone path is the
   same masking seam, covered upstream by unit tests).

---

## Addendum 7 (2026-12-14) — Refresh/redeploy to P214 (f6cf0da4): ladder-upgraded DBs, Django 6.0.11, full battery green

**Trigger**: operator `git pull`ed the latest `nordeim/ledgersg` on the
VPS (HEAD `f6cf0da4`, P214; deployed was `2fb03f39`/P205-era) with the
host-adaptation patches backed up first (4 DSN test files as `.bak`).

**Refresh executed**:
- Backups: `pg_dump -Fc` both DBs to
  `~/backups/pre-refresh-20261214T084338/` (verified `pg_restore -l`).
- DSN merge: upstream had touched only version-pin assertions in the 4
  `.bak` files — merged by applying the socket-DSN line onto HEAD
  versions (`.bak` copies retained). `git status` = exactly the 8
  known host-adaptation files modified, minimal diffs.
- Database (§13 ladder, never full-reload over live data): rungs
  v1.2.62 (resolver function), v1.2.63 (operator-unlock audit word —
  CHECK + `append_event` whitelist), v1.2.65 (email-outbox kinds)
  applied idempotently to BOTH DBs from blocks extracted out of
  `database_schema.sql`; v1.2.64 is seed-only (nothing to apply).
  Markers all present post-apply; census unchanged (dev 42/141, test
  44/141 incl. pre-existing `core.auth_group*` framework tables).
  Demo-org substrate preserved by construction (12 docs); the DB also
  holds pre-existing scratch residue (2 extra same-named demo orgs +
  an RLS-smoke org from earlier verification runs).
- Deps: `pip install -e .[dev]` -> **Django 6.0.11** (closes the
  P212 seven-CVE floor); `manage.py check` clean (1 known ratelimit
  warning). `npm install` no-op (lockfile unchanged), audit 0/0.
- Web: standalone rebuilt (`next build --webpack`, static copied);
  backends + web restarted via `daemonize.py`; watchdog/guard
  clean-restarted (pidfiles == actual PIDs); PG/Redis/bridges kept
  running throughout (ladder applied live).

**Test battery (this tree, on the cage)**: ruff x2 0 · tsc 0 ·
eslint 0 · **pytest 3764/3764, 0 skipped** (383s, single-process
taskset + `TEST_REDIS_URL` + p110 skip-clear envs in one pass;
corpus/Django-floor/P210 gates inside) · **rls_smoke 17/17** as
`ledgersg_app` vs :8001 · **vitest 1314/1314** (160 files, Node
v24.24.0) · e2e mobile-nav-ci timeboxed: 11 passed / 4 failed — the
identical cage `pthread_create (11)` signature as the original
deployment (environment-blocked, not app-red; same specs 86/86 on
the canonical sandbox per upstream P214).

**External URL verification (public domain)**: root 307, login 200,
health 200, unauthenticated `/api/v1/organisations/` 401. Plus the
Viewer spot-check of the P210 fixes for Addendum 6's findings —
all PASS live: fiscal-years GET 200 (X-2), GST returns GET 200
(X-3), banking write 403 now typed `permission_denied` envelope
(X-1), contact DELETE bodyless 204 (X-6), audit-log still 403,
contact PII still masked; throwaway user revoked + deleted,
members/substrate counts restored. (Addendum 6's duplicate-Owner
note corrected on direct DB evidence: 1 global Owner + per-org
Owners is the by-design pair; the global seed count is 1.)

**Current state**: VPS on `f6cf0da4` / schema v1.2.65 / Django
6.0.11; watchdog `--status` 7/7 UP; domain healthy; three revival
layers intact. Docs synced (hash-verified).

---

## Addendum 8 (2026-12-14) — Docs refresh (SKILL + this report) and upstream merge-request evaluation

**SKILL updated** (`docs/ledgersg-hostinger-vps-deployment_SKILL.md`,
the gate-pinned copy): provenance line now records the P214 refresh;
end-state census/web-form lines corrected (dev 42/141 with the test
DB's +2 framework tables; web is the production standalone behind
the PHP proxy, not the dev server); §8 carries the upstream-merge
pointer; §11.1 records the identical e2e cage signature re-measured
at P214; §14 gains lessons 24-28 (ladder COMMENT-extraction
semicolon trap, wholesale `.bak` restore anti-pattern, the residual
watchdog-pidfile clobber race, substrate counting by org id not
name, test-DB census 44≠42 explained); new **Appendix A.13**
codifies the refresh procedure (backup -> diff-merge -> marker
probes -> ladder -> rebuild/restart -> battery -> external/RBAC
spot-check). All four P213 gate-pinned rows verified intact after
the edits (framework pin set, end-state figures, §11 manifest row,
p110 arithmetic) — including the discipline that the SKILL must
never carry a second version number for the framework anywhere in
prose, or the pin gate fails.

**Host-adaptation merge evaluation** — full analysis in the new
`docs/changes_merge_request_with_justifications.md` (CR-1..CR-4,
with before/after snippets and per-change safety proofs):

- CR-4 (Playwright `webServer.url` env) and CR-2 (`TEST_REDIS_URL`):
  **merge as-is** — defaults byte-identical when env unset.
- CR-1 (`ALLOWED_HOSTS` in development.py): **merge in the base
  profile's own `Csv()` idiom** (the VPS manual-split form is
  equivalent but non-idiomatic beside base.py:97).
- CR-3 (five DSN test files): **do NOT merge the literal socket
  path** — it breaks every non-CageFS host. Merge instead as a
  `TEST_PG_HOST` env seam (concatenation form; byte-identical DSN
  when unset), which the VPS then uses with the socket directory.
- Explicitly not proposed: site `.env` values, the watchdog /
  socket-bridge / PHP-proxy host artifacts (live outside the repo
  tree by design), and the `.bak` patch copies.

**Current state**: VPS on `f6cf0da4` / schema v1.2.65 (Addendum 7);
7/7 UP; docs synced local <-> VPS (hash-verified); the CR document
is the pending upstream decision — no VPS-side change until merged
upstream, at which point the VPS patches should be dropped in its
favour (CR-3's seam keeps the socket working via env).

---

## Addendum 9 (2026-12-14) — CR-1…CR-4 MERGED UPSTREAM at P215

The change request
(`docs/changes_merge_request_with_justifications.md`) landed upstream
in session 430 / wave P215, in exactly the four forms the request
proposed:

- **CR-4** — `apps/web/playwright.config.ts`'s `webServer.url` reads
  `process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000"`
  (the `baseURL` line's own expression).
- **CR-2** — `config/settings/testing.py`'s cache `LOCATION` reads
  `os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/1")` —
  the same file's own P62/BE-C1 DB_NAME doctrine for test-scoped
  knobs (a deliberate strengthening over the CR document's literal
  `config()` form: decouple measurably resolves an EMPTY `.env` row
  to `''` instead of the default, so the canonical
  `.env.example`→`.env` copy flow would retarget the suite's cache —
  the P62 trap class; invocation envs are honoured identically).
- **CR-1** — `config/settings/development.py`'s `ALLOWED_HOSTS`
  reads `_cors_config("ALLOWED_HOSTS", default="localhost,127.0.0.1",
  cast=Csv())` (the base profile's exact `base.py:97` idiom, the P96
  default posture preserved).
- **CR-3** — the five live-DB DSN files read
  `os.environ.get("TEST_PG_HOST", "127.0.0.1")` via the
  concatenation form (all 9 sites; the `{db}` placeholder and the
  literal 5432 port untouched); the literal VPS socket path merged
  NOWHERE (the standing never-merge guard row pins that).

The standing gate
`apps/backend/tests/security/test_host_adaptation_env_seams_p215.py`
(13 rows) pins every seam to the default-parity contract (env unset →
byte-identical values, the controls) plus the env-honour proofs
(the CR-1/CR-2 subprocess rows). The live-socket mode was re-proven
against the canonical sandbox's own PG socket directory
(`TEST_PG_HOST=<socket-dir>` → the p147 suite connects over the
Unix socket, 4/4) — the exact mode this VPS runs.

**VPS follow-through (per the CR document's own section):** at the
VPS's next refresh, `git pull` brings the seams; the VPS then drops
its in-tree patches and instead exports, in its test/service
invocations only: `TEST_REDIS_URL`, `TEST_PG_HOST=/home/u413004886/pgrun`,
`PLAYWRIGHT_BASE_URL` (the domain URL), with `ALLOWED_HOSTS` already
in the VPS `.env` (CR-1 makes it effective in the dev profile with
no code change there). `git status` on the VPS then returns to clean
— the cage's quirks become environment, not code.

---

## Addendum 10 (2026-12-14) — P215 refresh executed on the VPS; merged-gate control follow-up; tidy

**Refresh executed.** The VPS tree moved `f6cf0da4` -> `8a6b368b`
(user pull): P215 (`18c238b8`, the CR-1…CR-4 upstream merge) +
the session-log and backup-txt commits. The 8 in-tree patches
were retired by `mv` to `.bak` before the pull
(`docs/host_adaptation_changes_backup.txt`, committed upstream
as `8a6b368b`); the pull restored the upstream seam forms. A
file-by-file diff audit of every `.bak` against the pulled tree
showed seam lines/comments only — nothing VPS-only was lost.
P215 carries no schema rung (v1.2.65 holds, census 42/141), no
dependency change and no web app-code change
(`playwright.config.ts` is test-only), so no ladder, reinstall
or web rebuild was needed; both backends were restarted to load
the new settings code. `TEST_REDIS_URL` / `TEST_PG_HOST` are now
exported in test invocations only; `ALLOWED_HOSTS` flows from
the VPS `.env` through CR-1.

**Outage found and fixed during verification.** The watchdog,
guard, both socket bridges and web were dead (domain 502): a
~10:01 mass-kill had taken the watchdog itself mid-recovery —
after Redis + backends, before the bridge/web priority steps
(SKILL lesson 31). Recovery: the `~/.profile` ensure respawned
the watchdog on the next SSH login; a clean anchored restart of
the watchdog+guard pair left pidfile == actual PID (lesson 26's
flock race reproduced and closed again); backends restarted onto
the P215 tree. A second mass-kill at ~11:02 (PG + Redis +
backends down) was priority-recovered by the watchdog unaided.

**Battery at P215 on the VPS.** Full suite with the documented
exports: 3775 passed / 2 failed / 0 skipped / 0 errors. The 2
failures are the merged P215 gate's own parity controls, each
proven host-sensitive in isolation (the CR-2 control read the
running session, inheriting the exported `TEST_REDIS_URL` —
passes with the var unset; the CR-1 control popped the env
while decouple still resolved the VPS `.env` — its search walks
from the settings module, never cwd). The seams themselves are
proven at full-suite scale: all five DSN suites ran over the
Unix socket via `TEST_PG_HOST`, the cache over authenticated
TCP via `TEST_REDIS_URL`, and the restarted backends serve the
domain on the new `Csv()` code. An interrupted first run (PG
killed at 11:02) also left one committed APPROVED past-due
document in the test DB, shifting every overdue-sweep count by
one until the stray row was deleted (SKILL lesson 29).
ruff/tsc/eslint clean; vitest not re-run (no web app-code
change).

**Gate follow-up applied locally** (uncommitted, pending the
user's commit/push): the two controls in
`test_host_adaptation_env_seams_p215.py` re-scoped — CR-2
measured in a scrubbed-env subprocess, CR-1 expecting the host
chain's resolution (SKILL lesson 30). Preview-verified on this
VPS under the documented invocation: gate 13/13, ruff clean;
the VPS repo copy was then restored pristine, so the fix lands
here via the next pull. Row count unchanged (13); no manifest
or figure change.

**Tidy.** The 8 `.bak` files and the stray root-level txt copy
were deleted after the diff audit; `git status` on the VPS is
clean at `8a6b368b`. SKILL updated in step (§8 MERGED pointer,
§11 invocation note, lessons 29–31, Appendix A.14) with all
gate-pinned rows verified intact.

**Current state:** 7/7 UP; domain root 307 / login 200 / health
200 / unauthenticated 401. Pending: commit + push of the gate
follow-up, then one more VPS pull to land it (after which the
documented invocation runs the full suite green in-box).

---

## Addendum 11 (2026-12-14) — Workstation poller hardened (stale-tier widening, anchored tier-2, streak escalation)

The cron poller (`docs/hostinger-vps-watchdog-monitor.py`, every
2 min via `/etc/cron.d/pete-jobs`) already revived a dead
watchdog/guard pair via tier-1 four times on 2026-12-14 (hourly
deaths in the small hours). The 18:52 all-died event exposed
two precise gaps, now closed:

- **Guard-dead blind window.** At 18:52 the poller saw 3 services
  down with heartbeat 74s and watchdog/guard processes gone,
  but the >120s stale threshold meant observe-only; recovery
  came from an operator SSH login seconds before the poller's
  next tick would have fired. Stale is now also declared at
  heartbeat >75s with services DOWN — past the guard's own
  revival deadline, the guard must be dead too.
- **Tier-2 pidfile race.** Tier-2 spawned both daemons
  unconditionally; a spawn losing the flock race leaves its
  pre-exec pidfile write clobbering the live daemon's pidfile
  with a dead PID (SKILL lesson 26). Tier-2 now rechecks
  anchored exact-cmdline counts and spawns only proven-absent
  daemons (anchored-kill first when present-but-stale), then
  verifies pidfiles against the anchored actual PIDs and
  rewrites mismatches. The probe's process count is likewise
  anchored — the old unanchored `pgrep` self-matched the probe
  itself and read 4 at rest; the real counts read watchdog 1 /
  guard 1 (verified live).
- **Wedged-watchdog escalation.** DOWN across ≥4 consecutive
  polls (~8 min — beyond the watchdog's distress + backoff
  worst case) with a young heartbeat now escalates to an
  anchored watchdog restart (10-min cooldown; streak persisted
  in `~/.local/state/ledgersg-poller/down_streak.json`).

Live-verified post-change: healthy cron ticks in the new format
(rc=0, streak state initializing). The anchored tier-2 and
streak-escalation paths are not yet live-fired — tier-1's four
same-day recoveries stand as the revival proof, and the first
real tier-2 firing should be read in the poll log when it
happens. SKILL §5's poller subsection updated in step (pinned
rows verified intact).

**Current state:** unchanged from Addendum 10 (7/7 UP, external
healthy, VPS tree clean at `64300919`). The poller hardening is
workstation-local (already effective via the cron entry) plus
the in-repo script change, pending commit.

---

## Addendum 12 (2026-12-15) — Refresh to P222 executed (rungs v1.2.66 + v1.2.67); battery green; one extraction bug caught and repaired

**Refresh executed.** VPS tree `64300919` -> `8610a37f` (user
pull; P216–P222). Delta classes: no dependency change, no web
source change, backend code changes (core/invoicing/gst/journal)
plus schema rungs v1.2.66 (P220 resolver GUC-binding FUNCTION +
EXECUTE pair) and v1.2.67 (P221 IGDS evidence triple + NOT VALID
CHECK + append_event whitelist + vocabulary widening; P222 is
file-internal comma fixes, no rung). Backups:
`~/backups/pre-refresh-20261215T110129/` (both DBs, `pg_restore
-l` verified). Rungs applied to BOTH databases; the census held
(dev 42/141, test 44/141).

**Extraction incident (caught by the battery, repaired same
session).** The first rung-67 apply aborted mid-script: the
COMMENT extractor terminated on `';` inside a `$doc$`-quoted
comment and swallowed the following DO block, so columns +
CHECK + append_event landed but the vocabulary re-derive never
ran — and a regex token-count probe false-verified it (ANY/
ARRAY tokens inflated the count). The 12 resulting failures
were all IGDS-emission / vocab-census tests cascading from the
missing words. The remainder (function + correctly terminated
comment + vocabulary) applied in a fix pass and re-proved by
quoted-literal membership (the P222 gate's method): subset
35/35 green. SKILL lesson 32 records the class.

**Battery.** ruff x2 0, tsc 0, eslint 0. pytest: two runs were
interrupted by cage mass-kills (Redis/PG deaths mid-run ->
cascade errors; test-DB strays from the killed runs deleted
per lesson 29, payment_allocation FK order included); one run
read 3852 passed / 1 failed (the p186 partial-failure row —
passes isolated 12/12, a transient interaction with
accumulated state, gone on the next run). Final clean run:
**3853 passed / 0 failed / 0 skipped**. rls_smoke 17/17.
vitest 1314/1314 (160 files). e2e mobile-nav-ci timeboxed:
11 passed / 4 failed — the identical cage signature as
P205/P214 (environment-blocked, not app-red; web source
untouched this delta).

**Restart + external.** Backends restarted onto P222 code
(`manage.py check` clean); 7/7 UP after convergence. External
through the domain: root 307, login 200, health 200,
unauthenticated 401; demo login 200; org list 200 (canonical
demo org); settings GET 200 carrying the new P221 surface
(igds_verification 'declared', evidence triple present) — the
new code path proven live end to end.

**Current state:** VPS clean at `8610a37f`; home doc copies
refreshed from the pulled tree. Local pending (uncommitted):
this addendum + SKILL lesson 32. The next refresh needs no new
procedure — A.13/A.14 as written, with lesson 32's extraction
discipline.

---

## Addendum 13 (2026-12-16) — P235 wipe-and-redeploy executed (fresh v1.2.76 load, both DBs); battery green with one documented host patch

**Purge first (as ordered).** The two pre-refresh backup dirs
(`~/backups/pre-refresh-20261214T084338`, `...20261215T110129`)
and the home-root rung extracts (`rung66.sql`, `rung67.sql`,
`rung67_fix.sql`) were deleted before anything else. One fresh
pre-wipe dump pair was then taken as the rollback point:
`~/backups/pre-wipe-20261216T210413/` (TOC-verified 961/982
lines) — purgeable once this addendum is accepted. Caches
(`~/.cache`, `~/.npm`) were left intact: they hold the Playwright
browsers and package caches a reinstall would have to re-fetch.

**Wipe + fresh load (operator-ordered; supersedes the A.13
ladder for this instance).** The P222 -> P235 delta spans nine
schema rungs (v1.2.68-v1.2.76) with rung scripts for only six;
the operator ordered a wipe, and the demo substrate is
recreatable by bootstrap, so: watchdog/guard/backends/web/
bridges stopped anchored, both databases dropped and recreated,
`database_schema.sql` (v1.2.76) loaded fresh into both
(census 42/141 each, rc=0), `manage.py migrate` laid the
framework tables — in `core` under the backend's core-first
search_path (test census overshot to 56). The intruders were
moved to `public` (`SET SCHEMA` / core-copy drop where migrate
had made a public twin), keeping only the `auth_group` pair in
`core` on the test DB: censuses restored exactly (dev 42/141,
test 44/141), the one CASCADE-dropped FK
(`auth_group_permissions -> permission`) re-added. No deps
reinstall (pyproject/package.json unchanged across the delta);
no web rebuild (web `src/` untouched since P222 — the running
standalone build restarted onto the same code).

**Services + substrate.** Watchdog first (clean pair restart,
pidfile == actual), converged 7/7 unaided; guard restored via
its daemonize line. Bootstrap minted a fresh canonical demo
org (`8dc6239a-...` — the pre-wipe id is gone; discover by
list). `reset_substrate.py` printed **RESET OK** (12 documents,
0 payments, aged 1417.00, probe set 0, audit orphans 0).

**Battery.** ruff x3 trees clean, tsc 0, eslint 0. First pytest
run: 4110 passed / 7 failed — the seven P224/P226/P227
journal-seal probe tests hardcode `host=localhost` DSNs (4
sites; dead loopback in the cage). A VPS-local sed to the
socket dir (`host=/home/u413004886/pgrun`) made the 7/7 pass
and the full re-run read **4117 passed / 0 failed / 0 skipped**;
the three files were then restored (`git checkout`) — the tree
is clean at `aafd0774`. The permanent fix is a CR-5 candidate:
thread `TEST_PG_HOST` (the CR-3 seam) through those DSNs.
rls_smoke 17/17. vitest 1314/1314 (160 files). e2e
mobile-nav-ci timeboxed: 11 passed / 4 failed — the identical
cage `pthread_create` signature as P205/P214/P222
(environment-blocked; web source untouched).

**External.** Root 307, login page 200, health 200,
unauthenticated 401; demo login 200; org list shows the new
canonical org; settings GET 200 (`igds_verification: "none"` —
the P223 semantics on an unapproved org, evidence keys
present); GST returns list 200 (the bootstrap F5, COMPUTED).
The workstation poller ticked healthy throughout on the new
stack (`watchdog_procs=1 guard_procs=1`).

**Current state:** VPS clean at `aafd0774` (P235), 7/7 UP.
Local pending (uncommitted): this addendum + SKILL lesson 33.
SKILL lesson 33 records the instance's traps (framework-table
placement, the self-matching pgrep, the localhost DSNs, the
fresh demo-org id) for the next refresh.

---

## Addendum 14 (2026-12-17) — P242 wipe-and-redeploy executed (fresh v1.2.81 load, census 45/150); battery green

**Purge first (as ordered).** `~/backups/pre-wipe-20261216T210413`
deleted; one fresh pre-wipe dump pair taken as rollback
(`~/backups/pre-wipe-20261217T174232/`, TOC-verified 999/1000
lines) — purgeable on acceptance. Caches left intact (same
reasoning as Addendum 13).

**Wipe + fresh load.** VPS tree at `b6a59f9e` (the local-only
`8de90f8a` mirror refresh on top is docs-only). Services
stopped anchored (bracket-safe pgrep), both DBs dropped/
recreated, `database_schema.sql` v1.2.81 loaded fresh (rc=0 —
the P242 dependency-order fix holds on a true fresh boot),
census 45/150 on both. `manage.py migrate` on both DBs +
framework placement fix (test keeps the auth pair in `core`):
**dev 45/150, test 47/150**, the CASCADE-dropped
`auth_group_permissions -> permission` FK re-added on test.
Redis flushed (both DBs, via the venv client — no redis-cli
binary exists in the built tree). No Python deps reinstall
(pyproject unchanged). **Web rebuilt this instance** — the
delta touched `apps/web/src` (the login page; vitest 1314 ->
1316): `rm -rf .next/standalone`, `CIRCLE_NODE_TOTAL=3 npx
next build --webpack` under taskset (rc=0), static copied in.

**Services + substrate.** Watchdog converged 7/7 unaided;
guard restored, pidfile == actual. Bootstrap minted demo org
`7c3b9a7b-...`; `reset_substrate.py` printed **RESET OK**
(canonical 12, aged 1417.00, probe set 0).

**Battery.** ruff x3 clean, tsc 0, eslint 0. pytest first run
4285/7 — the seven P236 journal-invariant probes still carried
literal `host=localhost` DSNs (the file lives at
`tests/security/test_journal_db_invariants_p236.py`; the
first sed aimed at `tests/invariants/` and silently no-oped).
Correctly patched (4 files, 5 sites), subset 11/11, full
re-run **4292 passed / 0 failed / 0 skipped**; tree restored
clean. rls_smoke 17/17. vitest 1316/1316 (161 files). e2e
mobile-nav-ci timeboxed: 11/4 — the unchanged cage signature.

**External.** Root 307, login 200, health 200, unauth 401;
demo login 200; org list shows `7c3b9a7b`; settings GET 200;
**filing-break-glass GET 200 `record_status: NONE`** (the
P241 surface live); **uen-claim GET 200 `PENDING`** (the P240
surface live — the bootstrap org creation claimed its
reservation); GST returns 200. Poller healthy throughout.

**Current state:** VPS clean at `b6a59f9e` (P242), 7/7 UP.
Local pending (uncommitted): this addendum + SKILL lesson 34.
The CR-5 candidate (TEST_PG_HOST seam through the five
localhost DSN sites) remains the one open upstream item from
the P235 instance — now spanning four files.

---

## Addendum 15 (2026-12-18) — P255 wipe-and-redeploy executed (fresh v1.2.87 load, census 48/157); battery green after a two-class host patch + ledger stamp

**Purge first (as ordered).** `~/backups/pre-wipe-20261217T174232`
deleted; fresh pre-wipe dump pair taken
(`~/backups/pre-wipe-20261218T210827/`, TOC-verified 1072/1073)
— purgeable on acceptance.

**Wipe + fresh load.** VPS at `d7f7a25d` (P255). Anchored stop,
both DBs dropped/recreated, v1.2.87 loaded fresh (rc=0, zero
ERROR lines), census 48/157 both. Migrate both + framework
placement: **dev 48/157, test 50/157**, FK re-added. **Ledger
stamp (new wipe step):** `scripts/_stamp_schema_rung.py
--applied-by wipe-fresh-load` stamped v1.2.87's live hash into
both DBs — the P244 a3 gate demands an apply-path row the
fresh-boot sentinel cannot satisfy, and the stamp is true
(the file WAS installed by this wipe). Web rebuilt (26 `src/`
files changed; build rc=0, static copied). Redis flushed.

**Services + substrate.** Watchdog converged 7/7; guard
restored (pidfile == actual); bootstrap minted demo org
`9e551477-...`; **RESET OK** (canonical 12, aged 1417.00).

**Battery.** ruff x3 clean, tsc 0, eslint 0. pytest run 1:
4427/7 — the P244/P245 probes exec a hardcoded sandbox psql
path and `127.0.0.1` hosts (the localhost class's second
spelling). Run 2 (stamp applied, P244/P245 patched, but run
1's journal patches restored): 4420/14 — the patch set must
be applied WHOLE in one pass. Run 3 (all six files patched):
**4434 passed / 0 failed / 0 skipped**; tree restored clean.
The p215 seam gate's `host=127.0.0.1` assertion data was
deliberately excluded from the sed (tree-wide patching breaks
it; it passed untouched). rls_smoke 17/17. vitest 1343/1343
(165 files). e2e mobile-nav-ci: 11/4, the unchanged cage
signature.

**External.** Root 307, login 200, health 200, unauth 401;
demo login 200; org list shows `9e551477`; settings 200;
filing-break-glass `NONE`, uen-claim `PENDING`, GST returns
200. Poller healthy throughout.

**Current state:** VPS clean at `d7f7a25d` (P255), 7/7 UP.
Local pending (uncommitted): this addendum + SKILL lesson 35.
Open upstream candidate unchanged: CR-5 (env seams) — now
covering the localhost DSNs, the sandbox psql path, and the
`127.0.0.1` subprocess hosts in one seam family.

---

## Addendum 16 (2026-12-21) — P284 wipe-and-redeploy executed (fresh v1.2.96 load, census 48/157); battery green after PGHOST + ripgrep env completion, one upstream test defect patched VPS-locally

**Purge first (as ordered).** `~/backups/pre-wipe-20261218T210827`
deleted; fresh pre-wipe dump pair taken
(`~/backups/pre-wipe-20261221T111104/`, TOC-verified 1134/1135)
— purgeable on acceptance.

**Wipe + fresh load.** VPS pulled to `85a9340a` (P284 +
z-sandbox mirror commits). Delta from P255 was the full class:
schema v1.2.87 → v1.2.96, 29 `apps/web/src` files,
`pyproject.toml` + `package-lock.json` changed. Anchored stop
(watchdog first, bracket form), both DBs dropped/recreated,
v1.2.96 loaded fresh (rc=0, zero ERROR lines), census 48/157
both. Migrate both + framework placement: **dev 48/157
(all framework tables in `public`), test 50/157**
(`core.auth_group` + `core.auth_group_permissions` kept), the
permission FK re-added on BOTH DBs against
`public.auth_permission` (dev: pair moved core→public first).
**Ledger stamp:** `scripts/_stamp_schema_rung.py
--applied-by wipe-fresh-load` stamped v1.2.96 into both DBs.
Deps reinstalled (`pip install -e ".[dev]"` rc=0 —
django-stubs bump only; `npm install` rc=0, 0 vulns). **Web
rebuilt** (`CIRCLE_NODE_TOTAL=3 npx next build --webpack`
under taskset, static copied) — after fixing one upstream
test defect VPS-locally (below). Redis flushed (both DBs).

**Upstream defect found (build-blocking):** at HEAD,
`apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx`
renders `<CoverageDialog organisationId=…>` with no `onClose`,
while the component requires `orgId` + `onClose` — `next build`
type-check AND standalone `tsc --noEmit` fail on it locally at
HEAD (verified both sides). VPS-local fix applied (prop rename
+ `onClose={() => {}}`, test-file only, shipped code untouched)
and LEFT APPLIED on the VPS — the one intentional dirty file;
upstream fix recommended (trivial).

**Services + substrate.** Watchdog converged 7/7; the
pidfile-vs-actual race hit on first start (profile-ensure had
respawned the pair during the build) — clean anchored restart,
pidfile == actual for watchdog + guard. Bootstrap minted demo
org `be758b0d-730b-4b01-9dd4-e13366a40e0c`; **RESET OK**
(canonical 12, aged 1417.00) — the reset needs
`DB_HOST=$HOME/pgrun` (+ DB_USER/DB_PASSWORD) exported or it
dials dead loopback.

**Battery.** ruff x3 clean, tsc 0 (with the test fix), eslint
0. pytest run 1: 4804/3 — the p263 rung probes' apply script
defaults its probe host to `127.0.0.1` (env `PGHOST` unset in
the invocation) and the p266 boot-check shells out to `rg`,
absent on this cage. Fixes were environmental, zero code
patches: export `PGHOST=$HOME/pgrun`, install the static
ripgrep binary into `~/bin` (14.1.1). Subset 3/3, then the
**full re-run: 4807 passed / 0 failed / 0 skipped**; backend
test tree restored clean afterward (host-patch set this wave:
the P255 six files + `test_migration_runner_p263.py` — sandbox
psql path + `-h 127.0.0.1` sites; p215 gate excluded as
always). rls_smoke 17/17. vitest 1381/1381 (168 files). e2e
mobile-nav-ci: 11/4, the unchanged cage `pthread_create`
signature. A post-battery `reset_substrate.py` re-run fails in
the GC (`ProtectedError` — the rls_smoke scratch org carries
PROTECT children); the demo book is untouched and canonical
(verified externally below) — scratch residue clears at the
next wipe.

**External.** Root 200 (307 curl), login 200, health 200,
unauth 401; demo login 200; org list = the one demo org
`be758b0d`; settings 200 (`igds_verification: none`,
`igds_approved: false`); filing-break-glass `NONE`, uen-claim
`PENDING`, GST returns 200 (F5 COMPUTED). Poller healthy
(up=7, watchdog/guard 1/1).

**Current state:** VPS at `85a9340a` (P284), 7/7 UP; tree
clean except the one documented VPS-local web-test fix.
Retained rollback `~/backups/pre-wipe-20261221T111104/`
(purgeable on acceptance). Open upstream items: CR-5 (now
also covering the p263 probes); the coverage-dialog review
test prop defect (build-blocking upstream).

---

## Addendum 17 (2026-12-26) — P306-era wipe-and-redeploy executed (fresh v1.2.101 load, census 48/158); battery 5184/5184 after one upstream test-isolation defect understood; host-patch family grows to 11 files

**Scope.** VPS pulled to `c479d69c` (P306 + session-log
commits; local HEAD `6e02a143` adds only the PG disaster-
recovery runbook doc). Delta from P284 `85a9340a` = the
full class: schema v1.2.96 → **v1.2.101**, 14 `apps/web/src`
files, `package-lock.json` (pyproject unchanged — backend
venv reinstall skipped, the first wave where that was
provable from the delta grep). Manifest targets at this
commit: pytest **5184**, vitest **1394 (169 files)**, e2e 86,
badge **6664**, census **48/158**.

**Purge + backup.** The accepted P284 rollback
(`pre-wipe-20261221T111104`) purged first; fresh pair taken
`~/backups/pre-wipe-20261226T003913/` (TOC-verified
1148/1148) — retained until acceptance.

**Wipe + fresh load.** Anchored stop (watchdog/guard first,
bracket patterns). NOTE: the runbook's literal step-4 stops
PostgreSQL but step-5 needs it up — this wave restarted
PG before the drop (the runbook is updated to say so).
Both DBs dropped/recreated; v1.2.101 loaded fresh with
`app_password` (rc=0, zero ERROR lines, census 48/158 both).
Migrate both; placement fix executed with a NEW drop-order
lesson: `core.django_celery_beat_periodictask` FKs the four
celery-beat schedule tables, so it must drop FIRST (a
naive order dies mid-script; keep the script idempotent —
`IF EXISTS` everywhere — so a continuation pass works).
End state exact: **dev 48/158 (pair moved to public,
permission FK re-added against `public.auth_permission`),
test 50/158** (`core.auth_group` + `core.auth_group_permissions`
kept, FK re-added under the Django name). Ledger stamp
v1.2.101 both DBs (`--applied-by wipe-fresh-load`).

**Web rebuild + deps.** `npm install` (lockfile changed),
`CIRCLE_NODE_TOTAL=3 npx next build --webpack` under
taskset — standalone ready, and **no VPS-local test fix
needed this wave: the P284-era build-blocking upstream
defect (coverage-dialog `organisationId`/`onClose`) is
FIXED upstream at P306.** The VPS tree carries zero dirty
web files (closing the Addendum-16 register row).

**Battery.** ruff ×2 clean, tsc 0, eslint 0. Host-patch set
grew to **11 files** (applied whole, one pass, restored
after): the P284 seven PLUS the new migration-machinery
trio `test_migration_machinery_p285.py` / `_tail_p286.py` /
`_visibility_p287.py` (module `PGBIN` sandbox constant +
explicit `"-h", "127.0.0.1"` subprocess sites, no skip
guards) and `test_era_pre_flight_p306.py` — t7's LIVE host
arg ONLY (anchored by the `("127.0.0.1","ledgersg")`
positional pair unique to t7; the t2–t6/t8 hosts are
monkeypatched-inert fixtures). Meanwhile `p294` /
`p295(apply-family)` / `p306-t7`'s psql resolution moved
upstream to the `PG_BIN` env pattern + skip-if-absent —
the battery env now also exports **`PG_BIN` = the psql
BINARY path** alongside `PGHOST`. Excluded as always:
p215 (assertion data), p95 (compose bind assertion),
p298 (docstring mention), p110 (env-driven).

**pytest run 1: 5182/2.** The 2 failures are a NEW upstream
test-isolation defect, proven live:
`tests/security/test_rung_v1_2_101_p295.py` d1c/d1d run
`SELECT id FROM core.organisation LIMIT 1` with no fixture
creating an org — their suppliers
(`tests/integration/test_auth_org_context.py`, raw
psycopg autocommit "Test Org Alpha/Beta" +
`test_concurrency_contracts_p17.py`) run LATER in the
collection order (~82% vs the p295 file's ~73%). On the
canonical sandbox they pass only through `--reuse-db`
strays from prior runs; on a freshly recreated test DB the
first full run fails exactly these 2. Subset re-run on the
now-residue-carrying test DB: **9/9 in 0.1s** — proof the
row set is the only variable. Full clean re-run on the
same (canonical-condition) test DB: **5184 passed /
0 failed / 0 skipped** (488s). Upstream fix recommended:
an autouse/inline org fixture in the p295 file (a one-file
change; the test's own failure message — "the fixture must
guarantee at least one org" — names the missing fixture).

**Rest of battery.** rls_smoke **17/17**. vitest
**1394/1394 (169 files)**. e2e mobile-nav-ci: **11/4 — the
unchanged environment-blocked verdict, but the ERROR
SURFACE DRIFTED**: no more `pthread_create: Resource
temporarily unavailable`; Chromium now dies at launch
(`browserType.launch: Target page, context or browser has
been closed`), zero pthread lines. Same class (cage thread
rationing kills the browser pre-navigation), new signature
— future waves should accept either. Post-battery
`reset_substrate.py`: the known GC ProtectedError on the
rls_smoke scratch org (PROTECT children) — demo book
verified canonical by other means (12 documents via the
DB, full external journey below); residue clears at the
next wipe.

**External sweep (all green).** `/` → 307;
`/login/?redirect=%2Fdashboard%2F` → **200** (the exact
operator-supplied URL); `/api/v1/health/` → 200; unauth
orgs → 401; demo login 200 (token acquired); org list =
the one new demo org `55a5fd16-86f6-4b4b-aab1-0f5a03f48762`;
settings 200; filing-break-glass `NONE`; uen-claim
`PENDING`; GST returns 200; `x-ledgerproxy: php-unix-socket`
on every proxied response.

**Layer-4 note (workstation).** The poller is healthy on
manual invocation (heartbeat 1s, watchdog/guard 1/1, domain
200) but the cron daemon is ABSENT from the current
workstation environment (`/etc/cron.d/pete-jobs` exists;
`ps` shows no cron) — auto-polling does not run after
workstation reboots until a cron daemon is present. Check
`ps aux | grep cron` and run the poller manually when in
doubt.

**Other pitfalls this wave (full detail in SKILL lesson 37
and the runbook):** (a) `pg_ctl -w start` can outlive a
client-side ssh timeout — server-side the start completes,
but a `&&`-chained follow-up silently never ran; never
chain the start and the next step in one ssh command, and
probe state before proceeding. (b) Step 11's literal
Redis-flush-before-start order dies on a fresh stop
(Redis is down → flush aborts under `set -e` BEFORE the
watchdog launches): flush AFTER the watchdog converges.
(c) `python3` exists ONLY as `~/bin/python3` on the VPS —
every non-login remote invocation needs
`export PATH="$HOME/bin:..."` first. (d) The compactor's
dual-universe Redis sweep dials `127.0.0.1:6379` (dead
here) and prints "unreachable — skipped" — cosmetic, not a
reset failure.

**Current state:** VPS at `c479d69c` (P306-era), **7/7 UP**,
tree CLEAN (zero dirty files — a first since the web-test
fix era). Retained rollback
`~/backups/pre-wipe-20261226T003913/` (purgeable on
acceptance). Open upstream items: CR-5 (the patch family,
now 11 files); the p295 d1c/d1d org-fixture isolation
defect (new); the p95/p298/p215 assertion-data exclusions
stand.

---

## Addendum 18 (2026-12-30) — P335-era wipe-and-redeploy executed (fresh v1.2.108 load); PR-4 merged upstream — the hand-patch ritual RETIRED; battery 5750/5750 after one env completion (LD_LIBRARY_PATH)

**Scope.** VPS pulled to `cda8ce52` (P335 + z-sandbox
mirror + session-log commits; local HEAD identical).
Delta from the P306-era `c479d69c` = the full class across
29 upstream waves: schema v1.2.101 → **v1.2.108**, 57
`apps/web/src` files, **pyproject.toml changed** (venv
reinstall; package-lock unchanged — npm skippable).
Manifest targets: pytest **5750**, vitest **1506 (189
files)**, e2e 92, badge **7348**, census 48/158 (holds).

**THE HEADLINE — PR-4 is merged upstream.** The tree now
carries `tests/_pg_seams.py`, the parity gate
(`test_no_unseamed_host_literals_pr4.py` +
`test_pg_seam_parity_pr4.py`), the p295 org fixture
(FIX-4), the substrate-tool `DB_*` setdefault removal
(FIX-5), and the compactor's settings-resolved Redis
sweep (FIX-6). **This wave ran with ZERO hand-patches**
— no grep/classify/patch/restore ritual, the test tree
stayed clean start to finish (a first since the ritual
began at P235). Proven live: the substrate reset ran
**bare** (no DB_* env exports) and connected through
`apps/backend/.env` — the P284/P306 export workaround
is retired. The CR-5 register row and the p295 defect
row CLOSE.

**Wipe + load.** Purged the accepted P306 rollback;
fresh pair `~/backups/pre-wipe-20261230T131615/` (TOC
1151/1151) — retained until acceptance. Anchored stop
with **PG left up** (the P306 seam — no post-stop PG
restart needed this time). Fresh v1.2.108 load rc=0,
zero ERROR lines, census 48/158 both. Migrate both;
placement fix ran as ONE IDEMPOTENT PASS (the P306
drop-order lesson built into the script: `periodictask`
first, `admin_log` before `content_type`) — dev 48/158,
test 50/158, permission FK re-added on both, no
mid-script death, no continuation pass. Ledger stamp
v1.2.108 both. Venv reinstalled; web rebuilt (57 src
files, standalone + static). Watchdog converged 7/7
(distress-guard priority recovery as always), Redis
flushed after convergence, guard up, pidfile == actual.
Bootstrap minted org `681cc4ee-474a-49c0-a6c5-16e64942f770`;
**RESET OK — canonical 12 · aged 1417.00 — run bare**.

**Battery.** ruff ×3 clean, tsc 0, eslint 0. **pytest
run 1: 5749/1** — the single failure was a NEW env
completion, not code:
`test_recovery_artefacts_p330.py` f3 (a REAL
dumpall-replay rehearsal against `*_restore` names on
the live cluster) drove psql through its `\connect` code
path, and the VPS psql DIED mid-replay with `symbol
lookup error: undefined symbol` (exit 127) after the
role-creation statements — the battery env was missing
`LD_LIBRARY_PATH` (the runbook §4 header documents it
for every VPS shell, but no battery script ever carried
it; plain psql works without it, only the `\connect`
path needs the bundled libs). With the library path
exported: subset **14/14**, full clean re-run
**5750 passed / 0 failed / 0 skipped** (483s). The
battery env also adopted the **zero-skip recipe** from
the P335 container logs: `PG_BIN` must be the psql
BINARY path (a directory shape makes the live-psql
families `PermissionError`) and `PGPASSWORD` exported
— without them 7 rows self-skip (5743+7S). rls_smoke
**17/17**. vitest **1506/1506 (189 files)**.

**e2e probe — the semantics changed upstream.**
`mobile-nav-ci.spec.ts` was refactored to carry ONLY the
4 interaction-heavy tests (the historical 11/4 file is
gone; the static rows moved into the broader always
set). In the cage the file answers **0/4** — all four
die at Chromium launch, with BOTH historical signatures
visible (`browserType.launch: … has been closed` +
`pthread_create: Resource temporarily unavailable (11)`
+ `GPU process launch failed` + the dbus-socket notice).
The FULL 21-test always-set run (`npx playwright test`,
no E2E_API_URL — the CI lane's exact shape) **aborts
the Node process itself** in the cage (a stack trace
through `node::Start`). Verdict: permanently
environment-blocked; the canonical proof lives on the
sandbox (92/92 live, mobile-nav 17/17 at 13 viewports
per the P335 record). Do NOT run the full always-set in
the cage — probe the isolated file and report honestly.

**FIX-6 residue found live (new, minor).** The
compactor's configured-universe sweep now REACHES the
right host (`194.164.64.163:16379` — the settings
resolution works) but its raw redis client does not
carry the URL's password → `Authentication required —
skipped`. Cosmetic here (the deploy flushes both DBs
first), but the sweep should pass credentials from the
parsed URL — an upstream follow-up candidate.

**External sweep (all green).** `/` → 307;
`/login/?redirect=%2Fdashboard%2F` → **200** (the exact
operator-supplied URL); health 200; unauth 401; demo
login 200 (token acquired); org list = the one new org
`681cc4ee…`; settings 200; filing-break-glass `NONE`;
uen-claim `PENDING`; GST returns 200;
`x-ledgerproxy: php-unix-socket`. Poller healthy on
manual poll (heartbeat 1s, 1/1, domain 200); the
workstation cron daemon remains absent (Addendum 17's
layer-4 note stands).

**Current state:** VPS at `cda8ce52` (P335-era), **7/7
UP**, tree CLEAN with zero patches and zero VPS-local
fixes. Retained rollback
`~/backups/pre-wipe-20261230T131615/` (purgeable on
acceptance). Open upstream items: the compactor sweep's
credentials residue (new, minor); CR-5 and the p295
isolation defect are CLOSED by the PR-4 merge; the
census/policy counts hold 48/158.

---

## Addendum 19 (2027-01-01) — P345-era wipe-and-redeploy executed (fresh v1.2.109 load); battery 6073/6073 after a three-class environment triage; cage instability day

**Scope.** VPS pulled to `fd32dd9b` (P345 + session-log
commits; local HEAD identical). Delta from the P335
`cda8ce52` = the full class: schema v1.2.108 →
**v1.2.109**, 18 `apps/web/src` files (9 test files among
them), **package-lock.json** (npm install; pyproject
unchanged — venv skippable). Manifest targets: pytest
**6073**, vitest **1554 (195 files)**, e2e **94 (22 always
+ 72 gated)**, badge **7721**, census 48/158 (holds).

**Wipe + load.** Purged the accepted P335 rollback;
fresh pair `~/backups/pre-wipe-20270101T111911/` (TOC
1150/1150) retained until acceptance. Anchored stop with
PG left up; fresh v1.2.109 load rc=0, zero errors, census
48/158 both; migrate both; placement fix ONE idempotent
pass (dev 48/158 pair moved public FK re-added, test
50/158 pair kept FK re-added); stamp v1.2.109 both;
npm install (4 packages); web rebuild standalone ready.
Watchdog converged 7/7; flush after convergence; guard
up; pidfile == actual. Bootstrap minted org
`fa6323f8-2014-4907-8008-9c1f5e11e377`; **RESET OK —
canonical 12 · aged 1417.00 — bare** (the PR-4
contract held; the compactor's configured-universe sweep
now DELETES 103 keys at `194.164.64.163:16379` db 1 —
the FIX-6 credentials residue from Addendum 18 was fixed
upstream; only the inert dead-loopback companion
remains, as designed).

**Battery — the instability day.** Cage instability: three
PG deaths before the battery (04:37, 11:11, 12:12 in the
watchdog log) plus a fourth mid-run that aborted run 2
(72F/1240P/4835E — all connection-refused noise, PG
down); the watchdog+guard pair itself died in a mass-kill
and was relaunched cleanly (7/7 reconverged, pidfile ==
actual). THE LESSON: on an unstable day, verify PG
stability (three `pg_isready` probes) BEFORE launching
the suite, and treat a run whose failure signature is
`connection refused … .s.PGSQL.5432` as aborted-by-host,
never as code evidence.

**Run 1: 6068/5 — three classes, all environment.** (1)
3× `test_docker_published_api_webauthn_p337.py`
behaviour rows: the recording `docker` shim lives under
pytest's tmp_path (`/tmp/pytest-*`) and **`/tmp` is
noexec on this cage** (rc=126 Permission denied) —
the shim cannot exec, `docker info` records zero calls,
the control arms fail `calls == ["info"]`. FIXED BY ENV
COMPLETION ONLY: `export TMPDIR=$HOME/tmp-exec` (an
exec-allowed dir) — subset 10/10, zero code changes.
The upstream fix class: shims under tmp_path must live in
an exec-allowed dir (TMPDIR-honouring or `~/`), or the
gate should tolerate the noexec host. (2) 2×
`test_substrate_bootstrap_idempotent_p341.py`: the stub
binds `127.0.0.1` (dead loopback here) so the script's
curl rc=7 to its own listener — structurally unrunnable
on this host class; PLUS the test pins
`PATH=/usr/bin:/bin` where no system python3 exists
(the cage's python3 lives only in `~/bin`). FIXED
test-file-only (left applied, documented, shipped code
untouched): venv bin prepended to the pinned PATH via
`sys.executable`, stub rebound `0.0.0.0` with the
public-IP hairpin base + the repo's own
`# noqa: S104 — a test value, not a bind` (the first
try without noqa tripped the bare-lint gate itself —
`TestTheBareLintGateIsCleanP160` failed 1 row on my own
patch, caught and fixed before acceptance). Subset 2/2,
then 16/16 with the lint gate + p337. Full clean
re-run: **6073 passed / 0 failed / 0 skipped** (508s).
The upstream fix class: stub fixtures on loopback-dead
hosts need the hairpin form (or the test should honour
an env knob); the hermetic PATH must resolve python3 via
`sys.executable`'s venv.

**Rest of battery.** ruff ×3 clean (with the noqa),
tsc 0, eslint 0; rls_smoke **17/17** (run before the
instability window); vitest **1554/1554 (195 files)**
(run before the instability window). e2e: the
mobile-nav-ci isolated-file probe remains 0/4
launch-dead (the P335 refactor's semantics; unchanged).
Do not attempt the full always-set in the cage.

**External sweep (all green).** `/` → 307;
`/login/?redirect=%2Fdashboard%2F` → **200**; health
200; unauth 401; demo login 200; org list = the one new
org `fa6323f8…`; settings 200; break-glass `NONE`;
uen-claim `PENDING`; GST returns 200;
`x-ledgerproxy: php-unix-socket`. Poller healthy on
manual poll; the workstation cron daemon remains absent
(Addendum 17's note stands).

**Current state:** VPS at `fd32dd9b` (P345-era), **7/7
UP**, tree clean except the one documented test-only
fix (`test_substrate_bootstrap_idempotent_p341.py`, two
host-portability edits + noqa). Retained rollback
`~/backups/pre-wipe-20270101T111911/` (purgeable on
acceptance). Open upstream items: the p337 noexec-shim
class and the p341 loopback-stub/hermetic-PATH class
(new, both test-portability); census holds 48/158.


