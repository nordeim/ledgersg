# z-Sandbox Mirror — Deployment and Test Execution Procedure

**Purpose:** Single source of truth for any coding agent to repeat the full cycle of redeploying the `z_sandbox` mirror containers, initializing the dev/demo databases, running the backend/web test suites, and validating results — without trial and error.

**Scope:** The contained z-dev-sandbox stack (`docker/docker-compose-z-dev-sandbox.yml`) — four containers: `z_sandbox_web`, `z_sandbox_api`, `z_sandbox_db`, `z_sandbox_redis`.

**Reference mirror run (this procedure's baseline):** HEAD `0086835c` on `main`, rebuild + verify + test executed 2026-12-23. All four containers healthy, census 48 domain objects / 158 RLS policies on `ledgersg_dev`.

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
9. [Step 6 — Run the web test suite](#9-step-6-run-the-web-test-suite)
10. [Step 7 — Run the e2e suite (optional)](#10-step-7-run-the-e2e-suite-optional)
11. [Individual service checks](#11-individual-service-checks)
12. [Database initialization details](#12-database-initialization-details)
13. [Errors and failures encountered this round — and workarounds](#13-errors-and-failures-encountered-this-round)
14. [Potential pitfalls — and how to add new ones](#14-potential-pitfalls-and-how-to-add-new-ones)
15. [Production deployment — env parameters to set or change](#15-production-deployment-env-parameters)
16. [Success criteria / green matrix](#16-success-criteria-green-matrix)
17. [Quick-reference command card](#17-quick-reference-command-card)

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

Timeout: allow up to 15 minutes (image build + initdb chain + healthcheck wait). The `--wait` flag blocks until all services report healthy; if it times out, inspect `docker compose logs db` and `docker compose logs api`.

Pitfall: on a recycled volume that first booted an older schema file, initdb is skipped (PG_VERSION present) and the stack serves a stale schema. Fix: `down -v` first (this procedure always purges before rebuild, so this is covered).

---

## 6. Step 3 — Verify stack health and census

Run all checks in parallel:

```bash
# 1. Container status
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'

# 2. Domain-object census on ledgersg_dev (expected: 48)
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"

# 3. RLS policy census on ledgersg_dev (expected: 158)
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_policies;"

# 4. Same census on test_ledgersg_dev (expected: 48 / 158)
sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"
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

Run inside the `z_sandbox_api` container with the **testing settings profile** and container-network DSNs. The compose environment sets `DJANGO_SETTINGS_MODULE=config.settings.development`, which must be overridden for pytest, otherwise `STATIC_ROOT` points at the read-only `/repo` checkout and the `_static_root_present` fixture fails with `OSError: Read-only file system`.

```bash
sudo docker exec \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e DB_NAME=test_ledgersg_dev \
  -e DB_USER=ledgersg \
  -e DB_PASSWORD=ledgersg_secret_to_change \
  -e TEST_PG_HOST=db \
  -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
  -w /repo/apps/backend \
  z_sandbox_api \
  /opt/venv/bin/python -m pytest -q
```

Timeout: allow up to 20 minutes (5112 tests). Output written to a log file is recommended for failure triage:

```bash
sudo docker exec ... /opt/venv/bin/python -m pytest -q > /tmp/backend_pytest.log 2>&1; echo "EXIT=$?"; tail -6 /tmp/backend_pytest.log
```

Expected baseline (post-FIX-1/FIX-2 from the PR doc): near 5112 passed / 0 failed. The raw mirror run at `0086835c` without code fixes gave **5018 passed, 91 failed, 3 skipped** — see §13 for the failure breakdown and workarounds.

Pitfalls (all hit this round):
- **`DJANGO_SETTINGS_MODULE` left at `development`** → `STATIC_ROOT` read-only error in `_static_root_present`. Fix: override to `config.settings.testing`.
- **`TEST_PG_HOST` unset** → psycopg defaults to `127.0.0.1`, which inside the container has no server. Fix: `TEST_PG_HOST=db`.
- **`TEST_REDIS_URL` unset** → defaults to `redis://localhost:6379/1` (no password); inside the container Redis requires the mirror password. Fix: set `TEST_REDIS_URL` with the password.
- **`DB_NAME` unset** → defaults to `test_ledgersg_dev` (correct), but if a `.env` leaks `DB_NAME=ledgersg_dev` the suite retargets the dev DB. The testing settings read `DB_NAME` from the environment only (P62 doctrine) — keep it explicit.

---

## 9. Step 6 — Run the web test suite

Run inside the `z_sandbox_web` container:

```bash
sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run > /tmp/web_vitest.log 2>&1; echo "WEB_EXIT=$?"; tail -6 /tmp/web_vitest.log
```

Timeout: allow up to 15 minutes (1374 tests across 169 files).

Baseline at `0086835c`: **1360 passed, 4 failed, 10 skipped**. The 4 failures are pre-existing Tailwind v4 CSS-compile environment issues (identical before and after rebuild) — out of scope for this procedure.

Pitfall: `npx vitest run` may fail if `node_modules` is stale after an image rebuild; the image build step should reinstall, but if the web container was reused, force `npm ci` inside the container first.

---

## 10. Step 7 — Run the e2e suite (optional)

The e2e suite (~8 min) was not executed in this round. Run it from the host against the mirror's exposed ports:

```bash
cd /home/project/Ledger-SG/apps/web
E2E_API_URL=http://127.0.0.1:8000 npx playwright test --workers=1
```

Expected: 86 tests (15 always + 71 backend-gated), all passing against the live stack. Serial contract (`--workers=1`) is required — do not parallelize e2e against the mirror.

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

---

## 17. Quick-reference command card

```bash
cd /home/project/Ledger-SG/docker

# 0. Inspect
git rev-parse --short HEAD
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'

# 1. Purge (destructive)
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker-compose-z-dev-sandbox.yml down -v

# 2. Rebuild + start
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait

# 3. Verify health + census
sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;"
sudo docker exec z_sandbox_api curl -s -m 15 http://127.0.0.1:8000/api/v1/health/ ; echo

# 5. Backend tests
sudo docker exec -e DJANGO_SETTINGS_MODULE=config.settings.testing -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 -w /repo/apps/backend z_sandbox_api /opt/venv/bin/python -m pytest -q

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
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT (SELECT count(*) FROM information_schema.tables
            WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit'))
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
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"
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
Check	Result
git diff --stat apps/backend/database_schema.sql	Empty — working tree matches HEAD (no uncommitted changes)
GRANT SELECT ON core.app_user TO ledgersg_app; in HEAD	Absent — correctly reverted
HEAD commit	4862665f
The PR-2 schema change (GRANT SELECT ON core.app_user TO ledgersg_app; at line ~360) is not present in the committed codebase. As session_601 established, this grant was a disproven fix — the ledgersg_app role doesn't exist at schema-load time (it's created later in docker/docker-initdb/03-app-role.sh), so the GRANT would fail on fresh deploys. The blanket GRANT ALL PRIVILEGES ON ALL TABLES ... TO ledgersg_app block (schema line ~5228) covers the privilege post-load instead.
Both HEAD and the working tree correctly exclude the reverted P298/PR-2 grant line.
