Objective
- Deploy LedgerSG from GitHub repo https://github.com/nordeim/ledgersg.git to Hostinger VPS 194.164.64.163 via SSH, run tests per docs/session_412.md, clean up unused binaries/data, update Node to v24.24.0, and distill the whole process into a reusable SKILL.md.
Requirements
- SSH: ssh -p 65002 u413004886@194.164.64.163 -i /home/pete/.ssh/id_ed25519-host-jp890
- Proceed on best judgment for open questions/decisions without blocking on the user.
- Final deployment report must be at ~/codebase_deployment_and_testing_status.md on the VPS.
- Cleanup: rm -rf old/unused PG binary+data folders, keep only what the final ledgersg deployment needs; clean/re-link ~/bin; re-link node24 (node, npm, npx) in ~/bin; delete unused redis folders; clean PATH/LD_LIBRARY_PATH in VPS ~/.profile.
- Node update: from 24.11 to https://nodejs.org/dist/v24.24.0/node-v24.24.0-linux-x64.tar.xz, extracted to same ~/node24/; use uv pip install zstandard and the user's python tarfile/zstandard snippet.
- SKILL.md named ledgersg-hostinger-vps-deployment_SKILL.md: start with discovered Hostinger VPS OS environment/quirks/compromises, validated step-by-step procedure with snippets, end with lessons/pitfalls, appendix with bash/python installation scripts for third-party binaries in fenced code blocks.
Decisions
- Dedicated PG cluster ~/pgdata on :5432, socket ~/pgrun; pre-existing stopped ~/pgdata2:5433 left untouched initially (deleted in cleanup) because repo scripts assume :5432 and its contents were unknown.
- PostgreSQL via Unix socket (DB_HOST=/home/u413004886/pgrun) everywhere because loopback TCP is dead on this CageFS host (connect to own 127.0.0.1 listener = ECONNREFUSED); servers bind 0.0.0.0, clients use public IP 194.164.64.163 hairpin.
- Redis built from source with zig cc (make -j1 CC="$HOME/zig/zig cc" MALLOC=libc), sequential only, because no gcc/cc/clang exists, g++ -x c breaks Redis Lua deps, parallel zig fails SystemResources.
- Redis on TCP :16379 + requirepass (~/.redis_pass, mode 600), REDIS_URL=redis://:<pass>@194.164.64.163:16379/0, because port 6379 is cage-blocked and unix:// REDIS_URL breaks Celery backend/broker tests.
- Dev-path serving (Django runserver + next dev --webpack, taskset-pinned) bound 0.0.0.0, reached via public IP; production hardening (gunicorn/nginx/systemd) deferred — no root/sudo/systemd.
- Next dev with --webpack (Turbopack inotify dies in CageFS) and taskset -c 0,1 for Next/vitest/ruff/pytest/Playwright (64 visible CPUs → worker-farm EAGAIN/pthread_create failures).
- Node 24.x in ~/node24 (not Node 26) because Node 26 breaks one vitest file (localStorage shadowed); originally v24.11.0, later updated to v24.24.0 at user request.
- Four host-adaptation patches on VPS copy only (listed in Relevant Files / Important Context), not committed upstream.
- e2e recorded as environment-blocked rather than app-red, based on repeated Chromium launch/resize pthread_create: Resource temporarily unavailable (11) evidence.
Work State
Completed
- Repo on VPS pulled/updated to 2fb03f39 (on top of P205 2e3c1a2d); deployment tree at ~/ledgersg.
- PostgreSQL 17.4 rootless cluster running from ~/pgsql, cluster ~/pgdata, socket ~/pgrun; roles ledgersg (SUPERUSER, pw ledgersg_secret_to_change) + ledgersg_app (pw CHANGE_ME_IN_PRODUCTION via --set=app_password=CHANGE_ME_IN_PRODUCTION); DBs ledgersg_dev + test_ledgersg_dev loaded with SQL-First schema: 42 objects / 141 policies each.
- Contrib extensions (pg_trgm, btree_gist, pgcrypto) installed by extracting exact-match postgresql17-contrib-17.4-1PGDG.rhel9.x86_64.rpm via rpmfile+zstandard into ~/pgsql (original extraction lacked them; schema load initially failed at pg_trgm.control missing).
- Redis 7.2.5 built with zig cc, binary at ~/redis/root/usr/bin/redis-server, data ~/redis/data; verified AUTH +OK / PING +PONG / SELECT +OK on :16379.
- Backend venv ~/ledgersg/apps/backend/.venv (Python 3.13.18, Django 6.0.10); web npm install clean (0 vulns); Playwright chromium-1208 full + headless shell + ffmpeg installed.
- Services started via scripts/daemonize.py: backend :8000 (ledgersg role), backend :8001 (ledgersg_app), web :3000 (next dev --webpack, taskset); in-box health verified 200/200/307 repeatedly (after restarts).
- Demo substrate bootstrapped via scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000 — exit 0 (bank account, invoice, APPROVED credit note, F5 return).
- Tests: pytest first run 3564 passed/29 failed/1 skipped → root-caused all 29 to host topology → targeted rerun 29/29 passed → full clean rerun 3593 passed, 1 skipped, skip cleared separately with PGBIN_PSQL+DB_HOST env → effectively 3594/3594. vitest 1311/1312 under Node 26; the 1 failure passes 19/19 under Node 24 (file src/lib/__tests__/api-client-auth.test.ts) → effectively 1312/1312 (also re-verified 19/19 under v24.24.0). rls_smoke 17/17 as ledgersg_app against :8001. Ruff (both gates), tsc --noEmit, eslint all clean (exit 0).
- Cleanup done (~940MB freed): deleted ~/pgdata2, ~/pgrun2, ~/redis-build{,2,3}, ~/zig, ~/zig.tar.xz, ~/node-v26.15.0-linux-x64, ~/node24.tar.xz, ~/client.rpm, ~/libs.rpm, ~/server.rpm, ~/contrib174.rpm, ~/debian-binary; kept ~/pgsql, ~/pgdata, ~/pgrun, ~/redis, ~/node24, ~/ledgersg, ~/tools, ~/.venv, small pg-*.sh/md + extract_rpm.py.
- ~/bin re-linked: node/npm/npx/corepack → ~/node24/bin/*; all PG tools → ~/pgsql/usr/pgsql-17/bin/* (were broken links to nonexistent usr/lib/postgresql/17/bin); bogus * symlink removed; no broken links remain.
- ~/.profile cleaned: backup at ~/.profile.bak-20261213; single PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH" and single LD_LIBRARY_PATH="$HOME/pgsql/usr/pgsql-17/lib:$HOME/pgsql/usr/lib:…"; banner/venv preserved; fresh login verified Node/npm/psql/Python versions.
- Node updated 24.11.0 → v24.24.0 (npm 11.21.3) in ~/node24/ at user request: uv pip install zstandard done (0.26.0 into ~/.venv); user's zstd snippet failed Unknown frame descriptor (tarball is XZ), fell back to tarfile r:xz; staged, verified, swapped, old deleted; ~/bin symlinks unchanged; API still 200 after swap.
- Deployment report written and uploaded: VPS ~/codebase_deployment_and_testing_status.md and local repo copy; updated for Node v24.24.0 and re-uploaded.
- SKILL.md created: local /home/project/Ledger-SG/ledgersg-hostinger-vps-deployment_SKILL.md (1,043 lines, ~50KB, fences balanced) and uploaded copy at VPS ~/ledgersg-hostinger-vps-deployment_SKILL.md.
Active
- (none) — all user-requested tasks in the session were completed in the final turns.
Blocked
- e2e:full (86 tests) not completable on this cage: Chromium launch/resize dies with pthread_create: Resource temporarily unavailable (11) / browserType.launch: Target page, context or browser has been closed / worker SIGABRT. Best observed: mobile-nav-ci.spec.ts 11 passed / 4 failed (headless-shell default; the 4 failures are setViewportSize-first tests). Full-Chrome config: 83 launch failures. SwiftShader/ANGLE/--single-process/thread-reduction args did not cure it. Runner substrate mint/teardown works; forced-reset legs skip by design (runner pattern runserver 127.0.0.1:8000 vs ours 0.0.0.0:8000).
- Public internet reachability on :8000/:8001/:3000 unverified/blocked: in-box curls via public IP succeed (200/307) but workstation curls time out — Hostinger appears to drop inbound non-standard ports. Public access needs Apache domain proxy on 80/443 (~/domains/<domain>/public_html exists) — not configured (no domain specified).
- No reboot persistence possible: host has no crontab/cron/at/systemctl binaries (crontab: command not found); daemons were repeatedly killed during host freezes/load storms and needed manual restarts (PG died twice with could not fork … Resource temporarily unavailable).
Next Move
1. If continuing: verify services in-box (curl http://194.164.64.163:8000/api/v1/health/, :8001, :3000/); restart per SKILL Appendix A.9 if down (PG pg_ctl -D ~/pgdata start, Redis with ~/.redis_pass, daemonize backends/web).
2. If user wants public access: configure Apache reverse proxy on their Hostinger domain (80/443) to the services, then production hardening per report §8 / SKILL §13.1 (production settings, DEBUG=false, real SECRET_KEY, gunicorn/standalone build, rotate ledgersg_app + Redis passwords, HTTPS WebAuthn origin).
3. If retrying e2e: use headless-shell default config (no launchOptions), Node 24, CI= empty, PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000, run in quiet load windows; expect resize-test failures from cage thread limits and record honestly.
4. Optionally upstream the two env-seam patches (ALLOWED_HOSTS in development.py, TEST_REDIS_URL in testing.py) — recommended in report, not done.
Relevant Files
- /home/project/Ledger-SG/ledgersg-hostinger-vps-deployment_SKILL.md: final distilled deployment skill (local copy; also on VPS at ~/ledgersg-hostinger-vps-deployment_SKILL.md)
- /home/project/Ledger-SG/codebase_deployment_and_testing_status.md: deployment+testing status report (also uploaded to VPS ~/codebase_deployment_and_testing_status.md)
- ~/ledgersg (VPS /home/u413004886/ledgersg): deployed tree @ 2fb03f39 with 4 host-adaptation patches as uncommitted modifications (see Important Context)
- ~/pgdata + ~/pgrun (VPS): active PG 17 cluster + socket dir; ~/pgsql: PG binaries incl. contrib
- ~/redis/root/usr/bin/redis-server (VPS): built Redis binary; ~/redis/data, ~/redis/redis.log, ~/redis/redis.pid; password in ~/.redis_pass
- ~/node24 (VPS): Node v24.24.0 install; ~/bin/node|npm|npx symlinks point here
- ~/.profile + ~/.profile.bak-20261213 (VPS): cleaned profile and its backup
- ~/ledgersg/apps/backend/.env (VPS): socket DB_HOST, TCP Redis URL, public-IP CORS/hosts (contains secrets — do not print)
- ~/ledgersg/apps/web/.env.local (VPS): NEXT_PUBLIC_API_URL=http://194.164.64.163:8000
- /tmp/opencode/deploy/step*.sh (workstation): all deployment step scripts used (step1–step51), pattern: write locally → scp to VPS /tmp/stepN.sh → bash it
- docs/DEPLOYMENT.md, docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md, docs/session_412.md (repo): canonical deploy guide, sandbox-skill twin, and the test matrix (pytest 3594/vitest 1312/e2e 86/rls_smoke 17/17) this deployment reproduced
Important Context
- Host quirks (VPS): CageFS shared RHEL9; loopback TCP dead (bind OK, connect ECONNREFUSED even same-process) — use Unix sockets or public-IP hairpin (194.164.64.163, bind 0.0.0.0); port 6379 blocked (use 16379); inbound internet to non-standard ports firewalled (in-box curls OK, workstation curls to :8000/:3000 time out; SSH :65002 works externally); no gcc/cc/clang (only g++ 11.5 + make — g++ -x c breaks Redis Lua build, use zig cc -j1); 64 CPUs visible → worker farms die EAGAIN/pthread_create (11) — wrap heavy tools in taskset -c 0,1; /tmp is noexec; no /etc/os-release, no working ss//proc/net/tcp; host load 25–35 sustained; ~50-min freeze occurred (SSH auth OK but session channel instantly closed, HTTP dead, recovered spontaneously; PG died at could not fork "autovacuum worker": Resource temporarily unavailable).
- Canonical-host rule here: everything uses the public-IP hostname form (page + API) — mixing localhost/IP breaks the SameSite refresh cookie.
- VPS host-adaptation patches (uncommitted modifications in ~/ledgersg, git status shows exactly these 8 files): apps/backend/config/settings/development.py (ALLOWED_HOSTS env-driven via _cors_config, wrapped for E501), apps/backend/config/settings/testing.py (cache LOCATION from TEST_REDIS_URL, default unchanged), 5 test files with DSN host=127.0.0.1 → host=/home/u413004886/pgrun (tests/security/test_beat_rls_discovery_p174.py, test_mfa_rls_select_policies_p160.py, test_lister_default_rung_p177.py, test_mfa_rls_write_policies_p147.py, tests/gst/test_reminder_rls_p177.py), apps/web/playwright.config.ts (webServer.url honors PLAYWRIGHT_BASE_URL; launchOptions experiments were reverted — keep stock config + headless shell).
- Test invocations that worked: pytest single-process only (never -n), taskset -c 0,1 .venv/bin/python -m pytest -q -rs with TEST_REDIS_URL=redis://:<pass>@194.164.64.163:16379/1; clear the one skip with DB_HOST=$HOME/pgrun DB_USER=ledgersg PGBIN_PSQL=$HOME/pgsql/usr/pgsql-17/bin/psql on test_docker_backend_stack_p110.py::TestSchemaFreshBootOrderingP110::test_the_live_on_error_stop_fresh_boot_load; rls_smoke from repo root: apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log; vitest must run under Node 24 (Node 26 breaks api-client-auth.test.ts P17/FE-L5 via localStorage undefined).
- Service start pattern: scripts/daemonize.py <name> <log> <cwd> /usr/bin/bash -lc 'exec …' (bare nohup gets reaped); pidfiles /tmp/daemon-{backend,backend8001,web}.pid; logs /tmp/backend.log, /tmp/backend-8001.log, /tmp/web.log (backend log path must stay canonical /tmp/backend.log for e2e/email-token specs).
- Web dev server must use --webpack (Turbopack inotify dies); if web spins at high CPU after duplicate-server episodes, pkill -f next-server, rm -rf apps/web/.next, restart one instance.
- Redis password file: ~/.redis_pass on VPS (mode 600, generated via secrets.token_urlsafe(24)); ledgersg_app password is documented dev default CHANGE_ME_IN_PRODUCTION (schema bootstrap seam --set=app_password=…) — 13 RLS tests depend on it.
- Working method that avoided quoting disasters: write step scripts locally under /tmp/opencode/deploy/, scp to VPS /tmp/stepN.sh, run with bash; long jobs via nohup … > /tmp/<job>.log 2>&1 & + poll logs. Avoid broad pkill -f patterns (they match daemonized services) — kill by pidfile/PID.
- Local workstation repo state: only new untracked files from this session are codebase_deployment_and_testing_status.md and ledgersg-hostinger-vps-deployment_SKILL.md at repo root (nothing committed/pushed by this session).

---

Yes — and it's now live. https://velvety-olivedrab-narwhal-24.hostingersite.com/ serves the full LedgerSG stack (frontend + API, same-origin), verified from outside the VPS.
What I tested (all measured, not assumed)
Approach	Result
.htaccess [P] proxy rewrite	LiteSpeed degrades it to a 302 redirect to the raw IP:3000 — externally firewalled, useless
PHP reverse proxy over TCP	Every connect refused from the PHP context — loopback and the public-IP hairpin that works fine from shell processes
PHP proxy over Unix sockets + TCP bridge	Works end-to-end (deployed below)
I also read hostinger-headless_SKILL.md: the official flow deploys frontends as managed type:"nodejs" apps via the Hostinger connector, but that needs the connector's OAuth sign-in and the full skill folder (run-log.mjs, connect/, steps/ — none exist here, only the orchestrator .md), and it wouldn't expose the Django backend anyway. The PHP-proxy route achieves the same public URL using only in-cage parts.
Deployed architecture
browser ─HTTPS─> hcdn edge ─> LiteSpeed (.htaccess front controller)
  └─> public_html/index.php (PHP proxy)
        ├─ /api/* ─unix ~/pgrun/api.sock─> bridge ─> Django :8000
        └─ /*     ─unix ~/pgrun/web.sock─> bridge ─> Next standalone :3000
- public_html/.htaccess + index.php (proxy: buffers/decodes chunked responses, rewrites Location hosts, preserves multiple Set-Cookie, rebuilds multipart bodies from $_FILES since php://input is empty for them)
- ~/unixbridge.py ×2 (daemonized as bridge-web/bridge-api)
- Placeholder preserved as default.php.hostinger-placeholder.bak — revert = move it back, delete index.php/.htaccess
- Same-origin envs: NEXT_PUBLIC_API_URL=https://<domain> (baked in; served CSP shows connect-src 'self' https://velvety-…), backend ALLOWED_HOSTS/CORS/INVITATION_WEB_URL/WEBAUTHN_* set to the domain — passkeys now have a real HTTPS origin
- Web cut over from next dev to the production standalone server. Cage build form that works: CIRCLE_NODE_TOTAL=3 npx next build --webpack (Turbopack build dies in its CSS worker; the default 24 page-data workers die with spawn EAGAIN)
Verified externally (workstation → domain)
Root 307 → /dashboard · /login 200 with real chunks/CSS · /api/v1/health/ 200 · login 200 (demo@ledgersg.sg / demo1234pass — tokens + Secure; HttpOnly cookies relayed) · /auth/me/ 200 · cookie-jar refresh 200 · multipart statement import 201 (probe row deleted after, substrate restored) · every response carries x-ledgerproxy: php-unix-socket
Caveats
- The two bridges are load-bearing (502 if they die) — now included in the SKILL's A.9 survival restart.
- Verification is HTTP-level (curl); no real-browser session was driven (Chromium remains cage-blocked from earlier work).
- WebSocket upgrades return 426 through the proxy — only affects dev-server HMR, which production standalone doesn't use.
Updated and uploaded: ledgersg-hostinger-vps-deployment_SKILL.md (§15 + A.10/A.11 with full bridge/proxy sources, 1,447 lines) and the deployment report (addendum superseding the earlier "public reachability blocked" note) — copies on the VPS and in this repo.

---

Yes — implemented, running, and proven with live kill tests.
What runs now
A single detached watchdog daemon (~/ledgersg_watchdog.py, started via the repo's daemonize.py so it survives SSH logout) supervises all four named services — PostgreSQL 17, Redis, API backend, standalone web frontend — plus backend8001 and the two PHP-proxy bridges the public domain depends on.
- Checks every 15s: PG via SELECT 1 on its Unix socket, Redis via AUTH/PING, both backends + web via HTTP health on the public-IP hairpin, bridges via a live request through each socket
- Restart policy: after 3 consecutive failures (~45s), stop the old process by pidfile (verifying /proc/<pid>/cmdline first — SIGTERM, then SIGKILL after 10s for wedged processes), start fresh via daemonize.py; per-service backoff 60s → 300s cap
- Host-distress guard: if 4+ services fail together (host freeze signature), it defers all restarts that tick instead of restart-storming an already drowning host
- Single-instance via flock; heartbeat at ~/watchdog.heartbeat, decisions in ~/logs/watchdog.log
Proven autonomously (not theoretical)
1. backend8001 killed → watchdog restarted it unaided in ~33s (new PID, healthy)
2. Web SIGSTOP-frozen (wedged-but-alive) → detected by timeout, SIGTERM→SIGKILL, restarted, healthy in ~50s
Post-test: exactly one instance of every service, --status all UP, domain externally 307/200/200.
Operate it
python3 ~/ledgersg_watchdog.py --status   # UP/DOWN table, read-only
tail -f ~/logs/watchdog.log               # restart decisions
cat ~/watchdog.heartbeat                  # liveness at a glance
kill $(cat /tmp/daemon-watchdog.pid)      # stop watchdog (services keep running)
Honest limit
There's no cron/systemd/at in this cage, so nothing revives the watchdog itself if the host kills it or the account reboots — if watchdog.heartbeat goes stale, restarting the watchdog (one command in SKILL A.12) is the only manual step left; it then converges every service by itself. The manual A.9 restart script remains as fallback.
Distilled into the SKILL (§13 pointer + A.12 full source/ops, now 1,908 lines) and the deployment report (Addendum 2), copies updated on both VPS and this repo.

Both documents updated and synced (SHA-256 verified identical on VPS and this repo; watchdog re-checked live: 7/7 UP, heartbeat 13s fresh).
ledgersg-hostinger-vps-deployment_SKILL.md (§13, now a full keep-alive runbook)
- Supervision table — each service (PG17, Redis, backend8000/8001, web, both bridges), its in-cage-safe health check, pidfile + cmdline-token stop guard, and restart action
- The method — 15s tick, restart after 3 consecutive failures, per-service backoff 60s→300s, host-distress guard (≥4 simultaneous failures defers restarts), SIGTERM→SIGKILL stop discipline with /proc token verification, heartbeat/flock/log self-maintenance
- Install/start/stop — exact commands (daemonize.py watchdog …, --status/--once semantics incl. the flock refusal)
- Log-reading glossary — every line type (DOWN xN, RESTARTING, host distress suspected, cmdline mismatch … refusing, …) and what it means
- Verification proofs — the two live kill tests with timestamps/PIDs (dead backend8001 revived unaided; SIGSTOP-wedged web SIGKILL-restarted)
- Limits — nothing revives the watchdog itself; heartbeat staleness is the detector
- Appendix A.12 — full deployed source, verified byte-identical to ~/ledgersg_watchdog.py on the VPS (sha 38e9b55a…, 409 lines)
codebase_deployment_and_testing_status.md (Addendum 2 rewritten)
Deployed artefacts table, supervised-service checks, restart policy, both verification proofs with timestamps, operations cheat-sheet (--status, log tail, heartbeat, stop/restart watchdog), and the host-imposed limit with the external-monitoring recommendation.
The one-line summary now in both docs: within host uptime, any single-service outage self-heals in ~1–2 minutes with no operator action; if ~/watchdog.heartbeat ever goes stale, restarting the watchdog is the only manual step left.

---

sign-in to `https://velvety-olivedrab-narwhal-24.hostingersite.com/login/?redirect=%2Fdashboard%2F` seems to not working
+3 thoughts
Let me reproduce it — first checking whether the domain/API/login are healthy right now, and what the backend log says about recent sign-in attempts:
+1 command, 1 edit
Found the symptom's cause immediately: the login page loads, but every /api/* call returns 502 Bad Gateway: upstream socket unavailable (/home/u413004886/pgrun/api.sock) — the API bridge socket is dead. Checking what the watchdog sees and why it hasn't revived it:
+1 command, 2 thoughts
Root cause found — and it's a watchdog design bug, not the login: PostgreSQL, Redis, backend8000 and bridge-api all died together (5 of 7 services down), and my host-distress guard then deadlocked recovery: with ≥4 down it defers restarts every tick, forever, because nothing recovers on its own. The guard needs a bound: defer briefly, then restart one service per tick in dependency order (PG first).
Recovering the stack manually first, then fixing the guard:
+1 command, 1 edit, 2 thoughts
Stack manually recovered (7/7 UP). Now fixing the guard: bounded deferral (4 ticks ≈ 1 min), then priority-ordered recovery — one service per tick, PostgreSQL first as the root dependency:
+2 commands, 6 edits
Fixed watchdog is live. Now the regression test that reproduces the incident — mass-kill PG + Redis + backend8000 + bridge-api simultaneously and watch autonomous priority recovery:
+2 commands, 1 edit, 1 thought
Mass-kill regression passed perfectly: bounded defer → priority recovery (PG 12:46:14, Redis 12:46:29) → normal policy finished backend8000 + bridge-api (12:46:44) → 7/7 UP in ~105s, fully autonomous. Now the actual browser sign-in test with local Playwright:
+2 commands, 2 edits, 1 thought
Sign-in works now — real Chromium loads the login page, submits, and lands on the authenticated dashboard with live data ("Ledger Demo Pte Ltd", real overdue-invoice count; only benign favicon-404 and pre-login 401 probe noise). Updating both docs with the incident, guard fix, and regression proof:
+2 commands
Fixed — sign-in works again, verified in a real browser. It wasn't the login page or your credentials; the API behind it was down, and my watchdog had a deadlock bug that prevented recovery.
Root cause (two layers)
1. Mass service death: the host killed PostgreSQL, Redis, backend8000, and bridge-api simultaneously (backend8001 survived but 500'd with no database). Every /api/* call failed — through the domain you saw the login page fine, but sign-in POSTs hit 502 Bad Gateway: upstream socket unavailable.
2. Watchdog distress-guard deadlock (my bug): the guard deferred all restarts whenever ≥4 services were down in a tick. With 5 permanently down, every tick deferred again — forever. The log showed host distress suspected — deferring repeating every 15s until I intervened manually.
Fix
- Manually recovered PG/Redis/backend8000/bridge-api (7/7 UP)
- Made the guard bounded: defer 4 ticks (~1 min, still protects against freeze-storms), then priority recovery — one restart per tick in dependency order (PostgreSQL → Redis → bridge-api → backends → web), respecting backoffs
- Regression test: mass-killed PG+Redis+backend8000+bridge-api again → defer ticks → PG restarted → Redis → backends/bridges followed → 7/7 UP in ~105s, fully unaided
Browser verification
Real Chromium (Playwright, this workstation) against your exact URL: page loads, demo credentials submit, authenticated dashboard renders with live data (org, user, overdue invoices). Only benign noise: favicon 404 and the expected pre-login 401 probe.
Please retry sign-in now — it should go straight through.
Both docs updated and synced (hash-verified): SKILL §13 policy point 4 + log glossary + mass-kill proof #3 + refreshed A.12 source (byte-identical to the deployed watchdog); report Addendum 3 with the incident timeline. The lesson is recorded in both: any "defer when everything is broken" guard needs a bound and a dependency-ordered escape hatch — unbounded deferral is indistinguishable from giving up.

---

Yes — that's exactly how the frontend itself talks to it. Let me prove it live with programmatic calls (health, login → token, authenticated endpoints) and check the token lifetime config:
+2 commands, 1 thought, 1 tool
Yes — verified live just now. The base URL is:
https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1
Proof (executed from this workstation)
- GET /api/v1/health/ → 200 {"status":"healthy","database":"connected",…} (no auth needed)
- POST /api/v1/auth/login/ with demo credentials → 200 + JWT access token
- GET /api/v1/auth/me/ with that token → 200, user profile
- GET /api/v1/auth/organisations/ → 200, org Ledger Demo Pte Ltd
- GET /api/v1/{org_id}/banking/bank-accounts/ → 200, real account
- GET /api/v1/{org_id}/invoicing/documents/?limit=1 → 200, real invoice
How auth works for scripts
1. POST /auth/login/ (or /auth/register/) with {"email","password"} JSON → returns tokens.access + tokens.refresh
2. Send Authorization: Bearer <access> on every call. This deployment runs development settings: access token 1 hour, refresh token 30 days (production settings tighten to 15 min / 7 days). Refresh via POST /auth/refresh/ with the refresh token in the JSON body — the HttpOnly-cookie flow is the browser variant of the same endpoint.
3. Most resources are org-scoped: /api/v1/{org_id}/…. Lists return {results, count} with ?limit=&offset= + ?search=.
Minimal example:
B=https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1
TOK=$(curl -s -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' $B/auth/login/ \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['tokens']['access'])")
curl -s -H "Authorization: Bearer $TOK" $B/auth/me/
import urllib.request, json
B = "https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1"
req = urllib.request.Request(B + "/auth/login/", data=json.dumps(
    {"email": "demo@ledgersg.sg", "password": "demo1234pass"}).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
tok = json.loads(urllib.request.urlopen(req).read())["tokens"]["access"]
req = urllib.request.Request(B + "/auth/me/", headers={"Authorization": f"Bearer {tok}"})
print(urllib.request.urlopen(req).read().decode())
Caveats: this is the demo/dev-settings instance (demo substrate data — treat accordingly), standard rate limits apply (anon/user throttles per IP/user), keep trailing slashes on paths, and CORS doesn't affect non-browser clients.
