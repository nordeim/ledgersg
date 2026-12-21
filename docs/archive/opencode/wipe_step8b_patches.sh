#!/usr/bin/env bash
set -u
cd ~/ledgersg
python3 - <<'PY'
import pathlib
SOCK = "/home/u413004886/pgrun"
localhost_files = [
 "apps/backend/tests/invariants/test_journal_insert_seal_p224.py",
 "apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py",
 "apps/backend/tests/security/test_posting_txid_immutability_p227.py",
 "apps/backend/tests/security/test_journal_db_invariants_p236.py",
]
host127_files = [
 "apps/backend/tests/security/test_schema_rung_history_p244.py",
 "apps/backend/tests/gst/test_settlement_cash_linkage_p245.py",
]
for f in localhost_files:
    p = pathlib.Path(f); t = p.read_text()
    n = t.count("host=localhost")
    p.write_text(t.replace("host=localhost", f"host={SOCK}"))
    print(f, "host=localhost replaced:", n)
for f in host127_files:
    p = pathlib.Path(f); t = p.read_text()
    n = t.count("host=127.0.0.1")
    p.write_text(t.replace("host=127.0.0.1", f"host={SOCK}"))
    print(f, "host=127.0.0.1 replaced:", n)
PY
echo "=== AFTER ==="
grep -rn "host=localhost" apps/backend/tests/ --include="*.py" || echo "no host=localhost left"
grep -rn "host=127.0.0.1" apps/backend/tests/ --include="*.py" || echo "no host=127 left (incl p215 grep above shows assertion data if any)"
grep -rn "/home/z/my-project" apps/backend/tests/ --include="*.py" || echo "no sandbox path left"
grep -rn '"-h", "127.0.0.1"' apps/backend/tests/ --include="*.py" || echo "no -h 127 left"
echo "=== git diff stat ==="
git diff --stat
echo "PATCH_FIXED"
