# Session 494 — P240: the M06-deeper claim-then-verify UEN lifecycle wave (the time-limited reservations, audited dispute/transfer and verified ownership, ADR-P240, THE SCHEMA RUNG v1.2.79), 4242/5644 (2026-12-17)

## The task (the owner's instruction: "meticulously continue to complete your earlier plan and ToDo list, then commit all code and document changes locally before git push to the target GitHub repo")

The session is the COMPLETION of the P240 wave — the register's
recommended next row (M06-deeper, the claim-then-verify UEN lifecycle)
— after the previous leg's shell died MID-MATRIX with every file edit
saved on disk. The handoff's own remaining list, executed in order:
the residual pin-family rows, the full readiness matrix, the
screenshots, the session/worklog records, the commit and the SSH-wrapper
push to main.

## The resume (nothing lost — the tree intact)

The workspace survived the recycle: the P240 tree on disk (the schema
rung applied to BOTH live DBs, the 25/25 TDD module, the corpus
re-pin, the doc-truth second ring) and the five services still
running (PG 17 rootless, Redis, the :8000/:8001/:3000 trio). The
git state: `main` at `d7607313` (the owner's session_493.md commit),
76 modified files + 10 new — the P240 wave uncommitted.

**The stale-daemon catch** (the P239 lesson, re-caught live): both
backend daemons predated the P240 code — the :8000 leg started 11:53,
the :8001 leg 10:22, the P240 model/service/urls written 12:07+ — the
inherited `--noreload` servers were serving pre-P240 code. Both
RESTARTED through the repo's own double-fork daemonizer (the
`scripts/daemonize.py backend /tmp/backend.log` + the
`rls_backend` env-carrying form), then PROVEN current: the census
probe **44/147 on BOTH live DBs** (`ledgersg_dev` +
`test_ledgersg_dev`, the rung script's own convention), the new
`GET /api/v1/{org_id}/uen-claim/` answering the typed
`not_authenticated` 401 (the route resolves, the view code is live).

**The fresh-boot proof BEFORE any re-pin** (the p110 doctrine —
re-pinning a test against a broken schema file would be a false
green): the ON_ERROR_STOP=1 load of `database_schema.sql` into a
scratch DB ran CLEAN and counted **44/147** — the §P240 rung block
sits after the last referenced table's own CREATE/RLS block, the
Docker initdb path survives a first boot of the current file.

## The residual doc-truth rows (16, all closed)

The interrupted leg's 29-failure sweep was two-thirds fixed; this
session closed the remainder — 16 rows across the 21 pin-family
modules, every one the SAME class (a stale pin, never a product
defect):

- **the ruff family** (the p160 bare gate caught it first — the gate
  doing its job): 2 TC003 import-organization rows + 2 E501 rows in
  the NEW P240 code (the operator command's `argparse` annotation
  import moved under `TYPE_CHECKING` — the `audit_read_service`
  convention; the long help-text lines wrapped; the test module's
  two local import blocks auto-fixed). The three canonical gates
  (`ruff check .` + the mechanical selector + the scripts selector —
  the Makefile's OWN narrower set, not the wider one an
  over-eager first attempt ran) all 0.
- **the p216 corpus rows**: the AGENTS/PAD/CLAUDE era pins moved
  v1.2.78 → v1.2.79 (the AGENTS header sentence, the PAD head, the
  CLAUDE Database row — 43 domain tables, and the PAD stack row
  **44 domain objects**).
- **the version-era pins**: p107's changelog-newest-row assert and
  p183's DDL-gate header assert moved to v1.2.79 with the in-step
  annotation.
- **the census pins**: p111's file-derived CREATE TABLE count
  42 → 43, p207's live census pair → (44, 147) — the A6b doctrine.
- **the docker cluster** (7 rows, p98/p104/p106/p110/p141): the
  health check's constants and self-test fakes were ALREADY re-aimed
  in-step by the corpus bump (`EXPECTED_DOMAIN_OBJECTS = 44`,
  `EXPECTED_POLICIES = 147`, the fakes `b"44\n"` / `"147"`); the
  TEST-side era pins moved with it — p98's both-databases probe pin,
  p104's era count + its fake assert, p106's policy pin, p110's
  live-load count (44 objects / 147 policies, freshly re-proven),
  p141's coherence pins and the self-test fakes.

**205 rows green across the 21 modules** — zero residual.

## The matrix on the remediated tree

- **pytest 4242/4242** (463.9s, the canonical bare invocation — the
  honest arithmetic 4217 + 25: the P240 module's 25 rows all PASSED
  inside the full run, the corpus re-pin verified live)
- **ruff ×3 0** (check . / mechanical / scripts — the canonical
  Makefile selectors)
- **mypy 0/0 (product, /tests/ excluded — the two-tree convention)
  + the tests ratchet 3432/3432** (the ratchet's own `--tests` leg)
- **vitest 1316/1316 (161 files) · tsc 0 · eslint 0**
- **rls_smoke 17/17** as `ledgersg_app` on the restarted :8001
  (the P240 model code current — the 44/147 rung live under RLS)
- **the env sweep SWEEP OK (45/46/0 + 1/2/0 — zero drift, the
  P240 window setting key rides both templates)**
- **the Docker health self-test PASS** (the constants 44/147 + the
  merged audit vocabulary's 3 new lifecycle words in-step)
- **e2e:full 86/86 (6.4m)** — the 38th consecutive mobile-nav live
  proof inside, NO TailwindCSS v4 bug (the first bare
  `test:e2e` attempt showed the fail-soft 71-skip shape — the
  canonical `test:e2e:full` runner with its per-run credentials,
  substrate bootstrap and forced-reset corpus legs is the matrix
  leg; 86/86 with the teardown blacklisting the run's refresh
  token)
- the live census probe **44/147 on BOTH live DBs**; the fresh-boot
  scratch load **clean**

## The screenshots (session 494 — `docs/screenshots/2853-2858`)

Six surfaces captured on the remediated :3000/:8000 pair
(`scripts/p240_screenshots.cjs`, the session-492 convention): the
login, the dashboard Command Center, the reports GST-F5 tab, the
banking accounts, the settings organisation card, the mobile nav
(the TailwindCSS v4 live probe surface). All six verified non-blank
with six DISTINCT sha256 hashes; every surface content-probed (the
login title, the Command Center h1, the Reports/Banking/Settings
heads, the 390px dashboard render) — the captured pages are the
right pages.

## The register after this wave

M07-deeper (the sole-filer break-glass record — explicit,
time-limited, expiring, audited, independently reviewed; a
schema-rung wave, the payment-seam MFA question rides the same ADR)
remains REGISTERED — the register's own doctrine: one wave lands ONE
rung. The dev/demo-posture family stays IGNORED per the owner's
standing instruction.
