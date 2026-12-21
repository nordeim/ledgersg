Starting P284 refresh: checking the new session log, manifest, schema, and current mirror state before prune/wipe/rebuild.
−1 command, 2 reads
→Explored: 2 reads
$ git rev-parse HEAD; git log --oneline -8; git status --porcelain | head -30; head -5 apps/backend/database_schema.sql; grep -m1 "Version:" apps/backend/database_schema.sql; sha256sum apps/backend/database_schema.sql; df -h / /Home1 2>/dev/null; sudo docker ps -a --filt…
(39 earlier lines)
24:#   4. Runs the web suite (1381) from the image tree (/app — its
39:# EXPECTED (P284 matrix — the session_574 form at the manifest counts):
40:#   backend pytest 4807 passed · vitest 1381 passed · e2e 86 passed
177:log "census (expect 48 objects / 157 policies in BOTH databases)"
338:  log "backend suite — pytest from /repo/apps/backend (expect 4807 passed)"
361:  log "web suite — vitest from /app (expect 1381 passed)"
P284 confirmed: HEAD 68cd9402, schema v1.2.96 (7 rungs above mirror's v1.2.89), manifest 4807/1381/86, census holds 48/157, P273 changes already committed upstream, disk 91%/13G free. Pruning and wiping volumes now:
−2 commands
$ sudo docker system prune -f
Total reclaimed space: 0B
$ sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compose -f docker/d…
(18 earlier lines)
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removing 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed 
 Network ledgersg-z-dev-sandbox_default Removed 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed 
Filesystem      Size  Used Avail Use% Mounted on
/dev/sdb4       147G  126G   14G  91% /Home1
Volumes wiped. Launching the canonical full run detached (build → fresh initdb v1.2.96 → all three suites):
−3 commands
$ setsid bash -c 'bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p284.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p284.log' < /dev/null > /dev/null 2>&1 & echo "DETACHED_PID=$!"; sleep 5; ps aux | grep run_z_sandbox | grep -v grep | head -2; tail -5 …
(2 earlier lines)
pete     1068861  0.0  0.0  35192  3360 ?        S    17:44   0:00 bash docker/run_z_sandbox_tests.sh

#7 [api 1/5] FROM docker.io/library/postgres:17-trixie@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9
#7 DONE 0.0s

#8 [api internal] load build context
$ grep -n "Latest mirror-verified\|upstream brief" docker/z-sandbox-tests-execution_SKILL.md | head; grep -n "latest refresh" docker/README.md | head -3; grep -n "Expected suite totals" docker/README.md; tail -3 docker/env_settings_explained.md; tail -3 docker/readme_clo…
(13 earlier lines)
 wave; the mirror rebuild itself stays the owner's, not yet performed): the archive's COMPLETENESS (docs/REMEDIATION_PLAN_2026-12-21_P284.md — the re-audit's find): the FK census of gst."return" showed FIVE incoming FKs but the P283 archive serialized THREE children — gst.reminder_delivery.return_id (ON DELETE CASCADE at the DB, the P186 delivery-outbox family) was silently cascaded by the purge's raw DELETE, unarchived. (Wave A) the reminder rows ride the archive (the milestone, the recipient, the claim-lease pair, the sent stamp; the purge's children-first order becomes EXHAUSTIVE); (Wave B) the FK census drift-gate (every FK into the statutory record is ARCHIVED, RESTRICT, or the self-FK lineage — a future FK addition fails the census until handled); (Wave C) the stale-archive recovery note. The reminder family stays operational (the deliberate P278 scope). Backend **4802 → 4807** (+5); web holds **1381**; e2e holds 86; schema HOLDS **v1.2.96** (no rung); the census HOLDS 48/157; the badge **6269 → 6274**. The runner expect-lines read 4807/1381/86.
$ git log --oneline 2e803f7e..HEAD | head -30; git diff --stat 2e803f7e..HEAD -- apps/backend/database_schema.sql | tail -2
(24 earlier lines)
7e74a9ec P274 (session 554): the eight independent audits' convergence wave — backend 4637 → 4683, vitest 1361 → 1366, schema v1.2.89 → v1.2.90, badge 6135
03c0aa8c add independent audit reports
b6a1f3e8 add independent audit reports
103ac8bf add independent audit reports
7b064512 z-sandbox mirror deploy and run tests
 apps/backend/database_schema.sql | 651 +++++++++++++++++++++++++++++++++++++--
 1 file changed, 618 insertions(+), 33 deletions(-)
Run survey done (rungs v1.2.90–v1.2.96 across P274–P282, schema +618/−33). Polling the run:
+2 commands
Fresh initdb passed the census gate (48/157). Backend suite running:
+1 command
Backend finished with 2 failed (one is the mypy-slice gate); web 1381 passed. Waiting for e2e, then diagnosing:
+3 commands, 1 thought
Both failures are one root: a single new mypy error at coverage_service.py:1051 (3429 > pin 3428). Inspecting the site while e2e finishes:
−1 command, 1 thought
$ sed -n '1025,1075p' apps/backend/apps/peppol/services/coverage_service.py; git log --oneline -2 -L 1051,1051:apps/backend/apps/peppol/services/coverage_service.py 2>/dev/null | head -8
(51 earlier lines)
diff --git a/apps/backend/apps/peppol/services/coverage_service.py b/apps/backend/apps/peppol/services/coverage_service.py
index d4e05f95..ffd352e2 100644
--- a/apps/backend/apps/peppol/services/coverage_service.py
+++ b/apps/backend/apps/peppol/services/coverage_service.py
@@ -749,0 +829,1 @@ def declare_document(
+        if -value.as_tuple().exponent > 4:
Thought: 671ms
Narrowing Decimal exponent type after finite check, using isinstance guard to satisfy typing without changing runtime behavior.
P274 added that check; exponent is only str for non-finite values, which the finite-guard above already refuses — an isinstance narrow is behavior-identical. Waiting for e2e to finish before touching source:
−2 commands
$ for i in $(seq 1 54); do kill -0 1068861 2>/dev/null || break; sleep 10; done; if kill -0 1068861 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; tail -13 /tmp/opencode/z-run-p284.log
(8 earlier lines)
NAMES             STATUS
z_sandbox_web     Up 21 seconds (healthy)
z_sandbox_api     Up 53 seconds (healthy)
z_sandbox_db      Up 30 minutes (healthy)
z_sandbox_redis   Up 30 minutes (healthy)
SCRIPT_EXIT=1
$ grep -E "passed|failed" docker/logs/20261221-174405/e2e-full.log | tail -2; grep -E "Tests .*passed" docker/logs/20261221-174405/web-vitest.log | tail -1
86 passed (8.1m)
      Tests  1381 passed (1381)
Run 1: web 1381 PASS, e2e 86 PASS, backend sole failure = the one mypy error. Applying the source fix:
−1 command, 1 edit
← Editapps/backend/apps/peppol/services/coverage_service.py
                f"The {field} must be less than 10^15 (the ledger's own "                f"The {field} must be less than 10^15 (the ledger's own "
                "NUMERIC(19,4) magnitude bound).",                "NUMERIC(19,4) magnitude bound).",
                code="coverage_invalid_amount",                code="coverage_invalid_amount",
            )            )
        if -value.as_tuple().exponent > 4:        exponent = value.as_tuple().exponent
        if isinstance(exponent, int) and -exponent > 4:
            raise CoverageError(            raise CoverageError(
                f"The {field} must carry at most 4 decimal places (the "                f"The {field} must carry at most 4 decimal places (the "
                "ledger's own NUMERIC(19,4) precision).",                "ledger's own NUMERIC(19,4) precision).",
                code="coverage_invalid_amount",                code="coverage_invalid_amount",
$ sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DJANGO_SETTINGS_MODULE=config.settings.testing z_sandbox_api /opt/venv/bin/python -m pytest tests/security/test_mypy_slice_p235.py -q 2>&1 | tail -4
config.cache.set("cache/nodeids", sorted(self.cached_nodeids))

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 2 passed, 2 warnings in 59.12s ========================
Mypy slice green (2/2). Launching the final full canonical run:
−3 commands
$ setsid bash -c 'bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p284b.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p284b.log' < /dev/null > /dev/null 2>&1 & echo "DETACHED_PID=$!"; sleep 5; ps aux | grep run_z_sandbox | grep -v grep | head -2
DETACHED_PID=1110676
pete     1110676  0.0  0.0  35060  3284 ?        Ss   18:25   0:00 bash -c bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p284b.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p284b.log
pete     1110680  0.0  0.0  35192  3384 ?        S    18:25   0:00 bash docker/run_z_sandbox_tests.sh
$ for i in $(seq 1 54); do kill -0 1110680 2>/dev/null || break; sleep 10; done; if kill -0 1110680 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT|MISMATCH" /tmp/opencode/z-run-p284b.log | tail -10; …
(9 earlier lines)
=== backend suite — pytest from /repo/apps/backend (expect 4807 passed) ===
der) ===
  p244 psql shim ready (psql (PostgreSQL) 17.12 (Debian 17.12-1.pgdg13+1))
forwarder listening in z_sandbox_api

=== backend suite — pytest from /repo/apps/backend (expect 4807 passed) ===
$ for i in $(seq 1 54); do kill -0 1110680 2>/dev/null || break; sleep 10; done; if kill -0 1110680 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; grep -E "passed|failed" /tmp/opencode/z-run-p284b.log | tail -3; tail -c 150 /tmp/opencode/z-run-p284b.log
(2 earlier lines)
=== web suite — vitest from /app (expect 1381 passed) ===
      Tests  1381 passed (1381)
8.10s, setup 32.53s, import 58.45s, tests 300.07s, environment 161.12s)


=== e2e prep — web pinned to http://localhost:8000 (browser leg) ===
Backend 4807 passed, web 1381 passed. E2E in progress:
+2 commands, 1 thought
ALL SELECTED SUITES GREEN. Post-load probes, then the external seven-knob phase:
−1 command
$ grep -E "passed|failed" docker/logs/20261221-182501/e2e-full.log | tail -1; echo ---GIT---; git status --porcelain | grep -v "^??"; ls apps/backend/.venv 2>&1 | head -1; echo ---CENSUS---; for db in ledgersg_dev test_ledgersg_dev; do sudo docker exec z_sandbox_db psql …
(6 earlier lines)
---STAMP---
1.2.96|manual|b7519e664612
b7519e664612
---DEMO---
{"user":{"id":"03473fce-094d-4a88-9016-6448250d2c8b","email":"demo@ledgersg.sg",
d3312859fa6454391d26dd4e84f467431adf43f1
HEAD moved to d3312859 during the run — checking what landed:
+1 command
Owner committed the fix (d3312859, tree content identical to the built image). External phase with fresh health token:
−3 commands
$ TOKEN=$(openssl rand -hex 32); printf '%s' "$TOKEN" > /tmp/opencode/z-health-token-p284.txt; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_…
(2 earlier lines)
 Container z_sandbox_web Healthy 
NAMES             STATUS
z_sandbox_web     Up 13 seconds (healthy)
z_sandbox_api     Up 19 seconds (healthy)
z_sandbox_db      Up About an hour (healthy)
z_sandbox_redis   Up About an hour (healthy)
$ echo ---HEALTH-PUBLIC---; curl -s -m 15 https://ledgersg-api.jesspete.shop/api/v1/health/; echo; TOKEN=$(cat /tmp/opencode/z-health-token-p284.txt); echo ---HEALTH-TOKEN---; curl -s -m 15 -H "X-Health-Token: $TOKEN" https://ledgersg-api.jesspete.shop/api/v1/health/ | h…
(6 earlier lines)
---CSP---
connect-src 'self' https://ledgersg-api.jesspete.shop
---RPID---
"rpId":"ledgersg.jesspete.shop"
---NOTE-TYPO-CHECK---
access-control-allow-origin: https://ledgersg.jesspete.shop
$ agent-browser --session sanityp284 open "https://ledgersg.jesspete.shop/login/?redirect=%2Fdashboard%2F" 2>&1 | grep -v "Chrome" | head -2; agent-browser --session sanityp284 wait 3000 >/dev/null 2>&1; agent-browser --session sanityp284 snapshot -i 2>&1 | grep -E 'text…
(5 earlier lines)
- heading "Command Center" [level=1, ref=e12]
- heading "GST Payable" [level=3, ref=e18]
---RELOAD---
- heading "Command Center" [level=1, ref=e48]
---ERRORS---
CLOSED
External verified live. Now updating the docs to P284 execution reality — first reading the exact blocks:
−2 thoughts, 2 reads
→Explored: 2 reads
Thought: 1.1s
Updating README provenance by replacing the P273 block with P284 and prepending a P273 entry while keeping pin regex and figures intact.
Thought: 455ms
Appending the P284 deployment entry and environment section while recording the mypy fix and final test results.
Applying the doc updates (README provenance, SKILL verified-run + executed paragraph):
−3 commands, 3 edits
← Editdocker/README.md
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P273 tree at> suites were run green inside it — latest refresh (P284 tree at
> `2e803f7e`, 2026-12-20): a system prune up front (39.57MB —> `68cd9402` + fix `d3312859`, 2026-12-21): a system prune up
> the prior post-prune had cleared the reclaimable set; disk> front (0B — the prior post-prune had cleared the reclaimable
> holds 91%), volumes WIPED (by instruction) and re-initdb'd at> set; disk holds 91%/14G free), volumes WIPED (by instruction)
> and re-initdb'd at schema **v1.2.96** (seven rungs above the
> schema **v1.2.89** (two rungs above the prior mirror load> prior mirror load v1.2.89: P274 v1.2.90, P275 v1.2.91, P278
> v1.2.87: P264 v1.2.88 + P265 v1.2.89; the census HOLDS> v1.2.92, P279 v1.2.93, P280 v1.2.94, P281 v1.2.95, P282
> v1.2.96 — P283/P284 added no rung; the census HOLDS
> **48/157** both databases; the schema file's bytes moved,
> **48/157** both databases; the schema file's bytes moved,> +618/−33 lines, so the runner's ledger stamp re-armed to the
> +245/−9 lines, so the runner's ledger stamp re-armed to the> new live sha256 `b7519e66…`), api+web images rebuilt from HEAD
> new live sha256 `be64d755…`), api+web images rebuilt from HEAD> (the P274–P284 waves; backend 4637 → 4807, web 1361 → 1381 —
> (the P264–P273 waves; backend 4489 → 4637 — incl. the P273> incl. the P274 eight-audits convergence through the P284
> coverage-declaration UI-arm vocabulary honesty). Run 1 read> archive-completeness FK census). Run 1 read backend
> backend 4636/1-failed (the P266 boot-object-set gate shells out
> to `rg`; the api image lacked ripgrep —> 4805/2-failed with web 1381 + e2e 86 green: both failures were
> the p235 mypy slice over ONE error — P274's precision check at
> `docker/z-sandbox-backend.Dockerfile` now installs ripgrep> `coverage_service.py:1051` negated `Decimal.as_tuple().exponent`
> (typed `Literal['n','N','F'] | int`; 3429 > pin 3428) —
> 14.1.1). Run 2 read backend 4637 + e2e 86 with one web flake
> narrowed with an `isinstance(exponent, int)` guard
> (`auth-provider-completion.test.tsx` asserted a role flag after> (behavior-identical: the finite guard above already refuses the
> waiting only for `"authed"` — `/auth/me/` lands before> str-exponent shapes; the targeted slice re-ran 2/2 green and
> `/organisations/` populates `currentRole`; the wait now targets> the owner committed it as `d3312859` "z-sandbox fix patch"
> `"authed|Org A"` — a test-only fix). Run 3 (final): ALL> mid-run). Run 2 (final): ALL SELECTED SUITES GREEN — backend
> SELECTED SUITES GREEN — backend **4637 passed** (743s), web
> **1361 passed (165 files)**, e2e **86 passed** (8.0m). Post-load> **4807 passed** (720s), web **1381 passed (168 files)**, e2e
> probes: census 48/157 both DBs, the ledger stamp> **86 passed** (8.4m). Post-load probes: census 48/157 both
> `1.2.89|manual|be64d755…` both DBs, `chk_event_log_action`> DBs, the ledger stamp `1.2.96|manual|b7519e66…` both DBs,
> words intact, demo login OK. External phase: the seven knobs> `chk_event_log_action` words intact, demo login OK. External
> re-applied (`BUILD_SHA` = HEAD `2e803f7e`, fresh health token,
> hint-domain closure intact) — CORS refusal, health +> phase: the seven knobs re-applied (`BUILD_SHA` = HEAD
> `build_sha`, `rpId`, CSP, browser login + reload-survives all> `d3312859`, fresh health token, hint-domain closure intact) —
> CORS refusal, health + `build_sha`, `rpId`, CSP, browser
> re-verified live.> login + reload-survives all re-verified live.
> Prior refreshes: P262 (`82f5c378`, volumes wiped at v1.2.87,> Prior refreshes: P273 (`2e803f7e`, volumes wiped at v1.2.89,
> full matrix 4637/1361/86 run 3 after the ripgrep Dockerfile
> fix + the web auth-provider wait fix), P262 (`82f5c378`, volumes wiped at v1.2.87,
> full matrix 4489/1343/86 first pass, ledger stamp re-armed to
> the P255–P262 file's new hash), P254 (`18d84a70`, volumes wiped at v1.2.87,
> full matrix 4489/1343/86 first pass, ledger stamp re-armed to> full matrix 4431/1343/86 after six at-source mypy fixes incl.
> the coverage_service property-call runtime bug + the p244
> the P255–P262 file's new hash), P254 (`18d84a70`, volumes wiped at v1.2.87,
> full matrix 4431/1343/86 after six at-source mypy fixes incl.

> the coverage_service property-call runtime bug + the p244
← Editdocker/z-sandbox-tests-execution_SKILL.md

1. **Expected counts are manifest-driven — read them first.**1. **Expected counts are manifest-driven — read them first.**
   `scripts/status_manifest.json` is the single source (`backend`,   `scripts/status_manifest.json` is the single source (`backend`,
   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by
   the corpus gate. Latest mirror-verified run (2026-12-20, P273 at   the corpus gate. Latest mirror-verified run (2026-12-21, P284 at
   `2e803f7e`, fresh volumes at schema v1.2.89): **4637 / 1361 / 86**;   `68cd9402` + fix `d3312859`, fresh volumes at schema v1.2.96): **4807 / 1381 / 86**;
   the **P284** upstream brief (see the refresh summary) moves the target   the **P284** upstream brief (see the refresh summary) moves the target
   to **4807 / 1381 / 86** at **v1.2.96** (the eight independent audits'   to **4807 / 1381 / 86** at **v1.2.96** (the eight independent audits'
   convergence wave: the OS/OP automatic exclusion_reason closing the   convergence wave: the OS/OP automatic exclusion_reason closing the
   F5-compute HTTP 500, the NA/ME code-family dispatch, the Singapore   F5-compute HTTP 500, the NA/ME code-family dispatch, the Singapore
$ grep -n "P273 mirror refresh EXECUTED" docker/z-sandbox-tests-execution_SKILL.md; sed -n '/P273 mirror refresh EXECUTED/,+2p' docker/z-sandbox-tests-execution_SKILL.md
559:P273 mirror refresh EXECUTED (2026-12-20): system prune first
P273 mirror refresh EXECUTED (2026-12-20): system prune first
(39.57MB — the prior post-prune had cleared the reclaimable set;
disk holds 91%), volumes WIPED by instruction — fresh initdb at
← Editdocker/z-sandbox-tests-execution_SKILL.md
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the
latter CLOSED the split-host reload bounce live (both CLI
latter CLOSED the split-host reload bounce live (both CLIbrowsers: login → full reload stays on `/dashboard/`). The
browsers: login → full reload stays on `/dashboard/`). Therunner's compose() now forwards both knobs.
runner's compose() now forwards both knobs.P284 mirror refresh EXECUTED (2026-12-21): system prune first
(0B — the prior post-prune had cleared the reclaimable set;
disk holds 91%/14G free), volumes WIPED by instruction — fresh
initdb at schema v1.2.96 (seven rungs above the prior mirror
load v1.2.89: P274 v1.2.90, P275 v1.2.91, P278 v1.2.92, P279
v1.2.93, P280 v1.2.94, P281 v1.2.95, P282 v1.2.96; P283/P284
held the rung; the census HOLDS 48/157 both DBs; the schema
file's bytes moved +618/−33 lines, so the runner's ledger stamp
re-armed to the new live sha256 `b7519e66…`) — images rebuilt
from HEAD `68cd9402` (P274–P284 waves; backend 4637 → 4807, web
1361 → 1381). Run 1 read backend 4805/2-failed (web 1381, e2e 86
green): both failures the p235 mypy slice over ONE error —
P274's precision check at `coverage_service.py:1051` negated
`Decimal.as_tuple().exponent` (3429 > pin 3428); narrowed with
an `isinstance(exponent, int)` guard (behavior-identical — the
finite guard above refuses the str-exponent shapes); the
targeted slice re-ran 2/2 green and the owner committed the fix
as `d3312859` "z-sandbox fix patch" mid-run. Run 2 (final,
canonical): ALL SELECTED SUITES GREEN — backend 4807 (720s) /
web 1381 (168 files) / e2e 86 (8.4m). Post-load: census 48/157
both DBs, stamp `1.2.96|manual|<live hash>`, vocab intact, demo
login OK. External phase: seven knobs (BUILD_SHA=d3312859,
fresh token), all probes green, browser login + reload-survives
verified. Launched detached (setsid).
P273 mirror refresh EXECUTED (2026-12-20): system prune first
(39.57MB — the prior post-prune had cleared the reclaimable set;
disk holds 91%), volumes WIPED by instruction — fresh initdb at
schema v1.2.89 (two rungs above the prior mirror load v1.2.87:







P273 mirror refresh EXECUTED (2026-12-20): system prune first
(39.57MB — the prior post-prune had cleared the reclaimable set;
disk holds 91%), volumes WIPED by instruction — fresh initdb at
schema v1.2.89 (two rungs above the prior mirror load v1.2.87:

$ cat >> docker/env_settings_explained.md <<'EOF'
…
DONE

- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `d3312859`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
$ python3 - <<'EOF'
from pathlib import Path…
summary updated
Pin gates against the updated docs, then post-run prune:
−2 commands
$ sudo docker exec z_sandbox_api /opt/venv/bin/python -m pytest /repo/apps/backend/tests/security/test_z_sandbox_count_parity_p178.py /repo/apps/backend/tests/security/test_corpus_pins_p234.py /repo/apps/backend/tests/security/test_corpus_pins_p235.py -q 2>&1 | tail -5
/opt/venv/lib/python3.13/site-packages/_pytest/cacheprovider.py:475: PytestCacheWarning: cache could not write path /repo/apps/backend/.pytest_cache/v/cache/nodeids: [Errno 30] Read-only file system: '/repo/apps/backend/.pytest_cache/v/cache/nodeids'
    config.cache.set("cache/nodeids", sorted(self.cached_nodeids))

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 15 passed, 2 warnings in 1.11s ========================
$ sudo docker system prune -f 2>&1 | tail -2; df -h /Home1; echo ---GIT---; git status --porcelain | grep -v '^??'; ls apps/backend/.venv 2>&1 | head -1; echo ---CONTAINERS---; sudo docker ps --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}'; echo ---HEALT…
(12 earlier lines)
z_sandbox_web     Up 2 minutes (healthy)
z_sandbox_api     Up 2 minutes (healthy)
z_sandbox_db      Up About an hour (healthy)
z_sandbox_redis   Up About an hour (healthy)
---HEALTH---
{"status": "healthy", "database": "connected", "version": "1.0.0", "build_sha": "d3312859"}
P284 mirror refresh complete — prune, volume wipe, rebuild, ALL SELECTED SUITES GREEN in-mirror, external tunnel re-verified.
Final matrix (canonical run 2, docker/logs/20261221-182501/)
Leg	Result
backend pytest	4807 passed (720s)
web vitest	1381 passed (168 files)
e2e:full	86 passed (8.4m)
Fresh volumes at schema v1.2.96 (seven rungs above the prior v1.2.89 load: P274–P282; P283/P284 no rung), census 48/157 both DBs, ledger stamp 1.2.96|manual|b7519e66…, demo login OK. Pre-run prune 0B (disk 91%/14G free), post-run prune 2.313GB.
In-step fix
Run 1 backend was 4805/2-failed — both the p235 mypy slice over one error: P274's precision check at apps/backend/apps/peppol/services/coverage_service.py:1051 negated Decimal.as_tuple().exponent (typed Literal['n','N','F'] | int; ratchet 3429 > pin 3428). Narrowed with isinstance(exponent, int) (behavior-identical — the finite guard above already refuses the str-exponent shapes); targeted slice re-ran 2/2 green, and you committed it mid-run as d3312859 "z-sandbox fix patch". Run 2 covers the fix in the full green matrix.
External phase (live)
- Public health: trio + "build_sha":"d3312859"; token'd body full (/tmp/opencode/z-health-token-p284.txt).
- CORS: allowed exact / attacker refused; CSP connect-src 'self' https://ledgersg-api.jesspete.shop; WebAuthn rpId correct.
- Browser: login demo@ledgersg.sg → /dashboard/ "Command Center" + "GST Payable", full reload stays, zero errors.
Docs / closure
Updated to P284 reality: docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs-only diff; runner already carried P284 labels upstream). Pin gates 15/15 passed; no .venv shim left; untracked docs/archive/* untouched; no commit/push by me.
