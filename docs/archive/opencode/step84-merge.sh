#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/backend
echo "== append_event whitelist now? =="
for db in ledgersg_dev test_ledgersg_dev; do
  echo -n "$db: "
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT CASE WHEN prosrc LIKE '%MFA_DEVICE_OPERATOR_UNLOCK%' THEN 'YES' ELSE 'NO' END FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='audit' AND p.proname='append_event';"
  echo -n "$db resolver comment: "
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT CASE WHEN obj_description(p.oid) IS NULL THEN 'MISSING' ELSE 'present' END FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='core' AND p.proname='resolve_enforced_mfa_bindings';"
done
echo "== fix the two COMMENT statements (proper extraction) =="
python3 - <<'PY'
import re
sql = open("database_schema.sql").read()
def comment_stmt(sig):
    i = sql.index(sig)
    m = re.search(r"'\s*;", sql[i:])
    return sql[i:i+m.end()] + "\n"
open("/tmp/c62.sql","w").write(comment_stmt("COMMENT ON FUNCTION core.resolve_enforced_mfa_bindings"))
s = sql.index("CREATE OR REPLACE FUNCTION audit.append_event(")
i = sql.index("COMMENT ON FUNCTION audit.append_event", s)
m = re.search(r"\$doc\$;", sql[i:])
open("/tmp/cfn.sql","w").write(sql[i:i+m.end()] + "\n")
print("c62 head:", open("/tmp/c62.sql").read().splitlines()[0][:90])
print("cfn head:", open("/tmp/cfn.sql").read().splitlines()[0][:90])
PY
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h ~/pgrun -U ledgersg -d "$db" -v ON_ERROR_STOP=1 -f /tmp/c62.sql 2>&1 | tail -1
  psql -h ~/pgrun -U ledgersg -d "$db" -v ON_ERROR_STOP=1 -f /tmp/cfn.sql 2>&1 | tail -1
  echo -n "$db resolver comment now: "
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT CASE WHEN obj_description(p.oid) IS NULL THEN 'MISSING' ELSE 'present' END FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='core' AND p.proname='resolve_enforced_mfa_bindings';"
done
echo "== org breakdown =="
psql -h ~/pgrun -U ledgersg -d ledgersg_dev -Atc "SELECT o.id||' | '||o.name||' | docs='||(SELECT count(*) FROM invoicing.document d WHERE d.org_id=o.id)||' contacts='||(SELECT count(*) FROM invoicing.contact c WHERE c.org_id=o.id)||' users_members='||(SELECT count(*) FROM core.user_organisation u WHERE u.org_id=o.id) FROM core.organisation o ORDER BY o.created_at;"
echo "== restore 4 upstream test files + apply DSN patch =="
cd ~/ledgersg
git checkout HEAD -- apps/backend/tests/security/test_beat_rls_discovery_p174.py apps/backend/tests/security/test_lister_default_rung_p177.py apps/backend/tests/security/test_mfa_rls_select_policies_p160.py apps/backend/tests/security/test_mfa_rls_write_policies_p147.py
for f in apps/backend/tests/security/test_beat_rls_discovery_p174.py apps/backend/tests/security/test_lister_default_rung_p177.py apps/backend/tests/security/test_mfa_rls_select_policies_p160.py apps/backend/tests/security/test_mfa_rls_write_policies_p147.py; do
  sed -i 's|host=127.0.0.1 port=5432|host=/home/u413004886/pgrun port=5432|g' "$f"
done
echo "== git status (expect exactly 8 modified + 4 untracked .bak) =="
git status --short
echo "== diffstat =="
git diff --stat
