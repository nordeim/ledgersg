Key drift found before rebuilding — the schema has moved three rungs past the last volume (v1.2.52, census 41/137), but the runner still hardcodes 39/129 and the README still claims v1.2.49. Probing the live volumes to confirm before fixing the pins:
−2 commands, 2 thoughts
$ date -Iseconds; ls -ld gg1 jj3 pp1 backup.docker apps/backend/.venv 2>&1; echo ---WEB-ENV---; sudo docker exec z_sandbox_web sh -c 'echo NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL' 2>&1; echo ---EXT-CSP---; curl -sI -m 15 https://ledgersg.jesspete.shop/ 2>&1 | grep -i "^content-security-policy" | head -1; echo -…
(24 earlier lines)
run_z_sandbox_tests.sh
z-sandbox-backend.Dockerfile
z-sandbox-initdb
z-sandbox-loopback-forwarder.py
z-sandbox-tests-execution_SKILL.md
z-sandbox-web.Dockerfile
Thought: 1.6s
Analyzing version mismatch and missing rungs to justify a mandatory wipe, and noting gg1 file vs directory handling for later backend check.
Thought: 2.4s
Separating legacy run_tests.sh from the canonical z-sandbox runner and noting gg1 file handling for the census check.
$ grep -n "39 129\|39/129\|1234 passed\|3063 passed\|v1\.2\.49\|v1\.2\.47" docker/README.md docker/run_z_sandbox_tests.sh docker/z-sandbox-tests-execution_SKILL.md docker/docker-compose-z-dev-sandbox.yml 2>/dev/null; echo ---RUNTESTS-FLAG---; grep -n ON_ERROR_STOP docker/run_tests.sh; echo ---CENSUS-TEST-GG1---;…
(21 earlier lines)
73:def _root_md_files() -> set[str]:
88:    def test_every_root_md_file_is_live_contract(self):
89:        """The whitelist census: every root ``.md`` must be a named live
91:        stray = _root_md_files() - LIVE_ROOT_MD
100:        """Every whitelisted live file really exists at the root (the
test_root_artefact_census_p159.py
Confirmed: volumes sit at 39/129 (v1.2.47 — even the P183 Box-13 columns are absent), so a volume wipe is mandatory. Fixing the stale pins first — the runner's census gate would otherwise abort the canonical run before any suite starts:
−2 commands, 13 edits, 1 thought
← Editdocker/run_z_sandbox_tests.sh
#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,
#      testing settings — plus a loopback forwarder inside the api#      testing settings — plus a loopback forwarder inside the api
#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with
#      AUTH injection) for the tests that hardcode the host topology.#      AUTH injection) for the tests that hardcode the host topology.
#   4. Runs the web suite (1234) from the image tree (/app — its#   4. Runs the web suite (1237) from the image tree (/app — its
#      node_modules are complete; a stale host node_modules lacks#      node_modules are complete; a stale host node_modules lacks
#      declared deps such as tw-animate-css) with /docs symlinked to#      declared deps such as tw-animate-css) with /docs symlinked to
#      the mounted repo so the parity fixture resolves.#      the mounted repo so the parity fixture resolves.
#   5. Runs e2e:full (86) via the repo's own runner inside the web#   5. Runs e2e:full (86) via the repo's own runner inside the web
← Editdocker/run_z_sandbox_tests.sh
#      freshly minted corpus pair (the api container is recreated#      freshly minted corpus pair (the api container is recreated
#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain
#      api/web containers are restored.#      api/web containers are restored.
##
# EXPECTED (session_349 matrix, reproduced in the mirror):# EXPECTED (session_394 / P192 matrix, reproduced in the mirror):
#   backend pytest 3200 passed · vitest 1237 passed · e2e 86 passed#   backend pytest 3200 passed · vitest 1237 passed · e2e 86 passed
##
# USAGE# USAGE
#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
← Editdocker/run_z_sandbox_tests.sh
sudo docker ps --filter name=z_sandbox \sudo docker ps --filter name=z_sandbox \
  --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'  --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

# ── 3. census verification (both databases, fail-closed pair) ───────# ── 3. census verification (both databases, fail-closed pair) ───────
log "census (expect 39 objects / 129 policies in BOTH databases)"log "census (expect 41 objects / 137 policies in BOTH databases)"
for db in ledgersg_dev test_ledgersg_dev; dofor db in ledgersg_dev test_ledgersg_dev; do
  # the initdb chain's own count (04-demo-substrate.sh): pg_class over  # the initdb chain's own count (04-demo-substrate.sh): pg_class over
  # the seven schemas EXCLUDING framework tables — a naive  # the seven schemas EXCLUDING framework tables — a naive
  # information_schema count reads high once migrate-created  # information_schema count reads high once migrate-created
← Editdocker/run_z_sandbox_tests.sh
  # django_*/auth_*/token_blacklist_* tables land in core (skill §8a-bis)  # django_*/auth_*/token_blacklist_* tables land in core (skill §8a-bis)
  pair=$(sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \  pair=$(sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")
  echo "$db: $pair"  echo "$db: $pair"
  [ "$pair" = "39 129" ] || { echo "CENSUS MISMATCH on $db"; exit 1; }  [ "$pair" = "41 137" ] || { echo "CENSUS MISMATCH on $db"; exit 1; }
donedone

# ── 4. demo substrate (idempotent; unlocks the demo account first) ──# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"log "demo substrate"
← Editdocker/README.md
against named containers needs no vars.against named containers needs no vars.

The `db` service (postgres:17-trixie — the same generation theThe `db` service (postgres:17-trixie — the same generation the
Debian 13 sandbox runs) loads the initdb chain on its **empty-volumeDebian 13 sandbox runs) loads the initdb chain on its **empty-volume
first boot**: `01-schema.sql` (the full v1.2.49 schema into `ledgersg_dev`) →first boot**: `01-schema.sql` (the full v1.2.52 schema into `ledgersg_dev`) →
`02-test-db.sh` (the same schema into `test_ledgersg_dev` — the`02-test-db.sh` (the same schema into `test_ledgersg_dev` — the
both-databases doctrine) → `03-app-role.sh` (the `ledgersg_app` role'sboth-databases doctrine) → `03-app-role.sh` (the `ledgersg_app` role's
password) → `04-demo-substrate.sh` (the both-DBs object-countpassword) → `04-demo-substrate.sh` (the both-DBs object-count
verification + the completion marker the healthcheck gates on).verification + the completion marker the healthcheck gates on).
← Editdocker/README.md
(A volume built at v1.2.48 can instead apply the P183 rung's(A volume built at v1.2.48 can instead apply the P183 rung's
idempotent `ADD COLUMN IF NOT EXISTS` pair — `ALTER TABLEidempotent `ADD COLUMN IF NOT EXISTS` pair — `ALTER TABLE
gst."return" ADD COLUMN IF NOT EXISTS box13_document_basisgst."return" ADD COLUMN IF NOT EXISTS box13_document_basis
NUMERIC(19,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTSNUMERIC(19,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTS
box13_gl_variance NUMERIC(19,4` — on both databases; fresh volumesbox13_gl_variance NUMERIC(19,4` — on both databases; a volume more
simply boot at v1.2.49.)than one rung behind must be wiped — the P185–P189 rungs add an
index and two tables (`gst.reminder_delivery`,
`gst.retained_asset`), so the 2026-12-12 refresh wiped the
v1.2.47 volume outright; fresh volumes simply boot at v1.2.52,
census **41 objects / 137 policies** on both databases.)

**Build time expectation:** the web build context is large (host**Build time expectation:** the web build context is large (host
`node_modules` rides along unless dockerignored — ~790 MB observed)`node_modules` rides along unless dockerignored — ~790 MB observed)
and its transfer dominated the first build (~7 min of a ~13 minand its transfer dominated the first build (~7 min of a ~13 min
← Editdocker/README.md
  at the root; any other top-level *directory* on the host (session  at the root; any other top-level *directory* on the host (session
  junk: `.venv`, `backup.docker`, …) fails it. The script moves such  junk: `.venv`, `backup.docker`, …) fails it. The script moves such
  dirs to a sibling backup dir for the backend run and restores them.  dirs to a sibling backup dir for the backend run and restores them.

### Web unit (expect 1234 passed, 150 files)### Web unit (expect 1237 passed, 150 files)

```bash```bash
docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'
docker exec -w /app z_sandbox_web npx vitest rundocker exec -w /app z_sandbox_web npx vitest run
← Editdocker/README.md
| 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) || 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) |
| 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` || 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` |
| 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) || 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) |
| 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) || 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) |
| 9 | census reads **41** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 39/129 || 9 | census reads **above 41** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 41/137 |
| 10 | git-dependent tests fail | no `git` in the backend image | `apt-get install git` in api (lost on recreate) || 10 | git-dependent tests fail | no `git` in the backend image | `apt-get install git` in api (lost on recreate) |
| 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture || 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture |
| 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) || 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) |
| 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames || 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames |
← Editdocker/README.md
   (`apps/core/services/membership_service.py`): same transaction-   (`apps/core/services/membership_service.py`): same transaction-
   local GUC pin before the save.   local GUC pin before the save.

Both fixes are behaviour-identical under the superuser posture (theBoth fixes are behaviour-identical under the superuser posture (the
backend suite: 3063 passed unchanged under the current manifest counts) and are pinned end-to-end bybackend suite: 3200 passed under the current manifest counts) and are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code`members.spec.ts`). **Any future non-org-scoped auth-surface code
that joins or writes org-scoped tables must pin the org GUC first** —that joins or writes org-scoped tables must pin the org GUC first** —
grep the two fix sites for the pattern.grep the two fix sites for the pattern.
← Editdocker/README.md

## Verification checklist## Verification checklist

```bash```bash
# census (framework-excluding form — see pitfall #9), both DBs -> 39 / 129:# census (framework-excluding form — see pitfall #9), both DBs -> 41 / 137:
docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%'"  "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%'"
curl -s http://127.0.0.1:8000/api/v1/health/     # 200, database connectedcurl -s http://127.0.0.1:8000/api/v1/health/     # 200, database connected
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/   # 307curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/   # 307
$ sed -n '118,128p' docker/z-sandbox-tests-execution_SKILL.md; echo ---; sed -n '330,340p' docker/z-sandbox-tests-execution_SKILL.md
(16 earlier lines)
```
census:      ledgersg_dev 39/129 · test_ledgersg_dev 39/129
backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)
web:         <manifest> passed (<files> files)
e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)
stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)
host:        git status clean of session artefacts (move-aside restored, shim/corpus removed)
← Editdocker/z-sandbox-tests-execution_SKILL.md
for db in ledgersg_dev test_ledgersg_dev; dofor db in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)"    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)"
donedone
# expect: 39 129   (both databases)# expect: 41 137   (both databases)
``````

Use exactly this framework-excluding `pg_class` query (the initdbUse exactly this framework-excluding `pg_class` query (the initdb
chain's own `04-demo-substrate.sh` form). A naivechain's own `04-demo-substrate.sh` form). A naive
← Editdocker/z-sandbox-tests-execution_SKILL.md

Report back in exactly this shape:Report back in exactly this shape:

``````
census:      ledgersg_dev 39/129 · test_ledgersg_dev 39/129census:      ledgersg_dev 41/137 · test_ledgersg_dev 41/137
backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)
web:         <manifest> passed (<files> files)web:         <manifest> passed (<files> files)
e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)
stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)
$ sed -n '126,140p' docker/z-sandbox-tests-execution_SKILL.md; bash -n docker/run_z_sandbox_tests.sh && echo RUNNER-SYNTAX-OK; grep -rn "39 129\|39/129\|1234 passed" docker/README.md docker/run_z_sandbox_tests.sh docker/z-sandbox-tests-execution_SKILL.md || echo NO-STALE-PINS-LEFT
(11 earlier lines)
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'"
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # host path (canonical)
# expect: "[substrate] complete" — then demo login answers HTTP 200
```
RUNNER-SYNTAX-OK
NO-STALE-PINS-LEFT
← Editdocker/z-sandbox-tests-execution_SKILL.md
``````

Use exactly this framework-excluding `pg_class` query (the initdbUse exactly this framework-excluding `pg_class` query (the initdb
chain's own `04-demo-substrate.sh` form). A naivechain's own `04-demo-substrate.sh` form). A naive
`information_schema.tables` count reads **41** once migrate-created`information_schema.tables` count reads **above 41** once migrate-created
framework tables (`auth_group`, …) land in `core` — that is
framework tables (`auth_group`, …) land in `core` — that iscounting-method drift, not schema drift (sandbox skill §8a-bis).
counting-method drift, not schema drift (sandbox skill §8a-bis).
## 4. Demo substrate
## 4. Demo substrate
Thought: 1.9s
Analyzing information_schema table and view counts before and after migration to reconcile expected object totals.
Pins fixed. Wiping the stale volumes (v1.2.47 → v1.2.52 is five rungs — wipe, not patch), then running the canonical one-command procedure:
−2 commands, 1 thought
$ sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compose -f docker/docker-compose-z-dev-sandbox.yml down -v 2>…
(7 earlier lines)
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removing 
 Network ledgersg-z-dev-sandbox_default Removing 
 Network ledgersg-z-dev-sandbox_default Removed 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed 
NO-Z-VOLUMES
$ bash docker/run_z_sandbox_tests.sh 2>&1 | tee /tmp/opencode/z-run-p192.log | tail -60; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"
(54 earlier lines)
NAMES             STATUS
z_sandbox_web     Up 13 seconds (healthy)
z_sandbox_api     Up 44 seconds (healthy)
z_sandbox_db      Up 26 minutes (healthy)
z_sandbox_redis   Up 26 minutes (healthy)
ALL SELECTED SUITES GREEN
SCRIPT_EXIT=0
Thought: 1.8s
Confirming test results match prior session and outlining restore steps for git, venv, tunnel pin, and DB census verification.
All three suites green first attempt — backend 3200, web 1237, e2e 86, exactly the session_394 matrix. Verifying the fresh-volume census, probes, and host restoration:
−1 command, 2 thoughts
$ grep -E "census|ledgersg_dev:|test_ledgersg_dev:|schema file version|init chain verified|3200 passed|1237 passed|86 passed|ALL SELECTED|moved aside|shim" /tmp/opencode/z-run-p192.log | head -25; echo ---HOST-RESTORED---; ls -ld bak.git tests .playwright-cli .pytest_cache .venv apps/backend/.venv docker/.e2e-br…
(31 earlier lines)
---PROBES---
ledgersg_dev:
41 objs 137 pols, reminder=true retained=true box13cols=3
test_ledgersg_dev:
41 objs 137 pols, reminder=true retained=true box13cols=3
9
Thought: 3.5s
Verifying census counts, table schema, beat rows, host directory restore, and git status while excluding an unstaged external doc change.
Thought: 2.1s
Updating provenance docs with new counts and HEAD, then restoring the external web pin and light verification.
Census 41/137 on both DBs, new P186/P189 tables and all three Box-13/retained-asset columns present, 9 beat rows, host fully restored. Recording this live run in the provenance docs:
−1 command, 3 edits
$ grep -E "Test Files" /tmp/opencode/z-run-p192.log | tail -2; sudo docker version --format 'docker server {{.Server.Version}}'; sed -n '428,450p' docker/z-sandbox-tests-execution_SKILL.md
(9 earlier lines)
3022 / web 1119 / e2e 86 green — the e2e leg needed three attempts
(two single-test dev-compile navigation timeouts, different tests
each run, then 86/86; see §8). P179 (`52024757`) rebuilt the images
only — suites skipped by instruction, external sanity checks green
(§12); manifest has since moved backend to 3063. Expect the manifest
number at run time per §0.1.
← Editdocker/README.md
| Code | bind-mounted (live editing) | **COPIED at build** (image = repo); the repo root is additionally mounted **read-only at `/repo`** in api+web (and at `/repo-scripts` in api) since P170 — the suites' repo-relative tests need the monorepo layout || Code | bind-mounted (live editing) | **COPIED at build** (image = repo); the repo root is additionally mounted **read-only at `/repo`** in api+web (and at `/repo-scripts` in api) since P170 — the suites' repo-relative tests need the monorepo layout |
| Schema | initdb chain | same initdb chain, **both DBs verified** || Schema | initdb chain | same initdb chain, **both DBs verified** |
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-11, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P178 at> suites were run green inside it — latest refresh (P192 at
> `17eba34e`, volumes wiped and re-initdb'd at schema v1.2.47):> `b3e9fb5f`, volumes wiped and re-initdb'd at schema v1.2.52,
> backend **3022 passed**, web **1119 passed (138 files)**, e2e> census 41/137 both databases): backend **3200 passed**, web
> **86 passed** (the session_366 matrix). The procedure below is the> **1237 passed (150 files)**, e2e **86 passed** (the session_394
> matrix; the prior refresh was P178 at `17eba34e`, 3022/1119/86
> at v1.2.47 — the session_366 matrix). The procedure below is the
> exact one that produced those numbers; the pitfalls section explains> exact one that produced those numbers; the pitfalls section explains
> every deviation from the naive commands and why it is required.> every deviation from the naive commands and why it is required.

## The canonical procedure (one command)## The canonical procedure (one command)
← Editdocker/README.md
P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`
pins this row and the runner's expect-lines to the manifest — thepins this row and the runner's expect-lines to the manifest — the
mirror runs the SAME suites from the SAME tree, so the manifest ISmirror runs the SAME suites from the SAME tree, so the manifest IS
the honest expectation; the re-pin is never hand-typed). The lastthe honest expectation; the re-pin is never hand-typed). The last
LIVE mirror run (2026-12-10, Docker 29.7.2) predates the P176→P178LIVE mirror run is the provenance row above (2026-12-12, P192,
suite growth — the provenance row above is the historical record of3200/1237/86 at schema v1.2.52 — the P182–P189 rungs applied by
that run; a fresh Docker host re-validates live. Run suitesvolume wipe); a fresh Docker host re-validates live. Run suites
**sequentially**, never overlapping a substrate-probing suite (the**sequentially**, never overlapping a substrate-probing suite (the
sandbox skill §0.9 race doctrine applies unchanged).sandbox skill §0.9 race doctrine applies unchanged).

## External access via Cloudflare Tunnel (two-hostname topology)## External access via Cloudflare Tunnel (two-hostname topology)
← Editdocker/z-sandbox-tests-execution_SKILL.md
3022 / web 1119 / e2e 86 green — the e2e leg needed three attempts3022 / web 1119 / e2e 86 green — the e2e leg needed three attempts
(two single-test dev-compile navigation timeouts, different tests(two single-test dev-compile navigation timeouts, different tests
each run, then 86/86; see §8). P179 (`52024757`) rebuilt the imageseach run, then 86/86; see §8). P179 (`52024757`) rebuilt the images
only — suites skipped by instruction, external sanity checks greenonly — suites skipped by instruction, external sanity checks green
(§12); manifest has since moved backend to 3063. Expect the manifest(§12); manifest has since moved backend to 3063. P192 (`b3e9fb5f`,
number at run time per §0.1.2026-12-12): volumes wiped (v1.2.47 → v1.2.52, five rungs — census
41/137 both DBs) and the full canonical run green first attempt —
backend 3200 (481s) / web 1237 / e2e 86 (8.1m), the session_394
matrix; the runner's census pin moved 39/129 → 41/137 with the
rungs. Expect the manifest number at run time per §0.1.
Restoring the external tunnel pin (the test script leaves plain config by design) and verifying:
−1 command, 1 thought
$ sudo env NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compos…
(19 earlier lines)
M  docs/z-dev-sandbox_containers_start_log.md
?? gg1
 docker/README.md                          | 36 ++++++++++++++++++-------------
 docker/run_z_sandbox_tests.sh             |  8 +++----
 docker/z-sandbox-tests-execution_SKILL.md | 14 +++++++-----
 3 files changed, 34 insertions(+), 24 deletions(-)
Thought: 640ms
Documenting stale README values, critical census pin mismatch, and legacy script topology limits versus canonical runner.
Mirror rebuilt at current HEAD (P192 b3e9fb5f) and all three suites confirmed green in the mirror, matching docs/session_394.md exactly — backend 3200 passed (481.79s), web 1237 passed (171.58s), e2e 86 passed (8.1m), first attempt on every leg (ALL SELECTED SUITES GREEN, exit 0).
Review findings (the drift that had to be fixed first)
- docker/run_z_sandbox_tests.sh — critical stale pin: its census gate hardcoded 39 129, but the schema has moved to v1.2.52 / census 41/137 (P186 gst.reminder_delivery + P189 gst.retained_asset, four policies each). On a fresh volume the script would have aborted before any suite ran. Fixed to 41 137 (the initdb fail-closed pair in 02-test-db.sh already expected 41/137). Header comment also carried web 1234 and a session_349 reference — updated.
- docker/README.md: totals row was correct (3200/1237), but the Web-unit heading still said 1234, the schema line said v1.2.49, pitfall #9 and the verification checklist still cited 39/129, and the bug section cited backend 3063. All corrected; the parity gate only pins the totals row + runner log lines, which is why this drift was invisible.
- docker/run_tests.sh: legacy edge script, not the mirror runner — hardcodes /app + host-localhost topology, so it cannot run the repo-relative (parents[4]) tests inside the containers. The P192 fix is present and verified (psql -v ON_ERROR_STOP=1, line 20); the canonical mirror procedure remains run_z_sandbox_tests.sh. No edit needed there.
- Live volumes were at 39/129 (v1.2.47) — even the P183 Box-13 columns were absent, so a volume wipe (five rungs) was mandatory rather than patching.
Run
down -v → canonical bash docker/run_z_sandbox_tests.sh (build → fresh initdb → census gate 41/137 both DBs → substrate, demo login HTTP 200 → backend/web/e2e). Independent post-probes confirm: 41 objects / 137 policies on both databases, both new tables present, all three gst.return rung columns present, 9 beat rows. Host prep fully restored by the script's trap (moved-aside dirs back, .venv shim and e2e corpus removed). The P178 count-parity gate passed as part of the backend suite against the edited docs.
State left behind
- Stack healthy; the script's plain restore was followed by re-applying the external tunnel pin — verified live: CSP connect-src 'self' https://ledgersg-api.jesspete.shop, external health 200, demo login 200.
- Docs updated to record this run as the new provenance (README blockquote + verification paragraph, SKILL appendix baseline): 2026-12-12, P192, 3200/1237/86 at v1.2.52.
- Uncommitted: docker/README.md, docker/run_z_sandbox_tests.sh, docker/z-sandbox-tests-execution_SKILL.md modified. (docs/z-dev-sandbox_containers_start_log.md is staged by an external session — untouched; gg1 untracked, pre-existing.)

---

## The P193 addendum (session 395, 2026-12-12 — the corpus move + the v1.2.53 rung, recorded for the next daemon-equipped run)

No Docker daemon exists in this session's sandbox (the honest limitation — the P192 run above was a daemon-equipped session). This addendum records what the next `run_z_sandbox_tests.sh` run MUST expect, so the fresh-volume boot cannot silently validate a stale matrix:

- **The schema rung the fresh initdb will load: v1.2.53** (the P193 F5 period-overlap rung — TRIGGER-ONLY + the `compute_f5_return` IGDS-predicate FUNCTION-BODY rider; the census HOLDS at 41/137/35: one function + one trigger, no tables, no columns). The §13 ladder doctrine: a v1.2.52 volume re-runs the idempotent block per DEPLOYMENT §13 rather than a wipe.
- **The expect-lines the runner now carries: backend 3247 · web 1240 (151 files) · e2e 86** — the P193 corpus (3200 → 3247: the 45 statutory rows + the 2 health-503 rows; web 1237 → 1240: the three credential-form `method="post"` rows). The P178 count-parity gate pins the runner's lines + the README's Expected-suite-totals row against `scripts/status_manifest.json` — all three moved together by `scripts/bump_status_corpus_p193.py`.
- **The compose gained five knobs** (`docker-compose-z-dev-sandbox.yml`): `TRUSTED_PROXIES`, `CORS_ALLOWED_ORIGINS`, `WEBAUTHN_RP_ID`, `WEBAUTHN_ORIGIN`, `HEALTH_DETAIL_TOKEN` — all five are env-read by `config/settings/base.py`/`development.py` (the compose never plumbed them before; the before-you-expose doctrine rides the comments). The health token is TEMPLATE-DEFAULT-EMPTY (`${Z_SANDBOX_HEALTH_DETAIL_TOKEN:-}` — the default-open doctrine: UNSET keeps the full detail body and every readiness gate holds; a public host sets it and the public body shrinks to status/connectivity/version while the in-stack `check_docker_health.py` sends the matching `X-Health-Token`).
- **The z-mirror's own readiness gate moved: rls_smoke 13 → 15 steps** — the two NEW live rows prove the F5 frequency binding under the app role (the typed 400 `filing_frequency_conflict` on the QUARTERLY-default org, then the settings PATCH to MONTHLY before the monthly create). A mirror run that fails either row is failing the P193 contract, not a flake.
- **The backend-only family** (`apps/backend/docker-compose.yml` + `docker-initdb/02-test-db.sh` + `backend_api_service_docker.sh` + `tests/check_docker_health.py`): the health token wiring rides the same knob; the p110-family static gates (79 rows at this cycle) + the P122/P141 posture checks hold unchanged.
