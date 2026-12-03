---
name: ledgersg-dev-sandbox-setup-and-configation
description: Stand up and configure the LedgerSG dev/test sandbox from a bare or recycled Linux sandbox — rootless PostgreSQL 17 via the repo's own setup_pg_z.sh, roles + both databases + the SQL-First schema, Redis 7.2.5 built from source, the backend venv, the web node_modules + the matching Playwright chromium, the .env files, both dev servers, and the canonical demo substrate — ending ready for the full pytest/vitest/e2e gate matrix. Use when the ledgersg workspace must be prepared or rebuilt for local testing, when the sandbox was recycled mid-session, or when preparing a fresh host to run the repo's test scripts end-to-end.
read_when:
  - Rebuilding the ledgersg dev environment after a sandbox recycle
  - Preparing a fresh sandbox/host to run the LedgerSG test matrix
  - Setting up rootless PostgreSQL 17 + Redis for this repo
  - Bootstrapping the demo substrate for e2e runs
  - Diagnosing why the baseline matrix is red on a rebuilt host
allowed-tools: Bash(git clone:*), Bash(bash docs/setup_pg_z.sh:*), Bash(psql:*), Bash(pg_ctl:*), Bash(make:*), Bash(npm install:*), Bash(npm run dev:*), Bash(npx playwright:*), Bash(python3 -m venv:*), Bash(.venv/bin/pip:*), Bash(.venv/bin/python:*), Bash(node scripts/*:*), Bash(curl:*), Bash(tar:*), Bash(make -j*:*), Bash(redis-server:*)
---

# LedgerSG Dev Sandbox Setup and Configuration

This skill is the validated, fastest path from a bare (or recycled) Linux
sandbox to a LedgerSG tree that can run the repo's full gate matrix —
backend pytest (1281P/0F/0S), web vitest (795/795), the Playwright e2e
(53/53), the probes, and the screenshot captures. Every step below was
executed and validated in this exact form; each "why" is a documented
deviation that cost a previous session real time. Read the §0 conventions
first — they are the mistakes that repeat.

## 0. The conventions that matter (the deviations that cost hours)

1. **The test DB is `test_ledgersg_dev`** — never `ledgersg_test`. The
   pytest suite's `config/settings/testing.py` reads `DB_NAME` from the
   environment only and defaults to `test_ledgersg_dev`; any other name
   silently leaves the suite with no schema.
2. **The `ledgersg_app` role password is `CHANGE_ME_IN_PRODUCTION`** —
   the schema's own §15 default. Thirteen RLS/security tests connect
   directly as that role with that password (documented at
   DEPLOYMENT.md's "the role `ledgersg_app` must still carry the
   schema's dev default password" note). If you set a custom password,
   exactly those 13 tests fail with `password authentication failed`.
3. **Leave `LOG_DIR=/var/log/ledgersg` in `.env` alone** — copy
   `.env.example` verbatim (only `DB_HOST` needs `127.0.0.1`). Overriding
   it to a writable path breaks `test_production_boot_p11`, which
   asserts the documented default.
4. **Never run `manage.py test`** and never let it migrate the test DB:
   its migrate path leaves `django_content_type` in Django's native
   4-column shape; the §15c `CREATE TABLE IF NOT EXISTS` then no-ops on
   reload, and the `TransactionTestCase` reseed cycle dies with
   `null value in column "name"`. If that ever happens, DROP the stray
   table and reload the schema (§4 below).
5. **`pytest --create-db` wipes the test DB** — after any `--create-db`,
   reload `database_schema.sql` into `test_ledgersg_dev` (documented in
   pytest.ini's own comment).
6. **The schema count is 30 tables / 99 policies** in the seven domain
   schemas (`core,coa,gst,journal,invoicing,banking,audit`). Verify after
   every load; a lower count means the load hit the wrong database or a
   later DROP landed between your load and the suite run.
7. **Playwright chromium must match `@playwright/test` exactly** (repo
   pins `^1.58.2` → chromium-1208). The sandbox cache may hold an older
   build (1200) that survived a recycle; a version mismatch kills every
   browser-driven gate with "Executable doesn't exist".
8. **Run probes sequentially, never while suites are running** — the
   substrate probes (p53/p54/p55) reset the dev database and race any
   concurrent run (observed: a transient p53 S2 "marker journeys" FAIL
   that vanished on a clean sequential re-run).

## 1. Survey what survived the recycle (the P39/P63 doctrine)

The sandbox can be recycled between messages; different layers survive
different times. Before rebuilding anything, check — a survived layer is
minutes saved:

```bash
ls /home/z/my-project/ledgersg                       # the repo (usually gone)
ls /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/pg_ctl   # PG binaries
ls /home/z/my-project/pg/deb/*.deb | wc -l           # the deb cache (survives)
ls /home/z/my-project/pg/data/PG_VERSION             # PG data (may be stale)
ls /home/z/redis/root/usr/bin/redis-server           # Redis build
ls /home/z/my-project/ledgersg/apps/backend/.venv    # the venv
ls /home/z/my-project/ledgersg/apps/web/node_modules # node_modules
ls /home/z/.cache/ms-playwright/                     # chromium builds
```

The three observed recycle shapes (all walked live, sessions 76–179):

- **Full survival** (the best case): PG running with data, Redis PONG,
  venv + node_modules + chromium intact — go straight to §7.
- **PG partial survival** (the P39 shape): the deb cache and extracted
  root survive but `pg/data` lost its empty housekeeping subdirs
  (`pg_notify` etc.) or holds a stale cluster — re-run the setup script
  (§2); it re-extracts idempotently and re-initdbs as needed.
- **Full wipe** (this session's shape): everything gone — run every
  section below.

If the repo itself is gone, re-clone it first (the remote is the source
of truth; local uncommitted work does not survive):

```bash
git clone https://github.com/nordeim/ledgersg.git /home/z/my-project/ledgersg
cd /home/z/my-project/ledgersg && git log --oneline -1   # confirm the base
```

## 2. PostgreSQL 17 (rootless, via the repo's own script — the authoritative path)

**Do not hand-roll initdb.** `docs/setup_pg_z.sh` is the documented,
idempotent installer (per `skills/rootless-postgresql/SKILL.md`, adapted
to this repo's contract: prefix `/home/z/my-project/pg`, port 5432,
role `postgres`/`postgres`, db `app_db`). It handles deb re-extraction,
data-dir init, `pg_hba` password auth, and startup:

```bash
cd /home/z/my-project/ledgersg
export PATH=/home/z/my-project/pg/root/usr/lib/postgresql/17/bin:$PATH
# if a stale/half-alive data dir exists, stop it first:
pg_ctl stop -D /home/z/my-project/pg/data -m immediate 2>/dev/null
rm -rf /home/z/my-project/pg/data          # the script re-initdbs
bash docs/setup_pg_z.sh
# → "[pg] ready: postgresql://postgres:postgres@127.0.0.1:5432/app_db"
```

If the script prints `[pg] already running` but connections fail, the
stale data dir is confusing its guard — stop, wipe `pg/data`, re-run.

## 3. Roles, databases, and the SQL-First schema (§4 of DEPLOYMENT.md)

The schema is the source of truth (never `makemigrations`, never
`manage.py migrate` for the domain schema; the models are unmanaged
mirrors). Create the repo's roles and BOTH databases — the dev DB for
the dev servers, `test_ledgersg_dev` for pytest:

```bash
export PGPASSWORD=postgres
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE ROLE ledgersg LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;"
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE DATABASE ledgersg_dev OWNER ledgersg;"
psql -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE DATABASE test_ledgersg_dev OWNER ledgersg;"

cd apps/backend
export PGPASSWORD=ledgersg_secret_to_change
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev      -f database_schema.sql
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f database_schema.sql

# the verification (DEPLOYMENT §4's own numbers):
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"
# 30
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;"
# 99
```

The schema file's §15 provisions `ledgersg_app` itself with the
documented placeholder password — exactly what the RLS tests expect.
The dev DB also needs the Django framework tables (the §15c block is in
the schema file; the dev server's `manage.py migrate` below completes
`public`) and the app-role grants:

```bash
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tA -c "
GRANT USAGE ON SCHEMA core, coa, gst, journal, invoicing, banking, audit TO ledgersg_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA core, coa, gst, journal, invoicing, banking, audit TO ledgersg_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA core, coa, gst, journal, invoicing, banking, audit TO ledgersg_app;"
```

## 4. Redis (rootless, built from source — required)

The backend 500s every org-scoped request with `tenant_context_error`
without Redis (the membership cache). No redis in the sandbox means
building 7.2.5 from source (a few minutes; run it in the background
while the venv/npm installs run):

```bash
mkdir -p /tmp/redis-dl && cd /tmp/redis-dl
curl -sL -o redis-7.2.5.tar.gz https://download.redis.io/releases/redis-7.2.5.tar.gz
tar xzf redis-7.2.5.tar.gz && cd redis-7.2.5
make -j$(nproc) redis-server
mkdir -p /home/z/redis/root/usr/bin
cp src/redis-server /home/z/redis/root/usr/bin/

# start it (daemonized; redis-cli is not built — verify over the socket):
mkdir -p /home/z/redis/data
/home/z/redis/root/usr/bin/redis-server --daemonize yes --dir /home/z/redis/data --port 6379
python3 - <<'PY'
import socket
s = socket.socket(); s.settimeout(2); s.connect(('127.0.0.1', 6379))
s.sendall(b'*1\r\n$4\r\nPING\r\n')
print('redis PING ->', s.recv(64).decode().strip())   # +PONG
PY
```

## 5. The backend venv + the web node_modules + the matching chromium

These three are independent — run them in parallel (each takes minutes).
The backend installs the pinned stack (`django==6.0.10`,
`pytest==9.0.3`, ~120 packages); the web pulls `@playwright/test`
`^1.58.2`; the chromium download must happen AFTER `npm install`
resolves the version (a cached older build is the classic trap):

```bash
# backend:
cd /home/z/my-project/ledgersg/apps/backend
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e ".[dev]"
.venv/bin/pip install pip-audit            # for the audit gate

# web:
cd /home/z/my-project/ledgersg/apps/web
npm install
npx playwright install chromium            # AFTER npm install — must match 1.58.2
npx playwright --version                   # 1.58.2
ls /home/z/.cache/ms-playwright/           # chromium-1208 present
```

## 6. The .env files (verbatim from .env.example — see §0 conventions)

```bash
cd /home/z/my-project/ledgersg/apps/backend
sed -e 's/^DB_HOST=localhost/DB_HOST=127.0.0.1/' .env.example > .env
mkdir -p logs
grep "^LOG_DIR" .env      # /var/log/ledgersg  (leave the documented default)

cd ../web
grep -vE "^#|^$" .env.example > .env.local
# → NEXT_PUBLIC_API_URL=http://localhost:8000
# → NEXT_OUTPUT_MODE=standalone
```

## 7. Start both dev servers + bootstrap the canonical substrate

The dev server runs Django's framework migrate once (the §15c `public`
tables — the domain schema stays SQL-First), then the API comes up
(401 on login = no demo user yet, expected on a fresh DB), then the
repo's own bootstrap script builds the canonical demo book through the
API (the same book the e2e suite and the probes expect):

```bash
cd /home/z/my-project/ledgersg/apps/backend
.venv/bin/python manage.py migrate --noinput
nohup .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload \
  > /tmp/backend.log 2>&1 & disown
sleep 7
curl -s -o /dev/null -w "%{http_code}\n" -m 5 \
  -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'   # 401 first

cd /home/z/my-project/ledgersg
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
# → "[substrate] complete — the first e2e:full run has its data."

curl -s -o /dev/null -w "%{http_code}\n" -m 5 \
  -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'   # 200

cd apps/web
nohup npm run dev > /tmp/web.log 2>&1 & disown
sleep 14
curl -s -o /dev/null -w "%{http_code}\n" -m 8 http://127.0.0.1:3000/  # 307
```

(The `manage.py check` may print `django_ratelimit.W001` — the
RedisCache detection warning; it is the known-benign standing state.)

## 8. The readiness gate (run this before trusting the sandbox)

The fastest proof the whole stack is correct — the numbers are the
P79-era expectations; a mismatch localizes the broken layer:

```bash
cd /home/z/my-project/ledgersg/apps/backend
.venv/bin/python -m pytest -q        # 1281 passed, 0 failed, 0 skipped

cd ../web
npx vitest run                       # 795 passed (97 files)
npx tsc --noEmit && npx eslint .     # 0 / 0

cd /home/z/my-project/ledgersg
node scripts/mobile-nav-audit.js     # 17/17 passed
node scripts/translate-probe-session53.js   # PROBE PASS
apps/backend/.venv/bin/python scripts/mypy_ratchet.py   # 822/823 OK
apps/backend/.venv/bin/python scripts/env_example_sweep.py  # zero drift
```

The remaining matrix (e2e:full, probes, CI shape, build+CSP, audits,
rls_smoke) is documented in the repo's remediation reports; the four
lines above are the 10-minute readiness subset. For the rls_smoke
gate, the app-role server is:

```bash
cd apps/backend
DB_NAME=ledgersg_dev DB_USER=ledgersg_app DB_PASSWORD=CHANGE_ME_IN_PRODUCTION \
DB_HOST=127.0.0.1 DB_PORT=5432 DJANGO_SETTINGS_MODULE=config.settings.development \
nohup .venv/bin/python manage.py runserver 127.0.0.1:8001 --noreload \
  > /tmp/rls_backend.log 2>&1 & disown
cd /home/z/my-project/ledgersg
apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://127.0.0.1:8001
# → 13/13 steps green as ledgersg_app
pkill -f "runserver 127.0.0.1:8001"
```

## 9. Troubleshooting (the failure shapes and their one-line fixes)

| Symptom | Cause | Fix |
| --- | --- | --- |
| `schema "core" does not exist` (1000+ errors) | test DB empty/wiped | reload: `psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f database_schema.sql` |
| 13× `password authentication failed for user "ledgersg_app"` | custom app-role password | `ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';` |
| `test_log_dir_default_is_var_log_ledgersg` fails | `.env` overrode LOG_DIR | restore `LOG_DIR=/var/log/ledgersg` in `.env` |
| `null value in column "name" of relation "django_content_type"` | a `manage.py test`/migrate ran on the test DB | `DROP TABLE public.django_content_type CASCADE;` then reload the schema (§3) |
| `Executable doesn't exist ... chromium_headless_shell-1208` | cached chromium older than `@playwright/test` | `npx playwright install chromium` (after `npm install`) |
| backend 500s with `tenant_context_error` | Redis not running | §4 start + PING check |
| `database "test_ledgersg_dev" already exists` prompt on `manage.py test` | that runner is not this repo's (P79 deleted it) | use `pytest` only, per DEPLOYMENT §7 |
| p53/p54/p55 probe FAIL that passes on re-run | probe raced a concurrent suite | re-run sequentially; never overlap with suites |
| setup script says running but connect fails | stale `pg/data` half-alive | stop, `rm -rf pg/data`, re-run `docs/setup_pg_z.sh` |

## 10. Why this file exists

The sandbox recycles between sessions (three full rebuilds in the last
four sessions); a rebuild that follows this file is ~20 minutes and
ZERO test detours, versus the 90-minute multi-detour path the first
rebuild took. The §0 conventions are each a real, timed failure from a
previous session — the file exists so the next agent run does not pay
for them again. This file was written in the same session that
validated it end-to-end (every command above executed verbatim, in
order, on a fully-wiped sandbox; the readiness gate printed exactly the
documented numbers).
