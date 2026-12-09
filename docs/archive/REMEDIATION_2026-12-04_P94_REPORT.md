# LedgerSG Remediation Report P94: The Contained Backend Stack, Completed — the Celery Serving Pair (Worker + Beat), the Env Anchor, the Restart Policies, and the Orchestrator's Agent Ergonomics (reinit + db + Env-Driven Smoke Credentials)

**Date:** 2026-12-04 (session 207/208)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P94.md` (validated against the codebase before execution — the four P93 surfaces re-audited, the RED preconditions verified, TDD RED-first)
**Prior:** the P93 report (`docs/REMEDIATION_2026-12-04_P93_REPORT.md`, executed at `79b3e25b`, pushed; `session_207.md` added the P93 transcript)

## 0. The environment (the SURVIVING-STACK re-entry)

The whole stack came back up intact — PG 17, Redis, both dev servers,
both databases at the full P93 state. `git pull` brought
`session_207.md` (the user-committed P93 transcript) and the sprint
began at the P93 HEAD.

**The baseline (reproduced BEFORE any change):** pytest **1418P/0F/0S
×2** (87.89s + the run-2) · vitest **845/845 (101 files)** · tsc **0** ·
eslint **0/0** · ruff **0 tree-wide** · mypy **596/823 OK** (the ratchet
holds) · the p83 probe **9/9** · the env sweep **zero drift** ·
mobile-nav **17/17** — no live product defect.

**The sandbox constraint:** NO Docker daemon — the P11/P93 honesty
continues: the verification is the standing static/stack gate, `bash
-n`, and the health check's `--self-test`; the live build-and-boot
proof stays registered for a daemon-equipped host.

## 1. T1 — the P94 gate + the four improvements (RED-first, the headline) — GREEN

**The finding (the four P93 surfaces re-audited):** the contained stack
was half-configured —

1. **The compose shipped HALF the documented celery serving pair**: the
   worker only, while `CELERY_BEAT_SCHEDULER` pins the DatabaseScheduler
   (`config/settings/base.py:295`), `django-celery-beat` is a pinned
   dependency, and DEPLOYMENT §10 documents worker + beat as the
   deployment shape. Any periodic/queued task would never fire inside
   the container path.
2. **The api/celery env blocks were line-identical duplicates** (the
   same 8 variables ×2 — and a third copy would have arrived with
   beat): the P11-era drift class (a fix applied to one copy, missed in
   the other) one edit away.
3. **No restart policy on any service**: a container crash or a host
   reboot left the "seamless cloud deployment" down until an operator
   intervened.
4. **The orchestrator taught three workflows it could not command**: the
   down -v re-provision footgun (printed as prose by `down`), the
   psql-into-the-container path (taught by README/DEPLOYMENT), and
   hardcoded smoke credentials (`SMOKE_LOGIN_BODY` literal).

**The RED:** the new standing gate
`tests/security/test_docker_backend_stack_p94.py` (5 tests): **5/5
failed** on the current tree.

**The fixes:**

1. **`docker-compose.yml`**: the **beat** service (`celery -A config
   beat -l info` — the DatabaseScheduler inherited, never overridden;
   the gate FORBIDS a `--scheduler` override; depends_on db healthy;
   the same bind mount) + the **`x-backend-env`** YAML anchor (the env
   defined ONCE; the api/celery/beat blocks carry `<<: *backend-env`) +
   **`restart: unless-stopped`** on all five services.
2. **`tests/check_docker_health.py`**: `ledgersg_beat` joins the sweep
   (5 containers + the API HTTP check; the daemonless skip shape covers
   5 services; the self-test fixtures gain the beat container —
   **self-test PASS** verified live).
3. **`backend_api_service_docker.sh` v2.1.0**: **`reinit`** (a warning
   header + `down -v` + `up -d --wait` — the footgun made deliberate),
   **`db [database]`** (`docker exec -it ledgersg_db psql -U ledgersg
   -d "$database"`, default ledgersg_dev), **`SMOKE_EMAIL`/
   `SMOKE_PASSWORD`** env reads with the canonical defaults (the
   hardcoded body literal gone — the smoke body is built from the
   overrides); the help table grows both subcommands.
4. **`docker-initdb/02-test-db.sh`**: the schema-file **guard** (`[ !
   -f "$SCHEMA_FILE" ]` → a clear error + exit 1 — a missing mount
   fails fast instead of a cryptic psql error) + the progress echoes
   (the both-database landing visible in `docker compose logs db`).
5. **The P93 gate's living contract**: `CONTAINED_SERVICES` gains
   `"beat"` (the one-line truth move, the corpus-gate convention); the
   version assertion generalizes to the v2.x provenance pattern (the
   2.1.0 bump no longer trips it).

**The GREEN:** the P94 gate **5/5** AND the P93 gate **5/5** (197 in
the security tree). Live behavior verified: `--self-test` PASS
(five-service), daemonless `health` exit 2, `help` renders v2.1.0 with
the new commands. Three gate-side iterations on the way (the `[ ! -f`
needle, the version pattern, the ruff import/E501/F541 fixes on the new
files) — each fixed and re-proven.

## 2. T2 — the corpus manifest moves — DONE (and the doctrine proven live)

Backend **1418 → 1423** (the P94 gate's 5 tests), badge **2326 →
2331**. **The plan's 2328 figure was an arithmetic slip** (1423 + 845 +
63 = 2331, not 2328) — the manifest's own `badge_total` computation is
authoritative, and the corpus gate caught every surface that carried
the slip (the README badge/Backend-row/expected-comment, the PAD row —
plus the README Test-Suites intro line the first pass missed). The
P84 doctrine worked exactly as designed: a surface can no longer
disagree with the manifest. The six pinned surfaces + the generator
re-proven (`status_block.py` prints 1423/2331).

## 3. T3 — the docs batch — DONE

DEPLOYMENT's Docker-route block updated (five services incl. the
serving pair, the reinit/db rows, the smoke env-credential note, the
anchor + restart-policy notes) + §16's P94 revision entry; the
runbook's §8 post-P94 numbers; CLAUDE 2.92.0 (the P94 status + the
arithmetic-slip note); the AGENTS.md P94 status block; README's Docker
section (the five-service walkthrough, reinit/db, the anchor/restart
note) + the P94 milestone row; the API guide 3.28.0 + the P94 addendum
(the honest statement: NO API-surface change; the serving pair runs;
reinit/db; env-overridable smoke credentials); both posters
(1423/2331/94 + the P94 lines); worklog's P94 entry;
`docs/session_208.md`; the `.env.example` sweep re-verification —
**zero drift** (`SMOKE_EMAIL`/`SMOKE_PASSWORD` are orchestrator-side
runtime overrides, NOT code-read variables — the compose/env template
is untouched).

## 4. T4 — the screenshots — DONE

The substrate compactor ran FIRST, then the canonical pair:
`node scripts/capture-screenshots-session.js 208` + `python3
scripts/verify-screenshots-session.py 208` — **8 screenshots (768-775)
pixel-verified** (DOM truths + pixel stats on every capture). No suite
overlapped the capture window.

## 5. The standing register (re-verified honest, the ninth sweep)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  Re-run: every `audit.event_log` reference is an `.emit` writer, a
  model definition, or a comment; no endpoint reads the audit log.
  **Registered, deliberately not built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. Untouched.
- **The live Docker build-and-boot proof: registered** — the P94
  improvements are statically verified (the standing gates + bash -n +
  the self-test); the next Docker-equipped host picks up the
  build-and-boot proof of the FIVE-service stack.
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the THIRTY-FIRST
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** + the
  translate probe **PASS** sequential + the e2e mobile-nav specs green
  in both runs.

## 6. The gate (all POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest (POST-change ×2) | **1423P/0F/0S ×2** (1418 + the P94 gate's 5) |
| vitest | **845/845 (101 files)** (unchanged) |
| e2e:full | **63/63** (POST-change re-proven) |
| tsc | **0 errors** |
| eslint | **0 errors / 0 warnings** |
| ruff | **0 tree-wide** (the new gate's import/E501/F541 finds fixed in-sprint) |
| mypy | **596/823** (the ratchet holds) |
| mobile-nav | **17/17** + translate re-proven POST-change — the THIRTY-FIRST consecutive sprint, **no TailwindCSS v4 bug** |
| P94 stack-truth | **5/5** (RED 5/5 proven first) |
| P93 stack-truth | **5/5** (the living-contract constant) |
| corpus-truth | **4/4** — the manifest moved with the surfaces (1423 · 845 · 63 = 15+48 · badge 2331) |
| brief-truth | **4/4** · schema-doc-truth **4/4** · runbook truth **5/5** |
| p83 probe | **9/9 PASS** |
| env sweep | **zero drift** (the orchestrator overrides are not code-read variables) |
| npm audit / pip-audit | **0 / 0** |
| screenshots | **8 (768-775) pixel-verified** via the canonical pair (the compactor first; no suite overlapped the capture) |
| Docker behavior (daemonless) | the health check **exit 2 SKIP** · the orchestrator `health` **exit 2** · `help` renders v2.1.0 with reinit/db · `--self-test` **PASS** (five-service) |

## 7. The P95 register

The SECURITY DEFINER read functions (still honestly unmotivated — the
ninth consecutive re-verification) + the standing F-13 remainder
(git-lfs / the archive-branch / the skills-submodule — the third-rail
class) + **the live Docker build-and-boot proof on a daemon-equipped
host** (`./backend_api_service_docker.sh up && health && smoke` against
the FIVE-service stack). Registered in AGENTS.md's P94 status block,
CLAUDE.md's header, DEPLOYMENT.md's §16 P94 entry, and the worklog.
