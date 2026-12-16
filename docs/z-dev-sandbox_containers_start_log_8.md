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
