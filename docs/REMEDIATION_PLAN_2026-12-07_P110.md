# Remediation Plan — P110: the contained-backend-stack reliability batch

> **Date:** 2026-12-07 · **Sprint:** P110 · **Session:** 244
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P109-remediated**
> codebase BEFORE this plan was written (HEAD `4dd7894a`; the P109
> seams spot-verified live this session: the serializer's
> `apportionment` block, the `timezone.localdate()` issue-date default,
> the TX-RE system seed, the residual-aware GL invariant — all green
> through the full matrix below).
>
> **Baseline reproduced before any change:** backend **1846 passed ×2**
> (45.19s / 59.68s) · vitest **920/920 (113 files)** (151.74s) · tsc 0 ·
> eslint 0 errors (1 pre-existing warning at HEAD) · e2e:full **81/81**
> (5.3m, zero flakes) · mobile-nav **17/17 — the 50th consecutive
> verdict: NO TailwindCSS v4 bug** · rls_smoke **13/13** as
> `ledgersg_app` · the corpus gate 4/4 · the Docker static gates 35/35 ·
> ruff 0 tree-wide · mypy ratchet 680/823 · the env sweep zero drift.
> The stack live (PG 17 rootless :5432, both DBs at **v1.2.17**, 35
> objects / 117 policies probed; Redis :6379 PONG; backend :8000 login
> 200; web :3000 307).

## 0. The validation ledger (every finding re-checked against the P109 code)

### The audits' register, re-validated this session

| Code | Claim | Verdict (against the P109 code) |
|---|---|---|
| R1 H-01/H-02/M-01/M-05/M-07 + R2 H-01..H-06 | the P106/P107/P108 batches | **FIXED** — re-verified in code + the green baseline (the claimability split, the SGUEN identity, the breach clock, the REVIEWED gate, the tax-point basis) |
| R1 M-02/M-03/M-04 + R2 M-05 | apportionment / TX-E / time-of-supply / date-line | **FIXED (P108/P109)** — the apportionment block, the TX-RE seed, the COALESCE basis, `timezone.localdate()`, the no-bare-today gate all re-verified |
| R1 M-06/M-08 + R2 M-01/M-06/M-07 + R1 L-06 + R2 L-02 | PINT-SG official artefacts / F7-F8-IGDS / broad excepts (53 sites now) / doc corpus / hermetic suite / query budget | OPEN — registered forward (unchanged) |
| R2 L-01 (.env.example) + R1 L-01/L-02/L-04 | the env template / CSP caps / 204 body / compose bind | **FIXED (P106 + the sweep)** — zero drift re-proven this session |

### THIS sprint's own find — the fresh-volume contained-stack defect (executed, reproduced)

**The contained backend stack cannot boot on a fresh volume.** The
schema file's P107 upgrade block ALTERs `core.pdpa_breach_log`
(`database_schema.sql:4515/4518`) **before** the table's own
`CREATE TABLE IF NOT EXISTS` (`:5016` — the P104 end-of-file entity
convention: the late sections create their tables after the §12/§15
core). The two `ALTER TABLE` statements error on every fresh load.
The session-242 recount verified the two errors "PRE-EXISTING at HEAD
via a git-stash reload" — but only on the **tolerant** load path
(plain `psql -f`, no `ON_ERROR_STOP`). The **Docker initdb path is
NOT tolerant**:

- the official `postgres:16-alpine` entrypoint runs every
  `/docker-entrypoint-initdb.d/*.sql` through
  `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail` (verified
  against the upstream `docker-entrypoint.sh` source this session);
- `docker-initdb/02-test-db.sh` loads the schema with
  `ON_ERROR_STOP=1` itself;
- **Reproduced live this session** (PG 17, scratch database):
  `psql -v ON_ERROR_STOP=1 -f database_schema.sql` **aborts at line
  4516, exit 3, with only 30 of 35 domain objects loaded** — and the
  abort cascades: `02-test-db.sh` never runs (`test_ledgersg_dev`
  never created), `03-app-role.sh` never runs (the serving password
  never set), the entrypoint dies, the restart policy re-boots a
  `PG_VERSION`-carrying volume that now SKIPS initdb entirely — a
  silently-broken 30-object `ledgersg_dev` behind a "healthy"
  `pg_isready`.
- The P93–P106 static gates never caught it because no Docker daemon
  exists in this sandbox class — exactly the blind spot the audits'
  "live Docker build proof" forward-register item names.

**Impact:** `up && seed && smoke` — the documented turnkey AI-agent
path — fails on every fresh cloud host. Severity: **Critical for the
container path** (the user's own sprint mandate: "a seamless
containerized cloud deployment").

### The companion finds (the same contained-stack read, this session)

| # | Finding | Evidence |
|---|---|---|
| C-1 | `backend_api_service_docker.sh`'s `db`/`manage`/`shell` use `docker exec -it` — a **non-TTY AI agent gets "the input device is not a TTY"** and cannot use any of the three entries | `stack_db`/`stack_manage`/`stack_shell` read in full |
| C-2 | `stack_test` greps `.docker.env` **before** `ensure_docker_env` ever minted it (a fresh host that runs `test` first fails with a confusing "could not read" instead of minting) | `stack_test` vs `compose_cmd` |
| C-3 | The `db` compose healthcheck is bare `pg_isready` — during first-boot initdb the entrypoint's **temp server answers on the socket**, so `up --wait` can mark db healthy mid-init (the api then crash-loops against the socket-only temp server until init finishes) | upstream entrypoint: the temp server runs `-c listen_addresses=''` — socket-only; `pg_isready` defaults to the socket |
| C-4 | `check_docker_health.py` hardcodes `BOTH_DATABASES = ("ledgersg_dev", "test_ledgersg_dev")` while `02-test-db.sh` honours `POSTGRES_TEST_DB` — a renamed test DB makes the health check probe a **nonexistent database** (false-unhealthy) or miss the real one | both files read in full |
| C-5 | No command answers "is the schema the file's version?" live — `version` compares object COUNTS only (a same-count-older-schema volume passes) | `stack_version` |

## 1. The work items (TDD, RED-first)

### P110-A — the schema fresh-boot ordering fix (schema v1.2.18)

- **A1 —** the two P107 `ALTER TABLE core.pdpa_breach_log` statements
  move inside a `DO` block guarded by
  `to_regclass('core.pdpa_breach_log') IS NOT NULL`: a fresh load
  (the table not yet created — its CREATE at `:5016` carries the pair
  inline) SKIPS with a NOTICE; an existing host re-running the block
  still gets its ALTERs. **The end-state is UNCHANGED — 35 domain
  objects / 117 policies**; the header moves to **v1.2.18** + the
  changelog row (the every-schema-file-change-ships-a-version
  convention).
- **A2 — the live fresh-boot gate** (the sprint's keystone test,
  runnable on every PG-bearing host INCLUDING this daemonless
  sandbox): a pytest gate creates a scratch database, loads
  `database_schema.sql` with **`ON_ERROR_STOP=1`** (the Docker
  entrypoint's own contract), asserts **exit 0**, asserts the
  35/117 counts, and drops the scratch database. RED today (the
  reproduced abort); GREEN after A1 — and it stays green against
  every future schema edit that reintroduces the forward-reference
  class.
- **A3 —** the in-step version-pin updates (the P103 header pin →
  v1.2.18) + the DEPLOYMENT §13 ladder row + the §4 verification
  block re-check (35/117 unchanged).

### P110-B — the initdb chain, fail-closed (02-test-db.sh + 03-app-role.sh)

- **B1 —** `02-test-db.sh` gains the **count verification**: after the
  schema load into `${TEST_DB}`, the domain-object and policy counts
  are probed and compared to the expected pair (35/117, derived from
  the health check's own constants contract); a mismatch **fails the
  boot** (`ON_ERROR_STOP` semantics: the container dies loudly at
  first-boot, never silently serving a partial schema). The echo
  gains the DEV database's counts too (both databases verified in the
  boot log).
- **B2 —** `03-app-role.sh` (the LAST init script) touches the
  completion marker `/var/lib/postgresql/data/.ledgersg-init-complete`
  — the sentinel C-3's healthcheck waits for.

### P110-C — the compose first-boot health race (docker-compose.yml)

- **C1 —** the `db` healthcheck becomes `pg_isready` **AND** the
  marker file: during the initdb temp-server phase the socket answers
  but the marker does not exist → db stays `starting` until the whole
  init chain (schema → test DB → app role → marker) has landed. The
  api/celery/beat `depends_on: service_healthy` gates now mean what
  they say; the restart-loop noise on first boot is gone.

### P110-D — the health check parity (check_docker_health.py)

- **D1 —** `BOTH_DATABASES` becomes env-driven (`POSTGRES_TEST_DB`
  with the `test_ledgersg_dev` default — the same variable
  `02-test-db.sh` reads; parity by construction).
- **D2 —** the `--self-test` fake-walk gains the renamed-test-DB case
  (the C-4 regression pin).

### P110-E — the orchestrator's agent-ergonomics completion (backend_api_service_docker.sh v2.6.0)

- **E1 — TTY-agnostic exec** (C-1): `db`, `manage` and `shell` detect
  a TTY (`[ -t 0 ]`) and pass `-it` only when one exists — a
  non-interactive agent gets clean piped stdio (the documented
  "agents interact with the stack" contract made real).
- **E2 — the `query` one-shot** (C-5's companion): `query [-d DB]
  "SQL"` runs a single psql statement inside `ledgersg_db` and prints
  the rows — the agent's zero-ceremony probe path (no TTY, no
  interactive session).
- **E3 — the `version` live-schema probe** (C-5): the live object
  count gains the **policy count** AND the **version marker probe**
  (the `gst.return.apportionment_rate` column — the v1.2.17+ marker;
  a same-count-older volume is now named).
- **E4 — the `update` entry**: `git pull` (ff-only, guarded) +
  `compose build` + `up -d --wait` + the version drift report — the
  cloud agent's one-command upgrade path, volumes KEPT (the §13
  ladder link printed when the live schema predates the file).
- **E5 —** `stack_test` mints `.docker.env` first (C-2:
  `ensure_docker_env` before the grep).
- **E6 —** the help text teaches the new entries; the version banner
  moves to 2.6.0.

### P110-F — the standing gate + the in-step pin updates

- **F1 —** `tests/security/test_docker_backend_stack_p110.py` (~12
  tests, RED-first): the schema's forward-reference guard (A1 — the
  P107 block parses as a guarded DO block, no bare
  `ALTER TABLE core.pdpa_breach_log` outside it), the 02-test-db
  count verification + the both-database echo, the marker touch in
  03, the compose marker healthcheck, the health check's env-driven
  pair + the self-test case, the orchestrator's TTY detection +
  `query`/`update` entries + the version probes + the
  ensure-before-grep.
- **F2 —** the in-step updates to the living gates whose pins this
  sprint moves: p93 (the compose service contract — the healthcheck
  line), p98 (the initdb/test-db contract), p104 (the orchestrator
  entries), p106 (the loopback/cloud pins — unchanged content, verify).
- **F3 —** the corpus manifest + the six status surfaces move
  together (backend 1846 → 1846+N; badge 2847 → 2847+N).

## 2. The verification gate (POST-change, the full table)

The A2 live gate GREEN (the ON_ERROR_STOP load exits 0, 35/117) ·
pytest full ×2 (1846+N) · vitest 920 (no web change — re-run to prove)
· tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy ratchet ≤680/823 ·
**e2e:full 81/81** · mobile-nav probe (the 51st consecutive
TailwindCSS-v4 verdict) · rls_smoke 13/13 as `ledgersg_app` · the
corpus gate 4/4 (the manifest bumped FIRST) · the schema gates
(v1.2.18 header + the changelog row + the §13 ladder row + the 35/117
counts UNCHANGED) · the Docker static gates (35+N)/… all green · the
env sweep zero drift · both live DBs re-verified at v1.2.18-parity
(the end-state unchanged — no re-load needed; the file-level gate
proves the fresh path) · the screenshots 1056-1063 pixel-verified
(the canonical session-244 set).

**The honest limitation, stated plainly:** no Docker daemon exists in
this sandbox (the P93/P11 posture). The container-path claims are
verified the strongest way available here: the **live PG-level
reproduction and fix-proof of the abort class** (A2 runs the
entrypoint's own `ON_ERROR_STOP` contract against a real PG 17), the
static gate family, and `bash -n` on every edited script. The full
`up && seed && smoke` on a fresh volume stays registered for a
daemon-equipped host (the standing forward-register item).

## 3. Registered forward (deliberately not executed)

The live Docker build-and-boot proof on a daemon-equipped host · the
PINT-SG official artefact vendoring + the live AP round-trip (R1-M-06)
· M-08 prescribed periods / F7 / F8 / IGDS · the broad-except
narrowing batch (53 sites) · L-06 hermetic posture · the PAD/doc-corpus
archival refactor · the repo-wide query budget (R2-L-02) · the
directly-exempt attribution leg + the annual true-up + the reg-33
numerator rules (the P109 residuals) · MFA · F-13.
