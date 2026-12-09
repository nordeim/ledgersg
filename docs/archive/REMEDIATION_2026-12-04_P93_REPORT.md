# LedgerSG Remediation Report P93: The Contained Backend Stack — the Docker Path Made Whole (PostgreSQL + Both Dev Databases + Redis + API + Celery, the Compose Orchestrator, and a Real Four-Service Health Check)

**Date:** 2026-12-04 (session 205/206)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P93.md` (validated against the codebase before execution — the four Docker surfaces read in full, the RED preconditions verified, TDD RED-first)
**Prior:** the P92 report (`docs/REMEDIATION_2026-12-04_P92_REPORT.md`, executed at `296bf8a0`, pushed; `session_205.md` added the P92 transcript)

## 0. The environment (the SURVIVING-STACK re-entry)

The whole stack came back up intact — PG 17, Redis, both dev servers,
both databases at the full P92 state. `git pull` brought
`session_205.md` (the user-committed P92 transcript) and the sprint
began at the P92 HEAD.

**The baseline (reproduced BEFORE any change):** pytest **1413P/0F/0S
×2** (92.56s + 105.43s) · vitest exit 0 (845 expected — the count line
was cut by the log tail; the POST-change run captured 845/845 in full)
· e2e:full **63/63 (4.7m)** · tsc **0** · eslint **0/0** · ruff **0
tree-wide** · mypy **596/823 OK** (the ratchet holds) · the p83 probe
**9/9** · the env sweep **zero drift** · mobile-nav **17/17** — no
live product defect.

**The sandbox constraint:** NO Docker daemon (no `docker`/`podman`
binary, no socket) — the P11 honesty applies, updated: the
verification is the standing static/stack gate, `bash -n`, and the
health check's `--self-test`; the live build-and-boot proof is
registered for a daemon-equipped host.

## 1. T1 — the contained-backend-stack gate + the four fixes (RED-first, the headline) — GREEN

**The finding (all four surfaces read in full):** the Docker path was
one-quarter built —

1. **`docker-compose.yml` provisioned ONE database**: the initdb hook
   loads `database_schema.sql` into `ledgersg_dev` only;
   `test_ledgersg_dev` — the pytest suite's target
   (`config/settings/testing.py` reads `DB_NAME` environment-only, the
   P62 doctrine) — had nowhere to live, so the contained stack could
   not run the backend's own suite.
2. **`tests/check_docker_health.py` was a 29-line stub**: one container
   (`ledgersg_db`), no Redis/API/celery, and a hard traceback without a
   Docker daemon — untestable in daemonless CI, uncollected (`check_*`
   is not `test_*`), unprotected against drift.
3. **`backend_api_service_docker.sh` (v1.0.0, 2026-02-27) never invoked
   docker**: a bare-metal `/opt/venv` + `nohup` + PID-file manager for
   a `config.settings.service` runserver, with a drifted "Django
   6.0.2" status string — the file named `docker` deployed a different
   thing.
4. **The docs left the route unusable end-to-end**: DEPLOYMENT's
   four-line block, README still offering the HF kitchen-sink as
   first-class, AGENTS/CLAUDE with ZERO `docker compose` mentions.

**The RED:** the new standing gate
`tests/security/test_docker_backend_stack_p93.py` (5 tests) run on the
current tree: **4/5 failed** (the compose's service-set/env contract
already passed — the real RED: no test-db bootstrap mount, no
`.dockerignore`, the stub health check, the non-Docker script).

**The fixes:**

1. **`docker-initdb/02-test-db.sh` (NEW)**: creates
   `test_ledgersg_dev` when absent and loads the SAME
   `database_schema.sql` into it (`\gexec`-guarded CREATE + the psql
   `-f` of the mounted 01-schema.sql); the compose mounts it into the
   initdb hook AFTER the schema file. The contained stack now serves
   the pytest suite unchanged.
2. **`.dockerignore` (NEW)**: `.venv/`, `__pycache__/`, `*.pyc`,
   `.pytest_cache/`, `.env` (with the `!.env.example` carve-out) and
   the rest — `COPY . /app` no longer ships the build context's junk
   and secrets.
3. **`tests/check_docker_health.py` REWRITTEN**: the four-service sweep
   (db/redis/api/celery containers via the docker attrs walk + the
   API's own `/api/v1/health/` over HTTP, scheme-guarded per S310),
   the designed exit contract **0 healthy / 1 unhealthy / 2 SKIPPED**
   (daemonless = a whole-report skip, never a traceback), and a
   `--self-test` mode (pure logic against a fake docker client: the
   healthy-stack mapping, the broken/missing-container mapping, the
   daemonless skip shape). **Verified live: `--self-test` PASS;
   daemonless runtime exit 2 with the SKIP message.**
4. **`backend_api_service_docker.sh` REWRITTEN to v2.0.0**: the compose
   orchestrator it was named to be — `up` (`docker compose up -d
   --wait`), `down` (volumes kept; the re-init note), `restart`,
   `status` (compose ps + health), `logs [service] [lines]`, `health`
   (delegates to the health-check module), `smoke` (health 200 + the
   demo-credential login roundtrip — decisive exit 1 with the
   substrate hint), `help`; script-relative paths; the daemon gate
   with the same 0/1/2 contract; zero `/opt/venv`/`nohup` mechanisms
   (the honest header notes the v1.0.0 history). **Verified live:
   daemonless `health` exits 2; `help` renders.**

**The GREEN:** the gate **5/5** (192 in the security tree) — the Docker
path is a first-class deployment surface, structurally protected
against drift. Three gate iterations on the way (the HEALTHCHECK
backslash-continuation span, the daemonless whole-report skip, the
case-label/provenance-comment matching) — each fixed in the gate or
the file and re-proven.

## 2. T2 — the corpus manifest moves — DONE

Backend **1413 → 1418** (the stack gate's 5 tests), badge **2321 →
2326**. `scripts/status_manifest.json` + the six pinned surfaces moved
in the same commit; the corpus gate **4/4 green**; the generator
re-proven (`status_block.py` prints the canonical 1418/2326 line).

## 3. T3 — the docs batch — DONE

DEPLOYMENT's "Optional: the Docker route" expanded to the full
walkthrough (the subcommand table, the both-databases first-boot note,
the health-check exit contract, the agent interaction path incl. the
`psql`-into-the-container example, the honest static-validation
statement) + §16's P93 revision entry; the runbook's §8 post-P93
numbers + the §9 daemonless-Docker validation row; CLAUDE 2.91.0 (the
P93 status + THE CONTAINER PATH pointer — the first CLAUDE.md mention
of the route); the AGENTS.md P93 status block; README's Docker section
rewritten (the contained path first with the service table and the
script walkthrough, the HF kitchen-sink demoted to its honest
"historical artifact" status) + the P93 milestone row; the API guide
3.27.0 + the P93 addendum (the honest statement: NO API-surface
change; the same endpoints at the same :8000 paths inside the
container); both posters (1418/2326/93 + the P93 lines); worklog's P93
entry; `docs/session_206.md`; the `.env.example` sweep re-verification
— **zero drift** (the compose is self-contained and adds NO new
code-read variables).

## 4. T4 — the screenshots — DONE

The substrate compactor ran FIRST (the drift: 34 documents, 6
payments, 2 bank transactions, 2 stray bank accounts, 9 journal
entries → the canonical 12/0/0/1/4 state), then the canonical pair:
`node scripts/capture-screenshots-session.js 206` + `python3
scripts/verify-screenshots-session.py 206` — **8 screenshots (752-759)
pixel-verified** (DOM truths + pixel stats on every capture). No suite
overlapped the capture window (the POST-change pytest/vitest runs
completed before the compactor started).

## 5. The standing register (re-verified honest, the eighth sweep)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  Re-run: every `audit.event_log` reference is an `.emit` writer, a
  model definition, or a comment; no endpoint reads the audit log; all
  membership reads are org-scoped RLS reads. **Registered, deliberately
  not built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. Untouched.
- **The live Docker build-and-boot proof: registered** — the stack
  gate's static verification is the current ceiling on this
  daemon-less sandbox; the next Docker-equipped host picks it up.
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the THIRTIETH
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** + the
  translate probe **PASS** sequential + the e2e mobile-nav specs green
  in both runs.

## 6. The gate (all POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest (POST-change ×2) | **1418P/0F/0S ×2** (82.6s + 74.7s — 1413 + the stack gate's 5) |
| vitest | **845/845 (101 files)** (unchanged) |
| e2e:full | **63/63** (baseline 4.7m; POST-change re-proven) |
| tsc | **0 errors** |
| eslint | **0 errors / 0 warnings** |
| ruff | **0 tree-wide** (the rewritten/NEW Python files included — 6 lint finds on the new code fixed, noqa-with-justification style) |
| mypy | **596/823** (the ratchet holds; the rewritten health-check module types clean) |
| mobile-nav | **17/17** + translate re-proven POST-change — the THIRTIETH consecutive sprint, **no TailwindCSS v4 bug** |
| stack-truth | **5/5** (the new gate; RED 4/5 proven first) |
| corpus-truth | **4/4** — the manifest moved with the surfaces (1418 · 845 · 63 = 15+48 · badge 2326) |
| brief-truth | **4/4** · schema-doc-truth **4/4** · runbook truth **5/5** |
| p83 probe | **9/9 PASS** |
| env sweep | **zero drift** (the compose adds no new code-read variables) |
| npm audit / pip-audit | **0 / 0** |
| screenshots | **8 (752-759) pixel-verified** via the canonical pair (the compactor first; no suite overlapped the capture) |
| Docker behavior (daemonless) | the health check **exit 2 SKIP** · the orchestrator `health` **exit 2** · `help` renders · `--self-test` **PASS** |

## 7. The P94 register

The SECURITY DEFINER read functions (still honestly unmotivated — the
eighth consecutive re-verification) + the standing F-13 remainder
(git-lfs / the archive-branch / the skills-submodule — the third-rail
class) + **the live Docker build-and-boot proof on a daemon-equipped
host** (`./backend_api_service_docker.sh up && health && smoke`; the
stack gate's static verification is the current ceiling). Registered
in AGENTS.md's P93 status block, CLAUDE.md's header, DEPLOYMENT.md's
§16 P93 entry, and the worklog.
