# dev-sandbox helper (`z-dev-sandbox.env` + `z-dev-sandbox.sh`)

Drop these two files next to `docker-compose-z-dev-sandbox.yml`:

```
/home/project/Ledger-SG/docker/
├── docker-compose-z-dev-sandbox.yml
├── z-dev-sandbox.env     <-- copy from here
└── z-dev-sandbox.sh      <-- copy from here
```

```bash
cp z-dev-sandbox.env z-dev-sandbox.sh /home/project/Ledger-SG/docker/
chmod +x /home/project/Ledger-SG/docker/z-dev-sandbox.sh
```

Then, from anywhere:

```bash
/home/project/Ledger-SG/docker/z-dev-sandbox.sh up      # build --no-cache + up -d --wait + ps
/home/project/Ledger-SG/docker/z-dev-sandbox.sh down    # down -v (deletes volumes)
```

No `sudo` prefix needed — the script re-executes itself with sudo, and it loads
the env file **after** becoming root, so the secrets never travel through a
long `sudo env VAR=... \` chain that a stray space can break.

## Commands

| command | what it runs |
|---|---|
| `up` | `compose build --no-cache` → summary → `compose up -d --wait` → container table |
| `build` | `compose build --no-cache` only |
| `down` | `compose down -v` (volumes deleted; `-v` implied) |
| `stop` / `start` / `restart` | `compose stop` / `start` / `restart` |
| `ps` | `docker ps -a --filter name=z_sandbox` |
| `logs [-f] [service...]` | `compose logs -f --tail=100 ...` |

## What was wrong with the original one-liner

1. **A newline had slipped inside the single-quoted `bash -c '...'` string**,
   right after `docker compose -f`:

   ```
   ... && docker compose -f
    docker-compose-z-dev-sandbox.yml up -d --wait ...
   ```

   Inside single quotes a newline is a literal newline, so `bash -c` received
   two lines: `docker compose -f` (missing its argument → `-f requires an
   argument`) and `docker-compose-z-dev-sandbox.yml up -d --wait` (treated as
   a command name → `command not found`). The whole `bash -c '...'` argument
   has to be one line, or the line breaks have to be escaped with `\` *outside*
   the quotes.

2. **`... | grep ... | tail -4` / `... | tail -5` hid the exit status.**
   The pipeline's status is `tail`'s status, which is always 0, so a failed
   `build` or a failed `up` still walked on to the next `&&` step and finished
   with "success". The script writes the full output to
   `z-dev-sandbox-build.log` / `z-dev-sandbox-up.log`, keeps the same short
   summary on screen, and checks docker's real exit code.

3. Anything after `\` (spaces!) turns the continuation into an escaped space —
   the bug from the previous message. The script has no continuations at all.

## Post-boot verification: `z-dev-sandbox-verify.sh`

`z-dev-sandbox-verify.sh` + `z-dev-sandbox-verify.env` replace the long
`echo "=== … ===" && sudo docker exec … && …` chain (schema rung, first-boot
log line, census, §8a R2/class K, loopback forwarder, /backup runbook,
sanity check).

```bash
cd /home/project/Ledger-SG/docker
./z-dev-sandbox-verify.sh              # run all 7 checks
./z-dev-sandbox-verify.sh --no-start   # probe the forwarder, don't start it
```

Each check prints PASS/FAIL, the script keeps going after a failure, and it
exits non-zero if anything failed (the `&&` chain plus `| tail` always exited
0). All the knobs — container names, `DB_USER`, `DBS`, `EXPECT_RUNG`,
paths, `REDIS_PASSWORD`, `SANITY_EXPECT` — live in `z-dev-sandbox-verify.env`.

## Notes

- `z-dev-sandbox.env` is a plain `KEY=VALUE` file, sourced with `set -a`, so
  the variables are exported for both `${...}` interpolation in the compose
  file and for the containers' own environment.
- Add `z-dev-sandbox-*.log` to `.gitignore` (and keep the env file out of git:
  it contains the dev secrets).
- If your `.gitignore` isn't an option, `chmod 600 z-dev-sandbox.env`.
