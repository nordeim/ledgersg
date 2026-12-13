# z-dev-sandbox containers start log 5 — the P203-wave currency audit (session 410, 2026-12-13)

**Scope of this log:** the RC/OVR registration-class wave (P203, the
ADR-P202 execution contract) touched the z-sandbox family's MOUNTED and
BAKED surfaces from the repo side — this log records what the family
carries at the wave's close, the LIVE state of the standing demo
environment through its Cloudflare tunnel, and the registered (NOT yet
executed) image-rebuild plan. **No container command was run this
session: the session-410 sandbox has no Docker daemon** (no `docker`
binary, no `/var/run/docker.sock`, password-gated `sudo`) — the mirror
refresh is therefore REGISTERED here with the exact command plan for the
next Docker-capable session, per the P202 forward register's own
recommendation (the image live refresh was its first-registered row).
Nothing in this log invents a run that did not happen.

## 1. The live demo environment through the tunnel (verified this session)

```
$ curl -s -m 20 -o /dev/null -w "web:%{http_code} " https://ledgersg.jesspete.shop
web:307
$ curl -s -m 20 https://ledgersg-api.jesspete.shop/api/v1/health/
{"status": "healthy", "database": "connected", "version": "1.0.0", ...}
$ curl -s -m 20 -o /dev/null -w "login-page:%{http_code}\n" https://ledgersg.jesspete.shop/login
login-page:308
```

The standing `z_sandbox_*` containers on the tunnel host answer the
health probe with `database: connected` — the environment is UP and
healthy. Its BAKED images still carry the P202-era tree (the last
image rebuild predates the P203 commit): the tunnel demo environment
therefore does NOT yet serve the registration-class card, the
regime-aware reports banner, or the turnover-status regime dispatch.
Per the standing instruction, the tunnel remains the intentional
dev/demo environment: its dev-status and demo-credential warnings are
out of scope (do not change the z_sandbox dev env settings).

## 2. The family's repo-side currency at P203 (all verified in-tree)

- **`docker/README.md`** — the expected-suite row is bumped to the
  P203 manifest: backend **3567 passed** · web **1297 passed
  (156 files)** · e2e **86 passed**; the header comment block carries
  the wave row (v1.2.60 ADD COLUMN ONLY ×2, the census HOLDS at
  42/141, the api+web images MUST rebuild from HEAD).
- **`docker/run_z_sandbox_tests.sh`** — both expect-lines and the
  in-script logs carry 3567/1297; the census verify block stays
  42 objects / 141 policies both databases (ADD COLUMN ONLY — the
  P104/P110 fail-closed pair unchanged).
- **`docker/z-sandbox-tests-execution_SKILL.md`** — the P203 wave
  block (§ the rebuild doctrine: baked `/app` copy vs the mounted
  `/repo` test tree; an existing v1.2.59 volume applies the §13
  idempotent rung block in place, NO wipe) sits directly above the
  P202 block, newest-first per the family's convention.
- **`docker/docker-compose-z-dev-sandbox.yml` + `env_settings_explained.md`**
  — UNCHANGED by P203: the wave adds NO env knob (`.env.example`
  zero-drift verified this session, the env-settings gate green at
  61/61), no service, no port. The P202 hint-cookie knob
  (`SESSION_HINT_COOKIE_DOMAIN`) remains the family's newest knob.
- **The backend four-piece** (`apps/backend/docker-compose.yml`,
  `docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`,
  `tests/check_docker_health.py`) — UNCHANGED by P203 and verified
  current: the schema version is derived dynamically from
  `database_schema.sql`'s header (v1.2.60 flows through with no edit),
  `check_docker_health.py`'s EXPECTED pair holds at 42/141, and the
  p104/p110/p141 coherence gates carry the v1.2.60 in-step rows —
  all green in this session's canonical matrix (3567/3567,
  `pytest --reuse-db --no-migrations`).
- **The count-parity gate** (`tests/security/test_z_sandbox_count_parity_p178.py`)
  — green in the matrix: the mirror's expected totals (README row +
  runner expect-lines) track `scripts/status_manifest.json`
  (backend 3567 · web_unit 1297 · e2e 86 · badge 4950).

## 3. The registered live-refresh plan (for the next Docker-capable session)

The P203 §13 rung is ADD COLUMN ONLY ×2 on existing tables — an
existing v1.2.59 volume upgrades IN PLACE (extract the rung block,
psql THAT — the §0.5/P178 doctrine; never `psql -f database_schema.sql`
against a live volume). The dev servers serve the BAKED `/app` copy,
so the api+web images MUST rebuild from HEAD. The plan, verbatim from
the family's own quick-start (start_log_4's proven shape):

```bash
# 1. rebuild BOTH images from the P203 HEAD (the baked copy is the
#    serving copy for the dev servers; the mounted /repo:ro tree is
#    the suites' own copy)
sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
     Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
     Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
     Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker/docker-compose-z-dev-sandbox.yml build api web

# 2. apply the §13 v1.2.60 rung block IN PLACE on the standing volume
#    (the DO-block + duplicate_object idempotence; NO wipe — the demo
#    substrate survives), then recreate:
sudo docker compose -f docker/docker-compose-z-dev-sandbox.yml up -d --wait
#    the census verify (both databases — the family's own query):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"   # 42
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit');"   # 141
sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"   # 42 both DBs

# 3. the full mirror matrix (rebuild-with-Playwright flags per the
#    SKILL's WITH_PLAYWRIGHT build arg for the e2e leg):
sudo bash docker/run_z_sandbox_tests.sh
#    expect: backend 3567 · vitest 1297 (156 files) · e2e 86 — the
#    manifest's own numbers; any drift is a count-parity FAIL, never
#    prose to edit by hand (the P178 gate owns this row)

# 4. the external tunnel re-verify (start_log_4's own probe set):
curl -s https://ledgersg-api.jesspete.shop/api/v1/health/          # healthy + connected
curl -s -o /dev/null -w '%{http_code}\n' https://ledgersg.jesspete.shop   # 307
#    then the P203 surfaces through the tunnel: the Settings page's
#    registration-class card and the Reports banner's regime copy
#    (the DOM carries data-testid="registration-class-card").
```

Until that run executes on a Docker-capable host, the tunnel demo
environment stands on the P202 images (healthy, verified live above) —
the P203 code reaches the mirror with the registered refresh, not
before.
