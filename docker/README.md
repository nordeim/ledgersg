# The z-dev-sandbox mirror — a second, fully-contained Docker setup

`docker/docker-compose-z-dev-sandbox.yml` reproduces the development
sandbox this repo is built in — **four services** (PostgreSQL 17, Redis,
the backend venv, the web dev server), the **code and the complete
dev/test schemas deployed automatically when the image is built** — so
an independent host can run the same suites and validate the same
results, with or without the frontend.

It is the *mirror* stack; `apps/backend/docker-compose.yml` (the P110
stack) remains the production-oriented backend-only deployment. The
differences, stated plainly:

| | P110 (`apps/backend/`) | z-mirror (`docker/`) |
|---|---|---|
| Purpose | contained backend serving | independent test mirroring |
| Services | db + redis + api + celery + beat | db + redis + api + **web** |
| PostgreSQL | 16 (production contract) | **17-trixie** (the sandbox's own: Debian 13 + PG 17) |
| Code | bind-mounted (live editing) | **COPIED at build** (image = repo) |
| Schema | initdb chain | same initdb chain, **both DBs verified** |
| Settings | production (least-privilege) | **development** (the sandbox's own) |

## First boot (a freshly-cloned host)

```bash
cd ledgersg/docker

# The four required dev secrets (the sandbox's own .env values work):
export Z_SANDBOX_SECRET_KEY="any >=50-char dev value (signs dev JWTs only)"
export Z_SANDBOX_DB_PASSWORD="the postgres superuser bootstrap password"
export Z_SANDBOX_APP_PASSWORD="the ledgersg_app serving password"
export Z_SANDBOX_REDIS_PASSWORD="the redis requirepass value"

# Build (the code lands in the image — a git pull + rebuild IS the
# deploy) and gate on health:
docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
```

The `db` service (postgres:17-trixie — the same generation the
Debian 13 sandbox runs) loads the initdb chain on its **empty-volume
first boot**: `01-schema.sql` (the full v1.2.44 schema into `ledgersg_dev`) →
`02-test-db.sh` (the same schema into `test_ledgersg_dev` — the
both-databases doctrine) → `03-app-role.sh` (the `ledgersg_app` role's
password) → `04-demo-substrate.sh` (the both-DBs object-count
verification + the completion marker the healthcheck gates on).
**A schema-file change requires removing the volume**
(`docker compose down -v`) — initdb runs only on an empty volume.

## The demo substrate (the post-up step)

The sandbox's demo org/user (the one the screenshots and e2e run
against) is seeded **through the API**, not initdb — it needs the api
service answering. After `up --wait`:

```bash
docker exec z_sandbox_api python /repo-scripts/bootstrap_demo_substrate_session40.sh \
  http://127.0.0.1:8000
```

(Or run the script from the host against the published port.) It is
idempotent — reuse-what-exists, exactly as `DEPLOYMENT.md` §9 documents.

## Running the suites inside the mirror

```bash
# the backend suite (2931) against the mirrored test DB:
docker exec z_sandbox_api python -m pytest -q

# the web unit suite (1075):
docker exec z_sandbox_web npx vitest run

# the e2e suite (86) — needs the playwright leg of the web image:
docker compose -f docker-compose-z-dev-sandbox.yml build web --build-arg WITH_PLAYWRIGHT=1
docker exec z_sandbox_web npx playwright test
```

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

- The compose and both Dockerfiles are **statically validated**
  (`docker compose config`; the P11 validation-honesty note: no Docker
  daemon exists in the authoring sandbox). Building on a Docker host is
  the registered follow-up.
- **P167 — the trixie re-base (the cycle prompt's explicit ask):** the
  db image and the backend Dockerfile's base are `postgres:17-trixie`
  (digest live-verified against the Docker Hub API: the multi-platform
  manifest `97fb5337...af1a9`; the owner-specified layer digest
  `0fcd3693...c121` is the amd64 layer of the same image), and the web
  image is `node:24-slim` (`115c0283...d27b8`) — the sandbox's own
  Node generation, live-verified at v24.23.0. The P166 placeholder-digest
  note is retired; the remaining honest boundary is only the daemon
  absence (build on a Docker host to complete the proof).
- The mirror does NOT reproduce the sandbox's rootless-PG socket path
  or its `/home/z` layout — the services are containerized equivalents,
  not byte-identical processes.
