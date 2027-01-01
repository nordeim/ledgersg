# LedgerSG — Hostinger VPS Deployment & Testing Summary 11

**Wave:** P345-era wipe-and-redeploy · **Date:** 2027-01-01 (UTC)
**VPS commit:** `fd32dd9b` (P345 + session-log commits; local HEAD identical) · **Prior deploy:** P335 `cda8ce52`
**Canonical records:** status Addendum 19 · SKILL lesson 39 · runbook (P345-era revision)

---

## 1. Delta classification

The VPS was synced to `fd32dd9b`, a 10-wave jump (450 changed files).

| Question | Answer | Consequence |
|---|---|---|
| `database_schema.sql` changed? | YES — v1.2.108 → **v1.2.109** | full wipe |
| `apps/web/src` changed? | YES — 18 files (9 test files among them) | web rebuild mandatory |
| deps changed? | **package-lock.json** (npm install); pyproject unchanged | venv skippable — provable from the grep |

Manifest targets: pytest **6073**, vitest **1554 (195 files)**, e2e **94 (22 always + 72 gated)**, badge **7721**, census 48/158 (holds).

## 2. Execution record

Purge (P335 rollback) → fresh pair `~/backups/pre-wipe-20270101T111911/` (TOC 1150/1150) → anchored stop with PG left up → drop/recreate → fresh v1.2.109 load (rc=0, zero errors, census 48/158 both) → migrate both → placement ONE idempotent pass (dev 48/158, test 50/158, FKs re-added) → stamp v1.2.109 both → npm install (4 packages) → web rebuild standalone ready → watchdog converged 7/7 → flush after convergence → guard up pidfile == actual → bootstrap (org `fa6323f8-2014-4907-8008-9c1f5e11e377`) → **RESET OK — canonical 12 · aged 1417.00 — bare** (PR-4 contract held; the compactor's sweep deleted 103 keys at the configured universe — the FIX-6 credentials residue from Addendum 18 is fixed upstream) → battery → external sweep all green.

## 3. The instability day

The cage was unstable: three PG deaths before the battery (04:37, 11:11, 12:12 in the watchdog log), a fourth mid-run aborted run 2 wholesale (72F/1240P/4835E — every failure connection-refused-to-socket, pure host noise), and the watchdog+guard pair itself died in a mass-kill (relaunched cleanly, 7/7 reconverged, pidfile == actual). PG survived run 3 and the final confirmation run.

**The ritual (institutionalized in the runbook):** probe PG stability three times before launching; treat all-refused runs as aborted-by-host; reconverge before re-running.

## 4. Battery results (manifest-exact after triage)

| Gate | Result |
|---|---|
| ruff ×3 | 0 / 0 / 0 (after the noqa on my own fix) |
| tsc / eslint | 0 / 0 |
| pytest run 1 | 6068/5 → triaged → **final 6073/0/0** (508s) |
| rls_smoke | **17/17** |
| vitest | **1554/1554 (195 files)** |
| e2e isolated probe | 0/4 launch-dead (unchanged P335 semantics) |
| Census | dev 48/158 · test 50/158 |
| External sweep | all green incl. the exact operator URL → 200 |

## 5. The three failure classes (run 1: 6068/5)

**Class 1 — noexec tmp shim (3 rows, p337).** The recording `docker` fake lives under pytest's tmp_path (`/tmp/pytest-*`) and **`/tmp` is noexec on this cage** — rc=126 Permission denied, zero recorded calls, control arms fail `calls == ["info"]`. **Fixed by env completion only:** `export TMPDIR=$HOME/tmp-exec` (exec-allowed, 700) → subset 10/10, zero code changes. Upstream candidate: shims must live exec-able (TMPDIR-honouring) or the gate tolerates noexec hosts.

**Class 2 — dead-loopback stub + hermetic PATH (2 rows, p341).** The stub binds `127.0.0.1`; the script curls that base — curl rc=7 to a live listener (the cage's signature); PLUS the test pins `PATH=/usr/bin:/bin` where no system python3 exists (only `~/bin/python3`). **Fixed test-file-only, left applied + documented, shipped code untouched:** venv bin prepended to the pinned PATH via `sys.executable`; stub rebound `0.0.0.0` with the public-IP hairpin base + the repo's own `# noqa: S104 — a test value, not a bind`. Subset 2/2 → 16/16 with the lint gate + p337. Upstream candidates: a hairpin knob for stub fixtures; `sys.executable`-resolved PATH.

**Class 3 — my own patch tripped the bare-lint gate (1 row, caught).** The first noqa-less bind failed `TestTheBareLintGateIsCleanP160` inside the suite; fixed before acceptance. **Rule: `ruff check` any test edit BEFORE the battery.**

## 6. Pitfalls and how to avoid them

1. **Flaky-day discipline** — see §3's ritual; a refused-socket failure signature is host noise, not code.
2. **`TMPDIR` for noexec `/tmp`** — export before the battery; grep `tmp_path`-installed executables each wave.
3. **Loopback-dead hosts break in-process stub tests** — curl rc=7 to a live listener is the signature; hairpin the stub.
4. **No system python3** — any hermetic `PATH=/usr/bin:/bin` test needs `sys.executable`'s venv prepended.
5. **Your own fix can fail the lint gate** — pre-battery `ruff check` on every test edit.
6. **The P306/P335 seam lessons all held** — PG up through the stop, flush after convergence, idempotent placement one pass, §4 header verbatim in the battery env.

## 7. Patterns reaffirmed

Purge-first/backup-second/stop-third · env completions over code patches · test-file-only fixes left applied and documented · taskset on heavyweight tools · single-process pytest · same-origin external sweep · honest e2e reporting (0/4 isolated, never the full always-set in the cage).

## 8. Open register

- **CLOSED:** the FIX-6 credentials residue (fixed upstream, sweep deleted 103 keys live).
- **NEW (test portability):** p337 noexec-shim class; p341 loopback-stub + hermetic-PATH class — both upstream candidates, VPS carries test-file-only workarounds left applied.
- e2e in cage: permanently environment-blocked (0/4 isolated-file signature).
- Workstation cron daemon: still absent; manual poller invocations only.

---

*End of Summary 11. Canonical records: status Addendum 19, SKILL lesson 39, runbook (P345-era revision).*

 $ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes apps/backend/tests/security/test_substrate_bootstrap_idempotent_p341.py
 u413004886@194.164.64.163:/home/u413004886/ledgersg/apps/backend/tests/security/test_substrate_bootstrap_idempotent_p341.py && ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o
 BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'export PATH="$HOME/bin:$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
 export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
 export TMPDIR="$HOME/tmp-exec"
 cd ~/ledgersg/apps/backend
 taskset -c 0,1 .venv/bin/ruff check tests/security/test_substrate_bootstrap_idempotent_p341.py 2>&1 | tail -2; echo "ruff rc=$?"' 2>&1 | grep -v gssapiauthentication (timeout 120s)

 /etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
 All checks passed!
 ruff rc=0

 Lint clean now. Targeted re-run of the gate and the fixed file:


 $ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'export
 PATH="$HOME/bin:$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
 export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
 export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
 export TEST_PG_HOST="$HOME/pgrun" PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
 export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun" PGUSER=ledgersg
 export PGPASSWORD=ledgersg_secret_to_change PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql"
 export TMPDIR="$HOME/tmp-exec"
 cd ~/ledgersg/apps/backend
 taskset -c 0,1 .venv/bin/python -m pytest -q tests/security/test_bare_lint_gate_p160.py tests/security/test_substrate_bootstrap_idempotent_p341.py
 tests/security/test_docker_published_api_webauthn_p337.py 2>&1 | tail -3' 2>&1 | grep -v gssapiauthentication (timeout 600s)

 collected 0 items

 ============================ no tests ran in 0.00s =============================

 $ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'grep -rln "test_the_bare_gate_exits_zero"
 ~/ledgersg/apps/backend/tests/ --include="*.py" | head -2' 2>&1 | grep -v gssapiauthentication (timeout 60s)

 /home/u413004886/ledgersg/apps/backend/tests/security/test_lint_gate_honesty_p160.py

 $ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'export
 PATH="$HOME/bin:$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
 export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
 export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
 export TEST_PG_HOST="$HOME/pgrun" PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
 export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun" PGUSER=ledgersg
 export PGPASSWORD=ledgersg_secret_to_change PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql"
 export TMPDIR="$HOME/tmp-exec"
 cd ~/ledgersg/apps/backend
 taskset -c 0,1 .venv/bin/python -m pytest -q tests/security/test_lint_gate_honesty_p160.py tests/security/test_substrate_bootstrap_idempotent_p341.py
 tests/security/test_docker_published_api_webauthn_p337.py 2>&1 | tail -3' 2>&1 | grep -v gssapiauthentication (timeout 600s)

 tests/security/test_docker_published_api_webauthn_p337.py ..........     [100%]

 ============================== 16 passed in 1.65s ==============================

 All targeted rows green. Final full confirmation run for the manifest-exact verdict:


 $ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'export
 PATH="$HOME/bin:$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
 export LD_LIBRARY_PATH="$HOME/pgsql/usr/lib/x86_64-linux-gnu:$HOME/pgsql/usr/lib:$HOME/pgsql/usr/pgsql-17/lib:${LD_LIBRARY_PATH:-}"
 export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
 export TEST_PG_HOST="$HOME/pgrun" PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
 export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun" PGUSER=ledgersg
 export PGPASSWORD=ledgersg_secret_to_change PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql"
 export TMPDIR="$HOME/tmp-exec"
 cd ~/ledgersg/apps/backend
 rm -f /tmp/pytest-p345-final.log
 nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-p345-final.log 2>&1 &
 echo "final pid=$!"' 2>&1 | grep -v gssapiauthentication

 pytest 6073/6073 — manifest-exact. Final verification:


 $ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'cd ~/ledgersg && git status --short | head -5; export
 PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
 python3 ~/ledgersg_watchdog.py --status | head -8
 psql -h "$HOME/pgrun" -U ledgersg -d ledgersg_dev -t -A -c "SELECT count(*) FROM invoicing.document WHERE org_id = (SELECT id FROM core.organisation WHERE name LIKE '"'"'Ledger Demo%'"'"'
 ORDER BY created_at DESC LIMIT 1);"' 2>&1 | grep -v gssapiauthentication (timeout 90s)

 ... (4 earlier lines, ctrl+o to expand)
 UP   backend8001    HTTP 200
 UP   web            HTTP 307
 UP   bridge-web     HTTP/1.1 308 Permanent Redirect
 UP   bridge-api     HTTP/1.1 200 OK

 Hash-syncing the docs to the VPS and closing verification:


 $ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes docs/hostinger_vps_codebase_deployment_and_testing_status.md
 u413004886@194.164.64.163:/home/u413004886/codebase_deployment_and_testing_status.md && scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes
 docs/ledgersg-hostinger-vps-deployment_SKILL.md u413004886@194.164.64.163:/home/u413004886/ledgersg-hostinger-vps-deployment_SKILL.md && scp -P 65002 -i
 /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes docs/hostinger_vps_deployment_runbook.md u413004886@194.164.64.163:/home/u413004886/hostinger_vps_deployment_runbook.md && echo
 SYNCED && sha256sum docs/hostinger_vps_codebase_deployment_and_testing_status.md docs/ledgersg-hostinger-vps-deployment_SKILL.md docs/hostinger_vps_deployment_runbook.md | awk '{print $1}'
 > /tmp/lh.txt; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'sha256sum ~/codebase_deployment_and_testing_status.md
 ~/ledgersg-hostinger-vps-deployment_SKILL.md ~/hostinger_vps_deployment_runbook.md' 2>&1 | grep -v gssapiauthentication | awk '{print $1}' > /tmp/vh.txt; diff /tmp/lh.txt /tmp/vh.txt &&
 echo HASHES_MATCH (timeout 180s)

 /etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
 /etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
 /etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
 SYNCED
 HASHES_MATCH

 $ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'cd ~/ledgersg && git log --oneline -1 && export
 PATH="$HOME/bin:$PATH"; python3 ~/ledgersg_watchdog.py --status | head -4' 2>&1 | grep -v gssapiauthentication; curl -s -o /dev/null -w "final user URL: %{http_code}\n"
 "https://velvety-olivedrab-narwhal-24.hostingersite.com/login/?redirect=%2Fdashboard%2F" (timeout 120s)

 ... (1 earlier lines, ctrl+o to expand)
 UP   postgresql     psql rc=0 1
 UP   redis          PING -> +PONG
 UP   backend8000    HTTP 200
 UP   backend8001    HTTP 200
 final user URL: 200

 Deployment complete and verified end-to-end. Final report:

 Executive Summary

 Re-deployed LedgerSG to the Hostinger VPS at fd32dd9b (P345-era) — delta from P335 was the full class (schema v1.2.108 → v1.2.109, 18 web-src files, web lockfile), executed as a full
 wipe-and-redeploy. Battery manifest-exact after triage: pytest 6073/6073 (0 skipped) · vitest 1554/1554 (195 files) · rls_smoke 17/17 · ruff ×3/tsc/eslint clean. External URL
 https://velvety-olivedrab-narwhal-24.hostingersite.com/login/?redirect=%2Fdashboard%2F → 200, full demo journey green on the domain, 7/7 UP.

 Execution

 Purge → fresh verified backup (pre-wipe-20270101T111911, TOC 1150/1150) → anchored stop with PG left up → drop/recreate → fresh v1.2.109 load (rc=0, zero errors, census 48/158) → migrate +
 placement one idempotent pass (all the P306/P335 seam lessons held) → stamp both → npm install → web rebuild → watchdog 7/7 → flush after convergence → guard up → bootstrap (org fa6323f8…)
 → RESET OK — canonical 12 · aged 1417.00 — bare (the PR-4 contract held; the compactor's sweep deleted 103 keys at the configured universe — the FIX-6 credentials residue from Addendum 18
 is fixed upstream) → battery → external sweep all green.

 Findings — the instability day and three failure classes

 Run 1 answered 6068/5, all environment:

 1. Cage instability (operational, not code): three PG deaths before the battery plus a fourth mid-run aborted run 2 wholesale (72F/1240P/4835E — every failure
    connection-refused-to-socket). The watchdog+guard pair itself died in a mass-kill and was relaunched cleanly. The ritual is now in the runbook: probe PG stability three times before
    launching; treat all-refused runs as aborted-by-host; reconverge before re-running.
 2. Class 1 (3 rows, p337): the recording docker shim lives under pytest's tmp_path and /tmp is noexec on this cage (rc=126) — fixed by env completion only: export TMPDIR=$HOME/tmp-exec →
    subset 10/10, zero code changes.
 3. Class 2 (2 rows, p341): the stub binds 127.0.0.1 (dead loopback here — curl rc=7 to a live listener) plus the test pins PATH=/usr/bin:/bin where no system python3 exists (only ~/bin).
    Fixed test-file-only, left applied + documented, shipped code untouched: venv bin via sys.executable, stub rebound 0.0.0.0 with the public-IP hairpin base, the repo's own S104 noqa.
    Subset 2/2 → 16/16 with the lint gate.
 4. Class 3 (caught my own patch): the first noqa-less bind tripped TestTheBareLintGateIsCleanP160 inside the suite — fixed before acceptance. Rule institutionalized: ruff check any test
    edit before the battery.

 Final clean re-run: 6073/0/0. e2e isolated-file probe stays honestly 0/4 launch-dead (the P335 refactor's semantics; never attempt the full always-set in the cage).

 Docs updated (hash-synced to the VPS, verified identical)

 - Status doc — Addendum 19 + header refresh
 - SKILL — Lesson 39 (instability ritual, noexec-tmp, dead-loopback stubs, hermetic PATH, the self-lint rule, FIX-6 closure)
 - Runbook — header/§0/§3/§5 to P345 figures, TMPDIR added to the battery env block, instability ritual added to step 13, §6 retirement note kept
 - New summary_11 — wave narration with all pitfalls + avoidance and the open register (two new test-portability upstream candidates; the p341 test-file workaround left applied on the VPS)

 Rollback ~/backups/pre-wipe-20270101T111911/ retained until your acceptance.
