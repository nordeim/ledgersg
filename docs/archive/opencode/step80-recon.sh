#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
date -u +%FT%T; uptime; df -h ~ | tail -1
echo "== git =="
cd ~/ledgersg && git log --oneline -6 && echo "--status(short)--" && git status --short && echo "--diffstat vs HEAD--" && git diff --stat
echo "== host-adaptation patches present? =="
grep -c "host-adaptation" apps/backend/config/settings/development.py apps/backend/config/settings/testing.py apps/web/playwright.config.ts 2>/dev/null
grep -l "u413004886/pgrun" apps/backend/tests/security/test_beat_rls_discovery_p174.py apps/backend/tests/security/test_mfa_rls_select_policies_p160.py apps/backend/tests/security/test_lister_default_rung_p177.py apps/backend/tests/security/test_mfa_rls_write_policies_p147.py apps/backend/tests/gst/test_reminder_rls_p177.py 2>/dev/null
echo "== delta since deployed 2fb03f39 (if present) =="
git cat-file -t 2fb03f39 >/dev/null 2>&1 && git diff --stat 2fb03f39..HEAD | tail -30 || echo "2fb03f39 not in this clone/history"
echo "== schema file delta =="
git cat-file -t 2fb03f39 >/dev/null 2>&1 && git diff --stat 2fb03f39..HEAD -- apps/backend/database_schema.sql apps/backend/pyproject.toml apps/web/package.json apps/web/package-lock.json | cat
head -12 apps/backend/database_schema.sql | grep -iE "version|v1\." | head -4
grep -n "django==" apps/backend/pyproject.toml | head -2
echo "== services =="
python3 ~/ledgersg_watchdog.py --status; echo "watchdog_status_exit=$?"
pg_ctl -D ~/pgdata status 2>&1 | head -2
for db in ledgersg_dev test_ledgersg_dev; do
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'objects='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relkind IN ('r','v');" 2>&1
  psql -h ~/pgrun -U ledgersg -d "$db" -Atc "SELECT 'policies='||count(*) FROM pg_policies;" 2>&1
done
curl -s -m 10 -o /dev/null -w "backend8000 health:%{http_code}\n" http://194.164.64.163:8000/api/v1/health/
curl -s -m 10 -o /dev/null -w "web3000:%{http_code}\n" http://194.164.64.163:3000/
node --version; ls ~/ledgersg/apps/web/.next/standalone/server.js 2>&1
du -sh ~/pgdata ~/ledgersg/apps/web/.next ~/ledgersg/apps/backend/.venv 2>/dev/null
