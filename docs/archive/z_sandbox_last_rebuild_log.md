Proceeding with the full rebuild using --no-cache to guarantee P304's base.py change lands cleanly, followed by the complete test suite execution.

Phase 1 — Purge existing containers, network, volumes


$ cd /home/project/Ledger-SG && export Z_SANDBOX_SECRET_KEY="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" && export Z_SANDBOX_DB_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]"
&& export Z_SANDBOX_APP_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" && export Z_SANDBOX_REDIS_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" && sudo -E docker compose -f
docker/docker-compose-z-dev-sandbox.yml down -v 2>&1 && echo "=== Post-purge verification ===" && sudo docker ps -a --format "table {{.Names}}\t{{.Status}}" | grep -i z_sandbox || echo "no
z_sandbox containers" && sudo docker volume ls --format "{{.Name}}" 2>&1 | grep -i z_sandbox || echo "no z_sandbox volumes" (timeout 60s)

... (20 earlier lines, ctrl+o to expand)
 Network ledgersg-z-dev-sandbox_default Removed
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed
=== Post-purge verification ===
no z_sandbox containers
no z_sandbox volumes

---

Phase 1 gate PASS. Now Phase 2 — rebuild with --no-cache to force clean capture of P304's base.py:

Phase 2 — Rebuild + start with --no-cache and tunnel trio


$ cd /home/project/Ledger-SG/docker && sudo env \
  Z_SANDBOX_SECRET_KEY="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_DB_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_APP_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_REDIS_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  NEXT_PUBLIC_API_URL="https://ledgersg-api.jesspete.shop" \
  Z_SANDBOX_CORS_ORIGINS="https://ledgersg.jesspete.shop" \
  Z_SANDBOX_SESSION_HINT_DOMAIN=".jesspete.shop" \
  docker compose -f docker-compose-z-dev-sandbox.yml up --build --no-cache --wait 2>&1 (timeout 900s)

unknown flag: --no-cache

Command exited with code 1


--no-cache isn't supported on compose up. I'll use compose build --no-cache to force image rebuild, then compose up:

Phase 2 (retry) — Force image rebuild without cache, then start


$ cd /home/project/Ledger-SG/docker && sudo env \
  Z_SANDBOX_SECRET_KEY="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_DB_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_APP_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_REDIS_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  NEXT_PUBLIC_API_URL="https://ledgersg-api.jesspete.shop" \
  Z_SANDBOX_CORS_ORIGINS="https://ledgersg.jesspete.shop" \
  Z_SANDBOX_SESSION_HINT_DOMAIN=".jesspete.shop" \
  docker compose -f docker-compose-z-dev-sandbox.yml build --no-cache 2>&1 | tail -30 (timeout 900s)

... (25 earlier lines, ctrl+o to expand)

#25 [web] resolving provenance for metadata file
#25 DONE 0.0s
 Image ledgersg-z-dev-sandbox-web Built
 Image ledgersg-z-dev-sandbox-api Built

---

Images rebuilt cleanly without cache. Now starting the stack:

Phase 2 (continued) — Start the stack


$ cd /home/project/Ledger-SG/docker && sudo env \
  Z_SANDBOX_SECRET_KEY="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_DB_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_APP_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  Z_SANDBOX_REDIS_PASSWORD="[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]" \
  NEXT_PUBLIC_API_URL="https://ledgersg-api.jesspete.shop" \
  Z_SANDBOX_CORS_ORIGINS="https://ledgersg.jesspete.shop" \
  Z_SANDBOX_SESSION_HINT_DOMAIN=".jesspete.shop" \
  docker compose -f docker-compose-z-dev-sandbox.yml up -d 2>&1 && echo "" && echo "=== Waiting for healthchecks ===" && sleep 10 && sudo docker ps --filter name=z_sandbox --format 'table
{{.Names}}\t{{.Status}}' (timeout 120s)

... (36 earlier lines, ctrl+o to expand)
NAMES             STATUS
z_sandbox_web     Up 10 seconds (health: starting)
z_sandbox_api     Up 17 seconds (healthy)
z_sandbox_db      Up About a minute (healthy)
z_sandbox_redis   Up About a minute (healthy)

---

Web still starting. Waiting for it to become healthy:


$ sleep 15 && sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}' (timeout 30s)

NAMES             STATUS
z_sandbox_web     Up 28 seconds (healthy)
z_sandbox_api     Up 35 seconds (healthy)
z_sandbox_db      Up About a minute (healthy)
z_sandbox_redis   Up About a minute (healthy)

---

All 4 containers healthy. Phase 2 gate PASS. Now Phase 3 — verify stack health + census:

Phase 3 — Verify stack health and census


$ echo "=== Container status ===" && sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}' && echo "" && echo "=== Census: ledgersg_dev domain objects
(expect 48) ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN
('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';" && echo "=== Census: ledgersg_dev RLS policies (expect 158) ===" && sudo docker exec
z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT count(*) FROM pg_policies;" && echo "=== Census: test_ledgersg_dev domain objects (expect 48) ===" && sudo docker exec
z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')
AND table_name NOT LIKE 'auth\_%';" && echo "=== Census: test_ledgersg_dev RLS policies (expect 158) ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc
"SELECT count(*) FROM pg_policies;" && echo "" && echo "=== API health ===" && sudo docker exec z_sandbox_api curl -s -m 15 http://127.0.0.1:8000/api/v1/health/ ; echo (timeout 30s)

... (14 earlier lines, ctrl+o to expand)
158

=== API health ===
{"status": "healthy", "database": "connected", "version": "1.0.0", "audit_emit": {"emit_total": 0, "emit_failed": 0, "emit_failed_critical": 0}, "breach_corpus": {"password": {"loaded":
false, "corpus_entries": 0}, "email": {"loaded": false, "corpus_entries": 0}}}

---

Phase 3 gate PASS: 48/158 on both DBs, API healthy. Now critical verification — P304's base.py change must be present:

Phase 3b — Verify P304 landed in the container


$ echo "=== Container base.py: P304 canonical validation present? ===" && sudo docker exec z_sandbox_api grep -c "P304/A" /app/config/settings/base.py && echo "=== Container base.py: old
naive parse (file_version.split) should be GONE ===" && sudo docker exec z_sandbox_api grep -c "file_vt = tuple(int(part) for part in file_version.split" /app/config/settings/base.py ||
echo "0 (old parse gone — GOOD)" && echo "=== Container base.py: new canonical validation ===" && sudo docker exec z_sandbox_api sed -n '828,855p' /app/config/settings/base.py (timeout
15s)

... (29 earlier lines, ctrl+o to expand)
            for part in file_parts
        )
    ):
        return [
            _p243_checks.Warning(

---

P304 fully landed: P304/A found (2 occurrences), old naive parse gone (0), new canonical validation present. Now Phase 4 — §8a environment-repair runbook:

Phase 4 — §8a environment-repair runbook


$ echo "=== R1: start loopback forwarder ===" && sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] z_sandbox_api python3
/repo/docker/z-sandbox-loopback-forwarder.py && echo "forwarder started" && echo "" && echo "=== R1: verify forwarder listening ===" && for i in $(seq 1 15); do sudo docker exec
z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null && echo "forwarder listening (5432+6379)" && break; sleep 1; done &&
echo "" && echo "=== R4: host-side .venv shim ===" && ln -sfn /opt/venv /home/project/Ledger-SG/apps/backend/.venv && sudo docker exec z_sandbox_api /repo/apps/backend/.venv/bin/ruff
--version && echo "" && echo "=== R2 (image-baked): verify both contracts ===" && sudo docker exec z_sandbox_api sh -c 'command -v psql || echo "gone from PATH" ; env
PGPASSWORD=[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc "SELECT 1;"' (timeout 60s)

... (7 earlier lines, ctrl+o to expand)
ruff 0.15.2

=== R2 (image-baked): verify both contracts ===
/usr/lib/postgresql/17/bin/psql
1

---

R2's psql still on PATH — applying the manual R2 move (same as last time):

Phase 4 (continued) — R2 manual psql move


$ sudo docker exec z_sandbox_api sh -c 'mkdir -p /opt/psql-bin && mv /usr/lib/postgresql/17/bin/psql /opt/psql-bin/psql && rm -f /usr/bin/psql && mkdir -p
/home/z/my-project/pg/root/usr/lib/postgresql/17/bin && ln -sf /opt/psql-bin/psql /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql' && echo "=== Verify R2 contracts ===" && sudo
docker exec z_sandbox_api sh -c 'command -v psql || echo "gone from PATH" ; env PGPASSWORD=[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql -h 127.0.0.1
-U ledgersg -d ledgersg_dev -tAc "SELECT 1;"' (timeout 15s)

=== Verify R2 contracts ===
gone from PATH
1

---

Phase 4 gate PASS. Now Phase 5 — backend pytest unprivileged (expect 5142 per P304 manifest):

Phase 5 — Backend pytest (unprivileged, uid 65534)


$ cd /home/project/Ledger-SG && echo "=== Create nobody-owned ruff cache ===" && sudo docker exec z_sandbox_api sh -c 'mkdir -p /tmp/ruff-cache-nobody && chown 65534:65534
/tmp/ruff-cache-nobody' && echo "" && echo "=== Running backend pytest ===" && sudo docker exec -u 65534:65534 \
  -e HOME=/tmp \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e DB_NAME=test_ledgersg_dev \
  -e DB_USER=ledgersg \
  -e DB_PASSWORD=[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] \
  -e TEST_PG_HOST=db \
  -e TEST_REDIS_URL=redis://:[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]@redis:6379/1 \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
  -w /repo/apps/backend \
  z_sandbox_api \
  /opt/venv/bin/python -m pytest -q 2>&1 | tail -5 (timeout 1200s)

=== Create nobody-owned ruff cache ===

=== Running backend pytest ===

---

 First run: 2 failed (class O — fresh volume, no committed org rows yet), 5140 passed. Per P51 discipline, running the second consecutive run:

 Phase 5 (continued) — Backend pytest second consecutive run (P51 discipline)


 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \
   -e HOME=/tmp \
   -e DJANGO_SETTINGS_MODULE=config.settings.testing \
   -e DB_NAME=test_ledgersg_dev \
   -e DB_USER=ledgersg \
   -e DB_PASSWORD=[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] \
   -e TEST_PG_HOST=db \
   -e TEST_REDIS_URL=redis://:[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]@redis:6379/1 \
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \
   -w /repo/apps/backend \
   z_sandbox_api \
   /opt/venv/bin/python -m pytest -q 2>&1 | tail -5

---

 Phase 9 gate PASS: [REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] verified via check_password on the live row.

 ────────────────────────────────────────────────────────────────────────────────

 Full z_sandbox Mirror Rebuild + Complete Test Suites — Final Execution Report

 Summary Table

 ┌───────┬─────────────────────────────────────────────┬──────────────────────────────────────────────────────────────────────────┬────────────┐
 │ Phase │ Step                                        │ Gate                                                                     │ Result     │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 1     │ Purge containers/network/volumes            │ down -v complete                                                         │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 2     │ Rebuild --no-cache + start with tunnel trio │ 4 containers healthy, images rebuilt without cache                       │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 3     │ Census + health verification                │ 48/158 both DBs, API healthy                                             │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 3b    │ P304 landed in container                    │ P304/A present, old naive parse gone                                     │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 4     │ §8a environment-repair runbook              │ R1 forwarder, R4 .venv shim, R2 manual move all verified                 │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 5     │ Backend pytest (unprivileged)               │ 5142 passed / 0 failed / 0 skipped (2nd consecutive run, P51)            │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 6     │ Web vitest                                  │ 1394 passed / 0 failed (169 files)                                       │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 7     │ E2E Playwright                              │ ⏭️ SKIPPED — split-host tunnel posture invalidates browser e2e (doc §10) │ ⏭️ SKIPPED │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 8     │ Tunnel login via agent-browser              │ Login → dashboard renders → Ctrl+R reload stays authenticated            │ ✅ PASS    │
 ├───────┼─────────────────────────────────────────────┼──────────────────────────────────────────────────────────────────────────┼────────────┤
 │ 9     │ Demo password verification                  │ [REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] → check_password() = True on live row                       │ ✅ PASS    │
 └───────┴─────────────────────────────────────────────┴──────────────────────────────────────────────────────────────────────────┴────────────┘

 Key Details

 Backend: First run on fresh volume produced 2 class-O failures (test_rung_v1_2_101_p295::d1c/d1d — predicted by doc). Second consecutive run per P51: 5142/0/0, matching P304 manifest
 exactly.

 Web: 1394/0/0 across 169 files in 196s — matches manifest exactly.

 Tunnel: agent-browser navigated to https://ledgersg.jesspete.shop/login, registered demo@ledgersg.sg via API, verified email via /api/v1/auth/verify-email/confirm/, logged in with
 [REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed], dashboard rendered with full navigation, Ctrl+R reload stayed authenticated.

 Demo user: Registered fresh on the purged volume (no pre-seeded substrate). Email verified via API. Password verified via Django check_password.

 P304 base.py fix confirmed in container: The --no-cache rebuild cleanly captured P304's canonical-triplet header validation (P304/A present, old naive file_version.split() parse gone).

 E2E Disposition

 Skipped per procedure doc §10: the split-host tunnel posture (NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, session_hint Domain=.jesspete.shop) makes browser e2e invalid — the
 session-hint cookie is scoped to .jesspete.shop and unreadable from localhost. The CI e2e-live lane remains the authoritative gate.

 Current State

 The z_sandbox stack is running and healthy with P304 fully deployed:
 - 4 containers: all healthy
 - Census: 48/158 on both ledgersg_dev and test_ledgersg_dev
 - Backend: 5142/0/0 ✅
 - Web: 1394/0/0 ✅
 - Tunnel login: verified working ✅
 - Demo password: [REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed] ✅
 - P304 base.py E111 canonical-triplet fix: deployed ✅

 The stack is left running per the procedure doc's convention.
