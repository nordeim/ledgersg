# LedgerSG — Hostinger VPS Deployment Runbook (condensed)

> **Purpose:** one-page-to-scan, copy-pasteable distillation of the Hostinger VPS
> environment and the recurring deploy/verify procedure. It does not replace the
> canonical records — when a command or figure here disagrees with them, fix this
> file from them, not the reverse.
>
> **State as of 2027-01-01:** VPS at `fd32dd9b` (P345 + session-log
> commits; local HEAD identical), deployed and verified this wave
> (status Addendum 19). The delta from the P335 deployment was the full
> class: schema v1.2.108 → **v1.2.109**, web `src/` changed (18 files —
> rebuild mandatory), **package-lock.json changed** (npm install;
> pyproject unchanged — venv skippable). The §6 ritual stays retired;
> this wave needed **two env completions + one test-only host fix**
> (the noexec-tmp shim class, the dead-loopback stub class) — see §5
> env block. Census holds 48/158.
>
> **Canonical sources**
> - `docs/ledgersg-hostinger-vps-deployment_SKILL.md` — full install/operations
>   procedure, watchdog source (A.12), survival scripts (A.9), refresh appendix (A.13).
> - `docs/hostinger_vps_codebase_deployment_and_testing_status.md` — executed-run
>   record, Addenda 1–15 (latest = Addendum 15, P255 wipe).
> - `docs/changes_merge_request_with_justifications.md` — CR-1…CR-4 (merged at P215);
>   **CR-5** (host-path env seams) is still open and is recorded only in SKILL
>   lesson 35 + status Addendum 15.
> - `docs/hostinger-vps-watchdog-monitor.py` — workstation cron poller.
> - `scripts/_stamp_schema_rung.py`, `scripts/bootstrap_demo_substrate_session40.sh`,
>   `scripts/reset_substrate.py`, `scripts/rls_smoke.py`, `scripts/daemonize.py`.
>
> **Known stale statements in the canonical docs (do not propagate them):** see §11.

---

## 0. Manifest truth — read it, never hard-code wave numbers

Expected gate counts are whatever `scripts/status_manifest.json` says **at the
deployed commit** (it pins backend, web unit, e2e, badge; schema version and census
come from the schema header plus the load-time probes). Read it first on every refresh:

```bash
python3 -c "import json;d=json.load(open('scripts/status_manifest.json'));print(d)"
```

| Figure | P335-era (prior deploy) | P345-era (current, `fd32dd9b`) |
|---|---|---|
| Backend pytest | 5750 | **6084** |
| Frontend vitest | 1506 (189 files) | **1554 (195 files)** |
| e2e | 92 (21 always + 71 gated) | **94 (22 always + 72 gated)** |
| Badge total | 7348 | **7721** |
| Schema version | v1.2.108 | **v1.2.109** |
| Census — dev | 48 objects / 158 policies | 48 / 158 |
| Census — test | 50 / 158 (+2 framework) | 50 / 158 |

`rls_smoke` is always **17/17**. e2e is cage-blocked — see §11.4.

---

## 1. The box — environment card

| Item | Value |
|---|---|
| Host | `us-bos-web1510.main-hosting.eu`, kernel `5.14.0-687.66.2.el9_8.x86_64` (RHEL9 / CloudLinux + CageFS user virtualisation; **no `/etc/os-release`**) |
| Access | `ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163` |
| Public IP | `194.164.64.163` (`$PUBIP` in runbooks) |
| Home / repo | `/home/u413004886` · deployed tree `~/ledgersg` (clone of `github.com/nordeim/ledgersg.git`) |
| Privilege | **No root, no sudo, no systemd, no cron/at** inside the cage |
| Load / CPUs | 64 CPUs visible, host load 25–35 continuously; thread creation is rationed |
| Disk | Large shared volume; pressure shows as CPU/thread starvation, not disk-full |
| `/tmp` | **`noexec`**, wiped on workstation reboot — build/install in `$HOME` |
| Stability | Periodic **mass-kills** (watchdog + services die together) and multi-minute freezes; disk state always survives |
| Public domain | `https://velvety-olivedrab-narwhal-24.hostingersite.com` (the only externally reachable HTTP path) |
| Tool binaries | `~/bin` symlinks to `~/pgsql/usr/pgsql-17/bin/*`, `~/node24` (Node v24.24.0), `~/redis/root/usr/bin/redis-server` |
| Logs | `/tmp/backend.log`, `/tmp/backend-8001.log`, `/tmp/web.log`, `/tmp/bridge-web.log`, `/tmp/bridge-api.log`, `~/logs/watchdog.log`, `~/logs/watchdog-guard.log` |
| PID files | `/tmp/daemon-{backend,backend8001,web,bridge-web,bridge-api,watchdog,watchdog-guard}.pid`, `~/redis/redis.pid` |

### 1.1 The five quirks that dictate every workaround

| Quirk | Consequence |
|---|---|
| **Loopback TCP is dead** — bind succeeds, connect from anything in-cage (even process→own listener) returns `ECONNREFUSED` | PostgreSQL via **Unix socket** `~/pgrun`; HTTP services bind `0.0.0.0`; in-box clients use the **public-IP hairpin** `194.164.64.163` |
| **Port 6379 is deny-listed** | Redis on **:16379** with `requirepass` (`~/.redis_pass`, mode 600); verify with a raw RESP client, not `ss`/`netstat` (blind in cage) |
| **Inbound internet → non-standard ports is firewalled** | Only the Hostinger domain on 80/443 is reachable; served through a PHP front controller over Unix sockets (§9) |
| **No `gcc`/`cc`/`clang`** (`g++` exists but breaks Redis Lua) | Redis built with `zig cc`, `make -j1`, `MALLOC=libc`; Python package installs that need compilation use prebuilt wheels |
| **64 CPUs but thread creation is rationed** (`pthread_create: Resource temporarily unavailable`) | **`taskset -c 0,1` on every heavyweight tool** — Next build/dev, ruff, pytest, vitest, Playwright |

### 1.2 Topology and canonical paths

| Component | Path / endpoint | Notes |
|---|---|---|
| PostgreSQL 17 | cluster `~/pgdata`, port 5432, socket dir `~/pgrun` | binaries `~/pgsql/usr/pgsql-17/bin`; superuser `ledgersg` / `ledgersg_secret_to_change`; app role `ledgersg_app` / `CHANGE_ME_IN_PRODUCTION`; `max_connections` raised to 100 via `ALTER SYSTEM` |
| Databases | `ledgersg_dev`, `test_ledgersg_dev` | Both loaded from `database_schema.sql`; test DB carries +2 framework tables (`core.auth_group`, `core.auth_group_permissions`) |
| Redis 7.2.5 | `~/redis/root/usr/bin/redis-server`, `:16379` | no `redis-cli` in the tree — flush via the backend venv's `redis` client |
| Node | `~/node24` (v24.24.0, npm 11.21.3) linked from `~/bin` | **Node 26 breaks one vitest file — stay on Node 24** |
| API `:8000` (role `ledgersg`) | `daemonize.py backend … runserver 0.0.0.0:8000 --noreload` | dev-path serving |
| API `:8001` (role `ledgersg_app`) | `DB_USER=ledgersg_app DB_PASSWORD=CHANGE_ME_IN_PRODUCTION DB_HOST=/home/u413004886/pgrun … :8001 --noreload` | exists for `rls_smoke` |
| Web `:3000` | `PORT=3000 HOSTNAME=0.0.0.0 NODE_ENV=production taskset -c 0,1 node .next/standalone/server.js` | standalone build; never the dev server in steady state |
| Domain bridges | `~/unixbridge.py` → `~/pgrun/web.sock` (→ :3000), `~/pgrun/api.sock` (→ :8000) | load-bearing: if either dies the public domain 502s |
| Domain docroot | `~/domains/velvety-olivedrab-narwhal-24.hostingersite.com/public_html/` | `index.php` + `.htaccess`; Hostinger placeholder kept as `default.php.hostinger-placeholder.bak` |
| Watchdog / guard | `~/ledgersg_watchdog.py`, `~/ledgersg_watchdog.py --guard` | started via `scripts/daemonize.py`; heartbeat `~/watchdog.heartbeat`; logs under `~/logs/` |
| Venv | `~/ledgersg/apps/backend/.venv` | Django 6.0.11, test deps installed (`pip install -e ".[dev]"`) |
| Backups | `~/backups/pre-wipe-<UTC timestamp>/` | one fresh `pg_dump -Fc` pair per wave; purge older sets first, new pair purgeable after acceptance |
| Workstation poller | `docs/hostinger-vps-watchdog-monitor.py` | cron `/etc/cron.d/pete-jobs`: `*/2 * * * * pete /opt/venv/bin/python3 /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py`; log `~/.local/state/ledgersg-poller/poller.log` |

### 1.3 Environment files (secrets live only on the VPS)

`apps/backend/.env` (copied from `.env.example`, never committed):

| Key | Value |
|---|---|
| `DB_HOST` | `/home/u413004886/pgrun` |
| `DB_PORT` | `5432` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` | `ledgersg_dev` / `ledgersg` / `ledgersg_secret_to_change` |
| `REDIS_URL` | `redis://:<pass>@194.164.64.163:16379/0` (from `~/.redis_pass`) |
| `ALLOWED_HOSTS` | domain + `194.164.64.163` + localhost forms, as needed by the domain proxy |
| `CORS_ALLOWED_ORIGINS`, `INVITATION_WEB_URL`, `WEBAUTHN_ORIGIN`, `WEBAUTHN_RP_ID` | **same-origin public domain** form (`https://velvety-olivedrab-narwhal-24.hostingersite.com`) once the domain works; otherwise the `http://194.164.64.163:3000` dev form |
| `LOG_DIR` | leave default (`/var/log/ledgersg`) — a test asserts the documented default |
| `SECRET_KEY` | random `token_urlsafe(48)` (never the placeholder) |

`apps/web/.env.local`: `NEXT_PUBLIC_API_URL` (same-origin domain or `http://194.164.64.163:8000`),
`NEXT_OUTPUT_MODE=standalone`.

---

## 2. Keep-alive architecture (four independent layers)

| Layer | What it does | Where |
|---|---|---|
| 1. Watchdog daemon | 15 s tick; restarts a service after 3 consecutive failed checks; per-service backoff `min(60·2^level, 300)` s; **bounded** distress guard: on ≥4 simultaneous failures defer 4 ticks, then priority recovery one-per-tick in order `postgresql → redis → bridge-api → backend8000 → backend8001 → bridge-web → web`; heartbeat rewritten each tick | `~/ledgersg_watchdog.py` (source in SKILL A.12) |
| 2. Guard | revives the watchdog when heartbeat ages >75 s | `~/ledgersg_watchdog.py --guard` |
| 3. Login-profile ensure | on SSH login, revives watchdog + guard if absent and heartbeat >120 s | `~/.profile` block |
| 4. Workstation poller | independent failure domain; probes domain health, SSHes `--status` + heartbeat age + anchored process counts; tier-1 profile revival, tier-2 anchored spawn/pidfile repair, ≥4-poll DOWN streak escalates to anchored watchdog restart (10-min cooldown) | cron `/etc/cron.d/pete-jobs` every 2 min |

**Supervised set (7/7):** `postgresql`, `redis`, `backend8000`, `backend8001`, `web`,
`bridge-web`, `bridge-api`. **Hard limit:** nothing inside the cage can revive a dead
watchdog; if the workstation is off and the guard + profile both fail, recovery waits
for the next SSH login or manual A.9 restart.

Watchdog/guard commands:

```bash
# start (watchdog first; let it converge the 7 services, then guard)
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" \
  /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'

# verify
python3 ~/ledgersg_watchdog.py --status        # table + exit 0 only if 7/7 UP
cat ~/watchdog.heartbeat
pgrep -af 'ledgersg_watchdog[.]py'             # expect exactly 2 (daemon + --guard)
# assert pidfile PID == actual PID for both; a flock-refused respawn can leave a dead PID
```

---

## 3. Choosing the deploy path

Classify the upstream delta first; the answers select the steps.

```bash
cd ~/ledgersg
git fetch origin && git log --oneline -3 origin/main
git status --short                                   # must be clean before pulling
git diff --name-only HEAD..origin/main | sed -n '1,120p'
# schema changed?        git diff --name-only HEAD..origin/main | grep -c database_schema.sql
# web src changed?       git diff --name-only HEAD..origin/main | grep -c '^apps/web/src/'
# deps changed?          git diff --name-only HEAD..origin/main | grep -E 'pyproject.toml|package-lock.json'
```

| Delta shape | Path |
|---|---|
| Backend/tests/docs only | pull + restart both backends (`manage.py check` first); optionally wipe |
| `apps/web/src` changed | web rebuild mandatory (wipe path step 10) |
| `database_schema.sql` changed | schema work mandatory — full wipe is the operator doctrine since P235 |
| `pyproject.toml` / `package-lock.json` changed | reinstall venv/npm deps before restart |

**Current P335→P345 delta (executed):** schema + web `src/` (18 files) +
`package-lock.json` — full wipe with web rebuild + npm install; pyproject
unchanged so the venv reinstall was skipped (provable from the delta grep).
The classification rule stands for the next wave: check those three answers
first.

---

## 4. Recurring wipe-and-redeploy runbook

Run steps in order. Long/quoting-sensitive scripts go in files and are `scp`d to the
VPS — never inline multi-line scripts inside `ssh '…'` (quote mangling has eaten
launches before).

```bash
SSH="ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163"
# every VPS shell below also wants:
#   export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
#   export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
```

### Step 1 — Recon and pull

```bash
$SSH 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"; cd ~/ledgersg && git status --short && git log --oneline -3'
$SSH 'cd ~/ledgersg && git pull --ff-only'          # user normally pulls upstream themselves
$SSH 'cd ~/ledgersg && git log --oneline -1 && python3 -c "import json;print(json.load(open(\"scripts/status_manifest.json\")))"'
```

### Step 2 — Purge older backups first (operator rule)

```bash
$SSH 'ls -d ~/backups/pre-* 2>/dev/null; # review, then delete everything except the newest prior set'
$SSH 'rm -rf ~/backups/pre-wipe-20261218T210827'    # example: the P255 rollback, now purgeable
```

Keep caches (`~/.cache`, `~/.npm`, Playwright browsers) intact — do not purge them.
Also purge stale rung extract directories if any.

### Step 3 — Take ONE fresh rollback pair

```bash
$SSH 'set -e; B=~/backups/pre-wipe-$(date -u +%Y%m%dT%H%M%S); mkdir -p "$B"
  pg_dump -Fc -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -f "$B/ledgersg_dev.dump"
  pg_dump -Fc -h "$HOME/pgrun" -U ledgersg -d test_ledgersg_dev -f "$B/test_ledgersg_dev.dump"
  for f in "$B"/*.dump; do pg_restore -l "$f" | wc -l; done; echo "$B"'
```

Expect a TOC line count comparable to the prior wave (P255: 1072 / 1073). Verify both
dumps before touching anything.

### Step 4 — Anchored stop

Stop the **watchdog + guard first**, then services — and use the **anchored/bracket
form** of the pattern (`ledgersg_watchdog[.]py`). The bare pattern matches your own
`bash -c` command line and kills your shell.

```bash
$SSH 'set -u
  # 1) stop supervisors by anchored match (bracket keeps the pattern from matching this shell)
  pkill -TERM -f "ledgersg_watchdog[.]py" || true
  sleep 2
  # 2) stop services via their daemonize pidfiles (bracket-safe pgrep for leftovers)
  for p in /tmp/daemon-backend.pid /tmp/daemon-backend8001.pid /tmp/daemon-web.pid \
           /tmp/daemon-bridge-web.pid /tmp/daemon-bridge-api.pid; do
    [ -f "$p" ] && kill "$(cat "$p")" 2>/dev/null || true
  done
  # 3) postgres + redis
  pg_ctl -D ~/pgdata -m fast -w stop 2>/dev/null || true
  [ -f ~/redis/redis.pid ] && kill "$(cat ~/redis/redis.pid)" 2>/dev/null || true
  sleep 3
  pgrep -af "runserver|next-server|standalone/server[.]js|unixbridge[.]py|redis-server.*16379|ledgersg_watchdog[.]py" || echo "all stopped"'
```

Do not drop the databases until `all stopped` (or only the unrelated poller-side
processes) is reported. Keep backups from step 3 as the only rollback.

**PG seam (learned 2026-12-26):** step 4 as written STOPS PostgreSQL, but
step 5 needs it up. Either stop only the services in step 4 and leave PG
running, or restart it before step 5. And never chain `pg_ctl -w start` with
a follow-up command via `&&` in the same ssh invocation — under host load
the wait loop can outlive a client-side ssh timeout, the start completes
server-side, and the chained follow-up silently never runs. Probe state
(`pg_isready`) instead.

### Step 5 — Drop and recreate both databases

```bash
$SSH 'set -e; export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS ledgersg_dev;"
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS test_ledgersg_dev;"
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE ledgersg_dev OWNER ledgersg;"
  psql -h "$HOME/pgrun" -U ledgersg -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE test_ledgersg_dev OWNER ledgersg;"'
```

### Step 6 — Fresh schema load (both DBs), with the app-role bootstrap seam

`app_password` must be supplied or schema v1.2.23+ leaves `ledgersg_app` unable to log in.

```bash
$SSH 'set -e; export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
  for db in ledgersg_dev test_ledgersg_dev; do
    psql -h "$HOME/pgrun" -U ledgersg -d "$db" -v ON_ERROR_STOP=1 \
      --set=app_password=CHANGE_ME_IN_PRODUCTION \
      -f ~/ledgersg/apps/backend/database_schema.sql > "/tmp/schema_$db.log" 2>&1
    echo "$db rc=$?"; grep -c "^ERROR" "/tmp/schema_$db.log" || true
  done'
```

Acceptance: both rc=0, zero `ERROR` lines, and census = the post-load pair
(currently **48 objects / 157 policies** on both). The full `ON_ERROR_STOP` load is
the proof that upstream's fresh-boot dependency order holds.

### Step 7 — Framework tables: `manage.py migrate` on both DBs

Domain tables are schema-managed (`managed = False`); **only framework tables**
(`django_*`, `auth_*`, `token_blacklist_*`) come from Django migrations.

```bash
$SSH 'set -e; export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
  cd ~/ledgersg/apps/backend
  # dev DB (development settings from .env)
  .venv/bin/python manage.py migrate --noinput
  # test DB (testing settings; DB_NAME is read from the environment only)
  DB_NAME=test_ledgersg_dev .venv/bin/python manage.py migrate --noinput --settings=config.settings.testing'
```

Expect framework tables to land under `core` because of the core-first search_path —
step 8 fixes placement. A census overshoot here is expected, not drift.

### Step 8 — Framework placement fix + test FK re-add

Target end state:

- **dev DB**: census back to the schema pair (48/157) — no framework tables counted
  in `core`.
- **test DB**: census = pair + 2 (50/157), with `core.auth_group` and
  `core.auth_group_permissions` as the only framework tables left in `core`
  (the `public` twins handled per the move rule).
- On test, CASCADE-dropping `core.auth_permission` drops the
  `auth_group_permissions → auth_permission` FK — **re-add it** (documented constraint
  name in `summary_6.md` line 64: `auth_group_pe_permission_id_fk_auth_permission_id`),
  then verify with `\d core.auth_group_permissions` / `pg_constraint`.

Operational move rule (executed ad hoc each wipe; probe before and after):

1. Enumerate non-`public` framework tables per DB (`django_*`, `auth_*`,
   `token_blacklist_*`) with their schema.
2. Where a `public` twin exists, drop the `core` copy; otherwise move it with
   `ALTER TABLE core.<t> SET SCHEMA public;` (order FKs safely — or drop/re-add the
   affected FK after the move).
3. On test, keep `auth_group` + `auth_group_permissions` in `core`; drop
   `core.auth_permission` CASCADE only if it is an intruder in that wave, then re-add
   the `auth_group_permissions` FK to `auth_permission`.
4. Re-run the census probes; accept only dev = schema pair, test = pair + 2.
5. **Drop order matters twice** (learned 2026-12-26): `django_admin_log` before
   `django_content_type` (admin_log FKs it), AND `django_celery_beat_periodictask`
   FIRST of the celery set (it FKs all four schedule tables — an alphabetical
   drop dies mid-script). Keep the placement script idempotent (`IF EXISTS`
   everywhere) so a continuation pass works after a mid-script dependency death.

### Step 9 — Ledger stamp (mandatory wipe step since P255)

A fresh schema load only seeds the `fresh-boot` sentinel; the P244 `a3` gate demands
an **apply-path** ledger row for the header schema version, and the stamp is
truthful (this wipe did install the file).

```bash
$SSH 'cd ~/ledgersg
  env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change \
      PG_BIN="$HOME/pgsql/usr/pgsql-17/bin" \
      PGDATABASE=ledgersg_dev PGTESTDATABASE=test_ledgersg_dev \
      apps/backend/.venv/bin/python scripts/_stamp_schema_rung.py \
      --applied-by wipe-fresh-load'
```

### Step 10 — Web rebuild (only if `apps/web/src` changed)

Skip when the delta touches no `apps/web/src`. When required:

```bash
$SSH 'set -e; export PATH="$HOME/bin:$HOME/node24/bin:$PATH"
  cd ~/ledgersg/apps/web
  rm -rf .next/standalone
  CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack
  cp -r .next/static .next/standalone/.next/
  test -f .next/standalone/server.js && echo "standalone ready"'
```

`--webpack` is mandatory — Turbopack's CSS worker dies on this host.
`CIRCLE_NODE_TOTAL=3` caps Next's worker farm. If deps changed, run `npm install`
first (lockfile is `package-lock.json` — npm, not pnpm).

### Step 11 — Redis flush (both DBs) and start the stack

**Ordering seam (learned 2026-12-26):** after a FULL stop, Redis is down — a
literal flush-first script dies on `ConnectionRefused` and, under `set -e`,
aborts BEFORE the watchdog ever starts. Start the watchdog first, let it
converge (60–75s, plus its bounded distress-guard recovery), THEN flush.

No `redis-cli` binary exists; use the backend venv's `redis` client:

```bash
$SSH 'cd ~/ledgersg/apps/backend && .venv/bin/python - <<'"'"'PY'"'"'
import redis, pathlib
pw = pathlib.Path.home().joinpath(".redis_pass").read_text().strip()
for db in (0, 1):
    r = redis.Redis(host="194.164.64.163", port=16379, password=pw, db=db)
    print(f"db{db} flushed={r.flushdb()}")
PY'
```

Start via the watchdog (it converges the 7 services) or manually through
`daemonize.py` with the exact commands in §1.2. Then:

```bash
$SSH 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
  python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" \
    /usr/bin/bash -lc "exec python3 ~/ledgersg_watchdog.py"
  sleep 60
  python3 ~/ledgersg_watchdog.py --status            # accept only 7/7 UP
  python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" \
    /usr/bin/bash -lc "exec python3 ~/ledgersg_watchdog.py --guard"
  sleep 25
  # pidfile == actual PID for watchdog + guard
  for n in watchdog watchdog-guard; do
    echo "$n pidfile=$(cat /tmp/daemon-$n.pid)";
  done
  pgrep -af "ledgersg_watchdog[.]py"'
```

### Step 12 — Bootstrap demo substrate + canonical reset

```bash
$SSH 'cd ~/ledgersg && export PATH="$HOME/bin:$PATH"
  bash scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000
  # exit 0; steps 3b/4a/4b/4c/5 OK'
$SSH 'cd ~/ledgersg && apps/backend/.venv/bin/python scripts/reset_substrate.py'
```

Accept exactly:

```
RESET OK — canonical 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) ·
4 contact(s) · probe set 0 users / 0 orgs · audit orphan(s) 0 · aged 1417.00
```

Bootstrap mints a **new demo-org UUID every wipe** — discover it from the org list
(`GET /api/v1/organisations/`) or the demo user's memberships; never hard-code the
prior id. Count substrate by **org id**, not by org name (re-runs can mint multiple
orgs with the same "Ledger Demo Pte Ltd" name).

### Step 13 — Battery

See §5. Host patches must be applied **whole, in one pass** before pytest (§6)
— RETIRED at PR-4; today the env block above is the whole preparation.

**Instability ritual (P345 lesson, 2027-01-01):** on a flaky day (repeated
`pg start` lines in `~/logs/watchdog.log`, or a run aborted with
`connection refused … .s.PGSQL.5432` everywhere), probe PG stability three
times (`pg_isready`) BEFORE launching the suite; treat a run whose failures
are ALL connection-refused-to-socket as aborted-by-host, never as code
evidence; reconverge 7/7 first (the watchdog+guard pair itself can die in
a mass-kill — relaunch watchdog, wait for 7/7, then guard), then re-run.

### Step 14 — External sweep

Run from the workstation over the public domain (§9). Include:

- `/` → **307**; `/login` → **200**; `/api/v1/health/` → **200**; `/api/v1/organisations/` unauthenticated → **401**.
- Demo login (`demo@ledgersg.sg` / `demo1234pass`) → **200** (token under `tokens.access`).
- Authenticated, same-origin: org list shows the new org id; `GET /api/v1/{org}/settings/` → 200
  (demo org reads `igds_verification: "none"`, `igds_approved: false`); `filing-break-glass` → 200 `NONE`;
  `uen-claim` → 200 `PENDING`; `GET /api/v1/{org}/gst/returns/` → 200.
- `tail -1 ~/.local/state/ledgersg-poller/poller.log` — expect healthy tick,
  `up=7 down=[]`, `watchdog_procs=1 guard_procs=1`.

**Same-origin rule:** drive every domain request from
`https://velvety-olivedrab-narwhal-24.hostingersite.com` (page + `/api/v1`). Never mix
localhost/IP forms — the SameSite refresh cookie breaks and you get phantom 401s.

### Step 15 — Docs sync and cleanup

- Append a status addendum + SKILL lesson for the wave; hash-sync
  `docs/ledgersg-hostinger-vps-deployment_SKILL.md` and
  `docs/hostinger_vps_codebase_deployment_and_testing_status.md` to the VPS
  `~/ledgersg-hostinger-vps-deployment_SKILL.md` /
  `~/codebase_deployment_and_testing_status.md`, and to
  `~/.agents/skills/hostinger-vps-deployment/SKILL.md` where applicable.
- Restore the test tree after the battery: `git checkout -- apps/backend/tests/`.
- Confirm VPS `git status --short` is clean (only untracked `.env*`, `.venv`,
  `node_modules` expected).
- Leave the fresh backup rollback in place until acceptance; purge it on the next wave.

---

## 5. Test battery (order matters, everything `taskset -c 0,1`)

Expected counts come from the manifest at the deployed commit (§0). P335-era
targets: pytest **6084**, vitest **1554 (195 files)**, rls_smoke **17/17**.

```bash
$SSH 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"   # python3 lives ONLY in ~/bin
  # THE SHELL HEADER, VERBATIM — plain psql works without the libs, but psql's
  # \connect code path (the p330 dumpall-replay rehearsal) DIES with
  # "symbol lookup error: undefined symbol" (exit 127) unless these are set
  export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
  export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
  export TEST_PG_HOST="$HOME/pgrun"
  export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
  export DB_HOST="$HOME/pgrun" DB_USER=ledgersg
  export PGHOST="$HOME/pgrun"   # rung-apply scripts probe PGHOST (default 127.0.0.1 is dead here)
  export PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql"   # the BINARY path — a DIRECTORY shape makes the live-psql families PermissionError (the zero-skip recipe)
  export PGPASSWORD=ledgersg_secret_to_change   # without PG_BIN (binary) + PGPASSWORD: 7 rows self-skip (5743+7S)
  export TMPDIR="$HOME/tmp-exec"   # /tmp is NOEXEC here — pytest tmp_path shims (the p337 recording docker fake) cannot exec under /tmp/pytest-* (rc=126); mkdir -p ~/tmp-exec && chmod 700 ~/tmp-exec before the battery

  # 1) lint / type gates
  cd ~/ledgersg/apps/backend
  taskset -c 0,1 .venv/bin/ruff check .
  taskset -c 0,1 .venv/bin/ruff check --select \
    W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108 \
    apps common config tests
  cd ~/ledgersg/apps/web
  taskset -c 0,1 npx tsc --noEmit
  taskset -c 0,1 npx eslint .

  # 2) pytest — SINGLE PROCESS ONLY (no -n/xdist: it mints schema-less gw DBs)
  cd ~/ledgersg/apps/backend
  nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-full.log 2>&1 &

  # 3) rls_smoke — from repo root, against :8001
  cd ~/ledgersg
  apps/backend/.venv/bin/python scripts/rls_smoke.py \
    --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log

  # 4) vitest — Node 24 only (Node 26 fails one file)
  cd ~/ledgersg/apps/web
  taskset -c 0,1 npm test'
```

Poll `/tmp/pytest-full.log`; do not relaunch duplicates. A suite run killed mid-flight
leaves committed rows in the test DB — clear strays (FK order: allocations before
documents) before trusting the next verdict.

**Conditional skip clearing:** `test_the_live_on_error_stop_fresh_boot_load`
(`tests/security/test_docker_backend_stack_p110.py`) is env-driven (`PGBIN_PSQL`,
`DB_HOST`, `DB_USER` exported above) and must be **passing, not skipped**; total must
equal the manifest (0 skipped).

### 5.1 e2e — the honest cage limitation

Playwright Chromium cannot reliably launch/resize under the cage thread limit.
Best-known config is stock config + `PLAYWRIGHT_BASE_URL` + headless shell.
**The probe's semantics changed upstream at P335:** `mobile-nav-ci.spec.ts`
was refactored to carry ONLY the 4 interaction-heavy tests (the historical
11-passing static rows moved into the broader always set) — the isolated-file
probe now answers **0/4**, all four dying at Chromium launch, with BOTH
signatures visible (`browserType.launch: … has been closed` + `pthread_create:
Resource temporarily unavailable (11)` + `GPU process launch failed`). The
**full 21-test always-set run (`npx playwright test` with no E2E_API_URL — the
CI lane's exact shape) ABORTS the Node process itself in the cage** — do not
attempt it. Record the isolated-file 0/4 as **environment-blocked, not
app-red** (the canonical proof lives on the sandbox: 92/92 live, mobile-nav
17/17 at 13 viewports per the P335 record). Do not dress this up as green:

```bash
$SSH 'cd ~/ledgersg/apps/web && export PATH="$HOME/bin:$HOME/node24/bin:$PATH" \
  E2E_API_URL=http://194.164.64.163:8000 PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 \
  CI= taskset -c 0,1 npx playwright test e2e/mobile-nav-ci.spec.ts'
```

---

## 6. Host-patch set (CR-5 family) — **RETIRED at PR-4 (P307-era merge)**

> **Status (2026-12-30, the P335 wave — verified live):** the PR-4 family is
> merged upstream (`tests/_pg_seams.py` + the parity gate + the seam adoption
> + the p295 fixture + the substrate-tool fixes). **This wave ran with ZERO
> hand-patches and the tree stayed clean start to finish.** The section below
> is kept as the historical record of the ritual (and its failure modes); a
> future wave only needs the §5 env completion exports. If a battery failure
ever points at a host path/DSN again, first check the §5 env exports
> (especially `LD_LIBRARY_PATH`), then the tree's own gate:
> `pytest tests/security/test_no_unseamed_host_literals_pr4.py`.

Newer tests hard-code host-specific DSNs/paths. These are **VPS-local edits** to
`apps/backend/tests/`, applied right before the battery and restored afterwards.
Rules that each cost a run:

- **Grep-discover the set at patch time** — the list grows as upstream adds tests:

```bash
cd ~/ledgersg
grep -rn "host=localhost" apps/backend/tests/
grep -rn "host=127.0.0.1" apps/backend/tests/
grep -rn "/home/z/my-project" apps/backend/tests/
grep -rn -- "-h[[:space:]]*127.0.0.1" apps/backend/tests/
```

- **Apply the WHOLE set in one pass before running pytest.** Run 2 at P255 restored
  run 1's files and re-failed 14 rows — a half-patched tree is not evidence.
- **Never patch tree-wide.** `tests/security/test_host_adaptation_env_seams_p215.py`
  carries `host=127.0.0.1` as **assertion data**; a tree-wide sed breaks it. Exclude
  that file explicitly. `tests/security/test_docker_backend_stack_p110.py` is already
  env-driven and passes unpatched.
- **Restore after the battery:** `git checkout -- apps/backend/tests/` (also delete
  any generated `__pycache__` strays only if they don't belong).

Current P306-era set (**eleven files**; re-verify with the greps each wave) —
**RETIRED at PR-4 (P307, 2026-12-26):** the eleven files now ride the
`TEST_PG_HOST`/`PGBIN_PSQL`/`PG_BIN` seam (`apps/backend/tests/_pg_seams.py` —
the PR-4 FIX-2 adoption); the hand-patch ritual is DEAD. On a fresh VPS deploy
the battery is green with ONLY the env exports (`TEST_PG_HOST`, `PGBIN_PSQL`,
`PG_BIN`, `PGHOST`) — no `sed` patching, no per-file host editing. The table
below stays as the historical record of what the ritual used to hand-patch:

| File | Sites | Patch |
|---|---|---|
| `tests/invariants/test_journal_insert_seal_p224.py` | 2 | `host=localhost` → `host=/home/u413004886/pgrun` |
| `tests/security/test_journal_year_tenancy_seal_p226.py` | 1 | same |
| `tests/security/test_posting_txid_immutability_p227.py` | 1 | same |
| `tests/security/test_journal_db_invariants_p236.py` | 1 | same |
| `tests/security/test_schema_rung_history_p244.py` | ~13 | sandbox psql path → `$HOME/pgsql/usr/pgsql-17/bin`; `host=127.0.0.1` DSN and `"-h", "127.0.0.1"` → socket dir |
| `tests/gst/test_settlement_cash_linkage_p245.py` | 1 | `host=127.0.0.1` DSN → socket dir |
| `tests/security/test_migration_runner_p263.py` | ~9 | sandbox psql path + `PG_BIN` env values → VPS bin dir; `"-h", "127.0.0.1"` → socket dir |
| `tests/security/test_migration_machinery_p285.py` | ~6 | module `PGBIN` constant → VPS bin dir; `"-h", "127.0.0.1"` → socket dir |
| `tests/security/test_migration_machinery_tail_p286.py` | ~6 | same |
| `tests/security/test_migration_machinery_visibility_p287.py` | ~5 | same |
| `tests/security/test_era_pre_flight_p306.py` | 1 | **t7's LIVE host arg only** — anchor on the `("127.0.0.1","ledgersg")` positional pair (t2–t6/t8 hosts are monkeypatched-inert fixture data; NEVER blanket-sed this file) |

**Excluded by classification (never patch):** `test_host_adaptation_env_seams_p215.py` (assertion data), `test_docker_backend_stack_p95.py` (compose bind-IP assertion), `test_rung_tooling_era_p298.py` (docstring mention), `test_docker_backend_stack_p110.py` (env-driven), and the `PG_BIN`-pattern probes in `test_rung_v1_2_100_p294.py` / `test_apply_family_alignment_p295.py` / `test_era_pre_flight_p306.py` t7 (env-driven + skip-if-absent — they pass by exporting `PG_BIN`).

Plus three battery env completions (not patches): export `PGHOST=$HOME/pgrun` (rung-apply scripts probe it), export `PG_BIN` as the psql BINARY path (the p294/p295/p306 skip-guarded probes), and ensure an `rg` binary exists in `~/bin` (boot-check tests shell out to it).

**Fresh-test-DB seam (learned 2026-12-26):** `test_rung_v1_2_101_p295.py` d1c/d1d assume a committed `core.organisation` row with NO fixture — their suppliers (raw-psycopg autocommit tests in `tests/integration/`) run LATER in collection. On the sandbox they pass only via `--reuse-db` strays. On a freshly recreated test DB the FIRST full run fails exactly these 2; the residue-carrying re-run is green (5184/5184). If run 1 fails only these 2 rows on a fresh test DB: re-run the file as a subset (expect 9/9), then re-run the full suite — and register the upstream isolation defect. **CLOSED at PR-4 (P307):** the d1c/d1d pair now takes the conftest's own `test_organisation` fixture (PR-4 FIX-4) — the first full run on a freshly recreated test DB is green straight away; the subset-rerun workaround is no longer needed.

**Upstream fix (CR-5, open):** thread the `TEST_PG_HOST` env seam through all three
spellings (localhost DSNs, sandbox psql path, `127.0.0.1` subprocess/DSN hosts).
Once merged, the wave drops the sed patches and exports `TEST_PG_HOST` instead.
**CLOSED at PR-4 (P307, 2026-12-26):** the seam landed (`_pg_seams.py` + the eleven-file
adoption + the AST standing gate `test_no_unseamed_host_literals_pr4.py`) —
CR-5 is done; the battery runs green with the exports alone.

---

## 7. Public domain serving

```
browser ──HTTPS──> hcdn edge ──> LiteSpeed (.htaccess front controller)
  ──> public_html/index.php ──> Unix socket (~/pgrun/api.sock | ~/pgrun/web.sock)
  ──> ~/unixbridge.py ──> TCP hairpin 194.164.64.163:8000 | :3000 ──> Django | Next standalone
```

Measured dead ends (do not retry): `.htaccess RewriteRule [P]` degrades to a 302 to
the firewalled `IP:port`; PHP-context TCP to loopback or the public-IP hairpin is
`ECONNREFUSED` even though shell hairpin works. The Unix-socket bridge is the working
path. Every proxied response carries `x-ledgerproxy: php-unix-socket`. PHP-side
revival via `exec`/`shell_exec` was ruled out (disabled by LiteSpeed).

---

## 8. Troubleshooting map

| Symptom | Cause | Fix |
|---|---|---|
| `Connection refused` to `127.0.0.1` from a listening process | Loopback dead in cage | Use Unix sockets / public-IP hairpin; never debug as app/port issue |
| Listener ready, connect refused on exactly one port (6379) | Cage deny-list | High port `16379`; verify with raw RESP client |
| `pthread_create: Resource temporarily unavailable` / worker SIGABRT | 64-CPU thread rationing under load | `taskset -c 0,1`; avoid worker farms; retry in quieter load |
| `initdb` refuses data dir / PG will not start | Pre-created `pgdata/log` or partial extraction | `initdb` only on empty dir; create `pgdata/log` after; verify binary + `timezonesets` share sentinel |
| Tests connect with `localhost`/`127.0.0.1` and fail | Host-patch set missing or half-applied | Apply the whole §6 set in one pass, re-run failures with `--lf` |
| `auth_group_permissions` FK missing on test | CASCADE drop of `core.auth_permission` | Re-add FK (§4 step 8) |
| Ledger gate fails after a fresh load | Fresh load only seeds `fresh-boot` sentinel | Run `_stamp_schema_rung.py --applied-by wipe-fresh-load` (§4 step 9) |
| Shell dies when stopping watchdog | Bare `pgrep -f ledgersg_watchdog.py` matches own cmdline | Bracket form `ledgersg_watchdog[.]py` |
| Duplicate watchdog / dead PID in pidfile | Flock-refused respawn clobbers pidfile pre-exec | Stop both by anchored cmdline, restart watchdog then guard cleanly, assert pidfile == actual |
| Web serves stale 500s at high CPU | `.next` cache corrupted | `pkill -f next-server`, `rm -rf apps/web/.next`, restart one instance |
| Domain 502 while services report UP | Bridge dead | Restart `bridge-web` / `bridge-api` via watchdog or `daemonize.py` |
| SSH auth succeeds then channel closes; HTTP times out | Host freeze | Wait 3–5 min; expect PG died; restart per SKILL A.9; data intact |
| Local poller log shows stale heartbeat | Watchdog/guard died or frozen | Poller tier-1/2 revives; manually start watchdog then guard (§2) |

---

## 9. Discipline checklist (pre-flight and post-flight)

**Before starting**
- [ ] `git status --short` clean on VPS; manifest read at the deployed commit.
- [ ] Older `~/backups/pre-*` purged; fresh `pg_dump -Fc` pair verified with `pg_restore -l`.
- [ ] Path chosen from delta shape (restart-only vs wipe); web-rebuild need determined.
- [ ] Scripts that are long/quote-sensitive copied as files (`scp`), not inlined.

**During**
- [ ] Anchored stops only; DBs dropped only after all services confirmed stopped.
- [ ] Fresh `ON_ERROR_STOP` load rc=0, zero `ERROR` lines; census compared to manifest.
- [ ] Migrate both DBs; placement fixed; test FK present; ledger stamped.
- [ ] Host-patch set grepped and applied **whole**; p215 gate excluded; tree restored after.
- [ ] pytest single-process, 0 skipped, count == manifest; rls_smoke 17/17; vitest Node 24;
      e2e reported honestly as cage-blocked.
- [ ] Substrate bootstrapped and `RESET OK`; demo org discovered by id.

**After**
- [ ] `--status` 7/7 UP; guard running; pidfile PID == actual PID for watchdog + guard.
- [ ] External sweep same-origin all expected codes; poller healthy.
- [ ] Status addendum + SKILL lesson written and hash-synced; tree clean; rollback retained
      until acceptance.

---

## 10. Security and production posture (deliberate, not defects)

This deployment is the repo's **verified dev-path serving**: `runserver`, dev DB/Redis
passwords on disk, Redis on a public IP with `requirepass`, domain TLS terminated at
the edge. Before real use, execute SKILL §13.1: `config.settings.production`,
`DEBUG=false`, real `SECRET_KEY` + `ALLOWED_HOSTS`, Gunicorn behind the domain proxy,
standalone web build, rotate `ledgersg_app` and Redis passwords, and give passkeys a
real HTTPS origin (`WEBAUTHN_RP_ID`/`WEBAUTHN_ORIGIN`). Never commit the VPS `.env`
files or secrets; never print secret values in logs/transcripts.

---

## 11. Canonical-source caveats (known drift to fix when editing SKILL/status)

These are defects observed while reconciling the summaries against the canonical
files; this runbook uses the corrected values. Fixing them in the source docs is a
separate task.

1. **Census drift:** SKILL end-state/§4 still say `42/141`; live is **48/157**
   (test 50/157). The p213 gate pins test counts, not census, so it stays green while
   the prose is stale.
2. **vitest file count:** SKILL §11 says `1343 (161 files)`; P242 was 161, P255 is
   **165 files** (confirmed locally).
3. **`manage.py migrate` contradiction:** SKILL §4's "never run makemigrations"/SQL-first
   wording read literally conflicts with the wipe runbook, which **requires**
   `manage.py migrate --noinput` for framework tables (§4 step 7). The prohibition is
   about domain-table migrations, not framework tables.
4. **A.9 survival script starts the web with `npm run dev -- --webpack`**; the deployed
   shape is standalone `node .next/standalone/server.js`. Starting dev alongside the
   standalone instance can corrupt `.next` and exposes a dev server on the domain.
   Use the standalone command (or label A.9 clearly as initial/dev-path only).
5. **Status header commit line** still names the P205-era `2fb03f39` (and headline
   pytest 3594); the "Last refreshed" line is current. Move the commit into the
   addendum chain or mark the header historical.
6. **Recurring wipe procedure is not a first-class SKILL section** — it lives only in
   status Addenda 13–15 + lessons 33–35; A.13 is the superseded in-place ladder.
   Candidate: add A.15 "wipe-and-redeploy" pointing at this runbook.
7. **e2e in cage** is permanently environment-blocked; keep reporting 11/4 honestly as
   such, never as green.
8. **CR-5 remains open upstream** (host-path env seams across the three spellings);
   until merged, §6 applies each wave.

---

*End of condensed runbook. Full history and executed-wave records live in
`docs/hostinger_vps_codebase_deployment_and_testing_status.md` (Addenda 1–15) and
`docs/ledgersg-hostinger-vps-deployment_SKILL.md` (sections §0–§15, Appendices
A.1–A.14).*
