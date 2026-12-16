#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
TS=$(date +%Y%m%dT%H%M%S)
BK="$HOME/backups/pre-refresh-$TS"
mkdir -p "$BK"
echo "backup dir: $BK"
for db in ledgersg_dev test_ledgersg_dev; do
  pg_dump -h ~/pgrun -U ledgersg -Fc -d "$db" -f "$BK/$db.dump" && ls -lh "$BK/$db.dump"
  pg_restore -l "$BK/$db.dump" >/dev/null 2>&1 && echo "$db dump VALID (pg_restore -l ok)" || echo "$db dump INVALID"
done
echo "== Owner roles direct =="
psql -h ~/pgrun -U ledgersg -d ledgersg_dev -Atc "SELECT id||' org='||coalesce(org_id::text,'NULL')||' system='||is_system||' created='||created_at FROM core.role WHERE name='Owner' ORDER BY created_at;"
echo "== live append_event whitelist has operator-unlock word? =="
psql -h ~/pgrun -U ledgersg -d ledgersg_dev -Atc "SELECT CASE WHEN prosrc LIKE '%MFA_DEVICE_OPERATOR_UNLOCK%' THEN 'YES' ELSE 'NO' END FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='audit' AND p.proname='append_event';"
echo "== extra objects test vs dev (domain schemas) =="
psql -h ~/pgrun -U u413004886 -d postgres -Atc "SELECT 'test-only: '||string_agg(x,', ') FROM (SELECT c.relname x FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace, pg_database d WHERE d.datname='test_ledgersg_dev') s;" >/dev/null 2>&1 || true
# simpler: list object names per DB and diff in shell
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT n.nspname||'.'||c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v') ORDER BY 1;" > "/tmp/objs-$db.txt"
done
echo "-- in test but not dev:"; comm -13 /tmp/objs-ledgersg_dev.txt /tmp/objs-test_ledgersg_dev.txt
echo "-- in dev but not test:"; comm -23 /tmp/objs-ledgersg_dev.txt /tmp/objs-test_ledgersg_dev.txt

echo "== extract rung blocks from database_schema.sql =="
cd ~/ledgersg/apps/backend
python3 - <<'PY'
sql = open("database_schema.sql").read()
def grab(start_marker, end_from, end_token):
    s = sql.index(start_marker)
    e = sql.index(end_token, s) + len(end_token)
    return sql[s:e]
# v1.2.62 function + comment
s = sql.index("CREATE OR REPLACE FUNCTION core.resolve_enforced_mfa_bindings(")
e = sql.index(";", sql.index("COMMENT ON FUNCTION core.resolve_enforced_mfa_bindings")) + 1
open("/tmp/rung62.sql","w").write(sql[s:e] + "\n")
# v1.2.63 constraint block (from changelog section)
s = sql.index("-- v1.2.63 (2026-12-14)")
s2 = sql.index("ALTER TABLE audit.event_log DROP CONSTRAINT IF EXISTS event_log_action_check;", s)
e = sql.index("));", s2) + 3
open("/tmp/rung63.sql","w").write(sql[s2:e] + "\n")
# append_event full function (only applied if live whitelist lacks the word)
s = sql.index("CREATE OR REPLACE FUNCTION audit.append_event(")
e = sql.index("\n$$;", s) + 4
tail = sql[e:e+600]
if "COMMENT ON FUNCTION audit.append_event" in tail:
    e = e + tail.index(";", tail.index("COMMENT ON FUNCTION audit.append_event")) + 1
open("/tmp/append_event.sql","w").write(sql[s:e] + "\n")
# v1.2.65 email_outbox kind CHECK
s = sql.index("-- v1.2.65 (2026-12-14)")
s2 = sql.index("ALTER TABLE core.email_outbox DROP CONSTRAINT IF EXISTS email_outbox_kind_check;", s)
e = sql.index("));", s2) + 3
open("/tmp/rung65.sql","w").write(sql[s2:e] + "\n")
for f in ("rung62","rung63","rung65","append_event"):
    t = open(f"/tmp/{f}.sql").read()
    print(f, "chars:", len(t), "lines:", t.count("\n")+1, "| head:", t.splitlines()[0][:80])
PY

echo "== apply rungs to both DBs =="
NEED_FN=$(psql -h ~/pgrun -U ledgersg -d ledgersg_dev -Atc "SELECT CASE WHEN prosrc LIKE '%MFA_DEVICE_OPERATOR_UNLOCK%' THEN 'no' ELSE 'yes' END FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='audit' AND p.proname='append_event';")
echo "append_event update needed: $NEED_FN"
for db in ledgersg_dev test_ledgersg_dev; do
  echo "--- $db rung62"
  psql -h ~/pgrun -U ledgersg -d "$db" -v ON_ERROR_STOP=1 -f /tmp/rung62.sql 2>&1 | tail -2
  echo "--- $db rung63 constraint"
  psql -h ~/pgrun -U ledgersg -d "$db" -v ON_ERROR_STOP=1 -f /tmp/rung63.sql 2>&1 | tail -2
  if [ "$NEED_FN" = "yes" ]; then
    echo "--- $db append_event whitelist update"
    psql -h ~/pgrun -U ledgersg -d "$db" -v ON_ERROR_STOP=1 -f /tmp/append_event.sql 2>&1 | tail -2
  fi
  echo "--- $db rung65"
  psql -h ~/pgrun -U ledgersg -d "$db" -v ON_ERROR_STOP=1 -f /tmp/rung65.sql 2>&1 | tail -2
done

echo "== verify markers + census post-ladder =="
for db in ledgersg_dev test_ledgersg_dev; do
  echo "--- $db"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'resolver_fn='||count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='core' AND p.proname='resolve_enforced_mfa_bindings';" \
    -Atc "SELECT 'op_unlock_word='||count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname='audit' AND pg_get_constraintdef(c.oid) LIKE '%MFA_DEVICE_OPERATOR_UNLOCK%';" \
    -Atc "SELECT 'outbox_recovery_word='||count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname='core' AND pg_get_constraintdef(c.oid) LIKE '%RECOVERY_CODE_USED%';" \
    -Atc "SELECT 'objects='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v');" \
    -Atc "SELECT 'policies='||count(*) FROM pg_policies;"
done
echo "== demo-org substrate counts (must be unchanged) =="
psql -h ~/pgrun -U ledgersg -d ledgersg_dev -Atc "SELECT 'demo_orgs='||count(*)||' docs='||count(*) FILTER (WHERE d.id IS NOT NULL) FROM core.organisation o LEFT JOIN invoicing.document d ON d.org_id=o.id WHERE o.name='Ledger Demo Pte Ltd';" \
  -Atc "SELECT 'demo_docs='||count(*) FROM invoicing.document d JOIN core.organisation o ON o.id=d.org_id WHERE o.name='Ledger Demo Pte Ltd';" \
  -Atc "SELECT 'demo_payments='||count(*) FROM banking.payment p JOIN core.organisation o ON o.id=p.org_id WHERE o.name='Ledger Demo Pte Ltd';" \
  -Atc "SELECT 'demo_contacts='||count(*) FROM invoicing.contact c JOIN core.organisation o ON o.id=c.org_id WHERE o.name='Ledger Demo Pte Ltd';"
echo "BACKUP_DIR=$BK"
