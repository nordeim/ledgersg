"""Direct trigger-semantics tests for the v1.2.109 rung on the scratch PG 17
(the schema loaded by load_schema_scratch.py). Each UPDATE runs in its own
psql invocation so a RAISE does not poison later statements.
Scratch only."""
import json
import os
import subprocess

PSQL = "/tmp/pg17/root/usr/lib/postgresql/17/bin/psql"
ENV = dict(os.environ, PGPASSWORD="postgres")
OUT = "/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/evidence/schema_trigger_tests.json"
res = {"audit_rows_no_guc": None, "tests": []}


def q(sql, db="ledgersg_scratch"):
    p = subprocess.run([PSQL, "-h", "127.0.0.1", "-U", "postgres", "-d", db, "-X", "-tA", "-v", "ON_ERROR_STOP=1"],
                       input=sql, capture_output=True, text=True, env=ENV)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def expect(name, sql, should_pass, note=""):
    rc, o, e = q(sql)
    raised = rc != 0
    ok = (not raised) if should_pass else raised
    msg = [l for l in e.splitlines() if "ERROR" in l or "exception" in l.lower()]
    res["tests"].append({"test": name, "expected": "ACCEPT" if should_pass else "REFUSE", "observed": "ACCEPT" if not raised else "REFUSE",
                         "ok": ok, "detail": (msg[0][:220] if msg else o[:120]), "note": note})
    return ok


# what the app role sees in audit.event_log with NO tenant GUC
rc, o, e = q("""SET ROLE ledgersg_app; SELECT action||' org_null='||(org_id IS NULL)::text||' n='||count(*) FROM audit.event_log GROUP BY 1,2 ORDER BY 3 DESC;""")
res["audit_rows_no_guc"] = o.splitlines()[:12]
rc, o, e = q("""SELECT action||' org_null='||(org_id IS NULL)::text||' n='||count(*)||' min='||min(occurred_at)::text FROM audit.event_log GROUP BY 1,2 ORDER BY 3 DESC;""")
res["audit_rows_owner_view"] = o.splitlines()[:12]
rc, o, e = q("""SELECT column_name FROM information_schema.columns WHERE table_schema='audit' AND table_name='event_log' ORDER BY ordinal_position;""")
res["audit_columns"] = ",".join(o.splitlines())
rc, o, e = q("""SELECT policyname||' '||cmd||' '||coalesce(qual,'')||' / with_check='||coalesce(with_check,'') FROM pg_policies WHERE schemaname='audit' AND tablename='event_log' ORDER BY 1;""")
res["audit_policies"] = o.splitlines()

# fixture: one org, one FILED return with a declaration + snapshot, one DRAFT return
q("""
INSERT INTO core.organisation (id, name, entity_type, uen) VALUES ('00000000-0000-4000-8000-000000000001','Scratch Org','PRIVATE_LIMITED','202600001D')
ON CONFLICT (id) DO NOTHING;
DELETE FROM gst."return" WHERE org_id='00000000-0000-4000-8000-000000000001';
INSERT INTO gst."return" (id, org_id, return_type, status, period_start, period_end, filing_due_date, notes, filing_declaration, computed_boxes_snapshot, computed_at, filed_at)
VALUES ('00000000-0000-4000-8000-0000000000a1','00000000-0000-4000-8000-000000000001','F5','FILED','2026-12-01','2026-12-31','2027-01-31',
        'Filed by scratch', '{"filing_reference":"X","amendments":[]}', '{"box8_net_gst":"0.0000"}', now(), now());
INSERT INTO gst."return" (id, org_id, return_type, status, period_start, period_end, filing_due_date, computed_boxes_snapshot, computed_at)
VALUES ('00000000-0000-4000-8000-0000000000d1','00000000-0000-4000-8000-000000000001','F5','DRAFT','2026-11-01','2026-11-30','2026-12-31','{"box8_net_gst":"0.0000"}', now());
""")
rc, o, e = q("SELECT id||' '||status FROM gst.\"return\" ORDER BY id;")
res["fixture"] = o.splitlines() or [e[:300]]

F = "'00000000-0000-4000-8000-0000000000a1'"
D = "'00000000-0000-4000-8000-0000000000d1'"
DECL_OLD = "'{\"filing_reference\":\"X\",\"amendments\":[]}'::jsonb"
DECL_APPEND = "'{\"filing_reference\":\"X\",\"amendments\":[{\"superseded_by_f7\":\"f7\"}]}'::jsonb"
DECL_REWRITE = "'{\"filing_reference\":\"Y\",\"amendments\":[]}'::jsonb"

# --- v1.2.109 (c): the FILED->AMENDED transition ---
expect("T1 sanctioned FILED->AMENDED (status + notes grow + declaration append)",
       f"UPDATE gst.\"return\" SET status='AMENDED', notes=notes||E'\\n[2027-01-02] Amendment: superseded by the F7', filing_declaration={DECL_APPEND} WHERE id={F};", True,
       "the exact shape return_service.py:3304-3324 writes")
expect("T2 FILED->AMENDED with declaration REWRITE (not containment)",
       f"UPDATE gst.\"return\" SET status='AMENDED', notes=notes||E'\\n[stamp] x', filing_declaration={DECL_REWRITE} WHERE id={F};", False,
       "GST-02: the statutory declaration must not be rewritable across the transition")
expect("T3 FILED->AMENDED ALSO changing a non-sanctioned column (revision_no)",
       f"UPDATE gst.\"return\" SET status='AMENDED', notes=notes||E'\\n[stamp] x', filing_declaration={DECL_APPEND}, revision_no=2 WHERE id={F};", False)
expect("T4 FILED->AMENDED with notes SHRUNK/rewritten",
       f"UPDATE gst.\"return\" SET status='AMENDED', notes='rewritten', filing_declaration={DECL_APPEND} WHERE id={F};", False)
expect("T5 FILED->AMENDED with declaration NULL->value introduction",
       f"UPDATE gst.\"return\" SET status='AMENDED', notes=notes||E'\\n[stamp] x', filing_declaration={DECL_APPEND} WHERE id={F} AND filing_declaration IS NULL;", False,
       "no matching row would be a vacuous pass; checked via row count below")
rc, o, e = q(f"SELECT status FROM gst.\"return\" WHERE id={F};")
res["filed_row_status_after_tests"] = o

# --- v1.2.109 (e): the snapshot guard on a DRAFT row ---
expect("T6 DRAFT snapshot change WITHOUT computed_at re-stamp",
       f"UPDATE gst.\"return\" SET computed_boxes_snapshot='{{\"box8_net_gst\":\"9.0000\"}}' WHERE id={D};", False,
       "GST-08: the compute-time snapshot may change only with computed_at")
expect("T7 DRAFT snapshot change WITH computed_at re-stamp",
       f"UPDATE gst.\"return\" SET computed_boxes_snapshot='{{\"box8_net_gst\":\"9.0000\"}}', computed_at=now() WHERE id={D};", True,
       "the compute's own write shape")
expect("T8 FILED row: legal_hold toggle (retention metadata arm)",
       f"UPDATE gst.\"return\" SET legal_hold=TRUE WHERE id={F};", True)
expect("T9 FILED row: box rewrite refused",
       f"UPDATE gst.\"return\" SET box8_net_gst=1 WHERE id={F};", False)
expect("T10 FILED row: DELETE refused",
       f"DELETE FROM gst.\"return\" WHERE id={F};", False)

res["summary"] = {"total": len(res["tests"]), "ok": sum(1 for t in res["tests"] if t["ok"])}
json.dump(res, open(OUT, "w"), indent=2, default=str)
print(json.dumps(res, indent=2, default=str))
