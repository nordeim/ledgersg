# P110 — Session 244 Final Report (pushed to main @ 425a4c5d)

## What was delivered

**P110: The Contained-Backend-Stack Reliability Batch** — executed end-to-end this session (TDD RED-first, 14 backend tests), pushed as 2 commits (`5d68eb7e` feat + `425a4c5d` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ 425a4c5 == HEAD, working tree clean, key shredded).

### The sprint's own find (reproduced live on real PG 17)
`database_schema.sql`'s P107 upgrade block ALTERed `core.pdpa_breach_log` (line 4515) BEFORE the table's CREATE (line 5016, the P104 end-of-file convention) — a FORWARD REFERENCE. The official postgres Docker entrypoint runs every initdb `.sql` through `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail` (verified against upstream docker-entrypoint.sh), so **a fresh Docker volume boot ABORTED**: exit 3 at line 4516, 30 of 35 objects loaded, the initdb chain dead (test DB never created, app-role password never set), the restart loop then skipping initdb — a silently-broken stack. Tolerant load paths (plain `psql -f`, CI) had masked it since P107. The static Docker gates never caught it (no daemon in this sandbox class).

### The fixes (schema v1.2.18, no object/policy change — 35/117)
1. **A** — the ALTER pair is `to_regclass`-guarded in a DO block (fresh loads skip with a NOTICE; existing hosts keep their ALTERs) + the **LIVE ON_ERROR_STOP fresh-boot gate** (a pytest test loading the schema into a scratch DB with the entrypoint's own contract — the class can never return).
2. **B** — `02-test-db.sh` VERIFIES the 35/117 pair on BOTH databases (fail-closed first boot); `03-app-role.sh` touches the init completion marker.
3. **C** — the compose `db` healthcheck gates on the marker AND `pg_isready` (the initdb temp-server socket race closed).
4. **D** — `check_docker_health.py`'s database pair is env-driven (`POSTGRES_TEST_DB`, 02-test-db.sh parity + self-test case).
5. **E** — orchestrator v2.6.0: TTY-AGNOSTIC exec (`db`/`manage`/`shell` work without a TTY — the AI-agent contract), `query [-d DB] 'SQL'` one-shot, `update` (ff-only pull + rebuild + wait + drift report), extended `version` probe (policy count + schema marker), `test` mints `.docker.env` first.
6. **F** — the standing p110 gate + 4 in-step pin updates + corpus manifest (1846→1860, badge 2847→2861) + the six status surfaces.

### The verification matrix (all green)
backend **1860 ×2** (43.61s/43.95s) · vitest **920/920** · tsc 0 · eslint 0 errors (1 pre-existing warning) · ruff 0 · mypy 680/823 · **e2e:full 81/81** (4.8m) · **mobile-nav 17/17 — the FIFTIETH consecutive verdict: NO TailwindCSS v4 bug** · rls_smoke 13/13 · corpus 4/4 · Docker static gates 53/53 · env sweep zero drift · screenshots **1056-1063 pixel-verified**.

### The docs batch
The P110 plan (`docs/REMEDIATION_PLAN_2026-12-07_P110.md`, the standing naming convention); README/AGENTS/CLAUDE status heads + Docker alternative-method sections; DEPLOYMENT.md revision preamble + §13 ladder row v1.2.17→v1.2.18 + the fail-closed/TTY/query/update teachings; API guide **3.44.0** + the P110 addendum (deployment-surface only — no API contract change); both posters (ds1: P110 history line + 1860 stat; qw4: 2861/P110 counter + 110 sprints + terminal count); the sandbox skill's §8 numbers + 2 new §9 rows; the root `.env.example` P110 re-verification entry (zero drift, re-swept live).

### Honest limitation
No Docker daemon exists in this sandbox — the container-path claims are verified by the LIVE PG-level ON_ERROR_STOP reproduction (the entrypoint's own contract), the static gate family, and `bash -n` on every edited script. The full `up && seed && smoke` on a fresh volume stays registered for a daemon-equipped host (the standing forward-register item).

### Prior environment work this session (before the sprint)
Full-wipe rebuild: PG 17 via `docs/setup_pg_z.sh`, both DBs at v1.2.17 (35/117), Redis 7.2.5 from source, venv + npm + chromium-1208, the demo substrate, both dev servers; baselines reproduced exactly (1846 ×2 · vitest 920) BEFORE any change; both 2026-12-06 audit reports re-validated finding-by-finding against the P109 code (P106-P109 fixes verified present; the remaining open register — PINT-SG official artefacts, F7/F8/IGDS, broad excepts, hermetic posture, query budget, doc archival — carried forward unchanged).

Key repo artifacts: docs/REMEDIATION_PLAN_2026-12-07_P110.md · docs/session_244.md · worklog.md (the P110 entry) · docs/screenshots/1056-1063_session244.png · apps/backend/tests/security/test_docker_backend_stack_p110.py
