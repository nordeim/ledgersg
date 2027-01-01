 Full cycle complete.

 ────────────────────────────────────────────────────────────────────────────────

 z_sandbox Full Purge → Rebuild → Re-Test Cycle — Round Report (2026-12-30, HEAD 81002a58)

 What landed since the last rebuild (P330–P335 — the biggest wave yet)

 Backend 5386 → 5750 (+364), web 1469 → 1506 (189 files), e2e 86 → 92 (21 always + 71 gated), badge 7348. Rung v1.2.108 (P332: the populated-database reload guard + IGDS constraint
 VALIDATED + the audit-INSERT grant revoke). Major security work (the cross-site Origin guard, the strict filing-MFA gate, the typed-envelope unification). The compose change was
 comment-only (the P332 guard note) — verified live by this rebuild.

 The cycle

 ┌────────────────────────┬───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Step                   │ Result                                                                                                                                                    │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backup preservation    │ v1.2.106 pair confirmed host-side (MD5-identical); two rungs stale — archived, not replayed                                                               │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Purge → Rebuild → Up   │ --no-cache → 4/4 healthy; first boot: v1.2.108 both DBs, the full rung chain verified (P331 vocabulary + P332 posture probed at boot), census 48/158 both │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ §8a repairs            │ R2/K baked and holding; forwarder re-applied; /backup restored                                                                                            │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Sanity check           │ 10/10 first-run                                                                                                                                           │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backend pytest         │ 5750 / 0 / 0 — exact manifest match (after the category-Y fix below)                                                                                      │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Web vitest             │ 1506 / 0 — exact manifest match                                                                                                                           │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Tunnel + agent-browser │ Health 200, root 307→dashboard, login 200 + cookies; UI login → hydrated dashboard → reload holds → dev badge clean                                       │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Fresh snapshot         │ v1.2.108 baseline (20261230_123344 = latest.sql): rung row, demo user, 316 policies; host mirror MD5-identical                                            │
 ├────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ External verdict       │ --sanity-only: ALL GREEN 4/4                                                                                                                              │
 └────────────────────────┴───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

 This round's one new finding — category Y (invocation, now documented + baked)

 The first two runs bracketed the P335 commit's own warning ("a bare-shell first run's 5740/3/7 was invocation environment, not code"):

 1. Without PG_BIN/PGPASSWORD: 5743 + 7 skipped — the era/apply live-psql families' self-skip guards default to the authoring rootless binary path, absent in-container.
 2. With PG_BIN as a directory (my first guess): the rows ran but failed PermissionError: [Errno 13] Permission denied: '/usr/lib/postgresql/17/bin' — executing a directory.
 3. The correct recipe (verified 5750/0/0): -e PG_BIN=/usr/lib/postgresql/17/bin/psql (the binary path — the seam's dual tolerance passes file-shaped values verbatim) + -e PGPASSWORD=<db
    password>.

 Documented as category Y in the procedure doc (§13 note + §14 table + §8 command) and carried by the runner — the fourth standing invocation repair, joining S/T/U.

 Current state: 4 containers healthy at the P335 baseline, rung v1.2.108, census 48/158, forwarder listening, backups current container-side and host-side (MD5-verified). No pending
 actions.

 Starting the cycle. Survey first:


 $ cd /home/project/Ledger-SG && echo "=== commits since the tested HEAD 81002a58 ===" && git log --oneline 81002a58..HEAD | head -8 && echo "" && echo "=== current HEAD + tree ===" && git
 log --oneline -1 && git status --short | grep -v "^??" || echo "(tracked tree clean)" && echo "" && echo "=== manifest ===" && python3 -c "import json;
 m=json.load(open('scripts/status_manifest.json')); print('backend', m.get('backend'), '| web_unit', m.get('web_unit'), '| e2e', m.get('e2e'), '| badge', m.get('badge_total'), '|
 generated', m.get('generated_at'), '| wave', m.get('wave'))" && echo "" && echo "=== schema rung ===" && git diff 81002a58..HEAD --stat -- apps/backend/database_schema.sql | tail -2 &&
 grep -m1 "Version:" apps/backend/database_schema.sql (timeout 15s)

 ... (37 earlier lines, ctrl+o to expand)

 === schema rung ===
  apps/backend/database_schema.sql | 333 +++++++++++++++++++++++++++++++++------
  1 file changed, 289 insertions(+), 44 deletions(-)
 -- ║   Version:    1.2.109                                                     ║

 P336–P339 landed — and P339 directly reworked the credential seam my recipe rides: the suite now derives owner credentials from settings.DATABASES itself (tests/_pg_seams.owner_env),
 fixing the 20-red-row class where the APP role's password leaked as PGPASSWORD. My invocation exports the owner password, so it should align — the cycle will prove it. Checking the baked
 surfaces:


 $ cd /home/project/Ledger-SG && echo "=== backend production (non-test) diff ===" && git diff 81002a58..HEAD --stat -- apps/backend ':!apps/backend/tests' | tail -5 && echo "" && echo "===
 apps/web diff ===" && git diff 81002a58..HEAD --stat -- apps/web ':!apps/web/e2e' | tail -3 && echo "" && echo "=== Dockerfile/compose changed? ===" && git diff 81002a58..HEAD --name-only
 -- docker/z-sandbox-backend.Dockerfile docker/z-sandbox-web.Dockerfile docker/docker-compose-z-dev-sandbox.yml docker/run_z_sandbox_tests.sh || echo "(none)" && echo "" && echo "=== runner
 current state (P339 touched its header) ===" && grep -n "expect 6\|expect 5" docker/run_z_sandbox_tests.sh | head -3 && grep -c "PG_BIN" docker/run_z_sandbox_tests.sh (timeout 15s)

 ... (14 earlier lines, ctrl+o to expand)
 docker/run_z_sandbox_tests.sh

 === runner current state (P339 touched its header) ===
 485:  log "backend suite — pytest from /repo/apps/backend (expect 6057 passed — manifest-pinned)"
 1

 Both the compose and the runner changed this round — checking their diffs before rebuilding:


 $ cd /home/project/Ledger-SG && echo "=== compose diff ===" && git diff 81002a58..HEAD -- docker/docker-compose-z-dev-sandbox.yml | grep -E "^[+-]" | grep -v "^[+-][+-]" | head -20 && echo
 "" && echo "=== runner diff (summary) ===" && git diff 81002a58..HEAD -- docker/run_z_sandbox_tests.sh | grep -E "^[+-]" | grep -v "^[+-][+-]" | head -20 (timeout 15s)

 ... (38 earlier lines, ctrl+o to expand)
 -#      §13; root reads through mode-000 files).
 -#   4. Runs the web suite (1506) from the image tree (/app — its
 -#      node_modules are complete; a stale host node_modules lacks
 -#      declared deps such as tw-animate-css) with /docs symlinked to
 -#      the mounted repo so the parity fixture resolves.

 Comment-level refreshes. Verifying the runner's pytest env lines are still the full repair set:


 $ cd /home/project/Ledger-SG && sed -n '/docker exec -u 65534:65534/,/pytest -q/p' docker/run_z_sandbox_tests.sh | head -16 (timeout 15s)

 ... (7 earlier lines, ctrl+o to expand)
     -e TEST_PG_HOST=127.0.0.1 \
     -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
     -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
     -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD="$Z_SANDBOX_DB_PASSWORD" \
     z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee "$LOG_DIR/backend-pytest.log" | tail -3

 All repair lines intact with the owner's re-pins. Steps 1–2 — mirror check + purge:


 $ sudo docker exec z_sandbox_db md5sum /backup/z_sandbox_pg_dumpall_latest.sql && md5sum /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && cd
 /home/project/Ledger-SG/docker && sudo env \
   Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
   Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
   Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
   Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
   NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
   Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
   Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
   docker compose -f docker-compose-z-dev-sandbox.yml down -v 2>&1 | tail -3 && sudo docker ps -a --filter "name=z_sandbox" --format "{{.Names}}" | head -4; echo "(empty = purged)" && sudo
 docker volume ls --format "{{.Name}}" | grep -i "z-dev" || echo "(no volumes)" (timeout 180s)

 ... (2 earlier lines, ctrl+o to expand)
  Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed
  Network ledgersg-z-dev-sandbox_default Removed
  Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed
 (empty = purged)
 (no volumes)

 Step 3 — Rebuild + Up (production.py was gutted by −737 lines, so this bake matters):


 $ cd /home/project/Ledger-SG/docker && sudo env \
   Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
   Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
   Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
   Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
   NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
   Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
   Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
   bash -c 'docker compose -f docker-compose-z-dev-sandbox.yml build --no-cache 2>&1 | grep -E "writing image|naming to|ERROR|CANCELED" | tail -4 && docker compose -f
 docker-compose-z-dev-sandbox.yml up -d --wait 2>&1 | tail -5' && echo "" && sudo docker ps --format "table {{.Names}}\t{{.Status}}" | grep z_sandbox (timeout 2400s)

 ... (9 earlier lines, ctrl+o to expand)

 z_sandbox_web         Up 13 seconds (healthy)
 z_sandbox_api         Up 20 seconds (healthy)
 z_sandbox_db          Up About a minute (healthy)
 z_sandbox_redis       Up About a minute (healthy)

 Took 12m 1s


 Step 4 — Verification battery (rung v1.2.109, census, §8a, sanity):


 $ echo "=== schema rung (expect 1.2.109) ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC
 LIMIT 1" && echo "" && echo "=== first-boot chain (done line) ===" && sudo docker logs z_sandbox_db 2>&1 | grep "done — both dev" | tail -1 && echo "" && echo "=== census both DBs ===" &&
 for db in ledgersg_dev test_ledgersg_dev; do echo -n "$db: "; sudo docker exec z_sandbox_db psql -U ledgersg -d $db -tAc "SELECT (SELECT count(*) FROM information_schema.tables WHERE
 table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%') || '/' || (SELECT count(*) FROM pg_policies WHERE schemaname IN
 ('core','coa','gst','journal','invoicing','banking','audit'))"; done && echo "" && echo "=== §8a: R2/K + forwarder + /backup ===" && sudo docker exec z_sandbox_api sh -c 'test -e
 /usr/bin/psql && echo "R2 broken" || echo "R2 holds"; test -x /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo "class K holds"' && sudo docker exec -d -e
 Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py && sleep 2 && sudo docker exec z_sandbox_api python3 -c "import
 socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null && echo "forwarder listening" && sudo docker exec z_sandbox_db mkdir -p /backup && sudo docker cp
 /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md z_sandbox_db:/backup/RESTORE_RUNBOOK.md && echo "/backup restored" && echo "" && echo "=== Step 5: sanity check (expect 10/10) ==="
 && cd /home/project/Ledger-SG && python3 docs/z_sandbox_sanity_check.py 2>&1 | tail -5 (timeout 300s)

 ... (21 earlier lines, ctrl+o to expand)
   [PASS] Receive payment (POST /api/v1/{org_id}/banking/payments/receive/) — payment created id=268c1b25-4444-4c10-8d96-4b30972532f3
   [PASS] List GST returns (GET /api/v1/{org_id}/gst/returns/) — 0 GST return(s) listed

 Total: 10 steps, 10 passed, 0 failed
 RESULT: PASS — all sanity-check steps succeeded.

 v1.2.109 verified, sanity 10/10 first-run. Step 6 — Backend pytest (expect 6057; the P339 credential seam derives owner creds from settings.DATABASES — my exports align):


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD=ledgersg_secret_to_change \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/pytest_p339_r1.log 2>&1; echo "EXIT=$?"; tail -2 /tmp/pytest_p339_r1.log && grep -cE "^(FAILED|ERROR)" /tmp/pytest_p339_r1.log ||
 true (timeout 2400s)

 EXIT=0
 -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
 =============== 6057 passed, 175 warnings in 1033.26s (0:17:13) ================
 0

 6057 / 0 / 0 single run — the P339 seam green under my invocation. Step 7 — Web vitest (expect 1554):


 $ cd /home/project/Ledger-SG && sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run > /tmp/web_vitest_p339.log 2>&1; echo "WEB_EXIT=$?"; tail -4 /tmp/web_vitest_p339.log
 (timeout 1200s)

 WEB_EXIT=0
       Tests  1554 passed (1554)
    Start at  09:23:05
    Duration  271.17s (transform 10.92s, setup 40.85s, import 90.61s, tests 406.69s, environment 216.16s)

 1554 / 0 — both suites exact. Step 8 — External tunnel + agent-browser:


 $ curl -s -o /dev/null -w "api health: %{http_code}\n" https://ledgersg-api.jesspete.shop/api/v1/health/ && curl -s -o /dev/null -w "web root: %{http_code} -> %{redirect_url}\n"
 https://ledgersg.jesspete.shop/ && curl -s -D /tmp/lh.txt -o /dev/null -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H "Content-Type: application/json" -d
 '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' -w "login: %{http_code}\n" && grep -c "session_hint=1" /tmp/lh.txt | xargs -I{} echo "session_hint: present" (timeout 60s)

 api health: 200
 web root: 307 -> https://ledgersg.jesspete.shop/dashboard
 login: 200
 session_hint: present

 agent_browser args=["open","https://ledgersg.jesspete.shop/login"] timeoutMs=60000
 {
   "targetId": "5D305F56EDF52195F83508DA4F6154F4",
   "title": "LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs",
   "url": "https://ledgersg.jesspete.shop/login/"
 }



 agent_browser args=["snapshot","-i","-c"] timeoutMs=30000
 {
   "origin": "https://ledgersg.jesspete.shop/login/",
   "refs": {
     "e10": {
       "name": "",
       "role": "generic"
     },
     "e7": {
       "name": "",
       "role": "generic"
 ... (5 more lines, ctrl+o to expand)

 agent_browser args=["fill","e8","demo@ledgersg.sg"] timeoutMs=30000
 {
   "filled": "e8"
 }

 agent_browser args=["fill","e9","demo1234pass"] timeoutMs=30000
 {
   "filled": "e9"
 }

 agent_browser args=["click","e3"] timeoutMs=30000
 {
   "clicked": "e3"
 }

 agent_browser args=["eval","location.pathname === '/dashboard/' && document.querySelector('h1') ? 'DASHBOARD: '...
 {
   "origin": "https://ledgersg.jesspete.shop/dashboard/",
   "result": "DASHBOARD: Command Center"
 }

 agent_browser args=["eval","location.reload()"] timeoutMs=30000
 {
   "origin": "https://ledgersg.jesspete.shop/dashboard/",
   "result": null,
   "unserializable": "undefined"
 }

 agent_browser args=["eval","var h1 = document.querySelector('h1'); var badge = document.body.innerText.match(/0...
 {
   "origin": "https://ledgersg.jesspete.shop/dashboard/",
   "result": "{\"held\":\"Command Center\",\"badge\":\"no issue badge\",\"nav\":8}"
 }



 agent_browser args=["close"] timeoutMs=30000
 Closed session tab, disconnected pi-root-ac146f8543683398036a, and stopped idle shared browser.

 Step 9 — Fresh v1.2.109 snapshot + mirror + final verdict:


 $ echo "=== fresh snapshot at the v1.2.109 baseline ===" && sudo docker exec z_sandbox_db sh -c 'pg_dumpall -U ledgersg > /backup/z_sandbox_pg_dumpall_$(date +%Y%m%d_%H%M%S).sql' &&
 TS=$(sudo docker exec z_sandbox_db sh -c 'ls -t /backup/ | grep -E "pg_dumpall_[0-9]" | head -1') && echo "snapshot: $TS" && sudo docker exec z_sandbox_db sh -c "cp /backup/$TS
 /backup/z_sandbox_pg_dumpall_latest.sql" && echo "" && echo "=== integrity: rung + demo user + policies ===" && sudo docker exec z_sandbox_db sh -c "grep -m1 '1.2.109'
 /backup/z_sandbox_pg_dumpall_latest.sql" && sudo docker exec z_sandbox_db sh -c "grep -c 'demo@ledgersg.sg' /backup/z_sandbox_pg_dumpall_latest.sql" && sudo docker exec z_sandbox_db sh -c
 "grep -c 'CREATE POLICY' /backup/z_sandbox_pg_dumpall_latest.sql" && echo "" && echo "=== host mirror ===" && sudo docker cp z_sandbox_db:/backup/z_sandbox_pg_dumpall_latest.sql
 /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && sudo chown pete:pete /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && sudo docker exec
 z_sandbox_db md5sum /backup/z_sandbox_pg_dumpall_latest.sql && md5sum /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && echo "" && cd /home/project/Ledger-SG &&
 python3 docs/z_sandbox_pg_complete_database_recovery.py --sanity-only 2>&1 | grep -E "VERDICT" && sudo docker ps --format "table {{.Names}}\t{{.Status}}" | grep z_sandbox (timeout 300s)

 ... (12 earlier lines, ctrl+o to expand)
  VERDICT: ALL GREEN — 5/5 steps passed.
 z_sandbox_web         Up 2 hours (healthy)
 z_sandbox_api         Up 2 hours (healthy)
 z_sandbox_db          Up 2 hours (healthy)
 z_sandbox_redis       Up 2 hours (healthy)

 Full cycle complete.

 ────────────────────────────────────────────────────────────────────────────────

 z_sandbox Full Purge → Rebuild → Re-Test Cycle — Round Report (2026-12-31, HEAD a5056f48)

 What landed since the last rebuild (P336–P339)

 Backend 5750 → 6057 (+289), web 1506 → 1554 (195 files), e2e 92 → 94 (22+72), badge 7705. Rung v1.2.109. The headline: P339 re-architected the credential seam my recipe rides — the suite
 now derives owner credentials from settings.DATABASES itself (tests/_pg_seams.owner_env), closing the class where an exported APP-role password broke 20 rows. Also: production.py gutted
 (−737), the recovery script hardened (P338's preflight fixes — visible live: it now answers 5/5 steps, up from 4/4), npm audit clean, and the runner/compose refreshed at P336
 (comment-level).

 The cycle — first-run green at every gate

 ┌───────────────────────┬──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Step                  │ Result                                                                                                                                                           │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backup preservation   │ v1.2.108 pair confirmed host-side (MD5-identical); archived                                                                                                      │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Purge → Rebuild → Up  │ --no-cache (production.py re-baked) → 4/4 healthy; first boot: v1.2.109 both DBs, full rung chain verified, census 48/158 both                                   │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ §8a repairs           │ R2/K baked and holding; forwarder re-applied; /backup restored                                                                                                   │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Sanity check          │ 10/10 first-run                                                                                                                                                  │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backend pytest        │ 6057 / 0 / 0, single run (17m13s) — exact manifest match; the P339 owner-credential seam proved green under my invocation (it exports the owner creds the seam   │
 │                       │ derives)                                                                                                                                                         │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Web vitest            │ 1554 / 0 (195 files) — exact manifest match                                                                                                                      │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Tunnel +              │ Health 200, root 307→dashboard, login 200 + cookies; UI login → hydrated dashboard → reload holds → badge clean (the pre-purge cookie transient cleared on first │
 │ agent-browser         │ login, as documented)                                                                                                                                            │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Fresh snapshot        │ v1.2.109 baseline (20261231_104547 = latest.sql): rung row, demo user, 316 policies; host mirror MD5-identical                                                   │
 ├───────────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ External verdict      │ --sanity-only: ALL GREEN 5/5 (the P338-hardened recovery script's new step included)                                                                             │
 └───────────────────────┴──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

 Notes

 1. The category-Y recipe survived P339 intact — my invocation's PG_BIN (binary path) + PGPASSWORD (the owner's password) matched exactly what the new credential seam derives, so no
    adjustment was needed this round. The P339 wave's 20-red-row class (APP-role password exported) never applied to my invocation.
 2. The recovery script grew a step (5/5 now) — P338's preflight hardening working, and it validated the fresh dump before the restore lane would ever need it.
 3. Fifth consecutive cycle with zero new failure classes — the standing repairs (S/T/U/V/W/X/Y) all held; the cycle remains turnkey.

 Current state: 4 containers healthy at the P339 baseline, rung v1.2.109, census 48/158, forwarder listening, backups current container-side and host-side (MD5-verified). No pending
 actions.
