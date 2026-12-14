Reviewing session_412.md, the P201–P205 commits since the P200 rebuild, and the current docker/ pins — the rebuild verdict hinges on whether prod code, deps, or the schema rung moved:
+6 commands, 4 thoughts, 1 read
Fixing the drifted pins and adding the two new knob passthroughs to the runner's compose(), then wiping volumes and running the full canonical cycle on fresh v1.2.61 databases:
−2 commands, 5 edits
← Editdocker/run_z_sandbox_tests.sh
  Z_SANDBOX_CORS_ORIGINS="${Z_SANDBOX_CORS_ORIGINS:-}" \  Z_SANDBOX_CORS_ORIGINS="${Z_SANDBOX_CORS_ORIGINS:-}" \
  Z_SANDBOX_WEBAUTHN_RP_ID="${Z_SANDBOX_WEBAUTHN_RP_ID:-localhost}" \  Z_SANDBOX_WEBAUTHN_RP_ID="${Z_SANDBOX_WEBAUTHN_RP_ID:-localhost}" \
  Z_SANDBOX_WEBAUTHN_ORIGIN="${Z_SANDBOX_WEBAUTHN_ORIGIN:-http://localhost:3000}" \  Z_SANDBOX_WEBAUTHN_ORIGIN="${Z_SANDBOX_WEBAUTHN_ORIGIN:-http://localhost:3000}" \
  Z_SANDBOX_HEALTH_DETAIL_TOKEN="${Z_SANDBOX_HEALTH_DETAIL_TOKEN:-}" \  Z_SANDBOX_HEALTH_DETAIL_TOKEN="${Z_SANDBOX_HEALTH_DETAIL_TOKEN:-}" \
  Z_SANDBOX_BUILD_SHA="${Z_SANDBOX_BUILD_SHA:-}" \
  Z_SANDBOX_SESSION_HINT_DOMAIN="${Z_SANDBOX_SESSION_HINT_DOMAIN:-}" \
  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-http://api:8000}" \  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-http://api:8000}" \
  docker compose -f "$COMPOSE_FILE" "$@"; }  docker compose -f "$COMPOSE_FILE" "$@"; }

log() { printf '\n=== %s ===\n' "$*"; }log() { printf '\n=== %s ===\n' "$*"; }
← Editdocker/run_z_sandbox_tests.sh
#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,#      DB_NAME=test_ledgersg_dev (never the dev DB), superuser DB_USER,
#      testing settings — plus a loopback forwarder inside the api#      testing settings — plus a loopback forwarder inside the api
#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with#      container (127.0.0.1:5432 -> db, 127.0.0.1:6379 -> redis with
#      AUTH injection) for the tests that hardcode the host topology.#      AUTH injection) for the tests that hardcode the host topology.
#   4. Runs the web suite (1279) from the image tree (/app — its#   4. Runs the web suite (1312) from the image tree (/app — its
#      node_modules are complete; a stale host node_modules lacks#      node_modules are complete; a stale host node_modules lacks
#      declared deps such as tw-animate-css) with /docs symlinked to#      declared deps such as tw-animate-css) with /docs symlinked to
#      the mounted repo so the parity fixture resolves.#      the mounted repo so the parity fixture resolves.
#   5. Runs e2e:full (86) via the repo's own runner inside the web#   5. Runs e2e:full (86) via the repo's own runner inside the web
← Editdocker/run_z_sandbox_tests.sh
#      freshly minted corpus pair (the api container is recreated#      freshly minted corpus pair (the api container is recreated
#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain
#      api/web containers are restored.#      api/web containers are restored.
##
# EXPECTED (P200 matrix — the session_394 form at the manifest counts):# EXPECTED (P205 matrix — the session_394 form at the manifest counts):
#   backend pytest 3594 passed · vitest 1312 passed · e2e 86 passed#   backend pytest 3594 passed · vitest 1312 passed · e2e 86 passed
##
# USAGE# USAGE
#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
← Editdocker/README.md
  at the root; any other top-level *directory* on the host (session  at the root; any other top-level *directory* on the host (session
  junk: `.venv`, `backup.docker`, …) fails it. The script moves such  junk: `.venv`, `backup.docker`, …) fails it. The script moves such
  dirs to a sibling backup dir for the backend run and restores them.  dirs to a sibling backup dir for the backend run and restores them.

### Web unit (expect 1279 passed, 154 files)### Web unit (expect 1312 passed, 160 files)

```bash```bash
docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'
docker exec -w /app z_sandbox_web npx vitest rundocker exec -w /app z_sandbox_web npx vitest run
← Editdocker/README.md
   locator counts in later specs (members) then trip on — reruns on a   locator counts in later specs (members) then trip on — reruns on a
   polluted volume fail there too; wipe or compact between e2e runs.   polluted volume fail there too; wipe or compact between e2e runs.

The two P170 fixes are behaviour-identical under the superuser posture (theThe two P170 fixes are behaviour-identical under the superuser posture (the
backend suite: 3451 passed under the current manifest counts); item 3backend suite: 3594 passed under the current manifest counts); item 3
changes only the wrong-session case (the web suite: 1279 passed — thechanges only the wrong-session case (the web suite: 1312 passed — the
P200 flip-guard row included). AllP200 flip-guard row included). All
three are pinned end-to-end bythree are pinned end-to-end by
the mirror's own e2e journeys (`email-invitations.spec.ts`,the mirror's own e2e journeys (`email-invitations.spec.ts`,
`members.spec.ts`). **Any future non-org-scoped auth-surface code`members.spec.ts`). **Any future non-org-scoped auth-surface code
$ bash -n docker/run_z_sandbox_tests.sh && echo RUNNER-SYNTAX-OK; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password dock…
RUNNER-SYNTAX-OK
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed 
 Network ledgersg-z-dev-sandbox_default Removed 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed
$ bash docker/run_z_sandbox_tests.sh 2>&1 | tee /tmp/opencode/z-run-p205.log | tail -30; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"
(24 earlier lines)
NAMES             STATUS
z_sandbox_web     Up 13 seconds (healthy)
z_sandbox_api     Up 51 seconds (healthy)
z_sandbox_db      Up 27 minutes (healthy)
z_sandbox_redis   Up 27 minutes (healthy)
ALL SELECTED SUITES GREEN
SCRIPT_EXIT=0
ALL SELECTED SUITES GREEN on fresh v1.2.61 volumes. Extracting the run evidence and probing the rung columns:
−3 commands, 1 thought
$ grep -E "census \(expect|ledgersg_dev: |test_ledgersg_dev: |3594 passed|1312 passed|86 passed|substrate.*complete|verify confirm|ALL SELECTED|503|FAIL" /tmp/opencode/z-run-p205.log | head -14; echo ---RUNG-PROBES---; for db in ledgersg_dev test_ledgersg_dev; do sudo docker exec z_sandbox_db psql -U ledgersg -d…
(10 earlier lines)
  86 passed (9.0m)
ALL SELECTED SUITES GREEN
---RUNG-PROBES---
ledgersg_dev objs=42 pols=141 stepup=1 regime=1 supply=1 snap5=5
test_ledgersg_dev objs=42 pols=141 stepup=1 regime=1 supply=1 snap5=5
beat_rows=9
Thought: 1.1s
Verifying external deployment configuration and testing session persistence with split-host reload closure.
$ TOK=$(openssl rand -hex 24); SHA=$(git rev-parse HEAD); sudo env NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop Z_SANDBOX_WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop Z_SANDBOX_TRUSTED_PROXIES=127.0.…
(5 earlier lines)
BUILD_SHA=93038159e78493d4c7ff306af6a58ceef05b4083
HINT_DOMAIN=jesspete.shop
CORS=https://ledgersg.jesspete.shop
HEALTH_TOK_SET=yes
/app/apps/gst/services/regime_monitor_service.py
1
$ echo ---CORS-ATTACKER---; curl -s -m 20 -o /dev/null -D - -X OPTIONS https://ledgersg-api.jesspete.shop/api/v1/auth/login/ -H 'Origin: https://attacker.invalid' -H 'Access-Control-Request-Method: POST' | grep -i '^access-control-allow-origin' || echo "(refused — no ACAO)"; echo ---CORS-ALLOWED---; curl -s -m 2…
(10 earlier lines)
---CSP---
connect-src 'self' https://ledgersg-api.jesspete.shop
---WA-RPID---
rpId = ledgersg.jesspete.shop
---HINT-COOKIE---
set-cookie: session_hint=1; Domain=jesspete.shop; expires=Tue, 12 Jan 2027 06:21:33 GMT; Max-Age=2592000; Path=/; SameSite=Lax
Cookie-level mechanism live (session_hint now carries Domain=jesspete.shop; public health gains only the additive build_sha). The load-bearing browser test — does a full reload now survive on the split-host topology?
−6 commands, 2 thoughts
$ agent-browser --session extp205 open https://ledgersg.jesspete.shop/ 2>&1 | head -3; agent-browser --session extp205 wait 3000 >/dev/null 2>&1; agent-browser --session extp205 get url 2>&1; agent-browser --session extp205 snapshot -i 2>&1 | head -9
(6 earlier lines)
- textbox "Password" [required, ref=e8]
- button "Sign In" [ref=e3]
- button "Use a passkey instead" [ref=e4]
- link "Forgot password?" [ref=e5]
- link "Create account" [ref=e6]
- region "Notifications (F8)" [ref=e1]
$ agent-browser --session extp205 fill @e7 "demo@ledgersg.sg" >/dev/null 2>&1; agent-browser --session extp205 fill @e8 "demo1234pass" >/dev/null 2>&1; agent-browser --session extp205 click @e3 >/dev/null 2>&1; agent-browser --session extp205 wait 3500 >/dev/null 2>&1; echo ---AFTER-LOGIN---; agent-browser --ses…
(5 earlier lines)
https://ledgersg.jesspete.shop/dashboard/
  - link "Invoices" [ref=e63]
- heading "Command Center" [level=1, ref=e46]
---ERRORS---
✓ Screenshot saved to /tmp/opencode/ext-p205-agent-browser.png
✓ Browser closed
Thought: 1.4s
Verifying the split-host bounce fix via a second-browser reload and updating README provenance and LIVE run row.
$ playwright-cli -s=extp205pw open https://ledgersg.jesspete.shop/ >/dev/null 2>&1; playwright-cli -s=extp205pw snapshot 2>&1 | grep -E "textbox" | head -3; playwright-cli -s=extp205pw fill e21 "demo@ledgersg.sg" 2>/dev/null || playwright-cli -s=extp205pw eval "location.href" --raw 2>&1 | tail -1
(6 earlier lines)
### Page
- Page URL: https://ledgersg.jesspete.shop/login/?redirect=%2Fdashboard%2F
- Page Title: LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs
- Console: 4 errors, 0 warnings
### Events
- New console entries: .playwright-cli/console-2026-12-13T06-22-12-040Z.log#L6
$ grep -n "split-host\|session_hint\|Known limitation" docker/README.md | head -10; sed -n "$(grep -n 'Known limitation' docker/README.md | cut -d: -f1),+16p" docker/README.md
(17 earlier lines)
it to the shared registrable domain and `set_session_hint` writes the
morsel with `Domain=` (the delete clears under the same domain); the
HttpOnly refresh token deliberately stays host-only on the API host.
The mirror's passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`
(unset = today's posture, byte-identical). Passkey/passwordless
ceremonies additionally need `WEBAUTHN_RP_ID=<web hostname>`
$ playwright-cli -s=extp205pw fill e28 "demo1234pass" >/dev/null 2>&1; playwright-cli -s=extp205pw click e29 >/dev/null 2>&1; sleep 3; playwright-cli -s=extp205pw eval "location.href" --raw 2>&1 | tail -1; playwright-cli -s=extp205pw eval "location.reload(); 'reloading'" --raw 2>&1 | tail -1; sleep 4; playwright…
(4 earlier lines)
       please check the style of container, or the props width(100%) and height(100%),
       or add a minWidth(0) or minHeight(undefined) or use aspect(undefined) to control the
       height and width. @ https://ledgersg.jesspete.shop/_next/static/chunks/node_modules_next_dist_f3530cac._.js:2298
[WARNING] The resource https://ledgersg.jesspete.shop/_next/static/chunks/src_app_globals_91e4631d.css was preloaded using link preload but not used within a few seconds from the window's load event. Please make sure it has an appropriate `as` value and it is preloaded intentionally. @ https://ledgersg.jesspete.shop/dashboard/:1
[ERROR] WebSocket connection to 'wss://ledgersg.jesspete.shop/_next/webpack-hmr?id=2CWiyZud76_vVDdQXF5tm' failed: Error during WebSocket handshake: Unexpected response code: 502 @ https://ledgersg.jesspete.shop/_next/static/chunks/node_modules_next_dist_client_17643121._.js:10887
[ERROR] WebSocket connection to 'wss://ledgersg.jesspete.shop/_next/webpack-hmr?id=2CWiyZud76_vVDdQXF5tm' failed: Error during WebSocket handshake: Unexpected response code: 502 @ https://ledgersg.jesspete.shop/_next/static/chunks/node_modules_next_dist_client_17643121._.js:10887
$ sed -n '23,58p' docker/README.md; echo ---LIVE-ROW---; sed -n '410,425p' docker/README.md; echo ---KNOBS---; grep -n "P193 hardening knobs" docker/README.md; sed -n "$(grep -n 'P193 hardening knobs' docker/README.md | cut -d: -f1),+20p" docker/README.md
(70 earlier lines)
fix honors the knob (set → allow-all OFF + the explicit list
binds; unset → the DX default). Post-rebuild probes: allowed
origin reflected exactly, attacker origin receives NO CORS
headers, localhost refused while the knob is set. Note the
mechanism: the knob only binds once the api IMAGE carries the
fix (the dev server serves the baked `/app` copy — the
Thought: 2.0s
Applying a batch of README documentation edits across provenance, LIVE row, knobs, pitfall, and known limitation sections.
Updating all six mirror docs to P205 execution reality:
−4 commands, 11 edits
← Editdocker/README.md
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P200 at> suites were run green inside it — latest refresh (P205 at
> `51fc0dfa`, 2026-12-12): api+web images rebuilt from HEAD,> `2e3c1a2d`, session log `93038159`, 2026-12-13): volumes WIPED
> volumes HELD at schema v1.2.57 (P200 carries no schema rung, no> and re-initdb'd at schema **v1.2.61** (the P201–P204 rungs —
> dependency change, and no compose change — the census holds at> v1.2.58 trigger-body, v1.2.59 step-up scope, v1.2.60 regime
> 42/141 both databases, so no wipe was needed). The P200 delta> columns, v1.2.61 snapshot columns — all ADD-COLUMN class, the
> forced the rebuild: Leg A's CORS-knob fix> census holds at 42/141 both databases; the pre-wipe volumes
> (`config/settings/development.py` — the only production file> were four rungs behind with every rung column absent, the
> changed since P199) lives in the baked `/app` copy the dev> census count alone would have lied), api+web images rebuilt
> server serves, so the pre-rebuild containers still reflected> from HEAD (P201–P205 production code + the two dependency pins
> attacker origins externally despite the knob (re-proven live> tightened at P201), and the FULL canonical run green in the
> immediately before the rebuild). Post-rebuild mirror checks:> mirror: backend **3594 passed** (506s), web **1312 passed
> `/app` vs `/repo` byte-match on both changed files, backend> (160 files)**, e2e **86 passed** (9.0m) — the session_412
> CORS module 2/2 + count-parity gate 6/6, register-claim module> matrix reproduced in-mirror. External phase: P193 knobs
> 6/6 from the baked tree, external probes (attacker origin now> re-applied plus the two new compose knobs —
> refused, allowed origin exact, health trio, `rpId`, demo login> `Z_SANDBOX_BUILD_SHA` = HEAD (public health now self-reports
> green). The last FULL mirror matrix remains P199 (volumes wiped> the additive `build_sha`) and `Z_SANDBOX_SESSION_HINT_DOMAIN`
> at v1.2.57): backend **3449**, web **1278 (154 files)**, e2e> = the registrable domain, which **closed the split-host
> **86** (the session_403 matrix); the P200 full matrix> reload bounce live** (both CLI browsers: login → full reload
> (3451/1279/86) was proven natively (session_406) and the> stays on the dashboard — see the limitation row below).
> runner's expect-lines track the manifest. Prior refreshes:> Prior refreshes: P200 (`51fc0dfa`, images rebuilt on HELD
> P192 3200/1237/86 at v1.2.52, P178 3022/1119/86 at v1.2.47. The> v1.2.57 volumes, CORS residual closed live, targeted rows),
> P199 full matrix 3449/1278/86 at v1.2.57 (session_403), P192
> 3200/1237/86 at v1.2.52, P178 3022/1119/86 at v1.2.47. The
> P199 refresh fixed, at source, the register accept-panel> P199 refresh fixed, at source, the register accept-panel
> wrong-session flip the mirror runs exposed (see Bugs found by the> wrong-session flip the mirror runs exposed (see Bugs found by the
> mirror, item 3) and three runner substrate-arming gaps (pitfall> mirror, item 3) and three runner substrate-arming gaps (pitfall
> #21/#22). The procedure below is the> #21/#22). The procedure below is the
← Editdocker/README.md
P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`P178 count-parity gate `tests/security/test_z_sandbox_count_parity_p178.py`
pins this row and the runner's expect-lines to the manifest — thepins this row and the runner's expect-lines to the manifest — the
mirror runs the SAME suites from the SAME tree, so the manifest ISmirror runs the SAME suites from the SAME tree, so the manifest IS
the honest expectation; the re-pin is never hand-typed). The lastthe honest expectation; the re-pin is never hand-typed). The last
FULL LIVE mirror run is the provenance row above (2026-12-12, P199,FULL LIVE mirror run is the provenance row above (2026-12-13, P205,
3449/1278/86 at schema v1.2.57 — the P193–P198 rungs applied by3594/1312/86 at schema v1.2.61 — the P201–P204 rungs applied by
volume wipe; the P200 refresh rebuilt the images on the heldvolume wipe + image rebuild; the P200 refresh before it rebuilt
volumes and re-verified the changed rows + the external surface —the images on the held volumes and re-verified the changed rows +
the external surface —
see the provenance row); the P201 counts (3504/1287/86) were provensee the provenance row); the P201 counts (3504/1287/86) were proven
NATIVELY in the authoring sandbox (the P201 matrix — the same suitesNATIVELY in the authoring sandbox (the P201 matrix — the same suites
from the same tree at the same schema rung); a fresh Docker hostfrom the same tree at the same schema rung); a fresh Docker host
re-validates live: apply the v1.2.58 rung (or wipe the volume),re-validates live: apply the v1.2.58 rung (or wipe the volume),
← Editdocker/README.md
settings require the exact list either way). Verified live:settings require the exact list either way). Verified live:
preflights 200 for the allowed origin, login → organisations →preflights 200 for the allowed origin, login → organisations →
dashboard metrics all 200, zero page errors.dashboard metrics all 200, zero page errors.

**P193 hardening knobs (applied live 2026-12-12):** the compose now**P193 hardening knobs (applied live 2026-12-12; two more plumbed
plumbs all five (`docker/env_settings_explained.md` carries the tableby the P201/P202 compose change, applied at the P205 refresh):**
and this refresh's execution record). The values set on this tunnel:the compose now plumbs all seven (`docker/env_settings_explained.md`
carries the table and the execution records). The values set on
this tunnel:
`Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` = the real web hostname/origin`Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` = the real web hostname/origin
(passwordless begin now answers `rpId = ledgersg.jesspete.shop` —(passwordless begin now answers `rpId = ledgersg.jesspete.shop` —
was `localhost`), `Z_SANDBOX_CORS_ORIGINS` = the web origin,was `localhost`), `Z_SANDBOX_CORS_ORIGINS` = the web origin,
`Z_SANDBOX_TRUSTED_PROXIES` = `127.0.0.1` (the tunnel's loopback peer`Z_SANDBOX_TRUSTED_PROXIES` = `127.0.0.1` (the tunnel's loopback peer
$ sed -n "$(grep -n 'CORS residual CLOSED at P200' docker/README.md | cut -d: -f1),+14p" docker/README.md; echo ---LIMITATION-FULL---; sed -n "$(grep -n 'Known limitation' docker/README.md | cut -d: -f1),+22p" docker/README.md
(33 earlier lines)
(default `localhost`, `config/settings/base.py`) on the tunnel
topology.

Dev-only artefacts seen through the tunnel (harmless, do not chase):
Next HMR websocket `502`s, and Cloudflare's injected Insights beacon
blocked by `script-src` (the site CSP is doing its job).
← Editdocker/README.md
mechanism: the knob only binds once the api IMAGE carries themechanism: the knob only binds once the api IMAGE carries the
fix (the dev server serves the baked `/app` copy — thefix (the dev server serves the baked `/app` copy — the
pre-rebuild containers kept reflecting attacker origins with thepre-rebuild containers kept reflecting attacker origins with the
knob set). This dev mirror must still never carry real dataknob set). This dev mirror must still never carry real data
(demo credentials, DEBUG settings).(demo credentials, DEBUG settings). **Two further knobs applied
at the P205 refresh:** `Z_SANDBOX_BUILD_SHA` = `git rev-parse HEAD`
(the public health body now carries the additive build-provenance
`build_sha` beside the trio — no detail-block leak), and
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the shared registrable domain
(the split-host reload closure below — verified live).

**Known limitation — split-host session persistence.** Login works**Known limitation — split-host session persistence.** Login works
fully, but a **full page reload bounces to `/login`**: the JS-readablefully, but a **full page reload bounces to `/login`**: the JS-readable
`session_hint` cookie is host-only (no `Domain` attribute —`session_hint` cookie is host-only (no `Domain` attribute —
← Editdocker/README.md
`build_sha` beside the trio — no detail-block leak), and`build_sha` beside the trio — no detail-block leak), and
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the shared registrable domain`Z_SANDBOX_SESSION_HINT_DOMAIN` = the shared registrable domain
(the split-host reload closure below — verified live).(the split-host reload closure below — verified live).

**Known limitation — split-host session persistence.** Login works**Split-host session persistence — CLOSED at the P205 refresh
fully, but a **full page reload bounces to `/login`**: the JS-readable(option 2, applied live).** The limitation as it stood while the
`session_hint` cookie is host-only (no `Domain` attribute —knob was unset: a **full page reload bounces to `/login`** — the
`_refresh_cookie.set_session_hint`), so it lives on the API hostnameJS-readable `session_hint` cookie was host-only (no `Domain`
and is invisible to JS on the web hostname; the pre-flight refreshattribute — `_refresh_cookie.set_session_hint`), so it lived on
never fires after the in-memory access token is lost on reload. Thethe API hostname and was invisible to JS on the web hostname; the
refresh cookie itself would be sent (same registrable domain ⇒pre-flight refresh never fired after the in-memory access token
same-site), but the client never attempts it without the hint.was lost on reload (the refresh cookie itself would be sent —
Closures, in order of preference: (1) single-hostname tunnel routingsame registrable domain ⇒ same-site — but the client never
(web and `/api/*` on one hostname → cookies host-aligned, no config);attempted it without the hint). Closure (2) is now the live
(2) **the P202 knob — `SESSION_HINT_COOKIE_DOMAIN` (SHIPPED)**: setposture: **`SESSION_HINT_COOKIE_DOMAIN` set to the shared
it to the shared registrable domain and `set_session_hint` writes theregistrable domain** (`Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`
morsel with `Domain=` (the delete clears under the same domain); theon this tunnel) — the hint morsel carries `Domain=` (verified on
HttpOnly refresh token deliberately stays host-only on the API host.the wire), the delete clears under the same domain, and the
The mirror's passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`HttpOnly refresh token deliberately stays host-only on the API
(unset = today's posture, byte-identical). Passkey/passwordlesshost. Verified live 2026-12-13 in BOTH CLI browsers: demo login →
`/dashboard/` → full reload → **stays on `/dashboard/`** (the
pre-flight silent refresh fires; zero page errors in
agent-browser). Option (1), single-hostname tunnel routing,
remains available but is no longer required for reload
persistence. Unset keeps the host-only posture byte-identical.
Passkey/passwordless
ceremonies additionally need `WEBAUTHN_RP_ID=<web hostname>`ceremonies additionally need `WEBAUTHN_RP_ID=<web hostname>`
(default `localhost`, `config/settings/base.py`) on the tunnel(default `localhost`, `config/settings/base.py`) on the tunnel
topology.topology.

← Editdocker/README.md
| 16 | `mkdir …/test-results` ENOENT under `/repo/apps/web` | Playwright outputDir on ro mount | run the runner from `/app` || 16 | `mkdir …/test-results` ENOENT under `/repo/apps/web` | Playwright outputDir on ro mount | run the runner from `/app` |
| 17 | anything freshly installed "disappears" | recreates wipe the container layer (apt packages, chromium, forwarders, symlinks, `cp`'d fixes) | order: recreates first, installs second, streamer last; rebuild images for code changes || 17 | anything freshly installed "disappears" | recreates wipe the container layer (apt packages, chromium, forwarders, symlinks, `cp`'d fixes) | order: recreates first, installs second, streamer last; rebuild images for code changes |
| 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 86/86) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake || 18 | e2e single-test navigation timeout (`page.goto` load exceeded / click never leaves the list URL), a *different* test each run, on a freshly rebuilt mirror | Next dev compiles routes on demand; first-hit compile under container CPU contention can exceed the spec's 15–30s navigation budgets (observed 2026-12-11: banking, then quotes; third leg 86/86) | rerun the e2e leg (`--e2e-only`) on the warm stack; the same test failing deterministically twice is a real find, not this flake |
| 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header || 19 | external (tunnel) browser: CSP blocks API calls / `connect-src` names `api:8000` | web recreated without the external `NEXT_PUBLIC_API_URL` (bundle + CSP both follow that env) | recreate web with `NEXT_PUBLIC_API_URL=https://<api-host>` (see External access above); verify the CSP header |
| 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing (option 1), or **the P202 `SESSION_HINT_COOKIE_DOMAIN` knob (option 2 — SHIPPED)**: set it to the shared registrable domain (the mirror's passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`) and the hint morsel carries `Domain=`; the HttpOnly refresh token stays host-only; see External access above || 20 | external login works, full reload bounces to `/login` (split web/api hostnames) | host-only `session_hint` cookie on the API hostname is invisible to JS on the web hostname — no pre-flight refresh after reload | single-hostname tunnel routing (option 1), or **the P202 `SESSION_HINT_COOKIE_DOMAIN` knob (option 2 — SHIPPED; applied + verified live at the P205 refresh: both CLI browsers stay on `/dashboard/` across a full reload)**: set it to the shared registrable domain (the mirror's passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`) and the hint morsel carries `Domain=`; the HttpOnly refresh token stays host-only; see External access above |
| 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) |
| 22 | mirror reruns only: substrate bootstrap fails *again* (`no verification token` / `confirm rejected twice`) on a verified standing demo; forced-reset spec stuck at `/login/` | two P197 edges the mirror arming missed: the bootstrap demands a live token confirm even for an already-verified user (resend is a calm no-op; the token history died with the last api recreate), and the mirror's forced-reset pair was registered but never verified (native runner verifies it — `e2e-full-runner.mjs` §1b — the verified-email login gate then refuses the pair) | runner (2026-12-12): skip the bootstrap when demo login + substrate documents already exist; verify the forced-reset pair from the streamed log exactly like the native runner |
| 21 | substrate bootstrap: `FAIL: no verification token in /tmp/backend.log` on a fresh DB | since P197 the verify-email token is delivered to the api container's stdout (console backend; the outbox row still stamps SENT inline) — the host has no `/tmp/backend.log` unless one is streamed | stream `sudo docker logs -f z_sandbox_api` to the file `E2E_BACKEND_LOG` points at for the bootstrap (the runner does this since 2026-12-12; the e2e leg's in-web streamer is the same channel) |
| 22 | mirror reruns only: substrate bootstrap fails *again* (`no verification token` / `confirm rejected twice`) on a verified standing demo; forced-reset spec stuck at `/login/` | two P197 edges the mirror arming missed: the bootstrap demands a live token confirm even for an already-verified user (resend is a calm no-op; the token history died with the last api recreate), and the mirror's forced-reset pair was registered but never verified (native runner verifies it — `e2e-full-runner.mjs` §1b — the verified-email login gate then refuses the pair) | runner (2026-12-12): skip the bootstrap when demo login + substrate documents already exist; verify the forced-reset pair from the streamed log exactly like the native runner |## Bugs found by the mirror (fixed at source)

## Bugs found by the mirror (fixed at source)
← Editdocker/z-sandbox-tests-execution_SKILL.md
   `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (public health shrinks to the   `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (public health shrinks to the
   trio; the compose healthcheck sends `X-Health-Token` — read it   trio; the compose healthcheck sends `X-Health-Token` — read it
   back via `docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN`   back via `docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN`
   when a detailed body is needed in-network).   when a detailed body is needed in-network).
   **P201/P202 knobs (plumbed by compose since, applied at the
   P205 refresh):** `Z_SANDBOX_BUILD_SHA` = `git rev-parse HEAD`
   exported at the compose invocation (the public health body
   self-reports the additive `build_sha` beside the trio — no
   detail leak; unset = key absent), and
   `Z_SANDBOX_SESSION_HINT_DOMAIN` = the shared registrable
   domain (the P202 split-host closure: the JS-readable
   `session_hint` morsel carries `Domain=` so the web host's JS
   sees it and the pre-flight refresh survives a full reload —
   VERIFIED LIVE at P205 in both CLI browsers, login → reload
   stays on `/dashboard/`; the HttpOnly refresh token stays
   host-only; unset keeps the host-only posture byte-identical).
3. **Sanity-check with the preinstalled CLI browsers** (no install):3. **Sanity-check with the preinstalled CLI browsers** (no install):
   `agent-browser` 0.45 — `open <web>` → expect `/login/` →   `agent-browser` 0.45 — `open <web>` → expect `/login/` →
   `snapshot -i` → fill demo creds → click Sign In → expect   `snapshot -i` → fill demo creds → click Sign In → expect
   `/dashboard/` → `console`/`errors` (expect: none) →   `/dashboard/` → `console`/`errors` (expect: none) →
← Editdocker/z-sandbox-tests-execution_SKILL.md
Could not find oldString in /home/project/Ledger-SG/docker/z-sandbox-tests-execution_SKILL.md. It must match exactly, including whitespace and indentation.

The closest lines in the file:
499: full 3451/1279/86 matrix was proven natively at P200
500: (session_406); the mirror's last FULL matrix remains P199 above.
$ sed -n '495,510p' docker/z-sandbox-tests-execution_SKILL.md
(9 earlier lines)
existing v1.2.57 volume applies the §13 idempotent rung block in
place, NO wipe; a fresh volume boots at v1.2.58 directly. The
api+web images MUST rebuild from HEAD (the wave's service-code
changes — the IGDS seam, the overlap predicates, the Low-cluster —
all serve from the baked `/app` copy), and the refresh run should
export `Z_SANDBOX_BUILD_SHA=$(git rev-parse HEAD)` so the mirrored
health body self-reports the build commit (the P201 provenance
$ sed -n '510,540p' docker/z-sandbox-tests-execution_SKILL.md
(24 earlier lines)
census HOLDS at 42/141 both DBs) — an existing v1.2.60 volume
applies the §13 idempotent rung block in place, NO wipe. The api+web
images MUST rebuild from HEAD (the record_snapshot regime dispatch +
the two snapshot bodies' additive keys + the quote→invoice
conversion carry serve from the baked `/app` copy; the web form's
supply-class select rides the web image). The rls_smoke's
self-contained verify channel ships in the same release (the
← Editdocker/z-sandbox-tests-execution_SKILL.md
the edit dialog's classification pair + the row badge + the detail'sthe edit dialog's classification pair + the row badge + the detail's
supply-class badge ride the web image). The expect-lines move tosupply-class badge ride the web image). The expect-lines move to
3594/1312/86 (160 files) — the runner's parity gate reads the3594/1312/86 (160 files) — the runner's parity gate reads the
manifest. Expect the manifest number at run time per §0.1.manifest. Expect the manifest number at run time per §0.1.
P205 mirror refresh EXECUTED (owner-side, 2026-12-13): the mirror
volumes were four rungs behind (v1.2.57 → v1.2.61 — every rung
column absent on both DBs while the census count misleadingly
held 42/141) → volumes WIPED + fresh initdb, images rebuilt from
HEAD, FULL canonical run green in-mirror — backend 3594 (506s) /
web 1312 / e2e 86 (9.0m), the session_412 matrix reproduced;
rung-column probes present ×8 (stepup 1, regime 1, supply 1,
snapshot ×5, both DBs). External phase applied the P201/P202
knobs beside the P193 five (§12): `Z_SANDBOX_BUILD_SHA` = HEAD
(public health self-reports `build_sha`) and
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the
latter CLOSED the split-host reload bounce live (both CLI
browsers: login → full reload stays on `/dashboard/`). The
runner's compose() now forwards both knobs.
P204 (the regime-evidence wave, 2026-12-13): schema rungP204 (the regime-evidence wave, 2026-12-13): schema rung
**v1.2.61 ADD COLUMN ONLY ×5** (`gst.threshold_snapshot`'s**v1.2.61 ADD COLUMN ONLY ×5** (`gst.threshold_snapshot`'s
registration_regime + rc_imported_services_value +registration_regime + rc_imported_services_value +
ovr_b2c_remote_value + ovr_global_turnover_declared +ovr_b2c_remote_value + ovr_global_turnover_declared +
$ tail -3 docker/env_settings_explained.md; echo ---TUNNEL---; tail -4 docker/readme_cloudflare_tunnel_config.md
(1 earlier line)

In-mirror rows: backend `test_cors_knob_binding_p200.py` 2/2 + the count-parity gate 6/6 (from `/repo`); web register-claim module 6/6 from the baked `/app` tree (the P200 flip-guard row). The P199 table row for `Z_SANDBOX_CORS_ORIGINS` above is retained as the dated record of that redeploy; this addendum is the current truth.
---TUNNEL---
## Execution addendum (2026-12-12, P200 mirror refresh — supersedes the R2-M-01 row above)

- **R2-M-01 CORS — CLOSED live on this tunnel:** the P200 fix (`51fc0dfa`, Leg A) makes development settings honor the knob — `CORS_ALLOWED_ORIGINS` set → `CORS_ALLOW_ALL_ORIGINS` OFF + the explicit list binds; unset → the DX allow-all default. The api image was rebuilt from HEAD (the dev server serves the baked `/app` copy — on the stale P199 image the knob stayed inert and attacker origins were still reflected, re-proven minutes before the rebuild) and recreated with the same value. Probes after: `https://ledgersg.jesspete.shop` reflected exactly with credentials; `https://attacker.invalid` receives **no CORS headers**; browser demo login green (agent-browser, zero page errors), external API login HTTP 200, CSP unchanged, health trio unchanged, `rpId` unchanged.
- Everything else in the P199 record stands (health gate, trusted proxies wired-not-probed, operator-side list). The mirror still must not carry real data — DEBUG settings + the public demo credentials are unchanged by this fix.
← Editdocker/env_settings_explained.md
| `https://attacker.invalid` | **no Access-Control headers at all — refused** (pre-rebuild containers reflected it: the baked `/app` copy predated the fix) || `https://attacker.invalid` | **no Access-Control headers at all — refused** (pre-rebuild containers reflected it: the baked `/app` copy predated the fix) |
| `http://localhost:3000` | refused while the knob is set (loopback suite legs recreate api plain, knob unset, DX default) || `http://localhost:3000` | refused while the knob is set (loopback suite legs recreate api plain, knob unset, DX default) |

In-mirror rows: backend `test_cors_knob_binding_p200.py` 2/2 + the count-parity gate 6/6 (from `/repo`); web register-claim module 6/6 from the baked `/app` tree (the P200 flip-guard row). The P199 table row for `Z_SANDBOX_CORS_ORIGINS` above is retained as the dated record of that redeploy; this addendum is the current truth.In-mirror rows: backend `test_cors_knob_binding_p200.py` 2/2 + the count-parity gate 6/6 (from `/repo`); web register-claim module 6/6 from the baked `/app` tree (the P200 flip-guard row). The P199 table row for `Z_SANDBOX_CORS_ORIGINS` above is retained as the dated record of that redeploy; this addendum is the current truth.

---

# Execution addendum — 2026-12-13 P205 mirror refresh (the two new compose knobs)

The mirror was refreshed from HEAD (`2e3c1a2d`): volumes wiped (four schema rungs behind at v1.2.57 → fresh initdb at v1.2.61), images rebuilt, FULL canonical run green in-mirror (3594/1312/86 — backend 506s, e2e 9.0m). The compose gained two knobs since P200 (`x-dev-env`): both were applied to the tunnel-facing containers this refresh and observed live:

| Variable (host) → container | Value set | Observed live |
|---|---|---|
| `Z_SANDBOX_BUILD_SHA` → `LEDGERSG_BUILD_SHA` (P201) | `git rev-parse HEAD` at the compose invocation (the compose's own documented refresh-run contract) | public `/api/v1/health/` carries the additive `build_sha` beside the status/connectivity/version trio (no detail-block leak); the token'd body carries it too. Unset = key absent (the additive contract) |
| `Z_SANDBOX_SESSION_HINT_DOMAIN` → `SESSION_HINT_COOKIE_DOMAIN` (P202) | `jesspete.shop` (the shared registrable domain) | login answers `set-cookie: session_hint=1; Domain=jesspete.shop; …` — the web host's JS now sees the marker, the pre-flight silent refresh fires after a full reload, and **the split-host reload bounce is closed live** (both CLI browsers: login → reload stays on `/dashboard/`). The HttpOnly refresh token stays host-only on the API host. Unset = the host-only DX posture, byte-identical |

The P193 five were re-applied unchanged (CORS still binds — attacker origin refused, allowed origin exact; health token rotated fresh, runtime-only). The runner's `compose()` now forwards both new knobs like the P193 five. Dated records above are retained as history; this addendum is the current truth.





















← Editdocker/readme_cloudflare_tunnel_config.md
## Execution addendum (2026-12-12, P200 mirror refresh — supersedes the R2-M-01 row above)## Execution addendum (2026-12-12, P200 mirror refresh — supersedes the R2-M-01 row above)

- **R2-M-01 CORS — CLOSED live on this tunnel:** the P200 fix (`51fc0dfa`, Leg A) makes development settings honor the knob — `CORS_ALLOWED_ORIGINS` set → `CORS_ALLOW_ALL_ORIGINS` OFF + the explicit list binds; unset → the DX allow-all default. The api image was rebuilt from HEAD (the dev server serves the baked `/app` copy — on the stale P199 image the knob stayed inert and attacker origins were still reflected, re-proven minutes before the rebuild) and recreated with the same value. Probes after: `https://ledgersg.jesspete.shop` reflected exactly with credentials; `https://attacker.invalid` receives **no CORS headers**; browser demo login green (agent-browser, zero page errors), external API login HTTP 200, CSP unchanged, health trio unchanged, `rpId` unchanged.- **R2-M-01 CORS — CLOSED live on this tunnel:** the P200 fix (`51fc0dfa`, Leg A) makes development settings honor the knob — `CORS_ALLOWED_ORIGINS` set → `CORS_ALLOW_ALL_ORIGINS` OFF + the explicit list binds; unset → the DX allow-all default. The api image was rebuilt from HEAD (the dev server serves the baked `/app` copy — on the stale P199 image the knob stayed inert and attacker origins were still reflected, re-proven minutes before the rebuild) and recreated with the same value. Probes after: `https://ledgersg.jesspete.shop` reflected exactly with credentials; `https://attacker.invalid` receives **no CORS headers**; browser demo login green (agent-browser, zero page errors), external API login HTTP 200, CSP unchanged, health trio unchanged, `rpId` unchanged.
- Everything else in the P199 record stands (health gate, trusted proxies wired-not-probed, operator-side list). The mirror still must not carry real data — DEBUG settings + the public demo credentials are unchanged by this fix.- Everything else in the P199 record stands (health gate, trusted proxies wired-not-probed, operator-side list). The mirror still must not carry real data — DEBUG settings + the public demo credentials are unchanged by this fix.

## Execution addendum (2026-12-13, P205 mirror refresh — M-03 reload bounce closed)

- **R2-M-03 split-host reload bounce — CLOSED live via option (2):** the P202 knob (`SESSION_HINT_COOKIE_DOMAIN`, shipped in `51fc0dfa`'s successor waves) was applied with `Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`. The `session_hint` morsel now carries `Domain=jesspete.shop` (verified on the wire at login), the web host's JS reads the marker, the pre-flight silent refresh fires after a full reload — both CLI browsers: demo login → `/dashboard/` → full reload → **stays on `/dashboard/`** (agent-browser zero page errors; playwright-cli console shows only the dev-server HMR websocket 502s expected of `next dev` behind a tunnel). The single-hostname topology below remains the cleaner long-term shape, but it is no longer required for reload persistence. The HttpOnly refresh token deliberately stays host-only on the API hostname.
- **Build provenance (P201 knob, applied):** `Z_SANDBOX_BUILD_SHA` = HEAD at the refresh — the public health body self-reports the additive `build_sha` (now `93038159…`, the session-log commit) beside the trio; no detail blocks leak publicly, the token'd in-network body is unchanged in shape.
- **Refresh shape:** volumes wiped (v1.2.57 → v1.2.61, four ADD-COLUMN/trigger rungs — the census held 42/141 throughout, so the wipe was driven by the rung-column probes, not the count), images rebuilt, full canonical run green in-mirror (3594/1312/86). R2-M-01 CORS stays closed (attacker refused / allowed exact, re-verified), health gate and `rpId` unchanged, trusted proxies still wired-not-probed.
- Still operator-side: Cloudflare Access gating (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for any real hosting (R1-H-2).
























Now the refresh-summary doc:
−2 commands, 7 edits
← Editdocker/z_sandbox_last_refresh_summary.md
- docker/z-sandbox-loopback-forwarder.py (stdlib TCP relay) bridges container loopback: 127.0.0.1:5432→db:5432 plain, 6379→redis:6379 with one-shot AUTH injection consuming +OK, optional LOOPBACK_HTTP=1 for 8000→api:8000.- docker/z-sandbox-loopback-forwarder.py (stdlib TCP relay) bridges container loopback: 127.0.0.1:5432→db:5432 plain, 6379→redis:6379 with one-shot AUTH injection consuming +OK, optional LOOPBACK_HTTP=1 for 8000→api:8000.
- E2E browser topology pinned to localhost everywhere (web recreated NEXT_PUBLIC_API_URL=http://localhost:8000, HTTP relay in web, E2E_API_URL=http://localhost:8000, PLAYWRIGHT_BASE_URL unset); 127.0.0.1 variant rejected (breaks WebAuthn RP-id + cookie-host visibility).- E2E browser topology pinned to localhost everywhere (web recreated NEXT_PUBLIC_API_URL=http://localhost:8000, HTTP relay in web, E2E_API_URL=http://localhost:8000, PLAYWRIGHT_BASE_URL unset); 127.0.0.1 variant rejected (breaks WebAuthn RP-id + cookie-host visibility).
- Schema-rung drift → wipe volumes (down -v) + fresh initdb, never in-place multi-rung patching (applied v1.2.47→v1.2.52, then v1.2.52→v1.2.57).- Schema-rung drift → wipe volumes (down -v) + fresh initdb, never in-place multi-rung patching (applied v1.2.47→v1.2.52, then v1.2.52→v1.2.57).
- External CSP fix is runtime-only: recreate web with NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop (bundle API_BASE_URL and CSP connect-src 'self' ${apiUrl} in apps/web/src/lib/csp.ts via src/proxy.ts both read that env at dev-server start).- External CSP fix is runtime-only: recreate web with NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop (bundle API_BASE_URL and CSP connect-src 'self' ${apiUrl} in apps/web/src/lib/csp.ts via src/proxy.ts both read that env at dev-server start).
- P193 tunnel knobs applied live at P199 redeploy: Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop, Z_SANDBOX_WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop, Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop (inert under dev allow-all until the P200 Leg A fix — binds since 51fc0dfa + api image rebuild, verified live), Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1, random runtime-only Z_SANDBOX_HEALTH_DETAIL_TOKEN.- P193 tunnel knobs applied live at P199 redeploy: Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop, Z_SANDBOX_WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop, Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop (inert under dev allow-all until the P200 Leg A fix — binds since 51fc0dfa + api image rebuild, verified live), Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1, random runtime-only Z_SANDBOX_HEALTH_DETAIL_TOKEN. P201/P202 added two compose knobs, applied at the P205 refresh: Z_SANDBOX_BUILD_SHA (LEDGERSG_BUILD_SHA — health self-reports build_sha; export git HEAD at refresh invocations) and Z_SANDBOX_SESSION_HINT_DOMAIN (SESSION_HINT_COOKIE_DOMAIN=jesspete.shop — the split-host reload closure, verified live).
- Runner-only fixes (2026-12-12) rather than app-script changes: stream docker logs for substrate verify token; skip bootstrap when demo login + substrate documents already exist; email-verify the forced-reset pair like the native runner.
- Mirror-found app bugs fixed at source: P170 email-invitation claim 404 + membership accept 500 (GUC pins), and P199 register accept-panel wrong-session flip (email-match guard in register-form.tsx).
Work State
Completed

- Runner-only fixes (2026-12-12) rather than app-script changes: stream docker logs for substrate verify token; skip bootstrap when demo login + substrate documents already exist; email-verify the forced-reset pair like the native runner.
- Mirror-found app bugs fixed at source: P170 email-invitation claim 404 + membership accept 500 (GUC pins), and P199 register accept-panel wrong-session flip (email-match guard in register-form.tsx).
Work State
Completed
← Editdocker/z_sandbox_last_refresh_summary.md
- P193 external checks at P199 redeploy: health shrunk to {"status","database","version"} publicly, full body with X-Health-Token; passwordless begin answers public_key.rpId = ledgersg.jesspete.shop; CSP connect-src 'self' https://ledgersg-api.jesspete.shop; external login HTTP 200; access token lifetime live-decoded 3600s.- P193 external checks at P199 redeploy: health shrunk to {"status","database","version"} publicly, full body with X-Health-Token; passwordless begin answers public_key.rpId = ledgersg.jesspete.shop; CSP connect-src 'self' https://ledgersg-api.jesspete.shop; external login HTTP 200; access token lifetime live-decoded 3600s.
- Answered credentials/session/env-var questions with live evidence (see Important Context).- Answered credentials/session/env-var questions with live evidence (see Important Context).
- Merged docker/README_recent_update.md into docker/README.md earlier (P180 counts + tunnel additions preserved); staging file deleted; parity gate verified.- Merged docker/README_recent_update.md into docker/README.md earlier (P180 counts + tunnel additions preserved); staging file deleted; parity gate verified.
- Docs updated for P199 execution reality: README (pins, provenance, pitfalls #21–22, bug #3, external knobs + CORS caveat), runner (census 42/141, EXPECTED label, knob passthrough, substrate/FR fixes), SKILL (§4 streamer, §12 knobs, census, P199 baseline), env_settings_explained.md + readme_cloudflare_tunnel_config.md execution-record addenda. Committed as e0bd9436.- Docs updated for P199 execution reality: README (pins, provenance, pitfalls #21–22, bug #3, external knobs + CORS caveat), runner (census 42/141, EXPECTED label, knob passthrough, substrate/FR fixes), SKILL (§4 streamer, §12 knobs, census, P199 baseline), env_settings_explained.md + readme_cloudflare_tunnel_config.md execution-record addenda. Committed as e0bd9436.
- P200 refresh executed (2026-12-12): evaluated session_406 + commits 51fc0dfa/7b1900ea since the P199 rebuild — rebuild REQUIRED (development.py Leg A is baked-copy serving code; web suite runs from baked /app) but volume wipe NOT required (no rung/deps/compose change). Rebuilt api+web, recreated with P193 knobs (fresh health token), verified /app≡/repo on changed files, targeted rows green, external attacker-origin CORS now refused + browser login green. Docs updated to P200 execution reality (README provenance/CORS closure, SKILL §12+baseline, env_settings + tunnel P200 addenda, runner label/counts, this summary). Uncommitted.- P200 refresh executed (2026-12-12): evaluated session_406 + commits 51fc0dfa/7b1900ea since the P199 rebuild — rebuild REQUIRED (development.py Leg A is baked-copy serving code; web suite runs from baked /app) but volume wipe NOT required (no rung/deps/compose change). Rebuilt api+web, recreated with P193 knobs (fresh health token), verified /app≡/repo on changed files, targeted rows green, external attacker-origin CORS now refused + browser login green. Docs updated to P200 execution reality (README provenance/CORS closure, SKILL §12+baseline, env_settings + tunnel P200 addenda, runner label/counts, this summary). Committed by owner (f9b240e6).
- P205 refresh executed (2026-12-13): evaluated session_412 + P201–P205 commits since the P200 rebuild — rebuild AND volume wipe REQUIRED: four schema rungs (v1.2.58–v1.2.61, all ADD-COLUMN/trigger-body — census holds 42/141 so the count hid the drift; mirror DBs probed with every rung column ABSENT), extensive P201–P205 prod code in both baked trees (regime_monitor_service.py missing from /app entirely), two P201 dependency pins, two new compose knobs. Wiped volumes (fresh initdb v1.2.61 both DBs, census 42/141, rung columns ×8 present, 9 beat rows), rebuilt images, FULL canonical run green in-mirror: backend 3594 (506s) / web 1312 / e2e 86 (9.0m) — the session_412 matrix reproduced. External phase: P193 five re-applied (fresh health token) + Z_SANDBOX_BUILD_SHA=HEAD (public health self-reports build_sha) + Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop — the split-host reload bounce (open since P179) CLOSED live in both CLI browsers (login → full reload stays /dashboard/). CORS attacker-refused held. Docs updated to P205 execution reality. Uncommitted.
Active
- (none)
Blocked
- (none)












Active
- (none)
Blocked
- (none)
← Editdocker/z_sandbox_last_refresh_summary.md
- (none)- (none)
BlockedBlocked
- (none)- (none)
Next MoveNext Move
1. (none) — all requested work complete; await user direction. Uncommitted (P200 refresh docs): docker/README.md, docker/run_z_sandbox_tests.sh, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md modified-unstaged; docs/archive/gg1 untracked, pre-existing; no commit/push made by assistant. (The P199 uncommitted set landed as e0bd9436.)1. (none) — all requested work complete; await user direction. Uncommitted (P205 refresh docs): docker/README.md, docker/run_z_sandbox_tests.sh, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md modified-unstaged; docs/archive/gg1 (+ prompt-new.md, ww1) untracked, pre-existing; no commit/push made by assistant. (The P200 uncommitted set landed as f9b240e6.)
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, single-hostname tunnel routing (fixes reload bounce), production settings for any real data (dev CORS allow-all stands only while the knob is unset).2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files
Relevant Files- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–22, external tunnel section, P193 knobs, bugs #1–3, verification checklist.
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–22, external tunnel section, P193 knobs, bugs #1–3, verification checklist.- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3451/1279/86, census gate 42/141.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3451/1279/86, census gate 42/141.- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.
- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.
← Editdocker/z_sandbox_last_refresh_summary.md
- apps/backend/apps/core/services/email_invitation_service.py: P170 claim fix — bare fetch + GUC pin before joined reads/writes.- apps/backend/apps/core/services/email_invitation_service.py: P170 claim fix — bare fetch + GUC pin before joined reads/writes.
- apps/backend/apps/core/services/membership_service.py: P170 accept fix — GUC pin before membership.save(update_fields=[...]).- apps/backend/apps/core/services/membership_service.py: P170 accept fix — GUC pin before membership.save(update_fields=[...]).
- apps/backend/apps/core/views/_refresh_cookie.py: host-only session_hint/set_session_hint (no Domain attr) — root of split-host reload limitation.- apps/backend/apps/core/views/_refresh_cookie.py: host-only session_hint/set_session_hint (no Domain attr) — root of split-host reload limitation.
- apps/web/src/lib/csp.ts + apps/web/src/proxy.ts + apps/web/src/lib/api-client.ts: CSP connect-src 'self' ${apiUrl}, session-evidence/silent-refresh logic (hasSessionEvidence).- apps/web/src/lib/csp.ts + apps/web/src/proxy.ts + apps/web/src/lib/api-client.ts: CSP connect-src 'self' ${apiUrl}, session-evidence/silent-refresh logic (hasSessionEvidence).
- scripts/status_manifest.json: live expected counts (3451/1279/86, badge 4816 at last read).- scripts/status_manifest.json: live expected counts (3594/1312/86, badge 4992 at last read).
- scripts/bootstrap_demo_substrate_session40.sh: demo substrate seeder; verify step reads token from ${E2E_BACKEND_LOG:-/tmp/backend.log}.- scripts/bootstrap_demo_substrate_session40.sh: demo substrate seeder; verify step reads token from ${E2E_BACKEND_LOG:-/tmp/backend.log}.
- docs/session_406.md: latest session log (P200: 3451/1279/86 native matrix); docs/session_403.md is the P199 mirror matrix (3449/1278/86); docs/session_394.md is the superseded P192 snapshot (3200/1237/86).- docs/session_412.md: latest session log (P205: 3594/1312/86 native matrix, reproduced in-mirror at the P205 refresh); docs/session_406.md is the P200 log; docs/session_403.md is the P199 mirror matrix (3449/1278/86); docs/session_394.md is the superseded P192 snapshot (3200/1237/86).
Important Context
Important Context- Credentials (verified live repeatedly, incl. P199): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.
- Credentials (verified live repeatedly, incl. P199): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.- Session lifetimes (live-decoded): mirror runs config.settings.development → access 60 min, refresh 30 days sliding (development.py:132-133; cookie Max-Age=2592000, HttpOnly, Path=/api/v1/auth/, SameSite=Lax, no Secure under DEBUG). Production settings (base.py): 15 min / 7 days. No idle/inactivity logout exists; open-tab sessions silently refresh on 401 (api-client.ts hasSessionEvidence via in-memory token) and effectively never time out. Verified: refresh rotation POST returned 200 with rotated pair.
- Session lifetimes (live-decoded): mirror runs config.settings.development → access 60 min, refresh 30 days sliding (development.py:132-133; cookie Max-Age=2592000, HttpOnly, Path=/api/v1/auth/, SameSite=Lax, no Secure under DEBUG). Production settings (base.py): 15 min / 7 days. No idle/inactivity logout exists; open-tab sessions silently refresh on 401 (api-client.ts hasSessionEvidence via in-memory token) and effectively never time out. Verified: refresh rotation POST returned 200 with rotated pair.- Split-host limitation (re-verified live P199): external login works, but full reload/new tab bounces to /login — host-only session_hint on the API hostname is invisible to JS on the web hostname, so no pre-flight refresh fires after the in-memory token dies. Closures: single-hostname tunnel routing (preferred, operator-side) or env-driven cookie Domain code change. Passkeys needed WEBAUTHN_RP_ID (now set).
- Split-host limitation (re-verified live P199): external login works, but full reload/new tab bounces to /login — host-only session_hint on the API hostname is invisible to JS on the web hostname, so no pre-flight refresh fires after the in-memory token dies. Closures: single-hostname tunnel routing (preferred, operator-side) or env-driven cookie Domain code change. Passkeys needed WEBAUTHN_RP_ID (now set).
← Editdocker/z_sandbox_last_refresh_summary.md
- Credentials (verified live repeatedly, incl. P199): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.- Credentials (verified live repeatedly, incl. P199): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.
- Session lifetimes (live-decoded): mirror runs config.settings.development → access 60 min, refresh 30 days sliding (development.py:132-133; cookie Max-Age=2592000, HttpOnly, Path=/api/v1/auth/, SameSite=Lax, no Secure under DEBUG). Production settings (base.py): 15 min / 7 days. No idle/inactivity logout exists; open-tab sessions silently refresh on 401 (api-client.ts hasSessionEvidence via in-memory token) and effectively never time out. Verified: refresh rotation POST returned 200 with rotated pair.- Session lifetimes (live-decoded): mirror runs config.settings.development → access 60 min, refresh 30 days sliding (development.py:132-133; cookie Max-Age=2592000, HttpOnly, Path=/api/v1/auth/, SameSite=Lax, no Secure under DEBUG). Production settings (base.py): 15 min / 7 days. No idle/inactivity logout exists; open-tab sessions silently refresh on 401 (api-client.ts hasSessionEvidence via in-memory token) and effectively never time out. Verified: refresh rotation POST returned 200 with rotated pair.
- Split-host limitation (re-verified live P199): external login works, but full reload/new tab bounces to /login — host-only session_hint on the API hostname is invisible to JS on the web hostname, so no pre-flight refresh fires after the in-memory token dies. Closures: single-hostname tunnel routing (preferred, operator-side) or env-driven cookie Domain code change. Passkeys needed WEBAUTHN_RP_ID (now set).- Split-host limitation (re-verified live P199): external login works, but full reload/new tab bounces to /login — host-only session_hint on the API hostname is invisible to JS on the web hostname, so no pre-flight refresh fires after the in-memory token dies. Closures: single-hostname tunnel routing (preferred, operator-side) or env-driven cookie Domain code change. Passkeys needed WEBAUTHN_RP_ID (now set).
- CORS execution reality (P200, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop set in the api container BINDS under development settings since 51fc0dfa (allow-all OFF when the knob is set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, the allowed origin is reflected exactly (verified live post-rebuild). The binding requires the rebuilt api image (baked /app copy); on a stale image the knob stays inert.- CORS execution reality (P200, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop set in the api container BINDS under development settings since 51fc0dfa (allow-all OFF when the knob is set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, the allowed origin is reflected exactly (verified live post-rebuild). The binding requires the rebuilt api image (baked /app copy); on a stale image the knob stays inert.
- Split-host reload closure (P205, supersedes the open limitation): Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop set externally → session_hint carries Domain=jesspete.shop (verified on the wire) → pre-flight silent refresh fires after full reload → login → reload stays /dashboard/ in BOTH CLI browsers. The HttpOnly refresh token stays host-only. Unset = host-only DX posture (the runner's plain legs).
- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = trio only; read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN; compose healthcheck sends X-Health-Token and stays healthy. Plain recreates without the env un-shrink the body.
- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.
- Census: framework-excluding pg_class query = 42 objects / 141 policies both DBs at schema v1.2.57 (P193 trigger v1.2.53, P194 totp ladder v1.2.54, P195 F8 conjunct v1.2.55, P197 email-outbox table v1.2.56, P198 passkey ladder v1.2.57); naive counts read higher after framework tables land (41 at P192). Initdb 02-test-db.sh expects 42/141 fail-closed. P199 probes confirmed core.email_outbox, webauthn/totp ladder columns ×3, 9 beat rows.
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.

- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = trio only; read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN; compose healthcheck sends X-Health-Token and stays healthy. Plain recreates without the env un-shrink the body.
- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.
- Census: framework-excluding pg_class query = 42 objects / 141 policies both DBs at schema v1.2.57 (P193 trigger v1.2.53, P194 totp ladder v1.2.54, P195 F8 conjunct v1.2.55, P197 email-outbox table v1.2.56, P198 passkey ladder v1.2.57); naive counts read higher after framework tables land (41 at P192). Initdb 02-test-db.sh expects 42/141 fail-closed. P199 probes confirmed core.email_outbox, webauthn/totp ladder columns ×3, 9 beat rows.
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
← Editdocker/z_sandbox_last_refresh_summary.md
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.
- Current containers: healthy in external configuration (P200-built images at 51fc0dfa + register fix, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api P193 knobs set with CORS binding live, volumes HELD at v1.2.57 with demo substrate). Screenshots: /tmp/opencode/ext-p199-agent-browser.png, /tmp/opencode/ext-p200-agent-browser.png.- Current containers: healthy in external configuration (P205-built images at 2e3c1a2d, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api P193 five + BUILD_SHA + SESSION_HINT_DOMAIN knobs set, volumes FRESH at v1.2.61 with demo substrate; full matrix 3594/1312/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p205-agent-browser.png (+ ext-p199/ext-p200 priors).
- Env-var roles (for down -v-style commands): all four Z_SANDBOX_* secrets are interpolation-guard-required (:?) but functionally inert for down; on up: SECRET_KEY→Django/SimpleJWT HS256 signing (base.py:28,325), DB_PASSWORD→Postgres superuser bootstrap (empty-volume only, compose line 61), APP_PASSWORD→ledgersg_app role via 03-app-role.sh + api serving DSN (first-boot only, dev parity CHANGE_ME_IN_PRODUCTION), REDIS_PASSWORD→redis --requirepass + api REDIS_URL cache/broker.
- Env-var roles (for down -v-style commands): all four Z_SANDBOX_* secrets are interpolation-guard-required (:?) but functionally inert for down; on up: SECRET_KEY→Django/SimpleJWT HS256 signing (base.py:28,325), DB_PASSWORD→Postgres superuser bootstrap (empty-volume only, compose line 61), APP_PASSWORD→ledgersg_app role via 03-app-role.sh + api serving DSN (first-boot only, dev parity CHANGE_ME_IN_PRODUCTION), REDIS_PASSWORD→redis --requirepass + api REDIS_URL cache/broker.
$ grep -n "expect-lines 3" docker/z_sandbox_last_refresh_summary.md; grep -n "3451/1279" docker/z_sandbox_last_refresh_summary.md docker/README.md docker/z-sandbox-tests-execution_SKILL.md | head -8
41:- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3451/1279/86, census gate 42/141.
docker/z_sandbox_last_refresh_summary.md:21:- Mirror built/test-green through successive refreshes: P170 mounts/forwarder/census move-aside/.venv shim/RUFF_CACHE_DIR; P178 run 3022/1119/86; P192 run 3200/1237/86 (fresh volumes v1.2.52, census 41/137); P199 run 3449/1278/86 (fresh volumes v1.2.57, census 42/141 both DBs) — backend 516s, web 171s, e2e 8.9m, ALL SELECTED SUITES GREEN; P200 refresh (51fc0dfa): api+web images rebuilt from HEAD on HELD v1.2.57 volumes (no schema rung/deps/compose change — no wipe), changed rows re-verified in-mirror (CORS module 2/2 + parity 6/6 backend, register-claim 6/6 web from baked /app), external CORS flip proven live (attacker refused). Full P200 matrix 3451/1279/86 proven natively (session_406).
docker/z_sandbox_last_refresh_summary.md:41:- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3451/1279/86, census gate 42/141.
docker/z-sandbox-tests-execution_SKILL.md:499:full 3451/1279/86 matrix was proven natively at P200
← Editdocker/z_sandbox_last_refresh_summary.md
1. (none) — all requested work complete; await user direction. Uncommitted (P205 refresh docs): docker/README.md, docker/run_z_sandbox_tests.sh, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md modified-unstaged; docs/archive/gg1 (+ prompt-new.md, ww1) untracked, pre-existing; no commit/push made by assistant. (The P200 uncommitted set landed as f9b240e6.)1. (none) — all requested work complete; await user direction. Uncommitted (P205 refresh docs): docker/README.md, docker/run_z_sandbox_tests.sh, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md modified-unstaged; docs/archive/gg1 (+ prompt-new.md, ww1) untracked, pre-existing; no commit/push made by assistant. (The P200 uncommitted set landed as f9b240e6.)
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant FilesRelevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–22, external tunnel section, P193 knobs, bugs #1–3, verification checklist.- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–22, external tunnel section, P193 knobs, bugs #1–3, verification checklist.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3451/1279/86, census gate 42/141.- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3594/1312/86, census gate 42/141.
- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.
- docker/env_settings_explained.md: env-var reference (P192 transcript capture + P193 knob table + P199 execution record).- docker/env_settings_explained.md: env-var reference (P192 transcript capture + P193 knob table + P199 execution record).
- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution record.- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution record.
- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs the five P193 knobs.- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs the five P193 knobs.
$ bash -n docker/run_z_sandbox_tests.sh && echo RUNNER-SYNTAX-OK; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python -m pytest -q …
(21 earlier lines)
 docker/env_settings_explained.md          |  13 ++++
 docker/readme_cloudflare_tunnel_config.md |   7 ++
 docker/run_z_sandbox_tests.sh             |   6 +-
 docker/z-sandbox-tests-execution_SKILL.md |  26 +++++++
 docker/z_sandbox_last_refresh_summary.md  |  18 ++---
 6 files changed, 126 insertions(+), 60 deletions(-)
Verdict: yes — rebuild and volume wipe both required; executed
The delta since the P200 rebuild (51fc0dfa → P201–P205 → HEAD 93038159): 334 files under apps/, including four schema rungs (v1.2.58 trigger-body → v1.2.61 snapshot columns, all ADD-COLUMN class), extensive production code in both tiers (P203's regime_monitor_service.py didn't exist in the baked /app at all), two dependency pins tightened at P201, and two new compose knobs.
The trap this refresh: the census count alone (42/141) would have said "nothing moved." Probing the rung columns on both mirror DBs proved every one absent (mfa_step_up_scope, gst_registration_regime, supply_class, the ×5 snapshot columns — all 0): the volumes were four rungs behind at v1.2.57 while the schema file says v1.2.61. Per doctrine: wipe, never multi-rung patch.
What was done
- Volumes wiped, fresh initdb at v1.2.61 on both DBs (census 42/141, rung columns present ×8, 9 beat rows), images rebuilt from HEAD, substrate re-seeded.
- Full canonical run green in-mirror — backend 3594 passed (506s), web 1312 passed (160 files), e2e 86 passed (9.0m): the session_412 matrix reproduced in the mirror, not just natively.
- External phase re-applied the P193 five (fresh health token) plus the two new knobs: Z_SANDBOX_BUILD_SHA = HEAD (public health now self-reports the additive build_sha, no detail leak) and Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop.
- Headline: the split-host reload bounce is closed. Open since P179 and re-verified at P199/P200, it now survives a full reload in both CLI browsers (login → /dashboard/ → reload → stays), because the session_hint morsel carries Domain=jesspete.shop (verified on the wire) and the pre-flight silent refresh fires. CORS attacker-refused held; rpId, CSP, health trio all green.
Docs updated to execution reality (uncommitted)
- docker/README.md — P205 provenance (wipe + full matrix), knobs now seven, pitfall #20 and the limitation row rewritten as closed via option 2, stale pins (web heading, bug-section counts)
- docker/z-sandbox-tests-execution_SKILL.md — §12 gains both knobs with the live-verification note; executed-refresh paragraph (with the "probe rung columns, not just the census" lesson)
- docker/env_settings_explained.md + docker/readme_cloudflare_tunnel_config.md — P205 addenda (knob observations; M-03 closure)
- docker/run_z_sandbox_tests.sh — compose() now forwards both new knobs; the two invisible-drift spots the parity gate can't see (line-21 comment, EXPECTED label) re-pinned to P205/1312
- docker/z_sandbox_last_refresh_summary.md — P205 refresh recorded end-to-end
Stack left healthy in external configuration at HEAD. Still operator-side: Cloudflare Access, demo-password rotation, edge HTTPS/HSTS.

---

## P206 addendum (2026-12-14 — the assistant's post-P205 note)

The repo moved past the P205 tree this log refreshed (commit `b86e5ca3`
+ the P206 wave): the file-seam integrity wave landed at 2026-12-14
(the IGDS file-seam refusal `igds_section_requires_approval` finally
raised as the typed error the docs claimed; the payment_date
persistence + the DETAIL's `payment` block; the period-creation
IntegrityError swallow narrowed to the exact-duplicate race; the
journal create surface MANUAL-only; the blank UEN stores NULL; the
rider pair). NO schema rung — the census HOLDS at 42/141 and the
version pins stay v1.2.61, so the NEXT mirror refresh needs only the
image rebuild (no volume wipe — every rung column is unchanged). The
canonical matrix to reproduce in-mirror on the next refresh:
**pytest 3615 / vitest 1312 / e2e 86** (badge 5013; the expect-lines
in `docker/run_z_sandbox_tests.sh` are bumped to match). The mirror's
own live-refresh procedure is unchanged (the owner's side action).

## P209 addendum (2026-12-14 — the envelope-unification wave's note)

The repo moved past the P208 tree (this session's P209 wave at the
post-`c246b5f9` tree): the envelope unification landed — the JSON
404/500 fallback handlers for `/api/` (R9-L1's production half), the
DRF-native error-envelope unification (F-08: every serializer 400
and detail-only 401-405-429 shape rides the ONE envelope, the field
errors under `details.field_errors`, the web api-client reading the
same key), the lock-cap operator unlock (`mfa_unlock_totp_device` —
the reseal precedent's shape, R9-L2), and the dashboard threshold
rename (`current_turnover` on the dashboard; `gst_threshold_limit`
on the alerts twin, R9-L8). **Schema rung v1.2.63 — FUNCTION rider +
CONSTRAINT rider** (the `audit.append_event` auth-shape action
vocabulary gains `MFA_DEVICE_OPERATOR_UNLOCK`; the
`chk_event_log_action` CHECK re-derives with the word): the census
HOLDS at 42/141, and the rung was applied idempotently to BOTH local
databases this session (the extracted function block + the ALTER
pair, one `psql -f` each) — verified live (the function carries the
word; the constraint carries the word; the p158 literal-run gate
re-proven after the comment apostrophe lesson below). The NEXT
mirror refresh must apply the same two rung blocks PLUS the later
rungs on the held volumes (or wipe): v1.2.64 (P210 — the §14a
global-role seed guard, DATA-SEED ONLY: a wipe-and-reseed needs
nothing, a held-volume refresh needs nothing either — the guards live
in the file the fresh loads read) and v1.2.65 (P211 — the email-outbox
kind CHECK widening: `ALTER TABLE core.email_outbox DROP CONSTRAINT
IF EXISTS email_outbox_kind_check; ALTER TABLE core.email_outbox ADD
CONSTRAINT email_outbox_kind_check CHECK (kind IN (... the six prior
kinds plus MFA_DEVICE_LOCKED, MFA_DISABLED, RECOVERY_CODE_USED))`
on both databases); the canonical matrix to reproduce in-mirror:
**pytest 3739 / vitest 1314 / e2e 86** (badge 5139; the expect-lines
in `docker/run_z_sandbox_tests.sh` are bumped to match). **The P212
line (2026-12-14, session 424):** the dependency-security wave moved
the backend count again — **pytest 3742 / vitest 1314 / e2e 86**
(badge 5142; the +3 is the p212 dependency-security floor gate —
the seven-CVE register's floor row + the manifest↔venv coherence
row + the floor-constant self-check) AND the venv stack itself moved
— **Django 6.0.10 → 6.0.11** (the patch release closing the
seven-CVE pip-audit register): a mirror refresh after P212 needs NO
schema work (v1.2.65 holds — the rung list above is unchanged) but
MUST rebuild the image so the manifest's `django==6.0.11` flows
into the baked venv (the Dockerfile installs from pyproject; no
image-layer pin exists to re-aim). pip-audit + npm audit re-proven
0 vulnerabilities at the bumped tree. **The P215 line (2026-12-14,
session 430):** the host-adaptation env-seam merge wave — the
Hostinger VPS change request CR-1…CR-4 merged upstream as four
default-parity env seams (the Playwright `webServer.url` probe
honours `PLAYWRIGHT_BASE_URL`; the testing cache `LOCATION` honours
`TEST_REDIS_URL` invocation-env-only in the P62 doctrine; the
development `ALLOWED_HOSTS` honours the env in the `Csv()` idiom;
the five live-DB DSN files honour `TEST_PG_HOST` — 9 sites, the
literal VPS socket path merged nowhere), closed by the standing
gate `tests/security/test_host_adaptation_env_seams_p215.py` (13
rows): backend **3764 → 3777**, badge **5164 → 5177**. NO schema
rung, NO venv change, NO production behaviour change — the seams
default byte-identical, and the mirror itself never sets any of the
four env names, so a mirror refresh needs ONLY the image rebuild
(the runner's expect-lines read 3777/1314/86). **The P214 line (2026-12-14,
session 428):** the app-tier doc-truth wave — a docs +
standing-gate-only wave (no production code, no schema rung, no
web-code change, no venv change): backend **3751 → 3764** (+13 the
`tests/security/test_apptier_doc_truth_p214.py` gate — the
app-level operator docs [the backend README + the TESTING guide +
the web STARTUP_GUIDE/README pair] pinned to the pyproject pins,
the schema header, the test-DB census, the URL resolver, the
Makefile, the settings' canonical DB name, the package.json
scripts, the manifest), badge **5151 → 5164**. A mirror refresh
after P214 needs NO schema work and NO venv work — v1.2.65 and
Django 6.0.11 both hold; the next image rebuild simply bakes the
new tree (the runner's expect-lines read 3764/1314/86).
**The P213 line (2026-12-14,
session 426):** the unpinned-surface truth wave — a docs +
standing-gate-only wave (no production code, no schema rung, no
web-code change, no venv change): backend **3742 → 3751** (+9 the
`tests/security/test_unpinned_surface_truth_p213.py` gate — the
poster's stat-tile family + the Hostinger skill's live rows pinned
to the manifest/schema-header/test-DB-census/pyproject-pin/plan-
register), badge **5142 → 5151**. A mirror refresh after P213
needs NO schema work and NO venv work — v1.2.65 and Django 6.0.11
both hold; the next image rebuild simply bakes the new tree (the
runner's expect-lines read 3751/1314/86).
The
live-lesson for any future rung author: **an apostrophe inside a SQL
comment ("report 2's R9-L2") shifts the p158 gate's literal-run
regex across the whole file** — write possessives without the
apostrophe ("report-2 R9-L2") in every comment that will live inside
database_schema.sql.
