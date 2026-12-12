Reviewing the updated mirror docs and tunnel config first, then rebuilding. Checking what moved since the P192 build:
+5 commands, 10 thoughts, 4 reads
Diagnosis complete. The stale-pin class has recurred in new spots (runner census gate still 41 137, README web heading 1242, schema refs at v1.2.52) while the parity-gated lines are current (3449/1278). Fixing all pins before the wipe:
−1 command, 15 edits
← Editdocker/run_z_sandbox_tests.sh
#      read-only at /repo in api+web (the P170 mounts) and at#      read-only at /repo in api+web (the P170 mounts) and at
#      /repo-scripts in api, because the suites' repo-relative tests#      /repo-scripts in api, because the suites' repo-relative tests
#      (parents[4] root resolution, docs/, scripts/, .github/ walks)#      (parents[4] root resolution, docs/, scripts/, .github/ walks)
#      need the monorepo layout the per-app build contexts cannot give.#      need the monorepo layout the per-app build contexts cannot give.
#   2. Verifies the fail-closed census (39 objects / 129 policies, both#   2. Verifies the fail-closed census (42 objects / 141 policies, both
#      databases) and seeds the demo substrate through the API.#      databases) and seeds the demo substrate through the API.
#   3. Runs the backend suite (3449) from the MOUNTED tree#   3. Runs the backend suite (3449) from the MOUNTED tree
#      (/repo/apps/backend) with the orchestrator's env overrides —#      (/repo/apps/backend) with the orchestrator's env overrides —
#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,
← Editdocker/run_z_sandbox_tests.sh
#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,
#      testing settings — plus a loopback forwarder inside the api#      testing settings — plus a loopback forwarder inside the api
#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with
#      AUTH injection) for the tests that hardcode the host topology.#      AUTH injection) for the tests that hardcode the host topology.
#   4. Runs the web suite (1242) from the image tree (/app — its#   4. Runs the web suite (1278) from the image tree (/app — its
#      node_modules are complete; a stale host node_modules lacks#      node_modules are complete; a stale host node_modules lacks
#      declared deps such as tw-animate-css) with /docs symlinked to#      declared deps such as tw-animate-css) with /docs symlinked to
#      the mounted repo so the parity fixture resolves.#      the mounted repo so the parity fixture resolves.
#   5. Runs e2e:full (86) via the repo's own runner inside the web#   5. Runs e2e:full (86) via the repo's own runner inside the web
← Editdocker/run_z_sandbox_tests.sh
#      freshly minted corpus pair (the api container is recreated#      freshly minted corpus pair (the api container is recreated
#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain
#      api/web containers are restored.#      api/web containers are restored.
##
# EXPECTED (session_394 / P192 matrix, reproduced in the mirror):# EXPECTED (P199 matrix — the session_394 form at the manifest counts):
#   backend pytest 3449 passed · vitest 1278 passed · e2e 86 passed#   backend pytest 3449 passed · vitest 1278 passed · e2e 86 passed
##
# USAGE# USAGE
#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
← Editdocker/run_z_sandbox_tests.sh
  Z_SANDBOX_DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \  Z_SANDBOX_DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
  Z_SANDBOX_APP_PASSWORD="$Z_SANDBOX_APP_PASSWORD" \  Z_SANDBOX_APP_PASSWORD="$Z_SANDBOX_APP_PASSWORD" \
  Z_SANDBOX_REDIS_PASSWORD="$Z_SANDBOX_REDIS_PASSWORD" \  Z_SANDBOX_REDIS_PASSWORD="$Z_SANDBOX_REDIS_PASSWORD" \
  BREACH_EMAIL_CORPUS_FILE="$BREACH_EMAIL_CORPUS_FILE" \  BREACH_EMAIL_CORPUS_FILE="$BREACH_EMAIL_CORPUS_FILE" \
  Z_SANDBOX_TRUSTED_PROXIES="${Z_SANDBOX_TRUSTED_PROXIES:-}" \
  Z_SANDBOX_CORS_ORIGINS="${Z_SANDBOX_CORS_ORIGINS:-}" \
  Z_SANDBOX_WEBAUTHN_RP_ID="${Z_SANDBOX_WEBAUTHN_RP_ID:-localhost}" \
  Z_SANDBOX_WEBAUTHN_ORIGIN="${Z_SANDBOX_WEBAUTHN_ORIGIN:-http://localhost:3000}" \
  Z_SANDBOX_HEALTH_DETAIL_TOKEN="${Z_SANDBOX_HEALTH_DETAIL_TOKEN:-}" \
  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-http://api:8000}" \
  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-http://api:8000}" \  docker compose -f "$COMPOSE_FILE" "$@"; }
  docker compose -f "$COMPOSE_FILE" "$@"; }
log() { printf '\n=== %s ===\n' "$*"; }
log() { printf '\n=== %s ===\n' "$*"; }
← Editdocker/run_z_sandbox_tests.sh
sudo docker ps --filter name=z_sandbox \sudo docker ps --filter name=z_sandbox \
  --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'  --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

# ── 3. census verification (both databases, fail-closed pair) ───────# ── 3. census verification (both databases, fail-closed pair) ───────
log "census (expect 41 objects / 137 policies in BOTH databases)"log "census (expect 42 objects / 141 policies in BOTH databases)"
for db in ledgersg_dev test_ledgersg_dev; dofor db in ledgersg_dev test_ledgersg_dev; do
  # the initdb chain's own count (04-demo-substrate.sh): pg_class over  # the initdb chain's own count (04-demo-substrate.sh): pg_class over
  # the seven schemas EXCLUDING framework tables — a naive  # the seven schemas EXCLUDING framework tables — a naive
  # information_schema count reads high once migrate-created  # information_schema count reads high once migrate-created
← Editdocker/run_z_sandbox_tests.sh
  # django_*/auth_*/token_blacklist_* tables land in core (skill §8a-bis)  # django_*/auth_*/token_blacklist_* tables land in core (skill §8a-bis)
  pair=$(sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \  pair=$(sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")
  echo "$db: $pair"  echo "$db: $pair"
  [ "$pair" = "41 137" ] || { echo "CENSUS MISMATCH on $db"; exit 1; }  [ "$pair" = "42 141" ] || { echo "CENSUS MISMATCH on $db"; exit 1; }
donedone

# ── 4. demo substrate (idempotent; unlocks the demo account first) ──# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"log "demo substrate"
← Editdocker/README.md
against named containers needs no vars.against named containers needs no vars.

The `db` service (postgres:17-trixie — the same generation theThe `db` service (postgres:17-trixie — the same generation the
Debian 13 sandbox runs) loads the initdb chain on its **empty-volumeDebian 13 sandbox runs) loads the initdb chain on its **empty-volume
first boot**: `01-schema.sql` (the full v1.2.52 schema into `ledgersg_dev`) →first boot**: `01-schema.sql` (the full v1.2.57 schema into `ledgersg_dev`) →
`02-test-db.sh` (the same schema into `test_ledgersg_dev` — the`02-test-db.sh` (the same schema into `test_ledgersg_dev` — the
both-databases doctrine) → `03-app-role.sh` (the `ledgersg_app` role'sboth-databases doctrine) → `03-app-role.sh` (the `ledgersg_app` role's
password) → `04-demo-substrate.sh` (the both-DBs object-countpassword) → `04-demo-substrate.sh` (the both-DBs object-count
verification + the completion marker the healthcheck gates on).verification + the completion marker the healthcheck gates on).
← Editdocker/README.md
NUMERIC(19,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTSNUMERIC(19,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTS
box13_gl_variance NUMERIC(19,4` — on both databases; a volume morebox13_gl_variance NUMERIC(19,4` — on both databases; a volume more
than one rung behind must be wiped — the P185–P189 rungs add anthan one rung behind must be wiped — the P185–P189 rungs add an
index and two tables (`gst.reminder_delivery`,index and two tables (`gst.reminder_delivery`,
`gst.retained_asset`), so the 2026-12-12 refresh wiped the`gst.retained_asset`), and the P193–P198 rungs add a trigger,
v1.2.47 volume outright; fresh volumes simply boot at v1.2.52,ladder columns and the email-outbox table, so the 2026-12-12
census **41 objects / 137 policies** on both databases.)refreshes wiped the v1.2.47 and then the v1.2.52 volumes outright;
fresh volumes simply boot at v1.2.57, census **42 objects / 141
policies** on both databases.)

**Build time expectation:** the web build context is large (host**Build time expectation:** the web build context is large (host
`node_modules` rides along unless dockerignored — ~790 MB observed)`node_modules` rides along unless dockerignored — ~790 MB observed)
and its transfer dominated the first build (~7 min of a ~13 minand its transfer dominated the first build (~7 min of a ~13 min
← Editdocker/README.md
  at the root; any other top-level *directory* on the host (session  at the root; any other top-level *directory* on the host (session
  junk: `.venv`, `backup.docker`, …) fails it. The script moves such  junk: `.venv`, `backup.docker`, …) fails it. The script moves such
  dirs to a sibling backup dir for the backend run and restores them.  dirs to a sibling backup dir for the backend run and restores them.

### Web unit (expect 1242 passed, 151 files)### Web unit (expect 1278 passed, 154 files)

```bash```bash
docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'
docker exec -w /app z_sandbox_web npx vitest rundocker exec -w /app z_sandbox_web npx vitest run
← Editdocker/README.md
| 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) || 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) |
| 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` || 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` |
| 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) || 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) |
| 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) || 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) |
| 9 | census reads **above 41** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 41/137 || 9 | census reads **above 42** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 42/141 |
| 10 | git-dependent tests fail | no `git` in the backend image | `apt-get install git` in api (lost on recreate) || 10 | git-dependent tests fail | no `git` in the backend image | `apt-get install git` in api (lost on recreate) |
| 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture || 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture |
| 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) || 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) |
| 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames || 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames |
← Editdocker/README.md
   (`apps/core/services/membership_service.py`): same transaction-   (`apps/core/services/membership_service.py`): same transaction-
   local GUC pin before the save.   local GUC pin before the save.

Both fixes are behaviour-identical under the superuser posture (theBoth fixes are behaviour-identical under the superuser posture (the
backend suite: 3200 passed under the current manifest counts) and are pinned end-to-end bybackend suite: 3449 passed under the current manifest counts) and are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code`members.spec.ts`). **Any future non-org-scoped auth-surface code
that joins or writes org-scoped tables must pin the org GUC first** —that joins or writes org-scoped tables must pin the org GUC first** —
grep the two fix sites for the pattern.grep the two fix sites for the pattern.
← Editdocker/README.md

## Verification checklist## Verification checklist

```bash```bash
# census (framework-excluding form — see pitfall #9), both DBs -> 41 / 137:# census (framework-excluding form — see pitfall #9), both DBs -> 42 / 141:
docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%'"  "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%'"
curl -s http://127.0.0.1:8000/api/v1/health/     # 200, database connectedcurl -s http://127.0.0.1:8000/api/v1/health/     # 200, database connected
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/   # 307curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/   # 307
← Editdocker/z-sandbox-tests-execution_SKILL.md
for db in ledgersg_dev test_ledgersg_dev; dofor db in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)"    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)"
donedone
# expect: 41 137   (both databases)# expect: 42 141   (both databases)
``````

Use exactly this framework-excluding `pg_class` query (the initdbUse exactly this framework-excluding `pg_class` query (the initdb
chain's own `04-demo-substrate.sh` form). A naivechain's own `04-demo-substrate.sh` form). A naive
← Editdocker/z-sandbox-tests-execution_SKILL.md

Report back in exactly this shape:Report back in exactly this shape:

``````
census:      ledgersg_dev 41/137 · test_ledgersg_dev 41/137census:      ledgersg_dev 42/141 · test_ledgersg_dev 42/141
backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)
web:         <manifest> passed (<files> files)web:         <manifest> passed (<files> files)
e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)
stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)
$ bash -n docker/run_z_sandbox_tests.sh && echo SYNTAX-OK; grep -n "above 41\|41 137\|41/137" docker/z-sandbox-tests-execution_SKILL.md docker/README.md docker/run_z_sandbox_tests.sh; git diff --stat docker/
(3 earlier lines)
docker/z-sandbox-tests-execution_SKILL.md:444:matrix; the runner's census pin moved 39/129 → 41/137 with the
docker/README.md:27:> census 41/137 both databases): backend **3200 passed**, web
 docker/README.md                          | 18 ++++++++++--------
 docker/run_z_sandbox_tests.sh             | 15 ++++++++++-----
 docker/z-sandbox-tests-execution_SKILL.md |  4 ++--
 3 files changed, 22 insertions(+), 15 deletions(-)
← Editdocker/z-sandbox-tests-execution_SKILL.md
``````

Use exactly this framework-excluding `pg_class` query (the initdbUse exactly this framework-excluding `pg_class` query (the initdb
chain's own `04-demo-substrate.sh` form). A naivechain's own `04-demo-substrate.sh` form). A naive
`information_schema.tables` count reads **above 41** once migrate-created`information_schema.tables` count reads **above 42** once migrate-created
framework tables (`auth_group`, …) land in `core` — that isframework tables (`auth_group`, …) land in `core` — that is
counting-method drift, not schema drift (sandbox skill §8a-bis).counting-method drift, not schema drift (sandbox skill §8a-bis).

## 4. Demo substrate## 4. Demo substrate
Wiping the v1.2.52 volumes and running the canonical full cycle (build → fresh initdb at v1.2.57 → all three suites):
−1 command, 2 thoughts
$ sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compose -f docker/docker-compose-z-dev-sandbox.yml down -v 2>…
(44 earlier lines)
test_ledgersg_dev: 42 141

=== demo substrate ===
FAIL: no verification token in /tmp/backend.log (register + resend both silent)
SUBSTRATE FAILED
SCRIPT_EXIT=1
Thought: 2.8s
Diagnosing a substrate failure due to missing verification token from host log streaming after a possible backend logging path change.
Thought: 1.2s
Attributing the missing token to the outbox dispatcher not running in the mirror environment.
Substrate failed on a fresh DB — the verification token never appeared. This smells like the P197 email-outbox rung (mail now queues for a dispatcher the mirror deliberately doesn't run). Diagnosing before any retry:
+1 command
Root cause found — and it's plumbing, not the outbox: the verification email was dispatched inline and printed to the api container's stdout (visible in docker logs, outbox row SENT), but the runner's substrate step reads /tmp/backend.log on the host, which doesn't exist (the e2e leg already streams docker logs correctly; the substrate leg never got the same treatment — it passed at P192 only because a stale host log file happened to exist). Fixing the runner to stream the container log for the bootstrap, and documenting it:
−1 command, 4 edits, 1 read
← Editdocker/run_z_sandbox_tests.sh
# ── 4. demo substrate (idempotent; unlocks the demo account first) ──# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"log "demo substrate"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'" >/dev/null || true  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'" >/dev/null || true
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000 \# The P197 verify-email token rides the api container's stdout (the
  || { echo "SUBSTRATE FAILED"; exit 1; }
# console email backend) — the bootstrap reads it from a host log
# file (E2E_BACKEND_LOG), so stream `docker logs` for the duration
# (the same channel the e2e leg uses below; found live 2026-12-12 —
# without it a fresh-DB bootstrap dies "no verification token").
SUBSTRATE_LOG="$(mktemp /tmp/z-sandbox-substrate-log.XXXXXX)"
sudo docker logs -f z_sandbox_api > "$SUBSTRATE_LOG" 2>&1 &
STREAMER_PID=$!
sleep 2
E2E_BACKEND_LOG="$SUBSTRATE_LOG" \
  bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
substrate_rc=$?
kill "$STREAMER_PID" 2>/dev/null || true; STREAMER_PID=""
rm -f "$SUBSTRATE_LOG"
[ "$substrate_rc" = 0 ] || { echo "SUBSTRATE FAILED"; exit 1; }
code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
  http://127.0.0.1:8000/api/v1/auth/login/ -H 'Content-Type: application/json' \  http://127.0.0.1:8000/api/v1/auth/login/ -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')
echo "demo login HTTP $code (expect 200)"; [ "$code" = 200 ] || exit 1echo "demo login HTTP $code (expect 200)"; [ "$code" = 200 ] || exit 1
← Editdocker/README.md
# inside the api container (bash — the script is NOT python; the# inside the api container (bash — the script is NOT python; the
# /repo-scripts mount is the P170 repo-root mount's scripts/ subset):# /repo-scripts mount is the P170 repo-root mount's scripts/ subset):
docker exec z_sandbox_api bash /repo-scripts/bootstrap_demo_substrate_session40.sh \docker exec z_sandbox_api bash /repo-scripts/bootstrap_demo_substrate_session40.sh \
  http://127.0.0.1:8000  http://127.0.0.1:8000
# …or from the host against the published port:# …or from the host against the published port — BUT since P197 the
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000# register/verify step needs the verification token from the api
# container's stdout (the console email backend), so stream the
# container log to the file the bootstrap reads first (the canonical
# runner does exactly this; without it a fresh DB dies with
# "no verification token in /tmp/backend.log"):
sudo docker logs -f z_sandbox_api > /tmp/backend.log 2>&1 &
E2E_BACKEND_LOG=/tmp/backend.log \
  bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
```
```
It is idempotent — reuse-what-exists, exactly as `DEPLOYMENT.md` §9
It is idempotent — reuse-what-exists, exactly as `DEPLOYMENT.md` §9documents. If the demo login answers `account_locked` (a prior e2e
documents. If the demo login answers `account_locked` (a prior e2e
← Editdocker/README.md
| 17 | anything freshly installed "disappears" | recreates wipe the container layer (apt packages, chromium, forwarders, symlinks, `cp`'d fixes) | order: recreates first, installs second, streamer last; rebuild images for code changes || 17 | anything freshly installed "disappears" | recreates wipe the container layer (apt packages, chromium, forwarders, symlinks, `cp`'d fixes) | order: recreates first, installs second, streamer last; rebuild images for code changes |
| 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 86/86) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake || 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 86/86) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake |
| 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header || 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header |
| 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing, or env-driven cookie Domain (code change); see External access above || 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing, or env-driven cookie Domain (code change); see External access above |
| 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) |

## Bugs found by the mirror (fixed at source, P170)

Running as the least-privilege `ledgersg_app` role (which the native



## Bugs found by the mirror (fixed at source, P170)

Running as the least-privilege `ledgersg_app` role (which the native
$ grep -n "bootstrap_demo_substrate" docker/z-sandbox-tests-execution_SKILL.md | head -6; bash -n docker/run_z_sandbox_tests.sh && echo SYNTAX-OK
9:allowed-tools: Bash(sudo docker:*), Bash(sudo env:*), Bash(bash docker/run_z_sandbox_tests.sh:*), Bash(curl:*), Bash(bash scripts/bootstrap_demo_substrate_session40.sh:*)
138:bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # host path (canonical)
143:`/repo-scripts/bootstrap_demo_substrate_session40.sh` — **bash**, not
SYNTAX-OK
→Explored: 1 read
← Editdocker/z-sandbox-tests-execution_SKILL.md
```bash```bash
# unlock first (a prior e2e run can lock the shared demo account):# unlock first (a prior e2e run can lock the shared demo account):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'"  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'"
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # host path (canonical)sudo docker logs -f z_sandbox_api > /tmp/backend.log 2>&1 &   # P197: the verify token rides api stdout — stream it (else "no verification token")
E2E_BACKEND_LOG=/tmp/backend.log \
  bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # host path (canonical)
# expect: "[substrate] complete" — then demo login answers HTTP 200
```
# expect: "[substrate] complete" — then demo login answers HTTP 200
```(Inside api the same script lives at

(Inside api the same script lives at
Re-running the canonical procedure (images already built; the idempotent bootstrap heals the unverified demo user via the resend token now streamed from the container log):
−1 command, 2 thoughts
$ bash docker/run_z_sandbox_tests.sh --skip-build 2>&1 | tee /tmp/opencode/z-run-p199b.log | tail -40; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"
(33 earlier lines)
  e2e: FAIL (exit 1)
NAMES             STATUS
z_sandbox_web     Up 21 seconds (healthy)
z_sandbox_api     Up 42 seconds (healthy)
z_sandbox_db      Up 28 minutes (healthy)
z_sandbox_redis   Up 28 minutes (healthy)
SCRIPT_EXIT=1
Thought: 3.0s
Analyzing flaky e2e test failures due to docker logs replay causing incorrect email token extraction from backend logs.
Thought: 2.3s
Hypothesizing that async outbox dispatch via missing celery beat prevents invitation tokens from appearing in docker logs.
Backend 3449 ✓ and web 1278 ✓, but e2e is 82/86 — all four failures are the email-token specs (invitations ×2, members-invite, forced-reset). Same P197 outbox suspicion: invitation/reset mail may queue for a dispatcher the mirror doesn't run. Checking the outbox rows and the dispatch code path:
−2 commands, 3 thoughts
$ sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -c "SELECT status, count(*) FROM core.email_outbox GROUP BY status ORDER BY 2 DESC"; sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -c "SELECT kind, status, left(subject,50) AS subject, created_at FROM core.email_outbox ORDER BY cre…
(31 earlier lines)
185:    > 101 |     await expect(page).toHaveURL(/\/dashboard/, { timeout: 30_000 });
193:    test-results/forced-reset-The-forced-re-94c7c--is-refused-the-reset-cures-chromium/test-failed-1.png
212:    Error: locator.click: Error: strict mode violation: getByRole('button', { name: /^withdraw invitation$/i }) resolved to 2 elements:
224:      132 |     await expect(page.getByRole("dialog", { name: /withdraw invitation/i })).toBeVisible();
230:    test-results/members-Members-management-598b0-h-—-zero-membership-writes--chromium/test-failed-1.png
247:  4 failed
$ grep -rn "dispatch" apps/backend/apps/core/services/email_outbox_service.py | head -15; echo ---CALLERS---; grep -rn "email_outbox_service\.\|enqueue\|dispatch_pending\|flush_outbox" apps/backend/apps --include="*.py" | grep -v tests | head -25; echo ---MGMT-CMD---; ls apps/backend/apps/core/management/command…
(29 earlier lines)
__init__.py
dispatch_email_outbox.py
mfa_reseal_devices.py
apps/backend/apps/core/management/commands/dispatch_email_outbox.py
---SETTINGS---
apps/backend/config/settings/development.py:113:CELERY_TASK_ALWAYS_EAGER = config("CELERY_ALWAYS_EAGER", default=True, cast=bool)
Thought: 2.5s
Analyzing e2e test failures by separating token dispatch confirmation from UI timeout and prefill issues.
Thought: 5.3s
Pinpointing the regression to the verified-email gate causing unverified logins to return 401.
Thought: 1.7s
Investigating pipe and cat buffering delays plus duplicate invitation rows causing strict-mode test failures.
Outbox hypothesis disproven — all 21 rows are SENT (dispatch-at-queue-time works inline). The failures have distinct signatures; reading the exact failure contexts and the spec helpers:
+3 commands, 8 thoughts
Found divergence #1 definitively: the native runner verifies the forced-reset pair's email before arming (e2e-full-runner.mjs:166-189, added with the P197 verified-email gate), but the mirror script's manual arming only registers — so the pair is unverified and P197's login gate refuses it. Adding the verify step to the mirror arming:
−1 command, 1 edit, 2 thoughts
← Editdocker/run_z_sandbox_tests.sh
  reg_code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \  reg_code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
    http://127.0.0.1:8000/api/v1/auth/register/ -H 'Content-Type: application/json' \    http://127.0.0.1:8000/api/v1/auth/register/ -H 'Content-Type: application/json' \
    -d "{\"email\":\"$FR_EMAIL\",\"password\":\"$FR_PASS\",\"full_name\":\"E2E Forced Reset Probe\"}")    -d "{\"email\":\"$FR_EMAIL\",\"password\":\"$FR_PASS\",\"full_name\":\"E2E Forced Reset Probe\"}")
  echo "  dedicated pair registered HTTP $reg_code (corpus: 1 line)"  echo "  dedicated pair registered HTTP $reg_code (corpus: 1 line)"
  # P197 verified-email gates: an unverified pair cannot log in (the
  # state-blind 401) — verify it here exactly like the native runner
  # does (e2e-full-runner.mjs §1b): read the token from the delivered
  # email in the api stdout log, confirm, resend-as-fallback.
  fr_verify_token() {
    sudo docker logs z_sandbox_api 2>/dev/null | python3 -c '
import re, sys
raw = sys.stdin.read()
normalized = raw.replace("=3D", "=").replace("=\r\n", "").replace("=\n", "")
tokens = re.findall(r"verify-email\?token=([A-Za-z0-9_-]{20,})", normalized)
print(tokens[-1] if tokens else "None")
'
  }
  FR_TOKEN="None"
  for _ in 1 2 3 4 5; do
    FR_TOKEN="$(fr_verify_token)"
    [ "$FR_TOKEN" != "None" ] && break
    sleep 2
  done
  if [ "$FR_TOKEN" = "None" ]; then
    curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/verify-email/ \
      -H 'Content-Type: application/json' -d "{\"email\":\"$FR_EMAIL\"}" >/dev/null || true
    sleep 2; FR_TOKEN="$(fr_verify_token)"
  fi
  fr_confirm=$(curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/verify-email/confirm/ \
    -H 'Content-Type: application/json' -d "{\"token\":\"$FR_TOKEN\"}")
  echo "  dedicated pair verify confirm: $fr_confirm"

  log "e2e prep — HTTP forwarder in web + backend-log streamer"
  start_forwarder z_sandbox_web "LOOPBACK_HTTP=1"
  sudo docker logs -f z_sandbox_api 2>&1 \


  log "e2e prep — HTTP forwarder in web + backend-log streamer"
  start_forwarder z_sandbox_web "LOOPBACK_HTTP=1"
  sudo docker logs -f z_sandbox_api 2>&1 \
$ bash -n docker/run_z_sandbox_tests.sh && bash docker/run_z_sandbox_tests.sh --skip-build --e2e-only 2>&1 | tee /tmp/opencode/z-run-p199-e2e2.log | tail -30; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"
(25 earlier lines)
test_ledgersg_dev: 42 141

=== demo substrate ===
FAIL: no verification token in /tmp/z-sandbox-substrate-log.dBXtoZ (register + resend both silent)
SUBSTRATE FAILED
SCRIPT_EXIT=1
Thought: 2.7s
Diagnosing a Docker logs replay issue causing Substrate rerun failure due to full log history from a restored container.
Thought: 4.2s
Identifying the resend path as a no-op for verified users causing the missing token in replayed logs.
Substrate now fails on rerun — a different edge of the same channel change: the demo user is already verified, and the api container was recreated since verification, so neither the log history nor a resend (no-op for verified users) can produce a token. Reading the bootstrap's exact heal logic and checking what the resend actually did:
+1 command, 3 thoughts
The bootstrap script has no already-verified bypass — it demands a live token confirm even when the standing demo user is verified (resend is a calm no-op for verified accounts). The mirror-side fix: pre-check login + substrate completeness and skip the bootstrap on reruns (fresh volumes still take the full streamed path). Checking the documents endpoint shape first:
−2 commands, 1 edit, 2 thoughts
$ grep -n "documents/\|documents?" scripts/bootstrap_demo_substrate_session40.sh | head -6; sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT column_name FROM information_schema.columns WHERE table_schema='core' AND table_name='email_outbox' ORDER BY ordinal_position" | tr '\n' ' '
235:  INVOICES_JSON=$(curl -s "$API/invoicing/documents/?type=SALES_INVOICE&status=APPROVED" -H "Authorization: Bearer $TOKEN")
236:  CNS_JSON=$(curl -s "$API/invoicing/documents/?type=SALES_CREDIT_NOTE" -H "Authorization: Bearer $TOKEN")
267:    INVOICE_BODY=$(curl -s -X POST "$API/invoicing/documents/" "${AUTH[@]}" \
278:    INVOICE_APPROVE_BODY=$(curl -s -X POST "$API/invoicing/documents/$INVOICE_ID/approve/" "${AUTH[@]}" -d '{}')
306:  CN_LIST_JSON=$(curl -s "$API/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED" -H "Authorization: Bearer $TOKEN")
315:    ISSUE_DATE=$(jsonget "$(curl -s "$API/invoicing/documents/$INVOICE_ID/" -H "Authorization: Bearer $TOKEN")" 'd.get("issue_date","")')
id org_id user_id kind recipient_email subject body status claimed_at claim_expires_at attempts last_error sent_at created_at updated_at
← Editdocker/run_z_sandbox_tests.sh
# ── 4. demo substrate (idempotent; unlocks the demo account first) ──# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"log "demo substrate"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'" >/dev/null || true  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'" >/dev/null || true
# The P197 verify-email token rides the api container's stdout (the# Standing-substrate shortcut (found live 2026-12-12 on the P199
# console email backend) — the bootstrap reads it from a host log# rerun): the bootstrap's verify step demands a LIVE token confirm —
# file (E2E_BACKEND_LOG), so stream `docker logs` for the duration# for an already-verified standing demo user the resend is a calm
# (the same channel the e2e leg uses below; found live 2026-12-12 —# no-op and the api container's log history died with its last
# without it a fresh-DB bootstrap dies "no verification token").# recreate, so a rerun can never satisfy it. If the demo login already
SUBSTRATE_LOG="$(mktemp /tmp/z-sandbox-substrate-log.XXXXXX)"# answers AND the substrate documents exist, the bootstrap has
sudo docker logs -f z_sandbox_api > "$SUBSTRATE_LOG" 2>&1 &# already run to completion on this volume — skip it.
STREAMER_PID=$!demo_body=$(curl -s -m 10 -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
sleep 2  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')
E2E_BACKEND_LOG="$SUBSTRATE_LOG" \demo_token=$(printf '%s' "$demo_body" | python3 -c \
  bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
substrate_rc=$?  'import json,sys; print(json.load(sys.stdin).get("tokens",{}).get("access",""))' 2>/dev/null || true)
substrate_complete=0
kill "$STREAMER_PID" 2>/dev/null || true; STREAMER_PID=""if [ -n "$demo_token" ] && [ "$demo_token" != "None" ]; then
rm -f "$SUBSTRATE_LOG"  demo_org=$(curl -s -m 10 -H "Authorization: Bearer $demo_token" \
[ "$substrate_rc" = 0 ] || { echo "SUBSTRATE FAILED"; exit 1; }    http://127.0.0.1:8000/api/v1/organisations/ | python3 -c \
    'import json,sys; d=json.load(sys.stdin); print(((d.get("results") or [{}])[0].get("id","")))' 2>/dev/null || true)
  if [ -n "$demo_org" ] && [ "$demo_org" != "None" ]; then
    doc_count=$(curl -s -m 10 -H "Authorization: Bearer $demo_token" \
      "http://127.0.0.1:8000/api/v1/$demo_org/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&limit=1" \
      | python3 -c 'import json,sys; print(json.load(sys.stdin).get("count",0))' 2>/dev/null || true)
    [ "${doc_count:-0}" -gt 0 ] 2>/dev/null && substrate_complete=1
  fi
fi
if [ "$substrate_complete" = 1 ]; then
  echo "demo substrate already complete on this volume — bootstrap skipped"
else
  # The P197 verify-email token rides the api container's stdout (the
  # console email backend) — the bootstrap reads it from a host log
  # file (E2E_BACKEND_LOG), so stream `docker logs` for the duration
  # (the same channel the e2e leg uses below; found live 2026-12-12 —
  # without it a fresh-DB bootstrap dies "no verification token").
  SUBSTRATE_LOG="$(mktemp /tmp/z-sandbox-substrate-log.XXXXXX)"
  sudo docker logs -f z_sandbox_api > "$SUBSTRATE_LOG" 2>&1 &
  STREAMER_PID=$!
  sleep 2
  E2E_BACKEND_LOG="$SUBSTRATE_LOG" \
    bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000
  substrate_rc=$?
  kill "$STREAMER_PID" 2>/dev/null || true; STREAMER_PID=""
  rm -f "$SUBSTRATE_LOG"
  [ "$substrate_rc" = 0 ] || { echo "SUBSTRATE FAILED"; exit 1; }
fi
code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
  http://127.0.0.1:8000/api/v1/auth/login/ -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')
echo "demo login HTTP $code (expect 200)"; [ "$code" = 200 ] || exit 1


code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -X POST \
  http://127.0.0.1:8000/api/v1/auth/login/ -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}')
echo "demo login HTTP $code (expect 200)"; [ "$code" = 200 ] || exit 1
$ bash -n docker/run_z_sandbox_tests.sh && bash docker/run_z_sandbox_tests.sh --skip-build --e2e-only 2>&1 | tee /tmp/opencode/z-run-p199-e2e3.log | tail -35; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"
(30 earlier lines)
NAMES             STATUS
z_sandbox_web     Up 26 seconds (healthy)
z_sandbox_api     Up About a minute (healthy)
z_sandbox_db      Up 45 minutes (healthy)
z_sandbox_redis   Up 45 minutes (healthy)
SCRIPT_EXIT=1
Thought: 3.3s
Debugging deterministic invitation-email test failures by checking log-streamer timing and outbox dispatch behavior.
Thought: 1.8s
Shifting focus to RLS context differences between mirror and native environments causing invite lookup failures.
Forced-reset fixed (verify confirm succeeded live). Three invitation failures remain deterministic — and a pattern emerges: they may be another P170-class serving-role bug (mirror runs as ledgersg_app under FORCE RLS; native runs superuser). Checking the exact signatures and the invite-preview endpoint:
+7 commands, 9 thoughts, 1 read
The register-form code has no loop — the inputs detach mid-fill, which points at the page state flipping (form → accept panel) when the AuthProvider session resolves mid-interaction, but theory isn't evidence. Reproducing the single spec manually with the trace preserved:
−2 commands
$ grep -n "function runEmail\|function runPassword" -A4 apps/web/e2e/email-invitations.spec.ts apps/web/e2e/members.spec.ts | head -16; sudo env NEXT_PUBLIC_API_URL=http://localhost:8000 Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to…
Container z_sandbox_redis Healthy 
 Container z_sandbox_api Healthy 
 Container z_sandbox_web Healthy 
web-prep-done
api-via-host=200
$ (sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log') & STR=$!; sleep 3; sudo docker exec -w /app -e E2E_API_URL=http://localhost:8000 -e E2E_BACKEND_LOG=/tmp/backend.log z_sandbox_web npx playwright test e2e/email-invitations.spec.ts --workers=1 2>&1 | tai…
(20 earlier lines)

  3 failed
    [chromium] › e2e/email-invitations.spec.ts:127:7 › Email-token invitations (P89) › the invite-unregistered row: Emailed state, withdraw, gone (zero memberships) 
    [chromium] › e2e/email-invitations.spec.ts:166:7 › Email-token invitations (P89) › the full claim journey: invite by API → the emailed link → register → claim → the switcher lists the org 
    [chromium] › e2e/email-invitations.spec.ts:265:7 › Email-token invitations (P89) › the revoked-token path: withdraw then claim → the typed error surfaces on the register page 
---ERROR-CONTEXT---
The manual run needs the runner's credential env (P99 retired the hardcoded fallback). Re-running with the substrate demo pair exported:
−1 command, 3 thoughts
$ (sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log') & STR=$!; sleep 3; sudo docker exec -w /app -e E2E_API_URL=http://localhost:8000 -e E2E_BACKEND_LOG=/tmp/backend.log -e E2E_DEMO_EMAIL=demo@ledgersg.sg -e E2E_DEMO_PASSWORD=demo1234pass z_sandbox_web npx…
(38 earlier lines)
  - region "Notifications (F8)":
    - list
  - button "Open Next.js Dev Tools" [ref=e24] [cursor=pointer]:
    - img [ref=e25]
  - alert [ref=e28]
```
Thought: 1.9s
Analyzing the browser snapshot to determine why the invitee session is authenticated at failure despite the failed create-account click.
Thought: 5.3s
Hypothesizing the invitee session originated from an earlier step or auto-submit rather than the failed click.
Thought: 638ms
Investigating a state mismatch from cookie precedence, auth timing, and stale verification tokens.
The snapshot is decisive evidence that the page state flipped mid-spec (signed-in accept/retry panel replacing the form). Extracting the traces to see the exact request sequence and failure point:
−3 commands, 4 thoughts
$ sudo docker exec z_sandbox_web sh -c 'cat "test-results/email-invitations-Email-to-06a80-rfaces-on-the-register-page-chromium/error-context.md" | head -45'; mkdir -p /tmp/opencode/traces && sudo docker cp z_sandbox_web:/app/test-results/email-invitations-Email-to-d0a20--the-switcher-lists-the-org-chromium/trac…
(29 earlier lines)
revoked:
0-trace.network
0-trace.stacks
0-trace.trace
resources
test.trace
$ python3 - <<'PY'
import json…
(10 earlier lines)
resource-snapshot 201 http://localhost:8000/api/v1/29b26ca6-6df1-4d5d-a59d-4fa1ef85dfe3/members/
resource-snapshot 200 http://localhost:8000/api/v1/29b26ca6-6df1-4d5d-a59d-4fa1ef85dfe3/members/
resource-snapshot 204 http://localhost:8000/api/v1/29b26ca6-6df1-4d5d-a59d-4fa1ef85dfe3/members/invitations/b7a82930-f725-4ce2-a661-2a70d8ee91
resource-snapshot 200 http://localhost:8000/api/v1/auth/refresh/
resource-snapshot 200 http://localhost:8000/api/v1/auth/me/
resource-snapshot 200 http://localhost:8000/api/v1/auth/organisations/
Thought: 1.6s
Analyzing network trace to explain why browser context shows demo session and signed-in state on register page.
Thought: 356ms
Investigating missing register POST in network trace and race between form submit and auth refresh.
$ python3 - <<'PY'
import json, collections…
===== claim =====
===== revoked =====
Thought: 2.9s
Debugging auth flow where demo session overrides claimer session due to refresh cookie, causing form unmount and UI mismatch.
Thought: 4.0s
Correlating trace artifacts to confirm claimer login succeeded and the UI state mismatch stems from demo cookie refresh.
The traces contain no register/claim calls at all in my initial parse — extracting the full navigation/event sequence properly:
+2 commands, 3 thoughts
Trace network stops at /auth/me — no register call was ever made in the manual attempt, yet the snapshot shows the invitee signed in. Checking whether the AuthProvider even restores sessions on the register route, and measuring streamer lag empirically:
+2 commands, 5 thoughts
Root cause isolated: page.request login plants the demo session cookies in the browser context; on the register page the AuthProvider restores that session and showAcceptPanel = Boolean(user && inviteToken) flips the form to the accept panel mid-fill (the snapshot copy even names the invitee while signed in as demo). The members strict-violation is a cascade (leftover outstanding invitations from the failed claim tests). The correct fix is at source — the panel should only appear when the signed-in user is the invitee. Checking the existing tests that pin this panel:
+1 command, 2 thoughts
DB confirms the cascade (two live ghost invitations + leftover claimer invitations from failed runs). Reading the panel render branch to see whose email the copy interpolates, and checking what the existing vitest pins:
+2 commands, 3 thoughts, 2 reads
Existing tests mock user.email === invitedEmail, so the guard keeps them green with no count change. Applying the source fix (this is the third mirror-found serving bug, after the P170 pair):
−2 edits
← Editapps/web/src/app/(auth)/register/register-form.tsx
  // P197: an AUTHENTICATED member re-opening the invitation link sees  // P197: an AUTHENTICATED member re-opening the invitation link sees
  // the ACCEPT panel — the outstanding invitation's claim home (the  // the ACCEPT panel — the outstanding invitation's claim home (the
  // post-verify journey: register → verify → sign in → re-open this  // post-verify journey: register → verify → sign in → re-open this
  // link → accept). The unauthenticated registrant sees the form.  // link → accept). The unauthenticated registrant sees the form.
  const showAcceptPanel = Boolean(user && inviteToken);  // P199 (mirror-found): the panel keys on the INVITEE's identity, not
  // any live session — a different signed-in user (the e2e owner's
  // cookies riding the same browser context, or an operator opening
  // someone else's link) must keep the register form; flipping to the
  // panel mid-fill unmounted the form under the specs (and would
  // strand a real second registrant the same way).
  const showAcceptPanel = Boolean(
    user &&
      inviteToken &&
      user.email.toLowerCase() === invitedEmail.toLowerCase(),
  );

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();    e.preventDefault();
    setError(null);    setError(null);
← Editapps/web/src/app/(auth)/register/register-form.tsx
              >              >
                <Mail className="h-4 w-4" />                <Mail className="h-4 w-4" />
                <AlertTitle>Accept the invitation</AlertTitle>                <AlertTitle>Accept the invitation</AlertTitle>
                <AlertDescription>                <AlertDescription>
                  You&apos;re signed in as {email}. Accept the invitation to join                  You&apos;re signed in as {user?.email}. Accept the invitation to join
                  the organisation.                  the organisation.
                </AlertDescription>                </AlertDescription>
              </Alert>              </Alert>
              {error && (              {error && (
Wiping volumes (leftover outstanding invitations from the failed runs would pollute the members roster) and running the full canonical cycle at the fixed code:
+1 command, 2 thoughts
ALL SELECTED SUITES GREEN — backend, web 1278, e2e 86/86 at the fixed code. Verifying the log details and fresh-volume probes before the external phase:
+2 commands, 1 thought
All probes pass (42/141 both DBs, outbox table, both ladder column sets, 9 beat rows). Now the external phase — applying the P193 tunnel knobs. First locating the WebAuthn begin route for the RP-ID check:
+6 commands
rpId = ledgersg.jesspete.shop — the passkey knob is live (was localhost in the audit's probe). Final browser sanity on both CLIs:
−4 commands, 2 thoughts
$ agent-browser --session extp199 open https://ledgersg.jesspete.shop/ 2>&1 | head -3; agent-browser --session extp199 snapshot -i 2>&1 | head -10
[agent-browser] launched browser
✓ LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs
  https://ledgersg.jesspete.shop/dashboard/
- region "Notifications (F8)" [ref=e1]
$ agent-browser --session extp199 wait 3000 >/dev/null 2>&1; agent-browser --session extp199 get url 2>&1; agent-browser --session extp199 snapshot -i 2>&1 | head -14
(3 earlier lines)
- textbox "Password" [required, ref=e8]
- button "Sign In" [ref=e3]
- button "Use a passkey instead" [ref=e4]
- link "Forgot password?" [ref=e5]
- link "Create account" [ref=e6]
- region "Notifications (F8)" [ref=e1]
$ agent-browser --session extp199 fill @e7 "demo@ledgersg.sg" >/dev/null 2>&1; agent-browser --session extp199 fill @e8 "demo1234pass" >/dev/null 2>&1; agent-browser --session extp199 click @e3 >/dev/null 2>&1; agent-browser --session extp199 wait 3500 >/dev/null 2>&1; echo ---URL---; agent-browser --session ext…
(7 earlier lines)
"ok"
https://ledgersg.jesspete.shop/invoices/
✓ Screenshot saved to /tmp/opencode/ext-p199-agent-browser.png
---RELOAD---
https://ledgersg.jesspete.shop/login/?redirect=%2Finvoices%2F
✓ Browser closed
$ playwright-cli -s=extp199pw open https://ledgersg.jesspete.shop/ >/dev/null 2>&1; playwright-cli -s=extp199pw eval "location.href" --raw 2>&1 | tail -1; playwright-cli -s=extp199pw snapshot 2>&1 | grep -E "textbox|button" | head -6; playwright-cli -s=extp199pw goto https://ledgersg-api.jesspete.shop/api/v1/hea…
(2 earlier lines)
          - textbox "Password" [required] [ref=e28]:
        - button "Sign In" [ref=e29]
        - button "Use a passkey instead" [ref=e30]
"{\"status\": \"healthy\", \"database\": \"connected\", \"version\": \"1.0.0\"}"

ext_login_http=200
Thought: 2.1s
Summarizing external security observations including CSP, health endpoint access, WA rpId hostname, and CORS credential reflection issue.
Thought: 3.3s
Recording documentation updates for provenance, knobs, and the register-panel bug fix.
External sanity complete (health shrink live, rpId live, CORS reflection residual under dev settings, reload bounce persists as documented). Now updating the documents to execution reality — first reading the SKILL anchors:
+1 command, 1 thought
Applying the execution-reality doc updates across all four files:
−13 edits
← Editdocker/README.md
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P192 at> suites were run green inside it — latest refresh (P199 at
> `b3e9fb5f`, volumes wiped and re-initdb'd at schema v1.2.52,> `c21b4827` plus the Uncommitted mirror-found register-panel fix
> census 41/137 both databases): backend **3200 passed**, web> below, volumes wiped and re-initdb'd at schema v1.2.57, census
> **1237 passed (150 files)**, e2e **86 passed** (the session_394> 42/141 both databases): backend **3449 passed**, web **1278
> matrix; the prior refresh was P178 at `17eba34e`, 3022/1119/86> passed (154 files)**, e2e **86 passed** (the session_403 matrix —
> at v1.2.47 — the session_366 matrix). The procedure below is the> session_394's form at the P199 manifest counts; prior refreshes:
> P192 3200/1237/86 at v1.2.52, P178 3022/1119/86 at v1.2.47). This
> refresh also fixed, at source, the register accept-panel
> wrong-session flip the mirror runs exposed (see Bugs found by the
> mirror, item 3) and three runner substrate-arming gaps (pitfall
> #21/#22). The procedure below is the
> exact one that produced those numbers; the pitfalls section explains> exact one that produced those numbers; the pitfalls section explains
> every deviation from the naive commands and why it is required.> every deviation from the naive commands and why it is required.

## The canonical procedure (one command)## The canonical procedure (one command)
← Editdocker/README.md
P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`
pins this row and the runner's expect-lines to the manifest — thepins this row and the runner's expect-lines to the manifest — the
mirror runs the SAME suites from the SAME tree, so the manifest ISmirror runs the SAME suites from the SAME tree, so the manifest IS
the honest expectation; the re-pin is never hand-typed). The lastthe honest expectation; the re-pin is never hand-typed). The last
LIVE mirror run is the provenance row above (2026-12-12, P192,LIVE mirror run is the provenance row above (2026-12-12, P199,
3200/1237/86 at schema v1.2.52 — the P182–P189 rungs applied by3449/1278/86 at schema v1.2.57 — the P193–P198 rungs applied by
volume wipe); a fresh Docker host re-validates live. Run suitesvolume wipe); a fresh Docker host re-validates live. Run suites
**sequentially**, never overlapping a substrate-probing suite (the**sequentially**, never overlapping a substrate-probing suite (the
sandbox skill §0.9 race doctrine applies unchanged).sandbox skill §0.9 race doctrine applies unchanged).

← Editdocker/README.md
| 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header || 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header |
| 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing, or env-driven cookie Domain (code change); see External access above || 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing, or env-driven cookie Domain (code change); see External access above |
| 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) || 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) |

## Bugs found by the mirror (fixed at source, P170)## Bugs found by the mirror (fixed at source)

Running as the least-privilege `ledgersg_app` role (which the nativeRunning as the least-privilege `ledgersg_app` role (which the native
superuser dev sandbox never exercises) exposed two real serving bugssuperuser dev sandbox never exercises) exposed two real serving bugs
on the non-org-scoped auth routes, where the tenant org GUC is unset:on the non-org-scoped auth routes, where the tenant org GUC is unset:
← Editdocker/README.md
   unset → Django's `update_fields` guard raised. Fix   unset → Django's `update_fields` guard raised. Fix
   (`apps/core/services/membership_service.py`): same transaction-   (`apps/core/services/membership_service.py`): same transaction-
   local GUC pin before the save.   local GUC pin before the save.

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

Both fixes are behaviour-identical under the superuser posture (theBoth fixes are behaviour-identical under the superuser posture (the
backend suite: 3449 passed under the current manifest counts) and are pinned end-to-end bybackend suite: 3449 passed under the current manifest counts) and are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code`members.spec.ts`). **Any future non-org-scoped auth-surface code
← Editdocker/README.md
backend suite: 3449 passed under the current manifest counts) and are pinned end-to-end bybackend suite: 3449 passed under the current manifest counts) and are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code`members.spec.ts`). **Any future non-org-scoped auth-surface code
that joins or writes org-scoped tables must pin the org GUC first** —that joins or writes org-scoped tables must pin the org GUC first** —
grep the two fix sites for the pattern.grep the fix sites for the pattern.

## Verification checklist## Verification checklist

```bash```bash
← Editdocker/README.md
| 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 86/86) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake || 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 86/86) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake |
| 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header || 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header |
| 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing, or env-driven cookie Domain (code change); see External access above || 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing, or env-driven cookie Domain (code change); see External access above |
| 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) || 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) |
| 22 | mirror reruns only: substrate bootstrap fails *again* (`no verification token` / `confirm rejected twice`) on a verified standing demo; forced-reset spec stuck at `/login/` | two P197 edges the mirror arming missed: the bootstrap demands a live token confirm even for an already-verified user (resend is a calm no-op; the token history died with the last api recreate), and the mirror's forced-reset pair was registered but never verified (native runner verifies it — `e2e-full-runner.mjs` §1b — the verified-email login gate then refuses the pair) | runner (2026-12-12): skip the bootstrap when demo login + substrate documents already exist; verify the forced-reset pair from the streamed log exactly like the native runner |

## Bugs found by the mirror (fixed at source)

Running as the least-privilege `ledgersg_app` role (which the native







## Bugs found by the mirror (fixed at source)

Running as the least-privilege `ledgersg_app` role (which the native
← Editdocker/README.md

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P199 at> suites were run green inside it — latest refresh (P199 at
> `c21b4827` plus the Uncommitted mirror-found register-panel fix> `c21b4827` plus the mirror-found register-panel fix below
> below, volumes wiped and re-initdb'd at schema v1.2.57, census> below, volumes wiped and re-initdb'd at schema v1.2.57, census
> 42/141 both databases): backend **3449 passed**, web **1278> 42/141 both databases): backend **3449 passed**, web **1278
> passed (154 files)**, e2e **86 passed** (the session_403 matrix —> passed (154 files)**, e2e **86 passed** (the session_403 matrix —
> session_394's form at the P199 manifest counts; prior refreshes:> session_394's form at the P199 manifest counts; prior refreshes:
← Editdocker/README.md
   claim journeys left outstanding invitations that strict-mode   claim journeys left outstanding invitations that strict-mode
   locator counts in later specs (members) then trip on — reruns on a   locator counts in later specs (members) then trip on — reruns on a
   polluted volume fail there too; wipe or compact between e2e runs.   polluted volume fail there too; wipe or compact between e2e runs.

Both fixes are behaviour-identical under the superuser posture (theThe two P170 fixes are behaviour-identical under the superuser posture (the
backend suite: 3449 passed under the current manifest counts); item 3
backend suite: 3449 passed under the current manifest counts) and are pinned end-to-end by
changes only the wrong-session case (the web suite: 1278 passed). All
three are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code`members.spec.ts`). **Any future non-org-scoped auth-surface code
that joins or writes org-scoped tables must pin the org GUC first** —that joins or writes org-scoped tables must pin the org GUC first** —
grep the fix sites for the pattern.grep the fix sites for the pattern.
← Editdocker/README.md
`CORS_ALLOW_ALL_ORIGINS = True` (production settings require exact`CORS_ALLOW_ALL_ORIGINS = True` (production settings require exact
`CORS_ALLOWED_ORIGINS`); verified live: preflights 200, login →`CORS_ALLOWED_ORIGINS`); verified live: preflights 200, login →
organisations → dashboard metrics all 200, zero page errors.organisations → dashboard metrics all 200, zero page errors.

**P193 hardening knobs (applied live 2026-12-12):** the compose now
plumbs all five (`docker/env_settings_explained.md` carries the table
and this refresh's execution record). The values set on this tunnel:
`Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` = the real web hostname/origin
(passwordless begin now answers `rpId = ledgersg.jesspete.shop` —
was `localhost`), `Z_SANDBOX_CORS_ORIGINS` = the web origin,
`Z_SANDBOX_TRUSTED_PROXIES` = `127.0.0.1` (the tunnel's loopback peer
is the immediate proxy, so per-client rate limiting can key on the
forwarded chain), and a random `Z_SANDBOX_HEALTH_DETAIL_TOKEN`
(public `/api/v1/health/` verified shrunk to
status/connectivity/version; the compose healthcheck sends the token
and stays healthy). **Execution-reality caveat:** under the mirror's
development settings `CORS_ALLOW_ALL_ORIGINS = True` still wins — a
preflight from an attacker origin is reflected with credentials even
with `CORS_ORIGINS` set (verified live). The knob only bites under
production settings; this dev mirror must never carry real data.

**Known limitation — split-host session persistence.** Login works**Known limitation — split-host session persistence.** Login works
fully, but a **full page reload bounces to `/login`**: the JS-readablefully, but a **full page reload bounces to `/login`**: the JS-readable
`session_hint` cookie is host-only (no `Domain` attribute —`session_hint` cookie is host-only (no `Domain` attribute —
`_refresh_cookie.set_session_hint`), so it lives on the API hostname`_refresh_cookie.set_session_hint`), so it lives on the API hostname
← Editdocker/env_settings_explained.md

The backend stack's twin: `LEDGERSG_DOCKER_HEALTH_DETAIL_TOKEN` feeds the same knob on `apps/backend/docker-compose.yml`'s shared `x-backend-env` anchor (every backend service inherits it; the compose healthcheck sends the token when set).The backend stack's twin: `LEDGERSG_DOCKER_HEALTH_DETAIL_TOKEN` feeds the same knob on `apps/backend/docker-compose.yml`'s shared `x-backend-env` anchor (every backend service inherits it; the compose healthcheck sends the token when set).

Demo-credential doctrine (report 1's H-3): the seeded pair is a dev-substrate default (`E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` override it at bootstrap time) — never the committed default on a public host; gate the tunnel with Cloudflare Access before anything real goes behind it (the tunnel README's P193 addendum carries the exact steps).Demo-credential doctrine (report 1's H-3): the seeded pair is a dev-substrate default (`E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` override it at bootstrap time) — never the committed default on a public host; gate the tunnel with Cloudflare Access before anything real goes behind it (the tunnel README's P193 addendum carries the exact steps).

---

# Execution record — 2026-12-12 P199 mirror redeploy (this refresh)

The transcript above is the P192-era capture; its lifetime claims were re-verified live this refresh (external login: access `exp−iat = 3600s` under the development settings; refresh cookie 30-day Max-Age per `development.py:123-124`). The P193 knobs were applied to the tunnel-facing api container and observed:

| Variable | Value set | Observed live |
|---|---|---|
| `Z_SANDBOX_WEBAUTHN_RP_ID` | `ledgersg.jesspete.shop` | passwordless begin answers `public_key.rpId = ledgersg.jesspete.shop` (audit R2-M-02 closed for the begin shape; a full ceremony needs a real authenticator) |
| `Z_SANDBOX_WEBAUTHN_ORIGIN` | `https://ledgersg.jesspete.shop` | in container env (with the RP pair above) |
| `Z_SANDBOX_CORS_ORIGINS` | `https://ledgersg.jesspete.shop` | **inert under development settings** — `CORS_ALLOW_ALL_ORIGINS = True` (`development.py:52`) still reflects an attacker origin with credentials (verified live). The knob bites only under production settings; do not read this row as "CORS tightened" on the mirror |
| `Z_SANDBOX_TRUSTED_PROXIES` | `127.0.0.1` | set (the cloudflared loopback peer is the immediate proxy on this host; rate-limit keying then follows the forwarded chain per `common/ratelimit.py`). Not independently probe-verified this refresh beyond env presence in the container |
| `Z_SANDBOX_HEALTH_DETAIL_TOKEN` | random per recreate (runtime-only, not committed; read it back with `docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN`) | public `/api/v1/health/` shrunk to `{"status","database","version"}`; with `X-Health-Token` the full body (`audit_emit`, `breach_corpus`) returns; compose healthcheck sends it and reports healthy (audit R1-L-2 closed live) |

Still operator-side, unchanged by this redeploy: Cloudflare Access gating, demo-credential rotation, edge HTTPS/HSTS, and the single-hostname topology (the split-host reload bounce was re-verified live in both CLI browsers). Token rotation: mint a new value and recreate `api` with it — sessions are unaffected (JWT signing key unchanged).























← Editdocker/readme_cloudflare_tunnel_config.md

## The single-hostname topology (the M-03 fix)## The single-hostname topology (the M-03 fix)

The reload bounce and the passkey RP-ID rows share one root: TWO public hostnames. The preferred topology: ONE hostname serving the web app and proxying `/api/*` to the api container (a Cloudflare Origin Rule or the tunnel's own service mapping does it) — then `session_hint` is same-host, the refresh cookie flows, `WEBAUTHN_RP_ID` is the real origin, and the CSP keeps a single `connect-src 'self'`.The reload bounce and the passkey RP-ID rows share one root: TWO public hostnames. The preferred topology: ONE hostname serving the web app and proxying `/api/*` to the api container (a Cloudflare Origin Rule or the tunnel's own service mapping does it) — then `session_hint` is same-host, the refresh cookie flows, `WEBAUTHN_RP_ID` is the real origin, and the CSP keeps a single `connect-src 'self'`.

## Execution record (2026-12-12, P199 mirror redeploy)

Applied and verified live on this tunnel (api + web recreated; see `docker/env_settings_explained.md`'s execution record for values):

- **R1-L-2 health detail — CLOSED live:** with `Z_SANDBOX_HEALTH_DETAIL_TOKEN` set, the public health body is the status/connectivity/version trio; the token'd in-network probe returns `audit_emit` + `breach_corpus` and the compose healthcheck stays healthy.
- **R2-M-02 passkey RP — begin shape CLOSED live:** passwordless begin answers `rpId = ledgersg.jesspete.shop` (was `localhost`). A full ceremony still needs a real authenticator passkey enrolled — not exercised by the CLI browsers this refresh.
- **R1-M-2 trusted proxies — set, mechanism only:** `Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1` (cloudflared's loopback peer). No rate-limit probe was run against it; treat as wired-not-proven.
- **R2-M-01 CORS — set but INERT on the dev mirror:** preflight from an attacker origin is still reflected with `Access-Control-Allow-Credentials: true` because development settings force `CORS_ALLOW_ALL_ORIGINS = True`. The env knob only binds under production settings. **The dev mirror must not carry real data on this tunnel.**
- Browser sanity (agent-browser + playwright-cli): `/` → `/login/`, demo login → `/dashboard/` with real data, SPA navigation works, zero page errors (agent-browser), external API login HTTP 200, CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`.

Still operator-side (unchanged): Cloudflare Access gating (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings + `next build` for any real hosting (R1-H-2), and the single-hostname topology (R2-M-03 — the reload bounce was re-verified live: login works, full reload → `/login`).






















← Editdocker/z-sandbox-tests-execution_SKILL.md

   Development settings carry `CORS_ALLOW_ALL_ORIGINS = True`, so   Development settings carry `CORS_ALLOW_ALL_ORIGINS = True`, so
   preflights pass unconfigured (production needs exact   preflights pass unconfigured (production needs exact
   `CORS_ALLOWED_ORIGINS`).   `CORS_ALLOWED_ORIGINS`).
   **P193 knobs (plumbed by compose, applied 2026-12-12):** recreate
   `api` alongside web with `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` =
   the real web hostname/origin (passwordless begin then answers
   `rpId = <web host>`, verified live), `Z_SANDBOX_CORS_ORIGINS` =
   the web origin (INERT under dev allow-all — attacker origins are
   still reflected; verified live), `Z_SANDBOX_TRUSTED_PROXIES` =
   `127.0.0.1` (the tunnel's loopback peer), and a random
   `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (public health shrinks to the
   trio; the compose healthcheck sends `X-Health-Token` — read it
   back via `docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN`
   when a detailed body is needed in-network).
3. **Sanity-check with the preinstalled CLI browsers** (no install):3. **Sanity-check with the preinstalled CLI browsers** (no install):
   `agent-browser` 0.45 — `open <web>` → expect `/login/` →   `agent-browser` 0.45 — `open <web>` → expect `/login/` →
   `snapshot -i` → fill demo creds → click Sign In → expect   `snapshot -i` → fill demo creds → click Sign In → expect
   `/dashboard/` → `console`/`errors` (expect: none) →   `/dashboard/` → `console`/`errors` (expect: none) →
← Editdocker/z-sandbox-tests-execution_SKILL.md
2026-12-12): volumes wiped (v1.2.47 → v1.2.52, five rungs — census2026-12-12): volumes wiped (v1.2.47 → v1.2.52, five rungs — census
41/137 both DBs) and the full canonical run green first attempt —41/137 both DBs) and the full canonical run green first attempt —
backend 3200 (481s) / web 1237 / e2e 86 (8.1m), the session_394backend 3200 (481s) / web 1237 / e2e 86 (8.1m), the session_394
matrix; the runner's census pin moved 39/129 → 41/137 with thematrix; the runner's census pin moved 39/129 → 41/137 with the
rungs. Expect the manifest number at run time per §0.1.rungs. P199 (`c21b4827` + the mirror-found register-panel fix,
2026-12-12): volumes wiped (v1.2.52 → v1.2.57 — census 42/141 both
DBs) and the full canonical run green — backend 3449 (516s) / web
1278 / e2e 86 (8.9m), the session_403 matrix. Two mirror-only
divergences found and fixed in the procedure: the substrate leg now
streams `docker logs` for the P197 verify token and skips the
bootstrap on a verified standing substrate (pitfall #21/#22 in the
README), and the forced-reset pair is email-verified like the native
runner. A third failure class — the register accept panel flipping
for the demo session planted by `page.request` cookies — was an app
bug fixed at source (`register-form.tsx` email-match guard; README
"Bugs found by the mirror" item 3). External tunnel sanity green
with the P193 knobs (§12). Expect the manifest number at run time
per §0.1.
Final verification of the working tree and stack state:
−1 command, 1 thought
$ bash -n docker/run_z_sandbox_tests.sh && echo RUNNER-SYNTAX-OK; sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'; curl -s -m 15 https://ledgersg-api.jesspete.shop/api/v1/health/; echo; curl -sI -m 15 https://ledgersg.jesspete.shop/ | grep -i "^content-security-policy" | grep -o "…
(18 earlier lines)
 docker/README.md                                   | 93 +++++++++++++++++-----
 docker/env_settings_explained.md                   | 16 ++++
 docker/readme_cloudflare_tunnel_config.md          | 12 +++
 docker/run_z_sandbox_tests.sh                      | 87 ++++++++++++++++++--
 docker/z-sandbox-tests-execution_SKILL.md          | 36 +++++++--
 6 files changed, 223 insertions(+), 35 deletions(-)
Thought: 878ms
Analyzing git diff line count discrepancy and staged file status against recent commits and edits.
Mirror redeployed at P199 (c21b4827 + one source fix) and all suites green in the mirror — backend 3449 passed (516s), web 1278 passed, e2e 86 passed (8.9m), confirming the session_403/P199 matrix. Note on your reference: docs/session_394.md on disk is still the P192 snapshot (3200/1237/86); I confirmed its successor matrix — the form you asked for, at the current manifest counts (3449/1278/86, badge 4813).
Review findings (fixed before the run)
The stale-pin class recurred outside the parity gate's view: runner census gate still 41 137 (would abort on a fresh v1.2.57 volume), README web heading 1242, schema refs at v1.2.52, bug-section count 3200, pitfall #9 and verification census at 41/137. All re-pinned to 42/141, v1.2.57, 3449/1278 (154 files); the runner's compose() now also forwards the five P193 knobs. env_settings_explained.md's transcript claims (lifetimes) re-verified live — still accurate.
Execution — three real divergences found and fixed
1. Substrate verify-token channel (runner): fresh-DB bootstrap died no verification token — since P197 the token rides the api container's stdout, but the runner read a host /tmp/backend.log that no longer exists. Runner now streams docker logs for the bootstrap (pitfall #21).
2. Mirror arming gaps (runner): reruns failed the bootstrap's live-confirm demand for an already-verified demo (resend is a no-op), and the forced-reset pair was registered but never email-verified (native runner verifies it; P197's gate then refused login). Runner now skips the bootstrap when login + substrate documents already exist, and verifies the FR pair from the streamed log — confirmed live (Email verified successfully).
3. App bug at source — register accept panel wrong-session flip: showAcceptPanel keyed on any live session, so the demo cookies planted by the specs' page.request login flipped the register form to the accept panel mid-fill (trace + snapshot proved it; deterministic in the mirror, masked natively by faster auth timing). Fixed in register-form.tsx: panel requires user.email to match the invitation email, copy names user.email. This is the third mirror-found bug (after the P170 pair) — documented as such. On a clean volume with the fix: 86/86 e2e.
Fresh-volume probes: census 42/141 both DBs, email-outbox table present, both TOTP/passkey ladder column sets present, 9 beat rows.
External sanity (P193 knobs applied, then verified live)
Check	Result
Web CSP	connect-src 'self' https://ledgersg-api.jesspete.shop ✓
Health detail gate	Public body shrunk to {"status","database","version"}; full body with X-Health-Token; compose healthcheck healthy ✓ (R1-L-2 closed live)
WebAuthn RP	Passwordless begin answers rpId = ledgersg.jesspete.shop ✓ (R2-M-02 begin shape)
CORS	Residual: attacker origin still reflected with credentials — dev CORS_ALLOW_ALL_ORIGINS overrides the env knob (verified live; the knob only binds under production settings)
Trusted proxies	127.0.0.1 set (loopback tunnel peer) — wired, not independently probed
Browsers (both CLIs)	/ → /login/, demo login → /dashboard/, SPA nav works, zero page errors; full reload still bounces to /login (split-host, operator topology item)
The health token is runtime-only (random per recreate; read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN, rotate by recreating api with a new value). Still operator-side: Cloudflare Access, demo-password rotation, edge HTTPS/HSTS, single-hostname routing, production settings for any real data.
Docs updated (uncommitted)
- docker/README.md — pins, P199 provenance, pitfall #22, bug #3, external knobs + CORS caveat
- docker/run_z_sandbox_tests.sh — census 42/141, knob passthrough, substrate streamer + standing-skip, FR verify
- docker/env_settings_explained.md + docker/readme_cloudflare_tunnel_config.md — execution records (applied values, observed outcomes, residuals)
- docker/z-sandbox-tests-execution_SKILL.md — §12 knobs, census, P199 baseline
- apps/web/src/app/(auth)/register/register-form.tsx — the source fix
