# REMEDIATION PLAN — P299 (2026-12-25, session 604): the prescribed grid's own disclosure — the P298 changeset self-audit's validated set + the standing deliverable wave

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every fix is
service/test/script/doc level — the P293/P296/P297/P298 precedent). The
input is the **P298 changeset self-audit** (the standing mandate): commit
`455f286e` audited over the three channels — a fresh-eyes subagent pass,
a personal source verification of every finding, and the register
re-validation. No new audit report landed after the consolidated corpus
(`Independent_Code_Review_Audit_Report_2026-12-23_consolidate_validated_finding.md`,
owner commit `088a50bf`); its roadmap's actionable rows were all
executed or registered by P298, and its residual-risk point (a) — "no
Django stack ever executed the backend suite" — is answered by this
sandbox's P298 gates (5124/1393/86 observed).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P298 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **A1 the anchor contradiction** | `get_missing_filing_periods` anchors the quarterly cycle on the REGISTRATION month; the docstring justifies it with "IRAS's own assignment is a tax-owner fact **the org model does not carry**" — but `Organisation.gst_prescribed_offset_months` EXISTS (P111/v1.2.19, `organisation.py:123-127`, the IRAS-assigned prescribed accounting period offset) and is the anchor of the whole prescribed-grid family: `create_return_periods` (`return_service.py:922` — `(m − offset) mod 3 == 0`), `current_prescribed_period` (`return_service.py:725-785`), `last_ended_prescribed_period` (`dashboard_service.py:613-620`) | **Confirmed at source** (the model field, the CHECK bound 0-11, the P111 comment "the assignment is IRAS's"); the P298 disclosure is the family's odd one out — for a NULL-offset org registered Feb it walks Feb/May/Aug/Nov while the create path generates Apr/Jul/Oct/Jan (membership is `period_start` equality: every walked period reads "missing" forever, every real return's start is never credited) | **ACTIONABLE — Wave A** (the wave's one product-code bug: re-anchor the disclosure on the org's own prescribed grid) |
| A2 membership semantics | `existing` = all `period_start`s status-blind (a DRAFT stub suppresses a genuinely missing period) and span-blind | Confirmed at source (pre-existing since P243, unchanged by P298) — a statutory-shape refinement (status-blind is the conservative direction: a DRAFT return IS an unfiled statutory return, so suppression is honest); the span-blindness dies at Wave A's grid alignment | registered (the status-blindness is the honest default; noted) |
| **B1 b3's docstring claim** | `test_b3`'s docstring says "RED on the unfixed tree" — it passes the pre-fix tree in 8 of 12 months (the walk's cursor lands on a calendar-quarter month in Jan/Apr/Jul/Oct only) | **Confirmed by simulation** (today 2026-12-25: the pre-fix walk lists only Oct 1–Oct 31, all `period_end < today` → b3 green pre-fix) | **ACTIONABLE — Wave B** (the honest docstring; the invariant pin stays) |
| **B2 the banking guard pin's comment inflation** | the P298 guard counts `aria-describedby={undefined}` matches in `banking-client.tsx` and asserts `>= 4` — the file holds **8** matches (4 real attributes + 4 inside the P298 comments themselves); deleting all four real attributes still passes | **Confirmed at source** (8 matches; lines 457/496/616/642 the attributes, 464/500/620/646 the comments) | **ACTIONABLE — Wave B** (the pin re-aimed at the BEHAVIOR — the console warning the fix kills — comment-immune) |
| **B3 the bulk query's missing pin** | `test_b4`'s docstring claims "one values_list, never a per-period .exists()" but asserts set-membership only — an N+1 regression passes | Confirmed at source (no query-count assertion in the file) | **ACTIONABLE — Wave B** (the `CaptureQueriesContext` pin — the P113 convention) |
| **C1 `_psql()` unvalidated `PG_BIN`** | `schema_parity_check.py:131-137` returns `PG_BIN` verbatim — a set-but-bogus value dies as an untyped `FileNotFoundError` (the P296 doctrine: every seam answers the TYPED refusal) | **Confirmed at source** (no `is_file` check; contrast `apply_p288/p294`'s own `_psql()`) | **ACTIONABLE — Wave C** |
| **C2 the drift/infra exit collision** | the fresh-schema-load failure `return 1` — the code the script's own contract reserves for DRIFT (infra failures are exit 2); CI sees nonzero either way but the two conditions are indistinguishable | Confirmed at source (`:216-221`) | **ACTIONABLE — Wave C** |
| **C3 `PGUSER` interpolated unquoted into SQL** | `CREATE DATABASE … OWNER {os.environ.get('PGUSER', …)}` — a hostile env value executes extra statements server-side | Confirmed at source (code-level; exploit requires a hostile operator env) | **ACTIONABLE — Wave C** (identifier validation, the typed refusal) |
| **C4 the finally-drop's silent failure** | the scratch-DB drop's returncode is discarded — a failed drop leaks `parity_probe_scratch` beside a green PARITY | Confirmed at source (`:271-278`) | **ACTIONABLE — Wave C** |
| D1 p288's dropped `VERBOSITY=verbose` belt | the delegation to `_rung_pre_flight` dropped the old gate's verbose belt; the `"42P01"` literal can no longer fire at default verbosity — the text-match belt ("does not exist" + "relation") still catches the class | Confirmed at diff; verdict equivalence REASONED (the text match is the belt that remains) | registered (info row — no code change warranted) |
| D2 the monthly mid-month anchor | P298 floors monthly to the reg month — a mid-month registrant's reg month is disclosed "missing" though the create path's P158 forward anchor never creates it | **Confirmed at source** (create path: day-1 → same month, mid-month → NEXT month; the disclosure floors regardless) | **ACTIONABLE — Wave A** (the monthly arm joins the family's forward anchor) |
| D3 the stale shared-module docstring | `_rung_pre_flight.py:17-19` still says "p288/p294 keep their inline gates as the reference implementations" — false since the P298 delegation | Confirmed at source | **ACTIONABLE — Wave D** |
| I-class | the 11 pre-P244 scripts' raw `PG_BIN` honour (the p243 portability contract, registered); the fixed scratch name + the hardcoded census ratchet (the family convention); the disclosure's unbounded list for very-long-registered orgs (pre-existing) | Confirmed; all registered family conventions | registered |

**The register re-validation** (the standing rows, all HELD): the
owner-side immediate actions (PAT + lineage revocation, the git-history
scrub decision, branch protection); the tax-owner ruling family,
FIN-01 netting, OPS-01 pagination + the bounded-batch row, BCRS
disclosure, SB-I invariants, S-L2 advisory-lock, the step-up sid
alignment, the org-FK family beyond banking.payment, the
dev-mirror posture family (ignored by design), Django 6.1 (skipped),
z-mirror rebuild (the owner's, independent — this wave acts only on
the self-audit's reported findings), the H-04 corpus-edit row, the
v1.2.89→ladder parity harness (the CI-lane follow-up), and the mirror
web-container's settings-page/mfa-card setup failures (cause unknown).

### The environment (persisted across the session recycle)

The substrate survived the recycle: rootless PG 17 live (both databases
loaded, census **158 policies re-observed this session**), Redis
7.2.5 live, the backend venv + the web node_modules intact; the dev
servers restarted for the mobile-nav probe (below).

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the prescribed grid's own disclosure (A1 + D2 — the wave's one product-code fix)

`get_missing_filing_periods` joins the prescribed-grid family:

- **QUARTERLY** — the cycle anchors where `(m − offset) mod 3 == 0`
  (absolute months; `offset = org.gst_prescribed_offset_months`, NULL =
  the calendar grid Jan/Apr/Jul/Oct), the FIRST period at-or-after the
  registration month on that grid (day-insensitive — the create path's
  own quarterly branch), each period running 3 calendar months. The
  pre-fix registration-month anchor walked a grid the create path
  never generates: for a NULL-offset org registered Feb it named
  Feb/May/Aug/Nov "missing" forever while every real return's
  `period_start` (Apr/Jul/Oct/Jan) was never credited.
- **MONTHLY** — the first period is the registration month when the reg
  date is day-1, else the FOLLOWING month (the create path's own P158
  forward anchor — a mid-month registrant's reg month is not a
  prescribed period; the pre-fix floor disclosed it "missing").
- The docstring's false justification is corrected in-step: the org
  model DOES carry the IRAS assignment (`gst_prescribed_offset_months`,
  P111 — "the assignment is IRAS's"); the standing tax-owner row that
  remains is the staggered-cycle ASSIGNMENT for orgs whose offset is
  NULL but whose real-world cycle is staggered (a data-entry fact, not
  a model gap).
- The re-aim: `test_b2` pinned the P298 bug shape (Feb reg → Feb→Apr);
  the corrected contract reads Feb reg + NULL offset → **Apr→Jun**
  (Feb/Mar are not prescribed periods for a calendar-aligned org).
  The standing pins verified re-green under the fix: `test_g4`/`test_g6`
  (day-1 monthly regs), b1/b4 (Jan regs — calendar anchors), b3/b5
  (assertion-based).

New RED-first pins (`test_missing_periods_quarterly_p298.py` gains the
P299 class; the b2 re-aim lands in the same file):

1. **a1 — the offset grid**: an offset=1 (Feb/May/Aug/Nov grid) org
   registered 2026-01-15 — the first missing period is **Feb→Apr**
   (the first offset-grid anchor at-or-after January), never Jan→Mar
   (the P298 registration-month walk). RED on the current tree.
2. **a2 — the NULL-offset non-anchor registrant**: the b2 re-aim —
   Feb reg, NULL offset → Apr→Jun, and Feb/Mar NEVER appear as period
   starts. RED on the current tree.
3. **a3 — the monthly forward anchor**: a monthly org registered
   2026-01-15 → the first period is **2026-02-01**; January never
   appears (the create path's own first period). RED on the current tree.
4. **a4 — the create-grid parity** (the contract pin): for an offset
   org, `create_return_periods` from the reg date, then the
   disclosure's grid must name NO period start outside the create
   path's own starts — the alignment invariant that failed. RED on the
   current tree (create's first start is Feb; the disclosure names Jan).
5. **a5 — the query-count pin** (B3): `CaptureQueriesContext` over a
   long-registered org — the count is N-independent (org fetch + the
   ONE bulk fetch). GREEN on the current tree (the owed regression
   guard — an N+1 reintroduction fails it).

### Wave B — the test-quality repair (B1 + B2)

- The banking guard pin re-aimed at the BEHAVIOR: a `console.warn`
  spy opens each of the four dialogs (the existing P19/FE-H1 opens)
  and asserts NO Radix `Missing … Description … aria-describedby`
  warning — comment-immune (deleting the attribute re-fires the
  warning; deleting the comments changes nothing).
- `test_b3`'s docstring claim corrected to the honest shape (it pins
  the invariant; it discriminates only in the four calendar-quarter
  months — the P298 wave's own RED observation was in one of them).

### Wave C — the schema-parity exit contract (C1-C4)

`scripts/schema_parity_check.py`:

- `_psql()` validates the resolved path `is_file` (the P296 doctrine —
  a bogus `PG_BIN` answers the TYPED refusal, exit 2, never an
  untyped traceback);
- the fresh-schema-load failure exits **2** (infra — "the comparison
  itself could not run"), distinct from drift's exit 1;
- `PGUSER` is validated as a bare SQL identifier (letters, digits,
  `_`, must start with a letter/underscore) before interpolation — a
  hostile value answers the typed refusal;
- the finally-drop's failure is LOUD: stderr + exit 2 (a leaked
  scratch DB never rides a green PARITY).

New pins (`tests/security/test_schema_parity_contract_p299.py`): the
identifier validation matrix, the `_psql` is_file contract, and the
exit-code mapping (2 vs 1) — the script's own contract as source-level
pins (the P296 guard-shape convention).

### Wave D — the doc-truth tail (D3 + the in-step docstrings)

- `_rung_pre_flight.py`'s stale "p288/p294 keep their inline gates"
  line corrected (they delegate — the module IS the reference);
- the return_service docstring + the P298 test file's module docstring
  corrected in-step with Wave A (the "least-assumption registration
  month" narrative retired);
- the CHANGELOG 3.121.0 entry names the P298 entry's wrong claim (the
  release records stay frozen; the correction lands in the next
  entry — the corpus-tail convention).

### Wave E — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **66th consecutive**
  no-Tailwind-v4-bug proof) + the five-shot screenshot set under
  `docs/screenshots/`;
- the `.env.example` sweep (zero drift re-observed);
- the vitest + playwright configs re-verified green (the standing
  mandate — established lanes, no churn);
- the corpus re-pin AFTER the definitive runs (the P295/P296/P297/P298
  doctrine — the counts are written only when observed);
- the docs surfaces re-validated for alignment (DEPLOYMENT's quick
  path, the API guide, the poster, the dev-sandbox skill, the docker/
  family) — this wave's code changes carry their doc notes in-step.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the P298 baseline **5124
+ the Wave-A/B/C pins, zero skip, OBSERVED at the final definitive
run**; vitest **1393 + the Wave-B pin**; `tsc --noEmit` 0; `eslint` 0;
`npm audit` 0 high (the P298 closure holds); `make lint` ×3 0;
`make lint-mypy` (0/0) + `make lint-mypy-tests` (3428) +
`make warnings-ratchet` (0/0); census **48/158 both DBs at v1.2.101**
(NO rung); `make schema-parity` green (Wave C's own gate re-run);
`make substrate-reset` untouched; screenshots PIL-verified; the badge
recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The disclosure joins the create path's grid** (not the reverse):
   the create path is the product's own prescribed-period generator
   (P111/P158 — the IRAS doctrine "the assignment is IRAS's"); the
   disclosure is a DERIVED surface and must walk the same grid. The
   audits' own frames agree ("the disclosure should derive from the
   org's assigned cycle").
2. **A2 stays registered** (status-blind membership is the honest
   default — a DRAFT return IS an unfiled statutory return; the
   suppression is the conservative direction).
3. **D1 stays registered** (the dropped verbose belt is redundant —
   the text-match belt carries the class; re-adding verbosity churns
   the shared module for both siblings for no verdict change).
4. **The p243 family's raw env-honour stays registered** (the P243
   portability contract — the P296 register's own row; no family-wide
   re-churn in this wave).
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine — the counts are written only when observed).
6. **The mirror rebuild stays the owner's** (this wave's code-level
   changes — the grid re-fix, the parity-script hardening, the pin
   re-aims — re-validate at the mirror's next run; NO rung to apply).
