# REMEDIATION PLAN — P307 (2026-12-26, session 621): the seam's own completion + the host's own doctrine

The wave's shape: a **PR-merge wave** — the owner's PR-4
(`docs/independent_PR4_to_merge_after_careful_validation_against_current_codebase.md`,
validated live on the Hostinger VPS at `c479d69c` during the 2026-12-26
wipe-and-redeploy) is the named input, merged under the repo's own
doctrines (TDD RED-first, the p215 parity law, the never-merge guard
intact). The wave's three named rows: **the TEST_PG_HOST/PGBIN_PSQL/
PG_BIN seam family's completion** (PR-4 FIX-1/FIX-2/FIX-3 — the eleven
files' hardcoded loopback DSNs, subprocess hosts, and sandbox psql
paths join the sanctioned env seam the tree already pins), **the
fresh-test-DB fixture** (FIX-4 — the p295 recovery-index pair's
missing-org trap closed), and **the substrate tools' own doctrine**
(FIX-5/FIX-6 — the self-bootstrapping tools must resolve configuration
exactly like the app they drive). Plus the two standing riders: the
P306-registered `setup_pg_z.sh` Default-file guard (the
environment-side row — this session IS that pass) and the fresh-eyes
audit's constants value-pins (the 13 era scripts' RUNG_VERSION/
FROM_PAIRS pinned to the schema's own chain, not just name-presence).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The environment (recovered from a FULL workspace reset — the seventh recycle)

The recycle wiped the repo, the venv, node_modules, and Redis (the
repo re-cloned at HEAD `1c0b9c3c`; the PG data dir alone survived,
with the SAME empty-subdirectory loss class PLUS two NEW members:
`pg_replslot` and `pg_twophase`/`pg_commit_ts` — re-created the
established way before `pg_ctl` would start; the `timezonesets/`
root tree SURVIVED whole this round — the P306-registered `Default`
loss class did NOT repeat). The test database lost 12 tables to the
recycle (36/158 read on arrival) — dropped and reloaded from
`database_schema.sql` (the SQL-First doctrine; the load answered the
P295/D1 idempotent no-op notice). The rebuild: the PG recovery shape
+ `setup_leg_redis.sh` (Redis 7.2.5, PING → +PONG) +
`setup_leg_venv.sh` (Django 6.0.11) + `setup_leg_web.sh` (npm
install + chromium-1208 matching @playwright/test 1.58.2) + the
`.env` contract (DB_HOST=127.0.0.1) + `manage.py migrate` + both
dev servers (API health `healthy`, database `connected`; login 200
with the demo pair — the substrate's 150 users survived).
**The census re-observed 48/158 on BOTH databases** (the canonical
7-schema filtered form) — the P306 baseline intact. git log verified:
P306 (`c1bfbbe8`) + the owner's three post-306 commits
(`c479d69c` the session_620 log · `6e02a143` the PG disaster
recovery runbook · `1c0b9c3c` the Hostinger VPS deployment status +
**the PR-4 doc itself** — the wave's audit input).

### The PR-4 validation matrix (every claim re-verified at HEAD before planning)

| ID | The PR-4 claim | This session's re-validation at source | Status |
|---|---|---|---|
| V-1 | `host=localhost` DSNs ×6 sites in 4 files | `rg` answers p224 ×2 (lines 214/251), p226:75, p227:37, p236:53 — exact | Confirmed |
| V-2 | `host=127.0.0.1` DSNs (p244 `_DSN` line 42, p245 line 114) | Read at source; p215's two sites are assertion data (V-13) | Confirmed |
| V-3 | `"-h", "127.0.0.1"` subprocess args | `rg -c`: p244 ×10, p263 ×6, p285 ×5, p286 ×5, p287 ×4 — counts exact | Confirmed |
| V-4 | Sandbox psql path hardcoded | p244 ×2, p263 (PSQL const + 2 PG_BIN dict values), p285/p286/p287 PGBIN const — the p110/p294/p295/p306 instances are env-driven (V-8) | Confirmed |
| V-5 | p306 t7 passes a LIVE `127.0.0.1` host arg | `test_era_pre_flight_p306.py:288` — the live call's host literal (t2–t6/t8 feed `_psql_fake`, inert) | Confirmed |
| V-7 | The p174 seam is the sanctioned pattern | `TEST_PG_HOST` consumed with byte-identical loopback DSNs when unset; p215 pins the contract | Confirmed |
| V-9 | p295 d1c/d1d lack an org fixture | Read the full bodies: `anchor = _q("SELECT id FROM core.organisation LIMIT 1")` + `pytest.fail` crutch (d1c) / bare `anchor[0][0]` (d1d); the `test_organisation` fixture exists in the conftest | Confirmed |
| V-11 | The three substrate tools' `DB_*` setdefault poisons decouple | Read the exact blocks: `reset_substrate.py:106-113`, `compact_demo_substrate.py:66-73`, `gc_probe_orgs.py:51-58` — all before `django.setup()` | Confirmed |
| V-12 | The compactor's Redis sweep reads raw os.environ | `_redis_sweep_targets()` at `:479-497`, the `os.environ.get("REDIS_URL", ...)` at `:485` | Confirmed |

**The fresh-eyes P306 changeset audit** (the standing mandate's
channel 1 — a dedicated subagent over commit `c1bfbbe8`): the P306
claims hold behaviorally — Wave A's writer-side completion verified
EXACT (the old/new regex executed side-by-side over the six shapes:
both truncation escapes closed, the canonical capture byte-identical,
the refusal naming the raw value); Wave B's verdict matrix verified
(14 probe cases against the real module with a psql double — every
verdict as claimed, MIXED pairings refused fail-closed, the strict
parser, explicit host/user, the empty-FROM_PAIRS refusal); the
13-script adoption verified (gate precedes DDL, constants match the
schema's own chain, users match the DDL legs, the bootstrap in all
13, zero ungated loops). **The residue: LOW — the 13 scripts'
constants are not VALUE-pinned** (t9 asserts name-presence only; a
future constants edit would pass the suite while refusing genuine
baselines) — REGISTERED as this wave's rider. Plus the two
informational knowns (the first-match anchoring, the damage-masked-
as-skip vocabulary split — both standing registered rows).

**The register re-validation (channel 3)**: the standing rows HELD
(the GitHub API branch-protection probe RATE-LIMITED from this
sandbox — the twelfth-consecutive posture assumed HELD, no action
either way); the durable eyJ sweep tree-wide → **zero live literals**
(the 2 surviving matches are the register/plan's own
detection-pattern documentation strings); the `.env.example`
zero-drift sweep: the 48-row backend file covers every code-read
variable (`TEST_REDIS_URL` deliberately env-only per the P62/BE-C1
doctrine, documented in-file at `.env.example:46`); the vitest +
playwright configs standing (no churn needed — `vitest.config.ts` +
`playwright.config.ts` verified present).

**The mobile-nav 11-point probe EXECUTED PRE-CHANGE** (the standing
deliverable, the **74th consecutive** no-Tailwind-v4-bug proof —
11/11 live at 375×812 through the real UI login on the freshly
minted pair with the verify-email/confirm ceremony; the 11 points:
the hamburger aria-expanded flip, the 8-link drawer, the computed
`transition-property: transform, translate, visibility`, the live
drawer contract (visibility=visible, transform=none, x=0), the link
navigation with auto-close to `/reports/`, Escape, the backdrop
coordinate click at edge coords (370,405), the X button
("Close navigation"), the drawer's closed-rest visibility=hidden,
the backdrop unmounted-after-close, zero console/page errors —
`agent-browser errors` empty, the console log all info/log).

## §1 The waves (every change validated against the codebase first)

### Wave A — the seam's own completion (PR-4 FIX-1 + FIX-2)

**A1 — the shared seam helper** (PR-4 FIX-1): the new module
`apps/backend/tests/_pg_seams.py` (collected harmlessly under
`python_files = tests/**/*.py` — zero test functions, the
`check_docker_health.py` precedent) carrying the three
invocation-only knobs with byte-identical unset-env defaults:

- `pg_test_host(fallback="127.0.0.1")` — `TEST_PG_HOST` (P215/CR-3's
  own knob; the file's own historical default rides `fallback`);
- `psql_binary(fallback=None)` — `PGBIN_PSQL` first (P110's knob),
  then `PG_BIN` (the apply-family knob, dual-tolerant since
  P295/L-1b: a file → use it; a directory → `PG_BIN/psql`),
  then `shutil.which("psql")`, then the fallback;
- `require_psql(default)` — the p294/p295 shape: resolve or skip
  loudly (never silently);
- `SANDBOX_PGBIN_DEFAULT` — the existing sandbox default path (not
  a new host literal — the never-merge guard's own scope preserved).

**A2 — the eleven files adopt the seam** (PR-4 FIX-2 — runtime
sites ONLY; assertion data and monkeypatched fixtures untouched per
V-6/V-13):

| File | The sites (validated counts) | The change |
|---|---|---|
| `tests/invariants/test_journal_insert_seal_p224.py` | 2× `host=localhost` DSN (function-internal, `_committed_probe`) | `"host=" + pg_test_host("localhost") + " port=5432 …"` (the concatenation form) |
| `tests/security/test_journal_year_tenancy_seal_p226.py` | module `_DSN` 1× | `pg_test_host("localhost")` in the constant |
| `tests/security/test_posting_txid_immutability_p227.py` | module `_DSN` 1× | same |
| `tests/security/test_journal_db_invariants_p236.py` | module `_DSN` 1× | same |
| `tests/security/test_schema_rung_history_p244.py` | `_DSN` (1× `127.0.0.1`) + 10× `"-h", "127.0.0.1"` + 2× sandbox psql path | DSN via `pg_test_host()`; every `-h` → `"-h", pg_test_host()`; the psql sites → `require_psql(SANDBOX_PGBIN_DEFAULT)` |
| `tests/gst/test_settlement_cash_linkage_p245.py` | 1× `host=127.0.0.1` DSN (function-internal) | DSN via `pg_test_host()` |
| `tests/security/test_migration_runner_p263.py` | `PSQL` const + 2× `PG_BIN` dict values (:198/:281) + 6× `"-h"` | `PSQL = require_psql(SANDBOX_PGBIN_DEFAULT)`; the dict values → `psql_binary(...) or str(PSQL)`; the `-h` args via `pg_test_host()` |
| `tests/security/test_migration_machinery_p285.py` | module `PGBIN` const + 5× `"-h"` | `PGBIN` resolved via the seam; the `_drop/_create/_load/_sql` helpers take the host from `pg_test_host()` |
| `tests/security/test_migration_machinery_tail_p286.py` | same shape ×5 | same |
| `tests/security/test_migration_machinery_visibility_p287.py` | same shape ×4 | same |
| `tests/security/test_era_pre_flight_p306.py` | **t7's live host arg only** (line 288) | `pg_test_host()` at the live call; t2–t6/t8 keep their literal `127.0.0.1` (inert fake data) |

**TDD (RED-first)**: the new pin file
`tests/security/test_pg_seam_resolution_pr4.py` —
- **t1 (RED)**: `_pg_seams` carries the three functions (RED before
  A1 — the module does not exist);
- **t2**: the unset-env parity — `pg_test_host()` → `"127.0.0.1"`,
  `pg_test_host("localhost")` → `"localhost"` (the historical
  defaults byte-identical);
- **t3**: the precedence order — `PGBIN_PSQL` beats `PG_BIN` beats
  `which` (the PR-4's own matrix);
- **t4**: the `PG_BIN` directory-form dual-tolerance (the P295/L-1b
  shape).

Plus the parity pins riding the p215 idiom (the acceptance rule per
file): the module-`_DSN` files (p226/p227/p236/p244) loaded fresh
with the env unset answer the historical DSN byte-identical, and
loaded under `TEST_PG_HOST=<sentinel>` answer the sentinel-bearing
DSN (the `_load_dsn_module` pattern extended to the new family).

### Wave B — the era's own standing gate + the fresh-DB fixture (PR-4 FIX-3 + FIX-4)

**B1 — the AST gate** (PR-4 FIX-3): the new
`tests/security/test_no_unseamed_host_literals_pr4.py` — walks every
`tests/**/*.py` file's AST (the p213 lesson: never substring —
docstrings false-positive), flagging any string Constant that is
`"127.0.0.1"`/`"localhost"` or startswith the sandbox path and is
NOT the default argument of an `os.environ.get(...)`. The ALLOWED
set (assertion data, verified inert): `p215` (the seam contract's
own pinned literals), `p95` (the compose bind-IP assertion), the
`test_era_pre_flight_p306.py` (t2–t6/t8's monkeypatched fixtures —
inert data; the t7 re-vert residual is pinned by the parity rule's
sentinel pin instead, per the PR-4's own scope-honesty note).
**RED-first at HEAD**: the gate lists exactly the FIX-2 register
(nothing from the ALLOWED set) — observed before A2 lands; **GREEN
after A2**.

**B2 — the p295 fixture** (PR-4 FIX-4): the
`test_rung_v1_2_101_p295.py` d1c/d1d pair takes the conftest's own
`test_organisation` fixture (ORM-created inside the test transaction,
visible to `_q()` through the same connection) — the
`pytest.fail("the fixture must guarantee at least one org")` crutch
and the bare `anchor[0][0]` deleted; the two tests read
`test_organisation.id` directly. **The merge gate: the fresh-test-DB
proof** — drop + recreate + reload the test DB, then the full suite
FIRST RUN green (the V-9/V-10 trap closed: the d1c/d1d pair never
again depends on prior-run committed residue under `--reuse-db`).

### Wave C — the substrate tools' own doctrine + the two riders (PR-4 FIX-5/FIX-6 + the registered rows)

**C1 — the setdefault removal** (PR-4 FIX-5): the three
self-bootstrapping tools (`scripts/reset_substrate.py:106-113`,
`scripts/compact_demo_substrate.py:66-73`,
`scripts/gc_probe_orgs.py:51-58`) lose their `DB_*` setdefault
blocks entirely — the tools already set
`DJANGO_SETTINGS_MODULE=config.settings.development`; the
development settings resolve `DB_HOST` through decouple exactly as
the live app does (`.env` first-class; a genuinely exported OS env
var still wins — the Makefile/CI contract unchanged). The docstrings'
`Env:` lines stay as the override documentation.

**C2 — the compactor's configured universe** (PR-4 FIX-6): the new
`_configured_redis_url()` in `scripts/compact_demo_substrate.py` —
resolve the configured universe the way the app resolves it (Django
settings' `CACHES["default"]["LOCATION"]` first, raw os.environ
second, the loopback default last); `_redis_sweep_targets()` calls
it in place of the raw `os.environ.get`; the `("127.0.0.1", 6379)`
companion stays (the P58-H3 belt-and-braces, deduplicated).

**TDD (RED-first)**: the new
`tests/scripts/test_substrate_tools_env_resolution_pr4.py` —
- **t1 (RED)**: the three tools carry no `setdefault("DB_HOST"`
  (RED at HEAD — read as source-truth text pins, the p80 precedent);
- **t2**: the sweep targets include the configured universe (the
  settings-parsed REDIS_URL host) AND the loopback companion;
- **t3**: `_configured_redis_url()` precedence — settings first,
  os.environ second, the default last.

**C3 — the setup_pg_z.sh guard rider** (the P306-registered
environment-side row): the P63/M2 guard's hardening — the
timezonesets DIRECTORY check gains the `Default` FILE probe (the
one-line guard: the partial file loss within a surviving directory
fires the re-extraction — the class the sixth recycle brought).
The rider carries its own pin (the script's source-truth text pin
asserting the `Default` file probe exists in the guard block).
This session's seventh recycle did NOT repeat the class (the root
tree survived whole) — but this session IS the registered "next
environment-side pass", and the wave's theme is exactly
environment-bootstrap robustness; the one-line hardening lands.

**C4 — the constants value-pins rider** (the fresh-eyes audit's
LOW #11): the 13 era scripts' `RUNG_VERSION`/`FROM_PAIRS` constants
pinned to the schema file's own rung-comment chain (the
`test_era_pre_flight_p306.py` t9 name-presence idiom widened to
value-presence: each script's constants equal the derived
chain values — p227 `1.2.70`/(42,141) … p243 `1.2.82`/(45,150);
a future constants edit that would silently refuse genuine
baselines answers a RED row instead).

### Wave D — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe — **executed pre-change** (the 74th
  consecutive, 11/11 observed — §0 records the points);
- the five-shot screenshot set under `docs/screenshots/` (PIL-verify
  + md5-unique; the login shot after cookies clear + reload);
- the `.env.example` zero-drift sweep (verified this session — the
  48-row backend file, the web's keys, the root index intact);
- the vitest + playwright suites re-verified green via the
  established lanes (no config churn — the configs already standing);
- the corpus re-pin AFTER the definitive runs — a COUNT-CHANGING
  wave: the new pins measured at the definitive run (the seam
  resolution + parity pins + the AST gate + the substrate pins +
  the two riders), backend **5184 → the measured count**, vitest
  **1394** (no web surface change), e2e **86**, badge recomputed
  from the observed trio; the manifest note re-aimed to the P307
  narrative + `session_621`; the runner expect-lines ×3 (the p178
  parity law); the version cells 3.128.0 → 3.129.0; the CHANGELOG
  3.129.0 entry; the API guide's P307 Addendum; the poster's count
  cells + sprint label; the docker family's count rows;
- **the PR-4 merge gate #7** (the docs surface): the VPS runbook's
  §6 host-patch table gains the "retired at PR-4" note (the 11-file
  hand-patch ritual retired; the battery is green with only
  `TEST_PG_HOST`/`PGBIN_PSQL`/`PG_BIN`/`PGHOST` exports) — the
  one-line change the PR-4 doc itself registered;
- `worklog.md` + `docs/session_621.md` + `docs/session_622.md`.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the measured count
**zero-skip** (5184 + the wave's new pins, RED-first; the
pre-re-pin run's failures are the re-pin-owed class if any);
**the fresh-test-DB proof** (the FIX-4 gate): drop + recreate +
reload the test DB, then the full suite FIRST RUN green — the
d1c/d1d trap closed; vitest **1394** (no web surface change); e2e
**86/86** (the canonical isolated runner, the E2E_BACKEND_LOG seam
honored); `tsc --noEmit` 0; `eslint` 0; `npm audit` 0 high (both
modes); `make lint` ×3 0; `make lint-mypy` 0/0 + the tests ratchet
re-measured (the new pin files annotated); `make warnings-ratchet`
0/0; census **48/158 both DBs** (no rung — v1.2.101 HOLDS; the
era-gate live drill re-verified: the DDL never ran); `make
schema-parity` PARITY ×11; the durable eyJ sweep → zero live
literals; screenshots PIL-verified; **the seam parity** — the
canonical sandbox's suite green with ZERO env exports (the
byte-identical unset-env acceptance rule) AND the sentinel honors
(`TEST_PG_HOST=<sentinel>` flows through every seam'd surface);
badge recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **PR-4 merges as THIS wave's doctrine row** (not registered) —
   the PR doc is the owner's own landing, validated live on the VPS
   (the full battery green against the remediated state); every fix
   is provably inert on the canonical sandbox (byte-identical
   unset-env defaults, no host literals in-tree, the p215
   never-merge guard stays intact — merge gate #5).
2. **The fresh-eyes residue (the constants value-pins) rides THIS
   wave as C4** — the LOW finding is a one-file pin addition that
   protects the P306 era gate's own correctness; the PR-4 wave's
   theme (the seam family) is the same doctrine family (the
   tests-tree's own truth pins).
3. **The setup_pg_z.sh guard rider lands as C3** — the P306 plan
   registered the one-line hardening "for the next
   environment-side pass"; this session IS that pass (the seventh
   recycle's rebuild rode this session's own recovery shape); the
   class did not repeat (the tree survived) but the guard's own
   logic gap (a directory-level check cannot see file-level loss
   within a surviving directory) is exactly the wave's
   portability/robustness doctrine. One doctrine row per wave is
   honored at the WAVE level: the seam family is the row; the two
   riders are pins, not doctrine changes.
4. **The t7 re-vert residual is pinned by the sentinel parity pin**
   (not a per-call-site AST gate — the PR-4's own scope-honesty
   decision, the boring robust walk preferred over the brittle
   per-call-site parse).
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine) — a count-changing wave: the runner expect-lines and
   every count cell move WITH the manifest, AFTER the definitive
   observation.
6. **Django 6.1 stays skipped** (the standing instruction); the
   z-mirror cycle stays owner-side (the register's row — the next
   mirror cycle re-aims at the measured count through the
   manifest-driven runner); the dev/demo env warnings stay ignored
   by design (the testing/demo posture); the AgentMail credentials
   stay staged by design.
