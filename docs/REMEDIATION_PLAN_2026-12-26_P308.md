# REMEDIATION PLAN — P308 (2026-12-26, session 624): the seam family's own completeness

The wave's shape: a **fresh-eyes convergence wave** — the standing
mandate's channel 1 (a dedicated subagent audit over the P307
changeset `b9e2e0d7`) returned 13 findings; every load-bearing one
verified at source this session. The wave's three named rows: **the
env-dict lane joins the seam** (the audit's F-2 — the p285/p286/p287
machinery files' `env.setdefault("PGHOST", "127.0.0.1")` is the
seam family's own last hardcoded lane: with `TEST_PG_HOST`
exported, the direct psql argv rides the seam while every SPAWNED
script (`_stamp_schema_rung.py`, the apply family — all reading
`os.environ.get("PGHOST", ...)`) still dials loopback — the
split-brain), **the pins the annotations already claim** (F-1/F-5 —
the AST gate's ALLOWED annotation asserts a p306-t7 sentinel pin
that does not exist, and 3 of the 7 DSN sites ride the seam with no
parity pin: a re-vert of any of them passes the whole battery
today), and **the posture robustness** (F-3 — the new
loader-hygiene pin false-REDs under the EXPORT posture the seam
exists to serve: the docker `stack_test` and the z-mirror runner
both export `TEST_PG_HOST`, and the pin's `before.pop()` would
accuse the repaired loader of leaking the ambient value it correctly
restored).

Plus the riders: the pre-existing straggler the wave's doctrine
exposed (F-7 — `tests/test_db_conn.py`'s `load_env()` writes every
`.env` row into the process env with NO restore, the exact F2a leak
class fixed in p215 last wave, missed here: it even plants
`DB_NAME=ledgersg_dev` mid-session, the P62/BE-C1 hazard shape),
the helper's own edge doctrine (F-8 — an exported-EMPTY
`TEST_PG_HOST` answers `""` and silently retargets the DSN to the
libpq socket-dir default; `require_psql` corrupts a file-shaped
default), the substrate tools' `.env` contingency pin (F-6), and
the corpus label corrections (F-9/F-10 — the "+7 parity/+13
value-pins" narrative buckets are actually **+6/+14** (the total
+39 is exact); the docker family's refresh summary still
attributes the 5223 count to the P306 wave).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The environment (survived this time — the eighth session, no recycle)

The workspace held: the repo at HEAD `25d9b06e` (the owner's
`docs/session_623.md` commit — the ONLY landing after P307's
`b9e2e0d7`; verified `git pull` brought exactly that one file),
the venv, node_modules, and the PG data dir (the recycle damage
class repeated in its mildest form: `pg_serial`/`pg_snapshots`
empty subdirs re-created before `pg_ctl` would start — the
timezonesets/`Default` file SURVIVED, the P307 C3 guard's own
class did not repeat). Redis re-launched from its rootless tree
(`+PONG`). Both dev servers green on arrival (API `/health/`
`healthy`/`connected`; web 307 login redirect; the demo pair
`demo@ledgersg.sg` answers login 200 — the substrate intact).
**Census 48/158 on BOTH databases** (the canonical 7-schema
filtered form — the era family's own `_ERA_CENSUS_SQL` verbatim;
an ad-hoc schema list answers 36 on the test DB, the known
false-reading class documented in session_623). git log verified:
P307 (`b9e2e0d7`) + the owner's session log — **no new audit
reports landed after the 2026-12-23 set** (the newest docs by
mtime/git are session_623 itself); the standing prompt's "new set
of independent audit reports" is the standing template language —
the newest actual input is the P307 changeset itself, audited
fresh this wave.

### The fresh-eyes P307 changeset audit (the standing mandate's channel 1)

A dedicated subagent over `b9e2e0d7` (50 files), returned 13
findings; this session personally re-verified every load-bearing
one at source:

| ID | The finding | This session's verification at source |
|---|---|---|
| F-1 [HIGH] | The gate's ALLOWED annotation claims a p306-t7 sentinel pin that does not exist | `rg p306\|pre_flight` over `test_pg_seam_parity_pr4.py` → zero hits; `DSN_FILES` pinned to exactly the 4 module-const files. **Confirmed — the documented protection is not there** |
| F-2 [MED-HIGH] | The PGHOST env-dict lane: `env.setdefault("PGHOST", "127.0.0.1")` in p285:64/p286:64/p287:60 | Read all three `_env()` bodies: `env = dict(os.environ)` + `setdefault("PGUSER")` + the literal `setdefault("PGHOST", "127.0.0.1")`. The spawned-script lane (`scripts/_rung_pre_flight.py:119/133` reads `os.environ.get("PGHOST", ...)`). **Confirmed — the split-brain is real** |
| F-3 [MED] | The hygiene pin false-REDs under the export posture | Read the pin body: `before.pop("TEST_PG_HOST", None)` + `assert "TEST_PG_HOST" not in after`. Under docker `stack_test` (`-e TEST_PG_HOST=db`) or the z-mirror runner (`TEST_PG_HOST=127.0.0.1`) the repaired loader correctly restores the ambient value → the pin's first assert FAILS. **Confirmed — a false-RED the next contained run trips** |
| F-5 [MED] | p224 ×2 + p245 DSN sites have no parity pin | `DSN_FILES` covers exactly p226/p227/p236/p244. **Confirmed** |
| F-7 [LOW-MED] | `tests/test_db_conn.py`: `load_env()` leaks (no restore) + a live psycopg DSN f-string + `sys.exit(1)` mid-test | Read the full file: `os.environ[key] = value` with no snapshot/restore; `conn_info = f"... host={db_host} ..."` with `os.getenv("DB_HOST", "localhost")`; `sys.exit(1)` ×3 inside `test_database_connection`. **Confirmed — the pre-existing F2a-class leak** |
| F-8 [LOW] | Empty-string knob semantics: exported-empty `TEST_PG_HOST` → `""` (socket-dir retarget); `require_psql` corrupts a file-shaped default | Read `_pg_seams.py`: `os.environ.get("TEST_PG_HOST", fallback)` returns `""` for the exported-empty lane; `psql_binary` treats empty as unset (truthiness); `require_psql` unconditionally joins `Path(default)/"psql"`. **Confirmed — the asymmetry is real** |
| F-9 [LOW] | The "+7 parity / +13 value-pins" narrative buckets are actually +6/+14 | Collected the actual test counts (the parity file's class bodies) and re-read the five surfaces: README:112 + README:1311, worklog:3, session_622:73-74, DEPLOYMENT.md:1238 (CHANGELOG 3.129.0 already carries the correct "(+14)"). **Confirmed — 5 surfaces carry the mislabels; the +39 total is exact** |
| F-10 [LOW] | The docker family's stale attribution: `z_sandbox_last_refresh_summary.md:82` still names the P306 wave's +41 arithmetic for the 5223 count; the z-sandbox SKILL:41-46 parenthetical still describes P306's content | Read both passages. **Confirmed** |
| F-4 [MED] | The gate's rule/scope gaps (scripts/ tree unscanned; the env-read exemption can swallow a DSN-shaped default; the bin FILE form; ast.parse crash) | Read the gate's full body: scope is `tests/**/*.py` only; the exemption keys on call identity (args[1:]); rule 2 is the exact bin-DIR literal; `ast.parse` un-guarded. **Registered — the env-dict rule lands this wave (with F-2); the remaining scope gaps are registered rows** |
| F-6 [MED] | FIX-5's byte-parity is `.env`-contingent: the sandbox `.env` (`DB_HOST=127.0.0.1`) reproduces the old setdefaults; a fresh checkout without `.env` answers the dev settings' own defaults (`localhost`) | Read `config/settings/development.py` defaults vs the `.env` coordinates. **Confirmed — deliberate doctrine, contingency unpinned** |
| F-11/F-12/F-13 [INFO] | README has no version cell (by design); p263's module-level `require_psql` → collection-time skip on a psql-less host (the p294/p295 doctrine); the `or str(PSQL)` dead arm | Noted — no action |

**The verdict: the P307 changeset HOLDS behaviorally** (the
auditor verified the unset-env byte-parity against pristine
copies, the leak repair, the fixture swap, the corpus totals
5223/1394/86/6703). The residue is the seam family's own
completeness — exactly this wave's input.

### The register re-validation (channel 3)

The standing rows after P307 re-read at the worklog's own
paragraph: the owner-side revocation family (branch protection
RATE-LIMITED again this session — the thirteenth-consecutive
posture assumed HELD, no action either way), the tax-owner ruling
family, FIN-01 netting (owner-ruling-bound, "never blind-fixed"),
OPS-01 pagination, BCRS, SB-I, S-L2, the step-up sid alignment,
the org-FK family, the p243 family's raw env-honour, the parity
gate's fixed scratch name + hardcoded census ratchet + the D3
views-dimension latent, A2 status-blind membership, the dropped
VERBOSITY belt, the CI-lane follow-ups, D1's ledger COMMENT
(rung-bound), D2's mint family boundary, the t3 header coupling,
the certification-copy phrasing note, the pre-existing stale cells
(the N-3 doctrine class), the loose `isdigit()` sites, the
`.before` hygiene file (owner-bound to CON-C1), the `apply_p244`
fresh-re-load posture, Django 6.1 (the standing skip), z-mirror
(owner-side — **no upstream feedback received this session; the
row stays untouched**). The durable eyJ sweep: only
detection-pattern documentation strings (CHANGELOG/P301-plan/the
register's own rows; `docs/archive/` answers zero live literals —
the P300/P301 redaction holds). The `.env.example` zero-drift
sweep: the 48-row backend file + the web keys + the root index all
standing. The vitest + playwright configs standing (no churn — the
instructed suites exist and run; re-verified in the definitive
runs).

**The mobile-nav 11-point probe EXECUTED PRE-CHANGE** (the
standing deliverable, the **75th consecutive** no-Tailwind-v4-bug
proof — 11/11 live at 375×812 through the real UI login on the
freshly minted pair `probe…@ledgersg.sg` with the
register/verify-email/confirm ceremony (the outbox's newest token
— the single-use revocation honored); the 11 points: the hamburger
aria-expanded flip, the 8-link drawer + logo, the computed
`transition-property: transform, translate, visibility` (the
ASIDE), the live drawer contract (transform=none,
visibility=visible), the Reports link navigation with auto-close
to `/reports/`, Escape, the backdrop coordinate click at edge
coords (370,405), the X button ("Close navigation"), the drawer's
closed-rest `visibility=hidden`, the backdrop unmounted-after-close
(no live fixed overlay), zero console/page errors — `agent-browser
errors` empty, the console log all info/log).

## §1 The waves (every change validated against the codebase first)

### Wave A — the env-dict lane joins the seam (the audit's F-2 + the gate's rule 4)

**A1 — the seam'd PGHOST default**: the three machinery files'
`_env()` helpers change

```python
env.setdefault("PGHOST", "127.0.0.1")
```
to
```python
env.setdefault("PGHOST", _pg_seams.pg_test_host())
```

(`tests/security/test_migration_machinery_p285.py:64`,
`test_migration_machinery_tail_p286.py:64`,
`test_migration_machinery_visibility_p287.py:60` — all three
already import `_pg_seams` for their `-h` argv sites.) The parity:
unset → `127.0.0.1` byte-identical (the fallback);
`TEST_PG_HOST=<host>` → the spawned era/stamper scripts see the
same host the direct psql argv already dials (the split-brain
closed). The knob name stays `PGHOST` for the spawned scripts'
own contract (they read `PGHOST`, not `TEST_PG_HOST` — the env
DICT is the hand-off surface; the seam's knob feeds the dict).

**A2 — the gate's rule 4 (the env-dict host default)**: the AST
gate `test_no_unseamed_host_literals_pr4.py` gains the fourth
DB-reach rule: a string Constant that is the SECOND argument of a
`.setdefault(...)` call whose FIRST argument is the host-family
knob name (`PGHOST`/`PGHOSTADDR`) is flagged unless exempt (the
seam-call exemption already covers `pg_test_host()` — a call, not
a Constant). The single-pass walk grows the pair in the same
traversal (O(n) preserved). **RED-first**: rule 4 run against
HEAD's pristine p285/p286/p287 copies answers exactly the three
sites; GREEN after A1.

**A3 — the gate's parse guard (F-4e rider)**: the `ast.parse`
call wraps in try/except SyntaxError — a future syntax-broken test
file answers an offender row naming the file (a clean verdict,
never a collection crash).

**TDD (RED-first)**: the new pin file
`tests/security/test_pg_seam_completeness_p308.py` —
- **t1 (RED)**: the three files' `_env()` PGHOST default rides
  the seam (source-truth: the exact
  `setdefault("PGHOST", _pg_seams.pg_test_host())` shape present
  in all three; RED at HEAD — the literal shape is there now);
- **t2**: the spawned-script contract holds — the three files
  carry no bare `setdefault("PGHOST", "127.0.0.1")` literal
  (source-truth, the inverse pin);
- **t3**: the gate itself carries rule 4 (the HOST_ENV_KNOBS
  register exists in the gate's source — the never-weaken
  doctrine's own pin).

### Wave B — the pins the annotations already claim (the audit's F-1 + F-5)

**B1 — the p306-t7 sentinel pin (F-1)**: the new class in the
p308 pin file — the t7 live call site
(`tests/security/test_era_pre_flight_p306.py:~294`) carries
`_pg_seams.pg_test_host()` (source-truth: the call-site's own
text; RED-provable against the pristine pre-P307 copy where the
site carried the `127.0.0.1` literal). The gate's ALLOWED
docstring for p306 is updated to name the pin that now exists (the
annotation's claim becomes true).

**B2 — the p224/p245 call-shape pins (F-5)**: the same class —
the two function-internal DSN construction sites in
`tests/invariants/test_journal_insert_seal_p224.py` (the
`_committed_probe` family, lines ~213/~251) and the one in
`tests/gst/test_settlement_cash_linkage_p245.py` (~114) carry
`pg_test_host(` in their construction (source-truth; RED-provable
against the pristine copies' hardcoded DSNs). A re-vert of any
seam'd site now answers a RED row — the battery's coverage hole
closed.

### Wave C — the posture robustness + the helper's own edges (F-3 + F-8 + F-6)

**C1 — the hygiene pin's posture fix (F-3)**: the existing
`test_the_p215_loader_restores_the_original_env` in
`test_pg_seam_parity_pr4.py` drops the `before.pop("TEST_PG_HOST",
None)` — the pin asserts `after == before` (the ORIGINAL snapshot,
ambient value included). The zero-export canonical sandbox sees
identical behavior; the docker/z-mirror export posture sees the
repaired loader's honest restore PASS (the false-RED class
closed). The leak-detection strength is unchanged: a loader that
restored the MUTATED env would still differ from `before`.

**C2 — the empty-knob doctrine (F-8)**: `_pg_seams.pg_test_host`
normalizes the exported-EMPTY lane to the fallback
(`value.strip()` guard — an exported empty/whitespace host is a
misconfiguration that must not silently retarget the DSN to the
libpq socket-dir default); `require_psql` passes a file-shaped
default verbatim (the `Path(default).is_file()` guard — the
dual-tolerance shape the psql_binary lane already carries). Pins
in the p308 file: empty `TEST_PG_HOST` → fallback; empty
`PGBIN_PSQL`/`PG_BIN` → the next resolution lane (already the
truthiness behavior — pinned now); `require_psql(<file>)` → the
file verbatim.

**C3 — the substrate tools' `.env` contingency pin (F-6)**: the
pin (in the p308 file) bootstraps the DEVELOPMENT settings exactly
as the three tools do (cleared `DB_*` env, the
`DJANGO_SETTINGS_MODULE=config.settings.development` bootstrap,
`django.setup()`) and asserts the resolved DATABASES coordinates
equal the sandbox `.env`'s own rows (`127.0.0.1`/`ledgersg_dev`/
`ledgersg`) — the four-surface parity (the three tools + the live
app resolve the SAME coordinates through the SAME decouple lane).
The contingency (a fresh checkout without `.env` answers the dev
defaults `localhost`/`ledgersg`) is documented in the pin's
docstring — the deliberate doctrine, now pinned + documented.

### Wave D — the pre-existing straggler + the corpus corrections + the standing deliverables (F-7 + F-9/F-10)

**D1 — `tests/test_db_conn.py`'s hygiene (F-7)**: the
`load_env()` helper becomes leak-free (the rows it plants are
restored in a `finally` — the F2a class fix), the failure paths
answer `pytest.fail(...)` instead of `sys.exit(1)` (a mid-test
exit kills the whole session), and the file's role (an APP-lane
live diagnostic resolving `DB_HOST` through the app's own lane) is
documented in its docstring. Pins in the p308 file: the leak-free
probe (a sentinel `.env` row planted then restored) + the
exit-contract source-truth pin (no `sys.exit` inside a test
function). The file's DSN stays app-lane (DB_HOST — the diagnostic
checks the app's own coordinates, not a test fixture's); the
gate's f-string blind spot is REGISTERED (the audit's F-4b class)
with this file as its own sanctioned example.

**D2 — the count-label corrections (F-9)**: the five surfaces
(README:112 + README:1311, worklog:3, session_622:73-74,
DEPLOYMENT.md:1238) correct the bucket labels to the measured
**+6 parity / +14 value-pins** (the +39 total unchanged,
5+6+2+12+14=39 — the arithmetic exact for the first time). The
docker family's stale attributions (F-10: the refresh summary's
P306 narrative + the z-sandbox SKILL's P306 parenthetical) are
re-aimed to the P307 narrative in the same pass.

**D3 — the standing deliverables**: the five-shot screenshot set
under `docs/screenshots/` (PIL-verify + md5-unique; the login shot
after cookies clear + reload; three desktop 1280×720 + two mobile
375×812, the P306/P307 naming convention); the `.env.example`
zero-drift sweep (verified standing in §0); the vitest + playwright
suites re-verified green via the established lanes; the corpus
re-pin AFTER the definitive runs (a COUNT-CHANGING wave: backend
5223 → the measured count, vitest 1394 (no web surface change),
e2e 86, badge recomputed; the manifest note re-aimed to the P308
narrative + `session_624`; the runner expect-lines ×3; the version
cells 3.129.0 → 3.130.0; ledgersg_SKILL 2.83.0 → 2.84.0; CLAUDE
2.193.0 → 2.194.0; the CHANGELOG 3.130.0 entry; the API guide's
P308 Addendum; the poster's count cells + sprint label; the docker
family's count rows; the Hostinger arithmetic label
`P245→P307` → `P245→P308`); `worklog.md` + `docs/session_624.md`
+ `docs/session_625.md`.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the measured count
**zero-skip** (5223 + the wave's new pins, RED-first where the
tree currently answers RED: the env-dict lane t1/t2, the
empty-knob pins, the diagnostic-hygiene pins; the protection pins
GREEN at HEAD by design — RED-proven against the pristine copies);
vitest **1394** (no web surface change); e2e **86/86** (the
canonical isolated runner); `tsc --noEmit` 0; `eslint` 0; `npm
audit` 0 high (both modes); `make lint` ×3 0; `make lint-mypy`
0/0 + the tests ratchet re-measured (the new pin file annotated);
`make warnings-ratchet` 0/0; census **48/158 both DBs** (no rung —
v1.2.101 HOLDS); `make schema-parity` PARITY ×11; the durable eyJ
sweep → zero live literals; screenshots PIL-verified; **the seam
parity** — the canonical sandbox's suite green with ZERO env
exports AND the sentinel honors (the exported lane proven by the
new pins); **the export-posture proof** — the hygiene pin green
under a synthetic exported `TEST_PG_HOST` (the F-3 fix's own
merge gate); badge recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The fresh-eyes findings land as THIS wave's rows** — the
   audit is the standing mandate's channel 1 output over the P307
   changeset; every load-bearing finding was personally
   re-verified at source (§0's table). The F-4 scope gaps
   (scripts/ tree unscanned, the exemption-vs-rule-3 interplay,
   the bin FILE form) are REGISTERED as standing rows, not
   implemented — the gate's scope is the tests tree by the
   PR-4's own design; extending it to `scripts/` is a doctrine
   decision for a future wave (the scripts tree's host literals
   are the app's own defaults, not test fixtures — a different
   class with a different remedy).
2. **The PGHOST lane rides `pg_test_host()`'s knob, not a new
   knob** — the env DICT is the hand-off surface to spawned
   scripts; one knob, one doctrine (TEST_PG_HOST feeds the dict;
   the spawned scripts' own PGHOST contract is unchanged).
3. **The empty-string normalization is a semantics change confined
   to the misconfiguration lane** — an exported-empty host knob
   is never a useful value; the parity doctrine (unset →
   byte-identical) is untouched. The change is pinned.
4. **`test_db_conn.py` stays app-lane (DB_HOST, not TEST_PG_HOST)**
   — the file's role is an app-coordinate diagnostic, not a test
   fixture; the fix is hygiene (leak-free, fail-not-exit), never
   a seam adoption that would change what the diagnostic
   measures.
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine) — the count-label corrections (D2) are in-step
   honesty fixes, not the re-pin; the re-pin moves with the
   measured count.
6. **Django 6.1 stays skipped; z-mirror stays owner-side (no
   feedback received — the row untouched); the dev/demo env
   warnings stay ignored by design; the AgentMail credentials
   stay staged by design.**
