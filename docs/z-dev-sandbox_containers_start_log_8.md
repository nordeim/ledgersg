Test/demo account: demo@ledgersg.sg / demo1234pass — verified just now against the running stack: login succeeds, /auth/me/ returns the verified user ("Demo User", email_verified: true), and the membership row reads Ledger Demo Pte Ltd | Owner (the admin tier — there is no seeded non-admin account; admin here is role-based).
Sanity checks performed (this session, via agent-browser + curl)
Check	Result
https://ledgersg.jesspete.shop/ (web :3000 via tunnel)	HTTP 307 → login; CSP connect-src 'self' https://ledgersg-api.jesspete.shop correct
Your exact URL …/login/?redirect=%2Fdashboard%2F	Renders sign-in form (Email/Password/Sign In)
Login with demo@ledgersg.sg / demo1234pass	✅ Lands on /dashboard/ — redirect honoured, real data renders (GST Payable, F5 Breakdown, Outstanding Receivables, Cash on Hand, Revenue MTD/YTD, GST Threshold)
Full page reload after login	✅ Stays on /dashboard/ (session persists split-host)
Browser page errors	None
https://ledgersg-api.jesspete.shop/api/v1/health/ (API :8000 via tunnel)	✅ In-browser: {"status":"healthy","database":"connected","version":"1.0.0","build_sha":"aca87402…"} — the P225 build
Containers	All four z_sandbox_* healthy (db/redis up ~2h, api/web ~1h, external config intact)
One standing caveat, unchanged: this password is in the repo docs and the demo org is internet-reachable through the tunnel — fine for demo/testing, but rotate it and/or put Cloudflare Access in front before any real data goes near it.

---

P235 refresh (backend 4117, schema v1.2.76 — nine rungs up from the mirror's v1.2.68, so the wipe is mandatory; census still 42/141). Checking state before the prune/wipe:
−1 command, 1 thought
$ git log --oneline -12; echo ---STATUS---; git status --porcelain; echo ---MANIFEST---; python3 -c "import json;d=json.load(open('scripts/status_manifest.json'));print({k:d[k] for k in ('backend','web_unit','e2e','badge_total')})"; echo ---RUNNER---; grep -n "expect 411…
(53 earlier lines)
在 pytest 运行的同时，让我来阅读 P233 计划和技能目录。
现在让我查看用于代码审查辅助的技能目录。
Let me examine the three independent audit reports' finding structures.
The audit reports are structured as expected. Now let me start my fresh-eyes audit of the P234 changes. First, the AGENTS.md/PAD status-line question I noticed — "3441/3441 (tests)" vs the measured 3564.
Found a candidate finding: the status headers claim "3441/3441 (tests)" while session_473 records the measured truth as RED at 3564. Let me find the mypy ratchet tooling and run it.
The ratchet tooling is clear. Let me run the tests-tree mypy ratchet now (in background) to measure the current count, and check the pytest baseline progress.
Thought: 852ms
Reviewing disk usage and planning Docker prune commands while noting container prune affects other projects.
Waves P226–P235 landed upstream (schema v1.2.76, census holds). Disk at 94% — wiping our volumes, then a system-wide prune (containers/networks/dangling images/build cache; volumes of other projects untouched):
−1 command
$ sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compose -f docker/d…
(11 earlier lines)
/dev/sdb4       147G  126G   14G  91% /Home1
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          4         0         3.32GB    3.32GB (100%)
Containers      0         0         0B        0B
Local Volumes   19        0         343MB     343MB (100%)
Build Cache     27        0         2.282GB   0B
3.43GB reclaimed (disk 94% → 91%, 14G free). Running the full canonical procedure:
−1 command, 1 thought
$ bash docker/run_z_sandbox_tests.sh 2>&1 | tee /tmp/opencode/z-run-p235.log | tail -20; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"; df -h /Home1 | tail -1
(16 earlier lines)
FAILED tests/security/test_scripts_gate_honesty_p178.py::TestTheScriptsLintGateIsCleanP178::test_the_lint_scripts_gate_exits_zero
FAILED tests/security/test_scripts_tree_lint_p161.py::TestScriptsTreeLintP161::test_scripts_default_profile_zero_findings
================== 2 failed, 4115 passed in 599.84s (0:09:59) ==================
docker/run_z_sandbox_tests.sh: line 328: PIPESTATUS[1]: unbound variable
SCRIPT_EXIT=1
/dev/sdb4       147G  129G   11G  93% /Home1
Thought: 628ms
Investigating backend lint failures and a runner PIPESTATUS unbound variable bug with container ruff cache and script exit issues.
Backend read 4115/2-failed (both scripts-lint gates), and the runner itself then died on a PIPESTATUS[1] unbound-variable error before the web leg. Investigating all three:
+1 command, 1 thought
Runner bug identified: rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]} — the first assignment resets PIPESTATUS, so the second expansion dies under set -u (upstream tee-logging edit since my last run). All three suite sites affected. Now the two lint-gate failures in isolation:
−1 command
$ sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python -m pytest -q -p no:cacheprovider --…
(34 earlier lines)
E   assert 1 == 0
E    +  where 1 = CompletedProcess(args=['/opt/venv/bin/python', '-m', 'ruff', 'check', 'scripts/'], returncode=1, stdout='F541 [*] f-st...^^^\n   |\nhelp: Remove extraneous `f` prefix\n\nFound 4 errors.\n[*] 4 fixable with the `--fix` option.\n', stderr='').returncode
=========================== short test summary info ============================
FAILED tests/security/test_scripts_gate_honesty_p178.py::TestTheScriptsLintGateIsCleanP178::test_the_lint_scripts_gate_exits_zero
FAILED tests/security/test_scripts_tree_lint_p161.py::TestScriptsTreeLintP161::test_scripts_default_profile_zero_findings
============================== 2 failed in 0.54s ===============================
Both are genuine upstream defects: 4× F541 in the new scripts/verify-screenshots-session475.py. Fixing at source, plus the runner's PIPESTATUS capture at all three sites:
−2 commands, 2 edits
$ sed -n '40,50p' scripts/verify-screenshots-session475.py; echo ---SITES---; sed -n '338,344p' docker/run_z_sandbox_tests.sh; sed -n '460,468p' docker/run_z_sandbox_tests.sh
(19 earlier lines)
    -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \
    z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 \
      | tee "${E2E_LOG:-$LOG_DIR/e2e-full.log}" | tail -6
  rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}
  [ "$tee_rc" = 0 ] || { echo "FATAL: e2e evidence log unwritable" >&2; RESULTS+=("e2e: FAIL (evidence log)"); }
  [ "$rc" = 0 ] && RESULTS+=("e2e: PASS") || { RESULTS+=("e2e: FAIL (exit $rc)"); summarize_failures e2e-full "$rc"; }
← Editscripts/verify-screenshots-session475.py
known_pair = {"2820_reports_session475.png", "2821_trial_balance_session475.png"}known_pair = {"2820_reports_session475.png", "2821_trial_balance_session475.png"}
dups = {d: set(names) for d, names in hashes.items() if len(names) > 1}dups = {d: set(names) for d, names in hashes.items() if len(names) > 1}
for d, names in dups.items():for d, names in dups.items():
    assert names == known_pair, f"UNEXPECTED duplicate frames: {names}"    assert names == known_pair, f"UNEXPECTED duplicate frames: {names}"
print(f"\nVERIFIED: 11 non-blank frames — the session-475 set")print("\nVERIFIED: 11 non-blank frames — the session-475 set")
print(f"  balance-sheet vs trial-balance frames DISTINCT (tab clicks registered)")print("  balance-sheet vs trial-balance frames DISTINCT (tab clicks registered)")
print(f"  the one digest pair is the expected reports-default ≡ trial-balance pair")print("  the one digest pair is the expected reports-default ≡ trial-balance pair")
print(f"  every frame hash-matches the session-473 set (rendering stability post-P235)")print("  every frame hash-matches the session-473 set (rendering stability post-P235)")
← Editdocker/run_z_sandbox_tests.sh
    -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \    -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
    -e DJANGO_SETTINGS_MODULE=config.settings.testing \    -e DJANGO_SETTINGS_MODULE=config.settings.testing \
    -e RUFF_CACHE_DIR=/tmp/ruff-cache \    -e RUFF_CACHE_DIR=/tmp/ruff-cache \
    z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee "$LOG_DIR/backend-pytest.log" | tail -3    z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee "$LOG_DIR/backend-pytest.log" | tail -3
  rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}  pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  [ "$tee_rc" = 0 ] || { echo "FATAL: backend evidence log unwritable" >&2; RESULTS+=("backend: FAIL (evidence log)"); }
  [ "$tee_rc" = 0 ] || { echo "FATAL: backend evidence log unwritable" >&2; RESULTS+=("backend: FAIL (evidence log)"); }  [ "$rc" = 0 ] && RESULTS+=("backend: PASS") || { RESULTS+=("backend: FAIL (exit $rc)"); summarize_failures backend-pytest "$rc"; }
  [ "$rc" = 0 ] && RESULTS+=("backend: PASS") || { RESULTS+=("backend: FAIL (exit $rc)"); summarize_failures backend-pytest "$rc"; }fi
fi

 @@ -337,9 +337,9 @@
    'ln -sfn /repo/docs /docs; ls /docs/parity_fixtures/gst_parity_p152.json >/dev/null && echo "  parity fixture reachable"'    'ln -sfn /repo/docs /docs; ls /docs/parity_fixtures/gst_parity_p152.json >/dev/null && echo "  parity fixture reachable"'
  log "web suite — vitest from /app (expect 1314 passed)"  log "web suite — vitest from /app (expect 1314 passed)"
  set +e  set +e
  sudo docker exec -w /app z_sandbox_web npx vitest run 2>&1 | tee "$LOG_DIR/web-vitest.log" | tail -4  sudo docker exec -w /app z_sandbox_web npx vitest run 2>&1 | tee "$LOG_DIR/web-vitest.log" | tail -4
  rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}  pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  [ "$tee_rc" = 0 ] || { echo "FATAL: web evidence log unwritable" >&2; RESULTS+=("web: FAIL (evidence log)"); }
  [ "$tee_rc" = 0 ] || { echo "FATAL: web evidence log unwritable" >&2; RESULTS+=("web: FAIL (evidence log)"); }  [ "$rc" = 0 ] && RESULTS+=("web: PASS") || { RESULTS+=("web: FAIL (exit $rc)"); summarize_failures web-vitest "$rc"; }
  [ "$rc" = 0 ] && RESULTS+=("web: PASS") || { RESULTS+=("web: FAIL (exit $rc)"); summarize_failures web-vitest "$rc"; }fi

fi

 @@ -461,9 +461,9 @@
    -e E2E_FORCED_RESET_EMAIL="$FR_EMAIL" \    -e E2E_FORCED_RESET_EMAIL="$FR_EMAIL" \
    -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \    -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \
    z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 \    z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 \
      | tee "${E2E_LOG:-$LOG_DIR/e2e-full.log}" | tail -6      | tee "${E2E_LOG:-$LOG_DIR/e2e-full.log}" | tail -6
  rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}  pipe_rcs=("${PIPESTATUS[@]}"); rc=${pipe_rcs[0]}; tee_rc=${pipe_rcs[1]:-0}
  [ "$tee_rc" = 0 ] || { echo "FATAL: e2e evidence log unwritable" >&2; RESULTS+=("e2e: FAIL (evidence log)"); }
  [ "$tee_rc" = 0 ] || { echo "FATAL: e2e evidence log unwritable" >&2; RESULTS+=("e2e: FAIL (evidence log)"); }  [ "$rc" = 0 ] && RESULTS+=("e2e: PASS") || { RESULTS+=("e2e: FAIL (exit $rc)"); summarize_failures e2e-full "$rc"; }
  [ "$rc" = 0 ] && RESULTS+=("e2e: PASS") || { RESULTS+=("e2e: FAIL (exit $rc)"); summarize_failures e2e-full "$rc"; }
  log "e2e restore — plain api + web (corpus off, default API URL)"
  log "e2e restore — plain api + web (corpus off, default API URL)"
$ bash -n docker/run_z_sandbox_tests.sh && echo SYNTAX-OK; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache…
SYNTAX-OK
FAILED tests/security/test_scripts_gate_honesty_p178.py::TestTheScriptsLintGateIsCleanP178::test_the_lint_scripts_gate_exits_zero
========================= 1 failed, 1 passed in 0.35s ==========================
p161 green; the p178 honesty gate still fails on something else. Getting its traceback:
+2 commands, 2 thoughts
/opt/venv/bin/ruff exists — my isolated rerun failed only because the runner's trap had removed the .venv shim. The in-suite failure was the same F541 root cause (the gate runs ruff). Recreating the shim host-side to prove it:
+2 commands
E501s in the same script under the stricter gate profile. Getting the full finding list and fixing:
+4 commands
Only the two E501s remain. Wrapping both lines (behavior-identical):
−1 command, 1 edit
← Editscripts/verify-screenshots-session475.py
# both names); the deterministic post-reset substrate renders them# both names); the deterministic post-reset substrate renders them
# byte-identical. And the 475 frames hash-match the 473 set — the# byte-identical. And the 475 frames hash-match the 473 set — the
# strongest possible rendering-stability proof (the P235 seams changed# strongest possible rendering-stability proof (the P235 seams changed
# none of these surfaces' pixels).# none of these surfaces' pixels).
bs = hashlib.md5(Image.open(OUT / "2820_reports_balance_sheet_session475.png").convert("RGB").tobytes()).hexdigest()bs_path = OUT / "2820_reports_balance_sheet_session475.png"
tb = hashlib.md5(Image.open(OUT / "2821_trial_balance_session475.png").convert("RGB").tobytes()).hexdigest()

tb_path = OUT / "2821_trial_balance_session475.png"


assert bs != tb, "BLANK TAB CLICK: balance sheet frame pixel-duplicates the trial balance frame"bs = hashlib.md5(Image.open(bs_path).convert("RGB").tobytes()).hexdigest()
known_pair = {"2820_reports_session475.png", "2821_trial_balance_session475.png"}tb = hashlib.md5(Image.open(tb_path).convert("RGB").tobytes()).hexdigest()
dups = {d: set(names) for d, names in hashes.items() if len(names) > 1}assert bs != tb, "BLANK TAB CLICK: balance sheet frame pixel-duplicates the trial balance frame"
for d, names in dups.items():known_pair = {"2820_reports_session475.png", "2821_trial_balance_session475.png"}
dups = {d: set(names) for d, names in hashes.items() if len(names) > 1}
for d, names in dups.items():
$ ln -sfn /opt/venv apps/backend/.venv; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api pyth…
FAILED tests/security/test_scripts_gate_honesty_p178.py::TestTheScriptsLintGateIsCleanP178::test_the_lint_scripts_gate_exits_zero
========================= 1 failed, 5 passed in 0.37s ==========================
SHIM-REMOVED
RUNNER-SYNTAX-OK
More findings elsewhere in scripts/ under that selector. Listing them all:
+1 command
One I001 import-order finding left in the same file. Fixing:
−1 command, 1 edit
← Editscripts/verify-screenshots-session475.py
#!/usr/bin/env python3#!/usr/bin/env python3
"""P235: verify the session-475 screenshot set — non-empty, non-blank,"""P235: verify the session-475 screenshot set — non-empty, non-blank,
distinct frames (the P225/P227 pixel-check doctrine)."""distinct frames (the P225/P227 pixel-check doctrine)."""
import hashlib
from pathlib import Pathfrom pathlib import Path

from PIL import Imagefrom PIL import Image
import hashlib

OUT = Path("/home/z/my-project/ledgersg/docs/screenshots")OUT = Path("/home/z/my-project/ledgersg/docs/screenshots")
files = sorted(OUT.glob("28*_session475.png"))files = sorted(OUT.glob("28*_session475.png"))
assert len(files) == 11, f"expected 11 frames, found {len(files)}"assert len(files) == 11, f"expected 11 frames, found {len(files)}"
$ ln -sfn /opt/venv apps/backend/.venv; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api pyth…
============================== 6 passed in 0.31s ===============================
SHIM-REMOVED
Both lint gates green. Full runner re-run (the PIPESTATUS fix also unblocks the web/e2e legs that never ran):
−1 command
$ bash docker/run_z_sandbox_tests.sh 2>&1 | tee /tmp/opencode/z-run-p235b.log | tail -22; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"; df -h /Home1 | tail -1
(18 earlier lines)
z_sandbox_api     Up 39 seconds (healthy)
z_sandbox_db      Up 39 minutes (healthy)
z_sandbox_redis   Up 39 minutes (healthy)
ALL SELECTED SUITES GREEN
SCRIPT_EXIT=0
/dev/sdb4       147G  128G   12G  92% /Home1
ALL SELECTED SUITES GREEN. Capturing figures and verifying the v1.2.76 objects, then the external phase:
+4 commands
External surface green. Updating docs to the P235 reality:
+4 commands, 10 edits
Final verification:
+1 command
Done — pruned, wiped, rebuilt, ALL GREEN
Prune (per your instruction): docker system prune -f + builder prune reclaimed 3.433GB (stopped containers, dangling images, unused networks, build cache — other projects' volumes untouched). Disk went 94% → 91% (14G free); the rebuild refilled ~3GB, closing at 93% / 11G free.
Refresh shape: volumes wiped → fresh initdb at schema v1.2.76 (nine rungs above the mirror's prior v1.2.68 load — F7 supersession/F8 route/trigger family, P229 revocation cutoff, P235 tombstone backstop; census holds 42/141 both DBs), images rebuilt from HEAD a19e9a7e. Final FULL run: backend 4117 passed (606s) · web 1314 passed · e2e 86 passed (7.9m) — ALL SELECTED SUITES GREEN. External phase re-applied and re-verified (seven knobs, BUILD_SHA=a19e9a7e, CORS/health/rpId/CSP green, browser login + reload-survives, zero errors).
Run 1 exposed two defects, both fixed in-step:
1. Upstream lint findings in the new scripts/verify-screenshots-session475.py — F541 ×4 + E501 ×2 + I001, red on both scripts gates (p161 default profile + p178 selector). Fixed at source, behavior-identical.
2. A runner bug that would have killed every future run: the upstream tee-logging capture rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]} dies under set -u — the first assignment is itself a command and resets PIPESTATUS, so [1] is unbound. The script died after the backend leg; web/e2e never ran. Fixed at all three suite sites (one-expansion array snapshot). This one matters beyond this refresh — worth knowing it was latent in the runner since that upstream edit.
Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact, parity + vocab gates 17/17 in-mirror.
Uncommitted: 5 docker docs + docker/run_z_sandbox_tests.sh (PIPESTATUS fix) + scripts/verify-screenshots-session475.py (lint fix). Standing note: builds refill ~3GB/cycle — run the system prune whenever free space drops under ~12G.

---

Same drill as last time — verifying live against the current P235 stack:
−4 commands
$ echo ---WEB-ROOT---; curl -sI -m 20 https://ledgersg.jesspete.shop/ | head -3; curl -sI -m 20 https://ledgersg.jesspete.shop/ | grep -i '^content-security-policy' | grep -o 'connect-src[^;]*'; echo ---API-HEALTH---; curl -s -m 20 https://ledgersg-api.jesspete.shop/api/…
(7 earlier lines)
---CONTAINERS---
z_sandbox_web Up 22 minutes (healthy)
z_sandbox_api Up 22 minutes (healthy)
z_sandbox_db Up About an hour (healthy)
z_sandbox_redis Up About an hour (healthy)
Ledger Demo Pte Ltd|Owner
$ agent-browser --session sanityp235 open "https://ledgersg.jesspete.shop/login/?redirect=%2Fdashboard%2F" 2>&1 | grep -v "Chrome 159" | head -2; agent-browser --session sanityp235 wait 3000 >/dev/null 2>&1; agent-browser --session sanityp235 snapshot -i 2>&1 | grep -E '…
[agent-browser] launched browser
✓ LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs
- heading "LEDGERSG" [level=1, ref=e2]
- textbox "Email" [required, ref=e7]
- textbox "Password" [required, ref=e8]
- button "Sign In" [ref=e3]
$ agent-browser --session sanityp235 fill @e7 "demo@ledgersg.sg" >/dev/null 2>&1; agent-browser --session sanityp235 fill @e8 "demo1234pass" >/dev/null 2>&1; agent-browser --session sanityp235 click @e3 >/dev/null 2>&1; agent-browser --session sanityp235 wait 4000 >/dev/…
(8 earlier lines)
- heading "GST Threshold" [level=3, ref=e25]
---RELOAD---
https://ledgersg.jesspete.shop/dashboard/
- heading "Command Center" [level=1, ref=e47]
---ERRORS---
✓ Browser closed
$ agent-browser --session sanityapi235 open "https://ledgersg-api.jesspete.shop/api/v1/health/" 2>&1 | grep -v "Chrome 159" | head -2; agent-browser --session sanityapi235 wait 2500 >/dev/null 2>&1; agent-browser --session sanityapi235 snapshot 2>&1 | grep "StaticText" |…
[agent-browser] launched browser
✓ 
- StaticText "{\"status\": \"healthy\", \"database\": \"connected\", \"version\": \"1.0.0\", \"build_sha\": \"a19e9a7ef3bfaf156a1709349b049f657627f70f\"}"
    - StaticText "Pretty-print"
✓ Browser closed
me: Demo User | verified: True
Confirmed live — yes, still demo@ledgersg.sg / demo1234pass
Verified just now against the current P235 stack (fresh volumes at schema v1.2.76): the membership row reads Ledger Demo Pte Ltd | Owner, and /auth/me/ returns "Demo User", email_verified: true.
Sanity checks performed (this session, via agent-browser + curl)
Check	Result
https://ledgersg.jesspete.shop/ (web :3000 via tunnel)	HTTP 307 → login; CSP connect-src 'self' https://ledgersg-api.jesspete.shop correct
Your exact URL …/login/?redirect=%2Fdashboard%2F	Renders sign-in form (Email / Password / Sign In)
Login with demo@ledgersg.sg / demo1234pass	✅ Lands on /dashboard/ — Command Center with real data (GST Payable, F5 Breakdown, Outstanding Receivables, Cash on Hand, Revenue MTD/YTD, GST Threshold)
Full page reload after login	✅ Stays on /dashboard/ (split-host session persists)
Browser page errors	None
https://ledgersg-api.jesspete.shop/api/v1/health/ (API :8000 via tunnel)	✅ In-browser: {"status":"healthy","database":"connected","version":"1.0.0","build_sha":"a19e9a7e…"} — the P235 build
Containers	All four z_sandbox_* healthy (db/redis ~1h, api/web ~22m, external config intact)
Same standing caveat as before: this credential is in the repo docs and the demo org is internet-reachable via the tunnel — fine for demo/testing, but rotate it and/or gate with Cloudflare Access before real data.

---

Done — pruned, wiped, rebuilt, ALL GREEN
Prune (per your instruction): docker system prune -f + builder prune reclaimed 3.433GB (stopped containers, dangling images, unused networks, build cache — other projects' volumes untouched). Disk went 94% → 91% (14G free); the rebuild refilled ~3GB, closing at 93% / 11G free.
Refresh shape: volumes wiped → fresh initdb at schema v1.2.76 (nine rungs above the mirror's prior v1.2.68 load — F7 supersession/F8 route/trigger family, P229 revocation cutoff, P235 tombstone backstop; census holds 42/141 both DBs), images rebuilt from HEAD a19e9a7e. Final FULL run: backend 4117 passed (606s) · web 1314 passed · e2e 86 passed (7.9m) — ALL SELECTED SUITES GREEN. External phase re-applied and re-verified (seven knobs, BUILD_SHA=a19e9a7e, CORS/health/rpId/CSP green, browser login + reload-survives, zero errors).
Run 1 exposed two defects, both fixed in-step:
1. Upstream lint findings in the new scripts/verify-screenshots-session475.py — F541 ×4 + E501 ×2 + I001, red on both scripts gates (p161 default profile + p178 selector). Fixed at source, behavior-identical.
2. A runner bug that would have killed every future run: the upstream tee-logging capture rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]} dies under set -u — the first assignment is itself a command and resets PIPESTATUS, so [1] is unbound. The script died after the backend leg; web/e2e never ran. Fixed at all three suite sites (one-expansion array snapshot). This one matters beyond this refresh — worth knowing it was latent in the runner since that upstream edit.
Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact, parity + vocab gates 17/17 in-mirror.
Uncommitted: 5 docker docs + docker/run_z_sandbox_tests.sh (PIPESTATUS fix) + scripts/verify-screenshots-session475.py (lint fix). Standing note: builds refill ~3GB/cycle — run the system prune whenever free space drops under ~12G.

---

Objective
- Keep the z-dev-sandbox Docker mirror (docker/docker-compose-z-dev-sandbox.yml) current with the codebase, rebuild/test/external-verify it, and keep docker/README.md, docker/run_z_sandbox_tests.sh, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, and docker/z_sandbox_last_refresh_summary.md matching execution reality.
- Publish the mirror externally via Cloudflare Tunnel (https://ledgersg.jesspete.shop/ → web :3000, https://ledgersg-api.jesspete.shop/ → api :8000) and sanity-check/harden it per the P193 tunnel checklist.
Requirements
- All Docker commands use sudo docker <commands> syntax; compose calls via sudo env … docker compose ….
- Dev secrets: Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef, Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change, Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION (dev parity, required by 13 RLS tests), Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password.
- Suite-count expectations are manifest-driven: read scripts/status_manifest.json at run time, never hardcode (parity gate test_z_sandbox_count_parity_p178.py pins README totals row + runner expect-lines only — headings/comments/labels drift invisibly and must be checked manually).
- Schema-rung drift → wipe volumes (down -v) + fresh initdb, never in-place multi-rung patching; probe rung COLUMNS/objects, not just the census pair (42/141 holds across ADD-COLUMN rungs and hides drift).
- Include docker prune/purge to free disk space on refresh (user instruction at P235).
Decisions
- Mirror carries P170 repo mounts: api ../:/repo:ro + ../scripts:/repo-scripts:ro, web ../:/repo:ro; dev servers serve the baked /app copy, backend suite runs from /repo/apps/backend, web suite from /app — so any prod-code or web-test change forces an image rebuild; schema-rung change forces a volume wipe.
- Backend pytest runs from /repo/apps/backend with -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=$Z_SANDBOX_DB_PASSWORD -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache and -p no:cacheprovider.
- docker/z-sandbox-loopback-forwarder.py (stdlib TCP relay) bridges container loopback: 127.0.0.1:5432→db:5432 plain, 6379→redis:6379 with one-shot AUTH injection consuming +OK, optional LOOPBACK_HTTP=1 for 8000→api:8000; start_forwarder polls until listening (≤15s) — a flat sleep 2 races the bind under load (P225 doctrine).
- E2E browser topology pinned to localhost everywhere (web recreated NEXT_PUBLIC_API_URL=http://localhost:8000, HTTP relay in web, E2E_API_URL=http://localhost:8000, PLAYWRIGHT_BASE_URL unset); 127.0.0.1 variant rejected (breaks WebAuthn RP-id + cookie-host visibility).
- External CSP fix is runtime-only: recreate web with NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop (bundle API_BASE_URL and CSP connect-src 'self' ${apiUrl} in apps/web/src/lib/csp.ts via src/proxy.ts both read that env at dev-server start).
- P193 tunnel knobs applied live (values below); P201/P202 added two more compose knobs applied at the P205 refresh and re-verified ever since: Z_SANDBOX_BUILD_SHA (export git rev-parse HEAD at refresh invocations; public health self-reports additive build_sha) and Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop (closes the split-host reload bounce).
- Runner-only fixes rather than app-script changes for mirror substrate arming: stream docker logs for the P197 verify token; skip bootstrap when demo login + substrate documents already exist; email-verify the forced-reset pair like the native runner.
- P215 runner hardening: census move-aside covers named owner root files; FR mint retries register ×3 + confirm ×3 (same identity/token — an unhandled-exception 500 rolls back, so retry is safe); disposable register+confirm warm-up smoke before the e2e leg absorbs the post-recreate transient window.
- Mirror-found app bugs fixed at source: P170 email-invitation claim 404 + membership accept 500 (GUC pins); P199 register accept-panel wrong-session flip (email-match guard in register-form.tsx, native guard row added at P200); P221 missing-comma audit-vocabulary defect (README bug #4) + outgrown guide-window pin; P225 poster sprint-surface re-aim (P224→P225); P235 upstream scripts-lint findings (F541/E501/I001 in scripts/verify-screenshots-session475.py).
- Host-disk doctrine (P215/P235, README pitfall #23): check df -h on the Docker root before debugging any write-path 500; run docker system prune -f (containers/networks/dangling images/build cache; volumes excluded) before a refresh when free space drops under ~12G — builds refill ~3GB per cycle regardless; per-cycle builder prune -f alone no longer offsets growth.
- PIPESTATUS doctrine (P235): in a cmd | tee log | tail pipeline under set -u, capture codes in ONE expansion — pipe_rcs=("${PIPESTATUS[@]}") then index; two sequential ${PIPESTATUS[n]} expansions die on the second (the first assignment resets it). Fixed at all three runner suite sites.
Work State
Completed
- Mirror built/test-green through successive refreshes: P170 mounts/forwarder/census move-aside/.venv shim/RUFF_CACHE_DIR; P178 run 3022/1119/86; P192 run 3200/1237/86 (fresh volumes v1.2.52, census 41/137); P199 run 3449/1278/86 (fresh volumes v1.2.57, census 42/141 both DBs) — backend 516s, web 171s, e2e 8.9m, ALL SELECTED SUITES GREEN.
- P199 refresh also fixed the register-panel bug at source and three runner substrate-arming gaps (pitfalls #21/#22); docs landed as e0bd9436.
- P200 evaluation + targeted rebuild (2026-12-12): images rebuilt on HELD v1.2.57 volumes (no rung/deps/compose change — no wipe); CORS module 2/2 + parity gate 6/6 (backend, /repo), register-claim 6/6 (web, baked /app); external CORS flip proven live (attacker refused); docs landed as f9b240e6.
- P205 refresh (2026-12-13): volumes WIPED (v1.2.57 → v1.2.61), images rebuilt, FULL canonical run green in-mirror 3594/1312/86 (backend 506s, e2e 9.0m); Z_SANDBOX_BUILD_SHA + Z_SANDBOX_SESSION_HINT_DOMAIN applied externally — split-host reload bounce CLOSED live in both CLI browsers. Docs committed by owner.
- P215 refresh (2026-12-14, instructed wipe+rebuild+test): volumes WIPED → fresh initdb at schema v1.2.65 both DBs (census 42/141), images rebuilt from HEAD 5ed53f1c (P206–P215 code + Django 6.0.11), FULL canonical run green in-mirror: backend 3777 passed (513s), web 1314 passed, e2e 86 passed (7.9m). Incident root-caused LIVE to the host disk at 100% (builder cache 13.4GB; DB checkpointer PANIC No space left on device + one clean crash-recovery, substrate intact); docker builder prune -f reclaimed 11.13GB. External phase re-verified live (CORS, health + build_sha, rpId, CSP, demo login → /dashboard/, full reload stays). Docs committed by owner.
- P216 refresh (2026-12-15, instructed wipe+rebuild+test): volumes WIPED (fresh initdb, same v1.2.65 rung — P216 added no rung), builder pruned pre-emptively (793.8MB), images rebuilt from HEAD 508d838c, FULL run green FIRST PASS: backend 3791 (531s) / web 1314 / e2e 86 (7.7m). Post-run trap defect found+fixed (cleanup -e never restores moved-aside relative symlinks → -e || -L). Docs committed by owner.
- P221 refresh (2026-12-15, instructed wipe+rebuild+test): volumes WIPED → fresh initdb at v1.2.67 (P220 FUNCTION-only + P221 ADD-COLUMN rungs; census 42/141), images rebuilt from HEAD 3622aa4d, backend 3791 → 3842. FIRST RUN EXPOSED TWO GENUINE AT-HEAD DEFECTS, both fixed at source: (1) README bug #4 — missing comma at database_schema.sql:8683 made Postgres concatenate 'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED' into one bogus CHECK word; both audit emits failed-swallowed (silent row loss in prod; 36 test failures via txn poisoning on fresh load); (2) p207 guide sweep-note 5000-byte window outgrown (P214 at byte 5544 → widened 6000). Post-fix second wipe: backend 3842 (511s; one p186 timing flake, 3/3 isolated + clean leg re-run) / web 1314 / e2e 86 (7.4m) ALL GREEN. Docs + fixes committed by owner as ea8dde5f.
- P222 refresh (2026-12-15, instructed wipe+rebuild+test): volumes WIPED (fresh initdb, same v1.2.67 — P222 file-internal, no rung), images rebuilt from HEAD bb420eb8, backend 3842 → 3853, FULL run green FIRST PASS: backend 3853 (511s) / web 1314 / e2e 86 (7.8m). Upstream P222 closed the bug #4 CLASS (gate found six MORE latent comma sites in intermediate vocabulary blocks; all fixed file-internally); mirror fresh-load census verified 39 words / 0 merged both DBs. Docs committed by owner.
- P225 refresh (2026-12-16, instructed wipe+rebuild+test): volumes WIPED → fresh initdb at v1.2.68 (P224 journal INSERT-seal rung; census 42/141), images rebuilt from HEAD aca87402, backend 3853 → 3879. Run 1 read 3876/3-failed: poster sprint surfaces still P224 (fixed at source in docs/ledgersg_poster.html) + forwarder-start race on the p224 T11 seal row (runner hardened to bounded listen-wait). Leg re-run clean: backend 3879 (532s) / web 1314 / e2e 86 (7.6m). Docs committed by owner.
- P235 refresh (2026-12-17, instructed prune+wipe+rebuild+test): system prune first (docker system prune -f + builder prune: 3.433GB reclaimed, disk 94% → 91%; other projects' volumes untouched), volumes WIPED → fresh initdb at v1.2.76 (nine rungs above prior mirror load; census 42/141 both DBs), images rebuilt from HEAD a19e9a7e (P226–P235 waves; backend 3879 → 4117). Run 1 exposed two defects, both fixed in-step: (1) upstream lint findings in scripts/verify-screenshots-session475.py (F541 ×4 + E501 ×2 + I001 — p161/p178 scripts gates; behavior-identical source fix); (2) runner PIPESTATUS bug — upstream tee-logging capture rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]} dies under set -u, killing the script after the backend leg (web/e2e never ran); fixed at all three sites (one-expansion array snapshot). Final FULL run ALL GREEN: backend 4117 (606s) / web 1314 / e2e 86 (7.9m). Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact, parity+vocab gates 17/17 in-mirror. External phase re-verified live (seven knobs, CORS/health/rpId/CSP green, browser login + reload-survives, zero errors).
- Demo-account sanity checks re-performed live at P225 (2026-12-15) and P235 (2026-12-16) via agent-browser on the exact URL https://ledgersg.jesspete.shop/login/?redirect=%2Fdashboard%2F: login as demo@ledgersg.sg / demo1234pass lands on /dashboard/ with real data, full reload keeps the session, zero page errors; API hostname health verified in-browser; DB membership row = Ledger Demo Pte Ltd|Owner.
- Current manifest counts: backend 4117, web 1314, e2e 86, badge 5517 (scripts/status_manifest.json).
Active
- (none)
Blocked
- (none)
Next Move
1. (none) — all requested work complete; await user direction. Uncommitted (P235 refresh): docker/README.md, docker/run_z_sandbox_tests.sh (PIPESTATUS fix), docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md, scripts/verify-screenshots-session475.py (lint fix) modified-unstaged; untracked owner working files (docs/archive/* incl. pp1) untouched; no commit/push made by assistant. (All prior refresh sets committed by owner, latest ea8dde5f era onward.)
2. Optional follow-ups awaiting user decision: commit the P235 changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (single-hostname routing now optional topology hygiene only — reload persistence is closed via the hint-domain knob); disk watch — reclaimed 3.433GB at P235 but builds refill ~3GB/cycle, disk closed at 93% (11G free).
Relevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23 (incl. #23 host-disk-full), external tunnel section, seven knobs, bugs #1–4, verification checklist, split-host limitation marked CLOSED.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4117/1314/86, census gate 42/141, FR retries + warm-up smoke + census file move-aside + forwarder listen-wait + PIPESTATUS one-expansion capture.
- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and executed-refresh paragraphs (P200/P205/P215/P216/P221/P222/P225/P235).
- docker/env_settings_explained.md: env-var reference (P192 transcript + P193 knob table + P200/P205/P215/P216/P221/P222/P225/P235 execution addenda).
- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution addenda (CORS closed, reload closure, build provenance, bug #4).
- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs seven knobs (P193 five + LEDGERSG_BUILD_SHA + SESSION_HINT_COOKIE_DOMAIN).
- docker/z_sandbox_last_refresh_summary.md: prior-session summary doc, updated through the P235 refresh (counts, census/rungs, disk + PIPESTATUS doctrines, current containers).
- docker/z-sandbox-loopback-forwarder.py: loopback relays (5432→db, 6379→redis AUTH injection, optional 8000→api).
- apps/backend/database_schema.sql line 8683: P221 missing-comma fix site (now comma-clean across all seven vocabulary blocks per the P222 gate).
- apps/backend/tests/test_api_guide_routes_p207.py: guide sweep-note window widened 5000→6000 at P221 (upstream widened again to 8000 at P223-cont).
- apps/backend/tests/security/test_audit_vocab_live_census_p222.py: upstream regression gate for the bug #4 class (adjacent-literal scanner + live word census); passes in-mirror.
- apps/web/src/app/(auth)/register/register-form.tsx: P199 fix site — showAcceptPanel email-match guard, accept-panel copy uses user?.email (P200 native guard row in its __tests__).
- apps/backend/apps/core/services/email_invitation_service.py: P170 claim fix — bare fetch + GUC pin before joined reads/writes.
- apps/backend/apps/core/services/membership_service.py: P170 accept fix — GUC pin before membership.save(update_fields=[...]).
- apps/backend/config/settings/development.py: P200 Leg A — CORS_ALLOW_ALL_ORIGINS = not _cors_config("CORS_ALLOWED_ORIGINS", default="") (knob binds in dev; unset keeps DX allow-all).
- apps/backend/apps/core/views/_refresh_cookie.py: session_hint honors SESSION_HINT_COOKIE_DOMAIN (P202); refresh cookie stays host-only HttpOnly.
- apps/web/src/lib/csp.ts + apps/web/src/proxy.ts + apps/web/src/lib/api-client.ts: CSP connect-src 'self' ${apiUrl}; session-evidence/silent-refresh logic (hasSessionEvidence).
- scripts/status_manifest.json: live expected counts (4117/1314/86, badge 5517 at last read).
- scripts/bootstrap_demo_substrate_session40.sh: demo substrate seeder (verify step reads ${E2E_BACKEND_LOG:-/tmp/backend.log}).
- scripts/verify-screenshots-session475.py: P235 lint-fix site (F541/E501/I001 removed, behavior-identical).
Important Context
- Credentials (verified live repeatedly, incl. P225 and P235 sanity rounds): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*, probe-* from refresh diagnostics) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.
- Session lifetimes (live-decoded): mirror runs config.settings.development → access 60 min, refresh 30 days sliding (cookie Max-Age=2592000, HttpOnly, Path=/api/v1/auth/, SameSite=Lax, no Secure under DEBUG). Production settings (base.py): 15 min / 7 days. No idle/inactivity logout exists; open-tab sessions silently refresh on 401 (api-client.ts hasSessionEvidence via in-memory token) and effectively never time out.
- Split-host reload: CLOSED since the P205 refresh via Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop — session_hint carries Domain=jesspete.shop (verified on the wire), web-host JS sees the marker, pre-flight silent refresh fires after full reload; verified in both CLI browsers at P205/P215/P216/P221/P222/P225/P235 (login → reload stays /dashboard/). The HttpOnly refresh token stays host-only on the API hostname. Unset = host-only DX posture (runner plain legs).
- CORS execution reality (P200+, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop BINDS under development settings (allow-all OFF when set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, allowed origin reflected exactly (re-verified live at P235). Binding requires the rebuilt api image (baked /app copy).
- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = status/connectivity/version trio + additive build_sha when Z_SANDBOX_BUILD_SHA exported; token'd body adds audit_emit + breach_corpus; read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN. Plain recreates without the env un-shrink the body and drop build_sha.
- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.
- Census: framework-excluding pg_class query = 42 objects / 141 policies both DBs at schema v1.2.76 (…v1.2.62–v1.2.65 P206–P211 rungs, v1.2.66 P220 FUNCTION-only, v1.2.67 P221 IGDS evidence ADD-COLUMN×3+CHECK, v1.2.68 P224 journal-insert seal (3 composite FKs + trg_journal_line_insert_seal), …v1.2.73–v1.2.76 P231/P233/P235 F7-lineage/trigger/revocation-cutoff/tombstone arms — all ADD-COLUMN/CONSTRAINT/FUNCTION/TRIGGER class, pair holds). Initdb 02-test-db.sh expects 42/141 fail-closed and (since P223-cont, inherited by the mirror) verifies the audit-writer truth pair at first boot. 9 beat rows seeded.
- Bug #4 doctrine (P221→P222, README bug #4): a missing comma between adjacent string literals in a CHECK IN-list concatenates them across the newline — count-based gates (census, suite counts) stay green while the words vanish; every affected emit CHECK-fails, swallowed fail-open (silent audit-row loss in prod, txn poisoning in tests). The P222 gate (test_audit_vocab_live_census_p222.py) is the authority; the mirror's own narrower adjacent-literal scan missed six intermediate-block sites the gate caught. After any rung that re-derives chk_event_log_action, diff the live pg_get_constraintdef word list against the file's final block.
- Substrate/email channel doctrine (pitfalls #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op within the re-mint guard) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD (the mirror runner does this internally; P215 added retries + warm-up smoke around the register/confirm channel).
- Host-disk doctrine (pitfall #23, P215/P235): the Docker root disk (/Home1) cycles toward full between refreshes (builder cache + stale images) → write-path-only transient 500s (register/confirm/outbox) while reads stayed green at P215 (100%, DB checkpointer PANIC + clean crash-recovery, substrate intact; builder prune reclaimed 11.13GB). At P235 a docker system prune -f reclaimed 3.433GB (94% → 91%) pre-emptively; the rebuild refilled ~3GB (closed 93%, 11G free). Check df -h before debugging write-path 500s; prune when free space drops under ~12G.
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class). Known backend flakes: p186 reminder-outbox timing (re-proven in isolation repeatedly, e.g. P221/P216); loopback-forwarder start race on raw-psycopg gates (p224 seal file) — mitigated by the bounded listen-wait (P225).
- Runner output truncation caveat: the runner pipes pytest through tail -3, so in-suite failure names can be lost (one unnamed failure at P225 run 1) — reproduce isolated with the forwarder confirmed listening before theorizing. The tee-logging evidence capture (upstream edit, P226–P235 era) introduced the PIPESTATUS bug fixed at P235.
- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel. Note: launching the runner via nohup & from a short-lived shell left its trap-restore undone once (root files stayed in the backup dir) — foreground runs are the documented form.
- Current containers: healthy in external configuration (P235-built images at a19e9a7e, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set with CORS binding + hint-domain closure live + build_sha in public health, volumes FRESH at v1.2.76 with demo substrate complete). Screenshots: /tmp/opencode/ext-p235-agent-browser.png (+ ext-p199/ext-p200/ext-p205/ext-p215/ext-p216/ext-p221/ext-p222/ext-p225 priors).
- Env-var roles (for down -v-style commands): all four Z_SANDBOX_* secrets are interpolation-guard-required (:?) but functionally inert for down; on up: SECRET_KEY→Django/SimpleJWT HS256 signing, DB_PASSWORD→Postgres superuser bootstrap (empty-volume only), APP_PASSWORD→ledgersg_app role via 03-app-role.sh + api serving DSN (first-boot only, dev parity CHANGE_ME_IN_PRODUCTION), REDIS_PASSWORD→redis --requirepass + api REDIS_URL cache/broker.
- Untracked owner working files at repo root (symlinks into docs/): codebase_deployment_and_testing_status.md, ledgersg-hostinger-vps-deployment_SKILL.md — the runner move-aside covers them by name during runs; they were absent at the P235 refresh (removed by owner between P216 and P221; targets intact in docs/); leave them in place outside runs if recreated.

---

Done — pruned, wiped, rebuilt, ALL GREEN at P242.
- Prune: pre-run system prune + builder prune reclaimed 1.983GB (disk 93% → 91%); post-run prune reclaimed a further 3.456GB — closing at 91% / 14G free. Other projects' volumes untouched throughout.
- Refresh: volumes wiped → fresh initdb at schema v1.2.81 (five rungs above the prior v1.2.76 load; census 42/141 → 45/150 across the settlement/UEN-claim/break-glass rungs), images rebuilt from HEAD b6a59f9e.
- Final FULL run (first pass): backend 4292 passed (663s) · web 1316 (161 files) · e2e 86 (7.8m) — ALL SELECTED SUITES GREEN. Post-load: census 45/150 both DBs, P242 uq_filing_break_glass_one_active present both DBs, vocab intact, demo login OK.
- In-step fix: the runner's census gate still carried the stale 42/141 pair — re-pinned to 45/150 before the run (the initdb chain already expected 45/150 fail-closed). Note: the first launch was SIGTERM'd by the 600s shell timeout mid-web-export; relaunched detached on the warm cache, trap restored cleanly.
- External phase re-verified live: seven knobs re-applied (fresh health token, BUILD_SHA=b6a59f9e), CORS attacker-refused/allowed-exact, rpId, CSP, browser login → /dashboard/ + full reload stays, zero page errors. Demo demo@ledgersg.sg / demo1234pass still confirmed (unchanged caveat: rotate/gate before real data).
- Docs updated to P242 reality: docker/README.md, z-sandbox-tests-execution_SKILL.md, env_settings_explained.md, readme_cloudflare_tunnel_config.md, z_sandbox_last_refresh_summary.md + the runner fix — 6 files modified-unstaged, no commit/push made. Parity/corpus pin gates re-run post-edit: 15/15 green.
