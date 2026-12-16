import json
import re

p = "/home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md"
s = open(p).read()


def rep(old, new, label):
    global s
    assert s.count(old) == 1, (label, s.count(old))
    s = s.replace(old, new, 1)
    print("OK", label)


# E1 provenance: record the P215 refresh
rep(
    "in place to P214 (`f6cf0da4`) on 2026-12-14 (Appendix A.13), so a future",
    "in place to P214 (`f6cf0da4`) on 2026-12-14 (Appendix A.13), then to\n"
    "P215 (`18c238b8` — the CR-1…CR-4 upstream env-seam merge; Appendix\n"
    "A.14), so a future",
    "E1 provenance",
)

# E2 section 8 pointer: MERGED
rep(
    """**Upstream-merge status (2026-12-14):** evaluated in
`docs/changes_merge_request_with_justifications.md` — Patch 2
(`TEST_REDIS_URL`) and Patch 4 (Playwright `webServer.url`) merge
as-is with unchanged defaults; Patch 1 (`ALLOWED_HOSTS`) merges in
the base profile's own `Csv()` idiom; Patch 3 (the five DSN files)
must merge as a `TEST_PG_HOST` env seam — **never** as the literal
socket path above, which would break every other host. Until merged,
all four patches stay VPS-local.""",
    """**Upstream-merge status (2026-12-14): MERGED at P215** (`18c238b8`) —
evaluated in `docs/changes_merge_request_with_justifications.md`
and landed upstream as four default-parity env seams (Patch 1 in
the base profile's `Csv()` idiom; Patch 3 as the `TEST_PG_HOST`
seam — never the literal socket path above, which would break
every other host). The VPS drops its in-tree patches at refresh
(Appendix A.14) and exports `TEST_REDIS_URL` / `TEST_PG_HOST` /
`PLAYWRIGHT_BASE_URL` in its test invocations instead;
`ALLOWED_HOSTS` flows from the VPS `.env` through CR-1 with no
code change. Post-merge verification on this host re-scoped two
of the merged gate's parity controls to be host-proof (§14
lessons 29–30).""",
    "E2 merge pointer",
)

# E3 section 11 invocation note (before 11.1)
rep(
    """assertions to make a host-topology failure "pass".

### 11.1 e2e — the honest cage limitation""",
    """assertions to make a host-topology failure "pass".

**Post-P215 invocations** export the CR seams in the SAME pass
(`TEST_REDIS_URL`, `TEST_PG_HOST=$HOME/pgrun` — invocation env
only, never `.env` rows): the five DSN suites and the test cache
now resolve through the upstream seams, and the merged gate's
parity controls are host-proofed (scrubbed-env subprocess /
host-chain expectation — §14 lesson 30), so the gate runs green
under this invocation (preview-verified on the VPS). If a run
was interrupted by a host kill, see lesson 29 BEFORE diagnosing
reds — a killed run leaves committed rows the next run inherits.

### 11.1 e2e — the honest cage limitation""",
    "E3 s11 note",
)

# E4 lessons 29-31
rep(
    """    expected, or every future census comparison looks broken.

---""",
    """    expected, or every future census comparison looks broken.
29. **Interrupted suite runs leave committed rows behind.** When
    the cage killed PG mid-run (2026-12-14), a test's transaction
    never rolled back: one APPROVED past-due document persisted
    in the test DB and shifted every overdue-sweep count by
    exactly one (4 tests red on the next, otherwise clean run).
    Before diagnosing count-based failures after an interrupted
    run, inspect the test DB for strays (status census +
    past-due APPROVED rows) and delete them — the DB a killed
    run leaves is not the DB a green run leaves.
30. **Parity controls must isolate the host, not assume it.** The
    merged seam gate's CR-2 control read the running session,
    which inherits the operator's exported env (the documented
    VPS invocation — exactly the host the seam exists for); its
    CR-1 control popped the process env while decouple still
    resolved the operator's `.env` (its search walks up from the
    settings module, never cwd — verified by probe). Both failed
    on a correctly configured host while the seams worked. A
    parity control needs a scrubbed subprocess, and where `.env`
    is a legitimate configuration layer the expectation is the
    host chain's resolution — parity is a property of the code
    default, not of the host's files.
31. **A mass-kill can take the watchdog mid-recovery.** The
    2026-12-14 ~10:01 event killed the watchdog itself after it
    had restarted Redis + both backends but before the
    bridge/web priority steps — the stack sat with stale bridge
    sockets and the domain 502ing until manual recovery. The
    layers held as designed (`~/.profile` ensure respawned the
    watchdog on the next SSH login; the workstation poller is the
    independent layer). Recovery after any mass-kill: restart
    the watchdog first and let it converge, then restart both
    backends so they load the pulled tree.

---""",
    "E4 lessons 29-31",
)

# E5 Appendix A.14 before End of skill
a14 = """
### A.14 The P215 refresh instance (2026-12-14) — patches dropped

The CR-1…CR-4 upstream merge changed the shape of a same-host
refresh: upstream now carries the seams, so the VPS patches are
retired rather than merged forward (A.13 step 2's diff-merge
applies only while a patch remains unmerged upstream).

1. **Move, don't merge:** `mv` each patched file to `.bak` in
   place (the 8-file set in §8; the command list is recorded in
   `docs/host_adaptation_changes_backup.txt`), then `git pull`
   restores the upstream seam forms. `.bak` is gitignored.
2. **Diff-audit before deleting the `.bak` files:** every delta
   against the pulled tree must be seam lines/comments only — a
   VPS-only change hiding in a `.bak` is the one loss path.
   (The P215 instance audited clean across all 8 files.)
3. **No ladder, no deps, no web rebuild** when upstream touched
   only seams/config: confirm from the pull's file list (no
   schema rung -> DBs untouched; no lockfile/pyproject change ->
   no reinstall; `playwright.config.ts` is test-only -> the
   running standalone build is unaffected). Restart both
   backends so the new settings code actually loads.
4. **Envs replace patches:** export `TEST_REDIS_URL` +
   `TEST_PG_HOST=$HOME/pgrun` in test invocations (invocation
   env only — CR-2/CR-3 read `os.environ`, never `.env` rows);
   `ALLOWED_HOSTS` flows from the existing VPS `.env` via CR-1.
5. **Interrupted-run hygiene (lesson 29):** if the cage kills
   the suite mid-run, delete test-DB strays before the next
   run's verdict means anything.

"""
rep("\n**End of skill.**", "\n---\n" + a14 + "\n**End of skill.**", "E5 A.14")

open(p, "w").write(s)
print("SKILL updated, lines:", s.count("\n"))

# --- pinned-row verification (mirror of test_unpinned_surface_truth_p213) ---
man = json.load(open("/home/project/Ledger-SG/scripts/status_manifest.json"))
dj = re.findall(r"Django (\d+\.\d+\.\d+)", s)
assert dj and set(dj) == {"6.0.11"}, dj
es = re.search(
    r"pytest \*\*(\d+)/\d+\*\*, vitest \*\*(\d+)/\d+\*\*, rls_smoke \*\*(\d+)/\d+\*\*",
    s,
)
assert es and (int(es.group(1)), int(es.group(2)), int(es.group(3))) == (
    man["backend"],
    man["web_unit"],
    17,
), es.groups() if es else None
mr = re.search(
    r"pytest \*\*(\d+)\*\* · vitest \*\*(\d+)\*\*\s*\(160 files\) · e2e \*\*(\d+)\*\* · rls_smoke \*\*(\d+)/\d+\*\*",
    s,
)
assert mr and (int(mr.group(1)), int(mr.group(2)), int(mr.group(3))) == (
    man["backend"],
    man["web_unit"],
    man["e2e"],
), mr.groups() if mr else None
ar = re.search(r"(\d+) passed \+ this 1 = (\d+)/(\d+)", s)
assert ar and int(ar.group(2)) == man["backend"], ar.groups() if ar else None
print(
    "PINNED ROWS VERIFIED: Django set",
    set(dj),
    "| end-state",
    es.groups(),
    "| manifest row",
    mr.groups(),
    "| arithmetic",
    ar.groups(),
)
