---
name: z-sandbox-tests-execution
description: 'Run the full LedgerSG test matrix inside the z-dev-sandbox Docker mirror (docker/docker-compose-z-dev-sandbox.yml) without hiccups. Use when asked to verify the codebase in Docker, run backend/web/e2e suites in containers, reproduce session_349-style results in the mirror, or when suite runs inside containers fail in unfamiliar ways. The gate set (P336): backend pytest, web vitest, tsc, eslint, the Playwright mobile-nav project live, and the e2e:full runner. Complements docker/README.md (the why) with an ordered agent procedure (the how).'
read_when:
  - Verifying LedgerSG in Docker containers (the z-dev-sandbox mirror)
  - Running pytest/vitest/tsc/eslint/playwright inside z_sandbox_api or z_sandbox_web
  - Diagnosing mirror-only test failures (collection errors, localhost connection refused, cookie/WebAuthn topology failures)
  - Repeating the mirror test cycle after a code or schema change
allowed-tools: Bash(sudo docker:*), Bash(sudo env:*), Bash(bash docker/run_z_sandbox_tests.sh:*), Bash(curl:*), Bash(bash scripts/bootstrap_demo_substrate_session40.sh:*)
---

# LedgerSG z-Sandbox Docker Test Execution

The ordered, deviation-proofed procedure for building the z-dev-sandbox
mirror (`docker/docker-compose-z-dev-sandbox.yml`: db + redis + api +
web) and running the full gate matrix inside it — backend pytest, web
vitest, `tsc --noEmit`, `eslint`, the Playwright `mobile-nav` project
(live, 17 rows), and the e2e:full runner — green. Every step below was
executed live on Docker 29.7.2 (2026-12-10 session; the gate set was
aligned with the native sandbox at the P336 revision, 2026-12-31);
each pitfall cost real debugging time. Companion documents:
`docker/README.md` (the why — read it for the narrative),
`docker/run_z_sandbox_tests.sh` (the executable procedure — this skill
drives it and explains the manual equivalents),
`docker/env_settings_explained.md` (every variable the compose and the
two apps read), `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`
(the native host sandbox this mirror reproduces).

**The one-command path** (use it unless you are debugging a leg):

```bash
bash docker/run_z_sandbox_tests.sh                 # build + up + substrate + every gate
bash docker/run_z_sandbox_tests.sh --no-e2e        # every gate except the e2e:full leg
bash docker/run_z_sandbox_tests.sh --e2e-only      # one leg (flags: --skip-build --skip-up --no-e2e --no-mobile-nav --backend-only --web-only)
```

Each gate prints `[PASS]`/`[FAIL]` with its summary line; the script
exits non-zero if any selected gate failed and restores the stack to
its pre-run configuration (trap-protected). Everything below is what
that script does, in order, so you can run legs manually, triage
failures, and never re-derive the workarounds.

## 0. The conventions that matter (the deviations that cost hours)

**P336 revision (2026-12-31 — the z-sandbox family's consistency
refresh).** The mirror's gate set now equals the native sandbox's:
`run_z_sandbox_tests.sh` runs backend pytest, web vitest, `tsc
--noEmit`, `npm run lint` and the Playwright `mobile-nav` project LIVE
(17 rows, zero skips — the browser leg of §7a is armed first, so the
seven rows that skip without `E2E_API_URL` run), then the e2e:full leg
(`--no-e2e` skips it). The compose, README, this skill and
`env_settings_explained.md` were reconciled at the same time; the
manifest pins below now read the P340 wave (its re-pin was a separate
item). The Docker side of this revision was validated statically — see
`docker/z_sandbox_last_refresh_summary.md` for exactly what was and
was not executed.

1. **Expected counts are manifest-driven — read them first.**
   `scripts/status_manifest.json` is the single source (`backend`,
   `web_unit`, `e2e`, `badge_total`), pinned to the status surfaces by
   the corpus gate. Latest mirror-verified run (2026-12-21, P284 at
   `68cd9402` + fix `d3312859`, fresh volumes at schema v1.2.96): **4807 / 1381 / 86**;
   the **P349** upstream brief (see the refresh summary) — the wave moves the target to **6110 / 1565 / 96** at **v1.2.109** (v1.2.109 — the P336 five-reports rung, census-blind, 48/158; the P332 posture rung:
   chk_igds_evidence VALIDATED + the dead audit.event_log INSERT grant revoked —
   census-blind, 48/158; the schema file's populated-database guard: a
   bare reload over a populated database REFUSES unless
   `-v ledgersg_force_reload=1` — the initdb chain loads FRESH databases
   and is unaffected; the container-lane posture mirror —
   check_docker_health.py's P332_IGDS_VALIDATED + P332_AUDIT_INSERT_REVOKED
   probes + 02-test-db.sh's verify_p332_rung_or_die first-boot mirror +
   the orchestrator's 2.51.0 entry [+12 backend rows, vitest holds]; the
   drill chain ends at apply_p332_rung.py); the P331 brief (the audit auth-shape
   vocabulary rung: RECOVERY_CODE_USED joins audit.append_event's own
   core.app_user whitelist — a FUNCTION-BODY rung, the census HOLDS 48/158;
   the container-lane audit-word mirror — check_docker_health.py's
   P331_AUDIT_WORD steady-state probe + 02-test-db.sh's
   verify_p331_rung_or_die first-boot mirror + the orchestrator's 2.50.0
   entry; the WebAuthn/MFA hygiene family [the advisory transports
   normalisation, the generic undecryptable bodies, the grouped
   recovery-code input]; the P330 follow-through [+22 backend rows, +1
   vitest row]; the drill chain ends at apply_p331_rung.py — the
   never-trail invariant holds); the P330 brief (the step-up retry's
   enrolment feedback closures are web-tier only; the container-lane v1.2.106
   parity mirror — check_docker_health.py's P325_RESTRICT steady-state
   probe + 02-test-db.sh's verify_p325_rung_or_die first-boot mirror +
   the orchestrator's 2.49.0 entry; the web file lane's
   residual-acknowledgment affordance — the filing dialog's checkbox +
   the client gate + the typed-400 inline lane [+8 backend rows, +7
   vitest rows]);
   the web tier's same-class sweep lands the shared src/lib/decimal-gate.ts
   module [the expanded-form counters ride the STRING never the float] now
   backing FIVE dialogs' input gates [the review-figures exemplar EXTENDED
   with the two new bounds; the coverage dialog — previously NO numeric
   gate at all; the payment dialog's finite/2dp/10^13 mirrors —
   Number("Infinity") > 0 passed the positive-only refine; the
   declare-final + retained-assets dialogs' finite/4dp/10^15 mirrors],
   +27 vitest rows; the e2e HOLDS at 86 — the LIVE UI walk through the
   real dialogs carried the lane [the coverage + certify probes' inline
   errors + the disabled submits — the round-trips never fired];
   the prior P322 brief set the 5327/1424 target — the review-figures
   bound-mirroring closure: the P321 dialog gains the two input gates it
   never mirrored client-side [the parseable-decimal per-box gate on
   CHANGED boxes only + the reason's 500-char cap], the web tier +6
   vitest rows, the backend HOLDS at 5327; the prior
   P321 brief set the 5327/1418 target — the review-figures UI closure: the P319
   review-figures capability gains its own web lane [the "Certify
   figures" dialog — the 17 overridable boxes pre-filled, the
   changed-boxes-only delta payload, the >=10-char evidence reason] + the
   two-lane review hook; the prior
   P319 brief set the 5327 target — the segregation product-shape: the
   review seam's figures payload + the
   file-time divergence refusal, the parity drill's app-role battery,
   the zero-basis apportionment warning, the F7/F8 UI-flow closure, the
   hardening batch [the tv bool guard + the F8 SR-rate derivation + the
   axe family]; the prior P323 brief read the target at 5332/1451/86
   at v1.2.104 (the box-lane NUMERIC(19,4) bound closure + the
   dialog family's decimal-gate module); the prior P318 brief read
   the target at 5306/1395/86 at
   v1.2.104 — the P318 register (the F7 supersession's own reversal, the
   ORM RESTRICT mirrors, the
   override-divergence disclosure, THE RUNG v1.2.104 (the 1.2.102
   fresh-boot seed row), the portability trio; the prior P317 brief read
   the target at 5293/1395/86 — the P317 register (the four
   2026-12-27 audit reports' codebase-side closure at the P317 tree;
   the prior P310 brief read 5293/1395/86 — the five 2026-12-26 audit
   reports' repo-side convergence — the required-claims doctrine, the
   key-custody denylist, THE RUNG v1.2.102 (the apportionment
   adjustment journal), the display+document truths; the prior P309 brief read the target at
   5238/1394/86 — the gate's own scope completion: the AST gate's rule 5
   (the bin FILE form) + the seam-call fallback exemption + the env-read DSN narrowing + the f-string/scripts containment pins + the multiplicity doctrine + the empty-PGHOST normalization + the Hostinger arithmetic pin; +
   the mirror's own arithmetic — the P304 changeset self-audit's validated
   set: the E111 capture-side completion [+1 pin t8, RED-first — the header
   regex now sees the FULL dotted-digit run, so a 4-part hand-edit
   '1.2.101.1' answers the malformed-header warning arm naming the raw
   full header instead of truncating to the equated '1.2.101' prefix;
   the false silent reproduced live on the check function; the t6/t7
   pins hardened with the arm's id/level + the Nd value-naming], the
   z-mirror rebuild feedback [the mirror validated P304 end-to-end at
   5142/1394/48-158 — the re-aim row closed], the committed rebuild
   log's 27 published dev-default values redacted per the P301 marker
   pattern, the CON-M2 FROM-version residual re-validated and
   registered [13 scripts; the naive shared-gate adoption trap named];
   a NO-RUNG wave: v1.2.101 holds, the census HOLDS 48/158);
   the **P296** upstream brief (see the refresh summary) moves the target
   to **5112 / 1390 / 86** at **v1.2.101** (the seam's own completeness —
   a NO-RUNG wave, NO rung application needed: the emit catch's own
   name — the P219 doctrine on both retention recovery arms: only
   the NAMED violation (uq_event_log_recovery_completes, sqlstate
   23505) is the idempotent ok, every other integrity failure is
   the audit-outage class; the resolution chain's one convention —
   the dual-tolerant is_file-validated chain across every applier
   seam: a directory-shaped PG_BIN resolves the join, a directory
   lacking psql ends in the typed refusal, never a phantom argv[0];
   the mirror's own PG_BIN invocation shape is honoured under BOTH
   conventions; the corpus tail repairs + the test-quality tail);
the **P295** upstream brief (see the refresh summary) moves the target
   to **5089 / 1390 / 86** at **v1.2.101** (the tree's own writability —
   the P294 changeset's standing self-audit found the P294
   whitenoise-closure session fixture's unconditional mkdir would have
   ERRORED EVERY TEST AT SETUP on the mirror's read-only /repo mount:
   the testing profile's STATIC_ROOT rebinds to the host tempdir
   (w3), so the mirror run this wave family was built to unblock is
   safe; the warnings ratchet's partial-collection error arm; the
   shared stamper's PG_BIN convention clash closed dual-tolerant (the
   mirror's own invocation shape); the v1.2.101 recovery-completion
   rung — the PARTIAL unique index uq_event_log_recovery_completes on
   audit.event_log ((new_data ->> 'completes')) WHERE action =
   'RETENTION_PURGE_RECOVERED', the DB-level idempotency for the
   retention-purge recovery row; the logout route's own identity gate
   (logout_user's keyword-only caller_id: a foreign-credential
   presentation answers the typed refresh_not_owned 401 before any
   write); the apply family's own alignment — scripts/
   _rung_pre_flight.py (the shared ordered-history pre-flight gate):
   the 17 ungated siblings adopt it, so re-running an old rung
   against a newer volume answers the typed exit-3 no-op with the
   DDL never running; the census HOLDS 48/158; the rung to apply at
   the mirror if still below: `scripts/apply_p295_rung.py`
   (v1.2.100 → v1.2.101, both databases)); the **P294** upstream brief (see the refresh summary) moves the target
   to **5036 / 1390 / 86** at **v1.2.100** (the mirror's own isolation —
   the owner's z-mirror feedback (the post-P293 rebuild: census 48/158
   + health green + substrate seeded, the suites red with 3544
   organisation_uen_key UniqueViolations on the hardcoded UEN
   123456789A + 3 CSS-compile failures) drove the wave: the
   unique_uen run-unique mint in the shared test_organisation fixture
   + the test_api_endpoints twin + the p17 mutability assertion; the
   runner header counts re-pinned 157→158 policies + 4292→5036; the
   fresh-boot provenance rewrite now honestly reads mirror-initdb;
   TEST_PG_HOST exported beside the loopback forwarder; the
   CSS-compile test hardened to runtime module resolution + the node
   environment; the refresh route's typed user_id gate (the P293
   audit's F-1); the v1.2.100 payment-retention rung —
   banking.payment's org FK CASCADE → RESTRICT (report 5's L-01 open
   half, the v1.2.98 journal.entry precedent); the census HOLDS
   48/158; the rung to apply at the mirror if still below:
   `scripts/apply_p294_rung.py` (v1.2.99 → v1.2.100, both
   databases)); the **P293** upstream brief before it: the seam's own
   completeness — the dangling-argv typed refusal + the canonical-triplet
   enforcement + the fence row asserted + the propagation chain
   pinned + the lawful-claim hardening (the unusable user_id /
   over-long sid shapes skip honestly, never a 500) + the full-path
   survivors + the twin rides the survivor verdict + the
   failed-probe copy + the apply-gate copy pin; NO schema rung —
   v1.2.99 HOLDS, the census HOLDS
   48/158; NO rung to apply at the mirror — the volumes stay at
   v1.2.99; the **P292** upstream brief before it: the verdict's own
   evidence (the arms whose verdict leaves the row's evidence only
   in the staging sibling speak for it + the survivors report arm
   names every kept-evidence file + the health probe's honest
   banner diagnosis + the stamper's argv typed refusal + the
   fence's read-side parity); the **P291** upstream brief before
   it: the report's own coherence (the shared stamper's typed exit
   + one report, one verdict —
   the walk's symlink doctrine + the unaudited-publish window's closure
   (the deferred reclaim + the compensating arm — the NEXT `--verify`
   completes a crash-interrupted recovery's audit row) + the purge's
   dangling-symlink pre-flight + the faithful dry run + the rung
   script's pre-flight version gate + the sid normalization; NO schema
   rung — v1.2.99 HOLDS, the census HOLDS 48/158; the rung to apply
   at the mirror if still below: `scripts/apply_p288_rung.py`
   (v1.2.98 → v1.2.99, both databases — the script now carries its own
   pre-flight version gate: a newer-rung volume is SKIPPED, exit 3); the **P288**
   upstream brief before it: the audited `--verify` recovery (the RETENTION_PURGE_RECOVERED vocabulary
   rung) + the post-commit staging survivor + the rowcount-aware promote +
   S-L2's post-sweep re-check; the P287 brief: the two-phase purge + the
   P286 self-audit wave (the org-creation GUC restore + the serving-role
   flip + the replay revocation's audit-outage availability + the
   registered rung v1.2.98 (the six auth-table REVOKEs + the
   one-default index + the journal.entry RESTRICT) + the unfiled
   liability line + the coverage boundary serializers + the audit
   register; the census HOLDS 48/158; the plan:
   docs/REMEDIATION_PLAN_2026-12-22_P286.md; the P285's 4850 at
   v1.2.97 is superseded; the
   sentence is pinned to the manifest by the p234/p235 corpus-pins
   gates). The mirror has NOT yet been re-verified at P286 (the
   z-mirror rebuild is the owner's standing deferral) — the first
   mirror run at this commit must upgrade the volumes with
   `scripts/apply_p286_rung.py` (v1.2.97 → v1.2.98, both databases)
   and expect the manifest counts above.
   Your target is always the manifest's number *at run time*; a
   mismatch is drift to investigate, never a number to round.
2. **`Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` in dev — exactly.**
   The schema §15 dev-parity password. Thirteen evidence tests connect
   as `ledgersg_app` with it; any other value fails them with password
   auth errors while the stack looks healthy.
3. **Every `docker compose` subcommand needs the four `Z_SANDBOX_*`
   vars** (`:?` interpolation guards run even for `ps`/`logs`/`down`).
   Under sudo: `sudo env Z_SANDBOX_SECRET_KEY=… Z_SANDBOX_DB_PASSWORD=…
   Z_SANDBOX_APP_PASSWORD=… Z_SANDBOX_REDIS_PASSWORD=…
   docker compose -f docker/docker-compose-z-dev-sandbox.yml …`.
   Plain `sudo docker exec|ps|logs <container>` needs no vars.
4. **The bare in-container pytest command is a trap.** The api
   container exports `DB_NAME=ledgersg_dev`, `DB_USER=ledgersg_app`,
   `DJANGO_SETTINGS_MODULE=development`; `testing.py` reads `DB_NAME`
   from the environment. Bare `pytest` targets the **dev** DB as the
   app role under development settings. Always override (see §5).
5. **Container recreates wipe in-container installs** (apt packages,
   chromium, forwarders, symlinks, `cp`'d fixes). Order is law:
   recreates first, installs second, log streamer **last**.
6. **Suites run sequentially, never overlapping** each other or any
   substrate probe (the sandbox skill §0.9 race doctrine applies
   unchanged in the mirror).
7. **The forced-reset pair is single-use.** Mint a fresh pair per e2e
   run (corpus-arm → register → export). Reusing the pair fails
   deterministically on run 2+ (already-flagged account).
8. **Never claim green from a truncated tail.** Tee full suite output
   to a log file and read the summary block (55/56-style ambiguity
   cost a full rerun in the authoring session).

## 1. Survey before touching anything (state-check, then branch)

```bash
cd <repo-root>
git log --oneline -3 && git status --porcelain | head     # tree state + junk dirs at root
cat scripts/status_manifest.json | head -8                # expected counts (convention 1)
sudo docker version --format '{{.Server.Version}}'
sudo docker ps -a --filter name=z_sandbox --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
sudo docker volume ls | grep z_sandbox                    # survived volumes = skip initdb fast path
curl -s -m 5 -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/api/v1/health/   # 200 = stack survived
curl -s -m 5 -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/                  # 307 = web survived
```

Branches: **fresh host** → full §2–§4. **Survived stack** (healthy
containers + volumes) → `--skip-build --skip-up` and start at §4's
substrate (idempotent). **Code changed since build** → rebuild the
affected image(s); the dev server serves the *image copy* (`/app`),
never the mount — a `cp` into `/app` is a debugging shortcut only,
never the deliverable.

## 2. Secrets and build

Dev values (override by exporting before any compose call):

| Var | Dev value | Why |
|---|---|---|
| `Z_SANDBOX_SECRET_KEY` | any ≥50-char string | signs dev JWTs only |
| `Z_SANDBOX_DB_PASSWORD` | `ledgersg_secret_to_change` | `ledgersg` superuser bootstrap (DEPLOYMENT §3 parity) |
| `Z_SANDBOX_APP_PASSWORD` | `CHANGE_ME_IN_PRODUCTION` | convention 2 — do not rotate in dev |
| `Z_SANDBOX_REDIS_PASSWORD` | any dev string | redis `requirepass`; also the forwarder's AUTH password |

```bash
sudo env Z_SANDBOX_SECRET_KEY=… Z_SANDBOX_DB_PASSWORD=… \
  Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=… \
  docker compose -f docker/docker-compose-z-dev-sandbox.yml build
sudo env … docker compose -f docker/docker-compose-z-dev-sandbox.yml up -d --wait --wait-timeout 900
```

Expectation: first web build transfers a ~790 MB context (host
`node_modules` rides along — ~7 min of a ~13 min build); backend
(apt + `pip install -e ".[dev]"`) ~2 min. Later builds layer-cache
but still transfer the context. Digest-pinned bases:
`postgres:17-trixie` (multi-platform manifest), `node:24-slim`.

## 3. Census gate (before any suite)

```bash
for db in ledgersg_dev test_ledgersg_dev; do
  sudo docker exec z_sandbox_db psql -U ledgersg -d "$db" -tAc \
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','v') AND n.nspname IN ('core','coa','gst','journal','invoicing','banking','audit') AND c.relname NOT LIKE 'django_%' AND c.relname NOT LIKE 'auth_%' AND c.relname NOT LIKE 'token_blacklist_%') || ' ' || (SELECT count(*) FROM pg_policies)"
done
# expect: 48 158   (both databases — P285 in-step: 157 → 158, the RLS
# purge rung's DELETE policy; the census HOLDS at P286's v1.2.98)
```

Use exactly this framework-excluding `pg_class` query (the initdb
chain's own `04-demo-substrate.sh` form). A naive
`information_schema.tables` count reads **above 42** once migrate-created
framework tables (`auth_group`, …) land in `core` — that is
counting-method drift, not schema drift (sandbox skill §8a-bis).

## 4. Demo substrate

```bash
# unlock first (a prior e2e run can lock the shared demo account):
sudo docker exec z_sandbox_db psql -U ledgersg -d ledgersg_dev -tAc \
  "UPDATE core.app_user SET failed_login_attempts=0, locked_until=NULL WHERE email='demo@ledgersg.sg'"
sudo docker logs -f z_sandbox_api > /tmp/backend.log 2>&1 &   # P197: the verify token rides api stdout — stream it (else "no verification token")
E2E_BACKEND_LOG=/tmp/backend.log \
  bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # host path (canonical)
# expect: "[substrate] complete" — then demo login answers HTTP 200
```

(Inside api the same script lives at
`/repo-scripts/bootstrap_demo_substrate_session40.sh` — **bash**, not
python; the host invocation against the published port is canonical.)

## 5. Backend leg (pytest, expect manifest `backend` passed)

Container prep (only the forwarder is per-run on the current image —
git, ripgrep and the psql path shim are baked into
`docker/z-sandbox-backend.Dockerfile`; the forwarder dies on any api
restart/recreate):

```bash
sudo docker exec -d -e Z_SANDBOX_REDIS_PASSWORD="$Z_SANDBOX_REDIS_PASSWORD" \
  z_sandbox_api python3 /repo/docker/z-sandbox-loopback-forwarder.py
sudo docker exec z_sandbox_api sh -c \
  'mkdir -p /tmp/ruff-cache-nobody && chown 65534:65534 /tmp/ruff-cache-nobody'
```

Host prep (script does + restores; manual equivalent):

```bash
# move every non-whitelisted top-level DIR aside (root-census gate
# whitelists exactly: apps docs scripts skills docker .git .github .ruff_cache)
# …move to a sibling backup dir on the same filesystem, restore after…
[ -e apps/backend/.venv ] || ln -s /opt/venv apps/backend/.venv   # lint tests exec .venv/bin/ruff
```

Run (workdir and every override are load-bearing — see §0.4; the leg
runs UNPRIVILEGED: the chmod-000 unreadability rows need a non-root
reader):

```bash
sudo docker exec -u 65534:65534 -w /repo/apps/backend \
  -e HOME=/tmp \
  -e DB_NAME=test_ledgersg_dev -e DB_USER=ledgersg \
  -e DB_PASSWORD="$Z_SANDBOX_DB_PASSWORD" \
  -e DJANGO_SETTINGS_MODULE=config.settings.testing \
  -e RUFF_CACHE_DIR=/tmp/ruff-cache-nobody -e TEST_PG_HOST=127.0.0.1 \
  z_sandbox_api python -m pytest -q -p no:cacheprovider 2>&1 | tee /tmp/z-backend.log | tail -3
```

Triage signatures: collection `IndexError: 4` ⇒ wrong workdir
(`/app` instead of `/repo/apps/backend`); `ConnectionError …
localhost:6379` ⇒ forwarder dead (restart it — any api
restart/recreate kills it); ruff cache `Read-only file system` ⇒
`RUFF_CACHE_DIR` unset; census-gate failure naming root dirs ⇒
move-aside missed one. Sequential only; single-process (never
`-n`/xdist — per-worker DBs carry no schema).

## 6. Web leg (vitest + tsc + eslint + the mobile-nav project — expect manifest `web_unit` passed for vitest)

The three static/unit gates run from `/app` and touch no container:

```bash
sudo docker exec z_sandbox_web sh -c 'ln -sfn /repo/docs /docs'
sudo docker exec -w /app z_sandbox_web npx vitest run 2>&1 | tee /tmp/z-web.log | tail -8
sudo docker exec -w /app z_sandbox_web npx tsc --noEmit 2>&1 | tee /tmp/z-tsc.log | tail -5     # zero errors
sudo docker exec -w /app z_sandbox_web npm run lint 2>&1 | tee /tmp/z-lint.log | tail -5       # zero problems
```

Run from the **image tree** `/app`: its `node_modules` are
`npm ci`-complete; a host `node_modules` may be stale (observed
missing declared `tw-animate-css` → compiled-CSS tests fail).
`/docs` exists solely for the GST-parity fixture
(`docs/parity_fixtures/gst_parity_p152.json`, resolved five levels
above its test file). Expected vitest shape: `Test Files 189 passed`,
`Tests 1565 passed` (counts per manifest at run time).

The **mobile-nav** gate is the fourth web gate and the one that needs
the browser leg: arm it first (§7a/§7b steps 1–3 — web recreated with
`NEXT_PUBLIC_API_URL=http://localhost:8000`, python3 + chromium
installed in web, the `LOOPBACK_HTTP=1` relay), then:

```bash
sudo docker exec -w /app \
  -e E2E_API_URL=http://localhost:8000 \
  -e E2E_DEMO_EMAIL=demo@ledgersg.sg -e E2E_DEMO_PASSWORD=demo1234pass \
  z_sandbox_web npx playwright test --project=mobile-nav 2>&1 | tee /tmp/z-mobile-nav.log | tail -12
# expect the last line "  17 passed (…)". "N passed, M skipped" = the
# browser leg was not armed (the 7 rows of mobile-nav.spec.ts skip
# without E2E_API_URL). CI must stay unset — set, Playwright would try
# to launch a second dev server on the read-only mount.
```

## 7. E2E leg (playwright via the runner, expect manifest `e2e` passed)

The long leg (~9 min plus its arming); `--no-e2e` skips it. It reuses
the browser leg the mobile-nav gate armed (idempotent — arming twice
never recreates web twice) and adds the forced-reset arming below.
When it ends the runner recreates api plain and web with the
`NEXT_PUBLIC_API_URL` it carried BEFORE the run (on the tunnel host:
the public API origin).

### 7a. The localhost rule (read before anything fails)

Browser origin, API origin and cookie scope must all say
**`localhost`** — never mix `127.0.0.1` and `localhost`, never use
the `api` service name browser-side:

- `ALLOWED_HOSTS` in `config/settings/development.py` defaults to
  `["localhost", "127.0.0.1"]` (env-read since P215, but not plumbed by
  the compose) → `Host: api:8000` ⇒ `DisallowedHost`.
- Cookies are host-scoped (ports ignored): `session_hint`/refresh
  cookies for host `127.0.0.1` are invisible to JS on
  `http://localhost:3000` ⇒ no pre-flight refresh ⇒ reloads bounce
  to `/login` (session/members/credit-notes cluster).
- WebAuthn RP id defaults to `localhost` ⇒ ceremonies fail from a
  `127.0.0.1` origin (passkey/passwordless cluster). The IP-form
  variant was tried and rejected — do not retry it.

Working topology: web recreated with
`NEXT_PUBLIC_API_URL=http://localhost:8000`; web-container loopback
relay (`LOOPBACK_HTTP=1` in the forwarder: `127.0.0.1:8000 →
api:8000`); `E2E_API_URL=http://localhost:8000`;
`PLAYWRIGHT_BASE_URL` unset (config default `http://localhost:3000`).

### 7b. Prep sequence (order is law — convention 5)

```bash
# 1. recreate web pinned to localhost (compose parameterises NEXT_PUBLIC_API_URL)
NEXT_PUBLIC_API_URL=http://localhost:8000 sudo env … docker compose … up -d --wait web
# 2. tools + chromium (must match @playwright/test — 1.58.2 → chromium-1208)
sudo docker exec z_sandbox_web sh -c \
  'apt-get update -qq && apt-get install -y -qq bash curl python3 && \
   npx playwright install --with-deps chromium && \
   ln -sfn /repo/scripts /scripts && ln -sfn /repo/docs /docs'
# 3. HTTP relay in web
sudo docker exec -d -e LOOPBACK_HTTP=1 -e Z_SANDBOX_REDIS_PASSWORD=… \
  z_sandbox_web python3 /repo/docker/z-sandbox-loopback-forwarder.py
# 4. arm forced-reset (7c) — recreates api; THEN 5. start the streamer:
sudo docker logs -f z_sandbox_api 2>&1 \
  | sudo docker exec -i z_sandbox_web sh -c 'cat > /tmp/backend.log' &
```

### 7c. Forced-reset arming (fresh pair every run)

The runner's own arming re-daemonizes a host backend — across
containers its `pgrep` finds nothing and it **fails soft** (spec
skips: 85 passed / 1 skipped = arming signature). To arm for real:

1. Mint pair: `FR_EMAIL=e2e-fr-$(date +%Y%m%d%H%M%S)-$(openssl rand -hex 4)@ledgersg.sg`, random password.
2. Corpus file (one sha256 line of the lowercased email) inside the
   mount: `docker/.e2e-breach-corpus.txt`.
3. Recreate api equipped: `BREACH_EMAIL_CORPUS_FILE=/repo/docker/.e2e-breach-corpus.txt`
   in the compose env; verify `/api/v1/health/` →
   `breach_corpus.email.loaded == true`, 1 entry.
4. Register the pair **after** the armed restart (`POST /auth/register/` → 201).
5. Export `E2E_FORCED_RESET_EMAIL/PASSWORD` into the runner exec
   (the runner preserves `process.env`). Restore afterwards:
   recreate api plain (empty `BREACH_EMAIL_CORPUS_FILE`), delete the
   corpus file, recreate web with the default `NEXT_PUBLIC_API_URL`.

### 7d. Run

```bash
sudo docker exec -w /app \
  -e E2E_API_URL=http://localhost:8000 -e E2E_BACKEND_LOG=/tmp/backend.log \
  -e E2E_FORCED_RESET_EMAIL="$FR_EMAIL" -e E2E_FORCED_RESET_PASSWORD="$FR_PASS" \
  z_sandbox_web node scripts/e2e-full-runner.mjs 2>&1 | tee /tmp/z-e2e.log | tail -6
```

From `/app` (not `/repo/apps/web`): the runner's Playwright
`outputDir` cannot be created on the read-only mount
(`ENOENT …/test-results`), and `/scripts` symlink covers its
substrate path. Bare `npx playwright test` is **not** a substitute —
specs require the runner's per-run credentials (`E2E_DEMO_*`) and
substrate; a bare run's ~17 passes are the no-backend subset only.

## 8. Failure triage (first check → fix)

| Symptom | First check | Fix |
|---|---|---|
| compose: `required variable … is missing` | env passed? | convention 3 |
| 13× `password authentication failed for ledgersg_app` | app password ≠ parity | §0.2 |
| pytest collection `IndexError: 4` (25 files) | workdir `/app`? | `-w /repo/apps/backend` |
| pytest `DisallowedHost` / settings surprises | settings env | `-e DJANGO_SETTINGS_MODULE=config.settings.testing` |
| cache tests `localhost:6379 ConnectionError` | forwarder alive? (`docker exec … ps`) | restart forwarder (dies on restart/recreate) |
| census gate lists root dirs | host junk present | move-aside (§5) |
| object count reads 41 | counting method | framework-excluding query (§3) |
| `cannot resolve tw-animate-css` | ran vitest from `/repo` | run from `/app` (§6) |
| parity fixture ENOENT | `/docs` symlink missing | §6 prep |
| substrate `FAIL: no token`; runner health probe fails | `Host: api` rejected | localhost rule (§7a) |
| reloads bounce to `/login` | mixed `127.0.0.1`/`localhost` | localhost everywhere (§7a) |
| passkey ceremonies fail | origin ≠ RP id host | localhost origin (§7a) |
| email-token specs find no token | streamer dead / started before a recreate | restart streamer last; check `/tmp/backend.log` size in web |
| forced-reset spec **skips** | arming incomplete | §7c (skip is fail-soft by design) |
| forced-reset spec **fails** (not skips) | reused FR pair / corpus not armed at register | fresh pair; register after armed restart (§7c) |
| `mkdir …/test-results` ENOENT | runner cwd under `/repo` | run runner from `/app` (§7d) |
| demo login `account_locked` | prior e2e negative-login specs | unlock SQL (§4) |
| e2e nav timeout (`page.goto` load / click never navigates), different test each run | Next dev on-demand compile latency on a fresh mirror under container CPU contention | rerun the e2e leg (warm); same test failing deterministically twice = investigate for real |
| external browser API calls CSP-blocked (`connect-src … api:8000`) | web started with the default `NEXT_PUBLIC_API_URL=http://api:8000` | recreate web with the external API origin (§12) |
| external login OK but reload bounces to `/login` | host-only `session_hint` on the API hostname, invisible on the web hostname (split-host tunnels) | single-host routing or env-driven cookie Domain (§12) |

## 9. The two mirror-found bugs (standing pattern)

Serving as `ledgersg_app` (FORCE RLS) on the non-org-scoped auth
routes (org GUC unset) exposed, and the mirror's e2e pinned, two
real bugs invisible under the native superuser server:

1. **Claim 404** — `email_invitation_service.claim()` fetched with
   `select_related("org", "role")`; RLS hides organisation/role rows
   at NULL org GUC, so the JOIN eliminated the invitation itself
   (correct token+hash still `invitation_not_found`).
2. **Accept 500** — `membership_service.accept_membership()` saved
   under the `user_organisation` UPDATE policy
   (`org_id = current_org_id()`), matching 0 rows →
   `update_fields` guard raised.

Both fixed the same way (grep the fix sites for the pattern): bare
fetch, then transaction-local
`SELECT set_config('app.current_org_id', %s, true)` with the row's
`org_id` before any joined read/write, inside the existing
`@transaction.atomic`. **Rule for all future non-org-scoped auth
code:** never JOIN or WRITE org-scoped tables without pinning the
org GUC first; a failure that reproduces only in the mirror is a
serving-role bug until proven otherwise.

## 10. Verification loop and reporting format

Loop per leg: run → read the **tee'd log's** summary block → on
failure, triage from §8, fix the *harness* (never edit app code to
dodge topology outside §9's pattern) → re-run that leg only
(`--backend-only` / `--web-only` / `--e2e-only`).

Report back in exactly this shape:

```
census:      ledgersg_dev 48/157 · test_ledgersg_dev 48/157
backend:     <manifest> passed in <time>  (or FAIL <n> — first failing file + signature)
web:         <manifest> passed (<files> files)
e2e:         <manifest> passed  (or SKIP forced-reset = arming incomplete)
stack:       4× healthy, plain configuration restored (web NEXT_PUBLIC default, api corpus off)
host:        git status clean of session artefacts (move-aside restored, shim/corpus removed)
```

Never report a suite green from a truncated `tail` — the summary
line and the exit code must both be in hand (convention 8).

## 11. Teardown, restore, hard rules

- The script's trap restores: moved-aside root dirs, `.venv` shim
  removal, corpus file removal, streamer kill. If SIGKILLed,
  restore manually: move dirs back from the
  `.z-sandbox-root-backup.*` sibling dir beside the repo, `rm
  apps/backend/.venv docker/.e2e-breach-corpus.txt`, kill any
  `docker logs -f z_sandbox_api` streamer.
- Plain restore (post-run, also on Ctrl-C): the runner captures the
  web container's `NEXT_PUBLIC_API_URL` after `up` and, when it ends,
  recreates api with empty `BREACH_EMAIL_CORPUS_FILE` and web with
  that captured value — `http://api:8000` on a loopback host, the
  public API origin on a tunnel host (never assume the loopback value
  there: it is README pitfall #25). Forwarders, streamers and the
  in-container tool installs die with the recreates — re-arm after a
  manual restore.
- `down` stops the stack (volumes survive); `down -v` also drops
  the databases — initdb runs only on an empty volume, so a schema-rung
  change reaches a HELD volume by one of two paths: apply the current
  rung host-side on both databases (`python3 scripts/apply_p332_rung.py`
  for the v1.2.108 posture rung) or wipe (`down -v`) and let the fresh
  initdb reload the file. The schema file's P332 populated-database
  guard REFUSES a bare reload over a populated database (nothing is
  touched unless `-v ledgersg_force_reload=1` is passed deliberately).
- **Never:** bare pytest in the api container (convention 4);
  `-n`/xdist pytest (per-worker schema-less DBs); suites in
  parallel with each other or probes; reuse a forced-reset pair;
  start the log streamer before the last recreate; use the
  `127.0.0.1` browser topology; `manage.py test`/migrate against
  the test DB; blanket-`GRANT` on `test_ledgersg_dev` (overrides
  the schema's deliberate REVOKE pair — sandbox skill §8a-bis).

## 12. External tunnel topology (Cloudflare — sanity checks, NOT suites)

When the mirror is published through a Cloudflare Tunnel
(`https://ledgersg.jesspete.shop/` → web :3000,
`https://ledgersg-api.jesspete.shop/` → api :8000; verified live
2026-12-11, P179 rebuild):

1. **Rebuild first if code moved** (`compose build api web`), volumes
   survive — apply the current rung host-side on a schema-rung change
   (`python3 scripts/apply_p332_rung.py`, both databases, for v1.2.108)
   or `down -v` for a fresh initdb at the file's current banner; the
   census gate (48/158) and the rung probes flag a stale volume first.
2. **Pin web to the external API origin** (this is the "web CSP"
   configuration — bundle `API_BASE_URL` and CSP
   `connect-src 'self' ${apiUrl}` both read `NEXT_PUBLIC_API_URL` at
   dev-server start; a recreate suffices, no rebuild):

   ```bash
   sudo env NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop \
     Z_SANDBOX_*=… docker compose -f docker/docker-compose-z-dev-sandbox.yml \
     up -d --wait --force-recreate web
   curl -sI https://ledgersg.jesspete.shop/ | grep -i content-security-policy
   # expect: connect-src 'self' https://ledgersg-api.jesspete.shop
   ```

   Development settings carry `CORS_ALLOW_ALL_ORIGINS = True`, so
   preflights pass unconfigured (production needs exact
   `CORS_ALLOWED_ORIGINS`).
   **P193 knobs (plumbed by compose, applied 2026-12-12):** recreate
   `api` alongside web with `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` =
   the real web hostname/origin (passwordless begin then answers
   `rpId = <web host>`, verified live), `Z_SANDBOX_CORS_ORIGINS` =
   the web origin (BINDS since P200 `51fc0dfa` — dev allow-all now
   yields to the knob: set → allow-all OFF + the explicit list,
   unset → the DX default; attacker origins refused, verified
   live post-rebuild. Requires the rebuilt api image — the dev
   server serves the baked `/app` copy, so the knob alone on a
   stale image stays inert), `Z_SANDBOX_TRUSTED_PROXIES` =
   `127.0.0.1` (the tunnel's loopback peer), and a random
   `Z_SANDBOX_HEALTH_DETAIL_TOKEN` (public health shrinks to the
   trio; the compose healthcheck sends `X-Health-Token` — read it
   back via `docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN`
   when a detailed body is needed in-network).
   **P201/P202 knobs (plumbed by compose since, applied at the
   P205 refresh):** `Z_SANDBOX_BUILD_SHA` = `git rev-parse HEAD`
   exported at the compose invocation (the public health body
   self-reports the additive `build_sha` beside the trio — no
   detail leak; unset = key absent), and
   `Z_SANDBOX_SESSION_HINT_DOMAIN` = the shared registrable
   domain (the P202 split-host closure: the JS-readable
   `session_hint` morsel carries `Domain=` so the web host's JS
   sees it and the pre-flight refresh survives a full reload —
   VERIFIED LIVE at P205 in both CLI browsers, login → reload
   stays on `/dashboard/`; the HttpOnly refresh token stays
   host-only; unset keeps the host-only posture byte-identical).
3. **Sanity-check with the preinstalled CLI browsers** (no install):
   `agent-browser` 0.45 — `open <web>` → expect `/login/` →
   `snapshot -i` → fill demo creds → click Sign In → expect
   `/dashboard/` → `console`/`errors` (expect: none) →
   `network requests --filter ledgersg-api` (OPTIONS+login+metrics
   200) → `screenshot`. `playwright-cli` 0.1.26 — same walk with
   `open`/`snapshot`/`fill`/`click`/`requests`/`console`/`screenshot`;
   `goto https://<api-host>/api/v1/health/` → JSON healthy.
   Dev-only noise through a tunnel: HMR websocket 502s, Cloudflare
   Insights beacon CSP-blocked — harmless, do not chase.
4. **Known split-host limitation (verified live):** login works, but
   a full reload bounces to `/login` — the host-only `session_hint`
   cookie (no `Domain` attr, `_refresh_cookie.set_session_hint`)
   sits on the API hostname, invisible to JS on the web hostname, so
   no pre-flight refresh fires once the in-memory token is gone.
   Closures: single-hostname tunnel routing (preferred, no code
   change) or an env-driven cookie Domain (code change). Passkeys
   additionally need `WEBAUTHN_RP_ID=<web hostname>`.
5. The test script restores plain config (`api:8000` / localhost
   e2e) — after any suite run, re-apply step 2 to restore the
   external pin. Never run the suites *through* the tunnel.

## Appendix — command index & time budget

| Step | Command (short form) | ~Time |
|---|---|---|
| Survey | §1 block | 1 min |
| Build (first) | `compose build` | 13 min (web context-dominated) |
| Up | `compose up -d --wait` | 1–3 min |
| Census + substrate | §3 + §4 | 1 min |
| Backend leg | §5 (prep + pytest) | 3 min |
| Web leg: vitest | §6 | 3 min |
| Web leg: tsc + eslint | §6 | 2 min |
| Web leg: mobile-nav (live) | §6 + the §7b browser leg | 5 min (incl. the chromium install on a fresh web container) |
| E2E prep | §7b+7c | 4 min |
| E2E run | §7d | 8–14 min |
| Full cycle | `bash docker/run_z_sandbox_tests.sh` | ~40 min first time, ~30 min warm (the P336 gate set: + tsc, eslint, the live mobile-nav project) |

Canonical artefacts: `docker/run_z_sandbox_tests.sh` (procedure),
`docker/z-sandbox-loopback-forwarder.py` (5432/6379/8000 relays),
`docker/README.md` (narrative + pitfalls table), this file (agent
driver). Last full-suite mirror-verified baseline 2026-12-11 (P178,
`17eba34e`, volumes wiped and re-initdb'd at schema v1.2.47): backend
3022 / web 1119 / e2e 86 green — the e2e leg needed three attempts
(two single-test dev-compile navigation timeouts, different tests
each run, then 86/86; see §8). P179 (`52024757`) rebuilt the images
only — suites skipped by instruction, external sanity checks green
(§12); manifest has since moved backend to 3063. P192 (`b3e9fb5f`,
2026-12-12): volumes wiped (v1.2.47 → v1.2.52, five rungs — census
41/137 both DBs) and the full canonical run green first attempt —
backend 3200 (481s) / web 1237 / e2e 86 (8.1m), the session_394
matrix; the runner's census pin moved 39/129 → 41/137 with the
rungs. P199 (`c21b4827` + the mirror-found register-panel fix,
2026-12-12): volumes wiped (v1.2.52 → v1.2.57 — census 42/141 both
DBs) and the full canonical run green — backend 3449 (516s) / web
1278 / e2e 86 (8.9m), the session_403 matrix. Two mirror-only
divergences found and fixed in the procedure: the substrate leg now
streams `docker logs` for the P197 verify token and skips the
bootstrap on a verified standing substrate (pitfall #21/#22 in the
README), and the forced-reset pair is email-verified like the native
runner. A third failure class — the register accept panel flipping
for the demo session planted by `page.request` cookies — was an app
bug fixed at source (`register-form.tsx` email-match guard; README
"Bugs found by the mirror" item 3). External tunnel sanity green
with the P193 knobs (§12). P200 (`51fc0dfa` + session log
`7b1900ea`, 2026-12-12): NO schema rung, NO dependency change, NO
compose change (census holds 42/141) — but the api+web images were
rebuilt anyway, because the only production delta (Leg A's
`development.py` CORS-knob binding) serves from the baked `/app`
copy, and the web suite runs from `/app` too (its new flip-guard
row is invisible until the web image rebuilds). Volumes HELD (no
wipe — the image rebuild is the whole refresh). Post-rebuild
mirror verification: `/app` vs `/repo` byte-match on both changed
files, CORS module 2/2 + parity gate 6/6 (backend, from `/repo`),
register-claim 6/6 (web, from `/app`), external tunnel: attacker
origin refused (the P199 residual, now closed live), allowed
origin exact, health trio, `rpId`, browser demo login green. The
full 3451/1279/86 matrix was proven natively at P200
(session_406); the mirror's last FULL matrix remains P199 above.
P201 (the audit-residual wave, 2026-12-13): schema rung
**v1.2.58 TRIGGER-BODY-ONLY** (the cross-type overlap trigger
`CREATE OR REPLACE` — the census HOLDS at 42/141 both DBs) — an
existing v1.2.57 volume applies the §13 idempotent rung block in
place, NO wipe; a fresh volume boots at v1.2.58 directly. The
api+web images MUST rebuild from HEAD (the wave's service-code
changes — the IGDS seam, the overlap predicates, the Low-cluster —
all serve from the baked `/app` copy), and the refresh run should
export `Z_SANDBOX_BUILD_SHA=$(git rev-parse HEAD)` so the mirrored
health body self-reports the build commit (the P201 provenance
knob; the `/api/v1/health/` `version` also derives from the
installed package now — `1.0.0` until pyproject's version moves).
The full 3504/1287/86 (155 files) matrix was proven natively at
P201; the mirror's next FULL run re-validates it live. Expect the
manifest number at run time
per §0.1.
P205 (the counterparty-classification wave, 2026-12-13): **NO schema
rung** — the contact columns (`is_gst_registered`, `country`) exist
since seed; the version pins stay v1.2.61; the census-trio stays
42/141; an existing v1.2.61 volume needs NO rung application. The
api+web images MUST still rebuild from HEAD (the contact serializers'
additive declarations + the derivation + the service's country
normalisation + the list Meta row serve from the baked `/app` copy;
the edit dialog's classification pair + the row badge + the detail's
supply-class badge ride the web image). The expect-lines move to
3594/1312/86 (160 files) — the runner's parity gate reads the
manifest. Expect the manifest number at run time per §0.1.
P205 mirror refresh EXECUTED (owner-side, 2026-12-13): the mirror
volumes were four rungs behind (v1.2.57 → v1.2.61 — every rung
column absent on both DBs while the census count misleadingly
held 42/141) → volumes WIPED + fresh initdb, images rebuilt from
HEAD, FULL canonical run green in-mirror — backend 3594 (506s) /
web 1312 / e2e 86 (9.0m), the session_412 matrix reproduced;
rung-column probes present ×8 (stepup 1, regime 1, supply 1,
snapshot ×5, both DBs). External phase applied the P201/P202
knobs beside the P193 five (§12): `Z_SANDBOX_BUILD_SHA` = HEAD
(public health self-reports `build_sha`) and
`Z_SANDBOX_SESSION_HINT_DOMAIN` = the registrable domain — the
latter CLOSED the split-host reload bounce live (both CLI
browsers: login → full reload stays on `/dashboard/`). The
runner's compose() now forwards both knobs.
P284 mirror refresh EXECUTED (2026-12-21): system prune first
(0B — the prior post-prune had cleared the reclaimable set;
disk holds 91%/14G free), volumes WIPED by instruction — fresh
initdb at schema v1.2.96 (seven rungs above the prior mirror
load v1.2.89: P274 v1.2.90, P275 v1.2.91, P278 v1.2.92, P279
v1.2.93, P280 v1.2.94, P281 v1.2.95, P282 v1.2.96; P283/P284
held the rung; the census HOLDS 48/157 both DBs; the schema
file's bytes moved +618/−33 lines, so the runner's ledger stamp
re-armed to the new live sha256 `b7519e66…`) — images rebuilt
from HEAD `68cd9402` (P274–P284 waves; backend 4637 → 4807, web
1361 → 1381). Run 1 read backend 4805/2-failed (web 1381, e2e 86
green): both failures the p235 mypy slice over ONE error —
P274's precision check at `coverage_service.py:1051` negated
`Decimal.as_tuple().exponent` (3429 > pin 3428); narrowed with
an `isinstance(exponent, int)` guard (behavior-identical — the
finite guard above refuses the str-exponent shapes); the
targeted slice re-ran 2/2 green and the owner committed the fix
as `d3312859` "z-sandbox fix patch" mid-run. Run 2 (final,
canonical): ALL SELECTED SUITES GREEN — backend 4807 (720s) /
web 1381 (168 files) / e2e 86 (8.4m). Post-load: census 48/157
both DBs, stamp `1.2.96|manual|<live hash>`, vocab intact, demo
login OK. External phase: seven knobs (BUILD_SHA=d3312859,
fresh token), all probes green, browser login + reload-survives
verified. Launched detached (setsid).
P273 mirror refresh EXECUTED (2026-12-20): system prune first
(39.57MB — the prior post-prune had cleared the reclaimable set;
disk holds 91%), volumes WIPED by instruction — fresh initdb at
schema v1.2.89 (two rungs above the prior mirror load v1.2.87:
P264 v1.2.88 PR1+PR-2/PR3 merge, P265 v1.2.89 standing-register
closure; the census HOLDS 48/157 both DBs; the schema file's
bytes moved +245/−9 lines, so the runner's ledger stamp re-armed
to the new live sha256 `be64d755…`) — images rebuilt from HEAD
`2e803f7e` (P264–P273 waves; backend 4489 → 4683, web 1343 →
1366). Run 1 read backend 4636/1-failed (web 1366, e2e 86
green): the P266 boot-object-set gate shells out to `rg` — the
api image lacked ripgrep; fixed in the mirror Dockerfile
(`ripgrep` added to the apt-get list; rebuilt image: `/usr/bin/rg`
ripgrep 14.1.1). Run 2 read backend 4683 + e2e 86 (8.4m) with
one web flake: `auth-provider-completion.test.tsx > reads the
current role's flags` asserted `can_file_gst` true after waiting
only for `"authed"` (`/auth/me/` renders before
`/organisations/` populates `currentRole`); the wait now targets
`"authed|Org A"` — a test-only source fix that passed in run 1
and in run 3. Run 3 (final, canonical): ALL SELECTED SUITES GREEN
— backend 4683 (743s) / web 1366 (165 files) / e2e 86 (8.0m).
Post-load: census 48/157 both DBs, stamp `1.2.89|manual|<live
hash>`, vocab intact, demo login OK. External phase: seven knobs
(BUILD_SHA=2e803f7e, fresh token), all probes green, browser
login + reload-survives verified. Launched detached (setsid).
P262 mirror refresh EXECUTED (2026-12-19): system prune first
(39.57MB — the prior post-prune had cleared the reclaimable set;
disk holds 91%), volumes WIPED by instruction — fresh initdb at
schema v1.2.87 (the version + census HOLD from the prior mirror
load: 48/157 both DBs; the schema FILE's bytes moved in the
P255–P262 waves — the P258 composite-FK constraint swap + the
P259/P260 extraction-fence block relocations — so the runner's
ledger stamp re-armed to the new live sha256) — images rebuilt
from HEAD `82f5c378` (P255–P263 waves; backend 4431 → 4534; the
P255 wave validated the P254 refresh's in-step source fixes at
source). FULL canonical run green FIRST PASS — no in-step
defects: backend 4573 (670s) / web 1343 (165 files) / e2e 86
(8.4m). The P254 runner arming carried clean (p244 psql shim +
ledger stamp both DBs). Post-load: census 48/157, stamp
1.2.87|manual|<live hash>, vocab intact, demo login OK.
External phase: seven knobs (BUILD_SHA=82f5c378, fresh token),
all probes green, browser login + reload-survives verified.
Launched detached (setsid).
P254 mirror refresh EXECUTED (2026-12-19): system prune first
(the prior post-prune had already reclaimed the reclaimable set —
39.57MB this cycle; disk holds 91%), volumes WIPED by instruction
— fresh initdb at schema v1.2.87 (six rungs above the prior
mirror load v1.2.81: the v1.2.82 rider probes, the intervening
rungs, v1.2.86 session_revoke (census 47/154 → 48/157), v1.2.87
TOTP skipped_window_start) — images rebuilt from HEAD `18d84a70`
(P243–P254 waves; backend 4292 → 4431, web 1316 → 1343). Run 1
read backend 4426/5-failed (web + e2e green), three causes, all
fixed in-step: (1) SIX mypy errors over the tests-ratchet pin
(3432): P251's two token_backend.decode sites (fixed with the
file's own cast("Token", …) house pattern), P253's unannotated
_revoke_legacy_recovery_siblings(exclude_pk), P254's E100 _rows
narrowing, and coverage_service ×2 — one a genuine RUNTIME bug
(is_configured() called the @property bool → TypeError whenever a
settings row exists; the call parens removed). All
behavior-identical except the coverage runtime fix. (2) The p244
rung-history gates shell out to a hardcoded author-sandbox psql
path — the runner now shims the container's psql onto it in the
backend-leg prep (.venv-shim precedent). (3) a3's apply-path
ledger stamp: a fresh initdb seeds only the fresh-boot row and
the apply scripts' ON CONFLICT DO NOTHING can't add the manual
row beside it — the runner now stamps the current header
version's fresh-boot row in place (applied_by='manual', checksum
= live file sha256, both DBs; version+hash derived from the
mounted schema file, generic across future rungs). Final FULL
run ALL GREEN: backend 4431 (685s) / web 1343 (165 files) / e2e
86 (7.6m). Post-load: census 48/157 both DBs, stamp
1.2.87|manual|<live hash>, vocab intact. External phase: seven
knobs (BUILD_SHA=18d84a70, fresh token), all probes green,
browser login + reload-survives verified. Harness note: launched
detached (setsid) from the start this cycle — no timeout kill.
P242 mirror refresh EXECUTED (2026-12-18): system prune first
(1.983GB reclaimed — stopped containers, dangling images, unused
networks, build cache; other projects' volumes untouched; disk
93% → 91%), volumes WIPED by instruction — fresh initdb at schema
v1.2.82 (five rungs above the prior mirror load v1.2.76: v1.2.77
journal-invariant backstop, v1.2.78 settlement ledger (census
42/141 → 43/144), v1.2.79 UEN claim (43/144 → 44/147), v1.2.80
filing break-glass (44/147 → 47/151), v1.2.82 index rider (holds
47/151)) — images rebuilt from HEAD `b6a59f9e` (P236–P242 waves;
backend 4117 → 4292). The runner's census gate still read the
stale 42/141 pair — re-pinned to 47/151 in-step (the initdb
chain's own 02-test-db.sh already expected 47/151 fail-closed).
FULL canonical run green FIRST PASS: backend 4388 (663s) / web
1316 (161 files) / e2e 86 (7.8m) — ALL SELECTED SUITES GREEN.
Post-load probes: census 47/151 both DBs, the P242
uq_filing_break_glass_one_active index present both DBs,
chk_event_log_action words intact, demo login OK. External
phase: seven knobs (BUILD_SHA=b6a59f9e, fresh health token,
hint-domain closure intact), CORS attacker-refused / allowed
exact, health-only trio + short build_sha public, rpId, CSP,
browser login → /dashboard/ + full reload stays, zero page
errors. Harness note: the run was launched detached (setsid) —
the foreground shell tool's 600s timeout SIGTERM'd the first
attempt mid-web-export; the relaunch reused the warm build
cache and its trap restored the census move-aside + .venv shim
cleanly.
P235 mirror refresh EXECUTED (2026-12-17): volumes WIPED by
instruction — fresh initdb at schema v1.2.76 (nine rungs above
the prior mirror load v1.2.68; census holds 42/141) — after a
system prune (3.433GB reclaimed; disk 94% → 91%) — images
rebuilt from HEAD `a19e9a7e` (P226–P235 waves; backend 3879 →
4117). Run 1 exposed TWO defects: (1) upstream lint findings in
scripts/verify-screenshots-session475.py (F541 ×4, E501 ×2,
I001 — the p161 default-profile + p178 selector gates both red;
fixed at source, behavior-identical). (2) THE RUNNER'S OWN
PIPESTATUS BUG: the tee-logging capture
`rc=${PIPESTATUS[0]}; tee_rc=${PIPESTATUS[1]}` (upstream edit)
dies under set -u — the first assignment is itself a command
and resets PIPESTATUS, so [1] is unbound; the script died
after the backend leg, web/e2e never ran. Fix at all three
sites: snapshot `pipe_rcs=("${PIPESTATUS[@]}")` in ONE
expansion, then index. Final FULL run: backend 4117 (606s) /
web 1314 / e2e 86 (7.9m) — ALL GREEN. Post-load: census 42/141
both DBs, P235 tombstone trigger arms present, vocab words
intact. External phase: seven knobs (BUILD_SHA=a19e9a7e), all
probes green, browser login + reload-survives verified.
P225 mirror refresh EXECUTED (2026-12-16): volumes WIPED by
instruction — fresh initdb at schema v1.2.68 (the P224 journal
INSERT-seal rung; census 42/141) — images rebuilt from HEAD
`aca87402` (P223–P225 waves; backend 3853 → 3879). Run 1 read
3876 passed / 3 failed, two causes: (1) the p213 poster gate —
the poster's sprint tile + both plan links still named P224
(the P225 wave re-aimed the poster's count tile but not its
sprint surfaces); fixed at source in docs/ledgersg_poster.html
(tile + 2 links → P225), gate green in-mirror after. (2) The
p224 T11 seal row (+ one unnamed sibling lost to the runner's
tail-3 truncation): the loopback-hardcoded raw-psycopg connects
read connection-refused — the runner's flat `sleep 2` after
`exec -d` races the forwarder's bind under load; with the relay
confirmed listening the p224 file is 8/8 isolated and the
backend-leg re-run is clean 3879/3879 (532s). Runner hardened:
start_forwarder now polls the probe port until the relay
answers (≤15s, loud WARNING otherwise) instead of sleeping 2s.
Post-load probes: P224 composite FKs ×3 + seal trigger present
both DBs; chk_event_log_action census intact (P222 gate green
in-mirror). External phase: seven knobs (BUILD_SHA=aca87402),
all probes green, browser login + reload-survives verified.
P222 mirror refresh EXECUTED (2026-12-15): volumes WIPED by
instruction — fresh initdb at schema v1.2.67 (NO rung change at
P222: file-internal comma fixes + the regression gate; census
42/141) — images rebuilt from HEAD `bb420eb8` (backend 3842 →
3853), FULL canonical run green FIRST PASS: backend 3853 (511s)
/ web 1314 / e2e 86 (7.8m). Fresh-load chk_event_log_action word
census verified on BOTH databases (39 words, 0 merged — the
bug #4 class closed upstream by the P222 gate:
tests/security/test_audit_vocab_live_census_p222.py, whose
first run found SIX more latent comma sites in the intermediate
vocabulary blocks beyond the mirror's final-block fix). The
mirror→upstream loop is proven end-to-end: mirror found bug #4
by execution → fix landed upstream → gate closed the class →
this refresh re-proves it on a fresh load. External phase:
seven knobs re-applied (BUILD_SHA=bb420eb8), all probes green,
browser login + reload-survives re-verified.
P221 mirror refresh EXECUTED (2026-12-15): volumes WIPED by
instruction — fresh initdb at schema v1.2.67 (P220 FUNCTION-only
v1.2.66 + P221 ADD-COLUMN v1.2.67; census holds 42/141) — images
rebuilt from HEAD `3622aa4d` (P217–P221 waves; backend 3791 →
3842). FIRST RUN EXPOSED TWO GENUINE AT-HEAD DEFECTS (both fixed
at source, both only visible on a fresh full run): (1) a missing
comma in database_schema.sql's final chk_event_log_action
re-derive merged 'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED'
into one bogus concatenated literal (Postgres joins adjacent
literals across a newline) — every such audit emit CHECK-failed,
swallowed fail-open, and poisoned its transaction: 36 backend
failures. Owner-side DBs applied live never saw it (their
constraint predates the file's last ALTER). Infra README bug #4.
(2) The p207 guide sweep-note pin's 5000-byte head window was
outgrown again (P214 note at byte 5544; widened to 6000, the
P219 convention). Post-fix + second wipe: backend 3842 (511s;
one p186 timing flake, 3/3 in isolation, clean on the leg re-run)
/ web 1314 / e2e 86 (7.4m). LESSON for future refreshes: after
rung waves that re-derive the audit vocabulary, diff the LIVE
constraint word list against the file's final block — a missing
comma is invisible to every count-based gate (census holds,
suite counts hold) and only execution catches it. External
phase: seven knobs re-applied (BUILD_SHA=3622aa4d), all probes
green, browser login + reload-survives re-verified.
P216 mirror refresh EXECUTED (2026-12-15): volumes WIPED by
instruction (P216 added NO rung — v1.2.66 holds, census 42/141
both DBs), builder cache pruned pre-emptively (793.8MB, the
pitfall #23 doctrine applied BEFORE the run), images rebuilt
from HEAD `508d838c` (the P216 wave: backend 3777 → 3791), FULL
canonical run green in-mirror FIRST PASS: backend 3791 (531s) /
web 1314 / e2e 86 (7.7m) — no incidents, no retries needed (the
P215 runner hardening carried the run). External phase: seven
knobs re-applied (fresh health token, BUILD_SHA=508d838c),
CORS/health/rpId/CSP green, browser login + reload-survives
re-verified.
P215 mirror refresh EXECUTED (owner-side, 2026-12-14): volumes
WIPED — four more rungs behind (v1.2.61 → v1.2.66, census holds
42/141) — images rebuilt from HEAD `5ed53f1c` (P206–P215 code +
Django 6.0.11), FULL canonical run green in-mirror: backend
3777 (513s) / web 1314 / e2e 86 (7.9m). The refresh's first
attempts failed intermittently on write paths (register 500,
confirm `internal_error`, one outbox flake) — root-caused LIVE to
the host disk at 100% (builder cache 13.4GB; the DB checkpointer
PANIC'd on a temp write, infra README pitfall #23):
`docker builder prune -f` reclaimed 11.13GB and every transient
vanished (isolated loops 3/3 green). Runner hardened in-step:
the census move-aside now also covers the two named untracked
root files (the gate fails on FILES, not only dirs), the FR mint
retries register/confirm (unhandled-500 = rolled-back txn =
same-identity retry is safe), and a disposable register+confirm
warm-up smoke absorbs the post-recreate window before the e2e
leg. External phase: seven knobs re-applied, reload closure
intact, all probes green.
P204 (the regime-evidence wave, 2026-12-13): schema rung
**v1.2.61 ADD COLUMN ONLY ×5** (`gst.threshold_snapshot`'s
registration_regime + rc_imported_services_value +
ovr_b2c_remote_value + ovr_global_turnover_declared +
regime_alert_level — the P203 forward register's snapshot rows, the
P182 evidence-table pattern extended to the class monitors; the
census HOLDS at 42/141 both DBs) — an existing v1.2.60 volume
applies the §13 idempotent rung block in place, NO wipe. The api+web
images MUST rebuild from HEAD (the record_snapshot regime dispatch +
the two snapshot bodies' additive keys + the quote→invoice
conversion carry serve from the baked `/app` copy; the web form's
supply-class select rides the web image). The rls_smoke's
self-contained verify channel ships in the same release (the
daemon-family discovery candidates + the tail-grep resend doctrine).
Expect the manifest number at run time per §0.1.
P203 (the RC/OVR regime wave, 2026-12-13): schema rung
**v1.2.60 ADD COLUMN ONLY ×2** (`core.organisation.gst_registration_regime`
+ the four-word CHECK, and `invoicing.document.supply_class` + the
five-word CHECK — the ADR-P202 execution contract; the census HOLDS
at 42/141 both DBs) — an existing v1.2.59 volume applies the §13
idempotent rung block in place, NO wipe. The api+web images MUST
rebuild from HEAD (the regime monitors + the serializers/views + the
web registration-class card + the reports banner's regime dispatch —
all serve from the baked `/app` copy). The two declaration policy
keys (`rc_imported_services_forecast`, `ovr_global_turnover_declared`)
and the turnover-status regime dispatch ship in the same release.
Expect the manifest number at run time per §0.1.
P202 (the standing-register wave, 2026-12-13): schema rung
**v1.2.59 ADD COLUMN ONLY** (`core.app_user.mfa_step_up_scope` —
the scope-stamped step-up windows, report 7's R5-I2; the census
HOLDS at 42/141 both DBs) — an existing v1.2.58 volume applies the
§13 idempotent rung block in place, NO wipe. The api+web images
MUST rebuild from HEAD (the step-up scope threading — the
serializer/view/service seams + the web prompt's scope-carrying
POSTs — all serve from the baked `/app` copy). The TOTP cap
enforcement (`DEVICE_LOCK_CAP_WINDOW`) and the hint-cookie Domain
knob (`SESSION_HINT_COOKIE_DOMAIN`, the mirror passthrough
`Z_SANDBOX_SESSION_HINT_DOMAIN` — UNSET keeps today's posture) ship
in the same release. Expect the manifest number at run time
per §0.1.

## P206 addendum (2026-12-14) — the file-seam-integrity wave's own refresh note

The canonical counts moved again (the P206 wave, 2026-12-14): backend
**3594 → 3615** (+21 the file-seam-integrity rows — the IGDS refusal
family, the payment-evidence pair, the period-creation integrity
narrowing, the journal MANUAL-only guard, the UEN NULL normalisation,
the rider pair), web 1312 unchanged, e2e 86 unchanged. **NO schema
rung** — the census HOLDS at 42/141 and the version pins stay
v1.2.61, so the next mirror refresh needs ONLY the image rebuild (NO
volume wipe: every rung column is unchanged — the rung-column probes
the §12 doctrine names would all answer present). The runner's
expect-lines read 3615/1312/86; the badge 5013. The mobile-nav 17/17
standing TailwindCSS v4 verdict was re-proven at the P206 tree in the
foreground e2e (no v4 bug).

## P211 addendum (2026-12-14) — the out-of-band security-notification wave's own refresh note

The canonical counts moved again (the P211 wave, 2026-12-14): backend
**3726 → 3739** (+13 the p211 security-notification modules — the
three notification kinds MFA_DEVICE_LOCKED / MFA_DISABLED /
RECOVERY_CODE_USED riding the P197 outbox seam, the notification
service + the three plain-text templates + the four call sites
[mfa_service's lock/disarm/consume + webauthn_service's twin lock],
the production SMTP knobs + the live AgentMail relay proof through
the owner's own inbox), web holds at **1314**, e2e holds at 86 —
badge **5139**. **Schema rung v1.2.66 — CONSTRAINT-WIDENING ONLY**
(the `core.email_outbox.kind` CHECK gains the three notification
kinds; the census HOLDS at 42/141): a mirror refresh on a HELD
volume needs the rung's idempotent DROP + re-ADD constraint block
applied to both databases (the
`docs/z-dev-sandbox_containers_start_log_6.md` forward note carries
the statement pair); a wipe-and-reseed needs nothing. The runner's
expect-lines read **3739/1314/86** (badge 5139). The mobile-nav
17/17 standing TailwindCSS v4 verdict was re-proven at the P211 tree
in the foreground e2e (no v4 bug).

## P216 addendum (2026-12-14) — the truth-corpus + payment-evidence-bounds wave's own refresh note

The canonical counts moved again (the P216 wave, 2026-12-14): backend
**3777 → 3791** (+10 the p216 truth-corpus + payment-evidence-bounds
gate rows — the six 2026-12-14 round-10 audit reports' four actionable
residuals: the truth-corpus drift family [the AGENTS/PAD headers'
P201-era sentence, the PAD's Total-Passing 4,110/stack/census rows,
the CLAUDE backend+database rows, the README roadmap's unchecked
2FA/MFA row], the three `!r` repr-leak sites moved to the plain
rendering, the IGDS Boxes 18/19/20 whole-dollar presentation tail,
and the payment-date upper bound [the typed `future_dated_payment`
refusal]). A mirror refresh at THIS rung needs NO schema work and NO
venv work — v1.2.66 and Django 6.0.11 both hold; the rebuild simply
bakes the new tree (the runner's expect-lines read **3868/1314/86**,
badge 5191 — the count-bump edit to `run_z_sandbox_tests.sh`'s
expect-lines rides the standing convention). The vitest and e2e
counts are unchanged.

## P215 addendum (2026-12-14) — the host-adaptation env-seam merge wave's own refresh note

The canonical counts moved again (the P215 wave, 2026-12-14): backend
**3764 → 3777** (+13 the p215 host-adaptation env-seam gate — the
Hostinger VPS change request CR-1…CR-4
[`docs/changes_merge_request_with_justifications.md`] merged upstream
as four default-parity env seams: the Playwright `webServer.url`
readiness probe honours `PLAYWRIGHT_BASE_URL`; the testing cache
`LOCATION` honours `TEST_REDIS_URL` [invocation-env-only, the
P62/BE-C1 DB_NAME doctrine — the CR document's `config()` form
measurably resolves an EMPTY `.env` row to `''` instead of the
default]; the development `ALLOWED_HOSTS` honours the env seam in the
base profile's own `Csv()` idiom; the five live-DB DSN test files
honour `TEST_PG_HOST` [9 sites, the literal VPS socket path merged
NOWHERE]). A mirror refresh at THIS rung needs NO schema work, NO
venv work and NO env work — v1.2.66 and Django 6.0.11 both hold, and
the seams default byte-identical, so the mirror's own invocations
(the runner never sets any of the four env names) are UNCHANGED by
construction; the rebuild simply bakes the new tree (the runner's
expect-lines read **3777/1314/86**, badge 5177). The vitest and e2e
counts are unchanged.

## P214 addendum (2026-12-14) — the app-tier doc-truth wave's own refresh note

The canonical counts moved again (the P214 wave, 2026-12-14): backend
**3751 → 3764** (+13 the p214 app-tier doc-truth gate — the standing
stale-live-figure sweep found the drift class P213's gate shut on the
poster + Hostinger families on the app-level operator docs: the
backend README's six stale rows [the Python 3.13+ floor vs the
pyproject's >=3.12, the schema row v1.2.4 vs the header's v1.2.66,
the 130-column NUMERIC claim vs the live census 61, the dead pytest
example path, make migrate presented as a runnable command while
the target is the exit-1 SQL-First guard, the nonexistent
/invoices/ endpoint row vs the real invoicing/documents/ route] +
the TESTING guide's three [ledgersg_test vs the canonical
test_ledgersg_dev, the "migrations are applied" instruction vs the
--no-migrations doctrine, the tail's Test Count 51 vs the manifest]
+ the web STARTUP_GUIDE/README pair [the foreign /home/project and
/opt/venv paths, the dead npm build/serve scripts, the reserved
ENABLE_* flags presented as required, the create-next-app
boilerplate]). A mirror refresh at THIS rung needs NO schema work
and NO venv work — v1.2.66 and Django 6.0.11 both hold; the rebuild
simply bakes the new tree (the runner's expect-lines read
**3764/1314/86**, badge 5164). The vitest and e2e counts are
unchanged (a docs + gate wave — no web code, no production code).

## P213 addendum (2026-12-14) — the unpinned-surface truth wave's own refresh note

The canonical counts moved again (the P213 wave, 2026-12-14): backend
**3742 → 3751** (+9 the p213 unpinned-surface truth gate — the
standing stale-live-figure sweep found the drift class P212's F-A
closed on the docker family on TWO more unpinned surfaces: the
poster's stat-tile family [the RLS-policies tile 129 vs the live
census 141, the domain-objects tile 39 vs 42, the no-JS/sr-only
tests fallback 4,268 vs the manifest badge, the prov line's stale
sprint/schema/manifest-date triple + the top comment's second stale
schema version, the sprint tile + both plan links twelve waves
stale] + the Hostinger skill's live rows [the Django 6.0.10 venv row
+ install comment vs the pyproject's 6.0.11, the end-state figures
3594/1312 + the §11 validated-tree manifest row + the p110
arithmetic vs the manifest]), pinned shut by
`tests/security/test_unpinned_surface_truth_p213.py` — 9 rows
reading the live truth sources [the manifest, the schema header, the
test-DB census, the pyproject pin, the docs/ plan register] — the P84
corpus-truth doctrine extended past the finite pinned set). A
docs + gate wave ONLY: no production code, no schema rung — v1.2.66
holds, the census HOLDS at 42/141 — no web-code change, no
image-layer change (the venv stack holds at Django 6.0.11;
pip-audit + npm audit re-proven 0 vulnerabilities this session). A
mirror refresh needs ONLY the image rebuild (the baked tree picks up
the new gate module). The runner's expect-lines read
**3751/1314/86** (badge 5151).

## P212 addendum (2026-12-14) — the dependency-security wave's own refresh note

The canonical counts moved again (the P212 wave, 2026-12-14): backend
**3739 → 3742** (+3 the p212 dependency-security floor gate — the
seven-CVE pip-audit register's floor row [Django ≥ 6.0.11], the
manifest↔venv coherence row, the floor-constant self-check), web
holds at **1314**, e2e holds at 86 — badge **5142**. The bump itself:
**Django 6.0.10 → 6.0.11** (the patch release fixing the
seven-CVE register — CVE-2026-132092 [the `range`/`in`-lookup SQL
injection row], -132809, -115868, -127929, -119642, -124827,
-125673); the manifest's `django==6.0.11` flows into every image
build automatically (the Dockerfile installs from pyproject — no
image-layer pin exists to re-aim). NO schema rung — v1.2.66 holds,
the census HOLDS at 42/141, a mirror refresh needs ONLY the image
rebuild. pip-audit + npm audit re-proven **0 vulnerabilities** at
the bumped tree. The runner's expect-lines read **3742/1314/86**
(badge 5142).

## P210 addendum (2026-12-14) — the read-posture-unification wave's own refresh note

The canonical counts moved again (the P210 wave, 2026-12-14): backend
**3704 → 3726** (+22 the read-posture-unification rows — the external
API authorization audit's six validated findings: the banking 403
typed-envelope family, the fiscal-year list read spill, the GST
returns read gate, the global-role seed idempotence, the register→
login example annotation, the contact DELETE bodyless-204 verb), web
holds at **1314**, e2e holds at 86 — badge **5126**. **Schema rung
v1.2.64 — DATA-SEED ONLY** (the §14a system-roles seed becomes the
five guarded `WHERE NOT EXISTS` INSERTs; the census HOLDS at
42/141): a mirror refresh needs ONLY the image rebuild — NO rung
application on held volumes (the guards live in the schema FILE; a
fresh initdb carries them by construction; an existing volume's role
rows are untouched — the guard prevents the seed RE-RUN class, never
performs surgery on existing data). The runner's expect-lines read
3726/1314/86; the badge 5126. The mobile-nav 17/17 standing
TailwindCSS v4 verdict was re-proven at the P210 tree in the
foreground e2e (no v4 bug).

## P209 addendum (2026-12-14) — the envelope-unification wave's own refresh note

The canonical counts moved again (the P209 wave, 2026-12-14): backend
**3676 → 3704** (+28 the envelope-unification rows — the JSON
404/500 fallback handlers for `/api/`, the DRF-native
error-envelope unification with the in-step corpus sweep, the
`mfa_unlock_totp_device` operator unlock, the dashboard threshold
rename), web **1312 → 1314** (+2 the unified-envelope contract rows),
e2e 86 — badge **5104**. **Schema rung v1.2.63 — FUNCTION rider +
CONSTRAINT rider** (the `audit.append_event` auth-shape action
vocabulary gains `MFA_DEVICE_OPERATOR_UNLOCK`; the
`chk_event_log_action` CHECK re-derives with the word): the census
HOLDS at 42/141, BUT the mirror refresh must apply the TWO idempotent
rung blocks from the schema file on BOTH databases after the image
rebuild (the full `CREATE OR REPLACE FUNCTION audit.append_event` +
the drop-and-re-add ALTER pair; a fresh initdb carries the rung by
construction; an EXISTING v1.2.62 volume needs the two-block
application, never a wipe — the rung is data-inert for existing
rows). The runner's expect-lines read 3704/1314/86; the badge 5104.
The mobile-nav 17/17 standing TailwindCSS v4 verdict was re-proven
at the P209 tree in the foreground e2e (no v4 bug).

## P208 addendum (2026-12-14) — the filing-seam four-eyes wave's own refresh note

The canonical counts moved again (the P208 wave, 2026-12-14): backend
**3647 → 3676** (+29), web 1312, e2e 86 — badge **5074**. NO schema
rung this wave (the census HOLDS at 42/141, the pins stay v1.2.62):
a mirror refresh needs ONLY the image rebuild (the wave's four legs
are application-level — the four-eyes policy toggle, the
control-account guard, the frequency-transition control, the
Box-13 variance gate/BCRS guard); NO volume wipe, NO function
application. The expect-lines inside `run_z_sandbox_tests.sh`
already carry the new counts.

## P207 addendum (2026-12-14) — the MFA-policy-resolver wave's own refresh note

The canonical counts moved again (the P207 wave, 2026-12-14): backend
**3615 → 3647** (+32 the MFA-policy-resolver rows — the resolver rung's
app-role rows, the IGDS onboarding write surface, the registration-date
bound, the guide doc-test), web 1312 unchanged, e2e 86 unchanged.
**Schema rung v1.2.62 — FUNCTION ONLY** (`core.resolve_enforced_mfa_
bindings`, the SECURITY DEFINER resolver): the census HOLDS at 42/141,
BUT the mirror refresh must apply the function — the idempotent
`CREATE OR REPLACE` from the schema file on BOTH databases after the
image rebuild (a fresh initdb carries it by construction; an EXISTING
v1.2.61 volume needs the one function application, never a wipe —
the rung is data-inert). The runner's expect-lines read 3647/1312/86;
the badge 5045. The mobile-nav 17/17 standing TailwindCSS v4 verdict
was re-proven at the P207 tree in the foreground e2e (no v4 bug).


## P223 addendum (2026-12-15, session 451) — the audit-writer truth pair rides the initdb chain

The backend `docker-initdb/02-test-db.sh` (mounted by this mirror's compose
at initdb step 02) now verifies the TWO writer truths at FIRST BOOT, not
just the count pair: (a) the merged-audit-vocabulary census (the P221/P222
missing-comma class — 0 merged words on both databases) and (b) the
`audit.append_event` organisation-branch existence check (the LSG8-M09
drift — a bogus `core.organisation` UUID must RAISE at the writer; a
volume still carrying the P221 bare assignment aborts the initdb chain).
The steady-state twin lives in `apps/backend/tests/check_docker_health.py`
(two new probes, both validated against the live v1.2.67 stack). The
expect-lines after the P223 code wave read **3868/1314/86** (badge 5268)
— the mirror's next refresh validates them.

## P336 addendum (2026-12-31) — the gate set aligned with the native sandbox

Remediation wave P336 item F6 (the z-sandbox family). The runner
`docker/run_z_sandbox_tests.sh` now executes the same gate set the
native development sandbox runs — backend pytest, web vitest,
`tsc --noEmit`, `npm run lint`, the Playwright `mobile-nav` project
live (17 rows, zero skips enforced), then the e2e:full runner
(`--no-e2e` skips it; `--no-mobile-nav` skips the browser-leg gate;
both together recreate no container). The browser leg the e2e leg
always needed (§7a) is now an idempotent step the mobile-nav gate
shares. The restore at the end of a run brings the web container back
to the `NEXT_PUBLIC_API_URL` it carried before the run — on the tunnel
host that is the public API origin — and runs on Ctrl-C too.

Documentation reconciled in the same pass: the compose header and its
"external domain" guidance (the `Z_SANDBOX_*` knobs are HOST variables —
an override written inside the `x-dev-env` anchor never reached
interpolation), `POSTGRES_TEST_DB` named in the compose, the README's
backend snippet (the unprivileged leg; git is baked into the image),
`env_settings_explained.md`'s complete variable reference (sections A–F),
and this skill's §0 revision note, §5, §6, §7, §11 and appendix.

Validation of this revision on the authoring host was STATIC for the
Docker side (PyYAML parse of the compose, the 18/18 `${VAR}` cross-check
against `env_settings_explained.md`, `bash -n` on the runner, and a
stubbed-`docker` control-flow run of every gate/flag/failure path).
The native reference sandbox answered the same gates green: vitest
1565 passed (195 files), tsc 0 errors, eslint 0 problems, `mobile-nav`
17 passed. A Docker host re-validates the in-container legs with one
`bash docker/run_z_sandbox_tests.sh`. The manifest pins in §0.1 stay at
the P336 wave (re-pinned).

## P341 addendum (2027-01-01, session 687)

- The seed step (`stack_seed` → `bootstrap_demo_substrate_session40.sh`) no longer needs a fresh registration
  email on a re-run: a verified demo identity is detected by a successful login and the token ceremony is
  skipped. Only a brand-new identity reads the verification token from `E2E_BACKEND_LOG`.
- The e2e suite now selects the run's organisation from the token's `default_org_id` (`pickDemoOrg`), never
  `organisations.results[0]` — on a long-lived database the first row can be a deactivated synthetic org.
- Two filing specs (`f5-statutory-notes`, the P150 payment-evidence row) need an ENDED period; on a book
  seeded in its first year they skip with an explicit reason — three skips is the honest January figure.

## P342 addendum (2027-01-01, session 689)

- The in-container reset is a venv-python command: `docker exec ledgersg_api python scripts/reset_substrate.py
  --full` (the image's python carries Django; on a host sandbox use `apps/backend/.venv/bin/python`).
- The compactor collects GST returns now — a long-lived demo book no longer accumulates quiet-month COMPUTED rows
  that make the next e2e run's `POST /gst/returns/` answer the calm no-op.

## P343 addendum (2027-01-01, session 691)

- The compactor's stray-return deletion handles FILED residue end-to-end (retained assets, settlement evidence,
  the statutory guard) — a long-lived demo book with filed returns and recorded payments resets cleanly.

## P344 addendum (2027-01-01, session 693)

- The in-container browser probe: `LEDGERSG_WEB_BASE=http://localhost:3000 LEDGERSG_API_HOST=<the api host>
  E2E_DEMO_EMAIL=… E2E_DEMO_PASSWORD=… node apps/web/audit-browser-probe.mjs` — 8/8 on a healthy stack; the
  four `auth/me/` 401s in its capture are the expected pre-login/post-logout session probes, not failures.

## P345 addendum (2027-01-01, session 695)

- The vitest leg inside the container: `npx vitest run` from `/app` — the current major has retired the
  `--reporter=basic` flag; the default reporter is the correct invocation (195 files / 1565 rows, ~5 minutes).
