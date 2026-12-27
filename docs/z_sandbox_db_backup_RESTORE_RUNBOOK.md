# z_sandbox pg_dumpall — rapid recovery runbook

Current snapshot: z_sandbox_pg_dumpall_latest.sql (2.6 MB, PG 17.12)
  = z_sandbox_pg_dumpall_20261226_072608.sql — post-P306 rebuild round
  (backend 5184 / web 1394 green), demo user demo@ledgersg.sg /
  demo1234pass present, schema rung v1.2.101, census 48 objects /
  158 RLS policies per database.

Per-UAT-round convention:
  1. pg_dumpall -U ledgersg > /backup/z_sandbox_pg_dumpall_$(date +%Y%m%d_%H%M%S).sql
  2. cp that file over /backup/z_sandbox_pg_dumpall_latest.sql
  3. keep the TWO latest timestamped files; delete older ones.

## Restore — the fail-closed rewrite (P312/Wave D1, the P311 register's M-04)

The primary path restores into FRESH names, replays with
`ON_ERROR_STOP=1`, verifies, then switches — the live databases are
never dropped before the replacement is proven:

    # 1. stop the api (releases DB connections; ALSO kills the R1
    #    loopback forwarder — re-apply it after start, see below):
    docker stop z_sandbox_api
    # 2. restore into FRESH names (the live DBs stay untouched):
    docker exec z_sandbox_db psql -U ledgersg -d postgres \
      -v ON_ERROR_STOP=1 \
      -f /backup/z_sandbox_pg_dumpall_latest.sql > /tmp/restore_log.txt 2>&1
    #    ^ the dump's own CREATE DATABASE statements carry the ORIGINAL
    #      names — restore-fresh renames them before the switch:
    #      (a) edit the dump's CREATE DATABASE/\connect lines to the
    #          _restore suffixed names, or (b) restore into a scratch
    #          container volume — the runbook's chosen lane is (a):
    sed 's/ledgersg_dev/ledgersg_dev_restore/g;
         s/test_ledgersg_dev/test_ledgersg_dev_restore/g' \
        /backup/z_sandbox_pg_dumpall_latest.sql > /tmp/dump_restore_names.sql
    docker exec -i z_sandbox_db psql -U ledgersg -d postgres \
      -v ON_ERROR_STOP=1 \
      -f - < /tmp/dump_restore_names.sql > /tmp/restore_log.txt 2>&1
    # 3. the verification pass (BOTH fresh databases):
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev_restore -tAc \
      "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%'"   # 48
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev_restore -tAc \
      "SELECT count(*) FROM pg_policies"   # 158
    # 4. the switch-and-drop (only after verification passes):
    docker exec z_sandbox_db dropdb -U ledgersg --if-exists ledgersg_dev
    docker exec z_sandbox_db dropdb -U ledgersg --if-exists test_ledgersg_dev
    docker exec z_sandbox_db psql -U ledgersg -d postgres -c "ALTER DATABASE ledgersg_dev_restore RENAME TO ledgersg_dev"
    docker exec z_sandbox_db psql -U ledgersg -d postgres -c "ALTER DATABASE test_ledgersg_dev_restore RENAME TO test_ledgersg_dev"
    # 5. re-attach + forwarder:
    docker start z_sandbox_api
    docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password       z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py

The 4 `CREATE ROLE ... already exists` errors are the ALLOW-LISTED
exceptions (psql continues; roles unchanged) — every OTHER error under
`ON_ERROR_STOP=1` aborts the replay BEFORE the switch, and the live
databases were never touched (the fail-closed shape the 2026-12-23
audit family's H-05/M-05 row demanded).

The NOT VALID re-attach lane below stays the TYPED, NAMED residue
lane (each FK named; the VALIDATE step documented) — never the
unnamed bulk fallback it was.

## The pytest-residue FK lesson (2026-12-26, live-proven)

The DEV database replays fully clean. The TEST database carries pytest
residue that violates its own FKs (sessions run under
session_replication_role=replica, which suspends RI enforcement while
the catalog keeps the constraints valid). The dump is faithful; the
replay's ALTER TABLE ADD CONSTRAINT validation FAILS for ~18
residue-referencing constraints ('Key (org_id)=(...) is not present in
table "organisation"'). The data loads 100% — only constraint
re-attachment fails. Fix: re-add each failed constraint NOT VALID
(reproduces the original in-vivo semantics — RI active for new rows):

    FAILED_LINES=$(grep 'violates foreign key' /tmp/restore_log.txt | grep -oE 'latest.sql:[0-9]+:' | cut -d: -f2 | sort -un)
    for LN in $FAILED_LINES; do
      PREV=$(docker exec z_sandbox_db sed -n "$((LN-1))p" /backup/z_sandbox_pg_dumpall_latest.sql)
      STMT=$(docker exec z_sandbox_db sed -n "${LN}p" /backup/z_sandbox_pg_dumpall_latest.sql | sed 's/;$//')
      docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -c "$PREV $STMT NOT VALID;"
    done

session_replication_role=replica does NOT skip ADD CONSTRAINT
validation (live-tested) — NOT VALID is the only faithful re-attach.

## Verify after restore

    # census: 48 objects / 158 policies per DB; FKs: dev 133, test 135:
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
      "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\\_%';"
    docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_constraint WHERE contype='f';"
    # then: external health (https://ledgersg-api.../api/v1/health/ -> 200)
    # + UI login via the tunnel + Ctrl+R reload-stays-authenticated check.

## Durability caveat

/backup lives in the db container's WRITABLE LAYER: SURVIVES daemon
restarts and 'docker system prune -f', DIES on container recreation
(down/up). Mirror to the host for cross-recreate safety:

    docker cp z_sandbox_db:/backup/z_sandbox_pg_dumpall_latest.sql /home/project/Ledger-SG/backup/
