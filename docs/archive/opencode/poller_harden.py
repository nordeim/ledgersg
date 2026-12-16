import os

p = "/home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py"
s = open(p).read()


def rep(old, new, label):
    global s
    assert s.count(old) == 1, (label, s.count(old))
    s = s.replace(old, new, 1)
    print("OK", label)


# --- 1. docstring tiers ---
rep(
    """Response tiers:
  * all UP                  -> log OK, do nothing
  * some DOWN, heartbeat fresh (<120s) -> watchdog is alive and handling
    it (restart threshold/backoff/distress policy) -> log WARN, do nothing
  * heartbeat stale (>120s) -> watchdog (and possibly guard) dead:
      1. `bash -lc true` over SSH — the login profile's ensure block
         respawns watchdog+guard when no watchdog process exists
      2. recheck; if still stale, spawn both daemons directly
         (single-instance flocks make duplicates harmless)
  * SSH unreachable         -> log ALERT (host freeze / network);
    also probes the public domain health URL as an independent signal""",
    """Response tiers:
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
    also probes the public domain health URL as an independent signal""",
    "docstring tiers",
)

# --- 2. constants ---
rep(
    """STALE_AFTER = 120  # seconds without a heartbeat before declaring watchdog dead""",
    """STALE_AFTER = 120  # seconds without a heartbeat before declaring watchdog dead
GUARD_AFTER = 75  # the guard's own revival deadline: heartbeat older than this
#                   with services DOWN means the guard failed too
STREAK_FILE = f"{STATE_DIR}/down_streak.json"
STREAK_ESCALATE_AT = 4  # consecutive DOWN polls (~8 min) before escalation
ESCALATE_COOLDOWN = 600  # seconds between escalations""",
    "constants",
)

# --- 3. STATUS_CMD with anchored counts + pidfile fields ---
rep(
    """STATUS_CMD = (
    "python3 ~/ledgersg_watchdog.py --status; echo EXIT:$?; "
    "echo HB_AGE:$(( $(date +%s) - $(stat -c %Y ~/watchdog.heartbeat 2>/dev/null || echo 0) )); "
    "echo NPROC:$(pgrep -f ledgersg_watchdog.py | wc -l)"
)""",
    """# Anchored exact-cmdline counts: ^python3 excludes the remote shell, the $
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
)""",
    "STATUS_CMD",
)

# --- 4. probe() parser ---
rep(
    '''def probe():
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
    return {"up": up, "down": down, "hb_age": hb_age, "nproc": nproc}, out''',
    '''def _int_field(line):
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
    return res, out''',
    "probe parser",
)

# --- 5. spawn helpers + pidfile repair + streak state (replace spawn_daemons_directly) ---
rep(
    '''def spawn_daemons_directly():
    cmd = (
        "mkdir -p ~/logs; "
        "python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log \\"$HOME\\" "
        "/usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'; "
        "python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log \\"$HOME\\" "
        "/usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'; "
        "echo spawned"
    )
    return ssh(cmd, timeout=60)''',
    '''WD_EXACT = "^python3 /home/u413004886/ledgersg_watchdog.py$"


def _spawn(name, log_path, extra=""):
    cmd = (
        f"mkdir -p ~/logs; python3 ~/ledgersg/scripts/daemonize.py {name} "
        f"{log_path} \\"$HOME\\" /usr/bin/bash -lc "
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
        pass''',
    "spawn/repair/streak helpers",
)

# --- 6. main(): stale tier + anchored tier2 + streak escalation ---
rep(
    '''    up, down = res["up"], res["down"]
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
    return 0''',
    '''    up, down = res["up"], res["down"]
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
    return 0''',
    "main tiers",
)

with open(p + ".new", "w") as f:
    f.write(s)
os.replace(p + ".new", p)
print("poller hardened in place")
