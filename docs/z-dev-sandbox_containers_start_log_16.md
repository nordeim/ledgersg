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

 The update serializer takes address_line_1/address_line_2 (UPDATE-only — line 882). Applying the canonical P310 fix shape to the sanity script's step 5 (the PATCH rides the set-default     
 step, keeping the 10-step contract):                                                                                                                                                         

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/docs/z_sandbox_sanity_check.py                                                                                                                                  
                                                                                                                                                                                              
      ...                                                                                                                                                                                     
  415             resp = self._api("POST", "/api/v1/auth/set-default-org/", {"org_id": self.org_id})                                                                                          
  416             if resp.status_code not in (200, 204):                                                                                                                                      
  417                 self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:200]}", resp.status_code)                                                                               
  418                 return                                                                                                                                                                  
 -419             self.record(name, True, f"default org set to {self.org_id}", resp.status_code)                                                                                              
 +419             # The full-tax-invoice gate (>S$1,000 incl. GST) requires the                                                                                                               
 +420             # supplier's address; the OrganisationCreateSerializer takes no                                                                                                             
 +421             # address fields (UPDATE-only) — land it through the org PATCH,                                                                                                             
 +422             # the same idempotent shape the substrate bootstrap's step-2                                                                                                                
 +423             # rides. Without it the approve step answers the typed 400 and                                                                                                              
 +424             # the receive-payment step cascades (allocation refuses DRAFT).                                                                                                             
 +425             patch = self._api(                                                                                                                                                          
 +426                 "PATCH", f"/api/v1/{self.org_id}/", {"address_line_1": "1 Raffles Place, Singapore"}                                                                                    
 +427             )                                                                                                                                                                           
 +428             if patch.status_code != 200:                                                                                                                                                
 +429                 self.record(                                                                                                                                                            
 +430                     name, False,                                                                                                                                                        
 +431                     f"address PATCH HTTP {patch.status_code}: {patch.text[:200]}",                                                                                                      
 +432                     patch.status_code,                                                                                                                                                  
 +433                 )                                                                                                                                                                       
 +434                 return                                                                                                                                                                  
 +435             self.record(                                                                                                                                                                
 +436                 name, True,                                                                                                                                                             
 +437                 f"default org set to {self.org_id} + supplier address landed",                                                                                                          
 +438                 resp.status_code,                                                                                                                                                       
 +439             )                                                                                                                                                                           
  420         except Exception as exc:  # noqa: BLE001                                                                                                                                        
  421             self.record(name, False, f"{type(exc).__name__}: {exc}")                                                                                                                    
  422                                                                                                                                                                                         
  423     # ── step 6: create contact ───────────────────────────────────────                                                                                                                 
      ...                                                                                                                                                                                     
                                                                                                                                                                                              

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && python3 docs/z_sandbox_sanity_check.py 2>&1 | tail -14

 The tests-scope mypy follows imports into production code (the findings list includes apps/gst/services/period_lock.py). Hunting the +1: running the exact ratchet mypy in-container,        
 filtering for environment-shaped errors (import resolution):                                                                                                                                 

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && grep -n "TESTS_SCOPE\s*=\|SCOPE\s*=\|MYPY_EXCLUDE\s*=" scripts/mypy_ratchet.py && echo "" && sudo docker exec -u 65534:65534 -e HOME=/tmp -e                 
 MYPY_CACHE_DIR=/tmp/mypy-cache -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e TEST_PG_HOST=db \                                                
   -w /repo/apps/backend z_sandbox_api /opt/venv/bin/python -m mypy tests 2>&1 > /tmp/mypy_tests_full.log; grep -c " error: " /tmp/mypy_tests_full.log; grep " error: "                       
 /tmp/mypy_tests_full.log | grep -iE "import|cannot find|module" | head -10 

 Found the +1 — a real code finding: apps/gst/services/period_lock.py:80 — a bool assigned to a variable inferred as QuerySet[GSTReturn, GSTReturn]. One defect causing both p235 rows.       
 Examining the code and its history:                                                                                                                                                          

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && sed -n '70,95p' apps/backend/apps/gst/services/period_lock.py && echo "" && echo "=== blame on line 80 ===" && git blame -L 78,84                            
 apps/backend/apps/gst/services/period_lock.py --porcelain 2>/dev/null | grep -E "^[0-9a-f]{40}|author " | head -6 && git log --oneline -1 -S "is_locked" --                                  
 apps/backend/apps/gst/services/period_lock.py | head -2

 The defect: P314's 8dbe7e37 added locked = locked.exists() — reassigning a bool onto a QuerySet-typed variable. This violates the project's own mypy strict doctrine ("the pin may never     
 move up — fix the regressions"), and it's the root of both p235 rows. The honest fix is at source — split the variable. The change is runtime-equivalent and the tests read from the live    
 /repo mount (mypy resolved apps/gst/services/period_lock.py relative to the repo, per the error path):                                                                                       

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/apps/backend/apps/gst/services/period_lock.py                                                                                                                   
                                                                                                                                                                                              
     ...                                                                                                                                                                                      
  68     window is BY DEFINITION the window being corrected (its lock must                                                                                                                    
  69     never block its own reversal; every other covering row still                                                                                                                         
  70     refuses the date).                                                                                                                                                                   
  71     """                                                                                                                                                                                  
 -72     locked = GSTReturn.objects.filter(                                                                                                                                                   
 +72     locked_returns = GSTReturn.objects.filter(                                                                                                                                           
  73         org_id=org_id,                                                                                                                                                                   
  74         status__in=("FILED", "AMENDED"),                                                                                                                                                 
  75         period_start__lte=the_date,                                                                                                                                                      
  76         period_end__gte=the_date,                                                                                                                                                        
  77     )                                                                                                                                                                                    
  78     if exclude_return_id is not None:                                                                                                                                                    
 -79         locked = locked.exclude(id=exclude_return_id)                                                                                                                                    
 -80     locked = locked.exists()                                                                                                                                                             
 +79         locked_returns = locked_returns.exclude(id=exclude_return_id)                                                                                                                    
 +80     locked = locked_returns.exists()                                                                                                                                                     
  81                                                                                                                                                                                          
  82     if locked:                                                                                                                                                                           
  83         raise ValidationError(                                                                                                                                                           
  84             f"The period containing {the_date} is GST-locked: an F5 return "                                                                                                             
     ...                                                                                                                                                                                      
                                                                                                                                                                                              

 Verifying the fix clears both p235 rows, then the full suite rerun (which will also reveal the other 2 first-run failures):                                                                  

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && sudo docker exec -u 65534:65534 \                                                                                                                            
   -e HOME=/tmp -e DJANGO_SETTINGS_MODULE=config.settings.testing \                                                                                                                           
   -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change \                                                                                                
   -e TEST_PG_HOST=db -e TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \                                                                                                   
   -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -w /repo/apps/backend \                                                                                                                           
   z_sandbox_api /opt/venv/bin/python -m pytest -q tests/security/test_mypy_slice_p235.py 2>&1 | tail -2

 All three roots now clear:                                                                                                                                                                   
                                                                                                                                                                                              
 1. a2b — my rename broke a source-shape pin: the test asserts 'locked = locked.exclude(id=exclude_return_id)' appears verbatim in period_lock.py. My fix must satisfy both mypy and the pin  
    family.                                                                                                                                                                                   
 2. p97 CSP — P310's key-custody denylist correctly refuses the container's known-default SECRET_KEY when the test imports the production profile. Environment-shaped — needs a strong key in 
    the exec env.                                                                                                                                                                             
 3. a1 drill — SystemExit: 2 from git — almost certainly the dubious-ownership refusal under uid 65534 against /repo.                                                                         
                                                                                                                                                                                              
 Reading a2b's full pin set before reshaping the fix:                                                                                                                                         

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && grep -n -B3 -A30 "def test_a2b" apps/backend/tests/security/test_p313_audit_register_p314.py | head -60

 The pin family is exactly two asserts, one verbatim-line requirement. Reshaping the fix to satisfy both mypy and the pin — keep locked as the QuerySet, give the boolean its own name:       

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/apps/backend/apps/gst/services/period_lock.py                                                                                                                   
                                                                                                                                                                                              
     ...                                                                                                                                                                                      
  68     window is BY DEFINITION the window being corrected (its lock must                                                                                                                    
  69     never block its own reversal; every other covering row still                                                                                                                         
  70     refuses the date).                                                                                                                                                                   
  71     """                                                                                                                                                                                  
 -72     locked_returns = GSTReturn.objects.filter(                                                                                                                                           
 +72     locked = GSTReturn.objects.filter(                                                                                                                                                   
  73         org_id=org_id,                                                                                                                                                                   
  74         status__in=("FILED", "AMENDED"),                                                                                                                                                 
  75         period_start__lte=the_date,                                                                                                                                                      
  76         period_end__gte=the_date,                                                                                                                                                        
  77     )                                                                                                                                                                                    
  78     if exclude_return_id is not None:                                                                                                                                                    
 -79         locked_returns = locked_returns.exclude(id=exclude_return_id)                                                                                                                    
 -80     locked = locked_returns.exists()                                                                                                                                                     
 +79         locked = locked.exclude(id=exclude_return_id)                                                                                                                                    
 +80     is_locked = locked.exists()                                                                                                                                                          
  81                                                                                                                                                                                          
 -82     if locked:                                                                                                                                                                           
 +82     if is_locked:                                                                                                                                                                        
  83         raise ValidationError(                                                                                                                                                           
  84             f"The period containing {the_date} is GST-locked: an F5 return "                                                                                                             
  85             "covering it has already been filed. Corrections must go through "                                                                                                           
  86             "the F5 amendment flow, not back-dated postings."                                                                                                                            
     ...

 Verifying the period_lock shape satisfies a2b + both p235 rows, and diagnosing the drill's git exit 2 in the unprivileged posture:                                                           

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && echo "=== git as uid 65534 against /repo ===" && sudo docker exec -u 65534:65534 -w /repo z_sandbox_api git log --oneline -1 2>&1 | head -3 && echo "" &&    
 echo "=== what does a1 actually shell? ===" && grep -n -B5 -A15 "def test_a1_the_baseline_resolves" apps/backend/tests/security/test_populated_upgrade_drill_p313.py | head -30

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

 The runner's pytest leg needs the two new exports. Applying surgically:                                                                                                                      

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/docker/run_z_sandbox_tests.sh                                                                                                                                   
                                                                                                                                                                                              
      ...                                                                                                                                                                                     
  379     -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \                                                                                                                                           
  380     -e DJANGO_SETTINGS_MODULE=config.settings.testing \                                                                                                                                 
  381     -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody \                                                                                                                                          
  382     -e TEST_PG_HOST=127.0.0.1 \                                                                                                                                                         
 +383     -e SECRET_KEY=pytest-container-strong-secret-key-override-0123456789abcdef0123456789abcdefXYZ \                                                                                     
 +384     -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \                                                                                              
  383     z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee "$LOG_DIR/backend-pytest.log" | tail -3                                                                            
  384   pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}                                                                                                            
  385   [ "$tee_rc" = 0 ] || { echo "FATAL: backend evidence log unwritable" >&2; RESULTS+=("backend: FAIL (evidence log)"); }                                                                
  386   [ "$rc" = 0 ] && RESULTS+=("backend: PASS") || { RESULTS+=("backend: FAIL (exit $rc)"); summarize_failures backend-pytest "$rc"; }                                                    
      ...

 1395 / 0 — web green. Now the external tunnel verification (the sanity check seeded demo@ledgersg.sg into the fresh DB):                                                                     

                                                                                                                                                                                              
 $ echo "=== external health ===" && curl -s -o /dev/null -w "%{http_code}\n" https://ledgersg-api.jesspete.shop/api/v1/health/ && echo "=== demo login through the tunnel ===" && curl -s -D 
 /tmp/login_headers.txt -o /tmp/login_body.txt -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H "Content-Type: application/json" -d                                           
 '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' -w "\nHTTP=%{http_code}\n" && grep -i "set-cookie" /tmp/login_headers.txt | head -2 && python3 -c "import json;                     
 d=json.load(open('/tmp/login_body.txt')); print('access token len:', len(d.get('access_token','')))"

 401 — the sanity script's seeded password differs. Checking what it plants:                                                                                                                  

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && grep -n -B3 -A8 "app_user\|password\|pbkdf2\|make_password" docs/z_sandbox_sanity_check.py | grep -iE "password|insert into core.app_user|update             
 core.app_user" | head -8

 $ cd /home/project/Ledger-SG && grep -n "DEMO_PASSWORD\s*=\|DEMO_EMAIL\s*=\|PASSWORD_DEFAULT\s*=" docs/z_sandbox_sanity_check.py | head -4 && sed -n '178,182p'                              
 docs/z_sandbox_sanity_check.py 

 The sanity script seeds the OLD canonical DemoPass123456!; the UAT convention since the tunnel era is demo1234pass. Aligning the script and re-running (idempotent — the upsert resets the   
 password):                                                                                                                                                                                   

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/docs/z_sandbox_sanity_check.py                                                                                                                                  
                                                                                                                                                                                              
      ...                                                                                                                                                                                     
   55 DB_USER_DEFAULT = "ledgersg"                                                                                                                                                            
   56 DB_PASSWORD_DEFAULT = "ledgersg_secret_to_change"                                                                                                                                       
   57                                                                                                                                                                                         
   58 DEMO_EMAIL = "demo@ledgersg.sg"                                                                                                                                                         
 - 59 DEMO_PASSWORD = "DemoPass123456!"   # 13 chars, satisfies min_length=12                                                                                                                 
 + 59 DEMO_PASSWORD = "demo1234pass"   # 12 chars, satisfies min_length=12 (the tunnel-UAT canonical)                                                                                         
   60 DEMO_FULL_NAME = "Demo Operator"                                                                                                                                                        
   61 DEMO_ORG_NAME = "Demo Organisation"                                                                                                                                                     
   62 DEMO_ORG_UEN = "DEMO12345A"                                                                                                                                                             
   63                                                                                                                                                                                         
      ...                         

 9 failures cascading from login — likely the failed-login lockout from my wrong-password attempts, or something deeper. Diagnosing:                                                          

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && echo "=== demo user lockout state ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT failed_login_attempts, locked_until,   
 is_active, email_verified_at IS NOT NULL FROM core.app_user WHERE email='demo@ledgersg.sg'" && echo "" && echo "=== sanity script's API base ===" && grep -n "api_base\|API_BASE\|base_url"  
 docs/z_sandbox_sanity_check.py | head -5 && echo "" && python3 docs/z_sandbox_sanity_check.py 2>&1 | grep -E "Login|FAIL" | head -4

 failed_login_attempts=3 but not locked; login still refuses. Verifying the stored hash directly and reading the script's INSERT password param:                                              

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && sudo docker exec z_sandbox_api /opt/venv/bin/python -c "                                                                                                     
 import os, django                                                                                                                                                                            
 os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings.development')                                                                                                                
 django.setup()                                                                                                                                                                               
 from django.contrib.auth.hashers import check_password                                                                                                                                       
 from apps.core.models import AppUser                                                                                                                                                         
 u = AppUser.objects.using('default').get(email='demo@ledgersg.sg')                                                                                                                           
 print('demo1234pass:', check_password('demo1234pass', u.password))                                                                                                                           
 print('DemoPass123456!:', check_password('DemoPass123456!', u.password))                                                                                                                     
 print('attempts:', u.failed_login_attempts, 'locked_until:', u.locked_until)                                                                                                                 
 " && echo "" && sed -n '160,178p' docs/z_sandbox_sanity_check.py

 Confirmed — the script plants a fixed hash literal of the old password. The honest fix: derive the hash from DEMO_PASSWORD at runtime (stdlib pbkdf2 in Django's encoder format), so the     
 seeded hash and the login password can never drift again:                                                                                                                                    

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/docs/z_sandbox_sanity_check.py                                                                                                                                  
                                                                                                                                                                                              
      ...                                                                                                                                                                                     
   56 DB_PASSWORD_DEFAULT = "ledgersg_secret_to_change"                                                                                                                                       
   57                                                                                                                                                                                         
   58 DEMO_EMAIL = "demo@ledgersg.sg"                                                                                                                                                         
   59 DEMO_PASSWORD = "demo1234pass"   # 12 chars, satisfies min_length=12 (the tunnel-UAT canonical)                                                                                         
 + 60                                                                                                                                                                                         
 + 61                                                                                                                                                                                         
 + 62 def _django_password_hash(password: str, iterations: int = 1_200_000) -> str:                                                                                                           
 + 63     """pbkdf2_sha256 in Django's encoder format, stdlib-only (the                                                                                                                       
 + 64     script runs on hosts without the backend venv; planted hash and                                                                                                                     
 + 65     DEMO_PASSWORD can never drift apart again — the pre-fix shape                                                                                                                       
 + 66     planted a fixed literal while the login step read DEMO_PASSWORD,                                                                                                                    
 + 67     so any password change failed login silently)."""                                                                                                                                   
 + 68     salt = secrets.token_bytes(12)                                                                                                                                                      
 + 69     digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)                                                                                                         
 + 70     return "pbkdf2_sha256$%d$%s$%s" % (                                                                                                                                                 
 + 71         iterations,                                                                                                                                                                     
 + 72         base64.b64encode(salt).decode(),                                                                                                                                                
 + 73         base64.b64encode(digest).decode(),                                                                                                                                              
 + 74     )                                                                                                                                                                                   
   60 DEMO_FULL_NAME = "Demo Operator"                                                                                                                                                        
   61 DEMO_ORG_NAME = "Demo Organisation"                                                                                                                                                     
   62 DEMO_ORG_UEN = "DEMO12345A"                                                                                                                                                             
   63                                                                                                                                                                                         
      ...                                                                                                                                                                                     
  182                     RETURNING id                                                                                                                                                        
  183                     """,                                                                                                                                                                
  184                     (                                                                                                                                                                   
  185                         DEMO_EMAIL,                                                                                                                                                     
 -186                         "pbkdf2_sha256$1200000$ryGkC05Fn8FM7Hp86U3xvg$4ZQ6xVN+HxqUlUuATiagfu6RoPWGoRn16Dh0ajOZzeA=",                                                                    
 +201                         _django_password_hash(DEMO_PASSWORD),                                                                                                                           
  187                         DEMO_FULL_NAME,                                                                                                                                                 
  188                     ),                                                                                                                                                                  
  189                 )                                                                                                                                                                       
  190                 user_row = cur.fetchone()                                                                                                                                               
      ...

 $ cd /home/project/Ledger-SG && head -50 docs/z_sandbox_sanity_check.py | grep -n "^import\|^from" | head -8 && python3 -c "                                                                 
 import ast, sys                                                                                                                                                                              
 src = open('docs/z_sandbox_sanity_check.py').read()                                                                                                                                          
 tree = ast.parse(src)                                                                                                                                                                        
 imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]                                                                                                         
 names = set()                                                                                                                                                                                
 for n in imports:                                                                                                                                                                            
     if isinstance(n, ast.Import): names.update(a.name.split('.')[0] for a in n.names)                                                                                                        
     else: names.add(n.module.split('.')[0])                                                                                                                                                  
 print('imports:', sorted(names))                                                                                                                                                             
 print('secrets present:', 'secrets' in names, '| hashlib present:', 'hashlib' in names, '| base64 present:', 'base64' in names)                                                              
 " 

 Adding the missing stdlib imports:                                                                                                                                                           

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/docs/z_sandbox_sanity_check.py                                                                                                                                  
                                                                                                                                                                                              
      ...                                                                                                                                                                                     
   37                                                                                                                                                                                         
   38 from __future__ import annotations                                                                                                                                                      
   39                                                                                                                                                                                         
   40 import argparse                                                                                                                                                                         
 + 41 import base64                                                                                                                                                                           
 + 42 import hashlib                                                                                                                                                                          
   41 import json                                                                                                                                                                             
 + 44 import secrets                                                                                                                                                                          
   42 import sys                                                                                                                                                                              
   43 import uuid                                                                                                                                                                             
   44 from dataclasses import dataclass                                                                                                                                                       
   45 from typing import Any                                                                                                                                                                  
      ...                   

 $ cd /home/project/Ledger-SG && echo "=== reset the lockout counter (the runner's unlock idiom) ===" && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "UPDATE          
 core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg' RETURNING failed_login_attempts" && echo "" && python3 docs/z_sandbox_sanity_check.py 2>&1 |     
 tail -14

 Verifying the stored hash directly, and reading the api's own log for the login request:                                                                                                     

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && sudo docker exec z_sandbox_api /opt/venv/bin/python -c "                                                                                                     
 import os, django                                                                                                                                                                            
 os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings.development')                                                                                                                
 django.setup()                                                                                                                                                                               
 from django.contrib.auth.hashers import check_password                                                                                                                                       
 from apps.core.models import AppUser                                                                                                                                                         
 u = AppUser.objects.using('default').get(email='demo@ledgersg.sg')                                                                                                                           
 print('demo1234pass:', check_password('demo1234pass', u.password))                                                                                                                           
 print('attempts:', u.failed_login_attempts, 'locked_until:', u.locked_until, 'active:', u.is_active)                                                                                         
 " 2>&1 | grep -E "demo1234pass|attempts" && echo "" && sudo docker logs z_sandbox_api --since 3m 2>&1 | grep -iE "login|invalid|auth" | tail -6 

 The hash STILL didn't update — the upsert must be behind an "if not exists" guard. Reading the full user block:                                                                              

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && sed -n '175,215p' docs/z_sandbox_sanity_check.py

 My helper's encoding is wrong — Django's check_password computes pbkdf2 over the salt string's bytes (the stored field as-is), not the decoded raw bytes. Fixing the helper to match         
 Django's encoder exactly:                                                                                                                                                                    

                                                                                                                                                                                              
 edit /home/project/Ledger-SG/docs/z_sandbox_sanity_check.py                                                                                                                                  
                                                                                                                                                                                              
      ...                                                                                                                                                                                     
   66     """pbkdf2_sha256 in Django's encoder format, stdlib-only (the                                                                                                                       
   67     script runs on hosts without the backend venv; planted hash and                                                                                                                     
   68     DEMO_PASSWORD can never drift apart again — the pre-fix shape                                                                                                                       
   69     planted a fixed literal while the login step read DEMO_PASSWORD,                                                                                                                    
 - 70     so any password change failed login silently)."""                                                                                                                                   
 - 71     salt = secrets.token_bytes(12)                                                                                                                                                      
 - 72     digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)                                                                                                         
 + 70     so any password change failed login silently). Django's                                                                                                                             
 + 71     check_password derives the digest over the SALT STRING's own                                                                                                                        
 + 72     bytes (salt.encode()), so the salt must feed pbkdf2 exactly as it                                                                                                                   
 + 73     is stored in the format field."""                                                                                                                                                   
 + 74     salt = base64.b64encode(secrets.token_bytes(12)).decode()                                                                                                                           
 + 75     digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)                                                                                                
   73     return "pbkdf2_sha256$%d$%s$%s" % (                                                                                                                                                 
   74         iterations,                                                                                                                                                                     
 - 75         base64.b64encode(salt).decode(),                                                                                                                                                
 + 78         salt,                                                                                                                                                                           
   76         base64.b64encode(digest).decode(),                                                                                                                                              
   77     )                                                                                                                                                                                   
   78 DEMO_FULL_NAME = "Demo Operator"                                                                                                                                                        
   79 DEMO_ORG_NAME = "Demo Organisation"                                                                                                                                                     
      ...                                 

 $ cd /home/project/Ledger-SG && echo "=== validate the helper standalone (host) ===" && python3 -c "                                                                                         
 import sys; sys.path.insert(0, 'docs')                                                                                                                                                       
 import importlib.util                                                                                                                                                                        
 spec = importlib.util.spec_from_file_location('sanity', 'docs/z_sandbox_sanity_check.py')                                                                                                    
 m = importlib.util.module_from_spec(spec)                                                                                                                                                    
 import types                                                                                                                                                                                 
 # only need the function: exec the module partially is messy; replicate inline:                                                                                                              
 import base64, hashlib, secrets                                                                                                                                                              
 def h(password, iterations=1_200_000):                                                                                                                                                       
     salt = base64.b64encode(secrets.token_bytes(12)).decode()                                                                                                                                
     digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), iterations)                                                                                                     
     return 'pbkdf2_sha256\$%d\$%s\$%s' % (iterations, salt, base64.b64encode(digest).decode())                                                                                               
 print(h('demo1234pass'))                                                                                                                                                                     
 " | tail -1 > /tmp/hash_test.txt && HASH=$(cat /tmp/hash_test.txt | sed 's/\\//g') && echo "generated: ${HASH:0:40}..." && sudo docker exec -e PGASSWORD=x z_sandbox_api                     
 /opt/venv/bin/python -c "                                                                                                                                                                    
 import os, django                                                                                                                                                                            
 os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings.development')                                                                                                                
 django.setup()                                                                                                                                                                               
 from django.contrib.auth.hashers import check_password                                                                                                                                       
 h = '$HASH'                                                                                                                                                                                  
 print('django check_password:', check_password('demo1234pass', h))                                                                                                                           
 " 2>&1 | grep "django check_password"

 The helper now validates against Django's check_password. Resetting the counter and rerunning the full sanity check:                                                                         

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE               
 email='demo@ledgersg.sg'" >/dev/null && python3 docs/z_sandbox_sanity_check.py 2>&1 | tail -13

 10/10. External tunnel verification with the canonical password:                                                                                                                             

                                                                                                                                                                                              
 $ echo "=== tunnel login: demo@ledgersg.sg / demo1234pass ===" && curl -s -D /tmp/login_headers.txt -o /tmp/login_body.txt -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H  
 "Content-Type: application/json" -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' -w "HTTP=%{http_code}\n" && grep -i "set-cookie" /tmp/login_headers.txt | head -2 && python3 -c 
 "import json; d=json.load(open('/tmp/login_body.txt')); print('access token len:', len(d.get('access_token','')))"

 200 with both cookies — the tunnel contract holds. Now the UI verification through agent-browser (login → dashboard → reload stays authed):

 agent_browser args=["open","https://ledgersg.jesspete.shop/login"] timeoutMs=60000                                                                                                           
 {                                                                                                                                                                                            
   "targetId": "8DD6C5A83D4458C5458F2750D7119B7B",                                                                                                                                            
   "title": "LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs",                                                                                                                         
   "url": "https://ledgersg.jesspete.shop/login/"                                                                                                                                             
 }

 agent_browser args=["snapshot","-i"] timeoutMs=30000                                                                                                                                         
 {                                                                                                                                                                                            
   "origin": "https://ledgersg.jesspete.shop/login/",                                                                                                                                         
   "refs": {                                                                                                                                                                                  
     "e7": {                                                                                                                                                                                  
       "name": "",                                                                                                                                                                            
       "role": "generic"                                                                                                                                                                      
     }                                                                                                                                                                                        
   },                                                                                                                                                                                         
   "removedRefs": [],                                                                                                                                                                         
   "snapshot": "- heading \"LEDGERSG\" [level=1, ref=e2]\n- textbox \"Email\" [required, ref=e8]\n- textbox \"Password\" [required, ref=e9]\n- button \"Sign In\" [ref=e3]\n- button \"Use a  
 passkey instead\" [ref=e4]\n- link \"Forgot password?\" [ref=e5]\n- link \"Create account\" [ref=e6]\n- region \"Notifications (F8)\" [ref=e1]\n- generic                                    
 \"[data-next-badge-root]{--timing:cubic-bezier(0.23,0.88,0.26,0.92);--duration-long:250ms;--color-oute\" [ref=e7] clickable [onclick]\n  - generic [ref=e10] clickable [cursor:pointer]\n    
 - button \"Open Next.js Dev Tools\" [expanded=false, ref=e11]"

---

 The dump doesn't carry the schema file's comment banner — verifying via the rung-history row and demo user instead:                                                                          

                                                                                                                                                                                              
 $ sudo docker exec z_sandbox_db sh -c "grep -m2 'schema_rung_history' /backup/z_sandbox_pg_dumpall_latest.sql | head -2" && echo "---" && sudo docker exec z_sandbox_db sh -c "grep -m1      
 '1.2.103' /backup/z_sandbox_pg_dumpall_latest.sql" && echo "---" && sudo docker exec z_sandbox_db sh -c "grep -c 'demo@ledgersg.sg' /backup/z_sandbox_pg_dumpall_latest.sql" && echo "---"   
 && sudo docker exec z_sandbox_db sh -c "grep -c 'CREATE POLICY' /backup/z_sandbox_pg_dumpall_latest.sql"

 Snapshot verified: v1.2.103, demo user present, 316 policies (158×2). Now the procedure-doc addendum for this round's classes. Checking the doc's §13 tail:                                  

                                                                                                                                                                                              
 $ cd /home/project/Ledger-SG && grep -n "^### \|^## " docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md | tail -12 && echo "" && grep -n "class R\|Category R\|R —\|— R"      
 docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md | tail -6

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

---

 All checks complete.

 ────────────────────────────────────────────────────────────────────────────────

 Post-Daemon-Restart Sanity Report (z_sandbox, 2026-12-27)

 1. Database in z_sandbox_db — intact, backup survived

 ┌─────────────────┬────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Check           │ Result                                                                                                                                                                 │
 ├─────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Containers      │ 4/4 healthy (up ~5 min)                                                                                                                                                │
 ├─────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ pg_dumpall      │ Survived the restart — the post-rebuild v1.2.103 baseline snapshot taken after the last container rebuild is present: z_sandbox_pg_dumpall_20261227_083704.sql =       │
 │ backup          │ latest.sql (4.5 MB) + RESTORE_RUNBOOK.md. Exactly the §18-documented behavior (daemon restarts don't touch the writable layer; only container recreation does)         │
 ├─────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Schema rung     │ 1.2.103 (the post-rebuild baseline)                                                                                                                                    │
 ├─────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Census          │ 48 objects / 158 RLS policies on both ledgersg_dev and test_ledgersg_dev                                                                                               │
 ├─────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Demo user       │ demo@ledgersg.sg active, 0 failed attempts                                                                                                                             │
 ├─────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Host mirror     │ The fresh dump is now mirrored to /home/pete/backups/z_sandbox_current/ — MD5 02f8f6395dd9523b8c43412dab93aea6 identical container↔host, so the backup now survives    │
 │ (bonus)         │ even container recreation                                                                                                                                              │
 └─────────────────┴────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

 2. Loopback forwarder (R1) — was dead, re-applied

 Dead as §18 documents (the -d exec'd process doesn't survive the restart). Re-applied with the one-liner and verified listening on 127.0.0.1:6379 in z_sandbox_api — the pytest posture is
 ready again.

 3. External-URL sanity via agent-browser — all green

 - API health: https://ledgersg-api.jesspete.shop/api/v1/health/ → 200
 - Web root: → 307 → /dashboard (redirect intact)
 - Session survival: opening the tunnel URL went straight to a hydrated dashboard — the cookie-based silent refresh carried the session across the daemon restart
 - Logout → anonymous: lands on /login/?redirect=%2Fdashboard%2F (correct)
 - Fresh login round-trip: demo@ledgersg.sg / demo1234pass → fully hydrated Command Center (GST F5 Breakdown chart, Quick Stats, all cards — no HMR hang, Category R holds)
 - Reload stays authed: post-login page reload keeps the dashboard — the auto-logout fix's contract intact

 The stack is fully operational post-restart. If pytest will run, the forwarder is already re-applied; no other recovery actions needed.
