"""Load apps/backend/database_schema.sql into the scratch rootless PostgreSQL 17
(provisioned by the repo's docs/setup_pg_z.sh at /tmp/pg17, 127.0.0.1:5432,
postgres/postgres) with ON_ERROR_STOP, then run the census + integrity probes
the repo's own verification claims (48 domain objects / 158 RLS policies, the
merged-audit-word class, the rung ladder) and discover gst."return"'s columns
for the trigger tests. Scratch only: nothing touches the repository.
"""
import json
import os
import subprocess

REPO = "/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg"
SCHEMA = f"{REPO}/apps/backend/database_schema.sql"
OUT = "/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/evidence/schema_load.json"
PSQL = "/tmp/pg17/root/usr/lib/postgresql/17/bin/psql"
ENV = dict(os.environ, PGPASSWORD="postgres")
report = {"postgres": None, "load": None, "census": {}, "checks": {}, "return_columns": []}


def run_sql(db, sql):
    cmd = [PSQL, "-h", "127.0.0.1", "-U", "postgres", "-d", db, "-v", "ON_ERROR_STOP=1", "-X", "-tA"]
    p = subprocess.run(cmd, input=sql, capture_output=True, text=True, env=ENV)
    return p.returncode, p.stdout, p.stderr


try:
    report["postgres"] = subprocess.run([PSQL, "--version"], capture_output=True, text=True).stdout.strip()
    run_sql("postgres", "DROP DATABASE IF EXISTS ledgersg_scratch;")
    rc, o, e = run_sql("postgres", "CREATE DATABASE ledgersg_scratch;")
    if rc != 0:
        raise RuntimeError(f"create db failed: {e}")
    p = subprocess.run([PSQL, "-h", "127.0.0.1", "-U", "postgres", "-d", "ledgersg_scratch",
                        "-v", "ON_ERROR_STOP=1", "-X", "-f", SCHEMA], capture_output=True, text=True, env=ENV)
    report["load"] = {"rc": p.returncode,
                      "errors": [l[:300] for l in p.stderr.splitlines() if "ERROR" in l or "FATAL" in l][:10],
                      "stderr_tail": p.stderr[-800:], "stdout_tail": p.stdout[-500:]}

    def fetch(sql):
        rc, o, e = run_sql("ledgersg_scratch", sql)
        return rc, [l for l in o.splitlines() if l.strip()], e

    rc, lines, e = fetch("""
SELECT 'tables='||count(*) FROM information_schema.tables
 WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\\_%'
UNION ALL SELECT 'views='||count(*) FROM information_schema.views WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')
UNION ALL SELECT 'policies='||count(*) FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit')
UNION ALL SELECT 'rls_enabled_tables='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
   WHERE c.relkind='r' AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relrowsecurity
UNION ALL SELECT 'tenant_tables_without_rls='||count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
   WHERE c.relkind='r' AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND NOT c.relrowsecurity
UNION ALL SELECT 'triggers='||count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace
   WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND NOT t.tgisinternal
UNION ALL SELECT 'functions='||count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
   WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit')
UNION ALL SELECT 'security_definer_public_exec='||count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
   WHERE n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND p.prosecdef
     AND has_function_privilege('public', p.oid, 'EXECUTE')
UNION ALL SELECT 'rung_rows='||count(*) FROM core.schema_rung_history
UNION ALL SELECT 'rung_distinct='||count(DISTINCT version) FROM core.schema_rung_history
UNION ALL SELECT 'rung_latest='||(SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1)
UNION ALL SELECT 'check_constraints='||count(*) FROM pg_constraint WHERE contype='c';""")
    for l in lines:
        k, _, v = l.partition("=")
        report["census"][k] = v
    if rc != 0:
        report["census"]["_error"] = e[-500:]
    rc, lines, e = fetch("SELECT version FROM core.schema_rung_history ORDER BY string_to_array(version,'.')::int[] ASC LIMIT 1;")
    report["census"]["rung_oldest_numeric"] = lines[0] if lines else None
    rc, lines, e = fetch("SELECT string_agg(version, ',' ORDER BY string_to_array(version,'.')::int[]) FROM core.schema_rung_history;")
    report["census"]["rung_ladder"] = lines[0] if lines else None

    rc, lines, e = fetch("""SELECT n.nspname||'.'||c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
 WHERE c.relkind='r' AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND NOT c.relrowsecurity ORDER BY 1;""")
    report["checks"]["tables_without_rls"] = lines
    rc, lines, e = fetch("""SELECT conrelid::regclass||'.'||conname||' :: '||substr(pg_get_constraintdef(oid),1,160) FROM pg_constraint
 WHERE contype='c' AND pg_get_constraintdef(oid) ~ '[A-Z]+_(APPROVAL|LOCKED|ENABLED|ADDED|USED|DISABLED)[A-Z][A-Z_]*''' LIMIT 20;""")
    report["checks"]["merged_word_candidates"] = lines
    rc, lines, e = fetch("""SELECT (SELECT count(*) FROM regexp_matches(pg_get_constraintdef(oid), '''([A-Z_]+)''', 'g'))
  FROM pg_constraint WHERE conrelid='audit.event_log'::regclass AND conname='chk_event_log_action';""")
    report["checks"]["chk_event_log_action_words"] = lines
    rc, lines, e = fetch("""SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid='core.email_outbox'::regclass AND conname='email_outbox_kind_check';""")
    report["checks"]["email_outbox_kind_check"] = lines
    # RLS fail-closed probe: as ledgersg_app with NO GUC set, every tenant table must read 0 rows.
    rc, lines, e = fetch("""
DO $$
DECLARE r record; n bigint; bad text := '';
BEGIN
  SET LOCAL ROLE ledgersg_app;
  FOR r IN SELECT n.nspname||'.'||c.relname AS t FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
           WHERE c.relkind='r' AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relrowsecurity
             AND has_table_privilege('ledgersg_app', c.oid, 'SELECT') LOOP
    EXECUTE format('SELECT count(*) FROM %s', r.t) INTO n;
    IF n <> 0 THEN bad := bad || r.t || '=' || n || ' '; END IF;
  END LOOP;
  RAISE NOTICE 'NONZERO_AS_APP_NO_GUC: %', coalesce(bad, '(none)');
END $$;""")
    report["checks"]["rls_fail_closed_as_app_role"] = [l for l in lines if "NONZERO" in l] or lines[:3]
    rc, lines, e = fetch("SELECT column_name||':'||data_type||':'||is_nullable||':'||coalesce(column_default,'') FROM information_schema.columns WHERE table_schema='gst' AND table_name='return' ORDER BY ordinal_position;")
    report["return_columns"] = lines
    rc, lines, e = fetch("SELECT column_name||':'||data_type||':'||is_nullable||':'||coalesce(column_default,'') FROM information_schema.columns WHERE table_schema='core' AND table_name='organisation' ORDER BY ordinal_position;")
    report["organisation_columns"] = lines
except Exception as exc:
    report["exception"] = f"{type(exc).__name__}: {str(exc)[:600]}"
finally:
    json.dump(report, open(OUT, "w"), indent=2, default=str)
    print(json.dumps({k: v for k, v in report.items() if not k.endswith("_columns")}, indent=2, default=str)[:5000])
    print("return_columns:", len(report["return_columns"]), "organisation_columns:", len(report.get("organisation_columns", [])))
