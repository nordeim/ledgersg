import importlib.util
import os
import pathlib
import re
import subprocess

REPO = pathlib.Path.home() / "ledgersg"
SCRIPT = REPO / "docs" / "z_sandbox_pg_complete_database_recovery.py"
spec = importlib.util.spec_from_file_location("z_recovery_p330", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

env = dict(os.environ, PGPASSWORD=os.environ["PGPASSWORD"])
host = os.environ.get("TEST_PG_HOST", "127.0.0.1")
psql_bin = os.environ["PGBIN_PSQL"]
dumpall_bin = str(pathlib.Path(psql_bin).with_name("pg_dumpall"))

dump = subprocess.run(
    [dumpall_bin, "-h", host, "-p", "5432", "-U", "ledgersg"],
    env=env, capture_output=True, text=True, check=True, timeout=300,
).stdout
print(f"dump: {len(dump)} bytes; ledgersg_dev_restore in dump: {'ledgersg_dev_restore' in dump}")

rewritten = mod.rewrite_dump_names(dump)
print(f"rewritten: {len(rewritten)} bytes")
print("=== rewritten CREATE DATABASE / \\connect lines ===")
for i, line in enumerate(rewritten.splitlines()):
    if "CREATE DATABASE" in line or line.startswith("\\connect"):
        print(f"  {i}: {line[:110]}")

proc = subprocess.run(
    [psql_bin, "-h", host, "-p", "5432", "-U", "ledgersg", "-d", "postgres", "-f", "-"],
    input=rewritten, env=env, capture_output=True, text=True, timeout=600,
)
transcript = proc.stdout + proc.stderr
print(f"replay rc={proc.returncode}")
n_role = len(re.findall(r"ERROR:.*role .* already exists", transcript))
n_db = len(re.findall(r'ERROR:\s+database ".*" already exists', transcript))
n_fk = len(re.findall(r"violates foreign key constraint", transcript))
n_all = len(re.findall(r"ERROR:", transcript))
print(f"role={n_role} db={n_db} fk={n_fk} all={n_all} others={n_all - n_role - n_db - n_fk}")
print("=== first 10 ERROR lines ===")
for line in transcript.splitlines():
    if "ERROR" in line:
        print(" ", line[:130])
print("=== census on ledgersg_dev_restore ===")
c = subprocess.run(
    [psql_bin, "-h", host, "-p", "5432", "-U", "ledgersg", "-d", "ledgersg_dev_restore",
     "-tAc", mod.CENSUS_SQL],
    env=env, capture_output=True, text=True,
)
print(f"census rc={c.returncode} out={c.stdout.strip()!r} err={c.stderr.strip()[:200]!r}")
print("REPRO_DONE")
