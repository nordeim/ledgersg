# Session 483 — P236-verified: the fourth status-confirmation wave, zero-drift (2026-12-17)

## The task (the owner's continuation chain, re-issued against the thrice-verified P236 tree)

The workspace refreshed via `git pull` — the remote had moved one
commit past `d4cbb5ad` (the session-481 wave's own push): `ce2a477e`,
the owner-side commit of the previous continuation's narrative
(`docs/session_482.md`). The review set then read in full and
validated against the codebase: `AGENTS.md`, `CLAUDE.md`, `README.md`,
`Project_Architecture_Document.md`, `ledgersg_SKILL.md`,
`docs/session_477.md` through `docs/session_482.md`, the P235/P236
remediation plans
(`docs/REMEDIATION_PLAN_2026-12-17_P235.md`,
`docs/REMEDIATION_PLAN_2026-12-17_P236.md`), `CHANGELOG.md` (head at
3.99.69), and `worklog.md` (Session 481 at the top). Every
documented status row confirmed: the README badge 5544 (backend 4142
· web 1316 · e2e 86) + the standing-gate line, the AGENTS 3.99.69
header, the CLAUDE 2.156.0 header + the Database v1.2.77 row, the
PAD 3.99.69 header + the 5,544 Test Coverage row, the census 42/141
rows, the schema v1.2.77 rows, the orchestrator v2.16.0 rows — and
`scripts/status_manifest.json` pins the corpus truth (backend 4142,
web_unit 1316, e2e 86, badge_total 5544, wave P236).

## The environment (inherited alive — no rebuild needed)

The full stack survived the session recycle: PG 17 rootless serving
both live DBs, Redis answering on :6379, the :8000 Django backend
healthy, the :3000 Next.js dev pair serving, AND the :8001
`ledgersg_app` RLS server from the previous session still running
(health 200, its stdout at `/home/z/my-project/logs/rls_server.log`)
— the same inherited posture as session 481.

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

**pytest 4142/4142** (514s; zero failures, zero errors, zero skips)
· **vitest 1316/1316** (161 files) · **tsc 0 · eslint 0** · **ruff
×3 0** (the bare gate, the mechanical selector, the scripts tree) ·
**mypy product 0/0 + the tests ratchet 3432/3432** (both via
`scripts/mypy_ratchet.py` under the backend venv) · **rls_smoke
17/17** as ledgersg_app on :8001 (the inherited server, the smoke's
verify-email leg reading that server's own log) · **e2e:full 86/86**
(6.5m) — the mobile-nav family's live proof rides inside (the family
is backend-gated; the standalone run without the runner's per-run
minted credentials fails at `creds.ts:28` by design; the
authoritative proof is the full runner) — the **31st consecutive
live proof, NO TailwindCSS v4 bug** · the `.env.example` sweep
**SWEEP OK** (backend 43 config() reads / 44 template keys / missing
0; web 1/2/0 — zero drift) · the Docker health **self-test PASS**
(the five-service sweep, both-databases probes, the app-role
posture, the env-driven pair, the build-provenance parse, and the
v1.2.77 rung probes all behave).

## The deliverable surface (every chain item present and aligned)

- `apps/web/vitest.config.ts` + `playwright.config.ts` (the runs
  above rode them);
- the Docker backend family — `docker-compose.yml`,
  `docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`
  (banner + header at v2.16.0), `check_docker_health.py`;
- the `docker/` z-sandbox family — the complete six-file set plus
  the supporting Dockerfiles, entrypoint, initdb, loopback
  forwarder, and the Cloudflare tunnel guide;
- the screenshots — `docs/screenshots/` (1,915 files, the P236 set
  2824-2834 all present);
- `docs/DEPLOYMENT.md` (the fresh-host §1-§15 guide);
  `API_CLI_Usage_Guide.md` (3.99.41, the P236 changes recorded);
  `docs/ledgersg_poster.html` (5,544 ×4, aligned);
  `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`;
- the `.env.example` trio (root + backend + web) — the sweep's
  zero-drift pair.

## Zero drift — no code changes this wave

The drift hunt (stale `v1.2.76` / `2.15.0` / `4117` / `1314` pins
outside era-stamped history blocks) came back clean: the only
`2.15.0` in the orchestrator sits inside the version-history comment
ladder ("2.15.0 was P230 — the mount-truth landing"), the designed
era-stamp convention. The P236 source fixes re-confirmed at source:
B1 (`apps/reporting/views.py`'s base-column aggregate family + `apps/
coa/services.py`'s `SUM(l.base_debit)/SUM(l.base_credit)`), B3 (the
statutory family declared on the gst serializers), B4 (the cold-form
`mfa_locked` branch, `login/page.tsx:147`), B8 (the conditional
`build_sha` shape, `config/urls.py:80-83`). The tree is clean — no
code changes, no CHANGELOG bump (the 3.99.x family, the corpus
counts 4142/1316/5544, and the schema version v1.2.77 are all
untouched).

## The standing register after this wave

Unchanged: M04-M07 + W11 (the statutory big-ticket rows) remain
REGISTERED for future waves; the dev/demo-posture family stays
IGNORED per the owner's standing instruction (the z_sandbox tunnel
mirror is the intentional dev/demo environment).

## The delivery

`worklog.md` (Session 483 prepended) + this log; the commit on
**main**; the push via the SSH wrapper
(`docs/ssh_git_wrapper_v3.py`, the `docs/
how-to-git-push-using-ssh-wrapper_SKILL.md` runbook — the paramiko
shim on PATH, operator key deployed outside the repo, dry-run then
push, remote verified, key shredded after use). No new branch, as
instructed.
