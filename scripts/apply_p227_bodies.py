#!/usr/bin/env python3
"""P227 §13 ladder application (a standing tool): extract the two
v1.2.70 function bodies (journal.prevent_mutation §11c +
gst.compute_f5_return) from the schema file and re-apply them
(CREATE OR REPLACE) to BOTH live databases — the P226 twin precedent
(the canonical bodies live in the base schema; the rung documents
the re-apply step). Usage: python3 scripts/apply_p227_bodies.py
"""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
PSQL = os.environ.get("PSQL", "psql")
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
ENV = {
    "PGPASSWORD": os.environ.get("LEDGERSG_DB_PASSWORD", "ledgersg_secret_to_change"),
    "PATH": "/usr/bin:/bin",
}

text = SCHEMA.read_text(encoding="utf-8")


def extract_function(signature: str) -> str:
    """The full CREATE OR REPLACE ... statement (params may span lines):
    slice from the signature to the first closing ``$$;``."""
    start_marker = f"CREATE OR REPLACE FUNCTION {signature}("
    idx = text.index(start_marker)
    end = text.index("$$;", idx) + len("$$;")
    return text[idx:end]


statements = [
    extract_function("journal.prevent_mutation"),
    extract_function("gst.compute_f5_return"),
]

for db in ("ledgersg_dev", "test_ledgersg_dev"):
    for stmt in statements:
        proc = subprocess.run(
            [PSQL, "-h", DB_HOST, "-U", "ledgersg", "-d", db,
             "-v", "ON_ERROR_STOP=1", "-c", stmt],
            env=ENV, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(f"[FAIL] {db}: {proc.stderr[:400]}")
            sys.exit(1)
        name = stmt.split("(")[0].replace("CREATE OR REPLACE FUNCTION ", "")
        print(f"[ok] {db}: {name} re-applied")

print("BOTH live databases now carry the v1.2.70 function bodies")
