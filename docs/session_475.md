# Session 475 — P235, the tombstone-backstop and ratchet-truth wave (2026-12-17)

## The environment (the post-recycle survival, round three)

`git pull` brought `docs/session_474.md` (the session-473 process
log commit `f672b54c`-successor; the code tree unchanged since the
P234 push `1bb809c6`). The recycle again kept every binary AND the
processes (PG 17.12 rootless with the v1.2.75 rung on both live
DBs — the census verified at **141 policies on BOTH databases**
this session's own probes; Redis answering PING; the :8000/:8001/
:3000 trio alive and healthy). The baseline, re-verified BEFORE
any change: **pytest 4100/4100 (8:32, zero failures) · vitest
1314/1314 (160 files) · tsc 0 · eslint 0** · mypy product ratchet
0/0 (executed) · the tests-tree ratchet **RED at 3564 vs the
pinned 3441 (+123)** — the P234 session's registered pre-existing
drift, re-measured and re-confirmed by this session's own run.

## The audit (the mandated fresh-eyes pass over the P234 changes)

Two read-only Explore legs (AUDIT-1: the P234 statutory seam at
source — the four gate modules re-executed live 19/19, the EXPIRED
remedy copy, the race-narrowing helper, the env seams, the live DB
probes; AUDIT-2: the corpus truth across ~30 status surfaces + the
env-example parity + the frontend mobile-nav/Tailwind v4 posture +
the vitest/playwright configs + the three independent audit reports
re-validated finding-by-finding) + the operator's own source
verification of every finding. The three independent audit reports
re-validated: **all 55 findings carry a recorded disposition**
(FIXED by P226-P233, REGISTERED, IGNORED per the owner's standing
dev/demo instruction, or BY-DESIGN by recorded triage) — zero
orphans. The mobile-nav verdict: CLEAN at source (the component,
the aria semantics, the focus trap; the ONE benign shadcn `dark:`
residue in `alert.tsx` — confirmed the only one repo-wide;
Tailwind 4.2.1 CSS-first, no legacy config file; the vitest 4.1.12
+ playwright 1.58.2 configs verified current). The P234 changes
themselves: verified landed and sound. The findings (the full
table in the P235 plan): the remedy-truth sweep missed TWO seams
(W1: `pay_return`'s non-FILED refusal advertises the dead
"file the return first" path on a tombstone + the URL omits the
`/api/v1/{org_id}` prefix; W2: `declare_incidental_exempt`'s
window admits EXPIRED — a computed-then-expired F7 with a live
pool takes the reg 29(3) write, the terminality violation), the
tombstone has NO DB-level backstop (W3: the §11e trigger guards
FILED/AMENDED only — any UPDATE on a tombstone passes; the DELETE
erases the revision history), the tests-tree mypy ratchet reads
3564 vs the 3441 pin (W4 — the register's head row), the three
status headers carry the FALSE-GREEN "3441/3441 (tests)" cell
(W5), ruff ×2 vs ×3 (W6), the z-summary's session_469 pointer two
waves stale (W7), the P234 copies say "FILED record" where
request_f7 accepts FILED/AMENDED (W8), the Tailwind report's
appendix documents a different codebase's port (W9), the p2 label
pin gap (W10), and the stale-DRAFT-F7 gate order (W11 —
REGISTERED, its own wave).

## The fix (TDD RED-first, 13 RED + 4 controls measured on the unfixed tree)

**Schema rung v1.2.76** (ONE piece; the census HOLDS at 42/141 —
a trigger body moves no count): the immutability trigger's EXPIRED
terminality — the DELETE arm's guard widens with the tombstone's
own message (the revision-history doctrine) and the NEW UPDATE arm
refuses `OLD.status = 'EXPIRED'` outright (the retired row never
recomputes, never extends, never files, never declares, never
pays). The retirement write itself is untouched (the guard reads
OLD — the row being retired is DRAFT/COMPUTED/REVIEWED at the
write); the successor mint is an INSERT; every EXPIRED test
fixture is an INSERT (verified — one occurrence repo-wide). The
three bodies in step (the P233 convention): the §11e section, the
P235 rung section, and `scripts/apply_p235_rung.py` — applied to
BOTH live DBs; the P233 rung section's re-application retired with
the moved-forward note; the p234 n5 pin re-aimed at the new
script. The gate family (17 rows across 4 modules):
`tests/gst/test_tombstone_seams_p235.py` (6 rows — the pay-seam
typed refusal + the FILED happy-path control + the DRAFT URL pin;
the declare-seam typed refusal + the FILED control; the
copy-precision row) + `tests/security/test_tombstone_backstop_p235.py`
(5 rows — the UPDATE/DELETE refusals, the retirement control, the
three-body identity, the live-DB probe) +
`tests/security/test_mypy_slice_p235.py` (2 rows — the ratchet
joins the suite as a standing subprocess gate; this wave's modules
mypy-clean) + `tests/security/test_corpus_pins_p235.py` (4 rows —
the manifest-pinned mypy cell, the ruff ×3 convention, the
z-summary pointer, the wave-label pin). The implementation: the
pay seam branches EXPIRED to `return_expired_unpayable` (naming
the FILED statutory record as the pay seam); the declare seam
branches to `return_expired_undeclarable` BEFORE the pool check;
both P234 copies widen to "FILED/AMENDED record"; the generic pay
URL gains the `/api/v1/{org_id}` prefix.

## The annotation slice (the register's head row closed)

The P203 tree measured FIRST (a clean git worktree, the same venv,
the same `.env`): **exactly 3441** — the pin was honest; the drift
was purely the post-P204 modules. The delta fully mapped by a
(file, message) MULTISET diff (sets undercount duplicate messages
— the first draft's set-diff read +62, the Counter diff read
+124/−1): 49 no-untyped-def, 19 index (the fetchone
`tuple|None` shapes), 16 type-arg, 13 no-untyped-call (untyped
local helpers), 5 return-value + 4 arg-type (the middleware dummies),
4 attr-defined, 4 unused-ignore, 4 method-assign, 3 no-any-return,
2 union-attr, 1 str-bytes-safe — across 35 files. The three
mechanical annotators run first (4 edits); the slice then fixed
every added finding honestly (real types per the P199 doctrine —
helpers annotated at the definition, `fetchone()` narrowed by
assertion, generics parametrised, the middleware dummies made to
conform with `HttpResponse("ok")` — provably never invoked, the
stale ignores deleted, the `auth_service.timezone`/`dj_tz.timedelta`
imports re-homed). Two parallel execution legs (the 13 bigger
files and the 20-file tail) each verified per-file: mypy count
down by exactly the manifest's "+N", ruff clean, pytest green. The
one honest deviation: `test_credit_note_posting_p11.py`'s `_approve`
helper fix cascaded to its pre-existing rows too (−11, not −3 —
annotating the helper is the only honest shape; per-call-site
ignores are forbidden). **The pin re-pins DOWNWARD 3441 → 3432**
(the measured truth; the shrink headroom zero) and **the ratchet
joins the suite as a standing pytest row** (m1 — the "carried, not
measured" failure mode, 31 waves of claims that were never run,
dies structurally).

## The test-design lessons (three, all the P233 f3 class)

1. **The chk_box4_total false-match:** b1's first draft updated
   `box1` alone on the tombstone — the update tripped
   `chk_box4_total` (box4 ≠ box1+box2+box3 at non-DRAFT status)
   and the Django-wrapped IntegrityError's `str()` includes the
   DETAIL's failing-row dump — which carries the row's own
   "EXPIRED" status value, so the `match="(?i)expired|tombstone"`
   regex FALSE-MATCHED and the row passed without the trigger.
   The honest shape: the box-consistent mutation (box1 AND box4
   together) isolates the trigger as the only possible refusal,
   and the match pins the exact message phrase ("retired
   tombstone").
2. **The FILED-fixture mutation trap:** t5's first draft set the
   pool boxes via `save(update_fields=…)` on the FILED row — the
   immutability trigger refuses ANY non-sanctioned write on a
   FILED row (the fixture died at its own setup). The pool boxes
   ride the row's INSERT.
3. **The source-text copy pin:** t6's first draft asserted the
   copy phrase against `inspect.getsource()` — the phrase spans
   string-literal lines in the source (the rendered message
   carries it, the source never does). The honest shape: drive
   both refusals on real rows and assert the RENDERED messages.

## The corpus re-aim

The manifest: backend 4100 → **4117** (+17), badge 5500 → **5517**,
schema v1.2.76, and the NEW fields `mypy_tests` 3432, `wave` P235,
`session_log` session_475 (the c-rows pin the headers' mypy cell,
the ruff ×3 convention, the z-summary pointer and the wave label —
the drift classes die on the surfaces the p234 gate missed). The
version-pin sweep (`scripts/bump_version_pins_p235.py`, the P210
convention): 36 test files re-aimed v1.2.75 → v1.2.76
(assertion-shaped needles only — the attribution comments keep
their era); the fallout run's 47 corpus failures closed to zero.
The bump script (`scripts/bump_status_corpus_p235.py`): the README
living rows via SPECIFIC sweeps (the P234 milestone's dated gate
line PROTECTED), the poster (the stat tiles + the comma-form +
the prov lines), the z-sandbox SKILL sentence (the **P235** label,
4117/1314/86 at v1.2.76), the z-summary (the P235 brief row + the
session_475 pointer), the env-settings addendum, the setup-SKILL
header + the P235 session notes, DEPLOYMENT §13 (the v1.2.76
ladder row) + §9's expected line, the AGENTS/PAD heads (3.99.68,
the mypy cell, ruff ×3), CLAUDE's Database/Backend rows, the
docker README/runner expect rows, TESTING.md, the Hostinger SKILL,
the backend README's schema line, README's Database row + the NEW
standing-gate line under the Current Status table (README's first
living mypy cell), the schema's VERSION CHANGELOG row, the API
guide 3.99.40 (the two new typed codes + the head-window widened
to 28000 with the P235 asserts), the CHANGELOG 3.99.68, and the
Tailwind-V4 report's provenance note (the W9 fix). The env sweep:
**SWEEP OK** (43 config() reads, 44 template keys, missing 0 —
the standing `.env.example` deliverable re-proven). The Docker
deliverables UPGRADED at v1.2.76 (the four files parse;
02-test-db.sh reads the version dynamically; the census pair
42/141 holds; and `check_docker_health.py` GAINS the P235 rung
probe — the tombstone terminality arms on BOTH databases: the
UPDATE-refusal + DELETE-refusal `pg_proc.prosrc` probes with the
stale-volume message naming `apply_p235_rung.py`, the FakeContainer
dispatch extended (the tombstone arms answer the healthy 1), and
the self-test's own stale-volume leg proving the refusal path;
`--self-test` PASS · mypy/ruff clean on the file · the docker-stack
pin families **125 passed** — the rung-probe rows 3 → 4).

## The final matrix (the wave's Definition of Done)

pytest **4117/4117** (run 2 the certification re-run; the m1 row
runs the full mypy ratchet inside the suite — the standing
measurement) · vitest **1314/1314** (160 files) · tsc 0 · eslint
0 · ruff ×3 0 (all three Makefile gates) · mypy product ratchet
**0/0** + the tests-tree ratchet **GREEN 3432/3432** (the
re-pinned count — the +123 drift closed, zero added findings vs
the P203 baseline, proven by the multiset diff) · e2e:full
**86/86** (mobile-nav 17/17 — the 26TH consecutive proof, NO
TailwindCSS v4 bug) · rls_smoke 17/17 as ledgersg_app on :8001 ·
census **HOLDS 42/141** on both DBs · schema **v1.2.76** (the
fresh-apply re-proven on both live DBs) · the corpus pins green
(the manifest 4117/1314/86/5517 via
`scripts/bump_status_corpus_p235.py`; the p233/p234/p235 pins
holding; the env sweep SWEEP OK) · the screenshots **the
session-475 set 2814-2823** (the canonical 10-page captures +
the mobile-nav pair, the remediated dev server — the 11 frames
pixel-verified non-blank, the balance-sheet vs trial-balance
frames DISTINCT, and every frame hash-matching the session-473
set: the deterministic substrate's rendering-stability proof
post-P235).

## The standing register after this wave

M04's deeper pieces (the retained-asset exact-box compute into
Boxes 1/6, the cross-cancellation supplies), M05 (the payment
reconciliation), M06 (the UEN claim-verification), M07 (the
filing-governance defaults) + the standing rows (W11 the
stale-DRAFT-F7 gate order, the branch-protection owner action, the
UX/scope notes, the revoke_session TTL rider, the daemon-equipped
Docker run, Y17, Y18, the refresh straddle + mint-span residuals)
stay REGISTERED — each its own rung+ADR wave. The dev/demo posture
family stays IGNORED per the owner's standing instruction.
