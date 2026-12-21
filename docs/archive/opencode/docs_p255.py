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
