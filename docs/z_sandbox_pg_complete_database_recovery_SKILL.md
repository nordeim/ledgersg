---
name: z-sandbox-pg-complete-database-recovery
description: One-command disaster recovery for the z_sandbox Docker mirror — restores BOTH PostgreSQL databases (ledgersg_dev + test_ledgersg_dev) from the latest pg_dumpall snapshot (/backup/z_sandbox_pg_dumpall_latest.sql inside the db container), re-attaches the pytest-residue FK constraints as NOT VALID, restarts the db + api containers, re-applies the R1 loopback forwarder, and runs the full external-URL sanity pass (health, web root, demo login) ending in a step-by-step status report. Use after a UAT round to reset the substrate, after data corruption or a bad migration, or read-only (--sanity-only) to check the mirror's health through the tunnel.
read_when:
  - Recovering the z_sandbox mirror's databases from the latest pg_dumpall snapshot
  - Resetting the UAT substrate to the last snapshot between acceptance-testing rounds
  - The mirror is up but data is corrupt, half-migrated, or wrong
  - Verifying the mirror's health after a Docker daemon restart or prune
  - Diagnosing FK validation failures during a pg_dumpall replay (the pytest-residue class)
  - Re-applying the R1 loopback forwarder after any api container stop/restart
allowed-tools: Bash(python3 docs/z_sandbox_pg_complete_database_recovery.py:*), Bash(sudo docker exec:*), Bash(sudo docker ps:*), Bash(sudo docker start:*), Bash(sudo docker stop:*), Bash(sudo docker restart:*), Bash(sudo docker logs:*), Bash(sudo docker cp:*), Bash(curl:*), Bash(grep:*), Bash(tail:*)
---

# z_sandbox PG Complete Database Recovery (the disaster recovery automation script)

The automation wraps `docs/z_sandbox_pg_complete_database_recovery.py` — a
single stdlib-only Python script that performs the full restore drill the
2026-12-26 round validated live (18/18 steps green, ~1.2 minutes): drop both
databases → replay the latest snapshot → re-attach the residue FKs → restart
containers → re-apply the forwarder → verify census/FKs/demo user → sanity
the external URLs → print the status report. It is grounded in
`docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` §18
(daemon-restart recovery) and §19 (the pg_dumpall protocol) plus the
in-container `/backup/RESTORE_RUNBOOK.md`.

## 0. The contract (what the script assumes)

1. **The snapshot is at `/backup/z_sandbox_pg_dumpall_latest.sql` inside the
   `z_sandbox_db` container** — the stable name the per-UAT-round convention
   copies over (`pg_dumpall` → timestamped file → `cp` over `latest.sql`).
   The preflight SNIFFS it (presence, ≥0.5 MB, exactly 2 `CREATE DATABASE`
   markers) and records its md5; **a failed sniff aborts before anything is
   dropped.**
2. Container names `z_sandbox_db` / `z_sandbox_api`, database names
   `ledgersg_dev` / `test_ledgersg_dev`, the demo user
   `demo@ledgersg.sg / demo1234pass`, and the external URLs
   (`https://ledgersg-api.jesspete.shop` + `https://ledgersg.jesspete.shop`)
   are the defaults — every one is env-overridable (§4).
3. Docker CLI access — plain `docker` is tried first, then `sudo docker`.

## 1. Usage

```bash
# full recovery (interactive — asks you to type RESTORE before dropping):
python3 docs/z_sandbox_pg_complete_database_recovery.py

# full recovery, non-interactive (automation / runbooks):
python3 docs/z_sandbox_pg_complete_database_recovery.py --yes

# read-only health check — container status + external sanity, NO restore:
python3 docs/z_sandbox_pg_complete_database_recovery.py --sanity-only
```

Exit code 0 = all steps green; 1 = at least one step failed (inspect the
report table). The restore log lands at `/tmp/z_sandbox_restore_log.txt`.

## 2. What the script does, phase by phase

| Phase | Steps | What happens |
|-------|-------|--------------|
| 1. Preflight | docker access → container health → dump present → dump markers | Non-destructive; **aborts before touching anything** if the snapshot fails the sniff |
| 2. Restore | stop api → drop both DBs → replay snapshot | The 4 `CREATE ROLE ... already exists` errors are harmless; unexpected errors FAIL the step |
| 3. FK re-attach | parse the replay log → re-add each failed constraint `NOT VALID` | The pytest-residue lesson (§3 below) |
| 4. Process recovery | restart db (checkpoint proof) → start api → re-apply the R1 loopback forwarder | The forwarder is a `docker exec -d` daemon — it dies with ANY api stop/restart and is re-applied automatically |
| 5. DB verification | census 48 objects/158 policies on BOTH DBs → FK counts vs the dump's own expectations (133/135 at v1.2.101) → demo user row | Hard gates — a mismatch aborts with FAIL |
| 6. External sanity | API health 200 → web root 307→/dashboard → demo login 200 + `refresh_token` + `session_hint Domain=.jesspete.shop` | Through the Cloudflare tunnel; a login 429 (rate limit) is reported as a pass-with-warning |
| 7. Status report | the step table + verdict + md5 provenance + elapsed | The final output |

## 3. The pytest-residue FK lesson (why `NOT VALID` exists in the script)

The **dev** database replays fully clean. The **test** database carries
pytest residue that violates its own FK constraints — pytest sessions
manipulate data under `session_replication_role = replica`, which suspends
RI enforcement while the catalog keeps the constraints flagged valid. The
snapshot faithfully captures that in-vivo state, so the replay's post-data
`ALTER TABLE ... ADD CONSTRAINT` validation fails for the residue-referencing
constraints (18 of 135 on the 2026-12-26 snapshot) with
`Key (org_id)=(…) is not present in table "organisation"`. **The data loads
100% in every case** — the script parses the replay log, maps each failed
statement to its database section in the dump, and re-adds it `NOT VALID`,
which reproduces the original semantics exactly (RI active for new rows,
residue unchecked). Live-tested dead ends: `session_replication_role =
replica` does NOT skip `ADD CONSTRAINT` validation — `NOT VALID` is the only
faithful re-attach.

## 4. Environment overrides

| Variable | Default | Purpose |
|----------|---------|---------|
| `Z_SANDBOX_DUMP_PATH` | `/backup/z_sandbox_pg_dumpall_latest.sql` | The snapshot (inside the db container) |
| `Z_SANDBOX_DEV_DB` / `Z_SANDBOX_TEST_DB` | `ledgersg_dev` / `test_ledgersg_dev` | The databases restored |
| `Z_SANDBOX_RECOVERY_API_URL` / `Z_SANDBOX_RECOVERY_WEB_URL` | the jesspete.shop pair | The external sanity URLs |
| `Z_SANDBOX_RECOVERY_HINT_DOMAIN` | `.jesspete.shop` | The `session_hint` cookie domain the sanity asserts |
| `Z_SANDBOX_DEMO_EMAIL` / `Z_SANDBOX_DEMO_PASSWORD` | `demo@ledgersg.sg` / `demo1234pass` | The login probe credentials |
| `Z_SANDBOX_REDIS_PASSWORD` | `ledgersg_redis_dev_password` | The forwarder's AUTH injection |
| `Z_SANDBOX_EXPECTED_OBJECTS` / `Z_SANDBOX_EXPECTED_POLICIES` | `48` / `158` | The census gate (bump when the schema rung changes the census) |

## 5. Operational conventions (the standing rules)

- **Take a snapshot after every UAT round** and `cp` it over `latest.sql`;
  keep the two latest timestamped files (the retention rule).
- **Never replay into populated databases without dropping first** — the
  script always drops; the manual trap is documented in the in-container
  `RESTORE_RUNBOOK.md`.
- **`--sanity-only` is the post-incident read-only check** — after a daemon
  restart, a `docker system prune -f`, or any suspicious behavior, it
  verifies containers + the whole external path without touching data.
- **The R1 forwarder is the only repair that dies on restarts** — the script
  re-applies it; after ANY manual api stop/restart, re-apply the §8a R1
  one-liner before any pytest run (serving is unaffected without it).
- `/backup` lives in the db container's writable layer — it survives daemon
  restarts and `prune -f` but dies on container recreation; mirror
  `latest.sql` to the host (`docker cp`) for cross-recreate insurance.
- Cloudflare 403s the `Python-urllib` User-Agent (live-tested) — the script
  sends a curl UA; keep that in mind for any new HTTP probing tooling.

## 6. Related surfaces

- `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` — §18
  (daemon-restart recovery) and §19 (the pg_dumpall protocol + this lesson)
- `/backup/RESTORE_RUNBOOK.md` (inside `z_sandbox_db`) — the at-restore-site
  runbook with the same FK procedure in shell form
- The 2026-12-26 live drill — the full restore executed and verified
  end-to-end: census 48/158 both DBs, FKs 133/135, 122-table reconciliation
  zero mismatches, demo login green, reload-stays-authenticated green
