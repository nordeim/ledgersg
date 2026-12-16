# Session 471 — P233, the terminality-and-truth wave (2026-12-16)

## The environment (the post-recycle survival)

`git pull` brought the session-470 log commit (`486f036c` on top
of the P232 push `bd2253ed`; the code tree unchanged since P232).
The recycle kept every binary AND the processes (PG 17.12 rootless
with the v1.2.74 rung on both live DBs — this session's own
probes verified the evidence-append clause, the EXPIRED CHECK
widening, and the sole named FK before any change; Redis answering
PING; the :8000/:8001/:3000 trio alive and healthy). The
baseline, re-verified BEFORE any change: **pytest 4061/4061
(8:10 — zero failures, no live flake in the baseline draw) ·
vitest 1314/1314 (160 files) · tsc 0 · eslint 0** · census 42/141
policies on both DBs · schema header v1.2.74.

## The audit (the mandated fresh-eyes pass over the P232 changes)

Two read-only Explore legs (AUDIT-1: the F8/F7 statutory seam at
source — the create route's contract, the filing gate, the
staleness closure, the EXPIRED retirement, the trigger's append
clause, the middleware pin, with live DB probes; AUDIT-2: the
corpus truth across ~30 status surfaces surface-by-surface + the
frontend mobile-nav/Tailwind v4 posture + the vitest/playwright
configs) + the operator's own source verification of every
finding. The three independent audit reports re-validated: every
finding is FIXED by P227-P232, REGISTERED, or in the IGNORED
dev/demo family (the owner's standing instruction). The findings
(the full table in the P233 plan):

- **Z1 (the wave's Medium):** the EXPIRED tombstone was
  RESURRECTABLE via the force-recompute seam — `generate_f5`'s
  immutable family refused FILED/AMENDED only; the force branch
  un-died the row to COMPUTED (with a successor minted, the
  resurrection UPDATE violated `uq_gst_return_f7_active` as an
  unhandled 500; without one, force-compute → extend → file
  walked the whole un-death chain — the P232 remedy chain's own
  messages advertised the path).
- **Z2/Z2b:** the create-f8 degenerate same-day segment 500ed
  (the strict `>` clamp: `gst_reg_date == gst_dereg_date`, or a
  last FILED F5 ending `dereg − 1 day` → `chk_return_dates`
  violation); the operator's own validation walk found the SAME
  off-by-one in `_rederive_f8_segment_if_stale` (an F5 filed under
  a live F8 500ed the F5's OWN filing transaction).
- **Z3/Z4:** the create-f8 race (two concurrent POSTs → one 201,
  one 500; the partial unique was the backstop) and the
  declaration-gate TOCTOU (the void decision read an unlocked
  row).
- **Z5:** the P232 a6 viewer pin was unattributable — the
  `force_authenticate` shape never set `request.org_id` (the
  middleware's anonymous branch), so IsOrgMember 403'd before
  CanFileGST ever ran.
- **Z6:** the v1.2.74 LIKE prefix test admitted a wildcard-region
  rewrite of the historical notes (a `%` inside the operator
  override text acted as a pattern wildcard).
- **Z7/Z8/Z9:** the unpinned-corpus drift family (six surfaces —
  the README breakdown rows, the README exec block, the
  setup-SKILL header, the Hostinger arithmetic, the AGENTS/PAD
  version cells) + the p232 bump script's internal 4060/5460
  inconsistency.
- **The mobile-nav verdict:** CLEAN at source — the component
  (the P23 translate-transition trap fixed and pinned), the
  three-tier defense (16 unit rows incl. the real-tailwind
  compile contract, 11 no-backend CI rows, 6 live rows), the
  Tailwind v4 posture (4.2.1, CSS-first, no legacy config); one
  benign shadcn `dark:` scaffold residue (fixed dark theme,
  identical value). The vitest (4.1.12 + the coverage ratchet)
  and playwright (1.58.2, serial live runs) configs verified
  current — the task's "add the suites" demand is already the
  standing state, re-proven by this session's matrix.

## The fix (TDD RED-first, 14 RED + 6 controls measured on the P232 tree)

Schema rung **v1.2.75** (ONE piece — the trigger's
evidence-append clause hardens from the LIKE prefix test to the
LITERAL prefix test; the census HOLDS 42/141). The gates:
`tests/gst/test_expired_terminality_p233.py` (4 rows — the
resurrection refused, the plain path refused, the REVIEWED
control, the successor world) + `tests/gst/
test_f8_segment_repairs_p233.py` (10 rows — the two degenerate
refusals, the two legal-segment controls, the race-returns-
the-winner, the lock pin, the wildcard-rewrite refusal, the
suffix-append + NULL-introduction controls, the schema-source
pin) + `tests/security/test_corpus_pins_p233.py` (5 rows — the
README breakdown rows, the README exec block, DEPLOYMENT §9, the
setup-SKILL header, the version cells) + the P232 route module's
a5b attributability control (the Bearer viewer READS the returns
list 200 while create-f8 refuses 403 — the pin is CanFileGST's
alone). Then the implementation: the immutable family widens to
`("FILED", "AMENDED", "EXPIRED")`; the typed
`f8_degenerate_segment` refusal (after the idempotence filter —
the a7 contract preserved); the rederive clamp's `>=`; the
savepoint + IntegrityError catch + re-read; the
`select_for_update` on `_get_f8_for_declaration`; the rung
applied + verified on both live DBs (`scripts/
apply_p233_rung.py` — the verify probe's own lesson: a `''`
inside a psql `-c` string literal is ONE quote; prefer
quote-free probe substrings) + fresh-install-proven on a scratch
DB; the version-gate sweep (`scripts/
reaim_version_gates_p233.py` — 42 assertion literals across 37
files); the corpus bump (`scripts/bump_status_corpus_p233.py`
— 4081/5481, the six drifted surfaces re-aimed, the README's
P233 milestone entry, the poster, the docker surfaces, the
DEPLOYMENT §13 ladder row) with three stragglers caught by the
gates themselves (the poster's meta description, the CLAUDE
database row, the poster's comma-form stat note).

## The p228 identical-bodies constraint (the rung-shape lesson)

The schema allows EXACTLY TWO definitions of
`gst.prevent_filed_return_mutation` (§11e + the LATEST rung) and
exactly two trigger-creation sites — the first P233 rung draft
(a third body beside the P232 rung's) failed the p228 count. The
resolved shape: the P233 rung OWNS the re-application (the CREATE
OR REPLACE + the DROP/CREATE pair) and the P232 rung's duplicate
body is RETIRED in-step (its (a) block becomes the pointer
comment). The §11e body and the P233 rung's body stay
code-identical — the invariant's own docstring updated for the
ownership move.

## The substrate recovery's own trio (three PRE-EXISTING latent tooling defects, all closed live)

The final matrix's e2e runs (three consecutive full runs against
an unrepaired substrate) surfaced residue that the canonical
recovery path then refused — each refusal a latent defect older
than this wave:

1. **The GC's surgical disable list predated P119** — the
   entry-level `trg_journal_entry_no_delete` (a direct
   journal.entry DELETE refuses: "a correction is a reversal
   entry, never a delete") was never added beside the line
   trigger; the GC's explicit JournalEntry deletes died as an
   unhandled ProgrammingError (masked by the finally block's
   TransactionManagementError). The accumulated pile (28 probe
   orgs from the P231/P232 sessions' rls_smoke + e2e mints)
   proved no collection had run since. The disable/enable pair
   widened in-step; proven live (28 orgs / 3787 rows / 11921
   audit-orphan rows collected; post-state 0/0).
2. **The reset gate's canonical-profile checker predated P129**
   — the bootstrap mints the canonical contact's ADDRESS (the
   full tax-invoice gate above S$1,000) and the compactor's P129
   restore carries it, but the checker still asserted the blank
   pre-P129 shape — the gate refused the compactor's own
   canonical restore. Aligned with the P129 shape.
3. **The reset's find-or-create marker mint predated P129's spec
   payloads** — the E2E-P45-ORIGINAL marker was minted
   ADDRESS-LESS; the credit-notes spec's reuse branch then had
   its >S$1,000 marker invoice's approve REFUSED under the full
   tax-invoice gate. A FRESH-HOST LANDMINE: only a full dev-DB
   rebuild exposes it (established hosts carry the spec-minted
   addressed row across sessions). The marker minting now
   mirrors the specs' own payloads, with an idempotent restore
   for existing rows.

The full recovery then ran end-to-end: the dev-DB reload at
v1.2.75 (fresh-load + the framework migrate) → the bootstrap →
the gated reset → **RESET OK** (the canonical 12 documents / 0
payments / 0 bank transactions / 1 bank account / 4 contacts /
probe set 0/0 / 0 audit orphans / 1417.00).

## The final matrix (the wave's Definition of Done)

pytest **4081/4081** (4061 + 20 gates) · vitest **1314/1314**
(160 files) · tsc 0 · eslint 0 · ruff 0 (all three Makefile
gates — lint, lint-mechanical, lint-scripts) · mypy 0/0 on the
changed files + the tests-tree ratchet HOLDS at 3441 (the three
new gate modules written mypy-clean) · e2e:full **86/86** (85
passed + 1 documented skip) · mobile-nav 17/17 live (the 24TH
consecutive proof, NO TailwindCSS v4 bug) · rls_smoke 17/17 ·
census **HOLDS 42/141** on both DBs · schema **v1.2.75** (the
rung applied + verified; fresh-install-proven; the version-gate
sweep) · the corpus pins green (the manifest 4081/1314/86/5481
via the bump script; the p233 pins gate holding the previously
unpinned surfaces) · the env parity holds (the wave reads ZERO
new env vars; the .env.example unchanged) · the screenshots
**2794-2803** (the canonical 10-page set + the reports pair, the
mobile-nav pair captured) · badge 5461 → **5481**.

## The standing register after this wave

The M04 deeper pieces (the retained-asset exact-box compute into
Boxes 1/6, the cross-cancellation supplies), M05 (the payment
reconciliation), M06 (the UEN claim-verification), M07 (the
filing-governance defaults) + the standing rows (the
branch-protection owner action, the UX/scope notes, the
revoke_session TTL rider, the daemon-equipped Docker run, Y17,
Y18, the refresh straddle residual, the mint-span residual) stay
REGISTERED — each its own rung+ADR wave. The dev/demo posture
family stays IGNORED per the owner's standing instruction.
