# Session 485 — P236-verified: the fifth status-confirmation wave, zero-drift (2026-12-17)

## The task (the owner's continuation chain, re-issued against the four-times-verified P236 tree)

The workspace refreshed via `git pull` — the remote had moved one
commit past `f9431eed` (the session-483 wave's own push): `8e406ca9`,
the owner-side commit of the previous continuation's narrative
(`docs/session_484.md`). The review set then read in full and
validated against the codebase: `AGENTS.md`, `CLAUDE.md`, `README.md`,
`Project_Architecture_Document.md`, `ledgersg_SKILL.md`,
`docs/session_482.md` through `docs/session_484.md`, the P235/P236
remediation plans
(`docs/REMEDIATION_PLAN_2026-12-17_P235.md`,
`docs/REMEDIATION_PLAN_2026-12-17_P236.md`), `CHANGELOG.md` (head at
3.99.69), and `worklog.md` (Session 483 at the top). Every documented
status row confirmed: the README badge 5544 (backend 4142 · web 1316
· e2e 86), the AGENTS 3.99.69 header, the CLAUDE 2.156.0 header, the
PAD 5,544 coverage row, the census 42/141 rows, the schema v1.2.77
rows, the orchestrator v2.16.0 rows — and
`scripts/status_manifest.json` pins the corpus truth (backend 4142,
web_unit 1316, e2e 86, badge_total 5544, wave P236).

## The mid-wave interruption (the sandbox shell channel, recovered)

The wave opened as usual — pull, review, the first environment probes
— and then the sandbox shell execution channel stopped responding
entirely (nine consecutive tool failures, including trivial one-word
commands). The wave paused at that point per the operating protocol;
the owner restarted the session and re-issued the chain. On resume,
the workspace was byte-identical (HEAD `8e406ca9`, clean tree) and
**every one of the five services had survived the recycle**: PG 17
rootless (PID 1648, port 5432 — `pg_isready` accepting), Redis
(:6379, PID 6702), the `:8000` Django backend (PID 24449, `/health/`
200), the `:3000` Next.js web pair (PID 10816), and the `:8001`
`ledgersg_app` RLS server from the earlier sessions still running
(PID 32295, `/health/` 200, its stdout at
`/home/z/my-project/logs/rls_server.log`). No rebuild was needed;
the wave resumed exactly where it stopped.

## The live-DB validation (both databases, the canonical probes)

The session-481 probe script (the repo's own `check_docker_health.py`
P236 rung probe SQL + the statutory-REVOKE census + the canonical
p137 exclusion-armed live census), re-run verbatim against the
bare-metal pair:

- **census HOLDS 42/141** on `ledgersg_dev` AND `test_ledgersg_dev`;
- **the three v1.2.77 trigger-body probes** GREEN on both — the
  per-line base-vs-transaction arm (`round(debit * exchange_rate,
  4)`), the period-window trigger (`fiscal period runs`), the
  posting-txid INSERT force (`txid_current()`);
- **the statutory REVOKEs** hold on both (PUBLIC grants on
  statutory/journal = 0).

## The matrix (every standing gate re-run on the pulled tree)

**pytest 4142/4142** (564s; zero failures, zero errors, zero skips)
· **vitest 1316/1316** (161 files — run TWICE, both green; the first
run's single teardown-race "error" note did not reproduce on the
immediate re-run, exit 0 both times) · **tsc 0 · eslint 0** · **ruff
×3 0** (the backend tree gate, the `apps/` gate, the `scripts/`
register gate — all three via the backend venv's ruff) · **mypy
product 0/0 + the tests ratchet 3432/3432** (both via
`scripts/mypy_ratchet.py` under the backend venv) · **rls_smoke
17/17** as ledgersg_app on :8001 (the inherited server,
`--backend-log` pointed at that server's own log, the P198 lesson) ·
**e2e:full 86/86** (6.4m, foreground — the known background-death
shape respected) — the mobile-nav family's live proof rides inside
(the family is backend-gated; the standalone run without the runner's
per-run minted credentials fails at `creds.ts:28` by design; the
authoritative proof is the full runner) — the **32nd consecutive
live proof, NO TailwindCSS v4 bug** · the `.env.example` sweep
**SWEEP OK** (backend 43 config() reads / 44 template keys / missing
0; web 1/2/0 — zero drift) · the Docker health **self-test PASS**
(the five-service sweep, both-databases probes, the app-role posture,
the env-driven pair, the build-provenance parse, and the v1.2.77 rung
probes all behave).

**This wave's one false alarm, resolved at the canonical invocation:**
a bare `ruff check .` from the repo root (a non-canonical probe of my
own making) reported 551 findings — every one of them inside
`skills/`, the tree the owner's standing instruction excludes from
code checking, plus six in the `docs/` archive scripts. The canonical
×3 (the backend tree under its own `pyproject.toml`, the `apps/` gate,
the `scripts/` register gate the root `pyproject.toml` was built to
govern) is clean — the same lesson class as the session-481 census
port finding: each gate has one canonical query, and the bare
wholesale form answers a different (here, out-of-scope) question.

## The deliverable surface (every chain item present and aligned)

- `apps/web/vitest.config.ts` + `playwright.config.ts` (the runs
  above rode them);
- the Docker backend family — `docker-compose.yml`,
  `docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`
  (banner + header at v2.16.0), `check_docker_health.py`;
- the `docker/` z-sandbox family — the complete set
  (`docker-compose-z-dev-sandbox.yml`, `README.md`,
  `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`,
  `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`,
  the Cloudflare tunnel guide) plus the supporting config;
- the screenshots — `docs/screenshots/` (1,915 files, the P236 set
  2824-2834 all present);
- `docs/DEPLOYMENT.md` (the fresh-host §1-§15 guide, 6,125 lines);
  `API_CLI_Usage_Guide.md` (3.99.41, the P236 changes recorded);
  `docs/ledgersg_poster.html` (5,544 ×4 + v1.2.77 ×3, aligned);
  `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`;
- the `.env.example` trio (root + backend + web) — the sweep's
  zero-drift pair.

## Zero drift — no code changes this wave

The drift hunt (stale `v1.2.76` / `2.15.0` / `4117` / `1314` pins
outside era-stamped history blocks) came back clean: every hit sits
where the era-stamp convention puts it — the orchestrator's
version-history comment ladder ("2.15.0 was P230 — the mount-truth
landing"), the P235-era gate row at README:130, the audit reports'
own against-the-old-tree findings, the bump scripts' narratives, and
the P235/P236 in-step test comments. The P236 source fixes
re-confirmed at source: B1 (`apps/reporting/views.py`'s base-column
aggregate family + `apps/coa/services.py`'s
`SUM(l.base_debit)/SUM(l.base_credit)`), B3 (the statutory family
declared on the gst serializers), B4 (the cold-form `mfa_locked`
branch, `login/page.tsx:147`), B8 (the conditional `build_sha`
shape, `config/urls.py:80-83`). The tree is clean — no code changes,
no CHANGELOG bump (the 3.99.x family, the corpus counts
4142/1316/5544, and the schema version v1.2.77 are all untouched).

## The standing register after this wave

Unchanged: M04-M07 + W11 (the statutory big-ticket rows) remain
REGISTERED for future waves; the dev/demo-posture family stays
IGNORED per the owner's standing instruction (the z_sandbox tunnel
mirror is the intentional dev/demo environment).

## The delivery

`worklog.md` (Session 485 prepended) + this log; the commit on
**main**; the push via the SSH wrapper
(`docs/ssh_git_wrapper_v3.py`, the
`docs/how-to-git-push-using-ssh-wrapper_SKILL.md` runbook — the
paramiko shim on PATH, operator key deployed outside the repo,
dry-run then push, remote verified, key shredded after use). No new
branch, as instructed.
