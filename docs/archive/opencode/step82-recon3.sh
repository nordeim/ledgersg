#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
for db in ledgersg_dev test_ledgersg_dev; do
  echo "--- $db"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'resolver_fn='||count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='core' AND p.proname='resolve_enforced_mfa_bindings';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'op_unlock_word='||count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname='audit' AND pg_get_constraintdef(c.oid) LIKE '%MFA_DEVICE_OPERATOR_UNLOCK%';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'mfa_disabled_word='||count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname='audit' AND pg_get_constraintdef(c.oid) LIKE '%MFA_DISABLED%';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'recovery_code_word='||count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname='audit' AND pg_get_constraintdef(c.oid) LIKE '%RECOVERY_CODE_USED%';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'global_owner_roles='||count(*) FROM core.role WHERE org_id IS NULL AND name='Owner';"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'objects_noncore='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT IN ('core','coa','gst','journal','invoicing','banking','audit','pg_catalog','information_schema') AND c.relkind IN ('r','v');"
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT string_agg(n.nspname||'.'||c.relname,', ') FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='core' AND c.relkind='r' AND c.relname LIKE '%migration%';"
done
echo "== substrate counts ledgersg_dev =="
psql -h ~/pgrun -U ledgersg -d ledgersg_dev -Atc "SELECT 'users='||count(*) FROM core.app_user;" -Atc "SELECT 'orgs='||count(*) FROM core.organisation;" -Atc "SELECT 'documents='||count(*) FROM invoicing.document;" -Atc "SELECT 'payments='||count(*) FROM banking.payment;" -Atc "SELECT 'contacts='||count(*) FROM invoicing.contact;" -Atc "SELECT 'journal_entries='||count(*) FROM journal.entry;"
