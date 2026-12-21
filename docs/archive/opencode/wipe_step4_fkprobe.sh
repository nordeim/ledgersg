#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
for db in ledgersg_dev test_ledgersg_dev; do
  echo "-- $db FKs on core.auth_group_permissions --"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid='core.auth_group_permissions'::regclass AND contype='f';"
  echo "-- $db FKs referencing core.auth_permission --"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "SELECT conrelid::regclass, conname FROM pg_constraint WHERE confrelid='core.auth_permission'::regclass AND contype='f';"
  echo "-- $db auth_group_permissions columns --"
  psql -h "$HOME/pgrun" -U ledgersg -d "$db" -c "\d core.auth_group_permissions"
done
echo "PROBE_DONE"
