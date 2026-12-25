# REMEDIATION PLAN — P306 (2026-12-26, session 618): the writer's own doctrine + the era's own gate

The wave's shape: a **two-doctrine wave** over the standing mandate's
two named inputs — the **P305 changeset self-audit** (the three
channels over commits `ac3d15be` + `056fd023`: a fresh-eyes subagent
pass + a personal source verification of every finding + the register
re-validation) whose headline residue is the E111 family's
**writer-side truncation escape** (the fresh-eyes F1 — the stamper's
own header read still captures the PREFIX), **and the CON-M2
FROM-version residual** (the P305-registered doctrine-class row —
the FROM-aware pre-flight design pass over the 13 era scripts, with
the adoption trap documented in the P305 plan §0 as the constraint
to honor: the naive shared-gate adoption would REFUSE genuine
pre-v1.2.83 baselines).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The environment (recovered from a FULL workspace reset — the sixth recycle's rebuild)

The recycle wiped the repo, the venv, node_modules, and Redis (the PG
data dir alone survived, partially — its EMPTY subdirectories
`pg_notify/pg_stat/pg_tblspc/pg_logical/{snapshots,mappings}` etc.
re-created before `pg_ctl` would start, **plus a NEW recycle-damage
class this session**: the `usr/share/postgresql/17/timezonesets/`
tree was PARTIALLY dropped — the alphabetically-first files survived
but `Default` (the file the server's own default
`timezone_abbreviations` reads) was gone, and the server answered
`FATAL: invalid value for parameter "timezone_abbreviations": "Default"`;
the recovery re-extracted the four debs over the root tree — the
setup script's P63/M2 guard checks the timezonesets DIRECTORY, so a
partial file loss inside it does not trigger the guard — REGISTERED
below as a script-hardening note). The rebuild: `setup_pg_z.sh`'s
recovery shape + `setup_leg_redis.sh` (Redis 7.2.5 from source, PING
→ +PONG) + `setup_leg_venv.sh` (Django 6.0.11) + `setup_leg_web.sh`
(npm install + chromium-1208 matching @playwright/test 1.58.2) + the
`.env` contract (DB_HOST=127.0.0.1) + `manage.py migrate` + both dev
servers (API health `healthy` + database `connected`; login 200 with
the demo pair `demo@ledgersg.sg` / the documented dev password —
the substrate's 137 users survived). **The census re-observed 48/158
on BOTH databases BEFORE any change** (the canonical 7-schema
filtered form — the P213 exclusions `django_%`/`auth_%`/
`token_blacklist_%`; the dev DB's unfiltered read 59 includes the
Django framework tables) — **the P305 baseline intact**. git fetch
answered ZERO commits behind: HEAD `056fd023` IS the owner's latest
(no new audit landing this round — the wave's audit inputs are the
P305 changeset self-audit + the standing register).

### The P305 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **F1 the WRITER-side truncation escape (the stamper's own header read)** | `scripts/_stamp_schema_rung.py:32` — `_header_version()` still carries the OLD truncating regex `Version:\s+(\d+\.\d+\.\d+)`: a hand-edited 4-part file header `'1.2.101.1'` truncates to `'1.2.101'`, PASSES `_is_canonical_triplet` (the truncated prefix IS canonical), and the ledger row is stamped with the PHANTOM truncated value — the exact class the P305 commit message claims completed ("the capture-side's own doctrine") but on the CHECK side only; the writer-side member was unmentioned | **REPRODUCED LIVE at source**: the pure-regex probe (the old pattern captures `'1.2.101'` from `'1.2.101.1'`) + the full read of `_header_version` → `_ordered_history_gate`'s boundary (the truncated value passes the canonical gate at `:188` and the UPSERT at `:409-416` stamps it) | **ACTIONABLE — Wave A** (the writer-side completion: the capture widens to the SAME full dotted-digit run `(\d+(?:\.\d+)*\.?)` AND the read boundary gains the canonical refusal — a non-canonical capture (4-part, 2-part, trailing-dot, Nd, leading-zero) answers the typed SystemExit naming the raw value, never a truncated stamp; the canonical capture is byte-identical — the live file's single header site verified) |
| **F2 the widened regex's first-match anchoring (latent, no live impact)** | the P305 widened capture matches the FIRST `Version:\s+\d+` site (1-group sites the OLD 3-group regex skipped — e.g. a comment `Version: 2026` earlier in a future file edition would now anchor the read and warn), and a trailing punctuation dot (`1.2.101.` where the dot is sentence punctuation) captures the dot | **Confirmed at source + by execution**: the live schema file carries exactly ONE `Version:` site (line 6, the canonical `1.2.101` — the box header form); the hypothetical dual-site probe: OLD skips the 1-group site, NEW matches `'2026'` | **ACTIONABLE as a pin rider** (Wave A carries a pin asserting the live schema file's header census: exactly ONE `Version:` site and it is the canonical triplet — the latent class pinned at zero behavior cost; a regex re-architecture (line-anchoring the read) is registered NOT done — the live form is repo-controlled and stamper-gated) |
| **F3 the "mobile-nav 17/17" stale-era label on the re-pinned status lines** | `AGENTS.md:10`, `README.md:121`, `Project_Architecture_Document.md:8` — the exact lines the P305 corpus re-pin rewrote (5143/6623/3.127.0/P305) still carry `mobile-nav 17/17` (the era-older 17-point probe form); the current-era probe is the 11-point one (the 72nd/73rd consecutive) | **Confirmed at source** (the three lines read; `rls_smoke 17/17` on the same lines is a DIFFERENT real gate that correctly stays) | **ACTIONABLE — rides Wave C's re-pin** (the mobile-nav cell re-aims to `11/11` on the three status lines — the count-bearing label moves with the count, the F7/P305 precedent) |
| F4 the CHANGELOG mechanism prose imprecision | the 3.127.0 entry's trailing-dot clause reads "the empty 4th part fails isdigit" — for `'1.2.101.'` the `len==3` clause short-circuits first (the split yields 4 parts); the isdigit-on-empty path belongs to the `'1.2.'` shape | **Confirmed at source** (the guard clauses traced) | **ACTIONABLE — rides Wave C** (the current-era entry's mechanism clause corrected in-step with the trail recorded — the living-truth surface, NOT era-locked history) |
| F5 the pre-existing stale cells (CLAUDE.md Version 2.192.0, AGENTS/PAD Last-Updated dates) | the registered N-3 doctrine class | Confirmed (the standing registration unchanged) | REGISTERED (the standing row — no action this wave) |
| F6 the `.abc`-shape capture naming (the warning names `'1.2.101.'` — a prefix-of-raw form for the unclaimed shape) | the direction is conservative (warn, never silent) | Confirmed | REGISTERED (informational — the unclaimed shape's naming precision rides the family's next doc-truth pass) |

**The fresh-eyes pass's clean dimensions, recorded**: the P305 regex
change verified behaviorally exact for ALL claimed shapes (the
subagent EXECUTED the old and new function bodies side-by-side: the
4-part/2-part/trailing-dot shapes answer the warning, the canonical
capture byte-identical, no OLD-caught form missed by NEW, no new
false-silent escape — the equate path still requires exactly-3
canonical ASCII parts); the t8 pin RED-first verified (the OLD body
under the t8 inputs answers `[]`); the mock targets effective; the
archive redaction complete (27 values → 27 markers, zero surviving
literals across all five classes); the corpus re-pin consistent
across ALL 17 named surfaces (manifest 5143/1394/86/6623, runner ×3,
README badge, AGENTS/PAD/CLAUDE rows, CHANGELOG 3.127.0, poster,
docker family, TESTING.md, refresh summary, z-sandbox SKILL brief,
Hostinger rows, ledgersg_SKILL 2.81.0, the API guide's P305
Addendum); the docker family's diffs count-re-pins only (no behavior
drift; `bash -n` clean); the five P305 screenshots valid + md5-unique;
session_617's transcript numbers match the measured.

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the revocation family, branch
protection — the GitHub API probe RATE-LIMITED from this sandbox this
session (the unauthenticated quota); the standing posture assumed
HELD per the eleventh-consecutive-round convention, no action either
way); the tax-owner ruling family, FIN-01 netting, OPS-01 pagination,
BCRS, SB-I, S-L2, the step-up sid alignment, the org-FK family, the
p243 family's raw env-honour, the parity gate's fixed scratch name +
hardcoded census ratchet + the D3 views-dimension latent, A2
status-blind membership, the dropped VERBOSITY belt, the CI-lane
follow-ups, D1's ledger COMMENT row (rung-bound), D2's mint family
boundary, the t3 header coupling, the certification-copy phrasing
note, the pre-existing stale cells (the N-3 doctrine class — F5
above), the loose `isdigit()` sites, the `.before` hygiene file
(owner-bound to CON-C1), Django 6.1 (the standing skip), z-mirror
(the row closed at P305; the next mirror cycle re-aims at 5143
through the manifest-driven runner — owner-side). The durable eyJ
sweep tree-wide (repo source, node_modules excluded): **zero live
literals** (the 3 surviving matches are the corpus narrative's own
detection-pattern documentation strings).

### The CON-M2 FROM-version residual — the design pass (the registered doctrine-class row, THIS wave's Wave B)

The P305-registered row re-validated at source per the standing
instruction, with the design settled this session:

- **The inventory (re-confirmed)**: exactly **13** scripts lack
  `_rung_pre_flight` (`apply_p227_bodies.py` + `apply_p228–p243`
  ×12; `grep -L` answers the same 13 the P305 plan registered — 20
  of 33 carry the shared gate);
- **The ordering (re-confirmed at source)**: `apply_p243_rung.py` —
  the extraction guard → the PGPASSWORD env check → **the DDL lands
  (`:147-154`) → the census probe (`:155-182`)** → the backstop
  probes — a wrong-baseline database still receives the DDL before
  the census aborts (mitigated: the era-aware allow-list, the
  extraction guard, `ON_ERROR_STOP=1`);
- **The ledger's own FROM (the design's cornerstone)**: the rung
  ledger `core.schema_rung_history` is created by the **P244 rung
  (v1.2.83)** per the schema file's own P244 block (the census MOVES
  45/150 → 46/151 there) — so ANY volume bearing the ledger is ≥
  v1.2.83 and ANY era rung (≤ v1.2.82) is already-ahead against it —
  the ledger-present branch never needs the version arithmetic;
- **The adoption trap (the P305-documented constraint, honored)**:
  the shared `_rung_pre_flight` gate verbatim would classify "the
  core schema present + the rung ledger absent" as a DAMAGED held
  volume → `refused` → exit 1 — REFUSING the exact genuine pre-.83
  baselines the era scripts exist to serve. The FROM-aware variant's
  answer: that shape is a **pre-ledger volume** (a legitimate
  era-baseline state, NOT damage) whose era membership the CENSUS
  FROM-pair decides — pre-checked BEFORE the DDL;
- **The census FROM-pair chain (derived from the schema file's own
  rung comments, the single source of truth)**: the era scripts'
  rungs and their pre-apply census pairs —
  `p227 (v1.2.70): FROM 42/141` · `p228 (v1.2.71): 42/141` · `p229
  (v1.2.72): 42/141` · `p231 (v1.2.73): 42/141` · `p232 (v1.2.74):
  42/141` · `p233 (v1.2.75): 42/141` · `p235 (v1.2.76): 42/141` ·
  `p236 (v1.2.77): 42/141` (the P228 block's own "the census HOLDS
  at 42/141" — the v1.2.54 era's stable count) · `p239 (v1.2.78):
  FROM 42/141 → post 43/144 (ONE table + THREE policies)` · `p240
  (v1.2.79): FROM 43/144 → post 44/147 (ONE table + THREE
  policies)` · `p241 (v1.2.80): FROM 44/147 → post 45/150 (the
  block's own "the census moves 44/147 → 45/150")` · `p242
  (v1.2.81): 45/150 (the re-baseline rider HOLDS)` · `p243
  (v1.2.82): 45/150 (the five riders HOLD)` — the chain arithmetic
  verified: 3 rungs × (1 table + 3 policies) = 42→45 tables,
  141→150 policies ✓;
- **The design (the FROM-aware verdict vocabulary)**: per era
  script, per database —
  1. the ledger read SUCCEEDS → **already-ahead** (any
     ledger-bearing volume is ≥ .83 > the era rung; the typed skip —
     the DDL must not run);
  2. the ledger read answers 42P01 (undefined relation) → the
     namespace discriminator: no core schema → **fresh-boot** (the
     family convention — the caller proceeds; the blank canvas is
     the full schema load's own path); core present → the
     **pre-ledger branch**: the census FROM-pair read decides —
  3. the census ∈ the script's `FROM_PAIRS` (the era FROM-pair OR
     the script's own post-pair — the idempotent re-run shape) →
     **proceed** (the DDL may run);
  4. the census reads strictly ABOVE the script's own post-pair
     (both dims) → **already-ahead** (the era-wise supersession —
     the volume is newer than this rung's era; the typed skip);
  5. anything else (below the FROM era, or a pairing that matches no
     era form) → **refused** — the typed CENSUS DRIFT exit 1
     **BEFORE the DDL** (the CON-M2 residual's own demand: "a
     baseline that is neither-era-nor-current would still receive
     the DDL before aborting" — closed);
  6. any failed probe → **refused** (fail-closed — never permission
     to classify);
- **The fresh-eyes validation of the design (per the P304
  decision-#2 principle — each doctrine row gets its own fresh-eyes
  audit)**: the design validated by a dedicated fresh-eyes subagent
  pass BEFORE the implementation (the verdict matrix, the
  trap-honoring, the FROM-pair chain, the era-ahead comparison's
  fail-closed posture — §1 Wave B records the verdict).

### The environment + the baseline gates (all observed first-hand BEFORE any change)

PG 17.12 up (census **48/158 both DBs**), Redis 7.2.5 up (PING
+PONG), the backend venv (Django 6.0.11), the web node_modules +
chromium-1208, both dev servers live (API health `healthy`; login
200; web 307 on `/`). The baseline pytest in flight at planning time
(5143 expected — the P305 corpus pin; the definitive run rides
§2). The mobile-nav 11-point probe **executed BEFORE the wave's
changes** (the 73rd consecutive — 11/11, zero console/page errors —
§1 Wave C records the points).

## §1 The waves (every change validated against the codebase first)

### Wave A — the writer's own doctrine (the fresh-eyes F1: the stamper's header read joins the E111 family)

The finding (reproduced at source): `_header_version()`'s
`Version:\s+(\d+\.\d+\.\d+)` captures a PREFIX — a hand-edited
4-part file header `'1.2.101.1'` truncates to `'1.2.101'`, passes
the canonical gate (the truncated prefix IS canonical), and the
ledger row is stamped with the phantom value — the writer-side twin
of the P305 capture-side escape. The 2-part `'1.2'` shape answers
the None-refusal (already typed); the trailing-dot `'1.2.101.`
shape truncates to `'1.2.101'` and stamps (the same phantom class);
the Nd/leading-zero shapes already refuse via the gate's canonical
clause.

The fix (the family's seventh surface — the WRITER side): the
capture widens to the SAME full dotted-digit run the check side
carries — `Version:\s+(\d+(?:\.\d+)*\.?)` — and the read boundary
gains the canonical refusal: a NON-canonical capture answers the
typed SystemExit naming the raw value and the expected form (the
P292/C2 + P293/A2 refusal family the stamper already answers for
the unparseable and argv-supplied shapes). The canonical capture is
byte-identical — `'1.2.101'` stamps exactly as before (the live
file's single header site verified). **The F2 rider pins the live
file's header census** (exactly ONE `Version:` site, canonical) —
the latent first-match anchoring class pinned at zero behavior cost.

**TDD (RED-first)**: the new pin file
`tests/security/test_e111_writer_header_p306.py` —
- **t1 (RED)**: `_header_version` on a mocked 4-part read
  `'Version: 1.2.101.1'` answers the typed refusal naming
  `'1.2.101.1'` — never the truncated `'1.2.101'` (RED on the
  pre-fix tree: the current function returns the truncated prefix);
- **t2**: the trailing-dot read `'1.2.101.'` answers the typed
  refusal (the phantom-stamp class);
- **t3**: the canonical read `'1.2.101'` returns `'1.2.101'`
  byte-identical (the control — no live-boot change);
- **t4 (the F2 rider)**: the live schema file's header census —
  exactly ONE `Version:` site and it is the canonical triplet (the
  anchoring latent class pinned);
- **t5**: the 2-part and Nd shapes answer the same typed refusal
  family (the boundary's completeness).

Backend **5143 → 5148** (the five pins; the E111 family slice
8 → 13 across its four files).

### Wave B — the era's own gate (the CON-M2 FROM-aware pre-flight — the registered doctrine-class row)

**B1 — the shared module gains the FROM-aware era gate**
(`scripts/_rung_pre_flight.py`): the new
`era_pre_flight_gate(db, psql, env, user, rung_version, script_label,
from_pairs)` + the `era_gated_databases(...)` loop wrapper (the
P295 `gated_databases` idiom, FROM-aware): the verdict vocabulary of
§0 — `already-ahead` (ledger present OR era-wise census-ahead) ·
`fresh-boot` (no core schema) · `proceed` (pre-ledger + census ∈
FROM_PAIRS) · `refused` (the census drift or any failed probe —
fail-closed). The era scripts' heterogeneous auth (the era scripts
use `postgres` or `ledgersg` users variously) rides the explicit
`user` parameter. The design constraint pinned: a genuine pre-ledger
baseline (core present + no ledger + the era FROM-pair census) is
NEVER refused as damaged — the adoption trap honored.

**B2 — the 13 era scripts adopt the gate**: each script gains
`RUNG_VERSION` (the single source of truth — the P295 f2 idiom),
`FROM_PAIRS` (the §0 chain), and the
`era_gated_databases(list(DBS), PSQL, env, user, RUNG_VERSION,
label, FROM_PAIRS)` call BEFORE the DDL loop; the wrapper's
all-ahead exit 3, the per-database skip/refuse verdicts printed in
the family's typed voice. The scripts' own DDL/probe bodies are
UNTOUCHED (the idempotent re-run shapes unchanged — the gate only
decides whether they run).

**TDD (RED-first)**: the new pin file
`tests/security/test_era_pre_flight_p306.py` —
- **t1 (RED)**: the module carries `era_gated_databases` + the
  `LEDGER_FROM_VERSION` constant (RED before B1);
- **t2–t6**: the verdict matrix (unit-level, the mocked-subprocess
  P293 `_psql_fake` pattern): the ledger-present volume →
  already-ahead; the no-core volume → fresh-boot; the pre-ledger +
  FROM-pair → proceed (the trap-honoring pin — a genuine .81 baseline
  NEVER refused); the era-ahead census → already-ahead; the
  wrong-baseline census (below/from-mismatched) → the typed drift
  refusal;
- **t7**: the live behavioral pin — `era_gated_databases` over the
  live ledger-bearing pair (the era rung `1.2.71`) answers the typed
  exit 3 (the all-ahead skip — the DDL never re-runs);
- **t8–t10**: the source pins — each of the 13 scripts carries the
  gate call + `RUNG_VERSION` + `FROM_PAIRS` (the P295 f2
  text-presence idiom), the gate call precedes the DDL call site
  (the text-ordering idiom), and the census probe's position
  relative to the DDL — the p243 ordering residual REGISTERED at the
  source level (the era scripts' own POST-apply probes stay
  post-apply; the FROM-pair check is the NEW pre-DDL gate).

Backend **5148 → 5184** (Wave B's 36 collected tests: the 10
verdict/adoption-class tests + the 26 parametrized source pins
(t9/t10 ×13 scripts) + the p241 allow-list pin).

**The fresh-eyes audit of Wave B's design + changeset (the P304
decision-#2 principle)**: a dedicated subagent pass over the design
(§0's verdict) AND over the landed changeset before the commit —
recorded in the session log.

### Wave C — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **73rd consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI
  login on the freshly minted pair — the register +
  verify-email/confirm ceremony with the token extracted from the
  `core.email_outbox` body; the 11 points: the hamburger
  aria-expanded flip, the 8-link drawer, the computed
  `transition-property: transform, translate, visibility`, the live
  drawer contract, the link navigation with auto-close to
  `/reports/`, Escape, the backdrop coordinate click, the X button,
  the backdrop unmounted-after-close, zero console/page errors) —
  **EXECUTED pre-change, 11/11 observed**;
- the five-shot screenshot set under `docs/screenshots/` (PIL-verify
  + md5-unique; the login shot after cookies clear + reload);
- the `.env.example` zero-drift sweep (the 48-row backend file, the
  web's keys, the root index);
- the vitest + playwright suites re-verified green via the
  established lanes (no config churn);
- **F3 — the "mobile-nav 17/17" stale-era label re-aim**: the three
  status lines (`AGENTS.md:10`, `README.md:121`, the PAD's At-P306
  line) carry `mobile-nav 11/11` (the current probe form; the
  `rls_smoke 17/17` cell on the same lines is a different real gate
  and stays);
- **F4 — the CHANGELOG 3.127.0 entry's mechanism clause corrected
  in-step** (the trailing-dot shape's clause: the `len==3`
  short-circuit names the mechanism; the isdigit-on-empty path
  belongs to the `'1.2.'` shape);
- the corpus re-pin AFTER the definitive runs — a COUNT-CHANGING
  wave: pytest **5184** (5143 + Wave A's 5 + Wave B's 36), vitest
  **1394** (no web surface change), e2e **86**, badge
  **5184+1394+86 = 6664**; the manifest note re-aimed to the P306
  narrative + `session_618`; the runner expect-lines 5143 → 5184
  (×3 sites — the p178 parity law); the version cells 3.127.0 →
  3.128.0; the orchestration script 2.46.0; ledgersg_SKILL 2.82.0;
  the API guide's P306 Addendum; the dev-sandbox SKILL's P306
  session notes at the ladder top; the poster's count cells + the
  sprint label; the docker family's count rows; the Hostinger
  arithmetic row's label re-aim (`P245→P305` → `P245→P306`); the
  PAD's Test Coverage rows; the CLAUDE backend row;
- `worklog.md` + `docs/session_618.md` + the CHANGELOG 3.128.0
  entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — **5184/5184
zero-skip** (5143 + 41 new pins — Wave A's 5 + Wave B's 36, RED-first); vitest **1394** (no web
surface change); e2e **86/86** (the canonical runner — run isolated
from the concurrent pytest/vitest lanes, the P305 contention
lesson); `tsc --noEmit` 0; `eslint` 0; `npm audit` 0 high (both
modes); `make lint` ×3 0; `make lint-mypy` (0/0) + `make
lint-mypy-tests` (the ratchet cell — re-measured after the new pin
files) + `make warnings-ratchet` (0/0); census **48/158 both DBs**
(no rung — v1.2.101 HOLDS); `make schema-parity` PARITY ×11; the
durable eyJ sweep → zero live literals; the archive-tier Z_SANDBOX
sweep → zero surviving values; screenshots PIL-verified; the
era-gate live drill (the all-ahead exit 3 over the live pair); the
badge recomputed from the observed trio — **6664**.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The fresh-eyes F1 row is FIXED this wave (Wave A), not
   registered** — the writer-side completion is a one-boundary
   change + the capture widening + five pins; the family's own
   never-false-silent doctrine (the writer NEVER stamps a truncated
   prefix) demands the writer see the full token — the P305
   precedent's mirror.
2. **The CON-M2 FROM-aware pass is THIS wave's doctrine-class row
   (Wave B)** — the P305 plan's registered candidate, honored with
   the trap-documented constraint; the 13-script adoption is
   design-bearing (each script's auth/user/DB-pair rides its own
   gate invocation), NOT the mechanical `gated_databases` copy —
   and the fresh-eyes audit validates both the design and the
   changeset (the P304 decision-#2 principle).
3. **The era-ahead census comparison is fail-closed** — a census
   that is neither a FROM_PAIR member nor strictly-above-the-post
   pair answers the typed drift refusal (never a silent proceed);
   the design's honest posture, pinned by t5.
4. **The p243 DDL-before-census ORDERING itself is NOT re-ordered
   this wave** — the era scripts' own POST-apply probes stay
   post-apply (they verify the idempotent DDL's result); the
   NEW pre-DDL FROM-pair gate is the ordering closure the register
   demanded ("move the census probe before any DDL" — the
   wrong-baseline volume now aborts BEFORE mutation; the post-apply
   probes remain the DDL's own verification). The residual name in
   the register closes: "the FROM-version pre-check unadopted"
   → adopted.
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine) — a count-changing wave: the runner expect-lines and
   every count cell move WITH the manifest (the p178 parity law),
   AFTER the definitive 5184 observation.
6. **Django 6.1 stays skipped** (the standing instruction); the
   AgentMail credentials stay staged by design; the dev/demo env
   warnings stay ignored by design (the testing/demo posture); the
   z-mirror cycle is owner-side (the row closed at P305 — the next
   mirror re-aims at the manifest).
7. **The setup_pg_z.sh partial-tree guard hardening is REGISTERED**
   (not done this wave): the P63/M2 guard checks the timezonesets
   DIRECTORY's existence; this session's recycle dropped files
   WITHIN it (the `Default` file) without removing the directory —
   the guard never fired and the server answered the timezone FATAL.
   The hardening (probe the `Default` file itself) is a one-line
   register for the next environment-side pass, NOT a rider here
   (one doctrine row per wave — this wave's rows are the E111
   writer side + the CON-M2 era gate).
