 Compose is fail-closed on the required vars. Exporting the documented set and retrying the purge:


 $ cd /home/project/Ledger-SG/docker && sudo env \
   Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
   Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
   Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
   Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
   NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
   Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
   Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
   docker compose -f docker-compose-z-dev-sandbox.yml down -v 2>&1 | tail -6 && echo "" && echo "=== post-purge verification ===" && sudo docker ps -a --filter "name=z_sandbox" --format
 "{{.Names}}" && echo "(empty above = all gone)" && sudo docker volume ls --format "{{.Name}}" | grep -i "z-dev" || echo "(no volumes)" && sudo docker network ls --format "{{.Name}}" | grep
 -i "z-dev" || echo "(no networks)" 

 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removing
  Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removing
  Network ledgersg-z-dev-sandbox_default Removing
  Network ledgersg-z-dev-sandbox_default Removed
  Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed
  Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed

 === post-purge verification ===
 (empty above = all gone)
 (no volumes)
 (no networks)

 Purge complete — containers, volumes, network all gone. Step 3 — Rebuild (build --no-cache, env vars required for build args):


 $ cd /home/project/Ledger-SG/docker && sudo env \
   Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
   Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
   Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
   Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
   NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
   Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
   Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
   docker compose -f docker-compose-z-dev-sandbox.yml build --no-cache 2>&1 | grep -E "^#[0-9]+ (DONE|ERROR|CANCELED)|naming to|writing image|Successfully|error" | tail -10; echo
 "BUILD_EXIT=$?"

 Build succeeded. Step 4 — Up (first boot: initdb chain → schema v1.2.103 → both DBs → P312 rung verification):


 $ cd /home/project/Ledger-SG/docker && sudo env \
   Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
   Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
   Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
   Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
   NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
   Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
   Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
   docker compose -f docker-compose-z-dev-sandbox.yml up -d --wait 2>&1 | tail -6 && echo "" && sudo docker ps --format "table {{.Names}}\t{{.Status}}" | grep z_sandbox

 All 4 healthy on the fresh volume. Step 5 — Verification battery (schema banner, census both DBs, first-boot rung chain):


 $ echo "=== schema banner version (expect 1.2.103) ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT version FROM core.schema_rung_history ORDER BY
 applied_at DESC LIMIT 1" 2>/dev/null || sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT current_setting('app.schema_version', true)" 2>/dev/null; sudo docker
 logs z_sandbox_db 2>&1 | grep -iE "rung|census|P312|RESTRICT" | tail -8 && echo "" && echo "=== census: ledgersg_dev ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev
 -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%'" && sudo docker
 exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit')" && echo "===
 census: test_ledgersg_dev ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN
 ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%'" && sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc "SELECT count(*)
 FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit')"

 First boot fully verified: v1.2.103, P312 rung family checked on both DBs, census 48/158 both. Step 6 — §8a repairs (R2/R4 baked-status check, R1 forwarder, /backup restoration):


 $ echo "=== R2 (baked): psql contracts ===" && sudo docker exec z_sandbox_api sh -c 'command -v psql >/dev/null && echo "ON PATH — R2 LOST" || echo "gone from PATH — holds"; ls -la
 /home/z/.local/share/../z/psql >/dev/null 2>&1; test -x /home/z/pgsql/bin/psql && echo "/home/z psql present"' 2>/dev/null || sudo docker exec z_sandbox_api sh -c 'command -v psql
 >/dev/null && echo "ON PATH — R2 LOST" || echo "gone from PATH — holds"' && echo "" && echo "=== R4 (baked): ruff cache dir ===" && sudo docker exec z_sandbox_api printenv RUFF_CACHE_DIR
 || echo "RUFF_CACHE_DIR missing" && echo "" && echo "=== R1: forwarder ===" && sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password z_sandbox_api python3
 /repo/docker/z-sandbox-loopback-forwarder.py && sleep 2 && sudo docker exec z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()"
 2>/dev/null && echo "forwarder listening" && echo "" && echo "=== /backup restoration ===" && sudo docker exec z_sandbox_db mkdir -p /backup && sudo docker cp
 /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md z_sandbox_db:/backup/RESTORE_RUNBOOK.md && sudo docker exec z_sandbox_db ls /backup/

 10/10. The address gate satisfied, cascade cleared. Step 8 — Backend pytest (expect 5293; fresh volume — the class-O first-run caveat may apply per the doc):


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q 2>&1 | tail -3

 My ad-hoc invocation tripped a fixture (wrong settings module — my error, not the suite's). Rerunning m2 with the exact suite invocation and capturing the tracebacks to file:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest tests/security/test_mypy_slice_p235.py --tb=long > /tmp/p235_full.log 2>&1; grep -n "m2\|m1" /tmp/p235_full.log | head -6 && sed -n '/_____
 TestTheMypySliceP235.test_m2/,/^_\{10,\}/p' /tmp/p235_full.log | head -30

 Verifying the fix clears both p235 rows, then the full suite rerun (which will also reveal the other 2 first-run failures):


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q tests/security/test_mypy_slice_p235.py 2>&1 | tail -2

 Both green. Full suite rerun, capturing everything:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/pytest_p317_r2.log 2>&1; echo "EXIT=$?"; grep -E "^FAILED|passed|failed" /tmp/pytest_p317_r2.log | tail -6

 Confirmed: dubious ownership — git refuses /repo under uid 65534. Both a1 and p97 get container-side env repairs (git's safe.directory via GIT_CONFIG_*, a strong SECRET_KEY override for
 the production-profile import). Testing the trio with all repairs:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q \
   tests/security/test_populated_upgrade_drill_p313.py \
   tests/security/test_csp_enforced_p97.py \
   tests/security/test_p313_audit_register_p314.py \
   tests/security/test_mypy_slice_p235.py 2>&1 | tail -3 

 15/15 with the three repairs. Full suite with the complete repaired env:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/pytest_p317_r3.log 2>&1; echo "EXIT=$?"; tail -2 /tmp/pytest_p317_r3.log && grep -c "^FAILED" /tmp/pytest_p317_r3.log || true

---

z_sandbox Full Purge → Rebuild → Re-Test Cycle — Round Report (2026-12-27, HEAD 19488037)

 What landed since the last rebuild (P311–P317, 7 waves)

 Backend 5238 → 5293, web 1394 → 1395, e2e 86, badge 6774. Rung v1.2.103 (P312 statutory-evidence RESTRICT + P316 apportionment-provenance CHECK). Production code genuinely changed (29
 files, +1082: GST services, exceptions, settings, schema, initdb chain) + web schemas — the rebuild was warranted.

 The cycle

 ┌───────────────────┬──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Step              │ Result                                                                                                                                                               │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Pre-purge backup  │ Old v1.2.101 dump preserved host-side (/home/pete/backups/z_sandbox_archive/, MD5-verified) — it dies with down -v and must NOT be replayed into a v1.2.103 volume   │
 │ mirror            │                                                                                                                                                                      │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Purge             │ down -v — containers, both volumes, network all removed                                                                                                              │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Rebuild           │ build --no-cache + up -d --wait — 4/4 healthy; first boot verified v1.2.103, P312 rung family checked both DBs, census 48/158 both                                   │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ §8a repairs       │ R2's real contract holds (/usr/bin/psql vacated + authoring symlink present — psql resolving via /usr/lib/postgresql/17/bin is the designed posture per the          │
 │                   │ Dockerfile's own comment; my earlier command -v proxy was the wrong check); R1 forwarder applied; /backup restored                                                   │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Sanity check      │ 10/10 after two script repairs (classes V, W below)                                                                                                                  │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backend pytest    │ 5293 / 0 / 0 (13m22s) — exact manifest match                                                                                                                         │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Web vitest        │ 1395 / 0 (169 files) — exact manifest match                                                                                                                          │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Tunnel            │ Health 200; demo login 200 with both cookies; agent-browser: UI login → hydrated dashboard → reload stays authed (Category R confirmed in the rebuilt image)         │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Fresh snapshot    │ v1.2.103 baseline dump (20261227_083704 = latest.sql): demo user present, 316 policies (158×2)                                                                       │
 ├───────────────────┼──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ External verdict  │ --sanity-only: ALL GREEN 4/4                                                                                                                                         │
 └───────────────────┴──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

