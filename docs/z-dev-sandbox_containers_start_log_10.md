Same drill at P262 (backend 4489 per the PAD diff; schema/census reportedly hold at v1.2.87 / 48/157 — verifying against the manifest and session log):
+2 commands, 1 read
Schema holds v1.2.87/48/157 (file bytes changed — hash differs, so the fresh load + re-stamp matters). Runner already tracks 4489/1343. Wipe + prune:
−4 commands
$ cd /home/project/Ledger-SG; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_passwor…
(4 earlier lines)
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed 
DOWN_RC=0

Total reclaimed space: 39.57MB
Total:	0B
/dev/sdb4       147G  126G   14G  91% /Home1
$ cd /home/project/Ledger-SG; setsid bash -c 'bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p262.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p262.log' < /dev/null > /dev/null 2>&1 & echo "DETACHED_PID=$!"; sleep 5; ps aux | grep run_z_sandbox | grep…
DETACHED_PID=2641610
pete     2641610  0.0  0.0  35060  3364 ?        Ss   15:39   0:00 bash -c bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p262.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p262.log
pete     2641612  0.0  0.0  35192  3360 ?        S    15:39   0:00 bash docker/run_z_sandbox_tests.sh
$ for i in $(seq 1 54); do kill -0 2641612 2>/dev/null || break; sleep 10; done; if kill -0 2641612 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT|stamp armed|psql shim|MISMATCH" /tmp…
(9 earlier lines)
=== backend suite — host prep (census move-aside + .venv shim) ===
=== backend suite — container prep (git + psql shim + loopback forwarder) ===
  p244 psql shim ready (psql (PostgreSQL) 17.12 (Debian 17.12-1.pgdg13+1))
=== backend suite — pytest from /repo/apps/backend (expect 4489 passed) ===

=== backend suite — pytest from /repo/apps/backend (expect 4489 passed) ===
$ for i in $(seq 1 54); do kill -0 2641612 2>/dev/null || break; sleep 10; done; if kill -0 2641612 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT" /tmp/opencode/z-run-p262.log | tail…
(13 earlier lines)
=== web suite — vitest from /app (expect 1343 passed) ===
 [ 99%]
tests/test_override_and_masking_p14.py .                                 [ 99%]
tests/test_xml_hardening_p14.py .....                                    [100%]

======================= 4489 passed in 669.50s (0:11:09) =======================
Backend 4489 passed first pass. Waiting for web/e2e:
−2 commands
$ for i in $(seq 1 54); do kill -0 2641612 2>/dev/null || break; sleep 10; done; if kill -0 2641612 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; grep -E "^===|passed|ALL SELECTED|SCRIPT_EXIT" /tmp/opencode/z-run-p262.log | tail -10; tail -4 /tmp/open…
(9 earlier lines)
=== e2e prep — HTTP forwarder in web + backend-log streamer ===
=== e2e — runner from /app (expect 86 passed) ===
  register/confirm channel warm (probe verified)
  backend.log streaming (288026 bytes)

=== e2e — runner from /app (expect 86 passed) ===
$ for i in $(seq 1 54); do kill -0 2641612 2>/dev/null || break; sleep 10; done; if kill -0 2641612 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; tail -13 /tmp/opencode/z-run-p262.log
(8 earlier lines)
z_sandbox_web     Up 14 seconds (healthy)
z_sandbox_api     Up 46 seconds (healthy)
z_sandbox_db      Up 29 minutes (healthy)
z_sandbox_redis   Up 29 minutes (healthy)
ALL SELECTED SUITES GREEN
SCRIPT_EXIT=0
ALL SELECTED SUITES GREEN first pass. Probes, then external phase:
−4 commands
$ cd /home/project/Ledger-SG; echo ---GIT---; git status --porcelain | grep -v "^??" | head; ls apps/backend/.venv 2>&1 | head -1; echo ---CENSUS---; for db in ledgersg_dev test_ledgersg_dev; do sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc "SELECT (SELECT…
(6 earlier lines)
1.2.87|manual|3fb33ee81af5
3fb33ee81af5
---DEMO---
{"user":{"id":"17728f81-80d5-4de2-8681-2b0222e44c67","email":"demo@ledgersg.sg",
82f5c37887746af16b1e4d2ee51819d88b9c4dd1
  86 passed (8.4m)
$ cd /home/project/Ledger-SG; TOKEN=$(openssl rand -hex 32); printf '%s' "$TOKEN" > /tmp/opencode/z-health-token-p262.txt; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SAN…
(3 earlier lines)
 Container z_sandbox_web Healthy 
NAMES             STATUS
z_sandbox_web     Up 12 seconds (healthy)
z_sandbox_api     Up 19 seconds (healthy)
z_sandbox_db      Up 30 minutes (healthy)
z_sandbox_redis   Up 30 minutes (healthy)
$ echo ---HEALTH-PUBLIC---; curl -s -m 15 https://ledgersg-api.jesspete.shop/api/v1/health/; echo; TOKEN=$(cat /tmp/opencode/z-health-token-p262.txt); echo ---HEALTH-TOKEN---; curl -s -m 15 -H "X-Health-Token: $TOKEN" https://ledgersg-api.jesspete.shop/api/v1/health/ | h…
(5 earlier lines)
access-control-allow-origin: https://ledgersg.jesspete.shop
(attacker empty above = refused)
---CSP---
connect-src 'self' https://ledgersg-api.jesspete.shop
---RPID---
"rpId":"ledgersg.jesspete.shop"
$ agent-browser --session sanityp262 open "https://ledgersg.jesspete.shop/login/?redirect=%2Fdashboard%2F" 2>&1 | grep -v "Chrome 159" | head -2; agent-browser --session sanityp262 wait 3000 >/dev/null 2>&1; agent-browser --session sanityp262 snapshot -i 2>&1 | grep -E '…
(5 earlier lines)
- heading "Command Center" [level=1, ref=e12]
- heading "GST Payable" [level=3, ref=e17]
---RELOAD---
- heading "Command Center" [level=1, ref=e47]
---ERRORS---
CLOSED
External verified. Docs pass — checking current pinned surfaces:
−2 commands, 2 thoughts, 1 read
$ cd /home/project/Ledger-SG; sed -n '22,34p' docker/README.md; echo ---SKILL01---; grep -n "Latest mirror-verified" docker/z-sandbox-tests-execution_SKILL.md; sed -n "$(grep -n 'Latest mirror-verified' docker/z-sandbox-tests-execution_SKILL.md | cut -d: -f1),+2p" docker…
(16 earlier lines)
_529.md is the owner's P261 push log; docs/session_527.md is the owner's P260 push log.
134:- P262 (upstream, 2026-12-19): the per-org isolation made real (docs/REMEDIATION_PLAN_2026-12-19_P262.md) — backend **4487 → 4489** (+3): the session-528 full-suite flake's mechanism, read at source — the filing-reminder sweep iterated orgs in core.list_organisation_ids's UNSORTED heap-scan order and re-raised the first delivery failure mid-loop, so a failing org swept FIRST meant every later org was never swept (the P186 module's "per-org isolation" was only ever order-luck). The fix: the raise dropped (failure counted + logged, the claim stays unstamped for the lease, the sweep continues) + the _list_org_ids seam. The 3 rows: the B-before-A determinism row + the every-org-failing no-raise row + the updated partial-failure row (its pytest.raises harness had asserted the bug's own shape). Web holds **1343**; e2e holds 86; the badge **5916 → 5918**; the runner expect-lines read 4489/1343/86. The NEXT refresh (the P262+ tree) stays REGISTERED as standing posture.
→Explored: 1 read
$ cd /home/project/Ledger-SG; sed -n '716,724p' docker/README.md; grep -n "P254 mirror refresh EXECUTED" docker/z-sandbox-tests-execution_SKILL.md; grep -n "expect-lines" docker/z_sandbox_last_refresh_summary.md
(45 earlier lines)
rty_regression_p255.py (3 rows — the RED claim proven live via a scratch revert of the one-line fix); (2) the auth_service cast('Token', …) pair, the mfa_service exclude_pk: uuid.UUID annotation, the production E100 _rows narrowing — all verified (the families 84/84, the module 10/10); (3) the runner's P244 psql shim + ledger-stamp arming + the census gate 48/157 — examined, consistent with the tree; (4) the P249 TYPING TAIL the mirror's cold-cache product ratchet exposed — the three untyped defs in apps/peppol/views.py (get_permissions restored to the file's own Sequence[_SupportsHasPermission] house shape, _get_org → Organisation, _get_return → GSTReturn): the product ratchet 3 > 0 → 0/0, zero behavior change (the peppol family 91/91). Backend **4431 → 4489** (+3 the regression pin); web holds **1343**; e2e holds 86; the badge **5860 → 5918**; the runner expect-lines read 4489/1343/86. The register: the P254 z-mirror refresh VALIDATED (the cycle's row CLOSED); the NEXT refresh (the P255+ tree) stays REGISTERED as standing posture; the dev/demo-posture family stays IGNORED per the owner's standing instruction.
Thought: 1.2s
Applying P262 documentation and config edits across README, head, SKILL clause, and env and tunnel addenda with anchor checks.
Thought: 1.2s
Updating README block lines 25-58 with P262 refresh details and container label from P257 to P262.
Applying the doc updates:
−2 commands, 12 edits, 2 reads
$ cd /home/project/Ledger-SG; grep -n "Uncommitted (P254 refresh)" docker/z_sandbox_last_refresh_summary.md; grep -n "Launched detached (setsid) from the start this cycle" docker/env_settings_explained.md | head -2; grep -n "expect-lines 4431" docker/z_sandbox_last_refre…
(1 earlier line)
pply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (version + sha256 derived from the mounted schema file). Final FULL run ALL GREEN: backend **4431** (685s) / web **1343** (165 files) / e2e **86** (7.6m). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `18d84a70` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P243–P254 waves (the `MFA_RECOVERY_PEPPER` knob rides its empty dev default in the mirror — no compose change; the census moves are schema-level). Launched detached (setsid) from the start this cycle.
68:- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4431/1343/86, census gate 48/157, p244 psql shim + ledger-stamp arming.
← Editdocker/README.md
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P254 tree at> suites were run green inside it — latest refresh (P262 tree at
> `18d84a70`, 2026-12-19): a system prune up front (the prior> `82f5c378`, 2026-12-19): a system prune up front (39.57MB —
> post-prune had cleared the reclaimable set — 39.57MB this> the prior post-prune had cleared the reclaimable set; disk
> cycle; disk holds 91%), volumes WIPED (by instruction) and> holds 91%), volumes WIPED (by instruction) and re-initdb'd at
> schema **v1.2.87** (the version HOLDS from the prior mirror
> re-initdb'd at schema **v1.2.87** (six rungs above the prior> load; the file's bytes moved in the P255–P262 waves — the
> mirror load v1.2.81 — the v1.2.82 rider probes, the intervening
> rungs, v1.2.86 session_revoke, v1.2.87 TOTP> P258 composite-FK constraint swap + the P259/P260
> skipped_window_start; the census MOVES 45/150 → **48/157**,> extraction-fence block relocations — so the runner's ledger
> stamp re-arms to the new live hash; census HOLDS **48/157**
> both databases), api+web images rebuilt from HEAD (the> both databases), api+web images rebuilt from HEAD (the
> P243–P254 waves; backend 4292 → 4431, web 1316 → 1343). Run 1> P255–P262 waves; backend 4431 → 4489 — incl. the P255
> read backend 4426/5-failed (web + e2e green) — three causes,> validation of the P254 refresh's in-step fixes and the P262
> all fixed in-step: (1) six mypy errors over the tests-ratchet> per-org sweep isolation). FULL run green FIRST PASS — no
> pin, all at-source (P251's two `token_backend.decode` sites —> in-step defects (the P254 runner arming — p244 psql shim +
> the file's own `cast("Token", …)` house pattern; P253's> ledger stamp — carried clean): backend **4489 passed**
> unannotated `_revoke_legacy_recovery_siblings(exclude_pk)`;> (670s), web **1343 passed (165 files)**, e2e **86 passed**
> P254's E100 `_rows` narrowing; coverage_service ×2, one a> (8.4m) — ALL SELECTED SUITES GREEN. Post-load probes: census
> genuine runtime TypeError — `is_configured()` called the> 48/157 both DBs, the ledger stamp `1.2.87|manual|<live hash>`
> both DBs, `chk_event_log_action` words intact. External
> @property bool whenever a settings row existed); (2) the p244> phase: the seven knobs re-applied (`BUILD_SHA` = HEAD
> rung-history gates shell out to a hardcoded author-sandbox> `82f5c378`, fresh health token, hint-domain closure intact) —
> psql path — the runner now shims the container's psql onto it> CORS refusal, health + `build_sha`, `rpId`, CSP, browser
> login + reload-survives all re-verified live.
> in the backend-leg prep; (3) a3's apply-path ledger stamp —> Prior refreshes: P254 (`18d84a70`, volumes wiped at v1.2.87,
> the runner stamps the current header version's fresh-boot row> full matrix 4431/1343/86 after six at-source mypy fixes incl.
> in place (`applied_by='manual'`, checksum = live file sha256,> the coverage_service property-call runtime bug + the p244
> both DBs; the apply scripts' ON CONFLICT DO NOTHING cannot add> psql-shim/ledger-stamp runner arming), P242 (`b6a59f9e`, volumes wiped at v1.2.81
> the manual row beside the fresh-boot seed). Final FULL run:
> backend **4431 passed** (685s), web **1343 passed (165

> files)**, e2e **86 passed** (7.6m) — ALL SELECTED SUITES
> GREEN. Post-load probes: census 48/157 both DBs, the ledger
> stamp `1.2.87|manual|<live hash>` both DBs,
> `chk_event_log_action` words intact. External phase: the
> seven knobs re-applied (`BUILD_SHA` = HEAD `18d84a70`, fresh
> health token, hint-domain closure intact) — CORS refusal,
> health + `build_sha`, `rpId`, CSP, browser login +> after a 1.983GB system prune, full matrix 4292/1316/86, census
> reload-survives all re-verified live.> 45/150), P235 (`a19e9a7e`, volumes wiped at v1.2.76
> Prior refreshes: P242 (`b6a59f9e`, volumes wiped at v1.2.81> after a 3.43GB system prune, full matrix 4117/1314/86 after
> after a 1.983GB system prune, full matrix 4292/1316/86, census> the upstream scripts-lint fix + the runner's PIPESTATUS
> 45/150), P235 (`a19e9a7e`, volumes wiped at v1.2.76
> after a 3.43GB system prune, full matrix 4117/1314/86 after
> the upstream scripts-lint fix + the runner's PIPESTATUS
← Editdocker/README.md
initdb carries the rung by construction; the rung is data-inert forinitdb carries the rung by construction; the rung is data-inert for
existing rows). The next `bash docker/run_z_sandbox_tests.sh`existing rows). The next `bash docker/run_z_sandbox_tests.sh`
expect-line is 3704/1314/86 (badge 5104).expect-line is 3704/1314/86 (badge 5104).

FULL LIVE mirror run is the provenance row above (2026-12-19, P254,FULL LIVE mirror run is the provenance row above (2026-12-19, P262,
4431/1343/86 at schema v1.2.87 — system prune + volume wipe by4489/1343/86 at schema v1.2.87 — system prune + volume wipe by
instruction + image rebuild, census HOLDS 48/157, green first
instruction + image rebuild, census 45/150 → 48/157; run 1's five
backend failures closed in-step (six mypy errors fixed at sourcepass with no in-step defects; the P254 refresh before it wiped
incl. the coverage_service property-call runtime bug, the p244at v1.2.87 (census 45/150 → 48/157) and fixed six mypy errors +
the coverage_service property-call runtime bug in-step, the
psql shim + ledger-stamp arming in the runner), the full re-run
clean; the P242 refresh before it wiped at v1.2.81 after afull re-run clean 4431/1343/86; the P242 refresh before it wiped at v1.2.81 after a
1.983GB system prune, green first pass 4292/1316/86; the P235 refresh
1.983GB system prune, green first pass 4292/1316/86; the P235 refreshbefore it wiped at v1.2.76 after a 3.43GB system prune and fixed
before it wiped at v1.2.76 after a 3.43GB system prune and fixedthe upstream scripts-lint findings + the runner's PIPESTATUS
the upstream scripts-lint findings + the runner's PIPESTATUScapture bug in-step, the full re-run clean 4117/1314/86; the P225 refresh
capture bug in-step, the full re-run clean 4117/1314/86; the P225 refresh
← Editdocker/z-sandbox-tests-execution_SKILL.md

1. **Expected counts are manifest-driven — read them first.**1. **Expected counts are manifest-driven — read them first.**
   `scripts/status_manifest.json` is the single source (`backend`,   `scripts/status_manifest.json` is the single source (`backend`,
   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by
   the corpus gate. Latest mirror-verified run (2026-12-19, P254 at   the corpus gate. Latest mirror-verified run (2026-12-19, P262 at
   `18d84a70`, fresh volumes at schema v1.2.87): **4431 / 1343 / 86**;   `82f5c378`, fresh volumes at schema v1.2.87): **4489 / 1343 / 86**;
   the **P262** upstream brief (see the refresh summary) moves the target   the **P262** upstream brief (see the refresh summary) moves the target
   to **4489 / 1343 / 86** at **v1.2.87** (the audit-cohort wave —   to **4489 / 1343 / 86** at **v1.2.87** (the audit-cohort wave —
   the register-closure epoch's fresh-eyes pass: the v1.2.82 INDEX   the register-closure epoch's fresh-eyes pass: the v1.2.82 INDEX
   RIDER, the one-live-record backstop on core.filing_break_glass   RIDER, the one-live-record backstop on core.filing_break_glass
← Editdocker/z-sandbox-tests-execution_SKILL.md
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the
latter CLOSED the split-host reload bounce live (both CLI
latter CLOSED the split-host reload bounce live (both CLIbrowsers: login → full reload stays on `/dashboard/`). The
browsers: login → full reload stays on `/dashboard/`). Therunner's compose() now forwards both knobs.
runner's compose() now forwards both knobs.P262 mirror refresh EXECUTED (2026-12-19): system prune first
(39.57MB — the prior post-prune had cleared the reclaimable set;
disk holds 91%), volumes WIPED by instruction — fresh initdb at
schema v1.2.87 (the version + census HOLD from the prior mirror
load: 48/157 both DBs; the schema FILE's bytes moved in the
P255–P262 waves — the P258 composite-FK constraint swap + the
P259/P260 extraction-fence block relocations — so the runner's
ledger stamp re-armed to the new live sha256) — images rebuilt
from HEAD `82f5c378` (P255–P262 waves; backend 4431 → 4489; the
P255 wave validated the P254 refresh's in-step source fixes at
source). FULL canonical run green FIRST PASS — no in-step
defects: backend 4489 (670s) / web 1343 (165 files) / e2e 86
(8.4m). The P254 runner arming carried clean (p244 psql shim +
ledger stamp both DBs). Post-load: census 48/157, stamp
1.2.87|manual|<live hash>, vocab intact, demo login OK.
External phase: seven knobs (BUILD_SHA=82f5c378, fresh token),
all probes green, browser login + reload-survives verified.
Launched detached (setsid).
P254 mirror refresh EXECUTED (2026-12-19): system prune first
(the prior post-prune had already reclaimed the reclaimable set —
39.57MB this cycle; disk holds 91%), volumes WIPED by instruction
— fresh initdb at schema v1.2.87 (six rungs above the prior






P254 mirror refresh EXECUTED (2026-12-19): system prune first
(the prior post-prune had already reclaimed the reclaimable set —
39.57MB this cycle; disk holds 91%), volumes WIPED by instruction
— fresh initdb at schema v1.2.87 (six rungs above the prior
← Editdocker/env_settings_explained.md

# Execution addendum — 2026-12-19 P254 mirror refresh# Execution addendum — 2026-12-19 P254 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.87** (six rungs above the mirror's prior v1.2.81 load — the v1.2.82 rider probes, the intervening rungs, v1.2.86 session_revoke, v1.2.87 TOTP skipped_window_start; the census MOVES **45/150 → 48/157**, both DBs), preceded by a system prune (39.57MB this cycle — the P242 post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `18d84a70`; run 1 read backend 4426/5-failed (web + e2e green), closed in-step: (1) six mypy errors over the tests-ratchet pin (3432) fixed at source — P251's two `token_backend.decode` sites (the file's own `cast("Token", …)` pattern), P253's unannotated `_revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID)`, P254's E100 `_rows` assert-narrowing, coverage_service ×2 (`str(value)` + the `is_configured()` property-call runtime bug — a bool called whenever a settings row existed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (version + sha256 derived from the mounted schema file). Final FULL run ALL GREEN: backend **4431** (685s) / web **1343** (165 files) / e2e **86** (7.6m). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `18d84a70` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P243–P254 waves (the `MFA_RECOVERY_PEPPER` knob rides its empty dev default in the mirror — no compose change; the census moves are schema-level). Launched detached (setsid) from the start this cycle.Volumes wiped by instruction → fresh initdb at schema **v1.2.87** (six rungs above the mirror's prior v1.2.81 load — the v1.2.82 rider probes, the intervening rungs, v1.2.86 session_revoke, v1.2.87 TOTP skipped_window_start; the census MOVES **45/150 → 48/157**, both DBs), preceded by a system prune (39.57MB this cycle — the P242 post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `18d84a70`; run 1 read backend 4426/5-failed (web + e2e green), closed in-step: (1) six mypy errors over the tests-ratchet pin (3432) fixed at source — P251's two `token_backend.decode` sites (the file's own `cast("Token", …)` pattern), P253's unannotated `_revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID)`, P254's E100 `_rows` assert-narrowing, coverage_service ×2 (`str(value)` + the `is_configured()` property-call runtime bug — a bool called whenever a settings row existed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (version + sha256 derived from the mounted schema file). Final FULL run ALL GREEN: backend **4431** (685s) / web **1343** (165 files) / e2e **86** (7.6m). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `18d84a70` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P243–P254 waves (the `MFA_RECOVERY_PEPPER` knob rides its empty dev default in the mirror — no compose change; the census moves are schema-level). Launched detached (setsid) from the start this cycle.

# Execution addendum — 2026-12-19 P262 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.87** (the version + census HOLD from the mirror's prior load — 48/157 both DBs; the schema FILE's bytes moved across the P255–P262 waves — the P258 composite-FK constraint swap + the P259/P260 extraction-fence block relocations — so the runner's ledger stamp re-armed to the new live sha256 `3fb33ee8…`), preceded by a system prune (39.57MB — the P254 post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `82f5c378`; FULL run green **first pass — no in-step defects**: backend **4489** (670s) / web **1343** (165 files) / e2e **86** (8.4m). The P254 runner arming carried clean (p244 psql shim + ledger stamp both DBs). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|3fb33ee8…`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `82f5c378` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P255–P262 waves. Launched detached (setsid).




















← Editdocker/readme_cloudflare_tunnel_config.md

- Refresh shape: system prune first (39.57MB — the prior post-prune had cleared the set; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.87 — six rungs above the mirror's prior v1.2.81 load; census MOVES 45/150 → 48/157), images rebuilt from HEAD `18d84a70`, full canonical run green in-mirror after in-step fixes (4431/1343/86): six mypy errors over the tests-ratchet pin fixed at source (incl. the coverage_service `is_configured()` property-call runtime bug), the p244 psql-path shim + ledger-stamp arming added to the runner. Post-load probes: census 48/157 both DBs, ledger stamp `1.2.87|manual|<live hash>` both DBs, audit-vocabulary census intact.- Refresh shape: system prune first (39.57MB — the prior post-prune had cleared the set; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.87 — six rungs above the mirror's prior v1.2.81 load; census MOVES 45/150 → 48/157), images rebuilt from HEAD `18d84a70`, full canonical run green in-mirror after in-step fixes (4431/1343/86): six mypy errors over the tests-ratchet pin fixed at source (incl. the coverage_service `is_configured()` property-call runtime bug), the p244 psql-path shim + ledger-stamp arming added to the runner. Post-load probes: census 48/157 both DBs, ledger stamp `1.2.87|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `18d84a70`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `18d84a70`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-19, P262 mirror refresh)

- Refresh shape: system prune first (39.57MB; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.87 — the version + census HOLD from the prior load, 48/157; the schema file's bytes moved in the P255–P262 waves so the ledger stamp re-armed to the new live hash), images rebuilt from HEAD `82f5c378`, full canonical run green in-mirror FIRST PASS (4489/1343/86) — no in-step defects; the P254 runner arming (psql shim + ledger stamp) carried clean. Post-load probes: census 48/157 both DBs, ledger stamp `1.2.87|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `82f5c378`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).


















← Editdocker/run_z_sandbox_tests.sh
#      freshly minted corpus pair (the api container is recreated#      freshly minted corpus pair (the api container is recreated
#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain#      BREACH_EMAIL_CORPUS_FILE-equipped). Afterwards the plain
#      api/web containers are restored.
#      api/web containers are restored.#
## EXPECTED (P262 matrix — the session_530 form at the manifest counts):
# EXPECTED (P257 matrix — the session_530 form at the manifest counts):#   backend pytest 4489 passed · vitest 1343 passed · e2e 86 passed
#   backend pytest 4489 passed · vitest 1343 passed · e2e 86 passed#
## USAGE
# USAGE#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
#   bash docker/run_z_sandbox_tests.sh [--skip-build] [--skip-up]
← Editdocker/z_sandbox_last_refresh_summary.md
- P225 refresh executed (2026-12-16, instructed wipe+rebuild+test): P223–P225 waves since the P222 rebuild (HEAD aca87402; backend +26 to 3879; schema v1.2.67 → v1.2.68 — the P224 journal INSERT-seal rung: composite FKs ×3 + trg_journal_line_insert_seal). Volumes wiped → fresh initdb v1.2.68 both DBs (census 42/141), builder pruned (793.9MB), images rebuilt. Run 1: backend 3876/3-failed — (1) p213 poster gate: poster sprint tile + plan links still P224 (register head P225) — fixed at source in docs/ledgersg_poster.html (tile + 2 links → P225); (2) p224 T11 seal row + one unnamed sibling (lost to the runner's tail-3 truncation) — loopback-forwarder start race (flat sleep 2 vs relay bind under load; the p224 gate's raw psycopg host=localhost connects need the relay): isolated p224 file 8/8 with the relay listening; runner hardened (start_forwarder polls ≤15s + loud warning). Backend-leg re-run CLEAN: 3879 (532s) / web 1314 / e2e 86 (7.6m) ALL GREEN. Post-load probes: P224 FKs ×3 + seal trigger both DBs, chk_event_log_action census intact (P222 gate green in-mirror). External phase: seven knobs re-applied (fresh token, BUILD_SHA=aca87402), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_456.md records the upstream side. Docs updated to P225 execution reality. Committed by owner.- P225 refresh executed (2026-12-16, instructed wipe+rebuild+test): P223–P225 waves since the P222 rebuild (HEAD aca87402; backend +26 to 3879; schema v1.2.67 → v1.2.68 — the P224 journal INSERT-seal rung: composite FKs ×3 + trg_journal_line_insert_seal). Volumes wiped → fresh initdb v1.2.68 both DBs (census 42/141), builder pruned (793.9MB), images rebuilt. Run 1: backend 3876/3-failed — (1) p213 poster gate: poster sprint tile + plan links still P224 (register head P225) — fixed at source in docs/ledgersg_poster.html (tile + 2 links → P225); (2) p224 T11 seal row + one unnamed sibling (lost to the runner's tail-3 truncation) — loopback-forwarder start race (flat sleep 2 vs relay bind under load; the p224 gate's raw psycopg host=localhost connects need the relay): isolated p224 file 8/8 with the relay listening; runner hardened (start_forwarder polls ≤15s + loud warning). Backend-leg re-run CLEAN: 3879 (532s) / web 1314 / e2e 86 (7.6m) ALL GREEN. Post-load probes: P224 FKs ×3 + seal trigger both DBs, chk_event_log_action census intact (P222 gate green in-mirror). External phase: seven knobs re-applied (fresh token, BUILD_SHA=aca87402), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_456.md records the upstream side. Docs updated to P225 execution reality. Committed by owner.
- P235 refresh executed (2026-12-17, instructed prune+wipe+rebuild+test): P226–P235 waves since the P225 rebuild (HEAD a19e9a7e; backend +238 to 4117; schema v1.2.68 → v1.2.76 — nine rungs: F7 supersession/F8 route/trigger family, the P229 revocation cutoff, the P235 tombstone backstop). System prune FIRST (docker system prune -f + builder prune: 3.433GB reclaimed, disk 94% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb v1.2.76 both DBs (census 42/141), images rebuilt. Run 1 exposed TWO defects, both fixed in-step: (1) upstream lint findings in scripts/verify-screenshots-session475.py (F541 ×4 + E501 ×2 + I001 — the p161/p178 scripts gates; behavior-identical source fix); (2) THE RUNNER'S PIPESTATUS BUG: the upstream tee-logging capture `rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}` dies under set -u (the first assignment resets PIPESTATUS) — the script died after the backend leg, web/e2e never ran; fixed at all three sites (one-expansion array snapshot). Final FULL run ALL GREEN: backend 4117 (606s) / web 1314 / e2e 86 (7.9m). Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact. External phase: seven knobs re-applied (fresh token, BUILD_SHA=a19e9a7e), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_476.md records the upstream side. Docs updated to P235 execution reality. Uncommitted (docker docs + runner PIPESTATUS fix + the scripts-lint fix).
- P235 refresh executed (2026-12-17, instructed prune+wipe+rebuild+test): P226–P235 waves since the P225 rebuild (HEAD a19e9a7e; backend +238 to 4117; schema v1.2.68 → v1.2.76 — nine rungs: F7 supersession/F8 route/trigger family, the P229 revocation cutoff, the P235 tombstone backstop). System prune FIRST (docker system prune -f + builder prune: 3.433GB reclaimed, disk 94% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb v1.2.76 both DBs (census 42/141), images rebuilt. Run 1 exposed TWO defects, both fixed in-step: (1) upstream lint findings in scripts/verify-screenshots-session475.py (F541 ×4 + E501 ×2 + I001 — the p161/p178 scripts gates; behavior-identical source fix); (2) THE RUNNER'S PIPESTATUS BUG: the upstream tee-logging capture `rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}` dies under set -u (the first assignment resets PIPESTATUS) — the script died after the backend leg, web/e2e never ran; fixed at all three sites (one-expansion array snapshot). Final FULL run ALL GREEN: backend 4117 (606s) / web 1314 / e2e 86 (7.9m). Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact. External phase: seven knobs re-applied (fresh token, BUILD_SHA=a19e9a7e), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_476.md records the upstream side. Docs updated to P235 execution reality. Uncommitted (docker docs + runner PIPESTATUS fix + the scripts-lint fix).- P242 refresh executed (2026-12-18, instructed prune+wipe+rebuild+test): P236–P242 waves since the P235 rebuild (HEAD b6a59f9e; backend +175 to 4292, web +2 to 1316; schema v1.2.76 → v1.2.82 — five rungs: v1.2.77 journal-invariant backstop, v1.2.78 settlement ledger, v1.2.79 UEN claim, v1.2.80 filing break-glass, v1.2.82 index rider; the census MOVES 42/141 → 47/151 across the three register rungs). System prune FIRST (docker system prune -f + builder prune: 1.983GB reclaimed, disk 93% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb at v1.2.82 both DBs (census 47/151), images rebuilt. In-step: the runner's census gate still carried the stale 42/141 pair — re-pinned to 47/151 BEFORE the run (the initdb chain's 02-test-db.sh already expected 47/151 fail-closed); harness note — the first launch was SIGTERM'd by the shell tool's 600s timeout mid-web-export, relaunched detached (setsid) on the warm build cache, trap restored cleanly. FULL canonical run green FIRST PASS: backend 4388 (663s) / web 1336 (161 files) / e2e 86 (7.8m). Post-load probes: census 47/151 both DBs, P242 uq_filing_break_glass_one_active index present both DBs, vocab census intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=b6a59f9e — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId ledgersg.jesspete.shop, CSP connect-src correct, browser login → /dashboard/ + full reload stays, zero page errors. Docs updated to P242 execution reality. Uncommitted (docker docs + runner census-gate re-pin).
- P242 refresh executed (2026-12-18, instructed prune+wipe+rebuild+test): P236–P242 waves since the P235 rebuild (HEAD b6a59f9e; backend +175 to 4292, web +2 to 1316; schema v1.2.76 → v1.2.82 — five rungs: v1.2.77 journal-invariant backstop, v1.2.78 settlement ledger, v1.2.79 UEN claim, v1.2.80 filing break-glass, v1.2.82 index rider; the census MOVES 42/141 → 47/151 across the three register rungs). System prune FIRST (docker system prune -f + builder prune: 1.983GB reclaimed, disk 93% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb at v1.2.82 both DBs (census 47/151), images rebuilt. In-step: the runner's census gate still carried the stale 42/141 pair — re-pinned to 47/151 BEFORE the run (the initdb chain's 02-test-db.sh already expected 47/151 fail-closed); harness note — the first launch was SIGTERM'd by the shell tool's 600s timeout mid-web-export, relaunched detached (setsid) on the warm build cache, trap restored cleanly. FULL canonical run green FIRST PASS: backend 4388 (663s) / web 1336 (161 files) / e2e 86 (7.8m). Post-load probes: census 47/151 both DBs, P242 uq_filing_break_glass_one_active index present both DBs, vocab census intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=b6a59f9e — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId ledgersg.jesspete.shop, CSP connect-src correct, browser login → /dashboard/ + full reload stays, zero page errors. Docs updated to P242 execution reality. Uncommitted (docker docs + runner census-gate re-pin).- P254 refresh executed (2026-12-19, instructed prune+wipe+rebuild+test): P243–P254 waves since the P242 rebuild (HEAD 18d84a70; backend +139 to 4431, web +27 to 1343; schema v1.2.81 → v1.2.87 — six rungs incl. v1.2.86 session_revoke + v1.2.87 TOTP skipped_window_start; census MOVES 45/150 → 48/157). System prune first (39.57MB — the P242 post-prune had cleared the reclaimable set; disk holds 91%), volumes wiped → fresh initdb at v1.2.87 both DBs (census 48/157), images rebuilt. Run 1 read backend 4426/5-failed (web + e2e green), three causes fixed in-step: (1) SIX mypy errors over the tests-ratchet pin (3432), all at source — P251's two token_backend.decode sites (the file's cast("Token", …) house pattern), P253's unannotated _revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID), P254's E100 _rows assert-narrowing, coverage_service ×2 including a genuine RUNTIME bug (is_configured() called the @property bool → TypeError whenever a settings row existed; parens removed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner now shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (applied_by='manual', checksum = live file sha256; version+hash derived from the mounted schema file — the apply scripts' ON CONFLICT DO NOTHING cannot add the manual row beside the fresh-boot seed). Final FULL run ALL GREEN: backend 4431 (685s) / web 1343 (165 files) / e2e 86 (7.6m). Post-load probes: census 48/157 both DBs, stamp 1.2.87|manual|<live hash>, vocab intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=18d84a70 — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId correct, CSP correct, browser login → /dashboard/ + full reload stays, zero page errors. Launched detached (setsid) from the start. Docs updated to P254 execution reality. Uncommitted (docker docs + runner arming + 4 source fixes).
- P254 refresh executed (2026-12-19, instructed prune+wipe+rebuild+test): P243–P254 waves since the P242 rebuild (HEAD 18d84a70; backend +139 to 4431, web +27 to 1343; schema v1.2.81 → v1.2.87 — six rungs incl. v1.2.86 session_revoke + v1.2.87 TOTP skipped_window_start; census MOVES 45/150 → 48/157). System prune first (39.57MB — the P242 post-prune had cleared the reclaimable set; disk holds 91%), volumes wiped → fresh initdb at v1.2.87 both DBs (census 48/157), images rebuilt. Run 1 read backend 4426/5-failed (web + e2e green), three causes fixed in-step: (1) SIX mypy errors over the tests-ratchet pin (3432), all at source — P251's two token_backend.decode sites (the file's cast("Token", …) house pattern), P253's unannotated _revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID), P254's E100 _rows assert-narrowing, coverage_service ×2 including a genuine RUNTIME bug (is_configured() called the @property bool → TypeError whenever a settings row existed; parens removed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner now shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (applied_by='manual', checksum = live file sha256; version+hash derived from the mounted schema file — the apply scripts' ON CONFLICT DO NOTHING cannot add the manual row beside the fresh-boot seed). Final FULL run ALL GREEN: backend 4431 (685s) / web 1343 (165 files) / e2e 86 (7.6m). Post-load probes: census 48/157 both DBs, stamp 1.2.87|manual|<live hash>, vocab intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=18d84a70 — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId correct, CSP correct, browser login → /dashboard/ + full reload stays, zero page errors. Launched detached (setsid) from the start. Docs updated to P254 execution reality. Uncommitted (docker docs + runner arming + 4 source fixes).- P262 refresh executed (2026-12-19, instructed prune+wipe+rebuild+test): P255–P262 waves since the P254 rebuild (HEAD 82f5c378; backend +58 to 4489, web holds 1343; schema v1.2.87 HOLDS — no rung move, census HOLDS 48/157; the schema FILE's bytes moved — the P258 composite-FK constraint swap + the P259/P260 extraction-fence block relocations — so the ledger stamp re-armed to the new live sha256). System prune first (39.57MB — the P254 post-prune had cleared the reclaimable set; disk holds 91%), volumes wiped → fresh initdb at v1.2.87 both DBs (census 48/157), images rebuilt. FULL canonical run green FIRST PASS — no in-step defects: backend 4489 (670s) / web 1343 (165 files) / e2e 86 (8.4m). The P254 runner arming carried clean (p244 psql shim + ledger stamp both DBs). Post-load probes: census 48/157 both DBs, stamp 1.2.87|manual|3fb33ee8…, vocab intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=82f5c378 — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId correct, CSP correct, browser login → /dashboard/ + full reload stays, zero page errors. Launched detached (setsid). Docs updated to P262 execution reality. Uncommitted (docker docs + runner EXPECTED-label fix only).
- P226 (upstream, 2026-12-16 — the NEXT refresh's brief): the 2026-12-16 three-report wave landed schema rung v1.2.68 → v1.2.69 (the fiscal-year tenancy pair + the period/year pairing + the posting_txid lineage seal + the definer EXECUTE hygiene ×7 — the census HOLDS 42/141 but the rung's columns/constraints/privileges mean the next mirror refresh MUST wipe volumes: fresh initdb v1.2.69 both DBs; the compose inherits the new 02-test-db.sh definer probe through the ../apps/backend/docker-initdb mount). Backend +32 to 3911 (badge 5311). The runner gained the P226 evidence-log family (every suite tees COMPLETE output to docker/logs/<stamp>/*.log, failures print the failing-identity block + artifact path, an unwritable evidence log fails the run — the P225 refresh's "lost to the tail-3 truncation" class); the runner's expect-lines read 3911/1314/86 (badge 5311). The next refresh walks the standing procedure: builder prune, down -v, rebuild, the canonical run (expect the P226 gates in-mirror), the external seven-knob phase.

- P227 (upstream, 2026-12-16 — amends the NEXT refresh's brief): the fresh-eyes-audit wave landed schema rung v1.2.69 → v1.2.70 — FUNCTION-BODY ONLY (no new columns/constraints/policies; the census HOLDS 42/141): the §11c prevent_mutation posting_txid-immutability guard + the compute_f5_return OOS ordering fix + the CRITICAL fresh-load seal-clobber fix (the v1.2.68 rung's clock-body definition executed LAST on a fresh top-to-bottom load and silently clobbered the v1.2.69 txid seal — the canonical definition now lives in ONE place). The next refresh's fresh initdb at v1.2.70 lands the correct seal BY CONSTRUCTION; the initdb chain (02-test-db.sh) + the health contract (check_docker_health.py, orchestrator v2.14.0) gain the seal-body probe — the fresh load now ASSERTS the txid seal (posting_txid present, xact_start absent) alongside the definer-hygiene probe. Backend +36 to 3947 (badge 5347); the runner's expect-lines read 3947/1314/86. The standing wipe requirement from the P226 brief still applies (the v1.2.69 columns); the P227 gates (test_schema_ladder_order_p227.py + test_posting_txid_immutability_p227.py + the p148 flip) run in-mirror on the fresh volumes.




















- P226 (upstream, 2026-12-16 — the NEXT refresh's brief): the 2026-12-16 three-report wave landed schema rung v1.2.68 → v1.2.69 (the fiscal-year tenancy pair + the period/year pairing + the posting_txid lineage seal + the definer EXECUTE hygiene ×7 — the census HOLDS 42/141 but the rung's columns/constraints/privileges mean the next mirror refresh MUST wipe volumes: fresh initdb v1.2.69 both DBs; the compose inherits the new 02-test-db.sh definer probe through the ../apps/backend/docker-initdb mount). Backend +32 to 3911 (badge 5311). The runner gained the P226 evidence-log family (every suite tees COMPLETE output to docker/logs/<stamp>/*.log, failures print the failing-identity block + artifact path, an unwritable evidence log fails the run — the P225 refresh's "lost to the tail-3 truncation" class); the runner's expect-lines read 3911/1314/86 (badge 5311). The next refresh walks the standing procedure: builder prune, down -v, rebuild, the canonical run (expect the P226 gates in-mirror), the external seven-knob phase.

- P227 (upstream, 2026-12-16 — amends the NEXT refresh's brief): the fresh-eyes-audit wave landed schema rung v1.2.69 → v1.2.70 — FUNCTION-BODY ONLY (no new columns/constraints/policies; the census HOLDS 42/141): the §11c prevent_mutation posting_txid-immutability guard + the compute_f5_return OOS ordering fix + the CRITICAL fresh-load seal-clobber fix (the v1.2.68 rung's clock-body definition executed LAST on a fresh top-to-bottom load and silently clobbered the v1.2.69 txid seal — the canonical definition now lives in ONE place). The next refresh's fresh initdb at v1.2.70 lands the correct seal BY CONSTRUCTION; the initdb chain (02-test-db.sh) + the health contract (check_docker_health.py, orchestrator v2.14.0) gain the seal-body probe — the fresh load now ASSERTS the txid seal (posting_txid present, xact_start absent) alongside the definer-hygiene probe. Backend +36 to 3947 (badge 5347); the runner's expect-lines read 3947/1314/86. The standing wipe requirement from the P226 brief still applies (the v1.2.69 columns); the P227 gates (test_schema_ladder_order_p227.py + test_posting_txid_immutability_p227.py + the p148 flip) run in-mirror on the fresh volumes.

← Editdocker/z_sandbox_last_refresh_summary.md
2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).Relevant Files
Relevant Files- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4489/1343/86, census gate 48/157, p244 psql shim + ledger-stamp arming.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4431/1343/86, census gate 48/157, p244 psql shim + ledger-stamp arming.- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.
- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.- docker/env_settings_explained.md: env-var reference (P192 transcript capture + P193 knob table + P199 execution record).
- docker/env_settings_explained.md: env-var reference (P192 transcript capture + P193 knob table + P199 execution record).- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution record.
- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution record.- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs the five P193 knobs.
- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs the five P193 knobs.
$ cd /home/project/Ledger-SG; grep -n "Uncommitted (P254 refresh)" docker/z_sandbox_last_refresh_summary.md | cut -c1-80; grep -n "Current containers:" docker/z_sandbox_last_refresh_summary.md | cut -c1-120; grep -n "Census: framework" docker/z_sandbox_last_refresh_summa…
64:1. (none) — all requested work complete; await user direction. Uncommitted 
97:- Current containers: healthy in external configuration (P254-built images at 18d84a70, web NEXT_PUBLIC_API_URL=https
91:- Census: framework-exexcluding pg_class query = 48 objects / 157 policies both DBs at schema v1.2.87 (…v1.2.78 set
→Explored: 2 reads
← Editdocker/z_sandbox_last_refresh_summary.md
- (none)- (none)
BlockedBlocked
- (none)- (none)
Next MoveNext Move
1. (none) — all requested work complete; await user direction. Uncommitted (P254 refresh): docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs) + docker/run_z_sandbox_tests.sh (census header comment + p244 psql shim + ledger-stamp arming) + apps/backend/apps/core/services/auth_service.py (cast ×2) + apps/backend/apps/core/services/mfa_service.py (exclude_pk annotation) + apps/backend/apps/peppol/services/coverage_service.py (str(value) + is_configured property fix) + apps/backend/config/settings/production.py (E100 _rows narrowing) modified-unstaged; untracked docs/archive/* + cc1 untouched; no commit/push made by assistant. (The P242 set was committed by the owner/upstream.)1. (none) — all requested work complete; await user direction. Uncommitted (P262 refresh): docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs) + docker/run_z_sandbox_tests.sh (EXPECTED label P257 → P262) modified-unstaged; untracked docs/archive/* untouched; no commit/push made by assistant. (The P254 set — docs + runner arming + 4 source fixes — was committed by the owner/upstream and validated at P255.)
2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.

2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.
← Editdocker/z_sandbox_last_refresh_summary.md
- CORS execution reality (P200, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop set in the api container BINDS under development settings since 51fc0dfa (allow-all OFF when the knob is set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, the allowed origin is reflected exactly (verified live post-rebuild). The binding requires the rebuilt api image (baked /app copy); on a stale image the knob stays inert.- CORS execution reality (P200, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop set in the api container BINDS under development settings since 51fc0dfa (allow-all OFF when the knob is set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, the allowed origin is reflected exactly (verified live post-rebuild). The binding requires the rebuilt api image (baked /app copy); on a stale image the knob stays inert.
- Split-host reload closure (P205, supersedes the open limitation): Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop set externally → session_hint carries Domain=jesspete.shop (verified on the wire) → pre-flight silent refresh fires after full reload → login → reload stays /dashboard/ in BOTH CLI browsers. The HttpOnly refresh token stays host-only. Unset = host-only DX posture (the runner's plain legs).
- Split-host reload closure (P205, supersedes the open limitation): Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop set externally → session_hint carries Domain=jesspete.shop (verified on the wire) → pre-flight silent refresh fires after full reload → login → reload stays /dashboard/ in BOTH CLI browsers. The HttpOnly refresh token stays host-only. Unset = host-only DX posture (the runner's plain legs).- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = trio + additive short build_sha (token'd body adds audit_emit + breach_corpus); read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN; compose healthcheck sends X-Health-Token and stays healthy. Plain recreates without the env un-shrink the body and drop build_sha.
- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = trio + additive short build_sha (token'd body adds audit_emit + breach_corpus); read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN; compose healthcheck sends X-Health-Token and stays healthy. Plain recreates without the env un-shrink the body and drop build_sha.- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.
- Census: framework-exexcluding pg_class query = 48 objects / 157 policies both DBs at schema v1.2.87 (…v1.2.78 settlement ledger (→43/144), v1.2.79 UEN claim (→44/147), v1.2.80 filing break-glass (→45/150), v1.2.81 index rider (holds 45/150), the v1.2.82–v1.2.85 intervening rungs (→47/154 area, holds-class), v1.2.86 session_revoke (→48/157), v1.2.87 TOTP skipped_window_start ADD-COLUMN (holds 48/157) — the v1.2.87 version + census HOLD through P262 (the P258 composite-FK swap + P259/P260 block relocations moved file bytes only; the ledger stamp hash re-arms per refresh)); naive counts read higher after framework tables land. Initdb 02-test-db.sh expects 48/157 fail-closed; the runner gate reads 48/157 (upstream-bumped). WARNING (P205 lesson, re-learned P215): the census PAIR holds across ADD-COLUMN rungs — probe the rung COLUMNS, not just the count, to detect volume drift.
- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.- Host-disk doctrine (P215, README pitfall #23): the Docker root disk hit 100% mid-refresh (builder cache) → write-path-only transient 500s (register/confirm/outbox) while reads stayed green, then a DB checkpointer PANIC + clean crash-recovery. `docker builder prune -f` reclaimed 11.13GB. Check `df -h` on the Docker root before debugging any write-path 500; prune between refresh cycles.
- Census: framework-exexcluding pg_class query = 48 objects / 157 policies both DBs at schema v1.2.87 (…v1.2.78 settlement ledger (→43/144), v1.2.79 UEN claim (→44/147), v1.2.80 filing break-glass (→45/150), v1.2.81 index rider (holds 45/150), the v1.2.82–v1.2.85 intervening rungs (→47/154 area, holds-class), v1.2.86 session_revoke (→48/157), v1.2.87 TOTP skipped_window_start ADD-COLUMN (holds 48/157)); naive counts read higher after framework tables land. Initdb 02-test-db.sh expects 48/157 fail-closed; the runner gate reads 48/157 (upstream-bumped). WARNING (P205 lesson, re-learned P215): the census PAIR holds across ADD-COLUMN rungs — probe the rung COLUMNS, not just the count, to detect volume drift.- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).

- Host-disk doctrine (P215, README pitfall #23): the Docker root disk hit 100% mid-refresh (builder cache) → write-path-only transient 500s (register/confirm/outbox) while reads stayed green, then a DB checkpointer PANIC + clean crash-recovery. `docker builder prune -f` reclaimed 11.13GB. Check `df -h` on the Docker root before debugging any write-path 500; prune between refresh cycles.
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
← Editdocker/z_sandbox_last_refresh_summary.md
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.
- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.- Current containers: healthy in external configuration (P262-built images at 82f5c378, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=82f5c378 in public health (short 8-char form ungated, full form token'd) — volumes FRESH at v1.2.87 with demo substrate + ledger stamp armed; full matrix 4489/1343/86 green in-mirror this refresh, first pass). Screenshots: /tmp/opencode/ext-p235-agent-browser.png (+ priors).
- Current containers: healthy in external configuration (P254-built images at 18d84a70, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=18d84a70 in public health (short 8-char form ungated, full form token'd) — volumes FRESH at v1.2.87 with demo substrate + ledger stamp armed; full matrix 4431/1343/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p235-agent-browser.png (+ priors).- PIPESTATUS doctrine (P235): in a `cmd | tee log | tail` pipeline under `set -u`, capture codes in ONE expansion — `pipe_rcs=("${PIPESTATUS[@]}")` then index. Two sequential `${PIPESTATUS[n]}` expansions die on the second (the first assignment resets it). The runner's three suite sites carry the fix; grep `PIPESTATUS\[1\]` outside an array snapshot to catch regressions.
- PIPESTATUS doctrine (P235): in a `cmd | tee log | tail` pipeline under `set -u`, capture codes in ONE expansion — `pipe_rcs=("${PIPESTATUS[@]}")` then index. Two sequential `${PIPESTATUS[n]}` expansions die on the second (the first assignment resets it). The runner's three suite sites carry the fix; grep `PIPESTATUS\[1\]` outside an array snapshot to catch regressions.- Disk doctrine (P235): the prune cadence matters more than the per-cycle builder prune — a periodic `docker system prune -f` (containers/networks/dangling images/cache; volumes excluded) reclaimed 3.433GB this cycle (94% → 91%). Run it before a refresh when free space drops under ~12G; builds refill ~3GB per cycle regardless.
- Disk doctrine (P235): the prune cadence matters more than the per-cycle builder prune — a periodic `docker system prune -f` (containers/networks/dangling images/cache; volumes excluded) reclaimed 3.433GB this cycle (94% → 91%). Run it before a refresh when free space drops under ~12G; builds refill ~3GB per cycle regardless.- Forwarder doctrine (P225): the runner's start_forwarder must CONFIRM the relay is listening (bounded poll ≤15s) before pytest — a flat sleep races the bind under load and loopback-hardcoded gates (raw psycopg host=localhost, e.g. the p224 seal file) flake as connection-refused. The runner's pytest output is tail-3-truncated: an in-suite failure's name can be lost (one was, this refresh) — reproduce isolated with the relay confirmed up before theorizing.
- Forwarder doctrine (P225): the runner's start_forwarder must CONFIRM the relay is listening (bounded poll ≤15s) before pytest — a flat sleep races the bind under load and loopback-hardcoded gates (raw psycopg host=localhost, e.g. the p224 seal file) flake as connection-refused. The runner's pytest output is tail-3-truncated: an in-suite failure's name can be lost (one was, this refresh) — reproduce isolated with the relay confirmed up before theorizing.- Schema-defect doctrine (P221, README bug #4): a missing comma between adjacent string literals in a CHECK IN-list concatenates them across the newline — count-based gates (census, suite counts) stay green while the words vanish. After any rung that re-derives chk_event_log_action, diff the live pg_get_constraintdef word list against the file's final block; the file-wide adjacent-literal scan (line ending in a literal with no comma + next line starting with one) finds the class — intentional multi-line literals are the only benign hits.
- Schema-defect doctrine (P221, README bug #4): a missing comma between adjacent string literals in a CHECK IN-list concatenates them across the newline — count-based gates (census, suite counts) stay green while the words vanish. After any rung that re-derives chk_event_log_action, diff the live pg_get_constraintdef word list against the file's final block; the file-wide adjacent-literal scan (line ending in a literal with no comma + next line starting with one) finds the class — intentional multi-line literals are the only benign hits.

Verifying pins post-edit + final prune:
−1 command
$ cd /home/project/Ledger-SG; bash -n docker/run_z_sandbox_tests.sh && echo SYNTAX-OK; ln -sfn /opt/venv apps/backend/.venv; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTING…
(11 earlier lines)
 M docker/z-sandbox-tests-execution_SKILL.md
 M docker/z_sandbox_last_refresh_summary.md
z_sandbox_web Up About a minute (healthy)
z_sandbox_api Up About a minute (healthy)
z_sandbox_db Up 32 minutes (healthy)
z_sandbox_redis Up 32 minutes (healthy)
Done — pruned, wiped, rebuilt, ALL GREEN first pass at P262 (no in-step defects this cycle).
- Prune: pre-run system prune (39.57MB — prior post-prune had cleared the set) + post-run prune 1.16GB — closing at 91% / 14G free. Other projects' volumes untouched.
- Refresh: volumes wiped → fresh initdb at schema v1.2.87 (version + census HOLD at 48/157 from the prior load; the schema file's bytes moved in P255–P262 — P258 composite-FK swap, P259/P260 fence relocations — so the runner's ledger stamp re-armed to the new live hash 3fb33ee8…), images rebuilt from HEAD 82f5c378.
- FULL run: backend 4489 passed (670s) · web 1343 passed (165 files) · e2e 86 passed (8.4m) — ALL SELECTED SUITES GREEN. The P254 runner arming (p244 psql shim + ledger stamp) carried clean. Post-load: census 48/157 both DBs, stamp 1.2.87|manual|3fb33ee8…, demo login OK.
- External phase re-verified live: seven knobs (BUILD_SHA=82f5c378, fresh health token), CORS attacker-refused/allowed-exact, rpId, CSP, browser login → /dashboard/ + full reload stays, zero errors.
- Docs updated to P262 reality: docker/README.md, z-sandbox-tests-execution_SKILL.md, env_settings_explained.md, readme_cloudflare_tunnel_config.md, z_sandbox_last_refresh_summary.md + runner EXPECTED-label fix (P257 → P262) — 6 files modified-unstaged, no commit/push made. Parity/corpus pin gates re-run post-edit: 15/15 green.
