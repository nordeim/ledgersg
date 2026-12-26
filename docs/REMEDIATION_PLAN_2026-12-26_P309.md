# REMEDIATION PLAN — P309 (2026-12-26, session 627): the gate's own scope completion

The wave's shape: the P308 register's own blind-spot rows come due.
The standing register named them exactly — "the AST gate's scope
rows (the scripts/ tree …; the env-read exemption can swallow a
DSN-shaped default; the bin FILE form outside the default position)
and the f-string DSN blind spot" — and this wave implements each
one at its measured shape. The fresh-eyes subagent audit over the
P308 changeset `08b15dd4` (13 findings re-verified at source)
adds the pin family's own residue: **the multiplicity doctrine**
(F-1 — the p224 "×2" pin asserts membership only: two
byte-identical fragments, one `fragment in src` assert — a
single-site re-vert of either p224 site passes the pin silently,
so the "a re-vert of ANY seam'd site answers a RED row" sentence
is stronger than the pin can prove), **the Hostinger arithmetic
fossil** (F-2 — `ledgersg-hostinger-vps-deployment_SKILL.md:562`
reads `5222 passed + this 1 = 5233/5233`: the P308 blanket
replace moved the total and the `P245→P308` label but not the
summand — the exact fossil class the wave's own blanket-replace
hazard lesson teaches, un-pinned, recurring), and **the substrate
contingency pin's fallback divergence** (F-3 — the pin expects
`rows.get("DB_HOST", "127.0.0.1")` while `development.py`'s own
default is `localhost`: a `.env` that exists yet omits `DB_HOST`
false-REDs the pin on correct behavior).

The measured shapes this wave rides (every row swept this
session before planning):

- **the bin FILE form** — the live inventory is exactly four
  surfaces: `test_rung_v1_2_100_p294.py:272` (the `or`-arm — a
  bare file literal OUTSIDE any default position, the offender
  class), `test_apply_family_alignment_p295.py:98/131` (the
  env-read default position — the sanctioned env-first class),
  `test_docker_backend_stack_p110.py:179` (ALLOWED, the V-8
  verified class) and `test_era_pre_flight_p306.py:279`
  (ALLOWED, inert fakes). The gate's proposed rule 5 (a string
  Constant that is the sandbox bin dir + "/" prefix) was probed
  statically against HEAD: **exactly one offender — p294:272**.
- **the f-string DSN blind spot** — the tests tree's JoinedStr
  `host=` inventory is exactly two sanctioned sites:
  `tests/test_db_conn.py:93` (the app-lane diagnostic, its own
  pin's sanctioned example) and
  `tests/security/test_pg_seam_parity_pr4.py:117` (the pin's own
  assertion `f"host={SENTINEL_HOST} "`). No un-sanctioned site
  exists today; the blind spot's remedy is the containment pin
  (a new f-string DSN site answers RED until seamed or
  justified).
- **the scripts/ tree** — 29 `os.environ.get("PGHOST", ...)`
  fallback sites across 24 scripts, every one the canonical
  loopback `127.0.0.1`, zero non-loopback: the app's own
  defaults, byte-uniform. The remedy is the doctrine pin (the
  family's value-coherence), NOT a gate-scope extension — the
  register's own distinction ("a different class with a
  different remedy") made standing.
- **the env-read exemption** — the DSN-shaped-default swallow
  is latent only (zero live instances: the only `host=`-adjacent
  env-read default in the tree is p288's bare-host form, still
  sanctioned). The narrowing is doctrine, no live behavior
  changes.

## §0 The validation pass (every row re-checked at HEAD before planning)

### The environment (the ninth session, no recycle)

The workspace held: `git pull` brought exactly one file — the
owner's `docs/session_626.md` (the P308 completion log, no code
change; commit `6cd137dd`). P308 verified complete at `08b15dd4`;
the P308 plan's §0/§1/§2 rows re-checked at the worklog's own
paragraph (all done, the register's standing rows all
owner-side/ruling-bound). NO new audit reports landed after the
2026-12-23 set (the newest docs by mtime/git are session_626
itself); the newest actual input is the P308 changeset itself,
audited fresh this wave. The environment: PG green on arrival
(the mildest recycle class did NOT repeat — `pg_serial`/
`pg_snapshots` intact this session), Redis `+PONG` from its
rootless tree, both dev servers green (API `/health/`
`healthy`/`connected`; web 307 login redirect; the demo pair
`demo@ledgersg.sg`/`demo1234pass` answers login 200). **Census
48/158 on BOTH databases** (the canonical `_ERA_CENSUS_SQL`
verbatim). **Baseline pytest: 5233 passed / 0 failed / 0
skipped** (8:04, zero-skip suite green at HEAD). The register
re-validation: the standing rows all owner-side (branch
protection rate-limited — the posture assumed HELD; z-mirror
owner-side, no upstream feedback this session — the row stays
untouched; Django 6.1 the standing skip).

### The fresh-eyes P308 changeset audit (the standing mandate's channel 1)

A dedicated subagent over `08b15dd4` (36 files), returned 7
findings; this session personally re-verified every load-bearing
one at source:

| ID | The finding | This session's verification at source |
|---|---|---|
| F-1 [MED] | The p224 "×2" pin enforces membership, not multiplicity — two byte-identical fragments, one `in src` assert; a single-site re-vert passes | Read `test_pg_seam_completeness_p308.py:66-77,135-142`: confirmed — the two entries are byte-identical; p224 carries exactly 2 occurrences (lines 215/255); the assert is membership-only. **Confirmed** |
| F-2 [MED] | The Hostinger SKILL's arithmetic row: `5222 passed + this 1 = 5233/5233` — internally inconsistent (5222+1=5223); the P308 blanket-replace moved the total but not the summand; un-pinned, the P302-F6 fossil class recurring | Read `ledgersg-hostinger-vps-deployment_SKILL.md:562`: confirmed — `5222 passed + this 1 = 5233/5233`; the correct summand is 5232. **Confirmed** |
| F-3 [LOW-MED] | The substrate contingency pin expects `rows.get("DB_HOST", "127.0.0.1")` while `development.py`'s default is `localhost` — a `.env` omitting `DB_HOST` false-REDs the pin | Read the pin body (:264-267) and `development.py:88` (`config("DB_HOST", default="localhost")`): confirmed — the contingency divergence is real; inert in the sandbox (`.env` carries the row). **Confirmed** |
| F-4 [LOW] | The empty-knob doctrine stops at `TEST_PG_HOST`: an ambient exported-empty `PGHOST=""` survives `setdefault` untouched (only absent keys are filled) — the spawned scripts get the socket-dir retarget the doctrine forbids | Read the three `_env()` bodies (p285:68/p286:68/p287:64): `setdefault` never overwrites a present key. The spawn-side readers confirmed (`_stamp_schema_rung.py:110`, `_rung_pre_flight.py:119/133`). **Confirmed — the doctrine-spirit residue, riding this wave as the normalization rider** |
| F-5 [INFO] | The gate's exemption slice `args[1:]` exempts nothing for seam calls (the fallback IS `args[0]`) while the docstring calls the seam-call fallbacks "sanctioned exemptions" — a docstring-vs-code mismatch, latent today | Read `_single_pass_maps` (:184-187) vs the docstring (:42-47): confirmed — the mismatch is real, and becomes load-bearing the moment rule 5 lands (a `psql_binary(<file literal>)` fallback would be flagged without the exemption fix). **Confirmed — riding this wave as A2** |
| F-6 [INFO] | Rule 4's shape is narrower than the abstract (direct assignment, keyword forms, non-loopback hosts not flagged) — the honestly-registered F-4 blind-spot row | Static re-run of the gate at HEAD: 0 offenders, no false positives. The register's own row — stands. **Noted** |
| F-7 [INFO] | The parse guard covers `SyntaxError` only — a `UnicodeDecodeError` from `read_text` would still crash | Read the guard (:215-225): confirmed — the guard's claim as stated holds for SyntaxError; the UnicodeDecodeError lane is registered, not implemented (a binary-garbage tests file is outside the doctrine's own threat model). **Noted — registered** |

**The verdict: the P308 changeset HOLDS behaviorally** (the
auditor's own verdict — every load-bearing code claim verified;
the residue is honesty-of-coverage/corpus items, exactly this
wave's input).

### The mobile-nav 11-point probe EXECUTED PRE-CHANGE (the standing deliverable)

**11/11 — the 76th consecutive no-Tailwind-v4-bug proof**, live
at 375×812 through the real UI login on the freshly minted pair
`p309probe…@ledgersg.sg` (the register/verify-email/confirm
ceremony with the outbox's newest token — the single-use
revocation honored; the 12-char minimum password doctrine
observed). The 11 points: the hamburger aria-expanded flip, the
8-link drawer + logo, the computed `transition-property:
transform, translate, visibility` (the ASIDE), the live drawer
contract (transform=none, visibility=visible), the Reports link
navigation with auto-close to `/reports/`, Escape, the backdrop
coordinate click at edge coords (370,405), the X button ("Close
navigation"), the drawer's closed-rest `visibility=hidden`, the
backdrop unmounted-after-close (no live fixed overlay), zero
console/page errors — `agent-browser errors` empty.

## §1 The waves (every change validated against the codebase first)

### Wave A — the gate's rule 5 + the exemption's own doctrine + the p294 adoption (the bin FILE form row)

**A1 — rule 5 (the bin FILE form outside the sanctioned
positions)**: the gate `test_no_unseamed_host_literals_pr4.py`
gains the fifth DB-reach rule: a string Constant whose value
starts with the sandbox bin dir + "/" (`SANDBOX_BIN_DIR + "/"`)
is flagged unless exempt or ALLOWED — the psql binary FILE form
(the `…/17/bin/psql` class) that rule 2's exact-DIR match never
saw. **RED-first: the rule-5 probe executed statically at HEAD
answers exactly one offender — p294:272's or-arm** (the probe
replicated the gate's own single-pass maps + the proposed rule;
the offender set verified this session, §0). The single-pass
O(n) walk is preserved (rule 5's check rides the existing
per-constant classification — `value.startswith(BIN_FILE_PREFIX)`).

**A2 — the exemption's own doctrine (the audit's F-5, the
load-bearing prerequisite)**: the seam-call exemption extends to
the fallback argument — for seam calls
(`pg_test_host`/`psql_binary`/`require_psql`) the exemption
covers the Constant `args[0:]` (the fallback IS the first
argument; the env-read form keeps `args[1:]` — the env var NAME
is `args[0]`). The docstring's "the seam's own fallbacks" claim
becomes code-true, and the A3 fix's fallback literal wears the
sanctioned shape. **The env-read narrowing rider** (the
registered row): an env-read default matching the DSN shape
(`DSN_HOST_RE`) is NOT exempted — the exemption narrows to the
bare-host forms; the DSN-shaped-default swallow lane closes
(latent only — zero live instances, verified §0).

**A3 — p294's or-arm rides the seam**: the

```python
psql_bin = os.environ.get("PG_BIN") or (
    "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
)
```

becomes

```python
psql_bin = _pg_seams.psql_binary(
    "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
)
```

(`tests/security/test_rung_v1_2_100_p294.py:~267-272` — the file
gains the `_pg_seams` import; the skip guard `if not
Path(psql_bin).exists()` stays). The parity: unset knobs → the
same sandbox psql FILE byte-identical (no psql on this PATH —
verified; PGBIN_PSQL/PG_BIN unset → the fallback verbatim);
`PG_BIN` exported → the dual-tolerance the `or`-arm never had
(the p294/L-1b file-shape verbatim, the dir-shape + "/psql"); the
knob precedence widens (PGBIN_PSQL → PG_BIN → PATH → fallback —
the seam family's own contract). The test's own role (the
binary-path convention drill — `env["PG_BIN"] = psql_bin` over
the p286/p288 machinery) is unchanged: the resolution of a psql
FILE is what the drill consumes.

**TDD (RED-first)**: the gate test at HEAD + rule 5 = the RED
(observed §0 — one offender row naming p294:272); GREEN after
A2+A3. The gate's docstring gains rule 5's paragraph and the
exemption paragraph's re-aim.

### Wave B — the blind-spot containment pins (the f-string row + the scripts/ doctrine row)

**B1 — the f-string DSN containment pin**: in the new
`tests/security/test_pg_seam_scope_p309.py` — the pin walks the
tests tree's AST, collects every `ast.JoinedStr` carrying a
Constant part with a `host=` prefix-class shape, and asserts the
inventory is EXACTLY the sanctioned set (the two sites measured
§0: `test_db_conn.py`'s app-lane diagnostic + the parity pin's
own `f"host={SENTINEL_HOST} "` assertion). A NEW f-string DSN
construction site answers a RED row naming the file — the blind
spot (invisible to all four rules) becomes a standing containment
contract: the author must seam it or register its sanction.

**B2 — the scripts/ PGHOST family doctrine pin**: the same pin
file — the pin walks `scripts/**/*.py` (the repo root's scripts
tree, NOT the backend tests tree), collects every
`os.environ.get("PGHOST", <default>)` fallback Constant, and
asserts (a) every fallback is exactly the canonical loopback
`"127.0.0.1"` (the family's value-coherence — zero non-loopback
fallbacks, the 29-site family measured §0), and (b) the family
exists (≥ 1 site — the spawned-script contract's own baseline).
The doctrine is registered in the pin's docstring: the scripts
tree's loopback fallbacks are the APP's own defaults (the
spawned-script lane the seam family feeds via the PGHOST env
dict), NOT test fixtures — the gate's scope stays the tests
tree by the PR-4's own design; the pin holds the family's
coherence so a drifted fallback (a stray `localhost`, a
typo'd `127.0.0.2`) answers RED.

### Wave C — the pin family's own strength + the posture rider (F-1 + F-3 + F-4)

**C1 — the multiplicity doctrine (F-1)**: the
`CALL_SITE_PINS` table in `test_pg_seam_completeness_p308.py`
becomes `(file, fragment, expected_count)` — the assert body
becomes `src.count(fragment) == expected_count`. The p224 pair
collapses to ONE entry with `expected_count=2` (the two sites'
fragments are byte-identical); the p306-t7 and p245 entries carry
`expected_count=1`. "A re-vert of ANY seam'd site answers a RED
row" becomes literally true: a single-site re-vert drops the
count to 1 → RED. GREEN at HEAD by design (p224 carries exactly
2); RED-provable against a locally re-verted copy (the probe
executed in-step: one occurrence commented out → the count
answers 1 → RED).

**C2 — the substrate contingency alignment (F-3)**: the pin's
expected fallback `rows.get("DB_HOST", "127.0.0.1")` becomes
`rows.get("DB_HOST", "localhost")` — the development settings'
own default (`development.py:88`), the contingency the pin's
own docstring documents (a `.env` omitting `DB_HOST` answers the
dev defaults `localhost`/`ledgersg_dev`). The false-RED lane
closes; the pin stays GREEN in the canonical sandbox (`.env`
carries `DB_HOST=127.0.0.1`).

**C3 — the empty-PGHOST ambient normalization (F-4, the
posture rider)**: the three `_env()` helpers (p285:68 /
p286:68 / p287:64) gain the normalization guard after the
setdefault —

```python
env.setdefault("PGHOST", _pg_seams.pg_test_host())
if not env.get("PGHOST", "").strip():
    env["PGHOST"] = _pg_seams.pg_test_host()
```

— an ambient exported-EMPTY `PGHOST` (present-but-empty survives
`setdefault`) normalizes to the seam value exactly like the
`TEST_PG_HOST` empty-knob doctrine (P308/Wave C): never the
libpq socket-dir silent retarget on the spawn lane. A genuinely
exported `PGHOST` still wins (the knob's contract unchanged for
every useful value). **RED-first pin in the p309 file**: the
three `_env()` bodies executed with a monkeypatched ambient
`PGHOST=""` must answer the seam value — RED at HEAD (the
setdefault leaves `""` in place), GREEN after C3.

### Wave D — the corpus rows (F-2 + the Hostinger arithmetic pin)

**D1 — the fossil correction (F-2)**:
`ledgersg-hostinger-vps-deployment_SKILL.md:562` — the summand
`5222 passed + this 1 = 5233/5233` becomes `5232 passed + this
1 = 5233/5233` (the row's own parenthetical asserts the summand
re-derives with every wave — now it does).

**D2 — the Hostinger arithmetic-coherence pin**: the corpus-pin
gate `test_corpus_pins_p228.py` gains the pin: the Hostinger
SKILL's arithmetic row (the `# → NNNN passed + this 1 = <total>`
line) must satisfy `NNNN + 1 == the manifest's backend count` —
the row is read from the manifest (the single source of truth),
so the next blanket-replace fossil answers RED at the corpus-pin
gate itself. The p228 file's docstring gains the row's rationale
(the P302-F6 fossil class, recurring twice — now pinned).

### Wave E — the standing deliverables + the corpus re-pin

**E1 — the standing deliverables**: the five-shot screenshot set
under `docs/screenshots/` (PIL-verify + md5-unique; the login
shot after cookies clear; three desktop 1280×720 + two mobile
375×812, the P307/P308 naming convention); the `.env.example`
zero-drift sweep (verified standing in §0 — the 828-row root
index + the web keys); the vitest + playwright suites re-verified
green via the established lanes (no config churn — the standing
instructed suites exist and run).

**E2 — the corpus re-pin AFTER the definitive runs** (a
COUNT-CHANGING wave: backend 5233 → the measured count, vitest
1394 (no web surface change — holds), e2e 86 (holds), badge
recomputed): the manifest note re-aimed to the P309 narrative +
`session_627`; the runner expect-lines ×3; the version cells
3.130.0 → 3.131.0; ledgersg_SKILL 2.84.0 → 2.85.0; CLAUDE
2.194.0 → 2.195.0; the CHANGELOG 3.131.0 entry; the API guide's
P309 Addendum; the poster's count cells + sprint label + plan
links; the docker family's count rows; the Hostinger targets +
the arithmetic label `P245→P308` → `P245→P309`; DEPLOYMENT's
expect line; TESTING.md; the dev-sandbox SKILL's P309 notes;
`worklog.md` + `docs/session_627.md` + `docs/session_628.md`.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the measured count
**zero-skip** (5233 + the wave's new pins [the f-string
containment pin, the scripts doctrine pin, the empty-PGHOST pin,
the Hostinger arithmetic pin — +4 expected], the gate itself
RED-first where the tree answers RED: rule 5 answers the one
p294 offender at HEAD; the Hostinger arithmetic pin answers RED
at the fossil row; the empty-PGHOST pin answers RED at the
setdefault-only bodies — every RED observed before its fix);
vitest **1394** (no web surface change); e2e **86/86** (the
canonical isolated runner); `tsc --noEmit` 0; `eslint` 0; `npm
audit` 0 high (both modes); `make lint` ×3 0; `make lint-mypy`
0/0 + the tests ratchet re-measured (the new pin file annotated);
`make warnings-ratchet` 0/0; census **48/158 both DBs** (NO rung
— v1.2.101 HOLDS); `make schema-parity` PARITY ×11; the durable
eyJ sweep → zero live literals; screenshots PIL-verified; **the
seam parity** — the canonical sandbox's suite green with ZERO
env exports; badge recomputed from the observed trio; rls_smoke
17/17 (the conventional app-role lane).

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The scripts/ tree stays OUT of the gate's scope — the
   doctrine pin instead** (the register's own distinction made
   standing): the scripts' loopback fallbacks are the app's own
   defaults (the spawned-script contract the seam feeds), not
   test fixtures; a gate extension would flag legitimate app
   code. The value-coherence pin (B2) is the right remedy —
   the family's unity is the invariant that matters.
2. **The env-first default-position bin FILE stays sanctioned**
   (p295's class) — the register's own wording ("the bin FILE
   form OUTSIDE the default position") draws the line; rule 5
   honors it via the env-read exemption. The p294 or-arm (no
   default position) is the offender — the only rule-5 RED.
3. **The seam-call fallback exemption (A2) is a prerequisite,
   not a weakening** — the docstring already claims it; the code
   now matches. The never-weaken doctrine holds: the exemption
   widens exactly one arg-position for three named seam calls,
   while the env-read exemption NARROWS (the DSN-shaped swallow
   lane closes) in the same changeset.
4. **The p294 or-arm rides `psql_binary`, not a composed
   constant** — the honest form (a seam call with an exempted
   fallback), never the composition laundering
   (`SANDBOX_PGBIN_DEFAULT + "/psql"` as a BinOp — a constant
   in disguise).
5. **The Hostinger arithmetic pin reads the manifest, not a
   literal** — the row's summand is derived from the live
   backend count so the pin survives future re-pins without
   itself becoming a stale cell.
6. **Django 6.1 stays skipped; z-mirror stays owner-side (no
   feedback received — the row untouched); the dev/demo env
   warnings stay ignored by design; the AgentMail credentials
   stay staged by design.**
