HEAD is 52024757 (P179; manifest 3063/1119/86, schema still v1.2.47 so volumes stay valid). Rebuilding both images with current code — tests skipped per your instruction:
+1 command
Build green. Recreating api + web on the new images, with web pinned to the external API URL so its CSP connect-src and client bundle match the tunnel origin:
+1 command, 1 thought
CSP now reads connect-src 'self' https://ledgersg-api.jesspete.shop. Running the agent-browser sanity check on the external web URL:
+1 command
External web renders and correctly redirects unauthenticated users to /login. Attempting the demo login through the browser to exercise the external API leg:
+1 command
Login succeeded externally — dashboard with real data. Now checking console/network cleanliness, cookies, and the critical reload leg (split-domain session_hint visibility):
+1 command
CORS preflights pass (200), login/metrics all 200, zero page errors. Cookies list is empty on the web host (they live on the API subdomain) — now the reload leg:
+1 command, 1 thought
Reload bounces to /login — the split-domain limitation is real (in-memory token lost; session_hint lives on the API subdomain, invisible to JS on the web subdomain). Checking whether the cookie's Domain is env-configurable, and running the playwright-cli leg:
+3 commands
Playwright confirms the same surface (Cloudflare beacon CSP-blocked, dev-HMR 502s through the tunnel, expected 401 boot). Completing its login leg + API health, and probing user roles:
+2 commands, 2 thoughts
Both browsers verified the login leg externally (dashboard reached, API health JSON clean). Finishing the credential picture — staff/superuser flags and the demo user's role:
+1 command
No staff/superuser accounts exist — admin is role-based (demo@ledgersg.sg is org Owner). Now documenting the external topology. Checking the exact on-disk anchor points first:
+1 command, 3 edits, 1 read
Now the skill's §12 external-topology procedure and baseline refresh:
+2 edits
Final verification of the rebuilt stack, CSP pin, and doc diffs:
+1 command, 1 thought
Sanity checks complete on the rebuilt P179 stack. Results below — including one real limitation found live.
Containers + CSP
- Rebuilt both images at HEAD 52024757 (P179; manifest now 3063/1119/86), volumes preserved (schema still v1.2.47, no rung in P179). Tests skipped as instructed.
- Web CSP configured: recreated web with NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop. Both the client bundle and the CSP (connect-src 'self' ${apiUrl} in src/lib/csp.ts) follow that env at dev-server start. Verified externally: connect-src 'self' https://ledgersg-api.jesspete.shop (was http://api:8000).
Browser sanity checks (agent-browser 0.45 + playwright-cli 0.1.26)
Check	agent-browser	playwright-cli
https://ledgersg.jesspete.shop/	loads → /login/?redirect=/dashboard/ ✓	loads → /login/ ✓
Demo login (demo@ledgersg.sg)	succeeded → /dashboard/ with real data (Command Center, GST tiles, org switcher)	succeeded → /dashboard/
API network leg	OPTIONS preflight 200, login 200, organisations 200, metrics 200	/auth/me/ 401 (expected, unauthenticated boot)
Console / errors	0 page errors (React DevTools info + chart-size warnings only)	HMR websocket 502s + Cloudflare Insights beacon CSP-blocked (dev/tunnel noise, harmless)
https://ledgersg-api.jesspete.shop/api/v1/health/	JSON healthy, DB connected ✓	JSON healthy ✓
Screenshots: /tmp/opencode/ext-web-agent-browser.png, /tmp/opencode/ext-web-playwright.png.
⚠ Limitation found live: after login, a full page reload bounces to /login. The session_hint cookie is host-only (no Domain attribute in _refresh_cookie.set_session_hint), so on the split web/api hostnames it sits on the API subdomain where web JS can't read it — no pre-flight refresh fires once the in-memory token dies with the reload. Login itself works fully. Fixes (documented, not applied): single-hostname tunnel routing (preferred) or an env-driven cookie Domain. Passkeys externally would also need WEBAUTHN_RP_ID=ledgersg.jesspete.shop.
Configured application credentials
- Normal + admin (same account): demo@ledgersg.sg / demo1234pass on a FRESH volume (the bootstrap script's defaults; overridable via E2E_DEMO_EMAIL/PASSWORD) — but the STANDING mirror volume answers `DemoPass123456!` (the `docs/z_sandbox_sanity_check.py` DEMO_PASSWORD constant, how that volume was seeded). The P298/Wave F provenance note in `docker/env_settings_explained.md` carries both truths; a login probe against the live mirror that sends the fresh-volume default answers 401. Verified live just now: external login HTTP 200. This user holds the Owner role in the demo org — that is the admin tier here.
- No separate admin/staff users exist: is_staff/is_superuser are false for every row (0 staff rows in DB) — admin access is purely role-based (Owner).
- Other DB users (e2e-*@ledgersg.sg, p88-*, p89-*, …) are ephemeral test-minted accounts with random passwords — not configured credentials.
- Infra (dev mirror defaults): PostgreSQL ledgersg / ledgersg_secret_to_change; app role ledgersg_app / CHANGE_ME_IN_PRODUCTION; Redis password ledgersg_redis_dev_password.
Security flag: demo1234pass is printed in the repo's own DEPLOYMENT docs and is now internet-reachable via your tunnel with an Owner account. Fine for a demo substrate, but rotate it (or gate the tunnel with Cloudflare Access) before putting anything real behind these hostnames.
Docs updated (uncommitted)
- docker/README.md (+52): new "External access via Cloudflare Tunnel" section (recreate command, CSP verification, CORS note, split-host limitation + fixes) and pitfalls rows #19–20.
- docker/z-sandbox-tests-execution_SKILL.md (+64/−6): new §12 external-topology procedure (CSP pin → CLI-browser sanity walk → limitations), §8 triage rows, appendix baseline updated (P179 rebuild, suites skipped, manifest 3063).
Build · Muse Ember 1.1 Free · 11m 15s · 367.2 tok/s
◈Instructions updated: core/instructions
please meticulously plan to merge @docker/README_recent_update.md (from latest codebase commit) to your @docker/README.md 
 file  docker/README_recent_update.md  file  docker/README.md 
+2 thoughts
Analyzing both files precisely before presenting the merge plan — diffing on-disk copies, checking git state, manifest, and the script's expect-lines (the P178 parity gate binds all three):
+2 commands, 2 thoughts
The diff is small and clean — four hunks total. Here is the meticulous merge plan:
Diff inventory (docker/README.md mine/working vs docker/README_recent_update.md)
Base truth: manifest on disk is already 3063 / 1189 / 86 (P180, bf3c6660), and run_z_sandbox_tests.sh already expects 1189 — so the parity gate (test_z_sandbox_count_parity_p178) currently fails against my README's expected-totals row and passes against recent_update's. The files differ in exactly four places:
#	Location	Mine (455 lines)	Recent update (403 lines)	Merge decision
1	### Web unit (expect …) heading	1119 passed, 138 files	1189 passed, 144 files	take recent
2	Expected suite totals row	web 1119 (138 files)	web 1189 (144 files)	take recent (parity-gate-pinned)
3	Pitfalls rows #19–20 (tunnel CSP, split-host reload)	present	absent	keep mine
4	## External access via Cloudflare Tunnel section (~50 lines, before "Publishing the ports")	present	absent	keep mine
Everything else is byte-identical — backend 3063, provenance blockquote, localhost rule, bugs section, honest boundaries. Git state: README.md modified-unstaged (my edits), README_recent_update.md untracked, SKILL staged (untouched by this merge).
Execution steps
1. Apply hunks 1+3 (1119/138 → 1189/144) into docker/README.md via two surgical edits; preserve hunks 2+4 untouched.
2. Verify zero-loss: diff merged-vs-recent_update must show only my preserved blocks (rows #19–20 + External section); merged-vs-mine must show only the two count lines. Cross-check all three count surfaces against scripts/status_manifest.json (3063/1189/86).
3. Run the parity gate for real: single test file inside the api container from the /repo mount (test_z_sandbox_count_parity_p178.py — file-reading only, seconds). Docs-only change, so no rebuild and no suite re-run; external serving from the P179 build is unaffected (P180 was a test/coverage batch).
4. Dispose of the staging file per your choice below; final git status/diff --stat report. No commit unless you ask.
# Questions
Approve the merge direction (two count hunks from recent_update into my README, preserving the tunnel additions)?
Take counts, keep mine (Recommended)
What should happen to docker/README_recent_update.md after the merge?
Delete after merge (Recommended)
How should the merged README be verified?
Parity test in container (Recommended)
+1 thought
Approved — applying the two count hunks from recent_update into my README, preserving the tunnel additions:
+2 edits
Verifying zero-loss — diffing the merged README against the staging file (must show only my preserved tunnel blocks) and against HEAD:
+1 command
Zero-loss confirmed — merged vs staging differs only by my two preserved blocks (the one remaining 1119 is the dated P178 provenance record, parity-exempt by doctrine). Running the parity gate in the api container:
+1 command
Parity gate 6/6 passed. Deleting the staging file and confirming final state:
+1 command
Merge complete and verified. Nothing committed by me.
Result
- docker/README.md (455 lines) now carries both generations: P180's manifest-true counts (3063 / 1189-passed-144-files / 86 — Web-unit heading + Expected-totals row) and my preserved tunnel additions (External-access section + pitfalls #19–20). Vs HEAD it is a pure +52-line addition, zero deletions.
- Zero-loss proof: merged-vs-staging diff showed exactly two hunks, both pure additions of my blocks — nothing from recent_update was dropped except its duplication of content already present. The single remaining 1119 is the dated P178 provenance record (line 27), exempt from parity by doctrine.
- Parity gate green: test_z_sandbox_count_parity_p178.py run singly in the api container (/repo mount) — 6 passed, confirming README ↔ runner script ↔ status_manifest.json coherence at 3063/1189/86.
- docker/README_recent_update.md deleted (untracked staging artefact).
- External serving untouched: web healthy, CSP still pinned to https://ledgersg-api.jesspete.shop.
Git state: docker/README.md modified-unstaged (mine), docker/z-sandbox-tests-execution_SKILL.md staged (pre-existing, from the external session — untouched here). Say the word if you want these committed.

---

# P193 ADDENDUM (2026-12-12) — the before-you-expose hardening checklist

The 2026-12-12 audit pair (`docs/Independent_Code_Review_Audit_Report_2026-12-12_1.md` + `_2.md`) live-tested THIS tunnel topology and filed the deployment rows below. The dev mirror is BY DESIGN a dev stack (DEBUG on, the Next dev server, dev settings) — the rows are all about what must change BEFORE the tunnel carries anything beyond a synthetic demo.

## The audit rows and their remediations

| Audit row | Live evidence | Remediation (this repo, P193) | Operator action (the tunnel host) |
|---|---|---|---|
| R1-H-2 / R2-H-04 | Django DEBUG 404 lists the URLconf; admin publicly mounted; refresh cookie has NO `Secure` flag over HTTPS; plaintext `http://` reaches the API | The production settings (`config.settings.production`) already carry `Secure = not DEBUG`, HSTS, exact CORS and the E096/E098/E099 boot gates — the mirror deliberately runs `development` | **Do not put real data behind a dev-settings tunnel.** For a production host: `DJANGO_SETTINGS_MODULE=config.settings.production`, `next build && next start` (never the dev server), `ALLOWED_HOSTS` set, HTTPS-only at the edge |
| R1-H-3 | The documented demo credentials (demo@ledgersg.sg + the seeded password) authenticate on the public host | The substrate bootstrap takes `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` overrides (P99); the docs flag rotation | **Rotate the demo password** (or mint a per-session demo pair) AND gate the tunnel — see Cloudflare Access below |
| R2-M-01 | `OPTIONS` with `Origin: https://attacker.invalid` is reflected with `Access-Control-Allow-Credentials: true` | `CORS_ALLOWED_ORIGINS` is env-read by the settings; the z-sandbox compose now plumbs it (`Z_SANDBOX_CORS_ORIGINS`) | Set it to the exact web origin list on any public deployment — never leave the dev reflect-any default exposed |
| R2-M-02 | The passkey begin endpoint returns `rp.id = "localhost"` — the Chromium ceremony refuses on the real hostname (enrollment/passwordless DEAD on the tunnel) | `WEBAUTHN_RP_ID`/`WEBAUTHN_ORIGIN` are env-read; the z-sandbox compose now plumbs them (`Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN`) | Set both to the real web origin (e.g. `WEBAUTHN_RP_ID=ledgersg.jesspete.shop`, `WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop`) — the E099 production boot check enforces the pair on production settings |
| R2-M-03 / R2-I-06 | A full page reload bounces to `/login` (the `session_hint` cookie is host-only on the API hostname — split-host JS cannot read it) | Documented limitation; the preferred fix is topology, not code | **Route BOTH hostnames through ONE public hostname** (the web origin serves `/api/*` by proxy to the api container) — the split-host session persistence problem disappears with the split |
| R1-L-2 | `/api/v1/health/` publicly renders the `audit_emit` counters + the `breach_corpus` loaded flags | P193's `HEALTH_DETAIL_TOKEN` gate: UNSET keeps the full body (the in-network Docker probe contract); SET shrinks the public body to status/connectivity/version — the compose files and `check_docker_health.py` send `X-Health-Token` through the same value | Set `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (or `LEDGERSG_DOCKER_HEALTH_DETAIL_TOKEN`) on any public deployment |
| R1-M-2 (proxies) | Rate-limit IP resolution falls back to `REMOTE_ADDR` when `TRUSTED_PROXIES` is empty — behind the tunnel every client shares the tunnel's address | The P130 fail-closed proxy gate exists; the compose now plumbs `TRUSTED_PROXIES` (`Z_SANDBOX_TRUSTED_PROXIES`) | Set the Cloudflare tunnel egress ranges (or the tunnel container's IP) so per-client rate limiting keys on `CF-Connecting-IP` |

## Gate the tunnel with Cloudflare Access (the H-3 answer)

Before the tunnel carries anything beyond a throw-away demo:

1. Zero Trust dashboard → Access → Applications → **Add a self-hosted application** for `ledgersg.jesspete.shop` (and the API hostname).
2. Policy: allow your own email (One-time PIN or GitHub identity) — deny everything else.
3. Repeat for `ledgersg-api.jesspete.shop` (or block it entirely at Access and let the web origin's `/api/*` proxy be the only door).
4. Edge rules: **Always Use HTTPS** + HSTS on both hostnames (no plaintext `http://` origin path — R2-H-04's live probe reached the app over cleartext).
5. Rotate the demo credentials (`E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` overrides at the substrate bootstrap — never the committed default on a public host).

## The single-hostname topology (the M-03 fix)

The reload bounce and the passkey RP-ID rows share one root: TWO public hostnames. The preferred topology: ONE hostname serving the web app and proxying `/api/*` to the api container (a Cloudflare Origin Rule or the tunnel's own service mapping does it) — then `session_hint` is same-host, the refresh cookie flows, `WEBAUTHN_RP_ID` is the real origin, and the CSP keeps a single `connect-src 'self'`.

## Execution record (2026-12-12, P199 mirror redeploy)

Applied and verified live on this tunnel (api + web recreated; see `docker/env_settings_explained.md`'s execution record for values):

- **R1-L-2 health detail — CLOSED live:** with `Z_SANDBOX_HEALTH_DETAIL_TOKEN` set, the public health body is the status/connectivity/version trio; the token'd in-network probe returns `audit_emit` + `breach_corpus` and the compose healthcheck stays healthy.
- **R2-M-02 passkey RP — begin shape CLOSED live:** passwordless begin answers `rpId = ledgersg.jesspete.shop` (was `localhost`). A full ceremony still needs a real authenticator passkey enrolled — not exercised by the CLI browsers this refresh.
- **R1-M-2 trusted proxies — set, mechanism only:** `Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1` (cloudflared's loopback peer). No rate-limit probe was run against it; treat as wired-not-proven.
- **R2-M-01 CORS — set but INERT on the dev mirror:** preflight from an attacker origin is still reflected with `Access-Control-Allow-Credentials: true` because development settings force `CORS_ALLOW_ALL_ORIGINS = True`. The env knob only binds under production settings. **The dev mirror must not carry real data on this tunnel.**
- Browser sanity (agent-browser + playwright-cli): `/` → `/login/`, demo login → `/dashboard/` with real data, SPA navigation works, zero page errors (agent-browser), external API login HTTP 200, CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`.

Still operator-side (unchanged): Cloudflare Access gating (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings + `next build` for any real hosting (R1-H-2), and the single-hostname topology (R2-M-03 — the reload bounce was re-verified live: login works, full reload → `/login`).

## Execution addendum (2026-12-12, P200 mirror refresh — supersedes the R2-M-01 row above)

- **R2-M-01 CORS — CLOSED live on this tunnel:** the P200 fix (`51fc0dfa`, Leg A) makes development settings honor the knob — `CORS_ALLOWED_ORIGINS` set → `CORS_ALLOW_ALL_ORIGINS` OFF + the explicit list binds; unset → the DX allow-all default. The api image was rebuilt from HEAD (the dev server serves the baked `/app` copy — on the stale P199 image the knob stayed inert and attacker origins were still reflected, re-proven minutes before the rebuild) and recreated with the same value. Probes after: `https://ledgersg.jesspete.shop` reflected exactly with credentials; `https://attacker.invalid` receives **no CORS headers**; browser demo login green (agent-browser, zero page errors), external API login HTTP 200, CSP unchanged, health trio unchanged, `rpId` unchanged.
- Everything else in the P199 record stands (health gate, trusted proxies wired-not-probed, operator-side list). The mirror still must not carry real data — DEBUG settings + the public demo credentials are unchanged by this fix.

## Execution addendum (2026-12-13, P205 mirror refresh — M-03 reload bounce closed)

- **R2-M-03 split-host reload bounce — CLOSED live via option (2):** the P202 knob (`SESSION_HINT_COOKIE_DOMAIN`, shipped in `51fc0dfa`'s successor waves) was applied with `Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop`. The `session_hint` morsel now carries `Domain=jesspete.shop` (verified on the wire at login), the web host's JS reads the marker, the pre-flight silent refresh fires after a full reload — both CLI browsers: demo login → `/dashboard/` → full reload → **stays on `/dashboard/`** (agent-browser zero page errors; playwright-cli console shows only the dev-server HMR websocket 502s expected of `next dev` behind a tunnel). The single-hostname topology below remains the cleaner long-term shape, but it is no longer required for reload persistence. The HttpOnly refresh token deliberately stays host-only on the API hostname.
- **Build provenance (P201 knob, applied):** `Z_SANDBOX_BUILD_SHA` = HEAD at the refresh — the public health body self-reports the additive `build_sha` (now `93038159…`, the session-log commit) beside the trio; no detail blocks leak publicly, the token'd in-network body is unchanged in shape.
- **Refresh shape:** volumes wiped (v1.2.57 → v1.2.61, four ADD-COLUMN/trigger rungs — the census held 42/141 throughout, so the wipe was driven by the rung-column probes, not the count), images rebuilt, full canonical run green in-mirror (3594/1312/86). R2-M-01 CORS stays closed (attacker refused / allowed exact, re-verified), health gate and `rpId` unchanged, trusted proxies still wired-not-probed.
- Still operator-side: Cloudflare Access gating (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for any real hosting (R1-H-2).

## Execution addendum (2026-12-14, P215 mirror refresh)

- Refresh shape: volumes wiped (v1.2.61 → v1.2.65), images rebuilt from HEAD `5ed53f1c`, full canonical run green in-mirror (3777/1314/86). All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `5ed53f1c…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Environment note: the host disk hit 100% mid-refresh (builder cache; DB checkpointer PANIC + one clean crash-recovery, substrate intact) producing transient write-path 500s — pruned 11.13GB (`docker builder prune -f`), all transients gone. See README pitfall #23; prune between refresh cycles.
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-15, P216 mirror refresh)

- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.65 — P216 added no rung), images rebuilt from HEAD `508d838c`, full canonical run green in-mirror first pass (3791/1314/86). All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `508d838c…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Environment note: the pitfall #23 doctrine was applied pre-emptively this refresh (builder prune before the run, 793.8MB) — no disk incidents, no write-path transients.
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-15, P221 mirror refresh)

- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.67), images rebuilt from HEAD `3622aa4d`, full canonical run green in-mirror after two at-source fixes (3842/1314/86). The first run exposed a schema defect with tunnel relevance: a missing comma in `database_schema.sql`'s final `chk_event_log_action` re-derive merged two audit words into one bogus literal — `MFA_DEVICE_LOCKED` and `IGDS_APPROVAL_WITHDRAWN` audit rows silently failed to land (fail-open swallow). Fixed at source (README bug #4); the login audit emit verified landing post-fix (105 LOGIN rows and counting).
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `3622aa4d…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-15, P222 mirror refresh)

- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.67 — no rung change at P222), images rebuilt from HEAD `bb420eb8`, full canonical run green in-mirror first pass (3853/1314/86). The bug #4 class is closed upstream (P222 gate + six intermediate-block comma fixes, file-internal); the mirror's fresh-load word census re-verified it (39 words, 0 merged, both DBs) — the audit-emit channel the tunnel's login smoke exercises is sound.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `bb420eb8…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-16, P225 mirror refresh)

- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.68 — the P224 journal INSERT-seal rung), images rebuilt from HEAD `aca87402`, full canonical run green in-mirror after two in-step fixes (3879/1314/86): the poster sprint-surface re-aim (P224→P225, p213 gate) and the runner's forwarder listen-wait hardening (the p224 seal gate's loopback connects raced the relay bind). Post-load probes: composite FKs ×3 + seal trigger present both DBs; audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `aca87402…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-16, P229 upstream brief)

- The wave is schema/service only (schema rung v1.2.72: the access-revocation cutoff column + the §15 reference grants; backend +18 to 3998) — NO tunnel-relevant change: the split-host routing, the CORS binding, the `rpId`, the health gate and the CSP all hold exactly as the P225 refresh left them. The next mirror refresh (per the summary's brief) re-verifies on fresh volumes at v1.2.72.
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-17, P235 mirror refresh)

- Refresh shape: system prune first (3.433GB; disk 94% → 91%), volumes wiped by instruction (fresh initdb at v1.2.76 — nine rungs above the mirror's prior load), images rebuilt from HEAD `a19e9a7e`, full canonical run green in-mirror after two in-step fixes (4117/1314/86): upstream scripts-lint findings (F541/E501/I001 in the session-475 verify script) and the runner's PIPESTATUS capture bug (killed run 1 after the backend leg; one-expansion array snapshot at all three sites).
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `a19e9a7e…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-18, P242 mirror refresh)

- Refresh shape: system prune first (1.983GB; disk 93% → 91%), volumes wiped by instruction (fresh initdb at v1.2.81 — five rungs above the mirror's prior v1.2.76 load; census MOVES 42/141 → 45/150), images rebuilt from HEAD `b6a59f9e`, full canonical run green in-mirror first pass (4292/1316/86). In-step: the runner's census gate re-pinned 42/141 → 45/150 (it still carried the stale pair). Post-load probes: census 45/150 both DBs, the P242 `uq_filing_break_glass_one_active` index present both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `b6a59f9e`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-19, P254 mirror refresh)

- Refresh shape: system prune first (39.57MB — the prior post-prune had cleared the set; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.87 — six rungs above the mirror's prior v1.2.81 load; census MOVES 45/150 → 48/157), images rebuilt from HEAD `18d84a70`, full canonical run green in-mirror after in-step fixes (4431/1343/86): six mypy errors over the tests-ratchet pin fixed at source (incl. the coverage_service `is_configured()` property-call runtime bug), the p244 psql-path shim + ledger-stamp arming added to the runner. Post-load probes: census 48/157 both DBs, ledger stamp `1.2.87|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `18d84a70`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-19, P262 mirror refresh)

- Refresh shape: system prune first (39.57MB; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.87 — the version + census HOLD from the prior load, 48/157; the schema file's bytes moved in the P255–P262 waves so the ledger stamp re-armed to the new live hash), images rebuilt from HEAD `82f5c378`, full canonical run green in-mirror FIRST PASS (4489/1343/86) — no in-step defects; the P254 runner arming (psql shim + ledger stamp) carried clean. Post-load probes: census 48/157 both DBs, ledger stamp `1.2.87|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `82f5c378`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-20, P273 mirror refresh)

- Refresh shape: system prune first (39.57MB; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.89 — two rungs above the prior v1.2.87 load; census HOLDS 48/157; the schema file's bytes moved so the ledger stamp re-armed to the new live sha256 `be64d755…`), images rebuilt from HEAD `2e803f7e`, final canonical run green in-mirror after two in-step fixes (4637/1361/86): `ripgrep` added to `docker/z-sandbox-backend.Dockerfile` (the P266 boot-object-set gate shells out to `rg`; the api image lacked it) and the web test `auth-provider-completion.test.tsx` wait hardened to the org-bearing `"authed|Org A"` state (it previously asserted a role flag before `/organisations/` populated `currentRole`; one flake in run 2, green in run 1 and run 3). Post-load probes: census 48/157 both DBs, ledger stamp `1.2.89|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `2e803f7e`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-21, P284 mirror refresh)

- Refresh shape: system prune first (0B — the prior post-prune had cleared the set; disk holds 91%/14G free), volumes wiped by instruction (fresh initdb at v1.2.96 — seven rungs above the prior v1.2.89 load; census HOLDS 48/157; the schema file's bytes moved +618/−33 lines so the ledger stamp re-armed to the new live sha256 `b7519e66…`), images rebuilt from HEAD `68cd9402`, final canonical run green in-mirror after one in-step fix (4807/1381/86): the `coverage_service.py:1051` mypy narrow (`isinstance(exponent, int)` — the p235 slice's single error over the tests-ratchet pin, both run-1 backend failures; committed upstream `d3312859` mid-run). Post-load probes: census 48/157 both DBs, ledger stamp `1.2.96|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `d3312859`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).
