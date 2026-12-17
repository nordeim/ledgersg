# Session 479 — P236-verified: the status-confirmation and banner-straggler wave (2026-12-17)

## The task (the owner's continuation chain, re-issued against the completed P236 tree)

The workspace refreshed via `git pull` — the remote had moved one
commit past `45bea035` (the P236 wave's own push): `9661725d`, the
previous continuation's session log (`docs/session_478.md`). The
review set then read in full and validated against the codebase:
`AGENTS.md`, `CLAUDE.md`, `README.md`,
`Project_Architecture_Document.md`, `ledgersg_SKILL.md`,
`docs/session_477.md`, `docs/session_478.md`, the P235/P236
remediation plans, `CHANGELOG.md` (head at 3.99.69, the restored
3.99.67 ladder verified), and `worklog.md` (Session 477 / P236 at
the top). Every documented status row re-aimed and confirmed: the
README badge 5544 + the standing-gate line, the AGENTS 3.99.69
header, the CLAUDE 2.156.0 header, the PAD 5,544 Test Coverage row,
the census 42/141 rows, the schema v1.2.77 rows, the README/AGENTS/
CLAUDE orchestrator rows at v2.16.0.

## The environment (inherited alive — no rebuild needed)

The full stack survived the session recycle: PG 17 rootless serving
both live DBs, Redis answering, the :8000 Django backend and the
:3000 Next.js dev pair healthy. The live-DB validation, both
databases probed directly (the p186 canonical census query + the
check_docker_health.py P236 probe SQL):

- **census HOLDS 42/141** on `ledgersg_dev` AND `test_ledgersg_dev`;
- **the four v1.2.77 trigger-body probes** GREEN on both — the
  per-line base-vs-transaction arm (`round(debit * exchange_rate, 4)`),
  the per-(entry,currency) transaction arm (`GROUP BY entry_id,
  currency`), the period-window trigger (`fiscal period runs`), the
  posting-txid INSERT force (`txid_current()`);
- **the statutory REVOKEs** hold on both (`audit.event_log`
  UPDATE/DELETE, `gst.return` DELETE, `journal.entry` DELETE all
  false for ledgersg_app). The dev DB's broader app-role grants are
  the SKILL's designed bare-metal posture (the blanket §15 grant +
  the P199 re-REVOKEs) — NOT a drift; the P230 ten-revoked census is
  the contained-stack contract, probed by check_docker_health.py
  against its own databases;
- the health endpoint healthy; `build_sha` omitted in the public
  body (the honest unset-env shape — `urls.py:80-83` renders the
  field only when `LEDGERSG_BUILD_SHA` is set; the P236 B8 fix
  governs the SET case's length, 8 public / 40 detail-gated).

## The matrix (every standing gate re-run on the pulled tree)

**pytest 4142/4142** (505s; zero failures, zero errors, zero skips)
· **vitest 1316/1316** (161 files) · **tsc 0 · eslint 0** · **ruff
×3 0** (the bare gate, the mechanical selector, the scripts tree) ·
**mypy product 0/0 + the tests ratchet 3432/3432** (both via
`scripts/mypy_ratchet.py` under the backend venv — the ratchet
resolves mypy through `sys.executable`, so the invocation must ride
the venv python) · **rls_smoke 17/17** as ledgersg_app on :8001
(the P198 token-channel lesson applied: the smoke's verify-email leg
needs `--backend-log` pointed at the :8001 server's own log, not
the canonical :8000 daemon log) · **e2e:full 86/86** (6.2m) — the
mobile-nav family's live proof rides inside it: the family is
backend-gated (the bare run skips all 7 mobile-nav.spec rows with
E2E_API_URL unset, and a standalone live run without the runner's
per-run minted credentials fails at `creds.ts:28` by design — the
authoritative proof is the full runner, where all 86 pass) — the
**28th consecutive live proof, NO TailwindCSS v4 bug** · the
`.env.example` sweep **SWEEP OK** (backend 43 config() reads / 44
template keys / missing 0; web 1/2/0 — zero drift) · the Docker
health **self-test PASS** (the five-service sweep, both-databases
probes, the app-role posture, the env-driven pair, the
build-provenance parse, and the v1.2.77 rung probes all behave).

## The one find (fixed in-step): the orchestrator banner straggler

`backend_api_service_docker.sh`'s `show_help()` banner still read
**v2.15.0** while the P236 wave had already moved four surfaces to
**v2.16.0** (the script's own header comment at line 12, the
README:1220 row, the AGENTS:925 row, the CLAUDE:861 row) — the
banner was the P236 version sweep's one straggler, and its two
drift-detector tests (`test_docker_backend_stack_p110.py`'s
`test_the_version_banner_reads_2_15_0` and p154's banner +
meta-pin pair) were passing against their own stale pins. The
in-step repair, per the repo's version-pin sweep convention:

- the banner: `v2.15.0` → `v2.16.0` (bash -n verified);
- p110's test renamed `..._reads_2_16_0` with the P236 in-step
  comment (the header/docs had already moved; the banner was the
  straggler) and the pin re-aimed;
- p154's banner test renamed `..._moved_to_2_16_0`, the ladder
  comment extended (`-> 2.16.0 (P236: the journal-invariant
  backstop rung joins the health contract)`), both asserts and the
  p110 meta-pin re-aimed;
- the affected gates re-run: **22 passed** across the two files;
- the `docker/z_sandbox_last_refresh_summary.md` v2.15.0 mentions
  are era-stamped upstream history (the P227/P230 briefs) —
  untouched by design, the same convention as every era-stamped row.

No CHANGELOG bump: the 3.99.x family, the corpus counts (4142 /
1316 / 5544), and the schema version are all untouched — the fix
completes the claim the docs already make.

## The standing register after this wave

Unchanged: M04-M07 + W11 (the statutory big-ticket rows) and the
dev/demo-posture family stays IGNORED per the owner's standing
instruction. The P236 source fixes re-confirmed at source this
session: B1 (the four reporting aggregates on the base columns +
`journal_service`'s `Sum("base_debit"/"base_credit")`), B2 (the
database_schema.sql v1.2.77 banners + rung sections), B3 (the
statutory family declared on the serializers), B4 (the cold-form
`mfa_locked` branch free of the `mfaStep` gate), B8 (the
`build_sha[:8]` public shape). The docker backend family
(`docker-compose.yml`, `docker-initdb/02-test-db.sh`, the
orchestrator, `check_docker_health.py`) and the docker/ z-sandbox
family all present and aligned; the screenshots 2824-2834 present.
