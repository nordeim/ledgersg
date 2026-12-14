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
  * some DOWN, heartbeat young (<=75s) -> watchdog is alive and handling
    it (restart threshold/backoff/distress policy) -> log WARN, track the
    streak; a DOWN streak of >=4 polls (~8 min — beyond the watchdog's
    own distress+backoff worst case) escalates to an anchored watchdog
    restart (the wedged-but-ticking case)
  * heartbeat stale (>120s), or >75s with services DOWN (past the
    guard's own revival deadline the guard must be dead too — the
    2026-12-14 18:52 event, where waiting for 120s cost a poll cycle):
      1. `bash -lc true` over SSH — the login profile's ensure block
         respawns watchdog+guard when no watchdog process exists
      2. recheck; tier-2 spawns ONLY the daemons anchored-process
         counts prove absent (an unconditional spawn loses the flock
         race and its pre-exec pidfile write clobbers the live
         daemon's pidfile with a dead PID — SKILL lesson 26); a
         present-but-stale watchdog is anchored-killed first.
         Pidfiles are then verified against the anchored actual PIDs
         and rewritten when mismatched.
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
GUARD_AFTER = 75  # the guard's own revival deadline: heartbeat older than this
#                   with services DOWN means the guard failed too
STREAK_FILE = f"{STATE_DIR}/down_streak.json"
STREAK_ESCALATE_AT = 4  # consecutive DOWN polls (~8 min) before escalation
ESCALATE_COOLDOWN = 600  # seconds between escalations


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


# Anchored exact-cmdline counts: ^python3 excludes the remote shell, the $
# excludes the --status probe itself — counts are the REAL daemon counts
# (the old unanchored pgrep self-matched status+shell, reading 4 at rest).
STATUS_CMD = (
    "python3 ~/ledgersg_watchdog.py --status; echo EXIT:$?; "
    "echo HB_AGE:$(( $(date +%s) - $(stat -c %Y ~/watchdog.heartbeat 2>/dev/null || echo 0) )); "
    "echo WD_N:$(pgrep -f '^python3 /home/u413004886/ledgersg_watchdog.py$' | wc -l); "
    "echo GD_N:$(pgrep -f '^python3 /home/u413004886/ledgersg_watchdog.py --guard$' | wc -l); "
    "echo WD_PID:$(pgrep -f '^python3 /home/u413004886/ledgersg_watchdog.py$' | head -1); "
    "echo GD_PID:$(pgrep -f '^python3 /home/u413004886/ledgersg_watchdog.py --guard$' | head -1); "
    "echo WD_PIDF:$(cat /tmp/daemon-watchdog.pid 2>/dev/null); "
    "echo GD_PIDF:$(cat /tmp/daemon-watchdog-guard.pid 2>/dev/null)"
)


def _int_field(line):
    try:
        return int(line.split(":", 1)[1].strip())
    except (ValueError, IndexError):
        return None


def probe():
    """Returns dict(up, down, hb_age, wd_n, gd_n, wd_pid, gd_pid, wd_pidf,
    gd_pidf) or None if SSH fails."""
    rc, out = ssh(STATUS_CMD, timeout=90)
    if rc != 0 and "UP" not in out and "DOWN" not in out:
        return None, out
    res = {"up": [], "down": [], "hb_age": None, "wd_n": None, "gd_n": None,
           "wd_pid": None, "gd_pid": None, "wd_pidf": None, "gd_pidf": None}
    keymap = {"HB_AGE": "hb_age", "WD_N": "wd_n", "GD_N": "gd_n",
              "WD_PID": "wd_pid", "GD_PID": "gd_pid",
              "WD_PIDF": "wd_pidf", "GD_PIDF": "gd_pidf"}
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("UP"):
            res["up"].append(line.split()[1])
        elif line.startswith("DOWN"):
            res["down"].append(line.split()[1])
        else:
            for token, key in keymap.items():
                if line.startswith(token + ":"):
                    res[key] = _int_field(line)
    return res, out


def domain_health():
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=15) as r:
            body = r.read().decode(errors="replace")
            return r.status, ("healthy" in body)
    except urllib.error.HTTPError as e:
        return e.code, False
    except Exception as e:  # noqa: BLE001
        return -1, f"{type(e).__name__}"


WD_EXACT = "^python3 /home/u413004886/ledgersg_watchdog.py$"


def _spawn(name, log_path, extra=""):
    cmd = (
        f"mkdir -p ~/logs; python3 ~/ledgersg/scripts/daemonize.py {name} "
        f"{log_path} \"$HOME\" /usr/bin/bash -lc "
        f"'exec python3 ~/ledgersg_watchdog.py{extra}'"
    )
    return ssh(cmd, timeout=60)


def kill_watchdog_anchored():
    """SIGTERM the exact-cmdline watchdog (never the guard, never shells)."""
    return ssh(f"kill $(pgrep -f '{WD_EXACT}')", timeout=30)


def repair_pidfiles(res):
    """Rewrite a daemon pidfile from its anchored-verified actual PID when
    they disagree (the flock-refused-spawn clobber, SKILL lesson 26)."""
    fixes = []
    if res["wd_pid"] and res["wd_pidf"] != res["wd_pid"]:
        fixes.append(f"echo {res['wd_pid']} > /tmp/daemon-watchdog.pid")
    if res["gd_pid"] and res["gd_pidf"] != res["gd_pid"]:
        fixes.append(f"echo {res['gd_pid']} > /tmp/daemon-watchdog-guard.pid")
    if fixes:
        rc, out = ssh(" && ".join(fixes), timeout=30)
        log(f"pidfile repair rc={rc}: {'; '.join(fixes)} {out[:120]}")


def load_streak():
    try:
        with open(STREAK_FILE) as f:
            data = json.load(f)
        return int(data.get("count", 0)), float(data.get("last_escalation", 0))
    except (OSError, ValueError, TypeError):
        return 0, 0.0


def save_streak(count, last_escalation):
    try:
        with open(STREAK_FILE, "w") as f:
            json.dump({"count": count, "last_escalation": last_escalation}, f)
    except OSError:
        pass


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
    hb_age = res["hb_age"]
    log(f"poll: up={len(up)} down={down or '[]'} heartbeat_age={hb_age}s "
        f"watchdog_procs={res['wd_n']} guard_procs={res['gd_n']} "
        f"domain_health={dcode}/{dhealthy}")

    # Staleness first: a dead watchdog with all services momentarily UP
    # is still an emergency (nothing would revive the next failure).
    # hb > GUARD_AFTER with services DOWN is equally conclusive: the
    # guard's own revival deadline passed without a revival, so the
    # guard is dead too (2026-12-14 18:52: hb 74s, 3 down, procs gone —
    # waiting for 120s cost a full poll cycle).
    stale = hb_age is not None and (
        hb_age > STALE_AFTER or (hb_age > GUARD_AFTER and down)
    )
    if stale:
        log(f"ALERT watchdog heartbeat stale ({hb_age}s, down={down or '[]'}) — attempting revival")
        # Tier 1: login-shell ensure (.profile respawns watchdog+guard if no process)
        rc, out = ssh("bash -lc true", timeout=60)
        log(f"tier1 login-shell ensure rc={rc} {out[:120]}")
        time.sleep(25)
        res2, _ = probe()
        if res2 and res2["hb_age"] is not None and res2["hb_age"] <= STALE_AFTER and (res2["wd_n"] or 0) >= 1:
            repair_pidfiles(res2)
            log(f"tier1 revived watchdog (heartbeat_age={res2['hb_age']}s, down={res2['down'] or '[]'})")
            save_streak(0, load_streak()[1])
            return 0
        # Tier 2: anchored recheck — spawn ONLY what the exact-cmdline
        # counts prove absent (an unconditional spawn that loses the
        # flock race clobbers the live pidfile with a dead PID, SKILL
        # lesson 26); a present-but-stale watchdog is wedged, kill it
        # anchored before spawning its replacement.
        log("tier1 insufficient — anchored tier2")
        if res2:
            if (res2["wd_n"] or 0) == 0:
                rc, out = _spawn("watchdog", "~/logs/watchdog.log")
                log(f"tier2 spawn watchdog rc={rc} {out[:120]}")
            elif res2["hb_age"] is not None and res2["hb_age"] > STALE_AFTER:
                rc, out = kill_watchdog_anchored()
                log(f"tier2 anchored-kill wedged watchdog rc={rc} {out[:120]}")
                time.sleep(3)
                rc, out = _spawn("watchdog", "~/logs/watchdog.log")
                log(f"tier2 spawn watchdog rc={rc} {out[:120]}")
            if (res2["gd_n"] or 0) == 0:
                rc, out = _spawn("watchdog-guard", "~/logs/watchdog-guard.log", " --guard")
                log(f"tier2 spawn guard rc={rc} {out[:120]}")
        time.sleep(20)
        res3, _ = probe()
        tries = 0
        while res3 and res3["down"] and tries < 3:
            tries += 1
            time.sleep(25)
            res3, _ = probe()
        if res3:
            repair_pidfiles(res3)
            log(f"after tier2: up={len(res3['up'])} down={res3['down'] or '[]'} heartbeat_age={res3['hb_age']}s")
            save_streak(0, load_streak()[1])
            return 0 if not res3["down"] else 1
        log("ALERT still unreachable after revival attempts")
        return 1

    if not down:
        save_streak(0, load_streak()[1])
        return 0

    # Watchdog alive (young heartbeat): it owns recovery within its
    # threshold/backoff/distress policy. Observe — but bounded: a DOWN
    # streak beyond that policy's worst case (distress deferral +
    # priority recovery + max backoff) means wedged; escalate.
    count, last_escalation = load_streak()
    count += 1
    now = time.time()
    if count >= STREAK_ESCALATE_AT and now - last_escalation > ESCALATE_COOLDOWN:
        log(f"ALERT {count} consecutive DOWN polls despite watchdog heartbeat "
            f"({hb_age}s) — anchored watchdog restart")
        if (res["wd_n"] or 0) == 1:
            rc, out = kill_watchdog_anchored()
            log(f"escalation kill rc={rc} {out[:120]}")
            time.sleep(3)
            rc, out = _spawn("watchdog", "~/logs/watchdog.log")
            log(f"escalation spawn rc={rc} {out[:120]}")
            save_streak(0, now)
            return 0 if rc == 0 else 1
        log(f"ALERT escalation skipped: watchdog_procs={res['wd_n']} (expected exactly 1)")
        save_streak(0, now)
        return 1
    save_streak(count, last_escalation)
    log(f"WARN {len(down)} service(s) down but watchdog alive (heartbeat {hb_age}s, streak {count}) — watchdog handles it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
