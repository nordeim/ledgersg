---
name: z-sandbox-tests-execution
description: 'Run the full LedgerSG test matrix inside the z-dev-sandbox Docker mirror (docker/docker-compose-z-dev-sandbox.yml) without hiccups. Use when asked to verify the codebase in Docker, run backend/web/e2e suites in containers, reproduce session_349-style results in the mirror, or when suite runs inside containers fail in unfamiliar ways. Complements docker/README.md (the why) with an ordered agent procedure (the how).'
read_when:
  - Verifying LedgerSG in Docker containers (the z-dev-sandbox mirror)
  - Running pytest/vitest/playwright inside z_sandbox_api or z_sandbox_web
  - Diagnosing mirror-only test failures (collection errors, localhost connection refused, cookie/WebAuthn topology failures)
  - Repeating the mirror test cycle after a code or schema change
allowed-tools: Bash(sudo docker:*), Bash(sudo env:*), Bash(bash docker/run_z_sandbox_tests.sh:*), Bash(curl:*), Bash(bash scripts/bootstrap_demo_substrate_session40.sh:*)
---

# LedgerSG z-Sandbox Docker Test Execution

The ordered, deviation-proofed procedure for building the z-dev-sandbox
mirror (`docker/docker-compose-z-dev-sandbox.yml`: db + redis + api +
web) and running the full gate matrix inside it — backend pytest, web
vitest, playwright e2e — green. Every step below was executed live on
Docker 29.7.2 (2026-12-10 session); each pitfall cost real debugging
time. Companion documents: `docker/README.md` (the why — read it for
the narrative), `docker/run_z_sandbox_tests.sh` (the executable
procedure — this skill drives it and explains the manual equivalents),
`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` (the native
host sandbox this mirror reproduces).

**The one-command path** (use it unless you are debugging a leg):

```bash
bash docker/run_z_sandbox_tests.sh                 # build + up + substrate + all 3 suites
bash docker/run_z_sandbox_tests.sh --e2e-only      # one leg (flags: --skip-build --skip-up --no-e2e --backend-only --web-only)
```

Everything below is what that script does, in order, so you can run
legs manually, triage failures, and never re-derive the workarounds.

## 0. The conventions that matter (the deviations that cost hours)

1. **Expected counts are manifest-driven — read them first.**
   `scripts/status_manifest.json` is the single source (`backend`,
   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by
   the corpus gate. At this skill's mirror-verified run the numbers
   were 2931 / 1075 / 86; P172 later moved backend to **2940** (the
   tree has since advanced — `git log` will show it). Your target is
   always the manifest's number *at run time*; a mismatch is drift to
   investigate, never a number to round.
2. **`Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` in dev — exactly.**
   The schema §15 dev-parity password. Thirteen evidence tests connect
   as `ledgersg_app` with it; any other value fails them with password
   auth errors while the stack looks healthy.
3. **Every `docker compose` subcommand needs the four `Z_SANDBOX_*`
   vars** (`:?` interpolation guards run even for `ps`/`logs`/`down`).
   Under sudo: `sudo env Z_SANDBOX_SECRET_KEY=… Z_SANDBOX_DB_PASSWORD=…
   Z_SANDBOX_APP_PASSWORD=… Z_SANDBOX_REDIS_PASSWORD=…
   docker compose -f docker/docker-compose-z-dev-sandbox.yml …`.
   Plain `sudo docker exec|ps|logs <container>` needs no vars.
4. **The bare in-container pytest command is a trap.** The api
   container exports `DB_NAME=ledgersg_dev`, `DB_USER=ledgersg_app`,
   `DJANGO_SETTINGS_MODULE=development`; `testing.py` reads `DB_NAME`
   from the environment. Bare `pytest` targets the **dev** DB as the
   app role under development settings. Always override (see §5).
5. **Container recreates wipe in-container installs** (apt packages,
   chromium, forwarders, symlinks, `cp`'d fixes). Order is law:
   recreates first, installs second, log streamer **last**.
6. **Suites run sequentially, never overlapping** each other or any
   substrate probe (the sandbox skill §0.9 race doctrine applies
   unchanged in the mirror).
7. **The forced-reset pair is single-use.** Mint a fresh pair per e2e
   run (corpus-arm → register → export). Reusing the pair fails
   deterministically on run 2+ (already-flagged account).
8. **Never claim green from a truncated tail.** Tee full suite output
   to a log file and read the summary block (55/56-style ambiguity
   cost a full rerun in the authoring session).

## 1. Survey before touching anything (state-check, then branch)

```bash
cd <repo-root>
git log --oneline -3 && git status --porcelain | head     # tree state + junk dirs at root
cat scripts/status_manifest.json | head -8                # expected counts (convention 1)
sudo docker version --format '{{.Server.Version}}'
sudo docker ps -a --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
sudo docker volume ls | grep z_sandbox                    # survived volumes = skip initdb fast path
curl -s -m 5 -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/api/v1/health/   # 200 = stack survived
curl -s -m 5 -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/                  # 307 = web survived
```

Branches: **fresh host** → full §2–§4. **Survived stack** (healthy
containers + volumes) → `--skip-build --skip-up` and start at §4's
substrate (idempotent). **Code changed since build** → rebuild the
affected image(s); the dev server serves the *image copy* (`/app`),
never the mount — a `cp` into `/app` is a debugging shortcut only,
never the deliverable.

## 2. Secrets and build

Dev values (override by exporting before any compose call):

| Var | Dev value | Why |
|---|---|---|
| `Z_SANDBOX_SECRET_KEY` | any ≥50-char string | signs dev JWTs only |
| `Z_SANDBOX_DB_PASSWORD` | `ledgersg_secret_to_change` | `ledgersg` superuser bootstrap (DEPLOYMENT §3 parity) |
| `Z_SANDBOX_APP_PASSWORD` | `CHANGE_ME_IN_PRODUCTION` | convention 2 — do not rotate in dev |
| `Z_SANDBOX_REDIS_PASSWORD` | any dev string | redis `requirepass`; also the forwarder's AUTH password |

```bash
sudo env Z_SANDBOX_SECRET_KEY=… Z_SANDBOX_DB_PASSWORD=… \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=… \
  docker compose -f docker/docker-compose-z-dev-sandbox.yml build
sudo env … docker compose -f docker/docker-compose-z-dev-sandbox.yml up -d --wait --wait-timeout 900
```

Expectation: first web build transfers a ~790 MB context (host
`node_modules` rides along — ~7 min of a ~13 min build); backend
(apt + `pip install -e ".[dev]"`) ~2 min. Later builds layer-cache
but still transfer the context. Digest-pinned bases:
`postgres:17-trixie` (multi-platform manifest), `node:24-slim`.

## 3. Census gate (before any suite)

```bash
for db in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)"
done
# expect: 39 129   (both databases)
```

Use exactly this framework-excluding `pg_class` query (the initdb
chain's own `04-demo-substrate.sh` form). A naive
`information_schema.tables` count reads **41** once migrate-created
framework tables (`auth_group`, …) land in `core` — that is
counting-method drift, not schema drift (sandbox skill §8a-bis).

## 4. Demo substrate

```bash
# unlock first (a prior e2e run can lock the shared demo account):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'"
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # host path (canonical)
# expect: "[substrate] complete" — then demo login answers HTTP 200
```

(Inside api the same script lives at
`/repo-scripts/bootstrap_demo_substrate_session40.sh` — **bash**, not
python; the host invocation against the published port is canonical.)

## 5. Backend leg (pytest, expect manifest `backend` passed)

Container prep (lost on recreate — reinstall each time):

```bash
sudo docker exec z_sandbox_api sh -c \
  'command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq git)'
sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD="$Z_SANDBOX_REDIS_PASSWORD" \
  z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py
```

Host prep (script does + restores; manual equivalent):

```bash
# move every non-whitelisted top-level DIR aside (root-census gate
# whitelists exactly: apps docs scripts skills docker .git .github .ruff_cache)
# …move to a sibling backup dir on the same filesystem, restore after…
[ -e apps/backend/.venv ] || ln -s /opt/venv apps/backend/.venv   # lint tests exec .venv/bin/ruff
```

Run (workdir and every override are load-bearing — see §0.4):

```bash
sudo docker exec -w /repo/apps/backend \
  -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg \
  -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache \
  z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee /tmp/z-backend.log | tail -3
```

Triage signatures: collection `IndexError: 4` ⇒ wrong workdir
(`/app` instead of `/repo/apps/backend`); `ConnectionError …
localhost:6379` ⇒ forwarder dead (restart it — any api
restart/recreate kills it); ruff cache `Read-only file system` ⇒
`RUFF_CACHE_DIR` unset; census-gate failure naming root dirs ⇒
move-aside missed one. Sequential only; single-process (never
`-n`/xdist — per-worker DBs carry no schema).

## 6. Web leg (vitest, expect manifest `web_unit` passed)

```bash
sudo docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'
sudo docker exec -w /app z_sandbox_web npx vitest run 2>&1 | tee /tmp/z-web.log | tail -4
```

Run from the **image tree** `/app`: its `node_modules` are
`npm ci`-complete; a host `node_modules` may be stale (observed
missing declared `tw-animate-css` → compiled-CSS tests fail).
`/docs` exists solely for the GST-parity fixture
(`docs/parity_fixtures/gst_parity_p152.json`, resolved five levels
above its test file). Expected shape: `Test Files 138 passed`,
`Tests 1075 passed` (counts per manifest at run time).

## 7. E2E leg (playwright via the runner, expect manifest `e2e` passed)

### 7a. The localhost rule (read before anything fails)

Browser origin, API origin and cookie scope must all say
**`localhost`** — never mix `127.0.0.1` and `localhost`, never use
the `api` service name browser-side:

- `ALLOWED_HOSTS` in `config/settings/development.py` is hardcoded
  `["localhost", "127.0.0.1"]` → `Host: api:8000` ⇒ `DisallowedHost`.
- Cookies are host-scoped (ports ignored): `session_hint`/refresh
  cookies for host `127.0.0.1` are invisible to JS on
  `http://localhost:3000` ⇒ no pre-flight refresh ⇒ reloads bounce
  to `/login` (session/members/credit-notes cluster).
- WebAuthn RP id defaults to `localhost` ⇒ ceremonies fail from a
  `127.0.0.1` origin (passkey/passwordless cluster). The IP-form
  variant was tried and rejected — do not retry it.

Working topology: web recreated with
`NEXT_PUBLIC_API_URL=http://localhost:8000`; web-container loopback
relay (`LOOPBACK_HTTP=1` in the forwarder: `127.0.0.1:8000 →
api:8000`); `E2E_API_URL=http://localhost:8000`;
`PLAYWRIGHT_BASE_URL` unset (config default `http://localhost:3000`).

### 7b. Prep sequence (order is law — convention 5)

```bash
# 1. recreate web pinned to localhost (compose parameterises NEXT_PUBLIC_API_URL)
NEXT_PUBLIC_API_URL=http://localhost:8000 sudo env … docker compose … up -d --wait web
# 2. tools + chromium (must match @playwright/test — 1.58.2 → chromium-1208)
sudo docker exec z_sandbox_web sh -c \
  'apt-get update -qq && apt-get install -y -qq bash curl python3 && \
   npx playwright install --with-deps chromium && \
   ln -sfn /repo/scripts /scripts && ln -sfn /repo/docs /docs'
# 3. HTTP relay in web
sudo docker exec -d -e LOOPBACK_HTTP=1 -e Z_SANDBOX_REDIS_PASSWORD=… \
  z_sandbox_web python3 /repo/docker/z-sandbox-loopback-forwarder.py
# 4. arm forced-reset (7c) — recreates api; THEN 5. start the streamer:
sudo docker logs -f z_sandbox_api 2>&1 \
  | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log' &
```

### 7c. Forced-reset arming (fresh pair every run)

The runner's own arming re-daemonizes a host backend — across
containers its `pgrep` finds nothing and it **fails soft** (spec
skips: 85 passed / 1 skipped = arming signature). To arm for real:

1. Mint pair: `FR_EMAIL=e2e-fr-$(date +%Y%m%d%H%M%S)-$(openssl rand -hex 4)@ledgersg.sg`, random password.
2. Corpus file (one sha256 line of the lowercased email) inside the
   mount: `docker/.e2e-breach-corpus.txt`.
3. Recreate api equipped: `BREACH_EMAIL_CORPUS_FILE=/repo/docker/.e2e-breach-corpus.txt`
   in the compose env; verify `/api/v1/health/` →
   `breach_corpus.email.loaded == true`, 1 entry.
4. Register the pair **after** the armed restart (`POST /auth/register/` → 201).
5. Export `E2E_FORCED_RESET_EMAIL/PASSWORD` into the runner exec
   (the runner preserves `process.env`). Restore afterwards:
   recreate api plain (empty `BREACH_EMAIL_CORPUS_FILE`), delete the
   corpus file, recreate web with the default `NEXT_PUBLIC_API_URL`.

### 7d. Run

```bash
sudo docker exec -w /app \
  -e E2E_API_URL=http://localhost:8000 -e E2E_BACKEND_LOG=/tmp/backend.log \
  -e E2E_FORCED_RESET_EMAIL="$FR_EMAIL" -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \
  z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 | tee /tmp/z-e2e.log | tail -6
```

From `/app` (not `/repo/apps/web`): the runner's Playwright
`outputDir` cannot be created on the read-only mount
(`ENOENT …/test-results`), and `/scripts` symlink covers its
substrate path. Bare `npx playwright test` is **not** a substitute —
specs require the runner's per-run credentials (`E2E_DEMO_*`) and
substrate; a bare run's ~17 passes are the no-backend subset only.

## 8. Failure triage (first check → fix)

| Symptom | First check | Fix |
|---|---|---|
| compose: `required variable … is missing` | env passed? | convention 3 |
| 13× `password authentication failed for ledgersg_app` | app password ≠ parity | §0.2 |
| pytest collection `IndexError: 4` (25 files) | workdir `/app`? | `-w /repo/apps/backend` |
| pytest `DisallowedHost` / settings surprises | settings env | `-e DJANGO_SETTINGS_MODULE=config.settings.testing` |
| cache tests `localhost:6379 ConnectionError` | forwarder alive? (`docker exec … ps`) | restart forwarder (dies on restart/recreate) |
| census gate lists root dirs | host junk present | move-aside (§5) |
| object count reads 41 | counting method | framework-excluding query (§3) |
| `cannot resolve tw-animate-css` | ran vitest from `/repo` | run from `/app` (§6) |
| parity fixture ENOENT | `/docs` symlink missing | §6 prep |
| substrate `FAIL: no token`; runner health probe fails | `Host: api` rejected | localhost rule (§7a) |
| reloads bounce to `/login` | mixed `127.0.0.1`/`localhost` | localhost everywhere (§7a) |
| passkey ceremonies fail | origin ≠ RP id host | localhost origin (§7a) |
| email-token specs find no token | streamer dead / started before a recreate | restart streamer last; check `/tmp/backend.log` size in web |
| forced-reset spec **skips** | arming incomplete | §7c (skip is fail-soft by design) |
| forced-reset spec **fails** (not skips) | reused FR pair / corpus not armed at register | fresh pair; register after armed restart (§7c) |
| `mkdir …/test-results` ENOENT | runner cwd under `/repo` | run runner from `/app` (§7d) |
| demo login `account_locked` | prior e2e negative-login specs | unlock SQL (§4) |

## 9. The two mirror-found bugs (standing pattern)

Serving as `ledgersg_app` (FORCE RLS) on the non-org-scoped auth
routes (org GUC unset) exposed, and the mirror's e2e pinned, two
real bugs invisible under the native superuser server:

1. **Claim 404** — `email_invitation_service.claim()` fetched with
   `select_related("org", "role")`; RLS hides organisation/role rows
   at NULL org GUC, so the JOIN eliminated the invitation itself
   (correct token+hash still `invitation_not_found`).
2. **Accept 500** — `membership_service.accept_membership()` saved
   under the `user_organisation` UPDATE policy
   (`org_id = current_org_id()`), matching 0 rows →
   `update_fields` guard raised.

Both fixed the same way (grep the fix sites for the pattern): bare
fetch, then transaction-local
`SELECT set_config('app.current_org_id', %s, true)` with the row's
`org_id` before any joined read/write, inside the existing
`@transaction.atomic`. **Rule for all future non-org-scoped auth
code:** never JOIN or WRITE org-scoped tables without pinning the
org GUC first; a failure that reproduces only in the mirror is a
serving-role bug until proven otherwise.

## 10. Verification loop and reporting format

Loop per leg: run → read the **tee'd log's** summary block → on
failure, triage from §8, fix the *harness* (never edit app code to
dodge topology outside §9's pattern) → re-run that leg only
(`--backend-only` / `--web-only` / `--e2e-only`).

Report back in exactly this shape:

```
census:      ledgersg_dev 39/129 · test_ledgersg_dev 39/129
backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)
web:         <manifest> passed (<files> files)
e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)
stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)
host:        git status clean of session artefacts (move-aside restored, shim/corpus removed)
```

Never report a suite green from a truncated `tail` — the summary
line and the exit code must both be in hand (convention 8).

## 11. Teardown, restore, hard rules

- The script's trap restores: moved-aside root dirs, `.venv` shim
  removal, corpus file removal, streamer kill. If SIGKILLed,
  restore manually: move dirs back from the
  `.z-sandbox-root-backup.*` sibling dir beside the repo, `rm
  apps/backend/.venv docker/.e2e-breach-corpus.txt`, kill any
  `docker logs -f z_sandbox_api` streamer.
- Plain restore (post-e2e): recreate api with empty
  `BREACH_EMAIL_CORPUS_FILE`, web with default
  `NEXT_PUBLIC_API_URL=http://api:8000`; forwarders/streamers die
  with their recreates.
- `down` stops the stack (volumes survive); `down -v` also drops
  the databases — required after any `database_schema.sql` change
  (initdb runs only on an empty volume).
- **Never:** bare pytest in the api container (convention 4);
  `-n`/xdist pytest (per-worker schema-less DBs); suites in
  parallel with each other or probes; reuse a forced-reset pair;
  start the log streamer before the last recreate; use the
  `127.0.0.1` browser topology; `manage.py test`/migrate against
  the test DB; blanket-`GRANT` on `test_ledgersg_dev` (overrides
  the schema's deliberate REVOKE pair — sandbox skill §8a-bis).

## Appendix — command index & time budget

| Step | Command (short form) | ~Time |
|---|---|---|
| Survey | §1 block | 1 min |
| Build (first) | `compose build` | 13 min (web context-dominated) |
| Up | `compose up -d --wait` | 1–3 min |
| Census + substrate | §3 + §4 | 1 min |
| Backend leg | §5 (prep + pytest) | 3 min |
| Web leg | §6 | 3 min |
| E2E prep | §7b+7c | 4 min |
| E2E run | §7d | 8–14 min |
| Full cycle | `bash docker/run_z_sandbox_tests.sh` | ~35 min first time, ~25 min warm |

Canonical artefacts: `docker/run_z_sandbox_tests.sh` (procedure),
`docker/z-sandbox-loopback-forwarder.py` (5432/6379/8000 relays),
`docker/README.md` (narrative + pitfalls table), this file (agent
driver). Mirror-verified baseline 2026-12-10: backend 2931 / web
1075 / e2e 86 green (manifest has since moved backend to 2940 —
expect the manifest number at run time per §0.1).

---

## Last execution summary for reference:

Objective
- Start the z-dev-sandbox Docker mirror (docker/docker-compose-z-dev-sandbox.yml) via sudo docker, run all test suites inside it green, fix blockers found, and capture the whole procedure repeatably in a script, an expanded docker/README.md, and an agent skill file.
Requirements
- All Docker commands use sudo docker <commands> syntax.
- Meticulously read docker/README.md, docker/docker-compose-z-dev-sandbox.yml, docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md, and docs/DEPLOYMENT.md for context.
- Make the mirror test-green by mounting the repo root into api/web containers (as P110 does for scripts/).
- Confirm tests pass per docs/session_349.md matrix.
- Create a repeatable bash script capturing all steps; expand docker/README.md; create docker/z-sandbox-tests-execution_SKILL.md as comprehensive self-contained guidance for a sub-agent.
- User approved all plans presented (mount approach, meticulous README, meticulous skill) and chose manifest-first count handling for the skill.
Decisions
- Dev secrets: Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef, Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change, Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION (dev parity required by 13 RLS tests), Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password; passed via sudo env … docker compose ….
- Added repo mounts to compose (P170): api ../:/repo:ro + ../scripts:/repo-scripts:ro, web ../:/repo:ro; added BREACH_EMAIL_CORPUS_FILE passthrough in x-dev-env; parameterised web NEXT_PUBLIC_API_URL as ${NEXT_PUBLIC_API_URL:-http://api:8000}.
- Backend pytest must run from /repo/apps/backend with -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=$Z_SANDBOX_DB_PASSWORD -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache and -p no:cacheprovider (bare command targets dev DB as app role under development settings).
- Created docker/z-sandbox-loopback-forwarder.py (stdlib TCP relay: 127.0.0.1:5432→db:5432 plain, 6379→redis:6379 with one-shot AUTH injection consuming +OK, optional LOOPBACK_HTTP=1 for 8000→api:8000) for tests hardcoding localhost:6379/1 cache and host=127.0.0.1 port=5432 DSNs.
- Web vitest runs from image tree /app (host node_modules stale, missing tw-animate-css) with ln -sfn /repo/docs /docs for the parity fixture.
- E2E topology pinned to localhost everywhere: web recreated with NEXT_PUBLIC_API_URL=http://localhost:8000, HTTP relay in web, E2E_API_URL=http://localhost:8000, PLAYWRIGHT_BASE_URL unset; the 127.0.0.1 variant was tried and rejected (breaks WebAuthn RP-id and cookie-host visibility).
- E2E run via repo runner from /app (node scripts/e2e-full-runner.mjs) with /scripts symlink, api log streamed to web /tmp/backend.log started last (after all recreates), and forced-reset legs armed manually with a fresh corpus pair per run (sha256(email) corpus file at docker/.e2e-breach-corpus.txt, recreate api with BREACH_EMAIL_CORPUS_FILE=/repo/docker/.e2e-breach-corpus.txt, register pair after arming, export E2E_FORCED_RESET_*).
- Fixed two real app bugs at source (see Important Context) rather than masking them with superuser serving.
- Capture script docker/run_z_sandbox_tests.sh is the canonical repeatable procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); census check uses framework-excluding pg_class query (naive count reads 41 after framework tables land in core).
- Suite-count expectations are manifest-driven: read scripts/status_manifest.json at run time (now 2940/1075/86 after external P172 commit), not hardcoded.
Work State
Completed
- Read all four source docs; validated compose statically; built both images; started all 4 containers (z_sandbox_db, z_sandbox_redis, z_sandbox_api, z_sandbox_web) healthy on loopback ports 5432/6379/8000/3000.
- Verified initdb census 39 objects/129 policies in both DBs (schema v1.2.44), API health 200, web 307, Redis PONG; seeded demo substrate and demo login 200.
- Initial mirror runs (pre-mount): backend 2536 passed/49 failed/34 errors, web 1061 passed/1 file failed — root-caused to repo-relative paths and hardcoded localhost topology.
- Added P170 repo mounts; backend then 2927 passed/4 failed; fixed last 4 (census move-aside of host junk dirs, apps/backend/.venv → /opt/venv shim, RUFF_CACHE_DIR); full backend 2931 passed.
- Web 1075 passed (138 files) from /app + /docs symlink.
- E2E progression: 17 (bare playwright, wrong) → 72/14 → 79/7 (127.0.0.1 origin) → 81/5 (localhost origin) → 85/1 (script run, members.spec.ts:184) → 86 passed after second app fix.
- Fixed bug 1: apps/backend/apps/core/services/email_invitation_service.py claim() — RED manual curl 404 invitation_not_found with correct token hash → GREEN typed email_not_verified 400; family tests 44/44.
- Fixed bug 2: apps/backend/apps/core/services/membership_service.py accept_membership() — RED manual repro accept 500 (0-row UPDATE under NULL org GUC) → GREEN accept 200, organisations list populated; family tests 44/44.
- Created docker/run_z_sandbox_tests.sh and ran it end-to-end: backend PASS 2931, web PASS 1075, e2e first script run 85/86, --e2e-only rerun 85/86 (same members.spec.ts:184), then after bug-2 fix + api rebuild, --skip-build --e2e-only run e2e PASS, 86 passed.
- Expanded docker/README.md (106 → 386 lines): canonical script path, secrets/parity warning, corrected substrate command, exact per-suite invocations, localhost rule, forced-reset arming, 17-row pitfalls table, mirror-found bugs section, verification checklist, updated honest boundaries (daemon proof complete).
- Created docker/z-sandbox-tests-execution_SKILL.md (386 lines) per approved outline: frontmatter with routing description, §0 conventions, survey/branch logic, boot/census/substrate, three legs, triage table, standing GUC-pin pattern, verification/reporting format, teardown/hard rules, command index appendix.
Active
- (none)
Blocked
- (none)
Next Move
1. (none) — all requested deliverables are complete; await user direction (assistant made no commit/push; external commits 0a9d6f09/158cd31c "z-sandbox tests update" and P172 e9fe5e6e appeared in git log mid-session, so verify git status/git log before assuming what is uncommitted).
Relevant Files
- docker/z-sandbox-tests-execution_SKILL.md: new agent skill — ordered procedure, triage, hard rules for repeating the mirror cycle.
- docker/run_z_sandbox_tests.sh: canonical repeatable execution script (build/up/substrate/all suites, trap-restored host prep).
- docker/README.md: expanded human-facing mirror doc (why + pitfalls + corrected commands).
- docker/docker-compose-z-dev-sandbox.yml: mirror stack; P170 /repo + /repo-scripts mounts, BREACH_EMAIL_CORPUS_FILE and NEXT_PUBLIC_API_URL passthroughs.
- docker/z-sandbox-loopback-forwarder.py: loopback relays (5432→db, 6379→redis with AUTH injection, optional 8000→api).
- apps/backend/apps/core/services/email_invitation_service.py: claim fix — bare EmailInvitation.objects.get(token_hash=…) + set_config('app.current_org_id', …, true) pin before joined reads/writes.
- apps/backend/apps/core/services/membership_service.py: accept fix — same GUC pin before membership.save(update_fields=[...]) in accept_membership().
- scripts/status_manifest.json: live expected counts (backend 2940, web_unit 1075, e2e 86, badge 4101 at last read).
- docs/session_349.md: user-supplied target matrix (backend 2931 / vitest 1075 / e2e 86 at authoring time).
- /tmp/z-sandbox-e2e.log: tee'd final e2e runner output (86 passed). /tmp/opencode/z-sandbox-script.log and z-sandbox-script2.log: earlier full script runs (85/86).
Important Context
- Mirror-verified baseline (2026-12-10 session): backend 2931, web 1075, e2e 86 — matches session_349; PAD/manifest later moved backend to 2940 via external P172 commit, so expect manifest number at run time.
- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium-1208 in web; forwarders; symlinks; cp'd fixes) — order law: recreates first, installs second, log streamer last; streamer (sudo docker logs -f z_sandbox_api | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log') dies on any api/web recreate.
- Playwright chromium must match @playwright/test 1.58.2 → chromium-1208; install after version resolves.
- Backend host prep for census gate: whitelist root dirs {apps, docs, scripts, skills, docker, .git, .github, .ruff_cache}; script moves others aside to sibling .z-sandbox-root-backup.* and restores via trap; .venv shim ln -s /opt/venv apps/backend/.venv only if absent, removed after.
- Forced-reset pair lifecycle is single-use (first login completes+flags, second refused password_reset_required, reset cures); reuse across runs fails deterministically — mint fresh per run and register only after corpus-armed api restart; runner's own arming fail-softs across containers (85 passed/1 skipped signature).
- Demo account can be locked after e2e negative-login specs; unlock SQL: UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg' (dev DB, superuser via z_sandbox_db).
- Bug evidence: claim RED = manual API claim 404 invitation_not_found despite sha256(token) matching DB token_hash (INNER JOIN through RLS-hidden core.organisation at NULL org GUC); accept RED = POST /api/v1/auth/invitations/{id}/accept/ 500, organisations list empty after (UPDATE policy org_id = core.current_org_id() matched 0 rows).
- Stack left running in plain configuration after script restore (api corpus off, web default NEXT_PUBLIC_API_URL=http://api:8000, all 4 healthy); host junk dirs restored, corpus file and .venv shim removed by script trap.
