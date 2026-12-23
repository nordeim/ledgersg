# REMEDIATION PLAN — P297 (2026-12-23, session 600): the mirror's own truth — the PR pair's verified verdicts + the fresh load's own posture

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every fix is
test/doc/web-test level — the P293/P296 precedent). Three inputs
converge, all re-validated at HEAD `a475d0c4` before planning.

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P296 changeset self-audit (the standing mandate — performed personally this wave; the subagent channel was unavailable, every finding verified at source by direct read + probe)

The pass over commit `ed8a82de` (54 files) + the owner's `a475d0c4`
(5 files): **0 Critical, 0 High, 1 Medium, 2 Low, 3 Info**. The P296
core held everywhere verifiable:

- **Wave B (the named violation)** — `_is_recovery_completion_unique_violation`
  verified at source (`retention_service.py:1055-1077`): the
  cause-walk is exactly the coverage_service/P219 idiom (one
  `__cause__` level, defensive `getattr` on `diag`/`sqlstate`, the
  sqlstate from either surface, the constraint from `diag` alone);
  arm-1's narrowed catch routes the foreign violation to the ONE
  shared outage closure; arm-2's inner-savepoint catch re-raises the
  foreign violation with `reached_link` still False (the publish
  never runs). All ten pins present and non-tautological
  (b1a–b1d/b2/b2b/b2c/b3/b3b/b3c — the matrix the plan specified).
- **Wave C (the one resolution convention)** — the dual-tolerant
  is_file-validated chain verified in the stamper
  (`_stamp_schema_rung.py:45-74`) and the loop-shape member
  (`apply_p286_rung.py:193-210`): the is_file binary arm, the
  dir-with-psql join arm, the which fallback, the typed exit-2
  refusal. Consistent across the family.
- **The owner's sanity-check script** (`docs/z_sandbox_sanity_check.py`):
  parameterized SQL throughout (%s placeholders — no injection), the
  documented dev-default credentials match the mirror's dev posture
  (the ignored-by-design family), no subprocess/shell surface. Clean
  for its purpose.

**The admissible rows (each personally verified at source):**

- **M-1 — the PAD status-header's badge cell** (`Project_Architecture_Document.md:8`):
  the P296 corpus re-pin updated PAD's status line (the counts read
  pytest 5112 · vitest 1390 · e2e 86) but left **badge 6565** — the
  P295 value — while the manifest and AGENTS read **6588**. No gate
  pins this cell (the p159 suite pins the Key Metrics ROW; the p233
  family pins the version cells) — exactly the unpinned-surface
  drift class the corpus family was born to kill. The session_598
  re-pin list named "PAD (the status line, the Backend row, the
  Total row)"; the status line was half-updated.
- **L-1 — the Key Metrics header's stale era label** (AGENTS.md:554 +
  the PAD twin :563): the section header still reads
  "**Key Metrics (P287, 2026-12-22)**" while the row values are
  manifest-pinned P296-current — a historical label that misleads
  (implies the data is the P287 snapshot). Both copies consistent;
  nothing pins the label.
- **L-2 — the mirror's web-container CSS-compile failures
  (Category H)**: the mirror's `npx vitest run` failed
  `shell-compiled-transition-css.test.ts` (4) +
  `design-tokens.test.ts` (2 failed, 10 skipped) + setup failures in
  `settings-page.test.tsx`/`mfa-card.test.tsx`. The
  shell-compiled file imports `tailwindcss` STATICALLY — an engine
  that cannot load in the environment (the container's native-module
  layout) errors the whole FILE instead of degrading honestly. The
  P294 hardening (node env + runtime module resolution) addressed the
  RESOLVER, not the import. The design-tokens file already imports
  dynamically inside `beforeAll` — but a load failure there errors
  every test at setup. The repo's own green-by-default philosophy
  (the playwright B-1 rationale) prescribes the honest skip.

**The Info rows (registered, no action this wave):** the
"Key Metrics" values themselves are manifest-pinned and correct; the
z-mirror docs' procedural content (§1-§12, §14-§18) verified sound
against the codebase (the compose mounts, the env contract, the
quick-reference commands, the sanity workflow); CLAUDE.md's header
stays the deliberate N-3 non-pin.

### The z-mirror PR pair (the owner's feedback — every claim tested, not just read)

The owner's mirror rebuild at `0086835c` (4 containers healthy,
census 48/158) answered **5018 passed / 91 failed / 3 skipped**
(backend) and **1360 / 4 / 10** (web). The PR docs classify the
failures A–I. Every code-fixable claim was **empirically tested** in
the authoring sandbox this wave:

- **PR-2's mechanism claim is DISPROVEN.** The claim:
  `core.app_user` (created at line ~320) "never received SELECT"
  because `ALTER DEFAULT PRIVILEGES` (at ~5226) "only applies to
  future tables". TRUE of `ALTER DEFAULT PRIVILEGES` — but IRRELEVANT:
  the unconditional blanket `GRANT SELECT, INSERT, UPDATE, DELETE ON
  ALL TABLES IN SCHEMA core, coa, gst, journal, invoicing, banking
  TO ledgersg_app` (at ~5203, present in the schema since the repo's
  origin commit `2c4dc6bf`) covers EVERY table existing at load
  time — app_user included. **The fresh-load probe** (a scratch DB
  loaded with the CURRENT `database_schema.sql`, exactly as
  `02-test-db.sh` loads it): ledgersg_app holds SELECT+INSERT+UPDATE
  on core.app_user (DELETE revoked by the v1.2.72 quartet — the
  correct §15 posture), and **ZERO tables are missing SELECT** — the
  "~20 tables found missing SELECT" follow-up audit does not
  reproduce on any fresh load of any historical version of the file.
  The mirror's observed gaps came from the mirror's OWN environment
  repairs (the procedure doc §13's Category G workaround — the
  one-time GRANT ALL then "restore the §15 restrictive posture" step
  over-revoked on that volume). The owner's committed explicit grant
  (a475d0c4, labeled P298 — kept verbatim) stays as harmless
  belt-and-braces; the follow-up grant batch is DROPPED (disproven).
- **PR-1's Category B root cause is NOT the claimed code gap.** The
  claim: conftest.py "never executes SET LOCAL app.current_org_id"
  so TenantModel writes violate RLS — "Fix type: Code (tenant_context
  fixture)". **The empirical test**: `test_audit_log_insert_policy_p64.py`
  run as `DB_USER=ledgersg_app` reproduces the mirror's exact failure
  ("new row violates row-level security policy for table
  document_sequence"); the same file as `DB_USER=ledgersg` (the
  canonical invocation) passes **7/7**. The ROOT CAUSE: the z-sandbox
  compose's shared `x-dev-env` anchor sets `DB_USER: ledgersg_app`
  (docker-compose-z-dev-sandbox.yml:32) for the API service — a
  pytest run inside `z_sandbox_api` that does not override DB_USER
  inherits the serving role, under which FORCE RLS applies and the
  test-setup privileges are absent (Category G's own root cause —
  the same inheritance). The suite's contract is the superuser
  invocation (the A05 doctrine's testing twin: the serving role
  never serves AND never runs the suite); the canonical invocation is
  ALREADY documented (the procedure §8's `-e DB_USER=ledgersg` +
  `docker/run_z_sandbox_tests.sh:356` sets it explicitly).
  **FIX-1 (the tenant_context fixture) is NOT adopted** — it treats
  a non-bug (the suite is green at the canonical invocation;
  5112/5112) and would require touching ~25 test files to run under
  a role the suite never runs as.
- **PR-1's Category C (scripts lint) does not reproduce at the
  canonical toolchain**: the three named tests pass **10/10** with
  the pinned ruff 0.15.2 (pyproject.toml:84) — the same version the
  mirror's image builds (`pip install -e ".[dev]"`). The container's
  failure class is invocation/environment. **FIX-2 (ruff --fix
  scripts/) is NOT adopted** — it would churn the scripts tree
  against a clean pinned-version gate.
- **Categories A/E/F (network/Redis/STATIC_ROOT)**: invocation items,
  correctly documented in the procedure §8 (and Category F's class
  was already structurally closed by P295/H-1's STATIC_ROOT rebind).
- **Category D (rung stamp)**: the `02-test-db.sh` chain arms BOTH
  databases at first boot (`UPDATE ... SET applied_by='initdb-apply'`,
  verified at source :294-299); p244's a3 accepts the fresh-boot OR
  the armed row. A volume missing the armed row is volume state, not
  code. No action.
- **Category H**: the one genuinely code-level row — L-2 above.

### The register's standing rows (re-validated at HEAD — all HELD)

The P296 register's held rows stay held (owner-ruling-bound or
measurement-gated): FIN-01 netting, OPS-01 pagination + the
bounded-batch row, BCRS disclosure, SB-I invariants, S-L2
advisory-lock, the step-up sid alignment, the org-FK family beyond
banking.payment, the tax-owner ruling family, the GitHub
branch-protection rows, Django 6.1 (skipped), the dev-mirror posture
family (ignored by design). The z-mirror rebuild row is now
**discharged into this wave's inputs** (the owner's rebuild landed;
its findings are the PR pair above). The P296 registered info rows
(p243's raw env-honour, the ratchet errors-arm copy, the DO-block
race, d2c's PATH-sanitize, f1b/f1c's live-DB coupling, the codemod
indentation, the index text-typed `->>`) all hold with their
rationales.

### The audit-report baseline (unchanged)

No new audit batch (the six 2026-12-21 reports stay the baseline);
their 4 STILL_OPEN partials re-verified CLOSED at HEAD this session:
the live `banking.payment` org FK reads RESTRICT (`confdeltype 'r'`);
`check_docker_health.py` carries EXPECTED_DOMAIN_OBJECTS=48 /
EXPECTED_POLICIES=158; the mirror runner's provenance rewrite reads
`mirror-initdb`; DEPLOYMENT's v1.2.90 ladder row names
`apply_p274_rung.py`.

### The standing probes

The mobile-nav 11-point probe at 375×812 through the real UI login:
**11/11 PASS — the 63rd consecutive no-Tailwind-v4-bug proof** (the
drawer contract live: `transition-[transform,translate,visibility]`
in the DOM, rect.x=0, `transition-property: transform, translate,
visibility`, 9 anchors, body locked, Escape, backdrop, X, link
navigation with auto-close — all first-hand). The environment: both
DBs at v1.2.101 (158 policies), the fresh-load census probe 48|158,
Redis up, the 4-service stack healthy.

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the doc-truth tail (M-1 + L-1) + the structural pin

The in-step convention (corpus re-pins are edits with in-step
comments, no RED state — the P294/P295/P296 doctrine):

1. `Project_Architecture_Document.md:8` — `badge 6565` → `badge 6588`
   (the P297 in-step comment: the P296 re-pin's half-updated status
   line — the counts flipped, the badge cell missed; the class the
   new pin below kills).
2. AGENTS.md:554 + PAD:563 — the section header
   `### Key Metrics (P287, 2026-12-22)` → the era-neutral
   `### Key Metrics (manifest-pinned)` (both copies; the values were
   already manifest-pinned — the label stops claiming a snapshot
   era).
3. **The structural pin** (RED first): a new test in
   `tests/security/test_corpus_pins_p233.py` — the status-header
   line's badge token (`badge \d{4}`) in BOTH AGENTS.md and PAD must
   equal the manifest's `badge_total` (the g-family's manifest
   discipline extended to the last unpinned count surface; the
   At-P-line is re-pinned every wave, so the pin rides the manifest
   the re-pin already updates).

### Wave B — the mirror's own truth (the PR pair's verdicts recorded)

The owner's docs ask for validation; the validation verdicts are
APPENDED (the owner's records preserved verbatim — the verdict
sections are clearly marked):

1. `docs/z_sandbox_mirror_test_PR_to_validate_and_merge.md` — the
   appended validation verdict: NOT MERGED (FIX-1/FIX-2 not adopted —
   the empirically-verified root causes: the `DB_USER=ledgersg_app`
   inheritance from the compose's x-dev-env anchor, and the
   pinned-ruff pass 10/10; the canonical invocation already
   documented at the procedure §8 + `run_z_sandbox_tests.sh:356`).
2. `docs/z_sandbox_mirror_test_PR-2_to_validate_and_merge.md` — the
   appended validation verdict: the grant ALREADY MERGED by the owner
   (a475d0c4 — kept, belt-and-braces); the mechanism claim corrected
   (the blanket GRANT ON ALL TABLES at ~5203 covers app_user on every
   fresh load — the fresh-load probe: zero tables missing SELECT);
   the ~20-tables follow-up DROPPED as disproven; the observed gaps
   attributed to the mirror volume's own posture-repair step.
3. `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`
   — the living runbook's honesty pass: the §13 pitfall table's
   B/C/G/I rows gain the verified root-cause column updates (B and G
   share the DB_USER inheritance root cause; C is the
   pinned-ruff pass; I gains the fresh-load verdict) + the §16
   success-criteria note that the code-fixable set is now EMPTY (the
   remaining mirror deltas are invocation items the §8 command
   already carries).
4. The z-sandbox skill's upstream row (Wave G's re-pin family).

### Wave C — the compile engine's honest skip (L-2, the Category H closure)

The green-by-default doctrine (the playwright B-1 rationale) lands on
the two compile-engine-dependent web tests:

1. `src/components/layout/__tests__/shell-compiled-transition-css.test.ts`:
   the static `import { compile } from "tailwindcss"` becomes a
   guarded dynamic import — a `beforeAll` probe loads the engine; a
   load failure degrades each of the 4 assertions to
   `ctx.skip()` with the named reason (the engine error surfaced in
   the skip log — never a silent pass, never a file-level error).
   Where the engine loads (the sandbox, CI, every standard host) the
   four assertions run UNCHANGED — the gate is not weakened, it
   degrades honestly.
2. `src/__tests__/design-tokens.test.ts`: the same guard around the
   `beforeAll` postcss/tailwind import — the compiled-dependent
   assertions skip with the named reason; the non-compiled assertion
   (the dependency vocabulary check) keeps running.
3. **The pin** (RED first, colocated — no new test FILE, the
   169-file count holds): a guard-shape source pin in
   `design-tokens.test.ts` asserting both files carry the guarded
   dynamic import (the regression pin — a revert to the static
   import fails it).
4. The RED→GREEN drill (the behavioral proof, run once, recorded in
   the session log): temporarily rename `node_modules/tailwindcss` →
   the two files answer SKIPPED-not-ERRORED → restore → green.

### Wave G — the corpus + the owner-mandated deliverables

- The P297 five-shot screenshot set (login/dashboard/reports/
  mobile-dashboard/mobile-nav-open + the drawer contract probe inside
  the capture — the 64th proof).
- The `.env.example` re-sweep (expected: zero new surface).
- The doc-truth corpus re-pin — AFTER the definitive run observes the
  counts (the P295/P296 doctrine): the manifest, README, AGENTS,
  CLAUDE, PAD (the status line INCLUDING the badge cell — the new
  pin enforces it), ledgersg_SKILL project_state, the poster, both
  docker lines, DEPLOYMENT §7, TESTING.md, the hostinger +
  dev-sandbox skills, the z-sandbox skill/summary, the backend
  README.
- The records: worklog + session_600.md + CHANGELOG 3.119.0.
- v1.2.101 HOLDS — NO schema rung this wave; the census HOLDS
  48/158.
- The backend Docker config quartet (compose/02-test-db/backend_api
  _service_docker/check_docker_health): verified aligned this wave —
  no rung, no new probe contract; the only updates are the runner
  expect-lines (the re-pin family).
- Note on numbering: the owner's a475d0c4 schema comment reads
  "P298" (kept verbatim — the owner's own label for their
  mirror-cycle fix); this wave is P297 — the next sequential
  authored wave after P296 (no P297 exists anywhere in the tree).

## §2 The gate matrix (the definitive run)

pytest (bare, `--reuse-db --no-migrations`) — 5112 + 1 (the p233
status-badge pin) = **5113 expected**, ZERO skip, OBSERVED; vitest
**1391** (169 files — +1 the guard-shape pin, no new file); tsc 0;
eslint 0; e2e `npm run test:e2e:full` 86; `make lint` ×3 +
`make lint-mypy` + `make lint-mypy-tests` + `make warnings-ratchet`;
census 48/158 on the fresh-load probe (both live DBs at v1.2.101,
HOLDS); corpus drift gate green AFTER the re-pin (the definitive run
observes it — the new badge pin included); screenshots PIL-verified;
badge **6590** (5113 + 1391 + 86).

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The PR pair's disposition** (over merging FIX-1/FIX-2): the
   empirical evidence (the role-differentiated test runs + the
   fresh-load probe) rules the code-fixable set EMPTY — the honest
   verdict is recorded, the non-bugs are not "fixed" blind (the
   P285 window-rejection precedent: false positives recorded, never
   patched).
2. **The honest-skip guard** (over leaving Category H as
   pre-existing): the mirror is a first-class validation environment
   (the owner's stated goal — the same results validated
   independently); a test that ERRORS where the engine cannot load
   poisons every mirror re-run. The skip is honest (named reason,
   runs everywhere the engine loads) — the repo's own B-1
   philosophy. The settings-page/mfa-card setup failures stay
   REGISTERED (cause unknown — no mirror log; never blind-fixed).
3. **The badge pin rides the manifest** (over pinning literal 6588):
   the manifest is the re-pin's own source of truth — the pin
   survives every future wave without editing.
4. **The Key Metrics header neutralized** (over stamping the current
   era): a dated era label re-goes-stale every wave; the
   manifest-pinned wording is the drift-proof shape.
5. **The corpus re-pin AFTER the definitive run** (the P295/P296
   doctrine): the counts are written only when observed.
