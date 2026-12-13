#!/opt/venv/bin/python3
"""Localhost (pete) poller for the LedgerSG VPS watchdog — run by cron every 2 min.

Canonical location: this project file (persists across reboots; never
run the cron entry from /tmp). Installed via /etc/cron.d/pete-jobs
(sudo) as user pete — see Install line below.

Why this exists: the VPS cage has no cron/systemd, so nothing outside
the watchdog/guard pair can revive them. This workstation-side cron
job is that external layer: every 2 minutes it SSHes to the VPS and
checks (a) the watchdog's own service table and (b) heartbeat age.

Response tiers:
  * all UP                  -> log OK, do nothing
  * some DOWN, heartbeat fresh (<120s) -> watchdog is alive and handling
    it (restart threshold/backoff/distress policy) -> log WARN, do nothing
  * heartbeat stale (>120s) -> watchdog (and possibly guard) dead:
      1. `bash -lc true` over SSH — the login profile's ensure block
         respawns watchdog+guard when no watchdog process exists
      2. recheck; if still stale, spawn both daemons directly
         (single-instance flocks make duplicates harmless)
  * SSH unreachable         -> log ALERT (host freeze / network);
    also probes the public domain health URL as an independent signal

Logs: ~/.local/state/ledgersg-poller/poller.log (self-truncates at 5 MB)
Lock: ~/.local/state/ledgersg-poller/poller.lock (no overlapping runs)
Install: /etc/cron.d/pete-jobs (root-owned, via sudo):
  `*/2 * * * * pete /opt/venv/bin/python3 /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py`
"""
import fcntl
import json
import os
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime

VPS = "u413004886@194.164.64.163"
SSH = ["ssh", "-p", "65002", "-i", "/home/pete/.ssh/id_ed25519-host-jp890",
       "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
       "-o", "StrictHostKeyChecking=accept-new", VPS]
STATE_DIR = "/home/pete/.local/state/ledgersg-poller"
LOG_PATH = f"{STATE_DIR}/poller.log"
LOCK_PATH = f"{STATE_DIR}/poller.lock"
HEALTH_URL = "https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1/health/"
STALE_AFTER = 120  # seconds without a heartbeat before declaring watchdog dead


def log(msg):
    os.makedirs(STATE_DIR, exist_ok=True)
    try:
        if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > 5 * 1024 * 1024:
            os.truncate(LOG_PATH, 0)
    except OSError:
        pass
    line = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_PATH, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def ssh(remote_cmd, timeout=60):
    try:
        r = subprocess.run(SSH + [remote_cmd], capture_output=True, text=True, timeout=timeout)
        out = (r.stdout + r.stderr).strip()
        # drop ssh_config noise lines if any
        out = "\n".join(l for l in out.splitlines() if "Unsupported option" not in l)
        return r.returncode, out
    except subprocess.TimeoutExpired:
        return -1, "ssh timeout"
    except Exception as e:  # noqa: BLE001
        return -1, f"{type(e).__name__}: {e}"


STATUS_CMD = (
    "python3 ~/ledgersg_watchdog.py --status; echo EXIT:$?; "
    "echo HB_AGE:$(( $(date +%s) - $(stat -c %Y ~/watchdog.heartbeat 2>/dev/null || echo 0) )); "
    "echo NPROC:$(pgrep -f ledgersg_watchdog.py | wc -l)"
)


def probe():
    """Returns dict(up=[...], down=[...], hb_age=int|None, nproc=int|None) or None if SSH fails."""
    rc, out = ssh(STATUS_CMD, timeout=90)
    if rc != 0 and "UP" not in out and "DOWN" not in out:
        return None, out
    up, down, hb_age, nproc = [], [], None, None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("UP"):
            up.append(line.split()[1])
        elif line.startswith("DOWN"):
            down.append(line.split()[1])
        elif line.startswith("HB_AGE:"):
            try:
                hb_age = int(line.split(":", 1)[1])
            except ValueError:
                pass
        elif line.startswith("NPROC:"):
            try:
                nproc = int(line.split(":", 1)[1])
            except ValueError:
                pass
    return {"up": up, "down": down, "hb_age": hb_age, "nproc": nproc}, out


def domain_health():
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=15) as r:
            body = r.read().decode(errors="replace")
            return r.status, ("healthy" in body)
    except urllib.error.HTTPError as e:
        return e.code, False
    except Exception as e:  # noqa: BLE001
        return -1, f"{type(e).__name__}"


def spawn_daemons_directly():
    cmd = (
        "mkdir -p ~/logs; "
        "python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log \"$HOME\" "
        "/usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'; "
        "python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log \"$HOME\" "
        "/usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'; "
        "echo spawned"
    )
    return ssh(cmd, timeout=60)


def main():
    os.makedirs(STATE_DIR, exist_ok=True)
    lock_fd = open(LOCK_PATH, "w")
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("another poller instance is running — exiting")
        return 0

    dcode, dhealthy = domain_health()
    res, raw = probe()
    if res is None:
        log(f"ALERT ssh unreachable (domain health={dcode} healthy={dhealthy}) — {raw[:160]}")
        return 1

    up, down = res["up"], res["down"]
    hb_age, nproc = res["hb_age"], res["nproc"]
    log(f"poll: up={len(up)} down={down or '[]'} heartbeat_age={hb_age}s watchdog_procs={nproc} "
        f"domain_health={dcode}/{dhealthy}")

    # Staleness first: a dead watchdog with all services momentarily UP
    # is still an emergency (nothing would revive the next failure).
    if hb_age is not None and hb_age > STALE_AFTER:
        log(f"ALERT watchdog heartbeat stale ({hb_age}s) — attempting revival")
        # Tier 1: login-shell ensure (.profile respawns watchdog+guard if no process)
        rc, out = ssh("bash -lc true", timeout=60)
        log(f"tier1 login-shell ensure rc={rc} {out[:120]}")
        time.sleep(25)
        res2, _ = probe()
        if res2 and res2["hb_age"] is not None and res2["hb_age"] <= STALE_AFTER:
            log(f"tier1 revived watchdog (heartbeat_age={res2['hb_age']}s, down={res2['down'] or '[]'})")
            return 0
        # Tier 2: spawn daemons directly (flocks make duplicates harmless)
        log("tier1 insufficient — spawning watchdog+guard directly")
        rc, out = spawn_daemons_directly()
        log(f"tier2 spawn rc={rc} {out[:160]}")
        time.sleep(20)
        res3, _ = probe()
        if res3:
            log(f"after tier2: up={len(res3['up'])} down={res3['down'] or '[]'} heartbeat_age={res3['hb_age']}s")
            return 0 if not res3["down"] else 1
        log("ALERT still unreachable after revival attempts")
        return 1

    if not down:
        return 0

    # Watchdog alive (fresh heartbeat): it owns recovery within its
    # threshold/backoff/distress policy. Observe only.
    log(f"WARN {len(down)} service(s) down but watchdog alive (heartbeat {hb_age}s) — watchdog handles it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
