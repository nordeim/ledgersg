 Starting the cycle. Survey first:


 $ cd /home/project/Ledger-SG && echo "=== commits since the tested HEAD aa4da32f ===" && git log --oneline aa4da32f..HEAD | head -8 && echo "" && echo "=== current HEAD + tree ===" && git
 log --oneline -1 && git status --short | grep -v "^??" || echo "(tracked tree clean)" && echo "" && echo "=== manifest ===" && python3 -c "import json;
 m=json.load(open('scripts/status_manifest.json')); print('backend', m.get('backend'), '| web_unit', m.get('web_unit'), '| e2e', m.get('e2e'), '| badge', m.get('badge_total'), '|
 generated', m.get('generated_at'), '| wave', m.get('wave'))" && echo "" && echo "=== schema rung ===" && git diff aa4da32f..HEAD --stat -- apps/backend/database_schema.sql | tail -2 &&
 grep -m1 "Version:" apps/backend/database_schema.sql (timeout 15s)

 ... (80 earlier lines, ctrl+o to expand)

 === schema rung ===
  apps/backend/database_schema.sql | 139 ++++++++++++++++++++++++++++++++++++---
  1 file changed, 129 insertions(+), 10 deletions(-)
 -- ║   Version:    1.2.108

 P330–P335 landed — the biggest wave yet: backend 5386 → 5750, web 1469 → 1506 (189 files), e2e 86 → 92, badge 7348. Rung v1.2.108 (P332: the populated-database reload guard + IGDS
 constraint + audit-INSERT revoke), and P332's container-lane probes are baked into this build. Checking the baked surfaces:

 The compose file changed (P335's Origin-arm note — statically verified only by the owner, no daemon). Checking its diff before rebuilding — this cycle will verify it live:


 $ cd /home/project/Ledger-SG && git diff aa4da32f..HEAD -- docker/docker-compose-z-dev-sandbox.yml | grep -E "^[+-]" | grep -v "^[+-][+-]" | head -25 (timeout 30s)

 ... (20 earlier lines, ctrl+o to expand)
 +#     GUARD — a load over a populated database refuses unless
 +#     `-v ledgersg_force_reload=1`; initdb loads FRESH databases only and
 +#     is unaffected. A STALE volume (an older schema rung) is flagged by
 +#     the health probes / the runner's census gate: apply the current
 +#     rung host-side (python3 scripts/apply_p332_rung.py, both databases)

 Compose change is comment-only (the P332 guard note + the PG version note retirement) — no functional impact. Steps 1–2 — mirror check + purge:


 $ sudo docker exec z_sandbox_db md5sum /backup/z_sandbox_pg_dumpall_latest.sql && md5sum /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && cd
 /home/project/Ledger-SG/docker && sudo env \
   Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
   Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
   Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
   Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
   NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
   Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
   Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
   docker compose -f docker-compose-z-dev-sandbox.yml down -v 2>&1 | tail -4 && sudo docker ps -a --filter "name=z_sandbox" --format "{{.Names}}" | head -4; echo "(empty = purged)" && sudo
 docker volume ls --format "{{.Name}}" | grep -i "z-dev" || echo "(no volumes)" (timeout 180s)

 ... (3 earlier lines, ctrl+o to expand)
  Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removing
  Network ledgersg-z-dev-sandbox_default Removed
  Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed
 (empty = purged)
 (no volumes)

 Step 3 — Rebuild + Up:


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

 z_sandbox_web         Up 14 seconds (healthy)
 z_sandbox_api         Up 21 seconds (healthy)
 z_sandbox_redis       Up About a minute (healthy)
 z_sandbox_db          Up About a minute (healthy)

 Step 4 — Verification battery (rung v1.2.108, the P332 probes, census):

 $ echo "=== schema rung (expect 1.2.108) ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT version FROM core.schema_rung_history ORDER BY applied_at DESC
 LIMIT 1" && echo "" && echo "=== first-boot chain (P332 probes + done line) ===" && sudo docker logs z_sandbox_db 2>&1 | grep -E "P332|IGDS|audit|done — both" | tail -6 && echo "" && echo
 "=== census both DBs ===" && for db in ledgersg_dev test_ledgersg_dev; do echo -n "$db: "; sudo docker exec z_sandbox_db psql -U ledgersg -d $db -tAc "SELECT (SELECT count(*) FROM
 information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%') || '/' || (SELECT count(*) FROM pg_policies
 WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit'))"; done && echo "" && echo "=== §8a: R2/K + forwarder + /backup ===" && sudo docker exec z_sandbox_api sh
 -c 'test -e /usr/bin/psql && echo "R2 broken" || echo "R2 holds"; test -x /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo "class K holds"' && sudo docker exec -d -e
 Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py && sleep 2 && sudo docker exec z_sandbox_api python3 -c "import
 socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null && echo "forwarder listening" && sudo docker exec z_sandbox_db mkdir -p /backup && sudo docker cp
 /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md z_sandbox_db:/backup/RESTORE_RUNBOOK.md && echo "/backup restored" (timeout 180s)

 ... (20 earlier lines, ctrl+o to expand)
 === §8a: R2/K + forwarder + /backup ===
 R2 holds
 class K holds
 forwarder listening
 /backup restored

 v1.2.108 verified at first boot (full rung chain incl. P331/P332), census 48/158, repairs applied. Step 5 — Sanity check:


 $ cd /home/project/Ledger-SG && python3 docs/z_sandbox_sanity_check.py 2>&1 | tail -5 (timeout 300s)

 [PASS] Receive payment (POST /api/v1/{org_id}/banking/payments/receive/) — payment created id=0fc3f592-8ea7-4c6c-a3d6-578fc293a82a
   [PASS] List GST returns (GET /api/v1/{org_id}/gst/returns/) — 0 GST return(s) listed

 Total: 10 steps, 10 passed, 0 failed
 RESULT: PASS — all sanity-check steps succeeded.

 10/10 first-run. Step 6 — Backend pytest (expect 5750):


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/pytest_p335_r1.log 2>&1; echo "EXIT=$?"; tail -2 /tmp/pytest_p335_r1.log && grep -cE "^(FAILED|ERROR)" /tmp/pytest_p335_r1.log ||
 true (timeout 2400s)

 EXIT=0
 -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
 ========== 5743 passed, 7 skipped, 175 warnings in 837.16s (0:13:57) ===========
 0

 5743 + 7 skipped — the P335 commit message predicted exactly this ("a bare-shell first run's 5740/3/7 was invocation environment, not code" — ours: 0F/7S). The owner's "documented
 zero-skip recipe" is the key. Finding it:

 $ cd /home/project/Ledger-SG && grep -n -B3 -A15 "zero-skip" apps/backend/TESTING.md | head -40 (timeout 15s)

 (no output)

 $ cd /home/project/Ledger-SG && grep -rln "zero-skip recipe" docs/*.md docs/*.SKILL.md ledgersg_SKILL.md 2>/dev/null | head -3; grep -rn "5750/0/0" apps/backend/TESTING.md
 docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md 2>/dev/null | head -3 (timeout 30s)

 docs/REMEDIATION_PLAN_2026-12-30_P335.md

 $ cd /home/project/Ledger-SG && grep -n -B5 -A25 "zero-skip recipe" docs/REMEDIATION_PLAN_2026-12-30_P335.md | head -50 (timeout 15s)

 ... (26 earlier lines, ctrl+o to expand)
 166-- **The drawer's safe-area inset (WEB L-8, the registered half):**
 167-  `env(safe-area-inset-bottom)` is `0` unless the pages opt into
 168-  `viewport-fit=cover` — a layout decision for every fixed/sticky
 169-  surface (the header and both sidebars), and measurable only on a
 170-  real iOS device. Not applied: a no-op class would record a fix that

 The recipe: PG_BIN + PGPASSWORD — the missing env pair (the P320-era PG_BIN directory seam + psql auth for the rung scripts). Adding to the invocation and rerunning:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -e PG_BIN=/usr/lib/postgresql/17/bin -e PGPASSWORD=ledgersg_secret_to_change \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/pytest_p335_r2.log 2>&1; echo "EXIT=$?"; tail -2 /tmp/pytest_p335_r2.log && grep -cE "^(FAILED|ERROR)" /tmp/pytest_p335_r2.log ||
 true (timeout 2400s)

 EXIT=1
 FAILED tests/security/test_era_pre_flight_p306.py::TestTheEraGateVerdictsP306::test_t7_the_live_ledger_bearing_pair_answers_exit_3
 =========== 3 failed, 5747 passed, 123 warnings in 950.32s (0:15:50) ===========
 3

 7 skips cleared, but the PG_BIN activation un-skipped 3 rows in the era pre-flight family that now fail. Examining:


 $ cd /home/project/Ledger-SG && grep "^FAILED" /tmp/pytest_p335_r2.log && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -e PG_BIN=/usr/lib/postgresql/17/bin -e PGPASSWORD=ledgersg_secret_to_change \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q --tb=short tests/security/test_era_pre_flight_p306.py 2>&1 | grep -E "^E |FAILED|passed|failed" | head -12 (timeout 900s)

 ... (1 earlier lines, ctrl+o to expand)
 FAILED tests/security/test_apply_family_alignment_p295.py::TestTheSharedGateModule::test_f1c_the_wrapper_proceeds_on_a_newer_rung
 FAILED tests/security/test_era_pre_flight_p306.py::TestTheEraGateVerdictsP306::test_t7_the_live_ledger_bearing_pair_answers_exit_3
 E   PermissionError: [Errno 13] Permission denied: '/usr/lib/postgresql/17/bin'
 FAILED tests/security/test_era_pre_flight_p306.py::TestTheEraGateVerdictsP306::test_t7_the_live_ledger_bearing_pair_answers_exit_3
 ========================= 1 failed, 49 passed in 0.56s =========================

 The 3 failures share a root: PermissionError: [Errno 13] Permission denied: '/usr/lib/postgresql/17/bin' — the unprivileged uid can't traverse that path. Checking the directory perms and
 the test's access pattern:


 $ echo "=== perms on the path chain (as uid 65534) ===" && sudo docker exec -u 65534:65534 z_sandbox_api ls -ld /usr/lib/postgresql /usr/lib/postgresql/17 /usr/lib/postgresql/17/bin 2>&1
 && sudo docker exec -u 65534:65534 z_sandbox_api ls /usr/lib/postgresql/17/bin/ 2>&1 | head -3 && echo "" && echo "=== the failing test's code ===" && cd /home/project/Ledger-SG && grep -n
 -B5 -A20 "def test_t7_the_live_ledger_bearing" apps/backend/tests/security/test_era_pre_flight_p306.py | head -35 (timeout 60s)

 ... (30 earlier lines, ctrl+o to expand)
 284-        env["PGPASSWORD"] = env.get("PGPASSWORD", "ledgersg_secret_to_change")
 285-        with pytest.raises(SystemExit) as excinfo:
 286-            mod.era_gated_databases(
 287-                ["ledgersg_dev", "test_ledgersg_dev"],
 288-                psql,

 My error: PG_BIN is the psql binary path, not the directory (the test execs it directly; the seam's dual tolerance passes file-shaped values verbatim). Correcting and rerunning the family:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD=ledgersg_secret_to_change \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q tests/security/test_era_pre_flight_p306.py tests/security/test_apply_family_alignment_p295.py 2>&1 | tail -3 (timeout 900s)

 .........                                                                [100%]

 ============================== 80 passed in 0.61s ==============================

 Family green. Full suite with the corrected recipe:


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
   -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD=ledgersg_secret_to_change \
   -w /repo/apps/backend \
   z_sandbox_api /opt/venv/bin/python -m pytest -q > /tmp/pytest_p335_r3.log 2>&1; echo "EXIT=$?"; tail -2 /tmp/pytest_p335_r3.log && grep -cE "^(FAILED|ERROR)" /tmp/pytest_p335_r3.log ||
 true (timeout 2400s)

 EXIT=0
 -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
 ================ 5750 passed, 123 warnings in 952.92s (0:15:52) ================
 0

 5750 / 0 / 0 — exact manifest match, zero skips. Baking the two recipe lines into the runner + doc §8 (new category), then web vitest:


 edit /home/project/Ledger-SG/docker/run_z_sandbox_tests.sh

      ...
  381     -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
  382     -e TEST_PG_HOST=127.0.0.1 \
  383     -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
  384     -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
 +385     -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD="$Z_SANDBOX_DB_PASSWORD" \
  385     z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee "$LOG_DIR/backend-pytest.log" | tail -3
  386   pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  387   [ "$tee_rc" = 0 ] || { echo "FATAL: backend evidence log unwritable" >&2; RESULTS+=("backend: FAIL (evidence log)"); }
  388   [ "$rc" = 0 ] && RESULTS+=("backend: PASS") || { RESULTS+=("backend: FAIL (exit $rc)"); summarize_failures backend-pytest "$rc"; }
      ...



 edit /home/project/Ledger-SG/docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md

       ...
   294   -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
   295   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   296   -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \
   297   -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
 + 298   -e PG_BIN=/usr/lib/postgresql/17/bin/psql -e PGPASSWORD=ledgersg_secret_to_change \
   298   -w /repo/apps/backend \
   299   z_sandbox_api \
   300   /opt/venv/bin/python -m pytest -q
   301 ```
       ...
   314 ```
   315
   316 Expected baseline at `90095249` (post-runbook): **5124 passed / 0 failed / 0 skipped** — the P298 manifest count, observed exactly on 2026-12-25. Without the runbook the same
 invocation answers **43 failed / 5078 passed / 3 skipped** (the 3 skips are the psql-absent self-skip guards — §13's closing note). On a volume's FIRST-EVER suite run, class O's two
 residue-dependent rows may fail once — the second consecutive run covers them (the P51 discipline). Historical: the raw mirror run at `0086835c` without code fixes gave **5018 passed, 91
 failed, 3 skipped** — see §13 for that round's breakdown.
   317
 + 319 **2026-12-30 addendum (the full-rebuild round at HEAD `81002a58`, manifest 5750 backend / 1506 web / 92 e2e / badge 7348):** the invocation above gains the zero-skip recipe's two
 lines — `-e PG_BIN=<the psql BINARY path, NOT the directory>` + `-e PGPASSWORD=<the db password>`. Without them the era/apply live-psql families answer **7 skipped** (the self-skip guards'
 PG_BIN default is the authoring rootless path, absent in-container) and the suite lands at 5743+7S; with a DIRECTORY-shaped PG_BIN the rows RUN but answer `PermissionError: [Errno 13]`
 (executing a directory) — the file-shaped value is required (`/usr/lib/postgresql/17/bin/psql`; the seam's dual tolerance passes file-shaped values verbatim). Verified: **5750 / 0 / 0**
 with the corrected lines. Both lines are carried by the runner.
 + 320
   318 **2026-12-27 addendum (the full-rebuild round at HEAD `19488037`, manifest 5293 backend / 1395 web / 86 e2e / badge 6774):** the invocation above — now carrying the two new env lines
 (classes T and U below) — answered **5293 passed / 0 failed / 0 skipped** on the freshly-rebuilt, freshly-initdb'd volume (schema rung **v1.2.103**, census 48/158 both DBs). Three
 standing-posture notes from this round: (1) **class O is RETIRED** — the fresh volume's FIRST-EVER run passed the p295 residue rows outright (the TEST_PG_HOST seam family now owns those
 DSNs); the second-run ritual is no longer needed; (2) the host repo must carry **`apps/backend/.env`** (gitignored, verbatim from `.env.example`, class X) or the p308 substrate-env row
 answers 1 skipped and the suite lands one short; (3) the two new env lines are carried by `docker/run_z_sandbox_tests.sh` too — the runner and the §8 invocation stay in step.
   319
   320 Pitfalls (all hit this round):
   321 - **`DJANGO_SETTINGS_MODULE` left at `development`** → `STATIC_ROOT` read-only error in `_static_root_present`. Fix: override to `config.settings.testing`.
       ...

 Adding the category-Y row to the §14 table, then web vitest:


 edit /home/project/Ledger-SG/docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md

       ...
   740 | U | git dubious ownership under uid 65534 | drill `SystemExit: 2` — `fatal: detected dubious ownership in repository at '/repo'` | the p313 populated-upgrade drill shells `git -C
 /repo show` in the unprivileged posture; safe.directory refuses foreign-owned repos | test_populated_upgrade_drill_p313 a1 (1) | Invocation | `-e GIT_CONFIG_COUNT=1 -e
 GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo`; carried by §8 + the runner |
   741 | V | full-tax-invoice supplier-address gate vs the sanity script | sanity check: Approve 400 (address required >S$1,000) → Receive payment cascades on the DRAFT | the P310 IRAS arm;
 the script's org carries no address; create-payload address is a silent no-op (UPDATE-only fields) | §18 sanity steps 8-9 | Script fix | step 5 rides `PATCH /api/v1/{org_id}/` with
 `address_line_1` (the substrate bootstrap's own canonical shape) |
   742 | W | sanity script planted-hash drift | `invalid_credentials` forever after any DEMO_PASSWORD change | the script planted a FIXED pbkdf2 literal while logging in with DEMO_PASSWORD;
 the naive dynamic helper derived over decoded salt bytes (Django derives over `salt.encode()`) | §18 sanity step 2 + tunnel login | Script fix | `_django_password_hash(DEMO_PASSWORD)`
 upserted each run; reset the failed-login counter when re-seeding; canonical password `demo1234pass` |
   743 | X | .env contingency lane (standing host posture) | `SKIPPED — no sandbox .env — the contingency lane` (p308); suite lands one short | the p308 substrate-env row requires the
 native-sandbox convention file `apps/backend/.env`; fresh checkouts carry none | test_pg_seam_completeness_p308 (1 skip) | Host posture | `cp apps/backend/.env.example apps/backend/.env`
 (gitignored) — once per checkout |
 + 744 | Y | the zero-skip recipe's PG_BIN/PGPASSWORD pair (2026-12-30) | era/apply live-psql families answer 7 SKIPPED without the pair; with a DIRECTORY-shaped PG_BIN they run but answer
 `PermissionError: [Errno 13] Permission denied` (executing a directory) | the psql self-skip guards default to the authoring rootless binary path, absent in-container; the guards exec the
 PG_BIN value directly — a directory is unexecutable | test_era_pre_flight_p306 t7 + test_apply_family_alignment_p295 f1b/f1c (7 skips or 3F between the two wrong shapes) | Invocation | `-e
 PG_BIN=/usr/lib/postgresql/17/bin/psql` (the BINARY — the seam's dual tolerance passes file-shaped values verbatim) + `-e PGPASSWORD=<db password>`; carried by §8 + the runner |
   744
   745 **To add a new pitfall:** append a row to this table and a numbered subsection under §13, following the same format (Error → Root cause → Affected tests → Workaround).
   746
   747 ---
       ...



 $ cd /home/project/Ledger-SG && sudo docker exec -w /repo/apps/web z_sandbox_web npx vitest run > /tmp/web_vitest_p335.log 2>&1; echo "WEB_EXIT=$?"; tail -4 /tmp/web_vitest_p335.log
 (timeout 1200s)

 WEB_EXIT=0
       Tests  1506 passed (1506)
    Start at  12:26:49
    Duration  308.19s (transform 12.02s, setup 50.50s, import 110.94s, tests 453.30s, environment 246.32s)

 1506 / 0 — both suites exact. Step 8 — External verification:


 $ curl -s -o /dev/null -w "api health: %{http_code}\n" https://ledgersg-api.jesspete.shop/api/v1/health/ && curl -s -o /dev/null -w "web root: %{http_code} -> %{redirect_url}\n"
 https://ledgersg.jesspete.shop/ && curl -s -D /tmp/lh.txt -o /dev/null -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H "Content-Type: application/json" -d
 '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' -w "login: %{http_code}\n" && grep -c "session_hint=1" /tmp/lh.txt | xargs -I{} echo "session_hint: present" (timeout 60s)

 api health: 200
 web root: 307 -> https://ledgersg.jesspete.shop/dashboard
 login: 200
 session_hint: present

 agent_browser args=["open","https://ledgersg.jesspete.shop/login"] timeoutMs=60000
 {
   "targetId": "20F6EFE287DEE7F4AC44232A45C5F736",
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

 UI verified (reload holds, badge clean, 8 nav links hydrated). Step 9 — Fresh v1.2.108 snapshot + mirror + final verdict:


 $ echo "=== fresh snapshot at the v1.2.108 baseline ===" && sudo docker exec z_sandbox_db sh -c 'pg_dumpall -U ledgersg > /backup/z_sandbox_pg_dumpall_$(date +%Y%m%d_%H%M%S).sql' &&
 TS=$(sudo docker exec z_sandbox_db sh -c 'ls -t /backup/ | grep -E "pg_dumpall_[0-9]" | head -1') && echo "snapshot: $TS" && sudo docker exec z_sandbox_db sh -c "cp /backup/$TS
 /backup/z_sandbox_pg_dumpall_latest.sql" && echo "" && echo "=== integrity: rung + demo user + policies ===" && sudo docker exec z_sandbox_db sh -c "grep -m1 '1.2.108'
 /backup/z_sandbox_pg_dumpall_latest.sql" && sudo docker exec z_sandbox_db sh -c "grep -c 'demo@ledgersg.sg' /backup/z_sandbox_pg_dumpall_latest.sql" && sudo docker exec z_sandbox_db sh -c
 "grep -c 'CREATE POLICY' /backup/z_sandbox_pg_dumpall_latest.sql" && echo "" && echo "=== host mirror ===" && sudo docker cp z_sandbox_db:/backup/z_sandbox_pg_dumpall_latest.sql
 /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && sudo chown pete:pete /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && sudo docker exec
 z_sandbox_db md5sum /backup/z_sandbox_pg_dumpall_latest.sql && md5sum /home/pete/backups/z_sandbox_current/z_sandbox_pg_dumpall_latest.sql && echo "" && cd /home/project/Ledger-SG &&
 python3 docs/z_sandbox_pg_complete_database_recovery.py --sanity-only 2>&1 | grep -E "VERDICT" && sudo docker ps --format "table {{.Names}}\t{{.Status}}" | grep z_sandbox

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
