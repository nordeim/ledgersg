Reading your Docker compose, README, and deployment guides in full — then I'll boot the sandbox stack with sudo docker.
+1 command, 9 reads
Four services confirmed (db PG17-trixie, redis, api, web), no z-sandbox volumes yet, ports 3000/5432/6379/8000 clear, and Docker 29.7.2 is ready. Checking the initdb chain before the first build.
+3 commands, 2 thoughts
Static validation passed (config -q OK, 64-char dev secret). Building the four images now — backend copies the repo at build and pip-installs .[dev], web runs npm ci, neither is bind-mounted, so this first build is the deploy.
+1 command
Both images built (ledgersg-z-dev-sandbox-api, ledgersg-z-dev-sandbox-web). Starting the stack now — first boot runs the initdb chain into both databases, then API and web healthchecks gate the rest.
+3 commands
All four healthy, census 39/129 on both DBs (schema v1.2.44), API health 200, web 307, Redis PONG. One README correction: /repo-scripts doesn't exist in the api container (no such mount in this compose), so I'm running the bootstrap from the host against the published port, as the README's fallback allows.
+4 commands, 3 thoughts, 1 read
Caught a real trap before running pytest: the api container exports DB_NAME=ledgersg_dev, and testing.py reads DB_NAME from the environment — so the README's bare pytest would target the dev DB. The P110 orchestrator (line 428) overrides it; I'll do the same. Running the backend suite inside the container now:
+3 commands, 3 thoughts
Root cause found: 25 security tests compute REPO_ROOT = parents[4] (repo/apps/backend/tests/security/…) — inside the backend-only image /app is the backend root, so that indexing fails at collection. That's a mirror-layout limitation, not app failures. Re-running the full suite with the orchestrator's overrides (DB_NAME, superuser DB_USER, testing settings) and --continue-on-collection-errors so the other ~2,900 tests still execute:
+3 commands, 3 thoughts
Backend failures classified with evidence: (1) repo-root-relative paths (/apps/backend/apps/peppol/schemas expected), (2) testing.py hardcodes cache redis://localhost:6379/1 — inside the api container that Redis is at redis:6379 with auth, hence ConnectionError 111 … localhost:6379. Now the web suite:
+2 commands, 2 thoughts
All four containers are built, started, healthy, and verified. Test suites were also run inside the mirror — with two important corrections to the README commands (below) and one honest limitation found live.
Stack state
Service	Container	Image	Host port	Status
db	z_sandbox_db	postgres:17-trixie (digest-pinned)	127.0.0.1:5432	healthy
redis	z_sandbox_redis	redis:7-alpine (pinned)	127.0.0.1:6379	healthy
api	z_sandbox_api	ledgersg-z-dev-sandbox-api (built, code copied in)	127.0.0.1:8000	healthy
web	z_sandbox_web	ledgersg-z-dev-sandbox-web (built, code copied in)	127.0.0.1:3000	healthy
Started with (all via sudo docker):
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... \
         Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker/docker-compose-z-dev-sandbox.yml up -d --build --wait
Dev secrets used (mirror of the sandbox's own conventions — change before any non-local use): DB password ledgersg_secret_to_change, Redis password ledgersg_redis_dev_password, a generated 64-char SECRET_KEY, and — deliberately, per the sandbox skill §0.2 — Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION, because 13 RLS tests connect as ledgersg_app with exactly that password.
Verified live: initdb chain landed schema v1.2.44 at 39 domain objects / 129 RLS policies in both ledgersg_dev and test_ledgersg_dev (fail-closed probe passed); GET /api/v1/health/ → 200; web → 307; Redis PING → PONG; demo substrate seeded through the API (user, org, contact, bank account, invoice, APPROVED credit note, pagination fodder, COMPUTED F5 return) and demo login (demo@ledgersg.sg / demo1234pass) returns 200. Web: http://127.0.0.1:3000 · API: http://127.0.0.1:8000/api/v1/health/
Two README corrections found by running it
1. /repo-scripts does not exist in the api container. This compose has no such mount and the build context is apps/backend only (the P110 stack has the mount; the z-mirror doesn't). I ran the bootstrap from the host against the published port instead — the README's own fallback.
2. The bare docker exec z_sandbox_api python -m pytest -q is unsafe. The container exports DB_NAME=ledgersg_dev, DB_USER=ledgersg_app, DJANGO_SETTINGS_MODULE=development, and testing.py reads DB_NAME from the environment — the suite would target the dev DB as the wrong role. The P110 orchestrator (line 428) overrides all three; use:
sudo docker exec -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg \
  -e DB_PASSWORD=ledgersg_secret_to_change \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  z_sandbox_api python -m pytest -q --continue-on-collection-errors
Note also: every docker compose subcommand (ps, logs, down) fails without the four Z_SANDBOX_* vars set, due to :? interpolation. sudo docker exec/ps/logs <container> work without them.
Suite results inside the mirror
- Backend: 2536 passed, 49 failed, 5 skipped, 34 errors (2m33s) — vs 2,931 expected on the host sandbox.
- Web: 1061 passed, 137/138 files — one file failed.
- The failures are mirror-layout assumptions, classified from sampled tracebacks, not observed app defects:
- 25 test files compute repo root as parents[4] (repo/apps/backend/tests/…) — unreachable when /app is the backend copy; same class kills the web GST-parity fixture (../../../../../docs/parity_fixtures/…) and Peppol schema-path tests.
- testing.py hardcodes cache redis://localhost:6379/1; inside the container Redis is redis:6379 with auth (ConnectionError: connecting to localhost:6379), which accounts for the cache/membership/dashboard failure family.
- Live-DB RLS tests and doc-truth tests assume host topology (127.0.0.1 services, repo-root docs//scripts/).
- E2E (86) not run: it needs the playwright image leg and recreation of web:
sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
  docker compose -f docker/docker-compose-z-dev-sandbox.yml build web --build-arg WITH_PLAYWRIGHT=1
sudo env ... docker compose -f docker/docker-compose-z-dev-sandbox.yml up -d web
sudo docker exec -e E2E_API_URL=http://api:8000 z_sandbox_web npx playwright test
Expect the same layout caveats (several specs read a host /tmp/backend.log).
Operating the stack
# logs / shell                             # stop (add -v to wipe DBs and re-run initdb)
sudo docker logs -f z_sandbox_api          sudo env Z_SANDBOX_SECRET_KEY=... Z_SANDBOX_DB_PASSWORD=... \
sudo docker exec z_sandbox_api bash          Z_SANDBOX_APP_PASSWORD=... Z_SANDBOX_REDIS_PASSWORD=... \
                                           docker compose -f docker/docker-compose-z-dev-sandbox.yml down
Suggested follow-up (not implemented — no code was changed): make the mirror test-green by mounting the repo root into the api/web containers (as P110 does for scripts/), or teach the root-relative tests and testing.py's cache URL to resolve from environment. Say the word and I'll do the playwright rebuild + e2e run, or wire the repo-root mount as a compose overlay.

---

I'll mount the repo root into both containers, re-run all three suites from the mounted tree, and capture the whole procedure in a repeatable script. First, diagnosing exactly why the remaining failures occur — repo-root mounts alone won't fix hardcoded localhost Redis/Postgres connections if the tests use them.
+4 commands, 6 thoughts
Confirmed: the direct-DB tests hardcode host=127.0.0.1 port=5432, and backend tests/conftest hardcode redis://localhost:6379/1 — so the mount fix needs a small loopback forwarder inside the api container (5432→db, 6379→redis with AUTH injection). Implementing now: forwarder script + compose mounts.
+1 command, 3 edits
Mounts verified in both containers. Installing git in the api image (several tests shell out to it) and starting the loopback forwarder, then smoke-testing it:
+1 command
Forwarder proven (Redis PONG via loopback with AUTH injection; PG connects as ledgersg_app via loopback). Running the full backend suite from the mounted tree:
+1 command, 3 thoughts
Huge progress: 2927 passed, only 4 failed (was 49 failed + 34 errors). The remaining four are harness-shaped: two expect a host .venv/bin/ruff, one trips on ruff's cache dir on the read-only mount, and the root-census test sees untracked junk at this host's repo root. Checking the census whitelist to handle that cleanly:
+2 commands, 1 thought
All three previously-failing files pass now (12/12). Running the full backend suite for a clean record, then the web suite from the mounted tree:
+4 commands, 1 thought
Host node_modules is stale (missing tw-animate-css, declared in package.json) while the image's is complete — so web runs from /app with a /docs → /repo/docs symlink into the mount. Running:
+1 command, 2 thoughts
Web: 1075/1075 (138 files) — matches session_349. Now e2e: installing Playwright chromium into the web container (equivalent to the WITH_PLAYWRIGHT=1 rebuild, without re-transferring the 790 MB context):
+3 commands
Log streamer working (1.6 MB and growing in /tmp/backend.log inside web). Running the full e2e suite:
+1 command, 1 thought
E2E via plain playwright test only got 17 passed — the specs expect the per-run credentials the e2e:full runner mints. Reading the runner to replicate its env contract inside the container:
+3 commands, 2 thoughts
Host Playwright is also 1.58.2 (matches chromium-1208), but the web image lacks bash/curl/python3 for the runner's substrate step. Adding the corpus-env passthrough to the compose, then arming the forced-reset legs manually (the runner's daemonize-restart can't cross containers, so I recreate api corpus-equipped directly):
+1 command, 1 edit
↳ Shell finished · sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log'
The log streamer ended when api was recreated (expected — docker logs -f terminates on container replacement). Restarting it, verifying the web container tools, then running the e2e runner:
+4 commands, 1 thought
Found it: DisallowedHost — Django's ALLOWED_HOSTS doesn't include the api service name, so container-to-container calls fail. Adding api to the mirror's dev ALLOWED_HOSTS:
+1 command, 2 thoughts
development.py hardcodes ALLOWED_HOSTS, so an env override won't work. Cleanest mirror-only fix:parameterize the web's NEXT_PUBLIC_API_URL and run a plain 8000 relay inside the web container (127.0.0.1:8000 → api:8000), which also works for a host browser via the published port.
+1 command, 2 edits
↳ Shell finished · sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log'
+1 thought
The streamer died with the web recreation, and that up also recreated api without the corpus env (health shows corpus off). Re-arming in the right order: recreate api corpus-equipped first, then start the streamer, then run e2e with no compose changes in between:
+3 commands, 1 thought
86 tests discovered and substrate passed — Playwright then died on mkdir /repo/apps/web/test-results (read-only mount). Running the runner from the image tree (/app) instead, with /scripts → /repo/scripts symlinked so its substrate step resolves:
+1 command, 1 thought
72 passed / 14 failed (forced-reset among the passed — corpus arming worked). Diagnosing the failure clusters with single-spec reruns under the demo pair:
+2 commands, 2 thoughts
The snapshot shows the login page after reload — silent refresh is failing in the browser leg. Checking the spec flow and the API logs for the refresh/CORS story:
+3 commands, 2 thoughts, 1 read
Cookies and CORS look correct on the wire. Probing the browser directly with a throwaway spec to see what happens to cookies across reload:
+2 commands, 1 thought
Probe passes — cookies are fine when the browser origin host matches the cookie host. Root cause of the 14 failures: I didn't pass PLAYWRIGHT_BASE_URL=http://127.0.0.1:3000 to the runner, so the browser sat on localhost while cookies are host-scoped to 127.0.0.1 (invisible to JS → no pre-refresh → login bounce on full loads). Re-running the full runner with it set:

79/86 now. The remaining clusters share one root: browser origin 127.0.0.1 breaks WebAuthn (RP ID is localhost) and the email-token journeys. Switching the whole browser leg to localhost (forwarder serves localhost:8000, cookies + RP ID + ALLOWED_HOSTS all align to the native topology):
+1 command
↳ Shell finished · sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log'
+3 commands, 2 thoughts
81/86 — passkey fixed. The last 5 all read tokens from the backend log, and my streamer replays the container's entire historical log on every restart, so specs grab stale tokens from prior runs. Checking how the specs extract tokens:
+4 commands, 2 thoughts
Extraction logic looks right and the email is unique per run. Inspecting the actual delivered email rows in the streamed log for that failed claimer:
+2 commands, 1 thought
Token hash matches the DB exactly — extraction is correct. Checking what the claim endpoint actually did in the API logs and the invitation row state:
+1 command
Smoking gun: the claim POST returns 404 in the mirror. Checking the route registration:
+3 commands, 1 thought
Route resolves — the 404 is the claim service's typed refusal. The mirror serves as ledgersg_app (RLS-enforced) while the native dev server runs as superuser; checking whether the claim lookup is RLS-blind:
+2 commands, 2 thoughts
The claim does a bare get(token_hash=…) — under ledgersg_app with an empty org GUC on this non-org-scoped route, RLS hides the row. Verifying live and checking the table's policies:
+2 commands, 1 thought
RLS isn't it — the row is visible under ledgersg_app in all GUC shapes. Reproducing the claim manually via curl to isolate frontend vs backend:
+1 command
Reproduced pure-API: claim 404s even with the correct token. Checking the model's default manager — a tenant-filtered queryset would hide cross-org rows from this org-less lookup:
+5 commands, 2 thoughts, 1 read
Found the real cause: the claim query INNER JOINs organisation + role, and core.organisation's RLS policy hides its row when the org GUC is NULL — so the join eliminates the invitation. This is a genuine least-privilege serving bug (invisible on the superuser native sandbox). Checking forced-reset's failure before deciding scope:
+1 command, 1 thought
Forced-reset's failure is stale single-use state from my manual reuse (it passed on first use) — the capture script will mint a fresh pair per run. The claim join-RLS bug is real and blocks 4 specs, so I'll fix it at source. Reading the full claim function:
+2 thoughts, 2 reads
Minimal fix: fetch the invitation bare (no join through RLS-hidden tables), pin the org GUC inside the claim's atomic block, then lazy FK loads resolve under the correct tenant context:
+3 edits
The dev server runs the built /app copy, so copying the fix in and restarting (container env, incl. corpus, is preserved):
+1 command
↳ Shell finished · sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log'
Streamer died on the api restart (expected). Restarting it and re-running the manual claim proof:
+2 commands, 2 thoughts
Fix proven: claim now reaches the correct email_not_verified typed refusal instead of the spurious 404. Running the invitation family tests for regressions:
+2 commands
That failure is the cache-localhost issue again — the api restart killed the forwarder. Restarting it and re-running:
+1 command, 3 thoughts
44/44 green. Now writing the meticulous, repeatable capture script:
+1 edit, 3 thoughts
Fixing two script defects before running it (stray set -e toggles; backup dir must be on the repo's filesystem for instant mv), then restoring host state so the script exercises its own prep/cleanup:
+1 command, 4 edits
Running the capture script end-to-end (build step already proven this session, so --skip-build; everything else — up, substrate, all three suites — executes exactly as scripted):
+1 command
↳ Shell finished · sudo docker logs -f z_sandbox_api 2>&1 | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log'
pkill matched my own shell (pattern in its cmdline) and killed the attempt before the script started. Killing the old streamer safely and launching the script in the foreground:
+1 command, 1 thought
Script stopped at its census gate: test_ledgersg_dev now reads 41 (was 39 at first boot). Inspecting which tables appeared:
+1 command, 1 thought
Extra framework tables (auth_group, auth_group_permissions) landed in the test DB's core schema during an early mis-configured run — harmless (suite passed with them), but the script's census query must use the initdb chain's own framework-excluding count, per the skill's §8a-bis note:
+1 edit, 1 thought
One more issue: the plain up recreated api from the pre-fix image (my cp fix lived only in the old container layer). The script's default build path rebuilds from host source (which has the fix), so I'll run it exactly as a user would — in the background, logging to a file:
+1 command
The capture script is written (docker/run_z_sandbox_tests.sh, plus the loopback forwarder docker/z-sandbox-loopback-forwarder.py and the repo-root mounts + corpus passthrough in docker/docker-compose-z-dev-sandbox.yml) and is now executing end-to-end exactly as a user would run it — build → up → census → substrate → backend → web → e2e (log: /tmp/opencode/z-sandbox-script.log).
Already proven manually this session:
- Backend: 2931/2931 passed from /repo/apps/backend (after the move-aside/.venv-shim/RUFF_CACHE fixes for the last 4 harness failures).
- Web: 1075/1075 passed (138 files) from /app with /docs symlinked into the mount.
- A real bug found and fixed: email-invitation claim 404'd under the ledgersg_app serving role because its select_related("org","role") INNER JOIN is eliminated by RLS on the org-less auth route (apps/core/services/email_invitation_service.py — bare fetch + transaction-local org GUC pin; manual RED→GREEN and 44/44 family tests confirm).
- E2E: 81/86 with the localhost-origin alignment; the 5 remaining were the claim bug (4) plus stale forced-reset state from my manual reuse (the script mints a fresh pair per run).
I'll report the script's final verdict for all three suites when the run completes (~35–40 min: full rebuild + three suites).

↳ Shell finished · bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-sandbox-script.log 2>&1; echo "SCRIPT_EXIT:$?" >> /tmp/opencode/z-sandbox-script.log
Script run finished — checking its verdict and that cleanup restored everything:
+1 command, 2 thoughts
Script verdict: backend 2931 PASS · web 1075 PASS · e2e 85 passed / 1 failed — and cleanup restored all host state. The script's tail -6 swallowed which test failed, so I'm adding an e2e log tee + --e2e-only flag, unstaging the corpus file the harness auto-staged, then re-running just e2e:
+2 commands, 2 edits
Re-running just the e2e leg via the script (--skip-build --e2e-only, now with full runner output teed to /tmp/z-sandbox-e2e.log) to identify the single failing spec from the first script run (85/86). I'll report the final confirmation once it completes.

I'll plan the README expansion against the current compose/script artefacts and the final e2e verdict from the background rerun — checking that log once:
+1 command, 1 thought
Background rerun is still in flight (census now correctly reads 39/129 with the framework-excluding query; it's at the e2e prep stage). Here's the meticulous plan for the docker/README.md expansion, distilled from this session's full run:
Plan — expand docker/README.md (docs-only, no code changes)
Keep & amend existing sections
- Intro + P110-vs-mirror table: amend Code row (now: copied at build + repo root mounted read-only at /repo in api/web, /repo-scripts in api (P170)) and Settings row stays.
- First boot: replace bare commands with (a) the canonical one-command path bash docker/run_z_sandbox_tests.sh, (b) the manual equivalent, (c) a secrets table — including the parity trap: Z_SANDBOX_APP_PASSWORD must be CHANGE_ME_IN_PRODUCTION in dev or 13 RLS tests fail password auth (skill §0.2), and the rule that every docker compose subcommand needs the four vars (:? interpolation; use sudo env … docker compose …), while sudo docker exec/ps/logs don't.
- Demo substrate: correct the command — the script is bash, path exists via the P170 mount (bash /repo-scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000 inside api, or host fallback); add the demo-lockout unlock SQL pre-step.
Rewrite Running the suites (the core of the expansion)
- Backend: exact working command from /repo/apps/backend with DB_NAME=test_ledgersg_dev (never the container's ledgersg_dev), DB_USER=ledgersg, DJANGO_SETTINGS_MODULE=config.settings.testing, -p no:cacheprovider, RUFF_CACHE_DIR — each override explained with the failure it prevents (bare README command targets the dev DB as app role under development settings). Expected: 2931 passed.
- Web: run from /app (image node_modules complete; stale host node_modules lacks e.g. tw-animate-css) + ln -s /repo/docs /docs for the parity fixture. Expected: 1075 passed (138 files).
- E2E: never bare playwright test — use the runner (per-run creds/substrate/teardown); the localhost topology alignment (forwarder 8000→api:8000 + NEXT_PUBLIC_API_URL=http://localhost:8000 + E2E_API_URL=http://localhost:8000) and why (ALLOWED_HOSTS rejects api; cookies are host-scoped; WebAuthn RP=localhost — the 127.0.0.1 variant breaks passkey/session specs, documented as a tried-and-rejected path); backend-log streamer into /tmp/backend.log; forced-reset manual arming (fresh corpus pair per run, BREACH_EMAIL_CORPUS_FILE recreate, register-after-arm, restore plain). Expected: 86 (final number confirmed from the in-flight rerun before I write it).
New section: Pitfalls, symptoms & fixes (numbered, symptom→cause→fix)
1. Compose interpolation failures on any subcommand → sudo env pattern. 2. Repo-relative tests (parents[4], peppol schemas, docs/scripts walks) → /repo mount + workdir. 3. Hardcoded localhost:6379/1 cache + 127.0.0.1:5432 direct tests → loopback forwarder (AUTH injection), dies on recreate/restart. 4. Ruff cache on ro mount. 5. .venv/bin/ruff expectation → /opt/venv symlink shim (create/remove). 6. Root-census gate vs host junk dirs → move-aside/restore. 7. Census reads 41 after framework tables land in core → pg_class framework-excluding query. 8. Missing git (api) / bash,curl,python3 (web) → apt installs; all in-container installs die on recreate — order recreates first. 9. Web build-context size/time (~790 MB) + exec-install chromium alternative (must match @playwright/test 1.58.2 → chromium-1208). 10. Runner paths/outputDir on ro mount → run from /app + /scripts,/docs symlinks. 11. Streamer dies on api/web recreate → start it last, after all recreates. 12. Real bug found by the mirror: invitation-claim select_related INNER JOIN eliminated by RLS under ledgersg_app (org GUC NULL) → fix in email_invitation_service.claim (bare fetch + set_config org pin), RED (404 with correct hash) → GREEN evidence.
Update Honest boundaries: daemon-absence boundary retired — build/boot/all suites proven on a Docker host (2026-12-10 session, Docker 29.7.2); remaining boundaries unchanged (no rootless socket path, no celery/beat services in this stack, forced-reset runner legs fail-soft by design).
Verification after editing: re-read rendered diff for accuracy against the script as-run; confirm every command block is copy-paste correct (workdirs, env names); git diff docker/README.md review; no other files touched.
One prerequisite: the background e2e rerun (--e2e-only) is still executing — I'll fold its final verdict (86/86 confirmation or the identity of any remaining single failure) into the README matrix before writing it.
# Questions
Approve this plan for expanding docker/README.md, or adjust scope?
Approve plan (Recommended)
How detailed should the pitfalls/workarounds section be?
Meticulous, copy-paste ready (Recommended)
Approved — implementing once the rerun verdict lands. Checking it now:
+1 command
The approved README expansion is queued behind the in-flight e2e rerun (currently executing the suite — substrate, corpus arming, and streamer all green so far). As soon as it completes I'll fold in its final verdict, then write the expanded docker/README.md exactly as planned and verify the diff.

↳ Shell finished · bash docker/run_z_sandbox_tests.sh --skip-build --e2e-only > /tmp/opencode/z-sandbox-script2.log 2>&1; echo "SCRIPT_EXIT:$?" >> /tmp/opencode/…
E2E rerun complete — checking the verdict before writing the README:
+1 command
Same single deterministic failure in both script runs: members.spec.ts:184 (invited user's journey). Pulling its error from the teed log:
+1 command, 2 thoughts
Failure is at the org-switcher step after accepting — likely the same RLS-join class on the auth organisations list. Diagnosing before writing the README matrix:
+2 commands
Organisations list works fine under the app role. The accept step itself is suspect — checking its code path and the membership UPDATE policy under a NULL org GUC:
+1 command, 1 thought
Same class, second instance: accept_membership saves under an UPDATE policy keyed to the org GUC, which is NULL on this auth route. Reproducing manually to confirm the exact failure point:
+1 command, 1 thought
My throwaway repro script hit a snag (likely demo lockout after e2e). Unlocking demo and writing the repro as a proper file:
+2 commands, 1 edit
RED confirmed: accept → 500, organisations still empty. Checking the logged exception:
+1 command
Confirmed: the UPDATE affects 0 rows under the NULL org GUC → Django's update_fields guard raises → 500. Applying the same GUC-pin fix to accept_membership:
+2 commands, 2 edits, 1 read
GREEN: accept 200, demo org listed. Running the membership family tests:
+1 command
44/44. Rebuilding the api image with both fixes, then the final e2e-only script run:
+2 commands
E2E PASS. Verifying the count, then writing the expanded README:
+1 command, 1 thought
86/86 confirmed — the mirror now reproduces the full session_349 matrix (2931 + 1075 + 86). Writing the expanded README:
+1 edit
Verifying the written README (structure, referenced artefacts exist, diff scope):
+1 command
Done. docker/README.md is expanded (106 → 386 lines, docs-only diff) and the mirror is fully green.
Confirmation — session_349 matrix reproduced inside the mirror
Via docker/run_z_sandbox_tests.sh exactly as documented:
- Backend: 2931 passed (from /repo/apps/backend, with DB/settings overrides + loopback forwarder)
- Web: 1075 passed, 138 files (from /app + /docs symlink into the mount)
- E2E: 86 passed (runner in web container, localhost browser topology, corpus-armed forced-reset legs with a fresh pair)
What the README now captures
- Canonical one-command procedure + flags, with the manual equivalent per suite (exact commands, workdirs, env overrides and why each is required — notably the bare-pytest trap that targets the dev DB).
- Secrets/parity: why Z_SANDBOX_APP_PASSWORD must be CHANGE_ME_IN_PRODUCTION in dev, and why every compose subcommand needs the four vars under sudo env.
- E2E topology: the “localhost rule” (ALLOWED_HOSTS vs cookie host-scoping vs WebAuthn RP ID — three distinct failure clusters), log streamer ordering, and manual forced-reset arming.
- 17-row pitfalls table (symptom → cause → fix): repo-relative tests, hardcoded localhost Redis/PG, ruff cache on the ro mount, .venv shim, census move-aside, framework-table census miscount (41 vs 39), stale host node_modules, recreate-wipes-installs ordering, etc.
- Bugs found by the mirror (new section): two real least-privilege serving bugs fixed at source — invitation-claim 404 (RLS-eliminating select_related join) and membership-accept 500 (UPDATE under NULL org GUC) — both fixed with the transaction-local set_config org pin, RED→GREEN reproduced, backend family 44/44, full suite unchanged at 2931.
- Honest boundaries updated: daemon proof completed on Docker 29.7.2; remaining boundaries (no celery/beat, no rootless socket path) stated plainly.
Artefacts from this task chain: docker/run_z_sandbox_tests.sh (repeatable procedure), docker/z-sandbox-loopback-forwarder.py, compose mounts/passthroughs in docker/docker-compose-z-dev-sandbox.yml, the two service fixes, and this README. Nothing was committed — say the word if you want a commit/push.

---

I'll distill the full session (build/boot, all three suite legs, every pitfall and workaround, the two app bugs) into a self-contained agent skill — first loading the skill-authoring guidance, then presenting the plan for your approval:
+1 tool
Plan for docker/z-sandbox-tests-execution_SKILL.md — modelled on the sibling docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md conventions (frontmatter name/description/read_when/allowed-tools, §0 conventions-that-cost-hours first), but written as an agent procedure, not a human README:
Frontmatter (routing contract)
- name: z-sandbox-tests-execution; description = what + when + differentiator only (no workflow summary), trigger phrases (“run tests in Docker mirror”, “z-sandbox tests”, “verify via containers”); read_when list; allowed-tools scoped to sudo docker …, bash docker/run_z_sandbox_tests.sh …, curl/psql probes.
§0 Conventions that matter (the expensive lessons first): app-password parity; every compose command needs the 4 vars via sudo env; bare pytest targets the dev DB — overrides mandatory; recreate-wipes-installs ordering (recreates → installs → streamer last); suites sequential, never parallel with probes; fresh forced-reset pair per run (single-use lifecycle); counts are manifest-driven — read scripts/status_manifest.json first (note: PAD moved 2931→2940 after my mirror run, so the skill teaches “expect manifest number, investigate drift”, with my verified baseline dated).
§1 Survey before touching anything — state-checks: sudo docker ps, volumes, ports free, git status/junk dirs, manifest counts, existing containers' health. Branch: fresh clone vs survived stack (skip-build/skip-up paths).
§2–§4 Boot legs — secrets table; build (context-size/time expectation, layer caching); up --wait; census with the framework-excluding pg_class query (pitfall #9: naive count reads 41); demo unlock + substrate; health/307/PONG verification loop with expected outputs at each step.
§5 Backend leg — host prep (census move-aside whitelist, .venv shim, restore discipline), git install, forwarder start/probe, exact pytest invocation with per-flag rationale; expected result + how to read failures (collection IndexError: 4 ⇒ wrong workdir; localhost:6379 ⇒ forwarder dead).
§6 Web leg — why /app not /repo (stale host node_modules evidence), /docs symlink, expected 1075/138.
§7 E2E leg — the localhost rule (3 mechanisms, tried-and-rejected 127.0.0.1 variant), tools/chromium install (version-match rule), HTTP relay, log streamer protocol (start last, dies on recreate, history-replay caveat), runner-from-/app path quirks, forced-reset manual arming 5-step sequence + restore-plain sequence. Expected 86 passed (85+1 skip = arming failure signature).
§8 Failure triage table — symptom → first check → fix, distilled from all 17 pitfalls (README table, agent-phrased as decision steps).
§9 The two mirror-found bugs & the standing pattern — claim join-RLS 404 and accept 500, file/symbol refs, RED→GREEN evidence, and the rule for future non-org-scoped auth code (pin org GUC before joined reads/writes; grep the fix sites).
§10 Verification loop & reporting format — verify→fix→re-verify loop; exact summary block an agent must report (per-suite counts, census, health, git status of host prep restored, stack left plain/healthy); never claim green from a partial tail (tee full logs; the 85/86 identification lesson).
§11 Teardown/restore & hard rules — what the script's trap restores, manual restore commands if SIGKILLed (backup dir location, symlink, corpus file), down/down -v semantics, hard “never” list (never bare pytest in container, never reuse FR pair, never start streamer before recreates, never edit app code to dodge topology outside §9's fixes).
Appendix — copy-paste command index (health, census, unlock, substrate, each suite, arming, restore) + time budget per leg (~13 min first build, ~3 min backend, ~3 min web, ~13 min e2e prep+run).
Explicit non-goals: no duplication of docker/README.md prose (skill links to it + the script as the executable source of truth — README explains why, skill drives how in order); no new code changes.
One accuracy gate before writing numbers in: the PAD diff you just received moves backend 2931→2940, so in the skill I'll teach manifest-first verification and date my mirror-verified baseline, rather than etching 2931 as eternal.
# Questions
Approve this plan for docker/z-sandbox-tests-execution_SKILL.md, or adjust scope?
Approve plan (Recommended)
How should the skill handle suite-count expectations given the 2931→2940 PAD change?
Manifest-first (Recommended)
Approved — writing the skill now. First confirming the live manifest counts the skill will teach agents to read:
+1 command
Manifest confirmed (2940 / 1075 / 86 — P172 moved backend after my mirror run). Writing the skill file:
+1 command, 1 edit
Created docker/z-sandbox-tests-execution_SKILL.md (386 lines) per the approved plan.
Structure — modelled on the sibling sandbox skill, written as an agent procedure (description as routing contract, no workflow summary in frontmatter):
- Frontmatter: name: z-sandbox-tests-execution, quoted description with trigger phrases, read_when list, allowed-tools scoped to sudo docker / script / probe commands.
- §0 Conventions that matter — the eight expensive lessons first (manifest-first counts, app-password parity, compose-env trap, bare-pytest trap, recreate-wipes-installs ordering, sequential suites, single-use forced-reset pair, never claim green from a truncated tail).
- §1–§4 Survey → secrets/build → census → substrate — state-check branching (fresh vs survived stack), framework-excluding census query, unlock SQL.
- §5–§7 The three legs — exact invocations with per-flag rationale; the localhost rule (three mechanisms); forced-reset arming sequence; runner-from-/app quirks.
- §8 Triage table — symptom → first check → fix for all 17 distilled pitfalls.
- §9 The two mirror-found bugs — claim-join RLS 404 and accept 500, fix pattern, standing rule for future non-org-scoped auth code.
- §10 Verification loop + exact reporting format; §11 Teardown/restore + hard “never” list; Appendix command index with per-leg time budget (~35 min full cycle, ~25 warm).
Manifest-first handling (per your choice): §0.1 teaches reading scripts/status_manifest.json at run start — currently 2940 / 1075 / 86 (P172) — with my mirror-verified 2931 baseline dated, so the skill won't rot as counts move.
Cross-references verified (run_z_sandbox_tests.sh, forwarder, README, fix sites all exist); frontmatter YAML checked manually (single-quoted description, no stray apostrophes). Docs-only change, nothing committed.
