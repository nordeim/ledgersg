Same wipe-and-redeploy for P255 (schema v1.2.87, census 48/157, pytest 4434). Recon first — delta shape decides rebuild and DSN patch scope:
+2 commands
Delta: web src/ changed (26 files → rebuild), deps unchanged, DSN patch set stable at 4 files/5 sites. Purging the old backup and taking the fresh pre-wipe dump:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'rm -rf ~/backups/pre-wipe-20261217T174232; echo "purged:"; ls -la ~/backups/; PGB="$HOME/pgsql/usr/pgsql-17/bin"; TS=$(date -u +%Y%m%dT%H%M%S); BK=~/backups/pre-wipe-$TS; …
(11 earlier lines)
killed web (2725058)
killed bridge-api (2708991)
killed bridge-web (2725103)
wd procs: none
DROP DATABASE CREATE DATABASE (ledgersg_dev)
DROP DATABASE CREATE DATABASE (test_ledgersg_dev)
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; for DB in ledgersg_dev test_ledgersg_dev; do $PGB/psql -h ~/pgrun -U ledgersg -d $DB -v ON_ERROR_STOP=1 -f ~/ledgersg/apps/backend/data…
(2 earlier lines)
 objects/policies: 48/157/
test_ledgersg_dev load rc=0
0
 objects/policies: 48/157/
test migrate rc=0
dev migrate rc=0
48/157 both on fresh load. Framework placement fix:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; fixup() { DB=$1; KEEP=$2; for T in $($PGB/psql -h ~/pgrun -U ledgersg -d $DB -tAc "SELECT tablename FROM pg_tables WHERE schemaname='\'…
12
14
ALTER TABLE
ledgersg_dev: 48/157/
test_ledgersg_dev: 50/157/
48/157 dev, 50/157 test. Web rebuild for the 26 changed src/ files:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$PATH"; cd ~/ledgersg/apps/web; rm -rf .next/standalone; timeout 1500 env CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack > /tmp/webbuil…
(3 earlier lines)
ƒ  (Dynamic)  server-rendered on demand

.next/standalone/server.js
standalone ready
redis flushed
watchdog rc=0
$ sleep 170; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'python3 ~/ledgersg_watchdog.py --status; python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" /usr/bin/bash -lc "exec python…
(9 earlier lines)
[substrate] step 4c — pagination fodder OK (ledger lines: 36, approved invoices: 11)
[substrate] step 5 — F5 return OK
[substrate] complete — the first e2e:full run has its data.
[reset] the GC: python gc_probe_orgs.py
[reset] the compactor: python compact_demo_substrate.py
RESET OK — canonical 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0 users / 0 orgs · audit orphan(s) 0 · aged 1417.00
RESET OK on v1.2.87. Battery — lint/type gates:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"; cd ~/ledgersg/apps/backend; taskset -c 0,1 .venv/bin/python -m ruff check . 2>&1 | tail -1; taskset -c 0,1 .ven…
All checks passed!
All checks passed!
All checks passed!
tsc rc=0
eslint rc=0
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; FILES=$(grep -rln "host=localhost" apps/backend/tests/); echo "patching: $FILES"; sed -i "s/host=localhost/host=\/home\/u413004886\/pgrun/g" $FILES; git dif…
(6 earlier lines)
rr_msg, err_filename)
E   FileNotFoundError: [Errno 2] No such file or directory: '/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql'
================== 7 failed, 4427 passed in 451.38s (0:07:31) ==================
--- lastfailed ---
['tests/gst/test_settlement_cash_linkage_p245.py::TestTheLinkageRungP245::test_a1_the_column_family_and_backstops', 'tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a1_the_table_shape', 'tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a2_the_fresh_boot_seeds_the_current_rung', 'tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a3_the_apply_path_stamps_the_live_hash', 'tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a4_the_app_role_is_select_only', 'tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a5_the_sole_policy_is_the_select_policy', 'tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a7_the_census_moves_on_a_fresh_load']
(empty=tree clean)
4427/4434 — the 7 failures are P244/P245 tests exec'ing a hardcoded sandbox psql path. Finding their env seam:
−4 commands
$ grep -rn "my-project\|PGBIN\|PSQL\|environ" apps/backend/tests/security/test_schema_rung_history_p244.py apps/backend/tests/gst/test_settlement_cash_linkage_p245.py | head -20
apps/backend/tests/security/test_schema_rung_history_p244.py:94:            Path("/home/z/my-project/pg/root/usr/lib/postgresql/17/bin")
apps/backend/tests/security/test_schema_rung_history_p244.py:98:        env = dict(os.environ)
apps/backend/tests/security/test_schema_rung_history_p244.py:209:            Path("/home/z/my-project/pg/root/usr/lib/postgresql/17/bin")
apps/backend/tests/security/test_schema_rung_history_p244.py:213:        env = dict(os.environ)
$ sed -n '80,120p' apps/backend/tests/security/test_schema_rung_history_p244.py; echo ===P245===; grep -n "psql\|subprocess\|Path(" apps/backend/tests/gst/test_settlement_cash_linkage_p245.py | head -15
(36 earlier lines)
                 "-U", "ledgersg", "-d", scratch,
                 "-f", str(SCHEMA)],
                env=env, capture_output=True, text=True,
            )
            assert load.returncode == 0, load.stderr[:400]
===P245===
$ grep -rn "/home/z/" apps/backend/tests/ | head -20; echo "--- 127.0.0.1 sites in tests:"; grep -rn "127\.0\.0\.1" apps/backend/tests/ | head -20; echo "--- p245 a1 body:"; awk '/def test_a1/,/def test_a2/' apps/backend/tests/gst/test_settlement_cash_linkage_p245.py | h…
(59 earlier lines)
            idx = (row_c or (0,))[0]
            assert idx == 3, "the three duplicate-reuse backstops exist"


@pytest.mark.django_db
class TestTheLinkServiceP245:
$ grep -rln "host=127\.0\.0\.1" apps/backend/tests/; echo ---; grep -rn '"-h", "127' apps/backend/tests/ | head; sed -n '170,195p' apps/backend/tests/security/test_docker_backend_stack_p110.py
(35 earlier lines)
        env["PGPASSWORD"] = db_password

        def run_psql(*args: str, check: bool = False) -> sp.CompletedProcess:
            return sp.run(  # noqa: S603 — the repo's own host, trusted
                [psql, "-h", db_host, "-p", db_port, "-U", db_user, *args],
                capture_output=True,
p110 is env-driven (passed untouched); p215's host=127.0.0.1 is assertion data (must not patch). Targeted patch to p244+p245 only:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; F244=apps/backend/tests/security/test_schema_rung_history_p244.py; F245=apps/backend/tests/gst/test_settlement_cash_linkage_p245.py; sed -i "s|/home/z/my-pr…
.../tests/gst/test_settlement_cash_linkage_p245.py |  2 +-
 .../security/test_schema_rung_history_p244.py      | 26 +++++++++++-----------
 2 files changed, 14 insertions(+), 14 deletions(-)
=========================== short test summary info ============================
FAILED tests/security/test_schema_rung_history_p244.py::TestTheLedgerTableP244::test_a3_the_apply_path_stamps_the_live_hash
========================= 1 failed, 10 passed in 1.42s =========================
10/11 — a3 (apply-path hash stamp) still fails. Inspecting its mechanism:
−3 commands, 1 thought
$ awk '/def test_a3/,/def test_a4/' apps/backend/tests/security/test_schema_rung_history_p244.py | head -60
(10 earlier lines)
        )
        live_hash = hashlib.sha256(SCHEMA.read_bytes()).hexdigest()
        assert stamped == live_hash, (
            "the apply-path row carries the live file hash"
        )

    def test_a4_the_app_role_is_select_only(self) -> None:
$ grep -rn "schema_rung_history" scripts/*.py apps/backend/tests/security/test_schema_rung_history_p244.py | grep -v ".pyc" | head -25; echo ---; grep -rn "fresh-boot\|applied_by" apps/backend/database_schema.sql | head -10
(22 earlier lines)
9937:    'P244 (v1.2.83): the durable migration ledger — one row per applied rung, the version/checksum/provenance record a held-volume host reads at boot (the E111 drift gate compares the ledger''s MAX(version) against the schema file''s header). The runtime role is SELECT-only (the ledger is written exclusively by the superuser apply path — the append-only evidence doctrine); the fresh-boot seed carries the FRESH-BOOT checksum sentinel, the apply script''s stamp overwrites the row with the live file hash.';
9956:-- the fresh-boot seed: the file's OWN header rung lands with the
9961:INSERT INTO core.schema_rung_history (version, checksum, applied_by)
9962:VALUES ('1.2.83', 'FRESH-BOOT', 'fresh-boot')
10091:-- the v1.2.84 fresh-boot seed (the ledger family's convention: each
10093:INSERT INTO core.schema_rung_history (version, checksum, applied_by)
$ sed -n '1,110p' scripts/_stamp_schema_rung.py
(79 earlier lines)
            print(f"[_stamp_schema_rung] FAILED on {db}: {proc.stderr[:500]}")
            raise SystemExit(1)
        print(f"[_stamp_schema_rung] {db}: stamped v{version} by {applied_by}")


if __name__ == "__main__":
    main()
Thought: 4ms
Analyzing env-driven stamping script parameters and ledger doctrine semantics for fresh load vs apply-path hash validity.
The stamp script is env-driven — running it legitimately stamps the fresh load (both DBs), then re-running a3 + the full suite:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change PG_BIN="$HOME/pgsql/usr/pgsql-17/bin" PGDATABASE=ledgersg_dev PGTESTDATABASE=t…
(3 earlier lines)
d in 422.17s (0:07:02) ==================
['tests/invariants/test_journal_insert_seal_p224.py::TestTheFourProbesP224::test_t11_append_to_posted_entry_is_refused', 'tests/security/test_journal_year_tenancy_seal_p226.py::TestTheLineageSealProbesP226::test_n4_interleaved_append_is_refused', 'tests/security/test_journal_year_tenancy_seal_p226.py::TestTheLineageSealProbesP226::test_n5_future_posted_at_append_is_refused', 'tests/security/test_journal_year_tenancy_seal_p226.py::TestTheControlsP226::test_control_the_legacy_sentinel_is_never_appendable', 'tests/security/test_posting_txid_immutability_p227.py::TestPostingTxidImmutabilityP227::test_the_re_stamp_is_refused', 'tests/security/test_posting_txid_immutability_p227.py::TestPostingTxidImmutabilityP227::test_a_noop_update_passes', 'tests/security/test_posting_txid_immutability_p227.py::TestPostingTxidImmutabilityP227::test_the_guard_list_survives_on_the_orm_path', 'tests/security/test_journal_db_invariants_p236.py::TestTheBalanceBackstopP236::test_b1_one_sided_transaction_pair_refused']
(empty=tree clean)
Run 2 lacked the localhost patches (restored after run 1) — re-applying the full patch set together and re-running:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; sed -i "s/host=localhost/host=\/home\/u413004886\/pgrun/g" $(grep -rln "host=localhost" apps/backend/tests/); F244=apps/backend/tests/security/test_schema_r…
.../security/test_schema_rung_history_p244.py      | 26 +++++++++++-----------
 6 files changed, 19 insertions(+), 19 deletions(-)
tests/test_xml_hardening_p14.py .....                                    [100%]

======================= 4434 passed in 441.25s (0:07:21) =======================
none (clean)
(empty=tree clean)
4434/4434 clean, tree restored. rls_smoke + vitest:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"; cd ~/ledgersg; apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://194.164.64.163:8001 --backend-l…
17/17 steps green as ledgersg_app
      Tests  1343 passed (1343)
   Start at  21:36:19
   Duration  240.51s (transform 3.28s, setup 14.59s, import 26.39s, tests 103.62s, environment 76.05s)
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$PATH"; cd ~/ledgersg/apps/web; timeout 300 env PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 taskset -c 0,1 npx playwright test e2e/mobile-nav-ci.…
────────────────────────────────────────────────────────────────────────────────────────────────

  4 failed
    [chromium] › e2e/mobile-nav-ci.spec.ts:180:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › the drawer toggle opens/closes and the closed aside is visibility-hidden at 375 
    [chromium] › e2e/mobile-nav-ci.spec.ts:232:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › P23/FE-M1: the drawer slide transitions the standalone `translate` property (the compiled v4 contract) 
    [chromium] › e2e/mobile-nav-ci.spec.ts:272:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › Escape closes the open drawer (P12/A-1) 
    [chromium] › e2e/mobile-nav-ci.spec.ts:292:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › the desktop band: toggle hidden, aside sticky and visible at 1280 (P13)
Same cage e2e signature. External verification:
−1 command
$ python3 /tmp/opencode/probe_p242.py; tail -n 1 ~/.local/state/ledgersg-poller/poller.log
(4 earlier lines)
demo login POST: 200
orgs list: 200 | orgs: [('Ledger Demo Pte Ltd', '9e551477')]
settings GET: 200 | igds_verification: none
filing-break-glass GET: 200 | {"filing_break_glass":{"record_id":null,"record_status":"NONE","reason":null,"created_by":null,"expires_at":null,"days_remaining":null,"revi
uen-claim GET: 200 | {"uen_claim":{"claim_id":"42b643a4-c258-4e1c-85da-2b6e438fcead","claim_status":"PENDING","uen":"202612345D","claim_uen":"202612345D","entity
gst returns list: 200 | rows: 1
[2026-12-19T05:40:05] poll: up=7 down=[] heartbeat_age=13s watchdog_procs=1 guard_procs=1 domain_health=200/True
All green (new demo org 9e551477). Docs — pinned-row check, then Addendum 15 + lesson 35:
−3 commands, 1 edit
$ python3 -c "
import json,re…
(3 earlier lines)
lesson 34 present: True
3:- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-17 (P242 wipe-and-redeploy, Addenda 9–14)
4:- **Current status:** see the latest Addendum (Addendum 14 — P242 wipe-and-redeploy) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.
902:## Addendum 14 (2026-12-17) — P242 wipe-and-redeploy executed (fresh v1.2.81 load, census 45/150); battery green
    fresh load before the battery ran.
34. **The P242 instance adds three refinements.** (a) The census
$ awk '/^34\. \*\*/,/^---$/' docs/ledgersg-hostinger-vps-deployment_SKILL.md | tail -8
tree for `host=localhost` under `tests/` at patch time,
    never trust the remembered file list. The P242 fresh-boot
    catch upstream (a rung block riding above the table it
    indexes) is the mirror lesson: a fresh `ON_ERROR_STOP`
    load is the only proof a schema file boots clean — this
    host's wipe path exercises it every refresh.

---
# Wrote/tmp/opencode/docs_p255.py
def edit(path, pairs):
    s = open(path).read()
    for old, new, label in pairs:
        assert s.count(old) == 1, (label, s.count(old))
        s = s.replace(old, new, 1)
        print("OK", label)
    open(path, "w").write(s)

edit("/home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md", [(
"""    host's wipe path exercises it every refresh.

---""",
"""    host's wipe path exercises it every refresh.
35. **The P255 instance: sandbox-absolute paths entered the
    suite, and the wipe path gained a stamp step.** The P244
    rung-history probes hardcode the canonical sandbox's psql
    path (`/home/z/my-project/pg/root/...`) and `-h 127.0.0.1`
    subprocess hosts; the P245 linkage probe hardcodes a
    `host=127.0.0.1` DSN — the localhost-DSN class\'s second
    spelling. The VPS patch set is now six files (the four
    journal files at 5 sites + P244 + P245), and two discipline
    points bind it: (a) patch EVERY file in one pass before the
    battery — this instance\'s run 2 restored run 1\'s patches
    and re-failed 14 rows on the missing half; (b) never sed
    `host=127.0.0.1` tree-wide — the P215 seam gate carries it
    as assertion data and breaks. The second new step: the
    P244 ledger gate (a3) demands an apply-path stamp row for
    the header version, which a fresh load cannot produce (it
    seeds only the `fresh-boot` sentinel) — `scripts/
    _stamp_schema_rung.py` (env: PGHOST/PGUSER/PGPASSWORD/
    PG_BIN/PGDATABASE/PGTESTDATABASE) writes it honestly for a
    wipe-installed file, and belongs in the wipe sequence
    between the framework placement fix and the service start.
    Census this wave: 48/157 dev, 50/157 test.

---""", "lesson 35")])

edit("/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md", [
("- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-17 (P242 wipe-and-redeploy, Addenda 9–14)",
 "- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-18 (P255 wipe-and-redeploy, Addenda 9–15)", "hdr date"),
("see the latest Addendum (Addendum 14 — P242 wipe-and-redeploy)",
 "see the latest Addendum (Addendum 15 — P255 wipe-and-redeploy)", "hdr ptr"),
])

rp = "/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md"
r = open(rp).read()
assert "## Addendum 15" not in r
r = r.rstrip() + """

---

## Addendum 15 (2026-12-18) — P255 wipe-and-redeploy executed (fresh v1.2.87 load, census 48/157); battery green after a two-class host patch + ledger stamp

**Purge first (as ordered).** `~/backups/pre-wipe-20261217T174232`
deleted; fresh pre-wipe dump pair taken
(`~/backups/pre-wipe-20261218T210827/`, TOC-verified 1072/1073)
— purgeable on acceptance.

**Wipe + fresh load.** VPS at `d7f7a25d` (P255). Anchored stop,
both DBs dropped/recreated, v1.2.87 loaded fresh (rc=0, zero
ERROR lines), census 48/157 both. Migrate both + framework
placement: **dev 48/157, test 50/157**, FK re-added. **Ledger
stamp (new wipe step):** `scripts/_stamp_schema_rung.py
--applied-by wipe-fresh-load` stamped v1.2.87's live hash into
both DBs — the P244 a3 gate demands an apply-path row the
fresh-boot sentinel cannot satisfy, and the stamp is true
(the file WAS installed by this wipe). Web rebuilt (26 `src/`
files changed; build rc=0, static copied). Redis flushed.

**Services + substrate.** Watchdog converged 7/7; guard
restored (pidfile == actual); bootstrap minted demo org
`9e551477-...`; **RESET OK** (canonical 12, aged 1417.00).

**Battery.** ruff x3 clean, tsc 0, eslint 0. pytest run 1:
4427/7 — the P244/P245 probes exec a hardcoded sandbox psql
path and `127.0.0.1` hosts (the localhost class's second
spelling). Run 2 (stamp applied, P244/P245 patched, but run
1's journal patches restored): 4420/14 — the patch set must
be applied WHOLE in one pass. Run 3 (all six files patched):
**4434 passed / 0 failed / 0 skipped**; tree restored clean.
The p215 seam gate's `host=127.0.0.1` assertion data was
deliberately excluded from the sed (tree-wide patching breaks
it; it passed untouched). rls_smoke 17/17. vitest 1343/1343
(165 files). e2e mobile-nav-ci: 11/4, the unchanged cage
signature.

**External.** Root 307, login 200, health 200, unauth 401;
demo login 200; org list shows `9e551477`; settings 200;
filing-break-glass `NONE`, uen-claim `PENDING`, GST returns
200. Poller healthy throughout.

**Current state:** VPS clean at `d7f7a25d` (P255), 7/7 UP.
Local pending (uncommitted): this addendum + SKILL lesson 35.
Open upstream candidate unchanged: CR-5 (env seams) — now
covering the localhost DSNs, the sandbox psql path, and the
`127.0.0.1` subprocess hosts in one seam family.
"""
open(rp, "w").write(r)
print("status updated; lines:", r.count(chr(10)))

$ python3 /tmp/opencode/docs_p255.py && cp docs/ledgersg-hostinger-vps-deployment_SKILL.md ~/.agents/skills/hostinger-vps-deployment/SKILL.md && cp docs/hostinger_vps_codebase_deployment_and_testing_status.md ~/.agents/skills/hostinger-vps-deployment/hostinger_vps_codeba…
(9 earlier lines)
pre-wipe-20261218T210827
UP postgresql UP redis UP backend8000 UP backend8001 UP web UP bridge-web UP bridge-api 
--- local uncommitted ---
 M docs/hostinger_vps_codebase_deployment_and_testing_status.md
 M docs/ledgersg-hostinger-vps-deployment_SKILL.md
root 307 | health 200
P255 wipe-and-redeploy complete — old backup purged, fresh v1.2.87 load, battery green
Purge first (as ordered)
Deleted ~/backups/pre-wipe-20261217T174232; fresh pre-wipe dump pair taken (pre-wipe-20261218T210827/, TOC-verified) — purgeable on acceptance.
Wipe + redeploy (VPS d7f7a25d)
- Both DBs dropped/recreated; v1.2.87 loaded fresh (rc=0, zero errors). Census now 48/157 dev, 50/157 test after the framework-placement fix + FK re-add.
- New wipe step: ran scripts/_stamp_schema_rung.py --applied-by wipe-fresh-load — the P244 ledger gate demands an apply-path hash stamp a fresh load can't produce (it seeds only the fresh-boot sentinel); the stamp is true since this wipe installed the file.
- Web rebuilt (26 src/ files changed), Redis flushed, no Python deps (pyproject unchanged).
- Watchdog converged 7/7, guard clean; bootstrap minted demo org 9e551477…; RESET OK.
Battery
Gate	Result
ruff ×3 · tsc · eslint	clean
pytest	4434/4434, 0 skipped (run 3; runs 1–2 below)
rls_smoke	17/17
vitest	1343/1343 (165 files)
e2e mobile-nav-ci	11/4 — unchanged cage signature
⚠️ Two-class host patch this wave. Run 1: 4427/7 — the P244/P245 probes exec a hardcoded sandbox psql path (/home/z/my-project/…) and 127.0.0.1 hosts. Run 2: 4420/14 — my run-1 restore had removed the journal-file patches, so the half-patched tree re-failed them. Run 3 with the whole six-file patch set applied in one pass: 4434 clean. (The p215 seam gate's host=127.0.0.1 assertion data was deliberately excluded — tree-wide sed would break it.) Tree restored clean afterward.
External
Root 307 · login 200 · health 200 · unauth 401 · demo login 200 · settings/break-glass (NONE)/uen-claim (PENDING)/GST returns all 200. Poller healthy.
Docs
Status Addendum 15 + SKILL lesson 35 (sandbox-path class, whole-patch-set discipline, the stamp step) hash-synced to the VPS. Local uncommitted: those two files only. CR-5 remains the open upstream candidate — now covering all three spellings of the host-path class.
