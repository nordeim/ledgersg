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

---

```
=== schema rung (expect 1.2.109) ===
1.2.109

=== first-boot chain (done line) ===
[02-test-db] done — both dev databases carry the SQL-First schema v1.2.109 (ledgersg_dev + test_ledgersg_dev), each verified at 48 domain objects / 158 RLS policies / 0 merged audit words / the append_event existence check / 0 PUBLIC-EXECUTE definers / the txid lineage seal / the v1.2.72 cutoff column + the read-only reference grants / the v1.2.77 journal-invariant backstops (the base-vs-transaction arm + the period-window trigger + the posting-txid force) / the v1.2.100 payment-retention RESTRICT posture / the v1.2.103 apportionment-provenance CHECK value / the v1.2.105 filing-evidence columns / the v1.2.106 statutory-retention RESTRICT five / the v1.2.107 audit auth-shape vocabulary word / the v1.2.108 posture (VALIDATE + REVOKE) / the P263-armed rung-history stamp (the initdb-apply provenance)

=== census both DBs ===
ledgersg_dev: 48/158
test_ledgersg_dev: 48/158

=== §8a: R2/K + forwarder + /backup ===
R2 holds
class K holds
forwarder listening
Successfully copied 14.6kB (transferred 16.4kB) to z_sandbox_db:/backup/RESTORE_RUNBOOK.md
/backup restored

=== Step 5: sanity check (expect 10/10) ===
  [PASS] Receive payment (POST /api/v1/{org_id}/banking/payments/receive/) — payment created id=23d368c2-dea5-4c61-b251-dc4951770ca2
  [PASS] List GST returns (GET /api/v1/{org_id}/gst/returns/) — 0 GST return(s) listed

Total: 10 steps, 10 passed, 0 failed
RESULT: PASS — all sanity-check steps succeeded.
sanity exit=0
```

## Verdict: all green, and the numbers cross-check

| # | Check | Observed | Expected | |
|---|---|---|---|---|
| 1 | schema rung | `1.2.109` | `1.2.109` | ✅ |
| 2 | first-boot `done` line | `[02-test-db] done — both dev databases carry … v1.2.109 (ledgersg_dev + test_ledgersg_dev), each verified at 48 domain objects / 158 RLS policies …` | present | ✅ |
| 3 | census | `ledgersg_dev: 48/158`, `test_ledgersg_dev: 48/158` | — | ✅ |
| 4 | §8a | `R2 holds`, `class K holds` | both | ✅ |
| 5 | forwarder | `forwarder listening` | listening on 127.0.0.1:6379 | ✅ |
| 6 | /backup | `Successfully copied 14.6kB … → /backup/RESTORE_RUNBOOK.md`, `/backup restored` | copied | ✅ |
| 7 | sanity | `Total: 10 steps, 10 passed, 0 failed` · `RESULT: PASS` · `sanity exit=0` | 10/10, exit 0 | ✅ |

The checks that matter most are consistent with each other — that's the real proof:

- **Rung agrees in three places**: `schema_rung_history` (live query) = the version the init log claims = the `1.2.109` you expected.
- **Census matches the init log exactly**: live `information_schema.tables` / `pg_policies` counts give **48 / 158**, i.e. the *same* 48 domain objects and 158 RLS policies the first boot asserted. Nothing has drifted since.
- **Both DBs are identical (48/158)**, so `test_ledgersg_dev` isn't a stale or half-migrated copy.
- **Sanity exit 0 + 10/10** means the stack actually works end-to-end (API → Postgres → Redis via the forwarder); it even created a payment (`id=23d368c2-…`).

## Caveats / things this run does *not* prove

1. **The rung was only queried on `ledgersg_dev`.** For `test_ledgersg_dev` you're inferring it from the census + the boot log. I've updated `z-dev-sandbox-verify.sh` so check 1 now loops over `DBS` and asserts both (stub-tested: two PASS lines, exit 0).
2. **The long claim list in the `done` line is the init script self-reporting** — "0 PUBLIC-EXECUTE definers", "txid lineage seal", "0 merged audit words", "statutory-retention RESTRICT five", … Those were verified at init time; today only the object/policy counts were re-measured independently.
3. **The forwarder is a `docker exec -d` process**, not a compose service. It dies if `z_sandbox_api` restarts → after any `restart` / `up -d`, re-run the verify script (it's idempotent: probes first, starts only if the port is closed).
4. **`/backup/RESTORE_RUNBOOK.md` lives in the container's writable layer** — gone after `docker compose down` / container recreate. Fine for a restore drill, but if it should survive, bind-mount it.
5. `information_schema.tables` includes views, so "48" = tables + views ("48 domain objects"). Consistent, just know what's being counted.
6. `tail -5` hid the first 8 sanity PASS lines — harmless because the exit code was captured (`PIPESTATUS[0]`).
7. **Container health wasn't part of this chain** — check it separately: `./z-dev-sandbox.sh ps` (expect `Up … (healthy)`).

## Optional extra confirmation

```bash
# rung + when it was applied, in BOTH db
for db in ledgersg_dev test_ledgersg_dev; do
  echo -n "$db: "
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT version || ' @ ' || applied_at FROM core.schema_rung_history ORDER BY applied_at DESC LIMIT 1"
done

# rung history depth — should be a full ladder, not a single stamp
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*), min(applied_at), max(applied_at) FROM core.schema_rung_history"

# forwarder process really alive inside the api container
sudo docker exec z_sandbox_api pgrep -af z-sandbox-loopback-forwarder

# container table
/home/project/Ledger-SG/docker/z-dev-sandbox.sh ps
```

Bottom line: the dev sandbox is in the expected post-boot state — schema at rung 1.2.109 in both databases, 48/158 in each, isolation rules R2/class K intact, redis forwarder up, runbook staged, sanity 10/10. The only real gap is that the test DB's rung wasn't asserted directly, which the updated verify script now covers.
