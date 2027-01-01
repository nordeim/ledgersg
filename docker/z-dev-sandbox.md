## What was broken in this paste

Two things, both subtle:

**1. A newline landed inside the single-quoted `bash -c '…'` string** (right after `docker compose -f`):

```
… && docker compose -f          ← string ends here, line break
 docker-compose-z-dev-sandbox.yml up -d --wait 2>&1 | tail -5'
```

Inside single quotes a newline is a *literal* newline, so `bash -c` got:
- `docker compose -f` → `-f requires an argument`
- `docker-compose-z-dev-sandbox.yml up -d --wait` → `command not found`

The whole `bash -c '…'` argument must sit on one line (or use `\` continuation *outside* the quotes).

**2. `… | grep … | tail -4` and `… | tail -5` throw away the real exit status.** The pipeline returns `tail`'s status (always 0), so a failed `build` or failed `up` still runs the next `&&` step and looks like success. That's why you'd never notice a broken deploy from this command.

## Corrected one-liner (no scripts needed)

```bash
cd /home/project/Ledger-SG/docker && sudo env \
  Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef \
  Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION \
  Z_SANDBOX_REDIS_PASSWORD=ledgersg_redis_dev_password \
  NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
  Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop \
  Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop \
  bash -c '
    set -euo pipefail
    B=/tmp/zs-build.log U=/tmp/zs-up.log
    docker compose -f docker-compose-z-dev-sandbox.yml build --no-cache >"$B" 2>&1 || { echo "BUILD FAILED"; tail -30 "$B"; exit 1; }
    grep -E "writing image|naming to|ERROR|CANCELED" "$B" | tail -4 || true
    docker compose -f docker-compose-z-dev-sandbox.yml up -d --wait >"$U" 2>&1 || { echo "UP FAILED"; tail -30 "$U"; exit 1; }
    tail -5 "$U"
  ' && echo && sudo docker ps --format 'table {{.Names}}\t{{.Status}}' | grep -E 'NAMES|z_sandbox'
```

Key differences: no line break inside the quotes, no `| tail` swallowing the exit code, and a failed build stops before `up`.

## Better: the script + env file (both tested)

In the workspace, under `docker/`:

| file | purpose |
|---|---|
| `z-dev-sandbox.env` | the 7 vars as a plain `KEY=VALUE` file |
| `z-dev-sandbox.sh` | entry point: `up`, `build`, `down`, `stop`, `start`, `restart`, `ps`, `logs` |
| `README-z-dev-sandbox.md` | usage + the explanation above |

Install:

```bash
cp z-dev-sandbox.env z-dev-sandbox.sh /home/project/Ledger-SG/docker/
chmod +x /home/project/Ledger-SG/docker/z-dev-sandbox.sh
```

Use:

```bash
cd /home/project/Ledger-SG/docker
./z-dev-sandbox.sh up     # build --no-cache → up -d --wait → container table
./z-dev-sandbox.sh down   # down -v (volumes deleted)
```

Design notes:
- **No `sudo` prefix and no `sudo env VAR=… \` chain** — the script re-execs itself with `sudo`, then sources `z-dev-sandbox.env` with `set -a`. Secrets are read by root from the file; nothing to mangle by copy-paste.
- **Real exit codes**: full docker output goes to `z-dev-sandbox-build.log` / `z-dev-sandbox-up.log`; you keep exactly the short `writing image / naming to / ERROR / CANCELED` + 5-line `up` summary, plus the last 40 log lines on failure.
- **`ps`** uses `docker ps -a --filter name=z_sandbox` so stopped/restarting containers show up (the old `| grep` only showed running ones and dropped the header).
- `down` implies `-v`; passing `-v` again is de-duplicated.
- Warns if any of the 7 vars is empty in the env file instead of silently interpolating blank values.

Verified with a stubbed `docker` binary: `up` happy path, `down`, `down -v`, failing build (stops before `up`, exit 1), and `bash -n` syntax check — all pass. Add `z-dev-sandbox-*.log` to `.gitignore` and keep `z-dev-sandbox.env` out of git (it holds the dev secrets).
