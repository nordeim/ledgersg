### Executive Summary

All four containers (`z_sandbox_web`, `z_sandbox_api`, `z_sandbox_db`, `z_sandbox_redis`) and steps 1–6 of `docker/z-dev-sandbox-verify.sh` are healthy (`12 PASSED`). Step 7 fails because of **one immediate bug** and **two latent traps** that will surface as soon as the first is fixed:

1. **Immediate cause (`ModuleNotFoundError: No module named 'psycopg'`):** Step 7 of `docker/z-dev-sandbox-verify.sh` runs `docs/z_sandbox_sanity_check.py` with the **host's bare `python3`** as `root` instead of the **`z_sandbox_api` container's `/opt/venv/bin/python`** where `psycopg[binary]==3.3.3` and `requests==2.34.2` are installed.
2. **Guaranteed follow-on failure (`SANITY_EXPECT="10/10"`):** Both `docker/z-dev-sandbox-verify.sh` and `docker/z-dev-sandbox-verify.env` grep the script output for the literal substring `"10/10"`, which `docs/z_sandbox_sanity_check.py` **never prints**. Even once `psycopg` and `requests` are available and all 10 steps succeed, step 7 will still fail with `sanity check exit 0 but no '10/10' in its output`.
3. **Container-networking trap if switching to `docker exec`:** `docs/z_sandbox_sanity_check.py` defaults `--db-host` to `127.0.0.1`, which inside `z_sandbox_api` only works when the optional R1 loopback forwarder is active. Passing `--db-host db --db-port 5432 --api http://127.0.0.1:8000` aligns with the repo's canonical deployment procedure and works reliably even under `--no-start`.

**Recommended fix:** Keep the verification stack self-contained (no Debian SID system-Python mutation), run step 7 inside `z_sandbox_api` via `/opt/venv/bin/python`, and fix `SANITY_EXPECT` in both `docker/z-dev-sandbox-verify.sh` and `docker/z-dev-sandbox-verify.env`. No changes are needed to `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-sandbox-backend.Dockerfile`, or `docs/z_sandbox_sanity_check.py`.

---

### Root-Cause Review

#### 1. Why `ModuleNotFoundError: No module named 'psycopg'` happens on Debian SID

In `docker/z-dev-sandbox-verify.sh`:

- **Lines 55–57** unconditionally re-exec the script as `root`:
  ```bash
  if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
    exec sudo -- bash "$SCRIPT_PATH" "$@"
  fi
  ```
- **Line 203** breaks away from the containerized model used in steps 1–6 (`docker exec "$C_DB" ...` and `docker exec "$C_API" ...`) and runs the host interpreter:
  ```bash
  sanity_out="$(cd "$REPO_DIR" && python3 "$SANITY_SCRIPT" 2>&1)"
  ```
- On **Debian SID**, `/usr/bin/python3` is the rolling system Python protected by **PEP 668** (`EXTERNALLY-MANAGED`). It has neither `psycopg` (line 50 of `docs/z_sandbox_sanity_check.py`) nor `requests` (line 51, which would fail immediately after `psycopg`). Any user-owned venv on the host is also ignored once `exec sudo` switches to root's environment.
- By contrast, `docker/z-sandbox-backend.Dockerfile` builds `/opt/venv` with `/opt/venv/bin/pip install -e ".[dev]"` from `apps/backend/pyproject.toml` (which pins `psycopg[binary]==3.3.3` and `requests==2.34.2`) and sets `ENV PATH="/opt/venv/bin:$PATH"`. `docker/docker-compose-z-dev-sandbox.yml` mounts the repo root read-only at `/repo:ro` inside `z_sandbox_api`. This is also why step 5 (`docker exec "$C_API" python3 ...`) already succeeds.

#### 2. Why step 7 will still fail after `psycopg` is fixed (`SANITY_EXPECT`)

In `docker/z-dev-sandbox-verify.sh` (line 50 and lines 206–210):
```bash
SANITY_EXPECT="10/10"
...
if (( sanity_rc == 0 )) && printf '%s\n' "$sanity_out" | grep -qF -- "$SANITY_EXPECT"; then
```
And in `docker/z-dev-sandbox-verify.env` (line 39):
```bash
SANITY_EXPECT="10/10"
```
Because `z-dev-sandbox-verify.sh` sources `z-dev-sandbox-verify.env` **after** setting its built-in defaults, both files carry `"10/10"`.

However, `SanityCheck._report()` in `docs/z_sandbox_sanity_check.py` outputs:
```text
Total: 10 steps, 10 passed, 0 failed
RESULT: PASS — all sanity-check steps succeeded.
```
The string `"10/10"` is prose shorthand used in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (§16/§18); it never appears in script stdout/stderr. Once `psycopg` is resolved, step 7 will exit `0` from Python and still be marked `FAIL` by bash.

#### 3. Container networking and Django `ALLOWED_HOSTS`

When running `docs/z_sandbox_sanity_check.py` inside `z_sandbox_api`:

- **Database host:** `docs/z_sandbox_sanity_check.py` defaults `--db-host` to `127.0.0.1`. Inside `z_sandbox_api`, PostgreSQL is at `db:5432` (only reachable at `127.0.0.1:5432` when `z-sandbox-loopback-forwarder.py` is running). Explicitly passing `--db-host db --db-port 5432` avoids coupling step 7 to the R1 forwarder (especially with `--no-start`).
- **API URL:** `apps/backend/config/settings/development.py` sets `ALLOWED_HOSTS` to `localhost,127.0.0.1` by default. Using `--api http://127.0.0.1:8000` (matching the container's `runserver 0.0.0.0:8000`) avoids `DisallowedHost` HTTP 400 errors that `http://api:8000` would trigger.

---

### Recommended Fix (Container-Native Execution)

This is the cleanest and most durable fix on Debian SID: it uses the exact pinned packages inside `z_sandbox_api`, requires no host Python packages or venvs, and stays consistent with steps 1–6 and `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (§1, §17, §18).

#### Step 1 — Update `docker/z-dev-sandbox-verify.sh`

Apply the following two hunks to `/home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh`:

**A. Defaults block (around lines 48–51):**

```bash
# final sanity check (runs inside $C_API using the image's /opt/venv)
REPO_DIR=/home/project/Ledger-SG
SANITY_WORKDIR=/repo
SANITY_PYTHON=/opt/venv/bin/python
SANITY_API=http://127.0.0.1:8000
SANITY_DB_HOST=db
SANITY_DB_PORT=5432
SANITY_SCRIPT=docs/z_sandbox_sanity_check.py
SANITY_TAIL_LINES=5
SANITY_EXPECT="Total: 10 steps, 10 passed, 0 failed"
```

**B. Step 7 block (around lines 199–215):**

```bash
# ---- 7. sanity check ---------------------------------------------------------
section "7. sanity check (expect $SANITY_EXPECT)"
if ! docker exec "$C_API" test -f "$SANITY_WORKDIR/$SANITY_SCRIPT"; then
  fail "sanity script not found in $C_API: $SANITY_WORKDIR/$SANITY_SCRIPT"
else
  sanity_cmd=(
    docker exec -w "$SANITY_WORKDIR" "$C_API" "$SANITY_PYTHON"
    "$SANITY_SCRIPT"
    --api "$SANITY_API"
    --db-host "$SANITY_DB_HOST"
    --db-port "$SANITY_DB_PORT"
    --db-name "$PRIMARY_DB"
    --db-user "$DB_USER"
  )
  # If DB_PASSWORD isn't explicitly set in the env file, read POSTGRES_PASSWORD
  # from $C_DB so non-default Z_SANDBOX_DB_PASSWORD deployments still work.
  sanity_db_pw="${DB_PASSWORD:-$(docker exec "$C_DB" sh -c 'printf %s "${POSTGRES_PASSWORD:-}"' 2>/dev/null || true)}"
  if [[ -n "$sanity_db_pw" ]]; then
    sanity_cmd+=(--db-password "$sanity_db_pw")
  fi

  sanity_out="$("${sanity_cmd[@]}" 2>&1)"
  sanity_rc=$?
  printf '%s\n' "$sanity_out" | tail -n "$SANITY_TAIL_LINES"
  if (( sanity_rc == 0 )) && grep -qF -- "$SANITY_EXPECT" <<<"$sanity_out"; then
    pass "sanity check exit 0 and reported '$SANITY_EXPECT'"
  elif (( sanity_rc == 0 )); then
    fail "sanity check exit 0 but no '$SANITY_EXPECT' in its output"
  else
    fail "sanity check exited $sanity_rc"
  fi
fi
```

*(Using `<<<"$sanity_out"` instead of piping `printf | grep -qF` also avoids any potential `SIGPIPE` false-failure under `set -o pipefail` if output grows.)*

#### Step 2 — Update `docker/z-dev-sandbox-verify.env`

Because `z-dev-sandbox-verify.sh` sources `/home/project/Ledger-SG/docker/z-dev-sandbox-verify.env` after initializing defaults, update its sanity-check section in lockstep:

```bash
# final sanity check (runs inside $C_API)
REPO_DIR=/home/project/Ledger-SG
SANITY_WORKDIR=/repo
SANITY_PYTHON=/opt/venv/bin/python
SANITY_API=http://127.0.0.1:8000
SANITY_DB_HOST=db
SANITY_DB_PORT=5432
SANITY_SCRIPT=docs/z_sandbox_sanity_check.py
SANITY_TAIL_LINES=5
SANITY_EXPECT="Total: 10 steps, 10 passed, 0 failed"
# Optional: set DB_PASSWORD here only if you want to override reading POSTGRES_PASSWORD from $C_DB.
```

---

### Alternative Fix (Only if You Specifically Need Host-Side Execution on Debian SID)

If you deliberately want step 7 to run on the Debian SID host rather than inside `z_sandbox_api`:

- **Do not** run `sudo pip install --break-system-packages psycopg requests` — on rolling-release Debian SID this violates PEP 668 and risks clashing with `dpkg`-managed `python3-*` packages during upgrades.
- **Do not** rely only on `apt-get install python3-psycopg` — the script also imports `requests` on line 51, and Debian SID packages track rolling distro versions rather than the project's pinned `psycopg[binary]==3.3.3` / `requests==2.34.2`.
- **Do** create a root-accessible dedicated venv (required because `z-dev-sandbox-verify.sh` re-execs under `sudo`) and **still apply the `SANITY_EXPECT` fix** from Steps 1–2 above:

```bash
sudo apt-get update && sudo apt-get install -y python3-venv
sudo python3 -m venv /opt/ledgersg-verify-venv
sudo /opt/ledgersg-verify-venv/bin/pip install --upgrade pip
sudo /opt/ledgersg-verify-venv/bin/pip install "psycopg[binary]==3.3.3" "requests==2.34.2"
```

Then set `SANITY_PYTHON=/opt/ledgersg-verify-venv/bin/python` in `z-dev-sandbox-verify.env` and keep the loopback defaults (`SANITY_API=http://127.0.0.1:8000`, `SANITY_DB_HOST=127.0.0.1`, `SANITY_DB_PORT=5432`) because `z_sandbox_api` and `z_sandbox_db` publish those ports on `127.0.0.1`.

---

### Verification Plan

Run these checks in order after applying the fix:

1. **Syntax-check the modified script:**
   ```bash
   bash -n /home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh
   ```

2. **Confirm container interpreter & dependencies (pre-flight):**
   ```bash
   sudo docker exec z_sandbox_api /opt/venv/bin/python -c \
     "import psycopg, requests; print(psycopg.__version__, requests.__version__)"
   ```
   Expected: `3.3.3 2.34.2` (or similar `3.3.3` + pinned `requests`).

3. **Run `docs/z_sandbox_sanity_check.py` directly inside `z_sandbox_api` (mirroring §17/§18):**
   ```bash
   sudo docker exec -w /repo/docs z_sandbox_api /opt/venv/bin/python \
     z_sandbox_sanity_check.py \
     --api http://127.0.0.1:8000 \
     --db-host db --db-port 5432
   ```
   Expected: exit `0`, ending with:
   ```text
   Total: 10 steps, 10 passed, 0 failed
   RESULT: PASS — all sanity-check steps succeeded.
   ```

4. **Run the full verification script in both modes:**
   ```bash
   /home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh
   /home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh --no-start
   ```
   Expected: `ALL CHECKS PASSED (13)` with exit code `0` on both runs.

---

### Operational Watch-Outs (Non-Blocking)

- **Locked demo account on repeated runs:** Step 1 of `docs/z_sandbox_sanity_check.py` upserts `demo@ledgersg.sg`'s password and active/verified flags, but does not reset `failed_login_attempts` or `locked_until`. If an unrelated failed-login test ever locks `demo@ledgersg.sg` (documented as Category W in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`), step 2 (`Login`) will fail until you clear it:
  ```bash
  sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -c \
    "UPDATE core.app_user SET failed_login_attempts = 0, locked_until = NULL WHERE email = 'demo@ledgersg.sg';"
  ```
- **Runbook source (step 6):** Step 6 currently passes using `/home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md`. Note that §0 step 5 of `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` recommends keeping `RUNBOOK_SRC` pointed at the repo's canonical `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` so an archived host copy does not drift out of date.

---

 Fix Applied — Delivery Report

 Changes (exactly the validated fix, byte-for-byte; 2 files, +36/−8)

 docker/z-dev-sandbox-verify.sh — both hunks:
 1. Defaults block (L45–55): new comment + SANITY_WORKDIR=/repo, SANITY_PYTHON=/opt/venv/bin/python, SANITY_API=http://127.0.0.1:8000, SANITY_DB_HOST=db, SANITY_DB_PORT=5432, and
    SANITY_EXPECT changed "10/10" → "Total: 10 steps, 10 passed, 0 failed".
 2. Step 7 (L224–255): replaced host-side cd "$REPO_DIR" && python3 with a docker exec -w /repo z_sandbox_api /opt/venv/bin/python array carrying --api http://127.0.0.1:8000 --db-host db
    --db-port 5432 --db-name ledgersg_dev --db-user ledgersg; the DB password falls back to POSTGRES_PASSWORD read live from $C_DB (safe under set -uo pipefail; empty → script default); the
    success grep moved to a herestring.

 docker/z-dev-sandbox-verify.env — sanity section updated in lockstep (sourced after script defaults), plus the optional-DB_PASSWORD comment.

 Verification performed (static — this sandbox has no Docker daemon/venv)

 ┌─────────────────────────────────────────────────────────────────────────────────────────────────────┬────────────────────────────────────────────────────────────────────────────────────┐
 │ Check                                                                                               │ Result                                                                             │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ bash -n on the modified script                                                                      │ ✅ SYNTAX OK                                                                       │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ Env file parses; all new keys resolve                                                               │ ✅ SANITY_EXPECT=[Total: 10 steps, 10 passed, 0 failed],                           │
 │                                                                                                     │ SANITY_PYTHON=/opt/venv/bin/python, SANITY_DB_HOST=db                              │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ SANITY_EXPECT byte-matches the sanity script's actual emission (print(f"Total: {len} steps,         │ ✅ exact                                                                           │
 │ {passed} passed, {failed} failed"), L675)                                                           │                                                                                    │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ Grep predicate both directions                                                                      │ ✅ matches simulated passing output; correctly rejects 9 passed, 1 failed          │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ Standing gate test_z_sandbox_verify_rung_parity_p348.py (logic replicated exactly — it's a pure     │ ✅ EXPECT_RUNG=1.2.109 == schema header; EXPECT_OLDEST_RUNG=1.2.83 shaped          │
 │ file check)                                                                                         │                                                                                    │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ No other test pins the sanity section (searched tests/security/, workflows, Makefile)               │ ✅ only the rung-parity gate touches this env file, and only                       │
 │                                                                                                     │ EXPECT_RUNG/EXPECT_OLDEST_RUNG                                                     │
 ├─────────────────────────────────────────────────────────────────────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────────────┤
 │ git diff --stat — collateral review                                                                 │ ✅ only the two intended files                                                     │
 └─────────────────────────────────────────────────────────────────────────────────────────────────────┴────────────────────────────────────────────────────────────────────────────────────┘

 Notes

 - REPO_DIR is retained in both files per the validated fix doc (script/env parity), though step 7 no longer consumes it — deliberate, documented, harmless.
 - Live-host steps remaining (this authoring sandbox can't run them — no Docker daemon): the fix doc's verification-plan items 2–4 on the machine with the z_sandbox stack: container import
   probe (psycopg 3.3.3 requests 2.34.2), the direct in-container sanity run, then z-dev-sandbox-verify.sh in both modes expecting ALL CHECKS PASSED (13).
 - Watch-outs stand as validated: reset failed_login_attempts/locked_until for demo@ledgersg.sg if it ever locks (Category W), and consider repointing RUNBOOK_SRC at the canonical
   docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md per §0 step 5 (currently the archived copy — both are in sync at 14,633 bytes today).
