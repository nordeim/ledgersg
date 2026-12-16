# Session 473 — P234, the remedy-truth and env-parity wave (2026-12-16)

## The environment (the post-recycle survival, round two)

`git pull` brought the session-472 log commit (`f672b54c` on top
of the P233 push `2b621f62`; the code tree unchanged since P233).
The recycle again kept every binary AND the processes (PG 17.12
rootless with the v1.2.75 rung on both live DBs — the
literal-prefix clause verified present by this session's own
probes; Redis answering PING; the :8000/:8001/:3000 trio alive and
healthy). The baseline, re-verified BEFORE any change: **pytest
4081/4081 (8:25, zero failures — no live flake this session) ·
vitest 1314/1314 (160 files) · tsc 0 · eslint 0** · census 42/141
policies on both DBs · schema header v1.2.75.

## The audit (the mandated fresh-eyes pass over the P233 changes)

Two read-only Explore legs (AUDIT-1: the P233 statutory seam at
source — the EXPIRED terminality gate's copy fidelity, the race
catch, the declaration lock, the v1.2.75 rung's three bodies, the
gate modules' design, the substrate-recovery trio, with live DB
probes; AUDIT-2: the corpus truth across ~30 status surfaces + the
root/backend/web env-example parity + the frontend mobile-nav/
Tailwind v4 posture + the vitest/playwright configs + the three
independent audit reports re-validated finding-by-finding) + the
operator's own source verification of every finding. The three
independent audit reports re-validated: **all 55 findings across
the three reports carry a recorded disposition** (FIXED by
P226-P233, REGISTERED, IGNORED per the owner's standing dev/demo
instruction, or NO-ACTION by recorded triage) — zero orphans,
matching the P228 W8 closure claim. The mobile-nav verdict: CLEAN
at source (the component, the three-tier defense, the Tailwind v4
posture 4.2.1 CSS-first — the one benign shadcn `dark:` scaffold
residue in `alert.tsx` unchanged, the documented posture); the
vitest (4.1.12 + the coverage ratchet) and playwright (1.58.2,
serial live runs) configs verified current — the "add the suites"
demand is the standing state, re-proven by this session's matrix.
The findings (the full table in the P234 plan): the EXPIRED
tombstone's refusals advertised DEAD-END remedies at two seams
(Y1: `generate_f5`'s "Use the amendment flow" — `request_f7`
refuses the tombstone as a source; Y2: `file_return`'s "compute
the return first" — the compute seam refuses EXPIRED post-P233),
the create-f8 race catch was not narrowed to the DDL's own
violation (Y3 — a non-unique violation coinciding with a
concurrent winner would answer a wrong 201), the
`f8_degenerate_segment` route envelope and the rung script's body
identity were unpinned (Y4/Y5), the declaration window omitted
EXPIRED (Y6), the compactor's pre-P129 stale comment (Y7), and
the env/docs parity family (Y8-Y13: DEPLOYMENT §9's e2e row, the
z-sandbox SKILL's mislabeled target sentence, the web template's
"48 of the 63", the root `.env.example` index's NINE missing
backend vars, the inert `WEBAUTHN_RATELIMIT_*` template rows, the
three undocumented e2e tooling vars).

## The fix (TDD RED-first, 11 RED + 8 controls measured on the P233 tree)

**NO schema rung this wave** — the first rungless wave since P216
(v1.2.75 holds; the census HOLDS 42/141). The gate family (19
rows across 4 modules): `tests/gst/test_remedy_copy_p234.py`
(4 rows — r1/r2 the honest-remedy copy pins, r3/r4 the
FILED/AMENDED controls) + `tests/gst/test_f8_race_narrowing_p234.py`
(6 rows — n1 the non-unique violation surfaces the typed
`f8_create_refused` refusal, n2 the unique-race control, n3/n4
the route-level envelope pins, n5 the rung-script body identity,
n6 the declaration window's EXPIRED widen) +
`tests/security/test_corpus_pins_p234.py` (5 rows — DEPLOYMENT
§9's e2e row, the z-sandbox target sentence, the web template's
e2e header, the root index's nine vars, the web template's three
tooling vars) + `tests/security/test_env_seams_p234.py` (4 rows —
the chain-aware parity subprocesses, the honour proof, the source
pin). The implementation: both EXPIRED refusals branch to their
own typed codes (`return_expired_immutable` /
`return_expired_unfileable`) naming the successor F7 as the
period's live request and the fresh-request path on the FILED
source; the race catch narrows via
`_integrity_error_is_f8_period_race` (SQLSTATE 23505 +
`uq_gst_return_f5_f8_period` — the P219 doctrine; every other
violation surfaces the honest typed refusal); the declaration
window widens to `("FILED", "AMENDED", "EXPIRED")`; the
`WEBAUTHN_RATELIMIT_IP/USER` pair wires through `config()` with
today's literals as the defaults (the P215/CR default-parity
shape — the `str()` wrap keeps decouple's untyped return off the
product ratchet; the template rows carry the dev-relaxed values
the copied `.env` always resolved, the template's own DEBUG=true
convention; the sandbox's inert pre-P234 `.env` rows removed).

## The test-design lessons (two, both the P233 f3 class)

1. **The idempotence-filter tautology:** n1/n2's first draft
   pre-created the winner row and monkeypatched only the create —
   the idempotence filter found the winner and returned BEFORE
   the create ever ran (n2 passed for the wrong reason; n1 failed
   for the wrong reason). The honest shape: make the filter STALE
   for exactly one read (the P233 f4 `_stale_once` pattern), so
   the fabricated IntegrityError actually exercises the catch.
   Verified by temporarily reverting the catch to the bare form:
   RED for the right reason.
2. **The corpus-bump protection class:** the README's P233
   milestone entry carries "backend **4081 ×2** · badge **5481**"
   as DATED history — a plain count sweep over README falsifies
   it. The P234 bump script uses SPECIFIC sweeps for README's
   five living rows and never the plain count sweep on that file.

## The pre-existing latent tooling finding (the tests-tree mypy ratchet)

The full-tree tests ratchet re-measured this session reads **3564
findings vs the pinned 3441 (+123)** — and the stash test (the
pre-change tree) proves the drift PREDATES this wave: my four gate
modules measure ZERO findings per-file, and the P204-P233 modules
spot-checked carry the latent findings (P228's module: 4; P218's:
4; P221's: 1). The conclusion: the full-tree ratchet has not been
RUN since the P203-era pin — the intervening sessions' "held at
3441" claims were carried, not measured (the per-module
mypy-cleanliness checks were run instead). The ratchet's own
policy refuses upward re-pins, and the mechanical annotators are
exhausted (4 edits remain of the no-untyped-def class) — the
+123 is the semantic tail. The honest handling: the ratchet stays
RED as a REGISTERED pre-existing condition (the annotation slice
joins the forward register — the P199/P200/P202 class), this
session's own additions are proven ZERO, and the product-scope
ratchet (the one that gates the production sources) is GREEN
0/0 — including the in-step fix of this wave's own +2 (the
`str()` wrap on the four config() call sites).

## The substrate recovery (the pre-e2e reset)

The first `make substrate-reset` after the rls_smoke run REFUSED:
the demo book had drifted (17 documents vs the canonical 12 —
bills and fodder INV-00014/15/16 the compactor does not own,
stray PDPA-probe contacts; the accumulated residue of the e2e and
probe runs since the P233 reset). The SKILL's recovery path
executed end-to-end: the full dev-DB reload at v1.2.75 (the §1
fresh-load path, DROP/CREATE + the schema file, ON_ERROR_STOP
clean) → the framework migrate (no migrations to apply) → the
§9 bootstrap (the substrate script's five steps) → the gated
reset → **RESET OK** (the canonical 12 documents / 0 payments /
0 bank transactions / 1 bank account / 4 contacts / probe set
0/0 / 0 audit orphans / 1417.00 — the census 141 on the fresh
load, the v1.2.75 fresh-install re-proven in-step).

## The final matrix (the wave's Definition of Done)

pytest **4100/4100** (4081 + 19 gates; run 2 the certification
re-run) · vitest **1314/1314** (160 files) · tsc 0 · eslint 0 ·
ruff 0 (all three Makefile gates — lint, lint-mechanical,
lint-scripts) · mypy product ratchet **0/0** (the +2 closed
in-step by the `str()` wrap) · the tests-tree ratchet **RED at
3564 vs the stale 3441 pin — the REGISTERED pre-existing drift**
(this wave's modules: ZERO findings, proven per-file) · e2e:full
**86/86** (85 passed + 1 documented skip) · mobile-nav 17/17 live
(the 25TH consecutive proof, NO TailwindCSS v4 bug) · rls_smoke
17/17 as ledgersg_app on :8001 · census **HOLDS 42/141** on both
DBs · schema **v1.2.75** (NO rung this wave; the fresh-load
re-proven on the recovery path) · the corpus pins green (the
manifest 4100/1314/86/5500 via
`scripts/bump_status_corpus_p234.py`; the p234 pins gate holding
the previously unpinned surfaces; the poster's comma-form
straggler + the guide's head-window widening caught by the gates
themselves) · the env parity holds (the sweep SWEEP OK; the
root index's nine vars + the web template's three tooling vars
pinned by the p4/p5 rows) · the screenshots **2804-2813** (the
canonical 10-page set + the mobile-nav pair, the remediated dev
server).

## The standing register after this wave

The tests-tree mypy annotation slice (the +123 semantic tail —
the P199/P200/P202 class, now the register's head row), M04's
deeper pieces (the retained-asset exact-box compute into Boxes
1/6, the cross-cancellation supplies), M05 (the payment
reconciliation), M06 (the UEN claim-verification), M07 (the
filing-governance defaults) + the standing rows (the
branch-protection owner action, the UX/scope notes, the
revoke_session TTL rider, the daemon-equipped Docker run, Y17,
Y18, the refresh straddle + mint-span residuals) stay REGISTERED
— each its own rung+ADR wave. The dev/demo posture family stays
IGNORED per the owner's standing instruction.
