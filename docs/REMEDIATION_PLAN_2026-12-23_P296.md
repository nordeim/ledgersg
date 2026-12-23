# REMEDIATION PLAN — P296 (2026-12-23, session 598): the seam's own completeness — the named violation + the resolution chain's one convention

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every fix is
service/script/test/doc level — the P293 precedent). Three inputs
converge, all re-validated at HEAD `ce87dd80` before planning.

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P295-changeset self-audit (the standing mandate)

The fresh-eyes subagent pass over commit `c76a6b50` (109 files) +
a personal source verification of every finding: **0 Critical,
0 High, 2 Medium, 5 Low, 8 Info**. The P295 core held everywhere
verifiable: the STATIC_ROOT rebind, the ratchet errors arm, the
v1.2.101 rung (schema↔applier DDL parity reproduced, dirty-volume
doctrine, postcondition probes), the logout identity gate (ordering,
canonicalization, no bypass), and the 17-sibling gate adoption
(every RUNG_VERSION verified against its script's pre-existing
stamp literal — no wrong-version gating).

**The admissible rows (each personally verified at source):**

- **M-1 — the corpus tail's own tail** (`test_break_glass_backstop_p242.py:157`):
  the P295 in-step comment is present but the END-banner assertion
  literal still reads `"v1.2.100" in tail` (the message still says
  v1.2.98). The head pin was flipped (line 143); the tail was not.
  The assertion passes INCIDENTALLY today — the last v1.2.100 in
  `database_schema.sql` sits at distance 1788 from EOF (inside the
  v1.2.100 §13 rung block), inside the 2000-char tail window — so a
  stale END banner would still pass. Exactly the p216-class miss
  the P295 final-phase repair batch fixed for three literals; this
  fourth site was missed (the repin script's END-banner rule only
  matched the `"LedgerSG v1.2.100 ` prefixed shape; the bare
  `"v1.2.100"` shape was silently skipped while the comment rule
  still fired).
- **M-2 — the emit catch's own name** (`retention_service.py`, both
  recovery arms, ~:1344 and ~:1442): the two new P295/D3 catches
  treat ANY `IntegrityError` as the losing-racer idempotent
  outcome. Arm 1's `except IntegrityError: ok.append(...)` sits in
  front of the pre-existing audit-outage handler — a non-unique
  integrity failure answers `ok` with no error row and the sibling
  is not reclaimed. Arm 2's inner-savepoint catch swallows the
  emit failure, sets `reached_link = True`, and publishes — the
  publish lands un-audited and the row reports `ok`. Mitigating:
  no currently-reachable non-unique integrity source exists on
  that insert (event_log carries no FKs; the action CHECK is
  satisfied by the constant) — the exposure is latent (a future
  constraint added to event_log would be silently masked). The
  P219 doctrine exists for exactly this class: the catch consults
  the sqlstate + the constraint NAME — every other violation
  surfaces honestly (the coverage_service idiom, verified at
  `peppol/services/coverage_service.py:1200-1214`; the P219
  narrowing invariant: a 23505 from a DIFFERENT unique constraint
  also refuses honestly — the sqlstate alone is never sufficient).
- **L-1 — the tautological f3b** (`test_apply_family_alignment_p295.py:202-210`):
  asserts `"or verify.returncode != 0" not in src` — but the
  pre-P295 combined clause was `verify.returncode != 0 or ...`
  ("or" AFTER), so the asserted-absent token never existed (the
  pin passed on the pre-P295 tree — verified: the real token
  occurs once in p278 at `c76a6b50~1`). 3 of the claimed 30 pins
  are vacuous.
- **L-2 — the resolution chain's own hole** (three shapes, 21
  scripts + the shared stamper): (a) the `_psql` settled shape
  (15 members: p258/p264/p265/p274/p275/p278/p279/p280/p281/p282/
  p285/p286/p288/p294/p295) validates the candidate with
  `Path.exists()` — a DIRECTORY-shaped PG_BIN passes and becomes
  argv[0] → untyped crash; (b) the `_resolve` shape (5 members:
  p243/p244/p245/p249/p251) and the SHARED stamper's `_psql_args`
  join `dir/psql` WITHOUT checking the join exists — a directory
  lacking psql returns a non-existent path, skips the which
  fallback, skips the typed refusal → untyped FileNotFoundError
  (the exact class L-1b's copy claims to close); (c) p253's
  `_psql_args` checks the join with `exists()` (a directory named
  psql would pass — contrived but the same nit). The L-1b closure
  left three resolution conventions alive; this wave leaves ONE.
- **L-3 — the surviving 170** (`AGENTS.md:1015`, the npm-test
  expected-output block labeled "post-P295, manifest-pinned"):
  `Test Files: 170 passed (170)` — the six-doc 170→169 repair
  batch missed this block; the file is internally contradictory
  (the header row says 169).
- **L-4 — the stale 5019** (`docker/z-sandbox-tests-execution_SKILL.md:72`):
  the historical P294 row reads "4292→5019"; the actual P294
  runner-header re-pin was 4292→5036 (verified in commit
  955f4023's runner diff; CLAUDE.md:1866 carries the correct 5036).
- **L-5 — the extraction guard's own crash class**
  (`apply_p295_rung.py::_guard_rung_copy`): `schema.index(...)`
  raises raw `ValueError` if the schema's banner is ever reworded —
  fail-closed (the guard runs before any DB touch) but untyped,
  contra the changeset's own typed-refusal doctrine; and NO test
  pins the guard (a guard regression would surface only at
  operator time). The parity itself is sound (the auditor
  reproduced the normalization comparison — MATCH).

**The Info rows (registered, no action this wave):** the ratchet
errors-arm copy is over-specific for teardown-only errors (safe
direction — refusal); the pre-P294 "no tests ran" stdout
false-positive (pre-existing, outside the P295 changeset); the
rung DO-block count→create race window (typed fatal, acceptable
for a maintenance script); d2c's PATH-sanitize fragility (holds in
sandbox/mirror); f1b/f1c's live-DB coupling (read-only, fails
loud); the codemod's odd indentation in 5 siblings (valid,
ruff-clean — no battle-tested statutory script is rewritten
without cause); the index's text-typed `->>'completes'`
comparison (strictly stricter than the guard; the emit writes the
int id).

### The register's standing rows (re-validated at HEAD — all HELD)

The P295 register's held rows are all owner-ruling-bound or
measurement-gated and stay held: FIN-01 netting, OPS-01 pagination
+ the bounded-batch row, BCRS disclosure, SB-I invariants, S-L2
advisory-lock, the step-up sid alignment, the org-FK family beyond
banking.payment, the tax-owner ruling family, the GitHub
branch-protection rows, z-mirror rebuild (the owner's — the
session_597 suggestion stands: the rebuild is doubly unblocked),
Django 6.1 (skipped — django-celery-beat 2.9.0 pins `<6.1`), the
dev-mirror posture family (ignored by design).

### The audit-report baseline (unchanged)

No new audit batch (66 indexed; the six 2026-12-21 reports stay
the baseline). Their 4 STILL_OPEN partials re-verified CLOSED at
HEAD this session: the live `banking.payment` org FK reads
RESTRICT (`banking_payment_org_id_fkey` confdeltype 'r'); the
docker runner header carries 158; the provenance reads
`mirror-initdb`; DEPLOYMENT's v1.2.90 entry names
`apply_p274_rung.py`.

### The standing probes

The mobile-nav 11-point probe at 375×812 through the real UI
login: **11/11 PASS — the 61st consecutive no-Tailwind-v4-bug
proof** (the drawer contract live: `translate-x-0`, rect.x=0, 8
nav links + the org link, body locked, `visibility: visible`,
`transition-property: transform, translate, visibility`, Escape
close, backdrop close, X close, link navigation with auto-close).
The baselines at HEAD: pytest **5089/5089** (8:00), vitest
**1390/1390** (169 files).

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the corpus tail's own tail (M-1 + L-3 + L-4)

The in-step convention (corpus re-pins are edits with in-step
comments, no RED state — the P294/P295 doctrine):

1. `test_break_glass_backstop_p242.py` — the tail assertion flips
   to `assert "v1.2.101" in tail` + the honest message (the P296
   in-step comment: the incidental-pass repair, the repin script's
   END-banner rule gap). The head pin (already 1.2.101) is the
   control.
2. `AGENTS.md:1015` — `Test Files: 170 passed (170)` → `169
   passed (169)` (the block is labeled manifest-pinned; the
   manifest reads 169). Check the p233/p161 pin surface first —
   if a pin asserts this block, it flips in-step too.
3. `docker/z-sandbox-tests-execution_SKILL.md:72` — `4292→5019` →
   `4292→5036` (the historical P294 row's honest number; verified
   against commit `955f4023`).

### Wave B — the emit catch's own name (M-2 + the I-6 pin)

The P219 doctrine lands on both recovery arms. A module-level
discriminator in `retention_service.py`:

```python
def _is_recovery_completion_unique_violation(exc) -> bool:
    # sqlstate 23505 + the NAMED constraint alone — the P219
    # narrowing invariant (a 23505 from a DIFFERENT constraint
    # is a foreign violation; the sqlstate alone is never
    # sufficient)
```

(cause-walk: `__cause__` → `.diag.constraint_name` + the sqlstate,
the coverage_service idiom.)

- **Arm 1 (compensating)**: `except IntegrityError as exc:` → the
  named violation keeps the idempotent `ok`; every other violation
  takes the arm's audit-outage handling (extracted to a shared
  local helper so the `except Exception` sibling and the narrowed
  branch carry ONE copy — no duplication).
- **Arm 2 (resumable)**: the inner-savepoint catch narrows the
  same way — the named violation proceeds (the b5g contract,
  unchanged); a foreign violation RE-RAISES (never a silent
  un-audited publish; the honest error path the arm already owns).

RED pins (new file `tests/security/test_recovery_emit_narrowing_p296.py`,
reusing the b5-family fixtures):

- b1a–b1d: the discriminator unit matrix (23505+the name → True;
  23505+a different name → False; 23503+the name → False; no
  cause → False).
- b2 (RED): arm 1 + a monkeypatched `_emit_recovery_row` raising
  the foreign violation (23503) → the row lands in ERRORS (the
  audit-outage class), never `ok`.
- b2b (control): arm 1 + the named violation → `ok` (green before
  and after — the P295 contract holds).
- b3 (RED): arm 2 + the foreign violation → the publish does NOT
  proceed silently (the re-raise surfaces; the row never reports
  `ok`).
- b3b (control): arm 2 + the named violation → proceeds (the b5g
  synthetic twin; b5g itself stays the REAL-DB interleave pin).
- b3c (the narrowing invariant): arm 2 + a 23505 from a DIFFERENT
  constraint → re-raises (never the idempotent pass).

### Wave C — the resolution chain's one convention (L-2)

ONE convention across every seam — the dual-tolerant, is_file-
validated chain (the L-1b doctrine completed):

```python
for candidate in (PG_BIN, shutil.which("psql") or ""):
    if not candidate:
        continue
    cand = Path(candidate)
    if cand.is_file():
        return str(cand)
    if cand.is_dir() and (cand / "psql").is_file():
        return str(cand / "psql")
# the typed exit-2 refusal (never an untyped traceback)
```

- **The `_psql` family (15 members)**: adopts the chain (the
  exists() hole closes; a directory-shaped PG_BIN now resolves the
  join — the stamper's own dual-tolerance — instead of crashing or
  being silently ignored). Mechanical adoption (the P295 Wave-F
  driver pattern), each member's docstring updated in-step.
- **The `_resolve` family (5 members: p243/p244/p245/p249/p251)**:
  the join gains the is_file check; a directory lacking psql falls
  through to which → the typed refusal.
- **The shared stamper `_stamp_schema_rung._psql_args`**: the join
  gains the is_file check (the dir-without-psql hole closes; the
  which fallback + the typed refusal stay).
- **p253's `_psql_args`**: the final `exists()` → `is_file()`
  (the contrived directory-named-psql nit; the same doctrine).

RED pins (extending `test_apply_family_alignment_p295.py`'s family
+ the stamper's d2d file):

- c1a (RED, stamper): PG_BIN=<empty dir> → the typed refusal
  (today: the non-existent path is returned — no refusal).
- c1b (control, stamper): PG_BIN=<dir with psql> → the join
  resolves (green before and after).
- c2a (RED, `_psql` — the p295 member): PG_BIN=<dir with psql> →
  resolves the JOIN (today: the DIRECTORY itself is returned);
  c2b (RED): PG_BIN=<empty dir> → the typed exit-2 refusal (today:
  the directory is returned — no refusal).
- c3a (RED, `_resolve` — the p244 member): PG_BIN=<empty dir> →
  the typed refusal (today: the non-existent join is returned).
- c4: the source pins — all 15 `_psql` members carry the
  is_file-validated chain; all 5 `_resolve` members + the stamper
  + p253 carry the is_file check (the f6-style family pins).

### Wave D — the test-quality tail (L-1 + L-5)

- **L-1**: f3b re-aims at the real historical token —
  `assert "verify.returncode != 0 or" not in src` (verified: the
  token occurs once in pre-P295 p278; absent in the current tree —
  the pin becomes a genuine regression pin).
- **L-5**: `_guard_rung_copy` wraps the index lookups — a
  reworded/moved banner answers the TYPED SystemExit (the
  drift-class copy), never a raw ValueError. Pins (the p295 rung
  test file): d4 — the guard passes against the live schema (the
  parity control); d4b (RED) — a monkeypatched schema read with
  the marker gone answers SystemExit, not ValueError.

### Wave G — the corpus + the owner-mandated deliverables

- The P296 five-shot screenshot set (the capture script adaptation:
  login/dashboard/reports/mobile-dashboard/mobile-nav-open + the
  drawer contract probe inside the capture — the 62nd proof).
- The `.env.example` re-sweep (expected: zero new surface — PG_BIN
  is the established variable; the sweep note gains the P296
  line).
- The doc-truth corpus re-pin — AFTER the definitive run observes
  the counts (the P295 final-phase lesson, now §3 decision 5 of
  the P295 plan): the manifest, README, AGENTS, CLAUDE, PAD, the
  poster, both docker lines, DEPLOYMENT §7, TESTING.md, the
  hostinger + dev-sandbox skills, the z-sandbox skill/summary,
  the backend README, ledgersg_SKILL project_state.
- The records: worklog + session_598.md + CHANGELOG 3.118.0.
- v1.2.101 HOLDS — NO schema rung this wave; the census HOLDS
  48/158.

## §2 The gate matrix (the definitive run)

pytest (bare, `--reuse-db --no-migrations`) — the full count with
the Wave B/C/D additions (5089 + ~12–16), ZERO skip, OBSERVED;
vitest 169 files / 1390 (holds — the web tree untouched); tsc 0;
eslint 0; e2e `npm run test:e2e:full` 86; `make lint` ×3 +
`make typecheck` + `make lint-mypy` + `make lint-mypy-tests` +
`make warnings-ratchet` (the errors arm live); census 48/158 on
both DBs at v1.2.101 (HOLDS); corpus drift gate green AFTER the
re-pin (the definitive run observes it); screenshots PIL-verified.

## §4 The in-flight finds (surfaced DURING execution — added to scope, all TDD-first)

- **p243's raw env-honour is OUT of scope (registered, the
  pre-flight enumeration find)** — the Wave-C mapping surfaced a
  FOURTH resolution shape: p243's module-level `_resolve_psql`
  returns a set PG_BIN VERBATIM (no validation — a directory or a
  typo becomes argv[0]). But that is the P243 portability
  CONTRACT, pinned the other way by
  `test_apply_script_portability_p243.l2` ("env set → honoured"
  byte-verbatim, the P215 default-parity doctrine) and predates
  every wave in the L-1b family. Narrowing it would break a
  pinned contract the operator owns; REGISTERED as the p243
  row (the untyped-crash class applies only to a set-but-bogus
  PG_BIN, fail-loud at subprocess time).
- **The dual-tolerance live probe's own lesson** — the probe
  caught that apply_p295 at its OWN version (1.2.101 == the
  ledger head) answers rc=0 with the documented idempotent re-run
  (the DO-block no-op + the re-stamp), NOT the exit-3 the 16
  OLDER siblings answer (exit-3 is the already-ahead verdict).
  The ledger stayed sane: exactly ONE 1.2.101 row per DB (the
  stamper's re-stamp of the current version is the documented
  idempotent shape). The probe expectation was corrected, not the
  code.
- **The `make typecheck` pre-existing posture (named, not
  fixed)** — the developer-facing full-strict report over
  `mypy apps common config` carries 854 pre-existing errors in 43
  in-app test files (the p6/p8/p47/p48-era `no-untyped-def` debt,
  untouched by any recent wave). The GATE is the ratchet family
  (product 0/0, tests 3428/3428 — both green at HEAD and after
  this wave; the tree measures 854/43 both before and after, zero
  new). Registered as info; the typecheck target stays the
  developer report, never a gate.
- **The definitive runs' own trail (the P295 final-phase doctrine
  held again)** — run 1 (post-code, pre-corpus-re-pin) answered
  5109 + 3: the 3 poster pins, exactly the re-pin-owed class;
  run 2 (post-re-pin) answered 5111 + 1: the AGENTS/PAD version
  cells awaiting the CHANGELOG-3.118.0 flip — the SAME class at a
  NEW site (the P295 final-phase batch flipped the version cell
  for 3.117.0; this wave's CHANGELOG entry initially missed its
  twin flip); run 3 observed the clean **5112/5112** at the exact
  commit tree. The lesson folds into the standing doctrine: the
  CHANGELOG head's version flip and the AGENTS/PAD version cells
  are ONE atomic unit — the corpus re-pin checklist gains the
  version-cell pair.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The Wave-B discriminator layer** — a module-level helper on
   the retention service (over inline walks in both arms): one
   source of truth, unit-pinnable (b1a–b1d), the coverage_service
   precedent shape.
2. **The arm-1 audit-outage sharing** — a local helper (over
   duplicating the outage copy): the narrowed branch and the
   `except Exception` sibling carry ONE copy of the outage
   handling; a divergence between the two arms' outage copy would
   be its own drift class.
3. **The Wave-C unification** (over the audit-minimal
   exists→is_file token flip): the L-1b lesson is "one invocation
   chain, two conventions" was the bug — closing only the crash
   holes would leave THREE resolution conventions alive (the
   stamper dual-tolerant, `_psql` binary-only, `_resolve`
   dual-tolerant). One convention across every seam; the adoption
   is mechanical (the Wave-F driver pattern); the behavioral pins
   cover both directions of every seam.
4. **A directory-shaped PG_BIN against `_psql`** — honoured via
   the join (over fall-to-which): the operator's explicit variable
   is never silently ignored; a directory LACKING psql falls to
   which and ends in the typed refusal if nothing exists (the
   honest chain, never the untyped crash).
5. **The corpus re-pin AFTER the definitive run** (the P295
   final-phase lesson, now doctrine): the counts are written only
   when observed; the corpus gates re-run green on the re-pinned
   tree before the commit.
