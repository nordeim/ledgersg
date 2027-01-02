#!/usr/bin/env python3
"""z_sandbox_pg_complete_database_recovery.py — the z_sandbox mirror's
one-command disaster recovery.

Restores BOTH databases (ledgersg_dev + test_ledgersg_dev) of the z_sandbox
Docker mirror from the latest pg_dumpall snapshot
(/backup/z_sandbox_pg_dumpall_latest.sql inside the db container), re-attaches
the pytest-residue FK constraints as NOT VALID (the 2026-12-26 live-proven
lesson), restarts the db container (the on-disk checkpoint proof), re-attaches
the api container, re-applies the R1 loopback forwarder, then runs the full
external-URL sanity pass and prints a step-by-step status report.

Grounded in docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md
sections 18 (daemon-restart recovery) and 19 (the pg_dumpall protocol), and
/backup/RESTORE_RUNBOOK.md inside the db container.

Usage:
    python3 docs/z_sandbox_pg_complete_database_recovery.py              # interactive confirm
    python3 docs/z_sandbox_pg_complete_database_recovery.py --yes       # non-interactive (automation)
    python3 docs/z_sandbox_pg_complete_database_recovery.py --sanity-only   # read-only checks, no restore

Exit codes: 0 = all steps green; 1 = at least one step failed.

P330 (the 2026-12-29 audit report 4's H-05): the restore replays into FRESH
names FIRST (``*_restore``), the replacement is VERIFIED (census + row
parity on both databases), and only then are the live databases dropped and
the restores renamed — a dump that passes the sniff but fails mid-replay
leaves the live databases untouched (the pre-P330 order dropped both live
databases BEFORE the replay).

P333 (the robustness wave): (a) the verification no longer depends on the
LIVE dev database being readable — the state this tool exists to recover
from. When the live organisation count cannot be read (the database is
missing or unreadable), the parity read is SKIPPED with an explicit logged
line and the census + policy checks carry the verification; the skip never
applies to the restore side. (b) A runner timeout (``subprocess.
TimeoutExpired``) or any other exception inside a step becomes that step's
FAIL record and the phase aborts through its own path (api restart, the
status report) — never a traceback with the api container left stopped.
Every abort names the api remedy ``docker start z_sandbox_api``.

P338 (the register's C4): the preflight DISCOVERS pre-existing
``*_quarantine_*`` databases by pattern (before any rename or drop) and
aborts fail-closed when any exist — a re-run after an abort would
otherwise orphan the earlier run's quarantine pair (a fresh process's
QUARANTINE_NAMES starts empty) or fail confusingly at its own cutover
when the earlier abort fell between the quarantine and the rename (the
live names no longer exist). Each orphan is named as a potential
rollback copy with its remedy (drop deliberately, or rename back); the
tool never adopts or auto-drops an orphan.

F3/F4 (the follow-up audit of that gate): the discovery predicate is a
LITERAL substring test (``strpos``) — the LIKE pattern treated ``_`` as a
single-character wildcard, so ``xXquarantineXy`` read as an orphan; only
identifier-shaped lines of the discovery read are orphans (a warning on
stderr never is); and a FAILED read has its own abort message — it never
claims orphan databases were found.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

# ── configuration (env-overridable) ─────────────────────────────────
DB_CONTAINER = os.environ.get("Z_SANDBOX_DB_CONTAINER", "z_sandbox_db")
API_CONTAINER = os.environ.get("Z_SANDBOX_API_CONTAINER", "z_sandbox_api")
DUMP_PATH = os.environ.get("Z_SANDBOX_DUMP_PATH", "/backup/z_sandbox_pg_dumpall_latest.sql")
DEV_DB = os.environ.get("Z_SANDBOX_DEV_DB", "ledgersg_dev")
TEST_DB = os.environ.get("Z_SANDBOX_TEST_DB", "test_ledgersg_dev")
REDIS_PASSWORD = os.environ.get("Z_SANDBOX_REDIS_PASSWORD", "ledgersg_redis_dev_password")
API_URL = os.environ.get("Z_SANDBOX_RECOVERY_API_URL", "https://ledgersg-api.jesspete.shop")
WEB_URL = os.environ.get("Z_SANDBOX_RECOVERY_WEB_URL", "https://ledgersg.jesspete.shop")
HINT_DOMAIN = os.environ.get("Z_SANDBOX_RECOVERY_HINT_DOMAIN", ".jesspete.shop")
DEMO_EMAIL = os.environ.get("Z_SANDBOX_DEMO_EMAIL", "demo@ledgersg.sg")
DEMO_PASSWORD = os.environ.get("Z_SANDBOX_DEMO_PASSWORD", "demo1234pass")
EXPECTED_OBJECTS = int(os.environ.get("Z_SANDBOX_EXPECTED_OBJECTS", "48"))
EXPECTED_POLICIES = int(os.environ.get("Z_SANDBOX_EXPECTED_POLICIES", "158"))
RESTORE_LOG = os.environ.get("Z_SANDBOX_RESTORE_LOG", "/tmp/z_sandbox_restore_log.txt")
FORWARDER = "/repo/docker/z-sandbox-loopback-forwarder.py"
# P330: the census excludes the Django framework families too (auth_%
# AND django_% AND token_% — the migrated dev database carries 11
# core.django_*/token_blacklist_* tables that read 59 against the 48
# domain objects; the pre-P330 filter false-alarmed a correct restore)
CENSUS_SQL = (
    "SELECT count(*) FROM information_schema.tables WHERE table_schema IN "
    "('core','coa','gst','journal','invoicing','banking','audit') "
    "AND table_name NOT LIKE 'auth\\_%' "
    "AND table_name NOT LIKE 'django\\_%' "
    "AND table_name NOT LIKE 'token\\_%'"
)

DOCKER: list[str] = ["sudo", "docker"]  # resolved in preflight
RESTORE_SUFFIX = os.environ.get("Z_SANDBOX_RESTORE_SUFFIX", "_restore")
RESTORE_DUMP_NAME = "dump_restore_names.sql"
# P336/D5 (OPS-01): the cutover QUARANTINES the live pair before the
# restores take their names — a rename, never a drop; the quarantine pair
# is dropped only after the api answers healthy (a failed health check
# leaves it in place for the rollback rename).
QUARANTINE_SUFFIX = "_quarantine_"
QUARANTINE_NAMES: list[str] = []
# F4: an orphan is a DATABASE NAME, and a database name is
# identifier-shaped — the discovery read's stderr (a psql warning, a
# docker note) never is
ORPHAN_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
RESTORE_DUMP_PATH = f"/tmp/{RESTORE_DUMP_NAME}"
# the single \b-anchored substitution: `_` is a word character, so
# `test_ledgersg_dev` has NO word boundary before `ledgersg` and maps to
# `test_ledgersg_dev_restore` in the same pass — the pre-P330 runbook's
# two chained substitutions double-suffixed it (`..._restore_restore`)
NAME_REWRITE_SED = (
    f"s/\\bledgersg_dev\\b/ledgersg_dev{RESTORE_SUFFIX}/g; "
    f"s/\\btest_ledgersg_dev\\b/test_ledgersg_dev{RESTORE_SUFFIX}/g"
)


def rewrite_dump_names(text: str, suffix: str = RESTORE_SUFFIX) -> str:
    """The HOST-side spec of the name rewrite (the Docker lane runs the
    equivalent sed inside the container). Only the two database names
    move — the role names (``ledgersg``, ``ledgersg_app``) and every
    other identifier stay byte-identical; the longer name is matched
    first so it is never double-suffixed."""
    text = re.sub(r"(?<![A-Za-z0-9_])test_ledgersg_dev(?![A-Za-z0-9_])",
                  f"test_ledgersg_dev{suffix}", text)
    text = re.sub(r"(?<![A-Za-z0-9_])ledgersg_dev(?![A-Za-z0-9_])",
                  f"ledgersg_dev{suffix}", text)
    return text


# ── plumbing ─────────────────────────────────────────────────────────
class Step:
    def __init__(self, name: str):
        self.name = name
        self.status = "?"
        self.detail = ""
        self.seconds = 0.0


STEPS: list[Step] = []


def run(cmd: list[str], timeout: int = 300) -> tuple[int, str]:
    """Run a command; return (rc, combined stdout+stderr).

    P333: this helper RAISES by design — ``subprocess.TimeoutExpired``
    when ``timeout`` elapses, ``OSError`` when the binary is missing or
    not executable. Every step body runs inside :func:`record`, which
    turns such an exception into the step's FAIL record; the two call
    sites outside a step (the abort paths' api restart and the phase-3
    ``docker cp``) carry their own never-raise handling."""
    proc = subprocess.run(
        cmd, capture_output=True, text=True, timeout=timeout, errors="replace"
    )
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def docker(*args: str, timeout: int = 300) -> tuple[int, str]:
    return run(DOCKER + list(args), timeout=timeout)


def psql(db: str, sql: str) -> tuple[int, str]:
    return docker(
        "exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc", sql
    )


def wait_healthy(container: str, timeout: int = 180) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        _, out = docker(
            "inspect", "--format", "{{.State.Health.Status}}", container, timeout=30
        )
        if out.strip() == "healthy":
            return True
        time.sleep(2)
    return False


def record(name: str, fn) -> Step:
    step = Step(name)
    STEPS.append(step)
    print(f"  [{len(STEPS):>2}] {name} ...", flush=True)
    t0 = time.monotonic()
    try:
        ok, detail = fn()
    except Abort:
        raise
    except Exception as exc:  # noqa: BLE001 — P333: a FAIL record, never a traceback
        # P333: the runner raises TimeoutExpired when a `docker exec`
        # overruns its timeout and OSError when the docker CLI is
        # missing — either used to escape main() as a raw traceback with
        # the api container left STOPPED (the restore phase stops it
        # first). The exception becomes THIS step's FAIL record (the
        # class and message are the detail); the caller's own status
        # check then runs the phase's abort path — the api restart and
        # the status report.
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    step.seconds = time.monotonic() - t0
    step.status = "PASS" if ok else "FAIL"
    step.detail = detail
    mark = "✓" if ok else "✗"
    print(f"       {mark} {step.status} — {detail} ({step.seconds:.1f}s)", flush=True)
    return step


class Abort(Exception):
    pass


def restart_api_after_abort() -> str:
    """The abort paths' ONE api-restart line (P333): best-effort and
    never-raising — the cleanup must reach the status report even when
    the restart itself is the call that fails. Returns the note the
    abort message prints: the confirmed restart, or the exact command
    the operator must run."""
    try:
        rc, out = docker("start", API_CONTAINER, timeout=120)
    except Exception as exc:  # noqa: BLE001 — the cleanup must never raise
        rc, out = -1, f"{type(exc).__name__}: {exc}"
    if rc == 0:
        return f"api restart issued (docker start {API_CONTAINER} -> rc 0)"
    return (
        f"the api was NOT restarted (docker start {API_CONTAINER} -> rc {rc}: "
        f"{out.strip()[-200:] or 'no output'}) — run: docker start {API_CONTAINER}"
    )


def http_request(
    url: str, method: str = "GET", payload: bytes | None = None,
    headers: dict[str, str] | None = None, timeout: int = 20,
    allow_redirects: bool = True,
) -> tuple[int, dict[str, str], bytes]:
    """Minimal urllib request; returns (status, headers-lowercased, body)."""
    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, hdrs, newurl):
            return None

    handlers: list = [] if allow_redirects else [_NoRedirect()]
    opener = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(url, data=payload, method=method)
    # Cloudflare 403s the default "Python-urllib" User-Agent (live-tested
    # 2026-12-26); the curl UA passes — send it unless the caller overrides.
    req.add_header("User-Agent", "curl/8.5.0")
    for key, value in (headers or {}).items():
        req.add_header(key, value)

    def _collect(raw) -> dict[str, str]:
        # multiple Set-Cookie headers must NOT collapse (dict-walking keeps
        # only the last) — join repeats so cookie checks see every cookie.
        out: dict[str, str] = {}
        for key, value in raw.items():
            low = key.lower()
            out[low] = f"{out[low]}; {value}" if low in out else value
        return out

    try:
        resp = opener.open(req, timeout=timeout)
        return resp.status, _collect(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, _collect(exc.headers), exc.read()


# ── phase 1 — preflight (non-destructive; aborts before touching anything) ──
def preflight() -> str:
    """Returns the dump md5 on success; raises Abort on any failure."""

    def _docker_access() -> tuple[bool, str]:
        global DOCKER
        for candidate in (["docker"], ["sudo", "docker"]):
            rc, _ = run(candidate + ["version"], timeout=30)
            if rc == 0:
                DOCKER = candidate
                return True, f"docker CLI ready (prefix: {' '.join(candidate)})"
        return False, "no working docker CLI (plain and sudo both failed)"

    s = record("preflight.docker_access", _docker_access)
    if not s.status == "PASS":
        raise Abort("docker access failed — nothing was touched")

    def _containers() -> tuple[bool, str]:
        states = {}
        for name in (DB_CONTAINER, API_CONTAINER):
            _, out = docker(
                "inspect", "--format", "{{.State.Health.Status}}", name, timeout=30
            )
            states[name] = out.strip()
        ok = all(v == "healthy" for v in states.values())
        return ok, ", ".join(f"{k}={v}" for k, v in states.items())

    if not record("preflight.containers", _containers).status == "PASS":
        raise Abort("db/api containers not healthy — restore aborted before any change")

    # P338 (the register's C4): the re-run-after-an-abort gate. The
    # quarantine pair this run mints is dropped only after the api
    # answers healthy — an earlier run that aborted before that drop
    # left its pair standing, and a fresh process's QUARANTINE_NAMES
    # starts EMPTY, so the re-run would never drop the orphans; worse,
    # when the earlier abort fell BETWEEN the quarantine and the cutover
    # rename the live names no longer exist and this run's own cutover
    # would fail confusingly (ALTER DATABASE ... RENAME on a missing
    # name). Fail-closed: DISCOVER the orphans by pattern BEFORE any
    # rename or drop and make the operator's decision explicit — never
    # adopt them (an auto-drop would destroy a potential rollback copy).
    #
    # F4: (a) ``run()`` concatenates stdout and stderr, and every
    # non-empty line of this read used to become an "orphan" — a psql
    # warning on stderr ("... each is a potential ROLLBACK COPY") aborted
    # a clean-slate recovery over a line naming no database. A database
    # name is identifier-shaped; only identifier-shaped lines are
    # orphans. (b) The abort message claimed orphans were FOUND even when
    # the read itself had failed (rc != 0, or the runner raised inside
    # ``record``): nothing was found then, the precondition is merely
    # unreadable — its own message, never the rollback-copy remedy.
    discovery_rc: int | None = None

    def _stale_quarantine() -> tuple[bool, str]:
        nonlocal discovery_rc
        # F3: a LITERAL substring test. The pre-F3 predicate was
        # ``datname LIKE '%_quarantine_%'`` — and ``_`` is LIKE's
        # single-character wildcard, so ``xXquarantineXy`` (any one
        # character in place of either underscore) matched and an
        # unrelated database aborted the recovery as a phantom orphan.
        rc, out = psql(
            "postgres",
            "SELECT datname FROM pg_database "
            f"WHERE strpos(datname, '{QUARANTINE_SUFFIX}') > 0 ORDER BY datname",
        )
        discovery_rc = rc
        if rc != 0:
            return False, (
                "the stale-quarantine discovery read failed "
                f"(rc {rc}: {out.strip()[-200:] or 'no output'})"
            )
        stale = [
            line.strip()
            for line in out.splitlines()
            if ORPHAN_NAME_RE.fullmatch(line.strip())
        ]
        if stale:
            return False, f"pre-existing quarantine database(s): {', '.join(stale)}"
        return True, "no pre-existing quarantine database — a clean slate"

    s = record("preflight.stale_quarantine", _stale_quarantine)
    if not s.status == "PASS":
        if discovery_rc is None or discovery_rc != 0:
            raise Abort(
                f"{s.detail} — the stale-quarantine discovery could not be read, so "
                "this run cannot know whether an earlier aborted run left a "
                "quarantine pair behind, and it refuses to proceed on an unreadable "
                f"precondition. Nothing was touched by this run — check the database "
                f"container ({DB_CONTAINER}) and re-run."
            )
        raise Abort(
            f"{s.detail} — each is a potential ROLLBACK COPY from an earlier "
            "aborted run, and this one refuses to orphan it further or to "
            "adopt it silently: either drop them deliberately once the "
            "standing databases are known good (docker exec "
            f"{DB_CONTAINER} dropdb -U ledgersg --if-exists <name>), or — "
            "if the earlier run stopped BETWEEN the quarantine and the "
            "cutover rename, leaving no live database — rename the "
            "quarantine pair back to the live names (ALTER DATABASE "
            f"\"<name>\" RENAME TO \"{DEV_DB}\" / \"{TEST_DB}\"), then "
            "re-run. Nothing was touched by this run."
        )

    def _dump_present() -> tuple[bool, str]:
        _, out = docker("exec", DB_CONTAINER, "sh", "-c",
                        f"ls -l {DUMP_PATH} 2>/dev/null || echo MISSING", timeout=30)
        if "MISSING" in out:
            return False, f"{DUMP_PATH} NOT FOUND in {DB_CONTAINER}"
        size = out.split()[4] if len(out.split()) > 4 else "?"
        if not size.isdigit() or int(size) < 500_000:
            return False, f"dump implausibly small ({size} bytes) — refusing to drop"
        return True, f"{DUMP_PATH} present ({int(size) / 1e6:.1f} MB)"

    if not record("preflight.dump_present", _dump_present).status == "PASS":
        raise Abort("dump missing/implausible — nothing was touched")

    def _dump_markers() -> tuple[bool, str]:
        _, out = docker("exec", DB_CONTAINER, "sh", "-c",
                       f"grep -c '^CREATE DATABASE' {DUMP_PATH}; "
                       f"md5sum {DUMP_PATH}", timeout=60)
        lines = [line for line in out.strip().splitlines() if line.strip()]
        n_create = lines[0] if lines and lines[0].isdigit() else "0"
        md5 = lines[1].split()[0] if len(lines) > 1 else "?"
        if n_create != "2":
            return False, f"expected 2 CREATE DATABASE markers, found {n_create} — refusing to drop"
        return True, f"markers ok (2 databases), md5 {md5}"

    s = record("preflight.dump_markers", _dump_markers)
    if not s.status == "PASS":
        raise Abort("dump marker sniff failed — nothing was touched")
    return s.detail.split("md5 ")[-1]


# ── phase 2 — the restore itself (destructive ONLY at the cutover) ─────
def restore_phase() -> None:
    """P330 order: stop the api → rewrite the dump's database names →
    replay into FRESH ``*_restore`` names → VERIFY both replacements
    (census + row parity) → only then drop the live pair and rename the
    restores into place. A replay that fails mid-way leaves the live
    databases untouched (the pre-P330 order dropped them first)."""

    def _stop_api() -> tuple[bool, str]:
        docker("stop", API_CONTAINER, timeout=120)
        return True, f"{API_CONTAINER} stopped (DB connections released; R1 forwarder killed)"

    # P333: a stop that itself fails (a timeout) must not pass silently
    # into the replay — nothing was touched, and the api comes back
    if not record("restore.stop_api", _stop_api).status == "PASS":
        raise Abort(
            f"stopping {API_CONTAINER} failed — nothing was touched; "
            f"{restart_api_after_abort()}"
        )

    def _rewrite() -> tuple[bool, str]:
        # the single \b-anchored substitution INSIDE the container (GNU
        # sed): both database names gain the suffix in one pass; the
        # double-suffix guard and the two-CREATE-DATABASE census are
        # ASSERTED, never assumed
        rc, out = docker(
            "exec", DB_CONTAINER, "sh", "-c",
            f"sed '{NAME_REWRITE_SED}' {DUMP_PATH} > {RESTORE_DUMP_PATH} && "
            f"grep -c 'restore_restore' {RESTORE_DUMP_PATH}; "
            f"grep -c '^CREATE DATABASE .*{RESTORE_SUFFIX}' {RESTORE_DUMP_PATH}; "
            f"md5sum {RESTORE_DUMP_PATH}",
            timeout=300,
        )
        lines = [line for line in out.strip().splitlines() if line.strip()]
        # grep -c prints 0 (and exits 1) when nothing matches — the sh
        # chain's `;` keeps going; the FIRST count is the double-suffix
        # census and must be exactly 0, the SECOND the restore-name census
        double = lines[0].strip() if lines else "?"
        creates = lines[1].strip() if len(lines) > 1 else "?"
        md5 = lines[2].split()[0] if len(lines) > 2 else "?"
        if double != "0":
            return False, f"double-suffix guard tripped ({double} restore_restore hits) — refusing to replay"
        if creates != "2":
            return False, f"expected 2 CREATE DATABASE *{RESTORE_SUFFIX} markers, found {creates} — refusing"
        return True, f"names rewritten (2 databases, md5 {md5}) -> {RESTORE_DUMP_PATH}"

    if not record("restore.rewrite_dump_names", _rewrite).status == "PASS":
        raise Abort(f"dump rewrite failed — nothing was touched; {restart_api_after_abort()}")

    def _replay_fresh() -> tuple[bool, str]:
        # any stale *_restore pair from an earlier aborted run goes first
        for db in (f"{TEST_DB}{RESTORE_SUFFIX}", f"{DEV_DB}{RESTORE_SUFFIX}"):
            docker("exec", DB_CONTAINER, "dropdb", "-U", "ledgersg", "--if-exists", db, timeout=120)
        rc, out = docker(
            "exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", "postgres",
            "-f", RESTORE_DUMP_PATH, timeout=600,
        )
        with open(RESTORE_LOG, "w", encoding="utf-8", errors="replace") as fh:
            fh.write(out)
        # the tolerated classes: roles pre-exist (cluster-global), a
        # RENAMED-PAIR member pre-exists (a stale pair the dropdb above
        # could not clear — connections held), and the test database's
        # known pytest-residue FK validation lane. P347 (2027-01-01_1
        # N-02): a database OUTSIDE the renamed pair is NOT tolerated —
        # the rewritten dump creates only the pair (the _rewrite step's
        # own 2-marker assertion), so any other name means the wrong
        # dump or the wrong cluster and must fail the phase loudly.
        pair_names = (re.escape(f"{TEST_DB}{RESTORE_SUFFIX}"), re.escape(f"{DEV_DB}{RESTORE_SUFFIX}"))
        n_role = len(re.findall(r"ERROR:.*role .* already exists", out))
        n_db = sum(
            len(re.findall(rf'ERROR:\s+database "{name}" already exists', out))
            for name in pair_names
        )
        n_fk = len(re.findall(r"violates foreign key constraint", out))
        n_other = len(re.findall(r"ERROR:", out)) - n_role - n_db - n_fk
        ok = n_other == 0
        detail = (
            f"rc={rc}; {n_role} harmless role-exists + {n_db} pre-existing-database "
            f"errors, {n_fk} FK validation failures (re-attached next phase), "
            f"{n_other} unexpected errors; log -> {RESTORE_LOG}"
        )
        return ok, detail

    s = record("restore.replay_fresh_names", _replay_fresh)
    if s.status != "PASS":
        # the LIVE databases were never touched — bring the api back and stop
        raise Abort(
            "replay into the fresh names failed — the LIVE databases are untouched; "
            f"{restart_api_after_abort()}, the *_restore pair left for inspection; "
            f"inspect {RESTORE_LOG}"
        )

    def _verify_fresh() -> tuple[bool, str]:
        # BOTH replacements carry the census, and the dev restore carries
        # the live dev database's organisation rows (the data-parity read)
        checks: list[tuple[str, str, str]] = []
        for db in (f"{DEV_DB}{RESTORE_SUFFIX}", f"{TEST_DB}{RESTORE_SUFFIX}"):
            rc, out = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc",
                             CENSUS_SQL, timeout=60)
            checks.append((f"{db} objects", out.strip(), str(EXPECTED_OBJECTS)))
            rc, out = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", db, "-tAc",
                             "SELECT count(*) FROM pg_policies", timeout=60)
            checks.append((f"{db} policies", out.strip(), str(EXPECTED_POLICIES)))
        # P333: the data-parity read. The RESTORE's own organisation
        # count is always read and must be a clean integer (a replacement
        # whose count cannot be read is a broken replacement — the skip
        # never applies to this side). The LIVE side is compared only
        # when it can be read: the disaster this tool exists for is a
        # live database that is missing or unreadable, and psql then
        # answers an error string — the pre-P333 comparison matched the
        # restore's count against that text and aborted with "did not
        # verify". The skip is logged explicitly; the census + policy
        # checks above carry the verification.
        rows_sql = "SELECT count(*) FROM core.organisation"
        restore_rc, restore_out = psql(f"{DEV_DB}{RESTORE_SUFFIX}", rows_sql)
        live_rc, live_out = psql(DEV_DB, rows_sql)
        restore_count, live_count = restore_out.strip(), live_out.strip()
        # The expectation derives from the DUMP ITSELF (the P338 doctrine
        # the FK counts already carry). A live database that has
        # legitimately advanced past the point-in-time snapshot — scratch
        # journeys mint rows after any dump — is an ADVISORY divergence,
        # never an abort: the live-parity gate aborted every honest late
        # restore (observed live: 18 rows vs the snapshot's 2 after the
        # audit e2e journeys ran between the snapshot and the restore).
        cat_rc, dump_text = docker(
            "exec", DB_CONTAINER, "cat", RESTORE_DUMP_PATH, timeout=60)
        expected_org, org_section_seen = 0, False
        if cat_rc == 0:
            current, in_org_copy = "?", False
            want_db = f"{DEV_DB}{RESTORE_SUFFIX}"
            for line in dump_text.splitlines():
                m = re.match(r'\\connect "?([a-z_0-9]+)"?', line)
                if m:
                    current = m.group(1)
                if re.match(r"COPY core\.organisation ", line):
                    in_org_copy = True
                    org_section_seen = org_section_seen or current == want_db
                    continue
                if in_org_copy:
                    if line.startswith("\\."):
                        in_org_copy = False
                    elif line.strip() and current == want_db:
                        expected_org += 1
        parity_note = ""
        if restore_rc != 0 or not restore_count.isdigit():
            checks.append((
                "dev organisation rows on the restore",
                f"rc {restore_rc}: {restore_count[:160] or '(no output)'}",
                "a readable count",
            ))
        elif org_section_seen:
            checks.append((
                "dev organisation rows (vs the dump)",
                restore_count, str(expected_org),
            ))
            if live_rc == 0 and live_count.isdigit() and live_count != restore_count:
                print(
                    f"       ! advisory: the live {DEV_DB} carries {live_count} "
                    f"organisation rows — it advanced past the snapshot "
                    f"({restore_count}); restoring rolls the extra rows back",
                    flush=True,
                )
            elif live_rc != 0 or not live_count.isdigit():
                # P342: the module docstring's P333 promise, restored —
                # a live side that cannot be read (the disaster this tool
                # exists for) is SKIPPED with an explicit line, never an
                # abort; the dump-derived count carries the verification.
                parity_note = (
                    f"live parity SKIPPED — the live {DEV_DB} cannot be read "
                    f"(rc {live_rc}); the dump-derived count carries the "
                    "verification"
                )
                print(f"       ! {parity_note}", flush=True)
        else:
            parity_note = (
                f"parity SKIPPED — the dump's organisation section cannot be "
                f"read (rc {cat_rc}); the census + policy checks carry the "
                "verification"
            )
            print(f"       ! {parity_note}", flush=True)
        failed = [f"{name}: got {got}, expected {want}" for name, got, want in checks if got != want]
        if failed:
            return False, "; ".join(failed)
        rows = (f"dev rows {restore_count}; {parity_note}" if parity_note
                else f"dev rows {restore_count} == the dump's own count")
        return True, (f"census {EXPECTED_OBJECTS}/{EXPECTED_POLICIES} on both restores; "
                      f"{rows}")

    if not record("restore.verify_fresh_names", _verify_fresh).status == "PASS":
        raise Abort(
            "the fresh restores did not verify — the LIVE databases are untouched; "
            f"{restart_api_after_abort()}, the *_restore pair left for inspection"
        )

    # P333: from the cutover's quarantine onward the api container is
    # still STOPPED (it restarts only in phase 4) — every abort past
    # this point names the remedy rather than leaving it stopped unmentioned.
    api_remedy = (
        f"The api container {API_CONTAINER} is still STOPPED (it restarts only "
        f"after the cutover): once the rename is done run "
        f"docker start {API_CONTAINER}, then re-apply the R1 forwarder"
    )

    def _quarantine_both() -> tuple[bool, str]:
        """P336/D5: RENAME the live pair to <db>_quarantine_<stamp> (both
        names recorded for the post-health drop). A failed rename aborts
        with the live pair intact or the first database already under its
        quarantine name — the remedy is a single rename back."""
        stamp = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
        QUARANTINE_NAMES.clear()
        done: list[str] = []
        for db in (DEV_DB, TEST_DB):
            quarantine = f"{db}{QUARANTINE_SUFFIX}{stamp}"
            rc, out = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", "postgres", "-c",
                             f'ALTER DATABASE "{db}" RENAME TO "{quarantine}";', timeout=60)
            if rc != 0:
                remedy = (
                    f" rename it back: ALTER DATABASE \"{done[0]}\" RENAME TO "
                    f"\"{done[0].split(QUARANTINE_SUFFIX)[0]}\"." if done else ""
                )
                return False, (f"quarantine rename of {db} failed: {out.strip()[-200:]} — "
                               f"the live pair is intact{remedy}")
            QUARANTINE_NAMES.append(quarantine)
            done.append(quarantine)
        # the postcondition (the old drop census's shape): no live name
        # survives — a surviving name means a rename silently missed
        rc, out = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg",
                         "-d", "postgres", "-tAc",
                         f"SELECT count(*) FROM pg_database WHERE datname IN ('{DEV_DB}','{TEST_DB}');",
                         timeout=60)
        if rc != 0 or out.strip() != "0":
            return False, (f"the live names still exist after the quarantine renames "
                           f"({out.strip() or 'psql failed'}) — rename them back or finish by hand")
        return True, f"{', '.join(QUARANTINE_NAMES)} (the live pair, quarantined)"

    if not record("restore.cutover_quarantine_live", _quarantine_both).status == "PASS":
        raise Abort(
            "the live pair could not be quarantined — the *_restore pair is intact "
            f"and NO live database was dropped. {api_remedy}"
        )

    def _rename() -> tuple[bool, str]:
        for db in (DEV_DB, TEST_DB):
            rc, out = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", "postgres", "-c",
                             f'ALTER DATABASE "{db}{RESTORE_SUFFIX}" RENAME TO "{db}";', timeout=60)
            if rc != 0:
                return False, f"rename of {db}{RESTORE_SUFFIX} failed: {out.strip()[-200:]}"
        return True, f"{DEV_DB}{RESTORE_SUFFIX} -> {DEV_DB}, {TEST_DB}{RESTORE_SUFFIX} -> {TEST_DB}"

    if not record("restore.cutover_rename_restores", _rename).status == "PASS":
        raise Abort(
            "rename of the restores failed — the live pair is intact under its "
            f"quarantine names ({', '.join(QUARANTINE_NAMES)}); rename them back "
            f"or finish the rename manually. {api_remedy}"
        )


# ── phase 3 — the pytest-residue FK re-attach (NOT VALID) ─────────────
def fk_reattach(tmpdir: str, dump_host: str) -> None:
    with open(dump_host, encoding="utf-8", errors="replace") as fh:
        dump_lines = fh.readlines()

    # \connect boundaries -> per-database sections
    connects: list[tuple[int, str]] = []
    for idx, line in enumerate(dump_lines, start=1):
        m = re.match(r'\\connect "?([a-z_0-9]+)"?', line)
        if m:
            # the rewritten dump connects to the *_restore names; the
            # cutover has renamed them back to the live names by the
            # time this phase runs
            connects.append((idx, m.group(1).removesuffix(RESTORE_SUFFIX)))

    def db_for_line(line_no: int) -> str:
        current = "?"
        for pos, db in connects:
            if pos <= line_no:
                current = db
        return current

    def _reattach() -> tuple[bool, str]:
        with open(RESTORE_LOG, encoding="utf-8", errors="replace") as fh:
            log = fh.read()
        failed = sorted(set(int(n) for n in re.findall(
            re.escape(RESTORE_DUMP_NAME) + r":(\d+): ERROR:.*violates foreign key constraint", log)))
        per_db: dict[str, int] = {}
        for line_no in failed:
            prev = dump_lines[line_no - 2].strip()
            stmt = dump_lines[line_no - 1].strip().rstrip(";")
            if "ALTER TABLE ONLY" not in prev:
                return False, f"unexpected dump shape at line {line_no}: {prev!r}"
            db = db_for_line(line_no)
            rc, _ = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg",
                           "-d", db, "-c", f"{prev} {stmt} NOT VALID;", timeout=60)
            if rc != 0:
                return False, f"NOT VALID re-attach failed at dump line {line_no} (db {db})"
            per_db[db] = per_db.get(db, 0) + 1
        if not per_db:
            return True, "no FK validation failures — clean dump, nothing to re-attach"
        return True, " + ".join(f"{db}: {n} constraints re-attached NOT VALID"
                                for db, n in sorted(per_db.items()))

    s = record("fk.reattach_not_valid", _reattach)
    if s.status != "PASS":
        raise Abort("FK re-attach failed — constraints missing; inspect the dump vs restore log")


# ── phase 4 — process recovery (restarts) ────────────────────────────
def process_recovery() -> None:
    def _restart_db() -> tuple[bool, str]:
        docker("restart", DB_CONTAINER, timeout=180)
        ok = wait_healthy(DB_CONTAINER, timeout=180)
        return ok, f"{DB_CONTAINER} restarted and healthy" if ok else f"{DB_CONTAINER} did not return healthy"

    if not record("process.restart_db", _restart_db).status == "PASS":
        raise Abort("db container unhealthy after restart — do not proceed; inspect logs")

    def _start_api() -> tuple[bool, str]:
        docker("start", API_CONTAINER, timeout=120)
        ok = wait_healthy(API_CONTAINER, timeout=180)
        return ok, f"{API_CONTAINER} started and healthy" if ok else f"{API_CONTAINER} did not return healthy"

    if not record("process.start_api", _start_api).status == "PASS":
        raise Abort("api container unhealthy after start — inspect logs")

    def _forwarder() -> tuple[bool, str]:
        docker("exec", "-d", "-e", f"Z_SANDBOX_REDIS_PASSWORD={REDIS_PASSWORD}",
               API_CONTAINER, "python3", FORWARDER, timeout=60)
        for _ in range(15):
            rc, _ = docker("exec", API_CONTAINER, "python3", "-c",
                           "import socket; socket.create_connection(('127.0.0.1', 6379), timeout=2).close()",
                           timeout=30)
            if rc == 0:
                return True, "R1 loopback forwarder re-applied and listening (127.0.0.1:5432+6379)"
            time.sleep(1)
        return False, "forwarder probe failed after 15 tries"

    if not record("process.r1_forwarder", _forwarder).status == "PASS":
        raise Abort("forwarder did not come up — pytest runs will fail until the §8a R1 one-liner is re-applied")


# ── phase 5 — database verification ──────────────────────────────────
def db_verify(dump_host: str) -> None:
    def _census(db: str):
        def fn() -> tuple[bool, str]:
            rc_objects, objects = psql(db, CENSUS_SQL)
            rc_policies, policies = psql(db, "SELECT count(*) FROM pg_policies")
            objects, policies = objects.strip(), policies.strip()
            ok = (rc_objects == 0 and rc_policies == 0
                  and objects == str(EXPECTED_OBJECTS)
                  and policies == str(EXPECTED_POLICIES))
            return ok, f"objects {objects} (expect {EXPECTED_OBJECTS}), policies {policies} (expect {EXPECTED_POLICIES})"
        return fn

    for db in (DEV_DB, TEST_DB):
        if not record(f"verify.census.{db}", _census(db)).status == "PASS":
            raise Abort(f"census failed on {db} — restore incomplete")

    # FK counts: expected per-DB derived from the dump itself
    with open(dump_host, encoding="utf-8", errors="replace") as fh:
        dump_lines = fh.readlines()
    connects = [m for m in (
        re.match(r'\\connect "?([a-z_0-9]+)"?', line) for line in dump_lines)]
    expected_fk: dict[str, int] = {}
    current = "?"
    for line in dump_lines:
        m = re.match(r'\\connect "?([a-z_0-9]+)"?', line)
        if m:
            current = m.group(1)
        if re.match(r"\s*ADD CONSTRAINT \S+ FOREIGN KEY", line):
            expected_fk[current] = expected_fk.get(current, 0) + 1

    def _fk_counts() -> tuple[bool, str]:
        results = []
        ok = True
        for db, expected in sorted(expected_fk.items()):
            rc, live = psql(db, "SELECT count(*) FROM pg_constraint WHERE contype='f'")
            live = live.strip()
            results.append(f"{db}: {live}/{expected}")
            if rc != 0 or live != str(expected):
                ok = False
        return ok, "FK constraints live/expected — " + "; ".join(results)

    if not record("verify.fk_counts", _fk_counts).status == "PASS":
        raise Abort("FK constraint counts mismatch — some constraints are missing")

    def _demo_user() -> tuple[bool, str]:
        rc, out = psql(DEV_DB,
                       f"SELECT count(*) FROM core.app_user WHERE email = '{DEMO_EMAIL}'")
        n = out.strip()
        return rc == 0 and n == "1", f"demo user {DEMO_EMAIL}: {n} row (expect 1)"

    if not record("verify.demo_user", _demo_user).status == "PASS":
        raise Abort("demo user missing after restore — the substrate is wrong")


# ── phase 6 — external-URL sanity ─────────────────────────────────────
def external_sanity() -> None:
    def _health() -> tuple[bool, str]:
        try:
            status, _, body = http_request(f"{API_URL}/api/v1/health/")
            ok = status == 200 and b'"status": "healthy"' in body
            return ok, f"GET {API_URL}/api/v1/health/ -> {status}"
        except Exception as exc:  # noqa: BLE001 — report any transport failure verbatim
            return False, f"health request failed: {exc}"

    if not record("external.api_health", _health).status == "PASS":
        raise Abort("external API health check failed — is the tunnel up?")

    def _drop_quarantine() -> tuple[bool, str]:
        """P336/D5: the api answered healthy on the restored pair — the
        quarantined live pair is now dropped. A failure here is reported,
        never fatal: the restore is complete and the pair only occupies
        space (drop it by hand)."""
        if not QUARANTINE_NAMES:
            return True, "no quarantine pair recorded (nothing to drop)"
        for name in QUARANTINE_NAMES:
            rc, out = docker("exec", DB_CONTAINER, "dropdb", "-U", "ledgersg", "--if-exists",
                             name, timeout=120)
            if rc != 0:
                return False, f"drop of {name} failed: {out.strip()[-200:]} — drop it by hand"
        return True, f"{', '.join(QUARANTINE_NAMES)} dropped"

    record("restore.cutover_drop_quarantine", _drop_quarantine)

    def _web_root() -> tuple[bool, str]:
        try:
            status, headers, _ = http_request(WEB_URL + "/", allow_redirects=False)
            location = headers.get("location", "")
            ok = status in (307, 302) and "/dashboard" in location
            return ok, f"GET {WEB_URL}/ -> {status} location={location or '(none)'}"
        except Exception as exc:  # noqa: BLE001
            return False, f"web root request failed: {exc}"

    if not record("external.web_root", _web_root).status == "PASS":
        raise Abort("external web root check failed")

    def _demo_login() -> tuple[bool, str]:
        try:
            payload = (
                f'{{"email":"{DEMO_EMAIL}","password":"{DEMO_PASSWORD}"}}'
            ).encode()
            status, headers, _ = http_request(
                f"{API_URL}/api/v1/auth/login/", method="POST", payload=payload,
                headers={"Content-Type": "application/json"},
            )
            if status == 429:
                return True, f"login rate-limited (HTTP 429) — treated as PASS-warn; retry in a minute"
            cookie_blob = headers.get("set-cookie", "")
            ok = (status == 200
                  and "refresh_token=" in cookie_blob
                  and f"Domain={HINT_DOMAIN}" in cookie_blob)
            return ok, (f"POST login -> {status}; refresh_token cookie: "
                        f"{'present' if 'refresh_token=' in cookie_blob else 'MISSING'}; "
                        f"session_hint Domain={HINT_DOMAIN}: "
                        f"{'present' if f'Domain={HINT_DOMAIN}' in cookie_blob else 'MISSING'}")
        except Exception as exc:  # noqa: BLE001
            return False, f"login request failed: {exc}"

    if not record("external.demo_login", _demo_login).status == "PASS":
        raise Abort("external demo login failed — auth flow broken after restore")


# ── phase 7 — the status report ───────────────────────────────────────
def report(dump_md5: str, t0: float) -> int:
    width = max(len(s.name) for s in STEPS) + 2
    print("\n" + "=" * 78)
    print(" z_sandbox PG Disaster Recovery — Status Report")
    print("=" * 78)
    for idx, step in enumerate(STEPS, start=1):
        print(f" [{idx:>2}] {step.name:<{width}} {step.status:<5} {step.detail}")
    print("-" * 78)
    failed = [s for s in STEPS if s.status != "PASS"]
    elapsed = time.monotonic() - t0
    if failed:
        print(f" VERDICT: FAILED — {len(failed)} step(s) did not pass. Inspect above.")
        rc = 1
    else:
        print(f" VERDICT: ALL GREEN — {len(STEPS)}/{len(STEPS)} steps passed.")
        rc = 0
    print(f" Snapshot restored: {DUMP_PATH} (md5 {dump_md5 or '?'})")
    print(f" Restore log: {RESTORE_LOG}")
    print(f" Elapsed: {elapsed / 60:.1f} min")
    print("=" * 78)
    return rc


_ABORTED = object()


def run_phase(phase, label: str, *, api_stopped: bool = False):
    """Run one phase and report its abort (P333). The script's own
    ``Abort`` — and, as the last resort, ANY other exception escaping a
    phase (a runner call outside a recorded step, a vanished file) —
    prints ``ABORTED: …``, lands a FAIL row in the status report and
    returns ``_ABORTED`` so ``main`` reaches the summary; a traceback is
    never the tool's last word. ``api_stopped`` marks the phases between
    the restore's api stop and phase 4's restart: there the api is
    brought back best-effort and the remedy is named. Returns the
    phase's own return value otherwise."""
    try:
        return phase()
    except Abort as exc:
        print(f"\nABORTED: {exc}")
    except Exception as exc:  # noqa: BLE001 — the last resort, by design
        detail = f"{type(exc).__name__}: {exc}"
        step = Step(f"unexpected.{label}")
        step.status, step.detail = "FAIL", detail
        STEPS.append(step)
        print(f"\nABORTED: unexpected {detail}")
        if api_stopped:
            print(f"         {restart_api_after_abort()}")
    return _ABORTED


def main() -> int:
    parser = argparse.ArgumentParser(
        description="z_sandbox mirror one-command disaster recovery "
                    "(restore from the latest pg_dumpall + process restarts + external sanity).")
    parser.add_argument("--yes", action="store_true",
                        help="non-interactive: skip the RESTORE confirmation")
    parser.add_argument("--sanity-only", action="store_true",
                        help="read-only: container status + external-URL sanity only, no restore")
    args = parser.parse_args()

    t0 = time.monotonic()
    print("z_sandbox PG Disaster Recovery")
    print(f"  db container : {DB_CONTAINER}")
    print(f"  api container: {API_CONTAINER}")
    print(f"  snapshot     : {DUMP_PATH}")
    print(f"  external URLs: {API_URL} + {WEB_URL}")

    dump_md5 = ""
    if not args.sanity_only:
        print("\n== Phase 1: preflight (non-destructive) ==")
        result = run_phase(preflight, "preflight")
        if result is _ABORTED:
            return report(dump_md5, t0)
        dump_md5 = result

        if not args.yes:
            print("\nWARNING: the next phase QUARANTINES BOTH DATABASES "
                  f"({DEV_DB} + {TEST_DB} are renamed, never dropped before the "
                  "restores are in place) and replays the snapshot; the "
                  "quarantine pair is dropped only after the api answers healthy.")
            answer = input("Type RESTORE to proceed: ").strip()
            if answer != "RESTORE":
                print("Aborted by operator. Nothing was touched.")
                return 1

        print("\n== Phase 2: restore (destructive) ==")
        if run_phase(restore_phase, "restore", api_stopped=True) is _ABORTED:
            return report(dump_md5, t0)

        print("\n== Phase 3: FK re-attach (pytest-residue NOT VALID) ==")
        tmpdir = tempfile.mkdtemp(prefix="z_sandbox_recovery_")
        dump_host = os.path.join(tmpdir, os.path.basename(DUMP_PATH))
        # P333: a runner exception here (the copy's timeout) is a
        # report, never a traceback — and the api, still stopped at
        # this point, comes back
        try:
            rc, out = docker("cp", f"{DB_CONTAINER}:{DUMP_PATH}", dump_host, timeout=120)
        except Exception as exc:  # noqa: BLE001 — report, then restart the api
            rc, out = -1, f"{type(exc).__name__}: {exc}"
        if rc != 0:
            print(f"\nABORTED: could not copy the dump out for FK parsing "
                  f"(rc {rc}: {out.strip()[-200:] or 'no output'}) — the restore "
                  f"itself completed; {restart_api_after_abort()}; re-attach the "
                  "pytest-residue FKs per the runbook's FK lesson")
            return report(dump_md5, t0)
        if run_phase(lambda: fk_reattach(tmpdir, dump_host), "fk_reattach",
                     api_stopped=True) is _ABORTED:
            return report(dump_md5, t0)

    print("\n== Phase 4: process recovery (restarts) ==") \
        if not args.sanity_only else None

    if args.sanity_only:
        # sanity-only: read-only checks (containers + external URLs)
        def _containers() -> tuple[bool, str]:
            states = {}
            for name in (DB_CONTAINER, API_CONTAINER):
                _, out = docker("inspect", "--format",
                                "{{.State.Health.Status}}", name, timeout=30)
                states[name] = out.strip()
            ok = all(v == "healthy" for v in states.values())
            return ok, ", ".join(f"{k}={v}" for k, v in states.items())

        record("sanity.containers", _containers)
        print("\n== External-URL sanity ==")
        run_phase(external_sanity, "external_sanity")
        return report(dump_md5, t0)

    if run_phase(process_recovery, "process_recovery") is _ABORTED:
        return report(dump_md5, t0)

    print("\n== Phase 5: database verification ==")
    if run_phase(lambda: db_verify(dump_host), "db_verify") is _ABORTED:
        return report(dump_md5, t0)

    print("\n== Phase 6: external-URL sanity ==")
    if run_phase(external_sanity, "external_sanity") is _ABORTED:
        return report(dump_md5, t0)

    return report(dump_md5, t0)


if __name__ == "__main__":
    sys.exit(main())
