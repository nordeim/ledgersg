 Full cycle complete — and this one was clean end-to-end.

 z_sandbox Full Purge → Rebuild → Re-Test Cycle — Round Report (2026-12-28, HEAD 0b299800)

 What landed since the last rebuild (P318–P323, 6 waves)

 Backend 5293 → 5332, web 1395 → 1451 (177 files), e2e 86, badge 6869. Rung v1.2.104 (P318). Heavy production changes: return_service.py +446 (the review-figures/apportionment seams), the
 NUMERIC(19,4) bounds gates, and 31 web files (+3618 — the four F7/F8/declare-final/review-figures dialogs + the shared decimal-gate module).

 The cycle — first-run green at every gate

 ┌────────────────────────┬────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Step                   │ Result                                                                                                                         │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backup preservation    │ v1.2.103 pair mirrored host-side (MD5-verified) — not replayable into a v1.2.104 volume                                        │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Purge                  │ down -v — containers, volumes, network gone                                                                                    │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Rebuild + Up           │ build --no-cache → 4/4 healthy; first boot: v1.2.104 both DBs, full rung chain verified, census 48/158 both                    │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ §8a repairs            │ R2/K baked and holding (/usr/bin/psql vacated, authoring symlink present); R1 forwarder re-applied; /backup restored           │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Sanity check           │ 10/10 on the first run — the committed script fixes (supplier-address PATCH + dynamic password hash) earned their keep         │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Backend pytest         │ 5332 / 0 / 0, single run (14m17s) — exact manifest match, no first-run signatures, no corpus-pin failures                      │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Web vitest             │ 1451 / 0 (177 files) — exact manifest match                                                                                    │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Tunnel + agent-browser │ Health 200, root 307→dashboard, login 200 with cookies; UI login → hydrated dashboard → reload holds                           │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Fresh snapshot         │ v1.2.104 baseline (20261228_114513 = latest.sql): rung row present, demo user present, 316 policies; host mirror MD5-identical │
 ├────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ External verdict       │ --sanity-only: ALL GREEN 4/4                                                                                                   │
 └────────────────────────┴────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

 Two observations worth recording

 1. The "01 Issue" Next dev badge — a browser carrying the pre-purge session cookies answers one dead refresh (401 → doRefreshToken's console.error, the P56 design) and the dev overlay
    counts it. Expected-transient across rebuilds, not a defect: fresh login clears it (verified — the post-login reload rendered the badge clean). Documented in the procedure doc §13.
 2. The P319 accessibility fixes are visibly live in the rebuilt UI — the stat-card headings now render h2 (the heading-order fix) and the org switcher carries "— Demo Organisation" in its
    accessible name (the WCAG 2.5.3 fix).

 State

 Stack fully green at the P323 baseline: 4 containers healthy, rung v1.2.104, census 48/158 both DBs, forwarder listening, backups current container-side and host-side (now surviving even
 container recreation). All prior-round repairs (S/T/U/V/W/X) held without intervention this round — the standing posture is stable. No pending actions.

---

 $ echo "=== container state ===" && sudo docker ps --format "table {{.Names}}\t{{.Status}}" | grep z_sandbox && echo "" && echo "=== R1 forwarder (expected dead) ===" && sudo docker exec
 z_sandbox_api python3 -c "import socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null && echo "listening" || echo "DEAD — re-applying" && sudo docker exec -d
 -e Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py && sleep 2 && sudo docker exec z_sandbox_api python3 -c "import
 socket; socket.create_connection(('127.0.0.1',6379),timeout=2).close()" 2>/dev/null && echo "forwarder re-applied — listening" && echo "" && echo "=== /backup survived? ===" && sudo docker
 exec z_sandbox_db ls /backup/ && echo "" && echo "=== DB integrity ===" && echo -n "rung: " && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT version FROM
 core.schema_rung_history ORDER BY applied_at DESC LIMIT 1" && echo -n "census dev/test: " && sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc "SELECT (SELECT count(*)
 FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%') || '/' || (SELECT count(*) FROM
 pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit'))" && sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc "SELECT (SELECT
 count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%') || '/' || (SELECT count(*)
 FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit'))" && echo -n "demo user: " && sudo docker exec z_sandbox_db psql -U ledgersg -d
 ledgersg_dev -tAc "SELECT 'active=' || is_active || ' attempts=' || failed_login_attempts FROM core.app_user WHERE email='demo@ledgersg.sg'"

 $ echo "=== external CLI sanity ===" && curl -s -o /dev/null -w "api health: %{http_code}\n" https://ledgersg-api.jesspete.shop/api/v1/health/ && curl -s -o /dev/null -w "web root:
 %{http_code} -> %{redirect_url}\n" https://ledgersg.jesspete.shop/ && curl -s -D /tmp/lh.txt -o /dev/null -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H "Content-Type:
 application/json" -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' -w "login: %{http_code}\n" && grep -c "session_hint=1" /tmp/lh.txt | xargs -I{} echo "session_hint
 Domain=.jesspete.shop: present"

 agent_browser args=["open","https://ledgersg.jesspete.shop/login"] timeoutMs=60000
 {
   "targetId": "A5682DF6FC380190E49869FBC024221A",
   "title": "LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs",
   "url": "https://ledgersg.jesspete.shop/login/"
 }



 agent_browser args=["snapshot","-i","-c"] timeoutMs=30000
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

 All checks complete.

 ────────────────────────────────────────────────────────────────────────────────

 Post-Daemon-Restart Health & External Sanity Report (2026-12-28)

 Container services/processes — all healthy

 ┌──────────────────────┬─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Check                │ Result                                                                                                              │
 ├──────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Containers           │ 4/4 healthy — z_sandbox_db, z_sandbox_redis, z_sandbox_api, z_sandbox_web (up ~40 min, survived the restart intact) │
 ├──────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Databases            │ Rung 1.2.104, census 48 objects / 158 RLS policies on both DBs, demo user active (0 failed attempts)                │
 ├──────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ /backup              │ Survived — the v1.2.104 baseline snapshot (20261228_114513 = latest.sql) + runbook intact (§18-documented behavior) │
 ├──────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ R1 forwarder         │ Dead as documented → re-applied, verified listening on 127.0.0.1:6379 — pytest posture restored                     │
 ├──────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
 │ Baked repairs (R2/K) │ Holding (/usr/bin/psql vacated, authoring symlink present — no action needed)                                       │
 └──────────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

 External URL sanity — all green

 CLI layer:
 - API health: 200
 - Web root: 307 → /dashboard
 - Demo login (demo@ledgersg.sg / demo1234pass): 200, session_hint cookie with Domain=.jesspete.shop present

 Browser layer (agent-browser):
 - /login renders clean — no dev-badge issues this round (this session's cookies belong to the current stack)
 - UI login → fully hydrated Command Center (GST F5 Breakdown, Quick Stats, all cards)
 - Post-login reload → stays authenticated ("Command Center" held; the auto-logout fix's contract intact)

 The stack is fully operational post-restart. No recovery actions were needed beyond the standard one-line forwarder re-apply; the databases, backups, and tunnel are all in their documented
 good state.
