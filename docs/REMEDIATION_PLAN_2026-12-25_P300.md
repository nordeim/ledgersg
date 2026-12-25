# REMEDIATION PLAN — P300 (2026-12-25, session 606): the boot gate's own arithmetic — the E111 lexical-max repair + the landed update report's one actionable expansion

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every fix is
check/test/script/doc level — the P293/P296…P299 precedent). The inputs
are TWO: the standing mandate's **P299 changeset self-audit** (commit
`08318bab` over the three channels — a fresh-eyes subagent pass, a
personal source verification of every finding, the register
re-validation) **and the first post-wave audit landing since the
corpus** — `Independent_Code_Review_Audit_Report_2026-12-23_consolidated_report_update.md`
(owner commit `1c66a39b`, with the wave-2 evidence log folded into the
consolidation file): its verdict table re-validated at HEAD, its 14
open rows all owner-side or ruling-bound, and its ONE
engineering-actionable expansion — CON-C3's `docs/archive/` JWT
literals — adopted as this wave's Wave B.

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P299 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **A1 the E111 boot check's lexical max** | `config/settings/base.py:807` — the P244 rung-drift gate executes `SELECT max(version) FROM core.schema_rung_history`, the VARCHAR **lexical** max. A fully-runged DB holding BOTH `'1.2.99'` and `'1.2.100'`/`'1.2.101'` answers `'1.2.99'` ('9' > '1' at the patch position) → the check fires the FALSE warning "the database's newest recorded rung is '1.2.99' while the tree's schema file is v1.2.101" on every volume that has received all rungs — **since v1.2.100 landed (P294)** | **Confirmed live, both DBs**: `ledgersg_dev` and `test_ledgersg_dev` histories both hold the 1.2.100/1.2.101 rows (fresh-boot) alongside 1.2.99; both lexical maxes read `'1.2.99'`; `manage.py check` fired the false warning first-hand this session. The doctrine exists for exactly this — `_version_tuple` (`scripts/_stamp_schema_rung.py:86`, `scripts/_rung_pre_flight.py:46`); the P294 wave fixed the SAME lexical class in the p244 a2 probe and its own comment says "the stamper's own `_version_tuple` doctrine exists for exactly this" — the P244 boot check itself was missed | **ACTIONABLE — Wave A** (the numeric-tuple comparison — the family's own doctrine) |
| **A2 the a6 pin's vacuous filter** | `test_schema_rung_history_p244.py:233` — the aligned arm filters `getattr(r, "id", "").endswith("schema_rung_drift")`, a suffix the check's real id `'ledgersg.E111'` can NEVER match (verified `False` in python) — the "the aligned tree answers no E111" assertion is a **tautology** (passes regardless of the check's verdict); the docstring also promises a "trailed ledger" second arm the test never had | **Confirmed at source**: the only `endswith("schema_rung_drift")` in the tree; the check registers `id="ledgersg.E111"`. The interlock: had the filter been correct, a6 would have gone RED the moment v1.2.100 landed (A1's false warning) — the vacuous filter is precisely what masked the boot-check defect | **ACTIONABLE — Wave A** (the honest filter + the promised drifted arm — the two-sided pin; its corrected aligned arm is the wave's own RED) |
| **B1 the CON-C3 archive expansion (the landed update report's one actionable row)** | 3 tracked `docs/archive/` files carry committed JWT literals: `docs_updated.md` ×3 (**full** HS256 access tokens — exp/iat/jti/user_id payloads, real credential shapes) + `API_WORKFLOW_END_TO_END_REPORT.md` ×2 and `API_CLI_USAGE_GUIDE_VALIDATION_REPORT.md` ×2 (truncated `eyJ…` mock shapes — the same detection class) | **Confirmed by grep at HEAD** — exactly the update report's C3 expansion row ("3 more committed JWT literals found in docs/archive/"); the P298 Wave E redaction family never swept the archive tier | **ACTIONABLE — Wave B** (the P298 Wave E redaction treatment at HEAD; the revocation + history scrub stay owner-side — the register's standing row, now joined by the archive lineage) |
| **C1 the b3 pin's clock vacuity** | `test_b3` registers `TODAY − 120d` floored → 2026-08-01 (the live clock); under the P299 anchor a NULL-offset org's first calendar-grid anchor at-or-after August is **October** — the first period 2026-10-01→2026-12-31 has `period_end ≥ TODAY` → the walk appends nothing → `missing == []` → **the assertion loop never executes**; a no-op implementation passes b3 today. The comment "the current quarter is in progress, the previous ones are missing" is factually false (the org owes nothing); no other live pin carries the not-yet-ended invariant (a4's `missing == []` is confounded; b2's span assertions pass either shape) | **Confirmed by arithmetic at source** (TODAY = `timezone.localdate()`, the live clock; re-derived personally + the fresh-eyes simulation agrees); the pin discriminates only in ≈8-of-12 clock months under the pre-P298 tree and NONE today | **ACTIONABLE — Wave C** (the clock-relative re-anchor — the registration walked back to a calendar-grid anchor ≥7 months out, non-vacuous on every clock month; the honest comment) |
| D1 the parity gate's drift-vs-drop precedence | `scripts/schema_parity_check.py:333-350` — the finally-drop's `SystemExit(2)` REPLACES drift's exit 1 (Python finally semantics): a CI consumer keyed on `1 = drift` re-buckets a genuine drift as infra; the docstring's exit contract (0/1/2) names no precedence for the both-fail case. Sibling: `_psql()`/`_validated_user()` refusals print to **stdout** while the finally-drop refusal correctly uses stderr | **Confirmed at source + driven by the fresh-eyes stub** (parity + failed drop → 2; drift + failed drop → 2 — the intended "a leaked scratch never rides a green PARITY" extended to any verdict, defensible but undocumented) | **ACTIONABLE — Wave D** (the one-line contract doc; the two refusal prints join stderr) |
| D2 the auth_ exclusion's breadth | the P299 Wave C scoping `table_name NOT LIKE 'auth\_%'` spans ALL table names in the seven app schemas on BOTH sides — a future app-owned `auth_*` table's real drift would exit 0 as false PARITY; no guard pin asserts the exclusion's premise (the file owns no auth_-prefixed table in the seven schemas — true today: the file's only auth_-prefixed table is `public.auth_permission`, outside the scanned schemas) | **Confirmed at source** (today-clean, latent); the P299 plan registered the fixed-scratch + census-ratchet rows but never this premise pin | **ACTIONABLE — Wave D** (the premise guard pin) |
| I-class | the clock-gated pins (a1/a3 need clock ≥ 2026-05-01; a4's ~2029-04-30 expiry fuse — the file's own absolute-date convention); `run()`'s raw `PGUSER` re-read (argv-only, no SQL surface — the same-env seam); the legit-`$`-identifier refusal nuance (PGUSER's regex refuses PostgreSQL-legal `$`/non-ASCII identifiers — the safe direction); the source-text c-pins (the repo's declared d3 convention) | Confirmed; all family conventions | registered |

**The fresh-eyes pass's clean dimensions, recorded**: the Wave A fix
itself verified exhaustive (1,872 registration×offset×day combos
re-simulated — 0 mismatches between the disclosure grid and the create
path's grid; offset=0 ≡ NULL calendar grid; the P298 bug shape's
disjoint-residue arithmetic re-confirmed); the parity gate's exit
contract driven on every path (no unexpected non-zero, no false 0
beyond the D2 latent); the PGUSER identifier matrix (all hostile
shapes refused pre-DDL); the changed hunks' docstrings all true
(including the banking console.warn channel — Radix 1.1.15's own
emission verified in the dist bundle).

### The landed update report — verdicts validated at HEAD (this session's executed gates)

| The report's row | This session's re-validation |
|---|---|
| CON-H3 npm advisories ✅ RESOLVED | re-observed: `npm audit` + `--omit=dev` → **0 vulnerabilities both modes** this session |
| CON-M4 quarterly bug ✅ RESOLVED (P298) | re-observed at P299: the grid-family slice 26/26 green this session (the prescribed-grid re-fix's own pins); the a4 create-grid parity pin holds |
| CON-H5 restore runbook ✅ RESOLVED | the fail-closed recipe's scripts re-verified green (the parity gate's own fresh-load path rides the same mechanics — PARITY across 11 dimensions this session) |
| CON-L2 a11y warnings ✅ RESOLVED | re-observed: vitest 1394/1394 with **zero warnings** this session |
| CON-L4 credential-doc drift ✅ RESOLVED-AS-DOCUMENTED | unchanged posture (rotation registered owner-side) |
| CON-M2 rung tooling ◐ largely resolved | the P298 Wave C legs verified; the residual (the pre-P244 census post-DDL row) stays registered — untouched this wave |
| CON-C2/C3 committed secrets ◐ partial | **the C3 expansion is this wave's Wave B**; the PAT/JWT revocations + history scrub stay owner-side (the register's standing row) |
| CON-M8 parity-as-gate ◐ more closed | `make schema-parity` re-run **PARITY** this session (11 dimensions, the auth_-scoped gate); the CI lane stays registered |
| Still open (14) — all owner-side or ruling-bound | none engineering-actionable beyond B1: C1/H1/H4/M1/M3/M5/M6/M7/L1/L3/L5/L6/L7 re-read at HEAD — the owner dispositions stand (the dev/demo-posture family ignored by design per the standing instruction) |

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the PAT + lineage revocations — now
joined by the archive JWT lineage, the git-history scrub decision,
branch protection); the tax-owner ruling family (the staggered-cycle
ASSIGNMENT row — a data-entry fact since P299), FIN-01 netting, OPS-01
pagination + the bounded-batch row, BCRS disclosure, SB-I invariants,
S-L2 advisory-lock, the step-up sid alignment, the org-FK family
beyond banking.payment, the dev-mirror posture family (ignored by
design), Django 6.1 (skipped — django-celery-beat 2.9.0 re-verified),
z-mirror rebuild (the owner's — independent; this wave acts only on
the validated findings above), the H-04 corpus-edit row, the
v1.2.89→ladder parity harness CI lane, the mirror web-container's
settings-page/mfa-card setup failures (cause unknown), the p243
family's raw env-honour, the parity gate's fixed scratch name +
hardcoded census ratchet, A2 status-blind membership (the honest
default), the dropped VERBOSITY belt, and the fresh-eyes I-class rows
above.

### The environment (this session)

The recycle dropped the services but kept the substrate: rootless
**PG 17.12** re-brought-up (both databases loaded; census re-observed
**48/158 dev / 50-with-auth-residue / 158 test** — the residue is the
P299 Wave C finding's own documented posture), **Redis 7.2.5**
re-started (source-compiled binary survived), the backend **.venv**
intact (Django 6.0.11), the web node_modules intact. Baseline gates
observed before any change: pytest slice 26/26 · vitest
**1394/1394** (169 files, zero warnings) · e2e **86/86** (the
canonical `npm run test:e2e:full` minted-credentials runner) · tsc 0 ·
eslint 0 · npm audit 0 both modes · `make schema-parity` **PARITY**
(11 dimensions).

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the E111 boot gate's numeric truth (A1 + A2)

The P244 rung-drift gate joins the family's own doctrine:

- `check_schema_rung_ledger` fetches the ledger's version **rows**
  (`SELECT version FROM core.schema_rung_history`) and computes the
  **numeric-tuple max** (the `_version_tuple` doctrine — the
  stamper's own shape, a local triplet parse; malformed rows are
  skipped boot-safely, never a crash — the family's own never-crash
  clause); the file header parses the same way; the comparison is
  **tuple-vs-tuple, never lexical text**.
- The warning's message renders the **true** newest rung (and the
  empty ledger keeps its warning posture — a file at v1.2.101 over an
  empty ledger IS drift).
- The **a6 pin re-aimed in place** (the p244 file's own row): the
  filter matches the check's real id (`ledgersg.E111`); the docstring's
  promised **trailed-ledger arm lands** (the stubbed ledger answering
  a trailed newest → the warning names the true rung, never '1.2.99');
  the aligned arm's comment names the trap arithmetic (the lexical
  '9' > '1' class the P294 a2 fix already documented for the probe
  side).
- **RED first**: on the current tree the corrected aligned arm FAILS —
  the live test DB's history holds BOTH 1.2.99 and 1.2.101 (the trap
  shape) and the check fires false (observed first-hand this session
  on both DBs).

New pins (`tests/security/test_e111_rung_drift_p300.py`, +2):

1. **t1 — the stubbed trap pair**: a stubbed ledger
   {1.2.98, 1.2.99, 1.2.100, 1.2.101} answers **SILENT** (the numeric
   max equals the file header — the lexical shape that false-fired);
   the same stub trailed to {…, 1.2.95} answers the **warning naming
   '1.2.95'** — the two-sided contract in one row.
2. **t2 — the auth_-premise guard pin** (Wave D's D2, landed in the
   same file): the schema file owns **no auth_-prefixed table in the
   seven app schemas** (the premise the P299 exclusion rides — the
   pin fails the moment a future rung adds one, forcing the exclusion
   to be re-scoped instead of silently widening).

### Wave B — the archive secret redaction (B1)

The P298 Wave E treatment extended to the archive tier: the **7
literals across the 3 files** redacted to the
`[REDACTED-SESSION-CREDENTIAL-P300 — revoke the lineage; see the
register]` shape (the 3 full HS256 access tokens in
`docs_updated.md` + the 4 truncated mock shapes in the two API
reports — the detection class swept whole). The tree-wide
`eyJhbGciOi` scan over `docs/archive/` answers **0** (the audit
corpus's own detection-pattern prose stays — it is the detector's
name, not a credential). The register: redacted at HEAD; the
revocation + history scrub stay owner-side (the standing row, joined
by the archive lineage family).

### Wave C — the b3 clock re-anchor (C1)

`test_b3`'s registration becomes clock-relative: `TODAY − ~7 months`
floored to the month, then walked **back** to the nearest
calendar-grid anchor month (Jan/Apr/Jul/Oct) — the anchor lands ≥5
months out, so the walk always owes ≥1 **ended** period on every
clock month (non-vacuous always: an anchor month ≤ M−7 puts the
first period's end at ≤ M−5 < today). The comment says the honest
shape (the org owes ended periods; every disclosed period must have
ENDED — the pre-P298 `while cursor <= today` named the still-open
quarter). The discrimination drill (the removal-drill convention):
the product code temporarily reverted to the pre-P298 walk → the
re-aimed b3 goes RED (the current-month row appears with
`period_end ≥ today`), restored → GREEN.

### Wave D — the parity gate's tail (D1 + D2)

- The exit-contract docstring names the precedence: **a failed
  scratch-drop outranks every verdict** (drift included — exit 2,
  the infra bucket; the drift message still prints). The `_psql()` and
  `_validated_user()` refusal prints join `stderr` (the finally-drop's
  own convention — refusals are diagnostics, not report output).
- D2 lands as Wave A's t2 (the premise guard pin, above).

### Wave E — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **67th consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI
  login) + the five-shot screenshot set under `docs/screenshots/`
  (PIL-verified, md5-unique — the client-side-navigation lesson from
  P299: a full reload drops the in-memory token);
- the `.env.example` sweep (zero drift re-observed);
- the vitest + playwright suites re-verified green via the
  established lanes (no config churn — the lanes are the P295+
  settled shape);
- the corpus re-pin AFTER the definitive runs (the counts are
  written only when observed);
- the docs surfaces re-validated for alignment (DEPLOYMENT's quick
  path, the API guide's P300 Addendum, the poster, the dev-sandbox
  skill's session record, the docker family's P300 rows, the backend
  Docker orchestrator's 2.40.0 stamp) — this wave's code changes
  carry their doc notes in-step;
- `worklog.md` + `docs/session_606.md` + the CHANGELOG 3.122.0 entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the P299 baseline 5135
**+ the Wave-A pins (+2), zero skip, OBSERVED at the final definitive
run**; vitest **1394** (no web surface change — the suite re-run as
the standing proof); e2e **86/86** (the canonical full runner);
`tsc --noEmit` 0; `eslint` 0; `npm audit` 0 high (both modes);
`make lint` ×3 0; `make lint-mypy` (0/0) + `make lint-mypy-tests`
(the baseline + the new file's own findings owed) +
`make warnings-ratchet` (0/0); census **48/158 dev / 158 policies
both** (the test DB's auth-residue is the P299-documented posture);
`make schema-parity` green (the auth_-scoped 11 dimensions);
screenshots PIL-verified; the badge recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The numeric comparison stays Python-side** (the local
   `_version_tuple` doctrine — the stamper's own shape) rather than a
   PG-side `string_to_array` cast: the family's two existing
   implementations are both Python-side; the ledger is ~40 rows; the
   doctrine's shape is the precedent.
2. **The empty ledger keeps its warning** (a file at v1.2.101 over an
   empty ledger IS the drifted posture — the message renders the
   honest "holds no rung rows", never a bare `None`).
3. **The archive redaction sweeps the truncated mock shapes too**
   (the detection class as a whole — the tree-wide pattern scan
   answers 0 for `docs/archive/`, matching the auditor's own QA-gate
   framing; the two API reports keep their illustrative JSON shape
   with the marker in place of the literal).
4. **b3 re-anchors clock-relative rather than pinning the current
   calendar** (the pin must stay live on every clock month — the
   vacuity finding's own point; the drill proves the invariant still
   discriminates the pre-fix shape).
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine).
6. **The z-mirror rebuild stays the owner's** (this wave's
   code-level changes — the E111 numeric fix, the pin re-aims, the
   archive redaction — re-validate at the mirror's next run; NO rung
   to apply, v1.2.101 holds).
