# Session 621 — P307 (2026-12-26): the seam's own completion + the host's own doctrine

A PR-merge wave — the owner's PR-4
(`docs/independent_PR4_to_merge_after_careful_validation_against_current_codebase.md`,
validated live on the Hostinger VPS at `c479d69c` during the 2026-12-26
wipe-and-redeploy) is the named input, merged under the repo's own
doctrines (TDD RED-first, the p215 parity law, the never-merge guard
intact). The wave's three named rows: the **TEST_PG_HOST/PGBIN_PSQL/
PG_BIN seam family's completion** (PR-4 FIX-1/FIX-2/FIX-3 — the eleven
files' hardcoded loopback DSNs, subprocess hosts, and sandbox psql
paths join the sanctioned env seam the tree already pins), the
**fresh-test-DB fixture** (FIX-4 — the p295 recovery-index pair's
missing-org trap closed), and the **substrate tools' own doctrine**
(FIX-5/FIX-6 — the self-bootstrapping tools must resolve configuration
exactly like the app they drive). Plus the two standing riders: the
P306-registered `setup_pg_z.sh` Default-file guard (the
environment-side row — this session IS that pass) and the fresh-eyes
audit's constants value-pins (the 13 era scripts' RUNG_VERSION/
FROM_PAIRS pinned to the schema's own chain, not just name-presence).

## The environment (survived the context compaction intact)

The context compaction alone — the workspace survived whole (the
repo with the wave's uncommitted changes, the venv, node_modules, PG
running, both dev servers): the verification ritual answered in five
commands (`.venv/bin/python -V` — 3.12.16/Django 6.0.11; `pg_ctl
status` — running; Redis PING — +PONG; the API health probe —
healthy/connected; the canonical census — **48/158 on BOTH
databases**). One census lesson re-learned: a wrong-schema-family
probe (including the django-family tables) answers a phantom "12
missing tables" — the canonical form excludes the django-family names
by construction.

## §0 The validation pass (every PR-4 claim re-checked at HEAD)

The environment recovered from the PREVIOUS context's seventh
recycle (the repo re-cloned; the PG data dir survived; the test DB
reloaded from `database_schema.sql` — the P295/D1 idempotent no-op
notice answering as documented). The git log verified: P306
(`c1bfbbe8`) + the owner's three post-306 commits (`c479d69c` the
session_620 log · `6e02a143` the PG disaster recovery runbook ·
`1c0b9c3c` the Hostinger VPS deployment status) + the PR-4 doc
itself — the wave's audit input.

The PR-4 validation matrix re-confirmed at source: V-1–V-4 (the DSN
sites, the `"-h"` argv counts, the sandbox psql paths — exact), V-5
(p306 t7's LIVE host arg at line 288), V-7 (the p174 seam is the
sanctioned pattern), V-9 (the d1c/d1d crutch + bare anchor read in
full), V-11/V-12 (the three tools' setdefault blocks + the
compactor's raw `os.environ` sweep read at source). The fresh-eyes
P306 changeset audit (the standing mandate's channel 1, executed in
the prior context): the P306 claims hold behaviorally — the residue
LOW #11 (the 13 scripts' constants not VALUE-pinned) rides this wave
as C4. The register re-validation (channel 3): the standing rows
HELD (the branch-protection probe RATE-LIMITED — the
twelfth-consecutive posture assumed HELD); the eyJ sweep tree-wide
→ zero live literals; the `.env.example` zero-drift sweep → the
48-row backend file covers every code-read variable; the vitest +
playwright configs standing.

The mobile-nav 11-point probe EXECUTED PRE-CHANGE (the standing
deliverable, the **74th consecutive** no-Tailwind-v4-bug proof —
11/11 live at 375×812 through the real UI login on the freshly minted
pair with the verify-email/confirm ceremony; the 11 points: the
hamburger aria-expanded flip, the 8-link drawer, the computed
`transition-property: transform, translate, visibility`, the live
drawer contract, the link navigation with auto-close to `/reports/`,
Escape, the backdrop coordinate click at edge coords, the X button,
the drawer's closed-rest visibility=hidden, the backdrop
unmounted-after-close, zero console/page errors).

## §1 The waves (the plan: `docs/REMEDIATION_PLAN_2026-12-26_P307.md`)

**Wave A — the seam's own completion (FIX-1 + FIX-2).** The shared
helper `apps/backend/tests/_pg_seams.py` (collected harmlessly under
`python_files = tests/**/*.py` — the `check_docker_health.py`
precedent) carries the three invocation-only knobs with
byte-identical unset-env defaults: `pg_test_host` (TEST_PG_HOST —
P215/CR-3's own knob), `psql_binary` (PGBIN_PSQL → PG_BIN
(dual-tolerant) → `which` → fallback — the PR-4's own matrix),
`require_psql` (the p294/p295 resolve-or-skip-loudly shape). The
eleven files adopt the seam at their RUNTIME sites only: the
p224/p245 function-internal DSNs (the concatenation form), the
p226/p227/p236/p244 module `_DSN` constants, the p244/p263/
p285/p286/p287 psql argv hosts + binary paths, the p306 t7 LIVE host
arg — the assertion data and monkeypatched fixtures untouched (the
V-6/V-13 scope honesty). TDD: the resolution pins
(`test_pg_seam_resolution_pr4.py` — t1 RED-first observed: the module
did not exist at the pre-A1 tree) + the DSN parity pins
(`test_pg_seam_parity_pr4.py` — the p215 `_load_dsn_module` idiom
extended to the module-`_DSN` family: unset answers the historical
literal byte-identical; the sentinel answers the sentinel-bearing
DSN). The 11-file verification: 155 passed across the full seam
family.

**Wave B — the era's own standing gate + the fresh-DB fixture (FIX-3
+ FIX-4).** The AST gate `test_no_unseamed_host_literals_pr4.py`
walks every `tests/**/*.py` file's AST (the p213 lesson — never
substring) flagging the three DB-reach literal forms: the argv host
adjacency to `"-h"`, the sandbox bin-dir constant, the `host=` DSN
prefix — with the sanctioned exemptions (the env-read defaults, the
seam's own fallbacks, the ALLOWED assertion-data set, each entry
justified; RED-first proven against HEAD's pristine 28-literal
register; the allow-set itself pinned at 8 entries). The
discrimination the PR-4's naive sketch needed: the live tree carries
~60 files with loopback literals in ASSERTION-data roles
(REMOTE_ADDR headers, WebAuthn origins, compose binds — none reach a
database) — the three rules flag only the DB-reach forms. The
single-pass optimization: the O(n²) per-constant re-walk answered in
~60s; the one-walk maps (the constants + the argv-adjacency ids +
the exempt ids, identity-keyed — an env-read default at one line
never exempts a runtime literal of the same value at another)
answered in 1.6s. The p295 d1c/d1d pair takes the conftest's own
`test_organisation` fixture (the `pytest.fail` crutch and the bare
`anchor[0][0]` deleted); **the fresh-test-DB proof observed live**
(drop + reload + the full suite's FIRST RUN: d1c/d1d green straight
away — the V-9/V-10 trap closed).

**Wave C — the substrate tools' own doctrine + the two riders.** C1
(FIX-5): the three self-bootstrapping tools lose their `DB_*`
setdefault blocks — the development settings resolve the family
through decouple exactly as the live app does; the gate-only live
smoke: the tool boots through the decouple path, connects, and
answers its honest verdict (the probe set survives — the reset
ritual was not this wave's to run). C2 (FIX-6): the compactor's
`_configured_redis_url()` resolves the configured universe the way
the app resolves it (the settings' `CACHES["default"]["LOCATION"]`
first, raw os.environ second, the loopback default last);
`_redis_sweep_targets()` rides it, the loopback companion stays.
C3: the setup_pg_z.sh P63/M2 guard gains the `Default` FILE probe
(a partial file loss within a surviving directory fires the
re-extraction — the sixth recycle's class; the P306-registered
environment-side row). C4: the 13 era scripts' constants gain
VALUE-pins (each script's `RUNG_VERSION`/`FROM_PAIRS` equal the
schema file's own rung-comment chain — p227 1.2.70/(42,141) …
p243 1.2.82/(45,150); a future constants edit that would silently
refuse genuine baselines answers a RED row). TDD: the Wave C pin
file `tests/scripts/test_substrate_tools_env_resolution_pr4.py`
(RED-first at HEAD proven against the pristine copies: the
setdefault blocks answered there) + the C3 guard pin + the C4 rows.

**The definitive run's own live finds (repaired in-step, pinned).**
F2a — **the p215 loader's env-leak**: `_load_dsn_module`'s finally
arm restored the MUTATED env snapshot, leaking `TEST_PG_HOST=10.0.0.9`
into the process env for every LATER test — inert while the knob's
consumers were import-time constants, LIVE the day the PR-4 runtime
seams landed (the leaked host flowed into the p244 machinery's psql
argv; the connection timed out; a2/a7 failed mid-suite and passed
standalone — the order-dependence was the tell). Repaired (the
ORIGINAL snapshot restored) + pinned in the parity file. The
lint/annotation stragglers of the new pin files (E402/I001/F401/
TC002/TC003/UP037 — the seam imports hoisted into the top blocks,
the TYPE_CHECKING form, the quoted-annotation removals; the
S110 lane-fallback noqa on the compactor's resolver) and the mypy
tests-ratchet growth (+6 → 0; the ratchet holds 3428/3428).

**Wave D — the standing deliverables.** The five-shot screenshot set
PIL-verified 5/5 md5-unique (`login/dashboard/reports-p307.png` at
1280×720 + `p307-mobile-dashboard/nav-open.png` at 375×812 — the
daemon-viewport carry-over class caught and re-captured); the
`.env.example` zero-drift sweep; the PR-4 merge gate #7 (the VPS
runbook's §6 host-patch table RETIRED at PR-4 + the CR-5 closure +
the fresh-DB-seam workaround closure); the backend Docker `test`
entry's seam family (TEST_PG_HOST=db + PGHOST=db + the throw-away
layer's postgresql-client — the contained suite rides the
sanctioned interface); the corpus re-pin AFTER the definitive
observation (below).

## §2 The gate matrix (the definitive runs)

The full-suite run #1 (the pre-re-pin baseline) answered 9 failed /
4790 passed — decomposed: the 3 poster-era pins (the re-pin-owed
class — the register's plan file advanced), the 6 genuine stragglers
(the lint/mypy classes above + the p244 a2/a7 order-dependent pair
the env-leak caused) — ALL fixed. Run #2 (the fresh-DB FIRST RUN —
the FIX-4 gate): the d1c/d1d pair green straight away on the
freshly recreated test database; the measured count **5223**
collected (the bare-pytest collection lesson: a bare invocation
collects `apps/*/tests/test_*.py` TOO — ~424 tests a `pytest
tests/` invocation misses; the canonical battery is the BARE one).
The corpus re-pin (the manifest 5223/1394/86/**6703** + the P307
note + `session_621`; the runner expect-lines ×3; the version cells
3.128.0 → 3.129.0 (AGENTS/PAD/CHANGELOG); ledgersg_SKILL 2.83.0 +
project_state; CLAUDE 2.193.0; the README badge + rows; the
poster's cells + sprint label + plan links + meta description; the
API guide's P307 Addendum + the Last Updated line; DEPLOYMENT's §7
expect line; TESTING.md; the docker family's count rows + the
z-sandbox SKILL wave label + the z-summary session pointer; the
Hostinger targets + the p110 arithmetic; the PAD/AGENTS Total
Passing rows; the dev-sandbox SKILL's P307 notes at the ladder
top). Run #3 surfaced the last 5 re-pin-owed rows (the p159/p216
Total Passing rows, the p191 poster meta, the p235 z-summary
pointer + wave label) — all fixed. **Run #4: the clean definitive
run — 5223/5223 zero-skip zero-fail.**

vitest **1394/1394** (169 files); e2e **86/86** (the isolated
minted-credentials runner, the E2E_BACKEND_LOG seam honored — the
forced-reset corpus leg needed the conventional
`runserver 127.0.0.1:8000` bind form, restarted, 86 passed); tsc 0;
eslint 0; npm audit 0 high (both modes); ruff ×3 0; mypy 0/0 +
3428/3428 (tests); warnings-ratchet 0/0; schema-parity PARITY ×11;
rls_smoke 17/17; census 48/158 both DBs (no rung — v1.2.101 HOLDS);
the durable eyJ sweep → zero live literals; screenshots
PIL-verified; the seam parity — the canonical sandbox's suite green
with ZERO env exports (the byte-identical unset-env acceptance
rule) AND the sentinel honors (the parity pins). Badge **6703**
(5223+1394+86, recomputed from the observed trio).
