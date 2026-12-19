Done — pruned, wiped, rebuilt, ALL GREEN first pass at P262 (no in-step defects this cycle).
- Prune: pre-run system prune (39.57MB — prior post-prune had cleared the set) + post-run prune 1.16GB — closing at 91% / 14G free. Other projects' volumes untouched.
- Refresh: volumes wiped → fresh initdb at schema v1.2.87 (version + census HOLD at 48/157 from the prior load; the schema file's bytes moved in P255–P262 — P258 composite-FK swap, P259/P260 fence relocations — so the runner's ledger stamp re-armed to the new live hash 3fb33ee8…), images rebuilt from HEAD 82f5c378.
- FULL run: backend 4489 passed (670s) · web 1343 passed (165 files) · e2e 86 passed (8.4m) — ALL SELECTED SUITES GREEN. The P254 runner arming (p244 psql shim + ledger stamp) carried clean. Post-load: census 48/157 both DBs, stamp 1.2.87|manual|3fb33ee8…, demo login OK.
- External phase re-verified live: seven knobs (BUILD_SHA=82f5c378, fresh health token), CORS attacker-refused/allowed-exact, rpId, CSP, browser login → /dashboard/ + full reload stays, zero errors.
- Docs updated to P262 reality: docker/README.md, z-sandbox-tests-execution_SKILL.md, env_settings_explained.md, readme_cloudflare_tunnel_config.md, z_sandbox_last_refresh_summary.md + runner EXPECTED-label fix (P257 → P262) — 6 files modified-unstaged, no commit/push made. Parity/corpus pin gates re-run post-edit: 15/15 green.

---

Objective
- Keep the z-dev-sandbox Docker mirror (docker/docker-compose-z-dev-sandbox.yml) current with the codebase: prune disk, wipe volumes, rebuild images, run the full test matrix in-mirror, re-apply/re-verify the external Cloudflare Tunnel configuration, and update the docker docs to execution reality.
- Publish externally via https://ledgersg.jesspete.shop/ → web :3000 and https://ledgersg-api.jesspete.shop/ → api :8000, sanity-checking the demo login.
Requirements
- Each refresh: review docs/z-dev-sandbox_containers_start_log_8.md for history/context, read the latest session log (docs/session_499.md, then docs/session_515.md, then docs/session_531.md), include docker prune/purge, volume-wipe the z-sandbox containers, rebuild, then run the tests.
- Demo account used for verification: demo@ledgersg.sg / demo1234pass (Ledger Demo Pte Ltd | Owner, role-based admin; no seeded non-admin account).
Decisions
- Schema drift/census moves → wipe volumes (down -v) + fresh initdb, never in-place patching; probe rung objects/stamp, not just counts.
- P242: re-pinned the runner's census gate 42/141 → 45/150 in-step (it was stale; initdb chain already expected 45/150).
- P254 run 1 failures fixed at source: six mypy errors (auth_service cast("Token", …) ×2, mfa_service exclude_pk: uuid.UUID, production.py E100 _rows narrowing, coverage_service str(value) + is_configured() property-call runtime bug).
- P254 runner arming added permanently: p244 psql shim onto hardcoded /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql, and generic ledger-stamp arming (current schema header version's fresh-boot row → applied_by='manual', checksum = live file sha256, both DBs).
- Launches run detached via setsid (the 600s shell timeout SIGTERM'd the first P242 foreground attempt mid-web-export; relaunch on warm cache succeeded).
Work State
Completed
- P242 refresh (2026-12-18): system prune 1.983GB pre-run + 3.456GB post-run; volumes wiped → fresh initdb schema v1.2.81, census 45/150; images from HEAD b6a59f9e; FULL run green first pass: backend 4292 (663s) / web 1316 (161 files) / e2e 86 (7.8m). External seven knobs verified (CORS, health+build_sha, rpId, CSP, browser login + reload-survives).
- P254 refresh (2026-12-19): prune 39.57MB pre + 2.31GB post; volumes wiped → fresh initdb v1.2.87, census 48/157; images from HEAD 18d84a70. Run 1: backend 4426/5-failed (web+e2e green) — six mypy errors + p244 psql-path + ledger-stamp defects fixed in-step (see Decisions); final FULL run ALL GREEN: backend 4431 (685s) / web 1343 (165 files) / e2e 86 (7.6m). External phase re-verified.
- P262 refresh (2026-12-19): prune 39.57MB pre + 1.16GB post; volumes wiped → fresh initdb v1.2.87 (version/census HOLD 48/157; schema file bytes changed — P258 composite-FK swap, P259/P260 fence relocations — stamp re-armed to sha256 3fb33ee8…); images from HEAD 82f5c378. FULL run green FIRST PASS, no in-step defects: backend 4489 (670s) / web 1343 (165 files) / e2e 86 (8.4m). External phase re-verified (BUILD_SHA=82f5c378).
- Each cycle: parity/corpus pin gates (test_z_sandbox_count_parity_p178.py, test_corpus_pins_p234.py, test_corpus_pins_p235.py) re-run post-doc-edits — 15/15 green every time; trap-restore verified clean (.venv shim removed, census move-aside restored).
- Docs updated each cycle: docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md, plus runner fixes.
Active
- (none)
Blocked
- (none)
Next Move
1. (none) — all requested work complete; await user direction. Uncommitted (P262 refresh): docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs) + docker/run_z_sandbox_tests.sh (EXPECTED label P257 → P262) modified-unstaged; no commit/push made by assistant. (The P254 set was committed by owner/upstream and validated at P255.)
2. Optional follow-ups awaiting user decision: commit the P262 changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings before any real data (demo password is in repo docs and internet-reachable).
Relevant Files
- docker/run_z_sandbox_tests.sh: canonical one-command procedure; expect-lines 4489/1343/86, census gate 48/157, p244 psql shim + ledger-stamp arming; launch detached (setsid) to avoid the 600s shell timeout.
- docker/README.md: mirror doc — canonical procedure, provenance block (updated through P262), pitfalls, external tunnel section, seven knobs.
- docker/z_sandbox_last_refresh_summary.md: prior-session summary, updated through P262 (Completed/Next Move/Census/Current-containers lines are the live state).
- docker/z-sandbox-tests-execution_SKILL.md: agent procedure incl. executed-refresh paragraphs (P262 prepended) and report-shape census line 48/157.
- docker/env_settings_explained.md: env-var reference + execution addenda (P262 appended last).
- docker/readme_cloudflare_tunnel_config.md: tunnel topology + P193 checklist + execution addenda (P262 appended last).
- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots database_schema.sql on empty volumes only.
- scripts/status_manifest.json: live expected counts (backend 4489, web_unit 1343, e2e 86, badge 5918, wave P262, session_log session_530 at last read).
- apps/backend/database_schema.sql: schema v1.2.87; live sha256 3fb33ee81af52ce43fbd2ee26bbae2a2a0f79018c284d1ff54e4780a7e6334c3 at P262 (recompute per refresh — the stamp derives from it).
- apps/backend/apps/peppol/services/coverage_service.py: P254 runtime fix site (is_configured is a @property — never call it).
- apps/backend/apps/core/services/auth_service.py: cast("Token", …) decode pattern (lines 503/991 house precedent).
- docs/session_531.md: last session log read (P262 wave); docs/session_515.md (P254), docs/session_499.md (P242) are prior-cycle context.
Important Context
- Current containers: healthy in external configuration (P262-built images at 82f5c378, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs: WEBAUTHN_RP_ID/ORIGIN=ledgersg.jesspete.shop, CORS_ORIGINS=https://ledgersg.jesspete.shop, TRUSTED_PROXIES=127.0.0.1, SESSION_HINT_DOMAIN=jesspete.shop, fresh random HEALTH_DETAIL_TOKEN in /tmp/opencode/z-health-token-p262.txt, BUILD_SHA=HEAD). Volumes FRESH at v1.2.87, census 48/157 both DBs, ledger stamp 1.2.87|manual|3fb33ee8…, demo substrate complete.
- Credentials: demo@ledgersg.sg / demo1234pass verified live every cycle (browser login → /dashboard/, full reload stays, zero errors; /auth/me/ = "Demo User", email_verified true). Standing caveat: password is in repo docs and internet-reachable — rotate/gate before real data.
- Dev secrets for compose: Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef, Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change, Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION, Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password; all Docker via sudo docker, compose via sudo env … docker compose ….
- Census: pg_class framework-excluding query = 48 objects / 157 policies at v1.2.87 (holds since v1.2.86 session_revoke; P255–P262 moved file bytes only). Initdb 02-test-db.sh expects 48/157 fail-closed.
- Host-disk doctrine: builds refill ~3GB/cycle; disk closed every cycle at 91% (14G free) after pre+post docker system prune -f; prune whenever free space < ~12G, before debugging write-path 500s.
- Runner doctrines in force: PIPESTATUS one-expansion snapshot (pipe_rcs=("${PIPESTATUS[@]}")); forwarder bounded listen-wait; census move-aside covers named owner root files; -e || -L trap restore for relative symlinks; substrate skip when demo login + documents exist; FR pair retries + warm-up smoke.
- p244 gates: hardcode /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql and connect via 127.0.0.1 (forwarder); a3 reads the apply-path stamp from ledgersg_dev — both armed by the runner backend-leg prep; a fresh initdb alone fails a3 (fresh-boot seed + apply scripts' ON CONFLICT DO NOTHING).
- Suite-count expectations are manifest-driven — read scripts/status_manifest.json at run time; parity gate pins runner expect-lines + README "Expected suite totals" row, corpus pins check summary wave/session pointer + SKILL target label/figures.
- Evidence logs per run: docker/logs/<stamp>/{backend-pytest,web-vitest,e2e-full}.log; runner console tails are truncated — triage from evidence logs.
