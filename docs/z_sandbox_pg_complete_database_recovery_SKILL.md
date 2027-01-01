---
name: z-sandbox-pg-complete-database-recovery
description: One-command disaster recovery for the z_sandbox Docker mirror — restores BOTH PostgreSQL databases (ledgersg_dev + test_ledgersg_dev) from the latest pg_dumpall snapshot (/backup/z_sandbox_pg_dumpall_latest.sql inside the db container), re-attaches the pytest-residue FK constraints as NOT VALID, restarts the db + api containers, re-applies the R1 loopback forwarder, and runs the full external-URL sanity pass (health, web root, demo login) ending in a step-by-step status report. Use after a UAT round to reset the substrate, after data corruption or a bad migration, or read-only (--sanity-only) to check the mirror's health through the tunnel.
read_when:
  - Recovering the z_sandbox mirror's databases from the latest pg_dumpall snapshot
  - Resetting the UAT substrate to the last snapshot between acceptance-testing rounds
  - The mirror is up but data is corrupt, half-migrated, or wrong
  - Verifying the mirror's health after a Docker daemon restart or prune
  - Diagnosing FK validation failures during a pg_dumpall replay (the pytest-residue class)
  - A restore of a snapshot whose live database has legitimately advanced past it (the advisory-parity class)
  - Re-applying the R1 loopback forwarder after any api container stop/restart
allowed-tools: Bash(python3 docs/z_sandbox_pg_complete_database_recovery.py:*), Bash(sudo docker exec:*), Bash(sudo docker ps:*), Bash(sudo docker start:*), Bash(sudo docker stop:*), Bash(sudo docker restart:*), Bash(sudo docker logs:*), Bash(sudo docker cp:*), Bash(curl:*), Bash(grep:*), Bash(tail:*)
---

# z_sandbox PG Complete Database Recovery (the disaster recovery automation script)

The automation wraps `docs/z_sandbox_pg_complete_database_recovery.py` — a
single stdlib-only Python script that performs the full fail-safe restore
drill (23 steps, ALL GREEN live on 2027-01-01, ~1.2 minutes): replay the
latest snapshot into fresh `*_restore` names → verify against the dump's
own expectations → quarantine the live pair → cut over by rename → re-attach
the residue FKs → restart containers → re-apply the forwarder → verify
census/FKs/demo user → sanity the external URLs → drop the quarantine only
after health → print the status report. **The LIVE databases are never
touched until the replacement pair has verified** (the P330 fail-safe
rewrite; the pre-P330 drop-first shape is retired). It is grounded in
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
| 1. Preflight | docker access → container health → stale-quarantine check → dump present → dump markers | Non-destructive; **aborts before touching anything** if the snapshot fails the sniff |
| 2. Restore (fail-safe) | stop api → rewrite the dump's database names to `*_restore` → drop any stale `*_restore` pair → replay into the FRESH `*_restore` names | The LIVE pair is untouched the whole phase; the 4 `CREATE ROLE ... already exists` errors are harmless; unexpected errors FAIL the step and leave the live pair intact |
| 2b. Verify + cutover | census 48/158 on BOTH restores → the org-row parity **derived from the dump itself** → quarantine the live pair (`*_quarantine_<ts>`) → rename the restores into the live names | A verify mismatch aborts with the live pair still untouched and the `*_restore` pair left for inspection |
| 3. FK re-attach | parse the replay log → re-add each failed constraint `NOT VALID` | The pytest-residue lesson (§3 below) |
| 4. Process recovery | restart db (checkpoint proof) → start api → re-apply the R1 loopback forwarder | The forwarder is a `docker exec -d` daemon — it dies with ANY api stop/restart and is re-applied automatically |
| 5. DB verification | census 48 objects/158 policies on BOTH DBs → FK counts vs the dump's own per-wave expectations → demo user row | Hard gates — a mismatch aborts with FAIL |
| 6. External sanity | API health 200 → web root 307→/dashboard → demo login 200 + `refresh_token` + `session_hint Domain=.jesspete.shop` | Through the Cloudflare tunnel; a login 429 (rate limit) is reported as a pass-with-warning |
| 7. Cutover completion + report | drop the quarantine pair ONLY after the external sanity passed → the step table + verdict + md5 provenance + elapsed | The quarantine pair is the last-write rollback insurance |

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
- **The live pair is never dropped first** — the script replays into fresh
  `*_restore` names and only cuts over after the replacement verified
  (quarantine → rename → drop-after-health). The old drop-first manual
  ritual is retired; the in-container `RESTORE_RUNBOOK.md` carries the
  fail-safe flow.
- **A live database that advanced past the snapshot is an ADVISORY, never
  an abort** — the org-parity gate derives its expectation from the dump
  itself (§7 below); a readable live count that diverges prints
  "restoring rolls the extra rows back". The pre-2027-01-01 live-parity
  gate aborted every honest late restore (observed: 18 live rows vs the
  snapshot's 2 after audit e2e journeys minted scratch orgs between the
  snapshot and the restore).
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

## 5b. Lessons and anti-patterns (the 2027-01-01 recovery round)

- **The daemon can die mid-drill — the fail-closed design earns its keep.**
  A host-OS-restart-unstable Docker daemon crashed during step 9: the
  verify aborted with the live pair untouched ("the LIVE databases are
  untouched" in every abort message is now proven, not just claimed), the
  api restart the abort issues may itself fail (run `docker start
  z_sandbox_api` once the daemon returns), and a stale `*_restore` pair
  self-heals — the replay step drops it before replaying. Just re-run.
- **Derive restore EXPECTATIONS from the dump, never from the live
  system.** The dump is the restore's own contract; the live system is a
  moving target (scratch journeys, UAT writes, anything post-snapshot).
  The FK counts already carried this doctrine; the org-row gate now does
  too. Anti-pattern: comparing a replayed snapshot against live state as
  a GATE — it converts legitimate drift into aborts.
- **Never overload a counter with a not-found sentinel.** The first-pass
  org parser initialized `expected_org = -1` as a "section not found"
  sentinel while ALSO incrementing it per counted row — the sentinel
  corrupted the count (2 rows → reported 1) and the gate failed on a
  correct restore. Pattern: a separate boolean `section_seen` flag; the
  counter stays a pure count.
- **After a daemon CRASH (not a clean restart) the containers do not
  necessarily come back** — the policy restarts them on daemon boot, but a
  crashed daemon left them `Exited` and they needed manual
  `docker start` (all four). Check `docker ps -a`, not just `docker ps`.

## 6. Related surfaces

- `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` — §18
  (daemon-restart recovery) and §19 (the pg_dumpall protocol + this lesson)
- `/backup/RESTORE_RUNBOOK.md` (inside `z_sandbox_db`) — the at-restore-site
  runbook with the same FK procedure in shell form
- The 2026-12-26 live drill — the full restore executed and verified
  end-to-end: census 48/158 both DBs, FKs 133/135, 122-table reconciliation
  zero mismatches, demo login green, reload-stays-authenticated green
- The 2027-01-01 live drill — the fail-safe 23-step quarantine/cutover
  pipeline ALL GREEN (1.2 min) on the v1.2.109 baseline, including one
  daemon-crash mid-drill abort that proved the fail-closed posture and
  self-healed on the re-run
