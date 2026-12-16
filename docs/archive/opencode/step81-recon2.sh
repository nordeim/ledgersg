#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
echo "== upstream changes to the 4 .bak test files since 2fb03f39? =="
git diff --stat 2fb03f39..HEAD -- apps/backend/tests/security/test_beat_rls_discovery_p174.py apps/backend/tests/security/test_lister_default_rung_p177.py apps/backend/tests/security/test_mfa_rls_select_policies_p160.py apps/backend/tests/security/test_mfa_rls_write_policies_p147.py apps/backend/tests/gst/test_reminder_rls_p177.py
echo "== .bak vs HEAD version: diff (expect only DSN host line) =="
for f in test_beat_rls_discovery_p174 test_lister_default_rung_p177 test_mfa_rls_select_policies_p160 test_mfa_rls_write_policies_p147; do
  echo "--- $f"
  diff "apps/backend/tests/security/$f.py.bak" "apps/backend/tests/security/$f.py" | head -20
done
echo "== DSN lines in HEAD versions =="
grep -n "127.0.0.1" apps/backend/tests/security/test_beat_rls_discovery_p174.py apps/backend/tests/security/test_lister_default_rung_p177.py apps/backend/tests/security/test_mfa_rls_select_policies_p160.py apps/backend/tests/security/test_mfa_rls_write_policies_p147.py apps/backend/tests/gst/test_reminder_rls_p177.py | head
echo "== pyproject delta since 2fb03f39 =="
git diff 2fb03f39..HEAD -- apps/backend/pyproject.toml | grep "^[+-]" | grep -v "^[+-][+-]" | head
echo "== web deps delta =="
git diff --stat 2fb03f39..HEAD -- apps/web/package.json apps/web/package-lock.json | cat
echo "== DB rung markers (both DBs) =="
for db in ledgersg_dev test_ledgersg_dev; do
  echo "--- $db"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'resolve_enforced_mfa_bindings='||count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='core' AND p.proname='resolve_enforced_mfa_bindings';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'audit_action_check_has_MFA_DEVICE_LOCKED='||count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname='audit' AND pg_get_constraintdef(c.oid) LIKE '%MFA_DEVICE_LOCKED%';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'extra_objects:'||string_agg(t||'.'||name||'('||kind||')',', ') FROM (SELECT n.nspname t, c.relname name, c.relkind kind FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v')) s WHERE name NOT IN (SELECT relname FROM pg_class WHERE relnamespace=(SELECT oid FROM pg_namespace WHERE nspname='core')) OR t<>'core';" 2>&1 | head -3
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'all_tables='||count(*)||' : '||string_agg(n.nspname||'.'||c.relname,', ' ORDER BY 1) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v') AND c.relname LIKE '%migration%' OR c.relname LIKE '%contenttype%';" 2>&1 | head -3
done
echo "== web env (public values only) =="
grep -E "^NEXT_PUBLIC_API_URL|^NEXT_OUTPUT_MODE" ~/ledgersg/apps/web/.env.local 2>/dev/null || echo "(.env.local missing?)"
ls apps/web/.env* 2>/dev/null
echo "== backend env keys present (values masked) =="
sed -E 's/=.*/=***/' apps/backend/.env | grep -E "^(DB_|REDIS_URL|ALLOWED_HOSTS|CORS|INVITATION|WEBAUTHN|SECRET_KEY|DEBUG|DJANGO_SETTINGS)" | head -20
grep -rn "DJANGO_SETTINGS_MODULE" apps/backend/manage.py | head -2
