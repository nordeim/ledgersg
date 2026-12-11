# session_369 — the delivered-state re-validation (2026-12-11)

The continuation session after the pushed P179 cycle. The owner's
task chain re-landed in full; the workspace refreshed with
`git pull` (a fast-forward to `a823f3fb` — the owner's own commit
adding `docs/session_368.md`, the continuation sprint's raw log, on
top of the pushed `68657e03`), the complete task-spec deliverable set
confirmed present and aligned in the tree, and the FULL verification
matrix re-run at the pulled HEAD against the surviving environment.
Every gate green; ZERO code changes were needed; the session's own
deliverable is this log + the worklog row + the commit/push.

The environment SURVIVED the session boundary this time (the
recycle that killed every prior session's processes did not fire):
the PG 17.12 rootless cluster at 5432 (the dev DB at v1.2.47 — the
live census re-verified through the rootless `psql` at **129
policies / 34 RLS-enabled domain tables**, the P178 census), Redis
at 6379, the backend dev server at :8000 (healthy, database
connected), the app-role RLS server at :8001 (healthy), and the web
dev server at :3000 (the /login/ route answering 200 after the
cold-compile). The services answered before anything was restarted —
the §8 setup legs were a no-op this session.

**The deliverable set confirmed at HEAD before any verification:**
the `.env.example` trio (repo root + backend + web, all tracked and
re-verified by the P179 sweep), the `docker/` mirror family
(`docker-compose-z-dev-sandbox.yml`, `Dockerfile` + the two
z-sandbox Dockerfiles, `README.md`, `z-sandbox-tests-execution_SKILL.md`,
`run_z_sandbox_tests.sh`, `entrypoint.sh`, the initdb directory, the
loopback forwarder), the backend contained stack
(`apps/backend/docker-compose.yml` at `postgres:17-trixie` with the
mirror's live-verified digest, the v2.11.0 orchestrator
`backend_api_service_docker.sh`, `docker-initdb/02-test-db.sh`,
`tests/check_docker_health.py`), the session-367 screenshot set
(`docs/screenshots/2026-2034_session367.png`, the canonical 9 pages
including the mobile-nav-open proof), the worklog P179 entry, the
DEPLOYMENT.md from-clone guide, the API guide at 3.96.0 with the P179
addendum, the poster, the sandbox SKILL, and the README/AGENTS/CLAUDE
alternative-deployment notes — all present, all carrying the P179
numbers (3063 / 1119 / 86, badge 4268).

**The final matrix at `a823f3fb` (every gate green, zero fixes):**

- pytest **3063/3063** (114 s, the full suite, `--reuse-db
  --no-migrations` per the repo's own addopts);
- vitest **1119/1119** (138 files, 205 s foreground — the first
  BACKGROUND attempt died mid-suite at the 5-file mark with no error
  output, the known background-Node death; the Next dev server was
  paused for the run to free the 864 MB it held and the foreground
  re-run completed clean — the sandbox SKILL's own doctrine, and the
  dev server was restored afterwards for the mobile-nav audit);
- tsc **0 errors** · eslint **0 errors** (the 3 pre-existing
  warnings, unchanged) · ruff **green on all three Makefile gates**
  (`make lint` + `make lint-mechanical` + `make lint-scripts` via the
  venv PATH — the P178 honest-third-gate doctrine) · the mypy ratchet
  **0/0** (RATCHET OK, the shrink headroom 0);
- rls_smoke **13/13** as `ledgersg_app` (register → org → contact →
  invoice → approve → payment receive/allocate → F5 compute, every
  step 2xx under RLS on the :8001 server);
- mobile-nav **17/17 — verdict #151: NO TailwindCSS v4 bug** (the
  mobile drawer's closed/open/overlay/X-close contract, the tablet
  and desktop sticky contracts, no horizontal overflow, no unexpected
  console errors, and the [v4] space-y-children-carry-no-explicit-
  margins trap green);
- the translate probe **PASS on the quiet-machine re-run** — 7
  mid-flight `translate` samples interpolating the 300 ms slide
  (-100% → -99.3% → -82.5% → -54.3% → -22.4% → -7.9% → -3.1% →
  -0.2% → 0px), `translate` present in the transitionProperty
  contract, Escape closing the drawer. The FIRST probe fired
  immediately after the 6-minute e2e run and caught only 2 mid-flight
  samples against the `>=3` threshold — the busy-machine sampling
  artifact (the drawer provably interpolates either way: the two
  caught values are intermediate positions a jump-transition could
  never produce); after a 20 s quiet-down the re-run caught the full
  curve. Recorded honestly: the verdict rides the interpolation
  evidence, not the sample count;
- e2e:full **86/86** (5.9 m — the live runner minting the per-run
  credentials, the corpus-equipped backend restart for the
  forced-reset legs, and the plain-backend teardown with the refresh
  token blacklisted);
- the static gates: the Docker/z-sandbox/count-parity/docs-index
  family **87 passed** (the P161 docs-index gate green at the owner's
  new `session_368.md` — the P179 family generalisation holding at
  the next session doc), the stack gates p95/p110/p154 **27 passed**,
  `check_docker_health.py --self-test` **PASS** (the five-service
  sweep, the both-databases probe, the app-role posture, the exit
  mapping, the daemonless skip, the JSON shape), and the
  corpus/status family **144 passed**.

**The honest notes (no silent green):**

1. The one-shot `scripts/bump_status_corpus_p179.py` invoked with
   `--check` FAILS its first assertion against the already-bumped
   tree — by design: the script is the P178→P179 migration (it
   asserts the PRE-bump anchors: the old 4227 badge URL encoding)
   and has no post-state check mode. The assertion fired BEFORE any
   `write_text` — the tree stayed clean (verified by `git status`).
   The STANDING corpus gates are the test suites (the 144-row family
   + the count-parity gate), which are green; the one-shot script is
   a historical record, not a gate.
2. The translate probe's busy-machine first FAIL is recorded above
   with the quiet-machine PASS — the probe's own threshold (>=3
   mid-flight samples in a 12×40 ms sampling window against a 300 ms
   animation) is machine-load-sensitive, and this sandbox had just
   finished the e2e suite.
3. The vitest background death is the SAME known shape the prior
   sessions recorded (the SKILL's "re-run foreground" doctrine) —
   the OOM was this session's own confirmation: 4159 MB total with
   the Next dev server's 864 MB resident, the fix is pausing the
   dev server for the run.

**The wrap:** this session changed no product code, no tests, no
docs doctrine — its diff is exactly this log + the worklog row
(+ the pushed commit). The P179 cycle's delivered state
(`68657e03`, 58 files, +2988/−203) stands verified at the pulled
HEAD by a full independent matrix re-run; the forward register is
unchanged (the head stays the frontend coverage-ratchet debt F-2,
then H-02's statutory redesign ADR).
