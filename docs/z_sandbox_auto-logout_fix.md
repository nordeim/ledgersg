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
