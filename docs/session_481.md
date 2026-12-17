# Session 481 — P236-verified: the third status-confirmation wave, zero-drift (2026-12-17)

## The task (the owner's continuation chain, re-issued against the twice-verified P236 tree)

The workspace refreshed via `git pull` — the remote had moved one
commit past `4160edc7` (the session-479 banner-straggler wave's own
push): `4c4373f9`, the previous continuation's session log
(`docs/session_480.md`, the owner-side commit of that session's
narrative). The review set then read in full and validated against
the codebase: `AGENTS.md`, `CLAUDE.md`, `README.md`,
`Project_Architecture_Document.md`, `ledgersg_SKILL.md`,
`docs/session_477.md`, `docs/session_478.md`, `docs/session_479.md`,
`docs/session_480.md`, the P235/P236 remediation plans
(`docs/REMEDIATION_PLAN_2026-12-17_P235.md`,
`docs/REMEDIATION_PLAN_2026-12-17_P236.md`), `CHANGELOG.md` (head at
3.99.69), and `worklog.md` (Session 479 / P236-verified at the top).
Every documented status row confirmed: the README badge 5544, the
AGENTS 3.99.69 header + the standing-gate line, the CLAUDE 2.156.0
header + the Database v1.2.77 row, the PAD 5,544 Test Coverage row,
the census 42/141 rows, the schema v1.2.77 rows, the README/AGENTS/
CLAUDE orchestrator rows at v2.16.0 — and `scripts/
status_manifest.json` pins the corpus truth (backend 4142, web_unit
1316, e2e 86, badge_total 5544, wave P236, session_log session_477).

## The environment (inherited alive — no rebuild needed)

The full stack survived the session recycle: PG 17 rootless
(`~/my-project/pg/data`) serving both live DBs, Redis answering on
:6379, the :8000 Django backend healthy (`{"status": "healthy",
"database": "connected"}` — the public body carries no `build_sha`,
the honest unset-env shape), the :3000 Next.js dev pair serving
(`/login` → 308 `/login/`, `/` → 307 `/dashboard/`), AND a
pre-existing `:8001` `ledgersg_app` server from the previous
session (PID 32295, its stdout at `/home/z/my-project/logs/
rls_server.log`) — the RLS-smoke server, still in the production-role
posture (verified: `current_user=ledgersg_app, rolsuper=f`).

## The live-DB validation (both databases, the canonical probes)

The repo's own probe SQL (`check_docker_health.py`'s P236 rung
probes + the statutory-REVOKE census, plus the canonical live
domain-objects census), run directly against the bare-metal pair:

- **census HOLDS 42/141** on `ledgersg_dev` AND `test_ledgersg_dev`;
- **the three v1.2.77 trigger-body probes** GREEN on both — the
  per-line base-vs-transaction arm (`round(debit * exchange_rate,
  4)`), the period-window trigger (`fiscal period runs`), the
  posting-txid INSERT force (`txid_current()`);
- **the statutory REVOKEs** hold on both (PUBLIC grants on
  statutory/journal = 0).

This session's one false alarm, resolved at the canonical query: my
first census probe used the docker-initdb pair's plain
`information_schema.tables` count and read 56 (dev) / 44 (test) —
the bare-metal pair carries the Django framework tables `migrate`
lands in `core` (`django_*`, `auth_*`, `token_blacklist_*`), which
the container pair never loads. The canonical live census
(`test_mfa_step_up_p137.py`, the exclusion-armed query) reads 42 on
both — the same class of lesson as the previous session's P230
probe false alarm (the bare-metal dev DB's designed broader-grants
posture): the docker-stack contract and the bare-metal contract
differ by design, and each is probed by its own canonical query.

## The matrix (every standing gate re-run on the pulled tree)

**pytest 4142/4142** (524s; zero failures, zero errors, zero skips)
· **vitest 1316/1316** (161 files) · **tsc 0 · eslint 0** · **ruff
×3 0** (the bare gate, the mechanical selector, the scripts tree) ·
**mypy product 0/0 + the tests ratchet 3432/3432** (both via
`scripts/mypy_ratchet.py` under the backend venv — the ratchet
resolves mypy through `sys.executable`, so the invocation must ride
the venv python) · **rls_smoke 17/17** as ledgersg_app on :8001
(the pre-existing session-479 server; the smoke's verify-email leg
read that server's own log at `/home/z/my-project/logs/
rls_server.log` — a duplicate `:8001` attempt this session died on
port-in-use, the expected shape when the inherited server holds the
port) · **e2e:full 86/86 — TWICE, consecutive** (6.5m each; the
second run the mobile-nav confirmation pass) — the mobile-nav
family's live proof rides inside both runs: the family is
backend-gated, the bare run skips all 7 mobile-nav.spec rows, and a
standalone live run without the runner's per-run minted credentials
fails at `creds.ts:28` by design; the authoritative proof is the
full runner, where all 86 pass — the **29th AND 30th consecutive
live proofs, NO TailwindCSS v4 bug** · the `.env.example` sweep
**SWEEP OK** (backend 43 config() reads / 44 template keys / missing
0; web 1/2/0 — zero drift) · the Docker health **self-test PASS**
(the five-service sweep, both-databases probes, the app-role
posture, the env-driven pair, the build-provenance parse, and the
v1.2.77 rung probes all behave).

## The deliverable surface (every chain item present and aligned)

- `apps/web/vitest.config.ts` + `playwright.config.ts` in place
  (the vitest 1316/161-file and e2e 86/86 runs above rode them);
- the Docker backend family — `apps/backend/docker-compose.yml`,
  `apps/backend/docker-initdb/02-test-db.sh`,
  `apps/backend/backend_api_service_docker.sh` (banner + header at
  v2.16.0, the session-479 fix confirmed at source),
  `apps/backend/tests/check_docker_health.py` (self-test PASS);
- the `docker/` z-sandbox family — the complete set
  (`docker-compose-z-dev-sandbox.yml`, `README.md`,
  `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`,
  `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`,
  + the Dockerfiles, entrypoint, initdb, loopback forwarder, and
  the Cloudflare tunnel guide);
- the screenshots — `docs/screenshots/` (1915 files, the P236 set
  2824-2834: login, dashboard, invoices, ledger, settings, banking,
  reports, trial balance, balance sheet, + the mobile-nav pair);
- `docs/DEPLOYMENT.md` — the fresh-host step-by-step guide (6,125
  lines, §1-§15, from `git clone` through verification);
- `API_CLI_Usage_Guide.md` — 3.99.41, the P236 consumer-visible
  changes recorded (the tax-code PATCH strictness, the reporting
  base-currency basis, the health build_sha shape);
- `docs/ledgersg_poster.html` — aligned (5,544 ×4 + 5544 ×2, the
  v1.2.77 mentions ×3);
- `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` —
  present (2,331 lines, the validated rebuild path);
- `.env.example` (root + backend + web) — the sweep's zero-drift
  pair.

## Zero drift — no code changes this wave

The one candidate find (README:130's `4117 ×2 · 1314/1314 · badge
5517 · v1.2.76`) resolved as the P235 sprint's era-stamped history
block — the `#### 🎉 P235 Sprint` section records the P235-era
numbers by design, the same convention as every era-stamped row.
The manifest pins hold, no stragglers surfaced, and the tree is
clean — no code changes, no CHANGELOG bump (the 3.99.x family, the
corpus counts, and the schema version are all untouched).

## The standing register after this wave

Unchanged: M04-M07 + W11 (the statutory big-ticket rows) remain
REGISTERED for future waves; the dev/demo-posture family stays
IGNORED per the owner's standing instruction (the z_sandbox tunnel
mirror is the intentional dev/demo environment). The P236 source
fixes re-confirmed at source this session: B1 (the reporting
aggregates on the base columns — `apps/reporting/views.py`'s
`F("base_credit") - F("base_debit")` family + `apps/coa/services.py`'s
`SUM(l.base_debit)/SUM(l.base_credit)`), B3 (the statutory family
declared on the gst serializers), B4 (the cold-form `mfa_locked`
branch free of the `mfaStep` gate, `login/page.tsx:147`), B8 (the
`build_sha` conditional shape, `config/urls.py:80-83`).

## The delivery

`worklog.md` (Session 481 prepended) + this log; the commit on
**main**; the push via the SSH wrapper
(`docs/ssh_git_wrapper_v3.py`, the `docs/
how-to-git-push-using-ssh-wrapper_SKILL.md` runbook — operator key
deployed outside the repo, dry-run then push, remote verified,
key shredded after use). No new branch, as instructed.
