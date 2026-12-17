# Session 487 — P236-verified: the sixth status-confirmation wave, zero-drift (2026-12-17)

## The task (the owner's continuation chain, re-issued against the five-times-verified P236 tree)

The workspace refreshed via `git pull` — the remote had moved one
commit past `1ee3f0dad` (the session-485 wave's own push): `65ce25db`,
the owner-side commit of the previous continuation's narrative
(`docs/session_486.md`, the owner-side record of the session-485
wave). The review set then read in full and validated against the
codebase: `AGENTS.md`, `CLAUDE.md`, `README.md`,
`Project_Architecture_Document.md`, `ledgersg_SKILL.md`,
`docs/session_484.md` through `docs/session_486.md`, the P235/P236
remediation plans
(`docs/REMEDIATION_PLAN_2026-12-17_P235.md`,
`docs/REMEDIATION_PLAN_2026-12-17_P236.md`), `CHANGELOG.md` (head at
3.99.69), and `worklog.md` (Session 485 at the top). Every
documented status row confirmed: the README badge 5544 (backend 4142
· web 1316 · e2e 86), the AGENTS 3.99.69 header, the CLAUDE 2.156.0
header, the PAD 5,544 coverage row, the census 42/141 rows, the
schema v1.2.77 rows, the orchestrator v2.16.0 rows — and
`scripts/status_manifest.json` pins the corpus truth (backend 4142,
web_unit 1316, e2e 86, badge_total 5544, wave P236).

## The environment (inherited alive — no rebuild needed)

The full stack again survived without intervention: PG 17 rootless
accepting on 5432, Redis on :6379, the `:8000` Django backend
(`/health/` 200), the `:3000` Next.js web pair, and the `:8001`
`ledgersg_app` RLS server (`/health/` 200, its stdout at
`/home/z/my-project/logs/rls_server.log`) — the same inherited
posture as the previous three waves.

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

**pytest 4142/4142** (560s; zero failures, zero errors, zero skips)
· **vitest 1316/1316** (161 files, exit 0 clean) · **tsc 0 · eslint
0** · **ruff ×3 0** (the three canonical scoped gates, each with its
true exit code read: the backend tree under its own
`pyproject.toml`, the `apps/` gate, the `scripts/` register gate) ·
**mypy product 0/0 + the tests ratchet 3432/3432** (both via
`scripts/mypy_ratchet.py` under the backend venv) · **rls_smoke
17/17** as ledgersg_app on :8001 (the inherited server,
`--backend-log` pointed at that server's own log, the P198 lesson)
· **e2e:full 86/86** (6.7m, foreground — the known background-death
shape respected) — the mobile-nav family's live proof rides inside
(the family is backend-gated; the standalone run without the runner's
per-run minted credentials fails at `creds.ts:28` by design; the
authoritative proof is the full runner) — the **33rd consecutive
live proof, NO TailwindCSS v4 bug** · the `.env.example` sweep
**SWEEP OK** (backend 43 config() reads / 44 template keys / missing
0; web 1/2/0 — zero drift) · the Docker health **self-test PASS**
(the five-service sweep, both-databases probes, the app-role posture,
the env-driven pair, the build-provenance parse, and the v1.2.77 rung
probes all behave).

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
- `docs/DEPLOYMENT.md` (the fresh-host §1-§15 guide);
  `API_CLI_Usage_Guide.md` (3.99.41, the P236 changes recorded);
  `docs/ledgersg_poster.html` (5,544 aligned); the sandbox SKILL
  (`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`);
- the `.env.example` trio (root + backend + web) — the sweep's
  zero-drift pair.

## Zero drift — no code changes this wave

The drift hunt on the live surfaces (stale `v1.2.76` / `4117` pins
in the current-truth files — README's header rows, the core docs,
the manifest, the test configs) came back clean: the only hits are
README:127 and README:130, the P235 sprint's era-stamped history
block (the same designed convention confirmed by the previous three
waves). The P236 source fixes re-confirmed at source in the previous
wave and unchanged by the pull (B1 the base-column aggregate family
in `apps/reporting/views.py` + `apps/coa/services.py`; B3 the
statutory family declared on the gst serializers; B4 the cold-form
`mfa_locked` branch at `login/page.tsx:147`; B8 the conditional
`build_sha` shape at `config/urls.py:80-83`). The tree is clean — no
code changes, no CHANGELOG bump (the 3.99.x family, the corpus
counts 4142/1316/5544, and the schema version v1.2.77 are all
untouched).

## The standing register after this wave

Unchanged: M04-M07 + W11 (the statutory big-ticket rows) remain
REGISTERED for future waves; the dev/demo-posture family stays
IGNORED per the owner's standing instruction (the z_sandbox tunnel
mirror is the intentional dev/demo environment).

## The delivery

`worklog.md` (Session 487 prepended) + this log; the commit on
**main**; the push via the SSH wrapper
(`docs/ssh_git_wrapper_v3.py`, the
`docs/how-to-git-push-using-ssh-wrapper_SKILL.md` runbook — the
paramiko shim on PATH, operator key deployed outside the repo,
dry-run then push, remote verified, key shredded after use). No new
branch, as instructed.
