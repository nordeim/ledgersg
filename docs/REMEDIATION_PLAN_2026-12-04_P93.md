# LedgerSG Remediation Plan P93: The Contained Backend Stack (Docker PG + Both Dev Databases + Redis + API + Celery, the Orchestration Script, and a Real Health Check) — the AI-Agent-Usable Container Path Made Whole

**Date:** 2026-12-04 (session 205/206)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P92.md` (executed at `296bf8a0`, pushed; `session_205.md` added the P92 transcript)
**Inputs validated this session (a SURVIVING full stack — PG/Redis/both dev
servers up; the P92 HEAD pulled with `session_205.md`):** the four Docker
surfaces read in full (`docker-compose.yml`, `Dockerfile`,
`backend_api_service_docker.sh`, `tests/check_docker_health.py`), the
role/RLS model they must satisfy (the runbook §3 role, the schema §15
app-roles + the FORCE-RLS loop, `config/settings/testing.py`'s
environment-read `DB_NAME`), the settings modules that exist
(`development`/`service`/`production`/`testing`), celery's reality
(`config/celery.py` + tasks in invoicing/peppol + the pinned
`celery[redis]==5.6.2`), the health endpoint's shape
(`config/urls.py` `/api/v1/health/`), and every doc surface that names
Docker (README's two-path section, DEPLOYMENT's "Optional: the Docker
route", AGENTS/CLAUDE's zero mentions). **The sandbox has no Docker
daemon** (no `docker`/`podman` binary, no socket) — the same constraint
the P11 sprint recorded honestly — so this sprint's verification is
static-plus-logic: the stack gate, `bash -n`, the health-check's
self-test, and the compose/Dockerfile contract assertions are all
TDD-able here; the live build-and-boot proof stays registered for a
Docker host, and the health check is rewritten to degrade gracefully
(exit-code 2 SKIP) wherever no daemon exists.

## 1. The findings (verified live, this session)

### Finding 1 — the Docker surfaces are real but NOT a contained backend environment (the headline; four gaps across four files)

1. **`docker-compose.yml` serves ONE database, not the dev databases.**
   The compose creates only `ledgersg_dev` (POSTGRES_DB) and loads
   `database_schema.sql` into it once (the initdb volume). The repo's
   own SQL-First architecture lands the schema in BOTH databases —
   `ledgersg_dev` AND `test_ledgersg_dev` (the pytest suite's target:
   `config/settings/testing.py` reads `DB_NAME` from the environment,
   default `test_ledgersg_dev`; the P62 doctrine). A contained backend
   environment that cannot run the backend's own test suite is not
   contained: an AI agent (or a CI runner) inside the container path
   has nowhere to point the suite.
2. **`tests/check_docker_health.py` is a 29-line stub that checks ONE
   service.** It verifies only the `ledgersg_db` container's health
   status; no Redis, no API health endpoint, no celery worker — and
   with no Docker daemon or SDK it dies with a traceback (no graceful
   skip), so it can never run in a daemonless CI lane or a sandbox like
   this one. The file sits in `tests/` uncollected (`check_*` is not
   `test_*`), untested and unprotected against drift.
3. **`backend_api_service_docker.sh` (501 lines, v1.0.0, 2026-02-27)
   is not a Docker script at all.** It manages a BARE-METAL service: a
   hardcoded `/opt/venv`, `nohup` + PID files under `~/.ledgersg`,
   `lsof` port probes, and a `config.settings.service` runserver — it
   never invokes `docker` or `docker compose` once. The file named
   "docker" cannot deploy the Docker path; an agent following its help
   text deploys something else entirely (and the `status` branch
   reports a "Django 6.0.2" version string that drifted from the
   installed Django 6.0.10).
4. **The docs name the Docker path but leave it unusable end-to-end.**
   DEPLOYMENT's "Optional: the Docker route" documents `docker compose
   up -d` in four lines (no test DB, no script, no health check, the
   P11 static-validation caveat); README's Deployment section still
   offers the HuggingFace kitchen-sink single container as a first-class
   alternative; AGENTS.md and CLAUDE.md — the two surfaces agents
   actually read — contain ZERO `docker compose` mentions, so an agent
   that needs a contained backend has no signal the path exists.

**The harm:** the user's goal — "a seamless containerized cloud
deployment for all the backend related services that AI agents can
interact with or without going through the frontend web service" — is
one-quarter built: `docker compose up` boots an API whose suite has no
database, whose health check cannot report on the stack it serves, and
whose dedicated orchestration script deploys a different thing.

### Finding 2 — the register, re-verified honest (the eighth sweep)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  Re-run this session: every `audit.event_log` reference remains an
  `.emit` writer, a model definition, or a comment; no endpoint reads
  the audit log; all membership reads are org-scoped RLS reads.
  **Registered, deliberately not built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. **Registered, untouched.**
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the THIRTIETH
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** on the
  surviving stack (the v4 space-y-trap check included); the translate
  probe runs sequentially after the suites land (the P91/P92 race-row
  convention); the e2e mobile-nav specs green in the baseline run;
  `shell.tsx`'s contracts re-verified against the
  `nextjs16-tailwind4` skill's failure taxonomy.

### The vitest / playwright suites (the standing ask)

Both suites exist, are configured, and run green on the surviving stack
— `apps/web/vitest.config.ts` (845/845, 101 files) and
`apps/web/playwright.config.ts` (63/63 via `test:e2e:full`). **No new
vitest/playwright tests this sprint**: the sprint's findings live in
the backend/container tree; the suite movement lands in the backend
pytest suite (the new stack gate) and the manifest moves WITH it.

## 2. The plan (TDD, RED-first)

### T1 — the contained-backend-stack standing gate (RED-first, the headline)

New `apps/backend/tests/security/test_docker_backend_stack_p93.py` —
5 tests. The doctrine: the Docker path is a FIRST-CLASS deployment
surface, so its four files are pinned to the repo's own contracts
(the same way the corpus gate pins the docs surfaces). All assertions
are static/logic — no daemon required:

1. `test_compose_serves_the_full_contained_backend_stack` — parse
   `docker-compose.yml` (PyYAML is already a transitive dep of the
   tooling; imported lazily so the gate degrades cleanly): the service
   set is exactly {db, redis, api, celery} (NO frontend/web service —
   the user's exclusion); db+redis carry healthchecks; api+celery
   depend on both with `condition: service_healthy`; the schema file
   is mounted into the initdb hook; api publishes :8000 and connects
   with the documented dev credentials (`DB_USER: ledgersg`, the
   runbook §3 model); DJANGO_SETTINGS_MODULE names an EXISTING settings
   module (the compose names are validated against
   `config/settings/<name>.py` on disk — the old `service`-vs-
   `development` class of drift becomes structurally impossible).
2. `test_compose_provisions_both_dev_databases` — the initdb bootstrap
   script (`apps/backend/docker-initdb/02-test-db.sh`, NEW) exists,
   `bash -n` clean, creates `test_ledgersg_dev` when absent, and loads
   the SAME `database_schema.sql` into it (the SQL-First both-databases
   doctrine, the P62 testing.py contract); the compose mounts it into
   `docker-entrypoint-initdb.d` AFTER the schema file.
3. `test_dockerfile_and_dockerignore_pin_the_image_contracts` —
   `python:3.12-slim` FROM; `pip install -e .` (the P11/H-6 doctrine);
   the production collectstatic build step; non-root USER before
   EXPOSE/CMD; HEALTHCHECK against `/api/v1/health/` (the endpoint
   cross-checked against `config/urls.py`); gunicorn CMD; and the NEW
   `apps/backend/.dockerignore` excludes `.venv`, `__pycache__`,
   `*.pyc`, `.pytest_cache`, `.env` (the COPY-context bloat class).
4. `test_health_check_covers_every_backend_service_and_skips_without_a_daemon`
   — the rewritten `tests/check_docker_health.py`: imports cleanly; a
   `--self-test` mode passes with exit 0 using a fake docker client
   (pure logic — the per-service status parsing, the db/redis/celery
   container-attr walk, the api HTTP check, the exit-code mapping
   0/1/2); the runtime mode checks ALL FOUR services (db, redis, api,
   celery) and exits 2 with a clear SKIP message when no daemon/SDK
   exists (never a traceback).
5. `test_orchestration_script_is_a_compose_wrapper` —
   `backend_api_service_docker.sh`: `bash -n` clean; header bumped
   (2.0.0, the P93 provenance); the subcommand table covers
   up/down/restart/status/logs/health/smoke/help; the implementations
   invoke `docker compose` (the file finally does what its name says);
   no `/opt/venv` or nohup/PID-file bare-metal remnants; the health
   subcommand wires to `tests/check_docker_health.py`.

**The RED:** all five fail on the current tree (the compose has no
test-db bootstrap mount; the health check is a stub; the script has no
`docker compose`; the `.dockerignore` is absent). Then the fixes:

1. `apps/backend/docker-initdb/02-test-db.sh` (NEW): create
   `test_ledgersg_dev` idempotently, then load the schema into it via
   the same `01-schema.sql` the initdb hook already ran for the dev
   database (the file is mounted read-only beside it).
2. `docker-compose.yml`: mount the bootstrap script into the initdb
   hook (after the schema file); keep the dev-role env as-is (it
   already matches the runbook model); no other structural change.
3. `apps/backend/.dockerignore` (NEW): the build-context exclusions.
4. `tests/check_docker_health.py`: the full rewrite (the four-service
   check, the daemonless SKIP, the self-test mode, the argparse CLI).
5. `backend_api_service_docker.sh`: the full rewrite to the compose
   orchestrator (v2.0.0): `up [-d]` (`--wait` for the healthchecks),
   `down`, `restart`, `status` (`docker compose ps` + the health
   check), `logs [service]`, `health` (delegates to the health-check
   module), `smoke` (the API health curl + a login-roundtrip against
   the demo credentials), `help`; paths resolved relative to the
   script; no daemon present → a clear SKIP message + exit 2 (the
   same degradation contract as the health check).

**GREEN:** the gate 5/5; the full security tree green.

### T2 — the corpus manifest moves (the P84 doctrine at a suite-count change)

Backend 1413 → 1413 + N (N = the new gate's 5 tests → **1418**), badge
2321 → **2326**. `scripts/status_manifest.json` + the six pinned
surfaces (the README intro/badge/comment/Backend-Suite row, the PAD
Test-Coverage row, DEPLOYMENT §7's comment) move in the same commit.

### T3 — the docs batch (the Docker path made navigable, then the standing surfaces)

1. **README.md** — the Deployment section's Docker subsection rewritten:
   the backend compose is the documented contained path (the service
   table incl. the test database, the orchestration script's
   subcommands, the health-check contract, the AI-agent interaction
   examples — curl the API on :8000, psql into the db container); the
   HF kitchen-sink paragraph stays but demoted to its honest status
   (the archive-era artifact, the GitHub-HEAD caveat it already
   carries); the P93 milestone row + the corpus surfaces (T2).
2. **AGENTS.md** — the P93 status block (the top-insertion convention)
   now includes the Docker path summary + the pointer
   (`apps/backend/backend_api_service_docker.sh help`).
3. **CLAUDE.md** — the governing header (2.91.0): the P92 status
   demoted, the P93 status block, AND the Docker-path bullet in the
   quick-reference area (the first CLAUDE.md mention of the container
   path).
4. **docs/DEPLOYMENT.md** — the "Optional: the Docker route" block
   expanded to the full subcommand walkthrough (up → health → smoke →
   logs → down; the test-database provisioning note; the health-check
   exit-code contract 0/1/2; the honest static-validation statement
   updated to the P93 gate) + §16's P93 revision entry.
5. **API_CLI_Usage_Guide.md** — the 3.27.0 header + the P93 addendum:
   NO API-surface change (the honest statement; the container path
   serves the same endpoints at the same paths — the base URL changes
   to the published :8000 only when the compose runs).
6. **Both posters** (`docs/ledgersg-poster_ds1.html` +
   `docs/ledgersg_poster_qw4.html`) — the counts surfaces move with
   the manifest (1418/2326/93) + the sprint-note line.
7. **The sandbox runbook** — §8's readiness numbers (post-P93: 1418);
   §9 gains ONE row: the daemonless-Docker validation doctrine (the
   static gate + bash -n + the self-test — the health-check's exit-2
   SKIP is the designed behavior, not a failure).
8. **worklog.md** — the P93 entry (the head insertion).
9. **docs/session_206.md** — the sprint's own log (session_205 is the
   prior transcript already in the tree — the two-file convention).
10. **`.env.example`** — the sweep re-verification (zero drift
    expected; the compose's env is self-contained and adds NO new
    code-read variables).

### T4 — the screenshots (session 206 → 752-759)

The canonical pair: `node scripts/capture-screenshots-session.js 206` +
`python3 scripts/verify-screenshots-session.py 206` — the 8 standing
surfaces, numbered 752-759 (the formula: 640 + (session−192)×8). The
substrate compactor runs FIRST, and NO suite runs overlap the capture
(the P89/P91/P92 lesson).

### T5 — the final gates (the standing matrix, all POST-change)

pytest ×2 (1418) · vitest 845/845 (unchanged) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide (the new/rewritten Python files included) · mypy
596/823 (the ratchet holds; the rewritten health-check module must be
typed clean) · e2e:full 63/63 (unchanged) · mobile-nav 17/17 +
translate (the THIRTIETH consecutive sprint, no TailwindCSS v4 bug) ·
the corpus-truth gate 4/4 (the manifest moves with the surfaces) · the
new stack gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4 ·
the runbook truth gate 5/5 · the p83 probe 9/9 · the env sweep
zero-drift · npm audit 0 + pip-audit 0 · the screenshots
pixel-verified.

## 3. The validation of this plan against the codebase (performed before execution)

- Finding 1 verified file-by-file: all four Docker surfaces read in
  full (the compose's POSTGRES_DB/initdb volume/the api env block; the
  Dockerfile's P11 header + the gunicorn CMD; the script's v1.0.0
  header, the `/opt/venv`, the nohup/PID model, the zero `docker`
  invocations, the "Django 6.0.2" drift string; the health check's
  29-line single-service shape).
- The role/RLS model verified: the runbook §3 creates `ledgersg`
  SUPERUSER (the dev model the compose already matches); the schema §15
  defines the production-shaped `ledgersg_owner`/`ledgersg_app` pair
  with the CHANGE_ME placeholders (the §12.3 rotate step) — the
  compose keeps the dev model and the docs note the §15 path.
- The pytest target verified: `config/settings/testing.py` reads
  `DB_NAME` environment-only (default `test_ledgersg_dev`) — the
  both-databases doctrine is a hard contract, not a convention.
- celery verified real: `config/celery.py`, the tasks modules, the
  pinned dependency — the compose's celery service is legitimate.
- The RED preconditions verified: `docker-initdb/` and
  `.dockerignore` do not exist; the script contains no `docker compose`
  string; the health check has no `--self-test` and no exit-2 path.
- The baseline reproduced BEFORE any change (this session, the
  surviving stack): tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
  596/823 · mobile-nav 17/17 · pytest/vitest in-flight at plan time
  (1413/845 expected — no byte moved since P92's green) · e2e:full
  pending (63/63 expected; re-proven POST-change per the standing
  convention).

## 4. The open decisions (resolved here, per the sprint's standing authority)

1. **The compose keeps the documented DEV role model** (app connects as
   the runbook §3 superuser `ledgersg` — the exact credentials
   `.env` and the whole suite already use and which are proven against
   the schema). The schema §15's production-shaped `ledgersg_app`
   model stays documented as the production path (DEPLOYMENT §12.3) —
   switching the container to it would change RLS behavior the
   entire suite has never exercised; registered, deliberately not
   built this sprint.
2. **The test database is provisioned by an initdb bootstrap script**,
   not by extending the schema file: the schema file is the single
   SQL-First source of truth (never edit it for environment plumbing);
   the script re-uses it verbatim for the second database — the same
   doctrine DEPLOYMENT §13 already encodes for upgrades.
3. **The orchestration script is REWRITTEN, not patched**: its v1.0.0
   bare-metal behavior (the `/opt/venv` venv, nohup + PID files) is
   the wrong tool for the named purpose and actively misleading for
   agents; the rewrite keeps only the UX conventions (the colored
   log lines, the help table) and replaces every mechanism. The old
   host-service workflow remains available in git history; the
   DEPLOYMENT §12.1 systemd/gunicorn units are the documented
   non-Docker serving path.
4. **The health check's exit contract is 0 healthy / 1 unhealthy /
   2 skipped** — a daemonless environment is NOT a failure (CI lanes
   and sandboxes must not false-red), but it is also not a pass
   (a caller must be able to distinguish "all green" from "could not
   check").
5. **No Docker build happens in this sandbox** (no daemon — the P11
   precedent): the gate, bash -n, and the self-test are the
   verification; the live build-and-boot proof is registered for the
   next Docker-equipped host, and every doc that names the path
   carries the honest static-validation statement.
