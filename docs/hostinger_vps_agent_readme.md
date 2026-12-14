Both verified. Summary:
VPS after restart — all daemonized processes running correctly
The cage restarted ~21:30 UTC and the stack self-recovered without manual starts: watchdog/guard start lines at 21:29:37 (via the login-profile ensure), services back in dependency order. Current verified state:
- PostgreSQL 17 (running, pg_ctl confirmed), Redis :16379, backend :8000, backend :8001, Next standalone :3000, both bridges — all alive, pidfile-verified; in-box curls 200/200/307; watchdog --status 7/7 UP, heartbeat fresh
- Domain externally: root 307, login 200, API health 200
One defect found and fixed: watchdog/guard pidfiles pointed at dead PIDs (a flock-refused respawn clobbered the pre-exec pidfile). The watchdog now rewrites its own pidfile after acquiring the flock — redeployed, restarted, pidfile == actual PID for both (2962172 / 2962191).
Local monitor — relocated per your instruction, installed via sudo
- Script: /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py — filled in from your template (previous poller logic, staleness-first ordering, shebang /opt/venv/bin/python3). Nothing cron-driven lives in /tmp anymore — the reboot wiped my /tmp/opencode staging (I recovered the watchdog source from the SKILL embed, which is why it's kept byte-identical).
- Job: /etc/cron.d/pete-jobs (root-owned 644, installed with sudo tee), exactly your line:
*/2 * * * * pete /opt/venv/bin/python3 /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py
- Old ~/bin/ledgersg-vps-poll.py retired; user pete crontab empty (its spool didn't survive the reboot — another reason cron.d is the durable home); cron daemon active + enabled across the reboot.
- Proven firing unattended: journal shows CRON (pete) CMD (/opt/venv/bin/python3 …/hostinger-vps-watchdog-monitor.py) at 06:20:01 and 06:22:01, each with an all-UP poll line (heartbeat age 2–3s).
Docs updated and hash-synced everywhere (SKILL §13 + refreshed A.12 embed; report Addendum 5). Note the root-level *.md files are symlinks into docs/, so there's a single canonical copy of each.

Objective
- Deploy LedgerSG from https://github.com/nordeim/ledgersg.git to Hostinger VPS 194.164.64.163, run tests per docs/session_412.md, clean up unused binaries/data, update Node to v24.24.0, serve it publicly via the Hostinger domain, keep all services alive via watchdog + external cron monitoring, and distill everything into report + SKILL documents.
Requirements
- SSH: ssh -p 65002 u413004886@194.164.64.163 -i /home/pete/.ssh/id_ed25519-host-jp890; proceed on best judgment without blocking on the user.
- Final deployment report at ~/codebase_deployment_and_testing_status.md on the VPS.
- Cleanup: remove old/unused PG binary+data and redis folders, keep only what the final deployment needs; clean/re-link ~/bin (node24 node/npm/npx); clean PATH/LD_LIBRARY_PATH in VPS ~/.profile.
- Node update 24.11 → v24.24.0 from https://nodejs.org/dist/v24.24.0/node-v24.24.0-linux-x64.tar.xz into ~/node24/ using uv pip install zstandard + tarfile/zstandard snippet.
- SKILL.md named ledgersg-hostinger-vps-deployment_SKILL.md: discovered environment/quirks first, validated step-by-step procedure, lessons/pitfalls, appendix installer scripts in fenced blocks.
- Public serving explored via PHP rewrite/other means on https://velvety-olivedrab-narwhal-24.hostingersite.com/ (docroot ~/domains/velvety-olivedrab-narwhal-24.hostingersite.com/public_html/default.php).
- Keep-alive: health-check + auto-restart for frontend web, API backend, PG17, Redis as a background process; document process/method in status.md + SKILL.md.
- Local monitoring cron (user pete) must run a script persisted in /home/project/Ledger-SG/docs/ — never /tmp (wiped on reboot) — installed via sudo using the user's template /etc/cron.d/pete-jobs:
*/2 * * * * pete /opt/venv/bin/python3 /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py
Decisions
- Dedicated PG cluster ~/pgdata on :5432, socket ~/pgrun; deleted superseded ~/pgdata2 in cleanup.
- PostgreSQL via Unix socket (DB_HOST=/home/u413004886/pgrun) everywhere; servers bind 0.0.0.0, clients use public-IP hairpin 194.164.64.163 (loopback TCP dead in cage).
- Redis 7.2.5 built with zig cc sequentially (make -j1 CC="$HOME/zig/zig cc" MALLOC=libc); TCP :16379 + requirepass (~/.redis_pass), because :6379 is cage-blocked and unix:// REDIS_URL breaks Celery/tests.
- Node v24.x in ~/node24 (v24.24.0 final, npm 11.21.3), linked from ~/bin; Node 26 rejected (breaks one vitest file).
- Everything heavy under taskset -c 0,1; Next dev uses --webpack; production web is standalone (node .next/standalone/server.js).
- Four host-adaptation patches on VPS copy only (SETTINGS development.py ALLOWED_HOSTS env, testing.py TEST_REDIS_URL, 5 test-file socket DSNs, playwright.config.ts PLAYWRIGHT_BASE_URL), uncommitted upstream.
- Public domain serving via PHP front-controller proxy over Unix sockets: .htaccess [P] rewrite degrades to 302 redirect and PHP-context TCP (loopback + hairpin) is refused, so PHP relays via ~/unixbridge.py bridges (~/pgrun/api.sock→Django :8000 for /api/*, ~/pgrun/web.sock→Next :3000 otherwise); placeholder kept as default.php.hostinger-placeholder.bak.
- Same-origin envs on the domain: NEXT_PUBLIC_API_URL=https://velvety-olivedrab-narwhal-24.hostingersite.com, backend ALLOWED_HOSTS/CORS_ALLOWED_ORIGINS/INVITATION_WEB_URL/WEBAUTHN_ORIGIN/WEBAUTHN_RP_ID set to domain; production build form CIRCLE_NODE_TOTAL=3 npx next build --webpack + copy .next/static.
- Keep-alive layers: watchdog daemon → guard (--guard, heartbeat-age revival) → ~/.profile ensure on SSH login → workstation cron.d poller; watchdog restarts are byte-identical daemonize.py commands.
- Watchdog distress guard is bounded: defer 4 ticks (~1 min), then priority recovery one-per-tick (postgresql → redis → bridge-api → backend8000 → backend8001 → bridge-web → web); unbounded deferral caused a real deadlock outage 2026-12-13.
- PostgreSQL max_connections raised 50 → 100 via ALTER SYSTEM (connection-slot exhaustion FATALs at 12:55/13:42:54 caused backend8001 500 flaps).
- Watchdog/guard rewrite their own pidfiles after acquiring flock (daemonize pre-exec pidfile gets clobbered by flock-refused respawns).
- Local monitor canonicalized to /etc/cron.d/pete-jobs (sudo, root 644) + project-docs script; user pete crontab intentionally empty; old ~/bin/ledgersg-vps-poll.py retired/deleted.
- e2e recorded as environment-blocked (cage thread limits), not app-red.
Work State
Completed
- Repo on VPS at ~/ledgersg @ 2fb03f39 (on P205 2e3c1a2d); PG17.4 rootless cluster ~/pgdata + socket ~/pgrun, DBs ledgersg_dev + test_ledgersg_dev schema 42 objects / 141 policies; roles ledgersg + ledgersg_app (dev password CHANGE_ME_IN_PRODUCTION via --set=app_password=).
- Contrib extensions extracted via rpmfile+zstandard into ~/pgsql; Redis built/running authenticated on :16379; backend venv Django 6.0.10; web deps clean; Playwright browsers installed.
- Tests: pytest 3594/3594 (skip cleared via PGBIN_PSQL+DB_HOST), vitest 1312/1312 under Node 24, rls_smoke 17/17 on :8001, ruff/tsc/eslint clean; demo substrate bootstrapped.
- Cleanup done (~940MB freed); ~/bin relinked (node/npm/npx/corepack → ~/node24, PG tools → ~/pgsql/usr/pgsql-17/bin/*, no broken links); ~/.profile cleaned (backup ~/.profile.bak-20261213, verified fresh login).
- Node updated to v24.24.0 in ~/node24/ (zstd snippet fails on XZ tarball → tarfile r:xz fallback, staged/verified/swapped).
- Public domain serving deployed and externally verified: / 307, /login 200, chunks/CSS 200, /api/v1/health/ 200, login POST 200 (cookies relayed), cookie refresh 200, multipart statement import 201 imported=1 (probe row deleted).
- Watchdog deployed (~/ledgersg_watchdog.py, daemonized watchdog/watchdog-guard, logs ~/logs/watchdog.log, ~/logs/watchdog-guard.log, heartbeat ~/watchdog.heartbeat): kill-test backend8001 revived ~33s; SIGSTOP-wedged web SIGKILL-restarted ~50s; mass-kill regression (PG+Redis+backend8000+bridge-api) recovered 7/7 in ~105s unaided after bounded-guard fix.
- Sign-in outage diagnosed/fixed (mass service death + unbounded distress deferral deadlock): manual recovery + guard fix; real-Chromium Playwright sign-in verified (dashboard renders, only favicon 404 + pre-login 401 noise).
- Programmatic API access verified live: health/login/me/organisations/org-scoped bank-accounts + documents all 200 via https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1.
- Post-reboot (2026-12-14) verification: VPS cage restart ~21:30 UTC self-recovered via profile ensure → watchdog priority restart; all services/pidfiles verified alive; watchdog pidfile self-heal fix redeployed (pidfile == actual PID).
- Local cron monitor relocated to project docs + /etc/cron.d/pete-jobs via sudo; cron daemon enabled/active across reboot; unattended firing proven (journal CMD lines 06:20:01/06:22:01 local); poller staleness-ordering bug found/fixed in testing; tier-1 (profile) revival proven (watchdog+guard respawned, pids 1495080/1494977).
- Docs updated + hash-synced local/VPS: SKILL (2174 lines, §13 runbook + A.10–A.12, A.12 embed byte-identical to deployed watchdog) and report (446 lines, Addenda 1–5).
Active
- (none) — all user-requested tasks through 2026-12-14 completed.
Blocked
- e2e:full (86) not completable in cage: Chromium pthread_create: Resource temporarily unavailable (11) on launch/resize; best observed mobile-nav-ci 11 passed/4 failed; same specs pass 86/86 on canonical sandbox.
- No in-cage scheduler exists (no cron/at/systemd usable in VPS cage): watchdog revival depends on guard/profile/local-workstation layers; if workstation is off and guard+profile paths both fail, recovery waits for next SSH login or manual A.9.
Next Move
1. Verify liveness: curl https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1/health/, SSH python3 ~/ledgersg_watchdog.py --status, heartbeat age in ~/watchdog.heartbeat; check local poller log ~/.local/state/ledgersg-poller/poller.log.
2. If services down: restart watchdog first per SKILL A.12 (it converges services); manual fallback A.9 (PG pg_ctl start → Redis with ~/.redis_pass → backends/bridges/web via daemonize.py).
3. Optional production hardening (report §8/SKILL §13.1): production settings, DEBUG=false, real SECRET_KEY, rotate ledgersg_app/Redis passwords, HTTPS WebAuthn already possible on domain.
4. Optional: retry e2e in quiet load windows with stock config + headless shell, Node 24; optionally upstream env-seam patches (ALLOWED_HOSTS, TEST_REDIS_URL).
Relevant Files
- /home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md: canonical deployment SKILL (root /home/project/Ledger-SG/ledgersg-hostinger-vps-deployment_SKILL.md is a symlink to it); VPS copy ~/ledgersg-hostinger-vps-deployment_SKILL.md.
- /home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md: canonical status report (root codebase_deployment_and_testing_status.md is a symlink); VPS copy ~/codebase_deployment_and_testing_status.md.
- /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py: workstation cron poller script (canonical, reboot-persistent).
- /etc/cron.d/pete-jobs: sudo-installed cron.d entry running the docs monitor every 2 min as pete.
- ~/.local/state/ledgersg-poller/poller.log: local poller log (workstation).
- ~/ledgersg (VPS): deployed tree @ 2fb03f39 with 8 uncommitted host-adaptation files; .env files contain secrets (do not print).
- ~/ledgersg_watchdog.py (VPS): watchdog + --guard source; ~/unixbridge.py: Unix→TCP bridges.
- ~/domains/velvety-olivedrab-narwhal-24.hostingersite.com/public_html/index.php + .htaccess: PHP domain proxy; placeholder at default.php.hostinger-placeholder.bak.
- ~/pgdata, ~/pgrun, ~/pgsql (VPS): PG cluster, sockets (web.sock, api.sock, .s.PGSQL.5432), binaries incl. contrib.
- ~/redis/root/usr/bin/redis-server, ~/redis/data: built Redis + data; password file ~/.redis_pass (mode 600, value not recorded here).
- ~/node24 (VPS): Node v24.24.0; ~/.profile (+ backups .bak-20261213, .bak-20261213-watchdog): PATH/LD + watchdog-ensure block.
- scripts/daemonize.py (repo + VPS): double-fork daemonizer used for all services/watchdog/guard; pidfiles /tmp/daemon-*.pid.
Important Context
- Host quirks (VPS CageFS/RHEL9, no root/sudo assumption): loopback TCP dead (bind OK, connect ECONNREFUSED) — use Unix sockets or public-IP hairpin; port 6379 blocked (Redis on 16379); inbound internet to non-standard ports firewalled (in-box curls OK); no gcc/cc/clang (zig cc only); 64 visible CPUs → worker-farm EAGAIN/pthread_create (11) — wrap heavy tools in taskset -c 0,1; /tmp is noexec and wiped on local reboot; host load 25–35 sustained; periodic mass-kill events kill subsets of daemons (2026-12-13 ~12:41 and ~13:43 UTC, cage restart ~21:30 UTC); no /etc/os-release, blind ss//proc/net/tcp.
- Canonical-host rule on domain deployment: everything same-origin https://velvety-olivedrab-narwhal-24.hostingersite.com (page + API …/api/v1); never mix localhost/IP forms (SameSite refresh cookie).
- Service start pattern: python3 scripts/daemonize.py <name> <log> <cwd> /usr/bin/bash -lc 'exec …'; logs /tmp/backend.log, /tmp/backend-8001.log, /tmp/web.log, /tmp/bridge-*.log; web production cmd env PORT=3000 HOSTNAME=0.0.0.0 NODE_ENV=production taskset -c 0,1 node .next/standalone/server.js; build form CIRCLE_NODE_TOTAL=3 npx next build --webpack + cp -r .next/static .next/standalone/.next/.
- Watchdog constants: tick 15s, FAIL_THRESHOLD=3, backoff min(60*2^level,300), DISTRESS_DEFER_TICKS=4, guard stale >75s, profile ensure >120s, poller stale >120s; stops are pidfile+/proc cmdline-token guarded (web token next-server or standalone/server.js), SIGTERM 10s → SIGKILL.
- Watchdog death signature: heartbeat ~/watchdog.heartbeat goes stale (15–30s cadence when healthy); recovery order if all layers dead: SSH login (profile ensure) or local cron poller tier-1/tier-2, else manual A.12/A.9.
- Test invocations: pytest single-process taskset -c 0,1 .venv/bin/python -m pytest -q -rs with TEST_REDIS_URL=redis://:***@194.164.64.163:16379/1; rls_smoke from repo root against :8001; vitest on Node 24 only.
- API auth for scripts: POST /api/v1/auth/login/ → Bearer token (development settings: access 1h, refresh 30d; base/production defaults 15min/7d); org-scoped paths /api/v1/{org_id}/…; lists {results, count} with ?limit=&offset=; demo user demo@ledgersg.sg / demo1234pass (demo substrate only).
- Local workstation state: git repo at /home/project/Ledger-SG — docs/hostinger-vps-watchdog-monitor.py untracked/new, docs SKILL/report modified, nothing committed/pushed by these sessions; /tmp/opencode/deploy step scripts were wiped by the Dec 14 reboot (regenerate from SKILL/report if needed).
