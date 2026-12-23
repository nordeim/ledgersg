The compose file already maps SESSION_HINT_COOKIE_DOMAIN from Z_SANDBOX_SESSION_HINT_DOMAIN (line 92). I was using the wrong env var name. Let me restart with the correct one:
$ cd /home/project/Ledger-SG/docker && sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
  Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
  Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
  docker compose -f docker-compose-z-dev-sandbox.yml up -d --force-recreate api 2>&1
Container z_sandbox_redis Running 
 Container z_sandbox_db Running 
 Container z_sandbox_api Recreate 
 Container z_sandbox_api Recreated 
 Container z_sandbox_db Waiting 
 Container z_sandbox_redis Waiting 
 Container z_sandbox_redis Healthy 
 Container z_sandbox_db Healthy 
 Container z_sandbox_api Starting 
 Container z_sandbox_api Started
 
$ cd /home/project/Ledger-SG && sleep 8 && sudo docker ps --filter name=z_sandbox_api --format 'table {{.Names}}\t{{.Status}}' 2>&1 && sudo docker exec z_sandbox_api env | grep -i "SESSION_HINT_COOKIE_DOMAIN" 2>&1
NAMES           STATUS
z_sandbox_api   Up 16 seconds (healthy)
SESSION_HINT_COOKIE_DOMAIN=.jesspete.shop
 
Env var is set correctly. Now let me test external login through Cloudflare:
$ cd /home/project/Ledger-SG && curl -s -m 15 -D - -H "Content-Type: application/json" -d '{"email":"demo@ledgersg.sg","password":"DemoPass123456!"}' https://ledgersg-api.jesspete.shop/api/v1/auth/login/ 2>&1 | head -20
HTTP/2 200 
date: Wed, 23 Dec 2026 15:53:19 GMT
content-type: application/json
content-length: 735
allow: OPTIONS, POST
content-security-policy-report-only: upgrade-insecure-requests; connect-src 'self'; form-action 'self'; base-uri 'self'; style-src 'self' 'unsafe-inline'; font-src 'self' data:; img-src 'self' data: blob:; object-src 'none'; script-src 'self'; frame-ancestors 'none'; frame-src 'none'; default-src 'none'; report-uri /api/v1/security/csp-report/
cross-origin-opener-policy: same-origin
referrer-policy: same-origin
server: cloudflare
set-cookie: refresh_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTgwMDYzMzE5OSwiaWF0IjoxNzk4MDQxMTk5LCJqdGkiOiIxOWU4MzRiZTI3Nzk0ZTEyYjAxODFlNmQ5Mjc3NDg5OSIsInVzZXJfaWQiOiJmNjY0YTYxZC03OGYyLTQyNjYtOTZkNS0xODYyM2ZlODFhNWIiLCJzaWQiOiIwYWZiNWU4ZWUzMmM0MTlhOWY4ZGNhYzgyMDdhNTBjNSIsInR2IjowLCJkZWZhdWx0X29yZ19pZCI6Ijk4NTZhZDMzLTUyZmEtNDIwNi04YmZkLTNhNDQzYTk3MGU3MiIsImRlZmF1bHRfb3JnX25hbWUiOiJEZW1vIE9yZ2FuaXNhdGlvbiJ9.gdT8miNiQhUH7-Bj7OBMMaTq7biWJS6xTypwNFmRj5g; expires=Fri, 22 Jan 2027 15:53:19 GMT; HttpOnly; Max-Age=2592000; Path=/api/v1/auth/; SameSite=Lax
…
Click to expand
 
The session_hint cookie now has Domain=.jesspete.shop — JavaScript on ledgersg.jesspete.shop can now read it via document.cookie. Let me verify the web login page too:
$ cd /home/project/Ledger-SG && curl -s -m 15 -o /dev/null -w "external web login page: %{http_code}\n" https://ledgersg.jesspete.shop/login/ 2>&1
external web login page: 200
 
The fix is working — session_hint now has Domain=.jesspete.shop. Let me now add this to the compose file comment to make it more explicit about the external URL scenario, and update the procedure doc.
First, let me enhance the compose file comment:
← Edit docker/docker-compose-z-dev-sandbox.yml · auto-approved by the code agent
  # split-host hint-cookie Domain knob. UNSET (the default — the  # split-host hint-cookie Domain knob. UNSET (the default — the
  # mirror's own posture today) keeps the JS-readable session_hint  # mirror's own posture today) keeps the JS-readable session_hint
  # marker HOST-ONLY on the API hostname: a full reload of the web  # marker HOST-ONLY on the API hostname: a full reload of the web
  # origin still bounces to /login on the split-hostname tunnel  # origin still bounces to /login on the split-hostname tunnel
  # topology (docker/README's known-limitation row — the single-  # topology. SET it to the shared registrable domain (e.g.
  # hostname routing remains option (1)). SET it to the shared  # jesspete.shop) when the operator wants the closure: the hint
  # registrable domain (e.g. jesspete.shop) when the operator wants  # morsel carries Domain= and the web host's JS sees the marker;
  # the closure: the hint morsel carries Domain= and the web host's  # only the HINT moves — the HttpOnly refresh token stays host-only
  # JS sees the marker; only the HINT moves — the HttpOnly refresh  # on the API host. EXTERNAL DOMAIN OPTION: uncomment the override
  # token stays host-only on the API host.  # below when the web UI is reachable through a public hostname
  # (e.g. Cloudflare Tunnel at ledgersg.jesspete.shop) so that a
  # page reload does not bounce the user to /login.
  SESSION_HINT_COOKIE_DOMAIN: "${Z_SANDBOX_SESSION_HINT_DOMAIN:-}"  SESSION_HINT_COOKIE_DOMAIN: "${Z_SANDBOX_SESSION_HINT_DOMAIN:-}"
  # Z_SANDBOX_SESSION_HINT_DOMAIN: ".jesspete.shop"

services:services:
  # PostgreSQL 17 — the sandbox's own major version AND base generation  # PostgreSQL 17 — the sandbox's own major version AND base generation
  # (P167: the cycle prompt's explicit ask — postgres:17-trixie, mirroring  # (P167: the cycle prompt's explicit ask — postgres:17-trixie, mirroring
 
Now let me update the procedure document to document the SESSION_HINT_COOKIE_DOMAIN fix in the external domain section:
→Read docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md [limit=40, offset=87] · auto-approved by your global config (matched read `*`)
 
← Edit docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md · auto-approved by the code agent
See `config/settings/production.py` and `config/settings/testing.py` for the full contract.See `config/settings/production.py` and `config/settings/testing.py` for the full contract.

### External domain / URL proxy adjustment — required when accessed through a tunnel### External domain / URL proxy adjustment — required when accessed through a tunnel

If the z_sandbox mirror is accessed through an external domain proxied to the containers (e.g. Cloudflare Tunnel at `https://ledgersg.jesspete.shop`), two env vars **must** be overridden from their loopback defaults, or the browser-based login will fail with "Unable to connect to server":If the z_sandbox mirror is accessed through an external domain proxied to the containers (e.g. Cloudflare Tunnel at `https://ledgersg.jesspete.shop`), **three** env vars **must** be overridden from their loopback defaults, or the browser-based login will fail or auto-logout on reload:

| Variable | Default | Required when proxied externally || Variable | Default | Required when proxied externally |
|----------|---------|----------------------------------||----------|---------|----------------------------------|
| `NEXT_PUBLIC_API_URL` | `http://api:8000` (Docker service name) | `https://ledgersg-api.jesspete.shop` — the browser-side API client cannot resolve the Docker service name `api`; it must use the public hostname || `NEXT_PUBLIC_API_URL` | `http://api:8000` (Docker service name) | `https://ledgersg-api.jesspete.shop` — the browser-side API client cannot resolve the Docker service name `api`; it must use the public hostname |
| `Z_SANDBOX_CORS_ORIGINS` | `` (empty) | `https://ledgersg.jesspete.shop` — the API's CORS policy refuses cross-origin cookie-bearing requests from public hosts when this is unset || `Z_SANDBOX_CORS_ORIGINS` | `` (empty) | `https://ledgersg.jesspete.shop` — the API's CORS policy refuses cross-origin cookie-bearing requests from public hosts when this is unset |
| `Z_SANDBOX_SESSION_HINT_DOMAIN` | `` (empty = host-only) | `.jesspete.shop` — the `session_hint` marker cookie is host-only to the API hostname by default; JavaScript on the web host cannot read it after a reload, so every page reload bounces to `/login`. Set to the shared registrable domain (with leading dot) so the hint cookie is readable across the split-host topology |

Example restart command with all three overridden:

```bash
cd /home/project/Ledger-SG/docker
sudo env \

Example restart command with both overridden:

```bash
cd /home/project/Ledger-SG/docker
sudo env \
...
  Z_SANDBOX_APP_PASSWORD=... \  Z_SANDBOX_APP_PASSWORD=... \
  Z_SANDBOX_REDIS_PASSWORD=... \  Z_SANDBOX_REDIS_PASSWORD=... \
  NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \  NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
  Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \  Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
  Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
  docker compose -f docker-compose-z-dev-sandbox.yml up -d  docker compose -f docker-compose-z-dev-sandbox.yml up -d
``````

The compose file also carries commented override option lines (search for `EXTERNAL DOMAIN OPTION`) that can be uncommented instead of passing env vars on the command line. After restarting, verify with the sanity check script (§18) and test login through the external URL:The compose file also carries commented override option lines (search for `EXTERNAL DOMAIN OPTION`) that can be uncommented instead of passing env vars on the command line. After restarting, verify with the sanity check script (§18) and test login through the external URL:
...
  -d '{"email":"demo@ledgersg.sg","password":"DemoPass123456!"}' \  -d '{"email":"demo@ledgersg.sg","password":"DemoPass123456!"}' \
  https://ledgersg-api.jesspete.shop/api/v1/auth/login/  https://ledgersg-api.jesspete.shop/api/v1/auth/login/
``````

Expected: `HTTP/2 200` with `Set-Cookie: refresh_token=...` and `session_hint=1`.Expected: `HTTP/2 200` with `Set-Cookie: refresh_token=...` and `session_hint=1; Domain=.jesspete.shop`.

------

## 3. Step 0 — Inspect current state## 3. Step 0 — Inspect current state
 
Now let me run the sanity check script to confirm everything still works:
$ cd /home/project/Ledger-SG && sudo docker exec -w /repo/docs z_sandbox_api /opt/venv/bin/python z_sandbox_sanity_check.py --api http://127.0.0.1:8000 --db-host db --db-port 5432 2>&1 | tail -20
[PASS] Create contact (POST /api/v1/{org_id}/invoicing/contacts/): contact already exists id=1c3cbc7c-5dae-4d2f-9830-24b9ea6b8a80 (re-used)
  [PASS] Create sales invoice (POST /api/v1/{org_id}/invoicing/documents/): invoice created id=b7d60d9a-6804-4dd1-9b5a-81e906f3b349 total_incl_gst=n/a ref=INV-DEMO-1798041279
  [PASS] Approve invoice (POST /api/v1/{org_id}/invoicing/documents/{id}/approve/): invoice b7d60d9a-6804-4dd1-9b5a-81e906f3b349 approved
  [PASS] Receive payment (POST /api/v1/{org_id}/banking/payments/receive/): payment created id=75c5ccd1-6c3e-45aa-82ab-ab0dbcb3aaee
  [PASS] List GST returns (GET /api/v1/{org_id}/gst/returns/): 0 GST return(s) listed

=== Results ===
  [PASS] DB setup (user + org + account + bank account) — org=9856ad33-52fa-4206-8bfd-3a443a970e72 user=demo@ledgersg.sg account=e6126393-34fd-4d9f-ae30-31f1cda5734f bank=6efcdce5-cdcf-433f-8b51-b4980a98a918 tax_code=a2d68395-2f33-41e9-9b33-a7c74a343882
  [PASS] Login (POST /api/v1/auth/login/) — access token received (len=468)
  [PASS] List organisations (GET /api/v1/auth/organisations/) — 6 org(s), demo org found
…
Click to expand
 
All 10 sanity check steps pass. Let me do one final external login test:
$ cd /home/project/Ledger-SG && curl -s -m 15 -D - -H "Content-Type: application/json" -d '{"email":"demo@ledgersg.sg","password":"DemoPass123456!"}' https://ledgersg-api.jesspete.shop/api/v1/auth/login/ 2>&1 | grep -E "HTTP/|set-cookie: session_hint"
HTTP/2 200 
set-cookie: session_hint=1; Domain=.jesspete.shop; expires=Fri, 22 Jan 2027 15:54:50 GMT; Max-Age=2592000; Path=/; SameSite=Lax
 
External login works — session_hint=1; Domain=.jesspete.shop confirms the fix. Let me verify all changes:
$ cd /home/project/Ledger-SG && git diff --stat && echo "---" && git status --porcelain docs/ docker/
docker/docker-compose-z-dev-sandbox.yml                   | 15 +++++++++------
 ...dbox_mirror_deployment_and_test_execution_procedure.md |  8 +++++---
 2 files changed, 14 insertions(+), 9 deletions(-)
---
 M docker/docker-compose-z-dev-sandbox.yml
 M docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md
?? docs/archive/docker_hub_commit.txt
?? docs/archive/gg1
?? docs/archive/latest_git_commit_changes.txt
?? docs/archive/prompt-deploy-to-vps-2.md
…
Click to expand
 
$ cd /home/project/Ledger-SG && git diff docker/docker-compose-z-dev-sandbox.yml
diff --git a/docker/docker-compose-z-dev-sandbox.yml b/docker/docker-compose-z-dev-sandbox.yml
index 7d4201fa..c8fe10a2 100644
--- a/docker/docker-compose-z-dev-sandbox.yml
+++ b/docker/docker-compose-z-dev-sandbox.yml
@@ -83,13 +83,16 @@ x-dev-env: &dev-env
   # mirror's own posture today) keeps the JS-readable session_hint
   # marker HOST-ONLY on the API hostname: a full reload of the web
   # origin still bounces to /login on the split-hostname tunnel
-  # topology (docker/README's known-limitation row — the single-
-  # hostname routing remains option (1)). SET it to the shared
…
Click to expand
 
Everything is working. Here's the complete summary:
Root Cause of Auto-Logout
The session_hint cookie was set without a Domain attribute (host-only to ledgersg-api.jesspete.shop) because SESSION_HINT_COOKIE_DOMAIN defaults to empty. When JavaScript on https://ledgersg.jesspete.shop tried to read document.cookie for session_hint, it couldn't find it (different subdomain, no Domain attribute). After any page reload cleared the in-memory access token, hasSessionEvidence() returned false, and any 401 led to session cleanup and redirect to login — causing the auto-logout in less than 1 minute.
Three Fixes Applied
Variable	Before	After	Purpose
NEXT_PUBLIC_API_URL	http://api:8000	https://ledgersg-api.jesspete.shop	Browser-side API client can't resolve Docker service name api
Z_SANDBOX_CORS_ORIGINS	`` (empty)	https://ledgersg.jesspete.shop	API CORS refuses cross-origin cookie requests from public hosts
Z_SANDBOX_SESSION_HINT_DOMAIN	`` (empty)	.jesspete.shop	session_hint cookie was host-only to API subdomain; web host's JS couldn't read it after reload
Verification
Check	Result
External API login through Cloudflare	HTTP/2 200 with Set-Cookie: refresh_token=... and session_hint=1; Domain=.jesspete.shop
External web login page through Cloudflare	HTTP/2 200
Sanity check script	10/10 PASS
All 4 containers	healthy
Files Modified
File	Change
docker/docker-compose-z-dev-sandbox.yml	Enhanced SESSION_HINT_COOKIE_DOMAIN comment + commented override line for Z_SANDBOX_SESSION_HINT_DOMAIN
docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md	Expanded §2.1 with all three env vars in a table, example restart command, and verification curl test
