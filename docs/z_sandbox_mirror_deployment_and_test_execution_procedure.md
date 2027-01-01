# z-Sandbox Mirror — Deployment and Test Execution Procedure

**Purpose:** Single source of truth for any coding agent to repeat the full cycle of redeploying the `z_sandbox` mirror containers, initializing the dev/demo databases, running the backend/web test suites, and validating results — without trial and error.

**Scope:** The contained z-dev-sandbox stack (`docker/docker-compose-z-dev-sandbox.yml`) — four containers: `z_sandbox_web`, `z_sandbox_api`, `z_sandbox_db`, `z_sandbox_redis`.

**Reference mirror run (this procedure's baseline):** HEAD `0086835c` on `main`, rebuild + verify + test executed 2026-12-23. All four containers healthy, census 48 domain objects / 158 RLS policies on `ledgersg_dev`.

**Reference mirror run #2 (the 2026-12-25 mirror-rebuild round, HEAD `90095249`):** full purge → rebuild → verify → test cycle on a fresh volume. All four containers healthy, census 48/158 on BOTH databases, the split-host tunnel topology (the auto-logout fix) captured from the live containers BEFORE the purge and re-applied at `up` — tunnel login `HTTP/2 200` with `session_hint=1; Domain=.jesspete.shop`. Backend **5124 passed / 0 failed / 0 skipped** (after the §8a environment-repair runbook + the unprivileged invocation; 14m17s), web **1393 passed / 0 failed (169 files)**, sanity check **10/10**. The raw FIRST run of the backend suite — §8's command alone, before the runbook — answered **43 failed / 5078 passed / 3 skipped**, decomposed into six NEW environment classes (J–O, §13): the §16 "the §8 command resolves all 43" claim is superseded at this HEAD — `DB_USER=ledgersg` was correctly applied and 43 still failed.

**Reference mirror run #3 (the Dockerfile-repair verification, HEAD `1c66a39b`, 2026-12-25):** the registered follow-up IMPLEMENTED — `docker/z-sandbox-backend.Dockerfile` now bakes git (class L), the `/home/z/…/psql` symlink (class K), the `/usr/bin/psql` vacate (class N), and `ENV RUFF_CACHE_DIR` (class K-cache). A fresh api container from the repaired image — ZERO manual container repairs — answered the P299 re-aimed suite at **5135 passed / 0 failed / 0 skipped** (13m42s), needing only the repo's own loopback forwarder (R1, one `docker exec -d` line), the host `.venv` shim (R4), and the unprivileged invocation (class M). Note the count re-aim: P299 moved the manifest 5124 → **5135** backend / 1393 → **1394** web.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Environment parameters](#2-environment-parameters)
3. [Step 0 — Inspect current state](#3-step-0-inspect-current-state)
4. [Step 1 — Purge existing containers, network, volumes](#4-step-1-purge-existing-containers-network-volumes)
5. [Step 2 — Rebuild and start the stack](#5-step-2-rebuild-and-start-the-stack)
6. [Step 3 — Verify stack health and census](#6-step-3-verify-stack-health-and-census)
7. [Step 4 — Initialize dev and test databases](#7-step-4-initialize-dev-and-test-databases)
8. [Step 5 — Run the backend test suite](#8-step-5-run-the-backend-test-suite)
8a. [The environment-repair runbook — re-apply after ANY container recreate](#8a-the-environment-repair-runbook-re-apply-after-any-container-recreate)
9. [Step 6 — Run the web test suite](#9-step-6-run-the-web-test-suite)
10. [Step 7 — Run the e2e suite (optional)](#10-step-7-run-the-e2e-suite-optional)
11. [Individual service checks](#11-individual-service-checks)
12. [Database initialization details](#12-database-initialization-details)
13. [Errors and failures encountered this round — and workarounds](#13-errors-and-failures-encountered-this-round)
14. [Potential pitfalls — and how to add new ones](#14-potential-pitfalls-and-how-to-add-new-ones)
15. [Production deployment — env parameters to set or change](#15-production-deployment-env-parameters)
16. [Success criteria / green matrix](#16-success-criteria-green-matrix)
17. [Quick-reference command card](#17-quick-reference-command-card)
18. [Recovering from a Docker daemon restart](#18-recovering-from-a-docker-daemon-restart)
19. [Rapid data recovery — the pg_dumpall snapshot protocol](#19-rapid-data-recovery--the-pg_dumpall-snapshot-protocol)
0. [The full rebuild cycle at a glance](#0-the-full-rebuild-cycle-at-a-glance)

---

## 0. The full rebuild cycle at a glance

The turnkey sequence for a "new commits landed, rebuild and re-test" round —
proven five consecutive times (§16's cycle series), first-run green in four
of five. Each numbered step links to its full section.

1. **Survey** (no state change): `git log <last-tested-HEAD>..HEAD` — the
   manifest (`scripts/status_manifest.json`: backend/web_unit/e2e/badge)
   gives the expected counts; check whether `database_schema.sql` moved a
   rung (that decides whether the old snapshot is replayable — one rung
   stale = archive-only) and whether apps/web, the Dockerfiles, or compose
   changed (a comment-only compose change still deserves a live verify).
2. **Preserve the backup BEFORE purging** (§19): `/backup` dies with
   `down -v` — verify the container's `latest.sql` md5 against the host
   mirror, `docker cp` anything not yet mirrored.
3. **Purge** (§4): `sudo env <the 7 compose vars> docker compose -f
   docker-compose-z-dev-sandbox.yml down -v` — compose is fail-closed on
   the required vars; verify containers/volumes/network all gone.
4. **Rebuild + up** (§5): `build --no-cache` (NOT `up --no-cache` —
   unsupported) with the env vars exported, then `up -d --wait`. Fresh boot
   verifies: the schema rung on both DBs, the rung-family probes in the
   db container's first-boot log, census 48/158.
5. **§8a repairs** (§8a): R2/K are baked — verify, don't re-apply; **R1
   forwarder always needs re-applying** (one `docker exec -d` line);
   restore `/backup`'s runbook from the CANONICAL source
   `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` (`docker cp` it in) — the
   owner maintains that copy; a stale host-archive copy was shipped into
   containers for three rounds before the md5 audit caught it
   (2027-01-01).
6. **Sanity check** (§11/§18): `python3 docs/z_sandbox_sanity_check.py` —
   expect **10/10 first-run** (the script self-seeds the demo user with a
   dynamically-derived Django hash, rides the supplier-address PATCH).
7. **Backend suite** (§8): the full §8 command — unprivileged
   `-u 65534:65534`, testing settings, `DB_*` trio, `TEST_PG_HOST=db`,
   `TEST_REDIS_URL`, `RUFF_CACHE_DIR`, `SECRET_KEY` (T), `GIT_CONFIG`
   safe.directory (U), `PG_BIN` **binary path** + `PGPASSWORD` (Y). Expect
   the manifest count / 0 / 0 in ONE run; anything else is a new class —
   classify before patching (§13/§14's example rows).
8. **Web suite** (§9): symlink the repo-relative fixture tree first —
   `docker exec z_sandbox_web ln -sfn /repo/docs /docs` (the P152 parity
   batch `gst-parity.p152.test.ts` reads
   `docs/parity_fixtures/gst_parity_p152.json` via a `__dirname`-relative
   path that escapes `/app` in the container; the compose comment + the
   runner both document the symlink as the designed seam) — then `npx
   vitest run` from the web container. WITHOUT the symlink the run answers
   **1540 collected / 1 file ENOENT-failed** (the 14 fixture-driven rows
   uncounted) against the manifest's 1554 — a false-negative class, NOT a
   code failure (live-proven 2027-01-01: symlink applied → 1554/0). Expect
   the manifest count / 0.
9. **Tunnel + browser** (§11/§13): curl the health/root/login trio, then
   agent-browser login → hydrated dashboard → **reload holds auth**. The
   "01 Issue" dev badge after a purge is the documented cookie transient
   (§13); the agent-browser session loss + batch workaround is §18's
   2027-01-01 addendum.
10. **Fresh snapshot** (§19): `pg_dumpall` → timestamped file → `cp` over
    `latest.sql` → prune to two → mirror to the host and verify md5s.
11. **Verdict + doc**: `python3
    docs/z_sandbox_pg_complete_database_recovery.py --sanity-only` for the
    final ALL GREEN, then date-stamp any new findings into §13/§14/§18/§19
    (this doc) and the recovery SKILL — dated addenda only, never rewrite
    history rows.

---

## 1. Prerequisites

| Item | Requirement |
|------|-------------|
| Host | Linux with `docker` + `docker compose` available; `sudo` prefix required for docker commands |
| Repo | `/home/project/Ledger-SG` checked out at the target commit (baseline `0086835c`) |
| Compose file | `docker/docker-compose-z-dev-sandbox.yml` present |
| Schema file | `apps/backend/database_schema.sql` present (mounted into initdb) |
| Init scripts | `docker/docker-initdb/*.sh` present (schema load, test DB creation, app role, rung stamping) |
| Network | Loopback ports 3000, 8000, 6379, 5432 free on the host |

No local PostgreSQL, Redis, Python venv, or Node install is required — the stack is self-contained.

---

## 2. Environment parameters

The compose file requires four `Z_SANDBOX_*` env vars (`:?` — unset aborts the run). Set them before every `up`/`down`:

| Variable | Baseline (dev mirror) | Notes |
|----------|----------------------|-------|
| `Z_SANDBOX_SECRET_KEY` | `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` | Django `SECRET_KEY`; **must be rotated for production** |
| `Z_SANDBOX_DB_PASSWORD` | `ledgersg_secret_to_change` | `ledgersg` owner role password |
| `Z_SANDBOX_APP_PASSWORD` | `CHANGE_ME_IN_PRODUCTION` | `ledgersg_app` serving role password — **must be changed for production** |
| `Z_SANDBOX_REDIS_PASSWORD` | `ledgersg_redis_dev_password` | Redis password for the mirror |

Additional runtime env used when invoking tests inside the container:

| Variable | Value | Where used |
|----------|-------|------------|
| `DB_NAME` | `test_ledgersg_dev` | pytest target DB |
| `DB_USER` | `ledgersg` | pytest DB user (superuser, bypasses RLS) |
| `DB_PASSWORD` | `ledgersg_secret_to_change` | pytest DB password |
| `DJANGO_SETTINGS_MODULE` | `config.settings.testing` | pytest settings profile |
| `TEST_PG_HOST` | `db` | **Inside container:** Postgres service name, not `127.0.0.1` |
| `TEST_REDIS_URL` | `redis://:ledgersg_redis_dev_password@redis:6379/1` | **Inside container:** Redis service with password |

### Production deployment — parameters to set or change

| Variable | Production requirement |
|----------|----------------------|
| `Z_SANDBOX_SECRET_KEY` | **Rotate** — never ship the baseline dev value |
| `Z_SANDBOX_APP_PASSWORD` | **Rotate** — never ship `CHANGE_ME_IN_PRODUCTION` |
| `Z_SANDBOX_DB_PASSWORD` | Rotate from baseline |
| `Z_SANDBOX_REDIS_PASSWORD` | Rotate from baseline |
| `WEBAUTHN_RP_ID` / `WEBAUTHN_ORIGIN` | Set to the production hostname/origin (defaults are `localhost` / `http://localhost:3000`) |
| `CORS_ALLOWED_ORIGINS` | Restrict to production origins (defaults are loopback) |
| `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` | `True` in production (testing profile sets `False`) |
| `ALLOWED_HOSTS` | Production hostnames |
| `DB_HOST` / `DB_PORT` | Production DB endpoint (defaults `localhost` / `5432`) |
| `REDIS_URL` / `TEST_REDIS_URL` | Production Redis endpoint with auth |

See `config/settings/production.py` and `config/settings/testing.py` for the full contract.

### External domain / URL proxy adjustment — required when accessed through a tunnel

If the z_sandbox mirror is accessed through an external domain proxied to the containers (e.g. Cloudflare Tunnel at `https://ledgersg.jesspete.shop`), **three** env vars **must** be overridden from their loopback defaults, or the browser-based login will fail or auto-logout on reload:

| Variable | Default | Required when proxied externally |
|----------|---------|----------------------------------|
| `NEXT_PUBLIC_API_URL` | `http://api:8000` (Docker service name) | `https://ledgersg-api.jesspete.shop` — the browser-side API client cannot resolve the Docker service name `api`; it must use the public hostname |
| `Z_SANDBOX_CORS_ORIGINS` | `` (empty) | `https://ledgersg.jesspete.shop` — the API's CORS policy refuses cross-origin cookie-bearing requests from public hosts when this is unset |
| `Z_SANDBOX_SESSION_HINT_DOMAIN` | `` (empty = host-only) | `.jesspete.shop` — the `session_hint` marker cookie is host-only to the API hostname by default; JavaScript on the web host cannot read it after a reload, so every page reload bounces to `/login`. Set to the shared registrable domain (with leading dot) so the hint cookie is readable across the split-host topology |

Example restart command with all three overridden:

```bash
cd /home/project/Ledger-SG/docker
sudo env \
  Z_SANDBOX_SECRET_KEY=... \
  Z_SANDBOX_DB_PASSWORD=... \
  Z_SANDBOX_APP_PASSWORD=... \
  Z_SANDBOX_REDIS_PASSWORD=... \
  NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
  Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
  Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
  docker compose -f docker-compose-z-dev-sandbox.yml up -d
```

The compose file also carries commented override option lines (search for `EXTERNAL DOMAIN OPTION`) that can be uncommented instead of passing env vars on the command line. After restarting, verify with the sanity check script (§18) and test login through the external URL:

```bash
curl -s -m 15 -D - -H "Content-Type: application/json" \
  -d '{"email":"demo@ledgersg.sg","password":"DemoPass123456!"}' \
  https://ledgersg-api.jesspete.shop/api/v1/auth/login/
```

Expected: `HTTP/2 200` with `Set-Cookie: refresh_token=...` and `session_hint=1; Domain=.jesspete.shop`.

---

## 3. Step 0 — Inspect current state

Record the baseline before making changes:

```bash
cd /home/project/Ledger-SG
git rev-parse --short HEAD        # expected: 0086835c (baseline)
git status --porcelain | head     # note untracked/modified files
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
```

Expected baseline output: four containers `z_sandbox_web`, `z_sandbox_api`, `z_sandbox_redis`, `z_sandbox_db`, all `Up`/`healthy`.

**Capture the live external-domain overrides BEFORE purging (the 2026-12-25 lesson):** the split-host tunnel env vars (the auto-logout fix — §2's external-domain table) exist ONLY in the running containers' environment: they are passed at `up` time and are NOT persisted in the compose file. A bare `down -v` followed by the baseline `up` silently reverts the auto-logout fix — every reload through the tunnel bounces to `/login` again. Record them now and re-apply them at every `up` (§5):

```bash
sudo docker exec z_sandbox_api env | grep -iE "SESSION_HINT_COOKIE_DOMAIN|CORS_ALLOWED_ORIGINS|WEBAUTHN_RP_ID|WEBAUTHN_ORIGIN"
sudo docker exec z_sandbox_web env | grep -iE "NEXT_PUBLIC_API_URL"
```

The 2026-12-25 live capture (re-applied at rebuild): `NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop` (web), `Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop` and `Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop` (api). **Known gap observed in the live deployment:** the WebAuthn pair sat at its loopback defaults (`WEBAUTHN_RP_ID=localhost`) — the P298/Wave F five-var recipe is NOT fully applied on the live stack; a passkey ceremony against the public hostname will fail (LSG-M03). If passkeys matter for this deployment, also pass `Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop` and `Z_SANDBOX_WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop` at `up`.

---

## 4. Step 1 — Purge existing containers, network, volumes

This is **destructive**: removes all four containers, the compose network, and both data volumes (`z_sandbox_pgdata`, `z_sandbox_redisdata`). Intended for a clean rebuild from current code.

```bash
cd /home/project/Ledger-SG/docker
sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml down -v
```

Verify nothing remains:

```bash
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
# should print only the header (no rows)
```

Pitfall: if any container was started without the env vars, `down -v` may fail to match names. Always pass the same four env vars to `down` as to `up`.

---

## 5. Step 2 — Rebuild and start the stack

Builds `ledgersg-z-dev-sandbox-api` and `ledgersg-z-dev-sandbox-web` images from the current checkout, then starts all four services and waits for the healthcheck contract (initdb chain complete + marker touched).

```bash
cd /home/project/Ledger-SG/docker
sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
```

If Step 0 captured external-domain overrides, append them to this invocation (at minimum the auto-logout-fix trio: `NEXT_PUBLIC_API_URL`, `Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_SESSION_HINT_DOMAIN`) — otherwise the rebuild silently reverts the tunnel topology. The 2026-12-25 rebuild used:

```bash
cd /home/project/Ledger-SG/docker
sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
  Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
  Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
```

Timeout: allow up to 15 minutes (image build + initdb chain + healthcheck wait). The `--wait` flag blocks until all services report healthy; if it times out, inspect `docker compose logs db` and `docker compose logs api`.

Pitfall: on a recycled volume that first booted an older schema file, initdb is skipped (PG_VERSION present) and the stack serves a stale schema. Fix: `down -v` first (this procedure always purges before rebuild, so this is covered).

---

## 6. Step 3 — Verify stack health and census

Run all checks in parallel:

```bash
# 1. Container status
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'

# 2. Domain-object census on ledgersg_dev (expected: 48)
#    (auth_-excluding form — a pytest-touched volume carries the
#    --reuse-db residue `core.auth_group`/`core.auth_group_permissions`
#    and the unfiltered form would false-alarm 50 vs 48 "partial restore";
#    the P299 parity-gate scoping precedent, per the wave-3 register's row 22)
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"

# 3. RLS policy census on ledgersg_dev (expected: 158)
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_policies;"

# 4. Same census on test_ledgersg_dev (expected: 48 / 158)
#    (the same auth_-excluding form — the pytest residue lands on THIS
#    database's volume in practice)
sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_policies;"

# 5. API health endpoint
sudo docker exec z_sandbox_api curl -s -m 15 http://127.0.0.1:8000/api/v1/health/ ; echo
```

Expected: all four containers `Up (healthy)`; 48 / 158 on both DBs; health endpoint returns healthy JSON.

If census is lower, the initdb chain did not complete — check `docker compose logs db` for the first-boot verification output (`EXPECTED_DOMAIN_OBJECTS=48`, `EXPECTED_POLICIES=158`).

---

## 7. Step 4 — Initialize dev and test databases

The initdb chain (`docker/docker-initdb/02-test-db.sh`) already loads `database_schema.sql` into both `ledgersg_dev` and `test_ledgersg_dev` on first boot and verifies the 48/158 census. No manual psql load is needed after a fresh `up --build --wait`.

If you need to reinitialize a specific database manually (e.g. after a schema change):

```bash
# Dev DB
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -f /docker-entrypoint-initdb.d/01-schema.sql

# Test DB
sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -f /docker-entrypoint-initdb.d/01-schema.sql
```

Then re-apply the rung-history stamp to the test DB (see §13, Category D):

```bash
sudo docker exec -w /repo/scripts z_sandbox_api python _stamp_schema_rung.py --db test_ledgersg_dev --version v1.2.96 --applied-by initdb-apply
```

(Adjust `--version` to the schema banner version in `database_schema.sql`.)

---

## 8. Step 5 — Run the backend test suite

Run inside the `z_sandbox_api` container in **TWO phases**. The compose environment sets `DJANGO_SETTINGS_MODULE=config.settings.development`, which must be overridden for pytest, otherwise `STATIC_ROOT` points at the read-only `/repo` checkout and the `_static_root_present` fixture fails with `OSError: Read-only file system`.

**Phase 1 — apply the §8a environment-repair runbook FIRST.** The 2026-12-25 round proved the invocation below ALONE leaves **43 failed / 3 skipped** even with every env override correct (classes J–O, §13) — the repairs are not optional, and they do not survive any container recreate. **On images rebuilt after the 2026-12-25 Dockerfile repair, the runbook shrinks to two steps:** start the repo's forwarder (R1 — one `docker exec -d` line) and confirm the host `.venv` shim (R4) — R2/R3/R5 are baked and no-op; verified: a fresh container from the repaired image answered 5135/0/0 with zero manual container repairs.

**Phase 2 — the invocation, as the UNPRIVILEGED user** (uid 65534 — the container's default root breaks the chmod-000 unreadability rows, class M; verified: the three affected rows pass as `nobody`, fail as root):

```bash
sudo docker exec z_sandbox_api sh -c 'mkdir -p /tmp/ruff-cache-nobody && chown 65534:65534 /tmp/ruff-cache-nobody'
sudo docker exec -u 65534:65534 \
  -e HOME=/tmp \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e DB_NAME=test_ledgersg_dev \
  -e DB_USER=ledgersg \
  -e DB_PASSWORD=ledgersg_secret_to_change \
  -e TEST_PG_HOST=db \
  -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
  -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
  -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD=ledgersg_secret_to_change \
  -w /repo/apps/backend \
  z_sandbox_api \
  /opt/venv/bin/python -m pytest -q
```

Timeout: allow up to 20 minutes (5124 tests; the 2026-12-25 green run took 14m17s). Output written to a log file is recommended for failure triage:

```bash
sudo docker exec -u 65534:65534 -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
  -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
  -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
  -w /repo/apps/backend z_sandbox_api \
  /opt/venv/bin/python -m pytest -q > /tmp/backend_pytest.log 2>&1; echo "EXIT=$?"; tail -6 /tmp/backend_pytest.log
```

Expected baseline at `90095249` (post-runbook): **5124 passed / 0 failed / 0 skipped** — the P298 manifest count, observed exactly on 2026-12-25. Without the runbook the same invocation answers **43 failed / 5078 passed / 3 skipped** (the 3 skips are the psql-absent self-skip guards — §13's closing note). On a volume's FIRST-EVER suite run, class O's two residue-dependent rows may fail once — the second consecutive run covers them (the P51 discipline). Historical: the raw mirror run at `0086835c` without code fixes gave **5018 passed, 91 failed, 3 skipped** — see §13 for that round's breakdown.

**2026-12-30 addendum (the full-rebuild round at HEAD `81002a58`, manifest 5750 backend / 1506 web / 92 e2e / badge 7348):** the invocation above gains the zero-skip recipe's two lines — `-e PG_BIN=<the psql BINARY path, NOT the directory>` + `-e PGPASSWORD=<the db password>`. Without them the era/apply live-psql families answer **7 skipped** (the self-skip guards' PG_BIN default is the authoring rootless path, absent in-container) and the suite lands at 5743+7S; with a DIRECTORY-shaped PG_BIN the rows RUN but answer `PermissionError: [Errno 13]` (executing a directory) — the file-shaped value is required (`/usr/lib/postgresql/17/bin/psql`; the seam's dual tolerance passes file-shaped values verbatim). Verified: **5750 / 0 / 0** with the corrected lines. Both lines are carried by the runner.

**2026-12-27 addendum (the full-rebuild round at HEAD `19488037`, manifest 5293 backend / 1395 web / 86 e2e / badge 6774):** the invocation above — now carrying the two new env lines (classes T and U below) — answered **5293 passed / 0 failed / 0 skipped** on the freshly-rebuilt, freshly-initdb'd volume (schema rung **v1.2.103**, census 48/158 both DBs). Three standing-posture notes from this round: (1) **class O is RETIRED** — the fresh volume's FIRST-EVER run passed the p295 residue rows outright (the TEST_PG_HOST seam family now owns those DSNs); the second-run ritual is no longer needed; (2) the host repo must carry **`apps/backend/.env`** (gitignored, verbatim from `.env.example`, class X) or the p308 substrate-env row answers 1 skipped and the suite lands one short; (3) the two new env lines are carried by `docker/run_z_sandbox_tests.sh` too — the runner and the §8 invocation stay in step.

Pitfalls (all hit this round):
- **`DJANGO_SETTINGS_MODULE` left at `development`** → `STATIC_ROOT` read-only error in `_static_root_present`. Fix: override to `config.settings.testing`.
- **`TEST_PG_HOST` unset** → psycopg defaults to `127.0.0.1`, which inside the container has no server. Fix: `TEST_PG_HOST=db`.
- **`TEST_REDIS_URL` unset** → defaults to `redis://localhost:6379/1` (no password); inside the container Redis requires the mirror password. Fix: set `TEST_REDIS_URL` with the password.
- **`DB_NAME` unset** → defaults to `test_ledgersg_dev` (correct), but if a `.env` leaks `DB_NAME=ledgersg_dev` the suite retargets the dev DB. The testing settings read `DB_NAME` from the environment only (P62 doctrine) — keep it explicit.

---

## 8a. The environment-repair runbook — re-apply after ANY container recreate

**Why this exists (the 2026-12-25 round's core finding):** the suite carries five families of authoring-sandbox assumptions the container does not satisfy by default — hardcoded loopback DSNs, hardcoded tool paths, a missing `git` binary, root-bypassed file permissions, and psql resolvable on PATH. §8's command alone answers 43 failed / 3 skipped; with the five repairs below it answers the full green matrix. **The durable fix was IMPLEMENTED 2026-12-25 in `docker/z-sandbox-backend.Dockerfile`** (the P273 ripgrep precedent): git (R3), the `/home/z/…/psql` link (R2's first half), the `/usr/bin/psql` vacate (R2's second half), and `ENV RUFF_CACHE_DIR=/tmp/ruff-cache` (R5) are all BUILD-TIME now. On a rebuilt image the per-recreate remainder is exactly: start the repo's own forwarder (R1 — one line), confirm the host `.venv` shim (R4), and run the suite unprivileged (class M). **On PRE-REPAIR images** the repairs below live only in the container's writable layer (and one on the host) — a `down`, `up --force-recreate`, or container restart WIPES them (R1's daemon dies with the container; `/tmp` is lost on recreate); re-apply after ANY recreate. The manual forms remain below for pre-repair images and as the classes' reference.

> **Repairs interact — apply ALL FIVE, then re-run the failing subset, never single tests.** R1 (forwarder) UNMASKS class N: with the forwarder up, a PATH-resolvable psql actually CONNECTS and `test_d2c` gets an auth-failure rc=1 instead of its required typed rc=2 "psql not found" — R2's PATH-move is required BECAUSE R1 exists. The 2026-12-25 triage loop (43 → 7 → 0 over the 19-file failing subset, ~3 min per pass) is the efficient shape.

### R1 — the loopback forwarder: 127.0.0.1:5432 → db:5432 AND 127.0.0.1:6379 → redis (fixes class J, 20 rows)

The p236/p226/p227/p224/p245 families hardcode `host=localhost port=5432` DSN literals at module level — `TEST_PG_HOST=db` never reaches them. Nothing listens on the api container's loopback 5432 (or 6379). **The repo's OWN forwarder bridges both** (`docker/z-sandbox-loopback-forwarder.py`, mounted read-only at `/repo/docker/` in the api container; the 6379 leg injects the Redis AUTH from `Z_SANDBOX_REDIS_PASSWORD`, so the hardcoded no-auth `redis://localhost:6379/1` test URLs also work):

```bash
sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py
# verify (bounded wait — the P225 lesson: a flat sleep races the bind):
for i in $(seq 1 15); do
  sudo docker exec z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null \
    && echo "forwarder listening (5432+6379)" && break; sleep 1
done
```

(2026-12-25 correction: this runbook's first edition embedded an ad-hoc 5432-only relay written to /tmp — the repo already shipped the better artifact above. Use it; one `docker exec -d` line, no heredoc, and the script itself survives recreates via the /repo mount.) If `z_sandbox_api` restarts, re-run the same `docker exec -d` line — the daemon dies with the container.

### R2 — psql: satisfy the hardcoded path AND vacate PATH (fixes class K's psql half, 12 rows + the 3 self-skip guards; class N, 1 row)

> **IMAGE-BAKED (2026-12-25):** on images rebuilt from the repaired `docker/z-sandbox-backend.Dockerfile`, both contracts ship at build — verify with the two check lines below and skip the manual move (it remains for pre-repair images).

Two contracts in tension: the p244/p263/p285/p286/p287 family invokes psql at the absolute authoring-sandbox path `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql`, while `test_d2c` requires that psql NOT be findable on a sanitized PATH (`shutil.which` must answer None). The Debian api image ships psql on PATH (`/usr/bin/psql` is a `pg_wrapper` symlink; the REAL binary is `/usr/lib/postgresql/17/bin/psql`). Satisfy both — move the real binary off PATH and symlink the hardcoded path at it:

```bash
sudo docker exec z_sandbox_api sh -c '
mkdir -p /opt/psql-bin
mv /usr/lib/postgresql/17/bin/psql /opt/psql-bin/psql   # the REAL binary
rm -f /usr/bin/psql                                      # the pg_wrapper symlink
mkdir -p /home/z/my-project/pg/root/usr/lib/postgresql/17/bin
ln -sf /opt/psql-bin/psql /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql
# verify both contracts:
command -v psql || echo "gone from PATH"                 # must print: gone from PATH
env PGPASSWORD=ledgersg_secret_to_change /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql \
  -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc "SELECT 1;"   # must print: 1
'
```

The `z_sandbox_db` container is NOT touched — its `psql`/`pg_isready` stay where the health contracts read them.

### R3 — install git (fixes class L, 1 row)

> **IMAGE-BAKED (2026-12-25):** the repaired Dockerfile's apt block ships git — the per-run `apt-get install` (which `run_z_sandbox_tests.sh` also does) no-ops on rebuilt images.

`test_root_artefact_census_p159` shells `git ls-files` (the image DOES carry `/repo/.git` — only the binary is missing):

```bash
sudo docker exec z_sandbox_api sh -c 'apt-get update -qq && apt-get install -y -qq git && git --version'
```

### R4 — host-side `apps/backend/.venv` symlink (fixes class K's ruff-venv half, 3 rows)

The lint gates p160/p178 invoke `BACKEND/.venv/bin/ruff` — a path that must exist **on the host**, because `/repo` is the host repo bind-mounted read-only (`../:/repo:ro`). The container's real venv is `/opt/venv`; a host-side symlink (gitignored — verified) resolves in-container to it:

```bash
ln -sfn /opt/venv /home/project/Ledger-SG/apps/backend/.venv
# verify from inside the container:
sudo docker exec z_sandbox_api /repo/apps/backend/.venv/bin/ruff --version   # ruff 0.15.2
```

The symlink dangles on the host itself — harmless (the host runs its own native venv elsewhere). If the host ever builds a REAL venv at that path, remove the symlink first so it does not shadow.

### R5 — RUFF_CACHE_DIR (fixes class K's cache half, 1 row)

`/repo` is read-only; ruff dies writing `/repo/.ruff_cache` (`os error 30`). **IMAGE-BAKED (2026-12-25):** the repaired Dockerfile carries `ENV RUFF_CACHE_DIR=/tmp/ruff-cache`, so every `docker exec` inherits it. For the unprivileged invocation keep an explicit nobody-owned dir (a root-owned cache dir would block a later `nobody` run): `-e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody` (already in §8's Phase-2 command). The lint-gate tests inherit `os.environ`, so it propagates.

### What is NOT a repair (self-healing)

- **Class M (chmod-000 unreadability, 3 rows)** — fixed by the Phase-2 `-u 65534:65534` invocation itself (root reads through mode-000; the unprivileged user does not).
- **Class O (fresh-volume residue dependency, 2 rows — `test_rung_v1_2_101_p295` d1c/d1d)** — the rows assume at least one committed organisation row in the test DB (the P226 class); a volume's FIRST-EVER suite run has none and fails them; the second consecutive run passes (run-1's committed substrate is the residue). The P51 two-consecutive-runs discipline covers them — no repair.

---

## 9. Step 6 — Run the web test suite

Run inside the `z_sandbox_web` container:

```bash
sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run > /tmp/web_vitest.log 2>&1; echo "WEB_EXIT=$?"; tail -6 /tmp/web_vitest.log
```

Timeout: allow up to 15 minutes (1374 tests across 169 files).

Baseline at `0086835c`: **1360 passed, 4 failed, 10 skipped**. The 4 failures are pre-existing Tailwind v4 CSS-compile environment issues (identical before and after rebuild) — out of scope for this procedure.

**2026-12-25 update (HEAD `90095249`, fresh rebuild): 1393 passed / 0 failed (169 files, 200s) — Category H CLEARED.** The 4 Tailwind CSS-compile failures did not recur on this image build; the class is environment-dependent, not deterministic (single-observation caveat). The manifest count (P298: 1393 / 169 files) is the observed number.

Pitfall: `npx vitest run` may fail if `node_modules` is stale after an image rebuild; the image build step should reinstall, but if the web container was reused, force `npm ci` inside the container first.

---

## 10. Step 7 — Run the e2e suite (optional)

The e2e suite (~8 min) was not executed in this round. Run it from the host against the mirror's exposed ports:

```bash
cd /home/project/Ledger-SG/apps/web
E2E_API_URL=http://127.0.0.1:8000 npx playwright test --workers=1
```

Expected: 86 tests (15 always + 71 backend-gated), all passing against the live stack. Serial contract (`--workers=1`) is required — do not parallelize e2e against the mirror.

**2026-12-25 addendum (HEAD `90095249`) — the split-host tunnel posture INVALIDATES the browser e2e lane:**

- **The structural constraint:** with the external-domain overrides applied (the auto-logout fix — `NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop`, `session_hint Domain=.jesspete.shop`), a host-launched browser visiting `http://localhost:3000` CANNOT read the session-hint cookie (it is scoped to `.jesspete.shop`) — every page reload bounces to `/login`, BY DESIGN of the split-host topology. The 71 backend-gated browser specs are therefore invalid against THIS deployment posture; a full e2e run requires the loopback posture (a deployment built WITHOUT the external overrides). The CI `e2e-live` lane remains the authoritative gate for this class.
- **Host-tooling observations (secondary, this host):** `apps/web/node_modules/.bin/playwright` is a dangling symlink and the ESM loader errors with `Received protocol 'bun:'` (a host shim artifact) — do not misdiagnose these as deployment failures. The playwright config's `webServer` block would also spawn a second `npm run dev` on :3000, conflicting with the container's web service.

---

## 11. Individual service checks

| Service | Check command | Expected |
|---------|--------------|----------|
| `z_sandbox_db` (Postgres 17) | `sudo docker exec z_sandbox_db pg_isready` | accepting connections |
| `z_sandbox_db` census | psql count queries (§6) | 48 objects / 158 policies |
| `z_sandbox_redis` (Redis 7) | `sudo docker exec z_sandbox_redis redis-cli -a ledgersg_redis_dev_password ping` | PONG |
| `z_sandbox_api` (Django) | `curl http://127.0.0.1:8000/api/v1/health/` | healthy JSON |
| `z_sandbox_web` (Next.js) | `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3000/` | 200 |

---

## 12. Database initialization details

### Dev database: `ledgersg_dev`
- Loaded by `docker/docker-initdb/01-schema.sql` from `apps/backend/database_schema.sql` on first boot.
- Served by the `z_sandbox_db` container on host port 5432.
- The API/celery/beat services connect as `ledgersg_app` (least-privilege role, FORCE RLS applies).
- Census contract: 48 domain objects / 158 RLS policies.

### Test database: `test_ledgersg_dev`
- Created and loaded with the same schema by `02-test-db.sh` on first boot (P62 both-databases doctrine).
- pytest-django targets it via `DB_NAME` (default `test_ledgersg_dev` in `config/settings/testing.py`).
- pytest-django cannot create tables for `managed=False` models — the schema must be pre-loaded via psql (done by initdb).
- Census contract: 48 domain objects / 158 RLS policies.
- Rung-history stamp: must carry `applied_by='initdb-apply'` for the current schema version (P263/P244 gate). Re-apply with `scripts/_stamp_schema_rung.py` if missing.

### Schema version
Check the banner in `apps/backend/database_schema.sql`:

```bash
grep -m1 -oE 'Version:[[:space:]]+[0-9]+\.[0-9]+\.[0-9]+' apps/backend/database_schema.sql
```

The initdb chain echoes `schema file version: vX.Y.Z` into `docker compose logs db`.

---

## 13. Errors and failures encountered this round — and workarounds

All failures below were observed in the mirror run at HEAD `0086835c` and are documented so the next agent does not repeat the debugging.

### Category A — Container networking (psycopg DSN)
**Error:** `psycopg.OperationalError: connection to server at "127.0.0.1", port 5432 failed: Connection refused`

**Root cause:** Tests inside the `z_sandbox_api` container construct loopback DSNs with `_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")`. Inside the container, Postgres is reachable at the Docker service name `db:5432`, not `127.0.0.1`.

**Affected tests:** `test_reminder_rls_p177`, `test_settlement_cash_linkage_p245`, `test_beat_rls_discovery_p174` (4), `test_journal_insert_seal_p224::test_t11`, etc. (~10 tests).

**Workaround:** Run pytest with `TEST_PG_HOST=db`. This is an invocation fix, not a code change (defaulting to `db` would break local dev where Postgres is at `127.0.0.1`).

**2026-12-25 addendum (HEAD `90095249`):** `TEST_PG_HOST=db` is necessary but NOT sufficient — the p236/p226/p227/p224/p245/p244-`_live` families hardcode `host=localhost` DSN literals at module level and never read the env var (20 of that round's 43 failures). The complete fix is §8a's R1 forwarder. See Category J.

### Category B — RLS / tenant context
**Error:** `psycopg.errors.InsufficientPrivilege: new row violates row-level security policy for table "role"` (and similar for other TenantModel tables)

**Root cause:** `tests/conftest.py` creates orgs/users/roles via the ORM but never executes `SET LOCAL app.current_org_id = ...` / `SET LOCAL app.current_user_id = ...` at the DB level. Under `FORCE ROW LEVEL SECURITY` on TenantModel tables, inserts fail without the GUC context that `TenantContextMiddleware` sets at runtime.

**Affected tests:** ~25 security/RLS tests (`test_audit_log_insert_policy_p64`, `test_audit_log_secdef_writers_p65`, `test_mfa_rls_select_policies_p160`, `test_mfa_rls_write_policies_p147`, `test_app_role_lane_p276` (9), `test_app_role_full_family_p277` (7), `test_rls_fail_closed_p95` (4), `test_journal_db_invariants_p236` (8), etc.).

**Workaround:** Code fix — add an opt-in `tenant_context` fixture to `tests/conftest.py` that sets the two GUCs inside `transaction.atomic()` (P88 token/finally discipline). Do **not** make it autouse; tests that assert RLS deny-by-default (e.g. `test_rls_fail_closed_p95::test_null_context_reads_zero_organisation_rows`) must run without context.

**P297 addendum (2026-12-23, the authoring sandbox's empirical validation):** the root cause above is NOT a conftest gap — the baseline mirror run inherited `DB_USER=ledgersg_app` from the api container's env (the compose's `x-dev-env` anchor), so the suite ran as the serving role (under FORCE RLS, without the test-setup privileges — the same cause as Category G). Verified: the same test file errors as `ledgersg_app` and passes 7/7 as `DB_USER=ledgersg`. The `tenant_context` fixture is NOT adopted (the suite's contract is the superuser invocation; see the PR doc's §6 validation verdict). The fix is the §8 command's explicit `-e DB_USER=ledgersg -e DB_PASSWORD=…`.

### Category C — Scripts lint
**Error:** `the scripts/ tree fails the default-profile gate — fix the mechanical classes`

**Root cause:** `ruff check scripts/` passes locally (exit 0) but the container's ruff flags mechanical classes (E501 line length, etc.).

**Affected tests:** `test_scripts_tree_lint_p161`, `test_scripts_gate_honesty_p178`, `test_lint_gate_honesty_p160` (~3 tests).

**Workaround:** Code fix — `ruff check --fix scripts/ && ruff format scripts/`, then verify `make lint-scripts` exits 0 inside the container. Review the diff before committing.

**P297 addendum:** not reproducible under the repo-pinned ruff 0.15.2 (pyproject:84 — the same version the mirror image builds); the three tests pass 10/10 at HEAD in the authoring sandbox. `ruff --fix` is NOT adopted (no source debt to fix). Treat a container recurrence as an environment/invocation item — verify `make lint-scripts` inside the container at the pinned version.

### Category D — Rung history stamp
**Error:** `test_schema_rung_history_p244.py` expects `applied_by='initdb-apply'` on the test DB.

**Root cause:** The initdb chain stamps `ledgersg_dev` but `test_ledgersg_dev` may not carry the `initdb-apply` provenance row for the current schema version. The P244/P263 gate reads this row.

**Affected tests:** `test_schema_rung_history_p244` (7 tests: a1–a7), plus `test_migration_*` suite (~15 tests).

**Workaround:** Invocation fix — re-apply the stamp to `test_ledgersg_dev`:
```
python scripts/_stamp_schema_rung.py --db test_ledgersg_dev --version vX.Y.Z --applied-by initdb-apply
```
Or re-run the initdb chain against the test DB.

### Category E — Dashboard cache (Redis)
**Error:** Redis connection failures / cache miss when inside the container.

**Root cause:** Testing settings default `TEST_REDIS_URL` to `redis://localhost:6379/1` (no password). Inside the container, Redis is at `redis:6379` with `Z_SANDBOX_REDIS_PASSWORD`.

**Affected tests:** `test_dashboard_cache.py` (10 tests).

**Workaround:** Invocation fix — `TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1`.

### Category F — DJANGO_SETTINGS_MODULE / STATIC_ROOT
**Error:** `OSError: [Errno 30] Read-only file system: '/repo/apps/backend/staticfiles'`

**Root cause:** Compose env sets `DJANGO_SETTINGS_MODULE=config.settings.development`, so `STATIC_ROOT` points into the read-only `/repo` checkout; the `_static_root_present` session fixture tries `mkdir` and fails.

**Workaround:** Override to `config.settings.testing`, which rebinds `STATIC_ROOT` to the host tempdir (P295 doctrine).

### Category G — Permission posture
**Error:** `permission denied for schema core` / `permission denied for table auth_permission`

**Root cause:** `ledgersg_app` had only USAGE on domain schemas and no CRUD on Django framework tables. pytest-django's test-DB setup needs CREATE + table privileges.

**Workaround:** One-time GRANT of CREATE on all schemas and ALL PRIVILEGES on all tables/sequences to `ledgersg_app` on both DBs, then restore the §15 restrictive posture (revoke DELETE on append-only/audit/reference tables, revoke INSERT/UPDATE/DELETE on reference tables). This was an environment repair, not a code change.

### Category H — Web Tailwind v4 CSS compile (pre-existing)
**Error:** 4 vitest failures + setup failures related to Tailwind v4 `compile()` / Vite transform.

**Root cause:** Pre-existing environment issue, identical before and after the rebuild.

**Workaround:** Out of scope for this procedure. Documented so the next agent does not treat it as a regression.

**2026-12-25 addendum (HEAD `90095249`):** CLEARED — the fresh image rebuild answered **1393 passed / 0 failed (169 files)**; the 4 CSS-compile failures did not recur. The class is environment-dependent (identical before and after the 2026-12-23 rebuild, absent on the 2026-12-25 one) — single-observation caveat, do not delete the category.

### Category I — `ledgersg_app` missing SELECT on `core.app_user` (login 500)
**Error:** `POST /api/v1/auth/login/` returns `HTTP 500 {"error":{"code":"internal_error","message":"An internal server error occurred"}}` for both wrong credentials and non-existent emails — instead of `401 invalid_credentials`.

**Root cause:** `core.app_user` is created at line 320 of `database_schema.sql`, but `ALTER DEFAULT PRIVILEGES ... GRANT SELECT ... ON TABLES TO ledgersg_app` runs at line 5226. Since `ALTER DEFAULT PRIVILEGES` only applies to **future** tables, `core.app_user` (created before line 5226) never received `SELECT` for `ledgersg_app`. The API connects as `ledgersg_app`, so `AppUser.objects.filter(email=...)` raises `psycopg.errors.InsufficientPrivilege: permission denied for table app_user`. This `ProgrammingError` is not a `LedgerSGException`, so `custom_exception_handler` returns a generic 500 instead of the typed 401.

**Affected tests/flows:** All login attempts (`/api/v1/auth/login/`) through the API — both local (`http://127.0.0.1:8000`) and via Cloudflare (`https://ledgersg-api.jesspete.shop`). Also any other endpoint that reads `core.app_user`.

**Workaround:** Grant SELECT on `core.app_user` (and any other missing tables) to `ledgersg_app` on both databases:
```sql
GRANT SELECT ON core.app_user TO ledgersg_app;
```
Run against both `ledgersg_dev` and `test_ledgersg_dev`. To find all missing tables:
```sql
SELECT schemaname, tablename FROM pg_tables
WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit')
  AND tablename NOT LIKE 'pg_%'
  AND NOT EXISTS (
    SELECT 1 FROM information_schema.table_privileges tp
    WHERE tp.table_schema = pg_tables.schemaname
      AND tp.table_name = pg_tables.tablename
      AND tp.grantee = 'ledgersg_app'
      AND tp.privilege_type = 'SELECT'
  );
```

**Code fix (PR-worthy):** Add `GRANT SELECT ON core.app_user TO ledgersg_app;` to `apps/backend/database_schema.sql` after the table creation block (after line ~525, before the `ALTER DEFAULT PRIVILEGES` block at line 5226). This ensures fresh schema loads include the grant. See PR-2 (`docs/z_sandbox_mirror_test_PR-2_to_validate_and_merge.md`).

**P297 addendum (2026-12-23, the authoring sandbox's empirical validation):** the mechanism claim above is DISPROVEN — the schema's unconditional blanket grant (`GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA core, coa, gst, journal, invoicing, banking TO ledgersg_app`, at ~5203, present since the repo's origin) covers `core.app_user` and every other existing table on EVERY fresh load. A scratch fresh-load probe of the current schema file measures ledgersg_app holding SELECT+INSERT+UPDATE on app_user and ZERO tables missing SELECT (the missing-tables query above returns an empty set). The observed gap on this volume came from the Category G repair's own "restore §15 posture" step over-revoking. The owner's explicit grant (a475d0c4) stays as harmless belt-and-braces; the ~20-tables follow-up audit is DROPPED (disproven). See PR-2's validation verdict.

**P298 addendum (2026-12-25):** the a475d0c4 explicit grant was subsequently REVERTED at `4862665f` — the line at schema-line ~365 ran BEFORE `CREATE ROLE ledgersg_app` (~5160), breaking every fresh `ON_ERROR_STOP=1` load (reports `2026-12-23_1`'s LSG-M01 / `_2`'s history audit). HEAD carries NO early grant (the verification table's row is the truth) — and none is needed: the blanket grant's coverage (the fresh-load probe above) stands on every fresh load. The belt-and-braces framing is historical (the P297-era text above); the current posture is the reverted, fresh-load-safe one.

### Categories from the 2026-12-25 mirror-rebuild round (HEAD `90095249`) — classes J–O

The 2026-12-25 round re-ran the full cycle on a purged volume. With the §8 command correctly applied (`DB_USER=ledgersg` — the session_601 pitfall's own prescription), the suite still answered **43 failed / 5078 passed / 3 skipped**. All 43 decompose into the six classes below — none is a code regression; every fix is invocation/environment-side (the §8a runbook). The per-class affected-test lists are exhaustive (parsed from the run's failure log, not estimated).

### Category J — Hardcoded loopback DSNs (20 rows)
**Error:** `psycopg.OperationalError: connection to server at "127.0.0.1", port 5432 failed: Connection refused`

**Root cause:** the raw-connection test families hardcode their DSNs as module-level literals — `_DSN = "host=localhost port=5432 dbname=test_ledgersg_dev user=ledgersg password=…"` (test_journal_db_invariants_p236) and the same shape across the family — so `TEST_PG_HOST=db` (Category A's fix) never reaches them. Nothing listens on the api container's loopback 5432.

**Affected tests (20):** `test_journal_db_invariants_p236` (b1, b1c, b2, b2c, b3, b3c, b3d), `test_journal_year_tenancy_seal_p226` (control, n4, n5), `test_posting_txid_immutability_p227` (all 3), `test_journal_insert_seal_p224` (t11), `test_settlement_cash_linkage_p245` (a1), `test_schema_rung_history_p244` (a1, a3, a4, a5 — the `_live()` reads), `test_migration_machinery_p285` (f4b — the stamper's loopback DSN reached through the PATH-found psql).

**Workaround:** §8a's R1 forwarder (invocation fix — defaulting the DSNs to `db` in code would break local dev).

### Category K — Authoring-sandbox tool paths + the read-only /repo (16 rows)
**Error:** three distinct signatures — (a) `FileNotFoundError: '/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql'`, (b) `FileNotFoundError: '/repo/apps/backend/.venv/bin/ruff'`, (c) ruff `os error 30 (Read-only file system)` writing `/repo/.ruff_cache`.

**Root cause:** the psql-invoking families (p244, p263, p285, p286, p287) and the lint gates (p160, p161, p178) reference the AUTHORING sandbox's absolute paths; `/repo` is the host repo bind-mounted `:ro` (`../:/repo:ro`), so ruff can neither find a venv nor write its cache in-tree.

**Affected tests (16):** psql path (12): `test_schema_rung_history_p244` (a2, a7), `test_migration_runner_p263` (f5a, f5b), `test_migration_machinery_p285` (f3b), `test_migration_machinery_tail_p286` (c1, c1b, c2b, c3b), `test_migration_machinery_visibility_p287` (b1, b1b, b6). ruff venv path (3): `test_lint_gate_honesty_p160` (both rows), `test_scripts_gate_honesty_p178`. ruff cache (1): `test_scripts_tree_lint_p161`.

**Workaround:** §8a's R2 (psql move + symlink), R4 (host-side `.venv` symlink), R5 (`RUFF_CACHE_DIR`).

### Category L — Missing git binary (1 row)
**Error:** `FileNotFoundError: [Errno 2] No such file or directory: 'git'`

**Root cause:** `test_root_artefact_census_p159` shells `git ls-files` from the repo root; the api image ships no git (the image DOES carry `/repo/.git` — only the binary is missing).

**Affected tests (1):** `test_root_artefact_census_p159::test_every_root_entry_is_known`.

**Workaround:** §8a's R3 (`apt-get install -y git` in the api container).

### Category M — Root execution reads through mode-000 (3 rows)
**Error:** `Failed: DID NOT RAISE CommandError` (p288, p289); `AssertionError: the unreadable final lands in the errors arm … assert 0 == 1` (p292).

**Root cause:** the three rows chmod a file/directory to `000` and require the read to FAIL; the suite ran as root inside the container, and root reads through mode-000 — the "unreadable" row stays readable, so no error is raised and the errors arm stays empty. The authoring sandbox runs the suite unprivileged, so the rows are green there by environment, not by code.

**Affected tests (3):** `test_retention_purge_recovery_p288::test_a2c_an_unreadable_row_never_aborts_the_walk`, `test_reconciliation_honesty_p289::test_a4a_a_permission_walled_final_answers_unverifiable`, `test_the_verdicts_evidence_p292::test_a4_the_unreadable_finals_sibling_is_not_debris`.

**Workaround:** run the suite unprivileged — §8 Phase 2's `-u 65534:65534` (`nobody`). Verified: all three pass as `nobody`, fail as root. **2026-12-25 (post-run):** `docker/run_z_sandbox_tests.sh`'s pytest leg now carries the same invocation (its `-u 65534` + `HOME=/tmp` + a nobody-owned ruff cache) — the orchestrator path and this manual path are aligned; verified end-to-end through the orchestrator itself (`--skip-build --skip-up --backend-only` → `backend: PASS`, 5135/0/0).

### Category N — psql on PATH breaks the missing-psql contract (1 row)
**Error:** `AssertionError: the missing-psql shape must answer the typed exit 2 (got rc=1; stdout='…the pre-flight ledger read FAILED…')`

**Root cause:** `test_d2c` sanitizes the environment (`PATH=/usr/bin:/bin`, `PG_BIN=/nonexistent/psql-binary`) and requires the applier to answer the TYPED exit-2 "psql not found". The Debian api image ships psql findable on PATH, so the applier's `shutil.which` fallback finds a real binary and CONNECTS instead — answering rc=1 (a ledger-read refusal) whether or not the R1 forwarder is up (without it: connection refused; with it: `password authentication failed`).

**Affected tests (1):** `test_rung_v1_2_100_p294::test_d2c_the_missing_psql_answers_the_typed_refusal`.

**Workaround:** §8a's R2 moves psql OFF the api container's PATH (the absolute `/home/z` path still works for the class-K families). NOTE: R2's PATH-move is required BECAUSE R1 exists — the repairs interact; apply all five.

### Category O — Fresh-volume committed-residue dependency (2 rows)
**Error:** `Failed: the fixture must guarantee at least one org` (d1c); `IndexError: list index out of range` at `org_id = anchor[0][0]` (d1d).

**Root cause:** the two rows read `SELECT id FROM core.organisation LIMIT 1` through Django's own connection and assume at least one COMMITTED organisation row exists in the test DB — the P226 residue class. A volume's FIRST-EVER suite run has no committed residue (TestCase rollback leaves nothing behind), so the rows fail once; every subsequent run passes (the first run's committed substrate is the residue).

**Affected tests (2):** `test_rung_v1_2_101_p295::test_d1c_the_duplicate_completion_refuses`, `test_rung_v1_2_101_p295::test_d1d_the_non_recovery_action_coexists`.

**Workaround:** none needed — self-healing on the second consecutive run (the P51 two-consecutive-runs discipline).

### The 3 skipped rows of the raw first run — also environment, not code
The raw run's `3 skipped` are the `Path(psql).exists()` self-skip guards defaulting to the same `/home/z/…/psql` path: `test_apply_family_alignment_p295::test_f1b_the_wrapper_answers_the_all_ahead_exit_3` and `test_f1c_the_wrapper_proceeds_on_a_newer_rung`, and `test_rung_v1_2_100_p294::test_d2d_the_stamper_accepts_the_binary_path_convention`. They SKIPPED before §8a's R2 (path absent) and ran green after it — the runbook turns 43F/3S into 0F/0S.

### Categories from the 2026-12-25 tunnel-hang round — class R

(Restored from the round's working copy per the P302-wave editorial split — the compact canonical form; the detailed narrative also lives in the `allowedDevOrigins` comment at the fix site.)

### Category R — Next 16's dev-origin protection vs the tunnel host (the silent unhydrated hang)
**Error:** through the tunnel, `https://ledgersg.jesspete.shop/dashboard/` loads its shell (the server-rendered spinner + the toaster region) and HANGS forever — no client mount, zero API requests, no console errors. The same container via `http://localhost:3000/` boots perfectly (the localhost browser even calls the external API with passing CORS preflights). The backend is NOT the suspect: tunnel login → `/auth/me/` → the orgs list → dashboard metrics all stay 200 and fast.

**Root cause:** Next 16's dev server blocks cross-origin dev-resource requests from origins not in `allowedDevOrigins` (next.config.ts). The web container's log names it exactly: `⚠ Blocked cross-origin request to Next.js dev resource /_next/hmr from "ledgersg.jesspete.shop"` — plus `/_next/webpack-hmr` (the HMR websocket) and `/__nextjs_font` (the 403 font). With the HMR handshake blocked, the app never hydrates: the server-rendered spinner sits forever, the AuthProvider never mounts, no fetch ever fires. Same-origin chunks still load (script tags carry no Origin header), so the network log looks healthy — the silent-hang signature that reads deceptively like a backend outage. The repo had carried `allowedDevOrigins: ["127.0.0.1"]` since P16; the tunnel host was never in it.

**First probe when the signature appears:** `sudo docker logs z_sandbox_web 2>&1 | grep -i Blocked` — the dev server names the blocked origin itself.

**Fix (2026-12-25, applied at source):** `apps/web/next.config.ts` → `allowedDevOrigins: ["127.0.0.1", "ledgersg.jesspete.shop"]`, with the finding documented in the config comment. A code/config fix, not an env knob (the web dev server runs from the IMAGE tree `/app`, not `/repo`): repo edit + the rebuilt/baked web image. **⚠ Before any web-image rebuild, verify the tree's `next.config.ts` carries the tunnel host — a tree without it reproduces the hang on the tunnel origin.** Dev-only — production builds ignore `allowedDevOrigins`.

**Verification (agent-browser through the tunnel):** /dashboard/ hydrates → the /login redirect → UI login → dashboard renders; a full reload stays authenticated (the auto-logout fix's contract holds); fresh anonymous sessions correctly land on /login.

### Categories from the 2026-12-27 full-rebuild round — classes S, T, U, V, W, X

**Round context:** the purge → no-cache rebuild → re-test cycle at HEAD `19488037` (manifest 5293 backend / 1395 web / 86 e2e / badge 6774; schema rung v1.2.103). The first suite run on the fresh volume answered 4 failed / 5289 passed; after the three fixes below, **5293 / 0 / 0**.

### Category S — the period_lock bool-onto-QuerySet reassignment (a real strict-mypy regression, fixed at source)
**Error:** `tests/security/test_mypy_slice_p235.py` m1 + m2 fail — the tests-tree mypy ratchet answers `RATCHET FAIL (tests) — 3429 errors > the pinned 3428 (+1)` and the per-file gate reports `apps/gst/services/period_lock.py:80: error: Incompatible types in assignment (expression has type "bool", variable has type "QuerySet[GSTReturn, GSTReturn]")`.
**Root cause:** the P314-era commit added `locked = locked.exists()` — reassigning a `bool` onto a variable mypy has already fixed as a `QuerySet`. A genuine violation of the project's own strict-typing doctrine ("the pin may never move up — fix the regressions"), surfaced by the container's freshly-resolved pinned toolchain.
**Fix (at source — the ratchet's own sanctioned action):** split the names — keep `locked` for the QuerySet, give the boolean its own name: `is_locked = locked.exists(); if is_locked:`. **⚠ The p314 a2b row pins the source VERBATIM** (`assert "locked = locked.exclude(id=exclude_return_id)" in source`) — a rename that touches the pinned line trades one failure for another; the `is_locked` shape satisfies both mypy and the pin. Runtime-equivalent; the tests read from the live `/repo` mount so no rebuild is needed.

### Category T — the production key-custody denylist vs the mirror's known-default SECRET_KEY
**Error:** `tests/security/test_csp_enforced_p97.py::test_the_production_profile_enforces_csp` fails with `ImproperlyConfigured: SECRET_KEY must be set to a strong random value (>= 50 chars) in production`.
**Root cause:** the P310 key-custody work added a denylist of known-default/published SECRET_KEY literals to `config/settings/production.py`; the mirror's compose carries exactly such a fallback for the DEV stack, and the p97 row imports the production profile to assert its CSP — the boot guard correctly refuses. Environment-shaped by design: the authoring sandbox's ambient key is a strong random value.
**Fix (invocation):** export a strong `SECRET_KEY` on the pytest exec — `-e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ` (decouple reads os.environ first; the value signs nothing that outlives the run — the testing settings mint and verify their own tokens within it). Carried by §8 and the runner.

### Category U — git's dubious-ownership refusal under the unprivileged uid
**Error:** `tests/security/test_populated_upgrade_drill_p313.py::test_a1_the_baseline_resolves_to_the_previous_rung` fails with `SystemExit: 2` from the `git -C /repo show …` subprocess — `fatal: detected dubious ownership in repository at '/repo'`.
**Root cause:** the drill resolves its baseline rung from git history; the unprivileged pytest posture (uid 65534, class M) reads a `/repo` owned by the host user, and git's safe.directory guard refuses foreign-owned repos with exit 2.
**Fix (invocation — no file writes needed):** pass the exception through git's env-var config channel — `-e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo`. Carried by §8 and the runner.

### Category V — the full-tax-invoice supplier-address gate vs the sanity script's address-less org
**Error:** the §18 sanity check fails at Approve invoice — `HTTP 400: A full tax invoice (total incl. GST above S$1,000) requires the supplier's address` — and Receive payment cascades (the allocation refuses the DRAFT invoice).
**Root cause:** the P310 document-truths wave added the IRAS full-tax-invoice arm — approving a >S$1,000 invoice requires the org's own address. The sanity script's DB-setup org carries none, and the address CANNOT ride the create payload (the OrganisationCreateSerializer takes no address fields — they are UPDATE-only; a create-payload address is the accepted-then-dropped silent no-op class).
**Fix (script):** the sanity script's step 5 now rides the idempotent `PATCH /api/v1/{org_id}/` with `address_line_1` — the same canonical shape the substrate bootstrap's step-2 landed for this exact gate. Keeps the 10-step contract; the pass message names both actions.

### Category W — the sanity script's planted-hash drift (and the lockout-counter reset idiom)
**Error:** after any change to the script's `DEMO_PASSWORD`, login answers `invalid_credentials` forever — even though the DB-setup step "passed".
**Root cause (two layers):** (1) the script planted a FIXED pbkdf2 hash literal while the login step read `DEMO_PASSWORD` — the seeded hash and the attempted password drifted apart silently; (2) the first fix attempt (a stdlib `_django_password_hash` helper) computed the digest over the DECODED raw salt bytes — Django's `check_password` derives over `salt.encode()`, the stored field string's own bytes, so the generated hash still failed validation.
**Fix (script):** the helper generates `pbkdf2_sha256$<iters>$<salt>$<hash>` with the digest over `salt.encode()`, and the INSERT upserts `_django_password_hash(DEMO_PASSWORD)` — planted hash and login password can never drift again. Validated against the container's own `check_password` before the re-run. **Companion idiom:** re-seeding after failed logins leaves `failed_login_attempts` elevated (the P194 lockout ladder) — reset with the runner's unlock line (`UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'`) before re-testing. The tunnel-UAT canonical password is `demo1234pass`.

### A note on the Next dev-tools "01 Issue" badge after a rebuild (2026-12-28, expected-transient)
After any purge/rebuild, a browser that carries the PREVIOUS stack's `session_hint` + `refresh_token` cookies answers one dead refresh: `/api/v1/auth/refresh/` 401 (the token no longer exists in the fresh DB) → `doRefreshToken`'s console.error (the P56 single-dead-refresh design) → the Next dev overlay counts it as "01 Issue". **This is the documented dead-session path working, not a defect** — the client clears auth, lands on /login, and the badge clears after the next successful login. Probe when it appears: `docker logs z_sandbox_web | grep -A1 "Token refresh failed"` — the stack names the 401 itself; a fresh login then reload renders the badge clean (verified 2026-12-28).

### Category X — the .env contingency lane (standing host posture, first hit 2026-12-26)
**Error:** `tests/security/test_pg_seam_completeness_p308.py` answers `SKIPPED — no sandbox .env — the contingency lane` and the suite lands one short (5238+1S at the P309 manifest; 5292+1S at P317).
**Root cause:** the p308 substrate-env row requires `apps/backend/.env` to exist — the native-authoring-sandbox convention (verbatim from `.env.example`) — and a fresh host checkout carries none. The row's skip is its sanctioned contingency lane, but the ZERO-SKIP contract wants the file.
**Fix (host, once per checkout):** `cp apps/backend/.env.example apps/backend/.env` — gitignored, so the tree stays clean. Both `.env`-sensitive families (p308, p234) are self-adapting "host carries .env → expect the .env row" lanes; the running api container is unaffected (it serves from `/app`, `.env` is dockerignored, and compose env vars take decouple precedence anyway).

---

## 14. Potential pitfalls — and how to add new ones

This section is a template for the next agent to record new failure classes. When you encounter a new error:

1. **Capture the error** (test name + full traceback).
2. **Classify** it into one of the categories above (A–I) or add a new category letter.
3. **Document** root cause, affected tests, and workaround (code fix vs invocation fix).
4. **Add** a row to the table below and a subsection under §13.

| # | Category | Symptom | Root cause | Affected tests | Fix type | Workaround |
|---|----------|---------|------------|----------------|----------|------------|
| A | Container networking | psycopg connection refused | DSN defaults to 127.0.0.1 inside container | ~10 RLS/live-db tests | Invocation | `TEST_PG_HOST=db` |
| B | RLS / tenant context | row violates RLS policy | P297-verified: the pytest run inherited `DB_USER=ledgersg_app` from the api container's env (compose `x-dev-env` line 32) — the serving role runs under FORCE RLS without the GUC context; NOT a conftest gap (the canonical `DB_USER=ledgersg` superuser invocation passes 7/7 on the same file) | ~25 security tests | Invocation (the §8 command's `-e DB_USER=ledgersg`) | never drop the `-e DB_USER=ledgersg -e DB_PASSWORD=…` overrides; `run_z_sandbox_tests.sh:356` sets them |
| C | Scripts lint | ruff mechanical findings | P297-verified: not reproducible under the pinned ruff 0.15.2 (pyproject:84 — the same version the image builds); the container run's class was environment/invocation | ~3 scripts tests | Invocation | verify with `make lint-scripts` inside the api container at the pinned version |
| D | Rung history stamp | applied_by mismatch | test DB not stamped | test_schema_rung_history_p244 | Invocation | `scripts/_stamp_schema_rung.py` |
| E | Dashboard cache | Redis connection failure | wrong URL/password inside container | test_dashboard_cache.py | Invocation | `TEST_REDIS_URL` with password |
| F | Settings module | Read-only file system | STATIC_ROOT in read-only checkout | _static_root_present fixture | Invocation | `DJANGO_SETTINGS_MODULE=config.settings.testing` |
| G | Permission posture | permission denied for schema/table | P297-verified: the same `DB_USER=ledgersg_app` inheritance as row B (the serving role lacks the test-setup privileges by design); a fresh schema load grants the full §15 serving posture (the blanket GRANT ON ALL TABLES at ~5203) — the earlier restore-§15-posture repair on this volume over-revoked | test-DB setup | Invocation | the §8 command's `-e DB_USER=ledgersg`; NEVER run the suite as ledgersg_app |
| H | Web Tailwind v4 | vitest CSS compile failures | pre-existing env issue | 4 web tests | Out of scope | N/A |
| I | `ledgersg_app` missing SELECT on `core.app_user` | login returns 500 `internal_error` instead of 401 | P297-verified: the ALTER DEFAULT PRIVILEGES mechanism claim is disproven — the blanket GRANT ON ALL TABLES IN SCHEMA core,… at ~5203 covers app_user on every fresh load (a scratch fresh-load probe measures SELECT+INSERT+UPDATE present, ZERO tables missing SELECT); the observed gap was this volume's own row-G posture-restore over-revoke | `/api/v1/auth/login/` all flows | Closed (P298 reconciliation: the a475d0c4 grant was REVERTED at 4862665f — it broke fresh loads (the role postdates the grant site); no grant is needed, the blanket coverage stands; the verification table's "Absent — correctly reverted" is the HEAD truth) | none — rebuild from a clean volume and the fresh-load posture is correct |

| J | Hardcoded loopback DSNs | `Connection refused` at 127.0.0.1:5432 | module-level `_DSN` literals (`host=localhost`) never read `TEST_PG_HOST`; nothing listens on the api container's loopback | 20 rows (p236×7, p226×3, p227×3, p224 t11, p245 a1, p244×4, p285 f4b) | Invocation | §8a R1 forwarder (127.0.0.1:5432 → db:5432) |
| K | Authoring-sandbox tool paths + ro `/repo` | `FileNotFoundError` `/home/z/…/psql` / `.venv/bin/ruff`; ruff EROFS cache write | absolute authoring-sandbox paths hardcoded in the psql + lint-gate families; `/repo` is `../:/repo:ro` | 16 rows (12 psql-path, 3 venv-ruff, 1 ruff-cache) | Invocation | §8a R2 + R4 + R5 |
| L | Missing git binary | `FileNotFoundError: 'git'` | api image ships no git (`/repo/.git` IS present) | p159 census (1) | Invocation | §8a R3 apt-get install git |
| M | Root reads through mode-000 | `DID NOT RAISE CommandError` / empty errors arm | the chmod-000 unreadability rows need an unprivileged reader; the container runs root by default | p288 a2c, p289 a4a, p292 a4 (3) | Invocation | §8 Phase 2 `-u 65534:65534` |
| N | psql on PATH breaks d2c | rc=1 ledger-read refusal instead of the typed rc=2 | Debian image ships psql on PATH; `shutil.which` finds it under the sanitized PATH | p294 d2c (1) | Invocation | §8a R2 PATH-move (required BECAUSE R1 exists — repairs interact) |
| O | Fresh-volume committed-residue dependency | `the fixture must guarantee at least one org` / `IndexError` | the rows assume committed org rows in the test DB (P226 class); a volume's first-ever run has none | p295 d1c, d1d (2) | Self-healing | the second consecutive run passes (P51 discipline) |
| R | Next 16 dev-origin protection vs the tunnel host | the tunnel /dashboard/ shell loads then hangs forever — no client mount, zero API calls, no console errors | the dev server blocks `/_next/hmr` + `/_next/webpack-hmr` + `/__nextjs_font` from hosts not in `allowedDevOrigins` → the HMR handshake dies → the app never hydrates | the whole tunnel web origin | Fixed at source | `allowedDevOrigins: ["127.0.0.1", "ledgersg.jesspete.shop"]` in next.config.ts (2026-12-25) — repo + baked image; VERIFY the tree carries it before any web rebuild; probe: `docker logs z_sandbox_web \| grep -i Blocked`; verified end-to-end via agent-browser |
| S | bool-onto-QuerySet reassignment in period_lock.py | mypy ratchet `3429 > 3428 (+1)`; p235 m1/m2 fail | the P314-era `locked = locked.exists()` reassigns a bool onto a QuerySet-typed variable — a strict-mypy regression | p235 m1+m2 (2), + the p314 a2b pin constrains the fix shape | Fixed at source | `is_locked = locked.exists()` — preserves the a2b verbatim pin `locked = locked.exclude(id=exclude_return_id)`; no rebuild (tests read /repo) |
| T | production key-custody denylist vs the mirror's SECRET_KEY | `ImproperlyConfigured: SECRET_KEY must be set to a strong random value` at p97 | the P310 denylist refuses the known-default literals the dev compose carries; p97 imports the production profile | test_csp_enforced_p97 (1) | Invocation | `-e SECRET_KEY=<strong value>` on the pytest exec (env-first decouple); carried by §8 + the runner |
| U | git dubious ownership under uid 65534 | drill `SystemExit: 2` — `fatal: detected dubious ownership in repository at '/repo'` | the p313 populated-upgrade drill shells `git -C /repo show` in the unprivileged posture; safe.directory refuses foreign-owned repos | test_populated_upgrade_drill_p313 a1 (1) | Invocation | `-e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo`; carried by §8 + the runner |
| V | full-tax-invoice supplier-address gate vs the sanity script | sanity check: Approve 400 (address required >S$1,000) → Receive payment cascades on the DRAFT | the P310 IRAS arm; the script's org carries no address; create-payload address is a silent no-op (UPDATE-only fields) | §18 sanity steps 8-9 | Script fix | step 5 rides `PATCH /api/v1/{org_id}/` with `address_line_1` (the substrate bootstrap's own canonical shape) |
| W | sanity script planted-hash drift | `invalid_credentials` forever after any DEMO_PASSWORD change | the script planted a FIXED pbkdf2 literal while logging in with DEMO_PASSWORD; the naive dynamic helper derived over decoded salt bytes (Django derives over `salt.encode()`) | §18 sanity step 2 + tunnel login | Script fix | `_django_password_hash(DEMO_PASSWORD)` upserted each run; reset the failed-login counter when re-seeding; canonical password `demo1234pass` |
| X | .env contingency lane (standing host posture) | `SKIPPED — no sandbox .env — the contingency lane` (p308); suite lands one short | the p308 substrate-env row requires the native-sandbox convention file `apps/backend/.env`; fresh checkouts carry none | test_pg_seam_completeness_p308 (1 skip) | Host posture | `cp apps/backend/.env.example apps/backend/.env` (gitignored) — once per checkout |
| Y | the zero-skip recipe's PG_BIN/PGPASSWORD pair (2026-12-30) | era/apply live-psql families answer 7 SKIPPED without the pair; with a DIRECTORY-shaped PG_BIN they run but answer `PermissionError: [Errno 13] Permission denied` (executing a directory) | the psql self-skip guards default to the authoring rootless binary path, absent in-container; the guards exec the PG_BIN value directly — a directory is unexecutable | test_era_pre_flight_p306 t7 + test_apply_family_alignment_p295 f1b/f1c (7 skips or 3F between the two wrong shapes) | Invocation | `-e PG_BIN=/usr/lib/postgresql/17/bin/psql` (the BINARY — the seam's dual tolerance passes file-shaped values verbatim) + `-e PGPASSWORD=<db password>`; carried by §8 + the runner |

**To add a new pitfall:** append a row to this table and a numbered subsection under §13, following the same format (Error → Root cause → Affected tests → Workaround).

---

## 15. Production deployment — env parameters to set or change

Beyond the four `Z_SANDBOX_*` vars, the following must be reviewed before any production deployment of the mirror stack:

| Parameter | Baseline | Production requirement |
|-----------|----------|----------------------|
| `Z_SANDBOX_SECRET_KEY` | dev throwaway | **Rotate** — high entropy, never committed |
| `Z_SANDBOX_APP_PASSWORD` | `CHANGE_ME_IN_PRODUCTION` | **Rotate** — the serving role's password |
| `Z_SANDBOX_DB_PASSWORD` | `ledgersg_secret_to_change` | Rotate |
| `Z_SANDBOX_REDIS_PASSWORD` | `ledgersg_redis_dev_password` | Rotate |
| `WEBAUTHN_RP_ID` | `localhost` | Production hostname |
| `WEBAUTHN_ORIGIN` | `http://localhost:3000` | Production origin (https) |
| `CORS_ALLOWED_ORIGINS` | loopback only | Production origins |
| `SECURE_SSL_REDIRECT` | `False` (testing) | `True` |
| `SESSION_COOKIE_SECURE` | `False` (testing) | `True` |
| `CSRF_COOKIE_SECURE` | `False` (testing) | `True` |
| `ALLOWED_HOSTS` | localhost/127.0.0.1/testserver | Production hostnames |
| `DB_HOST` / `DB_PORT` | localhost/5432 | Production DB endpoint |
| `REDIS_URL` | loopback | Production Redis endpoint |

See `config/settings/production.py` for the production profile contract. The mirror stack is a dev/test environment — do not expose it to the internet without the above hardening and without the CSP/rate-limit/RLS posture verified.

---

## 16. Success criteria / green matrix

| Suite | Target | Observed at HEAD `dfca9702` | Gap explanation |
|-------|--------|----------------------------|-----------------|
| Backend pytest | 5113 passed / 0 failed | 5067 passed / 43 failed / 3 skipped | **All 43 failures are invocation artifacts** (see PITFALL below) |
| Web vitest | 1392 passed / 0 failed | 1363 passed / 4 failed / 9 skipped | 4 = pre-existing Category H (Tailwind v4 CSS-compile env) |
| Sanity check script | 10 / 10 PASS | **10 / 10 PASS** | Full workflow incl. new org/tenant creation |
| Stack health | 4 containers healthy | ✅ | `z_sandbox_web`, `z_sandbox_api`, `z_sandbox_db`, `z_sandbox_redis` |
| Census | 48 objects / 158 policies | ✅ | `ledgersg_dev` schema + RLS census verified |
| PR-2 schema change | reverted | ✅ | `GRANT SELECT ON core.app_user` removed (breaks fresh deploy; disproved by session_601) |

> **⚠️ PITFALL — All 43 backend failures are confirmed invocation artifacts per session_601** — read before re-running
>
> None of the 43 backend failures are code regressions. They are environment/invocation gaps that the full §8 command (`TEST_PG_HOST=db`, `TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1`, `DB_USER=ledgersg`, rung-history stamp, `ledgersg_app` privilege grants) resolves:
>
> - **Rung/migration state (~22):** `test_schema_rung_history_p244`, `test_rung_v1_2_101_p295`, `test_rung_v1_2_100_p294`, `test_migration_machinery_*` — fix: apply `scripts/_stamp_schema_rung.py --db test_ledgersg_dev --version vX.Y.Z --applied-by initdb-apply` on both DBs.
> - **Scripts lint (~4):** `test_scripts_tree_lint_p161`, `test_scripts_gate_honesty_p178`, `test_lint_gate_honesty_p160` — fix: `ruff check --fix scripts/ && ruff format scripts/` inside the container; `make lint-scripts` must exit 0.
> - **Permission posture (~16):** `test_journal_db_invariants_p236`, `test_posting_txid_immutability_p227`, `test_journal_year_tenancy_seal_p226`, `test_journal_insert_seal_p224`, `test_settlement_cash_linkage_p245`, `test_root_artefact_census_p159` — fix: GRANT SELECT/INSERT/UPDATE on all domain tables to `ledgersg_app` on both `ledgersg_dev` and `test_ledgersg_dev` (the script's DB setup step does this for the sanity check; pytest needs it too).
> - **Census/retention state (1 each):** `test_retention_purge_recovery_p288`, `test_reconciliation_honesty_p289` — fresh volume state; re-apply initdb chain.
>
> **Root cause from session_601:** the mirror's pytest inherited `DB_USER=ledgersg_app` (least-privilege, FORCE RLS) instead of the canonical superuser `ledgersg` used by `run_z_sandbox_tests.sh`. The §8 command's explicit `DB_USER=ledgersg` override is the green-matrix path. Do NOT add code fixes for these — they are invocation/environment items, not repo bugs.
>
> With the full §8 command applied, expected clean matrix: **5113 backend / 1392 web / 86 e2e** (the P297 counts).

> **2026-12-25 addendum (HEAD `90095249`) — the session_601 prescription is NECESSARY but NOT SUFFICIENT; superseded by classes J–O (§13):** with the full §8 command correctly applied (`DB_USER=ledgersg` et al., exactly as this block prescribes), the raw suite still answered **43 failed / 5078 passed / 3 skipped** — and the measured decomposition is NOT this block's rung/permission breakdown: 20 loopback-DSN hardcodes (J), 16 authoring-sandbox tool-path rows (K), 1 missing-git row (L), 3 root-execution chmod rows (M), 1 psql-on-PATH row (N), 2 fresh-volume residue rows (O). The green matrix is reached by §8's two-phase shape — the §8a environment-repair runbook + the unprivileged `-u 65534:65534` invocation. The manifest count is now **5124** (P298), not 5113. Do NOT code-fix any of these — they remain invocation/environment items, not repo bugs.

### Observed green matrix — 2026-12-25 round (HEAD `90095249`, §8a runbook applied)

| Suite | Result |
|---|---|
| Backend pytest (unprivileged invocation) | **5124 passed / 0 failed / 0 skipped** (14m17s) |
| Backend pytest raw first run (§8 command alone, pre-runbook) | 43 failed / 5078 passed / 3 skipped — classes J–O (§13) |
| Web vitest | **1393 passed / 0 failed (169 files, 200s)** — Category H cleared |
| Sanity check script | 10/10 PASS (fresh volume, no manual grants) |
| Census | 48 objects / 158 policies, both databases |
| Stack | 4 containers healthy |
| Tunnel login | `HTTP/2 200`, `session_hint=1; Domain=.jesspete.shop` |
| e2e | not run — structurally invalid against the split-host posture (§10 addendum) |
| **Backend pytest — image-contract verification (2026-12-25, HEAD `1c66a39b`, repaired image, ZERO manual container repairs)** | **5135 passed / 0 failed / 0 skipped** (13m42s) — the P299 count; only R1 (repo forwarder, one line) + R4 (host shim) + `-u 65534` applied |

### Observed green matrix — the 2026-12-27 → 2027-01-01 cycle series (five consecutive rebuild rounds)

The mirror-rebuild cycle (survey → mirror the backup → `down -v` → `build
--no-cache` → `up --wait` → verification battery → §8a → sanity → both
suites → tunnel/browser → fresh snapshot → verdict) ran five consecutive
times with the §8 command in its current full shape. The standing invocation
repairs accumulated over those rounds — **S** (period_lock strict-mypy, fixed
at source), **T** (`SECRET_KEY` strong override), **U** (`GIT_CONFIG
safe.directory=/repo`), **X** (host `.env` posture), **Y** (`PG_BIN` **binary
path** + `PGPASSWORD`) — plus **class O retired** (the seam family owns the
loopback DSNs; fresh volumes pass first-run) — now make the cycle
**turnkey**: four of the five rounds were fully first-run green.

| Round (HEAD) | Rung | Backend | Web | Notes |
|---|---|---|---|---|
| 2026-12-27 (`19488037`) | 1.2.103 | **5293/0/0** | 1395/0 | classes S/T/U fixed this round; sanity script classes V/W fixed |
| 2026-12-28 (`0b299800`) | 1.2.104 | **5332/0/0** | 1451/0 | first-run green; the "01 Issue" dev-badge transient documented (§13) |
| 2026-12-29 (`aa4da32f`) | 1.2.106 | **5386/0/0** | 1469/0 | first-run green; compose comment-refresh verified live |
| 2026-12-30 (`81002a58`) | 1.2.108 | **5750/0/0** (after the class-Y fix; 5743+7S → 3F between wrong shapes first) | 1506/0 | class Y found + documented |
| 2026-12-31 (`a5056f48`) | 1.2.109 | **6057/0/0** | 1554/0 | first-run green; P339 credential seam green under the standing invocation |

Plus the 2027-01-01 post-restart round: containers healthy after a host-OS
restart, the last-round snapshot restored through the fail-safe 23-step
drill (after the org-parity gate fix, §19), sanity 10/10, tunnel green.

---

## 17. Quick-reference command card

```bash
cd /home/project/Ledger-SG/docker

# 0. Inspect
git rev-parse --short HEAD
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'

# 0a. Capture the live external-domain overrides BEFORE purge (they exist only in the
#     containers' env — a bare down -v + baseline up silently reverts the auto-logout fix)
sudo docker exec z_sandbox_api env | grep -iE "SESSION_HINT_COOKIE_DOMAIN|CORS_ALLOWED_ORIGINS|WEBAUTHN_RP_ID|WEBAUTHN_ORIGIN"
sudo docker exec z_sandbox_web env | grep -iE "NEXT_PUBLIC_API_URL"

# 1. Purge (destructive)
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker-compose-z-dev-sandbox.yml down -v

# 2. Rebuild + start
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait

# 3. Verify health + census
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;"
sudo docker exec z_sandbox_api curl -s -m 15 http://127.0.0.1:8000/api/v1/health/ ; echo

# 5. Backend tests — TWO PHASES (see §8 + §8a; the repairs are WIPED by any container recreate)
#    Phase 1: apply the §8a runbook (R1 forwarder, R2 psql, R3 git, R4 host .venv symlink, R5 RUFF_CACHE_DIR)
#    Phase 2: run UNPRIVILEGED (root breaks the chmod-000 rows — class M):
sudo docker exec z_sandbox_api sh -c 'mkdir -p /tmp/ruff-cache-nobody && chown 65534:65534 /tmp/ruff-cache-nobody'
sudo docker exec -u 65534:65534 -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
  -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -w /repo/apps/backend z_sandbox_api \
  /opt/venv/bin/python -m pytest -q
# forwarder restart after an api-container restart: sudo docker exec -d z_sandbox_api /opt/venv/bin/python /tmp/tcp_forward.py

# 6. Web tests
sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run

# 7. Accounting workflow sanity check (doc: §18)
sudo docker exec -w /repo/docs z_sandbox_api /opt/venv/bin/python \
    z_sandbox_sanity_check.py --api http://127.0.0.1:8000 \
    --db-host db --db-port 5432

# 11. Individual service checks
sudo docker exec z_sandbox_db pg_isready
sudo docker exec z_sandbox_redis redis-cli -a ledgersg_redis_dev_password ping
curl -s http://127.0.0.1:8000/api/v1/health/ ; echo
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3000/ ; echo
```

---

# 18. Accounting Workflow Sanity Check Script

**Script:** `docs/z_sandbox_sanity_check.py`

**Purpose:** Exercise the full end-to-end accounting workflow through the public API against a freshly redeployed z_sandbox mirror, before handing over to human users. Each step asserts its own HTTP status and response shape. The script exits non-zero on the first failure.

**Workflow exercised:**

| Step | API endpoint | What it validates |
|------|-------------|-------------------|
| 1 | DB setup (psql) | Demo user, org, membership, accounts, bank account, fiscal period, document sequences, control accounts |
| 2 | `POST /api/v1/auth/login/` | JWT token issuance, password verification |
| 3 | `GET /api/v1/auth/organisations/` | Org visibility, tenant isolation |
| 4 | `POST /api/v1/organisations/` | New org/tenant creation |
| 5 | `POST /api/v1/auth/set-default-org/` | Default org selection |
| 6 | `POST /api/v1/{org_id}/invoicing/contacts/` | Contact creation |
| 7 | `POST /api/v1/{org_id}/invoicing/documents/` | Sales invoice creation with lines |
| 8 | `POST /api/v1/{org_id}/invoicing/documents/{id}/approve/` | Invoice approval, document number allocation, journal posting |
| 9 | `POST /api/v1/{org_id}/banking/payments/receive/` | Payment receipt, allocation to invoice |
| 10 | `GET /api/v1/{org_id}/gst/returns/` | GST return listing |

**Usage (from host, against the running mirror):**

```bash
sudo docker exec -w /repo/docs z_sandbox_api /opt/venv/bin/python \
    z_sandbox_sanity_check.py --api http://127.0.0.1:8000 \
    --db-host db --db-port 5432
```

Or from outside the container:

```bash
python3 docs/z_sandbox_sanity_check.py --api http://127.0.0.1:8000
```

**Exit codes:**
- `0` — all 10 steps passed
- `1` — one or more steps failed
- `2` — environment error (DB/container unreachable)

**Validation results (baseline run, 2026-12-23, HEAD `0086835c`):**

| Step | Result | Details |
|------|--------|---------|
| DB setup | PASS | org + demo user + accounts + bank + fiscal period + sequences |
| Login | PASS | HTTP 200, access token received |
| List orgs | PASS | 2 orgs, demo org visible |
| Create org | PASS | New org created with unique UEN (tenant creation) |
| Set default org | PASS | Default org set back to demo org |
| Create contact | PASS | Contact created (idempotent re-run) |
| Create invoice | PASS | SALES_INVOICE with 2 lines, total S$1,417.00 |
| Approve invoice | PASS | Invoice APPROVED, document number INV-00100 allocated |
| Receive payment | PASS | Payment received, allocated to invoice |
| List GST returns | PASS | 0 returns listed |

**Result: PASS — all 10 sanity-check steps succeeded.**

**2026-12-25 re-confirmation (HEAD `90095249`, fresh volume):** 10/10 PASS on a freshly purged + rebuilt volume with NO manual grants pre-applied — the script's own DB-setup step sufficed, re-confirming the P297 blanket-grant coverage finding (the grant block below remains unnecessary on fresh loads).

**Database privileges required for `ledgersg_app`:** The script reveals permission gaps that must be granted on both `ledgersg_dev` and `test_ledgersg_dev` before the sanity check can pass. These grants are applied by the script's DB setup step, but for a fresh mirror they may need to be pre-applied:

```sql
-- On both ledgersg_dev and test_ledgersg_dev
GRANT SELECT ON core.app_user TO ledgersg_app;
GRANT UPDATE ON core.app_user TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON core.user_organisation TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON core.organisation TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON invoicing.contact TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON invoicing.document TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON invoicing.document_line TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON core.document_sequence TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON journal.entry TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON journal.line TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON banking.payment TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON banking.payment_allocation TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON banking.bank_account TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE ON coa.account TO ledgersg_app;
GRANT SELECT ON gst.tax_code TO ledgersg_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO ledgersg_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO ledgersg_app;
```

**PR-2 schema fix (reverted):** The `GRANT SELECT ON core.app_user TO ledgersg_app` line was added to `database_schema.sql` at line ~360 (P298) but **reverted** because it breaks fresh deploys — the `ledgersg_app` role does not exist at schema-load time (it is created later in `docker/docker-initdb/03-app-role.sh`), so `GRANT ... TO ledgersg_app` fails with `role "ledgersg_app" does not exist`. Session_601 empirically disproved PR-2: a fresh schema load shows `ledgersg_app` already holds all table privileges via the blanket `GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ... TO ledgersg_app` block (schema line ~5228). The grant is applied post-load by the initdb chain instead. Do NOT re-add the explicit `GRANT` to `database_schema.sql`.

---

# 20. UAT Backup / Restore — Quick Revert After Each Testing Round

Before handing the running containers to users for UAT, a full `pg_dumpall` snapshot was taken so any testing artifacts (new orgs, invoices, payments, GST returns, contacts, schema changes) can be reverted quickly after each testing round without a full purge/rebuild.

**Snapshot location:** `/backup/z_sandbox_pre_uat_dump.sql` inside the `z_sandbox_db` container (also copied to host at `/tmp/z_sandbox_pgdumpall_20261223_164306.sql`).

> **⚠️ /tmp is ephemeral** — the dump is stored in `/backup/` inside the container because `/tmp` is wiped when the container stops/restarts. Do not rely on `/tmp` for the backup.

### Restore (revert to pre-UAT state) — the fail-closed recipe (P298/Wave F)

> **⚠️ The pre-P298 claim "The restore drops and recreates all objects"
> was WRONG — never replay a plain dump into a populated cluster.** A
> plain `pg_dumpall` file carries **0 DROP statements** (the
> 2026-12-23_4 report's executed oracle: replaying the documented
> form into a populated scratch DB produced duplicate-object errors
> and CONTINUED, and the post-snapshot sentinel row AND table both
> SURVIVED — a mixed state presented as a "revert"). `psql` without
> `ON_ERROR_STOP` continues past every error; the pre-P298 recipe
> silently left UAT data behind a "successful" restore.

A reliable point-in-time revert must **stop the writers and empty the
target first** (the databases are the revert unit — the roles and the
cluster survive):

```bash
# 0) stop the writers (the api container mutates ledgersg_dev)
sudo docker stop z_sandbox_api z_sandbox_celery 2>/dev/null || true

# 1) restore from inside the container (backup persisted in /backup)
#    DROP-then-CREATE each target database, then replay with
#    ON_ERROR_STOP=1 — a plain replay into a populated DB is NOT a revert
sudo docker exec -i z_sandbox_db psql -v ON_ERROR_STOP=1 -U ledgersg \
  -c "DROP DATABASE IF EXISTS ledgersg_dev;" \
  -c "DROP DATABASE IF EXISTS test_ledgersg_dev;" \
  -c "CREATE DATABASE ledgersg_dev OWNER ledgersg;" \
  -c "CREATE DATABASE test_ledgersg_dev OWNER ledgersg;" postgres

# 2) replay the snapshot's per-database bodies into the EMPTY targets
#    (a pg_dumpall file interleaves every database; split per DB, or
#    replay with `psql --set=ON_ERROR_STOP=1` per database section)
sudo docker exec -i z_sandbox_db psql -v ON_ERROR_STOP=1 -U ledgersg \
  -f /backup/z_sandbox_pre_uat_dump.sql postgres

# 3) verify the ACTUAL state — never trust the psql exit code alone:
#    the census pair + the rung row + the sanity script (§18)
#    (auth_-excluding form: a dump taken off a pytest-touched volume
#    carries the --reuse-db residue and the unfiltered form would
#    false-alarm 50/158 "partial restore" — the wave-3 register's row 22)
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT (SELECT count(*) FROM information_schema.tables
            WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')
              AND table_name NOT LIKE 'auth\_%')
        || '/' || (SELECT count(*) FROM pg_policies)"
# expect 48/158 — anything else is a partial restore: STOP and investigate
sudo docker start z_sandbox_api z_sandbox_celery 2>/dev/null || true
bash docs/z_sandbox_sanity_check.py   # the §18 full reconciliation
```

**Alternative A (the clean-cluster restore)**: replay the snapshot into a
brand-new cluster (fresh volume) and repoint the compose — the cleanest
form when the UAT damage reached cluster-wide state (roles, settings).

**Alternative B (host file)**: if the container was recreated and the
volume is gone, `docker cp /tmp/z_sandbox_pgdumpall_….sql` back in —
then run the same DROP/CREATE + ON_ERROR_STOP replay (never a bare `-f`
into the live cluster).

### What the snapshot covers

`pg_dumpall -U ledgersg` dumps **all databases** (`ledgersg_dev`, `test_ledgersg_dev`, `postgres`) including all roles, tables, sequences, functions, RLS policies, and data — the complete pre-UAT state.

### Recommended UAT workflow

1. **Before each testing round:** take a fresh snapshot (`pg_dumpall -U ledgersg > /backup/z_sandbox_pre_uat_dump.sql` inside the container).
2. **Run UAT:** users exercise the API/web against the live containers.
3. **After each testing round:** restore from snapshot to revert all testing artifacts:
   ```bash
   sudo docker exec -i z_sandbox_db psql -U ledgersg -f /backup/z_sandbox_pre_uat_dump.sql postgres
   ```
4. **Re-verify:** run the sanity check script (§18) to confirm the stack is back to a clean state before the next round.

### Notes

- **A plain-dump replay into a populated cluster is NOT a revert** (the
  P298/Wave F correction; reports `2026-12-23_1`'s LSG-H05 and `_4`'s
  M-05 — the executed mixed-state oracle above). The DROP/CREATE +
  `ON_ERROR_STOP=1` + census-verification shape is the recipe.
- After restore, re-run the sanity check script to confirm the stack is
  clean before handing back to users (the §18 reconciliation — the
  census pair 48/158 first).
- **Off-host, versioned backups** (the audits' standing ask): the
  container `/backup` + host `/tmp` pair is ephemeral — copy each
  snapshot to durable storage (an object store or a mounted host
  directory) with a timestamped name before each UAT round; run a
  restore drill on a scratch cluster at least once per release cycle.
- If containers are purged (`down -v`), the `/backup/` volume is lost
  too — re-run the full purge → rebuild → snapshot cycle from §1–§3
  instead (the off-host copy is the only survivor of that class).

---

# Appendix C — Rapid Re-Deploy / Rollback via Published Docker Images (commit `a475d0c4`)

To quickly re-deploy or rollback the z_sandbox mirror environment to the exact state at codebase commit **`a475d0c4`** ("z_sandbox mirror deploy and run tests"), pull and run the four published custom Docker images instead of rebuilding from source:

| Service | Image | Tag |
|---------|-------|-----|
| `z_sandbox_web` | `nordeim/ledgersg` | `web-v1` |
| `z_sandbox_api` | `nordeim/ledgersg` | `api-v1` |
| `z_sandbox_db` | `nordeim/ledgersg` | `db-v1` |
| `z_sandbox_redis` | `nordeim/ledgersg` | `redis-v1` |

These images were built and pushed from the containers running at `a475d0c4` during this session (see `docs/archive/docker_hub_commit.txt`).

### Prerequisites

1. Log in to Docker Hub:
   ```bash
   echo 'dckr_pat_[REDACTED-P298 — revoke-and-rotate; see the register]' | sudo docker login -u nordeim --password-stdin
   ```
   (Use the `nordeim` PAT from `~/.docker/config.json`; see the base64-decoded credential `nordeim:dckr_pat_[REDACTED-P298 — revoke-and-rotate; see the register]`.)

2. Ensure the four `Z_SANDBOX_*` env vars are available (required by the compose file `:?` defaults):
   - `Z_SANDBOX_SECRET_KEY`
   - `Z_SANDBOX_DB_PASSWORD`
   - `Z_SANDBOX_APP_PASSWORD`
   - `Z_SANDBOX_REDIS_PASSWORD`

### Rapid re-deploy from published images

```bash
cd /home/project/Ledger-SG/docker

# 1. Pull the four published images
sudo docker pull nordeim/ledgersg:web-v1
sudo docker pull nordeim/ledgersg:api-v1
sudo docker pull nordeim/ledgersg:db-v1
sudo docker pull nordeim/ledgersg:redis-v1

# 2. Purge any existing z_sandbox containers/volumes (destructive)
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker-compose-z-dev-sandbox.yml down -v

# 3. Start using the published images (override image tags in the compose call)
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker-compose-z-dev-sandbox.yml up -d

# 4. Wait for healthy, then verify census + health
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
sudo docker exec z_sandbox_api curl -s -m 15 http://127.0.0.1:8000/api/v1/health/ ; echo

# 5. Run the sanity check script (§18)
sudo docker exec -w /repo/docs z_sandbox_api /opt/venv/bin/python \
    z_sandbox_sanity_check.py --api http://127.0.0.1:8000 --db-host db --db-port 5432
```

### Rollback to `a475d0c4` state

If the current containers diverge from the known-good `a475d0c4` state:

```bash
# 1. Stop current containers
sudo docker stop z_sandbox_web z_sandbox_api z_sandbox_db z_sandbox_redis

# 2. Remove them (volumes preserved for the pg_dumpall backup in /backup/)
sudo docker rm z_sandbox_web z_sandbox_api z_sandbox_db z_sandbox_redis

# 3. Re-deploy from published images (§1 steps 1–4 above)
#    The db-v1 image carries the schema + census at a475d0c4; the api-v1 image
#    carries the backend code at a475d0c4.

# 4. Verify census (48 objects / 158 policies) and run the sanity check script (§18).
```

### Notes

- The published images carry the codebase at `a475d0c4` (HEAD is `dfca9702`, one commit ahead — `dfca9702` is `update session log` only, no code change).
- Redis image `redis-v1` is based on `redis:7-alpine` with no custom data; DB data lives in volumes and is re-seeded by the initdb chain on first boot.
- For a true byte-identical rollback including data, restore the `pg_dumpall` snapshot (§20) after re-deploying the images.
- Do NOT re-add the reverted `GRANT SELECT ON core.app_user` to `database_schema.sql` (PR-2 was disproven by session_601; the blanket grant block in the schema covers it on fresh loads).

Confirmed — the current commit for the schema file is correct.
Verification results:
Check   Result
git diff --stat apps/backend/database_schema.sql        Empty — working tree matches HEAD (no uncommitted changes)
GRANT SELECT ON core.app_user TO ledgersg_app; in HEAD  Absent — correctly reverted
HEAD commit     4862665f
The PR-2 schema change (GRANT SELECT ON core.app_user TO ledgersg_app; at line ~360) is not present in the committed codebase. As session_601 established, this grant was a disproven fix — the ledgersg_app role doesn't exist at schema-load time (it's created later in docker/docker-initdb/03-app-role.sh), so the GRANT would fail on fresh deploys. The blanket GRANT ALL PRIVILEGES ON ALL TABLES ... TO ledgersg_app block (schema line ~5228) covers the privilege post-load instead.
Both HEAD and the working tree correctly exclude the reverted P298/PR-2 grant line.

---

## 18. Recovering from a Docker daemon restart

**2026-12-26 addendum** — exercised live this round (daemon restart + `docker system prune -f`, then a full external-URL sanity pass). The failure surface is exactly ONE repair; everything else self-heals.

**2027-01-01 addendum (the host-OS restart round) — three additions to the restart playbook:**

**2027-01-01 second addendum (the OS-crash mid-round round) — the graceful-restart case:** this time the four containers came back **automatically** (`Up (healthy)` — the `restart: unless-stopped` policy on a clean daemon boot, unlike the CRASH case above which needed manual starts). Everything in the writable layers survived: `/backup`, the runbook, the web container's `/docs` fixture symlink, and the demo substrate. Only the R1 forwarder needed re-applying — and the OS reboot reverted the agent-browser chmod (see item 3 above). Interrupted suite runs die with the host — just re-launch them; the test DB on the volume survives the restart untouched.

1. **A daemon CRASH is not a daemon restart.** After a clean restart the
   `restart: unless-stopped` policy brings the four containers back
   (the table above); after the host-OS-restart-unstable daemon CRASHED
   mid-session, the containers sat `Exited` and needed manual
   `docker start z_sandbox_db z_sandbox_redis z_sandbox_web` (the api had
   been stopped by the recovery drill). Check `docker ps -a`, not just
   `docker ps`.
2. **A daemon crash mid-restore-drill is a safe abort, not an incident.**
   The recovery script's fail-closed design was proven live: the abort
   left the LIVE databases untouched, the stale `*_restore` pair
   self-healed on the re-run (the replay step drops it first), and the
   api restart the abort issues just needs re-issuing once the daemon
   returns. See the recovery SKILL §5b.
3. **agent-browser loses its persistent session after a host restart.**
   Three-part signature and the workarounds (all hit live this round):
   - `EPERM: Cannot make binary executable ... agent-browser-linux-x64`
     → `sudo chmod +x /usr/lib/node_modules/agent-browser/bin/agent-browser-linux-x64`
     (all four platform binaries lose their execute bit). **The chmod does
     NOT survive an OS restart** — proven twice (2027-01-01: the bit was
     back to `rw-r--r--` after the host reboot, and the batch `open`
     answered the profile-owner error until re-applied; the Brave binary
     itself launches fine — the failing piece is agent-browser's own
     wrapper). Re-check the bit after EVERY host reboot.
   - Stale browser processes linger and every command warns "did not
     leave a live, verified profile owner (PID …)" → kill them
     (`pkill -9 -f "/Home1/brave.com/brave/brave"; pkill -9 -f
     ".agent-browser/browsers"`), else each `open` spawns an ephemeral
     browser whose tab registry dies with the command.
   - The session-loss symptom: `snapshot` answers `about:blank` with no
     refs while `open` reports success with a fresh targetId, and `tab
     list` shows a lone blank tab whose targetId CHANGES every call —
     no shared daemon is persisting. **The workaround: drive the whole
     verification as ONE `batch` invocation** (open → snapshot → fill →
     click → evals run in a single browser session). Two batch idioms:
     refs resolve only against a `snapshot` step INSIDE the same batch;
     and SPA transitions need a pause — `eval "new Promise(r =>
     setTimeout(r, 4000))"` between the click and the assertion (the
     login redirect is async; an immediate eval reads the old path).
     When the persistent session is healthy again, the normal
     command-by-command flow works as before.

### What survives a daemon restart (no action needed)

| Item | Why it survives | Verified |
|------|-----------------|----------|
| All 4 containers | `restart: unless-stopped` — the daemon brings them back on boot; healthchecks re-report healthy within ~1 min | 2026-12-26 live |
| Both volumes (`pgdata`, `redisdata`) | Daemon restarts never touch volumes; `docker system prune -f` does NOT remove volumes (that needs `--volumes`) | 2026-12-26 live |
| §8a R2 (the psql move) | Lives in the container's **writable layer** — survives restarts; only container *recreation* wipes it | 2026-12-26 live |
| §8a R4 (the host `.venv` shim) | Host-side symlink — untouched by Docker entirely | 2026-12-26 live |
| `/backup/` dumps (see §19) | Writable layer of the db container — survives restarts and `prune -f` | 2026-12-26 live |
| Data (users, sessions, demo substrate) | On the pgdata volume | 2026-12-26 live |

### What dies — and the one-line recovery

**The §8a R1 loopback forwarder** (`docker exec -d` daemons are children of the container's process tree; a daemon restart — or ANY `docker stop`/`restart` of the api container — kills them):

```bash
# re-apply (and verify) — REQUIRED before any pytest run; NOT required for serving/UAT:
sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py
for i in $(seq 1 15); do
  sudo docker exec z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null \
    && echo "forwarder listening (5432+6379)" && break; sleep 1
done
```

Note: a `docker stop z_sandbox_api` (e.g. for a §19 restore) kills the forwarder by the same mechanism — re-apply it after `docker start`.

### `docker system prune -f` interactions

- Running containers: NOT removed (prune only takes *stopped* containers).
- Volumes: NOT removed without `--volumes`.
- **Build cache: REMOVED** — the next `docker compose build` re-downloads/rebuilds every layer (the pip install layer included; ~1–2 min slower, byte-identical result). Not a correctness risk.
- The Cloudflare tunnel: host-side, unaffected by the Docker daemon.

### Post-restart verification (one pass)

```bash
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'   # 4x healthy
curl -s -m 15 -w '\nHTTP %{http_code}\n' https://ledgersg-api.jesspete.shop/api/v1/health/   # 200
curl -s -m 15 -o /dev/null -D - https://ledgersg.jesspete.shop/ 2>&1 | grep -iE '^HTTP|^location'   # 307 -> /dashboard
```

Optional steady-state lane: `python3 apps/backend/tests/check_docker_health.py`
asserts the schema-rung family on BOTH databases (the P325 RESTRICT five,
the P332 posture, the P312 pair …). **It SKIPs with exit 2 by design unless
the invoking Python has the docker SDK** (`pip show docker`) — neither the
host Python nor the container venv carries it; the compose healthchecks plus
the first-boot initdb chain already assert the same rung family, so the lane
is belt-and-braces. Install the SDK only if you want it on this host.
Then one UI login through the tunnel (demo user) + a Ctrl+R reload-stays-authenticated check — the full drill was executed 2026-12-26 and passed end to end.

---

## 19. Rapid data recovery — the pg_dumpall snapshot protocol

**2026-12-26 addendum** — the full restore drill (snapshot → drop → replay → db restart → external sanity) was executed live this round and passed end to end. This section is the canonical protocol.

### The snapshot convention (per UAT round)

The db container carries `/backup/` (its writable layer — survives daemon restarts and `prune -f`, dies on container *recreation*):

```bash
# take a fresh snapshot after each UAT round (~seconds, ~2.6 MB):
STAMP=$(date +%Y%m%d_%H%M%S)
sudo docker exec z_sandbox_db sh -c "pg_dumpall -U ledgersg > /backup/z_sandbox_pg_dumpall_${STAMP}.sql"
# refresh the stable name the runbook restores from:
sudo docker exec z_sandbox_db cp /backup/z_sandbox_pg_dumpall_${STAMP}.sql /backup/z_sandbox_pg_dumpall_latest.sql
# retention: keep the two latest timestamped files; delete older ones.
```

`latest.sql` is the stable restore target so the runbook never goes stale. Each snapshot captures roles/globals + BOTH databases (dev + test), verified by: 2× `CREATE DATABASE`, 316 `CREATE POLICY` (158 × 2), the demo user rows, and the schema-rung version in `core.schema_rung_history`.

### The restore (drop-then-replay — the ONLY clean path)

```bash
# 1. stop the api (releases DB connections; NOTE: this also kills the R1 forwarder — §18):
sudo docker stop z_sandbox_api
# 2. drop both databases:
sudo docker exec z_sandbox_db dropdb -U ledgersg --if-exists ledgersg_dev
sudo docker exec z_sandbox_db dropdb -U ledgersg --if-exists test_ledgersg_dev
# 3. replay (~seconds for 2.6 MB; the 4 'CREATE ROLE ... already exists' errors are harmless):
sudo docker exec z_sandbox_db psql -U ledgersg -d postgres \
  -f /backup/z_sandbox_pg_dumpall_latest.sql > /tmp/restore_log.txt 2>&1; echo "rc=$?"
# 4. (optional but recommended) restart the db container to prove on-disk checkpoints:
sudo docker restart z_sandbox_db   # then wait for healthy
# 5. re-attach the api and re-apply the forwarder (§18):
sudo docker start z_sandbox_api   # wait for healthy
sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py
```

**NEVER replay into live populated databases without dropping first** — COPY blocks collide with surviving rows (whole-block PK rejections) and partially re-insert rows deleted since the snapshot.

### The pytest-residue FK lesson (2026-12-26, live-proven)

The **dev** database (the UAT target) replays **fully clean**. The **test** database carries pytest residue that *violates its own FK constraints* — pytest sessions manipulate data under `session_replication_role = replica`, which suspends RI enforcement while the catalog keeps the constraints flagged valid. The snapshot is faithful to that in-vivo state, so the replay's post-data `ALTER TABLE ... ADD CONSTRAINT` validation **fails for the residue-referencing constraints** (~18 of 135 on the 2026-12-26 snapshot) with `Key (org_id)=(...) is not present in table "organisation"`.

**The data loads 100% in every case** — only the constraint re-attachment fails. Recovery: re-add each failed constraint **NOT VALID** (reproduces the original semantics exactly — RI active for new rows, residue unchecked):

```bash
# extract the failed ALTERs from the restore log (each is a two-line statement in the dump):
FAILED_LINES=$(grep "violates foreign key" /tmp/restore_log.txt | grep -oE 'latest\.sql:[0-9]+:' | cut -d: -f2 | sort -un)
for LN in $FAILED_LINES; do
  PREV=$(sudo docker exec z_sandbox_db sed -n "$((LN-1))p" /backup/z_sandbox_pg_dumpall_latest.sql)
  STMT=$(sudo docker exec z_sandbox_db sed -n "${LN}p" /backup/z_sandbox_pg_dumpall_latest.sql | sed 's/;$//')
  sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -c "$PREV $STMT NOT VALID;"
done
```

Live-tested dead ends (do NOT retry): `session_replication_role = replica` does **NOT** skip `ADD CONSTRAINT` validation; and the failed constraints cannot be added plain while the residue rows exist. `NOT VALID` is the only faithful re-attach.

### The org-parity gate's live-database class (2027-01-01, fixed in the recovery script)
A restore run of a point-in-time snapshot against a live database that has legitimately ADVANCED past it (scratch journeys minting rows after the snapshot) hit the verify step's live-parity gate: "dev organisation rows: got 2, expected 18" — the restore was correct (2 = the snapshot's own content) but the gate compared it against the LIVE count (18, the audit e2e journeys' post-snapshot mints) and aborted every honest late restore. The fix in `docs/z_sandbox_pg_complete_database_recovery.py`: the expectation now derives from the DUMP ITSELF (the same P338 doctrine the FK counts already carry) — the org-row count is parsed from the rewritten dump's `COPY core.organisation` section per `\connect` database, the restore is gated against THAT, and a readable live count that diverges is an ADVISORY line ("restoring rolls the extra rows back"), never an abort. The live-unreadable skip (the P333 posture) is preserved. Verified live: the full 23-step drill — preflight, replay, dump-derived verify (2 == 2, advisory noted), quarantine/cutover, 18 FK `NOT VALID`, restarts, forwarder, census/FK/demo, external sanity — **ALL GREEN in 1.2 min**. One incidental of this round: a Docker daemon crash mid-drill (the host's unstable post-OS-restart daemon) aborted a run at step 9 harmlessly — the fail-closed design left the live DBs untouched and the `*_restore` pair self-healed on the re-run (the replay step drops stale pairs first).

### Post-restore verification (the 2026-12-26 drill's full gate)

```bash
# census — 48 objects / 158 policies on BOTH databases:
for DB in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d $DB -tAc \
    "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
  sudo docker exec z_sandbox_db psql -U ledgersg -d $DB -tAc "SELECT count(*) FROM pg_policies;"
done
# FK constraints — must equal the dump's per-DB ADD CONSTRAINT counts (2026-12-26: dev 133, test 135):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_constraint WHERE contype='f';"
sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc "SELECT count(*) FROM pg_constraint WHERE contype='f';"
# then the external sanity pass (§18's verification block) + one UI login + reload check.
```

The 2026-12-26 drill's result: census 48/158 both, FKs 133/135, the 122-table dump-vs-live reconciliation **zero mismatches**, demo login HTTP/2 200 with `session_hint Domain=.jesspete.shop`, UI login → dashboard → Ctrl+R reload stays authenticated.

### Durability caveat and host mirror

`/backup/` is writable-layer: it survives daemon restarts and `prune -f` but **dies on container recreation** (`down`/`up`). For cross-recreate insurance:

```bash
sudo docker cp z_sandbox_db:/backup/z_sandbox_pg_dumpall_latest.sql /home/project/Ledger-SG/backup/
```
