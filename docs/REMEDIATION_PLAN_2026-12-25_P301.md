# REMEDIATION PLAN — P301 (2026-12-25, session 608): the mirror's arithmetic made honest — the owner's round's own drift row closed + the parse guard's doctrine alignment

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every fix is
check/test/script/doc level — the P293/P296…P300 precedent). The
inputs are TWO: the standing mandate's **P300 changeset self-audit**
(commit `9ed48159` over the three channels — a fresh-eyes subagent
pass, a personal source verification of every finding, the register
re-validation) **and the owner's 2026-12-25 z-mirror rebuild round's
repo-side residue** (owner commit `1dc5f15c` — the classes J–O
invocation findings already fixed by the owner inside `docker/`;
this wave closes the ONE row that landed in the main tree as drift).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P300 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **A1 the p178 expect-lines drift (the owner's round's repo-side residue)** | `docker/run_z_sandbox_tests.sh:18,45,349` — the owner's mirror-rebuild commit reverted the runner's backend expect-lines to `5135` (the P299-tree counts its round observed) while the HEAD manifest says `5137` — and the owner's own round summary's doctrine says "Suite-count expectations are manifest-driven: read scripts/status_manifest.json at run time, never hardcode" | **Confirmed RED live**: `pytest tests/security/test_z_sandbox_count_parity_p178.py` → `AssertionError: 5135 != 5137 — the runner's backend expectation (5135) must track the manifest (5137)`; the full-suite baseline run's ONLY failure (5136 passed + this 1) | **ACTIONABLE — Wave A** (the three expect-lines re-aimed at 5137; the owner's class-M `-u 65534` unprivileged pytest invocation + the class-K/L/N image-side bakes stay untouched — this wave re-pins the COUNTS ONLY, never the owner's invocation repairs) |
| **A2 the E111 parse guard's doctrine gap (the fresh-eyes F1)** | `config/settings/base.py:845` — the ledger-side guard is `all(part.isdigit() for part in parts)` while the family's own canonical doctrine (`scripts/_stamp_schema_rung.py:88-105`, `_is_canonical_tuple`) guards with `part.isascii() and part.isdigit()`; a superscript row `'1.2.²'` passes `isdigit()` then `int('²')` raises **outside** the try/except (which wraps only the SQL at 818-838) — crashing the check registry, violating the docstring's own "Malformed ledger rows are skipped boot-safely (the never-crash clause)". Sibling: Arabic-Indic digits (`'١٠١'`) parse as numbers, so a `'1.2.١٠١'` row equates the file tuple and can mask drift — the stamper's doctrine rejects both shapes | **Confirmed by harness** (fresh-eyes: `int('²')` → `ValueError` escapes the check; personally re-derived at source: the `int(p)` call sits at 846, outside the 818-838 try block; the stamper's own comment names "unicode digits" as the rejected class); the column is `version VARCHAR(20)` with no format CHECK, so the row class is DB-reachable | **ACTIONABLE — Wave A** (the one-line `part.isascii() and part.isdigit()` alignment + 2 new pins, RED-first: the superscript row's crash pin + the Nd row's skip pin) |
| **B1 the archive tier's second residue (the fresh-eyes F2 — the P300 Wave B's own QA-gate claim overstated)** | 5 eyJ placeholder literals survive in 2 `docs/archive/` files the P300 wave did not touch: `README_v2.md:467,468,475` (the `"eyJ..."` truncated shapes) + `AUTHENTICATION_FLOW_REMEDIATION_PLAN.md:228,229` (the `eyJ0eXAiOiJKV1QiLCJhbGc...` header variant — exactly the class the P300 wave said its sweep covered); the P300 claim "docs/archive/ answers ZERO eyJ residue" is false at HEAD | **Confirmed by grep at HEAD** (5 rows listed above; the 3 files P300 redacted are genuinely clean) — truncated placeholders, no live credentials (no signature/payload), but the same detection class and the same "consistency of the tree-wide gate claim" purpose | **ACTIONABLE — Wave B** (the P300 Wave E redaction treatment extended to the 2 files — the marker replaces the placeholder class whole; then the tree-wide `eyJ` scan over `docs/archive/` answers ZERO for real, and the claim becomes true) |
| **C1 the b3 re-anchor's prose misdescriptions (the fresh-eyes F3)** | `test_missing_periods_quarterly_p298.py` docstring + comments make three claims the simulation contradicts: (i) "the pre-fix walk's cursor grid (anchored on the registration month, stepping 3)" — the actual pre-P298 walk was calendar-anchored (1/4/7/10), so the residue-class re-anchor does NOT widen discrimination against THAT walk (stays 4-of-12); (ii) "the first calendar anchor is always the registration's NEXT month for this residue class" — holds only on 4-of-12 clock months (TODAY ∈ {Mar,Jun,Sep,Dec}); (iii) the drill's row "2026-12-01→2026-12-31" — the guard-drill's RED row is 2026-10-01→2026-12-31 (December fails the pre-P298 walk's own month filter) | **Confirmed by simulation + source read** (the fresh-eyes 12-month × 2-year × 3-offset sweep; the P298-era docstring names the calendar anchor; the pre-P298 source read at `git show 455f286e~1`); the pin's SUBSTANCE is sound — non-vacuous 12-of-12 and the guard-drill discriminates 12-of-12 (both verified by simulation), only the PROSE is wrong | **ACTIONABLE — Wave C** (the honest comments: the 12-of-12 claims scoped to the guard-removal drill and the current walk's non-vacuity; the pre-fix walk named calendar-anchored; the drill row named 2026-10-01→2026-12-31) — comment-only, the pinned behavior byte-identical |
| D1 the ledger table's stale COMMENT (the fresh-eyes F4) | `database_schema.sql:10092` — `core.schema_rung_history`'s table COMMENT still documents "the E111 drift gate compares the ledger's MAX(version)" — the P300-deprecated lexical shape | Confirmed at source; the fix rides a schema rung (the file is the rung-protected surface) and this wave is no-rung | REGISTERED (fold into the next rung's comment update) |
| D2 the mint doctrine's family boundary (the fresh-eyes F5) | three mint sites outside the settlement family keep the small-space random-mint class: `test_pdpa_erase_payments_gate_p130.py:133` (a 90,000-value 6-digit space under the same `uq_account_org_code`), `test_currency_validation_p34.py:68` (uen `:04d`, 10⁴ space), `test_rung_v1_2_98_p286.py:151` (sequential `i:04d` — deterministic, collision-free within one run) | Confirmed at source; the P300 fix was scoped "family-wide" (the settlement family) by its own commit message; `grep hex\[:3\]` answers ZERO tree-wide (the widened shape is complete); the three rows' risk bounds are far milder (90k > 4096; the p286 site is sequential) | REGISTERED (the doctrine is not yet tree-wide; the next flake observed there picks them up) |
| D3 the parity gate's views dimension (the fresh-eyes F8, pre-existing) | `scripts/schema_parity_check.py:146-149` — the `views` dimension is the only table-scoped dimension WITHOUT the `auth\_%` exclusion (pre-existing; the P299 Wave C scoping gave the tables dimension its `NOT LIKE 'auth\_%'`) | Confirmed at source; latent only if an auth_-prefixed VIEW ever appears in the seven app schemas (none exists today — `pg_views` scoped to the seven schemas answers the app views only) | REGISTERED (the D2-family latent; the next scoping pass picks it up) |
| I-class | the t1 trap arm's header coupling (the re-pin convention — the stub tracks the live file version, P300's own documented posture); the equal-tuple tie rendering (cosmetic — which duplicate string renders, never the verdict) | Confirmed; family conventions | registered |

**The fresh-eyes pass's clean dimensions, recorded**: the E111
numeric-tuple repair itself verified exhaustive by executed harness
(empty/NULL/malformed/`'1.2'`/`'1.2.x'`/`'1.2.99.1'`/bytes/empty-string
rows all skipped → the "none (no readable rung rows)" warning posture;
`'1.2.101'` beats `'1.2.99'` numerically; the false warning reproduced
live pre-fix and gone post-fix); the a6 re-aim's honest filter verified
(the old `endswith("schema_rung_drift")` never matched the real id
`ledgersg.E111` — the tautology was real); the t2 auth_-premise
verified at source (the file's only auth_-prefixed CREATE TABLE is
`public.auth_permission`, outside the seven app schemas); the b3 pin's
substance verified by 12-month simulation (non-vacuous every clock
month, the `assert missing` guard in place); the mint widening verified
complete (`hex[:3]` answers ZERO tree-wide) and constraint-safe
(`:08d` max = 268,435,455 → 9 digits inside `VARCHAR(10) +
CHECK '^[0-9]{3,10}$'`); the Wave D docstring/stderr changes verified
accurate (the exit precedence matches Python `finally` semantics; the
refusal prints on stderr); the manifest arithmetic verified
(5135+2=5137; 5137+1394+86=6617).

### The owner's mirror-rebuild round — the outcome register (this wave acts on its repo-side residue only)

The owner's 2026-12-25 round (HEAD at the P299 tree, the counts it
observed were the P299-tree counts — hence the 5135 lines): the
full-cycle re-run on a purged volume answered 43 failed / 5078 passed /
3 skipped, all decomposing into six invocation classes — **J** (20
hardcoded loopback DSN rows → the §8a R1 forwarder), **K** (16
authoring-sandbox tool-path + read-only-`/repo` rows → the image-side
psql-path bake + the ruff-cache env + the host-side `.venv` symlink),
**L** (1 missing git binary → baked), **M** (3 root-reads-through-
mode-000 rows → the `-u 65534:65534` unprivileged pytest leg, verified
end-to-end through the orchestrator: `backend: PASS`, 5135/0/0 at that
tree), **N** (1 psql-on-PATH breaks the d2c missing-psql contract → the
image-side PATH move), **O** (2 fresh-volume committed-residue rows →
self-healing on the second consecutive run). None is a code
regression; every fix is invocation/image-side and already landed in
`docker/` by the owner (the `z-sandbox-backend.Dockerfile` class
bakes, the runner's unprivileged leg). **This wave's repo-side
residue**: the expect-lines revert (the A1 row above) — the owner's
docker-side repairs stay untouched; the count lines re-join the
manifest doctrine the owner's own summary states.

The mirror web-container's settings-page/mfa-card setup failures stay
registered (cause unknown, owner-side); the z-mirror's next rebuild at
THIS tree (after this wave) re-validates the P301 changes the same way.

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the PAT + lineage revocations —
joined by the archive JWT lineage, the git-history scrub decision,
branch protection); the tax-owner ruling family (the staggered-cycle
ASSIGNMENT row — a data-entry fact), FIN-01 netting, OPS-01 pagination
+ the bounded-batch row, BCRS disclosure, SB-I invariants, S-L2
advisory-lock, the step-up sid alignment, the org-FK family beyond
banking.payment, the dev-mirror posture family (ignored by design),
Django 6.1 (skipped — the owner's new
`docs/django_upgrade_from_v6.0.11_to_v6.1.4_concerns_and_recommendations.md`
consulted: its recommendation is a deliberate staged upgrade with
breaking-change gates, none of which this wave touches — the standing
skip holds), z-mirror rebuild (the owner's, independent — done this
round, its residue is this wave's A1), the H-04 corpus-edit row, the
CI-lane follow-ups, the p243 family's raw env-honour, the parity gate's
fixed scratch name + hardcoded census ratchet (+ D3's views-dimension
exclusion), A2 status-blind membership (the honest default), the
dropped VERBOSITY belt, D1's ledger COMMENT row, D2's mint family
boundary, and the fresh-eyes I-class rows above.

### The independent audit reports — no new landing this session

`git fetch origin` answered 0/0 (the remote is at this wave's base);
the nine reports' verdict table posture is unchanged since the P300
re-validation (the 14 open rows all owner-side or ruling-bound; the
dev/demo-posture family ignored by design per the standing instruction).
The standing re-observations this session: `npm audit` 0 high (both
modes — re-run below), the vitest zero-warning posture (CON-L2), the
parity gate PARITY (CON-M8's lane), the corpus counts at the manifest.

### The environment (this session)

The recycle kept the services alive this time: rootless **PG 17.12**
up (both databases loaded; census re-observed **48/158 dev / 50-with-
auth-residue / 158 test** — the residue is the P299-documented
posture), **Redis 7.2.5** up (the passwordless local dev posture — the
auth posture differs from the z_sandbox container's, both documented),
the backend **.venv** intact (Django 6.0.11), the web node_modules
intact. Baseline gates observed before any change: pytest **5136/5137
passed** (the single failure IS the A1 row — the wave's own RED
evidence) · vitest **1394/1394** (169 files, zero runtime warnings)
· e2e **86/86** (the canonical `npm run test:e2e:full` minted-
credentials runner) · tsc 0 · eslint 0 · `make lint` ×3 0 ·
`make lint-mypy` 0/0 + `lint-mypy-tests` 3428/3428 ·
`make warnings-ratchet` 0/0 · census 48/158 · `make schema-parity`
**PARITY** (11 dimensions) · `manage.py check` no E111 (the standing
ratelimit W001 alone).

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the mirror's arithmetic + the parse guard (A1 + A2)

- **A1 the expect-lines re-aim (the owner's round's residue)**: the
  three `5135` lines in `docker/run_z_sandbox_tests.sh` (the header
  comment's suite line, the EXPECTED block's backend line, the pytest
  leg's log line) re-aimed at the manifest's `5137` — the p178
  doctrine (the README totals row already tracks; the runner joins
  it). The owner's `-u 65534:65534` unprivileged invocation, the
  `HOME=/tmp`, the nobody-owned ruff cache, and the image-side bakes
  are **untouched** — this wave pins the counts only. RED already
  observed live (the p178 row); GREEN is the p178 slice green.
- **A2 the isascii alignment (the fresh-eyes F1)**: the ledger-side
  guard becomes `part.isascii() and part.isdigit()` — the stamper's
  own `_is_canonical_tuple` doctrine, the family's shape; the
  superscript row and the Arabic-Indic row both join the malformed
  class (skipped boot-safely). **RED first** — 2 new pins
  (`tests/security/test_e111_rung_drift_p301.py`):
  1. **t3 — the superscript crash pin**: a stubbed ledger holding
     `('1.2.²',)` alongside parseable rows answers the check WITHOUT
     raising (the never-crash clause) and the row is skipped (the
     numeric max comes from the parseable rows alone);
  2. **t4 — the Nd skip pin**: a stubbed ledger holding only
     `('1.2.١٠١',)` answers the "none (no readable rung rows)"
     warning posture — the row is malformed under the doctrine, never
     a tuple that equates the file version and masks drift.
  The pin file reuses the p300 stub seam (the same `_run_check`
  harness shape).

### Wave B — the archive second residue (B1)

The P300 Wave E treatment extended to the 2 files: the 5 placeholder
literals redacted to the
`[REDACTED-SESSION-CREDENTIAL-P301 — see the register; placeholder
class]` shape (the same marker family, the wave's own suffix). The
tree-wide QA gate re-run: `grep -rn eyJ docs/archive/` answers **0**
— the P300 claim becomes true at HEAD. The revocation posture
unchanged (the placeholders were never live credentials; the register
rows stand).

### Wave C — the b3 prose honesty (C1)

Comment-only in `test_missing_periods_quarterly_p298.py`: (i) the
pre-fix walk named calendar-anchored (1/4/7/10) — the residue-class
re-anchor does not (and need not) widen discrimination against that
walk; the 12-of-12 claims are scoped to the guard-removal drill and
the current walk's non-vacuity (both true, simulation-verified); (ii)
the "NEXT month" claim conditioned to its 4-of-12 residue clock
months; (iii) the drill row named 2026-10-01→2026-12-31 (the
still-open quarter the drill actually caught). The pinned behavior
byte-identical — the file's tests re-run green unchanged.

### Wave D — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **68th consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI login
  on a freshly minted pair — the register + verify-email ceremony);
- the five-shot screenshot set under `docs/screenshots/`
  (PIL-verified, md5-unique; the login shot needs cookies clear +
  reload — the HttpOnly refresh cookie's silent restore, the P300
  note);
- the `.env.example` sweep (zero drift re-observed);
- the vitest + playwright suites re-verified green via the
  established lanes (no config churn — the lanes are the P295+
  settled shape);
- the corpus re-pin AFTER the definitive runs (the counts are written
  only when observed — pytest 5137 + 2 = 5139 expected, badge
  6617 + 2 = 6619 expected);
- the docs surfaces re-validated for alignment (DEPLOYMENT's quick
  path, the API guide's P301 Addendum, the poster, the dev-sandbox
  skill's session record, the docker family's count rows — this
  wave's code changes carry their doc notes in-step);
- `worklog.md` + `docs/session_608.md` + the CHANGELOG 3.123.0 entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the baseline 5137
collected **+ the Wave-A pins (+2), zero skip, OBSERVED at the final
definitive run** (the p178 row flips green with the expect-lines fix);
vitest **1394** (no web surface change — the suite re-run as the
standing proof); e2e **86/86** (the canonical full runner);
`tsc --noEmit` 0; `eslint` 0; `npm audit` 0 high (both modes);
`make lint` ×3 0; `make lint-mypy` (0/0) + `make lint-mypy-tests`
(the baseline + the new file's own findings owed) +
`make warnings-ratchet` (0/0); census **48/158 dev / 158 policies
both**; `make schema-parity` green (the auth_-scoped 11 dimensions);
screenshots PIL-verified; the badge recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The expect-lines re-aim pins the counts only** (5137 at the
   manifest) — the owner's invocation repairs (the unprivileged leg,
   the image bakes) are preserved verbatim; the alternative (reading
   the manifest at runtime inside the runner) would duplicate the p178
   doctrine's enforcement surface and touch the owner's just-repaired
   script more deeply than the drift row requires.
2. **The isascii guard follows the stamper's doctrine verbatim**
   (`part.isascii() and part.isdigit()`) — the Nd-digit row joins the
   malformed class (skipped), never a numeric-equal parse; the family
   consistency is the fix's own justification.
3. **The archive redaction uses the placeholder-honest marker** — the
   two files' shapes were never live credentials (truncated
   placeholders), so the marker names the placeholder class (not the
   credential-revocation class the P300 marker named for its full
   tokens); the distinction keeps the register honest about which
   rows owe owner-side revocation.
4. **The b3 fix is comment-only** — the fresh-eyes finding was prose
   honesty, not behavior; the simulation-verified substance (12-of-12
   guard-drill + non-vacuity) stands as pinned.
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine).
6. **The z-mirror rebuild stays the owner's** (this wave's code-level
   changes — the isascii guard, the expect-lines, the archive
   redaction — re-validate at the mirror's next run; NO rung to
   apply, v1.2.101 holds).
