# REMEDIATION PLAN — P302 (2026-12-25, session 610): the guard's own completion — the leading-zero clause + the register's feedback rows

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every fix is
check/test/doc level — the P293/P296…P301 precedent). The inputs are
TWO: the standing mandate's **P301 changeset self-audit** (commit
`b15eeebd` over the three channels — a fresh-eyes subagent pass, a
personal source verification of every finding, the register
re-validation) **and the owner's post-P301 audit landing** (owner
commit `a5b2a19c` — `docs/session_609.md` + the consolidation
register's wave-3 re-validation section §13, the first
bidirectional round: the register's findings drove P299/P300
remediations the register then verified).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P301 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **F1 the E111 guard's PARTIAL doctrine alignment (the fresh-eyes headline)** | `config/settings/base.py:855-858` — the P301 guard `part.isascii() and part.isdigit()` is only PART of the family's canonical `_is_canonical_tuple` (`scripts/_stamp_schema_rung.py:102-110`), which ADDITIONALLY rejects `len(part) > 1 and part.startswith("0")` (the leading-zero clause, its own docstring naming `'1.02.99'` in the rejected set). A DB-reachable row `'1.2.0101'` (the column is `version VARCHAR(20)` with no format CHECK) passes the P301 guard, parses `int('0101')` → 101 → the tuple (1, 2, 101) EQUATES the file header v1.2.101 → the check answers `[]` — the FALSE SILENT, the exact masking class the P301 t4 pin closes for the Nd shape | **Confirmed RED live by this session's own probe**: a stubbed `('1.2.0101',)`-only ledger → `check_schema_rung_ledger()` → `[]` (the false silent; the drift masked); the stamper's extra clause re-read at source; the module's own docstring ("the one-line family alignment") and the API-guide addendum ("the `_is_canonical_tuple` shape") both overstate the alignment | **ACTIONABLE — Wave A** (the leading-zero clause joins the guard + the t5 pin, RED-first: the `'1.2.0101'`-only ledger answers the "none (no readable rung rows)" warning posture, never the silent) |
| **F2 the b3 docstring's INVERTED month-set (the P301 Wave C prose fix installed a fresh wrong claim)** | `tests/gst/test_missing_periods_quarterly_p298.py:168-171` — "the registration month is ITSELF a calendar anchor on the 4 residue-matching clock months {Mar, Jun, Sep, Dec} and one month earlier on the rest" — doubly wrong: the anchor is AT-OR-AFTER the registration month (never "earlier" in any reading), and the residue arithmetic (`steps = m % 3`, `anchor_m = m if steps == 0 else m + (3 - steps)`) puts the ITSELF-anchor on the residue-0 clock months **{Jan, Apr, Jul, Oct}**, the NEXT month on {Mar, Jun, Sep, Dec}, and TWO months later on {Feb, May, Aug, Nov} — the sets are swapped and the direction inverted; the "~4-6 months before today" range is actually ~5-7 (the first period ends 4.8-6.8 months back) | **Confirmed by independent derivation** (the anchor arithmetic re-derived from `return_service.py:5217-5221` personally: `(month − 1) % 3` — Jan/Apr/Jul/Oct → 0 → itself; Mar/Jun/Sep/Dec → 2 → +1; Feb/May/Aug/Nov → 1 → +2) + the fresh-eyes 12-clock-month simulation table agrees | **ACTIONABLE — Wave B** (comment-only: the set corrected to {Jan, Apr, Jul, Oct}, the NEXT/+2 mapping stated, the range corrected to ~5-7 months — the pinned behavior byte-identical) |
| **F3 the refresh summary's mislabeled session-log row** | `docker/z_sandbox_last_refresh_summary.md:84` — the row's file label still reads "`docs/session_606.md`: latest numbered session log" while its own parenthetical was re-aimed to session_608 (the P301 wave); the lineage omits `docs/session_607.md` (the owner's P300 narrative) and `docs/session_608.md` (the P301 log itself) | **Confirmed at source** (the label/parenthetical mismatch quoted; the P300-era label was coherent then, incoherent after the P301 re-aim) | **ACTIONABLE — Wave B** (relabel to `docs/session_608.md` + the 607/608 lineage rows — this wave's re-pin re-aims it to session_610 anyway; the row becomes coherent) |
| **F4 the z-sandbox SKILL's misattributed P301 parenthetical (duplicated)** | `docker/z-sandbox-tests-execution_SKILL.md:39-74` — two back-to-back near-identical blocks both labeled "the **P301** upstream brief … 5139/1394/86" while the descriptive parenthetical still carries the P300 wave's content ("the boot gate's own arithmetic … the E111 lexical-max repair … the CON-C3 archive-tier JWT redactions, the b3 clock re-anchor") — the label was re-aimed mechanically, the content was not | **Confirmed at source** (both blocks quoted) | **ACTIONABLE — Wave B** (the parenthetical updated to the P301 content + the duplicate collapsed into one block; this wave's re-pin re-aims the counts anyway) |
| **F5 the certification-copy count discrepancy (commit message vs landed docs)** | the `b15eeebd` commit message says "the interim run's 2 stragglers … all corpus gates 51/51" while session_608/CHANGELOG/worklog say "5136 passed + 3 re-pin-owed … 27/27 across p213/p228/p235/p178/p300/p301" | Confirmed (two surfaces, same observations, different counts — the message was written at a different moment of the same run) | REGISTERED (immutable history; the next wave's certification copy reconciles the phrasing — the interim straggler count is quoted from the LAST interim observation, the re-pin-owed count from the definitive one) |
| **F6 the Hostinger skill's arithmetic fossil** | `docs/ledgersg-hostinger-vps-deployment_SKILL.md:562` — "→ 4785 passed + this 1 = 5139/5139" — the `4785` summand is a stale P294-era fossil re-aimed every wave while the summand never re-derived (4785 + 1 ≠ 5139) | **Confirmed at source** (`git log -L` per the fresh-eyes: the tail evolved across ≥6 waves, the summand never) | **ACTIONABLE — Wave B** (the arithmetic framing re-derived honestly: the full suite reads 5139/5139; this wave's re-pin re-aims it to 5140) |
| **F7 the "tree-wide scan" wording overstates the sweep's scope** | the P301 surfaces (`scripts/status_manifest.json` note, `apps/backend/backend_api_service_docker.sh:28-29` comment) say "the tree-wide scan now answers ZERO for real" while the actual P301 gate was `grep -rn eyJ docs/archive/`; a tree-wide `rg eyJ` still matches 15 files (all narrative/redaction-marker prose, no literals) — the exact scope-honesty class the wave's own F2 lesson names | **Confirmed by grep** (the scope named in the plan and the CHANGELOG row — `docs/archive/` — but not in the manifest note / the docker script comment) | **ACTIONABLE — Wave B** (the wording names the sweep's file scope — "the docs/archive sweep answers ZERO"; the manifest note rides this wave's re-pin) |
| F8 the t3 header coupling | the P301 t3 pin's stub tracks the live schema header (`'1.2.101'` asserted silent) — the pin re-aims at every rung bump | Confirmed — the family's documented convention (the P300 posture) | registered |
| F9 the pre-existing stale cells | AGENTS/PAD "Last Updated: 2026-12-23" (the N-3 head-drift doctrine — the cells are wave-invariant by convention since P299); README "Latest Milestone" heads P293; the poster's "41 audit-covered tables" header vs the "40" foot-prov; `database_schema.sql:10092`'s ledger COMMENT (the P301 D1 row, rung-bound) | Confirmed — all pre-existing classes; the last three waves left the cells deliberately | registered (D1 stays rung-bound; the poster header cell rides this wave's poster edit if touched) |
| F10 the loose `isdigit()` sites outside the version family | `tests/security/test_reports_own_coherence_p291.py:714` (the repo-controlled schema banner — ASCII in practice, no int() consumer); `apps/coa/serializers.py:126,171` + `apps/peppol/models.py:280`/`serializers.py:52` (user-input validators, no int() parse downstream) | Confirmed — none is the E111 family (no crash path, no tuple-equate path); the audit's requested scopes (`config/`, `scripts/`) answer ZERO remaining loose sites | registered (not the family; the next isdigit-class pass picks them up if a consumer ever parses) |

**The fresh-eyes pass's clean dimensions, recorded (all personally
re-verified where material)**: the A1 expect-lines re-aim exact (three
`5135→5139` sites; the owner's class-M invocation repairs intact —
`-u 65534:65534`, `HOME=/tmp`, the nobody-owned ruff cache, the
psql shim, the image bakes); the P301 pins real and non-tautological
(both executed RED on the pre-fix tree by simulation; the mock seam
effective); the corpus arithmetic coherent (5137+2=5139;
5139+1394+86=6619) across all primary count surfaces; the redactions
complete (`rg eyJ docs/archive/` → 0; exactly 5 P301 markers; no
credential-shaped literals added); the 5 screenshots valid and
md5-unique; the `backend_api_service_docker.sh` hunk comment-only;
the Wave C pinned behavior byte-identical (the file re-runs 9/9 green
— re-observed this session); the version/session cells coherent.

### The owner's wave-3 register — the feedback rows re-validated at HEAD (this session)

| The register's row | This session's re-validation at HEAD (`a5b2a19c`) | Disposition |
|---|---|---|
| **§8 row 22 (the H5 refinement — the recipe's auth_-sensitive census form)** | the register's named durable fix: "the recipe's verification query should adopt the runner's `auth_`-excluding form" — **confirmed at source**: the procedure doc's §6 step-3 (`:223`, `:231`), the §20-adjacent restore verification (`:926`), and two more census sites (`:762`, `:1025`) all carry the UNFILTERED `information_schema.tables` form; a pytest-touched volume reads 50 (the `core.auth_group`/`core.auth_group_permissions` residue) → the operator false-alarms "partial restore"; the runner's own form (`run_z_sandbox_tests.sh:193-197`) carries the full `pg_class` excluding shape (django_%, auth_%, token_blacklist_%) | **ACTIONABLE — Wave C** (the recipe's census queries adopt the auth_-excluding form, scoped minimally per the register's own wording — the P299 parity-gate scoping precedent) |
| **§13.2 the C3 residual "narrows to 2 fragments"** | **superseded by P301 already**: the wave-3 register was written at the pre-P301 tree (`1dc5f15c`); P301 Wave B redacted exactly those 5 literals — this session re-verified `rg eyJ docs/archive/` → **0** at HEAD | closed (the register's next wave re-observes it) |
| **§8 row 21 (the durable sweep pattern)** | `eyJ[A-Za-z0-9_.-]{20,}` — the detection pattern that covers the `eyJ0eXAi` header class the wave-2 pattern missed | adopted as THIS wave's QA sweep pattern (the plan's gate matrix names it) |
| **§13 the `.before` hygiene row** | `docker/run_z_sandbox_tests.sh.before` (28,124 bytes, owner-committed in `1dc5f15c`) — the runner's pre-repair snapshot; a second committed copy of the published fallback line; only narrative references (no test/pin reads it) | REGISTERED (the register's own disposition: "fold into the C1 remediation's file set" — the CON-C1 remediation is owner-side; deleting the owner's snapshot ahead of that remediation is not this wave's call) |
| CON-M2's FROM-version pre-check residual | the pre-P244 rung scripts' census-after-DDL family — the standing registered row | registered (the standing disposition) |
| the register's open rows (C1, C2, H1, H2, H4, M1, M3, M5, M6, M7, L1, L3, L5, L6, L7, I1–I3) | all owner-side or ruling-bound; the dev/demo-posture family ignored by design per the standing instruction (the z_sandbox env settings unchanged) | HELD |

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the PAT + lineage revocations,
the git-history scrub decision, branch protection, the dev-mirror
posture family); the tax-owner ruling family (the staggered-cycle
ASSIGNMENT row — a data-entry fact), FIN-01 netting, OPS-01 pagination,
BCRS disclosure, SB-I invariants, S-L2 advisory-lock, the step-up sid
alignment, the org-FK family, the p243 family's raw env-honour, the
parity gate's fixed scratch name + hardcoded census ratchet, A2
status-blind membership, the dropped VERBOSITY belt, the CI-lane
follow-ups, D1's ledger COMMENT row (rung-bound), D2's mint family
boundary (p130/p34/p286 sites), D3's views-dimension exclusion (the
latent — this wave's scoping pass is DOC-side, the recipe, not the
parity script; the row keeps its named trigger), the t1 header
coupling + the equal-tuple tie rendering (the I-class rows), the
fresh-eyes F5/F9/F10 rows above, and the `.before` hygiene row.
Django 6.1 stays skipped (the standing instruction — the owner's
concerns doc's staged-upgrade recommendation consulted at P301,
out of scope); the z-mirror rebuild stays the owner's (this wave's
code-level change — the leading-zero clause — re-validates at the
mirror's next run; NO rung to apply).

### The environment (this session)

The recycle kept the services alive again: rootless **PG 17.12** up
(census re-observed **48/158 on BOTH databases** — the auth_-residue
clean after the P301 definitive run), **Redis 7.2.5** up (+PONG
re-observed), the backend **.venv** intact (Django 6.0.11), the web
node_modules intact, both dev servers live (the API health `healthy`
+ database `connected`; the standing W001 the only `manage.py check`
issue). Baseline gates observed before any change: pytest
**5139/5139** (zero skip, 586s) · vitest **1394/1394** (169 files,
zero runtime warnings) · e2e **86/86** (the canonical
`npm run test:e2e:full` minted-credentials runner, 6.5m, the logout
blacklist teardown green) · tsc 0 · eslint 0 · `npm audit` 0 (both
modes) · `make lint` ×3 0 · `make lint-mypy` 0/0 +
`lint-mypy-tests` 3428/3428 · `make warnings-ratchet` 0/0 ·
`make schema-parity` **PARITY** (the 11 normalized dimensions; the
direct invocation with the PG env contract — the make lane needs
`PGUSER/PGPASSWORD/PGHOST` exported) · census 48/158 both DBs.

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the guard's completion (F1)

The leading-zero clause joins the ledger-side guard verbatim from the
stamper's `_is_canonical_tuple`: the guard becomes
`part.isascii() and part.isdigit()` AND NOT
(`len(part) > 1 and part.startswith("0")`) — i.e. the row `'1.2.0101'`
joins the malformed class (skipped boot-safely), never a
numeric-equal parse that equates the file header and masks drift.
**RED first** — one new pin
(`tests/security/test_e111_rung_drift_p301.py` — the same file, the
family's home, the same stub seam):

- **t5 — the leading-zero skip pin**: a stubbed ledger holding ONLY
  `('1.2.0101',)` answers the "none (no readable rung rows)" warning
  posture — the row is malformed under the FULL doctrine, never the
  tuple (1, 2, 101) that equates the file header v1.2.101 and masks
  the empty-ledger drift. RED on the current tree (observed live by
  this session's probe: `[]` — the false silent).

GREEN: the one-clause guard; the family slice re-runs green (the
p300/p301 pins + the new t5 — the E111 family home 23/23 expected).

### Wave B — the prose honesty rows (F2, F3, F4, F6, F7)

- **F2** (comment-only, `tests/gst/test_missing_periods_quarterly_p298.py`):
  the month-set corrected to **{Jan, Apr, Jul, Oct}** (the
  residue-0 clock months — the registration month is ITSELF the
  anchor), the mapping stated honestly (the NEXT month on
  {Mar, Jun, Sep, Dec}; TWO months later on {Feb, May, Aug, Nov}),
  the "~4-6 months" range corrected to ~5-7 months; the pinned
  behavior byte-identical (the file re-runs 9/9 green).
- **F3** (`docker/z_sandbox_last_refresh_summary.md`): the
  session-log row relabeled `docs/session_606.md` → the honest
  newest-first lineage (the 607/608 rows added; this wave's re-pin
  re-aims the row to session_610).
- **F4** (`docker/z-sandbox-tests-execution_SKILL.md`): the P301
  parenthetical corrected to the P301 wave's actual content (the
  mirror's arithmetic + the isascii guard) and the duplicated
  back-to-back block collapsed to one; the counts re-aimed by this
  wave's re-pin.
- **F6** (`docs/ledgersg-hostinger-vps-deployment_SKILL.md:562`): the
  arithmetic row re-derived honestly (the full-suite total named; the
  stale `4785` summand dropped) and re-aimed by this wave's re-pin.
- **F7** (the manifest note + the `backend_api_service_docker.sh`
  comment): the sweep wording names its file scope ("the
  `docs/archive/` eyJ sweep answers ZERO") — the scope-honesty fix;
  the manifest note rides the re-pin.

### Wave C — the register's feedback row: the recipe's census scoping (§8 row 22)

The procedure doc's census sites (`docs/
z_sandbox_mirror_deployment_and_test_execution_procedure.md` — §6
step-3 `:223`/`:231`, the §20 restore verification `:926`, the two
more sites `:762`/`:1025`) adopt the auth_-excluding form
(`AND table_name NOT LIKE 'auth\_%'`) with the residue comment (the
pytest `--reuse-db` `core.auth_group`/`core.auth_group_permissions`
residue — the false "partial restore" alarm at 50 vs 48 the register
measured live). Sibling site in-step: the dev-sandbox SKILL's own
census probe (`:306` — this wave's own environment doc, its §3
convention). The TROUBLESHOOT_HF_SPACE.md sites (`:668`/`:692`) — the
same class on the retired HF-space surface — REGISTERED (out of the
named feedback's scope).

### Wave D — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **69th consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI login
  on a freshly minted pair — the register + verify-email ceremony);
- the five-shot screenshot set under `docs/screenshots/`
  (PIL-verified, md5-unique; the login shot needs cookies clear +
  reload — the HttpOnly refresh cookie's silent restore, the P300
  note);
- the `.env.example` sweep (zero drift re-observed — the root index +
  both app templates);
- the vitest + playwright suites re-verified green via the established
  lanes (no config churn — the P295+ settled shape; the baseline runs
  observed above);
- the corpus re-pin AFTER the definitive runs (the counts are written
  only when observed — pytest 5139 + 1 = 5140 expected, vitest 1394
  holds, e2e 86 holds, badge 6619 + 1 = 6620 expected);
- the docs surfaces re-validated for alignment (DEPLOYMENT's quick
  path, the API guide's P302 Addendum, the poster, the dev-sandbox
  skill's session record, the docker family's count rows, the
  backend Docker four-piece's count-bearing surfaces);
- `worklog.md` + `docs/session_610.md` + the CHANGELOG 3.124.0 entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the baseline 5139
collected **+ the Wave-A pin (+1), zero skip, OBSERVED at the final
definitive run**; vitest **1394** (no web surface change — the suite
re-run as the standing proof); e2e **86/86** (the canonical full
runner); `tsc --noEmit` 0; `eslint` 0; `npm audit` 0 (both modes);
`make lint` ×3 0; `make lint-mypy` (0/0) + `make lint-mypy-tests`
(3428/3428 + the pin file's own zero-new-findings) +
`make warnings-ratchet` (0/0); census **48/158 both DBs**;
`make schema-parity` green (the auth_-scoped 11 dimensions, the direct
invocation with the PG env contract); the corpus credential sweep
**the durable pattern `eyJ[A-Za-z0-9_.-]{20,}` tree-wide** → zero
live literals (the register's row-21 pattern adopted); screenshots
PIL-verified; the badge recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The leading-zero clause follows the stamper's doctrine
   verbatim** (the full `_is_canonical_tuple` guard now aligned
   clause-for-clause) — the family consistency is the fix's own
   justification; the alternative (a tuple-equality post-check)
   would duplicate the doctrine the stamper already owns.
2. **The F2 fix is comment-only** — the fresh-eyes finding was prose
   honesty (the inverted set), not behavior; the
   simulation-verified substance (the 12-of-12 invariants) stands as
   pinned. The wave re-derives the mapping from the anchor arithmetic
   personally (recorded in §0).
3. **The recipe's census scoping is minimal** — the auth_-excluding
   form only (the register's own wording), NOT the runner's fuller
   pg_class shape (django_%, token_blacklist_%) — the recipe's sites
   verify fresh-boot/post-restore volumes where only the auth_
   residue is the realistic contaminant; adopting the fuller shape
   would widen the edit without a named finding behind it.
4. **The `.before` file stays** — the register's own disposition binds
   it to the CON-C1 remediation (owner-side); this wave does not
   delete the owner's snapshot ahead of that remediation.
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine).
6. **The z-mirror rebuild stays the owner's** (this wave's code-level
   change — the leading-zero clause — re-validates at the mirror's
   next run; NO rung to apply, v1.2.101 holds).
