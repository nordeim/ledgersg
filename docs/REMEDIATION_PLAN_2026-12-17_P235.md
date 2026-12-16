# REMEDIATION PLAN — P235 — 2026-12-17 (session 475)

## The tombstone-backstop and ratchet-truth wave (the session's own fresh-eyes audit over the P234 changes: the remedy-truth sweep's two missed seams + the EXPIRED tombstone's missing DB backstop + the tests-tree mypy ratchet's +123 drift closed — the register's head row)

The head: `1bb809c6` (the P234 push; the tree unchanged
since). The environment survived the recycle whole (PG 17.12
rootless — the census verified at 141 policies on BOTH live DBs;
Redis answering PING; the :8000/:8001/:3000 trio alive and
healthy; the v1.2.75 rung's literal-prefix trigger clause verified
present by this session's own `pg_get_functiondef` probe). The
baseline, re-verified BEFORE any change: **pytest 4100/4100
(8:32, zero failures) · vitest 1314/1314 (160 files) · tsc 0 ·
eslint 0** · mypy product ratchet 0/0 (executed) · the tests-tree
ratchet **RED at 3564 vs the pinned 3441 (+123)** — the P234
session's registered pre-existing drift, re-measured and
re-confirmed by this session's own run (the register's head row).

## This session's own audit (the mandated fresh-eyes pass over the P234 changes)

Two read-only Explore legs (AUDIT-1: the P234 statutory seam at
source — the four gate modules re-executed live (19/19), the
EXPIRED remedy copy, the race-narrowing helper, the env seams,
the live DB probes; AUDIT-2: the corpus truth across ~30 status
surfaces + the env-example parity (the sweep re-run: SWEEP OK) +
the frontend mobile-nav/Tailwind v4 posture + the vitest/
playwright configs + the three independent audit reports
re-validated finding-by-finding) + the operator's own source
verification of every finding below. The three independent audit
reports re-validated: **all 55 findings carry a recorded
disposition** (FIXED by P226-P233, REGISTERED, IGNORED per the
owner's standing dev/demo instruction, or BY-DESIGN by recorded
triage) — zero orphans. The mobile-nav verdict: CLEAN at source
(the component, the aria semantics, the focus trap; the ONE
benign shadcn `dark:` residue in `alert.tsx` — confirmed the only
one repo-wide; Tailwind 4.2.1 CSS-first, no legacy config file;
the vitest 4.1.12 + playwright 1.58.2 configs verified current).
The P234 changes themselves: **verified landed and sound** — the
four EXPIRED/F8 seams, the request_f7 contract, the successor
mint, the env wiring, all corpus pins green (10/10 p233+p234
re-executed). The findings — the validated material:

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---------|----------|------------------------|-----------|
| W1 | **`pay_return`'s non-FILED refusal advertises a dead path on EXPIRED rows (the Y1/Y2 class on the seam the P234 sweep missed).** The gate refuses any status ∉ {FILED, AMENDED} with "file the return first: POST /gst/returns/{id}/file/" (`return_service.py:3571-3577`) — but `file_return` refuses an EXPIRED tombstone with `return_expired_unfileable` (P234's own closure): the advertised remedy is unreachable on a tombstone. Minor sibling: the URL omits the `/api/v1/{org_id}` prefix every other seam message carries | Medium (remedy-copy truth — the exact class P234 condemned, one seam short) | CONFIRMED at source by AUDIT-1 + this session's read of the gate and the P234 file-seam branch | B1 + the t-rows |
| W2 | **`declare_incidental_exempt`'s immutable window omits EXPIRED (the Y6 class on an unwidened seam) + its pool copy is a dead end on a tombstone.** The window refuses only `("FILED","AMENDED")` (`:1456`): a computed-then-expired F7 tombstone with a live box3-minus-reg33 pool passes the gate and the reg 29(3) write lands (`exempt_incidental_supplies` + a post-retirement notes append) — a violation of the P233 terminality doctrine. The pool refusal's "Declare after computing" copy is itself a dead end on a tombstone (`generate_f5` refuses EXPIRED post-P233) | Medium (the tombstone terminality at the declaration seam) | CONFIRMED at source by AUDIT-1 + this session's read of the window, the pool gate order, and the write | B2 + the t-rows |
| W3 | **No DB-level backstop for the EXPIRED tombstone (the trigger guards FILED/AMENDED only).** The live `gst.prevent_filed_return_mutation` body (verified via `pg_get_functiondef` on the dev DB) refuses DELETE and non-sanctioned UPDATEs only for `OLD.status IN ('FILED','AMENDED')` — any UPDATE on a tombstone passes (an app-level bug or a SQL-level actor can mutate the retired row; the service gates are the only defense). The retirement write itself is safe (it lands while `OLD.status` is still DRAFT/COMPUTED/REVIEWED — the guard reads OLD), the supersession stamp never touches EXPIRED sources (verified: the stamp's own status filter), and every EXPIRED test fixture is an INSERT (verified: one occurrence repo-wide) — the widening is safe by construction | Medium (the terminality doctrine's DB enforcement — the P233 trigger doctrine applied to the tombstone) | CONFIRMED at source + live DB by AUDIT-1 + this session's own trigger-body read and the sanctioned-writer walk | B3 (the v1.2.76 rung) + the b-rows |
| W4 | **The tests-tree mypy ratchet is RED: 3564 vs the pinned 3441 (+123) — the register's head row, the gate not run since the P203-era pin.** This session measured the P203 tree itself (a clean git worktree, same venv, same `.env`): **exactly 3441** — the pin was honest; the drift is purely the post-P203 modules. The delta fully mapped by (file, message) multiset diff: **+124 / −1 across 35 files** (49 no-untyped-def, 19 index [the `fetchone()` `tuple[Any,…] \| None` shapes], 16 type-arg, 13 no-untyped-call [untyped local helpers], 5 return-value + 4 arg-type [the middleware-callable test wrappers], 4 attr-defined, 4 unused-ignore, 4 method-assign, 3 no-any-return, 2 union-attr, 1 str-bytes-safe). The P204-P233 sessions' "held at 3441" claims were carried, not measured | Medium (the shrink-only gate measured RED for 31 waves) | CONFIRMED by execution (this session's own ratchet runs: HEAD 3564, P203-tree 3441, product 0/0) | B5 + B6 (the annotation slice + the re-pin) + the m-rows |
| W5 | **The three status headers carry a false-green mypy cell.** `AGENTS.md:10`, `Project_Architecture_Document.md:8`, `README.md:129` all say "mypy 0/0 + **3441/3441** (tests)" — asserting a green ratchet exactly at its pin — while the same-wave session log records the RED-at-3564 registration. The P234 corpus bump re-aimed these surfaces' counts (4100/1314/86/5500) but carried the mypy cell verbatim (the cell originates in `bump_status_corpus_p234.py:184`'s own row template) — the claim-vs-proof drift class the project's own doctrine condemns | Low (docs truth — the LSG9-L03 recurrence on the mypy cell) | CONFIRMED at source by AUDIT-2 + this session's read of all three headers vs the session-473 registration | B5/B6 close the drift → the cell re-aims at the honest measured value + the c-rows (the cell becomes manifest-pinned) |
| W6 | **ruff ×2 vs ×3 on the two head surfaces.** AGENTS/PAD say "ruff ×2 0"; the same-wave worklog/session log say "ruff ×3 0 (all three Makefile gates — lint, lint-mechanical, lint-scripts)"; README says "ruff 0" (no multiplier). The Makefile has three gates (all verified green) | Low (docs truth) | CONFIRMED at source by AUDIT-2 + this session's Makefile read | the c-rows (the ×3 convention) |
| W7 | **`docker/z_sandbox_last_refresh_summary.md:73` points two waves stale**: "docs/session_469.md: latest numbered session log (the P232 wave…)" vs session_473/P234 — an unpinned surface, the exact drift class the pins exist to kill | Low (docs truth) | CONFIRMED at source by AUDIT-2 | C1 + the c-rows |
| W8 | **The P234 EXPIRED copies say "the period's FILED record" while `request_f7` accepts FILED or AMENDED sources** (`:2395`) — narrowly imprecise (the AMENDED path works; a reader is told one remedy where two exist) | Info (copy precision) | CONFIRMED at source by AUDIT-1 + this session's read of the request_f7 gate | B4 (the copy widen) + a t-row |
| W9 | **The Tailwind-V4 validation report's appendix documents a different codebase's v3→v4 port** (CourseCatalog/MyCourses/AIAssistantChat/NewsletterForm components and the `--shadow-sm` `@theme inline` pin do not exist in this repo; only Trap 5(b) — the standalone `translate` property — applies here, and `shell.tsx:282-290` cites it). A provenance note saves the next reader the hunt | Info (docs truth) | CONFIRMED at source by AUDIT-2 + this session's component greps | C5 |
| W10 | **The p234 p2 pin does not tie the wave LABEL to the z-sandbox SKILL sentence** — a stale label ("P232") with current figures would pass the pin (the exact Y9 recurrence class) | Info (pin-coverage gap) | CONFIRMED at source by AUDIT-1's regex read | the c-rows (the manifest gains a `wave` field; the label becomes manifest-pinned) |
| W11 | **The stale-DRAFT-F7 gate order** (a pre-existing wrinkle, not P234 fallout): a DRAFT F7 past its window hits `file_return`'s generic "compute the return first" branch BEFORE the F7-expiry gate — the operator computes, then discovers the expiry refusal one gate deeper. The honest fix is a gate-order redesign of the P201 status gate (behavioral change on a live contract) | Info | CONFIRMED at source by AUDIT-1 (Reasoned) | stays REGISTERED (its own wave) |
| W12 | **The register re-validated at source this session:** M04's deeper pieces (the retained-asset exact-box compute into Boxes 1/6, the cross-cancellation supplies), M05 (the payment reconciliation — append-only settlement allocations), M06 (the UEN claim-verification), M07 (the filing-governance defaults) + the standing rows (the branch-protection owner action, the UX/scope notes, the revoke_session TTL rider, the daemon-equipped Docker run, Y17, Y18, the refresh straddle + mint-span residuals, W11). The dev/demo posture family stays IGNORED per the owner's standing instruction | REGISTERED | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B, then C)

Schema rung **v1.2.76** this wave (ONE piece; the census HOLDS at
42/141 — no tables, no policies): the immutability trigger's
terminality widens to the tombstone — the DELETE arm's guard tuple
`('FILED','AMENDED')` → `('FILED','AMENDED','EXPIRED')` and a new
UPDATE arm refusing `OLD.status = 'EXPIRED'` (the tombstone never
mutates: never recomputed, never extended, never filed, never
declared-on, never paid — the successor F7 is the period's live
request). The three bodies in step (the P233 convention): the §11e
section, the v1.2.76 rung section, and
`scripts/apply_p235_rung.py`; applied idempotently to BOTH live
DBs. The retirement write itself is untouched (it lands while
OLD.status is ACTIVE — the guard reads OLD, never NEW; the
successor mint is an INSERT).

### Leg A — the gate modules (RED first)

`tests/gst/test_tombstone_seams_p235.py` (the W1/W2/W8 family —
the fixtures mirror the P234 module's own `_filed_f5` /
`_expired_f7` shapes):

- **t1 (the pay seam):** an EXPIRED F7 tombstone (retired via the
  real P232 flow) → `pay_return` → the typed refusal
  `return_expired_unpayable` whose copy names the honest remedy
  (the payment rides the period's FILED statutory record — the
  FILED/AMENDED F5's own id; the successor F7 once it files) and
  NEVER "file the return first" (the dead path post-P234). RED
  (the generic non-FILED copy fires today).
- **t2 (the pay-seam FILED control):** a FILED unpaid F5 →
  `pay_return` → the payment RECORDS (the happy path — the branch
  order never broke the live contract). GREEN today and after.
- **t3 (the pay-seam generic-branch URL):** a DRAFT row →
  `pay_return` → the existing compute/file-first copy carrying
  the FULL route (`/api/v1/{org_id}/gst/returns/{id}/file/` —
  the prefix every other seam message carries). RED (the URL
  lacks the prefix today).
- **t4 (the declare seam):** an EXPIRED F7 tombstone with a live
  pool (box3 > reg33, the row computed before its request
  expired) → `declare_incidental_exempt` → the typed refusal
  `return_expired_undeclarable` — NEVER the write landing (the
  terminality violation), never the pool copy on a tombstone.
  RED (the window admits EXPIRED today — the write lands).
- **t5 (the declare-seam FILED control):** a FILED row →
  `return_filed_immutable` (the unchanged contract). GREEN today
  and after.
- **t6 (the copy-precision row):** the P234 EXPIRED refusals'
  copy (compute + file seams) names the "FILED/AMENDED record"
  (the W8 widen — `request_f7` accepts both sources). RED (the
  copy says "FILED record" today).

`tests/security/test_tombstone_backstop_p235.py` (the W3 family —
the DB backstop):

- **b1 (the UPDATE refusal):** a direct ORM UPDATE on an EXPIRED
  row (box1 mutation — the SQL-level-actor shape) → the trigger's
  typed DatabaseError refusing the tombstone mutation. RED (no
  rung — the UPDATE passes today).
- **b2 (the DELETE refusal):** a direct ORM DELETE on an EXPIRED
  row → refused (the tombstone preserves the revision history —
  the retirement code's own doctrine). RED.
- **b3 (the retirement control):** the P232 retirement flow still
  tombstones + mints the successor (the ACTIVE→EXPIRED write
  passes — the guard reads OLD). GREEN today and after.
- **b4 (the three-body identity):** the §11e trigger body, the
  v1.2.76 rung section's body, and `scripts/apply_p235_rung.py`'s
  body are code-identical (the P233 n5 pattern — comment-stripped
  comparison). RED (the rung section does not exist today).
- **b5 (the live-DB backstop probe):** the rung applied — the
  test DB's trigger carries the EXPIRED clause (the fresh-apply
  path; the P233 live-probe class). RED (no rung today).

`tests/security/test_mypy_slice_p235.py` (the W4 family — the
ratchet-truth gate):

- **m1 (the ratchet itself joins the suite):** run
  `scripts/mypy_ratchet.py --tests` as a subprocess → **exit 0**
  (the count ≤ the pin — the gate that has not been RUN since
  P203 becomes a standing pytest row; the "carried, not
  measured" failure mode dies structurally). RED (exit 1, 3564 >
  3441 today).
- **m2 (this wave's modules are clean):** the three P235 gate
  modules measure ZERO mypy findings per-file (the P234
  convention, proven by per-file runs). GREEN by construction.

`tests/security/test_corpus_pins_p235.py` (the W5/W6/W7/W10
family):

- **c1 (the status headers' mypy cell):** `AGENTS.md:10`,
  `PAD:8`, `README:129`'s gate rows carry the mypy cell
  `mypy_tests_field`-of-the-manifest-shaped ("N/N (tests)") —
  the cell becomes manifest-pinned (the false-green class dies).
  RED (the cells say 3441/3441 today).
- **c2 (the ruff convention):** the AGENTS/PAD cells read
  "ruff ×3 0" (the Makefile's three gates). RED ("×2" today).
- **c3 (the z-summary session pointer):** the
  `z_sandbox_last_refresh_summary.md` pointer names the current
  session log + wave (manifest-coupled via the `wave` field).
  RED (session_469/P232 today).
- **c4 (the wave-label pin):** the z-sandbox SKILL §0.1 target
  sentence's wave label matches the manifest's `wave` field (the
  W10 gap — a stale label with current figures now fails). RED
  (no `wave` field today).

### Leg B — the implementation

- **B1 (W1):** `pay_return`'s status gate branches EXPIRED to
  its own refusal (code `return_expired_unpayable`) BEFORE the
  generic branch — the copy names the FILED statutory record as
  the pay seam (the period's FILED/AMENDED F5 — its own id) and
  the successor F7 once it files; never "file the return first"
  on the tombstone. The generic branch's URL gains the
  `/api/v1/{org_id}` prefix (the W1 sibling).
- **B2 (W2):** `declare_incidental_exempt` branches EXPIRED to
  its own refusal (code `return_expired_undeclarable`) BEFORE
  the pool check — the tombstone never declares; the copy names
  the successor/fresh-request remedy. The pool copy's "Declare
  after computing" stays (honest on a DRAFT row — the live path)
  and never fires on a tombstone again (the branch order).
- **B3 (W3):** the v1.2.76 rung — the trigger's DELETE arm
  tuple widens to `('FILED','AMENDED','EXPIRED')`, the new
  UPDATE arm refuses `OLD.status = 'EXPIRED'`; the three bodies
  in step; `scripts/apply_p235_rung.py` (the P233 script's own
  idempotent-apply shape); applied to both live DBs; the schema
  header v1.2.76.
- **B4 (W8):** the two P234 EXPIRED copies widen "the period's
  FILED record" → "the period's FILED/AMENDED record" (the
  r1/r2 pins unaffected — they pin the code + the successor
  phrase + the dead-phrase absences, not this phrase).
- **B5 (W4):** the annotation slice — the 124 added findings
  across the 35 post-P203 files fixed honestly: the local
  helpers annotated at the definition (kills the no-untyped-def
  AND the no-untyped-call rows), the `fetchone()` shapes
  narrowed (`assert row is not None` before indexing — the
  honest narrowing, never a cast), the generics parametrised
  (`dict[str, Any]` / `list[str]` — the house style), the
  middleware-callable wrappers annotated to the
  `Callable[[HttpRequest], HttpResponse]` contract, the stale
  ignores removed, the `timezone`/`timedelta` imports re-homed
  to their own modules, the bytes-format row decoded. The three
  mechanical annotators (`p199`/`p202`/`p203`) run FIRST (the
  honest mechanical class), the rest by hand. The P199 doctrine:
  real types, never `Any` where the type is known.
- **B6 (the re-pin):** after B5, the ratchet re-measured; the
  pin re-pins DOWNWARD to the measured count (the
  shrink-only policy's own honest-shrink path — the drift can
  never re-inflate silently again; the headroom goes to zero).

### Leg C — the corpus re-aim + the docs (after the gates go GREEN)

- **C1:** `scripts/bump_status_corpus_p235.py` (the P234
  precedent): the manifest (backend 4100 + the new gate rows;
  `mypy_tests` = the re-pinned count; `wave` = "P235"; the note
  tail) + the README's living rows via SPECIFIC sweeps only (the
  dated milestone entries PROTECTED) + the poster's stat tiles +
  the z-sandbox SKILL/z-summary/env-settings addenda + the
  setup-SKILL header + DEPLOYMENT §13 (the v1.2.76 rung row) +
  the AGENTS/PAD/CLAUDE heads (the mypy cell + ruff ×3).
- **C2:** the CHANGELOG 3.99.68 entry; the API guide's two new
  typed codes (`return_expired_unpayable`,
  `return_expired_undeclarable`) + its version bump + the
  head-window widening.
- **C3:** `docs/session_475.md`; `worklog.md`.
- **C4 (the deliverables):** the session-475 screenshot set (the
  canonical 10-page captures + the mobile-nav pair); the
  `.env.example` parity re-proven (the sweep + the p234 rows
  still green); the backend Docker set re-verified at v1.2.76
  (the four files; `02-test-db.sh` reads the version
  dynamically); the docker/ mirror surfaces re-verified.
- **C5 (W9):** the Tailwind-V4 validation report's appendix
  gains the provenance note (the reference-port appendix; only
  Trap 5(b) applies in this repo).

## The execution order

1. Leg A gates written → RED verified on the unfixed tree (the
   counts recorded; the m1 RED is the ratchet's own 3564).
2. Leg B implementation → the gates GREEN (B3's rung applied to
   both DBs; B5's slice measured per-file).
3. The fallout run (the full pytest) → classification → B6 (the
   re-pin) → the corpus bump (C1/C2) → the final matrix: pytest
   ×2, vitest, tsc, eslint, ruff ×3, mypy product 0/0 + tests
   GREEN at the re-pinned count, rls_smoke, e2e:full (the 26th
   consecutive mobile-nav proof), the corpus pins.
4. Leg C docs + the deliverables → the worklog + the session
   log.
5. The commit + the push (the SSH wrapper, main only).

## The registered remainder (unchanged)

M04's deeper pieces (exact-box compute, cross-cancellation
supplies), M05 (payment reconciliation), M06 (UEN verification),
M07 (governance defaults) + W11 (the stale-DRAFT-F7 gate order)
— each its own rung+ADR wave. The dev/demo posture family stays
IGNORED (the owner's standing instruction).

## The execution record (appended post-completion — the P234 convention)

**RED verified:** 13 RED + 4 controls across the 17-row gate family
on the unfixed tree (the 6 seam rows t1-t6, the 5 backstop rows
b1-b5, the 2 mypy rows m1/m2, the 4 corpus rows — with the FILED
happy-path, retirement-write, DRAFT-URL and m2-clean controls
green by construction). THREE test-design flaws found and fixed
mid-RED (all the P233 f3 class, each documented in the session
log): the b1 chk_box4_total false-match (the Django-wrapped
IntegrityError's DETAIL dumps the failing row — carrying its own
"EXPIRED" status value — so the regex matched without the
trigger; the box-consistent mutation isolates the trigger, the
match pins the exact phrase), the t5 FILED-fixture mutation trap
(the pool boxes ride the row's INSERT — the trigger refuses any
non-sanctioned write on a FILED row), and the t6 source-text copy
pin (the phrase spans string-literal lines in source — the honest
row asserts the RENDERED message).

**The implementation:** the pay seam branches EXPIRED to the typed
`return_expired_unpayable` (naming the FILED/AMENDED statutory
record as the pay seam and the successor F7 once it files); the
generic refusal's URL gains the `/api/v1/{org_id}` prefix; the
declare seam branches to the typed `return_expired_undeclarable`
BEFORE the pool check; both P234 copies widen to "FILED/AMENDED
record"; the schema rung v1.2.76 (the §11e trigger's EXPIRED
terminality — the DELETE arm's guard widens with the tombstone's
own message, the NEW UPDATE arm refuses `OLD.status = 'EXPIRED'`
outright; the retirement write untouched — the guard reads OLD);
the three-body identity pinned (§11e + the rung section +
`scripts/apply_p235_rung.py`, applied to BOTH live DBs; the P233
re-application retired with the moved-forward note; the p234 n5
pin re-aimed).

**The annotation slice (the register's head row):** the P203 tree
measured FIRST in a clean worktree — exactly 3441, the pin was
honest; the +123 delta fully mapped by a (file, message)
MULTISET diff (+124/−1 across 35 files: 49 no-untyped-def, 19
index, 16 type-arg, 13 no-untyped-call, the semantic tail). The
three mechanical annotators first (4 edits), then every added
finding fixed honestly (real types per the P199 doctrine), in two
parallel per-file-verified legs. **The pin re-pins DOWNWARD 3441 →
3432** and the ratchet joins the suite as a standing pytest row
(m1 — the "carried, not measured" failure mode dies structurally).

**The fallout run (47 → 0, all the version-pinning class):** every
version-pinning row needed the in-step re-aim (v1.2.75 → v1.2.76,
the P139 convention) via `scripts/bump_version_pins_p235.py` (36
test files, assertion-shaped needles only). The corpus bump
(`scripts/bump_status_corpus_p235.py`): the manifest
4117/1314/86/5517 + the NEW fields (`mypy_tests` 3432, `wave`
P235, `session_log` session_475), the README's living rows via
SPECIFIC sweeps (the P234 milestone's dated gate line protected),
the poster, the z-sandbox family, DEPLOYMENT §13's v1.2.76 ladder
row, the API guide 3.99.40 (head-window widened to 28000), the
CHANGELOG 3.99.68, the AGENTS/PAD/CLAUDE heads, TESTING.md, the
backend README, the Hostinger SKILL. **The p158 regex cascade
(the wave's own lesson):** the schema comments' apostrophes ("the
doctrine's", "the code's") shift the p158 run-pairing regex's
quote-parity cascade — every apostrophe in the newly-added
comment lines reworded, the rung re-applied, p158 green. The
straggler rows (the CLAUDE db_row, the p216/p191 shapes) closed
to zero; the corpus family **65/65 green**.

**The final matrix:** pytest **4117/4117** (the certification
re-run; the m1 row runs the full mypy ratchet inside the suite) ·
vitest **1314/1314** (160 files) · tsc 0 · eslint 0 · ruff ×3 0 ·
mypy product **0/0** + tests-tree **3432/3432** · rls_smoke 17/17
as ledgersg_app on :8001 · e2e:full **86/86** (mobile-nav 17/17 —
the 26th consecutive live proof, NO TailwindCSS v4 bug) · census
HOLDS 42/141 on both DBs · schema v1.2.76 fresh-applied on both
live DBs · the env sweep SWEEP OK.

**The deliverables:** the `.env.example` family re-proven (43
config() reads, 44 template keys, missing 0); the Docker
deliverables UPGRADED — `check_docker_health.py` GAINS the P235
rung probe (the tombstone terminality arms on BOTH databases, the
FakeContainer dispatch extended, the self-test's own stale-volume
leg; `--self-test` PASS, mypy/ruff clean, the docker-stack pin
families 125 passed); the screenshots **2814-2823** (the canonical
10-page set + the mobile-nav pair on the remediated dev server —
pixel-verified non-blank, the tab frames distinct, every frame
hash-matching the session-473 set: the deterministic substrate's
rendering-stability proof post-P235).
