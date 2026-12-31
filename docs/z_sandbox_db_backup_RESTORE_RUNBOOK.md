# z_sandbox pg_dumpall — recovery runbook (the P330 fail-safe rewrite)

Current snapshot convention: `z_sandbox_pg_dumpall_latest.sql` (PG 17.x)
inside the db container's `/backup/`, schema rung per the ledger row
`core.schema_rung_history`, census 48 domain objects / 158 RLS policies
per database (the framework tables — `auth_*`, `django_*`,
`token_blacklist_*` — are excluded from the census).

Per-UAT-round convention:
  1. `pg_dumpall -U ledgersg > /backup/z_sandbox_pg_dumpall_$(date +%Y%m%d_%H%M%S).sql`
  2. copy that file over `/backup/z_sandbox_pg_dumpall_latest.sql`
  3. keep the TWO latest timestamped files; delete older ones.
  4. copy the latest file OFF the container (see "Durability" below).

## The rule this runbook exists to enforce

**Never replay the raw snapshot against the `postgres` database, and
never drop a live database before its replacement has been restored AND
verified.** A raw `pg_dumpall` carries `CREATE DATABASE ledgersg_dev`
and `\connect ledgersg_dev` under the ORIGINAL names — replaying it
against a live cluster either aborts on the existing database or (with
a `--clean` snapshot) drops it, and in both cases the `\connect` lines
then run the dump's data statements INSIDE the live databases. The
restore goes into FRESH names first; the switch is the LAST step.

## Restore — fresh names first, verify, then switch

The restore is a SCRIPT FILE, never a paste. Under `set -e` a failed
`test` EXITS the shell running it — silently (bash prints nothing for a
failed `test`) — so the pre-P333 step 0 ("set -euo pipefail for the whole
session", pasted into the interactive shell) ended the OPERATOR'S OWN
shell on the first failed assertion with the api container still stopped
(step 1 stops it) and no restart note anywhere. The script below carries
its own `set -euo pipefail`, an ERR trap that brings the api back on ANY
failing command (the `test` assertions included) before it exits, and an
EXIT trap that announces the abort.

    # 0. save the recipe below as a file and run it — never paste the
    #    recipe (or set -euo pipefail) into the interactive shell:
    $EDITOR /tmp/z_sandbox_restore.sh     # paste the recipe block, save
    bash /tmp/z_sandbox_restore.sh

On any abort the api has already been restarted by the trap
(`docker start z_sandbox_api`; confirm with `docker ps`). Before step 5
the live databases are untouched and the `*_restore` pair is intact for
inspection; from step 5 on, finish the rename by hand, then
`docker start z_sandbox_api` and re-apply the forwarder (step 6).

The recipe — `/tmp/z_sandbox_restore.sh`:

    #!/usr/bin/env bash
    # z_sandbox pg_dumpall restore — fresh names first, verify, then
    # switch (the P330 order; the P333 script-file + api-restart traps).
    # The strictness lives HERE, inside the file: a failed command — a
    # `test` assertion included — restarts the api (step 1 stopped it)
    # before the script exits non-zero, and the EXIT trap says so.
    set -euo pipefail
    trap 'docker start z_sandbox_api' ERR
    trap 'rc=$?; if [ "$rc" -ne 0 ]; then echo "RESTORE ABORTED (rc $rc) — the api restart was issued (docker start z_sandbox_api; confirm with docker ps); the live databases are untouched unless step 5 had begun; the *_restore pair is intact for inspection" >&2; fi' EXIT

    # 1. stop the api (releases DB connections; ALSO kills the R1
    #    loopback forwarder — re-apply it after start, see step 6):
    docker stop z_sandbox_api

    # 2. rewrite the snapshot's TWO database names to the fresh
    #    *_restore names — ONE pass, word-boundary anchored. `_` is a
    #    word character, so `test_ledgersg_dev` has no boundary before
    #    `ledgersg` and maps to `test_ledgersg_dev_restore` in the same
    #    pass. (The pre-P330 runbook chained two unanchored
    #    substitutions and produced `test_ledgersg_dev_restore_restore`
    #    — the rename in step 4 could then only fail AFTER the drop.)
    docker exec z_sandbox_db sh -c \
      "sed 's/\bledgersg_dev\b/ledgersg_dev_restore/g;
            s/\btest_ledgersg_dev\b/test_ledgersg_dev_restore/g' \
          /backup/z_sandbox_pg_dumpall_latest.sql > /tmp/dump_restore_names.sql"
    # the rewrite is ASSERTED, never assumed — exactly two restore
    # databases, zero double suffixes (a failed test restarts the api
    # and exits — the ERR trap above):
    test "$(docker exec z_sandbox_db grep -c '^CREATE DATABASE .*_restore' /tmp/dump_restore_names.sql)" = "2"
    test "$(docker exec z_sandbox_db grep -c 'restore_restore' /tmp/dump_restore_names.sql || true)" = "0"

    # 3. replay into the FRESH names (the live databases are untouched;
    #    a stale *_restore pair from an earlier attempt goes first):
    docker exec z_sandbox_db dropdb -U ledgersg --if-exists test_ledgersg_dev_restore
    docker exec z_sandbox_db dropdb -U ledgersg --if-exists ledgersg_dev_restore
    docker exec -i z_sandbox_db psql -U ledgersg -d postgres \
      -f /tmp/dump_restore_names.sql > /tmp/restore_log.txt 2>&1 || true
    #    The replay note: do NOT use ON_ERROR_STOP=1 here. The snapshot's
    #    `CREATE ROLE` statements fail with "role ... already exists" on
    #    the live cluster, and ON_ERROR_STOP aborts on the FIRST one —
    #    before any database is created (the pre-P330 text claimed psql
    #    "continues" past them under ON_ERROR_STOP; it does not). The
    #    replay's ERROR census is the gate instead:
    OTHER=$(grep -c 'ERROR:' /tmp/restore_log.txt || true)
    ROLE=$(grep -c 'ERROR:.*role .* already exists' /tmp/restore_log.txt || true)
    FK=$(grep -c 'violates foreign key constraint' /tmp/restore_log.txt || true)
    test "$((OTHER - ROLE - FK))" = "0"   # anything else: STOP — the live databases are untouched
    #    P336/D5: the FK class is tolerated ONLY because every one of its
    #    lines is re-attached NOT VALID after the switch (step 6) — a count
    #    that cannot be re-derived from the log's line numbers is a STOP.
    test "$FK" = "$(grep 'violates foreign key' /tmp/restore_log.txt | grep -oE 'dump_restore_names.sql:[0-9]+:' | sort -u | wc -l)"

    # 4. the verification pass — ASSERTED on BOTH fresh databases
    #    (the census excludes the auth_/django_/token_blacklist_ families
    #    a migrated dev database carries):
    CENSUS="SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%' AND table_name NOT LIKE 'django\_%' AND table_name NOT LIKE 'token\_%'"
    for DB in ledgersg_dev_restore test_ledgersg_dev_restore; do
      test "$(docker exec z_sandbox_db psql -U ledgersg -d $DB -tAc "$CENSUS")" = "48"
      test "$(docker exec z_sandbox_db psql -U ledgersg -d $DB -tAc 'SELECT count(*) FROM pg_policies')" = "158"
    done
    # the data-parity read: the dev restore carries the live dev
    # database's organisation rows. When the live database cannot be
    # read at all (missing — the disaster this runbook exists for),
    # psql answers an error string and this test would STOP a correct
    # restore: in that case skip it and rely on the census + policy
    # assertions above (the recovery script does the same, and logs the
    # skip) —
    LIVE_ROWS=$(docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc 'SELECT count(*) FROM core.organisation' 2>/dev/null || true)
    if [ -n "$LIVE_ROWS" ]; then
      test "$(docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev_restore -tAc 'SELECT count(*) FROM core.organisation')" = "$LIVE_ROWS"
    else
      echo "parity check SKIPPED — the live ledgersg_dev organisation count cannot be read; relying on the census + policy checks" >&2
    fi
    # the rung ledger agrees with the snapshot's rung
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev_restore -tAc \
      'SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1'

    # 5. the switch — ONLY after every assertion above passed. P336/D5
    #    (OPS-01): the live pair is QUARANTINED (renamed), never dropped
    #    before the restores are in place — a failed rename below leaves
    #    the live data under its quarantine names for a single rollback
    #    rename. The quarantine pair is dropped only AFTER the api
    #    answers healthy (the "Verify after restore" section); until then
    #    nothing is destroyed.
    STAMP=$(date -u +%Y%m%d_%H%M%S)
    docker exec z_sandbox_db psql -U ledgersg -d postgres -c "ALTER DATABASE ledgersg_dev RENAME TO ledgersg_dev_quarantine_${STAMP}"
    docker exec z_sandbox_db psql -U ledgersg -d postgres -c "ALTER DATABASE test_ledgersg_dev RENAME TO test_ledgersg_dev_quarantine_${STAMP}"
    docker exec z_sandbox_db psql -U ledgersg -d postgres -tAc \
      "SELECT count(*) FROM pg_database WHERE datname IN ('ledgersg_dev','test_ledgersg_dev')" | grep -qx 0
    docker exec z_sandbox_db psql -U ledgersg -d postgres -c "ALTER DATABASE ledgersg_dev_restore RENAME TO ledgersg_dev"
    docker exec z_sandbox_db psql -U ledgersg -d postgres -c "ALTER DATABASE test_ledgersg_dev_restore RENAME TO test_ledgersg_dev"

    # 6. re-attach + forwarder:
    docker start z_sandbox_api
    docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=<the redis password> \
      z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py

The one-command form of the SAME order is
`docs/z_sandbox_pg_complete_database_recovery.py` (replay into the
fresh names → verify → quarantine (rename) → rename the restores into place
→ verify health → drop the quarantine (P336/D5); a failed replay or verification
leaves the live databases untouched and restarts the api).

## The pytest-residue FK lesson (2026-12-26, live-proven — unchanged)

The DEV database replays fully clean. The TEST database carries pytest
residue that violates its own FKs (sessions have run under
`session_replication_role=replica`, which suspends RI enforcement while
the catalog keeps the constraints valid). The dump is faithful; the
replay's `ALTER TABLE ADD CONSTRAINT` validation FAILS for the
residue-referencing constraints ('Key (org_id)=(...) is not present in
table "organisation"'). The data loads 100% — only constraint
re-attachment fails. After the switch (step 5), re-add each failed
constraint NOT VALID (reproduces the original in-vivo semantics — RI
active for new rows):

    FAILED_LINES=$(grep 'violates foreign key' /tmp/restore_log.txt | grep -oE 'dump_restore_names.sql:[0-9]+:' | cut -d: -f2 | sort -un)
    for LN in $FAILED_LINES; do
      PREV=$(docker exec z_sandbox_db sed -n "$((LN-1))p" /tmp/dump_restore_names.sql)
      STMT=$(docker exec z_sandbox_db sed -n "${LN}p" /tmp/dump_restore_names.sql | sed 's/;$//')
      docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -c "$PREV $STMT NOT VALID;"
    done

`session_replication_role=replica` does NOT skip ADD CONSTRAINT
validation (live-tested) — NOT VALID is the only faithful re-attach.
The recovery script performs this re-attach as its phase 3.

## Verify after restore

    # census: 48 domain objects / 158 policies per DB (the framework
    # families excluded); FKs: dev 133, test 135:
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "$CENSUS"
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_constraint WHERE contype='f';"
    # then: external health (https://ledgersg-api.../api/v1/health/ -> 200)
    # + UI login via the tunnel + Ctrl+R reload-stays-authenticated check.

### Only after the health check passed — drop the quarantine (P336/D5)

The quarantined live pair (`*_quarantine_<stamp>`) is the rollback path
while the api is unverified. Once `/api/v1/health/` answers 200 and the
UI login through the tunnel succeeds, drop it:

    docker exec z_sandbox_db psql -U ledgersg -d postgres -tAc \
      "SELECT datname FROM pg_database WHERE datname LIKE '%_quarantine_%'"
    docker exec z_sandbox_db dropdb -U ledgersg --if-exists ledgersg_dev_quarantine_<STAMP>
    docker exec z_sandbox_db dropdb -U ledgersg --if-exists test_ledgersg_dev_quarantine_<STAMP>

If the health check FAILS, do NOT drop: stop the api, rename the restored
pair back to `*_restore`, rename the quarantine pair back to the live
names, start the api, and investigate.

## Durability caveat

`/backup` lives in the db container's WRITABLE LAYER: it SURVIVES daemon
restarts and `docker system prune -f`, and DIES on container recreation
(down/up). Copy every snapshot to the host (and ideally to encrypted
off-host storage) before any `docker compose down`:

    docker cp z_sandbox_db:/backup/z_sandbox_pg_dumpall_latest.sql /home/project/Ledger-SG/backup/

## What changed at P330 (the 2026-12-29 independent audit reports' C-03)

The prior text (a) replayed the UNMODIFIED snapshot first, (b) chained
two unanchored `sed` substitutions that double-suffixed
`test_ledgersg_dev`, (c) printed the census without asserting it, (d)
dropped both live databases before a rename that could only fail, (e)
claimed `ON_ERROR_STOP=1` "allows" the role-exists errors (it aborts on
the first), and (f) excluded only `auth_%` from the census (a migrated
dev database read 59 against 48). Every one of those is corrected
above; the fresh-name replay + census were rehearsed on a rootless
PostgreSQL 17 (a real `pg_dumpall` replayed into the `_restore` names,
48/158 asserted on the restore, the live pair untouched) — the
Docker-side `docker exec` steps follow the same order and are the
owner's mirror rehearsal.

## What changed at P336 (the 2026-12-30 independent audit reports' OPS-01 / H-07)

- **The cutover quarantines before it replaces.** Step 5 renames the live
  pair to `*_quarantine_<stamp>` (with a census that no live name survives)
  before the restores take the live names; no step drops a live database
  by name any more. The quarantine pair is dropped only after the health
  check (the new closing step of "Verify after restore").
- **The replay census is bound to the re-attach list.** The FK error class
  is tolerated only because every one of its log lines is re-attached
  `NOT VALID` in step 6; the runbook now asserts the FK count equals the
  number of distinct re-attach lines. Any other error class is a STOP
  (unchanged). The scripted recovery (`z_sandbox_pg_complete_database_recovery.py`)
  carries the same quarantine cutover with its own step records
  (`restore.cutover_quarantine_live`, `restore.cutover_drop_quarantine`),
  pinned by `tests/security/test_restore_quarantine_cutover_p336.py`.
