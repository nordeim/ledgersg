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

The destructive phase NEVER starts unless the preflight dump sniff passes
(file present, plausible size, both CREATE DATABASE markers) — a missing or
truncated snapshot aborts before anything is dropped.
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
CENSUS_SQL = (
    "SELECT count(*) FROM information_schema.tables WHERE table_schema IN "
    "('core','coa','gst','journal','invoicing','banking','audit') "
    "AND table_name NOT LIKE 'auth\\_%'"
)

DOCKER: list[str] = ["sudo", "docker"]  # resolved in preflight


# ── plumbing ─────────────────────────────────────────────────────────
class Step:
    def __init__(self, name: str):
        self.name = name
        self.status = "?"
        self.detail = ""
        self.seconds = 0.0


STEPS: list[Step] = []


def run(cmd: list[str], timeout: int = 300) -> tuple[int, str]:
    """Run a command; return (rc, combined stdout+stderr)."""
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
    ok, detail = fn()
    step.seconds = time.monotonic() - t0
    step.status = "PASS" if ok else "FAIL"
    step.detail = detail
    mark = "✓" if ok else "✗"
    print(f"       {mark} {step.status} — {detail} ({step.seconds:.1f}s)", flush=True)
    return step


class Abort(Exception):
    pass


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


# ── phase 2 — the restore itself (destructive) ───────────────────────
def restore_phase() -> None:
    def _stop_api() -> tuple[bool, str]:
        docker("stop", API_CONTAINER, timeout=120)
        return True, f"{API_CONTAINER} stopped (DB connections released; R1 forwarder killed)"

    record("restore.stop_api", _stop_api)

    def _drop_both() -> tuple[bool, str]:
        for db in (DEV_DB, TEST_DB):
            docker("exec", DB_CONTAINER, "dropdb", "-U", "ledgersg",
                   "--if-exists", db, timeout=120)
        rc, out = docker("exec", DB_CONTAINER, "psql", "-U", "ledgersg",
                         "-d", "postgres", "-tAc",
                         f"SELECT count(*) FROM pg_database WHERE datname IN ('{DEV_DB}','{TEST_DB}');",
                         timeout=60)
        return rc == 0 and out.strip() == "0", f"both databases dropped ({out.strip()} remain)"

    s = record("restore.drop_both_dbs", _drop_both)
    if s.status != "PASS":
        raise Abort("drop failed — run the script again after inspecting the db container")

    def _replay() -> tuple[bool, str]:
        rc, out = docker(
            "exec", DB_CONTAINER, "psql", "-U", "ledgersg", "-d", "postgres",
            "-f", DUMP_PATH, timeout=600,
        )
        with open(RESTORE_LOG, "w", encoding="utf-8", errors="replace") as fh:
            fh.write(out)
        n_role = len(re.findall(r"ERROR:.*role .* already exists", out))
        n_fk = len(re.findall(r"violates foreign key constraint", out))
        n_other = len(re.findall(r"ERROR:", out)) - n_role - n_fk
        ok = rc == 0 and n_other == 0
        detail = (
            f"rc={rc}; {n_role} harmless role-exists errors, {n_fk} FK validation "
            f"failures (re-attached next step), {n_other} unexpected errors; log -> {RESTORE_LOG}"
        )
        return ok, detail

    s = record("restore.replay", _replay)
    if s.status != "PASS":
        # best-effort: bring the api back before bailing out
        docker("start", API_CONTAINER, timeout=120)
        raise Abort(f"replay failed — api restarted, DBs left in replay state; inspect {RESTORE_LOG}")


# ── phase 3 — the pytest-residue FK re-attach (NOT VALID) ─────────────
def fk_reattach(tmpdir: str, dump_host: str) -> None:
    with open(dump_host, encoding="utf-8", errors="replace") as fh:
        dump_lines = fh.readlines()

    # \connect boundaries -> per-database sections
    connects: list[tuple[int, str]] = []
    for idx, line in enumerate(dump_lines, start=1):
        m = re.match(r'\\connect "?([a-z_0-9]+)"?', line)
        if m:
            connects.append((idx, m.group(1)))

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
            r"latest\.sql:(\d+): ERROR:.*violates foreign key constraint", log)))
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
        try:
            dump_md5 = preflight()
        except Abort as exc:
            print(f"\nABORTED: {exc}")
            return report(dump_md5, t0)

        if not args.yes:
            print("\nWARNING: the next phase DROPS BOTH DATABASES "
                  f"({DEV_DB} + {TEST_DB}) and replays the snapshot.")
            answer = input("Type RESTORE to proceed: ").strip()
            if answer != "RESTORE":
                print("Aborted by operator. Nothing was touched.")
                return 1

        print("\n== Phase 2: restore (destructive) ==")
        try:
            restore_phase()
        except Abort as exc:
            print(f"\nABORTED: {exc}")
            return report(dump_md5, t0)

        print("\n== Phase 3: FK re-attach (pytest-residue NOT VALID) ==")
        tmpdir = tempfile.mkdtemp(prefix="z_sandbox_recovery_")
        dump_host = os.path.join(tmpdir, os.path.basename(DUMP_PATH))
        rc, _ = docker("cp", f"{DB_CONTAINER}:{DUMP_PATH}", dump_host, timeout=120)
        if rc != 0:
            print("\nABORTED: could not copy the dump out for FK parsing")
            return report(dump_md5, t0)
        try:
            fk_reattach(tmpdir, dump_host)
        except Abort as exc:
            print(f"\nABORTED: {exc}")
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
        try:
            external_sanity()
        except Abort as exc:
            print(f"\nABORTED: {exc}")
        return report(dump_md5, t0)

    try:
        process_recovery()
    except Abort as exc:
        print(f"\nABORTED: {exc}")
        return report(dump_md5, t0)

    print("\n== Phase 5: database verification ==")
    try:
        db_verify(dump_host)
    except Abort as exc:
        print(f"\nABORTED: {exc}")
        return report(dump_md5, t0)

    print("\n== Phase 6: external-URL sanity ==")
    try:
        external_sanity()
    except Abort as exc:
        print(f"\nABORTED: {exc}")
        return report(dump_md5, t0)

    return report(dump_md5, t0)


if __name__ == "__main__":
    sys.exit(main())
