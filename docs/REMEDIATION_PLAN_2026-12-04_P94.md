# LedgerSG Remediation Plan P94: The Contained Backend Stack, Completed — the Beat Scheduler Joins (Worker + Beat, the Documented Serving Pair), the Env Anchor Deduplication, Restart Policies, and the Orchestrator's Agent Ergonomics (reinit + db + Env-Driven Smoke Credentials)

**Date:** 2026-12-04 (session 207/208)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P93.md` (executed at `79b3e25b`, pushed; `session_207.md` added the P93 transcript)
**Inputs validated this session (a SURVIVING full stack — PG/Redis/both dev
servers up; the P93 HEAD pulled with `session_207.md`; the tree is byte-
identical to the P93 push — the pull brought only the transcript):** the
four P93 Docker surfaces re-audited against the P94 brief ("improve/update
the necessary Docker container deployment method ... PostgreSQL server and
dev databases, Redis, backend API"), the celery configuration's reality
(`CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"`
in `config/settings/base.py:295` — the scheduler is PINNED and configured;
DEPLOYMENT §10 documents worker + beat as the serving pair), the compose's
fresh audit (the api/celery env blocks are LINE-IDENTICAL duplicates —
SECRET_KEY/DB_NAME/REDIS_URL ×2 — and a third copy would arrive with beat;
NO restart policy on any service), the orchestrator's agent-ergonomics
gap (the documented footgun "re-init requires `docker compose down -v`"
is NOT a script subcommand; the documented agent interaction
"`docker exec -it ledgersg_db psql ...`" is NOT a script subcommand; the
smoke credentials are HARDCODED in the script body), and the health
check's service coverage (4 containers — beat would be a 5th). **The
sandbox still has no Docker daemon** — the P11/P93 honesty continues:
the verification is the standing static/stack gate + `bash -n` + the
health check's `--self-test`; the live build-and-boot proof stays
registered for a daemon-equipped host.

## 1. The findings (verified live, this session)

### Finding 1 — the contained stack is missing HALF the documented celery serving pair (the headline)

The P93 compose ships the celery WORKER only. The repo's own
configuration says more: `CELERY_BEAT_SCHEDULER =
"django_celery_beat.schedulers:DatabaseScheduler"` is pinned in
`config/settings/base.py` and `django-celery-beat` is a pinned
dependency (the A-6 note in pyproject), and DEPLOYMENT §10/§12.1
document "run the worker + beat units" as the serving pair. The
contained backend — the environment meant to be COMPLETE for AI agents —
runs half of it: any periodic/queued task the platform schedules would
never fire inside the container path. **The compose lacks `beat`.**

### Finding 2 — the compose env blocks are copy-pasted (the DRY drift trap)

`docker-compose.yml` defines the SAME 8-variable env block twice (api
lines ~53-60, celery lines ~85-92) — and P94's beat would make it
three. The P93 class of drift (a settings module renamed in one copy,
missed in the other) is one edit away: the block already drifted once
in repo history (the P11 compose-credentials fix had to touch every
copy). The compose format's YAML anchors (`x-backend-env: &backend-env`
+ `<<: *backend-env`) exist precisely for this; the stack gate can pin
the deduplication statically (the RAW text carries the anchor; the
service blocks carry no literal `SECRET_KEY` lines).

### Finding 3 — no restart policy on any service (the cloud-deployment gap)

For a "seamless containerized cloud deployment" the compose has NO
`restart` policy on any of the four services: a container crash or a
host reboot leaves the stack down until an operator intervenes.
`restart: unless-stopped` is the standard for a self-healing dev/cloud
stack (it also survives daemon restarts without `always`'s
ignore-manual-stop semantics).

### Finding 4 — the orchestrator's agent ergonomics stop one step short

The P93 script's docs TEACH three workflows the script itself does not
COMMAND: (1) the re-init footgun ("re-init requires: `docker compose
down -v`" — printed by `down` and documented in DEPLOYMENT — is a raw
compose invocation an agent must know to type, destroying the volumes
on the way); (2) the database interaction path ("`docker exec -it
ledgersg_db psql -U ledgersg -d ledgersg_dev`" — README/DEPLOYMENT
teach it, the script has no `db` subcommand); (3) the smoke credentials
are hardcoded in the script body (`SMOKE_LOGIN_BODY` literal) — an
agent pointing the stack at different seed credentials must edit the
script. Each is a one-subcommand fix: `reinit` (down -v + up --wait —
the footgun made deliberate and named), `db` (the psql wrapper with
the database argument), and `SMOKE_EMAIL`/`SMOKE_PASSWORD` environment
overrides with the current defaults.

### Finding 5 — the register, re-verified honest (the ninth sweep)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  Re-run: every `audit.event_log` reference remains an `.emit` writer,
  a model definition, or a comment; no endpoint reads the audit log.
  **Registered, deliberately not built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. **Registered, untouched.**
- **The live Docker build-and-boot proof:** still registered (no
  daemon here — P94's verification is the standing gate + bash -n +
  the self-test, the P93 ceiling).
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the THIRTY-FIRST
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** on the
  surviving stack; the translate probe runs sequentially after the
  suites land; the e2e mobile-nav specs green in the baseline run.

### The vitest / playwright suites (the standing ask)

Both suites exist, are configured, and run green on the surviving stack
(`apps/web/vitest.config.ts` 845/845, `apps/web/playwright.config.ts`
63/63). **No new vitest/playwright tests this sprint**: the sprint's
findings live in the backend/container tree; the suite movement lands
in the backend pytest suite (the new P94 gate) and the manifest moves
WITH it.

## 2. The plan (TDD, RED-first)

### T1 — the P94 stack gate (RED-first, the headline)

New `apps/backend/tests/security/test_docker_backend_stack_p94.py` —
5 tests extending the P93 contracts (the P93 gate's
`CONTAINED_SERVICES` constant moves WITH the truth — one line, the
living-contract convention the corpus gate established):

1. `test_compose_ships_the_full_celery_serving_pair` — the service set
   is exactly {db, redis, api, celery, **beat**}; the beat service
   exists with the DatabaseScheduler command (`celery -A config beat`,
   the scheduler inherited from `CELERY_BEAT_SCHEDULER` — the raw text
   must NOT hardcode a different scheduler), depends_on db with
   `condition: service_healthy`, mounts the same bind volume, and the
   worker/celery service still exists unchanged.
2. `test_compose_env_blocks_are_anchored_not_duplicated` — the RAW
   compose text defines the `x-backend-env` anchor; the api/celery/beat
   service blocks contain NO literal `SECRET_KEY:`/`DB_NAME:` lines
   (the env comes from the anchor); the PARSED api environment still
   carries the full 8-variable contract (the anchor actually resolves —
   PyYAML resolves anchors at parse time) with DB_USER=ledgersg,
   DB_NAME=ledgersg_dev, the settings module naming an EXISTING file.
3. `test_compose_services_carry_restart_policies` — every service in
   the compose declares `restart: unless-stopped` (parsed, not grepped).
4. `test_health_check_covers_beat_and_the_orchestrator_gains_agent_commands`
   — the health check verifies `ledgersg_beat` (5 containers + the API
   HTTP check); its `--self-test` passes with the FIVE-service fixtures
   (the daemonless skip shape covers 5 services); the orchestrator's
   subcommand table covers `reinit` (which runs `down -v` then
   `up -d --wait` — the footgun made deliberate), `db` (the psql exec
   into ledgersg_db, database argument accepted), and reads
   `SMOKE_EMAIL`/`SMOKE_PASSWORD` from the environment with the current
   defaults (no hardcoded credential literal in the smoke body);
   `bash -n` clean on both scripts.
5. `test_initdb_bootstrap_guards_the_schema_file` —
   `docker-initdb/02-test-db.sh` fails fast with a clear message when
   `01-schema.sql` is not mounted (the `[ -f ... ]` guard before the
   load) and echoes its progress (the both-database landing visible in
   `docker compose logs db`).

**The RED:** all five fail on the current tree (no beat service, no
anchor, no restart policies, no beat check/reinit/db/env-creds, no
initdb guard). Then the fixes:

1. `docker-compose.yml`: the `x-backend-env` anchor (the shared env
   block), `restart: unless-stopped` on all five services, the NEW
   beat service (`celery -A config beat -l info`, depends_on db
   service_healthy, the same bind mount).
2. `tests/check_docker_health.py`: `BEAT_CONTAINER = "ledgersg_beat"`
   joins the sweep (6 checks total: 5 containers + the API HTTP); the
   self-test fixtures gain the beat container (healthy + broken +
   missing shapes).
3. `backend_api_service_docker.sh`: `reinit` (a confirmation echo +
   `down -v` + `up -d --wait`), `db` (`docker exec -it ledgersg_db
   psql -U ledgersg -d "${2:-ledgersg_dev}"`), `SMOKE_EMAIL`/
   `SMOKE_PASSWORD` env reads with the current defaults; the help table
   grows the two subcommands; the header bumps to 2.1.0.
4. `docker-initdb/02-test-db.sh`: the schema-file existence guard
   (`[ -f /docker-entrypoint-initdb.d/01-schema.sql ]` with a clear
   error + `exit 1`) and progress echoes.
5. The P93 gate's `CONTAINED_SERVICES` gains `"beat"` (the
   living-contract line with the P94 comment).

**GREEN:** the P94 gate 5/5 AND the P93 gate 5/5 (192 + 5 = 197 in the
security tree).

### T2 — the corpus manifest moves (the P84 doctrine at a suite-count change)

Backend 1418 → 1418 + 5 (the new P94 gate) = **1423**, badge 2326 →
**2328**. `scripts/status_manifest.json` + the six pinned surfaces move
in the same commit.

### T3 — the docs batch (the serving pair made navigable, then the standing surfaces)

1. **README.md** — the Docker section's service table gains the beat
   row (worker + beat, the DatabaseScheduler note); the script
   walkthrough gains `reinit`/`db`; the P94 milestone row; the corpus
   surfaces (T2).
2. **AGENTS.md** — the P94 status block (the top-insertion convention).
3. **CLAUDE.md** — the governing header (2.92.0): the P93 status
   demoted, the P94 status block (worker + beat, the anchors, the
   restart policies, reinit/db).
4. **docs/DEPLOYMENT.md** — the Docker-route block updated (five
   services, the reinit/db subcommands, the smoke env-credential
   override note) + §16's P94 revision entry.
5. **API_CLI_Usage_Guide.md** — the 3.28.0 header + the P94 addendum:
   NO API-surface change (the honest statement; the container path
   serves the same endpoints; the smoke credentials are now
   env-overridable for seeded substrates).
6. **Both posters** — the counts surfaces move with the manifest
   (1423/2328/94) + the sprint-note line.
7. **The sandbox runbook** — §8's readiness numbers (post-P94: 1423).
8. **worklog.md** — the P94 entry (the head insertion).
9. **docs/session_208.md** — the sprint's own log (session_207 is the
   prior transcript already in the tree — the two-file convention).
10. **`.env.example`** — the sweep re-verification (zero drift
    expected; SMOKE_EMAIL/SMOKE_PASSWORD are ORCHESTRATOR-side
    environment overrides, NOT code-read variables — the compose/env
    template is untouched; the honest note lands in the report).

### T4 — the screenshots (session 208 → 768-775)

The canonical pair: `node scripts/capture-screenshots-session.js 208` +
`python3 scripts/verify-screenshots-session.py 208` — the 8 standing
surfaces, numbered 768-775 (the formula: 640 + (session−192)×8). The
substrate compactor runs FIRST, and NO suite runs overlap the capture.

### T5 — the final gates (the standing matrix, all POST-change)

pytest ×2 (1423) · vitest 845/845 (unchanged) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide · mypy 596/823 (the ratchet holds) · e2e:full 63/63
(unchanged) · mobile-nav 17/17 + translate (the THIRTY-FIRST
consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4
· the P94 stack gate 5/5 · the P93 stack gate 5/5 (the living contract)
· the brief gate 4/4 · the schema-doc gate 4/4 · the runbook truth
gate 5/5 · the p83 probe 9/9 · the env sweep zero-drift · npm audit 0 +
pip-audit 0 · the screenshots pixel-verified.

## 3. The validation of this plan against the codebase (performed before execution)

- Finding 1 verified: `config/settings/base.py:295` names the
  DatabaseScheduler; `django-celery-beat` is pinned (the pyproject
  A-6 note); DEPLOYMENT §10/§12.1 document worker + beat; the compose
  has no beat service; the P93 gate pins the set WITHOUT beat (the
  living-contract edit is planned, not discovered mid-flight).
- Finding 2 verified: the compose's api and celery env blocks are
  line-identical (SECRET_KEY/DB_NAME/REDIS_URL at lines ~54-60 and
  ~86-92); the stack gate already validates the PARSED env — the
  anchor dedup keeps the parsed contract identical (the gate proves
  the anchor resolves).
- Finding 3 verified: `grep restart: docker-compose.yml` → zero hits.
- Finding 4 verified: the P93 script's `down` prints the down -v
  footgun as prose; no `db` subcommand; `SMOKE_LOGIN_BODY` hardcodes
  the credentials; the P93 gate's subcommand check (up/down/restart/
  status/logs/health/smoke/help) stays green through the addition.
- The RED preconditions verified: `docker-initdb/02-test-db.sh` has no
  `-f` guard; the health check has no BEAT_CONTAINER; the script has
  no reinit/db and no SMOKE_EMAIL.
- The baseline reproduced BEFORE any change (this session, the
  surviving stack): ruff 0 tree-wide · mypy 596/823 · tsc 0 · eslint
  0/0 · mobile-nav 17/17 · the env sweep zero-drift · the p83 probe
  9/9 · pytest/vitest in-flight at plan time (1418/845 expected — no
  byte moved since P93's green) · e2e:full pending (63/63 expected;
  re-proven POST-change per the standing convention).

## 4. The open decisions (resolved here, per the sprint's standing authority)

1. **Beat joins as a FIFTH service** (not a profile/optional extra):
   the DatabaseScheduler is pinned in the settings and the serving
   pair is the documented deployment shape (§10) — a "fully contained"
   environment without the scheduler is half-configured. The P93
   gate's service-set constant moves with the truth (the
   living-contract convention).
2. **The env deduplication uses YAML anchors, not env_file**: the env
   stays IN the compose (self-contained, one file — the P93 doctrine)
   while the single-definition rule is enforced; an env_file would
   split the truth across two files and break the gate's parsed-env
   assertions' simplicity.
3. **`restart: unless-stopped`, not `always`**: the dev/cloud stack
   must survive crashes and host reboots but RESPECT a deliberate
   `down` (the operator's stop must stick) — `unless-stopped` is the
   contract that means both.
4. **The smoke credentials become env-overridable with the current
   defaults** (not removed): the default remains the documented demo
   substrate; the override supports a seeded container substrate
   without editing the script. The credentials stay DEV-seeded
   (non-secret) — no `.env.example` change (they are orchestrator
   runtime overrides, not code-read variables).
5. **No Docker build happens in this sandbox** (no daemon — the P93
   precedent): the gate, bash -n, and the self-test are the
   verification; the live build-and-boot proof is registered for the
   next Docker-equipped host, and every doc that names the path
   carries the honest static-validation statement.
