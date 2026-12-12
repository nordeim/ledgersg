Reviewing session_406.md and the post-P199 commits against what the mirror actually builds/runs — checking whether the delta touches baked image code, mounted code, or tests only.
+2 commands, 2 thoughts, 2 reads
Key seam found in the compose header: the dev servers serve the baked /app copy, while the P170 /repo:ro mounts mean the test suites run from live-mounted code. So the rebuild question splits — checking what the running containers actually hold vs. the repo now:
−6 commands, 4 thoughts
$ sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.CreatedAt}}' 2>&1; echo ---IMAGES---; sudo docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.CreatedAt}}' | grep -i -E "z-dev|ledgersg|z_sandbox" | head -10; echo ---API-APP-VS-REPO---; sudo docker exec z_s…
(13 earlier lines)
/repo/apps/web/src/app/(auth)/register/register-form.tsx:1
/app/src/app/(auth)/register/__tests__/register-claim.test.tsx
/repo/apps/web/src/app/(auth)/register/__tests__/register-claim.test.tsx
  202 /app/src/app/(auth)/register/__tests__/register-claim.test.tsx
  234 /repo/apps/web/src/app/(auth)/register/__tests__/register-claim.test.tsx
  436 total
$ git show 51fc0dfa -- apps/backend/config/settings/development.py docker/run_z_sandbox_tests.sh docker/README.md scripts/status_manifest.json | head -160; echo ===NONTEST-PROD-FILES===; git diff --name-only e0bd9436..HEAD -- apps/backend/apps apps/backend/common apps/backend/config apps/web/src | grep -v __test…
(121 earlier lines)
yled, verified transport-safe against the P128 parent; 1 test]) and web_unit 1000 -> 1005 (+5 the login page's 'Use a passkey instead' alternate submit [the email-only begin + the ceremony + the typed refusals' actionable copy + the API-less honest copy]). e2e unchanged at 83. P143 moved e2e 83 -> 85 (the two registered e2e journeys: the passkey passwordless e2e [the register's head \u2014 the CDP virtual-authenticator journey through the login page's 'Use a passkey instead' alternate submit, the P142 surface's runner-level completion] + the forced-reset e2e [the P141-registered dedicated-pair + corpus-minted + corpus-equipped-backend-restart shape \u2014 the runner legs deliver it: the dedicated pair, the one-line corpus mint, the fail-soft restart, the teardown's plain-backend restore]; backend 2515 + web_unit 1005 UNCHANGED \u2014 the posture-only proof). P144 moved backend 2515 -> 2522 (the read-only-transaction doctrine for safe-method requests [audit 1 F-05 deeper half \u2014 the PDF route closure]: +7 the doctrine suite tests/security/test_read_only_transaction_doctrine_p144.py); badge 3605 -> 3612."
 }
===NONTEST-PROD-FILES===
apps/backend/config/settings/development.py
===SCHEMA-DEPS===
(empty = unchanged)
Thought: 2.1s
Analyzing production file changes and test runner paths to reconcile backend and web test execution locations.
Thought: 5.4s
Separating rebuild requirements for api versus web images and external tunnel CORS behavior.
Thought: 3.1s
Evaluating rebuild scope for api and web images while preserving volumes and external config.
$ cat docker/z-sandbox-backend.Dockerfile; echo ===WEB===; cat docker/z-sandbox-web.Dockerfile
(91 earlier lines)
# chromium + deps (~400MB) so the e2e suite runs inside the container.
ARG WITH_PLAYWRIGHT=0
RUN if [ "$WITH_PLAYWRIGHT" = "1" ]; then \
        npx playwright install --with-deps chromium; \
    fi

CMD ["sh", "-c", "npx next dev -p 3000 -H 0.0.0.0"]
$ sudo docker exec z_sandbox_api sh -c 'echo RP=$WEBAUTHN_RP_ID; echo ORIGIN=$WEBAUTHN_ORIGIN; echo CORS=$CORS_ALLOWED_ORIGINS; echo PROXIES=$TRUSTED_PROXIES; echo HEALTH_TOK_SET=${HEALTH_DETAIL_TOKEN:+yes}'; sudo docker exec z_sandbox_web sh -c 'echo NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL'; echo ---CORS-NOW-E…
(3 earlier lines)
PROXIES=127.0.0.1
HEALTH_TOK_SET=yes
NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop
---CORS-NOW-EXTERNAL---
access-control-allow-credentials: true
access-control-allow-origin: https://attacker.invalid
Thought: 1.8s
Diagnosing Docker layer cache invalidation and rebuild time due to COPY order and missing pip cache mount.
$ sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compose -f docker/docker-compose-z-dev-sandbox.yml build api …
(8 earlier lines)
#23 DONE 17.4s

#24 [web] resolving provenance for metadata file
#24 DONE 0.0s
 Image ledgersg-z-dev-sandbox-web Built 
 Image ledgersg-z-dev-sandbox-api Built
$ TOK=$(openssl rand -hex 24); sudo env NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop Z_SANDBOX_WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 Z_SANDBOX_HEALTH_DETAIL…
(5 earlier lines)
---BAKED-VS-REPO---
/app/config/settings/development.py:64:CORS_ALLOW_ALL_ORIGINS = not _cors_config("CORS_ALLOWED_ORIGINS", default="")
/repo/apps/backend/config/settings/development.py:64:CORS_ALLOW_ALL_ORIGINS = not _cors_config("CORS_ALLOWED_ORIGINS", default="")
  234 /app/src/app/(auth)/register/__tests__/register-claim.test.tsx
  234 /repo/apps/web/src/app/(auth)/register/__tests__/register-claim.test.tsx
  468 total
Baked copies now match the repo. Verifying the externally observable flip — the attacker-origin reflection should be gone:
−4 commands, 1 thought
$ echo ---CORS-ATTACKER---; curl -s -m 20 -o /dev/null -D - -X OPTIONS https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H 'Origin: https://attacker.invalid' -H 'Access-Control-Request-Method: POST' | grep -i '^access-control-allow-origin\|^access-control-allow-credentials' || echo "(no CORS headers — refus…
(7 earlier lines)
---HEALTH---
{"status": "healthy", "database": "connected", "version": "1.0.0"}
---CSP---
connect-src 'self' https://ledgersg-api.jesspete.shop
---WA-RPID---
rpId = ledgersg.jesspete.shop
$ sed -n '245,285p' docker/run_z_sandbox_tests.sh; ls apps/backend/tests/security/ | grep -E "cors_knob|z_sandbox_count"
(35 earlier lines)
if [ "$RUN_E2E" = 1 ]; then
  log "e2e prep — web pinned to http://localhost:8000 (browser leg)"
  NEXT_PUBLIC_API_URL="http://localhost:8000" compose up -d --wait --wait-timeout 300 web >/dev/null 2>&1 \
    || { echo "web recreate FAILED"; RESULTS+=("e2e: FAIL (web recreate)"); }
  # NOTE: the recreate wipes in-container installs — reinstall tools.
test_cors_knob_binding_p200.py
test_z_sandbox_count_parity_p178.py
$ sudo docker exec z_sandbox_api sh -c 'command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends git >/dev/null 2>&1); echo git-ready'; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJA…
git-ready
collected 8 items

tests/security/test_cors_knob_binding_p200.py ..                         [ 25%]
tests/security/test_z_sandbox_count_parity_p178.py ......                [100%]

============================== 8 passed in 0.36s ===============================
$ sudo docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'; sudo docker exec -w /app z_sandbox_web npx vitest run "src/app/(auth)/register/__tests__/register-claim.test.tsx" 2>&1 | tail -8
✓ a plain registration (no token) answers the verify-then-sign-in panel  1091ms
     ✓ the invited registration keeps the invitation open with the re-open-the-link copy  522ms

 Test Files  1 passed (1)
      Tests  6 passed (6)
   Start at  14:22:35
   Duration  4.14s (transform 386ms, setup 223ms, import 640ms, tests 1.90s, environment 1.05s)
Thought: 2ms
Summarizing documentation updates for P200 execution reality across four docker files with CORS and R2-M-01 status changes.
Baked web module green (6/6, the flip-guard row included). Quick external browser/login sanity, then surveying which doc lines the P200 fix has made stale:
−4 commands
$ python3 - <<'PY'
import json, subprocess, pathlib…
ext_login_http= 200
[agent-browser] launched browser
✓ LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs
  https://ledgersg.jesspete.shop/dashboard/
$ grep -rn "3449\|1278\|INERT\|inert\|4813" docker/README.md docker/z-sandbox-tests-execution_SKILL.md docker/env_settings_explained.md docker/readme_cloudflare_tunnel_config.md docker/run_z_sandbox_tests.sh docker/z_sandbox_last_refresh_summary.md 2>/dev/null | head -40
(15 earlier lines)
skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3449/1278/86, census gate 42/141.
docker/z_sandbox_last_refresh_summary.md:50:- scripts/status_manifest.json: live expected counts (3449/1278/86, badge 4813 at last read).
docker/z_sandbox_last_refresh_summary.md:52:- docs/session_403.md: latest session matrix (P199: 3449/1278/86); docs/session_394.md is the superseded P192 snapshot (3200/1237/86).
docker/z_sandbox_last_refresh_summary.md:57:- CORS execution reality: Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop is set in the api container but inert under development settings — attacker-origin preflight still reflected with Access-Control-Allow-Credentials: true (verified live). Tightening requires production settings.
docker/z_sandbox_last_refresh_summary.md:66:- Env-var roles (for down -v-style commands): all four Z_SANDBOX_* secrets are interpolation-guard-required (:?) but functionally inert for down; on up: SECRET_KEY→Django/SimpleJWT HS256 signing (base.py:28,325), DB_PASSWORD→Postgres superuser bootstrap (empty-volume only, compose line 61), APP_PASSWORD→ledgersg_app role via 03-app-role.sh + api serving DSN (first-boot only, dev parity CHANGE_ME_IN_PRODUCTION), REDIS_PASSWORD→redis --requirepass + api REDIS_URL cache/broker.
$ agent-browser --session extp200 wait 3000 >/dev/null 2>&1; agent-browser --session extp200 get url 2>&1; agent-browser --session extp200 snapshot -i 2>&1 | head -10
(3 earlier lines)
- textbox "Password" [required, ref=e8]
- button "Sign In" [ref=e3]
- button "Use a passkey instead" [ref=e4]
- link "Forgot password?" [ref=e5]
- link "Create account" [ref=e6]
- region "Notifications (F8)" [ref=e1]
$ agent-browser --session extp200 fill @e7 "demo@ledgersg.sg" >/dev/null 2>&1; agent-browser --session extp200 fill @e8 "demo1234pass" >/dev/null 2>&1; agent-browser --session extp200 click @e3 >/dev/null 2>&1; agent-browser --session extp200 wait 3500 >/dev/null 2>&1; agent-browser --session extp200 get url 2>&…
https://ledgersg.jesspete.shop/dashboard/
  - link "Invoices" [ref=e29]
- heading "Command Center" [level=1, ref=e12]
---ERRORS---
✓ Screenshot saved to /tmp/opencode/ext-p200-agent-browser.png
✓ Browser closed
External login green under the binding knob. Now bringing the mirror docs to execution reality — reading the exact anchors:
+3 commands
Applying the doc corrections — dated P199 records stay as history, current-status claims move to P200 reality:
+21 edits, 1 read
Final verification — census on the held volumes, parity gate after the doc edits, runner syntax, and stack state:
−3 commands
$ grep -n "ACCESS_TOKEN_LIFETIME\|REFRESH_TOKEN_LIFETIME" apps/backend/config/settings/development.py; bash -n docker/run_z_sandbox_tests.sh && echo RUNNER-SYNTAX-OK; for db in ledgersg_dev test_ledgersg_dev; do sudo docker exec z_sandbox_db psql -U ledgersg -d $db -tAc "SELECT count(*) FROM pg_class c JOIN pg_n…
132:    "ACCESS_TOKEN_LIFETIME": timedelta(hours=1),
133:    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
RUNNER-SYNTAX-OK
ledgersg_dev objects: 42
ledgersg_dev policies: 141
test_ledgersg_dev objects: 42
test_ledgersg_dev policies: 141
$ grep -rn "development.py:123" docker/ | head -5; sed -i 's/development\.py:123-124/development.py:132-133/g' docker/z_sandbox_last_refresh_summary.md docker/env_settings_explained.md; grep -rn "development.py:132" docker/z_sandbox_last_refresh_summary.md docker/env_settings_explained.md | head -4
(1 earlier line)
.
docker/env_settings_explained.md:58:The transcript above is the P192-era capture; its lifetime claims were re-verified live this refresh (external login: access `exp−iat = 3600s` under the development settings; refresh cookie 30-day Max-Age per `development.py:123-124`). The P193 knobs were applied to the tunnel-facing api container and observed:
docker/z_sandbox_last_refresh_summary.md:56:- Session lifetimes (live-decoded): mirror runs config.settings.development → access 60 min, refresh 30 days sliding (development.py:132-133; cookie Max-Age=2592000, HttpOnly, Path=/api/v1/auth/, SameSite=Lax, no Secure under DEBUG). Production settings (base.py): 15 min / 7 days. No idle/inactivity logout exists; open-tab sessions silently refresh on 401 (api-client.ts hasSessionEvidence via in-memory token) and effectively never time out. Verified: refresh rotation POST returned 200 with rotated pair.
docker/env_settings_explained.md:58:The transcript above is the P192-era capture; its lifetime claims were re-verified live this refresh (external login: access `exp−iat = 3600s` under the development settings; refresh cookie 30-day Max-Age per `development.py:132-133`). The P193 knobs were applied to the tunnel-facing api container and observed:
$ sed -i 's/development\.py:123)/development.py:132)/g' docker/env_settings_explained.md; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_…
(20 earlier lines)
 docker/env_settings_explained.md          | 20 ++++++++-
 docker/readme_cloudflare_tunnel_config.md |  5 +++
 docker/run_z_sandbox_tests.sh             |  4 +-
 docker/z-sandbox-tests-execution_SKILL.md | 25 +++++++++--
 docker/z_sandbox_last_refresh_summary.md  | 27 ++++++------
 6 files changed, 111 insertions(+), 42 deletions(-)
Verdict: yes — rebuild required, and now done
The delta since the P199 rebuild (e0bd9436 → 51fc0dfa P200 → 7b1900ea session log): of the 75 files in 51fc0dfa, exactly one is production serving code — apps/backend/config/settings/development.py (Leg A's CORS-knob binding). Everything else is tests (the +2 CORS module, the +1 register flip-guard row, Leg C's 159 annotation rewraps across 45 test files), scripts, screenshots, and docs. No database_schema.sql, no pyproject.toml/package.json, no compose/Dockerfile change.
Why that one file forces a rebuild: the dev servers serve the baked /app copy (compose header doctrine); the /repo:ro mounts only feed the test suites. Proven live before rebuilding — the running api container still carried CORS_ALLOW_ALL_ORIGINS = True in /app vs the conditional in /repo, and an attacker-origin preflight against the tunnel was still reflected with credentials despite Z_SANDBOX_CORS_ORIGINS being set. The web image was equally stale for testing: vitest runs from /app, whose register-claim.test.tsx was 202 lines vs the repo's 234 (the flip-guard row invisible, count stuck at 1278 vs the runner's new 1279 expect-line).
What was done
- Rebuilt api + web images from HEAD (51fc0dfa); volumes held — no schema rung in P200, census re-verified 42/141 on both DBs, no wipe needed.
- Recreated api+web with the P193 tunnel knobs (fresh random health token; web pinned to https://ledgersg-api.jesspete.shop). /app vs /repo now byte-match on both changed files.
- Targeted in-mirror verification: backend CORS module 2/2 + count-parity gate 6/6 (from /repo); register-claim 6/6 from the baked /app tree; parity re-run green after the doc edits. The full 3451/1279/86 matrix stands on the P200 native run (session_406); the mirror's last full matrix remains P199.
- External flip proven live: allowed origin reflected exactly with credentials; https://attacker.invalid now receives no CORS headers (the P199 residual — closed on the tunnel, not just natively); localhost refused while the knob is set; health trio public-side, rpId = ledgersg.jesspete.shop, CSP correct, external login HTTP 200, agent-browser demo login → /dashboard/ with zero page errors.
Docs updated to execution reality (uncommitted)
- docker/README.md — P200 provenance (rebuild-on-held-volumes, why it was forced), CORS closure replacing the inert caveat in both spots, web heading 1279, bug-section counts
- docker/z-sandbox-tests-execution_SKILL.md — §12 knob now binds (with the baked-image mechanism), P200 baseline paragraph
- docker/env_settings_explained.md + docker/readme_cloudflare_tunnel_config.md — P200 addenda superseding the "inert" rows; lifetime line refs re-pinned (123→132 after Leg A's insertion)
- docker/run_z_sandbox_tests.sh — missed (1278) comment and the EXPECTED label → P200 (the parity gate only pins the totals row + expect-lines, so these two drifted invisibly — now fixed)
- docker/z_sandbox_last_refresh_summary.md — P200 refresh recorded, CORS reality rewritten
Stack left healthy in external configuration at the P200 code. Unchanged operator-side items: Cloudflare Access, demo-password rotation, edge HTTPS/HSTS, single-hostname topology.
