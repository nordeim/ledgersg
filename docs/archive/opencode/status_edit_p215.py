rp = "/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md"
r = open(rp).read()


def rep(old, new, label):
    global r
    assert r.count(old) == 1, (label, r.count(old))
    r = r.replace(old, new, 1)
    print("OK", label)


rep(
    "- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-14 (P215, Addendum 9)",
    "- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-14 (P215 refresh + gate follow-up, Addenda 9–10)",
    "header date",
)
rep(
    "- **Current status:** see the latest Addendum (Addendum 9 — CR-1…CR-4 merged upstream at P215) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.",
    "- **Current status:** see the latest Addendum (Addendum 10 — P215 refresh executed on the VPS + gate follow-up) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.",
    "header pointer",
)

assert "## Addendum 10" not in r
addendum = """

---

## Addendum 10 (2026-12-14) — P215 refresh executed on the VPS; merged-gate control follow-up; tidy

**Refresh executed.** The VPS tree moved `f6cf0da4` -> `8a6b368b`
(user pull): P215 (`18c238b8`, the CR-1…CR-4 upstream merge) +
the session-log and backup-txt commits. The 8 in-tree patches
were retired by `mv` to `.bak` before the pull
(`docs/host_adaptation_changes_backup.txt`, committed upstream
as `8a6b368b`); the pull restored the upstream seam forms. A
file-by-file diff audit of every `.bak` against the pulled tree
showed seam lines/comments only — nothing VPS-only was lost.
P215 carries no schema rung (v1.2.65 holds, census 42/141), no
dependency change and no web app-code change
(`playwright.config.ts` is test-only), so no ladder, reinstall
or web rebuild was needed; both backends were restarted to load
the new settings code. `TEST_REDIS_URL` / `TEST_PG_HOST` are now
exported in test invocations only; `ALLOWED_HOSTS` flows from
the VPS `.env` through CR-1.

**Outage found and fixed during verification.** The watchdog,
guard, both socket bridges and web were dead (domain 502): a
~10:01 mass-kill had taken the watchdog itself mid-recovery —
after Redis + backends, before the bridge/web priority steps
(SKILL lesson 31). Recovery: the `~/.profile` ensure respawned
the watchdog on the next SSH login; a clean anchored restart of
the watchdog+guard pair left pidfile == actual PID (lesson 26's
flock race reproduced and closed again); backends restarted onto
the P215 tree. A second mass-kill at ~11:02 (PG + Redis +
backends down) was priority-recovered by the watchdog unaided.

**Battery at P215 on the VPS.** Full suite with the documented
exports: 3775 passed / 2 failed / 0 skipped / 0 errors. The 2
failures are the merged P215 gate's own parity controls, each
proven host-sensitive in isolation (the CR-2 control read the
running session, inheriting the exported `TEST_REDIS_URL` —
passes with the var unset; the CR-1 control popped the env
while decouple still resolved the VPS `.env` — its search walks
from the settings module, never cwd). The seams themselves are
proven at full-suite scale: all five DSN suites ran over the
Unix socket via `TEST_PG_HOST`, the cache over authenticated
TCP via `TEST_REDIS_URL`, and the restarted backends serve the
domain on the new `Csv()` code. An interrupted first run (PG
killed at 11:02) also left one committed APPROVED past-due
document in the test DB, shifting every overdue-sweep count by
one until the stray row was deleted (SKILL lesson 29).
ruff/tsc/eslint clean; vitest not re-run (no web app-code
change).

**Gate follow-up applied locally** (uncommitted, pending the
user's commit/push): the two controls in
`test_host_adaptation_env_seams_p215.py` re-scoped — CR-2
measured in a scrubbed-env subprocess, CR-1 expecting the host
chain's resolution (SKILL lesson 30). Preview-verified on this
VPS under the documented invocation: gate 13/13, ruff clean;
the VPS repo copy was then restored pristine, so the fix lands
here via the next pull. Row count unchanged (13); no manifest
or figure change.

**Tidy.** The 8 `.bak` files and the stray root-level txt copy
were deleted after the diff audit; `git status` on the VPS is
clean at `8a6b368b`. SKILL updated in step (§8 MERGED pointer,
§11 invocation note, lessons 29–31, Appendix A.14) with all
gate-pinned rows verified intact.

**Current state:** 7/7 UP; domain root 307 / login 200 / health
200 / unauthenticated 401. Pending: commit + push of the gate
follow-up, then one more VPS pull to land it (after which the
documented invocation runs the full suite green in-box).
"""
r = r.rstrip() + addendum
open(rp, "w").write(r)
print("status updated; Addendum 10 count:", r.count("## Addendum 10"), "| lines:", r.count("\n"))
