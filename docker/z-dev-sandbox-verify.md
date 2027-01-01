## What the chain does, step by step

It's one big `&&` chain — a post-boot verification of the `z_sandbox` dev stack. Read top to bottom:

| # | Command | Purpose |
|---|---|---|
| 1 | `echo "=== schema rung (expect 1.2.109) ==="` | banner |
| 2 | `docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1"` | latest applied schema migration in the dev DB — must print `1.2.109` (`-tA` = tuples-only, unaligned; `-c` = run this SQL) |
| 3 | `echo ""` | blank line |
| 4 | `docker logs z_sandbox_db 2>&1 \| grep "done — both dev" \| tail -1` | the DB init script prints `done — both dev …` once both dev databases are created; this checks the first-boot chain completed |
| 5 | `echo "=== census both DBs ==="` + `for db in ledgersg_dev test_ledgersg_dev; do echo -n "$db: "; psql … "SELECT (count of tables in core,coa,gst,journal,invoicing,banking,audit, excluding auth\_*) \|\| '/' \|\| (count of RLS policies via pg_policies in those schemas)"` | prints `db: tables/policies` for each DB — a cheap "did the whole schema + RLS get created in *both* DBs" census |
| 6 | `docker exec z_sandbox_api sh -c 'test -e /usr/bin/psql && echo "R2 broken" \|\| echo "R2 holds"; test -x /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo "class K holds"'` | §8a rule R2: the api image must **not** contain a system `psql`; class K: the bundled postgres-17 `psql` must exist and be executable |
| 7 | `docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=… z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py` | start the loopback redis forwarder **detached** inside the api container (`-e` injects the redis password into that process) |
| 8 | `sleep 2` → `docker exec z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null` → `echo "forwarder listening"` | wait 2 s, open+close a TCP connection to 127.0.0.1:6379 → the forwarder is up |
| 9 | `docker exec z_sandbox_db mkdir -p /backup` → `docker cp /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md z_sandbox_db:/backup/RESTORE_RUNBOOK.md` → `echo "/backup restored"` | stage the restore runbook inside the db container |
| 10 | `cd /home/project/Ledger-SG && python3 docs/z_sandbox_sanity_check.py 2>&1 \| tail -5` | final sanity check, expected `10/10`, last 5 lines only |

## What broke

Again a **line-wrap, but this time outside the quotes** — so it's a hard syntax break, not a quoting bug:

**Break A** (after `-e`):
```
… && sudo docker exec -d -e
 Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password z_sandbox_api python3 …
```
→ bash runs `sudo docker exec -d -e` on its own → `docker exec: "-e" requires an argument` / `requires at least 2 arguments`, exit ≠ 0 → the chain stops here, so the forwarder, `/backup` and the sanity check **never ran**.

**Break B** (after `docker cp`):
```
… && sudo docker cp
 /home/pete/backups/…/RESTORE_RUNBOOK.md z_sandbox_db:/backup/…
```
→ `docker cp` with no args → `docker cp requires at least 2 arguments`.

The other line breaks are harmless: `… DESC` + newline + `LIMIT 1"` is *inside double quotes*, so psql just gets a multi-line SQL string (valid). Same for the census query.

Three latent problems worth fixing while we're here:

- `| grep … | tail -1` and `| … | tail -5` **swallow the exit code** — the pipeline status is `tail`'s, always 0. If `done — both dev` never appeared, or the sanity script exited 1, the chain still reported success.
- `grep "done — both dev"` uses an em dash and a regex — if the log prints `-` instead of `—` it silently matches nothing.
- `sleep 2` is a guess; on a cold start the forwarder may need longer.

## Corrected command

Don't chain it with `&&` at all — you want to see **all** results, and each step is independent. Line breaks only at `&&`/`\` boundaries, never inside an argument list:

```bash
echo "=== schema rung (expect 1.2.109) ==="
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1"

echo; echo "=== first-boot chain (done line) ==="
sudo docker logs z_sandbox_db 2>&1 | grep -F "done — both dev" | tail -1

echo; echo "=== census both DBs ==="
for db in ledgersg_dev test_ledgersg_dev; do
  echo -n "$db: "
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc "SELECT (SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%') || '/' || (SELECT count(*) FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit'))"
done

echo; echo "=== §8a: R2/K + forwarder + /backup ==="
sudo docker exec z_sandbox_api sh -c 'test -e /usr/bin/psql && echo "R2 broken" || echo "R2 holds"; test -x /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo "class K holds"'

sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py
sleep 2
sudo docker exec z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null && echo "forwarder listening"

sudo docker exec z_sandbox_db mkdir -p /backup
sudo docker cp /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md z_sandbox_db:/backup/RESTORE_RUNBOOK.md && echo "/backup restored"

echo; echo "=== Step 5: sanity check (expect 10/10) ==="
cd /home/project/Ledger-SG && python3 docs/z_sandbox_sanity_check.py 2>&1 | tail -5; echo "sanity exit=${PIPESTATUS[0]}"
```

If you really want the one-liner form, the only change needed is keeping the wrapped pieces intact: `-e Z_SANDBOX_REDIS_PASSWORD=…` on the same line as `docker exec -d`, and `docker cp SRC DST` on one line.

## Script + env file (recommended)

Two new files in the workspace, same pattern as before:

| file | purpose |
|---|---|
| `z-dev-sandbox-verify.env` | all knobs: container names, `DB_USER`, `DBS`, `SCHEMAS`, `EXPECT_RUNG=1.2.109`, `BOOT_GREP`, R2/K paths, `REDIS_PASSWORD`, forwarder script/port/wait, `RUNBOOK_SRC/DST`, `REPO_DIR`, `SANITY_SCRIPT`, `SANITY_EXPECT=10/10` |
| `z-dev-sandbox-verify.sh` | runs checks 1–7 with PASS/FAIL, continues past failures, exits non-zero at the end |

```bash
cp z-dev-sandbox-verify.env z-dev-sandbox-verify.sh /home/project/Ledger-SG/docker/
chmod +x /home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh
/home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh            # all 7 checks
/home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh --no-start  # probe forwarder only
```

How it differs from the chain:

- **PASS/FAIL per step** and a summary list at the end; exit 1 if any failed (no `| tail` hiding statuses).
- Rung is *compared* to `EXPECT_RUNG`, not just printed.
- Forwarder: probes first (so re-running is idempotent), starts it only if needed, then polls up to `FORWARDER_WAIT_SECONDS` instead of one hard-coded `sleep 2`.
- `grep -F` for the em-dash log line; missing line = FAIL, not silent.
- `/backup` copy is verified with a `test -f` inside the container afterwards.
- Sanity check's real exit code is checked *and* `10/10` must appear in the output.
- Re-execs itself under `sudo` and sources the env file, so no `sudo env …` prefix to wrap and break.

Tested with a stubbed `docker` (happy path: 9 PASS / exit 0; negative path with a wrong rung + missing runbook: 7 PASS, 2 FAIL, exit 1). The README in `docker/` now documents all three scripts.
