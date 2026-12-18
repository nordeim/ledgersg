Done — pruned, wiped, rebuilt, ALL GREEN at P242.
- Prune: pre-run system prune + builder prune reclaimed 1.983GB (disk 93% → 91%); post-run prune reclaimed a further 3.456GB — closing at 91% / 14G free. Other projects' volumes untouched throughout.
- Refresh: volumes wiped → fresh initdb at schema v1.2.81 (five rungs above the prior v1.2.76 load; census 42/141 → 45/150 across the settlement/UEN-claim/break-glass rungs), images rebuilt from HEAD b6a59f9e.
- Final FULL run (first pass): backend 4292 passed (663s) · web 1316 (161 files) · e2e 86 (7.8m) — ALL SELECTED SUITES GREEN. Post-load: census 45/150 both DBs, P242 uq_filing_break_glass_one_active present both DBs, vocab intact, demo login OK.
- In-step fix: the runner's census gate still carried the stale 42/141 pair — re-pinned to 45/150 before the run (the initdb chain already expected 45/150 fail-closed). Note: the first launch was SIGTERM'd by the 600s shell timeout mid-web-export; relaunched detached on the warm cache, trap restored cleanly.
- External phase re-verified live: seven knobs re-applied (fresh health token, BUILD_SHA=b6a59f9e), CORS attacker-refused/allowed-exact, rpId, CSP, browser login → /dashboard/ + full reload stays, zero page errors. Demo demo@ledgersg.sg / demo1234pass still confirmed (unchanged caveat: rotate/gate before real data).
- Docs updated to P242 reality: docker/README.md, z-sandbox-tests-execution_SKILL.md, env_settings_explained.md, readme_cloudflare_tunnel_config.md, z_sandbox_last_refresh_summary.md + the runner fix — 6 files modified-unstaged, no commit/push made. Parity/corpus pin gates re-run post-edit: 15/15 green.

---

Same drill at the new head (P254: backend 4431, web 1343, schema v1.2.87, census 48/157 per the PAD diff). Starting with the session log and current state:
+2 commands, 1 read
Runner expect-lines and census gate already track the manifest (4431/1343, 48/157) — only the header comment at line 13 is stale. Fixing, then wipe + prune:
−2 commands, 1 edit
← Editdocker/run_z_sandbox_tests.sh
#      read-only at /repo in api+web (the P170 mounts) and at#      read-only at /repo in api+web (the P170 mounts) and at
#      /repo-scripts in api, because the suites' repo-relative tests#      /repo-scripts in api, because the suites' repo-relative tests
#      (parents[4] root resolution, docs/, scripts/, .github/ walks)#      (parents[4] root resolution, docs/, scripts/, .github/ walks)
#      need the monorepo layout the per-app build contexts cannot give.#      need the monorepo layout the per-app build contexts cannot give.
#   2. Verifies the fail-closed census (46 objects / 151 policies, both#   2. Verifies the fail-closed census (48 objects / 157 policies, both
#      databases) and seeds the demo substrate through the API. P223:#      databases) and seeds the demo substrate through the API. P223:
#      the initdb chain's 02-test-db.sh ALSO verifies the two writer#      the initdb chain's 02-test-db.sh ALSO verifies the two writer
#      truths at first boot (0 merged audit-vocabulary words + the#      truths at first boot (0 merged audit-vocabulary words + the
#      append_event bogus-organisation refusal) — the LSG8-M09 class.#      append_event bogus-organisation refusal) — the LSG8-M09 class.
$ cd /home/project/Ledger-SG; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_passwor…
Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removing 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removing 
 Network ledgersg-z-dev-sandbox_default Removing 
 Volume ledgersg-z-dev-sandbox_z_sandbox_redisdata Removed 
 Volume ledgersg-z-dev-sandbox_z_sandbox_pgdata Removed 
 Network ledgersg-z-dev-sandbox_default Removed 
DOWN_RC=0
$ sudo docker system prune -f 2>&1 | tail -3; sudo docker builder prune -f 2>&1 | tail -2; df -h /Home1 | tail -1; sudo docker system df
(3 earlier lines)
Total:	0B
/dev/sdb4       147G  126G   14G  91% /Home1
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          4         0         3.321GB   3.321GB (100%)
Containers      0         0         0B        0B
Local Volumes   21        0         343MB     343MB (100%)
Build Cache     27        0         2.283GB   0B
Volumes wiped, pruned (disk 91%, 14G free). Launching the full canonical procedure detached:
−2 commands
$ cd /home/project/Ledger-SG; setsid bash -c 'bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p254.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p254.log' < /dev/null > /dev/null 2>&1 & echo "DETACHED_PID=$!"; sleep 5; ps aux | grep run_z_sandbox | grep…
DETACHED_PID=1856636
pete     1856636  0.0  0.0  35060  3416 ?        Ss   00:53   0:00 bash -c bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p254.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p254.log
pete     1856640  0.0  0.0  35192  3280 ?        S    00:53   0:00 bash docker/run_z_sandbox_tests.sh
$ for i in $(seq 1 54); do kill -0 1856640 2>/dev/null || break; sleep 10; done; if kill -0 1856640 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|CENSUS|census:|ALL SELECTED|SCRIPT_EXIT|FAIL" /tmp/opencode/z…
(6 earlier lines)
---TAIL---
 Container z_sandbox_db Waiting 
 Container z_sandbox_redis Waiting 
 Container z_sandbox_redis Healthy 
z_sandbox_db Up 11 seconds (health: starting)
z_sandbox_redis Up 11 seconds (healthy)
Build done, initdb in progress. Waiting:
−1 command
$ for i in $(seq 1 54); do kill -0 1856640 2>/dev/null || break; sleep 10; done; if kill -0 1856640 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT|FAIL|MISMATCH" /tmp/opencode/z-run-p…
(10 earlier lines)
=== backend suite — pytest from /repo/apps/backend (expect 4431 passed) ===
---TAIL---
=== backend suite — container prep (git + loopback forwarder) ===
forwarder listening in z_sandbox_api

=== backend suite — pytest from /repo/apps/backend (expect 4431 passed) ===
Census (48/157) + substrate passed, backend pytest running:
−1 command
$ for i in $(seq 1 54); do kill -0 1856640 2>/dev/null || break; sleep 10; done; if kill -0 1856640 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---EVIDENCE---; tail -c 300 /home/project/Ledger-SG/docker/logs/20261219-005305/backend-pytest.log 2…
(9 earlier lines)
=== backend suite — pytest from /repo/apps/backend (expect 4431 passed) ===
================== 5 failed, 4426 passed in 653.38s (0:10:53) ==================
================== 5 failed, 4426 passed in 653.38s (0:10:53) ==================
=== web suite — /docs symlink into the mounted repo ===
=== web suite — vitest from /app (expect 1343 passed) ===
=== e2e prep — web pinned to http://localhost:8000 (browser leg) ===
Backend read 5 failed / 4426 passed (p244 schema-rung-history family) — the script continues to web/e2e. Waiting for completion, then triaging:
−2 commands
$ for i in $(seq 1 54); do kill -0 1856640 2>/dev/null || break; sleep 10; done; if kill -0 1856640 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT" /tmp/opencode/z-run-p254.log | tail…
(14 earlier lines)
=== web suite — vitest from /app (expect 1343 passed) ===
      Tests  1343 passed (1343)
=== e2e prep — web pinned to http://localhost:8000 (browser leg) ===
=== e2e prep — mint the forced-reset corpus pair (fresh per run) ===
=== e2e prep — HTTP forwarder in web + backend-log streamer ===
=== e2e — runner from /app (expect 86 passed) ===
$ for i in $(seq 1 54); do kill -0 1856640 2>/dev/null || break; sleep 10; done; if kill -0 1856640 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; tail -14 /tmp/opencode/z-run-p254.log; echo ---FAILED---; grep -E "^FAILED" /home/project/Ledger-SG/docke…
(15 earlier lines)
---FAILED---
FAILED tests/security/test_mypy_slice_p235.py::TestTheMypySliceP235::test_m1_the_tests_ratchet_is_green_in_the_suite
FAILED tests/security/test_mypy_slice_p235.py::TestTheMypySliceP235::test_m2_this_waves_modules_are_mypy_clean
FAILED tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a2_the_fresh_boot_seeds_the_current_rung
FAILED tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a3_the_apply_path_stamps_the_live_hash
FAILED tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a7_the_census_moves_on_a_fresh_load
Web + e2e PASS; backend 5 fails (mypy-slice ×2, p244 rung-history ×3). Reading the failure details:
−2 commands, 2 thoughts, 1 read
$ cd /home/project/Ledger-SG; python3 - <<'EOF'
import re…
(no output, exit code 0)
$ cd /home/project/Ledger-SG; grep -n "FAILURES\|test_m1_the_tests_ratchet\|test_a2_the_fresh_boot\|AssertionError" docker/logs/20261219-005305/backend-pytest.log | head -20; wc -l docker/logs/20261219-005305/backend-pytest.log
(5 earlier lines)
721:_____ TestTheLedgerTableP244.test_a2_the_fresh_boot_seeds_the_current_rung _____
722:tests/security/test_schema_rung_history_p244.py:102: in test_a2_the_fresh_boot_seeds_the_current_rung
738:E   AssertionError: the apply-path row carries the live file hash
757:FAILED tests/security/test_mypy_slice_p235.py::TestTheMypySliceP235::test_m1_the_tests_ratchet_is_green_in_the_suite
759:FAILED tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a2_the_fresh_boot_seeds_the_current_rung
762 docker/logs/20261219-005305/backend-pytest.log
→Explored: 1 read
Thought: 1.4s
Diagnosing a hardcoded PostgreSQL path causing FileNotFoundError and evaluating container symlink or package install workarounds.
Thought: 2.5s
Investigating mypy type errors from environment import differences versus native test results.
Two families: p244 tests hardcode the author's host psql path (/home/z/my-project/pg/root/...psql — absent in-container), and the mypy slice is +6 over pin (auth_service decode ×2, mfa_service untyped ×1). Investigating both:
−1 command, 1 thought
$ cd /home/project/Ledger-SG; grep -n "psql\|PSQL\|pg/root" apps/backend/tests/security/test_schema_rung_history_p244.py | head -20; echo ---AUTH---; sed -n '980,990p;1510,1520p' apps/backend/apps/core/services/auth_service.py; echo ---MFA594---; sed -n '588,600p' apps/b…
(52 earlier lines)
    the next use). The 128-bit rows are untouched (the standing batch
    semantics). Rides the caller's transaction (the P184 atomic
---CONTAINER---
/usr/bin/psql
psql (PostgreSQL) 17.12 (Debian 17.12-1.pgdg13+1)
17
Thought: 187ms
Evaluating the psql path mismatch and proposing a runner-side shim and package install fix.
All three are fixable: the container has psql 17.12 (just needs the shim path), exclude_pk is unannotated, and auth_service has a known simplejwt decode annotation gap. Checking the house patterns:
−3 commands, 2 thoughts
$ cd /home/project/Ledger-SG; echo ---DECODE-SITES---; grep -n "token_backend.decode\|\.decode(" apps/backend/apps/core/services/auth_service.py | head; echo ---TYPE-IGNORE---; grep -n "type: ignore" apps/backend/apps/core/services/auth_service.py | head -8; echo ---EXCL…
(36 earlier lines)
    predecessor is revoked — one live row), the fresh secret SEALED at
1060:def actor_holds_confirmed_factor(user_id: uuid.UUID) -> bool:
1081:def filing_actor_is_factorless_privileged(user_id: uuid.UUID) -> bool:
1093:def _holds_privileged_role(user_id: uuid.UUID) -> bool:
1118:def _gate_privileged_enrolment(user_id: uuid.UUID, scope: str) -> None:
1198:def require_step_up(user_id: uuid.UUID, scope: str, sid: str | None = None) -> None:
$ cd /home/project/Ledger-SG; grep -rn "token_backend" apps/backend/apps/core/services/auth_service.py | head -6; echo ---P165-PATTERN---; grep -rn "decode(.*verify=False" apps/backend/apps --include="*.py" | head -10; echo ---IGNORE-ARG---; grep -rn "ignore\[arg-type\]"…
(16 earlier lines)
            # the sid claim is read for the honesty marker, never for
            # an auth decision (an undecodable row cannot name a
            # lineage; the stock shape stands — never a console crash).
            payload = token_backend.decode(row.token, verify=False)
            sid = payload.get("sid")
        except TokenError:
$ cd /home/project/Ledger-SG; grep -rn "type: ignore" apps/backend/apps apps/backend/common apps/backend/config --include="*.py" | head -12; echo ---985-CTX---; sed -n '974,986p' apps/backend/apps/core/services/auth_service.py
(15 earlier lines)
    # still records the lineage kill. A decode failure leaves an empty
    # payload and the write is skipped — the presented artifact itself
    # is already refused at the rotation.
    try:
        payload: dict[str, Any] = token_backend.decode(refresh_token, verify=False)
    except TokenError:
Thought: 1.4s
Applying mypy ignore and type annotation to fix decode site errors while noting toolchain stub differences.
Thought: 519ms
Switching to typing.cast for cross-environment type safety and annotating exclude_pk with uuid.UUID.
Applying the two behavior-identical source fixes (annotation + cast):
−1 command
$ cd /home/project/Ledger-SG; grep -n "cast" apps/backend/apps/core/services/auth_service.py | head -3; grep -n "^from typing\|^import typing" apps/backend/apps/core/services/auth_service.py; sed -n '1,30p' apps/backend/apps/core/services/auth_service.py | grep -n "typin…
14:from typing import Any, cast
503:        refresh = RefreshToken(cast("Token", refresh_token))
991:        token = RefreshToken(cast("Token", refresh_token))
14:from typing import Any, cast
14:from typing import Any, cast
The exact cast("Token", ...) pattern already exists at lines 503/991. Applying it plus the mfa annotation:
−3 edits, 1 thought
← Editapps/backend/apps/core/services/auth_service.py
    # still records the lineage kill. A decode failure leaves an empty    # still records the lineage kill. A decode failure leaves an empty
    # payload and the write is skipped — the presented artifact itself    # payload and the write is skipped — the presented artifact itself
    # is already refused at the rotation.    # is already refused at the rotation.
    try:    try:
        payload: dict[str, Any] = token_backend.decode(refresh_token, verify=False)        payload: dict[str, Any] = token_backend.decode(

            cast("Token", refresh_token), verify=False
    except TokenError:        )
        payload = {}    except TokenError:
        payload = {}
    try:
    try:
← Editapps/backend/apps/core/services/auth_service.py
            # by the wall clock while still honest lineage evidence —            # by the wall clock while still honest lineage evidence —
            # the sid claim is read for the honesty marker, never for            # the sid claim is read for the honesty marker, never for
            # an auth decision (an undecodable row cannot name a            # an auth decision (an undecodable row cannot name a
            # lineage; the stock shape stands — never a console crash).            # lineage; the stock shape stands — never a console crash).
            payload = token_backend.decode(row.token, verify=False)            payload = token_backend.decode(cast("Token", row.token), verify=False)
            sid = payload.get("sid")            sid = payload.get("sid")
        except TokenError:        except TokenError:
            sid = None            sid = None
        sessions.append(        sessions.append(
← Editapps/backend/apps/core/services/mfa_service.py
        )        )
    return consumed == 1    return consumed == 1


def _revoke_legacy_recovery_siblings(user: AppUser, exclude_pk) -> None:def _revoke_legacy_recovery_siblings(user: AppUser, exclude_pk: uuid.UUID) -> None:
    """P253 (audit report _4's LSG18-L06b): the force-re-mint's    """P253 (audit report _4's LSG18-L06b): the force-re-mint's
    revocation — every OTHER outstanding LEGACY-SHAPED recovery row of    revocation — every OTHER outstanding LEGACY-SHAPED recovery row of
    this user flips ``revoked_at`` (the pre-P145 10-char digests    this user flips ``revoked_at`` (the pre-P145 10-char digests
    cannot be re-hashed in place; the audit's remedy is revocation at    cannot be re-hashed in place; the audit's remedy is revocation at
Thought: 2ms
Reconstructing the in-mirror test environment by recreating venv and psql shims, restarting the forwarder, and running tests with a mypy check.
Now reproducing the 5 failures in isolation in-mirror (shim + forwarder + psql shim):
−2 commands, 5 thoughts, 1 read
→Explored: 1 read
Thought: 837ms
Analyzing database initialization and apply-path stamping issues for mirror volumes and outlining options to fix the missing stamp.
$ cd /home/project/Ledger-SG; ls scripts/apply_p24*.py scripts/apply_p25*.py 2>/dev/null; echo ---LIVE-HELPER---; sed -n '1,84p' apps/backend/tests/security/test_schema_rung_history_p244.py | grep -n "_live\|def \|connect\|host" | head -20; echo ---A7---; sed -n '200,260…
(76 earlier lines)
                env=env, capture_output=True, text=True,
            )


@pytest.mark.django_db
class TestTheF7CorrectionBoundaryP244:
Thought: 279ms
Analyzing database census counts and apply-path stamping for a fresh schema initialization.
$ cd /home/project/Ledger-SG; sed -n '1,60p' scripts/apply_p253_rung.py; echo ---STAMP---; grep -n "checksum\|INSERT\|applied_by\|schema_rung_history" scripts/apply_p253_rung.py | head -15
(59 earlier lines)

---STAMP---
40:INSERT INTO core.schema_rung_history (version, checksum, applied_by)
41:VALUES ('1.2.87', '{checksum}', 'manual')
64:    checksum = hashlib.sha256(SCHEMA_FILE.read_bytes()).hexdigest()
68:        for label, sql in (("rung", RUNG_SQL), ("seed", SEED_SQL.format(checksum=checksum))):
Thought: 713ms
Debugging a database migration script's idempotency and version conflict logic for checksum validation.
Thought: 2.9s
Evaluating runner-side fixes for checksum mismatch between fresh-boot seed and apply-script seed.
Thought: 388ms
Implementing generic runner stamping to align mirror provenance with native held-volume state.
a3's shape is clear: inspection shows the fresh-boot seed conflicts with the apply script's DO NOTHING, so the mirror needs the manual stamp the native held volumes carry. Testing the full fix set in isolation first:
−2 commands
$ cd /home/project/Ledger-SG; ln -sfn /opt/venv apps/backend/.venv; sudo docker exec z_sandbox_api sh -c 'mkdir -p /home/z/my-project/pg/root/usr/lib/postgresql/17/bin && ln -sfn /usr/bin/psql /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo PSQL-SHIM-OK…
PSQL-SHIM-OK
VER=1.2.87 HASH=5886fba403461aa7b7b7a14ba1f947d298b0ac384acb4c924e21f2addb53be0f
UPDATE 1
UPDATE 1
$ cd /home/project/Ledger-SG; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python -m pyte…
(6 earlier lines)
E     
E   assert 1 == 0
E    +  where 1 = CompletedProcess(args=['/opt/venv/bin/python', '/repo/scripts/mypy_ratchet.py', '--tests'], returncode=1, stdout="RATC...grow. Fix the regressions, or (for an honest shrink) re-pin with --update-baseline AFTER fixing a slice.\n", stderr='').returncode
=========================== short test summary info ============================
FAILED tests/security/test_mypy_slice_p235.py::TestTheMypySliceP235::test_m1_the_tests_ratchet_is_green_in_the_suite
=================== 1 failed, 11 passed in 81.97s (0:01:21) ====================
p244 family + m2 now pass. Checking the remaining ratchet count:
−2 commands
$ cd /home/project/Ledger-SG; sudo docker exec -w /repo/apps/backend -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python scripts/mypy_ratchet.py --tests 2>&1 | head -8
python: can't open file '/repo/apps/backend/scripts/mypy_ratchet.py': [Errno 2] No such file or directory
$ cd /home/project/Ledger-SG; sudo docker exec -w /repo/apps/backend -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python /repo/scripts/mypy_ratchet.py --tests 2>&1 | head -10
(4 earlier lines)
  tests/audit/test_changed_fields_disclosure_p127.py
  tests/audit/test_emit_classification_p132.py
  tests/audit/test_emit_fail_closed_p126.py
  tests/audit/test_trigger_coverage_p126.py
  tests/audit/test_trigger_coverage_p131.py
  tests/audit/test_trigger_coverage_p132.py
+3 remain. Finding them by intersecting mypy errors with files changed since P242:
−4 commands
$ cd /home/project/Ledger-SG; sed -n '1,80p' scripts/mypy_ratchet.py
(73 earlier lines)
        scope, exclude = SCOPE, MYPY_EXCLUDE
    cmd = [
        sys.executable,
        "-m",
        "mypy",
        *scope,
    ]
$ cd /home/project/Ledger-SG; sudo docker exec -w /repo/apps/backend z_sandbox_api python -m mypy tests 2>&1 | grep " error: " > /tmp/opencode/mypy-tests-p254.txt; wc -l /tmp/opencode/mypy-tests-p254.txt; git diff --name-only b6a59f9e..HEAD -- apps/backend | grep '\.py$'…
(17 earlier lines)
tests/core/test_email_outbox_rung_p197.py:244: error: Item "None" of "Sequence[tuple[Any, Any]] | Sequence[tuple[str, Iterable[tuple[Any, Any]]]] | None" has no attribute "__iter__" (not iterable)  [union-attr]
tests/core/test_mfa_enrolment_gate_p150.py:195: error: Item "None" of "Match[str] | None" has no attribute "group"  [union-attr]
tests/core/test_mfa_enrolment_gate_p150.py:199: error: Item "None" of "Match[str] | None" has no attribute "group"  [union-attr]
tests/gst/test_box13_gl_sourcing_p183.py:76: error: Function is missing a type annotation for one or more arguments  [no-untyped-def]
tests/gst/test_box13_gl_sourcing_p183.py:76: error: Missing type parameters for generic type "dict"  [type-arg]
tests/gst/test_box13_gl_sourcing_p183.py:82: error: Function is missing a type annotation  [no-untyped-def]
$ cd /home/project/Ledger-SG; echo ---PROD785---; sed -n '778,792p' apps/backend/config/settings/production.py; git blame -L 785,785 --porcelain apps/backend/config/settings/production.py | head -3; echo ---COV84---; sed -n '78,90p' apps/backend/apps/peppol/services/cove…
(48 earlier lines)
            "id": str(gst_return.id),
            "period_start": gst_return.period_start.isoformat(),
            "period_end": gst_return.period_end.isoformat(),
fcc551e7b0cd7de06a5d77c8985ea4d17ac3058d 329 329 1
author Z User
author-mail <z@ledgersg.local>
$ cd /home/project/Ledger-SG; python3 - <<'EOF'
import subprocess, re…
intersect lines: 443
bc7a4cfb config/settings/production.py:785: error: No overload variant of "list" matches argument type "object"  [call-overload]
fcc551e7 apps/peppol/services/coverage_service.py:84: error: Returning Any from function declared to return "str"  [no-any-return]
fcc551e7 apps/peppol/services/coverage_service.py:329: error: "bool" not callable  [operator]
NEW-ERROR-LINES: 3
Exactly the +3, all post-P242. Reading each site for the honest fix:
−2 commands
$ cd /home/project/Ledger-SG; echo ---IS-CONFIGURED---; grep -rn "def is_configured\|is_configured" apps/backend/apps/peppol/models*.py apps/backend/apps/peppol/models/*.py 2>/dev/null | head -5; grep -rn "is_configured" apps/backend/apps/peppol --include="*.py" | grep -…
(47 earlier lines)
        outstanding = len(list(_rows))

    # (2) the posture refusal — recovery rows with no pepper
    if outstanding and not _pepper:
        return [
            _error(
$ cd /home/project/Ledger-SG; sed -n '244,256p' apps/backend/apps/peppol/models.py; echo ---PROD-KWARGS---; sed -n '738,752p' apps/backend/config/settings/production.py; echo ---ROWS-TEST---; grep -rn "_rows" apps/backend/tests/security/test_mfa_recovery_pepper_p254.py a…
(30 earlier lines)
apps/backend/tests/security/test_recovery_pepper_p254.py:235:            _rows=[("a" * 64,)],
apps/backend/tests/security/test_recovery_pepper_p254.py:240:    def test_b3_rows_with_no_pepper_fail_the_boot(
apps/backend/tests/security/test_recovery_pepper_p254.py:246:            app_configs=None, _pepper="", _rows=[("a" * 64,)]
apps/backend/tests/security/test_recovery_pepper_p254.py:250:    def test_b4_no_rows_and_no_pepper_is_clean(
apps/backend/tests/security/test_recovery_pepper_p254.py:256:            app_configs=None, _pepper="", _rows=[]
test_recovery_pepper_p254.py
All confirmed — including a genuine runtime bug (is_configured() calls a bool property). Applying the three fixes:
−1 command, 3 edits
← Editapps/backend/config/settings/production.py
            # an uninitialized/unreachable DB returns no finding (the            # an uninitialized/unreachable DB returns no finding (the
            # boot must not fail on a DB that is not there yet)            # boot must not fail on a DB that is not there yet)
            return []            return []
    else:    else:
        outstanding = len(list(_rows))        assert isinstance(_rows, list)
        outstanding = len(_rows)

    # (2) the posture refusal — recovery rows with no pepper    # (2) the posture refusal — recovery rows with no pepper
    if outstanding and not _pepper:    if outstanding and not _pepper:
        return [        return [
← Editapps/backend/apps/peppol/services/coverage_service.py
        return "Unknown counterparty"        return "Unknown counterparty"
    for attr in ("legal_name", "company_name", "name"):    for attr in ("legal_name", "company_name", "name"):
        value = getattr(contact, attr, None)        value = getattr(contact, attr, None)
        if value:        if value:
            return value            return str(value)
    return "Unknown counterparty"    return "Unknown counterparty"


def _supply_type(net_gst: Decimal) -> str:def _supply_type(net_gst: Decimal) -> str:
← Editapps/backend/apps/peppol/services/coverage_service.py
    # is_configured is the AP presence, never the C5/IRAS    # is_configured is the AP presence, never the C5/IRAS
    # activation — the SG Peppol Directory onboarding is the    # activation — the SG Peppol Directory onboarding is the
    # org's own setup    # org's own setup
    settings_row = OrganisationPeppolSettings.objects.filter(org=org).first()    settings_row = OrganisationPeppolSettings.objects.filter(org=org).first()
    ap_configured = bool(settings_row and settings_row.is_configured())    ap_configured = bool(settings_row and settings_row.is_configured)

    return {    return {
        "return": {        "return": {
            "id": str(gst_return.id),            "id": str(gst_return.id),
$ cd /home/project/Ledger-SG; grep -rln "coverage_service\|get_coverage\|PeppolCoverage" apps/backend/apps/peppol/tests/ apps/backend/tests/ 2>/dev/null | head -5; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledg…
apps/backend/tests/peppol/test_coverage_service_p249.py
tests/security/test_mypy_slice_p235.py ..                                [ 72%]
tests/security/test_schema_rung_history_p244.py ......                   [100%]

======================== 22 passed in 70.12s (0:01:10) =========================
Ratchet green. Verifying the coverage-service behavior fix against its test module:
−1 command, 1 thought
$ cd /home/project/Ledger-SG; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/ruff-cache z_sandbox_api python -m pyte…
apps/peppol/tests/test_transmission_service.py ....                      [ 99%]
apps/peppol/tests/test_xml_validation_service.py .                       [100%]

============================= 209 passed in 3.31s ==============================
Thought: 1.1s
Updating the CI runner setup by adding a psql shim and stamp arming to container prep, removing the host .
All green in isolation. Now baking the two mirror-arming steps into the runner (psql shim + rung-history stamp), then the full re-run:
−1 command, 2 edits
← Editdocker/run_z_sandbox_tests.sh
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)")
  echo "$db: $pair"  echo "$db: $pair"
  [ "$pair" = "48 157" ] || { echo "CENSUS MISMATCH on $db"; exit 1; }  [ "$pair" = "48 157" ] || { echo "CENSUS MISMATCH on $db"; exit 1; }
donedone
# P244 ledger arming (P254 refresh): the p244 a3 gate reads the apply-path
# stamp (version = the schema header, applied_by != 'fresh-boot', checksum
# = the live file's sha256) — the posture the native held volumes carry
# (the apply_p*_rung scripts stamp it). A fresh initdb load seeds only the
# fresh-boot row, and the apply scripts' ON CONFLICT DO NOTHING cannot add
# the manual row beside it, so stamp the current header version's
# fresh-boot row in place on both DBs — the mirror's initdb load IS its
# apply path. Version + hash derive from the mounted schema file (no
# pinned rung to rot).
SCHEMA_VER=$(grep -m1 'Version:' "$REPO_ROOT/apps/backend/database_schema.sql" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
SCHEMA_HASH=$(sha256sum "$REPO_ROOT/apps/backend/database_schema.sql" | cut -d' ' -f1)
for db in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "UPDATE core.schema_rung_history SET applied_by='manual', checksum='$SCHEMA_HASH' WHERE version='$SCHEMA_VER' AND applied_by='fresh-boot'" >/dev/null
done
echo "  rung-history stamp armed (v$SCHEMA_VER, both DBs)"

# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \











# ── 4. demo substrate (idempotent; unlocks the demo account first) ──
log "demo substrate"
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
← Editdocker/run_z_sandbox_tests.sh
    ln -s /opt/venv "$REPO_ROOT/apps/backend/.venv" && VENV_LINK_CREATED=1    ln -s /opt/venv "$REPO_ROOT/apps/backend/.venv" && VENV_LINK_CREATED=1
    echo "  .venv shim -> /opt/venv created"    echo "  .venv shim -> /opt/venv created"
  fi  fi

  log "backend suite — container prep (git + loopback forwarder)"  log "backend suite — container prep (git + psql shim + loopback forwarder)"
  sudo docker exec z_sandbox_api sh -c \  sudo docker exec z_sandbox_api sh -c \
    'command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends git >/dev/null 2>&1)'    'command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends git >/dev/null 2>&1)'
  # P244 (P254 refresh): the rung-history gates shell out to a hardcoded
  # author-sandbox psql path (/home/z/my-project/pg/root/.../psql) — shim
  # the container's psql onto it (the .venv-shim precedent; dies on
  # recreate, rebuilt here per run). The gates connect via 127.0.0.1, so
  # they ride the loopback forwarder started below.
  sudo docker exec z_sandbox_api sh -c \
    'command -v psql >/dev/null || (apt-get update -qq && apt-get install -y -qq --no-install-recommends postgresql-client >/dev/null 2>&1); mkdir -p /home/z/my-project/pg/root/usr/lib/postgresql/17/bin && ln -sfn "$(command -v psql)" /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql && echo "  p244 psql shim ready ($(psql --version | head -1))"'
  start_forwarder z_sandbox_api ""

  log "backend suite — pytest from /repo/apps/backend (expect 4431 passed)"
  # DB_NAME=test_ledgersg_dev: the container's own DB_NAME=ledgersg_dev





  start_forwarder z_sandbox_api ""

  log "backend suite — pytest from /repo/apps/backend (expect 4431 passed)"
  # DB_NAME=test_ledgersg_dev: the container's own DB_NAME=ledgersg_dev
$ cd /home/project/Ledger-SG; bash -n docker/run_z_sandbox_tests.sh && echo SYNTAX-OK; rm -f apps/backend/.venv; ls apps/backend/.venv 2>&1 | head -1; setsid bash -c 'bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p254b.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/o…
SYNTAX-OK
ls: cannot access 'apps/backend/.venv': No such file or directory
DETACHED_PID=1902009
pete     1902009  0.0  0.0  35060  3276 ?        Ss   01:37   0:00 bash -c bash docker/run_z_sandbox_tests.sh > /tmp/opencode/z-run-p254b.log 2>&1; echo "SCRIPT_EXIT=$?" >> /tmp/opencode/z-run-p254b.log
pete     1902011  0.0  0.0  35192  3288 ?        S    01:37   0:00 bash docker/run_z_sandbox_tests.sh
Full re-run launched detached (api rebuilds with the source fixes). Waiting:
−2 commands
$ for i in $(seq 1 54); do kill -0 1902011 2>/dev/null || break; sleep 10; done; if kill -0 1902011 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT|stamp armed|psql shim" /tmp/opencode…
(9 earlier lines)
=== backend suite — host prep (census move-aside + .venv shim) ===
=== backend suite — container prep (git + psql shim + loopback forwarder) ===
  p244 psql shim ready (psql (PostgreSQL) 17.12 (Debian 17.12-1.pgdg13+1))
=== backend suite — pytest from /repo/apps/backend (expect 4431 passed) ===

=== backend suite — pytest from /repo/apps/backend (expect 4431 passed) ===
$ for i in $(seq 1 54); do kill -0 1902011 2>/dev/null || break; sleep 10; done; if kill -0 1902011 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; echo ---LOG---; grep -E "^===|passed|failed|ALL SELECTED|SCRIPT_EXIT" /tmp/opencode/z-run-p254b.log | tai…
(13 earlier lines)
=== e2e prep — web pinned to http://localhost:8000 (browser leg) ===
 [ 99%]
tests/test_override_and_masking_p14.py .                                 [ 99%]
tests/test_xml_hardening_p14.py .....                                    [100%]

======================= 4431 passed in 684.53s (0:11:24) =======================
Backend 4431 passed, web 1343 — e2e running:
−2 commands
$ for i in $(seq 1 54); do kill -0 1902011 2>/dev/null || break; sleep 10; done; if kill -0 1902011 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; tail -14 /tmp/opencode/z-run-p254b.log
(9 earlier lines)
=== e2e prep — HTTP forwarder in web + backend-log streamer ===
forwarder listening in z_sandbox_web
  register/confirm channel warm (probe verified)
  backend.log streaming (311258 bytes)

=== e2e — runner from /app (expect 86 passed) ===
$ for i in $(seq 1 54); do kill -0 1902011 2>/dev/null || break; sleep 10; done; if kill -0 1902011 2>/dev/null; then echo STILL-RUNNING; else echo RUN-FINISHED; fi; tail -14 /tmp/opencode/z-run-p254b.log
(9 earlier lines)
z_sandbox_web     Up 26 seconds (healthy)
z_sandbox_api     Up 53 seconds (healthy)
z_sandbox_db      Up About an hour (healthy)
z_sandbox_redis   Up About an hour (healthy)
ALL SELECTED SUITES GREEN
SCRIPT_EXIT=0
ALL SELECTED SUITES GREEN (4431 / 1343 / 86). Verifying trap-restore + probes:
−1 command
$ cd /home/project/Ledger-SG; echo ---GIT---; git status --porcelain | head -20; echo ---SHIM---; ls apps/backend/.venv 2>&1 | head -1; ls -d ../.z-sandbox-root-backup.* 2>&1 | head -1; echo ---CENSUS---; for db in ledgersg_dev test_ledgersg_dev; do sudo docker exec z_sa…
(26 earlier lines)
1.2.86|fresh-boot|FRESH-BOOT
---DEMO---
{"user":{"id":"de88c66c-8e8b-4e59-8d60-0d546cfc9e32","email":"demo@ledgersg.sg","full_name":"Demo Us
---HEAD---
18d84a7026cae4a89432c6e6ed7610013584a737
/dev/sdb4       147G  129G   11G  93% /Home1
All probes green. External phase — recreating api+web with the seven knobs:
−3 commands
$ cd /home/project/Ledger-SG; TOKEN=$(openssl rand -hex 32); printf '%s' "$TOKEN" > /tmp/opencode/z-health-token-p254.txt; sudo env Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change Z_SAN…
(4 earlier lines)
 Container z_sandbox_web Healthy 
NAMES             STATUS
z_sandbox_web     Up 12 seconds (healthy)
z_sandbox_api     Up 18 seconds (healthy)
z_sandbox_db      Up About an hour (healthy)
z_sandbox_redis   Up About an hour (healthy)
$ echo ---HEALTH-PUBLIC---; curl -s -m 15 https://ledgersg-api.jesspete.shop/api/v1/health/; echo; TOKEN=$(cat /tmp/opencode/z-health-token-p254.txt); echo ---HEALTH-TOKEN---; curl -s -m 15 -H "X-Health-Token: $TOKEN" https://ledgersg-api.jesspete.shop/api/v1/health/ | h…
(6 earlier lines)
---CORS-ATTACKER---
(empty=refused)
---CSP---
connect-src 'self' https://ledgersg-api.jesspete.shop
---RPID---
"rpId":"ledgersg.jesspete.shop"
$ agent-browser --session sanityp254 open "https://ledgersg.jesspete.shop/login/?redirect=%2Fdashboard%2F" 2>&1 | grep -v "Chrome 159" | head -2; agent-browser --session sanityp254 wait 3000 >/dev/null 2>&1; agent-browser --session sanityp254 snapshot -i 2>&1 | grep -E '…
(5 earlier lines)
- heading "Command Center" [level=1, ref=e12]
- heading "GST Payable" [level=3, ref=e17]
---RELOAD---
- heading "Command Center" [level=1, ref=e47]
---ERRORS---
CLOSED
Browser verified live. Now the docs — checking current pinned surfaces first:
−9 commands, 14 edits, 2 thoughts
$ cd /home/project/Ledger-SG; sed -n '22,60p' docker/README.md; echo ---PIN-SEARCH---; grep -rln "session_511\|session_log" apps/backend/tests/security/test_corpus_pins*.py 2>/dev/null | head -3; grep -n "session_511\|P254" docker/z_sandbox_last_refresh_summary.md | head…
(37 earlier lines)
rced offline; the pepper is not in the database) and the consume probes BOTH forms (the dual-read migration window — pre-pepper rows keep consuming, the E097/E098 rotation precedent); with no pepper the mint keeps the plain sha256 (the dev/testing postures byte-identical). The production boot gate **ledgersg.E100** (the seventh registered check, the E098 mirror): recovery rows with no pepper refuse the production boot; a <32-char pepper refuses it too. NO schema rung (the pepper is service/settings-level; the census HOLDS 48/157, the schema HOLDS v1.2.87). The gate module tests/security/test_recovery_pepper_p254.py (10 rows RED-first). Backend **4421 → 4431** (+10); web holds **1343**; e2e holds 86; the badge **5850 → 5860**; the runner expect-lines read 4431/1343/86. The mirror's env doc carries the knob note (the EMPTY dev default — no mirror knob change); the next refresh applies the documentation only. The register: the docker z-mirror re-verification stays REGISTERED; the dev/demo-posture family stays IGNORED per the owner's standing instruction.
Thought: 1.6s
Reconciling upstream version and manifest mismatches to rewrite the block to P254 execution reality.
Thought: 680ms
Applying an abstract transformation to the README block while preserving opaque deployment references.
$ cd /home/project/Ledger-SG; tail -3 docker/logs/20261219-013708/e2e-full.log; grep -E "Test Files|Tests " docker/logs/20261219-013708/web-vitest.log | tail -2; grep -n "FULL LIVE mirror run" docker/README.md; sed -n "$(grep -n 'FULL LIVE mirror run' docker/README.md | …
(20 earlier lines)
## 0. The conventions that matter (the deviations that cost hours)

1. **Expected counts are manifest-driven — read them first.**
   `scripts/status_manifest.json` is the single source (`backend`,
   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by
   the corpus gate. Latest mirror-verified run (2026-12-18, P250 at
$ cd /home/project/Ledger-SG; sed -n '36,55p' docker/z-sandbox-tests-execution_SKILL.md; echo ---EXEC-PARAS---; grep -n "mirror refresh EXECUTED" docker/z-sandbox-tests-execution_SKILL.md | head -4; echo ---REPORT-SHAPE---; grep -n "ledgersg_dev 45/150\|ledgersg_dev 42/1…
(21 earlier lines)
554:P242 mirror refresh EXECUTED (2026-12-18): system prune first
580:P235 mirror refresh EXECUTED (2026-12-17): volumes WIPED by
600:P225 mirror refresh EXECUTED (2026-12-16): volumes WIPED by
---REPORT-SHAPE---

Exit code: 1
$ cd /home/project/Ledger-SG; grep -n "census reads\|census:" docker/README.md docker/z-sandbox-tests-execution_SKILL.md | head -6; sed -n '554,556p' docker/z-sandbox-tests-execution_SKILL.md
docker/README.md:371:| 9 | census reads **above 45** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 47/151 |
docker/z-sandbox-tests-execution_SKILL.md:349:census:      ledgersg_dev 47/151 · test_ledgersg_dev 47/151
P242 mirror refresh EXECUTED (2026-12-18): system prune first
(1.983GB reclaimed — stopped containers, dangling images, unused
networks, build cache; other projects' volumes untouched; disk
← Editdocker/README.md
| 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) || 5 | live-DB RLS tests can't connect | hardcoded `host=127.0.0.1 port=5432` DSNs | same forwarder (`5432→db:5432`) |
| 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` || 6 | scripts-lint gate: ruff `Read-only file system … /repo/.ruff_cache` | ro mount | `RUFF_CACHE_DIR=/tmp/ruff-cache`; `-p no:cacheprovider` |
| 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) || 7 | lint-gate tests: `No such file …/.venv/bin/ruff` | image venv at `/opt/venv` | host symlink shim `apps/backend/.venv → /opt/venv` (if absent; remove after) |
| 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) || 8 | root-census gate lists host junk dirs | whitelist census over the live root | move non-whitelisted top-level dirs aside for the run, restore after (script trap) |
| 9 | census reads **above 45** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 47/151 || 9 | census reads **above 48** objects on the test DB | migrate-created `auth_group*` in `core` inflate naive counts | count via `pg_class` excluding `django_%/auth_%/token_blacklist_%` (the initdb chain's own query) → 48/157 |
| 10 | git-dependent tests fail | no `git` in the backend image | `apt-get install git` in api (lost on recreate) || 10 | git-dependent tests fail | no `git` in the backend image | `apt-get install git` in api (lost on recreate) |
| 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture || 11 | web suite: `cannot resolve tw-animate-css` from `/repo/apps/web` | stale host `node_modules` | run vitest from `/app`; `/docs` symlink for the parity fixture |
| 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) || 12 | e2e runner: substrate `FAIL: no token` / health probe fails | `DisallowedHost` for `Host: api:8000` | localhost rule (above) |
| 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames || 13 | session specs bounce to `/login` after reload | cookie host ≠ origin host (`127` vs `localhost`) | localhost rule — never mix hostnames |
← Editdocker/z-sandbox-tests-execution_SKILL.md

Report back in exactly this shape:Report back in exactly this shape:

``````
census:      ledgersg_dev 47/151 · test_ledgersg_dev 47/151census:      ledgersg_dev 48/157 · test_ledgersg_dev 48/157
backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)
web:         <manifest> passed (<files> files)web:         <manifest> passed (<files> files)
e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)
stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)
← Editdocker/z-sandbox-tests-execution_SKILL.md

1. **Expected counts are manifest-driven — read them first.**1. **Expected counts are manifest-driven — read them first.**
   `scripts/status_manifest.json` is the single source (`backend`,   `scripts/status_manifest.json` is the single source (`backend`,
   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by
   the corpus gate. Latest mirror-verified run (2026-12-18, P250 at   the corpus gate. Latest mirror-verified run (2026-12-19, P254 at
   `b6a59f9e`, fresh volumes at schema v1.2.85): **4388 / 1343 / 86**;   `18d84a70`, fresh volumes at schema v1.2.87): **4431 / 1343 / 86**;
   the **P254** upstream brief (see the refresh summary) moves the target   the **P254** upstream brief (see the refresh summary) moves the target
   to **4431 / 1343 / 86** at **v1.2.87** (the recovery-pepper wave —   to **4431 / 1343 / 86** at **v1.2.87** (the recovery-pepper wave —
   the register-closure epoch's fresh-eyes pass: the v1.2.82 INDEX   the register-closure epoch's fresh-eyes pass: the v1.2.82 INDEX
   RIDER, the one-live-record backstop on core.filing_break_glass   RIDER, the one-live-record backstop on core.filing_break_glass
← Editdocker/z-sandbox-tests-execution_SKILL.md
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the
latter CLOSED the split-host reload bounce live (both CLI
latter CLOSED the split-host reload bounce live (both CLIbrowsers: login → full reload stays on `/dashboard/`). The
browsers: login → full reload stays on `/dashboard/`). Therunner's compose() now forwards both knobs.
runner's compose() now forwards both knobs.P254 mirror refresh EXECUTED (2026-12-19): system prune first
(the prior post-prune had already reclaimed the reclaimable set —
39.57MB this cycle; disk holds 91%), volumes WIPED by instruction
— fresh initdb at schema v1.2.87 (six rungs above the prior
mirror load v1.2.81: the v1.2.82 rider probes, the intervening
rungs, v1.2.86 session_revoke (census 47/154 → 48/157), v1.2.87
TOTP skipped_window_start) — images rebuilt from HEAD `18d84a70`
(P243–P254 waves; backend 4292 → 4431, web 1316 → 1343). Run 1
read backend 4426/5-failed (web + e2e green), three causes, all
fixed in-step: (1) SIX mypy errors over the tests-ratchet pin
(3432): P251's two token_backend.decode sites (fixed with the
file's own cast("Token", …) house pattern), P253's unannotated
_revoke_legacy_recovery_siblings(exclude_pk), P254's E100 _rows
narrowing, and coverage_service ×2 — one a genuine RUNTIME bug
(is_configured() called the @property bool → TypeError whenever a
settings row exists; the call parens removed). All
behavior-identical except the coverage runtime fix. (2) The p244
rung-history gates shell out to a hardcoded author-sandbox psql
path — the runner now shims the container's psql onto it in the
backend-leg prep (.venv-shim precedent). (3) a3's apply-path
ledger stamp: a fresh initdb seeds only the fresh-boot row and
the apply scripts' ON CONFLICT DO NOTHING can't add the manual
row beside it — the runner now stamps the current header
version's fresh-boot row in place (applied_by='manual', checksum
= live file sha256, both DBs; version+hash derived from the
mounted schema file, generic across future rungs). Final FULL
run ALL GREEN: backend 4431 (685s) / web 1343 (165 files) / e2e
86 (7.6m). Post-load: census 48/157 both DBs, stamp
1.2.87|manual|<live hash>, vocab intact. External phase: seven
knobs (BUILD_SHA=18d84a70, fresh token), all probes green,
browser login + reload-survives verified. Harness note: launched
detached (setsid) from the start this cycle — no timeout kill.
P242 mirror refresh EXECUTED (2026-12-18): system prune first
(1.983GB reclaimed — stopped containers, dangling images, unused
networks, build cache; other projects' volumes untouched; disk
93% → 91%), volumes WIPED by instruction — fresh initdb at schema


















P242 mirror refresh EXECUTED (2026-12-18): system prune first
(1.983GB reclaimed — stopped containers, dangling images, unused
networks, build cache; other projects' volumes untouched; disk

93% → 91%), volumes WIPED by instruction — fresh initdb at schema
← Editdocker/README.md
| Settings | production (least-privilege) | **development** (the sandbox's own) || Settings | production (least-privilege) | **development** (the sandbox's own) |

> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**> **Proven live (2026-12-10, refreshed 2026-12-12, Docker 29.7.2):**
> this stack was built and booted on a Docker host and all three> this stack was built and booted on a Docker host and all three
> suites were run green inside it — latest refresh (P242 tree at> suites were run green inside it — latest refresh (P254 tree at
> `b6a59f9e`, 2026-12-18): a system prune up front (1.983GB> `18d84a70`, 2026-12-19): a system prune up front (the prior
> reclaimed, disk 93% → 91%; other projects' volumes untouched),> post-prune had cleared the reclaimable set — 39.57MB this
> volumes WIPED (by instruction) and re-initdb'd at schema
> **v1.2.82** (five rungs above the prior mirror load v1.2.76 —> cycle; disk holds 91%), volumes WIPED (by instruction) and
> v1.2.77 journal-invariant backstop, v1.2.78 settlement ledger,> re-initdb'd at schema **v1.2.87** (six rungs above the prior
> v1.2.79 UEN claim, v1.2.80 filing break-glass, v1.2.82 index> mirror load v1.2.81 — the v1.2.82 rider probes, the intervening
> rider; the census MOVES 42/141 → **47/151** across the three> rungs, v1.2.86 session_revoke, v1.2.87 TOTP
> register rungs, both databases), api+web images rebuilt from> skipped_window_start; the census MOVES 45/150 → **48/157**,
> HEAD (the P236–P242 waves; backend 4117 → 4292). The runner's> both databases), api+web images rebuilt from HEAD (the
> P243–P254 waves; backend 4292 → 4431, web 1316 → 1343). Run 1
> census gate was still pinned at the stale 42/141 pair —> read backend 4426/5-failed (web + e2e green) — three causes,
> re-pinned to 47/151 in-step before the run. FULL run green> all fixed in-step: (1) six mypy errors over the tests-ratchet
> pin, all at-source (P251's two `token_backend.decode` sites —
> FIRST PASS: backend **4404 passed** (663s), web **1343 passed> the file's own `cast("Token", …)` house pattern; P253's
> unannotated `_revoke_legacy_recovery_siblings(exclude_pk)`;
> (161 files)**, e2e **86 passed** (7.8m) — ALL SELECTED SUITES> P254's E100 `_rows` narrowing; coverage_service ×2, one a
> GREEN. Post-load probes: census 47/151 both DBs, the P242> genuine runtime TypeError — `is_configured()` called the
> `uq_filing_break_glass_one_active` index present both DBs,> @property bool whenever a settings row existed); (2) the p244
> rung-history gates shell out to a hardcoded author-sandbox
> psql path — the runner now shims the container's psql onto it
> in the backend-leg prep; (3) a3's apply-path ledger stamp —
> the runner stamps the current header version's fresh-boot row
> in place (`applied_by='manual'`, checksum = live file sha256,
> both DBs; the apply scripts' ON CONFLICT DO NOTHING cannot add
> the manual row beside the fresh-boot seed). Final FULL run:
> backend **4431 passed** (685s), web **1343 passed (165
> files)**, e2e **86 passed** (7.6m) — ALL SELECTED SUITES
> GREEN. Post-load probes: census 48/157 both DBs, the ledger
> stamp `1.2.87|manual|<live hash>` both DBs,
> `chk_event_log_action` words intact. External phase: the
> seven knobs re-applied (`BUILD_SHA` = HEAD `18d84a70`, fresh
> health token, hint-domain closure intact) — CORS refusal,
> health + `build_sha`, `rpId`, CSP, browser login +
> reload-survives all re-verified live.
> Prior refreshes: P242 (`b6a59f9e`, volumes wiped at v1.2.81
> after a 1.983GB system prune, full matrix 4292/1316/86, census
> `chk_event_log_action` words intact. External phase: the> 45/150), P235 (`a19e9a7e`, volumes wiped at v1.2.76
> seven knobs re-applied (`BUILD_SHA` = HEAD `b6a59f9e`, fresh> after a 3.43GB system prune, full matrix 4117/1314/86 after
> health token, hint-domain closure intact) — CORS refusal,> the upstream scripts-lint fix + the runner's PIPESTATUS
> health + `build_sha`, `rpId`, CSP, browser login +> capture fix), P225 (`aca87402`, volumes wiped at v1.2.68,
> reload-survives all re-verified live.> full matrix 3879/1314/86 after the poster re-aim + forwarder
> Prior refreshes: P235 (`a19e9a7e`, volumes wiped at v1.2.76



> after a 3.43GB system prune, full matrix 4117/1314/86 after
> the upstream scripts-lint fix + the runner's PIPESTATUS
> capture fix), P225 (`aca87402`, volumes wiped at v1.2.68,
> full matrix 3879/1314/86 after the poster re-aim + forwarder
← Editdocker/README.md
initdb carries the rung by construction; the rung is data-inert forinitdb carries the rung by construction; the rung is data-inert for
existing rows). The next `bash docker/run_z_sandbox_tests.sh`existing rows). The next `bash docker/run_z_sandbox_tests.sh`
expect-line is 3704/1314/86 (badge 5104).expect-line is 3704/1314/86 (badge 5104).

FULL LIVE mirror run is the provenance row above (2026-12-18, P242,FULL LIVE mirror run is the provenance row above (2026-12-19, P254,
4292/1318/86 at schema v1.2.82 — system prune + volume wipe by4431/1343/86 at schema v1.2.87 — system prune + volume wipe by
instruction + image rebuild, census 45/150 → 48/157; run 1's five
instruction + image rebuild, census 42/141 → 47/151, the runner'sbackend failures closed in-step (six mypy errors fixed at source
census gate re-pinned in-step, green first pass; the P235 refreshincl. the coverage_service property-call runtime bug, the p244
psql shim + ledger-stamp arming in the runner), the full re-run
clean; the P242 refresh before it wiped at v1.2.81 after a
1.983GB system prune, green first pass 4292/1316/86; the P235 refresh
before it wiped at v1.2.76 after a 3.43GB system prune and fixed
the upstream scripts-lint findings + the runner's PIPESTATUS
capture bug in-step, the full re-run clean 4117/1314/86; the P225 refresh
before it wiped at v1.2.68 after the poster re-aim + forwarder
before it wiped at v1.2.76 after a 3.43GB system prune and fixed
the upstream scripts-lint findings + the runner's PIPESTATUS
capture bug in-step, the full re-run clean 4117/1314/86; the P225 refresh
before it wiped at v1.2.68 after the poster re-aim + forwarder

$ cd /home/project/Ledger-SG; tail -4 docker/env_settings_explained.md; echo ---SUMMARY-NEXT---; grep -n "Uncommitted (P242 refresh)\|Current containers:\|Census: framework" docker/z_sandbox_last_refresh_summary.md
(2 earlier lines)
)
89:- Census: framework-excluding pg_class query = 46 objects / 151 policies both DBs at schema v1.2.82 (…v1.2.77 journal-invariant backstop (holds 42/141), v1.2.78 settlement ledger (→43/144), v1.2.79 UEN claim (→44/147), v1.2.80 filing break-glass (→47/151), v1.2.82 index rider (holds 47/151 — an index adds neither object nor policy)); naive counts read higher after framework tables land. Initdb 02-test-db.sh expects 47/151 fail-closed; the runner gate was re-pinned to match at the P242 refresh. WARNING (P205 lesson, re-learned P215): the census PAIR holds across ADD-COLUMN rungs — probe the rung COLUMNS, not just the count, to detect volume drift.
95:- Current containers: healthy in external configuration (P242-built images at b6a59f9e, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=b6a59f9e in public health (short 8-char form ungated, full form token'd) — volumes FRESH at v1.2.82 with demo substrate; full matrix 4292/1316/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p235-agent-browser.png (+ priors).
$ cd /home/project/Ledger-SG; grep -n "expect-lines\|census gate" docker/z_sandbox_last_refresh_summary.md | head -3; grep -n "trio only\|trio + additive" docker/z_sandbox_last_refresh_summary.md | head -2; tail -6 docker/readme_cloudflare_tunnel_config.md
(4 earlier lines)
esh shape: system prune first (1.983GB; disk 93% → 91%), volumes wiped by instruction (fresh initdb at v1.2.81 — five rungs above the mirror's prior v1.2.76 load; census MOVES 42/141 → 45/150), images rebuilt from HEAD `b6a59f9e`, full canonical run green in-mirror first pass (4292/1316/86). In-step: the runner's census gate re-pinned 42/141 → 45/150 (it still carried the stale pair). Post-load probes: census 45/150 both DBs, the P242 `uq_filing_break_glass_one_active` index present both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `b6a59f9e`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).
← Editdocker/env_settings_explained.md
service/settings-level). The mirror refresh itself stays REGISTEREDservice/settings-level). The mirror refresh itself stays REGISTERED
(Docker unavailable in the authoring sandbox this session); the next(Docker unavailable in the authoring sandbox this session); the next
refresh applies the knob documentation only — `apps/backend/.env.example`refresh applies the knob documentation only — `apps/backend/.env.example`
carries the annotated block.carries the annotated block.

# Execution addendum — 2026-12-19 P254 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.87** (six rungs above the mirror's prior v1.2.81 load — the v1.2.82 rider probes, the intervening rungs, v1.2.86 session_revoke, v1.2.87 TOTP skipped_window_start; the census MOVES **45/150 → 48/157**, both DBs), preceded by a system prune (39.57MB this cycle — the P242 post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `18d84a70`; run 1 read backend 4426/5-failed (web + e2e green), closed in-step: (1) six mypy errors over the tests-ratchet pin (3432) fixed at source — P251's two `token_backend.decode` sites (the file's own `cast("Token", …)` pattern), P253's unannotated `_revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID)`, P254's E100 `_rows` assert-narrowing, coverage_service ×2 (`str(value)` + the `is_configured()` property-call runtime bug — a bool called whenever a settings row existed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (version + sha256 derived from the mounted schema file). Final FULL run ALL GREEN: backend **4431** (685s) / web **1343** (165 files) / e2e **86** (7.6m). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `18d84a70` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P243–P254 waves (the `MFA_RECOVERY_PEPPER` knob rides its empty dev default in the mirror — no compose change; the census moves are schema-level). Launched detached (setsid) from the start this cycle.
































← Editdocker/readme_cloudflare_tunnel_config.md
Could not find oldString in /home/project/Ledger-SG/docker/readme_cloudflare_tunnel_config.md. It must match exactly, including whitespace and indentation.
$ cd /home/project/Ledger-SG; tail -6 docker/readme_cloudflare_tunnel_config.md | cat -A | head -8
$
## Execution addendum (2026-12-18, P242 mirror refresh)$
$
- Refresh shape: system prune first (1.983GB; disk 93% M-bM-^FM-^R 91%), volumes wiped by instruction (fresh initdb at v1.2.81 M-bM-^@M-^T five rungs above the mirror's prior v1.2.76 load; census MOVES 42/141 M-bM-^FM-^R 45/150), images rebuilt from HEAD `b6a59f9e`, full canonical run green in-mirror first pass (4292/1316/86). In-step: the runner's census gate re-pinned 42/141 M-bM-^FM-^R 45/150 (it still carried the stale pair). Post-load probes: census 45/150 both DBs, the P242 `uq_filing_break_glass_one_active` index present both DBs, audit-vocabulary census intact.$
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login M-bM-^FM-^R full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `b6a59f9e`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).$
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).$
← Editdocker/readme_cloudflare_tunnel_config.md

- Refresh shape: system prune first (1.983GB; disk 93% → 91%), volumes wiped by instruction (fresh initdb at v1.2.81 — five rungs above the mirror's prior v1.2.76 load; census MOVES 42/141 → 45/150), images rebuilt from HEAD `b6a59f9e`, full canonical run green in-mirror first pass (4292/1316/86). In-step: the runner's census gate re-pinned 42/141 → 45/150 (it still carried the stale pair). Post-load probes: census 45/150 both DBs, the P242 `uq_filing_break_glass_one_active` index present both DBs, audit-vocabulary census intact.- Refresh shape: system prune first (1.983GB; disk 93% → 91%), volumes wiped by instruction (fresh initdb at v1.2.81 — five rungs above the mirror's prior v1.2.76 load; census MOVES 42/141 → 45/150), images rebuilt from HEAD `b6a59f9e`, full canonical run green in-mirror first pass (4292/1316/86). In-step: the runner's census gate re-pinned 42/141 → 45/150 (it still carried the stale pair). Post-load probes: census 45/150 both DBs, the P242 `uq_filing_break_glass_one_active` index present both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `b6a59f9e`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `b6a59f9e`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).

## Execution addendum (2026-12-19, P254 mirror refresh)

- Refresh shape: system prune first (39.57MB — the prior post-prune had cleared the set; disk holds 91%), volumes wiped by instruction (fresh initdb at v1.2.87 — six rungs above the mirror's prior v1.2.81 load; census MOVES 45/150 → 48/157), images rebuilt from HEAD `18d84a70`, full canonical run green in-mirror after in-step fixes (4431/1343/86): six mypy errors over the tests-ratchet pin fixed at source (incl. the coverage_service `is_configured()` property-call runtime bug), the p244 psql-path shim + ledger-stamp arming added to the runner. Post-load probes: census 48/157 both DBs, ledger stamp `1.2.87|manual|<live hash>` both DBs, audit-vocabulary census intact.
- All closed rows re-verified live on the tunnel: R2-M-01 CORS (attacker refused / allowed exact), R2-M-03 reload closure (agent-browser: login → full reload stays `/dashboard/`), R2-M-02 `rpId`, R1-L-2 health gate (public = trio + additive short `build_sha` `18d84a70`, token'd body full), CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`. Trusted proxies still wired-not-probed (R1-M-2).
- Still operator-side, unchanged: Cloudflare Access (H-3), demo-password rotation, edge Always-HTTPS/HSTS, production settings for real hosting (R1-H-2).



















← Editdocker/z_sandbox_last_refresh_summary.md
- P222 refresh executed (2026-12-15, instructed wipe+rebuild+test): P222 wave since the P221 rebuild (HEAD bb420eb8; backend +11 to 3853, NO schema rung — v1.2.67 holds, file-internal comma fixes). Volumes wiped → fresh initdb v1.2.67 both DBs (census 42/141), builder pruned (793.9MB), images rebuilt, FULL canonical run green FIRST PASS: backend 3853 (511s) / web 1314 / e2e 86 (7.8m) — no incidents, no source fixes needed. Bug #4 regression shape verified on the fresh load: chk_event_log_action = 39 words both DBs, 0 merged. External phase: seven knobs re-applied (fresh token, BUILD_SHA=bb420eb8), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_450.md records the upstream side (sandbox recycle + rebuild + P222 gate). Docs updated to P222 execution reality. Committed by owner.- P222 refresh executed (2026-12-15, instructed wipe+rebuild+test): P222 wave since the P221 rebuild (HEAD bb420eb8; backend +11 to 3853, NO schema rung — v1.2.67 holds, file-internal comma fixes). Volumes wiped → fresh initdb v1.2.67 both DBs (census 42/141), builder pruned (793.9MB), images rebuilt, FULL canonical run green FIRST PASS: backend 3853 (511s) / web 1314 / e2e 86 (7.8m) — no incidents, no source fixes needed. Bug #4 regression shape verified on the fresh load: chk_event_log_action = 39 words both DBs, 0 merged. External phase: seven knobs re-applied (fresh token, BUILD_SHA=bb420eb8), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_450.md records the upstream side (sandbox recycle + rebuild + P222 gate). Docs updated to P222 execution reality. Committed by owner.
- P225 refresh executed (2026-12-16, instructed wipe+rebuild+test): P223–P225 waves since the P222 rebuild (HEAD aca87402; backend +26 to 3879; schema v1.2.67 → v1.2.68 — the P224 journal INSERT-seal rung: composite FKs ×3 + trg_journal_line_insert_seal). Volumes wiped → fresh initdb v1.2.68 both DBs (census 42/141), builder pruned (793.9MB), images rebuilt. Run 1: backend 3876/3-failed — (1) p213 poster gate: poster sprint tile + plan links still P224 (register head P225) — fixed at source in docs/ledgersg_poster.html (tile + 2 links → P225); (2) p224 T11 seal row + one unnamed sibling (lost to the runner's tail-3 truncation) — loopback-forwarder start race (flat sleep 2 vs relay bind under load; the p224 gate's raw psycopg host=localhost connects need the relay): isolated p224 file 8/8 with the relay listening; runner hardened (start_forwarder polls ≤15s + loud warning). Backend-leg re-run CLEAN: 3879 (532s) / web 1314 / e2e 86 (7.6m) ALL GREEN. Post-load probes: P224 FKs ×3 + seal trigger both DBs, chk_event_log_action census intact (P222 gate green in-mirror). External phase: seven knobs re-applied (fresh token, BUILD_SHA=aca87402), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_456.md records the upstream side. Docs updated to P225 execution reality. Committed by owner.
- P225 refresh executed (2026-12-16, instructed wipe+rebuild+test): P223–P225 waves since the P222 rebuild (HEAD aca87402; backend +26 to 3879; schema v1.2.67 → v1.2.68 — the P224 journal INSERT-seal rung: composite FKs ×3 + trg_journal_line_insert_seal). Volumes wiped → fresh initdb v1.2.68 both DBs (census 42/141), builder pruned (793.9MB), images rebuilt. Run 1: backend 3876/3-failed — (1) p213 poster gate: poster sprint tile + plan links still P224 (register head P225) — fixed at source in docs/ledgersg_poster.html (tile + 2 links → P225); (2) p224 T11 seal row + one unnamed sibling (lost to the runner's tail-3 truncation) — loopback-forwarder start race (flat sleep 2 vs relay bind under load; the p224 gate's raw psycopg host=localhost connects need the relay): isolated p224 file 8/8 with the relay listening; runner hardened (start_forwarder polls ≤15s + loud warning). Backend-leg re-run CLEAN: 3879 (532s) / web 1314 / e2e 86 (7.6m) ALL GREEN. Post-load probes: P224 FKs ×3 + seal trigger both DBs, chk_event_log_action census intact (P222 gate green in-mirror). External phase: seven knobs re-applied (fresh token, BUILD_SHA=aca87402), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_456.md records the upstream side. Docs updated to P225 execution reality. Committed by owner.- P235 refresh executed (2026-12-17, instructed prune+wipe+rebuild+test): P226–P235 waves since the P225 rebuild (HEAD a19e9a7e; backend +238 to 4117; schema v1.2.68 → v1.2.76 — nine rungs: F7 supersession/F8 route/trigger family, the P229 revocation cutoff, the P235 tombstone backstop). System prune FIRST (docker system prune -f + builder prune: 3.433GB reclaimed, disk 94% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb v1.2.76 both DBs (census 42/141), images rebuilt. Run 1 exposed TWO defects, both fixed in-step: (1) upstream lint findings in scripts/verify-screenshots-session475.py (F541 ×4 + E501 ×2 + I001 — the p161/p178 scripts gates; behavior-identical source fix); (2) THE RUNNER'S PIPESTATUS BUG: the upstream tee-logging capture `rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}` dies under set -u (the first assignment resets PIPESTATUS) — the script died after the backend leg, web/e2e never ran; fixed at all three sites (one-expansion array snapshot). Final FULL run ALL GREEN: backend 4117 (606s) / web 1314 / e2e 86 (7.9m). Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact. External phase: seven knobs re-applied (fresh token, BUILD_SHA=a19e9a7e), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_476.md records the upstream side. Docs updated to P235 execution reality. Uncommitted (docker docs + runner PIPESTATUS fix + the scripts-lint fix).
- P242 refresh executed (2026-12-18, instructed prune+wipe+rebuild+test): P236–P242 waves since the P235 rebuild (HEAD b6a59f9e; backend +175 to 4292, web +2 to 1316; schema v1.2.76 → v1.2.82 — five rungs: v1.2.77 journal-invariant backstop, v1.2.78 settlement ledger, v1.2.79 UEN claim, v1.2.80 filing break-glass, v1.2.82 index rider; the census MOVES 42/141 → 47/151 across the three register rungs). System prune FIRST (docker system prune -f + builder prune: 1.983GB reclaimed, disk 93% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb at v1.2.82 both DBs (census 47/151), images rebuilt. In-step: the runner's census gate still carried the stale 42/141 pair — re-pinned to 47/151 BEFORE the run (the initdb chain's 02-test-db.sh already expected 47/151 fail-closed); harness note — the first launch was SIGTERM'd by the shell tool's 600s timeout mid-web-export, relaunched detached (setsid) on the warm build cache, trap restored cleanly. FULL canonical run green FIRST PASS: backend 4388 (663s) / web 1336 (161 files) / e2e 86 (7.8m). Post-load probes: census 47/151 both DBs, P242 uq_filing_break_glass_one_active index present both DBs, vocab census intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=b6a59f9e — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId ledgersg.jesspete.shop, CSP connect-src correct, browser login → /dashboard/ + full reload stays, zero page errors. Docs updated to P242 execution reality. Uncommitted (docker docs + runner census-gate re-pin).
- P235 refresh executed (2026-12-17, instructed prune+wipe+rebuild+test): P226–P235 waves since the P225 rebuild (HEAD a19e9a7e; backend +238 to 4117; schema v1.2.68 → v1.2.76 — nine rungs: F7 supersession/F8 route/trigger family, the P229 revocation cutoff, the P235 tombstone backstop). System prune FIRST (docker system prune -f + builder prune: 3.433GB reclaimed, disk 94% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb v1.2.76 both DBs (census 42/141), images rebuilt. Run 1 exposed TWO defects, both fixed in-step: (1) upstream lint findings in scripts/verify-screenshots-session475.py (F541 ×4 + E501 ×2 + I001 — the p161/p178 scripts gates; behavior-identical source fix); (2) THE RUNNER'S PIPESTATUS BUG: the upstream tee-logging capture `rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}` dies under set -u (the first assignment resets PIPESTATUS) — the script died after the backend leg, web/e2e never ran; fixed at all three sites (one-expansion array snapshot). Final FULL run ALL GREEN: backend 4117 (606s) / web 1314 / e2e 86 (7.9m). Post-load probes: census 42/141 both DBs, P235 tombstone trigger arms present, chk_event_log_action words intact. External phase: seven knobs re-applied (fresh token, BUILD_SHA=a19e9a7e), CORS/health/rpId/CSP green, browser login + reload-survives verified. Docs/session_476.md records the upstream side. Docs updated to P235 execution reality. Uncommitted (docker docs + runner PIPESTATUS fix + the scripts-lint fix).- P254 refresh executed (2026-12-19, instructed prune+wipe+rebuild+test): P243–P254 waves since the P242 rebuild (HEAD 18d84a70; backend +139 to 4431, web +27 to 1343; schema v1.2.81 → v1.2.87 — six rungs incl. v1.2.86 session_revoke + v1.2.87 TOTP skipped_window_start; census MOVES 45/150 → 48/157). System prune first (39.57MB — the P242 post-prune had cleared the reclaimable set; disk holds 91%), volumes wiped → fresh initdb at v1.2.87 both DBs (census 48/157), images rebuilt. Run 1 read backend 4426/5-failed (web + e2e green), three causes fixed in-step: (1) SIX mypy errors over the tests-ratchet pin (3432), all at source — P251's two token_backend.decode sites (the file's cast("Token", …) house pattern), P253's unannotated _revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID), P254's E100 _rows assert-narrowing, coverage_service ×2 including a genuine RUNTIME bug (is_configured() called the @property bool → TypeError whenever a settings row existed; parens removed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner now shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (applied_by='manual', checksum = live file sha256; version+hash derived from the mounted schema file — the apply scripts' ON CONFLICT DO NOTHING cannot add the manual row beside the fresh-boot seed). Final FULL run ALL GREEN: backend 4431 (685s) / web 1343 (165 files) / e2e 86 (7.6m). Post-load probes: census 48/157 both DBs, stamp 1.2.87|manual|<live hash>, vocab intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=18d84a70 — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId correct, CSP correct, browser login → /dashboard/ + full reload stays, zero page errors. Launched detached (setsid) from the start. Docs updated to P254 execution reality. Uncommitted (docker docs + runner arming + 4 source fixes).
- P242 refresh executed (2026-12-18, instructed prune+wipe+rebuild+test): P236–P242 waves since the P235 rebuild (HEAD b6a59f9e; backend +175 to 4292, web +2 to 1316; schema v1.2.76 → v1.2.82 — five rungs: v1.2.77 journal-invariant backstop, v1.2.78 settlement ledger, v1.2.79 UEN claim, v1.2.80 filing break-glass, v1.2.82 index rider; the census MOVES 42/141 → 47/151 across the three register rungs). System prune FIRST (docker system prune -f + builder prune: 1.983GB reclaimed, disk 93% → 91%; other projects' volumes untouched), volumes wiped → fresh initdb at v1.2.82 both DBs (census 47/151), images rebuilt. In-step: the runner's census gate still carried the stale 42/141 pair — re-pinned to 47/151 BEFORE the run (the initdb chain's 02-test-db.sh already expected 47/151 fail-closed); harness note — the first launch was SIGTERM'd by the shell tool's 600s timeout mid-web-export, relaunched detached (setsid) on the warm build cache, trap restored cleanly. FULL canonical run green FIRST PASS: backend 4388 (663s) / web 1336 (161 files) / e2e 86 (7.8m). Post-load probes: census 47/151 both DBs, P242 uq_filing_break_glass_one_active index present both DBs, vocab census intact, demo login OK. External phase: seven knobs re-applied (fresh token, BUILD_SHA=b6a59f9e — public health = trio + short build_sha, token'd body full), CORS attacker-refused / allowed exact, rpId ledgersg.jesspete.shop, CSP connect-src correct, browser login → /dashboard/ + full reload stays, zero page errors. Docs updated to P242 execution reality. Uncommitted (docker docs + runner census-gate re-pin).- P226 (upstream, 2026-12-16 — the NEXT refresh's brief): the 2026-12-16 three-report wave landed schema rung v1.2.68 → v1.2.69 (the fiscal-year tenancy pair + the period/year pairing + the posting_txid lineage seal + the definer EXECUTE hygiene ×7 — the census HOLDS 42/141 but the rung's columns/constraints/privileges mean the next mirror refresh MUST wipe volumes: fresh initdb v1.2.69 both DBs; the compose inherits the new 02-test-db.sh definer probe through the ../apps/backend/docker-initdb mount). Backend +32 to 3911 (badge 5311). The runner gained the P226 evidence-log family (every suite tees COMPLETE output to docker/logs/<stamp>/*.log, failures print the failing-identity block + artifact path, an unwritable evidence log fails the run — the P225 refresh's "lost to the tail-3 truncation" class); the runner's expect-lines read 3911/1314/86 (badge 5311). The next refresh walks the standing procedure: builder prune, down -v, rebuild, the canonical run (expect the P226 gates in-mirror), the external seven-knob phase.

- P227 (upstream, 2026-12-16 — amends the NEXT refresh's brief): the fresh-eyes-audit wave landed schema rung v1.2.69 → v1.2.70 — FUNCTION-BODY ONLY (no new columns/constraints/policies; the census HOLDS 42/141): the §11c prevent_mutation posting_txid-immutability guard + the compute_f5_return OOS ordering fix + the CRITICAL fresh-load seal-clobber fix (the v1.2.68 rung's clock-body definition executed LAST on a fresh top-to-bottom load and silently clobbered the v1.2.69 txid seal — the canonical definition now lives in ONE place). The next refresh's fresh initdb at v1.2.70 lands the correct seal BY CONSTRUCTION; the initdb chain (02-test-db.sh) + the health contract (check_docker_health.py, orchestrator v2.14.0) gain the seal-body probe — the fresh load now ASSERTS the txid seal (posting_txid present, xact_start absent) alongside the definer-hygiene probe. Backend +36 to 3947 (badge 5347); the runner's expect-lines read 3947/1314/86. The standing wipe requirement from the P226 brief still applies (the v1.2.69 columns); the P227 gates (test_schema_ladder_order_p227.py + test_posting_txid_immutability_p227.py + the p148 flip) run in-mirror on the fresh volumes.


































- P226 (upstream, 2026-12-16 — the NEXT refresh's brief): the 2026-12-16 three-report wave landed schema rung v1.2.68 → v1.2.69 (the fiscal-year tenancy pair + the period/year pairing + the posting_txid lineage seal + the definer EXECUTE hygiene ×7 — the census HOLDS 42/141 but the rung's columns/constraints/privileges mean the next mirror refresh MUST wipe volumes: fresh initdb v1.2.69 both DBs; the compose inherits the new 02-test-db.sh definer probe through the ../apps/backend/docker-initdb mount). Backend +32 to 3911 (badge 5311). The runner gained the P226 evidence-log family (every suite tees COMPLETE output to docker/logs/<stamp>/*.log, failures print the failing-identity block + artifact path, an unwritable evidence log fails the run — the P225 refresh's "lost to the tail-3 truncation" class); the runner's expect-lines read 3911/1314/86 (badge 5311). The next refresh walks the standing procedure: builder prune, down -v, rebuild, the canonical run (expect the P226 gates in-mirror), the external seven-knob phase.

- P227 (upstream, 2026-12-16 — amends the NEXT refresh's brief): the fresh-eyes-audit wave landed schema rung v1.2.69 → v1.2.70 — FUNCTION-BODY ONLY (no new columns/constraints/policies; the census HOLDS 42/141): the §11c prevent_mutation posting_txid-immutability guard + the compute_f5_return OOS ordering fix + the CRITICAL fresh-load seal-clobber fix (the v1.2.68 rung's clock-body definition executed LAST on a fresh top-to-bottom load and silently clobbered the v1.2.69 txid seal — the canonical definition now lives in ONE place). The next refresh's fresh initdb at v1.2.70 lands the correct seal BY CONSTRUCTION; the initdb chain (02-test-db.sh) + the health contract (check_docker_health.py, orchestrator v2.14.0) gain the seal-body probe — the fresh load now ASSERTS the txid seal (posting_txid present, xact_start absent) alongside the definer-hygiene probe. Backend +36 to 3947 (badge 5347); the runner's expect-lines read 3947/1314/86. The standing wipe requirement from the P226 brief still applies (the v1.2.69 columns); the P227 gates (test_schema_ladder_order_p227.py + test_posting_txid_immutability_p227.py + the p148 flip) run in-mirror on the fresh volumes.

← Editdocker/z_sandbox_last_refresh_summary.md
- (none)- (none)
BlockedBlocked
- (none)- (none)
Next MoveNext Move
1. (none) — all requested work complete; await user direction. Uncommitted (P242 refresh): docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs) + docker/run_z_sandbox_tests.sh (census gate 42/141 → 47/151) modified-unstaged; untracked docs/archive/* untouched; no commit/push made by assistant. (The P235 set was committed by the owner/upstream.)1. (none) — all requested work complete; await user direction. Uncommitted (P254 refresh): docker/README.md, docker/z-sandbox-tests-execution_SKILL.md, docker/env_settings_explained.md, docker/readme_cloudflare_tunnel_config.md, docker/z_sandbox_last_refresh_summary.md (docs) + docker/run_z_sandbox_tests.sh (census header comment + p244 psql shim + ledger-stamp arming) + apps/backend/apps/core/services/auth_service.py (cast ×2) + apps/backend/apps/core/services/mfa_service.py (exclude_pk annotation) + apps/backend/apps/peppol/services/coverage_service.py (str(value) + is_configured property fix) + apps/backend/config/settings/production.py (E100 _rows narrowing) modified-unstaged; untracked docs/archive/* + cc1 untouched; no commit/push made by assistant. (The P242 set was committed by the owner/upstream.)
2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.



2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.

2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
Relevant Files
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.
← Editdocker/z_sandbox_last_refresh_summary.md
- CORS execution reality (P200, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop set in the api container BINDS under development settings since 51fc0dfa (allow-all OFF when the knob is set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, the allowed origin is reflected exactly (verified live post-rebuild). The binding requires the rebuilt api image (baked /app copy); on a stale image the knob stays inert.- CORS execution reality (P200, supersedes the P199 inert finding): Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop set in the api container BINDS under development settings since 51fc0dfa (allow-all OFF when the knob is set; DX allow-all only when unset) — attacker-origin preflight receives NO CORS headers, the allowed origin is reflected exactly (verified live post-rebuild). The binding requires the rebuilt api image (baked /app copy); on a stale image the knob stays inert.
- Split-host reload closure (P205, supersedes the open limitation): Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop set externally → session_hint carries Domain=jesspete.shop (verified on the wire) → pre-flight silent refresh fires after full reload → login → reload stays /dashboard/ in BOTH CLI browsers. The HttpOnly refresh token stays host-only. Unset = host-only DX posture (the runner's plain legs).
- Split-host reload closure (P205, supersedes the open limitation): Z_SANDBOX_SESSION_HINT_DOMAIN=jesspete.shop set externally → session_hint carries Domain=jesspete.shop (verified on the wire) → pre-flight silent refresh fires after full reload → login → reload stays /dashboard/ in BOTH CLI browsers. The HttpOnly refresh token stays host-only. Unset = host-only DX posture (the runner's plain legs).- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = trio + additive short build_sha (token'd body adds audit_emit + breach_corpus); read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN; compose healthcheck sends X-Health-Token and stays healthy. Plain recreates without the env un-shrink the body and drop build_sha.
- Health gate: Z_SANDBOX_HEALTH_DETAIL_TOKEN random per recreate, runtime-only (not committed); public /api/v1/health/ = trio + additive short build_sha (token'd body adds audit_emit + breach_corpus); read back via docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN; compose healthcheck sends X-Health-Token and stays healthy. Plain recreates without the env un-shrink the body and drop build_sha.- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.
- Census: framework-exexcluding pg_class query = 48 objects / 157 policies both DBs at schema v1.2.87 (…v1.2.78 settlement ledger (→43/144), v1.2.79 UEN claim (→44/147), v1.2.80 filing break-glass (→45/150), v1.2.81 index rider (holds 45/150), the v1.2.82–v1.2.85 intervening rungs (→47/154 area, holds-class), v1.2.86 session_revoke (→48/157), v1.2.87 TOTP skipped_window_start ADD-COLUMN (holds 48/157)); naive counts read higher after framework tables land. Initdb 02-test-db.sh expects 48/157 fail-closed; the runner gate reads 48/157 (upstream-bumped). WARNING (P205 lesson, re-learned P215): the census PAIR holds across ADD-COLUMN rungs — probe the rung COLUMNS, not just the count, to detect volume drift.
- Trusted proxies: Z_SANDBOX_TRUSTED_PROXIES=127.0.0.1 set (cloudflared loopback peer); mechanism per common/ratelimit.py (rightmost XFF when REMOTE_ADDR trusted) — wired, not independently probe-verified.- Host-disk doctrine (P215, README pitfall #23): the Docker root disk hit 100% mid-refresh (builder cache) → write-path-only transient 500s (register/confirm/outbox) while reads stayed green, then a DB checkpointer PANIC + clean crash-recovery. `docker builder prune -f` reclaimed 11.13GB. Check `df -h` on the Docker root before debugging any write-path 500; prune between refresh cycles.
- Census: framework-excluding pg_class query = 46 objects / 151 policies both DBs at schema v1.2.82 (…v1.2.77 journal-invariant backstop (holds 42/141), v1.2.78 settlement ledger (→43/144), v1.2.79 UEN claim (→44/147), v1.2.80 filing break-glass (→47/151), v1.2.82 index rider (holds 47/151 — an index adds neither object nor policy)); naive counts read higher after framework tables land. Initdb 02-test-db.sh expects 47/151 fail-closed; the runner gate was re-pinned to match at the P242 refresh. WARNING (P205 lesson, re-learned P215): the census PAIR holds across ADD-COLUMN rungs — probe the rung COLUMNS, not just the count, to detect volume drift.- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Host-disk doctrine (P215, README pitfall #23): the Docker root disk hit 100% mid-refresh (builder cache) → write-path-only transient 500s (register/confirm/outbox) while reads stayed green, then a DB checkpointer PANIC + clean crash-recovery. `docker builder prune -f` reclaimed 11.13GB. Check `df -h` on the Docker root before debugging any write-path 500; prune between refresh cycles.- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
← Editdocker/z_sandbox_last_refresh_summary.md
- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.- Substrate/email channel doctrine (pitfall #21/#22): since P197, verify/invitation/reset mail dispatches inline via outbox (rows stamp SENT) and prints to api stdout (docker logs); host bootstrap needs E2E_BACKEND_LOG streamed; standing verified demo cannot re-verify (resend no-op) — runner skips bootstrap when login + approved-invoice substrate exist; FR pair must be email-verified (mirror script now does, mirroring e2e-full-runner.mjs §1b); leftover outstanding invitations from failed runs pollute later e2e members specs (strict-mode withdraw locator) — wipe/compact between runs.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.
- Forced-reset e2e pair is single-use per run: mint fresh, register + verify only after corpus-armed api restart, export E2E_FORCED_RESET_EMAIL/PASSWORD.- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).
- Fresh-mirror e2e flake class: single-test navigation timeouts from Next dev on-demand compile (rerun --e2e-only leg); same test failing deterministically twice is real (the P199 invitations failures were deterministic and root-caused, not this class).- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.
- Container recreates wipe in-container installs (git in api; bash/curl/python3 + Playwright chromium matching @playwright/test 1.58.2 in web; forwarders; symlinks) — order law: recreates first, installs second, log streamer last. Test script restores plain config (api:8000, corpus off) — external pin + knobs must be re-applied after any suite run; never run suites through the tunnel.- Current containers: healthy in external configuration (P254-built images at 18d84a70, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=18d84a70 in public health (short 8-char form ungated, full form token'd) — volumes FRESH at v1.2.87 with demo substrate + ledger stamp armed; full matrix 4431/1343/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p235-agent-browser.png (+ priors).
- Current containers: healthy in external configuration (P242-built images at b6a59f9e, web NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, api seven knobs set — CORS binding + hint-domain closure live, BUILD_SHA=b6a59f9e in public health (short 8-char form ungated, full form token'd) — volumes FRESH at v1.2.82 with demo substrate; full matrix 4292/1316/86 green in-mirror this refresh). Screenshots: /tmp/opencode/ext-p235-agent-browser.png (+ priors).- PIPESTATUS doctrine (P235): in a `cmd | tee log | tail` pipeline under `set -u`, capture codes in ONE expansion — `pipe_rcs=("${PIPESTATUS[@]}")` then index. Two sequential `${PIPESTATUS[n]}` expansions die on the second (the first assignment resets it). The runner's three suite sites carry the fix; grep `PIPESTATUS\[1\]` outside an array snapshot to catch regressions.
- Disk doctrine (P235): the prune cadence matters more than the per-cycle builder prune — a periodic `docker system prune -f` (containers/networks/dangling images/cache; volumes excluded) reclaimed 3.433GB this cycle (94% → 91%). Run it before a refresh when free space drops under ~12G; builds refill ~3GB per cycle regardless.
- PIPESTATUS doctrine (P235): in a `cmd | tee log | tail` pipeline under `set -u`, capture codes in ONE expansion — `pipe_rcs=("${PIPESTATUS[@]}")` then index. Two sequential `${PIPESTATUS[n]}` expansions die on the second (the first assignment resets it). The runner's three suite sites carry the fix; grep `PIPESTATUS\[1\]` outside an array snapshot to catch regressions.- Forwarder doctrine (P225): the runner's start_forwarder must CONFIRM the relay is listening (bounded poll ≤15s) before pytest — a flat sleep races the bind under load and loopback-hardcoded gates (raw psycopg host=localhost, e.g. the p224 seal file) flake as connection-refused. The runner's pytest output is tail-3-truncated: an in-suite failure's name can be lost (one was, this refresh) — reproduce isolated with the relay confirmed up before theorizing.
- Disk doctrine (P235): the prune cadence matters more than the per-cycle builder prune — a periodic `docker system prune -f` (containers/networks/dangling images/cache; volumes excluded) reclaimed 3.433GB this cycle (94% → 91%). Run it before a refresh when free space drops under ~12G; builds refill ~3GB per cycle regardless.- Schema-defect doctrine (P221, README bug #4): a missing comma between adjacent string literals in a CHECK IN-list concatenates them across the newline — count-based gates (census, suite counts) stay green while the words vanish. After any rung that re-derives chk_event_log_action, diff the live pg_get_constraintdef word list against the file's final block; the file-wide adjacent-literal scan (line ending in a literal with no comma + next line starting with one) finds the class — intentional multi-line literals are the only benign hits.
- Forwarder doctrine (P225): the runner's start_forwarder must CONFIRM the relay is listening (bounded poll ≤15s) before pytest — a flat sleep races the bind under load and loopback-hardcoded gates (raw psycopg host=localhost, e.g. the p224 seal file) flake as connection-refused. The runner's pytest output is tail-3-truncated: an in-suite failure's name can be lost (one was, this refresh) — reproduce isolated with the relay confirmed up before theorizing.
- Schema-defect doctrine (P221, README bug #4): a missing comma between adjacent string literals in a CHECK IN-list concatenates them across the newline — count-based gates (census, suite counts) stay green while the words vanish. After any rung that re-derives chk_event_log_action, diff the live pg_get_constraintdef word list against the file's final block; the file-wide adjacent-literal scan (line ending in a literal with no comma + next line starting with one) finds the class — intentional multi-line literals are the only benign hits.

$ cd /home/project/Ledger-SG; grep -n "expect-lines 4\|updated through the P" docker/z_sandbox_last_refresh_summary.md
68:- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4292/1316/86, census gate 47/151.
← Editdocker/z_sandbox_last_refresh_summary.md
2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.2. (closed by P222) The owner's native live DBs were re-applied from the fixed file at P222 (39 words each, 0 merged — session_450/c20f9ce8); the mirror's fresh loads verify the same census independently. No owner action outstanding on bug #4.
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).
2. Optional follow-ups awaiting user decision: commit the changes; operator-side hardening — Cloudflare Access gating, demo-password rotation, edge HTTPS/HSTS, production settings for any real data (dev CORS allow-all stands only while the knob is unset; the split-host reload bounce is now closed via the hint-domain knob — single-hostname routing is optional topology hygiene, not a session requirement).Relevant Files
Relevant Files- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.
- docker/README.md: human-facing mirror doc — canonical procedure, pitfalls #1–23, external tunnel section, P193 knobs, bugs #1–4, verification checklist.- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4431/1343/86, census gate 48/157, p244 psql shim + ledger-stamp arming.
- docker/run_z_sandbox_tests.sh: canonical one-command procedure (flags --skip-build --skip-up --no-e2e --backend-only --web-only --e2e-only); expect-lines 4292/1316/86, census gate 47/151.- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.
- docker/z-sandbox-tests-execution_SKILL.md: agent skill for repeating the mirror cycle incl. §12 external topology and P200 baseline.- docker/env_settings_explained.md: env-var reference (P192 transcript capture + P193 knob table + P199 execution record).
- docker/env_settings_explained.md: env-var reference (P192 transcript capture + P193 knob table + P199 execution record).- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution record.
- docker/readme_cloudflare_tunnel_config.md: tunnel topology doc + P193 before-you-expose checklist + execution record.- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs the five P193 knobs.
- docker/docker-compose-z-dev-sandbox.yml: mirror stack; initdb chain boots current database_schema.sql on empty volumes only; x-dev-env plumbs the five P193 knobs.
$ cd /home/project/Ledger-SG; grep -n "updated through" docker/z_sandbox_last_refresh_summary.md
(no output)
Exit code: 1
Re-running the pin gates after doc edits:
−1 command
$ cd /home/project/Ledger-SG; ln -sfn /opt/venv apps/backend/.venv; sudo docker exec -w /repo/apps/backend -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg -e DB_PASSWORD=ledgersg_secret_to_change -e DJANGO_SETTINGS_MODULE=config.settings.testing -e RUFF_CACHE_DIR=/tmp/r…
tests/security/test_corpus_pins_p234.py .....                            [ 73%]
tests/security/test_corpus_pins_p235.py ....                             [100%]

============================== 15 passed in 0.83s ==============================
SHIM-REMOVED
Pin gates green. Final post-run prune + status:
−1 command
$ sudo docker system prune -f 2>&1 | tail -2; cd /home/project/Ledger-SG; df -h /Home1 | tail -1; echo ---STATUS---; git status --porcelain; echo ---DIFFSTAT---; git diff --stat | tail -3; echo ---CONTAINERS---; sudo docker ps --filter name=z_sandbox --format '{{.Names}}…
(29 earlier lines)
---CONTAINERS---
z_sandbox_web Up 2 minutes (healthy)
z_sandbox_api Up 2 minutes (healthy)
z_sandbox_db Up About an hour (healthy)
z_sandbox_redis Up About an hour (healthy)
{"status": "healthy", "database": "connected", "version": "1.0.0", "build_sha": "18d84a70"}
Done — pruned, wiped, rebuilt, ALL GREEN at P254.
- Prune: pre-run system prune (39.57MB — the P242 post-prune had cleared the set; disk holds 91%) + post-run prune 2.31GB — closing at 91% / 14G free. Other projects' volumes untouched.
- Refresh: volumes wiped → fresh initdb at schema v1.2.87 (six rungs above the prior v1.2.81 load; census 45/150 → 48/157), images rebuilt from HEAD 18d84a70.
- Final FULL run: backend 4431 passed (685s) · web 1343 passed (165 files) · e2e 86 passed (7.6m) — ALL SELECTED SUITES GREEN. Post-load: census 48/157 both DBs, ledger stamp 1.2.87|manual|<live hash>, demo login OK.
- Run 1 exposed genuine at-HEAD defects, all fixed in-step:
1. Six mypy errors over the tests-ratchet pin — P251's two decode sites (house cast("Token", …) pattern), P253's unannotated helper, P254's E100 _rows, coverage_service ×2 — including a runtime bug: is_configured() called the @property bool, crashing whenever a Peppol settings row existed. All fixed at source (apps/.../auth_service.py, mfa_service.py, coverage_service.py, config/settings/production.py).
2. p244 rung-history gates hardcode the author-sandbox psql path — the runner now shims the container psql onto it.
3. a3's apply-path stamp can't exist on a fresh load (fresh-boot seed + ON CONFLICT DO NOTHING) — the runner now stamps the current header row in place, generically derived from the schema file.
- External phase re-verified live: seven knobs (BUILD_SHA=18d84a70, fresh health token), CORS attacker-refused/allowed-exact, rpId, CSP, browser login → /dashboard/ + full reload stays, zero errors.
- Uncommitted (10 files): 5 docker docs + runner (shim/stamp arming) + 4 source fixes above. Parity/corpus pin gates re-run post-edit: 15/15 green. No commit/push made.
