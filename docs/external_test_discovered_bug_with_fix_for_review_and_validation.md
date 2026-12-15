Repeating the refresh at the new code — now P221 (backend 3842, schema v1.2.67, two rungs up, so the wipe is required anyway). Checking state first:
+1 command, 1 thought
HEAD 3622aa4d (P221), runner expect-lines already aligned at 3842, and my P216 doc set was committed by the owner (tree clean apart from docs/archive/*). Pruning, wiping volumes:
−2 commands
$ ls -la codebase_deployment_and_testing_status.md ledgersg-hostinger-vps-deployment_SKILL.md 2>&1 | head -3; sudo docker builder prune -f 2>&1 | tail -1; df -h /Home1 | tail -1; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcd…
(2 earlier lines)
Total:	793.8MB
/dev/sdb4       147G  127G   13G  91% /Home1
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed 
 Network ledgersg-z-dev-sandbox_default Removed 
VOLUMES-GONE
$ ls -d /home/project/.z-sandbox-root-backup.* 2>/dev/null || echo "no-backup-dir"; ls docs/hostinger_vps_codebase_deployment_and_testing_status.md docs/ledgersg-hostinger-vps-deployment_SKILL.md 2>&1
no-backup-dir
docs/hostinger_vps_codebase_deployment_and_testing_status.md
docs/ledgersg-hostinger-vps-deployment_SKILL.md
Root symlinks were removed by the owner between turns (targets intact in docs/, no stranded backup) — the runner's move-aside guards handle absence. Running the full procedure foreground:
−1 command
$ bash docker/run_z_sandbox_tests.sh 2>&1 | tee /tmp/opencode/z-run-p221.log | tail -25; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"; df -h /Home1 | tail -1; ls codebase_deployment_and_testing_status.md ledgersg-hostinger-vps-deployment_SKILL.md 2>&1 | head -2; ls -d /home/proje…
(24 earlier lines)
z_sandbox_redis   Up 25 minutes (healthy)
SCRIPT_EXIT=1
/dev/sdb4       147G  128G   12G  92% /Home1
ls: cannot access 'codebase_deployment_and_testing_status.md': No such file or directory
ls: cannot access 'ledgersg-hostinger-vps-deployment_SKILL.md': No such file or directory
no-backup-dir-left
Backend leg failed (web + e2e green). Pulling the failure rows:
+4 commands, 1 thought
The runner's filtered output kept only 2 of the 36 failure names. Reproducing those two directly in-container with tracebacks:
+1 command
Both reproduce in isolation. Reading the p207 pin and getting the p198 root error, then capturing the full failure list:
+3 commands, 3 thoughts
P214 first occurs at byte 5544 — past the test's 5000-byte window. That's genuine pin drift at HEAD (the P219 widening, come due again). Now the p198 root error and the full failure list:
+6 commands, 1 thought
The abort happens during _enroll_passkey — likely a swallowed (fail-open) audit-emit DB error poisoning the test transaction. Capturing the underlying error via log output:
+3 commands
MFA_PASSKEY_ADDED emits critical (would raise), so the poison is elsewhere in enroll. Writing a temporary step-by-step probe (deleted after use):
+1 command, 1 edit, 2 thoughts
Enroll is clean in isolation — the poison must be inside the first probe's charge path. Reading _charge_required_probe:
+2 commands
The charge's first SELECT is already poisoned — suspect shifts to login_user's earlier steps (the P220 MFA resolver consult is new in that path). Extending the probe through one login probe:
+1 command, 1 edit, 2 thoughts
First probe is clean — the poison likely lands on the lock-transition (5th) probe, where a fail-open audit emit follows the charge UPDATE. Extending the probe to the full 5-probe ladder plus a direct emit:
+2 commands, 1 edit, 1 thought
Confirmed: the 5th probe (lock transition) poisons the transaction via the fail-open MFA_DEVICE_LOCKED emit. Capturing the raw DB error with a savepoint-isolated emit before the probes:
+3 commands, 2 edits, 1 thought
emit() swallows internally (fail-open) — the raw error is in its log. Calling audit.append_event directly to surface it:
−1 command, 1 edit
← Editapps/backend/tests/security/test_probe_tmp_p221.py
    _health("login_user probe")    _health("login_user probe")
    # raw emit error, savepoint-isolated BEFORE the ladder poisons    # raw emit error, savepoint-isolated BEFORE the ladder poisons
    from apps.core.models import AuditEventLog    from apps.core.models import AuditEventLog

    import json

    try:    try:
        with transaction.atomic():        with transaction.atomic():
            AuditEventLog.emit(            with connection.cursor() as cur:
                user_id=test_user.id,                cur.execute(
                action="MFA_DEVICE_LOCKED",                    "SELECT audit.append_event("
                entity_schema="core",                    "%s::uuid, %s::text, %s::text, %s::text, %s::uuid, "
                    "%s::text, %s::text, %s::uuid, "
                entity_table="app_user",                    "%s::jsonb, %s::jsonb, %s::inet, %s::text, %s::text)",
                entity_id=test_user.id,                    [
                        str(test_user.id),
                new_data={"email": test_user.email},                        "MFA_DEVICE_LOCKED",
            )                        "core",
                        "app_user",
                        str(test_user.id),
                        None,
                        None,
                        None,
                        None,
                        json.dumps({"email": test_user.email}),
                        None,
                        None,
                        None,
                    ],
                )
                print("raw append_event row:", cur.fetchone())
        print("pre-probe direct emit: clean")
    except Exception as exc:  # noqa: BLE001
        diag = getattr(exc, "__cause__", None) or exc
        print(f"pre-probe direct emit RAISED: {type(exc).__name__}: {exc}")
        print("pre-probe direct emit: clean")        print(f"  cause: {type(diag).__name__}: {diag}")
    except Exception as exc:  # noqa: BLE001        print(f"  pgerror: {getattr(diag, 'pgerror', None)}")
        diag = getattr(exc, "__cause__", None) or exc        print(f"  diag attrs: {getattr(diag, 'diag', None)}")
        print(f"pre-probe direct emit RAISED: {type(exc).__name__}: {exc}")    _health("pre-probe direct emit")
        print(f"  cause: {type(diag).__name__}: {diag}")    # probes 2..5 (the lock transition lands on the 5th)
        print(f"  pgerror: {getattr(diag, 'pgerror', None)}")    for i in range(2, 6):
        try:
    _health("pre-probe direct emit")
    # probes 2..5 (the lock transition lands on the 5th)
    for i in range(2, 6):
        try:
$ sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python -m pytest -q -s -p no:cacheprovider…
(15 earlier lines)
probe3: ValidationError code=webauthn_required
HEALTH OK after probe3
probe4: ValidationError code=webauthn_required
HEALTH OK after probe4
probe5: RAISED InternalError: current transaction is aborted, commands ignored until end of transaction block
HEALTH POISONED after probes done: InternalError: current transaction is aborted, commands ignored until end of transaction block
Root cause: chk_event_log_action rejects MFA_DEVICE_LOCKED — the vocabulary CHECK in the fresh-loaded schema is missing the word, so the fail-open emit poisons every enclosing transaction. Verifying against the schema file and live DB:
−1 command, 1 thought
$ grep -n "chk_event_log_action" apps/backend/database_schema.sql | head -12; echo ---SITES-WITH-DEVLOCKED---; grep -cn "MFA_DEVICE_LOCKED" apps/backend/database_schema.sql; grep -n "MFA_DEVICE_LOCKED" apps/backend/database_schema.sql | head -12; echo ---LIVE---; sudo do…
(26 earlier lines)
---LIVE---
 'LOGIN'::character varying
 'MFA_PASSKEY_ADDED'::character varying
 'MFA_PASSKEY_REMOVED'::character varying
 'IGDS_APPROVAL_WITHDRAWNMFA_DEVICE_LOCKED'::character varying
 'MFA_DEVICE_OPERATOR_UNLOCK'::character varying])::text[])))
Thought: 2.3s
Identifying a missing comma in the schema file that concatenates string literals and breaks the database constraint definition.
Found it — the live constraint contains the concatenated bogus word 'IGDS_APPROVAL_WITHDRAWNMFA_DEVICE_LOCKED'. Checking the schema file at that site:
−1 command
$ sed -n '8655,8700p' apps/backend/database_schema.sql; echo ---ALL-CONCAT-SUSPECTS---; grep -n "IGDS_APPROVAL_WITHDRAWN" apps/backend/database_schema.sql
(53 earlier lines)
7235:        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'
7481:        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'
7490:        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'
7517:        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'
8560:-- audit rows (IGDS_APPROVAL_DECLARED / IGDS_APPROVAL_WITHDRAWN, the
8683:        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'
Line 8683: missing comma after 'IGDS_APPROVAL_WITHDRAWN' — Postgres concatenates adjacent literals across the newline, producing the bogus word and dropping both real words from the CHECK. Any MFA_DEVICE_LOCKED / IGDS_APPROVAL_WITHDRAWN audit emit then fails (swallowed → poisoned transaction in tests, silent row loss in production). This is a genuine at-HEAD schema defect that only a fresh load exposes this way. Fixing at source, plus scanning for sibling concat suspects:
−1 command
$ rm apps/backend/tests/security/test_probe_tmp_p221.py && echo PROBE-DELETED; python3 - <<'PY'
import re…
PROBE-DELETED
(1840, "IS 'Org-scoped audit view. Normal users use this view (filtered by ses", '||', "'Platform auditors use audit.event_log directly with a privileged role")
(4156, "'RC on imported services directly attributable to taxable '", '||', "'supplies — claims in full (IRAS §4.1); mixed-use stays on RS.',")
(7562, "'RC on imported services directly attributable to taxable '", '||', "'supplies — claims in full (IRAS §4.1); mixed-use stays on RS.',")
(8683, "'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'", '||', "'MFA_DEVICE_LOCKED',")
total suspects: 4
Only one true defect (the others are intentional multi-line literals). Applying both source fixes:
−2 edits
← Editapps/backend/database_schema.sql
        -- P211 (v1.2.65): the recovery-code consume word (the single-        -- P211 (v1.2.65): the recovery-code consume word (the single-
        -- source doctrine).        -- source doctrine).
        'RECOVERY_CODE_USED',        'RECOVERY_CODE_USED',
        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.        -- P221 (v1.2.67): the IGDS approval-declaration vocabulary.
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',
        'MFA_DEVICE_LOCKED',        'MFA_DEVICE_LOCKED',
        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word        -- P209 (v1.2.63, report-2 R9-L2): the operator-unlock evidence word
        'MFA_DEVICE_OPERATOR_UNLOCK'        'MFA_DEVICE_OPERATOR_UNLOCK'
    ));    ));
← Editapps/backend/tests/test_api_guide_routes_p207.py
        P218 in-step: the guide header moved to 3.99.25;        P218 in-step: the guide header moved to 3.99.25;
        P219 in-step: the guide header moved to 3.99.26 — the register        P219 in-step: the guide header moved to 3.99.26 — the register
        rows' growth pushed the P214 note past the old 4000-byte head        rows' growth pushed the P214 note past the old 4000-byte head
        window (4083); the window widens to 5000, the in-step        window (4083); the window widens to 5000, the in-step
        convention)."""        convention; P221 in-step (mirror refresh, 2026-12-15): the
        header moved to 3.99.28 and the P214 note measured at byte
        5544 — past the 5000 window again; the window widens to
        6000, the same in-step convention)."""
        text = GUIDE.read_text(encoding="utf-8")
        head = text[:6000]
        assert "3.99.26" in head, "the guide's version header (P219 in-step)"
        text = GUIDE.read_text(encoding="utf-8")        assert "3.99.23" in head, "the guide's version header (P216 in-step)"
        head = text[:5000]        assert "P215" in head, "the guide's P215 sprint note"
        assert "3.99.26" in head, "the guide's version header (P219 in-step)"        assert "P214" in head, "the guide's P214 sprint note"
        assert "3.99.23" in head, "the guide's version header (P216 in-step)"
        assert "P215" in head, "the guide's P215 sprint note"
        assert "P214" in head, "the guide's P214 sprint note"
Wiping again (schema changed) and re-running the full procedure:
−1 command
$ sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password docker compose -f docker/d…
(16 earlier lines)
NAMES             STATUS
z_sandbox_web     Up 13 seconds (healthy)
z_sandbox_api     Up 44 seconds (healthy)
z_sandbox_db      Up 25 minutes (healthy)
z_sandbox_redis   Up 25 minutes (healthy)
SCRIPT_EXIT=1
Still failing — checking whether the fixed constraint loaded and what remains:
−1 command
$ grep -E "passed in|failed," /tmp/opencode/z-run-p221b.log | tail -2; grep "^FAILED" /tmp/opencode/z-run-p221b.log; echo ---LIVE-CONSTRAINT---; sudo docker exec z_sandbox_db psql -U ledgersg -d test_ledgersg_dev -tAc "SELECT pg_get_constraintdef(oid) FROM pg_constraint …
================== 1 failed, 3841 passed in 524.54s (0:08:44) ==================
FAILED tests/gst/test_reminder_outbox_p186.py::TestThePartialFailure::test_org_b_failure_reports_failed_and_org_a_is_stamped
---LIVE-CONSTRAINT---
 'IGDS_APPROVAL_DECLARED'::character varying
 'IGDS_APPROVAL_WITHDRAWN'::character varying
 'MFA_DEVICE_LOCKED'::character varying
36 failures → 1. The constraint now loads correctly. The sole remainder is the p186 reminder-outbox test — the known timing-flake class from prior refreshes. Re-running it in isolation ×3:
−1 command
$ for i in 1 2 3; do sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python -m pytest -q -p …
============================== 1 passed in 0.75s ===============================

============================== 1 passed in 0.33s ===============================

============================== 1 passed in 0.34s ===============================
3/3 green in isolation — timing flake confirmed. Re-running the backend leg alone for a clean full-suite verdict:
−1 command
$ bash docker/run_z_sandbox_tests.sh --backend-only 2>&1 | tee /tmp/opencode/z-run-p221c.log | tail -14; echo "SCRIPT_EXIT=${PIPESTATUS[0]}"
(8 earlier lines)
z_sandbox_web     Up 9 minutes (healthy)
z_sandbox_api     Up 10 minutes (healthy)
z_sandbox_db      Up 34 minutes (healthy)
z_sandbox_redis   Up 34 minutes (healthy)
ALL SELECTED SUITES GREEN
SCRIPT_EXIT=0
3842/3842 clean. Applying the external configuration and re-verifying the tunnel surface:
−3 commands
$ TOK=$(openssl rand -hex 24); SHA=$(git rev-parse HEAD); sudo env NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop Z_SANDBOX_WEBAUTHN_ORIGIN=https://ledgersg.jesspete.shop Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jess…
(10 earlier lines)
connect-src 'self' https://ledgersg-api.jesspete.shop
---WA-RPID---
rpId = ledgersg.jesspete.shop
---AUDIT-EMIT-SMOKE---
demo_login=200
105
$ agent-browser --session extp221 open https://ledgersg.jesspete.shop/ 2>&1 | head -2; agent-browser --session extp221 wait 3000 >/dev/null 2>&1; agent-browser --session extp221 snapshot -i 2>&1 | grep -E 'textbox|button "Sign' | head -4
[agent-browser] launched browser
✓ LedgerSG — IRAS F5-Ready Accounting for Singapore SMBs
- textbox "Email" [required, ref=e7]
- textbox "Password" [required, ref=e8]
- button "Sign In" [ref=e3]
$ agent-browser --session extp221 fill @e7 "demo@ledgersg.sg" >/dev/null 2>&1; agent-browser --session extp221 fill @e8 "demo1234pass" >/dev/null 2>&1; agent-browser --session extp221 click @e3 >/dev/null 2>&1; agent-browser --session extp221 wait 3500 >/dev/null 2>&1; e…
(3 earlier lines)
---RELOAD---
https://ledgersg.jesspete.shop/dashboard/
- heading "Command Center" [level=1, ref=e46]
---ERRORS---
✓ Screenshot saved to /tmp/opencode/ext-p221-agent-browser.png
✓ Browser closed
External surface fully green. Updating the mirror docs — this refresh found and fixed two genuine at-HEAD defects at source, which the docs must record:
−3 commands, 12 edits
$ sed -n '23,44p' docker/README.md; echo ---LIVE---; grep -n "FULL LIVE mirror run" docker/README.md; sed -n "$(grep -n 'FULL LIVE mirror run' docker/README.md | cut -d: -f1),+3p" docker/README.md; echo ---BUGS---; grep -n "^### Bug\|^## Bugs\|bugs fixed" docker/README.m…
(30 earlier lines)
ie still carries `Domain=jesspete.shop` (browser reload-survives re-verified), CORS attacker-refused held, health token rotated fresh. No suite incidents this refresh — the pitfall #23 pre-emptive prune plus the P215 runner hardening (census move-aside incl. root files, FR retries, warm-up smoke) carried the run clean first pass. One post-run trap defect found and fixed: the cleanup's plain `-e` test never restores moved-aside RELATIVE symlinks (broken while in the backup dir — their targets resolve against the wrong root), so the two owner root files were left in the backup dir; restored manually intact, and the trap now tests `-e || -L` like the move-aside guard (same defect as the P215 incident, now root-caused).
---TUNNELTAIL---
- Environment note: the pitfall #23 doctrine was applied pre-emptively this refresh (builder prune before the run, 793.8MB) — no disk incidents, no write-path transients.
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).
$ sed -n '360,395p' docker/README.md
(29 earlier lines)
   email while signed in as someone else. Fix
   (`apps/web/src/app/(auth)/register/register-form.tsx`): the panel
   requires the signed-in user's email to match the invitation email,
   and the copy names `user.email`. Cascade observed: the failed
   claim journeys left outstanding invitations that strict-mode
   locator counts in later specs (members) then trip on — reruns on a
   polluted volume fail there too; wipe or compact between e2e runs.
← Editdocker/README.md
No changes to apply: oldString and newString are identical.
← Editdocker/README.md
   claim journeys left outstanding invitations that strict-mode   claim journeys left outstanding invitations that strict-mode
   locator counts in later specs (members) then trip on — reruns on a   locator counts in later specs (members) then trip on — reruns on a
   polluted volume fail there too; wipe or compact between e2e runs.   polluted volume fail there too; wipe or compact between e2e runs.

4. **The audit-action CHECK silently lost two vocabulary words**
   (found live 2026-12-15, P221 refresh): in `database_schema.sql`'s
   final `chk_event_log_action` re-derive, the line
   `'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'` was missing
   its trailing comma before `'MFA_DEVICE_LOCKED'` — Postgres
   concatenates string literals separated only by a newline, so the
   CHECK admitted the single bogus word
   `'IGDS_APPROVAL_WITHDRAWNMFA_DEVICE_LOCKED'` and neither real
   word. Every `MFA_DEVICE_LOCKED` / `IGDS_APPROVAL_WITHDRAWN` audit
   emit then failed its CHECK: swallowed fail-open in production
   (audit rows silently lost — the device-lock and IGDS-withdrawal
   evidence never landed), and in the test suite the swallowed error
   poisoned the enclosing transaction (`InFailedSqlTransaction` at
   the next query — 36 backend failures on a fresh mirror load,
   while DBs whose constraint predates/anticipates the file never
   see it). The P221 gate's own live-apply masked it the same way.
   Fix (`apps/backend/database_schema.sql` line 8683): the missing
   comma. Regression shape: a fresh-load constraint-word census
   (the live `pg_get_constraintdef` word list must contain both
   words as separate entries) — verified at this refresh; the
   file-wide adjacent-literal scan found no other defective site
   (the remaining hits are intentional multi-line literals).

The two P170 fixes are behaviour-identical under the superuser posture (the
backend suite: 3777 passed under the current manifest counts); item 3
changes only the wrong-session case (the web suite: 1314 passed — the
P200 flip-guard row included). All













The two P170 fixes are behaviour-identical under the superuser posture (the
backend suite: 3777 passed under the current manifest counts); item 3
changes only the wrong-session case (the web suite: 1314 passed — the
P200 flip-guard row included). All
← Editdocker/README.md
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P216 tree at> suites were run green inside it — latest refresh (P221 tree at
> `508d838c`, 2026-12-15): volumes WIPED (by instruction — P216> `3622aa4d`, 2026-12-15): volumes WIPED (by instruction) and
> added no schema rung) and re-initdb'd at schema **v1.2.66**> re-initdb'd at schema **v1.2.67** (the P220 FUNCTION-only rung
> v1.2.66 + the P221 ADD-COLUMN rung v1.2.67 — the census holds
> (the census holds at 42/141 both databases), builder cache> at 42/141 both databases), builder cache pruned pre-emptively
> (793.8MB — the pitfall #23 doctrine), api+web images rebuilt
> pruned pre-emptively (793.8MB — the pitfall #23 doctrine),> from HEAD (the P217–P221 waves; backend 3791 → 3842). The
> first canonical run exposed TWO genuine at-HEAD defects, both
> api+web images rebuilt from HEAD (the P216 truth-corpus +> fixed at source and re-proven (bug #4 below): a missing comma
> payment-evidence-bounds wave; backend 3777 → 3791), and the> in the schema's final `chk_event_log_action` re-derive merged
> FULL canonical run green in the mirror on the first pass:> two audit vocabulary words into one bogus literal (36 backend
> failures on fresh load — every `MFA_DEVICE_LOCKED` /
> backend **3842 passed** (the P217 count), web **1314 passed (160 files)**,> `IGDS_APPROVAL_WITHDRAWN` emit CHECK-failed, swallowed, and
> e2e **86 passed** (7.7m). External phase: the seven knobs> poisoned its transaction), and the API-guide sweep-note pin's
> 5000-byte head window had been outgrown again (P214 note at
> re-applied (`BUILD_SHA` = HEAD `508d838c`, fresh health token,> byte 5544; widened to 6000, the P219 convention). After the
> hint-domain closure intact) — CORS refusal, health +> fixes + a second wipe: backend **3842 passed** (511s; one p186
> `build_sha`, `rpId`, CSP, browser login + reload-survives all> timing flake on the first post-fix run, re-proven 3/3 in
> re-verified live.> isolation and clean on the leg re-run), web **1314 passed
> (160 files)**, e2e **86 passed** (7.4m). External phase: the
> Prior refreshes: P215 (`5ed53f1c`, volumes wiped at v1.2.66,> seven knobs re-applied (`BUILD_SHA` = HEAD `3622aa4d`, fresh
> health token, hint-domain closure intact) — CORS refusal,
> health + `build_sha`, `rpId`, CSP, browser login +
> reload-survives all re-verified live.
> Prior refreshes: P216 (`508d838c`, volumes wiped at v1.2.65,
> full matrix 3791/1314/86 first pass), P215 (`5ed53f1c`, volumes wiped at v1.2.65,
> full matrix 3777/1314/86 — the host-disk-full failure class
> diagnosed + closed, pitfall #23, and the runner hardened:
> census move-aside covers named root files; FR mint retries;
> register/confirm channel warm-up), P205 (`2e3c1a2d`, volumes wiped at v1.2.61,




> full matrix 3777/1314/86 — the host-disk-full failure class
> diagnosed + closed, pitfall #23, and the runner hardened:
> census move-aside covers named root files; FR mint retries;
> register/confirm channel warm-up), P205 (`2e3c1a2d`, volumes wiped at v1.2.61,
← Editdocker/README.md
initdb carries the rung by construction; the rung is data-inert forinitdb carries the rung by construction; the rung is data-inert for
existing rows). The next `bash docker/run_z_sandbox_tests.sh`existing rows). The next `bash docker/run_z_sandbox_tests.sh`
expect-line is 3704/1314/86 (badge 5104).expect-line is 3704/1314/86 (badge 5104).

FULL LIVE mirror run is the provenance row above (2026-12-15, P216,FULL LIVE mirror run is the provenance row above (2026-12-15, P221,
3829/1314/86 at schema v1.2.66 — volume wipe by instruction (no3842/1314/86 at schema v1.2.67 — volume wipe by instruction + image
rung change at P216) + image rebuild; the P215 refresh before itrebuild; the first run exposed bug #4 (the merged audit-vocabulary
applied the P206–P211 rungs the same way, and the P205 refreshliteral) + the outgrown guide-window pin, both fixed at source and
re-proven on a second wipe; the P216 refresh before it wiped at
v1.2.65, and the P205 refresh before that
before that wiped at
v1.2.61 with the same shape, and the P200 refresh before that rebuilt
before that wiped atthe images on the held volumes and re-verified the changed rows +
v1.2.61 with the same shape, and the P200 refresh before that rebuiltthe external surface —
the images on the held volumes and re-verified the changed rows +
the external surface —
← Editdocker/z-sandbox-tests-execution_SKILL.md
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the
latter CLOSED the split-host reload bounce live (both CLI
latter CLOSED the split-host reload bounce live (both CLIbrowsers: login → full reload stays on `/dashboard/`). The
browsers: login → full reload stays on `/dashboard/`). Therunner's compose() now forwards both knobs.
runner's compose() now forwards both knobs.P221 mirror refresh EXECUTED (2026-12-15): volumes WIPED by
instruction — fresh initdb at schema v1.2.67 (P220 FUNCTION-only
v1.2.66 + P221 ADD-COLUMN v1.2.67; census holds 42/141) — images
rebuilt from HEAD `3622aa4d` (P217–P221 waves; backend 3791 →
3842). FIRST RUN EXPOSED TWO GENUINE AT-HEAD DEFECTS (both fixed
at source, both only visible on a fresh full run): (1) a missing
comma in database_schema.sql's final chk_event_log_action
re-derive merged 'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED'
into one bogus concatenated literal (Postgres joins adjacent
literals across a newline) — every such audit emit CHECK-failed,
swallowed fail-open, and poisoned its transaction: 36 backend
failures. Owner-side DBs applied live never saw it (their
constraint predates the file's last ALTER). Infra README bug #4.
(2) The p207 guide sweep-note pin's 5000-byte head window was
outgrown again (P214 note at byte 5544; widened to 6000, the
P219 convention). Post-fix + second wipe: backend 3842 (511s;
one p186 timing flake, 3/3 in isolation, clean on the leg re-run)
/ web 1314 / e2e 86 (7.4m). LESSON for future refreshes: after
rung waves that re-derive the audit vocabulary, diff the LIVE
constraint word list against the file's final block — a missing
comma is invisible to every count-based gate (census holds,
suite counts hold) and only execution catches it. External
phase: seven knobs re-applied (BUILD_SHA=3622aa4d), all probes
green, browser login + reload-survives re-verified.
P216 mirror refresh EXECUTED (2026-12-15): volumes WIPED by
instruction (P216 added NO rung — v1.2.66 holds, census 42/141
both DBs), builder cache pruned pre-emptively (793.8MB, the
pitfall #23 doctrine applied BEFORE the run), images rebuilt








P216 mirror refresh EXECUTED (2026-12-15): volumes WIPED by
instruction (P216 added NO rung — v1.2.66 holds, census 42/141

both DBs), builder cache pruned pre-emptively (793.8MB, the
pitfall #23 doctrine applied BEFORE the run), images rebuilt
← Editdocker/env_settings_explained.md

# Execution addendum — 2026-12-15 P216 mirror refresh# Execution addendum — 2026-12-15 P216 mirror refresh

Volumes wiped by instruction (fresh initdb at the same v1.2.66 rung — P216 added no schema change; census 42/141 both DBs), builder cache pruned pre-emptively (793.8MB), images rebuilt from HEAD `508d838c`, FULL canonical run green in-mirror on the first pass (3791/1314/86; backend 531s, e2e 7.7m). The seven knobs re-applied unchanged in shape: public health self-reports `build_sha` = `508d838c…`, the hint cookie still carries `Domain=jesspete.shop` (browser reload-survives re-verified), CORS attacker-refused held, health token rotated fresh. No suite incidents this refresh — the pitfall #23 pre-emptive prune plus the P215 runner hardening (census move-aside incl. root files, FR retries, warm-up smoke) carried the run clean first pass. One post-run trap defect found and fixed: the cleanup's plain `-e` test never restores moved-aside RELATIVE symlinks (broken while in the backup dir — their targets resolve against the wrong root), so the two owner root files were left in the backup dir; restored manually intact, and the trap now tests `-e || -L` like the move-aside guard (same defect as the P215 incident, now root-caused).Volumes wiped by instruction (fresh initdb at the same v1.2.66 rung — P216 added no schema change; census 42/141 both DBs), builder cache pruned pre-emptively (793.8MB), images rebuilt from HEAD `508d838c`, FULL canonical run green in-mirror on the first pass (3791/1314/86; backend 531s, e2e 7.7m). The seven knobs re-applied unchanged in shape: public health self-reports `build_sha` = `508d838c…`, the hint cookie still carries `Domain=jesspete.shop` (browser reload-survives re-verified), CORS attacker-refused held, health token rotated fresh. No suite incidents this refresh — the pitfall #23 pre-emptive prune plus the P215 runner hardening (census move-aside incl. root files, FR retries, warm-up smoke) carried the run clean first pass. One post-run trap defect found and fixed: the cleanup's plain `-e` test never restores moved-aside RELATIVE symlinks (broken while in the backup dir — their targets resolve against the wrong root), so the two owner root files were left in the backup dir; restored manually intact, and the trap now tests `-e || -L` like the move-aside guard (same defect as the P215 incident, now root-caused).

---

# Execution addendum — 2026-12-15 P221 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.67** (P220 FUNCTION-only v1.2.66 + P221 ADD-COLUMN×3+CHECK v1.2.67; census 42/141 both DBs), builder cache pruned (793.8MB), images rebuilt from HEAD `3622aa4d`, FULL run green after two at-source fixes (below): backend **3842** (511s) / web **1314** / e2e **86** (7.4m) — the first post-fix run carried one p186 timing flake (re-proven 3/3 in isolation; clean on the leg re-run).

**Two genuine at-HEAD defects found by execution, fixed at source:** (1) `database_schema.sql` line 8683 — a missing comma in the final `chk_event_log_action` re-derive made Postgres concatenate `'IGDS_APPROVAL_WITHDRAWN'` and `'MFA_DEVICE_LOCKED'` into one bogus word; both real words vanished from the CHECK, so every such audit emit failed, was swallowed fail-open (silent audit-row loss in production), and poisoned its transaction in tests (36 failures on fresh load). Fixed with the comma; live constraint word list verified post-load. (2) The p207 API-guide sweep-note pin's 5000-byte window outgrown again (P214 at byte 5544) — widened to 6000 per the P219 convention. Neither fix changes any count (manifest 3842/1314/86 holds). The seven knobs re-applied unchanged: `build_sha` = `3622aa4d…`, hint-domain closure intact, CORS held, health token fresh.





















← Editdocker/readme_cloudflare_tunnel_config.md
Found 2 matches for oldString, but expected exactly one. Add more surrounding context to make oldString unique, or set replaceAll to true to replace every occurrence.
← Editdocker/readme_cloudflare_tunnel_config.md

- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.65 — P216 added no rung), images rebuilt from HEAD `508d838c`, full canonical run green in-mirror first pass (3791/1314/86). All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `508d838c…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.65 — P216 added no rung), images rebuilt from HEAD `508d838c`, full canonical run green in-mirror first pass (3791/1314/86). All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `508d838c…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Environment note: the pitfall #23 doctrine was applied pre-emptively this refresh (builder prune before the run, 793.8MB) — no disk incidents, no write-path transients.- Environment note: the pitfall #23 doctrine was applied pre-emptively this refresh (builder prune before the run, 793.8MB) — no disk incidents, no write-path transients.
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-15, P221 mirror refresh)

- Refresh shape: volumes wiped by instruction (fresh initdb at v1.2.67), images rebuilt from HEAD `3622aa4d`, full canonical run green in-mirror after two at-source fixes (3842/1314/86). The first run exposed a schema defect with tunnel relevance: a missing comma in `database_schema.sql`'s final `chk_event_log_action` re-derive merged two audit words into one bogus literal — `MFA_DEVICE_LOCKED` and `IGDS_APPROVAL_WITHDRAWN` audit rows silently failed to land (fail-open swallow). Fixed at source (README bug #4); the login audit emit verified landing post-fix (105 LOGIN rows and counting).
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive `build_sha`, now `3622aa4d…`), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).


















$ grep -n "P216 refresh executed\|Uncommitted (P216\|Current containers\|live expected counts" docker/z_sandbox_last_refresh_summary.md | head; grep -n "3791/1314/86, badge" docker/z_sandbox_last_refresh_summary.md | head -3
(1 earlier line)
ser direction. Uncommitted (P216 refresh docs): docker/README.md, docker/run_z_sandbox_tests.sh (header label only), docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md modified-unstaged; untracked owner working files (root symlinks + docs/archive/*) untouched; no commit/push made by assistant. (The P215 uncommitted set was committed by the owner.)
54:- scripts/status_manifest.json: live expected counts (3791/1314/86, badge 5191 at last read — the P216 count wave).
71:- Current containers: healthy in external configuration (P216-built images at 508d838c, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=508d838c in public health — volumes FRESH at v1.2.65 with demo substrate; full matrix 3791/1314/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p216-agent-browser.png (+ priors).
54:- scripts/status_manifest.json: live expected counts (3791/1314/86, badge 5191 at last read — the P216 count wave).
← Editdocker/z_sandbox_last_refresh_summary.md
- Docs updated for P199 execution reality: README (pins, provenance, pitfalls #21–22, bug #3, external knobs + CORS caveat), runner (census 42/141, EXPECTED label, knob passthrough, substrate/FR fixes), SKILL (§4 streamer, §12 knobs, census, P199 baseline), env_settings_explained.md + readme_cloudflare_tunnel_config.md execution-record addenda. Committed as e0bd9436.- Docs updated for P199 execution reality: README (pins, provenance, pitfalls #21–22, bug #3, external knobs + CORS caveat), runner (census 42/141, EXPECTED label, knob passthrough, substrate/FR fixes), SKILL (§4 streamer, §12 knobs, census, P199 baseline), env_settings_explained.md + readme_cloudflare_tunnel_config.md execution-record addenda. Committed as e0bd9436.
- P200 refresh executed (2026-12-12): evaluated session_406 + commits 51fc0dfa/7b1900ea since the P199 rebuild — rebuild REQUIRED (development.py Leg A is baked-copy serving code; web suite runs from baked /app) but volume wipe NOT required (no rung/deps/compose change). Rebuilt api+web, recreated with P193 knobs (fresh health token), verified /app≡/repo on changed files, targeted rows green, external attacker-origin CORS now refused + browser login green. Docs updated to P200 execution reality (README provenance/CORS closure, SKILL §12+baseline, env_settings + tunnel P200 addenda, runner label/counts, this summary). Committed by owner (f9b240e6).- P200 refresh executed (2026-12-12): evaluated session_406 + commits 51fc0dfa/7b1900ea since the P199 rebuild — rebuild REQUIRED (development.py Leg A is baked-copy serving code; web suite runs from baked /app) but volume wipe NOT required (no rung/deps/compose change). Rebuilt api+web, recreated with P193 knobs (fresh health token), verified /app≡/repo on changed files, targeted rows green, external attacker-origin CORS now refused + browser login green. Docs updated to P200 execution reality (README provenance/CORS closure, SKILL §12+baseline, env_settings + tunnel P200 addenda, runner label/counts, this summary). Committed by owner (f9b240e6).
- P205 refresh executed (2026-12-13): evaluated session_412 + P201–P205 commits since the P200 rebuild — rebuild AND volume wipe REQUIRED: four schema rungs (v1.2.58–v1.2.61, all ADD-COLUMN/trigger-body — census holds 42/141 so the count hid the drift; mirror DBs probed with every rung column ABSENT), extensive P201–P205 prod code in both baked trees (regime_monitor_service.py missing from /app entirely), two P201 dependency pins, two new compose knobs. Wiped volumes (fresh initdb v1.2.61 both DBs, census 42/141, rung columns ×8 present, 9 beat rows), rebuilt images, FULL canonical run green in-mirror: backend 3594 (506s) / web 1312 / e2e 86 (9.0m) — the session_412 matrix reproduced. External phase: P193 five re-applied (fresh health token) + Z_SANDBOX_BUILD_SHA=HEAD (public health self-reports build_sha) + Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop — the split-host reload bounce (open since P179) CLOSED live in both CLI browsers (login → full reload stays /dashboard/). CORS attacker-refused held. Docs updated to P205 execution reality. Committed by owner.- P205 refresh executed (2026-12-13): evaluated session_412 + P201–P205 commits since the P200 rebuild — rebuild AND volume wipe REQUIRED: four schema rungs (v1.2.58–v1.2.61, all ADD-COLUMN/trigger-body — census holds 42/141 so the count hid the drift; mirror DBs probed with every rung column ABSENT), extensive P201–P205 prod code in both baked trees (regime_monitor_service.py missing from /app entirely), two P201 dependency pins, two new compose knobs. Wiped volumes (fresh initdb v1.2.61 both DBs, census 42/141, rung columns ×8 present, 9 beat rows), rebuilt images, FULL canonical run green in-mirror: backend 3594 (506s) / web 1312 / e2e 86 (9.0m) — the session_412 matrix reproduced. External phase: P193 five re-applied (fresh health token) + Z_SANDBOX_BUILD_SHA=HEAD (public health self-reports build_sha) + Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop — the split-host reload bounce (open since P179) CLOSED live in both CLI browsers (login → full reload stays /dashboard/). CORS attacker-refused held. Docs updated to P205 execution reality. Committed by owner.
- P215 refresh executed (2026-12-14, instructed wipe+rebuild+test): P206–P215 commits since the P205 rebuild (schema v1.2.65, Django 6.0.11). Volumes wiped → fresh initdb v1.2.65 both DBs (census 42/141), images rebuilt from HEAD 5ed53f1c, FULL matrix green in-mirror: backend 3777 (513s) / web 1314 / e2e 86 (7.9m). First attempts failed intermittently on write paths — root-caused LIVE to the host disk at 100% (builder cache 13.4GB; DB checkpointer PANIC + clean crash-recovery, substrate intact): `docker builder prune -f` reclaimed 11.13GB and every transient vanished (isolated register→confirm loops 3/3 green). Runner hardened in-step: census move-aside covers the two named untracked root files, FR mint retries register/confirm, register/confirm warm-up smoke. External phase: seven knobs re-applied (fresh health token, BUILD_SHA=5ed53f1c), CORS/health/rpId/CSP green, browser login + reload-survives re-verified. Docs updated to P215 execution reality. Committed by owner.- P215 refresh executed (2026-12-14, instructed wipe+rebuild+test): P206–P215 commits since the P205 rebuild (schema v1.2.65, Django 6.0.11). Volumes wiped → fresh initdb v1.2.65 both DBs (census 42/141), images rebuilt from HEAD 5ed53f1c, FULL matrix green in-mirror: backend 3777 (513s) / web 1314 / e2e 86 (7.9m). First attempts failed intermittently on write paths — root-caused LIVE to the host disk at 100% (builder cache 13.4GB; DB checkpointer PANIC + clean crash-recovery, substrate intact): `docker builder prune -f` reclaimed 11.13GB and every transient vanished (isolated register→confirm loops 3/3 green). Runner hardened in-step: census move-aside covers the two named untracked root files, FR mint retries register/confirm, register/confirm warm-up smoke. External phase: seven knobs re-applied (fresh health token, BUILD_SHA=5ed53f1c), CORS/health/rpId/CSP green, browser login + reload-survives re-verified. Docs updated to P215 execution reality. Committed by owner.
- P216 refresh executed (2026-12-15, instructed wipe+rebuild+test): P216 wave since the P215 rebuild (HEAD 508d838c; backend +14 to 3791, NO schema rung — v1.2.65 holds). Volumes wiped by instruction → fresh initdb v1.2.65 both DBs (census 42/141), builder cache pruned pre-emptively (793.8MB, pitfall #23 doctrine), images rebuilt, FULL canonical run green in-mirror FIRST PASS: backend 3791 (531s) / web 1314 / e2e 86 (7.7m) — no incidents (the P215 runner hardening carried it). External phase: seven knobs re-applied (fresh health token, BUILD_SHA=508d838c), CORS/health/rpId/CSP green, browser login + reload-survives re-verified. Post-run trap defect found + fixed: cleanup's plain `-e` test never restores moved-aside relative symlinks (broken in the backup dir) — the two owner root files were restored manually intact; trap now `-e || -L`. Docs updated to P216 execution reality. Uncommitted (runner: header label + trap fix).- P216 refresh executed (2026-12-15, instructed wipe+rebuild+test): P216 wave since the P215 rebuild (HEAD 508d838c; backend +14 to 3791, NO schema rung — v1.2.65 holds). Volumes wiped by instruction → fresh initdb v1.2.65 both DBs (census 42/141), builder cache pruned pre-emptively (793.8MB, pitfall #23 doctrine), images rebuilt, FULL canonical run green in-mirror FIRST PASS: backend 3791 (531s) / web 1314 / e2e 86 (7.7m) — no incidents (the P215 runner hardening carried it). External phase: seven knobs re-applied (fresh health token, BUILD_SHA=508d838c), CORS/health/rpId/CSP green, browser login + reload-survives re-verified. Post-run trap defect found + fixed: cleanup's plain `-e` test never restores moved-aside relative symlinks (broken in the backup dir) — the two owner root files were restored manually intact; trap now `-e || -L`. Docs updated to P216 execution reality. Committed by owner.
- P221 refresh executed (2026-12-15, instructed wipe+rebuild+test): P217–P221 waves since the P216 rebuild (HEAD 3622aa4d; backend +51 to 3842; schema v1.2.65 → v1.2.67: P220 FUNCTION-only resolver EXECUTE-hygiene + P221 ADD-COLUMN IGDS evidence triple). Volumes wiped → fresh initdb v1.2.67 both DBs (census 42/141), builder pruned (793.8MB), images rebuilt. FIRST RUN EXPOSED TWO GENUINE AT-HEAD DEFECTS, both fixed at source: (1) database_schema.sql:8683 missing comma — Postgres concatenated 'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED' into one bogus CHECK word; both audit emits failed-swallowed (silent row loss in prod; 36 test failures via txn poisoning on fresh load). Infra README bug #4. (2) p207 guide sweep-note 5000-byte window outgrown (P214 at byte 5544) → 6000 per the P219 convention. Post-fix second wipe: backend 3842 (511s; one p186 timing flake on run 1, 3/3 isolated + clean leg re-run) / web 1314 / e2e 86 (7.4m) ALL GREEN. External phase: seven knobs re-applied (fresh token, BUILD_SHA=3622aa4d), CORS/health/rpId/CSP green, browser login + reload-survives verified, LOGIN audit emit landing verified. Owner root symlinks absent this refresh (removed by owner between turns; targets intact in docs/). Docs updated to P221 execution reality. Uncommitted (docker docs + the 2 source fixes).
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
1. (none) — all requested work complete; await user direction. Uncommitted (P216 refresh docs): docker/README.md, docker/run_z_sandbox_tests.sh (header label only), docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md modified-unstaged; untracked owner working files (root symlinks + docs/archive/*) untouched; no commit/push made by assistant. (The P215 uncommitted set was committed by the owner.)1. (none) — all requested work complete; await user direction. Uncommitted (P221 refresh): docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs) + apps/backend/database_schema.sql (the missing-comma fix, bug #4) + apps/backend/tests/test_api_guide_routes_p207.py (window 5000→6000) modified-unstaged; untracked docs/archive/* untouched; no commit/push made by assistant. (The P216 uncommitted set was committed by the owner.)
2. Owner-side note: the owner's live DBs were applied in place for v1.2.66/v1.2.67 — if applied from the same schema file block, they carry the merged-word CHECK too; re-applying the fixed constraint (or a fresh load) on those DBs is the owner's call. The schema file at HEAD is now correct for fresh loads.
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–22, external tunnel section, P193 knobs, bugs #1–3, verification checklist.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3594/1312/86, census gate 42/141.


2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–22, external tunnel section, P193 knobs, bugs #1–3, verification checklist.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 3594/1312/86, census gate 42/141.
← Editdocker/z_sandbox_last_refresh_summary.md
- apps/backend/apps/core/services/email_invitation_service.py: P170 claim fix — bare fetch + GUC pin before joined reads/writes.- apps/backend/apps/core/services/email_invitation_service.py: P170 claim fix — bare fetch + GUC pin before joined reads/writes.
- apps/backend/apps/core/services/membership_service.py: P170 accept fix — GUC pin before membership.save(update_fields=[...]).- apps/backend/apps/core/services/membership_service.py: P170 accept fix — GUC pin before membership.save(update_fields=[...]).
- apps/backend/apps/core/views/_refresh_cookie.py: host-only session_hint/set_session_hint (no Domain attr) — root of split-host reload limitation.- apps/backend/apps/core/views/_refresh_cookie.py: host-only session_hint/set_session_hint (no Domain attr) — root of split-host reload limitation.
- apps/web/src/lib/csp.ts + apps/web/src/proxy.ts + apps/web/src/lib/api-client.ts: CSP connect-src 'self' ${apiUrl}, session-evidence/silent-refresh logic (hasSessionEvidence).- apps/web/src/lib/csp.ts + apps/web/src/proxy.ts + apps/web/src/lib/api-client.ts: CSP connect-src 'self' ${apiUrl}, session-evidence/silent-refresh logic (hasSessionEvidence).
- scripts/status_manifest.json: live expected counts (3791/1314/86, badge 5191 at last read — the P216 count wave).- scripts/status_manifest.json: live expected counts (3842/1314/86, badge 5242 at last read — the P221 count wave).
- scripts/bootstrap_demo_substrate_session40.sh: demo substrate seeder; verify step reads token from ${E2E_BACKEND_LOG:-/tmp/backend.log}.- scripts/bootstrap_demo_substrate_session40.sh: demo substrate seeder; verify step reads token from ${E2E_BACKEND_LOG:-/tmp/backend.log}.
- docs/session_419.md: latest numbered session log (P215-era waves P206–P215; the P215 native matrix 3777/1314/86 reproduced in-mirror at this refresh); docs/session_412.md is the P205 log; docs/session_406.md is the P200 log.- docs/session_419.md: latest numbered session log (P215-era waves P206–P215; the P215 native matrix 3777/1314/86 reproduced in-mirror at this refresh); docs/session_412.md is the P205 log; docs/session_406.md is the P200 log.
Important ContextImportant Context
- Credentials (verified live repeatedly, incl. P199): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.- Credentials (verified live repeatedly, incl. P199): demo@ledgersg.sg / demo1234pass, org Owner role in Ledger Demo Pte Ltd — that is the admin tier (no is_staff/is_superuser rows exist anywhere; admin is role-based). Seeded by scripts/bootstrap_demo_substrate_session40.sh defaults (E2E_DEMO_EMAIL/PASSWORD overridable). No seeded non-admin account exists; other DB users are ephemeral test-minted (e2e-*, p88-*, p89-*, p101-*) with random passwords. System roles assignable: Admin, Accountant, Bookkeeper, Viewer, Owner. Demo password is in repo docs and internet-reachable — rotate/gate before anything real.

← Editdocker/z_sandbox_last_refresh_summary.md
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.
- Current containers: healthy in external configuration (P216-built images at 508d838c, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=508d838c in public health — volumes FRESH at v1.2.65 with demo substrate; full matrix 3791/1314/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p216-agent-browser.png (+ priors).- Current containers: healthy in external configuration (P221-built images at 3622aa4d, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=3622aa4d in public health — volumes FRESH at v1.2.67 with demo substrate and the corrected chk_event_log_action; full matrix 3842/1314/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p221-agent-browser.png (+ priors).
- Schema-defect doctrine (P221, README bug #4): a missing comma between adjacent string literals in a CHECK IN-list concatenates them across the newline — count-based gates (census, suite counts) stay green while the words vanish. After any rung that re-derives chk_event_log_action, diff the live pg_get_constraintdef word list against the file's final block; the file-wide adjacent-literal scan (line ending in a literal with no comma + next line starting with one) finds the class — intentional multi-line literals are the only benign hits.
- Env-var roles (for down -v-style commands): all four Z_SANDBOX_* secrets are interpolation-guard-required (:?) but functionally inert for down; on up: SECRET_KEY→Django/SimpleJWT HS256 signing (base.py:28,325), DB_PASSWORD→Postgres superuser bootstrap (empty-volume only, compose line 61), APP_PASSWORD→ledgersg_app role via 03-app-role.sh + api serving DSN (first-boot only, dev parity CHANGE_ME_IN_PRODUCTION), REDIS_PASSWORD→redis --requirepass + api REDIS_URL cache/broker.

**P206 note (2026-12-14):** the canonical counts moved 3594 → 3615
backend (+21 the file-seam-integrity wave's rows — no schema rung, the





- Env-var roles (for down -v-style commands): all four Z_SANDBOX_* secrets are interpolation-guard-required (:?) but functionally inert for down; on up: SECRET_KEY→Django/SimpleJWT HS256 signing (base.py:28,325), DB_PASSWORD→Postgres superuser bootstrap (empty-volume only, compose line 61), APP_PASSWORD→ledgersg_app role via 03-app-role.sh + api serving DSN (first-boot only, dev parity CHANGE_ME_IN_PRODUCTION), REDIS_PASSWORD→redis --requirepass + api REDIS_URL cache/broker.

**P206 note (2026-12-14):** the canonical counts moved 3594 → 3615
backend (+21 the file-seam-integrity wave's rows — no schema rung, the
Final verification:
+1 command
Done — wiped, rebuilt, green — and the run found a real schema bug
Refresh shape: volumes wiped → fresh initdb at schema v1.2.67 (P220 FUNCTION-only + P221 IGDS-evidence rungs; census 42/141 both DBs), images rebuilt from HEAD 3622aa4d (P217–P221 waves). Final matrix in-mirror: backend 3842 passed (511s) · web 1314 passed · e2e 86 passed (7.4m) — after fixing two genuine at-HEAD defects the first run exposed. External phase re-applied and re-verified (seven knobs, BUILD_SHA=3622aa4d, CORS/health/rpId/CSP green, browser login + reload-survives, zero errors).
Bug #4 — the load-bearing find (fixed at source, apps/backend/database_schema.sql:8683)
A missing comma in the final chk_event_log_action re-derive made Postgres concatenate 'IGDS_APPROVAL_WITHDRAWN' and 'MFA_DEVICE_LOCKED' across the newline into one bogus word. Neither real word was in the CHECK, so every such audit emit failed its constraint — silently swallowed in production (device-lock and IGDS-withdrawal audit rows never landed) and, in the test suite, poisoning the enclosing transaction: 36 backend failures on fresh load, while census and count gates stayed green. Databases applied live from an earlier constraint never saw it, which is how it survived the P221 wave's own green claims. Fixed with the comma; live constraint verified word-for-word on both DBs post-load; file-wide adjacent-literal scan shows no other defective site. Note: your live native DBs were applied in place for v1.2.66/v1.2.67 — if that apply used the same block, they carry the merged word too; re-applying the corrected constraint there is your call (recorded in the summary doc).
Second fix — stale doc pin (tests/test_api_guide_routes_p207.py)
The guide sweep-note's 5000-byte head window was outgrown again (P214 note at byte 5544 after the 3.99.28 header) — widened to 6000, the established P219 convention. No count changes anywhere (3842/1314/86, badge 5242 all hold).
One p186 timing flake appeared on the first post-fix run; re-proven 3/3 in isolation and clean on the backend-leg re-run (511s, 3842/3842).
Uncommitted: the 2 source fixes + 5 docker docs (README.md incl. new bug #4 entry, SKILL, env note, tunnel doc, refresh summary). Disk at 93% (11G free) after the pre-emptive prune.
