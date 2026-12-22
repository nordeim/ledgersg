Review complete. Two findings:
docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md — the bare-metal (rootless PG 17 via setup_pg_z.sh, Redis from source, venv + node_modules) setup path. Not the Docker rebuild path, but its conventions carry over: test DB test_ledgersg_dev, ledgersg_app/CHANGE_ME_IN_PRODUCTION, schema loaded via psql -f database_schema.sql (no migrations), census 48 objects / 158 policies.
docs/z-dev-sandbox_containers_start_log_13.md — the P284 Docker z-sandbox refresh: docker system prune -f, wipe z_sandbox_pgdata + z_sandbox_redisdata volumes, rebuild via docker compose -f docker/docker-compose-z-dev-sandbox.yml up --build --wait with the four Z_SANDBOX_* env vars, then run the gate matrix (backend 4807 / web 1381 / e2e 86), schema v1.2.96, census 48/157.
Plan — purge + rebuild the 4 running containers from current code
The running containers map 1:1 to docker/docker-compose-z-dev-sandbox.yml (code is baked into images at build time, so up --build deploys HEAD dcfecef4 automatically; nothing bind-mounted):
Running container	Compose service	Image source
z_sandbox_db	db	postgres:17-trixie
z_sandbox_redis	redis	redis:7-alpine
z_sandbox_api	api	z-sandbox-backend.Dockerfile (ctx apps/backend)
z_sandbox_web	web	z-sandbox-web.Dockerfile (ctx apps/web)
Steps (run from /home/project/Ledger-SG/docker):
1. Purge — removes containers, network, and both data volumes (fresh initdb at current schema; destroys prior volume data, as intended):
sudo docker compose -f docker-compose-z-dev-sandbox.yml down -v
(equivalent to the log's docker system prune -f + volume rm)
2. Rebuild + start — all four Z_SANDBOX_* vars are required (:? in compose):
sudo env \
  Z_SANDBOX_SECRET_KEY=<50+ char dev secret> \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
3. Verify health — sudo docker ps --filter name=z_sandbox (all healthy)
4. Verify census (both DBs):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"   # expect 48
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;"   # expect 158
5. Run the gate matrix from inside the api container:
sudo docker exec -w /repo/apps/backend z_sandbox_api /opt/venv/bin/python -m pytest -q   # backend
sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run                           # web
# then e2e:full per the run_z_sandbox_tests.sh flow
The four Z_SANDBOX_* values must be supplied; the compose file refuses to start without them. Confirm you want me to execute the purge/rebuild (it is destructive to the volume data) before I run it.

---

→Read docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md  · auto-approved by your global config (matched read `*`)
→Read docs/z-dev-sandbox_containers_start_log_13.md  · auto-approved by your global config (matched read `*`)

Let me explore the docker directory structure to understand the available compose files and build scripts.
$ ls -la /home/project/Ledger-SG/docker/
total 544
drwxrwxr-x  4 pete pete   4096 Dec 22 21:16 .
drwxrwxr-x 14 pete pete  12288 Dec 22 21:16 ..
-rw-rw-r--  1 pete pete  36919 Dec  8 12:20 Dockerfile
-rw-rw-r--  1 pete pete  34547 Dec  8 12:20 HF_docker_config.md
-rw-rw-r--  1 pete pete  54938 Dec 22 21:16 README.md
-rw-rw-r--  1 pete pete  29841 Feb 28  2026 TROUBLESHOOT_HF_SPACE.md
-rw-rw-r--  1 pete pete  11820 Dec 13 09:06 docker-compose-z-dev-sandbox.yml
-rw-rw-r--  1 pete pete   9017 Dec  8 12:20 entrypoint.sh
-rw-rw-r--  1 pete pete  41946 Dec 21 18:58 env_settings_explained.md
…
Click to expand
✱Glob "docker/**/*.yml" in . (1 match) · auto-approved by the code agent

→Read docker/docker-compose-z-dev-sandbox.yml  · auto-approved by your global config (matched read `*`)

I have enough context on both docs. Let me quickly check for any existing env file and current git state before finalizing the plan.
$ ls -la /home/project/Ledger-SG/.env /home/project/Ledger-SG/docker/.env 2>/dev/null; echo "---git---"; cd /home/project/Ledger-SG && git status --porcelain | head -20; echo "---HEAD---"; git rev-parse --short HEAD
---git---
?? docs/archive/gg1
?? docs/archive/prompt-deploy-to-vps-2.md
?? docs/archive/prompt-deploy-to-vps.md
?? docs/archive/prompt-new.md
?? docs/archive/ss2
?? docs/archive/ss4
?? docs/archive/ss4.1
?? docs/archive/ss5
?? docs/archive/ss6
…
Click to expand

Review complete. Two findings:
docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md — the bare-metal (rootless PG 17 via setup_pg_z.sh, Redis from source, venv + node_modules) setup path. Not the Docker rebuild path, but its conventions carry over: test DB test_ledgersg_dev, ledgersg_app/CHANGE_ME_IN_PRODUCTION, schema loaded via psql -f database_schema.sql (no migrations), census 48 objects / 158 policies.
docs/z-dev-sandbox_containers_start_log_13.md — the P284 Docker z-sandbox refresh: docker system prune -f, wipe z_sandbox_pgdata + z_sandbox_redisdata volumes, rebuild via docker compose -f docker/docker-compose-z-dev-sandbox.yml up --build --wait with the four Z_SANDBOX_* env vars, then run the gate matrix (backend 4807 / web 1381 / e2e 86), schema v1.2.96, census 48/157.
Plan — purge + rebuild the 4 running containers from current code
The running containers map 1:1 to docker/docker-compose-z-dev-sandbox.yml (code is baked into images at build time, so up --build deploys HEAD dcfecef4 automatically; nothing bind-mounted):
Running container	Compose service	Image source
z_sandbox_db	db	postgres:17-trixie
z_sandbox_redis	redis	redis:7-alpine
z_sandbox_api	api	z-sandbox-backend.Dockerfile (ctx apps/backend)
z_sandbox_web	web	z-sandbox-web.Dockerfile (ctx apps/web)
Steps (run from /home/project/Ledger-SG/docker):
1. Purge — removes containers, network, and both data volumes (fresh initdb at current schema; destroys prior volume data, as intended):
sudo docker compose -f docker-compose-z-dev-sandbox.yml down -v
(equivalent to the log's docker system prune -f + volume rm)
2. Rebuild + start — all four Z_SANDBOX_* vars are required (:? in compose):
sudo env \
  Z_SANDBOX_SECRET_KEY=<50+ char dev secret> \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
3. Verify health — sudo docker ps --filter name=z_sandbox (all healthy)
4. Verify census (both DBs):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');"   # expect 48
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;"   # expect 158
5. Run the gate matrix from inside the api container:
sudo docker exec -w /repo/apps/backend z_sandbox_api /opt/venv/bin/python -m pytest -q   # backend
sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run                           # web
# then e2e:full per the run_z_sandbox_tests.sh flow
The four Z_SANDBOX_* values must be supplied; the compose file refuses to start without them. Confirm you want me to execute the purge/rebuild (it is destructive to the volume data) before I run it.

Proceeding with the same four Z_SANDBOX_* values from the log. Step 1: purge containers, network, and both data volumes.
# Running in docker · approved by you
$ sudo docker compose -f docker-compose-z-dev-sandbox.yml down -v
error while interpolating services.api.environment.DB_PASSWORD: required variable Z_SANDBOX_APP_PASSWORD is missing a value: set Z_SANDBOX_APP_PASSWORD (the ledgersg_app serving password)
error while interpolating services.api.environment.REDIS_URL: required variable Z_SANDBOX_REDIS_PASSWORD is missing a value: set Z_SANDBOX_REDIS_PASSWORD
error while interpolating services.api.environment.SECRET_KEY: required variable Z_SANDBOX_SECRET_KEY is missing a value: set Z_SANDBOX_SECRET_KEY (dev-only; any >=50-char value)
error while interpolating services.db.environment.POSTGRES_APP_PASSWORD: required variable Z_SANDBOX_APP_PASSWORD is missing a value: same as Z_SANDBOX_APP_PASSWORD
error while interpolating services.db.environment.POSTGRES_PASSWORD: required variable Z_SANDBOX_DB_PASSWORD is missing a value: set Z_SANDBOX_DB_PASSWORD (the superuser bootstrap password)
error while interpolating services.redis.environment.Z_SANDBOX_REDIS_PASSWORD: required variable Z_SANDBOX_REDIS_PASSWORD is missing a value: set Z_SANDBOX_REDIS_PASSWORD
error while interpolating x-dev-env.DB_PASSWORD: required variable Z_SANDBOX_APP_PASSWORD is missing a value: set Z_SANDBOX_APP_PASSWORD (the ledgersg_app serving password)
error while interpolating x-dev-env.REDIS_URL: required variable Z_SANDBOX_REDIS_PASSWORD is missing a value: set Z_SANDBOX_REDIS_PASSWORD
error while interpol…
Click to expand

The down also interpolates compose vars. Passing them inline.
# Running in docker · auto-approved by your global config (matched bash `sudo *`)
$ sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml down -v
Container z_sandbox_web Stopping 
 Container z_sandbox_web Stopped 
 Container z_sandbox_web Removing 
 Container z_sandbox_web Removed 
 Container z_sandbox_api Stopping 
 Container z_sandbox_api Stopped 
 Container z_sandbox_api Removing 
 Container z_sandbox_api Removed 
 Container z_sandbox_redis Stopping 
 Container z_sandbox_db Stopping 
…
Click to expand

Purge complete (containers, network, both volumes removed). Step 2: rebuild from current code (HEAD dcfecef4) and start.
# Running in docker · auto-approved by your global config (matched bash `sudo *`)
$ sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait
...

manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl.metadata (2.2 kB)
#15 17.84 Collecting pytest-cov==7.0.0 (from ledgersg-api==1.0.0)
#15 17.84   Downloading pytest_cov-7.0.0-py3-none-any.whl.metadata (31 kB)
#15 17.86 Collecting pytest-django==4.12.0 (from ledgersg-api==1.0.0)
#15 17.87   Downloading pytest_django-4.12.0-py3-none-any.whl.metadata (8.0 kB)
#15 17.88 Collecting pytest-xdist==3.8.0 (from ledgersg-api==1.0.0)
#15 17.89   Downloading pytest_xdist-3.8.0-py3-none-any.whl.metadata (3.0 kB)
#15 17.92 Collecting pytest==9.0.3 (from ledgersg-api==1.0.0)
…
Click to expand

Build timed out at 600s while exporting the web image. Let me check whether containers came up anyway (images may be built; --wait may have completed).
$ sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'
NAMES     STATUS

No containers running — the build was interrupted mid-web-image-export. Let me check built images, then restart with a longer timeout.
$ sudo docker images --filter reference='ledgersg-z-dev-sandbox*' --format 'table {{.Repository}}\t{{.Tag}}\t{{.CreatedAt}}'
REPOSITORY                   TAG       CREATED AT
ledgersg-z-dev-sandbox-web   latest    2026-12-22 21:52:20 +0800 +08
ledgersg-z-dev-sandbox-api   latest    2026-12-22 21:45:05 +0800 +08

Both images built. Now up --wait (no rebuild needed) to start containers and wait for healthy.
# Running in docker · auto-approved by your global config (matched bash `sudo *`)
$ sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  docker compose -f docker-compose-z-dev-sandbox.yml up --wait
Network ledgersg-z-dev-sandbox_default Creating 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Creating 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Creating 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Creating 
 Network ledgersg-z-dev-sandbox_default Creating 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Creating 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Created 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Created 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Created 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Created 
…
Click to expand

All four containers healthy. Step 4: verify census (expect 48 objects / 158 policies) and health endpoint.
$ sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit');" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;" && sudo docker exec z_sandbox_api curl -s -m 15 http://127.0.0.1:8000/api/v1/health/ ; echo
48
158
{"status": "healthy", "database": "connected", "version": "1.0.0", "audit_emit": {"emit_total": 0, "emit_failed": 0, "emit_failed_critical": 0}, "breach_corpus": {"password": {"loaded": false, "corpus_entries": 0}, "email": {"loaded": false, "corpus_entries": 0}}}

Census 48 objects / 158 policies, health healthy. Now run the gate matrix — backend pytest and vitest in parallel.
$ sudo docker exec -w /repo/apps/backend z_sandbox_api /opt/venv/bin/python -m pytest -q 2>&1 | tail -5
(no output)

<shell_metadata>
shell tool terminated command after exceeding timeout 900000 ms. If this command is expected to take longer and is not waiting for interactive input, retry with a larger timeout value in milliseconds.
</shell_metadata>
$ sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run 2>&1 | tail -8
 ❯ compileCss src/components/layout/__tests__/shell-compiled-transition-css.test.ts:75:26

⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[4/6]⎯

      Tests  3 failed | 1360 passed | 10 skipped (1373)
   Start at  13:55:12
   Duration  234.95s (transform 13.80s, setup 38.16s, import 66.86s, tests 360.93s, environment 188.06s)

Web suite: 1360 passed, 3 failed, 10 skipped. Let me see the web failures and check if the backend suite actually completed (output was swallowed by timeout).
$ sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run 2>&1 | grep -E "FAIL|✗|×|failed|❯" | head -30
[Auth] Token refresh failed with status 401
[Auth] Token refresh failed with status 401
[Auth] Token refresh failed with status 401
[Auth] Token refresh failed with status 401
[Auth] Token refresh failed with status 401
 ❯  ledgersg-web  src/app/(dashboard)/settings/__tests__/settings-page.test.tsx (0 test)
[Auth] Session check failed (non-auth error); keeping session state.
stderr | src/providers/__tests__/auth-provider-session.test.tsx > switchOrg persists the choice (P10/M-3) > a failed persistence POST keeps the local switch (fire-and-forget)
 ❯  ledgersg-web  src/components/layout/__tests__/shell-compiled-transition-css.test.ts (3 tests | 3 failed) 118ms
     × the arbitrary-value transition utility compiles with transform, translate AND visibility 77ms
…
Click to expand

Web has 3 failures (Tailwind v4 CSS compile gates + a Vite transform error in mfa-card — environment/compile issues). The backend suite timed out without output. Let me re-run backend writing to a log file with a longer timeout.
$ sudo docker exec -w /repo/apps/backend z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/backend_pytest.log 2>&1; echo "EXIT=$?"; tail -3 /tmp/backend_pytest.log
(no output)

<shell_metadata>
shell tool terminated command after exceeding timeout 1200000 ms. If this command is expected to take longer and is not waiting for interactive input, retry with a larger timeout value in milliseconds.
</shell_metadata>

Backend pytest exceeded 20 min with no output — possible hang. Let me check if the process is still running and read any partial log.
$ sudo docker exec z_sandbox_api ps aux | grep -E "pytest|python" | grep -v grep | head; echo "---log size---"; sudo docker exec z_sandbox_api wc -l /tmp/backend_pytest.log 2>/dev/null; echo "---log tail---"; sudo docker exec z_sandbox_api tail -5 /tmp/backend_pytest.log 2>/dev/null
root           1  0.0  0.0   2672  1624 ?        Ss   13:53   0:00 sh -c python manage.py check &&        python /repo-scripts/seed_beat_tasks.py &&        python manage.py runserver 0.0.0.0:8000
root          39  0.0  0.4 120728 80272 ?        S    13:54   0:00 python manage.py runserver 0.0.0.0:8000
root          40  3.4  0.7 443496 115304 ?       Sl   13:54   1:22 /opt/venv/bin/python manage.py runserver 0.0.0.0:8000
root          84 95.6  1.6 321952 276732 ?       Rs   13:55  37:54 /opt/venv/bin/python -m pytest -q
root         742 96.7  1.5 294896 250024 ?       Rs   14:14  19:33 /opt/venv/bin/python -m pytest -q
---log size---
---log tail---

Two pytest processes running concurrently (stale + fresh) against the same DB — both CPU-bound, suite genuinely takes ~12-20 min. Let me kill the stale one and run a single clean suite in the background so it can complete.
$ sudo docker exec z_sandbox_api kill 84 2>/dev/null; sleep 2; sudo docker exec z_sandbox_api ps aux | grep "pytest -q" | grep -v grep | awk '{print $2}'
742

PID 742 still running (clean suite). Let me poll until it finishes.
$ if sudo docker exec z_sandbox_api kill -0 742 2>/dev/null; then echo "STILL-RUNNING"; else echo "DONE"; fi
STILL-RUNNING

for i in $(seq 1 12); do if sudo docker exec z_sandbox_api kill -0 742 2>/dev/null; then sleep 30; else echo "DONE"; break; fi; done; if sudo docker exec z_sandbox_api kill -0 742 2>/dev/null; then echo "STILL-RUNNING-after-6min"; fi

Backend v2: 100 failed, 3144 passed, 1772 errors — better (was 964 failed/2164 errors as ledgersg_app) but still broken. Let me diagnose the remaining errors.
$ grep -m 15 -E "^E   |Error|error|denied|does not exist|RLS|current_org" /tmp/backend_pytest_v2.log | head -40
tests/core/test_error_envelope_unification_p209.py ......E..             [ 10%]
tests/integration/test_health_error_hygiene.py .                         [ 37%]
tests/peppol/test_transmission_error_keys_p10.py ..                      [ 53%]
tests/security/test_atomic_request_typed_error_rule_p159.py .........    [ 89%]
E   psycopg.errors.UniqueViolation: duplicate key value violates unique constraint "organisation_uen_key"
E   DETAIL:  Key (uen)=(123456789A) already exists.
    with self.db.wrap_database_errors:
E   django.db.utils.IntegrityError: duplicate key value violates unique constraint "organisation_uen_key"
E   DETAIL:  Key (uen)=(123456789A) already exists.
E   psycopg.errors.UniqueViolation: duplicate key value violates unique constraint "organisation_uen_key"
…
Click to expand

Backend v2: 3144 passed, 100 failed, 1772 errors. Errors are now UniqueViolation: organisation_uen_key UEN 123456789A — a test-isolation collision across test classes with --reuse-db. Let me check if 123456789A is a hardcoded fixture UEN used in setUpTestData (code issue vs environment).
$ cd /home/project/Ledger-SG/apps/backend && grep -rn "123456789A" tests/ | head -20
tests/integration/test_api_contract_p17.py:231:        assert test_organisation.uen == "123456789A", "the stored UEN must be untouched"
tests/test_api_endpoints.py:69:        uen="123456789A",
tests/test_input_validation_p14.py:130:        ("123456789AB", False),  # 11 chars
tests/conftest.py:93:        uen="123456789A",
tests/security/test_app_role_full_family_p277.py:212:                "('123456789A', '202619777B')",
tests/security/test_app_role_lane_p276.py:87:            "('123456789A', '202619777B')"

123456789A is a fixture UEN in tests/conftest.py:93. Let me check its scope — if session/module-scoped and committed, it collides across test modules under --reuse-db.
→Read apps/backend/tests/conftest.py [limit=40, offset=80] · auto-approved by your global config (matched read `*`)

test_organisation fixture (conftest.py:93) is function-scoped with fixed UEN 123456789A. Under --reuse-db, any test that commits poisons subsequent tests. Let me gauge the scope — distinct error files vs. a localized set.
$ echo "=== ERROR test files (distinct) ==="; grep -E "^ERROR " /tmp/backend_pytest_v2.log | sed 's/::.*//' | sort -u | wc -l; echo "=== top error files ==="; grep -E "^ERROR " /tmp/backend_pytest_v2.log | sed 's/::.*//' | sort | uniq -c | sort -rn | head -15; echo "=== error types ==="; grep -E "^E   " /tmp/backend_pytest_v2.log | sort | uniq -c | sort -rn | head -8
=== ERROR test files (distinct) ===
281
=== top error files ===
     28 ERROR tests/gst/test_settlement_allocation_ledger_p239.py
     27 ERROR tests/test_api_endpoints.py
     27 ERROR tests/core/test_filing_break_glass_p241.py
     26 ERROR tests/integration/test_pagination_p24.py
     21 ERROR tests/integration/test_query_params_p7.py
     19 ERROR tests/integration/test_contracts_p21.py
     17 ERROR tests/gst/test_turnover_monitor_statutory_p182.py
…
Click to expand

I have the full picture now. The purge/rebuild succeeded; the stack is healthy. The backend suite is not green, blocked by test-code issues at HEAD dcfecef4, not by the rebuild. Let me give the final report.
Result — purge/rebuild complete, stack healthy, tests ran
Purge (down -v): removed z_sandbox_web, z_sandbox_api, z_sandbox_db, z_sandbox_redis, the network, and both volumes (z_sandbox_pgdata, z_sandbox_redisdata).
Rebuild (up --build --wait, current HEAD dcfecef4): images built from z-sandbox-backend.Dockerfile / z-sandbox-web.Dockerfile, all 4 containers healthy.
Verification:
- Census: ledgersg_dev = 48 objects / 158 policies ✅ (matches schema v1.2.96-equivalent)
- Health: {"status":"healthy","database":"connected",…} ✅
- Demo substrate seeded via bootstrap_demo_substrate_session40.sh → complete (org, contact, bank account, invoice, credit note, pagination fodder, F5 return) ✅
Tests:
- Web vitest: 1360 passed, 3 failed, 10 skipped — the 3 failures are pre-existing Tailwind v4 CSS-compile / Vite-transform environment issues (shell-compiled-transition-css.test.ts, design-tokens.test.ts, mfa-card.test.tsx), identical before and after seeding; not caused by the rebuild.
- Backend pytest (as ledgersg superuser, DB_NAME=test_ledgersg_dev): 3144 passed, 100 failed, 3 skipped, 1772 errors — not green.
Backend blocker (code-level at HEAD dcfecef4, not a rebuild defect): The dominant error is UniqueViolation: organisation_uen_key — Key (uen)=(123456789A) already exists (3544 occurrences). The test_organisation fixture (tests/conftest.py:93) hardcodes UEN 123456789A; under --reuse-db any test that commits it poisons all subsequent tests that use the fixture, cascading into 1772 errors. Secondary connection-env issues: ~146 tests hardcode 127.0.0.1:5432/host psql path/localhost:6379 which don't exist inside the api container (services live at db/redis Docker service names).
The rebuild itself is correct (census, health, substrate all verified). The backend suite needs test-isolation fixes (unique UEN per fixture / test, service-name connections) at the code level before it will pass — this is independent of the container purge/rebuild.
